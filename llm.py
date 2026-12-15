# llm.py: the one place that calls Groq. baseline.py and brewbuddy.py both use call_llm().
import os, time
from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # reads GROQ_API_KEY from .env
client = Groq(api_key=os.getenv("GROQ_API_KEY"), timeout=60)

MODEL = "openai/gpt-oss-120b"  # Groq retired the Llama 3.x models in Aug 2026


def call_llm(system, user, model=MODEL, max_tokens=1024):
    """Returns (answer_text, input_tokens, output_tokens)."""
    for attempt in range(3):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                temperature=0.2,
                max_tokens=max_tokens,  # gpt-oss "thinks" first, so keep this generous
                extra_body={"reasoning_effort": "low"},
            )
            text = (resp.choices[0].message.content or "").strip()
            return text, resp.usage.prompt_tokens, resp.usage.completion_tokens
        except Exception as e:
            print("LLM call failed:", type(e).__name__, e)
            time.sleep(3)
    raise RuntimeError("LLM call failed 3 times")