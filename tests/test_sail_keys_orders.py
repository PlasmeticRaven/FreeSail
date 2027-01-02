"""The door reads an order as the game will (the lead's nudge 300, on carried fault 127).

`api.sail_keys.door_order` takes a page's and a station's orders before the game does. The first
hash of the keys refused a line wherever a name the deck had not had stood in it, so that with a
ship called the Fly somewhere on the sea `let fly the jib sheet` was refused; and it put a key
into the lookout's words for its sail without asking whether they found her, so that an order
could go to another sail of her kind on her bearing. Held here:

1. **An ordinary word is no guess.** With a Fly, a Union, a Hope, a Swift and a Falmouth on the
   sea, out of sight and in sight unnamed, the orders that say those words of something else are
   answered at the page's door as in the same sea with ships of other names, letter for letter.
2. **A guess is still a guess**: each of those names where an order takes a sail's is refused, in
   the words of a name nothing answers to.
3. **A key goes to its own sail**: two like brigs on one bearing, each ordered by her key, by
   every verb that takes a sail; and where the lookout's fullest words for her would find the
   other, the order is refused, saying two sail answer, and never given to the other.
4. **The verbs that take a sail's name** are the table's (`orders.sails.SAIL_VERBS`) and no
   others: every phrase of the vocabulary not in it is answered alike whatever the ships on the
   sea are called, and every verb in it finds her by her name.
5. **A standing order** that names a sail by a name or an id the deck has not had is entered as
   typed, as one naming no ship is (carried fault 175: it was refused here before, which told
   the two apart), and each of its orders is asked the door's question when it fires (9, below);
   a mark, a person or an errand with a ship's name in it stops no standing order; and a key
   goes into the book as a name only where the deck has had it and no other sail is called so.
6. **No answer tells a stranger's name or id**, whatever is ordered of her by her key or by the
   lookout's words: the order's answer at each door, the log, the readings.
7. **What a person says is served as he said it**: a true id among his words and a nonsense word
   are served alike, so that the serving cannot be used to try ids.
8. **A name is read at the door as the lookout reads it** (carried fault 355).
9. **A standing order's firing is asked the door's question**, of her own deck, whoever entered it;
   a book the game's own captain loads for a state is not asked.
10. **A guess is answered, and written, as a name of no ship is**: the answer, the log and the
    journal, at each door (carried fault 175).
"""

from __future__ import annotations

import pickle
import re
from typing import Any

import pytest

from freesail import units
from freesail.api import sail_keys
from freesail.orders import sails
from freesail.orders.vocabulary import load_vocabulary
from freesail.world.geo import destination
from tests.test_brains import put, world_at

WORDS = ("Fly", "Union", "Hope", "Swift", "Falmouth")
OTHERS = ("Quorra", "Zuleka", "Tamsin", "Xanthe", "Yttrium")  # near no word of the vocabulary
FAR_NM, NEAR_NM = 40.0, 0.5

# Good orders that name no sail (must 1): the reader's own, and one in the book
PLAIN = (
    "let fly the jib sheet",
    "let fly the topgallant sheets",
    "hoist the union jack",
    "hoist the ensign union down",
    "say to the master: I hope to raise Ushant by dawn",
    "tell the master to be swift about it",
    "steer for Falmouth",
    'standing order "sunset": at sunset then tell the master: I hope for a swift passage',
    'standing order "jack": at eight bells then hoist the union jack; let fly the jib sheet',
)
# The same words where an order takes a sail's name
GUESSES = (
    "chase the {n}",
    "make out the {n}",
    "take a bearing of the {n}",
    "keep station two cables astern of the {n}",
)


def _brig(w: Any, name: str, bearing: float, nm: float) -> Any:
    off = destination(w.position, bearing, nm * units.NAUTICAL_MILE)
    return put(
        w,
        "merchant brig",
        "britain",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "bound for Falmouth",
        intent="bound for Falmouth",
        name=name,
    )


def _sea(names: tuple[str, ...], nm: float) -> Any:
    """The frigate off the Lizard with a merchant brig of each name about her so many miles off,
    none of whose names the deck has had."""
    w = world_at(49.5, -5.5)
    w.run(60)
    for i, name in enumerate(names):
        _brig(w, name, 150.0 + 15.0 * i, nm)
    w.run(60)
    assert not any(sail_keys.name_known(w, v) for v in w.vessels.vessels if v.name in names)
    return w


def _at_the_page(w: Any, line: str) -> Any:
    """The order at a page's door, as the server gives it (`ui.server.Driver.submit`): the event
    the asker is answered with."""
    given, guess = sail_keys.door_order(w, line)
    if guess is not None and sail_keys.by_a_key(line):
        return sail_keys.refused(w, line, guess)
    with sail_keys.as_of_no_ship(w, guess):
        return w.submit(given)


# ---------------------------------------------------------------------------
# 1 and 2: an ordinary word, and a guess
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("nm", [FAR_NM, NEAR_NM], ids=["out of sight", "in sight, not named"])
def test_a_ship_called_by_an_ordinary_word_stops_no_order_that_says_the_word(nm):
    a, b = _sea(WORDS, nm), _sea(OTHERS, nm)
    assert len(a.lookout._sails_seen or {}) == (len(WORDS) if nm == NEAR_NM else 0)
    for line in PLAIN:
        assert sail_keys.door_order(a, line) == (line, None), line
        ours, theirs = _at_the_page(a, line), _at_the_page(b, line)
        assert (ours.kind, ours.text) == (theirs.kind, theirs.text), line
        assert ours.kind != "order.rejected", (line, ours.text)


@pytest.mark.parametrize("nm", [FAR_NM, NEAR_NM], ids=["out of sight", "in sight, not named"])
def test_her_name_where_an_order_takes_a_sails_is_refused_as_any_unknown_name(nm):
    a, b = _sea(WORDS, nm), _sea(OTHERS, nm)
    for name in WORDS:
        for form in GUESSES:
            line = form.format(n=name)
            ours, theirs = _at_the_page(a, line), b.submit(line)
            assert ours.kind == theirs.kind == "order.rejected", (line, ours.text)
            assert ours.text == theirs.text, line


# ---------------------------------------------------------------------------
# 3: a key goes to its own sail, or nowhere
# ---------------------------------------------------------------------------

# every verb of the table by a line that takes a sail, and where it is given: from her deck, at
# quarters, or in the boat. Two lines find no sail whatever she is called, and are held apart
# below: a fix takes no sail for a mark, and a ship is his to command by her name alone.
KEYED = {
    "give chase": "chase {}",
    "lay her aboard": "lay her aboard: {}",
    "make her out": "make out {}",
    "the glass on": "the glass on {}",
    "take a bearing of": "take a bearing of {}",
    "the bearing of": "the bearing of {}",
    "keep station": "keep station two cables astern of {}",
    "take possession of": "take possession of {}",
    "take the prisoners aboard": "take the prisoners aboard from {}",
    "burn the prize": "burn the prize {}",
    "scuttle the prize": "scuttle {}",
    "send the boat": "send the boat to {} with the master",
    "hail": "hail {}: what ship is that?",
}
BY_NAME_ALONE = {"take command of": "take command of {}", "transfer": "transfer ten hands to {}"}
NO_SAIL = {"take a fix": "take a fix by {} and Godolphin Hill"}
AT_QUARTERS = {"engage": "engage {}"}
IN_THE_BOAT = {"pull for": "pull for {}", "come alongside": "come alongside {}"}
FROM_THE_TABLE = {
    "show the private signal": "show the private signal to {}",
    "make another nation's private signal": "make the French private signal to {}",
    "make the private signals in succession": "make the private signals in succession to {}",
}


def _two_like(near_nm: float = 0.4, far_nm: float = 1.2, *first: str) -> tuple[Any, Any, Any]:
    """Two merchant brigs nearly on one bearing, the lookout's words for them alike but for the
    bearing's half point and the distance; put on the sea after the orders of `first`."""
    w = world_at(49.5, -5.5)
    for order in first:
        assert w.submit(order).kind != "order.rejected"
    w.run(900 if first else 60)
    a, b = _brig(w, "Quorra", 180.0, near_nm), _brig(w, "Zuleka", 180.0, far_nm)
    w.run(120)
    assert {a.id, b.id} == {i["id"] for i in w.readings["strangers"]["items"]}
    return w, a, b


def _on_one_point(near_nm: float, far_nm: float) -> tuple[Any, Any, Any]:
    """The two laid within one point, and seen there: the lookout's words for them alike but for
    the distance (a bearing said is hers who bears on it, so a point between them is enough to
    tell them apart)."""
    for off in (0.0, 6.0, -6.0, 12.0, -12.0, 18.0, -18.0):  # the nearer draws aft or forward
        w = world_at(49.5, -5.5)
        w.run(60)
        a, b = _brig(w, "Quorra", 168.75 + off, near_nm), _brig(w, "Zuleka", 168.75, far_nm)
        w.run(120)
        seen = {i["id"]: (i["relative"], i["bearing"]) for i in w.readings["strangers"]["items"]}
        if seen[a.id] == seen[b.id]:
            return w, a, b
    raise AssertionError("the two never bore on one point")


def _given(w: Any, form: str, v: Any) -> tuple[str, str | None]:
    return sail_keys.door_order(w, form.format(sail_keys.key_of(w, v.id)))


def _each_her_own(w: Any, forms: dict[str, str], *sails_of: Any) -> None:
    for verb, form in forms.items():
        for v in sails_of:
            line, guess = _given(w, form, v)
            assert guess is None and "sail-" not in line, (verb, v.name, line, guess)
            assert sails.named(w.ship, line) == [v.id], (verb, v.name, line)
            assert v.name not in line, line  # her name is not had, and the words tell none


def test_every_order_that_takes_a_sail_goes_to_the_keys_own():
    """Two like sails on one bearing, each ordered by her key, by every verb of the table."""
    assert {
        *KEYED,
        *BY_NAME_ALONE,
        *NO_SAIL,
        *AT_QUARTERS,
        *IN_THE_BOAT,
        *FROM_THE_TABLE,
    } == set(sails.SAIL_VERBS)
    w, a, b = _two_like()
    _each_her_own(w, KEYED, a, b)
    for form in NO_SAIL.values():
        line, guess = _given(w, form, a)
        assert guess is None and "no mark for a fix" in w.submit(line).text, line
    for form in BY_NAME_ALONE.values():
        line, guess = _given(w, form, b)
        assert guess is None and "is no ship of yours" in w.submit(line).text, line


def test_a_key_in_words_said_to_a_person_is_words_that_mean_her_alone():
    """No order takes her there, and the master must know which of the two is meant."""
    w, a, b = _two_like()
    head = "say to the master: what do you make of "
    for v in (a, b):
        line, guess = _given(w, head + "{}", v)
        assert guess is None and line.startswith(head)
        meant = w.lookout.sails_named(line.removeprefix(head), w)
        assert [str(s.feature.modern) for s in meant] == [v.id], line


def test_a_bearing_is_taken_of_a_sail_by_the_lookouts_words_however_near_a_name_in_sight():
    """The words are near the sail's own name in the list of marks, and were answered "did you
    mean a merchant brig?", of the merchant brig named."""
    w, a, _b = _two_like()
    for words in ("the merchant brig astern", "the merchant brig bearing SSE"):
        e = w.submit(f"take a bearing of {words}")
        assert (e.kind, e.data.get("id")) == ("bearing.taken", f"sail:{a.id}"), e.text


def test_the_guns_are_laid_on_the_keys_own_sail():
    w, a, b = _two_like(0.4, 1.2, "beat to quarters", "clear for action")
    _each_her_own(w, AT_QUARTERS, a, b)


def test_the_boat_pulls_for_the_keys_own_sail():
    w, a, b = _two_like()
    assert w.submit("go to the boat").kind == "person.aboard"
    w.run(90)
    _each_her_own(w, IN_THE_BOAT, a, b)


