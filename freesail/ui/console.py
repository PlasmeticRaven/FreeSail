"""The console driver: runs a world, prints the log, reads orders from stdin.

    python -m freesail.ui.console [ship] [--seed N] [--time N] [--load SAVE [--until TICK]]
                                  [--seat STATION] [--ship NAME]
                                  [--scenario FILE] [--standing-orders FILE]
                                  [--watcher fake] [--agents-port N] [--lockstep]
                                  [--consent-records DIR] [--saves DIR] [--seat officer]

`--scenario FILE` starts from a scenario file (`freesail.world.scenarios`,
`data/scenarios/gate-4c-day.yaml`): its ship, start, latitude and weather script, its
seed unless `--seed` is given, its standing orders and first orders.

Compression runs to `MAX_COMPRESSION` (1000; spec M4 §20 said 300). At `events.ROLLUP_FROM` (60)
and above the log is rolled up: notable and urgent lines and the captain's own as they
are, each hour's routine lines in one line marked `=` (`events.RollupView`, the same view
the server and a model's samples use). An urgent line while the clock runs faster than
`ALARM_SPEED` eases it to that speed and says so in the log (spec M4 open item 8).

`--agents-port N` hosts the agent API (the routes of `freesail.ui.server.agent_routes`,
spec M4 §13 as revised) on that port, in a thread on the console's own lock, so that a
model's door (the MCP bridge, the local runner) attaches to this game as it does to the
browser's. `--lockstep` holds the clock while a door has the floor.

Driver commands (not ship orders, not journaled):
    hold            pause the clock
    go              run the clock
    speed N         set compression to N game seconds per real second, up to 1000
    time N          the same as speed N
    tick N          advance N ticks, then hold
    state           print a summary of the ship and the weather
    follow SHIP     the drivers follow her hull: her readings, her log, her chart (the
                    player's ship by her name or 'the ship' to come back; in a world with
                    no ship of the player's, `follow nobody` gives the view back); out of
                    play but in a world with no ship of the player's, or with --follow
    look at WHERE   in a world with no ship of the player's (ship: none): the observer's
                    view moved to a position (49 50 N 5 30 W) or a place of the chart
    muster          muster the crew: the watch bill, station by station
    the sail room   what the sail room holds: each sail, its canvas and condition
    the booms       the spare spars aboard, by class (also `the spare spars`)
    standing orders the book of standing orders, each with its state
    read the standing orders from FILE
                    give every standing order in the file (each is journaled)
    ask the watcher QUESTION, stand down the watcher, resume the watcher,
    show the watcher's journal
                    orders to the watcher's station, when one is stationed
                    (--watcher fake stations a scripted one; spec M4 §12)
    log [N]         print the last N log entries (default 20)
    the director's log
                    the director's log, hidden until asked for (spec M7b §6; package 50):
                    every act with its reason; the director is told you asked
    two stories [N] the last N lines of the play log with the director's log inline,
                    each of its entries marked D (the replay view)
    director: brief WORDS or FILE
                    the player's brief for the director (a starter's name: quiet-passage,
                    interesting-passage, hard-cruise, chase; a file; or your words); with
                    nothing after it, the brief as it stands
    save PATH       write a save file
    replay PATH     rebuild a world from a save and continue from it; a save of another
                    build that holds a station's transcript is refused in words unless
                    `replay PATH --replay-anyway` (package 37d)
    help            this text
    quit            leave

Anything else is submitted to the ship as an order.
"""

from __future__ import annotations

import argparse
import contextlib
import queue
import re
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from freesail import units
from freesail.agents.seat import seat_player
from freesail.agents.tools import glass_from_below
from freesail.api import queries
from freesail.core import fault as fault_mod
from freesail.core import replay as replay_mod
from freesail.core.events import Event, RollupView, Severity, Shown, for_the_record
from freesail.core.world import UNLOGGED_KINDS, Scenario, World
from freesail.settings import CREWED_STATIONED
from freesail.ship.stub import OrderError
from freesail.world import knowledge

HELP = __doc__.split("Driver commands")[1] if __doc__ else ""

READ_STANDING_ORDERS = ("read the standing orders from", "load the standing orders from")

# The fastest the clock runs, game seconds a real second (spec M4 §20 said 300, "a day in
# under five minutes"; the lead, 2026-10-17, on the owner's machine ticking the frigate
# alone at eleven hundred a second: 1000, a day in a minute and a half, the drivers easing
# to what the tick gives when crewed ships are beside and to 1x while a model's sample is
# open).
MAX_COMPRESSION = 1000.0
# The slowest, so that `speed 0` still moves.
MIN_COMPRESSION = 0.1
# Auto-slow on alarm (spec M4 open item 8, the owner's ruling (b)): an urgent line while the
# clock runs faster than this eases it to this, and the log says so; the player speeds up
# again when ready. One, not ten (judgement, named in docs/dev/TuningNotes.md, M4c): an
# urgent line is a sail blown out, a spar carried away, a line parted, and the next one often
# follows within seconds of ship's time (package 29's first run of the gate's day: two
# topgallants blew out and the fore topgallant yard carried away eleven seconds later), so
# the player needs the ship's own pace to see it and answer; at ten that is one real second.
ALARM_SPEED = 1.0

# The words for the driver's speed, the console's `time` and the owner's `speed`.
SPEED_WORDS = ("speed", "time")


def _is_number(word: str) -> bool:
    try:
        float(word)
    except ValueError:
        return False
    return True


def clamp_compression(value: float) -> float:
    """A compression the drivers run at: between MIN_COMPRESSION and MAX_COMPRESSION."""
    return min(MAX_COMPRESSION, max(MIN_COMPRESSION, float(value)))


def eased_words(e: Event) -> str:
    """The log's line for auto-slow: 'Compression eased to 1x: <the urgent line's words>'."""
    return f"Compression eased to {ALARM_SPEED:g}x: {e.text}"


def read_standing_orders_path(line: str) -> str | None:
    """The file named by `read the standing orders from <file>`, or None."""
    lower = " ".join(line.lower().split())
    for head in READ_STANDING_ORDERS:
        if lower.startswith(head + " "):
            return " ".join(line.split())[len(head) + 1 :].strip().strip("\"'")
        if lower == head:
            return ""
    return None


def read_standing_orders(world: World, path: str) -> int:
    """Give every standing order in a file to the world (spec M4 §3, §6). Each line is
    submitted as the captain's order, so each is journaled and replays; the log says what
    became of it. Returns how many were taken, and not those refused (a visitor's, all of them:
    nudge 524). Shared by the console and the server."""
    from freesail.standing.book import fit_to_rig, read_orders_file

    if not path:
        raise OSError(2, "Say which file", path)
    lines = read_orders_file(path)
    ship = getattr(world, "ship", None)
    if ship is not None:
        # one book for any rig, fitted to hers as it is read (package 115 D3): a clause for
        # sails she carries none of is left out, and the log says so in her own words
        lines, fitted = fit_to_rig(ship, lines)
        if fitted:
            world.record_driver(Severity.ROUTINE, "book.fitted", fitted, {"file": str(path)})
    return sum(world.submit(text).kind != "order.rejected" for text in lines)


# The starter book (package 33c, decision 30): a choice, never a requirement for
# beginning; the opening words of the console and the browser say how to load it.
STARTER_BOOK = "data/standing_orders/starter.orders"


def book_words(world: World) -> str:
    """The opening words about the book of standing orders (package 33c, decision 30):
    how to load the starter book or begin with none, or what the book holds."""
    n = len(world.standing.book)
    if n == 0:
        return (
            "The book of standing orders is empty. Begin with none, give your own, or load "
            f"the starter book: read the standing orders from {STARTER_BOOK} (the primer's "
            "chapter 11, 'The starting book', gives each routine with its reason)."
        )
    held = "one standing order" if n == 1 else f"{n} standing orders"
    return f"The book holds {held}; 'standing orders' lists them."


