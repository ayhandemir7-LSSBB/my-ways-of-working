# My ways of working

**Say your idea in one sentence. Get an app that works, and keep every decision in your hand.**

**What it is:** a template for new projects with Claude Code, Codex and other AI tools. You copy it once for each project.

**How it works:** the AI asks a few questions, makes a plan and builds it in small steps. After each step you look at the result and say yes or no.

**What is in it for you:**

- **You do not start at zero.** Screens for the phone, a sign-in, a database, workflows, checks and the way online are ready and tested.
- **You explain less.** The AI already knows how to plan, build, test and design. Every question comes with a suggestion, so "yes" is mostly enough.
- **You stay in control without reading code.** You get short messages and pictures. Nothing goes into the real version without your yes.
- **You save time and tokens.** Few agents with short tasks, and checks that take seconds instead of minutes.
- **You find everything again.** Every project looks the same inside. Stop today, go on in a month, also with another AI.

**Tried on the first day** with an invented idea and played answers: an app that remembers who has my drill. The AI asked 14 questions, drew three looks, planned seven small steps and built four of them so far. Its reviewer found 3 mistakes that 56 green checks had missed. The 21 weak points that two fresh AIs named are repaired here. **[Try the app](https://ayhandemir7-lssbb.github.io/who-has-my-drill-demo/)**, all data in it are invented.

Made for me and my friends, for personal use.

---

## Start in 3 steps

### 1. Copy it
Open **[Use this template](https://github.com/ayhandemir7-LSSBB/my-ways-of-working/generate)**, type a name and choose who may see it. GitHub suggests "Public", so switch to "Private" when your idea is not for everybody.

<img src="screenshots/start.png" width="520" alt="On GitHub: the green button Use this template with Create a new repository, and the field for the name with the example news-in-two-minutes.">

### 2. Open it and say yes
Open the new repo in Claude Code or Codex and trust the folder. In Codex also type `/hooks` and trust the hooks. Without this the guard is off.

Is the repo private, and you use Claude on the phone or in the browser? Then Claude cannot see it yet. Open [GitHub > Settings > Applications](https://github.com/settings/installations), choose Claude, then Configure, and add the repo.

<img src="screenshots/trust.png" width="520" alt="Claude Code asks: Trust this folder? The answer is yes. Then the first sentence: Do card START-01, my idea is an app that reads me the news in two minutes.">

### 3. Say your idea
One sentence is enough. Three examples:

> Do card START-01. My idea: an app that reads me the news in two minutes.

> Do card START-01. My idea: an n8n flow that sorts the mails of our sports club and writes a draft for each answer.

> Do card START-01. My idea: find out which of our three channels brings the cheapest orders. I have a CSV file.

In a hurry? Say **"Take your suggestions"** to shorten the questions, or **"Skip the look"** to keep the neutral starter look. What always stays: a plan with cards, the checks, the guard and your yes before a merge.

## What is inside
The AI knows all this from the first minute:

| What | In short |
| --- | --- |
| **How I work** | The same folders everywhere, one board, small cards, decisions written down, nothing merged without a yes |
| **The agent team** | A supervisor gives out the work. Planner, builder and reviewer have clear jobs and get short tasks |
| **How it stays efficient** | Few agents, at most 150,000 tokens for each, checks in seconds, a fresh session for every card |
| **My tools** | Gradio, n8n, LangGraph, LangSmith, notebooks, Airtable, Neon, Notion, Render and more, each with a short guide and ready files |
| **How my apps look** | Phone first, buttons of the same size, simple words, always light |
| **What must never happen** | A guard stops agents that read keys, change main or delete folders |

## Why I made it
I build a lot of apps, workflows and analyses, and I want every new one to be efficient from the first day. So I copy what already works, instead of setting it up again each time:

1. **My ways of working.** The same folders, board, cards and checks in every project. I know where everything is, and so does every AI tool.
2. **The right agent structure.** One supervisor, a planner for big cards, a builder and a reviewer. Everyone has one job, and they tell each other what is done and what is stuck.
3. **Efficient production.** Fewer rounds, fewer tokens and less waiting on the way from the idea to the result. What I measured in one project is a rule in all others.

My tools and my design style are in here too, so that nobody has to explain them again. And my friends can start the same way.

## How it was made
On 1 January 2027, together with Claude, from my own finished projects and not from a book:

1. **Measure.** Where did my agents waste time and computing power in [Career Desk](https://github.com/ayhandemir7-LSSBB/CareerDesk)? The checks for a small change went from 27 seconds to 1 to 5.
2. **Test the tests.** Put mistakes into the code on purpose and see which tests notice them.
3. **Set up the structure and the team.** Folders, board and cards follow my best organised projects. The agents got clear jobs, short tasks, a place for their messages and a limit for tokens.
4. **Collect my tools and my style.** Read the rules, workflows, notebooks, screens and decisions of my projects, and the corrections I had to repeat.
5. **Build and try.** The ready programs, notebooks and workflows all ran before they came in here. Every rule that can be measured has a check. Then a fresh AI built an invented app with it, and its problems were repaired.

| Counted | Number |
| --- | --- |
| My projects that went in | 14, with 902 files |
| Test runs and deploys measured | 193 and 66 |
| Mistakes put in on purpose | 3,429 in Career Desk, 208 in this repo |
| Tools | 15 guides and 28 ready files. The workflow ran in a real n8n, the database on a real Postgres |
| Mistakes the reviewer agent found at the end | 10, although all checks were green. It needed 124,000 tokens |
| First test project | 1 invented app. Two fresh AIs named 21 weak points, all are repaired. After the first repairs the kick-off needed 61 tool calls instead of 106 |
| Tokens for judging the tests | 1.76 million, by 16 small agents |
| Tokens for the style and the tools | 18.7 million. 97% of them were the same text, read again with every step |

The tokens of the other parts were not counted. What the numbers taught me is now a rule: few agents, short tasks and a fresh session for every card.

---

## One example from the idea to the app
The news app is invented. Its screens are built with the real parts of this repo.

### First it asks
Every question comes with a suggested answer. So "yes" is mostly enough, and nothing is silently assumed.

<img src="screenshots/questions.png" width="520" alt="Example talk. The AI asks who uses the app, where the news come from and what the first version leaves out, each time with a suggestion. The person answers yes, yes but also one from Berlin, yes, and go.">

### Then you choose the look
Each app gets its own face. Before anything is built you see three directions as pictures. Your choice changes one single file.

<img src="screenshots/looks.png" width="520" alt="The same screen in three looks: Newspaper, strict and quiet. Morning coffee, warm and round. Timetable, exact and fast.">

### The plan is on the board
Small cards, one after the other. A new wish becomes a new card and never slips into the one that is being built.

<img src="screenshots/board.png" width="520" alt="Example board with four cards: three feeds is done, the short version is in review, read it to me is in progress, save an article is to do.">

### The team works
You talk only to the supervisor. The others get short tasks and write short messages.

<img src="screenshots/team.png" width="520" alt="The supervisor gives out the work. The planner plans big cards, the builder builds one task, the reviewer checks it. Below are three short example messages between them.">

### You look and say yes
Each card ends as a pull request: what changed, how it was checked, what could go wrong, and the way back. Green means that all checks have passed. You say "yes", and the AI merges.

<img src="screenshots/pull_request.png" width="520" alt="Example of a pull request: NEWS-02, short version of every article. What changed, how it was checked, risk, way back, deploy, and the line All checks have passed. Below the answer: yes.">

### What you can say on the way

| You want to | Say |
| --- | --- |
| Go on | Do card NEWS-02 |
| Know where we are | What is open? |
| Change something | On the phone the button is too far up |
| Talk first | First I want to discuss |
| Take something back | Undo NEWS-02 |
| Put it online | Do we need a deploy? |

---

## The first app made with it
The idea: an app that remembers who has my drill. The AI planned, built and tested it with this setup. All loans are invented, so you can try everything: **[open the demo](https://ayhandemir7-lssbb.github.io/who-has-my-drill-demo/)**.

<img src="screenshots/first_app.png" width="520" alt="Three real screens on a phone. Lent out: two late loans stand on top. Reminder: a friendly text in German or English, ready to copy. Returned: what came back, and when.">

---

## The style is built in
A new app looks and works like this from the first minute, on the phone and on the laptop:

<img src="screenshots/style.png" width="520" alt="Real screens of the starter app. On the phone: buttons of the same size, a form that comes up from the bottom, a waiting screen with real steps. Below the same app on a laptop with two columns.">

- Nothing is wider than the screen. Everything you can tap is at least 44 px high. Fields never make an iPhone zoom in.
- One main button per screen. Buttons of one row have the same size, boxes side by side end on one line.
- Waiting shows real steps, deleting needs a longer press, a problem says what to do next.
- A check opens **every** screen as phone and as laptop, measures sizes, lines and contrast, and saves the pictures.

All rules: [docs/design.md](docs/design.md). All parts: start the app and open the tab "Parts".

## The tools are ready

<img src="screenshots/n8n.png" width="520" alt="The ready n8n workflow on its canvas: request from the app, check of the input, model, check by code, reply, log.">

| For | Tools with a guide |
| --- | --- |
| Screens | [Gradio](toolbox/gradio/guide.md), with a tested sign-in |
| AI | [One door to a model](toolbox/ai_model/guide.md) with a monthly limit, [LangGraph and LangChain](toolbox/langgraph/guide.md), [answers from documents](toolbox/rag/guide.md), [evaluation with LangSmith](toolbox/evaluation/guide.md) |
| Keep the data | [Neon](toolbox/neon/guide.md), or [Airtable](toolbox/airtable/guide.md) when you also want to change them by hand |
| Connect apps | [n8n](toolbox/n8n/guide.md), [Notion](toolbox/notion/guide.md) |
| Work with data | [VS Code and notebooks](toolbox/notebooks/guide.md), [analysis and Tableau](toolbox/analysis/guide.md) |
| Put it online | [Render and Docker](toolbox/docker_render/guide.md), [demo page](toolbox/demo_page/guide.md) |
| Show it | [README, slides, video](toolbox/presenting/guide.md) |

Which one for what? [toolbox/README.md](toolbox/README.md) says it in one table. Your project keeps only the tools it uses.

## The guard
A small program reads the commands of the agents before they run:

<img src="screenshots/guard.png" width="520" alt="Real answers of the guard. Reading .env, pushing to main and deleting the folder backend are blocked, each with the reason.">

Before a merge Claude Code asks you. Codex cannot ask there, so you merge on GitHub. The guard is a seatbelt, not a wall: it stops accidents, not somebody who wants to get around it.

---

## Where to find what

| I want to see | Look here |
| --- | --- |
| What is open, in work and done | [board.md](board.md) |
| What the agents tell each other | [logs/messages.md](logs/messages.md) |
| What was decided and why | [decisions/decision_log.md](decisions/decision_log.md) |
| The rules for every AI tool, and all folders | [AGENTS.md](AGENTS.md) |
| How the supervisor runs the team | [CLAUDE.md](CLAUDE.md) |
| How we design, write code and test | [design](docs/design.md), [coding](docs/coding.md), [testing](docs/testing.md) |
| What saves time, computing power and tokens | [docs/performance.md](docs/performance.md) |
| Privacy and AI rules, to fill in | [compliance/privacy_and_ai.md](compliance/privacy_and_ai.md) |

## Words used here

| Word | Means |
| --- | --- |
| Card | One small piece of work with a page that says when it is done |
| Branch | A copy to work on, so that the real version stays as it is |
| Pull request | "This is finished, please look at it" |
| Merge | The work goes into the real version, called main |
| Deploy | The new version goes online |
| Token | A piece of text an AI reads or writes. Tokens cost money and attention |

## Once per computer
The questions and the planning use the skills of [Matt Pocock](https://github.com/mattpocock/skills). Everyone installs them from there:

```bash
# Claude Code
claude plugin install mattpocock-skills@claude-plugins-official

# Codex
codex plugin marketplace add mattpocock/skills
codex plugin add mattpocock-skills@mattpocock
```

You do not need his setup skill. `docs/agents/` already connects the skills to the board, the specs and the decision log. Without the skills the AI asks the same way by itself.

## Existing project
Open your project in Claude Code or Codex and paste this:

> Take over the setup of https://github.com/ayhandemir7-LSSBB/my-ways-of-working into this project. Follow the section "Existing project" in its README.

The AI then works like this:
1. Start the branch `setup/ways-of-working`. Main stays as it is.
2. Copy `AGENTS.md`, `CLAUDE.md`, `board.md`, `.claude/`, `.codex/`, `.github/`, `.vscode/`, `docs/`, `logs/`, `decisions/`, `compliance/`, and from `tests/` everything except `test_app.py` and `test_design.py`. Copy `toolbox/` too and run `python3 toolbox/keep.py` with the names of the tools that the project uses. Leave out the README with its pictures, the starter app and card START-01, also on the board.
3. Keep every file the project already has. If both have the same file, show the owner the difference and wait for the decision. The old rules of the project win until then.
4. Move and change no code. Add the folders of the project to the table in `AGENTS.md`.
5. Fill in project, stack and commands from what is there, and fit `.github/workflows/tests.yml` to the packages of the project. Put the open work on the board, one spec per card.
6. The look of the app stays. Does the owner want the new building blocks? Then that is a card of its own, with `frontend/` and `test_design.py`.
7. Add the missing lines to `.gitignore`. Run the old and the new checks, then open a pull request.

## Limits
- Your project gets a copy. Later improvements here do not reach it by themselves.
- Tested on Linux, with the Python version of a Mac, with Chrome and in the browser of the Claude app on a Mac. Not tested on Windows, on a real iPhone and in Codex itself.
- The ready files ran with played answers of OpenAI, LangSmith and Airtable, not with the real services. The Docker file was not built as a whole, and `render.yaml` was not used on Render in this form.
- Other AI tools follow the rules if they read `AGENTS.md`. The agents, the guard and the automatic log work only in Claude Code and Codex.
- The automatic log stays on your computer, because a repo can be public.
