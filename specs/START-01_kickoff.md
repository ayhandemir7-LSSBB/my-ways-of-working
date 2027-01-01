# START-01 Kick-off: from the idea to the first cards

**Goal:** the idea is clear, the plan is on the board, and this repo belongs to the new project.
**Input:** the owner's idea. One sentence is enough to start.
**Output:** the project's own `AGENTS.md` lines, `README.md`, `GLOSSARY.md`, decisions, specs and cards.

## Steps
1. **Branch** `card/START-01`.
2. **Grill.** The owner types `/grill-with-docs` and the idea. For a big, still unclear idea `/wayfinder`.
   No such skill in your tool? Do the same interview yourself:
   - Ask in numbered rounds. Each round holds only questions that can be answered now.
   - Give a suggested answer for every question, so that "yes" is enough.
   - Look facts up yourself. Ask only for decisions.
   - Stop when nothing is silently assumed any more. Build nothing before the owner confirms.
3. **Do not leave these open:** who uses it, the one problem it solves, what the first version leaves out, which data it holds, how private they are and where they are kept (Neon, or Airtable when somebody also wants to change them by hand), on which device it is used most, which tools it needs (`toolbox/README.md` has a suggestion for every job and the prices), where it runs, what it may cost per month, what an AI model may see and do, how we notice that it works.
4. **Plan.** `/to-spec`, then `/to-tickets`. Choose two to five capital letters for the card numbers. The spec of the product is card `NEWS-00`, the work is `NEWS-01`, `NEWS-02` and so on. The owner confirms the list.
5. **Look.** Has the project a screen? Show three directions as pictures of one real screen at phone size, with your recommendation (`docs/design.md`, section 1). The tool `looks` draws them. The owner chooses or skips it.
6. **Make the repo yours:**
   - `AGENTS.md`: name, sentence and stack.
   - `README.md`: replace it and delete its pictures: `git rm -r screenshots`. Order: what it is, how it works and what the reader gets, in a few lines. Then start here in three steps, what it does with a picture, run it, data and privacy, folders, limits.
   - `app.py`: the name of the page.
   - `compliance/privacy_and_ai.md`: fill in what is known. The rest stays "not started".
   - `decisions/decision_log.md`: one row per decision of the grill, with the reason.
   - `toolbox/`: `python3 toolbox/keep.py gradio neon` keeps these two and deletes all others. A card that uses a tool moves its files to their place, the guide stays.
   - The starter app stays until the first card replaces it. Its tab "Parts" goes before the app goes online.
7. **Finish** like every card: all checks, pull request, the owner's yes. Only the reviewer is not needed here, because the owner has confirmed every step.

Is this talk already long after step 4? Give steps 5 and 6 to a builder. By then the specs hold everything it needs.

## What the owner can leave out
The owner decides, not the AI. Offer a step once, never insist, and write down what was left out.

| Part | Can it be left out? |
| --- | --- |
| Questions | Shorten them: "Take your suggestions". Then show all suggestions as one list, and the owner says yes once |
| Look | Yes: "Skip the look". The neutral starter look stays, and the choice can come later as a card of its own. Without a screen this step drops out by itself |
| Tools | Yes. The project keeps only what it needs, or none |
| Planner, builder, reviewer | Not needed for a tiny change. The planner is only for big cards |
| The sentence about the project, cards with a spec | No, a check turns red without them |
| Checks, guard, the yes before a merge | No |

Also with the starter look all other rules of `docs/design.md` count, and the check measures every screen.

## Done when
- No text in angle brackets is left in the project part of `AGENTS.md`.
- Every card on the board has a spec with goal, input, output, done when and not in scope.
- The decisions of the grill are in the decision log, also the look and the tools, or that they were left out.
- `toolbox/` holds only tools the project uses.
- `python3 tests/run.py` passes.
- The owner has confirmed the plan.

## Not in scope
Building the product. That starts with the first card after this one.
