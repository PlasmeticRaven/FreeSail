"""A ship the deck knows by name keeps the name beside one that has only said it is hers (the
keys' second reading, its shoulds 1 and 2).

A stranger who hails under false colours gives a name of the hail's own list (Hope, Active,
Nancy), and ships of the game are called so too. The finders took a name given and a name truly
had for the same, and the nearest of the two: `burn the prize the Hope` found the cutter who had
said she was the Hope, and the player was told she was no prize of ours. Held here, each scene
played and none of it set by hand:

1. **Our own prize**, taken by `take possession of her`, in our company or parted from us: every
   order of a ship is hers by her name, and the prize's orders do to her what they say.
2. **A consort of our squadron**, in sight or below the horizon: the same.
3. **An order given of a stranger** (chase, engage, take possession, the private signal) goes the
   other way: the guns are never laid on our own ship while another says she is of that name.
4. **A friend by the private signal, and a ship given to the player**, are as sure as a consort.
5. **Of two who have each only said so**, the nearer, whichever says true: the deck cannot tell.
6. **`come alongside`**, by what the boat then does, and by the words it is refused in.
7. **A sail's word before a key** ('hail the sail KEY') goes with the key.
"""

from __future__ import annotations

from typing import Any

import pytest

from freesail import units
from freesail.api import sail_keys
from freesail.orders import sails
from freesail.orders import signals as signal_orders
from freesail.world import boats, lookout
from freesail.world import prizes as P
from freesail.world import signals as S
from freesail.world.command import give
from freesail.world.geo import destination
from freesail.world.knowledge import players_person
from freesail.world.scenarios import load_scenario, make_scenario_world
from tests.test_brains import put, world_at
from tests.test_sail_keys_orders import (
    AT_QUARTERS,
    FAR_NM,
    FROM_THE_TABLE,
    IN_THE_BOAT,
    KEYED,
    _at_the_page,
    _brig,
    _gives_her_name_as,
)

# the orders given of a stranger, or an enemy, and never of a ship of ours
OF_A_STRANGER = ("give chase", "lay her aboard", "take possession of")
CUTTER = ("cutter", "france", "cruise for prizes off the Lizard within 10 miles")


def _forms(stranger: bool) -> dict[str, str]:
    return {v: form for v, form in KEYED.items() if (v in OF_A_STRANGER) == stranger}


def _called_so_too(w: Any, liar: Any, name: str) -> None:
    """The cutter hailed: under British colours she gives a name that is not hers."""
    e = w.submit("hail the cutter: what ship is that?")
    assert e.kind == "hail.answered" and f"The {name} of " in e.data["answer"], e.text
    w.run(61)
    given = w.lookout._sail_ident[f"sail:{liar.id}"]
    assert (given["name"], given["how"]) == (name, "by hail") and liar.name == "Renard"


def _a_prize_and_a_liar(papers: dict[str, str]) -> tuple[Any, Any, Any]:
    """The French brig Hope strikes and is taken; a French cutter comes up under British colours,
    nearer than she, and says that she is the Hope."""
    w = world_at(49.5, -5.5, papers=papers)
    for order in ("set plain sail", "heave to"):
        assert w.submit(order).kind != "order.rejected"
    for order in (
        'ship: a merchant brig "Hope" of France at 49 30 N 5 29.4 W, bound for Brest',
        'ship "Hope": intent bound for Brest',
    ):
        assert w.world_order(order).data["result"] == "done"
    w.run(61)
    assert w.world_order('ship "Hope": order heave to for a watch').data["result"] == "done"
    w.run(60)
    assert w.world_order('ship "Hope": order strike the colours').data["result"] == "done"
    w.run(5)
    assert w.submit("take possession of her").kind == "prize.taken"
    prize = w.vessels.find("Hope")
    off = destination(w.position, 200.0, 2 * units.CABLE)
    at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
    kind, nation, intent = CUTTER
    liar = put(w, kind, nation, at, "", intent=intent, colours="britain", name="Renard")
    w.run(60)
    _called_so_too(w, liar, "Hope")
    off_m = {str(s.feature.modern): s.distance_m for s in w.lookout.sightings}
    assert off_m[liar.id] < off_m[prize.id]
    return w, prize, liar


KINGS, PRIVATEER = {"service": "kings"}, {"service": "privateer"}


