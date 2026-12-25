"""One place that talks to OpenAI. Without a key, it uses the practice replies in each project."""
import json
import math
import os
import sys

MODEL = os.environ.get("OPENAI_MODEL", "gpt-6.2-sol")
EMBEDDER = "text-embedding-3-small"
REAL = bool(os.environ.get("OPENAI_API_KEY"))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # So ₹ and emoji also work when you save the output to a file on Windows.

if REAL:
    try:
        import openai
    except ImportError:
        sys.exit("First run: python -m pip install openai")
    client = openai.OpenAI(timeout=120)  # Reads OPENAI_API_KEY by itself, and tries again if the network blips.
else:
    print("Practice mode: these replies are examples. Set OPENAI_API_KEY to talk to the real model.\n", file=sys.stderr)


class Stopped(Exception):
    """The model didn't finish a usable answer."""


def say(text):
    """A practice reply, in the same shape as a real one."""
    return [{"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text, "annotations": []}]}]


def call(name, **arguments):
    """A practice request to use a tool, in the same shape as a real one."""
    return [{"type": "function_call", "call_id": f"practice-{name}", "name": name, "arguments": json.dumps(arguments)}]


def ask_full(input, practice, model=MODEL, **more):
    """Send one request. Returns what the model said and did, and the tokens you pay for."""
    if not REAL:
        return practice if isinstance(practice, list) else say(practice), {"input_tokens": 0, "output_tokens": 0}
    # store=False: OpenAI doesn't keep the conversation for later. We send it ourselves each time.
    reply = client.responses.create(model=model, input=input, store=False, **more).to_dict()
    if reply["status"] != "completed":
        raise Stopped(f"The answer was cut off ({(reply.get('incomplete_details') or {}).get('reason', reply['status'])}).")
    for part in parts(reply["output"]):
        if part["type"] == "refusal":
            raise Stopped(f"The model said no: {part['refusal']}")
    return reply["output"], reply["usage"]


def ask(input, practice, **more):
    return ask_full(input, practice, **more)[0]


def parts(items):
    return [part for item in items if item["type"] == "message" for part in item["content"]]


def text_of(items):
    return "".join(part["text"] for part in parts(items) if part["type"] == "output_text")


def shape(**fields):
    """Describes an object. Strict mode needs every field listed and nothing extra."""
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def as_json(**fields):
    """Ask for data in a fixed shape instead of free text."""
    return {"text": {"format": {"type": "json_schema", "name": "reply", "strict": True, "schema": shape(**fields)}}}


def numbers(texts):
    """Turns each text into a list of numbers. Similar meanings get similar numbers."""
    if REAL:
        return [item.embedding for item in client.embeddings.create(model=EMBEDDER, input=texts).data]
    lists = []  # Practice: count groups of three letters. It matches spelling, not meaning.
    for text in texts:
        counts, clean = [0.0] * 997, f" {text.lower()} "
        for i in range(len(clean) - 2):
            counts[sum(ord(c) * 31 ** n for n, c in enumerate(clean[i:i + 3])) % 997] += 1
        lists.append(counts)
    return lists


def likeness(a, b):
    return sum(x * y for x, y in zip(a, b)) / ((math.hypot(*a) * math.hypot(*b)) or 1)


def friendly(problem):
    """Turns a problem into one clear line, or None if it isn't one we know."""
    if isinstance(problem, Stopped):
        return str(problem)
    if REAL and isinstance(problem, openai.APIStatusError):
        return f"OpenAI said no ({problem.status_code}): {problem.message}"
    if REAL and isinstance(problem, openai.APIConnectionError):
        return "Couldn't reach OpenAI. Check your internet."


def run(main):
    try:
        main()
    except KeyboardInterrupt:
        print()
    except Exception as problem:
        line = friendly(problem)
        if not line:
            raise
        sys.exit(line)
