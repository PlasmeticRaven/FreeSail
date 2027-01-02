"""`go ashore` from a manned boat at the quay, and off again in her (carried fault 664).

A captain could pull his own launch to the quay and not step out of her: "She is under way; bring
her to an anchor in Falmouth's roads before you go ashore." So could one saved in her when his ship
went down, who was told to pull for the land and could do nothing there (the owner's check of 1
January 2027). Played by his orders at the prompt throughout."""

from __future__ import annotations

import json

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_ports import CARRICK_ROAD, at_anchor_in

MIN = 60


def _at_the_quay(sunk=False, boat="launch"):
    """The captain in the frigate's own boat, pulled to the quay at Falmouth."""
    w = at_anchor_in(CARRICK_ROAD)
    ship, him = w.own, w.people.captain
    w.submit(f"go to the {boat}")
    w.run(MIN)
    if sunk:
        ship.water.state.tons = 1.2 * ship.water.founder_t()
        w.run(2 * MIN)
    w.submit("pull for the quay")
    hers = w.own
    assert hers is not ship
    for _ in range(90):
        w.run(MIN)
        if any(e.kind == "boat.at_quay" for e in hers.log):
            return w, ship, hers, him
    raise AssertionError("never at the quay")


def test_he_steps_ashore_and_his_boat_lies_for_him_and_takes_him_home():
    w, ship, launch, him = _at_the_quay()
    told = w.submit("go ashore")
    assert told.kind == "person.ashore", told.text
    assert told.text == (
        f"{him.name} went ashore at the quay at Falmouth. The Amazon's launch lies there for him, "
        "her coxswain in her: 'come aboard' takes him off in her."
    )
    assert (him.where, him.aboard, him.port) == ("shore", False, "falmouth")
    assert w.own is ship  # his ship's readings again, as of any captain ashore
    w.run(20 * MIN)
    assert w.submit("go to the market").kind == "person.moved"
    assert str(launch.id) in w.hulls
    off = w.submit("come aboard")
    assert off.kind == "person.aboard" and "Pulling for the Amazon" in off.text, off.text
    w.run(40 * MIN)
    assert him.aboard and him.hull == str(ship.id) and w.own is ship
    assert str(launch.id) not in w.hulls and not ship.dealings.boat.away


def test_his_ship_gone_down_he_may_land_all_the_same_and_has_his_boat():
    w, ship, launch, him = _at_the_quay(sunk=True)
    assert w.submit("go ashore").kind == "person.ashore"
    assert him.where == "shore" and him.port == "falmouth"
    assert w.submit("go to the market").kind == "person.moved"
    off = w.submit("come aboard")
    assert "The Amazon is gone: 'come alongside the <ship>' puts you aboard a ship" in off.text
    assert him.hull == str(launch.id) and w.own is launch
    assert w.submit("pull for the S").kind != "order.rejected"


def test_he_goes_down_into_her_and_keeps_her_at_the_quay():
    w, _ship, launch, him = _at_the_quay(boat="jolly boat")
    w.submit("go ashore")
    assert w.submit("go to the boat").kind == "person.aboard"
    assert him.hull == str(launch.id) and w.own is launch
    w.run(5 * MIN)
    assert launch.ship.extra["oars"].pulling_for.get("landed") == "falmouth"


def test_away_from_the_quay_he_is_told_to_pull_for_it():
    w = at_anchor_in(CARRICK_ROAD)
    w.submit("go to the launch")
    w.run(MIN)
    told = w.submit("go ashore")
    assert told.kind == "order.rejected"
    assert "is not at the quay. 'Pull for the quay', then 'go ashore'." in told.text


@pytest.mark.parametrize("sunk", [False, True], ids=["his ship at anchor", "his ship gone"])
def test_a_game_saved_while_he_is_ashore_goes_on_by_every_road(sunk, tmp_path):
    """By the checkpoint; and by the transcript and the acts where his ship was not sunk by this
    test's own hand, which no record of orders holds."""
    w, _ship, _launch, _him = _at_the_quay(sunk=sunk)
    w.submit("go ashore")
    w.run(3 * MIN)
    data = json.loads(json.dumps(w.save()))
    copies = [replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "ashore.ckpt"))[1]]
    if not sunk:
        roads = (replay.BY_TRANSCRIPT, replay.BY_ACTS)
        copies += [replay.replay(data, ship_factory, road=road) for road in roads]
    for world in (w, *copies):
        world.submit("come aboard")
        world.run(45 * MIN)
    for copy in copies:
        assert copy.log.digest() == w.log.digest()
        assert copy.people.captain.where == w.people.captain.where


def test_any_boat_she_carries_is_sent_to_another_ship_with_a_person_named():
    """The play reader on the tow's join: "the boat" and the launch alone were taken with an officer
    named; the barge was no order that the ship understood."""
    from tests.test_boat_in_a_sea import _with_a_consort

    w, _harpy = _with_a_consort(sea=True)
    w.world_order('ship "Harpy": under the orders of the ship')
    w.world_order('person: make "Mr Veale", a gentleman, 30; comes aboard')
    none = w.submit("send the barge to the Harpy with Mr Veale")
    assert (
        none.kind == "order.rejected" and "She carries no barge; the boat is not sent." in none.text
    )
    sent = w.submit("send the punt to the Harpy with Mr Veale")
    assert sent.kind != "order.rejected", sent.text
    w.run(60)
    (away,) = [e.text for e in w.log if "away for the Harpy with Mr Veale" in e.text]
    assert away.startswith("The punt away for the Harpy with Mr Veale;"), away
