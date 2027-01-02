"""Package 153's second bundle: carried faults 517, 518, 523, 531, 532, 545 and 546, met in the
owner's two long games and the week's play of December 2026."""

from __future__ import annotations

import json
from types import SimpleNamespace as Of

import pytest

from freesail import units
from freesail.agents.agent import CAPTAIN, SamplingPolicy
from freesail.agents.agent import captain as captain_station
from freesail.agents.harness import Harness
from freesail.api import readings as R
from freesail.world import crews as K
from freesail.world import signals as S
from tests.test_brains import put, world_at
from tests.test_crews import hove_to_world
from tests.test_knowledge import Fake, call, reply


def _brig(w, name: str = "X", at: str = "49 30.3 N 5 30 W", what: str = "merchant brig"):
    return put(w, what, "britain", at, "bound for Falmouth", "bound for Falmouth", name=name)


def _crewed():
    w = hove_to_world()
    b = _brig(w, at="49 31 N 5 30 W")
    w.run(61)
    assert b.crew is not None and b.crew.shape == "full"
    return w, b


def _ordered(w, text: str) -> str:
    e = w.world_order(text, "t")
    assert e.data["result"] == "done", e.text
    return e.text


def _her_captain_seated(crew, until: str = "eight bells"):
    script = [reply("", call("stand_by", until=until))]
    policy = SamplingPolicy.in_lockstep(600, "urgent", "urgent")
    h = Harness(crew, captain_station(policy, 36000, world=crew), Fake(script, loop=True))
    h.model_name, h.door = "the fake captain", "runner"
    h.start()
    return h


# -- 517: hove to by order, and a boat sent off ----------------------------------------------


def test_a_ship_hove_to_by_order_lies_so_through_an_order_that_is_not_of_her_sailing():
    w, b = _crewed()
    _ordered(w, 'ship "X": order heave to for a watch')
    cap = b.crew.captain
    until = cap.over_head_until
    assert cap.holds_her_hove_to()
    w.run(600)
    _ordered(w, 'ship "X": order sound the well')
    assert cap.over_head_order == "heave to" and cap.over_head_until == until
    # an order of her sailing is instead of it
    _ordered(w, 'ship "X": order fill away')
    assert cap.over_head_order == "fill away" and not cap.holds_her_hove_to()


@pytest.mark.parametrize("away", [True, False])
def test_she_waits_for_her_boat_past_her_time_and_no_longer(away, monkeypatch):
    w, b = _crewed()
    _ordered(w, 'ship "X": order heave to')
    cap = b.crew.captain
    boat = Of(away=away, hull="", lost=False)
    monkeypatch.setattr(b.crew.dealings, "boat", boat)
    monkeypatch.setattr(cap, "over_head_until", int(b.crew.clock.tick))
    cap.tick()
    assert cap.holds_her_hove_to() is away
    boat.away = False
    cap.tick()
    assert not cap.holds_her_hove_to()


# -- 518: an intent changed is told to a seated captain ----------------------------------------


def test_an_intent_changed_is_put_to_the_captain_who_is_seated_and_wakes_him():
    w, b = _crewed()
    h = _her_captain_seated(b.crew)
    w.run(61)
    assert h.agent.standing_by
    turns = h.agent.samples if hasattr(h.agent, "samples") else None
    said = _ordered(w, 'ship "X": intent the hour has come, bear up at once')
    assert said.endswith("it is put to whoever holds her captain's station, as orders changed.")
    assert "the rules-based captain will not follow it" not in said
    assert "Your orders are changed: the hour has come, bear up at once." in h.agent.word
    w.run(5)
    assert not h.agent.word and (turns is None or h.agent.samples > turns)
    # the same again is no change, and is not said to be one
    said = _ordered(w, 'ship "X": intent the hour has come, bear up at once')
    assert "it is put to" not in said and not h.agent.word
    assert "the rules-based captain will not follow it" not in said


