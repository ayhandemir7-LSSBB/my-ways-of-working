"""The sign-in page, the cookie, and that nothing else opens without them. Goes into tests/ together with login.py."""
import asyncio
import os
import re
import unittest
from unittest.mock import patch

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")  # before the import, so Gradio reports nothing
import gradio as gr
import httpx
from starlette.requests import Request

from backend import login

USER, PASSWORD = "Test User", "a long test password"
FORM = {"user": USER, "password": PASSWORD}


def all_addresses(routes, before=""):
    for route in routes:
        inside = getattr(route, "original_router", route)
        if getattr(inside, "routes", None):
            yield from all_addresses(inside.routes, before + getattr(getattr(route, "include_context", None), "prefix", ""))
        else:
            yield before + getattr(route, "path", ""), getattr(route, "methods", None) or {"GET"}


class SignIn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with gr.Blocks() as cls.page:
            gr.Markdown("Private")
        with patch.dict("os.environ", APP_USER=USER, APP_PASSWORD=PASSWORD):
            _, cls.url, _ = cls.page.launch(prevent_thread_lock=True, quiet=True, app_kwargs=login.door())
        cls.addClassCleanup(cls.page.close)

    def setUp(self):
        self.ask = httpx.Client(base_url=self.url, timeout=20)
        self.addCleanup(self.ask.close)
        with patch.object(login, "PAUSE", 0):  # forget the wrong tries of the other tests
            self.ask.post("/sign-in", data=FORM)
        self.ask.cookies.clear()

    def test_every_address_is_closed(self):
        found, tried = {}, 0
        for path, methods in all_addresses(self.page.app.routes):
            for start in ("", "/gradio_api"):
                address = start + re.sub(r"{[^}]+}", "x", path) or "/"
                for method in methods - {"HEAD", "OPTIONS"}:
                    tried += 1
                    code = self.ask.request(method, address).status_code
                    if code != 401:
                        found[f"{method} {address}"] = code
        self.assertGreater(tried, 100)  # else the addresses were not found
        self.assertEqual(found, {"GET /sign-in": 200, "GET /sign-out": 303, "GET /": 303, "GET /gradio_api/startup-events": 200})

    def test_without_signing_in_only_the_font_of_the_page_opens(self):
        self.assertIn("--paper:", self.ask.get("/sign-in").text)  # the look of the app
        for file, closed in {"fonts/Name.woff2": False, "fonts/../theme.css": True, "fonts/..%2Ftheme.css": True, "fonts/a/Name.woff2": True, "theme.css": True}.items():
            with self.subTest(file):
                code = self.ask.get(f"/gradio_api/file=frontend/{file}").status_code
                self.assertEqual(code == 401, closed, code)

    def test_a_wrong_name_or_password_stays_outside(self):
        for user, password in ((USER, "wrong"), ("Somebody", PASSWORD), ("", "")):
            answer = self.ask.post("/sign-in", data={"user": user, "password": password})
            self.assertEqual((answer.status_code, "set-cookie" in answer.headers), (401, False))
            self.assertIn("The name or the password is wrong.", answer.text)

    def test_the_right_password_opens_the_app_and_sign_out_closes_it(self):
        answer = self.ask.post("/sign-in", data={"user": " test user ", "password": PASSWORD}, headers={"x-forwarded-proto": "https"})
        cookie = answer.headers["set-cookie"].lower()
        self.assertEqual((answer.status_code, answer.headers["location"]), (303, "/"))
        self.assertTrue(all(word in cookie for word in ("httponly", "samesite=lax", "secure", f"max-age={login.STAY}")), cookie)
        self.ask.post("/sign-in", data=FORM)  # this computer has no https
        home = self.ask.get("/")
        self.assertEqual((home.status_code, login.COOKIE in home.headers["set-cookie"]), (200, True))
        self.ask.get("/sign-out")
        self.assertEqual(self.ask.get("/").status_code, 303)

    def test_five_wrong_tries_mean_a_pause_even_at_the_same_moment(self):
        door = login.Login(USER, PASSWORD)

        async def slow_body():
            await asyncio.sleep(0.05)  # all others have asked by now
            return {"type": "http.request", "body": b"user=x&password=wrong"}

        async def all_together():
            scope = {"type": "http", "method": "POST", "path": "/sign-in", "headers": []}
            return await asyncio.gather(*(door.sign_in(Request(scope, slow_body)) for _ in range(30)))

        codes = [answer.status_code for answer in asyncio.run(all_together())]
        self.assertEqual((codes.count(401), codes.count(429)), (login.TRIES, 30 - login.TRIES))

    def test_a_huge_form_is_refused(self):
        self.assertEqual(self.ask.post("/sign-in", content=b"password=" + b"x" * 100_000).status_code, 413)

    def test_a_restart_keeps_the_device_and_a_new_password_does_not(self):
        late = "9999999999"
        for password, code in ((PASSWORD, 200), (PASSWORD + "2", 303)):
            cookie = f"{login.COOKIE}={late}.{login.Login(USER, password).sign(late)}"
            self.assertEqual(httpx.get(self.url, headers={"cookie": cookie}, timeout=20).status_code, code)

    def test_a_short_password_stops_the_start(self):
        with self.assertRaises(SystemExit):
            login.Login(USER, "short")


if __name__ == "__main__":
    unittest.main()
