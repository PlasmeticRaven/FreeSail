"""Her captain's rooms (package 135, the frigate's trial, step 4; the owner's V-g85 and V-g88;
docs/design/Plan-Package135-Frigate.md; `client/rooms.js`, `ShipGL`'s `roomOf`).

- **Her file** gives them (`cabin_m`), the frigate's alone, each figure with its source; one that
  could not be is refused in words, and a ship saved before them has them from her file.
- **The rooms** lie within her: no corner of them outside her side, her stern or her galleries, nor
  through the deck over; five stern lights and three to a gallery, where she is filed to have them.
- **A person in them** goes to every window's glass, into both galleries and both rooms before the
  cabin, and through no wall and no table.
- **The day** falls off from the windows, and is less in the rooms before the cabin.
- **The page** is told where he is, and of her bulkheads down; a model's picture from below is as
  it was. `go to the cabin` puts the eye there, and `come on deck` takes it out.
- **Through the glass** is what the deck sees looking aft, and nothing left out of it ("nothing
  should be extraneously hidden in the cabin view, except what the hull actually hides"). From
  without, near her windows, one sees in; from far off they are shut and dark, and by night they
  have the lamp's colour when she shows lights. Drawn for no eye that cannot see them.
"""

from __future__ import annotations

import json
import math
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import yaml
from test_inside import _guns
from test_rigging import FRIGATE, _node, needs_node
from test_ship_gl_depth import CLIENT, SHIPS, VIEW_SCRIPTS, _sails_set

from freesail.core import replay
from freesail.ship.loader import load_ship, load_spec, ship_from_dict
from freesail.ship.schema import CABIN_KEYS, ShipFileError

HEADER = "const I = require(d.inside), Q = require(d.inside.replace('inside.js', 'rooms.js'));\n"
HEADER += "const sk = P.buildSkeleton(d.graph, d.snap), o = I.opened(d.graph, sk, !!d.cleared);\n"
HEADER += "const R = o.rooms, S = R && R.shape;\n"


def _rooms(tmp_path, body: str, guns: str = "secured", **extra) -> Any:
    return _node(tmp_path, {**_guns(_sails_set(FRIGATE, True), guns), **extra}, HEADER + body)


# -- her file ------------------------------------------------------------------------------------

# what of a cabin's keys the frigate has not: her lockers begin at her deck's end
NOT_HERS = ("lockers", "stern_gallery", "skylight")


def test_the_frigates_file_gives_her_rooms_with_their_source():
    rooms = dict(load_spec(SHIPS / FRIGATE).hull.cabin_m)
    assert list(rooms) == [k for k in CABIN_KEYS if k not in NOT_HERS]
    assert all(len(rooms[k]) == len(CABIN_KEYS[k]) for k in rooms)
    # the coach to larboard with the mizzen, the bed place to starboard (ZAZ2564)
    assert (
        rooms["partition"][0] > 0
        and rooms["wall"][0] < dict(load_spec(SHIPS / FRIGATE).hull.bulkheads_m)["upper"][0]
    )
    text = (SHIPS / FRIGATE).read_text("utf-8")
    note = text[: text.index("  cabin_m:")].rstrip().splitlines()[-1]
    assert "ZAZ2564" in note and "ZAZ2561" in note and "Drawn only" in note


@pytest.mark.parametrize(
    "change, words",
    [
        ({"wall": [-5.0]}, "stands abaft the walls of her upper deck"),
        ({"doors": [1.5]}, "give, with her bulkheads_m, each of"),
        ({"wall": "aft"}, "give, with her bulkheads_m, each of"),
        ({"chart_room": [1.0]}, "give, with her bulkheads_m, each of"),
    ],
)
def test_rooms_that_could_not_be_are_refused_in_words(change, words):
    doc = yaml.safe_load((SHIPS / FRIGATE).read_text("utf-8"))
    doc["hull"]["cabin_m"] |= change
    with pytest.raises(ShipFileError, match=words):
        ship_from_dict(doc, source="a test's")


def test_a_ship_saved_before_her_rooms_has_them_from_her_file():
    spec = load_ship(SHIPS / FRIGATE).spec
    filed, spec.hull.cabin_m = spec.hull.cabin_m, None
    assert "cabin_m" not in spec.hull.__getstate__()
    walls = spec.hull.bulkheads_m
    replay._tops_now(SimpleNamespace(spec=spec))
    assert spec.hull.cabin_m == filed is not None and spec.hull.bulkheads_m == walls


# -- the rooms -----------------------------------------------------------------------------------


@needs_node
@pytest.mark.parametrize("cleared", [False, True])
def test_the_rooms_lie_within_her(tmp_path, cleared):
    """Every corner of every face: inside her side or a gallery's own face, before her stern, over
    the deck and under the one above (by a plank's breadth and one face's lap behind another)."""
    got = _rooms(
        tmp_path,
        """
  const W = Q.within(R, R.open), G = S.gallery, out = [], n = {};
  W.faces.forEach(f => { n[f.cls] = (n[f.cls] || 0) + 1; f.pts.forEach(p => {
    const [x, y, z] = p, a = Math.abs(y), aft = Math.max(x, S.stern(z) + 0.02);
    const side = S.side(aft, z), box = a < G.form.face(x, z) && x > S.stern(z) && x < G.x[1];
    const without = a > side + 0.02 ? !box : x < S.stern(z);
    if (!p.every(isFinite) || without || x > S.fore || z > S.head(x) + 0.04
      || z < S.deck(Math.max(x, S.end)) - 0.06) out.push([f.cls, p]); }); });
  return {out: out.slice(0, 5), n, faces: W.faces.length, lamp: W.lamp,
    light: W.faces.every(f => f.light.length === f.pts.length && f.light.flat().every(isFinite)),
    lights: [S.sternLights, S.galleryLights], sides: [S.stern(3.6), G.out]};
""",
        cleared=cleared,
    )
    assert got["out"] == [] and got["light"]
    stern, gallery = got["lights"]
    hull = _sails_set(FRIGATE, True)["graph"]["hull"]
    low, high, number, half = hull["profile"]["form"]["stern"]["lights_m"][0]
    assert len(stern) == number and all(w[2:] == [low, high] for w in stern)
    assert max(abs(y) for w in stern for y in w[:2]) < half
    aft, fore, _, _, top, each = hull["cabin_m"]["gallery_lights"]
    assert len(gallery) == each and all(aft < w[0] < w[1] < fore and w[3] == top for w in gallery)
    # cleared for action, her doors, her tables and the captain's cot are struck below
    assert ("door" in got["n"]) is not cleared and ("linen" in got["n"]) is not cleared
    assert got["n"]["seat"] and got["n"]["timber"]  # the lockers, and the mizzen through the coach


