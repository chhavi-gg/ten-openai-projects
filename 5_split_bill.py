"""Split a bill in plain words:  python 5_split_bill.py "2400 for 5 of us, 10% tip, Asha pays double" """
import json
import sys

from helper import ask, call, run, shape, text_of

TOOL = {"type": "function", "name": "split", "strict": True, "description": "Splits a bill. Use it for every sum.",
        "parameters": shape(total={"type": "number"}, tip_percent={"type": "number"},
                            shares={"type": "array", "description": "How much of a share each person pays. 1 is normal, 2 is double", "items": shape(name={"type": "string"}, share={"type": "number"})})}


def split(total, tip_percent, shares):
    paise = round(total * (100 + tip_percent))  # Whole paise, so no money gets lost in rounding.
    parts = sum(person["share"] for person in shares)
    if paise <= 0 or parts <= 0 or any(person["share"] < 0 for person in shares):
        return {"error": "The total and the shares must be above zero"}
    owed = [[person["name"], int(paise * person["share"] / parts)] for person in shares]
    for n in range(paise - sum(amount for _, amount in owed)):
        owed[n % len(owed)][1] += 1  # Hand out the leftover paise one by one.
    return {name: f"₹{amount / 100:.2f}" for name, amount in owed}


def answer(question, show=lambda line: None):
    history = [{"role": "user", "content": question}]
    people = [{"name": name, "share": 2 if name == "Asha" else 1} for name in ["Asha", "Ben", "Chen", "Dia", "Eli"]]
    first = ask(history, call("split", total=2400, tip_percent=10, shares=people), tools=[TOOL])
    requests = [item for item in first if item["type"] == "function_call"]
    if not requests:
        return text_of(first)  # It may ask you something instead.
    history += first
    for request in requests:
        result = split(**json.loads(request["arguments"]))
        show(f"  split({request['arguments']})\n  -> {result}\n")
        history.append({"type": "function_call_output", "call_id": request["call_id"], "output": json.dumps(result, ensure_ascii=False)})
    practice = "With the tip, the bill is ₹2640. " + ", ".join(f"{name} pays {amount}" for name, amount in result.items()) + "."
    return text_of(ask(history, practice, tools=[TOOL]))


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "Dinner was 2400 for Asha, Ben, Chen, Dia and Eli. Add a 10% tip. Asha pays double."
    print(question + "\n")
    print(answer(question, print))


if __name__ == "__main__":
    run(main)
