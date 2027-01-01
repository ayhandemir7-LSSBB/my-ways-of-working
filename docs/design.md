# Design: how the screens look and behave

Read this before you build or change a screen. These rules come from finished apps and from the corrections the owner had to repeat there. `python3 tests/run.py design` measures the ones marked with ✓ on a phone and on a laptop.

## 1. First the look, then the code
Each app gets its own look. Never ship the standard look of a tool, and never copy the look of the last project.

1. Show the owner **three directions** as pictures of one real screen at phone size, with your recommendation. At the kick-off a tool of the toolbox draws them. Build nothing else before the choice.
2. The choice fixes: one accent colour, one font, the corners, and one detail that belongs to the subject. A money app can look like a measuring instrument, a music app can show one colour per instrument.
3. Colours, font and corners go into `frontend/theme.css`, and nowhere else. The one detail is a few lines in `frontend/ui.css`: they wait as code in the spec of the first card with a screen.

The owner can skip this choice. Then the neutral starter look stays, and all other rules here still count.

Always light, also when the phone is in dark mode. Fonts are files in `frontend/fonts/`, never loaded from another company.

## 2. Phone first
| Rule | Value |
| --- | --- |
| Design for 390 px, then look at 1000, 1280 and 1600 px | The phone is the main device |
| ✓ Nothing is wider than the screen, nobody scrolls sideways | A wide table becomes a list of cards. Only a row of pills may move |
| ✓ Everything you can tap is at least 44 px high | Buttons and fields here have 48 |
| ✓ Text in fields is at least 16 px | Else an iPhone zooms in and stays there. Also on the sign-in page |
| ✓ Text has a contrast of 4.5 or more | 3 for large text |
| Main things stay in reach of the thumb | Tabs float at the bottom, forms come up from the bottom |
| Keep clear of the edges of the phone | `env(safe-area-inset-bottom)` is already in `ui.css` |
| Laptop from 1000 px | Menu on the left, two columns, forms in the middle |

## 3. Buttons and lines
- ✓ One main button per screen: solid. The second has a line, the third is only text. Deleting is red.
- ✓ Buttons in one row have the same width and height and start and end on one line. Texts have the same size. Use `.row`.
- ✓ Boxes side by side end at the same height. A field and its button stand on one line.
- The text says what happens, "Save idea" and not "OK". Two or three words, never cut off.
- ✓ A field has its name above it, never only inside. An icon without text has a name for screen readers.
- Icons are thin lines from `icons.js`. No emojis on the screens.

## 4. Which part when
All parts are in `frontend/ui.js`, each with a comment that says how to use it. Use them before you invent a new one. While the starter app is still there, its tab "Parts" shows them.

| The person wants to | Use |
| --- | --- |
| choose one of two to five | `pills()` |
| switch something on or off | `toggle()`, works at once without a save button |
| add or change something | `sheet()` with the fields and one `button('Save …', 'main wide', …)` |
| do more with one line of a list | a round button with three dots and `menu()` |
| delete or do something that cannot be taken back | `hold()` |
| search | `search()`, a round button that opens into a field |
| wait for parts that can be counted | `progress()` in the button |
| wait longer than two seconds | `steps()` with the real steps, at most seven, and the time you measured |
| wait shorter | `waiting()`, grey shapes that keep the place |
| know that it worked | `notice()` |
| see what changed in a list | `glide()`, every line moves to its new place |
| understand the screen | `guide()`: four steps with the key word in bold and one tip, beside the fields |
| see examples | `panel()`, closed at first |
| start with nothing | `.empty`: say what belongs here and how to start |
| copy or share a text | Some browsers forbid it, for example the one inside another app. Then try the next way, and at the end mark the text and let the person go on |

## 5. Motion
Motion explains what just happened. It is fast (120 to 350 ms), never delays an action and ends on a clear result. It stops when the phone asks for less motion. The parts above already do this.

An app may add one or two touches of its own, when they fit the subject: digits that roll to the new number, a button that leans towards the pointer, a tile that tilts with the speed of the swipe, a heart that fills like water. More than two is too much.

## 6. Words on the screen
- Short, simple words. No technical terms, no "error 500", no "invalid input".
- A problem says what to do next: "Please write down the idea. A few words are enough." What the person typed stays.
- The same thing has the same name on every screen, in the README and in the code.
- A README starts with what the reader gets: what it is, how it works, what it brings. Then how to start. Who made it, why and how comes after that.
- Numbers have a unit, and figures of one column have the same width (`font-variant-numeric: tabular-nums`).
- Green and red only for good and bad. Never say something with colour alone.

## 7. Pictures, diagrams and charts
- Light background. The title says the finding, not the topic.
- Names stand directly at the lines and bars. The same colour means the same thing on all screens.
- On a phone a tap on the chart shows the number.
- Explain a process as a picture: one map for the person who uses it, one for the person who builds it.

## 8. Before you say "done"
1. Run `python3 tests/run.py design`.
2. Open the pictures in `outputs/look/` and look at them like the owner on the sofa with a phone. What would he or she send back?
3. Click the path once yourself: add, change, delete, search, wait, make a mistake.
4. Show the owner the pictures. A change of the look never changes what the app does.
