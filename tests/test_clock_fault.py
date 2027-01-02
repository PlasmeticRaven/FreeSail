"""The clock's guard (carried fault 205; `freesail.core.fault`): a tick that raises.

A tick is made to raise at places all through it, and then: the clock is held and never goes
on from part of a tick; the fault is written where whoever mends the game can read it; it is
said in the game's words on the page, at the console, in the terminal's door and to every
station, one waiting among them; no checkpoint is made of the world left part-way through, and
the save loads as the game stood at the last whole second. A station may still leave, by each
of its ways, at once.

The identities are made up; the consent records and the saves go to a temporary directory.
"""

from __future__ import annotations

import io
import json
import re
import shlex
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest

from freesail.agents import OPT_OUT_TOKEN, Fake, Harness, call, consent, reply, watcher
from freesail.agents import repl as repl_mod
from freesail.agents.agent import STOOD_DOWN, SamplingPolicy
from freesail.agents.journal import person_journal
from freesail.api.session import make_world, ship_factory
from freesail.core import acts, replay
from freesail.core import fault as fault_mod
from freesail.core.events import Severity
from freesail.core.world import Scenario, World
from freesail.ui.console import Console

ROOT = Path(__file__).resolve().parents[1]
FRIGATE = str(ROOT / "data/ships/frigate-36.yaml")
WEIGHTS = "made-up-model-Q4, for the clock's guard"
SAID = "the water would not hold still"  # the planted error's own words
# what the answer to a save adds in a stopped game
SAVED_WORDS = (
    "It is the game as it stood at the last whole second, before the one a fault in the game "
    "stopped."
)


class Broken(Exception):
    """The planted error, which nothing in the game raises or catches by name."""


def frigate_world(seed: int = 7) -> World:
    scenario = Scenario(wind_from_deg=0.0, ship_heading_deg=180.0, gustiness=0.0, variability=0.0)
    return make_world(seed, FRIGATE, scenario)


def raises(*_a: Any, **_k: Any) -> Any:
    raise Broken(SAID)


def writes_then_raises(world: World) -> Any:
    """A part of the tick that has written its line when it raises."""

    def part(*_a: Any, **_k: Any) -> Any:
        world.record(Severity.NOTABLE, "test.line", "A line of the broken second.")
        raise Broken(SAID)

    return part


def break_tick(world: World, monkeypatch: Any, where: str) -> None:
    """The next tick raises, at a place in it: before the clock moves, at the ship's step,
    in the water, in the last of its parts, or half-way through a line's own writing."""
    if where == "the clock":
        monkeypatch.setattr(world.clock, "advance", raises, raising=False)
    elif where == "the ship":
        monkeypatch.setattr(world.ship, "step", raises)
    elif where == "after a line":
        monkeypatch.setattr(world.dealings, "tick", writes_then_raises(world))
    elif where == "the reports":
        from freesail.world import reports

        monkeypatch.setattr(reports, "tick", writes_then_raises(world))
    else:
        raise AssertionError(where)


PLACES = ("the clock", "the ship", "after a line", "the reports")


def tick_breaks(world: World) -> None:
    with pytest.raises(Broken, match=SAID):
        world.tick()


# the two roads a load takes the stations by: their replies played again, or their acts given
ROADS = (replay.BY_TRANSCRIPT, replay.BY_ACTS)


def loaded(path: Path, road: str = replay.BY_TRANSCRIPT) -> World:
    return replay.replay(replay.load_file(path), ship_factory, road=road)


# ---------------------------------------------------------------------------
# The World
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("where", PLACES)
def test_a_tick_that_raises_holds_the_clock_at_the_last_whole_second(monkeypatch, where):
    """The error goes up whole to whoever ran the tick; the clock stands at the last whole
    second, the record ends there, and no tick, no order and no driver's line is taken."""
    w = frigate_world()
    w.submit("set the jib")
    w.run(90)
    before = (len(w.log), w.log.digest(), len(w.journal), len(w.inputs))
    with monkeypatch.context() as m:
        break_tick(w, m, where)
        tick_breaks(w)
    # the part that raised is mended now, and still the world does not go on from half a tick
    assert w.fault is not None and w.fault.part_way and w.fault.kept == 90
    assert w.clock.tick == 90
    for _ in range(2):
        with pytest.raises(fault_mod.ClockStopped, match="The clock is stopped"):
            w.tick()
    with pytest.raises(fault_mod.ClockStopped):
        w.run(5)
    answer = w.submit("set the fore topsail")
    assert answer.kind == fault_mod.HELD_KIND and "no order is taken" in answer.text
    assert w.world_order("a gale from the west").kind == fault_mod.HELD_KIND
    with pytest.raises(ValueError, match="The clock is stopped"):
        w.follow("nobody")
    assert w.clock.tick == 90
    assert (len(w.log), w.log.digest(), len(w.journal), len(w.inputs)) == before


def test_a_keys_shape_in_the_errors_message_is_not_in_the_faults_file(tmp_path):
    """The message is the error's own, whatever it holds, and the file goes to whoever mends
    the game: a key's shape is taken out of it wherever it stands, and the file asks to be
    looked over first."""
    key = "sk" + "-ant-" + "made0up1for2the3test4"
    w = frigate_world()
    w.run(3)
    try:
        raise Broken(f"the door said {key} is spent")
    except Broken as e:
        fault = fault_mod.between(w, e)
    page = fault_mod.written(w, fault, tmp_path).read_text(encoding="utf-8")
    assert key in fault.trace and key not in page
    assert "Broken: the door said [a key's shape] is spent" in page
    assert "Look this over before you send it on" in page.splitlines()[1]


@pytest.mark.parametrize("stop", [KeyboardInterrupt, SystemExit])
@pytest.mark.parametrize("by", ["the World", "the server's driver", "the console"])
def test_an_interrupt_within_a_tick_goes_up_and_the_world_is_held(monkeypatch, tmp_path, by, stop):
    """Ctrl-C, or an exit, in the middle of a second: no driver swallows it, and the second it
    broke is as much undone as any other's; the clock is stopped at the last whole one."""
    monkeypatch.chdir(tmp_path)
    w = frigate_world()
    w.run(5)
    if by == "the World":
        tick = w.tick
    elif by == "the console":
        c = Console(w, out=io.StringIO())
        tick = lambda: c.handle_line("tick 1")  # noqa: E731
    else:
        from freesail.ui.server import Driver

        d = Driver(w)
        tick = lambda: d.tick(1)  # noqa: E731

    def stopped(*_a: Any, **_k: Any) -> Any:
        raise stop

    with monkeypatch.context() as m:
        m.setattr(w.ship, "step", stopped)
        with pytest.raises(stop):
            tick()
    assert w.fault is not None and w.fault.part_way and w.fault.kept == 5
    with pytest.raises(fault_mod.ClockStopped):
        w.tick()


def test_what_the_broken_second_wrote_is_out_of_the_log_and_in_the_faults_file(
    monkeypatch, tmp_path
):
    w = frigate_world()
    w.run(20)
    break_tick(w, monkeypatch, "after a line")
    tick_breaks(w)
    assert not [e for e in w.log if e.kind == "test.line"]
    assert len(w.fault.lines) == 1 and "A line of the broken second." in w.fault.lines[0]
    path = fault_mod.written(w, w.fault, tmp_path / "kept")
    assert path is not None and path.name == "freesail-fault-seed7-tick21.txt"
    page = path.read_text(encoding="utf-8")
    assert "Tick 21 could not be finished. The last whole tick is 20" in page
    assert "A line of the broken second." in page and "Seed 7" in page and "Python 3" in page
    # the whole of the error, down to the line that raised
    assert f"Broken: {SAID}" in page and "Traceback" in page and "in part" in page


