"""The game's own page and doors as the tests' client (package 115, part A).

The server answers its own page alone (`freesail.ui.guard`): at its own address, from its
own origin, with the mark it wrote into the page. A test that plays as the page plays as
the page does: `PageClient` is the browser on the machine itself at `http://localhost:8000`
with the page's mark in every request and in its socket's address, and the page's origin;
`DoorClient` is the machine's page and an agent's door side by side: on the doors' routes
it comes as `agents.remote.GameClient` comes (the same address, no origin, no mark, the
seating's key in its calls), elsewhere as the page.

The refusals themselves are tested through real sockets and real requests against a
running server (`LiveGame` below; truths 7-600 on, `tests/test_known_truths.py`).
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urljoin, urlsplit

from fastapi.testclient import TestClient

from freesail.ui.guard import DOORS_PREFIX, MARK_HEADER, MARK_QUERY

ROOT = Path(__file__).resolve().parents[1]
OWN = "localhost:8000"
ON_THE_MACHINE = ("127.0.0.1", 50000)

# A page's opening in a browser, each of its waits, in milliseconds (nudge 427): connected,
# her ship drawn. Beside twelve busy programs on four cores it takes 3 to 4 s; on the cloud's
# run 301 one page had not drawn her in Playwright's own 30 s, those before and after it in 5.
# A page that opens is waited for no longer than it takes; one that never does fails still.
PAGE_OPEN_MS = 120_000
# The game's page with its game in it. It says "connected" as its line to the server opens; what
# it shows of the game, the ship's name first, comes in the server's first message after that
# (`client/app.js`, "hello"), and a test that reads the page must wait for both (carried fault 301)
GAME_IN_THE_PAGE = (
    "document.getElementById('status').textContent === 'connected'"
    " && !!(window.FreeSailApp && window.FreeSailApp.state.snapshot)"
)
# How long a game's server waits, before it is asked to stop, for the pages just closed to be
# gone from it (`close_served`); a page left open is not waited for past this
PAGES_GONE_S = 10.0


def _sockets(server: Any) -> list[Any]:
    """The pages' sockets the server still holds, those being put down among them."""
    held = list(server.server_state.connections)
    return [c for c in held if ".websockets." in type(c).__module__]


def close_served(server: Any, thread: Any, seconds: float = 10.0) -> None:
    """A game served by uvicorn in a thread of this process, stopped: the pages just closed are
    let go first, and then the server is asked to stop and its thread waited for.

    A browser's page closed is not yet gone from the server: its socket's close is on its way,
    or answered and the line not yet put down. uvicorn (0.54), asked to stop in that moment,
    sends the socket a close of its own, which `websockets` refuses (InvalidState: connection
    is closing), and its shutdown ends there, in an exception in its thread (the cloud's run
    301, on Windows; nudge 427)."""
    end = time.monotonic() + PAGES_GONE_S
    while _sockets(server) and time.monotonic() < end:
        time.sleep(0.02)
    server.should_exit = True
    thread.join(timeout=seconds)


# The pages FastAPI adds to an app by itself, of its routes: the first is what the rest read, and
# `/docs` and `/redoc` run a script from the web (carried fault 358). Neither server has them.
FRAMEWORK_PAGES = ("/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc")


def framework_routes(app: Any) -> list[str]:
    """The routes of an app that the web framework answers with its own code, and not the game's:
    those above, or any a later version adds."""
    of = {
        r.path: getattr(getattr(r, "endpoint", None), "__module__", "")
        for r in app.routes
        if hasattr(r, "path")
    }
    return sorted(
        path for path, module in of.items() if module.startswith(("fastapi", "starlette"))
    )


def mark_of(app: Any) -> str:
    return app.state.guard.token


class PageClient(TestClient):
    """The game's own page in a browser on the machine itself."""

    def __init__(self, app: Any, **kw: Any):
        headers = dict(kw.pop("headers", None) or {})
        guard = getattr(getattr(app, "state", None), "guard", None)
        self.mark = guard.token if guard is not None else ""
        if self.mark:
            headers.setdefault(MARK_HEADER, self.mark)
        headers.setdefault("origin", f"http://{OWN}")
        kw.setdefault("base_url", f"http://{OWN}")
        kw.setdefault("client", ON_THE_MACHINE)
        super().__init__(app, headers=headers, **kw)

    def websocket_connect(self, url: str, subprotocols: Any = None, **kwargs: Any) -> Any:
        if self.mark and f"{MARK_QUERY}=" not in url:
            url += ("&" if "?" in url else "?") + urlencode({MARK_QUERY: self.mark})
        return super().websocket_connect(urljoin(f"ws://{OWN}", url), subprotocols, **kwargs)


SOCKET_READ_S = 60.0


