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

from freesail import units  # noqa: E402
from freesail.agents import consent  # noqa: E402
from freesail.agents.remote import DeskError  # noqa: E402
from freesail.api import queries  # noqa: E402
from freesail.ui.server import PICTURE_DEFAULT, Driver, create_app  # noqa: E402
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


# The chart's answer to a man in a boat (the lead's nudge 260): where it is kept, and nothing
# of a chart: no picture, no readings.
BOAT_CHART_WORDS = (
    "The chart is in the cabin and the gunroom, and at the binnacle on deck; you are in the boat. "
    "It is kept aboard, and none is drawn in a boat."
)


def _in_a_boat(going: bool) -> tuple[Any, Any, Any, Canvas]:
    """The brig's captain seated (a quiet model) and in a boat a minute after the order: his own
    boat going to the frigate, or, made her visitor at once (`movement.put_aboard`), her boat
    bringing him home (`come aboard`)."""
    from freesail.agents import pictures as P
    from freesail.agents import tools as T
    from freesail.agents.model import Reply
    from freesail.ui.painter import Painter
    from freesail.world import movement as M
    from tests.test_between_hulls import _run_until, _seat

    w, _b, hull = _brig_alongside()
    h = _seat(hull, lambda last, turns: Reply())
    captain = hull.people.captain
    canvas = Canvas(5, 4)
    P.set_painter(w, Painter(canvas))
    if going:
        w.run(60)  # the brig's lookout raises the frigate: her name is not had on his deck
        order = "send the boat to the frigate with the captain"
    else:
        M.put_aboard(w, captain, w.own)
        assert h.visiting
        order = "come aboard"
    T.call(h.world, h.station.name, "submit_order", {"text": order})
    _run_until(w, lambda: captain.where == "boat" and captain.hull is None, 0.5)
    assert h.visiting is not going
    return w, h, captain, canvas


@pytest.mark.parametrize("going", [True, False], ids=["going", "coming"])
def test_a_man_in_a_boat_is_handed_nothing_of_a_chart_and_no_instruments_figure(going):
    """The lead's nudge 260, item 3, in the fast tier: the brig's captain in his own boat going
    to the frigate, and in hers coming home. The chart is refused in words alone: where it is
    kept, and that none is drawn in a boat; no picture, no readings (on 38b0d626 the host's
    reckoning, heading and lookout came with it). The ship's view is the ship whose boat he is
    in, drawn as a man in her boat sees her: no readings beside it, and the painter told to
    leave the heel in degrees out of the caption."""
    from freesail.agents import pictures as P
    from freesail.agents import tools as T

    w, h, _captain, canvas = _in_a_boat(going)
    try:
        chart = T.call(h.world, h.station.name, "chart", {})
        assert chart == BOAT_CHART_WORDS, chart
        assert not canvas.asked
        view = T.call(h.world, h.station.name, "ship_view", {})
        assert "picture" in view and view["readings"] == {}, view
        (asked,) = canvas.asked
        assert asked["view"] == "ship" and asked.get("from_boat") is True
        assert asked["snapshot"]["ship"]["name"] == ("X" if going else w.ship.name)
    finally:
        P.set_painter(w, None)


def test_a_man_in_a_boat_sees_her_from_the_boat_where_a_game_draws_the_deck():
    """What is seen from the deck is a picture's default (the owner on carried fault 278), and he
    is on none: with no word more, or the orbit by name, she is seen from his boat as before, and a
    thing to look at is refused in words."""
    from freesail.agents import pictures as P
    from freesail.agents import tools as T
    from freesail.ui.painter import ORBIT, Painter

    w, h, _captain, canvas = _in_a_boat(True)
    P.set_painter(w, Painter(canvas, gl=True, orbit=ORBIT))
    try:
        for args in ({}, {"orbit": "yes"}):
            view = T.call(h.world, h.station.name, "ship_view", args)
            assert "picture" in view and view["readings"] == {}, view
            asked = canvas.asked[-1]
            assert asked.get("from_boat") is True and "aim" not in asked and "orbit" not in asked
        drawn = len(canvas.asked)
        told = T.call(h.world, h.station.name, "ship_view", {"focused_on": w.ship.name})
        assert told["words"].startswith("From the boat there is no deck to look from"), told
        assert len(canvas.asked) == drawn
    finally:
        P.set_painter(w, None)


