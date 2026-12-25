"""**Who holds a station is asked as of the moment of the act, in play and in a replay alike** (the
lead's rule, nudge 555; carried fault 346's two musts): a seat that a replay has made and not yet
started holds nothing.

A replay by the transcripts makes every seat of the save at the game's start and seats each at its
tick. Whatever asks before then who holds a station has to be answered as it was in play: nobody.
A hail made before the director was seated put a word in its log that the play never had; `ask the
cook` before it parted the ship's own log; and so did `ask`, the deck, a grant and a stand-down
given to an officer, a master or a captain before he sat, on every build before this one.

Each scene is played, saved and loaded by all three roads: its checkpoint, its journal by the
transcripts, and its journal by the stations' acts. The logs of every hull and the director's own
are the same; and the loader has nothing to say but that it replayed."""

from __future__ import annotations

import json

import pytest

from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call, reply
from freesail.agents import director as D
from freesail.agents.agent import captain, lookout, master, officer
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
from tests.test_crews import hove_to_world
from tests.test_director import seat_director

NEVER = 100_000
HAIL = "hail the brig: what ship is that?"
PAIR = {
    "near": (
        'ship: a merchant brig "Nancy" of Britain at 49 30.2 N 5 30 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        'ship "Nancy": order heave to for a watch',
    ),
    "far": (
        'ship: a merchant brig "Anna" of Britain at 49 45 N 5 30 W, bound for Falmouth',
        'ship: a cutter "Bess" of Britain at 49 45.1 N 5 30 W, bound for Falmouth',
        'ship "Anna": intent bound for Falmouth',
        'ship "Bess": intent bound for Falmouth',
        'ship "Anna": order heave to for a watch',
        'ship "Bess": order heave to for a watch',
    ),
}


@pytest.fixture(scope="module")
def seas(tmp_path_factory):
    """The frigate hove to with the Nancy two cables off, or two far ships a cable apart: each
    kept as a checkpoint, and each scene takes a fresh copy."""
    at, out = tmp_path_factory.mktemp("seas"), {}
    for name, orders in PAIR.items():
        w = hove_to_world()
        D.set_brief(w, "quiet-passage", source="the test")
        for words in orders:
            assert w.world_order(words).data.get("result") == "done", words
        w.run(125)
        out[name] = replay.write_checkpoint(w, at / f"{name}.ckpt")
    return out


def game(seas, name: str = "near"):
    return replay.read_checkpoint(seas[name])[1]


def seat(hull, station, *script) -> Harness:
    """A model at a station, which does what its script says and then only looks; or at each turn
    what a function says."""
    h = Harness(
        hull,
        station(SamplingPolicy.in_lockstep(NEVER, "notable", "urgent"), world=hull),
        Fake([script[0]], loop=True)
        if script and callable(script[0])
        else Fake(list(script) or [Reply()], loop=False, when_done=Reply()),
        save=lambda _w, _why: None,
    )
    h.model_name, h.door = "the fake", "runner"
    h.start()
    return h


def seat_the_director(w) -> Harness:
    by = reply("", call("stand_by", until="a watch"))
    return seat_director(w, Fake([by], loop=False, when_done=Reply()), every=NEVER)


def turns(w) -> dict[str, list[str]]:
    """What each station was sent, by hull and station."""
    return {
        f"{hid} {name}": [
            json.dumps(t.content, default=str, sort_keys=True) for t in h.turns if t.role == "data"
        ]
        for hid, hull in w.hulls.items()
        for name, h in hull.agents.items()
    }


def loads_as_it_was_played(w, tmp_path) -> None:
    """The game saved, and loaded by each road: the same to the last line."""
    logs = {hid: hull.log.digest() for hid, hull in w.hulls.items()}
    notes, sent = D.log_lines(w), turns(w)
    path = tmp_path / "game.json"
    replay.save_to_file(w, path)

    def same(road: str, copy) -> None:
        for hid, hull in copy.hulls.items():
            mine, theirs = list(w.hulls[hid].log), list(hull.log)
            parted = [
                (a.text, b.text) for a, b in zip(mine, theirs, strict=False) if a.text != b.text
            ]
            assert hull.log.digest() == logs[hid], (road, hid, parted[:1])
        assert D.log_lines(copy) == notes, road

    copy, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint" and report.words == []
    same("the checkpoint", copy)
    assert turns(copy) == sent
    replay.checkpoint_path(path).unlink()
    copy, report = replay.load_report(path, ship_factory, replay_anyway=True)
    assert (report.how, report.road) == ("replay", replay.BY_TRANSCRIPT)
    assert len(report.words) == 1 and report.words[0].startswith("Replayed from its journal")
    same("the transcripts", copy)
    assert turns(copy) == sent
    data = json.loads(path.read_text(encoding="utf-8"))
    same("the acts", replay.replay(data, ship_factory, road=replay.BY_ACTS))


# -- the director -------------------------------------------------------------------------------


@pytest.mark.parametrize("order", (HAIL, "ask the cook what is for dinner"))
def test_what_was_said_before_the_director_sat_is_none_of_its_own_at_a_load(seas, tmp_path, order):
    """The local reader's must, and the older hole beside it (`ask <a person nobody holds>`)."""
    w = game(seas)
    w.submit(order)
    w.run(60)
    seat_the_director(w)
    w.run(60)
    assert not [e for e in D.log_of(w).entries if e.kind == "director.asked"]
    loads_as_it_was_played(w, tmp_path)


