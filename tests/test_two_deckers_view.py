"""The two-deckers in the richer view (package 135; docs/design/Show-Package135-TwoDeckers.md):
the 74 *Bellerophon* of `seventy-four.yaml` and the 64 *Indefatigable* as built, `sixty-four.yaml`.

- **Nothing that sails or fights her has moved**: that her file says the same but for what is only
  drawn is `test_drawn_only.py`'s to hold; here, that her decks, carried on to her ends, are read by
  the casualties and by her guns as they were.
- **Her channels** are in her file, by the generator, each where her class's draught has it
  (ZAZ1357, and ZAZ1279 for the 64, which draws every deadeye, and each is drawn there): over the
  upper deck's ports, its shrouds as many as her file's gangs are. Her chains end on her channel
  wale and cross no port of either deck. Given to a ship saved before them.
- **Her braced sails lie over her lee rigging**, as the frigate's do: none of her shrouds goes
  through a square sail of hers, from square to the sharpest her file allows.
- **Her decks are open** under what is raised over them, her poop among them, each as far as her own
  walls; nothing hangs over her waist, which no deck covers; and her open ports, her lower gun
  deck's among them, are holes with a deck behind them.
- **Her galley** has a wall before it with a doorway, the boatswain's cabin and the carpenter's, and
  the sick berth's cots between her guns; not the riding bitts nor the manger, which are a deck
  below; all of it within her side, and lit through the door and by her ports.
- **Her captain's rooms** are on her quarterdeck under the poop, and **her wardroom** under them on
  the upper deck, each with its own row of her stern's windows, his before an open stern gallery
  with its rail, and its own tier of her quarter galleries;
  all of each within her; nothing set where a gun stands; the officers sent to their mess are in it,
  by the game's own word and place for it; and no piece of her side stands within either.
- **Her rooms' figures**, off the decks of the *Elephant* and the *Ardent*, lie within her: her
  walls across on their decks, each room before her stern and abaft the next.
"""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
from typing import NamedTuple

import pytest
import yaml
from test_inside import _guns
from test_rigging import COUNTED, THROUGH, _node, needs_node, rig_page  # noqa: F401
from test_ship_gl_depth import SHIPS, _sails_set, _state

from freesail.api.viewer_guns import deck_slope
from freesail.combat.places import covered_decks
from freesail.core import replay
from freesail.ship.loader import load_ship, load_spec, ship_from_dict
from freesail.ship.parts import SailState
from freesail.ship.profile import deck_at
from freesail.ship.schema import DRAWN_WITHIN, GALLEY_BESIDES, GALLEY_ELSEWHERE, ShipFileError

SEVENTY_FOUR, SIXTY_FOUR = "seventy-four.yaml", "sixty-four.yaml"


class Her(NamedTuple):
    """What each is held to."""

    file: str
    gangs: dict[str, tuple[int, int]]  # shrouds and backstays a side, by mast
    decks: dict[
        str, list[list[float]]
    ]  # as they were before package 135, where they are carried on
    lower: int  # her lower deck's guns a side
    lights: int  # in each row across her stern
    ports: slice  # the quarterdeck's ports with a gun at them, which are opened
    captains: int  # the guns in the captain's rooms
    rail: float  # the height of her stern gallery's rail over its floor
    port: tuple[float, float]  # a place on her upper deck by an open port under the forecastle


HERS = {
    "74": Her(
        SEVENTY_FOUR,
        {"fore": (10, 3), "main": (10, 4), "mizzen": (7, 2)},
        {
            "upper": [[-24.99, 3.65], [0.0, 3.16], [24.69, 3.8]],
            "quarterdeck": [[-24.99, 5.78], [-7.32, 5.32], [-1.52, 5.17]],
        },
        14,
        8,
        slice(0, -1),  # the foremost fires over the rail, by no port
        4,
        1.0,
        (16.4, 4.6),
    ),
    "64": Her(
        SIXTY_FOUR,
        {"fore": (10, 2), "main": (10, 3), "mizzen": (5, 1)},
        {
            "upper": [[-23.16, 3.46], [0.0, 3.22], [19.81, 3.36]],
            "quarterdeck": [[-23.16, 5.57], [-2.44, 5.26]],
            "forecastle": [[12.1, 5.21], [19.81, 5.26]],
        },
        13,
        5,
        slice(1, None),  # the aftmost port is her coach's and has none
        2,
        1.17,
        (14.9, 3.3),
    ),
}
BOTH = pytest.mark.parametrize("her", HERS.values(), ids=HERS)


