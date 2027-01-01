"""A ship that draws beyond a boat's pull of her own people standing in another ship is told so
(package 151; carried fault 530, the owner's frigate cruise of 26 to 31 December 2026).

A frigate sent her boatswain and her gunner aboard a consort in distress, and later made sail for
a wreck with both still there; nothing told her captain. The word is the deck's, once, as she
passes a boat's pull, and again only if she has been within a pull of that ship since.

The scene: our frigate hove to off the Lizard and the Juno lying to three cables off; the
boatswain and the gunner go across in the launch by the captain's order, and we fill and make
sail.
"""

from __future__ import annotations

from freesail.agents import director as D
from tests.test_crews import hove_to_world

JUNO = (
    'ship: a frigate "Juno" of Britain at 49 29.85 N 5 30.4 W, bound for Falmouth, '
    "intent: bound for Falmouth"
)


def beside_the_juno():
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (JUNO, 'ship "Juno": order heave to for a watch'):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(125)
    return w


def sent_across(w, *people):
    names = " and ".join(p.name for p in people)
    sent = w.submit(f"send the boat to the Juno with {names}")
    assert sent.kind != "order.rejected", sent.text
    for _ in range(60):
        if all(p.hull not in (None, w.players.id) for p in people) and not w.dealings.boat.away:
            break
        w.run(30)
    assert all(p.hull not in (None, w.players.id) for p in people), "they never went"
    assert not w.dealings.boat.away


def _parted(w) -> list[str]:
    return [e.text for e in w.log if e.kind == "person.parted"]


def _make_sail(w) -> None:
    for order in ("fill away", "make all sail"):
        assert w.submit(order).kind != "order.rejected", order


def _till_told(w) -> list[str]:
    for _ in range(120):
        if _parted(w):
            break
        w.run(30)
    return _parted(w)


def test_530_drawing_away_from_a_ship_with_two_of_ours_aboard_the_deck_is_told_once():
    """The boatswain and the gunner aboard the Juno, the boat home, and we fill and make sail:
    as she passes a mile (lying to, the two drift near as far apart by themselves) the deck is
    told who is aboard the other ship still, and how far off she is; once, and not again in the
    hour after."""
    w = beside_the_juno()
    bos, gun = w.people.find("the boatswain"), w.people.find("the gunner")
    sent_across(w, bos, gun)
    _make_sail(w)
    said = _till_told(w)
    assert len(said) == 1, said
    assert said[0].startswith(
        f"{bos.name}, boatswain, and {gun.name}, gunner, are aboard the frigate still; she is "
    ), said[0]
    assert said[0].endswith("off now, beyond a boat's pull."), said[0]
    w.run(3600)
    assert len(_parted(w)) == 1, _parted(w)


def test_530_of_one_man_it_is_said_of_him_and_of_nobody_when_all_are_aboard():
    """One man across: "is aboard". And the same making sail with all her people in her says
    nothing: the word is of her own people in another ship, not of a ship left astern."""
    w = beside_the_juno()
    gun = w.people.find("the gunner")
    assert w.submit(f"send the boat to the Juno with {gun.name}").kind != "order.rejected"
    for _ in range(120):
        if gun.hull not in (None, w.players.id):
            break
        w.run(10)
    assert gun.hull not in (None, w.players.id), "he never went"
    w.run(60)  # aboard her a minute, and she within a pull of us: nothing is said yet
    assert _parted(w) == []
    _make_sail(w)
    said = _till_told(w)
    assert len(said) == 1 and said[0].startswith(f"{gun.name}, gunner, is aboard the frigate"), said
    alone = beside_the_juno()
    _make_sail(alone)
    alone.run(3600)
    assert _parted(alone) == []


def test_530_two_ships_wavering_about_a_mile_apart_are_told_once_and_again_only_after_nearing(
    monkeypatch,
):
    """The door's reader's should on f733cb42. The gunner aboard the Juno, and the distance
    between the two ships going a little over a mile and a little under, ten times: the word is
    said ONCE. She comes well within a pull (under half a mile) and parts again: it is said a
    second time. It was said at every crossing of the mile, thirty-one times in an hour. The
    distances are given by the test's hand to the people's own asking (no order makes two ships
    waver about a mile), and the asking is called as the minute's tick calls it."""
    from freesail import units
    from freesail.world import geo

    w = beside_the_juno()
    gun = w.people.find("the gunner")
    sent_across(w, gun)
    miles = iter([1.05, 0.95] * 10 + [0.4, 1.1, 0.95, 1.1])
    monkeypatch.setattr(
        geo, "bearing_and_distance", lambda a, b: (0.0, next(miles) * units.NAUTICAL_MILE)
    )
    w.people.__dict__.pop("_parted_told", None)
    said = []
    for _ in range(20):
        said += w.people._parted_from_her_own()
    assert len(said) == 1, [line[2] for line in said]
    for _ in range(4):
        said += w.people._parted_from_her_own()
    assert len(said) == 2, [line[2] for line in said]


def test_530_a_prisoner_in_her_and_a_man_in_our_prize_are_not_spoken_of(monkeypatch):
    """Who the word is NOT of (player A's plants, which no test caught). One of ours confined
    aboard the other ship is a prisoner there, whose parting is no news to his own deck; and a
    man sent into a prize of ours is meant to go where she goes. Each is made so by the test's
    hand on the state the game keeps (`Person.confined_to`; the one answer to "is she a
    prize"), and the distance given as in the test above; with the hand taken off, the same
    man at the same distance is spoken of."""
    from freesail import units
    from freesail.world import crews as K
    from freesail.world import geo, prizes

    w = beside_the_juno()
    gun = w.people.find("the gunner")
    sent_across(w, gun)
    vessel = K.station_world(w, "Juno")[0]
    monkeypatch.setattr(geo, "bearing_and_distance", lambda a, b: (0.0, 1.5 * units.NAUTICAL_MILE))

    def asked() -> list:
        w.people.__dict__.pop("_parted_told", None)
        return w.people._parted_from_her_own()

    assert len(asked()) == 1
    gun.confined_to = "gunroom"
    assert asked() == []
    gun.confined_to = ""
    with monkeypatch.context() as m:
        m.setattr(prizes, "is_prize", lambda v: v is vessel)
        assert asked() == []
    assert len(asked()) == 1
