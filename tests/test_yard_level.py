"""Package 90, A5: a yard's level read from its order on its lower mast (`Ship.yard_level`).

The engine read a yard's level from the class of the spar it hangs on (`mast` a course, `topmast` a
topsail, and up), at twelve places (docs/design/Design-Ship-Polacre.md §5.1). On a pole mast, the
mast and topmast in one stick, a topsail yard crosses the mast's own head and was a course. One
predicate now: the level of the spar it hangs on and one more for each braced yard on the same
spar below it; a square yard over a whole lateen with no braced yard below it counts the lateen
yard as its level below (JUDGEMENT, the lead's lean ruled, Plan §13.1 item 2). On every committed
file but the smack it is what the spar's class gave; her topsail becomes a topsail, so that hove to
with it set it goes to the mast as a fore-and-after's topsail does, and she lies a-try under it.
docs/dev/TuningNotes.md, "Package 90, A5 and A6".
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest
import yaml
from rig_fixtures import polacre_probe_doc, tartane_probe_doc, write_ship

from freesail import units
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.orders import verbs
from freesail.ship.loader import load_ship
from freesail.ship.parts import SailState
from tests.test_boat_files import BOATS

SHIP_FILES = sorted(Path("data/ships").glob("*.yaml"))
SPAR_LEVELS = ("mast", "topmast", "topgallant_mast", "royal_mast")


def _by_its_spar(ship, yard) -> int:
    """The level as the engine read it before A5: the class of the spar it hangs on."""
    if ship.under_bowsprit(yard):
        return -1
    parent = ship.parent_of(yard)
    return SPAR_LEVELS.index(parent.cls) if parent is not None and parent.cls in SPAR_LEVELS else 0


@pytest.mark.parametrize("path", SHIP_FILES, ids=[p.stem for p in SHIP_FILES])
def test_every_files_yard_levels_are_as_they_were_but_the_smacks_topsail(path):
    """The guard, old beside new: every braced yard of every committed file at the level the
    class of its spar gave it, the smack's topsail alone moving, 0 (a course) to 1 (a topsail):
    the one committed yard crossing a mast's own head over another (`data/ships/smack.yaml`).
    And the tartane's two files' (package 90, her builder), her topsail on her pole main over her
    tréou's yard, 0 to 1 as the smack's (old: the smack's alone, before her files). And the
    polacre's two (package 90, her builder; the name kept, as the slow tier's lists hold it): her
    main a pole, its three yards on the lower mast itself, 0, 1 and 2 where the class gave 0, 0
    and 0; her mizen a pole whose topsail yard is crossed over her mizen lateen's, 0 to 1 by the
    lead's rule (A5, a square yard over a whole lateen). Old: the smack's and the tartane's."""
    ship = load_ship(path)
    moved = {
        sp.id: (_by_its_spar(ship, sp), ship.yard_level(sp))
        for sp in ship.spars.values()
        if sp.cls == "yard" and _by_its_spar(ship, sp) != ship.yard_level(sp)
    }
    want = {"smack": {"topsail.yard": (0, 1)}}
    want.update({stem: {"main.topsail.yard": (0, 1)} for stem in ("tartane", "coastguard-tartane")})
    her_poles = {
        "main.topsail.yard": (0, 1),
        "main.topgallant.yard": (0, 2),
        "mizzen.topsail.yard": (0, 1),
    }
    want.update({stem: her_poles for stem in ("polacre", "polacre-of-war")})
    assert moved == want.get(path.stem, {})


# Every committed file's braced yards and their levels as the files stand (the lead's nudge 56):
# a table, as stage 0's `KEY_CARRIERS` is (`tests/test_probes_90.py`), held both ways. The guard
# above works the old formula again and so catches a change to the code; this catches a change
# to a file, where the formula and the level would move together. A step that adds, takes away
# or moves a committed yard moves its row here, old beside new in docs/dev/TuningNotes.md.
COMMITTED_YARD_LEVELS: dict[str, dict[str, int]] = {
    "bilander": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "main.crossjack.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "spritsail.yard": -1,
    },
    # a boat crosses no yard: her lug's is the lug's own (old: five rows, a file for five boats)
    **{boat: {} for boat in BOATS},
    "brig": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "main.royal.yard": 3,
    },
    # the Diana's (package 90, her builder): the frigate-36's twelve yards at their levels, read
    # off her file as committed. Old: no row, before her file
    "corvette-20": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "main.royal.yard": 3,
        "mizzen.topsail.yard": 1,
        "mizzen.topgallant.yard": 2,
        "mizzen.royal.yard": 3,
        "mizzen.crossjack.yard": 0,
    },
    # the tartane's two (package 90, her builder): her topsail over her tréou's yard on her pole
    # main, read off her files as committed. Old: no rows, before her files
    "coastguard-tartane": {"main.topsail.yard": 1, "main.treou.yard": 0},
    "cutter": {"square_sail.yard": 0, "topsail.yard": 1, "topgallant.yard": 2},
    "frigate-36": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "main.royal.yard": 3,
        "mizzen.topsail.yard": 1,
        "mizzen.topgallant.yard": 2,
        "mizzen.royal.yard": 3,
        "mizzen.crossjack.yard": 0,
    },
    "hermaphrodite-brig": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
    },
    "lugger": {},
    # the xebec's two (package 90, her builder): three lateen yards and no braced yard, as the
    # lugger's. Old: no rows, before her files
    "merchant-xebec": {},
    "merchant-brig": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "main.royal.yard": 3,
    },
    # the polacre's two (package 90, her builder): her pole main's course, topsail and topgallant,
    # her pole mizen's topsail over its lateen, read off her files as committed. Old: no rows
    "polacre": {
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "mizzen.topsail.yard": 1,
    },
    "polacre-of-war": {
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "mizzen.topsail.yard": 1,
    },
    "privateer-schooner": {"fore.topsail.yard": 1, "fore.topgallant.yard": 2},
    "razee-44": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "main.royal.yard": 3,
        "mizzen.topsail.yard": 1,
        "mizzen.topgallant.yard": 2,
        "mizzen.royal.yard": 3,
        "mizzen.crossjack.yard": 0,
        "spritsail.yard": -1,
    },
    "seventy-four": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "main.royal.yard": 3,
        "mizzen.topsail.yard": 1,
        "mizzen.topgallant.yard": 2,
        "mizzen.royal.yard": 3,
        "mizzen.crossjack.yard": 0,
        "spritsail.yard": -1,
        "sprit_topsail.yard": -1,
    },
    "sixty-four": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "main.royal.yard": 3,
        "mizzen.topsail.yard": 1,
        "mizzen.topgallant.yard": 2,
        "mizzen.royal.yard": 3,
        "mizzen.crossjack.yard": 0,
        "spritsail.yard": -1,
        "sprit_topsail.yard": -1,
    },
    "smack": {"square_sail.yard": 0, "topsail.yard": 1},
    "tartane": {"main.topsail.yard": 1, "main.treou.yard": 0},  # the tartane's (package 90)
    "xebec": {},  # the King's xebec's (package 90, her builder), as the merchant's
    "topsail-schooner": {"fore.topsail.yard": 1, "fore.topgallant.yard": 2},
    # package 90, the Concepción's: the 74's fourteen yards at the 74's levels, her rig the 74's
    # x 1.15 (read off her file with `ship.yard_level` at her landing; old: no row)
    "three-decker": {
        "fore.yard": 0,
        "fore.topsail.yard": 1,
        "fore.topgallant.yard": 2,
        "fore.royal.yard": 3,
        "main.yard": 0,
        "main.topsail.yard": 1,
        "main.topgallant.yard": 2,
        "main.royal.yard": 3,
        "mizzen.topsail.yard": 1,
        "mizzen.topgallant.yard": 2,
        "mizzen.royal.yard": 3,
        "mizzen.crossjack.yard": 0,
        "spritsail.yard": -1,
        "sprit_topsail.yard": -1,
    },
}


