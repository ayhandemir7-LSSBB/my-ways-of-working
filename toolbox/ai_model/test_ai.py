"""The door to the AI model, without the internet: a small server plays OpenAI. Goes into tests/ together with ai.py."""
import json
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

from backend import ai


class PlayedOpenAI(BaseHTTPRequestHandler):
    reply, code, seen, pause = {"language": "de"}, 200, [], 0

    def do_POST(self):
        self.seen.append(json.loads(self.rfile.read(int(self.headers["content-length"]))))
        time.sleep(self.pause)
        text = {"type": "output_text", "text": json.dumps(self.reply), "annotations": []}
        answer = {"id": "r", "object": "response", "created_at": 0, "model": "m", "status": "completed", "error": None, "tools": [],
                  "output": [{"type": "message", "id": "m", "role": "assistant", "status": "completed", "content": [text]}],
                  "usage": {"input_tokens": 1_000_000, "output_tokens": 100_000, "total_tokens": 1_100_000}}
        body = json.dumps(answer if self.code == 200 else {"error": {"message": "a private text", "code": "bad"}}).encode()
        self.send_response(self.code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


class Ai(unittest.TestCase):
    def setUp(self):
        server = HTTPServer(("127.0.0.1", 0), PlayedOpenAI)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        folder = tempfile.TemporaryDirectory()
        settings = {"OPENAI_API_KEY": "test", "AI_MODEL": "test-model", "AI_PRICE": "1,10", "AI_BUDGET_USD": "3",
                    "OPENAI_BASE_URL": f"http://127.0.0.1:{server.server_port}"}
        for change in (patch.dict("os.environ", settings), patch.object(ai, "COSTS", Path(folder.name) / "cost.json"), patch("builtins.print")):
            change.start()
            self.addCleanup(change.stop)
        self.addCleanup(folder.cleanup)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        PlayedOpenAI.code, PlayedOpenAI.seen, PlayedOpenAI.pause = 200, [], 0

    def test_the_answer_has_the_fields_and_the_cost_is_counted(self):
        self.assertEqual(ai.ask("Find the language.", "Guten Tag", {"language": ["de", "en"]}), {"language": "de"})
        sent = PlayedOpenAI.seen[0]
        self.assertEqual(sent["text"]["format"]["schema"]["properties"], {"language": {"type": "string", "enum": ["de", "en"]}})
        self.assertIs(sent["store"], False)
        self.assertEqual(ai.status()["usd"], 2)  # one million in at 1 dollar, 100,000 out at 10 dollars

    def test_the_key_alone_is_enough(self):
        with patch.dict("os.environ", AI_MODEL="", AI_PRICE=""):
            ai.ask("", "", {"language": str})
        self.assertEqual((PlayedOpenAI.seen[0]["model"], PlayedOpenAI.seen[0]["reasoning"]), (ai.MODEL, {"effort": "low"}))
        self.assertNotIn("temperature", PlayedOpenAI.seen[0])  # OpenAI refuses it when the model thinks
        self.assertAlmostEqual(ai.status()["usd"], 0.15)  # one million in at 0.10, 100,000 out at 0.50

    def test_another_model_without_a_price_counts_too_much_and_not_too_little(self):
        with patch.dict("os.environ", AI_PRICE="", AI_BUDGET_USD=""):
            ai.ask("", "", {"language": str})
            self.assertEqual((ai.status()["usd"], ai.status()["limit"]), (15, 5))

    def test_the_limit_and_the_switch_stop_the_next_request(self):
        ai.ask("", "", {"language": str})
        ai.switch(False)
        self.assertIn("switched off", ai.off())
        ai.switch(True)
        ai.ask("", "", {"language": str})  # now 4 of 3 dollars
        with self.assertRaisesRegex(ai.AiOff, "limit of 3 dollars"):
            ai.ask("", "", {"language": str})
        self.assertEqual(len(PlayedOpenAI.seen), 2)

    def test_a_problem_becomes_a_plain_text_without_details(self):
        PlayedOpenAI.code = 400
        with self.assertRaises(ai.AiOff) as problem:
            ai.ask("", "", {"language": str})
        self.assertNotIn("private", str(problem.exception))
        with patch.dict("os.environ", OPENAI_API_KEY=""):
            self.assertEqual(ai.off(), "The AI is not set up.")

    def test_an_answer_that_comes_too_late_still_counts(self):
        PlayedOpenAI.pause = .5
        with patch.object(ai, "WAIT", .1), self.assertRaisesRegex(ai.AiOff, "took too long"):
            ai.ask("", "", {"language": str})
        self.assertGreater(ai.status()["usd"], 0)


if __name__ == "__main__":
    unittest.main()
