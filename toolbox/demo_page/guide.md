# Demo page: show it without a server

**Use it** when others should try the app and the real one is private or asleep. It is one page with the real screens and invented answers, free on GitHub Pages.

| File | Goes to |
| --- | --- |
| `make_demo.py`, `answers.js` | `demo/` |
| `test_demo.py` | `tests/` |

1. Write the answers of your app into `answers.js`. Every action of `backend/actions.py` needs one.
2. `python demo/make_demo.py` builds `demo/index.html`. Run it again after every change of the screens.
3. The owner switches it on: GitHub > Settings > Pages > Deploy from a branch > `main`. The address ends with `/demo/`.

Is the repo private? GitHub Pages is free only for public repos. Then make a small public repo with nothing but the finished `index.html` and a short README. Example: [who-has-my-drill-demo](https://github.com/ayhandemir7-LSSBB/who-has-my-drill-demo).

## Rules
- **The demo opens the real files of `frontend/`.** A copy would look old after a week.
- **Only invented data.** One invented person for everything, for example Sam Taylor. Numbers from a script with a fixed start, so that everybody sees that they are invented.
- **The same questions to both.** `test_demo.py` asks the demo and Python, so that the two never drift apart.
- Say on the page that the data are invented. What the demo cannot do shows a friendly text, not an empty screen.
- Try it on an Android phone, an iPhone and a laptop. `playwright install webkit` brings the browser engine of the iPhone.

## Done when
The page opens without an account, works on a phone, and a search for real names, mails and amounts in it finds nothing.
