"""Starts the app: one Gradio page that holds our own screens. No calculations here.

On your computer:  .venv/bin/python app.py   and open the address it prints
Online:            the host sets PORT
"""
import os
from pathlib import Path

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")  # before the import, so Gradio reports nothing
import gradio as gr
from dotenv import load_dotenv

from backend import actions

FRONTEND = Path(__file__).resolve().parent / "frontend"
# people may zoom by hand, and the page reaches under the round corners of a phone
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'


def read(*names):
    return "\n".join((FRONTEND / name).read_text(encoding="utf-8") for name in names)


def address(settings=os.environ):
    """Locally only this computer can open the app. Online the host sets a PORT."""
    return ("0.0.0.0", int(settings["PORT"])) if "PORT" in settings else ("127.0.0.1", None)


def start(**more):
    """Start the server. The tests add their own settings."""
    gr.set_static_paths([FRONTEND / "fonts"])  # theme.css opens the font from there
    with gr.Blocks(title="Starter app") as page:
        # the order matters: app.js uses the building blocks of ui.js
        gr.HTML(html_template='<div id="app" lang="en"></div>', apply_default_css=False, server_functions=[actions.command],
                js_on_load="(() => {\n" + read("icons.js", "ui.js", "app.js") + "\n})();")
    host, port = address()
    # the styles go into head: Gradio rewrites what it gets as css
    return page, page.launch(server_name=host, server_port=port, head=VIEWPORT + f"<style>{read('theme.css', 'ui.css')}</style>",
                             theme=gr.themes.Base(font="sans-serif", font_mono="monospace"),  # no fonts from another company
                             footer_links=[], ssr_mode=False, **more)


if __name__ == "__main__":
    load_dotenv(FRONTEND.parent / ".env")  # the keys on your own computer. Online the host sets them, and the tests never see them
    start()
