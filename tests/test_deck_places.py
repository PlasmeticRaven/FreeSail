"""Where a person stands to look from (package 135, the deck view's places; the lead's nudge 516).

- **One function says where he is** (`world.stands`): the player for the page, a model's station for
  its picture, and nobody where the ship is not seen from it.
- **A place she has not got is refused in words that name what she has:** no tops on the ships whose
  files give them none.
- **The masthead is the lookout's own place,** one height worked out in one place: what her file
  says is there to stand on, and the topmast head where it says nothing (carried fault 356).
- **The tops stand in the files** between their lower yards and their caps, on the twelve ships that
  have them.
- **The eye** (`ShipGL.placeEye`, run in Node on every ship as she sails under plain sail): on deck
  over the planks, within her side and clear of a boom; on the forecastle over her bows and before
  her masts; in a top on its platform; at the masthead at the lookout's height; aloft on the side
  that sees more, abaft a sail that is aback.
"""

from __future__ import annotations

import copy
import json
import math
import pickle
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from freesail import units
from freesail.agents.agent import LOOKOUT
from freesail.api import queries
from freesail.ship.graph import Ship
from freesail.ship.loader import load_ship, load_spec, ship_from_dict
from freesail.ship.schema import ShipFileError
from freesail.world import stands
from freesail.world.geo import Position, destination, horizon_nm
from freesail.world.lookout import height_of_eye, masthead, rig_head
from freesail.world.places import has_tops
from freesail.world.ships import Vessel, eye_height_m, rig_height_m
from tests.test_orders_places import world_at
from tests.test_rig_classing import _rig

SHIPS = Path(__file__).resolve().parents[1] / "data" / "ships"
CLIENT = Path(__file__).resolve().parents[1] / "client"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="Node is not installed")

