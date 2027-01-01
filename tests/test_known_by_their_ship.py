"""Things and people are known by their SHIP, and not by a post's name alone (package 151; carried
faults 507, 508, 309, 269, 411 and 164; the owner's two long games of 26 to 31 December 2026).

A post's id is the same in every ship: every frigate has a "captain" and a "surgeon". Wherever
the game asked "whose is this?" or "who is this?" by the post alone, one ship's man answered for
another's: our captain's sealed orders went out of the world with a consort whose voyage ended;
people our boat had brought off a sinking ship vanished from our deck when she went down; an
enemy captain was listed as keeping our letters; a boat sent for her own surgeon carried off
ours; and the director was refused the voice of a captain nobody held, "held by the player at
the prompt". The one question is `things._keeps`'s: his id AND his ship.

The scenes: our frigate hove to off the Lizard, and beside her a second frigate, the Lynx, or the
merchant brig Nancy, each with a hull and a company of her own. A ship's end is made by the
game's own functions (`Vessel.put_out`, her voyage over; `Water._founder`), in the test's hand
where no order of a player's ends another ship.
"""

from __future__ import annotations

import pytest

from freesail.agents import director as D
from freesail.core import replay
from freesail.world import crews as K
from freesail.world import things as TH
from freesail.world.water import WaterState
from tests import test_boat_command as T
from tests.test_crews import hove_to_world

LYNX = (
    'ship: a frigate "Lynx" of Britain at 49 30.2 N 5 30 W, bound for Falmouth, '
    "intent: bound for Falmouth"
)
LETTER = 'a letter from the admiral to the captain, on the cabin table, sealed: "{}"'
OURS = "aboard: " + LETTER.format("For Rochefort.")
HERS = "aboard the Lynx: " + LETTER.format("Ushant.")


def two_frigates():
    """Ours and the Lynx, each captain with a sealed letter of the admiral's in his keeping."""
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (LYNX, 'ship "Lynx": order heave to for a watch'):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(125)
    vessel, hull = K.station_world(w, "Lynx")
    assert w.people.captain.id == hull.people.captain.id == "captain"  # one post, two ships
    for words in (OURS, HERS):
        assert w.world_order(words).data.get("result") == "done", words
    for deck in (w.players, hull):
        with w.as_hull(deck):
            for order in ("go to the cabin", "take the letter", "come on deck"):
                assert w.submit(order).kind != "order.rejected", (deck.id, order)
            w.run(5)
    return w, vessel, hull


def _letter_of(w, answer) -> str:
    """The ship whose captain keeps the letter an order's answer was about."""
    assert answer.kind != "order.rejected", answer.text
    thing = next(t for t in TH.things_of(w) if t.id == answer.data.get("thing"))
    return str(thing.keeper_home)


def letters(w):
    return sorted((t.keeper, t.keeper_home) for t in TH.things_of(w) if t.is_letter)


def test_507_our_captains_letter_stays_when_another_ships_voyage_ends_and_hers_go():
    """Two frigates, a letter in each captain's keeping. The Lynx's voyage ends and her hull is
    given up: HER captain's letter goes with her, and OURS is in our captain's keeping still, by
    his own list and by the world's things. Ours went too: both captains are "captain"."""
    w, vessel, hull = two_frigates()
    assert letters(w) == [("captain", str(hull.id)), ("captain", str(w.players.id))]
    assert vessel.put_out()
    w.run(130)
    assert vessel.crew is None and str(hull.id) not in w.hulls
    assert letters(w) == [("captain", str(w.players.id))]
    mine = w.submit("the people").text
    assert "a sealed letter from the admiral to the captain in his keeping" in mine, mine
    assert _letter_of(w, w.submit("read the letter")) == str(w.players.id)


