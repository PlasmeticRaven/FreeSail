"""The clock stopped by a fault (carried fault 205; package 135, step 9).

A tick is one second of the game worked through from the weather to the stations, and it is
whole or it is nothing: a world whose tick raised has had its wind and not its water, its ship
and not her neighbours. Before this the exception went up through the driver's clock, which
died of it without a word: the page stood, the buttons did nothing, and a save written then
had a checkpoint of the half-done second beside it, which a load took up and sailed on from.

**The World holds itself** (`stopped`, called by `World.tick`), whoever ran the tick: the
browser's clock, the console's, a terminal's, a tool's. It keeps the fault (`World.fault`, a
`Fault`), and from then on it ticks no more (`ClockStopped`) and takes no order
(`refused`). The broken second is **taken out of the record**: the clock goes back to the last
whole second, and what the broken one had written goes from the logs, the journal, the inputs,
the world orders, the stations' acts, transcripts and journals, so that a save of the stopped
game loads, and runs, as the game of the second before. A ship sunk or done with in that second,
which the game had let go of, is in the record again with all that was hers, and a station that
a boat put aboard another ship is where it was (`_put_back`; carried fault 249). What a station
does after (it may always leave) is of the last whole second too, and is kept; and so is a model's
own leaving in the broken second itself, made again as of the last whole one (`_left_again`;
carried fault 302). The world's own
state is what the broken second left, and no checkpoint is made of it
(`replay.write_checkpoint`).

One thing of the broken second does reach the disk, and is left there: **a few figures in the
save of the stopped game** (`OF_THE_BROKEN_SECOND`), written for whoever reads the file. A load
makes them again from the record; the one it takes from the file is the count of a Python order
whose own file is not there (`standing.restore_absent`), which it lists and does not run.

- **A few figures in the save of the stopped game** (`OF_THE_BROKEN_SECOND`), written for
  whoever reads the file. A load makes them again from the record; the one it takes from the
  file is the count of a Python order whose own file is not there (`standing.restore_absent`),
  which it lists and does not run.
- **A save written inside the second before it broke**, by whatever calls `replay.save_and_say`
  there: it ends at the broken second, and stays where it was written (carried fault 236).
  Nothing is promised here of how it loads. No door does so: a station's leaving asks for its
  save, and that is written when the second is over (`World.when_whole`), of the last whole one
  where it broke, and under the name it was asked by, with the leaving in it.

**The drivers say it** (`ui.server.Driver`, `ui.console.Console`, `agents.repl`): to the player
(`player_words`), to every station (`tell_stations`, `station_words`), and to whoever mends the
game, in a file beside the saves (`written`) with the second, the build and the whole of the
error. A driver whose own round raised between two seconds (a snapshot, a station's welfare
check) holds its clock by the same road with the world whole (`between`), and may run on. An
exit, which no driver may stop, ends the clock's thread: it is said by the same road first, and
a game run after it in the same server has a thread of its own.

**A load whose replay meets a fault** (`replay.ReplayStopped`) says which second, and the line
that takes the game up before it (`load_stopped`): at the start with `--load`, at the console's
`replay`, in the harbour and at the terminal's door. The game in hand is kept.
"""

from __future__ import annotations

import sys
import traceback
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from freesail import units

__all__ = [
    "ClockStopped",
    "Fault",
    "HELD_KIND",
    "OF_THE_BROKEN_SECOND",
    "between",
    "error_words",
    "fault_of",
    "load_stopped",
    "player_words",
    "refused",
    "saved_words",
    "station_words",
    "stopped",
    "tell_stations",
    "written",
]

# The kind of the line that answers an order given to a stopped game: the asker's alone and
# never the log's (`core.world.UNLOGGED_KINDS`).
HELD_KIND = "clock.stopped"

