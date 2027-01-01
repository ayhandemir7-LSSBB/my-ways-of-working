# Looks: three directions the owner can choose from

**Use it** at the kick-off, or later when the app needs a new look. It draws one real screen of the project in three looks, side by side, at phone size. It took a fresh agent 113 lines of its own code to do this, so the code is here now.

| File | What it is |
| --- | --- |
| `looks.py` | Draws and measures the pictures. Nothing to change in it |
| `screen.js` | The screen. Example: an app for the news |
| `A Newspaper.css`, `B Morning coffee.css`, `C Timetable.css` | One look each: colours, font, corners and one detail |

## Start
1. `.venv/bin/python toolbox/looks/looks.py` copies the example into `outputs/kickoff/` and draws it.
2. Change the files **there**: first `screen.js`, then the three looks. The name of a `.css` file stands above its picture. Styles that all three share, for example for a new kind of line, go into `all.css`.
3. Run it again, look at `outputs/kickoff/looks.png` yourself, then show it to the owner with your recommendation.

## Rules
- **A real screen** with invented data and the parts of `frontend/ui.js`. Not a poster.
- **Three ideas that belong to the subject** and differ in more than the colour. For an app that remembers what you lent: a wall with tools, a card of a library, a ticket of a cloakroom.
- **One detail per look**, a few lines of CSS. More than that makes a screen loud.
- It measures every look like the finished app. Repair what it reports before the owner sees it.
- Another font: a free one from [Google Fonts](https://github.com/google/fonts/tree/main/ofl), the file and its `OFL.txt`. Put it next to the look and name it there: `@font-face { font-family: "Name"; src: url("Name.ttf"); font-weight: 100 1000; }`
- Red and green are for problems and good news, so they are not the one colour of a look.

## After the choice
1. Colours, font and corners go into `frontend/theme.css`, the font with its licence into `frontend/fonts/`. First make the font small, in a test 240 KB became 89: `uvx --from "fonttools[woff]" fonttools ttLib.woff2 compress Name.ttf`
2. `outputs/` is never committed. So the detail, `all.css` and the code of `screen.js` go into the spec of the first card with a screen. That card moves them into `frontend/`.
3. A picture for the README goes into `screenshots/`.

## Done when
The owner has chosen, and `python3 tests/run.py design` passes in the new look.