def agent_save_path(world: World) -> str:
    """Where an agent's harness saves the game on an opt-out or a stand-down (spec M4
    §11): the same name the server offers a download under, in the working directory, or the next
    free one where another game's save has it."""
    return str(replay_mod.own_save_path(world, ""))


def station_watcher(world: World, kind: str, out=None) -> Any:
    """`--watcher fake`: station the scripted watcher (spec M4 §12, §15) with the
    built-in narration script, sampled every glass and on notable events, saving through
    the console's own save path. The two real doors are package 28's. Returns the
    harness. A loaded game that already has a watcher keeps it and gives it the live
    model in place of the recorded replies."""
    from freesail.agents import fake as fake_mod
    from freesail.agents.agent import SESSION_PLAY, watcher
    from freesail.agents.harness import Harness

    if kind != "fake":
        raise SystemExit(
            f"--watcher takes 'fake' in this build (the doors are package 28's), not '{kind}'."
        )
    model = fake_mod.narrator()

    def save(w: World, reason: str) -> str:
        path = agent_save_path(w)

        def told(whole: World, alone: str) -> None:
            if out is not None:
                # the digest, so a replay of the file can be checked against it (`replay`)
                said = f"Saved to {path} ({reason}); the log's digest is "
                said += f"{whole.log.digest()[:16]}. {alone}"
                print(said.strip(), file=out, flush=True)

        return str(replay_mod.save_to_file(w, path, then=told))

    existing = world.agents.get("watcher")
    if existing is not None:
        existing.model = model
        existing.save_fn = save
        return existing
    h = Harness(world, watcher(), model, session_kind=SESSION_PLAY, save=save)
    h.start()
    return h


# The live world order at the prompt (package 43; spec M6 §23): `world: <order>`, the owner's
# order to the world through the channel of spec M5 §26, which the captain's grammar refuses
# without the prefix (the game's promise that the captain plays the ship and not the world:
# the prefix is the owner's word, at the console and in the browser alike). Its source in
# the journal, for the record, the save and the replay.
LIVE_WORLD_ORDER_PREFIX = "world:"
LIVE_WORLD_ORDER_SOURCE = knowledge.OWNER_SOURCE  # one spelling (package 98, addition (d))


def live_world_order(line: str) -> str | None:
    """The order after `world:` at the prompt, or None for any other line."""
    text = " ".join(str(line).split())
    if not text.lower().startswith(LIVE_WORLD_ORDER_PREFIX):
        return None
    rest = text[len(LIVE_WORLD_ORDER_PREFIX) :].strip()
    return rest or None


# The director's log asked for by name (spec M7b §6; package 50), at the console and in the
# browser's order box alike; and the brief given at the prompt (§4).
DIRECTORS_LOG_WORDS = ("the director's log", "the directors log", "director's log", "directors log")
DIRECTOR_BRIEF_PREFIX = "director:"


def directors_log_asked(line: str) -> bool:
    return " ".join(str(line).lower().split()).rstrip(".?!") in DIRECTORS_LOG_WORDS


_BRIEF_OR_BUDGET = re.compile(r"^(?:brief|budget)\b", re.I)


def director_word(line: str) -> str | None:
    """The player's word to the director, apart from the game (package 67; the cold
    review's R-21 and R-24): the words after `director:` that are not the brief's (`brief
    ...`, `budget ...`, or nothing), or None for any other line."""
    text = " ".join(str(line).split())
    if not text.lower().startswith(DIRECTOR_BRIEF_PREFIX):
        return None
    rest = text[len(DIRECTOR_BRIEF_PREFIX) :].strip()
    if not rest or _BRIEF_OR_BUDGET.match(rest):
        return None
    return rest


def director_brief_words(line: str) -> str | None:
    """The words after `director: brief` (or `director: budget ...`, or `director:` alone),
    or None for any other line, the player's word to the director among them
    (`director_word`); "" for the brief asked for as it stands."""
    text = " ".join(str(line).split())
    if not text.lower().startswith(DIRECTOR_BRIEF_PREFIX) or director_word(text) is not None:
        return None
    rest = text[len(DIRECTOR_BRIEF_PREFIX) :].strip()
    if rest.lower().startswith("brief"):
        rest = rest[len("brief") :].strip(" :,")
    return rest


def give_director_word(world: World, words: str, by: str = "the player") -> list[str]:
    """`director: <words>`: the player's word to the director, apart from the game (its log
    and its next sample, never the play log), and the words for the player."""
    from freesail.agents import director as director_mod

    try:
        return [director_mod.player_word(world, words, by=by)]
    except ValueError as e:
        return [str(e)]


def give_director_brief(world: World, words: str, source: str) -> list[str]:
    """`director: brief <words>`: the brief set (an input), its words for the one who gave
    it; `director: brief` alone, the brief as it stands."""
    from freesail.agents import director as director_mod

    if not words:
        brief = director_mod.brief_of(world)
        if brief is None:
            return [
                "No brief is given yet. Say 'director: brief <words>', or a starter's name: "
                + ", ".join(director_mod.starter_briefs())
                + "."
            ]
        return brief.body().splitlines()
    if words.lower().startswith("budget"):
        # `director: budget <n> samples, <m> acts` (package 68, R-61): the budget in play
        try:
            brief = director_mod.set_budget(world, words[len("budget") :], source=source)
        except ValueError as e:
            return [f"The budget was not taken: {e}"]
        return [
            f"The director's budget is set ({brief.source}): {brief.samples_a_day} samples "
            f"and {brief.acts_a_day} acts a day; the brief is otherwise as it was.",
            director_mod.budget_words(world),
        ]
    try:
        brief = director_mod.brief_in_words(world, words, source=source)
    except (ValueError, OSError) as e:
        return [f"The brief was not taken: {e}"]
    return [
        f"The director's brief is given ({brief.source}): {brief.name}.",
        *brief.body().splitlines(),
    ]


def check_agents_unattended(world: World) -> None:
    """The driver's half of the unattended bound (spec M4 §11): ten real minutes of a
    pause with no answer stands the agent down. Called from the drivers' clock loops."""
    from freesail.agents.harness import all_agents

    for _name, agent, _w in all_agents(world):
        agent.check_unattended()


# The pace rule (spec M6 §12; decision 39, ruling 2; package 41). The owner's testing
# setting, built as the default: the clock slows to 1x while any model's sample is open,
# whoever holds it, at whatever station, and returns to the set compression when every
# open sample has been answered or has stood by. Not lockstep: the ship sails on at her
# own second while the model thinks, and a slow answer lands late; `--lockstep` holds
# the clock for a door with the floor and stays the separate option; `--free-running`
# runs at the set compression with no slowing, the flag for the solo player who wants a
# model to think while he sails at sixty times. The rule is the driver's: it moves no
# tick of the world, only how many of them a real second brings.
PACE_RULE, PACE_LOCKSTEP, PACE_FREE = "pace", "lockstep", "free"

# The log says once when the clock has been held at 1x for a station this long, in real
# seconds, so that a slow door is seen and not suffered (judgement: the MCP bridge holds
# a call open 200 s by default under the Desktop client's four-minute cut, and a reply
# through it in gate 5c's games came within a minute as a rule; two minutes of the ship
# at her own second is when the player at sixty times notices his evening has stopped,
# and is still under the bridge's own wait, so the line comes before the door's).
PACE_HELD_SAID_S = 120.0


