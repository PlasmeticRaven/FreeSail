"""The guns and their carriages drawn in their true shape (the owner's V-g51): what
client/projection.js gives of each gun for the WebGL view, run in Node on the graph the server
serves and a snapshot of each state, as tests/test_view_action.py runs the plates.

- **Carried fault 466**: no carriage, slide, bed or plate of any gun on any armed ship comes
  through her drawn side, secured, run in, run out, and on every step of the recoil between.
- **No gun run out touches its own lid**, hauled up over it.
- **The solid moves as the plates do**: its muzzle stands where the gun's muzzle is served, in
  every state and half way back; a slide stays while its gun slides on it; a pivot gun trains
  about its pivot, slide and all.
- **Its shape by its kind**: a long gun on four trucks, its trunnions in its cheeks; a carronade on
  a slide, with no trunnions; a swivel in its crutch on the rail, and no ropes.
- **Each ship drawn near and far**, in fewer triangles far than near, no gun left out of either;
  a gun under a quarterdeck drawn whole, as the rest of its deck's.
- **A gun off its carriage** lies on a deck, and its carriage is drawn beside it.
"""

from __future__ import annotations

import pytest
from test_view_action import ARMED_PROFILED, FRIGATE, SIXTY_FOUR, _state
from test_view_geometry import needs_node, run_js

from freesail.ship import form
from freesail.ship.loader import load_spec
from freesail.ship.profile import rail_at

SCHOONER = "data/ships/privateer-schooner.yaml"
ARMED = [p for p in ARMED_PROFILED if load_spec(p).armament.fit() is not None]
ARMED = [p for p in ARMED if load_spec(p).armament.fit().guns]

# each gun's wood (its carriage, slide, bed: the solid's) and its plate's points, by gun, thinned
# to the points that stand farthest out at each height; with its gun moved to `outs` of its run
WOOD = """
  const out = {}, outs = {};
  if (d.back !== undefined) d.graph.guns.forEach(g => {
    const a = P.muzzleOut(g, 'run out'), b = P.muzzleOut(g, 'run in');
    outs[g.id] = a + (b - a) * d.back;
  });
  const sk = P.buildSkeleton(d.graph, d.snap, d.back === undefined ? null : {outs});
  sk.figures.filter(f => f.kind === 'gun' && f.part === 'carriage').forEach(f => {
    const pts = f.pts.slice(), seen = new Set();
    [true, false].forEach(fine => f.solid(fine).forEach(t => {
      for (let i = 0; i < t.length; i += 6) {
        const p = [t[i], t[i + 1], t[i + 2]], k = p.map(v => v.toFixed(2)).join();
        if (!seen.has(k)) { seen.add(k); pts.push(p); }
      }
    }));
    out[f.id] = pts;
  });
  return out;
"""


def _through(spec, graph, wood) -> dict[str, float]:
    """How far each gun's wood stands through her drawn side, metres (negative within it)."""
    worst: dict[str, float] = {}
    hows = {g["id"]: g["how"] for g in graph["guns"]}
    for gid, pts in wood.items():
        if hows[gid] not in ("port", "over the rail"):
            continue
        for x, y, z in pts:
            at = min(z, rail_at(spec.hull.profile, x) - 0.01)
            off = abs(y) - form.half_breadth_at(spec.hull, x, at)
            worst[gid] = max(worst.get(gid, -9.0), off)
    return worst


@needs_node
@pytest.mark.parametrize("path", ARMED)
def test_no_carriage_comes_through_her_side(tmp_path, path):
    """Carried fault 466: the foot of a carriage was cut off at her breadth at the bore's height,
    and showed through her side under its port where she is narrower lower down (the corvette's
    aftermost by 24 cm)."""
    spec = load_spec(path)
    for state, back in (("secured", None), ("run in", None), ("run out", None), ("run out", 0.5)):
        data = _state(path, state)
        if back is not None:
            data["back"] = back
        worst = _through(spec, data["graph"], run_js(tmp_path, data, WOOD))
        bad = {g: round(v, 3) for g, v in worst.items() if v > 0.0}
        assert not bad, (path, state, back, bad)


