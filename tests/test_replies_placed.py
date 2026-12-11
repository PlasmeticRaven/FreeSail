"""Package 138: a saved game with stations aboard replays to its own end (truths 7-900 to
7-909; docs/design/Report-Package138.md).

A door's reply comes between two ticks, after the inputs of its tick that came before it,
in the order the doors answered. Until this package a save kept only its tick and its count
of orders, and the replay by the transcript handed it back wherever its own sampling polled:
inside the tick, before the tick's inputs that are no orders, in the seats' order, and for a
station on another hull inside her own tick, in the middle of the World's. The replay parted
from the play, and the parting grew (one of the owner's saves of 10 December: a strike and
three broadsides gone, an officer's reply forty minutes late). A save now keeps each reply
with its place (`after_inputs`, `seq`, `between`; `replies_placed` at its top), and the
replay gives it there; a save from before with its stations' acts whole is replayed by its
acts; the loader checks its replay and says where it parted.

Every station here is the scripted fake's, behind a door that answers late (`RemoteModel`):
the scene's driver delivers each reply by `Harness.deliver` between two ticks, as the
game's server delivers a door's. A test reads the logs, the transcripts and the loader's
words by itself.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import captain, lookout, officer
from freesail.agents.fake import Fake, call, lookout_at_the_masthead
from freesail.agents.remote import RemoteModel
from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail.core.world import Scenario, build_stamp

FRIGATE = "data/ships/frigate-36.yaml"
FIRST_ACTION = "data/scenarios/first-action.yaml"
SAVES = Path(__file__).parent / "fixtures" / "pkg138"
EVERY = SamplingPolicy.in_lockstep(600, "notable", "urgent")


def lines(world: Any) -> list[tuple[int, str, str]]:
    return [(e.tick, e.kind, e.text) for e in world.log]


def seat(world: Any, station: Any, name: str) -> Harness:
    """A station behind a door that answers late, as the server's door is."""
    h = Harness(world, station, RemoteModel(), save=lambda w, why: None)
    h.model_name, h.door = name, "mcp"
    h.start()
    return h


def answer(seats: list[tuple[Harness, Fake]]) -> None:
    """Each station with a turn open answered now, between two ticks, in the order given."""
    for h, fake in seats:
        if h.open_sample is not None and not h.agent.released:
            h.deliver(fake.reply(h.turns))


def first_action() -> Any:
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(FIRST_ACTION)
    world = make_scenario_world(sf)
    begin(world, sf)
    return world


def save_and_load(world: Any, tmp: Path, name: str, **kw: Any) -> tuple[Any, Any, dict]:
    path = replay.save_to_file(world, tmp / name, checkpoint=False)
    loaded, report = replay.load_report(path, ship_factory, **kw)
    return loaded, report, json.loads(path.read_text())


# ---------------------------------------------------------------------------
# Truth 7-900, the gate's: two hours of the first action, three fake stations on two hulls,
# their replies at the awkward times, saved and loaded, the replay the play's line for line
# ---------------------------------------------------------------------------


def gate_scene() -> tuple[Any, Any, dict[str, Any]]:
    """The first action (the cutter against the Renard, fought by the rules captains), two
    hours. The cutter's officer of the watch (an order he is refused for want of the deck,
    and a stand-by, in one reply) and lookout, and the Renard's lookout, each behind a door
    that answers late. The replies come only at every twentieth tick, so during the
    evolutions and between two samples; at every hundred and twentieth in the other order
    from the seats' (two in one tick); at every two hundredth after a refused order of the
    player's in that tick. The cutter's lookout is stood down by its door with its turn open
    at 50 minutes, a reply of its door heard after that, and it is seated again at the
    hour. Returns the World, the Renard's hull and what the scene did."""
    from freesail.world import crews

    world = first_action()
    officer_fake = Fake(
        [
            Reply(
                calls=(
                    call("submit_order", text="haul the fore sheet aft"),
                    call("stand_by", until="a notable event"),
                )
            )
        ],
        loop=True,
    )
    off = seat(world, officer(EVERY, world=world), "the fake officer")
    look = seat(world, lookout(EVERY, world=world), "the fake lookout")
    _, renard = crews.station_world(world, "Renard")
    far = seat(renard, lookout(EVERY, world=renard), "the fake lookout of the Renard")
    seats = [
        (off, officer_fake),
        (look, lookout_at_the_masthead()),
        (far, lookout_at_the_masthead()),
    ]
    did = {"reversed": 0, "after_refused": 0, "heard_after": None}
    for _ in range(7200):
        world.tick()
        t = world.clock.tick
        if t % 20 == 0:
            due = [(h, f) for h, f in seats if h.open_sample is not None and not h.agent.released]
            if t % 120 == 0 and len(due) > 1:
                due.reverse()
                did["reversed"] += 1
            if t % 200 == 0 and due:
                world.submit("set the moonrakers")
                did["after_refused"] += 1
            answer(due)
        if t == 3000:
            look.door_act("stand_down", "the door's connection failed", "the MCP door")
            did["heard_after"] = look.heard_after_release(Reply(text="Aye, sir."), look.model_name)
        if t == 3600:
            look.reseat(RemoteModel(), identity="the fake lookout", door="mcp")
    return world, renard, did


