# Neon: the database

**Use it for** data that must survive a restart. A free Render server forgets its files, so the data go to Postgres on Neon. On your own computer and in the tests the same code runs on SQLite.

| File | Goes to | Packages |
| --- | --- | --- |
| `db.py` | `backend/db.py` | `sqlalchemy`, `psycopg[binary]`, for the backup also `openpyxl` |

It ran on SQLite and on Postgres 16 on 1 January 2027.

## Start
1. On neon.com make a project in the **same region as the host**, for Render Frankfurt also Frankfurt. The region cannot be changed later.
2. Press Connect, switch "Connection pooling" off and copy the address. It is a password: it goes only into `.env` and into the settings of the host, as `DATABASE_URL`.
3. On your computer start with `DATABASE_URL=sqlite:///private/app.db`.

## Rules
| Rule | Why |
| --- | --- |
| Money is a `Decimal`, and sums are made in Python | SQLite has no exact numbers. 0.10 + 0.20 must be 0.30 |
| `with Session(engine) as session, session.begin():` around every change | All of it is saved or nothing |
| `pool_pre_ping=True` and few connections | The database sleeps when nobody uses it, and an old connection is dead |
| A missing price or rate is "missing", never 0 | A total that hides something cannot be explained |
| An error shows its kind, never its text | The text can name the server and the user |
| Load what one answer needs once, then calculate | Every trip to the database costs time |
| `create_all` adds missing tables and never changes one that is there | A new column needs a small script, a backup and the owner's yes |
| The address of the real data stands only in the start of `app.py`. Every check gets a new, empty list in a temporary folder | A check must never open or change `private/app.db` |
| Run the tests once on Postgres before you go online | The two databases differ in dates, sorting and capital letters |

## Backup
- The free plan goes back only 6 hours ([source](https://neon.com/docs/postgres/backup-restore/history-window)), so the app needs its own copy.
- One button exports everything as an Excel file, and the app reminds after 30 days.
- Try the way back before you need it: read the file into a new, empty database and compare the totals.

## Done when
The app starts with an empty database, a restart loses nothing, and the backup has been read back once.
