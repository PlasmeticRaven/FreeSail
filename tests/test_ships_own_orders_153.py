"""Package 153, group F: the ship's own orders (carried faults 522, 538 and 539, met in the
owner's two long games of December 2026)."""

from __future__ import annotations

import pytest

from freesail import units
from tests.test_knowledge import world_at
from tests.test_who_hears_153 import _ships

HOVE_TO = "She is hove to; fill away before giving her a course."


def _filled(w, order: str) -> str:
    w.submit("fill away")
    w.run(2)
    said = w.submit(order).text
    for _ in range(60):
        w.run(10)
        if "hove_to" not in w.ship.extra:
            break
    assert "hove_to" not in w.ship.extra
    return said


def _hove_to():
    w = world_at()
    w.submit("heave to")
    w.run(2)
    # the lead's ruling of 30 September: no course bears her away in the middle of heaving to
    assert HOVE_TO in w.submit("keep her full").text
    for _ in range(80):
        w.run(10)
        if "hove_to" in w.ship.extra:
            break
    assert "hove_to" in w.ship.extra and HOVE_TO in w.submit("steer south").text
    return w


def test_truth_7_1171_a_course_given_as_she_fills_is_the_course_she_fills_to():
    """Truth 7-1171: a ship filling away takes `steer <course>`, and has it when she is full; one
    heaving to, or hove to, is refused as she was."""
    w = _hove_to()
    wind, tack = w.wind.direction_from, 1.0 if w.ship.dyn.tack == "starboard" else -1.0
    course = round(units.rad_to_deg(units.wrap_2pi(wind - tack * units.deg_to_rad(110.0))))
    said = _filled(w, f"steer {course}")
    assert said.startswith("She is filling away; she has") and "when her sails are full" in said
    off = units.wrap_pi(w.ship.dyn.target_heading - units.deg_to_rad(course))
    assert abs(units.rad_to_deg(off)) < 1.0
    # one on the other tack, or too near the wind, is not promised her: the order says what the
    # line of her filling will
    for bearing, why in ((110.0, "lies on the other tack"), (-20.0, "lies too near the wind")):
        w = _hove_to()
        wind, tack = w.wind.direction_from, 1.0 if w.ship.dyn.tack == "starboard" else -1.0
        course = round(units.rad_to_deg(units.wrap_2pi(wind + tack * units.deg_to_rad(bearing))))
        said = _filled(w, f"steer {course}")
        assert why in said and "when her sails are full" not in said, said
        (full,) = [e for e in w.log if e.kind == "ship.filled_away"]
        assert full.data["not_laid"] in said and full.data["course_ordered"] is False
    # the rules captain's and a standing order's are refused as they were: each gives it again
    for actor in ("captain's rule 'on passage'", "standing order 'the leg'"):
        w = _hove_to()
        w.submit("fill away")
        w.run(2)
        e = w.submit("steer south", actor=actor)
        assert e.kind == "order.rejected" and HOVE_TO in e.text, e.text
    # an older game's orders are replayed as they were answered, until the second it ends at
    w = _hove_to()
    w.submit("fill away")
    w.run(2)
    w.nations_names_from = int(w.clock.tick) + 2
    assert HOVE_TO in w.submit("steer south").text
    w.run(2)
    assert HOVE_TO not in w.submit("steer south").text
    # points want a course to be reckoned from, and the refusal says what to say
    w = _hove_to()
    assert "say the course itself" in _filled(w, "come up one point")


def test_truth_7_1172_a_chase_of_a_ship_by_her_kind_is_never_of_our_own_consort():
    """Truth 7-1172: with a stranger in sight 'a ship' is the stranger, though our consort is
    nearer; and with none the order is refused, with the words that would be hers."""
    w, _x = _ships(cables=10)
    e = w.world_order(
        'ship: a merchant brig "Archer" of Britain at 49 29.8 N 5 30 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    archer, x = w.vessels.find("Archer"), w.vessels.find("X")
    archer.under_orders_of = w.own.id
    w.run(61)
    for words in ("a ship", "the brig", "a sail"):
        found = w.lookout.sail_said(w, words, "chase")
        assert str(found.feature.modern) == str(x.id), words
    x.done = True
    w.run(61)
    e = w.submit("give chase to the brig")
    assert e.kind == "order.rejected" and "the Archer" in e.text, e.text


def test_truth_7_1173_a_shot_goes_across_the_bows_of_the_ship_named():
    """Truth 7-1173: by any name the deck has for her, from the side she bears on; a name nothing
    answers to is refused with the sails there are."""
    w, _x = _ships()
    w.submit("beat to quarters")
    w.run(900)
    for words in ("the X's bows", "the brig's bows", "the bows of the brig", "her bows"):
        e = w.submit(f"fire a shot across {words}")
        assert e.kind == "guns.fire" and "A shot across her bows" in e.text, (words, e.text)
    assert "Nothing in sight answers to" in w.submit("fire a shot across the Hero's bows").text


@pytest.mark.parametrize(("off", "side"), [(60.0, "starboard"), (-60.0, "larboard")])
def test_the_shot_is_from_the_side_the_ship_named_bears_on(off, side):
    import dataclasses
    import math

    from freesail.combat.guns import battery_of
    from freesail.orders.gunnery import _a_gun_for_a_signal, _side_a_bow_lies

    w, x = _ships()
    w.submit("beat to quarters")
    w.run(900)
    hers = str(x.vessel.id)
    bears = (math.degrees(float(w.ship.heading)) + off) % 360.0
    w.lookout.sightings = [
        dataclasses.replace(s, bearing_deg=bears) if str(s.feature.modern) == hers else s
        for s in w.lookout.sightings
    ]
    lies = _side_a_bow_lies(w.ship, hers)
    gun = _a_gun_for_a_signal(w.ship, battery_of(w.ship), lee=False, windward=False, side=lies)
    assert (lies, gun.side) == (side, side)


def test_run_out_already_says_how_many_are():
    w = world_at()
    w.submit("beat to quarters")
    w.run(900)
    w.submit("run in the guns")
    w.submit("run out the guns")
    e = w.submit("run out the guns")
    assert e.kind == "guns.run_out" and "are run out now" in e.text and e.data["run_out"] == 0


@pytest.mark.parametrize("words", ["a warning shot", "a shot across the bow"])
def test_the_older_words_of_a_warning_shot_stand(words):
    from freesail.orders.gunnery import _fire_words

    assert _fire_words(world_at().ship, words)["across"] is True