# What a save of a stopped game still holds of the broken second, by the save's own names, of
# whichever hull (`tests/test_clock_fault.py` holds the list to what a save has):
OF_THE_BROKEN_SECOND = (
    # her book as it stood when the second broke: an order's `fired` and `last_fired_tick`, and
    # the orders themselves where a book was read or put by in it
    "standing_orders",
    "agents[].last_sample_tick",  # where a station sampled in it
    "director.budget",  # where the director did: its samples and acts of the day
    # where a station was let go in it by the game (its ship struck or taken, its person killed)
    # or stood down by another, whichever door holds it: a load has it at its station again. One
    # that left by its own word has left by the record too (`_left_again`)
    "agents[].state",
    "agents[].state_words",
    "stations",  # and where a station was bound or unbound in it, as when a ship strikes
    "agents[].deck",  # where the deck passed in it, as at the change of the watch
)


@dataclass(frozen=True)
class Fault:
    """What stopped the clock. `kept` is the last whole tick, where the record ends; `tick`
    the one that failed, the same where the world is whole (`part_way` false: a driver's own
    fault between two ticks). `hulls` are the ids of the hulls there were before the broken
    tick, and `lines` what it had written in the logs, taken out of them; `asks`, whether a save
    of the stopped game loads only by a replay asked for (an older build's game); `player_in`, the
    ship the player's person was in then (the save's `player_in`), whatever a boat did with him in
    the broken second."""

    tick: int
    kept: int
    when: str  # the ship's time of the last whole tick, with its day
    error: str
    trace: str
    part_way: bool = True
    hulls: tuple[str, ...] = ()
    lines: tuple[str, ...] = ()
    asks: bool = False
    player_in: str | None = None


def error_words(fault: Fault) -> str:
    """The error whole, for a window or a file: with the shape of any key its message held taken
    out of it, as of all the doors write (`agents.api.scrub`)."""
    from freesail.agents.api import scrub

    return scrub(fault.trace, "")


class ClockStopped(RuntimeError):
    """A tick asked of a world whose clock is stopped by a fault."""


def fault_of(handle: Any) -> Fault | None:
    """The fault the game's clock is stopped by, of a World or any hull of hers; None for a
    game whose last tick was whole."""
    from freesail.world.hulls import world_of

    return getattr(world_of(handle), "__dict__", {}).get("fault")


def _when(world: Any) -> str:
    t = world.clock.ship_time
    return f"{units.time_stamp(t)}, {t.day} {t.strftime('%B')} {t.year}"


def _of(error: BaseException) -> tuple[str, str]:
    """An error in a line, and whole."""
    said = " ".join(str(error).split())
    head = f"{type(error).__name__}: {said}" if said else type(error).__name__
    return head, "".join(traceback.format_exception(type(error), error, error.__traceback__))


# ---------------------------------------------------------------------------
# The World's half
# ---------------------------------------------------------------------------


# The hulls by id; of each that has any, its stations and the player's seat in their places (the
# harness, its world, its station, its home while it visits, its journal, whether he has no post and
# where he let his station go, its state as its last act left it) and its journals by station; and
# the hull followed. A few references and no copies.
Placed = tuple[Any, ...]
Held = tuple[dict[str, Any], dict[str, tuple[list[Placed], Placed | None, dict[str, Any]]], Any]


def _placed(h: Any) -> Placed:
    marks = {k: getattr(h, k, None) for k in ("no_post", "_let_go_at")}
    return h, h.world, h.station, h._home, h.journal, marks, getattr(h, "_acts_last", None)


def held_now(world: Any) -> Held:
    """The game's hulls and where every station is, held through each second (`World.tick`)."""
    hulls = dict(world.__dict__.get("hulls") or {})
    aboard = {}
    for hid, hull in hulls.items():
        own = hull.__dict__
        agents, seat = own.get("agents"), own.get("player_seat")
        journals = own.get("agent_journals")
        if agents or seat is not None or journals:
            aboard[hid] = (
                [_placed(h) for h in agents.values()] if agents else [],
                _placed(seat) if seat is not None else None,
                dict(journals or {}),
            )
    return hulls, aboard, world.__dict__.get("followed")