class Pace:
    """A driver's pace: which rule it runs under, the samples it holds the clock for and
    since when on the driver's own clock, and the line said once for a long hold."""

    def __init__(self, world: World, rule: str = PACE_RULE):
        self.world = world
        self.rule = rule
        world.pace_rule = rule  # type: ignore[attr-defined]
        self.since: dict[str, float] = {}
        self.said: set[str] = set()

    def open(self) -> list[dict[str, Any]]:
        from freesail.agents.harness import open_samples

        return open_samples(self.world)

    def rate(self, compression: float, now: float | None = None) -> float:
        """The compression the clock runs at now: 1x while a sample is open under the
        pace rule, the set compression otherwise. Keeps the hold's start per station
        and says the long hold once (`PACE_HELD_SAID_S`)."""
        if self.rule != PACE_RULE:
            self.since.clear()
            self.said.clear()
            return compression
        from freesail.agents.harness import station_said

        now = time.monotonic() if now is None else now
        held = self.open()
        names = {o["station"] for o in held}
        for o in held:
            self.since.setdefault(o["station"], now)
        for name in list(self.since):
            if name not in names:
                del self.since[name]
                self.said.discard(name)
        for o in held:
            name = o["station"]
            for_s = now - self.since[name]
            if for_s >= PACE_HELD_SAID_S and name not in self.said:
                self.said.add(name)
                self.world.record_driver(
                    "routine",
                    "driver.pace",
                    f"The clock has been held at 1x for the {station_said(self.world, o)} for "
                    f"{int(for_s)} real "
                    f"seconds; its sample has been open since {o['since']} ({o['reason']}).",
                    data={"station": name, "for_s": int(for_s), "since": o["since"]}
                    | ({"vessel": o["vessel"]} if o.get("vessel") else {}),
                )
        return 1.0 if names else compression

    def state(self, compression: float, now: float | None = None) -> dict[str, Any]:
        """For the snapshot and `state`: the rule, the set compression, the rate now, and
        each open sample with since when and for how many real seconds."""
        now = time.monotonic() if now is None else now
        held = self.open() if self.rule == PACE_RULE else []
        return {
            "rule": self.rule,
            "compression": compression,
            "rate": 1.0 if held else compression,
            "held": bool(held),
            "open": [dict(o, for_s=int(now - self.since.get(o["station"], now))) for o in held],
        }

    def words(self, compression: float) -> str:
        """One line for the owner: 'The clock runs at 60x; held at 1x while the captain's
        sample is open (since 04:10, the glass).'"""
        from freesail.agents.harness import station_said

        d = self.state(compression)
        if d["rule"] == PACE_LOCKSTEP:
            return (
                f"The clock runs at {compression:g}x, in lockstep (it waits for a door with "
                "the floor)."
            )
        if d["rule"] == PACE_FREE:
            return f"The clock runs free at {compression:g}x: no model's sample slows it."
        if not d["open"]:
            return f"The clock runs at {compression:g}x; no sample is open."
        held = "; ".join(
            f"the {station_said(self.world, o)}'s since {o['since']} "
            f"({o['reason']}, {o['for_s']} s)"
            for o in d["open"]
        )
        return f"The clock is held at 1x (set {compression:g}x) while a sample is open: {held}."


def pace_rule_of(args: Any) -> str:
    """The pace rule a driver's flags ask for: `--lockstep`, `--free-running`, else the
    pace rule (the default)."""
    if getattr(args, "lockstep", False):
        return PACE_LOCKSTEP
    if getattr(args, "free_running", False):
        return PACE_FREE
    return PACE_RULE


FREE_RUNNING_HELP = (
    "run at the set compression with no slowing while a model's sample is open (the solo "
    "player's flag; the default is the pace rule of spec M6 §12, 1x while a sample is open)"
)


def restore_python_rules(world: World, data: dict) -> None:
    """A save's standing orders written in Python (spec M4 §4) have no journal line to
    replay them by; list them in the loaded book, belayed, with the sentence."""
    from freesail.standing import restore_absent

    restore_absent(world, data.get("standing_orders", []))


# What a driver still takes while a fault in the game has its clock stopped (`core.fault`):
# its own words that move nothing in the world. Every other line is answered with the fault's.
STOPPED_TAKES = frozenset(
    {"quit", "exit", "help", "hold", "state", "log", "save", "replay", *SPEED_WORDS}
)


class FaultKeeper:
    """What a driver does when its clock meets a fault (carried fault 205; `core.fault`), the
    browser's (`ui.server.Driver`) and the console's alike: the clock held, the fault written
    beside the saves and said on the driver's own window, the player told, every station told.
    The driver gives its `world`, `running`, the folder (`_fault_folder`), its way of saying
    a path (`_fault_place`), of telling the player (`_say_fault`) and its window
    (`_say_on_window`)."""

    world: World
    running: bool
    lock: Any
    # what holds the clock now, and the words of it; None while nothing does
    fault: fault_mod.Fault | None = None
    fault_words: str = ""
    # the clock's thread, where the driver has one, and whether an exit has ended it
    _stop: threading.Event
    _thread: threading.Thread | None = None
    _thread_ended: bool = False

    def _fault_folder(self) -> Path:
        raise NotImplementedError

    def _fault_place(self, path: Path) -> str:
        return str(path)

    def _say_fault(self) -> None:
        raise NotImplementedError

    def _say_on_window(self, text: str) -> None:
        raise NotImplementedError

    def _tick_owed(self, owed: float, period: float) -> float:
        raise NotImplementedError

    def _clock_thread(self) -> None:
        period = 0.1
        owed = 0.0
        try:
            while not self._stop.is_set():
                owed = self._round(owed, period)
                time.sleep(period)
        except BaseException as e:
            # an exit, which no driver may stop: said now, for no round comes after it to say it
            with self.lock:
                self._thread_ended = True
                self._held_by(e)
            raise

    def _start_clock(self) -> None:
        self._thread_ended = False
        self._thread = threading.Thread(target=self._clock_thread, daemon=True)
        self._thread.start()

    def _clock_again(self) -> None:
        """A thread for the clock where an exit ended the one it had, in this game or in one
        before it. Without it the next game stood at its first second, running by its state, and
        nobody was told."""
        if self._thread_ended:
            self._start_clock()

    def _round(self, owed: float, period: float) -> float:
        """One round of the clock, which nothing that raises in it ends: before the guard the
        clock's thread died of the first error, and the game stood without a word."""
        try:
            return self._tick_owed(owed, period)
        except Exception as e:  # noqa: BLE001
            with self.lock:
                self._held_by(e)
            return 0.0

    def _held_by(self, error: BaseException) -> None:
        """The clock's round raised: a tick, which left the world part-way (the World keeps
        that fault, and never ticks again), or the driver's own part of the round between two
        ticks, which left it whole. While one fault holds the clock nothing more of the
        driver's own is said, whatever its words: a round raises ten times a second, and `go`
        has the next one said anew."""
        self.running = False
        fault = self.world.fault or self.fault or fault_mod.between(self.world, error)
        if fault is self.fault:
            return
        path = fault_mod.written(self.world, fault, self._fault_folder())
        self.fault_words = fault_mod.player_words(
            fault, self._fault_place(path) if path is not None else ""
        )
        self.fault = fault  # last, so that whoever sees it has its words

        def tell_window() -> None:
            self._say_on_window(f"FreeSail: {self.fault_words}")
            if path is None:
                # nowhere else to keep it
                print(fault_mod.error_words(fault), file=sys.stderr, flush=True)

        # each told whatever the broken second, or a window that is gone, makes of telling
        # another; the window last, which the game's people do not read
        for say in (self._tell_stations, self._say_fault, tell_window):
            try:
                say()
            except Exception as e:  # noqa: BLE001
                with contextlib.suppress(Exception):  # the error stream may be gone as well
                    print(f"FreeSail: the fault could not be said ({e}).", file=sys.stderr)

    def _held_now(self) -> bool:
        """Whether the World is found stopped by a fault nobody has been told of (an exit in a
        tick that was not the clock's own): held and said now."""
        if not self._stopped() or self.fault is self.world.fault:
            return False
        self._held_by(fault_mod.ClockStopped())
        return True

    def _tell_stations(self) -> None:
        if self._stopped():
            fault_mod.tell_stations(self.world)

    def _stopped(self) -> bool:
        """Whether a tick left the world part-way: nothing runs and no order is taken."""
        return self.world.fault is not None

    def _let_go_of_fault(self) -> None:
        """The clock run again, or another game taken up: a fault between two ticks is past."""
        if not self._stopped():
            self.fault, self.fault_words = None, ""


