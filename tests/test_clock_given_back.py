"""Scene 12, the clock given back (package 139, item 6): one behaviour at every door.

The owner's six rules (18 December 2026, "Agreed entirely on your caveats") and note 11 of
21 December: "Compression to return to the set compression after a sample which brought it
to 1x closes, or all samples are closed if multiple are open, except on an urgent event on
any stationed ship."

No door touches the clock: both roads are the driver's. A station here is a harness whose
model answers late, as every door behind the desk does (`remote.RemoteModel`: the API
door, the local runner, the MCP bridge and the outside agent's door, which is the bridge
started by the harbour); the test is the door, and hands its replies in. Each test reads
the driver's rate and setting and the log's lines, never the function that chose them.
"""

from __future__ import annotations

import inspect
from typing import Any

import pytest

pytest.importorskip("fastapi")

from freesail.agents.agent import SamplingPolicy, captain, watcher  # noqa: E402
from freesail.agents.harness import Harness  # noqa: E402
from freesail.agents.remote import RemoteModel  # noqa: E402
from freesail.core.events import Severity  # noqa: E402
from freesail.ui.console import EASED_ELSEWHERE_WORDS, Console  # noqa: E402
from freesail.ui.server import Driver  # noqa: E402
from tests.test_agents import call, frigate_world, reply  # noqa: E402

DOORS = ("api", "runner", "mcp", "codex")
SIXTY = 60.0


def a_door(world: Any, door: str = "api", make=watcher, until: str = "10 minutes") -> Harness:
    """A station whose replies come late, through a door: seated, its first turn answered
    with a stand-by, so that its next sample opens when the stand-by ends."""
    st = make(SamplingPolicy.on_events(), world=world)
    h = Harness(world, st, RemoteModel(), save=lambda _w, _why: None)
    h.model_name, h.door = "a made-up model", door
    h.start()
    h.deliver(reply("", call("stand_by", until=until)))
    assert h.agent.standing_by and h.open_sample is None
    return h


def a_driver(world: Any, **kw) -> Driver:
    d = Driver(world, compression=SIXTY, **kw)
    d.running = True
    d._station_heard()  # the seating is past
    return d


def driver_lines(world: Any, prefix: str = "driver.") -> list[Any]:
    return [e for e in world.log.all() if e.kind.startswith(prefix) and e.kind != "driver.book"]


def to_the_sample(d: Driver, h: Harness) -> None:
    d._run_ticks(700)
    assert h.open_sample is not None, "the stand-by never ended"


# ---------------------------------------------------------------------------
# With the option off (the default): the pace rule, as it always was
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("door", DOORS)
def test_scene_12_by_default_the_clock_runs_at_1x_while_it_thinks_and_at_sixty_again(door):
    w = frigate_world()
    h = a_door(w, door)
    d = a_driver(w)
    assert d.pace.rate(d.compression) == SIXTY
    to_the_sample(d, h)
    assert d.pace.rate(d.compression) == 1.0, "the clock runs at 1x while its sample is open"
    assert d.compression == SIXTY, "the player's setting is untouched"
    h.deliver(reply("The glass is steady.", call("stand_by", until="10 minutes")))
    d._run_ticks(1)
    assert d.pace.rate(d.compression) == SIXTY and d.compression == SIXTY
    # and the default rule writes no line of the driver's, as before
    assert not driver_lines(w)


def test_scene_12_by_default_it_comes_back_whatever_the_station_said():
    """The lead's ruling of 21 December on rule 4: with the option off the clock comes back
    when the last sample closes, whatever the station said (the owner's note 11 names one
    exception only, an urgent event)."""
    w = frigate_world()
    h = a_door(w)
    d = a_driver(w)
    to_the_sample(d, h)
    h.deliver(
        reply("", call("answer", text="A sail to leeward, sir."), call("stand_by", until="a glass"))
    )
    d._run_ticks(1)
    assert [e for e in w.log.all() if e.kind == "agent.said"], "it spoke"
    assert d.pace.rate(d.compression) == SIXTY and d.compression == SIXTY


