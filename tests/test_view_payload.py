"""Package 135, step 1: the view's payload states no place on the globe (the plan's §7, as
nudges 165, 168 and 169 have it).

The view draws what can truly be seen, where it truly lies, and is never served a stated
place: hers, her true run from the start, a thing's latitude and longitude, or an offset from
a point whose place the page holds. Three worlds are played through the page's own socket
and doors (`own_page.PageClient`), and every key of what they serve the view is walked: the
hello's ship and snapshot, the snapshot a tick sends, `/api/state` and `/api/ship`.

- On the sphere (the encounter), her reckoning is set a mile off her truth at the start, so
  that the account and the truth differ wherever the account is served. Each key bearing on
  a place is held to a declared reason (`SPHERE` below), and no number or words anywhere is
  her true latitude, longitude or run.
- On the plane, `ship.x` and `ship.y` are her run from the start, exempt and declared: the
  plane is no globe. The ground is asserted: a plane world carries no reckoning, no
  latitude or longitude anywhere, and no chart, so there is no point whose place the page
  holds.
- The observer's reckoning is the view's own true place by design (`view: true`), with no
  hull followed: declared, and asserted to be so.
- `/api/ship` is her parts and their sizes in her own frame: no place, and the same wherever
  she is.

The log is walked too (fault 93, the lead's nudge 189; package 135's step 2): in every form
it is sent to the page (the hello's log, each event's message on the socket, `/api/log`), and
every other message the socket carries, against the truth the test works itself, never by a
key's name. Off Falmouth the lookout has marks in sight from the first look; at each tick the
true bearing and distance of each mark in sight are worked from her true place and the mark's
own, and no number served is either, to the metre or to the tenth of a degree. A mark's line
is held to the readings' rule (package 37j), as its words say it: the truth stays the game's.
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

import pytest
from own_page import PageClient

from freesail.api import queries
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ui.server import Driver, create_app
from freesail.world.geo import Position, bearing_and_distance, format_position
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.signals import NOT_YET, Hoist, player_locker

ROOT = Path(__file__).resolve().parents[1]
CLIENT = ROOT / "client"
SCENARIOS = ROOT / "data" / "scenarios"
TICKS = 600  # ten minutes of her sailing before the page opens
TICK_ON = 60  # and a minute more, sent by the driver's door, for the snapshot it emits
SHIFT_NM = 1.0  # her reckoning set this far north-east of her truth at the start

# A key bears on a place when a word of its name says so (`heading`, `heel` and the ship's
# own frame are her own and no place); every key so named must be declared below for the
# world it is met in.
PLACE_WORD = re.compile(
    r"(^|_)(lat|lon|latitude|longitude|position|place|track|bearing|distance|estimate|run|"
    r"x|y|east|north|offset|where|ellipse)(_|$)"
)

# Her wake's road (package 135, the frigate's trial; `freesail/physics/her_wake.py`): metres through
# the water about herself, which has no place in it and nothing of the stream she is in
WAKE_RUN = "her way through the water, come round every 512 m: no place, no stream (asserted)"

# The sphere's keys bearing on a place, each with its reason. A path's list indices are
# written `[]`.
SPHERE: dict[str, str] = {
    "snapshot.reckoning.lat_deg": "the account: the master's latitude, never the truth",
    "snapshot.reckoning.lon_deg": "the account: the master's longitude, never the truth",
    "snapshot.reckoning.track[][]": "the account's track, as the master pricked it",
    "snapshot.reckoning.ellipse.major_bearing_deg": "the account's doubt, its axis",
    "snapshot.reckoning.ellipse.sigma_east_nm": "the account's doubt, east and west",
    "snapshot.reckoning.ellipse.sigma_north_nm": "the account's doubt, north and south",
    "snapshot.reckoning.ellipse.semi_major_nm": "the account's doubt, its greater half-axis",
    "snapshot.reckoning.ellipse.semi_minor_nm": "the account's doubt, its lesser half-axis",
    "snapshot.reckoning.run_since_noon_nm": "the log's run since noon by the account's speeds",
    "snapshot.reckoning.master.place": "where the master is aboard her, in words",
    "snapshot.ship.x": "None on the sphere (asserted)",
    "snapshot.ship.y": "None on the sphere (asserted)",
    "snapshot.lookout.items[].bearing_deg": "seen from her: a mark's to the point it is said by",
    "snapshot.lookout.items[].estimate_m": "seen from her: the eye's estimate, a fifth either way",
    "snapshot.lookout.items[].estimate": "seen from her: the eye's estimate in words",
    "snapshot.strangers.items[].bearing_deg": "seen from her: another sail's bearing, owed",
    "snapshot.strangers.items[].bearing": "seen from her: that bearing in words",
    "snapshot.strangers.items[].estimate_m": "seen from her: the eye's estimate of her distance",
    "snapshot.strangers.items[].estimate": "seen from her: the eye's estimate in words",
    "snapshot.knowledge.place": "where the player's person stands aboard, in words",
    "snapshot.stand.place": "which place of hers he looks from: the deck, the tops, by its id",
    "snapshot.boats[].place": "where her boat is: stowed, towed or away, in words",
    "snapshot.flags[].place": "where a flag flies on her, in words",
    "snapshot.sun.bearing_deg": "the sun seen from her: a whole degree, once a minute (asserted)",
    "snapshot.ships[].snap.flags[].place": "where a flag flies on a ship in sight, in words",
    "snapshot.ships[].snap.hoists[].place": "where a hoist flies on a ship in sight, in words",
    "snapshot.wake.run": WAKE_RUN,
}

# The plane's: her run from the start, exempt, declared; the rest are words aboard her.
PLANE: dict[str, str] = {
    "snapshot.ship.x": "her run east from the start on the plane: exempt, the plane is no globe",
    "snapshot.ship.y": "her run north from the start on the plane: exempt, the plane is no globe",
    "snapshot.knowledge.place": "where the player's person stands aboard, in words",
    "snapshot.stand.place": "which place of hers he looks from: the deck, the tops, by its id",
    "snapshot.boats[].place": "where her boat is: stowed, towed or away, in words",
    "snapshot.flags[].place": "where a flag flies on her, in words",
    "snapshot.sun.bearing_deg": "the sun seen from her: a whole degree, once a minute (asserted)",
    "snapshot.wake.run": WAKE_RUN,
}

# The observer's: the view's own true place by design, no hull followed.
OBSERVER: dict[str, str] = {
    "snapshot.reckoning.lat_deg": "the observer's view: its own place by design (view: true)",
    "snapshot.reckoning.lon_deg": "the observer's view: its own place by design (view: true)",
    "snapshot.reckoning.run_since_noon_nm": "the observer's view: no hull followed, no run",
    "snapshot.reckoning.ellipse": "None: the observer's view has no doubt (asserted)",
    "snapshot.ship.x": "None: no hull followed (asserted)",
    "snapshot.ship.y": "None: no hull followed (asserted)",
    "snapshot.lookout.items[].bearing_deg": "seen from the view: a mark's to the point",
    "snapshot.lookout.items[].estimate_m": "seen from the view: the eye's estimate",
    "snapshot.lookout.items[].estimate": "seen from the view: the eye's estimate in words",
    "snapshot.knowledge.place": "the observer's: everything, in words",
    "snapshot.stand.place": "the observer's eye: the quarterdeck of a ship followed, by its id",
    "snapshot.sun.bearing_deg": "the sun seen from her: a whole degree, once a minute (asserted)",
}

# The keys a world must show, so that the walk is not empty of what it holds to its reasons.
SPHERE_SHOWN = (
    "snapshot.reckoning.lat_deg",
    "snapshot.lookout.items[].bearing_deg",
    "snapshot.strangers.items[].bearing_deg",
)


def leaves(value: Any, path: str = "") -> list[tuple[str, Any]]:
    """Every leaf of a JSON value with its path, list indices written `[]`."""
    if isinstance(value, dict):
        return [
            leaf for k, v in value.items() for leaf in leaves(v, f"{path}.{k}" if path else str(k))
        ]
    if isinstance(value, list):
        return [leaf for v in value for leaf in leaves(v, path + "[]")]
    return [(path, value)]


def bears_on_a_place(path: str) -> bool:
    keys = re.findall(r"[^.\[\]]+", path)
    return any(PLACE_WORD.search(k) for k in keys[1:])


def served(world: Any) -> dict[str, Any]:
    """What the page serves the view, as the page asks for it: the hello's ship and snapshot,
    the snapshot a tick of the driver's door emits, `/api/state` and `/api/ship`."""
    driver = Driver(world)
    driver.hold()
    with PageClient(create_app(driver)) as client:
        with client.websocket_connect("/ws") as ws:
            hello = ws.receive_json()
            assert hello["type"] == "hello"
            r = client.post("/api/driver", json={"action": "tick", "value": TICK_ON})
            assert r.status_code == 200, r.text
            while True:
                m = ws.receive_json()
                if m["type"] == "snapshot":
                    ticked = m["snapshot"]
                    break
        state = client.get("/api/state").json()
        ship = client.get("/api/ship")
        chart = client.get("/api/chart")
    return {
        "hello_ship": hello["ship"],
        "hello": hello["snapshot"],
        "ticked": ticked,
        "state": state,
        "api_ship": ship.json() if ship.status_code == 200 else None,
        "api_ship_status": ship.status_code,
        "chart_status": chart.status_code,
    }


