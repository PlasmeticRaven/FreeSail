"""A boat sent to a ship by the lookout's words goes to the ship meant, says which, and can be
called back (package 151; carried fault 514, the owner's frigate cruise of 26 to 31 December
2026; standard cases 3, 4, 6, 10, 15 and 20).

In the rescue of a sinking frigate a consort lay between us and her on one bearing. The lookout
has both in the same words but for the distance; `send the boat to the frigate bearing SW by W`
took the nearer and its line said "away for the frigate", twice, twenty minutes lost the first
time and the errand the second; the boat could not be recalled, and every hail of her was
answered with a sentence about the lookout.

The scene: our frigate hove to off the Lizard; the Juno three cables off and the Cygnet five,
both bearing SW by W and lying to, neither spoken, so that the deck has a name for neither. The
orders are the captain's, at her prompt.
"""

from __future__ import annotations

from freesail.agents import director as D
from freesail.core import replay
from freesail.world import crews as K
from tests.test_crews import hove_to_world

SHIP = 'ship: a frigate "{}" of Britain at {}, bound for Falmouth, intent: bound for Falmouth'
BOTH = (
    "a frigate abeam to larboard bearing SW by W distant three cables; "
    "a frigate abeam to larboard bearing SW by W distant five cables"
)


def two_on_one_bearing():
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (
        SHIP.format("Juno", "49 29.85 N 5 30.4 W"),
        SHIP.format("Cygnet", "49 29.7 N 5 30.8 W"),
        'ship "Juno": order heave to for a watch',
        'ship "Cygnet": order heave to for a watch',
    ):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(125)
    seen = w.submit("what is in sight").text
    for cables in ("three", "five"):
        assert f"A frigate abeam to larboard, bearing SW by W, distant {cables} cables" in seen
    mate = next(p for p in w.people.all if "mate" in p.id)
    return w, mate


def _hull_id(w, name) -> str:
    return str(K.station_world(w, name)[1].id)


def _away(w, since: int) -> list[str]:
    return [e.text for e in w.log[since:] if e.kind == "boat.away"]


def test_514_words_that_are_two_sails_words_send_no_boat_and_name_both():
    """`send the boat to the frigate bearing SW by W`: refused, each frigate named as the
    lookout has her with her distance; the boat is at the booms and the mate aboard. And so for
    `the frigate` alone. She went to the nearer, and nothing said which."""
    w, mate = two_on_one_bearing()
    for words in ("the frigate bearing SW by W", "the frigate"):
        e = w.submit(f"send the boat to {words} with {mate.name}")
        assert e.kind == "order.rejected", e.text
        assert f"Two sails in sight answer to '{words.removeprefix('the ').lower()}': {BOTH}." in (
            e.text
        ), e.text
        assert "The boat is not sent; say which, her distance with her bearing" in e.text
        assert not w.dealings.boat.away and mate.aboard and mate.hull == w.players.id


def test_514_said_with_her_distance_the_boat_goes_to_that_one_and_her_line_says_where():
    """With the distance the lookout gives her, the boat goes to that frigate (commas or none,
    as the lookout says it), and the line of her going says her bearing and distance where the
    deck has no name for her. A ship named by her name is said by it, as before."""
    w0, mate = two_on_one_bearing()
    for words, name, cables in (
        ("the frigate bearing SW by W distant five cables", "Cygnet", "five"),
        ("the frigate bearing SW by W, distant three cables", "Juno", "three"),
        ("the frigate distant five cables", "Cygnet", "five"),
    ):
        w = replay.trial_copy(w0, raising=True)
        since = len(w.log)
        e = w.submit(f"send the boat to {words} with {mate.name}")
        assert e.kind != "order.rejected", e.text
        w.run(3)
        assert w.dealings.boat.to_hull == _hull_id(w, name), (words, w.dealings.boat.to_hull)
        line = f"The launch away for the frigate, bearing SW by W, distant {cables} cables, with"
        assert [t for t in _away(w, since) if t.startswith(line)], _away(w, since)
    w = replay.trial_copy(w0, raising=True)
    since = len(w.log)
    assert w.submit(f"send the boat to the Cygnet with {mate.name}").kind != "order.rejected"
    w.run(3)
    assert w.dealings.boat.to_hull == _hull_id(w, "Cygnet")
    assert [t for t in _away(w, since) if t.startswith("The launch away for the Cygnet with")]