# ---------------------------------------------------------------------------
# With "ease on station" on: the setting brought to 1x and given back
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("door", DOORS)
def test_scene_12_with_the_option_the_setting_is_brought_to_1x_and_given_back(door):
    from freesail.api.session import ship_factory
    from freesail.core import replay

    w = frigate_world()
    h = a_door(w, door)
    d = a_driver(w, ease_on_station=True)
    to_the_sample(d, h)
    assert d.compression == 1.0, "the setting itself is at 1x for the sample"
    eased = driver_lines(w, "driver.eased")
    assert len(eased) == 1 and eased[0].text == (
        "Compression eased to 1x: the watcher is sampled; it goes back to 60x when the "
        "sample closes."
    )
    assert eased[0].severity is Severity.ROUTINE and eased[0].data["returns"] is True
    d._run_ticks(30)
    assert d.compression == 1.0 and not driver_lines(w, "driver.returned")
    h.deliver(reply("", call("stand_by", until="10 minutes")))
    d._run_ticks(1)
    assert d.compression == SIXTY, "given back when the sample closed"
    back = driver_lines(w, "driver.returned")
    assert len(back) == 1
    assert back[0].text == "Compression returned to 60x: the watcher's sample is closed."
    assert back[0].severity is Severity.ROUTINE and back[0].actor == "driver"
    assert "eased" not in d.state()
    # each slowing and each return is a driver's line a replay writes again (rule 6)
    kinds = [i["line"]["kind"] for i in w.inputs if "line" in i]
    assert kinds.count("driver.eased") == 1 and kinds.count("driver.returned") == 1
    assert replay.replay(w.save(), ship_factory).log.digest() == w.log.digest()


def test_scene_12_not_if_the_player_moved_it_meanwhile():
    w = frigate_world()
    h = a_door(w)
    d = a_driver(w, ease_on_station=True)
    to_the_sample(d, h)
    assert d.compression == 1.0
    d.set_compression(10)  # the player's own hand wins (rule 2)
    h.deliver(reply("", call("stand_by", until="10 minutes")))
    d._run_ticks(5)
    assert d.compression == 10.0
    assert not driver_lines(w, "driver.returned") and not driver_lines(w, "driver.held")


def test_scene_12_not_if_the_turn_ended_in_a_word_to_the_player():
    w = frigate_world()
    h = a_door(w)
    d = a_driver(w, ease_on_station=True)
    to_the_sample(d, h)
    h.deliver(
        reply("", call("answer", text="A sail to leeward, sir."), call("stand_by", until="a glass"))
    )
    d._run_ticks(5)
    assert d.compression == 1.0, "it holds at 1x for the player to raise (rule 4)"
    held = driver_lines(w, "driver.held")
    assert len(held) == 1 and held[0].text == (
        "Compression held at 1x (it was 60x): the watcher spoke to you while its sample "
        "was open; raise it when you will."
    )
    assert not driver_lines(w, "driver.returned")
    assert d.state()["eased"]["why"] == "station"
    d.set_compression(SIXTY)
    assert "eased" not in d.state()


def test_scene_12_a_word_to_the_player_holds_it_though_another_sample_opens_beside_it():
    """The independent reader's third finding: a station answered the player and its next
    sample opened in the same look; the word was lost under "sampled" and the setting was
    given back. It holds."""
    w = frigate_world()
    h = a_door(w)
    d = a_driver(w, ease_on_station=True)
    to_the_sample(d, h)
    # it speaks to the player and stands by for a second: its next sample opens at once
    h.deliver(
        reply(
            "", call("answer", text="A sail to leeward, sir."), call("stand_by", until="1 second")
        )
    )
    d._run_ticks(3)
    assert h.open_sample is not None
    h.deliver(reply("", call("stand_by", until="eight bells")))
    d._run_ticks(3)
    assert d.compression == 1.0 and len(driver_lines(w, "driver.held")) == 1
    assert not driver_lines(w, "driver.returned")


