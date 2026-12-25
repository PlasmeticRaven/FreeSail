"""The pages' own rule against loads from elsewhere, in a browser (`freesail.ui.guard.page_rule`).

The game's server sends the rule with every answer, and the browser holds the page to it: its
scripts, its styles, its readings and its socket come from the game's own server, its pictures are
written out in itself, and nothing else is loaded, however its address is written. A rule of this
kind breaks a page without a word to the player, so here each page the game serves is opened under
it and must have everything it names, work, and be refused nothing; and each way a page can load a
thing is tried from inside it, and asks nobody. The tries are made with the rule put by too, so that
one which never could have loaded anything is seen for what it is.

`tests/test_server.py` holds the rule's words, that every answer carries them, and what each page
and script would load, with no browser. The game played in earnest under the rule is every other
test that opens a page of it, and the browser's plans. Skipped cleanly where Playwright or its
browser is missing."""

from __future__ import annotations

import re
import socket
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pytest

pytest.importorskip("fastapi")
uvicorn = pytest.importorskip("uvicorn")
sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from own_page import GAME_IN_THE_PAGE, PAGE_OPEN_MS, close_served  # noqa: E402
from test_server import CLIENT_DIR, SHIPS, world_for  # noqa: E402

from freesail.ui.painter import CLIENT_DIR as PAINTERS_DIR  # noqa: E402
from freesail.ui.painter import PAGE as PAINTER  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from tools.browser_probe import launch_browser  # noqa: E402

# each page the server hands to a browser: where, its file, and what shows that it works
PAGES = {
    "the game's": ("/", "index.html", GAME_IN_THE_PAGE),
    "the harbour's": (
        "/harbour",
        "harbour.html",
        "document.getElementById('status').className === 'ok'",
    ),
    "the library's window": (
        "/client/library.html#topic=contents",
        "library.html",
        "document.querySelectorAll('#library-panel a').length > 5",
    ),
    "the painter's": (f"/client/{PAINTER}", PAINTER, "window.FreeSailPainter.ready"),
}
# what the browser refuses a page, kept in it from before its first line is read
KEEP_REFUSALS = """
window.refused = [];
document.addEventListener("securitypolicyviolation", (e) =>
  window.refused.push(e.effectiveDirective + ": " + (e.blockedURI || "inline")));
"""
ELSEWHERE = "elsewhere.invalid"  # a name that never is anyone's (RFC 2606)
# each way for a script of the page's to load a thing from elsewhere; `at` is an address there, and
# `put` sets markup in the page. The last nine are written so that a reading of the scripts for
# addresses, `tests/test_server.py`'s, could miss them, or once did.
WAYS = {
    "fetch": "fetch(at)",
    "XMLHttpRequest": "const x = new XMLHttpRequest(); x.open('GET', at); x.send()",
    "a socket": "new WebSocket(at.replace('http', 'ws'))",
    "an event source": "new EventSource(at)",
    "a beacon": "navigator.sendBeacon(at, 'x')",
    "a module": "import(at)",
    "a script": "add('script', {src: at})",
    "a stylesheet": "add('link', {rel: 'stylesheet', href: at})",
    "a style that imports": "add('style', {textContent: `@import '${at}'`})",
    "an image": "new Image().src = at",
    "a picture of a set": "add('img', {srcset: at + ' 1x'})",
    "a drawing's image": "put(`<svg><image href='${at}'/></svg>`)",
    "a background": "add('p', {}).style.backgroundImage = `url(${at})`",
    "a font": "new FontFace('x', `url(${at})`).load()",
    "a film": "add('video', {src: at, preload: 'auto'})",
    "a sound": "new Audio(at).load()",
    "a frame": "add('iframe', {src: at})",
    "an object": "add('object', {data: at})",
    "a thing embedded": "add('embed', {src: at})",
    "a load ahead": "add('link', {rel: 'prefetch', href: at})",
    "a form": "const f = add('form', {action: at, method: 'post'}); f.submit()",
    "its own address changed": "add('base', {href: at}); fetch('x')",
    "in pieces": "fetch('ht' + 'tp:' + '/' + at.slice(6))",
    "a space before the strokes": "fetch(' ' + at.slice(5))",
    "three strokes": "fetch(' /' + at.slice(5))",
    "backslashes": r"fetch(at.replaceAll('/', '\\'))",
    "a tab in the scheme": r"fetch(at.replace('ht', 'h\tt'))",
    "markup, no quotes": "put(`<img src=${at.slice(5)}>`)",
    "markup, a style": "put(`<p style='background:url(${at.slice(5)})'>x</p>`)",
    "a style's bare strokes": "add('p', {}).style.background = `url(${at.slice(5)})`",
    "a module in its own address": "import('data:text/javascript,import%20%27'"
    " + encodeURIComponent(at) + '%27')",
}
TRY = """
async ([way, at]) => {
  const add = (tag, has) => {
    const made = Object.assign(document.createElement(tag), has);
    if (has.srcset) made.srcset = has.srcset;
    return document.body.appendChild(made);
  };
  const put = (markup) => add("div", {innerHTML: markup});
  try { await Promise.race([WAY, new Promise((ok) => setTimeout(ok, 200))]); } catch (e) {}
}
"""


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    try:
        pw, made = launch_browser()
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"no browser for Playwright here: {e}")
    try:
        yield made
    finally:
        made.close()
        pw.stop()