@BOTH
def test_her_decks_are_read_as_they_were(her):
    spec = load_spec(SHIPS / her.file)
    decks = dict(spec.hull.profile.decks_m)
    before = SimpleNamespace(decks_m=tuple({**decks, **her.decks}.items()))
    for word, was in her.decks.items():
        now = [list(p) for p in decks[word]]
        assert all(p in now for p in was) and len(now) > len(was), word
        assert now[0][0] <= was[0][0] and now[-1][0] >= was[-1][0], word
    assert covered_decks(SimpleNamespace(spec=spec)) == {"lower", "upper"}
    guns = [gun for fit in spec.armament.fits.values() for gun in fit.guns]
    assert len(guns) > 100
    for gun in guns:
        # (the 64's foremost lower-deck gun stands 10 cm before where her forecastle's line ended)
        was = deck_at(before, gun.x_m)
        assert deck_at(spec.hull.profile, gun.x_m) == pytest.approx(was, abs=0.001), gun.id
        now = deck_slope(spec.hull.profile, gun.deck, gun.x_m)
        assert now == deck_slope(before, gun.deck, gun.x_m), gun.id


def _channels(spec):
    return {s.id.split(".")[0]: s.channel for s in spec.spars if s.channel is not None}


@BOTH
def test_her_channels_are_her_draughts_and_stand_over_her_upper_deck_ports(her):
    spec = load_spec(SHIPS / her.file)
    channels = _channels(spec)
    assert {m: (c.shrouds, c.backstays) for m, c in channels.items()} == her.gangs
    hull = spec.hull
    high = dict(hull.profile.port_size_m)["upper"][1]
    for mast, c in channels.items():
        stands = hull.deck_height_m + c.height_m
        for x, sill, *_ in dict(hull.profile.ports_m)["upper"]:
            if c.aft_m <= x <= c.fore_m:
                assert stands > sill + high, (mast, x)
        ids = {ln.id for ln in spec.lines}
        assert {f"{mast}.shrouds.starboard", f"{mast}.topmast.backstay.larboard"} <= ids


@BOTH
def test_a_ship_saved_before_all_this_has_it_from_her_file(her):
    """Her rooms, her channels, and her decks and her galleries as far as they are carried on now:
    with the 64's lower gallery as it was, her new lights turned it inside out."""
    spec = load_ship(SHIPS / her.file).spec
    filed, channels, hull = load_spec(SHIPS / her.file).hull, _channels(spec), spec.hull
    for s in spec.spars:
        s.channel = None
    for key in DRAWN_WITHIN:
        setattr(hull, key, None)
    stern = hull.profile.form.stern
    low, *high = stern.galleries_m
    shorter = replace(stern, galleries_m=((low[0], low[1] - 0.2, *low[2:]), *high))
    decks = {**dict(hull.profile.decks_m), **her.decks}
    hull.profile = replace(
        hull.profile,
        decks_m=tuple(decks.items()),
        form=replace(hull.profile.form, stern=shorter),
    )
    replay._tops_now(SimpleNamespace(spec=spec))
    assert _channels(spec) == channels and len(channels) == 3
    assert spec.hull.profile == filed.profile
    assert all(getattr(spec.hull, key) == getattr(filed, key) for key in DRAWN_WITHIN)