def stopped(
    world: Any, error: BaseException, kept: int, held: Held, player_in: str | None = None
) -> Fault:
    """The World's tick raised: the clock stopped, and the broken second out of the record.
    `kept` is the tick the clock stood at before it, `held` what the game had then, and `player_in`
    the ship the player's person was in. The
    fault is on the World before anything else is done, so that it ticks no more whatever
    comes of the rest."""
    head, trace = _of(error)
    tick = world.clock.tick
    world.__dict__["fault"] = Fault(tick, kept, "", head, trace, hulls=tuple(held[0]))
    world.clock.tick = kept
    lines: list[str] = []
    try:
        seated = [p for stations, _seat, _books in held[1].values() for p in stations]
        named = {id(p[0]): str(p[0].station.name) for p in seated}  # as the second left them
        _put_back(world, *held)
        for hull in list((world.__dict__.get("hulls") or {}).values()):
            lines += [e.line() for e in _hull_struck(hull, kept)]
        _record_struck(world, kept)
        for h, *_where, state in seated:
            try:  # each by itself: no model's leaving is lost by the failure of another's
                _left_again(h, kept, state, named[id(h)])
            except Exception as again:  # noqa: BLE001
                trace += (
                    f"\nand the leaving of {h.model_name or 'the model'} at the {h.station.name}'s "
                    "station could not be made again. It is gone from this stopped game, and its "
                    "leaving is held to there and in every save of the game; but a save, loaded, "
                    "may show it at the station still where it did not leave for good, and its "
                    "ship's log may have other lines of the leaving than this one:"
                    f"\n{_of(again)[1]}"
                )
    except Exception as again:  # noqa: BLE001  (the first error is the one to be told)
        trace += f"\nand the second could not be taken out of the record:\n{_of(again)[1]}"
    fault = replace(
        world.__dict__["fault"],
        when=_when(world),
        trace=trace,
        lines=tuple(lines),
        asks=_asks(world),
        player_in=player_in,
    )
    world.__dict__["fault"] = fault
    return fault


def _put_back(world: Any, hulls: dict[str, Any], aboard: dict[str, Any], followed: Any) -> None:
    """The ships the broken second sank or was done with (`crews.release_done`), among the
    game's hulls again and in their places: her log, her stations' replies, a visitor's aboard
    her and her own people's elsewhere are the record's to the second before, and a save without
    them was another game's that did not always say so. Her body is as the second left it.

    And each station where it was, which a boat may have carried to another ship or home
    (`Harness.move_to`): left where the second put it, it left the game from there, and a load by
    the acts, whose record has it where it was, lost the leaving. The journals kept under each
    ship's stations with them (an officer's went into the save twice, under his ship and under
    the one he had come to), and the player's seat and the ship followed: a stopped game is shown
    as it was at the second it is kept at."""
    now = world.__dict__.get("hulls")
    if now is None:
        return
    if any(hid not in now for hid in hulls):
        made = {hid: hull for hid, hull in now.items() if hid not in hulls}
        now.clear()
        now.update({**hulls, **made})
    nothing: tuple[Any, ...] = ([], None, {})
    before = {id(placed[0]) for stations, _seat, _books in aboard.values() for placed in stations}
    for hid, hull in now.items():
        stations, seat, books = aboard.get(hid, nothing)
        agents = hull.__dict__.get("agents")
        if agents is not None:
            # one seated in the broken second stays where it is, and is in no save (`World.save`)
            new = {name: h for name, h in agents.items() if id(h) not in before}
            agents.clear()
            for placed in stations:
                agents[_there(*placed)] = placed[0]
            for name, h in new.items():
                agents.setdefault(name, h)
        journals = hull.__dict__.get("agent_journals")
        if journals is not None and hid in hulls:
            journals.clear()
            journals.update(books)
        if hid in hulls:
            _seat_put_back(hull, seat)
    if world.__dict__.get("followed") != followed:
        world.followed = followed


def _there(
    h: Any, its_world: Any, station: Any, home: Any, journal: Any, marks: Any, _state: Any
) -> str:
    h.world, h.station, h.agent.station, h._home = its_world, station, station, home
    h.journal = journal
    for name, was in marks.items():
        if getattr(h, name, None) != was:
            setattr(h, name, was)
    return str(station.name)


def _seat_put_back(hull: Any, placed: Placed | None) -> None:
    """The player's seat on this hull as it was, or none (`PlayerSeat.move_to`)."""
    from freesail.agents.seat import set_seat

    seat = placed[0] if placed is not None else None
    if placed is not None:
        _there(*placed)
    if hull.__dict__.get("player_seat") is seat:
        return
    set_seat(hull, seat)


