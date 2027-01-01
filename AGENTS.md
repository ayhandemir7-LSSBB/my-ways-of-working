# AGENTS.md: rules for every AI tool and every agent

## Project
<Project name>: <one sentence that says what it does and for whom>. Card START-01 fills this in.

## Your role
- **Main session**, the one the owner talks to: you are the supervisor. Read `CLAUDE.md` once before your first card, also if you are Codex or another tool.
- **Planner, builder or reviewer:** your task holds what you need. Do not read `CLAUDE.md`.

The **owner** is the person this repo belongs to. The owner decides, approves and merges.

## Stack
Python 3.12, Gradio 6 with our own screens in plain CSS and JavaScript (no build step), checks on GitHub. The kick-off can choose another stack. Then write it here.

## Commands
```bash
uv venv --python 3.12 && uv pip install -r requirements.txt -r requirements-dev.txt   # once. No uv? pip install uv
.venv/bin/python app.py         # starts the app and prints its address
python3 tests/run.py app        # only the checks with this word in the file name
python3 tests/run.py design     # measures every screen as phone and laptop, pictures in outputs/look/
python3 tests/run.py            # all checks, once before each push
python3 logs/say.py START-01 "builder > reviewer" "Ready for review"   # message to the other agents
python3 logs/say.py START-01    # the messages of one card
```

## Guides
Read only what your card touches, before you start:

| The card touches | Read |
| --- | --- |
| Code | `docs/coding.md` |
| A screen, a picture or words that people read | `docs/design.md` |
| A check | `docs/testing.md` |
| A tool: the sign-in, a database, an AI model, a workflow, the hosting, a demo | the guide of this tool, `toolbox/README.md` shows which |

## Folders
The same names in every project. Create a folder only when a file goes into it. A new name needs the owner's yes and a row here.

| Path | Holds |
| --- | --- |
| `board.md` | The main board, one row per card |
| `specs/` | One spec per card |
| `logs/` | Messages between the agents and the automatic log |
| `decisions/` | What was decided and why |
| `docs/` | Guides: coding, design, testing, performance. `docs/agents/` connects the planning skills |
| `toolbox/` | One folder per tool: a guide and ready files |
| `app.py` | Starts the app. No calculations |
| `backend/` | Logic and data access |
| `frontend/` | The screens. `theme.css` is the look, `ui.css` and `ui.js` are the building blocks, `app.js` uses them |
| `data/` | Invented demo data only |
| `tests/` | All checks. `run.py` starts them |
| `compliance/` | Privacy, GDPR and EU AI Act |
| `.claude/`, `.codex/`, `.github/`, `.vscode/` | Agents, guard and log for Claude Code and Codex, checks on GitHub, settings of VS Code |
| `n8n/`, `notebooks/` | Only when needed: workflows, notebooks |
| `outputs/` | Results that code makes. Git ignores it, because they can hold private data |
| `strategy/`, `brand/`, `demo/`, `screenshots/` | Only when needed: plans and costs, logo, public demo, pictures |

## Card flow
1. The owner names a card. Read its row in `board.md` and its spec. Read other files only when the card needs them, and only the section you need.
2. Start the branch `card/<ID>` from main. Set the card to In progress.
3. Make the smallest change that meets the spec. Follow `docs/coding.md` and `docs/testing.md`.
4. Run the checks of the part you change. Before the push run all of them once.
5. Open a pull request: what changed, how it was checked, risk, way back, deploy needed or not. Set the card to Review.
6. Wait for the owner's yes. Then set the card to Done, write new decisions into `decisions/decision_log.md`, push, and merge when the checks are green.

## Done means
- Every "Done when" line of the spec is met, and a check shows it.
- All checks pass, also on GitHub. Is the repo not on GitHub yet, the checks on this computer count, and the report says so.
- The board, the README and the guides match the project as it is now.
- The owner has said yes.

## Never
- Never commit on main, force a push, or merge without the owner's yes.
- Never deploy. The owner deploys by hand.
- Never read, print or change `.env`. The code loads it, you do not.
- Never put passwords, keys, real names or other private data into files, tests, messages, commits or a prompt for a model.
- Never weaken, skip or delete a check to make it pass. After three real attempts write BLOCKED with the reason and stop.
- Never add features, packages or paid services that the card does not name.
- Never invent numbers, sources or results. Say "not known" or "estimate".
- Never touch files outside your task.

## Writing
Plain English, short sentences, no em dashes. The result first, then the reason.

## Agent skills
This file wins when a skill disagrees with it. Your tool has no skills? Do the step in words, `specs/START-01_kickoff.md` shows how.

| Moment | Skill |
| --- | --- |
| New idea | `/grill-with-docs`. For a big, still unclear idea `/wayfinder` |
| Plan | `/to-spec`, then `/to-tickets` |
| Build | No skill, follow the card flow above |
| Bug that is hard to find | `diagnosing-bugs` |
| After a card that went badly | `/retro` |

The owner types the skills that start with `/`. Do not use `brainstorming`, `writing-plans` or `executing-plans`. They do the same job a second time.

### Issue tracker
Work is tracked as cards: a row in `board.md` and a spec in `specs/`. See `docs/agents/issue-tracker.md`.

### Triage labels
The five default labels, on a `Triage:` line in the spec. See `docs/agents/triage-labels.md`.

### Domain docs
Single-context: `GLOSSARY.md` at the root, decisions in `decisions/decision_log.md`. See `docs/agents/domain.md`.
