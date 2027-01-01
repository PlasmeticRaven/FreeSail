"""An order by a sail's key goes to her or to none, whatever her rig (the lead's nudge 340).

The keys' third reading found an order by key still given to another sail. The game has set
phrases that hold a rig (`chase the brig`, `make out the cutter`, `come alongside the ship`), and
the door, which put a key into the lookout's words for her, read the rig as the verb's: the words
left named no sail, and the check that they found the key's own was passed over. The like sail the
tests used were near enough to be made out "a merchant brig", which is in no set phrase. Held here:

1. **Pairs made out as every kind the lookout has a word for**, one beyond the other and all but on
   one bearing: every verb that takes a sail, by each one's key, from the deck and from the boat,
   finds her or is refused, and never finds the other. Every ship of `world.ships.DESCRIPTIONS`
   answers to her key by every verb where no other lies near her.
2. **At every door** (the page, the console, a model's tool) the ship ordered is the key's own.
3. **In the book**, a key in those phrases is judged as in any other.
4. **The door refuses a ship not the key's own whether or not it saw where the key stood**: a verb
   whose words are read short in the table is refused and not obeyed.
5. **A sheet of standing orders drafted in a book** is judged line by line as the standing orders
   it is, in the short form too, and one that is refused is neither drafted nor posted.
6. **A name is the ship's the deck knows by it**: a sail in sight that has given a name is ordered
   by it in the words typed, whatever ship out of sight is called so in truth; the name of a mark,
   a town or a person aboard is theirs, whatever ship is called so.
"""

from __future__ import annotations

import re
from io import StringIO
from types import SimpleNamespace
from typing import Any

import pytest

from freesail import units
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN
from freesail.api import sail_keys
from freesail.orders import sails
from freesail.orders.port import _boat_to_ship
from freesail.orders.signals import _HAIL, _a_sails_word, hail_parts
from freesail.orders.vocabulary import load_vocabulary
from freesail.ui.console import Console
from freesail.ui.server import Driver
from freesail.world import boats, movement
from freesail.world import signals as S
from freesail.world.geo import destination
from freesail.world.ships import DESCRIPTIONS
from tests.test_brains import put, world_at
from tests.test_sail_keys_named import _brig_off_the_launch
from tests.test_sail_keys_orders import (
    FAR_NM,
    IN_THE_BOAT,
    KEYED,
    NEAR_NM,
    OTHERS,
    _at_the_page,
    _brig,
    _gives_her_name_as,
    _sea,
)

SAY = {"hail": "hail {}: what ship is that?", "say to": "say to {}, what ship is that?"}
DECK, BOAT = {**KEYED, "say to": SAY["say to"]}, {**IN_THE_BOAT, **SAY}
# each ship, what the lookout makes her out to be from the deck and from the boat at these cables,
# and the cables: near enough to be known for her rig (the second frigate for her rate) and too far
# for her trade
KINDS = {
    "cutter": ("cutter", "a cutter", 8, 16),
    "merchant brig": ("merchant brig", "a brig", 20, 26),
    "brig-sloop": ("brig-sloop", "a brig", 20, 26),
    "schooner": ("schooner", "a schooner", 20, 26),
    "frigate far off": ("frigate", "a ship", 20, 30),
    "frigate": ("frigate", "a frigate", 10, 15),
    "sixty-four": ("sixty-four", "a ship of the line", 20, 30),
}


def _pair(kind: str, near: float, far: float, boat: bool = False) -> tuple[Any, list[Any]]:
    """Two of a kind off the quarter, eight degrees apart and one beyond the other."""
    w = world_at(49.5, -5.5)
    w.run(60)
    pair = [_ship(w, kind, OTHERS[i], b, c) for i, (b, c) in enumerate(((172, near), (180, far)))]
    w.run(120)
    if boat:
        assert w.submit("go to the boat").kind == "person.aboard"
        w.run(90)
    return w, pair


