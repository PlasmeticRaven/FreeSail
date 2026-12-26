"""Carried fault 442: who stands in for a captain does not obey what was signalled long before he
had her. While a model has her captain's station the signals her people read wait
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
from freesail.world import captains, crews, movement, signalling
from freesail.world import signals as S
from freesail.world.geo import destination
from tests.test_crews import hove_to_world

MAKE_SAIL = "make the signal to make sail"
OBEYED = "making sail (the signal from the ship"


def _under_our_orders(w: World, for_s: int = 0) -> Any:
    """The X, a merchant brig bound for Falmouth, half a mile off, and `for_s` seconds on."""
    at = destination(w.position, 200.0, 900.0)
    lat, lon = at.lat_deg, -at.lon_deg
    where = f"{int(lat)} {lat % 1 * 60:.2f} N {int(lon)} {lon % 1 * 60:.2f} W"
    for words in (
        f'ship: a merchant brig "X" of Britain at {where}, bound for Falmouth',
        'ship "X": intent bound for Falmouth',
        'ship "X": under the orders of the ship',
    ):
        assert w.world_order(words).data["result"] == "done"
    w.run(for_s)
    return crews.ship_opened(w, "X")[1]


def _signalled(goes: Callable[..., None]) -> tuple[World, Any, Harness]:
    """Her captain, a model's, has hove her to, or has her under way where he is to come aboard us
    (one left hove to is kept so, whatever was signalled before he left: carried fault 439); and our
    signal to make sail is up, and read aboard her."""
    w = hove_to_world()
    x = _under_our_orders(w, 61)
    policy = SamplingPolicy.in_lockstep(300, "urgent")
    h = Harness(x, captain_station(policy, world=x), Fake([Reply()], loop=True))
    h.save_fn = lambda *_: None
    h.start()
    his = "take in the topgallants" if goes is _aboard_us else "heave to"
    T.call(x, CAPTAIN, "submit_order", {"text": his})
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


def _pendants(w: World) -> list[str]:
    return [e.text for e in w.log if e.kind == "signal.answered" and "answering" in e.text]


def _obeyed(x: Any) -> list[str]:
    return [e.text for e in x.log if e.actor.startswith("captain's rule") and OBEYED in e.text]


@pytest.mark.parametrize("goes", [_paused, _aboard_us, _silent])
def test_a_signal_long_hauled_down_is_let_be(goes: Callable[..., None]):
    """OLD: in the first minute he stood in he answered it, and made sail."""
    w, x, h = _signalled(goes)
    (read,) = _read(x)
    _until(w, lambda: not read["hoist"].flying(w.clock.tick))
    w.run(signalling.LONG_PAST_S)
    assert not read["handled"] and not x.captain.commands
    goes(w, x, h)
    w.run(300)
    assert x.captain.commands and read["handled"]
    assert not _obeyed(x)
    assert not [e for e in x.log if "answering the signal" in e.text]


@pytest.mark.parametrize("goes", [_paused, _aboard_us])
def test_one_still_flying_is_answered_and_obeyed(goes: Callable[..., None]):
    w, x, h = _signalled(goes)
    w.run(300)
    goes(w, x, h)
    w.run(300)
    assert len(_obeyed(x)) == 1 and _read(x)[0]["handled"]


def test_a_captain_new_to_her_loses_none_that_came_down_before_he_first_looked():
    """He first looks after five minutes: a signal read in them, and hauled down, is his."""
    first = captains.JUDGE_FIRST_S + captains.JUDGE_EVERY_S
    assert first <= signalling.LONG_PAST_S < 2 * first
    w = hove_to_world()
    w.run(300)
    assert w.submit(MAKE_SAIL).kind != "order.rejected"
    _until(w, lambda: any(h.flying(w.clock.tick) for h in S.locker_of(w.ship).flying))
    x = _under_our_orders(w)
    since = w.clock.tick
    _until(w, lambda: bool(_read(x)))
    w.submit("haul down the signal")
    (read,) = _read(x)
    assert not read["handled"] and w.clock.tick < since + captains.JUDGE_FIRST_S - 120
    w.run(since + captains.JUDGE_FIRST_S + 60 - w.clock.tick)
    assert not read["hoist"].flying(w.clock.tick)
    assert [e for e in x.log if "answering the signal" in e.text and e.kind == "order.accepted"]


def test_left_hove_to_what_flew_as_he_went_is_his_and_what_is_made_again_is_hers():
    """Her captain read it and left her lying (carried fault 439): who holds her so neither answers
    nor obeys it, and our lookout sees no pendant of hers. Made again, it takes her up."""
    w, x, h = _signalled(_paused)  # (hove to; and here he is not paused, but goes)
    first = _read(x)[0]["hoist"]
    _aboard_us(w, x, h)
    w.run(600)
    assert first.flying(w.clock.tick) and not _pendants(w)
    assert x.captain.left == "hove to" and not _obeyed(x)
    assert w.submit("haul down the signal").kind != "order.rejected"
    w.run(60)
    assert w.submit(MAKE_SAIL).kind != "order.rejected"
    w.run(900)
    assert x.captain.left == "" and len(_obeyed(x)) == 1
    assert _pendants(w)
