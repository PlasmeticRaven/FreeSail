"""Package 135, step 9 (docs/design/Plan-Package135-Steps.md, "Step 9: the model's picture at the
pilot's standard"): the ship's view a model is shown, drawn by the server's painter with the WebGL
view's own code (`client/scene.js`, `client/shipgl.js`; `client/painter.js`, `glPicture`).

- **The default** since the owner's word of 26 December 2026 is what is seen from where the station
  stands in her (`--picture orbit`; `create_app(picture=...)`). The plain picture is had by asking
  for it, and is the fallback where the painter's browser gives no WebGL2 (the lead's ruling 1).
- **The same state gives the same picture,** byte for byte, on a fresh painter (the pilot's
  measures of (f), as a test).
- **By day and at dusk it passes the pictures' floors** (`test_pictures`: not blank, dark strokes
  on it; the lead's ruling 3); by night it is measured and said, the floor there the lead's.
- **Within V-g28's budget,** 1.5 s in the page for a picture on a painter already started:
  the owner's limit, measured with the machine to itself (a pace test; nudge 427). And from her
  deck within the owner's ten seconds by the clock (V-g87), whichever way one looks.
- **Its frame, by the lead's ruling 9:** a ship between the eye and her drawn where she is, and
  the caption saying one lies between; a night signal of hers still alive taken into the frame
  whole; the caption in a band of its own above the view.

Skipped cleanly where Playwright or its browser is missing; where the browser gives no WebGL2
the picture is today's, which the last test asserts.
"""

from __future__ import annotations

import base64
import contextlib
import io
import json
import math
import re
import statistics
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pytest

pytest.importorskip("playwright")
PIL_Image = pytest.importorskip("PIL.Image")

from test_pictures import must_be_a_picture  # noqa: E402

from freesail import units  # noqa: E402
from freesail.agents import pictures as P  # noqa: E402
from freesail.agents.pictures import SHIP, Seat  # noqa: E402
from freesail.api.session import make_world  # noqa: E402
from freesail.core.world import Scenario  # noqa: E402
from freesail.ui.painter import ORBIT, Chromium, Painter, _about  # noqa: E402
from freesail.world.geo import destination  # noqa: E402
from freesail.world.signals import Hoist, player_locker  # noqa: E402
from tests.test_brains import put  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OFF_CARTAGENA = (37.530, -0.985)  # three miles south of the harbour's mouth, the pilot's pose
BETWEEN = "another ship lies between the eye and her"
# the picture, in the page: the owner's ideal (V-g87: "no longer than 10 seconds, and preferring
# less than 5, less than 3 being ideal"). Old: 1,500, the budget the pilot proposed under V-g28
BUDGET_MS = 3000.0
# the owner's bound on any picture a model asks for, by the clock (V-g87: "no longer than 10
# seconds, and preferring less than 5, less than 3 being ideal": the five and the three are aims,
# in docs/design/Plan-Package135-Frigate.md, and are not asserted)
OWNERS_S = 10.0
CRUISE = "patrolling off Cartagena within 5 miles"
# her heel turns a star's height by its cosine and her rail's offset: the frame's top and the
# highest star are compared to within this (judgement: a few centimetres at the heel served)
FRAME_TOL_M = 0.25


def _world(hour: int, minute: int = 0, heading: float = 90.0):
    """The frigate three miles south of Cartagena on a June day, heading east, the coast on her
    larboard hand (the pilot's pose)."""
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        region="mediterranean-west",
        position={"lat_deg": OFF_CARTAGENA[0], "lon_deg": OFF_CARTAGENA[1]},
        start_time=datetime(1805, 6, 14, hour, minute),
        ship_heading_deg=heading,
    )
    return make_world(7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), sc)


def _seat(w) -> Seat:
    return Seat(None, str(getattr(w.own, "id", "own")), "captain")


def _paint(painter: Painter, w, facing: str = "leeward") -> tuple[Any, dict[str, Any]]:
    pic = painter.paint_for(w, _seat(w), SHIP, facing, units.time_stamp(w.clock.ship_time))
    assert not isinstance(pic, str), (pic, getattr(painter.canvas, "last_error", ""))
    return pic, painter.record(pic.id) or {}


def _drawn_or_skip(record: dict[str, Any]) -> dict[str, Any]:
    gl = record.get("gl") or {}
    if gl.get("why") == "no WebGL2":
        pytest.skip("the painter's browser gives no WebGL2: today's picture is drawn")
    assert gl.get("drawn"), record
    return gl


@pytest.fixture(scope="module")
def painter():
    p = Painter(gl=True, wait_s=60.0)
    yield p
    p.close()


def _pixels(data: bytes) -> np.ndarray:
    img = PIL_Image.open(io.BytesIO(data))
    return np.asarray(img.convert("RGB"), dtype=np.float64)


def _view(data: bytes, gl: dict[str, Any]) -> np.ndarray:
    """How light each pixel of the view is, the caption's band above it left out."""
    return _pixels(data)[gl["band_px"] + 2 :].mean(axis=2)


# ---------------------------------------------------------------------------
# The switch, and what the painter is handed
# ---------------------------------------------------------------------------


class _Kept:
    """A stand-in canvas that keeps each request and draws a pixel."""

    PNG = (
        "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+h"
        "HgAHggJ/PchI7wAAAABJRU5ErkJggg=="
    )

    def __init__(self) -> None:
        self.asked: list[dict[str, Any]] = []

    def wants_chart(self, key: str) -> bool:
        return False

    def draw(self, request: dict[str, Any], wait_s: float) -> dict[str, Any]:
        self.asked.append(json.loads(json.dumps(request)))
        return {"png": self.PNG, "width": 1, "height": 1, "record": {}}

    def close(self) -> None:
        pass


def test_the_model_is_shown_the_view_from_the_deck_unless_the_server_is_told_another(capsys):
    """The view from the deck is the default (`create_app`'s `picture`, the server's `--picture`),
    as the page opens in the new view (the owner's word of 26 December 2026; old, the plain
    picture). Told "plain", the painter is the plain one; told "webgl", it asks its page for the
    new picture and hands it what it draws besides her, read with her snapshot under the game's
    lock: each ship in sight's drawing by her key and the coast as `/api/coast` serves it."""
    from freesail.ui import server
    from freesail.ui.server import PICTURE_DEFAULT, PICTURES, Driver, create_app

    assert PICTURE_DEFAULT == "orbit" and PICTURES[0] == "plain"
    with pytest.raises(SystemExit):  # the same default at the server's own door, and said there
        server.main(["--help"])
    assert "is shown: orbit, the default" in " ".join(capsys.readouterr().out.split())
    w = _world(12)
    off = destination(w.position, 200.0, 4 * units.CABLE)
    put(w, "merchant brig", "britain", {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}, CRUISE)
    w.run(60)
    plain, webgl = _Kept(), _Kept()
    by_default = create_app(Driver(w), canvas=_Kept()).state.painter
    assert by_default.gl is True and by_default.orbit
    assert create_app(Driver(w), canvas=plain, picture="plain").state.painter.gl is False
    painter = create_app(Driver(w), canvas=webgl, picture="webgl").state.painter
    assert painter.gl is True
    Painter(plain).paint_for(w, _seat(w), SHIP, "90", "now")
    painter.paint_for(w, _seat(w), SHIP, "90", "now")
    (a,), (b,) = plain.asked, webgl.asked
    assert "gl" not in a and "graphs" not in a and "coast" not in a
    assert b["gl"] is True
    keys = [s["key"] for s in b["snapshot"]["ships"]]
    assert keys and sorted(b["graphs"]) == sorted(keys)
    from freesail.api import viewer_coast

    assert b["coast"] == json.loads(json.dumps(viewer_coast.coast_view(w)))


def test_a_models_picture_has_as_many_ships_as_may_be_at_full_detail_and_twelve_at_most():
    """The owner's rule (V-g59): "match the amount of full-detail ships currently allowed, or 12,
    whichever is lower". Fourteen ships in sight, and the player's own number at two and then at
    fourteen: the page is served that many, and the painter is handed the nearest so many by the
    cap in force, and their drawings, with the page's floor of four and never more than twelve."""
    from freesail.ui.server import Driver, create_app
    from freesail.world import crews

    w = _world(12)
    w.crewed_settings = {"cap": 0}
    for i in range(14):
        off = destination(w.position, 100.0 + 11.0 * i, (6.0 + (5 * i) % 14) * units.CABLE)
        where = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
        put(w, "merchant brig", "britain", where, CRUISE, name=f"Brig {i}")
    w.run(61)
    driver, kept = Driver(w), _Kept()
    painter = create_app(driver, canvas=kept, picture="webgl").state.painter
    for crewed, most in (
        ({"cap": 0}, 4),
        ({}, crews.CREWED_CAP + crews.HELD_OVER_CAP),
        ({"cap": 8}, 8 + crews.HELD_OVER_CAP),
        ({"cap": 12}, 12),
        ({"cap": 40}, 12),
    ):
        w.crewed_settings = crewed
        for page_most in (2, 14):
            driver.ships_most = page_most
            page = [s["key"] for s in driver.snapshot()["ships"]]
            assert len(page) == page_most
            pic = painter.paint_for(w, _seat(w), SHIP, "90", "now")
            assert not isinstance(pic, str), pic
            asked = kept.asked.pop()
            keys = [s["key"] for s in asked["snapshot"]["ships"]]
            assert len(keys) == most, crewed
            assert keys[:page_most] == page[:most]
            assert sorted(asked["graphs"]) == sorted(keys)


