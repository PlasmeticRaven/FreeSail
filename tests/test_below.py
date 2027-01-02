"""Her gunroom, her galley and her sick berth (package 135, the frigate's trial, step 4, part B;
docs/design/Plan-Package135-Frigate.md; `client/below.js`, `ShipGL`'s `roomsOf`).

- **Her file** gives them (`gunroom_m`, `galley_m`), with their sources; one
  that could not be is refused in words, and a ship saved before them has them from her file.
- **What is in them** lies within her, and where her sheets have it: four cabins a side of the
  gunroom with a door to each, and under the forecastle the stove between the guns.
- **A person** goes into every cabin by its door and into the sick berth by its way in, and through
  no wall, canvas, gun or stove; he stoops under the beams, and lower under the tiller.
- **The light** is the ladderway's and the lamps' in the gunroom, the waist's and the fire's
  forward; cleared for action the fire is out and the sick berth is struck.
- **The page** is told where he is: `go to the gunroom`, `go to the galley`, `go to the sick berth`
  put the eye there. Aboard any other ship it is as it was.
- **A model's picture** from her rooms (the lead's nudge 1091) is what a player has there, by four
  lines and no new sentence; the glass, and a thing looked at, by a window or an open port alone; of
  the ships in sight those it shows and no others, and no reading of the deck's with it. Aboard a
  ship with no rooms to draw `ship_view` from below says what it said, to the letter.
- **The drawing:** from the gunroom nothing outside it is seen or drawn; what is under the
  forecastle is seen from the deck, by anyone, and by night its fire.
"""

from __future__ import annotations

import json
import math
from datetime import datetime
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import yaml
from test_inside import _guns
from test_rigging import FRIGATE, _node, needs_node
from test_rooms import look  # noqa: F401 - the fixture that draws her from a place aboard
from test_ship_gl_depth import CLIENT, SHIPS, _sails_set

from freesail.core import replay
from freesail.ship.loader import load_ship, load_spec, ship_from_dict
from freesail.ship.schema import DRAWN_WITHIN, GALLEY_KEYS, GUNROOM_KEYS, ShipFileError

HEADER = """
  const I = require(d.inside), sk = P.buildSkeleton(d.graph, d.snap);
  const o = I.opened(d.graph, sk, !!d.cleared), by = {};
  (o.spaces || []).forEach(s => by[s.id] = s);
  const G = by.gunroom, F = by.forecastle, at = p => p.map(v => +v.toFixed(2));
"""


def _below(tmp_path, body: str, guns: str = "secured", **extra) -> Any:
    return _node(tmp_path, {**_guns(_sails_set(FRIGATE, True), guns), **extra}, HEADER + body)


# -- her file ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "name, keys, sheets",
    [
        ("gunroom_m", GUNROOM_KEYS, ("ZAZ2563", "ZAZ2561")),
        ("galley_m", GALLEY_KEYS, ("ZAZ2564", "ZAZ2561")),
    ],
)
def test_the_frigates_file_gives_them_with_their_sources(name, keys, sheets):
    room = dict(getattr(load_spec(SHIPS / FRIGATE).hull, name))
    hers = {k: words for k, words in keys.items() if k != "fore_hatch"}  # she has one hatch there
    assert list(room) == list(hers)
    assert all(len(room[k]) == len(words) for k, words in hers.items())
    text = (SHIPS / FRIGATE).read_text("utf-8")
    note = text[: text.index(f"  {name}:")].rstrip().splitlines()[-1]
    assert all(sheet in note for sheet in sheets) and "judgement" in note and "Drawn only" in note


@pytest.mark.parametrize(
    "name, change, words",
    [
        ("gunroom_m", {"wall": [-12.0]}, "her bread bins, the after cabins, the fore ones"),
        ("gunroom_m", {"hatch": [-11.5]}, "the hull's gunroom_m is .* give each of"),
        ("gunroom_m", {"chart_room": [1.0]}, "the hull's gunroom_m is .* give each of"),
        ("galley_m", {"stove": [8.0, 9.8, 0.7, 1.4]}, "stands under her forecastle, which begins"),
        ("galley_m", {"funnel": ["amidships"]}, "the hull's galley_m is .* give each of"),
    ],
)
def test_rooms_that_could_not_be_are_refused_in_words(name, change, words):
    doc = yaml.safe_load((SHIPS / FRIGATE).read_text("utf-8"))
    doc["hull"][name] |= change
    with pytest.raises(ShipFileError, match=words):
        ship_from_dict(doc, source="a test's")


def test_a_gunroom_on_no_deck_is_refused_in_words():
    doc = yaml.safe_load((SHIPS / FRIGATE).read_text("utf-8"))
    del doc["hull"]["profile"]["decks_m"]["lower"]
    with pytest.raises(ShipFileError, match="stands on her lower deck under her upper"):
        ship_from_dict(doc, source="a test's")


