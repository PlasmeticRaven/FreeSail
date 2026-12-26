"""The page's keys outside the order box (package 135's keys hash; the owner's V-g47, the lead's
nudges 206 to 208).

The game is typed, and a key pressed outside the order box must not change what the player sees
or does. The keys kept are never typed in an order: Escape puts the chart's tool down, `[` and
`]` turn the ship's view a point at a time, and `\\` brings it back to her lee side, as the ship's
panel head says. The chart's letters (r the rose, l a line, o a ring, n a note, m the list of
marks) were keys on the whole page outside the boxes, so a letter typed after a click on the
chart, the ship's view or a button changed the chart's tool; they went, and the chart's tools
are its buttons.

The game's own server is started on a local port and its page opened in the Chromium that
Playwright finds (the pre-installed browser; no download is ever made here), the clock held.
Each test opens the page anew, so that each starts from the page as it opens and fails for its
own fault (the lead's nudge 219). Skipped cleanly where Playwright or its browser is missing, as
the pictures' test is.
"""

from __future__ import annotations

import math
import os
import socket
import threading
import time
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")
sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from own_page import PAGE_OPEN_MS, close_served  # noqa: E402

from freesail.ui.server import Driver, create_app  # noqa: E402
from freesail.world.scenarios import begin, load_scenario, make_scenario_world  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
POINT = math.pi / 16  # a point of the compass, the brackets' step (client/units.js)
LETTERS = ("r", "l", "o", "n", "m")
TOOLS = ("#btn-map-rose", "#btn-map-line", "#btn-map-ring", "#btn-map-note", "#btn-map-marks")
FIELDS = {"note": "#mark-note-text", "ring": "#mark-ring-nm"}  # the chart's own fields


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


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


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    """The frigate off Falmouth served on a free port with the clock held, and Chromium open:
    the browser and the page's address."""
    import uvicorn

    sf = load_scenario(str(ROOT / "data/scenarios/lesson-falmouth.yaml"))
    world = make_scenario_world(sf)
    begin(world, sf)
    where = tmp_path_factory.mktemp("keys")
    app = create_app(
        Driver(world),
        game="FreeSail's browser game (the page's keys' test)",
        consent_records=where / "consent",
        saves_dir=where / "saves",
    )
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 20
    while not server.started:
        if time.monotonic() > deadline or not thread.is_alive():
            raise AssertionError("the game's server did not start")
        time.sleep(0.05)
    try:
        try:
            pw = sync_api.sync_playwright().start()
        except Exception as e:  # noqa: BLE001
            pytest.skip(f"Playwright could not start: {e}")
        try:
            browser = pw.chromium.launch(headless=True, executable_path=_chromium_path())
        except Exception as e:  # noqa: BLE001
            pw.stop()
            pytest.skip(f"no browser for Playwright here: {e}")
        try:
            yield browser, f"http://127.0.0.1:{port}/"
        finally:
            browser.close()
            pw.stop()
    finally:
        close_served(server, thread)


@pytest.fixture
def page(site):
    """A page of the test's own, as it opens: connected, with the chart fetched and the ship
    drawn, no tool of the chart's in hand and the list of marks shut."""
    browser, url = site
    pg = browser.new_page(viewport={"width": 1280, "height": 900})
    try:
        with pg.expect_response(lambda r: r.url.endswith("/api/chart"), timeout=PAGE_OPEN_MS):
            pg.goto(url, timeout=PAGE_OPEN_MS)
        pg.wait_for_function(
            "document.getElementById('status').textContent === 'connected'"
            " && FreeSailApp.state.snapshot"
            " && !document.getElementById('ship-caption').hidden",
            timeout=PAGE_OPEN_MS,
        )
        start = _seen(pg)
        assert start["active"] == [] and not start["laying"] and start["marksHidden"]
        assert start["facing"] is None and start["order"] == ""
        yield pg
    finally:
        pg.close()


def _seen(page: Any) -> dict[str, Any]:
    """What a key could change: the chart's tools as their buttons show them, the chart laying
    a mark, the list of marks, the ship's view's bearing and caption, and the order box."""
    return page.evaluate(
        """(tools) => ({
            active: tools.filter((t) => document.querySelector(t).classList.contains("active")),
            laying: document.getElementById("map").classList.contains("laying"),
            marksHidden: document.getElementById("marks-pane").hidden,
            facing: FreeSailApp.state.facingOverride,
            caption: (document.querySelector("#ship-view .caption") ||
                document.getElementById("ship-caption")).textContent,
            order: document.getElementById("command").value,
        })""",
        list(TOOLS),
    )


def _away_from_the_boxes(page: Any, where: str) -> None:
    """The focus off the order box: on the chart (a click on it gives it the focus), or on
    nothing at all (a click on the ship's view or the log)."""
    if where == "the chart":
        page.focus("#map")
    else:
        page.evaluate("document.activeElement && document.activeElement.blur()")
    assert page.evaluate("document.activeElement.id") != "command"