@needs_node
def test_her_windows_are_windows_and_her_walls_come_down(tmp_path):
    body = """
  const count = (o) => { const n = {}; o.inside.faces.forEach(f => n[f.cls] = (n[f.cls] || 0) + 1);
    return {walls: n.wall || 0, sash: n.sash || 0, doors: n.door || 0}; };
  const hers = f => f.part === 'light' || f.part === 'gallery';
  const again = I.opened(d.graph, sk, !!d.cleared), holes = (test) => o.holes.filter(test).length;
  return {...count(o), marks: o.figures.filter(f => hers(f) && !f.undrawn).length,
    panes: R.panes.length, across: holes(h => h.across), ways: holes(h => h.sign && !h.port),
    key: o.holesKey, kept: o.figures.every((f, i) => !hers(f) || f === again.figures[i])};
"""
    plain, cleared = _rooms(tmp_path, body), _rooms(tmp_path, body, cleared=True)
    for got in (plain, cleared):
        assert got["marks"] == 0 and got["kept"], "no dark mark is left, and her hull is kept"
        assert got["across"] == 5 and got["panes"] == 11 and got["ways"] == 2 and got["sash"] > 100
    assert plain["walls"] == 1 and plain["doors"] > 0
    assert cleared["walls"] == 0 and cleared["doors"] == 0 and cleared["key"] != plain["key"]


@needs_node
def test_a_person_goes_to_every_window_and_through_no_wall(tmp_path):
    got = _rooms(
        tmp_path,
        """
  const at = (p) => [+p[0].toFixed(2), +p[1].toFixed(2)], from = Q.start(R);
  const go = (...steps) => steps.reduce((p, s) => Q.walk(R, p, s[0], s[1]), from);
  // to each stern light's glass, clear of the table, and to each gallery's
  const glass = S.sternLights.map(w => { const y = (w[0] + w[1]) / 2;
    return at(go([-2.1, 0], [0, y - 1.15], [-3, 0])); });
  const door = (S.way[0] + S.way[1]) / 2 - (from[0] - 2.1);
  const into = [1, -1].map(s => at(go([-2.1, 0], [0, s > 0 ? 1 : -4], [door, 0], [0, s * 8])));
  return {from: at(from), eye: from[2] - S.deck(from[0]), held: Q.holds(R, from), glass, into,
    wall: at(go([0.45, -0.9], [6, 0])), bed: at(go([0.3, 0.4], [6, 0])),
    coach: at(go([0.15, 0], [0, -2.7], [6, 0])), table: at(go([0.15, 0], [0, -1.1], [-6, 0])),
    stern: S.stern(3.7), fore: S.fore, out: S.gallery.out, wallX: S.wall, part: S.partition};
""",
    )
    assert got["held"] and got["eye"] == pytest.approx(1.65)
    for (x, y), want in zip(got["glass"], (-2.24, -1.12, 0, 1.12, 2.24), strict=True):
        assert x - got["stern"] < 0.45 and abs(y - want) < 0.2, got["glass"]
    for (x, y), sign in zip(got["into"], (1, -1), strict=True):
        assert 4.2 < sign * y < got["out"] and -22 < x < -21, got["into"]
    assert got["wall"][0] < got["wallX"], "stopped by the wall between the doors"
    assert got["wallX"] < got["bed"][0] < got["fore"] and got["bed"][1] > got["part"]
    assert got["wallX"] < got["coach"][0] < got["fore"] and got["coach"][1] < got["part"]
    assert got["table"][0] > -20.6, "and by the table"


@needs_node
def test_the_glass_is_put_to_the_pane_of_the_window_looked_at(tmp_path):
    """From by the table, looking at each stern window's middle: the glass is at that window, within
    its pane and clear of its bars, and so at each gallery's from the gallery; looking at the wall
    between two windows, forward, or at a gallery's from the cabin, it is at his own eye."""
    got = _rooms(
        tmp_path,
        """
  const eye = Q.start(R), unit = v => v.map(x => x / Math.hypot(...v));
  const at = (from, to) => Q.toPane(R, from, unit(to.map((v, i) => v - from[i])));
  const mid = p => [0, 1, 2].map(i => p.pts.reduce((s, q) => s + q[i], 0) / 4);
  const stern = R.panes.filter(p => p.n[0] < -0.5), sides = R.panes.filter(p => p.n[0] > -0.5);
  const off = (p, q) => Math.abs([0, 1, 2].reduce((s, i) => s + (q[i] - p.pts[0][i]) * p.n[i], 0));
  const each = (ps, from) => ps.map(p => { const q = at(from(p), mid(p));
    return q && [off(p, q), Math.hypot(...[0, 1, 2].map(i => q[i] - mid(p)[i]))]; });
  const between = mid(stern[1]).map((v, i) => (v + mid(stern[2])[i]) / 2);
  return {stern: each(stern, () => eye), between: at(eye, between), ahead: at(eye, [-12, 1, 3.6]),
    sides: each(sides, p => [-21.5, Math.sign(p.n[1]) * 4.3, 3.7]), far: at(eye, mid(sides[0])),
    coach: at([-15, -2, 3.4], mid(stern[0]))};
""",
    )
    assert len(got["stern"]) == 5 and len(got["sides"]) == 6
    for off, moved in got["stern"] + got["sides"]:
        assert off == pytest.approx(0.03, abs=0.005) and moved < 0.2
    assert got["between"] is got["ahead"] is got["far"] is got["coach"] is None


@needs_node
def test_the_day_falls_off_from_the_windows(tmp_path):
    """The share of the day on the lockers, on the cabin's deck far forward and in the coach; more
    in the coach with its ports open; less under the table than beside it. And the lamp's, by it and
    far from it."""
    body = """
  const W = Q.within(R, R.open), mean = (test, k) => { let s = 0, n = 0;
    W.faces.forEach(f => f.pts.forEach((p, i) => { if (f.n[2] > 0.9 && test(p, f.cls)) {
      s += f.light[i][k]; n++; } })); return s / n; };
  const floor = (x0, x1, y0, y1) => (p, c) => /square|boards/.test(c) && p[0] > x0 && p[0] < x1
    && p[1] > y0 && p[1] < y1;
  return {seat: mean((p, c) => c === 'seat', 0), fore: mean(floor(-19.6, -19.1, 2, 4), 0),
    coach: mean(floor(-16, -12.5, -4, -1), 0), under: mean(floor(-21.2, -20.7, -0.6, 0.6), 0),
    beside: mean(floor(-21.2, -20.7, 1.4, 2.4), 0), lamp: mean((p, c) => c === 'chart', 1),
    dark: mean(floor(-16, -12.5, -4, -1), 1)};
"""
    got, open_ = _rooms(tmp_path, body), _rooms(tmp_path, body, guns="run_out")
    assert got["seat"] > got["fore"] + 0.05 > got["coach"] + 0.1
    assert open_["coach"] > got["coach"] + 0.02
    assert got["under"] < got["beside"] - 0.03
    assert got["lamp"] > 0.7 and got["dark"] < 0.1