def test_two_hulls_stations_each_drawn_her_own_and_refused_the_others(tmp_path):
    """The fast tier's guard (the lead's nudge 258, item 2): the frigate's captain and a
    brig's, each through the desk against the stand-in canvas, ask the chart and the ship's
    view. Every request is the asking hull's own (her id, her ship, her own reckoning), and
    each picture is given to the station that asked it and refused to the other in the words
    for one never made. The slow tests below hold three hulls, the pencil, the socket and the
    real browser."""
    w, b, hull = _brig_alongside()
    driver = Driver(w)
    canvas = Canvas(5, 4)
    create_app(driver, consent_records=_consent(tmp_path), saves_dir=tmp_path / "s", canvas=canvas)
    hulls = {"": (w.own, w.own.id, w.ship.name), "X": (hull, b.id, "X")}
    reckonings: dict[str, dict[str, Any]] = {}
    seats: dict[str, tuple[str, dict[str, str]]] = {}
    for ship, (h, _hid, _name) in hulls.items():
        with driver.lock, w.as_hull(h):
            reckonings[ship] = queries.reckoning_block(w) or {}
        seats[ship] = _seat_and_ask(driver.desk, ship)
    assert reckonings[""]["track"] != reckonings["X"]["track"]
    assert [(a["view"], a["hull"]) for a in canvas.asked] == [
        (view, hulls[ship][1]) for ship in hulls for view in ("chart", "ship")
    ]
    for a in canvas.asked:
        ship = "" if a["hull"] == w.own.id else "X"
        assert a["snapshot"]["ship"]["name"] == hulls[ship][2]
        got, want = a["snapshot"]["reckoning"], reckonings[ship]
        assert (got["lat_deg"], got["lon_deg"], got["track"]) == (
            want["lat_deg"],
            want["lon_deg"],
            want["track"],
        )
        if a["view"] == "ship":
            assert a["ship"]["name"] == hulls[ship][2]
    stamp = units.time_stamp(w.clock.ship_time)  # the clock has not moved since they were asked
    for ship, (_key, ids) in seats.items():
        for pid in ids.values():
            for other, (other_key, _ids) in seats.items():
                if other == ship:
                    pic = driver.desk.picture("captain", pid, other_key, other or None)
                    assert (pic.hull, pic.station) == (hulls[ship][1], "captain")
                    assert pic.stamp == stamp, (pic.stamp, stamp)  # stamped at its own tick
                    continue
                with pytest.raises(DeskError) as refused:
                    driver.desk.picture("captain", pid, other_key, other or None)
                assert refused.value.status == 404
                assert refused.value.words == f"The game holds no picture '{pid}'."


def test_the_painters_browser_is_closed_with_the_server_and_with_the_console(tmp_path, monkeypatch):
    """The lead's nudge 258, a should: the painter's browser stopped with what started it. The
    server's own (`create_app`) closes it when the server stops; the console's, made by
    `--agents-port`, when the console leaves (it never did)."""
    import io

    from fastapi.testclient import TestClient

    from freesail.core.world import Scenario, World
    from freesail.ui import console as C
    from freesail.ui import painter as painter_mod

    w = World(seed=7, scenario=Scenario(gustiness=0.0, variability=0.0))
    canvas = Canvas()
    app = create_app(
        Driver(w), consent_records=_consent(tmp_path), saves_dir=tmp_path / "s", canvas=canvas
    )
    with TestClient(app):
        assert canvas.closed == 0
    assert canvas.closed == 1
    # the console's: its agents' port and a script that quits at once
    made: list[Canvas] = []

    def stand_in(*_a: Any, **_k: Any) -> Canvas:
        made.append(Canvas())
        return made[-1]

    monkeypatch.setattr(painter_mod, "Chromium", stand_in)
    monkeypatch.setattr("sys.stdin", io.StringIO("quit\n"))
    started: list[Any] = []
    monkeypatch.setattr(
        C.Console, "serve_agents", lambda self, *a, **k: started.append(self) or _agents(self)
    )
    out = io.StringIO()
    monkeypatch.setattr("sys.stdout", out)
    assert C.main(["--agents-port", "1"]) == 0
    assert started and made and made[0].closed == 1