def snapshot_leaves(got: dict[str, Any]) -> list[tuple[str, Any]]:
    return [leaf for part in ("hello", "ticked", "state") for leaf in leaves(got[part], "snapshot")]


def undeclared(got: dict[str, Any], declared: dict[str, str]) -> list[str]:
    return sorted({p for p, _ in snapshot_leaves(got) if bears_on_a_place(p) and p not in declared})


# The ship drawing's keys that change as she is worked: her gear's states, no place.
GEAR = frozenset({"hauled", "state", "sheet_angle", "brace_angle"})


def moved(start: dict[str, Any], now: dict[str, Any]) -> list[tuple[str, Any]]:
    """The leaves of a drawing that differ from the drawing at the start, with their paths
    (the drawings are of one ship file, and their leaves pair one to one)."""
    a, b = leaves(start, "ship"), leaves(now, "ship")
    assert [p for p, _ in a] == [p for p, _ in b]
    return [(p, v) for (p, u), (_, v) in zip(a, b, strict=True) if u != v]


def scenario_world(name: str) -> Any:
    sf = load_scenario(SCENARIOS / f"{name}.yaml")
    world = make_scenario_world(sf)
    begin(world, sf)
    return world


def set_off(r: Any, nm: float) -> None:
    """Her account at the departure set `nm` miles north-east of her truth, as if the
    departure's fix had been so far out: the account, its track, its noon mark and the
    master's slate begun there, which the master's own working then carries on."""
    tick = r.track[-1][0]
    assert len(r.track) == 1 and r.noon_mark[0] == tick  # the departure, nothing worked yet
    d = nm / 60.0 / math.sqrt(2.0)
    r.lat_deg += d
    r.lon_deg += d / math.cos(math.radians(r.lat_deg))
    r.track = [(tick, r.lat_deg, r.lon_deg)]
    r.noon_mark = (tick, r.lat_deg, r.lon_deg)
    r.begin_slate(tick, "the departure")