class Console(FaultKeeper):
    def __init__(
        self,
        world: World,
        compression: float = 1.0,
        out=None,
        lockstep: bool = False,
        replay_anyway: bool = False,
        free_running: bool = False,
        follow: bool = False,
    ):
        self.world = world
        self.replay_anyway = replay_anyway  # `--replay-anyway` given at the start
        self.follow_on = bool(follow)  # `--follow`: the drivers' follow for a trial (nudge 287)
        self.compression = clamp_compression(compression)
        self.world.compression = self.compression
        self.lockstep = lockstep
        # the pace rule (package 41): 1x while a sample is open, unless in lockstep or
        # free-running
        self.pace = Pace(
            world, PACE_LOCKSTEP if lockstep else PACE_FREE if free_running else PACE_RULE
        )
        self.desk: Any = None  # the agent API's stations, with --agents-port
        self.painter: Any = None  # the pictures' painter, with --agents-port (package 135)
        self.running = False
        # resolved when a console is made, not when the module is imported: a stream
        # taken at import may be one since closed (a test's capture, say)
        self.out = out if out is not None else sys.stdout
        self._view = RollupView()  # the roll-up (spec M4 §20)
        self._alarm: Event | None = None  # an urgent line seen while running fast
        self.lock = threading.RLock()  # the clock thread and the prompt share the world
        self._stop = threading.Event()
        self._attach()

    # -- log printing --------------------------------------------------------

    def _attach(self) -> None:
        self._log = self.world.log
        self._log.subscribe(self._on_event)
        self.world.compression = self.compression
        # the player's own needs (package 54): told to him at the prompt, never logged
        needs = getattr(self.world, "needs", None)
        if needs is not None:
            needs.listen(self._on_need)
        # the channel between the player and the director (package 67): the director's
        # answer printed as a line of the driver's, never the play log's
        from freesail.agents import director as director_mod

        director_mod.listen(self.world, self._on_channel)

    def _follow_log(self, before: int | None = None) -> None:
        """The log the console prints is the followed hull's (package 84, step 10; 82's
        §11): `follow`, `go to the boat` and `come alongside` move it, and the listener
        moves with it, else the player's orders, refusals and answers go unseen (the
        owner's finding of 2026-10-31: a visit by boat and a `follow` printed nothing).
        Moved by the game in a tick, what the other log said in it is printed as well, as
        the page shows it (`server.GameDriver._follow_log`)."""
        log = self.world.log
        if log is not self._log:
            self._log.unsubscribe(self._on_event)
            log.subscribe(self._on_event)
            self._log = log
            for e in log.since(before) if before is not None else ():
                self._on_event(e)

    def _detach(self) -> None:
        self._log.unsubscribe(self._on_event)
        needs = getattr(self.world, "needs", None)
        if needs is not None:
            needs.unlisten(self._on_need)
        from freesail.agents import director as director_mod

        director_mod.unlisten(self.world, self._on_channel)

    def _on_channel(self, line: dict[str, Any]) -> None:
        """The director's answer to the player, apart from the game (package 67): printed
        at the prompt as the driver's line, kept in the director's log, never the play
        log. The player's own word is not printed back."""
        if line.get("from") == "the director":
            self._print(
                f"  {line.get('stamp', '')}  The director, apart from the game: {line['text']}"
            )

    def _on_need(self, e: Event) -> None:
        """A line of the player's own needs (package 54): printed as a line of the log
        is, and kept nowhere."""
        self._print(e.line())

    def _on_event(self, e: Event) -> None:
        if (
            e.severity is Severity.URGENT
            and self.running
            and self.compression > ALARM_SPEED
            and self._alarm is None
        ):
            self._alarm = e  # eased once the tick is over (`_run`)
        if for_the_record(e) and not knowledge.owners_world_order(e):
            # decision 46 and the director's lines (spec M7b §6; package 50): the play log
            # at the console carries a world order's effects, never the order, nor the
            # director's coming and going; 'the director's log' reads them; the owner's own
            # world order is his line, shown him (package 98, addition (d))
            return
        e = knowledge.as_the_owner_sees(e)
        if not self.hears(e):
            return  # the player reads by his place as a model does (decision 59)
        for x in self._view.feed(e, self.compression):
            self._show(x)

    def hears(self, e: Event) -> bool:
        """Whether a line of the log reaches the player's person where he is (package 65,
        step 4; decision 59: the play log is his person's, what reaches him where he is;
        decision 62: one person, the seat's or his ship's captain, the prompt following his
        body into the boat and aboard another ship). Everything under `knowledge: all`, at
        the director's seat, in an observed world, and under `follow` of a hull he holds no
        person in, which is the owner's eye (`world.knowledge.players_senses`)."""
        world = self.world
        return knowledge.hears(
            world, knowledge.players_senses(world), e, knowledge.players_station(world)
        )

    def _show(self, x: Shown) -> None:
        self._print(x.line())

    def set_compression(self, value: float) -> None:
        """`speed N` (or `time N`): the roll-up lets go of an hour it holds when the speed
        comes down below its threshold, so nothing held is left unsaid."""
        self.compression = clamp_compression(value)
        self.world.compression = self.compression
        if self._view.holding and not _rolls_up(self.compression):
            for x in self._view.flush():
                self._show(x)

    def _ease(self) -> None:
        """Auto-slow (spec M4 open item 8): the compression eased to ALARM_SPEED, and the
        log says so, as a driver's line a replay writes again (`World.record_driver`)."""
        e, self._alarm = self._alarm, None
        if e is None or self.compression <= ALARM_SPEED:
            return
        was = self.compression
        self.set_compression(ALARM_SPEED)
        self.world.record_driver(
            Severity.NOTABLE,
            "driver.eased",
            eased_words(e),
            data={"from": was, "to": ALARM_SPEED, "tick": e.tick, "kind": e.kind},
        )

    def _print(self, text: str) -> None:
        print(text, file=self.out, flush=True)

    # -- commands ------------------------------------------------------------

    def handle_line(self, line: str) -> bool:
        """One line at the prompt (`_handle_line`), and the log listened to moved to the
        hull the line left followed (`_follow_log`)."""
        try:
            return self._handle_line(line)
        finally:
            self._follow_log()

    def _handle_line(self, line: str) -> bool:
        """Handle one line of input. Returns False when the console should exit."""
        line = line.strip()
        if not line:
            return True
        words = line.split()
        cmd, args = words[0].lower(), words[1:]
        if self._stopped() and cmd not in STOPPED_TAKES:
            self._say_fault()  # the clock stopped by a fault: no tick, no order
            return True
        if cmd == "quit" or cmd == "exit":
            return False
        if self.desk is not None and (let_go := self.desk.owner_lets_go(line)) is not None:
            # a kept station let go by the owner, on whatever ship (package 152)
            self._print(let_go)
            return True
        if cmd == "help":
            self._print(HELP)
        elif cmd == "hold" and not args:
            # `hold` alone holds the clock; `hold water` is the boat's order and `hold your
            # fire` the guns' (decision 62: a driver's word never shadows an order of the game)
            self.running = False
            self._print("Clock held.")
        elif cmd == "go" and not args:
            # `go` alone runs the clock; `go below`, `go ashore`, `go to the gunroom` are the
            # person's own moves (package 53), orders to the ship like any other
            self._let_go_of_fault()
            self._clock_again()
            self.running = True
            self._print(f"Clock running at {self.compression:g}x.")
        elif cmd in SPEED_WORDS and (not args or _is_number(args[0])):
            try:
                wanted = float(args[0])
                self.set_compression(wanted)
                most = " (the most there is)" if wanted > MAX_COMPRESSION else ""
                self._print(f"Compression {self.compression:g}x{most}.")
            except (IndexError, ValueError):
                self._print(f"Say '{cmd} 30' for thirty game seconds per real second.")
        elif cmd == "tick" and (not args or args[0].isdigit()):
            n = int(args[0]) if args else 1
            self.running = False
            done = self._run(n)
            if self._stopped():
                pass  # said as it stopped
            elif done < n:
                self._print(
                    f"Advanced {done} ticks to {self.world.clock.stamp()}; the clock waits for "
                    f"{self.held_for()} (--lockstep)."
                )
            else:
                self._print(f"Advanced {n} ticks to {self.world.clock.stamp()}.")
        elif cmd == "follow":
            # the drivers follow a hull (package 84, step 10; 82's §11): a driver's line, out
            # of normal play but for an observed world and `--follow` (nudge 287)
            from freesail.ui.server import FOLLOW_REFUSED, follow_allowed

            if not follow_allowed(self.world, self.follow_on):
                self._print(FOLLOW_REFUSED)
                return True
            try:
                e = self.world.follow(" ".join(args))
                self._print(e.text)
            except ValueError as err:
                self._print(str(err).rstrip(".") + ".")
        elif cmd == "look" and args[:1] == ["at"] and getattr(self.world, "observed", False):
            # the observer's view moved (package 82, item 1): a driver's line, in an observed
            # world; with a ship of the player's `look at <a thing>` is the game's (package 100)
            try:
                e = self.world.look_at(" ".join(args[1:]))
                self._print(e.text)
            except ValueError as err:
                self._print(str(err).rstrip(".") + ".")
        elif cmd == "state" and not args:
            self._print(self.world.followed_line)
            for s in self.world.summary_lines():
                self._print(s)
            if self.desk is not None:
                for s in self.desk.lines():
                    self._print(s)
            else:
                for agent in self.world.agents.values():
                    self._print(f"The {agent.station.name}: {agent.agent.words()}.")
            held = self.held_for()
            if held is not None:
                self._print(f"The clock waits for {held} (--lockstep).")
            elif self.world.agents:
                self._print(self.pace.words(self.compression))
        elif self._is_muster(line):
            # a query, like `state`: printed, never journaled (spec M3 §5.1)
            for s in queries.muster_lines(self.world):
                self._print(s)
        elif " ".join(line.lower().split()) in ("the sail room", "sail room"):
            # a query too (spec 3b §6.3): what is in the sail room, never journaled
            for s in queries.sail_room_lines(self.world):
                self._print(s)
        elif " ".join(line.lower().split()) in queries.BOOMS_QUERIES:
            # and the spare spars (package 30b), in the same form
            for s in queries.booms_lines(self.world):
                self._print(s)
        elif self._is_read_standing_orders(line):
            # the driver's business, since it reads the disk (spec M4 §3): each line of
            # the file is given as an order, journaled, and printed by the log
            self._read_standing_orders(line)
        elif self._is_book_query(line):
            # the book (spec M4 §3): a query like `state`, printed, never journaled
            for s in self._book_lines(line):
                self._print(s)
        elif cmd == "log" and (not args or args[0].isdigit()):
            n = int(args[0]) if args else 20
            for e in self.world.log.tail(n):
                if (not for_the_record(e) or knowledge.owners_world_order(e)) and self.hears(e):
                    self._print(knowledge.as_the_owner_sees(e).line())
        elif directors_log_asked(line):
            # the director's log revealed on request (spec M7b §6; package 50): a driver's
            # line for the record, which the director is told of, and the lines
            from freesail.agents import director as director_mod

            for s in director_mod.reveal(self.world, "the player"):
                self._print(s)
        elif cmd == "two" and args[:1] == ["stories"]:
            from freesail.agents import director as director_mod

            n = int(args[1]) if len(args) > 1 else None
            for s in director_mod.two_stories(self.world, n):
                self._print(s)
        elif director_word(line) is not None:
            # the player's word to the director, apart from the game (package 67)
            for s in give_director_word(self.world, director_word(line) or ""):
                self._print(s)
        elif director_brief_words(line) is not None:
            for s in give_director_brief(self.world, director_brief_words(line), "the player"):
                self._print(s)
        elif cmd == "save":
            if not args:
                self._print("Say 'save somewhere.json'.")
            else:
                try:
                    p, alone = replay_mod.save_and_say(self.world, args[0])
                except OSError as e:  # said, as the page says it, and the game goes on
                    self._print(f"Could not write {args[0]}: {e.strerror or e}.")
                else:
                    kept = fault_mod.saved_words(self.world)  # a stopped game's last whole second
                    said = f"Saved to {p} at tick {self.world.clock.tick}.{kept} {alone}"
                    self._print(said.strip())
        elif cmd == "replay":
            anyway = REPLAY_ANYWAY_FLAG in args
            paths = [a for a in args if a != REPLAY_ANYWAY_FLAG]
            if not paths:
                self._print("Say 'replay somewhere.json'.")
            else:
                self._replay(paths[0], replay_anyway=anyway or self.replay_anyway)
        elif live_world_order(line) is not None:
            # the live world order (package 43; spec M6 §23; the owner's interview of
            # 2026-10-15): `world: <order>` at the prompt is the owner's order to the
            # world, through the channel, journaled at its tick with its source
            e = self.world.world_order(live_world_order(line), source=LIVE_WORLD_ORDER_SOURCE)
            if e.data.get("result") == "refused":
                self._print(e.text)
        else:
            # at the door (carried fault 127): a sail's key taken into her name or the lookout's
            # words; her id, or a name the deck has not had, refused to the asker alone where the
            # order takes a sail's name (`door_order`)
            from freesail.api import sail_keys

            seat = getattr(self.world, "player_seat", None)
            active = seat is not None and not seat.agent.released
            actor = seat.order_actor if active else "captain"
            guess = None
            if not (active and glass_from_below(self.world, seat.station.name, line)):
                line, guess = sail_keys.door_order(self.world, line, actor)
            if guess is not None and sail_keys.by_a_key(line):
                self._print(sail_keys.refused(self.world, line, guess, actor).line())
                return True
            # a guess at a sail by a name the deck has not had is the game's to answer, as it
            # answers a name of no ship (carried fault 175: `as_of_no_ship`)
            with sail_keys.as_of_no_ship(self.world, guess, actor):
                if seat is not None and not seat.agent.released:
                    # the player's seat at a station (package 40): the line is the owner's
                    # where it is his, the seat's otherwise, judged by its authority
                    e = seat.route(line)
                else:
                    e = self.world.submit(line)
            if e is not None and e.kind in UNLOGGED_KINDS:
                # an answer for the one who asked and not a line of the log (package 40b:
                # the master's slate), printed here as a station reads it in its reply
                self._print(e.line())
            elif e is not None:
                # who heard a word said, or until when a question waits (package 66): the
                # order's result, printed for the player and never a line of the log
                from freesail.world.hearing import said_tail

                tail = said_tail(self.world, e)
                if tail:
                    self._print(f"  ({tail})")
        return True

    @staticmethod
    def _is_muster(line: str) -> bool:
        """'muster', 'muster the crew' and the vocabulary's other words for it."""
        from freesail.orders.vocabulary import key, load_vocabulary

        vocab = load_vocabulary()
        return vocab.phrase_to_verb.get(key(line)) == "muster"

    @staticmethod
    def _is_read_standing_orders(line: str) -> bool:
        return read_standing_orders_path(line) is not None

    def _read_standing_orders(self, line: str) -> None:
        path = read_standing_orders_path(line) or ""
        try:
            n = read_standing_orders(self.world, path)
        except OSError as e:
            self._print(f"Could not read {path}: {e.strerror or e}.")
            return
        self._print(f"Read {n} standing order{'s' if n != 1 else ''} from {path}.")

    @staticmethod
    def _is_book_query(line: str) -> bool:
        from freesail.standing.grammar import recognises

        return recognises(line) in ("standing orders", "show standing order")

    def _book_lines(self, line: str) -> list[str]:
        from freesail.standing.grammar import parse_book_command

        try:
            command = parse_book_command(line)
            _, text, _ = self.world.standing.book.carry_out(command)
        except OrderError as e:
            return [str(e)]
        return text.split("\n")

    def _replay(self, path: str, replay_anyway: bool = False) -> None:
        data = replay_mod.load_file(path)
        # the load's rule (package 37d): another build's game with a station's transcript
        # in it is not replayed unless asked for, and the words say why
        try:
            report = replay_mod.check_replay(data, path, replay_anyway)
        except replay_mod.ReplayRefused as refused:
            for line in refused.report.words:
                self._print(line)
            return
        self._print(f"Replaying {path} to tick {data['end_tick']}...")
        from freesail.api.session import ship_factory

        try:
            world = replay_mod.replay(data, ship_factory, road=report.road)
            # where the replay parted from the play, said here as at every load (package 138)
            report.words += replay_mod.after_replay_words(data, report, world)
        except replay_mod.ReplayRefused as refused:
            for line in refused.report.words:
                self._print(line)
            self._print("The game in hand is as it was.")
            return
        except replay_mod.ReplayStopped as e:
            for line in fault_mod.load_stopped(e.world, path, replay_anyway):
                self._print(line)
            self._print("The game in hand is as it was.")
            return
        self.running = False
        self._detach()
        self._view = RollupView()
        self.world = world
        # the console's own `replay FILE` is a reading of a save to be played on too (the
        # officer's reader's should of VERDICT-69: `start_world` was not the one reading, and
        # a seat of hours read this way was spent by an hour with nobody there): no session
        # is at any station of a game just read (carried fault 580)
        from freesail.world import seats as seats_mod

        seats_mod.left_unattended(world)
        from freesail.agents import director as director_mod

        director_mod.waits_no_more(world)
        self._let_go_of_fault()
        if self.desk is not None:
            self.desk.mark(self.world)  # its default saver (package 117)
        if self.painter is not None:
            from freesail.agents import pictures

            pictures.set_painter(self.world, self.painter)  # the pictures go with it
        self._attach()
        self.pace = Pace(self.world, self.pace.rule)
        restore_python_rules(self.world, data)  # attached, so its lines are printed
        self._print(f"Replayed. Log digest {self.world.log.digest()[:16]}. Clock held.")
        for line in report.words:
            self._print(line)
        for s in self.world.summary_lines():
            self._print(s)

    # -- main loop -----------------------------------------------------------

    def loop(self, lines: queue.Queue[str]) -> None:
        """Piped or scripted input: one thread, lines from a queue, ticks between."""
        period = 0.1
        owed = 0.0
        while True:
            try:
                while True:
                    line = lines.get_nowait()
                    with self.lock:  # the agent API's thread shares the world
                        if not self.handle_line(line):
                            return
            except queue.Empty:
                pass
            owed = self._round(owed, period)
            time.sleep(period)

    def held_for(self) -> str | None:
        """In lockstep, the station whose door has the floor, which the clock waits for."""
        if not self.lockstep or self.desk is None:
            return None
        with self.lock:
            return self.desk.holding()

    def _run(self, n: int) -> int:
        """Run up to n ticks; in lockstep, stop where a door has the floor; on an alarm,
        stop and ease the compression; at a tick that raises, stop for good (`_held_by`).
        Returns how many ran."""
        for k in range(n):
            if self.held_for() is not None:
                return k
            before = int(self.world.clock.tick)
            try:
                self.world.tick()
            except Exception as e:  # noqa: BLE001  (kept, written and said)
                self._held_by(e)
                return k
            self._follow_log(before)
            if self._alarm is not None:
                self._ease()
                return k + 1
        return n

    def _tick_owed(self, owed: float, period: float) -> float:
        if self.running:
            with self.lock:
                # the pace rule (package 41): 1x while a model's sample is open
                rate = self.pace.rate(self.compression)
            owed += rate * period
            n = int(owed)
            owed -= n
            with self.lock:
                self._run(n)
        with self.lock:
            # the unattended bound on this driver's clock, running or not: ten real minutes
            # of a pause unanswered, however fast the ship's clock runs (package 31c)
            check_agents_unattended(self.world)
        return owed

    def serve_agents(
        self,
        port: int,
        host: str = "127.0.0.1",
        records_dir: str | None = None,
        saves_dir: str | None = None,
    ) -> Any:
        """Host the agent API on `port` in a thread, on this console's lock (spec M4 §13
        as revised). Returns the uvicorn server (its `should_exit` stops it)."""
        import uvicorn
        from fastapi import FastAPI

        from freesail.ui.server import agent_routes

        options: dict[str, Any] = {
            "game": f"FreeSail's console (freesail.ui.console, agents on port {port})",
            "lockstep": self.lockstep,
            "say": self._print,
        }
        if records_dir:
            options["records_dir"] = records_dir
            # the seat hook reads them (package 43); as words, which a checkpoint may hold
            self.world.consent_records_dir = str(records_dir)
        if saves_dir:
            options["saves_dir"] = saves_dir
        router = agent_routes(self.lock, lambda: self.world, **options)
        self.desk = router.desk  # type: ignore[attr-defined]
        # the pictures (package 135, step 2): the server's own painter draws a station's chart
        # and ship's view from her own ship here too, where there is no page to ask
        from freesail.agents import pictures
        from freesail.ui.painter import Painter

        self.painter = Painter()
        pictures.set_painter(self.world, self.painter)
        # with none of FastAPI's own pages (carried fault 358), as the game's server
        app = FastAPI(title="FreeSail agents", openapi_url=None)
        app.include_router(router)
        # the doors' own rule (package 115, part A): no web page seats a station here either
        from freesail.ui.guard import Guard, guard_app

        guard_app(app, Guard((host,)))
        server = uvicorn.Server(uvicorn.Config(app, host=host, port=port, log_level="warning"))
        threading.Thread(target=server.run, daemon=True).start()
        return server

    def close(self) -> None:
        """The console's own leaving: the painter's browser stopped with it (the lead's nudge
        258: `--agents-port` made a painter the console never closed)."""
        if self.painter is not None:
            self.painter.close()
            self.painter = None

    def _fault_folder(self) -> Path:
        """Beside the saves: the desk's place for them, else the working directory, where
        the console's own go (`agent_save_path`)."""
        return Path(self.desk.saves_dir) if self.desk is not None else Path()

    def _say_fault(self) -> None:
        if not self._held_now():
            self._print(self.fault_words)

    def _say_on_window(self, text: str) -> None:
        pass  # the console's window is the player's: `_say_fault` says it there

    def run_interactive(self) -> None:
        """A real terminal: the clock runs in a thread; the prompt owns the screen.

        prompt_toolkit's patch_stdout redraws the half-typed order underneath
        every log line that arrives, so nothing you are typing is swallowed.
        """
        from prompt_toolkit import PromptSession
        from prompt_toolkit.completion import Completer, Completion
        from prompt_toolkit.patch_stdout import patch_stdout

        from freesail.orders.complete import suggestions

        console = self

        class OrdersCompleter(Completer):
            """Offers whole orders the parser would accept, as the player types."""

            def get_completions(self, document, complete_event):
                text = document.text_before_cursor
                with console.lock:
                    cands = suggestions(console.world.ship, text)
                for c in cands:
                    yield Completion(c, start_position=-len(text))

        session: PromptSession[str] = PromptSession(
            completer=OrdersCompleter(), complete_while_typing=True
        )
        with patch_stdout(raw=True):
            self._start_clock()
            try:
                while True:
                    try:
                        line = session.prompt("> ")
                    except (EOFError, KeyboardInterrupt):
                        break
                    with self.lock:
                        if not self.handle_line(line):
                            break
            finally:
                self._stop.set()


