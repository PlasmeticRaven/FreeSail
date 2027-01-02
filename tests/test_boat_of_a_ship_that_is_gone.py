"""A boat whose ship is gone (package 151; carried fault 584; the owner's first check of 1 January
2027: "if a player or station ends up aboard a boat from being sunk, can they actually control
that boat?").

The Nancy founders with her captain, a model's station, in her jolly boat, and our officer of the
watch, another model's, carried in her. Before: the boat stayed a hull with no ship; her captain
was told she was "her coxswain's" and was listed a visitor, our officer commanded nothing even
when nobody else did, neither was told the ship was gone, and `come alongside` and `pull for the
ship` answered "She is no ship's boat". Now her record goes with her: the senior in her has her
and is told so, the ship's end is said once to her deck, the orders that named her ship say she
is gone and what serves, and `come alongside the Amazon` puts them aboard a ship that swims.

The scene and the stations are `tests/test_boat_command.py`'s (the scripted fake's, by orders);
her end is the game's own function (`Water._founder`), in the test's hand.
"""

from __future__ import annotations

from freesail.agents.agent import captain, officer
from freesail.world import boats as B
from freesail.world.movement import boat_commander, put_aboard, record_of
from freesail.world.water import WaterState
from tests import test_hails as H
from tests.test_boat_command import Bid, boat_of, nancy, ships, until  # noqa: F401


def _sunk_under_them(ships):  # noqa: F811
    w, v = H.scene(ships)
    cap = Bid(w, nancy(w), captain)
    guest = Bid(w, w.players, officer)
    ours = w.players.stations.holder("officer of the watch")
    cap.order("go to the boat")
    boat = boat_of(w, v)
    hers = v.crew.people.captain
    with w.as_hull(boat):
        put_aboard(w, ours, boat, B.BOAT_DECK, by="the test")
    w.run(2)
    assert "Out oars" in cap.order("out oars") and "Give way" in cap.order("give way")
    w.run(60)
    ship = nancy(w)
    sid = str(ship.id)
    with w.as_hull(ship):
        ship.water._founder(WaterState(), w.clock.tick)
    until(w, lambda: sid not in w.hulls, "she never went")
    assert str(boat.id) in w.hulls
    return w, boat, cap, guest, hers, ours


def test_584_her_ship_gone_the_senior_in_her_has_her_and_her_deck_is_told_once(ships):  # noqa: F811
    w, boat, cap, guest, hers, ours = _sunk_under_them(ships)
    assert B.ship_of(w, boat) is None and record_of(w, boat) is not None
    assert boat_commander(w, boat) == hers.name
    gone = [e.text for e in boat.log if e.kind == "boat.ship_gone"]
    assert gone == [
        f"The Nancy has gone down. This is the Nancy's jolly boat, a boat of no ship now; in "
        f"her: {ours.name}, {hers.name}; {hers.name} has her. 'pull for' a sail, a point or "
        "the quay; 'come alongside the <ship>' puts her people aboard a ship in sight."
    ] or gone == [
        f"The Nancy has gone down. This is the Nancy's jolly boat, a boat of no ship now; in "
        f"her: {hers.name}, {ours.name}; {hers.name} has her. 'pull for' a sail, a point or "
        "the quay; 'come alongside the <ship>' puts her people aboard a ship in sight."
    ], gone
    told = cap.told()
    assert "in the Nancy's jolly boat, in command of her" in told and "coxswain" not in told, told
    assert "Helm ordered: steer N" in cap.order("steer north")
    assert "may not give way" in guest.order("give way")
    assert f"which {hers.name} commands" in guest.told()
    for words in ("come alongside", "pull for the ship"):
        answer = cap.order(words)
        assert "The Nancy is gone: there is no ship of hers to" in answer, answer
        assert "'pull for the quay'" in answer and "no ship's boat" not in answer, answer
    home = cap.order("come aboard")
    assert "The Nancy is gone: there is no ship of hers to come alongside" in home, home
    w.run(600)
    assert len([e for e in boat.log if e.kind == "boat.ship_gone"]) == 1


def test_584_the_seniors_station_let_go_one_of_another_ship_has_her_and_takes_her_to_a_ship(
    ships,  # noqa: F811
):
    """Her late captain's model stands down: our officer of the watch, of another ship and the
    only one in her who gives orders, has her (while her ship swam he commanded nothing, and
    that stands: `tests/test_boat_command.py`). He pulls her alongside the Amazon, and both are
    aboard a ship that swims: he at home, the Nancy's master a visitor."""
    w, boat, cap, guest, hers, ours = _sunk_under_them(ships)
    cap.leaves = True
    until(w, lambda: cap.h.agent.released, "the captain's station was not let go")
    assert boat_commander(w, boat) == ours.name
    assert f"{ours.name} has her: {hers.name} commands her no longer." in [
        e.text for e in boat.log if e.kind == "boat.commanded"
    ]
    told = guest.told()
    assert "in the Nancy's jolly boat, in command of her" in told, told
    assert "Give way together" in guest.order("give way")
    answer = guest.order("come alongside the Amazon")
    assert "may not" not in answer and "Amazon" in answer, answer
    until(w, lambda: ours.hull == w.players.id, "he never came aboard the Amazon")
    assert hers.hull == w.players.id and not hers.dead
    assert not guest.h.visiting and guest.h.station.name == "officer of the watch"


def test_584_a_save_of_her_holds_her_record_and_who_has_her(ships, tmp_path):  # noqa: F811
    """Read back by the checkpoint, the boat of no ship has her own record still, the same man
    has her, and her ship is said gone as before. (Her ship's end is by the test's hand, which
    no replay makes again: the checkpoint is the road tried.)"""
    from freesail.core import replay

    w, boat, cap, _guest, hers, _ours = _sunk_under_them(ships)
    loaded = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "gone.ckpt"))[1]
    copy = loaded.hulls[str(boat.id)]
    assert B.ship_of(loaded, copy) is None
    assert record_of(loaded, copy) is not None and boat_commander(loaded, copy) == hers.name
    with loaded.as_hull(copy):
        answer = copy.submit("pull for the ship")
    assert answer.kind == "order.rejected" and "The Nancy is gone" in answer.text, answer.text
    for world in (w, loaded):
        world.run(120)
    assert [e.text for e in copy.log if e.kind == "boat.ship_gone"] == [
        e.text for e in boat.log if e.kind == "boat.ship_gone"
    ]
