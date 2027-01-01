# VS Code and notebooks

**Use a notebook** to try something out, to clean and check data, to explain step by step, and for course work. What the app needs every day moves into `backend/`.

| File | Goes to |
| --- | --- |
| `card_notebook.ipynb` | `notebooks/NEWS-01_<name>.ipynb`, one per card |

## VS Code
1. Open the folder of the repo, not a single file. VS Code offers the extensions of `.vscode/extensions.json`: Python, Jupyter, Claude Code, Codex.
2. Set up once in the terminal: `uv venv --python 3.12 && uv pip install -r requirements.txt ipykernel`.
3. Open the notebook and choose the kernel `.venv` at the top right.
4. Claude Code: the panel at the side, or `claude` in the terminal. On a Mac `caffeinate -i claude` keeps the computer awake during long work.

## How a notebook is built
- **Title:** what it does in one sentence, then a table: part, what it does, what it creates.
- **Part 0:** go to the root of the repo, then the helpers `check`, `backup` and `undo`.
- **One step per cell.** Above it one or two lines: what and why. In the code `#` comments, no docstrings, few lines.
- **Every check prints PASS or FAIL.** An error in one source prints a message and does not stop the rest.
- **Before a file changes, `backup()`.** Did you touch code that worked? Prove that all other files are the same.
- **An undo cell** after each large part. It does nothing until somebody says so.
- **The last cell shows the git commands** and never runs them.

## Rules
- Course work: do what the brief asks, in its order and with its templates, and nothing more. Several parts mean several notebooks, `01_…` to `05_…`, and each reads the files of the one before from `outputs/`.
- The same start for everything with chance: `np.random.default_rng(42)`.
- Keys come from `.env`: `from dotenv import load_dotenv; load_dotenv()`. Never print them, and look at the outputs before you commit.
- A notebook only for trying things is called `workbench_….ipynb`. Git ignores it.
- For n8n a notebook may write and check the workflow file. It never starts n8n.

## Done when
"Restart and run all" goes through without an error and every check says PASS.
