"""No ship sails or fights otherwise for how she is drawn (package 135, the groundwork).

Each ship's file with what is only drawn taken out of it is the same as a sum kept of it here. So a
ship may be given her captain's rooms, her tops, her channels and her galleries, ship by ship, and
nothing of her sailing, her guns or her people has moved by it. Where that is meant to move, her sum
here moves with it, with the reason in `docs/dev/TuningNotes.md`.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from typing import Any

import pytest
import yaml
from test_ship_gl_depth import SHIPS

from freesail.combat.places import covered_decks
from freesail.ship.loader import ship_from_dict
from freesail.ship.schema import DRAWN_WITHIN

# What is only drawn: of her hull her walls, her rooms and her galleries' own figures
# (`DRAWN_WITHIN`), and her stern's windows and galleries; of a mast its top and its channel, with
# the sizes of the ropes set up to it. And of her lines their `marks`, which say what of them is
# judged, and her decks', of which the fighting reads only which of her gun decks are covered
# (`combat.places.covered_decks`): that is in her sum, and so a deck may be added for a cabin.
OF_HER_LINES = ("marks", "decks_m")
OF_HER_STERN, OF_A_MAST = ("lights_m", "galleries_m"), ("top", "channel")

KEPT: dict[str, str] = {
    "bilander.yaml": "36f79f73425a6e90",
    "boat-barge-32.yaml": "0769bc8c8da10bfd",
    "boat-barge-34.yaml": "bd283c009416904b",
    "boat-cutter-18.yaml": "46d4266a80254194",
    "boat-cutter-23.yaml": "7f780f3b946f1d9f",
    "boat-cutter-25.yaml": "5a7db9928abc8bef",
    "boat-cutter-27.yaml": "8ae72bb84f3d8972",
    "boat-cutter-28.yaml": "6500284099aed626",
    "boat-cutter-30.yaml": "f3543ef9ae6a4f0f",
    "boat-jolly-boat-18.yaml": "87890a4522b3ae7f",
    "boat-jolly-boat-20.yaml": "2d3909af3fdd9e21",
    "boat-jolly-boat-21.yaml": "082ce56c9dd4414c",
    "boat-launch-18.yaml": "a738ab64bcf1f541",
    "boat-launch-19.yaml": "5a660245427fa82f",
    "boat-launch-20.yaml": "1669fb1f07f0d523",
    "boat-launch-24.yaml": "eec8961ba9efd4a0",
    "boat-launch-25.yaml": "57ed366232801f3b",
    "boat-launch-28.yaml": "1ec4b28309750a8f",
    "boat-launch-31.yaml": "3f72e460075a0039",
    "boat-launch-33.yaml": "5e669f19a5593003",
    "boat-long-boat-20.yaml": "5221a94a7247b9f2",
    "boat-long-boat-22.yaml": "f0fa3efe1ac11a0e",
    "boat-pinnace-28.yaml": "c0ec76313eafb717",
    "boat-pinnace-30.yaml": "b42d97199cf9bb9a",
    "boat-punt-12.yaml": "4872b003613c5e20",
    "boat-yawl-11.yaml": "94744296273e2d2d",
    "boat-yawl-16.yaml": "08ea5965385b1cdd",
    "boat-yawl-18.yaml": "203672073b75bc04",
    "brig.yaml": "8a94c41223e3c864",
    "coastguard-tartane.yaml": "ffa953c7756e3492",
    "corvette-20.yaml": "9da6850d90a9eeec",
    "cutter.yaml": "cce130819e235369",
    "frigate-36.yaml": "71c463c7a475b5ff",
    "hermaphrodite-brig.yaml": "6227af3285f2dc30",
    "lugger.yaml": "06e4a17f55fc696b",
    "merchant-brig.yaml": "1854f4a496f8ab3c",
    "merchant-xebec.yaml": "f00cae1748b6d8ca",
    "polacre-of-war.yaml": "589a20258df72bde",
    "polacre.yaml": "55205af71f6bf8f1",
    "privateer-schooner.yaml": "9d39886fdc7b10f3",
    "razee-44.yaml": "a537009dd680056c",
    "seventy-four.yaml": "75af1310c143699f",
    "sixty-four.yaml": "998748ffb0943204",
    "smack.yaml": "8eb9b4d9c1d825fd",
    "tartane.yaml": "d0d85c9925fc0c8e",
    "three-decker.yaml": "12a583cd0e227351",
    "topsail-schooner.yaml": "947ab0146edfda2c",
    "xebec.yaml": "5e44bd2e09e51799",
}


def _without(doc: dict[str, Any], lines: tuple[str, ...] = OF_HER_LINES) -> dict[str, Any]:
    """`doc`, a ship's file or the spec read from it, without what is only drawn."""
    hull = {k: v for k, v in doc["hull"].items() if k not in DRAWN_WITHIN}
    profile = {k: v for k, v in (hull.get("profile") or {}).items() if k not in lines}
    form = dict(profile.get("form") or {})
    form["stern"] = {k: v for k, v in (form.get("stern") or {}).items() if k not in OF_HER_STERN}
    hull["profile"] = {**profile, "form": form}
    spars = [{k: v for k, v in spar.items() if k not in OF_A_MAST} for spar in doc["spars"]]
    return {**doc, "hull": hull, "spars": spars}


def _sum(doc: dict[str, Any]) -> str:
    """A sum of `doc` by what it says: 2 is 2.0, and no matter in what order."""

    def plain(v: Any) -> Any:
        if isinstance(v, dict):
            return {str(k): plain(x) for k, x in v.items()}
        if isinstance(v, list | tuple):
            return [plain(x) for x in v]
        return float(v) if isinstance(v, int) and not isinstance(v, bool) else v

    told = json.dumps(plain(doc), sort_keys=True, default=str)
    return hashlib.sha256(told.encode("utf-8")).hexdigest()[:16]


@pytest.mark.parametrize("name", sorted(p.name for p in SHIPS.glob("*.yaml")))
def test_no_ship_sails_or_fights_otherwise_for_how_she_is_drawn(name):
    doc = yaml.safe_load((SHIPS / name).read_text("utf-8"))
    ship = ship_from_dict(doc, source=f"{name}, a test's")
    told = _sum({**_without(doc), "covered decks": sorted(covered_decks(ship))})
    assert told == KEPT.get(name), (
        f"{name} says something else of how she sails or fights. If it is meant, put her new sum, "
        f'"{told}", in KEPT, and in docs/dev/TuningNotes.md what moved and why.'
    )
    # and the game reads nothing else of her from what is only drawn
    bare = ship_from_dict(_without(doc, ("marks",)), source=f"{name}, a test's")
    full, less = (dataclasses.asdict(s.spec) for s in (ship, bare))
    assert _sum(_without(full)) == _sum(_without(less))