def test_309_another_ships_captain_is_not_said_to_keep_ours_nor_offered_it():
    """Each captain's list names the letter he keeps and no other; and aboard the Lynx `read the
    letter` is her captain's own, not refused as one of two and not ours. Her list had OUR letter
    in her captain's keeping; `read the letter` there was refused as ambiguous, naming both
    (carried faults 309 and 269)."""
    w, _vessel, hull = two_frigates()
    with w.as_hull(hull):
        hers = "\n".join(hull.people.describe())
        read = w.submit("read the letter")
    assert hers.count("letter from the admiral") == 1, hers  # one letter: her own
    assert _letter_of(w, read) == str(hull.id)
    ours = "\n".join(w.people.describe())
    assert ours.count("letter from the admiral") == 1, ours
    assert _letter_of(w, w.submit("read the letter")) == str(w.players.id)
    # a consort's captain is not offered what our captain keeps, nor told of it
    with w.as_hull(hull):
        theirs = w.submit("give the letter to the first lieutenant")
        w.run(5)
    assert letters(w).count(("captain", str(w.players.id))) == 1, (letters(w), theirs.text)


def _mate_aboard_us():
    w = T._made()
    hull = w.vessels.find("Nancy").crew
    mate = next(p for p in hull.people.all if p.role == "mate")
    order = f'ship "Nancy": order send the boat to the frigate with {mate.name}'
    assert w.world_order(order).data.get("result") == "done"
    T.until(w, lambda: mate.hull == w.players.id, "he never came aboard the frigate")
    return w, hull, mate


def test_508_people_brought_aboard_us_are_aboard_still_when_their_ship_founders():
    """The Nancy's mate brought aboard us by the boat; she founders (`Water._founder`, as the
    water beats the pumps). He is aboard us still: in the registry, in our list by her name,
    found by `where is`, and sent for by his name. Those who were in her are gone with her. He
    vanished from our deck with her whole company, wherever each man stood."""
    w, hull, mate = _mate_aboard_us()
    hers = [p for p in hull.people.all if p is not mate]
    with w.as_hull(hull):
        hull.water._founder(WaterState(), w.clock.tick)
    w.run(70)
    assert str(hull.id) not in w.hulls
    everyone = w.registry.persons()
    assert any(p is mate for p in everyone) and mate.hull == w.players.id
    assert not any(p is q for p in everyone for q in hers), "those in her went with her"
    where = w.submit(f"where is {mate.name}").text
    assert f"{mate.name}, mate of the Nancy, a visitor aboard" in where, where
    assert f"{mate.name}, mate of the Nancy, a visitor aboard:" in w.submit("the people").text
    sent = w.submit(f"send for {mate.name}")
    assert sent.kind != "order.rejected" and "Nobody aboard answers" not in sent.text, sent.text


def test_508_the_same_when_her_voyage_merely_ends():
    """The other road by which a ship leaves the world: her voyage over. One of hers who stands
    in our ship stays there."""
    w, hull, mate = _mate_aboard_us()
    assert w.vessels.find("Nancy").put_out()
    w.run(130)
    assert str(hull.id) not in w.hulls
    assert any(p is mate for p in w.registry.persons()) and mate.hull == w.players.id
    assert (
        f"{mate.name}, mate of the Nancy, a visitor aboard"
        in w.submit(f"where is {mate.name}").text
    )


@pytest.mark.parametrize("by_name", [False, True], ids=["by his post", "by his name"])
def test_411_her_boat_sent_for_the_surgeon_or_a_name_brings_hers_home_and_leaves_ours(by_name):
    """The Lynx's surgeon aboard us, where we have a surgeon of our own. Her captain's `send the
    boat to the frigate for the surgeon` brings HER surgeon home, and ours stays; and so by his
    name. The words were asked of our company first, and ours was carried off in her boat."""
    w, _vessel, hull = two_frigates()
    ours = w.people.find("the surgeon")
    hers = hull.people.find("the surgeon")
    assert ours is not None and hers is not None and ours is not hers and ours.id == hers.id
    go = f'ship "Lynx": order send the boat to the frigate with {hers.name}'
    assert w.world_order(go).data.get("result") == "done"
    T.until(w, lambda: hers.hull == w.players.id, "her surgeon never came aboard us")
    for _ in range(120):
        if not hull.dealings.boat.away:
            break
        w.run(30)
    assert not hull.dealings.boat.away, "her boat never came home"
    asked = hers.name if by_name else "the surgeon"
    back = f'ship "Lynx": order send the boat to the frigate for {asked}'
    assert w.world_order(back).data.get("result") == "done", asked
    for _ in range(120):
        if hers.hull == hull.id:
            break
        w.run(30)
    assert hers.hull == hull.id, f"asked for as {asked}, her surgeon never went home"
    assert ours.hull == w.players.id and ours.aboard, "ours was carried off"
    assert f"{ours.name}" in w.submit("the people").text


