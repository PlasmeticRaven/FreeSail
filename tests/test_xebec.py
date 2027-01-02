"""Package 90, the xebec: her two files, `data/ships/xebec.yaml` (the King's, *Liebre*'s hull at
her class's size) and `data/ships/merchant-xebec.yaml` (the trader on the same hull), written by
`tools/ships/xebec.py` (docs/design/Design-Ship-Xebec.md, Xeb-D; her measuring notes,
docs/design/ships-design/pages-liebre.md and pages-zaz4270.md; docs/design/Plan-Package90.md
§7.1, §8.0, §8.3).

Her truths (Xeb-D §15's X1 to X9) are written here under their letters where they hold on the tree
as it stands, each a state: X1, her particulars against their sources; X2, a point nearer the wind
than the brig, read on the polar; X4, her tack and wear with her three lateens changed, her times
in bands; X8, her rank once made out; X9's part that is hers, her two files the only new ones; X5,
her own sweeps in a calm (truths 7-1188 to 7-1190, and `tests/test_sweeps.py`); and X6's part the
words hash brought, the gale's reduction taking in her lateens and its refusal at her last one
naming the order that serves (truths 7-1020 and 7-1021). The others wait, in her
design's §15 and her report (docs/design/Report-Package90-Xebec.md): X3 (before the wind) and the
rest of X6 (the gale's small lateens) on A8, X7 (her labour) in part, and X8's distances on the
lookout's words.
"""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ship.loader import load_ship, load_spec
from freesail.ship.parts import SailState
from freesail.world import captains
from freesail.world import ships as S
from freesail.world.ships import polar_of