def _asks(world: Any) -> bool:
    """Whether this build would replay the game's save only when asked, as its loader judges it:
    never so of a game no other build had a part in."""
    from freesail.core import replay

    try:
        if all(replay.same_build(b) for b in world.played_under or ()):
            return False
        return not replay.replays_unasked(world.save())
    except Exception:  # noqa: BLE001  (a world too far gone to tell: the save says it, if there is one)
        return False


def _hull_struck(hull: Any, kept: int) -> list[Any]:
    """What the broken second wrote in one hull's log, her stations' transcripts and their
    journals, taken out; the log's lines handed back."""
    own = getattr(hull, "__dict__", {})
    for h in list((own.get("agents") or {}).values()):
        # the journal it writes in, which is in no list where another has its station since
        journal = getattr(h, "journal", None)
        if journal is not None:
            journal.entries[:] = [e for e in journal.entries if e.tick <= kept]
        transcript = getattr(h, "transcript", None)
        if transcript is None:
            continue
        transcript[:] = [e for e in transcript if int(e.get("tick") or 0) <= kept]
        seqs = getattr(h, "_door_seqs", None)
        if seqs:
            # each act from outside the loop has its number beside the transcript (package 138)
            del seqs[sum(1 for e in transcript if "door" in e) :]
        # its state as it is now has been journaled as far as the record goes: what a save
        # finds changed is what the station does after this (`acts.saved`)
        if getattr(h, "_acts_last", None) is not None:
            from freesail.core import acts

            h._acts_last = acts.state_of(h)
    for journal in list((own.get("agent_journals") or {}).values()):
        journal.entries[:] = [e for e in journal.entries if e.tick <= kept]
    log = own.get("log")
    return log.strike_after(kept) if log is not None else []


def _record_struck(world: Any, kept: int) -> None:
    """What the broken second wrote in the game's one record, taken out."""
    from freesail.core import left_out

    world.journal[:] = [e for e in world.journal if int(e[0]) <= kept]
    for name in ("inputs", "world_orders", "station_acts", "his_moves"):
        entries = getattr(world, name, None)
        if entries:
            entries[:] = [e for e in entries if int(e.get("tick") or 0) <= kept]
    for journal in list((getattr(world, "person_journals", None) or {}).values()):
        journal.entries[:] = [e for e in journal.entries if e.tick <= kept]
    left_out.given_back(world)  # a ship put back has her leavings with her


# How a door makes a leaving (`Harness.door_act`): the act, its reason, whose or by which way, and
# whether it was for good.
Left = tuple[str, str, str, bool]


def _own_leavings(h: Any, kept: int, state: dict[str, Any] | None, named: str) -> list[Left]:
    """What a station's model left by in the broken second, by its own word: the token, `opt_out`,
    or its own `stand_down` with its note, which says it is the station's own (`named`, its
    station's name as the second left it: a boat may have carried it to another ship first). A
    station the game let go, or another stood down, is not among them, whatever reason was given:
    that was the second's doing, and is undone with it."""
    from freesail.agents.agent import OPTED_OUT, STOOD_DOWN

    itself = {f"the {n}: its own word" for n in (named, h.station.name)}
    out: list[Left] = []
    if h.conversation:
        return out
    for left in h.agent.leavings:
        if int(left.tick) <= kept:
            continue
        if left.how == OPTED_OUT:
            out.append(("leave", left.reason, left.by, bool(left.final)))
        elif left.how == STOOD_DOWN and left.reason in {f"stood down by {x}" for x in itself}:
            last, note = h._left_note, ""
            if last is not None and last != (state or {}).get("_left_note"):
                head, _, words = last[2].partition("): ")
                note = words if head.startswith("Handover note (standing down") else ""
            if note:
                out.append(("stand_down_note", note, "its own word", False))
            else:  # (with the deck a note is asked for; and one that was given may be lost)
                out.append(("stand_down", "its own word", f"the {h.station.name}", False))
    return out


