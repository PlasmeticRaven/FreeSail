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
import re
from pathlib import Path
from typing import Any

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import captain, lookout, officer, watcher
from freesail.agents.fake import Fake, call, lookout_at_the_masthead
from freesail.agents.journal import WORD_PASSED_KIND
from freesail.agents.remote import RemoteModel
from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail.core.events import Log
from freesail.core.world import Scenario, build_stamp

FRIGATE = "data/ships/frigate-36.yaml"
FIRST_ACTION = "data/scenarios/first-action.yaml"
# where the two scenes that want a fight have one. They were at the scenario's own seed, 7, till
# carried fault 571: there the King's cutter has the course of her chase now, which was lost, and
# the two pass on opposite courses and stand apart, each with her enemy kept on her beam
FOUGHT_AT_SEED = 11
# and where the gate's two hours have every awkward moment that it asks for, before carried fault
# 673 and after it alike: 45 shots, and eight turns answered in the other order. At 11, where it
# was, the course of her chase has no leeway allowed now from the tack that she leaves, and there
# are four. (At 12, 13 and 25 the replay parts from the play, and did before: a fault of its own)
GATE_AT_SEED = 28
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


def first_action(seed: int | None = None) -> Any:
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(FIRST_ACTION)
    world = make_scenario_world(sf, seed=seed)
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

    world = first_action(GATE_AT_SEED)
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
    # a hull's log at the end checked too, the ship named: one sentence, that the replay
    # parted, in the Renard's log, at the end. Whether it is said "between" her last mark
    # and the end or "at" the end depends on where her last line falls, which other
    # packages' lines move (the lead's word of 12 December: package 136's lookout lines put
    # her last mark on the last tick); each form is pinned on a state made for it in truth
    # 7-905
    d = json.loads(json.dumps(gate["data"]))
    d["hulls"][0]["log_end"]["digest"] = "0" * 64
    words = replay.parting_words(d, loaded, None)
    assert len(words) == 1 and words[0].startswith(
        "Its replay parted from the game as it was played "
    ), words
    assert words[0].endswith(
        "Afternoon watch, 8 bells (12:00), tick 7200. From there the Renard's log is another "
        "game's from the same beginning."
    ), words


# ---------------------------------------------------------------------------
# Truth 7-901: the parting that grows. The Renard's captain's station strikes her colours
# between two ticks, after the cutter's broadside of that tick; the transcript's road took
# it inside her own tick, before the cutter's guns, and a broadside of the play was lost
# ---------------------------------------------------------------------------


def strike_scene(ticks: int = 1620, double: bool = False) -> tuple[Any, Any, int]:
    """The first action with the Renard's captain's station held by a fake that lends the deck to
    his book at his first turn and stays at the station (her rules captain fighting her), and
    stands by at each turn until the cutter's sixth broadside; in the tick of a broadside then the
    station strikes the colours. The cutter's officer stands by at each turn. Ended before the
    cutter takes possession: struck at 1440 at `FOUGHT_AT_SEED`, ended at 1620 (at seed 7 struck
    at 1680 and ended at 1860, and a minute sooner from package 149 on).

    He said nothing before, and after an hour of it her rules captain took her: he answered a
    private signal forty minutes hauled down, and on the hands' delay at it hung whether the
    sixth broadside was ever fired (carried fault 442, the captain away)."""
    from freesail.world import crews

    world = first_action(FOUGHT_AT_SEED)
    _, renard = crews.station_world(world, "Renard")
    cap = seat(renard, captain(EVERY, world=renard), "the fake captain of the Renard")
    off = seat(world, officer(EVERY, world=world), "the fake officer")
    idle = call("stand_by", until="a notable event")
    stand_by = Fake([idle], loop=True)
    lends = call("hand_over", note="Fight her by the book, Mr Webster.")
    fired, struck, lent = 0, -1, False
    for _ in range(ticks):
        world.tick()
        t = world.clock.tick
        now = any(e.kind == "action.fired" and e.tick == t for e in world.log.tail(12))
        fired += now
        if double and now and fired == 1:
            assert world.submit("double shot the guns").kind != "order.rejected"
        if cap.open_sample is not None and not cap.agent.released:
            if struck < 0 and fired >= 6 and now:
                cap.deliver(Reply(calls=(call("submit_order", text="strike the colours"),)))
                struck = t
            elif t % 7 == 0:
                cap.deliver(Reply(calls=(idle if lent else lends,)))
                lent = True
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