ROOT = Path(__file__).resolve().parents[1]
HER = "data/ships/xebec.yaml"
TRADER = "data/ships/merchant-xebec.yaml"
BRIG = "data/ships/brig.yaml"
CODO = 0.574685  # the codo de ribera, metres (Winfield pp. 41-46)
LENGTH, BREADTH = 33.32, 8.34  # her eslora and manga (Winfield pp. 1141-1158)
CAMELEON_L, CAMELEON_B = 118.0, 30.0  # Forfait 1788 Table IV, column 1, pieds
KINGS_FITS = (
    "cazador 1759",
    "regulation 1752",
    "regulation 1752, of 18",
    "africa 1799",
    "privateer",
)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """Her module run as the generator runs it (`gen_ships` the running script), into a scratch
    folder: her files and her report."""
    out = tmp_path_factory.mktemp("xebec")
    probe = (
        "import sys\n"
        "sys.path.insert(0, 'tools')\n"
        "import gen_ships\n"
        "from ships import xebec\n"
        "xebec.build(sys.argv[1])\n"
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
    """The report's lines that hold `words`; words that begin with one of her files' stems and a
    colon begin the line, for "xebec:" is inside "merchant-xebec:"."""
    if words.split(":", 1)[0] in ("xebec", "merchant-xebec"):
        return [line for line in stderr.splitlines() if line.startswith(words)]
    return [line for line in stderr.splitlines() if words in line]


def _by_length(pieds):
    return pieds / CAMELEON_L * LENGTH


def _by_breadth(pieds):
    return pieds / CAMELEON_B * BREADTH


# ---------------------------------------------------------------------------
# Her two files: the generator's report, the hull, the rig, her company, her guns, her rows
# ---------------------------------------------------------------------------


def test_her_module_writes_her_two_files_byte_for_byte_as_committed(built):
    out, _ = built
    assert sorted(p.name for p in out.iterdir()) == ["merchant-xebec.yaml", "xebec.yaml"]
    for name in ("xebec.yaml", "merchant-xebec.yaml"):
        assert (out / name).read_bytes() == (ROOT / "data" / "ships" / name).read_bytes(), name


@pytest.mark.parametrize(("path", "fits"), [(HER, KINGS_FITS), (TRADER, ("armed merchant",))])
def test_her_files_load_with_no_warning_every_part_rated_at_every_fit(path, fits):
    spec = load_spec(path)
    assert spec.warnings == []
    assert all(sp.rating_kn > 0.0 for sp in spec.spars)
    for fit in (None, *fits):
        ship = load_ship(path, fit)
        assert all(ln.rating_kn > 0.0 for ln in ship.lines.values()), fit
    p = polar_of(path)
    assert all(v >= 0.0 for row in p.speeds_kn for v in row)


@pytest.mark.parametrize("path", [HER, TRADER])
def test_her_hull_is_liebres_at_her_size_her_ends_minorcas(path, built):
    """Xeb-D §2, §3 (the owner's X-4 and X-5): *Liebre*'s plan at her class's size, 33.32 by
    8.34 m, measured at 8.127 cm a pixel; her waterline 33.2 m, her draught 3.10 m, her deck at
    side 0.64 m above the water amidships; her displacement 360 t filed (JUDGEMENT) inside the
    block's band of 351 to 376 t; her ends *Minorca*'s sections scaled to her depth and breadth,
    and her main breadth's line drawn, so that her drawn body is +14% of the filed and her ports'
    sides lie on the half-breadth within a centimetre (old, before the ends: 510 t, +42%, and the
    ports 0.27 to 0.61 m inside); her lateral plane's centre a metre and a half abaft the middle
    (the helm's measure, docs/dev/TuningNotes.md, her section: half a metre on her first cut,
    before her main was made her largest sail)."""
    hull = load_spec(path).hull
    assert (hull.length_waterline_m, hull.draught_m, hull.lateral_area_m2) == (33.2, 3.1, 96.8)
    assert (hull.deck_height_m, hull.gm_m, hull.beam_m) == (0.64, 1.0, BREADTH)
    assert hull.displacement_kg == 360000.0
    assert hull.clr_x_m == -1.5
    _, stderr = built
    stem = Path(path).stem
    drawn = _report(stderr, f"{stem}: the hull as drawn (freesail/ship/form.py): drawn displ")
    assert drawn == [
        f"{stem}: the hull as drawn (freesail/ship/form.py): drawn displacement 411 t against "
        "the filed 360 t (+14%)."
    ]
    ports = _report(stderr, f"{stem}: the hull as drawn (freesail/ship/form.py): the upper deck")
    gaps = [float(v) for v in ports[0].split("half-breadth by ")[1].rstrip(" m.").split(", ")]
    assert len(gaps) == 9 and all(abs(v) <= 0.01 for v in gaps)
    assert _report(stderr, f"{stem}: her displacement 360 t filed (JUDGEMENT), against 351 to 376")


def test_her_profile_is_liebres_with_nine_ports_a_side_and_minorcas_ends():
    """Xeb-D §3.4, §7 (the owner's X-7, 'nine gunports + sweeps'): her lines *Liebre*'s, rung S†
    (stand-in) where measured and J (judged) where read; nine ports a side spread evenly over
    *Liebre*'s drawn run, 2.35 m apart, their sills about a metre and a half above the water; her
    ends' sections *Minorca*'s (stand-in), her main breadth's line judged; a raked stern and a knee
    head."""
    prof = load_spec(HER).hull.profile
    assert prof.keel_m == ((-15.19, -3.1), (13.18, -3.1))
    assert prof.stem_m[-1] == (16.27, 3.85) and prof.stern_m[-1] == (-19.28, 5.03)
    ports = dict(prof.ports_m)["upper"]
    xs = [x for x, _, _ in ports]
    assert len(ports) == 9 and (xs[0], xs[-1]) == (-8.88, 9.89)
    assert all(abs((b - a) - 2.35) <= 0.011 for a, b in zip(xs, xs[1:], strict=False))
    assert all(1.5 <= sill <= 2.0 for _, sill, _ in ports)
    assert dict(prof.port_size_m)["upper"] == (0.61, 0.59)
    marks = dict(prof.marks)
    assert marks["rail_m"] == marks["sections_m"] == marks["ports_m"] == "stand-in"
    assert marks["breadth_line_m"] == marks["breadth_m"] == "judged"
    assert {x for x, _, _ in prof.sections_m} == {-13.22, -9.56, -5.87, 7.41, 10.35, 13.29}
    assert prof.form.stern.type == "raked" and prof.form.head == "knee"
    assert load_spec(TRADER).hull.profile == prof  # the same hull


def test_truth_x1_her_particulars_hold_their_sources(built):
    """X1 (Xeb-D §15): her particulars hold their sources, each in its unit, converted once. Her
    eslora 58 codos de ribera and her manga 14½ (Winfield pp. 1141-1158, the codo 0.574685 m,
    pp. 41-46), within 2 cm (the book's metres rounded: 58 codos are 33.332 m against its 33.32);
    her straight keel 49 codos. Her masts and yards Forfait 1788's Caméléon (Table IV, column 1)
    taken to her length and breadth: the masts by the breadth, the yards and the places by the
    length; the rakes Table IV's lignes a pied."""
    assert abs(58 * CODO - LENGTH) <= 0.02 and abs(14.5 * CODO - BREADTH) <= 0.02
    assert abs(49 * CODO - 28.17) <= 0.02
    spars = {s.id: s for s in load_spec(HER).spars}
    for sid, pieds in (
        ("fore.lateen_yard", 108),
        ("main.lateen_yard", 120),
        ("mizzen.lateen_yard", 55),
    ):
        assert spars[sid].length_m == round(_by_length(pieds), 2), sid
    assert spars["fore.mast"].rake_deg == round(math.degrees(math.atan(-18 / 144)), 2) == -7.13
    assert spars["main.mast"].rake_deg == round(math.degrees(math.atan(16 / 144)), 2) == 6.34
    assert spars["mizzen.mast"].rake_deg == 6.34
    _, stderr = built
    for name, pieds in (("fore", 69), ("main", 76), ("mizzen", 40)):
        line = _report(stderr, f"xebec: the {name} mast at x ")[0]
        assert f", {_by_breadth(pieds):.2f} m: heel" in line, line


def test_her_masts_stand_at_forfaits_places_from_the_middle_of_her_eslora(built):
    """The owner's X-2b: her masts at Forfait's places, the main at the middle and the fore and
    the mizen 48 pieds of the Caméléon's 118 before and abaft, on her length. The middle is her
    eslora's, E's, 0.45 m abaft *Liebre*'s drawn main at x -0.43 (JUDGEMENT on the reading:
    Forfait's ratios are on the length his places are from). So each stands within 0.02 of her
    length of *Liebre*'s drawn mast (13.76, 0.02, -14.33); the design's places from C's middle
    failed that check at the mizen by 0.023 (her report)."""
    _, stderr = built
    place = _by_length(48)
    drawn = {"fore": 13.76, "main": 0.02, "mizzen": -14.33}
    for name, x in (("fore", -0.43 + place), ("main", -0.43), ("mizzen", -0.43 - place)):
        line = _report(stderr, f"xebec: the {name} mast at x {x:.2f} on the deck")
        assert line, name
        assert abs(x - drawn[name]) <= 0.02 * LENGTH, name


def test_her_lateens_are_cut_whole_and_her_plain_sail_is_forfaits(built):
    """Xeb-D §4.2 (Forfait p. 121; Lescallier p. 378): three whole lateens, each yard slung a third
    from its car on its mast's raked line and peaked 45.5 degrees so that the fore's car stands
    over the beak's tip; dipping (changed round the mast). Forfait's sail, 2.093 of her length
    times her breadth, 581.5 m², is shared as the squares of the yards, the design's 233, 288 and
    60 m²: the fore's clew put 0.529 of the way to the main and the main's 0.932 of the way to
    the mizen, the mizen's at the platform's end, so that her split is 233, 287 and 62 m², each
    within a twentieth of the design's and her main her largest sail (the lead's nudge 178; old,
    the clews at one share, 0.725: 265, 255 and 62, the fore the larger). Three small lateens,
    0.62 of the large each, cut about the same throat, wait unbent in the sail room for a
    blow."""
    sails = {s.id: s for s in load_spec(HER).sails}
    for name in ("fore", "main", "mizzen"):
        large, small = sails[f"{name}.lateen"], sails[f"{name}.small_lateen"]
        assert large.cls == small.cls == "lateen" and large.dipping and small.dipping
        assert not large.cut_at_mast and large.bent and not small.bent
        assert small.in_place_of == f"{name}.lateen"
    assert [sails[f"{n}.lateen"].area_m2 for n in ("fore", "main", "mizzen")] == [233, 287, 62]
    assert [sails[f"{n}.small_lateen"].area_m2 for n in ("fore", "main", "mizzen")] == [
        143,
        177,
        38,
    ]
    largest = max(sails[f"{n}.lateen"].area_m2 for n in ("fore", "main", "mizzen"))
    assert sails["main.lateen"].area_m2 == largest
    _, stderr = built
    assert _report(stderr, "xebec: the yards peaked 45.5 degrees, the fore's car over the beak's")
    assert _report(stderr, "21.92; the fore's clew 0.529 of the way aft, the main's 0.932.")
    assert _report(stderr, "xebec: her split by the squares of the yards") == [
        "xebec: her split by the squares of the yards, her main her largest sail: the fore 232.7 "
        "against 233.2 (-0.2%); the main 287.3 against 287.9 (-0.2%); the mizzen 61.5 against "
        "60.5 (+1.7%) m²."
    ]
    assert _report(stderr, "xebec: her plain sail 581.5 m² against Forfait's 581.5 m² (2.093")
    assert len(_report(stderr, "xebec: the small ")) == 3
    assert all("0.62 of its large one" in s for s in _report(stderr, "xebec: the small "))
    assert round(2.093 * LENGTH * BREADTH, 1) == 581.6  # the table's ratio rounded: 7408/(118x30)
    assert round(7408 / (CAMELEON_L * CAMELEON_B) * LENGTH * BREADTH, 1) == 581.5


def test_her_groups_name_no_courses_and_her_small_lateens_are_her_storm_canvas():
    """Xeb-D §4.2: plain sail, all sail and the fore-and-aft sails her three lateens, fore, main,
    mizen; her storm canvas the three small lateens; no "courses" (a lateen is no course) and no
    "lateens" group (the standing book has no such family: the tartane's precedent). The aliases
    a captain says: the foresail, the mainsail, the mizen, the small ones, the yards and the
    boomkin."""
    for path in (HER, TRADER):
        ship = load_ship(path)
        g = ship.groups
        three = ["fore.lateen", "main.lateen", "mizzen.lateen"]
        assert g["plain sail"] == g["all sail"] == g["fore-and-aft sails"] == three
        assert g["storm canvas"] == [f"{n}.small_lateen" for n in ("fore", "main", "mizzen")]
        assert "courses" not in g and "lateens" not in g
        a = ship.aliases
        assert (a["foresail"], a["mainsail"], a["mizen"]) == tuple(three)
        assert a["small mainsail"] == "main.small_lateen" and a["boomkin"] == "bowsprit"


def test_her_companies_113_and_18_both_spanish():
    """Xeb-D §8.1 (Xeb §6): the King's 113, *África*'s 75 seamen and 38 soldiers (James 1837 vol.
    II p. 365); the trader's 18 (JUDGEMENT), her master and mate heading the watches (ruling 11).
    Both names from the spanish list."""
    kings, trader = load_spec(HER).crew, load_spec(TRADER).crew
    assert (kings.complement, trader.complement) == (113, 18)
    assert (kings.names, trader.names) == ("spanish", "spanish")
    assert kings.stations["marines"] == 38 and trader.stations["marines"] == 0
    assert [p.post for p in trader.posts] == ["master", "mate"]
    assert sum(kings.stations.values()) + len(kings.posts) == 113
    assert sum(trader.stations.values()) + len(trader.posts) == 18


@pytest.mark.parametrize(
    ("fit", "pounder", "ports", "swivels"),
    [
        ("cazador 1759", 8.0, range(1, 10), 14),
        ("regulation 1752", 4.0, range(2, 9), 20),
        ("regulation 1752, of 18", 6.0, range(1, 10), 30),
        ("africa 1799", 4.0, range(2, 9), 4),
        ("privateer", 4.0, (4, 6), 6),
    ],
)
def test_her_guns_stand_in_her_ports_at_their_sills(fit, pounder, ports, swivels):
    """Xeb-D §7 (the owner's X-6, 'Cazador, 18 eight-pounders'): each fit's long guns one a side in
    each port it names, counted from aft, at the port's sill; the pedreros filed as the house's
    half-pounder swivels on the rail (JUDGEMENT); the King's default fit the Cazador's of 1759."""
    arm = load_spec(HER).armament
    assert arm.default == "cazador 1759"
    sills = dict(load_spec(HER).hull.profile.ports_m)["upper"]
    at = {round(x, 2): z for x, z, _ in sills}
    guns = arm.fits[fit].guns
    longs = [g for g in guns if g.kind == "long"]
    assert {g.pounder for g in longs} == {pounder}
    assert sorted({g.x_m for g in longs}) == sorted(sills[i - 1][0] for i in ports)
    assert len(longs) == 2 * len(ports)
    assert all(at[g.x_m] == g.height_m for g in longs)
    small = [g for g in guns if g.kind == "swivel"]
    assert len(small) == swivels and {g.pounder for g in small} == {0.5}


def test_the_trader_is_unarmed_her_armed_fit_two_fours_and_the_viewer_draws_every_gun():
    """Xeb-D §7.1, §9.1: the trader unarmed by default, her 'armed merchant' fit a 4-pounder a side
    in her middle port and four swivels; every fit of both files drawn by the viewer's one rule
    (`tools/check_viewer_guns.py` clean)."""
    arm = load_spec(TRADER).armament
    assert arm.default == "unarmed"
    guns = arm.fits["armed merchant"].guns
    assert sorted((g.kind, g.pounder, g.x_m) for g in guns if g.kind == "long") == [
        ("long", 4.0, 0.51),
        ("long", 4.0, 0.51),
    ]
    assert len([g for g in guns if g.kind == "swivel"]) == 4
    run = subprocess.run(
        [sys.executable, "tools/check_viewer_guns.py", HER, TRADER],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0 and run.stdout.strip().endswith("clean"), run.stdout


def test_her_sweeps_are_filed_sixteen_with_the_kings_fits_none_with_the_traders():
    """Xeb-D §6 (the owner's X-7; Forfait p. 126): sixteen sweeps, three men to each, filed in the
    King's file's `sweeps` and carried with every one of its fits; the trader's fit carries none.
    Worked since A7 (`tests/test_sweeps.py`)."""
    sw = load_spec(HER).sweeps
    figures = (sw.number, sw.men_each, sw.thrust_n, sw.power_w, sw.tiring_h)
    assert figures == (16, 3, 50.0, 60.0, 3.0)
    assert {f.sweeps for f in load_spec(HER).armament.fits.values()} == {16}
    assert load_spec(TRADER).sweeps is None
    assert load_spec(TRADER).armament.fits["armed merchant"].sweeps is None


def test_truth_x8_her_descriptions_rows_and_words_rank_her_two():
    """X8's rank (Xeb-D §9, §10): 'a xebec' of war, nine ports a side, the King's and a cruiser;
    the privateer 'pierced for guns, full of men'; the merchant 'deep laden', unarmed; each ranked
    2 by every reading; her words, the English 'chebec' and 'zebec' and the Spanish 'jabeque'.
    Her distances (made out at 4 miles) wait on the lookout's words (her report: held)."""
    for key, path, fit, roles in (
        ("xebec", HER, "cazador 1759", ["kings-ship", "cruiser", "commodore"]),
        ("privateer xebec", HER, "privateer", ["privateer"]),
        ("merchant xebec", TRADER, "unarmed", ["merchant"]),
    ):
        d = S.description(key)
        assert (d["file"], d["rig"], d["fit"], d["roles"]) == (path, "a xebec", fit, roles)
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
        ("a chebec", "xebec"),
        ("zebec", "xebec"),
        ("a jabeque", "xebec"),
        ("a privateer xebec", "privateer xebec"),
        ("a merchant xebec", "merchant xebec"),
    ):
        assert S.description_key(words) == key


# ---------------------------------------------------------------------------
# Her truths that hold on the tree as it stands: X2, X4; her heave-to refused
# ---------------------------------------------------------------------------


def test_truth_x2_her_polar_lies_nearer_the_wind_than_the_brigs():
    """X2 (Lescallier p. 380; Steel 1794 I p. 237), read on the polar (spec M5 §25) in 15 knots,
    her closest angle with a knot of way 40 degrees against the brig's 50, the polar's whole step.
    Measured, not asserted (her report: the tests' pointing sweep, two degrees a step holding
    three knots, seed 7): 42.0 degrees against the brig's 55.9, 13.9 nearer. Her best speed is
    under the brig's, 6.78 knots against 7.92 at 100 degrees (6.76 on her first cut)."""
    hers, brig = polar_of(HER), polar_of(BRIG)
    assert (hers.closest_deg, brig.closest_deg) == (40.0, 50.0)
    i = hers.winds_kn.index(15.0)
    assert max(hers.speeds_kn[i]) < max(brig.speeds_kn[i])


TACK_AND_WEAR_S = {
    (HER, "tack ship"): 450,
    (HER, "wear ship"): 576,
    (HER, "put her about"): 569,
    (TRADER, "tack ship"): 965,
    (TRADER, "wear ship and leave the lateens"): 290,
    (TRADER, "tack ship and leave the lateens"): 271,
}


@pytest.mark.parametrize(
    "path, order, wind_kn, done",
    [(HER, "tack ship", 15.0, "ship.tacked"), (HER, "wear ship", 15.0, "ship.wore"),
     (HER, "put her about", 25.0, "ship.wore"), (TRADER, "tack ship", 15.0, "ship.tacked"),
     (TRADER, "wear ship and leave the lateens", 15.0, "ship.wore"),
     (TRADER, "tack ship and leave the lateens", 15.0, "ship.tacked")],
    ids=["tack", "wear", "put-her-about-in-25", "trader-tack", "trader-wear-leaving-them",
         "trader-tack-leaving-them"],
)  # fmt: skip
def test_truth_x4_she_tacks_and_wears_her_lateens_changed_and_over_22_knots_she_wears(
    path, order, wind_kn, done
):
    """X4 (the owner's answer to question 3; Lescallier p. 378; Steel I p. 237): by the wind on
    the starboard tack under plain sail, seed 7, `tack ship` tacks her and `wear ship` wears her,
    each of her three lateens changed round its mast to the new lee side; `put her about` over
    22 knots wears her. Her times pinned in bands, a sixth either way about the measure
    (`TACK_AND_WEAR_S`; the tartane's form): the King's, her three yards changed together by
    three parties, tacks in 450 s, wears in 576 and puts about by wearing in 569 in 25 knots; the
    trader, her eighteen changing them one at a time, main, fore, mizen, tacks in 965 s, and with
    her lateens left on the bad hand wears in 290 and tacks in 271. Her trader's `wear ship` with
    them changed wears her at 970 s, past the wear's 900 (the next test). Old, on her first cut,
    the fore the larger: 442, 457, 538, 959, 270 and 346 s; with her main her largest sail (the
    lead's nudge 178) she comes up nearer the wind as her yards are shifted in the wear and pays
    off to full and by the slower: 450, 576, 569, 966, 290 and 334. With the engine's tack-reading
    hash (her report's question 2, ruled (a)) her mizen eased in stays is left eased as she pays
    off, until its yard is shifted or, her lateens left, until she has paid off: the trader
    leaving them comes out full and by at 271 s for 334, her mizen eased from 82 s to about 205,
    and tacks with them changed at 965 for 966; the King's three unmoved."""
    from tests.test_known_truths import make, settle

    w = make(path, 292.5, wind_kn, 5.0, seed=7)
    settle(w, ["call all hands", "set plain sail", "trim sails"], sail_wait=1800, ticks=600)
    start = w.clock.tick
    w.submit(order)
    w.run(1000)
    ends = [e for e in w.log if e.tick >= start and e.kind in ("ship.tacked", "ship.wore")]
    assert [e.kind for e in ends] == [done]
    measured = TACK_AND_WEAR_S[(path, order)]
    assert abs((ends[0].tick - start) - measured) <= measured / 6, ends[0].tick - start
    assert not [e for e in w.log if e.tick >= start and e.kind == "evolution.failed"]
    assert w.ship.dyn.tack == "larboard"
    if "leave" not in order:
        sides = {w.ship.sails[f"{n}.lateen"].lug_side for n in ("fore", "main", "mizzen")}
        assert sides == {"starboard"}  # to leeward of their masts, the new lee


def test_the_traders_wear_with_her_lateens_changed_wears_her_past_the_wears_900_s():
    """A state, her report's question 1, ruled (a) with (b) at the lead's nudge 178 and built in
    the engine's tack-reading hash: the trader's eighteen change her three yards one at a time in
    the wear as in the tack (`LateenChange`: one able hand to 2½ m of yard, at least four), main,
    fore, then the mizen, which is begun at about 790 s; she is steady on her new course at 897;
    the wear's `wear_timeout_s` of 900 (data/evolutions/wear.yaml) does not count while the change
    it ordered is in hand, and she wears at 970 s, her mizen shifted, the three on the new lee.
    Old, before the hash: given up at 901 s, "Could not wear: she would not come round", her
    mizen left in its gear and not said (her report, §19). Her design reckoned the three in turn
    at 695 s; her tack takes 965. With her lateens left she wears in 290 s (the test before).
    In the middle of it, her foresail and her mizen shifting, she goes astern: 201 s of it here, to
    1.3 knots, and 153 to 267 s in 12 to 20 knots; the King's 73 s in 15 knots, none in 12. It is
    not held here, one way or the other (the engine's finding; its cure is X-9's or later)."""
    from tests.test_known_truths import make, settle

    w = make(TRADER, 292.5, 15.0, 5.0, seed=7)
    settle(w, ["call all hands", "set plain sail", "trim sails"], sail_wait=1800, ticks=600)
    start = w.clock.tick
    w.submit("wear ship")
    w.run(1300)
    wore = [e.tick - start for e in w.log if e.tick >= start and e.kind == "ship.wore"]
    assert len(wore) == 1 and abs(wore[0] - 970) <= 970 / 6, wore
    assert wore[0] > 900  # past the wear's limit, her mizen's change in hand
    assert not [e for e in w.log if e.tick >= start and e.kind == "evolution.failed"]
    assert w.ship.dyn.tack == "larboard"
    lateens = [w.ship.sails[f"{n}.lateen"] for n in ("fore", "main", "mizzen")]
    assert all(sl.is_set for sl in lateens)
    assert {sl.lug_side for sl in lateens} == {"starboard"}  # to leeward, the new lee


def test_her_mizen_is_hauled_aft_in_stays_and_eased_as_her_head_crosses_the_wind():
    """A1b (Xeb-D §5; JUDGEMENT on the act, the spanker's 'ease off' carried to her mizen), a
    state and her report's question 2, ruled (a) at the lead's nudge 178 and built in the
    engine's tack-reading hash: by the wind under plain sail her mizen is trimmed at about 22
    degrees; at "helm's a-lee" it is hauled aft, to 8; as her head crosses the wind, with no head
    sail set, it is eased right off on the new lee, to 85, at 82 s, and stays eased as she pays
    off, 167 s, until its yard is shifted round its mast (her three begun together at 84 s, the
    mizen's done first, at 250), when it is drawn full and by, to 24.3. She comes out full and by,
    66.1 degrees off at 600 s. Old, before the hash: eased for one second, at 74 s, and drawn
    again by the tack's own trim as its yard swing ended at once (`TackScript`,
    "let_go_and_haul"), 67.5 degrees off at 600 s."""
    from tests.test_known_truths import make, off_wind, settle

    w = make(HER, 292.5, 15.0, 5.0, seed=7)
    settle(w, ["call all hands", "set plain sail", "trim sails"], sail_wait=1800, ticks=600)
    mizen = w.ship.sails["mizzen.lateen"]
    before = math.degrees(mizen.sheet_angle)
    start = w.clock.tick
    w.submit("tack ship")
    angles = []
    for _ in range(600):
        w.tick()
        angles.append(round(math.degrees(mizen.sheet_angle), 1))
    assert before == pytest.approx(21.7, abs=1.0)
    assert angles[0] == 8.0  # hauled aft at "helm's a-lee"
    eased = [i for i, a in enumerate(angles) if a > 60.0]
    assert eased == list(range(eased[0], eased[-1] + 1))  # once, eased as she pays off
    assert abs(eased[0] - 82) <= 12 and {angles[i] for i in eased} == {85.0}
    assert abs(len(eased) - 167) <= 167 / 6
    steps = [e for e in w.log if e.tick > start and e.kind == "evolution.step"]
    shifted = [e.tick - start for e in steps if (e.text or "").startswith("Shifted the mizen")]
    assert shifted == [eased[-1] + 2]  # drawn as its yard is shifted round its mast
    assert angles[eased[-1] + 1] == 24.3 == angles[-1]
    assert w.ship.dyn.tack == "larboard" and 62.0 <= off_wind(w) <= 73.0


def test_her_heave_to_is_refused_in_words():
    """Xeb-D §5 (the engine's `LATEENS_WILL_NOT_LIE_TO`): under her lateens alone she has no
    head sail to haul to windward and no topsail to lay aback, and `heave to` is refused in
    words that name the order that serves, `scud`; given next, she bears up and scuds, read by her
    head and her way and not by the line (measured: 163 degrees off at 3.7 knots at 150 s, 165 at
    3.2 at 300 and at 600; the line alone was asserted till the lead's nudge 306). Old, before the
    engine's words' follow-up: "... there is no sail to bring her to." and nothing named (her
    report, §38.5, finding 3)."""
    from tests.test_known_truths import knots, make, off_wind, settle

    w = make(HER, 292.5, 15.0, 5.0, seed=7)
    settle(w, ["call all hands", "set plain sail", "trim sails"], sail_wait=1800, ticks=600)
    t0 = w.clock.tick
    w.submit("heave to")
    w.run(60)
    said = [e.text for e in w.log if e.tick >= t0 and e.kind == "order.rejected"]
    assert said == [
        "Order not carried out ('heave to'): She will not lie to under her lateens: there is no "
        "sail to bring her to; 'scud' runs her before the wind instead."
    ]
    assert not [e for e in w.log if e.tick >= t0 and e.kind == "ship.hove_to"]
    t1 = w.clock.tick
    assert w.submit("scud").kind == "order.accepted"
    w.run(300)
    assert [e for e in w.log if e.tick >= t1 and e.kind == "ship.scudding"]
    assert off_wind(w) >= 150.0 and knots(w) >= 2.5 and w.ship.dyn.u > 0.0


# ---------------------------------------------------------------------------
# Truths 7-1020 and 7-1021: the gale's refusal on her own two files (carried fault 137)
# ---------------------------------------------------------------------------

# The refusal at her last lateen, on the gale's road of `tests/test_shorten_sail_refusal.py`: her
# small lateens named first, each to be bent in its large one's place, then `scud`, which bears her
# up under it, and the order that takes it in; and the refusal after the first shift, the wind then
# on her quarter, so with no `scud`. Old, on the words' hash c8934de7: her last was her mizen, and
# both lines named "the mizzen lateen", 'take in the mizzen lateen' and no `scud`
XEBEC_LAST_SAIL = (
    "Order not carried out ('reduce sail'): Could not shorten sail: the fore lateen is the last "
    "sail she has set, and 'shorten sail' leaves it on her; her sail room holds the small "
    "foresail, the small mainsail and the small mizen, each to be bent in its large one's place: "
    "'shift the mainsail for the small mainsail' shifts it; 'scud' runs her before the wind under "
    "the fore lateen; 'take in the fore lateen' takes it in."
)
XEBEC_LAST_SAIL_SHIFTED = (
    "Order not carried out ('reduce sail'): Could not shorten sail: the fore lateen is the last "
    "sail she has set, and 'shorten sail' leaves it on her; her sail room holds the small "
    "foresail and the small mizen, each to be bent in its large one's place: 'shift the foresail "
    "for the small foresail' shifts it; 'take in the fore lateen' takes it in."
)


def _off_and_way(w) -> tuple[float, float]:
    """How far her head lies off the wind, in degrees, and her way in knots, astern negative."""
    dyn = w.ship.dyn
    off = abs(units.relative_bearing(dyn.heading, w.wind.direction_from))
    return math.degrees(off), units.ms_to_knots(dyn.u)


@pytest.mark.parametrize("path", [HER, TRADER], ids=["xebec", "merchant-xebec"])
def test_truth_7_1020_7_1021_each_xebec_is_told_her_last_lateen_and_the_order_that_serves(path):
    """Truths 7-1020 (the King's) and 7-1021 (the trader), her own two files, as the polacre's
    7-744 and 7-745: in 35 knots, her main lateen and then her mizen taken in by name (the gale's
    own reduction took them in so until A8: truths 7-1194 and 7-1195 have its road now), she is
    under her fore lateen, the sail she bears away under (the lead's nudges 307 and 315): 110 and
    114 degrees off the wind and 7.2 knots ahead, heeled 17 and 16 degrees. `reduce sail` is refused
    there. The refusal says it is the last sail she has set and that `shorten sail` leaves it on
    her, and names her small lateens in her sail room, the shift of the small mainsail for the
    large, `scud`, and `take in the fore lateen`. The shift, given next, is
    carried out (measured, 1005 and 995 s: the yard lowered on deck, the mainsail unbent and the
    small one bent and furled), and the refusal after it names the foresail's shift and still `take
    in the fore lateen`; given next, that is carried out (152 and 128 s), and the refusal after it
    says she has no sail set, and names `scud`. She goes astern at no step of it.
    Old, on the words' hash (c8934de7): her fore came in second and her mizen was her last, under
    which she lay 71 to 78 degrees off and went astern at 1.3 to 1.9 knots, and the truth read no
    way of hers; the shift took 944 and 945 s; the last refusal, "there is nothing in this ship it
    applies to.". Before the words hash, on the same road, the first `reduce sail` was refused with
    her three lateens standing and nothing named: "Could not shorten sail: there is nothing in this
    ship it applies to." (carried fault 137, as her report's §20 met it on her gale day)."""
    from tests.test_shorten_sail_refusal import (
        REFUSED,
        _carried_out,
        _named_serves,
        _under_her_last_lateen,
    )

    world, refused = _under_her_last_lateen(ROOT / path)
    assert refused == XEBEC_LAST_SAIL, refused
    assert [sid for sid, sl in world.ship.sails.items() if sl.is_set] == ["fore.lateen"]
    taken_in = [e.text for e in world.log.all() if e.kind == "sail.taken_in"]
    assert taken_in == [
        "Took in the mainsail; brailed up to its yard.",
        "Took in the mizen; brailed up to its yard.",
    ]
    off, way = _off_and_way(world)
    assert 90.0 < off < 135.0 and way > 5.0, (off, way)
    n0 = len(world.log.all())
    _carried_out(world, "shift the mainsail for the small mainsail", most=1800)
    shifted = [e.text for e in world.log.all()[n0:] if e.kind == "sail.shifted"]
    assert len(shifted) == 1 and shifted[0].startswith(
        "Shifted the mainsail; the small mainsail bent"
    ), shifted
    world.run(120)
    refused = world.submit("reduce sail").text
    assert refused == XEBEC_LAST_SAIL_SHIFTED, refused
    assert _off_and_way(world)[1] > 5.0, _off_and_way(world)
    assert _named_serves(world, refused) == "take in the fore lateen"
    world.run(120)
    assert _off_and_way(world)[1] > 0.0, _off_and_way(world)
    after = world.submit("reduce sail")
    assert after.text == REFUSED + "she has no sail set; 'scud' runs her before the wind.", (
        after.text
    )


def _till_her_sail_work_is_done(world, most: int = 4500) -> tuple[int, float]:
    """Runs her till no work is left on her sails but their trim: its seconds, and the least way
    she had meanwhile, in knots."""
    least, handled = 99.0, ("trim_lateen_sheet",)
    for s in range(1, most + 1):
        world.tick()
        least = min(least, units.ms_to_knots(world.ship.dyn.u))
        runner = world.ship.extra["evolutions"]
        work = [i for i in runner.instances if i.subject_id in world.ship.sails]
        if not [i for i in work if i.evo.id not in handled]:
            return s, least
    raise AssertionError(f"not done in {most} s")


def _full_and_by_under_plain_sail(path: str, knots: float, gusts: float = 0.3):
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=knots,
        gustiness=gusts,
        ship_heading_deg=90.0,
        ship_speed_kn=4.0,
    )
    world = make_world(7, str(ROOT / path), scenario)
    world.submit("set plain sail")
    world.run(900)
    world.submit("steer full and by")
    world.run(300)
    return world