def test_the_table_of_yard_levels_has_a_row_for_every_committed_file_and_no_other():
    assert set(COMMITTED_YARD_LEVELS) == {p.stem for p in SHIP_FILES}
    # 91 before the Diana's file (package 90), her twelve the frigate-36's yards; 103 before the
    # Concepción's (package 90), her fourteen the 74's; 117 before the tartane's two (package 90),
    # two yards each, her topsail's and her tréou's; 121 before the polacre's two (package 90),
    # four yards each, her main's three and her mizen topsail's
    assert sum(len(row) for row in COMMITTED_YARD_LEVELS.values()) == 129


@pytest.mark.parametrize("path", SHIP_FILES, ids=[p.stem for p in SHIP_FILES])
def test_each_committed_files_yards_are_the_yards_of_its_row_at_their_levels(path):
    """A yard in a file and not in its row fails, a row's yard the file does not have fails, and
    a yard at another level fails."""
    ship = load_ship(path)
    levels = {sp.id: ship.yard_level(sp) for sp in ship.spars.values() if sp.cls == "yard"}
    assert levels == COMMITTED_YARD_LEVELS[path.stem]


def _pole_polacre(tmp_path) -> Path:
    """The polacre probe with her main a pole: the topsail yard crossing the lower mast's head."""
    doc = polacre_probe_doc()
    for s in doc["spars"]:
        if s["id"] == "main.topsail.yard":
            s["on"], s["height_m"] = "main.mast", 15.6
    return write_ship(doc, tmp_path, "pole-polacre")


def test_on_a_pole_main_the_topsail_yard_is_a_topsail_at_every_place(tmp_path):
    """Her main course 0 and its topsail 1 though both hang on the lower mast; so the courses are
    the course alone (`lowest_square_sails`: the heave-to's "Hauled up the courses."), the topsails
    the topsail (lie a-try's, the gale's), the take-in's word a topsail's ("clew up", not "haul
    up"), and the trim's stagger braces it in from the yard below."""
    ship = load_ship(_pole_polacre(tmp_path))
    assert ship.parent_of("main.topsail.yard").id == "main.mast"
    assert [ship.yard_level(y) for y in ("main.yard", "main.topsail.yard")] == [0, 1]
    assert [sl.id for sl in scripts.lowest_square_sails(ship)] == ["main.course"]
    assert [sl.id for sl in scripts._topsails(ship)] == ["main.topsail"]
    assert verbs._take_in_kind(ship, ship.sails["main.topsail"]) == "square"
    assert verbs._take_in_kind(ship, ship.sails["main.course"]) == "course"
    yards = [ship.spars["main.yard"], ship.spars["main.topsail.yard"]]
    assert scripts._topsails_on(ship, yards) == [ship.sails["main.topsail"]]


def _cut_moved(sail: dict, yard: dict, height_m: float) -> None:
    """A probe's yard moved to `height_m` with its sail's cut: its centre kept at its depth below
    the yard, so that its foot (`graph._square_foot_m`) moves with it."""
    sail["centre_height_m"] = round(height_m - (yard["height_m"] - sail["centre_height_m"]), 2)
    yard["height_m"] = height_m


def _dipping(doc: dict) -> dict:
    """The tartane probe's document with `dipping: true` on each of its whole lateens, as her two
    files carry it, so that the game takes her for a whole lateen's hull as it takes her files
    (`scripts.has_whole_lateen`; the lead's nudge 150; `tests/test_lateen_whole.py` marks its
    probes so). Measured on the tree that marked her, every test of this file answers the same
    marked or not."""
    for s in doc["sails"]:
        if s.get("class") == "lateen" and not s.get("cut_at_mast"):
            s["dipping"] = True
    return doc


def test_a_square_yard_over_a_whole_lateen_counts_the_lateen_yard_below_it(tmp_path):
    """The tartane probe with her topsail yard on her pole main's head (its cut moved with it, its
    foot 10.2 m above the deck: 12.0 m before the lead's nudge 88, item 3, the centre above the
    water set against the yard above the deck) and no braced yard below it, her great lateen's yard
    below at 10 m: a topsail (1), not a course, being set over the lateen, its foot clear above the
    lateen's yard. With a gaff sail in the lateen's place it is the mast's lowest braced yard, a
    course, as the rule has always read."""
    doc = _dipping(tartane_probe_doc())
    yard = next(s for s in doc["spars"] if s["id"] == "topsail.yard")
    yard["on"] = "main.mast"
    _cut_moved(next(s for s in doc["sails"] if s["id"] == "topsail"), yard, 15.6)
    ship = load_ship(write_ship(doc, tmp_path, "pole-tartane"))
    assert ship.yard_level("topsail.yard") == 1
    assert scripts.lowest_square_sails(ship) == []
    assert [sl.id for sl in scripts._topsails(ship)] == ["topsail"]
    again = load_ship(write_ship(doc, tmp_path, "pole-tartane-2"))
    again.sails["main.lateen"].cls = "gaff"  # no whole lateen below it now
    assert again.yard_level("topsail.yard") == 0


