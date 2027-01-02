"""What is under her raised decks, and her open ports as holes (package 135, the frigate's trial;
docs/design/Plan-Package135-Frigate.md, step 2; `client/inside.js`, `ShipGL`'s `cutOut`).

- **Her walls** are her own file's (`bulkheads_m`): the frigate's one, between her second and third
  ports from aft by her plan; refused in words where they could not stand; given to a ship saved
  before them.
- **The made-up walls** at her decks' ends are left out of the WebGL view, and of that alone.
- **An open port** is a hole in her side where there is something true behind it (the owner, V-g79):
  on her quarterdeck, her forecastle and her waist the open air, on her gun deck the deck within;
  the captain's rooms, not drawn yet, keep dark ports; a port shut is no hole, and nothing of her
  side is cut there.
- **The sky's light** in her own shadows, by what of the sky each place sees (`skyPass`): darkest
  under her decks, the open deck's what it was, its maps drawn anew only when something solid of
  her has moved, and the whole of it off with the view's `skyLight`.
- **A ship whose file says nothing of her walls** is drawn from the very skeleton she was, and lit
  as she was.
"""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pytest
import yaml
from test_rigging import FRIGATE, _files, _node, needs_node
from test_ship_gl_depth import CLIENT, SHIPS, VIEW_SCRIPTS, _sails_set, _state

from freesail.core import replay
from freesail.ship.loader import load_ship, load_spec, ship_from_dict
from freesail.ship.schema import ShipFileError


def test_the_frigates_one_wall_stands_between_her_second_and_third_ports():
    ((deck, (x,)),) = load_spec(SHIPS / FRIGATE).hull.bulkheads_m
    ports = dict(load_spec(SHIPS / FRIGATE).hull.profile.ports_m)[deck]
    second, third = sorted(p[0] for p in ports)[1:3]
    assert deck == "upper" and second + 0.5 < x < third - 0.5


@pytest.mark.parametrize(
    "walls, words",
    [
        ({"poop": [-12.4]}, "give each deck of her profile"),
        ([-12.4], "give each deck of her profile"),
        ({"upper": [-40.0]}, "within that deck"),
        ({"upper": [3.0, -12.4]}, "aft to forward"),
        ({"upper": ["aft"]}, "give each wall's x"),
    ],
)
def test_a_wall_that_could_not_stand_is_refused_in_words(walls, words):
    doc = yaml.safe_load((SHIPS / FRIGATE).read_text(encoding="utf-8"))
    doc["hull"]["bulkheads_m"] = walls
    with pytest.raises(ShipFileError, match=words):
        ship_from_dict(doc, "bad.yaml")


def test_a_ship_saved_before_her_walls_has_them_from_her_file():
    spec = load_ship(SHIPS / FRIGATE).spec
    filed, spec.hull.bulkheads_m = spec.hull.bulkheads_m, None
    assert "bulkheads_m" not in spec.hull.__getstate__()
    replay._tops_now(SimpleNamespace(spec=spec))
    assert spec.hull.bulkheads_m == filed is not None


OPENED = """
  const I = require(d.inside), s = P.buildSkeleton(d.graph, d.snap), o = I.opened(d.graph, s);
  if (!o.inside) return {same: o.figures === s.figures && !o.holes, lit: o.lit, stirs: o.stirs};
  const dark = o.figures.filter(f => f.part === 'port' && f.cls === 'open' && !f.undrawn);
  const booms = o.figures.filter(f => f.cls === 'studdingsail_boom' && /lower/.test(f.id));
  const cls = {}, fore = (o.spaces || []).filter(s => s.id === 'forecastle');
  o.inside.faces.forEach(f => cls[f.cls] = (cls[f.cls] || 0) + 1);
  return {same: false, holes: o.holes.filter(h => h.port).map(h => [h.sign, h.quad]), cls,
    fore: fore.map(s => s.made().faces.filter(f => f.cls === 'deckhead').length),
    booms: booms.map(f => f.pts.map(p => p[1])),
    dark: dark.map(f => (f.pts[0][0] + f.pts[1][0]) / 2),
    open: s.figures.filter(f => f.part === 'port' && f.cls === 'open').length,
    order: o.figures.every((f, i) => f.id === s.figures[i].id && f.part === s.figures[i].part)};
"""


