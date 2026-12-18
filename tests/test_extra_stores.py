"""The guard over every store into a ship's `extra` (carried fault 142).

A new kind of state put into a ship's `extra` broke every later checkpoint of a game
that made it, in silence, until someone went to look (the store of shot plugs, carried
fault 123; the fight on deck, 142). The register (`freesail/core/extra_stores.py`) names
every place the code stores into an `extra` and what holds it; these tests keep it true.

- The fast half (`test_every_store_into_an_extra_is_in_the_register`) reads the code's
  syntax (`tools/extra_stores.py`) and fails on a store the register has no row for, on a
  row whose store is gone, and when the count of rows still wanting a world, or held as a
  known fault, is not the count the register pins: that debt may only shrink, and is
  always in sight.
- The slow half (`test_each_census_world_holds_its_stores_and_its_checkpoint_reads_back`)
  plays each world the register names, checkpoints it, reads it back and sails both on:
  every hull's log the play's, and each store the register gives that world held by one
  of its ships at the checkpoint, so that a row cannot name a world that does not play its
  store.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

from freesail.core import extra_stores as R

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import extra_stores as X  # noqa: E402


def test_every_store_into_an_extra_is_in_the_register():
    found = X.rows(X.scan())
    new = sorted(row for row in found if row not in R.REGISTER)
    assert not new, (
        "A store into a ship's extra with no row in the register "
        "(freesail/core/extra_stores.py; read its head for what to do):\n"
        + "\n".join(
            f"  {m} {k}: line {', '.join(str(p.line) for p in found[(m, k)])}" for m, k in new
        )
    )
    gone = sorted(row for row in R.REGISTER if row not in found)
    assert not gone, f"Rows of the register whose store the code no longer makes: {gone}"
    for (module, key), (holds, what) in R.REGISTER.items():
        assert holds in (R.WORLD, R.GONE, R.WANTING, R.FAULT, R.EMPTY), (module, key, holds)
        assert what, (module, key)  # every row says its world, its place, or what it wants
    wanting = sum(1 for holds, _ in R.REGISTER.values() if holds == R.WANTING)
    assert wanting <= R.WANTING_A_WORLD, (
        f"{wanting} rows want a world, more than the {R.WANTING_A_WORLD} the register "
        "allows: a new store names the census world that plays it (or the place that takes "
        "it out within its call); it is never added as wanting."
    )
    assert wanting == R.WANTING_A_WORLD, (
        f"{wanting} rows want a world, fewer than the {R.WANTING_A_WORLD} pinned: lower "
        "WANTING_A_WORLD to it, so that the debt stays as small as it has become."
    )
    faults = sum(1 for holds, _ in R.REGISTER.values() if holds == R.FAULT)
    assert faults <= R.KNOWN_FAULTS, (faults, R.KNOWN_FAULTS)
    assert faults == R.KNOWN_FAULTS, (
        f"{faults} rows are known faults, fewer than the {R.KNOWN_FAULTS} pinned: lower "
        "KNOWN_FAULTS to it."
    )


def test_each_row_naming_a_world_names_one_of_the_census():
    sys.path.insert(0, str(ROOT / "tools"))
    import checkpoint_names as C

    worlds = {C.job_name(job) for job in C.jobs(C.RUN_S)}
    named = {what for holds, what in R.REGISTER.values() if holds == R.WORLD}
    assert named <= worlds, sorted(named - worlds)


def _ships(world: Any) -> list[Any]:
    out = [world.ship]
    for hull in (world.__dict__.get("hulls") or {}).values():
        ship = getattr(hull, "ship", None)
        if ship is not None and all(ship is not s for s in out):
            out.append(ship)
    return out


def _digests(world: Any) -> dict[str, str]:
    out = {"": world.log.digest()}
    for hid, hull in (world.__dict__.get("hulls") or {}).items():
        out[str(hid)] = hull.log.digest()
    return out


def _named_worlds() -> list[Any]:
    return [
        pytest.param(name, id=name.replace(" ", "-"))
        for name in sorted({what for holds, what in R.REGISTER.values() if holds == R.WORLD})
    ]


@pytest.mark.parametrize("name", _named_worlds())
def test_each_census_world_holds_its_stores_and_its_checkpoint_reads_back(name, tmp_path):
    import checkpoint_names as C

    from freesail.core import replay

    job = next(j for j in C.jobs(C.RUN_S) if C.job_name(j) == name)
    world = C.job_world(job)
    held = {k for ship in _ships(world) for k in (ship.extra or {})}
    rows = sorted(
        (module, key)
        for (module, key), (holds, what) in R.REGISTER.items()
        if holds == R.WORLD and what == name
    )
    missing = [(m, k) for m, k in rows if X.key_value(m, k) not in held]
    assert not missing, f"{name} holds none of these stores at its checkpoint: {missing}"
    path = replay.write_checkpoint(world, tmp_path / "census.checkpoint")
    _, again = replay.read_checkpoint(path)
    assert _digests(again) == _digests(world)
    world.run(300)
    again.run(300)
    assert _digests(again) == _digests(world)
