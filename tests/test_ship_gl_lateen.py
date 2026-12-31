"""A whole lateen as the WebGL view draws her: her yard swings with her sheet, and her reef is in.

The owner's word of 22 December, on a drawing in which the yard stood still and the cloth turned
about it: "of course the yard needs to continue to swing properly". So on every committed ship's
whole lateens, on either hand, the yard swings about her mast by her sheet's angle, her peak going
to leeward and her car to windward. And the owner's note 4 of 2026-12-21 ("Visible reefs for
lateens in the new viewer") with their word of the 22nd ("For the reef, we can go with the "along
the yard" for lateens"): a lateen's reef is taken in along her yard, as much of her cloth as
leaves the area the engine gives it, and the yard swings with her sheet as before. Both are read
from what the view lays (`ShipGL.meshOf`, the triangles it draws, each carrying its figure's
number), not from pixels.

Skipped cleanly where Playwright, its browser or WebGL2 is missing.
"""

from __future__ import annotations

import math

import pytest

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")

from test_ship_gl import CLIENT, HARNESS, chromium  # noqa: E402
from test_ship_gl_depth import _state  # noqa: E402

from freesail.api import queries  # noqa: E402
from freesail.ship.loader import load_ship  # noqa: E402
from freesail.ship.parts import SailState  # noqa: E402

SHIPS = CLIENT.parent / "data" / "ships"
SHEETS_DEG = (8.0, 20.0, 45.0, 70.0)  # hauled close, by the wind, on her beam, eased right off
REEF_SHEETS_DEG = (0.0, 15.0, 65.0)  # her reefed cloth: hauled flat, close-hauled, well eased
SWING_GIVE_DEG = 0.1  # the drawn yard's swing about her mast against her sheet's angle
AREA_GIVE = 0.06  # her cloth's drawn area: its edges belly and its foot hangs, the whole's more
ON_THE_YARD_M = 5e-3  # her head's ends off her yard's drawn line: her file's whole centimetres
REEFS = (0, 1, 2, 3)  # no lateen of the files has more than one band: three are tried on each
REEF_TAKES = 0.2  # the share each of those three takes in
HEAD_STEP = 0.03  # the least each reef takes off her head, a share of the whole head


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_harness(gl_browser):
    """test_ship_gl.py's harness page: the stylesheet and the view's scripts."""
    pg = gl_browser.new_page(viewport={"width": 960, "height": 1200})
    errors: list[str] = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.set_content(HARNESS)
    pg.add_style_tag(path=str(CLIENT / "style.css"))
    for name in ("units.js", "projection.js", "shipview.js", "shipgl.js"):
        pg.add_script_tag(path=str(CLIENT / name))
    if not pg.evaluate("() => window.ShipGL.available()"):
        pytest.skip("this Chromium gives no WebGL2")
    pg.errors = errors  # type: ignore[attr-defined]
    yield pg
    pg.close()


def _whole_lateens(graph: dict) -> list[str]:
    """The whole lateens of a ship's graph, as the view tells them (`wholeLateen`)."""
    return [
        s["id"]
        for s in graph["sails"]
        if s.get("class") == "lateen" and s.get("dipping") and not s.get("cut_at_mast")
    ]


LATEEN_FILES = sorted(
    p.name for p in SHIPS.glob("*.yaml") if _whole_lateens(queries.ship_graph(load_ship(p)))
)


def _posed(fname: str, poses: dict[str, dict]) -> dict:
    """The ship of `fname` under plain sail on the starboard tack, every whole lateen set to
    leeward of its mast (the good hand), once for each of `poses`, its lateens' sails given that
    pose's keys."""
    ship = load_ship(SHIPS / fname)
    for sid in ship.groups.get("plain sail", []):
        ship.sails[sid].state = SailState.SET
    base = _state(ship, 70.0, "starboard")
    ids = _whole_lateens(base["graph"])
    out = []
    for key, given in poses.items():
        snap = {**base["snap"], "sails": [dict(s) for s in base["snap"]["sails"]]}
        for s in snap["sails"]:
            if s["id"] in ids:
                s.update({"state": "set", "lug_side": "larboard", "backed": False, **given})
        out.append({"key": key, "snap": snap})
    return {"graph": base["graph"], "poses": out, "ids": ids}


