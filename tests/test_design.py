"""Opens every screen in a real browser, as a phone and as a laptop, and measures the rules of docs/design.md.

It goes through the tabs by itself, so it also checks the screens that come later.
Pictures of all screens are in outputs/look/ afterwards. Look at them before you say that a screen is done.
Needs requirements-dev.txt and Google Chrome. Without them it is skipped on a computer, but never on GitHub.
"""
import os
import re
import shutil
import unittest
from pathlib import Path

import app

try:
    from playwright.sync_api import Error, sync_playwright
except ImportError:
    sync_playwright = None

ROOT = Path(__file__).resolve().parents[1]
LOOK = ROOT / "outputs" / "look"
SIZES = {"phone": dict(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=2),
         "laptop": dict(viewport={"width": 1280, "height": 800})}

# Runs in the browser and returns the problems of what is visible right now, in words
MEASURE = """phone => {
  const app = document.querySelector('#app'), problems = [], width = innerWidth;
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
    if (!field && !n.innerText.trim() && !n.ariaLabel) problems.push('A button has no name');
    if (field && !n.labels?.length && !n.ariaLabel) problems.push(name(n) + ' is a field without a name above it');
  }
  for (const row of all.filter(n => n.matches('.row'))) {
    const boxes = [...row.children].map(n => n.getBoundingClientRect());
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
class Design(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.play = sync_playwright().start()
        cls.addClassCleanup(cls.play.stop)
        try:
            cls.browser = cls.play.chromium.launch(channel="chrome")
        except Error:
            if os.getenv("CI"):
                raise
            raise unittest.SkipTest("Needs Google Chrome") from None
        cls.addClassCleanup(cls.browser.close)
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
                tabs = view.locator("#app .nav button")
                self.assertGreater(tabs.count(), 0)
                for number in range(tabs.count()):
                    name = tabs.nth(number).inner_text().strip()
                    tabs.nth(number).click()
                    view.locator("#app .waiting").first.wait_for(state="detached")
                    self.check(view, size, name)
                    main = view.locator("#app .screen:visible .head .button.main")
                    if main.count() == 1:  # the form behind the main button
                        main.click()
                        if view.locator("#app .sheet").count():
                            self.check(view, size, name + "_form")
                            view.keyboard.press("Escape")
                            view.locator("#app .sheet").wait_for(state="detached")
                self.assertEqual(errors, [], f"{size}: the browser reports an error")


if __name__ == "__main__":
    unittest.main()
