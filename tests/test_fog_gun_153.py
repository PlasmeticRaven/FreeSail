"""Carried fault 661: the gun of every half hour, under way in company in a fog, is fired where it
is heard; and the play reader's two lines on the fog's hash, the shot drawn from the guns one after
another, and a signal made again in place of one of which no gun was fired."""

from __future__ import annotations

import json
import pickle
from datetime import datetime

import pytest

from freesail import units
from freesail.combat import guns as G
from freesail.world import signals as S
from freesail.world.geo import destination
from tests.test_brains import put
from tests.test_known_truths import CUTTER, _sea_at
from tests.test_signal_guns import ALTER, _by_night_in_company, _read_by, _said


def _in_a_fog(crewed: int = 1):
    """A cutter and a brig-sloop under her orders a mile and a half off, in a cable's fog."""
    w = _sea_at(
        49.5,
        -5.5,
        CUTTER,
        datetime(1805, 6, 12, 10, 0),
        climatology=True,
        sky={"weather": "fog", "visibility": "a cable"},
        crewed={"cap": crewed},
    )
    off = destination(w.position, 90.0, 1.5 * units.NAUTICAL_MILE)
    at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
    v = put(w, "brig-sloop", "britain", at, "bound for Falmouth", intent="bound for Falmouth")
    v.under_orders_of = "the ship"
    w.run(60)
    assert (v.crew is not None) == bool(crewed)
    if v.crew is not None:
        v.crew.under_orders_of = "the ship"
    S.vessel_locker(v).fog_signals = False
    return w, v


def _keep(w, v) -> int:
    began = len(w.log)
    v.crew.submit("keep the fog signals")
    return began


def _heard(w, v) -> str:
    """What is heard of her at a mile and a half, where a drum and a bell are not."""
    from freesail.world.ships import _sound_of

    return _sound_of(v, 1.5)


def _rounds(v) -> list[int]:
    return sorted({t for t in G.battery_of(v.crew.ship).fired_tick.values() if t > 0})


def test_the_half_hours_gun_is_made_ready_and_fired_and_heard_from_then():
    w, v = _in_a_fog()
    assert not any(g.cast_loose for g in v.crew.ship.guns.values())
    hers = len(v.crew.log)
    began = _keep(w, v)
    w.run(2)
    gun = S.vessel_locker(v).fog_gun
    (told,) = _said(v.crew.log, hers, "signal.guns")
    assert told.startswith("One gun is made ready for the signal (one gun every half hour):")
    w.run(gun.ready_at - int(w.clock.tick) - 1)
    assert not gun.guns_fired and _heard(w, v) == ""
    w.run(2)
    first = gun.ready_at
    assert gun.guns_fired == 1 and _rounds(v) == [first] and _heard(w, v) == "a gun"
    w.run(60)
    assert any("gun heard in the fog" in e.text for e in w.log[began:])
    w.run(first + S.FOG_GUN_S - int(w.clock.tick) + 1)
    assert gun.guns_fired == 2 and first + S.FOG_GUN_S in _rounds(v)
    # one gun made ready for them all, and nothing more said of it
    assert len(_said(v.crew.log, hers, "signal.guns", "signal.unfired")) == 1
    v.crew.submit("cease the fog signals")
    w.run(2)
    assert S.vessel_locker(v).fog_gun is None and _heard(w, v) == ""


def test_where_no_gun_can_be_fired_she_is_told_once_and_only_her_drum_is_heard():
    from freesail.world.ships import _sound_of

    w, v = _in_a_fog()
    for g in v.crew.ship.guns.values():
        g.dismounted = True
    hers = len(v.crew.log)
    _keep(w, v)
    w.run(2 * S.FOG_GUN_S + 60)
    (told,) = _said(v.crew.log, hers, "signal.unfired")
    assert told == (
        "No gun fired for the signal (one gun every half hour): "
        "every gun of hers is dismounted or wrecked."
    )
    assert _heard(w, v) == "" and _sound_of(v, 0.9) == "a drum"
    assert not v.crew.awake  # she is far by now, and is known to have none