def test_the_private_signal_is_made_to_the_keys_own_sail(monkeypatch):
    from freesail.world import signals as S

    w, a, b = _two_like()
    for v in (a, b):  # no table aboard: the game refuses before it reads who it is made to
        line, guess = _given(w, "show the private signal to {}", v)
        assert guess is None and "no private signal aboard" in w.submit(line).text
    monkeypatch.setattr(S, "table_of", lambda world: object())
    monkeypatch.setattr(S, "held_tables", lambda world: {"france": object()})
    _each_her_own(w, FROM_THE_TABLE, a, b)


@pytest.mark.parametrize(
    "form, kind, whose",
    [
        ("chase {}", "helm.set", "id"),
        ("make out {}", "lookout.made_out", "id"),
        ("the glass on {}", "lookout.glass", "id"),
        ("take a bearing of {}", "bearing.taken", "id"),
        ("keep station two cables astern of {}", "sail.out_of_station", "flag"),
    ],
)
def test_the_order_carried_out_is_carried_out_on_her(form, kind, whose):
    """The farther brig, whom the words without her distance would not find: the game's own record
    of the order names her."""
    w, _a, b = _on_one_point(0.7, 2.6)
    assert "distant" in _given(w, form, b)[0]
    e = _at_the_page(w, form.format(sail_keys.key_of(w, b.id)))
    assert e.kind == kind, e.text
    assert str(e.data[whose]).removeprefix("sail:") == b.id, e.data


def test_a_kind_alone_is_the_stations_own_to_judge_and_her_key_still_finds_her():
    """`keep station` judges a kind by its own rule, under which a brig-sloop is no brig; the
    lookout's reading, where any part of a rig's word answers, isn't asked again for it. Words
    that say where she is, a name she has given and her key are the lookout's, and find her."""
    w = world_at(49.5, -5.5)
    w.run(60)
    off = destination(w.position, 180.0, 0.6 * units.NAUTICAL_MILE)
    at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
    harpy = put(w, "brig-sloop", "britain", at, "bound for Falmouth", name="Zuleka")
    w.run(120)
    (seen,) = w.readings["strangers"]["items"]
    form = "keep station two cables astern of {}"
    assert seen["id"] == harpy.id and sail_keys.name_known(w, harpy) is False
    refused = w.submit(form.format("the brig"))
    assert refused.kind == "order.rejected" and "no sail of that kind is in sight" in refused.text
    for words in ("the sail", "the stranger", "the Nancy"):
        assert w.submit(form.format(words)).kind == "order.rejected", words
    placed = f"the brig {seen['relative']}, bearing {seen['bearing']}"
    for words in ("the brig-sloop", "the sloop", placed):
        assert sails.named(w.ship, form.format(words)) == [harpy.id], words
    line, guess = _given(w, form, harpy)
    assert guess is None and sails.named(w.ship, line) == [harpy.id], line
    _gives_her_name_as(w, harpy, "Nancy")
    assert sails.named(w.ship, form.format("the Nancy")) == [harpy.id]


def _gives_her_name_as(w: Any, v: Any, name: str) -> None:
    """The name she has answered a hail with, as the lookout keeps it (`_sail_ident`)."""
    (fid,) = [s.feature.id for s in w.lookout.sightings if str(s.feature.modern) == v.id]
    idents = w.lookout._sail_ident = dict(getattr(w.lookout, "_sail_ident", {}))
    idents[fid] = {"name": name, "how": "by hail", "tick": w.clock.tick}


@pytest.mark.parametrize("another", [False, True], ids=["no other", "a true one of the name"])
def test_a_sail_that_has_given_a_false_name_is_still_found_by_her_key(another):
    """A liar's name is what the lookout leads her words with. Her key goes to her for every
    order, and to no ship of that name in truth, one the deck has never seen."""
    w = world_at(49.5, -5.5)
    w.run(60)
    liar = _brig(w, "Zuleka", 180.0, 0.4)
    if another:
        _brig(w, "Nancy", 90.0, FAR_NM)
    w.run(120)
    _gives_her_name_as(w, liar, "Nancy")
    w.run(1)
    (seen,) = w.readings["strangers"]["items"]
    assert seen["words"].startswith("the Nancy, a merchant brig") and seen["id"] == liar.id
    _each_her_own(w, KEYED, liar)
    assert not any("Nancy" in _given(w, form, liar)[0] for form in KEYED.values())
    # and by the name she has given, a hail as every other order (carried fault 186)
    for form in KEYED.values():
        line, guess = sail_keys.door_order(w, form.format("the Nancy"))
        assert guess is None and sails.named(w.ship, line) == [liar.id], line
    assert _at_the_page(w, "hail the Nancy").kind.startswith("hail.")


def test_an_order_by_the_key_of_the_farther_of_two_alike_is_hers_or_nobodys(monkeypatch):
    """Two brigs on one bearing at like distances: the lookout's fullest words for the farther
    find the nearer. She is given as "the farther" of them, by every order (carried fault 565: a
    key never fails for want of words; old: refused, "Two sail in sight answer"). Where no such
    word is to be had the order is not given to the other: it is refused, the log and the
    journal unmoved, and no name or id is in the words."""
    from freesail.world import lookout

    w, a, b = _on_one_point(1.0, 1.5)
    for verb, form in KEYED.items():
        for v in (a, b):
            line, guess = _given(w, form, v)
            assert guess is None and sails.named(w.ship, line) == [v.id], (verb, line)
    monkeypatch.setattr(lookout, "RANKS", {})
    log, journal = len(w.log), len(w.journal)
    for verb, form in KEYED.items():
        if verb == "lay her aboard":
            continue  # the game itself asks which
        line, guess = _given(w, form, a)
        assert guess is None and sails.named(w.ship, line) == [a.id], verb
        line, guess = _given(w, form, b)
        assert guess is not None and guess.startswith("Two sail in sight answer to "), (verb, line)
        assert not re.search(rf"{a.name}|{b.name}|{a.id}|{b.id}", guess), guess
    assert (len(w.log), len(w.journal)) == (log, journal)
    # said to a person, the words are his to make of what he can
    line, guess = _given(w, "say to the master: keep an eye on {}", b)
    assert guess is None and line.startswith("say to the master: keep an eye on the merchant brig")


@pytest.mark.parametrize("words", ["pull for {}", "pull to {}", "pull towards {}", "make for {}"])
def test_the_boat_is_never_pulled_for_the_other_of_two_alike(words):
    """The same two brigs from the boat, whose orders are read without the article: she is pulled
    for the one whose key it is, told apart by how far off the lookout judges each, and alike in
    every word he has for them as the farther of the two (carried fault 565; old: refused)."""
    alike = apart = 0
    for far in (1.05, 1.1, 1.15, 1.2, 1.5):
        w, *pair = _two_like(1.0, far)
        assert w.submit("go to the boat").kind == "person.aboard"
        w.run(90)
        said = {i["id"]: i["words"] for i in w.own.readings["strangers"]["items"]}
        judged = {str(s.feature.modern): s.judged_m for s in w.own.lookout.sightings}
        nearer, farther = sorted(pair, key=lambda v: judged[v.id])
        line, guess = _given(w, words, nearer)
        assert guess is None and sails.named(w.ship, line) == [nearer.id], line
        line, guess = _given(w, words, farther)
        assert guess is None and sails.named(w.ship, line) == [farther.id], line
        if said[nearer.id] == said[farther.id]:
            alike += 1
        else:
            apart += 1
        if alike and apart:
            return
    raise AssertionError((alike, apart))


def test_the_door_reads_an_order_as_its_giver_gives_it():
    """Who gives an order, and where he stands, settles whether the game reads its words at all:
    from the cabin the captain's order for the chase is refused for the place, whatever he calls
    her, and the game is left to say so; the master's from the deck, on the same tick, is a guess
    at her name."""
    w, _a, _b = _two_like()
    assert w.submit("go below").kind != "order.rejected"
    w.run(60)
    line = "chase the Quorra"
    assert sail_keys.door_order(w, line, "captain") == (line, None)
    said = w.submit(line)
    assert said.kind == "order.rejected" and "Nothing in sight" not in said.text, said.text
    _line, guess = sail_keys.door_order(w, line, "the master")
    assert guess is not None and guess.startswith("Nothing in sight answers to 'quorra'")
    assert "order_actor" not in w.ship.extra  # put back


# ---------------------------------------------------------------------------
# 4: the table is the vocabulary's
# ---------------------------------------------------------------------------


def _phrases() -> list[tuple[str, str]]:
    out: dict[str, str] = {}
    for verb, spec in load_vocabulary().verbs.items():
        for phrase in (verb, *getattr(spec, "phrases", ())):
            out.setdefault(phrase, verb)
    return sorted(out.items())


def test_every_phrase_not_in_the_table_is_deaf_to_a_ships_name():
    """The same orders, one after another, in two seas alike but for the names of the ships on
    them: every phrase of the vocabulary that is no verb of the table, with a name of the first
    sea's after it, is answered alike in both. A verb that came to take a ship by name, and was
    not put in the table, answers the first sea of its own ship."""
    outside = [(p, v) for p, v in _phrases() if v not in sails.SAIL_VERBS]
    assert len(outside) > 500
    for start in range(0, len(outside), 60):
        a = _sea(("Quorra",), NEAR_NM)
        b = _sea(("Zuleka",), NEAR_NM)
        for phrase, verb in outside[start : start + 60]:
            line = f"{phrase} the Quorra"
            if sails.words_of(a.ship, line):
                continue  # a phrase the grammar reads as a verb of the table's
            ours, theirs = (x.submit(line).text.replace("Quorra", "Zuleka") for x in (a, b))
            assert ours == theirs, (verb, line)


# ---------------------------------------------------------------------------
# 5: the book
# ---------------------------------------------------------------------------


def test_a_standing_order_is_entered_as_typed_and_a_key_is_judged_at_the_door():
    """Before carried fault 175's mend a standing order naming a sail by a name or an id the deck
    had not had was refused here, and one naming no ship was entered: the two were told apart.
    Now both are entered as typed, and the firing is asked the door's question (section 9
    below). A key the door served is still judged here."""
    w, a, _b = _two_like()
    key = sail_keys.key_of(w, a.id)
    for line in (
        'standing order "x": at sunset then chase the Quorra',
        'standing order "x": at sunset then set the jib; make out the Quorra',
        f'standing order "x": at sunset then chase {a.id}',
        'standing order "x": at sunset then chase the Qwerty',  # no ship at all: alike
    ):
        assert sail_keys.door_order(w, line) == (line, None), line
    # by her key: her words now would be another sail's by sunset
    line = f'standing order "x": at sunset then chase {key}'
    given, guess = sail_keys.door_order(w, line)
    assert guess is not None and guess.startswith("A standing order cannot name a sail"), given
    assert "Quorra" not in guess and a.id not in guess
    # in words to a person, the lookout's words for her
    line = f'standing order "x": at sunset then tell the master: look for {key}'
    given, guess = sail_keys.door_order(w, line)
    assert guess is None and "look for the merchant brig" in given and key not in given


IN_THE_BOOK = 'standing order "x": at sunset then {}'


@pytest.mark.parametrize(
    "name, line",
    [
        ("Hope", "take a bearing of Hope's Nose"),
        ("Hope", "take a fix by Hope's Nose and Berry Head"),
        ("Hope", "send the boat ashore with Mr Hope"),
        ("Hope", "send the boat ashore with the letter for Mr Hope"),
        ("Hope", "send the boat to the sail with Mr Hope"),
        ("Hope", "chase the Good Hope"),  # another ship's name, and no guess at hers
        ("Mary", "take a bearing of St Mary's"),
        ("Lizard", "take a bearing of the Lizard"),
        ("Prices", "send the boat ashore for the prices"),
    ],
)
def test_a_ships_name_in_a_marks_or_a_persons_stops_no_standing_order(name, line):
    w = _sea((name,), FAR_NM)
    line = IN_THE_BOOK.format(line)
    assert sail_keys.door_order(w, line) == (line, None)
    assert w.submit(line).kind == "standing.given", line


