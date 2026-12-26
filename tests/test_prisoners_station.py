"""A station stays with its person when his ship is taken (carried fault 257; package 151, step 1;
the standard's fourth point: "A station stays with its person ... as a prisoner").

The owner's note 3 of 24 December 2026: "Stations should not be stood down when taken prisoner.
Durability of people and stations." And on 26 December, asked whether the consent a model has
given covers finding itself a prisoner aboard an enemy: "As proposed", the proposal being yes, if
it is told so plainly at that moment and may leave at once.

What the game did (tried on the trunk at 0335b5bf): the officer's station was stood down ("taken
in the prize"), and the CAPTAIN's stayed at the prize's captain's station, which is her prize
master's from that moment, so that the model of the captain who struck commanded his captor's
prize: `fill away` was taken, "By the captain".

The scene: the frigate hove to off the Lizard, a French brig two cables from her with the scripted
fake at her captain's and her officer's stations, and the director's `ship "Furet": a prize of the
Amazon`. Every answer is read from the door, the turns the fakes were sent, the logs and the
world's own state.
"""

from __future__ import annotations

import json

import pytest

from freesail.agents import director as D
from freesail.agents.agent import captain, officer
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
from freesail.world import movement
from tests.test_boat_command import Bid
from tests.test_crews import hove_to_world

FURET = (
    'ship: a brig "Furet" of France at 49 30.2 N 5 30 W, bound for Brest, intent: bound for Brest'
)
TAKEN = 'ship "Furet": a prize of the Amazon'


def _made():
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (FURET, 'ship "Furet": order heave to for a watch'):
        assert w.world_order(words).data.get("result") == "done"
    w.run(125)
    return w


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    return replay.write_checkpoint(_made(), tmp_path_factory.mktemp("taken") / "furet.ckpt")


def scene(made):
    w = replay.read_checkpoint(made)[1]
    hull = K.station_world(w, "Furet")[1]
    cap, off = Bid(w, hull, captain), Bid(w, hull, officer)
    w.run(12)
    return w, hull, cap, off


def words_told(b: Bid) -> str:
    return "\n".join(
        str(t.content.get("word") or "")
        for t in b.h.turns
        if isinstance(t.content, dict) and t.content.get("word")
    )


def test_truth_7_1138_a_station_stays_with_its_person_when_his_ship_is_taken(made):
    """Her captain's station and her officer's: neither is stood down; each is its own person's
    still, a prisoner's, where he is confined; each is told at that moment, plainly, that the
    ship is taken, that it is a prisoner, and that it may leave; neither gives an order of any
    ship; each may speak and is heard; and the prize's captain's station is her prize master's
    and no model's."""
    w, hull, cap, off = scene(made)
    cman, oman = hull.people.captain, hull.stations.holder("officer of the watch")
    assert w.world_order(TAKEN).data.get("result") == "done"
    w.run(15)
    master = hull.people.captain
    assert master is not cman and hull.stations.holder("captain") is master
    assert "captain" not in hull.agents, "a model holds the prize master's station"
    for b, man, post in ((cap, cman, "captain"), (off, oman, "officer of the watch")):
        h = b.h
        assert not h.agent.released, h.agent.released_reason
        assert movement.is_a_prisoners(h.station) and h.world is hull
        assert hull.stations.holder(h.station.name) is man and h._home[1].name == post
        assert man.hull == hull.id and man.confined_to == "cabin"
        told = words_told(b)
        assert "Your ship is taken. The Amazon has possession of her" in told
        assert "and you are a prisoner, confined to the cabin of the Furet" in told
        assert "You are free to leave the station now, or at any time after, by stand_down" in told
        line = b.told()
        who = f"{man.name}, {man.role} of the Furet"
        assert f"{who}, a prisoner aboard the Furet, in the cabin" in line
        refused = b.order("fill away")
        assert "may not fill away" in refused and "a prisoner gives no order of any ship" in refused
        assert "a prisoner" in b.order("where am i")
        walked = b.order("go to the quarterdeck")
        assert "You are a prisoner, confined to the cabin" in walked and man.where == "cabin"
    assert not [e for e in hull.log if e.kind == "order.accepted" and "fill" in e.text.lower()]
    said = cap.order("say good day")
    assert f"Heard by {oman.name}" in said, said