def test_164_the_director_speaks_as_another_ships_captain_whom_nobody_holds():
    """Nobody holds the Lynx's captain: the director's `say as <her captain>: ...` is carried
    out. He was "held by the player at the prompt", as every ship's captain was, and the
    director was refused his voice; our own captain is the player's still."""
    from freesail.world import orders as WO

    w, _vessel, hull = two_frigates()
    cap = hull.people.captain
    held = WO.held_stations_everywhere(w)
    assert [who for _st, person, who in held if person == cap.name] == [], held
    assert any(person == w.people.captain.name and "player" in who for _st, person, who in held)
    out = w.world_order(f"say as {cap.name}: More than two hundred remain aboard.", "the test")
    assert out.data.get("result") == "done", out.text
    refused = w.world_order(f"say as {w.people.captain.name}: I am the player.", "the test")
    assert refused.data.get("result") != "done" and "held by the player" in refused.text


def _read_back(w):
    """The game as a save's checkpoint holds it and gives it back (the checkpoint's own
    pickling, read and bound again)."""
    return replay.trial_copy(w, raising=True)


def test_a_save_of_before_the_mend_with_her_man_in_our_ship_keeps_him_when_she_ends():
    """A game saved with the Nancy's mate standing in our ship, and with no list of ships gone
    (a save of before the mend has none), read back: her voyage ends, and he is aboard us still
    and answers to his name and his ship's."""
    w, hull, mate = _mate_aboard_us()
    w.registry.__dict__.pop("lost_ships", None)
    c = _read_back(w)
    him = next(p for p in c.registry.persons() if p.name == mate.name)
    assert c.vessels.find("Nancy").put_out()
    c.run(130)
    assert str(hull.id) not in c.hulls
    assert any(p is him for p in c.registry.persons()) and him.hull == c.players.id
    where = c.submit(f"where is {mate.name}").text
    assert f"{mate.name}, mate of the Nancy, a visitor aboard" in where, where


def test_an_older_saves_letters_with_no_ship_written_on_them_stay_as_that_save_had_them():
    """A save of before a thing knew its keeper's ship: both letters are "the captain's" and no
    more. Read back, the Lynx's voyage ends: nothing is taken from our captain, and his list
    says what that save said before, both letters. What was already lost or already doubtful in
    an older save stays as it is; nothing more goes."""
    w, vessel, hull = two_frigates()
    for t in TH.things_of(w):
        t.keeper_home = ""
    c = _read_back(w)
    before = "\n".join(c.people.describe()).count("letter from the admiral")
    assert before == 2
    assert c.vessels.find("Lynx").put_out()
    c.run(130)
    assert str(hull.id) not in c.hulls
    assert len([t for t in TH.things_of(c) if t.is_letter and t.keeper == "captain"]) == 2
    assert "\n".join(c.people.describe()).count("letter from the admiral") == before


# ---------------------------------------------------------------------------
# the successor of 5793781f: what its two readers found
# ---------------------------------------------------------------------------

TWO_OF_OURS = (
    'aboard: a letter for Rochefort, on the cabin table, sealed: "R."',
    'aboard: a letter from the consul to the captain, in the hold: "C."',
)


def _two_letters_aboard_us():
    w = T._made()
    for words in TWO_OF_OURS:
        assert w.world_order(words).data.get("result") == "done", words
    on_deck = w.submit("read the letter").text
    assert "names two letters" in on_deck, on_deck
    return w, on_deck.split("): ", 1)[1]