def _agents(console: Any) -> None:
    """The console's agents' painter, made as `serve_agents` makes it, with no server."""
    from freesail.agents import pictures
    from freesail.ui.painter import Painter

    console.painter = Painter()
    pictures.set_painter(console.world, console.painter)


@pytest.mark.parametrize("picture", ["plain", PICTURE_DEFAULT])
def test_each_hulls_station_painted_from_her_own_hull_and_given_its_own(tmp_path, picture):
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
        driver,
        consent_records=_consent(tmp_path),
        saves_dir=tmp_path / "s",
        canvas=canvas,
        picture=picture,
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
        view = next(a for a in mine if a["view"] == "ship")
        if picture == "plain":  # from off her starboard beam; else from her deck, looking that way
            assert view["facing"] == 90.0 and "aim" not in view
        else:
            assert (
                view["gl"]
                and view["aim"]["deck"]
                and view["aim"]["stand"]["place"] == "quarterdeck"
            )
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
        # from her boat (nudge 260): her caption with no heel in degrees; from her deck, with it
        from freesail.agents.pictures import SHIP, Seat

        stamp = units.time_stamp(w.clock.ship_time)
        captions = {}
        for afloat in (False, True):
            seat = Seat(brig.crew, brig.id, "captain", afloat)
            with driver.lock:
                pic = painter.paint_for(w, seat, SHIP, "90", stamp)
            assert not isinstance(pic, str), pic
            captions[afloat] = painter.record(pic.id)["caption"]
        assert captions[False].startswith("X  ·  viewed from the starboard beam  ·  heel ")
        assert captions[True] == "X  ·  viewed from the starboard beam", captions
    finally:
        painter.close()


def test_a_man_in_a_boat_is_drawn_no_chart_going_or_coming_and_sees_the_boats_own_ship():
    """The lead's nudges 258 and 260: the brig's captain, seated, rowed to the frigate in his own
    boat and home in hers. In a boat he is on neither ship: asked in either boat, the chart is
    refused in words alone, nothing of a chart and no readings, and none is drawn; the ship's
    view is of the ship whose boat he is in (the knowledge rule's "she is seen from the deck or
    the boat"), his own going and hers coming, with no instrument's figure. Aboard the frigate he
    is her visitor, and on her quarterdeck her chart is to hand. Before nudge 258 the way home
    drew him the frigate's chart and ship the whole way (his voice there found nobody while he
    was in her boat, so he was read on her quarterdeck), and the way out his own ship's chart."""
    from freesail.agents import pictures as P
    from freesail.agents import tools as T
    from freesail.ui.painter import Painter
    from tests.test_between_hulls import _run_until, _seat, _stages

    w, b, hull = _brig_alongside()
    stage, act = _stages()
    h = _seat(hull, act)
    captain = hull.people.captain
    canvas = Canvas(5, 4)
    P.set_painter(w, Painter(canvas))

    def asked(where: str) -> tuple[Any, Any, list[tuple[str, str]]]:
        n = len(canvas.asked)
        chart = T.call(h.world, h.station.name, "chart", {})
        view = T.call(h.world, h.station.name, "ship_view", {})
        drawn = [(a["view"], a["snapshot"]["ship"]["name"]) for a in canvas.asked[n:]]
        return chart, view, drawn

    try:
        _run_until(w, lambda: hull.dealings.boat.away, 0.5)  # out, in his own boat
        assert captain.where == "boat" and not h.visiting
        chart, view, drawn = asked("out")
        assert chart == BOAT_CHART_WORDS, chart
        assert "picture" in view and drawn == [("ship", "X")], (view, drawn)
        assert view["readings"] == {} and canvas.asked[-1].get("from_boat") is True
        _run_until(w, lambda: captain.hull == w.own.id, 1.0)  # aboard the frigate, her visitor
        chart, view, drawn = asked("aboard")
        assert drawn == [("chart", w.ship.name), ("ship", w.ship.name)], drawn
        # home in the frigate's boat
        _run_until(w, lambda: captain.hull is None and captain.where == "boat", 1.5)
        assert h.visiting
        chart, view, drawn = asked("home")
        assert chart == BOAT_CHART_WORDS, chart
        assert "picture" in view and drawn == [("ship", w.ship.name)], (view, drawn)
        assert view["readings"] == {} and canvas.asked[-1].get("from_boat") is True
    finally:
        P.set_painter(w, None)


