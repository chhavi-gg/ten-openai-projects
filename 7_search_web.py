"""Answers from today's web, with links:  python 7_search_web.py "What changed in space news this week?" """
import sys

from helper import ask, parts, run, text_of

EXAMPLE = "This is where a short, current answer goes. Every claim gets a link you can open."
PRACTICE = [{"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": EXAMPLE, "annotations": [
    {"type": "url_citation", "start_index": 0, "end_index": 48, "title": "An example source", "url": "https://example.com/news"}]}]}]


def search(question):
    items = ask(question, PRACTICE, instructions="Search the web first. Answer in at most 80 words. If sources disagree, say so.",
                tools=[{"type": "web_search"}], max_tool_calls=3)  # Each search costs money, so set a limit.
    links = {}
    for part in parts(items):
        for note in part.get("annotations", []):
            if note["type"] == "url_citation" and note["url"].startswith("https://"):
                links.setdefault(note["url"], note["title"])  # The same page is often used twice.
    return text_of(items), links


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "What is the biggest science news this week?"
    text, links = search(question)
    print(f"{question}\n\n{text}\n")
    if not links:
        print("It gave no sources, so check this yourself.")
    for number, (url, title) in enumerate(links.items(), 1):
        print(f"{number}. {title}\n   {url}")


if __name__ == "__main__":
    run(main)
