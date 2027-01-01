"""Measures an answer of the app against the golden set: cases with the right answer and the reason.

Run it before and after every change of a prompt, a model or a rule:  python evaluate.py "prompt v2"
Without LangSmith the results are in outputs/. With LANGSMITH_API_KEY they are also there, to compare versions side by side.
Put it to use: golden_set.csv into data/ (real cases into private/), this file into tests/ or the root. Change answer().
"""
import csv
import hashlib
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
SET = ROOT / "golden_set.csv"
OUT = ROOT / "outputs"


def answer(text):
    """Call the real function of the app here. This example uses a written rule."""
    words = text.lower()
    return "return" if "back" in words else "order" if "order" in words else "other"


def run(name):
    """One row per case: what came out, whether it is right and how long it took."""
    rows = list(csv.DictReader(SET.open(encoding="utf-8")))
    for row in rows:
        start = time.perf_counter()
        row["got"] = answer(row["text"])
        row["right"] = row["got"] == row["expected"]
        row["seconds"] = round(time.perf_counter() - start, 2)
    OUT.mkdir(exist_ok=True)
    with (OUT / f"{name.replace(' ', '_')}.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, rows[0])
        writer.writeheader()
        writer.writerows(rows)
    return rows


def report(name, rows):
    """The score for all cases and for each kind, then the mistakes. They say more than the score."""
    right = sum(row["right"] for row in rows)
    print(f"{name}: {right} of {len(rows)} right ({right / len(rows):.0%}), slowest {max(row['seconds'] for row in rows)} s")
    for kind in sorted({row["expected"] for row in rows}):
        part = [row for row in rows if row["expected"] == kind]
        print(f"  {kind}: {sum(row['right'] for row in part)} of {len(part)}")
    for row in rows:
        if not row["right"]:
            print(f"  Wrong: {row['text'][:60]!r} is {row['expected']}, not {row['got']}. {row['why']}")


def to_langsmith(name):
    """The same cases as an experiment in LangSmith. The texts of the cases go there, so no private ones without the owner's yes."""
    from langsmith import Client
    # a changed set gets a new name: only runs with the same cases can be compared
    client, title = Client(), "golden-set-" + hashlib.sha256(SET.read_bytes()).hexdigest()[:8]
    if not client.has_dataset(dataset_name=title):
        cases = list(csv.DictReader(SET.open(encoding="utf-8")))
        data = client.create_dataset(title)
        client.create_examples(dataset_id=data.id, examples=[{"inputs": {"text": c["text"]}, "outputs": {"expected": c["expected"]}} for c in cases])

    def right(outputs, reference_outputs):
        return outputs["got"] == reference_outputs["expected"]

    client.evaluate(lambda inputs: {"got": answer(inputs["text"])}, data=title, evaluators=[right], experiment_prefix=name)


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    name = sys.argv[1] if len(sys.argv) > 1 else "test run"
    report(name, run(name))
    if os.getenv("LANGSMITH_API_KEY"):
        to_langsmith(name)
