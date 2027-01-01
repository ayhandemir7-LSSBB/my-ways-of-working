"""Logic of the starter app. The first real card replaces it."""
import json
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "data" / "demo_ideas.json"


def load():
    return json.loads(DEMO.read_text(encoding="utf-8"))


def find(ideas, word):
    """Keep the ideas that contain the word. Upper and lower case do not matter."""
    word = word.strip().casefold()
    return [idea for idea in ideas if word in f"{idea['idea']} {idea['for']}".casefold()]