def test_a_ship_saved_before_them_has_them_from_her_file():
    """Each of them alone, and saved by a build that knew none of them: as her file has them now."""
    for lost in [(k,) for k in DRAWN_WITHIN] + [DRAWN_WITHIN]:
        spec = load_ship(SHIPS / FRIGATE).spec
        filed = {k: getattr(spec.hull, k) for k in DRAWN_WITHIN}
        for k in lost:
            setattr(spec.hull, k, None)
            assert k not in spec.hull.__getstate__()
        replay._tops_now(SimpleNamespace(spec=spec))
        assert {k: getattr(spec.hull, k) for k in DRAWN_WITHIN} == filed
        # what her sheets show of her, and a wardroom under her captain's rooms is none of it
        assert all(filed[k] for k in DRAWN_WITHIN if k not in ("quarters_m", "wardroom_m"))


# -- her saves (the lead's nudge 1091) ------------------------------------------------------------


def _told(w: Any) -> dict[str, Any]:
    """What a game is, for two to be held side by side: her log, her motion, and where he is."""
    from freesail.api import queries

    snap = queries.snapshot(w)
    ship = {k: snap["ship"][k] for k in ("heading", "speed_through_water", "heel")}
    return {"log": w.log.digest(), "stand": snap["stand"], **ship}


def _opened(save: Any, road: str) -> Any:
    """The save opened by one road: its checkpoint, or its journal with none beside it."""
    from freesail.api.session import ship_factory

    beside = replay.checkpoint_path(save)
    if road == "journal":
        beside.rename(beside.with_suffix(".away"))
    try:
        world, report = replay.load_report(save, ship_factory)
    finally:
        if road == "journal":
            beside.with_suffix(".away").rename(beside)
    assert report.how == ("checkpoint" if road == "checkpoint" else "replay")
    return world


@pytest.mark.parametrize("place", ["cabin", "gunroom", "galley", "sick berth"])
def test_a_save_made_in_a_room_is_taken_up_there_by_each_road(tmp_path, place):
    """By its checkpoint and by its journal: he is in the room, the view has him there, and the
    game goes on as the one that was played."""
    w = _alone()
    assert w.submit(f"go to the {place}").kind != "order.rejected"
    w.run(5)
    save = replay.save_to_file(w, tmp_path / "in_a_room.json")
    here = _told(w)
    w.run(60)
    later = _told(w)
    assert here["stand"] == later["stand"] == {"place": place}
    for road in ("checkpoint", "journal"):
        world = _opened(save, road)
        assert _told(world) == here, road
        world.run(60)
        assert _told(world) == later, road


def test_a_save_from_before_the_rooms_has_them_by_each_road(tmp_path, monkeypatch):
    """A game saved by a build whose ships had none of this: opened by its checkpoint, and by its
    journal, he goes below and has a room to stand in, and her log is as it was."""
    w = _alone()
    for k in DRAWN_WITHIN:
        setattr(w.ship.spec.hull, k, None)
    w.run(5)
    save = replay.save_to_file(w, tmp_path / "before.json")
    here = w.log.digest()
    later = {"name": "a later build", "rules": "0123456789abcdef"}
    monkeypatch.setattr(replay, "build_stamp", lambda: dict(later))
    filed = load_spec(SHIPS / FRIGATE).hull
    for road in ("checkpoint", "journal"):
        world = _opened(save, road)
        assert world.log.digest() == here
        hull = world.ship.spec.hull
        assert {k: getattr(hull, k) for k in DRAWN_WITHIN} == {
            k: getattr(filed, k) for k in DRAWN_WITHIN
        }, road
        world.submit("go to the gunroom")
        assert _told(world)["stand"] == {"place": "gunroom"}, road


def test_a_game_of_an_earlier_build_has_her_rooms_from_her_file():
    """A real one, kept as it was written long before them: a frigate's, taken up from its
    checkpoint; and a cutter's, whose file has none to give her."""
    from pathlib import Path

    saves = Path(__file__).resolve().parent / "fixtures" / "saves"
    _, frigate = replay.read_checkpoint(saves / "m5c-c-37d-officer-tick5400.checkpoint")
    filed = load_spec(SHIPS / FRIGATE).hull
    for k in DRAWN_WITHIN:
        assert getattr(frigate.ship.spec.hull, k) == getattr(filed, k), k
        assert getattr(filed, k) is not None or k in ("quarters_m", "wardroom_m"), k
    _, cutter = replay.read_checkpoint(saves / "m5c-cutter-tick34091.checkpoint")
    assert not any(getattr(cutter.ship.spec.hull, k, None) for k in DRAWN_WITHIN)


# -- what is in them -----------------------------------------------------------------------------