@pytest.fixture(scope="module")
def ruled_game(tmp_path_factory) -> Iterator[str]:
    """A game served with her sails set, and her clock held; its address."""
    where = tmp_path_factory.mktemp("ruled")
    world = world_for(SHIPS[0])
    world.submit("set plain sail")
    world.run(600)
    app = create_app(Driver(world), consent_records=where / "consent", saves_dir=where / "saves")
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    sock.listen(16)
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{sock.getsockname()[1]}"
    finally:
        close_served(server, thread)
        sock.close()


class Opened:
    """A page opened, with each address it asks for kept; those of `home` alone are let through.
    With no `rule`, what comes has the rule taken off it, and a page's own is not heeded."""

    def __init__(self, browser: Any, home: str, address: str, *, rule: bool = True):
        self.context = browser.new_context(bypass_csp=not rule)
        self.context.add_init_script(KEEP_REFUSALS)
        self.home, self.rule = home, rule
        self.asked, self.had, self.errors = [], {}, []
        self.context.route("**/*", self._gate)
        self.page = self.context.new_page()
        self.page.on("websocket", lambda s: self.asked.append(s.url))
        self.page.on("response", lambda r: self.had.update({r.url: r.status}))
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.goto(address, timeout=PAGE_OPEN_MS)

    def _gate(self, route: Any) -> None:
        self.asked.append(route.request.url)
        if not route.request.url.startswith(self.home):
            route.abort()
        elif self.rule or route.request.resource_type != "document":
            route.continue_()
        else:  # a frame is refused before there is a page to put the rule by in
            came = route.fetch()
            has = {k: v for k, v in came.headers.items() if k != "content-security-policy"}
            route.fulfill(response=came, headers=has)

    def elsewhere(self) -> list[str]:
        own = (self.home, self.home.replace("http", "ws"), "data:")
        return [url for url in self.asked if not url.startswith(own)]

    def refused(self) -> list[str]:
        return self.page.evaluate("window.refused")

    def __enter__(self) -> Opened:
        return self

    def __exit__(self, *_: Any) -> None:
        self.context.close()


def named_in(text: str) -> list[str]:
    """The files a page of the game's names, its scripts and its stylesheet."""
    return re.findall(r'<(?:script src|link rel="stylesheet" href)="([^"]+)"', text)


@pytest.mark.parametrize("which", PAGES)
def test_each_page_has_all_it_names_and_works_and_is_refused_nothing(which, browser, ruled_game):
    address, name, works = PAGES[which]
    with Opened(browser, ruled_game, ruled_game + address) as p:
        p.page.wait_for_function(works, timeout=PAGE_OPEN_MS)
        base = ruled_game + "/client/"
        named = {
            base + f.rsplit("/", 1)[-1] for f in named_in((CLIENT_DIR / name).read_text("utf-8"))
        }
        assert len(named) > 2 and {p.had.get(url) for url in named} == {200}
        if which == "the game's":
            # her drawing with its styles in it, and her chart, as pictures: `data:` addresses
            for view, arg in (("ship", 90), ("chart", "whole")):
                got = p.page.evaluate("([v, a]) => FreeSailApp.picture(v, a)", [view, arg])
                assert got["png"].startswith("data:image/png") and len(got["png"]) > 10_000
        assert (p.refused(), p.errors, p.elsewhere()) == ([], [], [])


def _tried(p: Opened, way: str, n: int) -> list[str]:
    """The addresses elsewhere the page asked for when it was made to try this way."""
    before = len(p.elsewhere())
    p.page.evaluate(
        TRY.replace("WAY", f"(async () => {{ {WAYS[way]} }})()"), [way, f"http://{ELSEWHERE}/{n}"]
    )
    p.page.wait_for_timeout(100)
    return p.elsewhere()[before:]


