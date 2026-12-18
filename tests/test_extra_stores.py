"""The guard over every store into a ship's `extra` (carried fault 142).

A new kind of state put into a ship's `extra` broke every later checkpoint of a game
that made it, in silence, until someone went to look (the store of shot plugs, carried
fault 123; the fight on deck, 142). The register (`freesail/core/extra_stores.py`) names
every place the code stores into an `extra` and what holds it; these tests keep it true.

- The fast half (`test_every_store_into_an_extra_is_in_the_register`) reads the code's
  syntax (`tools/extra_stores.py`) and fails on a store the register has no row for, on a
  row whose store is gone, and when the rows still wanting a world, or held as a known
  fault, are not the rows the register pins by name and by count: that debt may only
  shrink, and is always in sight.
- The slow half (`test_each_census_world_holds_its_stores_and_its_checkpoint_reads_back`)
  plays each world the register names, checkpoints it, reads it back and sails both on:
  every hull's log the play's, each store the register gives that world held by one of
  its ships at the checkpoint (in her `extra` or an `extra` held in it), and no store the
  register says is taken out within its call held there.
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
    wanting = {row for row, (holds, _) in R.REGISTER.items() if holds == R.WANTING}
    assert wanting <= R.WANTING_ROWS, (
        f"Rows want a world that the register's pinned debt does not name: "
        f"{sorted(wanting - R.WANTING_ROWS)}. A new store names the census world that plays "
        "it (or the place that takes it out within its call); it is never added as wanting."
    )
    assert len(R.WANTING_ROWS) == R.WANTING_A_WORLD, (len(R.WANTING_ROWS), R.WANTING_A_WORLD)
    assert wanting == R.WANTING_ROWS, (
        f"{len(wanting)} rows want a world, fewer than the {R.WANTING_A_WORLD} pinned: take "
        f"{sorted(R.WANTING_ROWS - wanting)} out of WANTING_ROWS and lower WANTING_A_WORLD "
        "to match, so that the debt stays as small as it has become."
    )
    faults = {row for row, (holds, _) in R.REGISTER.items() if holds == R.FAULT}
    assert faults <= R.FAULT_ROWS, sorted(faults - R.FAULT_ROWS)
    assert len(R.FAULT_ROWS) == R.KNOWN_FAULTS, (len(R.FAULT_ROWS), R.KNOWN_FAULTS)
    assert faults == R.FAULT_ROWS, (
        f"Known faults mended: take {sorted(R.FAULT_ROWS - faults)} out of FAULT_ROWS and "
        "lower KNOWN_FAULTS to match."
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


def _held(world: Any) -> set[str]:
    """The keys every ship of the world holds in her `extra`, and in an `extra` held in
    it (the hull state's, `ship.extra["hull"].extra`, which the helm's and the evolutions'
    stores write into)."""
    out: set[str] = set()
    for ship in _ships(world):
        extra = ship.extra or {}
        out |= set(extra)
        for value in extra.values():
            inner = getattr(value, "extra", None)
            if isinstance(inner, dict):
                out |= set(inner)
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
    held = _held(world)
    rows = sorted(
        (module, key)
        for (module, key), (holds, what) in R.REGISTER.items()
        if holds == R.WORLD and what == name
    )
    missing = [(m, k) for m, k in rows if X.key_value(m, k) not in held]
    assert not missing, f"{name} holds none of these stores at its checkpoint: {missing}"
    # a store said to be taken out within its call is held by no world's checkpoint (a
    # key another row writes too is that row's to show)
    others = {X.key_value(m, k) for (m, k), (h, _) in R.REGISTER.items() if h != R.GONE}
    gone = {
        (m, k): X.key_value(m, k)
        for (m, k), (holds, _) in R.REGISTER.items()
        if holds == R.GONE and X.key_value(m, k) not in others
    }
    kept = sorted(row for row, key in gone.items() if key is not None and key in held)
    assert not kept, f"{name} holds stores the register says are taken out: {kept}"
    path = replay.write_checkpoint(world, tmp_path / "census.checkpoint")
    _, again = replay.read_checkpoint(path)
    assert _digests(again) == _digests(world)
    world.run(300)
    again.run(300)
    assert _digests(again) == _digests(world)