@pytest.fixture(scope="module")
def gate(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    world, renard, did = gate_scene()
    loaded, report, data = save_and_load(world, tmp_path_factory.mktemp("gate"), "gate.json")
    return {
        "world": world,
        "renard": renard,
        "did": did,
        "loaded": loaded,
        "report": report,
        "data": data,
    }


def test_truth_7_900_a_game_of_two_hours_with_three_stations_on_two_hulls_replays_line_for_line(
    gate,
):
    world, renard, loaded, report = gate["world"], gate["renard"], gate["loaded"], gate["report"]
    # the scene is what it says: a fight, three stations on two hulls, every awkward moment
    assert sum(1 for e in world.log if e.kind == "action.fired") >= 20
    assert world.clock.tick == 7200
    held = replay.transcripts_in(gate["data"])
    assert set(held) == {"officer of the watch", "lookout", "renard/lookout"}
    assert gate["did"]["reversed"] >= 5 and gate["did"]["after_refused"] >= 5
    assert gate["did"]["heard_after"] is None  # heard and let be: nothing of it is in the game
    look = world.agents["lookout"]
    doors = [e["door"] for e in look.transcript if "door" in e]
    assert doors == ["stand_down", "reseat"]
    # a reply delivered while an evolution was in hand (hands aloft, a sail being set)
    open_evolutions = {e.tick for e in world.log if e.kind == "evolution.started"}
    replied = {e["tick"] for h in world.agents.values() for e in h.transcript if "reply" in e}
    assert any(t - 120 < r < t + 120 for t in open_evolutions for r in replied)
    # loaded by the game's own loader, by the transcript, and the play's to its end
    assert report.how == "replay" and report.road == replay.BY_TRANSCRIPT
    assert lines(loaded) == lines(world)
    assert lines(loaded.hulls[renard.id]) == lines(renard)
    assert loaded.state() == world.state()
    assert loaded.hulls[renard.id].state() == renard.state()
    for name, h in world.agents.items():
        assert loaded.agents[name].transcript == h.transcript, name
    assert (
        loaded.hulls[renard.id].agents["lookout"].transcript == renard.agents["lookout"].transcript
    )
    assert not any("parted" in w or "not the game as it was played" in w for w in report.words)
    # a hull's log at the end checked too, the ship named
    d = json.loads(json.dumps(gate["data"]))
    d["hulls"][0]["log_end"]["digest"] = "0" * 64
    assert replay.parting_words(d, loaded, None) == [
        "Its replay is not the game as it was played: the Renard's log at the save's end is not "
        f"the one the save was written with (its {len(renard.log)} lines as many as the play's, "
        "but not the same). From some tick before it the log is another game's from the same "
        "beginning."
    ]


# ---------------------------------------------------------------------------
# Truth 7-901: the parting that grows. The Renard's captain's station strikes her colours
# between two ticks, after the cutter's broadside of that tick; the transcript's road took
# it inside her own tick, before the cutter's guns, and a broadside of the play was lost
# ---------------------------------------------------------------------------


def strike_scene(ticks: int = 6100) -> tuple[Any, Any, int]:
    """The first action with the Renard's captain's station held by a fake that says nothing
    (empty replies, her rules captain fighting her) until the cutter's sixth broadside; in
    the tick of a broadside after it the station strikes the colours. The cutter's officer
    stands by at each turn. Ended before the cutter takes possession (another package's)."""
    from freesail.world import crews

    world = first_action()
    _, renard = crews.station_world(world, "Renard")
    cap = seat(renard, captain(EVERY, world=renard), "the fake captain of the Renard")
    off = seat(world, officer(EVERY, world=world), "the fake officer")
    stand_by = Fake([call("stand_by", until="a notable event")], loop=True)
    fired, struck = 0, -1
    for _ in range(ticks):
        world.tick()
        t = world.clock.tick
        now = any(e.kind == "action.fired" and e.tick == t for e in world.log.tail(12))
        fired += now
        if cap.open_sample is not None and not cap.agent.released:
            if struck < 0 and fired >= 6 and now:
                cap.deliver(Reply(calls=(call("submit_order", text="strike the colours"),)))
                struck = t
            elif t % 7 == 0:
                cap.deliver(Reply())
        if t % 11 == 0:
            answer([(off, stand_by)])
    return world, renard, struck


def test_truth_7_901_a_strike_between_two_ticks_comes_after_the_broadside_of_its_tick(tmp_path):
    world, renard, struck = strike_scene()
    fired = [e.tick for e in world.log if e.kind == "action.fired"]
    assert struck in fired  # the station struck in the tick of the cutter's broadside
    after = [t for t in fired if t > struck]
    struck_seen = [e.tick for e in world.log if e.kind == "action.enemy_struck"]
    assert after and struck_seen and struck_seen[0] == after[0]  # one broadside more, then
    loaded, report, _ = save_and_load(world, tmp_path, "strike.json")
    assert report.road == replay.BY_TRANSCRIPT
    again = [e.tick for e in loaded.log if e.kind == "action.fired"]
    assert again == fired  # every broadside of the play, the one after the strike's tick too
    assert [e.tick for e in loaded.log if e.kind == "action.enemy_struck"] == struck_seen
    assert len(loaded.log) == len(world.log) and lines(loaded) == lines(world)
    assert lines(loaded.hulls[renard.id]) == lines(renard)
    assert loaded.state() == world.state()


# ---------------------------------------------------------------------------
# Truth 7-902: two replies in one tick come back in the order the doors answered, and a
# reply after an input that is no order comes after it
# ---------------------------------------------------------------------------


def two_doors(case: str) -> Any:
    """The frigate, twenty minutes; the officer of the watch (an order refused for want of
    the deck) and the lookout (a hail) at every turn, a minute apart, their doors answering
    every fifth tick: (a) the lookout's first, the last seated; (b) both after the player's
    refused order of that tick."""
    world = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=22, gustiness=0.0, variability=0.0)
    )
    every = SamplingPolicy.in_lockstep(60, "notable", "urgent")
    off = seat(world, officer(every, world=world), "the fake officer")
    look = seat(world, lookout(every, world=world), "the fake lookout")
    seats = [
        (off, Fake([call("submit_order", text="set the royals")], loop=True)),
        (look, Fake([call("submit_order", text="hail Deck there! Nothing in sight.")], loop=True)),
    ]
    world.submit("set the topsails")
    for _ in range(1200):
        world.tick()
        if world.clock.tick % 5 == 0:
            if case == "a":
                answer(list(reversed(seats)))
            else:
                world.submit("set the moonrakers")
                answer(seats)
    return world