@needs_node
@pytest.mark.parametrize("guns", ["secured", "run_out"])
@pytest.mark.parametrize("cleared", [False, True])
def test_everything_in_them_lies_within_her(tmp_path, cleared, guns):
    """Every corner of every face: inside her side, over the deck and under the one above; but for
    the ladderway up out of the gunroom, which goes through that deck, and what is seen by it."""
    got = _below(
        tmp_path,
        """
  const out = [], n = {};
  [G, F].forEach(s => { const S = s.shape, c = n[s.id] = {}; s.made().faces.forEach(f => {
    c[f.cls] = (c[f.cls] || 0) + 1;
    if (/gun deck/.test(f.what)) return;
    f.pts.forEach((p, i) => { const [x, y, z] = p, up = /hatch/.test(f.what) ? 0.26 : 0.04;
      if (!p.every(isFinite) || !f.light[i].every(isFinite) || Math.abs(y) > S.side(x, z) + 0.005
        || z > S.head(x) + up || z < S.deck(x) - 0.06) out.push([s.id, f.what, at(p)]); }); }); });
  return {out: out.slice(0, 6), n, hull: o.inside.faces.filter(f => f.forward).length};
""",
        guns=guns,
        cleared=cleared,
    )
    assert got["out"] == [] and got["hull"] == 0
    gunroom, forward = got["n"]["gunroom"], got["n"]["forecastle"]
    assert {"door", "linen", "wood", "timber", "lamp", "bulk"} <= set(gunroom)
    assert {"stove", "copper", "oak", "timber", "deckhead"} <= set(forward)
    # the fire and the sick berth's canvas and cots, in peace alone; a shut port has its lid
    for cls in ("flame", "ember", "canvas", "linen"):
        assert (cls in forward) is not cleared, cls
    assert ("lid" in forward) is (guns == "secured")


@needs_node
def test_each_officer_has_his_cabin_as_her_plan_names_it(tmp_path):
    """ZAZ2563, from aft: larboard the purser, the third lieutenant, the master and the lieutenant
    of marines; starboard the surgeon, the first and second lieutenants and the captain of marines.
    A person goes into each by its door, and sees whose it is; straight at the wall, into none."""
    got = _below(
        tmp_path,
        """
  const from = G.start().at, runs = d.graph.hull.gunroom_m, whose = {1: [], '-1': []}, shut = [];
  const go = (p, ...steps) => steps.reduce((q, s) => G.walk(q, s[0], s[1]), p);
  const side = {1: go(from), '-1': go(from, [-0.32, 0], [0, -3.3])};
  [1, -1].forEach(s => { [runs.cabins_aft, runs.cabins_fore].forEach(r => {
    const long = (r[1] - r[0]) / r[4];
    for (let i = 0; i < r[4]; i++) { const door = r[0] + i * long + 1.18, wall = door - 0.72;
      const before = go(side[s], [door - side[s][0], 0]), p = go(before, [0, s * 1.9]);
      whose[s].push(G.named(p));
      const at9 = go(side[s], [wall - side[s][0], 0], [0, s * 3]);
      shut.push(Math.abs(at9[1]) > r[2] + 0.5); } }); });
  return {start: G.named(from), sides: [at(side[1]), at(side[-1])], whose, shut,
    wall: at(go(from, [9, 0], [0, 0.7], [9, 0])), aft: at(go(from, [-20, 0]))};
""",
    )
    assert got["start"] == "in her gunroom" and got["sides"][1][1] < -1.0 < 1.0 < got["sides"][0][1]
    assert got["whose"]["-1"] == [
        "in the purser's cabin",
        "in her third lieutenant's cabin",
        "in the master's cabin",
        "in her lieutenant of marines' cabin",
    ]
    assert got["whose"]["1"] == [
        "in the surgeon's cabin",
        "in her first lieutenant's cabin",
        "in her second lieutenant's cabin",
        "in her captain of marines' cabin",
    ]
    assert not any(got["shut"]), "through a wall between two doors"
    assert got["wall"][0] < dict(load_spec(SHIPS / FRIGATE).hull.gunroom_m)["wall"][0]
    assert got["aft"][0] < -17.0, "the whole length of it can be walked"


@needs_node
def test_he_stoops_under_the_beams_and_lower_under_the_tiller(tmp_path):
    """Her lower deck is 1.9 m from plank to plank. The eye is at all times under the beams, and
    abaft the mizzen, amidships, under the tiller; it comes down to it by degrees."""
    got = _below(
        tmp_path,
        """
  const S = G.shape, eyes = [], tiller = [];
  const T = G.made().faces.filter(f => f.what === 'the tiller');
  const low = Math.min(...T.flatMap(f => f.pts.map(p => p[2])));
  for (let p = [-12.2, 1.6, 0], i = 0; i < 80; i++) { p = G.walk(p, -0.1, 0);
    eyes.push([p[0], S.head(p[0]) - 0.2 - p[2], p[2] - S.deck(p[0])]); }
  let p = [-18.0, 1.6, 0];
  for (let i = 0; i < 32; i++) { p = G.walk(p, 0, -0.1); tiller.push([p[1], p[2]]); }
  return {eyes, tiller, low};
""",
    )
    assert min(under for _, under, _ in got["eyes"]) > 0.05
    assert all(1.2 < high < 1.66 for *_, high in got["eyes"])
    middle = [z for y, z in got["tiller"] if abs(y) < 0.1]
    assert middle and max(middle) < got["low"] - 0.05 < max(z for _, z in got["tiller"])
    steps = np.abs(np.diff([z for _, z in got["tiller"]]))
    assert steps.max() < 0.09, "no jump"


