"""Package 153, group B: a captain's "no" is obeyed, and answers the question it was said to (player
B's reading of group A, and the lead's rulings of 1 January 2027)."""

from __future__ import annotations

import pytest

from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.core import replay
from tests import test_knowledge
from tests.test_captains_leave_153 import HIS, _leaves, _seated, _tired
from tests.test_knowledge import _officer_seated, call, reply, world_at

WHOLE = ("you have the deck", "you may work the ship")
NO_TACK = "The officer of the watch is not to tack ship until the captain says otherwise."


def _asks(w, words: str) -> None:
    w.submit(f"ask the captain {words}", actor=HIS)


def _gives(w, order: str, **more) -> str:
    return str(tools.call(w, OFFICER, "submit_order", {"text": order, **more}))


@pytest.mark.parametrize(
    "no", ["no", "No, sir, not yet.", "Wait", "Do not do it", "No; she gripes"]
)
@pytest.mark.parametrize("has", [WHOLE, ("you may tack ship",), ("tell the officer tack ship",)])
def test_a_no_to_an_asking_forbids_the_thing_whatever_leave_stands(has, no):
    """With the general authority, or leave by name, "May I tack ship, sir?", "no", and the tack
    went, and nobody was told."""
    w, h = _seated(*has)
    assert tools.may_give(w, OFFICER, "tack ship")
    _asks(w, "may I tack ship, sir?")
    h.agent.notices.clear()
    assert w.submit(f"tell the officer {no}").text.endswith(NO_TACK)
    assert any("you are not to tack ship until told otherwise" in n for n in h.agent.notices)
    assert not tools.may_give(w, OFFICER, "tack ship")
    assert "may not tack ship: the captain has said no to it." in _gives(w, "tack ship")
    assert not w.ship.extra.get("evolution")


def test_a_no_forbids_that_thing_alone():
    w, _h = _seated(*WHOLE)
    _asks(w, "may I take in the royals, sir?")
    w.submit("tell the officer no")
    assert not tools.may_give(w, OFFICER, "take in the royals")
    assert not tools.may_give(w, OFFICER, "take in the topgallants and royals")
    for order in ("take in the topgallants", "set the royals", "tack ship"):
        assert tools.may_give(w, OFFICER, order), order


def test_a_no_to_a_choice_is_to_all_that_was_named():
    w, _h = _seated(*WHOLE)
    _asks(w, "may I tack ship or wear ship, sir?")
    w.submit("tell the officer no")
    assert not tools.may_give(w, OFFICER, "tack ship")
    assert not tools.may_give(w, OFFICER, "wear ship")


@pytest.mark.parametrize(
    "otherwise",
    [
        "you may tack ship",
        "tell the officer tack ship",
        "tell the officer you may tack ship now",
        "you may work the ship",
        "a yes",
    ],
)
def test_the_no_stands_until_the_captain_says_otherwise(otherwise):
    w, _h = _seated(*WHOLE)
    _asks(w, "may I tack ship?")
    w.submit("tell the officer no")
    w.run(3600)
    w.submit("you have the deck")
    assert not tools.may_give(w, OFFICER, "tack ship")
    if otherwise == "a yes":
        _asks(w, "may I tack ship now?")
        text = w.submit("tell the officer yes").text
        assert text.endswith("The officer of the watch may tack ship again, by the captain's word.")
    else:
        assert w.submit(otherwise).kind != "order.rejected"
    assert tools.may_give(w, OFFICER, "tack ship")


@pytest.mark.parametrize("word", ["tell the officer do not tack ship", "you may not tack ship"])
def test_a_plain_forbidding_is_a_no(word):
    """Under the general authority "do not tack ship" changed nothing, and "you may not tack ship"
    was refused as an order: "was not allowed to tack ship"."""
    w, _h = _seated(*WHOLE)
    assert w.submit(word).text.endswith(NO_TACK)
    assert not tools.may_give(w, OFFICER, "tack ship") and tools.may_give(w, OFFICER, "wear ship")