def test_a_fault_in_the_coasts_reading_leaves_the_picture_and_never_raises(monkeypatch):
    """The lead's nudge 294: "No ask of a page's may be able to end the clock." A seat the driver
    keeps samples within the clock's tick, and its picture reads the coast there: whatever fault
    that reading meets, the picture is drawn without her coast, nothing is raised, and the picture's
    record keeps the fault for the owner."""
    from freesail.api import viewer_coast
    from freesail.ui.server import Driver, create_app

    def broken(*_asked, **_kw):
        raise ValueError("list.remove(x): x not in list")

    w = _world(12)
    kept = _Kept()
    painter = create_app(Driver(w), canvas=kept, picture="webgl").state.painter
    monkeypatch.setattr(viewer_coast, "coast_from", broken)
    pic = painter.paint_for(w, _seat(w), SHIP, "90", "now")
    (asked,) = kept.asked
    assert asked["gl"] is True and asked["coast"] is None
    assert not isinstance(pic, str), pic
    fault = painter.record(pic.id)["coast_fault"]
    assert fault == "the coast could not be read: ValueError: list.remove(x): x not in list"


@pytest.mark.parametrize(
    "module, reading, gl",
    [
        ("freesail.api.queries", "snapshot", False),
        ("freesail.api.viewer_ships", "graph_of", True),
        ("freesail.api.viewer_coast", "what_is_asked", True),
    ],
)
def test_no_reading_of_a_picture_ends_the_clock(module, reading, gl, monkeypatch, capsys):
    """Step 9's reader: the coast's reading was guarded and the others were not. A seat the driver
    keeps asks the ship's view within the clock's tick, and each thing the picture reads there
    raises a fault: the seat is told in words that there is no picture, the clock goes on, and the
    fault is kept for the owner and said once."""
    import importlib
    import threading
    import time

    from freesail.agents import tools
    from freesail.ui.server import PICTURES, Driver, create_app

    w = _world(12)
    off = destination(w.position, 200.0, 4 * units.CABLE)
    put(w, "merchant brig", "britain", {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}, CRUISE)
    w.run(60)
    d = Driver(w)
    painter = create_app(d, canvas=_Kept(), picture=PICTURES[1] if gl else PICTURES[0])
    painter = painter.state.painter
    assert painter.gl is gl

    whole = getattr(importlib.import_module(module), reading)
    asking = threading.Event()  # the picture's own reading, and not the page's snapshots

    def broken(*asked, **kw):
        if asking.is_set():
            raise RuntimeError("dictionary changed size during iteration")
        return whole(*asked, **kw)

    monkeypatch.setattr(importlib.import_module(module), reading, broken)
    told: list[str] = []
    died: list[str] = []
    after = threading.Event()
    tick = w.tick

    def sampled():
        tick()
        if len(told) < 2:
            asking.set()
            told.append(str(tools.call(w, "captain", "ship_view", {"facing": "90"})))
            asking.clear()
        else:
            after.set()

    monkeypatch.setattr(w, "tick", sampled)
    monkeypatch.setattr(threading, "excepthook", lambda a: died.append(repr(a.exc_value)))
    d.running = True
    d.start()
    try:
        assert after.wait(60.0), (told, died)
        time.sleep(0.05)
        assert not died and d._thread.is_alive()
    finally:
        d.stop()
    assert len(told) == 2 and all("by a fault in the game" in t for t in told), told
    assert painter.last_fault == "RuntimeError: dictionary changed size during iteration"
    assert capsys.readouterr().err.count("A picture could not be made") == 1


# ---------------------------------------------------------------------------
# The same state, the same picture; the floors; the budget
# ---------------------------------------------------------------------------


def test_the_same_state_gives_the_same_picture_on_a_fresh_painter(painter):
    """The pilot's measures of (f), as a test: the same state of the game drawn by a painter
    already used and by a fresh one, its own browser started anew, gives the same bytes (the
    cloth made anew and settled from rest, the smoke placed by each round's own numbers, all at
    the snapshot's tick)."""
    w = _world(12)
    w.run(120)
    first, rec = _paint(painter, w, "135")
    _drawn_or_skip(rec)
    again, _ = _paint(painter, w, "135")
    fresh = Painter(gl=True, wait_s=60.0)
    try:
        other, rec2 = _paint(fresh, w, "135")
    finally:
        fresh.close()
    assert first.data == again.data == other.data
    assert rec2["gl"]["drawn"] and rec2["caption"] == rec["caption"]


@pytest.mark.parametrize("hour, minute, light", [(12, 0, "day"), (19, 50, "twilight")])
def test_by_day_and_at_dusk_the_picture_passes_the_pictures_floors(painter, hour, minute, light):
    """The pictures' own floors (`test_pictures.must_be_a_picture`: not blank, and dark strokes
    on it), the lead's ruling 3, by day and at dusk."""
    w = _world(hour, minute)
    w.run(60)
    assert w.daylight == light, w.daylight
    pic, rec = _paint(painter, w)
    _drawn_or_skip(rec)
    got = must_be_a_picture(pic.data, pic.width, pic.height, f"the new picture by {light}")
    assert got["std"] > 0 and got["dark"] > 0


@pytest.mark.pace
def test_the_picture_is_drawn_within_its_budget(painter):
    """The picture drawn in the page in 3 s at most, the owner's ideal (V-g87), where the browser
    draws by software (the median of three, on a painter already started; its browser's start and
    the coast's first reading are not the picture's). Moved, old beside new: old, 1.5 s, which the
    pilot proposed (V-g28) before the owner gave a figure. With her rooms a runner drew it in
    1.77 s; beside the same ship without them, on one machine, 0.69 s for 0.65.

    The time is the page's own clock's, which runs on while other programs hold the cores:
    beside a shard's workers it read them and not the picture. So it is a pace test, run apart
    from the workers, and the whole suite's workflow runs it alone, where it gates on both
    systems (nudge 427; docs/dev/TuningNotes.md has the figures). To run it here:
    `python -m pytest --slow -m pace tests/test_picture_gl.py`, on a quiet machine."""
    w = _world(12)
    w.run(60)
    _paint(painter, w)  # started, the coast's blocks read
    times = []
    for facing in ("90", "135", "270"):
        _pic, rec = _paint(painter, w, facing)
        times.append(_drawn_or_skip(rec)["total_ms"])
    assert statistics.median(times) <= BUDGET_MS, times


@pytest.mark.pace
def test_the_picture_from_her_deck_comes_within_the_owners_ten_seconds(with_a_brig):
    """The owner (V-g87): "for model pictures we should aim for no longer than 10 seconds". From
    her deck, a brig in sight, on five bearings all round, by the browser that draws by software:
    the longest of them by the clock, from the asking to the picture in hand. The first, for which
    the painter starts its browser and makes the view's programs, may be waited for up to thirty,
    once (V-g90: "the 10 second limit can have exceptions"). A pace test, as the one above it."""
    painter = Painter(gl=True, orbit=ORBIT, wait_s=60.0)
    took = {}
    try:
        for facing in ("0", "40", "135", "225", "270"):
            t0 = time.monotonic()
            pic = painter.paint_for(
                with_a_brig, _seat(with_a_brig), SHIP, facing, "now", "", {"deck": True}
            )
            took[facing] = round(time.monotonic() - t0, 2)
            assert not isinstance(pic, str) and pic.from_deck, (pic, painter.canvas)
            drew = _drawn_or_skip(painter.record(pic.id) or {})
            assert drew["by"] in ("card", "software")
    finally:
        painter.close()
    from freesail.ui.painter import START_WAIT_S

    first, *after = took.values()
    assert first <= START_WAIT_S and max(after) <= OWNERS_S, took


def test_a_page_that_crashes_is_opened_again_and_the_picture_drawn(monkeypatch):
    """Found by drawing the same picture fifty times: once the page crashed ("Target crashed"), and
    the painter drew no picture after it, whoever asked, to the end of the game. The page is crashed
    here under a picture of the ship, and then under the chart, which the page that is gone held."""
    from freesail.agents.pictures import CHART
    from freesail.ui.painter import Chromium

    crash, real = [], Chromium._ask

    def _ask(page, script, what):
        if crash:
            crash.pop()
            with contextlib.suppress(Exception):  # it says "aborted", and the page is gone
                page.goto("chrome://crash")
        return real(page, script, what)

    monkeypatch.setattr(Chromium, "_ask", staticmethod(_ask))
    w = _world(12)
    w.run(60)
    painter = Painter(gl=True, wait_s=60.0)
    try:
        for view in (SHIP, CHART):
            before = painter.paint_for(w, _seat(w), view, "90" if view == SHIP else "", "now", "")
            assert not isinstance(before, str), before
            crash.append(True)
            again = painter.paint_for(w, _seat(w), view, "90" if view == SHIP else "", "now", "")
            assert not crash and not isinstance(again, str), again
            assert again.data == before.data  # the same picture to the byte
    finally:
        painter.close()


# ---------------------------------------------------------------------------
# The frame (the lead's ruling 9)
# ---------------------------------------------------------------------------


def test_what_lasts_of_a_ship_is_made_once_and_not_for_every_picture(painter):
    """Each request brings its ship read anew, and the page took her for another ship: her hull's
    shapes, her mesh and the six maps of the sky she sees were made for every picture, a third of
    its time where the browser draws by software. Counted by the maps, whatever way she is looked
    at, whatever the hour and her heading."""
    w, other = _world(12), _world(18, heading=215.0)
    w.run(60)
    other.run(240)
    for facing in ("90", "135", "270"):  # what of her hull lasts is known from the third on
        _pic, rec = _paint(painter, w, facing)
    made = _drawn_or_skip(rec)["sky_maps"]
    assert made >= 1
    for world, facing in ((w, "20"), (other, "300"), (w, "90")):
        _pic, rec = _paint(painter, world, facing)
        assert _drawn_or_skip(rec)["sky_maps"] == made, facing


