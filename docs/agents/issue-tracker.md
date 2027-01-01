# Issue tracker: board and specs

An issue, ticket or spec is a card: one row in `board.md` and one file in `specs/`. Do not use GitHub Issues or `.scratch/`. The card flow and the rules in `AGENTS.md` win over any skill.

## Conventions
- **Create**: take the next free number, add a `To do` row to `board.md` and write `specs/<ID>_<slug>.md`.
- **Spec format**: Goal, Input, Output, Done when, Not in scope.
- **Extra lines**, under the title and only when needed: `Triage:`, `Part of: <ID>`, `Blocked by: <ID>`.
- **Read**: the card's row in `board.md` and its spec.
- **List**: the rows in `board.md`, and the `Triage:` lines in `specs/`.
- **Comment**: add it under `## Comments` at the end of the spec.
- **Status**: only To do, In progress, Review, Blocked or Done. `Blocked by:` is for order, `Blocked` is for a card that is stuck.
- **Close**: only after the owner's yes. Move the row to the table Done with its pull request.
- **Privacy**: assume that the repo is public. No real names, amounts or other private data.
- **Product**: the spec of the whole product is card `<letters>-00`. It is Done when all its cards are Done. They carry the line `Part of: <letters>-00`.
- **Scope**: a card may not add a feature that the spec of the product does not name. Ask the owner first.

## When a skill says "publish to the issue tracker"
Create a card. For several tickets, create one card each.

## When a skill says "fetch the relevant ticket"
Read the card's row and its spec.

## Pull requests
Pull requests are not a request surface.

## Wayfinding operations
- **Map**: a card whose spec holds Notes, Decisions so far and Fog.
- **Child ticket**: a card with `Part of: <ID>` and `Type:` (research, prototype, grilling or task).
- **Frontier**: To do children whose `Blocked by:` cards are all Done. The lowest number goes first.
- **Claim**: set the row to In progress before any work.
- **Resolve**: write `## Answer` in the spec, set the row to Done, then add a short summary and link to the map's Decisions so far.