@needs_node
def test_they_are_drawn_for_an_eye_that_sees_into_them_and_no_other(tmp_path):
    body = """
  const eyes = {cabin: Q.start(R), gallery: [-21.4, 4.5, 3.7], coach: [-15, -2, 3.4],
    astern: [-40, 3, 4], abeam: [-22, 20, 5], far: [-100, 0, 4], speck: [-500, 0, 4],
    quarterdeck: [-12, 0, 5.6], gun_deck: [-8, 0, 3.2], forecastle: [14, 0, 5.3],
    ahead: [60, 0, 5]};
  const out = {}; Object.keys(eyes).forEach(k => out[k] = Q.sees(R, eyes[k])); return out;
"""
    seen = {k for k, v in _rooms(tmp_path, body).items() if v}
    assert seen == {"cabin", "gallery", "coach", "astern", "abeam", "far", "speck"}
    down = {k for k, v in _rooms(tmp_path, body, cleared=True).items() if v}
    assert down == seen | {"gun_deck"}, "her bulkheads down, the cabin is seen from the gun deck"


# -- any other ship (the groundwork for every ship) ------------------------------------------------

# a captain's cabin for the razee, whose captain lives on her quarterdeck under the roundhouse:
# where it might be, for the code to be tried by and no reading of her sheets
RAZEE = {
    "bulkheads_m": {"quarterdeck": [-17.6]},
    "cabin_m": {
        "deck": "quarterdeck",
        "wall": [-20.9],
        "partition": [0.4],
        "doors": [1.5, 1.2],
        "lockers": [-25.0],
    },
}


def _with(path: str, keys: dict) -> Any:
    doc = yaml.safe_load((SHIPS / path).read_text("utf-8"))
    doc["hull"] |= keys
    return ship_from_dict(doc, source="a test's")


@needs_node
def test_her_captains_rooms_are_on_the_deck_her_file_names(tmp_path):
    """The razee's: on her quarterdeck, under the roundhouse, with the stern windows and the gallery
    that are at its height; inside her, walked from the windows to her side's own gallery and out by
    the door, and her guns on that deck stand in it with their ports open."""
    from test_ship_gl_depth import _state

    data = _guns(_state(_with("razee-44.yaml", RAZEE), 60.0), "run_out")
    assert data["graph"]["hull"]["cabin_m"]["deck"] == ["quarterdeck"]
    got = _node(
        tmp_path,
        {**data, "cleared": False},
        HEADER
        + """
  const W = Q.within(R, R.open), G = S.gallery, out = [], from = Q.start(R);
  W.faces.forEach(f => f.pts.forEach(([x, y, z]) => { const a = Math.abs(y);
    const side = S.side(Math.max(x, S.stern(z) + 0.02), z);
    const box = a < G.form.face(x, z) + 0.001 && x > S.stern(z) && x < G.x[1];
    if (![x, y, z].every(isFinite) || (a > side + 0.02 ? !box : x < S.stern(z) - 0.001)
      || x > S.fore + 1e-6 || z > S.head(x) + 0.04) out.push([f.what, x, y, z]); }));
  const go = (...m) => m.reduce((p, s) => Q.walk(R, p, s[0], s[1]), from);
  const way = (S.way[0] + S.way[1]) / 2 - from[0];
  return {out: out.slice(0, 4), deck: S.deck(-21), eye: from[2], start: Q.may(R, from[0], from[1]),
    sills: S.sternLights.map(w => w[2]), lights: S.galleryLights.length, panes: R.panes.length,
    marks: o.figures.filter(f => ['light', 'gallery'].includes(f.part) && !f.undrawn).length,
    ports: [...new Set(R.open.map(h => h.deck))], aft: go([-9, 0]), side: go([way, 0], [0, 9]),
    names: [go([-9, 0]), go([way, 0], [0, 9]), go([0.5, 0.4], [20, 0])].map(p => Q.named(R, p))};
""",
    )
    assert got["out"] == [] and got["start"] and got["marks"] == 0
    assert got["eye"] - got["deck"] == pytest.approx(1.65, abs=0.05) and got["eye"] > 5.4
    assert got["sills"] == [4.62] * 5 and got["panes"] == 5 + 2 * got["lights"] == 11
    assert got["ports"] == ["quarterdeck"] and got["aft"][0] < -26.4 and got["side"][1] > 4.2
    assert got["names"] == [
        "in her great cabin",
        "in her starboard quarter gallery",
        "in her captain's bed place",
    ]


# and one under the brig's flush deck, with a skylight: made up in the same way
BRIG = {
    "bulkheads_m": {"lower": [-5.6]},
    "cabin_m": {
        "deck": "lower",
        "wall": [-7.9],
        "partition": [0.3],
        "doors": [1.15, 0.72],
        "lockers": [-11.6],
        "skylight": [-10.6, -9.1, 0.55, 0.35],
    },
}


def _brig() -> dict:
    from test_ship_gl_depth import _state

    doc = yaml.safe_load((SHIPS / "brig.yaml").read_text("utf-8"))
    upper = doc["hull"]["profile"]["decks_m"]["upper"]
    doc["hull"]["profile"]["decks_m"]["lower"] = [
        [x, round(z - 1.95, 2)] for x, z in upper if -12.9 < x < 0
    ]
    doc["hull"] |= BRIG
    return _guns(_state(ship_from_dict(doc, source="a test's"), 60.0), "run_out")