# a ship with galleries and no word of her walls: what of her figures is left out, by part, and
# whether every other is the very one it was
OUTSIDE = """
  const I = require(d.inside), s = P.buildSkeleton(d.graph, d.snap), o = I.opened(d.graph, s);
  const gone = o.figures.filter((f, i) => f !== s.figures[i]);
  return {words: {lit: o.lit, stirs: o.stirs}, holes: (o.holes || []).length,
    left: [...new Set(gone.filter(f => f.undrawn && f.kind === 'hull').map(f => f.part))].sort(),
    others: gone.every(f => f.undrawn) && o.figures.length === s.figures.length ? 'the same' : 'no',
    faces: o.inside.faces.length, cls: [...new Set(o.inside.faces.map(f => f.cls))]};
"""


def _guns(data: dict, state: str) -> dict:
    data["snap"]["guns"] = [{"id": g["id"], "state": state} for g in data["graph"]["guns"]]
    return {**data, "inside": str(CLIENT / "inside.js")}


@needs_node
def test_each_open_port_with_something_true_behind_it_is_a_hole(tmp_path):
    """Every port with a gun run out at it, on both sides and both levels; the two aftermost of her
    gun deck each side too, since her captain's rooms are drawn behind them (`test_rooms.py`; old:
    those four dark)."""
    got = _node(tmp_path, _guns(_sails_set(FRIGATE, True), "run_out"), OPENED)
    assert got["order"] and got["open"] == len(got["holes"]) + len(got["dark"])
    assert got["dark"] == []
    for sign in (1, -1):
        quads = [q for s, q in got["holes"] if s == sign]
        gun_deck = [q for q in quads if q[0][1] < 3.0]  # her sills: 2.2 to 2.5 m, and over 3.9
        assert len(gun_deck) == 13 and len(quads) == got["open"] / 2 >= 18
    assert got["cls"]["reveal"] == got["cls"]["frame"] == 4 * len(got["holes"])
    assert len(got["booms"]) == 2
    for inner, outer in got["booms"]:  # from her side outward, none of them within her
        assert abs(inner) > 4.0 and inner * outer > 0 and abs(outer) > 10.0
    # her quarterdeck's underside here (8 lengths), and her forecastle's in the room it is over
    # (`client/below.js`; old: both here, 17)
    assert got["cls"]["wall"] == 1 and got["cls"]["beam"] > 30 and got["cls"]["deckhead"] == 8
    assert len(got["fore"]) == 1 and got["fore"][0] > 10


@needs_node
def test_a_port_shut_is_no_hole(tmp_path):
    got = _node(tmp_path, _guns(_sails_set(FRIGATE, True), "secured"), OPENED)
    assert got["holes"] == [] and got["open"] == 0 and "reveal" not in got["cls"]


