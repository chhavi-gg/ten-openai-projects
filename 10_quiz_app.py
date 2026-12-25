"""A quiz on any topic, on a web page:  python 10_quiz_app.py, then open http://localhost:8000"""
import json
import os
import secrets
import time
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from helper import as_json, ask, friendly, run, shape, text_of

PAGE = (Path(__file__).parent / "web" / "index.html").read_bytes()
PER_MINUTE, KEEP = 6, 200
recent, quizzes = [], OrderedDict()
PRACTICE = json.dumps({"questions": [
    {"question": "Which planet has the most mass?", "choices": ["Earth", "Jupiter", "Saturn"], "right": 1, "why": "Jupiter is heavier than all the other planets together."},
    {"question": "What gives Mars its red colour?", "choices": ["Rust", "Lava", "Plants"], "right": 0, "why": "Its dust is full of iron that has rusted."},
    {"question": "Which planet spins on its side?", "choices": ["Venus", "Mercury", "Uranus"], "right": 2, "why": "Uranus is tilted by about 98 degrees."}]})
TEXT = {"type": "string"}


def make(topic):
    question = shape(question=TEXT, choices={"type": "array", "items": TEXT}, right={"type": "integer", "description": "Place of the right choice, counting from 0"}, why=TEXT)
    reply = ask(f"Topic: {topic}", PRACTICE, instructions="Write a quiz of 3 questions on the topic, for a curious adult. 3 choices each, one clearly right.",
                **as_json(questions={"type": "array", "items": question}))
    questions = json.loads(text_of(reply))["questions"]
    if not questions or any(not 0 <= q["right"] < len(q["choices"]) for q in questions):
        raise ValueError("The quiz has no right answer")
    return questions


def new_quiz(body):
    topic = body["topic"].strip()
    if not 2 <= len(topic) <= 80:
        return 400, {"error": "Write a topic between 2 and 80 letters"}
    now = time.monotonic()
    recent[:] = [moment for moment in recent if now - moment < 60]
    if len(recent) >= PER_MINUTE:
        return 429, {"error": "Too many quizzes. Try again in a minute."}
    recent.append(now)
    questions, name = make(topic), secrets.token_urlsafe(8)
    quizzes[name] = questions
    while len(quizzes) > KEEP:
        quizzes.popitem(last=False)
    # The right answers stay here. Anything sent to the page can be read by the player.
    return 200, {"id": name, "questions": [{"question": q["question"], "choices": q["choices"]} for q in questions]}


def mark(body):
    questions, picks = quizzes.get(body["id"]), body["picks"]
    if not questions:
        return 404, {"error": "That quiz is gone. Start a new one."}
    if not isinstance(picks, list) or len(picks) != len(questions):
        return 400, {"error": "Answer every question"}
    return 200, {"score": sum(pick == q["right"] for pick, q in zip(picks, questions)), "answers": [{"right": q["right"], "why": q["why"]} for q in questions]}


def respond(path, raw):
    job = {"/quiz": new_quiz, "/mark": mark}.get(path)
    if not job:
        return 404, {"error": "Not found"}
    try:
        body = json.loads(raw)
        {"/quiz": lambda: body["topic"].strip, "/mark": lambda: (hash(body["id"]), body["picks"])}[path]()
    except (ValueError, KeyError, TypeError, AttributeError):
        return 400, {"error": "Something is missing"}
    try:
        return job(body)
    except Exception as problem:
        print(friendly(problem) or repr(problem))  # Details stay on the server.
        return 502, {"error": "The model didn't answer. Try again."}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send(200, "text/html; charset=utf-8", PAGE) if self.path == "/" else self.send(404, "text/plain", b"Not found")

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        if size > 5000:
            return self.send(413, "text/plain", b"Too long")
        status, answer = respond(self.path, self.rfile.read(size))
        self.send(status, "application/json", json.dumps(answer).encode())

    def send(self, status, kind, data):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", 8000))
    print(f"Open http://localhost:{port} (press Ctrl+C to stop)")
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    run(main)