def _hers_by_name(w: Any, ours: Any, liar: Any, name: str) -> None:
    """Every order by the name finds ours, or the liar where it is given of a stranger; and each
    is still ordered by her own key."""
    for stranger, one in ((False, ours), (True, liar)):
        for form in _forms(stranger).values():
            line = form.format(f"the {name}")
            assert sail_keys.door_order(w, line) == (line, None)
            assert sails.named(w.ship, line) == [one.id], line
    for form in KEYED.values():
        for v in (ours, liar):
            line, refused = sail_keys.door_order(w, form.format(sail_keys.key_of(w, v.id)))
            assert refused is None and sails.named(w.ship, line) == [v.id], (form, v.name, refused)


# ---------------------------------------------------------------------------
# 1: our own prize
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("papers", [KINGS, PRIVATEER], ids=["in company", "parted from us"])
def test_our_prize_keeps_her_name_beside_a_stranger_who_says_it_is_hers(papers):
    """A privateer's prize parts from her at once: she is no consort, and is ours by her papers."""
    w, prize, liar = _a_prize_and_a_liar(papers)
    assert lookout._consort(w, prize, w.own.id) == (papers is KINGS)
    # her captor's, and no other ship's
    assert lookout._our_prize(prize, w.own.id) and not lookout._our_prize(prize, liar.id)
    _hers_by_name(w, prize, liar, "Hope")
    aboard = P.prisoners_of(prize.crew.ship).count
    e = _at_the_page(w, "take the prisoners aboard from the Hope")
    assert e.kind == "prize.prisoners_aboard" and e.data["prize"] == prize.id, e.text
    assert e.data["taken"] == aboard > 0
    e = _at_the_page(w, "burn the prize the Hope")
    assert e.kind == "prize.burnt" and e.data["prize"] == prize.id, e.text
    assert prize.done and not liar.done
    # burnt, she is the ship of the name no longer, and the stranger is the only one
    assert sails.named(w.ship, KEYED["keep station"].format("the Hope")) == [liar.id]


def test_our_prize_is_scuttled_by_her_name_with_a_consort_of_it_nearer():
    """The prize's own orders are for our own prize first, whatever consort is called so."""
    w, prize, _liar = _a_prize_and_a_liar(PRIVATEER)
    consort = _brig(w, "Hope", 180.0, 0.2)
    ordered = f'ship "{consort.id}": under the orders of the ship'
    assert w.world_order(ordered).data["result"] == "done"
    w.run(60)
    assert lookout._consort(w, consort, w.own.id)
    assert sails.named(w.ship, "keep station two cables astern of the Hope") == [consort.id]
    e = _at_the_page(w, "scuttle the Hope")
    assert e.kind == "prize.burnt" and e.data["prize"] == prize.id, e.text


# ---------------------------------------------------------------------------
# 2 and 3: a consort of our squadron
# ---------------------------------------------------------------------------

SQUADRON = """
name: a consort and a liar
seed: 7
start: 1805-06-12T10:00
position: {{lat_deg: 49.5, lon_deg: -5.5}}
region: channel-west
nation: britain
ship: {{file: data/ships/frigate-36.yaml, heading_deg: 90, speed_kn: 5}}
wind: {{from_deg: 270, knots: 14, gustiness: 0.0, variability: 0.0}}
ports: [falmouth, plymouth, brest]
ships:
  - id: tender
    description: brig-sloop
    name: Active
    nation: britain
    position: {tender}
    goal: bound for Falmouth
    intent: bound for Falmouth
  - id: renard
    description: cutter
    name: Renard
    nation: france
    colours: britain
    position: 49 29.9 N 5 29.95 W
    goal: bound for Falmouth
    intent: cruise for prizes off the Lizard within 10 miles
squadrons:
  - id: division
    name: the division
    kind: squadron
    commander: the ship
    members: [tender]
"""


UNDER_US = "name: Active\n    under_the_orders_of: the ship"


def _a_consort_and_a_liar(
    tmp_path: Any, tender: str, scenario: str = SQUADRON
) -> tuple[Any, Any, Any]:
    path = tmp_path / "squadron.yaml"
    path.write_text(scenario.format(tender=tender), encoding="utf-8")
    w = make_scenario_world(load_scenario(path))
    w.run(60)
    consort, liar = w.vessels.get("tender"), w.vessels.get("renard")
    _called_so_too(w, liar, "Active")
    return w, consort, liar


