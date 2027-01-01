# Gradio: the screens

**Use it for** every app that people open in a browser. How screens look and behave is in `docs/design.md`.

| Way | For |
| --- | --- |
| Our own screens in one `gr.HTML`, like the starter app | An app that people use often, above all on a phone |
| The ready parts of Gradio | A quick test, a small tool inside a company, a form or chat in front of an n8n flow |

## Our own screens
- JavaScript calls one Python function: `server_functions=[actions.command]`. A new button is a new entry in `ACTIONS`.
- `app.py` starts the app and holds no logic. Python calculates, the screen shows.
- Styles go into `head` of `launch()`. What goes through `css=` gets rewritten: rules inside `@media` change, `@container` gets lost.
- A part that sticks while you scroll needs `overflow: clip` around it, because Gradio's boxes have `overflow: hidden`.

## Ready parts
- In Gradio 6 `theme` and `css` belong to `launch()`, not to `gr.Blocks()`. All colours, fonts and CSS in one file, `frontend/style.py`.
- Always light: set the dark values of the theme to the light ones, else a phone in dark mode mixes both.
- `gr.Row(equal_height=True)` lets boxes end on one line, `min_width=320` puts columns under each other on a phone.
- `gr.Tabs`: one tab per job of the person. Beside the fields a card "How to use": four steps and one tip.
- Emojis or icons in a label must not change the value that goes on: use pairs, `("Road bike", "road")`.
- The time limit for the call behind a button is longer than the slowest real run.
- Only the look changed? Prove that every button still calls the same function with the same fields.

## Sign-in
Gradio's own `auth=` forgets every device when a free server sleeps, and its page needs its own CSS for phones. So there is a ready one.

| File | Goes to |
| --- | --- |
| `login.py` | `backend/login.py` |
| `sign_in.html` | `frontend/sign_in.html`. Its look comes from `theme.css` by itself |
| `test_login.py` | `tests/test_login.py`. Add `test_login` to `ALONE` in `tests/run.py` |

In `app.py`: `from backend import login`, then `start(app_kwargs=login.door())`. Set `APP_USER` and `APP_PASSWORD`, at least twelve letters. One user, one password. More people with different rights need a real service for accounts.

## Done when
`python3 tests/run.py design login` passes, and you opened the app once on a real phone.