@needs_node
@pytest.mark.parametrize("path", [p.name for p in _files() if p.name != FRIGATE])
def test_any_ship_whose_file_says_nothing_of_her_walls_is_drawn_from_the_skeleton_she_was(
    tmp_path, path
):
    """Her figures are the very same; and she is lit by the sky and stirs the water, from her lines
    alone; an open boat is neither (the groundwork for every ship; old: the frigate's alone). One
    with quarter galleries has them and her stern's windows from her own shape, in place of their
    plain boxes and marks and of nothing else of hers; and one whose file has her walls is opened,
    and as lit."""
    ship = load_ship(SHIPS / path)
    data = _guns(_state(ship, 60.0), "run_out")
    if ship.spec.hull.bulkheads_m is not None:
        got = _node(tmp_path, data, OPENED)
        assert got["order"] and got["holes"]
        return
    profile = ship.spec.hull.profile
    galleried = bool(profile and profile.form and profile.form.stern.galleries_m)
    words = {} if path.startswith("boat-") else {"lit": True, "stirs": True}
    if not galleried:
        assert _node(tmp_path, data, OPENED) == {"same": True, **words}
        return
    got = _node(tmp_path, data, OUTSIDE)
    assert got["words"] == words and got["holes"] == 0 and got["left"] == ["gallery", "light"]
    assert got["others"] == "the same" and got["faces"] > 300 and "deck" not in got["cls"]


CUT = r"""(a) => {
  const P = Projection, F = 18, s = P.buildSkeleton(a.graph, a.snap);
  const o = Inside.opened(a.graph, s), whole = Object.assign({}, o, {holes: [], holesKey: ''});
  const parts = new Set(['side', 'band', 'wale']);
  const read = (sk, prev) => {
    const m = ShipGL.meshOf(sk, {}, prev), f = m.hull.fill, out = {area: 0, within: 0, m};
    for (let i = 0; i < f.n; i += 3 * F) {
      const g = sk.figures[f.a[i + 13] - 1];
      if (!g || !parts.has(g.part)) continue;
      const p = [0, 1, 2].map(k => [f.a[i + k * F], f.a[i + k * F + 1], f.a[i + k * F + 2]]);
      const at = (p[1][0] - p[0][0]) * (p[2][2] - p[0][2])
        - (p[2][0] - p[0][0]) * (p[1][2] - p[0][2]);
      out.area += Math.abs(at) / 2;
      const c = [0, 1, 2].map(k => (p[0][k] + p[1][k] + p[2][k]) / 3);
      o.holes.forEach(h => {
        const q = h.quad, inside = q.every((v, n) => { const w = q[(n + 1) % 4];
          return (w[0] - v[0]) * (c[2] - v[1]) - (w[1] - v[1]) * (c[0] - v[0]) > 1e-4; });
        if (inside && h.sign * c[1] > 0) out.within++;
      });
    }
    return out;
  };
  const w = read(whole), c = read(o), again = ShipGL.meshOf(o, {}, c.m);
  const quads = o.holes.filter(h => h.sign).reduce((t, h) => t + (h.quad[1][0] - h.quad[0][0])
    * (h.quad[3][1] - h.quad[0][1]), 0);
  return {whole: w.area, cut: c.area, quads, was: w.within, within: c.within,
    kept: again.kept && again.hull === c.m.hull, anew: !ShipGL.meshOf(whole, {}, c.m).kept};
}"""


@pytest.fixture(scope="module")
def inside_page():
    from test_ship_gl import chromium

    for browser in chromium():
        pg = browser.new_page()
        pg.set_content("<html><body></body></html>")
        pg.add_style_tag(path=str(CLIENT / "style.css"))
        for name in VIEW_SCRIPTS:
            pg.add_script_tag(path=str(CLIENT / name))
        yield pg


def test_her_side_is_cut_at_her_open_ports_and_nowhere_else(inside_page):
    """Nothing of her side, her wales or her bands is left within an open port; what is gone is what
    lay there, her side and the band upon it; and her hull is kept from picture to picture until a
    port is opened or shut."""
    got = inside_page.evaluate(CUT, _guns(_sails_set(FRIGATE, True), "run_out"))
    assert got["was"] > 0 and got["within"] == 0
    assert got["quads"] <= got["whole"] - got["cut"] <= 2.05 * got["quads"]
    assert got["kept"] and got["anew"]