@needs_node
def test_a_cabin_under_a_flush_deck_has_its_day_by_a_skylight(tmp_path):
    """The brig's: nothing of it out of her side or her stern; the day falls under the skylight and
    fails away from it; it is looked down into from her deck and not from the sea; and clearing for
    action strikes nothing, for no gun is on that deck."""
    data = _brig()
    got = _node(
        tmp_path,
        {**data, "cleared": True},
        HEADER
        + """
  const W = Q.within(R, R.open), out = [], K = S.sky, from = Q.start(R);
  W.faces.forEach(f => f.pts.forEach(([x, y, z]) => { const a = Math.abs(y);
    const well = a < K.half + 0.08 && x > K.x[0] - 0.08 && x < K.x[1] + 0.08 && z < K.high + 0.01;
    if (![x, y, z].every(isFinite) || a > S.side(x, z) + 0.02 || x < S.stern(z) - 0.001
      || x > S.fore + 1e-6 || (z > S.head(x) + 0.04 && !well)) out.push([f.what, x, y, z]); }));
  const day = (cls, by) => { const all = W.faces.filter(f => f.cls === cls && by(f.pts[0][0]));
    return all.reduce((a, f) => a + f.light[0][0], 0) / all.length; };
  return {out: out.slice(0, 4), cleared: R.cleared, holes: R.holes.length, panes: R.panes.length,
    open: R.open.length, eye: from[2] - S.deck(from[0]), head: S.head(from[0]) - from[2],
    under: day('chart', x => x < S.wall), away: day('boards', x => x > S.wall + 1),
    above: Q.sees(R, [-5, 2, 3.2]), sea: Q.sees(R, [-30, 0, 1]), abeam: Q.sees(R, [-10, 9, 1.2]),
    named: Q.named(R, from)};
""",
    )
    assert got["out"] == [] and got["cleared"] is False and got["named"] == "in her great cabin"
    assert got["holes"] == 1 and got["panes"] == 2 and got["open"] == 0
    assert 1.5 < got["eye"] <= 1.65 and got["head"] > 0.09
    assert got["under"] > 0.7 > 2 * got["away"] > 0.3, "the chart on the table, the coach's deck"
    assert got["above"] and not got["sea"] and not got["abeam"]


@pytest.mark.parametrize(
    "keys, words",
    [
        ({"cabin_m": {**RAZEE["cabin_m"], "skylight": [-16, -19, 0.5, 0.3]}}, "give its after end"),
        ({"cabin_m": {**RAZEE["cabin_m"], "deck": "poop"}}, "on 'poop'; her profile's decks_m has"),
        ({"cabin_m": {**RAZEE["cabin_m"], "deck": "upper"}}, "abaft the walls of her upper deck"),
        ({"cabin_m": {"deck": "quarterdeck", "wall": [-20.9]}}, "wall, doors at the"),
        ({"quarters_m": {"lights": [None, None]}}, "a row for each tier"),
        ({"quarters_m": {"foot": ["low"]}}, "a row for each tier"),
        ({"quarters_m": {"rails": 2}}, "rails: yes or no"),
    ],
)
def test_keys_that_could_not_be_hers_are_refused_in_words(keys, words):
    with pytest.raises(ShipFileError, match=words):
        _with("razee-44.yaml", {**RAZEE, **keys})


@needs_node
@pytest.mark.parametrize(
    "path, tiers",
    [
        (FRIGATE, 1),
        ("razee-44.yaml", 1),
        ("sixty-four.yaml", 2),
        ("seventy-four.yaml", 2),
        ("three-decker.yaml", 3),
    ],
)
def test_every_ship_with_galleries_has_them_from_her_own_lines(tmp_path, path, tiers):
    """One over another from the lowest: each leaning aft with her stern, no farther forward than
    the one below it as that one leans, its lights within it and between its rails, and all of it
    outside her side; no plain box of hers and no plain mark is left, and every window is a window.
    What her file says of them is taken before the proportions."""
    from test_ship_gl_depth import _state

    body = (
        HEADER
        + """
  const h = d.graph.hull, T = require(d.inside.replace('inside.js', 'galleries.js')).tiers(h);
  const finite = o.inside.faces.every(f => f.pts.flat().concat(f.n).every(isFinite));
  const mid = Q => (Q.round + Q.aft) / 2;
  // a rail along her quarter goes between her rows of ports, or by the heads of one
  const H = h.profile, size = H.port_size_m, near = (L, x) => L.reduce((b, p) =>
    Math.abs(p[0] - x) < Math.abs(b[0] - x) ? p : b)[1];
  const along = o.inside.faces.filter(f => f.what === 'a rail of hers'
    && f.pts.every(p => p[0] > T[0].fore));
  const over = along.filter(f => Object.entries(H.ports_m).some(([on, r]) => r.some(([x, z]) => {
    const w = size[on][0] / 2, top = z + size[on][1], xs = f.pts.map(p => p[0]);
    const low = Math.min(...f.pts.map(p => p[2])), high = Math.max(...f.pts.map(p => p[2]));
    return top < near(H.rail_m, x) + 0.2 // and not one in the rail itself, over a poop
      && Math.min(...xs) < x + w && Math.max(...xs) > x - w && low < top - 0.2 && high > z;
  }))).length;
  const marks = o.figures.filter(f => ['light', 'gallery'].includes(f.part) && !f.undrawn).length;
  return {finite, over, marks, blind: o.inside.faces.filter(f => f.cls === 'blind').length,
    tiers: T.map(Q => ({rake: Q.rake, rise: Q.rise, base: Q.base, top: Q.top, foot: Q.foot,
      fore: Q.x(Q.fore, Q.base), ahead: Q.x(Q.fore, Q.top), aft: Q.aft, round: Q.round,
      after: Q.x(Q.aft, Q.base),
      out: Q.out(mid(Q), Q.base), lights: Q.lights, stern: Q.stern(Q.base)}))};
"""
    )
    data = _guns(_state(load_ship(SHIPS / path), 60.0), "secured")
    got = _node(tmp_path, {**data, "cleared": False}, body)
    assert got["finite"] and got["marks"] == got["over"] == 0 and len(got["tiers"]) == tiers
    bands = data["graph"]["hull"]["profile"]["form"]["stern"]["lights_m"]
    # her cabin is behind her row of windows, and lit by them; or that and her wardroom behind two
    hers = len([k for k in ("cabin_m", "wardroom_m") if data["graph"]["hull"].get(k)]) == tiers
    windows = (0 if hers else sum(b[2] for b in bands)) * 4
    windows += 0 if hers else sum(2 * 4 * len(t["lights"]) for t in got["tiers"])
    assert got["blind"] == windows + 2 * 12 * tiers
    for i, t in enumerate(got["tiers"]):
        assert 0.15 < t["rake"] < 0.6 and -0.15 < t["rise"] < 0 and 0.5 < t["out"] < 1.0
        assert abs(t["after"] - t["stern"]) < 0.25, "its after end is her stern"
        assert t["aft"] < t["lights"][0][0] and t["lights"][-1][1] < t["round"] + 0.3
        assert all(t["base"] < w[2] < w[3] < t["top"] for w in t["lights"])
        assert (t["foot"] is not None and t["foot"] < t["base"]) if not i else t["foot"] is None
        if i:
            below = got["tiers"][i - 1]
            assert t["base"] > below["top"] and t["fore"] < below["ahead"] + 0.02
    hers = (data["graph"]["hull"].get("quarters_m") or {}).get("lights") or [None] * tiers
    lights = [[-25.5, -24.0, 4.5, 4.4, 5.3, 2]] + [r and [*r[:5], int(r[5])] for r in hers[1:]]
    if path != FRIGATE:
        said = _with(path, {"quarters_m": {"lights": lights, "foot": [3.3], "rails": False}})
        data = _guns(_state(said, 60.0), "secured")
        again = _node(tmp_path, {**data, "cleared": False}, body)
        assert len(again["tiers"][0]["lights"]) == 2 and again["tiers"][0]["foot"] == 3.3
        assert [len(t["lights"]) for t in again["tiers"][1:]] == [
            len(t["lights"]) for t in got["tiers"][1:]
        ]


