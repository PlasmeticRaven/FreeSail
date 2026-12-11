"""The chart's sources on the page (carried fault 98; the lead's nudge 223).

The chart is built from open sources whose licences ask that they be named where the chart is
shown: GEBCO, EMODnet and the land's height model. The server sends their words with the chart
(`/api/chart`'s `attribution`, the manifest's), and the page now draws them: one small line at the
foot of the chart's own panel, in a margin under the chart's neat line so that nothing the chart
draws at its foot (the scale bar, the position by account) is covered, and the whole words over
the chart's foot while the pointer is on it or it has the focus. It is the one place on the page
where words of today stand, as a printed chart's margin carries its engraver and its surveys.
Without a chart there is no margin, and the chart has the panel's whole height.

The game's own server is started on a local port and its page opened in the Chromium that
Playwright finds (the pre-installed browser; no download is ever made here), the clock held.
Skipped cleanly where Playwright or its browser is missing, as the pictures' test is.
"""

from __future__ import annotations

import os
import socket
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")
sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from freesail.api.queries import chart_block  # noqa: E402
from freesail.api.session import make_world  # noqa: E402
from freesail.core.world import Scenario  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from freesail.world.scenarios import begin, load_scenario, make_scenario_world  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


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


@contextmanager
def _served(world: Any, where: Path) -> Iterator[str]:
    """The world's game served on a free port with its clock held; yields the page's address."""
    import uvicorn

    app = create_app(
        Driver(world),
        game="FreeSail's browser game (the chart's sources' test)",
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
        yield f"http://127.0.0.1:{port}/"
    finally:
        server.should_exit = True
        thread.join(timeout=10)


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


@pytest.fixture(scope="module")
def charted(tmp_path_factory) -> Iterator[tuple[str, str]]:
    """The frigate off Falmouth, on the chart: the page's address and the words the server sends
    with the chart."""
    sf = load_scenario(str(ROOT / "data/scenarios/lesson-falmouth.yaml"))
    world = make_scenario_world(sf)
    begin(world, sf)
    block = chart_block(world)
    assert block is not None
    with _served(world, tmp_path_factory.mktemp("sources")) as url:
        yield url, block["attribution"]


def _open(browser: Any, url: str, chart: bool) -> Any:
    pg = browser.new_page(viewport={"width": 1280, "height": 900})
    if chart:
        with pg.expect_response(lambda r: r.url.endswith("/api/chart"), timeout=30_000):
            pg.goto(url)
    else:
        pg.goto(url)
    pg.wait_for_function(
        "document.getElementById('status').textContent === 'connected'"
        " && FreeSailApp.state.snapshot"
    )
    return pg


def _foot(pg: Any) -> dict[str, Any]:
    """The line as drawn: its words, whether its margin shows, its box and the boxes about it
    (the margin's, the chart's frame's, the canvas's and the panel's inside), its type's size,
    and whether its words are cut short."""
    return pg.evaluate(
        """() => {
            const foot = document.getElementById("map-sources");
            const margin = document.getElementById("map-margin");
            const panel = document.getElementById("map-panel");
            const box = (el) => {
                const r = el.getBoundingClientRect();
                return {left: r.left, right: r.right, top: r.top, bottom: r.bottom,
                        height: r.height};
            };
            const inside = panel.getBoundingClientRect();
            const style = getComputedStyle(foot);
            return {
                words: foot.textContent,
                hidden: margin.hidden,
                shown: getComputedStyle(margin).display !== "none" && style.display !== "none",
                box: box(foot),
                margin: box(margin),
                wrap: box(document.querySelector("#map-panel .map-wrap")),
                canvas: box(document.getElementById("map")),
                inside: {left: inside.left + panel.clientLeft,
                         right: inside.left + panel.clientLeft + panel.clientWidth,
                         bottom: inside.top + panel.clientTop + panel.clientHeight},
                px: parseFloat(style.fontSize),
                line: parseFloat(style.lineHeight),
                cut: foot.scrollWidth > foot.clientWidth + 1,
            };
        }"""
    )


def test_the_charts_sources_stand_at_the_foot_of_its_panel_in_their_own_words(browser, charted):
    url, served = charted
    # the words the licences ask for, as the manifest holds them
    for source in ("GEBCO", "EMODnet", "Copernicus WorldDEM-30", "not for navigation"):
        assert source in served
    pg = _open(browser, url, chart=True)
    try:
        pg.wait_for_function("!document.getElementById('map-margin').hidden")
        foot = _foot(pg)
        assert foot["words"] == served  # whole, as served, set as text
        assert foot["shown"] and not foot["hidden"]
        # at the foot of the chart's own panel, across its width, one small line
        assert foot["box"]["bottom"] == pytest.approx(foot["inside"]["bottom"], abs=1.5)
        assert foot["box"]["left"] == pytest.approx(foot["inside"]["left"], abs=1.5)
        assert foot["box"]["right"] == pytest.approx(foot["inside"]["right"], abs=1.5)
        assert foot["px"] <= 10.5
        assert foot["box"]["height"] <= foot["line"] + 4
        assert foot["cut"]  # the whole words are longer than the line
        # under the chart's neat line: the chart, and all it draws at its foot, is not covered
        assert foot["canvas"]["bottom"] <= foot["box"]["top"] + 0.5
        assert foot["wrap"]["bottom"] <= foot["box"]["top"] + 0.5
        chart_before, margin_before = foot["canvas"], foot["margin"]
        # the pointer on it: the whole words, over the chart's foot, which keeps its size
        pg.hover("#map-sources")
        whole = _foot(pg)
        assert not whole["cut"] and whole["box"]["height"] > 3 * whole["line"]
        assert whole["box"]["bottom"] == pytest.approx(whole["inside"]["bottom"], abs=1.5)
        assert whole["canvas"] == chart_before and whole["margin"] == margin_before
        # the pointer away: one line again
        pg.mouse.move(5, 5)
        assert _foot(pg)["box"]["height"] <= foot["line"] + 4
        # the focus on it (by the keyboard): the whole words too
        pg.focus("#map-sources")
        assert not _foot(pg)["cut"]
    finally:
        pg.close()


def test_without_a_chart_there_is_no_line_of_sources(browser, tmp_path):
    world = make_world(7, str(ROOT / "data/ships/frigate-36.yaml"), Scenario(wind_speed_kn=12.0))
    assert chart_block(world) is None
    with _served(world, tmp_path) as url:
        pg = _open(browser, url, chart=False)
        try:
            pg.wait_for_timeout(500)  # the page has asked what it asks
            foot = _foot(pg)
            assert foot["hidden"] and not foot["shown"] and foot["words"] == ""
            # and no margin is kept: the chart has the panel's whole height, as before
            assert foot["wrap"]["bottom"] == pytest.approx(foot["inside"]["bottom"], abs=1.5)
        finally:
            pg.close()