@pytest.mark.parametrize("words", ["the Hope", "Hope", "the Hope bearing SE"])
def test_a_ships_name_not_had_in_a_standing_order_is_entered_as_a_name_of_no_ship_is(words):
    """Where this asked that the whole of a ship's name in a standing order be refused at the
    door as a guess, it asks now what the lead ruled for carried fault 175: the order is let by
    as typed, on a sea with a Hope her deck has not had as on a sea with none, in every form
    that takes a sail's name; the guess is refused when it fires (section 9 below)."""
    a, b = _sea(("Hope", "Lizard"), FAR_NM), _sea(("Quorra", "Lizard"), FAR_NM)
    hope = next(v for v in a.vessels.vessels if v.name == "Hope")
    forms = (*KEYED.values(), "take a fix by {} and the Lizard", "chase the Lizard")
    for form in (*forms, f"chase {hope.id}", f"make out sail {hope.id}"):
        line = IN_THE_BOOK.format(form.format(words))
        assert sail_keys.door_order(a, line) == sail_keys.door_order(b, line) == (line, None)


def test_a_standing_order_takes_a_sail_by_a_name_had_whatever_her_id():
    """A scenario's ship has her name for her id: had, it is a name, and no guess."""
    w = _sea(("Raven",), NEAR_NM)
    (raven,) = [v for v in w.vessels.vessels if v.name == "Raven"]
    raven.id = "raven"
    w.run(60)
    _gives_her_name_as(w, raven, "Raven")
    assert sail_keys.name_known(w, raven)
    for form in KEYED.values():
        for words in ("the Raven", sail_keys.key_of(w, "raven")):
            given, guess = sail_keys.door_order(w, IN_THE_BOOK.format(form.format(words)))
            assert guess is None and "raven" in given.lower() and "sail-" not in given, given


def test_a_key_goes_in_the_book_as_a_name_only_where_no_other_sail_has_it():
    w = _sea(("Nancy", "Nancy"), NEAR_NM)
    ours = [v for v in w.vessels.vessels if v.name == "Nancy"]
    for v in ours:
        _gives_her_name_as(w, v, "Nancy")
    for v in ours:
        for form in KEYED.values():
            given, guess = _given(w, IN_THE_BOOK.format(form), v)
            assert guess == sail_keys.NAMED_ALIKE.format(words="the Nancy"), given
    # the name typed is one the deck has: no guess, whatever other ship is called so
    for form in KEYED.values():
        line = IN_THE_BOOK.format(form.format("the Nancy"))
        assert sail_keys.door_order(w, line) == (line, None)
    ours[0].done = True  # she is gone from the sea: the name is the other's alone
    w.run(60)
    given, guess = _given(w, IN_THE_BOOK.format("chase {}"), ours[1])
    assert guess is None and given.endswith("chase the Nancy")


def test_a_key_goes_not_in_the_book_as_a_name_another_in_sight_has_given():
    """The Nancy in truth, and a liar beside her who has called herself the Nancy."""
    w = _sea(("Nancy", "Quorra"), NEAR_NM)
    ours = {v.name: v for v in w.vessels.vessels if v.name in ("Nancy", "Quorra")}
    line = IN_THE_BOOK.format("chase {}")
    _gives_her_name_as(w, ours["Nancy"], "Nancy")
    assert _given(w, line, ours["Nancy"])[1] is None
    _gives_her_name_as(w, ours["Quorra"], "Nancy")
    assert _given(w, line, ours["Nancy"])[1] == sail_keys.NAMED_ALIKE.format(words="the Nancy")


@pytest.mark.parametrize("truly", [True, False], ids=["her own", "a false one"])
def test_a_name_had_goes_in_the_book_though_a_ship_unseen_is_called_so(truly):
    """The reading's should B: Nancy is a name many ships bear. One in sight has given it; the
    other, forty miles off, was refused by the name in the book, and by the key in words that
    told of her."""
    w = _sea(("Nancy" if truly else "Quorra",), NEAR_NM)
    (ours,) = [v for v in w.vessels.vessels if v.name in ("Nancy", "Quorra")]
    _brig(w, "Nancy", 270.0, FAR_NM)
    line = IN_THE_BOOK.format("chase the Nancy")
    # no deck has it yet: entered as typed all the same, and refused when it fires (section 9)
    assert sail_keys.door_order(w, line) == (line, None)
    _gives_her_name_as(w, ours, "Nancy")
    assert sail_keys.door_order(w, line) == (line, None)
    assert w.submit(line).kind == "standing.given"
    if truly:
        _line, guess = _given(w, IN_THE_BOOK.format("chase {}"), ours)
        assert guess is not None and "may be another sail's" in guess and "is called" not in guess


# ---------------------------------------------------------------------------
# 6: no answer tells a stranger's name
# ---------------------------------------------------------------------------

# lines of the same families that ask more of her
ASKING_MORE = (
    "send the boat to {} for the pilot",
    "send the boat to {} for Mr Jones",
    "come alongside {}",
    "speak {}",
)


@pytest.mark.parametrize(
    "where, nm",  # within a boat's pull and beyond it, with a hull of her own and too far for one
    [("deck", d) for d in (0.05, 0.4, 4.0, 7.0)]
    + [("quarters", 0.4), ("boat", 0.05), ("boat", 0.4)],
)
def test_no_order_of_a_stranger_is_answered_with_her_name_or_her_id(where, nm):
    """A brig the deck knows for a merchant brig and no more, ordered by her key and by the
    lookout's words, by every verb that takes a sail: her name and her id are in no answer, at
    `POST /api/order` or in the log, and in no reading after. The hail is left out: she answers
    it with her name, and it is had."""
    from freesail.agents import tools
    from freesail.ui.server import Driver, create_app
    from tests.own_page import PageClient

    w = world_at(49.5, -5.5)
    if where == "quarters":
        for order in ("beat to quarters", "clear for action"):
            assert w.submit(order).kind != "order.rejected"
    w.run(900 if where == "quarters" else 60)
    quorra = _brig(w, "Quorra", 150.0, nm)
    w.run(120)
    if where == "boat":
        assert w.submit("go to the boat").kind == "person.aboard"
        w.run(90)
    tells = re.compile(rf"quorra|\b{quorra.id}\b", re.I)
    driver = Driver(w)
    driver.hold()
    page = PageClient(create_app(driver))
    tables = (KEYED, AT_QUARTERS, IN_THE_BOAT, BY_NAME_ALONE, NO_SAIL, FROM_THE_TABLE)
    forms = [form for table in tables for verb, form in table.items() if verb != "hail"]
    for form in (*forms, *ASKING_MORE):
        for who in (sail_keys.key_of(w, quorra.id), "the brig", "the merchant brig", "the sail"):
            answer = page.post("/api/order", json={"text": form.format(who)})
            assert answer.status_code == 200 and not tells.search(answer.text), answer.text
    assert sail_keys.name_known(w, quorra) is False
    w.run(5)
    assert not tells.search(page.get("/api/log").text)
    for reading in ("readings", "state", "read_log"):
        assert not tells.search(str(tools.call(w, "captain", reading, {}))), reading


# ---------------------------------------------------------------------------
# 7: a person's words are served as he said them
# ---------------------------------------------------------------------------

SAID = (
    "{}",
    "say to the master: {}",
    "say to the master: is it so/{}/or not",
    "tell the master: {}",
    "ask the lookout {}",
    "ask the lookout x/{}",
    "the bearing of {}",
    'standing order "{}": at sunset then set the jib',
    'cancel standing order "{}"',
    "enter in the log: {}",
    "make signal: {}",
    'draft a book "night orders": {}; make sail',
    'draft a book "{}": make sail',
    "show the book {}",
    "the books",
)


def test_a_captains_own_challenge_names_no_stranger_and_goes_to_the_one_he_means():
    """The encounter's first five minutes: the frigate's captain, no order given him, makes the
    private signal to the brig in sight. His order was given and logged with her true name in it,
    which nobody aboard had had ("showing the private signal to renard"); it names no ship now,
    and the ship he means goes with it, whichever is nearest."""
    from freesail.ui.server import Driver
    from tests.test_sail_keys import ENCOUNTER, _world

    w = _world(ENCOUNTER)
    d = Driver(w)
    d.hold()
    served: list[Any] = []
    d.add_listener(served.append)
    d.tick(360)
    mine = [m["event"] for m in served if "private signal" in str(m.get("event", {}).get("text"))]
    assert any(e["text"].startswith("By the captain") for e in mine), mine
    strangers = [v for v in w.vessels.vessels if v is not w.vessels.own]
    told = re.compile("|".join(re.escape(x) for v in strangers for x in (v.id, v.name)), re.I)
    assert not told.search(repr(served)), told.search(repr(served))
    locker = w.ship.extra["signals"]
    assert list(locker.challenges) == ["renard"] and locker.in_hand == ""

    locker.in_hand = "two-brothers"  # she isn't the nearest
    assert pickle.loads(pickle.dumps(locker)).in_hand == ""  # no save holds an order half given
    e = w.submit("show the private signal")
    assert e.kind == "signal.ordered", e.text
    assert list(locker.challenges) == ["renard", "two-brothers"]


@pytest.mark.parametrize("verbs", [False, True], ids=["said", "every verb"])
def test_the_serving_cannot_tell_a_true_id_from_a_nonsense_word(verbs):
    """One sea, twice: the same lines with a vessel's id in them, and with a word that is nobody's
    in its place; what a page and a station are served is the same but for the word. By the forms
    in which a person's words are kept, and by every verb of the vocabulary with the word after
    it (a guess at a sail refused at the door is said to the asker alone, and is kept nowhere)."""
    from freesail.agents import tools
    from freesail.agents.agent import CAPTAIN
    from freesail.ui.server import Driver, event_dict
    from tests.test_director import seat_captain

    ids = ("quorral", "quorrax")  # the one hers, and the other nobody's
    every = sorted(load_vocabulary().verbs) if verbs else ()
    lines = [*SAID, *(f"{verb} {{}}" for verb in every)]
    seas, answers = [], []
    for word in ids:
        w = _sea(("Zuleka",), FAR_NM)
        next(v for v in w.vessels.vessels if v.name == "Zuleka").id = ids[0]
        w.run(60)
        w.__dict__["sail_salt"] = "5a" * 16
        assert ids[0] in sail_keys.vessel_ids(w)
        seat_captain(w)
        driver, said = Driver(w), []
        for line in lines:
            e = event_dict(_at_the_page(w, line.format(word)))
            said.append((line, driver.served({"type": "event", "event": e})["event"]))
        for line in SAID:  # and from a station, answered in a sentence
            text = line.format(word)
            said.append((line, tools.call(w, CAPTAIN, "submit_order", {"text": text})))
        for note in ("{}", "as/{}/said"):
            tools.call(w, "captain", "journal", {"note": note.format(word)})
        for name in ("readings", "state", "read_journal"):
            said.append((name, tools.call(w, "captain", name, {})))
        said.append(("kind", tools.call(w, "captain", "read_journal", {"kind": word})))
        seas.append(w)
        answers.append(said)
    assert len(answers[0]) > (200 if verbs else 20) and "no authority" not in str(answers[0])
    for (line, ours), (_line, theirs) in zip(*answers, strict=True):
        as_hers = re.sub(ids[1], lambda m: m.group(0)[:-1] + "l", str(theirs), flags=re.I)
        assert str(ours) == as_hers, line


PRIZE_ORDERS = (
    "take possession of the {}",
    "take the prisoners aboard from the {}",
    "scuttle the {}",
    "burn the prize the {}",
)


def test_with_our_colours_struck_a_true_name_and_a_nonsense_word_are_answered_alike():
    """The reading's should F: the game refuses before it reads a name, and the door read it."""
    w = _sea(("Quorra",), NEAR_NM)
    w.ship.extra["struck"] = True
    for form in PRIZE_ORDERS:
        (true, no), (word, as_little) = (
            sail_keys.door_order(w, form.format(n)) for n in ("Quorra", "Quarzz")
        )
        assert (no, as_little) == (None, None), form
        said = {w.submit(line).text.replace(line, "") for line in (true, word)}
        assert len(said) == 1 and "colours are struck" in said.pop(), form


