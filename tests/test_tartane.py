"""Package 90, the tartane: the whole lateen's shared cut, `tools/ships/lateen.py`, and her two
files, `data/ships/tartane.yaml` (the trader) and `data/ships/coastguard-tartane.yaml` (the
guarda-costa of the same hull), written by `tools/ships/tartane.py` (docs/design/
Design-Ship-Tartane.md, Tar-D; her measuring, docs/design/ships-design/pages-tartane.md, Pages;
docs/design/Plan-Package90.md §7.1, §7.2, §8.1: the tartane's builder fills `lateen.py` and merges
it alone, before the polacre's and the xebec's rigs are written).

Her truths, 7-681 to 7-689 (Tar-D §13's T-1 to T-9), are written here under their numbers where
they hold on the tree as it stands, each a state: 7-681 (T-1), 7-683 (T-3, her tack and wear, her
lateens shifted, her times in bands; over 22 knots she wears), 7-684 (T-4, the bad hand and `shift
the mainsail`), 7-685 (T-5, hove to within truth 12's band), 7-688 (T-8) and 7-689 (T-9, taken
aback, pinned to the measure in bands: the lead's nudge 108, item 4; and her own tack in 22 knots
kept full and by, pinned so: the lead's nudge 121, item 1); and 7-695, from the spare,
her watch by night (the lead's nudge 38, question 4). The others stay drafted in her design's §13:
7-682 (T-2, a point nearer the wind than a square-rigger) and 7-686 (T-6, the gale) wait on A8,
which tunes the lateen row; 7-687 (T-7, her great sail's all-hands call) on the engine's
`set_lateen`, which is to call all hands when the watch is too few (the lead's nudge 108, item 3).
Old: 7-689 waiting on the lead's band (her report §22); before the engine's steps merged, 7-681
and 7-688 alone written, 7-683 to 7-685 waiting.

`lateen.py` is pure: it imports nothing of the generator or the game, has no `build` and is
named by no `SHIP_MODULES` row. Its cut is a whole lateen's (docs/design/Design-Ship-Tartane.md
§4.1, Design-Ship-Polacre.md §4.3, Design-Ship-Xebec.md §4.2): the yard slung a third of its
length from the car on the mast's raked line, the head the yard less its ends (Forfait 1788 p.
121), three-cornered (Lescallier p. 378) and written with four corners `[tack, throat, peak,
clew]` for the drawing, the tack a short luff under the throat; Lescallier p. 379's lines; and its
checks each raised in words.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from freesail.ship.loader import load_ship, load_spec
from freesail.ship.parts import SailState
from freesail.world import captains
from freesail.world import ships as S
from freesail.world.ships import polar_of

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def lateen():
    """`tools/ships/lateen.py`, imported as a module on its own (it imports nothing of the
    generator)."""
    spec = importlib.util.spec_from_file_location(
        "lateen_under_test", ROOT / "tools" / "ships" / "lateen.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _mast(rake_deg=0.0, x=4.0, deck=1.0):
    """A mast's raked line: x at a height above the water, `rake_deg` positive aft."""
    return lambda z: x - math.tan(math.radians(rake_deg)) * (z - deck)


# A round lateen for the cut's own tests: a 24-m yard at 50 degrees slung 9 m above the water on a
# mast standing upright at x 4, a third of a metre at the car and half a metre at the penne.
YARD = {"yard_m": 24.0, "car_end_m": 0.3, "penne_end_m": 0.5, "yard_deg": 50.0, "sling_z": 9.0}


def test_the_lateens_cut_is_pure_imports_nothing_of_the_game_and_has_no_build():
    tree = ast.parse((ROOT / "tools" / "ships" / "lateen.py").read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add((node.module or "").split(".")[0])
    assert imported == {"__future__", "math"}
    names = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    assert names == {"area_centroid", "meet", "_positive", "cut", "lines", "check"}
    assert "build" not in names
    assert "whole lateen's cut" in ast.get_docstring(tree)


def test_the_yard_is_slung_a_third_from_the_car_on_the_masts_raked_line(lateen):
    for rake in (-3.0, 0.0, 10.0):
        mast = _mast(rake)
        c = lateen.cut(**YARD, mast_x_at=mast, luff_m=0.3, leech_m=18.0, foot_m=14.0)
        car, penne, sling = c["car"], c["penne"], c["sling"]
        assert math.dist(car, penne) == pytest.approx(24.0)
        assert math.dist(car, sling) == pytest.approx(8.0)  # a third of 24 m
        assert sling == pytest.approx((mast(9.0), 9.0))
        # the penne aft and up at the yard's angle
        assert math.degrees(math.atan2(penne[1] - car[1], car[0] - penne[0])) == pytest.approx(50)


def test_the_head_is_the_yard_less_its_ends_and_the_tack_a_luff_under_the_throat(lateen):
    c = lateen.cut(**YARD, mast_x_at=_mast(), luff_m=0.3, leech_m=18.0, foot_m=14.0)
    tack, throat, peak, clew = c["corners"]
    assert c["head"] == pytest.approx(23.2)
    assert math.dist(throat, peak) == pytest.approx(23.2)
    assert math.dist(c["car"], throat) == pytest.approx(0.3)
    assert math.dist(c["penne"], peak) == pytest.approx(0.5)
    assert tack == pytest.approx((throat[0], throat[1] - 0.3))
    assert c["luff"] == 0.3


def test_the_clew_is_where_the_leech_and_the_foot_meet_the_lower_or_the_point_given(lateen):
    c = lateen.cut(**YARD, mast_x_at=_mast(), luff_m=0.3, leech_m=18.0, foot_m=14.0)
    tack, _, peak, clew = c["corners"]
    assert math.dist(peak, clew) == pytest.approx(18.0)
    assert math.dist(tack, clew) == pytest.approx(14.0)
    other = max(lateen.meet(tack, 14.0, peak, 18.0), key=lambda p: p[1])
    assert clew[1] < other[1]  # the lower of the two
    assert (c["leech"], c["foot"]) == pytest.approx((18.0, 14.0))
    given = lateen.cut(**YARD, mast_x_at=_mast(), luff_m=0.3, clew=(-4.0, 1.5))
    assert given["corners"][3] == (-4.0, 1.5)
    assert given["leech"] == pytest.approx(math.dist(given["corners"][2], (-4.0, 1.5)))


def test_the_area_and_the_centre_are_the_corners_by_the_shoelace(lateen):
    c = lateen.cut(**YARD, mast_x_at=_mast(), luff_m=0.3, clew=(-4.0, 1.5))
    tack, throat, peak, clew = c["corners"]

    # a quadrilateral, split on the tack-peak diagonal
    def tri(a, b, d):
        return abs((b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1])) / 2

    assert c["area"] == pytest.approx(tri(tack, throat, peak) + tri(tack, peak, clew))
    assert lateen.area_centroid([(0, 0), (4, 0), (4, 3), (0, 3)]) == pytest.approx((12, 2, 1.5))


def test_lescalliers_lines_of_a_whole_lateen(lateen):
    assert lateen.lines("main.lateen_yard", "main.lateen") == [
        ("main.lateen_yard.jeers", "halyard", "main.lateen_yard", None),
        ("main.lateen_yard.ourse.starboard", "guy", "main.lateen_yard", "starboard"),
        ("main.lateen_yard.ourse.larboard", "guy", "main.lateen_yard", "larboard"),
        ("main.lateen_yard.oste.starboard", "vang", "main.lateen_yard", "starboard"),
        ("main.lateen_yard.oste.larboard", "vang", "main.lateen_yard", "larboard"),
        ("main.lateen_yard.van.starboard", "vang", "main.lateen_yard", "starboard"),
        ("main.lateen_yard.van.larboard", "vang", "main.lateen_yard", "larboard"),
        ("main.lateen.sheet", "sheet", "main.lateen", None),
        ("main.lateen.tack", "tack", "main.lateen", None),
    ]


def test_the_cuts_refusals_are_said_in_words(lateen):
    mast = _mast()
    base = dict(YARD, mast_x_at=mast, luff_m=0.3, leech_m=18.0, foot_m=14.0)
    cases = [
        (dict(yard_deg=0.0), "rises aft at more than nothing and less than upright"),
        (dict(yard_deg=90.0), "rises aft at more than nothing and less than upright"),
        (dict(luff_m=0.0), "the lateen's luff is 0.0; it is more than nothing."),
        (dict(yard_m=-1.0), "the lateen's yard is -1.0; it is more than nothing."),
        (dict(car_end_m=-0.1), "the lateen yard's end at the car is -0.1; it is nothing or more."),
        (dict(car_end_m=9.0), "reach past its sling"),
        (dict(leech_m=1.0, foot_m=1.0), "cannot meet"),
        (dict(clew=(0.0, 1.0)), "the lateen's clew is given twice"),
        (dict(leech_m=None), "the lateen's clew is not given"),
    ]
    for change, words in cases:
        with pytest.raises(ValueError, match=re.escape(words)):
            lateen.cut(**{**base, **change})