@pytest.mark.parametrize("which", [*PAGES, "the painter's from the disk"])
def test_no_page_loads_a_thing_from_elsewhere_however_it_is_asked(which, browser, ruled_game):
    if which in PAGES:
        home, address = ruled_game, ruled_game + PAGES[which][0]
    else:
        home = PAINTERS_DIR.resolve().as_uri()
        address = f"{home}/{PAINTER}"
    asked, unsaid = {}, []
    with Opened(browser, home, address) as p:
        for n, way in enumerate(WAYS):
            said = len(p.refused())
            if got := _tried(p, way, n):
                asked[way] = got
            if len(p.refused()) == said:
                unsaid.append(way)
    # nobody is asked, and it is the rule that stood in the way
    assert (asked, unsaid) == ({}, [])


def test_every_one_of_those_ways_asks_when_the_rule_is_put_by(browser, ruled_game):
    never = []
    for n, way in enumerate(WAYS):
        with Opened(browser, ruled_game, f"{ruled_game}/client/{PAINTER}", rule=False) as p:
            if not any(ELSEWHERE in url for url in _tried(p, way, n)):
                never.append(way)
    assert never == []


# what is written in a page, and by its running or its colour would show that it was let
WRITTEN_IN = {
    "a script": "add('script', {textContent: 'window.ran = 1'})",
    "a script in its own address": "add('script', {src: 'data:text/javascript,window.ran = 1'})",
    "a script of the page's making": "add('script', {src: URL.createObjectURL("
    "new Blob(['window.ran = 1'], {type: 'text/javascript'}))})",
    "a doing in a tag": "put('<b onclick=\"window.ran = 1\">x</b>').firstChild.click()",
    "words run": "setTimeout('window.ran = 1', 0)",
    "a style": "add('style', {textContent: 'body { outline-width: 77px }'})",
    "a style in a tag": "document.body.setAttribute('style', 'outline-width: 77px')",
}
SHOWS = "[window.ran || 0, getComputedStyle(document.body).outlineWidth === '77px']"


@pytest.mark.parametrize("rule", [True, False], ids=["the rule", "the rule put by"])
def test_nothing_written_in_a_page_runs_or_styles_it(rule, browser, ruled_game):
    let = []
    for way, words in WRITTEN_IN.items():
        # a page with no rule but the server's (the painter's has one of its own besides)
        with Opened(browser, ruled_game, f"{ruled_game}/client/library.html", rule=rule) as p:
            p.page.evaluate(TRY.replace("WAY", f"(async () => {{ {words} }})()"), [way, ""])
            p.page.wait_for_timeout(100)
            if p.page.evaluate(SHOWS) != [0, False]:
                let.append(way)
    assert let == ([] if rule else list(WRITTEN_IN))


@pytest.fixture
def another_site() -> Iterator[str]:
    """A site at another address, whose page shows in a frame what is asked of it after the `?`."""

    class Framing(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(f'<iframe src="{self.path[2:]}"></iframe>'.encode())

        def log_message(self, *_: Any) -> None:
            pass

    site = ThreadingHTTPServer(("127.0.0.1", 0), Framing)
    threading.Thread(target=site.serve_forever, daemon=True).start()
    try:
        yield f"http://localhost:{site.server_port}"
    finally:
        site.shutdown()
        site.server_close()


@pytest.mark.parametrize("rule", [True, False], ids=["the rule", "the rule put by"])
def test_no_other_site_shows_a_page_of_the_game_s_in_a_frame(
    rule, browser, ruled_game, another_site
):
    """With no such rule the game's page was there in another site's frame, connected, and a press
    on `tick 60` in the frame moved its clock."""
    shown = []
    for which, (address, _, _) in PAGES.items():
        with Opened(browser, "http://", f"{another_site}/?{ruled_game}{address}", rule=rule) as p:
            (frame,) = p.page.frames[1:]
            if frame.title().startswith("FreeSail"):
                shown.append(which)
    assert shown == ([] if rule else list(PAGES))


def test_a_page_opened_from_the_disk_runs_nothing_but_the_painter_s(browser):
    """The rule comes from the server, and a page opened from the disk has none. The game's pages
    name their files by the server's paths, so that nothing of theirs is found there, and nothing
    runs; the painter's, which its own browser opens so, has all its files, by a rule of its own."""
    home = CLIENT_DIR.resolve().as_uri()
    pages = {p.name for p in CLIENT_DIR.glob("*.html")}
    assert pages == {name for _, name, _ in PAGES.values()}
    for name in sorted(pages):
        with Opened(browser, "file:", f"{home}/{name}") as p:
            ran = p.page.evaluate(
                "Object.keys(window).filter((k) => /freesail|library|harbour|markdown/i.test(k))"
            )
            assert p.elsewhere() == []
            if name == PAINTER:
                assert "FreeSailPainter" in ran and p.page.evaluate("FreeSailPainter.ready")
                assert (p.refused(), p.errors) == ([], [])
                assert set(p.asked) == {f"{home}/{f}" for f in (name, *named_in(p.page.content()))}
            else:
                assert ran == []
