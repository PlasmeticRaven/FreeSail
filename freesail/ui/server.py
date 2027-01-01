"""The local web server: a FastAPI app around one world, and the browser client.

    python -m freesail.ui.server data/ships/frigate-36.yaml [--seed N] [--wind FROM,KN]
                                 [--heading DEG] [--time N] [--port 8000] [--watcher fake]
                                 [--lockstep] [--ease-on-station]
                                 [--consent-records DIR] [--saves DIR]
    python -m freesail.ui.server --scenario data/scenarios/gate-4c-day.yaml [...]
    python -m freesail.ui.server --load SAVE [--until TICK] [--replay-anyway] [...]

then open http://localhost:8000. `--scenario FILE` starts from a scenario file (its
ship, start, weather script, seed, standing orders and first orders; spec M4 §19);
`--load SAVE` takes a save up at its last tick and goes on from there, as the console's
`--load` does (spec M4 §21): from the checkpoint beside it, else by a replay of its
journal, and the terminal says which and why. A save written by another build that holds
a station's transcript is not replayed unless `--replay-anyway` is given (package 37d).
`--until TICK` with it (package 45c) replays the save to that tick and takes the game up
there, as the console's does.

Routes (spec §9.2):

    GET  /              the client, client/index.html
    GET  /client/...    the client's scripts and styles
    GET  /api/ship      the ship graph, for drawing (queries.ship_graph)
    GET  /api/state     the current snapshot (queries.snapshot) plus the driver
    GET  /api/log       the log, optionally ?since=TICK, ?until=TICK and ?limit=N: the
                        store, every line (a roll-up's lines are asked for by its ticks)
    GET  /api/save      the save file (seed, scenario, journal) as a download,
                        the same file `save PATH` writes; the browser can keep it
    POST /api/order     {"text": "..."} -> the accepted or rejected event
    POST /api/driver    {"action": "hold"|"go"|"speed"|"time"|"tick", "value": N}
                        (speed and time are the same: compression up to 1000)
                        or {"action": "standing_orders", "value": FILE} to read a file
                        of standing orders (also `read the standing orders from FILE`
                        on the command line, as in the console), or
                        {"action": "save", "value": PATH} to write a save file on the
                        server's disk (also `save PATH` on the command line), or
                        {"action": "ease_on_station", "value": true|false}, the
                        instruments' option that `--ease-on-station` sets (below)
    GET  /api/complete  ?line=...&limit=N: the console's completer, its whole-line
                        suggestions for the order line (package 33d)
    GET  /api/library   ?topic=...&section=...&find=...: a page of the reference
                        library, as the model's `library` tool serves it, for the
                        browser's pane; /api/library/topics the topics and their
                        sections, /api/library/papers the ship's papers (`shelf_routes`)
    GET  /api/marks     the player's lines, rings and notes on the chart (package 37n);
                        POST one, DELETE /api/marks/{id} one or /api/marks all
                        (`mark_routes`): kept with the game, read by the chart alone
    WS   /ws          (the game's own page alone, its mark in the address: package
                        115) every log event as it happens, and a snapshot every
                        tick at 1x, every 10 ticks at 10x, every 60 at 60x and up;
                        at 60x and up the log is rolled up (spec M4 §20): the notable
                        and urgent lines and the captain's come as events, and each
                        hour's routine lines as one {"type": "rollup"} message
                        (`events.RollupView`, the console's and the samples' view)

The agent API (spec M4 §13 as revised, package 28b; `agent_routes`, which the console
hosts too on `--agents-port`): a language model's door is a client of this game.

    POST /api/agents/{station}          {model_name, door, door_note?, session_kind?,
                                        client?, ask_again?}: station an agent (the answer
                                        carries the seating's `key`, which every later
                                        call for the station sends: package 37g), the
                                        consent gate first (the consent conversation,
                                        the station brief, or refused in words)
    GET  /api/agents/{station}/turns    ?since=N&wait=S: the turns from N on, as soon as
                                        there are any, or none after S real seconds
    POST /api/agents/{station}/reply    {text, calls: [{name, args}], raw, since?}: one
                                        reply through the harness; the turns it made
                                        and whose the floor is
    POST /api/agents/{station}/owner    {text}: the owner's reply to what the model
                                        wrote in the consent conversation
    POST /api/agents/{station}/release  {reason}: the door is going; stood down, saved
    GET  /api/agents/{station}/library  ?topic=...&section=...&find=...: a page of the
                                        reference library
    GET  /api/agents                    the stations and their states (the snapshot's
                                        `agents` is the same list)
    GET  /api/agents/{station}/picture/{id}  ?key=K: a picture a tool of the station's
                                        made, its bytes (package 42; `agents.pictures`),
                                        to that station's seating alone (package 135)

The pictures (package 42, item 4; package 135, step 2): the server's own painter
(`freesail.ui.painter`) draws a tool's chart or ship's view from the asking station's own
ship, in a headless browser it keeps, and holds the picture for the doors. No page the player
has open is asked, and the socket carries no picture's request (`create_app(canvas=...)`
gives a test's own canvas in the browser's place).

`--lockstep` holds the clock while a door has the floor (a sample open for it), for
testing at 1x and for competitive play; without it the game runs at its compression and
a door's late reply finds its turn grown by what happened meanwhile (the harness's fold).

`--ease-on-station` (package 33d; playtest 12, the owner's note 3), also an option in the
instruments: whenever a station is sampled or speaks while the clock runs faster than 1x,
the clock is eased to 1x as an urgent line eases it, and the log says so in a driver's
line (`driver.eased`, routine, with the station), which a replay writes again; the player
speeds up again by hand. Off by default.

The driver mirrors the console: the clock runs in a background thread that
ticks the world `compression` times per real second, and every use of the
world from a request goes through the same lock. Websocket clients are fed
through per-connection asyncio queues; the clock thread hands messages to
the event loop with `call_soon_threadsafe`, so the simulation never waits
on a socket. Nothing that raises in a round of that thread ends it (carried fault
205; `core.fault`, `console.FaultKeeper`): the clock is held, the fault written beside
the saves, and its words sent as a line and kept in the snapshot's `driver.fault`
({words, stopped}), which the page keeps above itself while it holds.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import dataclasses
import math
import signal
import sys
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import APIRouter, FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from freesail import units
from freesail.agents.agent import DIRECTOR
from freesail.agents.tools import glass_from_below
from freesail.api import queries, sail_keys, viewer_coast, viewer_ships
from freesail.core import fault as fault_mod
from freesail.core import replay as replay_mod
from freesail.core.events import (
    Event,
    Rollup,
    RollupView,
    Severity,
    Shown,
    for_the_record,
    kept,
    rolls_up,
)
from freesail.core.events import rollup as rolled
from freesail.core.world import UNLOGGED_KINDS, World
from freesail.settings import CREWED_STATIONED
from freesail.ui.console import (
    ABOARD_HELP,
    ALARM_SPEED,
    CREWED_STATIONED_HELP,
    FREE_RUNNING_HELP,
    LIVE_WORLD_ORDER_SOURCE,
    PACE_FREE,
    PACE_LOCKSTEP,
    PACE_RULE,
    REPLAY_ANYWAY_FLAG,
    REPLAY_ANYWAY_HELP,
    SEAT_HELP,
    SPEED_WORDS,
    UNTIL_FLAG,
    UNTIL_HELP,
    FaultKeeper,
    Pace,
    aboard_ship,
    book_words,
    check_agents_unattended,
    clamp_compression,
    director_brief_words,
    director_word,
    directors_log_asked,
    eased_words,
    give_director_brief,
    give_director_word,
    lay_the_starts_crewed,
    live_world_order,
    loaded_words,
    player_seat_for,
    read_standing_orders,
    read_standing_orders_path,
    start_world,
    station_watcher,
)
from freesail.ui.guard import Guard, guard_app
from freesail.ui.places import PlaceRefused, Places
from freesail.ui.places import shown as shown_place
from freesail.world import knowledge
from freesail.world.lookout import as_sent

CLIENT_DIR = Path(__file__).resolve().parents[2] / "client"

Listener = Callable[[dict[str, Any]], None]

# The log kinds of a station speaking (`World.AGENT_LOG_KINDS`): its narration and its
# answer to a question. With `--ease-on-station` either eases the clock, as its turn
# opening does (package 33d; playtest 12, the owner's note 3).
# a station speaking in the world (decision 60: a reply's prose is a note, no line)
STATION_SPEAKS = ("agent.spoke", "agent.said", "agent.hail")


def snapshot_interval(compression: float) -> int:
    """Ticks between snapshots on the stream: every tick at 1x, every 10 at 10x,
    every 60 at 60x and above (spec §9.2)."""
    if compression >= 60:
        return 60
    if compression >= 10:
        return 10
    return 1


# The drivers' `follow` (the owner's word of 2026-12-18, the lead's nudge 287): not a line of
# normal play outside the director's station. A world with no ship of the player's (`ship:
# none`, package 82) keeps it, the observer's only way aboard a ship; a trial's or a test's run
# gives it back with the drivers' switch `--follow` (`Driver(follow=True)`,
# `Console(follow=True)`). Refused in the game's words, naming no ship.
FOLLOW_REFUSED = (
    "'follow' is not a line of play: the readings, the log and the prompt stay with your "
    "own person (the director's station follows a ship; a trial's run gives it with --follow)."
)


def follow_allowed(world: Any, switched_on: bool) -> bool:
    """Whether the drivers' `follow` is taken: the switch given, or a world observed."""
    return bool(switched_on) or bool(getattr(world, "observed", False))


def ship_drawing(world: Any) -> dict[str, Any] | None:
    """The drawing of the hull the drivers follow (package 109; the owner's play of
    2026-11-12, note 6: the page drew his first ship's rig with the state of the one he was
    aboard): her graph (`queries.ship_graph`); or her name and the words that say why she is
    not drawn as she stands (`undrawn`): a hull asleep (her sails as her ship is rigged, not
    as they are set; the words say she is not seen closely enough), a hull with no spars
    standing; None where the world has no ship file (the point ship, an observer's view). A
    manned boat is a hull as any other, her mast and her lug in her file, and is drawn as one
    (the owner, 1 January 2027: in his boat the view was blank, under sail and under oars)."""
    hull = getattr(world, "own", None)
    ship = getattr(world, "ship", None)
    if ship is None or not hasattr(ship, "spars"):
        return None
    name = str(getattr(ship, "name", "") or "")
    if hull is not None and getattr(hull, "awake", True) is False:
        undrawn = "she is not seen closely enough to draw her sails as they are set"
    elif not ship.spars:
        undrawn = "no spar of hers is standing; there is nothing aloft to draw"
    else:
        return queries.ship_graph(ship)
    return {"name": name, "undrawn": undrawn}


def save_path(line: str) -> str | None:
    """The path named by `save <path>`, or None. The console's own `save` is the same
    word; here it is read out of the order box so the browser session can save too."""
    words = line.split()
    if not words or words[0].lower() != "save":
        return None
    return " ".join(words[1:]).strip().strip("\"'")


def _refuse_follow(_words: str) -> Event:
    raise ValueError(FOLLOW_REFUSED)


# `help` at the page's order line: where the page keeps what the console's `help` lists.
PAGE_HELP_WORDS = (
    "On this page the help is the library: press the library button above, or type 'library' "
    "at this line, for the orders and the reference. 'state' says how the game stands."
)


# What a station's own turn puts in the log: its taking up, and its standing by (`Driver.unsaved`)
NOT_PLAYED = frozenset({"agent.resumed", "agent.stood_by"})