def _rolls_up(compression: float) -> bool:
    from freesail.core.events import rolls_up

    return rolls_up(compression)


CREWED_STATIONED_HELP = (
    "whether a ship with a station held aboard is kept at full detail however far off "
    "('always'), or only within the range, as any ('by the cap'); the cap counts her in "
    "either (default the scenario's word, else by the cap)"
)


def lay_the_starts_crewed(world: World, args: argparse.Namespace) -> None:
    """The crewed budget a driver's start gives (the flags, the harbour's form, the settings), what
    is said of it alone, laid over the scenario's on the game in hand, new or opened from a save, as
    an input of it (`crews.set_crewed`); nothing where nothing is said."""
    from freesail.world.crews import crewed_settings_of, set_crewed

    said = {
        "cap": getattr(args, "crewed_cap", None),
        "range_nm": getattr(args, "crewed_range", None),
        "stationed": getattr(args, "crewed_stationed", None),
    }
    try:
        crewed = crewed_settings_of(said, "the start")
    except ValueError as e:
        raise SystemExit(str(e)) from None
    if crewed:
        set_crewed(world, crewed, "the start")


def start_world(args: argparse.Namespace) -> tuple[World, Any]:
    """The World a driver starts with, from its command line (shared with the server):
    `--load SAVE` takes a save up at its last tick, from its checkpoint or by a replay
    (`core.replay.load_report`, whose report is left on the World as `load_report` for
    `loaded_words`; a replay refused, or stopped by a fault in the game, stops the driver with
    the words); `--scenario FILE`
    builds the scenario's
    world (the orders it names are given by the caller, after the watcher is stationed);
    otherwise the ship, the seed, `--wind` and `--heading`. Returns the World and the
    scenario file read, if any."""
    from freesail.api.session import make_world, ship_factory

    if getattr(args, "until", None) is not None and not getattr(args, "load", None):
        raise SystemExit("--until is a tick of a save: say --load SAVE --until TICK.")
    if getattr(args, "load", None):
        # from the checkpoint beside the save when it belongs to it (package 33a: seconds
        # for a day's save), else by replaying the journal; another build's game with a
        # station's transcript in it is not replayed unless asked for (package 37d)
        try:
            world, report = replay_mod.load_report(
                args.load,
                ship_factory,
                replay_anyway=bool(getattr(args, "replay_anyway", False)),
                until_tick=getattr(args, "until", None),
            )
        except replay_mod.ReplayRefused as refused:
            raise SystemExit("\n".join(refused.report.words)) from None
        except replay_mod.ReplayStopped as e:
            anyway = bool(getattr(args, "replay_anyway", False))
            said = fault_mod.load_stopped(e.world, args.load, anyway)
            raise SystemExit("\n".join(said)) from None
        except ValueError as e:
            raise SystemExit(str(e)) from None
        except OSError as e:
            looked = Path(args.load).resolve()
            if not looked.exists():
                raise SystemExit(
                    f"No such save was found: {looked}. Say the save's file by its whole name, "
                    "its folder and its .json with it."
                ) from None
            raise SystemExit(f"The save {looked} could not be read: {e.strerror or e}.") from None
        if report.how == "replay":
            restore_python_rules(world, replay_mod.load_file(args.load))
        world.loaded_from = report.how  # type: ignore[attr-defined]
        world.load_report = report  # type: ignore[attr-defined]
        # no session is at any station of a game just read: a seat's hours stand still until
        # one takes its station again (carried fault 580)
        from freesail.world import seats as seats_mod

        seats_mod.left_unattended(world)
        # and no desk holds an order that was waiting for a station's last word when it was
        # saved: the director is told that it waits no more
        from freesail.agents import director as director_mod

        director_mod.waits_no_more(world)
        return world, None
    if getattr(args, "scenario", None):
        from freesail.world.scenarios import load_scenario, make_scenario_world

        sf = load_scenario(args.scenario)
        if args.wind:
            raise SystemExit("--wind and --scenario: the scenario's weather script is the wind.")
        if args.heading is not None:
            sf.scenario.ship_heading_deg = args.heading
        if getattr(args, "business", None):  # the server's flag (package 59), over the file's
            sf.scenario.business = args.business
        return make_scenario_world(sf, seed=args.seed, ship=args.ship), sf
    seed = args.seed if args.seed is not None else DEFAULT_SEED
    scenario = Scenario()
    if getattr(args, "business", None):
        scenario.business = args.business
    if args.wind:
        d, s = args.wind.split(",")
        scenario.wind_from_deg, scenario.wind_speed_kn = float(d), float(s)
    if args.heading is not None:
        scenario.ship_heading_deg = args.heading
    if args.ship:
        return make_world(seed, args.ship, scenario), None
    return World(seed=seed, scenario=scenario), None