def _cutters_alike() -> tuple[Any, list[Any]]:
    """Two cutters, one a little beyond the other, for whom the lookout has the very same words,
    quarter, bearing and distance: where any of them differs, a sail said in his words is the one
    he says so, and there is nothing to refuse."""
    near = KINDS["cutter"][2]
    for off, far in ((o, f) for f in (1.04, 1.08, 1.12, 1.16) for o in (0.0, 5.0, -5.0)):
        w = world_at(49.5, -5.5)
        w.run(60)
        lie = ((168.75 + off, near), (168.75, near * far))
        pair = [_ship(w, "cutter", OTHERS[i], b, c) for i, (b, c) in enumerate(lie)]
        w.run(120)
        seen = {i["id"]: i["words"] for i in w.readings["strangers"]["items"]}
        judged = {str(s.feature.modern): s.judged_m for s in w.lookout.sightings}
        a, b = (v.id for v in pair)
        if seen[a] == seen[b] and judged[a] < judged[b]:
            return w, pair
    raise AssertionError("the two were never alike")


def _ship(w: Any, kind: str, name: str, bearing: float, cables: float) -> Any:
    off = destination(w.position, bearing, cables * units.CABLE)
    at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
    return put(w, kind, "britain", at, "bound for Falmouth", name=name)


def _by_her_key(w: Any, form: str, v: Any) -> str | None:
    """What a key's order comes to: None where it is refused at the door, else the one ship the
    game's own search finds by the words it is given."""
    line, guess = sail_keys.door_order(w, form.format(sail_keys.key_of(w, v.id)))
    if guess is not None:
        assert guess.startswith("Two sail in sight answer to "), guess
        return None
    (found,) = sails.named(w.ship, line)
    return found


# ---------------------------------------------------------------------------
# 1: pairs of every kind, and every kind alone
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("boat", [False, True], ids=["from the deck", "from the boat"])
@pytest.mark.parametrize("kind", KINDS)
def test_a_pair_of_a_kind_each_ordered_by_her_key_and_never_the_other(kind, boat):
    ship, made_out, near, far = KINDS[kind]
    w, (a, b) = _pair(ship, near, far, boat)
    items = {i["id"]: i["words"] for i in w.readings["strangers"]["items"]}
    assert all(items[v.id].startswith(f"{made_out} ") for v in (a, b)), items
    for verb, form in (BOAT if boat else DECK).items():
        for v in (a, b):
            assert _by_her_key(w, form, v) == v.id, (verb, v.name)  # near or far, always hers


def test_every_kind_of_ship_is_found_by_her_key_for_every_order():
    """The lookout's words for each kind of ship the game has are words every order takes: a
    chasse-marée's were found by none, and a polacre, a tartane and a bilander were hailed by
    nobody."""
    kinds = list(DESCRIPTIONS)
    for four in (kinds[i : i + 4] for i in range(0, len(kinds), 4)):  # one to a quarter
        w = world_at(49.5, -5.5)
        w.run(60)
        ships = [_ship(w, k, OTHERS[i], 45.0 + 90.0 * i, 14.0) for i, k in enumerate(four)]
        w.run(60)
        for kind, v in zip(four, ships, strict=True):
            for verb, form in DECK.items():
                assert _by_her_key(w, form, v) == v.id, (kind, verb)


def test_a_hail_takes_every_rig_the_lookout_says():
    for kind, d in DESCRIPTIONS.items():
        assert _a_sails_word(d["rig"]), kind
        assert _a_sails_word(d["what"].split(",")[0]), kind


@pytest.mark.parametrize("said", ["the ship of the line", "the ship of war", "the ship"])
def test_a_ship_of_the_line_is_hailed_whole_with_no_colon_after_her(said):
    """'the ship', of 'the ship of the line', is our own ship to a boat: the hail went to her, with
    'of the line, what ship is that' as the words called."""
    w, _pair_ = _pair("sixty-four", 20, 30, boat=True)
    for clause in ("", " on the starboard quarter"):
        m = _HAIL.match(f"hail {said}{clause} what ship is that")
        assert hail_parts(w.ship, m) == (f"{said}{clause}", "what ship is that")


def test_the_words_of_an_order_have_the_rig_of_its_set_phrase():
    """Every set phrase of a verb in the table that ends in a sail's word: the words the door
    judges have it, as the order's own reading has."""
    w, _pair_ = _pair("cutter", 8, 16)
    after = "on the larboard quarter bearing S"
    held = 0
    for verb, spec in load_vocabulary().verbs.items():
        for phrase in (verb, *spec.synonyms) if verb in ("give chase", "make her out") else ():
            m = re.search(r"\bthe (brig|cutter|schooner|ship|frigate|sail|stranger)$", phrase)
            if m is not None:
                held += 1
                (words,) = sails.words_of(w.ship, f"{phrase} {after}")
                assert words.lower() == f"the {m[1]} {after}".lower()
    assert held >= 14
    boat, _pair_ = _pair("frigate", 20, 30, boat=True)
    line = f"come alongside the ship {after}"
    assert [x.lower() for x in sails.words_of(boat.ship, line)] == [f"the ship {after}".lower()]