# the picture from a place aboard at one sun, its canvas as a PNG, and how often the sky's maps
# have been drawn
LIT = """(a) => {
  const P = Projection, G = ShipGL, cv = document.getElementById('gl') || document.body
    .appendChild(Object.assign(document.createElement('canvas'),
      {id: 'gl', width: 480, height: 320}));
  cv.style.width = '480px'; cv.style.height = '320px';
  const s = P.buildSkeleton(a.graph, a.snap), o = Inside.opened(a.graph, s);
  const look = a.look, out = {};
  const deck = {at: a.eye, turn: Math.atan2(look[1], look[0]),
    rise: Math.atan2(look[2], Math.hypot(look[0], look[1])), glass: 0};
  const draw = (on, heel, mesh) => G.render(cv, o, 0, heel,
    {mesh, deck, light: a.sun, shadow: false, skyLight: on, finish: true, preserve: true});
  const mesh = G.meshOf(o, {});
  draw(false, 0, mesh); out.flat = cv.toDataURL();
  out.maps = [draw(true, 0, mesh).skyMaps]; out.lit = cv.toDataURL();
  out.maps.push(draw(true, 0.1, mesh).skyMaps);  // her heel moves nothing of her own
  const snap = Object.assign({}, a.snap, {guns: a.snap.guns.map(g => ({...g, state: 'secured'}))});
  const o2 = Inside.opened(a.graph, P.buildSkeleton(a.graph, snap));
  const in2 = G.meshOf(o2, {}, mesh);
  out.maps.push(G.render(cv, o2, 0, 0.1,
    {mesh: in2, deck, light: a.sun, shadow: false, finish: true}).skyMaps);
  out.failed = String(G.failed(cv) || '');
  return out;
}"""


def _looked(page, path: str, eye: list[float], look: list[float]):
    from test_ship_gl import DAY_SUN, decode

    data = _guns(_sails_set(path, False), "run_out")
    got = page.evaluate(LIT, {**data, "sun": DAY_SUN, "eye": eye, "look": look})
    assert got["failed"] in ("", "null", "false"), got["failed"]
    return decode(got["flat"]), decode(got["lit"]), got["maps"]


def test_it_is_darker_under_her_decks_and_the_open_deck_is_as_light_as_it_was(inside_page):
    """Looked down at from a standing eye: the gun deck well abaft the quarterdeck's edge against
    the same planks in the waist, out of the sun in both pictures (the sun's shadows off and the
    planks' tone taken as a ratio of the same pixel under the flat light)."""
    down = [0.05, 0.0, -1.0]
    flat, lit, maps = _looked(inside_page, FRIGATE, [5.0, 0.0, 3.4], down)
    open_deck = float(np.median(lit[120:200, 180:300, :3]) / np.median(flat[120:200, 180:300, :3]))
    flat, lit, _ = _looked(inside_page, FRIGATE, [-8.0, 0.0, 3.4], down)
    under = float(np.median(lit[120:200, 180:300, :3]) / np.median(flat[120:200, 180:300, :3]))
    assert 0.94 < open_deck < 1.06, open_deck
    assert 0.35 < under < 0.85 * open_deck, under
    assert maps[0] == maps[1] and maps[2] == maps[1] + 1, "anew when a gun is run in, not by heel"


def test_any_other_ship_has_the_skys_light_in_her_shadows(inside_page):
    """Along the brig's deck from abaft her foremast: the sky's light is given and never added, most
    of her deck has nearly all of it, and under her bulwarks and her guns she is darker (old: her
    light was the flat one; the groundwork for every ship)."""
    flat, lit, maps = _looked(inside_page, "brig.yaml", [-3.0, 0.0, 4.0], [1.0, 0.3, -0.5])
    hers = flat[..., 3] > 0
    given = lit[hers][:, :3].mean(axis=1) / np.maximum(flat[hers][:, :3].mean(axis=1), 1.0)
    assert maps[0] > 0 and np.percentile(given, 99) < 1.12
    assert np.percentile(given, 5) < 0.85 < np.median(given), np.percentile(given, [5, 50, 99])