def test_a_picture_is_the_same_whatever_was_drawn_before_it(painter):
    """The painter keeps its canvas from picture to picture (package 135, the frigate's trial: the
    view's programs, made anew for each, were two thirds of a picture's time). A picture drawn
    first by a painter just started, and by one that has drawn others of another hour and heading,
    is the same to the last pixel: her flags' cloth, the sun's and the sky's maps, the ships in
    sight and the coast are its own."""
    w, other = _world(12), _world(18, heading=215.0)
    w.run(60)
    other.run(240)
    new = Painter(gl=True, wait_s=60.0)
    try:
        pic, rec = _paint(new, w, "90")
        _drawn_or_skip(rec)
        first = _pixels(pic.data)
    finally:
        new.close()
    for facing in ("300", "45"):
        assert not np.array_equal(_pixels(_paint(painter, other, facing)[0].data), first)
    assert np.array_equal(_pixels(_paint(painter, w, "90")[0].data), first)


# the painter's own page, telling what it draws of the water about her; and, in the same page, one
# scene that has watched her from the order on, drawn twice a second a little behind the clock, as
# the player's page is, and then at the picture's own moment
WATCHED_JS = """() => {
  const W = window.Water, about = W.about, paint = window.FreeSailPainter.paint;
  let last = null;
  W.about = function () { return (last = about.apply(this, arguments)); };
  window.FreeSailPainter.paint = async (req) => {
    const P = window.Projection, drawing = JSON.parse(JSON.stringify(req.ship));
    const page = window.Scene.make({ship: () => drawing, sw: {on: true, sea: true, wake: true},
      graphs: {}, wall: () => 0});
    const sk = window.Inside.opened(drawing, P.buildSkeleton(drawing, req.snapshot));
    const draw = (s, t) => page.compose(s, sk, t, {live: true});
    last = null;
    for (const s of req.watched) for (const late of [0.6, 0.1]) draw(s, s.tick - late);
    draw(req.snapshot, req.snapshot.tick);
    const watched = last;
    last = null;
    const got = await paint(req);
    got.record.gl.water = {watched, drawn: last};
    return got;
  };
}"""


class _Watched(Chromium):
    """The painter's own browser, with a page beside it that has watched her (`seen`)."""

    def __init__(self) -> None:
        super().__init__()
        self.seen: list[dict[str, Any]] = []

    def draw(self, request: dict[str, Any], wait_s: float) -> dict[str, Any] | str:
        return super().draw(request | {"watched": self.seen}, wait_s)

    def _serve(self, page: Any) -> None:
        page.evaluate(WATCHED_JS)
        super()._serve(page)


def test_in_a_models_picture_her_wake_is_the_way_she_has_come():
    """The view's reader (2 January 2027): each picture is drawn by a page that has watched
    nothing, and through a wear it had her wake dead straight astern. At 40, 80 and 120 seconds of
    a wear in still water, the road the painter draws is the one drawn by a page that has watched
    her from the order on, and it is her own track by the integrator."""
    from test_her_wake import _wearing

    from freesail.api import queries

    canvas = _Watched()
    p = Painter(canvas=canvas, gl=True, wait_s=240.0, orbit=ORBIT)
    w = _wearing()
    began, track, bent = w.clock.tick, {}, []
    try:
        for t in range(1, 121):
            w.run(1)
            d = w.ship.dyn
            track[w.clock.tick] = (d.y, d.x)
            if t not in (40, 80, 120):
                canvas.seen.append(json.loads(json.dumps(queries.snapshot(w))))
                continue
            _, rec = _paint(p, w, "90")
            water = _drawn_or_skip(rec)["water"]
            drawn, watched = water["drawn"], water["watched"]
            assert drawn == watched, "one wake, whoever draws it"
            north, east = track[w.clock.tick]
            c, s = math.cos(d.heading), math.sin(d.heading)
            for x, y, _astern, _v, age, _run in drawn["road"][2:]:
                whole = math.floor(w.clock.tick - age)
                if whole <= began:
                    continue
                f = w.clock.tick - age - whole
                n, e = (
                    a + (b - a) * f for a, b in zip(track[whole], track[whole + 1], strict=True)
                )
                n, e = n - north, e - east
                assert math.hypot(x - (n * c + e * s), y - (e * c - n * s)) < 1.5, (t, age)
            bent.append([round(q) for q in drawn["road"][-1][:2]])
    finally:
        p.close()
    # ahead and to starboard of her middle, its far end: never astern of her and no more
    assert all(y > 150 for _x, y in bent) and bent[0][0] < -100 < bent[2][0], bent


def test_a_model_aboard_another_ship_has_no_wake_of_hers_in_its_picture():
    """The captain of a brig near her asks a picture of his own ship, the frigate in it or not:
    nothing is drawn of a wake, his ship's or hers; the frigate's own captain has hers."""
    from test_her_wake import _three_ships

    w = _three_ships()
    p = Painter(canvas=_Watched(), gl=True, wait_s=240.0, orbit=ORBIT)
    drawn = {}
    try:
        for hull in w.hulls.values():
            pic = p.paint_for(w, Seat(hull, hull.id, "captain"), SHIP, "90", "now")
            assert not isinstance(pic, str), (pic, p.last_fault)
            gl = _drawn_or_skip(p.record(pic.id) or {})
            assert gl["ships"] == 2, gl
            drawn[hull.ship.name] = gl["water"]["drawn"]
    finally:
        p.close()
    assert drawn["X"] is None and drawn["Amazon"]["road"] != drawn["Consort"]["road"]


def test_a_models_picture_draws_her_with_her_roll_upon_her_heel(painter):
    """The view's reader (VERDICT-47): the picture given to a model, drawn by her served heel
    alone, was caught by no test; the page's own draw is held in test_seaway.py."""
    from freesail.api import queries
    from tests.test_seaway_aboard import _pose

    w = _pose()
    gl = _drawn_or_skip(_paint(painter, w)[1])
    assert abs(gl["roll"]) > 0.002, gl["roll"]
    heel = queries.snapshot(w)["ship"]["heel"]
    assert gl["heel"] == pytest.approx(heel + gl["roll"], abs=1e-3)
    assert gl["heel"] != pytest.approx(heel, abs=1e-3)


def test_a_ship_between_the_eye_and_her_is_drawn_and_the_caption_says_so(painter):
    """A brig a cable and a half on her starboard beam lies between the scene's eye, 400 m off
    that beam, and her: she is drawn where she is, and the caption says another ship lies
    between. From her larboard beam the brig is beyond her, and the caption does not say it."""
    w = _world(12)
    off = destination(w.position, 180.0, 1.5 * units.CABLE)
    brig = put(
        w, "merchant brig", "britain", {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}, CRUISE
    )
    w.run(61)  # raised by her lookout at the minute's turn
    # and set a cable and a half on her starboard beam, as each has sailed since
    brig.position = destination(w.position, math.degrees(w.ship.heading) + 90.0, 1.5 * units.CABLE)
    _pic, rec = _paint(painter, w, "90")
    gl = _drawn_or_skip(rec)
    assert gl["ships"] >= 1 and gl["between"] is True, gl
    assert rec["caption"].endswith(BETWEEN), rec["caption"]
    _pic, rec = _paint(painter, w, "270")
    assert rec["gl"]["ships"] >= 1 and rec["gl"]["between"] is False, rec["gl"]
    assert BETWEEN not in rec["caption"]


def test_a_night_signal_of_hers_alive_is_taken_into_the_frame_whole(painter):
    """A rocket of hers let go: while any of its stars burns, its whole show (the rise, the
    burst, every star's fall) is in the frame, the view's top above the highest of them; once
    its last star is out the frame is her own again."""
    w = _world(22)
    w.run(60)
    tick = w.clock.tick
    player_locker(w).flying.append(
        Hoist(
            book="night",
            meaning="to tack",
            by="the ship",
            since=tick,
            breaks_out=tick + 1,
            shown="a rocket",
        )
    )
    w.run(3)
    _pic, rec = _paint(painter, w)
    lit = _drawn_or_skip(rec)
    assert lit["framed"] > 0 and lit["framed_top"] > 0, lit
    # the view's top (its bounds' least y is the highest point, up being -y) above every star
    assert -lit["bounds"]["minY"] >= lit["framed_top"] - FRAME_TOL_M, lit
    w.run(30)
    _pic, rec = _paint(painter, w)
    out = rec["gl"]
    assert out["framed"] == 0, out
    assert -out["bounds"]["minY"] < lit["framed_top"] - 2.0, (out["bounds"], lit["framed_top"])


def test_the_caption_has_a_band_of_its_own_above_the_view(painter):
    """The caption in a band of its own at the top of the picture, as the live view's (step 1):
    the band the page's paper, the words dark on it, and the view below it."""
    w = _world(12)
    w.run(60)
    pic, rec = _paint(painter, w, "90")
    gl = _drawn_or_skip(rec)
    px = _pixels(pic.data)
    assert gl["band_px"] >= 20, gl  # a line of the caption's size, the page's 13 px and more
    band = px[: gl["band_px"]]
    paper = np.array([0xF4, 0xF1, 0xEA], dtype=np.float64)
    near_paper = (np.abs(band - paper).max(axis=2) < 3).mean()
    assert near_paper > 0.8, near_paper
    assert (band.mean(axis=2) < 150).any(), "no words in the band"
    # the view begins under the band: its sky there, not the band's paper
    sky_row = px[gl["band_px"] + 1]
    assert (np.abs(sky_row - paper).max(axis=1) >= 3).mean() > 0.9, sky_row[:3]
    assert rec["caption"].startswith("Amazon  ·  viewed from the starboard beam  ·  heel ")
    below = px[gl["band_px"] + 2 :]
    assert float(below.mean(axis=2).std()) > 4.0


# ---------------------------------------------------------------------------
# Today's picture where the browser gives no WebGL2 (the lead's ruling 1)
# ---------------------------------------------------------------------------


