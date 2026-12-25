"""Ask a spreadsheet a question:  python 8_ask_data.py "Which city sold the most?" data/sales.csv"""
import csv
import json
import sqlite3
import sys
from pathlib import Path

from helper import as_json, ask, run, text_of

PRACTICE = ["SELECT town, SUM(count * price) AS total FROM data GROUP BY town ORDER BY total DESC",  # Wrong on purpose: there is no "town".
            "SELECT city, SUM(count * price) AS total FROM data GROUP BY city ORDER BY total DESC"]
READ = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        head, *rows = csv.reader(file)
    data = sqlite3.connect(":memory:")
    names = ", ".join('"' + name.replace('"', '""') + '" NUMERIC' for name in head)  # NUMERIC: numbers act as numbers, words stay words.
    data.execute(f"CREATE TABLE data ({names})")
    data.executemany(f"INSERT INTO data VALUES ({', '.join('?' * len(head))})", rows)
    # From here on, only reading works. The database refuses anything else, whatever the model writes.
    data.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in READ else sqlite3.SQLITE_DENY)
    return data, head


def answer(data, head, question, show=lambda line: None, tries=3):
    first = data.execute("SELECT * FROM data LIMIT 2").fetchall()
    history = [{"role": "user", "content": f"SQLite table: data. Columns: {', '.join(head)}. First rows: {first}\nWrite one SELECT that answers: {question}"}]
    for attempt in range(tries):
        reply = ask(history, json.dumps({"sql": PRACTICE[min(attempt, 1)]}), **as_json(sql={"type": "string"}))
        sql = json.loads(text_of(reply))["sql"]
        show(f"  {sql}")
        try:
            cursor = data.execute(sql)
            return [column[0] for column in cursor.description], cursor.fetchmany(20)
        except sqlite3.Error as problem:
            show(f"  -> {problem}. Trying again.")
            history += [*reply, {"role": "user", "content": f"That failed: {problem}. Fix it."}]
    sys.exit("It couldn't write a working query. Ask in another way.")


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "Which city sold the most, in rupees?"
    data, head = load(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).parent / "data" / "sales.csv")
    print(question)
    columns, rows = answer(data, head, question, print)
    print()
    for row in [columns, *rows]:
        print("  ".join(f"{str(value):<12}" for value in row).rstrip())


if __name__ == "__main__":
    run(main)
