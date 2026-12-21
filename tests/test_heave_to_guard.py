"""Every committed ship's heave-to at one wind, said as it was (the lead's nudge 233, A6).

The polacre's rule (a whole lateen forward of the yards she lays aback,
`scripts.lateens_forward_of`: said hove to inside her band, her mizen lateen hauled aft and worked
by her watch, her lying-to canvas set and reefed by the heave-to) reaches by what a ship files, and
none of today's twenty-two files has her rig. A change that moved another rig's heave-to (its "Hove
to" said ten seconds late) passed every test before this one. The polacre's two files, the rig the
rule is for, are held beside them since her builder merged the heave-to (2026-12-18). Each file from
a settle in 15 kn by day, truth 7-722's (seed 7, the wind from the north, steady; her head 292.5 at
5 kn, all hands called, plain sail braced sharp up on the starboard tack, half an hour run and ten
minutes more trimmed every two), `heave to` and fifteen minutes run: every line with its tick from
the order, the count of each kind, and the state she is left in (her hove-to record, her way and her
head off the wind). Written out as they are said and not as a digest, so that a moved line is read
where it moved. Printed by the engine's scratch harness (`guard_gen.py`, nudge 233) on the hash's
tree, and read line by line before it was committed."""

from __future__ import annotations

import math
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario

ROOT = Path(__file__).resolve().parents[1]
SKIP = ("ship.leeway", "clock.bell")