# -- the stand -----------------------------------------------------------------------------------


def test_the_page_is_told_of_the_cabin_and_a_models_picture_is_not():
    """Aboard the frigate the page's stand is the cabin, with her bulkheads down or standing; the
    stand a model's picture is drawn from is none there, as it was; aboard a ship whose file gives
    no rooms the page's is none too. What is seen of the ships, the sea and the sky is served the
    same below as on deck."""
    from test_crews import world_at

    from freesail.api import queries
    from freesail.world import stands

    w = world_at(49.5, -5.5)
    w.run(5)
    on_deck = queries.snapshot(w)
    assert on_deck["stand"] == {"place": "quarterdeck"}
    w.submit("go to the cabin")
    below = queries.snapshot(w)
    assert below["stand"] == {"place": "cabin"}
    without = ("ships", "seaway", "sun", "weather", "wind", "lights", "wake")
    assert {k: below.get(k) for k in without} == {k: on_deck.get(k) for k in without}
    assert stands.served(w, stands.players(w)) is None, "a model's picture has no stand there"
    w.ship.spec.hull.cabin_m = None
    assert queries.snapshot(w)["stand"] is None


@needs_node
def test_cleared_for_action_by_the_order_her_bulkheads_are_down_in_the_page(tmp_path):
    """Through the game: `clear for action` is given and worked, and what the page is served says
    so, on the quarterdeck and in the cabin; drawn from that, the rooms have no wall, no door, no
    table and no cot. Before it there are all of them. (The page was first told by a field of her
    guns' that nothing in the game sets, and she stood as in peace.)"""
    from own_page import PageClient
    from test_crews import world_at

    from freesail.ui.server import Driver, create_app

    w = world_at(49.5, -5.5)
    w.run(5)
    driver = Driver(w)
    driver.hold()

    def rooms() -> tuple[dict, dict]:
        with PageClient(create_app(driver)) as client:
            snap, ship = client.get("/api/state").json(), client.get("/api/ship").json()
        data = {"graph": ship, "snap": snap, "inside": str(CLIENT / "inside.js")}
        body = "const n = {}; [...Q.within(R, R.open).faces, ...o.inside.faces].forEach(f =>"
        body += " [f.cls, f.what].forEach(k => n[k] = (n[k] || 0) + 1)); return n;"
        cleared = bool(snap["stand"].get("cleared"))
        return snap["stand"], _node(tmp_path, {**data, "cleared": cleared}, HEADER + body)

    down = {"wall", "door", "linen"}
    w.submit("go to the cabin")
    stand, seen = rooms()
    assert stand == {"place": "cabin"} and down <= set(seen), seen
    w.submit("come on deck")
    assert w.submit("clear for action").kind != "order.rejected"
    for _ in range(120):
        w.run(30)
        if w.ship.extra.get("cleared"):
            break
    assert rooms()[0] == {"place": "quarterdeck", "cleared": True}
    w.submit("go to the cabin")
    stand, seen_cleared = rooms()
    assert stand == {"place": "cabin", "cleared": True}
    assert not down & set(seen_cleared), seen_cleared
    assert seen_cleared.get("furniture", 0) < seen["furniture"] / 2, (seen, seen_cleared)


# -- the drawing ---------------------------------------------------------------------------------

# a picture from a place aboard, or from off her, with a brig astern; and with `bare`, from the same
# place, all of it but the ship
LOOK = """(a) => {
  const P = Projection, G = ShipGL, rad = Math.PI / 180, cv = document.getElementById('her-view');
  const s = P.buildSkeleton(a.graph, a.snap), o = Inside.opened(a.graph, s, !!a.cleared);
  const mesh = G.meshOf(o, {}), t = P.buildSkeleton(a.brig.graph, a.brig.snap);
  const others = [{skeleton: t, mesh: G.meshOf(t, {}), heel: 0.05, heading: 1.2,
    at: [-260, 18, 0]}];
  const none = Object.assign({}, s, {figures: []}), empty = G.meshOf(none, {});
  return a.views.map(v => { const how = {light: v.sun || a.sun, wind: 7, haze: 20000,
      others: v.alone ? [] : others, lanterns: v.lanterns || null, finish: true, preserve: true,
      rooms: v.rooms, mesh: v.bare ? empty : mesh};
    how.deck = {at: v.at || Rooms.start(o.rooms), turn: v.turn * rad, rise: (v.rise || 0) * rad,
      fov: (v.fov || 64) * rad};
    const r = G.render(cv, v.bare ? none : o, 0, v.heel || 0, how);
    if (!r) return String(G.failed(cv));
    if (!a.kinds) return cv.toDataURL();
    // what of her is seen, by its kind, from the pass of the figures' numbers
    const ids = G.passes(cv).ids, kinds = {};
    for (let i = 0; i < ids.length; i += 4) {
      const f = o.figures[ids[i] + 256 * ids[i + 1] + 65536 * ids[i + 2] - 1];
      if (f) kinds[f.kind] = (kinds[f.kind] || 0) + 1;
    }
    return kinds; });
}"""


@pytest.fixture(scope="module")
def look():
    from test_ship_gl import DAY_SUN, chromium, decode

    hers, brig = _sails_set(FRIGATE, True), _sails_set("brig.yaml", True)
    for browser in chromium():
        pg = browser.new_page()
        errors: list[str] = []
        pg.on("pageerror", lambda e, kept=errors: kept.append(str(e)))
        pg.on("console", lambda m, kept=errors: kept.append(m.text) if m.type == "error" else None)
        pg.set_content("<canvas id='her-view' width=720 height=450></canvas>")
        pg.add_style_tag(path=str(CLIENT / "style.css"))
        for name in VIEW_SCRIPTS:
            pg.add_script_tag(path=str(CLIENT / name))

        def seen(
            *views: dict, pg: Any = pg, errors: Any = errors, raw: str = "", **extra: Any
        ) -> list:
            data = {**hers, "brig": brig, "sun": DAY_SUN, "views": list(views), **extra}
            got = pg.evaluate(raw or LOOK, data)
            assert not errors, errors
            return (
                got
                if raw or extra.get("kinds")
                else [decode(u)[..., :3].astype(float) for u in got]
            )

        yield seen


