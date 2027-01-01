"""Draws one real screen in three looks, at phone size and side by side. Only for the choice, not for the app.

1. .venv/bin/python toolbox/looks/looks.py    copies the example into outputs/kickoff/ and draws it
2. Change the files there: screen.js is one real screen of this project with invented data, each .css is one look.
   The name of the file stands above the picture, so "B Library card.css" becomes "B Library card".
   Styles that all three share go into all.css.
3. Run it again. The picture for the owner is outputs/kickoff/looks.png
"""
import base64
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "outputs" / "kickoff"
SHARED = OUT / "all.css"
sys.path.insert(0, str(ROOT))
from tests.test_design import MEASURE, SIZES, STILL  # the finished app is measured in the same way

BOARD = """<!DOCTYPE html><meta charset="utf-8"><style>
body { margin: 0; padding: 32px; display: flex; gap: 32px; background: #fff; font: 600 26px system-ui, sans-serif; color: #222; }
figure { margin: 0; } figcaption { padding: 0 0 14px 4px; }
img { display: block; width: 390px; border-radius: 28px; box-shadow: 0 0 0 2px #d5d5d5; }
</style>"""


def page(look):
    """The real parts of the app, then the look on top of them."""
    def read(*names):
        return "\n".join((ROOT / "frontend" / name).read_text(encoding="utf-8") for name in names)
    shared = SHARED.read_text(encoding="utf-8") if SHARED.exists() else ""
    return f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<style>{read("theme.css", "ui.css")}</style><style>{shared}</style><style>{look.read_text(encoding="utf-8")}</style><div id="app"></div>
<script>const element = document.body, server = {{}};(() => {{{read("icons.js", "ui.js")}{(OUT / "screen.js").read_text(encoding="utf-8")}}})();</script>"""


def draw():
    figures, good = "", True
    with sync_playwright() as play:
        browser = play.chromium.launch(channel="chrome")
        for look in sorted(set(OUT.glob("*.css")) - {SHARED}):
            file = look.with_suffix(".html")  # a real file, so that a font next to it opens
            file.write_text(page(look), encoding="utf-8")
            with browser.new_context(**SIZES["phone"], reduced_motion="reduce") as window:
                view, problems = window.new_page(), []
                view.on("pageerror", lambda error: problems.append(str(error)))
                view.goto(file.as_uri())
                view.evaluate("document.fonts.ready")
                view.wait_for_function(STILL)
                problems += view.evaluate(MEASURE, True)
                if view.evaluate("[...document.fonts].some(font => font.status === 'error')"):
                    problems.append("the font could not be opened")
                picture = view.screenshot(path=look.with_suffix(".png"))
            good = good and not problems
            print(f"{look.stem}: {'; '.join(problems) or 'measured, all good'}")
            figures += f'<figure><figcaption>{look.stem}</figcaption><img src="data:image/png;base64,{base64.b64encode(picture).decode()}"></figure>'
        view = browser.new_page(viewport={"width": 1298, "height": 900}, device_scale_factor=1.5)
        view.set_content(BOARD + figures)
        view.screenshot(path=OUT / "looks.png", full_page=True)
        browser.close()
    print(f"Look at it yourself first, then show it to the owner: {OUT / 'looks.png'}")
    return good


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if not (OUT / "screen.js").exists():
        for file in [HERE / "screen.js", *HERE.glob("*.css")]:
            shutil.copy(file, OUT)
        print(f"The example is in {OUT}. Change the files there, then run this again.")
    sys.exit(not draw())