# The painter's page as a stand-in (nudge 258, item 3, and the hardening): its own files, the
# real `painter.html` with its content policy, and a `painter.js` whose paint answers by the
# request's view: drawn at once, never resolved, a page whose thread is held past the tool's
# wait, or one that tries to reach outside its files.
STUB_PAINTER_JS = """
(function (root) {
  "use strict";
  var DOT = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mN"
    + "kYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==";
  function drawn(record) {
    return { png: DOT, width: 1, height: 1, record: record || {} };
  }
  function tried(url) {
    return fetch(url).then(function () { return "reached"; }, function () { return "refused"; });
  }
  root.FreeSailPainter = {
    ready: false,
    start: function () { root.FreeSailPainter.ready = true; },
    setChart: function () {},
    paint: function (req) {
      if (req.view === "hang") return new Promise(function () {});
      if (req.view === "loop") {
        // the page's thread held past the tool's wait (three seconds), then let go
        var end = Date.now() + 3000;
        while (Date.now() < end) {}
        return Promise.resolve(drawn({ view: "late" }));
      }
      if (req.view === "reach") {
        return Promise.all([tried("http://127.0.0.1:9/x"), tried("https://example.invalid/")])
          .then(function (got) { return drawn({ fetched: got }); });
      }
      return Promise.resolve(drawn({ view: req.view }));
    },
  };
})(window);
"""