def test_out_of_his_ship_in_her_boat_a_captain_still_knows_the_letters_left_in_her():
    """The first reader's must. Two letters of ours lie aboard, neither in the captain's hand.
    He goes down into the boat and says `read the letter`: he is told of the two, as on his own
    deck, and not that "there is no letter that you know of". The question "is it of this ship"
    was asked of the deck he stood on, which in a boat is the boat."""
    w, on_deck = _two_letters_aboard_us()
    went = w.submit("go to the boat")
    assert went.kind != "order.rejected", went.text
    said = w.submit("read the letter").text
    assert "there is no letter that you know of" not in said, said
    assert "names two letters" in said, said
    # the same two as on his own deck, each place now said with his ship, whose deck he is off
    assert "for Rochefort" in said and "from the consul" in said, said
    assert "'s cabin" in said and "'s hold" in said and "in the cabin" in on_deck, (said, on_deck)


def test_on_a_visit_to_another_ship_a_captain_still_knows_the_letters_left_in_his_own():
    """The same aboard the Nancy, gone there in his own boat."""
    from freesail.world import knowledge

    w, on_deck = _two_letters_aboard_us()
    assert w.submit("send the boat to the Nancy with the captain").kind != "order.rejected"
    nancy = str(w.vessels.find("Nancy").id)
    for _ in range(80):
        if str(knowledge.players_person(w).hull) == nancy:
            break
        w.run(60)
    assert str(knowledge.players_person(w).hull) == nancy, "he never came aboard the Nancy"
    said = w.submit("read the letter").text
    assert "there is no letter that you know of" not in said, said
    assert "names two letters" in said, said
    # the same two as on his own deck, each place now said with his ship, whose deck he is off
    assert "for Rochefort" in said and "from the consul" in said, said
    assert "'s cabin" in said and "'s hold" in said and "in the cabin" in on_deck, (said, on_deck)


def test_what_a_man_keeps_goes_with_him_when_he_changes_his_ship():
    """The first reader's should. Our surgeon, given our captain's letter, is made one of the
    Lynx's company (`Registry.rehome`, the road a prize master and a player taking command of
    another ship go by; in the test's hand): the letter is in HIS keeping still, by his new id
    and his new ship, and the Lynx's list says so. It was kept by nobody he could be found by,
    and he could not read, open or give it in his new ship."""
    w, _vessel, hull = two_frigates()
    sur = w.people.find("the surgeon")
    assert w.submit("send for the surgeon").kind != "order.rejected"
    w.run(70)
    given = w.submit("give the letter to the surgeon")
    assert given.kind != "order.rejected", given.text
    w.run(5)
    letter = next(t for t in TH.things_of(w) if t.is_letter and t.keeper_home == w.players.id)
    assert TH._keeps(letter, sur)
    w.registry.rehome(sur, str(hull.id))
    assert sur.home == hull.id and sur.id != "surgeon"  # told apart from her own surgeon
    assert TH._keeps(letter, sur) and (letter.keeper, letter.keeper_home) == (sur.id, hull.id)
    assert not TH._keeps(letter, hull.people.find("the surgeon"))
    assert "letter from the admiral" in hull.people.keeping_words(sur)


def test_a_man_taken_out_of_the_game_empties_his_own_hands_and_no_other_ships():
    """Held by no test in 5793781f (its second reader). The Lynx's captain is taken out of the
    game (`People.remove`, as a pilot put off is; in the test's hand): HIS letter is in nobody's
    keeping, and our captain's is in our captain's. By the post's id both were emptied."""
    w, _vessel, hull = two_frigates()
    hull.people.remove(hull.people.captain)
    kept = [(t.keeper, t.keeper_home) for t in TH.things_of(w) if t.is_letter]
    assert sorted(kept) == [("", ""), ("captain", str(w.players.id))], kept
    assert _letter_of(w, w.submit("read the letter")) == str(w.players.id)


def test_another_ships_letter_is_not_said_to_be_in_your_keeping_already():
    """Held by no test in 5793781f. Our captain keeps the one letter there is; aboard the Lynx
    her captain, who has none, says `take the letter`: he is not told that it "is in your
    keeping already", and it stays with our captain. By the post's id he was told so, of a
    letter in another ship's captain's hand."""
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (LYNX, 'ship "Lynx": order heave to for a watch', OURS):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(125)
    _vessel, hull = K.station_world(w, "Lynx")
    for order in ("go to the cabin", "take the letter", "come on deck"):
        assert w.submit(order).kind != "order.rejected", order
    w.run(5)
    assert letters(w) == [("captain", str(w.players.id))]
    with w.as_hull(hull):
        said = w.submit("take the letter")
        w.run(5)
    assert "is in your keeping already" not in said.text, said.text
    assert letters(w) == [("captain", str(w.players.id))]


