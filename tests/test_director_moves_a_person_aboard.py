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


# ---------------------------------------------------------------------------
# the successor of 32885671: the door's reader's two musts and its should
# ---------------------------------------------------------------------------


def _a_stand_in_at(hull, station: str):
    """A made-up model seated at a station of a ship, which stands by for the bell."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
    from freesail.agents.remote import make_station

    stand = reply("", call("stand_by", until="eight bells"))
    st = make_station(hull, station, SamplingPolicy.in_lockstep(600, "notable", "urgent"))
    h = Harness(hull, st, Fake([stand] * 60, when_done=stand), save=lambda w, r: None)
    h.model_name, h.door = "the stand-in", "runner"
    h.start()
    return h


def test_516_a_person_a_model_holds_in_another_ship_is_moved_by_no_form_of_the_directors():
    """The door's reader's must 1. A stand-in is seated as the Lynx's officer of the watch: the
    director's `goes to the hold` is refused for him, in the words `goes aboard ... by the boat`
    is refused in, and he is where he was. He was put in the hold, "done": the rule of reach
    looked his name up among OUR people alone. One check now, for the man, in every ship."""
    w, _vessel, lynx = two_frigates()
    _a_stand_in_at(lynx, "officer of the watch")
    w.run(5)
    him = lynx.stations.holder("officer of the watch")
    assert him is not None
    was = him.where
    for form in ("goes to the hold", "goes on deck", "goes aboard the Amazon by the boat"):
        done, why = said(w, f'person: "{him.name}" {form}')
        assert done != "done", (form, why)
        assert f"{him.name} holds the officer of the watch's station" in why, (form, why)
        assert "the director moves no held person" in why, (form, why)
    w.run(90)
    assert him.where == was and him.hull == lynx.id and him.pending is None


def test_516_two_men_of_one_name_in_two_ships_are_asked_about_and_told_apart_by_their_ship():
    """Two ships may each have a man of one name (the Lynx's surgeon is given our surgeon's name
    by the test's hand). By the bare name the director is asked which, each named with his ship,
    and nobody moves; `"<name> of the Lynx"` moves hers, and ours stays. The first found was
    taken."""
    w, _vessel, lynx = two_frigates()
    ours = w.people.find("the surgeon")
    hers = lynx.people.find("the surgeon")
    hers.name = ours.name
    done, why = said(w, f'person: "{ours.name}" goes to the cabin')
    assert done != "done", why
    assert f"2 men answer to '{ours.name}'" in why, why
    assert f"{ours.name} of the Amazon" in why and f"{ours.name} of the Lynx" in why, why
    w.run(90)
    assert ours.where == "gunroom" and hers.where == "gunroom"
    done, text = said(w, f'person: "{ours.name} of the Lynx" goes to the cabin')
    assert done == "done" and "aboard the Lynx:" in text, text
    w.run(90)
    assert hers.where == "cabin" and ours.where == "gunroom"


def test_516_a_man_of_a_ship_that_is_gone_is_moved_about_ours_by_the_director():
    """The door's reader's must 2, by the director's hand (the captain's `send for` is tried
    beneath, with the people's own tick): the Nancy's mate aboard us, the Nancy's voyage over.
    `person: "Mr Cannon" goes to the cabin`: he comes, and `where is` says so."""
    w, hull, mate = _mate_aboard_us()
    assert w.vessels.find("Nancy").put_out()
    w.run(130)
    assert str(hull.id) not in w.hulls
    done, text = said(w, f'person: "{mate.name}" goes to the cabin')
    assert done == "done", text
    w.run(90)
    assert mate.where == "cabin" and mate.pending is None
    assert "in the cabin" in w.submit(f"where is {mate.name}").text
    again, why = said(w, f'person: "{mate.name}" goes to the cabin')
    assert again != "done" and "in the cabin already" in why, why


def test_516_a_dead_man_goes_nowhere():
    """The door's reader's should. Our gunner dead (by the test's hand): the director's word for
    him is refused, and the log has nobody come to the cabin. He was "done: ... he is dead", and
    came there."""
    w, _vessel, _lynx = two_frigates()
    gun = w.people.find("the gunner")
    gun.dead = True
    done, why = said(w, f'person: "{gun.name}" goes to the cabin')
    assert done != "done" and "dead" in why and "he goes nowhere" in why, why
    since = len(w.log)
    w.run(90)
    assert not [e for e in w.log[since:] if e.kind == "person.came" and gun.name in e.text]
