"""The credits, a tab of the harbour (carried fault 98; the owner's word in the lead's nudge 228,
the lead's nudges 230 and 241).

The chart is built from sources whose licences ask that they be named: GEBCO, EMODnet and
the land's height model among them, with the period's charts and pilots. The harbour's state
carries their words (`game.chart_sources`, the manifest's `attribution`; nudge 241, B2: the
chart itself, 3.9 MB, is never fetched for a sentence), and the harbour's sixth tab, `credits`,
sets them down whole, as text, with the game's own notices; nothing of them stands on the
ship's page while she sails.

The tab is a button among the harbour's tabs, reached by the keyboard as they are, with a
focus that can be seen. A game with no chart says so, whether she sails the open plane or has
a position and no chart region (A1); with no game in play the tab says that (B1); and in both
it names the sources all the same, since the charts built from them go with the game (carried
fault 179; `tests/test_credits.py` holds, with no browser, that none is left out); the words
follow the game begun or ended with the tab left open (B4); and a failure to read them is said
in the game's words and asked again by opening the tab again, never in the machine's (A2).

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

from own_page import close_served  # noqa: E402

from freesail.api.queries import chart_block, reckoning_block  # noqa: E402
from freesail.core.world import Scenario, World  # noqa: E402
from freesail.ui.harbour import Harbour  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from freesail.world.chart import load_manifest  # noqa: E402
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
        close_served(server, thread)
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
    # the chart, or the game page's whole state, asked for: the tab asks for neither
    pg.on(
        "request",
        lambda r: asked.append(r.url) if r.url.endswith(("/api/chart", "/api/state")) else None,
    )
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
    """The frigate off Falmouth, on the chart: the harbour's address and the words the chart
    names its sources by."""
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
        got = _by_the_keyboard(pg)
        # reached as the other tabs are, its focus drawn
        assert got["tab"] == "credits" and got["visible"]
        assert got["style"] != "none" and got["width"] >= 1.0
        # the words whole, as served, and the game's own notices with them
        assert got["open"] and got["state"] == "read"
        assert got["words"] == served and got["elements"] == 0
        assert "docs/references/licences" in got["notices"]
        # the game's own licence, by the owner's word (the lead's nudge 243): what it lets a
        # player do, its name, the file that holds its terms and notice, and what it does not
        # let; nothing of MIT and nothing of pyproject.toml
        notices = " ".join(got["notices"].split())
        assert "for any purpose that is not commercial" in notices
        assert "under the PolyForm Noncommercial License 1.0.0" in notices
        assert "are in the file LICENSE that comes with the game" in notices
        assert "not to be sold or used commercially without the leave of the FreeSail" in notices
        assert "the chart's data, and the libraries a download carries, are the work" in notices
        assert "MIT" not in notices and "pyproject" not in notices
        assert "The sources the game is built from." in got["notices"]
        # the weather's sources, seen on the tab and not only held in the page (carried faults
        # 200 and 202)
        assert "Mellado-Cano" in notices and "PANGAEA.906066" in notices
        assert "CC BY 4.0" in notices and "averaged by month" in notices
        assert "Météo-France, Fiche climatologique" in notices
        assert "contradict each other: the sheet's own foot forbids" in notices
        assert "The letters are drawn in your computer's own fonts." in got["notices"]
        # the words from the harbour's own state: nothing of the chart and nothing of the game
        # page's state fetched for them (nudge 241, B2; on fa7cf2c6 both were, 3.9 MB)
        assert asked == []
        assert errors == []
    finally:
        pg.close()


def test_markup_in_the_served_words_is_shown_as_text_and_never_made_or_run(browser, charted):
    url, served = charted
    pg, errors, _ = _open(browser, url)

    def planted(route: Any) -> None:
        answer = route.fetch()
        state = answer.json()
        state["game"]["chart_sources"] = PLANTED + " " + state["game"]["chart_sources"]
        route.fulfill(response=answer, body=json.dumps(state))

    try:
        pg.route("**/api/harbour/state", planted)
        got = _by_the_keyboard(pg)
        assert got["state"] == "read"
        assert got["words"] == PLANTED + " " + served  # the very characters
        assert got["elements"] == 0 and got["planted"] is None
        assert pg.query_selector("#planted") is None
        assert errors == []
    finally:
        pg.close()


# The worlds with no chart (nudge 241, A1 and B1): the scenario, whether a game is in play, the
# words the tab says first; then what is done with the tab left open, and the words it follows
# to (B4). A position alone is no chart: on fa7cf2c6 the tab took a reckoning for a chart,
# asked for it, was answered 404 and showed "The chart's sources could not be read: ...".
# In every one of them the sources are named after those words, as the charts built from them go
# with the game (carried fault 179; old: no source named without a chart in play).
NO_CHART = {
    "no game in play": (Scenario(), False, "No game is in play.", "begin", "has no chart"),
    "the open plane": (Scenario(), True, "has no chart", "end", "No game is in play."),
    "a position alone": (
        Scenario(position={"lat_deg": 49.5, "lon_deg": -6.5}),
        True,
        "has no chart",
        "end",
        "No game is in play.",
    ),
}
# a bare cutter on open water, begun from the harbour as its game tab begins one
BEGIN = {"ship": "data/ships/cutter.yaml", "seed": 7, "wind": "0, 15", "heading": "293"}


@pytest.mark.parametrize("which", list(NO_CHART))
def test_a_harbour_whose_world_has_no_chart_says_so_and_asks_for_none(browser, tmp_path, which):
    scenario, started, first, then, follows = NO_CHART[which]
    sources = load_manifest()["attribution"]
    world = World(seed=1805, scenario=scenario)  # as `py -m freesail` starts, with no game
    assert chart_block(world) is None
    if which == "a position alone":
        assert reckoning_block(world) is not None  # a reckoning, and still no chart
    with _served(world, tmp_path, started=started) as url:
        pg, errors, asked = _open(browser, url)
        try:
            got = _by_the_keyboard(pg)
            assert got["open"] and got["state"] == "read"
            assert first in got["words"] and got["elements"] == 0
            assert "The game's charts are built from these sources:" in got["words"]
            assert got["words"].endswith("\n" + sources)
            assert "the file LICENSE" in got["notices"]  # the game's own notices stand either way
            # the game begun or ended with the tab left open: the words follow it at the
            # state's next reading, the tab not opened again
            done = pg.evaluate(
                """([then, body]) => fetch("/api/harbour/" + then, {
                    method: "POST", headers: {"Content-Type": "application/json"},
                    body: JSON.stringify(then === "start" ? body : {lose_unsaved: true}),
                }).then(r => r.status)""",
                ["start" if then == "begin" else "end", BEGIN],
            )
            assert done == 200
            pg.wait_for_function(
                "w => document.getElementById('cr-chart').textContent.includes(w)",
                arg=follows,
                timeout=20_000,
            )
            assert pg.text_content("#cr-chart").endswith("\n" + sources)
            assert pg.evaluate("window.freesailHarbour.credits") == "read"
            assert pg.is_visible(".tab-page[data-page=credits]")
            assert asked == [] and errors == []
        finally:
            pg.close()


# What the machine says when a fetch fails or an answer is not to be read: never the tab's words
MACHINE = ("Failed to fetch", "Unexpected token", "JSON", "TypeError", "SyntaxError", "gateway")


@pytest.mark.parametrize("failure", ["no answer", "an answer not to be read"])
def test_a_failure_to_read_the_sources_is_said_in_the_games_words_and_asked_again(
    browser, charted, failure
):
    url, served = charted
    pg, errors, _ = _open(browser, url)

    def fail(route: Any) -> None:
        if failure == "no answer":
            route.abort()
        else:
            route.fulfill(status=502, content_type="text/html", body="<html>Bad gateway</html>")

    def asked_of_the_server(u: str) -> bool:
        return u.endswith(("/api/state", "/api/harbour/state", "/api/chart"))

    try:
        pg.route(asked_of_the_server, fail)  # all the tab may ask, as it is and as it was
        got = _by_the_keyboard(pg)
        assert got["state"] == "refused"
        assert "couldn't be read just now" in got["words"]
        assert "Open the tab again" in got["words"]
        assert not [m for m in MACHINE if m in got["words"]], got["words"]
        # the server answering again, the tab opened again: the words read
        pg.unroute(asked_of_the_server)
        pg.click("nav.tabs button[data-tab=credits]")
        pg.wait_for_function("window.freesailHarbour.credits === 'read'")
        assert pg.text_content("#cr-chart") == served
        # the failed requests are the browser's own console lines; nothing else is an error
        assert [e for e in errors if not e.startswith("Failed to load resource")] == []
    finally:
        pg.close()