@needs_node
@BOTH
def test_her_gangs_are_drawn_as_her_file_has_them(tmp_path, her):
    got = _node(tmp_path, {**_sails_set(her.file, True), "fine": True}, COUNTED)
    for mast, (shrouds, backstays) in her.gangs.items():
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
@BOTH
def test_her_chains_end_on_her_channel_wale_and_cross_no_port(tmp_path, her):
    spec = load_spec(SHIPS / her.file)
    profile = spec.hull.profile
    sizes, ports = dict(profile.port_size_m), dict(profile.ports_m)
    chains = [
        sorted(ends, key=lambda p: p[2])
        for what, *ends in _node(tmp_path, _sails_set(her.file, True), CHAINS)
        if "shrouds" in what or "backstays" in what
    ]
    assert len(chains) == 2 * sum(a + b for a, b in her.gangs.values())
    drawn = sorted(x for c in _channels(spec).values() for x in c.at_m or ())
    # one of the 64's comes over a port's corner by so much at the most: her class's sheet has the
    # deadeyes, and her own the ports
    room = 0.061 if drawn else 0.0
    for foot, head in chains:
        for deck in ("lower", "upper"):
            wide, high = sizes[deck]
            for x, sill, *_ in ports[deck]:
                low, top = max(sill, foot[2]), min(sill + high, head[2])
                for z in (low, (low + top) / 2, top) if low < top else ():
                    at = foot[0] + (head[0] - foot[0]) * (z - foot[2]) / (head[2] - foot[2])
                    assert abs(at - x) > wide / 2 - room, (deck, x, foot, head)
    # each deadeye of the 64's stands where her sheet draws it, the chain going down from it
    assert all(c.at_m for c in _channels(spec).values()) is bool(drawn)
    assert bool(drawn) is (her.file == SIXTY_FOUR)
    if drawn:
        assert sorted(head[0] for _, head in chains)[::2] == pytest.approx(drawn, abs=0.02)


@pytest.mark.parametrize("aback", [False, True], ids=["drawing", "aback"])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
@BOTH
def test_no_shroud_of_hers_goes_through_a_braced_sail(rig_page, her, tack, aback):  # noqa: F811
    for share in (0.0, 0.5, 1.0):
        ship, sign = load_ship(SHIPS / her.file), 1.0 if tack == "starboard" else -1.0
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
  const over = o.inside.faces.filter(f => f.cls === 'deckhead' && !/gallery/.test(f.what));
  const at = f => { const x = f.pts.map(p => p[0]);
    return [Math.min(...x), Math.max(...x), f.pts[0][2]]; };
  const walls = o.inside.faces.filter(f => f.cls === 'wall' && !/galley/.test(f.what))
    .map(f => [f.pts[0][0], f.n[0]]);
  return {over: over.map(at), walls, lit: o.lit, stirs: o.stirs,
    holes: o.holes.filter(h => h.port).map(h => [h.deck, (h.quad[0][0] + h.quad[1][0]) / 2])};