def test_truth_7_1141_a_stationed_prisoners_parole_is_heard_and_gives_him_his_liberty(made):
    """Her officer, a model's, is asked his parole by the prize master a minute after the taking
    (the captor's own captain's doctrine) and gives it in his own words. It was said "to the
    captain" as a word for a station nobody holds and "kept in its journal for whoever takes it",
    and his parole stayed asked. Now it is read as the player's is: the cabin, the gunroom and
    the quarterdeck by day are his, by his own word of going there; and the cabin, which his
    parole gives him, is not refused him as the captain's once he has left it."""
    w, hull, _cap, off = scene(made)
    oman = hull.stations.holder("officer of the watch")
    assert w.world_order(TAKEN).data.get("result") == "done"
    for _ in range(40):
        w.run(10)
        if hull.ship.extra["prisoners"].parole.get(oman.name) == "asked":
            break
    assert hull.ship.extra["prisoners"].parole.get(oman.name) == "asked"
    said = off.order("say to the captain: I give you my parole, sir")
    assert f"{oman.name}, in the cabin, to the captain: I give you my parole, sir" in said
    assert "nobody holds the station" not in said
    assert hull.ship.extra["prisoners"].parole[oman.name] == "given"
    assert oman.liberty == ("cabin", "gunroom", "quarterdeck")
    assert "a prisoner on parole" in off.order("where am i")
    assert "came on deck" in off.order("come on deck") and oman.where == "quarterdeck"
    assert "went below to the gunroom" in off.order("go to the gunroom")
    back = off.order("go to the cabin")
    assert "The cabin is the captain's" not in back and oman.where == "cabin", back
    assert "a prisoner gives no order of any ship" in off.order("fill away")


def test_truth_7_1138_a_prisoner_may_leave_the_station_at_once(made):
    """Told that it may leave, it may: its own `stand_down` releases the station, and the other
    prisoner's station is untouched."""
    w, hull, cap, off = scene(made)
    assert w.world_order(TAKEN).data.get("result") == "done"
    w.run(15)
    off.leaves = True
    for _ in range(60):
        w.run(1)
        if off.h.agent.released:
            break
    assert off.h.agent.released and "its own word" in str(off.h.agent.released_reason)
    assert not cap.h.agent.released


def test_truth_7_1138_his_ship_retaken_his_station_is_his_own_again(made):
    """She is retaken: her people are prisoners no longer, each station is its post in her again
    and is told so, and her captain's order is carried out as his own. No order of the director's
    retakes a prize (the prisoners' rising is a draw of the hour), so the retaking is made by
    `prizes.retake` in the test's hand, as the rising makes it."""
    from freesail.world import prizes

    w, hull, cap, off = scene(made)
    cman = hull.people.captain
    assert w.world_order(TAKEN).data.get("result") == "done"
    w.run(15)
    assert movement.is_a_prisoners(cap.h.station)
    with w.as_hull(hull):
        prizes.retake(w, w.vessels.find("Furet"), by="her own people", how="retaken")
    w.run(15)
    assert cman.confined_to == "" and hull.stations.holder("captain") is cman
    assert cap.h.station.name == "captain" and not cap.h.visiting
    assert hull.agents["captain"] is cap.h
    assert off.h.station.name == "officer of the watch" and not off.h.visiting
    assert "Your ship is retaken" in words_told(cap) and "Your ship is retaken" in words_told(off)
    assert "prisoner" not in cap.order("come on deck")  # free of the cabin, by his own word
    answer = cap.order("fill away")
    assert "may not" not in answer and "By the captain" in answer, answer


def test_truth_7_1138_a_prisoners_station_is_the_same_by_every_road_of_a_load(tmp_path):
    """Saved while they are prisoners: by the transcripts and by the acts the logs are the same and
    both stations are prisoners' still; and a checkpoint goes on as the game did."""
    w = _made()
    hull = K.station_world(w, "Furet")[1]
    cap, off = Bid(w, hull, captain), Bid(w, hull, officer)
    w.run(12)
    assert w.world_order(TAKEN).data.get("result") == "done"
    w.run(15)
    cap.order("fill away")
    off.order("say good day")
    w.run(30)
    want = (w.players.log.digest(), hull.log.digest())
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        chull = copy.vessels.find("Furet").crew
        assert (copy.players.log.digest(), chull.log.digest()) == want, road
        held = [h for h in chull.agents.values() if not h.agent.released]
        assert len(held) == 2 and all(movement.is_a_prisoners(h.station) for h in held), road
    loaded = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "taken.ckpt"))[1]
    for world in (w, loaded):
        world.run(60)
    assert loaded.players.log.digest() == w.players.log.digest()
    assert loaded.vessels.find("Furet").crew.log.digest() == hull.log.digest()
