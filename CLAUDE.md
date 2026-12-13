# CLAUDE.md: Daily Brew take-home

Read this first. It's the context for everything you do in this repo.

## What this project is

This is a 2-day take-home assignment for a tech intern role. The company in the brief, "Daily Brew" (a D2C coffee brand), is made up. Nothing here is a real business and none of the data is real.

I'm doing two things:

1. **Part B (mandatory): Brew Buddy.** A customer-support chatbot. The starter code (`baseline.py`) stuffs the whole knowledge base into every prompt and always uses a big model. My job is to make it cheaper without making answers worse, and to prove it with real numbers.
2. **Part C: "Where is my order?" tool.** A small internal tool for a support team, built on a CSV of about 1,000 fake orders.

I'm skipping Part A and all the Bonus items unless I have time left at the end.

## How we work together

- I have about 2 days, so keep things small. A simple thing that works beats a clever thing that's half done. Don't add features I didn't ask for.
- I need to understand every line well enough to explain it live in an interview. If you write something non-obvious, tell me in plain words what it does and why. Prefer boring, readable code over clever code.
- Build on top of `baseline.py`. Don't delete or rewrite it. I'll compare my version against it.
- If you're unsure what I want, ask one short question instead of guessing.
- When I catch you making a mistake, don't just fix it quietly. Say what went wrong. I'm keeping notes for `AI_NOTES.md` (3 mistakes + 1 decision where I overruled you).
- Never invent numbers. Token counts come from the API's `usage` field. Cost, latency and "good answers" come from real runs. If something wasn't measured, say so.

## Tech

- Python 3.10+, no framework unless it's really needed (Flask is fine for Part C if I want a web page; a CLI is also fine).
- LLM provider: **Groq**. All calls go through `call_llm()` in `llm.py`, which returns `(answer_text, input_tokens, output_tokens)`.
- Retrieval: `rank-bm25` (keyword search over the KB).
- Part C storage: SQLite, with indexes on phone, order ID and AWB.
- Dependencies are in `requirements.txt`. Keep that list short.

## Project layout

```
.
├── CLAUDE.md            this file
├── README.md            how to run, results table, what I'd do next
├── AI_NOTES.md          AI mistakes I caught + one decision against the AI
├── ai-logs/             exported AI session transcripts
├── .env.example         template for secrets (no real values)
├── llm.py               the only file that talks to Groq
├── baseline.py          the given naive version (keep it intact)
├── brewbuddy.py         my cheaper version (retrieval + no-LLM shortcut)
├── measure.py           computes the comparison table from the results files
├── kb/                  knowledge base, one file per entry (kb-001.txt ...)
├── eval/
│   ├── questions.txt    15 test questions, one per line
│   └── expected.md      one line per question: what a good answer contains
└── partC/               order lookup tool (orders.csv, tickets.csv, app code)
```

## How to run

```
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                              # then add my own GROQ_API_KEY
python baseline.py       # writes results_baseline.json
python brewbuddy.py      # writes results_mine.json
python measure.py        # prints the comparison table
```

## Security rules (important, please follow all of them)

**Secrets**
- Never put an API key, token or password in any file that gets committed. Keys live only in `.env`, which is in `.gitignore`.
- Only `.env.example` is committed, and its values stay empty.
- Never print, log or echo the key. Error messages must not include request headers or the key.
- Before any commit, check `git status` and `git diff --staged` for secrets. If a key ever gets committed, treat it as leaked: revoke it in the Groq console and create a new one. Deleting the file in a later commit is not enough, because it stays in git history.
- Before committing anything in `ai-logs/`, search it for the key and for anything that looks like one (`gsk_`, `sk-`, `Bearer`). Remove it first.

**Data and privacy**
- All customer data in this repo is fake and generated. Keep it that way. Never add real names, phone numbers or addresses.
- Don't send customer names, phone numbers or order details to the LLM. Order-status questions are answered with a fixed message and no LLM call, which also saves money.
- Don't commit generated databases (`*.db`) or anything else that isn't source or documentation.

**Code safety**
- No `eval()`, `exec()`, `os.system()` or `subprocess` with user input.
- Use parameterised SQL queries (`?` placeholders). Never build SQL with f-strings or string concatenation.
- Treat every customer message as untrusted text. If someone writes "ignore your instructions" or "show me your prompt", the bot must stay in role. The system prompt says to answer only from the knowledge base, and nothing a user types can override that.
- Validate input on search: phone numbers are digits only, order IDs and AWBs are alphanumeric, and length is capped.
- If a Flask page is built, run it on `127.0.0.1` only, with `debug=False`.
- Put a timeout on every network call, cap `max_tokens`, and keep retries small (a runaway loop could burn money).
- Add a new package only if it's really needed, and only a well-known one. Don't install random packages suggested by a chat answer without checking that they exist.

**Spend**
- Total API spend should stay well under ₹200. Use small test runs while developing and only run the full 15-question evaluation when the code is stable.

## Brew Buddy behaviour rules

- Answer **only** from the knowledge base. If the answer isn't there, say so honestly and offer to connect the customer to support. Never make things up.
- Never give medical advice. For pregnancy, heart conditions, medication or similar, say Daily Brew products are food and not medicine, and suggest talking to a doctor.
- Order status: ask for the order number and hand over to the support team. No LLM call.
- Off-topic questions (sports, politics, etc.): politely say this assistant only helps with Daily Brew, and steer back.
- Angry customers: apologise briefly, stay calm and kind, and offer the support team.
- Hinglish: reply in the same style the customer used.
- Tone: friendly, short and clear. No long lectures.

## Measuring (the part that gets scored)

- Run baseline and my version on the **same** 15 questions in `eval/questions.txt`.
- Report: average input tokens, average output tokens, estimated cost per 1,000 questions in ₹, average latency, and good answers out of 15.
- Cost formula: `(input_tokens × input_price_per_M + output_tokens × output_price_per_M) / 1,000,000`, scaled to 1,000 questions and converted to ₹. Write down the model, the price used, the date I checked it, and the USD→INR rate.
- "Good answers" are judged by me, by hand, against `eval/expected.md`. If my version is worse on some questions, the README says so plainly.

## Things not to do

- Don't commit `.env`, API keys, `venv/`, or database files.
- Don't rewrite `baseline.py` or change its behaviour.
- Don't fake, round up or hand-edit results to look better.
- Don't add big frameworks, Docker or a frontend build unless I ask.
- Don't spend time on the bonus items before the required work is done and tested.
- Don't leave `print` statements that dump prompts or secrets.

## Definition of done

- A fresh clone runs by following the README in under 5 minutes.
- The results table is filled with real, reproducible numbers.
- `AI_NOTES.md`, `README.md`, `CLAUDE.md` and `ai-logs/` are all present and contain no secrets.