"""


@needs_node
@BOTH
def test_her_decks_are_open_under_what_is_raised_and_her_waist_to_the_sky(tmp_path, her):
    hull = load_spec(SHIPS / her.file).hull
    decks, walls = dict(hull.profile.decks_m), dict(hull.bulkheads_m)
    got = _node(tmp_path, _guns(_sails_set(her.file, True), "run_out"), OPENED)
    assert got["lit"] and got["stirs"]
    wardroom, galley = walls["upper"]
    (coach,) = walls["quarterdeck"]
    # (the one before her galley is the galley's own, with its doorway)
    assert sorted({round(x, 2) for x, _ in got["walls"]}) == sorted([wardroom, coach])
    # under the quarterdeck to her main mast, which comes up by its end; the poop; the forecastle
    quarter, castle = decks["quarterdeck"][-1][0], decks["forecastle"][0][0]
    poop = decks["roundhouse"][-1][0]
    low = [[a, f] for a, f, z in got["over"] if z < 4.0]
    for aft, fore in [[a, f] for a, f, z in got["over"] if z > 4.0]:
        under_quarterdeck = aft >= wardroom - 0.01 and fore < quarter + 1.0
        under_forecastle = aft > castle - 1.0 and fore <= galley + 0.01
        assert under_quarterdeck or under_forecastle, (aft, fore)
    assert any(abs(fore - poop) < 0.1 for _, fore, _z in got["over"])
    holes = {deck: [x for d, x in got["holes"] if d == deck] for deck, _ in got["holes"]}
    # the aftmost of both too, her wardroom's and her captain's, for her rooms are behind them
    ports = {deck: [p[0] for p in at] for deck, at in hull.profile.ports_m}
    assert sorted(holes["upper"]) == pytest.approx(sorted(2 * ports["upper"]))
    assert sorted(holes["quarterdeck"]) == pytest.approx(
        sorted(2 * ports["quarterdeck"][her.ports])
    )
    # and her lower gun deck from end to end of it, seen by its own ports
    assert len(holes["lower"]) == 2 * len(dict(hull.profile.ports_m)["lower"]) == 2 * her.lower
    assert min(a for a, _ in low) == pytest.approx(decks["lower"][0][0])
    assert max(f for _, f in low) == pytest.approx(decks["lower"][-1][0])


@BOTH
def test_her_galley_is_given_without_what_stands_a_deck_below(her):
    galley = dict(load_spec(SHIPS / her.file).hull.galley_m)
    # (the 74's stove stands back in a recess of its wall, and the 64's before a straight one)
    besides = set(GALLEY_BESIDES) - ({"recess"} if her.file == SIXTY_FOUR else set())
    assert not set(GALLEY_ELSEWHERE) & set(galley) and besides == set(GALLEY_BESIDES) & set(galley)
    doc = yaml.safe_load((SHIPS / her.file).read_text("utf-8"))
    del doc["hull"]["galley_m"]["stove"]
    with pytest.raises(ShipFileError, match="and stove, funnel, sick_berth at the least"):
        ship_from_dict(doc, source="a test's")
    doc["hull"]["galley_m"]["stove"] = [22.0, 24.0, 0.98, 1.42]
    with pytest.raises(ShipFileError, match="abaft its fore end"):
        ship_from_dict(doc, source="a test's")


GALLEY = """
  const I = require(d.inside), sk = P.buildSkeleton(d.graph, d.snap);
  const o = I.opened(d.graph, sk, !!d.cleared), F = o.spaces.find(s => s.id === 'forecastle');
  const S = F.shape, m = F.made(), n = {}, out = [];
  const count = f => n[f.what] = (n[f.what] || 0) + 1;
  m.faces.concat(F.shell).forEach(f => { count(f); f.pts.forEach(p => {
    const [x, y, z] = p, free = f.what === "the galley's funnel" || f.what === 'the fore mast'
      || (f.what === "the galley's door" && Math.abs(y) < 1.3 && x > S.aft - 1.3); // open, abaft it
    if (!p.every(isFinite) || (!free && (Math.abs(y) > S.side(x, z) + 0.05
      || z > S.head(x) + 0.1 || z < S.deck(x) - 0.06 || x > S.fore + 0.02)))
      out.push([f.what, p.map(v => +v.toFixed(2))]); }); });
  const starts = ['galley', 'sick berth'].map(w => F.start(w));
  const day = (test) => { let t = 0, k = 0; m.faces.forEach(f => f.pts.forEach((p, i) => {
    if (test(p, f)) { t += f.light[i][0]; k++; } })); return t / k; };
  const deck = (x, y) => (p, f) => f.what === 'the deck' && Math.abs(p[0] - x) < 0.8
    && Math.abs(p[1] - y) < 1;
  return {n, out: out.slice(0, 5), free: starts.map(s => F.may(s.at[0], s.at[1])),
    at: starts.map(s => s.at), named: starts.map(s => F.named(s.at)),
    walls: o.inside.faces.filter(f => f.cls === 'wall' && !/galley/.test(f.what))
      .map(f => f.pts[0][0]),
    sees: {waist: F.sees([5, 0, 5.2]), abeam: F.sees([18, 30, 9]), on: F.sees([18, 0, 7.1])},
    port: day(deck(d.port[0], d.port[1])), middle: day(deck(21.5, 0)),
    booms: o.figures.filter(f => /lower.studding/.test(f.id)).map(f => f.pts.map(p => p[1])),
    holes: o.holes.filter(h => h.port && h.deck === 'upper' && h.quad[0][0] > 14).length};
