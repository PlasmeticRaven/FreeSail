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
5. **A standing order** is judged by the words that stand where its orders take a sail's name.
"""

from __future__ import annotations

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
    return sail_keys.refused(w, line, guess) if guess is not None else w.submit(given)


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
    w, _a, b = _two_like()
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


def test_an_order_that_would_go_to_the_other_is_refused_and_says_two_sail_answer():
    """Two brigs on one bearing at like distances: the lookout's fullest words for the farther
    find the nearer. The order is not given to her; it is refused, the log and the journal
    unmoved, and no name or id is in the words."""
    w, a, b = _two_like(1.0, 1.5)
    log, journal = len(w.log), len(w.journal)
    for verb, form in KEYED.items():
        line, guess = _given(w, form, a)
        assert guess is None and sails.named(w.ship, line) == [a.id], verb
        line, guess = _given(w, form, b)
        assert guess is not None and guess.startswith("Two sail in sight answer to "), (verb, line)
        assert not re.search(rf"{a.name}|{b.name}|{a.id}|{b.id}", guess), guess
    assert (len(w.log), len(w.journal)) == (log, journal)
    # said to a person, the words are his to make of what he can
    line, guess = _given(w, "say to the master: keep an eye on {}", b)
    assert guess is None and line.startswith("say to the master: keep an eye on the merchant brig")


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


def test_a_standing_order_is_judged_where_its_orders_take_a_sails_name():
    w, a, _b = _two_like()
    key = sail_keys.key_of(w, a.id)
    for line in (
        'standing order "x": at sunset then chase the Quorra',
        'standing order "x": at sunset then set the jib; make out the Quorra',
        f'standing order "x": at sunset then chase {a.id}',
    ):
        given, guess = sail_keys.door_order(w, line)
        assert guess is not None and guess.startswith("Nothing in sight answers to"), line
    # by her key: her words now would be another sail's by sunset
    line = f'standing order "x": at sunset then chase {key}'
    given, guess = sail_keys.door_order(w, line)
    assert guess is not None and guess.startswith("A standing order cannot name a sail"), given
    assert "Quorra" not in guess and a.id not in guess
    # in words to a person, the lookout's words for her
    line = f'standing order "x": at sunset then tell the master: look for {key}'
    given, guess = sail_keys.door_order(w, line)
    assert guess is None and "look for the merchant brig" in given and key not in given