@pytest.mark.parametrize(
    "word",
    [
        "do not tack ship before eight bells",
        "do not wait for me, tack ship",
        "no need to ask",
        "no sign of the brig yet",
        "do not shape a course for Brest before noon",
        "never mind the royals",
    ],
)
def test_what_is_no_plain_no_forbids_nothing(word):
    w, h = _seated(*WHOLE)
    w.submit(f"tell the officer {word}")
    assert not h.agent.forbidden and tools.may_give(w, OFFICER, "tack ship")


def _cried(w, kind: str, text: str, **data) -> None:
    w.record("notable", kind, text, data=data)


@pytest.mark.parametrize(
    "there",
    [
        ("lookout.land_ahead", "Land close ahead, half a mile!", {"urgent": True}),
        ("lookout.sighting", "Breakers on the larboard bow.", {"seen_as": "danger"}),
        ("anchor.dragging", "The best bower is dragging.", {}),
    ],
)
def test_past_a_no_the_officers_own_word_opens_for_a_danger_that_is_there(there):
    """The lead's ruling of 1 January 2027: a no is to a thing asked at leisure, and is no order to
    lose the ship. The log says the captain's no, the officer's reason, and the danger."""
    kind, cry, data = there
    w, _h = _seated(*WHOLE)
    _asks(w, "may I heave to, sir?")
    w.submit("tell the officer no")
    _cried(w, kind, cry, **data)
    assert "the captain has said no to it." in _gives(w, "heave to")  # without his word, no
    assert "on your own word, to avoid an immediate danger" in _gives(w, "heave to", danger="land")
    line = next(e.text for e in w.log if e.kind == "agent.danger")
    assert line == (
        "The officer of the watch gave that order on his own word, to avoid an immediate danger "
        f"(land): heave to. The captain had said no to it. The danger: {cry.rstrip('.!')}."
    )
    # it opens the helm, heaving to and an anchor, and nothing else
    _asks(w, "may I tack ship, sir?")
    w.submit("tell the officer no")
    assert "has said no to it." in _gives(w, "tack ship", danger="land")


def test_a_danger_that_is_only_the_officers_word_is_refused_past_a_no(monkeypatch):
    w, _h = _seated(*WHOLE)
    _asks(w, "may I heave to, sir?")
    w.submit("tell the officer no")
    refused = _gives(w, "heave to", danger="breakers ahead")
    assert (
        "may not heave to: the captain has said no to it, and no danger is cried, sounded or in "
        "sight (breakers ahead)."
    ) in refused
    assert not [e for e in w.log if e.kind == "agent.danger"]
    # nor is a danger of long ago one
    _cried(w, "lookout.land_ahead", "Land ahead.")
    assert tools.CRIED_WITHIN_S == 1800 and tools.danger_there(w, w.agents[OFFICER])
    monkeypatch.setattr(tools, "CRIED_WITHIN_S", 20)
    w.run(21)
    assert not tools.danger_there(w, w.agents[OFFICER])
    # nor are her sails lifting
    _cried(w, "ship.lifting", "Her sails lifting.")
    assert not tools.danger_there(w, w.agents[OFFICER])


def test_the_lead_and_what_is_in_sight_are_dangers_too():
    from types import SimpleNamespace as Of

    w, h = _seated()
    assert tools.danger_there(w, h) == ""
    sight = Of(seen_as="sail", judged_m=900.0, feature=Of(name="x"))
    w.lookout.sightings = [sight]
    assert tools.danger_there(w, h) == "a sail within five cables"
    sight.judged_m = 1000.0
    assert tools.danger_there(w, h) == ""
    sight.seen_as, sight.feature.name = "danger", "the Manacles"
    assert tools.danger_there(w, h) == "the Manacles within a mile"
    w.lookout.sightings = []
    w.navigation.last_cast = Of(tick=w.clock.tick, depth_m=7.0, text="By the deep four.")
    assert tools.danger_there(w, h) == "By the deep four"
    w.navigation.last_cast.depth_m = 30.0
    assert tools.danger_there(w, h) == ""


# -- a no answers the question it was said to -------------------------------------------------