"""


@needs_node
@pytest.mark.parametrize("cleared", [False, True])
@pytest.mark.parametrize("guns", ["run_out", "secured"])
@BOTH
def test_her_galley_and_her_sick_berth_are_within_her(tmp_path, her, guns, cleared):
    data = {**_guns(_sails_set(her.file, True), guns), "cleared": cleared, "port": her.port}
    got = _node(tmp_path, data, GALLEY)
    assert got["out"] == []
    there, hull = got["n"], load_spec(SHIPS / her.file).hull
    wall = dict(hull.bulkheads_m)["upper"][1]
    assert all(abs(x - wall) > 1 for x in got["walls"]), "the wall is the galley's own, with a door"
    for what in ("the bulkhead before the galley", "the galley's door", "the boatswain's cabin"):
        assert there[what] > 4, what
    assert there["the carpenter's cabin"] and there["the topsail-sheet bitts"]
    assert "the riding bitts" not in there and "the manger" not in there
    # cleared for action the fire is out, and the canvas and the cots are struck below
    assert ("the sick berth's canvas" in there) is not cleared
    assert ("the galley fire" in there) is not cleared
    assert got["free"][0] and got["named"][0] == "in her galley"
    if not cleared:
        assert got["free"][1] and got["named"][1] == "in her sick berth"
    for a, b in got["booms"]:  # from her side outward, none of them across her
        assert a * b > 0 and abs(a) > 4.0
    assert got["sees"]["waist"] and not got["sees"]["on"]
    assert got["sees"]["abeam"] is (guns == "run_out"), "in by an open port, and by no shut one"
    assert got["holes"] == (4 if guns == "run_out" else 0)
    if guns == "run_out":
        assert got["port"] > 1.1 * got["middle"], "the day falls off from her ports"


ROOMS = """
  const I = require(d.inside), Q = require(d.inside.replace('inside.js', 'rooms.js'));
  const sk = P.buildSkeleton(d.graph, d.snap), o = I.opened(d.graph, sk, !!d.cleared);
  const one = (id, R) => { const s = o.spaces.find(q => q.id === id), m = s.made(), S = R.shape;
    const n = {}, out = [], G = S.gallery;
    m.faces.forEach(f => { n[f.cls] = (n[f.cls] || 0) + 1; f.pts.forEach(p => {
      const [x, y, z] = p, a = Math.abs(y), side = S.side(Math.max(x, S.stern(z) + 0.05), z);
      const box = a < G.out && x > G.x[0] - 0.6 && x < G.x[1];
      const aft = (box && S.walk ? S.walk : S).stern(z); // her quarter galleries run aft past it
      if (!p.every(isFinite) || (a > side + 0.03 && !box) || x < aft - 0.01
        || x > S.fore + 0.01 || z > S.head(x) + (box ? 0.3 : 0.04)
        || z < S.deck(Math.max(x, S.end)) - 0.6)
        out.push([f.what, p.map(v => +v.toFixed(2))]); }); });
    const hits = R.stands.filter(t => !S.guns.includes(t) && S.guns.some(g =>
      t[1] > g[0] && t[0] < g[1] && t[3] > g[2] && t[2] < g[3]));
    const from = s.start(id), aside = s.walk(from.at, 0, id === 'cabin' ? 1.1 : 0),
      window = s.walk(aside, -9, 0), fore = s.walk(from.at, 9, 0);
    return {out: out.slice(0, 4), n, hits, guns: S.guns.length, at: from.at, window, fore,
      deck: S.deck(from.at[0]), head: S.head(from.at[0]), on: S.on, band: S.band,
      tier: G.form.index, named: s.named(from.at), lights: S.sternLights.length,
      lit: m.faces.every(f => f.light.length === f.pts.length && f.light.flat().every(isFinite)),
      holds: s.holds(from.at), sees: [s.sees([-60, 0, 8]), s.sees([20, 0, 8])],
      stern: S.stern(from.at[2]), table: n.leather || 0, end: S.end, wall: S.wall, walled: S.fore};
  };
  return {cabin: one('cabin', o.rooms), wardroom: one('wardroom', o.rooms.under),
    panes: o.rooms.panes.length + o.rooms.under.panes.length, ids: o.spaces.map(s => s.id),
    across: o.holes.filter(h => h.across).length,
    // (the corner pieces' own, painted after the *Aigle*'s, left out)
    blind: o.inside.faces.filter(f => f.cls === 'blind' && !/gallery/.test(f.what)).length};
