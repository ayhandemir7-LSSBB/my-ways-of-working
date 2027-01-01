# Airtable: a table that people use too

**Use it for** lists that people open and change by hand: a review queue, a log of runs, a catalogue. **Not for** private data of one app or many thousand rows (Neon).

| File | Goes to |
| --- | --- |
| `airtable.py` | `backend/airtable.py`. It needs no package |

`rows("Songs")` reads everything. `save("Songs", [...], match=["Title"])` adds rows or changes the ones that are there, so a second run makes no doubles.

## Start
1. Make the base and the tables by hand or with the Airtable connector of Claude. Plain field names in small letters, one sentence per field in `docs/`.
2. Make a personal access token with the smallest right, only for this one base. It goes into `.env` as `AIRTABLE_TOKEN`, the id of the base as `AIRTABLE_BASE`.
3. In n8n choose base and table from the list and check the fields once more after every change in Airtable.

## Rules
- **Say for every field who writes it:** the app, n8n or a person. The app never changes the fields of a person, such as notes.
- **Status** is a single choice with few words that follow each other: New > In progress > Approved, Edited, Rejected. Who takes a row locks it with a time, and the lock ends by itself after 30 minutes.
- **Save the whole story of a decision:** what the AI suggested, what the person made of it, and why.
- **No names of employees** in logs of work. Count per team, never per person.
- Ten rows per request and five requests per second. `airtable.py` keeps to that and waits when Airtable asks for it.
- The free plan limits rows and requests. Look up the numbers and calculate before you log every small step.
- Renaming a field breaks every flow that uses its name.
- Without a token the app goes on, and the files stay the truth.

## Done when
A second run adds no row, and a wrong field name gives a text that names the field.