def test_scene_12_and_an_urgent_lines_slowing_stays():
    w = frigate_world()
    h = a_door(w)
    d = a_driver(w, ease_on_station=True)
    to_the_sample(d, h)
    w.record(Severity.URGENT, "ship.aback", "Taken aback! The sails are flat against the masts.")
    d._run_ticks(1)
    h.deliver(reply("", call("stand_by", until="eight bells")))
    d._run_ticks(5)
    assert d.compression == 1.0, "an urgent line's slowing is the player's to raise (rule 1)"
    assert not driver_lines(w, "driver.returned")
    alarm = [e for e in driver_lines(w, "driver.eased") if e.severity is Severity.NOTABLE]
    assert len(alarm) == 1 and alarm[0].text.startswith("Compression eased to 1x: Taken aback!")
    assert alarm[0].data["from"] == SIXTY
    # The urgent line fell while the call was on its way, so that stand-by ended at once and
    # the sample was open again above. Answered once more, the sample closes, and the
    # slowing still stays: nothing gives the clock back after an urgent line (the lead's
    # reader: without this the test never saw a sample close, and passed with the rule out)
    assert h.open_sample is not None
    h.deliver(reply("", call("stand_by", until="eight bells")))
    d._run_ticks(5)
    assert h.open_sample is None and h.agent.standing_by
    assert d.compression == 1.0 and not driver_lines(w, "driver.returned")


@pytest.mark.parametrize("first", ["the one the clock was eased for", "the other"])
def test_scene_12_where_several_are_sampled_together_it_goes_back_when_the_last_closes(first):
    w = frigate_world()
    second = Harness(
        w,
        captain(SamplingPolicy.on_events(), world=w),
        RemoteModel(),
        save=lambda _w, _why: None,
    )
    second.model_name, second.door = "another made-up model", "mcp"
    second.start()
    second.deliver(reply("", call("stand_by", until="eight bells")))
    h = a_door(w, until="eight bells")
    d = a_driver(w, ease_on_station=True)
    d._run_ticks(300)
    assert d.compression == SIXTY
    # a notable line wakes both (the floor): two samples open together
    w.record(Severity.NOTABLE, "weather.sky", "The sky clouds over from the westward.")
    d._run_ticks(2)
    assert h.open_sample is not None and second.open_sample is not None
    assert d.compression == 1.0
    # whichever closes first (the lead's reader: in one order alone the test closed first
    # the station the clock was not eased for, and passed with the rule out)
    eased = driver_lines(w, "driver.eased")[-1].text
    for_h = f"the {h.station.name} is sampled" in eased
    assert for_h or f"the {second.station.name} is sampled" in eased, eased
    its, other = (h, second) if for_h else (second, h)
    one, last = (its, other) if first == "the one the clock was eased for" else (other, its)
    one.deliver(reply("", call("stand_by", until="eight bells")))
    d._run_ticks(2)
    assert d.compression == 1.0, "one is still open (rule 3)"
    assert not driver_lines(w, "driver.returned")
    last.deliver(reply("", call("stand_by", until="eight bells")))
    d._run_ticks(2)
    assert d.compression == SIXTY and len(driver_lines(w, "driver.returned")) == 1


def test_a_station_that_answers_within_the_tick_holds_nothing_and_eases_nothing():
    """What a player who had the option on will now see: the scripted watcher, which
    answers within the tick, no longer moves the setting at its samples; it eases the clock
    only when it speaks to the player."""
    from tests.test_server import watched_driver

    d = watched_driver(ease_on_station=True)
    d._run_ticks(1900)  # past its sample at the glass
    assert d.compression == SIXTY and d.world.clock.tick == 1900
    assert not driver_lines(d.world, "driver.eased")