"""


@needs_node
@pytest.mark.parametrize("cleared", [False, True])
@BOTH
def test_her_captains_rooms_and_her_wardroom_lie_within_her(tmp_path, her, cleared):
    data = {**_guns(_sails_set(her.file, True), "secured"), "cleared": cleared}
    got = _node(tmp_path, data, ROOMS)
    assert got["ids"] == ["cabin", "wardroom", "forecastle"]
    # the lights across her stern in each row, the upper set in the bulkhead before her open stern
    # gallery, which is one cut in her stern; three to a quarter gallery in each tier; none blind
    across = 2 * her.lights
    assert got["across"] == across + 1 and got["panes"] == across + 2 * 2 * 3 and got["blind"] == 0
    for room, deck, row, guns in (
        ("cabin", "quarterdeck", 1, her.captains),
        ("wardroom", "upper", 0, 4),
    ):
        r = got[room]
        assert r["out"] == [] and r["lit"], room
        assert (r["on"], r["band"], r["tier"], r["lights"]) == (deck, row, row, her.lights)
        assert r["guns"] == guns and r["hits"] == [], "nothing is set where a gun stands"
        assert r["holds"] and r["sees"] == [True, False]
        # he stands on that deck and under its beams (in the 64's cabin stooping, for her poop is
        # drawn at its height at her side), and comes to the windows and not past the wall
        assert r["deck"] + 1.0 < r["at"][2] < r["head"] - 0.2
        assert r["window"][0] < r["end"] + 0.1 and r["fore"][0] < r["walled"]
        assert (r["table"] > 0) is not cleared
    assert got["cabin"]["named"] == "in her great cabin"
    assert got["wardroom"]["named"] == "in her wardroom"
    assert cleared or got["wardroom"]["table"] > got["cabin"]["table"], "a chair to each officer"


WALK = """
  const I = require(d.inside), o = I.opened(d.graph, P.buildSkeleton(d.graph, d.snap));
  const at = w => o.inside.faces.filter(f => f.what === w).map(f => f.pts).flat();
  const ends = (L, i) => [Math.min(...L.map(p => p[i])), Math.max(...L.map(p => p[i]))];
  const walk = at('her stern gallery'), rail = at("her stern gallery's rail");
  return {walk: [0, 1, 2].map(i => ends(walk, i)), rail: [0, 1, 2].map(i => ends(rail, i))};
