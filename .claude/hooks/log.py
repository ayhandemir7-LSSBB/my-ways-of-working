"""Automatic log: one line in logs/agent_log.md per command, changed file and finished agent.

Runs after the tool calls of Claude Code and Codex. The log stays on this computer, see .gitignore.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LOG = REPO / "logs" / "agent_log.md"
TOKEN_LIMIT = 150_000  # the same limit as in CLAUDE.md
SECRET = re.compile(r"(\w*(?:key|token|password|secret)\w*\s*[=:]\s*)\S+", re.IGNORECASE)
COUNTED = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")


def context_size(transcript):
    """Tokens of an agent's last request: that is how full its context was. 0 if unknown."""
    size = 0
    try:
        for row in Path(transcript).expanduser().read_text(encoding="utf-8").splitlines():
            usage = (json.loads(row).get("message") or {}).get("usage")
            size = sum(usage.get(name) or 0 for name in COUNTED) if usage else size
    except (OSError, ValueError, AttributeError):
        pass  # Codex writes another format
    return size


def line(call):
    """Return the log line of one call."""
    who = call.get("agent_type") or ("Codex" if "turn_id" in call else "supervisor")
    tool, data = call.get("tool_name", ""), call.get("tool_input") or {}
    if call.get("hook_event_name") == "SubagentStop":
        size = context_size(call.get("agent_transcript_path") or "")
        tool, what = "finished", f"{size:,} tokens" if size else "size unknown"
        if size > TOKEN_LIMIT:
            what += ", TOO BIG: cut the next task smaller"
    else:
        what = data.get("file_path") or data.get("notebook_path") or data.get("command") or ""
    what = SECRET.sub(r"\1***", " ".join(str(what).replace(f"{REPO}/", "").split()))
    return f"{datetime.now():%Y-%m-%d %H:%M} · {who} · {tool} · {what[:160]}"


if __name__ == "__main__":
    with open(LOG, "a", encoding="utf-8") as log:
        log.write(line(json.load(sys.stdin)) + "\n")
