"""The two-deckers in the richer view (package 135; docs/design/Show-Package135-TwoDeckers.md):
the 74 *Bellerophon* of `seventy-four.yaml`.

- **Nothing that sails or fights her has moved**: her file with what is only drawn taken out has the
  sum it had; her decks, carried aft to her stern, are read by the casualties and by her guns as
  they were.
- **Her channels** are in her file, by the generator, each where her class's draught has it
  (ZAZ1357): over the upper deck's ports, its shrouds as many as her file's gangs are; her backstays
  by Steel's table for a 74. Her chains end on her channel wale and cross no port of either deck.
  Given to a ship saved before them.
- **Her braced sails lie over her lee rigging**, as the frigate's do: none of her shrouds goes
  through a square sail of hers, from square to the sharpest her file allows.
- **Her decks are open** under what is raised over them, her poop among them, each as far as her own
  walls; nothing hangs over her waist, which no deck covers; and the open ports of both her gun
  decks' upper tiers are holes with a deck behind them.
- **Her rooms' figures**, off the decks of the *Elephant*, lie within her: her walls across on their
  decks, each room before her stern and abaft the next.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import sys
from types import SimpleNamespace

import pytest
import yaml
from test_inside import _guns
from test_rigging import COUNTED, THROUGH, _node, needs_node, rig_page  # noqa: F401
from test_ship_gl_depth import SHIPS, _sails_set, _state

from freesail.api.viewer_guns import deck_slope
from freesail.combat.places import covered_decks
from freesail.core import replay
from freesail.ship.loader import load_ship, load_spec
from freesail.ship.parts import SailState
from freesail.ship.profile import deck_at
from freesail.ship.schema import DRAWN_WITHIN

SEVENTY_FOUR = "seventy-four.yaml"
# shrouds and backstays a side, by mast
GANGS = {"fore": (10, 3), "main": (10, 4), "mizzen": (7, 2)}


# of her file before package 135 drew her so, by `_sailed_and_fought`
KEPT_SUM = "8365201e6d248e02d20da389b82744b329727cbfd3297b8ea6b01b72913e7835"
# her decks as they were then, which are held by themselves
DECKS = {
    "lower": [[-24.99, 1.47], [0.0, 0.95], [24.69, 1.6]],
    "upper": [[-24.99, 3.65], [0.0, 3.16], [24.69, 3.8]],
    "quarterdeck": [[-24.99, 5.78], [-7.32, 5.32], [-1.52, 5.17]],
}


def _sailed_and_fought(doc: dict) -> str:
    """The sum of a ship's file with what is only drawn left out."""
    for key in DRAWN_WITHIN:
        doc["hull"].pop(key, None)
    doc["hull"]["profile"].pop("decks_m")
    for spar in doc["spars"]:
        spar.pop("channel", None)
    return hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()


def test_nothing_that_sails_or_fights_her_has_moved():
    doc = yaml.safe_load((SHIPS / SEVENTY_FOUR).read_text("utf-8"))
    decks = dict(doc["hull"]["profile"]["decks_m"])
    assert _sailed_and_fought(doc) == KEPT_SUM
    for word, was in DECKS.items():
        assert decks[word][-3:] == was and len(decks[word]) == (3 if word == "lower" else 4), word
    spec = load_spec(SHIPS / SEVENTY_FOUR)
    before = SimpleNamespace(decks_m=tuple({**decks, **DECKS}.items()))
    assert covered_decks(SimpleNamespace(spec=spec)) == {"lower", "upper"}
    guns = [gun for fit in spec.armament.fits.values() for gun in fit.guns]
    assert len(guns) > 200
    for gun in guns:
        assert deck_at(spec.hull.profile, gun.x_m) == deck_at(before, gun.x_m), gun.id
        for word in decks:
            now = deck_slope(spec.hull.profile, word, gun.x_m)
            assert now == deck_slope(before, word, gun.x_m), (gun.id, word)


def _channels(spec):
    return {s.id.split(".")[0]: s.channel for s in spec.spars if s.channel is not None}


def test_her_channels_are_her_draughts_and_stand_over_her_upper_deck_ports():
    spec = load_spec(SHIPS / SEVENTY_FOUR)
    channels = _channels(spec)
    assert {m: (c.shrouds, c.backstays) for m, c in channels.items()} == GANGS
    hull = spec.hull
    high = dict(hull.profile.port_size_m)["upper"][1]
    for mast, c in channels.items():
        stands = hull.deck_height_m + c.height_m
        for x, sill, *_ in dict(hull.profile.ports_m)["upper"]:
            if c.aft_m <= x <= c.fore_m:
                assert stands > sill + high, (mast, x)
        ids = {ln.id for ln in spec.lines}
        assert {f"{mast}.shrouds.starboard", f"{mast}.topmast.backstay.larboard"} <= ids


def test_a_74_saved_before_her_channels_has_them_from_her_file():
    spec = load_ship(SHIPS / SEVENTY_FOUR).spec
    filed = _channels(spec)
    for s in spec.spars:
        s.channel = None
    replay._tops_now(SimpleNamespace(spec=spec))
    assert _channels(spec) == filed and len(filed) == 3


@needs_node
def test_her_gangs_are_drawn_as_her_file_has_them(tmp_path):
    got = _node(tmp_path, {**_sails_set(SEVENTY_FOUR, True), "fine": True}, COUNTED)
    for mast, (shrouds, backstays) in GANGS.items():
        for side in "sl":
            assert got["n"][f"{mast} {side}"] == shrouds
            # aloft: her backstays, and the topmast's own shrouds
            assert got["n"][f"{mast} aloft {side}"] >= backstays + 3
    assert got["ratlines"] > 1000


