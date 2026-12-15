# brewbuddy.py: cheaper version of Brew Buddy.
# Idea 1: BM25 search, send only the top 3 KB entries instead of all of them.
# Idea 2: skip the LLM for order-status and off-topic questions.
import glob, json, re, time
from rank_bm25 import BM25Okapi

TOP_K = 3
MODEL = "openai/gpt-oss-120b"  # same model as baseline, so only the tokens differ

STOPWORDS = {"a", "an", "the", "is", "are", "do", "does", "i", "my", "me", "you", "your",
             "to", "of", "in", "it", "this", "that", "can", "how", "what", "who", "for",
             "and", "or", "have", "any", "if", "we", "our", "year", "much"}

# a few Hinglish words -> English, so search can match the English KB
HINGLISH = {"din": "days", "chalega": "last", "kitne": "long"}

ORDER_WORDS = ["order", "awb", "tracking", "parcel", "delivery"]
STATUS_WORDS = ["hasn't arrived", "not arrived", "not received", "haven't received",
                "where is", "status", "track", "delay", "nahi aaya", "kahan", "abhi tak"]
MEDICAL_WORDS = ["pregnan", "heart", "blood pressure", "diabet", "medicine", "medication", "doctor"]
COMPLAINT_WORDS = ["worst", "terrible", "angry", "nobody", "not replying", "complain",
                   "warm", "damaged", "broken", "refund"]
HINDI_WORDS = {"kitne", "kitna", "din", "chalega", "mera", "nahi", "kahan", "hai", "aaya", "abhi", "kya", "kaise"}

ORDER_REPLY = ("I'm sorry your order hasn't reached you yet. Could you please share your order number? "
               "I'll hand this over to our support team so they can check the exact status for you.")
ORDER_REPLY_HINGLISH = ("Aapka order abhi tak nahi pahuncha, uske liye maafi chahta hoon. Kripya apna order number "
                        "batayein, main isse support team ko de deta hoon taaki woh exact status check kar sakein.")
NO_MATCH_REPLY = ("I can only help with Daily Brew questions about our coffee, brewing, storage, offers and orders. "
                  "If you'd like, I can connect you with our support team for anything else.")

SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you
are not sure and offer to connect the customer to the support team.
Never give medical advice.

Rules:
- Keep replies short and friendly.
- If the question is not about Daily Brew, politely say you can only help with Daily Brew topics.
- If the customer is upset, apologise briefly. Never promise a refund or replacement
  unless the knowledge base says so. Ask for the order number and offer the support team.
- If the customer writes in Hinglish (Hindi in English letters), reply in Hinglish in English letters.

KNOWLEDGE BASE:
{kb}
"""


def load_entries():
    entries = []
    for path in sorted(glob.glob("kb/*")):
        raw = open(path, encoding="utf-8").read()
        fields = {}
        for line in raw.splitlines():
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
        entries.append({"id": fields["id"], "topic": fields["topic"],
                        "text": fields["text"], "raw": raw.strip()})
    return entries


def tokenize(text):
    words = re.findall(r"[a-z0-9₹]+", text.lower())
    return [w for w in words if w not in STOPWORDS]


ENTRIES = load_entries()
BM25 = BM25Okapi([tokenize(e["topic"] + " " + e["text"]) for e in ENTRIES])


def has_any(text, phrases):
    text = text.lower().replace("’", "'")
    return any(p in text for p in phrases)


def is_hinglish(question):
    words = re.findall(r"[a-z]+", question.lower())
    return sum(w in HINDI_WORDS for w in words) >= 2


def is_order_status(question):
    return has_any(question, ORDER_WORDS) and has_any(question, STATUS_WORDS)


def retrieve(question):
    words = tokenize(question)
    words += [HINGLISH[w] for w in words if w in HINGLISH]
    scores = BM25.get_scores(words)
    ranked = [i for i in sorted(range(len(ENTRIES)), key=lambda i: -scores[i]) if scores[i] > 0]

    # some topics must always bring their rule entry, whatever the search says
    must_have = []
    if has_any(question, MEDICAL_WORDS):
        must_have.append("kb-003")
    if has_any(question, COMPLAINT_WORDS):
        must_have += ["kb-011", "kb-018"]

    chosen = [e for e in ENTRIES if e["id"] in must_have]
    for i in ranked:
        if len(chosen) >= max(TOP_K, len(must_have)):
            break
        if ENTRIES[i] not in chosen:
            chosen.append(ENTRIES[i])
    return chosen


def answer(question):
    start = time.time()
    result = {"question": question, "model": MODEL, "retrieved": [],
              "input_tokens": 0, "output_tokens": 0}

    if is_order_status(question):  # no LLM call
        result["route"] = "order_shortcut"
        result["answer"] = ORDER_REPLY_HINGLISH if is_hinglish(question) else ORDER_REPLY
    else:
        docs = retrieve(question)
        if not docs:  # nothing relevant in the KB, no LLM call
            result["route"] = "no_match"
            result["answer"] = NO_MATCH_REPLY
        else:
            from llm import call_llm  # imported here so search can be tested without an API key
            kb = "\n\n".join(d["raw"] for d in docs)
            text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question, model=MODEL)
            result.update(route="llm_retrieval", retrieved=[d["id"] for d in docs], answer=text,
                          input_tokens=tok_in, output_tokens=tok_out)

    result["latency_s"] = round(time.time() - start, 2)
    return result


if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    results = [answer(q) for q in questions]
    with open("results_mine.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")
    for r in results:
        print(r["route"], r["retrieved"], r["question"][:50])