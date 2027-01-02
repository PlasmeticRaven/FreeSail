"""Carried fault 657 (the door's reader on abb550de2; package 151): a boat strikes no bell, and a
model stationed in a boat who stood by until a bell was never woken. The scene is by orders: the
Nancy's captain, a held station, goes down into his own boat and stands by."""

from __future__ import annotations

import pytest

from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
from freesail.agents.agent import captain
from freesail.world import boats as B
from tests import test_hails as H
from tests.test_boat_command import EVERY, nancy


@pytest.fixture(scope="module")
def ships(tmp_path_factory):
    at = tmp_path_factory.mktemp("bell-in-a-boat")
    return {"crewed": H._within_hail(H.CREWED, at / "crewed.ckpt")}


def _bell_words(n: int) -> str:
    from freesail.agents.agent import number_words

    return "one bell" if n == 1 else f"{number_words(n)} bells"


def _the_next_bell(w) -> str:
    """The words of the bell struck next, by the clock ('three bells')."""
    from datetime import timedelta

    from freesail import units

    at = w.clock.ship_time.replace(second=0, microsecond=0)
    for _ in range(40):
        at += timedelta(minutes=1)
        n = units.bells_at(at)
        if n is not None:
            return _bell_words(n)
    raise AssertionError("no bell in forty minutes")


@pytest.mark.parametrize("which", ["eight bells", "the next bell"])
def test_657_a_model_in_a_boat_standing_by_until_a_bell_is_woken_at_it(ships, which):
    w, _v = H.scene(ships)
    until = which if which == "eight bells" else _the_next_bell(w)
    bells = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
    hull = nancy(w)
    bid = ["go to the boat", "out oars"]
    turns: list[int] = []

    def act(_last, _turns):
        if bid:
            return reply("", call("submit_order", text=bid.pop(0)))
        turns.append(int(w.clock.tick))
        assert len(turns) < 6, turns
        # (woken once, he stands by for an urgent event, which a station with the deck may)
        return reply("", call("stand_by", until=until if len(turns) == 1 else "an urgent event"))

    policy = SamplingPolicy.in_lockstep(EVERY, "notable", "urgent")
    h = Harness(hull, captain(policy, world=hull), Fake([act], loop=True), save=lambda _w, _y: None)
    h.model_name, h.door = "the fake", "runner"
    h.start()
    me = hull.people.captain
    w.run(6 * EVERY)
    boat = w.hulls[str(me.hull)]
    assert B.is_boat(boat) and not bid
    want = bells[until.split()[0]]
    struck: list[int] = []
    for _ in range(9 * 60):  # by the minute, to the bell he waits for
        w.run(60)
        assert not [e for e in boat.log if e.kind == "clock.bell"]  # a boat strikes none
        struck = [
            e.tick for e in w.first_hull.log if e.kind == "clock.bell" and e.data["bells"] == want
        ]
        if struck:
            break
    assert len(struck) == 1, struck
    for bell in struck:
        assert any(bell <= t <= bell + 2 for t in turns), (bell, turns)


def test_657_a_bell_struck_while_the_answer_is_on_its_way_wakes_a_station_in_a_boat():
    """The officer's reader on 379fea5fa, a should: aboard, a bell struck while the model's
    answer was on its way ends the stand-by just taken for it, at once, and says so; in a boat
    it was missed (the look reads the log, and a boat's has no bell), and "until five bells"
    was then four hours more. The turn is opened five minutes before the bell and held; the
    answer comes five seconds after it."""
    from datetime import timedelta

    from freesail import units
    from freesail.agents.harness import IN_FLIGHT
    from tests.test_agents import A_WATCH_S, late, station
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    assert w.submit("go to the boat").kind == "person.aboard"
    boat = w.own
    assert B.is_boat(boat)
    to_bell, at = 0, w.clock.ship_time
    while units.bells_at(at + timedelta(seconds=to_bell)) is None or to_bell <= 400:
        to_bell += 1
    until = _bell_words(units.bells_at(at + timedelta(seconds=to_bell)))
    h = late(boat, station(every=to_bell - 300, patience=A_WATCH_S))
    h.deliver(reply(""))  # the start's turn handed back
    w.run(to_bell - 300)  # the interval opens a turn, which the door holds
    assert h.floor == "model"
    w.run(305)  # the bell's half hour passes; a boat strikes none
    assert not [e for e in boat.log if e.kind == "clock.bell"]
    h.deliver(reply("", call("stand_by", until=until)))
    assert h.agent.standing_by
    w.run(1)
    assert not h.agent.standing_by and h.floor == "model"
    (resumed,) = [e.text for e in boat.log if e.kind == "agent.resumed"]
    assert until.lower() in resumed.lower() and IN_FLIGHT in resumed, resumed