def test_a_refusal_for_several_letters_names_this_ships_and_not_a_consorts():
    """Held by no test in 5793781f (carried fault 269). Two letters of ours lie aboard, in
    nobody's hand, and the Lynx's captain keeps one of hers: on our deck `read the letter` is
    refused naming TWO. It named every ship's: three."""
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (LYNX, 'ship "Lynx": order heave to for a watch', *TWO_OF_OURS, HERS):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(125)
    _vessel, hull = K.station_world(w, "Lynx")
    with w.as_hull(hull):
        for order in ("go to the cabin", "take the letter", "come on deck"):
            assert w.submit(order).kind != "order.rejected", order
        w.run(5)
    assert len([t for t in TH.things_of(w) if t.is_letter]) == 3
    said = w.submit("read the letter").text
    assert "names two letters" in said and "three" not in said, said


def test_the_doubt_of_a_thing_given_to_a_man_asks_which_ships_man():
    """The sixth asker (the second reader). The director's doubt of where a thing would go
    looked for its new keeper by his post's id and took the first of any ship. A letter lying
    ashore at Brest is to be the Lynx's surgeon's, who is ashore at Brest (he and it put there
    by the test's hand: no order lands a consort's man at a port sixty leagues off): no doubt,
    for it crosses no water. Taken for OUR surgeon, who is aboard, it "would cross between the ship
    and Brest"."""
    from freesail.world import orders as WO

    w, _vessel, hull = two_frigates()
    hers = hull.people.find("the surgeon")
    hers.aboard, hers.where, hers.port = False, "shore", "brest"
    letter = next(t for t in TH.things_of(w) if t.is_letter and t.keeper_home == hull.id)
    letter.keeper = letter.keeper_home = ""
    letter.place, letter.port, letter.ashore_at, letter.hull = "shore", "brest", "quay", None
    assert TH.place_of(w, letter)[:2] == ("shore", "brest")
    where = {"keeper": hers.id, "keeper_home": str(hers.home)}
    assert WO._doubt_thing_moved(w, letter, where) is None
    ours = {"keeper": "surgeon", "keeper_home": str(w.players.id)}
    assert "would cross between the ship and Brest" in (
        WO._doubt_thing_moved(w, letter, ours) or ""
    )


# ---------------------------------------------------------------------------
# the second successor: the list and the count are one list; a move is finished by the ship a
# man is IN; a place aboard is said with its ship
# ---------------------------------------------------------------------------

OUR_TWO = (
    'aboard: a letter for Rochefort, on the cabin table, sealed: "R."',
    'aboard: a letter from the consul to the captain, in the hold: "C."',
)
HER_TWO = (
    'aboard the Nancy: a letter for Lisbon, on the cabin table, sealed: "L."',
    'aboard the Nancy: a letter from the agent to the master, in the hold: "A."',
)
OURS_BY_NAME = ("for Rochefort", "from the consul")
HERS_BY_NAME = ("for Lisbon", "from the agent")


def _two_letters_in_each(first: str):
    """Two letters lying in each ship, in nobody's hand; `first` says whose were made first."""
    w = T._made()
    for words in (*OUR_TWO, *HER_TWO) if first == "ours" else (*HER_TWO, *OUR_TWO):
        assert w.world_order(words).data.get("result") == "done", words
    return w


def _named_in(text: str) -> tuple[list[str], list[str]]:
    return [n for n in OURS_BY_NAME if n in text], [n for n in HERS_BY_NAME if n in text]