# The seed without a scenario or `--seed` (the drivers' default since M0).
DEFAULT_SEED = 1805


def player_seat_for(world: World, flag: str | None, scenario_file: Any) -> str | None:
    """The station a driver seats the player at: the flag's, else the scenario file's
    (`stations: {officer: player}`, package 59), else the director's in a world with no
    ship of the player's (package 82, item 1: `ship: none` opens at the director's); None
    for the captain's prompt, which is his own and no seat."""
    seat = flag or (scenario_file.player_seat if scenario_file is not None else None)
    if not seat and getattr(world, "observed", False):
        seat = "director"
    if seat and " ".join(str(seat).lower().split()) != "captain":
        return str(seat)
    return None


# Every door that loads or replays a save takes this flag (package 37d): a save of another
# build that holds a station's transcript is replayed only when it is given.
REPLAY_ANYWAY_FLAG = "--replay-anyway"
SEAT_HELP = (
    "seat the player at a station below the captain's ('officer'): his orders are judged "
    "by that station's authority and the captain's word (package 40; spec M6 §3); or at the "
    "director's ('director'), above the game, where a bare world order is the director's "
    "through the channel's doubt and the brief's limits (package 50; spec M7b §2); with "
    "--ship, a seat on that ship ('--seat captain --ship Raven' is her captain's prompt)"
)
ABOARD_HELP = (
    "the ship the player is aboard, by her name (package 82, item 2): the drivers follow her "
    "hull from the start, his orders are hers and he is her captain at the prompt (or at "
    "--seat's station of hers); his own ship is left as she lies, under her rules captain "
    "by her intent where the scenario gives one; 'follow \"the ship\"' brings him home "
    "(a trial's run, with --follow: the drivers' follow is out of normal play)"
)