def test_a_painters_page_that_never_answers_is_bounded_and_a_late_picture_costs_itself_alone(
    tmp_path, monkeypatch, capsys
):
    """The lead's nudge 258, item 3, in the pre-installed Chromium: a paint that never resolves
    is cut off by the page's own bound inside the tool's wait, in words that hand over nothing
    of the browser's own, and the browser draws the next; a page that does not return in time
    (its thread held) is refused after the tool's wait, a picture asked while it is still held is
    refused at once, never waiting its full time, and once it is let go the next is drawn: a late
    picture costs that picture alone (nudge 444). A page held past `HELD_S` is said to have
    stopped, to whoever asks and once on the server's window (nudge 446). Its page reaches
    nothing outside its own files (the hardening). Skipped where Playwright or a
    browser for it is missing."""
    import shutil
    import time

    pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
    from freesail.ui import painter as painter_mod

    client = tmp_path / "client"
    client.mkdir()
    for name in painter_mod.PAGE_FILES:
        if name != "painter.js":
            shutil.copy(painter_mod.CLIENT_DIR / name, client / name)
    (client / "painter.js").write_text(STUB_PAINTER_JS, encoding="utf-8")
    canvas = painter_mod.Chromium(client_dir=client)
    try:
        first = canvas.draw({"view": "ok"}, 5.0)
        if isinstance(first, str) and "could not be started" in first:
            pytest.skip(f"no browser for the painter here ({canvas.last_error[:120]})")
        assert isinstance(first, dict) and first["record"] == {"view": "ok"}, first
        # Each time below is a claim with a margin far past the machine's speed (carried fault
        # 139, the lead's nudge 268; measured and planted in docs/dev/TuningNotes.md).
        # never resolved: cut off by the page's bound (2.4 s of the tool's 3 s), inside the
        # tool's wait (the page's failure, not the late words), the browser free for the next
        t0 = time.monotonic()
        hung = canvas.draw({"view": "hang"}, 3.0)
        assert hung == "The painter could not draw it: its page failed to draw this picture"
        assert 2.3 <= time.monotonic() - t0 < 3.0 and "in time" in canvas.last_error
        assert isinstance(canvas.draw({"view": "ok"}, 5.0), dict)
        # reaching outside its files: refused, by its content policy or by its browser
        reach = canvas.draw({"view": "reach"}, 5.0)
        assert isinstance(reach, dict) and reach["record"]["fetched"] == ["refused", "refused"]
        # late: refused after the tool's whole wait (1 s), and not after the page's three seconds
        # (the late words, not the page's late picture), then at once while the page is held:
        # nothing more is handed to it, and the refusal comes in a quarter of a second
        t0 = time.monotonic()
        late = canvas.draw({"view": "loop"}, 1.0)
        assert late == painter_mod.LATE_WORDS.format(wait=1.0), late
        assert 0.9 < time.monotonic() - t0 < 3.0
        t0 = time.monotonic()
        assert canvas.draw({"view": "ok"}, 5.0) == painter_mod.BUSY_WORDS
        assert canvas._jobs.empty() and time.monotonic() - t0 < 0.25
        assert "stopped answering" not in capsys.readouterr().err
        # held past the time a browser is given: stopped, said to each and once on the window
        monkeypatch.setattr(painter_mod, "HELD_S", 0.5)
        for _ in range(2):
            assert canvas.draw({"view": "ok"}, 5.0) == painter_mod.STOPPED_WORDS
        assert capsys.readouterr().err.count("has stopped answering") == 1
        # let go: the next is drawn, its own and not the late one's, and so is the one after
        assert canvas._late is not None
        canvas._late.exception(timeout=30.0)
        for _ in range(2):
            after = canvas.draw({"view": "ok"}, 5.0)
            assert isinstance(after, dict) and after["record"] == {"view": "ok"}, after
    finally:
        canvas.close()


def test_the_new_views_first_picture_waits_as_the_browsers_start_does_and_no_later_one(tmp_path):
    """A browser that draws by software builds the view's programs as it first draws by them, so
    that on a loaded machine the first picture of a game was refused at ten seconds (package 135,
    the frigate's trial). It is waited for as the browser's start and the first chart are, once: a
    first picture that takes three seconds of a wait of one is drawn, and the second is late."""
    import shutil

    pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
    from freesail.ui import painter as painter_mod

    client = tmp_path / "client"
    client.mkdir()
    for name in painter_mod.PAGE_FILES:
        if name != "painter.js":
            shutil.copy(painter_mod.CLIENT_DIR / name, client / name)
    (client / "painter.js").write_text(STUB_PAINTER_JS, encoding="utf-8")
    canvas = painter_mod.Chromium(client_dir=client)
    try:
        plain = canvas.draw({"view": "ok"}, 5.0)
        if isinstance(plain, str) and "could not be started" in plain:
            pytest.skip(f"no browser for the painter here ({canvas.last_error[:120]})")
        first = canvas.draw({"view": "loop", "gl": True}, 1.0)
        assert isinstance(first, dict), first
        again = canvas.draw({"view": "loop", "gl": True}, 1.0)
        assert again == painter_mod.LATE_WORDS.format(wait=1.0)
    finally:
        canvas.close()


