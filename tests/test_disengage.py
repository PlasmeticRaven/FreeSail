"""`disengage`, the owner's order of 2 January 2027 (V-g91): "Do we have an order to "disengage" or
"engage nothing" and clear whatever is engaged?" There was none: `cease firing`, `hold your fire`
and `secure the guns` held the fire and left the enemy the guns' mark, and a later "fire as they
bear" went back to her."""

from __future__ import annotations

import pytest

from freesail import units
from freesail.combat.guns import FireMode, battery_of
from freesail.combat.small_arms import Musketry
from freesail.world.geo import destination
from tests.test_brains import put
from tests.test_far_last_list import _a_friend_and_an_enemys_prize, _at


def _in_action(*then: str):
    """The frigate at quarters and engaged with a French frigate, and a friend's brig-sloop by."""
    w, sloop, _brig = _a_friend_and_an_enemys_prize()
    west = destination(w.position, 270.0, 0.8 * units.NAUTICAL_MILE)
    foe = put(w, "frigate", "france", _at(west), "bound for Brest", "bound for Brest", name="Foe")
    w.run(60)
    for order in ("engage her to starboard", *then):  # she is at quarters for the prize
        e = w.submit(order)
        assert e.kind != "order.rejected", e.text
    w.run(5)
    return w, foe, sloop, battery_of(w.ship)


@pytest.mark.parametrize(
    "order",
    [
        "disengage",
        "disengage her",
        "disengage the frigate",
        "engage nothing",
        "engage no one",
        "break off the action",
        "leave off the action",
    ],
)
def test_disengage_holds_the_fire_and_leaves_the_guns_no_mark(order):
    w, foe, _sloop, battery = _in_action()
    assert battery.target == foe.id and battery.mode is FireMode.AS_THEY_BEAR
    helm = (w.ship.dyn.helm_mode, w.ship.dyn.target_heading)
    told = w.submit(order)
    assert told.kind == "guns.disengage", told.text
    assert told.text == (
        "Disengage from the frigate: the guns hold their fire, and have no mark now."
    )
    assert battery.target is None and battery.engaged is None and battery.mode is FireMode.HOLD
    assert (w.ship.dyn.helm_mode, w.ship.dyn.target_heading) == helm
    assert w.submit("disengage").text == "Nothing is engaged."


def test_after_it_the_guns_told_to_fire_have_nobody_to_fire_at_and_another_is_engaged_at_once():
    """`cease firing` keeps her, as it did; and the word to fire after `disengage` finds no mark."""
    w, foe, _sloop, battery = _in_action("cease firing")
    assert battery.target == foe.id and battery.mode is FireMode.HOLD
    assert w.submit("disengage").text == "Disengage from the frigate: the guns have no mark now."
    opened = w.submit("fire as they bear")
    assert "No mark is engaged" in opened.text and battery.target is None
    w, foe, _sloop, battery = _in_action("disengage", "engage her to larboard")
    assert (battery.target, battery.engaged) == (foe.id, "larboard")
    assert battery.mode is FireMode.AS_THEY_BEAR


def test_the_marines_and_the_small_arms_hold_their_fire_with_the_guns():
    w, _foe, _sloop, battery = _in_action("marines fire at will")
    arms = w.ship.extra["musketry"]
    assert isinstance(arms, Musketry) and arms.mode != "hold"
    told = w.submit("break off the action")
    assert "the guns and the small arms hold their fire" in told.text
    assert arms.mode == arms.small_arms_mode == "hold" and battery.target is None


def test_another_ship_named_is_not_the_one_engaged_and_nothing_is_broken_off():
    w, foe, _sloop, battery = _in_action()
    told = w.submit("disengage the brig-sloop")
    assert told.kind == "order.rejected" and "She is engaged with the frigate" in told.text
    assert battery.target == foe.id and battery.mode is FireMode.AS_THEY_BEAR


@pytest.mark.parametrize("order", ["disengage", "disengage the brig-sloop"])
def test_a_friend_engaged_in_error_is_let_go_by_her_own_name_or_by_none(order):
    w, _foe, sloop, battery = _in_action("engage the British brig-sloop of war to starboard")
    assert battery.target == sloop.id
    told = w.submit(order)
    assert told.kind == "guns.disengage" and "brig-sloop" in told.text, told.text
    assert battery.target is None and battery.mode is FireMode.HOLD


def test_it_is_an_order_for_the_book_and_may_be_given_with_the_hands_piped_down():
    w, _foe, _sloop, battery = _in_action()
    kept = w.submit('standing order "let her go": at the enemy strikes then disengage')
    assert kept.kind != "order.rejected", kept.text
    w.submit("pipe down")
    assert battery.target is not None
    assert w.submit("disengage").kind == "guns.disengage" and battery.target is None


def test_the_hands_piped_down_the_guns_hold_their_fire_and_the_mark_is_kept():
    """Carried fault 679: the hands were sent from quarters and the guns left to fire as they
    bore. The mark stands for whoever goes to quarters again, and the word opens the fire."""
    w, foe, _sloop, battery = _in_action("marines fire at will")
    told = w.submit("pipe down")
    assert told.text.startswith(
        "The hands piped down from quarters; the guns hold their fire, and are as they stand until "
        "secured."
    )
    arms = w.ship.extra["musketry"]
    assert battery.mode is FireMode.HOLD and arms.mode == arms.small_arms_mode == "hold"
    assert battery.target == foe.id
    fired = len([e for e in w.log if e.kind.startswith("guns.fired")])
    w.run(300)
    assert len([e for e in w.log if e.kind.startswith("guns.fired")]) == fired
    w.submit("beat to quarters")
    w.submit("fire as they bear")
    assert battery.mode is FireMode.AS_THEY_BEAR and battery.target == foe.id


def test_piped_down_with_the_fire_held_already_it_is_said_as_it_was():
    w, _foe, _sloop, _battery = _in_action("cease firing")
    told = w.submit("pipe down")
    assert "piped down from quarters; the guns as they stand until secured." in told.text


HELD = "The guns are held at your order: 'fire as they bear' to open."


def _rounds(w) -> int:
    return len([e for e in w.log if e.kind.startswith("guns.fired")])


def test_sent_to_quarters_again_he_is_told_that_the_guns_are_held():
    """The play reader's must on ec7376a53, and its scene: two minutes into a fight the hands piped
    down, two minutes later the drum, and then ten minutes with the mark kept, the guns silent and
    not a word of why. The drum says it now, as it does after `cease firing`, and the word opens
    the fire."""
    w, foe, _sloop, battery = _in_action()
    w.run(120)
    w.submit("pipe down")
    w.run(120)
    beat = w.submit("beat to quarters")
    assert beat.text.startswith("Beat to quarters!") and beat.text.endswith(HELD)
    fired = _rounds(w)
    w.run(600)
    assert _rounds(w) == fired and battery.target == foe.id
    assert "held" not in w.submit("fire as they bear").text
    assert battery.mode is FireMode.AS_THEY_BEAR and not battery.held_by_order


def test_piped_down_with_no_fire_to_hold_the_drum_says_what_it_said():
    """Never engaged, or her guns secured before the hands went down: nothing was held."""
    w, _foe, _sloop, _battery = _in_action("secure the guns")
    for _ in range(20):
        w.run(60)
        if not w.ship.extra["quarters"].at_quarters:
            break
    assert not any(g.cast_loose for g in w.ship.guns.values())
    w.submit("pipe down")
    assert HELD not in w.submit("beat to quarters").text