def _up(world) -> list[str]:
    return sorted(sid for sid, sl in world.ship.sails.items() if sl.is_set)


SMALL = ["fore.small_lateen", "main.small_lateen", "mizzen.small_lateen"]


@pytest.mark.slow
@pytest.mark.parametrize("path", [HER, TRADER], ids=["xebec", "merchant-xebec"])
def test_truth_7_1194_7_1195_she_shortens_sail_by_her_small_lateens_and_keeps_her_way(path):
    """Truths 7-1194 (the King's) and 7-1195 (the trader): the gale rising on her kept full and by,
    in gusts of three tenths, `shorten sail` given at each step. She does not reef her lateens; she
    shifts them for smaller (Falconer 1769, XEBEC; Fincham 1859 p. 60). In 30 knots her mainsail is
    shifted for the small one; in 35 her foresail and her mizen, one at a time, her mizen brailed up
    while the foresail is off her; in 40 her small mainsail comes in and in 45 her small mizen; and
    at her small foresail the order is refused and `scud` named, which runs her before it. She is
    never aback and never under four knots. Old: in 35 knots the first two orders took in her main
    lateen and her mizen and the third was refused; and her three shifted at once, as they could be,
    she lay without a sail for eighteen minutes."""
    world = _full_and_by_under_plain_sail(path, 25.0)
    n0 = len(world.log.all())
    steps = (
        (30.0, ["fore.lateen", "main.small_lateen", "mizzen.lateen"]),
        (35.0, SMALL),
        (40.0, ["fore.small_lateen", "mizzen.small_lateen"]),
        (45.0, ["fore.small_lateen"]),
    )
    for knots, stands in steps:
        world.wind.base_speed = units.knots_to_ms(knots)
        assert world.submit("shorten sail").kind == "order.accepted", knots
        _seconds, least = _till_her_sail_work_is_done(world)
        assert _up(world) == stands and least > 4.0, (knots, _up(world), least)
    refused = world.submit("shorten sail").text
    assert "the fore small lateen is the last sail she has set" in refused, refused
    assert not [e.text for e in world.log.all()[n0:] if e.kind == "ship.aback"]
    assert world.submit("scud").kind == "order.accepted"
    world.run(600)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 5.0, (off, way)


