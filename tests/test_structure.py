"""Keeps the repo in order: same folders everywhere, a spec for every card, short rules, no secrets."""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUS = {"To do", "In progress", "Review", "Blocked", "Done"}
# private keys and the keys of OpenAI, Anthropic, GitHub, Google, AWS and Slack
KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY|\b(?:sk-[\w-]{20,}|gh[pousr]_\w{30,}|github_pat_\w{30,}|AIza[\w-]{30,}|AKIA[A-Z0-9]{16}|xox[abpr]-[\w-]{10,})")
PRIVATE_FILE = re.compile(r"(^|/)\.env(?!\.example$)|\.(db|sqlite3?|xlsx?|pem|key)$", re.IGNORECASE)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def files():
    """All files that are in git or would be added by the next commit."""
    command = ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    names = subprocess.run(command, cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    return [name for name in names if name and (ROOT / name).is_file()]


def cards():
    """The rows of the board as [card, status, next step, spec]."""
    rows = [[cell.strip() for cell in line.strip("| \n").split("|")] for line in read("board.md").splitlines() if line.startswith("| [")]
    return [[re.sub(r"\[(.+?)\]\(.+", r"\1", row[0]), *row[1:], re.search(r"\((.+?)\)", row[0])[1]] for row in rows if len(row) == 3]


class Structure(unittest.TestCase):
    def test_every_folder_is_in_the_table_of_the_rules(self):
        table = read("AGENTS.md").split("## Folders")[1].split("\n## ")[0]
        known = set(re.findall(r"`([\w.-]+)/`", table))
        found = {name.split("/")[0] for name in files() if "/" in name}
        self.assertEqual(found - known, set(), "Use a folder from AGENTS.md, or ask the owner and add a row there.")

    def test_every_card_has_a_spec_and_every_spec_a_card(self):
        on_board = {card[-1] for card in cards()}
        specs = {name for name in files() if name.startswith("specs/")}
        self.assertEqual(on_board ^ specs, set(), "The board and the folder specs/ do not match.")

    def test_every_spec_has_its_five_parts(self):
        for name in files():
            # the maps and questions of /wayfinder have a form of their own
            if name.startswith("specs/") and not re.search(r"^(Type:|## Fog)", read(name), re.M):
                for part in ("**Goal:**", "**Input:**", "**Output:**", "## Done when", "## Not in scope"):
                    with self.subTest(spec=name, part=part):
                        self.assertIn(part, read(name))

    def test_every_status_is_one_of_the_five(self):
        self.assertEqual({card[1] for card in cards()} - STATUS, set())

    def test_the_kickoff_leaves_no_gap(self):
        status = next((card[1] for card in cards() if card[0] == "START-01"), "To do")
        project = read("AGENTS.md").split("## Project")[1].split("\n## ")[0]
        if status in ("Review", "Done"):
            self.assertNotRegex(project, r"<[^>]+>", "Fill in the project part of AGENTS.md.")

    def test_the_rules_stay_short(self):
        # Every agent pays for these files with tokens, each time it starts.
        for name, limit in {"AGENTS.md": 130, "CLAUDE.md": 200, "docs/agents/task.md": 30}.items():
            self.assertLessEqual(len(read(name).splitlines()), limit, name)

    def test_the_limit_of_steps_is_the_same_in_the_setting_and_in_the_words(self):
        for agent in ("planner", "builder", "reviewer"):  # Claude Code obeys the setting, Codex reads only the words
            setting, words = read(f".claude/agents/{agent}.md").split("---\n", 2)[1:]
            limit = re.search(r"^maxTurns: (\d+)$", setting, re.M)
            self.assertTrue(limit and f"You have {limit[1]} steps" in words, agent)

    def test_claude_code_and_codex_have_the_same_agents(self):
        claude = {file.stem for file in (ROOT / ".claude/agents").glob("*.md")}
        codex = {file.stem for file in (ROOT / ".codex/agents").glob("*.toml")}
        self.assertEqual(claude, codex)

    def test_no_keys_and_no_private_files(self):
        found = [name for name in files() if PRIVATE_FILE.search(name)]
        for name in files():
            if KEY.search((ROOT / name).read_bytes().decode("utf-8", errors="ignore")):
                found.append(name)
        self.assertEqual(found, [], "Take these out before you commit. A key that was online must be replaced.")


if __name__ == "__main__":
    unittest.main()