def test_an_article_typed_before_a_key_goes_with_it():
    """`chase the KEY` was given, and logged, as 'chase the the cutter'."""
    w, (near, _far) = _pair("cutter", 8, 16)
    key = sail_keys.key_of(w, near.id)
    line, guess = sail_keys.door_order(w, f"chase the {key}")
    assert guess is None and "the the" not in line
    assert (line, None) == sail_keys.door_order(w, f"chase {key}")


# ---------------------------------------------------------------------------
# 2 and 3: at every door, and in the book
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("verb", ["chase {}", "make out {}"])
def test_at_every_door_the_farther_cutter_by_her_key_is_not_the_nearer(verb, monkeypatch):
    """With no word for the farther of two alike (`lookout.RANKS`), she is refused at each."""
    from freesail.world import lookout

    w, (a, b) = _cutters_alike()
    monkeypatch.setattr(lookout, "RANKS", {})
    line = verb.format(sail_keys.key_of(w, b.id))
    d, out = Driver(w), StringIO()
    d.hold()
    monkeypatch.setattr(d, "emit_snapshot", lambda: None)
    log, journal = len(w.log), len(w.journal)
    assert "Two sail in sight answer to 'the cutter" in d.submit(line).text
    Console(w, out=out).handle_line(line)
    assert "Two sail in sight answer to 'the cutter" in out.getvalue()
    from tests.test_director import seat_captain

    seat_captain(w)
    told = str(T.call(w, CAPTAIN, "submit_order", {"text": line}))
    assert "Two sail in sight answer to 'the cutter" in told, told
    assert len(w.journal) == journal
    assert not [e for e in list(w.log)[log:] if e.kind in ("helm.set", "lookout.made_out")]
    near = d.submit(verb.format(sail_keys.key_of(w, a.id)))
    assert str(near.data["id"]).removeprefix("sail:") == a.id, near.text


@pytest.mark.parametrize("kind", KINDS)
def test_a_key_in_the_book_is_judged_in_every_phrase(kind):
    ship, made_out, near, far = KINDS[kind]
    w, pair = _pair(ship, near, far)
    for verb, form in KEYED.items():
        for v in pair:
            line = 'standing order "x": every glass then '
            line += form.format(sail_keys.key_of(w, v.id))
            _given, guess = sail_keys.door_order(w, line)
            assert guess is not None and guess.startswith("A standing order cannot name"), verb
            assert made_out.removeprefix("a ") in guess, guess


# ---------------------------------------------------------------------------
# 4: whatever the table reads
# ---------------------------------------------------------------------------


def test_a_ship_not_the_keys_own_is_refused_though_the_keys_place_was_not_seen(monkeypatch):
    """The table read short, as it was: the finding is right and the words are not (and with no
    word for the farther of two alike, by which she is hers now: `lookout.RANKS`)."""
    from freesail.world import lookout

    w, (a, b) = _cutters_alike()
    monkeypatch.setattr(lookout, "RANKS", {})
    monkeypatch.setitem(sails._FINDERS, "give chase", (lambda ship, order: [], sails._chase))
    assert _by_her_key(w, "chase {}", b) is None
    assert _by_her_key(w, "chase {}", a) == a.id


# ---------------------------------------------------------------------------
# 5: a book drafted
# ---------------------------------------------------------------------------

DRAFTS = (
    'draft a book "n": standing order "a": every glass then {}',
    'draft a book "n": "a": every glass then {}',
    'draft a sheet "n": "a": at sunset then take in the royals; "b": every glass then {}',
    'write a book "n": standing order "a": every glass then take in the royals; {}',
)