@pytest.fixture(scope="module")
def sphere() -> dict[str, Any]:
    """The encounter, her reckoning set a mile north-east of her truth at the start and
    carried so by the master's own working for ten minutes; then the page opens."""
    world = scenario_world("encounter")
    set_off(world.navigation.reckoning, SHIFT_NM)
    with PageClient(create_app(Driver(world))) as client:
        drawn_at_the_start = client.get("/api/ship").json()
    world.run(TICKS)
    got = served(world)
    truth = world.position
    dyn = world.ship.dyn
    return {
        "world": world,
        "got": got,
        "lat": truth.lat_deg,
        "lon": truth.lon_deg,
        "run": (dyn.x, dyn.y),
        "truth": truth,
        "drawn_at_the_start": drawn_at_the_start,
    }


@pytest.fixture(scope="module")
def plane() -> tuple[Any, dict[str, Any]]:
    world = make_world(7, str(ROOT / "data/ships/frigate-36.yaml"), Scenario(wind_speed_kn=12.0))
    world.submit("set plain sail")
    world.run(TICKS)
    return world, served(world)


@pytest.fixture(scope="module")
def observer() -> tuple[Any, dict[str, Any]]:
    world = scenario_world("the-channel-observed")
    world.run(TICKS)
    return world, served(world)


LOG_TICKS = 300  # five minutes off Falmouth before the page opens, the first look among them
LIVE_TICKS = 60  # and a minute more, a tick at a time by the driver's door, the page open
ASKED = ("sightings", "lookout")  # the lookout asked at the order line: the answers sent back


def marks_in_sight(world: Any) -> list[tuple[float, float]]:
    """The true bearing (degrees) and distance (metres) of each mark the lookout has in sight,
    worked here from her true place and the mark's own: which marks are in sight is the game's,
    their bearing and distance this test's."""
    here = world.position
    out = []
    for s in world.lookout.sightings:
        f = s.feature
        if s.seen_as == "sail" or f.lat_deg is None or f.lon_deg is None:
            continue
        out.append(bearing_and_distance(here, Position(f.lat_deg, f.lon_deg)))
    return out


def told_truths(value: Any, truths: list[tuple[float, float]], where: str) -> list[str]:
    """Every number in `value` that is a mark's true distance to the metre or its true bearing
    to the tenth of a degree, with its path. A bearing to the point (eleven and a quarter
    degrees) is the lookout's own and allowed. A bearing is looked for as the record keeps it, a
    number written to a tenth: a count (the snapshot's tick, 336, met a bearing of 336.01) and
    a measure to many places (a sail's side, 0.76 rad, met one of 0.80) are not taken for one,
    since they meet the marks' bearings by chance."""
    found = []
    for path, v in leaves(value, where):
        found += told_by(path, v, truths)
    return found


def told_by(path: str, v: Any, truths: list[tuple[float, float]]) -> list[str]:
    """`told_truths` for one leaf."""
    found: list[str] = []
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return found
    tenth = isinstance(v, float) and abs(v * 10.0 - round(v * 10.0)) < 1e-6
    point = abs(v / 11.25 - round(v / 11.25)) < 1e-9
    for bearing, distance in truths:
        if distance >= 100.0 and abs(v - distance) <= 1.0:
            found.append(f"{path} = {v}: a mark's true distance, {distance:.1f} m")
        elif tenth and not point and abs(v - bearing) <= 0.051:
            found.append(f"{path} = {v}: a mark's true bearing, {bearing:.2f} degrees")
    return found


def told_by_tick(value: Any, truths: dict[int, list[Any]], path: str, tick: int) -> list[str]:
    """`told_truths` over a station's turns, each number judged against the truths of the tick
    of the nearest line or turn that holds it (a log line's, a sample's), else `tick`."""
    if isinstance(value, dict):
        if isinstance(value.get("tick"), int) and not isinstance(value.get("tick"), bool):
            tick = int(value["tick"])
        return [f for k, v in value.items() for f in told_by_tick(v, truths, f"{path}.{k}", tick)]
    if isinstance(value, list):
        return [f for v in value for f in told_by_tick(v, truths, path + "[]", tick)]
    return told_by(path, value, truths_near(truths, tick))


