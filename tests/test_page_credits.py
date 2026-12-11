"""The credits, a tab of the harbour (carried fault 98; the owner's word in the lead's nudge 228,
the lead's nudge 230).

The chart is built from open sources whose licences ask that they be named: GEBCO, EMODnet and
the land's height model, with the period's charts and pilots. The server sends their words with
the chart (`/api/chart`'s `attribution`, the manifest's), and the harbour's sixth tab, `credits`,
sets them down whole, as text, with the game's own notices; nothing of them stands on the ship's
page while she sails. The tab is a button among the harbour's tabs, reached by the keyboard as
they are, with a focus that can be seen. A harbour whose world has no chart says so, and asks
for none.

The game's own server is started on a local port and its harbour opened in the Chromium that
Playwright finds (the pre-installed browser; no download is ever made here). Skipped cleanly
where Playwright or its browser is missing, as the pictures' test is.
"""

from __future__ import annotations

import json
import os
import socket
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")
sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from freesail.api.queries import chart_block  # noqa: E402
from freesail.core.world import Scenario, World  # noqa: E402
from freesail.ui.harbour import Harbour  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from freesail.world.scenarios import begin, load_scenario, make_scenario_world  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# markup planted in the served words: set as text, it is shown as these very characters, and
# nothing of it is made an element or run
PLANTED = (
    '<b id="planted">bold</b><img src="x" onerror="window.planted = 1">'
    "</p><script>window.planted = 2</script>"
)


def _chromium_path() -> str | None:
    """The browser to launch, as the pictures' test finds it: `FREESAIL_CHROMIUM`, else the
    `chromium` link under `PLAYWRIGHT_BROWSERS_PATH`, else Playwright's own default."""
    named = os.environ.get("FREESAIL_CHROMIUM")
    if named and Path(named).exists():
        return named
    folder = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if folder and (Path(folder) / "chromium").exists():
        return str(Path(folder) / "chromium")
    return None


@contextmanager
def _served(world: Any, where: Path, started: bool) -> Iterator[str]:
    """The world served with its harbour, the settings in `where`; yields the harbour's
    address.

    The socket is bound and listening here, before the server's thread starts, and handed to
    the server: the browser's first request waits in the socket's own queue until the server
    takes it. So nothing waits for the server to start, and no test sleeps."""
    import uvicorn

    driver = Driver(world)
    harbour = Harbour(
        driver,
        settings_path=where / "player" / "settings.yaml",
        consent_records=where / "consent",
        saves_dir=where / "saves",
        started=started,
    )
    app = create_app(
        driver, harbour=harbour, consent_records=where / "consent", saves_dir=where / "saves"
    )
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    sock.listen(16)
    port = int(sock.getsockname()[1])
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}/harbour"
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        sock.close()


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    try:
        pw = sync_api.sync_playwright().start()
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"Playwright could not start: {e}")
    try:
        try:
            b = pw.chromium.launch(headless=True, executable_path=_chromium_path())
        except Exception as e:  # noqa: BLE001
            pytest.skip(f"no browser for Playwright here: {e}")
        try:
            yield b
        finally:
            b.close()
    finally:
        pw.stop()


def _open(browser: Any, url: str) -> tuple[Any, list[str], list[str]]:
    """The harbour opened and ready; the console's errors and the chart's asking kept."""
    pg = browser.new_page(viewport={"width": 1280, "height": 900})
    errors: list[str] = []
    asked: list[str] = []
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("request", lambda r: asked.append(r.url) if r.url.endswith("/api/chart") else None)
    pg.goto(url)
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    return pg, errors, asked


