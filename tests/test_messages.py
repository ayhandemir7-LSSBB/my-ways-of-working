"""The communication board: short messages, one line each."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LOGS = Path(__file__).resolve().parents[1] / "logs"
sys.path.insert(0, str(LOGS))
import say


class Messages(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "messages.md"
        self.file.write_text("# Messages\n\n", encoding="utf-8")

    def test_one_line_with_time_card_and_sender(self):
        say.write("NEWS-03", "builder > reviewer", "Ready\nfor   review", self.file)
        last = self.file.read_text(encoding="utf-8").splitlines()[-1]
        self.assertRegex(last, r"^- \d{4}-\d\d-\d\d \d\d:\d\d · NEWS-03 · builder > reviewer · Ready for review$")

    def test_a_long_message_is_refused(self):
        say.write("NEWS-03", "builder", "x" * say.LIMIT, self.file)
        before = self.file.read_text(encoding="utf-8")
        with self.assertRaises(SystemExit):
            say.write("NEWS-03", "builder", "x" * (say.LIMIT + 1), self.file)
        self.assertEqual(self.file.read_text(encoding="utf-8"), before)

    def test_read_one_card_or_the_last_ten(self):
        for number in range(12):
            say.write("NEWS-03" if number == 0 else "NEWS-30", "builder", f"message {number}", self.file)
        self.assertEqual([re.sub(r".* · ", "", row) for row in say.read("NEWS-03", self.file)], ["message 0"])
        self.assertEqual(len(say.read(file=self.file)), 10)

    def test_the_command(self):
        shutil.copy(LOGS / "say.py", self.file.parent)

        def say_py(*words):
            done = subprocess.run([sys.executable, self.file.with_name("say.py"), *words], capture_output=True, text=True)
            return done.returncode, done.stdout

        self.assertEqual(say_py(), (0, "No messages yet.\n"))
        self.assertEqual(say_py("NEWS-03", "builder", "Done"), (0, ""))
        self.assertIn("NEWS-03 · builder · Done", say_py("NEWS-03")[1])
        self.assertEqual(say_py("NEWS-04")[1], "No messages yet.\n")
        self.assertEqual(say_py("NEWS-03", "no text")[0], 1)


if __name__ == "__main__":
    unittest.main()