class Driver(FaultKeeper):
    """Hold, go, compression and tick, around one world, with a lock.

    The clock thread and every request share `lock`. Listeners receive
    message dictionaries (`{"type": "event"|"snapshot", ...}`) from whichever
    thread produced them; the websocket layer makes that safe.
    """

    def __init__(
        self,
        world: World,
        compression: float = 1.0,
        lockstep: bool = False,
        ease_on_station: bool = False,
        free_running: bool = False,
        follow: bool = False,
    ):
        self.world = world
        # `--follow`: the drivers' `follow` given back for a trial or a test (nudge 287)
        self.follow_on = bool(follow)
        self.compression = clamp_compression(compression)
        self.world.compression = self.compression
        self.lockstep = lockstep
        # the pace rule (spec M6 §12; package 41): 1x while a model's sample is open,
        # the default; lockstep and free-running the two other rules
        self.pace = Pace(
            world, PACE_LOCKSTEP if lockstep else PACE_FREE if free_running else PACE_RULE
        )
        # `--ease-on-station` (package 33d): the clock eased to 1x when a station is sampled
        # or speaks, as an urgent line eases it; off unless asked for
        self.ease_on_station = bool(ease_on_station)
        self._heard: tuple[str, str] | None = None  # (station, why) seen while running fast
        self._samples_seen = self._samples_now()  # each station's samples, last looked at
        self._view = RollupView()  # the roll-up (spec M4 §20), the console's rule
        self._alarm: Event | None = None  # an urgent line seen while running fast
        # the last auto-slow (spec M4 open item 8), shown until the player sets the speed
        self.eased: dict[str, Any] | None = None
        self.desk: Any = None  # the agent API's stations (`agent_routes`), when mounted
        self.running = False
        # how often anybody but the desk has set the clock (the owner's hold and go, a count
        # of ticks run by hand, another game taken up): a hold of the desk's that ends gives
        # the clock back as it ran only where nobody has said anything since (`Desk._hold_for`)
        self.clock_said = 0
        self.lock = threading.RLock()
        # the folders the server reads and writes files in (package 115, part A); the app
        # gives its own (`create_app`: the saves place, the player's scenarios place)
        self.places = Places()
        # the most ships in sight served for the WebGL view: the player's setting, which the
        # harbour gives (`view.ships_most`); None for as many as may be at full detail
        self.ships_most: int | None = None
        self._listeners: list[Listener] = []
        self._stop = threading.Event()
        self._ticks_since_snapshot = 0
        # the last snapshot served, for a world a fault has left not to be read (`core.fault`)
        self._last_snapshot: dict[str, Any] | None = None
        self._replace_hooks: list[Callable[[World, World], None]] = []  # `replace_world`
        # called by the clock every period, running or not (package 67: the harbour starts
        # and stops the director's seats' doors)
        self._tenders: list[Callable[[], None]] = []
        self._log = self.world.log
        self._log.subscribe(self._on_event)
        # what of the game in play is kept in a save (the harbour's end of a game asks the
        # player before losing more): the World, its tick and its log's length after the
        # last save's line (or as it was taken up), the ship's time of that save or of the
        # save it was taken up from ("" for none), and which ("saved", "taken up" or "")
        self.kept: tuple[Any, int, int, str, str] = (
            self.world,
            self.world.clock.tick,
            len(self.world.log),
            "",
            "",
        )
        # the channel between the player and the director (package 67): its lines to the
        # pages' pane, never the play log
        from freesail.agents import director as director_mod

        director_mod.listen(self.world, self._on_channel)
        # the player's own needs (package 54): sent to the pages as a line, kept nowhere
        needs = getattr(self.world, "needs", None)
        if needs is not None:
            needs.listen(self._on_need)

    # -- listeners ----------------------------------------------------------

    def add_listener(self, fn: Listener) -> None:
        with self.lock:
            self._listeners.append(fn)

    def remove_listener(self, fn: Listener) -> None:
        with self.lock:
            if fn in self._listeners:
                self._listeners.remove(fn)

    def _emit(self, message: dict[str, Any]) -> None:
        message = self.served(message)
        for fn in list(self._listeners):
            fn(message)

    def served(self, message: dict[str, Any]) -> dict[str, Any]:
        """A message as a page is served it (carried fault 127; the lead's nudge 253): each
        vessel named by her key to the hull the World follows, a log line's at its own tick
        (`api.sail_keys`); the game's own log and the director keep her id."""
        kind = message.get("type")
        if kind == "event":
            e = message["event"]
            return {**message, "event": sail_keys.served(self.world, e, e.get("tick"))}
        if kind == "rollup":
            r = message["rollup"]
            return {**message, "rollup": sail_keys.served(self.world, r, r.get("tick"))}
        return message

    def _on_event(self, e: Event) -> None:
        if (
            e.severity is Severity.URGENT
            and self.running
            and self.compression > ALARM_SPEED
            and self._alarm is None
        ):
            self._alarm = e  # eased once the tick is over (`_run_ticks`)
        if for_the_record(e) and not knowledge.owners_world_order(e):
            # decision 46: the play log carries a world order's effects, not the order; and
            # the director's lines, for the record, ease nothing (package 68, R-20); the
            # owner's own world order is his line, shown him (package 98, addition (d))
            return
        e = knowledge.as_the_owner_sees(e)
        if e.kind in STATION_SPEAKS and self._heard is None and e.actor.startswith("the "):
            self._heard = (e.actor.removeprefix("the "), "speaks")  # `--ease-on-station`
        if not self.hears(e):
            return  # the player reads by his place as a model does (decision 59)
        for x in self._view.feed(e, self.compression):
            self._emit_shown(x)

    def hears(self, e: Event) -> bool:
        """Whether a line reaches the player's person where he is (package 65, step 4;
        decision 59), as the console's `hears`: the pages' play log is his person's."""
        world = self.world
        return knowledge.hears(
            world, knowledge.players_senses(world), e, knowledge.players_station(world)
        )

    def _on_channel(self, line: dict[str, Any]) -> None:
        """A line of the channel between the player and the director (package 67): the
        player's word or the director's answer, to the pages' pane, never the play log."""
        self._emit({"type": "channel", "line": dict(line)})

    def on_tend(self, fn: Callable[[], None]) -> None:
        """Call `fn()` every period of the clock, running or not (the harbour's seats)."""
        self._tenders.append(fn)

    def _tend(self) -> None:
        for fn in list(self._tenders):
            try:
                fn()
            except Exception as e:  # noqa: BLE001  (the clock goes on whatever a tender does)
                say_to_terminal(f"FreeSail: the director's seats could not be tended ({e}).")

    def _on_need(self, e: Event) -> None:
        """A line of the player's own needs (package 54): to the pages as an event the
        log pane shows, never written in the log."""
        self._emit({"type": "event", "event": event_dict(e)})

    def _emit_shown(self, x: Shown) -> None:
        if isinstance(x, Rollup):
            self._emit({"type": "rollup", "rollup": x.to_dict()})
        else:
            self._emit({"type": "event", "event": event_dict(x)})

    # -- state --------------------------------------------------------------

    def state(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "running": self.running,
            "compression": self.compression,
            "snapshot_every": snapshot_interval(self.compression),
        }
        if self.eased is not None:  # the clock was eased on an alarm (open item 8)
            out["eased"] = dict(self.eased)
        if self.ease_on_station:  # and eases when a station is sampled or speaks (33d)
            out["ease_on_station"] = True
        if self.lockstep:  # the clock waits for a door that has the floor
            out["lockstep"] = True
            out["waiting_for"] = self.held_for()
        if self.fault is not None:  # the clock held by a fault in the game (`core.fault`)
            out["fault"] = {"words": self.fault_words, "stopped": self._stopped()}
        # the pace (package 41): the rule, the rate now and the samples open
        out["pace"] = self.pace.state(self.compression)
        # the hull the drivers follow (package 84, step 10; 82's §11)
        world = self.world
        followed = getattr(world, "followed", None)
        out["followed"] = {
            "id": str(followed) if followed else None,  # None: no ship followed (82)
            "name": world.followed_words if hasattr(world, "followed_words") else "",
        }
        return out

    def follow(self, words: str) -> None:
        """`follow <ship>`: the drivers' centre to her hull (package 84, step 10); out of
        normal play (`follow_allowed`), refused as a ValueError in the game's words."""
        with self.lock:
            if not follow_allowed(self.world, self.follow_on):
                raise ValueError(FOLLOW_REFUSED)
            self.world.follow(words)
            self._follow_log()
            self.emit_snapshot()

    def look_at(self, words: str) -> None:
        """`look at <where>`: the observer's view moved (package 82, item 1)."""
        with self.lock:
            self.world.look_at(words)
            self._follow_log()
            self.emit_snapshot()

    def _follow_log(self, before: int | None = None) -> None:
        """The log the pages show is the followed hull's (package 84, step 10; 82's §11):
        `follow`, `go to the boat` and `come alongside` move it, and the listener moves
        with it, else the player's orders, refusals and answers never reach the pages (the
        owner's finding of 2026-10-31, at the console first). Moved by the game in a tick (his
        boat lost under him, or hoisted in), what the other log said in it, since the tick
        `before`, is shown as well: that he was lost with her, and who commands now."""
        log = self.world.log
        if log is not self._log:
            self._log.unsubscribe(self._on_event)
            log.subscribe(self._on_event)
            self._log = log
            for e in log.since(before) if before is not None else ():
                self._on_event(e)

    def held_for(self) -> str | None:
        """In lockstep, the station whose door has the floor, which the clock waits for."""
        if not self.lockstep or self.desk is None:
            return None
        with self.lock:
            return self.desk.holding()

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            try:
                snap = queries.snapshot(self.world, self.ships_most)
                if self.desk is not None:
                    snap["agents"] = self.desk.stations()
                snap["driver"] = self.state()
                # each vessel by her key (fault 127)
                self._last_snapshot = sail_keys.served(self.world, snap)
            except Exception:
                if not self._stopped() or self._last_snapshot is None:
                    raise
                # a world left part-way through a tick may not be read as she stands: the last
                # the pages were sent, with the clock's own state as it is now
                self._last_snapshot = {**self._last_snapshot, "driver": self.state()}
            return self._last_snapshot

    def ship_drawn(self) -> dict[str, Any] | None:
        """The followed hull's drawing (`ship_drawing`), or none of a world a fault left
        part-way through a tick that cannot be read for one: the page opens all the same."""
        try:
            return ship_drawing(self.world)
        except Exception:
            if not self._stopped():
                raise
            return None

    def emit_snapshot(self) -> None:
        self._ticks_since_snapshot = 0
        self._emit({"type": "snapshot", "snapshot": self.snapshot()})

    def emit_marks(self) -> None:
        """The player's marks on the chart to every page (package 37n), after a change."""
        with self.lock:
            marks = [dict(m) for m in self.world.chart_marks]
        self._emit({"type": "marks", "marks": marks})

    # -- commands -----------------------------------------------------------

    def hold(self, by_desk: bool = False) -> None:
        with self.lock:
            self.clock_said += 0 if by_desk else 1
            self.running = False
            self.emit_snapshot()

    def go(self, by_desk: bool = False) -> None:
        with self.lock:
            self.clock_said += 0 if by_desk else 1
            if self._stopped():
                self._say_fault()  # a tick was left part-way: the clock goes on no more
                return
            self._let_go_of_fault()
            self._clock_again()
            self.running = True
            self.emit_snapshot()

    def set_compression(self, value: float) -> None:
        """`speed N` (or `time N`), up to 1000 (spec M4 §20 said 300). The player's choice clears
        the auto-slow notice; an hour the roll-up holds is let go when the speed comes
        down below its threshold."""
        with self.lock:
            self._set_compression(value)
            self.eased = None
            self.emit_snapshot()

    def _set_compression(self, value: float) -> None:
        self.compression = clamp_compression(value)
        self.world.compression = self.compression
        if self._view.holding and not rolls_up(self.compression):
            for x in self._view.flush():
                self._emit_shown(x)

    def _ease(self) -> None:
        """Auto-slow (spec M4 open item 8): an urgent line while the clock ran faster
        than ALARM_SPEED eases it to that, the log says so (a driver's line, which a replay
        writes again), and the client shows the notice until the player sets the speed."""
        e, self._alarm = self._alarm, None
        if e is None or self.compression <= ALARM_SPEED:
            return
        was = self.compression
        self._set_compression(ALARM_SPEED)
        self.eased = {"from": was, "to": ALARM_SPEED, "line": e.text, "tick": e.tick}
        self.world.record_driver(
            "notable",
            "driver.eased",
            eased_words(e),
            data={"from": was, "to": ALARM_SPEED, "tick": e.tick, "kind": e.kind},
        )
        self.emit_snapshot()

    # -- `--ease-on-station` (package 33d) ------------------------------------

    def set_ease_on_station(self, on: bool) -> None:
        """The instruments' option and the flag: ease the clock to 1x whenever a station is
        sampled or speaks. The player speeds up again by hand, as after an alarm."""
        with self.lock:
            self.ease_on_station = bool(on)
            self._station_heard()  # what a station did before the option was set is past
            self.emit_snapshot()

    def _samples_now(self) -> dict[str, int]:
        """Each station's samples so far, the director's left out: it is above the game and
        hidden from every station and the player (spec M7b §6), so its samples ease nothing
        and no driver's line says it was sampled (package 68; the cold review of 2026-10-22,
        R-20: "Compression eased to 1x: the director is sampled" reached the officer's
        samples six times). Its own lines are for the record, and never ease it either."""
        return {
            name: int(getattr(getattr(h, "agent", None), "samples", 0) or 0)
            for name, h in self.world.agents.items()
            if name != DIRECTOR
        }

    def _station_heard(self) -> tuple[str, str] | None:
        """The station that was sampled or spoke since the last look, and which (`sampled`,
        `speaks`), or None. Looked at after every tick and every order, option or not, so
        that switching the option on does not ease for what is past."""
        heard, self._heard = self._heard, None
        now = self._samples_now()
        for name, n in now.items():
            if n > self._samples_seen.get(name, 0):
                heard = (name, "sampled")  # a turn opened is the first thing to say
                break
        self._samples_seen = now
        return heard

    def _ease_for_station(self) -> bool:
        """`--ease-on-station`: a station sampled or speaking while the clock runs faster
        than ALARM_SPEED eases it to that, as an urgent line does (`_ease`), and the log says
        so in a driver's line, which a replay writes again. The line is routine, kept at any
        speed as the driver's lines are, so that it does not itself sample a station that is
        sampled on notable lines. Returns whether the clock was eased."""
        heard = self._station_heard()
        if heard is None or not self.ease_on_station or not self.running:
            return False
        if self.compression <= ALARM_SPEED:
            return False
        station, why = heard
        was = self.compression
        self._set_compression(ALARM_SPEED)
        said = f"the {station} {'is sampled' if why == 'sampled' else 'speaks'}"
        tick = self.world.clock.tick
        self.eased = {"from": was, "to": ALARM_SPEED, "line": said, "tick": tick, "why": "station"}
        self.world.record_driver(
            "routine",
            "driver.eased",
            f"Compression eased to {ALARM_SPEED:g}x: {said}.",
            data={"from": was, "to": ALARM_SPEED, "tick": tick, "station": station, "why": why},
        )
        self.emit_snapshot()
        return True

    def shown_log(self, n: int = 500) -> list[dict[str, Any]]:
        """The last `n` lines of the store as the client shows them now: rolled up at the
        driver's compression, the hour still open left for the live view to close."""
        return [
            self.served({"type": "rollup", "rollup": x.to_dict()})["rollup"]
            if isinstance(x, Rollup)
            else self.served({"type": "event", "event": event_dict(x)})["event"]
            for x in rolled(
                [
                    knowledge.as_the_owner_sees(e)
                    for e in self.world.log.tail(n)
                    if (not for_the_record(e) or knowledge.owners_world_order(e)) and self.hears(e)
                ],
                self.compression,
            )
        ]

    def tick(self, n: int) -> None:
        """Advance n ticks now, then hold."""
        with self.lock:
            self.clock_said += 1
            self.running = False
            if self._stopped():
                self._say_fault()
                return
            self._run_ticks(max(0, int(n)))
            self.emit_snapshot()

    def submit(self, text: str) -> Event:
        with self.lock:
            if self._stopped() and str(text).lower().split()[:1] not in (["save"], ["state"]):
                return self._say_fault()  # no order to a world left part-way through a tick
            asked = self._console_query(text)
            if asked is not None:
                # the console's own queries (package 45c, the owner's interview of
                # 2026-10-15: `muster` worked at the console and not in the browser): the
                # lines sent to the pages as the master's slate is, never journaled
                self._emit({"type": "event", "event": event_dict(asked)})
                return asked
            path = read_standing_orders_path(text)
            if path is not None:
                # the driver's command, as in the console (spec M4 §3): reading the disk
                # is the driver's business; each order in the file is journaled
                return self._read_standing_orders(path)
            path = save_path(text)
            if path is not None:
                # `save PATH`, as in the console: writing the disk is the driver's too
                return self._save(path)
            moved = self._drivers_eye(text)
            if moved is not None:
                # `follow "X"` and `look at <where>` typed at the order line (package 65,
                # step 4; decision 62): the owner's eye, the driver's as at the console, and
                # never an order of the game; refused in words to the pages alone
                return moved
            let_go = self.desk.owner_lets_go(text) if self.desk is not None else None
            if let_go is not None:
                # a station kept for a model whose door has closed, let go by the owner on
                # whatever ship (package 152): the driver's line, and no order of the game
                told = Event(
                    tick=self.world.clock.tick,
                    ship_time=self.world.clock.ship_time,
                    severity=Severity.ROUTINE,
                    kind="query.station_let_go",
                    text=let_go,
                    actor="driver",
                    data={},
                )
                self._emit({"type": "event", "event": event_dict(told)})
                self.emit_snapshot()
                return told
            live = live_world_order(text)
            if live is not None:
                from freesail.agents import director as director_mod

                why = director_mod.uncallable_seat(self.world, live)
                if why:
                    # a seat for a model the harbour's settings cannot call (package 67):
                    # refused before the World, so that no log or save depends on them
                    told = Event(
                        tick=self.world.clock.tick,
                        ship_time=self.world.clock.ship_time,
                        severity=Severity.ROUTINE,
                        kind="query.seat_refused",
                        text=f"The seat was not held: {why}.",
                        actor="driver",
                        data={},
                    )
                    self._emit({"type": "event", "event": event_dict(told)})
                    return told
                # the live world order (package 43; spec M6 §23): the owner's, as at the console
                e = self.world.world_order(live, source=LIVE_WORLD_ORDER_SOURCE)
                if not self._ease_for_station():
                    self.emit_snapshot()
                return e
            seat = getattr(self.world, "player_seat", None)
            # at the door (carried fault 127): a sail's key taken into her name or the lookout's
            # words; her id, or a name the deck has not had, refused to the asker alone where the
            # order takes a sail's name (`door_order`)
            active = seat is not None and not seat.agent.released
            actor = seat.order_actor if active else "captain"
            given, guess = text, None
            if not (active and glass_from_below(self.world, seat.station.name, text)):
                given, guess = sail_keys.door_order(self.world, text, actor)
            if guess is not None and sail_keys.by_a_key(text):
                # the door's own word about a key, in the game's shape: to the asker alone
                told = sail_keys.refused(self.world, text, guess, actor)
                self._emit({"type": "event", "event": event_dict(told)})
                if not self._ease_for_station():
                    self.emit_snapshot()
                return told
            # a guess at a sail by a name the deck has not had is the game's to answer, as it
            # answers a name of no ship (carried fault 175: `as_of_no_ship`)
            with sail_keys.as_of_no_ship(self.world, guess, actor):
                if seat is not None and not seat.agent.released:
                    # the player's seat at a station (package 40): the line is the owner's
                    # where it is his, the seat's otherwise, judged by its authority
                    e = seat.route(given)
                else:
                    e = self.world.submit(given)
            self._follow_log()  # `go to the boat` moves the followed hull with the order
            if e is not None and e.kind in UNLOGGED_KINDS:
                # an answer for the player who asked and not a line of the log (package
                # 40b: the master's slate): sent to the pages as a line is, kept nowhere
                self._emit({"type": "event", "event": event_dict(e)})
            elif e is not None:
                # who heard a word said, or until when a question waits (package 66): sent
                # to the pages as the order's result, kept nowhere
                from freesail.world.hearing import said_tail

                tail = said_tail(self.world, e)
                if tail:
                    told = dataclasses.replace(
                        e, kind="order.heard", text=tail, severity=Severity.ROUTINE, data={}
                    )
                    self._emit({"type": "event", "event": event_dict(told)})
            # a question put to a station is answered on the order (spec M4 §12)
            if not self._ease_for_station():
                self.emit_snapshot()
            return e

    def _drivers_eye(self, text: str) -> Event | None:
        """`follow "X"`, `follow nobody`, `look at <where>` at the order line: the drivers'
        centre moved, the line the World writes sent to the pages; a refusal sent to them
        as a line of the driver's and written nowhere. None for any other line."""
        words = str(text).split()
        if not words:
            return None
        head = words[0].lower()
        if head == "follow" and len(words) > 1:
            move, arg = self.world.follow, " ".join(words[1:])
            if not follow_allowed(self.world, self.follow_on):
                move = _refuse_follow
        elif (
            head == "look"
            and len(words) > 2
            and words[1].lower() == "at"
            and getattr(self.world, "observed", False)
        ):
            # the observer's eye in an observed world; with a ship of the player's, `look at
            # <a thing>` is the game's free line (package 100)
            move, arg = self.world.look_at, " ".join(words[2:])
        else:
            return None
        try:
            e = move(arg)
        except ValueError as err:
            e = Event(
                tick=self.world.clock.tick,
                ship_time=self.world.clock.ship_time,
                severity=Severity.ROUTINE,
                kind="driver.refused",
                text=str(err).rstrip(".") + ".",
                actor="driver",
                data={},
            )
            self._emit({"type": "event", "event": event_dict(e)})
            return e
        self._follow_log()
        self._emit({"type": "event", "event": event_dict(e)})
        self.emit_snapshot()
        return e

    def _console_query(self, text: str) -> Event | None:
        """`state`, `muster`, `the sail room` and `the booms` typed at the browser's order
        line (package 45c): what the console prints for them, as one event the log pane
        shows and nothing writes, or None for any other line."""
        from freesail.ui.console import Console

        said = " ".join(str(text).lower().split())
        world = self.world
        if said == "state":
            lines = list(world.summary_lines())
            if self.desk is not None:
                lines += list(self.desk.lines())
            else:
                lines += [
                    f"The {a.station.name}: {a.agent.words()}." for a in world.agents.values()
                ]
            held = self.held_for()
            if held is not None:
                lines.append(f"The clock waits for {held} (--lockstep).")
            elif world.agents:
                lines.append(self.pace.words(self.compression))
            kind = "query.state"
        elif Console._is_muster(said):
            lines, kind = list(queries.muster_lines(world)), "query.muster"
        elif said in ("the sail room", "sail room"):
            lines, kind = list(queries.sail_room_lines(world)), "query.sail_room"
        elif said in queries.BOOMS_QUERIES:
            lines, kind = list(queries.booms_lines(world)), "query.booms"
        elif said == "help":
            # the console has a `help`; at the page's order line the word was refused as no
            # order of the ship's, and no refusal named the library (carried fault 494)
            lines, kind = [PAGE_HELP_WORDS], "query.help"
        elif directors_log_asked(said):
            # the director's log revealed (spec M7b §6; package 50): the lines to the page
            # that asked, which opens its pane, shut during play
            from freesail.agents import director as director_mod

            lines, kind = list(director_mod.reveal(world, "the player")), "query.director_log"
        elif said.startswith("two stories"):
            from freesail.agents import director as director_mod

            words = said.removeprefix("two stories").strip()
            n = int(words) if words.isdigit() else None
            lines, kind = list(director_mod.two_stories(world, n)), "query.two_stories"
        elif director_word(text) is not None:
            # the player's word to the director, apart from the game (package 67): its log
            # and its next sample, the pane, never the play log
            lines, kind = (
                give_director_word(world, director_word(text) or ""),
                "query.director_word",
            )
        elif director_brief_words(text) is not None:
            try:
                words = self.places.brief(director_brief_words(text) or "")
            except PlaceRefused as e:
                lines = [f"The brief was not taken: {e}"]
            else:
                lines = give_director_brief(world, words, "the player")
            kind = "query.director_brief"
        else:
            return None
        return Event(
            tick=world.clock.tick,
            ship_time=world.clock.ship_time,
            severity=Severity.ROUTINE,
            kind=kind,
            text="\n".join(lines),
            actor="driver",
            data={"lines": lines},
        )

    def read_standing_orders(self, path: str) -> Event:
        with self.lock:
            return self._read_standing_orders(path)

    def save(self, path: str) -> Event:
        with self.lock:
            return self._save(path)

    def _save(self, path: str) -> Event:
        """Write the save file and say so in the log (not journaled: a save is the
        driver's act, not an order, and a replay must not re-save). Over the server a save
        is named and lies in the saves place (package 115, part A: `Places.save_target`);
        a path out of it is refused in words and nothing is written."""
        try:
            target = self.places.save_target(path)
        except PlaceRefused as e:
            return self.world.record_driver(
                "routine", "driver.refused", str(e), data={"path": path}
            )
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            p, alone = replay_mod.save_and_say(self.world, target)
        except OSError as e:
            why = str(e.strerror or e)
            return self.world.record_driver(
                "routine",
                "driver.refused",
                f"Could not write {shown_place(target)}.",
                # why, beside the line and not in it (below)
                data={"path": path, "alone": f"{why[:1].upper()}{why[1:]}."},
            )
        # the digest of the log the save holds (this line comes after it), so a replay of
        # the file can be checked against it (spec M4 §21)
        said = self.world.record_driver(
            "notable",
            "driver.saved",
            f"Saved to {shown_place(p)} at tick {self.world.clock.tick}; the log's digest is "
            f"{self.world.log.digest()[:16]}.{fault_mod.saved_words(self.world)}",
            # what the page adds to the line for the player: the line itself is in the ship's
            # log, and wakes the stations aboard
            data={"path": str(p), "tick": self.world.clock.tick}
            | ({"alone": alone} if alone else {}),
        )
        self._mark_kept("saved")
        return said

    def _mark_kept(self, how: str) -> None:
        """What of the game in play is kept, as it stands now: written to a save ("saved",
        by the desk or handed down by `GET /api/save`) or taken up from one ("taken up")."""
        w = self.world
        self.kept = (w, w.clock.tick, len(w.log), dated_stamp(w.clock.ship_time), how)

    def downloaded(self) -> dict[str, Any]:
        """The save file handed down as a download (`GET /api/save`): the game as it stands,
        kept as a save written to the saves place is, so ending it after asks nothing."""
        with self.lock:
            data = self.world.save()
            self._mark_kept("saved")
            return data

    def taken_up_from_a_save(self) -> None:
        """The game in play was just taken up from a save (the harbour's start of a save):
        what is lost if it is ended is what has passed since that save's time."""
        with self.lock:
            self._mark_kept("taken up")

    def unsaved(self, stations_saved: bool = False) -> str | None:
        """None when nothing of the game in play would be lost by letting it go (nothing
        played or ordered since its last save, or since it was taken up); else the words
        that say what would be. The game's clock moved is play, whoever stands by; and with it
        where the save left it, any line in the log. With `stations_saved`, where what the
        stations have said is about to be saved as they are stood down (the harbour's ending),
        all but a station's taking up of its turn and its standing by again (`NOT_PLAYED`),
        however long after the save by the wall's clock: one that ended its turn then had the
        ending refused for "what has passed since"."""
        with self.lock:
            world, tick, length, stamp, how = self.kept
            w = self.world
            if world is w and w.clock.tick == tick:
                since = (w.log[i] for i in range(length, len(w.log)))
                if all(stations_saved and e.kind in NOT_PLAYED for e in since):
                    return None
            if world is w and stamp and how == "taken up":
                return (
                    f"This game was taken up from its save at {stamp} and has not been saved "
                    "since; what has passed since, to "
                    f"{dated_stamp(w.clock.ship_time)}, is lost if it is ended."
                )
            if world is w and stamp:
                return (
                    f"This game was last saved at {stamp}; what has passed since, to "
                    f"{dated_stamp(w.clock.ship_time)}, is lost if it is ended."
                )
            return (
                "This game has not been saved; what has passed in it, to "
                f"{dated_stamp(w.clock.ship_time)}, is lost if it is ended."
            )

    def _read_standing_orders(self, path: str) -> Event:
        """`read the standing orders from BOOK`: a book by its name or by a path in the
        server's folders (package 115, part A: `Places.book`); a path out of them is refused
        before it is opened, so nothing of it is read or given back."""
        if self._stopped():
            return self._say_fault()
        try:
            if not path:
                raise OSError(2, "Say which book", path)
            book = self.places.book(path)
            n = read_standing_orders(self.world, str(book))
        except PlaceRefused as e:
            self.emit_snapshot()
            return self.world.record_driver(
                "routine", "driver.refused", str(e), data={"path": path}
            )
        except (OSError, ValueError) as e:
            self.emit_snapshot()
            why = getattr(e, "strerror", None) or "it is not a book of standing orders"
            return self.world.record_driver(
                "routine",
                "driver.refused",
                f"Could not read {path or 'the standing orders'}: {why}.",
                data={"path": path},
            )
        self.emit_snapshot()
        return self.world.record_driver(
            "routine",
            "driver.standing_orders",
            f"Read {n} standing order{'s' if n != 1 else ''} from {path}.",
            data={"path": path, "count": n},
        )

    # -- the clock ----------------------------------------------------------

    def _run_ticks(self, n: int) -> None:
        every = snapshot_interval(self.compression)
        for _ in range(n):
            if self.held_for() is not None:
                break  # lockstep: the World waits for the door that has the floor
            before = int(self.world.clock.tick)
            try:
                self.world.tick()
            except Exception as e:  # noqa: BLE001  (kept, written and said)
                self._held_by(e)
                break
            self._follow_log(before)
            self._ticks_since_snapshot += 1
            if self._alarm is not None:
                self._station_heard()  # the alarm's easing says it; a station's is past
                self._ease()  # auto-slow: the rest of this batch is not run
                break
            if self._ease_for_station():
                break  # `--ease-on-station`: the rest of this batch is not run either
            if self._ticks_since_snapshot >= every:
                self.emit_snapshot()

    def _tick_owed(self, owed: float, period: float) -> float:
        if self.running:
            with self.lock:
                # the pace rule (package 41): 1x while a model's sample is open
                rate = self.pace.rate(self.compression)
            owed += rate * period
            n = int(owed)
            owed -= n
            if n:
                with self.lock:
                    if self.running:
                        self._run_ticks(n)
        with self.lock:
            # the unattended bound on this driver's clock, every period, running or not:
            # ten real minutes of a pause unanswered, however fast the ship's clock runs
            # (package 31c; before, the check ran only on a period that ran ticks)
            check_agents_unattended(self.world)
        self._tend()  # the director's seats' doors (package 67), off the World's lock
        return owed

    # -- the clock held by a fault (`core.fault`; `console.FaultKeeper`) ----------------

    def _held_by(self, error: BaseException) -> None:
        """As the console's; and counted among those who have set the clock (`clock_said`): a
        hold of the desk's that ends does not set going a clock that a fault has stopped."""
        self.clock_said += 1
        super()._held_by(error)

    def _fault_folder(self) -> Path:
        return self.places.saves

    def _fault_place(self, path: Path) -> str:
        return shown_place(path)

    def _say_fault(self) -> Event:
        """The fault's words to the pages: a line of the driver's to each log pane, never the
        game's log, and the state that keeps them above the page while the fault holds."""
        first = self._held_now()  # said already, as it was met
        told = Event(
            tick=self.world.clock.tick,
            ship_time=self.world.clock.ship_time,
            severity=Severity.URGENT,
            kind=fault_mod.HELD_KIND,
            text=self.fault_words,
            actor="driver",
            data={},
        )
        if not first:
            self._emit({"type": "event", "event": event_dict(told)})
            self.emit_snapshot()
        return told

    def _say_on_window(self, text: str) -> None:
        say_to_terminal(text)

    def start(self) -> None:
        if self._thread is None:
            self._stop.clear()
            self._start_clock()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread, self._thread_ended = None, False

    # -- a new game in place (package 59: the harbour) ---------------------------------

    def replace_world(
        self,
        world: World,
        compression: float = 1.0,
        pace: str = PACE_RULE,
        ease_on_station: bool | None = None,
    ) -> None:
        """Take up another World in place of this one (the harbour's new game, spec M7b
        §21d): the clock held, the old World let go (its log no longer heard), the new one
        heard, its pace and compression set, the pages told to start again. The agent
        API's seats of the old game are left to the desk, which seats anew in a game it
        did not seat them in (`remote.Desk.station`); the doors ask again."""
        with self.lock:
            self.clock_said += 1
            self.running = False
            old = self.world
            if self._on_event in self._log._subscribers:
                self._log.unsubscribe(self._on_event)
            old_needs = getattr(old, "needs", None)
            if old_needs is not None:
                old_needs.unlisten(self._on_need)
            from freesail.agents import director as director_mod

            director_mod.unlisten(old, self._on_channel)
            director_mod.listen(world, self._on_channel)
            self.world = world
            self._let_go_of_fault()  # the old game's, with the old game
            self._clock_again()  # held too, the seats' doors are seen to in the clock's thread
            self._last_snapshot = None
            desk = getattr(self, "desk", None)
            if desk is not None:
                desk.mark(world)  # its default saver (package 117)
            self.lockstep = pace == PACE_LOCKSTEP
            self.pace = Pace(world, pace)
            if ease_on_station is not None:
                self.ease_on_station = bool(ease_on_station)
            self._view = RollupView()
            self._alarm = None
            self._heard = None
            self.eased = None
            self._ticks_since_snapshot = 0
            self.compression = clamp_compression(compression)
            world.compression = self.compression
            self._log = world.log
            self._log.subscribe(self._on_event)
            self._samples_seen = self._samples_now()
            self.kept = (world, world.clock.tick, len(world.log), "", "")  # nothing played yet
            needs = getattr(world, "needs", None)
            if needs is not None:
                needs.listen(self._on_need)
            if self.desk is not None:
                self.desk.lockstep = self.lockstep
            for fn in list(self._replace_hooks):
                fn(old, world)
            # every open page reads the new game from its start (`client/app.js`)
            self._emit({"type": "restart"})

    def on_replace(self, fn: Callable[[World, World], None]) -> None:
        """Call `fn(old, new)` when a World is taken up in place of another (the app's
        painter and consent records go with the new World)."""
        self._replace_hooks.append(fn)