@pytest.mark.slow
@pytest.mark.parametrize("path", [HER, TRADER], ids=["xebec", "merchant-xebec"])
def test_truth_7_1196_the_gale_over_plain_sail_shifts_her_large_lateens_back(path):
    """Under her small lateens in 15 knots, `set plain sail` shifts her large ones for them, her
    mainsail first and one at a time, and she goes ahead the whole while. Old: refused, "the fore
    lateen is unbent; there is no sail on the yard. Bend one first", and a captain by the rules who
    had shortened sail so stayed under them for good."""
    world = _full_and_by_under_plain_sail(path, 25.0)
    assert world.submit("shift the lateens for the small lateens").kind == "order.accepted"
    _seconds, least = _till_her_sail_work_is_done(world, 6000)
    assert _up(world) == SMALL and least > 2.0, (_up(world), least)
    world.wind.base_speed = units.knots_to_ms(15.0)
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("set plain sail").kind == "order.accepted"
    _seconds, least = _till_her_sail_work_is_done(world, 6000)
    assert _up(world) == ["fore.lateen", "main.lateen", "mizzen.lateen"] and least > 1.0, least
    shifted = [e.text for e in world.log.all()[n0:] if e.kind == "sail.shifted"]
    assert [text.split(";")[0] for text in shifted] == [
        "Shifted the small mainsail",
        "Shifted the small foresail",
        "Shifted the small mizen",
    ]