def test_a_square_sail_whose_foot_comes_below_the_lateens_yard_is_the_course(tmp_path):
    """The clause narrowed (nudge 39, ruling 1): a square sail is a topsail by the lateen's yard
    below it only where it is set over the lateen, its foot clear above that yard. The same probe,
    its yard at 15.5 m, with the sail cut down to near the deck (its centre 8.75 m above the
    water, its foot 1.0 m above the deck) is the course: the mast's lowest braced yard, whose foot
    comes down past the lateen's yard. So is a foot at the lateen's yard's own height (10 m): not
    clear above it. A foot at 10.25 m is clear above it, a topsail. (Heights exact in binary, so
    the tie is a tie: her deck at 0.5 m above the water.) Old, before the foot was taken at one
    datum (the lead's nudge 88, item 3): the cutter's deck at 0.9 m, the centres 8.25, 12.75 and
    12.875 m, the feet 1.0, 10 and 10.25 m by the centre above the water set against the yard
    above the deck; by the deck those feet are 0.8 m lower, -0.8, 8.2 and 8.45 m, each a course."""
    for centre, level in ((8.75, 0), (13.25, 0), (13.375, 1)):
        doc = _dipping(tartane_probe_doc())
        doc["hull"]["deck_height_m"] = 0.5
        yard = next(s for s in doc["spars"] if s["id"] == "topsail.yard")
        yard["on"], yard["height_m"] = "main.mast", 15.5
        next(s for s in doc["sails"] if s["id"] == "topsail")["centre_height_m"] = centre
        ship = load_ship(write_ship(doc, tmp_path, f"to-the-deck-{centre}"))
        assert ship.yard_level("topsail.yard") == level, centre
        courses = [sl.id for sl in scripts.lowest_square_sails(ship)]
        assert courses == ([] if level else ["topsail"])


def _tartane_with_her_treou(
    tmp_path,
    treou_m: float | None,
    lateen_m: float = 10.0,
    topsail_m: float = 15.6,
    treou_first: bool = False,
    cuts: tuple[float, float] | None = None,
    flying: bool = False,
    deck_m: float | None = None,
) -> Path:
    """The tartane probe (its rig, not her file: her file is not on this branch) with her pole
    main as Tar-D §4.1 files it, no topmast and the topsail yard on the main's own head at
    `topsail_m`, her great lateen's yard crossing the mast at `lateen_m`; with the tréou's yard
    crossed on the main at `treou_m` (the cutter's square sail and its gear, renamed), filed
    after the great lateen's yard or, `treou_first`, before it; or not crossed (`None`). Each
    sail's cut moves with its yard (`_cut_moved`: the cutter's topsail's foot 5.4 m below its
    yard, its square sail's 7.4 m, her deck 0.9 m above the water; 3.6 and 5.6 m before the
    lead's nudge 88, item 3), or `cuts` gives the topsail's and the tréou's centres; `flying`,
    the tréou set flying as her file sets it (its yard sent down with it, furled); and `deck_m`,
    her deck's height above the water, where not the cutter's."""
    doc = _dipping(tartane_probe_doc())
    if deck_m is not None:
        doc["hull"]["deck_height_m"] = deck_m
    gone = {"main.topmast", "main.topgallant_mast"}
    doc["spars"] = [s for s in doc["spars"] if s["id"] not in gone]
    doc["lines"] = [ln for ln in doc["lines"] if ln.get("of") not in gone or ln["id"] == "jib.stay"]
    for ln in doc["lines"]:
        if ln["id"] == "jib.stay":
            ln["of"] = "main.mast"
    for name in ("topmasts", "topgallant masts"):
        doc["groups"].pop(name)
    sails = {s["id"]: s for s in doc["sails"]}
    for s in doc["spars"]:
        if s["id"] == "topsail.yard":
            s["on"] = "main.mast"
            _cut_moved(sails["topsail"], s, topsail_m)
        if s["id"] == "main.lateen_yard":
            s["height_m"] = lateen_m
    if treou_m is not None:
        cutter = yaml.safe_load(Path("data/ships/cutter.yaml").read_text(encoding="utf-8"))
        ours = {"square_sail", "square_sail.yard"}
        for part in ("spars", "sails", "lines"):
            for item in cutter[part]:
                if item["id"] in ours or item.get("of") in ours:
                    named = ("id", "of", "yard")
                    doc[part].append(
                        {
                            k: v.replace("square_sail", "main.treou") if k in named else v
                            for k, v in item.items()
                        }
                    )
        treou = next(s for s in doc["spars"] if s["id"] == "main.treou.yard")
        _cut_moved(next(s for s in doc["sails"] if s["id"] == "main.treou"), treou, treou_m)
        if treou_first:
            doc["spars"].remove(treou)
            at = next(i for i, s in enumerate(doc["spars"]) if s["id"] == "main.lateen_yard")
            doc["spars"].insert(at, treou)
        doc["groups"]["square sails"].append("main.treou")
    if cuts is not None:
        sails = {s["id"]: s for s in doc["sails"]}
        sails["topsail"]["centre_height_m"] = cuts[0]
        if "main.treou" in sails:
            sails["main.treou"]["centre_height_m"] = cuts[1]
    if flying:  # as her file has it: set flying, and no reef bands (never reefed aloft)
        treou_sail = next(s for s in doc["sails"] if s["id"] == "main.treou")
        treou_sail["flying"] = True
        treou_sail.pop("reef_bands", None)
        doc["lines"] = [ln for ln in doc["lines"] if ln["id"] not in REEF_TACKLES]
    return write_ship(doc, tmp_path, "tartane-treou")


# her file's heights and cuts (`data/ships/tartane.yaml` on her branch): the great lateen's yard
# and the tréou's both at the main's hounds, 8.31 m, the topsail's yard at 15.78 m; the topsail's
# centre 12.6 m above the water and the tréou's 5.8 m, her deck 0.54 m above it. Their feet above
# the deck 8.34 m and 2.21 m (the lead's nudge 88, item 3: her topsail's foot 0.03 m above the
# great lateen's yard). Old: the deck the cutter's (0.9 m), not hers, and the feet 9.42 and 3.29 m,
# the centre above the water set against the yard above the deck; with the cutter's deck and the
# feet by the deck, her topsail's would be 7.62 m, below the lateen's yard, and a course.
HER_FILE = {"lateen_m": 8.31, "topsail_m": 15.78, "cuts": (12.6, 5.8), "deck_m": 0.54}
REEF_TACKLES = {"main.treou.reef_tackle.starboard", "main.treou.reef_tackle.larboard"}