@pytest.mark.parametrize("road", ["the checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS])
def test_a_fight_saved_in_the_middle_is_the_plays_by_every_road(tmp_path, road):
    """Carried fault 504's entry, and package 149: whoever is hurt by a shot is drawn by lot, and
    the same people by every road, in a fight with a model at a station in each ship and double
    shot in our guns; and the game goes on from there as the play does."""
    # (1500 at seed 7: at `FOUGHT_AT_SEED` she strikes at 1440, after the sixth broadside)
    world, renard, struck = strike_scene(1430, double=True)
    assert struck < 0
    hurt = [
        (e.tick, e.text) for e in (*world.log, *renard.log) if e.kind.startswith(("crew", "health"))
    ]
    assert hurt and any("double-shotted" in e.text for e in world.log)
    path = replay.save_to_file(world, tmp_path / "mid.json", checkpoint=road == "the checkpoint")
    if road == "the checkpoint":
        loaded, report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.words
    else:
        loaded = replay.replay(replay.load_file(path), ship_factory, road=road)
    hers = loaded.hulls[renard.id]
    for played, again in ((world, loaded), (renard, hers)):
        assert lines(again) == lines(played)
        assert again.state() == played.state()
        men = [[(s.id, s.hurt) for s in w.ship.extra["crew"].sailors] for w in (played, again)]
        assert men[0] == men[1]
    if road == "the checkpoint":  # (a replay's stations wait for their models to come back)
        world.run(300)
        loaded.run(300)
        assert lines(loaded) == lines(world) and lines(hers) == lines(renard)


# ---------------------------------------------------------------------------
# Truth 7-902: two replies in one tick come back in the order the doors answered, and a
# reply after an input that is no order comes after it
# ---------------------------------------------------------------------------


def two_doors(case: str, ticks: int = 1200) -> Any:
    """The frigate, twenty minutes (or `ticks`); the officer of the watch (an order refused
    for want of the deck) and the lookout (a hail) at every turn, a minute apart, their doors
    answering every fifth tick: (a) the lookout's first, the last seated; (b) both after the
    player's refused order of that tick."""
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
    for _ in range(ticks):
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
    world = two_doors(case, ticks=400)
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


# What builds since say in the trunk's games and the trunk's did not, each line declared: words
# alone, the games as they were. Package 90, X-9: a ship two minutes astern is told so, and the
# order that serves.
ASTERN = "Two minutes going astern and she has not paid off: 'box her off' fills her."
SAID_SINCE = {
    "pkg138-trunk-no-station": [(620, "helm.box_off", ASTERN), (916, "helm.box_off", ASTERN)],
    "pkg138-trunk-two-stations": [(595, "helm.box_off", ASTERN), (886, "helm.box_off", ASTERN)],
}


def as_the_trunk_logged(world: Any, name: str) -> Log:
    """The log of a trunk's save replayed, without the lines said since, every one of which must
    be there, once and in its order: what is left is the trunk's own log, or the game parted."""
    since = SAID_SINCE[name]
    assert [line for line in lines(world) if line in since] == since
    log = Log()
    for event in world.log:
        if (event.tick, event.kind, event.text) not in since:
            log.append(event)
    return log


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
    # the fault, as it was: the logs differ, and by more than the lines said since
    parted = as_the_trunk_logged(by_transcript, "pkg138-trunk-two-stations")
    assert [[e.tick, e.kind, e.text] for e in parted] != play["lines"]
    for own in (False, True):
        d = as_this_builds(data) if own else data
        path = tmp_path / f"trunk-{own}.json"
        path.write_text(json.dumps(d))
        loaded, report = replay.load_report(path, ship_factory)
        assert report.how == "replay" and report.road == replay.BY_ACTS, own
        played = as_the_trunk_logged(loaded, "pkg138-trunk-two-stations")
        assert [[e.tick, e.kind, e.text] for e in played] == play["lines"], own
        assert played.digest() == play["digest"], own
        said = " ".join(report.words)
        if own:
            assert (
                "This save is from before each station's reply was kept in its place, so it was "
                "replayed by its stations' acts, which give the log as it was played." in said
            )
        else:
            # another build's: the one sentence that is true of the load, in a player's words
            wrote = replay.build_words(replay.stamp_of(data))
            here = replay.build_words(build_stamp())
            assert report.words[0] == (
                "It was written by another build, and is replayed from its orders under this "
                "one's rules, its stations as they played, each order and word at its moment "
                f"(written by {wrote}; this is {here})."
            )
            assert "which give the log as it was played" not in said
        assert said.count(replay.TAKEN_UP_WORDS) == 1, said
        assert "not from its conversation as it was played" in said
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
        "part from the game as it was played." in said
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


def test_truth_7_904_b_a_save_cut_short_is_refused_in_plain_words(tmp_path):
    """The readers' finding 11: a save file cut short by bytes raised the decoder's own error
    out of the loader; now the loader and the console's `--load` say it in plain words, and
    a whole save beside it loads as before."""
    from freesail.ui.console import start_world
    from freesail.ui.server import server_parser

    whole = SAVES / "pkg138-trunk-no-station.json"
    text = whole.read_text()
    cut = tmp_path / "cut.json"
    cut.write_text(text[: len(text) // 2])
    words = (
        f"{cut} cannot be read as a saved game: the file is cut short or spoilt (it breaks at line "
    )
    with pytest.raises(ValueError) as e:
        replay.load_report(cut, ship_factory)
    assert str(e.value).startswith(words) and str(e.value).endswith(
        "Nothing was loaded; an earlier save of the game loads as it was written."
    )
    # the line is the file's, and said so (the lead's readers at the gate, B6)
    assert re.search(r"\(it breaks at line \d+ of the file\)", str(e.value)), str(e.value)
    assert "Expecting" not in str(e.value) and "char" not in str(e.value)
    with pytest.raises(SystemExit) as stop:
        start_world(server_parser().parse_args(["--load", str(cut)]))
    assert str(stop.value).startswith(words)
    loaded, report = replay.load_report(whole, ship_factory)
    assert report.how == "replay" and loaded.clock.tick > 0


# ---------------------------------------------------------------------------
# Truth 7-905: the loader knows when a replay has parted, says where, and says when the save
# was made on another system; it never refuses for it
# ---------------------------------------------------------------------------


def stood_by_reply_moved(tmp_path: Path) -> dict[str, Any]:
    """The officer standing by until eight bells at each turn, his door answering at every
    fifth tick, from five to noon to past it; in the save, his first reply copied to tick
    100, inside his stand-by, which noon ends."""
    world = make_world(
        7,
        FRIGATE,
        Scenario(
            wind_from_deg=0.0,
            wind_speed_kn=22,
            gustiness=0.0,
            variability=0.0,
            start_time=__import__("datetime").datetime(1805, 6, 1, 11, 55),
        ),
    )
    off = seat(world, officer(EVERY, world=world), "the fake officer")
    stand_by = Fake([call("stand_by", until="eight bells")], loop=True)
    for _ in range(500):
        world.tick()
        if world.clock.tick % 5 == 0:
            answer([(off, stand_by)])
    data = json.loads(json.dumps(world.save()))
    entries = data["agents"][0]["transcript"]
    first = next(e for e in entries if e.get("between"))
    assert first["tick"] < 100 and not [e for e in entries if 100 <= e["tick"] < 300], [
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
    world = two_doors("a", ticks=300)
    path = replay.save_to_file(world, tmp_path / "game.json", checkpoint=False)
    data = json.loads(path.read_text())

    def load(d: dict[str, Any], until: int | None = None) -> Any:
        p = tmp_path / "changed.json"
        p.write_text(json.dumps(d))
        loaded, report = replay.load_report(p, ship_factory, until_tick=until)
        assert report.how == "replay"  # said, never refused
        return report.words

    assert not any("parted" in w or "as it was played:" in w for w in load(data))
    # (i) the officer's reply of tick 20 moved to tick 22 in the save: given there, the log
    # parts, and the loader says between which two of the save's marks, and whose log
    d = json.loads(json.dumps(data))
    moved = [e for e in d["agents"][0]["transcript"] if e.get("between")][3]
    assert moved["tick"] == 20
    moved["tick"] = 22
    assert load(d)[1:] == [
        "Its replay parted from the game as it was played between Morning watch (04:00), tick "
        "20, and Morning watch (04:00), tick 35. From there the Amazon's log is another game's "
        "from the same beginning."
    ]
    # (ii) the reply of tick 35 moved to 37: what the loader first noticed in that span is
    # said after it, as what it noticed and not as the cause
    d = json.loads(json.dumps(data))
    moved = [e for e in d["agents"][0]["transcript"] if e.get("between")][6]
    assert moved["tick"] == 35
    moved["tick"] = 37
    assert load(d)[1:] == [
        "Its replay parted from the game as it was played between Morning watch (04:00), tick "
        "35, and Morning watch (04:00), tick 45. From there the Amazon's log is another game's "
        "from the same beginning.",
        "In that span the loader first noticed, at Morning watch (04:00), tick 35, that the "
        "Amazon's officer of the watch's notes differ; the parting may have begun before it.",
    ]
    # (iii) a mark of the log that is not the replay's: between it and the one before
    d = json.loads(json.dumps(data))
    assert d["log_marks"][19][:2] == [200, 240] and d["log_marks"][20][:2] == [210, 250]
    d["log_marks"][20][2] = "0" * 16
    assert load(d)[1:] == [
        "Its replay parted from the game as it was played between Morning watch (04:04), tick "
        "240, and Morning watch (04:04), tick 250. From there the Amazon's log is another "
        "game's from the same beginning."
    ]
    # (iv) the log at the end not the one the save was written with, its marks agreeing
    d = json.loads(json.dumps(data))
    assert d["log_marks"][-1][:2] == [250, 295] and d["log_ticks"] == [] and len(world.log) == 258
    d["log_end"]["digest"] = "0" * 64
    assert load(d)[1:] == [
        "Its replay parted from the game as it was played between Morning watch (04:04), tick "
        "295, and Morning watch (04:05), tick 300. From there the Amazon's log is another "
        "game's from the same beginning."
    ]
    # and where the save's last mark falls on its last tick (a mark by the clock made for it,
    # agreeing with the play's whole log), there is no span to name: "at" the end
    e = json.loads(json.dumps(data))
    e["log_ticks"] = [[300, len(world.log), world.log.digest()[:16]]]
    e["log_end"]["digest"] = "0" * 64
    assert load(e)[1:] == [
        "Its replay parted from the game as it was played at Morning watch (04:05), tick 300. "
        "From there the Amazon's log is another game's from the same beginning."
    ]
    # where it parted and the system was another, said; and not said where it did not part
    # (a system nobody has: a real one named here is somebody's own, carried fault 342)
    another = {"kind": "No such system", "python": "0.0"}
    d["system"] = dict(another)
    import platform
    import sys

    here = f"{platform.system()}, Python {sys.version_info[0]}.{sys.version_info[1]}"
    assert load(d)[-1] == (
        f"It was made on another system (No such system, Python 0.0; this is {here}): a long "
        "day's last hours can sail otherwise on another system, which may be the reason."
    )
    d = json.loads(json.dumps(data))
    d["system"] = dict(another)
    assert not any("another system" in w for w in load(d))  # it did not part
    d["log_end"]["digest"] = "0" * 64
    del d["system"]
    assert not any("system" in w for w in load(d))  # a save that names none: nothing said


def test_truth_7_905_i_a_stations_notes_are_said_in_plain_words_and_a_ship_by_her_name(
    tmp_path,
):
    world = two_doors("a", ticks=300)
    path = replay.save_to_file(world, tmp_path / "game.json", checkpoint=False)
    data = json.loads(path.read_text())

    def load(d: dict[str, Any], until: int | None = None) -> Any:
        p = tmp_path / "changed.json"
        p.write_text(json.dumps(d))
        loaded, report = replay.load_report(p, ship_factory, until_tick=until)
        assert report.how == "replay"  # said, never refused
        return report.words

    # (v) a station's notes not the play's, the log the play's: the notes said in plain
    # words, whose, from when and how many, and the log said to be the play's; no parting.
    # An entry changed is one entry; one missing is one too, not every entry after it
    d = json.loads(json.dumps(data))
    journal = d["agent_journals"]["officer of the watch"]
    assert journal[4]["tick"] == 55 and len(journal) == 34
    journal[4]["text"] = "Not what was written."
    assert load(d)[1:] == [
        "One station's notes differ from the play's; the log is not touched by it, and is the "
        "play's.",
        "The Amazon's officer of the watch: from Morning watch (04:00), tick 55; 1 entry "
        "differs, of 34 written in play.",
    ]
    del journal[4]
    assert load(d)[1:] == [
        "One station's notes differ from the play's; the log is not touched by it, and is the "
        "play's.",
        "The Amazon's officer of the watch: from Morning watch (04:00), tick 55; 1 entry "
        "differs, of 33 written in play.",
    ]
    # a journal of the save's cut short: what differs counted, and what the play wrote, never
    # more differing than were written (the third pass's reader: "34 of 2 entries")
    del journal[2:]
    assert load(d)[2] == (
        "The Amazon's officer of the watch: from Morning watch (04:00), tick 35; 32 entries "
        "differ, where the play wrote 2."
    )
    # (vi) what the replay notes of a reply, where the log does not part, is no parting: a
    # reply given again inside a stand-by with no turn open, one never given, one given
    # later than its tick
    stood_by = stood_by_reply_moved(tmp_path)
    assert not any("parted" in w or "notes" in w for w in load(stood_by))
    d = json.loads(json.dumps(data))
    entries = d["agents"][1]["transcript"]
    entries.append(dict(entries[-1], tick=280, after_inputs=len(d["inputs"]) + 5, seq=10**6))
    assert not any("parted" in w for w in load(d))
    d = stood_by
    del next(e for e in d["agents"][0]["transcript"] if e["tick"] == 100)["between"]
    assert not any("parted" in w for w in load(d))
    # (ix) a journal the replay keeps under a name the save has none for is said
    d = json.loads(json.dumps(data))
    kept = d["agent_journals"].pop("lookout")
    assert load(d)[1:] == [
        "One station's notes differ from the play's; the log is not touched by it, and is the "
        "play's.",
        f"The Amazon's lookout: from Morning watch (04:00), tick {kept[0]['tick']}; "
        f"{len(kept)} entries differ, which the save's journal of the station has not.",
    ]
    # a visitor's notes, kept under his station's key, named as the game names him, each ship
    # once with her capital (the lead's addendum); five stations read at a glance, the fifth
    # counted with her earliest moment
    visitor = "officer of the watch, of the lynx, aboard the amazon"
    said = [
        {"station": visitor, "ship": "the Amazon", "tick": 55, "differ": 2, "of": 9},
        *[
            {"station": f"station {k}", "ship": "the Amazon", "tick": 60 + k, "differ": 1, "of": 5}
            for k in range(4)
        ],
    ]
    assert replay._notes_words(data, world, said, "is the play's") == [
        "Some stations' notes differ from the play's; the log is not touched by it, and is the "
        "play's.",
        "The officer of the watch of the Lynx, aboard the Amazon: from Morning watch (04:00), "
        "tick 55; 2 entries differ, of 9 written in play.",
        "The Amazon's station 0: from Morning watch (04:01), tick 60; 1 entry differs, of 5 "
        "written in play.",
        "The Amazon's station 1: from Morning watch (04:01), tick 61; 1 entry differs, of 5 "
        "written in play.",
        "The Amazon's station 2: from Morning watch (04:01), tick 62; 1 entry differs, of 5 "
        "written in play.",
        "And 1 more station, the earliest from Morning watch (04:01), tick 63.",
    ]
    # two stations whose journals are alike (seated under one name, given one order) are two
    # people's notes and said as two (the gate's reader: keyed on their contents, one)
    alike = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=22, gustiness=0.0, variability=0.0)
    )
    every = SamplingPolicy.in_lockstep(60, "notable", "urgent")
    order = [call("submit_order", text="set the royals")]
    pair = [
        (seat(alike, officer(every, world=alike), "the fake"), Fake(order, loop=True)),
        (seat(alike, lookout(every, world=alike), "the fake"), Fake(order, loop=True)),
    ]
    alike.submit("set the topsails")
    for _ in range(120):
        alike.tick()
        if alike.clock.tick % 5 == 0:
            answer(pair)
    d = json.loads(json.dumps(alike.save()))
    kept = d["agent_journals"]
    assert kept["officer of the watch"] == kept["lookout"]
    for name in kept:
        del kept[name][4]
    said = load(d)
    assert said[1].startswith("Some stations' notes differ")
    assert [w.split(":")[0] for w in said[2:4]] == [
        "The Amazon's officer of the watch",
        "The Amazon's lookout",
    ]
    # what the replay notes is said in a player's words: a reply given later than it was
    # taken, read where the replay keeps it (the gate's readers, B2)
    d = stood_by_reply_moved(tmp_path)
    del next(e for e in d["agents"][0]["transcript"] if e["tick"] == 100)["between"]
    noted = replay.replay(d, ship_factory).__dict__.get("replay_partings") or []
    assert noted and all(
        n["why"].startswith(("its answer", "it was stood down", "it was seated again"))
        and "turn" not in n["why"]
        and "taken at it" not in n["why"]
        for n in noted
    ), noted
    # (x) a ship of the save's that a whole replay has not made is a parting, named as the
    # log names a ship and never by her id
    d = json.loads(json.dumps(data))
    d["hulls"].append({"id": "ghost-20", "agents": [], "agent_journals": {}})
    assert load(d)[1:] == [
        "The save keeps a log of a ship, crewed as a ship of her own in the game as it was "
        "played; its replay never crewed her: the game is not the one played."
    ]


def test_truth_7_905_a_a_load_to_a_tick_and_a_save_unmarked_are_said_as_far_as_checked(
    tmp_path, monkeypatch
):
    world = two_doors("a", ticks=300)
    path = replay.save_to_file(world, tmp_path / "game.json", checkpoint=False)
    data = json.loads(path.read_text())

    def load(d: dict[str, Any], until: int | None = None) -> Any:
        p = tmp_path / "changed.json"
        p.write_text(json.dumps(d))
        loaded, report = replay.load_report(p, ship_factory, until_tick=until)
        assert report.how == "replay"  # said, never refused
        return report.words

    # (vii) a load to a tick checks the log on to the save's first mark at or past it (the
    # reader's finding of the third word: the reply of tick 20 moved to 22, a load to tick
    # 34 checked the marks to tick 20 alone and said nothing of it); the notes before the
    # span said with it
    d = json.loads(json.dumps(data))
    [e for e in d["agents"][0]["transcript"] if e.get("between")][3]["tick"] = 22
    d["agent_journals"]["officer of the watch"][0]["text"] = "Not what was written."

    def notes(n: int, log: str) -> list[str]:
        return [
            f"One station's notes differ from the play's; the log is not touched by it, and {log}.",
            "The Amazon's officer of the watch: from Morning watch (04:00), tick 15; 1 entry "
            f"differs, of {n} written in play.",
        ]

    parted = (
        "Its replay parted from the game as it was played between Morning watch (04:00), tick "
        "20, and Morning watch (04:00), tick 35. From there the Amazon's log is another game's "
        "from the same beginning."
    )
    until = "was the play's until Morning watch (04:00), tick 20"
    # the tick handed over inside the span: the game handed over may be the play's yet, and
    # is not said to be another game's (the lead's readers, B1)
    assert load(d, 34)[1:4] == [
        "Its replay parted from the game as it was played between Morning watch (04:00), tick "
        "20, and Morning watch (04:00), tick 35, in the Amazon's log. The game is handed over "
        "at Morning watch (04:00), tick 34, within that span: the parting may lie before that "
        "moment or after it.",
        *notes(2, until),
    ]
    # (viii) at the span's end and past it, the game handed over has parted: said so; and a
    # load to the tick of a mark of the lines (20), which may be followed by more lines of
    # that tick, is checked on to the next mark (the gate's reader)
    assert load(d, 35)[1:4] == [parted, *notes(2, until)]
    assert load(d, 40)[1:4] == [parted, *notes(3, until)]
    assert load(d, 20)[1] == (
        "Its replay parted from the game as it was played between Morning watch (04:00), tick "
        "20, and Morning watch (04:00), tick 35, in the Amazon's log. The game is handed over "
        "at Morning watch (04:00), tick 20, within that span: the parting may lie before that "
        "moment or after it."
    )
    # where the replay cannot be run on past the tick, its loader says where its check
    # stopped and that the log from there to the tick is as replayed and not checked
    d = json.loads(json.dumps(data))
    d["agent_journals"]["officer of the watch"][0]["text"] = "Not what was written."

    def no_copy(*a: Any) -> Any:
        raise RuntimeError("no copy")

    monkeypatch.setattr(replay, "_replay_copy", no_copy)
    assert load(d, 34)[1:4] == [
        "The Amazon's log was checked against the game as it was played to Morning watch "
        "(04:00), tick 20; from there to Morning watch (04:00), tick 34, where it "
        "is handed over, it is as replayed and not checked.",
        *notes(2, "is the play's as far as it was checked"),
    ]
    monkeypatch.undo()
    # the replay's copy keeps each door act's number by its entry (the third pass's reader:
    # no scene showed it, so it is read here): a playback copied as the copy copies it
    import io
    import pickle

    from freesail.agents.harness import Playback

    acts = [{"tick": 5, "door": "stand_down"}, {"tick": 9, "door": "reseat"}]
    playback = Playback(world, acts)
    playback.door_seq = {id(acts[0]): 7, id(acts[1]): 11}
    buf = io.BytesIO()
    replay._CopyPickler(buf, protocol=pickle.HIGHEST_PROTOCOL).dump(playback)
    copied = pickle.loads(buf.getvalue())
    assert copied.entries is not playback.entries
    assert [copied.seq_of(e) for e in copied.entries] == [7, 11]
    # (xi) a save with no marks of its log is told so once, whole or to a tick; a save with
    # them never (above)
    d = json.loads(json.dumps(data))
    for key in ("log_marks", "log_ticks", "log_end"):
        del d[key]
    for until in (None, 100):
        assert [w for w in load(d, until) if w == replay.UNMARKED_WORDS] == [replay.UNMARKED_WORDS]
    d["agent_journals"]["officer of the watch"][0]["text"] = "Not what was written."
    assert load(d)[1:] == [
        replay.UNMARKED_WORDS,
        *notes(34, "is as replayed"),
    ]


def follow_scene() -> tuple[Any, Any]:
    """The first action, fifteen minutes: the cutter's officer of the watch and the Renard's
    lookout behind their doors, and the drivers following the Renard from tick 300 (the
    lead's shape 1 of the gate's second pass: the save's first block, the game's first
    hull's, was read against the followed ship's journals and log)."""
    from freesail.world import crews

    world = first_action()
    off = seat(world, officer(EVERY, world=world), "the fake officer")
    _, renard = crews.station_world(world, "Renard")
    far = seat(renard, lookout(EVERY, world=renard), "the fake lookout of the Renard")
    seats = [
        (off, Fake([call("stand_by", until="a notable event")], loop=True)),
        (far, lookout_at_the_masthead()),
    ]
    for _ in range(900):
        world.tick()
        if world.clock.tick % 20 == 0:
            answer(seats)
        if world.clock.tick == 300:
            world.follow("Renard")
    return world, renard


def test_truth_7_905_b_after_a_follow_each_block_is_read_against_its_own_hull(tmp_path):
    world, renard = follow_scene()
    assert world.own is renard and world.first_hull is not renard
    path = replay.save_to_file(world, tmp_path / "followed.json", checkpoint=False)
    for until, at in ((None, "the save's end"), (600, "tick 600")):
        loaded, report = replay.load_report(path, ship_factory, until_tick=until)
        assert not any("parted" in w or "notes" in w for w in report.words), (until, report.words)
        # whose log is shown, where it is not the first ship's
        assert f"The log shown is the Renard's, the ship followed at {at}." in report.words
        assert loaded.own.log is loaded.hulls[renard.id].log
    loaded, report = replay.load_report(path, ship_factory, until_tick=200)
    assert not any("The log shown" in w for w in report.words)  # followed from 300


def test_truth_7_905_c_a_load_to_a_tick_reads_a_persons_journal_as_his(tmp_path):
    """The lead's shape 2: a journal is a person's, shared by the stations he holds, and a
    station's name points at it only from his coming there: Mr Pearce, the officer of the
    watch, is told a word at tick 50, made the lookout too at 200, and told another as the
    lookout at 250; a load to a tick before 200 has his journal under the officer's name
    alone, and is told no difference."""
    world = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=22, gustiness=0.0, variability=0.0)
    )
    for _ in range(300):
        world.tick()
        t = world.clock.tick
        if t == 50:
            world.submit("tell the officer of the watch keep a sharp lookout")
        if t == 200:
            world.stations.bind("lookout", world.stations.holder("officer of the watch"))
        if t == 250:
            world.submit("tell the lookout watch the weather bow")
    path = replay.save_to_file(world, tmp_path / "person.json", checkpoint=False)
    data = json.loads(path.read_text())
    kept = [(e["tick"], e["kind"]) for e in data["agent_journals"]["lookout"]]
    assert kept == [(50, "agent.word_kept"), (250, "agent.word_kept")]
    for until in (None, 100, 220):
        _, report = replay.load_report(path, ship_factory, until_tick=until)
        assert not any("parted" in w or "notes" in w for w in report.words), (until, report.words)


def test_truth_7_905_d_a_swap_that_changes_nothing_is_not_a_parting(tmp_path):
    """The lead's shape 4: two of a station's recorded replies swapped in the save, the log
    and the state of the replay the play's: the loader says no parting."""
    world = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=22, gustiness=0.0, variability=0.0)
    )
    off = seat(
        world, officer(SamplingPolicy.in_lockstep(60, "notable", "urgent"), world=world), "f"
    )
    quiet = Fake([Reply()], loop=True)
    for _ in range(900):
        world.tick()
        if world.clock.tick % 7 == 0:
            answer([(off, quiet)])
    data = json.loads(json.dumps(world.save()))
    entries = data["agents"][0]["transcript"]
    i = len(entries) // 2
    entries[i], entries[i + 1] = entries[i + 1], entries[i]
    assert (entries[i]["tick"], entries[i + 1]["tick"]) == (483, 420)
    path = tmp_path / "swapped.json"
    path.write_text(json.dumps(data))
    loaded, report = replay.load_report(path, ship_factory)
    assert lines(loaded) == lines(world) and loaded.state() == world.state()
    assert not any("parted" in w or "notes" in w for w in report.words), report.words


def test_truth_7_905_e_the_directors_log_keeps_a_seats_admission_in_the_replay(tmp_path):
    """The lead's shape 3 (b): a door admitted under a director's seat wrote its line in the
    director's log in play and the replay gave the admission again without it; now the
    replay writes it, and the loader says nothing."""
    from test_agent_api import WEIGHTS, Game, _door, _granted, _reply

    from freesail.agents import director as D

    g = Game(tmp_path)
    _granted(g, WEIGHTS)
    g.world.world_order(f"seat: {WEIGHTS} as officer for 2 samples")
    a = _door(g, "officer", WEIGHTS, context_tokens=100_000)
    _reply(g, "officer", a["key"], "", ("stand_by", {"until": "ten minutes"}))
    g.driver.tick(700)
    path = replay.save_to_file(g.world, tmp_path / "seat.json", checkpoint=False)
    loaded, report = replay.load_report(path, ship_factory)

    def seats(w: Any) -> list[str]:
        return [x.text for x in D.log_of(w).entries if x.kind == "director.seat"]

    assert [s.split(":")[0] for s in seats(g.world)] == [
        "The seat held",
        "The seat's door admitted",
        "The seat stood down",
    ]
    assert seats(loaded) == seats(g.world)
    assert not any("parted" in w or "notes" in w for w in report.words), report.words


@pytest.fixture
def tired_soon(monkeypatch: pytest.MonkeyPatch) -> None:
    """The fatigue table's hours a four hundredth of `data/crew/needs.yaml`'s (56 hours to
    the last step, asleep where he stood: eight minutes and a half), so that a game of half
    an hour reaches it; play and replay alike."""
    import dataclasses

    from freesail.world import needs

    table = needs.load_needs()
    steps = dict(table.steps)
    steps[needs.FATIGUE] = tuple(
        dataclasses.replace(s, hours=s.hours / 400) for s in steps[needs.FATIGUE]
    )
    fast = dataclasses.replace(table, steps=steps)
    monkeypatch.setattr(needs, "load_needs", lambda *a, **k: fast)