@pytest.mark.parametrize("first", ["ours", "hers"])
def test_the_first_and_the_second_are_counted_in_the_list_he_was_shown(first):
    """The play reader's must on 5a1cf7c8. On our own deck `read the letter` names OUR two, "the
    first" and "the second"; and `the first letter`, `the second letter`, for read, open, take
    and give, are each the letter that list named so, whichever ship's letters were made first.
    The count ran over every ship's: with hers made first, "the first letter" was the Nancy's."""
    w = _two_letters_in_each(first)
    shown = w.submit("read the letter").text
    assert _named_in(shown) == (list(OURS_BY_NAME), []), shown
    order = sorted(OURS_BY_NAME, key=shown.index)  # as the list named them
    lt = w.people.find("the first lieutenant").name
    for nth, name in zip(("first", "second"), order, strict=True):
        for said_as in (
            f"read the {nth} letter",
            f"open the {nth} letter",
            f"take the {nth} letter",
            f"give the {nth} letter to {lt}",
        ):
            answer = w.submit(said_as).text
            ours, hers = _named_in(answer)
            assert ours == [name] and hers == [], (first, said_as, answer)


@pytest.mark.parametrize("first", ["ours", "hers"])
def test_in_his_boat_the_count_is_of_his_own_ships_list_still(first):
    w = _two_letters_in_each(first)
    assert w.submit("go to the boat").kind != "order.rejected"
    shown = w.submit("read the letter").text
    assert _named_in(shown) == (list(OURS_BY_NAME), []), shown
    order = sorted(OURS_BY_NAME, key=shown.index)
    for nth, name in zip(("first", "second"), order, strict=True):
        answer = w.submit(f"read the {nth} letter").text
        assert _named_in(answer) == ([name], []), (first, nth, answer)


def test_on_a_visit_the_list_says_whose_cabin_and_the_count_is_of_that_list():
    """Aboard the Nancy, our captain is told of his own two and of hers, each place said with
    its ship where it is not the deck he stands on (two letters lay "on the table in the cabin",
    in two cabins: the play reader's should); and `the first letter` is the first of THAT
    list."""
    from freesail.world import knowledge

    w = _two_letters_in_each("hers")
    assert w.submit("send the boat to the Nancy with the captain").kind != "order.rejected"
    nancy = str(w.vessels.find("Nancy").id)
    for _ in range(80):
        if str(knowledge.players_person(w).hull) == nancy:
            break
        w.run(60)
    assert str(knowledge.players_person(w).hull) == nancy
    shown = w.submit("read the letter").text
    named = sorted(OURS_BY_NAME + HERS_BY_NAME, key=lambda n: shown.find(n))
    assert all(n in shown for n in named), shown
    assert "on the table in the cabin" in shown, shown  # hers, where he stands
    assert "'s cabin" in shown and "'s hold" in shown, shown  # ours, said with our ship
    first = w.submit("read the first letter").text
    assert [n for n in OURS_BY_NAME + HERS_BY_NAME if n in first] == [named[0]], (shown, first)


@pytest.mark.parametrize("how", ["foundered", "her voyage over"])
def test_a_man_of_a_ship_that_is_gone_comes_when_he_is_sent_for(how):
    """The door's reader's must. The Nancy's mate aboard us and the Nancy gone. The captain, in
    his cabin, sends for him: he COMES, a minute on, and `where is` says so; sent for again he
    is "in the cabin already", not "sent for already". A move was finished by the list of his
    own ship's people, and she was gone: he was answered and never came, for good."""
    w, hull, mate = _mate_aboard_us()
    if how == "foundered":
        with w.as_hull(hull):
            hull.water._founder(WaterState(), w.clock.tick)
        w.run(70)
    else:
        assert w.vessels.find("Nancy").put_out()
        w.run(130)
    assert str(hull.id) not in w.hulls and mate.hull == w.players.id
    assert w.submit("go to the cabin").kind != "order.rejected"
    w.run(90)
    sent = w.submit(f"send for {mate.name}")
    assert sent.kind != "order.rejected", sent.text
    w.run(90)
    assert mate.where == "cabin" and mate.pending is None, (mate.where, mate.pending)
    assert "in the cabin" in w.submit(f"where is {mate.name}").text
    again = w.submit(f"send for {mate.name}").text
    assert "sent for already" not in again and "in the cabin already" in again, again
