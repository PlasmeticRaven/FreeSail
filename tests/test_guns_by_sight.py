"""No round is fired at a ship that nobody aboard sees (carried fault 686; the owner, 2 January
2027: "visibility should matter for aiming", and for now no firing when a target is not in sight):
the great guns and the small arms, ours and a rules captain's, in a fog and by night as behind the
land."""

from __future__ import annotations

from dataclasses import replace

import pytest

from freesail import units
from freesail.api.session import ship_factory
from freesail.combat import action
from freesail.combat import far_action as FA
from freesail.core import replay
from freesail.world.geo import destination
from tests import test_fight as F

CLEAR = {"weather": "fine", "visibility": "the horizon"}
FOG = {"weather": "fog", "visibility": "a cable"}


@pytest.fixture
def in_action(monkeypatch):
    """The Medusa three cables off our starboard beam in clear weather, both ships at quarters, the
    guns of both laid and firing as they bear."""
    made = F._scenario()
    monkeypatch.setattr(F, "_scenario", lambda: replace(made, climatology=True, sky=dict(CLEAR)))
    w, v, enemy = F._alongside(3.0 * units.CABLE, her_quarters=True)
    w.submit("fire as they bear")
    w.submit("marines, fire at will")
    told = enemy.submit("engage the frigate to larboard")
    assert told.kind == "guns.engage", told.text
    enemy.submit("fire as they bear")
    w.run(300)
    return w, v, enemy


def _sky(w, sky):
    w.game_scenario.sky = dict(sky)
    w.run(61)


def _fired(w, enemy):
    return tuple(action.battery_of(h.ship).rounds_fired for h in (w, enemy))


def test_the_guns_of_both_fall_silent_in_a_fog_and_speak_again_as_it_lifts(in_action):
    w, v, enemy = in_action
    began = _fired(w, enemy)
    assert began[0] > 0 and began[1] > 0
    assert action.target_of(w, v.id) is not None
    _sky(w, FOG)
    assert action.target_of(w, v.id) is None and action.target_of(enemy, "the ship") is None
    held, n = _fired(w, enemy), len(w.log)
    w.run(300)
    assert _fired(w, enemy) == held
    lines = list(w.log)[n:]
    told = [e for e in w.log if e.kind == "action.mark_lost"]
    assert [e.text for e in told] == ["The guns hold their fire: the mark is out of sight."]
    assert not [e for e in lines if e.kind in ("action.fired", "action.musketry")]
    assert action.battery_of(w.ship).target == v.id  # she is the guns' mark still
    assert "out of the lookout's sight" in w.submit("the range").text
    _sky(w, CLEAR)
    w.run(300)
    after = _fired(w, enemy)
    assert after[0] > held[0]
    # and we are her mark again, though her broadside bears on us no longer as she has swung
    assert action.target_of(enemy, "the ship") is not None


def test_guns_that_were_not_firing_say_nothing_as_the_mark_is_lost(in_action):
    w, v, _enemy = in_action
    w.submit("cease firing")
    w.run(61)
    _sky(w, FOG)
    assert action.target_of(w, v.id) is None
    assert not [e for e in w.log if e.kind == "action.mark_lost"]


def test_by_night_a_mile_off_her_light_is_a_mark_and_her_hull_is_not(in_action, monkeypatch):
    from freesail.world import signals as S

    w, v, _enemy = in_action
    w.clock.tick += 13 * 3600
    there = destination(w.position, 90.0, 1.4 * units.NAUTICAL_MILE)
    monkeypatch.setattr(type(v.crew), "position", property(lambda h: h._position))
    v.position = v.crew._position = there
    assert w.daylight == "night"
    S.vessel_locker(v).lights = "none"
    assert action.aim_at(w, v) is None
    S.vessel_locker(v).lights = "stern lantern"
    assert action.aim_at(w, v) == there


@pytest.mark.parametrize("road", ["checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS])
def test_a_save_made_with_the_mark_hidden_goes_on_the_same(tmp_path, road):
    """A French brig under our guns runs out of a mile's sight, and the game is saved."""
    from tests.test_crews import world_at
    from tests.test_own_company import order

    thick = {"weather": "rain", "visibility": "a mile"}
    w = world_at(49.5, -5.5, climatology=True, sky=thick, crewed={"cap": 0})
    w.submit("heave to")
    w.submit("beat to quarters")
    order(
        w,
        'ship: a brig-sloop "Renard" of France at 49 29.3 N 5 30 W, bound for 49 0 N 5 30 W, '
        "intent: bound for 49 0 N 5 30 W",
    )
    w.run(61)
    told = w.submit("engage the brig to larboard")
    told = told if told.kind == "guns.engage" else w.submit("engage the brig to starboard")
    assert told.kind == "guns.engage", told.text
    w.submit("fire as they bear")
    brig = w.vessels.find("Renard")
    for _ in range(60):
        w.run(60)
        if action.aim_at(w, brig) is None:
            break
    assert action.aim_at(w, brig) is None and action.battery_of(w.ship).target == brig.id
    path = tmp_path / "mark.json"
    replay.save_to_file(w, path)
    copy = (
        replay.load_report(path, ship_factory)[0]
        if road == "checkpoint"
        else replay.replay(replay.load_file(path), ship_factory, road=road)
    )
    fired = action.battery_of(w.ship).rounds_fired
    for game in (w, copy):
        game.run(600)
        battery = action.battery_of(game.ship)
        assert battery.target == brig.id and battery.rounds_fired == fired
    assert [e.text for e in copy.log] == [e.text for e in w.log]


@pytest.mark.parametrize(
    "hers, his, fired",
    [(False, False, None), (True, False, (1, 0)), (False, True, (1, 0)), (True, True, (1, 1))],
    ids=["neither sees", "one sees", "the other sees", "both see"],
)
def test_no_far_ship_fires_a_round_blind(monkeypatch, hers, his, fired):
    """A far frigate and a cutter engaging each other, two cables apart: who sees the other fires,
    and is fired on by one who sees her."""
    from freesail.world.ships import Vessels
    from tests.test_far_action import _two_in_anger

    w, a, b = _two_in_anger()
    for v, other in ((a, b), (b, a)):
        v.brain.state, v.brain._stranger = "engaging", other.id
    b.position = destination(a.position, 90.0, 2.0 * units.CABLE)
    sees, said = {a.id: hers, b.id: his}, []
    monkeypatch.setattr(FA, "_say_round", lambda r, x, y, fx, fy, rd, *k: said.append((x, rd)))
    monkeypatch.setattr(
        Vessels,
        "look_for",
        lambda s, r, p, e, o, k=None: "whole" if k and sees[k.id] else "beyond",
    )
    FA.minute(w)
    if fired is None:
        assert not said
        return
    ((first, rounds),) = said
    assert sees[first.id] and tuple(int(n > 0) for n in rounds.fired) == fired