"""


@needs_node
@BOTH
def test_her_stern_gallery_lies_between_the_bulkhead_and_her_stern(tmp_path, her):
    hull = load_spec(SHIPS / her.file).hull
    (screen, top), decks = dict(hull.cabin_m)["stern_gallery"], dict(hull.profile.decks_m)
    got = _node(tmp_path, _guns(_sails_set(her.file, True), "secured"), WALK)
    (aft, fore), (larboard, starboard), (floor, over) = got["walk"]
    stern = min(x for x, z in hull.profile.stern_m if 5.5 < z < 7.9) - 0.05
    assert fore == pytest.approx(screen) and stern <= aft < screen - 1.0
    assert -larboard == pytest.approx(starboard) and 3.0 < starboard < 4.0
    deck = decks["quarterdeck"][0][1]
    assert deck < floor < deck + 0.1 and over < decks["roundhouse"][0][1]
    # its rail by her stern, as high over the floor as her sheet has it (ZAZ1359, ZAZ1279)
    assert got["rail"][2][1] == top == pytest.approx(floor + her.rail, abs=0.05)
    assert got["rail"][0][1] < screen - 0.5


@BOTH
def test_the_officers_mess_is_her_wardroom_by_the_games_own_place(her):
    from test_below import _at_sea

    from freesail.api import queries
    from freesail.ui.painter import FROM

    w = _at_sea(her.file)
    assert w.submit("go to the wardroom").kind == "person.moved"
    assert queries.snapshot(w)["stand"] == {"place": "wardroom"}
    assert FROM["wardroom"] == "from her wardroom"
    w.submit("come on deck")
    w.submit("go to the cabin")
    assert queries.snapshot(w)["stand"] == {"place": "cabin"}
    # aboard the frigate the same order is the gunroom's, as it was
    frigate = _at_sea("frigate-36.yaml")
    frigate.submit("go to the wardroom")
    assert queries.snapshot(frigate)["stand"] == {"place": "gunroom"}


@pytest.mark.parametrize(
    "change, words",
    [
        ({"wall": [-20.0]}, "is the aftmost of the walls of her upper deck"),
        ({"deck": "hurricane"}, "her wardroom .* on 'hurricane'"),
        ({"partition": [0.3]}, "the hull's wardroom_m is .* give, with her bulkheads_m"),
    ],
)
def test_a_wardroom_that_could_not_be_is_refused_in_words(change, words):
    doc = yaml.safe_load((SHIPS / SEVENTY_FOUR).read_text("utf-8"))
    doc["hull"]["wardroom_m"] |= change
    with pytest.raises(ShipFileError, match=words):
        ship_from_dict(doc, source="a test's")


@BOTH
def test_her_rooms_figures_lie_within_her_and_in_their_order(her):
    hull = load_spec(SHIPS / her.file).hull
    decks = {word: (line[0][0], line[-1][0]) for word, line in hull.profile.decks_m}
    walls = dict(hull.bulkheads_m)
    for deck, at in walls.items():
        assert list(at) == sorted(at) and decks[deck][0] < at[0] and at[-1] < decks[deck][1]
    cabin, wardroom, galley = (dict(h) for h in (hull.cabin_m, hull.wardroom_m, hull.galley_m))
    screen = cabin["stern_gallery"][0]
    assert decks["roundhouse"][0] < screen < cabin["lockers"][0] < cabin["wall"][0]
    assert cabin["wall"][0] < walls["quarterdeck"][0] < decks["roundhouse"][1]
    assert decks["upper"][0] < wardroom["lockers"][0] < wardroom["rudder_head"][0]
    assert wardroom["rudder_head"][0] < wardroom["pantries"][0] < wardroom["wall"][0]
    assert decks["forecastle"][0] < walls["upper"][1] <= galley["stove"][0]
    assert galley["stove"][1] < galley["sick_berth"][1] < decks["upper"][1]


WITHIN = """(d) => {
  const o = Inside.opened(d.graph, Projection.buildSkeleton(d.graph, d.snap));
  const f = ShipGL.meshOf(o, { hull: 'flat', noFlags: true }).hull.fill, N = 18, T = [];
  for (let i = 0; i < f.n; i += 3 * N) {
    const g = o.figures[f.a[i + 13] - 1];
    const p = [0, 1, 2].map(k => [0, 1, 2].map(j => f.a[i + k * N + j]));
    if (g && g.kind === 'hull' && g.part === 'side' && p.every(q => q[1] > 0.3)) T.push(p);
  }
  return [o.rooms, o.rooms.under].map(r => { const S = r.shape; let most = -9, seen = 0;
    for (let x = S.end; x < S.fore; x += 0.11)
     for (let z = S.deck(x) + 0.03; z < S.head(x); z += 0.07)
      for (const [a, b, c] of T) {
        const n = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]);
        if (Math.abs(n) < 1e-9) continue;
        const u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / n;
        const v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / n;
        if (u < 0 || v < 0 || u + v > 1) continue;
        seen++;
        most = Math.max(most, S.lined(x, z) - (u * a[1] + v * b[1] + (1 - u - v) * c[1]));
      }
    return [most, seen];
  });
}"""


@BOTH
def test_no_piece_of_her_side_stands_within_her_rooms(rig_page, her):  # noqa: F811
    """As the card is given it: her side carried round her quarter was laid in chords that came up
    to 0.43 m into the 74's wardroom, and right across the 64's stern."""
    for most, seen in rig_page.evaluate(WITHIN, _guns(_sails_set(her.file, True), "secured")):
        assert seen > 500 and most < 0.0
