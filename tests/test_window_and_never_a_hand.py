"""Package 135: the view is a window and never a hand (the plan's first rule).

The game sails alike whether she is looked at or not: watched throughout by a page and by a
model's picture, her log, her save, her place, every note kept in each crewed ship and every one of
the game's random streams are those of the same game sailed with nobody looking. (Step 9's reader
made the ships in sight's reading draw on the game's random streams, and nine of the view's test
files passed: the lead's nudge 334, must 3.)

It is a slow test (`SLOW_TESTS`, tests/conftest.py): a run of this file without `--slow` runs
nothing.
"""

from __future__ import annotations

import json
import re
from typing import Any

import pytest

from freesail import units
from freesail.agents.pictures import SHIP
from freesail.api import queries, viewer_coast, viewer_ships
from freesail.ui.painter import Painter
from tests.messages_api import Canvas
from tests.test_picture_gl import _seat
from tests.test_view_payload import scenario_world

WATCHED_S = 420  # seven minutes: the lookout's, and the crewed ships' looks and work in them
LOOKS_S = 20  # the page's and the picture's look, on the minute and off it
SALT = "0" * 32  # the doors' salt is drawn at random by design and lies in the save: one for both


def _look(world: Any, painter: Painter) -> dict[str, int]:
    """Everything a page asks at a look, and a model's picture beside it: what was seen of each."""
    snap = queries.snapshot(world)
    drawings = [viewer_ships.graph_of(world, s["key"]) for s in snap["ships"]]
    coast = viewer_coast.coast_view(world)
    pic = painter.paint_for(
        world, _seat(world), SHIP, "leeward", units.time_stamp(world.clock.ship_time)
    )
    return {
        "ships": len(snap["ships"]),
        "drawings": sum(d is not None for d in drawings),
        "coast": int(coast is not None),
        "pictures": int(not isinstance(pic, str)),
    }


def _sailed(name: str, watched: bool) -> tuple[Any, dict[str, int]]:
    """The scenario sailed for WATCHED_S, looked at throughout or not at all; the count of each
    thing seen."""
    world = scenario_world(name)
    world.__dict__["sail_salt"] = SALT
    canvas = Canvas(5, 4)
    painter, seen = Painter(canvas, gl=True), {}
    for _ in range(0, WATCHED_S, LOOKS_S):
        if watched:
            for what, n in _look(world, painter).items():
                seen[what] = seen.get(what, 0) + n
        world.run(LOOKS_S)
    if watched:  # the picture was handed her coast and the ships' drawings, and was made of them
        assert any(a.get("coast") for a in canvas.asked) and any(a["graphs"] for a in canvas.asked)
    return world, seen


def _notes(ship: Any) -> dict[str, str]:
    """Everything kept in a ship: her notes (`ship.extra`), and what is held on each part of her
    (her motion, her rig: a note left there is in no save), an object without words of its own
    told by its kind."""
    notes = {k: repr(v) for k, v in ship.extra.items()}
    for part, held in vars(ship).items():
        fields = vars(held) if hasattr(held, "__dict__") else {}
        notes |= {f"{part}.{k}": repr(v) for k, v in fields.items()}
    return notes


def _state(world: Any) -> dict[str, Any]:
    """What a look might have moved: the log, the save, her place, the notes kept in each crewed
    ship (`_notes`), and where each random stream of the game's stands (one that a look alone made
    would be a stream more)."""
    streams = world.rng._streams
    ships = {"her own": world.ship}
    ships |= {v.id: v.crew.ship for v in world.vessels.vessels if v.crew is not None}
    notes = {f"{who}, {k}": v for who, ship in ships.items() for k, v in _notes(ship).items()}
    return {
        "lines": len(world.log),
        "log": world.log.digest(),
        "save": json.dumps(world.save(), sort_keys=True, default=str),
        "place": (world.position.lat_deg, world.position.lon_deg),
        # an object's address is taken out of its words; in capitals too, as Windows prints it
        # ("0x0000016F67298CD0"; whole run 300, Windows slow shard 0; so under 3.11 and 3.12)
        "notes": {k: hash(re.sub(r"0x[0-9a-fA-F]+", "", v)) for k, v in sorted(notes.items())},
        "streams": {name: hash(s.getstate()) for name, s in sorted(streams.items())},
    }


@pytest.mark.parametrize("name", ["encounter"])
def test_a_game_watched_throughout_is_the_game_nobody_looks_at(name):
    """One scenario with a crewed ship in sight and the coast by, sailed twice from the same start:
    once with a snapshot, each ship's drawing, the coast and a model's picture asked throughout."""
    alone, _ = _sailed(name, watched=False)
    seen_by, seen = _sailed(name, watched=True)
    looks = WATCHED_S // LOOKS_S  # each thing asked was given at every look
    assert seen["coast"] == seen["pictures"] == looks, seen
    assert seen["ships"] == seen["drawings"] >= looks, seen
    assert all(getattr(v.crew, "awake", False) for v in seen_by.vessels.vessels)  # crewed ships
    a, b = _state(alone), _state(seen_by)
    for what in a:
        assert a[what] == b[what], what
