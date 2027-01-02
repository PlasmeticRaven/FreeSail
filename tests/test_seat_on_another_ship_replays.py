"""The look's hook of carried fault 658 gives nothing that the look did not see.

Package 152's scene (found while it tried its own bundle joined with 261b5c7b2): the first
action with the scene of truth 7-901, the Renard's captain's station held by a model UNDER A
SEAT OF THE DIRECTOR's of one hour, our officer's a model's too. At a minute's tick she answers
between two ticks and strikes her colours. A replay by the acts gave that order BEFORE the
minute's look at her seat, inside the tick: "A cutter has struck her colours!" stood before the
officer's turn of that second, which the play has first.

A tick's number is on two kinds of act: what a station was given IN the second, which the look
counted, and what its door sent AFTER the whole second. The hook gives only in a second where
the look itself stood the station down (its budget spent), and only what stands before that
release in the record.

No program of any maker is started and no model asked: the stations are fakes of the tests'.
"""

from __future__ import annotations

import json

import pytest
from test_replies_placed import EVERY, FOUGHT_AT_SEED, answer, first_action, lines, seat

from freesail.agents import Reply, consent
from freesail.agents import director as D
from freesail.agents.agent import captain, officer
from freesail.agents.fake import Fake, call
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews, seats
from freesail.world.orders import director_seats

MODEL = "made-up-model-of-the-renard-3"


@pytest.mark.parametrize("stands_down", [False, True], ids=["an order", "an order and its leave"])
def test_what_a_door_sent_after_a_whole_minute_is_not_given_before_the_look(tmp_path, stands_down):
    """`stands_down`: in the same reply the station stands down by its own word, so that the
    second holds a release that is not the look's (giving before the look wherever the second
    held a release gave the order early there too)."""
    consent.Record(MODEL, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    world = first_action(FOUGHT_AT_SEED)  # (at the scenario's own, 7, no sixth broadside)
    world.consent_records_dir = str(tmp_path / "consent")
    world.scenario.director = {"models": [MODEL], "seats": 2, "seats_in_voyage": 4}
    D.set_brief(world, "quiet-passage", source="the test")
    e = world.world_order(f"seat: {MODEL} as captain of Renard for 1 hours", "the director")
    assert e.data["result"] == "done", e.text
    _, renard = crews.station_world(world, "Renard")
    cap = seat(renard, captain(EVERY, world=renard), MODEL)
    key = next(iter(director_seats(world)))
    taken, again = seats.taken(world, key, 0)
    assert taken is not None and not again
    off = seat(world, officer(EVERY, world=world), "the fake officer")
    idle = call("stand_by", until="a notable event")
    stand_by = Fake([idle], loop=True)
    lends = call("hand_over", note="Fight her by the book, Mr Webster.")
    strike = [call("submit_order", text="strike the colours")]
    if stands_down:
        strike.append(call("stand_down", note="She is struck."))
    fired, struck, lent = 0, -1, False
    while struck < 0 or world.clock.tick < struck + 20:
        assert world.clock.tick < 3000, "the cutter's sixth broadside on a minute was awaited"
        world.tick()
        t = world.clock.tick
        now = any(x.kind == "action.fired" and x.tick == t for x in world.log.tail(12))
        fired += now
        if cap.open_sample is not None and not cap.agent.released:
            if struck < 0 and fired >= 6 and now and t % 60 == 0:
                cap.deliver(Reply(calls=tuple(strike)))  # between two ticks, at a whole minute
                struck = t
            elif t % 7 == 0:
                cap.deliver(Reply(calls=(idle if lent else lends,)))
                lent = True
        if t % 11 == 0:
            answer([(off, stand_by)])
    assert struck % 60 == 0 and cap.agent.released is stands_down
    data = json.loads(json.dumps(world.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(json.loads(json.dumps(data)), ship_factory, road=road)
        assert lines(copy) == lines(world), road
        assert lines(copy.hulls[renard.id]) == lines(renard), road
        assert copy.log.digest() == world.log.digest(), road