def test_the_checks_hold_a_true_cut_and_raise_each_fault_in_words(lateen):
    mast = _mast()
    c = lateen.cut(**YARD, mast_x_at=mast, luff_m=0.3, leech_m=18.0, foot_m=14.0)
    written = lateen.lines("main.lateen_yard", "main.lateen")
    kw = dict(mast_x_at=mast, aft_x=-12.0, sail_id="main.lateen", yard_m=24.0, ends=(0.3, 0.5))
    lateen.check(c, written, **kw)
    lateen.check(c, written, **kw, deck_at=lambda x: 1.0)
    # the sling off the mast's raked line
    with pytest.raises(ValueError, match="slung \\+0.50 m off the mast's raked line"):
        lateen.check(c, written, **{**kw, "mast_x_at": _mast(x=3.5)})
    # the head not the yard less its ends
    with pytest.raises(ValueError, match="the head is the yard less its ends"):
        lateen.check(c, written, **{**kw, "yard_m": 25.0})
    # the peak abaft the farthest its sheet leads
    with pytest.raises(ValueError, match="the lateen's peak stands at x"):
        lateen.check(c, written, **{**kw, "aft_x": 0.0})
    # a corner under the deck
    with pytest.raises(ValueError, match="under her deck there"):
        lateen.check(c, written, **kw, deck_at=lambda x: 5.0)
    # a luff of nothing
    flat = dict(c, corners=[c["corners"][1], *c["corners"][1:]])
    with pytest.raises(ValueError, match="the lateen's tack stands on its throat"):
        lateen.check(flat, written, **kw)
    # a sheet sided, two sheets, no tack
    sided = [ln for ln in written if ln[1] != "sheet"] + [
        ("main.lateen.sheet.starboard", "sheet", "main.lateen", "starboard")
    ]
    with pytest.raises(ValueError, match="the lateen has 1 sheets, sided \\['starboard'\\]"):
        lateen.check(c, sided, **kw)
    two = [*written, ("main.lateen.sheet2", "sheet", "main.lateen", None)]
    with pytest.raises(ValueError, match="the lateen has 2 sheets"):
        lateen.check(c, two, **kw)
    tackless = [ln for ln in written if ln[1] != "tack"]
    with pytest.raises(ValueError, match="the lateen has 0 tacks"):
        lateen.check(c, tackless, **kw)


# ---------------------------------------------------------------------------
# Her two files: the generator's report, the hull, the rig, her company, her guns, her rows
# ---------------------------------------------------------------------------

