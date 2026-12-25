"""Find questions that ask the same thing:  python 6_same_question.py data/questions.txt"""
import sys
from pathlib import Path

from helper import REAL, likeness, numbers, run

ENOUGH = 0.6 if REAL else 0.45  # Try your own questions, then move this number until the groups look right.


def groups(questions, enough=ENOUGH):
    """Put each question with the first group it's close to, or start a new group."""
    made = []
    for question, values in zip(questions, numbers(questions)):  # One request for the whole list.
        score, home = max(((likeness(values, group[0][1]), group) for group in made), key=lambda pair: pair[0], default=(0, None))
        home.append((question, values)) if score >= enough else made.append([(question, values)])
    return sorted(([question for question, _ in group] for group in made), key=len, reverse=True)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "data" / "questions.txt"
    questions = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    found = groups(questions)
    print(f"{len(questions)} questions, {len(found)} different ones:\n")
    for group in found:
        print(f"{len(group)}x  {group[0]}", *(f"      {other}" for other in group[1:]), sep="\n")


if __name__ == "__main__":
    run(main)