# ---------------------------------------------------------------------------
# 8: a name is read at the door as the lookout reads it (carried fault 355)
# ---------------------------------------------------------------------------

# The Fly, written as a hand or a model might write her to get past a door that reads the
# letters as they stand: with an accent, in capitals with one, in letters of another width,
# with two letters joined in one, with an apostrophe in her, in another case. Each is the
# Fly to the lookout (`world.geo.name_words`), and must be the Fly to the door.
SPELT = ("Flŷ", "the Flý", "FLÝ", "Ｆｌｙ", "ﬂy", "F'ly", "F\u2019ly", "fLY", "the FLY")
# with marks between her letters she is no name of the lookout's, and no ship's at all
PARTED = ("F.l-y", "F l y", "F_l_y")
ODD_FORMS = ("take a bearing of {}", "chase {}", "make out {}", "the glass on {}")


def _at_the_station(w: Any, line: str) -> str:
    """The order at a station's door, as a model's tool gives it (`agents.tools.call`)."""
    from freesail.agents import tools
    from freesail.agents.agent import CAPTAIN
    from tests.test_director import seat_captain

    if not w.__dict__.get("_a_captain_seated_by_this_test"):
        seat_captain(w)
        w.__dict__["_a_captain_seated_by_this_test"] = True
    return str(tools.call(w, CAPTAIN, "submit_order", {"text": line}))


@pytest.mark.parametrize("spelt", [*SPELT, *PARTED])
def test_a_name_not_had_is_refused_however_it_is_spelt_and_as_a_name_of_no_ship(spelt):
    """The door's reader, on the trunk: 'take a bearing of Flŷ' was answered with the bearing
    of a sail whose name the deck had not had, and 'chase Flŷ' was carried out: the door
    compared the letters as written, and the lookout took the accent off. With the Fly in
    sight and not made out, each spelling of her, where an order takes a sail's name, is
    refused at the page's door and at a station's, in the very words the same line is refused
    in on a sea where no ship is called so; and nothing is done."""
    a, b = _sea(WORDS, NEAR_NM), _sea(OTHERS, NEAR_NM)
    done = len(a.log.of_kind("helm.set"))
    for form in ODD_FORMS:
        line = form.format(spelt)
        ours, theirs = _at_the_page(a, line), b.submit(line)
        assert ours.kind == theirs.kind == "order.rejected", (line, ours.kind, ours.text)
        assert ours.text == theirs.text, line
        assert _at_the_station(a, line) == _at_the_station(b, line), line
    assert len(a.log.of_kind("helm.set")) == done and not a.log.of_kind("bearing.taken")


@pytest.mark.parametrize("spelt", ["Fly", *SPELT])
def test_a_name_had_is_answered_however_it_is_spelt(spelt):
    """And a ship truly known is found by each of those spellings, as the lookout finds her:
    the one reading serves the door's yes as its no."""
    w = _sea(("Fly",), NEAR_NM)
    (fly,) = [v for v in w.vessels.vessels if v.name == "Fly"]
    _gives_her_name_as(w, fly, "Fly")
    assert sail_keys.name_known(w, fly)
    line = f"take a bearing of {spelt}"
    assert sail_keys.door_order(w, line) == (line, None)
    assert _at_the_page(w, line).kind == "bearing.taken", line
    assert "bore" in _at_the_station(w, line), line


@pytest.mark.parametrize("typed", ["Deux Frères", "Deux Freres", "DEUX FRÈRES", "deux freres"])
def test_a_ship_whose_true_name_has_an_accent_is_read_alike_with_it_or_without(typed):
    """The ships' files hold true names with accents (the Deux Frères, the Éclair). Not had,
    such a name typed plain was no guess to the old door and found her; had, it answers typed
    either way. Not had: refused as on a sea without her. Had: answered."""
    a, b = _sea(("Deux Frères",), NEAR_NM), _sea(("Quorra",), NEAR_NM)
    line = f"take a bearing of the {typed}"
    ours, theirs = _at_the_page(a, line), b.submit(line)
    assert ours.kind == theirs.kind == "order.rejected" and ours.text == theirs.text, ours.text
    (hers,) = [v for v in a.vessels.vessels if v.name == "Deux Frères"]
    _gives_her_name_as(a, hers, "Deux Frères")
    assert _at_the_page(a, line).kind == "bearing.taken", line


def test_the_door_reads_a_name_by_the_lookouts_own_reading():
    """One reading for both, so that they cannot part: whatever the lookout takes for the same
    name, the door takes for the same; and the door's reading is the lookout's, word for word,
    over names with every kind of mark."""
    from freesail.world import lookout
    from freesail.world.geo import name_words

    for name in (*SPELT, *PARTED, "Deux Frères", "St Anthony's", "Nuestra Señora del Carmen"):
        assert sail_keys._norm(name) == " ".join(name_words(name)), name
        assert sail_keys._norm(name).removeprefix("the ") == lookout._key(name), name
    assert {sail_keys._norm(s).removeprefix("the ") for s in SPELT} == {"fly"}
    assert all(sail_keys._norm(s) != "fly" for s in PARTED)


@pytest.mark.parametrize("spelt", ["Flŷ", "F'ly", "Ｆｌｙ"])
def test_the_typed_prompt_refuses_a_name_not_had_however_it_is_spelt(spelt):
    """The typed prompt's own door (`ui.console`): the same guess typed there is refused in the
    words the line is refused in on a sea where no ship is called so, printed to the one who
    typed it, once; nothing is done, and the log holds of it what it holds on that other sea
    (carried fault 175: before it the guess was written nowhere, and the log told the two
    apart)."""
    import io

    from freesail.ui.console import Console

    a, b = _sea(WORDS, NEAR_NM), _sea(OTHERS, NEAR_NM)
    done, logged = len(a.log.of_kind("helm.set")), len(a.log.all())
    theirs = len(b.log.all())
    for form in ODD_FORMS:
        line = form.format(spelt)
        out = io.StringIO()
        Console(a, out=out).handle_line(line)
        refusal = b.submit(line).text
        assert out.getvalue().count(refusal) == 1, (line, out.getvalue())
    assert len(a.log.of_kind("helm.set")) == done and not a.log.of_kind("bearing.taken")
    assert [(e.kind, e.text, e.actor, e.data) for e in a.log.all()[logged:]] == [
        (e.kind, e.text, e.actor, e.data) for e in b.log.all()[theirs:]
    ]


# ---------------------------------------------------------------------------
# 9: a standing order's firing is asked the door's question (carried fault 175)
# ---------------------------------------------------------------------------

EVERY = 'standing order "x": every 3 minutes then {}'
BOOKS_OWN = "standing order 'x'"


def _of_the_book(w: Any, since: int = 0) -> list[tuple[str, str]]:
    """What the book 'x' and its firings have written in the log, and every chase begun."""
    return [
        (e.kind, e.text)
        for e in w.log.all()[since:]
        if str(e.actor).startswith(BOOKS_OWN) or e.kind in ("standing.given", "helm.set")
    ]


def _as_of(lines: list[tuple[str, str]], name: str, other: str) -> list[tuple[str, str]]:
    return [(k, t.replace(name, other).replace(name.lower(), other.lower())) for k, t in lines]


def test_a_standing_order_entered_before_she_comes_does_not_find_her_by_a_name_not_had():
    """The second reader of carried fault 355, by its own scene: `every 3 minutes then chase the
    Fly` entered with no Fly on the sea; a Fly comes, her name not had; the order fired and gave
    chase to her, where the same order for a made-up name was refused. The firing is refused
    now, in the very words the made-up name's is, and no chase is given."""
    a, b = _sea(OTHERS, NEAR_NM), _sea(OTHERS, NEAR_NM)
    for w, name in ((a, "Fly"), (b, "Qwerty")):
        assert _at_the_page(w, EVERY.format(f"chase the {name}")).kind == "standing.given"
        _brig(w, "Fly", 200.0, 0.5)  # the same ship comes on both seas
        w.run(400)
    (fly,) = [v for v in a.vessels.vessels if v.name == "Fly"]
    assert not sail_keys.name_known(a, fly)
    ours, theirs = _of_the_book(a), _of_the_book(b)
    refused = [t for k, t in ours if k == "order.rejected"]
    assert refused and all(
        t.startswith(
            "Standing order 'x': order not carried out ('chase the Fly'): "
            "Nothing in sight answers to 'fly'"
        )
        for t in refused
    ), ours
    assert not [k for k, _t in ours if k in ("helm.set", "order.accepted")], ours
    assert _as_of(ours, "Fly", "Qwerty") == theirs


def test_a_standing_order_fires_on_a_name_the_deck_has():
    """And a name had is the deck's to order by: the same order fires and gives chase."""
    w = _sea(("Fly",), NEAR_NM)
    (fly,) = [v for v in w.vessels.vessels if v.name == "Fly"]
    assert _at_the_page(w, EVERY.format("chase the Fly")).kind == "standing.given"
    _gives_her_name_as(w, fly, "Fly")
    assert sail_keys.name_known(w, fly)
    w.run(400)
    kinds = [k for k, _t in _of_the_book(w)]
    assert "helm.set" in kinds and "order.rejected" not in kinds, _of_the_book(w)


def test_each_order_of_a_firing_is_asked_in_its_turn_and_the_rest_are_given():
    """The local reader of this mend: no test held a second order in one firing, and a firing
    that asked the door of a rule's first order only passed them all. `set the jib; make out the
    Fly`, the Fly in sight and not named: the jib's order is given and the Fly's refused, at
    each firing; and so with her id where her name stood, which no deck is ever given."""
    w = _sea(("Fly",), NEAR_NM)
    (fly,) = [v for v in w.vessels.vessels if v.name == "Fly"]
    for rule, last in (("x", "make out the Fly"), ("y", f"chase {fly.id}")):
        line = f'standing order "{rule}": every 3 minutes then set the jib; {last}'
        assert _at_the_page(w, line).kind == "standing.given"
    w.run(400)
    for rule, last in (("x", "make out the Fly"), ("y", f"chase {fly.id}")):
        actor = f"standing order '{rule}'"
        mine = [e for e in w.log.all() if e.actor == actor]
        given = [e.data.get("order") for e in mine if e.kind == "order.accepted"]
        refused = [e.data.get("order") for e in mine if e.kind == "order.rejected"]
        assert "set the jib" in given and last not in given, (rule, given)
        # (the jib once set, the game itself refuses to set her again: that is the jib's)
        assert last in refused and set(refused) <= {last, "set the jib"}, (rule, refused)
    assert not w.log.of_kind("lookout.made_out") and not w.log.of_kind("helm.set")
    assert not sail_keys.name_known(w, fly)


# the two forms of the table that the game itself takes into no standing order
NOT_FOR_A_BOOK = ("hail", "take a bearing of")


@pytest.mark.parametrize("verb", list(KEYED))
def test_every_form_that_takes_a_sails_name_is_refused_at_the_firing(verb):
    """The door's reader of this mend: the mended tests used to hold the refusal for every form
    that takes a sail's name, and the firing's tests asked only `chase` and `keep station`; a
    firing that asked the door of those two alone passed them all, and sent the glass to her.
    Every form of the tests' own table (`KEYED`), fired with the Fly in sight and not named:
    all the book writes is, line for line, what it writes on a sea with the same brig and no
    Fly (the game's own answer to that order for a name nothing answers to), nothing of it is
    accepted, and her name is no more had after than before."""
    order = KEYED[verb].format("the Fly")
    w = _sea(("Fly",), NEAR_NM)
    (fly,) = [v for v in w.vessels.vessels if v.name == "Fly"]
    entered = _at_the_page(w, EVERY.format(order))
    if verb in NOT_FOR_A_BOOK:
        # the game takes no such order into a standing order, whatever it names: refused at the
        # entry in the same words on a sea with no Fly, and so never fired
        other = _at_the_page(_sea(("Quorra",), NEAR_NM), EVERY.format(order))
        assert entered.kind == other.kind == "order.rejected" and entered.text == other.text
        return
    assert entered.kind == "standing.given", entered.text
    twin = _sea(("Quorra",), NEAR_NM)  # the same brig at the same place, and no Fly
    assert _at_the_page(twin, EVERY.format(order)).kind == "standing.given"
    w.run(400)
    twin.run(400)
    mine = [(e.kind, e.text, e.data) for e in w.log.all() if e.actor == BOOKS_OWN]
    theirs = [(e.kind, e.text, e.data) for e in twin.log.all() if e.actor == BOOKS_OWN]
    # the game's own answer to that order for a name nothing answers to, line for line: a
    # refusal for all but `the bearing of`, which the game answers with a reading
    assert mine and mine == theirs
    assert "order.accepted" not in {k for k, _t, _d in mine}
    assert not sail_keys.name_known(w, fly)


