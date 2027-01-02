"""Package 153, carried fault 572: the deck is one thing, held by one. Two officers could have it
at once, by the captain's word to the second, and by a paused one resumed."""

from __future__ import annotations

import pytest

from freesail.agents import kept, tools
from freesail.agents.agent import OFFICER
from freesail.core import replay
from tests.test_clock_fault import _held
from tests.test_knowledge import world_at

SECOND = "second officer"


def _two(*lines: str):
    """The frigate, Mr Pearce the officer of the watch and Mr Pascoe the second officer seated."""
    w = world_at()
    first, second = _held(w, OFFICER), _held(w, SECOND)
    w.run(5)
    for line in lines:
        e = w.submit(line)
        assert e.kind != "order.rejected", e.text
    return w, first, second


def _has_it(w) -> list[str]:
    return [n for n, h in w.agents.items() if h.agent.deck]


def test_the_deck_given_to_one_officer_is_taken_from_the_other_and_both_are_told():
    w, first, second = _two("you have the deck", "you may work the ship", "you may tack ship")
    e = w.submit("second officer, you have the deck")
    assert e.text.startswith("Mr Pascoe, you have the deck. The second officer has the deck;")
    assert e.text.endswith("Mr Pearce is relieved of it.")
    assert _has_it(w) == [SECOND]
    told = "Mr Pascoe, the second officer, has the deck now, and you are relieved of it."
    assert (
        any(told in n for n in first.agent.notices) and "relieved of the deck" in first.agent.word
    )
    assert not any("relieved" in n for n in second.agent.notices)
    # what he was allowed by name is his still; his general authority waits for the deck
    assert not tools.off_watch_order(w, OFFICER, "set the royals") and first.agent.general
    assert tools.off_watch_order(w, OFFICER, "tack ship")
    assert w.submit("you have the deck").text.endswith("Mr Pascoe is relieved of it.")
    assert _has_it(w) == [OFFICER]


def test_i_have_the_deck_takes_it_from_everyone():
    """And so in a game of an older build, where two had it as it was saved."""
    w, first, second = _two("you have the deck")
    second.agent.deck, second.agent.deck_stamp = True, first.agent.deck_stamp
    e = w.submit("I have the deck")
    assert not _has_it(w)
    assert "officer of the watch stays" in e.text and "second officer stays" in e.text
    assert "the captain's already" in w.submit("I have the deck").text


@pytest.mark.parametrize("then", ["second officer, you have the deck", "I have the deck"])
def test_a_paused_officer_has_not_the_deck_again_where_it_has_gone_elsewhere(then):
    w, first, _second = _two("you have the deck")
    first.pause("the owner's word")
    assert not _has_it(w) and first.agent.deck_lost
    assert "does not have it again when he is resumed" in w.submit(then).text
    had = _has_it(w)
    assert "the deck" not in first.resume() and _has_it(w) == had and len(had) < 2


def test_the_captain_takes_a_paused_officers_claim_with_anothers_deck():
    w, first, second = _two("you have the deck")
    first.pause("the owner's word")
    second.agent.deck = True  # as an older build left them
    e = w.submit("I have the deck")
    assert "does not have it again when he is resumed" in e.text
    first.resume()
    assert not _has_it(w)


@pytest.mark.parametrize("then", ["second officer, you have the deck", "I have the deck"])
def test_a_deck_held_over_for_a_model_that_is_away_is_ended_with_the_rest(then):
    """Package 152 keeps it for the model whose game was closed: a claim like a paused one's."""
    w, first, second = _two("you have the deck")
    first.stand_down("the game was closed")
    first.agent.had_deck = True
    first.agent.hold_over("the model that was")
    assert first.agent.deck_held_over
    if then == "I have the deck":
        second.agent.deck = True
    said = w.submit(then).text
    assert not first.agent.deck_held_over, said
    assert _has_it(w) == ([] if then == "I have the deck" else [SECOND])


@pytest.mark.parametrize(
    ("before", "sick", "says", "has"),
    [
        ((), (), "the deck is given to Mr Pearce", [OFFICER]),
        ((), (OFFICER,), "the deck is given to Mr Pascoe", [SECOND]),
        ((), (OFFICER, SECOND), "Mr Pearce cannot take the deck, and nobody has it", []),
        (("you have the deck",), (), "the deck is the officer of the watch's", [OFFICER]),
        (("second officer, you have the deck",), (), "the deck is Mr Pascoe's", [SECOND]),
    ],
)
def test_as_the_captain_goes_below_one_has_it_and_by_a_rule(before, sick, says, has):
    """Whoever has it keeps it; else the officer of the watch; else the next who can take it."""
    w, _first, _second = _two(*before)
    for name in sick:
        w.stations.holder(name).sick = True
    assert w.submit("go below").text == f"The captain went below to his cabin; {says}."
    assert _has_it(w) == has


