"""Opens every screen in a real browser, as a phone and as a laptop, and measures the rules of docs/design.md.

It goes through the tabs by itself, so it also checks the screens that come later.
Pictures of all screens are in outputs/look/ afterwards. Look at them before you say that a screen is done.
Needs requirements-dev.txt and Google Chrome. Without them it is skipped on a computer, but never on GitHub.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import app

try:
    from playwright.sync_api import Error, expect, sync_playwright
except ImportError:
    sync_playwright = None

ROOT = Path(__file__).resolve().parents[1]
LOOK = ROOT / "outputs" / "look"
SIZES = {"phone": dict(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=2),
         "laptop": dict(viewport={"width": 1280, "height": 800})}

# Runs in the browser and returns the problems of what is visible right now, in words
MEASURE = """phone => {
  const app = document.querySelector('#app') || document.body, problems = [], width = innerWidth;
  const name = n => '"' + (n.innerText || n.ariaLabel || n.placeholder || n.className || n.tagName).trim().split('\\n')[0].slice(0, 40) + '"';
  const seen = n => n.checkVisibility({visibilityProperty: true}) && n.getClientRects().length > 0;
  const inMovingRow = n => n.closest('.pills') && !n.matches('.pills');
  const colour = text => { const [r, g, b, a = 1] = text.match(/[\\d.]+/g).map(Number); return {r, g, b, a}; };
  const light = ({r, g, b}) => [r, g, b].map(x => (x /= 255) <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4).reduce((sum, x, k) => sum + x * [.2126, .7152, .0722][k], 0);
  const behind = n => { for (; n; n = n.parentElement) { const c = colour(getComputedStyle(n).backgroundColor); if (c.a > .9) return c; } return {r: 255, g: 255, b: 255}; };
  const all = [...app.querySelectorAll('*')].filter(seen);

  for (const n of all.filter(n => !inMovingRow(n))) {
    const box = n.getBoundingClientRect();
    if (box.width && (box.right > width + 1 || box.left < -1)) { problems.push(name(n) + ' is wider than the screen'); break; }
  }
  const controls = all.filter(n => n.matches('button, a[href], select, summary, input:not([type=hidden]), textarea'));
  for (const n of controls) {
    const box = n.getBoundingClientRect(), field = n.matches('input, textarea, select');
    if (phone && box.height < 43.5) problems.push(name(n) + ' is ' + Math.round(box.height) + ' px high, it needs 44');
    if (field && parseFloat(getComputedStyle(n).fontSize) < 16) problems.push(name(n) + ' has text below 16 px, an iPhone zooms in');
    if (['date', 'time', 'month'].includes(n.type) && getComputedStyle(n).appearance !== 'none') problems.push(name(n) + ' needs "appearance: none", else it is wider than its box on an iPhone');
    if (!field && !n.innerText.trim() && !n.ariaLabel) problems.push('A button has no name');
    if (field && !n.labels?.length && !n.ariaLabel) problems.push(name(n) + ' is a field without a name above it');
  }
  for (const row of all.filter(n => n.matches('.row'))) {
    const boxes = [...row.children].map(n => n.getBoundingClientRect());
    if (row.querySelector(':scope > .field')) { // a field has its name above, so only the lower line counts
      if (boxes.some(b => Math.abs(b.bottom - boxes[0].bottom) > 1)) problems.push('A field and its button are not on one line: ' + name(row));
      continue;
    }
    if (boxes.some(b => Math.abs(b.top - boxes[0].top) > 1 || Math.abs(b.height - boxes[0].height) > 1 || Math.abs(b.width - boxes[0].width) > 1)) problems.push('The buttons of a row differ: ' + name(row));
  }
  for (const line of all.filter(n => n.matches('.columns'))) {
    const ends = {};
    for (const n of line.children) { const b = n.getBoundingClientRect(); (ends[Math.round(b.top)] ||= []).push(b.bottom); }
    if (Object.values(ends).some(list => Math.max(...list) - Math.min(...list) > 1)) problems.push('Boxes side by side end at different heights');
  }
  for (const n of all) {
    const style = getComputedStyle(n), size = parseFloat(style.fontSize), big = size >= 24 || (size >= 18.6 && style.fontWeight >= 700);
    if (![...n.childNodes].some(c => c.nodeType === 3 && c.textContent.trim()) || n.closest(':disabled, [aria-busy=true], [aria-hidden=true]')) continue;
    const a = light(colour(style.color)), b = light(behind(n)), contrast = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    if (contrast < (big ? 3 : 4.5)) problems.push(name(n) + ' is hard to read, contrast ' + contrast.toFixed(1));
  }
  const main = all.filter(n => n.matches('.screen .button.main')).length;
  if (main > 1) problems.push(main + ' main buttons on one screen');
  return [...new Set(problems)];
}"""

# nothing moves any more, so the picture and the numbers show the final state
STILL = "document.querySelector('#app').getAnimations({subtree: true}).every(a => a.playState !== 'running')"


class Theme(unittest.TestCase):
    def test_colours_and_fonts_are_only_in_the_theme(self):
        # #app is no colour, a colour has only the letters a to f
        outside = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b(?![-\w])|\brgba?\(|font-family|@import|https?://fonts")
        for file in [ROOT / "app.py", *(ROOT / "frontend").glob("*.css"), *(ROOT / "frontend").glob("*.js")]:
            if file.name not in ("theme.css", "icons.js"):
                with self.subTest(file.name):
                    self.assertEqual(outside.findall(file.read_text(encoding="utf-8")), [], "Give it a name in frontend/theme.css")


@unittest.skipUnless(sync_playwright or os.getenv("CI"), "Needs requirements-dev.txt")
class InBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.play = sync_playwright().start()
        cls.addClassCleanup(cls.play.stop)
        try:
            # the pictures show the day before the month, as in Europe. On a real phone the phone decides how a date looks
            cls.browser = cls.play.chromium.launch(channel="chrome", env={**os.environ, "LANGUAGE": "en_GB"})
        except Error:
            if os.getenv("CI"):
                raise
            raise unittest.SkipTest("Needs Google Chrome") from None
        cls.addClassCleanup(cls.browser.close)


class Parts(InBrowser):
    """The building blocks of ui.js without the app, so these checks stay when the starter app goes."""

    def open(self, script):
        window = self.browser.new_context(**SIZES["phone"])
        self.addCleanup(window.close)
        view = window.new_page()
        view.clock.install()  # the time moves only when a check says so
        style, parts = app.read("theme.css", "ui.css"), app.read("icons.js", "ui.js")
        view.set_content(f"{app.VIEWPORT}<style>{style}</style><div id=app><section class=screen></section></div><script>window.log = [];"
                         f"const element = document.body, server = {{command: async () => ({{error: 'Please try tomorrow.'}})}};"
                         f"{parts};const view = $('.screen');{script}</script>")
        return view

    def test_holding_works_once_and_again_after_a_problem(self):
        view = self.open("view.append(hold('Hold to delete', async () => { log.push('deleted'); if (log.length < 2) throw 0; }));")
        view.evaluate("addEventListener('unhandledrejection', event => event.preventDefault())")
        view.locator(".hold").focus()

        def hold(time):
            view.keyboard.down("Enter")
            view.clock.run_for(time)
            view.keyboard.down("Enter")  # a key that stays down repeats itself
            view.clock.run_for(1000 if time > 900 else 0)
            view.keyboard.up("Enter")
            view.clock.run_for(2000)
            return view.evaluate("[log.length, !!$('.hold.on, .hold.done')]")

        self.assertEqual(hold(500), [0, False], "Let go too early: nothing happens, also later")
        self.assertEqual(hold(1000), [1, False], "One hold is one action")
        self.assertEqual(hold(1000), [2, False], "After a problem it can be held again")

    def test_a_second_tap_does_not_disturb_the_progress(self):
        view = self.open("view.append(button('Update', '', box => progress(box, 2, k => new Promise(done => log.push(done)), 'Ready')));")
        box = view.get_by_role("button")
        box.click()
        view.evaluate("log[0]()")
        view.get_by_text("1 of 2").wait_for()
        box.click()
        self.assertEqual(view.evaluate("[log.length, $('.button em').style.transform]"), [2, "scaleX(0.5)"])
        view.evaluate("log[1]()")
        view.get_by_text("Ready").wait_for()
        view.clock.run_for(1500)
        self.assertEqual(box.inner_text(), "Update")

    def test_the_keyboard_of_the_phone_does_not_cover_a_form(self):
        view = self.open("sheet('New', body => body.append(button('Save', 'main wide', () => {})));")
        view.wait_for_function(STILL)
        view.evaluate("""Object.defineProperties(visualViewport, {height: {value: 500}, offsetTop: {value: 0}});
                         visualViewport.dispatchEvent(new Event('resize'))""")
        view.wait_for_function(STILL)
        self.assertLessEqual(view.evaluate("$('.sheet').getBoundingClientRect().bottom"), 500)

    def test_a_form_saves_once_and_shows_its_problem(self):
        view = self.open("""sheet('New', (body, { close, wrong }) => {
            body.innerHTML = '<label class="field"><span>Name</span><input></label>'.repeat(12) + '<div class="row"><label class="field"><span>Day</span><input type="date"></label><label class="field"><span>Time</span><input type="time"></label></div>';
            body.prepend(button('Save', 'main', box => attempt(box, async () => { log.push('tap'); if (log.length < 2) throw new Error('Please write down a name.'); close(); }, wrong)));
        });""")
        save = view.get_by_role("button", name="Save")
        view.clock.run_for(1000)
        self.assertEqual(view.evaluate(MEASURE, True), [])
        save.click()
        problem = view.locator(".sheet .wrong")
        expect(problem).to_have_text("Please write down a name.")
        expect(problem).to_be_in_viewport()  # it stands below twelve fields
        view.evaluate("document.querySelector('.sheet .main').click()")
        view.evaluate("document.querySelector('.sheet .main').focus()")
        view.keyboard.press("Enter")  # the form is on its way out, a second tap changes nothing
        view.clock.run_for(1000)
        self.assertEqual(view.evaluate("log.length"), 2)
        expect(view.locator(".sheet")).to_have_count(0)

    def test_a_double_tap_in_a_menu_runs_once(self):
        view = self.open("""const box = button('More', '', () => menu(box, [['Change', () => log.push('run')]])); view.append(box);""")
        view.get_by_role("button", name="More").click()
        view.get_by_role("menuitem").dblclick()
        self.assertEqual(view.evaluate("log"), ["run"])

    def test_a_tap_on_the_next_row_opens_its_menu(self):
        view = self.open("""for (const n of ['A', 'B']) { const box = button(n, '', () => menu(box, [['Change ' + n, () => {}]])); view.append(box); }""")
        view.get_by_role("button", name="A").click()
        view.get_by_role("button", name="B").click()
        self.assertEqual(view.locator(".menu.open").all_inner_texts(), ["Change B"])

    def test_a_job_that_fails_says_why_and_the_button_works_again(self):
        view = self.open("""const place = make('<div></div>');
            view.append(button('Start', '', box => attempt(box, () => steps(place, 'Job', [['One', 60], ['Two', 60]], () => send('job')))), place);""")
        view.get_by_role("button").click()
        view.locator(".steps .stop").wait_for()
        self.assertIn("Please try tomorrow.", view.locator(".steps").inner_text())
        self.assertIsNone(view.get_by_role("button").get_attribute("aria-busy"))


class Design(InBrowser):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.page, (_, cls.url, _) = app.start(prevent_thread_lock=True, quiet=True)
        cls.addClassCleanup(cls.page.close)
        shutil.rmtree(LOOK, ignore_errors=True)

    def check(self, view, size, name):
        view.wait_for_function(STILL)
        view.screenshot(path=LOOK / f"{size}_{name}.png")
        with self.subTest(size=size, screen=name):
            self.assertEqual(view.evaluate(MEASURE, size == "phone"), [])

    def test_every_screen_follows_the_rules_on_phone_and_laptop(self):
        for size, device in SIZES.items():
            with self.browser.new_context(**device, reduced_motion="reduce") as window:
                view, errors = window.new_page(), []
                view.on("pageerror", lambda error, errors=errors: errors.append(str(error)))
                view.goto(self.url)
                view.locator("#app .nav button").first.wait_for()
                zoom = view.locator("meta[name=viewport]").last.get_attribute("content")
                self.assertNotRegex(zoom, "maximum-scale|user-scalable", "People must be able to zoom by hand")
                tabs = view.locator("#app .nav button")
                self.assertGreater(tabs.count(), 0)
                fonts = view.evaluate("document.fonts.ready.then(all => [...all].map(font => font.status))")
                self.assertNotIn("error", fonts, "A font of theme.css could not be loaded")
                for number in range(tabs.count()):
                    name = tabs.nth(number).inner_text().strip()
                    tabs.nth(number).click()
                    view.locator("#app .waiting").first.wait_for(state="detached")
                    self.check(view, size, name)
                    for opener, part in ((".search .round", "search"), ("[aria-haspopup=menu]", "menu")):
                        place = view.locator(f"#app .screen:visible {opener}").first
                        if place.count():  # what opens only after a tap
                            place.click()
                            self.check(view, size, f"{name}_{part}")
                            view.keyboard.press("Escape")
                    main = view.locator("#app .screen:visible .head .button.main")
                    if main.count() == 1:  # the form behind the main button
                        main.click()
                        if view.locator("#app .sheet").count():
                            self.check(view, size, name + "_form")
                            view.keyboard.press("Escape")
                            view.locator("#app .sheet").wait_for(state="detached")
                self.assertEqual(errors, [], f"{size}: the browser reports an error")

    def test_the_sign_in_page_follows_the_rules(self):
        if not (ROOT / "frontend" / "sign_in.html").exists():
            self.skipTest("This project has no sign-in page")
        from backend import login
        for size, device in SIZES.items():
            with self.browser.new_context(**device) as window:
                view = window.new_page()
                view.set_content(login.html())
                view.screenshot(path=LOOK / f"{size}_sign_in.png")
                with self.subTest(size=size):
                    self.assertEqual(view.evaluate(MEASURE, size == "phone"), [])


LOOKS = ROOT / "toolbox" / "looks" / "looks.py"
if LOOKS.exists():  # only until the kick-off has chosen the look
    class Looks(InBrowser):
        def test_the_example_for_the_kickoff_is_drawn_and_measured(self):
            with tempfile.TemporaryDirectory() as folder:
                done = subprocess.run([sys.executable, str(LOOKS), folder], capture_output=True, text=True)
                self.assertEqual((done.returncode, done.stdout.count("measured, all good")), (0, 3), done.stdout + done.stderr)
                self.assertTrue((Path(folder) / "looks.png").exists())


if __name__ == "__main__":
    unittest.main()
