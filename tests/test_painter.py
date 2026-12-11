"""Each seat's picture from its own ship (package 135, step 2; the plan's item 6).

The server's painter (`freesail.ui.painter`) draws a station's chart and ship's view from the
station's own hull: her snapshot (her reckoning and track) and her drawing, read under
`World.as_hull` in the tool's own thread. No page is asked to paint and none is open: before
this step the open page painted the hull it followed, so a station aboard a consort or a prize
was shown the player's chart and the player's ship. The picture is given only through the
station, on the hull, that asked it.

The fast test drives three hulls' captains through the agent API's desk (`remote.Desk`, the
routes' half) against a recording stand-in for the browser (`messages_api.Canvas`), and reads
every message the driver hands the pages' socket. The slow test draws with the real painter
in the pre-installed Chromium, with the player's pencil on the chart, and reads each picture's
own record.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")

from messages_api import Canvas  # noqa: E402
from own_page import PageClient  # noqa: E402

from freesail.agents import consent  # noqa: E402
from freesail.agents.remote import DeskError  # noqa: E402
from freesail.api import queries  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from tests.test_between_hulls import _brig_alongside  # noqa: E402

WEIGHTS = "made-up-model-Q4, for the painter's seats"
PENCIL_WORDS = "the player's own pencil, PENCIL-135"
CALLS = [{"name": "chart", "args": {}}, {"name": "ship_view", "args": {"facing": "90"}}]


def _consent(tmp_path: Path) -> Path:
    records = tmp_path / "consent"
    consent.Record(
        WEIGHTS,
        "a test runtime",
        "2026-12-11",
        consent.YES,
        answer="Yes.",
        drill=consent.DRILL_PASSED,
    ).write(records)
    return records


def _another_brig(w: Any, name: str, at: str, bound: str) -> Any:
    """A merchant brig put on the sea near the frigate, promoted to a hull of her own at the
    first switch and held hove to by the director's hand (as `_brig_alongside`)."""
    e = w.world_order(f'ship: a merchant brig "{name}" of Britain at {at}, bound for {bound}')
    assert e.data.get("result") == "done", e.text
    assert w.world_order(f'ship "{name}": intent bound for {bound}').data.get("result") == "done"
    w.run(61)
    v = w.vessels.find(name)
    assert v.crew is not None and v.crew.shape == "full"
    e = w.world_order(f'ship "{name}": order heave to for a watch')
    assert e.data.get("result") == "done", e.text
    return v


def _pencil(app: Any, at: dict[str, float]) -> None:
    """The player's note on the chart, laid from the game's own page (package 37n)."""
    mark = {"kind": "note", "points": [at], "text": PENCIL_WORDS}
    got = PageClient(app).post("/api/marks", json=mark)
    assert got.status_code == 200, got.text


def _seat_and_ask(desk: Any, ship: str) -> tuple[str, dict[str, str]]:
    """A captain's station seated through the desk on the named ship ("" for the frigate),
    whose first reply asks the chart and the ship's view: its key and the pictures' ids."""
    where = {"ship": ship} if ship else {}
    seat = desk.station("captain", {"model_name": WEIGHTS, "door": "api", **where})
    assert seat["phase"] == "station" and seat["floor"] == "model", seat
    answer = desk.reply(
        "captain", {"text": "Looking.", "calls": CALLS, "key": seat["key"], **where}
    )
    results = next(t["content"]["tool_results"] for t in answer["turns"] if t["role"] == "data")
    ids = {r["name"]: r["result"]["picture"]["id"] for r in results}
    assert set(ids) == {"chart", "ship_view"}, results
    return seat["key"], ids