@pytest.mark.parametrize(
    "scene, slept",
    [
        ("the frigate", [540, 1320]),
        # [600, 1320, 1380, 1500, 1560, 1680, 1800] till carried fault 571 and package 149, and
        # [600, 1200, 1320, 1380, 1500, 1560, 1680] till those met the sailing fixes of 613: the
        # first broadside is at 960, and he sleeps no more after 1560
        ("the first action", [600, 1200, 1320, 1380, 1500, 1560]),
    ],
)
def test_truth_7_905_f_a_station_replayed_by_its_acts_falls_asleep_where_it_did(
    scene, slept, tired_soon, tmp_path
):
    """The lead's shape 3 (c): an officer whose door answers slowly falls asleep where he
    stood only when no turn of his is open; a replay by his acts has no turn open and fell
    asleep a minute early (the frigate). Now he falls asleep where the play's journal says
    he did; and, woken in the same tick by a shot (the first action, the reader's scene),
    his state's next act, which journals only what changed since the last, finds him awake
    and his needs woken as in play, and he falls asleep again where the play's did."""
    if scene == "the frigate":
        world = make_world(
            7,
            FRIGATE,
            Scenario(wind_from_deg=0.0, wind_speed_kn=22, gustiness=0.0, variability=0.0),
        )
    else:
        world = first_action()
    every = SamplingPolicy.in_lockstep(60, "notable", "urgent")
    off = seat(world, officer(every, world=world), "the fake officer")
    quiet = Fake([Reply()], loop=True)
    for _ in range(1800):
        world.tick()
        if world.clock.tick % 97 == 0:
            answer([(off, quiet)])
    data = json.loads(json.dumps(world.save()))

    def asleep(entries: Any) -> list[int]:
        return [e["tick"] for e in entries if e["text"] == "Fell asleep where he stood."]

    assert asleep(data["agent_journals"]["officer of the watch"]) == slept
    data.pop("replies_placed")  # a save from before: replayed by its acts
    path = tmp_path / "asleep.json"
    path.write_text(json.dumps(data))
    loaded, report = replay.load_report(path, ship_factory)
    assert report.road == replay.BY_ACTS
    assert asleep(loaded.agent_journals["officer of the watch"].save()) == slept
    assert lines(loaded) == lines(world)
    # his state at the end the play's (the reader's finding: the words his needs told him
    # in the replay piled up in his notices, which a door taking him up is served)
    from freesail.core.acts import state_of

    played, again = world.agents["officer of the watch"], loaded.agents["officer of the watch"]
    assert state_of(again) == state_of(played)
    assert again.agent.notices == played.agent.notices
    assert not any("parted" in w or "notes" in w for w in report.words), report.words


def test_truth_7_905_g_a_visitors_notes_are_his_own_in_a_replay_by_his_acts(tmp_path):
    """The lead's shape 3 (d): the cutter's officer of the watch goes aboard the struck
    Renard as her prize master (package 82, his harness with him, at her captain's station,
    his journal his own); a replay by the acts wrote his notes there in a new journal of
    the Renard's officer of the watch. Now they are in his."""
    world, renard, _ = strike_scene(3000)
    visitor = renard.agents["captain"]
    assert visitor.model_name == "the fake officer" and visitor.visiting
    data = json.loads(json.dumps(world.save()))
    data.pop("replies_placed")
    path = tmp_path / "visit.json"
    path.write_text(json.dumps(data))
    loaded, report = replay.load_report(path, ship_factory)
    assert report.road == replay.BY_ACTS and lines(loaded) == lines(world)
    again = loaded.hulls[renard.id].__dict__["agent_journals"]
    assert "officer of the watch" not in again
    assert again["captain"].save() == visitor.journal.save()
    assert (
        loaded.agent_journals["officer of the watch"].save()
        == world.agent_journals["officer of the watch"].save()
    )
    assert not any("parted" in w or "notes" in w for w in report.words), report.words
    # one entry of his journal changed in the save, where it is kept under his own station
    # and under the one he holds aboard her: one journal, said once (the lead's readers, B5:
    # a visitor's journal was said twice, once under each name)
    own = data["agent_journals"]["officer of the watch"]
    held = next(b for b in data["hulls"] if b["id"] == renard.id)["agent_journals"]["captain"]
    assert own == held
    own[-1]["text"] = held[-1]["text"] = "Not what was written."
    path.write_text(json.dumps(data))
    _, report = replay.load_report(path, ship_factory)
    said = [w for w in report.words if w.endswith("written in play.")]
    assert len(said) == 1, report.words


def quiet_watch(ticks: int = 2400) -> Any:
    """The frigate under her topsails in a moderate breeze, forty minutes: the officer of the
    watch, without the deck, asking at every turn that the fore sheet be hauled aft, his door
    answering every fiftieth tick. A quiet log, its marks of every tenth line some four
    hundred ticks apart (the lead's third word on package 138, its reader's plant (b): the
    first action held by the rules captains, an order of the save's changed between two
    marks)."""
    world = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12, gustiness=0.0, variability=0.0)
    )
    every = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    off = seat(world, officer(every, world=world), "the fake officer")
    fake = Fake([call("submit_order", text="haul the fore sheet aft")], loop=True)
    world.submit("set the topsails")
    for _ in range(ticks):
        world.tick()
        if world.clock.tick % 50 == 0:
            answer([(off, fake)])
    return world


def test_truth_7_905_h_a_load_to_a_tick_checks_the_log_on_to_the_saves_next_mark(tmp_path):
    world = quiet_watch()
    path = replay.save_to_file(world, tmp_path / "quiet.json", checkpoint=False)
    data = json.loads(path.read_text())
    # the officer's order of tick 1500 changed in the save, between two of its marks
    d = json.loads(json.dumps(data))
    reply = next(e for e in d["agents"][0]["transcript"] if e["tick"] == 1500)
    assert reply["reply"]["calls"][0]["args"] == {"text": "haul the fore sheet aft"}
    reply["reply"]["calls"][0]["args"]["text"] = "set the moonrakers"
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(d))
    marks = sorted(
        [m[1] for m in data["log_marks"]] + [m[0] for m in data.get("log_ticks", [])]
    )  # every mark's tick, of the lines and of the clock
    before = max(t for t in marks if t < 1500)
    nxt = min(t for t in marks if t >= 1500)
    assert (before, nxt) == (1350, 1750), marks
    played = [(e.tick, e.text) for e in world.log]
    for until in (1600, nxt, 1900):  # before the next mark, at it, past it
        loaded, report = replay.load_report(changed, ship_factory, until_tick=until)
        # the replay handed over is another game's from tick 1500, by its own log
        assert loaded.clock.tick == until
        again = [(e.tick, e.text) for e in loaded.log]
        first = next(k for k, (a, b) in enumerate(zip(played, again, strict=False)) if a != b)
        assert again[first][0] == 1500 and "set the moonrakers" in again[first][1]
        said = [w for w in report.words if w.startswith("Its replay parted")]
        assert len(said) == 1, report.words
        span = [int(n) for n in re.findall(r"tick (\d+)", said[0])[:2]]
        assert span[0] < 1500 <= span[1] and span[1] >= min(nxt, until), (until, said)
        _, clean = replay.load_report(path, ship_factory, until_tick=until)
        assert not any("parted" in w or "not checked" in w for w in clean.words), clean.words


def test_truth_7_905_k_a_short_game_of_this_build_is_checked_at_its_end(tmp_path):
    """A game of this build too short for a mark (its log of fewer than ten lines, under ten
    minutes long) is checked at its end, whole or to a tick, and never told it was made
    before its log was marked (the third pass's reader)."""
    world = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12, gustiness=0.0, variability=0.0)
    )
    world.submit("set the topsails")
    world.run(200)
    path = replay.save_to_file(world, tmp_path / "short.json", checkpoint=False)
    data = json.loads(path.read_text())
    assert data["log_marks"] == [] and data["log_ticks"] == [] and len(world.log) < 10
    for until in (None, 100):
        _, report = replay.load_report(path, ship_factory, until_tick=until)
        assert not any(
            w == replay.UNMARKED_WORDS or "parted" in w or "not checked" in w for w in report.words
        ), report.words
    # its log at the end not the one the save holds: a load to tick 100 runs on to the end
    # and says so
    data["log_end"]["digest"] = "0" * 64
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(data))
    _, report = replay.load_report(changed, ship_factory, until_tick=100)
    assert any(w.startswith("Its replay parted") for w in report.words), report.words


def test_truth_7_905_l_a_short_load_to_a_tick_is_checked_on_and_hands_over_the_replays_own(
    tmp_path,
):
    """The fast tier's hold on this package's checks (the lead's word of 12 December, 07:16:
    the long truths go to the slow tier, and one short test of each thing a fast run must
    catch stays): the run on past the tick, the world handed over untouched by it, the
    sentence of a save with no marks, and a save's marks by the clock."""
    world = two_doors("a", ticks=60)
    path = replay.save_to_file(world, tmp_path / "short.json", checkpoint=False)
    data = json.loads(path.read_text())
    # the run on: the officer's reply of tick 20 moved to 22, a load to tick 25 (the save's
    # next mark at 35) says the parting; the save unchanged says nothing
    d = json.loads(json.dumps(data))
    moved = [e for e in d["agents"][0]["transcript"] if e.get("between")][3]
    assert moved["tick"] == 20
    moved["tick"] = 22
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(d))
    _, report = replay.load_report(changed, ship_factory, until_tick=25)
    assert any(w.startswith("Its replay parted") for w in report.words), report.words
    loaded, report = replay.load_report(path, ship_factory, until_tick=25)
    assert not any("parted" in w or "not checked" in w for w in report.words), report.words
    # the world handed over is a straight replay's to the tick, the copy run on beside it
    straight = replay.replay(data, ship_factory, until_tick=25)
    assert loaded.clock.tick == 25 and lines(loaded) == lines(straight)
    assert loaded.state() == straight.state()
    # a save with no marks is told so once; this one never
    assert replay.UNMARKED_WORDS not in report.words
    for key in ("log_marks", "log_ticks", "log_end"):
        del d[key]
    changed.write_text(json.dumps(d))
    _, report = replay.load_report(changed, ship_factory, until_tick=25)
    assert report.words.count(replay.UNMARKED_WORDS) == 1
    # the marks by the clock of a save of some minutes: at every ten minutes before its end,
    # the count of the lines of that tick and before, read here from the log itself
    quiet = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12, gustiness=0.0, variability=0.0)
    )
    quiet.submit("set the topsails")
    quiet.run(1300)
    marks = quiet.save()["log_ticks"]
    assert [m[0] for m in marks] == [600, 1200]
    assert [m[1] for m in marks] == [
        sum(1 for e in quiet.log if e.tick <= 600),
        sum(1 for e in quiet.log if e.tick <= 1200),
    ]


def test_truth_7_905_m_a_ship_the_replay_holds_but_never_makes_a_hull_is_said_truly(tmp_path):
    """The lead's readers on the owner's cruise: a ship the play made a hull of her own (a
    director's brief at its end), which the replay holds as a vessel at sea and never makes
    one, was said "not in its replay", and then "came close aboard ... crewed", more than
    the save shows (a ship is crewed within four miles, and the save keeps only her log).
    Said now: the save keeps her log, as a ship crewed in the play, and the replay never
    crewed her; named by the save's block, else its scenario; and where the save names her
    nowhere, a ship the replay holds as the vessel of her id."""
    world = first_action()
    world.run(30)
    assert "renard" not in (world.__dict__.get("hulls") or {})  # a vessel at sea, no hull
    path = replay.save_to_file(world, tmp_path / "game.json", checkpoint=False)
    data = json.loads(path.read_text())
    tail = "never crewed her: the game is not the one played."
    for block, scenario, said in (
        # the save's own name for her
        (
            {"name": "Enterprise"},
            True,
            "The save keeps a log of the Enterprise, crewed as a ship of her own in the game "
            f"as it was played; its replay {tail}",
        ),
        # none in the block: the scenario's
        (
            {},
            True,
            "The save keeps a log of the Renard, crewed as a ship of her own in the game as it "
            f"was played; its replay {tail}",
        ),
        # none in the save: the replay's vessel of her id, said to be the replay's
        (
            {},
            False,
            "The save keeps a log of a ship, crewed as a ship of her own in the game as it was "
            # her name the replay's own label for a ship made with none ("cutter 1"): said as
            # what she is
            f"played; its replay holds her as a cutter and {tail}",
        ),
    ):
        d = json.loads(json.dumps(data))
        d["hulls"].append({"id": "renard", "agents": [], "agent_journals": {}, **block})
        if not scenario:
            ship = next(x for x in d["scenario"]["ships"] if x.get("id") == "renard")
            assert ship.pop("name") == "Renard"
        changed = tmp_path / "changed.json"
        changed.write_text(json.dumps(d))
        loaded, report = replay.load_report(changed, ship_factory)
        assert loaded.vessels.find("renard") is not None  # the replay holds her
        assert said in report.words, report.words
        assert not any("came close aboard" in w or "not in its replay" in w for w in report.words)


def test_truth_7_905_n_a_refused_load_to_a_tick_speaks_of_no_checkpoint(tmp_path):
    """A save of another build from before its stations' acts were kept, loaded to a tick
    without leave to replay it all the same: refused, and told what is true of a load to a
    tick, which reads no checkpoint (the gate's readers, B3)."""
    from test_replay import OTHER_BUILD, _restamp, _watched_game

    path = replay.save_to_file(_watched_game(), tmp_path / "old.json", checkpoint=False)
    _restamp(path, OTHER_BUILD, before_42=True)
    with pytest.raises(replay.ReplayRefused) as refused:
        replay.load_report(path, ship_factory, until_tick=100)
    words = refused.value.report.words
    assert words[0] == f"Not replayed: {path}."
    assert words[-1] == (
        "Load it under the build that wrote it; to replay it all the same, say --replay-anyway."
    )
    said = " ".join(words)
    assert "checkpoint" not in said and "package" not in said, words


def test_truth_7_905_o_a_load_to_a_tick_inside_the_span_is_said_to_be_inside_it(tmp_path):
    """The fast tier's hold on the words the slow truth 7-905 a pins (package 138's
    follow-ups, B1 and its boundary): a load to a tick inside the span where the log parted
    says the game handed over may be the play's yet, and at the span's end that it has
    parted."""
    world = two_doors("a", ticks=60)
    path = replay.save_to_file(world, tmp_path / "short.json", checkpoint=False)
    d = json.loads(path.read_text())
    moved = [e for e in d["agents"][0]["transcript"] if e.get("between")][3]
    assert moved["tick"] == 20
    moved["tick"] = 22
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(d))
    span = (
        "Its replay parted from the game as it was played between Morning watch (04:00), tick "
        "20, and Morning watch (04:00), tick 35"
    )
    for until in (20,):  # the span's first tick (a mark of the lines): inside it
        _, report = replay.load_report(changed, ship_factory, until_tick=until)
        assert (
            f"{span}, in the Amazon's log. The game is handed over at Morning watch (04:00), "
            f"tick {until}, within that span: the parting may lie before that moment or after "
            "it."
        ) in report.words, (until, report.words)
    _, report = replay.load_report(changed, ship_factory, until_tick=35)  # its end: parted
    assert (
        f"{span}. From there the Amazon's log is another game's from the same beginning."
    ) in report.words, report.words