def test_where_the_browser_gives_no_webgl_todays_picture_is_drawn(tmp_path):
    """The painter's page, its WebGL taken away, draws today's picture for a request that asks
    the new one, and says why in its record (not to the model)."""
    from playwright.sync_api import sync_playwright

    from freesail.ui.painter import CLIENT_DIR, PAGE, PAINT_JS, Chromium

    w = _world(12)
    w.run(60)
    kept = _Kept()
    Painter(kept, gl=True).paint_for(w, _seat(w), SHIP, "90", "now")
    (request,) = kept.asked
    with sync_playwright() as pw:
        browser, which = Chromium()._launch(pw)  # the painter's own browser, as it starts it
        if browser is None:
            pytest.skip(f"no browser could be started (tried {which})")
        try:
            page = browser.new_page()
            page.goto((CLIENT_DIR / PAGE).as_uri())
            page.wait_for_function("window.FreeSailPainter && window.FreeSailPainter.ready")
            page.evaluate("window.ShipGL.render = function () { return null; }")
            got = page.evaluate(PAINT_JS, [json.dumps(request), 30000])
        finally:
            browser.close()
    assert got["record"]["gl"] == {"drawn": False, "why": "no WebGL2"}, got["record"]
    assert got["record"]["caption"].startswith("Amazon")
    assert got["png"].startswith("data:image/png;base64,")


# ---------------------------------------------------------------------------
# The pilots: the orbit's picture, from her deck, and focused on a thing in sight (V-g61)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def with_a_brig():
    """The frigate off Cartagena at noon, a brig seven cables on her starboard bow, 40 degrees."""
    w = _world(12, heading=90.0)
    off = destination(w.position, 130.0, 7 * units.CABLE)
    put(w, "merchant brig", "britain", {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}, CRUISE)
    w.run(60)
    return w


def _asked(w, facing: str = "", **aim: Any) -> Any:
    kept = _Kept()
    p = Painter(canvas=kept, gl=True, orbit=ORBIT)
    made = p.paint_for(w, _seat(w), SHIP, facing, "now", "", aim or None)
    return made if isinstance(made, str) else (made, kept.asked[-1])


def test_a_picture_from_her_deck_looks_any_way_and_at_a_thing_in_sight(with_a_brig):
    """The owner's words of 23 December: from the quarterdeck at a man's height, any degrees from
    her bow, and "focused on" a sail or a mark in sight, by the glass; refused in words for a
    thing not in sight."""
    w = with_a_brig
    for facing, turn, said in (
        ("", 0.0, "ahead"),
        ("40", 40.0, "40 degrees from the bow to starboard"),
        ("350", 350.0, "10 degrees from the bow to larboard"),
        ("270", 270.0, "to larboard"),
    ):
        pic, asked = _asked(w, facing, deck=True)
        assert asked["aim"]["turn_deg"] == turn and asked["aim"]["glass"] == 0
        assert pic.facing == f"from her deck, looking {said}" and pic.from_deck
        assert pic.words().startswith(f"What is seen from her deck, looking {said}, at now")
    pic, asked = _asked(w, "", deck=True, focused_on="the brig")
    aim = asked["aim"]
    assert aim["turn_deg"] == pytest.approx(40.0, abs=6.0) and aim["glass"] in (1, 2)
    assert "through the glass" in pic.facing and aim["target"]["dist_m"] > 500.0
    pic, asked = _asked(w, "", focused_on="the brig")
    assert not asked["aim"]["deck"] and not pic.from_deck
    assert (asked["facing"] - aim["turn_deg"]) % 360.0 == pytest.approx(180.0, abs=0.01)
    assert _asked(w, "", deck=True, focused_on="the Victory").startswith("Nothing in sight")


@pytest.mark.parametrize("thing", ["the brig", "Cartagena"])
@pytest.mark.parametrize(
    ("stand", "said"),
    [
        ({"place": "quarterdeck"}, "from her deck"),
        ({"place": "deck"}, "from her forecastle"),
        ({"place": "tops", "mast": "main.mast"}, "from her main top"),
        ({"place": "masthead", "mast": "main.mast", "eye_m": 35.9}, "from her masthead"),
    ],
    ids=lambda x: x if isinstance(x, str) else x["place"],
)
def test_a_thing_looked_at_is_said_to_be_seen_from_where_he_stands(with_a_brig, stand, said, thing):
    """The words whole but for her bearing: of a ship looked at they gave her place in metres, ahead
    and to starboard, where they give his ("What is seen [899.07, 837.99], looking at...")."""
    pic, _ = _asked(with_a_brig, "", deck=True, focused_on=thing, stand=stand)
    name = "a merchant brig" if thing == "the brig" else thing
    side = "starboard" if thing == "the brig" else "larboard"
    whole = rf"{said}, looking at {name}, \d+ degrees from the bow to {side}, "
    assert re.fullmatch(whole + r"through the glass \((8|20) times\)", pic.facing), pic.facing
    assert pic.words().startswith(f"What is seen {pic.facing}, at now: a picture of ")


def test_a_picture_names_no_ship_the_deck_has_not_made_out():
    """A thing is looked at by the names an order would take: a sail six miles off, made out as no
    more than a sail, answers to the lookout's words and to her key, and to her true name or her id
    as nothing in sight does. (Before it was asked at the door, "the Fly" found her.)"""
    from freesail.agents import tools
    from freesail.api import sail_keys

    w = _world(12, heading=90.0)
    off = destination(w.position, 130.0, 60 * units.CABLE)
    at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
    hers = put(w, "merchant brig", "france", at, CRUISE, name="Fly")
    w.run(120)
    kept = _Kept()
    P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))

    def look(at: str) -> Any:
        return tools.call(w, "captain", "ship_view", {"focused_on": at})

    for named in ("the sail", sail_keys.key_of(w, hers.id)):
        got = look(named)
        assert "looking at a sail" in got["picture"]["facing"], got
        assert "Fly" not in str(got) and hers.id not in str(got)
    asked = len(kept.asked)
    # ...in the words a name of no ship is refused in, wherever it is asked: a guess at her name is
    # not told that it is a good one (the door's reader's first must on 64381aa2)
    plain, none = Painter(canvas=_Kept()), None
    for painter in (P.painter_of(w), plain, none):
        P.set_painter(w, painter)
        for named in ("Fly", "the Fly", hers.id, f"sail:{hers.id}"):
            told, nobody = str(look(named)), str(look("Nonesuch"))
            assert told.replace(named, "Nonesuch") == nobody, (told, nobody)
    w.submit("go below")
    assert str(look("Fly")).replace("Fly", "Nonesuch") == str(look("Nonesuch"))
    w.submit("come on deck")
    P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))
    # a mark is no sail, and a thing nowhere in sight is told with the readings
    assert "looking at Cartagena" in look("Cartagena")["picture"]["facing"]
    assert look("the Lizard")["words"].startswith("Nothing in sight answers to 'the Lizard', so")
    assert len(kept.asked) == asked + 1


def test_the_deck_is_not_offered_where_the_plain_picture_is_drawn(with_a_brig):
    w = with_a_brig
    for p in (Painter(canvas=_Kept()), Painter(canvas=_Kept(), gl=True)):
        told = p.paint_for(w, _seat(w), SHIP, "", "now", "", {"deck": True})
        assert isinstance(told, str) and "from the deck" in told
        pic = p.paint_for(w, _seat(w), SHIP, "90", "now")
        assert not isinstance(pic, str) and pic.about == ""


def test_the_tool_says_what_a_picture_is_of_and_that_not_every_game_draws_from_the_deck():
    """The owner on carried fault 278 (26 December): "From the deck as default, orbit available and
    described in the order description." And the door's reader on 8e9a2144 (nudge 537): no model can
    know how its game was started, so it is told what one that draws no deck gives, that the rest
    is refused in words, and that each picture says which it is. The word a call had for the deck is
    offered no more."""
    from freesail.agents.tools import TOOLS

    tool = TOOLS["ship_view"]
    for said in (
        "It is what is seen from where you stand in her (",
        "with orbit, the ship herself, whole, from off her",
        "Not every game draws the view from the deck",
        "where it cannot be drawn, and from a boat, the picture is from off her, and focused_on "
        "and glass are refused, in words",
        "The words with a picture say which it is",
    ):
        assert said in tool.description
    assert list(tool.params) == ["facing", "orbit", "focused_on", "glass"]
    assert "'yes' for the ship herself seen from off her" in tool.params["orbit"]
    assert "from_deck" not in tool.description + str(tool.params)


# a call's words, and what the painter is asked: from her deck (which way he looks, by what glass),
# or from off her (where he stands; None abeam to leeward), and what is looked at
ASKED = [
    ({}, ("deck", 0.0, 0, None)),
    ({"facing": "90"}, ("deck", 90.0, 0, None)),
    ({"facing": "leeward"}, ("deck", 90.0, 0, None)),  # the wind from the north, she steers east
    ({"orbit": "no"}, ("deck", 0.0, 0, None)),
    ({"glass": "low"}, ("deck", 0.0, 1, None)),
    ({"glass": "none"}, ("deck", 0.0, 0, None)),
    ({"focused_on": "the brig"}, ("deck", 40.0, 2, "a merchant brig")),
    ({"orbit": "yes"}, ("off", None, None, None)),
    ({"orbit": "yes", "facing": "90"}, ("off", 90.0, None, None)),
    ({"orbit": "yes", "facing": "leeward"}, ("off", None, None, None)),
    ({"orbit": "yes", "glass": "none"}, ("off", None, None, None)),
    ({"orbit": "yes", "focused_on": "the brig"}, ("off", 220.0, None, "a merchant brig")),
    # a call as it was made before the deck was the default (a shelved book's line names it)
    ({"from_deck": "yes", "facing": "270"}, ("deck", 270.0, 0, None)),
    ({"from_deck": "no"}, ("off", None, None, None)),
    ({"from_deck": "yes", "orbit": "yes"}, ("off", None, None, None)),
]


