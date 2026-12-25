"""Say it better:  python 1_rewrite.py "send me the file now" "polite but firm" """
import sys

from helper import ask, run, text_of

PRACTICE = "Hi, could you send me the file by 5 today? I need it to finish the report. Thank you!"


def rewrite(message, tone):
    rules = f"Rewrite the message so it sounds {tone}. Keep every fact, add none, and keep it short. Reply with the new message only."
    # Rules go in instructions, the person's text goes in input. That keeps the two apart.
    return text_of(ask(message, PRACTICE, instructions=rules))


def main():
    message, tone = (sys.argv[1:] + ["send me the file today by 5. i need it for the report", "warm and clear"][len(sys.argv) - 1:])[:2]
    print(f"Before: {message}\nAfter ({tone}): {rewrite(message, tone)}")


if __name__ == "__main__":
    run(main)