def late_seat() -> Any:
    """The frigate, ten minutes: the officer of the watch seated at the start, the lookout
    seated by his door at tick 100, between two ticks, after the officer's reply of that
    tick; their doors answer every tenth tick
    (package 138's reader: a station seated partway through was seated by the replay inside
    the World's tick, and held the station in the readings from tick 0)."""
    world = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=22, gustiness=0.0, variability=0.0)
    )
    every = SamplingPolicy.in_lockstep(60, "notable", "urgent")
    off = seat(world, officer(every, world=world), "the fake officer")
    seats = [(off, Fake([call("submit_order", text="set the royals")], loop=True))]
    world.submit("set the topsails")
    for _ in range(600):
        world.tick()
        if world.clock.tick % 10 == 0:
            answer(seats)
        if world.clock.tick == 100:
            # seated after the officer's reply of the same tick
            look = seat(world, lookout(every, world=world), "the fake lookout")
            hail = Fake(
                [call("submit_order", text="hail Deck there! Nothing in sight.")], loop=True
            )
            seats.append((look, hail))
    return world


def test_truth_7_902_c_a_station_seated_partway_through_replays_in_its_place(tmp_path):
    world = late_seat()
    seated = [e.tick for e in world.log if e.kind == "agent.stationed"]
    assert seated == [0, 100]
    at_100 = [e.kind for e in world.log if e.tick == 100]
    assert at_100.index("agent.refused") < at_100.index("agent.stationed")
    loaded, report, data = save_and_load(world, tmp_path, "late.json")
    assert report.road == replay.BY_TRANSCRIPT
    assert [e.tick for e in loaded.log if e.kind == "agent.stationed"] == seated
    assert lines(loaded) == lines(world)
    assert not any("parted" in w for w in report.words)