@pytest.mark.parametrize(("args", "want"), ASKED, ids=[str(a) for a, _ in ASKED])
def test_a_picture_asked_with_no_more_said_is_from_where_he_stands(with_a_brig, args, want):
    """The owner on carried fault 278: from the deck unless the orbit is asked by name."""
    from freesail.agents import tools

    w, kept = with_a_brig, _Kept()
    P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))
    got = tools.call(w, "captain", "ship_view", dict(args))
    (asked,), (where, deg, glass, thing) = kept.asked, want
    aim = asked.get("aim")
    words = got["words"]
    if where == "deck":
        assert aim["deck"] and aim["stand"] == {"place": "quarterdeck"}, got
        assert aim["turn_deg"] == pytest.approx(deg, abs=6.0) and aim["glass"] == glass
        assert words.startswith("What is seen from her deck, looking ")
    else:
        assert not (aim or {}).get("deck") and asked["orbit"], got
        assert asked["facing"] == (deg if deg is None else pytest.approx(deg, abs=6.0))
        assert words.startswith("The ship as the viewer shows her, seen from ")
    assert (aim or {}).get("name") == thing


@pytest.mark.parametrize("gl", [False, True], ids=["plain", "webgl"])
def test_a_game_that_draws_no_deck_gives_her_from_off_her_as_it_did(with_a_brig, gl):
    """With no word more, or the orbit by name, she is seen from off her; what such a game cannot
    draw is refused in words, with the readings, the deck by name with it."""
    from freesail.agents import tools

    w, kept = with_a_brig, _Kept()
    P.set_painter(w, Painter(canvas=kept, gl=gl))
    for args, facing in (({}, None), ({"facing": "90"}, 90.0), ({"orbit": "yes"}, None)):
        got = tools.call(w, "captain", "ship_view", args)
        assert got["words"].startswith("The ship as the viewer shows her, seen from "), got
        assert kept.asked[-1]["facing"] == facing and "aim" not in kept.asked[-1]
    drawn = len(kept.asked)
    for args in ({"focused_on": "the brig"}, {"glass": "low"}, {"from_deck": "yes"}):
        got = tools.call(w, "captain", "ship_view", args)
        assert got["words"].startswith("This game draws no picture from the deck"), got
        assert "picture" not in got and got["readings"]
    assert len(kept.asked) == drawn


def test_the_glass_is_not_for_the_orbit(with_a_brig):
    from freesail.agents import tools

    w, kept = with_a_brig, _Kept()
    P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))
    for args in ({}, {"focused_on": "the brig"}):
        got = tools.call(w, "captain", "ship_view", {"orbit": "yes", "glass": "high", **args})
        assert got == "The glass is used from where you stand in her: ask it without orbit."
    assert "is no glass" in tools.call(w, "captain", "ship_view", {"glass": "a big one"})
    assert not kept.asked


def test_the_pictures_of_the_pilots_are_drawn_and_have_the_brig(with_a_brig):
    """Drawn by the page itself: from off her on the brig's far side she is in the frame, from the
    side she lies on she is not, and the words say so and where to stand; from her deck she is in
    it when looked at, by the eye and by the glass."""
    w = with_a_brig
    p = Painter(gl=True, wait_s=60.0, orbit=ORBIT)
    try:

        def drawn(facing: str = "", **aim: Any) -> tuple[int, Any, str]:
            pic = p.paint_for(w, _seat(w), SHIP, facing, "now", "", aim or None)
            assert not isinstance(pic, str), (pic, p.last_fault)
            gl = _drawn_or_skip(p.record(pic.id) or {})
            assert [pic.width, pic.height] == ORBIT["px"]
            # something in the view itself: the band's words alone gave an empty one a spread (6.1)
            assert _view(pic.data, gl).std() > 5.0, gl
            said = f"{facing!r} {aim}, by {p.canvas.which}: {json.dumps(gl)}; {pic.about}"
            return gl["in_frame"]["shown"], pic, said

        there, over, told = drawn("220")
        # by the picture itself first, against one of the same with no ship in sight: she is in it,
        # whatever the page says of her
        _, request = _asked(w, "220")
        request["snapshot"]["ships"] = []
        alone = p.canvas.draw(request, 60.0)
        assert isinstance(alone, dict), alone
        without = _pixels(base64.b64decode(alone["png"].partition(",")[2]))
        hers = int((np.abs(_pixels(over.data) - without).max(axis=2) >= 8).sum())
        assert hers >= 50, f"she is not in the picture kept ({hers} pixels of her); {told}"
        assert there == 1 and "is in the picture" in over.about, (
            f"she is in the picture kept ({hers} pixels of her), and is said not to be; {told}"
        )
        there, away, told = drawn("40")
        assert there == 0 and "is not in the picture; from " in away.about, told
        for aim in (
            {"deck": True, "focused_on": "the brig"},
            {"deck": True, "focused_on": "the brig", "glass": "high"},
            {"focused_on": "the brig"},
        ):
            there, _, told = drawn("", **aim)
            assert there == 1, told
        there, _, told = drawn("40", deck=True)
        assert there == 1, told
        there, _, told = drawn("220", deck=True)
        assert there == 0, told
    finally:
        p.close()


def _sees(ship: str, others: list[tuple[str, float, float]]) -> Any:
    """`ship` steering east at noon off Cartagena, hove to by nobody, with each of `others` (what
    she is, her bearing from the bow in degrees, how many metres off)."""
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        region="mediterranean-west",
        position={"lat_deg": OFF_CARTAGENA[0], "lon_deg": OFF_CARTAGENA[1]},
        start_time=datetime(1805, 6, 14, 12, 0),
        ship_heading_deg=90.0,
    )
    w = make_world(7, str(ROOT / "data" / "ships" / ship), sc)
    for kind, bearing, metres in others:
        off = destination(w.position, 90.0 + bearing, metres)
        put(w, kind, "britain", {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}, CRUISE)
    w.run(60)
    return w


# The page's WebGL taken away as the browser's graphics process takes it when it dies. Measured with
# that process killed at a drawing (nudge 626): every drawing after it does nothing, the canvas is
# read as empty, and until the task ends `isContextLost()` is false, `getError()` nothing and no
# event come. `req.lose` is [the act it is lost at, after how many `finish`es, the how-manieth such
# act, how many of the page's contexts are lost]; the act "memory" loses none, and has the card
# refuse a drawing for want of memory. `req.none` is when the browser gives no WebGL2: "ever", or
# "again" once one is lost, as after its graphics process has died twice.
LOSING_JS = """() => {
  const G = WebGL2RenderingContext.prototype, gone = new WeakSet();
  let plan = null, finishes = 0, acts = 0;
  const act = (what, gl) => {
    if (!plan || plan[0] !== what || !plan[3] || gone.has(gl)) return;
    if (finishes < plan[1] || ++acts !== plan[2]) return;
    plan[3] -= 1; finishes = acts = 0;
    gone.add(gl); gl.getExtension("WEBGL_lose_context").loseContext();
  };
  let last = null;
  const before = (on, name, what) => {
    const was = on[name];
    on[name] = function (...a) {
      if (on === G) last = this;
      if (what && last) act(what, last);
      const got = was.apply(this, a);
      if (name === "finish") finishes += 1;
      return got;
    };
  };
  ["drawArrays", "drawArraysInstanced", "drawElements"].forEach((n) => before(G, n, "draw"));
  before(G, "finish", "");
  before(G, "readPixels", "read");
  before(HTMLCanvasElement.prototype, "toDataURL", "encode");
  const lost = G.isContextLost, error = G.getError;
  G.isContextLost = function () { return gone.has(this) ? false : lost.call(this); };
  G.getError = function () {
    if (plan && plan[0] === "memory" && plan[3]) { plan[3] -= 1; return this.OUT_OF_MEMORY; }
    return gone.has(this) ? 0 : error.call(this);
  };
  const paint = window.FreeSailPainter.paint, C = HTMLCanvasElement.prototype, get = C.getContext;
  let none = "";
  C.getContext = function (kind, ...a) {
    const gives = none !== "ever" && !(none === "again" && plan && !plan[3]);
    return kind !== "webgl2" || gives ? get.call(this, kind, ...a) : null;
  };
  window.FreeSailPainter.paint = (req) => {
    plan = req.lose; none = req.none; finishes = acts = 0; last = null;
    return paint(req);
  };
}"""


# A browser that gives a page the first copy it made of a WebGL canvas, whatever is drawn on it
# after: so did the cloud's Windows where its browser had drawn nothing before (nudge 626), one
# picture six times over. `req.stale` turns it on.
STALE_JS = """() => {
  const P = CanvasRenderingContext2D.prototype, draw = P.drawImage, first = new WeakMap();
  const paint = window.FreeSailPainter.paint;
  let on = false;
  P.drawImage = function (from, ...a) {
    if (!on || !from.__shipgl) return draw.call(this, from, ...a);
    if (!first.has(from)) {
      const c = document.createElement("canvas");
      c.width = from.width; c.height = from.height;
      draw.call(c.getContext("2d"), from, 0, 0);
      first.set(from, c);
    }
    return draw.call(this, first.get(from), ...a);
  };
  window.FreeSailPainter.paint = (req) => { on = !!req.stale; return paint(req); };
}"""


class _Losing(Chromium):
    """The painter's own browser, its page losing its WebGL as `lose` says (`LOSING_JS`), or given
    the first copy of it for ever (`stale`, `STALE_JS`)."""

    lose: tuple[str, int, int, int] | None = None
    none = ""
    stale = False

    def draw(self, request: dict[str, Any], wait_s: float) -> dict[str, Any] | str:
        ways = {"lose": self.lose, "none": self.none, "stale": self.stale}
        return super().draw(request | ways, wait_s)

    def _serve(self, page: Any) -> None:
        page.evaluate(LOSING_JS)
        page.evaluate(STALE_JS)
        super()._serve(page)