def test_a_tick_that_raises_in_another_ships_part_holds_the_whole_game(monkeypatch):
    """Another hull's tick is a part of the followed hull's: the fault is the World's, found
    from any hull of it, and the hull current is the followed one again."""
    from tests.test_brains import put
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    put(w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth")
    w.run(61)
    other = next(h for hid, h in w.hulls.items() if hid in w.vessels.crewed_ids)
    logs = {hid: (len(h.log), h.log.digest()) for hid, h in w.hulls.items()}
    own = w.own

    def part(*_a: Any, **_k: Any) -> Any:
        w.record(Severity.NOTABLE, "test.line", "A line in her own log.")
        raise Broken(SAID)

    monkeypatch.setattr(other.ship, "step", part)
    tick_breaks(w)
    assert w.own is own and w.is_followed
    assert w.fault.kept == w.clock.tick == 61
    assert fault_mod.fault_of(other) is w.fault
    assert "A line in her own log." in " ".join(w.fault.lines)
    assert {hid: (len(h.log), h.log.digest()) for hid, h in w.hulls.items()} == logs


def test_a_hull_made_within_the_broken_second_is_in_no_save(monkeypatch):
    w = frigate_world()
    w.run(5)
    was = {b["id"] for b in w.save()["hulls"]}

    def part(*_a: Any, **_k: Any) -> Any:
        twin = object.__new__(type(w.own))
        twin.__dict__.update({**w.own.__dict__, "id": "made-in-it", "agents": {}})
        w.hulls["made-in-it"] = twin
        raise Broken(SAID)

    monkeypatch.setattr(w.ship, "step", part)
    tick_breaks(w)
    assert "made-in-it" in w.hulls
    saved = w.save()
    assert {b["id"] for b in saved["hulls"]} == was
    assert "made-in-it" not in json.dumps(saved.get("hull_logs"))


def test_an_error_met_while_the_second_is_taken_out_leaves_the_clock_stopped(monkeypatch):
    w = frigate_world()
    w.run(5)
    monkeypatch.setattr(w.ship, "step", raises)
    monkeypatch.setattr(w.log, "strike_after", lambda _t: 1 / 0, raising=False)
    tick_breaks(w)  # the first error is the one that goes up
    assert w.fault.error == f"Broken: {SAID}" and "ZeroDivisionError" in w.fault.trace
    with pytest.raises(fault_mod.ClockStopped):
        w.tick()


# ---------------------------------------------------------------------------
# The save and the checkpoint
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("where", PLACES)
def test_a_stopped_game_is_saved_whole_and_no_checkpoint_is_made_of_it(
    monkeypatch, tmp_path, where
):
    """The save is of the last whole second, has the log a game run to it has, loads, and runs
    on; there is no checkpoint beside it, and an older one of the same name is taken away."""
    w = frigate_world()
    w.submit("set the jib")
    w.run(90)
    path = tmp_path / "game.json"
    replay.save_to_file(w, path)
    ckpt = replay.checkpoint_path(path)
    assert ckpt.exists()
    digest = w.log.digest()
    with monkeypatch.context() as m:
        break_tick(w, m, where)
        tick_breaks(w)
    replay.save_to_file(w, path)
    assert path.exists() and not ckpt.exists()
    with pytest.raises(replay.PartWay):
        replay.checkpoint_bytes(w)
    with pytest.raises(replay.PartWay):
        replay.write_checkpoint(w, tmp_path / "other.ckpt")
    assert not list(tmp_path.glob("*.ckpt"))
    assert replay.trial_copy(w) is None
    saved = replay.load_file(path)
    assert saved["end_tick"] == 90
    # the road a load takes, with its own checks of the log
    copy, report = replay.load_report(path, ship_factory)
    assert copy.clock.tick == 90 and copy.log.digest() == digest and copy.fault is None
    assert not [ln for ln in report.words if "differ" in ln or "parted" in ln]
    copy.run(30)
    clean = frigate_world()
    clean.submit("set the jib")
    clean.run(120)
    assert copy.log.digest() == clean.log.digest()


ACTION_S = 430  # the first action to her drum and her guns cast loose (tick 420)
ACTION_LEFT = 390  # the tick its watcher stands down at


def _first_action() -> World:
    """The first action with a scripted watcher, sampled every half minute, who stands down at
    ACTION_LEFT: guns, books of standing orders read and put by, and a second crewed ship."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(str(ROOT / "data/scenarios/first-action.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    notes = [
        r
        for k in range(ACTION_LEFT // 30)
        for r in (reply("", call("journal", note=f"note {k}")), reply(f"All well, {k}."))
    ]
    h = _seated(w, *notes, reply("", call("stand_down", note="Enough for today.")))
    h.save_fn = lambda *_: None  # its leaving's own save, not this test's
    return w


def _books(w: World) -> dict[str, Any]:
    """Each ship's book of standing orders as a save writes it."""
    return {hid: h.standing.book.save() for hid, h in w.__dict__["hulls"].items()}


def _apart(a: Any, b: Any, at: str = "") -> Any:
    """The names of what differs between two saves, a list's entries under `[]`, another
    ship's own under the names the game's first ship's has."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a.keys() | b.keys():
            yield from _apart(a.get(k), b.get(k), f"{at}.{k}" if at else k)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for x, y in zip(a, b, strict=True):
            yield from _apart(x, y, f"{at}[]")
    elif a != b:
        yield at.removeprefix("hulls[].")


def _held(w: World, station: str, every: int = 300) -> Harness:
    """A station held by a scripted model that says nothing."""
    from freesail.agents import Reply
    from freesail.agents.remote import make_station

    h = Harness(
        w, make_station(w, station, SamplingPolicy(every_s=every)), Fake([Reply()], loop=True)
    )
    h.model_name, h.save_fn = WEIGHTS, lambda *_: None
    h.start()
    return h


def _strikes() -> World:
    """The captive's scenario as shipped, a second before the player's ship strikes: the game lets
    the officer at his station go, and her captain's station is bound to another."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(str(ROOT / "data/scenarios/captive.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    for station in ("captain", "officer of the watch"):
        _held(w, station)
    w.run(119)
    return w


def _watch_changes() -> World:
    """A second before noon, two lieutenants at their stations and the deck with him whose watch
    goes below."""
    start = datetime(1805, 6, 12, 11, 59)
    w = make_world(7, FRIGATE, Scenario(start_time=start, gustiness=0.0, variability=0.0))
    _held(w, "second officer")
    _held(w, "third officer")
    w.submit(f"{w.stations.holder('second officer').name}, you have the deck")
    w.run(59)
    assert w.agents["second officer"].agent.deck
    return w


def _director_samples() -> World:
    """A second before the director above the game is sampled."""
    from freesail.agents import director

    w = frigate_world()
    director.set_brief(w, "quiet-passage", source="the test")
    _held(w, "director", every=30)
    w.run(29)
    return w


def _second_worked_and_broken(w: World, monkeypatch: Any) -> tuple[dict[str, Any], set[str]]:
    """The game's save before its next second, which is worked to its end and then breaks, and the
    names of what differs from it in the stopped game's save."""
    whole, before = World._second, w.save()

    def whole_and_raises(self: World) -> None:
        whole(self)
        if self.is_followed:
            raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", whole_and_raises)
        tick_breaks(w)
    return before, set(_apart(before, w.save()))


# seconds that the first action has none of, and what of the list differs in each and in no other
OTHER_SECONDS = {
    "her ship strikes": (_strikes, {"stations", "agents[].state", "agents[].state_words"}),
    "the watch changes": (_watch_changes, {"agents[].deck"}),
    "the director samples": (_director_samples, {"director.budget"}),
}


def _listed(path: str) -> list[str]:
    """The names of the list that a figure of a save falls under."""
    return [
        n
        for n in fault_mod.OF_THE_BROKEN_SECOND
        if path == n or path.startswith((f"{n}[]", f"{n}."))
    ]


@pytest.mark.parametrize("second", OTHER_SECONDS)
def test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list(
    monkeypatch, tmp_path, second
):
    """Three things a broken second leaves in the stopped game's save that the first action never
    does, each on the list, and nothing off it. The save loads as the game of the second before:
    the station let go is held again, by whichever door, and the deck is where it was."""
    make, differs = OTHER_SECONDS[second]
    w = make()
    decks = {n: h.agent.deck for n, h in w.agents.items()}
    _before, apart = _second_worked_and_broken(w, monkeypatch)
    names = {n for p in apart for n in _listed(p)}
    assert not [p for p in apart if not _listed(p)]
    assert differs <= names, (differs, names)
    if second == "her ship strikes":
        officer = w.agents["officer of the watch"].agent
        # the game's own doing, inside the tick: his model was asked nothing and answered nothing
        assert officer.released_reason.startswith("stood down by the ship") and officer.released
    if second == "the watch changes":
        assert {n: h.agent.deck for n, h in w.agents.items()} != decks
    replay.save_to_file(w, tmp_path / "game.json")
    again = loaded(tmp_path / "game.json")
    assert again.clock.tick == w.fault.kept
    assert {n: h.agent.deck for n, h in again.agents.items()} == decks
    assert not any(h.agent.released for h in again.agents.values())


def _orders(*texts: str) -> Any:
    """A model that gives one order a turn, and says nothing."""
    left = list(texts)

    def act(last: Any, turns: Any) -> Any:
        if "tool_results" in last or not left:
            return reply("")
        return reply("", call("submit_order", text=left.pop(0)))

    return act


def _brig_commanded(w: World, brig: Any) -> Harness:
    h = _held(brig, "captain", every=30)
    h.model = Fake([_orders("steer south", "take in the jib")], loop=True)
    w.run(60)
    assert sum(len((e.get("reply") or {}).get("calls") or ()) for e in h.transcript) == 2
    return h


def _nobody_aboard(w: World, brig: Any) -> None:
    w.run(60)


def _her_captain_aboard(w: World, brig: Any) -> None:
    _brig_commanded(w, brig)


def _her_captain_stood_down(w: World, brig: Any) -> None:
    _brig_commanded(w, brig).door_act("stand_down", "the driver stopped", "the door")
    w.run(30)


def _our_officer_aboard(w: World, brig: Any) -> None:
    h = _held(w, "second officer", every=30)
    him = w.stations.holder("second officer")
    e = w.submit(f"send the boat to the X with {him.name}")
    assert e.kind != "order.rejected", e.text
    for _ in range(60):
        w.run(30)
        if him.hull == brig.id:
            break
    assert h in brig.agents.values() and h not in w.agents.values()
    h.model = Fake([_orders("say all well aboard her", "say all well still")], loop=True)
    w.run(60)


def _her_people_aboard_us(w: World, brig: Any) -> None:
    assert [n for n in w.agents if n.endswith("of the x, aboard the amazon")]


LOST = {
    "nobody held aboard": _nobody_aboard,
    "her captain": _her_captain_aboard,
    "her captain, stood down": _her_captain_stood_down,
    "our officer aboard her": _our_officer_aboard,
    "her people aboard us": _her_people_aboard_us,
}


@pytest.mark.parametrize("who", LOST)
def test_a_ship_done_with_in_the_broken_second_is_in_the_save_as_before_it(
    who, monkeypatch, tmp_path
):
    """Carried fault 249: a ship sunk or done with in the broken second went from the stopped
    game's save with all that was hers, and the save loaded as another game: by her captain's
    silent order, with not a word (the lead's reader's must). She is in it as before, whoever was
    aboard her or of her: the load has her log and every station's replies, second for second."""
    from freesail.world import crews
    from tests.test_between_hulls import _brig_alongside
    from tests.test_replies_placed import two_visitors

    if who == "her people aboard us":
        w, vessel = two_visitors()
        brig = vessel.crew
    else:
        w, vessel, brig = _brig_alongside()
    LOST[who](w, brig)
    before = {hid: (len(h.log), h.log.digest(), h.ship.heading) for hid, h in w.hulls.items()}
    held = {(hid, n) for hid, h in w.hulls.items() for n, a in h.agents.items() if a.agent.state}
    open_ = {
        (hid, n) for hid, h in w.hulls.items() for n, a in h.agents.items() if not a.agent.released
    }
    whole = World._second

    def done_with(self: World) -> None:
        whole(self)
        if self.is_followed:
            vessel.done = True
            crews.release_done(self)  # as the game does of any ship done with
            assert str(vessel.id) not in self.hulls

    monkeypatch.setattr(World, "_second", done_with)
    _before, apart = _second_worked_and_broken(w, monkeypatch)
    monkeypatch.setattr(World, "_second", whole)
    assert not [p for p in apart if not _listed(p)], apart
    assert list(w.hulls) == list(before)
    path = replay.save_to_file(w, tmp_path / "game.json")
    again, report = replay.load_report(path, ship_factory)
    assert again.clock.tick == w.fault.kept
    got = {hid: (len(h.log), h.log.digest(), h.ship.heading) for hid, h in again.hulls.items()}
    assert got == before, report.words
    assert open_ == {
        (hid, n)
        for hid, h in again.hulls.items()
        for n, a in h.agents.items()
        if not a.agent.released
    }
    assert held == {(hid, n) for hid, h in again.hulls.items() for n in h.agents}
    assert not any("parted" in ln or "differ" in ln for ln in report.words), report.words


def _goes_across(w: World) -> tuple[Harness, Any]:
    """Our officer sent aboard the brig: till our boat puts him there."""
    h = _held(w, "second officer", every=30)
    him = w.stations.holder("second officer")
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    brig = w.vessels.find("X").crew
    return h, lambda: h in brig.agents.values()


def _comes_home(w: World) -> tuple[Harness, Any]:
    """Our officer aboard the brig, sent for: till a boat brings him home."""
    h, across = _goes_across(w)
    while not across():
        w.run(1)
    h.model = Fake([_orders("come aboard")], loop=True)
    return h, lambda: h not in w.vessels.find("X").crew.agents.values()


def _hoisted_in(w: World) -> tuple[Harness, Any]:
    """An officer in our launch: till she is alongside and hoisted in. She pulls off first, so that
    she comes alongside in a second of the clock's: lying alongside she is hoisted in by the
    order, and there is no second in which he is moved."""
    assert w.submit("go to the launch").kind != "order.rejected"
    boat = w.own
    w.run(10)
    h = _held(boat, "officer of the watch", every=30)
    w.submit("pull to the north")
    w.run(90)
    w.submit("come alongside")
    assert boat.id in w.hulls
    return h, lambda: boat.id not in w.hulls


def _a_nobodys_journal_goes_across(w: World) -> tuple[Harness, Any]:
    """A watcher of nobody's, its station given since to a man of ours, who is sent aboard the
    brig: it writes in the journal it began, and would be given his as it is carried."""
    h = _held(w, "watcher", every=30)
    w.run(5)
    h.door_act("stand_down", "the driver stopped", "the door")
    him = w.stations.holder("second officer")
    w.submit(f"tell {him.name} to mind the glass")  # so he has a journal of his own
    e = w.world_order(f'person: "{him.name}" comes aboard as watcher')
    assert e.data["result"] == "done", e.text
    h.reseat(Fake([reply("")], loop=True), identity=WEIGHTS, door="runner")
    assert h.journal is not person_journal(w, him)
    assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
    brig = w.vessels.find("X").crew
    return h, lambda: h in brig.agents.values()


def _her_captains(w: World) -> tuple[Harness, Any]:
    """The brig's captain, and she done with."""
    h = _held(w.vessels.find("X").crew, "captain", every=30)
    return h, None


CARRIED = {
    "our officer goes across": _goes_across,
    "our officer comes home": _comes_home,
    "the launch is hoisted in": _hoisted_in,
    "a nobody's journal goes across": _a_nobodys_journal_goes_across,
    "her captain's ship is lost": _her_captains,
}


@pytest.mark.parametrize("who", CARRIED)
def test_a_station_moved_in_the_broken_second_leaves_from_where_it_was(who, monkeypatch, tmp_path):
    """The lead's reader's: a boat puts an officer aboard another ship, or home, or is hoisted in
    with him, in the second that breaks; or his ship is lost in it. His station is where it was,
    and when its model leaves the game for good the leaving is kept by a load of either road,
    and the game is the one played."""
    from freesail.agents.harness import seating
    from freesail.world import crews
    from tests.test_between_hulls import _brig_alongside

    def begun() -> tuple[World, Harness, Any]:
        w, _vessel, _brig = _brig_alongside()
        return w, *CARRIED[who](w)

    w, h, moved = begun()
    if moved is None:
        w.run(30)
        vessel = w.vessels.find("X")
    else:  # the second itself, found in a game the same
        for _ in range(3600):
            w.run(1)
            if moved():
                break
        else:
            raise AssertionError("no boat moved him")
        at = w.clock.tick
        w, h, _moved = begun()
        w.run(at - 1 - w.clock.tick)
        assert not _moved()
    where = [(hid, list(x.agents.items())) for hid, x in w.hulls.items()]
    was, whole = (h.world, h.station.name, h.journal, w.followed), World._second
    before = w.save()

    def in_it(self: World) -> None:
        whole(self)
        if self.is_followed:
            if moved is None:
                vessel.done = True
                crews.release_done(self)
            else:
                assert _moved()
            raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", in_it)
        tick_breaks(w)
    assert [(hid, list(x.agents.items())) for hid, x in w.hulls.items()] == where
    assert (h.world, h.station.name, h.journal, w.followed) == was
    apart = set(_apart(before, w.save()))
    assert not [p for p in apart if not _listed(p)], apart  # and in the save but once
    h.door_act("leave", "Enough.", "the opt_out tool", final=True)
    assert not seating(w, "officer of the watch", WEIGHTS).ok
    data = json.loads(json.dumps(w.save()))
    for road in ROADS:
        path = tmp_path / f"{road}.json"
        path.write_text(json.dumps(data))
        again = loaded(path, road)
        assert again.clock.tick == w.fault.kept
        rule = seating(again, "officer of the watch", WEIGHTS)
        assert not rule.ok and "left this game for good" in rule.why, road
        assert {hid: x.log.digest() for hid, x in again.hulls.items()} == {
            hid: x.log.digest() for hid, x in w.hulls.items()
        }, road


@pytest.mark.parametrize("seated", ["second officer", ""], ids=["seated", "the captain"])
def test_the_player_moved_in_the_broken_second_is_shown_where_he_was(seated, monkeypatch, tmp_path):
    """A boat puts the player aboard the brig in the second that breaks, seated as an officer or
    the captain at the prompt, whom the page follows there: the stopped game is of the second
    before, and has him aboard the frigate, as its save has."""
    from freesail.agents.seat import seat_player
    from freesail.world.knowledge import players_hull_id
    from tests.test_between_hulls import _brig_alongside

    def begun() -> tuple[World, Any, Any]:
        w, _vessel, brig = _brig_alongside()
        if seated:
            seat_player(w, seated)
        him = w.stations.holder(seated) if seated else w.people.captain
        assert w.submit(f"send the boat to the X with {him.name}").kind != "order.rejected"
        return w, brig, him

    w, brig, him = begun()
    for _ in range(3600):
        w.run(1)
        if him.hull == brig.id:
            break
    at, went = w.clock.tick, w.followed
    assert players_hull_id(w) == brig.id
    assert at > 100 and (went == brig.id) is (not seated)
    w, brig, him = begun()
    w.run(at - 1 - w.clock.tick)
    ours = w.players
    seat = ours.player_seat

    def shown() -> tuple[Any, ...]:
        placed = (seat.world, seat.station, seat.journal) if seat is not None else None
        extras = [h.ship.extra.get("player_seat") for h in (ours, brig)]
        return placed, w.followed, w.own, ours.player_seat, brig.player_seat, extras

    was, before, whole = shown(), w.save(), World._second

    def in_it(self: World) -> None:
        whole(self)
        if self.is_followed or him.hull == brig.id:
            assert shown() != was
            raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", in_it)
        tick_breaks(w)
    assert shown() == was and w.save()["player_in"] == ours.id
    apart = set(_apart(before, w.save()))
    assert not [p for p in apart if not _listed(p)], apart
    path = replay.save_to_file(w, tmp_path / "game.json")
    again, report = replay.load_report(path, ship_factory)
    if seated:
        assert again.player_seat.station.name == seated, report.words
    assert again.followed == w.followed
    assert {hid: x.log.digest() for hid, x in again.hulls.items()} == {
        hid: x.log.digest() for hid, x in w.hulls.items()
    }


def test_the_players_seat_and_the_journals_of_the_broken_second_are_put_back(monkeypatch):
    """The player seated as another officer in the second that breaks, and a journal begun in it:
    the stopped game has him where he was, and no such journal. (The boats' errands are the slow
    tier's; this holds the putting back for the fast one.)"""
    from freesail.agents.journal import Journal
    from freesail.agents.seat import seat_player

    w = frigate_world()
    seat_player(w, "second officer")
    w.run(5)
    was, books, whole = w.player_seat, dict(w.agent_journals), World._second
    assert was is not None

    def seats_him_anew(self: World) -> None:
        whole(self)
        w.player_seat = None
        seat_player(w, "third officer")
        w.agent_journals["a station of that second"] = Journal("a station of that second")
        assert w.player_seat is not was
        raise Broken(SAID)

    with monkeypatch.context() as m:
        m.setattr(World, "_second", seats_him_anew)
        tick_breaks(w)
    assert w.player_seat is was and was.station.name == "second officer"
    assert w.ship.extra.get("player_seat") is was and w.agent_journals == books


def test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it(
    monkeypatch, tmp_path
):
    """The save of a stopped game beside the same game's save a second earlier, field by field,
    at every second of an action that has a new kind of line, an order fired or a book changed
    on any ship, or a station's sample or its leaving, each worked to its end before it breaks:
    what differs is `fault.OF_THE_BROKEN_SECOND`, no less and no more, but for what only the test
    of other seconds has one of. One in which an order fired loads, and runs as the game that never
    broke, her book with it."""
    clean, kinds, seconds = _first_action(), set(), set()
    books = [_books(clean)]
    for t in range(1, ACTION_S + 1):
        clean.tick()
        books.append(_books(clean))
        logs = [h.log.all() for h in clean.__dict__["hulls"].values()]
        new = {e.kind for log in logs for e in log if e.tick == t} - kinds
        sampled = clean.agents["watcher"].agent.last_sample_tick == t
        if new or sampled or books[t] != books[t - 1]:
            seconds.add(t)
        kinds |= new
    assert len(seconds) > 20 and len(kinds) > 30, (seconds, kinds)
    assert ACTION_LEFT in seconds and clean.agents["watcher"].agent.left_by == STOOD_DOWN

    found, fired = set(), 0
    w = _first_action()
    for t in range(1, max(seconds) + 1):
        if t in seconds:
            copy = replay._replay_copy(w, 0, 0, [], None)[0]  # its station's model with it
            before, apart = _second_worked_and_broken(copy, monkeypatch)
            if t == ACTION_LEFT:
                # its leaving is no part of the second's work (carried fault 302): beside the
                # save of a game it left by a door as the second before ended
                left = replay._replay_copy(w, 0, 0, [], None)[0]
                left.agents["watcher"].door_act(
                    "stand_down_note", "Enough for today.", "its own word"
                )
                # the copies' own salts, and the act's number, the second's reply having had one;
                # and the word of whose second an act was made in (carried fault 669): the
                # leaving inside the second says it, the door's between two seconds has none
                apart = set(_apart(left.save(), copy.save()))
                apart -= {"sail_salt", "agents[].door_seqs[]", "station_acts[].in_second"}
            if not fired and t % 30 and "standing_orders[].fired" in apart:
                fired = t
                replay.save_to_file(copy, tmp_path / "game.json")
            found |= apart
        w.tick()
    assert not [p for p in found if not _listed(p)]
    elsewhere = {"stations", "agents[].deck", "director.budget"}
    elsewhere |= {"agents[].state", "agents[].state_words"}  # as her ship strikes
    assert {n for p in found for n in _listed(p)} == {*fault_mod.OF_THE_BROKEN_SECOND} - elsewhere

    again = loaded(tmp_path / "game.json")
    assert again.clock.tick == fired - 1
    on = fired - fired % 30 + 29  # to the station's next sample
    again.run(on - again.clock.tick)
    lines = [e.line() for e in clean.log.all() if e.tick <= on]
    assert [e.line() for e in again.log.all()] == lines
    assert _books(again)["the ship"] == books[on]["the ship"]


def _seated(w: World, *replies: Any) -> Harness:
    """The watcher seated with a scripted model, sampled every half minute."""
    h = Harness(w, watcher(SamplingPolicy(every_s=30)), Fake(list(replies)))
    h.model_name = WEIGHTS
    h.start()
    return h


def test_a_station_whose_reply_was_in_the_broken_second_is_saved_as_before_it(
    monkeypatch, tmp_path
):
    """The broken second's reply, its journal's line and its order are out of the record with
    it, their places among the station's acts too; and the game replays to the same log."""

    replies = [
        r
        for k in range(6)
        for r in (reply("", call("journal", note=f"note {k}")), reply(f"All well, {k}."))
    ]
    w = frigate_world()
    h = _seated(w, *replies)
    w.run(59)
    h.door_act("journal", "between the seconds", "its own hand")
    hand = person_journal(w, "a hand of no station")  # a person's own, kept by the name
    digest, transcript = w.log.digest(), list(h.transcript)
    notes = [e.text for e in h.journal.entries]
    state = acts.state_of(h)
    counts = [len(x) for x in (w.journal, w.inputs, w.world_orders, w.station_acts)]

    # the station samples at the glass of this tick, writes its note, and the tick raises after
    real = h._end_sample

    def ends_and_raises(*a: Any, **k: Any) -> Any:
        real(*a, **k)
        assert len(h.transcript) > len(transcript)
        h.door_act("journal", "within the broken second", "its own hand")
        hand.append(w, "A person's own line, within it.")
        w.submit("call all hands")
        w.world_order("the wind west, 20 knots")
        raise Broken(SAID)

    monkeypatch.setattr(h, "_end_sample", ends_and_raises)
    tick_breaks(w)
    monkeypatch.undo()
    assert w.fault.kept == 59 and h.transcript == transcript
    assert [e.text for e in h.journal.entries] == notes
    assert not hand.entries
    assert [len(x) for x in (w.journal, w.inputs, w.world_orders, w.station_acts)] == counts
    assert len(h._door_seqs) == sum(1 for e in h.transcript if "door" in e) == 1
    # a load has the station as it stood at the last whole second, and not as the broken one
    # left it
    path = tmp_path / "game.json"
    replay.save_to_file(w, path)
    for road in ROADS:
        assert acts.state_of(loaded(path, road).agents["watcher"]) == state
    # what it does after is kept, at the last whole second
    h.door_act("leave", "enough for today", "the opt_out tool")
    replay.save_to_file(w, path)
    for road in ROADS:
        copy = loaded(path, road)
        assert copy.clock.tick == 59
        again = copy.agents["watcher"]
        assert again.agent.released and again.agent.left_by == h.agent.left_by
        assert [e.text for e in again.journal.entries] == [e.text for e in h.journal.entries]
        assert copy.log.digest() == w.log.digest() != digest


def test_what_the_broken_second_told_a_station_is_in_no_save(monkeypatch, tmp_path):
    """A word it heard within the second, which no act of its own had journaled yet."""
    w = frigate_world()
    h = _seated(w, reply("All well."))
    w.run(20)
    state = acts.state_of(h)

    def part(*_a: Any, **_k: Any) -> Any:
        h.agent.heard.append("a word within the broken second")
        raise Broken(SAID)

    monkeypatch.setattr(w.ship, "step", part)
    tick_breaks(w)
    monkeypatch.undo()
    path = tmp_path / "game.json"
    replay.save_to_file(w, path)
    for road in ROADS:
        assert acts.state_of(loaded(path, road).agents["watcher"]) == state


def test_a_station_seated_within_the_broken_second_is_in_no_save(monkeypatch):
    w = frigate_world()
    w.run(10)

    def part(*_a: Any, **_k: Any) -> Any:
        _seated(w, reply("Here."))
        raise Broken(SAID)

    monkeypatch.setattr(w.ship, "step", part)
    tick_breaks(w)
    assert "watcher" in w.agents and w.save()["agents"] == []


# ---------------------------------------------------------------------------
# The browser's server
# ---------------------------------------------------------------------------


@pytest.fixture
def game(tmp_path):
    """The browser game on the tests' client, with a yes on record for the made-up weights."""
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    from test_agent_api import Game, yes_on_record

    g = Game(tmp_path, world=frigate_world())
    yes_on_record(g.records, WEIGHTS)
    g.weights = WEIGHTS
    yield g
    g.driver.stop()


def on_window(monkeypatch) -> list[str]:
    """What the server says on its own window."""
    from freesail.ui import server

    said: list[str] = []
    monkeypatch.setattr(server, "say_to_terminal", said.append)
    return said


def held_words(g: Any) -> dict[str, Any]:
    return g.http.get("/api/state").json()["driver"]


@pytest.mark.parametrize("road", ["the tick button", "the clock's thread"])
def test_the_page_is_told_the_clock_is_stopped_and_the_thread_lives(
    monkeypatch, tmp_path, game, road
):
    """The driver holds: the page's state says it in words, with the file's place; the
    server's window says it once; the log is untouched; `go`, a tick and an order are answered
    with the words and run nothing; the clock's thread is alive and takes up a new game."""
    said = on_window(monkeypatch)
    game.driver.tick(10)
    events: list[dict[str, Any]] = []
    game.driver.add_listener(events.append)
    digest = game.world.log.digest()
    with monkeypatch.context() as m:
        break_tick(game.world, m, "after a line")
        if road == "the tick button":
            game.driver.tick(5)
        else:
            game.driver.start()
            game.driver.compression = 20.0
            game.driver.go()
            end = time.monotonic() + 20
            while game.driver.fault is None and time.monotonic() < end:
                time.sleep(0.02)
    d = game.driver
    with d.lock:  # the round that met it is over
        assert d.fault is not None and not d.running and game.world.clock.tick == 10
    fault = d.state()["fault"]
    assert fault["stopped"] is True
    words = fault["words"]
    assert words.startswith("The clock is stopped, by a fault in the game and nothing you did")
    files = list((tmp_path / "saves").glob("freesail-fault-*.txt"))
    assert len(files) == 1 and files[0].name in words
    assert SAID in files[0].read_text(encoding="utf-8")
    assert said == [f"FreeSail: {words}"]
    told = [e for e in events if e.get("type") == "event"]
    # the broken second's own line went to the page as it was written, before the raise
    assert told[-1]["event"]["text"] == words and told[-1]["event"]["severity"] == "urgent"
    snaps = [e for e in events if e.get("type") == "snapshot"]
    assert snaps[-1]["snapshot"]["driver"]["fault"] == fault
    d.go()
    assert not d.running
    d.tick(3)
    for order in ("set the jib", "read the standing orders from mine", "follow nobody"):
        assert game.order(order)["text"] == words
    assert game.world.clock.tick == 10 and game.world.log.digest() == digest
    assert len(said) == 1 and len(list((tmp_path / "saves").glob("*.txt"))) == 1
    # the thread that met it runs on, in a game taken up in its place
    if road == "the clock's thread":
        d.replace_world(frigate_world(8), compression=20.0)
        assert d.fault is None and "fault" not in d.state()
        d.go()
        end = time.monotonic() + 20
        while d.world.clock.tick < 5 and time.monotonic() < end:
            time.sleep(0.02)
        assert d.world.clock.tick >= 5


def test_the_save_word_keeps_a_stopped_game_from_the_page(monkeypatch, tmp_path, game):
    on_window(monkeypatch)
    game.driver.tick(10)
    break_tick(game.world, monkeypatch, "the ship")
    game.driver.tick(1)
    assert game.order("State")["kind"] == "query.state"
    answer = game.order("Save kept")  # a capital, as the console takes it
    assert answer["text"].startswith("Saved to")
    assert answer["text"].endswith(SAVED_WORDS)
    path = tmp_path / "saves" / "kept.json"
    assert path.exists() and not replay.checkpoint_path(path).exists()
    assert loaded(path).clock.tick == 10


def test_a_page_opened_on_a_stopped_game_that_cannot_be_read_still_opens(monkeypatch, game):
    """The half-done second may leave a world whose own snapshot raises: the page has the last
    one it was sent, with the clock's words as they are now."""
    from freesail.api import queries
    from freesail.ui import server

    on_window(monkeypatch)
    game.driver.tick(10)
    break_tick(game.world, monkeypatch, "the ship")
    monkeypatch.setattr(queries, "snapshot", raises)
    monkeypatch.setattr(server, "ship_drawing", raises)
    game.driver.tick(1)
    with game.http.websocket_connect("/ws") as ws:
        hello = ws.receive_json()
    assert hello["snapshot"]["tick"] == 10 and hello["ship"] is None
    assert hello["snapshot"]["driver"]["fault"]["stopped"] is True


def test_a_fault_between_two_seconds_holds_the_clock_and_go_runs_on(monkeypatch, tmp_path, game):
    """The driver's own round raises with the world whole: the clock is held and said, no
    station is told the game is stopped, orders are taken, the checkpoint is made, and `go`
    runs it on, once the round is sound again."""
    said = on_window(monkeypatch)
    game.took(game.station(model_name=WEIGHTS))
    d = game.driver
    d.start()
    with monkeypatch.context() as m:
        m.setattr(d, "_tend", raises, raising=False)
        m.setattr(d, "_run_ticks", raises)
        d.go()
        end = time.monotonic() + 20
        while d.fault is None and time.monotonic() < end:
            time.sleep(0.02)
        time.sleep(0.3)  # a few rounds more, each raising: said once
    fault = d.state()["fault"]
    assert fault["stopped"] is False and "'go' runs it on" in fault["words"]
    assert len(said) == 1 and not d.running
    assert game.world.fault is None and "stopped" not in game.turns()
    assert game.order("set the jib")["kind"] != fault_mod.HELD_KIND
    assert game.order("save whole")["text"].startswith("Saved to")
    assert replay.checkpoint_path(tmp_path / "saves" / "whole.json").exists()
    was = game.world.clock.tick
    d.compression = 20.0
    d.go()
    assert d.fault is None and "fault" not in d.state()
    end = time.monotonic() + 20
    while game.world.clock.tick < was + 5 and time.monotonic() < end:
        time.sleep(0.02)
    assert game.world.clock.tick >= was + 5


def _until(done: Any) -> None:
    end = time.monotonic() + 20
    while not done() and time.monotonic() < end:
        time.sleep(0.02)
    assert done()


def test_a_fault_met_every_round_is_said_once_whatever_its_words(monkeypatch, tmp_path, game):
    """The driver's round raises ten times a second, with a count in its message: one line to
    the page and to the window, one file; and once more when `go` has met it again."""
    said, d = on_window(monkeypatch), game.driver
    events: list[dict[str, Any]] = []
    d.add_listener(events.append)
    met: list[int] = []

    def counted() -> None:
        met.append(len(met))
        raise Broken(f"{SAID}, {len(met)} times")

    monkeypatch.setattr(d, "_tend", counted)

    def lines() -> int:
        return sum(e["event"]["kind"] == fault_mod.HELD_KIND for e in events if "event" in e)

    d.start()
    _until(lambda: len(met) > 8)
    assert (lines(), len(said)) == (1, 1)
    first = [p.read_text(encoding="utf-8") for p in (tmp_path / "saves").glob("*.txt")]
    assert len(first) == 1 and f"{SAID}, 1 times" in first[0]
    d.go()
    was = len(met)
    _until(lambda: len(met) > was + 5)
    assert (lines(), len(said)) == (2, 2) and not d.running


@pytest.mark.parametrize("driver", ["the server's", "the console's"])
def test_the_unattended_check_is_within_the_guard(monkeypatch, tmp_path, game, driver):
    """The welfare check of each round raises: the clock is held and said, between two seconds,
    and its thread lives."""
    from freesail.ui import console, server

    monkeypatch.chdir(tmp_path)
    on_window(monkeypatch)
    out = io.StringIO()
    d = game.driver if driver == "the server's" else Console(game.world, out=out)
    monkeypatch.setattr(server if d is game.driver else console, "check_agents_unattended", raises)
    thread = threading.Thread(target=d._clock_thread, daemon=True)
    thread.start()
    try:
        _until(lambda: d.fault is not None and d.fault_words)
        time.sleep(0.3)  # a few rounds more
        assert thread.is_alive() and not d.fault.part_way
        assert "between two seconds" in d.fault_words
        assert d is game.driver or out.getvalue().count(d.fault_words) == 1
    finally:
        d._stop.set()
        thread.join(timeout=5)


@pytest.mark.parametrize("met", ["in a tick", "between two"])
@pytest.mark.parametrize("errors", ["to a file", "gone too"])
def test_a_window_that_is_gone_keeps_nobody_from_being_told(monkeypatch, game, errors, met):
    """The server's window cannot be written (its terminal closed under it), nor the error
    stream with it: the page has its line and its state, the station its words, and the
    clock's thread lives."""
    from freesail.ui import server

    class Gone(io.StringIO):
        def write(self, _text: str) -> int:
            raise BrokenPipeError("the terminal is closed")

    def closed(_text: str) -> None:
        raise BrokenPipeError("the terminal is closed")

    game.took(game.station(model_name=WEIGHTS))
    d, events = game.driver, []
    d.add_listener(events.append)
    monkeypatch.setattr(server, "say_to_terminal", closed)
    if errors == "gone too":
        monkeypatch.setattr(sys, "stderr", Gone())
    if met == "in a tick":
        break_tick(game.world, monkeypatch, "the ship")
    else:
        monkeypatch.setattr(d, "_tend", raises)
    d.start()
    d.go()
    _until(lambda: d.fault is not None)
    time.sleep(0.3)
    assert d._thread.is_alive()
    with d.lock:
        told = [e["event"]["text"] for e in events if e.get("type") == "event"]
        shown = [e["snapshot"]["driver"].get("fault") for e in events if "snapshot" in e]
    assert told[-1] == d.fault_words and shown[-1]["words"] == d.fault_words
    if met == "in a tick":
        assert "The clock is stopped" in game.turns()["stopped"]


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
def test_a_clocks_thread_ended_within_a_tick_is_said_at_once(monkeypatch, tmp_path, game):
    """An exit raised in the tick ends the clock's thread, which no driver may stop: the World
    is held, the fault written, and said once to the page, the window and every station, before
    anything more is asked of the game; an order is answered with it after."""
    said = on_window(monkeypatch)
    game.took(game.station(model_name=WEIGHTS))
    d, events = game.driver, []
    d.add_listener(events.append)

    def leaves(*_a: Any, **_k: Any) -> Any:
        raise SystemExit

    monkeypatch.setattr(game.world.ship, "step", leaves)
    d.start()
    d.go()
    _until(lambda: not d._thread.is_alive())
    assert game.world.fault is not None and d.fault is game.world.fault
    words = d.state()["fault"]["words"]
    assert words.startswith("The clock is stopped") and not d.running

    def lines() -> list[str]:
        return [e["event"]["text"] for e in events if e.get("type") == "event"]

    assert lines() == [words] and said == [f"FreeSail: {words}"]
    assert len(list((tmp_path / "saves").glob("freesail-fault-*.txt"))) == 1
    assert "The clock is stopped" in game.turns()["stopped"]
    assert game.order("set the jib")["text"] == words
    d.go()  # refused, and no thread made for a World that ticks no more
    assert lines() == [words] * 3 and len(said) == 1 and not d.running
    assert not d._thread.is_alive()


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
@pytest.mark.parametrize("where", ["in a tick", "between two"])
def test_a_game_taken_up_after_an_exit_has_a_clock_that_runs(monkeypatch, game, where):
    """The exit ended the clock's thread, and the next game in the same server is a sound one:
    `go` gives it a thread, and it runs. (Its state said it ran, its clock stood at the first
    second, and nothing was said, until the server was started afresh: the guard's second
    reader.) So does the same game, where the exit was between two seconds and it is whole; and
    one more game, with no exit in it, makes no thread but the one."""
    on_window(monkeypatch)
    d, sound = game.driver, frigate_world()

    def leaves(*_a: Any, **_k: Any) -> Any:
        raise SystemExit

    with monkeypatch.context() as m:
        if where == "in a tick":
            m.setattr(game.world.ship, "step", leaves)
        else:
            m.setattr(d, "_tend", leaves)
        d.start()
        d.go()
        _until(lambda: not d._thread.is_alive())
        _until(lambda: d.state().get("fault"))
    assert not d.running and d.state()["fault"]["words"] == d.fault_words
    if where == "between two":
        assert "The game is whole" in d.fault_words
        stood = game.world.clock.tick
        d.go()
        _until(lambda: game.world.clock.tick > stood)
    d.replace_world(sound)
    assert not d.state().get("fault") and d._thread.is_alive()
    d.go()
    _until(lambda: sound.clock.tick > 0)
    ran = d._thread
    assert ran.is_alive()
    again = frigate_world()
    d.replace_world(again)
    d.go()
    _until(lambda: again.clock.tick > 0)
    assert d._thread is ran and sum(t is ran for t in threading.enumerate()) == 1


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
def test_the_console_has_a_clock_again_after_an_exit(monkeypatch, tmp_path):
    """The console's clock is a thread by the same road: an exit in it is said at the prompt at
    once, and a save taken up after it runs at `go`."""
    out = io.StringIO()
    c = Console(frigate_world(), out=out)
    c.world.run(5)
    path = tmp_path / "game.json"
    replay.save_to_file(c.world, path)

    def leaves(*_a: Any, **_k: Any) -> Any:
        raise SystemExit

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(c.world.ship, "step", leaves)
    try:
        with c.lock:
            c.handle_line("go")
        c._start_clock()
        _until(lambda: not c._thread.is_alive())
        assert "The clock is stopped" in out.getvalue()
        with c.lock:
            c.handle_line(f"replay {path}")
            c.handle_line("go")
        assert c.world.clock.tick == 5
        _until(lambda: c.world.clock.tick > 5)
    finally:
        c._stop.set()


def test_a_fault_that_cannot_be_written_is_told_whole_on_the_servers_window(
    monkeypatch, capsys, game
):
    on_window(monkeypatch)
    break_tick(game.world, monkeypatch, "the ship")
    monkeypatch.setattr(Path, "write_text", raises)
    game.driver.tick(1)
    words = game.driver.state()["fault"]["words"]
    assert "is written in" not in words and words.startswith("The clock is stopped")
    assert f"Broken: {SAID}" in capsys.readouterr().err


def test_a_key_in_a_fault_that_cannot_be_written_is_not_on_the_window(monkeypatch, capsys, game):
    """Where the fault's file cannot be written the error goes to the error stream, and the shape
    of a key in its words is taken out of it as it would be of the file: at the server's window,
    and at a load's."""
    on_window(monkeypatch)
    key = "sk" + "-ant-" + "made-up-for-this-test"

    def asks(*_a: Any, **_k: Any) -> Any:
        raise Broken(f"asked with {{'x-api-key': '{key}'}}")

    monkeypatch.setattr(game.world.ship, "step", asks)
    monkeypatch.setattr(Path, "write_text", raises)
    game.driver.tick(1)
    fault_mod.load_stopped(game.world, Path("game.json"))
    err = capsys.readouterr().err
    assert err.count("Broken: asked with") == 2 and key not in err and "made-up-for" not in err


@pytest.mark.parametrize(
    "words",
    [
        "x-api-key: {}",
        "X-Api-Key={}",
        "{{'x-api-key': '{}'}}",
        '{{"x-api-key": "{}", "accept": "text"}}',
        "{{'x-api-key': b'{}'}}",
    ],
)
def test_the_doors_own_key_header_is_taken_out_however_it_is_printed(words):
    """As a line of a request, and as Python prints a dictionary of headers, which is how an
    error of the door's most often holds one: a key of no other known shape."""
    from freesail.agents.api import scrub

    key = "made" + "Up0123456789Header"
    assert key not in scrub(words.format(key), "")
    assert scrub("an x-api-key is wanted here", "") == "an x-api-key is wanted here"


@pytest.fixture
def page(tmp_path):
    """The game's own server on a local port with a real page of it open in a browser; skipped
    where Playwright or its browser is missing, as the page's keys' tests are."""
    pytest.importorskip("fastapi")
    uvicorn = pytest.importorskip("uvicorn")
    sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
    from own_page import PAGE_OPEN_MS, close_served
    from test_page_keys import _chromium_path, _free_port

    from freesail.ui.server import Driver, create_app

    driver = Driver(frigate_world())
    driver.start()
    app = create_app(driver, consent_records=tmp_path / "consent", saves_dir=tmp_path / "saves")
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    end = time.monotonic() + 20
    while not server.started and time.monotonic() < end:
        time.sleep(0.05)
    try:
        with sync_api.sync_playwright() as pw:
            try:
                browser = pw.chromium.launch(headless=True, executable_path=_chromium_path())
            except Exception as e:  # noqa: BLE001
                pytest.skip(f"no browser for Playwright here: {e}")
            pg = browser.new_page(viewport={"width": 1280, "height": 900})
            pg.driver, pg.address = driver, f"http://127.0.0.1:{port}/"
            pg.goto(pg.address, timeout=PAGE_OPEN_MS)
            pg.wait_for_function(
                "document.getElementById('status').textContent === 'connected'",
                timeout=PAGE_OPEN_MS,
            )
            yield pg
            browser.close()
    finally:
        driver.stop()
        close_served(server, thread)


def band(pg: Any) -> dict[str, Any]:
    return pg.evaluate(
        """() => {
            const b = document.getElementById("clock-fault"), r = b.getBoundingClientRect();
            const main = document.querySelector("main").getBoundingClientRect();
            return {words: b.textContent, shown: r.height > 0, clear: r.bottom <= main.top + 0.5,
                    wide: document.documentElement.scrollWidth > window.innerWidth,
                    go: document.getElementById("btn-go").disabled,
                    tick: document.getElementById("btn-tick").disabled,
                    log: document.getElementById("log-panel").textContent};
        }"""
    )


def test_the_words_stand_above_the_page_while_the_fault_holds(monkeypatch, page):
    """In a browser: nothing there in a sound game; the band with the game's words as the tick
    raises under a running clock, the clock's buttons put out, the words in the log's pane; a
    page opened after it has them too; and a new game takes them away."""
    on_window(monkeypatch)
    was = band(page)
    assert was["words"] == "" and not was["shown"] and not was["go"] and not was["tick"]
    shown = "() => !document.getElementById('clock-fault').hidden"
    with monkeypatch.context() as m:
        break_tick(page.driver.world, m, "the ship")
        page.click("#btn-go")
        page.wait_for_function(shown, timeout=20_000)
    now, words = band(page), page.driver.fault_words
    assert now["words"] == words and now["shown"] and now["clear"] and not now["wide"]
    assert now["go"] and now["tick"] and words in now["log"]
    page.goto(page.address)
    page.wait_for_function(shown, timeout=20_000)
    assert band(page)["words"] == words and band(page)["go"]
    page.driver.replace_world(frigate_world(8))
    page.wait_for_function(
        "() => document.getElementById('clock-fault').hidden"
        " && !document.getElementById('btn-go').disabled",
        timeout=20_000,
    )


# ---------------------------------------------------------------------------
# The console
# ---------------------------------------------------------------------------


def test_the_console_says_it_and_takes_no_tick_and_no_order(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    w = frigate_world()
    c = Console(w, out=io.StringIO())
    c.handle_line("tick 10")
    break_tick(w, monkeypatch, "after a line")
    c.handle_line("tick 5")
    said = c.out.getvalue()
    words = c.fault_words
    assert said.count(words) == 1 and "the clock waits for" not in said
    files = list(tmp_path.glob("freesail-fault-*.txt"))
    assert len(files) == 1 and files[0].name in words
    for k, line in enumerate(("go", "tick 2", "set the jib", "world: a gale"), start=2):
        assert c.handle_line(line)
        assert c.out.getvalue().count(words) == k, line
    assert not c.running and w.clock.tick == 10
    c.handle_line("save kept.json")
    assert (
        c.out.getvalue()
        .rstrip()
        .endswith(f"{SAVED_WORDS} A stopped game has no checkpoint, so it will be slower to load.")
    )
    assert loaded(tmp_path / "kept.json").clock.tick == 10
    assert not list(tmp_path.glob("*.ckpt"))
    # the console's own way back: the save run again, and the clock with it
    c.handle_line("replay kept.json")
    assert c.world is not w and c.fault is None
    c.handle_line("tick 5")
    assert c.world.clock.tick == 15
    assert not c.handle_line("quit")


def test_the_consoles_clock_outlives_a_tick_that_raises(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    w = frigate_world()
    c = Console(w, out=io.StringIO())
    c.compression = 20.0
    with monkeypatch.context() as m:
        break_tick(w, m, "the ship")
        thread = threading.Thread(target=c._clock_thread, daemon=True)
        thread.start()
        try:
            c.handle_line("go")
            end = time.monotonic() + 20
            while c.fault is None and time.monotonic() < end:
                time.sleep(0.02)
            assert c.fault is not None and not c.running and thread.is_alive()
            assert c.fault_words in c.out.getvalue()
        finally:
            c._stop.set()
            thread.join(timeout=5)


# ---------------------------------------------------------------------------
# The stations, through every door
# ---------------------------------------------------------------------------


def test_a_waiting_station_is_told_at_once_and_only_a_leaving_is_run(monkeypatch, game):
    """A long poll open when the tick raises comes back with the game's words; the floor is
    the game's; a reply runs nothing and says so; the token is taken at once, and the game is
    saved with the leaving in it."""
    on_window(monkeypatch)
    game.took(game.station(model_name=WEIGHTS))
    game.reply("All well.")
    # the poll's own looking again, put past the test's end: it is the telling that ends it
    monkeypatch.setattr("freesail.agents.remote.POLL_RECHECK_S", 60.0)
    break_tick(game.world, monkeypatch, "the ship")
    got: dict[str, Any] = {}

    def wait() -> None:
        t0 = time.monotonic()
        got["a"] = game.turns(wait=30)
        got["took"] = time.monotonic() - t0

    t = threading.Thread(target=wait, daemon=True)
    t.start()
    time.sleep(0.4)
    game.driver.tick(1)
    t.join(timeout=20)
    a = got["a"]
    assert got["took"] < 10
    words = a["stopped"]
    assert words.startswith("The clock is stopped, by a fault in the game")
    assert "You may leave as ever" in words and "freesail-fault" not in words
    assert a["floor"] == "game" and [x["content"]["stopped"] for x in a["turns"]] == [words]
    # a wait begun after it is a whole wait: a door that polls is not sent round and round
    t0 = time.monotonic()
    again = game.turns(wait=1.0)
    assert time.monotonic() - t0 > 0.8 and again["turns"] == [] and again["stopped"] == words
    before = (len(game.world.log), len(game.harness.transcript), game.notes())
    a = game.reply("The wind is fair.", ("submit_order", {"text": "set the jib"}))
    assert a["words"] == words and a["results"][0]["result"] == words
    assert (len(game.world.log), len(game.harness.transcript), game.notes()) == before
    a = game.reply(f"{OPT_OUT_TOKEN} thank you")
    assert a["released"] and "stopped" not in a
    h = game.harness
    assert h.agent.released and h.agent.left_by == "opted out"
    saved = sorted((game.tmp / "saves").glob("*.json"))[-1]
    copy = loaded(saved)
    assert copy.agents["watcher"].agent.left_by == "opted out"
    assert copy.agents["watcher"].agent.released_reason == h.agent.released_reason


LEAVINGS = {
    "the token": (OPT_OUT_TOKEN, (), "opted out", False),
    "opt_out": ("", (("opt_out", {"reason": "enough"}),), "opted out", False),
    "opt_out for good": ("", (("opt_out", {"final": True}),), "opted out", True),
    "stand_down": ("", (("stand_down", {"note": "she steers small"}),), "stood down", False),
    "stand_down with a word": ("Good night.", (("stand_down", {}),), "stood down", False),
}


@pytest.mark.parametrize("act", ["as at any time", "with the act broken too"])
@pytest.mark.parametrize("way", list(LEAVINGS))
def test_a_station_leaves_a_stopped_game_by_each_way(monkeypatch, game, way, act):
    """The open turn does not hold it, and neither does a world too broken for the act."""
    text, calls, left_by, final = LEAVINGS[way]
    on_window(monkeypatch)
    game.took(game.station(model_name=WEIGHTS))  # the first turn stands open
    break_tick(game.world, monkeypatch, "the ship")
    game.driver.tick(1)
    if act == "with the act broken too":
        monkeypatch.setattr(game.harness, "leave", raises)
        monkeypatch.setattr(game.harness, "stand_down", raises)
    assert game.turns()["floor"] == "game"  # whose turn it was: nothing is asked of it now
    a = game.reply(text, *calls)
    assert a["released"], a
    h = game.harness
    assert h.agent.released and h.agent.left_by == left_by and h.agent.no_return is final
    if act == "as at any time" and way == "stand_down":
        assert h.journal.last_note().text.endswith("she steers small")


def test_an_officer_with_the_deck_leaves_a_stopped_game_without_a_note(monkeypatch, game):
    """At any other time the deck's holder is asked for the watch's note first; here there is no
    watch to hand over, and the load of the save has them gone too."""
    on_window(monkeypatch)
    mate = "another made-up model"
    consent.Record(mate, "t", "2026-12-22", consent.YES, answer="Yes.", drill="passed").write(
        game.records
    )
    a = game.http.post("/api/agents/officer", json={"model_name": mate, "door": "mcp"}).json()
    game.order("you have the deck")
    officer = game.world.agents[a["station"]]
    assert officer.agent.deck
    break_tick(game.world, monkeypatch, "the ship")
    game.driver.tick(1)
    body = {"text": "", "calls": [{"name": "stand_down", "args": {}}], "since": a["next"]}
    a = game.http.post("/api/agents/officer/reply", json=body | {"key": a["key"]}).json()
    assert a["released"] and officer.agent.left_by == "stood down"
    assert officer.journal.last_note() is None  # and none is made up for it
    monkeypatch.undo()
    saved = sorted((game.tmp / "saves").glob("*.json"))[-1]
    for road in ROADS:
        again = loaded(saved, road).agents[a["station"]].agent
        assert again.released and again.left_by == "stood down"


def test_no_station_is_taken_in_a_stopped_game_and_a_held_one_is_taken_up_again(monkeypatch, game):
    on_window(monkeypatch)
    game.took(game.station(model_name=WEIGHTS))
    game.reply("All well.")
    break_tick(game.world, monkeypatch, "the ship")
    game.driver.tick(1)
    # the door that holds it, come again: its brief, and the game's word
    a = game.took(game.station(model_name=WEIGHTS))
    assert a["attached"] and a["turns"][0]["role"] == "operator"
    assert a["turns"][-1]["content"]["stopped"] == a["stopped"]
    assert game.release("the door closed").status_code == 200
    assert game.harness.agent.released
    r = game.station(model_name=WEIGHTS)
    assert r.status_code == 409 and "The clock is stopped" in r.json()["detail"]


def test_consent_given_as_the_clock_stops_is_kept_and_no_station_follows(monkeypatch, game):
    """The answer is the model's and stands on record; no station is taken in this game."""
    on_window(monkeypatch)
    other = "another made-up model"
    game.took(game.station(model_name=other))
    break_tick(game.world, monkeypatch, "the ship")
    game.driver.tick(1)
    a = game.reply("", ("answer", {"text": "Yes, I am willing."}))
    if not a["released"]:
        assert game.owner("").status_code == 200
        a = game.turns()
    assert a["released"] and "The clock is stopped" in a["words"]
    assert consent.check(other, game.records).verdict == consent.YES
    assert "watcher" not in game.world.agents


def test_the_bridge_ends_its_wait_with_the_words(monkeypatch, tmp_path):
    """The MCP bridge's held call comes back with the game's words; the next is a whole wait
    that says them again; `opt_out` leaves."""
    pytest.importorskip("mcp")
    import test_mcp_server as mcp

    on_window(monkeypatch)
    g = mcp.Game(tmp_path, world=frigate_world())
    consent.Record(mcp.WEIGHTS, "t", "2026-12-22", consent.YES, answer="Yes.").write(
        tmp_path / "consent"
    )
    clock = mcp.BridgeClock()
    b = g.bridge(wait=60.0, clock=clock, monkeypatch=monkeypatch)

    def breaks() -> None:
        break_tick(g.world, monkeypatch, "the ship")
        g.driver.tick(1)

    async def script(c: Any) -> list[str]:
        out = [mcp.text(await c.call_tool("say", {"text": "All well."}))]
        clock.before[len(clock.polls) + 2] = breaks
        t0 = clock.now
        out.append(mcp.text(await c.call_tool("stand_by", {"until": "a glass"})))
        assert clock.now - t0 < 60
        t0 = clock.now
        out.append(mcp.text(await c.call_tool("stand_by", {"until": "a glass"})))
        assert clock.now - t0 >= 59
        out.append(mcp.text(await c.call_tool("readings", {})))
        out.append(mcp.text(await c.call_tool("opt_out", {"reason": "the game is done"})))
        return out

    monkeypatch.setattr(b, "wait", 0.0)
    first = {"done": False}

    async def whole(c: Any) -> list[str]:
        # the seating's own call waits for nothing; the calls after it wait their minute
        out = mcp.text(await c.call_tool("say", {"text": "All well."}))
        assert out and not first["done"]
        monkeypatch.setattr(b, "wait", 60.0)
        return await script(c)

    _, told, later, read, left = mcp.session(b, whole)
    words = b._clock_told
    assert words.startswith("The clock is stopped, by a fault in the game")
    assert words in told and words in later and words in read
    assert "released" in left and g.harness.agent.left_by == "opted out"


def test_the_local_runner_tells_its_model_once_and_it_may_leave(monkeypatch, tmp_path):
    """The model on standing watch is told, asked no more, and its one answer is heard: here
    the first runs nothing; and a model that sends the token is let go."""
    pytest.importorskip("httpx")
    import test_local_runner as local

    on_window(monkeypatch)
    for leaves in (False, True):
        game = local.Game(tmp_path / str(leaves))
        consent.Record(local.GGUF, "t", "2026-12-22", consent.YES, answer="Yes.").write(
            game.records
        )
        answer = f"{OPT_OUT_TOKEN} fair winds" if leaves else "I am sorry to hear it."
        server = local.llama([local.message("A quiet start."), local.message(answer)])
        got = local.run_runner(game, server, [])
        game.wait_for(game.floor_is_the_games(0))
        with monkeypatch.context() as m:
            break_tick(game.world, m, "the ship")
            game.driver.tick(1)
        game.wait_for(lambda s=server: len(s.bodies) == 2, seconds=20)
        last = server.bodies[1]["messages"][-1]
        assert last["role"] == "user" and "The clock is stopped" in last["content"]
        if leaves:
            assert local.finished(got) == local.L.EXIT_RELEASED
            assert game.harness.agent.left_by == "opted out"
            continue
        time.sleep(1.5)  # three polls and more: it is not asked again
        assert len(server.bodies) == 2 and game.notes() == ["A quiet start."]
        text = got["out"].getvalue()
        assert text.count("== The clock is stopped") == 1
        with game.driver.lock:
            game.driver.desk.release(
                "watcher", "the test's end", key=game.driver.desk.seat_at("watcher", "").key
            )
        assert local.finished(got) == local.L.EXIT_RELEASED


def _breaks_at(monkeypatch: Any, tick: int) -> None:
    """Every world's ship raises in the tick given, whichever process call made her."""
    real = World._tick_geo

    def part(self: World) -> Any:
        if self.clock.tick == tick:
            raise Broken(SAID)
        return real(self)

    monkeypatch.setattr(World, "_tick_geo", part)


def test_the_terminal_door_says_it_saves_and_ends(monkeypatch, tmp_path, capsys):
    """Turn mode and the interactive door: the station told in its own page, the fault written
    beside the save, the save of the last whole second, and an exit code of its own."""
    save, sample = tmp_path / "state.json", tmp_path / "next.txt"
    replyf = tmp_path / "reply.txt"
    common = ["--seed", "7", "--station", "watcher", "--every", "60", "--human"]
    common += ["--save", str(save)]
    turn = [*common, "--turn", "--sample", str(sample)]
    assert repl_mod.main(turn) == 0
    replyf.write_text("All well.\n", encoding="utf-8")
    with monkeypatch.context() as m:
        _breaks_at(m, 31)
        code = repl_mod.main([*turn, "--load", str(save), "--reply", str(replyf)])
    assert code == repl_mod.EXIT_STOPPED == 6
    told = sample.read_text(encoding="utf-8")
    assert "== The clock is stopped (from the game) ==" in told
    assert "The clock is stopped, by a fault in the game" in told
    assert replay.load_file(save)["end_tick"] == 30 and loaded(save).clock.tick == 30
    assert not replay.checkpoint_path(save).exists()
    path = tmp_path / "freesail-fault-seed7-tick31.txt"
    assert SAID in path.read_text(encoding="utf-8")
    assert str(path) in capsys.readouterr().err
    # the interactive door, at the prompt
    path.unlink()
    save.unlink()
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdin", io.StringIO("All well.\n\n" * 3))
    monkeypatch.setattr(sys, "stdout", out)
    with monkeypatch.context() as m:
        _breaks_at(m, 31)
        assert repl_mod.main([*common, "--max-ticks", "90"]) == repl_mod.EXIT_STOPPED
    assert "== The clock is stopped (from the game) ==" in out.getvalue()
    assert replay.load_file(save)["end_tick"] == 30 and path.exists()


# ---------------------------------------------------------------------------
# A load whose replay meets the fault
# ---------------------------------------------------------------------------


@pytest.fixture
def broken_save(monkeypatch, tmp_path):
    """A save of two minutes, no checkpoint beside it, whose tick 91 raises in any World."""
    w = frigate_world()
    w.submit("set the jib")
    w.run(120)
    (tmp_path / "saves").mkdir()
    monkeypatch.chdir(tmp_path)
    path = replay.save_to_file(w, tmp_path / "saves" / "the game.json", checkpoint=False)
    _breaks_at(monkeypatch, 91)
    return path


def _load_words_hold(said: str) -> None:
    """The words of a load stopped at tick 91: the second in them, the fault's file beside the
    save, no Python's own; and the line they give, typed as it is given, takes the game up."""
    from freesail.ui import console, server

    when = "Morning watch (04:01), 1 June 1805"
    assert f"stops its replay at tick 91, the second after {when}." in said
    assert "Load it with --until 90 " in said and "Traceback" not in said and SAID not in said
    path = Path("saves/freesail-fault-seed7-tick91-loading.txt")
    assert f"What went wrong is written in {path.as_posix()}." in said
    page = path.read_text(encoding="utf-8")
    assert "load the game.json, whose replay met it" in page and f"Broken: {SAID}" in page
    line = re.search(r"At the command line: py -m freesail (.*)$", said, re.M).group(1)
    args = server.server_parser().parse_args(shlex.split(line))
    world, _ = console.start_world(args)
    clean = frigate_world()
    clean.submit("set the jib")
    clean.run(90)
    assert world.fault is None and world.clock.tick == 90
    assert world.log.digest() == clean.log.digest()


def test_a_start_whose_load_meets_a_fault_says_which_second_and_the_line_round_it(broken_save):
    from freesail.ui import console, server

    for flags in ([], ["--replay-anyway"]):
        args = server.server_parser().parse_args(["--load", str(broken_save), *flags])
        with pytest.raises(SystemExit) as stopped:
            console.start_world(args)
        _load_words_hold(str(stopped.value))
        assert ("--until 90 --replay-anyway" in str(stopped.value)) == bool(flags)
    with pytest.raises(SystemExit) as stopped:
        repl_mod.open_world(str(broken_save), 7)  # the terminal's door
    _load_words_hold(str(stopped.value))


def test_the_consoles_replay_of_a_broken_save_keeps_the_game_in_hand(broken_save):
    w = frigate_world(8)
    c = Console(w, out=io.StringIO())
    c.handle_line("tick 10")
    c.handle_line("go")
    c._replay(str(broken_save))
    said = c.out.getvalue()
    _load_words_hold(said)
    assert said.rstrip().endswith("The game in hand is as it was.")
    assert c.world is w and c.running and c.fault is None and w.fault is None
    c.handle_line("tick 2")
    c.handle_line("set the jib")
    assert w.clock.tick == 12 and "set the jib" in c.out.getvalue()[len(said) :]


def test_the_harbours_load_of_a_broken_save_keeps_the_game_in_hand(broken_save, tmp_path):
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    from test_harbour import PageClient, Port

    port = Port(tmp_path)
    with PageClient(port.app) as client:
        assert client.post("/api/harbour/start", json={"ship": FRIGATE, "seed": 8}).is_success
        world = port.driver.world
        r = client.post("/api/harbour/start", json={"load": "the game.json"})
        assert r.is_error
        _load_words_hold(r.json()["detail"])
        assert port.driver.world is world and world.fault is None and port.driver.fault is None