def aboard_ship(world: World, name: str | None, say: Callable[[str], None] = print) -> None:
    """`--ship <name>` at a driver (package 82, item 2; the design's §4): the drivers set
    to follow her hull (made in the far shape when she has none, woken under the cap as the
    followed hull), after a driver's line in the player's own ship's log saying how she is
    left (as she lies, her watch kept and her sails as they were, her rules captain's by
    his intent where she has one). Both lines replay as every driver's line does. Refused
    with the words (`SystemExit`) for a ship not on the sea or one with no captain of her
    own; nothing for an empty name."""
    if not name:
        return
    if getattr(world, "observed", False):
        raise SystemExit(
            "--ship names the ship the player is aboard; an observed world ('ship: none') has "
            "no ship of the player's to leave: use 'follow' at the prompt instead."
        )
    captain = getattr(world, "captain", None)
    by = (
        f"her rules captain sails her by his intent ({captain.intent.words})"
        if captain is not None and getattr(captain, "intent", None) is not None
        else "no captain's hand on her (she has no intent to sail by)"
    )
    own = str(getattr(world.ship, "name", "") or "the ship")
    world.record_driver(
        "notable",
        "driver.left",
        f"The {own} is left as she lies, her watch kept and her sails as they were; {by}. "
        f"The player is aboard the {name}.",
        {"ship": name},
    )
    try:
        e = world.follow(name)
    except ValueError as err:
        raise SystemExit(f"--ship {name!r}: {err}.") from None
    say(e.text)


