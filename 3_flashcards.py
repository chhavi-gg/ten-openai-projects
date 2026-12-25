"""Turn notes into flashcards:  python 3_flashcards.py data/lesson.md"""
import csv
import json
import sys
from pathlib import Path

from helper import as_json, ask, run, shape, text_of

PRACTICE = json.dumps({"cards": [
    {"question": "Why does blue light scatter more than red?", "answer": "It has a shorter wavelength.", "quote": "Blue light has a short wavelength, so it scatters far more than red light."},
    {"question": "What does sunlight hit in the air?", "answer": "Tiny gas molecules.", "quote": "it hits tiny gas molecules and scatters"},
    {"question": "Why is a sunset red?", "answer": "The light crosses more air, so most blue is gone.", "quote": "Most of the blue is scattered away before it reaches you"},
    {"question": "Who discovered this?", "answer": "Lord Rayleigh.", "quote": "Lord Rayleigh explained this in 1871."}]})


def make(notes, count):
    card = shape(question={"type": "string"}, answer={"type": "string"}, quote={"type": "string", "description": "The exact words in the notes that prove the answer"})
    reply = ask(f"Write {count} flashcards from these notes. One idea each, answers under 12 words.\n\n{notes}", PRACTICE, **as_json(cards={"type": "array", "items": card}))
    return json.loads(text_of(reply))["cards"]


def proven(cards, notes):
    """Keep only the cards whose quote is really in the notes."""
    flat = " ".join(notes.split()).lower()
    return [card for card in cards if card["quote"].strip() and " ".join(card["quote"].split()).lower() in flat]


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "data" / "lesson.md"
    notes = path.read_text(encoding="utf-8")
    cards = make(notes, 4)
    good = proven(cards, notes)
    for card in good:
        print(f"Q: {card['question']}\nA: {card['answer']}\n")
    if len(good) < len(cards):
        print(f"Dropped {len(cards) - len(good)}: its proof isn't in your notes.")
    with open("cards.csv", "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows([card["question"], card["answer"]] for card in good)
    print("Saved cards.csv. Import it into Anki or Quizlet.")


if __name__ == "__main__":
    run(main)