@pytest.mark.parametrize(
    "treou_m, shape",
    [
        (None, {}),
        (None, HER_FILE),
        (8.0, {}),
        (13.0, {}),
        (8.31, HER_FILE),
        (8.31, dict(HER_FILE, treou_first=True)),
    ],
    ids=[
        "not-crossed",
        "her-file-not-crossed",
        "below",
        "above",
        "her-files-tie",
        "her-files-tie-the-treou-filed-first",
    ],
)
def test_the_tartanes_topsail_is_a_topsail_whether_the_treous_yard_is_crossed_or_not(
    tmp_path, treou_m, shape
):
    """Her tréou is set flying (Tar-D decision 9, §5.1a, §15 risk 5): its yard sent up with it and
    struck with it, so in plain sail no yard stands under her topsail. Her topsail reads the same
    both ways, a topsail (1) on the pole and handed by the pole's way: with no yard below it, by the
    great lateen's yard below it, being set over the lateen (the clause as ruled, nudge 39 ruling
    1); with the tréou's yard crossed, by the braced yard below it. **The tréou is her course
    wherever its yard crosses** (ruling 1): its foot comes down past the great lateen's yard toward
    the deck, so the clause does not reach it, below the great lateen's yard (8 m), above it (13 m,
    its foot 5.6 m above the deck; 7.4 m before the lead's nudge 88, item 3), or at one height with
    it as her file has them (8.31 m), in either order of the file. The answer hangs on the sail's
    cut, not on two yards' heights."""
    path = _tartane_with_her_treou(tmp_path, treou_m, **shape)
    ship = load_ship(path)
    assert ship.yard_level("topsail.yard") == 1
    assert ship.is_pole_mast("main.mast") and ship.on_pole("topsail")
    assert verbs._take_in_kind(ship, ship.sails["topsail"]) == "pole"
    assert [sl.id for sl in scripts._topsails(ship)] == ["topsail"]
    if treou_m is None:
        assert "main.treou.yard" not in ship.spars
        assert scripts.lowest_square_sails(ship) == []
    else:
        order = [sp.id for sp in ship.spars.values()]
        treou_at, lateen_at = order.index("main.treou.yard"), order.index("main.lateen_yard")
        assert (treou_at < lateen_at) is shape.get("treou_first", False)  # as filed
        assert ship.yard_level("main.treou.yard") == 0
        assert [sl.id for sl in scripts.lowest_square_sails(ship)] == ["main.treou"]
        assert not ship.on_pole("main.treou")
        assert verbs._take_in_kind(ship, ship.sails["main.treou"]) == "course"


def _topsail_lines(world, order: str, secs: int) -> list[str]:
    n0 = len(world.log.all())
    world.submit(order)
    world.run(secs)
    kinds = ("evolution.started", "evolution.step", "sail.taken_in", "sail.furled")
    return [e.text for e in world.log.all()[n0:] if e.kind in kinds and "topsail" in e.text]


@pytest.mark.parametrize("treou", ["not-filed", "set-flying-and-sent-down", "crossed"])
def test_the_tartanes_topsail_on_her_pole_comes_down_to_the_hounds_where_no_yard_is_below(
    tmp_path, treou
):
    """Nudge 39, ruling 2: with no tréou's yard crossed the yard below her topsail is her great
    lateen's, so the pole's words are of the pole alone: lowered to the hounds, clewed up there,
    furled on its own yard. So with no tréou's yard in the file, and so in her plain sail as her
    file has it, the tréou set flying and furled, sent down on deck with its yard. With the
    tréou's yard crossed (the cutter's square sail, not set flying), the yard below's words. The
    probe at her file's heights and cuts (seed 7, 15 kn from 0°, plain sail set, 600 s)."""
    path = _tartane_with_her_treou(
        tmp_path,
        None if treou == "not-filed" else 8.31,
        flying=treou == "set-flying-and-sent-down",
        **HER_FILE,
    )
    world = make_world(
        7,
        str(path),
        Scenario(
            wind_from_deg=0.0,
            wind_speed_kn=15.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=292.5,
            ship_speed_kn=5.0,
        ),
    )
    world.submit("set plain sail")
    world.run(600)
    taken = _topsail_lines(world, "take in the topsail", 400)
    furled = _topsail_lines(world, "furl the topsail", 500)
    if treou == "crossed":
        assert taken == [
            "Let go the topsail halyards; hands to the clewlines and buntlines.",
            "Lowered the topsail down onto the yard below and clewed it up there.",
            "Took in the topsail; lowered on the yard below, hanging in the gear.",
        ]
        assert furled == [
            "Lay out on the yard below and furl the topsail.",
            "Furled the topsail on the yard below.",
        ]
    else:
        assert taken == [
            "Let go the topsail halyards; hands to the clewlines and buntlines.",
            "Lowered the topsail down to the hounds and clewed it up there.",
            "Took in the topsail; lowered to the hounds, hanging in the gear.",
        ]
        assert furled == [
            "Lay aloft to the hounds and furl the topsail.",
            "Furled the topsail on its own yard, lowered to the hounds.",
        ]


def test_the_yards_under_the_bowsprit_stand_apart(tmp_path):
    """A spritsail yard is no mast's (`under_bowsprit`): level -1, never a course, as before."""
    ship = load_ship("data/ships/seventy-four.yaml")
    under = [sp for sp in ship.spars.values() if sp.cls == "yard" and ship.under_bowsprit(sp)]
    assert under and all(ship.yard_level(sp) == -1 for sp in under)
    assert not any(ship.under_bowsprit(sl) for sl in scripts.lowest_square_sails(ship))


def test_the_levels_are_held_beside_her_and_never_pickled():
    """Read once a ship and held beside her, as the schooner's yards are: a checkpoint is the same
    bytes whether the levels have been read or not."""
    world = make_world(7, "data/ships/smack.yaml", Scenario(wind_from_deg=0.0, wind_speed_kn=12.0))
    from freesail.ship import graph

    graph._YARD_LEVELS.pop(world.ship, None)
    before = replay.checkpoint_bytes(world)
    assert world.ship.yard_level("topsail.yard") == 1
    assert replay.checkpoint_bytes(world) == before