@needs_node
def test_forward_he_goes_by_the_fire_into_the_sick_berth_and_through_nothing(tmp_path):
    got = _below(
        tmp_path,
        """
  const go = (p, ...steps) => steps.reduce((q, s) => F.walk(q, s[0], s[1]), p);
  const galley = F.start('galley').at, sick = F.start('sick berth').at;
  // abaft the canvas, and in by its way in
  const round = go([14.2, 1.4, 0], [0, 0.68], [0.9, 0]);
  return {galley: F.named(galley), sick: F.named(sick), held: [F.holds(galley), F.holds(sick)],
    eye: [galley, sick].map(p => p[2] - F.shape.deck(p[0])), round: [at(round), F.named(round)],
    stove: at(go([10.9, 0.2, 0], [6, 0])), canvas: at(go(sick, [0, -3])), gun: at(go(sick, [0, 3])),
    out: at(go([13.4, 1.35, 0], [-9, 0])), cots: F.made().faces.filter(f => f.what === 'a cot')
      .reduce((m, f) => Math.min(m, ...f.pts.map(p => p[0])), 99)};
""",
    )
    assert got["galley"] == "in her galley" and got["sick"] == "in her sick berth"
    assert all(got["held"]) and all(1.5 < e < 1.66 for e in got["eye"])
    assert got["round"][1] == "in her sick berth" and got["round"][0][0] > 14.7, got["round"]
    hull = load_spec(SHIPS / FRIGATE).hull
    room = dict(hull.galley_m)
    assert got["stove"][0] < room["stove"][0], "stopped by the stove"
    assert got["canvas"][1] > room["sick_berth"][3] and got["gun"][1] < 1.9
    fore = dict(hull.profile.decks_m)["forecastle"][0][0]
    assert fore < got["out"][0] < fore + 0.3, "as far as the break of the forecastle"
    assert got["cots"] > 16.95, "clear of the gun"


@needs_node
def test_the_light_is_the_ladderways_and_the_fires(tmp_path):
    body = """
  const mean = (s, test, k) => { let t = 0, n = 0; s.made().faces.forEach(f => f.pts.forEach(
    (p, i) => { if (test(p, f)) { t += f.light[i][k]; n++; } })); return t / n; };
  const floor = (x0, x1, y0, y1) => (p, f) => f.cls === 'boards' && f.what === 'the deck'
    && p[0] > x0 && p[0] < x1 && p[1] > y0 && p[1] < y1;
  return {under: mean(G, floor(-12, -9.8, 0.9, 2), 0), aft: mean(G, floor(-19, -17, 0.5, 2), 0),
    table: mean(G, (p, f) => f.cls === 'chart', 1), bins: mean(G, floor(-21, -20, -1, 1), 1),
    open: mean(F, floor(10.4, 11, -3, 3), 0), bows: mean(F, floor(18, 20, -2, 2), 0),
    port: mean(F, floor(15.8, 17.2, -4.4, -2.5), 0),
    fire: mean(F, (p, f) => f.cls === 'brick' && p[0] > 13.2, 1),
    behind: mean(F, floor(10.4, 10.9, -1.2, 1.2), 1), lit: [G.lit, F.lit]};
"""
    got, open_ = _below(tmp_path, body), _below(tmp_path, body, guns="run_out")
    assert got["under"] > got["aft"] + 0.05, "the day comes down the ladderway"
    assert got["table"] > 0.6 > got["bins"] + 0.25
    assert got["open"] > got["bows"] + 0.4, "and in from the waist"
    assert open_["port"] > got["port"] + 0.03, "and by her ports"
    assert got["fire"] > got["behind"] + 0.3
    assert got["lit"][0][0] > 0.5 and 0 < got["lit"][1][0] < 1


@needs_node
def test_every_mast_within_her_is_as_thick_as_it_is_above(tmp_path):
    """The mizzen in the coach and in the gunroom, where it is stepped, and the fore mast by the
    stove: each a mast's breadth, 1/36 of its length. (In the coach it was first drawn 3 cm through,
    by the length of its first piece alone.)"""
    got = _below(
        tmp_path,
        """
  const wide = (s, what) => { const y = s.made().faces.filter(f => f.what === what)
    .flatMap(f => f.pts.map(p => p[1])); return Math.max(...y) - Math.min(...y); };
  const long = id => { const z = sk.figures.filter(f => f.id === id).flatMap(f => f.pts)
    .map(p => p[2]); return Math.max(...z) - Math.min(...z); };
  return [[wide(by.cabin, 'the mizzen mast'), long('mizzen.mast')],
    [wide(G, 'the mizzen mast'), long('mizzen.mast')],
    [wide(F, 'the fore mast'), long('fore.mast')]];
""",
    )
    for wide, long in got:
        assert wide == pytest.approx(long / 36, rel=0.06) and wide > 0.4


# -- the stand -----------------------------------------------------------------------------------