def receive_json(ws: Any, timeout_s: float = SOCKET_READ_S) -> Any:
    """The next message of the page's socket, as `ws.receive_json()` gives it, or a failure
    after `timeout_s` real seconds (package 128, step 3, line 6): the test client's own read
    waits for ever, and a game that never sends the awaited message held the test, and its
    worker, until the run was ended from outside. The wait is the same queue's read under
    anyio's deadline, on the client's own event loop; a message that comes is not lost. A
    minute is hundreds of times what a message takes (milliseconds), so that the timeout
    is never what decides a test on a slow machine."""
    import anyio

    if not all(hasattr(ws, name) for name in ("_send_rx", "portal", "_raise_on_close")):
        # another version of the test client, whose queue has another name: its own read,
        # with no timeout, as before (the cloud's per-test hour still ends it)
        return ws.receive_json()

    async def one() -> Any:
        with anyio.fail_after(timeout_s):
            return await ws._send_rx.receive()

    try:
        message = ws.portal.call(one)
    except TimeoutError:
        raise AssertionError(
            f"the socket sent nothing in {timeout_s:g} seconds: the awaited message never came"
        ) from None
    ws._raise_on_close(message)
    return json.loads(message["text"])


class DoorClient(TestClient):
    """The machine's own clients side by side, as they are on the owner's machine: an
    agent's door (`agents.remote.GameClient`) on the doors' routes (`/api/agents/...`), with
    no mark and no origin, its seating's key in its calls; the game's own page on every
    other route (the test turns the clock and gives the page's orders as the page does).
    The page's headers are added to each request of the page's alone, never kept on the
    client, so that a door's request and a page's in two threads at once are each as they
    come (a page posting its picture while the door waits for its turn)."""

    def __init__(self, app: Any, **kw: Any):
        guard = getattr(getattr(app, "state", None), "guard", None)
        self.mark = guard.token if guard is not None else ""
        kw.setdefault("base_url", f"http://{OWN}")
        kw.setdefault("client", ON_THE_MACHINE)
        super().__init__(app, **kw)

    def _page_headers(self, given: Any) -> dict[str, str]:
        headers = dict(given or {})
        if self.mark:
            headers.setdefault(MARK_HEADER, self.mark)
        headers.setdefault("origin", f"http://{OWN}")
        return headers

    def request(self, method: str, url: Any, **kwargs: Any) -> Any:  # type: ignore[override]
        path = urlsplit(str(url)).path
        if not (path == DOORS_PREFIX or path.startswith(DOORS_PREFIX + "/")):
            kwargs["headers"] = self._page_headers(kwargs.get("headers"))
        return super().request(method, url, **kwargs)

    def websocket_connect(self, url: str, subprotocols: Any = None, **kwargs: Any) -> Any:
        if self.mark and f"{MARK_QUERY}=" not in url:
            url += ("&" if "?" in url else "?") + urlencode({MARK_QUERY: self.mark})
        kwargs["headers"] = self._page_headers(kwargs.get("headers"))
        return super().websocket_connect(urljoin(f"ws://{OWN}", url), subprotocols, **kwargs)


class LiveGame:
    """The game's server run as the owner runs it (`py -m freesail`, its own process, the
    browser not opened), on a free port, from a scratch folder, with its settings, saves and
    scenarios in that folder: the door every guard test comes in by. `mark` is read from the
    harbour's page as a page reads it."""

    def __init__(self, tmp: Any, *flags: str, module: str = "freesail"):
        import socket

        self.tmp = Path(tmp)
        self.saves = self.tmp / "saves"
        self.saves.mkdir(parents=True, exist_ok=True)
        self.settings = self.tmp / "player" / "settings.yaml"
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.flags = flags
        self.module = module  # `freesail` (the harbour) or `freesail.ui.server`
        self.url = f"http://127.0.0.1:{self.port}"
        self.own = f"127.0.0.1:{self.port}"
        self.mark = ""
        self.out = ""

    def __enter__(self) -> LiveGame:
        import os
        import subprocess

        import httpx

        from freesail import settings as S

        s = S.load_settings(self.settings)
        s["places"]["consent_records"] = str(self.tmp / "consent")
        s["places"]["desktop_config"] = str(self.tmp / "desktop" / "config.json")
        S.save_settings(s, self.settings)
        argv = [sys.executable, "-m", self.module, "--port", str(self.port)]
        if self.module == "freesail":
            argv += ["--no-browser", "--settings", str(self.settings)]
        argv += ["--saves", str(self.saves), *self.flags]
        self.proc = subprocess.Popen(
            argv,
            cwd=str(self.tmp),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env={**os.environ, "PYTHONPATH": str(ROOT), "FREESAIL_SETTINGS": str(self.settings)},
        )
        deadline = time.monotonic() + 90
        while True:
            try:
                page = httpx.get(self.url + "/harbour", timeout=30)
                break
            except httpx.TransportError:
                assert self.proc.poll() is None, "the server ended before it answered"
                assert time.monotonic() < deadline, "the server did not answer"
                time.sleep(0.2)
        found = re.search(r'<meta name="freesail-page" content="([^"]+)">', page.text)
        assert found, "the harbour's page carries no mark"
        self.mark = found.group(1)
        return self

    def __exit__(self, *exc: Any) -> None:
        self.proc.terminate()
        self.out, _ = self.proc.communicate(timeout=30)

    def page(self) -> Any:
        """An HTTP client as the game's own page: its origin and its mark."""
        import httpx

        return httpx.Client(
            base_url=self.url,
            timeout=60,
            headers={MARK_HEADER: self.mark, "origin": f"http://{self.own}"},
        )

    def log_texts(self) -> list[str]:
        with self.page() as c:
            return [e["text"] for e in c.get("/api/log", params={"limit": 5000}).json()]
