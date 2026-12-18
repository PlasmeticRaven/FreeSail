"""Truth 7-908 e (carried fault 142): a boarded ship's checkpoint is read back, mid-fight
and after it, and sails on the same.

The fight on deck (`combat.boarding.Fight`) is one object in both ships' `extra`, kept
there when the fight is over. It held both Ships and both worlds, a hull's façade among
them, and was in no checkpoint of the census: from a game's first boarding no checkpoint
of it was read back. It is plain data now (the two ships by their ids), admitted to the
checkpoint by its tool (`tools/checkpoint_names.py --write`), and the census holds a
boarding (`boarding_world`).
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from freesail.combat import boarding as B
from freesail.core import replay

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import checkpoint_names as C  # noqa: E402


def digests(world: Any) -> dict[str, str]:
    """The log's digest of the World and of each of its hulls, by her id."""
    out = {"": world.log.digest()}
    for hid, hull in (world.__dict__.get("hulls") or {}).items():
        out[str(hid)] = hull.log.digest()
    return out


def fight_state(world: Any) -> tuple[Any, ...]:
    """The fight as both ships hold it: its count and its sides by id, and whether the
    two ships hold one fight."""
    f = B.fight_of(world.ship)
    assert f is not None
    hers = next(h.ship for hid, h in world.__dict__["hulls"].items() if hid == f.defender_id)
    return (
        B.fight_of(hers) is f,
        f.attacker_id,
        f.defender_id,
        f.round,
        f.over,
        f.lost_attack,
        f.lost_defence,
        B.side_of(f, world.ship, world),
        B.side_of(f, hers, world),
    )


def read_back_and_sail_on(world: Any, path: Path) -> Any:
    """The checkpoint written and read back: every hull's log the play's, the fight as it
    stood, and both the same again after ten minutes sailed on."""
    replay.write_checkpoint(world, path)
    _, again = replay.read_checkpoint(path)  # refused on the trunk: Fight not admitted
    assert digests(again) == digests(world)
    assert fight_state(again) == fight_state(world)
    world.run(600)
    again.run(600)
    assert digests(again) == digests(world)
    assert fight_state(again) == fight_state(world)
    return again


def test_truth_7_908_e_a_boarded_ships_checkpoint_is_read_back_mid_fight_and_after(tmp_path):
    # mid-fight: the boarders on her deck, a round fought and the fight not over
    world = C.boarding_world(rounds=1)
    f = B.fight_of(world.ship)
    assert f is not None and f.round >= 1 and not f.over, f
    assert fight_state(world)[0]  # one fight, held by both ships
    assert fight_state(world)[-2:] == ("attacker", "defender")
    read_back_and_sail_on(world, tmp_path / "mid.checkpoint")
    # after it: ten minutes on the fight is decided (a French frigate at her own temper
    # holds, truth 7-181a), and the Fight is kept on both ships
    f = B.fight_of(world.ship)
    assert f is not None and f.over, (f.round, f.over)
    read_back_and_sail_on(world, tmp_path / "after.checkpoint")
