"""Starts the app. Calculations belong in backend/, the look in frontend/."""
import os
from pathlib import Path

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")  # no usage reports to Gradio
import gradio as gr

from backend.ideas import find, load


def rows(word=""):
    return [[idea["idea"], idea["for"]] for idea in find(load(), word)]


def address(settings=os.environ):
    """Locally only this computer can open the app. Online the host sets a PORT."""
    return ("0.0.0.0", int(settings["PORT"])) if "PORT" in settings else ("127.0.0.1", None)


with gr.Blocks(title="Starter app") as page:
    gr.Markdown("# It works\nThis starter app shows invented ideas. The first real card replaces it.")
    word = gr.Textbox(label="Search")
    table = gr.Dataframe(rows(), headers=["Idea", "For"], interactive=False)
    word.change(rows, word, table)


if __name__ == "__main__":
    host, port = address()
    page.launch(server_name=host, server_port=port, css_paths=Path(__file__).with_name("frontend") / "style.css")
