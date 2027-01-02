"""Package 90, the polacre: her two files, `data/ships/polacre.yaml` (the trader *San Antonio*,
sixteen, unarmed by default and the armed trader's six long 6-pounders) and
`data/ships/polacre-of-war.yaml` (the Spanish navy's *Angel de la Guarda*, seventy-one, the San
Josef's fourteen brass guns of 1800 by default and her own ten of 1818 beside them), one hull in
two files, written by `tools/ships/polacre.py` (docs/design/Design-Ship-Polacre.md, Pol-D; her
measuring, docs/design/ships-design/pages-polacre.md, PP; docs/design/Plan-Package90.md §7.1,
§8.2).

Her truths, 7-720 to 7-725 (the plan's table; Pol-D §14's P1 to P6), are written here under their
numbers where they hold on the tree as it stands, each a state: 7-720 (P1, her particulars hold
their sources), 7-722 (P3, hove to within truth 12's band, by truth 12's road and by `heave to`
alone, under her lying-to canvas where the wind wants it), 7-723 (P4, "amener en paquet"), 7-724
(P5) for her wear and her tack, her lateens changed and left, and 7-725 (P6, a pole mast lost is a
whole mast lost). 7-721 (P2, a point nearer the wind than a brig of her size) stays drafted in her
design: it waits on A8, which tunes the lateen row, as the tartane's 7-682 does; her polar is
recorded beside the merchant brig's here, not pinned to a point nearer. 7-724's tack is read by her
build under a fresh breeze, and from one she misses stays and is brought round by the stern (the
engine's tack reading; the lead's nudges 204 and 226).
"""

from __future__ import annotations

import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest
import yaml
from rig_fixtures import area_centroid

from freesail.core.rng import Rng
from freesail.crew import hands
from freesail.crew.model import Watch
from freesail.crew.muster import muster
from freesail.evolutions.registry import load_directory
from freesail.evolutions.scripts import (
    LYING_TO_CANVAS_KN,
    after_gaff_sails,
    head_and_after_yards,
)
from freesail.ship.graph import Ship
from freesail.ship.loader import load_ship, load_spec
from freesail.world import captains
from freesail.world import ships as S
from freesail.world.ships import polar_of