# each whole lateen's drawn cloth at each pose: the points of the triangles the view lays for it
# (`ShipGL.meshOf`, their figure's number at float 13 of each vertex), its pieces cut at its mast;
# its corners as the view has them, [throat, peak, clew, tack]; and how far the nearest drawn point
# lies from each of the first three
CLOTH = """(d) => {
  const P = window.Projection, G = window.ShipGL, F = 18, out = {};
  const off = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
  d.poses.forEach((pose) => {
    const sk = P.buildSkeleton(d.graph, pose.snap);
    const mesh = G.meshOf(sk, {noLines: true}), verts = {}, got = {};
    [mesh.hull, mesh.rest].forEach((part) => {
      const a = part.fill.a;
      for (let k = 0; k + F <= part.fill.n; k += F) {
        (verts[a[k + 13]] = verts[a[k + 13]] || []).push([a[k], a[k + 1], a[k + 2]]);
      }
    });
    sk.figures.forEach((f, i) => {
      if (f.kind !== 'sail' || d.ids.indexOf(f.id) < 0 || !verts[i + 1]) return;
      got[f.id] = got[f.id] || {points: [], corners: f.corners};
      got[f.id].points = got[f.id].points.concat(verts[i + 1]);
    });
    Object.values(got).forEach((g) => {
      g.away = g.corners.slice(0, 3).map((c) => Math.min(...g.points.map((p) => off(p, c))));
    });
    out[pose.key] = got;
  });
  return out;
}"""


# each whole lateen's yard, and its mast, at each pose: the ends of the strokes the view lays for
# it (each stroke's two ends in its first six floats, its figure's number at float 18)
SPARS = """(d) => {
  const P = window.Projection, G = window.ShipGL, F = 22, out = {};
  d.poses.forEach((pose) => {
    const sk = P.buildSkeleton(d.graph, pose.snap);
    const laid = G.meshOf(sk, {noLines: true}).rest.stroke, a = laid.a, got = {};
    for (let k = 0; k + F <= laid.n; k += F) {
      const f = sk.figures[a[k + 18] - 1];
      if (!f || f.kind !== 'spar' || d.spars.indexOf(f.id) < 0) continue;
      const at = Array.from(a.slice(k, k + 6));
      (got[f.id] = got[f.id] || []).push(at.slice(0, 3), at.slice(3));
    }
    out[pose.key] = got;
  });
  return out;
}"""


def _way(points: list) -> list[float]:
    """The unit way of a drawn spar from its lowest end to its highest."""
    low, high = min(points, key=lambda p: p[2]), max(points, key=lambda p: p[2])
    way = [b - a for a, b in zip(low, high, strict=True)]
    return [c / math.hypot(*way) for c in way]


def _turned_deg(a: list, b: list, axis: list) -> float:
    """How far `a` is turned about `axis` to come to `b`, to larboard seen from above."""
    dot = sum(p * q for p, q in zip(a, b, strict=True))
    up_a, up_b = (sum(p * q for p, q in zip(w, axis, strict=True)) for w in (a, b))
    cross = [a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3)]
    side = sum(p * q for p, q in zip(cross, axis, strict=True))
    return math.degrees(math.atan2(side, dot - up_a * up_b))


@pytest.mark.parametrize("hand", ["good", "bad"])
@pytest.mark.parametrize("fname", LATEEN_FILES)
def test_a_whole_lateens_yard_swings_with_its_sheet(gl_harness, fname, hand):
    """On the starboard tack, her sheet hauled close, by the wind, on her beam and eased right off:
    each whole lateen's yard as drawn is swung from her fore-and-aft line by the whole of her
    sheet's angle, her peak to leeward (to larboard) and her car to windward: about her mast's
    raked line on the good hand, and upright on the bad, where the yard lies on its mast."""
    side = {"good": "larboard", "bad": "starboard"}[hand]
    poses = {
        f"{a:g}": {"sheet_angle": math.radians(a), "lug_side": side} for a in (0.0, *SHEETS_DEG)
    }
    d = _posed(fname, poses)
    parts = {s["id"]: s for part in ("sails", "spars") for s in d["graph"][part]}
    yards = [parts[sid]["roles"]["yard"] for sid in d["ids"]]
    masts = {yard: parts[yard]["parent"] for yard in yards}
    d["spars"] = [*yards, *masts.values()]
    got = gl_harness.evaluate(SPARS, d)
    rows = {}
    for yard in yards:
        flat = _way(got["0"][yard])
        axis = _way(got["0"][masts[yard]]) if hand == "good" else [0.0, 0.0, 1.0]
        assert abs(flat[1]) < 1e-6, (fname, yard)  # hauled flat, in her fore-and-aft plane
        for a in SHEETS_DEG:
            way = _way(got[f"{a:g}"][yard])
            rows[yard, a] = (round(_turned_deg(flat, way, axis), 2), round(-way[1], 3))
    print(f"\n{fname}, {hand} hand: each yard's swing by her sheet's angle: {rows}")
    for (yard, a), (swung, to_leeward) in rows.items():
        assert swung == pytest.approx(a, abs=SWING_GIVE_DEG), (fname, yard, a, swung)
        assert to_leeward > 0.02, (fname, yard, a, to_leeward)  # her peak to leeward of her car
    assert not gl_harness.errors