@pytest.mark.slow
@pytest.mark.parametrize("off", [70, 90])
def test_truth_7_1197_on_a_course_near_the_wind_she_is_kept_full_while_her_foresail_is_off(off):
    """Steered 70 and 90 degrees off the wind in 35 knots, her suit shifted for the small one: she
    is kept full and by while the foresail is off her, goes ahead the whole while, and is given her
    course again when it is set. Held to her course she griped up through the wind and lay going
    astern for thirteen minutes, at two to three knots."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=35.0,
        gustiness=0.3,
        ship_heading_deg=float(off),
        ship_speed_kn=4.0,
    )
    world = make_world(7, str(ROOT / HER), scenario)
    world.submit("set plain sail")
    world.run(900)
    world.submit(f"steer {off}")
    world.submit("trim sails")
    world.run(600)
    n0 = len(world.log.all())
    assert world.submit("shift the lateens for the small lateens").kind == "order.accepted"
    _seconds, least = _till_her_sail_work_is_done(world, 6000)
    assert _up(world) == SMALL and least > 3.0, (_up(world), least)
    said = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.step"]
    course = units.format_heading(units.deg_to_rad(float(off)))
    kept = f"Keep her full and by while the foresail is off her; {course} is her course again when"
    assert sum(text.startswith(kept) for text in said) == 1, said
    assert f"Steer {course} again." in said
    world.run(900)
    lies = units.rad_to_deg(units.wrap_pi(world.ship.dyn.heading - units.deg_to_rad(float(off))))
    assert abs(lies) < 5.0, lies


@pytest.mark.slow
@pytest.mark.parametrize("knots, hers, brigs", [(15.0, 0.71, 0.77), (25.0, 0.78, 0.87)])
def test_truth_7_1198_before_the_wind_she_loses_more_of_her_best_than_the_brig(knots, hers, brigs):
    """Truth 7-1198, her design's X3: a lateen is the worst sail of all before the wind in a sea
    (Forfait 1788 p. 129; Fincham 1843 p. 59). Each ship sailed under plain sail, her way dead
    before the wind over the best she makes abeam or a little abaft. In eight knots the two are
    alike (0.69). The far ships' table (`polar_of`) has it the other way, 0.771 to the brig's 0.723
    in 15 knots, and is left so (docs/dev/TuningNotes.md, "Package 90, step A8")."""

    def way(path: str, off: float) -> float:
        scenario = Scenario(
            wind_from_deg=0.0,
            wind_speed_kn=knots,
            gustiness=0.0,
            ship_heading_deg=off,
            ship_speed_kn=4.0,
        )
        world = make_world(7, str(ROOT / path), scenario)
        world.submit("set plain sail")
        world.run(900)
        world.submit(f"steer {off:.0f}")
        world.submit("trim sails")
        world.run(1200)
        ways = []
        for _ in range(300):  # she surges before the wind
            world.tick()
            ways.append(units.ms_to_knots(world.ship.dyn.u))
        return sum(ways) / len(ways)

    def share(path: str) -> float:
        return way(path, 179.0) / max(way(path, off) for off in (90.0, 100.0, 110.0))

    xebec, brig = share(HER), share("data/ships/brig.yaml")
    assert xebec == pytest.approx(hers, abs=0.02) and brig == pytest.approx(brigs, abs=0.02)
    assert xebec < brig - 0.03, (xebec, brig)


def test_while_her_lateens_are_shifted_shorten_sail_names_the_one_that_comes_in_at_once():
    """The wind rising faster than she can shift: `reduce sail` at 30 knots, and twice again within
    ten minutes. The second has her foresail and mizen follow her mainsail, which is in its gear by
    then: she is never without a sail set. The third is refused, says what is being shifted, and
    names the order that takes one in at once, which given next is carried out while the others go
    on. Never her foresail, the sail she bears away under."""
    world = _full_and_by_under_plain_sail(HER, 25.0, 0.0)
    world.wind.base_speed = units.knots_to_ms(30.0)
    for _ in range(2):
        assert world.submit("reduce sail").kind == "order.accepted"
        world.run(300)
    refused = world.submit("reduce sail").text
    assert refused == (
        "Order not carried out ('reduce sail'): Could not shorten sail: the foresail, the mainsail "
        "and the mizen are being shifted already, the foresail and the mizen waiting their turn; "
        "'take in the mizen' takes it in meanwhile."
    ), refused
    assert world.submit("take in the mizen").kind == "order.accepted"
    world.run(240)
    assert not world.ship.sails["mizzen.lateen"].is_set and world.ship.sails["fore.lateen"].is_set
    for _ in range(3600):
        world.tick()
        assert _up(world), world.clock.tick
    assert _up(world) == ["fore.small_lateen", "main.small_lateen"]


# Found by playing her roughly: a wind that wandered from 12 to 42 knots, and orders at random.


def _keeps_her_way(world, seconds: int, least: float = 0.0) -> None:
    """Run on, a sail set and no sternway on her at any second, and never two bent in one place."""
    ship = world.ship
    for _ in range(seconds):
        world.tick()
        assert _up(world), world.clock.tick
        assert units.ms_to_knots(ship.dyn.u) > least, (world.clock.tick, _up(world))
        for mast in ("fore", "main", "mizzen"):
            bent = [ship.sails[f"{mast}.{kind}"] for kind in ("lateen", "small_lateen")]
            assert sum(sl.state is not SailState.UNBENT for sl in bent) < 2, (
                mast,
                world.clock.tick,
            )


@pytest.mark.slow
def test_her_mainsails_sheet_is_eased_while_its_own_shift_waits():
    """Her foresail shifted by name, and `reduce sail` four minutes after: her mainsail's shift
    waits its turn, and the watch eases its sheet the while. Left flat, it held her in irons going
    astern for nineteen minutes."""
    world = _full_and_by_under_plain_sail(HER, 17.0)
    assert world.submit("shift the foresail for the small foresail").kind != "order.rejected"
    world.run(250)
    n0 = len(world.log.all())
    world.submit("reduce sail")
    _keeps_her_way(world, 3600)
    # eased and not hauled while the shift waits: a haul begun then waited, was let go and begun
    # again, and "'Trim the mainsail' will follow ..." was said at every second of three minutes
    waits = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.waiting"]
    assert len(waits) < 8, waits[:9]


@pytest.mark.slow
def test_fallen_off_while_her_mainsail_is_shifted_her_mizen_is_brailed_all_the_same():
    """Steered 70 degrees off the wind, she falls off to 140 under her foresail and mizen while the
    mainsail is off her. When the foresail's turn comes the wind is on her quarter by her head, and
    not by her course: her mizen is brailed up for it. Read by her head, it was left, and she
    griped up into irons for fourteen minutes."""
    world = _full_and_by_under_plain_sail(HER, 20.0)
    world.submit("steer 70")
    world.submit("trim sails")
    world.run(300)
    for _ in range(2):
        assert world.submit("reduce sail").kind == "order.accepted"
        _keeps_her_way(world, 300)
    _keeps_her_way(world, 4500)
    assert "Brailed up the mizen." in [e.text for e in world.log.all()]
    assert _up(world) == SMALL


@pytest.mark.slow
def test_plain_sail_given_while_she_shortens_calls_off_the_shifts_that_wait():
    """Her mainsail in hand and the two others waiting, `set plain sail`: the two are belayed, her
    large foresail and mizen stand, and the small mainsail is shifted back by the next. Before, each
    lateen had two orders waiting for it, and the large mizen was set beside the small one. And the
    other way about: `reduce sail` while the large ones wait to be bent leaves her the small."""
    world = _full_and_by_under_plain_sail(HER, 25.0)
    world.submit("shift the lateens for the small lateens")
    _keeps_her_way(world, 300)
    n0 = len(world.log.all())
    world.submit("set plain sail")
    world.run(2)
    said = [e.text for e in world.log.all()[n0:] if e.kind == "work.belayed"]
    assert len(said) == 1 and "shifting the foresail" in said[0] and "the mizen" in said[0], said
    _keeps_her_way(world, 1800)
    assert _up(world) == ["fore.lateen", "main.small_lateen", "mizzen.lateen"]
    world.submit("shift the lateens for the small lateens")
    _keeps_her_way(world, 4500)
    assert _up(world) == SMALL
    world.submit("set plain sail")
    _keeps_her_way(world, 300)
    n0 = len(world.log.all())
    world.submit("reduce sail")
    world.run(2)
    said = [e.text for e in world.log.all()[n0:] if e.kind == "work.belayed"]
    assert said and "shifting the small foresail" in said[0], said
    # the mainsail's was begun, and ends; the small one follows it by the same order
    _keeps_her_way(world, 3300)
    shifted = [e.text.split(";")[0] for e in world.log.all()[n0:] if e.kind == "sail.shifted"]
    assert shifted == ["Shifted the small mainsail", "Shifted the mainsail"]
    assert _up(world) == SMALL


@pytest.mark.slow
def test_called_off_with_her_great_mainsail_up_she_is_shortened_by_the_same_order():
    """Her large mainsail set again and the others waiting to follow, `reduce sail`: they are called
    off, and the mainsail is shifted for the small one. Only called off, it was left up between two
    small sails, and she griped up with it."""
    world = _full_and_by_under_plain_sail(HER, 20.0)
    world.submit("shift the lateens for the small lateens")
    _till_her_sail_work_is_done(world, 6000)
    world.submit("set plain sail")
    while not world.ship.sails["main.lateen"].is_set:
        _keeps_her_way(world, 1)
    _keeps_her_way(world, 60)
    world.submit("reduce sail")
    # the foresail's shift was begun, and ends; it comes down again by the same order
    _keeps_her_way(world, 6000)
    assert _up(world) == SMALL


def test_a_sheet_the_shift_has_hauled_is_the_watchs_to_tend_again():
    """Set for a wind on the beam and then kept full and by, the new sail's sheet is hauled in with
    the others: taken for a sheet other hands had eased, it was left, and she lay in irons under one
    sail wide and two flat."""
    world = _full_and_by_under_plain_sail(HER, 20.0, 0.0)
    world.submit("steer 90")
    world.submit("trim sails")
    world.submit("shift the mizen for the small mizen")
    world.run(1500)
    assert world.ship.sails["mizzen.small_lateen"].is_set
    world.submit("steer full and by")
    world.run(600)
    angles = [units.rad_to_deg(sl.sheet_angle) for sl in world.ship.sails.values() if sl.is_set]
    assert len(angles) == 3 and max(angles) - min(angles) < 5.0, angles
    assert world.ship.extra["hull"].extra["hauled_for_helm"]["others"] == []


@pytest.mark.slow
def test_a_sail_still_being_bent_is_shifted_when_it_stands_and_not_over_the_work():
    """`set plain sail`, and the foresail ordered shifted for the small one again while it is being
    bent in its place: the second waits for the first. Begun at once, the two went on together on
    one yard, and her foresail came off her with her mizen and mainsail standing."""
    world = _full_and_by_under_plain_sail(HER, 25.0)
    world.submit("shift the lateens for the small lateens")
    _till_her_sail_work_is_done(world, 6000)
    world.submit("set plain sail")
    while world.ship.sails["fore.lateen"].state is SailState.UNBENT:
        _keeps_her_way(world, 1)
    assert not world.ship.sails["fore.lateen"].is_set
    n0 = len(world.log.all())
    assert world.submit("shift the foresail for the small foresail").kind != "order.rejected"
    _keeps_her_way(world, 2)
    said = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.waiting"]
    assert any("will follow 'shift the small foresail'" in text for text in said), said
    _keeps_her_way(world, 4500)
    assert _up(world) == ["fore.small_lateen", "main.lateen", "mizzen.lateen"]


@pytest.mark.slow
def test_work_that_waits_keeps_no_hand_from_the_pin_while_her_foresail_is_off():
    """Her foresail being shifted and `take in the mainsail` waiting for hands, the mainsail's sheet
    is eased the while. Left to the work that waited, it held her in irons for eighteen minutes:
    the trader, her eighteen hands all told at the shift."""
    world = _full_and_by_under_plain_sail(TRADER, 20.0)
    world.submit("take in the mizen")
    world.run(300)
    world.submit("shift the foresail for the small foresail")
    while world.ship.sails["fore.lateen"].is_set:
        _keeps_her_way(world, 1)
    world.submit("take in the mainsail")
    world.run(2)
    work = world.ship.extra["evolutions"].instances
    if any(i.waiting and i.evo.id == "take_in_lateen" for i in work):
        for _ in range(900):
            world.tick()
            assert world.ship.dyn.u > 0.0, world.clock.tick


@pytest.mark.slow
def test_the_traders_few_hands_at_the_shift_the_deck_is_not_told_of_it_at_every_second():
    """Her foresail being shifted, the watch's haul of the mainsheet waited for hands who were at
    it, was let go and begun again: "Not hands enough on deck to trim the mainsail; the watch is
    shifting the foresail.", three hundred times in five minutes."""
    world = _full_and_by_under_plain_sail(TRADER, 20.0)
    n0 = len(world.log.all())
    world.submit("shift the lateens for the small lateens")
    _keeps_her_way(world, 5400)
    said = [(e.text, e.tick // 300) for e in world.log.all()[n0:]]
    often = max(said, key=said.count)
    assert said.count(often) <= 8, (often, said.count(often))


@pytest.mark.slow
def test_under_her_small_foresail_alone_set_plain_sail_sets_the_others_before_it_is_shifted():
    """The trader under her small foresail, her large mainsail and mizen bent and furled. Shifted
    first, with her few hands all at it, it left her bare for twenty minutes in 41 knots."""
    world = _full_and_by_under_plain_sail(TRADER, 20.0)
    world.submit("shift the foresail for the small foresail")
    _till_her_sail_work_is_done(world, 3000)
    for order in ("take in the mizen", "take in the mainsail"):
        world.submit(order)
        world.run(300)
    assert _up(world) == ["fore.small_lateen"]
    assert world.submit("set plain sail").kind == "order.accepted"
    _keeps_her_way(world, 2700, least=-0.5)
    assert _up(world) == ["fore.lateen", "main.lateen", "mizzen.lateen"]


def test_a_mizen_brailed_for_the_shift_and_then_taken_in_by_order_stays_in():
    """Brailed up while the foresail is shifted, it would be set again with that: ordered taken in
    meanwhile, it stays in, and the deck is told so. `set the mizen` there says how it is."""
    world = _full_and_by_under_plain_sail(HER, 25.0, 0.0)
    world.submit("shift the foresail for the small foresail")
    world.run(240)
    assert world.ship.sails["mizzen.lateen"].state is SailState.IN_THE_GEAR
    text = world.submit("set the mizen").text
    assert "is brailed up while the fore lateen is shifted, and is set again after it" in text, text
    world.submit("take in the mizen")
    world.run(1800)
    assert _up(world) == ["fore.small_lateen", "main.lateen"]


def test_the_only_sail_she_has_shifted_by_name_she_is_told_of_bare_poles():
    """The player's own order, and taken; its first line says what it costs."""
    from tests.test_shorten_sail_refusal import _under_her_last_lateen

    world, _refused = _under_her_last_lateen(ROOT / HER)
    n0 = len(world.log.all())
    world.submit("shift the foresail for the small foresail")
    world.run(5)
    said = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.started"]
    bare = " She has no other sail set, and lies under bare poles till it is done."
    assert said and said[0].endswith(bare), said


def test_her_last_lateen_is_never_shifted_from_under_her():
    """Her main lateen and her mizen in and the small mainsail bent, furled: `reduce sail` does not
    shift the foresail, which would leave her bare the twenty minutes of it. It is refused, and the
    orders that serve are named, as they were."""
    from tests.test_shorten_sail_refusal import _carried_out, _under_her_last_lateen

    world, _refused = _under_her_last_lateen(ROOT / HER)
    _carried_out(world, "shift the mainsail for the small mainsail", most=1800)
    assert world.submit("reduce sail").kind == "order.rejected"
    assert _up(world) == ["fore.lateen"]


@pytest.mark.parametrize("path", [HER, TRADER], ids=["xebec", "merchant-xebec"])
def test_scud_named_at_her_last_lateen_runs_her_before_the_gale(path):
    """`scud`, as the refusal at her last lateen names it, given next: she is before the wind under
    her fore lateen, the wind on her quarter, going ahead (measured in 15 minutes: 165 degrees off
    and 7.3 and 7.2 knots). Read by her head and her way, not by the line (nudge 306): under her
    mizen, her last until the engine's follow-up, she was told the same line at 90 degrees off,
    going astern."""
    from tests.test_shorten_sail_refusal import _under_her_last_lateen

    world, refused = _under_her_last_lateen(ROOT / path)
    assert "'scud' runs her before the wind under the fore lateen" in refused, refused
    assert world.submit("scud").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 5.0, (off, way)


# ---------------------------------------------------------------------------
# Truth 7-1022: coming to an anchor, a whole-lateen ship's lateens come in (carried fault 181)
# ---------------------------------------------------------------------------

# Each committed file with a whole lateen, and what she is told as she rounds to, under her plain
# sail in 12 knots: her own sails, those that come in and no others
ROUNDS_TO = {
    "xebec": "Brail up the foresail and the mainsail.",
    "merchant-xebec": "Brail up the foresail and the mainsail.",
    "tartane": "Clew up the topsail; haul down the jib; brail up the mainsail.",
    "coastguard-tartane": "Clew up the topsail; haul down the jib; brail up the mainsail.",
    "polacre": "Clew up the main topsail and the mizen topsail; haul down the jib; brail up the "
    "foresail.",
    "polacre-of-war": "Clew up the main topsail and the mizen topsail; haul down the jib; brail up "
    "the foresail.",
    "brig": "Let go the topsail sheets; clew up; haul down the jib.",  # no whole lateen: as ever
}


@pytest.mark.parametrize("name", sorted(ROUNDS_TO))
def test_truth_7_1022_coming_to_an_anchor_her_lateens_come_in_as_she_is_told(name):
    """Truth 7-1022 (carried fault 181, the lead's nudge 306): in Groix road in 12 knots, full and
    by under plain sail, `come to an anchor`. As she rounds to she is told the sails that come in,
    and at that tick no sail but her mizen lateen stands; it brings her head to the wind, and she
    lets go with her way off and her head within three points of the wind; it is brailed up as her
    cable is veered; and at "Brought up. Stations for furling sail" nothing is set. Each line is
    read beside her sails, her head and her way. Before, each was told "Let go the topsail sheets;
    clew up; haul down the jib.", and her lateens, all three of the xebec's, stayed set through the
    let-go and "Brought up" to the furl's end, some 20 minutes on. A ship with no whole lateen is
    told what she was."""
    from freesail import units
    from tests.test_ports import GROIX_ROAD, world_at

    w = world_at(
        GROIX_ROAD,
        ship=f"data/ships/{name}.yaml",
        heading=292.5,
        speed=4.0,
        chart="atlantic-east",
    )
    for order in ("call all hands", "set plain sail"):
        w.submit(order)
    w.run(660)
    for order in ("full and by", "trim sails"):
        w.submit(order)
    w.run(420)
    n0 = len(w.log.all())
    assert w.submit("come to an anchor").kind != "order.rejected"
    seen: dict[str, tuple[set[str], float, float]] = {}
    for _ in range(1500):
        w.tick()
        for e in w.log.all()[n0:]:
            if e.kind in ("evolution.step", "ship.anchored"):
                off = abs(units.relative_bearing(w.ship.dyn.heading, w.wind.direction_from))
                sails = {sid for sid, sl in w.ship.sails.items() if sl.is_set}
                way = units.ms_to_knots(w.ship.dyn.u)
                seen.setdefault(e.text, (sails, math.degrees(off), way))
        n0 = len(w.log.all())
        if any(line.startswith("Brought up. Stations") for line in seen):
            break
    (told,) = [line for line in seen if "Helm down for" in line]
    assert told == f"{ROUNDS_TO[name]} Helm down for SW."
    lateens = {sid for sid, sl in w.ship.sails.items() if sl.cls == "lateen" and not sl.cut_at_mast}
    assert seen[told][0] & lateens == ({"mizzen.lateen"} if lateens else set())
    if not lateens:
        return
    assert seen[told][0] == {"mizzen.lateen"}
    (let_go,) = [line for line in seen if " let go in " in line]
    _, off, way = seen[let_go]
    assert off <= 34.0 and abs(way) <= 0.5, (off, way)
    (veered,) = [line for line in seen if line.startswith("Veered to")]
    assert veered.endswith("; brail up the mizen.") and seen[veered][0] == set()
    (brought_up,) = [line for line in seen if line.startswith("Brought up. Stations")]
    assert seen[brought_up][0] == set()


@pytest.mark.parametrize("name", ["xebec", "privateer xebec", "merchant xebec"])
def test_the_lookout_names_the_nearest_sail_made_out_a_xebec_by_her_rig(name):
    """The lead's nudge 311, as the polacre's line before hers (nudge 177): "the xebec" names the
    nearest sail made out a xebec, a nearer brig not being she, and names none till one is made
    out. The words read with no World in hand, as the rules-based captain reads them to order `chase
    the xebec` (`_chase_order`); before her line in the lookout's rig words they named none, and
    the captain ordered `give chase`, after the nearest stranger."""
    from freesail.world.chart import Feature, Sighting
    from freesail.world.lookout import Lookout

    look = Lookout(chart=None)
    brig = Feature("sail:brig", "sail", "a sail", 50.0, -4.0)
    her = Feature("sail:her", "sail", "a sail", 50.1, -4.1)
    look.sightings = [Sighting(brig, 90.0, 2000.0, "sail"), Sighting(her, 180.0, 6000.0, "sail")]
    assert look.find("the xebec") is None
    look._sail_known = {"sail:brig": "a brig", "sail:her": S.DESCRIPTIONS[name]["rig"]}
    assert look.find("the xebec").feature is her
    assert look.find("the brig").feature is brig