def test_a_no_to_one_question_takes_back_no_yes_to_another():
    w, h = _seated()
    _asks(w, "may I tack ship, sir?")
    assert "this once" in w.submit("tell the officer yes").text
    _asks(w, "may I take in the royals, sir?")
    assert "taken back" not in w.submit("tell the officer no").text
    assert _leaves(h) == ["tack ship"] and tools.told_order(w, OFFICER, "tack ship")
    assert not tools.told_order(w, OFFICER, "take in the royals")


def test_a_no_to_a_question_of_fact_takes_back_nothing():
    w, h = _seated()
    _asks(w, "may I tack ship, sir?")
    w.submit("tell the officer yes")
    _asks(w, "is the wind backing, sir?")
    assert "taken back" not in w.submit("tell the officer no").text
    assert _leaves(h) == ["tack ship"] and not h.agent.forbidden


def test_second_thoughts_take_back_the_last_yes_and_not_the_one_before():
    w, h = _seated()
    for order in ("tack ship", "take in the royals"):
        _asks(w, f"may I {order}, sir?")
        w.submit("tell the officer yes")
    text = w.submit("tell the officer no, wait").text
    assert "The captain's word to take in the royals is taken back." in text
    assert _leaves(h) == ["tack ship"]


def test_no_wait_after_a_report_takes_back_the_last_yes_alone():
    w, h = _seated()
    for order in ("tack ship", "take in the royals"):
        _asks(w, f"may I {order}, sir?")
        w.submit("tell the officer yes")
    w.submit("say to the captain the hands are going aloft, sir", actor=HIS)
    text = w.submit("tell the officer no, wait").text
    assert text.endswith("The captain's word to take in the royals is taken back.")
    assert _leaves(h) == ["tack ship"]


# -- a yes to an officer who may do it already ------------------------------------------------


@pytest.mark.parametrize("has", [WHOLE, ("you may tack ship",)])
@pytest.mark.parametrize("asking", ["shall I tack, sir?", "may I tack ship, sir?"])
def test_a_yes_to_an_officer_who_may_do_it_already_says_nothing_of_leave(has, asking):
    w, h = _seated(*has)
    stood = _leaves(h)
    _asks(w, asking)
    assert w.submit("tell the officer very well").text.endswith("very well")
    assert _leaves(h) == stood and tools.may_give(w, OFFICER, "tack ship")


# -- kept, and by the other door --------------------------------------------------------------


@pytest.mark.parametrize("checkpoint", [True, False])
def test_a_no_stands_in_a_game_saved_and_opened(checkpoint, tmp_path):
    from freesail.api.session import ship_factory

    w = world_at()
    asks = reply("", call("submit_order", text="ask the captain may I tack ship?"))
    _officer_seated(w, [asks, reply("", call("stand_by", until="a glass"))])
    w.run(5)
    for line in (*WHOLE, "tell the officer no"):
        assert w.submit(line).kind != "order.rejected"
    w.run(30)
    path = tmp_path / "no.json"
    replay.save_to_file(w, path, checkpoint=checkpoint)
    copy, _report = replay.load_report(path, ship_factory)
    assert copy.agents[OFFICER].agent.forbidden == ["tack ship"]
    assert not tools.may_give(copy, OFFICER, "tack ship")


@pytest.mark.parametrize("who", ["the player", "a model"])
def test_a_model_captains_answer_no_forbids_it_too(who, monkeypatch):
    monkeypatch.setattr(test_knowledge, "ASKED", "ask the captain may I tack ship?")
    w, h, s, _give = test_knowledge._asks_and_is_answered(who, True)
    s.agent.general = True
    assert tools.may_give(w, s.station.name, "tack ship")
    result = str(tools.call(w, h.station.name, "answer", {"text": "No."}))
    assert "is not to tack ship until the captain says otherwise." in result
    assert not tools.may_give(w, s.station.name, "tack ship")


def test_the_no_was_said_to_that_officer_and_not_to_the_next():
    w, h = _seated(*WHOLE)
    _asks(w, "may I tack ship, sir?")
    w.submit("tell the officer no")
    h.stand_down("the session ended")
    assert not h.agent.forbidden


