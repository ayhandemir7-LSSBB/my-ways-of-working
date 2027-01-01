"""Guard: runs before the tool calls of Claude Code and Codex and blocks what cannot be undone.

Reads the call as JSON from stdin. Exit code 2 blocks it and shows the reason, exit code 0 lets it through.
Uses only the standard library, so it runs with any Python from 3.9 on.
It is a seatbelt, not a wall: it stops accidents, not somebody who wants to get around it.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

MAIN = {"main", "master"}
WORD = r"(?:\"[^\"]*\"|'[^']*'|[^\s;|&<>]+)"  # one word or one quoted text

# "git", its own options such as -C path, the command, and its words up to the next ; | & or line end
GIT = re.compile(
    rf"\bgit((?:[ \t]+(?:(?:-[cC]|--git-dir|--work-tree|--namespace)(?:[ \t]+|=){WORD}|-[-\w]+(?:={WORD})?))*)"
    rf"[ \t]+([a-z][\w-]*)((?:[ \t]+{WORD})*)"
)
# only with the owner's yes: merge, change or delete a repo, delete something on GitHub
OWNER = re.compile(r"\bgh\s+(?:pr\s+merge|repo\s+(?:delete|edit|archive|rename))\b|\bgh\s+api\b[^;|&\n]*(?:/merge\b|\bDELETE\b)")
DELETE_FOLDER = re.compile(
    r"(?<!git )\brm\s(?:[^;|&\n]*\s)?(?:-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)(?!\S)|\bfind\b.*\s-delete\b|\brmtree\s*\("
)
ENV_FILE = re.compile(r"(?<![\w.])\.env(?!\.example)(?![\w-])", re.IGNORECASE)
# a recursive grep over the whole folder would print the keys too
GREP_ALL = re.compile(r"\bgrep\s(?:[^;|&\n]*\s)?(?:-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)\s[^;|&\n]*\s\./?(?=\s|$)")
PATCH_FILE = re.compile(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+)$", re.MULTILINE)

SECRET = ".env holds the keys and is off limits"


def is_env_file(path):
    name = Path(str(path).strip()).name.lower()
    return name.startswith(".env") and name != ".env.example"


def branch(folder):
    """Name of the current branch. Empty if there is no repo or no first commit yet."""
    done = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=folder, capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ""


def git_folder(before, options, folder):
    """The folder git works in, after `cd path` and `-C path`."""
    moves = re.findall(rf"\bcd[ \t]+({WORD})", before)[-1:] + re.findall(rf"-C[ \t]+({WORD})", options)
    for path in moves:
        target = Path(folder, os.path.expanduser(path.strip("\"'")))
        folder = target if target.is_dir() else folder
    return folder


def check_git(command, words, folder):
    """Return the reason to block a git command, or an empty string."""
    flags = [word for word in words if word.startswith("-")]
    others = [word for word in words if not word.startswith("-")]
    short = "".join(flag[1:] for flag in flags if not flag.startswith("--"))  # -fd counts as f and d

    if command == "commit" and branch(folder) in MAIN:
        return "you are on main. Start a branch first: git switch -c card/<ID>"
    if command == "push":
        if "f" in short or "d" in short or any(word.startswith(("+", ":")) for word in others) or any(
                flag.startswith(("--force", "--delete", "--mirror", "--all")) for flag in flags):
            return "a push may not overwrite or delete anything on GitHub"
        for target in others if len(others) > 1 else [*others, "HEAD"]:  # without a target git pushes the current branch
            target = target.split(":")[-1].replace("refs/heads/", "")
            if target in MAIN or (target == "HEAD" and branch(folder) in MAIN):
                return "nothing goes to main directly. Push your branch and open a pull request"
    if (command == "reset" and "--hard" in flags) or (command in ("checkout", "restore") and "." in others):
        return "this throws away changes that are not committed yet"
    if command == "clean" and ("f" in short or "--force" in flags):
        return "this deletes new files that are not committed yet"
    if (command == "branch" and "D" in short) or (command == "stash" and others[:1] in (["drop"], ["clear"])):
        return "this deletes work that may be nowhere else"
    return ""


def check_command(command, folder):
    """Return the reason to block a shell command, or an empty string."""
    command = command.replace("\\\n", " ")
    if ENV_FILE.search(command):
        return SECRET
    if GREP_ALL.search(command) and "--exclude" not in command and Path(folder, ".env").exists():
        return SECRET + ". This grep would print it too. Use git grep"
    if DELETE_FOLDER.search(command):
        return "deleting whole folders is for the owner"
    for found in GIT.finditer(command):
        options, name, rest = found.groups()
        words = [word.strip("\"'()`") for word in re.findall(WORD, rest)]
        if "$" in rest or "`" in rest:
            words.append("HEAD")  # a calculated name can be the current branch
        reason = check_git(name, words, git_folder(command[:found.start()], options, folder))
        if reason:
            return reason
    return ""


def check(call):
    """Return the reason to block a tool call, or an empty string."""
    tool, data = call.get("tool_name", ""), call.get("tool_input") or {}
    command = data.get("command") or ""
    command = command if isinstance(command, str) else " ".join(command)
    if tool == "apply_patch":  # Codex changes files with a patch
        return SECRET if any(is_env_file(path) for path in PATCH_FILE.findall(command)) else ""
    if command:
        return check_command(command, call.get("cwd") or os.getcwd())
    paths = [data.get(key) for key in ("file_path", "notebook_path", "path", "glob")]
    return SECRET if any(path and is_env_file(path) for path in paths) else ""


def main():
    try:
        call = json.load(sys.stdin)
        reason = check(call)
        needs_owner = OWNER.search(str((call.get("tool_input") or {}).get("command", "")))
    except Exception as error:  # a broken guard must block, not let through
        reason, needs_owner = f"the guard could not read the call ({type(error).__name__})", None
    if needs_owner and not reason:
        if os.environ.get("CLAUDE_PROJECT_DIR"):  # Claude Code can ask the owner right here
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse", "permissionDecision": "ask",
                "permissionDecisionReason": "Only with the owner's yes."}}))
            return 0
        reason = "only the owner merges, deletes or changes settings on GitHub. Ask, then the owner does it there"
    if reason:
        print(f"guard: BLOCKED: {reason}. Only a text that mentions this? Put it into a file.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
