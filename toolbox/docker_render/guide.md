# Render and Docker: put the app online

| The app | Take |
| --- | --- |
| Only Python packages | Render without Docker: `render.yaml` |
| Also needs programs such as fonts, OCR or ffmpeg | Render with the `Dockerfile` |
| Demo or private use, may sleep | Free plan. The first visit after a pause takes up to a minute |
| Must be awake, or needs files that stay | A paid plan with a disk, or the free plan with Neon or Airtable for the data |

| File | Goes to |
| --- | --- |
| `render.yaml` | the root of the repo |
| `Dockerfile` and `dockerignore.txt` | the root, the second one as `.dockerignore`. Only with Docker |

## Start
1. Try it like the host, in a fresh environment: `PORT=10000 python app.py`. Then open `http://localhost:10000`.
2. Private data? First the sign-in, it is part of the tool `gradio`.
3. Push, then on render.com: New > Blueprint > choose the repo. Render asks for the values of the keys.
4. Switch "Auto Sync" of the Blueprint off. Else a change of `render.yaml` goes online by itself.
5. Open the app on your phone and do the main thing once.

## Rules
| Rule | Why |
| --- | --- |
| The owner deploys by hand, after the merge | Agents never put anything online |
| Ask first whether a deploy is needed: `docs/performance.md` has the command | 6 of 66 deploys in one project changed nothing |
| The app listens on `0.0.0.0` and the `PORT` of the host | Else Render finds no open door |
| Write the Python version down | Render's own choice changes |
| `.dockerignore` forbids everything first, then names what the app needs | No private file slips in. A new file needs its line there, and the build opens the app once to notice when it is missing |
| The free plan loses files at every restart | Data go to a database |
| Save memory before you pay for more: few things at the same time, small caches | 512 MB are quickly full. Watch the curve for some days |
| A long job sends a sign of life or runs in the background | Browsers give up after a minute or two |

## Way back
Render keeps the old versions: Deploys > the last good one > Rollback. Say in the pull request which commit that is.

## Done when
The live app shows the new version on a phone, the log has no error, and nothing opens without the sign-in.