@pytest.mark.parametrize("case", ["a", "b"])
def test_truth_7_902_replies_come_back_in_the_doors_order_after_the_inputs_before_them(
    case, tmp_path
):
    world = two_doors(case)
    tick = 5
    played = [k for t, k, _ in lines(world) if t == tick]
    if case == "a":
        assert played.index("agent.hail") < played.index("agent.refused")
    else:
        assert played.index("order.rejected") < played.index("agent.refused")
    loaded, report, _ = save_and_load(world, tmp_path, f"two-{case}.json")
    assert report.road == replay.BY_TRANSCRIPT
    assert [k for t, k, _ in lines(loaded) if t == tick] == played
    assert lines(loaded) == lines(world)


# ---------------------------------------------------------------------------
# Truths 7-903 and 7-904: the saves that exist. A save from before (the trunk's, made by its
# own save call) with its stations' acts whole is replayed by them, the log as played, and
# the loader says so; one without them is loaded as before and told from which tick it may
# part
# ---------------------------------------------------------------------------


def trunk_save(name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    data = json.loads((SAVES / f"{name}.json").read_text())
    play = json.loads((SAVES / f"{name}.log.json").read_text())
    return data, play


def as_this_builds(data: dict[str, Any]) -> dict[str, Any]:
    """The save as this build's own (the owner's saves were loaded on the build that wrote
    them): its stamp and its builds this build's."""
    data = json.loads(json.dumps(data))
    data["build"] = build_stamp()
    data["builds"] = [build_stamp()]
    return data


def test_truth_7_903_a_save_from_before_with_its_stations_acts_is_replayed_by_them(tmp_path):
    data, play = trunk_save("pkg138-trunk-two-stations")
    assert "replies_placed" not in data and replay.acts_whole(data)
    by_transcript = replay.replay(data, ship_factory, road=replay.BY_TRANSCRIPT)
    assert [list(x) for x in lines(by_transcript)] != play["lines"]  # the fault, as it was
    for own in (False, True):
        d = as_this_builds(data) if own else data
        path = tmp_path / f"trunk-{own}.json"
        path.write_text(json.dumps(d))
        loaded, report = replay.load_report(path, ship_factory)
        assert report.how == "replay" and report.road == replay.BY_ACTS, own
        assert [list(x) for x in lines(loaded)] == play["lines"], own
        assert loaded.log.digest() == play["digest"], own
        said = " ".join(report.words)
        assert (
            "This save was made before each station's reply was kept with its place between "
            "the ticks, and so it is replayed by its stations' acts, which give the log as it "
            "was played." in said
        ), own
        assert "not its conversation as it was played" in said
        assert not any("parted" in w for w in report.words)


def test_truth_7_904_a_save_with_neither_is_loaded_as_before_and_told_from_which_tick(tmp_path):
    data, play = trunk_save("pkg138-trunk-two-stations")
    d = as_this_builds(data)
    for record in replay.agent_records(d):
        record.pop("acts", None)
    d.pop("station_acts", None)
    path = tmp_path / "neither.json"
    path.write_text(json.dumps(d))
    loaded, report = replay.load_report(path, ship_factory)
    assert report.road == replay.BY_TRANSCRIPT
    first = min(e["tick"] for r in replay.agent_records(d) for e in r["transcript"] if "reply" in e)
    said = " ".join(report.words)
    assert first == 20
    assert (
        "so from Morning watch (04:00), tick 20, its stations' first reply, its replay may "
        "part from what was played." in said
    ), said
    # another build's, replayed when asked: the same words beside the old
    path.write_text(json.dumps(dict(d, build={"name": "m7", "rules": "0000000000000000"})))
    with pytest.raises(replay.ReplayRefused):
        replay.load_report(path, ship_factory)
    _, anyway = replay.load_report(path, ship_factory, replay_anyway=True)
    assert any(
        "from Morning watch (04:00), tick 20, its stations' first reply, its replay may" in w
        for w in anyway.words
    )


# ---------------------------------------------------------------------------
# Truth 7-905: the loader knows when a replay has parted, says where, and says when the save
# was made on another system; it never refuses for it
# ---------------------------------------------------------------------------


def stood_by_reply_moved(tmp_path: Path) -> dict[str, Any]:
    """The officer standing by until eight bells at each turn, his door answering at every
    fifth tick, from twenty to noon to past it; in the save, his first reply copied to tick
    100, inside his stand-by, which noon ends."""
    world = make_world(
        7,
        FRIGATE,
        Scenario(
            wind_from_deg=0.0,
            wind_speed_kn=22,
            gustiness=0.0,
            variability=0.0,
            start_time=__import__("datetime").datetime(1805, 6, 1, 11, 40),
        ),
    )
    off = seat(world, officer(EVERY, world=world), "the fake officer")
    stand_by = Fake([call("stand_by", until="eight bells")], loop=True)
    for _ in range(1500):
        world.tick()
        if world.clock.tick % 5 == 0:
            answer([(off, stand_by)])
    data = json.loads(json.dumps(world.save()))
    entries = data["agents"][0]["transcript"]
    first = next(e for e in entries if e.get("between"))
    assert first["tick"] < 100 and not [e for e in entries if 100 <= e["tick"] < 1000], [
        e["tick"] for e in entries
    ]
    copy = dict(first, tick=100, seq=first["seq"] + 1)
    for e in entries:
        if e.get("seq", -1) > first["seq"]:
            e["seq"] += 1
    record = data["agents"][0]
    record["door_seqs"] = [n + (n > first["seq"]) for n in record.get("door_seqs") or []]
    entries.insert(entries.index(first) + 1, copy)
    later = [e for e in entries if e["tick"] > 100]
    assert all(e is not copy for e in later)
    return data


def test_truth_7_905_the_loader_says_where_a_replay_parted_and_on_which_system(tmp_path):
    world = two_doors("a")
    path = replay.save_to_file(world, tmp_path / "game.json", checkpoint=False)
    data = json.loads(path.read_text())

    def load(d: dict[str, Any]) -> Any:
        p = tmp_path / "changed.json"
        p.write_text(json.dumps(d))
        loaded, report = replay.load_report(p, ship_factory)
        assert report.how == "replay"  # said, never refused
        return report.words

    assert not any("parted" in w or "as it was played:" in w for w in load(data))
    # (i) a reply whose place has no turn of its station open: the tick and the station (a
    # station standing by until eight bells, its reply given again inside the stand-by)
    words = load(stood_by_reply_moved(tmp_path))
    assert any(
        "Its replay parted from the game as it was played at Forenoon watch (11:41), tick 100: "
        "the officer of the watch's reply came with no turn of the station's open to take it. "
        "From there the log is another game's from the same beginning." == w
        for w in words
    ), words
    # (ii) a station's journal that is not the play's
    d = json.loads(json.dumps(data))
    journal = d["agent_journals"]["officer of the watch"]
    journal[4]["text"] = "Not what was written."
    words = load(d)
    assert any(
        f", tick {journal[4]['tick']}: a station's journal is not the one played." in w
        for w in words
    ), words
    # (iii) the log at the end that is not the one the save was written with
    d = json.loads(json.dumps(data))
    d["log_end"]["digest"] = "0" * 64
    words = load(d)
    assert any(
        "Its replay is not the game as it was played: the log at the save's end is not the one "
        f"the save was written with (its {len(world.log)} lines as many as the play's, but not "
        "the same)." in w
        for w in words
    ), words
    # where it parted and the system was another, said; and not said where it did not part
    d["system"] = {"kind": "Windows", "python": "3.12"}
    import platform
    import sys

    here = f"{platform.system()}, Python {sys.version_info[0]}.{sys.version_info[1]}"
    assert any(
        w == f"It was made on another system (Windows, Python 3.12; this is {here}): a long day's "
        "last hours can sail otherwise on another system, which may be the reason."
        for w in load(d)
    )
    d = json.loads(json.dumps(data))
    d["system"] = {"kind": "Windows", "python": "3.12"}
    assert not any("another system" in w for w in load(d))  # it did not part
    d["log_end"]["digest"] = "0" * 64
    del d["system"]
    assert not any("system" in w for w in load(d))  # a save that names none: nothing said
    # (iv) a reply of the replayed span never given
    d = json.loads(json.dumps(data))
    entries = d["agents"][1]["transcript"]
    extra = dict(entries[-1], tick=1100, after_inputs=len(d["inputs"]) + 5, seq=10**6)
    entries.append(extra)
    words = load(d)
    assert any(
        "Its replay parted from the game as it was played at Morning watch (04:18), tick 1100: "
        "the lookout's reply was never given." in w
        for w in words
    ), words
    # (v) a reply taken inside the loop in play and given later by the replay
    d = stood_by_reply_moved(tmp_path)
    copy = next(e for e in d["agents"][0]["transcript"] if e["tick"] == 100)
    del copy["between"]
    words = load(d)
    assert any(
        "at Forenoon watch (11:41), tick 100: the officer of the watch's reply, taken at it in "
        "play, was given at tick 1200." in w
        for w in words
    ), words


# ---------------------------------------------------------------------------
# Truth 7-906: a save loaded to an earlier tick, by either road, is the play's to that tick
# ---------------------------------------------------------------------------


def test_truth_7_906_a_save_loaded_to_an_earlier_tick_is_the_plays_to_it_by_either_road(tmp_path):
    world = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=22, gustiness=0.0, variability=0.0)
    )
    every = SamplingPolicy.in_lockstep(60, "notable", "urgent")
    off = seat(world, officer(every, world=world), "the fake officer")
    look = seat(world, lookout(every, world=world), "the fake lookout")
    seats = [
        (look, Fake([call("submit_order", text="hail Deck there! Nothing in sight.")], loop=True)),
        (off, Fake([call("submit_order", text="set the royals")], loop=True)),
    ]
    world.submit("set the topsails")
    at = {}
    for _ in range(1200):
        world.tick()
        t = world.clock.tick
        if t % 5 == 0:
            world.submit("set the moonrakers")
            answer(seats)
        if t in (300, 605):
            at[t] = lines(world)
    path = replay.save_to_file(world, tmp_path / "game.json", checkpoint=False)
    data = json.loads(path.read_text())
    before = as_this_builds(data)
    before.pop("replies_placed")
    old = tmp_path / "before.json"
    old.write_text(json.dumps(before))
    for p, road in ((path, replay.BY_TRANSCRIPT), (old, replay.BY_ACTS)):
        for tick, played in at.items():
            loaded, report = replay.load_report(p, ship_factory, until_tick=tick)
            assert report.road == road
            assert loaded.clock.tick == tick
            assert lines(loaded) == played, (road, tick)
            assert not any("parted" in w for w in report.words), (road, tick)