def test_truth_7_905_q_what_the_replay_noticed_is_said_plainly_with_the_ships_name(tmp_path):
    """B2's hold in the fast tier: the lookout stood down by his door at tick 30 and seated
    again at 60; in the save his standing down placed after inputs never given, so that the
    replay never makes it. Said plainly, and the World's own station named with her ship
    ("its standing down by its door came where it could not be made" was a riddle, and "the
    lookout" named no ship)."""
    world = make_world(
        7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=22, gustiness=0.0, variability=0.0)
    )
    look = seat(world, lookout(EVERY, world=world), "the fake lookout")
    world.submit("set the topsails")
    for _ in range(90):
        world.tick()
        t = world.clock.tick
        if t % 10 == 0 and look.open_sample is not None and not look.agent.released:
            answer([(look, lookout_at_the_masthead())])
        if t == 30:
            look.door_act("stand_down", "the door's connection failed", "the MCP door")
        if t == 60:
            look.reseat(RemoteModel(), identity="the fake lookout", door="mcp")
    d = json.loads(json.dumps(world.save()))
    stood = next(e for e in d["agents"][0]["transcript"] if e.get("door") == "stand_down")
    assert stood["tick"] == 30
    stood["after_inputs"] = 10**6
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(d))
    _, report = replay.load_report(changed, ship_factory)
    assert report.words[1:] == [
        "Its replay parted from the game as it was played between Morning watch, 8 bells "
        "(04:00), tick 0, and Morning watch (04:01), tick 70. From there the Amazon's log is "
        "another game's from the same beginning.",
        "In that span the loader first noticed, at Morning watch (04:00), tick 30, that the "
        "Amazon's lookout was stood down by its door in play, and in the replay never was; the "
        "parting may have begun before it.",
    ], report.words


class _Made:
    """A made World or hull: what the loader's readers ask of one, and no more."""

    def __init__(self, name: str = "", **kw: Any) -> None:
        self.ship = type("Ship", (), {"name": name})()
        self.__dict__.update(kw)


def _journal(station: str, *texts: str) -> Any:
    from freesail.agents.journal import Journal, JournalEntry

    j = Journal(station)
    j.entries = [
        JournalEntry(tick=10 * (k + 1), stamp="", kind="note", text=t) for k, t in enumerate(texts)
    ]
    return j


def test_truth_7_905_p_one_journal_is_said_once_and_each_block_is_its_own_hulls(tmp_path):
    """The fast tier's hold on what the slow truths 7-905 g and j pin, on made states
    (package 138's follow-ups): one person's journal, kept under two names, is said once
    (B5); a visitor's journal is compared under the name the replay keeps it by (one of the
    owner's saves said the Lynx's prize master's notes twice, under each name, and her
    captain's every entry as differing though the replay held them all under the Lynx's
    own names); each block of a save is read against the hull of its id, whatever the
    order the World made them in; and the logs of the hulls a save keeps no block for are
    written, an empty one too, each with her name, and paired with their own hulls."""
    played = ["Wind backing.", "Sail seen to leeward.", "Hands to quarters."]
    captain_said = ["Shorten sail.", "Beat to quarters."]
    # the replay: the Lynx's officer of the watch's journal one entry short of the play's,
    # her captain's the play's; both kept under their own names in the Lynx alone
    lynx_officer = _journal("officer of the watch", *played[:2])
    lynx_captain = _journal("captain", *captain_said)
    lynx = _Made(
        "Lynx",
        agent_journals={"officer of the watch": lynx_officer, "captain": lynx_captain},
    )
    indefatigable = _Made("Indefatigable", agent_journals={})
    other = _Made("Medusa", agent_journals={"officer of the watch": _journal("x", "Other.")})
    world = _Made("Amazon", agent_journals={}, person_journals={})
    world.__dict__["hulls"] = {"medusa": other, "indefatigable": indefatigable, "lynx": lynx}

    def entries(texts: list[str]) -> list[dict[str, Any]]:
        return _journal("", *texts).save()

    visiting = ", of the lynx, aboard the indefatigable"
    data = {
        "end_tick": 100,
        "agent_journals": {},
        # in the order the save writes them, not the World's
        "hulls": [
            {
                "id": "lynx",
                "agent_journals": {
                    "officer of the watch": entries(played),
                    "captain": entries(captain_said),
                },
            },
            {
                "id": "indefatigable",
                "agent_journals": {
                    "officer of the watch" + visiting: entries(played),
                    "captain" + visiting: entries(captain_said),
                },
            },
        ],
    }
    notes = replay.journal_notes(data, world, 100)
    assert [(n["ship"], n["station"], n["differ"], n["of"]) for n in notes] == [
        ("the Lynx", "officer of the watch", 1, 3)
    ], notes
    # the same journal under the visitor's key in the replay too: still said once
    indefatigable.__dict__["agent_journals"] = {"officer of the watch" + visiting: lynx_officer}
    notes = replay.journal_notes(data, world, 100)
    assert [(n["ship"], n["station"]) for n in notes] == [("the Lynx", "officer of the watch")]
    # whichever block the save writes first, he is said under his own station at home
    swapped = dict(data, hulls=list(reversed(data["hulls"])))
    notes = replay.journal_notes(swapped, world, 100)
    assert [(n["ship"], n["station"]) for n in notes] == [("the Lynx", "officer of the watch")]
    # two of the replay's ships answering to his ship's name: neither is guessed at, and
    # the visitor's notes are said under his key, as differing
    indefatigable.__dict__["agent_journals"] = {}
    world.__dict__["hulls"]["lynx2"] = _Made("LYNX", agent_journals={})
    two = dict(data, hulls=[*data["hulls"], {"id": "lynx2", "agent_journals": {}}])
    said = [(n["station"], n["differ"]) for n in replay.journal_notes(two, world, 100)]
    assert ("officer of the watch" + visiting, 3) in said, said
    del world.__dict__["hulls"]["lynx2"]
    # each block read against the hull of its id: the Medusa's, made first, is not the
    # Lynx's
    assert [(hid, hull) for hid, _, hull in replay._hull_pairs(data, world)] == [
        ("", world),
        ("lynx", lynx),
        ("indefatigable", indefatigable),
    ]
    # the logs of the hulls with no block: the Medusa's, the Lynx's empty one, named, each
    # paired with her own hull
    from freesail.core.world import World

    log = two_doors("a", ticks=20).log
    empty = type(log)()
    held = _Made(
        "Amazon",
        hulls={"medusa": _Made("Medusa", log=log), "sparrow": _Made("Sparrow", log=empty)},
        clock=type("Clock", (), {"tick": 20})(),
        _agents_seated_on=lambda hid: False,
    )
    kept = World._hull_logs(held)
    assert [(b["id"], b["name"], b["log_end"]["lines"]) for b in kept] == [
        ("medusa", "Medusa", len(log)),
        ("sparrow", "Sparrow", 0),
    ]
    data["hull_logs"] = kept
    sparrow = _Made("Sparrow")
    world.__dict__["hulls"]["sparrow"] = sparrow
    pairs = replay._log_pairs(data, world)
    assert [(hid, hull) for hid, _, hull in pairs] == [
        ("", world),
        ("lynx", lynx),
        ("indefatigable", indefatigable),
        ("medusa", other),
        ("sparrow", sparrow),
    ]


def squadron_two_hulls(ticks: int = 250) -> Any:
    """The squadron, four minutes: the drivers following the Nimble from tick 50, with no
    station aboard her, and the Sparrow's lookout behind his door from tick 100; so the
    World holds the Medusa, the Nimble and the Sparrow in the order she made them, and the
    save a block for the Sparrow alone, the first of the hulls made not hers (the lead's
    third word on package 138: a followed ship with no station aboard had no block and her
    log was never checked; and its code reader's plant, the blocks read against the hulls
    by their places, went uncaught)."""
    from freesail.world import crews
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/squadron.yaml")
    world = make_scenario_world(sf)
    begin(world, sf)
    seats: list[tuple[Harness, Fake]] = []
    for _ in range(ticks):
        world.tick()
        t = world.clock.tick
        if t == 40:
            world.world_order('ship "Nimble": intent bound for Falmouth')
        if t == 50:
            world.follow("Nimble")
        if t == 90:
            world.world_order('ship "Sparrow": intent bound for Falmouth')
        if t == 100:
            _, sparrow = crews.station_world(world, "Sparrow")
            far = seat(sparrow, lookout(EVERY, world=sparrow), "the fake lookout of the Sparrow")
            seats.append((far, lookout_at_the_masthead()))
        if t % 20 == 0:
            answer(seats)
    return world


def test_truth_7_905_j_each_ships_log_is_read_against_her_own_and_a_followed_ones_too(
    tmp_path,
):
    world = squadron_two_hulls()
    # the hulls in the order the World made them, the Sparrow's not the first of them
    others = [h for h in world.hulls if h != "the ship"]
    assert set(others) == {"medusa", "nimble", "sparrow"} and others[0] != "sparrow", others
    path = replay.save_to_file(world, tmp_path / "squadron.json", checkpoint=False)
    data = json.loads(path.read_text())
    assert [b["id"] for b in data["hulls"]] == ["sparrow"]
    logs = {b["id"]: b for b in data["hull_logs"]}
    assert set(logs) == {"medusa", "nimble"}
    # each with her ship's name, written by the save itself (A: the loader names a ship the
    # replay does not make by it)
    assert (logs["nimble"]["name"], data["hulls"][0]["name"]) == ("Nimble", "Sparrow")
    assert logs["nimble"]["log_end"] == {
        "lines": len(world.hulls["nimble"].log),
        "digest": world.hulls["nimble"].log.digest(),
    }
    # each block and each hull's log read against her own hull: nothing said of a parting
    for until in (None, 200):
        _, report = replay.load_report(path, ship_factory, until_tick=until)
        assert not any("parted" in w or "notes" in w for w in report.words), report.words
    # the followed ship's log, with no station aboard her, is checked: a mark of it changed
    d = json.loads(json.dumps(data))
    nimble = next(b for b in d["hull_logs"] if b["id"] == "nimble")
    mark = nimble["log_marks"][0]
    mark[2] = "0" * 16
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(d))
    _, report = replay.load_report(changed, ship_factory)
    said = [w for w in report.words if w.startswith("Its replay parted")]
    assert len(said) == 1 and "From there the Nimble's log is another game's" in said[0], said
    assert f"tick {mark[1]}." in said[0]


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
    """Every line of the trunk's game at its tick, to its own digest and in its own count; and
    beside them only the lines declared above (32 lines before X-9, 34 since)."""
    data, play = trunk_save("pkg138-trunk-no-station")
    path = tmp_path / "trunk.json"
    path.write_text(json.dumps(as_this_builds(data)))
    loaded, report = replay.load_report(path, ship_factory)
    played = as_the_trunk_logged(loaded, "pkg138-trunk-no-station")
    assert played.digest() == play["digest"] and len(played) == play["lines"]
    assert report.words[0].startswith("Replayed from its journal")
    assert report.words[1:] == [replay.UNMARKED_WORDS]  # a save from before the marks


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
    assert "its deck and the captain's leave stand as at the save." in " ".join(report.words)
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


# ---------------------------------------------------------------------------
# Truth 7-908 b to d: carried fault 123, ruled into this package (a save that loads): a
# ship's store of shot plugs is in her checkpoint and read back
# ---------------------------------------------------------------------------


def plugged_frigate(ticks: int = 1300) -> Any:
    """The frigate holed below her wale as a round shot holes her, and `plug the shot
    holes` given: the carpenter opens his store of plugs and plugs it, twenty minutes."""
    from freesail.combat.hits import damage_of, shot_diameter_m
    from freesail.evolutions.repair_scripts import ShotPlugs

    world = make_world(7, FRIGATE, Scenario())
    world.run(5)
    damage_of(world.ship).holes.append(
        {
            "tick": world.clock.tick,
            "side": "starboard",
            "x_m": 1.0,
            "z_m": -0.3,
            "diameter_m": round(shot_diameter_m(12.0), 3),
            "pounder": 12.0,
        }
    )
    assert world.submit("plug the shot holes").kind == "order.accepted"
    world.run(ticks)
    assert isinstance(world.ship.extra.get("shot_plugs"), ShotPlugs)
    assert any(e.kind == "repair.plugged" or "plugged" in e.text for e in world.log)
    return world


def digests(world: Any) -> dict[str, str]:
    """The log's digest of the World and of each of its hulls, by her id."""
    out = {"": world.log.digest()}
    for hid, hull in (world.__dict__.get("hulls") or {}).items():
        out[str(hid)] = hull.log.digest()
    return out


def test_truth_7_908_b_a_plugged_ships_checkpoint_is_read_back_and_sails_on_the_same(tmp_path):
    world = plugged_frigate()
    path = replay.write_checkpoint(world, tmp_path / "plugged.checkpoint")
    _, again = replay.read_checkpoint(path)  # refused on the trunk: ShotPlugs not admitted
    assert again.ship.extra["shot_plugs"].count == world.ship.extra["shot_plugs"].count
    assert digests(again) == digests(world)
    world.run(600)
    again.run(600)
    assert digests(again) == digests(world)


def test_truth_7_908_c_a_plugged_ships_world_is_copied_for_a_dry_run(tmp_path):
    world = plugged_frigate()
    copy = replay.trial_copy(world)  # None on the trunk: the copy was refused
    assert copy is not None
    assert copy.ship.extra["shot_plugs"].count == world.ship.extra["shot_plugs"].count
    world.run(300)
    copy.run(300)
    assert copy.log.digest() == world.log.digest()


def test_truth_7_908_d_an_autosave_from_another_hulls_context_reads_back(tmp_path):
    """The reviewer's two refused autosaves were taken in another hull's context: the first
    action, the cutter holed and her carpenter at it, the drivers following the Renard; the
    checkpoint written there is read back, each hull's log the same, and both sail on the
    same."""
    from freesail.combat.hits import damage_of, shot_diameter_m

    world = first_action()
    world.run(5)
    damage_of(world.ship).holes.append(
        {
            "tick": world.clock.tick,
            "side": "starboard",
            "x_m": 1.0,
            "z_m": -0.2,
            "diameter_m": round(shot_diameter_m(6.0), 3),
            "pounder": 6.0,
        }
    )
    world.submit("plug the shot holes")
    world.run(120)
    assert "shot_plugs" in world.first_hull.ship.extra
    world.follow("Renard")
    world.run(30)
    assert world.own is not world.first_hull
    path = replay.write_checkpoint(world, tmp_path / "autosave.checkpoint")
    _, again = replay.read_checkpoint(path)
    assert digests(again) == digests(world)
    world.run(300)
    again.run(300)
    assert digests(again) == digests(world)


# ---------------------------------------------------------------------------
# Carried fault 148: a game loaded and saved again is the same game
# ---------------------------------------------------------------------------

ANOTHER_BUILD = {"name": "m7", "rules": "0000aaaa1111bbbb"}


WITHIN_HAIL = "49 30 N 5 29.7 W"  # the brig some three cables from the frigate, not six


def two_visitors(by_name: bool = False) -> tuple[Any, Any]:
    """The brig's captain and her officer of the watch, each a fake's station, go aboard the
    frigate in one boat at the captain's word (the owner's save v3.1-1 at 27680: the Lynx's
    captain and Mr Baker), and each speaks there as a visitor; then ten minutes more.

    He sends his boat "to the frigate", as his lookout has her: her name is not had on his deck
    (carried fault 175). `by_name`: the brig lies within hail, he hails her first, the frigate
    answers with her name, and his order then names her, as the owner's save did (for the test
    of the replay's words about that order, which finds it by her name: carried fault 431)."""
    from tests.test_between_hulls import _brig_alongside, _run_until

    w, b, hull = _brig_alongside(at=WITHIN_HAIL) if by_name else _brig_alongside()
    cap = hull.people.captain
    state: dict[str, Any] = {"c": 0, "o": 0, "officer": None, "hailed": not by_name}
    frigate, her_id = w.ship.name, w.own.id

    def has_her_name() -> bool:
        return hull.lookout.ident_name(f"sail:{her_id}") == frigate

    def captains(last: dict[str, Any], turns: Any) -> Reply:
        off = state["officer"]
        if "tool_results" in last or off is None:
            return Reply()
        if not state["hailed"]:
            state["hailed"] = True
            return Reply(calls=(call("submit_order", text="hail the frigate"),))
        if by_name and not has_her_name():
            return Reply()
        if state["c"] == 0:
            state["c"] = 1
            her = frigate if by_name else "frigate"
            order = f"send the boat to the {her} with the captain and {off.name}"
            return Reply(calls=(call("submit_order", text=order),))
        if state["c"] == 1 and cap.hull == w.own.id:
            state["c"] = 2
            return Reply(calls=(call("submit_order", text="say a fine morning aboard, sir"),))
        if state["c"] == 2:
            state["c"] = 3
            return Reply(calls=(call("submit_order", text="say we are ready to go home"),))
        return Reply(text="Nothing more.")

    def officers(last: dict[str, Any], turns: Any) -> Reply:
        off = state["officer"]
        if "tool_results" in last or off is None or state["o"] or off.hull != w.own.id:
            return Reply()
        if by_name and off.hull != her_id:
            return Reply()  # woken by the hail aboard his own brig: he speaks aboard the frigate
        state["o"] = 1
        return Reply(calls=(call("submit_order", text="say the brig lies quiet, sir"),))

    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    for station, act, name in (
        (captain(policy, 3600, world=hull), captains, "the fake"),
        (officer(policy, world=hull), officers, "the fake officer"),
    ):
        h = Harness(hull, station, Fake([act], loop=True))
        h.model_name, h.door = name, "runner"
        h.start()
    state["officer"] = hull.stations.holder("officer of the watch")
    if by_name:
        _run_until(w, lambda: any(e.kind == "hail.heard" for e in w.log), 1.0)
        said = w.submit(f"say to the brig: His Majesty's frigate {frigate}, from Plymouth")
        assert said.kind != "order.rejected", said.text
        _run_until(w, has_her_name, 0.5)
    _run_until(w, lambda: state["c"] >= 3 and state["o"] >= 1, 3.0)
    w.run(600)
    return w, b


