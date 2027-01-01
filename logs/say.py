"""The communication board of the agents: short messages in logs/messages.md.

Write:  python3 logs/say.py NEWS-03 "builder > reviewer" "The filter is ready for review"
Read:   python3 logs/say.py NEWS-03     messages of one card
        python3 logs/say.py             the last ten messages
"""
import sys
from datetime import datetime
from pathlib import Path

FILE = Path(__file__).with_name("messages.md")
LIMIT = 200  # characters, so that every message stays short


def write(card, who, text, file=FILE):
    text = " ".join(text.split())
    if len(text) > LIMIT:
        sys.exit(f"Too long: {len(text)} characters, the limit is {LIMIT}. Details belong in the spec or the pull request.")
    with open(file, "a", encoding="utf-8") as board:
        board.write(f"- {datetime.now():%Y-%m-%d %H:%M} · {card} · {who} · {text}\n")


def read(card="", file=FILE):
    rows = [row for row in Path(file).read_text(encoding="utf-8").splitlines() if row.startswith("- ")]
    return [row for row in rows if f" · {card} · " in row] if card else rows[-10:]


if __name__ == "__main__":
    words = sys.argv[1:]
    if len(words) == 3:
        write(*words)
    elif len(words) < 2:
        print("\n".join(read(*words)) or "No messages yet.")
    else:
        sys.exit(__doc__)
