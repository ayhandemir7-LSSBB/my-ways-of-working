"""Builds demo/index.html: the real screens with invented answers. It needs no server and has no way to real data.

Put it to use: this file and answers.js into demo/, test_demo.py into tests/. Then  python demo/make_demo.py
Online: GitHub > Settings > Pages > Deploy from a branch > main. The address ends with /demo/.
"""
from pathlib import Path

DEMO = Path(__file__).resolve().parent
FRONTEND = DEMO.parent / "frontend"
TITLE = "Demo with invented data"


def read(*names):
    return "\n".join((FRONTEND / name).read_text(encoding="utf-8") for name in names)


def page():
    """The same files and the same order as in app.py, so the demo never looks different from the app."""
    return f"""<!DOCTYPE html>
<!-- Made by demo/make_demo.py. Change the files in frontend/ or answers.js, then run it again. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{TITLE}</title>
<style>{read("theme.css", "ui.css")}</style>
</head>
<body>
<div id="app" lang="en"></div>
<script>
{(DEMO / "answers.js").read_text(encoding="utf-8")}
const element = document.body, server = {{ command: async question => answer(question) }};
(() => {{
{read("icons.js", "ui.js", "app.js")}
}})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    (DEMO / "index.html").write_text(page(), encoding="utf-8")
    print("Written: demo/index.html")