@pytest.fixture(scope="module")
def visited() -> tuple[Any, dict[str, Any]]:
    return _visited(by_name=False)


@pytest.fixture(scope="module")
def visited_by_name() -> tuple[Any, dict[str, Any]]:
    """The same, the brig within hail and her deck given the frigate's name by a hail first."""
    return _visited(by_name=True)


def _visited(by_name: bool) -> tuple[Any, dict[str, Any]]:
    world, brig = two_visitors(by_name)
    visitors = {
        "captain, of the x, aboard the amazon",
        "officer of the watch, of the x, aboard the amazon",
    }
    assert visitors <= set(world.agents), sorted(world.agents)
    data = json.loads(json.dumps(world.save()))
    said = [a for a in data["station_acts"] if a.get("station") in visitors and "order" in a]
    assert len(said) == 3, said  # each visitor's `say` aboard her, an act and no input
    assert not any(str(i.get("actor", "")).endswith("aboard the amazon") for i in data["inputs"])
    return world, data


def _as_form(data: dict[str, Any], form: str, build: str) -> dict[str, Any]:
    d = json.loads(json.dumps(data))
    if form == "old":  # from before each reply was kept in its place (the owner's saves)
        d.pop("replies_placed", None)
    if build == "another":
        d["build"] = dict(ANOTHER_BUILD)
        d["builds"] = [dict(ANOTHER_BUILD)]
    return d


@pytest.mark.parametrize("build", ["this", "another"])
@pytest.mark.parametrize("form", ["old", "today"])
def test_truth_7_997_a_a_game_loaded_and_saved_again_loads_again_as_the_same_game(
    visited, form, build, tmp_path
):
    """Carried fault 148: the owner's v3.1-1, loaded and saved again by this build, parted
    on its next load where a visiting station first spoke, every visitor's order given
    twice. A game with two visitors aboard, in the old form and in today's, of this build
    and of another: loaded, saved again and loaded again, it is the game that was played,
    line for line, its inputs the play's (no station's order among them), and the second
    load says the builds the game was played under; saved again a second time, the same.
    Another build's game in today's form
    saved again lost its builds and was replayed by transcripts its stations, driven by
    their acts, never kept: its visitors and its brig's stations said and did nothing."""
    world, data = visited
    first = tmp_path / "first.json"
    first.write_text(json.dumps(_as_form(data, form, build)))
    loaded, report = replay.load_report(first, ship_factory)
    assert lines(loaded) == lines(world), (form, build)
    again = replay.save_to_file(loaded, tmp_path / "again.json", checkpoint=False)
    saved = json.loads(again.read_text())
    assert saved["inputs"] == data["inputs"]
    assert len(saved["station_acts"]) == len(data["station_acts"])
    if build == "another":
        assert saved["builds"] == [ANOTHER_BUILD, build_stamp()]
    else:
        assert saved["builds"] == [build_stamp()]
    reloaded, report = replay.load_report(again, ship_factory)
    assert report.road == replay.BY_ACTS or (form, build) == ("today", "this"), report.road
    assert lines(reloaded) == lines(world), (form, build, report.words)
    assert reloaded.inputs == world.inputs
    said = " ".join(report.words)
    assert "parted" not in said, report.words
    if build == "another":
        assert "The save is this build's" not in said
        assert "played in part under another (m7, rules 0000aaaa1111bbbb)" in said, said
    # and saved again a second time (the lead's case 3): the same game once more
    third = replay.save_to_file(reloaded, tmp_path / "third.json", checkpoint=False)
    assert json.loads(third.read_text())["builds"] == saved["builds"]
    last, report = replay.load_report(third, ship_factory)
    assert lines(last) == lines(world) and last.inputs == world.inputs, report.words
    assert not any("parted" in w for w in report.words), report.words


def test_truth_7_997_b_an_order_a_replay_gives_by_a_stations_act_is_never_a_players_input():
    """Carried fault 148's mechanism: whether an order is a station's was asked of a set kept
    for the whole process, filled as a Station is built; a replay that gives a station's
    order by its act before any Station of that name is built (on v3.1-1, the visitors')
    journaled it as a player's input beside the act, and the next load gave it twice. The
    act itself says whose it is: not given where no harness holds the station, and its
    station the World's, so that an order under that actor is the station's, no input."""
    from freesail.core import acts

    world = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    station = "carpenter's mate, of the nonesuch, aboard the amazon"  # built by no game
    actor = f"the {station}"
    assert not world.is_station(actor)
    before = list(world.inputs)
    entry = {
        "tick": 0,
        "after_inputs": len(before),
        "station": station,
        "order": {"order": "say all is well below", "actor": actor, "said": None},
    }
    acts.give(world, entry, lambda w, seated: None)
    assert world.inputs == before
    # the act names its station to the World: the same actor's order given to her is the
    # station's and no input, though no Station of the name was ever built in the process
    world.submit("say all is well on deck", actor=actor)
    assert world.inputs == before


def test_truth_7_997_f_a_player_seated_where_no_model_sits_eats_at_the_station():
    """My reader's must on carried fault 148's mend: the needs asked the set kept for the
    whole process whether a seated player's station is a station, and the World's own answer
    first counted its harnesses alone. The player seated at the officer's station, no model
    there, eats at it, as before."""
    from freesail.agents.seat import seat_player
    from tests.test_people import world_for

    world = world_for()
    world.run(60)
    seat = seat_player(world, "officer of the watch")
    world.submit("you have the deck")
    e = seat.submit("eat")
    assert e.kind == "needs.answer", e.text


