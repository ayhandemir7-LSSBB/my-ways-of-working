# Airtable: a table that people use too

**Use it for**
- lists that people open and change by hand: a review queue, a log of runs, a catalogue.
- the data of a small app, when the owner also wants to see and change them like a spreadsheet, or when Neon is not possible.

**Not for** many thousand rows, or data that must stay in Europe (Neon in Frankfurt).

| File | Goes to |
| --- | --- |
| `airtable.py` | `backend/airtable.py`. It needs no package |
| `test_airtable.py` | `tests/`. It holds a played Airtable, so that no check opens the real base |

`rows("Songs")` reads everything, `add`, `change` and `delete` do what they say. `save("Songs", [...], match=["Title"])` adds rows or changes the ones that are there, so a second run makes no doubles.

## Start
1. Make the base and the tables by hand or with the Airtable connector of Claude. Plain field names in small letters, one sentence per field in `docs/`.
2. Make a personal access token with the smallest right, only for this one base. It goes into `.env` as `AIRTABLE_TOKEN`, the id of the base as `AIRTABLE_BASE`.
3. In n8n choose base and table from the list and check the fields once more after every change in Airtable.

## Airtable or Neon for the data of an app?

| | Airtable | Neon |
| --- | --- | --- |
| The owner can change the data | By hand, like a spreadsheet, also on the phone | Only in the app |
| Free | 1,000 rows, and 1,000 requests a month. That is about 30 a day, and every opening of the app needs at least one | 1 GB, enough for years |
| Several changes that belong together | Safe only inside one request, at most ten rows | All of it is saved or nothing |
| Where the data are | In the USA. Europe only in the plan for big companies ([source](https://support.airtable.com/docs/data-residency-at-airtable)) | Frankfurt, if you choose it at the start |

Both would do? Take Neon for private data, Airtable for lists that people work with.

## Rules
- **Say for every field who writes it:** the app, n8n or a person. The app never changes the fields of a person, such as notes.
- **A person can change every row at any time.** Read before you show, and expect empty fields: Airtable leaves them out of the answer.
- **Money** is a field of the type Currency. Airtable sends it as a number, so the app turns it into an exact amount at once: `Decimal(str(value))`.
- **Status** is a single choice with few words that follow each other: New > In progress > Approved, Edited, Rejected. Who takes a row locks it with a time, and the lock ends by itself after 30 minutes.
- **Save the whole story of a decision:** what the AI suggested, what the person made of it, and why.
- **No names of employees** in logs of work. Count per team, never per person.
- Ten rows per request and five requests per second. `airtable.py` keeps to that and waits when Airtable asks for it.
- Calculate the requests before you log every small step. Look up the numbers of the plan.
- Renaming a field breaks every flow that uses its name.
- Airtable only holds a copy? Then the app goes on without a token, and the files stay the truth.

## Done when
A second run adds no row, a wrong field name gives a text that names the field, and the checks pass without a token.