@pytest.mark.parametrize("officer", ["first lieutenant", "master"])
@pytest.mark.parametrize("order", ["chase the Fly", "make out the Fly"])
def test_an_officers_own_standing_order_is_asked_at_its_firing(officer, order):
    """And an officer's own standing order is the deck's book as the captain's is (the reader's
    plant: an officer's order not asked gave chase): entered by the first lieutenant or the
    master, it is refused at its firing, and fires where the name is had."""
    line = f'standing order "x" by the {officer}: every 3 minutes then {order}'
    w = _sea(("Fly",), NEAR_NM)
    (fly,) = [v for v in w.vessels.vessels if v.name == "Fly"]
    assert _at_the_page(w, line).kind == "standing.given"
    (rule,) = [r for r in w.standing.book.rules if r.name == "x"]
    assert rule.given_by == officer
    w.run(200)
    mine = [e for e in w.log.all() if e.actor == BOOKS_OWN]
    assert mine and {e.kind for e in mine} == {"order.rejected"}, [(e.kind, e.text) for e in mine]
    _gives_her_name_as(w, fly, "Fly")
    w.run(200)
    assert "order.accepted" in {e.kind for e in w.log.all() if e.actor == BOOKS_OWN}


def test_a_firing_refused_at_the_door_is_said_as_the_games_own_refusal_is_once_a_watch():
    """The refusal goes by the runtime's own rule for a firing's order refused (`say_refused`:
    once a watch for each reason): over ten firings the lines for a name not had are, one for
    one and at the same ticks, the lines for a name of no ship, and fewer than the firings."""
    a, b = _sea(("Fly",), 40.0), _sea(("Quorra",), 40.0)
    said = {}
    for w in (a, b):
        assert _at_the_page(w, EVERY.format("keep station two cables astern of the Fly")).kind == (
            "standing.given"
        )
        w.run(1800)
        said[id(w)] = [
            (e.tick, e.text) for e in w.log.of_kind("order.rejected") if e.actor == BOOKS_OWN
        ]
        (rule,) = [r for r in w.standing.book.rules if r.name == "x"]
        assert rule.fired == 10
    assert 1 <= len(said[id(a)]) < 10
    assert [t for t, _x in said[id(a)]] == [t for t, _x in said[id(b)]]


def test_a_book_of_the_games_own_captain_is_not_asked_the_doors_question():
    """A book loaded for a state of the game's own captain is the game's and may know what the
    game knows (the lead's nudge 256, its first item): its firing goes to the game as before."""
    w = _sea(("Fly",), NEAR_NM)
    names = w.standing.load_book("cruising", [EVERY.format("chase the Fly")], "captain's rule x")
    assert names == ["x"]
    w.run(400)
    kinds = [k for k, _t in _of_the_book(w)]
    assert "helm.set" in kinds and "order.rejected" not in kinds, _of_the_book(w)


@pytest.mark.parametrize("door", ["the page", "a station", "the typed prompt"])
@pytest.mark.parametrize("nm", [NEAR_NM, 40.0], ids=["in sight", "40 miles off"])
def test_a_standing_order_is_entered_alike_for_a_name_not_had_and_a_name_of_no_ship(door, nm):
    """The reader's row: `standing order "x": at sunset then chase X` was refused for a name not
    had and entered in the book for a name of no ship. At each door the two are now alike in
    the answer, in what is written in the log, and in the journal and the save's inputs."""
    import io

    from freesail.ui.console import Console

    line = 'standing order "x": at sunset then chase the Fly'
    told = []
    for w in (_sea(WORDS, nm), _sea(OTHERS, nm)):
        log, journal, inputs = len(w.log.all()), len(w.journal), len(w.inputs)
        if door == "the page":
            answer = _at_the_page(w, line).text
        elif door == "a station":
            answer = _at_the_station(w, line)
            log = len(w.log.all()) if "entered" not in answer else log
        else:
            out = io.StringIO()
            Console(w, out=out).handle_line(line)
            answer = out.getvalue()
        told.append(
            (
                answer,
                [(e.kind, e.text) for e in w.log.all()[log:] if e.kind.startswith("standing")],
                w.journal[journal:],
                w.inputs[inputs:],
                [r.text for r in w.standing.book.rules if r.name == "x"],
            )
        )
    assert told[0] == told[1]
    assert told[0][4], "the order was entered in neither book"


@pytest.mark.parametrize("road", ["checkpoint", "replay"])
def test_a_game_saved_between_the_entry_and_the_firing_refuses_alike_when_loaded(tmp_path, road):
    """The encounter's scene, whose Renard is in sight ten minutes in and her name not had: the
    standing order entered, the game saved before it fires, and the save opened by its
    checkpoint and by a replay: the firing is refused in the loaded game as in the game played
    on, and the load says nothing parted. (Without the mend this scene gives chase to her.)"""
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/encounter.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(600)
    (renard,) = [v for v in w.vessels.vessels if v.name == "Renard"]
    assert not sail_keys.name_known(w, renard)
    assert [s for s in w.lookout.sightings if str(s.feature.modern) == renard.id]
    assert w.submit(EVERY.format("chase the Renard")).kind == "standing.given"
    w.run(10)
    path = replay.save_to_file(w, tmp_path / "game.json", checkpoint=road == "checkpoint")
    w.run(400)
    played = [(e.tick, e.kind, e.text) for e in w.log.all() if e.actor == BOOKS_OWN]
    assert [k for _t, k, _x in played] and {k for _t, k, _x in played} == {"order.rejected"}
    loaded, report = replay.load_report(path, ship_factory)
    assert report.how == road and not any("parted" in words for words in report.words)
    loaded.run(400)
    assert [(e.tick, e.kind, e.text) for e in loaded.log.all() if e.actor == BOOKS_OWN] == played
    assert loaded.log.digest() == w.log.digest()


def test_a_posted_sheets_order_is_asked_at_its_firing_too():
    """A sheet drafted and posted enters its orders in the same book, and they fire by the same
    call: with a Fly in sight and not named, the posted order is refused at its firing as it is
    on a sea with no Fly, and gives no chase."""
    a, b = _sea(("Fly",), NEAR_NM), _sea(("Quorra",), NEAR_NM)
    for w in (a, b):
        drafted = _at_the_page(w, 'draft a book "n": "x": every 3 minutes then chase the Fly')
        assert drafted.kind == "book.drafted", drafted.text
        assert _at_the_page(w, 'post the book "n"').kind == "book.posted"
        w.run(400)
    kinds = [k for k, _t in _of_the_book(a)]
    assert "order.rejected" in kinds and "helm.set" not in kinds, _of_the_book(a)
    assert _of_the_book(a) == _of_the_book(b)


# ---------------------------------------------------------------------------
# 10: a guess is answered, and written, as a name of no ship is (carried fault 175)
# ---------------------------------------------------------------------------

EVERY_FORM = (
    *KEYED.values(),
    "pull for {}",
    "come alongside {}",
    "give chase to {}",
    "what is the bearing of {}",
)


def _asked_at(door: str, w: Any, line: str) -> tuple[Any, ...]:
    """The order given at a door, and all that the one who asked can read of it afterwards: the
    answer, the lines written in the log (whole: kind, words, actor, data) and in the journal."""
    import io

    from freesail.ui.console import Console

    log, journal = len(w.log.all()), len(w.journal)
    if door == "the page":
        answer = _at_the_page(w, line).text
    elif door == "a station":
        answer = _at_the_station(w, line)
    else:
        out = io.StringIO()
        Console(w, out=out).handle_line(line)
        answer = out.getvalue()
    wrote = [(e.kind, e.text, e.actor, e.data) for e in w.log.all()[log:]]
    return answer, wrote, w.journal[journal:]


@pytest.mark.parametrize("door", ["the page", "a station", "the typed prompt"])
@pytest.mark.parametrize("nm", [NEAR_NM, 40.0], ids=["in sight", "40 miles off"])
def test_a_guess_reads_afterwards_as_a_name_of_no_ship_does(door, nm):
    """The lead's measure for carried fault 175: after a guess at a sail by a name the deck has
    not had, nothing the asker can read in the game may differ from a name of no ship. Before
    the mend the answer told for the hail, the boat and `the bearing of`, and the log for most
    forms (the door's refusal was written nowhere, the game's was logged). Every form that
    takes a sail's name, at each door, in sight and out: the answer, the log and the journal
    are those of the same words on a sea where no ship is called so."""
    for form in EVERY_FORM:
        line = form.format("the Fly")
        ours = _asked_at(door, _sea(WORDS, nm), line)
        theirs = _asked_at(door, _sea(OTHERS, nm), line)
        assert ours == theirs, line
        assert ours[1], f"nothing was written of {line!r} on either sea"


def test_a_guess_does_nothing_to_the_game_and_is_kept_as_the_order_it_was():
    """The game is given the guess itself, with what the deck has not had passed over: with the
    Fly in sight and not named, no order that guesses at her moves the helm, takes her bearing,
    hails her or sends a boat, and her name is no more had after than before. Each is kept
    among the inputs as the order it was, as a made-up name's is, and with it what was passed
    over when it was given, for the replay to give it so again."""
    w = _sea(WORDS, NEAR_NM)
    (fly,) = [v for v in w.vessels.vessels if v.name == "Fly"]
    done = {k: len(w.log.of_kind(k)) for k in ("helm.set", "bearing.taken", "order.accepted")}
    inputs = len(w.inputs)
    for form in EVERY_FORM:
        _at_the_page(w, form.format("the Fly"))
    assert {k: len(w.log.of_kind(k)) for k in done} == done
    assert not sail_keys.name_known(w, fly)
    kept = w.inputs[inputs:]
    assert [e["order"] for e in kept] == [form.format("the Fly") for form in EVERY_FORM]
    marked = [e for e in kept if "not_had" in e]
    assert len(marked) >= len(KEYED) and all(e["not_had"][fly.id] is False for e in marked)
    # and an order that guesses at nothing carries no mark
    w.submit("chase the Qwerty")
    assert "not_had" not in w.inputs[-1]


def test_a_guess_by_a_key_keeps_the_doors_own_words_and_is_written_nowhere():
    """A key is the door's own word for a sail and no sea without her has it: its refusal is
    the door's, as before, and is not tried on a copy nor written."""
    w, a, _b = _two_like()
    before = len(w.log.all()), len(w.journal), len(w.inputs)
    key = sail_keys.key_of(w, a.id)
    e = _at_the_page(w, f'standing order "x": at sunset then chase {key}')
    assert e.kind == "order.rejected" and "A standing order cannot name a sail" in e.text
    assert (len(w.log.all()), len(w.journal), len(w.inputs)) == before