@pytest.mark.parametrize("draft", DRAFTS)
def test_a_drafted_sheet_is_judged_as_the_standing_orders_it_is(draft):
    """A key of no sail, and a key of a sail the deck knows by no name, are refused in a sheet
    as in a standing order, and nothing is written. A NAME or an id the deck has not had is no
    longer refused here (carried fault 175): the sheet is drafted as typed, as one naming no
    ship is, in the same words, and its orders are judged when they fire."""
    w = _sea(("Quorra",), NEAR_NM)
    (v,) = [x for x in w.vessels.vessels if x.name == "Quorra"]
    key = sail_keys.key_of(w, v.id)
    log, journal = len(w.log), len(w.journal)
    e = _at_the_page(w, draft.format("chase sail-00000000"))
    assert e.kind == "order.rejected" and "Nothing in sight answers to" in e.text, e.text
    e = _at_the_page(w, draft.format(f"chase {key}"))
    assert "A standing order cannot name a sail the deck knows by no name" in e.text, e.text
    assert "Quorra" not in e.text
    assert (len(w.log), len(w.journal)) == (log, journal)
    assert "There is no book 'n'" in _at_the_page(w, 'post the book "n"').text
    # a name not had, and her id: drafted as typed, in the words a name of no ship is drafted in
    for words in ("chase the Quorra", "make out the Quorra", f"chase {v.id}"):
        a, b = _sea(("Quorra",), NEAR_NM), _sea(("Zuleka",), NEAR_NM)
        ours, theirs = _at_the_page(a, draft.format(words)), _at_the_page(b, draft.format(words))
        assert ours.kind == theirs.kind == "book.drafted", (ours.text, theirs.text)
        assert ours.text == theirs.text, words
    # a name had, by her key or as typed, is drafted and posted as the name
    _gives_her_name_as(w, v, "Quorra")
    assert _at_the_page(w, draft.format(f"chase {key}")).kind == "book.drafted"
    (book,) = w.books.items
    assert book.lines[-1].endswith("chase the Quorra") and key not in str(book.lines)
    assert _at_the_page(w, 'post the book "n"').kind == "book.posted"


def test_a_note_and_a_manifest_are_words_and_no_orders():
    """The ship's papers say what they like of a ship: nothing acts on them."""
    w = _sea(("Quorra",), NEAR_NM)
    for line in (
        'draft a book "p": We spoke the Quorra at noon; "a": every glass then chase the Quorra',
        'draft a book "q": buy 20 tons of tin; sell 10 tons of salt',
    ):
        assert sail_keys.door_order(w, line) == (line, None)
        assert _at_the_page(w, line).kind == "book.drafted"


def test_a_key_gone_stale_is_not_taken_into_the_book():
    w = _sea(("Quorra",), NEAR_NM)
    (v,) = [x for x in w.vessels.vessels if x.name == "Quorra"]
    key = sail_keys.key_of(w, v.id)
    v.done = True
    w.run(120)
    assert sail_keys.in_sight_by_key(w, key) is None
    for form in ('standing order "z": at sunset then {}', DRAFTS[1]):
        e = _at_the_page(w, form.format(f"chase {key}"))
        assert e.kind == "order.rejected" and "Nothing in sight answers to" in e.text, e.text
    words = f'standing order "z": at sunset then tell the master: I miss {key}'
    assert _at_the_page(w, words).kind == "standing.given"  # words to a person are his


# ---------------------------------------------------------------------------
# 6: whose name it is
# ---------------------------------------------------------------------------


def test_a_name_a_sail_in_sight_has_given_is_hers_in_the_words_typed(monkeypatch):
    """A stranger has called herself the Nancy. With a true Nancy forty miles off the door put her
    rig into the order for the name, so that the answer told there was one. The order is hers, and
    the words are those typed; with the true one in sight too, nearer and not named, the order is
    still hers whose name the deck has."""
    texts = []
    for liar_nm, true_nm in ((0.4, None), (0.4, FAR_NM), (0.8, 0.2)):
        w = world_at(49.5, -5.5)
        w.run(60)
        liar = _brig(w, "Zuleka", 180.0, liar_nm)
        if true_nm is not None:
            _brig(w, "Nancy", 90.0, true_nm)
        w.run(120)
        _gives_her_name_as(w, liar, "Nancy")
        if true_nm == 0.2:
            off = {str(s.feature.modern): s.distance_m for s in w.lookout.sightings}
            assert off["ship-2"] < off[liar.id]  # the true one the nearer
        for form in (*KEYED.values(), SAY["say to"]):
            line = form.format("the Nancy")
            assert sail_keys.door_order(w, line) == (line, None)
            assert sails.named(w.ship, line) == [liar.id], (true_nm, line)
        with monkeypatch.context() as m:  # with a table aboard, as `test_the_private_signal_...`
            m.setattr(S, "table_of", lambda world: object())
            m.setattr(S, "held_tables", lambda world: {"france": object()})
            assert sails.named(w.ship, "show the private signal to the Nancy") == [liar.id]
        sent = _boat_to_ship(w, "send the boat", "to the Nancy with the master")
        assert sent is not None and sent[0].id == liar.id
        if true_nm != 0.2:
            texts.append(
                [
                    _at_the_page(w, form.format("the Nancy")).text
                    for verb, form in KEYED.items()
                    if verb != "send the boat"
                ]
            )
        assert w.submit("go to the boat").kind == "person.aboard"
        w.run(90)
        for form in BOAT.values():
            line = form.format("the Nancy")
            assert sail_keys.door_order(w, line) == (line, None)
            assert sails.named(w.ship, line) == [liar.id], (true_nm, line)
    assert texts[0] == texts[1]