def switched_on(value: Any) -> bool:
    """A driver option's value: true, 1, 'on', 'yes' and 'true' switch it on."""
    if isinstance(value, str):
        return value.strip().lower() in ("on", "yes", "true", "1")
    return bool(value)


def dated_stamp(t: Any) -> str:
    """The ship's time as the end of a game says it: the log's stamp and its day, as
    "Morning watch (05:02), 5 June 1805"."""
    return f"{units.time_stamp(t)}, {t.day} {t.strftime('%B')} {t.year}"


def event_dict(e: Event) -> dict[str, Any]:
    """An event for the wire: its dictionary plus the watch-and-bells stamp people read. Every
    door that sends the log to a client sends it through here (the hello's log, each event's
    message, `/api/log`, an order's answer), so a line's data is held here to what its words
    say (fault 93: `lookout.as_sent`); the game's own log keeps the record."""
    d = e.to_dict()
    d["data"] = as_sent(e.kind, d.get("data") or {})
    d["stamp"] = units.time_stamp(e.ship_time)
    d["kept"] = kept(e)  # shown as it is at any speed: the client's roll-up leaves it out
    return d


# ---------------------------------------------------------------------------
# The app
# ---------------------------------------------------------------------------


def agent_routes(lock: Any, world: Callable[[], World], **desk_options: Any) -> APIRouter:
    """The agent API's routes (spec M4 §13 as revised), given the driver's lock and a
    way to reach its World now; the browser server mounts them on its own port and the
    console on `--agents-port`. The stations are a `remote.Desk` (`router.desk`), built
    from `desk_options` (`game`, `records_dir`, `saves_dir`, `lockstep`, `say`,
    `changed`, `today`). The routes are plain functions, so a long poll waits on a worker
    thread and never on the event loop, and never holds the lock while it waits."""
    from freesail.agents.remote import Desk, DeskError

    desk = Desk(lock, world, **desk_options)
    # the World handed to the routes has the desk's default saver at once (package 117): a
    # station seated in the game's own process that leaves before any request is saved
    desk.mark(world())
    router = APIRouter()

    def call(fn: Callable[..., Any], *args: Any) -> JSONResponse:
        try:
            return JSONResponse(fn(*args))
        except DeskError as e:
            raise HTTPException(status_code=e.status, detail=e.words) from None

    @router.get("/api/agents")
    def api_agents() -> JSONResponse:
        with lock:
            # each vessel by her key, the rows of another hull's stations too (nudge 287, (a))
            rows = sail_keys.served(desk.world(), desk.stations())
            return JSONResponse({"stations": rows})

    @router.post("/api/agents/{station}")
    def api_station(station: str, body: dict[str, Any]) -> JSONResponse:
        return call(desk.station, station, body)

    # Each call that reads, speaks or orders for a station carries its seating's key
    # (package 37g, item 1; `remote.Desk`): `key` in the query of a GET and in the body of
    # a POST. A call without it is refused in words (409), and nothing is run. A station
    # on another ship (package 43) names her with `ship`, in the query or the body.

    @router.get("/api/agents/{station}/turns")
    def api_turns(
        station: str, since: int = 0, wait: float = 0.0, key: str = "", ship: str = ""
    ) -> JSONResponse:
        return call(desk.turns, station, since, wait, key, ship)

    @router.post("/api/agents/{station}/reply")
    def api_reply(station: str, body: dict[str, Any]) -> JSONResponse:
        return call(desk.reply, station, body)

    @router.post("/api/agents/{station}/owner")
    def api_owner(station: str, body: dict[str, Any]) -> JSONResponse:
        return call(
            desk.owner, station, str(body.get("text") or ""), body.get("key"), body.get("ship")
        )

    @router.post("/api/agents/{station}/release")
    def api_release(station: str, body: dict[str, Any]) -> JSONResponse:
        return call(
            desk.release,
            station,
            str(body.get("reason") or ""),
            body.get("key"),
            body.get("ship"),
        )

    @router.get("/api/agents/{station}/library")
    def api_library(
        station: str,
        topic: str = "contents",
        section: str = "",
        find: str = "",
        key: str = "",
        ship: str = "",
    ) -> JSONResponse:
        def read(*args: Any) -> dict[str, Any]:
            return {"text": desk.library(*args)}

        return call(read, station, topic, section, find, key, ship)

    @router.get("/api/agents/{station}/picture/{pid}")
    def api_agent_picture(station: str, pid: str, key: str = "", ship: str = "") -> Response:
        try:
            pic = desk.picture(station, pid, key, ship)
        except DeskError as e:
            raise HTTPException(status_code=e.status, detail=e.words) from None
        return Response(content=pic.data, media_type=pic.media_type)

    router.desk = desk  # type: ignore[attr-defined]
    return router