@pytest.fixture(scope="module")
def ring(look):
    """The frigate with her guns run out, looked at by `RING`; `within`, the words of what is in her
    rooms, and `always`, of what of them is drawn whether they are or not."""

    class Ring:
        always = frozenset({"a window's bars", "a gun port's side", "a gun port's frame"})
        within: frozenset[str]

        def __call__(self, views, **extra):
            data = _guns(_sails_set(FRIGATE, True), "run_out")
            return look(*views, raw=RING, graph=data["graph"], snap=data["snap"], **extra)

    got = Ring()
    data = _guns(_sails_set(FRIGATE, True), "run_out")
    got.within = frozenset(look(raw=WITHIN, graph=data["graph"], snap=data["snap"]))
    return got


WITHIN = """(a) => { const o = Inside.opened(a.graph, Projection.buildSkeleton(a.graph, a.snap));
  return [...new Set(Rooms.within(o.rooms, o.rooms.open).faces.map(f => f.what))]; }"""
AFT = {"turn": 180.0, "rise": -2.0}


def test_through_the_glass_is_what_the_deck_sees_and_nothing_is_left_out(look):
    """The owner (V-g88): "the windows show the same view outside that the deck would looking
    astern." From the middle of the cabin, near the glass: what is between the bars is, pixel for
    pixel, what is seen from that place with no ship about it at all, less the twentieth that the
    glass takes; and wherever the brig astern is in the one she is in the other."""
    here = {**AFT, "at": [-23.6, 0.0, 3.6]}
    within, bare, empty, clear = look(
        here, {**here, "bare": True}, {**here, "alone": True}, {**here, "bare": True, "alone": True}
    )
    glass = np.abs(empty - 0.95 * clear).max(axis=2) < 3
    assert glass.mean() > 0.3, glass.mean()
    assert (np.abs(within - 0.95 * bare).max(axis=2) < 4)[glass].mean() > 0.995
    brig = np.abs(bare - clear).max(axis=2) > 20
    assert (brig & glass).sum() > 250, "she is seen astern"
    assert (np.abs(within - empty).max(axis=2) > 12)[brig & glass].mean() > 0.99


def test_none_of_her_cloth_or_cordage_hangs_in_the_rooms(look):
    """Her spanker's foot is drawn down through the quarterdeck, over the coach: seen from within,
    there is none of it, nor of any line, but for a speck of its clew out past the stern windows;
    her guns are there. From the deck over them her sails are seen as they were."""
    within = [
        {"at": [-15.0, -2.0, 3.4], "turn": turn, "rise": rise, "fov": 80}
        for turn, rise in ((180.0, 0.0), (0.0, 0.0), (90.0, 20.0), (-90.0, 30.0))
    ]
    *below, above = look(
        *within, {"at": [-12.0, 0.0, 5.6], "turn": 180.0, "rise": 20.0}, kinds=True
    )
    assert set().union(*below) <= {"spar", "gun", "hull", "sail"}
    assert sum(k.get("sail", 0) for k in below) < 10 and sum(k.get("gun", 0) for k in below) > 1000
    assert above["sail"] > 1000


def test_a_skylight_is_let_into_her_deck(look):
    """Her deck has a hole of the skylight's own length and breadth; no other part of her has."""
    got = look(
        **_brig(),
        raw="""(a) => {
  const s = Projection.buildSkeleton(a.graph, a.snap), o = Inside.opened(a.graph, s);
  const whole = Object.assign({}, o, {holes: o.holes.filter(h => !h.down)}), F = 18;
  const area = sk => { const m = ShipGL.meshOf(sk, {}), f = m.hull.fill.a, sum = {};
    for (let i = 0; i < m.hull.fill.n; i += 3 * F) { const g = sk.figures[f[i + 13] - 1];
      const e = [1, 2].map(k => [0, 1, 2].map(j => f[i + k * F + j] - f[i + j]));
      const n = [0, 1, 2].map(j => e[0][(j + 1) % 3] * e[1][(j + 2) % 3]
        - e[0][(j + 2) % 3] * e[1][(j + 1) % 3]);
      if (g) sum[g.part] = (sum[g.part] || 0) + Math.hypot(...n) / 2; }
    return sum; };
  const was = area(whole), is = area(o);
  return Object.keys(was).map(k => [k, was[k] - is[k]]).filter(q => Math.abs(q[1]) > 1e-3); }""",
    )
    assert [part for part, _ in got] == ["deck"]
    assert got[0][1] == pytest.approx(1.5 * 1.1, abs=0.01)


def test_by_day_the_light_comes_in_at_her_stern_and_by_night_there_is_the_lamp(look):
    night = [0.3, -0.4, -0.87]
    day, dark, unlit = look(
        {"turn": 40.0, "rise": -12.0, "at": [-22.1, -2.9, 3.72]},
        {"turn": 40.0, "rise": -12.0, "at": [-22.1, -2.9, 3.72], "sun": night},
        {"turn": 180.0, "rise": 0.0, "at": [-24.0, 0.0, 3.75], "sun": night},
    )
    assert day.mean() > 95 and np.ptp(day.mean(axis=2)) > 100
    # by night warm where the lamp falls, and dark away from it, and outside darker still
    warm = dark[..., 0] - dark[..., 2]
    assert np.percentile(warm, 90) > 40 and np.percentile(dark.mean(axis=2), 5) < 40
    assert np.median(unlit.mean(axis=2)) < 45


def test_from_without_one_sees_in_near_her_and_by_night_her_windows_have_the_lamps_colour(look):
    """From twelve metres astern: by day what is within shows through the glass, in place of the
    dark marks; told to draw no rooms, or from far off, they are shut and dark; by night they are
    the lamp's colour, and shut and dark again on a ship that shows no lights."""
    night, astern = [0.3, -0.4, -0.87], {"turn": 0.0, "rise": -1.0, "fov": 30, "at": [-37, 0, 4.2]}
    day, shut, lit, glow, none, darkened = look(
        astern,
        {**astern, "rooms": False},
        {**astern, "sun": night, "lanterns": "stern lantern"},
        {**astern, "sun": night, "lanterns": "stern lantern", "rooms": False},
        {**astern, "sun": night, "rooms": False},
        {**astern, "sun": night},
    )
    changed = np.abs(day - shut).max(axis=2) > 12
    assert 0.02 < changed.mean() < 0.2, "her windows alone"
    assert day[changed].mean() > shut[changed].mean() + 25
    lamp = glow[changed][:, 0] - glow[changed][:, 2]
    assert np.median(lamp) > 25 and np.median(none[changed]) < 30
    warm = darkened[changed][:, 0] - darkened[changed][:, 2]
    assert np.percentile(warm, 99) < 15, "nor is her lamp seen from near"
    assert (lit[changed][:, 0] - lit[changed][:, 2]).max() > 60