def _by_the_keyboard(pg: Any) -> dict[str, Any]:
    """From the settings' tab, one press of Tab and one of Enter: the credits' tab, opened.
    Its focus as drawn, and the tab's words once read."""
    pg.focus("nav.tabs button[data-tab=settings]")
    pg.keyboard.press("Tab")
    focus = pg.evaluate(
        """() => {
            const b = document.activeElement;
            const s = getComputedStyle(b);
            return {tab: b.getAttribute("data-tab"), visible: b.matches(":focus-visible"),
                    style: s.outlineStyle, width: parseFloat(s.outlineWidth)};
        }"""
    )
    pg.keyboard.press("Enter")
    pg.wait_for_function("['read', 'refused'].includes(window.freesailHarbour.credits)")
    return focus | pg.evaluate(
        """() => {
            const page = document.querySelector(".tab-page[data-page=credits]");
            const words = document.getElementById("cr-chart");
            return {open: !page.hidden, state: window.freesailHarbour.credits,
                    words: words.textContent, elements: words.children.length,
                    planted: window.planted === undefined ? null : window.planted,
                    notices: page.textContent};
        }"""
    )


@pytest.fixture(scope="module")
def charted(tmp_path_factory) -> Iterator[tuple[str, str]]:
    """The frigate off Falmouth, on the chart: the harbour's address and the words the server
    sends with the chart."""
    sf = load_scenario(str(ROOT / "data/scenarios/lesson-falmouth.yaml"))
    world = make_scenario_world(sf)
    begin(world, sf)
    block = chart_block(world)
    assert block is not None
    with _served(world, tmp_path_factory.mktemp("credits"), started=True) as url:
        yield url, block["attribution"]


def test_the_credits_set_down_the_charts_sources_as_served_reached_by_the_keyboard(
    browser, charted
):
    url, served = charted
    for source in ("GEBCO", "EMODnet", "Copernicus WorldDEM-30", "not for navigation"):
        assert source in served  # the words the licences ask for, as the manifest holds them
    pg, errors, asked = _open(browser, url)
    try:
        # a sixth tab after the settings, its page shut until it is chosen
        tabs = pg.eval_on_selector_all(
            "nav.tabs button", "bs => bs.map(b => b.getAttribute('data-tab'))"
        )
        assert tabs[-2:] == ["settings", "credits"]
        assert not pg.is_visible(".tab-page[data-page=credits]")
        assert asked == []  # nothing asked of the chart until the tab is opened
        got = _by_the_keyboard(pg)
        # reached as the other tabs are, its focus drawn
        assert got["tab"] == "credits" and got["visible"]
        assert got["style"] != "none" and got["width"] >= 1.0
        # the words whole, as served, and the game's own notices with them
        assert got["open"] and got["state"] == "read"
        assert got["words"] == served and got["elements"] == 0
        assert "MIT licence" in got["notices"] and "docs/references/licences" in got["notices"]
        assert len(asked) == 1
        assert errors == []
    finally:
        pg.close()


def test_markup_in_the_served_words_is_shown_as_text_and_never_made_or_run(browser, charted):
    url, served = charted
    pg, errors, _ = _open(browser, url)

    def planted(route: Any) -> None:
        answer = route.fetch()
        chart = answer.json()
        chart["attribution"] = PLANTED + " " + chart["attribution"]
        route.fulfill(response=answer, body=json.dumps(chart))

    try:
        pg.route("**/api/chart", planted)
        got = _by_the_keyboard(pg)
        assert got["state"] == "read"
        assert got["words"] == PLANTED + " " + served  # the very characters
        assert got["elements"] == 0 and got["planted"] is None
        assert pg.query_selector("#planted") is None
        assert errors == []
    finally:
        pg.close()


def test_a_harbour_whose_world_has_no_chart_says_so_and_asks_for_none(browser, tmp_path):
    world = World(seed=1805, scenario=Scenario())  # as `py -m freesail` starts, no game yet
    assert chart_block(world) is None
    with _served(world, tmp_path, started=False) as url:
        pg, errors, asked = _open(browser, url)
        try:
            got = _by_the_keyboard(pg)
            assert got["open"] and got["state"] == "read"
            assert "has no chart" in got["words"] and "no chart's sources" in got["words"]
            assert "MIT licence" in got["notices"]  # the game's own notices stand either way
            assert asked == [] and errors == []
        finally:
            pg.close()