# each gun's solid by what it is made of, its extent along its bore's way and its triangles
SOLIDS = """
  const sk = P.buildSkeleton(d.graph, d.snap, d.outs ? {outs: d.outs} : null), out = {};
  const guns = {}; d.graph.guns.forEach(g => { guns[g.id] = g; });
  sk.figures.filter(f => f.kind === 'gun').forEach(f => {
    const g = guns[f.id], o = out[f.id] = out[f.id] || {far: {}, ropes: 0, words: f.words};
    const turn = (d.snap.guns.find(s => s.id === f.id).train_deg || 0) * Math.PI / 180;
    const sign = g.side === 'larboard' ? -1 : 1, t = (g.train_deg || 0) * Math.PI / 180;
    const way = g.how === 'pivot' ? [Math.cos(turn), Math.sin(turn)]
      : [(g.place === 'stern' ? -1 : 1) * Math.sin(t), sign * Math.cos(t)];
    const of = {barrel: 'iron', muzzle: 'bore', carriage: 'wood'}[f.part];
    const span = (list) => {
      const s = {n: 0, u: [1e9, -1e9], z: [1e9, -1e9], s: [1e9, -1e9]};
      list.forEach(a => { for (let i = 0; i < a.length; i += 6) {
        const u = a[i] * way[0] + a[i + 1] * way[1], c = a[i] * way[1] - a[i + 1] * way[0];
        s.n += 1 / 3;
        [['u', u], ['z', a[i + 2]], ['s', c]].forEach(([k, v]) => {
          s[k] = [Math.min(s[k][0], v), Math.max(s[k][1], v)];
        });
        const l = Math.hypot(a[i + 3], a[i + 4], a[i + 5]);
        if (Math.abs(l - 1) > 1e-3) s.badNormal = l;
      } });
      return s;
    };
    const near = span(f.solid(true)), far = span(f.solid(false));
    if (near.n) o[of] = near;
    if (far.n) o.far[of] = far;
    if (f.ropes) o.ropes += f.ropes().length;
    if (f.part === 'muzzle') o.muzzle = f.pts.reduce((m, p) => m + p[0] * way[0] + p[1] * way[1], 0)
      / f.pts.length;
  });
  return out;
"""


@needs_node
@pytest.mark.parametrize("path", ARMED)
def test_every_gun_is_drawn_solid_near_and_far(tmp_path, path):
    """Each gun of hers has its iron and its wood, near and far, in fewer triangles far than near,
    every face's normal a unit one; and its muzzle's lip stands where its plate's does, run out."""
    data = _state(path, "run out")
    got = run_js(tmp_path, data, SOLIDS)
    guns = {g["id"]: g for g in data["graph"]["guns"]}
    assert set(got) == set(guns)
    for gid, o in got.items():
        assert o["iron"]["n"] > o["far"]["iron"]["n"] > 0, gid
        assert o["wood"]["n"] > 0, gid
        assert "badNormal" not in o["iron"] and "badNormal" not in o["wood"], (gid, o)
        assert o["iron"]["u"][1] == pytest.approx(o["muzzle"], abs=0.01), gid
        # a swivel has no tackle; every other gun its breeching and side tackles, a pair of each,
        # but on a deck closed over for its whole length
        closed = guns[gid]["deck"] in ("lower", "middle")
        assert o["ropes"] == (0 if guns[gid]["how"] == "rail" or closed else 4), gid
        # all of it on or over the deck it stands on
        assert min(o["iron"]["z"][0], o["wood"]["z"][0]) >= guns[gid]["deck_z_m"] - 0.005, gid


