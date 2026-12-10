"""Package 90, the polacre: her two files, `data/ships/polacre.yaml` (the trader *San Antonio*,
sixteen, unarmed by default and the armed trader's six long 6-pounders) and
`data/ships/polacre-of-war.yaml` (the Spanish navy's *Angel de la Guarda*, seventy-one, the San
Josef's fourteen brass guns of 1800 by default and her own ten of 1818 beside them), one hull in
two files, written by `tools/ships/polacre.py` (docs/design/Design-Ship-Polacre.md, Pol-D; her
measuring, docs/design/ships-design/pages-polacre.md, PP; docs/design/Plan-Package90.md §7.1,
§8.2).

Her truths, 7-720 to 7-725 (the plan's table; Pol-D §14's P1 to P6), are written here under
their numbers where they hold on the tree as it stands, each a state: 7-720 (P1, her particulars
hold their sources), 7-722 (P3, hove to within truth 12's band), 7-723 (P4, "amener en paquet"),
7-724 (P5) for her wear, her lateens changed and left, and 7-725 (P6, a pole mast lost is a whole
mast lost). 7-721 (P2, a point nearer the wind than a brig of her size) stays drafted in her
design: it waits on A8, which tunes the lateen row, as the tartane's 7-682 does; her polar is
recorded beside the merchant brig's here, not pinned to a point nearer. 7-724's tack waits on the
engine: she misses stays, her main's yards, her head yards by `head_and_after_yards`, held aback
abaft her centre of lateral resistance while her mizen topsail's yard swings (her report, for
the lead).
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

from freesail.core.rng import Rng
from freesail.crew import hands
from freesail.crew.model import Watch
from freesail.crew.muster import muster
from freesail.evolutions.registry import load_directory
from freesail.evolutions.scripts import after_gaff_sails, head_and_after_yards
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


def test_her_two_files_are_one_hull_and_one_rig():
    """Pol-D decision 1: one class in two roles. The hull block, every spar and every sail are
    the same in both files; the company, the guns and the words differ."""
    trader, war = (yaml.safe_load((ROOT / p).read_text("utf-8")) for p in FILES)
    assert trader["hull"] == war["hull"]
    assert trader["spars"] == war["spars"] and trader["sails"] == war["sails"]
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
    yards Forfait's in her length (Table IV column 3 and Table 1: PP §5.2) and her masts his,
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
    waterline Chapman's pinks' Cw 0.80 and her midship section to the rabbet his Cm 0.77, each
    within 0.01; every port triple within 0.05 m of the drawn side (her own lines, never the
    drawing: Build-Ships.md §5.0 principle 8), on both files."""
    _, stderr = built
    for w in ("polacre", "polacre-of-war"):
        (drawn,) = [ln for ln in _report(stderr, f"{w}: the hull as drawn") if "displacement" in ln]
        a, b, pct = re.search(
            r"displacement (\d+) t against the filed (\d+) t \(([-+]\d+)%\)", drawn
        ).groups()
        assert abs(int(a) - int(b)) <= 0.01 * int(b) and abs(int(pct)) <= 1, drawn
        (coeffs,) = _report(stderr, f"{w}: her waterline's Cw")
        cw, cm_ = (
            float(x)
            for x in re.search(r"Cw ([0-9.]+) .* Cm to the rabbet ([0-9.]+)", coeffs).groups()
        )
        assert abs(cw - 0.80) <= 0.01 and abs(cm_ - 0.77) <= 0.01, coeffs
        for line in _report(stderr, f"{w}: the hull as drawn"):
            if "ports" in line:
                gaps = [float(x) for x in re.findall(r"[-+]\d\.\d\d", line.split("by", 1)[1])]
                assert gaps and all(abs(x) <= 0.05 for x in gaps), line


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
    """Package 116 on her files: every evolution of data/evolutions/ (115), its crew line asked of
    her watch on deck alone, through the muster's own request (`crew.hands`), as the Diana's
    table is. The polacre of war's watch of 31 mans every numbered evolution; the trader's six
    are short for 28, as the merchant brig's five are for 21, and her anchor let go by a watch
    too few calls all hands (`let_go_anchor`'s `too_few: all hands`); all hands' work is 28 by
    the files in both."""
    evos = load_directory()
    assert len(evos) == 115
    for path, short in ((HER, 28), (WAR, 0)):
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
        assert len(by.get("short", set())) == short, path
        if short:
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


# ---------------------------------------------------------------------------
# Her polar beside the merchant brig's (Pol-D §10): recorded, P2 waiting on A8
# ---------------------------------------------------------------------------


def test_her_polar_as_measured_beside_the_merchant_brigs():
    """Pol-D §10: her polar on her file (`polar_of`, plain sail), recorded beside the merchant
    brig's, the brig of her size her design compares her with. Measured (2026-12-10): in 15 kn
    1.4 kn at 50 degrees, 3.0 at 60, 5.4 abeam, 5.5 at 120 and 4.9 at 150, against the brig's 2.6,
    4.3, 7.8, 7.5 and 6.3; no way at 40 degrees (0.0 against 0.1). She is the slower, by her
    plain sail of 289 m2 on 322 t against the brig's 766 on 413 (her report: her fore lateen 64 m2
    with its clew at the foot of its mast). P2, her point nearer the wind, waits on A8's tuning
    of the lateen row, as the tartane's 7-682 does: not pinned here."""
    p, brig = polar_of(HER), polar_of(BRIG)
    assert polar_of(WAR).speeds_kn == p.speeds_kn  # one hull, one rig
    at15 = {a: round(p.speed_kn(float(a), 15.0), 1) for a in (40, 50, 60, 90, 120, 150)}
    assert at15 == {40: 0.0, 50: 1.4, 60: 3.0, 90: 5.4, 120: 5.5, 150: 4.9}
    assert all(p.speed_kn(float(a), 15.0) < brig.speed_kn(float(a), 15.0) for a in (50, 90, 150))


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