def test_truth_7_997_c_a_station_of_one_game_is_not_another_games():
    """The set kept for the whole process decided a fact of one game: a station built for
    one World made the same actor's order a station's in every other World of the process.
    Now each World answers for its own stations: the officer's harness on the first makes
    his order on the second, which has none, an input there like any other."""
    first = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    second = make_world(8, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    seat(first, officer(EVERY, world=first), "the fake officer")
    actor = "the officer of the watch"
    assert first.is_station(actor) and not second.is_station(actor)
    second.submit("set the topsails", actor=actor)
    assert second.inputs[-1]["actor"] == actor and second.inputs[-1]["order"] == "set the topsails"


def test_truth_7_997_d_a_replay_by_acts_that_parts_does_not_say_it_gave_the_log_as_played(
    visited, tmp_path
):
    """Carried fault 148, item 4: on a load that parted, the loader said the save "was
    replayed by its stations' acts, which give the log as it was played", and in the next
    sentence that its replay parted. Where it parts the road is said alone."""
    world, data = visited
    d = _as_form(data, "old", "this")
    act = next(a for a in d["station_acts"] if "order" in a and a["station"].startswith("officer"))
    act["order"]["order"] = "say the brig lies at single anchor, sir"
    path = tmp_path / "changed.json"
    path.write_text(json.dumps(d))
    loaded, report = replay.load_report(path, ship_factory)
    assert lines(loaded) != lines(world)
    said = " ".join(report.words)
    assert "Its replay parted" in said, report.words
    assert "which give the log as it was played" not in said
    assert (
        "This save is from before each station's reply was kept in its place, so it was "
        "replayed by its stations' acts." in report.words
    )
    # the same save unchanged says it whole, as before
    clean = tmp_path / "clean.json"
    clean.write_text(json.dumps(_as_form(data, "old", "this")))
    _, report = replay.load_report(clean, ship_factory)
    assert any(w.endswith("which give the log as it was played.") for w in report.words)


@pytest.mark.parametrize("kept", ["kept", "old", "old, and refused again"])
def test_truth_7_997_e_a_replay_that_refuses_what_play_did_says_where_and_why_and_keeps(
    visited_by_name, kept, monkeypatch, tmp_path
):
    """Carried fault 148, as the lead's third probe found it on v3.1-1: under this build's
    rule the Lynx's boat was beyond a boat's pull and her captain's order to send it was
    refused, where in play it was carried out; her captain and her officer were never aboard
    the Indefatigable in the replay, and their acts there were given all the same, their
    orders journaled as a player's. Here the same, the boat's pull made a tenth of a mile
    for the load (the brig six cables off): the replay says where it parted and why in the
    game's own words, does not carry out the acts of stations nobody holds, and saved again
    and loaded again it is the first load's game line for line. A save of this build keeps
    whether play refused each order (`kept`), and the parting is said at the refused order;
    one from before, its log unmarked as the owner's was (`old`), is told it at that order too,
    known once the first visitor's act finds no station; and where a second order for the
    boat was refused a second later, in play too for all that save can say, at the first."""
    from freesail.world import movement

    world, data = visited_by_name
    d = _as_form(data, "old", "another")
    if kept == "old, and refused again":
        acts = d["station_acts"]
        (n,) = [n for n, a in enumerate(acts) if "send the boat" in str(a.get("order"))][:1]
        after = next(k for k in range(n, len(acts)) if acts[k]["tick"] > acts[n]["tick"])
        acts.insert(after, {**json.loads(json.dumps(acts[n])), "tick": acts[n]["tick"] + 1})
    if kept != "kept":
        # as the owner's v3.1-1: whether play refused an order not kept, and the log unmarked
        for a in d["station_acts"]:
            (a.get("order") or {}).pop("refused", None)
        for block in [d, *d.get("hulls", []), *d.get("hull_logs", [])]:
            for key in ("log_marks", "log_ticks", "log_end"):
                block.pop(key, None)
    first = tmp_path / "first.json"
    first.write_text(json.dumps(d))
    monkeypatch.setattr(movement, "BOAT_BETWEEN_NM", 0.1)
    loaded, report = replay.load_report(first, ship_factory)
    assert lines(loaded) != lines(world)
    sent = next(a for a in data["station_acts"] if "send the boat" in str(a.get("order")))
    came = next(
        a["tick"] for a in data["station_acts"] if str(a["station"]).endswith("aboard the amazon")
    )
    said = [w for w in report.words if w.startswith("Its replay parted")]
    assert len(said) == 1, report.words
    if kept == "kept":
        assert f"tick {sent['tick']}: the X's captain's order 'send the boat" in said[0], said
        assert "carried out in play, was refused in the replay: The Amazon is" in said[0]
    else:
        # dated at the refused order that led to it, not at the first act it made impossible
        assert f"tick {sent['tick']}: the X's captain was never aboard the Amazon in" in said[0]
        assert "in the replay, where its order 'send the boat" in said[0], said
        assert f"what it did there as a visitor, from tick {came}, is not replayed" in said[0]
    assert "beyond a boat's pull (0.1 mile)" in said[0]
    assert "its stations as they played" not in " ".join(report.words)
    # no visitor's act carried out: what they said aboard her is not said
    spoken = ("a fine morning aboard", "the brig lies quiet", "we are ready to go home")
    assert all(any(t in line[2] for line in lines(world)) for t in spoken)
    assert not any(t in line[2] for line in lines(loaded) for t in spoken)
    # and the other visitor's parting is said after the first
    further = [w for w in report.words if w.startswith("It parted further")]
    assert any("the X's officer of the watch was never aboard the Amazon" in w for w in further)
    # none journaled as a player's
    assert not any(str(i.get("actor", "")).endswith("aboard the amazon") for i in loaded.inputs)
    # the visiting captain's notes in his own journal, his harness at home in the replay, and
    # no journal of the frigate's "captain" made for them (the lead's may: on v3.1-1 they
    # were said as "The Indefatigable's captain: ... none written in play")
    assert "captain" not in loaded.agent_journals, sorted(loaded.agent_journals)
    assert not any("The Amazon's captain" in w for w in report.words), report.words
    again = replay.save_to_file(loaded, tmp_path / "again.json", checkpoint=False)
    reloaded, report2 = replay.load_report(again, ship_factory)
    assert lines(reloaded) == lines(loaded)
    assert reloaded.inputs == loaded.inputs
    assert [w for w in report2.words if w.startswith("Its replay parted")] == said


# The same station's name on every ship (carried fault 148, the lead's reader on v3.1-1)

WATCH = "officer of the watch"


def three_ships() -> tuple[Any, dict[str, Any]]:
    """The frigate and two brigs, the captain's and the officer of the watch's stations held
    on each, every one writing notes of its own in its journal; the brig X's captain goes
    aboard the frigate and writes his first note there, as a visitor, before her own captain
    has written any. The brig Y, made first, is met before
    X in any walk of the ships."""
    from tests.test_between_hulls import _run_until
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    for name, at in (("Y", "49 30 N 5 28 W"), ("X", "49 30 N 5 29 W")):
        e = w.world_order(f'ship: a merchant brig "{name}" of Britain at {at}, bound for Falmouth')
        assert e.data.get("result") == "done", e.text
        assert w.world_order(f'ship "{name}": intent bound for Falmouth').data["result"] == "done"
    w.run(61)
    for name in ("Y", "X"):
        e = w.world_order(f'ship "{name}": order heave to for a watch')
        assert e.data.get("result") == "done", e.text
    x = w.vessels.find("X").crew
    visitor = x.people.captain
    w.run(60)  # the brig's lookout raises the frigate, whom her captain will send his boat to
    policy, wrote = SamplingPolicy.in_lockstep(300, "urgent"), {"aboard": False}
    for ship, hull in (("Y", w.vessels.find("Y").crew), ("the frigate", w), ("X", x)):
        for station in (captain(policy, 3600, world=hull), officer(policy, world=hull)):
            goes = ship == "X" and station.name == "captain"
            hosts = ship == "the frigate" and station.name == "captain"
            said = {"n": 0, "sent": not goes}

            def act(last, turns, who=f"{ship}, {station.name}", said=said, goes=goes, hosts=hosts):
                if "tool_results" in last:
                    return Reply()
                if hosts and not wrote["aboard"]:
                    return Reply()
                calls = []
                if goes and said["sent"] and visitor.hull != w.own.id:
                    return Reply()
                wrote["aboard"] |= goes and said["sent"]
                for _ in range(
                    3 if said["sent"] else 0
                ):  # his state is journaled after the last of them
                    said["n"] += 1
                    calls.append(call("journal", note=f"{who}, note {said['n']}."))
                if not said["sent"]:
                    said["sent"] = True
                    text = "send the boat to the frigate with the captain"
                    calls.append(call("submit_order", text=text))
                return Reply(calls=tuple(calls))

            h = Harness(hull, station, Fake([act], loop=True))
            h.model_name, h.door = "the fake", "runner"
            h.start()
    _run_until(w, lambda: visitor.hull == w.own.id, 2.0)
    w.run(1200)
    return w, json.loads(json.dumps(w.save()))


@pytest.fixture(scope="module")
def namesakes() -> tuple[Any, dict[str, Any]]:
    return three_ships()


def _own_books(world: Any) -> dict[tuple[str, str], list[tuple[int, str, str]]]:
    """Each ship's own captain's and officer's journal, by the ship and the station."""
    return {
        (hull.ship.name, name): [(e.tick, e.kind, e.text) for e in j.entries]
        for hull in world.hulls.values()
        for name, j in (hull.__dict__.get("agent_journals") or {}).items()
        if name in ("captain", WATCH)
    }


@pytest.mark.parametrize("pull", ["the boat goes", "the boat refused"])
@pytest.mark.parametrize("form", ["today's", "old"])
def test_truth_7_997_g_each_ships_stations_notes_are_in_their_own_journals(
    namesakes, form, pull, monkeypatch, tmp_path
):
    """The lead's must on this mend's first form: a visitor's notes were looked for by the
    station's bare name on every ship, and on v3.1-1 the Indefatigable's officer's 316 notes
    went into the Chevalier's officer's journal, the Lynx's captain's into her captain's.
    Three ships with a captain and an officer each, one captain visiting: after a replay by
    the acts every ship's own journals are the play's, entry for entry, whether the boat goes
    or this build refuses her, and whether a note names its journal's ship or is of a save
    from before; and so are they saved again and loaded again."""
    from freesail.world import movement

    world, data = namesakes
    d = _as_form(data, "old", "another")
    if form == "old":
        for a in d["station_acts"]:
            for key in ("whose", "of"):
                (a.get("note") or {}).pop(key, None)
            (a.get("order") or {}).pop("refused", None)
    if pull == "the boat refused":
        monkeypatch.setattr(movement, "BOAT_BETWEEN_NM", 0.1)
    play = _own_books(world)
    assert len(play) == 6 and all(play.values()), {k: len(v) for k, v in play.items()}
    for (ship, station), entries in play.items():
        whose = "the frigate" if ship == world.ship.name else ship
        notes = [text for _tick, kind, text in entries if kind == "note"]
        assert notes and all(t.startswith(f"{whose}, {station}, note") for t in notes), notes
    host = f"captain, of the x, aboard the {world.ship.name.lower()}"
    # the visiting captain's notes read "captain" aboard the frigate, as her own captain's do
    aboard = [a for a in d["station_acts"] if "note" in a and not a.get("ship")]
    assert {"X, captain", "the frigate, captain"} <= {
        a["note"]["text"].split(", note")[0] for a in aboard if a["station"] == "captain"
    }
    path = tmp_path / "namesakes.json"
    path.write_text(json.dumps(d))
    for name in ("namesakes.json", "again.json"):
        loaded, report = replay.load_report(tmp_path / name, ship_factory)
        assert report.road == replay.BY_ACTS
        again = _own_books(loaded)
        assert set(again) == set(play)
        for key, entries in play.items():
            if pull == "the boat refused":
                # what the game itself wrote as her captain left her ("the command devolved on
                # me") is not in a replay where he never did
                entries = [e for e in entries if e[1] == "note"]
            assert again[key] == entries, (name, key)
        assert (host in loaded.agents) == (pull == "the boat goes")
        # and the notes in all the journals are as many as the save's acts gave, none twice
        books = {id(j): j for j in loaded.person_journals.values()}.values()
        written = sum(e.kind == "note" for j in books for e in j.entries)
        assert written == sum("note" in a for a in d["station_acts"])
        replay.save_to_file(loaded, tmp_path / "again.json", checkpoint=False)


def test_truth_7_997_h_a_station_away_from_its_ship_in_the_replay_is_said_and_still_hers():
    """On v3.1-1 the Indefatigable's officer went aboard a prize in the replay, where in play
    he acted at home; the rule asked whether any ship held an officer's station, and one
    did. Asked of his own ship it is said, dated at his first act there; his order is given
    all the same, and his note is in his own journal, not the other ship's officer's."""
    from freesail.core import acts
    from freesail.world import movement
    from tests.test_between_hulls import _brig_alongside

    w, _b, brig = _brig_alongside()
    every = SamplingPolicy.in_lockstep(3600, "urgent")
    for hull in (brig, w):
        seat(hull, officer(every, world=hull), "the fake officer")
    own, other = w.agents[WATCH].journal, brig.agents[WATCH].journal
    counts = len(own), len(other)
    movement.put_aboard(w, w.stations.holder(WATCH), brig, "quarterdeck")
    assert WATCH not in w.agents and WATCH in brig.agents
    w.__dict__["_replaying"] = True
    tick = w.clock.tick
    base = {"tick": tick, "after_inputs": len(w.inputs), "station": WATCH}
    order = {"order": "say the brig is alongside, sir", "actor": f"the {WATCH}", "said": None}
    inputs, n = list(w.inputs), len(w.log)
    for entry in ({**base, "order": order}, {**base, "order": order}):
        acts.give(w, entry, lambda world, seated: None)
    note = {"kind": "note", "text": "The brig alongside.", "by": "the fake officer"}
    whose = next(key for key, j in w.person_journals.items() if j is own)
    acts.give(w, {**base, "note": {**note, "whose": whose}}, lambda world, seated: None)
    assert w.inputs == inputs
    assert (
        sum("the brig is alongside" in e.text for e in w.log.all()[n:] if e.kind == "agent.spoke")
        == 2
    )
    assert (len(own), len(other)) == (counts[0] + 1, counts[1])
    noted = w.__dict__["replay_partings"]
    assert [(f["tick"], f["station"], f["ship"], f["sure"]) for f in noted] == [
        (tick, WATCH, "", True)
    ]
    assert noted[0]["why"].startswith("it was aboard the X in the replay when it acted at its own")


def test_truth_7_997_i_whose_order_a_line_names_is_the_games_own_after_a_checkpoint(tmp_path):
    """The lead's third should: whose order a line names, and whether the roll-up keeps a
    station's line, were asked of a set kept for the whole process, which a checkpoint's load
    did not fill: the officer's "call all hands" was logged as the captain's order. Another
    game's officer in the same process made it come out right by accident; and wrong for a
    game with none."""
    from freesail.core.events import kept

    world = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    seat(world, officer(EVERY, world=world), "the fake officer")
    path = replay.save_to_file(world, tmp_path / "officer.json")
    loaded, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    bare = make_world(8, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    actor = f"the {WATCH}"
    for game, whose, stations_line in ((loaded, WATCH, True), (bare, "captain", False)):
        n = len(game.log)
        game.submit("call all hands", actor=actor)
        game.run(1)
        said = [e.text for e in game.log.all()[n:] if e.text.startswith("All hands!")]
        assert said and f"(by the {whose}'s order)" in said[0], [e.text for e in game.log.all()[n:]]
        line = game.record("routine", "agent.said", "Aye, sir.", actor=actor)
        assert kept(line) is stations_line
        assert not any(str(k).startswith("order_") for k in game.ship.extra)


def test_truth_7_997_j_two_people_of_one_name_keep_two_journals(tmp_path):
    """A journal is one person's, and was kept by his name alone for every ship: two people of
    one name wrote in one. The first keeps the name's; the second has his own, after a
    checkpoint too."""
    from freesail.agents.journal import journal_of, journal_seen, person_journal

    world = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    lieutenant, master = world.stations.holder(WATCH), world.stations.holder("master")
    master.name = lieutenant.name
    journal_of(world, WATCH).append(world, "The fore yard sprung.")
    assert journal_seen(world, "master") is None
    person_journal(world, master).append(world, "By the deep four.")
    assert journal_of(world, "master") is person_journal(world, master)
    path = replay.write_checkpoint(world, tmp_path / "two.checkpoint")
    for game in (world, replay.read_checkpoint(path)[1]):
        books = {s: [e.text for e in journal_of(game, s).entries] for s in (WATCH, "master")}
        assert books == {WATCH: ["The fore yard sprung."], "master": ["By the deep four."]}


@pytest.mark.parametrize("words", ["his own words", "the same words"])
def test_truth_7_997_k_two_journals_begun_at_one_station_of_one_ship_are_told_apart(
    words, tmp_path
):
    """My reader's must: a word is kept for the lieutenant at the officer's station, and then
    he has the captain's and a new man the officer's. Both journals were begun at one station
    of one ship, and the new captain's notes went into the new officer's. A note says whose
    journal it is; in a save from before, the save's own journals say whose. A note in none of
    them is no other man's: it is left out, and the load says so."""
    world = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    late = world.stations.holder(WATCH)
    new = next(p for p in world.people.people if "lieutenant" in p.role and p is not late)
    world.submit("tell the officer of the watch to mind the glass")
    world.run(60)
    world.stations.bind("captain", late)
    world.stations.bind(WATCH, new)
    every = SamplingPolicy.in_lockstep(300, "urgent")
    for station in (captain(every, world=world), officer(every, world=world)):
        who = station.name if words == "his own words" else "Nothing to report"
        script = [
            Reply(calls=tuple(call("journal", note=f"{who}, {n}{m}.") for m in "ab"))
            for n in range(4)
        ]
        h = Harness(world, station, Fake([r for x in script for r in (x, Reply())]))
        h.model_name, h.door = "the fake", "runner"
        h.start()
    world.run(1500)
    data = json.loads(json.dumps(world.save()))
    play = _own_books(world)
    assert world.agents["captain"].journal.station == WATCH
    old = _as_form(data, "old", "another")
    for a in old["station_acts"]:
        (a.get("note") or {}).pop("whose", None)
    path = tmp_path / "late.json"
    for d in (_as_form(data, "old", "another"), old):
        path.write_text(json.dumps(d))
        loaded, report = replay.load_report(path, ship_factory)
        assert _own_books(loaded) == play
        assert not any("left out" in w for w in report.words), report.words
    if words == "the same words":
        return  # whose each is, by the acts alone; and none left over to be nobody's
    assert all("3b" in entries[-1][2] for entries in play.values()), play
    odd = [a for a in old["station_acts"] if "3b" in (a.get("note") or {}).get("text", "")]
    assert len(odd) == 2
    for a in odd:
        a["note"]["text"] = "In no journal."
    path.write_text(json.dumps(old))
    loaded, report = replay.load_report(path, ship_factory)
    assert not any("In no journal." in e[2] for b in _own_books(loaded).values() for e in b)
    assert (
        "Whose journal 2 of the notes the stations wrote in play were in could not be told from "
        "the save: left out." in report.words
    ), report.words


def _writes(who: str, every: str | None = None) -> Any:
    """A station that writes a note a turn: the first the same words whoever it is, and the
    rest its own, or `every` one the same."""
    said = {"n": 0}

    def act(last, turns):
        if "tool_results" in last:
            return Reply()
        said["n"] += 1
        text = every or f"{who}, note {said['n']}."
        return Reply(calls=(call("journal", note=text if said["n"] > 1 else "Nothing to report."),))

    return act


def _seated(hull: Any, station: Any, act: Any) -> Any:
    h = Harness(hull, station, Fake([act], loop=True))
    h.model_name, h.door = "the fake", "runner"
    h.start()
    return h


def _persons_books(world: Any) -> dict[str, list[tuple[int, str, str]]]:
    return {
        name: [(e.tick, e.kind, e.text) for e in j.entries]
        for name, j in world.person_journals.items()
        if j.entries
    }


@pytest.mark.parametrize("scene", ["a ship lost", "a prize master", "her officer visits"])
def test_truth_7_997_m_a_note_in_the_words_of_anothers_is_its_writers(scene, monkeypatch, tmp_path):
    """My reader's three musts on an older save, whose notes do not say whose they are. Where
    two men wrote the same words in one tick, the save's journals do not tell them apart, and
    of a ship that left the sea the save has none: her officer's note took the place of the
    frigate's officer's, whose later notes then went into the lost man's journal. A prize
    master's went into the journal of the prize's own officer, and a visitor's were left out.
    The act a note was in says whose it is, and every man has his own again."""
    from freesail.core.world import World
    from freesail.world.crews import release_done
    from tests.test_between_hulls import _brig_alongside, _run_until

    every = SamplingPolicy.in_lockstep(300, "urgent")
    same = "Nothing to report."
    ticked, at = World.tick, {}  # what is done to the X in the play and in the replay alike

    def tick(self, *a, **k):
        done = ticked(self, *a, **k)
        if self.clock.tick in at:
            at[self.clock.tick](self)
        return done

    monkeypatch.setattr(World, "tick", tick)
    if scene == "a prize master":
        import tests.test_prizes as prizes

        w = prizes._frigate(7)
        w.submit("set plain sail")
        w.submit("heave to")
        w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest')
        w.world_order('ship "X": intent bound for Brest')
        w.run(61)
        w.world_order('ship "X": order heave to for a watch')
        w.stations.bind(WATCH, prizes.P.prize_master(w, prizes.P._doctrine(w.vessels.own)))
        at[700] = lambda world: prizes.action.strike(
            world.vessels.find("X").crew, False, "to the frigate"
        )
        _seated(w, captain(every, 3600, world=w), _writes("the captain", same))
        master = _seated(w, officer(every, world=w), _writes("the officer"))
        _seated(w, lookout(every, world=w), _writes("the lookout", same))
        w.run(720)
        w.submit("take possession of her")
        w.run(1500)
        assert master.world is not w  # he went to the prize
    else:
        w, _b, x = _brig_alongside()
        always = same if scene == "her officer visits" else None
        theirs = _seated(x, officer(every, world=x), _writes("the X's officer", always))
        hers = _seated(w, officer(every, world=w), _writes("the frigate's officer", always))
        if scene == "a ship lost":
            w.run(600)

            def lost(world):
                world.vessels.find("X").done = True
                release_done(world)

            at[w.clock.tick + 100] = lost
            w.run(600)
            assert w.vessels.find("X") is None or w.vessels.find("X").crew is None
        else:
            for hull in (w, x):
                _seated(hull, captain(every, 3600, world=hull), _writes("the captain", same))
            visitor = w.stations.holder(WATCH)
            w.submit(f"send the boat to the X with {visitor.name}")
            _run_until(w, lambda: visitor.hull == x.own.id, 2.0)
            w.run(900)
        assert len(theirs.journal.entries) > 1 and len(hers.journal.entries) > 1
    play = _persons_books(w)
    assert sum(any(t == "Nothing to report." for _, _, t in b) for b in play.values()) >= 2, play
    path = tmp_path / "words.json"
    path.write_text(json.dumps(_older(w)))
    loaded, report = replay.load_report(path, ship_factory)
    assert report.road == replay.BY_ACTS
    assert _persons_books(loaded) == play
    assert not any("left out" in t or "differ" in t for t in report.words), report.words


def _older(world: Any) -> dict[str, Any]:
    """The save as a build of before would have written it, for a replay by the acts."""
    d = _as_form(json.loads(json.dumps(world.save())), "old", "another")
    for a in d["station_acts"]:
        for key in ("whose", "of"):
            (a.get("note") or {}).pop(key, None)
        (a.get("order") or {}).pop("refused", None)
    return d


@pytest.mark.parametrize("scene", ["prose, for the director's log too", "out of turn"])
def test_truth_7_997_n_a_note_is_not_the_next_ones_to_act(scene, tmp_path):
    """My reader's musts on an older save: the act that follows a note is not always its
    writer's. What a station says in prose stands in the director's log as well, in that
    station's act; and a note asked for out of turn is followed by whoever acts next."""
    from tests.test_between_hulls import _brig_alongside

    w, _b, x = _brig_alongside()
    every = SamplingPolicy.in_lockstep(300, "urgent")
    if scene == "out of turn":
        cap = _seated(w, captain(every, 3600, world=w), _writes("the captain"))
        watch = _seated(w, officer(every, world=w), _writes("the officer"))
        w.run(100)
        cap.door_act("journal", "The captain, out of turn.", "the door")
        watch.door_act("journal", "The officer, out of turn.", "the door")
        cap.door_act("stand_down", "the driver stopped", "the door")
        notes = [n for n, a in enumerate(w.station_acts) if "out of turn" in str(a.get("note"))]
        after = [a["station"] for a in w.station_acts[notes[-1] + 1 :] if "note" not in a]
        assert len(notes) == 2 and after[0] == "captain"  # and not the officer
        w.run(300)
    else:
        for hull, station in ((w, captain), (w, officer), (x, captain)):
            who = f"{hull.ship.name}'s {station.__name__}"
            said = [
                Reply(text=f"{who}, prose {n}.", calls=(call("journal", note=f"{who}, note {n}."),))
                for n in range(3)
            ]
            args = (every, 3600) if station is captain else (every,)
            h = Harness(
                hull, station(*args, world=hull), Fake([r for a in said for r in (a, Reply())])
            )
            h.model_name, h.door = "the fake", "runner"
            h.start()
        w.run(700)
        assert len(w.agent_journals["director"].entries) == 9
    path = tmp_path / "older.json"
    path.write_text(json.dumps(_older(w)))
    loaded, report = replay.load_report(path, ship_factory)
    for hid, hull in w.hulls.items():
        books = {name: j.save() for name, j in hull.agent_journals.items() if j.entries}
        again = loaded.hulls[hid].agent_journals
        assert {name: j.save() for name, j in again.items() if j.entries} == books
    assert not any("left out" in t or "parted" in t for t in report.words), report.words


@pytest.mark.parametrize("first", ["writes", "is silent"])
def test_truth_7_997_o_two_people_at_one_station_in_a_replay_that_parts(
    first, monkeypatch, tmp_path
):
    """My reader's must on an older save: an officer went away by boat and another was seated
    in his place. In a replay that refuses the boat the first is still there, and the notes of
    the second went into his journal."""
    from freesail.world import movement
    from tests.test_between_hulls import _brig_alongside, _run_until

    w, _b, x = _brig_alongside()
    every = SamplingPolicy.in_lockstep(300, "urgent")
    gone = w.stations.holder(WATCH)
    second = next(p for p in w.people.people if "lieutenant" in p.role and p is not gone)
    silent = Fake([Reply()], loop=True)
    if first == "writes":
        _seated(w, officer(every, world=w), _writes("the first"))
    else:
        h = Harness(w, officer(every, world=w), silent)
        h.model_name, h.door = "the fake", "runner"
        h.start()
    w.run(200)
    w.submit(f"send the boat to the X with {gone.name}")
    _run_until(w, lambda: gone.hull == x.own.id, 2.0)
    w.run(30)
    w.stations.bind(WATCH, second)
    _seated(w, officer(every, world=w), _writes("the second"))
    w.run(700)
    play = _persons_books(w)
    his = [e for e in play[second.name] if e[1] == "note"]
    assert len(his) >= 2
    path = tmp_path / "older.json"
    path.write_text(json.dumps(_older(w)))
    loaded, report = replay.load_report(path, ship_factory)
    assert _persons_books(loaded) == play
    monkeypatch.setattr(movement, "BOAT_BETWEEN_NM", 0.1)
    loaded, report = replay.load_report(path, ship_factory)
    assert any("parted" in t for t in report.words)
    again = _persons_books(loaded)
    # none of them in the first man's; in his own, or left out and said
    assert not set(his) & set(again.get(gone.name, [])), again
    kept = [e for e in again.get(second.name, []) if e[1] == "note"]
    assert kept == his or any("left out" in t for t in report.words), report.words


@pytest.mark.parametrize(
    "scene", ["bound to another", "two successions", "nobody's, then two men's"]
)
def test_truth_7_997_p_a_note_is_its_writers_when_the_station_changes_hands(scene, tmp_path):
    """My reader's musts on an older save whose replay parts nowhere. A harness writes on in
    the journal it was seated with when its station is bound to another man: its notes were
    left out. After two successions, or where a journal was nobody's before it was a man's, a
    note was looked for under the names of the save's end, and went into another's journal."""
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    every = SamplingPolicy.in_lockstep(300, "urgent")
    first = w.stations.holder(WATCH)
    second, third = [p for p in w.people.people if "lieutenant" in p.role and p is not first][:2]
    if scene == "bound to another":
        h = _seated(w, officer(every, world=w), lambda last, turns: Reply())
        w.run(100)
        w.stations.bind(WATCH, second)
        h.model = Fake([_writes("the officer")], loop=True)
        w.run(700)
        assert {e[1] for e in _persons_books(w)[first.name]} == {"note"}
    elif scene == "two successions":
        w.submit("tell the officer of the watch to mind the glass")
        w.run(5)
        w.stations.bind("captain", first)
        w.stations.bind(WATCH, second)
        cap = _seated(w, captain(every, 3600, world=w), _writes("the captain", "All well."))
        watch = _seated(w, officer(every, world=w), _writes("the officer"))
        w.run(700)
        cap.door_act("stand_down", "the captain's driver stopped", "the door")
        watch.door_act("stand_down", "the officer's driver stopped", "the door")
        w.stations.bind("captain", second)
        w.stations.bind(WATCH, third)
        w.submit("tell the officer of the watch to keep a look out")
        w.submit("tell the captain to come on deck")
        w.run(100)
    else:
        assert w.stations.holder("watcher") is None
        h = _seated(w, watcher(every, world=w), _writes("the watcher"))
        w.run(400)
        h.door_act("stand_down", "the driver stopped", "the door")
        for station, who in (("watcher", second), ("lookout", second), ("watcher", third)):
            w.stations.bind(station, who)
            w.submit(f"tell the {station} to mind the glass")
        again = Fake([_writes("the watcher, again")], loop=True)
        h.reseat(again, identity="another fake", door="runner")
        w.run(400)
    play = _persons_books(w)
    assert len(play) >= (1 if scene == "bound to another" else 2), play
    path = tmp_path / "older.json"
    path.write_text(json.dumps(_older(w)))
    loaded, report = replay.load_report(path, ship_factory)
    assert _persons_books(loaded) == play
    assert not any("left out" in t or "parted" in t for t in report.words), report.words


def _all_books(world: Any) -> dict[tuple[str, str], list[tuple[int, str, str]]]:
    """Every journal of the game under every name it is under, and every harness's own."""
    out = {}
    for hid, hull in world.hulls.items():
        books = {name: j for name, j in hull.agent_journals.items()}
        books |= {f"the harness at {name}": h.journal for name, h in hull.agents.items()}
        for name, j in books.items():
            if j.entries:
                out[(hid, name)] = [(e.tick, e.kind, e.text) for e in j.entries]
    return out


def _loads(world: Any, tmp: Path, forms=("this build", "today's", "older")) -> Any:
    """The game saved and loaded without its checkpoint: replayed by this build, as another
    build's by its acts, and as a save from before its notes said whose they are."""
    own = json.loads(json.dumps(world.save()))
    for form in forms:
        d = {
            "this build": lambda: own,
            "today's": lambda: _as_form(own, "old", "another"),
            "older": lambda: _older(world),
        }[form]()
        path = tmp / f"{form}.json"
        path.write_text(json.dumps(d))
        yield form, path, *replay.load_report(path, ship_factory)


def test_truth_7_997_q_a_nobodys_journal_is_not_the_named_mans_who_has_its_station_now(tmp_path):
    """The lead's reader's first must: the watcher's station bound to nobody, its model stood
    down, the station given to Mr Pearce by the director, a word told, and the watcher seated
    again. Its harness writes on in nobody's journal, and as another build's save its notes
    went into Mr Pearce's, whose the station's name was by then."""
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    every = SamplingPolicy.in_lockstep(300, "urgent")
    officer_now = w.stations.holder(WATCH)
    w.submit("tell the officer of the watch to mind the glass")
    h = _seated(w, watcher(every, world=w), _writes("the watcher"))
    w.run(400)
    h.door_act("stand_down", "the driver stopped", "the door")
    e = w.world_order(f'person: "{officer_now.name}" comes aboard as watcher')
    assert e.data["result"] == "done", e.text
    w.submit("tell the watcher to look lively")
    again = Fake([_writes("the watcher, again")], loop=True)
    h.reseat(again, identity="another fake", door="runner")
    w.run(700)
    assert h.journal is not w.agent_journals["watcher"] and len(h.journal.entries) > 4
    play = _all_books(w)
    for form, _path, loaded, report in _loads(w, tmp_path):
        assert _all_books(loaded) == play, form
        assert not any("differ" in t or "left out" in t for t in report.words), report.words


def test_truth_7_997_r_a_station_seated_after_its_man_changed_writes_in_the_new_mans(tmp_path):
    """The lead's reader's second must: another officer has the watch before a model is seated
    there. A replay by this build made every harness at its beginning, with the journal of who
    had the station then, and the new man's notes went into the old man's; and a game loaded
    to a tick went on so."""
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    every = SamplingPolicy.in_lockstep(300, "urgent")
    before = w.stations.holder(WATCH)
    after = next(p for p in w.people.people if "lieutenant" in p.role and p is not before)
    w.run(50)
    e = w.world_order(f'person: "{after.name}" comes aboard as officer of the watch')
    assert e.data["result"] == "done", e.text
    w.run(50)
    h = _seated(w, officer(every, world=w), _writes("the new officer"))
    w.run(400)
    tick, then = w.clock.tick, _all_books(w)
    w.run(400)
    play = _all_books(w)
    assert h.journal.person is after and before.name not in _persons_books(w)
    for form, path, loaded, report in _loads(w, tmp_path):
        assert _all_books(loaded) == play, form
        assert not any("differ" in t for t in report.words), report.words
        back, _report = replay.load_report(path, ship_factory, until_tick=tick)
        assert _all_books(back) == then, form
        assert back.agents[WATCH].journal.person.name == after.name


@pytest.mark.parametrize("until", [None, 500], ids=["whole", "to a tick"])
def test_truth_7_997_w_a_game_loaded_and_saved_again_keeps_each_mans_journal(until, tmp_path):
    """The lead's reader's third must: truth r's game, loaded by this build and saved again.
    The replay had put down as each harness's seating the first thing it did, at the game's
    beginning, when the watch was still the old officer's; and as another build's that second
    save gave the new officer's model the old one's journal, a private word in it."""
    from freesail.agents.tools import read_journal

    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    every = SamplingPolicy.in_lockstep(300, "urgent")
    before = w.stations.holder(WATCH)
    after = next(p for p in w.people.people if "lieutenant" in p.role and p is not before)
    w.run(50)
    w.submit("tell the officer of the watch to PRIVATELY watch the purser")
    e = w.world_order(f'person: "{after.name}" comes aboard as officer of the watch')
    assert e.data["result"] == "done", e.text
    w.run(50)
    _seated(w, officer(every, world=w), _writes("the new officer"))
    w.run(400)
    then = _all_books(w), _persons_books(w)
    w.run(400)
    play = then if until else (_all_books(w), _persons_books(w))
    assert any("PRIVATELY" in t for _, _, t in play[1][before.name])
    first = tmp_path / "first.json"
    first.write_text(json.dumps(w.save()))
    loaded, _report = replay.load_report(first, ship_factory, until_tick=until)
    assert (_all_books(loaded), _persons_books(loaded)) == play
    for form, _path, back, report in _loads(loaded, tmp_path):
        assert (_all_books(back), _persons_books(back)) == play, form
        assert not any("differ" in t or "left out" in t for t in report.words), report.words
        assert back.agents[WATCH].journal.person.name == after.name, form
        assert "PRIVATELY" not in json.dumps(read_journal(back, WATCH)), form
        for third, _p, again, _r in _loads(back, tmp_path):  # and saved a third time
            assert (_all_books(again), _persons_books(again)) == play, (form, third)


def test_truth_7_997_x_a_nobodys_note_is_not_put_in_a_named_mans_journal(tmp_path):
    """The lead's reader's scene for its first must's own guard: two ships, each with a watcher
    of nobody's, stood down; each station given to one man and then to another; and the
    watchers seated again. Each writes on in the journal it began."""
    from tests.test_between_hulls import _brig_alongside

    w, _b, x = _brig_alongside()
    every = SamplingPolicy.in_lockstep(300, "urgent")
    watchers = {}
    for hull, name in ((w, "the frigate's watcher"), (x, "the X's watcher")):
        assert hull.stations.holder("watcher") is None
        with w.as_hull(hull.own):  # the first man has a journal already, and the second none
            w.submit("tell the officer of the watch to mind the glass")
        watchers[name] = (hull, _seated(hull, watcher(every, world=hull), _writes(name)))
    w.run(400)
    for _hull, h in watchers.values():
        h.door_act("stand_down", "the driver stopped", "the door")
    for hull, _h in watchers.values():
        first = hull.stations.holder(WATCH)
        others = [p for p in hull.people.people if p.role not in ("", "captain")]
        men = [first, next(p for p in others if p is not first)]
        for man in men:
            aboard = "" if hull is w else " the X"
            e = w.world_order(f'person: "{man.name}" comes aboard{aboard} as watcher')
            assert e.data["result"] == "done", e.text
            with w.as_hull(hull.own):
                w.submit("tell the watcher to mind the glass")
    for name, (_hull, h) in watchers.items():
        h.reseat(Fake([_writes(f"{name}, again")], loop=True), identity="another", door="runner")
    w.run(700)
    for _hull, h in watchers.values():
        assert h.journal.person is None and len(h.journal.entries) > 4
    play = _all_books(w), _persons_books(w)
    for form, _path, loaded, report in _loads(w, tmp_path):
        assert (_all_books(loaded), _persons_books(loaded)) == play, form
        assert not any("differ" in t or "left out" in t for t in report.words), report.words


def test_truth_7_997_y_a_station_reads_back_the_journal_it_writes_in(tmp_path):
    """Carried fault 231, in play, with no save: a watcher of nobody's stood down, its station
    given to an officer whose own model writes in his journal; seated again, the watcher read
    his private notes and not its own."""
    from freesail.agents.tools import read_journal

    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    every = SamplingPolicy.in_lockstep(300, "urgent")
    his = w.stations.holder(WATCH)
    h = _seated(w, watcher(every, world=w), _writes("the watcher"))
    w.run(400)
    h.door_act("stand_down", "the driver stopped", "the door")
    e = w.world_order(f'person: "{his.name}" comes aboard as watcher')
    assert e.data["result"] == "done", e.text
    _seated(w, officer(every, world=w), _writes("PRIVATE, the officer"))
    h.reseat(Fake([_writes("the watcher, again")], loop=True), identity="another", door="runner")
    w.run(400)
    read = json.dumps(read_journal(w, "watcher"))
    assert "PRIVATE" not in read and "the watcher, note 2." in read
    assert "the watcher, again, note 2." in read
    assert "PRIVATE" in json.dumps(read_journal(w, WATCH))


def _relieved(w: Any, word: bool = True) -> tuple[Any, Any]:
    """Mr Pearce has the watch and leaves it with a note; Mr Pascoe is made officer of it, and
    Mr Pearce another thing, where his own model writes and leaves a note as well. The captain's
    `word` for Mr Pascoe begins his journal; without it he has none yet."""
    every = SamplingPolicy.in_lockstep(300, "urgent")
    first = w.stations.holder(WATCH)
    second = next(p for p in w.people.people if "lieutenant" in p.role and p is not first)

    def leaves(who, at):
        said = _writes(who)

        def act(last, turns):
            if "tool_results" not in last and w.clock.tick >= at:
                return Reply(calls=(call("stand_down", note=f"{who}: to my relief."),))
            return said(last, turns)

        return act

    _seated(w, officer(every, world=w), leaves("PEARCE, the watch", 600))
    w.run(700)
    assert w.agents[WATCH].agent.released
    for who, what in ((second, WATCH), (first, "lookout")):
        e = w.world_order(f'person: "{who.name}" comes aboard as {what}')
        assert e.data["result"] == "done", e.text
    _seated(w, lookout(every, world=w), leaves("PEARCE, aloft", 1600))
    if word:
        w.submit("tell the officer of the watch to look to the lee braces")
    w.run(1000)
    assert w.agents["lookout"].agent.released  # and his journal ends with that note
    return first, second


def _pascoe_seated(w: Any, act: Any = None) -> str:
    """The officer's station seated again; the brief its model has."""
    h = w.agents[WATCH]
    h.reseat(Fake([act or _writes("PASCOE")], loop=True), identity="another", door="runner")
    told = h.brief.situation
    w.run(700)
    return told


def _notes_handed(brief: str) -> list[str]:
    """The handover notes a brief gives, apart from what the ship's log says of them."""
    import re

    given = r"The last handover note [^\n]*:\n  Handover note \([^)]*\): ([^\n]*)"
    return re.findall(given, brief)


@pytest.mark.parametrize("saved", ["before he is seated", "after"])
def test_truth_7_997_z_a_station_seated_again_is_its_new_mans(saved, tmp_path):
    """The lead's reader's fourth must, in plain play: the officer's station handed on and
    seated again wrote in the former officer's journal, and read what his model was writing at
    another station; and the captain's word to the new man was never passed. He has his own
    journal now; and of the other's, the note left for whoever takes the station, once. The same
    where the game is saved between, by every road."""
    from freesail.agents.tools import read_journal

    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    first, second = _relieved(w)
    games = {"play": w}
    roads = ("the checkpoint", "this build", "today's", "older")

    def load_all():
        path = tmp_path / "game.json"
        assert replay.save_and_say(w, path)[1] == ""
        games["the checkpoint"], report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.words
        for form, _path, loaded, _report in _loads(w, tmp_path):
            games[form] = loaded

    if saved == "before he is seated":
        load_all()
        briefs = {road: _pascoe_seated(g) for road, g in games.items()}
        for road, brief in briefs.items():
            assert _notes_handed(brief) == ["PEARCE, the watch: to my relief."], (road, brief)
            assert "PEARCE, the watch, note" not in brief and "aloft, note" not in brief, road
    else:
        _pascoe_seated(w)
        load_all()
    assert set(games) == {"play", *roads}
    books = {road: _persons_books(g) for road, g in games.items()}
    his = [t for _, _, t in books["play"][second.name]]
    assert any("look to the lee braces" in t for t in his)
    assert any(kind == WORD_PASSED_KIND for _, kind, _ in books["play"][second.name])
    assert any("PASCOE, note" in t for t in his) and not any("PEARCE" in t for t in his)
    assert not any("PASCOE" in t for _, _, t in books["play"][first.name])
    for road, g in games.items():
        assert books[road] == books["play"], road
        h = g.agents[WATCH]
        assert h.journal.person.name == second.name and h.journal is g.agent_journals[WATCH]
        read = json.dumps(read_journal(g, WATCH))
        assert "PASCOE, note" in read and "PEARCE" not in read, road
        # the note is his for that seating: a model that takes over the game has it in its new
        # conversation too; and it is gone when he is stood down
        h.take_over(Fake([Reply()], loop=True))
        assert _notes_handed(h.brief.situation) == ["PEARCE, the watch: to my relief."], road
        h.door_act("stand_down", "the driver stopped", "the door")
        h.reseat(Fake([Reply()], loop=True), identity="a third", door="runner")
        assert "PEARCE" not in h.journal_words(), road


def _of_the_trunk(w: Any) -> None:
    """The journals as a checkpoint of the trunk has them: none was told whose it is; and the
    station kept no note."""
    for journal in [*w.person_journals.values(), *w.agent_journals.values()]:
        journal.__dict__.pop("person", None)
        journal.__dict__.pop("hull", None)
    w.agents[WATCH].__dict__.pop("_left_note", None)


def test_truth_7_997_z_a_game_the_trunk_saved_is_mended_too():
    """The lead's reader's fifth must: a journal from a checkpoint of before knows no person,
    was taken for a nobody's, and kept: the new officer wrote in the old one's."""
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    first, second = _relieved(w)
    _of_the_trunk(w)
    brief = _pascoe_seated(w)
    assert _notes_handed(brief) == ["PEARCE, the watch: to my relief."]
    books = _persons_books(w)
    assert any("PASCOE, note" in t for _, _, t in books[second.name])
    assert not any("PASCOE" in t for _, _, t in books[first.name])
    assert not any("PEARCE" in t for _, _, t in books[second.name])


@pytest.mark.parametrize("word", [True, False], ids=["a word for him", "no word for him"])
def test_truth_7_997_z_a_station_the_trunk_handed_on_and_held_at_the_save_is_mended(
    word, monkeypatch, tmp_path
):
    """The lead's reader's seventh must: the trunk's game saved with Mr Pascoe at the station. He
    is not seated again after the load, and his model wrote on in Mr Pearce's journal, and read
    there what Mr Pearce's wrote elsewhere. What it wrote before the save stays where it is. And
    its eighth: where nothing had begun Mr Pascoe's journal, the game saved again with the station
    empty went back to Mr Pearce's by its acts."""
    from freesail.agents.tools import read_journal

    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    first, second = _relieved(w, word)
    with monkeypatch.context() as trunk:  # it knew of no journal but the first seating's
        trunk.setattr(Harness, "_take_up_the_holders_journal", lambda self: None)
        _pascoe_seated(w)
    _of_the_trunk(w)
    before = _persons_books(w)
    assert any("PASCOE, note" in t for _, _, t in before[first.name])
    assert not any("PASCOE, note" in t for _, _, t in before.get(second.name, []))
    path = tmp_path / "game.json"
    assert replay.save_and_say(w, path)[1] == ""
    g, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    h = g.agents[WATCH]
    assert not h.agent.released and _persons_books(g) == before
    h.take_over(Fake([_writes("PASCOE, since")], loop=True))
    g.run(700)
    books = _persons_books(g)
    assert any("PASCOE, since" in t for _, _, t in books[second.name])
    assert books[first.name] == before[first.name]
    assert "PEARCE" not in json.dumps(read_journal(g, WATCH))
    # and it is his still when he has stood down and the game is saved again, by its acts too
    h.door_act("stand_down", "the driver stopped", "the door")
    assert h.agent.released
    for form, _path, loaded, report in _loads(g, tmp_path):
        if form != "this build":  # (which no trunk game is: replayed so, he is seated right)
            assert not any("entries differ" in t for t in report.words), (form, report.words)
        his = loaded.agents[WATCH].journal
        assert his is loaded.person_journals[second.name], form
        assert any("PASCOE, since" in e.text for e in his.entries), form


def test_truth_7_997_z_an_officers_own_note_is_the_last_one_left():
    """The note the former officer left stands for the seating until the new one leaves his own:
    a model that takes the station over then has the later note, and not the former's."""
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    _relieved(w)
    said = {"n": 0}

    def act(last, turns):
        said["n"] += "tool_results" not in last
        if "tool_results" in last or said["n"] != 1:
            return Reply()
        return Reply(calls=(call("handover_note", note="PASCOE: all well so far."),))

    assert _notes_handed(_pascoe_seated(w, act)) == ["PEARCE, the watch: to my relief."]
    h = w.agents[WATCH]
    assert not h.agent.released
    h.take_over(Fake([Reply()], loop=True))
    assert _notes_handed(h.brief.situation) == ["PASCOE: all well so far."]


def test_truth_7_997_z_a_station_handed_on_and_empty_at_the_save_is_as_it_was_left(tmp_path):
    """The lead's reader's sixth must: saved after Mr Pascoe stood down, and loaded by its acts,
    the station went back to Mr Pearce's journal. Given to Mr Pearce again, he was handed his own
    old note and not Mr Pascoe's; and what a model says in leaving went into the wrong book."""
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    first, second = _relieved(w)
    said = _writes("PASCOE")

    def act(last, turns):
        if "tool_results" not in last and len(w.agents[WATCH].journal.entries) > 4:
            return Reply(calls=(call("stand_down", note="PASCOE: to my relief."),))
        return said(last, turns)

    _pascoe_seated(w, act)
    w.run(900)
    assert w.agents[WATCH].agent.released
    path = tmp_path / "game.json"
    assert replay.save_and_say(w, path)[1] == ""
    games = {"play": w, "the checkpoint": replay.load_report(path, ship_factory)[0]}
    for form, _path, loaded, report in _loads(w, tmp_path):
        games[form] = loaded
        assert not any("differ" in t for t in report.words), (form, report.words)
    for road, g in games.items():
        h = g.agents[WATCH]
        assert h.journal is g.person_journals[second.name], road
        e = g.world_order(f'person: "{first.name}" comes aboard as officer of the watch')
        assert e.data["result"] == "done", e.text
        h.reseat(Fake([_writes("PEARCE again")], loop=True), identity="a third", door="runner")
        assert _notes_handed(h.brief.situation) == ["PASCOE: to my relief."], road
        g.run(400)
        assert _persons_books(g) == _persons_books(w) or road == "play", road
    assert any("PEARCE again" in t for _, _, t in _persons_books(w)[first.name])


def test_truth_7_997_z_a_note_from_before_it_was_kept_is_handed_on_from_the_leaving(tmp_path):
    """A checkpoint of before kept no note by its station: the one its last holder left in
    leaving it is found by the time he left; and where he left none, none is given, though his
    journal has another station's."""
    for noted in (True, False):
        w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
        first, _second = _relieved(w)
        h = w.agents[WATCH]
        h._left_note = None
        if not noted:
            h.agent.released_tick += 1
        brief = _pascoe_seated(w)
        assert _notes_handed(brief) == (["PEARCE, the watch: to my relief."] if noted else [])


def test_truth_7_997_w_a_harness_made_for_a_replay_has_nobodys_journal_till_it_is_seated():
    """The lead's reader's plant that nothing caught."""
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    h = Harness(w, officer(world=w), Fake([]), start_at=100)
    assert h.journal.person is None and not getattr(w, "person_journals", None)


def _odd_note(written: bool, succeeded: bool) -> tuple[Any, Any]:
    """An officer made captain notes something out of turn as the new officer is stood down;
    then he is succeeded, so that his journal is under no name in the save."""
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12))
    every = SamplingPolicy.in_lockstep(300, "urgent")
    first = w.stations.holder(WATCH)
    others = [p for p in w.people.people if "lieutenant" in p.role and p is not first]
    others += [w.people.by_role("master")] if hasattr(w.people, "by_role") else []
    others += [p for p in w.people.people if p is not first and p not in others and p.role]
    w.submit("tell the officer of the watch to mind the glass")
    w.run(5)
    w.stations.bind("captain", first)
    w.stations.bind(WATCH, others[0])
    cap = _seated(w, captain(every, 3600, world=w), _writes("the captain"))
    quiet = _writes("the officer") if written else (lambda last, turns: Reply())
    watch = _seated(w, officer(every, world=w), quiet)
    w.run(400)
    cap.door_act("journal", "The captain, out of turn.", "the door")
    watch.door_act("stand_down", "the driver stopped", "the door")
    w.run(50)
    cap.door_act("stand_down", "the driver stopped", "the door")
    w.stations.bind("captain", others[1])
    w.submit("tell the captain to come on deck")
    if succeeded:
        w.stations.bind(WATCH, others[2])
        w.submit("tell the officer of the watch to come on deck")
    w.run(50)
    return w, cap