# ---------------------------------------------------------------------------
# Truth 7-907: a game with no station replays as it did, byte for byte
# ---------------------------------------------------------------------------


SCENARIOS_UNSEATED = (
    "data/scenarios/first-action.yaml",
    "data/scenarios/first-passage.yaml",
    "data/scenarios/merchant-brig.yaml",
)


@pytest.mark.parametrize("scenario", SCENARIOS_UNSEATED)
def test_truth_7_907_a_game_with_no_station_replays_as_it_did(scenario, tmp_path):
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(scenario)
    world = make_scenario_world(sf)
    begin(world, sf)
    world.run(3600)
    loaded, report, data = save_and_load(world, tmp_path, "unseated.json")
    assert report.road == replay.BY_TRANSCRIPT and replay.agent_records(data) == []
    assert loaded.log.digest() == world.log.digest()
    assert data["log_end"] == {"lines": len(world.log), "digest": world.log.digest()}
    assert report.words == [
        "Replayed from its journal: there is no checkpoint beside the save. The save is this "
        f"build's ({replay.build_words(build_stamp())})."
    ]


def test_truth_7_907_the_trunks_save_of_a_game_with_no_station_loads_to_its_digest(tmp_path):
    data, play = trunk_save("pkg138-trunk-no-station")
    path = tmp_path / "trunk.json"
    path.write_text(json.dumps(as_this_builds(data)))
    loaded, report = replay.load_report(path, ship_factory)
    assert loaded.log.digest() == play["digest"] and len(loaded.log) == play["lines"]
    assert len(report.words) == 1 and report.words[0].startswith("Replayed from its journal")


