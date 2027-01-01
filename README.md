# My ways of working

**One starting point for every project: the same rules, folders, boards and AI agents. For Claude Code, Codex and other AI tools.**

Made for me and my friends, for personal use.

## New project in 3 steps
1. Click **Use this template** at the top of this page, then **Create a new repository**.
2. Open the new repo in Claude Code or Codex and say yes when it asks whether you trust the folder. In Codex also type `/hooks` and trust the hooks. Without this the guard is off.
3. Say: **Do card START-01.** One sentence about your idea is enough. The AI asks until everything is clear. Then it writes the plan, the cards and the README of your project.

## Once per computer
The interview and the planning use the skills of [Matt Pocock](https://github.com/mattpocock/skills). Everyone installs them from there:

```bash
# Claude Code
claude plugin install mattpocock-skills@claude-plugins-official

# Codex
codex plugin marketplace add mattpocock/skills
codex plugin add mattpocock-skills@mattpocock
```

You do not need his setup skill. `docs/agents/` already connects the skills to the board, the specs and the decision log. Without the skills it works too: then the AI asks the same way by itself.

## How it works

```mermaid
flowchart TD
    idea([Your idea]) --> grill[Grill: questions with suggested answers]
    grill --> plan[A spec and small cards on the board]
    plan --> yes1{Your yes}
    yes1 --> size[The supervisor sizes the next card]
    size -->|tiny| self[Does it itself]
    size -->|normal| builder[Builder]
    size -->|big| planner[Planner writes short tasks]
    planner --> builder
    builder --> reviewer[Reviewer checks it against the spec]
    self --> pr[Pull request with checks on GitHub]
    reviewer --> pr
    pr --> yes2{Your yes}
    yes2 --> merge([Merge, then the next card])
```

| Who | Does |
| --- | --- |
| You, the owner | Decide, approve, merge, deploy |
| Supervisor, the AI you talk to | Gives out the work, unblocks the others, reports to you |
| Planner | Plans a big card with the fewest agents and the fewest tokens |
| Builder | Builds one short task |
| Reviewer | Checks the result, changes nothing |

## What you find where

| I want to see | Look here |
| --- | --- |
| What is open, in work and done | [board.md](board.md) |
| What the agents tell each other | [logs/messages.md](logs/messages.md) |
| What was decided and why | [decisions/decision_log.md](decisions/decision_log.md) |
| The rules for every AI tool, and all folders | [AGENTS.md](AGENTS.md) |
| How the supervisor runs the team | [CLAUDE.md](CLAUDE.md) |
| How we write code | [docs/coding.md](docs/coding.md) |
| How we test | [docs/testing.md](docs/testing.md) |
| What saves time, computing power and tokens | [docs/performance.md](docs/performance.md) |

## What the guard stops
A small program checks the commands of the agents before they run. It stops:
- reading or changing `.env`, the file with your keys,
- commits and pushes to main, and everything that overwrites or deletes something on GitHub,
- deleting whole folders and throwing away work that is not committed yet.

Before a merge Claude Code asks you. Codex cannot ask there, so you merge on GitHub. The guard is a seatbelt, not a wall: it stops accidents, not somebody who wants to get around it.

## Existing project
Open your project in Claude Code or Codex and paste this:

> Take over the setup of https://github.com/ayhandemir7-LSSBB/my-ways-of-working into this project. Follow the section "Existing project" in its README.

The AI then works like this:
1. Start the branch `setup/ways-of-working`. Main stays as it is.
2. Copy `AGENTS.md`, `CLAUDE.md`, `board.md`, `.claude/`, `.codex/`, `.github/`, `docs/`, `logs/`, `decisions/`, `compliance/`, and from `tests/` everything except `test_app.py`. Leave out the README, the starter app and card START-01.
3. Keep every file the project already has. If both have the same file, show the owner the difference and wait for the decision. The old rules of the project win until then.
4. Move and change no code. Add the folders of the project to the table in `AGENTS.md`.
5. Fill in project, stack and commands from what is there, and fit `.github/workflows/tests.yml` to the packages of the project. Put the open work on the board, one spec per card.
6. Add the missing lines to `.gitignore`. Run the old and the new checks, then open a pull request.

## Limits
- Your project gets a copy. Later improvements here do not reach it by themselves.
- Tested on Linux and with the Python version of a Mac. Not tested on Windows.
- Other AI tools follow the rules if they read `AGENTS.md`. The agents, the guard and the automatic log work only in Claude Code and Codex.
- The automatic log stays on your computer, because a repo can be public.