def _hung_lugs(graph: dict) -> list[dict]:
    """The graph's lugs, lug topsails and settee that are cut from their file: those the view
    swings about a mast (a taille-vent, with no cut filed, is drawn from its yard's ends)."""
    return [s for s in graph["sails"] if s.get("class") == "lug" and s.get("corners_m")]


LUG_FILES = sorted(
    p.name for p in SHIPS.glob("*.yaml") if _hung_lugs(queries.ship_graph(load_ship(p)))
)
WIND_ABAFT_DEG = 25.0  # the wind this far abaft each sheet's own angle: her sails full

# which of the named sails the view holds off a mast (`ShipGL.pressedOf`), at each pose
HELD_OFF = """(d) => {
  const P = window.Projection, G = window.ShipGL, out = {};
  d.poses.forEach((pose) => {
    const sk = P.buildSkeleton(d.graph, pose.snap), held = G.pressedOf(sk);
    out[pose.key] = sk.figures.filter((f, i) => held[i] && d.ids.indexOf(f.id) >= 0)
      .map((f) => f.id);
  });
  return out;
}"""


@pytest.mark.parametrize("tack", ["starboard", "larboard"])
@pytest.mark.parametrize("fname", LUG_FILES)
def test_a_lug_swings_with_its_sheet_and_hangs_clear_of_its_mast(gl_harness, fname, tack):
    """The owner's ruling of 5 December, as this view draws it: a lug or a settee to leeward of
    its mast, its sails full, swings yard and cloth by the whole of its sheet's angle about its
    mast's raked line, a lug topsail about its lower lug's. So its cloth lies beside its mast from
    the yard to the deck, and the view has none of it to hold off the mast: swung about an upright
    line, the lugger's main and mizen lugs were bent round their masts at every sheet from 20
    degrees out."""
    ship = load_ship(SHIPS / fname)
    out, lee = (1.0, "larboard") if tack == "starboard" else (-1.0, "starboard")
    graph = queries.ship_graph(ship)
    lugs = {s["id"]: s for s in _hung_lugs(graph)}
    for sid in lugs:
        ship.sails[sid].state = SailState.SET
    base = _state(ship, 70.0 * out, tack)
    poses = []
    for a in (0.0, *SHEETS_DEG):
        wind = {**base["snap"]["wind"], "apparent_angle": out * math.radians(a + WIND_ABAFT_DEG)}
        given = {"sheet_angle": math.radians(a), "backed": False}
        sails = [
            {**s, **given, **({"lug_side": lee} if lugs[s["id"]].get("dipping") else {})}
            if s["id"] in lugs
            else s
            for s in base["snap"]["sails"]
        ]
        poses.append({"key": f"{a:g}", "snap": {**base["snap"], "wind": wind, "sails": sails}})
    yards = {sid: s["roles"]["yard"] for sid, s in lugs.items()}
    masts = {sid: lugs[s.get("sheeted_to") or sid]["roles"]["mast"] for sid, s in lugs.items()}
    d = {"graph": base["graph"], "poses": poses, "ids": list(lugs)}
    d["spars"] = [*yards.values(), *masts.values()]
    got, held = gl_harness.evaluate(SPARS, d), gl_harness.evaluate(HELD_OFF, d)
    rows = {}
    for sid, yard in yards.items():
        flat, axis = _way(got["0"][yard]), _way(got["0"][masts[sid]])
        assert abs(flat[1]) < 1e-6, (fname, sid)  # hauled flat, in her fore-and-aft plane
        for a in SHEETS_DEG:
            rows[sid, a] = round(out * _turned_deg(flat, _way(got[f"{a:g}"][yard]), axis), 2)
    print(f"\n{fname}, {tack} tack: each yard's swing: {rows}; held off a mast: {held}")
    for (sid, a), swung in rows.items():
        assert swung == pytest.approx(a, abs=SWING_GIVE_DEG), (fname, sid, a, swung)
    assert not any(held.values()), (fname, held)
    assert not gl_harness.errors


CLEW_SHEETS_DEG = (0.0, 8.0, 20.0, 45.0, 60.0, 85.0)