def test_the_page_is_told_of_each_and_a_models_picture_is_as_it_was():
    """By the orders a player gives. In the galley of a ship whose file has none to draw he looks
    out on deck, as a model's picture does aboard any; below, neither is seen from."""
    from test_crews import world_at

    from freesail.api import queries
    from freesail.world import stands

    w = world_at(49.5, -5.5)
    w.run(5)
    told = {}
    for place in ("gunroom", "galley", "sick berth"):
        assert w.submit(f"go to the {place}").kind != "order.rejected"
        told[place] = (queries.snapshot(w)["stand"], stands.served(w, stands.players(w)))
    assert {k: page for k, (page, _) in told.items()} == {k: {"place": k} for k in told}
    assert {k: model for k, (_, model) in told.items()} == {
        "gunroom": None,
        "galley": {"place": "deck"},
        "sick berth": None,
    }
    w.ship.spec.hull.gunroom_m = w.ship.spec.hull.galley_m = None
    assert queries.snapshot(w)["stand"] is None
    w.submit("go to the galley")
    assert queries.snapshot(w)["stand"] == {"place": "deck"}


# -- a model's picture from below (the lead's nudge 1091) -----------------------------------------


def _alone(ship: str = FRIGATE) -> Any:
    """Off Cartagena at noon, heading east, and nothing put there that her journal has not."""
    from test_picture_gl import OFF_CARTAGENA

    from freesail.api.session import make_world
    from freesail.core.world import Scenario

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
    return make_world(7, str(SHIPS / ship), sc)


def _at_sea(ship: str = FRIGATE, astern: float = 172.0) -> Any:
    """And a brig five cables off, `astern` degrees from her bow."""
    from test_brains import put
    from test_picture_gl import CRUISE

    from freesail import units
    from freesail.world.geo import destination

    w = _alone(ship)
    off = destination(w.position, 90.0 + astern, 5 * units.CABLE)
    put(w, "merchant brig", "britain", {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}, CRUISE)
    w.run(60)
    return w


def _painted(w: Any) -> Any:
    from test_picture_gl import _Kept

    from freesail.agents import pictures as P
    from freesail.ui.painter import ORBIT, Painter

    kept = _Kept()
    P.set_painter(w, Painter(canvas=kept, gl=True, orbit=ORBIT))
    return kept


@pytest.mark.parametrize(
    "place, line",
    [
        ("cabin", "from her great cabin"),
        ("gunroom", "from her gunroom"),
        ("galley", "from her galley"),
        ("sick berth", "from her sick berth"),
    ],
)
def test_a_models_picture_from_each_room_is_told_by_its_line_and_no_new_sentence(place, line):
    """The four lines, and every other word the deck's own: with the line put back to the deck's
    the whole is, to the letter, what is said of a picture from her quarterdeck."""
    from freesail.agents import tools

    w = _at_sea()
    kept = _painted(w)
    on_deck = tools.ship_view(w, "captain", facing="180")
    assert w.submit(f"go to the {place}").kind != "order.rejected"
    below = tools.ship_view(w, "captain", facing="180")
    assert below["words"].startswith(f"What is seen {line}, looking astern, at ")
    assert below["words"].replace(line, "from her deck") == on_deck["words"]
    asked = kept.asked[-1]
    assert asked["aim"]["stand"] == {"place": place} and asked["aim"]["words"].startswith(line)
    assert asked["cleared"] is False
    # no reading goes below that is not to be had there; the galley is open to the deck
    assert bool(below["readings"]) is (place == "galley") and on_deck["readings"]


@pytest.mark.parametrize("place", ["cabin", "gunroom", "galley", "sick berth", "hold"])
@pytest.mark.parametrize("ship", ["brig.yaml", "seventy-four.yaml", FRIGATE])
def test_with_no_room_to_draw_ship_view_from_below_says_what_it_said(ship, place):
    """Aboard a ship whose file gives no rooms; in a room with none drawn of it; with a game that
    draws nothing from the deck; asleep; and for the ship from off her: the words of `knowledge`,
    to the letter, and the painter not asked."""
    from freesail.agents import tools
    from freesail.world import stands

    w = _at_sea(ship)
    kept = _painted(w)
    if w.submit(f"go to the {place}").kind == "order.rejected" or place == "galley":
        # she has none; and the galley is open to the deck, and was never refused
        assert place not in ("cabin", "hold")
        return
    said = (
        "She is seen from the deck or the boat; you are "
        + ("in the cabin" if place == "cabin" else f"in the {place}")
        + ": come on deck to see her."
    )
    asked = len(kept.asked)
    drawn = stands.room_at(w.ship, place.replace(" ", "_")) is not None
    assert drawn or ship != FRIGATE or place == "hold"
    if not drawn:
        assert tools.ship_view(w, "captain") == said
        assert tools.ship_view(w, "captain", facing="180", glass="low") == said
    assert tools.ship_view(w, "captain", orbit="yes") == said
    from freesail.agents import pictures as P
    from freesail.ui.painter import Painter

    P.set_painter(w, Painter(canvas=kept, gl=True))  # a game that draws her from off her alone
    assert tools.ship_view(w, "captain") == said
    assert len(kept.asked) == asked


