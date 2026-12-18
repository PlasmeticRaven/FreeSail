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

The log's lines are not the view's payload and are not walked here: the report of this step
(`docs/design/Report-Package135.md`) names what the lookout's lines carry, for the lead.
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

import pytest
from own_page import PageClient

from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ui.server import Driver, create_app
from freesail.world.geo import format_position
from freesail.world.scenarios import begin, load_scenario, make_scenario_world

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
    "snapshot.boats[].place": "where her boat is: stowed, towed or away, in words",
    "snapshot.flags[].place": "where a flag flies on her, in words",
}

# The plane's: her run from the start, exempt, declared; the rest are words aboard her.
PLANE: dict[str, str] = {
    "snapshot.ship.x": "her run east from the start on the plane: exempt, the plane is no globe",
    "snapshot.ship.y": "her run north from the start on the plane: exempt, the plane is no globe",
    "snapshot.knowledge.place": "where the player's person stands aboard, in words",
    "snapshot.boats[].place": "where her boat is: stowed, towed or away, in words",
    "snapshot.flags[].place": "where a flag flies on her, in words",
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
    server's, which sends no true place (the tests above), and the sun's stand-in is held to her
    reckoning by value, a true place planted in the snapshot (tests/test_ship_gl.py,
    `test_a_true_place_planted_in_the_snapshot_does_not_move_the_sun`, step 1b)."""
    for name in ("shipgl.js", "app.js"):
        code = _code(CLIENT / name)
        found = re.findall(r"\bship\s*(?:\.\s*[xy]\b|\[\s*[\"'][xy][\"']\s*\])", code)
        assert found == [], name
    gl = _code(CLIENT / "shipgl.js")
    assert re.findall(r"\b(snapshot|reckoning|lat_deg|lon_deg)\b", gl) == []