def heave_to_record(name: str, settle_s: int = 1800, run_s: int = 900) -> dict[str, Any]:
    """The file's heave-to at the guard's wind, as the guard holds it: settled `settle_s` and ten
    minutes trimmed, then hove to and run `run_s` (the trimmed case below settles ten minutes)."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
        start_time=datetime(1805, 6, 1, 10, 0, 0),
    )
    world = make_world(7, str(ROOT / "data" / "ships" / f"{name}.yaml"), scenario)
    for order in ("call all hands", "set plain sail", "brace sharp up on the starboard tack"):
        world.submit(order)
    world.run(settle_s)
    for i in range(600):
        if i % 120 == 0:
            world.submit("trim sails")
        world.tick()
    n0 = len(world.log.all())
    world.submit("heave to")
    t0 = world.log.all()[n0].tick
    world.run(run_s)
    said = [e for e in world.log.all()[n0:] if e.kind not in SKIP]
    ship = world.ship
    record = ship.extra.get("hove_to")
    off = abs(units.relative_bearing(ship.dyn.heading, world.wind.direction_from))
    return {
        "lines": tuple((e.tick - t0, e.kind, e.text) for e in said),
        "counts": dict(sorted(Counter(e.kind for e in said).items())),
        "hove_to": None if record is None else _plain(record),
        "way_kn": round(units.ms_to_knots(ship.dyn.u), 2),
        "off_deg": round(math.degrees(off), 1),
    }


def _plain(record: dict[str, Any]) -> dict[str, Any]:
    """Her hove-to record as plain values, keys in order, figures to four places."""
    out: dict[str, Any] = {}
    for key in sorted(record):
        value = record[key]
        if isinstance(value, float):
            value = round(value, 4)
        elif isinstance(value, (list, tuple)):
            value = tuple(round(v, 4) if isinstance(v, float) else v for v in value)
        out[key] = value
    return out


# Printed by `guard_gen.py` (the engine's scratch harness, nudge 233) on this tree.
HEAVE_TO_LINES: dict[str, dict[str, Any]] = {
    "bilander": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.waiting",
                "'Heave to' will follow 'brace the crossjack', which the hands are still at.",
            ),
            (125, "yard.braced", "Braced seven yards to the wind; 30° to 62° from square."),
            (125, "evolution.started", "Man the mainsail sheet."),
            (
                125,
                "evolution.waiting",
                "Not hands enough on deck to heave to; the hands are trimming the mainsail.",
            ),
            (160, "evolution.started", "Man the fore topmast staysail sheet."),
            (
                160,
                "evolution.short_handed",
                "Only three hands to the jib; the rest are trimming the fore topmast staysail.",
            ),
            (160, "evolution.started", "Man the jib sheet."),
            (
                160,
                "evolution.waiting",
                "Not hands enough on deck to trim the mainsail; the hands are trimming the fore "
                "topmast staysail and the jib.",
            ),
            (
                175,
                "evolution.short_handed",
                "Only four hands to the mainsail; the rest are trimming the jib.",
            ),
            (175, "evolution.started", "Man the mainsail sheet."),
            (
                175,
                "evolution.waiting",
                "Not hands enough on deck to trim the fore topmast staysail; the hands are "
                "trimming the jib and the mainsail.",
            ),
            (
                199,
                "sail.trimmed",
                "Trimmed the sheets of the mainsail, the fore topmast staysail and the jib; 22° "
                "to 27° off the centreline.",
            ),
            (
                199,
                "evolution.short_handed",
                "Only three hands to the fore topmast staysail; the rest are trimming the "
                "mainsail.",
            ),
            (199, "evolution.started", "Man the fore topmast staysail sheet."),
            (
                199,
                "evolution.waiting",
                "Not hands enough on deck to trim the jib; the hands are trimming the mainsail "
                "and the fore topmast staysail.",
            ),
            (218, "evolution.started", "Man the jib sheet."),
            (
                218,
                "evolution.waiting",
                "Not hands enough on deck to trim the mainsail; the hands are trimming the fore "
                "topmast staysail and the jib.",
            ),
            (
                233,
                "evolution.short_handed",
                "Only four hands to the mainsail; the rest are trimming the fore topmast staysail.",
            ),
            (233, "evolution.started", "Man the mainsail sheet."),
            (
                233,
                "evolution.waiting",
                "Not hands enough on deck to trim the jib; the hands are trimming the fore "
                "topmast staysail and the mainsail.",
            ),
            (
                238,
                "sail.trimmed",
                "Trimmed the sheets of the mainsail, the jib and the fore topmast staysail; 25° "
                "to 29° off the centreline.",
            ),
            (
                238,
                "evolution.short_handed",
                "Only three hands to the fore topmast staysail; the rest are trimming the "
                "mainsail.",
            ),
            (238, "evolution.started", "Man the fore topmast staysail sheet."),
            (276, "evolution.started", "Man the jib sheet."),
            (
                276,
                "evolution.waiting",
                "Not hands enough on deck to trim the mainsail; the hands are trimming the fore "
                "topmast staysail and the jib.",
            ),
            (
                277,
                "evolution.short_handed",
                "Only three hands to the mainsail; the rest are trimming the jib.",
            ),
            (277, "evolution.started", "Man the mainsail sheet."),
            (
                277,
                "evolution.waiting",
                "Not hands enough on deck to trim the fore topmast staysail; the hands are "
                "trimming the jib and the mainsail.",
            ),
            (
                291,
                "sail.trimmed",
                "Trimmed the sheets of the mainsail, the fore topmast staysail and the jib; 24° "
                "to 27° off the centreline.",
            ),
            (291, "evolution.started", "Man the fore topmast staysail sheet."),
            (
                291,
                "evolution.waiting",
                "Not hands enough on deck to trim the jib; the hands are trimming the mainsail "
                "and the fore topmast staysail.",
            ),
            (306, "evolution.started", "Man the jib sheet."),
            (
                306,
                "evolution.waiting",
                "Not hands enough on deck to trim the fore topmast staysail; the hands are "
                "trimming the mainsail and the jib.",
            ),
            (321, "evolution.started", "Man the fore topmast staysail sheet."),
            (
                321,
                "evolution.waiting",
                "Not hands enough on deck to trim the jib; the hands are trimming the mainsail "
                "and the fore topmast staysail.",
            ),
            (336, "evolution.started", "Man the jib sheet."),
            (
                351,
                "evolution.short_handed",
                "Only four hands to heave to; the rest are trimming the mainsail.",
            ),
            (351, "evolution.step", "Hauled up the courses; eased off the mainsail sheet."),
            (351, "evolution.step", "Clewed up the fore topgallant."),
            (
                351,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (351, "evolution.started", "Hands to the after braces; heave to."),
            (
                352,
                "sail.trimmed",
                "Trimmed the sheets of the fore topmast staysail, the jib and the mainsail; 24° "
                "to 43° off the centreline.",
            ),
            (
                352,
                "evolution.short_handed",
                "Only three hands to the mainsail; the rest are heaving to.",
            ),
            (352, "evolution.started", "Man the mainsail sheet."),
            (
                420,
                "sail.trimmed",
                "Trimmed the sheets of the fore topmast staysail, the jib and the mainsail; 24° "
                "to 43° off the centreline.",
            ),
            (
                453,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.short_handed": 8,
            "evolution.started": 16,
            "evolution.step": 3,
            "evolution.waiting": 12,
            "order.accepted": 1,
            "sail.trimmed": 5,
            "ship.hove_to": 1,
            "yard.braced": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 448.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.9529,
            "yards": ("main.crossjack.yard", "main.topsail.yard", "main.topgallant.yard"),
        },
        "way_kn": 0.95,
        "off_deg": 65.1,
    },
    "boat-cutter-23": {
        "lines": (
            (
                0,
                "order.rejected",
                "Order not carried out ('heave to'): No head sail is set to haul to windward, nor "
                "a topsail to lay aback.",
            ),
        ),
        "counts": {"order.rejected": 1},
        "hove_to": None,
        "way_kn": 0.58,
        "off_deg": 99.8,
    },
    "boat-cutter-28": {
        "lines": (
            (
                0,
                "order.rejected",
                "Order not carried out ('heave to'): No head sail is set to haul to windward, nor "
                "a topsail to lay aback.",
            ),
        ),
        "counts": {"order.rejected": 1},
        "hove_to": None,
        "way_kn": 0.6,
        "off_deg": 99.9,
    },
    "boat-launch-25": {
        "lines": (
            (
                0,
                "order.rejected",
                "Order not carried out ('heave to'): No head sail is set to haul to windward, nor "
                "a topsail to lay aback.",
            ),
        ),
        "counts": {"order.rejected": 1},
        "hove_to": None,
        "way_kn": 0.58,
        "off_deg": 98.8,
    },
    "boat-launch-31": {
        "lines": (
            (
                0,
                "order.rejected",
                "Order not carried out ('heave to'): No head sail is set to haul to windward, nor "
                "a topsail to lay aback.",
            ),
        ),
        "counts": {"order.rejected": 1},
        "hove_to": None,
        "way_kn": 0.63,
        "off_deg": 99.9,
    },
    "boat-yawl-16": {
        "lines": (
            (
                0,
                "order.rejected",
                "Order not carried out ('heave to'): No head sail is set to haul to windward, nor "
                "a topsail to lay aback.",
            ),
        ),
        "counts": {"order.rejected": 1},
        "hove_to": None,
        "way_kn": 0.6,
        "off_deg": 99.3,
    },
    "brig": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses; eased off the spanker sheet."),
            (1, "evolution.step", "Clewed up the fore topgallant."),
            (
                1,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                144,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 3,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 757.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.015,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 1.0661,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
        },
        "way_kn": 1.07,
        "off_deg": 64.1,
    },
    "coastguard-tartane": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.step",
                "The jib sheet to windward; braced the topsail aback; helm a-lee.",
            ),
            (1, "evolution.step", "Trimmed the mainsail and the mizen sheets to the wind."),
            (1, "evolution.started", "Hands to the braces; heave to."),
            (
                109,
                "ship.hove_to",
                "Hove to on the starboard tack, topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 2,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "headsail": "jib",
            "kept_s": 792.0,
            "off_mean": 1.0413,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.8283,
            "way_s": 0.0,
            "yards": ("main.topsail.yard", "main.treou.yard"),
        },
        "way_kn": 0.83,
        "off_deg": 59.7,
    },
    "corvette-20": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses; brailed up the spanker."),
            (1, "evolution.step", "Clewed up the fore topgallant."),
            (
                1,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                133,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 3,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 768.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.62,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
        },
        "way_kn": 0.62,
        "off_deg": 60.1,
    },
    "cutter": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.step",
                "Hauled flat aft the mainsail sheet; the foresail sheet to windward; braced the "
                "topsail aback; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the braces; heave to."),
            (
                140,
                "ship.hove_to",
                "Hove to on the starboard tack, topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 1,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "headsail": "fore.staysail",
            "kept_s": 761.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 1.8739,
            "yards": ("square_sail.yard", "topsail.yard", "topgallant.yard"),
        },
        "way_kn": 1.87,
        "off_deg": 47.3,
    },
    "frigate-36": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses; brailed up the spanker."),
            (1, "evolution.step", "Clewed up the fore topgallant."),
            (
                1,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                221,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 3,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 680.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.8773,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
        },
        "way_kn": 0.88,
        "off_deg": 61.5,
    },
    "hermaphrodite-brig": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses."),
            (
                1,
                "evolution.step",
                "Hauled flat aft the mainsail sheet; the fore staysail sheet to windward; braced "
                "the fore topsail aback; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                124,
                "ship.hove_to",
                "Hove to on the starboard tack, fore topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 2,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "headsail": "fore.staysail",
            "kept_s": 777.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 2.9543,
            "yards": ("fore.yard", "fore.topsail.yard", "fore.topgallant.yard", "fore.royal.yard"),
        },
        "way_kn": 2.95,
        "off_deg": 51.2,
    },
    "lugger": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Lowered the foresail and the mainsail."),
            (
                1,
                "evolution.step",
                "Hauled flat aft the mizen sheet; the jib sheet to windward; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the sheets; heave to."),
            (
                86,
                "ship.hove_to",
                "Hove to on the starboard tack, under her fore-and-aft canvas, jib sheet to "
                "windward, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 2,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "headsail": "jib",
            "kept_s": 815.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.4452,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": -1.5281,
            "yards": (),
        },
        "way_kn": -1.52,
        "off_deg": 83.8,
    },
    "merchant-brig": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.waiting",
                "'Heave to' will follow 'brace the fore topgallant yard', which the hands are "
                "still at.",
            ),
            (
                77,
                "evolution.short_handed",
                "Only three hands to the fore topmast staysail; the rest are bracing the main "
                "yard.",
            ),
            (77, "evolution.started", "Man the fore topmast staysail sheet."),
            (
                107,
                "evolution.short_handed",
                "Only three hands to the jib; the rest are bracing the main topsail yard.",
            ),
            (107, "evolution.started", "Man the jib sheet."),
            (
                141,
                "sail.trimmed",
                "Trimmed the sheets of the spanker, the fore topmast staysail and the jib; 15° to "
                "18° off the centreline.",
            ),
            (177, "yard.braced", "Braced eight yards to the wind; 54° to 62° from square."),
            (177, "evolution.step", "Hauled up the courses; eased off the spanker sheet."),
            (177, "evolution.step", "Clewed up the fore topgallant."),
            (
                177,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (177, "evolution.started", "Hands to the after braces; heave to."),
            (
                326,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.short_handed": 2,
            "evolution.started": 3,
            "evolution.step": 3,
            "evolution.waiting": 1,
            "order.accepted": 1,
            "sail.trimmed": 1,
            "ship.hove_to": 1,
            "yard.braced": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 575.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.015,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 1.0659,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
        },
        "way_kn": 1.07,
        "off_deg": 64.1,
    },
    # the polacre's two files (her builder's merge of the heave-to, 2026-12-18): printed by her
    # builder's scratch harness with this module's own `heave_to_record`, and read line by line.
    # Printed again with her fore lateen's clew on her rail (the owner's P-9, 2026-12-18), every
    # line the same: the trader's every tick as before, "Hove to" at 860 s, her way at the end
    # 0.97 kn (0.98); the polacre of war's first two steps at 79 s (78), each after them a second
    # or two later, "Hove to" at 695 s (693), her watch's mizen sheet kept 206 s (208)
    "merchant-xebec": {
        "lines": (
            (
                0,
                "order.rejected",
                "Order not carried out ('heave to'): She will not lie to under her lateens: there "
                "is no sail to bring her to; 'scud' runs her before the wind instead.",
            ),
        ),
        "counts": {"order.rejected": 1},
        "hove_to": None,
        "way_kn": 6.16,
        "off_deg": 67.5,
    },
    "polacre": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.started",
                "Hands to close-reef the main topsail and reef the foresail in turn, to heave to "
                "under her lying-to canvas; she is laid to when they are done, her main staysail "
                "set.",
            ),
            (
                78,
                "evolution.step",
                "Settled the main topsail halyards and clewed down; hauled out the reef tackles.",
            ),
            (272, "evolution.step", "Laid out and passed the earings of the main topsail."),
            (388, "sail.reefed", "Reefed the main topsail; now set, 3 reefs."),
            (427, "evolution.step", "Eased the foresail sheet and brailed it in."),
            (581, "evolution.step", "Tied the points along the reef band of the foresail."),
            (620, "sail.reefed", "Reefed the foresail; now set, 1 reef."),
            (620, "evolution.step", "Hauled up the courses."),
            (
                620,
                "evolution.step",
                "Braced the main topsail aback; hauled aft the head sheets; helm a-lee.",
            ),
            (
                620,
                "evolution.step",
                "Set the main staysail, its sheet flat aft; eased the foresail sheet and hauled "
                "aft the mizen sheet to lie to.",
            ),
            (620, "evolution.started", "Hands to the after braces; heave to."),
            (
                860,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail close reefed to the mast, foresail "
                "reefed, main staysail set, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 2,
            "evolution.step": 7,
            "order.accepted": 1,
            "sail.reefed": 2,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "band": True,
            "boxed": False,
            "canvas": ("main.topsail", "fore.lateen", "main.staysail"),
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 41.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 1.3037,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard"),
        },
        "way_kn": 0.97,
        "off_deg": 52.3,
    },
    "polacre-of-war": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.started",
                "Hands to close-reef the main topsail and reef the foresail, to heave to under her "
                "lying-to canvas; she is laid to when they are done, her main staysail set.",
            ),
            (
                79,
                "evolution.step",
                "Settled the main topsail halyards and clewed down; hauled out the reef tackles.",
            ),
            (79, "evolution.step", "Eased the foresail sheet and brailed it in."),
            (275, "evolution.step", "Laid out and passed the earings of the main topsail."),
            (391, "evolution.step", "Tied the points along the reef band of the foresail."),
            (392, "sail.reefed", "Reefed the main topsail; now set, 3 reefs."),
            (468, "sail.reefed", "Reefed the foresail; now set, 1 reef."),
            (468, "evolution.step", "Hauled up the courses."),
            (
                468,
                "evolution.step",
                "Braced the main topsail aback; hauled aft the head sheets; helm a-lee.",
            ),
            (
                468,
                "evolution.step",
                "Set the main staysail, its sheet flat aft; eased the foresail sheet and hauled "
                "aft the mizen sheet to lie to.",
            ),
            (468, "evolution.started", "Hands to the after braces; heave to."),
            (
                695,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail close reefed to the mast, foresail "
                "reefed, main staysail set, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 2,
            "evolution.step": 7,
            "order.accepted": 1,
            "sail.reefed": 2,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "band": True,
            "boxed": False,
            "canvas": ("main.topsail", "fore.lateen", "main.staysail"),
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 206.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.6793,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard"),
        },
        "way_kn": 0.54,
        "off_deg": 54.9,
    },
    "privateer-schooner": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.step",
                "Hauled flat aft the mainsail sheet; the fore staysail sheet to windward; braced "
                "the fore topsail aback; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the head braces; heave to."),
            (
                139,
                "ship.hove_to",
                "Hove to on the starboard tack, fore topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 1,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "headsail": "fore.staysail",
            "kept_s": 762.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 2.5039,
            "yards": ("fore.topsail.yard", "fore.topgallant.yard"),
        },
        "way_kn": 2.5,
        "off_deg": 49.1,
    },
    "razee-44": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses; brailed up the spanker."),
            (1, "evolution.step", "Clewed up the fore topgallant."),
            (
                1,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                195,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 3,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 706.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.7499,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
        },
        "way_kn": 0.75,
        "off_deg": 61.7,
    },
    "seventy-four": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses; brailed up the mizzen course."),
            (1, "evolution.step", "Clewed up the fore topgallant."),
            (
                1,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                209,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 3,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 692.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.701,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
        },
        "way_kn": 0.7,
        "off_deg": 61.8,
    },
    "sixty-four": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses; brailed up the mizzen course."),
            (1, "evolution.step", "Clewed up the fore topgallant."),
            (
                1,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                199,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 3,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 702.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.6697,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
        },
        "way_kn": 0.67,
        "off_deg": 61.5,
    },
    "smack": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.step",
                "Hauled flat aft the mainsail sheet; the foresail sheet to windward; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the sheets; heave to."),
            (
                136,
                "ship.hove_to",
                "Hove to on the starboard tack, under her fore-and-aft canvas, foresail sheet to "
                "windward, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 1,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "headsail": "fore.staysail",
            "kept_s": 765.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 2.5067,
            "yards": (),
        },
        "way_kn": 2.51,
        "off_deg": 46.4,
    },
    "tartane": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.step",
                "The jib sheet to windward; braced the topsail aback; helm a-lee.",
            ),
            (1, "evolution.step", "Trimmed the mainsail and the mizen sheets to the wind."),
            (1, "evolution.started", "Hands to the braces; heave to."),
            (
                109,
                "ship.hove_to",
                "Hove to on the starboard tack, topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 2,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "headsail": "jib",
            "kept_s": 792.0,
            "off_mean": 1.0412,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.8289,
            "way_s": 0.0,
            "yards": ("main.topsail.yard", "main.treou.yard"),
        },
        "way_kn": 0.83,
        "off_deg": 59.7,
    },
    "three-decker": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses; brailed up the mizzen course."),
            (1, "evolution.step", "Clewed up the fore topgallant."),
            (
                1,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                250,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 3,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "kept_s": 651.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 0.7046,
            "yards": ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
        },
        "way_kn": 0.71,
        "off_deg": 62.0,
    },
    "topsail-schooner": {
        "lines": (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.step",
                "Hauled flat aft the mainsail sheet; the fore staysail sheet to windward; braced "
                "the fore topsail aback; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the head braces; heave to."),
            (
                139,
                "ship.hove_to",
                "Hove to on the starboard tack, fore topsail to the mast, helm a-lee.",
            ),
        ),
        "counts": {
            "evolution.started": 1,
            "evolution.step": 1,
            "order.accepted": 1,
            "ship.hove_to": 1,
        },
        "hove_to": {
            "abaft_s": 0.0,
            "boxed": False,
            "full_s": 0.0,
            "hands_asked_s": 1.0,
            "headsail": "fore.staysail",
            "kept_s": 762.0,
            "round_s": 0.0,
            "said_watch": "Forenoon watch",
            "sheets": 0.0,
            "sheets_set": True,
            "sign": 1.0,
            "watch": "larboard",
            "way_kn": 2.5039,
            "yards": ("fore.topsail.yard", "fore.topgallant.yard"),
        },
        "way_kn": 2.5,
        "off_deg": 49.1,
    },
    "xebec": {
        "lines": (
            (
                0,
                "order.rejected",
                "Order not carried out ('heave to'): She will not lie to under her lateens: there "
                "is no sail to bring her to; 'scud' runs her before the wind instead.",
            ),
        ),
        "counts": {"order.rejected": 1},
        "hove_to": None,
        "way_kn": 6.14,
        "off_deg": 67.5,
    },
}


@pytest.mark.parametrize("name", sorted(HEAVE_TO_LINES))
def test_each_of_todays_files_heave_to_is_said_as_it_was(name):
    """Each of today's files, its heave-to's lines, their ticks and the state she is left in, as
    held above. A file held and gone fails; a file added since is not held here, its own truths
    holding it. The polacre's two are held here beside the twenty-two (her builder's merge of the
    heave-to, 2026-12-18); old: not held here, her own truths alone holding them. And the xebec's
    two (her builder's merge of the words hash, 2026-12-18), each refused in words, her lateens no
    sail to bring her to, `scud` named (the engine's words' follow-up; old: none named), and left
    67.5 degrees off at her way; old: not held here, her own test alone holding the King's
    (`tests/test_xebec.py`)."""
    assert (ROOT / "data" / "ships" / f"{name}.yaml").exists(), name
    held = HEAVE_TO_LINES[name]
    now = heave_to_record(name)
    assert now["lines"] == held["lines"]
    assert now == held


# The guard trimmed for the fast tier (the lead's nudge 259, item (d)): the test above is slow, so
# a push's check would not see another rig's "Hove to" said late. Two rigs, a square rig manned by
# her after braces and a vessel of one mast, each settled ten minutes and ten more trimmed, hove to
# and run five minutes: every line with its tick from the order, and the yards she lies by.
# Measured on the words' hash's tree (2.6 and 1.2 s beside a run of the slow tier on four workers).
TRIMMED_LINES: dict[str, tuple[tuple[tuple[int, str, str], ...], tuple[str, ...]]] = {
    "brig": (
        (
            (0, "order.accepted", "Order: heave to."),
            (1, "evolution.step", "Hauled up the courses; eased off the spanker sheet."),
            (1, "evolution.step", "Clewed up the fore topgallant."),
            (
                1,
                "evolution.step",
                "Braced the main topsail aback; braced up the other yards; hauled aft the head "
                "sheets; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the after braces; heave to."),
            (
                139,
                "ship.hove_to",
                "Hove to on the starboard tack, main topsail to the mast, helm a-lee.",
            ),
        ),
        ("main.yard", "main.topsail.yard", "main.topgallant.yard", "main.royal.yard"),
    ),
    "cutter": (
        (
            (0, "order.accepted", "Order: heave to."),
            (
                1,
                "evolution.step",
                "Hauled flat aft the mainsail sheet; the foresail sheet to windward; braced the "
                "topsail aback; helm a-lee.",
            ),
            (1, "evolution.started", "Hands to the braces; heave to."),
            (
                140,
                "ship.hove_to",
                "Hove to on the starboard tack, topsail to the mast, helm a-lee.",
            ),
        ),
        ("square_sail.yard", "topsail.yard", "topgallant.yard"),
    ),
}


@pytest.mark.parametrize("name", sorted(TRIMMED_LINES))
def test_a_trimmed_heave_to_of_two_rigs_is_said_at_its_tick(name):
    """The brig and the cutter hove to from a ten-minute settle: every line at its tick from the
    order, "Hove to" among them, and the yards she lies by. A change that says another rig's
    "Hove to" late fails here, in the fast tier."""
    lines, yards = TRIMMED_LINES[name]
    now = heave_to_record(name, settle_s=600, run_s=300)
    assert now["lines"] == lines
    assert now["hove_to"] is not None and now["hove_to"]["yards"] == yards
