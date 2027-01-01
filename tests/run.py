"""Runs the checks side by side.

All of them:                  python3 tests/run.py
Only the part you change:     python3 tests/run.py app hooks     (words from the file names)
"""
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 180  # seconds, so that a hanging check fails instead of waiting forever
PYTHON = ROOT / ".venv" / "bin" / "python"  # the packages are there, so nobody has to activate anything first
PYTHON = str(PYTHON) if PYTHON.exists() else sys.executable
ALONE = {"test_hooks", "test_design"}  # slow files that run next to the others, not one after the other


def run(name, command):
    start = time.time()
    try:
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=LIMIT)
        good, output = done.returncode == 0, done.stdout + done.stderr
    except subprocess.TimeoutExpired:
        good, output = False, f"Stopped after {LIMIT} seconds."
    problems = "\n".join(line for line in output.splitlines() if not line.endswith("... ok"))
    print(f"{'PASS' if good else 'FAIL'}  {time.time() - start:5.1f} s  {name}" + ("" if good else "\n" + problems[-6000:]), flush=True)
    # a check that needs something this computer does not have, for example Chrome
    missing = set(re.findall(r"""skipped ['"](Needs .+?)['"]$""", output, re.M))
    return good, sum(map(int, re.findall(r"^Ran (\d+) tests?", output, re.M))), missing


words = set(sys.argv[1:])
chosen = [file for file in sorted((ROOT / "tests").glob("test_*.*")) if not words or words & set(file.stem.split("_"))]
python = [file.stem for file in chosen if file.suffix == ".py"]
screens = [file.stem for file in chosen if file.suffix == ".js"]

jobs = []
for group in [[name] for name in python if name in ALONE] + [[name for name in python if name not in ALONE]]:
    if group:
        jobs.append((", ".join(group), [PYTHON, "-m", "unittest", "-v", *(f"tests.{name}" for name in group)]))
jobs += [(name, ["node", f"tests/{name}.js"]) for name in screens]
if not jobs:
    sys.exit("No check has this word in its name.")

# One processor stays free. That was faster than using all of them.
with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 2) - 1)) as pool:
    results = list(pool.map(lambda job: run(*job), jobs))
failed = sum(not good for good, _, _ in results)
missing = sorted(set().union(*(names for _, _, names in results)))
print(f"{sum(count for _, count, _ in results)} Python tests and {len(screens)} screen checks. "
      + (f"{failed} FAILED." if failed else "All passed.")
      + (f" Some did NOT RUN here: {', '.join(missing)}." if missing else ""))
sys.exit(bool(failed))