FILES = sorted(p.stem for p in SHIPS.glob("*.yaml"))
# the twelve with tops, and on which masts
TOPS = {
    "bilander": ("fore", "main"),
    "brig": ("fore", "main"),
    "corvette-20": ("fore", "main", "mizzen"),
    "frigate-36": ("fore", "main", "mizzen"),
    "hermaphrodite-brig": ("fore",),
    "merchant-brig": ("fore", "main"),
    "privateer-schooner": ("fore",),
    "razee-44": ("fore", "main", "mizzen"),
    "seventy-four": ("fore", "main", "mizzen"),
    "sixty-four": ("fore", "main", "mizzen"),
    "three-decker": ("fore", "main", "mizzen"),
    "topsail-schooner": ("fore",),
}
# The head of each ship's rig above the water, to the last figure, and its mast: how tall she is
# seen from afar, and until carried fault 356 her lookout's eye too (76163b37)
RIG = {
    "bilander": (18.26, "main.mast"),
    "boat-barge-32": (2.12, ""),
    "boat-barge-34": (2.14, ""),
    "boat-cutter-18": (1.98, ""),
    "boat-cutter-23": (2.03, ""),
    "boat-cutter-25": (2.05, ""),
    "boat-cutter-27": (2.07, ""),
    "boat-cutter-28": (2.08, ""),
    "boat-cutter-30": (2.1, ""),
    "boat-jolly-boat-18": (1.93, ""),
    "boat-jolly-boat-20": (1.96, ""),
    "boat-jolly-boat-21": (1.98, ""),
    "boat-launch-18": (1.93, ""),
    "boat-launch-19": (1.94, ""),
    "boat-launch-20": (1.96, ""),
    "boat-launch-24": (2.03, ""),
    "boat-launch-25": (2.08, ""),
    "boat-launch-28": (2.1, ""),
    "boat-launch-31": (2.13, ""),
    "boat-launch-33": (2.19, ""),
    "boat-long-boat-20": (1.96, ""),
    "boat-long-boat-22": (2.0, ""),
    "boat-pinnace-28": (2.08, ""),
    "boat-pinnace-30": (2.1, ""),
    "boat-punt-12": (1.8199999999999998, ""),
    "boat-yawl-11": (1.8, ""),
    "boat-yawl-16": (1.88, ""),
    "boat-yawl-18": (1.93, ""),
    "brig": (24.1, "main.mast"),
    "coastguard-tartane": (17.29, "main.mast"),
    "corvette-20": (29.03, "main.mast"),
    "cutter": (22.6, "main.mast"),
    "frigate-36": (35.9, "main.mast"),
    "hermaphrodite-brig": (29.950000000000003, "main.mast"),
    "lugger": (24.9, "main.mast"),
    "merchant-brig": (24.1, "main.mast"),
    "merchant-xebec": (18.53, "main.mast"),
    "polacre": (29.490000000000002, "main.mast"),
    "polacre-of-war": (29.77, "main.mast"),
    "privateer-schooner": (29.0, "main.mast"),
    "razee-44": (38.690000000000005, "main.mast"),
    "seventy-four": (43.75999999999999, "main.mast"),
    "sixty-four": (40.22, "main.mast"),
    "smack": (14.85, "main.mast"),
    "tartane": (17.29, "main.mast"),
    "three-decker": (49.99, "main.mast"),
    "topsail-schooner": (29.0, "main.mast"),
    "xebec": (18.53, "main.mast"),
}
# The lookouts who stand somewhere else (docs/design/Table-Lookouts.md): the ten who came down to
# what a person can stand on, and the four who went up (the owner, V-g66 and V-g68)
MOVED = {
    "coastguard-tartane": (10.5, "main.mast"),
    "cutter": (18.65, "main.mast"),
    "hermaphrodite-brig": (26.24, "fore.mast"),
    "lugger": (19.8, "main.mast"),
    "merchant-xebec": (18.24, "main.mast"),
    "privateer-schooner": (19.68, "main.mast"),
    "smack": (12.5, "main.mast"),
    "tartane": (10.5, "main.mast"),
    "topsail-schooner": (19.68, "main.mast"),
    "xebec": (18.24, "main.mast"),
    # one mast up
    "razee-44": (46.44, "main.mast"),
    "seventy-four": (52.31, "main.mast"),
    "sixty-four": (47.97, "main.mast"),
    "three-decker": (59.54, "main.mast"),
}
HEIGHTS = RIG | MOVED
# the spar he stands on where it is not the main lower mast
WHERE = {"hermaphrodite-brig": "fore.topmast"} | dict.fromkeys(
    ("razee-44", "seventy-four", "sixty-four", "three-decker"), "main.topgallant_mast"
)


def _stand(w) -> dict | None:
    return queries.snapshot(w)["stand"]


def test_the_page_is_told_where_the_player_stands():
    w = world_at()
    assert _stand(w) == {"place": "quarterdeck"}
    assert w.submit("go aloft").text == "Captain Bowen went aloft into the tops."
    assert _stand(w) == {"place": "tops", "mast": "fore.mast"}
    assert w.submit("go below").kind != "order.rejected"
    # in the cabin, whose rooms are drawn (old: None, she was not seen from it: the trial's step 4)
    assert _stand(w) == {"place": "cabin"}
    w.submit("come on deck")
    assert _stand(w) == {"place": "quarterdeck"}


