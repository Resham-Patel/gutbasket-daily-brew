# Daily Brew take-home: Brew Buddy (Part B) + product page (Part A)
Take-home assignment. Daily Brew is a made-up coffee brand; all data here is fake.

- **Part B (done):** make the Brew Buddy chatbot cheaper without making answers worse, and measure it.
- **Part A (done):** product page built from JSON files, with an offer banner that hides itself outside its dates.
- Skipped on purpose: Part C and all Bonus items (Dubai, LLM-as-judge), to keep the required work solid.

## Run it in under 5 minutes
```
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env
# open .env and paste your own GROQ_API_KEY (free key from console.groq.com)

python baseline.py               # -> results_baseline.json  (whole KB in every prompt)
python brewbuddy.py              # -> results_mine.json      (my cheaper version)
python measure.py                # prints the comparison table
```

The key is read from `.env` only and `.env` is git-ignored. Only `.env.example` is committed.

## Part B results
15 test questions in `eval/questions.txt`, expected answers in `eval/expected.md`, my hand marks in `eval/scores.json`.

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (₹) | Avg latency (s) | Median latency (s) | Good answers (of 15) |
|---|---|---|---|---|---|---|
| Baseline | 1082 | 76 | 37.97 | 5.01 | 2.26 | 11/15 |
| Mine | 318 | 49 | 12.92 | 0.44 | 0.37 | 14/15 |

**Cost formula**
```
cost per question (USD) = (avg_input_tokens x input_price + avg_output_tokens x output_price) / 1,000,000
cost per 1,000 questions (Rs) = cost per question x 1,000 x USD_to_INR
```

Inputs: model `openai/gpt-oss-120b` on Groq, input $0.33 per 1M tokens, output $0.71 per 1M tokens, 1 USD = ₹92.4. Prices and exchange rate checked on **[DATE I CHECKED]**; they change, so re-check before reusing.
Example (baseline): (1082 x 0.33 + 76 x 0.71) / 1,000,000 x 1,000 x 92.4 = ₹37.97.

**What the numbers say**
- Input tokens down about 71% (1082 to 318) and estimated cost down about 66% (₹37.97 to ₹12.92 per 1,000 questions).
- Output tokens are counted from the API's usage field, and for gpt-oss models they include the model's hidden "thinking" tokens.
- Median latency fell from 2.26s to 0.37s. I trust the median more than the average: the baseline's first call took 28s (probably a cold start) and drags its average up.
- 3 of 15 questions (2 order-status, 1 off-topic) skip the LLM completely. The other 12 average about 400 input tokens per call.
- Quality: 14/15 vs 11/15, marked by me by hand against `eval/expected.md` (not an LLM judge).

## What I built and why
I picked **retrieval** as the main saver, plus a **skip-the-LLM** shortcut. Both use the same model as the baseline, so the saving comes from sending fewer tokens and making fewer calls, not from using a weaker model.

1. **Retrieval:** BM25 keyword search (`rank-bm25`) over the 18 KB entries, send the top 3. Chosen because the KB is small and keyword-heavy, so it is cheap, fast, needs no embedding model and is easy to explain.
2. **Order-status shortcut:** questions like "my order hasn't arrived" get a fixed hand-over reply asking for the order number. No LLM call, and it cannot invent tracking info.
3. **No-match shortcut:** if no KB entry matches at all (for example the IPL question), a fixed "I only help with Daily Brew" reply.
4. **Safety guards:** medical words always bring in `kb-003` (never give medical advice), complaint words always bring in `kb-011` (damaged items) and `kb-018` (support hours).
5. **Hinglish hints:** a small word map (din, chalega, kitne...) so English KB search can match Roman-script Hindi.

## Honest limitations
- **One miss (Q13, "Can I cancel my order?").** Retrieval found the right entry (`kb-010`) but the model replied "share your order number" without saying cancellation is only possible before shipping. A model failure, not a retrieval one. I left the mark as 0 and did not tune the prompt to my own test questions.
- **My prompt changed too, not only retrieval.** I added short rules (stay on topic, never promise a refund, reply in Roman-script Hinglish). So some of the quality gain comes from the prompt, not retrieval alone.
- **Small test set, seen while building.** 15 questions, and I added the complaint guard after seeing the baseline fail the angry-customer question. 14/15 is not a promise about unseen questions.
- **Keyword rules are brittle.** The order-status keyword lists and the Hinglish map cover common phrasings only. A phrasing I did not think of would fall through to the LLM path (safe, but not free).
- **Windows gotcha:** always open files with `encoding="utf-8"`; the default encoding crashed on a special hyphen character.

## Part A: product page
Plain HTML, CSS and JavaScript in `partA/`. The page is an empty template; `app.js` fills it from JSON.

```
cd partA
python -m http.server 8000
```

(`fetch()` does not work when you double-click the HTML file, so it needs a small local server.)

| URL | What it shows |
|---|---|
| `http://localhost:8000/` | Classic Cold Brew |
| `http://localhost:8000/?product=hazelnut-cold-brew` | Second product, same template, different JSON |
| `http://localhost:8000/?date=2027-01-05` | Banner hidden (after the offer ends) |
| `http://localhost:8000/?date=2026-12-20` | Banner visible |

- **Content from JSON:** `products/*.json` holds price, MRP, benefits, ingredients, serving steps, 4 FAQs and reviews. Discount % and average rating are calculated, not typed in. A new product is a new JSON file.
- **Offer banner:** `offer.json` has text, `start` and `end`. The page compares today's date with them and shows or hides the banner. `?date=` is a testing aid.
- **Mobile first:** styled for 375 px and widened at 700 px. Checked in the browser's device toolbar.
- **Safety:** text is added with `textContent`, never `innerHTML`, and the product name in the URL is cleaned before use.
- **Limits:** "Add to cart" only shows a message (no real cart), bottles are drawn with CSS, not photos, and the Google Font needs internet (falls back to Georgia).
- **Releasing safely on a live store:** test on a preview copy first, including a phone check; release to a small share of visitors; keep the previous version so one revert undoes it; change content through JSON where possible, which is lower risk than changing code.

## What I'd do next with another week
- Grow the test set to 60+ questions (including questions I did not see while building) and report results on a held-out half.
- Add an LLM-as-judge pass and compare it to my hand marks.
- Model routing: send easy questions to `gpt-oss-20b` and escalate only unclear ones, then re-measure.
- Try embeddings next to BM25 for Hinglish and paraphrased questions.
- Add a rule-based answer for cancellation questions (the Q13 miss).
- Add an "I'm not sure" confidence path when retrieval scores are low.
- Multi-country setup (Dubai): one shared KB with per-country files for prices, delivery times and language, instead of copy-pasting everything.