CHAINS = """
  const s = P.buildSkeleton(d.graph, d.snap), r = R.rigged(d.graph, d.snap, s, true);
  return r.standing.ropes.filter(q => q.cls === 'iron').map(q => [q.what, q.a, q.b]);
"""


@needs_node
def test_her_chains_end_on_her_channel_wale_and_cross_no_port(tmp_path):
    profile = load_spec(SHIPS / SEVENTY_FOUR).hull.profile
    sizes, ports = dict(profile.port_size_m), dict(profile.ports_m)
    chains = [
        sorted(ends, key=lambda p: p[2])
        for what, *ends in _node(tmp_path, _sails_set(SEVENTY_FOUR, True), CHAINS)
        if "shrouds" in what or "backstays" in what
    ]
    assert len(chains) == 2 * sum(a + b for a, b in GANGS.values())
    for foot, head in chains:
        for deck in ("lower", "upper"):
            wide, high = sizes[deck]
            for x, sill, *_ in ports[deck]:
                low, top = max(sill, foot[2]), min(sill + high, head[2])
                for z in (low, (low + top) / 2, top) if low < top else ():
                    at = foot[0] + (head[0] - foot[0]) * (z - foot[2]) / (head[2] - foot[2])
                    assert abs(at - x) > wide / 2, (deck, x, foot, head)


@pytest.mark.parametrize("aback", [False, True], ids=["drawing", "aback"])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_no_shroud_of_hers_goes_through_a_braced_sail(rig_page, tack, aback):  # noqa: F811
    for share in (0.0, 0.5, 1.0):
        ship, sign = load_ship(SHIPS / SEVENTY_FOUR), 1.0 if tack == "starboard" else -1.0
        for s in ship.sails.values():
            if s.cls == "square" and "sprit" not in s.id:
                s.state, s.backed = SailState.SET, aback
        for s in ship.spars.values():
            if s.cls == "yard":
                s.brace_angle = sign * share * s.brace_limit
        awa = 20.0 if aback else 66.0 if share > 0.5 else 170.0
        got = rig_page.evaluate(THROUGH, {**_state(ship, sign * awa, tack), "drape": True})
        assert got["through"] == [] and got["sails"] >= 8, share


OPENED = """
  const I = require(d.inside), sk = P.buildSkeleton(d.graph, d.snap), o = I.opened(d.graph, sk);
  const over = o.inside.faces.filter(f => f.cls === 'deckhead').map(f => f.pts.map(p => p[0]));
  const at = f => [Math.min(...f), Math.max(...f)];
  const walls = o.inside.faces.filter(f => f.cls === 'wall').map(f => [f.pts[0][0], f.n[0]]);
  return {over: over.map(at), walls, lit: o.lit, stirs: o.stirs,
    holes: o.holes.filter(h => h.port).map(h => [h.deck, (h.quad[0][0] + h.quad[1][0]) / 2])};
"""


@needs_node
def test_her_decks_are_open_under_what_is_raised_and_her_waist_to_the_sky(tmp_path):
    hull = load_spec(SHIPS / SEVENTY_FOUR).hull
    decks, walls = dict(hull.profile.decks_m), dict(hull.bulkheads_m)
    got = _node(tmp_path, _guns(_sails_set(SEVENTY_FOUR, True), "run_out"), OPENED)
    assert got["lit"] and got["stirs"]
    wardroom, galley = walls["upper"]
    (coach,) = walls["quarterdeck"]
    assert sorted({round(x, 2) for x, _ in got["walls"]}) == sorted([wardroom, coach, galley])
    # under the quarterdeck to her main mast, which comes up by its end; the poop; the forecastle
    quarter, castle = decks["quarterdeck"][-1][0], decks["forecastle"][0][0]
    poop = decks["roundhouse"][-1][0]
    for aft, fore in got["over"]:
        under_quarterdeck = aft >= wardroom - 0.01 and fore < quarter + 1.0
        under_forecastle = aft > castle - 1.0 and fore <= galley + 0.01
        assert under_quarterdeck or under_forecastle, (aft, fore)
    assert any(abs(fore - poop) < 0.1 for _, fore in got["over"])
    holes = {deck: [x for d, x in got["holes"] if d == deck] for deck, _ in got["holes"]}
    assert min(holes["upper"]) > wardroom and min(holes["quarterdeck"]) > coach
    assert "lower" not in holes, "her lower deck is dark until it can be stood on"


def test_her_rooms_figures_lie_within_her_and_in_their_order():
    sys.path.insert(0, str(SHIPS.parents[1] / "tools"))
    sys.modules.setdefault("gen_ships", importlib.import_module("gen_ships"))
    her = importlib.import_module("ships.bellerophon")
    decks = {
        k: (v[0][0], v[-1][0]) for k, v in load_spec(SHIPS / SEVENTY_FOUR).hull.profile.decks_m
    }
    for deck, walls in her.WALLS_FT.items():
        at = [her.x_m(x) for x in walls]
        assert at == sorted(at) and decks[deck][0] < at[0] and at[-1] < decks[deck][1]
    captains, wardroom = her.CAPTAINS_FT, her.WARDROOM_FT
    assert captains["screen"] < captains["wall"] < her.WALLS_FT["quarterdeck"][0]
    assert decks["roundhouse"][0] < her.x_m(captains["screen"])
    assert her.x_m(captains["wheel"]) < decks["roundhouse"][1], "the wheel is under the poop"
    assert wardroom["aft"][0] < wardroom["rudder_head"][0] < wardroom["pantries"][0]
    fore = her.UNDER_FORECASTLE_FT
    assert decks["forecastle"][0] < her.x_m(fore["wall"]) == her.x_m(fore["stove"][0])
    assert her.x_m(fore["sick_berth"][1]) < her.x_m(fore["beakhead"])