# ---------------------------------------------------------------------------
# Truth 7-908: what a save holds of each reply's place, and of the game's end
# ---------------------------------------------------------------------------


def test_truth_7_908_a_save_keeps_each_reply_with_its_place_and_the_log_at_its_end(tmp_path):
    world = two_doors("b")
    look = world.agents["lookout"]
    look.door_act("journal", "Nothing in sight all the forenoon.", "out of turn")
    played = dict(look.transcript[-1])
    world.run(30)
    path = replay.save_to_file(world, tmp_path / "game.json", checkpoint=False)
    data = json.loads(path.read_text())
    assert data["format"] == 1 and data["replies_placed"] == 1
    # the door's act as it always was written, its number beside the transcript
    assert played == {
        "tick": 1200,
        "after_orders": len(world.journal),
        "after_inputs": len(world.inputs),
        "door": "journal",
        "reason": "Nothing in sight all the forenoon.",
        "by": "out of turn",
    }
    record = next(r for r in data["agents"] if r["station"]["name"] == "lookout")
    assert len(record["door_seqs"]) == 1
    assert set(data["system"]) == {"kind", "python"}
    assert data["log_end"] == {"lines": len(world.log), "digest": world.log.digest()}
    entries = [e for r in replay.agent_records(data) for e in r["transcript"]]
    replies = [e for e in entries if "reply" in e]
    assert replies and all({"after_inputs", "seq"} <= set(e) for e in replies)
    # a door's act keeps its words; its number is beside the transcript, in its order
    doors = [n for r in replay.agent_records(data) for n in r.get("door_seqs") or []]
    doors += [r["stationed_seq"] for r in replay.agent_records(data)]
    assert all(
        set(e) == {"tick", "after_orders", "after_inputs", "door", "reason", "by"}
        for e in entries
        if "door" in e
    )
    seqs = sorted([e["seq"] for e in replies] + doors)
    assert seqs == list(range(len(seqs)))  # one count across every station
    # a reply delivered between two ticks says so, after the player's refused order of its
    # tick (an input and no order); the first turn's, taken as the station was seated, not
    assert all(e.get("between") for e in replies if e["tick"] > 0)
    inputs = data["inputs"]
    for e in replies:
        if e["tick"] % 5 == 0 and e["tick"] > 0:
            before = inputs[e["after_inputs"] - 1]
            assert before["tick"] == e["tick"] and before["order"] == "set the moonrakers"
    # the officer's and the lookout's replies of one tick in the order they came
    by_tick: dict[int, list[tuple[int, str]]] = {}
    for r in replay.agent_records(data):
        for e in r["transcript"]:
            if "reply" in e:
                by_tick.setdefault(e["tick"], []).append((e["seq"], r["station"]["name"]))
    assert [n for _, n in sorted(by_tick[10])] == ["officer of the watch", "lookout"]