# the same eye and the same ship, laid as a game's first moment lays her and as its second does
MOMENTS = """(a) => {
  const P = Projection, G = ShipGL, cv = document.getElementById('her-view');
  const hers = () => Inside.opened(a.graph, P.buildSkeleton(a.graph, a.snap));
  const first = G.meshOf(hers(), {}), o = hers(), next = G.meshOf(o, {}, first);
  const gl = () => cv.getContext('webgl2'), n = cv.width * cv.height * 4;
  return a.views.map(v => {
    const [one, two] = [first, next].map(mesh => {
      const r = G.render(cv, o, 0, 0, {mesh, light: a.sun, wind: 7, haze: 20000, finish: true,
        preserve: true, deck: {at: v.at, turn: v.turn, rise: v.rise, fov: 0.7}});
      const p = new Uint8Array(n);
      gl().readPixels(0, 0, cv.width, cv.height, gl().RGBA, gl().UNSIGNED_BYTE, p);
      return {p, rooms: r.rooms}; });
    return {rooms: one.rooms && two.rooms, split: first.rest.fill.n !== next.rest.fill.n,
      off: one.p.reduce((k, v, i) => k + (v !== two.p[i] ? 1 : 0), 0)}; });
}"""


def test_her_ports_keep_their_frames_from_one_moment_to_the_next(look):
    """Her ports' frames are laid with her hull in a game's first moment and with her sails from the
    second on. What keeps her sails out of her captain's rooms was as wide as they are at their fore
    end, and her side draws in abaft it, so that it took the upper edges of two frames a side. The
    same pixels now, whichever she is laid with."""
    data = _guns(_sails_set(FRIGATE, True), "run_out")
    views = [
        v
        for side in (5.0, -5.0)
        for v in _ring("her quarter", [-17.0, side, 3.4], math.copysign(90.0, side), (18.0,), 0.4)
    ]
    got = look(*views, raw=MOMENTS, graph=data["graph"], snap=data["snap"])
    assert all(v["rooms"] and v["split"] for v in got), got
    assert not any(v["off"] for v in got), got


# openings of hers, each by an eye looking right at its middle from every side of it: what of her is
# seen there (the words of the figures' numbers), and what colour, as she is drawn and shut (`rooms`
# false) or as a frigate with no rooms at all (`bare`)
RING = """(a) => {
  const P = Projection, G = ShipGL, cv = document.getElementById('her-view');
  const graph = JSON.parse(JSON.stringify(a.graph));
  if (a.bare) delete graph.hull.cabin_m;
  const hers = (g) => Inside.opened(g, P.buildSkeleton(g, a.snap));
  const o = hers(a.graph), b = a.bare ? hers(graph) : o, mesh = G.meshOf(o, {});
  const other = a.bare ? G.meshOf(b, {}) : mesh, gl = () => cv.getContext('webgl2');
  const at = (x, y) => { const p = new Uint8Array(4); gl().readPixels(Math.round(x * cv.width),
    Math.round(y * cv.height), 1, 1, gl().RGBA, gl().UNSIGNED_BYTE, p);
    return [...p].slice(0, 3); };
  const box = cv.getBoundingClientRect();
  return a.views.map(v => {
    const how = {light: a.sun, wind: 7, haze: 20000, finish: true, preserve: true,
      deck: {at: v.at, turn: v.turn, rise: v.rise, fov: 0.7}};
    const px = v.spots.map(s => [0.5 + s[0], 0.5 + s[1]]);
    const two = G.render(cv, b, 0, 0, {...how, mesh: other, ...(a.bare ? {} : {rooms: false})});
    const shut = px.map(p => at(...p)), one = G.render(cv, o, 0, 0, {...how, mesh});
    const open = px.map(p => at(...p));
    const words = px.map(p => { const f = G.figureAt(cv, p[0] * box.width, (1 - p[1]) * box.height);
      return f ? f.words : ''; });
    return {name: v.name, rooms: one.rooms, none: two.rooms, open, shut, words}; });
}"""


def _ring(name: str, at: list[float], base: float, ranges, half: float, step: int = 14):
    """The views of one opening: `at` its middle, `base` the way it looks (degrees from ahead)."""
    for r in ranges:
        for off in range(-70, 71, step):
            way = math.radians(base + off)
            eye = [at[0] + r * math.cos(way), at[1] + r * math.sin(way), at[2] + 0.06 * r]
            down = math.atan2(-0.06 * r, r)
            # nine places about its middle, within the third of its half breadth, as it is seen
            k = half / (2 * r * math.tan(0.35)) / 3
            spots = [
                [i * k * abs(math.cos(math.radians(off))) * 450 / 720, j * k]
                for i in (-1, 0, 1)
                for j in (-1, 0, 1)
            ]
            turn = way + math.pi
            yield {"name": [name, r, off], "at": eye, "turn": turn, "rise": down, "spots": spots}


# the orbit's nearest about her, the page's usual, and far off in it (`ORBIT_ZOOM`)
RANGES = (18.0, 82.0, 150.0)


def test_her_windows_and_ports_are_open_from_every_side_they_are_seen_from(ring):
    """The owner (V-g93): windows and ports went dark as the eye came a little forward of the beam.
    A stern window, a light of a gallery and a port of the coach, by eyes ten degrees and four apart
    all about each, from near to far: wherever nothing of hers stands before the opening, what is
    behind it is seen, and never the dark that stands there when the rooms are not drawn."""
    views = [
        *_ring("a stern window", [-24.4, 0.0, 3.62], 180.0, RANGES, 0.4),
        *_ring("a gallery's light", [-22.35, 4.59, 3.5], 90.0, RANGES, 0.24),
        *_ring("a port of the coach", [-13.8, 5.45, 2.8], 90.0, RANGES, 0.4),
    ]
    within = {"", "her stern"} | ring.within
    seen: dict[str, int] = {}
    for got in ring(views):
        assert got["rooms"] and not got["none"], got["name"]
        clear = [i for i, w in enumerate(got["words"]) if w in within and w not in ring.always]
        if len(clear) < 3 or got["name"][1] > 100:
            continue  # something of hers stands before it, or its edges are all there is of it
        seen[got["name"][0]] = seen.get(got["name"][0], 0) + 1
        apart = [np.abs(np.subtract(got["open"][i], got["shut"][i])).max() for i in clear]
        assert max(apart) > 12, (got["name"], got["open"], got["shut"], got["words"])
    assert min(seen.get(v["name"][0], 0) for v in views) >= 8, seen