def test_below_the_glass_is_put_to_a_window_or_an_open_port_alone():
    """And what is named is in sight by one alone: through no wall and no side of hers, and with no
    word of whether the deck has it."""
    from freesail.agents import tools

    w = _at_sea()
    kept = _painted(w)

    def asked(**how: str) -> tuple[int, str]:
        before = len(kept.asked)
        got = tools.ship_view(w, "captain", **how)
        aim = kept.asked[-1]["aim"] if len(kept.asked) > before else {"glass": -1}
        return aim["glass"], got["words"] if isinstance(got, dict) else got

    w.submit("go to the cabin")
    glass, words = asked(facing="180", glass="low")
    assert glass == 1 and "looking astern, through the glass (8 times)" in words
    glass, words = asked(facing="0", glass="high")
    assert glass == 0 and "glass" not in words.split(": a picture", 1)[0]
    glass, words = asked(focused_on="the brig")
    assert glass in (1, 2) and "from her great cabin, looking at" in words
    for place in ("gunroom", "galley", "sick berth"):
        w.submit(f"go to the {place}")
        for facing in ("0", "90", "180", "270"):
            assert asked(facing=facing, glass="low")[0] == 0, (place, facing, "her ports are shut")
        for name in ("the brig", "the Victory"):
            glass, words = asked(focused_on=name)
            assert glass == -1 and words.startswith(f"Nothing in sight answers to '{name}'")
    guns = [{"id": "gun.1.starboard", "state": "run_out", "shut": False}]
    from freesail.world.stands import looks_out

    assert looks_out(w.ship, "sick berth", 80.0, guns) and looks_out(w.ship, "galley", 110.0, guns)
    assert not looks_out(w.ship, "galley", 270.0, guns) and not looks_out(w.ship, "galley", 0, guns)
    assert not looks_out(w.ship, "gunroom", 90.0, guns) and looks_out(w.ship, "quarterdeck", 7, [])
    # by her quarter galleries abeam, whatever her guns; and by nothing ahead
    abeam = {
        deg: looks_out(w.ship, "cabin", deg, []) for deg in (0, 30, 60, 90, 125, 235, 270, 300)
    }
    assert [deg for deg, out in abeam.items() if not out] == [0, 30], abeam


@pytest.mark.parametrize("bears", [80.0, 275.0])
def test_a_ship_on_the_beam_is_seen_from_the_cabin_and_past_a_gun_run_out(bears):
    """The view's reader on cfc7b9a03 (carried fault 693 and its second finding): from the cabin a
    ship abeam was refused by name, where a player has her from the quarter gallery; and from the
    sick berth, her guns run out, the glass was put in the middle of the port, within the gun, and
    every picture was black. To larboard a chain of her rigging stood before it besides."""
    import io
    import math

    from PIL import Image
    from test_brains import put
    from test_picture_gl import CRUISE

    from freesail import units
    from freesail.agents import pictures as P
    from freesail.agents import tools
    from freesail.ui.painter import ORBIT, Painter
    from freesail.world.geo import destination

    w = _alone()
    for order, s in (("beat to quarters", 60), ("cast loose the guns", 90), ("load", 200)):
        w.submit(order)
        w.run(s)
    w.submit("run out the guns")
    w.run(120)
    head = math.degrees(w.ship.dyn.heading)
    off = destination(w.position, head + bears, 5 * units.CABLE)
    put(w, "merchant brig", "britain", {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}, CRUISE)
    w.run(61)
    painter = Painter(gl=True, orbit=ORBIT, wait_s=60.0)
    P.set_painter(w, painter)
    try:
        for place in ("cabin", "sick berth", "galley"):
            w.submit(f"go to the {place}")
            got = tools.ship_view(w, "captain", focused_on="the brig")
            if "picture" not in got and "browser" in str(got).lower():
                pytest.skip(str(got))
            assert "picture" in got, (place, got)
            assert "The one other ship in sight is in the picture." in got["words"], place
            pic = list(painter._kept.values())[-1]
            seen = np.asarray(Image.open(io.BytesIO(pic.data)).convert("RGB"))[40:]
            assert seen.mean() > 120, (place, round(float(seen.mean())))
    finally:
        painter.close()


