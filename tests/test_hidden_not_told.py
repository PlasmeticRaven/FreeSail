"""A ship the land, the fog or the night hides is told of by no reading and no order's answer (the
view's reader of package 154's bundle): not that she has struck, nor her name, nor where she is."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from freesail import units
from freesail.combat import action, small_arms
from freesail.combat.guns import Charge, Volley
from freesail.world.geo import Position, destination
from freesail.world.sight import WHOLE
from tests.test_crews import world_at
from tests.test_each_her_own_sky import EAST, OPEN, WEST, _put

FOG = {"weather": "fog", "visibility": "a cable"}


def _look(w):
    w.clock.tick += 60
    w.lookout.look(w)


@pytest.fixture(params=["behind the land", "in a fog", "by night"])
def engaged_and_hidden(request):
    """The Renard, a French brig, under our guns in plain sight, and then hidden. Nobody here has
    heard her name."""
    w = world_at(49.5, -5.5, climatology=True, crewed={"cap": 0})
    w._position, w._geo_last = Position(*WEST), (w.ship_x, w.ship_y)
    brig = _put(w, "Renard", OPEN, nation="france")
    _look(w)
    battery = action.battery_of(w.ship)
    battery.target, battery.target_words = brig.id, "a merchant brig"
    assert "struck" not in w.submit("the enemy").text and " on the " in w.submit("the enemy").text
    if request.param == "behind the land":
        brig.position = Position(*EAST)
    elif request.param == "in a fog":
        w.game_scenario.sky = dict(FOG)
        w.conditions = w.weather_of(w.own)
        brig.position = destination(w.position, 200.0, 0.7 * units.NAUTICAL_MILE)
    else:
        w.clock.tick += 14 * 3600
        brig.position = destination(w.position, 200.0, 1.5 * units.NAUTICAL_MILE)
    _look(w)
    assert w.lookout.sail_of(brig.id) is None
    return w, brig, battery


def test_the_enemy_is_read_as_the_deck_last_knew_of_her(engaged_and_hidden):
    w, brig, battery = engaged_and_hidden
    for _ in range(2):
        target = action.target_of(w, brig.id)
        assert target is None or target.words == "a merchant brig"
        value = w.readings.value("enemy") if hasattr(w.readings, "value") else None
        said = w.submit("the enemy").text
        assert said.endswith("a merchant brig."), said
        assert value is None or not (value["struck"] or value["range_m"] or value["relative"])
        assert "out of the lookout's sight" in w.submit("the range").text
        brig.struck = True  # and so after she has struck there
        action._watch_struck(w, battery, int(w.clock.tick))
    assert not [e for e in w.log if e.kind == "action.enemy_struck"]


def test_possession_is_taken_of_no_ship_that_nobody_sees(engaged_and_hidden):
    w, brig, _battery = engaged_and_hidden
    answers = []
    for _ in range(2):
        answers.append([])
        for order in ("take possession of the Renard", "take possession of her"):
            said = w.submit(order)
            assert said.kind == "order.rejected" and "Renard has" not in said.text, said.text
            answers[-1].append(said.text)
        brig.struck = True
    assert answers[0] == answers[1]  # and nothing by the change of them


def test_what_the_deck_saw_it_knows(engaged_and_hidden):
    """Seen to strike, and then hidden: she is known to have struck."""
    w, brig, battery = engaged_and_hidden
    w.ship.extra.setdefault("struck_seen", set()).add(brig.id)
    brig.struck = True
    assert w.submit("the enemy").text.endswith("a merchant brig, struck.")


def test_a_name_never_learnt_finds_no_hidden_ship(engaged_and_hidden):
    w, _brig, _battery = engaged_and_hidden
    for order in (
        "send the boat to the Renard",
        "keep station two cables astern of the Renard",
        "make the private signal to the Renard",
    ):
        known = w.submit(order)
        nobody = w.submit(order.replace("Renard", "Wotan"))
        assert known.kind == nobody.kind == "order.rejected", known.text
        assert known.text.lower().replace("renard", "x") == nobody.text.lower().replace(
            "wotan", "x"
        ), known.text


def test_the_fall_of_shot_at_a_hidden_ship_is_not_told(engaged_and_hidden):
    w, brig, battery = engaged_and_hidden

    def fire():
        battery.volleys = [
            Volley("g1", Charge.ROUND, "struck", ["Her fore topmast is over the side."]),
            Volley("g2", Charge.ROUND, "over"),
        ]
        return battery.minute_line(int(w.clock.tick), seen=action._has(w, brig.id))

    text, data = fire()
    assert text == "Two shot at a merchant brig."
    assert set(data) == {"fired", "target", "guns", "unseen"}
    w.lookout.has_of = lambda world, v, by_light=True: WHOLE
    text, data = fire()
    assert "one struck her and one over. Her fore topmast" in text and data["struck"] == 1


def test_a_hidden_ships_fire_is_told_with_no_name_and_no_range():
    """Of two ships with their own decks: she that is fired on by one she cannot see."""
    w = world_at(49.5, -5.5, climatology=True, crewed={"cap": 2})
    w._position, w._geo_last = Position(*WEST), (w.ship_x, w.ship_y)
    brig = _put(w, "Renard", OPEN, nation="france")
    _look(w)
    brig.position = Position(*EAST)
    _look(w)
    battery = action.battery_of(w.ship)
    battery.target, battery.target_words = brig.id, "a merchant brig"
    assert not action._has(w, brig.id)
    where, told = action.where_she_fires(w, brig.id, brig.position, 370.0)
    assert (
        "cable" not in where
        and where.startswith(", ")
        and told
        == {
            "firer": brig.id,
            "unseen": True,
        }
    )
    assert action._unnamed(w, "Renard", brig.id) == "a merchant brig"
    assert action._unnamed(w, "Renard", "another") == "the sail"


def test_who_falls_aboard_a_hidden_ship_is_not_told(engaged_and_hidden):
    w, brig, _battery = engaged_and_hidden
    mark = SimpleNamespace(id=brig.id)
    m = small_arms.Musketry(minute_volleys=2, minute_hits=3, minute_target="a merchant brig")
    small_arms._minute_line(w, m, small_arms._seen(w, mark))
    line = w.log.tail(1)[0]
    assert line.text.endswith(" at a merchant brig.") and "hits" not in line.data, line.text


def test_the_boat_sent_to_a_ship_shut_in_is_answered_so():
    w = world_at(49.5, -5.5, climatology=True, crewed={"cap": 0})
    w._position, w._geo_last = Position(*WEST), (w.ship_x, w.ship_y)
    brig = _put(w, "Renard", OPEN, nation="france")
    _look(w)
    brig.position = Position(*EAST)
    _look(w)
    said = w.submit("send the boat to the brig").text
    assert said.endswith("The merchant brig is shut in behind the land, last seen bearing SE."), (
        said
    )


def test_our_own_prize_out_of_sight_hailed_by_name_is_out_of_sight():
    w = world_at(49.5, -5.5, climatology=True, crewed={"cap": 0})
    w._position, w._geo_last = Position(*WEST), (w.ship_x, w.ship_y)
    brig = _put(w, "Renard", EAST, nation="france")
    brig.prize = {"captor": str(w.own.id)}
    _look(w)
    said = w.submit("hail the Renard").text
    assert said.endswith("The Renard is out of sight."), said


@pytest.mark.parametrize("how", ["a drum in the fog", "a light by night"])
def test_a_ship_heard_or_known_by_her_light_alone_is_no_sail_to_the_readings(how):
    """The view's reader: her range was read off a drum in the fog, and she was seen to strike by a
    lantern at two miles."""
    from freesail.world import signals as S

    w = world_at(49.5, -5.5, climatology=True, crewed={"cap": 0})
    w._position, w._geo_last = Position(*WEST), (w.ship_x, w.ship_y)
    brig = _put(w, "Renard", OPEN, nation="france")
    _look(w)
    battery = action.battery_of(w.ship)
    battery.target, battery.target_words = brig.id, "a merchant brig"
    if how == "a drum in the fog":
        w.game_scenario.sky = dict(FOG)
        w.conditions = w.weather_of(w.own)
        S.vessel_locker(brig).fog_signals = True
        brig.position = destination(w.position, 200.0, 0.3 * units.NAUTICAL_MILE)
        heard = "sound"
    else:
        w.clock.tick += 14 * 3600
        S.vessel_locker(brig).lights = "stern lantern"
        brig.position = destination(w.position, 200.0, 2.0 * units.NAUTICAL_MILE)
        heard = "light"
    _look(w)
    assert [s.seen_as for s in w.lookout.sightings if s.feature.modern == brig.id] == [heard]
    brig.struck = True
    action._watch_struck(w, battery, int(w.clock.tick))
    assert not [e for e in w.log if e.kind == "action.enemy_struck"]
    assert w.submit("the enemy").text.endswith("a merchant brig.")
    assert "out of the lookout's sight" in w.submit("the range").text
    # and as she shows, by what she was made out to be
    brig.position = destination(w.position, 200.0, 0.08 * units.NAUTICAL_MILE)
    _look(w)
    w.lookout._sail_known.pop(f"sail:{brig.id}", None)
    action._watch_struck(w, battery, int(w.clock.tick))
    (told,) = [e.text for e in w.log if e.kind == "action.enemy_struck"]
    assert told == "A merchant brig has struck her colours!"


def test_no_order_tells_of_a_ship_by_her_light_alone_and_one_within_hail_is_hailed():
    """The view's reader: by the name she had given, a brig two miles off by night with a lantern
    showing was "beyond hail, 20.0 cables off", "two miles off, beyond a boat's pull"."""
    from freesail.world import signals as S

    w = world_at(49.5, -5.5, climatology=True, crewed={"cap": 0})
    w._position, w._geo_last = Position(*WEST), (w.ship_x, w.ship_y)
    w.clock.tick += 14 * 3600
    brig = _put(w, "Renard", OPEN, nation="france")
    S.vessel_locker(brig).lights = "none"
    brig.position = destination(w.position, 200.0, 0.2 * units.NAUTICAL_MILE)
    _look(w)
    assert w.daylight == "night" and w.submit("hail the brig").kind == "hail.answered"
    _look(w)
    brig.position = destination(w.position, 200.0, 2.0 * units.NAUTICAL_MILE)
    S.vessel_locker(brig).lights = "stern lantern"
    _look(w)
    _look(w)
    assert "light" in {s.seen_as for s in w.lookout.sightings if s.feature.modern == brig.id}
    for struck in (False, True):
        brig.struck = struck
        for order in (
            "hail the Renard",
            "send the boat to the Renard",
            "take possession of the Renard",
        ):
            said = w.submit(order)
            assert said.kind == "order.rejected", said.text
            words = said.text.split("):", 1)[1]
            for told in ("cables", "mile", "struck", "colours", "beyond"):
                assert told not in words, said.text


def test_a_boat_pulls_in_to_our_own_consorts_light_and_to_no_strangers():
    """The lead's question on the one tip: an order to our own consort by night, her lantern
    showing, that the trunk carried out and the rule refused."""
    from freesail.world import signals as S
    from tests.test_signal_guns import _company_by_night

    w, consort = _company_by_night(1.3, lantern=True, near=False, heaves=False)
    w.world_order('ship "Harpy": under the orders of the ship')
    lights = S.vessel_locker(consort)
    assert w.submit("go to the boat").kind == "person.aboard"
    here = w.hulls[w.players.id] if w.players.id in w.hulls else w.players

    def pull(lantern):
        lights.lights = lantern
        consort.position = destination(here.position, 90.0, 1.3 * units.NAUTICAL_MILE)
        w.run(60)
        consort.position = destination(here.position, 90.0, 1.3 * units.NAUTICAL_MILE)
        return w.submit("pull for the Harpy")

    dark = pull("none")
    assert dark.kind == "order.rejected" and "The Harpy is out of sight." in dark.text, dark.text
    lit = pull("stern lantern")
    assert lit.kind == "boat.oars" and "mile" not in lit.text, lit.text
    consort.under_orders_of = ""  # no consort of ours: a light is nobody's in particular
    w.submit("lie on your oars")
    stranger = pull("stern lantern")
    assert stranger.kind == "order.rejected" and "mile" not in stranger.text, stranger.text
