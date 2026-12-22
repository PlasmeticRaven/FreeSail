"""The sails' keys and the names a person can say (the lead's nudges 290 and 291).

The browser plan `boat-and-visitor` put a merchant brig "X" on the sea by the owner's world
order and had the player, in his launch four cables off, say `come alongside the X`. With the
keys in, the door refused it. By the lookout's own rule that was right: within
`ships.MADE_OUT_NM` (a mile and a half) a sail is made out for what she is and whose (here "a
merchant brig, deep laden ... British colours"), and the deck learns her name only by a hail,
the private signal answered right, or a consort's pendant (`Lookout._identify`; her colours give
her nation, never her name). So the keys stand, and these tests hold what the game gives instead:

1. From the launch she is named as her lookout makes her out (`the brig`, `the merchant brig`,
   her bearing, `the sail to windward`), and her people's words for her are those, never her
   name nor her id (`boats.called`).
2. A name the deck has not had is refused in the very words of a name nothing in sight answers to,
   the strangers listed in words, at the page's door and in the game alike: the words quoted in
   one form whatever order said them (`lookout.quoted_words`), and a refusal never promises a list
   it does not give.
3. A key that no longer answers (she was lost and raised again) is refused the same way (nudge
   291, (a)).
4. A ship given the player in play (the director's appointment names her) is his to name.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from freesail import units
from freesail.api import sail_keys
from freesail.physics.oars import oars_of
from freesail.ui.server import Driver
from freesail.world.geo import destination
from freesail.world.lookout import Lookout, name_had, quoted_words, read_sail_words
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from tests.test_brains import put, world_at

ROOT = Path(__file__).resolve().parents[1]
FALMOUTH = ROOT / "tests" / "browser_plans" / "scenarios" / "frigate-falmouth.yaml"
SALT = "00112233445566778899aabbccddeeff"


def _brig_off_the_launch(to_the_boat: bool = True) -> tuple[Any, Driver, Any]:
    """The plan's own scene: the frigate at anchor in Falmouth, the merchant brig X put on the
    sea four cables off and hove to, the player down into the launch and her lookout's first
    look at the minute's turn (a hull made in play looks first before her sea is hers: see the
    report), all at the page's door; or the frigate's deck with the boat at the booms."""
    sf = load_scenario(FALMOUTH)
    w = make_scenario_world(sf)
    begin(w, sf)
    w.__dict__["sail_salt"] = SALT
    d = Driver(w)
    d.hold()
    d.submit("let go the anchor")
    w.run(300)
    for words in (
        'world: ship: a merchant brig "X" of Britain at 50 9.6 N 5 2.0 W, bound for Falmouth',
        'world: ship "X": intent bound for Falmouth',
    ):
        assert d.submit(words).kind == "world.order"
    w.run(61)
    assert d.submit('world: ship "X": order heave to for a watch').kind == "world.order"
    w.run(60)
    if to_the_boat:
        assert d.submit("go to the boat").kind == "person.aboard"
    w.run(60)
    return w, d, w.vessels.find("X")


def test_the_words_a_refusal_quotes_are_in_one_form():
    assert quoted_words("the Brig-Sloop") == "brig sloop"
    assert quoted_words("a cutter") == quoted_words("an  Cutter") == "cutter"
    assert quoted_words('"the X"') == "x"
    assert quoted_words("ship-99") == "ship 99"
    assert quoted_words("sail-0a1b2c3d") == "sail 0a1b2c3d"


def test_a_refusal_never_promises_a_list_it_does_not_give():
    """The words "the strangers are listed" promised a list and gave none (package 97's tidy,
    and the plan's refusal from the launch): with no sail in sight it says so, and with no
    world to list them from it promises nothing."""
    look = Lookout(None)
    w = world_at(49.5, -5.5)
    w.run(60)
    assert look.sail_refusal("the X", 0.0, w) == (
        "Nothing in sight answers to 'x'; no sail is in sight."
    )
    assert look.sail_refusal("the X", 0.0, None) == "Nothing in sight answers to 'x'."


def test_a_sail_is_named_to_leeward_or_to_windward_of_us():
    said = read_sail_words("the sail to leeward")
    assert said is not None and said.ward == "leeward" and said.name == "" and not said.kind
    said = read_sail_words("the brig on the windward bearing S")
    assert said is not None and said.ward == "windward" and said.kind == ("brig",)
    assert read_sail_words("the brig on the larboard bow").ward is None


def test_from_the_launch_she_is_named_as_her_lookout_makes_her_out_and_never_by_her_name():
    """Nudge 290: the launch four cables from the brig X, made out to the last level and not
    spoken. `the strangers` lists her in words; `come alongside the X` is refused at the page's
    door as `come alongside the Q` is refused by the game, word for word; the sail to windward
    (the wind at SW) and the brig are taken, and her people's answer names her as they make her
    out, the coxswain's mark her own id."""
    w, d, x = _brig_off_the_launch()
    boat = w.hulls[w.followed]
    assert boat.lookout.made_out(x.id) == 3 and not sail_keys.name_known(w, x)
    strangers = d.submit("the strangers").text
    brig = "a merchant brig right ahead, bearing S by E, distant four cables"
    assert brig in strangers, strangers
    assert "X" not in strangers.replace("Xmas", "") and x.id not in strangers
    assert sail_keys.KEY_RE.search(strangers) is None  # words a person reads, not keys
    guessed = d.submit("come alongside the X")
    unknown = d.submit("come alongside the Q")
    assert guessed.kind == unknown.kind == "order.rejected"
    assert "the strangers: a frigate" in unknown.text and "a merchant brig" in unknown.text
    assert guessed.text.replace("the X", "the Q").replace("'x'", "'q'") == unknown.text
    e = d.submit("come alongside the sail to windward")
    assert e.kind == "boat.alongside", e.text
    assert e.text.startswith("Pulling for the merchant brig, four cables off;"), e.text
    mark = oars_of(boat.ship).pulling_for
    assert mark.get("hull") == x.id and mark.get("name") == "the merchant brig", mark
    assert "X" not in e.text and x.id not in e.text


def test_the_brig_by_her_kind_and_her_bearing_from_the_launch():
    w, d, x = _brig_off_the_launch()
    for words in ("come alongside the brig", "pull for the merchant brig bearing S by E"):
        e = d.submit(words)
        assert e.kind in ("boat.alongside", "boat.oars"), (words, e.text)
        assert "the merchant brig" in e.text and "X" not in e.text, e.text
        mark = oars_of(w.hulls[w.followed].ship).pulling_for
        assert x.id in (mark.get("hull"), mark.get("vessel")), mark


def test_a_key_that_no_longer_answers_is_refused_as_any_name_nothing_answers_to():
    """Nudge 291, (a): her key lasts while she is held in sight; lost and raised again she has
    a new one, and an order naming the old one is refused in the words of a name nothing in
    sight answers to, at the page's door (test 4's far brig of `tests/test_sail_keys.py`)."""
    w = world_at(49.5, -5.5)
    w.__dict__["sail_salt"] = SALT
    w.run(60)
    off = destination(w.position, 180.0, 6.0 * units.NAUTICAL_MILE)  # a far body, in sight
    v = put(
        w,
        "merchant brig",
        "britain",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "bound for Falmouth",
        intent="bound for Falmouth",
        name="Nancy",
    )
    w.run(120)
    old = sail_keys.key_of(w, v.id)
    near = v.position
    v.position = destination(w.position, 180.0, 40.0 * units.NAUTICAL_MILE)
    w.run(120)
    v.position = near
    w.run(120)
    new = sail_keys.key_of(w, v.id)
    assert w.lookout.made_out(v.id) is not None and new != old
    d = Driver(w)
    d.hold()
    stale = d.submit(f"give chase to {old}")
    unknown = d.submit("give chase to sail-ffffffff")
    assert stale.kind == unknown.kind == "order.rejected", stale.text
    assert "Nothing in sight answers to" in unknown.text and "the strangers: " in unknown.text
    assert (
        stale.text.replace(old, "sail-ffffffff").replace(quoted_words(old), "sail ffffffff")
        == unknown.text
    )
    taken = d.submit(f"give chase to {new}")
    assert taken.kind != "order.rejected" and "chase" in taken.text.lower(), taken.text


def test_a_ship_given_the_player_in_play_is_his_to_name():
    """Primer 14: the director's appointment names her to him ("Captain Bowen is appointed to
    the merchant brig Fly"), so that `come alongside the Fly` is his to say at the door."""
    from freesail.world.command import give
    from freesail.world.knowledge import players_person

    w = world_at(49.5, -5.5)
    w.run(60)
    off = destination(w.position, 180.0, 4.0 * units.CABLE)
    v = put(
        w,
        "merchant brig",
        "britain",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "bound for Falmouth",
        intent="bound for Falmouth",
        name="Fly",
    )
    w.run(120)
    assert not name_had(w, v, sail_keys.observer_of(w)) and not sail_keys.name_known(w, v)
    give(w, v, players_person(w), by="the director")
    assert name_had(w, v, sail_keys.observer_of(w)) and sail_keys.name_known(w, v)
    _given, guess = sail_keys.door_order(w, "make out the Fly")
    assert guess is None


def _served_names(sent: list[dict[str, Any]], words: tuple[str, ...]) -> list[str]:
    from tests.test_sail_keys import _strings, _word

    rx = [_word(w) for w in words]
    return [t for m in sent for _p, t in _strings(m) if any(r.search(t) for r in rx)]


def test_the_boat_sent_to_a_brig_never_spoken_names_her_as_the_deck_makes_her_out():
    """My reader's finding 3: `send the boat to the brig with the master` answered "The launch
    away for the X with Mr Harvey", and her lines said "alongside the X" and "Mr Harvey went
    aboard the X", of a brig made out and never spoken. Every line served, and the reading of the
    boat, name her as the deck makes her out, through the whole errand."""
    w, d, x = _brig_off_the_launch(to_the_boat=False)
    assert not sail_keys.name_known(w, x)
    sent: list[dict[str, Any]] = []
    d.add_listener(sent.append)
    e = d.submit("send the boat to the brig with the master")
    assert e.kind != "order.rejected", e.text
    readings = []
    for _ in range(40):
        d.tick(30)
        readings.append(d.submit("the boat").text)
    told = " ".join(str(m) for m in sent)
    assert "away for the merchant brig" in told and "alongside the merchant brig" in told
    assert "went aboard the merchant brig" in told
    assert any("merchant brig" in r for r in readings), readings[:3]
    assert _served_names(sent, ("X", x.id)) == [] and "X" not in e.text
    assert not [r for r in readings if " X" in r or x.id in r], readings[:3]


def test_a_brig_with_no_captain_of_her_own_is_refused_in_her_peoples_words():
    """My reader's finding 4: from the launch, `come alongside the brig` of a brig with no
    captain of her own answered in the owner's words, her name and all ("Nancy has no captain of
    her own to be seated for ..."). Refused as her people name her."""
    from tests.test_brains import put

    w = world_at(49.5, -5.5)
    w.__dict__["sail_salt"] = SALT
    w.run(60)
    off = destination(w.position, 180.0, 4.0 * units.CABLE)
    v = put(
        w,
        "merchant brig",
        "britain",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "bound for Falmouth",
        name="Nancy",
    )
    w.run(120)
    d = Driver(w)
    d.hold()
    d.submit("heave to")
    assert d.submit("go to the boat").kind == "person.aboard"
    w.run(90)
    e = d.submit("come alongside the brig")
    assert e.kind == "order.rejected" and "Nancy" not in e.text and v.id not in e.text, e.text
    assert "The merchant brig has no captain of her own to receive a visitor" in e.text, e.text


def test_a_name_had_is_a_whole_word_of_what_is_made_out_and_the_players_own():
    """My reader's findings 7 and 8: a brig named the Ant, made out as "a merchant brig", was
    counted as named ("merch-ant"); and a ship given the player would have been named to another
    hull's station. A whole word; and the player's decks alone."""
    from freesail.world.command import give
    from freesail.world.knowledge import players_person
    from tests.test_brains import put

    w = world_at(49.5, -5.5)
    w.run(60)
    off = destination(w.position, 180.0, 4.0 * units.CABLE)
    v = put(
        w,
        "merchant brig",
        "britain",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "bound for Falmouth",
        intent="bound for Falmouth",
        name="Ant",
    )
    w.run(120)
    assert "merchant" in w.lookout._sail_known[f"sail:{v.id}"]
    assert not name_had(w, v, sail_keys.observer_of(w)) and not sail_keys.name_known(w, v)
    give(w, v, players_person(w), by="the director")
    assert name_had(w, v, sail_keys.observer_of(w))
    assert not name_had(w, v, "some-other-hull")


def test_where_am_i_while_pulling_for_the_brig_names_her_as_her_people_do():
    """My reader's finding 9: `where am I` said "pulling for the ship" while she pulled for the
    brig; it says what she pulls for, as her people name her."""
    _w, d, _x = _brig_off_the_launch()
    assert d.submit("come alongside the brig").kind == "boat.alongside"
    here = d.submit("where am I").text
    assert "pulling for the merchant brig" in here and "X" not in here, here


def test_where_am_i_in_an_older_save_pulling_for_another_ship_says_no_none():
    """The lead's nudge 300: a game saved before the marks had names, with the boat pulling for
    another ship, was answered "pulling for None"."""
    w, d, _x = _brig_off_the_launch()
    assert d.submit("come alongside the brig").kind == "boat.alongside"
    boat = w.hulls[w.followed]
    del oars_of(boat.ship).pulling_for["name"]  # as the older save holds the mark
    here = d.submit("where am I").text
    assert "pulling for the ship" in here and "None" not in here, here


def test_a_hail_to_the_brig_to_leeward_is_hers_and_the_rest_is_said_to_her():
    """The lead's nudge 300: primer 15 names a sail's side by the wind among the clauses that
    narrow her, and a hail without a colon did not count it one: the words after the clause were
    lost with it."""
    from freesail.orders import sails
    from freesail.orders import signals as S

    w = world_at(49.5, -5.5)  # the wind at W
    w.run(60)
    for name, bearing in (("Nancy", 95.0), ("Sally", 265.0)):
        off = destination(w.position, bearing, 3.0 * units.CABLE)
        put(
            w,
            "merchant brig",
            "britain",
            {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
            "bound for Falmouth",
            intent="bound for Falmouth",
            name=name,
        )
    w.run(120)
    for ward, name in (("leeward", "Nancy"), ("windward", "Sally")):
        her = w.vessels.find(name)
        for line in (
            f"hail the brig to {ward}: what ship is that?",
            f"hail the brig to {ward} what ship is that?",
        ):
            assert S.sail_words(w.ship, line, "hail") == f"the brig to {ward}", line
            assert sails.named(w.ship, line) == [her.id], line