# ---------------------------------------------------------------------------
# The browser's shelf (package 33d): completion, the library and the ship's papers
# ---------------------------------------------------------------------------

# The console's own words, which its completer offers and the browser's order line does
# not take: the log panel is its `log`, the browser its `quit`; `replay` is `--load`.
# Everything else the completer offers is offered as it is (`freesail.orders.complete`);
# since package 45c `state` and `muster` are the browser's too (`Driver._console_query`).
CONSOLE_ONLY = ("log", "replay ", "help", "quit")

# The station the browser's captain reads the library as (its name fills the tool's
# signature where a station is wanted); since package 65, step 5, the pane reads with the
# player's person's senses (`knowledge.players_senses`), as the console does.
BROWSER_READER = "captain"


def ship_papers(world: World) -> dict[str, Any]:
    """The ship's papers (package 35; spec M5 §22): the library's `papers` topic, the
    same pages the model's `library(topic='papers')` serves (`freesail.agents.tools`),
    each by handle with its keeper, its place and its last entry; nothing waits any
    more. Read, never logged: the keepers' writing is what the log says. Since package 65,
    step 5 (decision 59), each paper is read where it is kept: a paper not where the
    player's person stands has `here` false, no lines and `where` the words that say
    where it is and the walk; everything for the owner's eye."""
    from freesail.agents import tools
    from freesail.world import knowledge
    from freesail.world.places import PLACES

    ship = world.ship
    if not hasattr(ship, "spars"):
        return {"papers": [], "waiting": [], "words": "A ship with no parts keeps no papers."}
    top = tools._papers_topic(world)
    senses = knowledge.players_senses(world)
    papers = []
    for page in world.papers.pages():
        place = PLACES.get(page.place)
        where = knowledge.paper_elsewhere(world, page, senses)
        papers.append(
            {
                "handle": page.handle,
                "words": (
                    f"{page.words}; kept by the {page.keeper} in "
                    f"{place.name if place is not None else page.place}; last written {page.as_of}"
                ),
                "lines": page.lines if where is None else [],
                "keeper": page.keeper,
                "place": page.place,
                "as_of": page.as_of,
                "here": where is None,
                "where": where or "",
                "ask": f"library(topic='papers', section='{page.handle}')",
            }
        )
    words = ""
    if not senses.everything:
        words = f"Read {senses.words()}: a paper kept elsewhere says where."
    return {"papers": papers, "waiting": [], "words": words, "title": top.title}


