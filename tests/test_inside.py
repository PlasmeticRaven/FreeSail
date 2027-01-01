"""What is under her raised decks, and her open ports as holes (package 135, the frigate's trial;
docs/design/Plan-Package135-Frigate.md, step 2; `client/inside.js`, `ShipGL`'s `cutOut`).

- **Her walls** are her own file's (`bulkheads_m`): the frigate's one, between her second and third
  ports from aft by her plan; refused in words where they could not stand; given to a ship saved
  before them; and no other ship's.
- **The made-up walls** at her decks' ends are left out of the WebGL view, and of that alone.
- **An open port** is a hole in her side where there is something true behind it (the owner, V-g79):
  on her quarterdeck, her forecastle and her waist the open air, on her gun deck the deck within;
  the captain's rooms, not drawn yet, keep dark ports; a port shut is no hole, and nothing of her
  side is cut there.
- **Any other ship** is drawn from the very skeleton she was.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
import yaml
from test_rigging import FRIGATE, _files, _node, needs_node
from test_ship_gl_depth import CLIENT, SHIPS, VIEW_SCRIPTS, _sails_set, _state

from freesail.core import replay
from freesail.ship.loader import load_ship, load_spec, ship_from_dict
from freesail.ship.schema import ShipFileError


def test_the_frigates_one_wall_stands_between_her_second_and_third_ports():
    given = {p.name: load_spec(p).hull.bulkheads_m for p in _files()}
    assert {k for k, v in given.items() if v is not None} == {FRIGATE}
    ((deck, (x,)),) = given[FRIGATE]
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
  if (o === s) return {same: true};
  const dark = o.figures.filter(f => f.part === 'port' && f.cls === 'open' && !f.undrawn);
  const cls = {}; o.inside.faces.forEach(f => cls[f.cls] = (cls[f.cls] || 0) + 1);
  return {same: false, holes: o.holes.map(h => [h.sign, h.quad]), cls,
    dark: dark.map(f => (f.pts[0][0] + f.pts[1][0]) / 2),
    open: s.figures.filter(f => f.part === 'port' && f.cls === 'open').length,
    order: o.figures.every((f, i) => f.id === s.figures[i].id && f.part === s.figures[i].part)};
"""


def _guns(data: dict, state: str) -> dict:
    data["snap"]["guns"] = [{"id": g["id"], "state": state} for g in data["graph"]["guns"]]
    return {**data, "inside": str(CLIENT / "inside.js")}


@needs_node
def test_each_open_port_with_something_true_behind_it_is_a_hole(tmp_path):
    """Every port with a gun run out at it, on both sides and both levels, but the two aftermost of
    her gun deck each side, which are the captain's rooms'."""
    got = _node(tmp_path, _guns(_sails_set(FRIGATE, True), "run_out"), OPENED)
    wall = dict(load_spec(SHIPS / FRIGATE).hull.bulkheads_m)["upper"][0]
    assert got["order"] and got["open"] == len(got["holes"]) + len(got["dark"])
    assert len(got["dark"]) == 4 and all(x < wall for x in got["dark"])
    for sign in (1, -1):
        quads = [q for s, q in got["holes"] if s == sign]
        gun_deck = [q for q in quads if q[0][1] < 3.0]  # her sills: 2.2 to 2.5 m, and over 3.9
        assert len(gun_deck) == 11 and len(quads) == got["open"] / 2 - 2 >= 16
    assert got["cls"]["reveal"] == got["cls"]["frame"] == 4 * len(got["holes"])
    assert got["cls"]["wall"] == 1 and got["cls"]["beam"] > 30 and got["cls"]["deckhead"] > 10


@needs_node
def test_a_port_shut_is_no_hole(tmp_path):
    got = _node(tmp_path, _guns(_sails_set(FRIGATE, True), "secured"), OPENED)
    assert got["holes"] == [] and got["open"] == 0 and "reveal" not in got["cls"]


@needs_node
@pytest.mark.parametrize("path", [p.name for p in _files() if p.name != FRIGATE])
def test_any_other_ship_is_drawn_from_the_skeleton_she_was(tmp_path, path):
    data = _guns(_state(load_ship(SHIPS / path), 60.0), "run_out")
    assert _node(tmp_path, data, OPENED) == {"same": True}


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
  const quads = o.holes.reduce((t, h) => t + (h.quad[1][0] - h.quad[0][0])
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