@pytest.mark.parametrize("fname", LATEEN_FILES)
def test_a_whole_lateens_clew_is_never_let_below_the_height_it_is_cut_at(gl_harness, fname):
    """The owner's word of 22 December on the polacre's fore clew, let down to 1.29 m above the
    water as her sheet was eased, her fore mast being raked forward: "the foresail fix by raising
    the clew by about half a metre is fine". On the good hand, whole and with her reef in, each
    whole lateen's clew as drawn is never below where it is with her sheet hauled flat, the height
    it is cut at: on a mast raked forward, as the polacre's fore mast is, it is at it at every
    sheet, as on an upright one; on a mast raked aft it goes up as it is eased. And the yard has
    none of it: it lies where it does with the sail hauled up in its gear, whose clew nothing
    holds."""
    poses = {
        f"{state} {n} {a:g}": {"sheet_angle": math.radians(a), "reefs": n, "state": state}
        for state in ("set", "in_the_gear")
        for n in (0, 1)
        for a in CLEW_SHEETS_DEG
    }
    d = _posed(fname, poses)
    yards = {s["id"]: s["roles"]["yard"] for s in d["graph"]["sails"] if s["id"] in d["ids"]}
    masts = {s["id"]: s["parent"] for s in d["graph"]["spars"] if s["id"] in yards.values()}
    d["spars"] = [*yards.values(), *masts.values()]
    cloth, spars = gl_harness.evaluate(CLOTH, d), gl_harness.evaluate(SPARS, d)
    print(f"\n{fname}: each clew's height over the water, m, at {CLEW_SHEETS_DEG} degrees of sheet")
    for sid, yard in yards.items():
        forward = _way(spars["set 0 0"][masts[yard]])[0]  # how her mast is raked
        if (fname, sid) == ("polacre.yaml", "fore.lateen"):  # the one the owner spoke of
            cut = cloth["set 0 0"][sid]["corners"][2][2]
            assert forward > 1e-3 and cut == pytest.approx(2.15, abs=5e-3), (forward, cut)
        for n in (0, 1):
            clews = [cloth[f"set {n} {a:g}"][sid]["corners"][2][2] for a in CLEW_SHEETS_DEG]
            print(f"  {sid}, {n}: {[round(z, 2) for z in clews]}")
            assert min(clews) >= clews[0] - 1e-6, (fname, sid, n, clews)
            assert (max(clews) - clews[0] > 1e-6) == (forward < -1e-3), (sid, n, forward, clews)
            for a in CLEW_SHEETS_DEG:
                laid = [spars[f"{state} {n} {a:g}"][yard] for state in ("set", "in_the_gear")]
                assert laid[0] and laid[0] == laid[1], (fname, sid, n, a)
    assert not gl_harness.errors


def _area(points: list) -> float:
    """The whole area of the triangles whose corners `points` are, three by three."""
    total = 0.0
    for k in range(0, len(points) - 2, 3):
        a, b, c = points[k : k + 3]
        u, w = ([q - p for p, q in zip(a, x, strict=True)] for x in (b, c))
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        total += math.hypot(*n) / 2
    return total


def _along(points: list, p: list) -> tuple[float, float]:
    """How far `p` is along a drawn spar from its lowest end, and how far off its line."""
    low, way = min(points, key=lambda q: q[2]), _way(points)
    r = [b - a for a, b in zip(low, p, strict=True)]
    along = sum(a * b for a, b in zip(r, way, strict=True))
    return along, math.sqrt(max(0.0, sum(a * a for a in r) - along * along))