@pytest.fixture(scope="module")
def logged() -> dict[str, Any]:
    """Off Falmouth: five minutes sailed a tick at a time, the truth worked at each; the page
    opened, and a minute more ticked by the driver's door, a tick at a time, every message the
    socket carries kept; the lookout asked at the order line, each answer kept as the page is
    sent it; then `/api/log`, whole."""
    world = scenario_world("lesson-falmouth")
    truths: dict[int, list[tuple[float, float]]] = {world.clock.tick: marks_in_sight(world)}
    for _ in range(LOG_TICKS):
        world.run(1)
        truths[world.clock.tick] = marks_in_sight(world)
    driver = Driver(world)
    driver.hold()
    messages: list[tuple[int, Any]] = []
    with PageClient(create_app(driver)) as client:
        with client.websocket_connect("/ws") as ws:
            hello = ws.receive_json()
            assert hello["type"] == "hello"
            for _ in range(LIVE_TICKS):
                r = client.post("/api/driver", json={"action": "tick", "value": 1})
                assert r.status_code == 200, r.text
                truths[world.clock.tick] = marks_in_sight(world)
            answers = []
            for asked in ASKED:
                r = client.post("/api/order", json={"text": asked})
                assert r.status_code == 200, r.text
                answers.append(r.json())
            r = client.post("/api/driver", json={"action": "hold"})
            assert r.status_code == 200, r.text
            while True:
                m = ws.receive_json()
                messages.append((world.clock.tick, m))
                if m["type"] == "snapshot" and not m["snapshot"]["driver"]["running"]:
                    if m["snapshot"]["tick"] == world.clock.tick:
                        break
        api_log = client.get("/api/log", params={"limit": 5000}).json()
    return {
        "hello": hello,
        "messages": messages,
        "answers": answers,
        "api_log": api_log,
        "truths": truths,
    }


def truths_near(truths: dict[int, list[Any]], tick: int) -> list[tuple[float, float]]:
    """The truths of the tick a line was logged at and its neighbours (a line's tick is the
    clock's when it was said, inside the tick or at its end)."""
    return [t for k in (tick - 1, tick, tick + 1) for t in truths.get(k, [])]


def test_the_log_sent_to_the_page_holds_no_marks_true_distance_or_bearing(logged):
    """Fault 93: the log in every form it is sent to the page (the hello's, each event's message,
    `/api/log`, an order's answer), every message the socket carries, and the hello's snapshot
    and marks, hold no mark's true distance or bearing, which with the chart's place of the mark
    would be her place to metres. The hello's drawing of her hull is left out of the walk: it is
    her own frame's metres, which can meet a bearing by chance (her profile's 1.13 m did), and
    holds nothing of the world."""
    truths = logged["truths"]
    seen = [k for k, v in truths.items() if v]
    assert seen and min(seen) == 0, "the lookout has marks in sight from the first look"
    hello = logged["hello"]
    lines = [("hello.log", e) for e in hello["log"]] + [("api_log", e) for e in logged["api_log"]]
    lines += [("order", e) for e in logged["answers"]]
    sighted = [e for _, e in lines if str(e.get("kind", "")).startswith("lookout.")]
    assert len(sighted) >= 6, "the lookout's lines are sent"
    found = []
    for where, e in lines:
        found += told_truths(e, truths_near(truths, int(e["tick"])), f"{where}[{e['tick']}]")
    for tick, m in logged["messages"]:
        at = int(m["event"]["tick"]) if m.get("type") == "event" else tick
        found += told_truths(m, truths_near(truths, at), f"message[{m.get('type')}]")
    assert {"snapshot", "marks", "log", "ship"} <= set(hello)
    rest = {k: v for k, v in hello.items() if k not in ("log", "ship")}
    found += told_truths(rest, truths_near(truths, int(hello["snapshot"]["tick"])), "hello")
    assert found == []


def test_a_marks_line_as_sent_says_what_its_words_say(logged):
    """A mark's line as the page is sent it carries what the lookout judged and said: its
    words, its bearing relative to her head, the eye's estimate; never the truth's distance
    or its bearing to a tenth of a degree (the readings' rule, package 37j)."""
    sent = logged["hello"]["log"] + logged["api_log"]
    sent += [m["event"] for _, m in logged["messages"] if m.get("type") == "event"]
    marks = [
        e
        for e in sent
        if e["kind"] in ("lookout.sighting", "lookout.closing")
        and e["data"].get("seen_as") not in (None, "sail")
    ]
    assert len(marks) >= 6
    for e in marks:
        assert "distance_m" not in e["data"] and "bearing_deg" not in e["data"], e
        assert e["data"]["relative"] and e["data"]["estimate"], e