def test_another_captains_hail_before_the_director_sat_is_none_of_its_own_at_a_load(seas, tmp_path):
    w = game(seas, "far")
    hail = call("submit_order", text="hail the Bess: what ship is that?")
    seat(K.station_world(w, "Anna")[1], captain, reply("", hail, call("stand_by", until="a glass")))
    w.run(60)
    seat_the_director(w)
    w.run(60)
    assert not [e for e in D.log_of(w).entries if e.kind == "director.asked"]
    loads_as_it_was_played(w, tmp_path)


def test_a_hail_made_with_the_director_seated_is_told_it_at_a_load_as_in_play(seas, tmp_path):
    w = game(seas)
    seat_the_director(w)
    w.run(60)
    w.submit(HAIL)
    w.run(60)
    assert [e for e in D.log_of(w).entries if e.kind == "director.asked"]
    loads_as_it_was_played(w, tmp_path)


# -- every seat --------------------------------------------------------------------------------

# Every order that names a station or speaks to one, a hail, and the orders that ask who holds a
# captain: given while nobody is seated anywhere.
BEFORE = (
    HAIL,
    "ask the officer of the watch what is in sight",
    "tell the officer of the watch mind the glass",
    "ask the master what is our reckoning",
    "tell the master all is well",
    "ask the lookout what is in sight",
    "ask the cook what is for dinner",
    "tell the captain good day",
    "you have the deck",
    "I have the deck",
    "officer, you may heave to",
    "you may work the ship",
    "stand down the officer of the watch",
    "stand down the master",
    "resume the captain",
    'standing order "x": at hailed then tell the officer of the watch a hail',
    'world: ship "Nancy": order hail the frigate: good day',
    'world: say as the officer of the watch: "Aye."',
    'world: say as the captain of the Nancy: "Good day."',
    'world: say as the lookout: "Sail ho."',
)
SEATS = {
    "the officer of the watch": lambda w: seat(w, officer),
    "the master": lambda w: seat(w, master),
    "the lookout": lambda w: seat(w, lookout),
    "the captain": lambda w: seat(w, captain),
    "the captain of the Nancy": lambda w: seat(K.station_world(w, "Nancy")[1], captain),
    "the officer of the Nancy": lambda w: seat(K.station_world(w, "Nancy")[1], officer),
    "the director": seat_the_director,
}


@pytest.mark.parametrize("who", SEATS)
def test_a_seat_made_later_holds_nothing_before_it_in_play_or_at_a_load(seas, tmp_path, who):
    w = game(seas)
    for words in BEFORE:
        if words.startswith("world: "):
            w.world_order(words.removeprefix("world: "))
        else:
            w.submit(words)
    D.player_word(w, "quiet, if you please")
    D.set_brief(w, "quiet-passage", source="the test, again")
    D.reveal(w)
    w.run(60)
    SEATS[who](w)
    w.run(60)
    loads_as_it_was_played(w, tmp_path)


def test_a_man_sent_aboard_another_ship_before_he_is_seated_carries_no_seat_with_him(
    seas, tmp_path
):
    """Mr Pearce goes aboard the Nancy, and a model takes the officer's station of his own ship
    after. In a replay the harness made for that station went with him, and took a visitor's
    station in the Nancy."""
    w = game(seas)
    assert w.submit("send the boat to the Nancy with Mr Pearce").kind == "order.accepted"
    man, nancy = w.people.find("Mr Pearce"), w.vessels.find("Nancy")
    for _ in range(90):
        w.run(10)
        if man.hull == nancy.id:
            break
    assert man.hull == nancy.id
    h = seat(w, officer)
    assert not h.visiting
    w.run(60)
    loads_as_it_was_played(w, tmp_path)


def test_a_visitor_who_has_stood_down_leaves_his_ship_to_her_book_by_every_road_of_a_load(
    seas, tmp_path
):
    """The other end of a seat (nudge 579): the Nancy's captain goes aboard us in her boat, and
    his model leaves its station there by its own word. We hail her while he visits, after he has
    stood down, and when we have sent him home; her book answers each time, in play and at a load
    by each road."""
    w = game(seas)
    seat_the_director(w)
    v = w.vessels.find("Nancy")
    done: list[str] = []

    def act(_last, _turns):
        if not done:
            done.append("sent the boat")
            order = f"send the boat to the {w.ship.name} with the captain"
            return reply("", call("submit_order", text=order), call("stand_by", until="one minute"))
        if h.visiting:
            return reply("", call("opt_out", reason="the watch is over"))
        return reply("", call("stand_by", until="one minute"))

    h = seat(v.crew, captain, act)
    man = v.crew.people.captain

    def until(there) -> None:
        for _ in range(180):
            w.run(10)
            if there():
                return
        raise AssertionError((man.hull, h.agent.released))

    def answered() -> bool:
        n = len(w.log)
        e = w.submit(HAIL)
        assert e.kind != "order.rejected", e.text
        w.run(5)
        return any(e.kind == "hail.answered" for e in list(w.log)[n:])

    until(lambda: man.hull == w.own.id)
    assert h.visiting and not h.agent.released and answered()
    until(lambda: h.agent.released)
    assert man.hull == w.own.id and answered()
    assert w.submit(f"send the boat to the Nancy with {man.name}").kind == "order.accepted"
    until(lambda: man.hull == v.id)
    assert answered()
    loads_as_it_was_played(w, tmp_path)
