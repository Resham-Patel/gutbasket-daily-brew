# AI_NOTES
I used Claude (in the chat app) for this whole assignment. The full conversation is in `ai-logs/`.
Here are the places where it got things wrong, and one decision I made against its advice.

## Three places the AI got something wrong
### 1. It picked LLM models that no longer exist
- **What happened:** Claude wrote `llm.py` with `llama-3.3-70b-versatile` and `llama-3.1-8b-instant`. Running `baseline.py` failed with `NotFoundError` (404, model not found).
- **How I caught it:** The traceback said the model "does not exist or you do not have access to it". I pasted the error into the chat.
- **Fix:** Claude searched Groq's docs and found that these Llama models were retired on 16 August 2026. We switched to `openai/gpt-oss-120b`. It also noticed that gpt-oss "thinks" before answering, and that thinking counts as output tokens, so it raised `max_tokens` to 1024.
- **Lesson:** The AI used out-of-date knowledge about a fast-changing service. Model names and prices need checking against the provider's page.

### 2. Its code let a stray setting override the model
- **What happened:** The first `llm.py` read the model from an environment variable (`GROQ_MODEL`), and the `.env.example` file Claude wrote suggested a Llama model there. After we fixed the model name in the code, the same 404 error appeared again, still naming the old model, even though that name was no longer in the code.
- **How I caught it:** I noticed the error named a model that was not in `llm.py` any more. That meant the value was coming from somewhere else.
- **Fix:** Claude pointed to the `os.getenv("GROQ_MODEL", ...)` line. We removed the override so the model is fixed in the code, and removed the line from `.env.example`.
- **Lesson:** A "flexible" setting made the results harder to trust. For a comparison, the model should be fixed and written down.

### 3. A cleanup changed the results, and my first retrieval missed the key entry
- **Retrieval gap:** Before running the API, Claude tested the search offline on my 15 questions. For the angry-customer question it returned products and caffeine entries but not the damaged-item rule (`kb-011`) or the support entry (`kb-018`). We added a small rule so complaint words always include those two entries.
- **Cleanup side effect:** Later, I asked for simpler code. Claude simplified `brewbuddy.py` and said the routing stayed the same. When I re-ran it, a few retrieved entries came back in a different order, and two answers changed (Q7 and Q13 flipped between good and bad). Both runs scored 14/15, but on different questions.
- **How I caught it:** I re-read all 15 answers after the re-run and re-marked them by hand instead of reusing my old marks.
- **Fix / decision:** I used the second run as my final numbers, did not keep re-running until the table looked better, and wrote the variation into the README.
- **Lesson:** "It's only a refactor" is not enough. Re-run the evaluation after every change.

## One decision I made against the AI's suggestion
**What the AI suggested:** Claude built the first version of the product page and presented it as finished. It had large plain brown blocks for the bottles, sitting in one narrow column with a lot of empty space around them.
**What I decided:** I checked the page in my browser, decided it looked too plain for a product page, and asked for a more attractive design instead of accepting it.
**Why:** A product page is the first thing a customer sees, so how it looks matters for whether they trust the product. The screenshot showed big empty areas and bottles that did not look like bottles, and I did not want to submit something I thought looked boring. I made this call by looking at the actual page, not by trusting that the AI's output was good enough. The redesign added bottle shapes, a coloured panel behind them and a two-column layout on wide screens.

## Smaller things I changed or asked for
- The first Part A page looked plain, so I asked for a more attractive design and simpler code. Claude added the CSS bottles on a coloured panel and shortened the files.
- I asked for the code to be easy for a beginner to follow, so we cut the regex rules, a long Hinglish word list and extra error handling.