def test_another_man_called_up_is_not_told_how_to_take_the_deck():
    """The sentence is the captain's (the officer's reader's wish of a test)."""
    w, h = _seated("you have the deck")
    master = next(p for p in w.people.people if p.role == "master")
    master.where = "quarterdeck"
    _tired(w)
    w.needs.sleep_below(master)
    assert h.agent.has_deck
    assert w.needs.wake(master, None, "called", called=True) == "You wake, on the quarterdeck."


@pytest.mark.parametrize("said", ["before the closing", "with nobody there"])
def test_a_no_is_held_over_with_the_leave_for_a_model_that_has_its_station_again(said, tmp_path):
    """The game closed and opened again gives a model its station as it held it (package 152): what
    the captain had said no to is not got round by it."""
    from tests import test_session_kept as kept_over

    watch = kept_over.Watch(tmp_path)
    if said == "before the closing":
        watch.g.world.submit("tell the officer do not tack ship")
    world = kept_over._opened(kept_over._closed(watch), kept_over.ROADS[0])
    if said != "before the closing":
        world.submit("tell the officer do not tack ship")
    h = kept_over._again(world)
    assert h.agent.forbidden == ["tack ship"] and h.agent.general
    assert not tools.may_give(world, OFFICER, "tack ship")
    shown = str(h.model.seen)
    assert "you are not to tack ship until told otherwise" in shown


@pytest.mark.parametrize(
    "then",
    [
        "the model is seated again",
        "you may not tack ship",
        "you may tack ship only by day",
        "tell the officer do not tack ship",
        "you may work the ship",
    ],
)
def test_a_closing_saved_by_an_older_build_is_opened_with_no_list_of_noes(then, tmp_path):
    """The door's reader, 1 January 2027: a game that the build before closed has a station with no
    such field, and the model that came back to it was met by an error, its station half taken."""
    from tests import test_session_kept as kept_over

    path = kept_over._closed(kept_over.Watch(tmp_path))
    world = kept_over._opened(path, kept_over.ROADS[0])
    agent = world.agents[OFFICER].agent
    del agent.__dict__["forbidden"]
    assert not hasattr(agent, "forbidden")
    if then != "the model is seated again":
        world.submit(then)
    h = kept_over._again(world)
    assert h.agent.has_deck and h.agent.general and not h.agent.released
    assert tools.may_give(world, OFFICER, "set the royals")


def test_an_officer_seated_in_an_older_builds_save_is_told_no_and_allowed_by_name():
    """The same with the officer at the station as the game was saved."""
    for word in ("you may not tack ship", "you may tack ship", "tell the officer no"):
        w, h = _seated("you have the deck", "you may tack ship")
        del h.agent.__dict__["forbidden"]
        assert tools.may_give(w, OFFICER, "tack ship")
        w.submit(word)
        h.stand_down("the session ended")


def test_any_words_from_the_masthead_are_no_danger():
    """The officer's reader, 1 January 2027: "All is well aloft, sir" opened the way past a no for
    half an hour, and the log gave it as the danger."""
    w, _h = _seated(*WHOLE)
    _asks(w, "may I heave to, sir?")
    w.submit("tell the officer no")
    _cried(w, "agent.hail", "The lookout, from the masthead: All is well aloft, sir.")
    assert "no danger is cried, sounded or in sight" in _gives(w, "heave to", danger="breakers")


@pytest.mark.parametrize(
    ("no", "then"),
    [
        ("come to an anchor", "let go the best bower"),
        ("let go the anchor", "come to an anchor"),
        ("weigh", "get under way"),
        ("put her about", "tack ship"),
        ("wear ship", "box haul"),
        ("heave to", "back the main topsail"),
        ("back the main topsail", "heave to"),
        ("heave to", "lie a try"),
        ("take in the royals", "furl the royals"),
        ("set the royals", "sheet home the royals"),
        ("engage the brig", "fire as they bear"),
    ],
)
def test_a_no_to_a_thing_is_a_no_to_it_by_any_name(no, then):
    """ "May I come to an anchor, sir?", "no", and "let go the best bower" was carried."""
    w, h = _seated(*WHOLE)
    w.submit(f"tell the officer do not {no}")
    assert h.agent.forbidden == [no]
    assert "the captain has said no to it" in _gives(w, then)
    # and it is allowed by any name too
    w.submit(f"tell the officer {then}")
    assert not h.agent.forbidden