def _left_again(h: Any, kept: int, state: dict[str, Any] | None, named: str) -> None:
    """A model's own leaving in the broken second, made again as of the last whole one (carried
    fault 302): it is the model's word and none of the second's work, and a load of the stopped
    game had the station held again, and seated unasked whoever had left for good. The station is
    as its last act before the second left it, and leaves by the road a door takes after a fault.
    Nothing is saved here: the leaving's own save, asked as it left, is written after this."""
    from freesail.agents.agent import STATIONED
    from freesail.core import acts
    from freesail.core.left_out import keep_on_the_game

    lefts = _own_leavings(h, kept, state, named)
    if not lefts:
        return
    now, saver = acts.state_of(h), h.save_fn
    before = state
    if before is None:  # a game whose stations' acts are in no record
        earlier = tuple(x for x in h.agent.leavings if int(x.tick) <= kept)
        before = {"agent.leavings": earlier}
        was = h.agent.released_tick
        if was is None or int(was) > kept:  # else it had been released already, and is so still
            before["agent.state"] = STATIONED
    h.save_fn = lambda *_: h.last_save
    try:
        acts.set_state(h, before)
        if state is not None:
            h._acts_last = state
        for act, reason, by, final in lefts:
            if act == "leave" and h.agent.released:
                act = "left_after"
            h.door_act(act, reason, by, final=final)
    except Exception:
        # not held again, whatever comes; and what it left by is kept on the game too, of the last
        # whole second, for a load whose record of the station has nothing of it
        acts.set_state(h, now)
        clock = h.world.clock
        made = [
            replace(x, tick=kept, stamp=clock.stamp()) if int(x.tick) > kept else x
            for x in h.agent.leavings
        ]
        h.agent.leavings = tuple(made)
        if h.agent.released_tick is not None:
            h.agent.released_tick = min(int(h.agent.released_tick), kept)
        keep_on_the_game(h.world, h.station.name, [x for x in made if int(x.tick) == kept])
        raise
    finally:
        h.save_fn = saver


def refused(world: Any, text: str, actor: str) -> Any:
    """The answer to an order given to a stopped game: the asker's alone, and in no record."""
    from freesail.core.events import Event, Severity

    fault = fault_of(world)
    assert fault is not None
    return Event(
        tick=world.clock.tick,
        ship_time=world.clock.ship_time,
        severity=Severity.ROUTINE,
        kind=HELD_KIND,
        text=player_words(fault),
        actor=actor,
        data={"order": text, "result": "refused"},
    )


# ---------------------------------------------------------------------------
# The drivers' half
# ---------------------------------------------------------------------------


def between(world: Any, error: BaseException) -> Fault:
    """A driver's own round raised between two ticks: the world is whole."""
    head, trace = _of(error)
    tick = world.clock.tick
    return Fault(tick, tick, _when(world), head, trace, part_way=False)


def player_words(fault: Fault, where: str = "") -> str:
    """What the player is told, at the page and at the prompt; `where` the fault is written."""
    noted = f" What went wrong is written in {where}." if where else ""
    if not fault.part_way:
        return (
            "The clock is held, by a fault in the game and nothing you did, between two "
            f"seconds at {fault.when}. The game is whole, and 'go' runs it on.{noted}"
        )
    keeps = (
        # over its older save it is refused (`replay.save_and_say`), having no checkpoint
        "'save NAME', under a new name, keeps the game as it stood before it, and the save "
        "loads only by a replay you ask for."
        if fault.asks
        else "'save NAME' keeps the game as it stood before it, and the save loads as any other."
    )
    return (
        "The clock is stopped, by a fault in the game and nothing you did: the second after "
        f"{fault.when} could not be finished, and the game cannot go on from it. That second "
        f"is out of the record, and no order is taken. {keeps}{noted}"
    )


def saved_words(world: Any) -> str:
    """What the answer to a save adds in a stopped game, after a space; "" in any other."""
    if fault_of(world) is None:
        return ""
    return (
        " It is the game as it stood at the last whole second, before the one a fault in the "
        "game stopped."
    )


def station_words(fault: Fault) -> str:
    """What each station is told, and what every reply of its but a leaving is answered."""
    return (
        "The clock is stopped, by a fault in the game and nothing you or anybody aboard did: "
        f"the second after {fault.when} could not be finished, and the game cannot go on from "
        "it. No turn will open here, nothing you send is run, and nothing is asked of you. "
        "Everything to that second is kept, your journal and your words with it. You may "
        "leave as ever, and at once: by stand_down, by opt_out, or by the token."
    )