@needs_node
def test_a_guns_solid_recoils_and_its_slide_stays(tmp_path):
    """Half way back in its recoil (the frame `effects` moves), a long gun's barrel, its breech and
    its carriage have come in together by as much as its muzzle has; a carronade's barrel has, and
    its slide, its after end the farthest wood inboard, has not."""
    data = _state(FRIGATE, "run out")
    guns = {g["id"]: g for g in data["graph"]["guns"]}
    long = next(g for g in guns.values() if g["kind"] == "long" and g["how"] == "port")
    short = next(g for g in guns.values() if g["kind"] == "carronade" and g["how"] == "port")
    at = run_js(tmp_path, data, SOLIDS)
    by = {g["id"]: 0.25 * g["length_m"] for g in (long, short)}
    share = {"long": 0.33, "carronade": 0.25}
    data["outs"] = {i: share[guns[i]["kind"]] * guns[i]["length_m"] - m for i, m in by.items()}
    back = run_js(tmp_path, data, SOLIDS)
    for gid, m in by.items():
        for end in (0, 1):
            moved = at[gid]["iron"]["u"][end] - back[gid]["iron"]["u"][end]
            if guns[gid]["kind"] == "long" or end == 1:
                assert moved == pytest.approx(m, abs=0.01), (gid, end)
    a, b = at[long["id"]]["wood"]["u"], back[long["id"]]["wood"]["u"]
    assert [p - q for p, q in zip(a, b, strict=True)] == pytest.approx(
        [by[long["id"]]] * 2, abs=0.01
    )
    a, b = at[short["id"]]["wood"]["u"], back[short["id"]]["wood"]["u"]
    assert a == pytest.approx(b, abs=1e-6)


@needs_node
def test_a_long_gun_is_on_trucks_and_a_carronade_on_a_slide(tmp_path):
    """A long gun's carriage is shorter than the gun and its trunnions stand out past its cheeks; a
    carronade's slide is longer than the gun, and no iron of the gun stands out past its bed."""
    data = _state(FRIGATE, "run in")
    guns = {g["id"]: g for g in data["graph"]["guns"]}
    got = run_js(tmp_path, data, SOLIDS)
    for gid, o in got.items():
        g, wood = guns[gid], o["wood"]
        run = wood["u"][1] - wood["u"][0]
        across = o["iron"]["s"][1] - o["iron"]["s"][0]
        if g["kind"] == "long":
            assert run < 0.8 * g["length_m"] and across > 1.3 * g["breech_m"], gid
        else:
            assert run > 1.5 * g["length_m"] and across < 1.05 * g["breech_m"], gid


@needs_node
def test_a_pivot_gun_trains_slide_and_all(tmp_path):
    """The privateer schooner's long 12 trained 60 degrees: the same gun turned about its pivot."""
    data = _state(SCHOONER, "run out")
    gid = next(g["id"] for g in data["graph"]["guns"] if g["how"] == "pivot")
    x = next(g["x_m"] for g in data["graph"]["guns"] if g["id"] == gid)
    fore = run_js(tmp_path, data, SOLIDS)[gid]
    for g in data["snap"]["guns"]:
        g["train_deg"] = 60.0
    turned = run_js(tmp_path, data, SOLIDS)[gid]
    for of in ("iron", "wood"):
        # along its own way, measured from the pivot, it is as it was
        was = [u - x for u in fore[of]["u"]]
        now = [u - 0.5 * x for u in turned[of]["u"]]
        assert now == pytest.approx(was, abs=0.01), of


@needs_node
def test_a_gun_under_the_quarterdeck_is_drawn_whole_and_one_on_a_closed_deck_is_not(tmp_path):
    """The frigate's upper deck is open in the waist, so each of its guns, those under her
    quarterdeck and forecastle too, is drawn alike, with its tackles; the 64's lower deck is closed
    over from end to end, and its guns, seen through their ports alone, are drawn simpler behind
    the trunnions."""
    data = _state(FRIGATE, "run out")
    got = run_js(tmp_path, data, SOLIDS)
    upper = [g for g in data["graph"]["guns"] if g["deck"] == "upper"]
    assert len({(got[g["id"]]["iron"]["n"], got[g["id"]]["wood"]["n"]) for g in upper}) == 1
    data = _state(SIXTY_FOUR, "run out")
    got = run_js(tmp_path, data, SOLIDS)
    n = {
        deck: {got[g["id"]]["wood"]["n"] for g in data["graph"]["guns"] if g["deck"] == deck}
        for deck in ("lower", "upper")
    }
    assert max(n["lower"]) < min(n["upper"])


