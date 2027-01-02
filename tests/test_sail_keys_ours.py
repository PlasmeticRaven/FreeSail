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
   other way: the guns are never laid on our own ship while another says she is of that name; and
   with no other by, an order to chase, engage or board her by it is refused in words. By her key
   it is refused in the same words, whoever is by; and with no name it is never for her.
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
from freesail.orders.errors import OrderError
from freesail.world import boats, lookout
from freesail.world import prizes as P
from freesail.world import signals as S
from freesail.world.command import give
from freesail.world.geo import Position, destination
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


def _hers_by_name(w: Any, ours: Any, liar: Any, name: str, whose: str) -> None:
    """Every order by the name finds ours, or the liar where it is given of a stranger; and each
    is still ordered by her own key, but that no order to fight is given by the key of one who is
    surely ours (`whose` she is; '' of a friend)."""
    for stranger, one in ((False, ours), (True, liar)):
        for form in _forms(stranger).values():
            line = form.format(f"the {name}")
            assert sail_keys.door_order(w, line) == (line, None)
            assert sails.named(w.ship, line) == [one.id], line
    for verb, form in KEYED.items():
        for v in (ours, liar):
            line, refused = sail_keys.door_order(w, form.format(sail_keys.key_of(w, v.id)))
            if whose and v is ours and verb in ("give chase", "lay her aboard"):
                assert refused == f"The {name} is {whose}.", (form, refused)
                continue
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
    _hers_by_name(w, prize, liar, "Hope", "our own prize")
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
    tmp_path: Any, tender: str, scenario: str = SQUADRON, filed: str = "tender"
) -> tuple[Any, Any, Any]:
    path = tmp_path / "squadron.yaml"
    path.write_text(scenario.format(tender=tender), encoding="utf-8")
    w = make_scenario_world(load_scenario(path))
    w.run(60)
    consort, liar = w.vessels.get(filed), w.vessels.get("renard")
    _called_so_too(w, liar, "Active")
    return w, consort, liar


def test_a_consort_keeps_her_name_beside_a_stranger_who_says_it_is_hers(tmp_path):
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 30.4 N 5 29.9 W")
    off_m = {str(s.feature.modern): s.distance_m for s in w.lookout.sightings}
    assert off_m[liar.id] < off_m[consort.id]
    _hers_by_name(w, consort, liar, "Active", "our own consort")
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
    _hers_by_name(w, consort, liar, "Active", "our own consort")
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


# the orders that would lay our guns, our helm or our side on her, as they are given
TO_FIGHT = ("engage the {} on both sides", "chase the {}", "lay her aboard: the {}")


def _out_of_sight(w: Any, gone: Any, ours: Any) -> None:
    """The stranger is below the horizon, and ours is where she was."""
    gone.position = Position(50.5, -8.0)
    if getattr(gone, "crew", None) is not None:
        gone.crew._position = gone.position
    w.run(61)
    in_sight = {str(s.feature.modern) for s in w.lookout.sightings}
    assert ours.id in in_sight and gone.id not in in_sight


def _refused(w: Any, ours: Any, name: str, words: str) -> None:
    """Each order to fight her, by our own ship's name and by her key: refused in those words, at
    the page and (by her name) at the console, and nothing is laid on her or steered for her."""
    _refused_as(w, ours, name, words, _at_the_page, lambda w, line: w.submit(line))
    _refused_by_her_key(w, ours, words)


def _refused_by_her_key(w: Any, ours: Any, words: str) -> None:
    _refused_as(w, ours, sail_keys.key_of(w, ours.id), words, _at_the_page)


def _refused_as(w: Any, ours: Any, called: str, words: str, *doors: Any) -> None:
    battery = w.ship.extra["battery"]
    battery.target, w.ship.extra["laying_aboard"] = None, None
    for form in TO_FIGHT:
        for given in doors:
            e = given(w, form.format(called))
            assert e.kind == "order.rejected" and e.data["reason"] == words, (form, e.text)
    assert battery.target is None and w.ship.extra["laying_aboard"] is None
    assert ours.id not in str(w.ship.extra.get("chase"))