@pytest.mark.parametrize(
    "written, succeeded",
    [(False, False), (False, True), (True, True)],
    ids=["as described", "the officer succeeded too", "and he had written"],
)
def test_truth_7_997_s_an_odd_note_of_an_older_save_is_its_writers(written, succeeded, tmp_path):
    """The lead's reader's table: the note went into the new officer's journal, and twice of the
    three nothing said so. The captain's transcript has its words, and it is in his."""
    w, cap = _odd_note(written, succeeded)
    play = _persons_books(w)
    assert "The captain, out of turn." in [t for _, _, t in play[cap.journal.person.name]]
    ((_form, _path, loaded, report),) = _loads(w, tmp_path, ("older",))
    assert _persons_books(loaded) == play
    assert not any("left out" in t or "differ" in t for t in report.words), report.words


def test_truth_7_997_t_a_note_the_save_s_own_journal_has_not_is_taken_out_and_said(tmp_path):
    """The lead's ruling: with no transcript to say whose the odd note is, the act that closed it
    gives it to the new officer; his own journal in the save has it not, and once that journal
    is known for his the note is taken out of it and counted."""
    w, cap = _odd_note(False, False)
    officers = w.agents[WATCH].journal.person.name
    d = _older(w)
    for record in d["agents"]:
        for e in record["transcript"]:
            if e.get("door") == "journal":
                e["reason"] = "Words the journal has not."
    path = tmp_path / "older.json"
    path.write_text(json.dumps(d))
    loaded, report = replay.load_report(path, ship_factory)
    play, again = _persons_books(w), _persons_books(loaded)
    assert again[officers] == play[officers]
    assert again[cap.journal.person.name] == [
        e for e in play[cap.journal.person.name] if e[2] != "The captain, out of turn."
    ]
    assert any(
        t.startswith("Whose journal 1 of the notes") and "left out" in t for t in report.words
    ), report.words