@needs_node
def test_in_his_boat_he_looks_out_from_her_stern_sheets_and_her_oars_are_seen_from_the_ship():
    """A manned boat has no quarterdeck nor forecastle: whatever his place is called, he looks out
    from her stern sheets, and says so. Left in her coxswain's charge she is a boat to the ship's
    deck, with her oars as an eye has them, and not the hours her men have pulled, nor any oars of
    a ship's."""
    from freesail.api import viewer_ships
    from freesail.ui import painter
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(str(SHIPS.parent / "scenarios" / "lesson-falmouth.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(600)
    w.submit("heave to")
    w.run(240)
    ship = w.own
    w.submit("go to the launch")
    w.run(30)
    for place in ("quarterdeck", "deck", "masthead"):
        stand = stands.served(w, stands.Stand("", place))
        assert stand == {"place": "stern sheets"}
        assert painter._from(stand) == "from her stern sheets"
    w.submit("out oars")
    w.submit("give way")
    w.run(5)
    number = w.own.ship.spec.oars.number
    seen = viewer_ships._awake_snap(w, w.own, 200.0, 3)
    assert seen["oars"] == {"number": number, "out": True, "manned": number, "stroke": 1.0}
    assert "oars" not in viewer_ships._awake_snap(w, ship, 200.0, 3)
    # as far as her lines are made out and no farther, by day or by night
    near = viewer_ships.LINES_M
    assert "oars" in viewer_ships._awake_snap(w, w.own, near, 3)
    assert "oars" not in viewer_ships._awake_snap(w, w.own, near + 1.0, 3)


def test_back_from_his_boat_he_looks_out_from_the_quarterdeck_again():
    """Carried fault 611: back aboard he was "on the quarterdeck" in the page's words, and the
    deck's view was from her forecastle, and so it stayed until he was ordered somewhere."""
    from freesail.world import knowledge
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(str(SHIPS.parent / "scenarios" / "lesson-falmouth.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(600)
    w.submit("heave to")
    w.run(240)
    ship, person = w.own, knowledge.players_person(w)
    assert stands.served(w, stands.players(w)) == {"place": "quarterdeck"}
    w.submit("go to the launch")
    w.run(30)
    assert w.own is not ship
    assert stands.served(w, stands.players(w)) == {"place": "stern sheets"}
    told = w.submit("come alongside")
    w.run(600)
    assert w.own is ship, told.text
    assert knowledge.senses_of(w, person).words() == "on the quarterdeck"
    assert stands.served(w, stands.players(w)) == {"place": "quarterdeck"}
    w.submit("go to the galley")  # the forecastle's view is had from the galley, as it was
    w.run(120)
    assert stands.served(w, stands.players(w)) == {"place": "deck"}


def test_a_top_goes_over_the_side_with_its_mast_and_the_eye_with_it():
    """The fore mast gone, the foremost top that stands is the main, in the stand, the words and the
    eye; with none standing nobody is aloft. Old (my own first form): an eye left in the air where
    the fore top was."""
    from freesail.ui.painter import _from
    from freesail.ui.server import ship_drawing

    w = world_at()
    w.submit("go aloft")
    seen = []
    for gone in ("", "fore.mast", "main.mast"):
        if gone:
            w.ship.spars[gone].wrecked = True
        d = {"graph": ship_drawing(w), "snap": queries.snapshot(w)}
        eye = _eyes([d | {"asked": [{"stand": _stand(w), "turn": 0.0}]}])[0]["eyes"][0]["at"]
        mast = next(s for s in d["graph"]["spars"] if s["id"] == _stand(w)["mast"])
        assert -2.0 < eye[0] - mast["x_m"] < 0.5, (gone, eye, mast["x_m"])  # abaft it, by its rake
        seen.append(_from(_stand(w)))
    assert seen == ["from her fore top", "from her main top", "from her mizzen top"]
    w.ship.spars["mizzen.mast"].wrecked = True
    assert _stand(w) == {"place": "quarterdeck"}


def test_a_station_with_nobody_bound_to_it_stands_at_its_own_place():
    w = world_at()
    where = stands.where(w, None, LOOKOUT)
    assert where.place == "masthead"
    assert stands.served(w, where) == {"place": "masthead", "eye_m": 35.9, "mast": "main.mast"}
    assert stands.served(w, stands.where(w, None, "captain")) == {"place": "quarterdeck"}
    # from every place the game has there is an eye, or the ship is not seen from it
    from freesail.world.knowledge import ALOFT, DECK, senses_of_place
    from freesail.world.places import PLACES

    for pid, place in PLACES.items():
        if place.aboard:
            sees = bool(senses_of_place(pid) & {DECK, ALOFT})
            assert (stands.served(w, stands.Stand("", pid)) is not None) == sees, pid


@pytest.mark.parametrize("ship", ["cutter", "smack", "xebec", "polacre", "lugger", "tartane"])
def test_a_ship_with_no_tops_refuses_them_and_says_what_she_has(ship):
    """Old: "went aloft into the tops" on every one of them."""
    w = world_at(ship=str(SHIPS / f"{ship}.yaml"))
    for words in ("go aloft", "go to the tops", "go into the tops"):
        said = w.submit(words)
        assert said.kind == "order.rejected", (words, said.text)
        assert f"The {w.ship.name} has no tops. On deck she has the quarterdeck" in said.text
        assert "her masthead is the lookout's" in said.text
    assert _stand(w) == {"place": "quarterdeck"}
    assert "the tops" not in w.submit("the places").text
    assert "the tops" not in w.submit("go to the moon").text
    assert "the tops" in world_at().submit("the places").text


def test_the_masthead_is_the_lookouts_place_and_her_rig_is_as_tall_as_it_was():
    """Old: one figure for both, the topmast head's; ten lookouts stood on a bare pole."""
    assert sorted(HEIGHTS) == FILES and len(MOVED) == 14
    for name, (eye, mast) in HEIGHTS.items():
        file = str(SHIPS / f"{name}.yaml")
        ship = load_ship(file)
        assert masthead(ship) == (eye, mast), name
        assert height_of_eye(ship) == eye == eye_height_m(file), name
        assert rig_head(ship) == RIG[name] and rig_height_m(file) == RIG[name][0], name
        assert [s.id for s in ship.spec.spars if s.lookout_m is not None] == (
            [] if name not in MOVED else [WHERE.get(name, "main.mast")]
        ), name


def test_he_is_a_mans_height_above_what_he_stands_on():
    """The four who went up are at the head of the topgallant mast, where the royal pole begins; the
    schooners' at the hounds of the main mast, over the gaff's jaws and under the cap."""
    for name in MOVED:
        spec = load_spec(SHIPS / f"{name}.yaml")
        spars = {s.id: s for s in spec.spars}
        at = next(s for s in spec.spars if s.lookout_m is not None)
        assert HEIGHTS[name][0] == pytest.approx(spec.hull.deck_height_m + at.lookout_m + 1.65)
        if at.cls == "topgallant_mast":
            up = sum(spars[f"main.{m}"].height_m for m in ("mast", "topmast", "topgallant_mast"))
            assert at.lookout_m == pytest.approx(up), name
        if "schooner" in name:
            assert spars["main.gaff"].height_m < at.lookout_m < spars["main.mast"].height_m


def test_the_masthead_goes_down_with_the_topmast():
    ship = Ship(load_spec(SHIPS / "frigate-36.yaml"))
    ship.spars["main.topmast"].sent_down = True
    eye, mast = masthead(ship)
    assert mast == "fore.mast" and 30.0 < eye < 35.9


def test_with_the_topgallant_masts_on_deck_the_seventy_fours_lookout_is_at_the_topmast_head():
    ship = Ship(load_spec(SHIPS / "seventy-four.yaml"))
    ship.spars["main.topgallant_mast"].sent_down = True
    assert masthead(ship) == RIG["seventy-four"]
    ship.spars["main.topgallant_mast"].sent_down = False
    ship.spars["main.topmast"].wrecked = True  # and all that stood on it
    assert masthead(ship)[1] == "fore.mast"
    # the cutter's is on her lower cap, and stays there when her topmast is struck
    cutter = Ship(load_spec(SHIPS / "cutter.yaml"))
    cutter.spars["main.topmast"].sent_down = True
    assert masthead(cutter) == HEIGHTS["cutter"] and rig_head(cutter)[0] < RIG["cutter"][0]


def test_the_games_own_ships_look_out_from_the_same_place_and_are_seen_as_far():
    """Another ship has a sail in sight as far as her own lookout's eye and its rig reach over
    the earth's curve: old, her topmast head, 1.3 miles nearer from the seventy-four and 2 miles
    farther from the schooner. How far off she herself is seen is as it was."""
    w = world_at()
    w.conditions = SimpleNamespace(visibility_nm=60.0)  # the curve alone, and no haze
    here = Position(49.0, -6.5)
    brig = Vessel("b", "B", "a brig", str(SHIPS / "brig.yaml"), "france", here)
    for name in ("seventy-four", "topsail-schooner"):
        v = Vessel("v", "V", name, str(SHIPS / f"{name}.yaml"), "britain", here)
        assert (v.eye_m, v.height_m) == (HEIGHTS[name][0], RIG[name][0])
        w.vessels.vessels[:] = [v, brig]
        reach = horizon_nm(HEIGHTS[name][0], RIG["brig"][0])
        assert abs(reach - horizon_nm(RIG[name][0], RIG["brig"][0])) > 1.2
        for off, seen in ((reach - 0.1, True), (reach + 0.1, False)):
            brig.position = destination(here, 0.0, off * units.NAUTICAL_MILE)
            got = [s["id"] for s in w.vessels.strangers_of(w, v, set())]
            assert ("b" in got) is seen, (name, off)
        v.height_override_m = 6.0  # a height a port or a scenario gives is both
        assert v.eye_m == v.height_m == 6.0


def test_a_ship_saved_before_her_file_named_his_place_keeps_the_topmast_head():
    ship = load_ship(SHIPS / "topsail-schooner.yaml")
    for s in ship.spec.spars:
        s.__dict__.pop("lookout_m")
    old = pickle.loads(pickle.dumps(ship))
    assert masthead(old) == RIG["topsail-schooner"]


@pytest.mark.parametrize(
    "part, height, message",
    [
        ("main.mast", "high", "lookout_m"),
        ("fore.yard", 5.0, "is a yard; only a mast takes 'lookout_m'"),
        ("main.mast", 23.0, "between 0 and 22 m above the deck"),
        ("main.mast", 0.0, "between 0 and 22 m above the deck"),
    ],
)
def test_a_lookouts_place_is_refused_in_words_where_he_cannot_stand(part, height, message):
    with pytest.raises(ShipFileError) as e:
        ship_from_dict(_rig(part, lookout_m=height), "bad.yaml")
    assert message in str(e.value)


def test_she_has_one_lookouts_place():
    doc = yaml.safe_load((SHIPS / "cutter.yaml").read_text(encoding="utf-8"))
    next(s for s in doc["spars"] if s["id"] == "main.topmast")["lookout_m"] = 18.0
    with pytest.raises(ShipFileError, match="the lookout has one place"):
        ship_from_dict(doc, "bad.yaml")


# -- the tops in the files ------------------------------------------------------------------


def test_the_tops_stand_between_their_yards_and_their_caps():
    assert {n: tuple(TOPS.get(n, ())) for n in FILES} == {
        n: tuple(s.id.split(".")[0] for s in load_spec(SHIPS / f"{n}.yaml").spars if s.top)
        for n in FILES
    }
    for name in TOPS:
        ship = load_ship(SHIPS / f"{name}.yaml")
        assert has_tops(ship)
        for s in ship.spec.spars:
            if s.top is None:
                continue
            topmast = next(t for t in ship.spec.spars if t.steps_on == s.id)
            yards = [
                y.height_m
                for y in ship.spec.spars
                if y.on == s.id and y.cls in ("yard", "gaff") and "boom" not in y.id
            ]
            # over the lower yard's slings, and the topmast heeled on it reaches past the cap
            assert 0.3 < s.top.height_m - max(yards) < 1.4, (name, s.id)
            assert 1.4 < s.height_m - s.top.height_m < 5.4, (name, s.id)
            # a third of the topmast from its heel on the top to its own cap, within what its
            # head adds: the whole length is the generator's (Steel 1794 vol. I, TOPS)
            up = s.height_m - s.top.height_m + topmast.height_m
            assert 0.95 * up <= 3 * s.top.breadth_m <= 1.25 * up, (name, s.id)
            assert s.top.length_m == pytest.approx(0.75 * s.top.breadth_m, abs=0.011)
            assert s.top.breadth_m < ship.hull.spec.beam_m / 2


@pytest.mark.parametrize(
    "part, top, message",
    [
        ("main.mast", {"height_m": 12.0}, "give its height_m above the deck"),
        ("main.mast", "yes", "has top = 'yes'"),
        ("fore.yard", {"height_m": 5.0, "breadth_m": 3.0, "length_m": 2.0}, "only a lower mast"),
        ("main.mast", {"height_m": 5.0, "breadth_m": 3.0, "length_m": 2.0}, "only a lower mast"),
    ],
)
def test_a_top_is_refused_in_words_where_it_cannot_stand(part, top, message):
    with pytest.raises(ShipFileError, match="top") as e:
        ship_from_dict(_rig(part, top=top), "bad.yaml")
    assert message in str(e.value)


def test_a_top_out_of_its_place_on_the_mast_is_refused():
    raw = yaml.safe_load((SHIPS / "frigate-36.yaml").read_text(encoding="utf-8"))
    for key, value, message in (
        ("height_m", 25.0, "below the mast's own head"),
        ("length_m", 9.0, "broader athwart than it is long"),
    ):
        doc = copy.deepcopy(raw)
        next(s for s in doc["spars"] if s["id"] == "fore.mast")["top"][key] = value
        with pytest.raises(ShipFileError) as e:
            ship_from_dict(doc, "bad.yaml")
        assert message in str(e.value)


def test_the_page_is_served_each_top_with_her_drawing():
    graph = queries.ship_graph(load_ship(SHIPS / "frigate-36.yaml"))
    tops = {s["id"]: s["top"] for s in graph["spars"] if "top" in s}
    assert tops["main.mast"] == {"height_m": 18.05, "breadth_m": 5.34, "length_m": 4.01}
    assert sorted(tops) == ["fore.mast", "main.mast", "mizzen.mast"]


# -- the eye ----------------------------------------------------------------------------------

EYES = """
const root = {}; global.window = root;
root.Units = require(process.argv[1] + "/units.js");
root.Projection = require(process.argv[1] + "/projection.js");
(0, eval)(require("fs").readFileSync(process.argv[1] + "/shipgl.js", "utf8"));
const P = root.Projection, G = root.ShipGL, out = [];
for (const d of JSON.parse(require("fs").readFileSync(0, "utf8"))) {
  const sk = P.buildSkeleton(d.graph, d.snap);
  const all = (is) => sk.figures.filter(is).map((f) => f.pts);
  out.push({
    booms: all((f) => f.kind === "spar" && f.cls === "boom"),
    tops: all((f) => f.kind === "top" && f.part === "platform"),
    eyes: d.asked.map((a) => G.placeEye(d.graph, sk, a.stand, a.turn, a.was || 0)),
  });
}
process.stdout.write(JSON.stringify(out));
"""


def _eyes(asked: list[dict]) -> list[dict]:
    """Each of `asked` ({graph, snap, asked: [{stand, turn, was}]}) with her eyes."""
    got = subprocess.run(
        [NODE, "-e", EYES, str(CLIENT)],
        input=json.dumps(asked, default=str),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert got.returncode == 0, got.stderr[-2000:]
    return json.loads(got.stdout)


@pytest.fixture(scope="module")
def sailing() -> dict[tuple[str, int], dict]:
    """Every ship under plain sail by order, trimmed by her own hands, the wind 60 and 135 degrees
    on the larboard side: {graph, snap}."""
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.ui.server import ship_drawing

    out = {}
    for name in FILES:
        if name.startswith("boat-"):
            continue
        for off in (60, 135):
            sc = Scenario(
                wind_from_deg=(90.0 - off) % 360.0,
                wind_speed_kn=13.0,
                gustiness=0.0,
                variability=0.0,
                start_time=datetime(1805, 6, 14, 11),
                ship_heading_deg=90.0,
                ship_speed_kn=3.0,
            )
            w = make_world(3, str(SHIPS / f"{name}.yaml"), sc)
            w.submit("set plain sail")
            w.run(500)
            w.submit("trim the sails")
            w.run(300)
            out[name, off] = {"graph": ship_drawing(w), "snap": queries.snapshot(w)}
    return out


def _segment_gap(p, a, b) -> float:
    u = [b[i] - a[i] for i in range(3)]
    t = sum((p[i] - a[i]) * u[i] for i in range(3)) / sum(v * v for v in u)
    t = min(1.0, max(0.0, t))
    return math.dist(p, [a[i] + t * u[i] for i in range(3)])


@needs_node
@pytest.mark.slow
def test_the_eye_stands_where_a_person_would_on_every_ship(sailing):
    """Old: one eye, on the quarterdeck's middle line, 0.08 m from the schooners' main boom."""
    ways = [math.radians(d) for d in range(0, 360, 45)]
    asked = []
    for (name, _), d in sailing.items():
        eye, mast = HEIGHTS[name]
        stand = [{"place": "quarterdeck"}, {"place": "deck"}]
        stand += [{"place": "tops"}] if name in TOPS else []
        stand += [{"place": "masthead", "eye_m": eye, "mast": mast}]
        asked.append(d | {"asked": [{"stand": s, "turn": t} for s in stand for t in ways]})
    beside = 0
    for (key, d), q, got in zip(sailing.items(), asked, _eyes(asked), strict=True):
        hull = d["graph"]["hull"]
        for a, e in zip(q["asked"], got["eyes"], strict=True):
            (x, y, z), place = e["at"], a["stand"]["place"]
            says = (key, place, round(math.degrees(a["turn"])), e)
            assert 0.0 <= e["cloth"] <= 1.0, says
            if place in ("quarterdeck", "deck"):
                assert abs(y) <= max(e["half"] - 0.59, 0.0), says  # within her side
                decks = hull["profile"]["decks_m"].values()
                planks = [_at(p, x) for p in decks if p[0][0] <= x <= p[-1][0]]
                assert 1.6 < z - max(planks) < 3.3, says  # a man's height, or stepped up
                for boom in got["booms"]:
                    assert _segment_gap(e["at"], *boom) > 0.9, says
                beside += y != 0.0
            if place == "quarterdeck":
                assert z - max(planks) == pytest.approx(1.65, abs=0.01), says
            if place == "deck":
                rail = max(r[1] for r in hull["profile"]["rail_m"] if r[0] >= x)
                assert z >= rail + 0.29 or z - max(planks) > 3.2, says  # over her bows
                masts = [s["x_m"] for s in d["graph"]["spars"] if s["class"] == "mast"]
                assert x >= max(masts), says  # before every mast, or beside the foremost
            if place == "tops":
                assert z - got["tops"][0][0][2] == pytest.approx(1.65, abs=0.01), says
                xs, ys = zip(*((p[0], p[1]) for p in got["tops"][0]), strict=True)
                # on it, or driven abaft it by a topsail aback, holding on
                assert min(xs) - 2.1 < x < max(xs) and min(ys) < y < max(ys), says
                assert abs(y) > 0.3 * (max(ys) - min(ys)), says  # at the rim
            if place == "masthead":
                assert z == a["stand"]["eye_m"], says
                assert abs(y) == 0.6, says
    assert beside >= 6 * 8  # the ships whose boom sweeps the quarterdeck, and more


def _at(points, x: float) -> float:
    for (x0, z0), (x1, z1) in zip(points, points[1:], strict=False):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / ((x1 - x0) or 1.0)
    return points[-1][1]


@needs_node
@pytest.mark.slow
def test_aloft_he_goes_to_the_side_that_sees_more(sailing):
    """The frigate, the wind 60 degrees on the larboard bow: her fore topsail is before the man in
    the top, braced round, so that he sees to larboard past it and nothing to starboard."""
    asked = [
        {"stand": {"place": "tops"}, "turn": math.radians(way), "was": was}
        for way, was in ((300, 0), (60, 0), (300, 1))
    ]
    left, right, went = _eyes([sailing["frigate-36", 60] | {"asked": asked}])[0]["eyes"]
    assert left["side"] == -1 and left["cloth"] < 0.2
    assert right["cloth"] > 0.8
    assert went["side"] == -1  # worth going over for


@needs_node
def test_aloft_he_stays_where_the_other_side_sees_no_more():
    """With no sail set neither side is better: he goes to the side he looks, and once there turns
    about without crossing to and fro."""
    from freesail.ui.server import ship_drawing

    w = world_at()
    bare = {"graph": ship_drawing(w), "snap": queries.snapshot(w)}
    for stand in ({"place": "tops"}, {"place": "masthead", "eye_m": 35.9, "mast": "main.mast"}):
        asked = [
            {"stand": stand, "turn": math.radians(way), "was": was}
            for way, was in ((60, 0), (300, 0), (300, 1), (60, -1))
        ]
        eyes = _eyes([bare | {"asked": asked}])[0]["eyes"]
        assert [e["side"] for e in eyes] == [1, -1, 1, -1]
        assert {e["cloth"] for e in eyes} == {0}


@needs_node
def test_he_does_not_stand_before_a_topsail_that_is_aback():
    """The frigate's yards square and the wind on the bow: her topsails lie back over the tops,
    and the man is abaft them (found by looking: my first figures were taken from before one)."""
    from test_ship_gl_depth import _sails_set

    d = _sails_set("frigate-36.yaml", True)
    ahead = {"stand": {"place": "tops"}, "turn": 0.0}
    got = _eyes([{"graph": d["graph"], "snap": d["snap"], "asked": [ahead]}])[0]
    eye, fore = got["eyes"][0], got["tops"][0]
    assert eye["cloth"] > 0.9
    assert eye["at"][0] < sum(p[0] for p in fore) / len(fore)


@needs_node
def test_he_steps_over_from_the_boom_and_not_to_and_fro():
    from test_ship_gl_depth import _sails_set

    d = _sails_set("topsail-schooner.yaml", True)
    asked = [{"stand": {"place": "quarterdeck"}, "turn": 0.0, "was": s} for s in (0, 1, -1)]
    got = _eyes([{"graph": d["graph"], "snap": d["snap"], "asked": asked}])[0]
    (a, b), (x, _, _) = got["booms"][-1], got["eyes"][0]["at"]
    at = a[1] + (x - a[0]) / (b[0] - a[0]) * (b[1] - a[1])
    sides = [e["side"] for e in got["eyes"]]
    if abs(at) < 0.3:  # near amidships: he keeps the side he is on
        assert sides[1:] == [1, -1]
    else:  # away from it, wherever he was
        assert sides == [-math.copysign(1, at)] * 3
    assert all(abs(e["at"][1]) == pytest.approx(1.3) for e in got["eyes"])


SAVES = Path(__file__).resolve().parent / "fixtures" / "saves"


@pytest.mark.parametrize(
    ("save", "masts"),
    [
        ("m5c-c-37d-officer-tick5400", ["fore.mast", "main.mast", "mizzen.mast"]),
        ("pre-100-step-2-letter-in-hand", ["fore.mast"]),
        ("m5c-cutter-tick34091", []),
    ],
)
def test_a_game_saved_before_the_tops_loads_with_the_tops_her_file_gives(save, masts):
    """A real game of an earlier build, taken up from its checkpoint: her masts were pickled with no
    top, and `go aloft` would have told a frigate's captain that she has none. The cutter, which
    has none in her file, is as she was."""
    from freesail.core import replay

    _, world = replay.read_checkpoint(SAVES / f"{save}.checkpoint")
    filed = load_ship(world.ship.spec.source).spec.spars
    tops = {s.id: s.top for s in world.ship.spec.spars if s.top is not None}
    assert list(tops) == masts
    assert tops == {s.id: s.top for s in filed if s.top is not None}
    assert has_tops(world.ship) == bool(masts)