def test_of_an_intent_changed_every_word_he_reads_is_the_same_and_no_captain_says_it():
    """The officer's reader: the reason of his turn said "your orders, changed", and the chat door
    put "The captain tells you:" before the sentence, to the captain."""
    from freesail.agents.model import Turn
    from freesail.agents.repl import render_turn
    from freesail.world.orders import ORDERS_CHANGED

    w, b = _crewed()
    h = _her_captain_seated(b.crew)
    w.run(61)
    _ordered(w, 'ship "X": intent bound for Plymouth')
    w.run(5)
    turn = next(
        t for t in reversed(h.turns) if isinstance(t.content, dict) and t.content.get("word")
    )
    # at the API door, the whole of his turn
    assert turn.content["reason"] == ORDERS_CHANGED == "your orders are changed"
    assert turn.content["word"] == "Your orders are changed: bound for Plymouth."
    assert any(n.endswith(": your orders are changed.") for n in turn.content["notices"])
    assert "orders, changed" not in json.dumps(turn.content)
    # and at the chat door
    text = render_turn(turn)
    assert "\nYour orders are changed: bound for Plymouth.\n" in text
    assert "The captain tells you" not in text and "orders, changed" not in text
    # another word with it is the captain's as it was
    both = render_turn(
        Turn(turn.role, {**turn.content, "word": "Well done.\n" + turn.content["word"]})
    )
    assert "\nThe captain tells you: Well done.\nYour orders are changed: bound" in both
    # to him in a boat of hers the same; to another station the captain's word is the captain's
    for you, his in (
        ("You: Captain Pope, captain of the X, in the cutter; the deck his", True),
        ("You: Mr Hart, the officer of the watch, on deck; the deck yours", False),
        ("You: the captain's clerk, below; the deck the officer's", False),
    ):
        text = render_turn(Turn(turn.role, {**turn.content, "you": you}))
        assert ("The captain tells you" not in text) is his, you


def test_the_captain_of_the_players_own_ship_is_told_so_too():
    """`captain: intent ...`, the same change, was as silent."""
    w, _b = _crewed()
    said = _ordered(w, "captain: intent bound for Falmouth")
    assert "it is put to" not in said
    h = _her_captain_seated(w)
    w.run(61)
    assert h.agent.standing_by
    said = _ordered(w, "captain: intent bound for Plymouth")
    assert said.endswith("it is put to whoever holds her captain's station, as orders changed.")
    assert "Your orders are changed: bound for Plymouth." in h.agent.word
    w.run(5)
    assert "it is put to" not in _ordered(w, "captain: intent bound for Plymouth")
    assert not h.agent.word


def test_with_nobody_at_her_captains_station_the_answer_is_as_it_was():
    w, _b = _crewed()
    said = _ordered(w, 'ship "X": intent the hour has come, bear up at once')
    assert "the rules-based captain will not follow it" in said and "it is put to" not in said


# -- 523: the commodore makes a signal ----------------------------------------------------------


@pytest.mark.parametrize("under", [True, False])
def test_the_commodore_makes_a_signal_wakes_who_stands_by_for_it(under):
    w = world_at(49.5, -5.5)
    flag = _brig(w, "Medea", "49 29.5 N 5 30 W", "frigate")
    if under:
        _ordered(w, 'squadron: "the trade" of Britain under the Medea with us, bound for Falmouth')
    w.run(120)
    kind, _text, _d = S.far_order_words(w, flag, "make the signal: make sail")
    assert kind == "signal.made"
    w.run(300)
    spec = R.EVENTS["the commodore makes a signal"]
    read = [e for e in w.log if e.kind == "signal.read"]
    assert read, [e.text for e in w.log]
    assert any(R.event_matches(spec, e.kind, e.data) for e in read) is under


# -- 531: four cables by eye --------------------------------------------------------------------


@pytest.mark.parametrize(("judged", "says"), [(4.0, "farther off than she looks"), (6.0, "judges")])
def test_a_ship_beyond_hail_is_refused_in_what_the_deck_knows(judged, says):
    w = world_at(49.5, -5.5)
    b = _brig(w, at="49 30.61 N 5 30 W")
    w.run(61)
    sail = next(s for s in w.lookout.sightings if str(s.feature.modern) == b.id)
    w.lookout.sightings = [
        Of(
            **{k: getattr(sail, k) for k in ("feature", "bearing_deg", "distance_m", "seen_as")},
            judged_m=judged * units.CABLE,
            estimate_m=None,
        )
    ]
    from freesail.world.hail import _beyond_hail

    said = _beyond_hail(w, b)
    assert said.startswith("She is beyond hail: the trumpet carries four cables") and says in said
    assert "by the lookout's eye" in said or "by eye" in said
    assert "6.1" not in said


# -- 532: a squadron of several ships ------------------------------------------------------------


@pytest.mark.parametrize(
    "form", ["the Ann, the Betsy, the Clara", "the Ann, the Betsy, and the Clara"]
)
@pytest.mark.parametrize("goal", ["bound for Plymouth", "run home to Plymouth"])
def test_a_squadron_of_several_ships_has_them_all_and_its_goal(form, goal):
    w = world_at(49.5, -5.5)
    for i, name in enumerate(("Medusa", "Ann", "Betsy", "Clara")):
        _brig(w, name, f"49 {20 + i} N 5 40 W")
    text = _ordered(w, f'squadron: "the trade" of Britain under the Medusa with {form}, {goal}')
    assert "Medusa, Ann, Betsy, Clara" in text and text.endswith(f"the goal {goal}.")