def _smack_with_her_topsail(knots: float, topsail: bool = True):
    world = make_world(
        7,
        "data/ships/smack.yaml",
        Scenario(
            wind_from_deg=0.0,
            wind_speed_kn=knots,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=292.5,
            ship_speed_kn=5.0,
        ),
    )
    world.submit("set plain sail")
    world.run(120)
    if topsail:
        world.submit("set the topsail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    return world


def test_the_smack_hove_to_with_her_topsail_set_lays_it_to_the_mast():
    """Measured, seed 7, 15 kn: before A5 she hauled her topsail up as a course and lay under her
    fore-and-aft canvas (47.3 degrees off, 2.61 kn); now the fore-and-after's rule lays it to the
    mast as well ("to the mast as well if it is set"), 50.5 degrees off at 2.87 kn by 900 s."""
    world = _smack_with_her_topsail(15.0)
    n0 = len(world.log.all())
    world.submit("heave to")
    world.run(900)
    lines = [e.text for e in world.log.all()[n0:]]
    assert "Hauled up the courses." not in lines
    assert "Hove to on the starboard tack, topsail to the mast, helm a-lee." in lines
    assert world.ship.sails["topsail"].is_set
    off = abs(math.degrees(units.wrap_pi(world.ship.dyn.heading - world.wind.direction_from)))
    assert 45.0 <= off <= 65.0


def test_the_smack_lies_a_try_under_her_topsail_where_before_she_was_refused():
    """Measured, seed 7, 30 kn: before A5, "Could not bring her to: She has no topsail to lie
    a-try under."; now she lies a-try under the topsail and the foresail (49.3 degrees off at
    3.64 kn by 1,800 s)."""
    world = _smack_with_her_topsail(30.0)
    n0 = len(world.log.all())
    world.submit("lie a-try")
    world.run(1800)
    lines = [(e.kind, e.text) for e in world.log.all()[n0:]]
    assert not [x for k, x in lines if k == "evolution.failed"], lines
    assert ("ship.hove_to", "Lying a-try under the topsail and the foresail, helm a-lee.") in lines


def test_the_smacks_lie_a_try_is_refused_furled_in_her_topsails_words_and_set_she_lies_a_try():
    """Nudge 39, ruling 3, held (the lead's nudge 56): at `lie a-try` the smack follows the cutter,
    no further. Her topsail furled under her plain sail, she is refused in the words of a topsail
    not set, with no "close-reefed" (it has no reef band); before A5, "She has no topsail to lie
    a-try under.". Set, she lies a-try under it. Each from the settle with 300 s more, the trims
    done (as the report's table of the smack): measured, seed 7, 15 kn, lying a-try at +348 s."""
    furled = _smack_with_her_topsail(15.0, topsail=False)
    furled.run(300)
    assert furled.ship.sails["topsail"].state is SailState.FURLED
    answer = furled.submit("lie a-try")
    assert (answer.kind, answer.text) == (
        "order.rejected",
        "Order not carried out ('lie a-try'): The topsail is not set; set it to lie a-try under "
        "it.",
    )
    world = _smack_with_her_topsail(15.0)
    world.run(300)
    n0 = len(world.log.all())
    assert world.submit("lie a-try").kind == "order.accepted"
    world.run(600)
    lines = [(e.kind, e.text) for e in world.log.all()[n0:]]
    assert not [x for k, x in lines if k in ("evolution.failed", "order.rejected")], lines
    assert ("ship.hove_to", "Lying a-try under the topsail and the foresail, helm a-lee.") in lines
    assert world.ship.sails["topsail"].is_set


# ---------------------------------------------------------------------------
# The tréou and the great lateen do not stand together on her one mast (the lead's nudge 90;
# Forfait 1788 p. 124): setting the one takes the other in first
# ---------------------------------------------------------------------------

STANDING = ("set", "loosed", "sheeted")


def _her_treou_world(tmp_path, flying: bool = True, all_sail: bool = False):
    """The tartane probe at her file's heights, cuts and deck, the tréou crossed at the main's
    hounds (`flying`: set flying, as her file sets it, else the cutter's square sail crossed);
    `all_sail`, the tréou in her `all sail` as her file lists it. Seed 7, 15 kn from 0°."""
    path = _tartane_with_her_treou(tmp_path, 8.31, flying=flying, **HER_FILE)
    if all_sail:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        doc["groups"]["all sail"].append("main.treou")
        path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    return make_world(7, str(path), scenario)


def _ordered(world, order: str, seconds: int) -> tuple[list[tuple[int, str, str]], int]:
    """The order's lines of the two sails' work (the plain sail's others left out), by the seconds
    from it, and the seconds she stood under both at once."""
    n0, t0 = len(world.log.all()), world.clock.tick
    world.submit(order)
    both = 0
    sails = world.ship.sails
    for _ in range(seconds):
        world.tick()
        if all(sails[s].state.value in STANDING for s in ("main.lateen", "main.treou")):
            both += 1
    kinds = ("evolution.waiting", "sail.taken_in", "sail.set", "work.belayed")
    lines = [
        (e.tick - t0, e.kind, e.text)
        for e in world.log.all()[n0:]
        if e.kind in kinds and ("main treou" in e.text or "mainsail" in e.text)
    ]
    return lines, both


# The committed files' sails that stand apart (`scripts.stands_apart`), each with those it does
# not stand with (package 90, the tartane: her two files, the tréou's foot 2.14 m above her deck
# and her topsail's 9.34, against her great lateen's yard at 8.31 m; her bouffette, bent to the
# same yard in the great lateen's place in a blow, apart from the tréou as the great lateen is)
APART_ON_FILE = {
    stem: {
        "main.lateen": ["main.treou"],
        "main.treou": ["main.lateen", "main.bouffette"],
        "main.bouffette": ["main.treou"],
    }
    for stem in ("coastguard-tartane", "tartane")
}


@pytest.mark.parametrize("flying", [True, False], ids=["set-flying", "crossed"])
def test_her_treou_and_her_great_lateen_stand_apart_on_her_files_and_no_other_sail_does(
    tmp_path, flying
):
    """`scripts.stands_apart`: the tréou, her main's course (its foot 2.21 m above the deck,
    below the great lateen's yard at 8.31 m), and the great lateen, each of the other; her
    topsail, its foot clear above that yard, and her mizen stand with both. On the committed
    files, her two alone, as `APART_ON_FILE` has them; no other sail of a committed file, nor of
    the four probes as built, stands apart from any, so no order of the other ships is touched
    by the rule (the polacre's two files among them, package 90: no sail of hers stands apart,
    her main course hung below her topsail on the one pole). Old: no committed file's sail
    (`test_her_treou_and_her_great_lateen_stand_apart_and_no_sail_of_todays_files_does`), before
    her files."""
    ship = load_ship(_tartane_with_her_treou(tmp_path, 8.31, flying=flying, **HER_FILE))
    apart = {sid: [s.id for s in scripts.stands_apart(ship, sl)] for sid, sl in ship.sails.items()}
    assert {sid: ids for sid, ids in apart.items() if ids} == {
        "main.lateen": ["main.treou"],
        "main.treou": ["main.lateen"],
    }
    from rig_fixtures import three_decker_probe_doc, xebec_probe_doc

    probes = [tartane_probe_doc, polacre_probe_doc, xebec_probe_doc, three_decker_probe_doc]
    ships = [(p.stem, load_ship(p)) for p in SHIP_FILES]
    ships += [(d.__name__, load_ship(write_ship(d(), tmp_path, d.__name__))) for d in probes]
    # old: 23; 24 since the Concepción's file (package 90), none of whose sails stands apart; 26
    # with the tartane's two files; 28 with the polacre's two, none of whose sails stands apart;
    # 30 with the xebec's two (package 90, her builder), none of whose sails stands apart
    # 52 with the files of the twenty-two boats that had none
    assert len(ships) == 52
    got: dict[str, dict[str, list[str]]] = {}
    for name, s in ships:
        for sl in s.sails.values():
            if ids := [o.id for o in scripts.stands_apart(s, sl)]:
                got.setdefault(name, {})[sl.id] = ids
    assert got == APART_ON_FILE


def test_set_the_treou_with_her_great_lateen_set_takes_the_lateen_in_first(tmp_path):
    """Her plain sail set and settled 600 s: `set the treou` takes the great lateen in first,
    brailed up aloft as it is taken in today (the great yard is not lowered on deck: not owed,
    Forfait p. 121), and says so at the order, the tréou's set waiting behind it; then sets the
    tréou, flying. Then `set the mainsail` takes the tréou in first, sent down with its yard,
    and sets the great lateen. She never stands under both. Old: each set as ordered, the other
    left standing, both set together on her one mast."""
    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(600)
    lines, both = _ordered(world, "set the treou", 400)
    assert lines == [
        (
            1,
            "evolution.waiting",
            "The mainsail taken in first, for the main treou does not stand with it on her mast; "
            "the main treou is set when it is in.",
        ),
        (141, "sail.taken_in", "Took in the mainsail; brailed up to its yard."),
        (271, "sail.set", "Set the main treou, flying."),
    ]
    assert both == 0
    lines, both = _ordered(world, "set the mainsail", 300)
    assert lines == [
        (
            1,
            "evolution.waiting",
            "The main treou taken in first, for the mainsail does not stand with it on her mast; "
            "the mainsail is set when it is in.",
        ),
        (107, "sail.taken_in", "Took in the main treou; sent down on deck with its yard."),
        (154, "sail.set", "Set the mainsail."),
    ]
    assert both == 0
    sails = world.ship.sails
    assert (sails["main.lateen"].state, sails["main.treou"].state) == (
        SailState.SET,
        SailState.FURLED,
    )


def test_set_all_sail_refused_her_with_plain_sail_set_says_the_treou_is_set_by_its_own_order(
    tmp_path,
):
    """The owner's answer T-35a of 2026-12-05 (her report's section 35.3): her plain sail set and
    standing, `set all sail` and `make all sail` are refused, all of it set; the refusal ends by
    saying the tréou, which no group sets while her great lateen stands on her mast, is set by
    its own order in the mainsail's place. Nothing she sets moves. Old: the same words, ending at
    "The fore staysail is already set.", with no word of the tréou."""
    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(900)
    sails = world.ship.sails
    before = {sid: sail.state for sid, sail in sails.items()}
    for order in ("set all sail", "make all sail"):
        reply = world.submit(order)
        assert (reply.kind, reply.text) == (
            "order.rejected",
            f"Order not carried out ('{order}'): Could not make all sail: 'set the plain sail': "
            "Nothing done: the main lateen is already set; the fore staysail is already set; the "
            "jib is already set; the topsail is already set; the mizzen lateen is already set; "
            "'set the staysails': The fore staysail is already set; the main treou is set by its "
            "own order, in the mainsail's place.",
        )
    world.run(60)
    assert {sid: sail.state for sid, sail in sails.items()} == before


def test_a_treou_going_up_is_belayed_by_set_the_mainsail_and_nothing_waits(tmp_path):
    """The tréou crossed, its set given and its hands still aloft to loose it 200 s on:
    `set the mainsail` countermands it (`_countermand_the_set`), the tréou left furled and said
    so, and nothing to take in, the great lateen set at once."""
    world = _her_treou_world(tmp_path, flying=False)
    world.submit("set plain sail")
    world.run(600)
    _ordered(world, "set the treou", 200)
    assert world.ship.sails["main.treou"].state is SailState.FURLED
    lines, both = _ordered(world, "set the mainsail", 300)
    assert lines == [
        (1, "work.belayed", "Belayed setting the main treou; the main treou left furled."),
        (48, "sail.set", "Set the mainsail."),
    ]
    assert both == 0


def test_the_treou_is_refused_with_the_way_out_where_the_lateen_cannot_be_taken_in(tmp_path):
    """Her great lateen's yard carried away, the sail gone with it and hanging: it cannot be
    taken in, so `set the treou` is refused, naming the way out in the take-in's own words; the
    lateen is not touched."""
    from freesail.physics import strain as ST

    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(600)
    ship = world.ship
    ST._wreck_spar(ship, ST.strain_state(ship), ship.spars["main.lateen_yard"], 2.0)
    world.run(5)
    reply = world.submit("set the treou")
    assert reply.kind == "order.rejected"
    assert reply.text == (
        "Order not carried out ('set the treou'): The main treou does not stand with the "
        "mainsail on her mast, and the mainsail cannot be taken in: the main lateen went with "
        "the main lateen yard when it carried away; cut away the wreck, then shift the main "
        "lateen yard for a spare; then set the main treou."
    )
    assert ship.sails["main.treou"].state is SailState.FURLED


@pytest.mark.parametrize(
    "order, first, other",
    [
        ("set the mainsail and the treou", "main.lateen", "main.treou"),
        ("set the treou and the mainsail", "main.treou", "main.lateen"),
    ],
)
def test_one_order_naming_both_sets_the_first_named_and_passes_the_other_over(
    tmp_path, order, first, other
):
    """One order naming the great lateen and the tréou (as a group naming both would, her
    file's groups being her builder's): the first named is set, and the other is passed over in
    the reply's "Not done", as one that does not stand with it; she never stands under both.
    (`make all sail` names no tréou: its square sail's line is a cutter's `square_sail` alone,
    `storm.listed_lines`.)"""
    world = _her_treou_world(tmp_path)
    reply = world.submit(order)
    names = {"main.lateen": "the mainsail", "main.treou": "the main treou"}
    assert reply.text.endswith(
        f"Not done: {names[other]}: it does not stand with {names[first]} on her mast."
    )
    _, both = _ordered(world, "trim sails", 600)
    sails = world.ship.sails
    assert (sails[first].state, sails[other].state) == (SailState.SET, SailState.FURLED)
    assert both == 0


# ---------------------------------------------------------------------------
# The tréou and the great lateen through a belay, both ways round (the lead's nudge 105)
# ---------------------------------------------------------------------------

BELAY_FORMS = ("belay the {s}", "belay taking in the {s}", "belay take in the {s}", "set the {s}")


def _under_both(world, seconds: int) -> int:
    """The seconds she stands under her tréou and her great lateen at once, of the next
    `seconds`; a sail gone with its yard carried away stands not."""
    sails = world.ship.sails
    both = 0
    for _ in range(seconds):
        world.tick()
        if all(
            sails[s].state.value in STANDING and not sails[s].wrecked
            for s in ("main.lateen", "main.treou")
        ):
            both += 1
    return both


@pytest.mark.parametrize("form", BELAY_FORMS)
@pytest.mark.parametrize("ordered", ["set the treou", "set the mainsail"])
def test_truth_through_a_belay_of_the_taking_in_she_never_stands_under_both(
    tmp_path, ordered, form
):
    """The lead's nudge 105, its reader's finding: `set the treou` takes the great lateen in
    first, the tréou's set waiting behind it (`TAKEN_IN_FIRST`); the taking-in belayed 20 s on
    ("belay the mainsail", "belay taking in the mainsail", "belay take in the mainsail"), the
    tréou went up beside the lateen left set, and both stood 513 s to the run's end, nothing
    said (584 s the other way round, the tréou left set and the lateen up beside it). Now the
    waiting set reads, when its turn comes, whether the sail it waits for still stands
    (`Runner._standing_still`), and is belayed, said so. `set the mainsail` given as the mainsail
    is brailed up for the tréou (and `set the treou` the other way) belays the taking-in, as a
    take-in countermands a setting; it was refused, "The main lateen is already set.", and the
    brails went on. Through each form, both ways round, she never stands under both for one
    second."""
    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(600)
    if ordered == "set the mainsail":
        world.submit("set the treou")
        world.run(500)
        assert world.ship.sails["main.treou"].state is SailState.SET
        taken, wanted = "main treou", "mainsail"
    else:
        taken, wanted = "mainsail", "main treou"
    word = "treou" if taken == "main treou" else "mainsail"
    n0 = len(world.log.all())
    assert world.submit(ordered).kind == "order.accepted"
    world.run(20)
    reply = world.submit(form.format(s=word))
    assert reply.kind == "work.belayed", reply.text
    assert reply.text == f"Belayed taking in the {taken}; the {taken} left set."
    assert _under_both(world, 600) == 0
    said = [e.text for e in world.log.all()[n0:] if e.kind == "work.belayed"]
    assert said[-1] == (
        f"Belayed setting the {wanted}: the {taken} stands, and the {wanted} does not stand with "
        "it on her mast."
    ), said


@pytest.mark.parametrize("way", ["the treou", "the mainsail"])
def test_truth_a_yard_carried_away_as_it_is_taken_in_its_sail_in_its_gear_stands_not(tmp_path, way):
    """The lead's nudges 105 and 107: a taking-in its yard carried away part way, both ways round.
    The great yard carried away 20 s into its brailing for the tréou, the brailing goes on and the
    mainsail is in its gear ("Took in the mainsail; brailed up to its yard."): the tréou is set,
    and nothing says the mainsail cannot be taken in. The tréou's yard carried away 20 s into its
    lowering for the mainsail, it is lowered and cannot be sent down ("Could not take in the main
    treou: ..."): the mainsail is set. Before, the set was belayed in each, in the same second,
    as though the sail in its gear could not be taken in. She never stands under both."""
    from freesail.physics import strain as ST

    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(600)
    ship = world.ship
    if way == "the mainsail":
        world.submit("set the treou")
        world.run(500)
        assert ship.sails["main.treou"].state is SailState.SET
    n0 = len(world.log.all())
    world.submit(f"set {way}")
    world.run(20)
    gone, other = (
        ("main.lateen", "main.treou") if way == "the treou" else ("main.treou", "main.lateen")
    )
    spar = "main.lateen_yard" if way == "the treou" else "main.treou.yard"
    ST._wreck_spar(ship, ST.strain_state(ship), ship.spars[spar], 2.0)
    assert _under_both(world, 600) == 0
    assert ship.sails[gone].wrecked and ship.sails[gone].state is SailState.IN_THE_GEAR
    assert ship.sails[other].state is SailState.SET
    after = world.log.all()[n0:]
    assert not [e for e in after if e.kind == "work.belayed"]
    if way == "the treou":
        assert "Took in the mainsail; brailed up to its yard." in [e.text for e in after]
    else:
        assert [e.text for e in after if e.kind == "evolution.failed"] == [
            "Could not take in the main treou: the main treou's yard or mast is wrecked or sent "
            "down."
        ]


def test_truth_her_great_yard_carried_away_standing_the_treou_is_belayed_with_the_way_out(
    tmp_path,
):
    """The lead's nudge 105: the great yard carried away 20 s into its taking-in for the tréou,
    and the taking-in belayed with the mainsail standing, its wreck hanging. The tréou's set, its
    turn come, is belayed in the order's own words, with the way out, as `set the treou` given
    then is refused; she never stands under both."""
    from freesail.physics import strain as ST

    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(600)
    n0 = len(world.log.all())
    world.submit("set the treou")
    world.run(20)
    ship = world.ship
    ST._wreck_spar(ship, ST.strain_state(ship), ship.spars["main.lateen_yard"], 2.0)
    world.run(2)
    assert world.submit("belay the mainsail").kind == "work.belayed"
    assert _under_both(world, 600) == 0
    assert ship.sails["main.treou"].state is SailState.FURLED
    assert ship.sails["main.lateen"].state is SailState.SET and ship.sails["main.lateen"].wrecked
    said = [e.text for e in world.log.all()[n0:] if e.kind == "work.belayed"]
    assert said == [
        "Belayed taking in the mainsail; the mainsail left wrecked.",
        "Belayed setting the main treou: the main treou does not stand with the mainsail on her "
        "mast, and the mainsail cannot be taken in: it went with the main lateen yard when it "
        "carried away; cut away the wreck, then shift the main lateen yard for a spare.",
    ]
    refused = world.submit("set the treou")
    assert refused.kind == "order.rejected" and "cannot be taken in" in refused.text


def test_truth_all_sail_with_the_treou_set_its_taking_in_belayed_sets_no_lateen_beside_it(
    tmp_path,
):
    """The lead's nudge 105, `all sail`: with the tréou set, `make all sail` (her file's group
    listing the tréou too) keeps the great lateen and takes the tréou in first for it; that
    taking-in belayed, the lateen's set is belayed in its turn, said so, and she never stands
    under both. Not belayed, the lateen is set when the tréou is in."""
    for belayed in (True, False):
        (tmp_path / str(belayed)).mkdir()
        world = _her_treou_world(tmp_path / str(belayed), all_sail=True)
        world.submit("set plain sail")
        world.run(600)
        world.submit("set the treou")
        world.run(500)
        n0 = len(world.log.all())
        assert world.submit("make all sail").kind == "order.accepted"
        world.run(20)
        if belayed:
            assert world.submit("belay the treou").kind == "work.belayed"
        assert _under_both(world, 600) == 0
        sails = world.ship.sails
        said = [e.text for e in world.log.all()[n0:] if e.kind == "work.belayed"]
        if belayed:
            assert said[-1] == (
                "Belayed setting the mainsail: the main treou stands, and the mainsail does not "
                "stand with it on her mast."
            )
            assert sails["main.treou"].state is SailState.SET
        else:
            assert not said and sails["main.lateen"].state is SailState.SET


def test_the_treou_set_twice_and_the_taking_in_belayed_says_its_belay_once(tmp_path):
    """The lead's nudge 107, item 5: `set the treou` given twice waits twice behind the great
    lateen's taking-in (the second its own taking-in behind the first, as any order given twice
    follows the same work). The taking-in belayed, both sets are belayed in one line: before,
    the same line twice in one second."""
    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(600)
    n0 = len(world.log.all())
    assert world.submit("set the treou").kind == "order.accepted"
    world.run(5)
    assert world.submit("set the treou").kind == "order.accepted"
    world.run(15)
    assert world.submit("belay the mainsail").kind == "work.belayed"
    assert _under_both(world, 60) == 0
    sets = [e for e in world.log.all()[n0:] if e.kind == "work.belayed" and "treou" in e.text]
    assert [e.text for e in sets] == [
        "Belayed setting the main treou: the mainsail stands, and the main treou does not stand "
        "with it on her mast."
    ]
    assert len(sets[0].data["belayed"]) == 2
    runner = world.ship.extra["evolutions"]
    assert not [i for i in runner.instances if i.subject_id == "main.treou"]


@pytest.mark.parametrize(
    ("before", "order", "done"),
    [
        (("set the treou", 0), "take in the treou and the jib", SailState.FURLED),
        (
            ("set the treou", 500, "take in the jib", 200, "set the mainsail", 20),
            "set the treou and the jib",
            SailState.SET,
        ),
    ],
    ids=["a-set-countermanded", "a-taking-in-countermanded"],
)
def test_an_order_of_two_sails_counts_done_the_sail_its_countermand_leaves_as_ordered(
    tmp_path, before, order, done
):
    """The reader's mutants on 06b65dd: the countermand's done state (furled for a
    take-in or a furl, set for a set) lived again when changed, every pin as it was, since given
    of one sail the order's line was the countermand's either way. Given of two, a sail its belay
    leaves as the order would is done, and the order's answer says nothing of it: changed, the
    answer went on "Not done: the main treou is already sent down." (`set the treou`, and at once
    `take in the treou and the jib`: the tréou's set belayed before it began) and "Not done: the
    main treou is already set." (`set the mainsail` given as the tréou is set, 20 s on `set the
    treou and the jib`: its lowering belayed with it still set). The other sail is worked."""
    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(600)
    if done is SailState.SET:
        world.submit("take in the jib")
        world.run(200)
    for words, seconds in zip(before[::2], before[1::2], strict=True):
        world.submit(words)
        world.run(seconds)
    sails = world.ship.sails
    assert sails["main.treou"].state is done
    n0 = len(world.log.all())
    reply = world.submit(order)
    assert reply.kind == "order.accepted" and reply.text == f"Order: {order}.", reply.text
    world.run(400)
    said = [e.text for e in world.log.all()[n0:] if "Not done" in e.text]
    assert not said, said
    assert sails["main.treou"].state is done
    jib = sails["jib"].state
    assert jib is (SailState.SET if done is SailState.SET else SailState.IN_THE_GEAR), jib


@pytest.mark.parametrize("at", [20, 40], ids=["left-set", "in-its-gear"])
def test_a_set_countermanding_the_taking_in_is_done_where_the_belay_leaves_it_set(tmp_path, at):
    """The lead's nudge 107, item 2 (the countermanded set's done state): `set the mainsail`
    given as the tréou is lowered for it, `set the treou` countermands that lowering. Left set by
    the belay (20 s in), the tréou is done: the countermand is the order's whole work, and the
    mainsail's set waiting behind it is belayed in its turn. Left in its gear (40 s in, lowered),
    it is not done: it is set again from its gear, the mainsail's waiting set belayed in the
    belay's own words, "Belayed setting the mainsail; not begun, it was waiting its turn.".
    Before, that line went on "Not done: the main lateen: The mainsail is in the gear; there is
    nothing to take in.", the take-in's reply, naming the mainsail otherwise. She never stands
    under both."""
    world = _her_treou_world(tmp_path)
    world.submit("set plain sail")
    world.run(600)
    world.submit("set the treou")
    world.run(500)
    sails = world.ship.sails
    assert sails["main.treou"].state is SailState.SET
    world.submit("set the mainsail")
    world.run(at)
    left = SailState.SET if at == 20 else SailState.IN_THE_GEAR
    assert sails["main.treou"].state is left
    n0 = len(world.log.all())
    reply = world.submit("set the treou")
    assert _under_both(world, 400) == 0
    said = [e.text for e in world.log.all()[n0:] if e.kind in ("work.belayed", "evolution.started")]
    assert sails["main.treou"].state is SailState.SET
    assert sails["main.lateen"].state is SailState.IN_THE_GEAR
    if at == 20:
        assert reply.kind == "work.belayed"
        assert said == [
            "Belayed taking in the main treou; the main treou left set.",
            "Belayed setting the mainsail: the main treou stands, and the mainsail does not stand "
            "with it on her mast.",
        ]
    else:
        assert reply.kind == "order.accepted"
        assert said == [
            "Belayed taking in the main treou; the main treou left hanging in its gear.",
            "Belayed setting the mainsail; not begun, it was waiting its turn.",
            "Man the main treou halyard and sheet; hoist away.",
        ]