HER = "data/ships/tartane.yaml"
GUARD = "data/ships/coastguard-tartane.yaml"
PIED = 0.3248


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """Her module run as the generator runs it (`gen_ships` the running script), into a scratch
    folder: her files and her report."""
    out = tmp_path_factory.mktemp("tartane")
    probe = (
        "import sys\n"
        "sys.path.insert(0, 'tools')\n"
        "import gen_ships\n"
        "from ships import tartane\n"
        "tartane.build(sys.argv[1])\n"
    )
    run = subprocess.run(
        [sys.executable, "-c", probe, str(out)],
        check=True,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    return out, run.stderr


def _report(stderr, words):
    return [line for line in stderr.splitlines() if words in line]


def test_her_module_writes_her_two_files_byte_for_byte_as_committed(built):
    out, _ = built
    assert sorted(p.name for p in out.iterdir()) == ["coastguard-tartane.yaml", "tartane.yaml"]
    for name in ("tartane.yaml", "coastguard-tartane.yaml"):
        assert (out / name).read_bytes() == (ROOT / "data" / "ships" / name).read_bytes(), name


@pytest.mark.parametrize("path", [HER, GUARD])
def test_her_files_load_with_no_warning_every_part_rated(path):
    spec = load_spec(path)
    assert spec.warnings == []
    ship = load_ship(path)
    assert all(sp.rating_kn > 0.0 for sp in spec.spars)
    assert all(ln.rating_kn > 0.0 for ln in ship.lines.values())
    p = polar_of(path)
    assert all(v >= 0.0 for row in p.speeds_kn for v in row)


@pytest.mark.parametrize("path", [HER, GUARD])
def test_her_hull_is_her_drawn_body_on_h_outside_the_plank(path, built):
    """Tar-D §2 with the lead's rulings of 2026-11-20 (nudges 29 and 30): every figure on H, the
    line the sheet marks; her displacement the body as drawn outside the plank, Chapman's body to
    H with its keel (135.2 t moulded: Pages §4.3) and a plank of 2½ pouces (JUDGEMENT), the range
    2 to 3 pouces in her report."""
    hull = load_spec(path).hull
    assert (hull.length_waterline_m, hull.draught_m, hull.lateral_area_m2) == (18.47, 2.38, 40.9)
    assert (hull.hull_speed_kn, hull.deck_height_m, hull.gm_m) == (10.4, 0.54, 0.8)
    assert hull.beam_m == round(20 * PIED + PIED / 3, 2) == 6.6
    assert hull.displacement_kg == 142200.0
    _, stderr = built
    stem = Path(path).stem
    line = _report(stderr, f"{stem}: her body drawn to H")[0]
    assert "135.2 t moulded" in line and "142.2 t outside the plank, filed" in line
    assert "140.8 to 143.6 t on 2 to 3 pouces" in line
    drawn = _report(stderr, f"{stem}: the hull as drawn (freesail/ship/form.py): drawn displ")[0]
    assert "drawn displacement 143 t against the filed 142 t (+1%)" in drawn


def test_her_profile_is_chapmans_plate_at_her_scale_with_the_plank():
    """Tar-D §3 (Pages §6): every line of the plate at her scale on H, rung S† (stand-in), each
    half-breadth the plate's moulded one and the plank; the war tartane's four ports a side only
    in the coastguard's file, the trader no war tartane."""
    plank = 2.5 / 12 * PIED
    for path in (HER, GUARD):
        prof = load_spec(path).hull.profile
        assert prof.rail_m[0] == (-9.72, 3.3) and prof.rail_m[-1] == (10.38, 3.67)
        assert prof.keel_m == ((-8.91, -2.43), (0.0, -2.38), (6.71, -2.32))
        assert prof.stem_m[-1] == (10.58, 4.74) and prof.stern_m[3] == (-9.23, 0.0)
        midship = [t for t in prof.breadth_m if t[0] == -0.23][0]
        assert midship[1] == pytest.approx(3.27 + plank, abs=0.006)
        marks = dict(prof.marks)
        assert marks["rail_m"] == marks["breadth_m"] == "stand-in"
        assert prof.form.stern.type == "round" and prof.form.head == "knee"
    assert load_spec(HER).hull.profile.ports_m == ()
    ports = dict(load_spec(GUARD).hull.profile.ports_m)["upper"]
    assert [(x, s) for x, s, _ in ports] == [
        (-4.66, 1.37),
        (-1.94, 1.11),
        (3.21, 1.18),
        (5.93, 1.57),
    ]
    assert dict(load_spec(GUARD).hull.profile.port_size_m)["upper"] == (0.52, 0.54)


def test_her_masts_and_yards_hold_forfaits_table_ii():
    """Truth 7-681's figures (T-1): her masts, yards and places within rounding of Forfait 1788
    Table II's Humble (read on the page image: Tar §2.1), the pied du roi 0.3248 m; the topgallant
    the Humble carries left out (Tar-D §4.1)."""
    spars = {s.id: s for s in load_spec(HER).spars}
    assert spars["main.lateen_yard"].length_m == round(75 * PIED, 2)
    assert spars["main.topsail.yard"].length_m == round(32 * PIED, 2)
    assert spars["main.treou.yard"].length_m == round(41 * PIED, 2)
    assert spars["mizzen.lateen_yard"].length_m == round(47 * PIED, 2)
    assert spars["bowsprit"].length_m == round(10.5 * PIED, 2)
    assert "main.topgallant.yard" not in spars and "main.topmast" not in spars


def test_her_main_stands_upright_by_the_owners_rule_one_figure():
    """Her main's rake, one figure in her module (the owner's rule of 2026-11-20: the better
    sailing of upright and slightly forward, measured: docs/dev/TuningNotes.md, the tartane's
    section): upright, as Chapman's Pl. LXII No. 16 draws a tartane's main; her mizen raked aft
    10 degrees (JUDGEMENT on Forfait p. 128)."""
    spars = {s.id: s for s in load_spec(HER).spars}
    assert spars["main.mast"].rake_deg is None
    assert spars["mizzen.mast"].rake_deg == 10.0
    assert spars["main.mast"].x_m == 3.87  # Forfait's 10 pieds 5 pouces before the middle


def test_her_great_lateen_is_cut_by_forfaits_rule_and_her_sail_is_his(built):
    """Tar-D §4.1, §4.5 (Forfait p. 121): the great lateen's head the yard less its ends, its yard
    slung a third from the car on the main's raked line at its hounds and peaked so that the car
    is tacked at the stem, its clew on the deck at the mast's foot (her design's reading, R); the
    mizen lateen 'semblable' (Forfait pp. 124-125), its clew at its own mast's foot, its peak inside
    the outrigger's end; her plain sail checked against the Humble's 2,237½ square pieds less his
    topgallant's 20 m² (JUDGEMENT), within ±15%: 197.6 m², -8.5%, a departure, her topsail cut
    3 pieds clear of the great lateen's slings, its foot 0.9 of its own yard (the lead's nudge 89;
    old: 216.1 m², +0.0%, the topsail 77 m² cut down to the hounds)."""
    spec = load_spec(HER)
    sails = {s.id: s for s in spec.sails}
    great = sails["main.lateen"]
    # whole and dipping: set to leeward and shifted round its mast by itself (A1a; old: not
    # dipping, before the step was on the package's branch), the mizen and the bouffette alike
    assert great.cls == "lateen" and not great.cut_at_mast and great.dipping
    assert sails["mizzen.lateen"].dipping and sails["main.bouffette"].dipping
    tack, throat, peak, clew = great.corners_m
    assert math.dist(throat, peak) == pytest.approx((75 - 2.25) * PIED, abs=0.02)
    assert clew == (3.87, 0.31)  # the deck at the main's foot, above the datum
    assert tack[0] == throat[0] and throat[1] - tack[1] == pytest.approx(0.3)
    _, stderr = built
    assert _report(stderr, "tartane: the great yard peaked 34.4 degrees to tack its car")
    assert _report(stderr, "tartane: her plain sail 197.6 m² against Forfait's 236.0 m²")
    assert _report(stderr, "(216.0): -8.5%, within ±15%: a departure")
    plain = sum(sails[s].area_m2 for s in load_ship(HER).groups["plain sail"])
    assert plain == 197  # old 216
    assert (sails["main.lateen"].area_m2, sails["mizzen.lateen"].area_m2) == (79, 26)
    assert (sails["main.topsail"].area_m2, sails["jib"].area_m2) == (58, 34)  # old 77, 34


@pytest.fixture(scope="module")
def square_cut():
    """Her module's cut of her two square sails, unrounded, above her water, as the generator
    runs it: the great lateen's slings (the main's hounds), the topsail's foot, the tréou's
    yard."""
    probe = (
        "import json, sys\n"
        "sys.path.insert(0, 'tools')\n"
        "import gen_ships\n"
        "from ships import tartane as t\n"
        "m = t.masts()\n"
        "sq = t.square_cuts(m)\n"
        "ts, tr = sq['main.topsail'], sq['main.treou']\n"
        "print(json.dumps({'slings': m['main'].hounds_z, 'foot': ts['yard_z'] - ts['depth'],\n"
        "                  'treou_yard': tr['yard_z'], 'pied': t.pieds(1)}))\n"
    )
    run = subprocess.run(
        [sys.executable, "-c", probe], check=True, cwd=ROOT, capture_output=True, text=True
    )
    return json.loads(run.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("path", [HER, GUARD])
def test_her_topsails_foot_stands_three_pieds_clear_of_the_great_lateens_slings(path, square_cut):
    """The lead's ruling of her re-cut (nudge 89, item 1), pinned (nudge 105): her topsail cut 3
    pieds clear of the great lateen's slings at the main's hounds, and her tréou's yard 1 pied
    under them (nudge 90, item 2), so that no later change brings the clearance to nothing unseen.
    Her module's cut is 3 pieds and 1 pied exactly. Her file, read in one datum as the engine's
    served step reads it (`ship/graph._square_foot_m`: the centre, filed above her water, brought
    to her deck), puts the foot 1.03 m over the slings: its centre is written to a tenth of a metre
    and the foot doubles it. Old, the cut down to the hounds: 0.00 m by the cut, 0.03 m in her file
    (8.34 against 8.31 m over her deck)."""
    cut = square_cut
    assert cut["pied"] == pytest.approx(PIED)
    assert cut["foot"] - cut["slings"] == pytest.approx(3 * PIED, abs=1e-9)
    assert cut["slings"] - cut["treou_yard"] == pytest.approx(PIED, abs=1e-9)
    spec = load_spec(path)
    deck = spec.hull.deck_height_m
    spars = {s.id: s for s in spec.spars}
    topsail = next(s for s in spec.sails if s.id == "main.topsail")
    foot = 2.0 * (topsail.centre_height_m - deck) - spars["main.topsail.yard"].height_m
    slings = spars["main.lateen_yard"].height_m
    assert foot - slings == pytest.approx(1.03, abs=0.005)  # old 0.03
    assert foot - slings >= 3 * PIED - 2 * 0.05  # never under 3 pieds by more than the rounding
    assert slings - spars["main.treou.yard"].height_m == pytest.approx(0.33, abs=0.005)  # old 0.0


def test_her_groups_are_her_designs_and_name_no_courses():
    """Tar-D §4.4: plain sail the two lateens, the topsail and the jib, set in the order jib,
    topsail, great lateen, mizen, so that the headsail and the square sail cast her head before
    the lateens draw (the lead's nudge 90, JUDGEMENT; old: the great lateen first). All sail is
    her plain sail: the tréou is no sail by the wind, set by its own order, and never with the
    great lateen (the lead's nudge 90; old: all sail the tréou with them). No "courses" (her
    lateen is no course). Her design's "lateens" group is not filed: the standing book has no
    "lateens" family (truth 7-625; `freesail/standing/book.py`), which A1b did not add."""
    ship = load_ship(HER)
    g = ship.groups
    assert g["plain sail"] == ["jib", "main.topsail", "main.lateen", "mizzen.lateen"]
    assert g["all sail"] == g["plain sail"] and "main.treou" not in g["all sail"]
    assert set(g["square sails"]) == {"main.topsail", "main.treou"}
    assert "courses" not in g and "lateens" not in g
    assert ship.aliases["mainsail"] == "main.lateen" and ship.aliases["mizen"] == "mizzen.lateen"
    sails = {s.id: s for s in load_spec(HER).sails}
    assert sails["main.treou"].flying and sails["main.treou"].cls == "square"
    assert not sails["main.bouffette"].bent and sails["main.bouffette"].in_place_of == "main.lateen"


def test_her_companies_ten_and_thirty_four_the_trader_french_the_guarda_costa_spanish():
    """Tar-D §6: the trader's ten, the master and the mate each heading a watch (ruling 11), six
    able seamen, the boy and the cook; the guarda-costa's thirty-four. The trader's names are
    from the french list (her design's §6.4, the lead's nudge 38), which reads her as France's,
    and the guarda-costa's from the spanish (package 90's N1), which reads her as Spain's. Old
    (71dd278): both spanish."""
    trader, guard = load_spec(HER).crew, load_spec(GUARD).crew
    assert (trader.complement, guard.complement) == (10, 34)
    assert (trader.names, guard.names) == ("french", "spanish")
    assert [p.post for p in trader.posts] == [p.post for p in guard.posts] == ["master", "mate"]
    trader_stations = sum(trader.stations.values())
    guard_stations = sum(guard.stations.values())
    assert (trader_stations, guard_stations) == (8, 32)


def test_her_trader_is_watched_three_able_seamen_a_side_the_boy_to_the_starboard():
    """The lead's nudge 41, point 3: her complement's words say what her bill draws, for a player
    reads the muster. Her design's §6.1 has six able seamen, three a watch, in watches of three
    seamen, four with the boy. Her stations four and three: the muster watches the forecastle's
    four two a side and the afterguard's two able seamen one a side, its odd hand, the boy, to the
    starboard (freesail/crew/muster.py, rule 3); and her file's words say so. Old (8998c08): the
    forecastle three and the afterguard four, watched four able seamen to the starboard and two
    with the boy to the larboard, under words of "two watches of three"."""
    import random

    from freesail.crew.model import Rating, Watch
    from freesail.crew.muster import muster

    spec = load_spec(HER).crew
    stations = {st: n for st, n in spec.stations.items() if n}
    assert stations == {"forecastle": 4, "afterguard": 3, "idlers": 1}
    crew = muster(spec, random.Random(7))
    able = [
        len([s for s in crew.sailors if s.watch is watch and s.rating is Rating.ABLE])
        for watch in (Watch.STARBOARD, Watch.LARBOARD)
    ]
    assert able == [3, 3]
    boys = [(s.station.value, s.watch) for s in crew.sailors if s.rating is Rating.ORDINARY]
    assert boys == [("afterguard", Watch.STARBOARD)]
    words = (ROOT / HER).read_text(encoding="utf-8")
    assert "six able seamen in two watches of three, a boy in the starboard watch, and a" in words


@pytest.mark.parametrize(
    ("path", "nation", "names"), [(HER, "france", "french"), (GUARD, "spain", "spanish")]
)
def test_each_of_her_files_reads_as_its_lists_nation_with_no_nation_given(path, nation, names):
    """The lead's nudge 38, question 6, by truth 7-680's measure: her scenario giving no nation,
    the trader reads as France's and her people carry French names, and the guarda-costa as
    Spain's with Spanish names. A Frenchman's people do not read as Spain's. Each given name as
    the muster writes it (`muster.abbreviate`, a muster book's short forms, which turn the french
    list's Charles into "Chas."). Old (71dd278): the trader read as Spain's, her people Spanish."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.crew.muster import abbreviate

    lists = yaml.safe_load((ROOT / "data" / "crew" / "names.yaml").read_text(encoding="utf-8"))
    given_written = {abbreviate(g) for g in lists[names]["given"]}
    world = make_world(7, path, Scenario())
    assert world.scenario.nation is None
    assert world.dealings.ship_nation == nation
    for sailor in world.ship.extra["crew"].sailors:
        given, surname = sailor.name.split(" ", 1)
        assert given in given_written and surname in lists[names]["surnames"], sailor.name


def test_the_guarda_costas_guns_are_chapmans_in_the_war_tartanes_ports():
    """Tar-D §7 (package 81's checklist): eight long 4-pounders, one in each of the war tartane's
    four ports a side, each at its port's sill, and four swivels on the rail aft; drawn by the
    viewer's one rule (`tools/check_viewer_guns.py` clean); the trader unarmed, no armament."""
    from freesail.api import viewer_guns  # noqa: F401  (the check's own rule)

    assert load_spec(HER).armament is None
    arm = load_spec(GUARD).armament
    assert arm.default == "long guns"
    guns = arm.fits["long guns"].guns
    longs = [g for g in guns if g.kind == "long"]
    assert len(longs) == 8 and {g.pounder for g in longs} == {4.0}
    ports = {x: sill for x, sill, _ in dict(load_spec(GUARD).hull.profile.ports_m)["upper"]}
    assert all(ports[g.x_m] == g.height_m for g in longs)
    assert len([g for g in guns if g.kind == "swivel"]) == 4
    run = subprocess.run(
        [sys.executable, "tools/check_viewer_guns.py", HER, GUARD],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0 and run.stdout.strip().endswith("clean"), run.stdout


def test_her_descriptions_rows_and_words_rank_her_the_cutters_class():
    """Tar-D §8, §9: 'a tartane' at four miles; the trader 'a tartane, a coaster under her great
    lateen, deep laden', a merchant, unarmed; the guarda-costa 'a King's tartane, armed, a
    guarda-costa', the revenue role, her long guns; each ranked the cutter's class by every
    reading; her words, Falconer's and Steel's 'tartan', the Spanish 'tartana' and James's
    'garda-costa'."""
    for key, path, fit, roles in (
        ("tartane", HER, "unarmed", ["merchant"]),
        ("guarda-costa tartane", GUARD, "long guns", ["revenue"]),
    ):
        d = S.description(key)
        assert (d["file"], d["rig"], d["fit"], d["roles"]) == (path, "a tartane", fit, roles)
        readings = [
            captains.SIZE_RANK.get(key),
            captains.size_rank_of(key),
            captains.size_of_words(d["rig"]),
            captains.size_of_words(d["what"]),
            captains.size_rank_of(d["what"]),
            captains.size_of_file(d["file"]),
        ]
        assert readings == [1] * 6, key
    assert "King's" in S.description("guarda-costa tartane")["what"]
    for words, key in (
        ("a tartan", "tartane"),
        ("tartana", "tartane"),
        ("a garda-costa", "guarda-costa tartane"),
    ):
        assert S.description_key(words) == key


# ---------------------------------------------------------------------------
# Her truths that hold on the tree as it stands: 7-681 (T-1), 7-688 (T-8) and 7-695
# ---------------------------------------------------------------------------


def test_truth_7_681_her_particulars_hold_their_sources():
    """T-1 (Tar-D §13): her particulars hold their sources. Her length and breadth Forfait's
    Humble (62¾ by 20⅓ pieds; Table II, read on the page image), her masts and yards his within
    rounding, their places his from the middle of her perpendiculars (x +0.49 in her frame: Pages
    §6.4); her lines Chapman's Pl. LVII No. 16 at her scale, lengths by 1.100 and sections by 1.268
    (Pages §3.4): her waterline 18.47 m and her draught 2.38 m on H, her drawn displacement within
    Pages §4.3's ±6% of the filed."""
    spec = load_spec(HER)
    spars = {s.id: s for s in spec.spars}
    assert round(62.75 * PIED, 2) == 20.38 and spec.hull.beam_m == round((20 + 1 / 3) * PIED, 2)
    for sid, pieds in (
        ("main.lateen_yard", 75),
        ("main.topsail.yard", 32),
        ("mizzen.lateen_yard", 47),
        ("bowsprit", 10.5),
    ):
        assert spars[sid].length_m == pytest.approx(pieds * PIED, abs=0.005), sid
    assert spars["main.mast"].x_m == pytest.approx(0.49 + (10 + 5 / 12) * PIED, abs=0.01)
    assert spars["mizzen.mast"].x_m == pytest.approx(
        0.49 - (15 + 2 / 12) * PIED - math.tan(math.radians(10.0)) * (0.54 - 0.93), abs=0.01
    )
    # the main: 59 pieds heel to head, its heel on a keelson over the keel's upper edge
    main_head = -2.12 + 0.25 + 59 * PIED  # above the water, upright
    assert spars["main.mast"].height_m == pytest.approx(main_head - 0.54, abs=0.01)
    assert spec.hull.length_waterline_m == pytest.approx(56.55 * 0.2969 * 1.1003, abs=0.01)
    assert spec.hull.draught_m == pytest.approx(6.317 * 0.2969 * 1.2682, abs=0.01)
    drawn = 135.2 / 0.94, 135.2 / 1.06
    assert drawn[1] * 1000 < spec.hull.displacement_kg < drawn[0] * 1000 * 1.06


def test_truth_7_688_before_the_wind_the_treou_set_adds_way_the_great_lateen_taken_in_for_it():
    """T-8 (Tar-D §13; Lescallier p. 401: the tréou set with the wind aft; Falconer 1780, TREOU):
    running dead before 15 knots of wind, her great lateen taken in and her tréou set flying on
    its yard, she runs faster than under plain sail. Measured on the tree as it stands (seed 7),
    since her re-cut (her topsail 58 m², her tréou 77 m² on its yard 1 pied under the slings) and
    the engine's served step: 4.33 kn under plain sail; 4.03 with the great lateen taken in; 4.57
    with the tréou set (old: 4.69, 4.35 and 4.86, on the old cut, the tréou 81 m²)."""
    from tests.test_known_truths import knots, make, run, settle

    w = make(HER, 180.0, 15.0, 4.0)
    settle(w, ["call all hands", "set plain sail", "square the yards"], sail_wait=1800, ticks=1200)
    plain = knots(w)
    assert w.ship.sails["main.treou"].state is SailState.FURLED
    w.submit("take in the mainsail")
    run(w, 600, trim_every=120)
    lateen_in = knots(w)
    assert w.ship.sails["main.lateen"].state is SailState.IN_THE_GEAR
    w.submit("set the treou")
    run(w, 900, trim_every=120)
    assert w.ship.sails["main.treou"].state is SailState.SET
    assert knots(w) > plain > lateen_in


# Her tréou's order and its way back (the engine's served step, `scripts.stands_apart` and
# `verbs._taken_in_first`), on her files by the wind at 292.5 in 15 kn, seed 7: the seconds from
# the order, each line of the two sails' work. The tréou is named "the treou" in them, as the
# order is typed (the lead's nudge 108, item 1; old: "the square sail", the seconds the same)
TREOU_ORDER = {
    GUARD: (
        [
            (1, "evolution.started", "Hands to the mainsail brails."),
            (
                1,
                "evolution.waiting",
                "The mainsail taken in first, for the treou does not stand with it on her mast; "
                "the treou is set when it is in.",
            ),
            (97, "sail.taken_in", "Took in the mainsail; brailed up to its yard."),
            (97, "evolution.started", "Hands to the treou halyard; sway up the yard."),
            (266, "sail.set", "Set the treou, flying."),
        ],
        [113, 161],
    ),
    # the trader: since the engine's b830cb46 (the whole party at a lateen's halyard; the lead's
    # nudge 141) her great lateen is set by 600 s, so it is brailed up first as the guarda-costa's
    # is, and it is set again sooner. Old (her watch alone, the great lateen still going up at
    # 600 s, the fourth sail of her plain sail set in turn): its setting countermanded, "Belayed
    # setting the mainsail; the mainsail left furled." and the tréou swayed up at once, at 1 s,
    # and set at 138 s; the way back [92, 232]
    HER: (
        [
            (1, "evolution.started", "Hands to the mainsail brails."),
            (
                1,
                "evolution.waiting",
                "The mainsail taken in first, for the treou does not stand with it on her mast; "
                "the treou is set when it is in.",
            ),
            (139, "sail.taken_in", "Took in the mainsail; brailed up to its yard."),
            (139, "evolution.started", "Hands to the treou halyard; sway up the yard."),
            (277, "sail.set", "Set the treou, flying."),
        ],
        [92, 149],
    ),
}


def _her_two_sails(w, order: str, seconds: int) -> tuple[list[tuple[int, str, str]], int]:
    """`order`'s lines of her great lateen's and her tréou's work, by the seconds from it, and the
    seconds she stood under both."""
    standing = {"set", "loosed", "sheeted", "goose_winged"}
    n0, t0 = len(w.log.all()), w.clock.tick
    w.submit(order)
    both = 0
    for _ in range(seconds):
        w.tick()
        both += all(w.ship.sails[s].state.value in standing for s in ("main.lateen", "main.treou"))
    kinds = ("evolution.started", "evolution.waiting", "sail.taken_in", "sail.set", "work.belayed")
    return [
        (e.tick - t0, e.kind, e.text)
        for e in w.log.all()[n0:]
        if e.kind in kinds and ("mainsail" in e.text or "treou" in e.text)
    ], both


@pytest.mark.parametrize("path", [GUARD, HER])
def test_set_the_treou_takes_her_great_lateen_in_first_and_she_never_stands_under_both(path):
    """The lead's nudge 90, item 1, on her files (the engine's served step proved it on the
    tartane probe): under plain sail, `set the treou` takes the great lateen in first, brailed
    up aloft, or countermands its setting where her watch is still setting it, and sets the
    tréou flying; `set the mainsail` then takes the tréou in first, sent down on deck with its
    yard, and sets the great lateen. She never stands under both. Her bouffette, bent to the same
    yard, stands apart from the tréou as the great lateen does (`tests/test_yard_level.py`)."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    w = make_world(7, path, scenario)
    w.submit("set plain sail")
    w.run(600)
    treou, back = TREOU_ORDER[path]
    lines, both = _her_two_sails(w, "set the treou", 400)
    assert (lines, both) == (treou, 0)
    sails = w.ship.sails
    assert sails["main.treou"].state is SailState.SET
    assert sails["main.lateen"].state in (SailState.IN_THE_GEAR, SailState.FURLED)
    lines, both = _her_two_sails(w, "set the mainsail", 400)
    assert both == 0
    assert [t for t, kind, _ in lines if kind in ("sail.taken_in", "sail.set")] == back
    assert lines[1] == (
        1,
        "evolution.waiting",
        "The treou taken in first, for the mainsail does not stand with it on her mast; the "
        "mainsail is set when it is in.",
    )
    assert lines[2][2] == "Took in the treou; sent down on deck with its yard."
    assert (sails["main.lateen"].state, sails["main.treou"].state) == (
        SailState.SET,
        SailState.FURLED,
    )


# Truth 7-685 by day (the lead's nudge 123, item 2), seed 7, by the wind under plain sail, hove
# to: in 10 to 20 knots she lies within truth 12's band, under 1.6 kn; in 25 and 30 knots in a
# band of her own, declared here and in her design (T-5): steady 45 to 65 degrees off, hove to and
# never aback as truth 12's, her speed at +300 s and every second of the ten minutes after within
# a tenth either way of the measure, her greatest in those ten minutes (`HOVE_TO_OWN_KN`). Old:
# 15 knots alone, within truth 12's band.
HOVE_TO_WINDS = (10.0, 15.0, 20.0, 25.0, 30.0)
HOVE_TO_OWN_KN = {
    (HER, 25.0): 1.87,
    (HER, 30.0): 2.18,
    (GUARD, 25.0): 1.83,
    (GUARD, 30.0): 2.21,
}


@pytest.mark.parametrize("wind_kn", HOVE_TO_WINDS, ids=lambda kn: f"{kn:.0f}-kn")
@pytest.mark.parametrize(
    "path, heading, tack",
    [(HER, 292.5, "starboard"), (GUARD, 67.5, "larboard")],
    ids=["trader-starboard", "guarda-costa-larboard"],
)
def test_truth_7_685_hove_to_she_lies_within_truth_12s_band(path, heading, tack, wind_kn):
    """T-5 (Tar-D §13; the cutter's heave-to, §5.3), since A5 made her topsail a topsail: under
    plain sail by the wind, `heave to` lays her topsail to the mast and she lies within truth
    12's band in 10 to 20 kn, under 1.6 kn within five minutes and for ten more 45 to 65 degrees
    off, her heading steady within 15 degrees either way, hove to and never aback; in 25 and 30 kn
    in her own band (`HOVE_TO_OWN_KN`, the lead's nudge 123). Measured (seed 7), her speed at
    +300 s and her head off the wind over the ten minutes after:
    - the trader on her starboard tack: 0.79 kn at 59.7 to 60.0 degrees in 10 kn, 1.14 at 60.0
      to 60.1 in 15, 1.51 at 59.8 to 59.9 in 20, 1.86 at 60.0 to 60.1 in 25 and 2.18 at 60.1 in 30;
    - the guarda-costa on her larboard: 0.78 at 59.9 to 60.2, 1.15 at 59.6, 1.49 at 60.0, 1.82 at
      60.0 and 2.21 at 60.4 to 60.5.
    Old: 15 kn alone (her report §26)."""
    from tests.test_known_truths import events, knots, make, off_wind, run, settle

    w = make(path, heading, wind_kn, 5.0, seed=7)
    settle(
        w,
        ["call all hands", "set plain sail", f"brace sharp up on the {tack} tack"],
        sail_wait=1800,
        ticks=600,
    )
    start = w.clock.tick
    w.submit("heave to")
    run(w, 300)
    at_300 = knots(w)
    offs, speeds = [], []
    for _ in range(600):
        w.tick()
        offs.append(off_wind(w))
        speeds.append(knots(w))
    own = HOVE_TO_OWN_KN.get((path, wind_kn))
    if own is None:
        assert at_300 < 1.6 and max(speeds) < 1.6, (at_300, max(speeds))
    else:
        assert all(abs(k - own) <= own / 10 for k in (at_300, *speeds)), (at_300, max(speeds))
    assert all(45.0 <= o <= 65.0 for o in offs), (min(offs), max(offs))
    assert max(offs) - min(offs) <= 30.0
    assert events(w, "ship.hove_to", after=start)
    assert events(w, "ship.aback", after=start) == []


# Truth 7-683's times, seed 7, by the wind on the starboard tack under plain sail: the seconds
# from the order to "Tacked" or "Wore ship", accepted as what she does and pinned a sixth either
# way about the measure (JUDGEMENT, the lead's nudge 108, item 2: passing both yards round their
# masts with a small company is slow work; she may stand on upon the bad hand instead, 7-684).
# Of each, the turn (to her head yards swung in stays, to the wind aft in wearing), the shifting
# (the trader's yards one after the other, the main first, the guarda-costa's together) and, the
# guarda-costa's, her way gathered and her course steadied on after it (her report §23):
# the trader tack 94 + 507, wear 50 + 497, put about in 25 kn 36 + 600; the guarda-costa tack
# 94 + 269, wear 50 + 262 + 130, put about 36 + 311 + 176
TACK_AND_WEAR_S = {
    (HER, "tack ship"): 601,
    (HER, "wear ship"): 547,
    (HER, "put her about"): 636,
    (GUARD, "tack ship"): 363,
    (GUARD, "wear ship"): 442,
    (GUARD, "put her about"): 523,
}


@pytest.mark.parametrize(
    "path, order, wind_kn, done",
    [(HER, "tack ship", 15.0, "ship.tacked"), (HER, "wear ship", 15.0, "ship.wore"),
     (HER, "put her about", 25.0, "ship.wore"), (GUARD, "tack ship", 15.0, "ship.tacked"),
     (GUARD, "wear ship", 15.0, "ship.wore"), (GUARD, "put her about", 25.0, "ship.wore")],
    ids=["tack", "wear", "put-her-about-in-25", "guarda-costa-tack", "guarda-costa-wear",
         "guarda-costa-put-her-about-in-25"],
)  # fmt: skip
def test_truth_7_683_she_tacks_and_wears_her_lateens_shifted_and_over_22_knots_she_wears(
    path, order, wind_kn, done
):
    """T-3 (Tar-D §13; the owner's answer to question 3; Lescallier p. 378; Forfait p. 119): by
    the wind on the starboard tack under plain sail, `tack ship` tacks her and `wear ship` wears
    her, and by her practice each of her lateens is shifted round its mast to the new lee side,
    so that after it neither lies against its mast; `put her about` over 22 knots wears her, the
    road that chooses (with "and leave the lateens" each lies on the bad hand: 7-684). Her times
    are pinned in bands, a sixth either way about the measure (`TACK_AND_WEAR_S`; JUDGEMENT, the
    lead's nudge 108; old: measured, not asserted, and the guarda-costa not run): the trader
    tacks in 601 s and wears in 547 in 15 kn, and puts about by wearing in 636 s in 25; the
    guarda-costa, her thirty-four, tacks in 363 s, wears in 442 and puts about in 523."""
    from tests.test_known_truths import make, settle

    w = make(path, 292.5, wind_kn, 5.0, seed=7)
    settle(
        w,
        ["call all hands", "set plain sail", "brace sharp up on the starboard tack"],
        sail_wait=1800,
        ticks=600,
    )
    start = w.clock.tick
    w.submit(order)
    w.run(900)
    ends = [e for e in w.log if e.tick >= start and e.kind in ("ship.tacked", "ship.wore")]
    assert [e.kind for e in ends] == [done]
    measured = TACK_AND_WEAR_S[(path, order)]
    assert abs((ends[0].tick - start) - measured) <= measured / 6, ends[0].tick - start
    assert not [e for e in w.log if e.tick >= start and e.kind == "evolution.failed"]
    assert w.ship.dyn.tack == "larboard"
    sails = w.ship.sails
    assert (sails["main.lateen"].lug_side, sails["mizzen.lateen"].lug_side) == (
        "starboard",
        "starboard",
    )  # to leeward of their masts, the new lee


def test_truth_7_684_on_the_bad_hand_her_great_lateen_draws_less_and_shifting_it_mends_it():
    """T-4 (Tar-D §13; Stratico, BISDOSSO; the lug's rule, ruled): by the wind in 15 kn on the
    starboard tack, `tack ship and leave the lateens` tacks her with her lateens left on their
    masts, on the windward side, the bad hand. Untrimmed, she makes 4.09 kn there at 67.5
    degrees off. `shift the mainsail` passes the great lateen round its mast to leeward in 564 s
    and, fifteen minutes from the order, she makes 4.28 kn: on the bad hand 4.4% less, near the
    figure her design's probe gave at the lug's two-thirds. Measured, not asserted: trimmed every
    two minutes on the bad hand (`trim sails`), she is never taken aback, and holds her course at
    4.14 kn, her topsail yard left at 64 degrees. Measured on the merge of the engine's part (its
    bad hand's trim, T-sh, and the owner's B-1, her boat starting aboard; with a copy starting
    her in tow, 4.03 and 4.22 kn). Old: 3.96 and 4.19 kn (5.5% less), and trimmed 3.57 kn,
    the trim bracing her topsail yard in from 64 degrees to 56 (the lead's nudge 108, item 2;
    before its mend: taken aback four times in fifteen minutes on 2dda766, and across the
    wind)."""
    from tests.test_known_truths import knots, make, off_wind, run, settle

    w = make(HER, 292.5, 15.0, 5.0, seed=7)
    settle(
        w,
        ["call all hands", "set plain sail", "brace sharp up on the starboard tack"],
        sail_wait=1800,
        ticks=600,
    )
    start = w.clock.tick
    w.submit("tack ship and leave the lateens")
    run(w, 900)
    tacked = [e.text for e in w.log if e.tick >= start and e.kind == "ship.tacked"]
    assert len(tacked) == 1 and tacked[0].endswith("the lateens on their masts.")
    great = w.ship.sails["main.lateen"]
    assert (w.ship.dyn.tack, great.lug_side) == ("larboard", "larboard")  # to windward
    bad = knots(w)
    assert off_wind(w) == pytest.approx(67.5, abs=1.0)
    start = w.clock.tick
    w.submit("shift the mainsail")
    run(w, 900)
    shifted = [
        (e.tick - start, e.text) for e in w.log if e.tick >= start and e.kind == "sail.dipped"
    ]
    assert [text for _, text in shifted] == [
        "Shifted the mainsail; it stands to leeward of the mast."
    ]
    assert great.lug_side == "starboard" and great.state is SailState.SET
    assert knots(w) > 1.04 * bad


LIE_TO = 'standing order "lie to": when the true wind exceeds 10 knots then heave to'
FILL = 'standing order "fill": when the true wind is below 8 knots then fill away'


# Truth 7-689, seed 7, by the wind on the starboard tack under plain sail, the wind shifted 8
# points through her bow at a stroke: within 120 s, her great yard's and her mainmast's greatest
# loads over their ratings, pinned a tenth either way about the measure (the lead's nudge 108,
# item 4), and the strain model's warnings for the great yard ("Main yard ..."), in turn: at 35
# knots, paid off onto the bad hand, it is warned again at 48 s. Old: the design's JUDGEMENT,
# under 0.5, about 1 and about 1.4 for the yard in 15, 28 and 35 knots.
# In 22 knots she is settled kept full (`TAKEN_ABACK_KEPT_FULL`; the lead's nudge 121, item 3):
# on the scenario's compass course the settle's trims, made while she swings with her sail going
# up, leave her sheets flat in 22 knots alone (her great lateen at 8 degrees, where it trims to 28
# in 15, 28 and 35), a state no seaman's order puts her in. Kept full she lies 83.4 degrees off
# at 7.07 kn, and is aback at 10 s. Old: on the course, 0.71 and 0.25, aback at 19 s.
TAKEN_ABACK = {
    15.0: (0.40, 0.14, []),
    22.0: (0.96, 0.33, []),
    28.0: (1.34, 0.45, ["working under the press of sail, the mainsail aback against the mast"]),
    35.0: (
        2.00,
        0.67,
        [
            "bending like a whip, the mainsail aback against the mast",
            "working under the press of sail, the mainsail lying on the mast",
        ],
    ),
}
TAKEN_ABACK_KEPT_FULL = {22.0}


@pytest.mark.parametrize("wind_kn", sorted(TAKEN_ABACK), ids=lambda kn: f"{kn:.0f}-kn")
def test_truth_7_689_taken_aback_her_great_yard_strains_by_the_wind_and_nothing_carries_away(
    wind_kn,
):
    """T-9 (Tar-D §13; Forfait pp. 119-120; Fincham p. 59; the owner's decision of 2026-11-18):
    taken aback, the wind come round 8 points through her bow onto her great lateen's side, she
    loses her way ("Taken aback: ...") and her great yard is pressed on its mast by the wind's
    strength: 0.40, 0.96, 1.34 and 2.00 of its rating in 15, 22, 28 and 35 knots, her mainmast
    0.14 to 0.67; the strain model warns "working" at 28 and "bending like a whip" at 35 (and,
    paid off onto the bad hand, "working ... lying on the mast"), and nothing carries away in
    120 s. In 22 knots she is settled kept full, the others on the scenario's course (the lead's
    nudge 121; old: 0.71 in 22, on the course with her sheets flat). The peak is in her first
    second aback, her way still on her:
    at 35 knots the yard is over 1.5 of its rating for 10 s, where the model gives it a 0.7%
    chance of carrying away, and held aback ten minutes it stands at 1.11 (her report §23)."""
    from freesail.physics.strain import strain_state
    from tests.test_known_truths import make, settle
    from tests.test_lateen_whole import _shift_the_wind

    orders = ["call all hands", "set plain sail", "brace sharp up on the starboard tack"]
    if wind_kn in TAKEN_ABACK_KEPT_FULL:
        orders.append("keep her full")
    w = make(HER, 292.5, wind_kn, 5.0, seed=7)
    settle(w, orders, sail_wait=1800, ticks=600)
    ship = w.ship
    great = ship.sails["main.lateen"]
    yard, mast = ship.yard_of(great), ship.mast_of(great)
    gone = list(strain_state(ship).carried_away)
    start = w.clock.tick
    _shift_the_wind(w, -8.0)
    on_yard = on_mast = 0.0
    for _ in range(120):
        w.tick()
        on_yard = max(on_yard, yard.load_kn / yard.rating_kn)
        on_mast = max(on_mast, mast.load_kn / mast.rating_kn)
    want_yard, want_mast, warned = TAKEN_ABACK[wind_kn]
    assert abs(on_yard - want_yard) <= want_yard / 10, on_yard
    assert abs(on_mast - want_mast) <= want_mast / 10, on_mast
    said = [
        e.text
        for e in w.log
        if e.tick >= start and e.kind == "strain.warning" and e.text.startswith("Main yard")
    ]
    assert len(said) == len(warned), said
    assert all(words in text for words, text in zip(warned, said, strict=True)), said
    assert [e.kind for e in w.log if e.tick >= start and e.kind == "ship.aback"] == ["ship.aback"]
    assert strain_state(ship).carried_away == gone
    assert not [sl.id for sl in ship.sails.values() if sl.wrecked]


# T-9's tack in 22 knots (the lead's nudge 121, item 1), seed 7, settled kept full on the
# starboard tack under plain sail, then `tack ship`: the three greatest loads over their ratings,
# of every part, from the order to 120 s after "Tacked", pinned a tenth either way about the
# measure. The great yard's is a second's, as her head passes through the wind's eye before "let
# go and haul" (29 s); her topsail's cloth is at the same moment (31 s), her mizen yard's as its
# lateen is shifted (177 s).
# her great yard 0.73 -> 0.61, her mizen yard 0.52 -> 0.51 (X-9, docs/dev/TuningNotes.md)
OWN_TACK_22 = {"main.lateen_yard": 0.61, "main.topsail": 0.55, "mizzen.lateen_yard": 0.51}


def test_truth_7_689_her_own_tack_in_22_knots_kept_full_and_by_strains_no_part_to_its_rating():
    """T-9's clause (Tar-D §13; the lead's nudge 121, item 1): kept full and by in 22 knots, as
    her seamen keep her (`keep her full`, the primer's chapter 2), `tack ship` is taken and tacks
    her, and no part comes to its rating: nothing is warned and nothing carries away. Measured
    (seed 7): she lies 64.6 degrees off at 6.08 kn, is tacked in 677 s, and the greatest loads
    over their ratings are her great yard's 0.61, her topsail's cloth 0.55 and her mizen yard's
    0.51 (`OWN_TACK_22`); before her sheets were trimmed for her own rig (X-9), 71.7 degrees at
    6.79 kn, 680 s and 0.755, 0.56 and 0.52. Old: "her own tack in 22 knots strains nothing",
    JUDGEMENT, unwritten while `tack ship` refused her on the scenario's compass course (her
    report §23.4, corrected in §25.1)."""
    from freesail.physics.strain import strain_state
    from tests.test_known_truths import make, settle

    w = make(HER, 292.5, 22.0, 5.0, seed=7)
    orders = ["call all hands", "set plain sail", "brace sharp up on the starboard tack"]
    settle(w, [*orders, "keep her full"], sail_wait=1800, ticks=600)
    ship = w.ship
    gone = list(strain_state(ship).carried_away)
    start = w.clock.tick
    w.submit("tack ship")
    peak: dict[str, float] = {}
    tacked = None
    for i in range(1200):
        w.tick()
        for part in ship.parts.values():
            if part.load_kn > 0.0 and not part.wrecked:
                peak[part.id] = max(peak.get(part.id, 0.0), part.strain_ratio)
        if tacked is None and any(e.kind == "ship.tacked" for e in w.log if e.tick >= start):
            tacked = i
        if tacked is not None and i >= tacked + 120:
            break
    ev = [e for e in w.log if e.tick >= start]
    ends = ("ship.tacked", "ship.wore", "evolution.failed")
    assert [e.kind for e in ev if e.kind in ends] == ["ship.tacked"]
    assert not [e.text for e in ev if "not carried out" in e.text]
    assert ship.dyn.tack == "larboard"
    greatest = sorted(peak, key=peak.__getitem__, reverse=True)
    assert peak[greatest[0]] < 1.0, (greatest[0], peak[greatest[0]])
    assert greatest[:3] == list(OWN_TACK_22), [(k, round(peak[k], 3)) for k in greatest[:4]]
    for part_id, want in OWN_TACK_22.items():
        assert abs(peak[part_id] - want) <= want / 10, (part_id, peak[part_id])
    assert not [e.text for e in ev if e.kind == "strain.warning"]
    assert strain_state(ship).carried_away == gone


def test_truth_7_695_by_night_her_watch_heaves_to_and_fills_away_all_hands_called_if_too_few():
    """The lead's nudge 38, question 4: her watch by night, measured now that package 119 is
    merged, as truth 7-704 is the merchant brig's. The number is 7-695, from the spare: 7-681 to
    7-689 are T-1 to T-9's, each written or waiting. The trader off the Lizard by night
    (tests/test_hands.py's trader at seed 7, 02:00). Her ten: the master and the mate head the
    larboard and the starboard watch; six able seamen and the boy are in the watches; the cook is
    an idler. With her stations four and three (the lead's nudge 41, point 3), the bill draws three
    able seamen and the boy to the starboard, and three able seamen to the larboard: her design's
    §6.1, watches of three seamen, four with the boy. (Filed three and four before, it drew four
    able seamen to the starboard, and two and the boy to the larboard: the same counts.)

    Heaving to and filling away want twelve by their files; the company's clamp gives her eight,
    and as manoeuvres they take no post. Each calls all hands where the watch on deck is under
    half of that (`too_few: all hands`, package 119):
    - the larboard's three are too few. By the player's order and by a standing order (to lie
      to over ten knots; to fill away under eight, the wind falling to six), all hands are called
      once for each. She is hove to (in 76 s, before the watch below is up, so "All hands on
      deck." is not said) and filled away (in 181 s, the watch below up at 90 s), and the hands
      are piped down with the larboard watch on deck;
    - the starboard's four are half of eight, not too few. The watch begins each itself, short,
      four of eight, and nobody is called or piped down.
    Nothing waits and nothing fails on either watch.

    Her file gives no `hands:` of her own. The bilander's six (0dbd4fc, taken out at b4e814c),
    measured on this tree, make either watch begin both short and call no one: they are not put
    back. Recorded, not asserted (the lead's nudge 119, on the engine's cast for a whole-lateen
    hull): 900 s after filling away, with every sail set, she is under way in all four roads, on
    her course 67.5 degrees off in three, at 4.06 and 3.67 kn by order and 1.72 by the standing
    order on the starboard watch's, and 59.9 degrees off at 1.22 kn on the larboard's in six
    knots (old, before the cast: in one road, the others 38 to 42 degrees off with sternway; her
    report §19.2)."""
    from freesail import units
    from freesail.crew.bill import Watch
    from tests.test_hands import asked, trader_at

    assert not (load_spec(HER).hands or {})
    for watch, on_deck in ((Watch.STARBOARD, 4), (Watch.LARBOARD, 3)):
        too_few = watch is Watch.LARBOARD
        for eid in ("heave_to", "fill_away"):
            w, crew, runner = trader_at(HER, 2, watch)
            assert len([s for s in crew.sailors if s.watch is watch]) == on_deck
            if eid == "fill_away":
                w.ship.extra["hove_to"] = {"tack": "starboard", "backed": ["main"]}
            inst = asked(w, eid, None)
            assert runner._take_hands(w.ship, inst, crew), (watch, eid, inst.wait_line)
            assert inst.wait_line == "" and inst.all_hands is too_few, (watch, eid)
            if not too_few:
                got = inst.assignment
                assert (got.got, got.wanted, got.outcome) == (4, 8, "short"), (watch, eid)
        # the two roads, in the world: the player's orders and standing orders
        for given in ("heave to", LIE_TO):
            road = (watch, given)
            w, crew, _runner = trader_at(HER, 2, watch)
            # her plain sail set and trimmed by the game's own orders, all hands up, and piped
            # down to her watch: by the wind on the starboard tack, SSW 68 degrees off a westerly
            # (old: set by hand on 215, 55 off, nearer than she lies; since A5 her topsail is a
            # topsail, and set by hand its yard stands square and aback, she makes sternway and
            # will not lie to)
            w.ship.dyn.heading = units.deg_to_rad(202.0)
            w.ship.dyn.speed = units.knots_to_ms(5.0)
            for order in ("call all hands", "set plain sail", "steer 202"):
                w.submit(order)
            w.run(600)
            w.submit("trim sails")
            w.run(300)
            w.submit("pipe down")
            w.run(300)
            assert crew.watch_on_deck is watch and not crew.all_hands_called, road
            t0 = w.clock.tick
            w.submit(given)
            w.run(600)
            ev = [e for e in w.log if e.tick >= t0]
            if given != "heave to":
                assert [e.text for e in ev if e.text.startswith("By standing order")] == [
                    "By standing order 'lie to': heaving to."
                ], road
            called = [e.text for e in ev if e.kind == "crew.all_hands"]
            assert called == (["All hands! (to heave to)"] if too_few else []), road
            # the watch below up before she is hove to (old: hove to before it, 76 s)
            up = [e.kind for e in ev if e.kind == "crew.all_hands_up"]
            assert up == (["crew.all_hands_up"] if too_few else []), road
            assert not [e for e in ev if e.kind in ("evolution.waiting", "evolution.failed")]
            hove = [e.tick for e in ev if e.kind == "ship.hove_to"]
            piped = [e for e in ev if e.kind == "crew.piped_down"]
            assert len(hove) == 1 and "hove_to" in w.ship.extra, road
            if too_few:
                assert [e.text for e in piped] == [
                    f"Piped down; the {watch.value} watch has the deck."
                ], road
                assert piped[0].tick >= hove[0], road
            else:
                assert not piped, road
            assert crew.watch_on_deck is watch and not crew.all_hands_called, road
            # and filled away again
            t1 = w.clock.tick
            if given == "heave to":
                w.submit("fill away")
            else:
                w.submit(FILL)
                w.wind.speed = w.wind.base_speed = units.knots_to_ms(6.0)  # the wind falls
            w.run(900)
            ev = [e for e in w.log if e.tick >= t1]
            if given != "heave to":
                assert [e.text for e in ev if e.text.startswith("By standing order")] == [
                    "By standing order 'fill': filling away."
                ], road
            called = [e.text for e in ev if e.kind == "crew.all_hands"]
            assert called == (["All hands! (to fill away)"] if too_few else []), road
            # filled away before the watch below is up (old: after it, at 181 s)
            assert not [e for e in ev if e.kind == "crew.all_hands_up"], road
            assert not [e for e in ev if e.kind in ("evolution.waiting", "evolution.failed")]
            filled = [e.tick for e in ev if e.kind == "ship.filled_away"]
            piped = [e for e in ev if e.kind == "crew.piped_down"]
            assert len(filled) == 1 and "hove_to" not in w.ship.extra, road
            if too_few:
                assert [e.text for e in piped] == [
                    f"Piped down; the {watch.value} watch has the deck."
                ], road
                assert piped[0].tick >= filled[0], road
            else:
                assert not piped, road
            assert crew.watch_on_deck is watch and not crew.all_hands_called, road


# Truth 7-687 (T-7; the lead's nudges 108 and 113, built in the engine's b830cb46): her great
# lateen's set is all hands' work where the watch on deck cannot man the whole party it asks.
# Measured on the engine's own road (`tests/test_lateen_whole.py`'s whole-party test; seed 7,
# tests/test_hands.py's trader off the Lizard), each watch by night and by day:
# - the trader's watch of three to five calls all hands, the mainsail set in 56 to 60 s, and is
#   piped down after;
# - the guarda-costa's of fourteen to eighteen sets it by itself in 47 to 48 s, no one called.
GREAT_SAIL_SET_S = {HER: (56, 60), GUARD: (47, 48)}


@pytest.mark.parametrize("hour", [2, 14], ids=["by-night", "by-day"])
@pytest.mark.parametrize("watch", ["starboard", "larboard"])
@pytest.mark.parametrize("path", [HER, GUARD], ids=["trader", "guarda-costa"])
def test_truth_7_687_her_watch_calls_all_hands_for_her_great_sail_where_too_few(path, watch, hour):
    """T-7: a watch of hers calls all hands for her great sail where it cannot man its whole
    party, and pipes them down after; a watch that can sets it by itself (`GREAT_SAIL_SET_S`)."""
    from freesail.crew.bill import Watch
    from tests.test_hands import trader_at

    w, crew, _ = trader_at(path, hour, Watch(watch))
    for order in ("call all hands", "set plain sail"):
        w.submit(order)
    w.run(600)
    w.submit("take in the mainsail")
    w.run(300)
    w.submit("pipe down")
    w.run(300)
    assert crew.watch_on_deck is Watch(watch) and not crew.all_hands_called
    n0, t0 = len(w.log.all()), w.clock.tick
    assert w.submit("set the mainsail").kind == "order.accepted"
    set_at = None
    for _ in range(200):
        w.tick()
        if set_at is None and w.ship.sails["main.lateen"].state is SailState.SET:
            set_at = w.clock.tick - t0
    least, most = GREAT_SAIL_SET_S[path]
    assert set_at is not None and least - 5 <= set_at <= most + 5, set_at
    kinds = ("crew.all_hands", "crew.piped_down", "evolution.short_handed")
    said = [e.text for e in w.log.all()[n0:] if e.kind in kinds]
    if path == HER:
        assert said == [
            "All hands! (to set the mainsail)",
            f"Piped down; the {watch} watch has the deck.",
        ]
    else:
        assert said == []
    assert crew.watch_on_deck is Watch(watch) and not crew.all_hands_called


# -- With the engine's steps on the package's branch (8a27d9b1): her keys, her re-cut, and the
# -- lead's nudges 43 and 44 ------------------------------------------------------------------


def test_one_in_her_towed_boat_hauled_alongside_is_in_the_boat_at_the_side():
    """The lead's nudge 44, point 1, with her file (A4): a person in a towed boat while she is
    hauled up alongside is in the boat at the side, as one in a boat hoisting out is
    (`world/movement.py`, `_in_the_boat_at_the_side`, `dealings.OUT_PHASES`): her captain, going
    ashore off Groix, may belay her and is on deck again. Old (hoisting out alone): "You are in
    the boat; you must be aboard and on deck to give an order of the deck." Her boat starts
    aboard (the owner's B-1), so she is veered astern first, by her watch of six in 549 s; old,
    her file towed her from the start."""
    from tests.test_ports import GROIX_ROAD, at_anchor_in

    w = at_anchor_in(GROIX_ROAD, ship=HER, chart="atlantic-east")
    assert w.submit("veer the boat astern").kind == "order.accepted"
    w.run(600)
    assert w.readings.words("boat") == "the boat towing astern on her painter"
    assert w.submit("go ashore").kind == "order.accepted"
    w.tick()
    captain = w.people.captain
    assert (w.dealings.boat.phase, captain.where) == ("hauling alongside", "boat")
    e = w.submit("belay that")
    assert e.kind == "work.belayed", e.text
    w.run(120)
    assert captain.aboard and captain.where in ("deck", "quarterdeck"), captain.where


def test_clearing_for_action_gives_no_time_to_her_boat_towing_astern(tmp_path):
    """The lead's nudge 44, point 3 (`evolutions/action_scripts.py`, `_boats_all_astern`): her
    one boat towing astern, clearing for action has no boat to secure and the boats' share of
    her clearing time is none: a copy of her file that starts her in tow (`towed: true`, which a
    file may still say, the owner's B-1) is clear 282 s after the order and at quarters at 387 s.
    Her file as committed starts her aboard (B-1). Started at 4 kn with no sail set, she has
    lost her way and makes 0.64 kn sternway when her boats' share comes, so clearing leaves her
    boat on the booms, "the ship making sternway" (the owner's B-8: no hoist out with sternway):
    clear at 351 s and at quarters at 456 s. Its line says where the boat is and never that she
    was got out. Moved, old beside new: old, her file towed her (282 and 387 s) and the copy had
    her on deck ("The boat griped fast on the booms; the ship is clear", 351 and 456 s). Old
    words of this docstring, mended at the reader's word on 9135d066: "at 4 kn clearing leaves
    her on the booms, too much way to hoist her out", which is B-4's line, not the one
    asserted."""
    from tests.test_known_truths import make

    doc = (ROOT / HER).read_text(encoding="utf-8")
    anchor = "  file: data/ships/boat-yawl-16.yaml\n"
    assert doc.count(anchor) == 1 and "towed:" not in doc
    towed = tmp_path / "tartane-boat-towed.yaml"
    towed.write_text(doc.replace(anchor, anchor + "  towed: true\n"), encoding="utf-8")
    said = {}
    for path in (HER, str(towed)):
        w = make(path, 292.0, 12.0, 4.0, seed=7)
        w.submit("call all hands")
        w.run(120)
        t0 = w.clock.tick
        w.submit("clear for action")
        w.run(600)
        said[path] = [
            (e.tick - t0, e.text[:52])
            for e in w.log
            if e.tick >= t0
            and e.kind in ("evolution.step", "ship.cleared")
            and "clear" in e.text.lower()
        ]
    assert said[str(towed)] == [
        (282, "The boat towing astern on her painter; the ship is c"),
        (387, "Cleared for action and beat to quarters. Quarters: n"),
    ]
    assert said[HER] == [
        (351, "The boat left griped on the booms, the ship making s"),
        (456, "Cleared for action and beat to quarters. Quarters: n"),
    ]


def test_her_heave_to_asks_what_she_carries_and_hove_to_under_plain_sail_she_lies_to():
    """The lead's nudge 43 (A1a's `HeaveToScript.check`, read by what she carries): with her
    great lateen and mizen set and her topsail and jib furled, `heave to` is refused in the
    words "No head sail is set to haul to windward, nor a topsail to lay aback", and, as she lies
    going astern, with what lets her bear away (`scripts.scud_instead`; before nudge 306 the
    refusal ended at "aback."). Under plain sail, by the wind on the starboard tack in 15 kn, she
    heaves to with her topsail to the mast and lies to inside truth 12's band, 60 degrees off at
    0.8 kn after fifteen minutes.
    Measured, not asserted: with her topsail and lateens set and her jib furled she does not
    lie to ("she would not lie to ..."), falling off to the quarter with sternway."""
    from tests.test_known_truths import make, off_wind, settle

    w = make(HER, 292.5, 15.0, 5.0, seed=7)
    settle(w, ["call all hands", "set the mainsail", "set the mizen", "trim sails"], 900, 300)
    assert {s for s, sl in w.ship.sails.items() if sl.is_set} == {"main.lateen", "mizzen.lateen"}
    t0 = w.clock.tick
    w.submit("heave to")
    w.run(60)
    failed = [e.text for e in w.log if e.tick >= t0 and e.kind == "evolution.failed"]
    assert failed == [
        "Could not heave to: No head sail is set to haul to windward, nor a topsail to lay aback; "
        "'take in the mizzen lateen' lets her pay off, then 'scud'."
    ]
    w = make(HER, 292.5, 15.0, 5.0, seed=7)
    settle(
        w,
        ["call all hands", "set plain sail", "brace sharp up on the starboard tack"],
        sail_wait=1800,
        ticks=600,
    )
    t0 = w.clock.tick
    w.submit("heave to")
    w.run(900)
    hove = [e.text for e in w.log if e.tick >= t0 and e.kind == "ship.hove_to"]
    assert hove == ["Hove to on the starboard tack, topsail to the mast, helm a-lee."]
    assert 45.0 <= off_wind(w) <= 65.0
    assert abs(w.ship.dyn.u) < 1.0  # m/s: under two knots either way
