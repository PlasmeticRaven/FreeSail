"""What two ships learn of each other's nation by a hail (carried fault 375).

Where two of the game's captains speak, each reads the other's nation in the answer. The answers
were cut out of the one line they are written in, at every quotation mark; "His Majesty's" and "on
the King's service" hold one, and a ship whose own answer held it learned nothing of the ship that
hailed her. And a cruiser of any nation answers "whither bound?" with "On the King's service",
which was read as a British ship's though she had said that she was French.

What a ship is is written here, and what the other learns is compared with it.
"""

from __future__ import annotations

import pytest

from freesail.world import hail as H
from tests.test_brains import far_only, put, world_at  # noqa: F401  (a fixture)
from tests.test_crews import hove_to_world

CRUISE = "cruise off the Lizard within 20 miles"
SHIPS = {
    "a King's sloop": ("brig-sloop", "britain", CRUISE),
    "a French sloop": ("brig-sloop", "france", CRUISE),
    "an American sloop": ("brig-sloop", "united-states", CRUISE),
    "a Danish sloop": ("brig-sloop", "denmark", CRUISE),
    "a British merchant": ("merchant brig", "britain", "bound for Falmouth"),
    "a French merchant": ("merchant brig", "france", "bound for Brest"),
    "an American merchant": ("merchant brig", "united-states", "bound for Falmouth"),
}


def sea():
    w = world_at(49.5, -5.5)
    w.submit("set plain sail")
    w.submit("heave to")
    return w


def ship(w, what: str, at: str, name: str):
    kind, nation, intent = SHIPS[what]
    goal = intent if intent.startswith("bound") else "cruising off the Lizard"
    return put(w, kind, nation, at, goal, intent, name=name)


def learned(a, b) -> str | None:
    """The nation a's captain has the other for, by the hail."""
    known = a.brain.recognised.get(b.id) or {}
    return known.get("nation") if known.get("how") == "the hail" else None


@pytest.mark.parametrize("hailer", SHIPS)
def test_each_of_two_captains_who_speak_learns_the_others_nation(far_only, hailer):  # noqa: F811
    """Every kind of ship by every other, the words of each as her book has them."""
    for hailed in SHIPS:
        w = sea()
        a = ship(w, hailer, "49 40 N 5 30 W", "Raven")
        b = ship(w, hailed, "49 40 N 5 29 W", "Betsey")
        a.brain.speak(b.id)
        assert learned(a, b) == b.nation, (hailer, hailed)
        assert learned(b, a) == a.nation, (hailer, hailed)
        enemies = {a.nation, b.nation} == {"britain", "france"}
        assert a.brain.recognised[b.id]["enemy"] is b.brain.recognised[a.id]["enemy"] is enemies


def test_a_kings_ship_spoken_at_sea_knows_who_spoke_her(far_only):  # noqa: F811
    """By orders alone: a sloop under another's orders closes her and speaks her within hail."""
    w = sea()
    a = ship(w, "a King's sloop", "49 34.6 N 5 30 W", "Active")
    b = ship(w, "a King's sloop", "49 34.6 N 5 27.4 W", "Racoon")
    e = w.world_order('ship "Active": under the orders of the Racoon')
    assert e.data.get("result") == "done", e.text
    for _ in range(40):
        w.run(60)
        if b.id in a.brain.spoken_ids:
            break
    assert learned(a, b) == "britain" and learned(b, a) == "britain"


@pytest.mark.parametrize(
    "what, name, enemy",
    [
        ("a French sloop", "The French national sloop Raven", True),
        ("an American sloop", "The United States sloop Raven", False),
        ("a Danish sloop", "His Danish Majesty's sloop Raven", False),
        ("a King's sloop", "His Majesty's sloop Raven", False),
    ],
)
def test_a_cruiser_hailed_is_taken_for_what_she_calls_herself(what, name, enemy):
    """Our own captain's hail, as a merchantman makes it: "On the King's service" at the end of a
    Frenchman's answer does not make her one of ours."""
    w = hove_to_world()
    e = w.world_order("captain: intent cruise off the Lizard within 10 miles")
    assert e.data.get("result") == "done", e.text
    v = ship(w, what, "49 30.2 N 5 30 W", "Raven")
    e = w.submit("hail the Raven: what ship is that, and whither bound?")
    assert name in e.text and "On the King's service." in e.text
    assert w.captain.recognised[v.id] == {"nation": v.nation, "how": "the hail", "enemy": enemy}


def test_on_the_kings_service_alone_is_one_of_ours():
    nations = hove_to_world().nations
    assert H.nation_in_words(nations, "On the King's service; that is my business.") == "britain"
    assert H.nation_in_words(nations, "A King's ship, from Plymouth.") == "britain"
    assert H.nation_in_words(nations, "Good day to you.") is None


def test_the_line_in_our_log_is_word_for_word_as_it_was():
    """The mend is in the reading: the exchange is written as before."""
    said = ("What ship is that?", "His Majesty's sloop Active.", "And you?", "The Betsey, sir.")
    assert H.exchange_words(said) == (
        "'What ship is that?' 'His Majesty's sloop Active.' 'And you?' 'The Betsey, sir.'"
    )