def test_what_a_model_is_shown_below_is_what_a_player_has_there():
    """By the painter's own browser: the brig astern is in the picture by the stern windows and told
    of; looking forward in the cabin, and in the gunroom, nothing is said of any ship, though the
    deck has her in sight; her bulkheads down, the picture has them down. And a painter that has
    drawn nothing yet draws the cabin as the one that has drawn all these did, to the byte."""
    import io

    from PIL import Image

    from freesail.agents import pictures as P
    from freesail.agents import tools
    from freesail.ui.painter import ORBIT, Painter

    w = _at_sea()
    painter = Painter(gl=True, orbit=ORBIT, wait_s=60.0)
    fresh = Painter(gl=True, orbit=ORBIT, wait_s=60.0)
    P.set_painter(w, painter)
    try:

        def seen(painter: Any = painter, **how: str) -> tuple[str, np.ndarray]:
            got = tools.ship_view(w, "captain", **how)
            if "No browser c" in str(got):  # none to be started here; one that stops is a fault
                pytest.skip(str(got))
            assert "picture" in got, got
            pic = list(painter._kept.values())[-1]
            return got["words"], np.asarray(Image.open(io.BytesIO(pic.data)).convert("RGB"))

        w.submit("go to the cabin")
        words, astern = seen(facing="180")
        assert "The one other ship in sight is in the picture." in words
        # nothing of the doors he stands by is before him: a leaf of one hid half the windows
        assert (astern[40:400, 700:, 0].astype(int) < 95).mean() < 0.15
        ahead_words, ahead = seen()
        w.ship.extra["cleared"] = True
        _, down = seen()
        del w.ship.extra["cleared"]
        w.submit("go to the gunroom")
        gunroom_words, gunroom = seen(facing="180")
        for said in (ahead_words, gunroom_words):
            assert " ship" not in said.split("pixels.", 1)[1].split("It is a book", 1)[0]
        # the windows' sky in the one, none in the others; the gunroom's lamps are warm
        sky = [(p[40:].min(axis=2) > 205).mean() for p in (astern, gunroom)]
        assert sky[0] > 0.02 > 0.001 > sky[1], sky
        assert np.median(gunroom[40:, :, 0].astype(int) - gunroom[40:, :, 2]) > 20
        assert np.abs(ahead.astype(int) - down).mean() > 10, "her walls are down"
        w.submit("go to the cabin")
        P.set_painter(w, fresh)
        assert np.array_equal(seen(fresh, facing="180")[1], astern)
    finally:
        painter.close()
        fresh.close()


# -- the drawing ---------------------------------------------------------------------------------

GUNROOM = {"at": [-11.6, 1.75, 1.33], "turn": 192.0, "rise": -9.0}
WAIST = {"at": [-2.0, 2.5, 3.25], "turn": 3.0, "rise": -5.0, "fov": 40}
NIGHT = [0.3, -0.4, -0.87]


def test_from_the_gunroom_nothing_outside_it_is_seen(look):  # noqa: F811
    """The same picture to the pixel with the brig astern or not, from whatever side the sun is, and
    heeled or upright the room with her; its deck is at the water's own height, and no sea is in
    it. Lit by its lamps day and night."""
    day, alone, other, night = look(
        GUNROOM,
        {**GUNROOM, "alone": True},
        {**GUNROOM, "sun": [-0.5, 0.5, 0.707]},
        {**GUNROOM, "sun": NIGHT},
    )
    assert np.array_equal(day, alone)
    assert np.abs(day - other).max() < 40 and np.abs(day - other).mean() < 4
    for seen in (day, night):
        warm = seen[..., 0] - seen[..., 2]
        assert seen.mean() > 50 and np.median(warm) > 20, "the lamps"
        assert (warm < -6).mean() < 0.001, "no sea and no sky"


def test_what_is_under_her_forecastle_is_seen_from_her_deck_by_anyone(look):  # noqa: F811
    """From the waist: the same for an eye at the page and for a model's picture, by day and by
    night; by night the fire and the lanterns are seen there, and she is dark about them."""
    day, model, night = look(WAIST, {**WAIST, "rooms": False}, {**WAIST, "sun": NIGHT})
    assert np.array_equal(day, model)
    under = np.s_[215:300, 20:400]
    warm = night[under][..., 0] - night[under][..., 2]
    assert np.percentile(warm, 97) > 35, "the fire's light"
    rest = night[330:, :][..., 0] - night[330:, :][..., 2]
    assert np.percentile(rest, 97) < 25


def _aimed(eye: list[float], at: list[float], **more: Any) -> dict:
    """An eye at `eye` looking right at the place `at`, which is then the picture's middle."""
    dx, dy, dz = (b - a for a, b in zip(eye, at, strict=True))
    rise = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return {"at": eye, "turn": math.degrees(math.atan2(dy, dx)), "rise": rise, "fov": 30, **more}