def test_514_a_boat_pulling_for_a_ship_is_recalled_and_her_people_are_aboard_again():
    """The boat sent to the Juno with the mate, and `recall the boat` while she pulls for her:
    she turns back, he is aboard us again and was never aboard the Juno, and she is at the
    booms. A second recall says she is recalled already; with no boat away it is refused as it
    was. `recall the boat` was no order, and nothing turned her."""
    w, mate = two_on_one_bearing()
    juno = _hull_id(w, "Juno")
    none = w.submit("recall the boat")
    assert none.kind == "order.rejected" and "No boat of hers is away" in none.text, none.text
    assert w.submit(f"send the boat to the Juno with {mate.name}").kind != "order.rejected"
    w.run(120)
    assert mate.where == "boat" and mate.hull is None
    e = w.submit("recall the boat")
    assert e.kind == "boat.returning", e.text
    assert e.text.startswith("The launch recalled from her errand to the Juno: she pulls back")
    assert "pulling back to the ship" in w.readings.words("boat")
    # nobody is to be landed or fetched any more: the lists are the boat's record, and a save
    # made now holds them (player A's plant, which no test caught)
    boat = w.dealings.boat
    assert (boat.landing, boat.landing_of, boat.fetching, boat.fetching_of) == ((), (), (), ())
    again = w.submit("call the boat back")
    assert again.kind == "order.rejected" and "is recalled and is pulling back" in again.text
    since = len(w.log)
    for _ in range(60):
        if not w.dealings.boat.away:
            break
        assert str(mate.hull or "") != juno, "he was put aboard the Juno after the recall"
        w.run(30)
    assert not w.dealings.boat.away, "the boat never came home"
    assert mate.aboard and mate.hull == w.players.id
    kinds = [x.kind for x in w.log[since:]]
    assert "boat.alongside" in kinds and "boat.ashore" not in kinds, kinds
    assert w.readings.words("boat") == "the launch at the booms"


def test_514_alongside_the_other_ship_already_she_is_not_recalled_and_the_answer_says_so():
    w, mate = two_on_one_bearing()
    juno = _hull_id(w, "Juno")
    assert w.submit(f"send the boat to the Juno with {mate.name}").kind != "order.rejected"
    for _ in range(60):
        if str(mate.hull or "") == juno:
            break
        w.run(30)
    assert str(mate.hull or "") == juno, "he never came aboard the Juno"
    e = w.submit("recall the boat")
    assert e.kind == "order.rejected", e.text
    assert "The launch has been alongside the Juno and is pulling back to the ship" in e.text
    assert str(mate.hull or "") == juno


def test_514_a_hail_of_her_own_boat_is_answered_with_what_serves():
    """`hail the boat: ...`, `hail the launch`, `Hail boat`: at the booms, that she is not away;
    pulling for a ship, that `recall the boat` calls her back. A hail of the deck keeps the
    sentence about the lookout. Each was answered with that sentence, nine times in three
    minutes."""
    w, mate = two_on_one_bearing()
    here = w.submit("hail the boat: lie off")
    assert here.kind == "order.rejected", here.text
    assert "The launch is not away: there is nobody in her to hail." in here.text, here.text
    assert w.submit(f"send the boat to the Juno with {mate.name}").kind != "order.rejected"
    w.run(60)
    for words in ("hail the boat: come back", "hail the launch", "Hail boat"):
        e = w.submit(words)
        assert e.kind == "order.rejected", e.text
        assert (
            "The launch is not hailed by words here: 'recall the boat' calls her back from her "
            "errand to the Juno while she is pulling for her."
        ) in e.text, e.text
    deck = w.submit("hail the deck there")
    assert "A hail is the lookout's, from the masthead, unless it names a sail" in deck.text


def test_514_a_boat_gone_for_the_shore_is_said_where_she_is_and_is_not_recalled():
    """At anchor in Carrick Road with the boat sent ashore, `recall the boat` said "No boat of
    hers is away" while `the boat` said she was (player A's verdict on the stack). She is said
    where she is, and that she is not called back from it; she goes on."""
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD)
    assert w.submit("send the boat ashore").kind != "order.rejected"
    w.run(120)
    where = w.readings.words("boat")
    assert where.startswith("the launch away "), where
    e = w.submit("recall the boat")
    assert e.kind == "order.rejected", e.text
    assert (
        f"The {where[4:]}: she is not recalled from that, and comes back when it is done." in e.text
    ), e.text
    assert "No boat of hers is away" not in e.text
    assert w.dealings.boat.away and w.readings.words("boat") == where