@pytest.fixture(scope="module")
def losing():
    p = Painter(canvas=_Losing(), wait_s=60.0, gl=True, orbit=ORBIT)
    yield p
    p.close()


@pytest.mark.parametrize(
    "lose",
    [
        ("draw", 0, 5, 1),
        ("read", 1, 1, 1),
        ("draw", 1, 1, 1),
        ("encode", 1, 1, 1),
        ("memory", 0, 1, 1),
    ],
    ids=["as she is drawn", "before the telling", "in the telling", "before it is kept", "memory"],
)
def test_a_picture_whose_drawing_was_lost_is_drawn_again_and_not_told_of(with_a_brig, losing, lose):
    """The trunk's check on Windows (nudge 626): the context lost as she was drawn gave a model an
    empty sea, and "she lies that way and cannot be made out in it, so small or so faint" of a brig
    seven cables off; and lost in the telling, a mark of the emptiness, that any ship was in it."""
    w = with_a_brig
    losing.canvas.lose = None
    plain = losing.paint_for(w, _seat(w), SHIP, "220", "now")
    assert not isinstance(plain, str), (plain, losing.canvas.last_error)
    was = _drawn_or_skip(losing.record(plain.id) or {})
    losing.canvas.lose = lose
    pic = losing.paint_for(w, _seat(w), SHIP, "220", "now")
    assert not isinstance(pic, str), (pic, losing.canvas.last_error)
    gl = _drawn_or_skip(losing.record(pic.id) or {})
    assert "lost" not in was and gl.get("lost") == 1, (was, gl)
    seen, before = ({k: v for k, v in g["in_frame"].items() if k != "costs"} for g in (gl, was))
    assert seen == before and seen["shown"] == 1, (was, gl)  # all but the time each drawing took
    assert pic.about == plain.about and "is in the picture" in pic.about
    assert np.abs(_pixels(pic.data) - _pixels(plain.data)).max() <= 1.0  # a level, by the machine


@pytest.mark.parametrize("facing, shown", [("220", 1), ("40", 0)])
def test_who_is_in_a_picture_is_told_from_the_drawing_and_not_from_a_copy_of_it(
    with_a_brig, losing, facing, shown
):
    """The trunk's check on Windows, twice red (nudge 626): the brig was in the picture, and the
    model was told that she could not be made out in it. The page read its drawings, with her and
    without, through a copy that the browser had made once and gave again each time."""
    w = with_a_brig
    losing.canvas.lose = None
    told = {}
    try:
        for losing.canvas.stale in (False, True):
            pic = losing.paint_for(w, _seat(w), SHIP, facing, "now")
            assert not isinstance(pic, str), (pic, losing.canvas.last_error)
            gl = _drawn_or_skip(losing.record(pic.id) or {})
            # all but the time each drawing took
            seen = {k: v for k, v in gl["in_frame"].items() if k != "costs"}
            told[losing.canvas.stale] = (seen, pic.about)
    finally:
        losing.canvas.stale = False
    assert told[True] == told[False] and told[True][0]["shown"] == shown, told


def test_a_picture_lost_past_mending_is_todays_or_from_her_deck_none(
    with_a_brig, losing, monkeypatch
):
    """Lost twice, or with no time for another: today's picture, as where the browser gives no
    WebGL2 (ruling 1), and no word of the ships in sight; from her deck, which today's does not
    draw, none, in words."""
    from freesail.ui import painter as module

    w = with_a_brig
    losing.canvas.lose = None
    whole = losing.paint_for(w, _seat(w), SHIP, "220", "now")
    assert not isinstance(whole, str), (whole, losing.canvas.last_error)
    _drawn_or_skip(losing.record(whole.id) or {})
    for times, share in ((2, module.TELL_SHARE), (1, 0.0)):
        losing.canvas.lose = ("draw", 0, 5, times)
        monkeypatch.setattr(module, "TELL_SHARE", share)
        pic = losing.paint_for(w, _seat(w), SHIP, "220", "now")
        assert not isinstance(pic, str), (pic, losing.canvas.last_error)
        gl = (losing.record(pic.id) or {})["gl"]
        assert gl == {"drawn": False, "why": "its context was lost", "lost": times}
        assert pic.about == "" and _pixels(pic.data)[32:].mean(axis=2).std() > 5.0
        told = losing.paint_for(w, _seat(w), SHIP, "", "now", "", {"deck": True})
        assert isinstance(told, str) and "its page failed to draw this picture" in told, told
        assert "its context was lost" in losing.canvas.last_error


@pytest.mark.parametrize(
    "lose, none, why",
    [
        (None, "ever", {"why": "no WebGL2"}),
        (("draw", 0, 5, 1), "again", {"why": "no WebGL2", "lost": 1}),
    ],
    ids=["none ever", "none again once lost"],
)
def test_a_picture_from_her_deck_is_never_todays_seen_from_off_her(
    with_a_brig, losing, lose, none, why
):
    """The view's reader on 907a22c6 (carried fault 427), with a real browser whose graphics process
    had died twice: the ship seen from off her side, under the words "What is seen from her deck".
    With no WebGL2 to be had, today's picture is given for one that it is the like of, and none for
    one from her deck or of a thing in sight."""
    w = with_a_brig
    try:
        losing.canvas.none = none
        losing.canvas.lose = lose
        pic = losing.paint_for(w, _seat(w), SHIP, "220", "now")
        assert not isinstance(pic, str), (pic, losing.canvas.last_error)
        assert (losing.record(pic.id) or {})["gl"] == {"drawn": False} | why
        for aim in (
            {"deck": True},
            {"deck": True, "focused_on": "the brig"},
            {"focused_on": "the brig"},
        ):
            told = losing.paint_for(w, _seat(w), SHIP, "", "now", "", aim)
            assert isinstance(told, str), (aim, told.words(), losing.record(told.id))
            assert "its page failed to draw this picture" in told, told
            assert why["why"] in losing.canvas.last_error
    finally:
        losing.canvas.none = ""
        losing.canvas.lose = None


@pytest.mark.parametrize(
    "lose, none, why",
    [
        (None, "ever", "no WebGL2"),
        (("draw", 0, 5, 2), "", "its context was lost"),
    ],
    ids=["none ever", "lost twice"],
)
def test_a_deck_that_was_nobodys_word_and_cannot_be_drawn_is_from_off_her(
    with_a_brig, losing, lose, none, why
):
    """The view's reader on 6ba57cb6 (the lead's nudge 761): a call with nothing more said had a
    picture from off her in such a game, and with the deck its default had none. It has it again,
    and its words say so. A picture asked from the deck by name is refused, never from off her
    (carried fault 427), and the refusal says how she can be had."""
    from freesail.agents import tools

    w = with_a_brig
    P.set_painter(w, losing)

    def ask(**args: str) -> Any:
        losing.canvas.lose = lose
        return tools.call(w, "captain", "ship_view", args)

    def seen(got: Any) -> np.ndarray:
        return _pixels(losing.get(got["picture"]["id"]).data)

    try:
        losing.canvas.none = none
        for args, side in (({}, "abeam to leeward"), ({"facing": "270"}, "the larboard beam")):
            got, by_name = ask(**args), ask(orbit="yes", **args)
            assert "picture" in got, (got, losing.canvas.last_error)
            assert got["words"].startswith(f"The ship as the viewer shows her, seen from {side}, ")
            assert "What is seen from her deck could not be drawn, so she is shown from" in str(got)
            assert why in losing.record(got["picture"]["id"])["deck_undrawn"]
            # the same picture as the orbit's by name, which says nothing of the deck
            assert np.abs(seen(got) - seen(by_name)).max() <= 1.0
            assert "could not be drawn" not in by_name["words"]
        for args in ({"from_deck": "yes"}, {"focused_on": "the brig"}, {"glass": "low"}):
            got = ask(**args)
            assert "picture" not in got and got["readings"], got
            assert got["words"].startswith(P.UNDRAWN_WORDS + ", so there is no picture of what is")
            assert got["words"].endswith(
                "Ask with orbit, and with nothing to look at, for the ship from off her."
            )
    finally:
        losing.canvas.none = ""
        losing.canvas.lose = None
        P.set_painter(w, None)


@pytest.fixture(scope="module")
def looker():
    p = Painter(gl=True, wait_s=60.0, orbit=ORBIT)
    yield p
    p.close()


def _from_her_deck(p: Painter, w: Any, facing: str = "", **aim: Any) -> tuple[dict[str, Any], str]:
    """(what the page says of the ships in the picture, the words its asker has)."""
    names = ("the sail", "the frigate") if aim.get("focused_on") else ("",)
    for name in names:
        look = {"deck": True} | aim | ({"focused_on": name} if name else {})
        pic = p.paint_for(w, _seat(w), SHIP, facing, "now", "", look)
        if not isinstance(pic, str):
            break
    assert not isinstance(pic, str), (pic, p.last_fault)
    return _drawn_or_skip(p.record(pic.id) or {})["in_frame"], pic.about


WHO = ("shown", "hidden", "behind", "against", "land", "far")
MILE = 1852.0


