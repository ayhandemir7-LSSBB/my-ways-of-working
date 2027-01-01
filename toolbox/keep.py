"""Keeps only the tools this project uses, at the kick-off:  python3 toolbox/keep.py gradio neon docker_render

Deletes the folders of all other tools and their rows in toolbox/README.md.
Back again:  git restore --source=HEAD --staged --worktree toolbox
"""
import re
import shutil
import sys
from pathlib import Path

TOOLBOX = Path(__file__).resolve().parent
tools = {guide.parent.name for guide in TOOLBOX.glob("*/guide.md")}
keep = set(sys.argv[1:])
if not keep or keep - tools:
    sys.exit(f"{'Not a tool: ' + ', '.join(sorted(keep - tools)) + '. ' if keep else ''}Name the tools to keep: {', '.join(sorted(tools))}")

page = TOOLBOX / "README.md"
rows = page.read_text(encoding="utf-8").splitlines(keepends=True)
page.write_text("".join(row for row in rows if not (found := re.search(r"\]\((\w+)/guide\.md\)", row)) or found[1] in keep), encoding="utf-8")
for tool in tools - keep:
    shutil.rmtree(TOOLBOX / tool)
print(f"Kept: {', '.join(sorted(keep))}. Deleted: {', '.join(sorted(tools - keep)) or 'nothing'}.")