def test_a_ships_name_misspelt_is_no_goal():
    w = world_at(49.5, -5.5)
    for i, name in enumerate(("Medusa", "Ann")):
        _brig(w, name, f"49 {20 + i} N 5 40 W")
    e = w.world_order(
        'squadron: "the trade" of Britain under the Medusa with the Ann, the Betsey, bound for '
        "Plymouth",
        "t",
    )
    assert e.data["result"] != "done" and "No ship named 'the Betsey'" in e.text


# -- a far ship told to alter course by so many points --------------------------------------------


@pytest.mark.parametrize(("order", "turns"), [("starboard", 22.5), ("larboard", -22.5)])
def test_a_far_ship_alters_her_course_by_the_points_signalled(order, turns):
    """The British night signals No. 40 and No. 50 ("steer two points to starboard"), obeyed by a
    ship at far detail, stopped the game with an error of the arithmetic."""
    w = world_at(49.5, -5.5)
    b = _brig(w, at="49 40 N 5 30 W")
    was = float(b.heading_deg)
    done = S.far_perform(w, b, f"steer two points to {order}")
    assert done, done
    from freesail.world.geo import bearing_and_distance

    to = bearing_and_distance(b.position, b.plan[0][1])[0]
    assert abs((to - was - turns + 180.0) % 360.0 - 180.0) < 0.5


# -- 545: the pilot's cutter sent away -----------------------------------------------------------


def test_a_pilots_cutter_sent_home_is_said_to_be_and_answers_as_one():
    from freesail.world.hail import answer_by_table
    from tests.test_ports import SOUTH_OF_FALMOUTH, _hailed
    from tests.test_ports import world_at as port_world

    w = port_world(SOUTH_OF_FALMOUTH, heading=0.0, speed=4.0)
    w.submit("set plain sail")
    _hail, cutter = _hailed(w)
    answer = answer_by_table(w, cutter, "what ship is that? where bound?")
    assert "pilot" in answer and "The the" not in answer and "ballast" not in answer
    w.submit("decline the pilot")
    e = w.submit("decline the pilot")
    assert "no pilot's boat is in sight" not in e.text
    assert "the Falmouth cutter in sight is sent home already" in e.text


# -- 546: once the lugger, always the lugger -----------------------------------------------------


def test_a_sail_answers_to_what_she_has_been_called_while_she_is_in_sight():
    w = world_at(49.5, -5.5)
    b = _brig(w)
    w.run(61)
    look = w.lookout
    fid = next(s.feature.id for s in look.sightings if str(s.feature.modern) == b.id)
    look._sail_known[fid] = "a lugger"
    look._keep_called(fid)
    b.kind = b.what = "a chasse-mar\u00e9e"  # made out for what she is
    look._sail_known[fid] = b.words_at(look._sail_said[fid])
    assert [s.feature.id for s in look.sails_named("the lugger", w)] == [fid]
    assert [s.feature.id for s in look.sails_named("the chasse-mar\u00e9e", w)] == [fid]
    # but another who is a lugger now is the one meant
    c = _brig(w, "Y", "49 30.6 N 5 31 W")
    w.run(61)
    other = next(s.feature.id for s in look.sightings if str(s.feature.modern) == c.id)
    c.kind = c.what = "a lugger"
    assert [s.feature.id for s in look.sails_named("the lugger", w)] == [other]


def test_a_sail_is_not_called_by_the_colours_she_has_hauled_down():
    """What 546 keeps of her is her rig and her build; by her colours she is what she shows now
    (carried fault 565)."""
    w = world_at(49.5, -5.5)
    b = _brig(w)
    w.run(61)
    look = w.lookout
    s = next(s for s in look.sightings if str(s.feature.modern) == b.id)
    fid = s.feature.id
    look._sail_known[fid] = "a Danish lugger, standing to the east; under Danish colours"
    look._keep_called(fid)
    look._sail_known[fid] = b.words_at(look._sail_said[fid])
    assert [x.feature.id for x in look.sails_named("the lugger", w)] == [fid]
    assert look.sails_named("the Danish lugger", w) == []


def test_the_hold_of_a_glass_is_what_the_orders_words_say():
    assert K.HAND_HOLD_S == 1800 and CAPTAIN == "captain"