def test_the_sphere_serves_her_account_and_sights_and_never_her_place(sphere):
    got = sphere["got"]
    lat, lon = sphere["lat"], sphere["lon"]
    rk = got["ticked"]["reckoning"]
    # the account is served and stands off her truth, as it was set
    off_nm = math.hypot(
        (rk["lat_deg"] - lat) * 60.0, (rk["lon_deg"] - lon) * 60.0 * math.cos(math.radians(lat))
    )
    assert 0.5 < off_nm < 2.0, off_nm
    # every key bearing on a place is declared, and the declared table's keys are met
    assert undeclared(got, SPHERE) == []
    met = {p for p, _ in snapshot_leaves(got)}
    assert [p for p in SPHERE_SHOWN if p not in met] == []
    for snap in (got["hello"], got["ticked"], got["state"]):
        assert snap["ship"]["x"] is None and snap["ship"]["y"] is None
    # no number anywhere is her true latitude, longitude or run, nor words her true place
    lat_tol = 0.1 / 60.0  # a tenth of a mile
    run = [v for v in sphere["run"] if abs(v) > 100.0]
    assert run, sphere["run"]
    hers = {format_position(sphere["truth"]), format_position(sphere["truth"], seconds=True)}
    # the drawing's leaves that stayed as they were at the start while she sailed are no
    # place (the drawing's own test); those that moved are walked with the snapshots
    start = sphere["drawn_at_the_start"]
    drawn = moved(start, got["hello_ship"]) + moved(start, got["api_ship"])
    found = []
    for path, v in snapshot_leaves(got) + drawn:
        if isinstance(v, bool):
            continue
        if isinstance(v, (int, float)):
            if abs(v - lat) < lat_tol or abs(v - lon) < lat_tol:
                found.append((path, v, "her true latitude or longitude"))
            if any(abs(v - x) < 1.0 for x in run):
                found.append((path, v, "her true run from the start"))
        elif isinstance(v, str) and any(h in v for h in hers):
            found.append((path, v, "her true place in words"))
    assert found == []


# Where a sail's vessel id is served beside step 6's own keys: the finding brought early (hash
# C's report, "a sail's id served before her name is made out"), declared, not passed. The ships
# in sight (`snapshot.ships`) hold none.
SAIL_ID_SERVED = {
    "snapshot.strangers.items[].id": "the lookout's reading (packages 36 and 95): her vessel's id",
}


def test_the_ships_in_sight_are_served_by_their_own_keys_and_their_names_only_as_made_out(sphere):
    """Step 6: every string served of the ships in sight, and every string of the snapshots,
    held against each vessel's id and each name the deck has not made out; the ids found
    elsewhere are the declared finding's alone."""
    world, got = sphere["world"], sphere["got"]
    vessels = [v for v in world.vessels.vessels if v is not world.vessels.own]
    ships = [s for part in ("hello", "ticked", "state") for s in got[part]["ships"]]
    assert ships  # the encounter's sails in sight
    made_out = {i["name"] for i in got["ticked"]["strangers"]["items"] if i.get("name")}
    unseen = {v.name for v in vessels if v.name and v.name not in made_out}
    ids = {v.id for v in vessels}
    found = []
    for path, value in snapshot_leaves(got):
        if not isinstance(value, str):
            continue
        if path.startswith("snapshot.ships") and any(i in value for i in ids):
            found.append((path, value, "a vessel's id among the ships in sight"))
        elif value in ids and path not in SAIL_ID_SERVED:
            found.append((path, value, "a vessel's id"))
        if any(n in value for n in unseen):
            found.append((path, value, "a name not made out"))
    assert found == []
    for s in ships:
        assert s["key"].startswith("sail-") and s["key"] not in ids
        assert s.get("name") is None or s["name"] in made_out


def test_a_marks_sight_is_said_by_the_point_and_the_eyes_estimate(sphere):
    """A mark the lookout has in sight is served as the lookout says it: the bearing to the point
    (eleven and a quarter degrees), the distance by the eye, never the truth's
    metres, which with the chart's place of the mark would be her place."""
    items = [i for i in sphere["got"]["ticked"]["lookout"]["items"] if i.get("seen_as") != "sail"]
    assert items
    for item in items:
        assert "distance_m" not in item
        assert item["bearing_deg"] / 11.25 == pytest.approx(round(item["bearing_deg"] / 11.25))


def test_a_plane_world_carries_no_reckoning_so_her_run_is_no_place(plane):
    """The plane's exemption and its ground: `ship.x` and `ship.y` are her run from the
    start, and the plane is no globe: no reckoning, no latitude or longitude anywhere, no
    chart, so no point whose place the page holds."""
    world, got = plane
    assert world.position is None
    assert got["chart_status"] == 404
    for snap in (got["hello"], got["ticked"], got["state"]):
        assert snap["reckoning"] is None
        assert isinstance(snap["ship"]["x"], float) and isinstance(snap["ship"]["y"], float)
    assert got["state"]["ship"]["x"] == pytest.approx(world.ship.dyn.x)
    assert got["state"]["ship"]["y"] == pytest.approx(world.ship.dyn.y)
    assert undeclared(got, PLANE) == []
    walked = (
        snapshot_leaves(got) + leaves(got["hello_ship"], "ship") + leaves(got["api_ship"], "ship")
    )
    globe = [p for p, _ in walked if re.search(r"(^|[._])(lat|lon)(_|$)", p)]
    assert globe == []


def test_her_wake_is_of_the_water_about_her_and_tells_no_run_from_the_start(sphere, plane):
    """The ground `wake.run` is declared on: it and `at` come round within the lengths the foam's
    patterns do, and a ship three of those lengths farther on is served the very same; and a point
    of her road lies no farther from her than the road is kept."""
    from freesail.physics import her_wake
    from freesail.physics.her_wake import POINT_M, ROAD_M, RUN_M, STILL_M

    for world, got in ((sphere["world"], sphere["got"]), plane):
        road = her_wake._KEPT[world.ship]
        now = her_wake.served(world.ship, road["tick"])
        road["run"] += 3 * RUN_M
        assert her_wake.served(world.ship, road["tick"]) == now != {}
        road["run"] -= 3 * RUN_M
        for snap in (got["hello"], got["ticked"], got["state"]):
            wake = snap["wake"]
            assert set(wake) == {"run", "at", "road"}
            assert 0.0 <= wake["run"] < RUN_M
            assert all(0.0 <= v < STILL_M for v in wake["at"])
            farthest = max(math.hypot(north, east) for _, north, east, _ in wake["road"])
            assert 0.0 < farthest < ROAD_M + 3 * POINT_M