def shelf_routes(lock: Any, world: Callable[[], World]) -> APIRouter:
    """The browser's shelf (package 33d; `docs/design/Presentation.md`, playtest 12's
    notes 1): the console's completer behind the order line, and the reference library
    and the ship's papers in a pane of their own. Every page is the model's `library`
    tool's own (`freesail.agents.tools.library`), the same text from the same Markdown;
    nothing is served the model cannot ask for. All are reads: none writes the log.

        GET /api/complete?line=...&limit=N    the completer's whole-line suggestions
        GET /api/library?topic=&section=&find= a page of the library, as the tool serves it
        GET /api/library/topics               the shelf's index: each topic, its sections
        GET /api/library/papers               the ship's papers, the library's `papers` topic
    """
    from freesail.agents import tools
    from freesail.orders.complete import suggestions

    router = APIRouter()

    @router.get("/api/complete")
    def api_complete(line: str = "", limit: int = 12) -> JSONResponse:
        limit = max(1, min(int(limit), 50))
        with lock:
            found = suggestions(world().ship, line, limit + len(CONSOLE_ONLY))
        offered = [s for s in found if s not in CONSOLE_ONLY][:limit]
        return JSONResponse({"line": line, "suggestions": offered})

    @router.get("/api/library")
    def api_library(topic: str = "contents", section: str = "", find: str = "") -> JSONResponse:
        with lock:
            # the player's person's senses (package 65, step 5; decision 59): the pane reads
            # the ship's own where he stands, as the console and a station do
            w = world()
            page = tools.library_by(
                w, knowledge.players_senses(w), topic or "contents", section, find
            )
        return JSONResponse(
            {
                "topic": topic or "contents",
                "section": section,
                "find": find,
                "title": page.title,
                "reopen": page.reopen,
                "text": str(page),
            }
        )

    @router.get("/api/library/topics")
    def api_library_topics() -> JSONResponse:
        """The topics `library(topic='contents')` names, with the sections each one lists,
        and for each section the words `section=` takes (its number, else its heading)."""
        with lock:
            every = tools._every_topic(world())
        topics = [
            {
                "key": top.key,
                "name": top.name,
                "title": top.title,
                "sections": [
                    {
                        "number": sec.number,
                        "heading": sec.heading,
                        "label": sec.label(),
                        "level": sec.level,
                        "ask": sec.number or sec.heading,
                    }
                    for sec in top.sections
                ],
            }
            for top in every
        ]
        return JSONResponse({"topics": topics})

    @router.get("/api/library/papers")
    def api_library_papers() -> JSONResponse:
        with lock:
            return JSONResponse(ship_papers(world()))

    return router


# ---------------------------------------------------------------------------
# The player's pencil on the chart (package 37n)
# ---------------------------------------------------------------------------
#
# The lines, rings and notes the player lays on the captain's chart in the browser
# (`client/map.js`; the owner's note 5 of 2026-10-09). The server keeps them on the World
# (`World.chart_marks`), so that every save carries them (`World.save`, the checkpoint
# beside it), and gives them back when a save is taken up here (`take_marks`). They are the
# player's own: never in the log, the journal, the readings or the snapshot, and read by
# nothing but the chart; a model's door does not see them. A mark is a place or two on the
# chart as the player clicked them (latitude and longitude on the chart, the plane's metres
# on the plane), never a position of the truth's.

MARK_KINDS = ("line", "ring", "note")
MARKS_MAX = 200  # a voyage's pencilling, and a save that stays small (judgement)
MARK_TEXT_MAX = 200  # characters in a note or a label
MARK_RADIUS_MAX_M = 200 * units.NAUTICAL_MILE  # a ring no wider than the chart's widest view


def _mark_point(p: Any) -> dict[str, float]:
    """A point of a mark: {lat, lon} on the chart or {x, y} on the plane, finite numbers."""
    if not isinstance(p, dict):
        raise ValueError("A mark's point is {lat, lon} or {x, y}.")
    keys = ("lat", "lon") if "lat" in p or "lon" in p else ("x", "y")
    try:
        out = {k: float(p[k]) for k in keys}
    except (KeyError, TypeError, ValueError):
        raise ValueError("A mark's point is {lat, lon} or {x, y}, in numbers.") from None
    if not all(math.isfinite(v) for v in out.values()):
        raise ValueError("A mark's point must be a finite place.")
    if keys[0] == "lat" and not (-90.0 <= out["lat"] <= 90.0 and -180.0 <= out["lon"] <= 180.0):
        raise ValueError("A mark's latitude and longitude are out of range.")
    return out