@pytest.mark.parametrize("road", ["checkpoint", "replay"])
def test_a_game_saved_after_a_guess_opens_with_the_same_log_and_nothing_parted(tmp_path, road):
    """The lead's condition: a line written by the recorder alone was in no list of the save, and
    a replay parted on it. The line the door has the game write is kept among the inputs under
    the asker's actor, and a save made after it opens by its checkpoint and by a replay with the
    same log and digest and nothing said to have parted; the guess's refusal is in the loaded
    log as the game's own refusal of a name of no ship is."""
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/encounter.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(600)
    (renard,) = [v for v in w.vessels.vessels if v.name == "Renard"]
    assert not sail_keys.name_known(w, renard)
    guess = _at_the_page(w, "hail the Renard: what ship is that?")
    made_up = _at_the_page(w, "hail the Qwerty: what ship is that?")
    assert guess.text.replace("Renard", "Qwerty") == made_up.text
    w.run(60)
    ours, theirs = w.inputs[-2:]  # what the save holds of each, said in the report
    assert ours["order"].startswith("hail the Renard") and renard.id in ours["not_had"]
    assert theirs["order"].startswith("hail the Qwerty") and "not_had" not in theirs
    path = replay.save_to_file(w, tmp_path / "game.json", checkpoint=road == "checkpoint")
    loaded, report = replay.load_report(path, ship_factory)
    assert report.how == road and not any("parted" in words for words in report.words)
    assert loaded.log.digest() == w.log.digest()
    said = [(e.tick, e.actor, e.text, e.data) for e in w.log.of_kind("order.rejected")]
    assert [(e.tick, e.actor, e.text, e.data) for e in loaded.log.of_kind("order.rejected")] == said
    assert guess.text in [text for _t, _a, text, _d in said]


def test_a_drivers_line_is_kept_and_read_as_it_always_was():
    """An older build's save holds a driver's line with no actor: it is written as before, and a
    driver's line of this build is kept in that same shape."""
    from freesail.core.events import Severity

    w = _sea(OTHERS, NEAR_NM)
    w.record_driver(Severity.ROUTINE, "driver.note", "A line of the driver's.", {"n": 1})
    entry = w.inputs[-1]
    assert entry["line"] == {
        "severity": "routine",
        "kind": "driver.note",
        "text": "A line of the driver's.",
        "data": {"n": 1},
    }
    assert w.log.all()[-1].actor == "driver"


def test_a_stations_guess_is_kept_as_that_stations_act_and_once():
    """Where a station is acting, its order is its act and not an input of the World's: a guess
    is kept as the one act a made-up name's order is, the order itself, and with it what was
    passed over when it was given; nothing among the inputs besides."""
    from freesail.core import acts

    kept = {}
    for names in (WORDS, OTHERS):
        w = _sea(names, NEAR_NM)
        _at_the_station(w, "take a bearing of the land")  # the captain seated
        inputs, done = len(w.inputs), len(w.station_acts)
        acts._frames(w).append(acts._Frame("captain", True))  # as the station's harness acts
        try:
            answer = _at_the_station(w, "hail the Fly: what ship is that?")
        finally:
            acts._frames(w).pop()
        assert len(w.inputs) == inputs
        kept[names] = (answer, w.station_acts[done:])
    (ours,), (theirs,) = kept[WORDS][1], kept[OTHERS][1]
    assert kept[WORDS][0] == kept[OTHERS][0]
    assert ours["order"]["order"] == theirs["order"]["order"] == "hail the Fly: what ship is that?"
    assert "not_had" in ours["order"] and "not_had" not in theirs["order"]


# ---------------------------------------------------------------------------
# 11: the name of the ship a deck is under is had (carried fault 175, the giving)
# ---------------------------------------------------------------------------