def test_the_observer_serves_its_own_view_by_design_and_no_hull(observer):
    world, got = observer
    assert got["api_ship_status"] == 404
    assert undeclared(got, OBSERVER) == []
    for snap in (got["hello"], got["ticked"], got["state"]):
        assert snap.get("observer") is True
        assert snap["reckoning"]["view"] is True
        assert snap["reckoning"]["ellipse"] is None
        assert snap["ship"]["x"] is None and snap["ship"]["y"] is None


def test_the_ship_drawing_is_her_parts_in_her_own_frame_and_no_place(sphere):
    """`/api/ship` is her parts, their sizes and places in her own frame, and her gear's
    states (a sail set or furled, a yard braced): no key names the globe, and eleven
    minutes' sailing on every leaf but her gear's states is as it was at the start, so none
    is a place of hers."""
    got = sphere["got"]
    assert got["api_ship"] is not None
    keys = {k for p, _ in leaves(got["api_ship"]) for k in re.findall(r"[^.\[\]]+", p)}
    globe = sorted(k for k in keys if re.search(r"(^|_)(lat|lon|position|track|bearing)", k))
    assert globe == []
    start = sphere["drawn_at_the_start"]
    assert len(leaves(start)) > 1000
    for drawing in (got["hello_ship"], got["api_ship"]):
        changed = {re.findall(r"[^.\[\]]+", p)[-1] for p, _ in moved(start, drawing)}
        assert changed and changed <= GEAR, changed


