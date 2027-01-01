# Coding

## How to write it
- **Smallest change that meets the card.** No extra features, options, files or layers "for later".
- Look for an existing function before you write a new one.
- Beginner-friendly: short functions, clear names, few lines. A `#` comment says why, not what.
- Change only the files of your task. What worked before still works, and the checks show it.
- Delete code that nobody uses any more. Git remembers it.

## Where it goes
- `backend/` calculates and reads data. It knows nothing about the screen.
- `backend/actions.py` is the one door for the screens. A new button gets a new entry in `ACTIONS`.
- `frontend/app.js` holds the screens. It uses the building blocks of `ui.js`, asks Python with `send()` and shows the answer. It never calculates.
- `app.py` connects the two and starts the app.
- Invented demo data go into `data/`, private data into `private/` or outside the repo.
- **Today is the day on the device of the person.** The screen sends it, and the server never asks its own clock: it lives in UTC, and shortly after midnight in Berlin that is still yesterday.

## Packages and facts
- No new package when a few lines do the job. A new one needs a fixed version in `requirements.txt` and a row in the decision log.
- Look up the current official guide before you use a library, a price or a model name. What you remember may be old.

## Errors
- Say in plain words what happened and what the person can do now.
- Never hide an error. No empty `except`.
- A failed source or service keeps the last good data and shows its date.

## When the app uses an AI model
- Every request to a model goes through one function. It counts the cost and stops at a monthly limit. The toolbox has a ready one.
- The app still works when the model is off, slow or wrong.
- The model suggests, a person decides. It saves, sends and deletes nothing by itself.
- Code calculates numbers and scores, the model never does.
- Send only the fields the model needs. No names, contact details, notes or keys.

## When the app goes online
- Private data need a sign-in first. The toolbox has a tested one.
- On your own computer the app listens only to this computer. Online it uses the address and the `PORT` of the host.
- Keys are settings of the host, never part of the repo.