@pytest.mark.parametrize("where", ["the chart", "nothing"])
def test_the_charts_letters_typed_outside_the_order_box_change_nothing(page, where):
    before = _seen(page)
    _away_from_the_boxes(page, where)
    for key in LETTERS:
        page.keyboard.press(key)
    page.wait_for_timeout(200)
    assert _seen(page) == before
    # typed in the order box, they are the order's letters and nothing else
    page.focus("#command")
    page.keyboard.type("".join(LETTERS))
    seen = _seen(page)
    assert seen["order"] == "".join(LETTERS)
    assert {k: v for k, v in seen.items() if k != "order"} == {
        k: v for k, v in before.items() if k != "order"
    }


def _turned(a: float, b: float) -> float:
    """b less a, as an angle between -pi and pi."""
    return (b - a + math.pi) % (2 * math.pi) - math.pi


def test_the_brackets_turn_the_ships_view_a_point_at_a_time_and_the_backslash_brings_it_back(
    page,
):
    # the page says the keys it keeps
    hint = "document.querySelector('#ship-panel .panel-head .hint')"
    words = page.evaluate(hint + ".firstChild.textContent.trim()")  # before the view's buttons
    assert words == "[ and ] turn the view; \\ returns to leeward"
    _away_from_the_boxes(page, "nothing")
    first = _seen(page)
    assert first["facing"] is None
    page.keyboard.press("]")
    right = _seen(page)
    assert right["facing"] is not None and right["caption"] != first["caption"]
    page.keyboard.press("[")
    page.keyboard.press("[")
    left = _seen(page)
    assert _turned(right["facing"], left["facing"]) == pytest.approx(-2 * POINT, abs=1e-9)
    assert left["caption"] not in (first["caption"], right["caption"])
    page.keyboard.press("\\")
    back = _seen(page)
    assert back["facing"] is None and back["caption"] == first["caption"]
    assert back == first


@pytest.mark.parametrize("tool", ["line", "ring"])
def test_escape_outside_the_order_box_puts_the_charts_tool_down(page, tool):
    before = _seen(page)
    page.click(f"#btn-map-{tool}")  # the tool picked by its button, on a page of its own
    taken = _seen(page)
    assert taken["active"] == [f"#btn-map-{tool}"] and taken["laying"]
    page.keyboard.press("Escape")  # the focus on the tool's button, off the order box
    assert _seen(page) == before


@pytest.mark.parametrize("tool", ["note", "ring"])
def test_escape_in_the_charts_own_field_puts_its_tool_down(page, tool):
    """The note's button puts the focus in the note's words, so its Escape is typed in a field,
    which the page's keydown leaves to the field; the ring's miles are typed in the list's field
    in the same way. Escape there puts the tool down, as the buttons' titles say, and leaves
    the words typed in the field as they are."""
    field = FIELDS[tool]
    if tool == "note":
        page.click("#btn-map-note")  # the words first, then the place
        assert page.evaluate("document.activeElement.id") == field[1:]
        page.keyboard.type("rlonm")  # the chart's old letters, here the note's words
    else:
        page.click("#btn-map-marks")  # the list, which holds the ring's field
        page.click("#btn-map-ring")
        page.focus(field)
        page.keyboard.type("2")
    taken = _seen(page)
    assert taken["active"] == [f"#btn-map-{tool}", "#btn-map-marks"] and taken["laying"]
    page.keyboard.press("Escape")
    put = _seen(page)
    assert put["active"] == ["#btn-map-marks"] and not put["laying"]
    assert page.input_value(field) == ("rlonm" if tool == "note" else "2")


SHIP_DRAWN = """() => ({
  canvas: !document.getElementById('ship-gl').hidden,
  band: !document.getElementById('ship-caption').hidden,
  figures: document.querySelectorAll('#ship-view g.rig > *').length,
  svgCaption: document.querySelectorAll('#ship-view text.caption').length,
})"""


@pytest.mark.parametrize("where", ["the chart", "nothing"])
def test_g_on_the_page_as_it_opens_leaves_her_drawn_as_she_was(page, where):
    """The key g goes from the one view to the other only on a page whose address names either
    (package 135, step 1b): on the page as it opens, in the new view (the owner's word of 26
    December 2026; before it, in the SVG view), g leaves her on the canvas with the caption in its
    band, and she is drawn so again when the view is turned. The switch's own test, with the page
    opened each way, is in the slow tier (tests/test_ship_gl.py); this is its page as it opens in
    the fast tier (nudge 226)."""
    drawn = page.evaluate(SHIP_DRAWN)
    assert drawn["canvas"] and drawn["band"]
    assert drawn["figures"] == 0 and drawn["svgCaption"] == 0
    before = _seen(page)
    _away_from_the_boxes(page, where)
    page.keyboard.press("g")
    assert page.evaluate(SHIP_DRAWN) == drawn and _seen(page) == before
    page.keyboard.press("]")  # her view drawn anew, a point round
    turned = page.evaluate(SHIP_DRAWN)
    assert turned["canvas"] and turned["band"]
    assert turned["figures"] == 0 and turned["svgCaption"] == 0
    page.keyboard.press("g")
    page.keyboard.press("\\")  # and back to her lee side
    assert page.evaluate(SHIP_DRAWN) == drawn and _seen(page) == before