def _code(path: Path) -> str:
    """A script's code without its comments."""
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(?<![:\"'])//[^\n]*", "", text)


def test_the_webgl_view_reads_neither_ship_x_nor_ship_y():
    """The view is drawn about her (nudge 168): neither the WebGL renderer nor the page names
    her run from the start. A search of the words only, a tripwire: the true guard is the
    server's, which sends no true place (the tests above), and the sun drawn is held to the sun
    served by value, a true place planted in the snapshot (tests/test_ship_gl.py,
    `test_the_sun_drawn_is_the_sun_served_and_no_true_place_moves_it`)."""
    for name in ("shipgl.js", "app.js"):
        code = _code(CLIENT / name)
        found = re.findall(r"\bship\s*(?:\.\s*[xy]\b|\[\s*[\"'][xy][\"']\s*\])", code)
        assert found == [], name
    gl = _code(CLIENT / "shipgl.js")
    assert re.findall(r"\b(snapshot|reckoning|lat_deg|lon_deg)\b", gl) == []


# the keys that would tell of the sun beyond its bearing and altitude (the plan's step 3, "The
# sun"): a clock time of its rising or setting, its passage, an hour angle (an "angle" alone is
# a sail's or a brace's, and served)
SUN_WORD = re.compile(r"(^|_)(sun|sunrise|sunset|transit|meridian|lha|gha|hour_angle)(_|$)")


def test_the_sun_is_served_as_a_bearing_and_an_altitude_and_nothing_else(sphere, plane, observer):
    """Package 135, step 3 (the lead's ruling, nudge 237): the sun in her sky is served as its
    true bearing from her to a whole degree and its altitude to a tenth, and nothing else of the
    sun: no clock time of its rising or setting, no passage, no hour angle."""
    for got in (sphere["got"], plane[1], observer[1]):
        for snap in (got["hello"], got["ticked"], got["state"]):
            sun = snap["sun"]
            assert set(sun) == {"bearing_deg", "altitude_deg"}
            assert isinstance(sun["bearing_deg"], int) and 0 <= sun["bearing_deg"] < 360
            alt = sun["altitude_deg"]
            assert isinstance(alt, float) and -90.0 <= alt <= 90.0
            assert alt * 10.0 == pytest.approx(round(alt * 10.0), abs=1e-9)
        keys = {k for p, _ in snapshot_leaves(got) for k in re.findall(r"[^.\[\]]+", p)}
        assert sorted(k for k in keys if SUN_WORD.search(k)) == ["sun"]


def test_the_sun_served_holds_through_its_minute_and_moves_only_on_the_minute():
    """The served sun is worked on the tick its minute begins and held through the minute (the
    lead's ruling, nudge 237: "once a game minute, on the minute"), so that the tick it turns
    over says only the minute: stepped a second at a time through three minutes of a forenoon,
    it changes only on a tick whose clock reads a whole minute, it changes, and on each such
    tick it is the sun worked then from her place."""
    world = scenario_world("encounter")
    seen = []
    for _ in range(3 * 60 + 1):
        world.run(1)
        sun = queries.snapshot(world)["sun"]
        now = world.clock.ship_time
        if now.second == 0:
            b, a = world.sun.served(now, world.ship_x)
            assert sun == {"bearing_deg": b, "altitude_deg": a}
        seen.append((now, sun))
    turns = [t for (_, a), (t, b) in zip(seen, seen[1:], strict=False) if a != b]
    assert turns and all(t.second == 0 for t in turns), turns
    for t, sun in seen:
        assert all(s == sun for u, s in seen if u.replace(second=0) == t.replace(second=0))


def test_her_lights_and_night_signals_are_served_as_her_lockers_words():
    """Package 135, step 3 (the lead's ruling 4): her lights and her night signals are served
    beside her flags, as her locker holds them, in place of the pilot's route: her lights the
    order's words, and each night signal flying its words, its book and meaning (her own) and
    two ticks, with no place; one not yet run up, or hauled down, is not served."""
    world = scenario_world("encounter")
    snap = queries.snapshot(world)
    assert snap["lights"] == "none" and snap["night_signals"] == []
    world.submit("hoist the lights")
    world.run(60)
    assert queries.snapshot(world)["lights"] == "stern lantern"
    tick = world.clock.tick
    flying = player_locker(world).flying
    shown = "two lights at the mizzen peak"
    up = Hoist(
        book="night", meaning="to tack", by="the ship", since=tick, breaks_out=tick, shown=shown
    )
    yet = Hoist(
        book="night", meaning="to wear", by="the ship", since=tick, breaks_out=NOT_YET, shown=shown
    )
    down = Hoist(
        book="night", meaning="to anchor", by="the ship", since=tick, breaks_out=tick, shown=shown
    )
    down.down = tick
    flying += [up, yet, down]
    served = queries.snapshot(world)["night_signals"]
    assert served == [
        {
            "key": up.key,
            "book": "night",
            "shown": shown,
            "meaning": "to tack",
            "since": tick,
            "breaks_out": tick,
        }
    ]
    assert not [p for p, _ in leaves(served, "night_signals") if bears_on_a_place(p)]


def test_her_rounds_are_served_as_her_batterys_with_no_place():
    """Package 135, step 4 (the lead's ruling 4): her rounds of the last half minute are served
    as the battery keeps them, each its gun, its tick, its moment within the tick and whether it
    was a signal's, with each gun's last fired tick beside its state, and no place: a signal's
    guns fired by the game at their moments, read from its words."""
    world = scenario_world("encounter")
    snap = queries.snapshot(world)
    assert snap["rounds"] == [] and not [g for g in snap["guns"] if "last_fired_tick" in g]
    # a signal's gun is fired only from a gun cast loose and empty (the lead's nudge 288)
    for g in world.ship.guns.values():
        g.cast_loose, g.loaded = True, None
    tick = world.clock.tick
    up = Hoist(
        book="night",
        meaning="to tack",
        by="the ship",
        since=tick,
        breaks_out=tick + 1,
        shown="two guns and two lights abreast",
    )
    player_locker(world).flying.append(up)
    world.run(10)
    snap = queries.snapshot(world)
    served = snap["rounds"]
    assert [(r["tick"], r["moment"], r["signal"]) for r in served] == [
        (tick + 1, 0.0, True),
        (tick + 1 + 5, 0.0, True),
    ]
    assert all(set(r) == {"gun", "tick", "moment", "signal"} for r in served)
    fired = {g["id"]: g["last_fired_tick"] for g in snap["guns"] if "last_fired_tick" in g}
    assert fired == {r["gun"]: r["tick"] for r in served}
    assert not [p for p, _ in leaves(served, "rounds") if bears_on_a_place(p)]


WEIGHTS = "made-up-model-Q4, for the payload's station"


def test_a_seated_stations_lines_hold_no_marks_true_distance_or_bearing(tmp_path):
    """Fault 93 for a seated model: a captain's station through the agent API's desk
    (`remote.Desk`, the routes' half) off Falmouth, the clock ticked a tick at a time by the
    driver's door for five minutes; its turns from the first (its brief, each sample's lines)
    and the log read by its own tool (`read_log`) hold no mark's true distance or bearing.
    A station's line is its words alone (`tools.log_line`: the tick, the stamp, the severity,
    the kind and the text; the data never), so this held before the step as after it: the
    answer to the lead's question, whether a station's lines carried the truth (nudge 226)."""
    from freesail.agents import consent
    from freesail.agents.tools import READ_LOG_MAX

    world = scenario_world("lesson-falmouth")
    driver = Driver(world)
    driver.hold()
    records = tmp_path / "consent"
    consent.Record(
        WEIGHTS,
        "a test runtime",
        "2026-12-11",
        consent.YES,
        answer="Yes.",
        drill=consent.DRILL_PASSED,
    ).write(records)
    create_app(driver, consent_records=records, saves_dir=tmp_path / "s")
    desk = driver.desk
    seat = desk.station("captain", {"model_name": WEIGHTS, "door": "api"})
    assert seat["phase"] == "station", seat
    truths: dict[int, list[tuple[float, float]]] = {world.clock.tick: marks_in_sight(world)}
    for _ in range(LOG_TICKS):
        driver.tick(1)
        truths[world.clock.tick] = marks_in_sight(world)
    assert [k for k, v in truths.items() if v], "the lookout has marks in sight"
    call = {"name": "read_log", "args": {"since_tick": 0, "count": READ_LOG_MAX}}
    answer = desk.reply("captain", {"text": "The log.", "calls": [call], "key": seat["key"]})
    turns = desk.turns("captain", 0, 0.0, key=seat["key"])
    read = [
        r["result"]
        for t in answer["turns"]
        if t["role"] == "data"
        for r in t["content"].get("tool_results", [])
        if r["name"] == "read_log"
    ]
    assert read and "lines" in read[0], answer
    sighted = [ln for ln in read[0]["lines"] if str(ln["kind"]).startswith("lookout.")]
    assert len(sighted) >= 6, "the lookout's lines are read"
    assert all(set(ln) <= {"tick", "stamp", "severity", "kind", "text", "by"} for ln in sighted)
    found = told_by_tick(answer, truths, "answer", world.clock.tick)
    found += told_by_tick(turns, truths, "turns", world.clock.tick)
    assert found == []


def test_a_settings_file_with_its_view_left_empty_still_brings_the_harbour_up(
    tmp_path, monkeypatch
):
    """The A2 reader's nudge 283: a settings file with `view:` left empty broke the harbour, its
    state, settings and view routes failing on an error of the code. Now each comes up: the
    harbour's state and its settings say what is wrong with the file in words, and the page is
    served the view's table as every part on."""
    from freesail import settings as S
    from freesail.core.world import World

    path = tmp_path / "player" / "settings.yaml"
    path.parent.mkdir(parents=True)
    path.write_text("game:\n  pace: rule\nview:\n", encoding="utf-8")
    monkeypatch.setenv("FREESAIL_SETTINGS", str(path))
    with PageClient(create_app(Driver(World(seed=1805, scenario=Scenario())))) as client:
        got = {r: client.get(f"/api/harbour/{r}") for r in ("state", "settings", "view")}
    assert {r: g.status_code for r, g in got.items()} == dict.fromkeys(got, 200)
    words = (
        "'view' in the settings is a table, each of its fields on a line of its own under it; "
        "it was left empty."
    )
    assert got["state"].json()["settings"]["error"] == words
    assert got["settings"].json()["error"] == words
    assert got["view"].json() == {"parts": dict.fromkeys(S.VIEW_PARTS, True), "hull_light": "flat"}


def test_the_harbours_view_table_names_each_part_on_or_off_and_no_place(tmp_path, monkeypatch):
    """Package 135, step 3b: the route the page reads when it opens (`GET /api/harbour/view`),
    by value. Its fields are each part's name, on or off, and the hull's light in its word: no
    place, no path and no other setting of the file (the lead's nudge 208, the second
    condition), though the file names places."""
    import json

    from freesail import settings as S
    from freesail.core.world import World

    path = tmp_path / "player" / "settings.yaml"
    S.save_settings(
        {
            "view": {"smoke": False, "hull_light": "smooth"},
            "places": {"saves": str(tmp_path / "the-saves")},
        },
        path,
    )
    monkeypatch.setenv("FREESAIL_SETTINGS", str(path))
    with PageClient(create_app(Driver(World(seed=1805, scenario=Scenario())))) as client:
        got = client.get("/api/harbour/view").json()
    assert got == {
        "parts": {**dict.fromkeys(S.VIEW_PARTS, True), "smoke": False},
        "hull_light": "smooth",
    }
    served = json.dumps(got)
    assert str(tmp_path) not in served and "/" not in served and "\\" not in served
    assert set(got) == {"parts", "hull_light"}


def test_the_coast_route_serves_metres_from_her_and_nothing_of_the_globe():
    """Package 135, step 7: the coast the page reads (`GET /api/coast`), by value through the
    game's own app off Cartagena: the rings' metres, counts and arrays and the tick, nothing
    else (each ring's middle from her in whole metres, within half a cell of the ring beyond:
    her place in one cell of an unnamed grid); no latitude or longitude, no degree, no name or
    id of the chart's features. On the endless plane there is no coast to serve."""
    import json

    from freesail.api import viewer_coast

    scenario = Scenario(
        wind_speed_kn=12.0,
        region="mediterranean-west",
        position={"lat_deg": 37.572, "lon_deg": -0.982},
    )
    world = make_world(7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), scenario)
    with PageClient(create_app(Driver(world))) as client:
        got = client.get("/api/coast")
    assert got.status_code == 200
    served = got.json()
    assert served == viewer_coast.coast_view(world)
    # and the marks in sight, as solids with no name (package 155; tests/test_marks_in_sight.py)
    assert set(served) == {"tick", "rings", "marks"} and served["rings"]
    for ring in served["rings"]:
        assert set(ring) == {"half_m", "cell_m", "mid_m", "n", "kinds", "heights_dm"}
        cells = [r[1] for r in viewer_coast.RINGS]
        beyond = cells[min(cells.index(ring["cell_m"]) + 1, len(cells) - 1)]
        assert len(ring["mid_m"]) == 2
        assert all(isinstance(m, int) and abs(m) <= beyond / 2 for m in ring["mid_m"])
    text = json.dumps(served)
    assert not re.search(r'"(lat|lon|deg|box|south|north|west|east|name|id)', text)
    for f in world.chart.features.values():
        assert f'"{f.id}"' not in text
    plane = make_world(7, str(ROOT / "data" / "ships" / "frigate-36.yaml"), Scenario())
    with PageClient(create_app(Driver(plane))) as client:
        assert client.get("/api/coast").status_code == 404
