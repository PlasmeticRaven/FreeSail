"""The director moves a person about the ship he stands in (package 151; carried fault 516, its
first step; the owner's two long games of 26 to 31 December 2026; standard case 5).

The director was refused `"Don Esteban Arteche" goes on deck` and a man sent to the cabin, and
no refusal named a road that works; rescues and prisoners were moved in words while the lists
said otherwise. `person: "<name>" goes on deck` and `... goes to the <place>` move one of a
ship's people, or a visitor aboard her, as one sent for goes: a minute on the way. The captain
goes by his own orders, and a person somebody holds by his holder's.

The scenes are `tests/test_known_by_their_ship.py`'s: our frigate hove to off the Lizard with
the frigate Lynx beside her, or with the Nancy's mate come aboard us by her boat.
"""

from __future__ import annotations

from tests.test_known_by_their_ship import _mate_aboard_us, two_frigates


def said(w, words):
    r = w.world_order(words, "the test")
    return r.data.get("result"), r.text


def test_516_one_of_ours_goes_to_the_cabin_a_minute_on_the_way_and_on_deck_again():
    w, _vessel, _hull = two_frigates()
    sur = w.people.find("the surgeon")
    assert sur.where == "gunroom"
    done, text = said(w, f'person: "{sur.name}" goes to the cabin')
    assert done == "done" and f"{sur.name} goes to the cabin; he is in the gunroom" in text, text
    again, why = said(w, f'person: "{sur.name}" goes on deck')
    assert again != "done" and f"{sur.name} is on his way already" in why, why
    w.run(30)
    assert sur.where == "gunroom", "he was there at once, and not a minute on the way"
    w.run(40)
    assert sur.where == "cabin"
    assert [e.text for e in w.log if e.kind == "person.came"][
        -1
    ] == f"{sur.name} came to the cabin."
    done, text = said(w, f'person: "{sur.name}" goes on deck')
    assert done == "done" and f"{sur.name} goes on deck" in text, text
    w.run(70)
    assert sur.where == "quarterdeck" and sur.hull == w.players.id
    there, why = said(w, f'person: "{sur.name}" goes on deck')
    assert there != "done" and "is on the quarterdeck already" in why, why


def test_516_a_visitor_aboard_us_goes_about_our_ship_and_her_man_about_his_own():
    """The Nancy's mate, a visitor aboard us, to our cabin: he is in our ship still, in her
    cabin. The Lynx's surgeon, in his own ship: he goes about HER, and the answer says so; he is
    not brought aboard us by it."""
    w, _hull, mate = _mate_aboard_us()
    done, text = said(w, f'person: "{mate.name}" goes to the cabin')
    assert done == "done", text
    w.run(70)
    assert mate.where == "cabin" and mate.hull == w.players.id
    w, _vessel, lynx = two_frigates()
    hers = lynx.people.find("the surgeon")
    done, text = said(w, f'person: "{hers.name}" to the cabin')
    assert done == "done" and f"aboard the Lynx: {hers.name} goes to the cabin" in text, text
    w.run(70)
    assert hers.where == "cabin" and hers.hull == lynx.id
    assert w.people.find("the surgeon").where == "gunroom", "ours went for hers"


def test_516_the_refusals_say_what_serves():
    w, _vessel, lynx = two_frigates()
    sur = w.people.find("the surgeon")
    for place in ("the moon", "the boat"):
        done, why = said(w, f'person: "{sur.name}" goes to {place}')
        assert done != "done", why
        assert "names no place aboard; the places are the quarterdeck, the deck, the cabin" in why
        assert "'goes ashore' and 'goes aboard the <ship> by the boat'" in why, why
    done, why = said(w, f'person: "{w.people.captain.name}" goes to the cabin')
    assert done != "done" and "held by the player at the prompt" in why, why
    hers = lynx.people.captain  # nobody holds him: he commands, and goes by his own orders
    done, why = said(w, f'person: "{hers.name}" goes to the gunroom')
    assert done != "done" and "commands her and goes by his own orders" in why, why
    done, why = said(w, 'person: "Mr Nobody" goes on deck')
    assert done != "done" and "Nobody named Mr Nobody is among the people of any ship" in why
    done, why = said(w, f'person: "{sur.name}" walks about')
    assert done != "done", why
    for words in ("goes on deck", "goes to the <place>", "'send for <him>'"):
        assert words in why, why
    assert sur.where == "gunroom" and sur.pending is None


def test_516_the_sick_the_man_at_a_task_and_the_prisoner_confined_are_not_moved():
    """Three who are not moved about her by the director's word, each refused in words that say
    why, and each where he was. The three states are put on the men by the test's hand (a
    sickness, a sight in working and a confinement are each a long scene of their own); the
    refusals are the order's."""
    w, _vessel, lynx = two_frigates()
    sur = w.people.find("the surgeon")
    purser = w.people.find("the purser")
    hers = lynx.people.find("the surgeon")
    sur.sick = True
    purser.occupied_until, purser.occupied_with = w.clock.tick + 3600, "accounts"
    hers.confined_to = "gunroom"
    for person, words in (
        (sur, "is sick in the sick berth; the surgeon has him"),
        (purser, "is at the accounts and will be free at"),
        (hers, "a prisoner confined is moved by the captain's word, and not otherwise"),
    ):
        was = person.where
        done, why = said(w, f'person: "{person.name}" goes to the cabin')
        assert done != "done" and words in why, (person.name, why)
        w.run(70)
        assert person.where == was and person.pending is None, person.name
