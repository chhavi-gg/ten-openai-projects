"""Describe a photo for people who can't see it:  python 4_photo_words.py photo.jpg"""
import base64
import html
import json
import mimetypes
import sys
from pathlib import Path

from helper import as_json, ask, run, text_of

PRACTICE = json.dumps({"short": "Yellow mug beside a blue notebook on a wooden desk", "long": "A yellow mug stands on a wooden desk, to the left of a closed blue notebook. A pencil lies across the notebook."})


def describe(path):
    kind = mimetypes.guess_type(path)[0] or "image/jpeg"
    picture = f"data:{kind};base64,{base64.b64encode(Path(path).read_bytes()).decode()}"
    message = [{"role": "user", "content": [
        {"type": "input_text", "text": "Describe this picture for someone who can't see it. Short: under 15 words. Long: two sentences. Say only what is visible."},
        {"type": "input_image", "image_url": picture}]}]
    return json.loads(text_of(ask(message, PRACTICE, **as_json(short={"type": "string"}, long={"type": "string"}))))


def tag(path, words):
    return f'<img src="{html.escape(Path(path).name)}" alt="{html.escape(words)}">'  # escape, so a quote mark can't break the page.


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "data" / "desk.png"
    if not path.is_file():
        sys.exit(f"Can't find {path}")
    words = describe(path)
    print(f"{words['long']}\n\nFor your web page:\n{tag(path, words['short'])}")


if __name__ == "__main__":
    run(main)