def test_each_hulls_station_painted_from_her_own_hull_and_given_its_own(
    tmp_path,
):
    """A squadron's captains on three hulls (the frigate the player follows, and two brigs of
    their own) each ask the chart and the ship's view. Every request the painter hands its
    browser is the asking station's own hull's: her id, her ship's name and drawing, her own
    reckoning; the brigs' are never the player's, and none carries the player's pencil. The
    pages' socket carries no picture request and no other hull's state. A picture is given to
    the station that asked it, and refused to the others by the same words as one never made."""
    w, b, hull = _brig_alongside()
    c = _another_brig(w, "Y", "49 31 N 5 28 W", "Falmouth")
    driver = Driver(w)
    sent: list[dict[str, Any]] = []
    driver.add_listener(lambda m: sent.append(json.loads(json.dumps(m))))
    canvas = Canvas(5, 4)
    app = create_app(
        driver, consent_records=_consent(tmp_path), saves_dir=tmp_path / "s", canvas=canvas
    )
    with driver.lock:
        own = queries.reckoning_block(w)
    assert own is not None
    _pencil(app, {"lat": own["lat_deg"], "lon": own["lon_deg"]})
    assert [m["text"] for m in w.chart_marks] == [PENCIL_WORDS]
    desk = driver.desk
    hulls = {"": (w.own, w.ship.name), "X": (hull, "X"), "Y": (c.crew, "Y")}
    seats: dict[str, tuple[str, dict[str, str]]] = {}
    reckonings: dict[str, dict[str, Any]] = {}
    for ship, (h, _name) in hulls.items():
        with driver.lock, w.as_hull(h):
            reckonings[ship] = queries.reckoning_block(w) or {}
        seats[ship] = _seat_and_ask(desk, ship)
    # every request the asking station's own hull's, in the order asked
    hull_id = {"": w.own.id, "X": b.id, "Y": c.id}
    assert [(a["view"], a["hull"]) for a in canvas.asked] == [
        (view, hull_id[ship]) for ship in hulls for view in ("chart", "ship")
    ]
    assert len({hull_id[s] for s in hulls}) == 3
    for ship, (_h, name) in hulls.items():
        mine = [a for a in canvas.asked if a["hull"] == hull_id[ship]]
        for a in mine:
            assert a["snapshot"]["ship"]["name"] == name, (ship, a["view"])
            got = a["snapshot"]["reckoning"]
            want = reckonings[ship]
            assert (got["lat_deg"], got["lon_deg"]) == (want["lat_deg"], want["lon_deg"]), ship
            assert got["track"] == want["track"], ship
        drawing = next(a["ship"] for a in mine if a["view"] == "ship")
        assert drawing and drawing["name"] == name, ship
        assert next(a for a in mine if a["view"] == "ship")["facing"] == 90.0
    # no station aboard another hull is served the player's: not her name, not her account
    frigate = reckonings[""]
    for ship in ("X", "Y"):
        for a in canvas.asked:
            if a["hull"] != hull_id[ship]:
                continue
            assert a["snapshot"]["ship"]["name"] != w.ship.name
            got = a["snapshot"]["reckoning"]
            assert (got["lat_deg"], got["lon_deg"]) != (frigate["lat_deg"], frigate["lon_deg"])
    assert reckonings["X"]["track"] != frigate["track"] != reckonings["Y"]["track"]
    # the player's pencil is the page's alone: in no request, for any hull
    assert PENCIL_WORDS not in json.dumps(canvas.asked)
    assert not [a for a in canvas.asked if "marks" in a or "chart_marks" in a["snapshot"]]
    # the pages' socket: no picture asked of a page, no picture's id, no other hull's state
    driver.tick(60)
    assert sent, "the driver sent the pages nothing"
    assert not [m for m in sent if m.get("type") == "picture"]
    told = json.dumps(sent)
    for _key, ids in seats.values():
        for pid in ids.values():
            assert pid not in told
    snaps = [m["snapshot"] for m in sent if m.get("type") == "snapshot"]
    assert snaps and {s["ship"]["name"] for s in snaps} == {w.ship.name}
    for s in snaps:
        assert s["reckoning"]["track"][: len(frigate["track"])] == frigate["track"]
    # each picture given to the station that asked it, and to no other
    for ship, (_key, ids) in seats.items():
        for pid in ids.values():
            for other, (other_key, _ids) in seats.items():
                where = other or None
                if other == ship:
                    pic = desk.picture("captain", pid, other_key, where)
                    assert (pic.hull, pic.station) == (hull_id[ship], "captain")
                    continue
                with pytest.raises(DeskError) as refused:
                    desk.picture("captain", pid, other_key, where)
                assert refused.value.status == 404
                assert refused.value.words == f"The game holds no picture '{pid}'."


