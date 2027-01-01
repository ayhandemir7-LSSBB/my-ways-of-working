"""The one door between the screens and Python: a screen sends {"action": ...} and shows the answer.

The actions of the starter app. The first real card replaces them, `command` stays.
"""
import json
import time
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "data" / "demo_ideas.json"
IDEAS = json.loads(DEMO.read_text(encoding="utf-8"))  # in memory only: a restart brings the demo data back


class Problem(Exception):
    """Something a person can solve. The text goes to the screen as it is."""


def ideas(word=""):
    """The ideas that contain the word. Upper and lower case do not matter."""
    word = word.strip().casefold()
    return {"ideas": [idea for idea in IDEAS if word in f"{idea['name']} {idea['audience']}".casefold()]}


def add(name="", audience=""):
    name, audience = name.strip(), audience.strip()
    if not name:
        raise Problem("Please write down the idea. A few words are enough.")
    IDEAS.insert(0, {"id": max([idea["id"] for idea in IDEAS], default=0) + 1, "name": name, "audience": audience or "everyone"})
    return {"saved": True}


def remove(id=0):
    found = [idea for idea in IDEAS if idea["id"] == id]
    if not found:
        raise Problem("This idea is already gone.")
    IDEAS.remove(found[0])
    return {"removed": True}


def slow_job():
    """Shows how a job with steps looks."""
    time.sleep(2.5)
    return {"text": f"{len(IDEAS)} ideas checked"}


ACTIONS = {"ideas": ideas, "add": add, "remove": remove, "slow_job": slow_job}


def command(payload):
    """Run one action. A Problem becomes {"error": text}, every other error stays in the log of the server."""
    payload = dict(payload)
    try:
        action = ACTIONS[payload.pop("action", "")]
        return action(**payload)
    except Problem as problem:
        return {"error": str(problem)}
    except Exception as error:
        print(f"{type(error).__name__} in command()", flush=True)  # no text, it can hold private data
        return {"error": "That did not work. Please try again."}