def _middle(picture: np.ndarray) -> np.ndarray:
    h, w = picture.shape[:2]
    return picture[h // 2 - 1 : h // 2 + 1, w // 2 - 1 : w // 2 + 1].mean(axis=(0, 1))


def test_her_deck_is_one_deck_where_a_room_opens_on_it(look):  # noqa: F811
    """The owner: "Is the difference in deck texture/lighting intended here?" It was not: a straight
    line across the planks where the galley begins, its own light on one side and the gun deck's on
    the other. Four centimetres either side of that line the deck is the same, by day and by night,
    on both sides of her; and so where the cabin begins, when she is cleared and it has no wall."""
    deck = dict(load_spec(SHIPS / FRIGATE).hull.profile.decks_m)
    upper, fore = deck["upper"], deck["forecastle"][0][0]
    wall = dict(load_spec(SHIPS / FRIGATE).hull.bulkheads_m)["upper"][0]

    def z(x: float) -> float:
        return float(np.interp(x, *zip(*upper, strict=True)))

    for line, back, cleared in ((fore, 2.6, False), (wall, -2.4, True), (wall, 2.4, True)):
        for sun in ({}, {"sun": NIGHT}):
            views = [
                _aimed([line + back, y, z(line) + 1.6], [line + d, y, z(line + d)], **sun)
                for y in (-1.7, 1.7)
                for d in (-0.04, 0.04)
            ]
            got = [_middle(p) for p in look(*views, cleared=cleared)]
            for one, other in zip(got[::2], got[1::2], strict=True):
                assert np.abs(one - other).max() < 7, (line, cleared, sun, one, other)


def test_the_fires_light_goes_out_over_the_gun_deck_and_dies_away(look):  # noqa: F811
    """By night, on the planks abaft the break of the forecastle, on a gun's carriage by them, and
    not on the forecastle over it; and out with the fire, when she is cleared for action."""
    hull = load_spec(SHIPS / FRIGATE).hull
    upper, over = (dict(hull.profile.decks_m)[k] for k in ("upper", "forecastle"))
    fore, top = over[0][0], over[0][1]

    def z(x: float) -> float:
        return float(np.interp(x, *zip(*upper, strict=True)))

    places = [(fore - d, -2.05, z(fore - d)) for d in (0.6, 3.0, 6.0, 12.5)]
    views = [_aimed([x - 1.5, y, h + 1.7], [x, y, h], sun=NIGHT) for x, y, h in places]
    views.append(_aimed([12.25, -3.4, top + 1.7], [12.25, -2.6, top + 0.06], sun=NIGHT))
    views.append(_aimed([13.2, -1.9, z(13) + 1.6], [11.35, -3.5, z(11) + 0.5], sun=NIGHT))

    def warm(pictures: list) -> list[float]:
        return [float(m[0] - m[2]) for m in map(_middle, pictures)]

    *out, above, carriage = warm(look(*views))
    *dark, _, _ = warm(look(*views, cleared=True))
    assert out[0] > out[1] + 4 > out[2] + 5 and out[0] > dark[0] + 9, (out, dark)
    assert abs(out[3] - dark[3]) < 1.5, "none of it by the main mast"
    assert above < 3 and carriage > 30, (above, carriage)


def test_going_below_puts_the_eye_there_and_coming_on_deck_takes_it_out(tmp_path):
    """The page itself, by the orders: each place has its words, its own way of looking, its steps
    by the wheel; the gunroom has no window, and so no glass, by button or by key."""
    from test_ship_gl import chromium, held_game, open_page

    for g in held_game(tmp_path):
        for browser in chromium():
            pg = open_page(browser, g, "?view=webgl&deck=1")

            def order(text: str, page: Any = pg, game: Any = g) -> None:
                with game.driver.lock:
                    said = game.world.submit(text)
                    assert said.kind != "order.rejected", said.text
                    snap = json.loads(json.dumps(game.driver.snapshot()))
                page.evaluate("s => { FreeSailApp.take(s); FreeSailApp.drawShip(); }", snap)

            def caption(page: Any = pg) -> str:
                return page.inner_text("#ship-caption")

            def eye(page: Any = pg) -> list:
                return page.evaluate("FreeSailApp.roomEye()")

            places = {}
            for place in ("gunroom", "galley", "sick berth"):
                order(f"go to the {place}")
                assert f"in her {place}" in caption(), caption()
                assert pg.inner_text("#btn-view-deck") == f"leave the {place}"
                places[place] = eye()
                hint = pg.inner_text("#ship-orbit-words")
                assert "step toward what you look at" in hint
                assert ("t for the glass" in hint) is (place != "gunroom")
                assert pg.is_visible("#btn-view-glass") is (place != "gunroom")
            assert places["gunroom"][2] < 2.0 < places["galley"][2]
            assert math.dist(places["galley"], places["sick berth"]) > 2.0

            order("go to the gunroom")
            first = eye()
            pg.keyboard.press("t")
            assert (
                "through the glass" not in caption() and pg.evaluate("FreeSailApp.tubeAt()") is None
            )
            box = pg.locator("#ship-gl").bounding_box()
            pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            pg.mouse.wheel(0, -100)
            pg.wait_for_function(f"FreeSailApp.roomEye()[0] < {first[0] - 0.2}", timeout=20000)
            pg.mouse.dblclick(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            assert eye() == first, "where he came in"

            order("go to the galley")
            pg.keyboard.press("t")
            assert "through the glass" in caption()
            order("come on deck")
            assert "from her deck, looking ahead" in caption() and eye() is None
            assert pg.is_hidden("#btn-view-glass") and not pg.errors
            pg.close()


def test_the_rooms_files_are_where_every_page_loads_them():
    for page in ("index.html", "painter.html"):
        text = (CLIENT / page).read_text("utf-8")
        order = [text.index(name) for name in ("rooms.js", "below.js", "inside.js")]
        assert order == sorted(order), page