def test_a_consort_keeps_her_name_beside_a_stranger_who_says_it_is_hers(tmp_path):
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 30.4 N 5 29.9 W")
    off_m = {str(s.feature.modern): s.distance_m for s in w.lookout.sightings}
    assert off_m[liar.id] < off_m[consort.id]
    _hers_by_name(w, consort, liar, "Active")
    e = _at_the_page(w, "hail the Active: what ship is that?")
    assert e.kind == "hail.answered" and e.data["id"] == consort.id, e.text
    e = _at_the_page(w, "keep station two cables astern of the Active")
    assert e.kind != "order.rejected", e.text
    assert w.ship.extra["station"]["flag"] == consort.id
    e = _at_the_page(w, "send the boat to the Active with the master")
    assert e.kind != "order.rejected", e.text
    assert w.dealings.boat.to_hull == consort.id


def test_a_consort_keeps_her_name_in_the_boat_too(tmp_path):
    """The boat's people know her as their ship's deck does, and no better for being nearer the
    stranger. She lies with no way on her, that a boat may be hoisted out."""
    still = SQUADRON.replace("speed_kn: 5", "speed_kn: 0")
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 30.4 N 5 29.9 W", still)
    assert w.submit("go to the boat").kind == "person.aboard"
    w.run(90)
    assert boats.ship_of(w, w.own) is not None
    for form in IN_THE_BOAT.values():
        line = form.format("the Active")
        assert sail_keys.door_order(w, line) == (line, None)
        assert sails.named(w.ship, line) == [consort.id], line
        assert _at_the_page(w, line).kind != "order.rejected"
        mark = boats._oars(w.own).pulling_for
        assert (mark.get("hull") or mark.get("vessel")) == consort.id, (line, mark)


def test_the_guns_and_the_challenge_are_for_the_stranger_and_never_our_consort(
    tmp_path, monkeypatch
):
    """With the consort the nearer too, where the nearest of the name would be she."""
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 30.05 N 5 29.95 W")
    off_m = {str(s.feature.modern): s.distance_m for s in w.lookout.sightings}
    assert off_m[consort.id] < off_m[liar.id]
    _hers_by_name(w, consort, liar, "Active")
    with monkeypatch.context() as m:  # with a table aboard, as `test_the_private_signal_...`
        m.setattr(S, "table_of", lambda world: object())
        m.setattr(S, "held_tables", lambda world: {"france": object()})
        for form in FROM_THE_TABLE.values():
            assert sails.named(w.ship, form.format("the Active")) == [liar.id], form
    assert w.submit("beat to quarters").kind != "order.rejected"
    w.run(900)
    for form in AT_QUARTERS.values():
        assert sails.named(w.ship, form.format("the Active")) == [liar.id], form
    e = _at_the_page(w, "engage the Active on both sides")
    assert e.kind != "order.rejected", e.text
    assert w.ship.extra["battery"].target == liar.id


def test_a_consort_below_the_horizon_is_still_the_ship_of_the_name(tmp_path):
    """Under our orders and out of our squadron, which no ship so far off is kept in. An order
    over the whole sea is hers; one of a sail in sight can only be the stranger's."""
    far = SQUADRON.split("squadrons:")[0].replace("name: Active", UNDER_US)
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 0.0 N 5 30.0 W", far)
    assert consort.id not in {str(s.feature.modern) for s in w.lookout.sightings}
    for verb, one in (
        *((v, consort) for v in ("keep station", "send the boat", "hail", "scuttle the prize")),
        *((v, liar) for v in ("give chase", "make her out", "the bearing of")),
    ):
        assert sails.named(w.ship, KEYED[verb].format("the Active")) == [one.id], verb
    e = _at_the_page(w, "hail the Active: what ship is that?")
    assert e.kind == "order.rejected" and "beyond hail" in e.text, e.text


# ---------------------------------------------------------------------------
# 4: as sure as a consort
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("how", ["a friend", "given to the player"])
def test_a_friend_and_a_ship_given_to_the_player_keep_their_names(how):
    w = world_at(49.5, -5.5)
    w.run(60)
    ours, liar = _brig(w, "Nancy", 90.0, 0.8), _brig(w, "Zuleka", 180.0, 0.4)
    if how == "a friend":  # she has answered our private signal right
        S.locker_of(w.ship).challenges[ours.id] = {"tick": 0, "verdict": "right"}
    else:
        give(w, ours, players_person(w), by="the director")
    w.run(120)
    _gives_her_name_as(w, liar, "Nancy")
    _hers_by_name(w, ours, liar, "Nancy")