@needs_node
@pytest.mark.parametrize("path", [FRIGATE, SCHOONER])
def test_a_gun_off_its_carriage_lies_on_a_deck_with_its_carriage_by(tmp_path, path):
    """Dismounted, each gun's barrel lies with its breech's round on a deck, a swivel's on the deck
    under its rail and not in the air beside it, and its empty carriage is drawn too."""
    data = _state(path, "dismounted")
    spec = load_spec(path)
    got = run_js(tmp_path, data, SOLIDS)
    for g in data["graph"]["guns"]:
        o = got[g["id"]]
        assert o["wood"]["n"] > 0 and o["ropes"] == 0, g["id"]
        assert "off its carriage" in o["words"] or "dismounted" in o["words"], o["words"]
    barrels = run_js(
        tmp_path,
        data,
        """
      const sk = P.buildSkeleton(d.graph, d.snap), out = {};
      sk.figures.filter(f => f.kind === 'gun' && f.part === 'barrel').forEach(f => {
        out[f.id] = Math.min(out[f.id] === undefined ? 1e9 : out[f.id], ...f.pts.map(p => p[2]));
      });
      return out;
    """,
    )
    for g in data["graph"]["guns"]:
        rail = rail_at(spec.hull.profile, g["x_m"])
        if g["how"] == "rail":
            assert barrels[g["id"]] < rail - 0.3, g["id"]
        else:
            assert barrels[g["id"]] == pytest.approx(g["deck_z_m"], abs=0.02), g["id"]


@needs_node
@pytest.mark.parametrize("path", ARMED)
def test_no_gun_run_out_touches_its_lid(tmp_path, path):
    """Every corner of a gun's iron outboard of its port stands under the lid hauled up over it: of
    the lid's own plank, within its width and its length (the lids hung at 70 degrees lay on nine
    ships' guns)."""
    data = _state(path, "run out")
    got = run_js(
        tmp_path,
        data,
        """
      const figs = P.buildSkeleton(d.graph, d.snap).figures, out = {};
      const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
      const sub = (a, b) => a.map((v, k) => v - b[k]);
      figs.filter(f => f.part === 'lid' && f.cls === 'open').forEach(lid => {
        const p = lid.pts, e = sub(p[1], p[0]), s = sub(p[3], p[0]);
        let n = [e[1] * s[2] - e[2] * s[1], e[2] * s[0] - e[0] * s[2], e[0] * s[1] - e[1] * s[0]];
        n = n.map(v => v / Math.hypot(...n) * Math.sign(n[2]));
        const g = d.graph.guns.find(g => g.how === 'port' && g.side === lid.side
          && g.deck === lid.deck && Math.abs(g.x_m - lid.at_x) < 0.02);
        if (!g) return;
        let most = -9;
        figs.filter(f => f.kind === 'gun' && f.id === g.id && f.part === 'barrel').forEach(f =>
          f.solid(true).forEach(a => { for (let i = 0; i < a.length; i += 6) {
            const q = sub([a[i], a[i + 1], a[i + 2]], p[0]);
            const u = dot(q, e) / dot(e, e), v = dot(q, s) / dot(s, s);
            if (u >= 0 && u <= 1 && v >= 0 && v <= 1) most = Math.max(most, dot(q, n));
          } }));
        out[g.id] = most;
      });
      return out;
    """,
    )
    assert got or not any(g["how"] == "port" for g in data["graph"]["guns"])
    touching = {g: round(v, 3) for g, v in got.items() if v > -0.01}
    assert not touching, (path, touching)