@pytest.mark.parametrize(
    "ship, others, facing, aim, seen, says",
    [
        # the reader on 89744bb3: her own planking, and nothing of one twelve miles off
        ("xebec", [("frigate", 160.0, 1480)], "", {"focused_on": 1}, "hidden", "own side or gear"),
        ("xebec", [("frigate", 40.0, 1480)], "", {"focused_on": 1}, "shown", "is in the picture."),
        ("frigate-36", [("frigate", 40.0, 12 * MILE)], "", {"focused_on": 1}, "far", "so faint"),
        # and on 5660f36b: her stern fills the frame's edge, and her middle is out of it
        (
            "frigate-36",
            [("frigate", 43.0, 830)],
            "45",
            {"glass": "high"},
            "shown",
            "in the picture.",
        ),
        # her own taffrail, and hairlines of the other through its seams
        ("lugger", [("frigate", 200.0, 1500)], "", {"focused_on": 1}, "hidden", "own side or gear"),
        # by the eye a small dark speck, found at once; by the strong glass a ghost
        ("frigate-36", [("frigate", 40.0, 1.9 * MILE)], "40", {}, "shown", "is in the picture."),
        ("frigate-36", [("frigate", 40.0, 7 * MILE)], "43", {"glass": "high"}, "far", "so faint"),
        # on 76163b37, looking blind: standing clear, found at once and refused by one line for all
        # (at 2.4 miles until her shrouds were drawn: on the very bound, TuningNotes, package 135)
        ("frigate-36", [("frigate", 40.0, 2.35 * MILE)], "40", {}, "shown", "is in the picture."),
        ("frigate-36", [("frigate", 40.0, 5.4 * MILE)], "40", {"glass": "low"}, "shown", "is in"),
    ],
    ids=[
        "planking",
        "plain",
        "12 miles",
        "frame's edge",
        "seams",
        "speck",
        "ghost",
        "clear by the eye",
        "clear by the glass",
    ],
)
def test_a_ship_is_said_to_be_in_the_picture_only_where_something_of_her_is(
    looker, ship, others, facing, aim, seen, says
):
    """The view's reader on 89744bb3 and 5660f36b (nudges 517 and 541): the words and the picture
    parted, first by asking only whether she lay that way, and then in these."""
    framed, about = _from_her_deck(looker, _sees(f"{ship}.yaml", others), facing, **aim)
    assert {k: framed[k] for k in WHO} == {k: int(k == seen) for k in WHO}, framed
    assert says in about, about


def test_a_ship_behind_another_is_said_to_be_behind_her(looker):
    """The same reader: a cutter hidden by a 74 was said to be hidden by "this ship's own side"."""
    w = _sees("frigate-36.yaml", [("seventy-four", 40.0, 180), ("cutter", 45.0, 1200)])
    framed, about = _from_her_deck(looker, w, "40")
    assert (framed["shown"], framed["behind"], framed["hidden"]) == (1, 1, 0), framed
    assert "1 lies that way and is covered, in whole or in part, by another ship" in about, about


def _drawn_with(looker, w, facing: str, moved: Any) -> tuple[dict[str, Any], str]:
    """`_from_her_deck`, the ships in sight set down by `moved` in the page's own request."""
    _, request = _asked(w, facing, deck=True)
    moved(request, request["snapshot"]["ships"])
    framed = _drawn_or_skip(looker.canvas.draw(request, 60.0)["record"])["in_frame"]
    return framed, _about(framed, True, len(request["snapshot"]["ships"]))


def test_a_sliver_of_a_ship_between_anothers_masts_is_no_ship(looker):
    """The reader on 76163b37: a strip of a cutter's sail, three pixels wide between a 74's masts,
    is as strong as a ship standing clear, and nobody would pick a ship out of it."""
    w = _sees("frigate-36.yaml", [("seventy-four", 40.0, 700), ("cutter", 40.0, 1500)])
    way = math.atan2(480.0, 520.0)

    def moved(request, ships):
        request["aim"].update(glass=0, turn_deg=math.degrees(way))
        ships[0].update(at=[520.0, 480.0], heading=way + math.pi / 2)
        ships[1]["at"] = [520.0 * 2.4, 480.0 * 2.4]

    framed, about = _drawn_with(looker, w, "43", moved)
    assert 2500 < framed["strong"][1] < 20_000, framed
    assert (framed["shown"], framed["behind"]) == (1, 1), framed
    assert "1 lies that way and is covered, in whole or in part, by another ship" in about, about


def test_a_ship_beyond_the_land_is_said_to_be_hidden_by_it(looker):
    """The same reader: a cutter wholly hidden by the land was "so small or so faint"; and the same
    cutter with the land out of the request is plain."""
    w = _sees("frigate-36.yaml", [("cutter", 90.0, 1500)])

    def beyond(land: bool) -> Any:
        def moved(request, ships):
            request["aim"].update(glass=1, turn_deg=HIGH_LAND)
            way = math.radians(HIGH_LAND)
            ships[0].update(at=[BEYOND * math.cos(way), BEYOND * math.sin(way)], heading=0.0)
            if not land:
                request["coast"] = None

        return _drawn_with(looker, w, "270", moved)

    framed, about = beyond(True)
    assert (framed["shown"], framed["land"]) == (0, 1), framed
    assert about == (
        "The one other ship in sight is not in the picture; she lies that way and cannot be seen: "
        "the land is in the way."
    )
    assert beyond(False)[0]["shown"] == 1


# From off Cartagena, the way the land stands highest, in degrees from her bow as she steers east,
# and a place beyond it (metres), found by drawing the coast with and without
HIGH_LAND, BEYOND = 300.0, 9000.0


def test_a_picture_from_the_top_says_so_and_that_her_own_sail_fills_it(looker):
    """The lead's nudge 516: the picture is from where the asker stands; and a frame her own
    topsail fills, with no ship behind it to be told of, is explained. Old: a grey picture "from
    her deck", and no word."""
    w = _sees("frigate-36.yaml", [("merchant brig", 300.0, 1300)])
    _, request = _asked(w, "300", deck=True)
    assert request["aim"]["stand"] == {"place": "quarterdeck"}  # with none said, as before
    stand = {"place": "tops", "mast": "fore.mast"}
    pic = looker.paint_for(w, _seat(w), SHIP, "300", "now", "", {"deck": True, "stand": stand})
    assert pic.facing.startswith("from her fore top, looking") and pic.from_deck
    assert "Her own canvas" not in pic.about  # no sail set yet
    w.submit("set plain sail")
    w.run(700)
    pic = looker.paint_for(w, _seat(w), SHIP, "0", "now", "", {"deck": True, "stand": stand})
    own = _drawn_or_skip(looker.record(pic.id))["in_frame"]["own"]
    assert own > 0.6, own
    much = "the whole" if own >= 0.95 else "most"
    assert pic.about.endswith(f"Her own canvas hides {much} of the horizon that way.")

    # a ship close aboard, across the horizon that her sail leaves clear, is no canvas of hers: old
    # (my own first form), counted with it, 0.91 for 0.85
    def moved(request, ships):
        request["aim"].update(stand=stand, turn_deg=0.0)
        way = math.radians(-22.0)
        ships[0].update(at=[90.0 * math.cos(way), 90.0 * math.sin(way)], heading=way + math.pi / 2)

    framed, _ = _drawn_with(looker, w, "0", moved)
    assert framed["shown"] == 1 and framed["own"] == pytest.approx(own, abs=0.02), framed


def test_the_words_for_a_view_her_own_sails_fill():
    from freesail.ui.painter import _own_canvas

    # never "the whole": from her masthead a brig was in the picture, in the gap at its edge, under
    # those words (the view's reader on 6ba57cb6)
    for own in (0.97, 1.0):
        said = "Her own canvas hides nearly the whole of the horizon that way."
        assert _own_canvas({"own": own}) == said
    assert _own_canvas({"own": 0.7}) == "Her own canvas hides most of the horizon that way."
    assert _own_canvas({"own": 0.5}) == _own_canvas({"of": 1}) == _own_canvas(None) == ""


def test_the_tool_asks_the_picture_from_where_the_station_stands():
    """Each station's own place reaches its picture: the captain's as he moves, the lookout's."""
    from freesail.agents import tools

    kept, w = _Kept(), _world(12)
    P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))
    for order, station, place in (
        ("", "captain", "quarterdeck"),
        ("go aloft", "captain", "tops"),
        ("come on deck", "captain", "quarterdeck"),
        ("", "lookout", "masthead"),
    ):
        if order:
            w.submit(order)
        tools.ship_view(w, station)
        assert kept.asked[-1]["aim"]["stand"]["place"] == place, (order, station)
    # in the cabin, whose rooms the frigate's file has to draw (old: refused, as in the hold; the
    # lead's nudge 1091, and `tests/test_below.py` for what is asked from each room)
    w.submit("go below")
    tools.ship_view(w, "captain")
    assert kept.asked[-1]["aim"]["stand"]["place"] == "cabin"
    w.submit("go to the hold")
    asked = len(kept.asked)
    assert "She is seen from the deck" in tools.ship_view(w, "captain")
    assert len(kept.asked) == asked


# each drawing of a part of the frame (`only`) made twice: whole, and then over a canvas all magenta
# by itself. Within its part the two are to be one, and beyond it the magenta is to stand
PARTS_JS = """() => {
  const G = window.ShipGL, render = G.render, paint = window.FreeSailPainter.paint;
  let parts = [];
  const read = (gl, w, h) => {
    const got = new Uint8Array(4 * w * h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, got);
    return new Uint32Array(got.buffer);
  };
  G.render = function (c, sk, facing, heel, o) {
    if (!o.only) return render.apply(this, arguments);
    const gl = c.__shipgl.gl, w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    render.call(this, c, sk, facing, heel, Object.assign({}, o, {only: null}));
    const whole = read(gl, w, h);
    gl.clearColor(1, 0, 1, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    const magenta = read(gl, w, h)[0];
    const made = render.apply(this, arguments), part = read(gl, w, h);
    let within = 0, off = 0, beyond = 0;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = (h - 1 - y) * w + x;
      if (x >= o.only[0] && x < o.only[2] && y >= o.only[1] && y < o.only[3]) {
        within++;
        if (part[i] !== whole[i]) off++;
      } else if (part[i] !== magenta) beyond++;
    }
    parts.push({of: w * h, within, off, beyond, wide: o.only[2] - o.only[0] === w});
    return made;
  };
  window.FreeSailPainter.paint = async (req) => {
    parts = [];
    // what is asked is where it draws, not how soon: drawn twice and read back, each drawing takes
    // many times what it does, and on a slow machine the telling's share of the time ran out
    const got = await paint(Object.assign({}, req, {tell_by: 0}));
    const gl = got.record && got.record.gl;
    if (gl && gl.in_frame) gl.in_frame.parts = parts;
    return got;
  };
}"""


