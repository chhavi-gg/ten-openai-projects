"""Sort customer reviews:  python 2_sort_reviews.py data/reviews.txt"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from helper import as_json, ask, run, shape, text_of

TOPICS = ["delivery", "quality", "price", "app", "other"]
PRACTICE = json.dumps({"reviews": [{"number": n, "topic": topic, "mood": mood} for n, (topic, mood) in enumerate(
    [("delivery", "unhappy"), ("quality", "happy"), ("app", "unhappy"), ("price", "unhappy"), ("delivery", "happy"), ("quality", "unhappy")], 1)]})


def sort(reviews):
    listed = "\n".join(f"{n}. {review}" for n, review in enumerate(reviews, 1))
    # enum means the model can only choose from your list. It can't invent a new topic.
    row = shape(number={"type": "integer"}, topic={"type": "string", "enum": TOPICS}, mood={"type": "string", "enum": ["happy", "unhappy", "mixed"]})
    reply = ask(f"Give each review one topic and one mood.\n\n{listed}", PRACTICE, **as_json(reviews={"type": "array", "items": row}))
    found = {row["number"]: row for row in json.loads(text_of(reply))["reviews"]}
    if sorted(found) != list(range(1, len(reviews) + 1)):  # The shape can be right while a review is missing.
        sys.exit("The model missed a review. Run it again.")
    return [(review, found[n]["topic"], found[n]["mood"]) for n, review in enumerate(reviews, 1)]


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "data" / "reviews.txt"
    rows = sort([line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()])
    with open("reviews.csv", "w", newline="", encoding="utf-8-sig") as file:
        csv.writer(file).writerows([["Review", "Topic", "Mood"], *rows])
    for review, topic, mood in rows:
        print(f"{topic:<10}{mood:<9}{review}")
    print("\nUnhappy about:", ", ".join(f"{topic} ({count})" for topic, count in Counter(t for _, t, mood in rows if mood == "unhappy").most_common()))
    print("Saved reviews.csv")


if __name__ == "__main__":
    run(main)
