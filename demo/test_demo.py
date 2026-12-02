from contextlib import closing
from io import BytesIO
import json
import sqlite3
import unittest
from unittest.mock import patch

from demo.__main__ import HERE, database, evaluate, query, scripted
from demo.ollama import Ollama


class DemoTest(unittest.TestCase):
    def test_scripted_examples(self):
        cases = json.loads((HERE / "questions.json").read_text())
        with closing(database()) as connection:
            result = evaluate(connection, cases, scripted, "test", "", 1)
        runs = {run["case"]: run for run in result["runs"]}
        self.assertEqual(len(runs), 10)
        self.assertEqual(runs["orders-by-status"]["outcome"], "correct")
        self.assertEqual(runs["revenue-format"]["outcome"], "correct")
        self.assertEqual(runs["revenue-join"]["outcome"], "incorrect")
        self.assertEqual(runs["best-region"]["detail"], "targeted clarification")

    def test_fixture_rejects_writes(self):
        with closing(database()) as connection:
            with self.assertRaises(sqlite3.DatabaseError):
                query(connection, "DELETE FROM orders")
            self.assertEqual(query(connection, "SELECT COUNT(*) AS n FROM orders").iloc[0, 0], 7)

    @patch("demo.ollama.urlopen")
    def test_ollama_condition_sends_rules_and_seed(self, open_url):
        reply = {"action": "sql", "text": "SELECT COUNT(*) AS n FROM orders"}
        response = {"message": {"content": json.dumps(reply)}}
        open_url.return_value = BytesIO(json.dumps(response).encode())
        agent = Ollama("example-model", "http://127.0.0.1:11434", 0.3)
        self.assertEqual(agent({"question": "How many orders?"}, "Example rule", 2), reply)
        request = open_url.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertEqual(body["options"]["seed"], 2)
        self.assertIn("Example rule", body["messages"][0]["content"])
        self.assertEqual(body["messages"][1]["content"], "How many orders?")