def tell_stations(world: Any) -> None:
    """The words put before every station of the game, on every hull: a turn of the game's own
    in its conversation, which a door's open wait brings it at once (`remote.Desk.turns`)."""
    from freesail.agents.harness import harnesses_of

    fault = fault_of(world)
    if fault is None:
        return
    for _hull, h in harnesses_of(world):
        if not h.agent.released:
            h.tell_stopped(station_words(fault))


def written(world: Any, fault: Fault, folder: str | Path, loading: str = "") -> Path | None:
    """The fault in a file for whoever mends the game: the second, the build, what the second
    had written, the error whole; `loading`, the save whose replay met it, in a file of its own
    beside the play's. None where the file cannot be written (the caller says the error on its
    own window)."""
    try:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        met = "-loading" if loading else ""
        path = folder / f"freesail-fault-seed{world.seed}-tick{fault.tick}{met}.txt"
        path.write_text(_page(world, fault, loading), encoding="utf-8", newline="\n")
        return path
    except Exception:  # noqa: BLE001  (a full disk, a folder not to be written in, a world too far gone)
        return None


def _from_here(path: Path) -> str:
    """A path as the player types it: from the folder the game runs in where it lies there."""
    path = path.resolve()
    here = Path.cwd().resolve()
    return path.relative_to(here).as_posix() if path.is_relative_to(here) else str(path)


def load_stopped(world: Any, save: str | Path, anyway: bool = False) -> list[str]:
    """What a door says, a line each, of a save whose replay met a fault, `world` as far as it
    came: which second; where the fault is written, beside the save (on the error stream where
    it cannot be); and last the line that takes the game up before it (`anyway`, asked for with
    `--replay-anyway`, and to be asked for so again)."""
    fault = fault_of(world)
    assert fault is not None
    save = Path(save)
    path = written(world, fault, save.parent, loading=save.name)
    if path is None:
        print(error_words(fault), file=sys.stderr, flush=True)
    line = f'py -m freesail --load "{_from_here(save)}" --until {fault.kept}'
    return [
        f"{save.name} could not be loaded: a fault in the game, and nothing you did, stops its "
        f"replay at tick {fault.tick}, the second after {fault.when}.",
        *([f"What went wrong is written in {_from_here(path)}."] if path is not None else []),
        f"Load it with --until {fault.kept} to take the game up at the last whole second before "
        "that, and sail her another way from there. At the command line: "
        f"{line}{' --replay-anyway' if anyway else ''}",
    ]


def _page(world: Any, fault: Fault, loading: str = "") -> str:
    """The fault's file, with the shape of any key an error's message held taken out of it, as
    of all the doors write (`agents.api.scrub`)."""
    from freesail.agents.api import scrub
    from freesail.core.world import build_stamp, build_words, system_stamp

    system = system_stamp()
    second = (
        f"Tick {fault.tick} could not be finished. The last whole tick is {fault.kept}, "
        f"{fault.when}, where the game's record now ends."
        if fault.part_way
        else f"The driver failed between two ticks, at tick {fault.tick}, {fault.when}. The "
        "game is whole."
    )
    out = [
        "FreeSail: the clock stopped by a fault.",
        "Look this over before you send it on: it has the error's own words, and the names of "
        "folders on your machine.",
        "",
        second,
        f"Seed {world.seed}; {getattr(world.scenario, 'name', '') or 'no scenario'}; "
        f"{len(world.inputs)} inputs.",
        f"Build {build_words(build_stamp())}; {system['kind']}, Python {system['python']}.",
        "",
    ]
    if fault.part_way:
        out += [
            f"To meet it again: load {loading}, whose replay met it."
            if loading
            else "To meet it again: save the game, load the save, and run the clock on one tick.",
            "",
            "What the tick had written before it failed (taken out of the record):",
            *(f"  {ln}" for ln in fault.lines or ("nothing",)),
            "",
        ]
    return scrub("\n".join([*out, fault.trace.rstrip(), ""]), "")