ROOT = Path(__file__).resolve().parents[1]
HER = "data/ships/polacre.yaml"
WAR = "data/ships/polacre-of-war.yaml"
BRIG = "data/ships/merchant-brig.yaml"
FILES = [HER, WAR]
# Her row (Winfield et al. 2023, pp. 1083-1086): eslora and manga, the length and breadth
# Forfait's ratios are taken on
LENGTH, BREADTH = 25.08, 7.52


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """Her module run as the generator runs it (`gen_ships` the running script), into a scratch
    folder: her files and her report."""
    out = tmp_path_factory.mktemp("polacre")
    probe = (
        "import sys\n"
        "sys.path.insert(0, 'tools')\n"
        "import gen_ships\n"
        "from ships import polacre\n"
        "polacre.build(sys.argv[1])\n"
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
    assert sorted(p.name for p in out.iterdir()) == ["polacre-of-war.yaml", "polacre.yaml"]
    for name in ("polacre.yaml", "polacre-of-war.yaml"):
        assert (out / name).read_bytes() == (ROOT / "data" / "ships" / name).read_bytes(), name


@pytest.mark.parametrize("path", FILES)
def test_her_files_load_with_no_warning_every_part_rated(path):
    spec = load_spec(path)
    assert spec.warnings == []
    ship = load_ship(path)
    assert all(sp.rating_kn > 0.0 for sp in spec.spars)
    assert all(ln.rating_kn > 0.0 for ln in ship.lines.values())
    p = polar_of(path)
    assert all(v >= 0.0 for row in p.speeds_kn for v in row)


# Which items of each line of her profile are its heights above her water (`tools/gen_ships.py`'s
# frame): her decks' and her ports' lines are kept by deck, their heights the second item. Her
# wale's two edges (the owner's P-8, 2026-12-12).
HEIGHT_OF = {
    "rail_m": (1,),
    "keel_m": (1,),
    "stem_m": (1,),
    "stern_m": (1,),
    "wales_m": (1, 2),
    "section_m": (0,),
    "head_m": (1,),
    "breadth_line_m": (1,),
    "rabbet_m": (1,),
}


def test_her_two_files_are_one_hull_and_one_rig_the_war_file_floating_higher():
    """Pol-D decision 1: one class in two roles. The owner's P-6 (2026-12-10, "Float her
    lighter"): the polacre of war carries no cargo and floats higher on the same hull, so her
    file is the trader's raised by her rise, 0.28 m: every height of her profile, her decks, her
    sills, her wale's two edges and her stern's knuckle with it; her half-breadths at her own
    water the trader's hull's at that line, never wider, and at her rail the same; her draught
    the less by it; her waterline, her displacement and her lateral plane read at her own water,
    each the less; her rudder's blade cut to her after draught. Every spar and sail is the
    trader's, each sail's centre above her water raised by the rise (to the 0.1 m its figure is
    rounded to), and each spar's rating, read from those centres, never the less. Her groups and
    aliases are the same; the company, the guns and the words differ. Old (her first commit): the
    two hull blocks equal, the war file laden as the trader."""
    trader, war = (yaml.safe_load((ROOT / p).read_text("utf-8")) for p in FILES)
    th, wh = trader["hull"], war["hull"]
    rise = round(wh["deck_height_m"] - th["deck_height_m"], 2)
    assert rise == 0.28
    assert round(th["draught_m"] - wh["draught_m"], 2) == rise
    tp, wp = th.pop("profile"), wh.pop("profile")
    for key, heights in HEIGHT_OF.items():
        for a, b in zip(tp[key], wp[key], strict=True):
            for i, (one, other) in enumerate(zip(a, b, strict=True)):
                if i in heights:
                    assert other == pytest.approx(one + rise, abs=0.005), (key, a, b)
                else:
                    assert other == one, (key, a, b)
    for key in ("decks_m", "ports_m"):
        assert tp[key].keys() == wp[key].keys()
        for deck in tp[key]:
            for a, b in zip(tp[key][deck], wp[key][deck], strict=True):
                assert b[1] == pytest.approx(a[1] + rise, abs=0.005), (key, deck, a, b)
                assert (b[0], b[2:]) == (a[0], a[2:]), (key, deck, a, b)
    for (x, water, rail), (x2, water2, rail2) in zip(tp["breadth_m"], wp["breadth_m"], strict=True):
        assert (x2, rail2) == (x, rail) and water2 <= water, (x, water, water2)
    tk, wk = tp["form"]["stern"].pop("knuckle_z_m"), wp["form"]["stern"].pop("knuckle_z_m")
    assert wk == pytest.approx(tk + rise, abs=0.005)
    rest = set(tp) - {*HEIGHT_OF, "decks_m", "ports_m", "breadth_m"}
    assert {k: tp[k] for k in rest} == {k: wp[k] for k in rest}
    for key in ("length_waterline_m", "displacement_kg", "lateral_area_m2"):
        assert wh.pop(key) < th.pop(key), key
    after = -tp["keel_m"][0][1]  # her draught at the post, the rudder's
    blade = (after - rise) / after
    tr, wr = th.pop("rudder"), wh.pop("rudder")
    for key in ("area_m2", "span_m"):
        assert wr.pop(key) == round(tr.pop(key) * blade, 1), key
    assert wr == tr
    for key in ("draught_m", "deck_height_m"):
        th.pop(key), wh.pop(key)
    assert wh == th  # her beam, GM, balance and hull speed the trader's
    for a, b in zip(trader["spars"], war["spars"], strict=True):
        ra, rb = a.pop("rating_kn"), b.pop("rating_kn")
        assert a == b and rb >= ra, (a["id"], ra, rb)
    for a, b in zip(trader["sails"], war["sails"], strict=True):
        ca, cb = a.pop("centre_height_m"), b.pop("centre_height_m")
        assert a == b and abs(cb - ca - rise) <= 0.1 + 1e-9, (a["id"], ca, cb)
    assert trader["groups"] == war["groups"] and trader["aliases"] == war["aliases"]
    assert (trader["ship"]["name"], war["ship"]["name"]) == ("San Antonio", "Angel de la Guarda")
    assert trader["ship"]["rig"] == war["ship"]["rig"] == "polacre"


# ---------------------------------------------------------------------------
# Truth 7-720 (P1): her particulars hold their sources
# ---------------------------------------------------------------------------


def test_truth_7_720_her_particulars_hold_their_sources():
    """P1 (Pol-D §14): her size is Angel de la Guarda's row (Winfield et al. 2023, pp.
    1083-1086: 25.08 by 7.52 m, 71 men, 2 x 12 and 8 x 8 bronze), her draught and displacement
    Chapman's pinks' (PP §3.2, §3.3: 3.42 m, the block 0.52 on her length, beam and depth to the
    rabbet of 3.09 m in sea of 1.03, and 3% for the keel), her waterline 24.9 m (JUDGEMENT); her
    yards Forfait's in her length (Table IV column 3 and Table 1: PP §5.2) and her masts Forfait's,
    their rakes 18 lignes a pied forward (the fore), 4 degrees aft (the main, JUDGEMENT) and 16
    lignes aft (the mizen); the main 4 1/5 breadths heel to truck (p. 133), its heel 2.0 m under
    the water on the keel's drag; the bowsprit 1.366 breadths whole."""
    spec = load_spec(HER)
    h = spec.hull
    assert (h.length_waterline_m, h.beam_m, h.draught_m) == (24.9, BREADTH, 3.42)
    chapman = 0.52 * LENGTH * BREADTH * 3.09 * 1.03 * 1.03
    assert h.displacement_kg == pytest.approx(chapman * 1000.0, abs=100.0)
    spars = {s.id: s for s in spec.spars}
    for sid, share in (
        ("fore.lateen_yard", 0.915),
        ("mizzen.lateen_yard", 0.466),
        ("main.yard", 0.482),
        ("main.topsail.yard", 0.360),
        ("main.topgallant.yard", 0.230),
        ("mizzen.topsail.yard", 0.240),
    ):
        assert spars[sid].length_m == pytest.approx(share * LENGTH, abs=0.005), sid
    rakes = {m: spars[m].rake_deg for m in ("fore.mast", "main.mast", "mizzen.mast")}
    assert rakes == {
        "fore.mast": round(-math.degrees(math.atan(18 / 144)), 1),
        "main.mast": 4.0,
        "mizzen.mast": round(math.degrees(math.atan(16 / 144)), 1),
    }
    # the main: its heel 2.0 m under the water on the drag at its place, 0.044 L abaft the
    # middle, 4 1/5 breadths to the truck, raked 4 degrees; its height above the datum, 0.42 m
    x_main = -0.044 * LENGTH
    heel = -2.0 + 0.33 / 24.9 * x_main
    truck = heel + 4.2 * BREADTH * math.cos(math.radians(4.0))
    assert spars["main.mast"].height_m == pytest.approx(truck - 0.42, abs=0.01)
    # the bowsprit's whole, its outboard part filed: its heel against the fore mast (her report)
    bowsprit_whole = 1.366 * BREADTH
    assert 0.0 < spars["bowsprit"].length_m < bowsprit_whole
    # her company and her own guns of 1818, the row's
    war = load_spec(WAR)
    assert war.crew.complement == 71
    fit = war.armament.fits["spanish navy 1818"]
    assert Counter(g.pounder for g in fit.guns) == {12: 2, 8: 8}


def test_her_hull_as_drawn_meets_chapmans_figures(built):
    """Her lines by rule (PP §4.1): her drawn hull meets the filed displacement within 1%, her
    waterline at the laden trader's line Chapman's pinks' Cw 0.80 and her midship section to the
    rabbet Chapman's Cm 0.77, each within 0.01; every port triple within 0.05 m of the drawn side
    (her own lines, never the drawing: Build-Ships.md §5.0 principle 8), on both files. The polacre
    of war's own waterline, 0.28 m under the trader's (the owner's P-6), is the finer: Cw 0.777
    there, measured (old: her file the trader's, 0.804 at the trader's line, her own)."""
    _, stderr = built
    for w in ("polacre", "polacre-of-war"):
        (drawn,) = [ln for ln in _report(stderr, f"{w}: the hull as drawn") if "displacement" in ln]
        a, b, pct = re.search(
            r"displacement (\d+) t against the filed (\d+) t \(([-+]\d+)%\)", drawn
        ).groups()
        assert abs(int(a) - int(b)) <= 0.01 * int(b) and abs(int(pct)) <= 1, drawn
        (coeffs,) = _report(stderr, f"{w}: her waterline's Cw")
        own, cm_ = (
            float(x)
            for x in re.search(r"Cw ([0-9.]+) .* Cm to the rabbet ([0-9.]+)", coeffs).groups()
        )
        there = re.search(r"at the laden trader's line, hers there ([0-9.]+)", coeffs)
        cw = own if there is None else float(there.group(1))
        assert abs(cw - 0.80) <= 0.01 and abs(cm_ - 0.77) <= 0.01, coeffs
        if w == "polacre":
            assert there is None, coeffs
        else:
            assert own == pytest.approx(0.777, abs=0.0005) and own < cw, coeffs
        for line in _report(stderr, f"{w}: the hull as drawn"):
            if "ports" in line:
                gaps = [float(x) for x in re.findall(r"[-+]\d\.\d\d", line.split("by", 1)[1])]
                assert gaps and all(abs(x) <= 0.05 for x in gaps), line


def _at(line, x: float, k: int) -> float | None:
    """A line of points' k-th item at x, straight between its points; None outside them."""
    for a, b in zip(line, line[1:], strict=False):
        if a[0] <= x <= b[0]:
            return a[k] + (b[k] - a[k]) * (x - a[0]) / (b[0] - a[0])
    return None


def test_her_wale_on_her_breadth_line_runs_through_none_of_her_ports():
    """The owner's P-8 (2026-12-12, "Yes, all three": the wale as pictured, a judgement by the
    tartane's rule): her wale is the tartane's band at its middle carried by her breadth, 0.30 m
    deep at every station of her breadth line, its lower edge 0.04 m under the line, on both
    files. It runs through none of her ports over each one's width, its sill level across it as
    filed: its top passes 0.02 m under her stern chase ports' sill at x -12.0, its least gap, and
    0.28 m or more under every other port (measured, 2026-12-12). Old: no wale filed, her depth
    unread (the lead's nudge 184)."""
    for path in FILES:
        p = yaml.safe_load((ROOT / path).read_text("utf-8"))["hull"]["profile"]
        line = {x: z for x, z, _hb in p["breadth_line_m"]}
        assert [x for x, _lo, _up in p["wales_m"]] == list(line), path
        for x, lower, upper in p["wales_m"]:
            assert lower == pytest.approx(line[x] - 0.04, abs=1e-9), (path, x)
            assert upper - lower == pytest.approx(0.30, abs=1e-9), (path, x)
        assert p["marks"]["wales_m"] == "judged"
        gaps = {}
        for deck, rows in p["ports_m"].items():
            width, depth = p["port_size_m"][deck]
            for x, sill, _hb in rows:
                for i in range(41):
                    at = x - width / 2.0 + width * i / 40.0
                    lower, upper = _at(p["wales_m"], at, 1), _at(p["wales_m"], at, 2)
                    if lower is None:
                        continue
                    gap = sill - upper if upper <= sill else lower - (sill + depth)
                    gaps[(deck, x)] = min(gap, gaps.get((deck, x), gap))
        assert gaps.pop(("quarterdeck", -12.0)) == pytest.approx(0.02, abs=0.002), path
        assert gaps and min(gaps.values()) >= 0.28, (path, gaps)


# The house's figures her war load is read by (tools/ships/polacre.py, "The polacre of war's
# load line"): a ton of water the tun of 252 wine gallons; a man's provisions 2.0 kg a day
# (JUDGEMENT); the men and their effects Steel's 102 tons for 700 men
# (docs/design/Research-74-2026-10.md §3.5); a gun's carriage a quarter of its piece (JUDGEMENT);
# a barrel of powder 100 lb (`freesail.ship.parts.BARREL_LB`).
WATER_TON_T = 252.0 * 3.785411784 / 1000.0
RATION_T = 2.0 / 1000.0
MAN_T = 102.0 * 2240.0 * 0.45359237 / 1000.0 / 700.0
CARRIAGE = 0.25
LB_T = 0.45359237 / 1000.0


def test_the_polacre_of_war_floats_lighter_her_load_term_by_term(built):
    """The owner's P-6 (2026-12-10, "Float her lighter"): the polacre of war carries no cargo,
    and her load is the laden trader's with the trader's cargo out (her hold, half her burthen)
    and her own stores, men and guns in, each term from the files: her water and her provisions
    over the trader's (each file's stores), her men over the trader's, her default fit's pieces
    with their carriages, and its shot, filled cartridges and barrels of powder. The terms sum to
    her filed displacement, 279.4 t, and her report gives each and her rise: 0.28 m higher on the
    trader's hull, her draught 3.14 m, her deck 0.70 m over her water, her waterline 24.78 m. Old
    (her first commit): the trader's 321.5 t and 3.42 m. Her lee guns' heel, truth 7-190's row,
    moves with it (`tests/test_lee_ports.py`)."""
    _, stderr = built
    trader, war = (yaml.safe_load((ROOT / p).read_text("utf-8")) for p in FILES)
    ts, ws = trader["crew"]["stores"], war["crew"]["stores"]
    tc, wc = trader["crew"]["complement"], war["crew"]["complement"]
    fit = war["armament"]["fits"][war["armament"]["default"]]
    shot_lb = sum(p * n for p, kinds in fit["shot"].items() for n in kinds.values())
    filled_lb = sum(
        n * fit["charges"][kind][p] for kind, ps in fit["cartridges"].items() for p, n in ps.items()
    )
    terms = {
        "the laden trader": trader["hull"]["displacement_kg"] / 1000.0,
        "her cargo out": -trader["hold"]["capacity_tons"],
        "the water": (ws["water_tons"] - ts["water_tons"]) * WATER_TON_T,
        "the provisions": (wc * ws["provisions_days"] - tc * ts["provisions_days"]) * RATION_T,
        "the men": (wc - tc) * MAN_T,
        "the guns": sum(g["weight_cwt"] for g in fit["guns"]) * 50.8023 / 1000.0 * (1 + CARRIAGE),
        "the shot and powder": (shot_lb + filled_lb + fit["powder_barrels"] * 100.0) * LB_T,
    }
    assert sum(terms.values()) == pytest.approx(war["hull"]["displacement_kg"] / 1000.0, abs=0.05)
    assert war["hull"]["displacement_kg"] == 279400.0
    (said,) = _report(stderr, "polacre-of-war: her load, no cargo")
    for name, t in terms.items():
        assert f"{name} {t:+.1f} t;" in said, (name, said)
    assert (
        "279.4 t; she floats 0.28 m higher than the laden trader, her own lines read there: her "
        "draught 3.14 m, her deck 0.70 m over her water, her waterline 24.78 m." in said
    ), said
    assert (war["hull"]["draught_m"], war["hull"]["deck_height_m"]) == (3.14, 0.7)
    assert war["hull"]["length_waterline_m"] == 24.78


# ---------------------------------------------------------------------------
# Her rig: her classing, her lateens, her groups
# ---------------------------------------------------------------------------


def test_her_classing_a_square_pole_main_and_a_mizen_topsail_over_her_lateen():
    """Pol-D §4.4a, §5.1, §14: her main her one mast with yards forward, its course, topsail and
    topgallant read by their levels (A5); her mizen topsail a topsail over her lateen, her after
    yard; no topmast on any mast (Pol-D decision 5: three poles); her lateens whole, dipping, never
    a course and never the after gaff sail the heave-to and the wear read."""
    ship = load_ship(HER)
    levels = {y: ship.yard_level(ship.spars[y]) for y in ship.spars if ship.spars[y].is_yard}
    assert levels == {
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "mizzen.topsail.yard": 1,
    }
    head, after = head_and_after_yards(ship)
    assert [y.id for y in head] == ["main.yard", "main.topsail.yard", "main.topgallant.yard"]
    assert [y.id for y in after] == ["mizzen.topsail.yard"]
    spec = load_spec(HER)
    assert {s.cls for s in spec.spars} == {"mast", "lateen_yard", "yard", "bowsprit"}
    sails = {s.id: s for s in spec.sails}
    for sid in ("fore.lateen", "mizzen.lateen"):
        assert sails[sid].cls == "lateen" and sails[sid].dipping and not sails[sid].cut_at_mast
    assert all(s.cls != "lateen" for s in after_gaff_sails(ship))
    assert ship.groups["courses"] == ["main.course"]


def test_her_lateens_and_her_mizen_topsail_are_cut_as_her_report_says(built):
    """Pol-D §4.3, §4.4, §4.4a: the fore lateen's car stands over the beak about 7 m above the
    water (PP §5.2's check) and under the fore staysail's stay; the mizen topsail's foot stands
    clear above the mizen lateen's slings; the bowsprit's outboard part is its whole less what
    lies between the fore mast and the stem (8.01 m: a departure from the design's 'about 6 m',
    her report)."""
    _, stderr = built
    (fore,) = _report(stderr, "polacre: the fore lateen ")
    car = re.search(r"its car \(([0-9.]+), ([0-9.]+)\)", fore).groups()
    assert 14.0 < float(car[0]) < 16.95 and 6.0 < float(car[1]) < 8.0, fore
    (clear,) = _report(stderr, "polacre: the fore lateen's car")
    under, over = (float(x) for x in re.findall(r"([0-9.]+) m (?:under|over)", clear))
    assert under > 0.0 and over > 0.0, clear
    spars = {s.id: s for s in load_spec(HER).spars}
    assert spars["bowsprit"].length_m == pytest.approx(8.01, abs=0.01)


# Her fore lateen's clew on her rail (the owner's P-9, 2026-12-18), measured: 7.57 m abaft the foot
# of the fore mast, 2.15 m above the trader's water and 2.43 m above the polacre of war's (old,
# P-5: on her deck 7 m abaft, 0.57 m and 0.85 m)
FORE_CLEW_AFT = 7.57
FORE_CLEW_ABOVE_WATER = {"polacre": 2.15, "polacre-of-war": 2.43}


def test_her_fore_lateens_clew_on_her_rail_led_aft_as_far_as_holds_her_sails_area(built):
    """The owner's P-5 (2026-12-10, "Lead it aft now") and P-9 (2026-12-18): Pol-D §4.3's "the
    clew aft", her fore lateen's clew on her rail at its place, as the xebec's clews are, and as
    far aft as holds the area P-5's clew gave it on her deck 7 m abaft the foot of the fore mast
    (JUDGEMENT on the rule): 7.57 m abaft, the sail 141 m² and her plain sail 366 m² as before.
    Old (P-5): on her deck 7 m abaft, 1.6 m under her rail; before it at the foot of the mast,
    the tartane's reading of Forfait, the sail 64 m² and plain sail 289 m². Forfait's figure for
    the Caméléon's sail is context only, never hers. Its clew stands on her rail in both files,
    the rail's height there by her profile's rail line."""
    _, stderr = built
    for w, path in zip(("polacre", "polacre-of-war"), FILES, strict=True):
        (mast,) = _report(stderr, f"{w}: the fore mast at x")
        foot_x = float(re.search(r"at x ([0-9.]+) on the deck", mast).group(1))
        (fore,) = _report(stderr, f"{w}: the fore lateen ")
        clew = re.findall(r"\(([-0-9.]+), ([-0-9.]+)\)", fore.split("above her water", 1)[1])[-1]
        clew_x, clew_z = (float(v) for v in clew)
        assert foot_x - clew_x == pytest.approx(FORE_CLEW_AFT, abs=0.01), fore
        assert clew_z == pytest.approx(FORE_CLEW_ABOVE_WATER[w], abs=0.01), fore
        spec = load_spec(path)
        rail = list(spec.hull.profile.rail_m)
        (x0, z0), (x1, z1) = next(
            (a, b) for a, b in zip(rail, rail[1:], strict=False) if a[0] <= clew_x <= b[0]
        )
        on_rail = z0 + (z1 - z0) * (clew_x - x0) / (x1 - x0)
        assert clew_z == pytest.approx(on_rail, abs=0.01), fore
        sails = {s.id: s for s in spec.sails}
        assert sails["fore.lateen"].area_m2 == 141.0
        (plain,) = _report(stderr, f"{w}: plain sail as filed")
        assert "366 m²" in plain, plain


@pytest.mark.parametrize("path", FILES)
def test_her_sails_stand_where_their_corners_put_them_above_her_own_water(path):
    """Every sail of hers cut by its corners has its centre, fore and aft and above her own
    water, at the centroid of its corners, each within 0.05 m: the corners are above her deck's
    datum, the centre above her water, so the war file's centres stand her rise higher (the
    owner's P-6). Her main staysail's centre was once written from the trader's datum on the war
    file, 6.1 m against its corners' 6.4 (a fault of P-6's first cut, mended at its cause: the
    staysail's cut given the file's deck height). The square sails' centres are their yards'
    (no corners); the lateens' and the main staysail's areas are their corners' within 0.5 m²,
    the headsails' by the cutter's rule's three sides (the tartane's jib's way)."""
    spec = load_spec(path)
    deck = spec.hull.deck_height_m
    cut = [s for s in spec.sails if s.corners_m]
    assert {s.id for s in spec.sails} - {s.id for s in cut} == {
        "main.course",
        "main.topsail",
        "main.topgallant",
        "mizzen.topsail",
    }
    for sail in cut:
        area, cx, cz = area_centroid(sail.corners_m)
        assert sail.x_m == pytest.approx(cx, abs=0.05), sail.id
        assert sail.centre_height_m == pytest.approx(deck + cz, abs=0.05), sail.id
        if sail.id in ("fore.lateen", "mizzen.lateen", "main.staysail"):
            assert sail.area_m2 == pytest.approx(area, abs=0.5), sail.id


def test_her_groups_are_her_designs_and_her_lateens_no_course():
    """Pol-D §4.6: plain sail the jib, the topsails, the course and the two lateens, no
    topgallant; all sail adds the topgallant, the fore staysail, the outer jib and the main
    staysail. Her lateens never in "courses". Her design's "lateens" group is not filed: the
    standing book has no "lateens" family (truth 7-625; `freesail/standing/book.py`), the
    tartane's precedent."""
    ship = load_ship(HER)
    g = ship.groups
    assert g["plain sail"] == [
        "jib",
        "main.topsail",
        "mizzen.topsail",
        "main.course",
        "fore.lateen",
        "mizzen.lateen",
    ]
    assert set(g["all sail"]) == set(g["plain sail"]) | {
        "main.topgallant",
        "fore.staysail",
        "outer_jib",
        "main.staysail",
    }
    assert g["headsails"] == ["fore.staysail", "jib", "outer_jib"]
    assert g["lying-to staysails"] == ["main.staysail"]
    assert "lateens" not in g
    assert ship.aliases["mainsail"] == "main.course"
    assert ship.aliases["foresail"] == "fore.lateen" and ship.aliases["mizen"] == "mizzen.lateen"
    sails = {s.id: s for s in load_spec(HER).sails}
    storm = sails["fore.storm_staysail"]
    assert not storm.bent and storm.in_place_of == "fore.staysail"


# ---------------------------------------------------------------------------
# Truth 7-725 (P6): a pole mast lost is a whole mast lost
# ---------------------------------------------------------------------------


def test_truth_7_725_a_pole_mast_lost_takes_every_yard_and_sail_on_it():
    """P6 (Pol-D §14; Lescallier p. 372): her main is one stick, so carried away it takes every
    yard with it, the course's, the topsail's and the topgallant's, and their sails
    (`Ship.dependents`, which the strain's carrying away marks wrecked: `physics/strain.py`); her
    mizen takes its lateen and its topsail; and no topmast is there to be fidded."""
    ship = Ship(load_spec(HER))

    def lost(mast):
        return {getattr(p, "id", p) for p in ship.dependents(mast)}

    main = lost("main.mast")
    assert {"main.yard", "main.topsail.yard", "main.topgallant.yard"} <= main
    assert {"main.course", "main.topsail", "main.topgallant", "main.staysail"} <= main
    mizen = lost("mizzen.mast")
    assert {"mizzen.lateen_yard", "mizzen.topsail.yard", "mizzen.lateen", "mizzen.topsail"} <= mizen
    fore = lost("fore.mast")
    assert {"fore.lateen_yard", "fore.lateen", "fore.staysail", "jib", "outer_jib"} <= fore
    assert not [s for s in ship.spars.values() if s.cls in ("topmast", "topgallant_mast")]


# ---------------------------------------------------------------------------
# Her companies, her watches, her people
# ---------------------------------------------------------------------------


def test_her_companies_sixteen_and_seventy_one_both_spanish():
    """Pol-D §7: the trader's sixteen, the master and the mate each heading a watch (ruling 11),
    a boatswain, a carpenter (of the carpenter's crew, the engine's trade), a cook, nine seamen
    and two boys; the polacre of war's seventy-one, the San Josef's 49 seamen and 22 soldiers,
    her commander, a second and the pilot the posts. Both from the spanish list (N1)."""
    trader, war = load_spec(HER).crew, load_spec(WAR).crew
    assert (trader.complement, war.complement) == (16, 71)
    assert (trader.names, war.names) == ("spanish", "spanish")
    assert [p.post for p in trader.posts] == ["master", "mate"]
    assert [p.post for p in war.posts] == ["captain", "first lieutenant", "master"]
    assert (sum(trader.stations.values()), sum(war.stations.values())) == (14, 68)
    assert war.stations["marines"] == 22
    assert war.complement - war.stations["marines"] == 49


def test_her_trader_is_watched_six_a_side_seven_with_the_post():
    """Pol-D §7.1: her watches six and six, seven with their posts (the muster splitting each
    station of four two a side; the design's "seven and six" counts the carpenter in a watch,
    which its own table keeps an idler: her report). The polacre of war's 31 and 31 on deck,
    the soldiers among them."""
    for path, a_side in ((HER, 6), (WAR, 31)):
        spec = load_spec(path)
        crew = muster(spec.crew, Rng(7).stream("muster"))
        on_deck = Counter(s.watch for s in crew.sailors)
        assert (on_deck[Watch.STARBOARD], on_deck[Watch.LARBOARD]) == (a_side, a_side), path


def test_every_evolutions_want_against_her_watches_is_listed():
    """Package 116 on her files: every evolution of data/evolutions/ (119), its crew line asked of
    her watch on deck alone, through the muster's own request (`crew.hands`), as the Diana's
    table is. The polacre of war's watch of 31 mans every numbered evolution but the
    sweeps got out (forty-eight hands by the file; her own twelve want thirty-six); the trader's six
    are short for 29, as the merchant brig's five are for 22, and her anchor let go by a watch
    too few calls all hands (`let_go_anchor`'s `too_few: all hands`); all hands' work is 28 by
    the files in both. Old: 115, before package 136's `answer_private_signal` (merged with the
    trunk at 11406063), which wants no hands and is enough on both files; no other count moved
    (measured, 2026-12-18). Old: 116, the trader short for 28 and the polacre of war for none,
    before package 90's `out_sweeps` (forty-eight hands by the file, the ship's own number on a
    ship that carries them: short on both) and `in_sweeps` (no hands: enough on both); no other
    count moved (measured, 2027-01-01). Old: 118, before `secure_from_action` (one hand: enough on
    both); no other count moved (measured, 2027-01-02)."""
    evos = load_directory()
    assert len(evos) == 119
    assert evos["answer_private_signal"].crew == {"hands": 0}
    assert evos["in_sweeps"].crew == {"hands": 0}
    for path, short in ((HER, 29), (WAR, 1)):
        spec = load_spec(path)
        by: dict[str, set] = {}
        for watch in (Watch.STARBOARD, Watch.LARBOARD):
            for name, evo in evos.items():
                crew = muster(spec.crew, Rng(7).stream("muster"))
                deck = [
                    s for s in crew.sailors if s.watch is watch or s.station.value == "quarterdeck"
                ]
                want = hands.CrewRequest.from_mapping(evo.crew)
                aloft = any(st.aloft for st in evo.steps)
                if want.all_hands:
                    said = "all hands"
                elif hands.too_few_on_deck(crew, deck, want, aloft, posts=True):
                    said = "too few"
                else:
                    said = hands.request(crew, deck, "x", want, None, aloft=aloft, posts=True)
                    said = said.outcome
                by.setdefault(said, set()).add(name)
        assert len(by["all hands"]) == 28, path
        assert {"tack", "wear", "change_lateen", "weigh_anchor"} <= by["all hands"]
        assert len(by["short"]) == short, path
        assert "out_sweeps" in by["short"], path
        if path == HER:
            assert "let_go_anchor" in by["short"]
            assert evos["let_go_anchor"].crew["too_few"] == "all hands"


# ---------------------------------------------------------------------------
# Her guns (Pol-D §6; package 81's checklist)
# ---------------------------------------------------------------------------


def _fits(path):
    return load_spec(path).armament.fits


def test_her_fits_the_armed_trader_and_the_navys_two_each_gun_on_its_port():
    """Pol-D §6.1: the trader unarmed by default, the armed trader's six long 6-pounders three a
    side in the waist (James vol. 4 p. 346); the polacre of war's default the San Josef's fourteen
    brass guns of 1800 (James vol. 3 p. 33: two long 24s as bow chasers, two long 18s as stern
    chasers, two 12s and three 4s a side), her own ten of 1818 beside them (one 12 and four 8s a
    side). The corsair's fit is not written: it waits on N2's role and book (her report). Every
    gun on a triple of its deck, the hull pierced seven a side with a bow and a stern chase port
    a side for every fit (package 81's checklist; `tests/test_check_viewer_guns.py` holds the
    viewer's rule over every file)."""
    trader, war = load_spec(HER), load_spec(WAR)
    assert trader.armament.default == "unarmed" and war.armament.default == "spanish navy 1800"
    assert set(_fits(HER)) == {"armed trader"}
    assert set(_fits(WAR)) == {"spanish navy 1800", "spanish navy 1818"}
    assert "corsair" not in _fits(WAR)
    armed = _fits(HER)["armed trader"].guns
    assert Counter((g.pounder, g.place) for g in armed) == {(6, "broadside"): 6}
    navy = _fits(WAR)["spanish navy 1800"].guns
    assert Counter((g.pounder, g.place) for g in navy) == {
        (24, "bow"): 2,
        (18, "stern"): 2,
        (12, "broadside"): 4,
        (4, "broadside"): 6,
    }
    ports = dict(trader.hull.profile.ports_m)
    assert [len(ports["upper"]), len(ports["quarterdeck"])] == [7, 2]
    for path in FILES:
        spec = load_spec(path)
        triples = dict(spec.hull.profile.ports_m)
        for fit in spec.armament.fits.values():
            for g in fit.guns:
                assert any(
                    abs(g.x_m - x) <= 0.01 and abs(g.height_m - sill) <= 0.01
                    for x, sill, _hb in triples[g.deck]
                ), (path, fit.name, g.id)


# ---------------------------------------------------------------------------
# Her rows: her descriptions, ranks and words (Pol-D §9)
# ---------------------------------------------------------------------------


def test_her_descriptions_rows_and_words_rank_her_a_brigs_class():
    """Pol-D §9: 'a polacre' at four miles; the trader 'a polacre, a Mediterranean trader, deep
    laden', a merchant, unarmed; the armed trader, a merchant and a privateer; the polacre of war,
    a King's ship and a cruiser, the navy's fit of 1800; each ranked a brig's class by every
    reading (her sub-types' `SIZE_RANK` rows, the tartane's precedent); her words, the Italian
    'polacca', the Spanish 'polacra' and James's 'polacre-ship'."""
    for key, path, fit, roles in (
        ("polacre", HER, "unarmed", ["merchant"]),
        ("armed polacre", HER, "armed trader", ["merchant", "privateer"]),
        ("polacre of war", WAR, "spanish navy 1800", ["kings-ship", "cruiser"]),
    ):
        d = S.description(key)
        assert (d["file"], d["rig"], d["fit"], d["roles"]) == (path, "a polacre", fit, roles)
        readings = [
            captains.SIZE_RANK.get(key),
            captains.size_rank_of(key),
            captains.size_of_words(d["rig"]),
            captains.size_of_words(d["what"]),
            captains.size_rank_of(d["what"]),
            captains.size_of_file(d["file"]),
        ]
        assert readings == [2] * 6, key
    for words, key in (
        ("a polacca", "polacre"),
        ("polacra", "polacre"),
        ("a polacre-ship", "polacre"),
        ("an armed polacre", "armed polacre"),
        ("a polacre of war", "polacre of war"),
    ):
        assert S.description_key(words) == key
    assert captains.size_of_words("a polacre-ship") == 2  # never a frigate's "a ship"


def test_the_lookout_names_the_nearest_sail_made_out_a_polacre_by_her_rig():
    """The lead's nudge 177 (her line in the lookout's rig words): "the polacre" names the
    nearest sail made out as a polacre, by her rig's words ("a polacre", her DESCRIPTIONS rows'),
    as "the brig" names the nearest brig (package 36); a nearer brig is not she, and with no sail
    made out a polacre the words name none. Before her line they named none at all."""
    from freesail.world.chart import Feature, Sighting
    from freesail.world.lookout import Lookout

    look = Lookout(chart=None)
    brig = Feature("sail:brig", "sail", "a sail", 50.0, -4.0)
    her = Feature("sail:polacre", "sail", "a sail", 50.1, -4.1)
    look.sightings = [Sighting(brig, 90.0, 2000.0, "sail"), Sighting(her, 180.0, 6000.0, "sail")]
    assert look.find("the polacre") is None
    look._sail_known = {"sail:brig": "a brig", "sail:polacre": S.DESCRIPTIONS["polacre"]["rig"]}
    assert look.find("the polacre").feature is her
    assert look.find("the brig").feature is brig


# ---------------------------------------------------------------------------
# Her polar beside the merchant brig's (Pol-D §10): recorded, P2 waiting on A8
# ---------------------------------------------------------------------------


def test_her_polar_as_measured_beside_the_merchant_brigs():
    """Pol-D §10: her polar on her files (`polar_of`, plain sail), recorded beside the merchant
    brig's, the brig of her size her design compares her with. Measured (2026-12-18, her fore
    lateen's clew on her rail, the owner's P-9), in 15 kn: the trader 1.0 kn at 40 degrees, 2.5
    at 50, 3.8 at 60, 6.1 abeam, 6.0 at 120 and 5.2 at 150, against the brig's 0.1, 2.6, 4.3,
    7.8, 7.5 and 6.3; the polacre of war, the lighter (P-6), 1.0, 2.5, 3.8, 6.2, 6.1 and 5.3,
    never the slower. Old (2026-12-10, its clew on her deck, P-5): the trader 0.6, 2.5, 3.7,
    6.1, 6.0 and 5.2, the polacre of war 0.7, 2.5, 3.8, 6.2, 6.1 and 5.3; before it (the clew at
    the foot of the mast, her plain sail 289 m2, one polar for the two files): 0.0, 1.4, 3.0,
    5.4, 5.5 and 4.9. She is the slower from 50 degrees off, by her
    plain sail of 366 m2 on 322 t against the brig's 766 on 413; at 40 she makes the more way.
    P2, her point nearer the wind, waits on A8's tuning of the lateen row, as the tartane's 7-682
    does: not pinned here."""
    p, war, brig = polar_of(HER), polar_of(WAR), polar_of(BRIG)
    angles = (40, 50, 60, 90, 120, 150)
    at15 = {a: round(p.speed_kn(float(a), 15.0), 1) for a in angles}
    assert at15 == {40: 1.0, 50: 2.5, 60: 3.8, 90: 6.1, 120: 6.0, 150: 5.2}
    war15 = {a: round(war.speed_kn(float(a), 15.0), 1) for a in angles}
    assert war15 == {40: 1.0, 50: 2.5, 60: 3.8, 90: 6.2, 120: 6.1, 150: 5.3}
    assert all(p.speed_kn(float(a), 15.0) <= war.speed_kn(float(a), 15.0) for a in angles)
    assert all(p.speed_kn(float(a), 15.0) < brig.speed_kn(float(a), 15.0) for a in (50, 90, 150))
    assert p.speed_kn(40.0, 15.0) > brig.speed_kn(40.0, 15.0)


# Her heel under plain sail abeam (the lead's second reader, M1 of nudge 265: her GM moved from
# 1.06 to 1.60 passed the fast tier, caught by the slow heave-to guard alone), in 15 and 25 kn,
# degrees, by the engine's own balance (`physics.hull.equilibrium_heel`) at the polar's speed.
# Measured with her fore lateen's clew on her rail (the owner's P-9), its centre 0.52 m higher:
# old, its clew on her deck (P-5), the trader 3.68 and 9.62, the polacre of war 4.33 and 11.25.
# With her GM at 1.60 the trader heels 2.48 and 6.51.
HEEL_ABEAM = {HER: (3.74, 9.77), WAR: (4.39, 11.39)}


def _heel_under_plain_sail(path: str, off_deg: float, wind_kn: float) -> float:
    """Her heel in degrees under plain sail at `off_deg` in `wind_kn`, steady: the polar's
    balanced speed there (`world.ships._balanced_speed_ms`, the sails trimmed as `trim sails`
    trims them), her sails' forces at it, and the heel the engine balances them at, found again
    with that heel (which takes from the sails' press) until it stands."""
    import random

    from freesail.physics.hull import equilibrium_heel
    from freesail.physics.sails import compute_sail_forces
    from freesail.physics.wind import Wind, WindParams
    from freesail.world.ships import _balanced_speed_ms, _rigged_for_plain_sail

    ship = _rigged_for_plain_sail(path)
    wind = Wind(WindParams.from_nautical(off_deg, wind_kn, 0.0, 0.0), random.Random(0))
    for _ in range(12):
        _balanced_speed_ms(ship, off_deg, wind_kn)
        f = compute_sail_forces(ship, wind)
        ship.dyn.heel = equilibrium_heel(ship.hull, f.heel_moment_nm, f.side_n)
    return math.degrees(abs(ship.dyn.heel))


@pytest.mark.parametrize("path", list(HEEL_ABEAM), ids=["polacre", "polacre-of-war"])
def test_her_heel_under_plain_sail_abeam_in_a_moderate_breeze_and_a_strong_one(path):
    """Her heel under plain sail with the wind abeam, by her GM, her displacement, her draught
    and her sails' areas and heights as filed (the lead's reader's M1): a few degrees in 15 kn
    and under ten on the trader in 25 kn, the polacre of war the more for floating lighter at the
    same GM (P-6); pinned to 0.05 degrees, so that a wrong GM or a sail's centre moved shows in the
    fast tier. Measured: see `HEEL_ABEAM`, old beside new."""
    got = tuple(round(_heel_under_plain_sail(path, 90.0, kn), 2) for kn in (15.0, 25.0))
    assert got == pytest.approx(HEEL_ABEAM[path], abs=0.05), got


# ---------------------------------------------------------------------------
# Her handling (Pol-D §14's P3 to P5), seed 7, by the wind on the starboard tack under plain
# sail, all hands called
# ---------------------------------------------------------------------------


def _settled(path: str, wind_kn: float, *more: str):
    """Her file settled by the wind on the starboard tack, 67.5 degrees off, under plain sail and
    whatever else is ordered, as the tartane's truths settle her (`tests/test_tartane.py`)."""
    from tests.test_known_truths import make, settle

    w = make(path, 292.5, wind_kn, 5.0, seed=7)
    orders = ["call all hands", "set plain sail", *more, "brace sharp up on the starboard tack"]
    settle(w, orders, sail_wait=1800, ticks=600)
    return w


# Truth 7-722 (P3) by truth 12's road: all hands called, under plain sail by the wind; where the
# wind wants her lying-to canvas (`LYING_TO_CANVAS_KN`, a moderate breeze) her own order takes its
# reefs in first, and `heave to` then lays her to under it at once, so that the band is read from
# the order as truth 12 reads it (the lead's nudge 202)
TRUTH_12 = [(HER, 8.0), (HER, 15.0), (HER, 25.0), (WAR, 8.0), (WAR, 15.0), (WAR, 25.0)]
REEF_HER_CANVAS = "close reef the main topsail and the fore lateen"
# Her lying-to canvas, as the heave-to records it (`scripts.LYING_CANVAS`)
CANVAS = ["main.topsail", "fore.lateen", "main.staysail"]
HOVE_TO_SAID = "Hove to on the starboard tack, main topsail to the mast, helm a-lee."
HOVE_TO_SAID_UNDER_CANVAS = (
    "Hove to on the starboard tack, main topsail close reefed to the mast, foresail reefed, main "
    "staysail set, helm a-lee."
)
# The heave-to's own measure (docs/dev/TuningNotes.md, "Package 90, her heave-to's four rules"):
# said hove to inside her band, and inside it the quarter hour after, never told
QUARTER_HOUR_S = 900
LIE_TO_STEP = "eased the foresail sheet and hauled aft the mizen sheet to lie to."


def _her_canvas_reefed(w) -> int:
    """Her lying-to canvas's reefs taken in by her own order: the seconds until her main topsail
    and her fore lateen are close reefed and no reef is left in hand."""
    assert w.submit(REEF_HER_CANVAS).kind == "order.accepted"
    sails, runner = w.ship.sails, w.ship.extra["evolutions"]
    for second in range(1, 2401):
        w.tick()
        if all(sails[s].reefs == sails[s].reef_bands for s in ("main.topsail", "fore.lateen")):
            if not any(i.evo.id.startswith("reef") for i in runner.instances):
                return second
    raise AssertionError([e.text for e in w.log.all()[-6:]])


def _lies_under(w, canvas: bool) -> None:
    """She lies to under the canvas the wind wants, and says so: her main topsail to the mast,
    close reefed and her main staysail set where the wind wants her canvas, and not otherwise."""
    sails, record = w.ship.sails, w.ship.extra["hove_to"]
    reefed = ("main.topsail", "fore.lateen")
    assert sails["main.topsail"].backed and not sails["mizzen.topsail"].backed
    assert sails["main.course"].state.value == "in_the_gear"
    assert all(sails[s].is_set for s in ("fore.lateen", "mizzen.lateen", "jib"))
    if canvas:
        assert record["canvas"] == CANVAS
        assert all(sails[s].reefs == sails[s].reef_bands for s in reefed)
        assert sails["main.staysail"].is_set
    else:
        assert "canvas" not in record
        assert all(sails[s].reefs == 0 for s in reefed)
        assert not sails["main.staysail"].is_set


@pytest.mark.parametrize(
    "path, wind_kn", TRUTH_12, ids=[f"{Path(p).stem}-{kn:.0f}-kn" for p, kn in TRUTH_12]
)
def test_truth_7_722_hove_to_her_main_topsail_to_the_mast_she_lies_within_truth_12s_band(
    path, wind_kn
):
    """P3 (Pol-D §14, §5.2) by truth 12's road: under plain sail by the wind, `heave to` hauls up
    her course, lays her main topsail to the mast and leaves her lateens, her mizen topsail and
    her jib set, and she lies within truth 12's band: under 1.6 kn within five minutes of the
    order and for ten more, 45 to 65 degrees off, her heading steady within 15 degrees either
    way, hove to and never aback. In a moderate breeze and over (`LYING_TO_CANVAS_KN`) the wind
    wants her lying-to canvas (the lead's nudge 188): her own order reefs it first, her main
    topsail and her fore lateen close reefed, and `heave to` then lays her to under it, her main
    staysail set, so that the band is read from the order as truth 12 reads it (nudge 202).

    "Hove to" is said in her band (the lead's nudge 232, rule 1), and from the line she lies in
    truth 12's band the quarter hour after, never told, as the heave-to's own measure reads her.

    Measured with her fore lateen's clew on her rail (the owner's P-9; seed 7, her settle from the
    scenario's 04:00, as her own row below), her canvas's reefs in after the order, then her speed
    at +300 s from `heave to` and the most and her head off the wind over the ten minutes after:
    the trader 0.37 kn, at most 0.52, 51.9 to 59.3 degrees in 8 kn; reefed in 620 s, 1.02, 1.02,
    52.5 to 56.6 in 15; reefed in 773 s, 1.32, 1.34, 54.1 to 58.1 in 25; the polacre of war 0.43,
    0.54, 52.8 to 59.2 in 8; reefed in 468 s, 0.99, 0.99, 53.8 to 57.1 in 15; reefed in 588 s,
    1.33, 1.45, 54.2 to 58.8 in 25. "Hove to" said 135, 241 and 290 s from the order on the trader,
    129, 227 and 281 s on the polacre of war. Before it (the heave-to merged, bdd22157, its clew
    on her deck): the trader 0.37, 0.54, 52.0 to 59.6 in 8; reefed in 620 s, 1.03, 1.02, 52.5 to
    55.9 in 15; reefed in 768 s, 1.32, 1.32, 54.1 to 55.9 in 25; the polacre of war 0.43, 0.55,
    52.8 to 59.4 in 8; reefed in 466 s, 0.99, 0.99, 53.8 to 56.0 in 15; reefed in 587 s, 1.33,
    1.33, 54.4 to 55.9 in 25; said 134, 241 and 291 s, and 128, 227 and 282 s. Old (55622aea): the
    trader 0.85 kn, at most 1.12,
    56.8 to 62.5 degrees in 8; 0.99, 0.99, 53.2 to 54.4 in 15; 1.30, 1.30, 53.3 to 54.6 in 25; the
    polacre of war 0.97, 1.20, 57.3 to 61.8 in 8; 0.97, 0.97, 54.1 to 54.7 in 15; 1.32, 1.32, 53.4
    to 54.8 in 25. Older (before her lying-to canvas, unreefed in every wind): the trader 0.43 kn at
    54.5 to 62.0 degrees in 8, 0.87 at 58.7 to 60.4 in 15 and 1.18 at 58.1 to 59.3 in 25; the
    polacre of war 0.88 at 58.9 to 60.4 in 15 and 1.26 at 58.8 to 59.7 in 25."""
    from tests.test_known_truths import events, knots, off_wind, run

    w = _settled(path, wind_kn)
    canvas = wind_kn >= LYING_TO_CANVAS_KN
    if canvas:
        _her_canvas_reefed(w)
    start = w.clock.tick
    assert w.submit("heave to").kind == "order.accepted"
    run(w, 300)
    at_300 = knots(w)
    offs, speeds = [], []
    for _ in range(600):
        w.tick()
        offs.append(off_wind(w))
        speeds.append(knots(w))
    assert at_300 < 1.6 and max(speeds) < 1.6, (at_300, max(speeds))
    assert all(45.0 <= o <= 65.0 for o in offs), (min(offs), max(offs))
    assert max(offs) - min(offs) <= 30.0
    said = events(w, "ship.hove_to", after=start)
    assert [e.text for e in said][:1] == [HOVE_TO_SAID_UNDER_CANVAS if canvas else HOVE_TO_SAID]
    # the heave-to's own measure: the quarter hour from the line inside the band, never told
    while w.clock.tick < said[0].tick + QUARTER_HOUR_S:
        w.tick()
        offs.append(off_wind(w))
        speeds.append(knots(w))
    assert max(speeds) < 1.6 and all(45.0 <= o <= 65.0 for o in offs), (max(speeds), offs[-1])
    after = [e for e in w.log.all() if e.tick > said[0].tick]
    assert not [e.text for e in after if "out of her lie" in (e.text or "")]
    assert len(events(w, "ship.hove_to", after=start)) == 1
    assert events(w, "ship.aback", after=start) == []
    _lies_under(w, canvas)


# Truth 7-722 (P3), her own: `heave to` alone from plain sail, all hands called, in every wind; the
# seconds from the order to "Hove to", pinned a sixth either way about the measure (the tartane's
# rule, JUDGEMENT). Under `LYING_TO_CANVAS_KN` she is laid to unreefed; from it the order takes her
# canvas in first and lays her to under it (the lead's nudges 188 and 202).
# The hour: every row starts at 04:00, the scenario's own hour (`Scenario.start_time`), because her
# settle is `make`'s, as every truth's in tests/test_known_truths.py and her other handling truths'
# here; `heave to` is given at 04:40, after the settle's 2,400 s. The engine's measure starts at
# 10:00 (docs/dev/TuningNotes.md, "Package 90, her heave-to said by her way in every wind"). On
# 55622aea the hour alone moved the 8-kn rows: from 10:00 her settle gave the engine's 147 s and
# 150 s, where from 04:00 it gave 141 s and 151 s. The pins are her own measure from 04:00, so the
# sixth carries none of that difference. With the heave-to merged, in 15 kn the guard's 10:00
# gives the same seconds as her 04:00 (tests/test_heave_to_guard.py: 860 s and 695 s).
# Measured on her branch with the heave-to merged (bdd22157, the lead's rules of nudges 232 to 234:
# "Hove to" said once she is in her band a minute together, her mizen lateen worked); old beside
# new in docs/dev/TuningNotes.md, her section. Old (55622aea, said by her way alone): the trader
# 141, 196, 205, 211, 215, 759, 821, 917 and 1,018 s; the polacre of war 151, 205, 212, 217, 220,
# 602, 653, 737 and 828 s.
# Measured again with her fore lateen's clew on her rail (the owner's P-9, 2026-12-18): the rows
# below. Before it (bdd22157, its clew on her deck): the trader 134, 144, 146, 147, 148, 797, 860,
# 957 and 1,058 s; the polacre of war 128, 136, 137, 138, 138, 641, 693, 777 and 868 s.
HEAVE_TO_ALONE_S = {
    (HER, 8.0): 135,
    (HER, 9.5): 145,
    (HER, 10.0): 146,
    (HER, 10.5): 148,
    (HER, 10.9): 148,
    (HER, 12.0): 798,
    (HER, 15.0): 860,
    (HER, 20.0): 956,
    (HER, 25.0): 1062,
    (WAR, 8.0): 129,
    (WAR, 9.5): 136,
    (WAR, 10.0): 137,
    (WAR, 10.5): 138,
    (WAR, 10.9): 139,
    (WAR, 12.0): 641,
    (WAR, 15.0): 695,
    (WAR, 20.0): 777,
    (WAR, 25.0): 868,
}


@pytest.mark.parametrize(
    "path, wind_kn",
    list(HEAVE_TO_ALONE_S),
    ids=[f"{Path(p).stem}-{kn:g}-kn" for p, kn in HEAVE_TO_ALONE_S],
)
def test_truth_7_722_heave_to_alone_she_is_said_hove_to_inside_truth_12s_band_and_lies_there(
    path, wind_kn
):
    """P3 (Pol-D §14), her own road: `heave to` alone, under plain sail by the wind, all hands
    called. "Hove to" is said only in her band (the lead's nudge 232, rule 1: under 1.5 kn and 45 to
    65 degrees off, a minute together), and she lies inside truth 12's band, under 1.6 kn and 45 to
    65 degrees off, for the quarter hour from the line, never aback and never told. As she is laid
    to her fore lateen is eased and her mizen lateen's sheet hauled aft (rule 2), the step's line
    naming both. Under a moderate breeze (`LYING_TO_CANVAS_KN`) she is laid to unreefed, her main
    topsail to the mast; from it the one order says at once that her hands close-reef her main
    topsail and reef her foresail, to heave to under her lying-to canvas, and lays her to under it
    when they are done, her main staysail set, and the line names it (nudge 188).

    Measured with her fore lateen's clew on her rail (the owner's P-9, 2026-12-18; seed 7, her
    settle from the scenario's 04:00), "Hove to" said from the order, her speed and her head off the
    wind then, and the most of her speed and her head over the quarter hour from the line: the
    trader 135 s, 0.99 kn, 51.3 degrees, at most 0.99, 46.2 to 59.3 in 8 kn; 145 s, 0.91, 51.6,
    0.90, 46.5 to 59.1 in 9.5; 146 s, 0.88, 51.6, 0.88, 46.5 to 59.1 in 10; 148 s, 0.85, 51.7, 0.84,
    46.6 to 59.1 in 10.5; 148 s, 0.83, 51.7, 0.82, 46.5 to 59.1 in 10.9; under her canvas 798 s,
    1.23, 54.2, 1.22, 51.3 to 56.4 in 12; 860 s, 1.24, 54.6, 1.24, 52.2 to 56.6 in 15; 956 s, 1.27,
    54.9, 1.27, 53.4 to 57.4 in 20; 1,062 s, 1.34, 54.9, 1.34, 54.1 to 58.0 in 25. The polacre of
    war 129 s, 0.94, 51.7, 0.93, 46.7 to 59.2 in 8; 136 s, 0.85, 51.8, 0.84, 46.8 to 59.1 in 9.5;
    137 s, 0.83, 51.8, 0.82, 46.7 to 59.1 in 10; 138 s, 0.79, 51.7, 0.79, 46.7 to 59.1 in 10.5; 139
    s, 0.77, 51.7, 0.76, 46.7 to 59.1 in 10.9; under her canvas 641 s, 1.22, 54.6, 1.21, 52.0 to
    56.7 in 12; 695 s, 1.23, 55.0, 1.23, 52.8 to 57.1 in 15; 777 s, 1.27, 55.1, 1.27, 53.8 to 58.1
    in 20; 868 s, 1.35, 55.0, 1.45, 54.2 to 58.8 in 25. Not one is out of 45 to 65 degrees for a
    second, nor told. Before it (the heave-to merged, bdd22157, its clew on her deck): the trader
    134 s, 1.00 kn, 51.3 degrees, at most 0.99, 46.2 to 59.6 in 8 kn; 144 s, 0.91, 51.6, 0.90, 46.5
    to 59.3 in 9.5; 146 s, 0.88, 51.7, 0.87, 46.5 to 59.3 in 10; 147 s, 0.86, 51.7, 0.85, 46.5 to
    59.2 in 10.5; 148 s, 0.83, 51.7, 0.82, 46.5 to 59.2 in 10.9; under her canvas 797 s, 1.23, 54.2,
    1.22, 51.3 to 56.0 in 12; 860 s, 1.24, 54.6, 1.24, 52.2 to 55.9 in 15; 957 s, 1.27, 54.9, 1.27,
    53.4 to 56.0 in 20; 1,058 s, 1.34, 54.9, 1.34, 54.1 to 55.9 in 25. The polacre of war 128 s,
    0.95, 51.7, 0.94, 46.7 to 59.4 in 8; 136 s, 0.85, 51.8, 0.84, 46.8 to 59.2 in 9.5; 137 s, 0.82,
    51.8, 0.82, 46.8 to 59.2 in 10; 138 s, 0.79, 51.8, 0.79, 46.7 to 59.2 in 10.5; 138 s, 0.78,
    51.7, 0.77, 46.7 to 59.2 in 10.9; under her canvas 641 s, 1.22, 54.6, 1.21, 52.0 to 56.0 in 12;
    693 s, 1.23, 55.0, 1.23, 52.9 to 56.0 in 15; 777 s, 1.28, 55.1, 1.27, 53.8 to 56.0 in 20; 868 s,
    1.36, 55.1, 1.36, 54.4 to 55.9 in 25. Old (55622aea, said by her way alone, ten minutes read
    from the line): the trader 141 s, 1.39 kn,
    54.4 degrees in 8 kn, 196 to 215 s at 1.34 to 1.37 kn in 9.5 to 10.9, 759 to 1,018 s at 1.39 to
    1.43 kn in 12 to 25; the polacre of war 151 s, 205 to 220 s and 602 to 828 s; at most 1.55 kn
    and 49.4 to 62.5 degrees after the line. In 15 kn the heave-to's guard, from 10:00, gives the
    same seconds as her row from 04:00: 860 s and 695 s (tests/test_heave_to_guard.py)."""
    from tests.test_known_truths import events, knots, off_wind

    w = _settled(path, wind_kn)
    canvas = wind_kn >= LYING_TO_CANVAS_KN
    n0 = len(w.log.all())
    start = w.clock.tick
    assert w.submit("heave to").kind == "order.accepted"
    measured = HEAVE_TO_ALONE_S[(path, wind_kn)]
    for _ in range(measured + measured // 6 + 1):
        w.tick()
        if events(w, "ship.hove_to", after=start):
            break
    said = events(w, "ship.hove_to", after=start)
    assert said, [e.text for e in w.log.all()[n0:]][-6:]
    assert abs((said[0].tick - start) - measured) <= measured / 6, said[0].tick - start
    assert [e.text for e in said] == [HOVE_TO_SAID_UNDER_CANVAS if canvas else HOVE_TO_SAID]
    speeds, offs = [knots(w)], [off_wind(w)]
    assert speeds[0] < 1.5 and 45.0 <= offs[0] <= 65.0, (speeds[0], offs[0])
    for _ in range(QUARTER_HOUR_S - 1):
        w.tick()
        speeds.append(knots(w))
        offs.append(off_wind(w))
    assert max(speeds) < 1.6, max(speeds)
    assert all(45.0 <= o <= 65.0 for o in offs), (min(offs), max(offs))
    assert events(w, "ship.aback", after=start) == []
    after = [e for e in w.log.all()[n0:] if e.tick > said[0].tick]
    assert not [e.text for e in after if "out of her lie" in (e.text or "")]
    assert not [e for e in after if e.kind in ("evolution.failed", "ship.hove_to")]
    steps = [e.text for e in w.log.all()[n0:] if e.kind == "evolution.step"]
    assert steps[-1].lower().endswith(LIE_TO_STEP), steps
    started = [e.text for e in w.log.all()[n0:] if e.kind == "evolution.started"]
    if canvas:
        assert started[0].startswith("Hands to close-reef the main topsail and reef the foresail")
        assert started[0].endswith(
            ", to heave to under her lying-to canvas; she is laid to when they are done, her "
            "main staysail set."
        ), started[0]
    else:
        assert started[0] == "Hands to the after braces; heave to.", started
    _lies_under(w, canvas)


# Truth 7-722 (P3) on the heave-to's own table (docs/dev/TuningNotes.md, "Package 90, her heave-to's
# four rules", "Her heave-to's table"): by night (23:00), from four roads, close-hauled and steering
# with the wind abeam, on the quarter and dead aft, in 8, 12, 15 and 25 kn, `heave to` alone. The
# engine's own settle and band (`tests/test_lying_to_canvas.py`: `_settled_on`, `_way_and_head`,
# `_in_band`), read on her two files; the lead's nudges 227 and 232 to 234.
ROAD_KN = (8.0, 12.0, 15.0, 25.0)
ROADS = {None: "close-hauled", 90.0: "abeam", 135.0: "quarter", 180.0: "dead-aft"}
ROAD_ROWS = [(path, off, kn) for path in FILES for off in ROADS for kn in ROAD_KN]


@pytest.mark.parametrize(
    "path, off_deg, wind_kn",
    ROAD_ROWS,
    ids=[f"{Path(p).stem}-{ROADS[o]}-{kn:g}-kn" for p, o, kn in ROAD_ROWS],
)
def test_truth_7_722_from_every_road_of_her_table_she_is_hove_to_in_her_band_by_night(
    path, off_deg, wind_kn
):
    """P3 (Pol-D §14) on the heave-to's own table: from every road and wind of it, by night, both
    files, "Hove to" is said within the hour of the order, in her band at its tick (the lead's
    nudge 232, rule 1), and she lies in it the quarter hour after, not a second out, never told and
    never at the heave-to's limit ("in", the engine's word; its table had her in on all sixteen).

    Measured with her fore lateen's clew on her rail (the owner's P-9, 2026-12-18), "Hove to" said
    from the order: the trader close-hauled 141, 1,076, 1,137 and 1,744 s in 8, 12, 15 and 25 kn;
    abeam 523, 1,672, 1,847 and 2,811 s; on the quarter 199, 964, 1,011 and 1,180 s; dead aft 244,
    990, 1,040 and 1,189 s. The polacre of war close-hauled 129, 643, 694 and 870 s; abeam 171,
    680, 726 and 890 s; on the quarter 194, 681, 718 and 838 s; dead aft 373, 708, 741 and 867 s.
    At the line 0.40 to 1.43 kn and 51.2 to 58.1 degrees off; over the quarter hour after, at most
    1.50 kn and 45.9 to 61.8 degrees. Before it (the heave-to merged, bdd22157, its clew on her
    deck): the trader close-hauled 141, 1,075, 1,137 and 1,762 s; abeam 508, 1,671, 1,847 and
    2,811 s; on the quarter 199, 964, 1,012 and 1,181 s; dead aft 244, 991, 1,040 and 1,190 s; the
    polacre of war close-hauled 129, 642, 693 and 870 s; abeam 171, 680, 727 and 891 s; on the
    quarter 194, 682, 718 and 839 s; dead aft 372, 709, 741 and 870 s; at the line 0.40 to 1.40 kn
    and 51.3 to 57.4 degrees; over the quarter hour at most 1.55 kn and 45.9 to 62.2 degrees. Her
    lying-to canvas from 12 kn (`LYING_TO_CANVAS_KN`). Old: no row; her files were read on this
    table by the engine only, at e9ea7836 (nudge 227: "wait")."""
    from tests.test_lying_to_canvas import LIMIT, _in_band, _lines, _settled_on, _way_and_head

    world = _settled_on(ROOT / path, wind_kn, off_deg)
    ship = world.ship
    n0 = len(world.log.all())
    assert world.submit("heave to").kind == "order.accepted"
    hove_at = None
    for s in range(3600):
        world.tick()
        if any(e.kind == "ship.hove_to" for e in world.log.all()[n0:]):
            hove_at = s
            break
    said = _lines(world, n0)
    assert hove_at is not None, said[-4:]
    sign = float(ship.extra["hove_to"].get("sign", 1.0))
    assert _in_band(*_way_and_head(world, sign)), _way_and_head(world, sign)
    after = []
    for _ in range(QUARTER_HOUR_S):
        world.tick()
        after.append(_way_and_head(world, sign))
    assert all(_in_band(way, off) for way, off in after), max(after)
    said = _lines(world, n0)
    # told, as the engine's table reads it: out of her lie, or her canvas named (the watch's report
    # at its relief, "Lying to on the starboard tack, ...; the watch tending the helm and the
    # sheets.", is no telling)
    told = [t for k, t in said if k == "ship.lying_to" and ("out of her lie" in t or "canvas" in t)]
    assert not told, told
    assert not [t for k, t in said if k == "evolution.failed" and t.startswith(LIMIT)]
    assert [k for k, _ in said].count("ship.hove_to") == 1
    assert (ship.extra["hove_to"].get("canvas") == CANVAS) == (wind_kn >= LYING_TO_CANVAS_KN)


def _paquet(path: str) -> tuple[int, int, list[str]]:
    """Her main topgallant and main topsail taken in together, ordered at once in 12 kn with the
    main topgallant set: the second the first hand went to either, the second the last was in
    the gear, and the lines."""
    w = _settled(path, 12.0, "set the main topgallant")
    start = w.clock.tick
    for order in ("take in the main topgallant", "take in the main topsail"):
        assert w.submit(order).kind == "order.accepted"
    w.run(600)
    lines = [e for e in w.log if e.tick >= start]
    on = ("main topgallant", "main topsail")
    began = min(
        e.tick for e in lines if e.kind == "evolution.started" and any(n in e.text for n in on)
    )
    began -= start
    taken = [e.tick - start for e in lines if e.kind == "sail.taken_in"]
    assert len(taken) == 2, [e.text for e in lines]
    return began, max(taken), [e.text for e in lines]


def test_truth_7_723_amener_en_paquet_her_upper_sails_lowered_onto_the_lower_yard_the_sooner():
    """P4 (Pol-D §14; Lescallier p. 371; A6, `take_in_pole`): her main topgallant and main topsail,
    her pole main's upper sails, are lowered onto the yard below and clewed up there, both in
    less time than the merchant brig, from her first hand on them, clews up hers and settles them
    on their caps. Measured by this test's own settle (seed 7, 12 kn, ordered together): the
    trader, her hands on the topgallant and then the topsail, has both in the gear 116 s from
    the order, before the owner's P-5 as after; the polacre of war, both at once, in 73 s (old
    72); the merchant brig 264 s from her first hand on either, at 104 s, to the last at 368 s,
    her hands at her spanker's sheet and her braces before. Old: her first commit's words gave
    the trader 145 s and the brig 230 s from 164 s, from a settle of 900 s this test never read;
    and its clock started the brig at her first evolution of any kind, her spanker's sheet at
    23 s, not at her first hand on these sails (mended: the clock starts at an evolution on
    either)."""
    brig_began, brig_done, _ = _paquet(BRIG)
    brig = brig_done - brig_began
    for path in FILES:
        _began, done, said = _paquet(path)
        assert done < brig, (path, done, brig)
        for sail in ("main topgallant", "main topsail"):
            lowered = f"Lowered the {sail} down onto the yard below and clewed it up there."
            assert lowered in said, (path, said)


# Truth 7-724 (P5), her tack (the lead's nudges 204 and 226), in her own settle from 04:00: the
# seconds from the order to her tack's end, pinned a sixth either way about the measure (the
# tartane's rule, JUDGEMENT), in each wind of `TACK_KN`. Under a fresh breeze
# (`scripts.READING_TACK_KN`, 17 kn) she comes through by the head; from it, 17 itself included,
# she is told at "ready about" that she may miss stays, and is brought round by the stern
TACK_KN = (8.0, 12.0, 15.0, 17.0, 20.0, 22.0, 25.0)
# Measured again with her fore lateen's clew on her rail (the owner's P-9, 2026-12-18): the rows
# below; old beside new in the test's docstring.
TACK_S = {
    (HER, "tack ship"): (450, 459, 476, 542, 567, 593, 629),
    (HER, "tack ship and leave the lateens"): (268, 206, 182, 368, 318, 294, 266),
    (WAR, "tack ship"): (391, 363, 370, 415, 430, 448, 474),
    (WAR, "tack ship and leave the lateens"): (249, 168, 166, 361, 311, 282, 250),
}
TACK_ROWS = [(path, order, kn) for (path, order) in TACK_S for kn in TACK_KN]
# Her line at "ready about" from a fresh breeze, after the wind's words, as said on the trunk at
# 50c07e4d (the lead's nudge 240, B5: what the tables show and no more). Old (aad5a402, the lead's
# nudge 204): "she will hardly stay in it, and missing stays she is brought round by the stern onto
# the new tack; the order is carried out so."
READY_ABOUT_SAID = (
    "she may miss stays in it, and missing them she most often comes round by the stern."
)
# The order that leaves her lateens, named after READY_ABOUT_SAID when the order given shifts
# them (the lead's nudge 263, `scripts.LEAVE_LATEENS_SERVES`; her measure, TACK_S above: left,
# she comes round sooner in every wind of a fresh breeze). Before, the warning ended at
# READY_ABOUT_SAID for either order. Moved (the words' follow-up, its reader's finding 6): the
# practice order that, given next, leaves them in the tack in hand; old, "'tack ship and leave the
# lateens' brings her round as often and sooner, her lateens left on the bad hand", which given
# then was a second tack
LEAVE_LATEENS_SAID = (
    "'leave the lateens in stays', given now, leaves them on the bad hand from this tack on and "
    "brings her round as often and sooner"
)
# The rows whose tack ends 150 degrees or more off the wind (`scripts.BEFORE_THE_WIND_DEG`), said
# to lie before the wind with the wind on that quarter and braced up on no tack (the lead's nudge
# 240, B4), measured on the trunk merged at 11406063: the trader with her lateens shifted in 17 kn,
# 169.5 degrees off. Every other row ends 63 to 82 degrees off, "braced up on the larboard tack".
# With her fore lateen's clew on her rail (the owner's P-9): 169.0 degrees, the others 63 to 81.
BEFORE_THE_WIND = {(HER, "tack ship", 17.0): "larboard"}


@pytest.mark.parametrize(
    "path, order, wind_kn",
    TACK_ROWS,
    ids=[f"{Path(p).stem}-{o[10:] or 'shifted'}-{kn:g}-kn" for p, o, kn in TACK_ROWS],
)
def test_truth_7_724_she_tacks_by_the_head_under_a_fresh_breeze_and_by_the_stern_from_one(
    path, order, wind_kn
):
    """P5 (Pol-D §14, §5.3; the lead's nudges 204 and 226): by the wind on the starboard tack
    under plain sail, `tack ship` ends on the new tack in every wind, with her lateens shifted to
    leeward of their masts or, with "and leave the lateens", left against them on the bad hand.
    Under a fresh breeze (`READING_TACK_KN`) she comes through by the head, her main's yards
    swung with her after yards at "mainsail haul" ("Tacked"). From it she is told at "ready
    about" that she may miss stays (`READY_ABOUT_SAID`), and, the order shifting her lateens,
    that the order which leaves them serves (`LEAVE_LATEENS_SAID`, the lead's nudge 263; the
    warning ended at READY_ABOUT_SAID before); and missing stays she is brought round
    by the stern ("Missed stays and wore round", fault 85). An end 150 degrees or more off the
    wind says she lies before it, on no tack (`BEFORE_THE_WIND`).

    Measured with her fore lateen's clew on her rail (the owner's P-9, 2026-12-18; seed 7, her
    settle from the scenario's 04:00), the order to her tack's end, in 8, 12, 15, 17, 20, 22 and
    25 kn: the trader, her lateens shifted, 450, 459, 476, 542, 567, 593 and 629 s; left, 268, 206,
    182, 368, 318, 294 and 266 s; the polacre of war, shifted, 391, 363, 370, 415, 430, 448 and
    474 s; left, 249, 168, 166, 361, 311, 282 and 250 s. Before it (its clew on her deck, the same
    on the trunk merged at 11406063, the lead's nudge 257): the trader 450, 459, 476, 542, 568, 592
    and 631 s, left 268, 206, 181, 373, 327, 299 and 265 s; the polacre of war 390, 361, 369, 415,
    430, 448 and 473 s, left 250, 170, 166, 357, 315, 284 and 250 s. The trader with her lateens
    shifted is said to have fallen off as her tack ends in 8 kn (78 degrees off, two knots of way;
    79 before P-9) and 20 kn (81 degrees, five knots; 82 before); in 17 kn she ends 170 degrees
    off, "she lies before the wind, the wind on
    her larboard quarter" (old, at aad5a402: "braced up on the larboard tack, ..., but she has
    fallen off: she lies 170° off the wind with three knots of way"); she is on the new tack. Old,
    her tack not pinned (the engine before the tack reading, 15 kn, her first commit's
    notes): the trader missed stays at 533 s with her lateens shifted, and with them left came round
    by the stern, "Tacked" at 457 s; the polacre of war, "Tacked" at 440 s, having fallen back and
    come round before the wind."""
    from freesail import units
    from freesail.evolutions.scripts import READING_TACK_KN

    w = _settled(path, wind_kn)
    start = w.clock.tick
    assert w.submit(order).kind == "order.accepted"
    measured = TACK_S[(path, order)][TACK_KN.index(wind_kn)]
    w.run(measured + measured // 6 + 1)
    lines = [e for e in w.log if e.tick > start]
    ends = [
        e
        for e in lines
        if e.kind in ("ship.tacked", "ship.wore", "ship.missed_stays", "evolution.failed")
    ]
    assert [e.kind for e in ends] == ["ship.tacked"], [(e.kind, e.text) for e in ends]
    assert abs((ends[0].tick - start) - measured) <= measured / 6, ends[0].tick - start
    assert w.ship.dyn.tack == "larboard"
    by_the_head = wind_kn < READING_TACK_KN
    warned = [e for e in lines if e.kind == "ship.tack_warned"]
    if by_the_head:
        assert ends[0].text.startswith("Tacked;"), ends[0].text
        assert not ends[0].data.get("by_the_stern")
        assert warned == []
    else:
        assert ends[0].text.startswith("Missed stays and wore round;"), ends[0].text
        assert ends[0].data.get("by_the_stern") is True
        assert len(warned) == 1, [e.text for e in warned]
        felt = warned[0].data["wind_kn"]
        assert abs(felt - wind_kn) < 1.0, felt
        strength = units.describe_wind_strength(units.knots_to_ms(round(felt)))
        warning = READY_ABOUT_SAID
        if order == "tack ship":  # her lateens shifted in stays: the order leaving them named
            warning = f"{READY_ABOUT_SAID[:-1]}; {LEAVE_LATEENS_SAID}."
        assert warned[0].text == f"The wind {round(felt)} knots, {strength}: {warning}"
    quarter = BEFORE_THE_WIND.get((path, order, wind_kn))
    if quarter is not None:
        said = f"; she lies before the wind, the wind on her {quarter} quarter, heading "
        assert said in ends[0].text and "braced up" not in ends[0].text, ends[0].text
    else:
        assert "; braced up on the larboard tack, heading " in ends[0].text, ends[0].text
    sails = w.ship.sails
    sides = (sails["fore.lateen"].lug_side, sails["mizzen.lateen"].lug_side)
    if order == "tack ship":
        assert sides == ("starboard", "starboard")  # to leeward of their masts, the new lee
    else:
        assert sides == ("larboard", "larboard")  # on the bad hand, against their masts


# Truth 7-724 (P5), the odds (the lead's nudge 226): the first ten seeds of her forty-seed table,
# in its own harness, at 15 kn and 17 kn, either side of `READING_TACK_KN`; those left on the old
# tack are pinned no wider than the measure needs, the measure beside. Her table, every wind of
# `TACK_KN` and forty seeds a wind, is in docs/dev/TuningNotes.md under her section: it is to be
# measured again whenever the tack's script or her rig's rule changes, and these counts with it.
ODDS_SEEDS = range(10)
# Measured (seeds 0 to 9), through by the head / round by the stern / left on the old tack: the
# trader 10/0/0 in 15 kn and 5/5/0 in 17; the polacre of war 10/0/0 and 9/0/1. The one left is
# seed 1, read under the line (the wind felt at "ready about" under 17 kn); of her forty in 17 kn,
# seeds 1 and 21 (the lead's nudge 231: accepted and recorded)
ODDS_LEFT = {(HER, 15.0): 0, (HER, 17.0): 0, (WAR, 15.0): 0, (WAR, 17.0): 1}
ODDS_LEFT_SEEDS = {(WAR, 17.0): [1]}
# Her table's settle: the trader's tack waits behind her trim, which a settle of 900 s leaves
# unended (her report, section 10)
ODDS_SETTLE_S = {HER: 2400, WAR: 900}
TACK_ENDS = ("ship.tacked", "ship.missed_stays", "evolution.failed")


def _a_tack_of_her_table(path: str, wind_kn: float, seed: int) -> str:
    """One tack of her forty-seed table (her report, section 10): the wind from the north at
    `wind_kn` with the scenario's own gusts and shifts, her head 292.5 at 5 kn, `set plain sail`
    and `trim sails` every 120 s after the first 240 for her table's settle, then `tack ship`.
    How it ends: "through" by the head, "round" by the stern onto the new tack, "left" on the old
    tack, fallen off (`ship.missed_stays`), "refused" for want of way, or "none" in an hour."""
    from freesail.api.session import make_world
    from freesail.core.world import Scenario

    scenario = Scenario(
        wind_from_deg=0.0, wind_speed_kn=wind_kn, ship_heading_deg=292.5, ship_speed_kn=5.0
    )
    w = make_world(seed, path, scenario)
    w.submit("set plain sail")
    for i in range(ODDS_SETTLE_S[path]):
        if i % 120 == 0 and i > 240:
            w.submit("trim sails")
        w.tick()
    seen = len(w.log.all())
    w.submit("tack ship")
    for _ in range(3600):
        w.tick()
        new = w.log.all()[seen:]
        seen += len(new)
        end = next((e for e in new if e.kind in TACK_ENDS), None)
        if end is None:
            continue
        if end.kind == "ship.missed_stays":
            return "left"
        if end.kind == "evolution.failed":
            return "refused" if "not way enough" in (end.text or "") else "failed"
        return "round" if end.text.startswith("Missed stays and wore round") else "through"
    return "none"


@pytest.mark.parametrize(
    "path, wind_kn", list(ODDS_LEFT), ids=[f"{Path(p).stem}-{kn:g}-kn" for p, kn in ODDS_LEFT]
)
def test_truth_7_724_her_odds_either_side_of_a_fresh_breeze_few_or_none_left_on_the_old_tack(
    path, wind_kn
):
    """P5 (the lead's nudges 204 and 226): of ten tacks, the first ten of her forty-seed table,
    every one ends on the new tack but those pinned as left on the old tack, fallen off, no more
    than measured; none is refused or unended. Measured on the tack reading as merged: see
    `ODDS_LEFT` and her table in docs/dev/TuningNotes.md."""
    tacks = {seed: _a_tack_of_her_table(path, wind_kn, seed) for seed in ODDS_SEEDS}
    ends = Counter(tacks.values())
    assert ends["left"] <= ODDS_LEFT[(path, wind_kn)], tacks
    left = [seed for seed, end in tacks.items() if end == "left"]
    assert set(left) <= set(ODDS_LEFT_SEEDS.get((path, wind_kn), [])), tacks
    assert ends["through"] + ends["round"] + ends["left"] == len(ODDS_SEEDS), ends


# Truth 7-724 (P5): her wear's seconds, from the order to "Wore ship", pinned a sixth either way
# about the measure (the tartane's rule, JUDGEMENT; the lead's nudge 108). Her tack is pinned above
WEAR_S = {
    (HER, "wear ship"): 489,
    (HER, "wear ship and leave the lateens"): 489,
    (WAR, "wear ship"): 492,  # old 490, before the owner's P-5 and P-6
    (WAR, "wear ship and leave the lateens"): 492,  # old 489
}


# The lines of her lateens' change in the wear, in order: the trader's one after the other, the
# foresail first, her watch too few to man both yards; the polacre of war's together
SHIFTS = {
    HER: ["Shift the foresail", "Shifted the foresail", "Shift the mizen", "Shifted the mizen"],
    WAR: ["Shift the foresail and the mizen", "Shifted the mizen", "Shifted the foresail"],
}


@pytest.mark.parametrize(
    "path, order", list(WEAR_S), ids=[f"{Path(p).stem}-{o[10:] or 'shifted'}" for p, o in WEAR_S]
)
def test_truth_7_724_she_wears_her_lateens_shifted_with_the_wind_aft_or_left_on_the_bad_hand(
    path, order
):
    """P5 (Pol-D §14, §5.3 item 4; Lescallier p. 378; the owner's answer to question 3): by the
    wind on the starboard tack under plain sail in 15 kn, `wear ship` wears her, and with the wind
    aft her fore lateen and then her mizen are shifted round their masts, said in the log, so
    that each stands to leeward of its mast on the new tack; with "and leave the lateens" neither
    is shifted and each lies against its mast on the bad hand. Measured (seed 7; her fore lateen's
    clew led aft, the owner's P-5, and the polacre of war floating lighter, P-6): the trader wore
    in 489 s, her foresail shifted from 63 to 309 s and her mizen from 309 to 438 s, one after the
    other, her company of sixteen; left, in 489 s; the polacre of war in 492 s, both yards shifted
    together from 63 s, her mizen shifted at 188 s and her foresail at 310 s, and left in 492 s.
    Old (her first commit): the trader 489 s, her foresail 71 to 316 s and her mizen 316 to 444 s,
    and left 489 s; the polacre of war 490 s, from 71 s, her mizen at 196 s and her foresail at
    317 s, and left 489 s. The merchant brig wore in 722 s, 240 s of it before her hands were
    free (her report). Her tack is pinned in its own rows above (the lead's nudges 204 and
    226)."""
    w = _settled(path, 15.0)
    start = w.clock.tick
    w.submit(order)
    w.run(900)
    lines = [e for e in w.log if e.tick >= start]
    ends = [e for e in lines if e.kind in ("ship.tacked", "ship.wore")]
    assert [e.kind for e in ends] == ["ship.wore"]
    measured = WEAR_S[(path, order)]
    assert abs((ends[0].tick - start) - measured) <= measured / 6, ends[0].tick - start
    assert not [e for e in lines if e.kind in ("evolution.failed", "ship.missed_stays")]
    assert w.ship.dyn.tack == "larboard"
    said = [e.text for e in lines]
    shifts = [t for t in said if t.startswith(("Shift the", "Shifted the"))]
    sails = w.ship.sails
    sides = (sails["fore.lateen"].lug_side, sails["mizzen.lateen"].lug_side)
    if order == "wear ship":
        assert [t.split(":")[0].split(";")[0] for t in shifts] == SHIFTS[path], shifts
        assert sides == ("starboard", "starboard")  # to leeward of their masts, the new lee
    else:
        assert shifts == []
        assert sides == ("larboard", "larboard")  # on the bad hand, against their masts