# Truth 7-722 (P3), the winds run: all within truth 12's band (measured 8 to 30 kn on both files,
# her report: under 1.6 kn at +300 s and after, 54.5 to 62.0 degrees off)
HOVE_TO = [(HER, 8.0), (HER, 15.0), (HER, 25.0), (WAR, 15.0), (WAR, 25.0)]


@pytest.mark.parametrize(
    "path, wind_kn", HOVE_TO, ids=[f"{Path(p).stem}-{kn:.0f}-kn" for p, kn in HOVE_TO]
)
def test_truth_7_722_hove_to_her_main_topsail_to_the_mast_she_lies_within_truth_12s_band(
    path, wind_kn
):
    """P3 (Pol-D §14, §5.2): under plain sail by the wind, `heave to` hauls up her course, lays
    her main topsail to the mast and leaves her lateens, her mizen topsail and her jib set, and
    she lies within truth 12's band: under 1.6 kn within five minutes and for ten more 45 to 65
    degrees off, her heading steady within 15 degrees either way, hove to and never aback. Her
    lever is her centre of lateral resistance, 1.0 m before the middle (her report: at 0.5 m
    she lies 63 to 67 degrees off, at 1.25 and more she gathers sternway and comes up to 22
    degrees in 8 kn). Measured (seed 7), her speed at +300 s and her head off the wind over the
    ten minutes after: the trader 0.43 kn at 54.5 to 62.0 degrees in 8 kn, 0.87 at 58.7 to 60.4
    in 15 and 1.18 at 58.1 to 59.3 in 25; the polacre of war 0.88 at 58.9 to 60.4 in 15 and 1.26
    at 58.8 to 59.7 in 25."""
    from tests.test_known_truths import events, knots, off_wind, run

    w = _settled(path, wind_kn)
    start = w.clock.tick
    w.submit("heave to")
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
    assert events(w, "ship.hove_to", after=start)
    assert events(w, "ship.aback", after=start) == []
    sails = w.ship.sails
    assert sails["main.topsail"].backed and not sails["mizzen.topsail"].backed
    assert sails["main.course"].state.value == "in_the_gear"
    assert all(sails[s].is_set for s in ("fore.lateen", "mizzen.lateen", "jib"))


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
    began = min(e.tick for e in lines if e.kind == "evolution.started") - start
    taken = [e.tick - start for e in lines if e.kind == "sail.taken_in"]
    assert len(taken) == 2, [e.text for e in lines]
    return began, max(taken), [e.text for e in lines]


def test_truth_7_723_amener_en_paquet_her_upper_sails_lowered_onto_the_lower_yard_the_sooner():
    """P4 (Pol-D §14; Lescallier p. 371; A6, `take_in_pole`): her main topgallant and main topsail,
    her pole main's upper sails, are lowered onto the yard below and clewed up there, both in
    less time than the merchant brig, from her first hand on them, clews up hers and settles them
    on their caps. Measured (seed 7, 12 kn, ordered together): the trader, six hands to the
    topgallant and eight to the topsail while the rest brace her mizen topsail, has both in the
    gear 145 s from the order; the polacre of war, both at once, in 72 s; the merchant brig 230 s
    from her first hand to the last (her hands bracing for the first 164 s)."""
    brig_began, brig_done, _ = _paquet(BRIG)
    brig = brig_done - brig_began
    for path in FILES:
        _began, done, said = _paquet(path)
        assert done < brig, (path, done, brig)
        for sail in ("main topgallant", "main topsail"):
            lowered = f"Lowered the {sail} down onto the yard below and clewed it up there."
            assert lowered in said, (path, said)


# Truth 7-724 (P5): her wear's seconds, from the order to "Wore ship", pinned a sixth either way
# about the measure (the tartane's rule, JUDGEMENT; the lead's nudge 108). Her tack waits on the
# engine (her report: she misses stays, her main's yards held aback as head yards)
WEAR_S = {
    (HER, "wear ship"): 489,
    (HER, "wear ship and leave the lateens"): 489,
    (WAR, "wear ship"): 490,
    (WAR, "wear ship and leave the lateens"): 489,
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
    is shifted and each lies against its mast on the bad hand. Measured (seed 7): the trader wore
    in 489 s, her foresail shifted from 71 to 316 s and her mizen from 316 to 444 s, one after the
    other, her company of sixteen; left, in 489 s; the polacre of war in 490 s, both yards shifted
    together, and left in 489 s. The
    merchant brig wore in 722 s, 240 s of it before her hands were free (her report). Her tack is
    not pinned: she misses stays on the engine as it stands (her report, for the lead)."""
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