class _Parted(Chromium):
    """The painter's own browser, each part of a frame that it draws held beside the whole."""

    def _serve(self, page: Any) -> None:
        page.evaluate(PARTS_JS)
        super()._serve(page)


@pytest.mark.parametrize("aloft", [False, True], ids=["from her deck", "past her own topsail"])
def test_the_telling_draws_what_it_looks_at_alone_and_as_the_whole_picture_has_it(looker, aloft):
    """GitHub's check on the frigate's trial: with the trial a drawing from her deck costs three
    times what it did, and the time for the telling ran out with ships untold. Each of its
    drawings is of what is looked at alone: about the ships, or a strip along the horizon."""
    w = _sees("frigate-36.yaml", [("merchant brig", 0.0 if aloft else 40.0, 900)])
    aim = {}
    if aloft:
        w.submit("set plain sail")
        w.run(700)
        aim = {"stand": {"place": "tops", "mast": "fore.mast"}}
    facing = "0" if aloft else "40"
    plain, _ = _from_her_deck(looker, w, facing, **aim)
    p = Painter(canvas=_Parted(), wait_s=240.0, gl=True, orbit=ORBIT)
    try:
        framed, _ = _from_her_deck(p, w, facing, **aim)
    finally:
        p.close()
    parts = framed.pop("parts")
    assert len(parts) >= 2 and all(d["off"] == 0 and d["beyond"] == 0 for d in parts), parts
    assert all(0 < d["within"] < d["of"] / 4 for d in parts), parts
    assert sum(d["wide"] for d in parts) == (2 if aloft else 0), parts  # the horizon's
    # and nothing beyond a part is looked at: magenta there tells no other tale
    assert framed | {"costs": 0} == plain | {"costs": 0}


def test_the_telling_of_who_is_in_it_never_costs_the_picture(looker, monkeypatch):
    """The lead's ruling (nudge 541): with twelve ships in a cluster a picture took 8.5 seconds of
    the painter's ten, for 3.7 before. The telling has its share; past it the picture comes without,
    and the words claim of no ship that she is in it or is not."""
    from freesail.ui import painter as module

    ring = [("merchant brig", 30.0 + 2 * n, 900 + 60 * n) for n in range(6)]
    w = _sees("frigate-36.yaml", ring)
    framed, about = _from_her_deck(looker, w, "36")
    assert framed["of"] == 5 and sum(framed[k] for k in WHO) == 5 and not framed["untold"]
    # the first drawing of the telling is begun on what the picture's own took, and not on the 16 ms
    # that reading it back does (the reader on 76163b37)
    first, *telling = framed["costs"]
    assert telling and first > max(telling) / 4, framed["costs"]
    monkeypatch.setattr(module, "TELL_SHARE", 0.0)
    framed, about = _from_her_deck(looker, w, "36")
    assert framed["untold"] == framed["of"] == 5 and len(framed["costs"]) == 1
    assert about.startswith("6 other ships are in sight; there was not the time to tell which of")
    assert "The nearest lie " in about and "to starboard" in about
    assert "in the picture" not in about and "cannot be" not in about
    framed, about = _from_her_deck(looker, _sees("frigate-36.yaml", ring[:1]), "36")
    assert about.startswith("One other ship is in sight; there was not the time to tell whether")
    assert about.endswith("to starboard.") and "She lies" in about
    assert module.TELL_SHARE < module.PAGE_BOUND


def test_the_words_of_a_picture_say_how_many_are_in_sight_and_how_the_others_lie():
    """The same reader's shoulds: with eight in sight "of the 5 other ships" was all there were; and
    from her deck the words did not say where to look for the rest."""
    five = {"of": 5, "shown": 1, "hidden": 0, "far": 1, "elsewhere": [225, 20, 180]}
    assert _about(five, True, 8) == (
        "Of the 8 other ships in sight, the 5 nearest are drawn, and 1 is in the picture; 1 lies "
        "that way and cannot be made out in it, so small or so faint. Others lie 135 degrees from "
        "the bow to larboard, 20 degrees from the bow to starboard, right astern."
    )
    assert _about({"of": 1, "shown": 0, "elsewhere": [90]}, True, 1) == (
        "The one other ship in sight is not in the picture. She lies 90 degrees from the bow to "
        "starboard."
    )
    assert _about({"of": 2, "shown": 2}, False, 2).startswith(
        "Of the 2 other ships in sight, 2 are in the picture. You look past her"
    )
    assert _about({"of": 0}, True, 0) == "" == _about(None)
    # what was told before the time ran out is given, and no more is claimed (the lead's nudge 551)
    cut = {"of": 12, "shown": 7, "behind": 1, "untold": 4, "elsewhere": [27]}
    assert _about(cut, True, 14) == (
        "Of the 14 other ships in sight, the 12 nearest are drawn, and at least 7 are in the "
        "picture; 1 lies that way and is covered, in whole or in part, by another ship; there was "
        "not the time to look for the other 4. Another lies 27 degrees from the bow to starboard."
    )
    # one who shows in part, or touches another, is not said to be out of all sight: a sharp eye may
    # tell her (the view's reader, nudge 694); of one, and of more than one
    way = "that way and"
    alone, two = {"of": 1, "shown": 0}, {"of": 5, "shown": 1, "behind": 2, "against": 2}
    assert _about(alone | {"against": 1}, True, 1).startswith(
        f"The one other ship in sight is not in the picture; she lies {way} is not easily told "
        "from what she touches in it, a ship or this one's gear."
    )
    assert _about(alone | {"behind": 1}, True, 1).endswith(
        f"; she lies {way} is covered, in whole or in part, by another ship."
    )
    assert _about(two, True, 5) == (
        "Of the 5 other ships in sight, 1 is in the picture; "
        f"2 lie {way} are covered, in whole or in part, by another ship; "
        f"2 lie {way} are not easily told from what they touch in it, a ship or this one's gear."
    )
    assert _about({"of": 4, "shown": 0, "far": 3, "untold": 1}, False, 4).startswith(
        "Of the 4 other ships in sight, none that there was the time to look for is in the "
        "picture; 3 lie that way and cannot be made out in it, so small or so faint; there was not "
        "the time to look for the other one. You look past her"
    )
    # nothing told at all, and more in sight than are drawn: the nearest are named as the nearest
    none = {"of": 3, "shown": 0, "untold": 3, "elsewhere": [27, 30, 40]}
    assert "has. The nearest lie 27 degrees" in _about(none, True, 9)
    assert "has. They lie 27 degrees" in _about(none, True, 3)


@pytest.mark.parametrize(
    "why, of_one, of_two",
    [
        ("hidden", "cannot be seen: this ship's own side or gear is in the way", None),
        (
            "behind",
            "is covered, in whole or in part, by another ship",
            "are covered, in whole or in part, by another ship",
        ),
        (
            "against",
            "is not easily told from what she touches in it, a ship or this one's gear",
            "are not easily told from what they touch in it, a ship or this one's gear",
        ),
        ("land", "cannot be seen: the land is in the way", None),
        ("far", "cannot be made out in it, so small or so faint", None),
    ],
)
def test_why_a_ship_is_not_in_the_picture_is_said_of_one_and_of_more(why, of_one, of_two):
    """Every sentence, whole (the view's reader on 77f9816b, nudge 698): of two beyond the land it
    was "the land are in the way"."""
    from freesail.ui.painter import WHY_NOT

    assert why in {k for k, _ in WHY_NOT} and len(WHY_NOT) == 5
    in_it = "Of the 4 other ships in sight, 1 is in the picture; "
    for n, words in (
        (1, f"1 lies that way and {of_one}"),
        (2, f"2 lie that way and {of_two or of_one}"),
    ):
        assert _about({"of": 4, "shown": 1, why: n}, True, 4) == f"{in_it}{words}."
    alone = _about({"of": 1, "shown": 0, why: 1}, True, 1)
    assert (
        alone
        == f"The one other ship in sight is not in the picture; she lies that way and {of_one}."
    )


def test_a_shelved_picture_is_opened_again_by_the_call_that_made_it():
    """The door's reader's fourth must: the book of a view from her deck gave a call that draws her
    from off her, another picture."""
    from freesail.agents import tools

    made = {"picture": {"facing": "from her deck, looking ahead", "stamp": "now", "view": "ship"}}
    for args, again in (
        ({}, "ship_view()"),
        ({"orbit": "yes"}, "ship_view(orbit='yes')"),
        ({"facing": "40", "orbit": "yes"}, "ship_view(facing='40', orbit='yes')"),
        ({"facing": "40"}, "ship_view(facing='40')"),
        ({"from_deck": "yes"}, "ship_view(from_deck='yes')"),
        ({"facing": "40", "from_deck": "yes"}, "ship_view(facing='40', from_deck='yes')"),
        (
            {"focused_on": "the sail", "glass": "high"},
            "ship_view(focused_on='the sail', glass='high')",
        ),
    ):
        assert tools.book_of("ship_view", args, made)[1] == again


def test_a_facing_that_is_no_number_is_refused_in_the_words_of_the_rest():
    for bad in ("nan", "inf", "1e999", "sideways"):
        with pytest.raises(ValueError, match="is not a place to stand: give degrees"):
            P.facing_of(bad)