def test_the_command_devolving_relieves_the_officer_who_had_the_deck():
    w, _first, _second = _two("second officer, you have the deck")
    body = w.ship.extra["crew"].by_id[w.people.captain.sailor_id]
    body.hurt, body.wound, body.dressed = "wounded", "grave", True
    w.people.captain.where = "sick_berth"
    w.run(3)
    assert [e for e in w.log if e.kind == "ship.command_devolved"]
    assert _has_it(w) == [OFFICER]
    assert [e for e in w.log if "Mr Pascoe is relieved of it." in e.text]


def test_a_rules_captain_leaves_the_deck_with_the_officer_who_has_it():
    """He gives it where no officer has it, and not again to the officer of the watch each time
    the bill has passed it to another; and he takes it from the one who has it."""
    from types import SimpleNamespace

    from freesail.world.captains import Captain

    w, first, _second = _two("second officer, you have the deck")
    his = SimpleNamespace(
        seated=False, state="on passage", world=w, name="Mr Pope", _officer_held=lambda: first
    )
    Captain._deck_by_rule(his)
    assert _has_it(w) == [SECOND]
    from freesail.world.captains import CAPTAIN_ON_DECK_STATES

    his.state = sorted(CAPTAIN_ON_DECK_STATES)[0]
    Captain._deck_by_rule(his)
    assert not _has_it(w)
    assert w.log[-1].data["station"] == SECOND
    his.state = "on passage"
    Captain._deck_by_rule(his)
    assert _has_it(w) == [OFFICER]


@pytest.mark.parametrize("checkpoint", [True, False])
def test_it_is_the_same_in_a_game_saved_and_opened(checkpoint, tmp_path):
    from freesail.api.session import ship_factory

    w, _first, _second = _two("you have the deck", "second officer, you have the deck")
    w.run(5)
    path = tmp_path / "deck.json"
    replay.save_to_file(w, path, checkpoint=checkpoint)
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == ("checkpoint" if checkpoint else "replay")
    assert _has_it(copy) == [SECOND]


def test_with_nobody_having_it_the_answer_says_who_could():
    w, first, _second = _two()
    said = w.submit("I have the deck").text
    assert "No officer has the deck; it is the captain's already." in said
    assert "The second officer's station is held, by Mr Pascoe" in said
    first.stand_down("the session ended")
    for order in ("I have the deck", "you have the deck"):
        e = w.submit(order)
        assert (
            e.kind == "order.rejected" and "'second officer, you have the deck' gives it" in e.text
        )
    assert w.submit("second officer, you have the deck").kind == "agent.deck"


@pytest.mark.parametrize("last", [OFFICER, SECOND])
def test_an_older_save_with_two_holders_opens_with_the_one_last_given_it(last, tmp_path):
    from freesail.api.session import ship_factory

    w, first, second = _two()
    for h in (first, second):
        h.agent.deck, h.agent.deck_stamp = True, "Forenoon watch (10:00)"
        h.agent.deck_tick = 4 if h.station.name == last else 2
    path = tmp_path / "two.json"
    replay.save_to_file(w, path, checkpoint=True)
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint" and _has_it(copy) == [last]
    keeps, goes = ("Mr Pearce", "Mr Pascoe") if last == OFFICER else ("Mr Pascoe", "Mr Pearce")
    line = f"{keeps} keeps it, to whom it was last given. {goes} is relieved of it."
    assert any(line in x for x in report.words), report.words
    assert line in copy.agents[last].agent.notices[-1]
    other = copy.agents[SECOND if last == OFFICER else OFFICER]
    assert "you are relieved of it" in other.agent.notices[-1]


@pytest.mark.parametrize("cannot", ["paused", "its model's door gone"])
def test_as_the_captain_goes_below_an_officer_who_cannot_is_passed_over_for_the_next(cannot):
    w, first, _second = _two()
    if cannot == "paused":
        first.pause("the owner's word")
    else:
        kept.keep(first, True)
    assert "the deck is given to Mr Pascoe" in w.submit("go below").text
    assert _has_it(w) == [SECOND]


def test_of_two_decks_held_over_by_an_older_build_one_is_had_again():
    """A game closed by the build before, both its officers with the deck, and both models back."""
    w, first, second = _two("you have the deck")
    second.agent.deck = True
    for h, model in ((first, "one"), (second, "two")):
        h.stand_down("the game was closed")
        h.agent.had_deck = True
        h.agent.hold_over(model)
    for h, model in ((first, "one"), (second, "two")):
        h._reseat_now(model, "mcp", as_it_held=True)
    assert _has_it(w) == [OFFICER]
    lines = [e.text for e in w.log if "takes the station again" in e.text]
    assert "the deck" in lines[0] and "the deck" not in lines[1]
