"""The sign-in of the app. Nothing else opens without it.

The device keeps a signed cookie for 90 days. The signature comes from the password, so the server can sleep or
restart without signing anyone out, and a new password signs out every device.

Put it to use: this file into backend/, sign_in.html into frontend/, test_login.py into tests/. Then in app.py:
    from backend import login
    page.launch(..., app_kwargs=login.door())
APP_USER and APP_PASSWORD are settings of the host. On your own computer they come from .env.
"""
import hashlib
import hmac
import os
import re
import time
from pathlib import Path
from urllib.parse import parse_qs

from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response
from starlette.routing import Route

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
COOKIE = "app_session"
STAY = 90 * 24 * 60 * 60  # seconds a device stays signed in, counted from the last visit
TRIES, PAUSE = 5, 60      # after five wrong tries, wait a minute
SHORTEST = 12             # letters of the password
LONGEST = 2000            # letters of a whole sign-in form, so that nobody can fill the memory
# what opens without the sign-in: its own pages, Gradio's start check and the font of the page
OPEN = re.compile(r"/sign-in|/sign-out|/gradio_api/startup-events|/gradio_api/file=frontend/fonts/\w[\w-]*\.(?:woff2|ttf)")


def html(problem=""):
    """The sign-in page in the look of the app: the colours, corners and the font come from theme.css."""
    page, theme = ((FRONTEND / name).read_text(encoding="utf-8") for name in ("sign_in.html", "theme.css"))
    return re.sub(r"/\*THEME.*?\*/", lambda _: theme, page).replace("<!--PROBLEM-->", problem)


class Login:
    """Knows the user, checks the cookie and shows the sign-in page."""

    def __init__(self, user, password):
        if not user or len(password) < SHORTEST:
            raise SystemExit(f"Set APP_USER and APP_PASSWORD first. The password needs at least {SHORTEST} letters.")
        self.key = hashlib.scrypt(password.encode(), salt=b"app sign-in", n=2**14, r=8, p=1)
        self.right = self.sign(user.casefold() + "\n" + password)
        self.wrong = []  # the times of the wrong tries

    def sign(self, text):
        return hmac.new(self.key, text.encode(), "sha256").hexdigest()

    def signed_in(self, request):
        until, _, signature = request.cookies.get(COOKIE, "").partition(".")
        # the signature first: only numbers we wrote ourselves are read
        return hmac.compare_digest(signature.encode(), self.sign(until).encode()) and int(until) > time.time()

    def remember(self, answer, request):
        until = str(int(time.time()) + STAY)
        https = request.headers.get("x-forwarded-proto") == "https"  # Render ends https before our server
        answer.set_cookie(COOKIE, f"{until}.{self.sign(until)}", max_age=STAY, httponly=True, samesite="lax", secure=https)
        return answer

    def page(self, problem="", status=200):
        return HTMLResponse(html(problem), status, headers={"Cache-Control": "no-store"})

    async def sign_in(self, request):
        if request.method != "POST":
            return RedirectResponse("/", 303) if self.signed_in(request) else self.page()
        body = b""
        async for part in request.stream():
            body += part
            if len(body) > LONGEST:
                return Response(status_code=413)
        # count only now: no `await` follows, so many tries at the same moment cannot pass together
        self.wrong = [moment for moment in self.wrong if moment > time.time() - PAUSE]
        if len(self.wrong) >= TRIES:
            return self.page("Too many tries. Wait a minute.", 429)
        form = parse_qs(body.decode(errors="replace"))
        typed = form.get("user", [""])[0].strip().casefold() + "\n" + form.get("password", [""])[0]
        # compare signatures, so the time it takes says nothing about the password
        if not hmac.compare_digest(self.sign(typed), self.right):
            self.wrong.append(time.time())
            return self.page("The name or the password is wrong.", 401)
        return self.remember(RedirectResponse("/", 303), request)

    async def sign_out(self, request):
        answer = RedirectResponse("/sign-in", 303)
        answer.delete_cookie(COOKIE)
        return answer


class Door:
    """Stands in front of Gradio and lets only signed-in requests through."""

    def __init__(self, app, login):
        self.app, self.login = app, login

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan" or OPEN.fullmatch(scope["path"]):
            return await self.app(scope, receive, send)
        request = Request(scope) if scope["type"] == "http" else None
        if request and self.login.signed_in(request):
            return await self.app(scope, receive, self.renew(send, request) if scope["path"] == "/" else send)
        answer = RedirectResponse("/sign-in", 303) if scope["path"] == "/" else Response(status_code=401)
        return await answer(scope, receive, send)

    def renew(self, send, request):
        """Every visit starts the 90 days again."""
        async def with_cookie(message):
            if message["type"] == "http.response.start":
                message["headers"] = [*message["headers"], *(h for h in self.login.remember(Response(), request).raw_headers if h[0] == b"set-cookie")]
            await send(message)
        return with_cookie


def door():
    """What Gradio's launch needs as `app_kwargs`."""
    login = Login(os.getenv("APP_USER", ""), os.getenv("APP_PASSWORD", ""))
    routes = [Route("/sign-in", login.sign_in, methods=["GET", "POST"]), Route("/sign-out", login.sign_out)]
    return {"routes": routes, "middleware": [Middleware(Door, login=login)]}
