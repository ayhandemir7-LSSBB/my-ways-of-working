"""The guard and the automatic log of Claude Code and Codex. Everything runs in a throwaway git repo."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1] / ".claude" / "hooks"


def load(name):
    spec = importlib.util.spec_from_file_location(name, HOOKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guard, log = load("guard"), load("log")

BLOCKED_ANYWHERE = """
git push origin main
git push origin HEAD:main
git push origin card/A-1:refs/heads/main
git push -u origin master
git push --force
git push -f origin card/A-1
git push -fu origin card/A-1
git push --force-with-lease
git push origin +card/A-1
git push origin --delete card/A-1
git push origin :card/A-1
git push --all
cd x && git push origin main
git -C 'a b' push origin main
git -c a=b push origin main
bash -c "git push origin main"
git commit -m "ok" && git push origin main
git push origin main 2>&1 | tail -3
git push 'origin' "main"
git push --repo=origin main
(cd x; /usr/bin/git push -q origin main)
git reset --hard HEAD~1
git checkout -- .
git restore .
git clean -fd
git branch -D card/A-1
git stash drop
git stash drop stash@{1}
rm -rf folder
rm -f -r folder
rm folder -R
rm --recursive x
find . -name x -delete
python -c "import shutil; shutil.rmtree('x')"
cat .env
cat ./.ENV
cp .env copy.txt
git add .env
cat .env.local
grep -rn KEY .
""".strip().split("\n") + ["git push \\\n  origin main", "git status\ngit push origin main"]

ALLOWED_ON_A_BRANCH = """
git status
git push
git push -u origin card/A-1
git push origin HEAD
git commit -m "Docs: why git push origin main is blocked"
git log --oneline main
git merge origin/main
git merge-base a b
git switch main
git checkout -- one_file.py
git restore one_file.py
git reset one_file.py
git diff --name-only origin/main -- app.py
rm file.txt
rm -f file.txt
cat .env.example
node -e "console.log(process.env.HOME)"
grep -rn KEY backend
git rm -r old_folder
git clean -n
git stash
git stash pop
git branch -d card/old
git push --dry-run origin card/A-1
git fetch -q origin main:refs/remotes/origin/main
docker run --rm -it image
grep -n "rm -r" docs/guide.md | head
python tests/run.py
""".strip().split("\n")


class Guard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.repo = Path(folder.name)
        (cls.repo / ".env").write_text("KEY=invented\n")
        for command in (["init", "-q", "-b", "main"], ["config", "user.name", "Test"], ["config", "user.email", "test@example.com"],
                        ["commit", "-q", "--allow-empty", "-m", "first"], ["switch", "-q", "-c", "card/A-1"]):
            subprocess.run(["git", *command], cwd=cls.repo, check=True)

    def on(self, branch):
        subprocess.run(["git", "switch", "-q", branch], cwd=self.repo, check=True)

    def reason(self, tool="Bash", **data):
        return guard.check({"tool_name": tool, "tool_input": data, "cwd": str(self.repo)})

    def test_dangerous_commands_are_blocked(self):
        self.on("card/A-1")
        for command in BLOCKED_ANYWHERE:
            with self.subTest(command):
                self.assertTrue(self.reason(command=command))

    def test_normal_work_goes_through(self):
        self.on("card/A-1")
        for command in ALLOWED_ON_A_BRANCH:
            with self.subTest(command):
                self.assertEqual(self.reason(command=command), "")

    def test_nothing_goes_to_main(self):
        self.on("main")
        for command in ("git commit -m x", "git push", "git push origin", "git push origin HEAD",
                        "git push origin $(git branch --show-current)", "git push origin `git branch --show-current`", f"cd {self.repo} && git commit -am x"):
            with self.subTest(command):
                self.assertTrue(self.reason(command=command))
        for command in ("git switch -c card/B-1 && git log", "git push origin card/A-1"):
            self.assertEqual(self.reason(command=command), "")

    def test_the_folder_of_another_repo_counts(self):
        self.on("main")
        call = {"tool_name": "Bash", "cwd": "/", "tool_input": {"command": f"git -C {self.repo} commit -m x"}}
        self.assertTrue(guard.check(call))

    def test_a_new_repo_may_get_its_first_commit(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=folder, check=True)
            self.assertEqual(guard.check({"tool_name": "Bash", "cwd": folder, "tool_input": {"command": "git commit -m first"}}), "")

    def test_the_file_with_the_keys_is_off_limits(self):
        for tool in ("Read", "Edit", "Write"):
            self.assertTrue(self.reason(tool, file_path=str(self.repo / ".env")))
            self.assertEqual(self.reason(tool, file_path=str(self.repo / ".env.example")), "")
        self.assertTrue(self.reason("Grep", pattern="KEY", path=str(self.repo / ".env")))
        self.assertTrue(self.reason("Grep", pattern="KEY", glob=".env*"))
        self.assertEqual(self.reason("Grep", pattern="KEY", path=str(self.repo)), "")

    def test_codex_patches(self):
        patch = "*** Begin Patch\n*** Update File: {}\n@@\n+text about .env and rm -rf x\n*** End Patch"
        self.assertTrue(self.reason("apply_patch", command=patch.format(".env")))
        self.assertTrue(self.reason("apply_patch", command="*** Begin Patch\n*** Update File: a\n*** Move to: x/.env\n*** End Patch"))
        self.assertEqual(self.reason("apply_patch", command=patch.format("docs/guide.md")), "")

    def call(self, text, **settings):
        environment = {key: value for key, value in os.environ.items() if key != "CLAUDE_PROJECT_DIR"}
        return subprocess.run([sys.executable, HOOKS / "guard.py"], input=text, text=True, capture_output=True, env={**environment, **settings})

    def test_exit_codes(self):
        good, bad = ({"tool_name": "Bash", "tool_input": {"command": command}} for command in ("ls", "rm -rf x"))
        self.assertEqual(self.call(json.dumps(good)).returncode, 0)
        blocked = self.call(json.dumps(bad))
        self.assertEqual(blocked.returncode, 2)
        self.assertIn("for the owner", blocked.stderr)
        self.assertEqual(self.call("no json").returncode, 2)

    def test_some_steps_on_github_need_the_owner(self):
        for command in ("gh pr merge 3 --merge", "gh api -X PUT repos/me/app/pulls/3/merge", "gh repo delete me/app", "gh api -X DELETE repos/me/app"):
            text = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
            claude = self.call(text, CLAUDE_PROJECT_DIR=str(self.repo))
            self.assertEqual(json.loads(claude.stdout)["hookSpecificOutput"]["permissionDecision"], "ask")
            self.assertEqual(claude.returncode, 0)
            self.assertEqual(self.call(text).returncode, 2)  # Codex cannot ask, so it is blocked there
        self.assertEqual(self.call(json.dumps({"tool_name": "Bash", "tool_input": {"command": "gh pr view 3"}})).returncode, 0)


class Log(unittest.TestCase):
    def test_the_line_reaches_the_log_of_the_project(self):
        with tempfile.TemporaryDirectory() as folder:
            shutil.copytree(HOOKS, Path(folder) / ".claude" / "hooks")
            (Path(folder) / "logs").mkdir()
            call = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}})
            subprocess.run([sys.executable, f"{folder}/.claude/hooks/log.py"], input=call, text=True, check=True)
            self.assertIn(" · Bash · ls\n", (Path(folder) / "logs" / "agent_log.md").read_text(encoding="utf-8"))

    def test_one_short_line_without_secrets(self):
        row = log.line({"tool_name": "Bash", "tool_input": {"command": "API_KEY=abc123 python\n  app.py " + "x" * 500}})
        self.assertRegex(row, r"^\d{4}-\d\d-\d\d \d\d:\d\d · supervisor · Bash · API_KEY=\*\*\* python app.py x+$")
        self.assertLess(len(row), 210)
        row = log.line({"tool_name": "Edit", "agent_type": "builder", "tool_input": {"file_path": f"{log.REPO}/app.py"}})
        self.assertTrue(row.endswith(" · builder · Edit · app.py"))

    def test_it_says_how_full_an_agent_was(self):
        with tempfile.TemporaryDirectory() as folder:
            transcript = Path(folder) / "agent.jsonl"
            for tokens, expected in ((84_000, "84,500 tokens"), (160_000, "160,500 tokens, TOO BIG")):
                rows = [{"message": {"usage": {"input_tokens": 1}}},
                        {"message": {"usage": {"input_tokens": 400, "cache_read_input_tokens": tokens, "output_tokens": 100}}}, {"type": "end"}]
                transcript.write_text("\n".join(map(json.dumps, rows)))
                row = log.line({"hook_event_name": "SubagentStop", "agent_type": "builder", "agent_transcript_path": str(transcript)})
                self.assertIn(f" · builder · finished · {expected}", row)
        self.assertIn("size unknown", log.line({"hook_event_name": "SubagentStop", "agent_type": "builder", "agent_transcript_path": None}))


if __name__ == "__main__":
    unittest.main()
