# llm.py: one place that talks to Groq. Everything else calls call_llm().
import os
import time
from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # reads .env locally; the key never lives in code

_api_key = os.getenv("GROQ_API_KEY")
if not _api_key:
    raise SystemExit("GROQ_API_KEY is missing. Copy .env.example to .env and add your key.")

_client = Groq(api_key=_api_key, timeout=30.0)

# Baseline uses the "big" model on purpose (that is the expensive starting point).
DEFAULT_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def call_llm(system, user, model=None, max_tokens=300):
    """Returns (answer_text, input_tokens, output_tokens)."""
    last_err = None
    for attempt in range(3):
        try:
            resp = _client.chat.completions.create(
                model=model or DEFAULT_MODEL,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=0.2,
                max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content.strip()
            return text, resp.usage.prompt_tokens, resp.usage.completion_tokens
        except Exception as e:  # never print the key; only the error type/message
            last_err = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"LLM call failed after 3 tries: {type(last_err).__name__}")