# ---------------------------------------------------------------------------
# An urgent event on any stationed ship (the owner's note 11)
# ---------------------------------------------------------------------------


def _the_brig_beside(station: bool):
    from tests.test_floor_of_waking import seat
    from tests.test_knowledge import _with_the_brig_x

    w, b, hull = _with_the_brig_x()
    if station:
        seat(hull, "eight bells")
    return w, hull


@pytest.mark.parametrize("make", [Driver, Console], ids=["browser", "console"])
def test_scene_12_an_urgent_line_on_another_stationed_ship_eases_the_clock(make):
    w, hull = _the_brig_beside(station=True)
    d = make(w, compression=SIXTY)
    d.running = True
    run = d._run_ticks if make is Driver else d._run
    run(2)
    assert d.compression == SIXTY
    hull.record(Severity.URGENT, "ship.aback", "Taken aback! The sails are flat against the masts.")
    run(2)
    assert d.compression == 1.0
    eased = [e for e in w.log.all() if e.kind == "driver.eased"]
    assert len(eased) == 1 and eased[0].text == EASED_ELSEWHERE_WORDS
    # the line tells the player nothing the player's own deck has not had: no ship, no event
    assert eased[0].text == (
        "Compression eased to 1x: an urgent event for a station aboard another ship."
    )
    assert eased[0].data == {"from": SIXTY, "to": 1.0, "why": "another ship"}
    assert eased[0].severity is Severity.ROUTINE, "it samples no station of the followed ship"
    # the slowing is the player's to raise: nothing gives it back
    run(120)
    assert d.compression == 1.0


@pytest.mark.parametrize("make", [Driver, Console], ids=["browser", "console"])
def test_a_ship_with_no_station_held_eases_nothing(make):
    w, hull = _the_brig_beside(station=False)
    d = make(w, compression=SIXTY)
    d.running = True
    run = d._run_ticks if make is Driver else d._run
    run(2)
    hull.record(Severity.URGENT, "ship.aback", "Taken aback! The sails are flat against the masts.")
    run(2)
    assert d.compression == SIXTY
    assert not [e for e in w.log.all() if e.kind == "driver.eased"]


# ---------------------------------------------------------------------------
# A station that wants the clock held says so in its stand-by (rule 5)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("make", [Driver, Console], ids=["browser", "console"])
def test_a_station_that_asks_the_clock_kept_has_it_kept_and_is_told_so(make):
    w = frigate_world()
    h = a_door(w)
    d = make(w, compression=SIXTY)
    d.running = True
    run = d._run_ticks if make is Driver else d._run
    run(700)
    assert h.open_sample is not None
    h.deliver(reply("", call("stand_by", until="a glass; the clock kept at 1x")))
    said = str(h.stood_results[-1][1][-1]["result"])
    assert "The clock is kept at 1x for you until the player raises it." in said
    run(3)
    assert d.compression == 1.0
    kept = [e for e in w.log.all() if e.kind == "driver.eased"]
    assert len(kept) == 1 and kept[0].text == (
        "Compression eased to 1x: the watcher asks the clock kept; raise it when you will."
    )
    run(60)
    assert d.compression == 1.0


# ---------------------------------------------------------------------------
# No door touches the clock
# ---------------------------------------------------------------------------


def test_no_door_sets_the_compression():
    """The first thing found (the brief's "which door goes by which road"): none does. A
    door that began to set it would make the clock's behaviour differ by door again."""
    from freesail.agents import api, codex, local, mcp_server, remote, repl

    for module in (api, codex, local, mcp_server, remote):
        source = inspect.getsource(module)
        assert "set_compression" not in source, module.__name__
        assert ".compression =" not in source, module.__name__
    # the REPL hosts a game of its own in lockstep and sets no compression either
    assert "set_compression" not in inspect.getsource(repl)
