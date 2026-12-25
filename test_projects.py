"""Checks all ten projects. Needs no key: a small stand-in plays the part of OpenAI."""
import importlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
os.environ.pop("OPENAI_API_KEY", None)
sys.path.insert(0, str(HERE))
load = importlib.import_module
helper = load("helper")
try:
    import openai
except ImportError:
    openai = None


class StandIn(BaseHTTPRequestHandler):
    seen = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.seen.append((self.path, body))
        key, status = self.headers["Authorization"], 200
        base = {"id": "r1", "object": "response", "created_at": 1, "model": "x", "status": "completed", "parallel_tool_calls": True, "tool_choice": "auto", "tools": [],
                "usage": {"input_tokens": 5, "output_tokens": 7, "total_tokens": 12}}
        if key.endswith("wrong"):
            status, reply = 401, {"error": {"message": "Incorrect API key"}}
        elif key.endswith("cut"):
            reply = {**base, "status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"}, "output": []}
        elif body.get("tools") and isinstance(body["input"], list) and len(body["input"]) == 1:
            reply = {**base, "output": [{"type": "reasoning", "id": "rs1", "summary": [], "encrypted_content": "secret"},
                                        {"type": "function_call", "id": "f1", "call_id": "c1", "name": "split", "status": "completed",
                                         "arguments": json.dumps({"total": 100, "tip_percent": 0, "shares": [{"name": "A", "share": 1}, {"name": "B", "share": 2}]})}]}
        else:
            reply = {**base, "output": [{"type": "message", "id": "m1", "role": "assistant", "status": "completed", "content": [{"type": "output_text", "text": "Hello from the stand-in", "annotations": []}]}]}
        data = json.dumps(reply).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


class Projects(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)

    def script(self, name, **env):
        return subprocess.run([sys.executable, str(HERE / name)], capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL,
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **env}, timeout=60)

    def test_1_to_9_run_without_a_key(self):
        names = [path.name for path in sorted(HERE.glob("[1-9]_*.py"))]
        self.assertEqual(len(names), 9)
        with ThreadPoolExecutor(4) as pool:
            for name, result in zip(names, pool.map(self.script, names)):
                with self.subTest(name):
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertTrue(result.stdout.strip())
                    self.assertIn("Practice mode", result.stderr)

    @unittest.skipUnless(openai, "needs: python -m pip install openai")
    def test_real_requests_and_errors(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), StandIn)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}"
        self.assertIn("Hello from the stand-in", self.script("1_rewrite.py", OPENAI_API_KEY="test", OPENAI_BASE_URL=url).stdout)
        path, body = StandIn.seen[-1]
        self.assertEqual((path, body["model"], body["store"]), ("/responses", "gpt-6.2-sol", False))
        self.assertIn("said no (401)", self.script("1_rewrite.py", OPENAI_API_KEY="wrong", OPENAI_BASE_URL=url).stderr)
        self.assertIn("cut off (max_output_tokens)", self.script("1_rewrite.py", OPENAI_API_KEY="cut", OPENAI_BASE_URL=url).stderr)
        result = self.script("5_split_bill.py", OPENAI_API_KEY="test", OPENAI_BASE_URL=url)
        self.assertIn("₹33.34", result.stdout, result.stderr)
        sent = StandIn.seen[-1][1]["input"]
        self.assertEqual([item.get("type") for item in sent], [None, "reasoning", "function_call", "function_call_output"])
        self.assertEqual((sent[1]["encrypted_content"], sent[3]["call_id"]), ("secret", "c1"))

    def test_shapes_follow_the_strict_rules(self):
        def check(node):
            if isinstance(node, dict):
                if node.get("type") == "object":
                    self.assertEqual((sorted(node["required"]), node["additionalProperties"]), (sorted(node["properties"]), False))
                for value in node.values():
                    check(value)
        check(helper.as_json(rows={"type": "array", "items": helper.shape(a={"type": "string"})}))
        check(load("5_split_bill").TOOL)

    def test_2_a_missing_review_is_noticed(self):
        with self.assertRaises(SystemExit):
            load("2_sort_reviews").sort(["one", "two"])

    def test_3_cards_need_proof(self):
        cards = [{"quote": "The sky  IS blue"}, {"quote": "Grass is green"}, {"quote": ""}]
        self.assertEqual(load("3_flashcards").proven(cards, "Today the sky\nis blue."), cards[:1])

    def test_4_safe_tag(self):
        self.assertIn("a &quot;big&quot; cat", load("4_photo_words").tag("cat.jpg", 'a "big" cat'))

    def test_5_no_money_is_lost(self):
        split = load("5_split_bill").split
        owed = split(100, 0, [{"name": n, "share": 1} for n in "ABC"])
        self.assertEqual(owed, {"A": "₹33.34", "B": "₹33.33", "C": "₹33.33"})
        self.assertIn("error", split(100, 0, []))
        self.assertIn("error", split(100, 0, [{"name": "A", "share": -1}, {"name": "B", "share": 5}]))

    def test_6_groups(self):
        same = load("6_same_question").groups(["Where is my order?", "Do you ship to Nepal?", "Where is my order now?"])
        self.assertEqual([len(group) for group in same], [2, 1])

    def test_7_links(self):
        self.assertEqual(load("7_search_web").search("?")[1], {"https://example.com/news": "An example source"})

    def test_8_the_database_only_allows_reading(self):
        ask_data = load("8_ask_data")
        data, head = ask_data.load(HERE / "data" / "sales.csv")
        self.assertEqual(ask_data.answer(data, head, "?")[1][0], ("Delhi", 4515))
        for bad in ["DROP TABLE data", "DELETE FROM data", "ATTACH 'x.db' AS x", "PRAGMA user_version = 5", "SELECT 1; DROP TABLE data"]:
            with self.subTest(bad), self.assertRaises((ask_data.sqlite3.Error, ask_data.sqlite3.Warning)):
                data.execute(bad)
        self.assertEqual(data.execute("SELECT count(*) FROM data").fetchone(), (8,))

    def test_9_marks(self):
        right = load("9_compare_models").right
        self.assertTrue(right(" No. ", "no"))
        self.assertFalse(right("Not sure", "no"))

    def test_10_quiz(self):
        app = load("10_quiz_app")
        send = lambda path, **body: app.respond(path, json.dumps(body).encode())
        status, quiz = send("/quiz", topic="planets")
        self.assertEqual(status, 200)
        self.assertNotIn("right", json.dumps(quiz))
        self.assertEqual(send("/mark", id=quiz["id"], picks=[1, 0, 0])[1]["score"], 2)
        self.assertEqual([send("/mark", id="x", picks=[])[0], send("/mark", id=quiz["id"], picks=[1])[0], send("/mark", id=[], picks=[])[0], send("/quiz", topic=5)[0],
                          app.respond("/quiz", b"[]")[0], send("/other")[0]], [404, 400, 400, 400, 400, 404])
        self.assertEqual([send("/quiz", topic="planets")[0] for _ in range(6)][-1], 429)
        with mock.patch.object(app, "ask", side_effect=helper.Stopped("secret detail")), mock.patch.object(app, "recent", []):
            self.assertEqual(send("/quiz", topic="planets"), (502, {"error": "The model didn't answer. Try again."}))


if __name__ == "__main__":
    unittest.main()
