"""A course given to a ship in tow of her boat is the boat's bearing (package 151; carried fault
541, the owner's frigate cruise of 26 to 31 December 2026; standard cases 1 and 6).

In a flat calm, all sail coming in and the launch ahead on the tow-line, `steer 15` was answered
three times "lies too near the wind to be laid; she is kept full and by", and then a point at a
time, eleven helm orders in 41 seconds. The helm's judgement weighed the wind and her rig and
never asked whether she was in tow; and `tow her with the boat to ...`, the order that would
have served, was refused once she was towing ("manned and away already"), so that nothing
turned the boat but ending the tow.

The scene: the frigate at rest in an air of half a knot from the south-west, towed by her launch
to the east. The orders are the captain's own, given at her prompt.
"""

from __future__ import annotations

import math

import pytest

from freesail.core import replay
from freesail.world import boats as B
from tests.test_reckoning import at_rest

FRIGATE = "data/ships/frigate-36.yaml"


def towed_east():
    w = at_rest(49.6, -5.2, ship=FRIGATE)
    e = w.submit("tow her with the launch to the E")
    assert e.kind == "boat.towing", e.text
    w.run(300)
    assert round(math.degrees(w.wind.direction_from)) == 225  # the air she would be judged by
    return w


def _tow_deg(w) -> float:
    return round(math.degrees(float(w.ship.extra["tow"]["bearing_rad"])) % 360.0, 1)


def _head(w) -> float:
    return math.degrees(float(w.ship.dyn.heading)) % 360.0


def test_541_a_course_given_her_in_tow_is_the_boats_bearing_and_she_comes_round_to_it():
    """`steer 240`, fifteen degrees from the air's eye, in tow: taken, the launch told to pull to
    the SW by W, the helm after her, and the ship's head there within the half hour. It was
    refused as too near the wind, and she was kept full and by with no way on her."""
    w = towed_east()
    e = w.submit("steer 240")
    assert e.kind == "helm.order", e.text
    assert "too near the wind" not in e.text and "full and by" not in e.text, e.text
    assert "She is in tow: the launch is hailed on the tow-line: she pulls to the SW by W" in e.text
    assert _tow_deg(w) == 240.0
    assert round(math.degrees(w.ship.dyn.target_heading)) == 240
    assert "towing ahead to the SW by W" in w.readings.words("boat")
    w.run(1800)
    assert _tow_deg(w) == 240.0, "the boat went back to her old bearing"
    assert abs(_head(w) - 240.0) < 15.0, _head(w)
    assert B.towing_hull(w, w.players) is not None, "the tow was ended by the course"


def test_541_a_course_in_points_turns_the_boat_too():
    w = towed_east()
    e = w.submit("steer 30")
    assert e.kind == "helm.order" and _tow_deg(w) == 30.0, e.text
    e = w.submit("steer two points to starboard")
    assert e.kind == "helm.order" and "She is in tow" in e.text, e.text
    assert _tow_deg(w) == 52.5


def test_541_the_tow_order_given_again_turns_the_boat_and_bare_it_says_what_serves():
    """`tow her with the launch to the NNE` while she tows: the boat turned, the same tow. With
    no bearing it is refused, and the refusal names her bearing now and the orders that turn her
    or end the tow. It was refused whole: "The launch is manned and away already"."""
    w = towed_east()
    boat = B.towing_hull(w, w.players)
    e = w.submit("tow her with the launch to the NNE")
    assert e.kind == "boat.towing", e.text
    assert "hailed on the tow-line: she pulls to the NNE" in e.text, e.text
    assert _tow_deg(w) == 22.5 and B.towing_hull(w, w.players) is boat
    bare = w.submit("tow her with the boat")
    assert bare.kind == "order.rejected", bare.text
    for words in ("towing her already, to the NNE", "give the helm a course", "the boat alongside"):
        assert words in bare.text, bare.text
    wrong = w.submit("tow her with the boat to the moon")
    assert wrong.kind == "order.rejected" and "is not a bearing to tow her on" in wrong.text
    assert _tow_deg(w) == 22.5


def test_541_out_of_tow_a_course_is_weighed_against_the_wind_as_it_was():
    """The tow ended and the launch hoisted in, the same course is the helm's to judge again:
    too near the wind to be laid, kept full and by. And a ship never in tow is judged so."""
    w = towed_east()
    assert w.submit("the boat alongside").kind == "boat.alongside"
    w.run(600)
    assert not w.ship.extra.get("tow")
    e = w.submit("steer 240")
    assert e.kind == "helm.order" and "lies too near the wind to be laid" in e.text, e.text
    fresh = at_rest(49.6, -5.2, ship=FRIGATE)
    e = fresh.submit("steer 240")
    assert "lies too near the wind to be laid" in e.text and "in tow" not in e.text, e.text