def test_the_real_painter_draws_two_hulls_stations_with_no_page_open(tmp_path):
    """The server's own painter in the pre-installed Chromium, with no page of the game open,
    draws the frigate's captain's and a brig's captain's chart and ship's view in pilot water
    off Falmouth, the player's pencil on the chart. Each picture's own record (what the
    painter's page drew) names her hull and her ship, her centre by her own account, and no
    pencil mark; each is over the floors of spread and of ink that `test_pictures.py` holds a
    picture to. No byte of a picture is pinned. Skipped where Playwright, a browser for it or
    Pillow is missing."""
    sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
    pytest.importorskip("PIL.Image", reason="Pillow decodes the pictures")
    from freesail.ui.painter import Chromium
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    from tests.test_pictures import ROOT, must_be_a_picture

    sf = load_scenario(str(ROOT / "data/scenarios/lesson-falmouth.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(600)
    brig = _another_brig(w, "X", "49 57 N 5 02 W", "Falmouth")
    driver = Driver(w)
    sent: list[dict[str, Any]] = []
    driver.add_listener(lambda m: sent.append(dict(m)))
    app = create_app(driver, consent_records=_consent(tmp_path), saves_dir=tmp_path / "s")
    painter = app.state.painter
    assert isinstance(painter.canvas, Chromium)
    pw = sync_api.sync_playwright().start()
    try:
        browser, which = painter.canvas._launch(pw)
        if browser is None:
            pytest.skip(f"no browser for the painter here (tried {which})")
        browser.close()
    finally:
        pw.stop()
    try:
        with driver.lock:
            own = queries.reckoning_block(w)
        assert own is not None
        _pencil(app, {"lat": own["lat_deg"], "lon": own["lon_deg"]})
        hulls = {"": (w.own, w.own.id, w.ship.name), "X": (brig.crew, brig.id, "X")}
        centres: dict[str, dict[str, float]] = {}
        seats: dict[str, dict[str, str]] = {}
        for ship, (h, _hid, _name) in hulls.items():
            with driver.lock, w.as_hull(h):
                rk = queries.reckoning_block(w) or {}
            centres[ship] = {"lat": rk["lat_deg"], "lon": rk["lon_deg"]}
            seats[ship] = _seat_and_ask(desk=driver.desk, ship=ship)[1]
        assert centres[""] != centres["X"]
        for ship, (_h, hid, name) in hulls.items():
            for tool, pid in seats[ship].items():
                what = f"{name}'s {tool}"
                pic = painter.get(pid)
                record = painter.record(pid)
                assert pic is not None and record is not None, what
                assert (pic.hull, pic.station) == (hid, "captain"), what
                assert record["hull"] == hid and record["name"] == name, (what, record)
                assert record["marks"] == 0, (what, record)
                if tool == "chart":
                    got = record["centre"]
                    assert got == pytest.approx(centres[ship], abs=1e-9), (what, got)
                    assert record["span"] == "fitted to her track", (what, record)
                must_be_a_picture(pic.data, pic.width, pic.height, what)
        assert [m["text"] for m in w.chart_marks] == [PENCIL_WORDS]
        assert not [m for m in sent if m.get("type") == "picture"]
    finally:
        painter.close()