# ---------------------------------------------------------------------------
# Truth 7-909: a station taken up after a load by its acts is given what a station seated
# again is given, and the loader says what stands of the captain's word
# ---------------------------------------------------------------------------


def test_truth_7_909_a_station_taken_up_after_a_load_by_its_acts_is_given_its_journal(tmp_path):
    data, play = trunk_save("pkg138-trunk-two-stations")
    path = tmp_path / "trunk.json"
    path.write_text(json.dumps(as_this_builds(data)))
    loaded, report = replay.load_report(path, ship_factory)
    assert report.road == replay.BY_ACTS
    h = loaded.agents["officer of the watch"]
    # what the captain's word allowed, and the deck, stand as they stood at the save
    assert [g.said() for g in h.grants()] == play["grants"] and h.agent.deck == play["deck"]
    assert (
        "the deck, the stand-by and what the captain's word allowed it stand as they stood at "
        "the save." in " ".join(report.words)
    )
    door = Fake(["Aye, sir."])
    h.take_over(door)
    # the brief and the situation after it, the first data from the game (package 117)
    last = max(i for i, t in enumerate(h.turns) if t.role == "operator")
    brief = " ".join(
        t.content if isinstance(t.content, str) else json.dumps(t.content, ensure_ascii=False)
        for t in h.turns[last:]
    )
    assert (
        "The last handover note in this station's journal, written by the fake officer at " in brief
        and "Topsails set, the wind steady at north; the captain allows a tack if the land closes."
        in brief
    )
    assert "The station's journal: " in brief and "read_journal reads it back" in brief
    # its conversation is not the one played: no reply of the play's is in it
    assert not any(t.role == "model" for t in h.turns)
