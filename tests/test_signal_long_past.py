"""Who stands in for a captain does not obey what was signalled long before he had her (found
beside carried fault 439). While a model has her captain's station the signals her people read wait
in her locker; the rules' captain took up every one of them in the first minute he stood in, hours
old and long hauled down."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest

from freesail.agents import Fake, Harness, Reply, SamplingPolicy
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN
from freesail.agents.agent import captain as captain_station
from freesail.core.world import World
from freesail.world import crews, movement
from freesail.world import signals as S
from freesail.world.geo import destination
from tests.test_crews import hove_to_world

MAKE_SAIL = "make the signal to make sail"
OBEYED = "making sail (the signal from the ship"


def _signalled() -> tuple[World, Any, Harness]:
    """The X, a merchant brig under our orders, half a mile off; her captain, a model's, has hove
    her to; and our signal to make sail is up, and read aboard her."""
    w = hove_to_world()
    at = destination(w.position, 200.0, 900.0)
    lat, lon = at.lat_deg, -at.lon_deg
    where = f"{int(lat)} {lat % 1 * 60:.2f} N {int(lon)} {lon % 1 * 60:.2f} W"
    for words in (
        f'ship: a merchant brig "X" of Britain at {where}, bound for Falmouth',
        'ship "X": intent bound for Falmouth',
        'ship "X": under the orders of the ship',
    ):
        assert w.world_order(words).data["result"] == "done"
    w.run(61)
    _vessel, x = crews.ship_opened(w, "X")
    policy = SamplingPolicy.in_lockstep(300, "urgent")
    h = Harness(x, captain_station(policy, world=x), Fake([Reply()], loop=True))
    h.save_fn = lambda *_: None
    h.start()
    T.call(x, CAPTAIN, "submit_order", {"text": "heave to"})
    w.run(300)
    assert w.submit(MAKE_SAIL).kind != "order.rejected"
    _until(w, lambda: bool(_read(x)))
    (read,) = _read(x)
    assert not read["handled"] and read["hoist"].flying(w.clock.tick)
    return w, x, h


def _until(w: World, come: Callable[[], bool]) -> None:
    for _ in range(90):
        if come():
            return
        w.run(60)
    raise AssertionError("not in an hour and a half")


def _read(x: Any) -> list[dict[str, Any]]:
    return [e for e in S.locker_of(x.ship).log if e["kind"] == "signal.read"]


def _paused(w: World, x: Any, h: Harness) -> None:
    h.pause("a test")


def _silent(w: World, x: Any, h: Harness) -> None:
    """His model gives no reply, and the harness sees it in its own time."""
    _until(w, lambda: x.captain.stand_in)


def _aboard_us(w: World, x: Any, h: Harness) -> None:
    movement.put_aboard(w, x.people.captain, w.own)
    assert h.visiting


def _obeyed(x: Any) -> list[str]:
    return [e.text for e in x.log if e.actor.startswith("captain's rule") and OBEYED in e.text]


@pytest.mark.parametrize("goes", [_paused, _aboard_us, _silent])
def test_a_signal_long_hauled_down_is_let_be(goes: Callable[..., None]):
    """OLD: in the first minute he stood in he answered it, and made sail."""
    w, x, h = _signalled()
    (read,) = _read(x)
    _until(w, lambda: not read["hoist"].flying(w.clock.tick))
    w.run(300)
    assert not read["handled"] and not x.captain.commands
    goes(w, x, h)
    w.run(300)
    assert x.captain.commands and read["handled"]
    assert not _obeyed(x) and x.ship.extra.get("hove_to") is not None
    assert not [e for e in x.log if "answering the signal" in e.text]


@pytest.mark.parametrize("goes", [_paused, _aboard_us])
def test_one_still_flying_is_answered_and_obeyed(goes: Callable[..., None]):
    w, x, h = _signalled()
    w.run(300)
    goes(w, x, h)
    w.run(300)
    assert len(_obeyed(x)) == 1 and _read(x)[0]["handled"]
