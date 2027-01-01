"""The demo page: it is up to date, and it answers like Python. Goes into tests/ together with the demo."""
import json
import subprocess
import unittest
from pathlib import Path

from backend import actions
from demo import make_demo

DEMO = Path(make_demo.__file__).parent
QUESTIONS = [{"action": "ideas", "word": " SPANISH "}, {"action": "add", "name": " "}, {"action": "add", "name": " New ", "audience": ""},
             {"action": "ideas", "word": ""}, {"action": "remove", "id": 99}, {"action": "remove", "id": 4}, {"action": "ideas"}]


class Demo(unittest.TestCase):
    def test_the_page_is_made_from_the_files_of_today(self):
        self.assertEqual((DEMO / "index.html").read_text(encoding="utf-8"), make_demo.page(), "Run: python demo/make_demo.py")

    def test_the_demo_answers_like_python(self):
        kept = [dict(idea) for idea in actions.IDEAS]
        self.addCleanup(lambda: actions.IDEAS.__setitem__(slice(None), kept))
        script = (DEMO / "answers.js").read_text(encoding="utf-8") + f"""
(async () => {{ const all = []; for (const question of {json.dumps(QUESTIONS)}) all.push(await answer(question)); console.log(JSON.stringify(all)); }})();"""
        demo = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)
        python = [json.loads(json.dumps(actions.command(question))) for question in QUESTIONS]
        for question, one, two in zip(QUESTIONS, demo, python):
            self.assertEqual(one, two, question)

    def test_every_action_has_an_answer(self):
        script = (DEMO / "answers.js").read_text(encoding="utf-8") + "\nconsole.log(JSON.stringify(Object.keys(ANSWERS)));"
        names = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(set(names), set(actions.ACTIONS))


if __name__ == "__main__":
    unittest.main()