def clean_mark(body: Any) -> dict[str, Any]:
    """A mark as the client sends it, checked and cut to its fields: `kind` (line, ring,
    note), `points` (two for a line, one for a ring or a note, all on one frame),
    `radius_m` for a ring, `text` for a note (and an optional label on a line or a ring).
    ValueError, in words, for anything else."""
    if not isinstance(body, dict):
        raise ValueError("A mark is an object.")
    kind = str(body.get("kind") or "")
    if kind not in MARK_KINDS:
        raise ValueError(f"A mark is a {', a '.join(MARK_KINDS[:-1])} or a {MARK_KINDS[-1]}.")
    raw = body.get("points")
    want = 2 if kind == "line" else 1
    if not isinstance(raw, list) or len(raw) != want:
        raise ValueError(f"A {kind} has {'two points' if want == 2 else 'one point'}.")
    points = [_mark_point(p) for p in raw]
    if len({tuple(sorted(p)) for p in points}) != 1:
        raise ValueError("A line's two ends are on one chart.")
    mark: dict[str, Any] = {"kind": kind, "points": points}
    text = body.get("text")
    if text is not None:
        text = " ".join(str(text).split())[:MARK_TEXT_MAX]
        if text:
            mark["text"] = text
    if kind == "note" and not mark.get("text"):
        raise ValueError("A note wants some words.")
    if kind == "ring":
        try:
            radius = float(body.get("radius_m"))
        except (TypeError, ValueError):
            raise ValueError("A ring wants its radius in metres.") from None
        if not (math.isfinite(radius) and 0.0 < radius <= MARK_RADIUS_MAX_M):
            raise ValueError("A ring's radius is more than nothing and less than 200 miles.")
        mark["radius_m"] = radius
    return mark


def take_marks(world: World, data: dict[str, Any]) -> None:
    """The marks of a save, given back to the World it was taken up into (a replay makes
    none; a checkpoint holds the same). Marks that do not read are left out, not refused:
    the game loads whatever the pencil did."""
    kept = []
    for i, m in enumerate(data.get("chart_marks") or []):
        try:
            mark = clean_mark(m)
        except ValueError:
            continue
        mark["id"] = str(m.get("id") or f"m{i + 1}")
        kept.append(mark)
    world.chart_marks = kept[:MARKS_MAX]


def _next_mark_id(marks: list[dict[str, Any]]) -> str:
    n = 0
    for m in marks:
        tail = str(m.get("id", ""))[1:]
        if tail.isdigit():
            n = max(n, int(tail))
    return f"m{n + 1}"


def mark_routes(driver: Driver) -> APIRouter:
    """The chart's pencil (package 37n):

        GET    /api/marks          {"marks": [...]}: every mark kept with the game
        POST   /api/marks          a mark (`clean_mark`) -> the mark with its id
        DELETE /api/marks/{id}     rub one out
        DELETE /api/marks          rub them all out

    Every change goes to every page on the socket as {"type": "marks", "marks": [...]}."""
    router = APIRouter()

    def changed() -> list[dict[str, Any]]:
        marks = [dict(m) for m in driver.world.chart_marks]
        driver.emit_marks()
        return marks

    @router.get("/api/marks")
    def api_marks() -> JSONResponse:
        with driver.lock:
            return JSONResponse({"marks": [dict(m) for m in driver.world.chart_marks]})

    @router.post("/api/marks")
    def api_marks_add(body: dict[str, Any]) -> JSONResponse:
        try:
            mark = clean_mark(body)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e)) from None
        with driver.lock:
            marks = list(driver.world.chart_marks)
            if len(marks) >= MARKS_MAX:
                raise HTTPException(
                    status_code=400,
                    detail=f"The chart holds {MARKS_MAX} marks; rub some out first.",
                )
            mark["id"] = _next_mark_id(marks)
            driver.world.chart_marks = [*marks, mark]
            changed()
        return JSONResponse(mark)

    @router.delete("/api/marks/{mark_id}")
    def api_marks_remove(mark_id: str) -> JSONResponse:
        with driver.lock:
            marks = list(driver.world.chart_marks)
            left = [m for m in marks if m.get("id") != mark_id]
            if len(left) == len(marks):
                raise HTTPException(status_code=404, detail=f"No mark {mark_id} on the chart.")
            driver.world.chart_marks = left
            return JSONResponse({"marks": changed()})

    @router.delete("/api/marks")
    def api_marks_clear() -> JSONResponse:
        with driver.lock:
            driver.world.chart_marks = []
            return JSONResponse({"marks": changed()})

    return router


# The ship's view a model is shown (package 135, step 9), drawn by the server's painter: the new
# view's from where the station stands in her, the default since the owner's word of 26 December
# 2026 (nudge 809), as the page's is; the new view's from off her alone; or the plain picture, which
# is what a machine that cannot draw the new view gives with the default too.
PICTURE_WEBGL = "webgl"
PICTURE_ORBIT = "orbit"  # the pilot: the same from the page's orbit (the owner, V-g61)
PICTURES = ("plain", PICTURE_WEBGL, PICTURE_ORBIT)
PICTURE_DEFAULT = PICTURE_ORBIT
PICTURE_HELP = (
    "the ship's view a model at a station is shown: orbit, the default (the new view's from where "
    "the model stands in her, or focused on a thing in sight; and, where it asks for the orbit, "
    "from off her, the height and distance fixed), or webgl (the new view's from off her alone, "
    "with the light, the ships in sight, the coast and the sea; package 135, step 9) or plain (her "
    "plain drawing)"
)