def test_our_consort_is_not_fired_into_by_her_name_when_the_stranger_who_gave_it_is_gone(tmp_path):
    """The view's game-side reader: with the cutter gone, `engage the Active` took our own Active
    and fired into her. Nor by her kind, she alone in sight (carried fault 565; old: the three found
    her), but called ours: "our consort the Active". By her key, which is
    hers alone, the order went to her with the cutter by or gone (`engage KEY`: her name refused,
    the door tried the lookout's words for her next, and laid the guns on her)."""
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 30.05 N 5 29.95 W")
    ours = "The Active is our own consort."
    # the people not at quarters: refused before any name is read, by her key as by her name
    whys = [
        _at_the_page(w, f"engage {called} on both sides").data["reason"]
        for called in ("the Active", sail_keys.key_of(w, consort.id))
    ]
    assert whys[0] == whys[1] != ours and "quarters" in whys[0], whys
    assert w.submit("beat to quarters").kind != "order.rejected"
    w.run(900)
    # the stranger by: hers, by every one of the three
    for form in TO_FIGHT:
        assert sails.named(w.ship, form.format("Active")) == [liar.id], form
    e = _at_the_page(w, "engage the Active on both sides")
    assert e.kind != "order.rejected" and w.ship.extra["battery"].target == liar.id, e.text
    assert w.submit("cease firing").kind != "order.rejected"
    _refused_by_her_key(w, consort, ours)
    # the stranger gone: nobody's but ours, and refused
    _out_of_sight(w, liar, consort)
    _refused(w, consort, "Active", ours)
    shot = [e for e in w.log if e.kind.startswith("guns.") and consort.id in str(e.data)]
    w.run(120)
    assert not shot and w.ship.extra["battery"].target != consort.id
    # an order that is not given of a stranger is hers by her name still; and the three are hers
    # by no word but that she is ours
    assert sails.named(w.ship, "keep station two cables astern of the Active") == [consort.id]
    for form in TO_FIGHT:
        with pytest.raises(OrderError, match="^Only a friend answers to 'brig': the Active"):
            sails.named(w.ship, form.format("brig"))
        called = form.replace("the {}", "our consort the Active")
        assert sails.named(w.ship, called) == [consort.id], called


def test_the_orders_given_of_a_stranger_are_those_that_refuse_our_own_by_name(
    tmp_path, monkeypatch
):
    """The door's list of them (`sails.takes_a_stranger`) against what each order does: with our
    consort alone in sight, those that refuse her by her name are in it, and no other is."""
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 30.05 N 5 29.95 W")
    assert w.submit("beat to quarters").kind != "order.rejected"
    w.run(900)
    _out_of_sight(w, liar, consort)
    monkeypatch.setattr(S, "table_of", lambda world: object())
    monkeypatch.setattr(S, "held_tables", lambda world: {"france": object()})
    refusing = set()
    forms = {**KEYED, **AT_QUARTERS, **FROM_THE_TABLE}
    for verb, form in forms.items():
        line = form.format("the Active")
        try:
            sails.named(w.ship, line)
        except OrderError as e:
            assert str(e) == "The Active is our own consort.", (verb, str(e))
            refusing.add(verb)
        assert sails.takes_a_stranger(w.ship, line) == (verb in refusing), verb
    assert refusing == set(sails._STRANGERS)


def test_an_order_to_chase_with_no_name_is_never_for_a_ship_of_ours(tmp_path):
    """`chase her` and `lay her aboard` took the nearest sail, our consort where she was the only
    one; `engage her` was refused there. The stranger is taken with our consort the nearer, and with
    our consort alone in sight all three are refused. `lay her aboard` is never given of a friend,
    and the liar has passed for one by the hail (carried fault 565; old: she was taken, as the
    nearest stranger)."""
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 30.05 N 5 29.95 W")
    off_m = {str(s.feature.modern): s.distance_m for s in w.lookout.sightings}
    assert off_m[consort.id] < off_m[liar.id]
    assert w.submit("beat to quarters").kind != "order.rejected"
    w.run(900)
    nameless = ("chase", "chase her", "lay her aboard")
    assert w.captain.recognised[liar.id]["enemy"] is False
    assert "No enemy is made out" in w.submit("lay her aboard").text
    assert w.ship.extra.get("laying_aboard") is None
    for line in ("chase", "chase her"):
        e = w.submit(line)
        assert e.kind != "order.rejected" and e.data["id"] == liar.id, (line, e.text)
    _out_of_sight(w, liar, consort)
    w.ship.extra["laying_aboard"] = None
    for line in (*nameless, "engage her"):
        e = w.submit(line)
        what = {
            "engage her": "There is no enemy in sight to engage",
            "lay her aboard": "No enemy is made out to lay aboard",
        }.get(line, "There is no stranger in sight to chase")
        assert e.kind == "order.rejected", (line, e.text)
        assert e.data["reason"].startswith(f"{what}: name the sail"), e.text
    assert w.ship.extra["laying_aboard"] is None