@pytest.mark.parametrize(
    ("no", "then"),
    [
        ("tack ship", "wear ship"),
        ("heave to", "fill away"),
        ("heave to", "back the fore topsail"),
        ("take in the royals", "furl the jib"),
        ("reef the topsails", "take in the topsails"),
        ("steer west", "bear away two points"),
    ],
)
def test_what_is_another_thing_is_not_forbidden_with_it(no, then):
    w, _h = _seated(*WHOLE)
    w.submit(f"tell the officer do not {no}")
    assert "the captain has said no to it" not in _gives(w, then)


@pytest.mark.parametrize("call", ["call", "send for", "pass the word for"])
@pytest.mark.parametrize("no", ["no", "do not {call} the captain"])
def test_to_call_the_captain_is_never_forbidden_by_any_name(no, call):
    """The officer's reader, 1 January 2027: "May I call the captain?", "no", and he could not be
    called, whatever the danger; and then the same by the order's other names."""
    w, h = _seated(*WHOLE)
    _asks(w, f"may I {call} the captain, sir?")
    told = w.submit(f"tell the officer {no.format(call=call)}").text
    assert not h.agent.forbidden and "is not to" not in told
    w.submit("go below")
    w.run(60)
    said = _gives(w, "call the captain: breakers ahead")
    assert "sends for the captain: breakers ahead" in said, said


@pytest.mark.parametrize("no", ["set the royals", "sheet home the royals"])
@pytest.mark.parametrize("lifts", ["you may make all sail", "tell the officer set the royals"])
def test_a_no_to_setting_a_sail_is_a_no_to_making_all_sail(no, lifts):
    """The officer's reader, 1 January 2027: "may I set the royals?", "no", and `make all sail` had
    the hands at all three. Plain sail is another thing; and leave for either ends the no."""
    w, h = _seated(*WHOLE)
    _asks(w, f"may I {no}, sir?")
    w.submit("tell the officer no")
    assert "the captain has said no to it" in _gives(w, "make all sail")
    assert tools.may_give(w, OFFICER, "set plain sail")
    w.submit(lifts)
    assert not h.agent.forbidden
    assert "the captain has said no" not in _gives(w, "make all sail")


def test_a_no_to_making_all_sail_is_no_no_to_one_sail():
    w, _h = _seated(*WHOLE)
    _asks(w, "may I make all sail, sir?")
    w.submit("tell the officer no")
    assert not tools.may_give(w, OFFICER, "make all sail")
    w.submit("you may set the jib")
    assert tools.may_give(w, OFFICER, "set the jib")
    assert not tools.may_give(w, OFFICER, "make all sail")


def test_leave_for_a_part_ends_the_no_to_that_part():
    """The officer's reader, 1 January 2027: "do not set the royals", "you may set the fore royal",
    and he might set all three."""
    w, h = _seated(*WHOLE)
    w.submit("tell the officer do not set the royals")
    w.submit("you may set the fore royal")
    assert tools.may_give(w, OFFICER, "set the fore royal")
    for order in ("set the main royal", "set the mizzen royal", "set the royals", "make all sail"):
        assert not tools.may_give(w, OFFICER, order), order
    w.submit("tell the officer you may set the main royal")
    assert h.agent.forbidden == ["set the mizzen royal"]
    w.submit("you may set the royals")
    assert not h.agent.forbidden and tools.may_give(w, OFFICER, "make all sail")


@pytest.mark.parametrize("lifts", ["set the topgallants and royals", "make all sail"])
def test_leave_for_more_ends_the_whole_of_a_no(lifts):
    w, h = _seated(*WHOLE)
    w.submit("tell the officer do not set the royals")
    w.submit(f"you may {lifts}")
    assert not h.agent.forbidden