def create_app(
    driver: Driver,
    client_dir: Path = CLIENT_DIR,
    *,
    game: str = "FreeSail's browser game (freesail.ui.server)",
    consent_records: Path | str | None = None,
    saves_dir: Path | str | None = None,
    say: Callable[[str], None] | None = None,
    harbour: Any = None,
    hosts: tuple[str, ...] = (),
    canvas: Any = None,
    picture: str = PICTURE_DEFAULT,
) -> FastAPI:
    """The game's app around a driver. `harbour` is the launcher's (`ui.harbour.Harbour`,
    package 59), made here with the game already started when none is given, so that the
    harbour is at `/harbour` whichever way the server was started. The guard (package 115,
    part A; `freesail.ui.guard`) is around the whole of it: the game answers its own page,
    whose mark is `app.state.guard.token`, at its own address (`hosts`, the `--host` given,
    beside localhost and the machine's own names), and the agents' doors by their key.
    `canvas` is the painter's (`freesail.ui.painter`): its own headless browser when none
    is given, a test's stand-in otherwise. `picture` is the ship's view a model is shown, one
    of `PICTURES` (package 135, step 9)."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        driver.start()
        try:
            yield
        finally:
            driver.stop()
            app.state.painter.close()  # its browser stopped with the server
            if app.state.harbour is not None:
                app.state.harbour.close()  # its doors stopped with the server

    # none of FastAPI's own pages of the routes (carried fault 358): `/docs` and `/redoc` run a
    # script from the web at the game's address, where it could read the page's mark and give
    # orders. With no `openapi_url` it adds none of them
    app = FastAPI(title="FreeSail", lifespan=lifespan, openapi_url=None)
    app.state.driver = driver
    guard = guard_app(app, Guard(hosts))
    options: dict[str, Any] = {"game": game, "lockstep": driver.lockstep, "say": say}
    if consent_records is not None:
        options["records_dir"] = consent_records
        # the seat hook's (package 43), kept as words: a path object in the world is a name
        # its checkpoint may not hold, and the save would be refused its checkpoint
        driver.world.consent_records_dir = str(consent_records)
    if saves_dir is not None:
        options["saves_dir"] = saves_dir
    router = agent_routes(
        driver.lock, lambda: driver.world, changed=driver.emit_snapshot, **options
    )
    driver.desk = router.desk  # type: ignore[attr-defined]
    # the director's stand-down gives a station its last word with the clock held (carried
    # fault 519): the desk holds this driver's clock, and is tended by it
    router.desk.clock = (  # type: ignore[attr-defined]
        lambda: driver.hold(by_desk=True),
        lambda: driver.go(by_desk=True),
        lambda: bool(driver.running),
        lambda: int(driver.clock_said),
    )
    driver.on_tend(router.desk.tend_stand_downs)  # type: ignore[attr-defined]
    app.include_router(router)
    app.include_router(shelf_routes(driver.lock, lambda: driver.world))  # package 33d
    app.include_router(mark_routes(driver))  # package 37n: the chart's pencil
    # package 42: the chart and the ship's view for a tool, drawn by the server's own painter
    # from the asking station's own ship (package 135, step 2)
    from freesail.agents import pictures
    from freesail.ui.painter import ORBIT, Painter

    gl = picture in (PICTURE_WEBGL, PICTURE_ORBIT)
    painter = Painter(canvas, gl=gl, orbit=ORBIT if picture == PICTURE_ORBIT else None)
    pictures.set_painter(driver.world, painter)
    app.state.painter = painter

    def taken_up(old: World, new: World) -> None:
        # the harbour's new game (package 59): the painter and the records go with it
        pictures.set_painter(new, painter)
        if consent_records is not None:
            new.consent_records_dir = str(consent_records)

    driver.on_replace(taken_up)
    # the harbour (package 59; spec M7b §21d), at its own path while a game runs
    from freesail.ui.harbour import Harbour, harbour_routes

    if harbour is None:
        harbour = Harbour(
            driver, consent_records=consent_records, saves_dir=saves_dir, started=True
        )
    harbour.client_dir = client_dir
    harbour.page = guard.page  # the harbour's page carries the mark as the game's does
    # the server's folders (package 115, part A): the saves place it was started with and
    # the player's scenarios place as the harbour's settings name it
    from freesail.agents.remote import SAVES_DIR

    driver.places = Places(saves_dir or SAVES_DIR, harbour.scenarios_place)
    harbour.places = driver.places
    app.state.harbour = harbour
    driver.desk.no_game = harbour.no_game  # type: ignore[attr-defined]
    # the address the game was started to answer at, fixed for the life of the server:
    # the harbour reads it where a door is only for a game served to this machine alone
    harbour.served_hosts = tuple(h for h in hosts if h)
    app.include_router(harbour_routes(harbour))

    @app.get("/", response_model=None)
    def index(request: Request) -> Response:
        if not harbour.started:
            # `py -m freesail` with no game yet: the harbour first (the address's mark kept
            # with it, for a device other than this machine)
            from fastapi.responses import RedirectResponse

            query = request.url.query
            return RedirectResponse("/harbour" + (f"?{query}" if query else ""))
        return guard.page(client_dir / "index.html", request.headers.get("host", ""))

    @app.get("/api/ship")
    def api_ship() -> JSONResponse:
        with driver.lock:
            drawing = ship_drawing(driver.world)
            if drawing is None:
                raise HTTPException(status_code=404, detail="This world has no ship file.")
            return JSONResponse(drawing)

    @app.get("/api/sail/{key}")
    def api_sail(key: str) -> JSONResponse:
        """A ship in sight's drawing by the key the snapshot serves her under (package 135,
        step 6), only while she is in sight: her parts and their sizes in her own frame."""
        with driver.lock:
            drawing = viewer_ships.graph_of(driver.world, key, driver.ships_most)
            if drawing is None:
                raise HTTPException(status_code=404, detail="No such sail in sight.")
            return JSONResponse(drawing)

    @app.get("/api/coast")
    def api_coast() -> JSONResponse:
        """The coast in sight from her (package 135, step 7): heights on grids in metres north and
        east of her, an unnamed surface as far as it is in sight, read from the chart's layers
        (`viewer_coast`); her place taken under the lock, the reading made outside it."""
        with driver.lock:
            asked = viewer_coast.what_is_asked(driver.world)
        if asked is None:
            raise HTTPException(status_code=404, detail="This world has no coast to draw.")
        return JSONResponse(viewer_coast.coast_from(*asked))

    @app.get("/api/state")
    def api_state() -> JSONResponse:
        return JSONResponse(driver.snapshot())

    @app.get("/api/chart")
    def api_chart() -> JSONResponse:
        """The captain's chart for the browser (spec M5 §17, the first half; package 32):
        the coast and the features of the world's chart region, fetched once."""
        with driver.lock:
            chart = queries.chart_block(driver.world)
        if chart is None:
            raise HTTPException(status_code=404, detail="This world has no chart region.")
        return JSONResponse(chart)

    @app.get("/api/log")
    def api_log(
        since: int | None = None, until: int | None = None, limit: int = 200
    ) -> JSONResponse:
        with driver.lock:
            events = driver.world.log.since(since) if since is not None else driver.world.log.all()
            if until is not None:
                events = [e for e in events if e.tick <= until]
            # decision 46; and the player's person's reach (package 65, step 4; decision 59)
            events = [
                knowledge.as_the_owner_sees(e)
                for e in events
                if (not for_the_record(e) or knowledge.owners_world_order(e)) and driver.hears(e)
            ]
            events = events[-max(1, min(limit, 5000)) :]
            # each vessel by her key (carried fault 127)
            return JSONResponse(
                [driver.served({"type": "event", "event": event_dict(e)})["event"] for e in events]
            )

    @app.get("/api/director/log")
    def api_director_log() -> JSONResponse:
        """The director's log revealed (spec M7b §6; package 50): asking is the player's
        act, for the record, and the director is told of it."""
        from freesail.agents import director as director_mod

        with driver.lock:
            lines = director_mod.reveal(driver.world, "the player")
            entries = [e.to_dict() for e in director_mod.log_of(driver.world).entries]
        return JSONResponse({"lines": lines, "entries": entries})

    @app.get("/api/director/channel")
    def api_director_channel() -> JSONResponse:
        """The channel between the player and the director as it stands (package 67): his
        words and its answers, for the pane; reading it is no reveal of the log."""
        from freesail.agents import director as director_mod

        with driver.lock:
            return JSONResponse({"lines": director_mod.channel_lines(driver.world)})

    @app.get("/api/save")
    def api_save() -> JSONResponse:
        with driver.lock:
            data = driver.downloaded()
            tick = driver.world.clock.tick
        name = f"freesail-seed{data['seed']}-tick{tick}.json"
        return JSONResponse(data, headers={"Content-Disposition": f'attachment; filename="{name}"'})

    @app.post("/api/order")
    def api_order(body: dict[str, Any]) -> JSONResponse:
        text = str(body.get("text") or "").strip()
        if not text:
            raise HTTPException(status_code=400, detail="An order needs some words.")
        answer = {"type": "event", "event": event_dict(driver.submit(text))}
        return JSONResponse(driver.served(answer)["event"])  # as on the socket: by her key

    @app.post("/api/driver")
    def api_driver(body: dict[str, Any]) -> JSONResponse:
        action = str(body.get("action") or "").lower()
        value = body.get("value")
        try:
            if action == "hold":
                driver.hold()
            elif action == "go":
                driver.go()
            elif action in SPEED_WORDS:
                driver.set_compression(float(value))
            elif action == "tick":
                driver.tick(int(value if value is not None else 1))
            elif action == "standing_orders":
                driver.read_standing_orders(str(value or ""))
            elif action == "save":
                driver.save(str(value or ""))
            elif action == "ease_on_station":  # the instruments' option (package 33d)
                driver.set_ease_on_station(switched_on(value))
            elif action == "follow":  # the drivers follow a hull (package 84, step 10)
                if not follow_allowed(driver.world, driver.follow_on):
                    raise HTTPException(status_code=403, detail=FOLLOW_REFUSED)
                try:
                    driver.follow(str(value or ""))
                except ValueError as e:
                    raise HTTPException(status_code=404, detail=str(e)) from None
            elif action == "look_at":  # the observer's view moved (package 82, item 1)
                try:
                    driver.look_at(str(value or ""))
                except ValueError as e:
                    raise HTTPException(status_code=404, detail=str(e)) from None
            else:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Say hold, go, speed N, tick N, standing_orders BOOK, save NAME or "
                        "ease_on_station on|off to the driver"
                        + (
                            "; follow SHIP or look_at WHERE."
                            if follow_allowed(driver.world, driver.follow_on)
                            else "."
                        )
                    ),
                )
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail=f"'{value}' is not a number.") from None
        with driver.lock:
            # each vessel by her key, as the snapshot's (the lead's nudge 300: a sample open on
            # another hull named her by her id here alone)
            state = sail_keys.served(driver.world, driver.state())
        return JSONResponse(state)

    @app.websocket("/ws")
    async def ws(websocket: WebSocket) -> None:
        await websocket.accept()
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()

        def listener(message: dict[str, Any]) -> None:
            loop.call_soon_threadsafe(queue.put_nowait, message)

        with driver.lock:
            hello = {
                "type": "hello",
                "ship": driver.ship_drawn(),
                "snapshot": driver.snapshot(),
                "log": driver.shown_log(500),
                # the player's pencil on the chart (package 37n), for the chart alone
                "marks": [dict(m) for m in driver.world.chart_marks],
            }
            driver.add_listener(listener)
        try:
            await websocket.send_json(hello)
            receiver = asyncio.ensure_future(_until_gone(websocket, driver, queue))
            try:
                while True:
                    message = await queue.get()
                    if message.get("type") == "closed":
                        break
                    await websocket.send_json(message)
            finally:
                receiver.cancel()
        except (WebSocketDisconnect, RuntimeError):
            pass
        finally:
            driver.remove_listener(listener)

    app.mount("/client", StaticFiles(directory=str(client_dir)), name="client")

    # The page's scripts are revalidated on every load (the owner's finding of 2026-10-18: a
    # new build's viewer drawn by the browser's cached projection.js for hours, the heuristic
    # freshness of a static file with a Last-Modified and no Cache-Control). `no-cache` is
    # not "do not cache": the browser keeps the file and asks whether it changed, which the
    # ETag answers in a few bytes.
    @app.middleware("http")
    async def _revalidate_client_files(request, call_next):  # type: ignore[no-untyped-def]
        response = await call_next(request)
        fresh = ("/", "/index.html", "/harbour")  # the harbour's page too (package 59)
        if request.url.path.startswith("/client/") or request.url.path in fresh:
            response.headers["Cache-Control"] = "no-cache"
        return response

    return app


async def _until_gone(
    websocket: WebSocket, driver: Driver, queue: asyncio.Queue[dict[str, Any]]
) -> None:
    """The socket carries the game to the page and takes nothing from it (package 115,
    part A: it once took orders and driver commands, which no page sent; a door nobody
    used is closed, and the page's orders come by `/api/order` and `/api/driver`). What
    the page might send is read and passed over, so that its going away is seen: then a
    `closed` message on the queue ends the sending loop."""
    try:
        while True:
            await websocket.receive_text()
    except (WebSocketDisconnect, RuntimeError, ValueError, TypeError):
        pass
    finally:
        queue.put_nowait({"type": "closed"})


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------


def say_to_terminal(text: str) -> None:
    """The game's lines about a model's station, on the server's terminal. A model's
    words may hold characters a Windows code page cannot write; they are replaced
    rather than fail the request that carried them. A terminal that is gone (closed while
    the stations had their last word, where the error came before the game's save) stops
    nothing for want of somewhere to say it."""
    with contextlib.suppress(OSError, ValueError):
        try:
            print(text, flush=True)
        except UnicodeEncodeError:
            enc = getattr(sys.stdout, "encoding", None) or "ascii"
            print(text.encode(enc, "replace").decode(enc), flush=True)


def build_world(args: argparse.Namespace) -> World:
    """The server's World from its command line, as the console's (`console.start_world`):
    a save replayed (`--load`), a scenario file (`--scenario`, its orders given later by
    `main`), or the ship, seed, wind and heading."""
    world, _ = start_server_world(args)
    return world


def start_server_world(args: argparse.Namespace) -> tuple[World, Any]:
    """`console.start_world`, and a save's marks on the chart taken up with it (package
    37n): the console draws no chart and leaves them in the file."""
    world, scenario_file = start_world(args)
    if getattr(args, "load", None):
        take_marks(world, replay_mod.load_file(args.load))
    return world, scenario_file


def elsewhere_words(guard: Guard, host: str, port: int, page: str) -> list[str]:
    """The terminal's lines for a device other than this machine (package 115, part A):
    with the server bound beyond the machine itself, the address that carries the game's
    mark, which such a device opens the game at; none when it is bound to the machine."""
    from freesail.ui.guard import _loopback, machine_names

    if _loopback(host) or host == "localhost":
        return []
    name = host
    if host in ("0.0.0.0", "::", ""):
        names = sorted(machine_names(), key=len)
        name = names[0] if names else "this-machine"
    if ":" in name and not name.startswith("["):
        name = f"[{name}]"
    return [
        f"From another device, open http://{name}:{port}{page}?page={guard.token} "
        "(the address carries the game's mark: whoever has it can play this game, so give "
        "it only to a device you trust)."
    ]