def test_a_ship_of_ours_is_sure_of_her_own_name_and_not_of_one_she_has_given():
    """The Zuleka said she was the Nancy, and was given to the player after: she is no surer of
    that name than the nearer brig who says it."""
    w = world_at(49.5, -5.5)
    w.run(60)
    ours, near = _brig(w, "Zuleka", 90.0, 0.8), _brig(w, "Nancy", 180.0, 0.4)
    w.run(120)
    for v in (ours, near):
        _gives_her_name_as(w, v, "Nancy")
    give(w, ours, players_person(w), by="the director")
    for form in KEYED.values():
        assert sails.named(w.ship, form.format("the Nancy")) == [near.id], form
        assert sails.named(w.ship, form.format("the Zuleka")) == [ours.id], form


# ---------------------------------------------------------------------------
# 5: two who have each only said so
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("near", ["Nancy", "Zuleka"], ids=["the true nearer", "the liar nearer"])
def test_of_two_who_have_given_one_name_the_nearer_whichever_says_true(near):
    w = world_at(49.5, -5.5)
    w.run(60)
    far = {"Nancy": "Zuleka", "Zuleka": "Nancy"}[near]
    b, a = _brig(w, far, 90.0, 0.8), _brig(w, near, 180.0, 0.4)
    w.run(120)
    for v in (a, b):
        _gives_her_name_as(w, v, "Nancy")
    for form in KEYED.values():
        assert sails.named(w.ship, form.format("the Nancy")) == [a.id], form
    assert w.submit("go to the boat").kind == "person.aboard"
    w.run(90)
    for form in IN_THE_BOAT.values():
        assert sails.named(w.ship, form.format("the Nancy")) == [a.id], form


# ---------------------------------------------------------------------------
# 6: what `come alongside` does
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("true_nm", [FAR_NM, 0.2], ids=["out of sight", "nearer, not named"])
def test_the_boat_pulls_for_the_ship_that_gave_the_name(true_nm):
    """The order itself: the finder the door reads is another, and its answer was all the tests
    of the keys looked at."""
    w = world_at(49.5, -5.5)
    w.run(60)
    _brig(w, "Nancy", 90.0, true_nm)
    liar = _brig(w, "Zuleka", 180.0, 0.4)
    w.run(120)
    _gives_her_name_as(w, liar, "Nancy")
    assert w.submit("go to the boat").kind == "person.aboard"
    w.run(90)
    for order in ("come alongside the Nancy", "pull for the Nancy"):
        e = _at_the_page(w, order)
        assert e.kind != "order.rejected", e.text
        mark = boats._oars(w.own).pulling_for
        assert (mark.get("hull") or mark.get("vessel")) == liar.id, (order, mark)


@pytest.mark.parametrize("a_true_one", [False, True], ids=["nobody's name", "another's name"])
def test_a_ship_that_can_receive_nobody_is_refused_as_she_is_made_out(a_true_one):
    """The refusal looked for her again by the name typed: it found nobody, and answered with her
    true name ("Zuleka has no captain of her own to be seated for ..."), or found the true one
    forty miles off, and called her "the sail"."""
    w = world_at(49.5, -5.5)
    w.run(60)
    if a_true_one:
        _brig(w, "Nancy", 90.0, FAR_NM)
    off = destination(w.position, 180.0, 0.4 * units.NAUTICAL_MILE)
    at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
    liar = put(w, "merchant brig", "britain", at, "bound for Falmouth", name="Zuleka")
    w.run(120)
    _gives_her_name_as(w, liar, "Nancy")
    assert w.submit("go to the boat").kind == "person.aboard"
    w.run(90)
    e = _at_the_page(w, "come alongside the Nancy")
    assert e.kind == "order.rejected" and "Zuleka" not in e.text, e.text
    assert "The merchant brig has no captain of her own to receive a visitor" in e.text, e.text


# ---------------------------------------------------------------------------
# 7: a sail's word before the key
# ---------------------------------------------------------------------------


def test_a_sails_word_typed_before_a_key_goes_with_it():
    """`hail the sail KEY` was refused, "Two sail in sight answer to ...", with a nearer sail by:
    the game read 'the sail' alone, and that is the nearest."""
    w = world_at(49.5, -5.5)
    w.run(60)
    _brig(w, "Quorra", 180.0, 0.2)
    v = _brig(w, "Zuleka", 60.0, 0.35)
    w.run(120)
    key = sail_keys.key_of(w, v.id)
    for form in (*KEYED.values(), "hail {}"):
        line = sail_keys.door_order(w, form.format(key))
        for noun in signal_orders.SAIL_NOUNS:
            assert sail_keys.door_order(w, form.format(f"the {noun} {key}")) == line, (form, noun)
        assert line[1] is None and sails.named(w.ship, line[0]) == [v.id], line