def test_541_a_world_in_tow_comes_through_the_checkpoint_with_the_tow_and_its_bearing():
    """A frigate in tow, a course given her, and the world copied by the checkpoint's own
    pickling (`replay.trial_copy`): the tow is in the copy with its new bearing, and the two
    worlds are the same fifteen minutes on, her head and the boat's bearing. The register of
    stores' slow half (`tests/test_extra_stores.py`) does not reach this: it holds the tow's
    store as wanting a world (no census world tows her with a boat), so a checkpoint of a world
    in tow is read back by no test but this one."""
    w = towed_east()
    assert w.submit("steer 240").kind == "helm.order"
    w.run(60)
    copy = replay.trial_copy(w, raising=True)
    assert B.towing_hull(copy, copy.players) is not None
    assert _tow_deg(copy) == _tow_deg(w) == 240.0
    w.run(900)
    copy.run(900)
    assert _tow_deg(copy) == _tow_deg(w) == 240.0
    assert abs(_head(copy) - _head(w)) < 0.01, (_head(copy), _head(w))
    assert B.towing_hull(copy, copy.players) is not None


def _convoys_frigate_in_a_light_air():
    """The `convoy` scenario's frigate with the shipped starter book in force, its wind lowered
    to three knots from the NE (player A's scene), all sail coming in."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/convoy.yaml")
    sf.scenario.wind_speed_kn = 3.0
    w = make_scenario_world(sf)
    begin(w, sf)
    assert round(math.degrees(w.wind.direction_from)) == 45 and w.wind.speed < 2.0
    for order in ("take in all sail", "furl everything"):
        w.submit(order)
    w.run(600)
    return w


@pytest.mark.parametrize(("said", "deg"), [("NE", 45.0), ("NNE", 22.5), ("N", 0.0)])
def test_541_a_standing_orders_helm_routine_does_not_turn_the_towing_boat(said, deg):
    """Player A's must on e701175a. The starter book every new player has is in force: its
    routine "keep her full" bears away a point when the apparent wind draws ahead, which a tow
    toward the wind does at once. She is towed to the NE, the NNE and the N in a light NE air,
    an hour each: the boat pulls the bearing ORDERED still, the routine's order is not carried
    out and says why, once. It was given to the boat, as every helm order in tow was, and she
    pulled a point off for the rest of the hour."""
    w = _convoys_frigate_in_a_light_air()
    e = w.submit(f"tow her with the boat to the {said}")
    assert e.kind == "boat.towing", e.text
    since = len(w.log)
    w.run(3600)
    assert _tow_deg(w) == deg, w.readings.words("boat")
    assert f"towing ahead to the {said} " in w.readings.words("boat") + " "
    routine = [x for x in w.log[since:] if "keep her full" in x.text]
    assert len(routine) == 1 and routine[0].kind == "order.rejected", [x.text for x in routine]
    assert "She is in tow of her boat" in routine[0].text
    assert "a standing order does not turn her" in routine[0].text, routine[0].text
    assert not [x for x in w.log[since:] if x.kind == "helm.order"]


def test_541_with_the_starter_book_in_force_her_commanders_own_course_still_turns_the_boat():
    """...and whoever commands her turns the boat as before: the player's `steer N`, and the
    order given again."""
    w = _convoys_frigate_in_a_light_air()
    assert w.submit("tow her with the boat to the NE").kind == "boat.towing"
    w.run(900)
    e = w.submit("steer N")
    assert e.kind == "helm.order" and "She is in tow" in e.text, e.text
    w.run(1800)
    assert _tow_deg(w) == 0.0
    again = w.submit("tow her with the boat to the NNE")
    assert again.kind == "boat.towing" and _tow_deg(w) == 22.5, again.text


def test_541_a_consorts_captain_turns_his_own_boat_by_his_own_word():
    """A consort whose captain the rules play, in tow of her own boat by his order: the tow's
    order given again as his own turns HER boat, as ours is turned. (She lies hove to in this
    scene, and a course by the helm is refused a ship hove to, in tow or not: one line, not
    built.)"""
    from tests import test_boat_command as T

    w = T._made()
    nancy = w.vessels.find("Nancy").crew
    out = w.world_order('ship "Nancy": order tow her with the boat to the E')
    assert out.data.get("result") == "done", out.text
    w.run(120)
    assert round(math.degrees(float(nancy.ship.extra["tow"]["bearing_rad"]))) == 90
    out = w.world_order('ship "Nancy": order tow her with the boat to the N')
    assert out.data.get("result") == "done", out.text
    w.run(5)
    assert round(math.degrees(float(nancy.ship.extra["tow"]["bearing_rad"])) % 360.0) == 0
    assert B.towing_hull(w, nancy) is not None