def test_a_consorts_id_that_is_her_name_is_no_answer_to_a_strangers_order(tmp_path):
    """A scenario may file a ship under her name: with the stranger by, the name is hers at the
    page and at the console all the same."""
    filed = SQUADRON.replace("id: tender", "id: active").replace("[tender]", "[active]")
    w, consort, liar = _a_consort_and_a_liar(tmp_path, "49 30.05 N 5 29.95 W", filed, "active")
    assert w.submit("beat to quarters").kind != "order.rejected"
    w.run(900)
    for form in TO_FIGHT:
        assert sails.named(w.ship, form.format("Active")) == [liar.id], form
    assert sails.named(w.ship, "keep station two cables astern of the Active") == [consort.id]
    _out_of_sight(w, liar, consort)
    _refused(w, consort, "Active", "The Active is our own consort.")


@pytest.mark.parametrize("whose", ["our own prize", "your own ship"])
def test_nor_our_prize_nor_a_ship_given_to_the_player(whose):
    """The stranger by, the order is hers; gone, it is refused, and says whose the ship is."""
    if whose == "our own prize":
        w, ours, liar = _a_prize_and_a_liar(PRIVATEER)
        name = "Hope"
    else:
        w = world_at(49.5, -5.5)
        w.run(60)
        ours, liar, name = _brig(w, "Nancy", 90.0, 0.8), _brig(w, "Zuleka", 180.0, 0.4), "Nancy"
        give(w, ours, players_person(w), by="the director")
        w.run(120)
        _gives_her_name_as(w, liar, name)
    assert w.submit("beat to quarters").kind != "order.rejected"
    w.run(900)
    for form in TO_FIGHT:
        assert sails.named(w.ship, form.format(name)) == [liar.id], form
    _out_of_sight(w, liar, ours)
    _refused(w, ours, name, f"The {name} is {whose}.")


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
    # where she is nobody has seen, so her distance is not told (carried fault 619)
    assert e.kind == "order.rejected" and e.text.endswith("The Active is out of sight."), e.text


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
    # a friend is no ship of ours: she may be chased, by her key as by her name with no other by
    _hers_by_name(w, ours, liar, "Nancy", "" if how == "a friend" else "your own ship")


def _the_nearer_nancy(w, verb, form, near):
    """Of two who say they are the Nancy an order takes the nearer; but the boarders are given
    neither, both under colours not at war with us, and it is asked which (carried fault 565)."""
    if verb == "lay her aboard":
        with pytest.raises(OrderError, match="^Two sail answer to 'nancy': "):
            sails.named(w.ship, form.format("the Nancy"))
    else:
        assert sails.named(w.ship, form.format("the Nancy")) == [near.id], form


def test_a_ship_of_ours_is_sure_of_her_own_name_and_not_of_one_she_has_given():
    """The Zuleka said she was the Nancy, and was given to the player after: she is no surer of
    that name than the nearer brig who says it. By her own name every order is hers, but those
    to fight her."""
    w = world_at(49.5, -5.5)
    w.run(60)
    ours, near = _brig(w, "Zuleka", 90.0, 0.8), _brig(w, "Nancy", 180.0, 0.4)
    w.run(120)
    for v in (ours, near):
        _gives_her_name_as(w, v, "Nancy")
    give(w, ours, players_person(w), by="the director")
    for verb, form in KEYED.items():
        _the_nearer_nancy(w, verb, form, near)
        if verb in ("give chase", "lay her aboard"):
            with pytest.raises(OrderError, match="^The Zuleka is your own ship.$"):
                sails.named(w.ship, form.format("the Zuleka"))
        else:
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
    for verb, form in KEYED.items():
        _the_nearer_nancy(w, verb, form, a)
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