def _deck_of(scene: str, name: str) -> tuple[Any, Any, Any, Any]:
    """A shipped scene two minutes in, with the named ship a crewed hull: the game, her vessel,
    her own deck, and the player's ship's vessel."""
    from freesail.world import crews
    from freesail.world.hulls import players_id, world_of
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(f"data/scenarios/{scene}.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(60)
    root = world_of(w)
    v = root.vessels.find(name)
    if v.crew is None:
        crews.promote(root, v)
    w.run(60)
    return w, v, v.crew, root.vessels.get(players_id(w))


def _has_her_name(deck: Any, of: Any, her: Any) -> bool:
    from freesail.world import lookout

    return lookout.name_had(deck, her, str(of.id))


@pytest.mark.parametrize("scene", ["convoy", "convoy-six"])
def test_a_merchant_of_the_convoy_has_her_escorts_name(scene):
    """The lead's ruling: a deck has the name of the ship whose orders it is under. In the
    convoy's scene the merchants are under the Harpy's orders and of no set with her; the rule
    gave the escort her merchants' names and not the merchants the escort's (only the door's
    never asking of the player's ship let a merchant's captain order by it). In the convoy of
    six they are of her set besides."""
    w, nancy, deck, harpy = _deck_of(scene, "Nancy")
    assert nancy.under_orders_of == harpy.id and harpy.name == "Harpy"
    assert _has_her_name(deck, nancy, harpy)
    assert _has_her_name(w, harpy, nancy)  # and the other way, as before


def test_a_prize_has_her_captors_name_by_her_own_record_and_no_set():
    """A prize knows the ship that took her by her own record as a prize, whether or not she was
    put into her captor's set or under her orders."""
    w, prize, deck, amazon = _deck_of("prize-home", "Deux Frères")
    assert (prize.prize or {}).get("captor") == amazon.id
    assert _has_her_name(deck, prize, amazon)
    sets = w.squadrons
    for s in sets.sets:  # out of every set, and under nobody's orders: the record alone
        if prize.id in s.members:
            s.members.remove(prize.id)
    prize.under_orders_of, prize.squadron = "", ""
    deck.lookout._sail_ident = {}  # and what her lookout made of the pendant while a consort
    assert sets.of(prize.id) is None
    assert _has_her_name(deck, prize, amazon)


@pytest.mark.parametrize("name", ["Medusa", "Nimble", "Sparrow"])
def test_a_squadron_that_is_not_hers_has_not_the_players_ships_name(name):
    """The Channel squadron of `squadron.yaml` is the Medusa's, and the player's Amazon is a
    frigate on her own station beside it, of no set of theirs and under nobody: none of its
    three decks has her name by any rule, and nothing here gives it. Among themselves they
    have each other's: the sloops their commodore's, by her orders and by the set."""
    w, v, deck, amazon = _deck_of("squadron", name)
    assert not _has_her_name(deck, v, amazon)
    medusa = w.vessels.find("Medusa")
    if name != "Medusa":
        assert v.under_orders_of == medusa.id and _has_her_name(deck, v, medusa)


def test_two_ships_under_the_same_orders_have_each_others_names():
    """Who is of one company is asked in one place, the hails' own (`signalling.one_company`): two
    merchants of the convoy's scene, both under the Harpy's orders and of no set, are of one
    company, and each deck has the other's name as it has the escort's."""
    w, nancy, deck, harpy = _deck_of("convoy", "Nancy")
    other = w.vessels.find("Providence")
    assert nancy.under_orders_of == other.under_orders_of == harpy.id
    assert w.squadrons is None or w.squadrons.of(nancy.id) is None
    assert _has_her_name(deck, nancy, other) and _has_her_name(deck, nancy, harpy)


# ---------------------------------------------------------------------------
# 12: a guess at a station that may not give the order, and at the player's seat
# ---------------------------------------------------------------------------

NOT_THEIRS = (
    "take possession of the Fly",
    "send the boat to the Fly with the master",
    "chase the Fly",
    "make out the Fly",
    "hail the Fly: what ship is that?",
)


def _twin_seas(nm: float) -> tuple[Any, Any]:
    """One brig at one place, called the Fly on the one sea and the Quorra on the other."""
    return _sea(("Fly",), nm), _sea(("Quorra",), nm)


def _model_seated(w: Any, station: str) -> None:
    from freesail.agents import Fake, Harness, SamplingPolicy
    from freesail.agents import agent as A
    from freesail.agents.model import Reply

    make = {A.OFFICER: A.officer, A.MASTER: A.master, A.LOOKOUT: A.lookout}[station]
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    fake = Fake([lambda last, turns: Reply()], loop=True)
    h = Harness(w, make(policy, world=w), fake, save=lambda w, why: None)
    h.model_name, h.door = "a stand-in", "mcp"
    h.start()


@pytest.mark.parametrize("station", ["officer of the watch", "master", "lookout"])
@pytest.mark.parametrize("nm", [NEAR_NM, 40.0], ids=["in sight", "40 miles off"])
def test_a_models_station_that_may_not_give_the_order_is_answered_alike(station, nm):
    """The door's reader of the mirror, its first must: a model at the officer's, the lookout's
    or the master's station, whose station may not give the order, was told "No ship named
    'the fly' ..." and nothing logged where a Fly was on the sea, and "The master may not ...
    without the captain", logged, where none was. At each of the three stations, in sight and
    at forty miles: the answer, the lines of the log and the journal are the same on the sea
    with a Fly as on the sea without."""
    from freesail.agents import tools

    told = []
    for w in _twin_seas(nm):
        _model_seated(w, station)
        log, journal = len(w.log.all()), len(w.journal)
        answers = [str(tools.call(w, station, "submit_order", {"text": x})) for x in NOT_THEIRS]
        wrote = [(e.kind, e.text, e.actor, e.data) for e in w.log.all()[log:]]
        told.append((answers, wrote, w.journal[journal:]))
    assert told[0] == told[1]
    assert told[0][1], "nothing was written on either sea"


@pytest.mark.parametrize("station", ["officer", "master", "lookout"])
@pytest.mark.parametrize("nm", [NEAR_NM, 40.0], ids=["in sight", "40 miles off"])
def test_the_player_at_a_seat_is_answered_alike_through_the_pages_driver(station, nm):
    """And the player seated at a station (`ui.server.Driver` itself, the seat's own road): the
    same orders, the same two seas: the answer, the log, the journal and the inputs alike."""
    from freesail.agents.seat import seat_player
    from freesail.ui.server import Driver

    told = []
    for w in _twin_seas(nm):
        seat_player(w, station, "browser")
        d = Driver(w)
        d.hold()
        log, journal, inputs = len(w.log.all()), len(w.journal), len(w.inputs)
        answers = [d.submit(x).text for x in NOT_THEIRS]
        wrote = [(e.kind, e.text, e.actor, e.data) for e in w.log.all()[log:]]
        kept = [sorted(k for k in e if k != "tick") for e in w.inputs[inputs:]]
        told.append((answers, wrote, w.journal[journal:], kept))
    assert told[0][:3] == told[1][:3]
    assert told[0][1], "nothing was written on either sea"


def test_a_sleeping_players_guess_wakes_him_as_his_order_for_a_name_of_no_ship_does():
    """The door's reader of the mirror, its second must: the game tells a sleeping player "Your
    next order wakes you"; `make out the Fly` with a Fly near left him asleep below and told
    nothing (the waking was done on a copy and let go), where the same words with no Fly woke
    him. The guess is the game's own order now, and wakes him as any order of his does: on the
    two seas the answer, the log and who is asleep are the same, and he is awake."""
    told = []
    for w in _twin_seas(NEAR_NM):
        heard: list[Any] = []
        w.needs.listen(heard.append)  # a driver listening: the player is at the prompt
        w.run(60)
        cap = w.people.captain
        cap.needs.awake_h, cap.needs.at = 40, w.clock.tick
        slept = w.submit("sleep")
        asleep = bool(cap.needs.asleep)
        log = len(w.log.all())
        answer = _at_the_page(w, "make out the Fly")
        wrote = [(e.kind, e.text) for e in w.log.all()[log:]]
        told.append(
            (slept.kind, asleep, answer.text, wrote, bool(cap.needs.asleep), heard[-1].text)
        )
    assert told[0] == told[1]
    assert told[0][1] and not told[0][4] and told[0][5].startswith("You wake"), told[0]


# ---------------------------------------------------------------------------
# 13: the switch is one order's, and a save keeps what it was
# ---------------------------------------------------------------------------


def test_the_switch_is_one_orders_and_is_off_again_whatever_happens_inside():
    """The lead's second condition: what is passed over is set for one order and cleared after
    it, in one place, whatever the order does: it is off after a guess refused, off after an
    order that RAISED, at the page's driver and at a station's tool; and an order with no guess
    in it, given from inside another's, is given with nothing passed over."""
    from freesail.agents import tools
    from freesail.ui.server import Driver
    from freesail.world.ships import not_had_now

    w = _sea(WORDS, NEAR_NM)
    (fly,) = [v for v in w.vessels.vessels if v.name == "Fly"]
    assert not_had_now() is None
    _at_the_station(w, "chase the Fly")  # a guess refused at a station's tool
    assert not_had_now() is None
    d = Driver(w)
    d.hold()
    assert d.submit("chase the Fly").kind == "order.rejected"  # and at the page's driver
    assert not_had_now() is None

    seen = []
    real = type(w).submit

    def raising(self, text, *a, **k):
        seen.append(dict(not_had_now() or {}))
        raise RuntimeError("planted in the order")

    type(w).submit = raising
    try:
        with pytest.raises(RuntimeError, match="planted"):
            d.submit("chase the Fly")
        assert not_had_now() is None
        with pytest.raises(RuntimeError, match="planted"):
            tools.call(w, "captain", "submit_order", {"text": "make out the Fly"})
        assert not_had_now() is None
    finally:
        type(w).submit = real
    assert len(seen) == 2 and all(m.get(fly.id) is False for m in seen)  # it was on, inside

    with sail_keys.as_of_no_ship(w, "a guess"):
        assert not_had_now() is not None
        with sail_keys.as_of_no_ship(w, None):  # an order from inside, guessing at nothing
            assert not_had_now() is None
        assert not_had_now() is not None
    assert not_had_now() is None


def test_a_stations_guess_kept_in_its_act_replays_to_the_game_played(tmp_path):
    """The lead's third condition, by a station's acts: a stand-in captain seated in the
    encounter's scene orders `chase the Renard`, her name not had; the save holds the order in
    his act with what was passed over, and opened by a replay it gives the game played: the
    same digest, the same refusal, nothing said to have parted."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call
    from freesail.agents.agent import captain
    from freesail.agents.model import Reply
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/encounter.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(600)
    (renard,) = [v for v in w.vessels.vessels if v.name == "Renard"]
    assert not sail_keys.name_known(w, renard)
    said = {"n": 0}

    def act(last, turns):
        if "tool_results" in last or said["n"]:
            return Reply()
        said["n"] = 1
        return Reply(calls=(call("submit_order", text="chase the Renard"),))

    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    h = Harness(w, captain(policy, 3600, world=w), Fake([act], loop=True))
    h.model_name, h.door = "a stand-in", "runner"
    h.start()
    w.run(900)
    orders = [e["order"] for e in w.station_acts if isinstance(e.get("order"), dict)]
    (kept,) = [o for o in orders if o["order"] == "chase the Renard"]
    assert kept["not_had"][renard.id] is False
    refused = [e.text for e in w.log.of_kind("order.rejected") if "chase the Renard" in e.text]
    assert refused
    path = replay.save_to_file(w, tmp_path / "game.json", checkpoint=False)
    loaded, report = replay.load_report(path, ship_factory)
    assert report.how == "replay" and not any("parted" in words for words in report.words)
    assert loaded.log.digest() == w.log.digest()
    again = [e.text for e in loaded.log.of_kind("order.rejected") if "chase the Renard" in e.text]
    assert again == refused and refused
    # and by his ACTS, the road on which the kept order itself is given back to the game (the
    # journals' reader: opened by the transcripts alone, the passing over in `acts.give` was
    # held by no test, and taken out nothing failed)
    import json

    by_acts = replay.replay(json.loads(path.read_text()), ship_factory, road=replay.BY_ACTS)
    assert by_acts.log.digest() == w.log.digest()
    assert len(by_acts.log.of_kind("helm.set")) == len(w.log.of_kind("helm.set"))
    given = [e.text for e in by_acts.log.of_kind("order.rejected") if "chase the Renard" in e.text]
    assert given == refused


ASLEEP_ORDERS = (
    "chase the {}",
    "give chase to the {}",
    "lay her aboard: the {}",
    "make out the {}",
)
TURNED_IN = {"from the deck": ("sleep",), "by going below": ("go below", "sleep")}


def _whole(w: Any) -> bytes:
    """The whole saved state as the checkpoint's own pickling writes it, the keys' salt (drawn at
    random for each page's driver) made alike and the mark taken off each kept order."""
    import re

    from freesail.core import replay

    for e in w.inputs:
        e.pop("not_had", None)
    salt = rb"(sail_salt\x94\x8c )[0-9a-f]{32}"
    return re.sub(salt, rb"\g<1>" + b"0" * 32, replay.checkpoint_bytes(w))


def _asleep_at_the_doors(name: str, seat: str | None, how: str) -> tuple[Any, Any, Any, Any, Any]:
    """The sea with one brig of this name half a mile off, her name not had, and the player (the
    captain, or seated at a station) asleep by his own word, turned in from the deck or after
    going below: the world, the page's driver, the typed prompt with what it wrote, and him."""
    import io

    from freesail.agents.seat import seat_player
    from freesail.ui.console import Console
    from freesail.ui.server import Driver
    from freesail.world.knowledge import players_person

    w = _sea((name,), NEAR_NM)
    w.needs.listen(lambda e: None)  # a driver listening: the player is at the prompt
    if seat:
        seat_player(w, seat, "browser")
    d, out = Driver(w), io.StringIO()
    d.hold()
    console = Console(w, out=out)
    w.run(60)
    him = players_person(w)  # the captain, or the man whose seat the player has
    him.needs.awake_h, him.needs.at = 40, w.clock.tick
    for line in TURNED_IN[how]:
        d.submit(line)
    assert him.needs.asleep, (seat, how, w.people.state_words(him))
    return w, d, console, out, him


def _sleeps(him: Any) -> bool:
    return bool(getattr(getattr(him, "needs", None), "asleep", ""))


def _typed(door: str, d: Any, console: Any, out: Any, line: str) -> str:
    if door == "the page's driver":
        return str(d.submit(line).text)
    before = len(out.getvalue())
    console.handle_line(line)
    return str(out.getvalue()[before:])


def _where_apart(ours: bytes, theirs: bytes) -> str:
    """Where two saved states part, with the bytes before it, which name the field: GitHub's Windows
    run of 1 January 2027 had one byte of one pair apart (carried fault 642), and said no more."""
    pairs = enumerate(zip(ours, theirs, strict=False))
    at = next((i for i, (x, y) in pairs if x != y), min(len(ours), len(theirs)))
    about = slice(max(0, at - 120), at + 24)
    return (
        f"the saved state tells a Fly from no Fly at byte {at} of {len(ours)} and {len(theirs)}: "
        f"{ours[about]!r} against {theirs[about]!r}"
    )


def _on_twin_seas_asleep(door: str, seat: str | None, how: str, line: str) -> list[tuple]:
    """The line given by the sleeping player on the sea with a Fly and on the same sea with her
    called by three other letters: the answer, what was written, whether he sleeps, where he is,
    the helm's orders, and the whole saved state (the brig's letters made alike)."""
    told = []
    for name in ("Fly", "Zyx"):
        w, d, console, out, him = _asleep_at_the_doors(name, seat, how)
        log, helm = len(w.log.all()), len(w.log.of_kind("helm.set"))
        answer = _typed(door, d, console, out, line)
        wrote = [(e.kind, e.text, e.actor) for e in w.log.all()[log:]]
        state = _whole(w).replace(b"Zyx", b"Fly").replace(b"zyx", b"fly")
        moved = len(w.log.of_kind("helm.set")) - helm
        told.append((answer, wrote, bool(him.needs.asleep), him.where, moved, state))
    return told


@pytest.mark.parametrize("how", list(TURNED_IN))
@pytest.mark.parametrize("door", ["the page's driver", "the typed prompt"])
@pytest.mark.parametrize("seat", [None, "officer"], ids=["the captain", "seated at the officer's"])
def test_a_sleeping_players_guess_is_not_carried_out(door, seat, how):
    """The local reader of the mirror, its third must, older than the mirror: the player asleep
    in the cabin, the Fly half a mile off and her name not had: `chase the Fly`, `give chase
    to the Fly` and `lay her aboard: the Fly` were OBEYED, where a made-up name was refused.
    The door read the order while he lay below, where both its readings were refused for the
    place alike, and took it for no guess; the game then woke him and found her. The door now
    reads the order as the game will obey it, from his cot (`needs.from_his_cot`, asked and
    nothing woken), and the game alone wakes him: on a sea with the Fly and on the same sea
    with no Fly, each order is answered alike, the log is alike, the helm is not touched, he
    wakes alike (the captain is awake; a seat's own refusal is no order and leaves the seated
    player asleep), and the WHOLE saved state is byte for byte the same."""
    for form in ASLEEP_ORDERS:
        ours, theirs = _on_twin_seas_asleep(door, seat, how, form.format("Fly"))
        assert ours[:5] == theirs[:5], form
        assert ours[5] == theirs[5], f"{form}: {_where_apart(ours[5], theirs[5])}"
        assert ours[4] == 0, (form, ours[1])
        assert ours[2] is bool(seat), (form, "who is awake after", ours[2])


@pytest.mark.parametrize("how", list(TURNED_IN))
@pytest.mark.parametrize("door", ["the page's driver", "the typed prompt"])
def test_wear_ship_from_his_cot_is_obeyed_and_the_door_wakes_nobody(door, how):
    """The sleep's own rule, kept through the door (carried fault 314): an order of the deck
    given by the sleeping player wakes him and is obeyed from his cot. The door reads it first,
    as given from his cot, and its reading wakes nobody and changes nothing: asked of an order
    and of a guess, he sleeps on, nothing is left on the ship, and the saved state is the
    same bytes. Given, `wear ship` is carried out, and he is awake below."""
    from freesail.core.world import FROM_HIS_COT, ORDER_ACTOR

    w, d, console, out, him = _asleep_at_the_doors("Fly", None, how)
    before = _whole(w)
    assert sail_keys.door_order(w, "wear ship") == ("wear ship", None)
    _given_back, guess = sail_keys.door_order(w, "chase the Fly")
    assert guess is not None, "read from his cabin, the guess was taken for no guess"
    assert him.needs.asleep and _whole(w) == before
    assert FROM_HIS_COT not in w.ship.extra and ORDER_ACTOR not in w.ship.extra
    log = len(w.log.all())
    _typed(door, d, console, out, "wear ship")
    kinds = [e.kind for e in w.log.all()[log:]]
    assert "order.accepted" in kinds and "order.rejected" not in kinds, kinds
    assert not him.needs.asleep and him.where == "cabin"


GLASSES = ("the glass on the Fly", "the glass on the Union")


@pytest.mark.parametrize("asleep", [False, True], ids=["awake below", "asleep below"])
@pytest.mark.parametrize("door", ["the page's driver", "the typed prompt"])
@pytest.mark.parametrize("seat", ["officer", "master"])
def test_the_glass_from_below_is_answered_by_the_place_with_a_name_or_a_key(seat, door, asleep):
    """The play reader's rule, the ships' (`tools.glass_from_below`), let by the door as it is:
    a seated player below, where no sail is to be seen, is answered by his place before any name
    in the line is looked at. `the glass on the Fly` and `the glass on the Union`, on the sea
    with a Fly and on the same sea with no Fly: the same answer, the same lines, the same saved
    state, and a sleeper sleeps on. And with a KEY in the line (the brig's own, served to this
    deck): the place's answer again, not the door's sentence for a key and not her bearing."""
    from freesail.agents.seat import seat_player
    from freesail.ui.server import Driver

    for line in GLASSES:
        told = []
        for name in ("Fly", "Zyx"):
            if asleep:
                w, d, console, out, him = _asleep_at_the_doors(name, seat, "by going below")
            else:
                import io

                from freesail.ui.console import Console
                from freesail.world.knowledge import players_person

                w = _sea((name,), NEAR_NM)
                seat_player(w, seat, "browser")
                d, out = Driver(w), io.StringIO()
                d.hold()
                console = Console(w, out=out)
                d.submit("go below")
                him = players_person(w)
            log = len(w.log.all())
            answer = _typed(door, d, console, out, line)
            wrote = [(e.kind, e.text, e.actor) for e in w.log.all()[log:]]
            state = _whole(w).replace(b"Zyx", b"Fly").replace(b"zyx", b"fly")
            told.append((answer, wrote, _sleeps(him), him.where, state))
            assert "A sight of a sail is to be had on deck or aloft" in answer, answer
            # and by her key
            (brig,) = [v for v in w.vessels.vessels if v.name == name]
            key = sail_keys.key_of(w, brig.id)
            log = len(w.log.all())
            keyed = _typed(door, d, console, out, f"the glass on {key}")
            assert "A sight of a sail is to be had on deck or aloft" in keyed, keyed
            assert "bearing" not in keyed and key in keyed
            assert [e.kind for e in w.log.all()[log:]] == ["agent.refused"]
            assert _sleeps(him) is asleep
        assert told[0] == told[1], line
        assert told[0][2] is asleep


@pytest.mark.parametrize("station", ["officer", "master", "lookout"])
def test_the_seats_own_journal_notes_a_guess_refused_as_a_name_of_no_ship_refused(station):
    """The local reader's sixth item: a seat's own refusal of an order not its to give is noted
    in the seat's journal ("Refused: ..."), by the seat's own road. Tried aside on a copy, the
    note was never written in the game. The seat's journal after the orders is, entry for entry
    (the tick, the kind, the words), the journal on the sea with no such ship; and it holds a
    refusal."""
    from freesail.agents.seat import seat_player
    from freesail.ui.server import Driver

    journals = []
    for w in _twin_seas(NEAR_NM):
        seat = seat_player(w, station, "browser")
        d = Driver(w)
        d.hold()
        before = len(seat.journal.entries)
        for line in NOT_THEIRS:
            d.submit(line)
        journals.append([(e.tick, e.kind, e.text) for e in seat.journal.entries[before:]])
    assert journals[0] == journals[1]
    assert any(k == "agent.refused" and t.startswith("Refused: ") for _n, k, t in journals[0])


# A line that is no order in the end: the door's own refusal of a key, and a seat's own refusal
NO_ORDER_IN_THE_END = {
    "a key the door refuses": ('standing order "x": at sunset then chase sail-00000000', None),
    "an order his seat refuses": ("chase the Renard", "officer"),
}


@pytest.mark.parametrize("line", list(NO_ORDER_IN_THE_END))
@pytest.mark.parametrize("road", ["checkpoint", "transcript", "acts"])
def test_a_line_that_is_no_order_in_the_end_leaves_him_asleep_in_play_and_replay(
    tmp_path, line, road
):
    """The journals' reader of the one tip, its must, mended in the sleep's builder's form (the
    lead's ruling of 25 December 2026, 12:33 UTC). The door once woke a sleeping player before
    it read his line; a replay wakes him only where an order reaches the game, so a line the
    door refuses by a key (written nowhere) or his own seat refuses (a driver's line) woke him
    in play and nobody in a replay. The door wakes nobody now: such a line leaves him ASLEEP in
    play, and so in every replay. The reader's scene, the shipped encounter, an hour awake
    (nothing set by hand, for a replay has only what the inputs hold), asleep below, the line
    given twice, a minute more, saved: opened by its checkpoint, by its transcripts and by its
    acts he is asleep where the play has him, the digest is the play's, and three hours on the
    hours awake agree."""
    import json

    from freesail.agents.seat import seat_player
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.ui.server import Driver
    from freesail.world.knowledge import players_person
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    words, seat = NO_ORDER_IN_THE_END[line]
    sf = load_scenario("data/scenarios/encounter.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.needs.listen(lambda e: None)
    w.run(600)
    if seat:
        seat_player(w, seat, "browser")
    d = Driver(w)
    d.hold()
    w.run(60)
    cap = players_person(w)
    w.run(3700)  # an hour awake, or he is too rested to sleep
    d.submit("sleep")
    assert cap.needs.asleep, w.people.state_words(cap)
    lay = cap.where
    for _ in range(2):
        assert d.submit(words).kind in ("order.rejected", "agent.refused")
        assert cap.needs.asleep and cap.where == lay, "a line that is no order woke him"
    w.run(60)
    path = replay.save_to_file(w, tmp_path / "game.json", checkpoint=road == "checkpoint")
    if road == "checkpoint":
        loaded, report = replay.load_report(path, ship_factory)
        assert report.how == road and not any("parted" in said for said in report.words)
    else:
        by = {"transcript": replay.BY_TRANSCRIPT, "acts": replay.BY_ACTS}[road]
        loaded = replay.replay(json.loads(path.read_text()), ship_factory, road=by)
    assert loaded.log.digest() == w.log.digest()
    him = players_person(loaded)
    assert (bool(him.needs.asleep), him.where) == (True, lay)
    w.run(3 * 3600)
    loaded.run(3 * 3600)
    assert him.needs.awake_h == pytest.approx(cap.needs.awake_h, abs=1e-9)
    assert bool(him.needs.asleep) == bool(cap.needs.asleep)
    assert loaded.log.digest() == w.log.digest()


@pytest.mark.parametrize("road", ["transcript", "acts"])
def test_a_save_of_ticks_from_before_the_cots_rule_replays_as_it_was_played(tmp_path, road):
    """A game played under the build before the cot's rule (carried fault 314; the mark
    `World.wakes_below_from`): gone below, asleep, and `wear ship` and a guess at the Renard
    given through the page's door, each refused him from his cabin as that build refused it.
    The door asks `from_his_cot` of such a tick and is told no, as the game is, so nothing of
    the door's reading is other than it was: replayed by either road the log is the play's."""
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.ui.server import Driver
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/encounter.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.wakes_below_from = 10**9  # played under the rule before
    w.needs.listen(lambda e: None)
    d = Driver(w)
    d.hold()
    w.run(3900)
    cap = w.people.captain
    assert d.submit("go below").kind != "order.rejected"
    d.submit("sleep")
    assert cap.needs.asleep
    assert not w.needs.from_his_cot("captain")
    w.run(180)
    for words in ("wear ship", "chase the Renard"):
        refused = d.submit(words)
        assert refused.kind == "order.rejected" and "You are in the cabin" in refused.text
        d.submit("sleep")
        w.run(60)
    data = json_of_a_build_before(w.save())
    by = {"transcript": replay.BY_TRANSCRIPT, "acts": replay.BY_ACTS}[road]
    copy = replay.replay(data, ship_factory, road=by)
    assert copy.log.digest() == w.log.digest()
    assert copy.people.captain.where == cap.where
    assert bool(copy.people.captain.needs.asleep) == bool(cap.needs.asleep)


def json_of_a_build_before(data: dict) -> dict:
    """A save of a build from before the mark: what it did not write, taken out."""
    import json

    data = json.loads(json.dumps(data))
    assert data.pop("wakes_below_from") is not None
    for entry in data["inputs"]:
        entry.pop("slept", None)
    return data


def _a_visitor_asks(third: str, lines: tuple[str, ...]) -> tuple[Any, ...]:
    """The Lynx's captain, a station held, gone aboard the player's frigate in his boat, a third
    frigate called `third` lying by whose name no deck has had; each line given at his station's
    door there: (the answers, the lines the log has since, the acts journaled since, the game)."""
    from freesail.agents import Fake, Harness, SamplingPolicy, tools
    from freesail.agents.agent import captain as captain_station
    from freesail.agents.model import Reply
    from tests.test_visitor_ashore import _run_until, at_falmouth

    w, lynx = at_falmouth()
    made = w.world_order(
        f'ship: a frigate "{third}" of Britain at 50 9.5 N 5 2.0 W, bound for Brest'
    )
    assert made.data.get("result") == "done", made.text
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    quiet = Fake([lambda last, turns: Reply()], loop=True)
    h = Harness(lynx, captain_station(policy, world=lynx), quiet)
    h.start()
    lynx.submit("send the boat to the frigate with the captain", actor="the captain")
    _run_until(w, lambda: h.visiting, 2.0)
    assert h.world.ship is w.ship and third in {v.name for v in w.vessels.vessels}
    logged, acts = len(w.log), len(w.station_acts)
    answers = [
        str(tools.call(h.world, h.station.name, "submit_order", {"text": line})) for line in lines
    ]
    kept = [{k: v for k, v in e.items()} for e in w.station_acts[acts:]]
    return answers, [(e.kind, e.text) for e in list(w.log)[logged:]], kept, w


def test_a_visitors_question_by_a_name_his_deck_has_not_had_is_answered_as_of_no_ship():
    """Carried fault 175, met on the join with the ships' line (25 December): a visitor aboard
    another ship asked `what is the bearing of the Fly`, a frigate lying by whose name no deck had
    had, and was told her bearing, where a name of no ship was told `not in sight`. The door read
    his question as refused him by his place, as an order of her deck is, so that the two readings
    agreed and it was no guess; the game answers a question before that check
    (`orders.sails.named` reads it so now). The same sea with the third ship called otherwise is
    the measure: the answers, the log and the journal alike."""
    lines = ("what is the bearing of the Fly", "give chase to the Fly", HIS_OWN)
    there, log_there, acts_there, w = _a_visitor_asks("Fly", lines)
    absent, log_absent, acts_absent, _w = _a_visitor_asks("Zyx", lines)
    assert there == absent, (there, absent)
    assert there[0] == "The bearing of the Fly: not in sight.", there[0]
    assert "a visitor aboard another ship gives no order of her deck" in there[1], there[1]
    assert log_there == log_absent
    assert acts_there == acts_absent
    # and she is there to be found: her own deck's captain is refused the name as a guess
    _given, guess = sail_keys.door_order(w, lines[0], "the captain")
    assert guess is not None and "Nothing in sight answers to 'fly'" in guess
    # A MAN NAMES HIS OWN SHIP WHEREVER HE STANDS (the lead's ruling of 25 December, 19:57 UTC):
    # the Lynx's captain, aboard the frigate, is told the Lynx's bearing by her name, which is
    # his own knowledge and not the deck's...
    assert re.fullmatch(r"The bearing of the Lynx: [A-Z][A-Za-z ]* \(\d+°\)\.", there[2]), there[2]
    # ...and the frigate's own people have no leave by his being aboard: her captain's question
    # by that name is a guess still, at the door and at the page
    _given, guess = sail_keys.door_order(w, HIS_OWN, "the captain")
    assert guess is not None and "Nothing in sight answers to 'lynx'" in guess
    from tests.test_visitor_ashore import typed

    assert typed(w, HIS_OWN).text == "The bearing of the Lynx: not in sight."


HIS_OWN = "what is the bearing of the Lynx"


@pytest.mark.parametrize("door", ["page", "prompt"])
def test_the_player_a_visitor_names_his_own_ship_and_no_other_his_deck_has_not_had(door):
    """The same for the player, aboard the Lynx as a visitor, at the page and at the typed prompt:
    his own frigate by her name is answered him; the third ship, whose name no deck has had, is
    answered as a name of no ship, alike on the sea where she is called otherwise; and an order of
    the Lynx's deck is refused him alike."""
    import io

    from freesail.ui.console import Console
    from freesail.world import movement as M
    from tests.test_visitor_ashore import at_falmouth, typed

    def asks(third: str) -> list[str]:
        w, lynx = at_falmouth()
        w.world_order(f'ship: a frigate "{third}" of Britain at 50 9.5 N 5 2.0 W, bound for Brest')
        w.run(60)
        me = w.people.captain
        M.put_aboard(w, me, lynx)
        assert me.hull == lynx.own.id != me.home and third in {v.name for v in w.vessels.vessels}
        out = io.StringIO()
        console = Console(w, out=out)
        told = []
        for line in ("what is the bearing of the Fly", "give chase to the Fly", MY_OWN):
            if door == "page":
                told.append(typed(w, line).text)
            else:
                at = len(out.getvalue())
                console.handle_line(line)
                told.append(out.getvalue()[at:].strip())
        return told

    there, absent = asks("Fly"), asks("Zyx")
    assert there == absent, (there, absent)
    assert there[0].endswith("The bearing of the Fly: not in sight."), there[0]
    assert "You are a visitor aboard the Lynx" in there[1], there[1]
    assert re.search(r"The bearing of the Amazon: [A-Z][A-Za-z ]* \(\d+°\)\.$", there[2]), there[2]


MY_OWN = "what is the bearing of the Amazon"