def test_the_new_views_picture_is_waited_for_longer_and_a_held_painter_reads_nothing(monkeypatch):
    """Nudge 446: the new view's picture of the ship is waited for ten seconds, the plain one and
    the chart five as before; and while the painter's page is held, a picture is refused before her
    snapshot is read, for the World's lock is held while it is."""
    from freesail.agents import pictures as P
    from freesail.api import queries
    from freesail.api.session import make_world
    from freesail.ui import painter as painter_mod

    w = make_world(7, "data/ships/brig.yaml")
    waited: list[tuple[str, float]] = []

    class Canvas:
        why = ""

        def held(self) -> str:
            return self.why

        def wants_chart(self, key: str) -> bool:
            return False

        def draw(self, request, wait_s):
            waited.append((request["view"], wait_s))
            return "not drawn"

    seat = P.Seat(None, "own", "captain")
    for gl, ship_wait in ((False, P.PAINT_WAIT_S), (True, P.PAINT_WAIT_GL_S)):
        waited.clear()
        p = painter_mod.Painter(canvas=Canvas(), gl=gl)
        for view in (P.SHIP, P.CHART):
            assert p.paint_for(w, seat, view, "", "now") == "not drawn", p.last_fault
        assert waited == [(P.SHIP, ship_wait), (P.CHART, P.PAINT_WAIT_S)]
    assert (P.PAINT_WAIT_S, P.PAINT_WAIT_GL_S) == (5.0, 10.0)

    def read(*_a, **_k):
        raise AssertionError("her snapshot was read for a picture that cannot be drawn")

    monkeypatch.setattr(queries, "snapshot", read)
    p.canvas.why = painter_mod.BUSY_WORDS
    waited.clear()
    for view in (P.SHIP, P.CHART):
        assert p.paint_for(w, seat, view, "", "now") == painter_mod.BUSY_WORDS
    assert waited == [] and p.last_fault == ""


def test_the_painters_page_asks_for_its_own_files_alone():
    """The hardening (nudge 258): its browser lets through the page's own files and refuses
    every other request, of the game's folder or not; the page says the same in its policy."""
    from freesail.ui import painter as painter_mod

    root = painter_mod.CLIENT_DIR
    for name in painter_mod.PAGE_FILES:
        assert (root / name).exists(), name
        assert painter_mod.page_file_asked((root / name).as_uri(), root), name
    for url in (
        (root / "index.html").as_uri(),
        (root / "app.js").as_uri(),
        (root.parent / "README.md").as_uri(),
        "http://127.0.0.1:8000/api/state",
        "https://example.invalid/",
        (root / "painter.html").as_uri().replace("painter.html", "../painter.html"),
    ):
        assert not painter_mod.page_file_asked(url, root), url
    page = (root / "painter.html").read_text(encoding="utf-8")
    assert "Content-Security-Policy" in page and "default-src 'none'" in page
    assert "connect-src 'none'" in page


def test_the_words_a_model_is_given_are_its_own_seat_s():
    """The lead's nudge 258, the words to a model: a span not known is refused with the chart
    fitted to her track, not "the view the page shows" (no page draws a seat's picture); and
    a seat aboard a hull sailing at far detail is told why her ship is not drawn in words for
    one aboard her, not the onlooker's "not seen closely enough"."""
    from freesail.agents import pictures as P
    from freesail.ui.painter import Painter
    from freesail.world import crews as K
    from tests.test_far_hail import hove_to_world

    with pytest.raises(ValueError) as refused:
        P.span_of("a mile")
    assert "fitted to her track" in str(refused.value) and "page" not in str(refused.value)
    w = hove_to_world()
    for words in (
        'ship: a merchant brig "Anna" of Britain at 49 45 N 5 30 W, bound for Falmouth',
        'ship "Anna": intent bound for Falmouth',
        'ship "Anna": order heave to for a watch',
    ):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(61)
    vessel, hull = K.station_world(w, "Anna")
    assert vessel.crew.shape == "far" and hull.own.awake is False
    canvas = Canvas()
    P.set_painter(w, Painter(canvas))
    try:
        said = P.paint(hull, P.SHIP, station="captain")
    finally:
        P.set_painter(w, None)
    assert said == (
        "She is not drawn: her hull sails at far detail, where her sails are kept by her plan "
        "and not as each is set; the readings say what she carries"
    )
    assert "closely enough" not in said and canvas.asked == []