@pytest.mark.parametrize("nm", [FAR_NM, NEAR_NM], ids=["out of sight", "in sight, not named"])
def test_the_name_of_a_town_or_a_person_aboard_is_theirs(nm):
    """`where is Falmouth` told a stranger's true name and her bearing; `say to Pearce: well
    done` was refused, and hailed a ship on the trunk."""
    lines = (
        "where is Falmouth",
        "the bearing of Falmouth",
        "take a bearing of Falmouth",
        "send the boat to Falmouth",
        "send the boat to Falmouth with the master",
        "say to Pearce: well done",
        "say to Pearce well done",
        'standing order "x": at sunset then send the boat to Falmouth',
    )
    a, b = _sea(("Falmouth", "Pearce"), nm), _sea(OTHERS[:2], nm)
    assert a.people.find("Pearce") is not None
    for line in lines:
        ours, theirs = _at_the_page(a, line), _at_the_page(b, line)
        assert (ours.kind, ours.text) == (theirs.kind, theirs.text), line
    assert "Falmouth: not in sight" in _at_the_page(a, lines[0]).text


def test_a_ship_known_by_a_towns_name_is_still_ordered_by_it():
    w = _sea(("Falmouth",), NEAR_NM)
    (v,) = [x for x in w.vessels.vessels if x.name == "Falmouth"]
    _gives_her_name_as(w, v, "Falmouth")
    for form in KEYED.values():
        line = form.format("the Falmouth")
        assert sail_keys.door_order(w, line) == (line, None)
        assert sails.named(w.ship, line) == [v.id], line
    assert "Falmouth: not in sight" in _at_the_page(w, "where is Falmouth").text


def test_a_strangers_name_is_not_told_through_a_persons():
    """A brig nobody has spoken, called the Pearce, and Mr Pearce sent to her."""
    w = _sea(("Pearce",), 0.2)
    log = len(w.log)
    e = _at_the_page(w, "send the boat to the brig with Mr Pearce")
    assert e.kind != "order.rejected", e.text
    told = " ".join(x.text for x in list(w.log)[log:]) + str(e.text)
    assert "away for the merchant brig" in told and "the Pearce" not in told, told


def test_a_boat_for_a_ship_with_no_captain_of_her_own_is_refused_in_words():
    """Carried fault 212: `WorldOrderError` came out of the order."""
    w = world_at(49.5, -5.5)
    w.run(60)
    _ship(w, "merchant brig", "Quorra", 180.0, 2.0)
    w.run(60)
    e = _at_the_page(w, "send the boat to the brig with the master")
    assert e.kind == "order.rejected", e.text
    assert "The merchant brig has no captain of her own to receive the boat" in e.text
    assert "Quorra" not in e.text


def test_the_ship_gone_aboard_and_the_boats_mark_are_named_as_the_deck_names_them():
    """Two guards of the last hash that no test held: a person's going aboard, and the coxswain's
    mark in a save from before the marks had names."""
    w, _d, x = _brig_off_the_launch()
    boat = w.hulls[w.followed]
    hers = SimpleNamespace(id=x.id, name="X", vessel=x, position=x.position, ship=None)
    for deck in (w, boat):
        assert movement._aboard_name(w, deck, hers) == "merchant brig"
    for mark in ({"vessel": x.id}, {"hull": x.id}):
        w.hulls.setdefault(x.id, hers)
        _where, said = boats._mark_position(w, boat, mark)
        assert said == "merchant brig", mark
