"""Which model is good enough, and what does it cost?  python 9_compare_models.py"""
import sys
import time

from helper import REAL, ask_full, run, text_of

# Dollars per million tokens, in and out. Checked December 2026: https://developers.openai.com/api/docs/models
PRICES = {"gpt-6-luna": (.10, .50), "gpt-6.2-sol": (2, 10), "gpt-6.3-astra": (8, 40)}
CASES = [
    ("Reply with the number only: a train leaves at 22:50 and takes 3 hours 25 minutes. At what time does it arrive, as HH:MM?", "02:15"),
    ("Reply with one word: which is heavier, a kilo of iron or two kilos of feathers?", "feathers"),
    ("Reply with the number only: 3 shirts dry in 2 hours in the sun. How many hours do 9 shirts take, side by side?", "2"),
    ("Reply with yes or no: all mugs here are blue. This is a mug from here. Is it red?", "no"),
]


def right(answer, wanted):
    return answer.strip().strip(".").lower() == wanted  # One clear right answer, so code can mark it.


def compare(models=PRICES if REAL else ["Model A", "Model B"]):
    rows = []
    for model in models:
        good, tokens_in, tokens_out, start = 0, 0, 0, time.monotonic()
        for number, (question, wanted) in enumerate(CASES):
            example = "6" if model == "Model A" and number == 2 else wanted  # Practice only, to show what a miss looks like.
            items, usage = ask_full(question, example, model=model)
            good += right(text_of(items), wanted)
            tokens_in, tokens_out = tokens_in + usage["input_tokens"], tokens_out + usage["output_tokens"]
        price_in, price_out = PRICES.get(model, (0, 0))
        cost = (tokens_in * price_in + tokens_out * price_out) / 1_000_000
        rows.append((model, good, cost / len(CASES) * 1000, time.monotonic() - start))
    return rows


def main():
    rows = compare()
    if not REAL:
        print("Made-up models and scores, to show the table. With a key, it asks real ones 12 questions.\n")
    print(f"{'Model':<16}{'Right':<8}{'1000 answers':<15}Time")
    for model, good, cost, seconds in rows:
        print(f"{model:<16}{f'{good} of {len(CASES)}':<8}{f'${cost:.2f}' if REAL else 'needs a key':<15}{f'{seconds:.1f}s' if REAL else '-'}")
    passed = [model for model, good, _, _ in rows if good == len(CASES)]  # PRICES goes from cheap to expensive.
    print(f"\nCheapest that got them all: {passed[0]}" if passed else "\nNone got them all.")
    print("Four questions prove little. Swap in 20 from your own work before you choose.")


if __name__ == "__main__":
    run(main)
