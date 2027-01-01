"""Carried fault 547: a station taken again under the seat it had is counted on, not admitted anew.

Found by a trial for carried fault 526 (31 December 2026). A director's seat that was not a
command-line door's was ADMITTED at every taking of its station: the door released and taken
again within the minute, or the game saved and read again and the door come back, and the
seat's samples or its hours began whole again, the owner's key spent past the budget the
director gave. An ordinary save and reload met it every time (standard cases 17 and 18).

The one rule is `world.seats.taken`: a first taking admits; a station taken again under the
seat it had is counted on from where it stood, with no second admission in the save. Each of
the three trials below failed before it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_agent_api import WEIGHTS, Game, _door, _granted, _reply  # noqa: E402

from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.world import seats  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

KEY = "own/officer of the watch"


def _seated(tmp_path: Path, budget: str) -> tuple[Game, dict[str, Any]]:
    g = Game(tmp_path)
    _granted(g, WEIGHTS)
    e = g.world.world_order(f"seat: {WEIGHTS} as officer for {budget}")
    assert e.data["result"] == "done", e.text
    return g, _door(g, "officer", WEIGHTS)


def _stand_by(g: Game, key: str, times: int, seconds: int = 600) -> None:
    for _ in range(times):
        _reply(g, "officer", key, "", ("stand_by", {"until": "ten minutes"}))
        g.driver.tick(seconds)


def _admissions(world: Any) -> list[dict[str, Any]]:
    return [e["seat_admitted"] for e in world.inputs if "seat_admitted" in e]


def _used(world: Any) -> str:
    return seats.used_words(world, KEY, director_seats(world)[KEY])


def _the_door_goes_and_comes_again(g: Game, key: str) -> dict[str, Any]:
    r = g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": key})
    assert r.status_code == 200, r.text
    assert KEY in director_seats(g.world)  # within the minute: the seat is still the director's
    return _door(g, "officer", WEIGHTS)


def test_the_door_gone_and_come_again_within_the_minute_counts_on_in_samples(tmp_path):
    g, a = _seated(tmp_path, "10 samples")
    assert "Admitted under the director's seat: 10 samples on the owner's key" in a["words"]
    _stand_by(g, a["key"], 3)
    officer = g.world.agents["officer of the watch"]
    spent = officer.agent.samples
    assert spent == 4 and _used(g.world) == "4 of 10 samples"
    again = _the_door_goes_and_comes_again(g, a["key"])
    seat = director_seats(g.world)[KEY]
    assert (seat["admitted"], seat["samples_at"]) == (0, 0)  # as at its first admission
    assert _admissions(g.world) == [{"seat": KEY, "samples_at": 0}]  # and no second in the save
    assert officer.agent.samples == spent + 1  # the taking's own sample, counted as any is
    assert _used(g.world) == "5 of 10 samples"
    assert "Taken again under the director's seat: 5 of 10 samples used" in again["words"]
    assert "Admitted under" not in again["words"]
    brief = next(t["content"] for t in again["turns"] if t["role"] == "operator")
    # the brief is made before the taking's own sample: four are used as it is written
    assert "counted on from where the seat stood (4 of 10 samples used so far)" in brief
    assert "counted from now" not in brief
    assert g.world.director_seats_made == 1  # no seat of the voyage counted for it
    # and the budget is spent when ITS samples are, not ten more: five stand-bys on
    _stand_by(g, again["key"], 6)
    assert officer.agent.released and KEY not in director_seats(g.world)
    assert officer.agent.samples <= 10


def test_a_seat_already_spent_is_stood_down_at_its_taking_again_and_not_a_minute_later(tmp_path):
    """Player B's edge on bcb5446c8: a seat whose budget was spent, its door dropped and come
    again before the game's next look (once a minute of the game's clock), had one sample more
    at each taking: 13 of 10 after three such at one stopped tick. The look is made at the
    taking again, and the clock here never moves."""
    g, a = _seated(tmp_path, "3 samples")
    officer = g.world.agents["officer of the watch"]
    key = a["key"]
    for _ in range(4):  # the clock stands: nothing but the takings themselves gives a sample
        if KEY not in director_seats(g.world):
            break
        r = g.http.post(
            "/api/agents/officer/release", json={"reason": "the door closed", "key": key}
        )
        assert r.status_code == 200, r.text
        key = _door(g, "officer", WEIGHTS)["key"]
    assert KEY not in director_seats(g.world) and officer.agent.released
    assert officer.agent.samples <= 3 + 1  # the taking that found it spent, and none after it
    assert "the director's budget of 3 samples is spent" in officer.agent.released_reason
    assert g.world.clock.tick == 0


def test_the_door_gone_and_come_again_counts_on_in_hours(tmp_path):
    g, a = _seated(tmp_path, "2 hours")
    _stand_by(g, a["key"], 1, seconds=3000)
    assert _used(g.world) == "0.8 of 2 hours"
    _the_door_goes_and_comes_again(g, a["key"])
    seat = director_seats(g.world)[KEY]
    assert seat["admitted"] == 0 and _used(g.world) == "0.8 of 2 hours"
    assert len(_admissions(g.world)) == 1


def test_a_save_read_again_and_the_door_come_back_counts_on(tmp_path):
    """Standard cases 17 and 18: an ordinary save and reload in the middle of a story. The seat
    is in the director's book as the save had it; the door that comes back for its station is
    taken again under it, and the count goes on."""
    g, a = _seated(tmp_path, "10 samples")
    _stand_by(g, a["key"], 3)
    assert _used(g.world) == "4 of 10 samples"
    path = tmp_path / "kept.json"
    with g.driver.lock:
        replay.save_to_file(g.world, path)
    back, _report = replay.load_report(path, ship_factory)
    assert _used(back) == "4 of 10 samples"
    g2 = Game(tmp_path, world=back)
    g2.world.consent_records_dir = g.records
    again = _door(g2, "officer", WEIGHTS)
    assert "Taken again under the director's seat: 4 of 10 samples used" in again["words"]
    seat = director_seats(g2.world)[KEY]
    assert (seat["admitted"], seat["samples_at"]) == (0, 0)
    assert _admissions(g2.world) == [{"seat": KEY, "samples_at": 0}]
    assert _used(g2.world) == "4 of 10 samples"


def test_a_first_taking_admits_as_it_did_and_a_station_held_before_counts_from_there(tmp_path):
    """What was right before is as it was: the first door for a seat is admitted, the budget
    counted from the station's count then, an input in the save."""
    g, a = _seated(tmp_path, "3 samples")
    seat = director_seats(g.world)[KEY]
    assert seat["admitted"] == g.world.clock.tick and seat["samples_at"] == 0
    assert g.world.inputs[-1]["seat_admitted"] == {"seat": KEY, "samples_at": 0}
    got, again = seats.taken(g.world, "own/nobody's", 0)
    assert got is None and again is False


def test_an_older_save_that_holds_two_admissions_replays_to_the_end_it_was_played_to(tmp_path):
    """A save made before this rule may hold a second admission of the same seat. It is an input
    as it was recorded, and a replay gives it again as it was: the seat ends as the play had it,
    counted from the second admission. Made here as the game before made it: the admission
    written a second time by the function that wrote it then. No care was needed beyond leaving
    the replay's giving of that input alone."""
    g, a = _seated(tmp_path, "10 samples")
    _stand_by(g, a["key"], 3)
    with g.driver.lock:
        seats.admit(g.world, KEY, g.world.agents["officer of the watch"].agent.samples)
    assert _admissions(g.world) == [{"seat": KEY, "samples_at": 0}, {"seat": KEY, "samples_at": 4}]
    _stand_by(g, a["key"], 2)
    played = dict(director_seats(g.world)[KEY])
    assert played["samples_at"] == 4 and _used(g.world) == "2 of 10 samples"
    data = json.loads(json.dumps(g.world.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert director_seats(copy)[KEY] == played, road
        assert _admissions(copy) == _admissions(g.world), road
        assert copy.log.digest() == g.world.log.digest(), road
