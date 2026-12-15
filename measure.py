# measure.py: prints the baseline vs mine comparison table.
# Good answers are marked by hand in eval/scores.json: 15 numbers per version, 1 = good, 0 = bad.
import json, statistics

# prices: check on the Groq pricing page and the exchange rate before using
PRICE_IN = 0.33    # USD per 1M input tokens
PRICE_OUT = 0.71   # USD per 1M output tokens
USD_TO_INR = 92.4

scores = json.load(open("eval/scores.json", encoding="utf-8"))


def summary(name, path, key):
    results = json.load(open(path, encoding="utf-8"))
    n = len(results)
    avg_in = sum(r["input_tokens"] for r in results) / n
    avg_out = sum(r["output_tokens"] for r in results) / n
    cost_1000 = (avg_in * PRICE_IN + avg_out * PRICE_OUT) / 1_000_000 * 1000 * USD_TO_INR
    latencies = [r["latency_s"] for r in results]
    good = sum(scores[key])
    print(f"| {name} | {avg_in:.0f} | {avg_out:.0f} | {cost_1000:.2f} | "
          f"{sum(latencies) / n:.2f} | {statistics.median(latencies):.2f} | {good}/{len(scores[key])} |")


print("| Version | Avg input tokens | Avg output tokens | Cost per 1,000 q (Rs) | Avg latency (s) | Median latency (s) | Good answers |")
print("|---|---|---|---|---|---|---|")
summary("Baseline", "results_baseline.json", "baseline")
summary("Mine", "results_mine.json", "mine")