# `--until TICK` with `--load` (package 45c): the save replayed to that tick and handed
# over there, as a save replays by its acts.
UNTIL_FLAG = "--until"
UNTIL_HELP = (
    "with --load: replay the save to this tick (a tick of the save, the clock's count from "
    "its start) and take the game up there, leaving out what came after it"
)

REPLAY_ANYWAY_HELP = (
    "replay a save all the same when it was written by another build and holds a "
    "station's transcript (the replay is then not the game that was played); without it "
    "such a save is loaded from its checkpoint or refused in words"
)


def loaded_words(world: World, path: str) -> list[str]:
    """What a door prints for a game loaded with `--load`: the road taken, the tick and
    the log's digest, then the load's own words (which build wrote the save or the
    checkpoint, why a checkpoint was not used, that a replay's log may differ)."""
    report = getattr(world, "load_report", None)
    how = report.how if report is not None else getattr(world, "loaded_from", "replay")
    way = "from its checkpoint at" if how == "checkpoint" else "replayed to"
    lines = [
        f"Loaded {path}: {way} tick {world.clock.tick}, {world.clock.stamp()}; the log's "
        f"digest is {world.log.digest()[:16]}."
    ]
    if report is not None:
        lines += list(report.words)
    return lines


def _stdin_reader(q: queue.Queue[str]) -> None:
    for line in sys.stdin:
        q.put(line)
    q.put("quit")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="FreeSail console")
    ap.add_argument("ship", nargs="?", help="ship file, e.g. data/ships/frigate-36.yaml")
    ap.add_argument("--seed", type=int, help="the seed (default a scenario's, else 1805)")
    ap.add_argument(
        "--time", "--speed", type=float, default=1.0, help="compression, game s per real s"
    )
    ap.add_argument("--load", help="save file to replay and continue from")
    ap.add_argument(UNTIL_FLAG, type=int, default=None, metavar="TICK", help=UNTIL_HELP)
    ap.add_argument(REPLAY_ANYWAY_FLAG, action="store_true", help=REPLAY_ANYWAY_HELP)
    ap.add_argument(
        "--scenario",
        help="a scenario file: ship, start, weather script, orders (spec M4 §19)",
    )
    ap.add_argument("--wind", help="wind as 'FROM_DEG,KNOTS', e.g. 225,15")
    ap.add_argument("--heading", type=float, help="starting heading in degrees")
    ap.add_argument(
        "--standing-orders",
        help="a file of standing orders to give at the start (spec M4 §6); the starter "
        f"book is {STARTER_BOOK}, a choice: without it the book begins empty",
    )
    ap.add_argument(
        "--watcher", help="station a watcher: 'fake' for the scripted narrator (spec M4 §12)"
    )
    ap.add_argument(
        "--agents-port",
        type=int,
        help="host the agent API on this port, so a model's door can attach (spec M4 §13)",
    )
    ap.add_argument(
        "--lockstep",
        action="store_true",
        help="hold the clock while a model's door has the floor (spec M4 §13)",
    )
    ap.add_argument(
        "--follow",
        action="store_true",
        help="give the drivers' `follow <ship>` back, for a trial or a test (out of play)",
    )
    ap.add_argument(
        "--consent-records",
        help="where the consent records are read and written (default docs/agents/consent)",
    )
    ap.add_argument("--saves", help="where a released station saves the game (default saves/)")
    ap.add_argument("--seat", help=SEAT_HELP)
    ap.add_argument("--ship", dest="aboard", metavar="NAME", help=ABOARD_HELP)
    ap.add_argument(
        "--crewed-cap",
        type=int,
        help=(
            "the crewed promotion's cap (how many ships beside yours are fully crewed at "
            "once; the build machine's 3; tools/pace.py measures yours)"
        ),
    )
    ap.add_argument(
        "--crewed-range",
        type=float,
        help=(
            "the crewed promotion's range in miles (the build machine's 4; demoted two miles "
            "beyond)"
        ),
    )
    ap.add_argument(
        "--crewed-stationed",
        choices=CREWED_STATIONED,
        help=CREWED_STATIONED_HELP,
    )
    ap.add_argument("--free-running", action="store_true", help=FREE_RUNNING_HELP)
    args = ap.parse_args(argv)

    world, scenario_file = start_world(args)
    if args.watcher:
        # stationed before any order of this tick, which is where a replay stations it
        station_watcher(world, args.watcher, out=sys.stdout)
    if scenario_file is not None:
        from freesail.world.scenarios import begin

        begin(world, scenario_file)
    if args.standing_orders:
        read_standing_orders(world, args.standing_orders)
    lay_the_starts_crewed(world, args)
    # the ship the player is aboard (package 82, item 2), then his seat on her: the flag's,
    # else the scenario file's (`stations:`, package 59)
    aboard_ship(world, getattr(args, "aboard", None))
    seat = player_seat_for(world, args.seat, scenario_file)
    if seat:
        seat_player(world, seat, door="console")

    console = Console(
        world,
        compression=args.time,
        lockstep=args.lockstep,
        replay_anyway=args.replay_anyway,
        free_running=args.free_running,
        follow=args.follow,
    )
    if scenario_file is not None:
        from freesail.world.scenarios import guard_lines

        for line in scenario_file.lines() + guard_lines(world):
            console._print(line)
    for e in world.log.all():
        console._print(e.line())
    console._print(
        f"FreeSail console. Seed {world.seed}. {units.time_stamp(world.clock.ship_time)}. "
        "Type 'help' for driver commands, 'go' to start the clock."
    )
    console._print(book_words(world))  # the starter book a choice (package 33c)
    if args.load:
        for line in loaded_words(world, args.load):  # the road taken, and why (package 37d)
            console._print(line)
    if args.agents_port:
        console.serve_agents(
            args.agents_port, records_dir=args.consent_records, saves_dir=args.saves
        )
        console._print(
            f"A model's door connects to http://localhost:{args.agents_port} "
            "(docs/agents/Harness.md)"
            + ("; the clock waits for it (--lockstep)." if args.lockstep else ".")
        )
    try:
        if sys.stdin.isatty():
            console.run_interactive()
        else:
            q: queue.Queue[str] = queue.Queue()
            threading.Thread(target=_stdin_reader, args=(q,), daemon=True).start()
            console.loop(q)
    finally:
        console.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