def test_one_that_serves_again_is_fired_at_the_next_half_hour():
    w, v = _in_a_fog()
    for g in v.crew.ship.guns.values():
        g.dismounted = True
    _keep(w, v)
    w.run(600)
    gun = S.vessel_locker(v).fog_gun
    assert gun.unfired_said and not gun.guns_fired
    next(iter(v.crew.ship.guns.values())).dismounted = False
    w.run(gun.breaks_out - int(w.clock.tick) + S.READY_S + 2)
    assert gun.guns_fired == 1 and _heard(w, v) == "a gun"


@pytest.mark.parametrize("why", ("alone", "at anchor", "clear"))
def test_no_gun_is_kept_alone_or_at_anchor_or_in_clear_weather(why, monkeypatch):
    w, v = _in_a_fog()
    _keep(w, v)
    w.run(200)
    assert S.vessel_locker(v).fog_gun.guns_fired == 1
    if why == "alone":
        v.under_orders_of = v.crew.under_orders_of = ""
    elif why == "clear":
        monkeypatch.setattr(S, "light_now", lambda _w: "day")
    else:
        monkeypatch.setattr(type(v.crew), "at_anchor", True)
    S.fire_signal_guns(v.crew)
    assert S.vessel_locker(v).fog_gun is None
    assert not S.signal_guns_out(v.crew.ship, int(w.clock.tick))


def test_a_far_ship_is_heard_as_she_keeps_them():
    w, v = _in_a_fog(crewed=0)
    S.vessel_locker(v).fog_signals = True
    assert _heard(w, v) == "a gun"


def test_a_locker_with_no_gun_kept_is_pickled_as_it_was():
    locker = S.Locker()
    assert "fog_gun" not in locker.__getstate__()
    assert pickle.loads(pickle.dumps(locker)).fog_gun is None
    h = S.Hoist(book="night", meaning="x", by="the ship", since=0, breaks_out=0)
    assert "drawing" not in h.__getstate__()
    json.dumps(h.__getstate__(), default=str)


def test_the_shot_is_drawn_gun_by_gun_and_no_more_of_it_once_an_enemy_is_seen(monkeypatch):
    """The play reader of the fog's hash: it was out of every gun from the first second."""
    w, _consort, _hers, ours = _by_night_in_company(loaded=G.Charge.ROUND)

    def empty() -> int:
        return sum(g.loaded is None for g in w.ship.guns.values())

    w.submit(ALTER)
    w.run(5)
    (h,) = [h for h in S.player_locker(w).flying if h.book == "night"]
    assert len(h.made_ready) == 4 and empty() == 0
    w.run(S.DRAW_SHOT_S // 2)
    assert empty() == 2
    monkeypatch.setattr(S, "_keeps_her_shot", lambda _w: True)
    w.run(S.DRAW_SHOT_S)
    assert empty() == 2 and len(h.made_ready) == 2
    w.run(60)
    assert h.guns_fired == 4  # from the two in turn
    assert not _said(w.log, ours, "signal.unfired")


def test_a_signal_made_again_is_fired_in_place_of_the_one_that_was_not():
    """One "four guns" was read twice, when guns were found empty with the old signal up."""
    w, consort, hers, _ours = _by_night_in_company(loaded=G.Charge.ROUND, loose=True)
    w.submit(ALTER)
    w.run(120)
    (old,) = [h for h in S.player_locker(w).flying if h.book == "night"]
    assert old.unfired_said and not old.guns_fired
    w.submit(ALTER)
    w.run(5)
    for g in w.ship.guns.values():
        g.loaded = None
    w.run(240)
    _old, new = [h for h in S.player_locker(w).flying if h.book == "night"]
    assert (old.guns_fired, new.guns_fired) == (0, 4)
    assert len([x for x in _read_by(consort, hers) if "four guns" in x]) <= 2  # seen, and read