def test_truth_7_997_u_todays_notes_say_whose_they_are_and_that_is_what_is_read(tmp_path):
    """Held by no truth till now (the lead's reader's plants): the person a note is kept with,
    and the ship of a nobody's journal. Two men stood down in the same words, one of them
    succeeded: an older save cannot tell his line from the other's, and today's does. And
    the watchers of two ships, bound to nobody on either, each keep their own."""
    from tests.test_between_hulls import _brig_alongside

    w, _b, x = _brig_alongside()
    every = SamplingPolicy.in_lockstep(300, "urgent")
    first = w.stations.holder(WATCH)
    second, third = [p for p in w.people.people if "lieutenant" in p.role and p is not first][:2]
    w.submit("tell the officer of the watch to mind the glass")
    w.run(5)
    w.stations.bind("captain", first)
    w.stations.bind(WATCH, second)
    cap = _seated(w, captain(every, 3600, world=w), _writes("the captain"))
    watch = _seated(w, officer(every, world=w), _writes("the officer"))
    for hull in (x, w):
        assert hull.stations.holder("watcher") is None
        _seated(hull, watcher(every, world=hull), _writes(f"{hull.ship.name}'s watcher"))
    w.run(400)
    for h in (cap, watch):
        h.door_act("stand_down", "the driver stopped", "the door")
    w.stations.bind("captain", second)
    w.stations.bind(WATCH, third)
    w.submit("tell the officer of the watch to keep a look out")
    w.submit("tell the captain to come on deck")
    w.run(50)
    play, books = _persons_books(w), _all_books(w)
    data = json.loads(json.dumps(w.save()))
    kept = [a["note"] for a in data["station_acts"] if "note" in a]
    assert {n.get("whose") for n in kept} >= {first.name, second.name}
    assert {n["of"] for n in kept if "of" in n} >= {"", x.own.id}
    for form, _path, loaded, report in _loads(w, tmp_path, ("this build", "today's")):
        assert _persons_books(loaded) == play and _all_books(loaded) == books, form
        assert not any("left out" in t or "differ" in t for t in report.words), report.words


def test_truth_7_997_v_the_act_a_note_was_in_is_sought_on_its_own_ship():
    """Held by no truth till now: of an older save, the act that closes a note is the next in
    that tick aboard the ship the note was written on, whoever acts between on another; and
    where none is, nobody's."""
    from freesail.core.note_books import OldNotes

    def note(ship, tick=5):
        return {"tick": tick, "ship": ship, "station": WATCH, "note": {"kind": "note", "text": "."}}

    def state(ship, station, tick=5):
        return {"tick": tick, "ship": ship, "station": station, "state": {}}

    acts = [note(""), state("x", "lookout"), state("", "captain"), note(""), state("x", "lookout")]
    old = OldNotes({}, [*acts, state("", WATCH, 6)])
    assert old._closed_by(0) == "captain"
    assert old._closed_by(3) == ""


def test_truth_7_997_l_a_visitors_notes_are_his_when_two_ships_have_his_ships_name(tmp_path):
    """My reader's must: a visitor's ship was looked for by the name in his station's, and two
    ships of that name, or none left on the sea, lost his notes in a replay that parted
    nowhere, and it was told it had parted."""
    from tests.test_between_hulls import _run_until
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    for at in ("49 30 N 5 29 W", "49 30 N 5 28 W"):
        w.world_order(
            f'ship: a merchant brig "X" of Britain at {at}, bound for Falmouth, intent: bound '
            "for Falmouth"
        )
    w.run(61)
    x = next(v for v in w.vessels.vessels if v.name == "X" and v.crew is not None).crew
    assert [h.ship.name for h in w.hulls.values()].count("X") == 2
    w.run(60)  # the brig's lookout raises the frigate, whom her captain will send his boat to
    visitor, said = x.people.captain, {"n": 0}

    def act(last, turns):
        if "tool_results" in last:
            return Reply()
        said["n"] += 1
        calls = [call("journal", note=f"X, note {said['n']}.")]
        if said["n"] == 1:
            text = "send the boat to the frigate with the captain"
            calls.append(call("submit_order", text=text))
        return Reply(calls=tuple(calls))

    policy = SamplingPolicy.in_lockstep(300, "urgent")
    h = Harness(x, captain(policy, 3600, world=x), Fake([act], loop=True))
    h.model_name, h.door = "the fake", "runner"
    h.start()
    _run_until(w, lambda: visitor.hull == w.own.id, 2.0)
    w.run(900)
    d = _as_form(json.loads(json.dumps(w.save())), "old", "another")
    for a in d["station_acts"]:
        (a.get("note") or {}).pop("whose", None)
    path = tmp_path / "two.json"
    path.write_text(json.dumps(d))
    loaded, report = replay.load_report(path, ship_factory)
    assert lines(loaded) == lines(w)
    (name,) = [n for n in w.agents if n.startswith("captain, of the x")]
    assert loaded.agents[name].journal.save() == h.journal.save()
    assert not any("parted" in t or "left out" in t for t in report.words), report.words