def server_parser(description: str = "FreeSail local server") -> argparse.ArgumentParser:
    """The server's command line, which the harbour's launcher (`py -m freesail`) takes
    too (package 59): every flag a control of the harbour's page."""
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument("ship", nargs="?", help="ship file, e.g. data/ships/frigate-36.yaml")
    ap.add_argument("--seed", type=int, help="the seed (default a scenario's, else 1805)")
    ap.add_argument(
        "--time", "--speed", type=float, default=1.0, help="compression, game s per real s"
    )
    ap.add_argument("--load", help="save file to replay and continue from (spec M4 §21)")
    ap.add_argument(UNTIL_FLAG, type=int, default=None, metavar="TICK", help=UNTIL_HELP)
    ap.add_argument(REPLAY_ANYWAY_FLAG, action="store_true", help=REPLAY_ANYWAY_HELP)
    ap.add_argument(
        "--scenario",
        help="a scenario file: ship, start, weather script, orders (spec M4 §19)",
    )
    ap.add_argument("--wind", help="wind as 'FROM_DEG,KNOTS', e.g. 225,15")
    ap.add_argument("--heading", type=float, help="starting heading in degrees")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument(
        "--standing-orders", help="a file of standing orders to give at the start (spec M4 §6)"
    )
    ap.add_argument(
        "--watcher", help="station a watcher: 'fake' for the scripted narrator (spec M4 §12)"
    )
    ap.add_argument(
        "--lockstep",
        action="store_true",
        help="hold the clock while a model's door has the floor (spec M4 §13)",
    )
    ap.add_argument(
        "--ease-on-station",
        action="store_true",
        help="ease the clock to 1x whenever a station is sampled or speaks (package 33d)",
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
    ap.add_argument("--picture", choices=PICTURES, default=PICTURE_DEFAULT, help=PICTURE_HELP)
    ap.add_argument(
        "--business",
        choices=("on", "off"),
        help="the world's business on or off, over the scenario's (package 59; spec M6 §19)",
    )
    ap.add_argument(
        "--director-brief",
        metavar="BRIEF",
        help=(
            "a brief for the director above the game, as 'director: brief' takes it: a "
            "starter's name (data/director/briefs/), a file, or words (package 59; spec M7b §4)"
        ),
    )
    return ap


def prepare_game(args: argparse.Namespace, say: Callable[[str], None] = print) -> World:
    """The server's game from its command line, every step the server has always taken in
    its order (the World, the watcher, the scenario's orders, the standing orders, the
    crewed budget, the director's brief, the player's seat, the book's opening words), the
    lines for the terminal given to `say`. The harbour's new game is made by this too
    (package 59: a game started from the harbour is the server's game)."""
    world, scenario_file = start_server_world(args)
    if getattr(args, "watcher", None):
        station_watcher(world, args.watcher, out=sys.stdout)
    if scenario_file is not None:
        from freesail.world.scenarios import begin, guard_lines

        for line in scenario_file.lines() + guard_lines(world):
            say(line)
        begin(world, scenario_file)
    if getattr(args, "standing_orders", None):
        read_standing_orders(world, args.standing_orders)
    lay_the_starts_crewed(world, args)
    if getattr(args, "director_brief", None):
        for line in give_director_brief(world, args.director_brief, "the player"):
            say(line)
    # the ship the player is aboard (package 82, item 2), then his seat on her: the flag's,
    # else the scenario file's (`stations:`, package 59); `--seat captain` is the captain's
    # prompt, his own, and no seat
    aboard_ship(world, getattr(args, "aboard", None), say)
    seat = player_seat_for(world, args.seat, scenario_file)
    if seat:
        from freesail.agents.seat import seat_player

        seat_player(world, seat, door="browser")
    # package 33c (decision 30): the starter book is a choice; the opening words, on the
    # terminal and as the browser's first driver line, say how to load it or begin with none
    opening = book_words(world)
    say(opening)
    if not args.load:
        world.record_driver("routine", "driver.book", opening)
    if args.load:
        # the road taken and why, in the same words at every door (package 37d)
        for line in loaded_words(world, args.load):
            say(line)
    return world


# What the server exits with when a terminate (or a hang-up, taken as one) ends it
# outside the runner's own handling: the status a shell gives a process a terminate ended.
TERMINATED_STATUS = 128 + 15


# How long the stations are waited for at the owner's exit, in real seconds (judgement: a model's
# reply takes some seconds to a minute; a second Ctrl-C ends the wait at once)
LAST_WORDS_WAIT_S = 120.0

# How long the exit waits for the game to be saved as the stations are stood down, in real seconds
# (a long cruise's save is tens of megabytes and takes some; a bound, that no exit hangs)
LAST_SAVE_WAIT_S = 60.0


def last_words(driver: Any, hurry: threading.Event | None = None) -> bool:
    """The owner ends the game: the clock held, and each station a model holds through the bridge
    told so and given the time to write in its journal (`Desk.ask_last_word`), before the doors
    are closed. Until all have come back or left, `LAST_WORDS_WAIT_S` has gone, or `hurry`.
    Whether any station was asked."""
    desk = getattr(driver, "desk", None)
    if desk is None or not hasattr(desk, "ask_last_word"):
        return False
    asked = desk.ask_last_word()
    if not asked:
        return False
    driver.hold()
    hurry = hurry or threading.Event()
    say_to_terminal(
        f"FreeSail: closing. {asked} station{'s are' if asked > 1 else ' is'} told, and may write "
        f"in the journal first (up to {LAST_WORDS_WAIT_S / 60:g} minutes; Ctrl-C again closes now)."
    )
    until = time.monotonic() + LAST_WORDS_WAIT_S
    before: list[str] = []
    while (left := desk.last_words_awaited()) and time.monotonic() < until:
        if before and left != before:
            say_to_terminal(f"FreeSail: still to come back: {', '.join(left)}.")
        before = left
        if hurry.wait(0.25):
            break
    say_to_terminal(
        f"FreeSail: closing without a last word from {', '.join(left)}."
        if left
        else "FreeSail: every station has had its last word."
    )
    desk.stand_down_asked()
    return True


def keep_what_is_unsaved(driver: Any) -> str:
    """The owner's Ctrl-C where no station was asked, whose standing down saves the game: what has
    been played since the last save is saved first, as the game saves itself (`own_save_path`, and
    never over another game's), and the console says where. It ended without a word, where the
    page's own ending asks first; nineteen minutes of play went (carried fault 605). The save's
    path, or "" for nothing played, nothing unsaved, or a disk that would not take it (said)."""
    folder = getattr(getattr(driver, "desk", None), "saves_dir", None)
    if folder is None:
        return ""
    from freesail.agents.remote import _save_in

    with driver.lock:
        if not driver.world.clock.tick or driver.unsaved(stations_saved=True) is None:
            return ""
        driver.hold()
        try:
            path = _save_in(folder, say_to_terminal, driver.world, "the owner's exit from the game")
        except OSError as e:
            say_to_terminal(f"FreeSail: the game could not be saved to {folder} ({e}).")
            return ""
        if not Path(path).exists():
            return ""
        driver._mark_kept("saved")
        return path


@contextlib.contextmanager
def _last_words_first(app: FastAPI) -> Iterator[None]:
    """While the server runs: the first Ctrl-C gives the stations their last word (`last_words`),
    or with none to ask saves what is not saved (`keep_what_is_unsaved`), and then ends the server
    as it always did; a second ends it at once, the game's save as the
    stations are stood down excepted, which is waited for (VERDICT-50 of the door's reader: a save
    of some seconds was lost to a second Ctrl-C). The runner's own handling is put back after."""
    import uvicorn

    handle = getattr(uvicorn.Server, "handle_exit", None)
    driver = getattr(app.state, "driver", None)
    if handle is None or driver is None:
        yield
        return
    begun, hurry = threading.Event(), threading.Event()
    telling: list[threading.Thread] = []

    def handle_exit(server: Any, sig: int, frame: Any) -> None:
        if sig != signal.SIGINT or begun.is_set():
            hurry.set()
            handle(server, sig, frame)
            return
        begun.set()

        def then_end() -> None:
            # beside the event loop, which goes on answering the stations meanwhile
            try:
                if not last_words(driver, hurry):
                    keep_what_is_unsaved(driver)
            except Exception as e:  # noqa: BLE001  (the exit hangs on nothing of the stations')
                say_to_terminal(f"FreeSail: the exit's own work could not all be done ({e}).")
            finally:
                if not server.should_exit:
                    handle(server, sig, frame)

        telling.append(threading.Thread(target=then_end, daemon=True))
        telling[0].start()

    uvicorn.Server.handle_exit = handle_exit  # type: ignore[method-assign]
    try:
        yield
    finally:
        with _unbroken():
            uvicorn.Server.handle_exit = handle  # type: ignore[method-assign]
            hurry.set()
            for thread in telling:
                thread.join(0.5)
                if thread.is_alive():
                    say_to_terminal("FreeSail: saving the game; a moment.")
                    thread.join(LAST_SAVE_WAIT_S)
                if thread.is_alive():
                    say_to_terminal("FreeSail: the game's save is not done, and is left.")


def run_server(app: FastAPI, host: str, port: int) -> None:
    """The server run until it is asked to end, and the harbour's doors stopped on the way
    out whatever ended it (package 148). The orderly shutdown stops them (the lifespan
    above), but a second Ctrl-C makes the runner leave without it, and a session of a
    command-line agent is in a process group of its own, which the terminal's signal does
    not reach: so the harbour is closed here as well. The terminal's hang-up, where the
    platform has one, is taken as the ask to end, so that a terminal closed stops the
    doors too (but not where the hang-up is ignored already, as under nohup), and the
    closing itself is not cut short by a further signal (`_close_unbroken`). A terminate
    that finds the runner's own handler gone (the runner puts back what it found before
    its cancelled lifespan closes the doors) leaves by an exit, status 143, under which
    the closing here still runs. A server killed outright closes nothing itself: on
    Windows the platform then ends each command-line agent's session with its job (the
    job's limit, `harbour._Job`); elsewhere such a session is left running."""
    import uvicorn

    if threading.current_thread() is threading.main_thread():
        if signal.getsignal(signal.SIGTERM) is signal.SIG_DFL:
            # the runner puts back whatever handler it found before its cancelled
            # lifespan closes the doors (after a second Ctrl-C): were that the
            # platform's own, a terminate or a hang-up then would end the process in
            # the middle of the closing. So it finds this one, which leaves by an
            # exit that the closing below still runs under (the status a terminate
            # gives a shell, 128 + 15)
            signal.signal(signal.SIGTERM, lambda *_: sys.exit(TERMINATED_STATUS))
        hang_up = getattr(signal, "SIGHUP", None)
        if hang_up is not None and signal.getsignal(hang_up) is not signal.SIG_IGN:
            # not where the hang-up is ignored already (a server started under nohup)
            signal.signal(hang_up, lambda *_: signal.raise_signal(signal.SIGTERM))
    try:
        with _last_words_first(app):
            uvicorn.run(app, host=host, port=port, log_level="warning")
    finally:
        harbour = getattr(app.state, "harbour", None)
        if harbour is not None:
            _close_unbroken(harbour)


@contextlib.contextmanager
def _unbroken() -> Iterator[None]:
    """What the exit has still to do, not cut short: the runner has put the platform's own
    handlers back by now, so a further Ctrl-C, a terminate or a hang-up would end the process in
    the middle of it. The three are ignored meanwhile, in the main thread, where alone they can
    be set."""
    names = ("SIGINT", "SIGTERM", "SIGHUP")
    numbers = [getattr(signal, name) for name in names if hasattr(signal, name)]
    held: dict[int, Any] = {}
    if threading.current_thread() is threading.main_thread():
        while len(held) < len(numbers):
            try:
                for number in numbers:
                    if number not in held:
                        held[number] = signal.signal(number, signal.SIG_IGN)
            except KeyboardInterrupt:  # one that came before it was ignored: go on
                continue
    try:
        yield
    finally:
        for number, before in held.items():
            signal.signal(number, before)


def _close_unbroken(harbour: Any) -> None:
    """The harbour closed, and the closing not cut short (`_unbroken`), which would leave a
    session running. It is bounded (`harbour.CLOSE_WAIT_S`); a line says so where a door is
    still open, since the console would otherwise seem to hang."""
    with _unbroken():
        if any(door.running for door in getattr(harbour, "doors", {}).values()):
            # a console that is gone (a dead pipe, a terminal closed) must not stop the
            # closing for want of somewhere to say so
            with contextlib.suppress(OSError, ValueError):
                print("FreeSail: stopping the doors still open; a moment.", flush=True)
        harbour.close()


def main(argv: list[str] | None = None) -> int:
    args = server_parser().parse_args(argv)

    import uvicorn  # noqa: F401  (missing, said before a game is made; run in `run_server`)

    world = prepare_game(args)
    driver = Driver(
        world,
        compression=args.time,
        lockstep=args.lockstep,
        ease_on_station=args.ease_on_station,
        free_running=args.free_running,
        follow=args.follow,
    )
    app = create_app(
        driver,
        game=f"FreeSail's browser game (freesail.ui.server on port {args.port})",
        consent_records=args.consent_records,
        saves_dir=args.saves,
        say=say_to_terminal,
        hosts=(args.host,),
        picture=args.picture,
    )
    app.state.harbour.game_url = f"http://localhost:{args.port}"  # the doors' address
    print(f"FreeSail server. Seed {world.seed}. Open http://{args.host}:{args.port}/")
    for line in elsewhere_words(app.state.guard, args.host, args.port, "/"):
        print(line)
    print(
        f"A model's door connects to http://localhost:{args.port} (docs/agents/Harness.md)"
        + (
            "; the clock waits for it (--lockstep)."
            if args.lockstep
            else "; the clock runs free of it (--free-running)."
            if args.free_running
            else "; the clock slows to 1x while a model's sample is open (the pace rule)."
        )
    )
    run_server(app, args.host, args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