def test_the_quarterdecks_ports_over_the_coach_are_her_own_and_no_blind_stands_in_them(ring):
    """The owner (V-g93): "the rear two gun ports on the quarterdeck appear covered still from the
    inside". They stand over the coach, and are no part of it: from inboard and from without, each
    is as it is on a frigate with no rooms at all."""
    views = []
    for x, side in ((-14.0, 5.15), (-17.5, 4.75)):
        views += _ring(f"a port at {x}", [x, side, 5.35], -90.0, (3.0,), 0.35)
        views += _ring(f"a port at {x}", [x, side, 5.35], 90.0, (18.0,), 0.35)
    looked = 0
    for got in ring(views, bare=True):
        # what is in the port: her rails are drawn with her galleries, and so not aboard the one
        # with no rooms, and her planking beside it has their shadow
        off = np.abs(np.subtract(got["open"], got["shut"])).max(axis=1)
        inside = [not w.startswith(("a rail of hers", "hull ")) for w in got["words"]]
        looked += sum(inside)
        apart = max([0, *off[inside]])
        assert apart <= 12, (got["name"], got["open"], got["shut"], got["words"])
    assert looked > 4 * len(views), "and most of what is looked at is in them"


@needs_node
def test_nothing_of_the_rooms_goes_out_with_range_or_bearing(tmp_path):
    """The owner (V-g93, and after it: "could we try not culling the cabin anywhere in visual
    range"): from abaft her stern or outside her galleries, all round and at whatever range, they
    are seen into; from ahead within her breadth there is no window to see by."""
    got = _rooms(
        tmp_path,
        """
  const at = (r, deg) => Q.sees(R, [r * Math.cos(deg * Math.PI / 180),
    r * Math.sin(deg * Math.PI / 180), 12]);
  const ring = r => [...Array(34).keys()].map(i => at(r, 15 + 10 * i));
  return {round: [30, 82, 117, 460, 3000].map(ring),
    ahead: at(60, 0)};
""",
    )
    assert all(all(ring) for ring in got["round"]) and not got["ahead"]


def test_on_deck_she_is_drawn_as_she_was_and_her_rooms_cost_it_nothing(look):
    """From her quarterdeck and from her gun deck the picture is the same whether the rooms may be
    drawn or not; with her bulkheads down, the gun deck looks aft to her stern windows."""
    for at, turn in (([-12.0, 0.0, 5.6], 20.0), ([-8.0, 0.6, 3.2], 180.0)):
        one = {"at": at, "turn": turn}
        a, b = look(one, {**one, "rooms": False})
        assert np.array_equal(a, b)
    gun_deck = {"at": [-8.0, 0.6, 3.2], "turn": 180.0, "rise": -3.0}
    (walled,), (down,) = look(gun_deck), look(gun_deck, cleared=True)
    middle = np.s_[150:300, 250:470]
    # the windows themselves, past the mizzen: the brightest twentieth of what is seen there
    # (old: the mean of it all, by 15, when the cabin's day came forward with a straight edge)
    seen, shut = (np.percentile(p[middle].mean(axis=2), 95) for p in (down, walled))
    assert seen > shut + 40, (seen, shut)


def test_going_to_the_cabin_puts_the_eye_in_it_and_coming_on_deck_takes_it_out(tmp_path):
    """The page itself, from the deck's view: told in the caption, walked by the wheel to the glass
    and back to the table by a double-click; its button says the cabin while he is there."""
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

            def hint(page: Any = pg) -> str:
                return page.inner_text("#ship-orbit-words")

            assert "from her deck, looking ahead" in caption() and "the glass" in hint()
            order("go to the cabin")
            assert "step toward what you look at" in hint(), "the words at its foot are the room's"
            assert "in her great cabin, looking astern" in caption()
            assert pg.inner_text("#btn-view-deck") == "leave the cabin"
            box = pg.locator("#ship-gl").bounding_box()
            pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            first = pg.evaluate("FreeSailApp.roomEye()")
            for _ in range(20):
                pg.mouse.wheel(0, -100)
            pg.wait_for_function("FreeSailApp.roomEye()[0] < -23.8", timeout=20000)
            # the glass, by its button and by its key: the wheel is its power while it is up, and
            # he does not stir; it is at the pane; down, the wheel steps again (the owner's V-g89)
            stood = pg.evaluate("FreeSailApp.roomEye()")
            glass = pg.locator("#btn-view-glass")
            assert glass.inner_text() == "the glass" and pg.evaluate("FreeSailApp.tubeAt()") is None
            glass.click()
            assert "through the glass, 8 times" in caption() and "its power" in hint()
            assert glass.inner_text() == "put down the glass" and pg.is_visible("#ship-glass")
            assert pg.evaluate("FreeSailApp.tubeAt()")[0] < stood[0] - 0.1
            pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            pg.mouse.wheel(0, -100)
            pg.wait_for_function(
                "document.getElementById('ship-caption').textContent.includes('20 times')"
            )
            assert pg.evaluate("FreeSailApp.roomEye()") == stood
            pg.keyboard.press("t")
            assert "through the glass" not in caption() and "step toward" in hint()
            pg.keyboard.press("t")
            pg.mouse.dblclick(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            assert "through the glass" not in caption()
            assert pg.evaluate("FreeSailApp.roomEye()") == stood, "down, and where he stood"
            pg.mouse.dblclick(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            assert pg.evaluate("FreeSailApp.roomEye()") == first
            order("come on deck")
            assert "from her deck, looking ahead" in caption()
            assert pg.evaluate("FreeSailApp.roomEye()") is None
            assert pg.inner_text("#btn-view-deck") == "leave the deck" and not pg.errors
            assert pg.is_hidden("#btn-view-glass"), "on deck the wheel is the glass"
            pg.close()


def test_her_rooms_are_of_the_order_of_her_hull():
    """Her great cabin by the file: a little over three metres of deck, some eight across."""
    hull = load_spec(SHIPS / FRIGATE).hull
    rooms, decks = dict(hull.cabin_m), hull.profile.decks_m
    deck = dict(decks)["upper"] if not isinstance(decks, dict) else decks["upper"]
    assert 3.0 < rooms["wall"][0] - deck[0][0] < 4.0
    assert math.isclose(rooms["doors"][1], 1.37)