@pytest.mark.parametrize("hand", ["good", "bad", "aback"])
@pytest.mark.parametrize("fname", LATEEN_FILES)
def test_a_whole_lateens_reef_lies_along_her_yard(gl_harness, fname, hand):
    """Each whole lateen with no reef, one, two and three in, a fifth of her cloth in each, on
    either hand and held aback, her sheet hauled flat, close-hauled and well eased.

    The reef lies along the yard: the head of the cloth left is on the drawn yard's own line at
    both its ends, from the throat where it was, and shorter with each reef; the cloth below it is
    as it was cut, as far from throat to clew as the whole one's; and the clew stands higher with
    each. The area is the engine's at each reef: exactly by her corners, and by the triangles
    drawn within what their bellied edges take (0.056 the most), read with the sheet hauled flat,
    where the cloth lies in its cut's own plane (eased, her sheet holds her clew out square). And
    the yard swings with her sheet while she is reefed as while she is not. At 331f025e the same
    cloth was drawn with the reefs in and out; at bb2f8cd3 its foot was raised and its head left
    whole."""
    side = {"good": "larboard", "bad": "starboard", "aback": "starboard"}[hand]
    poses = {
        f"{n} {a:g}": {
            "sheet_angle": math.radians(a),
            "reefs": n,
            "lug_side": side,
            "backed": hand == "aback",
        }
        for n in REEFS
        for a in REEF_SHEETS_DEG
    }
    d = _posed(fname, poses)
    sails = {s["id"]: s for s in d["graph"]["sails"]}
    for sid in d["ids"]:
        sails[sid].update(reef_bands=len(REEFS) - 1, reef_factor=REEF_TAKES)
    yards = {sid: sails[sid]["roles"]["yard"] for sid in d["ids"]}
    d["spars"] = list(yards.values())
    cloth, spars = gl_harness.evaluate(CLOTH, d), gl_harness.evaluate(SPARS, d)
    print(f"\n{fname}, {hand}: head, m, clew's height, m, and share of area by corners and drawn")
    for sid, yard in yards.items():
        flat, cut = {}, []
        for a in REEF_SHEETS_DEG:
            whole, heads, clews = cloth[f"0 {a:g}"][sid], [], []
            for n in REEFS:
                got, at = cloth[f"{n} {a:g}"][sid], (fname, sid, a, n)
                laid = spars[f"{n} {a:g}"][yard]
                throat, peak, clew, tack = got["corners"]
                assert laid == spars[f"0 {a:g}"][yard], at  # the yard's place is her sheet's alone
                # the corners are the drawn cloth's, but a clew held on the mast, which bends it
                assert max(got["away"][: 3 if hand == "good" or a == 0.0 else 2]) < 0.02, at
                (low, off_low), (high, off_high) = _along(laid, throat), _along(laid, peak)
                assert max(off_low, off_high) < ON_THE_YARD_M, (at, off_low, off_high)
                assert math.dist(throat, whole["corners"][0]) < 1e-9, at
                assert math.dist(tack, whole["corners"][3]) < 1e-9, at
                heads.append(high - low)
                clews.append(clew[2])
                if a == 0.0 and hand != "bad":  # there a clew forward of her mast is held on it
                    assert math.dist(throat, clew) == pytest.approx(
                        math.dist(whole["corners"][0], whole["corners"][2]), abs=1e-6
                    ), at
                    drawn = _area(got["points"]), _area([throat, peak, clew, throat, clew, tack])
                    flat[n] = drawn
                    left, share = (
                        1.0 - REEF_TAKES * n,
                        [x / y for x, y in zip(drawn, flat[0], strict=True)],
                    )
                    assert share[1] == pytest.approx(left, abs=1e-6), (at, share)
                    assert share[0] == pytest.approx(left, abs=AREA_GIVE), (at, share)
                    print(f"  {sid}, {n}: {heads[-1]:.2f}, {clew[2]:.2f}, {share}")
            # each reef shortens her head by a share of it, on the least lateen as on the greatest;
            # and by as much with her sheet eased as with it flat, where her area is measured
            least = HEAD_STEP * heads[0]
            assert all(x > y + least for x, y in zip(heads, heads[1:], strict=False)), (sid, heads)
            cut = cut or heads
            assert heads == pytest.approx(cut, abs=ON_THE_YARD_M), (sid, a, heads, cut)
            assert all(x < y for x, y in zip(clews, clews[1:], strict=False)), (sid, a, clews)
    assert not gl_harness.errors


def test_a_filed_lateens_reef_is_drawn_as_the_engine_takes_it_in(gl_harness):
    """The committed ships' own reefs: every whole lateen the files give a band has the share of
    her area the engine leaves her with it in (`reef_factor`, a quarter out), and one with no band
    is drawn whole whatever is asked of her."""
    banded = set()
    for fname in LATEEN_FILES:
        d = _posed(fname, {str(n): {"sheet_angle": 0.0, "reefs": n} for n in (0, 1)})
        got = gl_harness.evaluate(CLOTH, d)
        for s in d["graph"]["sails"]:
            if s["id"] not in d["ids"] or s["id"] not in got["0"]:
                continue
            corners = [got[str(n)][s["id"]]["corners"] for n in (0, 1)]
            whole, reefed = (_area([c[0], c[1], c[2], c[0], c[2], c[3]]) for c in corners)
            left = 1.0 - s["reef_factor"] if s["reef_bands"] else 1.0
            assert reefed / whole == pytest.approx(left, abs=1e-6), (fname, s["id"])
            if s["reef_bands"]:
                banded.add((fname, s["id"]))
    assert len(banded) == 8, banded
    assert not gl_harness.errors
