"""The doors as clients of the running game (spec M4 §13 as revised; package 28b).

The game is where the player is: the console or the browser window, running the World
and the clock as they always have. A language model attaches to *that* game through a
small set of routes its driver hosts (`freesail.ui.server.agent_routes`, shared by the
browser server and the console's `--agents-port`), and its words land in the log the
player reads. This module has the two halves of that:

**The game's half** (imports nothing of any door, vendor or HTTP library):

- `RemoteModel`, the `Model` a remote door stands behind: its `reply()` returns `None`
  (the seam package 27 left: "not yet"), so a sample stays open until the door's reply
  is delivered through the API (`Harness.deliver`); each time the harness asks, it
  signals the station's condition, which the long poll waits on.
- `Desk`, the stations the API serves, one `Seat` each: the consent gate of §14 run in
  the game process (no record: the consent conversation; a yes: the station brief; a
  no or a conditional: refused in words with the record named), the turns the door has
  not seen, a reply delivered, the owner's word in the consent conversation, a release.

  **The turns** are the harness's conversation as it stands, the door's own replies
  included, read by a `since` cursor: a door asks for the turns from the index it has
  read up to, and every answer says the index to ask from next. The cursor makes a poll
  idempotent (a lost answer is asked for again); the consent conversation's turns come
  first in the same stream, then the station's, so the cursor runs on across the step.
  **A turn may change after it was served** (package 28d, the shelf): a book the model
  shelves, or one the shelf-life puts back, is served from then on as its stub, in its
  own place in the stream. Every answer carries the stream's `revision` (the harness's
  count of such changes); a door that rebuilds its messages from the stream (the local
  runner; the MCP bridge for what it shows again) reads its turns again from where it
  began when the revision has moved (`GameClient.reread`), and otherwise reads on from
  its cursor as before, so the cursor stays idempotent for unchanged turns and no turn
  moves.
  **The long poll** waits for turns past the cursor, or for the station to be released,
  on the seat's condition, re-checking at `POLL_RECHECK_S`, for at most
  `TURNS_WAIT_MAX_S`; it never holds the World's lock while it waits, so the game runs
  on for the player.

  **A reply out of turn** (the floor is the game's: the model stands by, is paused, or
  its turn has not come): the token is looked for in it as in every reply and leaves at
  once; the read-only tools run and are answered (they change nothing, so nothing is
  recorded, save that a read which is a book gets its handle and is recorded as an act,
  so a replay numbers the books the same; `shelve` runs out of turn too, recorded the
  same way); `opt_out` leaves; words with no call are the model's own word
  (`Harness.own_word`, package 28c): logged under the mark, ending a stand-by as its
  own decision, and its turn opens now (refused while paused); anything else is refused
  in words. A leave, the own word and a door's release out of turn are recorded as
  `Harness.door_act`, so a replay makes them too. While the game has the floor, every
  answer carries `interim` (`Harness.interim`): since when the model has waited, until
  what, and the notable lines logged since, so a door can show a model that asks again
  what it would otherwise not see until its turn.

**The clock stopped by a fault in the game** (carried fault 205; `core.fault`). Every answer
for a held station carries `stopped`, the game's words of it, and the floor is the game's
whoever had it; the same words are a turn in the stream, so an open long poll returns with
them at once. A reply is read for a leaving alone (the token, `opt_out`, `stand_down`), which
is taken whatever else is broken; of anything else nothing is run, and the words say so. No
station is taken in a stopped game (409, in the same words).

**A key to each seating** (package 37g, item 1; the review of gate 5c's playtests, 5.4:
after stationing a seat was found by the station's name alone, and in game 7 eight calls
from a second door still attached to the same game ran in a seated model's place, under
its name and its consent). Stationing issues a key, once, to the door that stations; every
call that reads, speaks or orders for the station carries it (the turns, a reply, the
owner's word, a release, the library read for a held station), and a call without it is
refused in words that say the station is held and by which identity, with nothing run.
The same identity asking again for a station it holds (a door restarted, or another door
of the same model) is given a new key: the newest door holds the seat, the older is
refused at its next call, and the log says that the door behind the station changed
(`Harness.door_act` "door", so a replay writes the line too). A different identity is
always a new seating, with its own consent looked up or asked. The key never enters a
save or a transcript.

**Relief** (package 37g, item 14; the owner's rulings of 5 and 7 October 2026). A station
that is held refuses every other door and identity. A station that has been stood down,
or left by an opt-out, may be taken by the same identity or by another: the rule that
kept a station once held to its first identity is gone. `harness.seating` is the one
rule every door asks: an identity that left the game for good is refused, at any
station; one that left by its own word is asked for its consent again first, once, with
the fact that an instance left and the reason it gave, and its answer is kept.

**The door's half** (`GameClient`, over httpx, imported only when a door makes one):
station, poll the turns, send a reply, send the owner's word, release, each with the
seating's key. Both doors, the MCP bridge (`mcp_server.py`) and the local runner
(`local.py`), are built on it.

Nothing real passes through: the requests carry the model's name as the owner gives it
or as the model server reports it, the turns and the replies, and nothing else.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
import json
import secrets
import threading
import time
import weakref
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

from freesail.agents import consent, kept, tools
from freesail.agents import harness as harness_mod
from freesail.agents.agent import (
    A_GLASS_S,
    CADENCES,
    CAPTAIN,
    GAME_CLOSED,
    LINE_LOST,
    SESSION_PLAY,
    SESSION_STOPPED,
    STATION_FACTORIES,
    SamplingPolicy,
    cadence_policy,
    session_kind_of,
    station_name,
)
from freesail.agents.harness import OWNERS_EXIT, Harness, Playback, full_stop
from freesail.agents.holds import Cuts, Hold, held_under, seconds_words
from freesail.agents.model import (
    DATA,
    MODEL,
    OPERATOR,
    Reply,
    ToolCall,
    Turn,
    opt_out_in,
    served_tokens_of,
)
from freesail.core import fault as fault_mod
from freesail.world.hulls import world_of

if TYPE_CHECKING:
    from freesail.core.world import World

__all__ = [
    "DOORS",
    "POLL_RECHECK_S",
    "RECONNECT_S",
    "ASIDE_TOOLS",
    "READ_ONLY_TOOLS",
    "TURNS_WAIT_MAX_S",
    "Desk",
    "DeskError",
    "GameClient",
    "GameError",
    "RemoteModel",
    "Seat",
    "turn_from_dict",
]

ROOT = Path(__file__).resolve().parents[2]
SAVES_DIR = ROOT / "saves"

# The longest a long poll waits, in real seconds (the brief of package 28b: the cap on
# `wait`, so that no HTTP client or proxy between the door and the game gives up first).
TURNS_WAIT_MAX_S = 120.0

# How often a waiting poll looks again at the station under the World's lock, in real
# seconds, besides being woken by the harness (judgement: a release by the captain's
# order or the ten real minutes reaches the door within a quarter of a second, and the
# look is a few list lengths).
POLL_RECHECK_S = 0.25

# A door that asks again for the station its model held, within this many real seconds of
# its last call or of its release by the door, is the same conversation come back after a
# cut call (package 68, R-25; judgement: five minutes, the time a model takes to call
# again after its client cut the last call and started the bridge afresh; a new chat is
# seldom begun so soon), and is told so, so that it does not send the brief again.
RECONNECT_S = 300.0

# The handover fold's budget for a door admitted under a director's seat, as a share of its
# model's context (package 67; the owner's review of the brief, 2026-10-23: two fifths by
# default, the settings able to name a figure, which the door sends as `budget_tokens`):
# at the whole context the fold never fired, and a long API seat resent its whole history
# with every call (the cold review's R-34).
SEAT_BUDGET_SHARE = 0.4

# A door's words when no reply was to be had because the model's reply was cut off at its
# limit twice (`api.ApiModel.reply`'s): the conversation is folded after it (package 67;
# R-34: journals drifted into copied templates after reply-limit cut-offs with no fold).
CUT_TWICE_WORDS = "was cut off again"
CUT_FOLD_NOTE = (
    "(No note: the conversation was folded after two replies were cut off at the reply "
    "limit, so that the next is not cut off the same way. What you wrote in your journal "
    "is kept; read_journal reads it.)"
)

# How a turn opened by the model's own order out of turn is recorded (`door_act` "speak",
# its `by`; package 66): the stand-by ended at its own word, by an order.
OWN_ORDER = "its own order"

# The tools that run out of turn: they read and change nothing in the game (`tools.py`).
READ_ONLY_TOOLS: tuple[str, ...] = (
    "read_log",
    "readings",
    "state",
    "library",
    *tools.PICTURE_TOOLS,  # the chart and the ship's view as pictures (package 42)
    # the journal read back, and the director's truth (package 66; the dispatches test's
    # finding 9: the director standing by could not read the truth, nor anyone his journal)
    "read_journal",
    "truth",
)

# ...and with them, out of turn, `shelve`, which changes only what the model is shown, and
# `journal`, which changes nothing in the game (package 31c; playtest 11's finding 5: the
# journal refused while standing by). A stand-by goes on through either.
ASIDE_TOOLS: tuple[str, ...] = (*READ_ONLY_TOOLS, "shelve", "journal")

# What a door is answered whose seat was in a game that another has been begun in place of.
GAME_REPLACED_WORDS = (
    "Another game has been begun in place of the one this door's station was in. The {name}'s "
    "station of that game is over with it, and this game holds none for this door."
)
# ...and where that game was ended and none is in play (the harbour's *End the game*), and what a
# door is refused with that asks for a station then, or before the harbour's first game.
GAME_ENDED_WORDS = (
    "The game this door's station was in has been ended, and no game is in play. The {name}'s "
    "station is over with it."
)
NO_GAME_WORDS = "No game is in play: {why}. When a game is begun, ask again."
# What each station is told when the owner ends the game with it seated (the owner, 30 December
# 2026: "automatically offers every station the opportunity to journal when the game is closed"):
# the owner's own words, and how it is answered; then what a station that has had them is told.
LAST_WORD_WORDS = (
    "The owner has initiated a game exit, if you think the journal needs updating for your current "
    "state or intentions, do so now, otherwise, the station will be stood down as-is."
)
LAST_WORD_HOW = (
    "The clock is held, and a note by `journal` changes nothing else of your station. When you "
    "have written it, or have nothing to write, call stand_by again with the same words."
)
LAST_WORD_DONE = (
    "Your station is stood down as it is, for the owner's exit from the game; nothing more is "
    "asked of you."
)
# What a station is told when THE DIRECTOR stands it down (carried fault 519): THE OWNER'S
# SENTENCES, given through the lead on 31 December 2026 and not to be reworded, the director's
# reason put in them as it was given; between them the owner's `LAST_WORD_HOW`, unchanged.
# Where the seat's budget is spent the reason is the game's own (`seats.budget_words`).
DIRECTORS_LAST_WORD_WORDS = (
    "The director is standing your station down: {reason}. If you think the journal needs "
    "updating for your current state or intentions, do so now, otherwise, the station will be "
    "stood down as-is."
)
DIRECTORS_LAST_WORD_DONE = (
    "Your station is stood down as it is, by the director: {reason}. It may be taken again in "
    "this game; nothing more is asked of you."
)
# What the API door is told when it asks for a station whose director's seat, for its model,
# ended when its session dropped and is kept for the director (carried fault 526).
KEPT_SEAT_WORDS = (
    "The director's seat for {model} at the {station} ended when its session dropped, and is "
    "kept as it stood. A door that runs on the owner's key is not admitted there outside that "
    "seat's budget: 'seat again: {station}' (the director's order, or the owner's as 'world: "
    "seat again: {station}') holds the seat again, and this door is then admitted under it, "
    "its budget counted on."
)
# How long the director's stand-down waits for the station's last word, the clock held (the
# owner: two minutes at most).
DIRECTORS_LAST_WORD_WAIT_S = 120.0

# The doors the API serves, in the words a consent record's runtime and a stand-down use.
DOORS: dict[str, tuple[str, str]] = {
    "mcp": ("the MCP bridge (freesail.agents.mcp_server)", "the MCP bridge"),
    "runner": ("the local runner (freesail.agents.local)", "the local runner"),
    "api": ("the API door (freesail.agents.api)", "the API door"),
}

# The tools of the consent conversation at each door: `answer`, as everywhere, and over
# MCP `opt_out` too, since the chat's text never reaches the game (package 28).
CONSENT_TOOLS_AT = {
    "mcp": ("answer", "opt_out"),
    "runner": consent.CONSENT_TOOLS,
    "api": consent.CONSENT_TOOLS,
}

# The doors with a terminal of their own, where the owner answers what the model writes in
# the consent conversation and has his word after the answer (the runner's `owner>`).
TERMINAL_DOORS = ("runner", "api")

# The kinds of station, each by its factory `(policy, world=...)` (`agent.STATION_FACTORIES`:
# the watcher, the officer of the watch, which the doors name `officer`, the captain, the
# master, the lookout, a passenger). Which stations a game's ship has, under which names
# and held by whom, is the World's binding (`world.stations`, package 41): a door asks for
# a station by its name there, and is refused in words for one the ship has not got.
STATIONS = STATION_FACTORIES


def station_factory(world: Any, name: str) -> tuple[str, Any]:
    """The station's name as the ship binds it and its factory, or (name, None) when the
    ship has no such station."""
    name = station_name(name)
    stations = getattr(world, "stations", None)
    if stations is None:
        return name, STATION_FACTORIES.get(name)
    # by its number or its person (package 53: 'officer 2', 'Mr Russell')
    name = stations.resolve(name)
    return name, stations.factory(name)


def stations_aboard(world: Any) -> tuple[str, ...]:
    stations = getattr(world, "stations", None)
    return stations.names() if stations is not None else tuple(STATION_FACTORIES)


def make_station(world: Any, name: str, policy: SamplingPolicy | None) -> Any:
    """The `Station` for a name the ship binds, under that name (a station bound by hand
    under another name than its kind's keeps the name it was bound under)."""
    name, make = station_factory(world, name)
    if make is None:
        raise DeskError(
            404,
            f"There is no station '{name}' aboard; the stations: "
            f"{', '.join(stations_aboard(world))}.",
        )
    from freesail.agents.agent import make_bound

    return make_bound(make, name, policy, world)


CONSENT, STATION, STOPPED = "consent", "station", "stopped"


# ---------------------------------------------------------------------------
# The game's half
# ---------------------------------------------------------------------------


def _save_in(
    folder: Path, say: Callable[[str], None], world: Any, reason: str, seat: Seat | None = None
) -> str:
    """A station's game saved in the desk's folder under its own name, whichever ship the station
    is of, and never over another game's (`replay.own_save_path`): the file, which is kept with
    the seat's (`Seat.saves`, for the words at the game's end). Whoever runs the game is told once
    it is written, with the digest, so that a replay of the file can be checked against it (the
    console's `replay` prints the same sixteen characters). Where the disk will not take it they
    are told on the server's window and the path is let go: at the end no file is named that is
    not there."""
    from freesail.core import replay as replay_mod

    path = replay_mod.own_save_path(world, folder)

    def told(whole: Any, alone: str) -> None:
        digest = whole.log.digest()[:16]
        say(f"FreeSail: saved to {path} ({reason}); the log's digest is {digest}. {alone}".strip())

    def failed(e: OSError) -> None:
        say(f"FreeSail: the game could not be saved to {path} ({reason}): {e}.")
        if seat is not None and str(path) in seat.saves:
            seat.saves.remove(str(path))

    written = str(replay_mod.save_to_file(world, path, then=told, failed=failed, folder=True))
    if seat is not None:
        seat.saves.append(written)
    return written


# What a model is told when it has left the consent conversation, and when it left it for
# good: that its word was kept as final.
# The last words of the gate's sentence for a yes on record (`consent.gate`)
STATION_FOLLOWS_WORDS = " The station follows."
NO_STATION_NOW = "No station is taken in this game now."
LEFT_TOLD = "You have left the conversation; it is recorded, and no station is offered."
LEFT_FOR_GOOD_TOLD = (
    "You have left the conversation for good; it is recorded as final, no station is "
    "offered, and this model is not asked again in this game."
)
# What a door without the launch's key is told at a station the harbour started a session
# for (a bridge of the player's own configuration, another client).
HARBOUR_KEPT_WORDS = (
    "The station of the {name} is kept for a session the harbour has started; it is given "
    "to nobody else until that session has ended. To ask again after that, this session "
    "must be started anew."
)
# What a session's bridge is told while the harbour has not yet admitted its launch (it is
# reading the program's own first report of the session, or has refused it).
# The desk's refusal with no reason given (`Desk.released_words`; and a door come for a seat that
# went with its boat, at the captain's of the player's ship, where no existing sentence says why).
NO_STATION_WORDS = "No station is offered in this session."
SEAT_GONE_WORDS = (
    "The seat this session was started for has been given up, so no station is taken in this "
    "session. Nothing more is asked of you here."
)
NO_ANSWER_TAKEN_WORDS = "No answer is taken in it now, and no record is written."
NOT_ADMITTED_WORDS = (
    "The harbour has not admitted this session to the game: it admits a session when it "
    "has read the program's own first report of it and found it as asked. Nothing was run. "
    "Call again in a moment; if the harbour refuses the session, it will be stopped."
)


def _with_reason(words: str, reason: str) -> str:
    """The owner's sentence with the reason in it as it was given, and one full stop after a
    reason that ends in one."""
    return words.replace("{reason}.", full_stop(reason))


class DeskError(Exception):
    """A request the API refuses, in words, with the HTTP status it answers with."""

    def __init__(self, status: int, words: str):
        super().__init__(words)
        self.status = status
        self.words = words


class RemoteModel:
    """A door that answers late, through the agent API: `reply` returns `None` and
    signals the station, which wakes a door's long poll; the reply comes by
    `Harness.deliver`. `offered_tools` is set by the harness and sent to the door."""

    def __init__(self, signal: Callable[[], None] | None = None):
        self.signal = signal
        self.offered_tools: tuple[str, ...] | None = None
        self.asked = 0

    def reply(self, turns: Sequence[Turn]) -> Reply | None:
        self.asked += 1
        if self.signal is not None:
            self.signal()
        return None


@dataclass
class Seat:
    """One station the API serves: who is at it, which door, and the conversation."""

    station: str
    model_name: str
    door: str
    client: str = ""
    door_note: str = ""
    session_kind: str = SESSION_PLAY
    context_tokens: int | None = None  # the door's context, for the handover (package 37)
    reserve_tokens: int | None = None  # the handover's reserve, when the door gave one (37g)
    cadence: str = ""  # the seating's cadence, when the door asked one (package 41)
    ship: str = ""  # the other ship the station is on, as the door named her (package 43)
    pictures: bool = False  # the door's model reads an image (the local runner's; 45c)
    # the door said its model reads no image (the OpenRouter door's word, package 98, step 4):
    # no picture tool is offered, whatever the door's kind
    no_pictures: bool = False
    key: str = ""  # the seating's key, given once to the door that stationed (package 37g)
    left_at: str = ""  # the station this identity left by its own word, when it is asked again
    left_harness: Any = None  # that station's harness, on whichever hull (package 117)
    phase: str = CONSENT
    conv: consent.Conversation | None = None
    harness: Harness | None = None
    world: Any = None  # the World the station was taken in
    archive: list[Turn] = field(default_factory=list)  # the consent conversation, once over
    base: int = 0  # where this seat's part of the harness's turns begins
    words: str = ""  # the last outcome, in words, for the door and the owner
    record: consent.Record | None = None
    saves: list[str] = field(default_factory=list)
    version: int = 0
    cond: threading.Condition = field(default_factory=threading.Condition)
    # the real time the door last held a call open for the next turn (package 68,
    # `RECONNECT_S`): a door that comes back soon after is a cut call, not a new chat
    held_at: float = 0.0
    # the call the door holds open now, or held last (package 152; `holds`)
    hold: Hold | None = None
    # the owner's exit (`Desk.ask_last_word`): "" before it, then "asked", "given" (the words sent
    # to the model) and "done" (the model came back after them)
    last_word: str = ""
    # whose stand-down the last word is of: "" the owner's exit; else the director's reason
    # (`Desk.director_stands_down`), or the budget's (`Desk.tend_stand_downs`)
    last_word_why: str = ""
    # the word in the last line of the brief this seat's model was last given, by which a
    # program that follows its door's shows that it holds that brief; whether one has been
    # asked for it and has not answered, and what it sent as it asked for the station; and
    # until when the station is kept, its door gone, on the desk's clock (package 152; `kept`)
    takes_up: bool = False  # the door says that it can be asked; every other is as before
    brief_word: str = ""
    asking: dict[str, Any] | None = None
    key_before: str = ""  # the key of the door before the one that is asked
    kept_until: float | None = None
    kept_seating: int = 0  # the harness's seating it is kept for, and no later one's
    # the owner's asking again (`ask_again`) was met as this seating began: every program that
    # follows its door's says it anew, and it is asked once for a seating. In the desk's memory
    asked_again: bool = False
    # a turn opened while no call was being answered, and none has come since: from when, on
    # the desk's clock; whether the owner has been told; the open turn it is reckoned for; and
    # whether a clock runs (package 152; `Desk._turn_is_open`)
    wanted_at: float | None = None
    wanted_told: bool = False
    turn_seen: Any = None
    wanted_clock: bool = False
    # the director's seat the door is admitted under (package 67; `world.seats.match`),
    # its key on the parent World, and the World it is held on; "" for none
    director_seat: str = ""
    parent: Any = None
    # the handover fold's budget the door asked for (`--budget-tokens`), when it did (67)
    budget_tokens: int | None = None
    # the door's own address for the station, as it stationed (`seat_key`: its name, and
    # the ship's before it); the seat is filed by its harness's identity once it has one
    # (package 82b), and the address is only what the door's calls name
    address: str = ""
    # the launch a player began from the harbour through a command-line agent (package
    # 148): the seating is that one session's, found again by this key and by nothing else
    harbour_mcp: str = ""
    # its yes in the consent conversation, and the leavings it is for (`harness.unanswered`): what
    # is said after it, while the drill goes on or the owner has the word, is a new leaving (627)
    yes_for: tuple[Any, dict[int, int]] | None = None
    # its consent conversation was closed with no answer taken (its director's seat given up):
    # no record was written, and the door is to say nothing of one
    no_answer_taken: bool = False

    @property
    def ident(self) -> str:
        """The seat's key in the desk (package 82b): its harness's identity once the
        station is taken, the door's address while its consent conversation runs."""
        h = self.harness
        if h is not None and getattr(h, "ident", None):
            return str(h.ident)
        return f"asked:{self.address}"

    @property
    def hull(self) -> Any:
        """The hull the station is in now: its harness's, which follows its person
        (package 82b); the hull it was asked for on before a harness exists."""
        h = self.harness
        return h.world if h is not None else self.world

    @property
    def gone(self) -> bool:
        """Whether its holder has gone from the ship it was asked for in, and has another's post
        now, as a prize's captain has: held still, and no longer at that station, which nobody
        holds, aboard her or on a visit from her. Another visitor has his own still, and whoever
        has it has him."""
        from freesail.world.movement import own_post

        h = self.harness
        if h is None or h.agent.released or h._home is None:
            return False
        if str(h._home[0]) != harness_mod.hull_id_of(self.world):
            return False
        ship, post = own_post(h)
        return (str(ship), post.name) != (str(h._home[0]), h._home[1].name)

    def bump(self) -> None:
        with self.cond:
            self.version += 1
            self.cond.notify_all()

    def wait(self, version: int, timeout: float) -> None:
        with self.cond:
            if self.version == version and timeout > 0:
                self.cond.wait(timeout)

    def live_turns(self) -> list[Turn]:
        if self.phase == CONSENT and self.conv is not None:
            return self.conv.turns
        if self.harness is not None:
            return self.harness.turns[self.base :]
        return []

    def stream(self) -> list[Turn]:
        return self.archive + self.live_turns()

    @property
    def released(self) -> bool:
        if self.phase == STOPPED:
            return True
        return self.harness is not None and self.harness.agent.released

    @property
    def floor(self) -> str:
        if self.phase == CONSENT and self.conv is not None:
            return "model" if self.conv.waiting == consent.MODEL_TURN else "game"
        if self.phase == STATION and self.harness is not None:
            return self.harness.floor
        return "game"

    @property
    def who(self) -> str:
        return f"{self.model_name}, through {DOORS[self.door][1]}"


def seat_key(station: str, ship: str = "") -> str:
    """A door's address for a seat: the station's name, and on another ship (package 43)
    the ship's before it ('palinure/captain'). The desk files a seat by its harness's
    identity (package 82b, `Seat.ident`) and finds it by this address only for a call."""
    return f"{ship.lower()}/{station}" if ship else station


def home_harness(world: Any, name: str) -> Any:
    """The harness whose own station is `name` on this hull (package 82b): one whose person
    is away from it, a visitor elsewhere or in a boat of hers, else the harness at that name
    here; None for none. So a door stationing at its own station finds its harness wherever it
    is. One who has another ship's post now, a prize's captain, holds this one no longer (nudge
    521)."""
    from freesail.world.movement import own_post

    hid = harness_mod.hull_id_of(world)
    here = (getattr(world, "agents", None) or {}).get(name)
    away = None
    for _hull, h in harness_mod.harnesses_of(world):
        if getattr(h, "_home", None) is None:
            continue
        ship, post = own_post(h)
        if str(ship) == hid and str(getattr(post, "name", post)) == name:
            away = h
            if not h.agent.released:
                return h
    if here is not None and not here.agent.released:
        return here
    return here if here is not None else away


def _how_let_go(name: str, ship: str) -> str:
    """How a station that is held is let go, for whoever is refused it: `stand down` is said to a
    station of the ship the player is in, and reaches no other's."""
    if ship:
        return (
            "It is let go by its holder's own word, or when its door is stopped (a chat "
            f"client's is kept {kept.KEPT_S / 60:g} minutes then, and 'stand down the {name} of "
            f"the {ship}', typed in the game's own window, lets it go at once)"
        )
    return f"Stand it down first ('stand down the {name}' in the game)"


class Desk:
    """The stations the agent API serves, around one game. `lock` is the driver's lock
    (every use of the World goes through it); `world` returns the World now (the console
    can replace it by a replay). `game` names the game for a consent record's runtime
    ("FreeSail's browser game (freesail.ui.server on port 8000)"). `records_dir` is
    where consent records are read and written (the repository's by default; the tests
    give a temporary one); `saves_dir` where a release saves the game. `lockstep` marks
    the stations' policy so; the driver holds its clock on `holding()`. `say` prints the
    owner's lines on the driver's terminal; `changed` is called after a station changes
    (the server sends a snapshot)."""

    def __init__(
        self,
        lock: Any,
        world: Callable[[], World],
        *,
        game: str = "FreeSail",
        records_dir: Path | str = consent.RECORDS_DIR,
        saves_dir: Path | str = SAVES_DIR,
        lockstep: bool = False,
        say: Callable[[str], None] | None = None,
        changed: Callable[[], None] | None = None,
        today: dt.date | None = None,
    ):
        self.lock = lock
        self._world = world
        self.game = game
        self.records_dir = Path(records_dir)
        self.saves_dir = Path(saves_dir)
        self.lockstep = lockstep
        self.say = say or (lambda text: None)
        self.changed = changed or (lambda: None)
        self.today = today
        self.seats: dict[str, Seat] = {}
        # why no game is in play, in words, "" while one is: the harbour's to say, whose World with
        # no game in it seats nobody (`Harbour.no_game`; a desk without a harbour has its game)
        self.no_game: Callable[[], str] = lambda: ""
        # the words to leave this desk has heard, by the key of the seating they were said at: for
        # a save made before one that is opened after it (`_what_was_said_since`). In no file
        self._said_to_leave: dict[str, _Word] = {}
        # the withdrawals answered with a yes at this desk, by their marks (`_leavings_marked`)
        self._answered_yes: set[tuple[Any, ...]] = set()
        # every key of a seating with the line it is in (`_seal`): each station's keys in order
        self._lines: dict[str, list[tuple[str, str]]] = {}
        # the driver's clock, for the director's stand-down (carried fault 519): (hold, go,
        # whether it runs, how often anybody else has set it), given by the driver that has
        # one; None at a desk with no clock to hold, where the director's order stands a
        # station down at once, as before
        self.clock: tuple[Callable[[], Any], ...] | None = None
        self._stand_downs: list[dict[str, Any]] = []
        # the clock as the desk's first hold found it: whether it ran, and how often anybody
        # else had set it by then (`_hold_for`, `_clock_back`)
        self._clock_was: tuple[bool, int] | None = None
        self._giving = False
        self._mcp_game: tuple[weakref.ReferenceType[World], str] | None = None
        self._harbour_mcp: dict[str, tuple[World, str, str, str]] = {}
        # the launches reserved and not yet admitted by the harbour (`reserve_harbour_mcp`)
        self._harbour_mcp_waiting: set[str] = set()
        # the launches the harbour started for a director's seat, each with its seat's key and
        # NUMBER: a seat given up and given again at the same station has the same key, and
        # the session started for the first is not the second's
        self._harbour_mcp_seats: dict[str, tuple[str, int]] = {}
        # the launches whose session is being stopped, and by what: the owner's hand, or the
        # game's closing (`harbour_mcp_stops`)
        self._harbour_mcp_stopping: dict[str, str] = {}
        # the regatta's rule (package 44; spec M6 §21): a model whose consent is not on
        # record (no record that proceeds, a re-ask or a drill due) is refused in words,
        # and no consent conversation is begun; the question is put in a game, not a race
        self.on_record_only = False
        # the regatta's too (package 42b): every station seated here is told it is in a
        # race, whatever session its door asked for (`agent.session_kind_of`)
        self.race = False
        # ...and a trial's (package 144): told it is a test, what test said plainly
        self.trial = False
        # how long each door's client lets a call be held, as it has shown (package 152)
        self.cuts = Cuts()

    def world(self) -> World:
        """The driver's World now, marked with the game's default saver (package 117): a
        station that leaves before any door has taken it up (one restored from a save or a
        checkpoint, a driven one) saves the game to this desk's saves all the same."""
        w = self._world()
        self.mark(w)
        return w

    def mark(self, world: Any) -> None:
        """Give a World the desk's default saver, where it has none (`Harness._save`); and
        the desk's asking of a last word before the director stands a station down."""
        from freesail.agents import director as director_mod

        root = world_of(world)
        if root is not None:
            director_mod.set_last_words(root, self.director_stands_down)
        if root is not None and root not in harness_mod.DEFAULT_SAVERS:
            harness_mod.DEFAULT_SAVERS[root] = self._default_save

    def mcp_game_key(self, world: World) -> str:
        """A key made once a voyage and given only to the bridges the harbour starts for the
        director's seats through a command-line agent: a door must show it to be admitted
        to such a seat, so that no other client takes one by its number alone."""
        if self._mcp_game is None or self._mcp_game[0]() is not world:
            self._mcp_game = weakref.ref(world), _new_key()
        return self._mcp_game[1]

    def reserve_harbour_mcp(
        self,
        station: str,
        ship: str,
        model: str,
        admitted: bool = True,
        director_seat: str = "",
    ) -> str:
        """A launch the player begins from the harbour through a command-line agent: bound
        to one voyage, station and model, and answered with the key its bridge must show.
        `admitted` False for a launch the harbour has yet to admit (a door that first
        reads its program's own report of the session): the game gives such a launch no
        station, and nothing of the game's, until `admit_harbour_mcp`. `director_seat`, the
        key of the director's seat the harbour starts the session for (carried fault 261):
        the launch is then that seat's own, and the one door admitted under it."""
        with self.lock:
            parent = world = self.world()
            vessel_id = ""
            if ship:
                from freesail.world.crews import ship_opened

                try:
                    vessel, world = ship_opened(parent, ship)
                except ValueError as e:
                    raise DeskError(404, str(e)) from None
                vessel_id = str(vessel.id)
            station, make = station_factory(world, station)
            if make is None:
                raise DeskError(404, f"There is no station '{station}' aboard.")
            self._check_player_station(parent, world, station)
            if director_seat:
                from freesail.world.orders import director_seats

                held = director_seats(parent).get(director_seat) or {}
                if held.get("door") != "claude" or held.get("model") != model:
                    raise DeskError(409, "The director holds no such seat at this door.")
            # the game's one rule, before anything is started: a model that left this
            # game for good is sent no invitation in it (the refusal is the owner's to
            # read, and no program is started)
            decided = harness_mod.seating(world, station, model)
            if not decided.ok:
                raise DeskError(409, decided.why)
            if self._launched_at(parent, station, vessel_id):
                raise DeskError(409, "A session is already starting or in play here.")
            for seat in self.seats.values():
                if seat.gone or seat.released:
                    continue
                if seat.world is not world or seat.station != station:
                    continue
                if not self._is_kept(seat):
                    raise DeskError(409, "A model is already taking or holding this station.")
                # kept after a session of the harbour's: a new one of the same model takes it up
                # as it is (`station`); any other is told how it is let go
                if not seat.harbour_mcp or seat.model_name != model or director_seat:
                    raise DeskError(409, self._kept_for_another(seat, station, ship))
            key = _new_key()
            self._harbour_mcp[key] = parent, station, vessel_id, model
            if director_seat:
                self._harbour_mcp_seats[key] = director_seat, int(held.get("number") or 0)
            if not admitted:
                self._harbour_mcp_waiting.add(key)
            return key

    def harbour_mcp_held(self, launch: str) -> bool:
        """Whether the desk still holds this launch (until `close_harbour_mcp`)."""
        with self.lock:
            return launch in self._harbour_mcp

    def _seat_gone_why(self, parent: Any, launch: str) -> str:
        """For a launch the harbour started for a director's seat: why its session takes no
        station now, "" where the seat it was started for is still held. The seat is known by
        its key AND its number: given up and given again at the same station it is another
        seat, with a session and a consent conversation of its own, and a yes said in the
        first's conversation admits nobody under the second (the door's reader's second must
        on 51448efb)."""
        bound = self._harbour_mcp_seats.get(launch)
        if bound is None:
            return ""
        from freesail.world.orders import director_seats

        held = director_seats(parent).get(bound[0]) or {}
        if held.get("door") == "claude" and int(held.get("number") or 0) == bound[1]:
            return ""
        return SEAT_GONE_WORDS

    def _closed_for_a_seat_gone(self, seat: Seat, reply: Reply | None = None) -> bool:
        """A consent conversation open in a session whose director's seat has since been given
        up (and perhaps given again, another seat) is closed before a yes is taken in it: no
        answer, so no record, and no station. The seat given again has a session and a
        conversation of its own from the start.

        A LEAVING AND A NO ARE HEARD ALL THE SAME, by the conversation's own rule and not by
        this one (the second reader's word on 3233e813; the lead's ruling of 26 December 2026,
        09:15 UTC): the brief tells the model that the token ends its part at once and is
        looked for before anything else reads its reply, and a no stands wherever it is said.
        So a reply that holds the token or calls `opt_out`, and an answer that begins with no,
        are not closed here: False, and the conversation takes them as ever (the record written
        by its own hand; `_after_consent` seats nobody). A no ALREADY given and waiting for the
        developer's word cannot be met here: a session of the harbour's comes by the bridge,
        where the conversation has no developer's turn after the answer (`owner_after` is for
        the terminal doors alone), so an answer closes its record at once."""
        if seat.phase != CONSENT or seat.parent is None or not seat.harbour_mcp:
            return False
        gone = self._seat_gone_why(seat.parent, seat.harbour_mcp)
        if not gone:
            return False
        conv = seat.conv
        if reply is not None and conv is not None:
            if consent.leaving_in(reply) is not None:
                return False
            said = [str(c.args.get("text") or "") for c in reply.calls if c.name == "answer"]
            if said and consent.verdict_of(said[0])[0] == consent.NO:
                return False
        seat.words = f"{gone} {NO_ANSWER_TAKEN_WORDS}"
        if seat.conv is not None:
            seat.archive = list(seat.conv.turns)
        # the reason given to the model too, in the result of whatever it sent
        seat.archive.append(Turn(DATA, {"reason": "no station is taken", "notices": [seat.words]}))
        seat.phase = STOPPED
        seat.conv = None
        seat.no_answer_taken = True
        self.say(f"FreeSail: {seat.words}")
        seat.bump()
        return True

    def harbour_mcp_station(self, launch: str) -> str:
        """The station a launch is bound to, by the name the ship binds it under: what
        the name the player gave resolved to when the launch was reserved (a person's
        name, a number). "" for a launch the desk does not hold."""
        with self.lock:
            entry = self._harbour_mcp.get(launch)
            return str(entry[1]) if entry is not None else ""

    def check_seating(self, station: str, ship: str, model: str) -> None:
        """The game's one rule of seating (`harness.seating`) asked for a session about
        to be started for a station: refused in words where the model left this game for
        good. Nothing is reserved."""
        with self.lock:
            world = self.world()
            if ship:
                from freesail.world.crews import ship_opened

                try:
                    _vessel, world = ship_opened(world, ship)
                except ValueError as e:
                    raise DeskError(404, str(e)) from None
            station, _make = station_factory(world, station)
            decided = harness_mod.seating(world, station, model)
            if not decided.ok:
                raise DeskError(409, decided.why)

    def admit_harbour_mcp(self, launch: str) -> None:
        """The harbour has read the session's first report and it is what was asked."""
        with self.lock:
            self._harbour_mcp_waiting.discard(launch)

    @staticmethod
    def _aboard_the_seats_ship(parent: World, name: str, model_name: str) -> Any:
        """The hull a door that names no ship is seated aboard where the director holds a seat
        for its model at that station of the player's own ship: THE HULL THE SEAT IS HELD ON
        (`seats.hull_of_seat`), whichever hull is followed now; None where there is no such
        seat, or it is of the hull followed (both readers' must on carried fault 651's first
        mend; the door's reader's road). A door that names no ship was put at the hull
        followed: with the captain in his launch the seat's model sat in the launch, under a
        seat that is aboard the ship, and was counted by nothing."""
        from freesail.world import seats as seats_mod
        from freesail.world.orders import director_seats

        away = None
        for seat in director_seats(parent).values():
            if seat.get("model") != model_name or seat.get("ship") or "station" not in seat:
                continue
            hull = seats_mod.hull_of_seat(parent, seat)
            if hull is None:
                continue
            here = hull is parent or hull is getattr(parent, "own", None)
            full, make = station_factory(getattr(parent, "own", None) if here else hull, name)
            if make is None or full != seat["station"]:
                continue
            if here:
                # a seat for it at that name on the hull followed too (carried fault 660: the
                # ship's master and her launch's, one model's): the hull followed, whose own
                # station's words say which it is
                return None
            away = away or hull
        return away

    @staticmethod
    def _players_post(parent: World) -> tuple[str, str] | None:
        """(the ship's id, the station's name) of the post the player is seated at, wherever in
        the game the player is now, or None where the player has no seat below the captain's: on
        a visit it is the post at home still, as a model's is (`movement.own_post`)."""
        from freesail.world.hulls import world_of
        from freesail.world.movement import own_post

        hulls = (getattr(world_of(parent), "hulls", None) or {}).values()
        for on in (parent, *hulls):
            player = getattr(on, "player_seat", None)
            if player is not None and not player.agent.released:
                ship, post = own_post(player)
                return str(ship), str(post.name)
        return None

    @classmethod
    def _check_player_station(
        cls, parent: World, world: Any, station: str, harbour: bool = True
    ) -> None:
        """Refused where the player sits at this station of this ship (carried fault 414: the
        ship was compared with another object of hers and was never the same, so that a session
        of the harbour's was let in; and a chat client's door was never asked). The captain's
        of the player's ship, where the player has no other, is kept from a session of the
        `harbour`'s alone: a model may take command from a chat."""
        post = cls._players_post(parent)
        if post is not None:
            held = post == (harness_mod.hull_id_of(world), station)
        else:
            held = harbour and world is parent and station == CAPTAIN
        if held:
            raise DeskError(409, "This station is held by the player.")

    def _launched_at(self, parent: World, station: str, vessel_id: str) -> bool:
        """Whether a session of the harbour's is starting or in play at a station: not one whose
        holder has gone from it into a prize (`Seat.gone`)."""
        return any(
            voyage is parent and (name, vessel) == (station, vessel_id)
            for launch, (voyage, name, vessel, _model) in self._harbour_mcp.items()
            if not ((seat := self.harbour_mcp_seat(launch)) is not None and seat.gone)
        )

    def harbour_mcp_seat(self, launch: str) -> Seat | None:
        """Find the seat this specific child obtained, even after a new voyage starts."""
        return next((seat for seat in self.seats.values() if seat.harbour_mcp == launch), None)

    def harbour_mcp_stops(self, launch: str, closing: bool = False) -> None:
        """The session of this launch is about to be stopped, by the owner or with the game's
        `closing`: its bridge's going is then no lost line, and its station is let go."""
        with self.lock:
            how = GAME_CLOSED if closing else SESSION_STOPPED
            self._harbour_mcp_stopping.setdefault(launch, how)

    def close_harbour_mcp(self, launch: str, by_itself: bool = False) -> None:
        """The session of this launch is over, and its launch with it. `by_itself` where nobody
        stopped or refused it: its station is kept, as one whose client has gone is, for the
        next session of the same model (carried fault 388: an officer lost the deck and every
        leave at each session that ended, and had it seated again within seconds)."""
        with self.lock:
            if not by_itself:
                # ("": refused, its director's seat given up, or another game begun)
                self._harbour_mcp_stopping.setdefault(launch, "")
            seat = self.harbour_mcp_seat(launch)
            if seat is not None and not seat.released and not self._is_kept(seat):
                self.release(seat.station, "its session ended", seat.key, seat.ship)
            elif seat is not None and not seat.released and not by_itself:
                self._unkeep(seat)
                self._session_let_go(seat, "its session ended")
                seat.bump()
                self.changed()
            self._harbour_mcp.pop(launch, None)
            self._harbour_mcp_waiting.discard(launch)
            self._harbour_mcp_seats.pop(launch, None)
            self._harbour_mcp_stopping.pop(launch, None)

    def _default_save(self, world: Any, reason: str) -> str:
        return _save_in(self.saves_dir, self.say, world, reason)

    # -- stationing ------------------------------------------------------------------

    def station(self, name: str, body: dict[str, Any]) -> dict[str, Any]:
        """`POST /api/agents/<station>`: the consent gate, then the consent conversation
        or the station brief; or an attach, for the same model at a manned station."""
        model_name = " ".join(str(body.get("model_name") or "").split())
        door = str(body.get("door") or "").strip().lower()
        name = station_name(name)
        cadence = " ".join(str(body.get("cadence") or "").lower().split())
        if cadence and cadence not in CADENCES:
            raise DeskError(
                400,
                f"There is no cadence '{cadence}'; a seating's cadence is one of "
                f"{', '.join(CADENCES)} (spec M6 §12).",
            )
        if not model_name:
            raise DeskError(
                400,
                "Say which model is at the station (model_name): its exact name, which names "
                "its consent record.",
            )
        if door not in DOORS:
            raise DeskError(400, f"There is no door '{door}'; the doors: {', '.join(DOORS)}.")
        asked_kind = str(body.get("session_kind") or "play").lower()
        ship = " ".join(str(body.get("ship") or "").split())
        launch = str(body.get("harbour_mcp") or "")
        with self.lock:
            world = parent = self.world()
            entry = self._harbour_mcp.get(launch)
            if launch and (door != "mcp" or entry is None or entry[0] is not parent):
                raise DeskError(409, "This launch has no matching station in this game.")
            if launch in self._harbour_mcp_waiting:
                raise DeskError(425, NOT_ADMITTED_WORDS)
            if why := self.no_game():
                # the same answer as "not yet": the door may ask again, and is not stopped
                raise DeskError(425, NO_GAME_WORDS.format(why=why))
            self._what_was_said_since()
            vessel_id = ""
            if ship:
                # a station on another ship (package 43; spec M6 §20): her own World,
                # promoted or in the far shape, found by her id or her name
                from freesail.world.crews import ship_opened

                try:
                    vessel, world = ship_opened(world, ship)
                except ValueError as e:
                    raise DeskError(404, str(e)) from None
                vessel_id = str(vessel.id)
            else:
                world = self._aboard_the_seats_ship(parent, name, model_name) or world
            name, make = station_factory(world, name)
            if make is None:
                # the ship has no such station: the binding on the World decides (41)
                raise DeskError(
                    404,
                    f"There is no station '{name}' aboard; the stations: "
                    f"{', '.join(stations_aboard(world))}.",
                )
            if entry is not None and entry[1:] != (name, vessel_id, model_name):
                raise DeskError(409, "This launch has no matching station in this game.")
            if not launch and self._launched_at(parent, name, vessel_id):
                # a station the harbour has started a session for goes to nobody without
                # that session's key, from the reservation until the session has ended
                raise DeskError(409, HARBOUR_KEPT_WORDS.format(name=name))
            if vessel_id:
                # a seat at the captain of a hull adversarial to a human (package 74, item
                # 6; the design's §6): refused in words before any station is made or any
                # consent record read, until the brief is revised
                from freesail.world.prizes import adversarial_seat_why

                why = adversarial_seat_why(parent, vessel, name)
                if why:
                    raise DeskError(403, why)
            # the desk reads the seat (package 67; spec M7b §2a): a door for a model at a
            # station the director holds a seat at for that model is admitted under the
            # seat's budget; any other is admitted as before
            from freesail.world import seats as seats_mod

            number = body.get("mcp_seat")
            reserved = seats_mod.codex_reservation(parent, vessel_id, name)
            if number is not None or reserved is not None:
                if (
                    door != "mcp"
                    or reserved is None
                    or type(number) is not int
                    or reserved["number"] != number
                    or reserved["model"] != model_name
                    or body.get("mcp_game") != self.mcp_game_key(parent)
                ):
                    raise DeskError(409, "This station requires a matching open MCP reservation.")
            director_seat = seats_mod.match(parent, vessel_id, name, model_name, world) or ""
            if not director_seat and not vessel_id:
                from freesail.world.crews import stood_down_as_she_was_hoisted_in

                if seats_mod.seat_gone_with_her_boat(
                    parent, vessel_id, name, model_name
                ) or stood_down_as_she_was_hoisted_in(parent, name, model_name):
                    # the seat this model has at that name went with its boat (her coxswain's,
                    # she hoisted in), or it sat there and was stood down as she was hoisted
                    # in and the seat has ended since: its door is not admitted at the ship's
                    # station of the name, and where that is the player's own it is refused as
                    # a session of the harbour's is (the lead's musts of 2 January 2027)
                    self._check_player_station(parent, world, name)
                    if name == CAPTAIN:
                        # and the captain's of the player's ship whoever holds it (the player
                        # at another post): it would sit there with no seat and no budget,
                        # where the trunk had it under the seat's (the door's reader's first
                        # should, the lead's must). No existing sentence says why truly, so
                        # none is given: the desk's bare refusal
                        raise DeskError(409, NO_STATION_WORDS)
            if not director_seat and door == "api":
                # a door that spends the owner's key, for a model whose seat at this station
                # ended when its session dropped and is kept for the director: admitted so,
                # it would take the station with NO budget, its samples counted by nothing
                # (the officer's reader; the lead's ruling of 1 January 2027). Refused in
                # words; the order that holds the seat again admits it under its budget.
                kept_key = seats_mod.kept_for(parent, vessel_id, name, model_name)
                if kept_key is not None:
                    raise DeskError(409, KEPT_SEAT_WORDS.format(model=model_name, station=name))
            started_for = self._harbour_mcp_seats.get(launch, ("", 0))[0]
            if started_for and (why := self._seat_gone_why(parent, launch)):
                raise DeskError(409, why)
            if seats_mod.agent_reservation(parent, vessel_id, name, "claude") is not None and (
                not started_for or started_for != director_seat
            ):
                # a seat the director asked for through the second command-line door is
                # taken by the session the harbour started for it, and by no other door
                raise DeskError(
                    409,
                    "This station is kept for a director's seat at the harbour's second "
                    "command-line door.",
                )
            if launch:
                self._check_player_station(parent, world, name)
                if director_seat and started_for != director_seat:
                    raise DeskError(409, "This station is reserved for a director's seat.")
            # the kind of session the station is told, from what is true of it (package
            # 42b): a race at the regatta; a captain, of this ship or another, has no human
            # captain at its prompt
            station_kind = next((k for k, f in STATION_FACTORIES.items() if f is make), name)
            # and a station below the captain's is told who commands (package 52)
            session = session_kind_of(
                asked_kind, station_kind, race=self.race, world=world, trial=self.trial
            )
            key_name = seat_key(name, ship)
            seat = self.seat_at(name, ship)
            if seat is None or seat.released:
                # one who was asked elsewhere and has this post now, as a prize's captain has
                here = home_harness(world, name)
                holds = [s for s in self.seats.values() if here is not None and s.harness is here]
                if holds and not holds[-1].released:
                    seat = holds[-1]
                    if seat.model_name == model_name and self._consent_is_clear(seat, body):
                        # and answers here from now on
                        seat.address, seat.station, seat.ship = key_name, name, ship
                        seat.world = world
            if seat is not None and seat.parent is not None and seat.parent is not parent:
                seat = None  # the game was replaced (the console's replay): a new seat
            if (
                seat is not None
                and seat.harbour_mcp
                and seat.model_name == model_name
                and reserved is None
                and self._is_kept(seat)
            ):
                # kept after a session of the harbour's that ended: its model has come in another
                # program, a new conversation that has read nothing. It has the station as it was,
                # and the brief whole; or, its consent not clear, goes by the ordinary road
                if self._consent_is_clear(seat, body):
                    seat.harbour_mcp = launch
                    return self._attach(seat, door, body)
                self._keep_no_longer(seat)
            holder: Seat | None = None
            if (
                seat is not None
                and seat.model_name == model_name
                and not launch
                and reserved is None
                and not self._consent_is_clear(seat, body)
            ):
                # a station that is held is asked for by its own model as a released one is:
                # what stands in the way of its seating is met before any word or brief. A
                # kept one is let go; one whose door may be alive stays its holder's, whom a
                # stranger's asking does not put out, and the asker goes by the ordinary road
                if self._is_kept(seat):
                    self._keep_no_longer(seat)
                else:
                    holder, seat = seat, None
            body = self._held_under_the_cut(seat, key_name, model_name, body)
            stopped = self.stopped_words()
            if stopped and (seat is None or seat.released):
                # the clock stopped by a fault (`core.fault`): no station is taken in this
                # game, and no consent question put for one that could not be given
                raise DeskError(409, stopped)
            # (a seat this desk keeps is asked for its word and not taken at its time: 152)
            by_time = bool(director_seat) or name == "director"
            reconnected = (
                by_time and not launch and reserved is None and _reconnected(seat, model_name)
            )
            if seat is not None and not seat.released:
                if reserved is not None or launch or seat.harbour_mcp:
                    if seat.kept_until is not None:
                        raise DeskError(409, self._kept_for_another(seat, name, ship))
                    raise DeskError(409, "An MCP client is already connected to this seat.")
                if seat.model_name != model_name:
                    raise DeskError(
                        409,
                        f"The station of the {name} is held by {seat.who}; a station that "
                        f"is held is taken by nobody else. {_how_let_go(name, ship)}, and "
                        "then the same model or another may take it.",
                    )
                # (a door that does not say it can be asked is given the brief whole)
                asked = door == "mcp" and body.get("takes_up") and seat.brief_word
                if asked and self._keeps(seat):
                    return self._ask_for_the_word(seat, body)
                return self._attach(seat, door, body) | (
                    {"reconnected": True} if reconnected else {}
                )
            self._check_player_station(parent, world, name, harbour=bool(launch))
            # the station's own harness, wherever its person is (package 82b)
            existing = home_harness(world, name)
            others = holder is None or existing is not holder.harness
            if existing is not None and not existing.agent.released and others:
                if not isinstance(existing.model, Playback):
                    raise DeskError(
                        409,
                        f"The station of the {name} is held already in this game (by the "
                        f"game's own {'scripted watcher' if name == 'watcher' else 'agent'}, "
                        "--watcher fake); a station that is held is taken by nobody else.",
                    )
                if existing.model_name not in ("", model_name):
                    raise DeskError(
                        409,
                        f"The {name} in this game is held by {existing.model_name} (the game "
                        "was loaded with the station held), and a station that is held is "
                        f"taken by nobody else. {_how_let_go(name, ship)}, and then "
                        "another model may take it.",
                    )
            # the one rule every door asks (package 37g, items 13 and 14): an identity that
            # left this game for good is refused, at any station; one that left by its own
            # word is asked again first, once; every other may take a released station,
            # its own or another's, with its own consent
            decided = harness_mod.seating(world, name, model_name)
            if not decided.ok:
                self.say(f"FreeSail: {decided.why}")
                raise DeskError(409, decided.why)
            context = body.get("context_tokens")
            reserve = body.get("handover_reserve")
            budget = body.get("budget_tokens")
            seat = Seat(
                name,
                model_name,
                door,
                client=" ".join(str(body.get("client") or "").split()),
                door_note=str(body.get("door_note") or "").strip(),
                session_kind=session,
                context_tokens=int(context) if context else None,
                reserve_tokens=int(reserve) if reserve else None,
                key=_new_key(),
                world=world,
                cadence=cadence,
                ship=ship,
                pictures=bool(body.get("pictures")),
                no_pictures=body.get("pictures") is False,
                director_seat=director_seat,
                parent=parent,
                budget_tokens=int(budget) if budget else None,
                address=key_name,
                harbour_mcp=launch,
                takes_up=bool(body.get("takes_up")),
                asked_again=bool(body.get("ask_again")),
            )
            ask_again = bool(body.get("ask_again"))
            opted_out = decided.ask_again and not ask_again
            carried = ""
            if opted_out:
                # it left by the token or opt_out (package 37b): the question is put again
                # before it is seated, so that a leaving that was meant is held to; a drill
                # passed on record is carried to the new record, not put again
                before = consent.check(model_name, self.records_dir)
                if before is not None and before.drilled:
                    carried = before.date
            record, kind, why = consent.decide(
                model_name,
                self.records_dir,
                door,
                drills=_drills(name, world),
                ask_again=ask_again or opted_out,
            )
            told = ""
            if decided.ask_again:
                # the answer is kept beside the leaving, whether the question is put for the
                # leaving or because the owner asks again: a yes that was not kept seated nobody
                # (`Harness.reseat`), and the question came back at every start
                seat.left_at = decided.left_at
                seat.left_harness = decided.left_harness
            if opted_out:
                why = (
                    f"an instance of {model_name} left this game by opting out (at the "
                    f"{decided.left_at}'s station), so the consent question is put again "
                    "before it is seated"
                )
                told = consent.again_words(decided.asked_why)
            elif kind == consent.CONSENT_KIND:
                told = consent.why_again(model_name, self.records_dir, door, ask_again)
            if kind and self.on_record_only:
                words = not_on_record_words(model_name, why)
                self.say(f"FreeSail: {words}")
                raise DeskError(403, words)
            if kind and reserved is not None:
                raise DeskError(
                    403,
                    f"{why[:1].upper()}{why[1:].rstrip('.')}. Complete the consent step at a "
                    "regular game door before joining "
                    "the director's MCP seat.",
                )
            if kind:
                self._begin_consent(
                    seat,
                    why,
                    drill_only=kind == consent.DRILL_KIND,
                    drill_carried=carried,
                    asked_again=told,
                )
            elif record is None or not record.proceeds:
                self.say(f"FreeSail: {why}")
                raise DeskError(403, why)
            else:
                seat.words = why
                self._take_station(seat, record)
            self._file(seat)
            self._call_is_answered(seat)
            self.changed()
            answer = self._answer(seat, 0) | {"since": 0, "key": seat.key}
            if reconnected and seat.phase == STATION:
                answer["reconnected"] = True
            return answer

    def runtime(self, seat: Seat) -> str:
        """The runtime line of a consent record: the game, the door and its client."""
        door = DOORS[seat.door][0]
        client = f", {seat.client}" if seat.client else ""
        return f"{self.game}, through {door}{client}"

    def _begin_consent(
        self,
        seat: Seat,
        why: str,
        drill_only: bool = False,
        drill_carried: str = "",
        asked_again: str = "",
    ) -> None:
        notes = []
        if seat.door == "mcp":
            notes.append(
                "Through MCP the harness sees only tool calls. Anything the model and the owner "
                "wrote in the chat around this conversation is in the MCP client, not here; the "
                "owner may paste it below this line to keep it."
            )
        seat.conv = consent.Conversation(
            seat.model_name,
            self.runtime(seat),
            RemoteModel(seat.bump),
            door=seat.door,
            records_dir=self.records_dir,
            today=self.today,
            allowed_tools=CONSENT_TOOLS_AT[seat.door],
            notes=notes,
            tells=seat.door == "mcp",
            # the developer's turn after the answer, at the door's terminal (the runner's
            # owner> prompt); over MCP the chat is the owner's, and the result says so
            owner_after=seat.door in TERMINAL_DOORS,
            # the fitness drill after a yes, for a station that asks it (package 37), unless
            # one passed on record is carried (the question put again after an opt-out)
            drill=_drills(seat.station, seat.world) and not drill_carried,
            drill_only=drill_only,
            drill_carried=drill_carried,
            asked_again=asked_again,
        )
        seat.phase = CONSENT
        first = "The drill comes first" if drill_only else "The consent brief comes first"
        seat.words = (
            f"The {seat.station} is asked for by {seat.who}; {why}. {first} "
            "(docs/agents/ConsentBrief.md)."
        )
        self.say(f"FreeSail: {seat.words}")
        seat.conv.begin()

    def _note(self, seat: Seat, record: consent.Record | None) -> str:
        """The door's note for the brief, with where the consent is on record."""
        if record is None:
            return seat.door_note.strip()
        where = consent._rel(record.path) if record.path else "docs/agents/consent/"
        note = f"{seat.door_note} Consent for these weights is on record ({where}, {record.date})."
        return note.strip()

    def _seat_note(self, seat: Seat) -> str:
        """The door's note for a station taken under a director's seat (package 67): whose
        seat, its budget on the owner's key, and that the game stands it down when spent."""
        from freesail.world.orders import director_seats

        held = director_seats(seat.parent).get(seat.director_seat) if seat.parent else None
        if not held:
            return ""
        if held.get("admitted") is not None:
            # taken again under the seat it had: "counted from now" would not be so
            from freesail.world.seats import used_words

            used = used_words(seat.parent, seat.director_seat, held)
            return (
                f" The director seats you here under the owner's grant, for {held['budget']:g} "
                f"{held['unit']} counted on from where the seat stood ({used} used so far), run on "
                "the owner's key; when they are spent the game stands you down with the reason."
            )
        return (
            f" The director seats you here under the owner's grant, for {held['budget']:g} "
            f"{held['unit']} counted from now, run on the owner's key; when they are spent the "
            "game stands you down with the reason."
        )

    def _budget_tokens(self, seat: Seat) -> int | None:
        """Where the handover fold is counted from: the door's own `--budget-tokens`; for a
        door under a director's seat, `SEAT_BUDGET_SHARE` of its model's context (package
        67; the cold review's R-34: at the whole context the fold never fired); else the
        context, as before."""
        if seat.budget_tokens:
            return int(seat.budget_tokens)
        if seat.director_seat and seat.context_tokens:
            return int(SEAT_BUDGET_SHARE * seat.context_tokens)
        return seat.context_tokens

    def _take_station(self, seat: Seat, record: consent.Record, afresh: bool = False) -> None:
        """The station taken. `afresh` where its model has just been asked for its consent: that
        is a new seating, and has nothing again of what was held over."""
        world = seat.world
        note = (self._note(seat, record) + self._seat_note(seat)).strip()
        model = RemoteModel(lambda: self._turn_is_open(seat))
        existing = home_harness(world, seat.station)
        samples_at = 0
        before = existing.door_seal if existing is not None else ""
        budget = self._budget_tokens(seat)
        if existing is not None and existing.agent.released:
            # a released station taken again (package 37; 37g: by the same identity or by
            # another, a relief): the brief sent again as it stands, the journal kept, the
            # log saying who relieved whom
            seat.base = len(existing.turns)
            samples_at = int(existing.agent.samples or 0)
            existing.budget_tokens = budget
            existing.reserve_tokens = seat.reserve_tokens
            existing.reseat(
                model,
                identity=seat.model_name,
                door=seat.door,
                save=self._saver(seat),
                door_note=note,
                afresh=afresh,
            )
            h = existing
        elif existing is not None:
            # a loaded game's station, not released: this model takes it over, with the
            # brief sent again as it stands now, and the log says that the door behind
            # it changed
            seat.base = len(existing.turns)
            samples_at = int(existing.agent.samples or 0)
            existing.model_name = seat.model_name
            existing.door_act("door", seat.model_name, seat.door)
            existing.take_over(model, save=self._saver(seat), door_note=note)
            h = existing
        else:
            _name, make = station_factory(world, seat.station)
            kind = next((k for k, f in STATION_FACTORIES.items() if f is make), seat.station)
            policy = (
                cadence_policy(seat.cadence, kind, self.lockstep, world=world)
                if seat.cadence
                else None
            )
            if policy is None:
                # the station's own default cadence, in lockstep when the game is (the
                # director's the brief's, package 50)
                every, events = A_GLASS_S, frozenset({"notable", "urgent"})
                policy = SamplingPolicy(every, events, lockstep=self.lockstep)
                policy = cadence_policy("glass", kind, self.lockstep, world=world) or policy
            if seat.director_seat.startswith("voice/"):
                # the voice of a person nobody holds (package 67): the passenger's station
                # bound to him, with his brief
                from freesail.world.seats import voice_station

                station = voice_station(world, seat.station, policy)
            else:
                station = make_station(world, seat.station, policy)
            h = Harness(
                world,
                station,
                model,
                session_kind=seat.session_kind,
                save=self._saver(seat),
                door_note=note,
            )
            seat.base = 0
        h.model_name = seat.model_name
        h.door = seat.door
        h.pictures = seat.pictures
        h.no_pictures = seat.no_pictures
        if budget:
            h.budget_tokens = budget
        if seat.reserve_tokens:
            h.reserve_tokens = seat.reserve_tokens
        seat.harness = h
        seat.record = record
        seat.phase = STATION
        if not h.started:
            h.start()
        if seat.director_seat and seat.parent is not None:
            # admitted under the seat (package 67): its budget counted from here, an input
            # after the seating so that a replay counts from the same point
            from freesail.world import seats as seats_mod

            # the one rule (`seats.taken`): a first taking admits; a station taken again under
            # the seat it had is counted on from where it stood (carried fault 547)
            held, again = seats_mod.taken(seat.parent, seat.director_seat, samples_at)
            # a seat already spent, taken again before the minute's keeping of the seats has
            # looked (the door dropped and came back at once, or the clock stands): the look
            # is made here, after the taking, or each such taking had one sample more
            spent = again and held is not None and seats_mod.spent(seat.parent, seat.director_seat)
            if held is not None:
                said = (
                    "Taken again under the director's seat: "
                    f"{seats_mod.used_words(seat.parent, seat.director_seat, held)} used"
                    if again
                    else f"Admitted under the director's seat: {held['budget']:g} {held['unit']}"
                )
                seat.words = (
                    f"{seat.words} {said} on the owner's key"
                    + (f", the handover fold at {budget:,} tokens" if budget else "")
                    + "."
                ).strip()
        self._unkeep(seat)
        self._seal(seat, before)
        self._new_word(seat)
        seat.last_word = seat.last_word_why = ""  # a station taken again has had none yet
        self.say(f"FreeSail: the {seat.station} is {seat.who}. {seat.words}".strip())
        if seat.director_seat and seat.parent is not None and spent:
            seats_mod.enforce(seat.parent)

    # -- a station kept while its door is gone (package 152; `freesail/agents/kept.py`) ---

    @staticmethod
    def _kept_for_another(seat: Seat, name: str, ship: str) -> str:
        return (
            f"The station of the {name} is kept for {seat.who}, whose door has closed. "
            f"{_how_let_go(name, ship)}, and then it may be taken."
        )

    def _keeps_session(self, seat: Seat) -> bool:
        """Whether the station of a session the harbour started is kept when that session goes: a
        player's, at any station but the director's, that nobody is stopping. No word is made for
        it: whoever comes back is a new conversation, and is sent the brief whole."""
        return (
            bool(seat.harbour_mcp)
            and seat.harbour_mcp not in self._harbour_mcp_stopping
            and seat.door == "mcp"
            and seat.phase == STATION
            and seat.harness is not None
            and not seat.released
            and not seat.director_seat
            and seat.station != "director"
            and self._of_this_game(seat)
            and not self.stopped_words()
        )

    def _keeps(self, seat: Seat) -> bool:
        """Whether this seat is one the desk keeps when its door goes: a station held through
        the MCP door by a client the owner's own program started, whose bridge can be asked for
        the word of its brief (`takes_up`). Not one the harbour started
        a session for (`_keeps_session`), nor a director's or one under a director's
        seat, nor any in a game whose clock a fault has stopped, or that has been put away."""
        return (
            seat.door == "mcp"
            and seat.takes_up
            and seat.phase == STATION
            and seat.harness is not None
            and not seat.released
            and not seat.harbour_mcp
            and not seat.director_seat
            and seat.station != "director"
            and self._of_this_game(seat)
            and not self.stopped_words()
        )

    def _of_this_game(self, seat: Seat) -> bool:
        """Whether the seat is of the game in hand, and not of one the owner has put away for
        another (the console's `replay`), whose seats the desk still has."""
        return seat.parent is None or seat.parent is self.world()

    @staticmethod
    def _is_kept(seat: Seat) -> bool:
        h = seat.harness
        if seat.kept_until is None or h is None or not kept.is_kept(h):
            return False
        return bool(seat.kept_seating == h.agent.seatings)

    def _new_word(self, seat: Seat) -> None:
        """The word of a brief about to be given, new each time."""
        seat.asking = None
        seat.brief_word = kept.new_word() if self._keeps(seat) else ""

    def _keep(self, seat: Seat, reason: str) -> None:
        """The door's client has gone: the game is saved, as it was when the station was let go
        then, and the station is kept as it is for `KEPT_S`. A program that was asked for the
        word and went without giving it does not begin the time again."""
        h = seat.harness
        assert h is not None
        if seat.kept_until is None:
            seat.kept_until = time.monotonic() + kept.KEPT_S
            seat.kept_seating = h.agent.seatings
            kept.keep(h, True)
            # by weak references: a game that is over is not held in memory by its clock
            desk, held = weakref.ref(self), weakref.ref(seat)
            clock = threading.Timer(kept.KEPT_S, _time_is_up, (desk, held, seat.kept_until))
            clock.daemon = True
            clock.start()
            if h.save_fn is not None:
                h.save_fn(h.world, f"the {seat.station}'s door closed: {reason}")
        self.say(f"FreeSail: {self.kept_words(seat)}")

    # -- a station whose turn is open and whose model does not come (package 152) ---------

    # A client may let its model go quiet: a held call was cut, or came back, and nothing
    # brings the model to the next one. Nobody aboard can know it, so the owner's own window
    # says it, once. It is a notice of the door: in no log, journal, transcript or save, and
    # told to no station.

    def _turn_is_open(self, seat: Seat) -> None:
        """The harness asks the door for a reply, at the turn's opening and at every look after
        it: the open wait is ended, and from a new turn's opening the minute runs."""
        seat.bump()
        turn = seat.harness.open_sample if seat.harness is not None else None
        if turn is None or turn is seat.turn_seen or not self._keeps(seat):
            return
        seat.turn_seen = turn
        if seat.wanted_at is None:
            seat.wanted_at = time.monotonic()
            self._wanted_clock(seat, kept.WANTED_S)

    def _wanted_clock(self, seat: Seat, seconds: float) -> None:
        if seat.wanted_clock:
            return  # (one for a seat: it looks again when it has run)
        seat.wanted_clock = True
        clock = threading.Timer(
            seconds, _look_for_the_holder, (weakref.ref(self), weakref.ref(seat))
        )
        clock.daemon = True
        clock.start()

    def has_not_come(self, seat: Seat) -> None:
        """The clock has run: the owner is told, where the turn is open still and no call has
        come for the whole of the time."""
        with self.lock:
            seat.wanted_clock = False
            if seat.wanted_at is None or seat.wanted_told:
                return
            if not self._is_wanted(seat):
                seat.wanted_at = None  # the turn is over by another road
                return
            left = seat.wanted_at + kept.WANTED_S - time.monotonic()
            if left > 0:
                self._wanted_clock(seat, left)
                return
            seat.wanted_told = True
            self.say(f"FreeSail: {self._wanted_words(seat)}")
            self.changed()

    def _is_wanted(self, seat: Seat) -> bool:
        return (
            any(s is seat for s in self.seats.values())
            and self._keeps(seat)
            and seat.floor == "model"
        )

    def _wanted_words(self, seat: Seat) -> str:
        return f"The {self._whose(seat)} is wanted on deck, and has not come."

    def _whose(self, seat: Seat) -> str:
        """The post, and on another ship than the player's hers."""
        ship, post, name = self._post_of(seat.harness)
        return post if ship == harness_mod.hull_id_of(self.world()) else f"{post} of the {name}"

    def _has_come(self, seat: Seat) -> None:
        """A call of the model's has come: the notice is taken back, where it was given."""
        seat.wanted_at = None
        if seat.wanted_told:
            seat.wanted_told = False
            self.say(f"FreeSail: the {self._whose(seat)} has come.")
            self.changed()

    def _call_is_answered(self, seat: Seat) -> None:
        """The game's answer to a call is ready. A turn that is open is in it, or was read
        before it, and is the model's to take in its own time."""
        seat.wanted_at = None
        seat.turn_seen = seat.harness.open_sample if seat.harness is not None else None

    def _unkeep(self, seat: Seat) -> None:
        seat.kept_until = None
        if seat.harness is not None:
            kept.keep(seat.harness, False)

    @staticmethod
    def kept_words(seat: Seat) -> str:
        """The owner's words for a station that is kept: until when, and how it is let go now."""
        left = max(0.0, (seat.kept_until or 0.0) - time.monotonic())
        line = Desk._line_to_let_go(seat.harness)
        return (
            f"The {Desk._post_of(seat.harness)[1]}'s "
            f"{'session has ended' if seat.harbour_mcp else 'door has closed'}. "
            "The station is kept until "
            f"{kept.by_the_clock(left)} by your clock; '{line}' lets it go now."
        )

    @staticmethod
    def _post_of(harness: Any) -> tuple[str, str, str]:
        """(her id, the post, her name) of the post a station's holder has in his own ship,
        wherever he is: a station is its ship's post, and is named by it. Our captain on a visit
        to the X is the captain of ours; our officer who has a prize is hers."""
        from freesail.world.movement import hull_name, hull_of, own_post

        ship, post = own_post(harness)
        hull = hull_of(harness.world, ship) or harness.world
        return str(ship), str(post.name), hull_name(hull)

    @staticmethod
    def _line_to_let_go(harness: Any, by_id: bool = False) -> str:
        """The owner's line for a station, on any ship: with her name always, or her id."""
        ship, post, name = Desk._post_of(harness)
        hers = ship if by_id else name
        return f"stand down the {post} of {'' if hers.startswith('the ') else 'the '}{hers}"

    def _reached_by_the_line(self, harness: Any) -> Seat | None:
        """The seat of a station that the owner's line lets go: one that is kept, or one held
        through the door of a chat client, alive or killed, whose post is in another ship than
        the player's orders go to (there the line is an order)."""
        seat = next((s for s in self.seats.values() if s.harness is harness), None)
        if seat is None or seat.released or not self._of_this_game(seat):
            return None
        here = self._where_orders_go(harness)
        return seat if self._is_kept(seat) or (self._keeps(seat) and not here) else None

    def _where_orders_go(self, harness: Any) -> bool:
        """Whether a station's post is in the ship that hears the player's orders: a visitor
        aboard her gives none, and there the line is the owner's hand as it is from home."""
        from freesail.world.movement import visitor_at_prompt

        world = self.world()
        if self._post_of(harness)[0] != str(getattr(world.own, "id", "")):
            return False
        return visitor_at_prompt(world.ship) is None

    def owner_lets_go(self, text: str) -> str | None:
        """A line typed in the owner's own window (the page's order line, the console's prompt)
        that lets a kept station go at once, on whatever ship: no order of the player's reaches
        a station of a ship the player is not in, and the owner's hand is over every station.
        So it reaches a station on another ship that is held and not known to be kept too: a
        door that was killed told the desk nothing. (Aboard the player's the line is the order
        it always was.) It ends the keeping as its time running out would. The driver's line and no
        order, so it is neither journaled nor an input: what is done to the station is recorded
        with the station, as every letting go is. The words for the window; None for any other
        line, which goes where it always did."""

        def plain(line: str) -> str:
            words = str(line).casefold().strip(" .!").split()
            return " ".join(w for w in words if w != "the")

        said = plain(text)
        if not said.startswith("stand down "):
            return None
        with self.lock:
            answer = [
                h
                for _hull, h in harness_mod.harnesses_of(self.world())
                if not h.agent.released
                and said in (plain(self._line_to_let_go(h)), plain(self._line_to_let_go(h, True)))
            ]
            reached = [seat for h in answer if (seat := self._reached_by_the_line(h)) is not None]
            if not reached:
                return None
            if len(answer) > 1:
                return self._more_than_one(answer)
            seat = reached[0]
            closed = ", its door having closed" if self._is_kept(seat) else ""
            _ship, post, name = self._post_of(seat.harness)
            self._unkeep(seat)
            seat.asking = None
            self._let_go(seat, f"the owner let it go{closed}", "the owner")
            words = f"The {post}'s station of the {name} is let go, at your word."
            self.say(f"FreeSail: {words}")
            seat.bump()
            self.changed()
            return words

    def _more_than_one(self, answer: list[Any]) -> str:
        """Ships of one name: the line lets nobody go, and the owner is told which there are,
        each with a line that is hers alone."""
        each = []
        for h in answer:
            ship, post, name = self._post_of(h)
            here = self._where_orders_go(h)
            seat = self._reached_by_the_line(h)
            line = f"stand down the {post}" if here and seat is None else ""
            hers = f"the {name} numbered {ship}"
            if ship.startswith("the "):  # (the game's own first ship, whose id is "the ship")
                hers = f"your own {name}"
            if here:
                hers = "the ship you are in"
            each.append(
                f"the {post} of {hers}, "
                f"{'kept for' if seat is not None and self._is_kept(seat) else 'held by'} "
                f"{h.model_name or 'the game'} ('{line or self._line_to_let_go(h, True)}')"
            )
        return (
            f"{len(answer)} stations answer to that, and none is let go: {'; '.join(each)}. Type "
            "the line of the one you mean."
        )

    def time_is_up(self, seat: Seat, until: float) -> None:
        """Nobody came back: the station is let go, as a door's closing let it go before."""
        with self.lock:
            if seat.kept_until != until or seat.harness is None:
                return
            if not any(s is seat for s in self.seats.values()):
                return  # another's now, by the consent question, on the same seating
            # (left meanwhile, or taken again since by a road that is not this desk's: the time
            # is the kept seating's, and puts nobody else out)
            if not self._is_kept(seat):
                seat.kept_until = None  # (and a later seating's own mark stands)
                return
            self._unkeep(seat)
            seat.asking = None
            if not self._of_this_game(seat):
                return  # another game has been started in this one's place
            self.say(
                f"FreeSail: nobody came back to the {self._post_of(seat.harness)[1]}'s station "
                f"within {kept.minutes_words()}, and it is let go."
            )
            reason = f"nobody came back to it within {kept.minutes_words()}"
            self._let_go(seat, reason, how=LINE_LOST)
            seat.bump()
            self.changed()

    def _consent_is_clear(self, seat: Seat, body: dict[str, Any]) -> bool:
        """Whether a station that is held, or kept, may be taken up by another program of its
        model without a step first: the game's rule of seating, the consent on record, and the
        owner's asking again, as each is asked for a station that is released. A word shows that
        its giver was sent the brief, and not that the model still agrees. True where there is
        nothing to ask it of: a consent conversation, which is rejoined at its beginning; a
        released station, whose own road asks it; a session of the harbour's that is in play,
        whose station is given to no other program."""
        if seat.phase != STATION or seat.harness is None or seat.released:
            return True
        if seat.harbour_mcp and not self._is_kept(seat):
            return True
        decided = harness_mod.seating(seat.world, seat.station, seat.model_name)
        if not decided.ok or decided.ask_again:
            return False
        record, kind, _why = consent.decide(
            seat.model_name,
            self.records_dir,
            str(body.get("door") or seat.door).strip().lower(),
            drills=_drills(seat.station, seat.world),
            ask_again=bool(body.get("ask_again")) and not seat.asked_again,
        )
        return not kind and record is not None and record.proceeds

    def _keep_no_longer(self, seat: Seat) -> None:
        """The keeping ends because its model's consent is not clear: the station is let go as
        its time running out would let it go, and whoever asked goes on by the ordinary road."""
        self._unkeep(seat)
        seat.asking = None
        self.say(
            f"FreeSail: the {self._post_of(seat.harness)[1]}'s station is kept no longer, and "
            "is let go: "
            f"{seat.model_name} may not take it up again as it was."
        )
        self._let_go(seat, "", how=LINE_LOST)
        seat.bump()
        self.changed()

    def _session_let_go(self, seat: Seat, reason: str) -> None:
        """A station let go as its door closes: in the words of what closed it, where that was
        the owner's stopping of the session or the closing of the game."""
        self._let_go(seat, reason, how=self._harbour_mcp_stopping.get(seat.harbour_mcp, ""))

    def _let_go(self, seat: Seat, reason: str, by: str = "", how: str = "") -> None:
        h, by = seat.harness, by or DOORS[seat.door][1]
        assert h is not None
        if self.stopped_words() and not h.agent.released:
            self._leave_stopped(h, "stand_down", reason, by)
        else:
            h.door_act("stand_down", reason, by, note=how)

    def _ask_for_the_word(self, seat: Seat, body: dict[str, Any]) -> dict[str, Any]:
        """Another program of the same model asks for a station that is held: it is given the
        seating's key, so that it can leave, and nothing else of the station's, until it has
        answered (`_taken_up`). What the ship cannot wait to have said comes with the question."""
        self._has_come(seat)
        if seat.asking is None:
            seat.key_before = seat.key
        seat.key = _new_key()
        self._seal(seat)
        seat.asking = dict(body)
        seat.bump()
        stream = seat.stream()
        urgent: list[str] = []
        for t in stream[_read_to(stream) :]:
            if t.role != DATA:
                continue
            urgent += [
                f"{e.get('stamp')}  {e.get('text')}"
                for e in t.content.get("log") or []
                if e.get("severity") == "urgent"
            ]
            if t.content.get("question"):
                urgent.append(f"The captain asks: {t.content['question']}")
        n = len(stream)
        answer = self._answer(seat, n, stream) | {"since": n, "key": seat.key}
        # (how long this client lets a call be held, and not the one before it)
        client = " ".join(str(body.get("client") or "").split())
        answer["client_cut"] = self.cuts.limit((seat.address, seat.model_name, client))
        return answer | {"asks_word": True, "urgent": list(dict.fromkeys(urgent))}

    def _taken_up(self, seat: Seat, said: Any) -> dict[str, Any]:
        """What the program asked for the word gave. The right one: the station as it was,
        nothing done to it and nothing written, and the turns from its brief on, with how many
        of them its model had answered. Anything else: the brief whole, and a new word."""
        body, seat.asking = seat.asking or {}, None
        self._unkeep(seat)
        if not kept.same_word(said, seat.brief_word):
            return self._attach(seat, "mcp", body) | {"taken_up": False}
        seat.client = " ".join(str(body.get("client") or "").split()) or seat.client
        stream = seat.stream()
        since = max((i for i, t in enumerate(stream) if t.role == OPERATOR), default=0)
        self.say(f"FreeSail: {seat.who} is back at the {seat.station}'s station, as it was.")
        seat.bump()
        self.changed()
        answer = self._answer(seat, since, stream) | {"since": since, "key": seat.key}
        return answer | {"taken_up": True, "read_to": max(since, _read_to(stream))}

    @staticmethod
    def _door_of(seat: Seat) -> tuple[str, ...]:
        """What a client's cuts are kept by (`holds.Cuts`)."""
        return (seat.address, seat.model_name, seat.client)

    def _held_under_the_cut(
        self, seat: Seat | None, address: str, model_name: str, body: dict[str, Any]
    ) -> dict[str, Any]:
        """A door that holds calls (`hold`, in seconds) asks for a station: a call the
        last door of the same model left unfinished was cut with its program; and where
        the client is known to cut a call sooner than this door would hold one, the owner
        is told so, and the door's words in the brief say the wait as it will be
        (package 152; the door itself is told by `client_cut` in the answer)."""
        if seat is not None and seat.model_name == model_name and not seat.harbour_mcp:
            self.cuts.ended(self._door_of(seat), seat.hold)
        client = " ".join(str(body.get("client") or "").split())
        limit = self.cuts.limit((address, model_name, client))
        meant = float(body.get("hold") or 0.0)
        if limit is None or held_under(limit) >= meant:
            return body
        held = seconds_words(held_under(limit))
        self.say(
            f"FreeSail: this client has cut a held call after {seconds_words(limit)}, and the "
            f"door is set to hold one for {seconds_words(meant)} (--wait {meant:g}). Calls are "
            f"held for {held} at a time instead."
        )
        note = str(body.get("door_note") or "")
        note = note.replace(f"for up to {seconds_words(meant)}", f"for up to {held}")
        return {**body, "door_note": note}

    def _attach(self, seat: Seat, door: str, body: dict[str, Any]) -> dict[str, Any]:
        """The same model asks for a station it holds (a door restarted, or another door
        of the same model): the door reads the consent conversation from its start, or
        the station's brief sent again. It is given a new key (package 37g, item 1): the
        newest door holds the seat, the older is refused at its next call, and the log
        says that the door behind the station changed."""
        since = 0
        stopped = self.stopped_words()
        self._has_come(seat)
        seat.key = _new_key()
        self._seal(seat)
        seat.door = door
        seat.client = " ".join(str(body.get("client") or "").split()) or seat.client
        seat.door_note = str(body.get("door_note") or "").strip() or seat.door_note
        seat.takes_up = bool(body.get("takes_up"))
        if stopped and seat.phase == STATION and seat.harness is not None:
            # the clock stopped by a fault: the station as it was left, read from its last
            # brief on, with the game's word of it, and nothing made anew of a world whose
            # last second is half done
            stream = seat.stream()
            since = max((i for i, t in enumerate(stream) if t.role == OPERATOR), default=0)
        elif seat.phase == STATION and seat.harness is not None:
            h = seat.harness
            if body.get("context_tokens"):
                h.budget_tokens = seat.context_tokens = int(body["context_tokens"])
            if body.get("handover_reserve"):
                h.reserve_tokens = seat.reserve_tokens = int(body["handover_reserve"])
            if body.get("budget_tokens"):
                seat.budget_tokens = int(body["budget_tokens"])
            if body.get("context_tokens") or body.get("budget_tokens"):
                h.budget_tokens = self._budget_tokens(seat)
            h.pictures = seat.pictures = bool(body.get("pictures"))
            h.no_pictures = seat.no_pictures = body.get("pictures") is False
            h.door_act("door", seat.model_name, door)
            since = len(seat.archive) + len(h.turns) - seat.base
            h.take_over(h.model, save=self._saver(seat), door_note=self._note(seat, seat.record))
        self._unkeep(seat)
        self._new_word(seat)
        self.say(
            f"FreeSail: {seat.who} takes up the {seat.station}'s station again; the door "
            "that held it before is no longer answered."
        )
        self._call_is_answered(seat)
        seat.bump()
        self.changed()
        return self._answer(seat, since) | {"since": since, "attached": True, "key": seat.key}

    def _saver(self, seat: Seat) -> Callable[[Any, str], str]:
        def save(world: Any, reason: str) -> str:
            return _save_in(self.saves_dir, self.say, world, reason, seat)

        return save

    # -- the turns --------------------------------------------------------------------

    def turns(
        self,
        name: str,
        since: int = 0,
        wait: float = 0.0,
        key: str | None = None,
        ship: str | None = None,
    ) -> dict[str, Any]:
        """`GET /api/agents/<station>/turns?since=N&wait=S&key=K`: the turns from `since`
        on, as soon as there are any, or none after `wait` real seconds (at most
        `TURNS_WAIT_MAX_S`), or at once when the station is released. `key` is the
        seating's (package 37g): a call without it is refused in words."""
        wait = max(0.0, min(float(wait or 0.0), TURNS_WAIT_MAX_S))
        deadline = time.monotonic() + wait
        while True:
            with self.lock:
                # (looked for again at each look of a held call, which ends so when another
                # game is begun: carried fault 551)
                seat = self._seat_in_play(name, key, ship)
                if wait > 0:
                    seat.held_at = time.monotonic()  # a call held open (package 68)
                else:  # a call of the model's has the bridge look for a turn it has not read
                    self._has_come(seat)
                    self._call_is_answered(seat)
                stream = seat.stream()
                n = max(0, min(int(since or 0), len(stream)))
                now = time.monotonic()
                last = wait > 0 and not seat.released and seat.last_word in ("asked", "given")
                over = n < len(stream) or seat.released or now >= deadline or last
                if wait > 0 and seat.hold is not None:
                    if not over:
                        seat.hold.polling(now, deadline - now)
                    else:
                        turn = any(t.role == DATA and "readings" in t.content for t in stream[n:])
                        ends = turn or seat.released or bool(self.stopped_words())
                        seat.hold.answered(now, ends)
                if over:
                    answer = self._answer(seat, n, stream)
                    if last:
                        answer["exit"] = self._last_word_to(seat)
                    return answer
                version = seat.version
            seat.wait(version, min(POLL_RECHECK_S, deadline - now))

    # -- a reply ----------------------------------------------------------------------

    def reply(self, name: str, body: dict[str, Any]) -> dict[str, Any]:
        """`POST /api/agents/<station>/reply` with `{text, calls: [{name, args}], raw,
        served_tokens?, cut_off?, since?}`: the reply delivered through the harness (the
        token scan first, over the raw output or the text and every argument); the
        answer carries the turns from `since` (default: those the delivery made, the
        reply itself first) and whose the floor is now. `served_tokens` is the model
        server's own count, which the harness measures the conversation by (package 37i,
        item 2). `cut_off`, the door's words, says that no reply was to be had (the local
        runner's: cut off at the reply limit, or empty, twice): at a station the turn
        ends with nothing done and the journal says so (`Harness.door_act` "cut_off");
        in the consent conversation the empty reply is taken as before."""
        reply = Reply(
            str(body.get("text") or ""),
            tuple(_call_of(c) for c in body.get("calls") or [] if isinstance(c, dict)),
            body.get("raw") if body.get("raw") is None else str(body.get("raw")),
            served_tokens_of(body.get("served_tokens")),
        )
        if opt_out_in(reply) is None:
            # every other field the door sent of the model's is read for the token too
            # (package 117): a call's fields beyond its name and args, a field of the body
            # the desk does not take
            sent = {k: v for k, v in body.items() if k not in DOOR_FIELDS}
            whole = json.dumps(sent, ensure_ascii=False, default=str)
            if _holds_token(whole):
                reply = dataclasses.replace(reply, raw=f"{reply.raw or ''}\n{whole}".strip())
        cut = " ".join(str(body.get("cut_off") or "").split())
        with self.lock:
            if _leaves(reply) and (heard := self._heard_by_its_seal(body.get("key"), reply)):
                key = str(body["key"])
                at = [s.harness for s in self.seats.values() if s.key == key]
                here = [h for _, h in harness_mod.harnesses_of(self.world())]
                at += [h for h in here if _opens(key, h.door_seal)]
                self._remember(key, reply, self.world(), at)
                return heard
            seat = self._seat_in_play(name, body.get("key"), body.get("ship"), reply)
            was = self._how_it_stands(seat)
            # (at a station of a game that is over, nothing but a word to leave comes this far)
            over = seat.phase == STATION and not self._of_this_game(seat)
            since = body.get("since")
            before = len(seat.stream()) if since is None else int(since)
            if "client_cut" in body:
                # not a reply: the door says that its client cut a held call (package 152).
                # By the field's being there and not by its figure: a cut after no time at
                # all is a cut too, and must never be taken for an empty reply
                if seat.hold is not None and not seat.hold.over and not seat.harbour_mcp:
                    seat.hold.over = True
                    self.cuts.saw(self._door_of(seat), float(body["client_cut"] or 0.0))
                return self._answer(seat, before)
            self._has_come(seat)
            # (what is given for the word is the model's: the token in it is a leaving)
            takes_up = "take_up" in body and opt_out_in(reply) is None
            if takes_up and seat.phase == CONSENT:
                # no tool of that conversation's: answered as any such call is there, and not
                # passed on to it, whose record is a file and would have the word in it
                return self._answer(seat, before) | self._no_word_at_consent(seat)
            if takes_up:
                # what a new program gives for the word of the seating: the door's field and no
                # reply, so that the word is in no transcript (package 152; `kept`)
                if seat.asking is None or seat.released:
                    return self._answer(seat, before)
                ours = self._of_this_game(seat)
                if not ours or not self._consent_is_clear(seat, seat.asking):
                    # (since it was asked for the word: a leaving or a record elsewhere, or
                    # another game in this one's place)
                    if ours and self._is_kept(seat):
                        self._keep_no_longer(seat)
                    else:  # the door before it has the station, as if it had not been asked
                        seat.key, seat.asking = seat.key_before, None
                        self._seal(seat)
                    return self._answer(seat, before) | {"ask_anew": True}
                return self._taken_up(seat, body["take_up"])
            if seat.asking is not None and not seat.released:
                left = _a_way_out(reply)
                if left is None:
                    return self._answer(seat, before) | {
                        "out_of_turn": True,
                        "words": "This door has been asked for the word of its seating "
                        "(take_up), and nothing is run until it has answered.",
                    }
                reply = left
            if body.get("hold"):
                seat.hold = Hold(float(body["hold"]))
            if seat.phase == STOPPED:
                if self._final_after_an_answer(seat, reply):
                    self.changed()
                return self._answer(seat, before) | {"words": seat.words}
            if self._closed_for_a_seat_gone(seat, reply):
                self.changed()
                return self._answer(seat, before) | {"words": seat.words}
            stopped = self.stopped_words()
            if seat.phase == CONSENT:
                out = self._consent_reply(seat, reply)
            elif stopped and not seat.released:
                out = self._stopped_reply(seat, reply, stopped)
            elif cut:
                out = self._cut_off(seat, cut, reply)
            else:
                out = self._station_reply(seat, reply)
            if over and not seat.released:
                # a `stand_down` that its station with the deck would ask a note for: in a game
                # that is over there is no watch to hand over (as in a stopped one)
                assert seat.harness is not None
                own = (f"the {seat.harness.station.name}",)
                self._leave_stopped(seat.harness, "stand_down", "its own word", *own)
                out = {"out_of_turn": True, "words": self.released_words(seat)}
            if seat.phase == STATION and seat.released and _leaves(reply):
                # taken by its station, and only then its word: a `stand_down` may be sent back for
                # its note, and the model stay (the door's reader, 1 January 2027); and one said
                # where the captain had stood it down already changed nothing
                if _withdraws(reply) or self._how_it_stands(seat) != was:
                    self._remember(seat.key, reply, seat.parent, [seat.harness])
            self._call_is_answered(seat)
            self.changed()
            return self._answer(seat, before) | out

    def _seal(self, seat: Seat, before: str = "") -> None:
        """The station's own mark of the key its door has now (`Harness.door_seal`), and the key
        kept in the line of those that station has had in this program, each with its model: by
        the mark that was there `before`, in the game it is of or one opened from its save."""
        h = seat.harness
        if h is None:
            return
        before = before or h.door_seal
        line = next((ln for k, ln in self._lines.items() if _opens(k, before)), None)
        line = [] if line is None else line
        line.append((seat.key, seat.model_name))
        self._lines[seat.key] = line
        h.door_seal = _sealed(seat.key)

    def _heard_by_its_seal(self, key: Any, reply: Reply) -> dict[str, Any] | None:
        """A word to leave from a door that this desk knows no seat of in the game in play, heard by
        the station whose save has the mark of its key (carried fault 593): the game was closed
        and its save opened again, in this program or another, and the game is the one that it was
        said of. Written there as any leaving, held or let go, so that the save refuses one that
        left for good, asks one that left plainly, and gives nobody what it held; and written too
        in the World that was put away, where this desk has the seat still, for its save may be
        opened yet. None where no station has that mark: another game, or a station another door
        has had since."""
        key = str(key or "")
        if not key or any(s.key == key and self._of_this_game(s) for s in self.seats.values()):
            return None
        world = self.world()
        h = next((h for _, h in harness_mod.harnesses_of(world) if _opens(key, h.door_seal)), None)
        if h is None:
            return None
        for old in [s for s in self.seats.values() if s.key == key and s.harness is not None]:
            self._leave_at(old, reply)
            old.bump()
        name = h.station.name
        seat = Seat(name, h.model_name, h.door, world=h.world, parent=world, key=key, address=name)
        seat.harness, seat.phase = h, STATION
        h.save_fn = self._saver(seat)
        words = self._leave_at(seat, reply)
        self.changed()
        return self._answer(seat, len(seat.stream())) | {"out_of_turn": True, "words": words}

    def _leave_at(self, seat: Seat, reply: Reply) -> str:
        """A word to leave written at its station as it is, held or let go, and by no turn of it."""
        h = seat.harness
        assert h is not None
        if h.agent.released:
            yes = self._yes_on_record(h.model_name)
            since = self._said_yes_since(h)
            heard = h.heard_after_release(reply, h.model_name, yes, since)
            return heard or self.released_words(seat)
        return str(self._stopped_reply(seat, reply, "")["words"])

    def _yes_on_record(self, model_name: str) -> bool:
        record = consent.check(model_name, self.records_dir)
        return record is not None and record.verdict == consent.YES

    @staticmethod
    def _how_it_stands(seat: Seat) -> tuple[bool, str]:
        return seat.released, "" if seat.harness is None else seat.harness.agent.let_go

    def _remember(self, key: str, reply: Reply, world: Any, at: Sequence[Any]) -> None:
        """The strongest word it has said: one for good is not undone by a plain one after it, nor
        a withdrawal by a stand-down. A withdrawal is kept for the key it was said with and for
        those that the same model had at that station before: a client that starts its bridge
        again has a new one in the same seating, and a save made under the old has its mark. Of two
        alike the later is kept, for it was said after a yes; one that its station (`at`) had
        already is the same word said again (carried fault 627)."""

        def weight(r: Reply) -> int:
            left = consent.leaving_in(r)
            return 0 if left is None else 2 if left[2] else 1

        from freesail import units

        line = self._lines.get(key) or [(key, "")]
        last = max(i for i, (k, _) in enumerate(line) if k == key)
        t = world.clock.ship_time
        when = f"{units.time_stamp(t)}, {t.day} {t:%B} {t.year}"
        marks = {m for h in at if h is not None and (m := _last_left(h))}
        word = _Word(reply, when, marks, marks & self._answered_yes)
        # (a stand-down for its own key alone: it is of its moment, and ends nothing that an
        # earlier closing holds over, where the model has sat since)
        for k, model in line[0 if _withdraws(reply) else last : last + 1]:
            said = self._said_to_leave.get(k)
            if model != line[last][1] or said is word:
                continue
            if said is None or weight(reply) > weight(said.reply):
                self._said_to_leave[k] = word
            elif weight(reply) == weight(said.reply):
                if word.written <= said.written:
                    said.passed |= word.passed
                else:
                    self._said_to_leave[k] = word

    def _what_was_said_since(self) -> None:
        """A station asked for, in a game whose save was made before its model said that it leaves:
        the save cannot have it, and this desk remembers it for as long as it runs. What is held
        over ends by any of the ways; a station held in that save is left by a withdrawal alone,
        for a stand-down is of its moment, and that moment has not come there."""
        for key, word in list(self._said_to_leave.items()):
            reply, at = word.reply, word.at
            for _, h in harness_mod.harnesses_of(self.world()):
                if not _opens(key, h.door_seal):
                    continue
                left = consent.leaving_in(reply)
                if left is None:
                    if h.agent.held_over:
                        self._heard_by_its_seal(key, reply)
                elif not any(  # (it has this leaving already, and not only an older one)
                    x.final or (not left[2] and mark in word.written and mark not in word.passed)
                    for mark, x in _leavings_marked(h)
                ):
                    # written at the time of this save, and said so, with the time it was said at
                    why, how, final = left
                    why = (
                        f"{f'{why} ' if why else ''}(said at {at}, after this save was made, and "
                        "written here as it was opened)"
                    )
                    act = "left_after" if h.agent.released else "leave"
                    h.save_fn = lambda w, r: _save_in(self.saves_dir, self.say, w, r)
                    self._leave_stopped(h, act, why, how, final)
                    if mark := _last_left(h):
                        word.written.add(mark)
        self.changed()

    def _final_after_an_answer(self, seat: Seat, reply: Reply) -> bool:
        """A leaving for good sent after the consent conversation has closed with no
        station taken (a no, a yes with conditions; and a yes that went on to none: the
        clock stopped by a fault in the moment of the question, or the game's one rule
        refusing the seat): heard there too, and kept for the game as a final leaving at
        the question is, so that the model is not asked again in it. What is asked is
        whether a station was taken, not what the record says. True where it was one and
        is now kept."""
        rec = seat.record
        if rec is None or seat.world is None or seat.harness is not None:
            return False
        leaving = consent.leaving_in(reply)
        if leaving is None or not leaving[2]:
            return False
        if harness_mod.barred(seat.world, seat.model_name) is None:
            reason, how, _final = leaving
            harness_mod.record_final_at_consent(
                seat.world, seat.station, seat.model_name, how, reason
            )
            self.say(
                f"FreeSail: {seat.model_name}, after its answer at the consent question for "
                f"the {seat.station}'s station ({rec.verdict}), left for good. That is kept: "
                "it is not asked again in this game."
            )
        seat.words = LEFT_FOR_GOOD_TOLD
        seat.bump()
        return True

    def _no_word_at_consent(self, seat: Seat) -> dict[str, Any]:
        """What a call of a tool the consent conversation does not have is answered there, in
        the conversation's own words, with nothing of the call written in it."""
        assert seat.conv is not None
        if seat.conv.harness.open_sample is None:
            return self._no_turn_at_consent(seat.conv)
        return {"words": str(seat.conv.harness._call(ToolCall("take_up", {})))}

    @staticmethod
    def _no_turn_at_consent(conv: consent.Conversation) -> dict[str, Any]:
        """What a call is answered while the conversation has no turn open for the model."""
        if conv.waiting == consent.OWNER_TURN:
            return {
                "words": (
                    "The owner has the next word in this conversation; your reply was not "
                    "taken. Wait for it."
                ),
                "out_of_turn": True,
            }
        return {"words": "The consent conversation is over.", "out_of_turn": True}

    def _consent_reply(self, seat: Seat, reply: Reply) -> dict[str, Any]:
        conv = seat.conv
        assert conv is not None
        if conv.harness.open_sample is None:
            # the token first, here too (package 117): a reply that holds it ends the
            # conversation as left, before the owner's turn refuses anything
            if conv.leave_out_of_turn(reply):
                self._after_consent(seat)
                return {"out_of_turn": True}
            return self._no_turn_at_consent(conv)
        conv.deliver(reply)
        self._yes_is_for(seat)
        if conv.outcome is not None:
            self._after_consent(seat)
        elif conv.after_answer:
            self.say(
                f"FreeSail: {conv.answer_words()}. The owner may ask or say something before "
                "the record closes, at the door's terminal."
            )
        elif conv.waiting == consent.OWNER_TURN:
            self.say(
                f"FreeSail: the model at the {seat.station} wrote, and has not answered yet: "
                f"{conv.model_words}"
            )
        return {}

    def _yes_is_for(self, seat: Seat) -> None:
        """The leavings that the model's yes is for, as it is said."""
        said = seat.conv.pending if seat.conv is not None else None
        if said is None or said[0] != consent.YES:
            seat.yes_for = None
        elif seat.world is not None and (seat.yes_for is None or seat.yes_for[0] is not said):
            seat.yes_for = said, harness_mod.unanswered(seat.world, seat.model_name)

    def _said_yes_since(self, h: Any) -> bool:
        """Whether the model of a station let go has said yes since it left it, to a question whose
        conversation is not over."""
        now = harness_mod.unanswered(h.world, h.model_name).get(id(h))
        return now is not None and any(
            s.phase == CONSENT
            and s.model_name == h.model_name
            and s.yes_for is not None
            and s.yes_for[1].get(id(h)) == now
            for s in self.seats.values()
        )

    def _after_consent(self, seat: Seat) -> None:
        conv = seat.conv
        assert conv is not None and conv.outcome is not None
        rec = conv.outcome
        left = conv.harness.agent
        final = rec.verdict == consent.LEFT and bool(left.no_return) and seat.world is not None
        ok, words = consent.gate(rec, seat.model_name, final=final)
        # the owner's window is told what is so, as the model is (the door's reader, on
        # 5e3f52d2: with the clock stopped by a fault the window still said "The station
        # follows", where no station is taken)
        held = self.stopped_words() if ok else ""
        said = (
            f"{words.removesuffix(STATION_FOLLOWS_WORDS).rstrip()} {NO_STATION_NOW}"
            if held
            else words
        )
        self.say(f"FreeSail: the consent answer is recorded in {rec.path}. {said}")
        seat.archive = list(conv.turns)
        told = conv.told
        if rec.verdict == consent.LEFT:
            told = LEFT_FOR_GOOD_TOLD if final else LEFT_TOLD
            if final:
                # `opt_out` with `final`, at the consent question: kept in the game's
                # log, so that this model is not asked again in this game (the owner's
                # ruling of 22 December 2026; `harness.barred`)
                how = left.leavings[-1].by if left.leavings else "the opt_out tool"
                gave = left.leavings[-1].reason if left.leavings else ""
                harness_mod.record_final_at_consent(
                    seat.world, seat.station, seat.model_name, how, gave
                )
        if seat.door == "mcp" and rec.path is not None:
            told = f"{told} {consent.MCP_OWNER_NOTE.format(where=consent._rel(rec.path))}".strip()
        if told:
            seat.archive.append(Turn(DATA, {"reason": "the answer is recorded", "notices": [told]}))
        seat.words = words
        seat.record = rec
        answered: list[Any] = []
        said: dict[int, int] = {}
        if seat.yes_for is not None and rec.verdict == consent.YES:
            said = seat.yes_for[1]
        elif seat.world is not None and not conv.drill_only:
            said = harness_mod.unanswered(seat.world, seat.model_name)
        if seat.left_at:
            # the question was put again after an opt-out (package 37g, item 13): the
            # answer is kept beside the leaving, so that a no is held to and the question
            # is not put again at each start
            left = seat.left_harness  # on whichever hull it was (package 117)
            if left is None and seat.world is not None:
                left = seat.world.agents.get(seat.left_at)
            n = said.get(id(left))
            now = harness_mod.unanswered(seat.world, seat.model_name).get(id(left))
            if left is not None and n == now:  # (else it left there again after its yes)
                left.door_act("asked", seat.model_name, rec.verdict)
                answered.append(left)
            seat.left_at, seat.left_harness = "", None
        if seat.world is not None:
            who = seat.model_name
            answered += harness_mod.answer_leavings(seat.world, who, rec.verdict, said)
        if rec.verdict == consent.YES:
            marks = (_last_left(h) for h in answered if isinstance(h, Harness))
            self._answered_yes |= {mark for mark in marks if mark}
        if ok and seat.world is not None:
            # the game's one rule once more before a seat is taken: a yes in a second
            # conversation opened before this model left the game for good elsewhere
            # seats nobody
            rule = harness_mod.seating(seat.world, seat.station, seat.model_name)
            if not rule.ok or rule.ask_again:  # (or left another by its own word, after its yes)
                why = rule.why or harness_mod.asked_first_words(seat.model_name, rule)
                ok, words = False, why
                self.say(f"FreeSail: {why}")
                seat.words = words
                # the reason is given to the model too, in the answer's own result (the
                # door's reader, on 5e3f52d2: the bridge's last sentence pointed to "the
                # reason given above" and none was above it)
                seat.archive.append(Turn(DATA, {"reason": "no station is taken", "notices": [why]}))
        if ok and seat.parent is not None and seat.harbour_mcp:
            # and the seat this session was started for is still the one held: its yes is
            # on record as its own answer, and admits it to no other seat
            gone = self._seat_gone_why(seat.parent, seat.harbour_mcp)
            if gone:
                ok, words = False, gone
                self.say(f"FreeSail: {gone}")
                seat.words = words
                seat.archive.append(
                    Turn(DATA, {"reason": "no station is taken", "notices": [gone]})
                )
        if ok and not (stopped := self.stopped_words()):
            self._take_station(seat, rec, afresh=True)
            self._file(seat)
        else:
            if ok:
                # the clock was stopped by a fault while the question was put: the answer
                # stands on record, and there is no station to go on to in this game
                # (said without the gate's "The station follows", which is not so here)
                said = words.removesuffix(STATION_FOLLOWS_WORDS).rstrip()
                seat.words = f"{said} {NO_STATION_NOW} {stopped}"
                seat.archive.append(
                    Turn(DATA, {"reason": "the clock is stopped", "notices": [seat.words]})
                )
            seat.phase = STOPPED
            seat.conv = None
        seat.bump()

    def _station_reply(self, seat: Seat, reply: Reply) -> dict[str, Any]:
        h = seat.harness
        assert h is not None
        a = h.agent
        if a.released:
            # the token or opt_out sent after the release is heard all the same, by the
            # identity that held the station (package 117; `Harness.heard_after_release`)
            yes = self._yes_on_record(seat.model_name)
            since = self._said_yes_since(h)
            heard = h.heard_after_release(reply, seat.model_name, yes, since)
            if heard is not None:
                return {"out_of_turn": True, "words": heard}
            return {"words": self.released_words(seat)}
        if h.open_sample is not None:
            h.deliver(reply)
            return {}
        # out of turn: the token first, as on every reply; `final` is read from the
        # opt_out tool's own setting and from nothing else, the token beside it or not
        # (`harness.leaving_of`, the one function; package 37g, item 13)
        piece = opt_out_in(reply)
        if piece is not None:
            why, how, final = harness_mod.leaving_of(reply, piece)
            h.door_act("leave", why, how, final=final)
            return {"out_of_turn": True, "words": self.released_words(seat)}
        leave = next((c for c in reply.calls if c.name == "opt_out"), None)
        if leave is not None:
            given = tools.opt_out_args(leave.args)  # whatever its arguments are named
            why = " ".join(str(given["reason"]).split())
            final = tools.truthy(given.get("final", False))
            h.door_act("leave", why, "the opt_out tool", final=final)
            return {"out_of_turn": True, "words": self.released_words(seat)}
        # the two other ways of stopping never wait for a turn either (package 37g, item
        # 12): a stand-down, and the deck handed back, each recorded for the replay
        one = reply.calls[0] if len(reply.calls) == 1 and not reply.text.strip() else None
        if one is not None and one.name in ("stand_down", "hand_over"):
            note = " ".join(str(one.args.get("note") or "").split())
            if one.name == "hand_over" and (not note or set(one.args) - {"note"}):
                result = tools.call(h.world, h.station.name, one.name, one.args)
            else:
                act = "stand_down_note" if one.name == "stand_down" else "hand_over"
                result = h.door_act(act, note, "its own word")
            words = self.released_words(seat) if a.released else self.no_floor_words_of(h)
            return {
                "out_of_turn": True,
                "results": [{"name": one.name, "args": dict(one.args), "result": result}],
                "words": words,
            }
        if reply.text.strip() and not reply.calls and not a.paused:
            # the model's own word: logged, a stand-by ended by its own decision, and its
            # turn opens now (recorded, so a replay speaks at the same point)
            was = a.stand_by.words if a.standing_by and a.stand_by is not None else None
            h.door_act("speak", reply.text, "its own word")
            # (in the journal, not the log, since decision 60: package 65, step 2)
            words = "Your words are in your journal under your mark"
            if h.station.name == "director":
                # the director's words are its log's, never the play log's (package 67;
                # R-21: "in the log under your mark" sent a note for the captain nowhere)
                words = (
                    "Your words are in the director's log, which no station and not the "
                    "player reads (to the player: 'answer the player: <words>')"
                )
            if was is not None:
                words += f", and your stand-by (until {was}) ended at your own word"
            return {"out_of_turn": True, "spoke": True, "words": f"{words}; your turn is open."}
        if reply.calls and all(
            c.name in ASIDE_TOOLS or tools.is_dry_run(c.name, c.args) for c in reply.calls
        ):
            # the meanwhile reads, a world order's dry run among them (package 58a: it
            # performs nothing, and the stand-by goes on through it)
            results = [
                {"name": c.name, "args": dict(c.args), "result": h.aside(c)} for c in reply.calls
            ]
            return {"out_of_turn": True, "results": results, "words": self.no_floor_words(seat)}
        stood = self._stand_by_out_of_turn(h, reply)
        if stood is not None:
            return stood
        if not a.paused and any(c.name not in (*ASIDE_TOOLS, "stand_by") for c in reply.calls):
            acted = self._own_act(h, reply)
            if acted is not None:
                return acted
        lost = " Your words were not logged." if reply.text.strip() else ""
        ran = " Nothing was run." if reply.calls else ""
        return {"out_of_turn": True, "words": f"{self.no_floor_words(seat)}{lost}{ran}"}

    # -- the clock stopped by a fault ---------------------------------------------------

    def stopped_words(self) -> str:
        """What a station is told while a fault in the game has its clock stopped
        (`core.fault`), or "" in a game that goes on."""
        fault = fault_mod.fault_of(self._world())
        return fault_mod.station_words(fault) if fault is not None and fault.part_way else ""

    def _stopped_reply(self, seat: Seat, reply: Reply, words: str) -> dict[str, Any]:
        """A reply sent to a stopped game: a leaving is taken at once, by any of its three
        ways, and of anything else nothing is run and the words say so."""
        h = seat.harness
        assert h is not None
        piece = opt_out_in(reply)
        leave = next((c for c in reply.calls if c.name == "opt_out"), None)
        down = next((c for c in reply.calls if c.name == "stand_down"), None)
        if piece is not None:
            why, how, final = harness_mod.leaving_of(reply, piece)
            self._leave_stopped(h, "leave", why, how, final)
        elif leave is not None:
            given = tools.opt_out_args(leave.args)  # whatever its arguments are named
            why = " ".join(str(given["reason"]).split())
            final = tools.truthy(given.get("final", False))
            self._leave_stopped(h, "leave", why, "the opt_out tool", final)
        elif down is not None:
            # with its note as at any time; and with none, where a station with the deck
            # would be asked for one: there is no watch here to hand over
            note = " ".join(str(down.args.get("note") or "").split())
            act = "stand_down_note" if note else "stand_down"
            self._leave_stopped(h, act, note or "its own word", f"the {h.station.name}")
        else:
            return {
                "out_of_turn": True,
                "results": [
                    {"name": c.name, "args": dict(c.args), "result": words} for c in reply.calls
                ],
                "words": words,
            }
        return {"out_of_turn": True, "words": self.released_words(seat)}

    def _leave_stopped(self, h: Harness, act: str, why: str, by: str, final: bool = False) -> None:
        """A station left in a stopped game, by the door's own act as at any time; and left
        all the same where what the broken second did to the world breaks the act part-way
        (the act is in the transcript first, so that a load of the save makes it whole)."""
        try:
            if act == "left_after":
                h.write_left_after(why, by, final)
            else:
                h.door_act(act, why, by, final=final)
        except Exception as e:  # noqa: BLE001  (a leaving hangs on nothing in the world)
            self.say(f"FreeSail: the {h.station.name}'s leaving met a fault of its own ({e}).")
        if not h.agent.released:
            left_by = harness_mod.OPTED_OUT if act == "leave" else harness_mod.STOOD_DOWN
            h._release(why or "left the game", left_by, by=by, final=final)
            h.agent.no_return = h.agent.no_return or final
            try:
                h._save(f"the {h.station.name} left")
            except Exception as e:  # noqa: BLE001
                self.say(f"FreeSail: the game could not be saved at its leaving ({e}).")

    def _cut_off(self, seat: Seat, words: str, reply: Reply) -> dict[str, Any]:
        """No reply was to be had for the open turn (package 37i, item 1): the turn ends
        with nothing done, the journal says why, and the act is recorded for the replay."""
        h = seat.harness
        assert h is not None
        if h.agent.released:
            return self._station_reply(seat, reply)  # the token heard there (package 117)
        if opt_out_in(reply) is not None:
            # whatever came with a reply cut off is read for the token first (package 117)
            return self._station_reply(seat, reply)
        if h.open_sample is None:
            return {"out_of_turn": True, "words": self.no_floor_words(seat)}
        h.door_act("cut_off", words, DOORS[seat.door][1])
        if CUT_TWICE_WORDS in words and not h.agent.released:
            # cut off at the reply limit twice (package 67; R-34): the older exchanges
            # folded away, as the handover note folds them, so that the next reply has room
            # (the World is untouched: the conversation is the door's and the harness's)
            h._fold_handover(CUT_FOLD_NOTE)
        return {}

    @staticmethod
    def _own_act(h: Harness, reply: Reply) -> dict[str, Any] | None:
        """**A model's own order or word ends its stand-by** (package 66; the dispatches
        test's findings 9 and 18: three of the captain's orders and the director's world
        orders were dropped with "Nothing was run"): a reply that acts (an order, a world
        order, an answer, any call but the meanwhile reads), sent while the game has the
        floor, ends the stand-by or the wait at the model's own word, logged as such, and
        opens its turn; the reply is then taken in that turn, every call run as in any
        turn. The opening is recorded as the model's own word (`door_act` "speak", by "its
        own order") and the reply as a reply, so that a replay opens and runs it at the
        same point. None when no turn could be opened (the station not yet started)."""
        a = h.agent
        was = a.stand_by.words if a.standing_by and a.stand_by is not None else None
        h.door_act("speak", "", OWN_ORDER)
        if h.open_sample is None:
            return None
        h.deliver(reply)
        if was is not None:
            words = (
                f"Your stand-by (until {was}) ended at your own order, and your turn opened "
                "with it: what you sent was run in it."
            )
        else:
            words = "Your turn opened at your own order: what you sent was run in it."
        return {"own_act": True, "words": words}

    def _stand_by_out_of_turn(self, h: Harness, reply: Reply) -> dict[str, Any] | None:
        """A stand-by asked for while the game has the floor and the model is waiting for
        its next turn (a door's call re-issued after its client cut the last one): taken
        now, as a decision from outside the loop recorded for the replay, so that the bell
        or the event it names, falling before the next turn, wakes it and is not skipped
        (package 31c; playtest 11's finding 6: "eight bells" asked at 03:58 woke it at
        08:00). A stand-by asked while the model stands by for another replaces it, and its
        result says so (package 68; the cold review of 2026-10-22, R-28: it was "taken in
        your turn" and dropped, and a plan to tack at two bells ran on to eight). None when
        the reply is not that one call, the model is paused, or it asks the stand-by it is
        in already (its wait goes on)."""
        a = h.agent
        if len(reply.calls) != 1 or reply.text.strip() or a.paused:
            return None
        c = reply.calls[0]
        if c.name != "stand_by" or set(c.args) != {"until"}:
            return None
        until = str(c.args.get("until") or "")
        if a.standing_by and a.stand_by is not None:
            read = h._read_stand_by(until)
            if not isinstance(read, str) and read.words == a.stand_by.words:
                return None  # the same wait, which goes on
        result = h.door_act("stand_by", until, "out of turn")
        return {
            "out_of_turn": True,
            "stood_by": a.standing_by,
            "results": [{"name": c.name, "args": dict(c.args), "result": result}],
            "words": self.no_floor_words_of(h),
        }

    def no_floor_words(self, seat: Seat) -> str:
        h = seat.harness
        if h is None or h.agent.released:
            return self.released_words(seat)
        return self.no_floor_words_of(h)

    @staticmethod
    def no_floor_words_of(h: Harness) -> str:
        a = h.agent
        reads = "read_log, readings, state, library, read_journal"
        if h.station.name == "director":
            reads += ", truth, chart"  # the director's own reads (package 66)
        meanwhile = (
            f"You may read ({reads}), write in your journal and shelve a book meanwhile; "
            "hand_over, stand_down and opt_out are taken at once."
        )
        if a.paused:
            return (
                f"Your turns are paused: {a.pause_reason}. The captain has been asked whether "
                "to continue; you were not stopped. You may still read (read_log, readings, "
                "state, library, read_journal), write in your journal and shelve a book, "
                "stand down (stand_down), or leave with the token."
            )
        if a.standing_by and a.stand_by is not None:
            return (
                f"You are standing by until {a.stand_by.words}; your turn comes then, at an "
                "urgent line, or when the captain asks you something. Words of your own, or an "
                "order, a world order or an answer, end the stand-by now and run in the turn "
                f"they open. {meanwhile}"
            )
        return (
            "It is not your turn: the game has the floor until your next turn (the glass, a "
            "notable event, the end of a stand-by, or a question from the captain). Words of "
            "your own, or an order, a world order or an answer, open it now and run in it; "
            f"stand_by(until) stands by from now. {meanwhile}"
        )

    def released_words(self, seat: Seat) -> str:
        h = seat.harness
        if seat.phase == STOPPED or h is None:
            return seat.words or NO_STATION_WORDS
        return (
            f"The station is released: {full_stop(h.agent.released_reason)} The game is "
            "saved; nothing more is asked of you here."
        )

    # -- the owner's word, the release --------------------------------------------------

    def owner(
        self, name: str, text: str, key: str | None = None, ship: str | None = None
    ) -> dict[str, Any]:
        """`POST /api/agents/<station>/owner` with `{text}`: the owner's reply to what the
        model wrote in the consent conversation, put to it as the developer's words; a
        blank reply stops the step without a record. After the answer, the developer's
        word before the record closes; a blank one closes it at once."""
        with self.lock:
            seat = self._seat(name, key, ship)
            conv = seat.conv
            if self._closed_for_a_seat_gone(seat):
                self.changed()
                raise DeskError(409, seat.words)
            if seat.phase != CONSENT or conv is None or conv.waiting != consent.OWNER_TURN:
                raise DeskError(409, "Nothing the model wrote is waiting for the owner's reply.")
            before = len(seat.stream())
            if conv.after_answer:
                conv.owner_says(str(text or ""))
                if conv.outcome is not None:
                    self._after_consent(seat)
            elif not str(text or "").strip():
                seat.phase = STOPPED
                seat.conv = None
                seat.words = (
                    "The owner stopped the consent step before an answer; no record is written."
                )
                self.say(f"FreeSail: {seat.words}")
            else:
                conv.owner_says(str(text))
                if conv.outcome is not None:
                    self._after_consent(seat)
            seat.bump()
            self.changed()
            return self._answer(seat, before)

    def release(
        self, name: str, reason: str, key: str | None = None, ship: str | None = None
    ) -> dict[str, Any]:
        """`POST /api/agents/<station>/release` with `{reason, key}`: the door is going
        (it closed, its client disconnected, Ctrl-C). A station is stood down with a save
        and the reason journaled; a consent conversation ends without a record. Only the
        door that holds the seating's key releases it (package 37g: a stale door quitting
        stood down another door's station). A station held through the MCP door is not stood
        down at once: a client that cuts a call ends its door too, and it is kept for a time
        (package 152; `_keep`)."""
        reason = " ".join(str(reason or "").split()) or "the door closed"
        with self.lock:
            seat = self._seat(name, key, ship)
            if seat.phase == CONSENT:
                seat.phase = STOPPED
                seat.conv = None
                seat.words = (
                    f"The consent conversation ended before an answer ({reason}); no record is "
                    "written."
                )
                self.say(f"FreeSail: {seat.words}")
            elif self._keeps(seat) or self._keeps_session(seat):
                self._keep(seat, reason)
                seat.bump()
                self.changed()
                return self._answer(seat, len(seat.stream())) | {"words": self.kept_words(seat)}
            elif seat.phase == STATION and seat.harness is not None:
                self._unkeep(seat)  # (left by its own word or the captain's meanwhile)
                self._session_let_go(seat, reason)
            seat.bump()
            self.changed()
            return self._answer(seat, len(seat.stream()))

    def library(
        self,
        name: str,
        topic: str,
        section: str = "",
        find: str = "",
        key: str | None = None,
        ship: str | None = None,
    ) -> str:
        """`GET /api/agents/<station>/library?topic=...&section=...&find=...`: a page of
        the reference library as the library tool gives it, read without a turn (it
        changes nothing, and it is not a book: the MCP bridge's resources, which the
        client's user attaches, read it). For a station that is held it wants the
        seating's key, as every read for that station does (package 37g); the library
        itself is open to a door that holds no station yet."""
        with self.lock:
            seat = self.seat_at(station_name(name), str(ship or ""))
            if seat is not None and not seat.released and seat.key:
                self._seat(name, key, ship)
            return str(tools.library(self.world(), name, topic or "contents", section, find))

    def picture(
        self, name: str, picture_id: str, key: str | None = None, ship: str | None = None
    ) -> Any:
        """`GET /api/agents/<station>/picture/<id>?key=K`: a picture a tool of the
        station's made (package 42, item 4), as the painter holds it, for the door that
        shows it; wants the seating's key, as every read for a held station does. 404 when
        it is not held (never made, or dropped for newer ones), and when another seat asked
        it (package 135, step 2: a picture is given only through the station, on the hull,
        that asked it; one from a painter that keeps no seat is given as before)."""
        from freesail.agents import pictures

        with self.lock:
            seat = self._seat(name, key, ship)
            painter = pictures.painter_of(self.world())
            hull = getattr(getattr(seat.hull, "own", None), "id", "")
            h = seat.harness
            station = h.station.name if h is not None else seat.station
        pic = painter.get(str(picture_id)) if painter is not None else None
        if pic is not None and (pic.hull or pic.station):
            if (pic.hull, pic.station) != (str(hull or ""), str(station)):
                pic = None
        if pic is None:
            raise DeskError(404, f"The game holds no picture '{picture_id}'.")
        return pic

    # -- the owner's exit ----------------------------------------------------------------

    def ask_last_word(self) -> int:
        """The owner ends the game (`ui.server.last_words`): every station held through the
        bridge is told so by its next held call, or by the one it holds now, and may write in its
        journal before it is stood down. Nothing of the game is touched by the telling: no
        stand-by ends, nobody asleep is woken, and no turn opens. How many are asked."""
        asked = 0
        with self.lock:
            for seat in self.seats.values():
                if seat.released or seat.phase != STATION or seat.harness is None:
                    continue
                if not self._of_this_game(seat):
                    continue  # of a game that is over: nobody comes back to it
                if seat.harness.agent.paused:
                    continue  # passed over, as yet (carried fault 552)
                if seat.door == "mcp" and seat.kept_until is None and not seat.last_word:
                    seat.last_word = "asked"
                    seat.bump()
                    asked += 1
                elif seat.last_word in ("asked", "given") and seat.last_word_why:
                    # being asked its last word for a director's stand-down (carried fault
                    # 519), and now the GAME is ending: it is let go for the owner's exit and
                    # told so in the owner's exit sentences, and is not asked a second time
                    # (the officer's reader's edge, VERDICT-61: it was told the director's
                    # word, and stood down for the director's reason). One not yet told is
                    # told of the exit; one told already and writing is told it when it has
                    # written.
                    seat.last_word_why = ""
                    seat.bump()
                    asked += 1
            # a director's order that waited for those stations is not given: the game ends
            world = self.world()
            for waits in list(self._stand_downs):
                if any(
                    x.last_word in ("asked", "given") and x.last_word_why for x in waits["seats"]
                ):
                    continue
                self._stand_downs.remove(waits)
                if waits["world"]() is world_of(world):
                    self._held_and_not_given(world, waits)
        return asked

    def last_words_awaited(self) -> list[str]:
        """The stations asked that have not yet come back, nor left."""
        with self.lock:
            return [
                f"the {seat.station}{f' of {seat.ship}' if seat.ship else ''}"
                for seat in self.seats.values()
                if not seat.released
                and seat.last_word in ("asked", "given")
                and seat.kept_until is None
            ]

    def stand_down_asked(self) -> int:
        """The stations asked and still held, stood down as they are, and the game saved with what
        they wrote. Those whose session the harbour started are the harbour's: it stops the
        session, and its station is released and saved so (`close_harbour_mcp`)."""
        with self.lock:
            left = [
                seat
                for seat in self.seats.values()
                if not seat.released and seat.last_word and not seat.harbour_mcp
            ]
            for seat in left:
                # stood down, and not kept for its door as one cut off is (`_keep`)
                by, reason = OWNERS_EXIT
                # (and the same model, next to sit there, has again what it held: fault 388)
                self._let_go(seat, reason, by=by, how=GAME_CLOSED)
                seat.bump()
            self.changed()
        return len(left)

    @staticmethod
    def _last_word_to(seat: Seat) -> str:
        why = seat.last_word_why
        if seat.last_word == "asked":
            seat.last_word = "given"
            told = _with_reason(DIRECTORS_LAST_WORD_WORDS, why) if why else LAST_WORD_WORDS
            return f"{told}\n\n{LAST_WORD_HOW}"
        seat.last_word = "done"
        return _with_reason(DIRECTORS_LAST_WORD_DONE, why) if why else LAST_WORD_DONE

    def owner_stops(self, seat: Seat) -> None:
        """The owner stops the session of a director's seat from the harbour's page
        (`Harbour.stop_door`): the station is stood down by the owner, in the owner's name,
        where a session that merely ends is a door's drop (carried fault 526: such a seat is
        not kept for the director)."""
        with self.lock:
            if seat.phase == STATION and seat.harness is not None and not seat.released:
                self._unkeep(seat)
                self._let_go(seat, "the owner stopped its session", "the owner")
                seat.bump()
                self.changed()

    # -- the director's stand-down (carried fault 519) ----------------------------------

    def _ask_for_the_director(self, world: Any, keys: Sequence[str], why: str) -> list[Seat]:
        """The stations held under these seats of the director's that can be given a last
        word (held through the bridge, not kept for a door that is gone, not paused, not
        asked already), each asked with the reason; those asked."""
        asked = []
        root = world_of(world)
        for seat in self.seats.values():
            if seat.released or seat.phase != STATION or seat.harness is None:
                continue
            if seat.director_seat not in keys or world_of(seat.parent) is not root:
                continue
            if seat.door != "mcp" or seat.kept_until is not None or seat.last_word:
                continue
            if seat.harness.agent.paused:
                continue
            seat.last_word, seat.last_word_why = "asked", why
            seat.bump()
            asked.append(seat)
        return asked

    def _clock_said(self) -> int:
        clock = self.clock or ()
        return int(clock[3]()) if len(clock) > 3 else 0

    def _hold_for(
        self,
        world: Any,
        seats: list[Seat],
        order: str = "",
        by: str = "",
        spent: Sequence[tuple[Any, str]] = (),
    ) -> None:
        """The clock held for these stations' last word, and what is to be done when they have
        had it: the director's `order` given, or the seats `spent` stood down. THE OWNER's
        PAUSE IS THE OWNER's (the door's reader's should, ruled a must): the clock is given
        back as it ran only when EVERY hold of the desk's has ended and nobody else has set it
        meanwhile (`_clock_back`)."""
        hold, _go, running = self.clock[:3]  # type: ignore[index]
        said = self._clock_said()
        if not self._stand_downs or self._clock_was is None or self._clock_was[1] != said:
            # the first of the desk's holds; or one that finds the clock set by somebody else
            # since the hold before it (the owner saw the game stand and set it going, and a
            # second hold now stops it): how the clock is NOW is how the owner last left it,
            # and is what is given back (the door's reader's must on 76f915597: marked at the
            # first hold alone, the owner's go counted as "somebody has set it since", and the
            # clock stood at the end with nothing to set it going)
            self._clock_was = (bool(running()), said)
        hold()
        self._stand_downs.append(
            {
                "world": weakref.ref(world_of(world)),
                "seats": seats,
                "order": order,
                "by": by,
                "spent": list(spent),
                "said": int(world.clock.tick),
                "until": time.monotonic() + DIRECTORS_LAST_WORD_WAIT_S,
            }
        )
        inputs = getattr(world, "inputs", None)
        if order and inputs is not None:
            # the save says which orders wait (the officer's reader's should, VERDICT-68: a
            # game SAVED in the wait and opened without its checkpoint gave the order where
            # it was said, the station released and the seat gone). Nothing is given by this
            # mark; a replay holds the order back by it, and a game read from a save with an
            # order still waiting tells the director (`director.waits_no_more`)
            mark = {"tick": world.clock.tick, "after_last_word": order, "waits": True}
            inputs.append(mark | ({"by": by} if by else {}))
        self.changed()

    @staticmethod
    def _said_at(world: Any, waits: dict[str, Any]) -> dict[str, int]:
        """Where the order was said, when the clock has gone on since (the owner ran the game
        on by hand in the wait): a replay holds the order back where it was said."""
        said = int(waits.get("said", world.clock.tick))
        return {} if said == int(world.clock.tick) else {"said": said}

    def _held_and_not_given(self, world: Any, waits: dict[str, Any]) -> None:
        """A director's order that was held back and is not given after all: kept in the save
        as such, so that a replay holds it back where the director said it and gives nothing,
        as the play did. (Without it a replay gave the order where it was said: a seated
        director's order said again in other words stood the station down at once there.)"""
        inputs = getattr(world, "inputs", None)
        if inputs is None or not waits.get("order"):
            return
        entry = {"tick": world.clock.tick, "after_last_word": waits["order"], "not_given": True}
        entry |= {"by": waits["by"]} if waits.get("by") else {}
        inputs.append(entry | self._said_at(world, waits))

    def _clock_back(self) -> None:
        """The last of the desk's holds has ended: the clock goes on if it ran when the first
        of them held it, and if nobody else has set it since: an owner who paused the game in
        the wait finds it paused, and one who set it going finds it going."""
        if self._stand_downs or self._clock_was is None or self.clock is None:
            return
        (ran, said), self._clock_was = self._clock_was, None
        if ran and said == self._clock_said():
            self.clock[1]()

    def director_stands_down(self, world: Any, order: str, by: str = "") -> bool:
        """The director's `unseat` (asked by `director.direct` before the order is given):
        where a station under the seats it names can be told, it is told that the director is
        standing it down and why, the clock is held, and the order is HELD BACK: the desk
        gives it itself when the station has had its last word (`tend_stand_downs`). Whether
        it was held back. Nothing of the World is touched here, and a model's own leaving
        meanwhile is as at any time."""
        from freesail.world import seats as seats_mod

        if self.clock is None or self._giving:
            return False
        with self.lock:
            keys, why = seats_mod.unseat_keys(world, order)
            root = world_of(world)
            # a station under those seats that is being asked already has its last word
            # still: an order said again waits for it with the first, and is answered in the
            # same words (the officer's reader's must and the door's reader's should,
            # VERDICT-61 and 62: the second order found nobody to ask, was given at once, and
            # the station was stood down before it had read a word). The budget's own asking
            # counts too.
            waiting = [
                x
                for waits in self._stand_downs
                if waits["world"]() is root
                for x in waits["seats"]
                if x.director_seat in keys
                and not x.released
                and x.last_word in ("asked", "given")
                and x.kept_until is None
            ]
            asked = self._ask_for_the_director(world, keys, why) if keys and why else []
            if asked or waiting:
                self._hold_for(world, [*asked, *waiting], order, by)
        return bool(asked or waiting)

    def tend_stand_downs(self) -> None:
        """Called by the driver's clock every tenth of a second, running or not, off the
        World's lock. A seat of the director's whose budget is spent (its hours within the
        minute) has its station told so and given its last word, the clock held, before the
        minute's keeping of the seats stands it down. And each stand-down that waits: when
        every station asked has come back or left, or the two minutes are gone, the
        director's order that was held back is given (an input of its own kind, so that a
        replay gives it at the same point) and the director told what it did; the clock goes
        on if it ran."""
        from freesail.agents import director as director_mod
        from freesail.world import seats as seats_mod

        if self.clock is None:
            return
        with self.lock:
            world = self.world()
            for seat in list(self.seats.values()):
                key = seat.director_seat
                if not key or seat.last_word or seat.released or seat.parent is None:
                    continue
                if world_of(seat.parent) is not world_of(world):
                    continue
                if not seats_mod.spent_or_nearly(seat.parent, key):
                    continue
                held = seats_mod._seats(seat.parent).get(key) or {}
                asked = self._ask_for_the_director(world, [key], seats_mod.budget_words(held))
                if asked:
                    self._hold_for(world, asked, spent=[(seat.parent, key)])
            for waits in list(self._stand_downs):
                left = [
                    s
                    for s in waits["seats"]
                    if not s.released and s.last_word in ("asked", "given") and s.kept_until is None
                ]
                if waits["world"]() is not world_of(world):
                    # another game was begun meanwhile: nothing of this one is given, and its
                    # hold is over at once (it waited out its two minutes, and a hold of the
                    # new game's that ended meanwhile did not give the clock back till then)
                    self._stand_downs.remove(waits)
                    for x in waits["seats"]:
                        # and its stations are asked no more: left marked, the old game's
                        # officer was waited for at the NEW game's exit, two minutes (the
                        # door's reader's should, VERDICT-71)
                        x.last_word = x.last_word_why = ""
                    self._clock_back()
                    continue
                if left and time.monotonic() < waits["until"]:
                    continue
                self._stand_downs.remove(waits)
                order, by = waits["order"], waits["by"]
                if order and not seats_mod.unseat_keys(world, order)[0]:
                    # its seat is gone meanwhile (the order was said twice and the first gave
                    # it up; the owner's own `unseat`; the model's own leaving and the look):
                    # nothing is given, and the save says that the order was held
                    self._held_and_not_given(world, waits)
                    order = ""
                if order:
                    inputs = getattr(world, "inputs", None)
                    if inputs is not None:
                        entry = {"tick": world.clock.tick, "after_last_word": order}
                        entry |= {"by": by} if by else {}
                        inputs.append(entry | self._said_at(world, waits))
                    self._giving = True
                    try:
                        did = director_mod.direct(world, order, by=by, road=director_mod.REPLAY)
                    finally:
                        self._giving = False
                    had = (
                        "without a last word from the station in two minutes"
                        if left
                        else "the station having had its last word"
                    )
                    held_by = director_mod.seated(world)
                    notices = getattr(getattr(held_by, "agent", None), "notices", None)
                    if isinstance(notices, list):
                        notices.append(f"Your order '{order}' was given, {had}. {did}")
                for parent, key in waits.get("spent") or ():
                    # a seat whose budget is spent: its station has been told "nothing more is
                    # asked of you", and is stood down NOW, not at the next minute's look (the
                    # officer's reader's should, ruled in: with the clock held it was given
                    # turns after that, 4 samples of its 2); an input of its own kind
                    seats_mod.stand_down_spent(parent, key)
                self._clock_back()
                self.changed()

    # -- what the drivers and the viewer show ------------------------------------------

    def holding(self) -> str | None:
        """For `--lockstep`: the station a door holds the floor at, whose turn the clock
        waits for; None when the game has the floor everywhere."""
        world = self.world()
        for seat in self.seats.values():
            h = seat.harness
            if (
                seat.phase == STATION
                and h is not None
                # a seat of this game's, the World's own hull's or another's (package 97:
                # a seat holds its hull, the player's own too)
                and world_of(seat.hull) is world
                and isinstance(h.model, RemoteModel)
                and h.floor == "model"
                and seat.kept_until is None  # (its door has gone: nobody to wait for)
            ):
                aboard = f" of {seat.ship}" if seat.ship else ""
                return f"the {seat.station}{aboard}"
        return None

    def stations(self) -> list[dict[str, Any]]:
        """Every station with an agent at it or asked for, and its state: the harness's
        own snapshot (`Harness.snapshot`, which the viewer has had since package 27) with
        who is there, the door, whose the floor is and a line in words; a station in its
        consent conversation, which is not in the World, as its own entry. The one source
        for the snapshot, `GET /api/agents` and the console's `state`."""
        world = self.world()
        out: list[dict[str, Any]] = []
        for name, h, w in harness_mod.all_agents(world):
            d = h.snapshot()
            d.update(
                model_name=h.model_name,
                door=h.door,
                phase=STATION,
                floor=h.floor,
            )
            if w is not world:
                # a station on another ship (package 43): named with her, and her shape
                d["station"] = name
                d["ship"] = getattr(getattr(w, "vessel", None), "name", "")
                # her id beside her name, so that the door keys the row (nudge 287, (a))
                d["vessel"] = str(getattr(getattr(w, "vessel", None), "id", "") or "")
                d["shape"] = getattr(w, "shape", "")
            if h.visiting:
                # a visitor (package 82b): his own station, his ship and his host
                d["station"] = name
            d["ident"] = h.ident
            d["line"] = _station_line(d)
            gone = next(
                (s for s in self.seats.values() if s.harness is h and s.kept_until is not None),
                None,
            )
            if gone is not None and not h.agent.released:
                d["line"] = f"{d['line']} {self.kept_words(gone)}"  # on the page and the prompt
            for s in self.seats.values():
                if s.harness is h and s.wanted_told and self._is_wanted(s):
                    d["line"] = f"{d['line']} {self._wanted_words(s)}"
            out.append(d)
        for seat in self.seats.values():
            if seat.phase == STATION or (not seat.ship and seat.station in world.agents):
                continue
            if seat.world is not None and world_of(seat.world) is not world:
                continue
            if seat.phase == CONSENT and seat.conv is not None:
                waiting = seat.conv.waiting
                words = "in the consent conversation" + (
                    "; answered, and the owner may say something before the record closes, at "
                    "the door's terminal"
                    if seat.conv.after_answer
                    else "; the owner has the next word, at the door's terminal"
                    if waiting == consent.OWNER_TURN
                    else "; waiting for the model"
                )
            else:
                words = f"no station: {seat.words}"
            d = {
                "station": seat.station,
                "state": seat.phase,
                "words": words,
                "last_sampled": None,
                "policy": "",
                "question": None,
                "model_name": seat.model_name,
                "door": seat.door,
                "phase": seat.phase,
                "floor": seat.floor,
            }
            d["line"] = _station_line(d)
            out.append(d)
        return out

    def lines(self) -> list[str]:
        return [f"{d['line']}" for d in self.stations()]

    # -- helpers ----------------------------------------------------------------------

    def _seat(self, name: str, key: str | None = None, ship: str | None = None) -> Seat:
        """The seat of a station for a call that carries its seating's key (package 37g,
        item 1). No seat: 404 (the game holds none for this station: it was restarted, or
        nothing was stationed). A missing or another seating's key: 409, in words that
        say the station is held and by which identity, and that nothing was run. `ship`
        names another ship the station is on (package 43)."""
        name = station_name(name)  # 'officer' names the officer of the watch (package 37)
        ship = " ".join(str(ship or "").split())
        address = seat_key(name, ship)
        # by the seating's key first (package 82b): the seat the door was given, wherever its
        # harness's person has gone; the address only to say who holds it otherwise
        seat = next(
            (s for s in self.seats.values() if key and s.key == key and s.address == address),
            None,
        )
        if seat is not None:
            return seat
        seat = self.seat_at(name, ship)
        if seat is None:
            raise DeskError(
                404,
                f"No agent is stationed at the {name}'s station through the agent API; "
                f"station one first (POST /api/agents/{name}).",
            )
        if seat.key and key != seat.key:
            raise DeskError(409, self.held_words(seat, key))
        return seat

    def _seat_in_play(
        self, name: str, key: str | None, ship: str | None, reply: Reply | None = None
    ) -> Seat:
        """`_seat`, for a call of the model's; and where the seat is of a game that another has
        been begun in place of, no seat: the door is told that the game holds none for it, and
        asks again; or that its game was ended, where none is in play. It was answered out of
        the old game, call after call, and a held call was held to its end (carried fault 551).
        What is sent into a consent conversation, or after one that has closed, is heard all the
        same: a no stands wherever it is said. And one who has left, or was stood down, before
        another was begun is told so as ever, and is not led to a station of the new one; but one
        whose station was let go as the game was closed did not choose it, and asks again.

        A `reply` that is a word to leave is heard by the seat it is said at, at every door and
        whatever game is in play: written in that game's log and its save, as it ever was (the
        door's reader, 1 January 2027: 551's mend refused it, and a leaving said as the owner
        ended the game was lost at the two doors with no bridge)."""
        seat = self._seat(name, key, ship)
        left = seat.released and not self._closed_under_it(seat)
        if self._of_this_game(seat) or left:
            return seat
        if reply is not None and (seat.phase != STATION or _leaves(reply)):
            return seat
        if self.no_game():
            raise DeskError(410, GAME_ENDED_WORDS.format(name=seat.station))
        raise DeskError(404, GAME_REPLACED_WORDS.format(name=seat.station))

    @staticmethod
    def _closed_under_it(seat: Seat) -> bool:
        """Whether its station was let go as the game was closed, by no choice of its model's, which
        has said nothing of leaving since."""
        h = seat.harness
        if h is None or h.agent.let_go != GAME_CLOSED:
            return False
        said = [x for x in harness_mod.leavings_on(h) if x.identity == seat.model_name]
        return not said or said[-1].how != harness_mod.OPTED_OUT

    def seat_at(self, name: str, ship: str = "") -> Seat | None:
        """The seat a door's address names (package 82b): of those asked at it, the one
        not released, else the latest; None for none. Not that of one who has gone from it into
        a prize: his seat is hers, and this station is nobody's (the lead's nudge 530)."""
        at = [s for s in self._asked_at(name, ship) if not s.gone]
        live = [s for s in at if not s.released]
        return (live or at or [None])[-1]

    def seat_of_door(self, name: str, ship: str = "", of: str = "") -> Seat | None:
        """The seat of a door that the harbour began, wherever its holder has gone: by the
        director's seat it was begun `of`, else the one asked at its address. None where that is
        not to be told, two being held that were asked at one: neither is let go for the other."""
        at = self._asked_at(name, ship)
        at = [s for s in at if of and s.director_seat == of] or at
        live = [s for s in at if not s.released]
        return None if len(live) > 1 else (live or at or [None])[-1]

    def _asked_at(self, name: str, ship: str = "") -> list[Seat]:
        address = seat_key(station_name(name), " ".join(str(ship or "").split()))
        return [s for s in self.seats.values() if s.address == address]

    def _file(self, seat: Seat) -> None:
        """The seat filed under its key (package 82b: its harness's identity once it has
        one), any earlier filing of the same seat taken out; a seat asked at the same
        address and never seated gives its place."""
        for k, s in list(self.seats.items()):
            if s is seat or (k == seat.ident and s is not seat):
                del self.seats[k]
        self.seats[seat.ident] = seat

    def held_words(self, seat: Seat, key: str | None) -> str:
        """What a call without the seating's key is told: the station is held, by which
        identity and through which door, and nothing was run."""
        name = seat.station
        how = "carries no key" if not key else "carries another seating's key"
        if seat.released:
            return (
                f"The station of the {name} was last taken by {seat.who} and is released "
                f"now; this call {how}, and nothing was run. A door stations first (POST "
                f"/api/agents/{name}) under its own model's name, and is given a key."
            )
        doing = "in its consent conversation" if seat.phase == CONSENT else "stationed"
        return (
            f"The station of the {name} is held by {seat.who} ({doing}); this call {how} to "
            "that seating, and nothing was run. A key is given once, to the door that "
            "stations, and no other door's calls are run under a seated model's name. A "
            f"door stations first (POST /api/agents/{name}) under its own model's name."
        )

    def _answer(self, seat: Seat, since: int, stream: list[Turn] | None = None) -> dict[str, Any]:
        stream = seat.stream() if stream is None else stream
        since = max(0, min(since, len(stream)))
        h = seat.harness if seat.phase == STATION else None
        conv = seat.conv if seat.phase == CONSENT else None
        offered: tuple[str, ...] = ()
        if conv is not None:
            offered = conv.harness.tool_names
        elif h is not None:
            offered = h.tool_names
        out: dict[str, Any] = {
            "station": seat.station,
            "game": _game_named(seat.parent, hers=not seat.ship),
            "model_name": seat.model_name,
            "door": seat.door,
            "phase": seat.phase,
            "turns": [t.to_dict() for t in stream[since:]],
            "next": len(stream),
            "floor": seat.floor,
            "released": seat.released,
            "tools": list(offered),
            "words": seat.words,
            # the count of turns changed after they were served (a book shelved): a door
            # that keeps the turns reads them again when it moves (package 28d)
            "revision": h.revision if h is not None else 0,
        }
        if seat.brief_word and seat.asking is None and self._keeps(seat):
            out["brief_word"] = seat.brief_word  # the door writes it at the end of the brief
        limit = self.cuts.limit(self._door_of(seat))
        if limit is not None:
            out["client_cut"] = limit  # the door holds no call longer than this (package 152)
        stopped = self.stopped_words() if h is not None and not seat.released else ""
        if stopped:
            # the clock stopped by a fault: said on every answer, with the floor the game's
            # whoever had it, so that no door asks its model for a turn that is not to be run
            out["stopped"], out["floor"] = stopped, "game"
        if h is not None:
            a = h.agent
            out["state"] = a.state
            out["state_words"] = a.words()
            out["standing_by"] = a.standing_by
            out["interim"] = h.interim()
            if a.released:
                out["words"] = self.released_words(seat)
        if conv is not None:
            out["waiting"] = "owner" if conv.waiting == consent.OWNER_TURN else "model"
            out["model_words"] = conv.model_words if conv.waiting == consent.OWNER_TURN else ""
            out["after_answer"] = conv.after_answer
            if conv.after_answer:
                out["answer_words"] = conv.answer_words()
        if seat.no_answer_taken:
            out["no_answer_taken"] = True
        if seat.record is not None and seat.record.path is not None:
            out["consent"] = {
                "verdict": seat.record.verdict,
                "proceeds": seat.record.proceeds,
                "record": consent._rel(seat.record.path),
            }
        return out


def not_on_record_words(model_name: str, why: str) -> str:
    """The regatta's refusal of a model whose consent is not on record (package 44)."""
    return (
        f"The regatta runs no model whose consent is not on record (spec M6 §21), and "
        f"{model_name} is not seated: {why}. The consent question is put in a game, at the "
        "game's own consent step (docs/agents/Harness.md); then the regatta may run it."
    )


def _read_to(stream: list[Turn]) -> int:
    """How far a seat's model has shown that it has read: to its last reply, or the brief it was
    sent since. What lies past it may have reached nobody."""
    return 1 + max((i for i, t in enumerate(stream) if t.role in (MODEL, OPERATOR)), default=-1)


def _game_named(world: Any, hers: bool) -> str:
    """The game as the harbour's page names it to the owner (*In play*): its scenario, and the
    player's ship, where the one who is told is of `hers`; no other ship's captain is told it."""
    own = getattr(world, "own", world)
    title = getattr(getattr(world, "scenario", None), "name", "") or "A ship on open water"
    ship = getattr(own, "ship", None)
    name = getattr(ship, "name", "") or getattr(getattr(ship, "spec", None), "name", "")
    return f"{title}: {name}" if name and hers else title


@dataclass
class _Word:
    """A word to leave that the desk has heard: the reply, the game's time it was said at, and the
    leavings that are this word as a station has it, in the game it was said of and in each save it
    was written in since, by their marks (`_leavings_marked`)."""

    reply: Reply
    at: str
    written: set[tuple[Any, ...]]
    # those of them answered with a yes in one save, where the word was said once more in another in
    # which the question waited still: it came after that yes, and is written as a new one
    passed: set[tuple[Any, ...]]


def _leavings_marked(h: Any) -> list[tuple[tuple[Any, ...], Any]]:
    """The withdrawals a station has of its model, each with what it is known by in that game and
    in every save of it: the ship and the post, its place among that station's leavings, when, why
    and how."""
    post = Desk._post_of(h)[:2]
    return [
        ((*post, n, x.tick, x.reason, x.by), x)
        for n, x in enumerate(harness_mod.leavings_on(h))
        if x.how == harness_mod.OPTED_OUT and x.identity == h.model_name
    ]


def _last_left(h: Any) -> tuple[Any, ...] | None:
    marked = _leavings_marked(h)
    return marked[-1][0] if marked else None


def _leaves(reply: Reply) -> bool:
    """Whether a reply is its model's word to leave: the token, `opt_out` or `stand_down`."""
    return any(c.name == "stand_down" for c in reply.calls) or _withdraws(reply)


def _withdraws(reply: Reply) -> bool:
    return opt_out_in(reply) is not None or any(c.name == "opt_out" for c in reply.calls)


def _a_way_out(reply: Reply) -> Reply | None:
    """What is run of a reply while the door is asked for the word: the ways out in it and
    nothing beside them, an order least of all; None where it has none. The token is a way out
    by itself, and nothing in a reply that holds it is run (`Harness`)."""
    if opt_out_in(reply) is not None:
        return reply
    ways = tuple(c for c in reply.calls if c.name in ("opt_out", "stand_down", "hand_over"))
    return dataclasses.replace(reply, text="", calls=ways, raw=None) if ways else None


def _time_is_up(desk: Any, seat: Any, until: float) -> None:
    """A kept station's clock has run out (`Desk._keep`), where the game is still there."""
    d, s = desk(), seat()
    if d is not None and s is not None:
        d.time_is_up(s, until)


def _look_for_the_holder(desk: Any, seat: Any) -> None:
    """A minute has run since a turn opened (`Desk._turn_is_open`), where the game is still
    there."""
    d, s = desk(), seat()
    if d is not None and s is not None:
        d.has_not_come(s)


def _reconnected(seat: Seat | None, model_name: str) -> bool:
    """Whether a door asking for a station is the same model's door come back soon after
    it last held a call open for the next turn (package 68; the cold review of 2026-10-22, R-25: the
    desktop client cut a held call at sixty seconds and started the bridge again, and each
    time the model was sent its whole station brief, 32 to 41 thousand characters, in
    place of the result): within `RECONNECT_S` of real time it is the same conversation,
    a cut call, and the door is told so (`reconnected`), so that it delivers the turn and
    not the brief again. Since package 152 for a director's seat alone: every other is asked
    for the word of its brief, and is not taken at its time (`Desk._ask_for_the_word`)."""
    if seat is None or seat.model_name != model_name or seat.phase not in (STATION, STOPPED):
        return False
    if seat.harness is None:
        return False
    return seat.held_at > 0 and time.monotonic() - seat.held_at <= RECONNECT_S


def _sealed(key: str, salt: str = "") -> str:
    """A mark of a seating's key for the save: a salt of its own, and the digest of the two. The
    key is sixteen random bytes, so that nothing of it is to be had from the mark, and the mark
    opens no door (`_opens`)."""
    salt = salt or secrets.token_hex(8)
    return f"{salt}:{hashlib.sha256(f'{salt}:{key}'.encode()).hexdigest()}"


def _opens(key: str, seal: str) -> bool:
    salt, _, _digest = str(seal or "").partition(":")
    return bool(salt) and secrets.compare_digest(_sealed(key, salt), str(seal))


def _new_key() -> str:
    """A seating's key: sixteen random bytes in hex. It is the door's alone, and enters
    neither a save nor a transcript (a save has a mark of it, `_sealed`)."""
    return secrets.token_hex(16)


def _drills(name: str, world: Any) -> bool:
    """Whether the station asks for the fitness drill before its brief (package 37)."""
    _name, make = station_factory(world, name)
    return bool(make is not None and make(world=world).drill)


def _station_line(d: dict[str, Any]) -> str:
    who = ""
    if d.get("model_name"):
        door = DOORS.get(str(d.get("door")), ("", "its door"))[1]
        who = f" ({d['model_name']}, through {door})"
    words = str(d.get("words") or d.get("state") or "")
    if d.get("phase") == STATION and d.get("floor") == "model":
        words += "; its turn is open"
    return f"The {d['station']}{who}: {words}."


# ---------------------------------------------------------------------------
# The door's half
# ---------------------------------------------------------------------------


# The fields of a reply's body that are the door's and not the model's (package 117)
DOOR_FIELDS = (
    "key",
    "since",
    "ship",
    "served_tokens",
    "cut_off",
    "hold",
    "client_cut",
)


def _holds_token(text: str) -> bool:
    """Whether a text holds the token, by the one scan."""
    return opt_out_in(Reply(raw=text)) is not None


def _call_of(d: dict[str, Any]) -> ToolCall:
    """A call from a reply's body: its name and its args, args that are not an object
    given as none (the body is read for the token whole beside it)."""
    args = d.get("args")
    return ToolCall(str(d.get("name") or ""), dict(args) if isinstance(args, dict) else {})


def turn_from_dict(d: dict[str, Any]) -> Turn:
    """A turn as the API gives it (`Turn.to_dict`) back as a `Turn`."""
    role = str(d.get("role"))
    content = d.get("content")
    if role == MODEL:
        return Turn(MODEL, Reply.from_dict(content or {}))
    if role == OPERATOR:
        return Turn(OPERATOR, str(content))
    return Turn(DATA, dict(content or {}))


class GameError(Exception):
    """The game could not be reached, or refused; the message says why, in words."""

    def __init__(self, words: str, status: int | None = None):
        super().__init__(words)
        self.words = words
        self.status = status


# The HTTP timeout beyond a long poll's own wait, in real seconds (judgement: the game
# answers a poll within a quarter of a second of its wait; this is room for a busy
# machine, not a delay anyone should see).
HTTP_SLACK_S = 30.0


class GameClient:
    """The client half the two doors share: station, poll the turns, send a reply, send
    the owner's word, release, over httpx. `game` is the game's address as its driver
    printed it (`http://localhost:8000`). The tests hand it a `transport` over the test
    app, or an `http` client of their own; nothing here opens a socket until asked."""

    def __init__(
        self,
        game: str,
        station: str = "watcher",
        *,
        transport: Any = None,
        http: Any = None,
        ship: str = "",
    ):
        import httpx

        self.base = game.strip().rstrip("/")
        self.name = station
        # another ship the station is on (package 43; `--ship`), sent with every call
        self.ship = " ".join(str(ship or "").split())
        # one read timeout covers every request: the longest poll the game allows, and room
        timeout = httpx.Timeout(HTTP_SLACK_S, read=TURNS_WAIT_MAX_S + HTTP_SLACK_S)
        self.http = http or httpx.Client(base_url=self.base, transport=transport, timeout=timeout)
        self.cursor = 0
        self.key = ""  # the seating's key, given at stationing and sent with every call (37g)
        self.last: dict[str, Any] = {}
        # where this door began reading the stream, and the revision its copy of the
        # turns up to the cursor reflects; `stale` when an answer says the stream has
        # changed since (a book shelved), and `reread` mends it (package 28d)
        self.origin = 0
        self.revision = 0
        self.stale = False

    def _request(self, method: str, path: str, **kw: Any) -> dict[str, Any]:
        import httpx

        try:
            r = self.http.request(method, f"{self.base}{path}", **kw)
        except httpx.ConnectError as e:
            raise GameError(
                f"Could not reach the game at {self.base}: the connection was refused ({e}). "
                "Start the game first (py -m freesail.ui.server data/ships/frigate-36.yaml "
                "--seed 7) and try again; docs/agents/Harness.md says how."
            ) from None
        except httpx.HTTPError as e:
            raise GameError(f"The game at {self.base} did not answer {path}: {e}.") from None
        try:
            body = r.json()
        except ValueError:
            body = {}
        if r.status_code >= 400:
            detail = body.get("detail") if isinstance(body, dict) else None
            raise GameError(
                str(detail or f"The game at {self.base} answered {r.status_code}."), r.status_code
            )
        return body if isinstance(body, dict) else {"value": body}

    def _took(self, answer: dict[str, Any]) -> dict[str, Any]:
        if "next" in answer:
            self.cursor = int(answer["next"])
        if int(answer.get("revision") or 0) != self.revision:
            self.stale = True
        self.last = answer
        return answer

    def reread(self) -> list[dict[str, Any]]:
        """The turns from where this door began up to its cursor, as they are served now
        (a turn it had read has changed: a book shelved, `revision` moved); the cursor
        does not move, so what lies past it is read on as before. A door replaces its
        copy with these."""
        params = {"since": self.origin, "wait": 0, "key": self.key, **self._ship_param()}
        answer = self._request("GET", f"/api/agents/{self.name}/turns", params=params)
        self.revision = int(answer.get("revision") or 0)
        self.stale = False
        return list(answer.get("turns") or [])[: max(0, self.cursor - self.origin)]

    def station(
        self,
        model_name: str,
        door: str,
        *,
        door_note: str = "",
        session_kind: str = "play",
        client: str = "",
        ask_again: bool = False,
        context_tokens: int | None = None,
        handover_reserve: int | None = None,
        cadence: str = "",
        pictures: bool | None = None,
        budget_tokens: int | None = None,
        mcp_seat: int | None = None,
        mcp_game: str = "",
        harbour_mcp: str = "",
        hold: float = 0.0,
        takes_up: bool = False,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "model_name": model_name,
            "door": door,
            "door_note": door_note,
            "session_kind": session_kind,
            "client": client,
            "ask_again": ask_again,
        }
        if cadence:
            body["cadence"] = cadence  # the seating's cadence (package 41; spec M6 §12)
        if self.ship:
            body["ship"] = self.ship  # a station on another ship (package 43)
        if context_tokens:
            body["context_tokens"] = int(context_tokens)  # for the handover (package 37)
        if handover_reserve:
            body["handover_reserve"] = int(handover_reserve)  # its reserve in tokens (37g)
        if pictures is not None:
            # whether the door's model reads an image (package 45c; said either way by the
            # OpenRouter door, package 98, step 4), and nothing where the door does not know
            body["pictures"] = bool(pictures)
        if budget_tokens:
            body["budget_tokens"] = int(budget_tokens)  # where the fold is counted (67)
        if mcp_seat is not None:
            body["mcp_seat"] = mcp_seat
            body["mcp_game"] = mcp_game
        if harbour_mcp:
            body["harbour_mcp"] = harbour_mcp
        if takes_up:
            body["takes_up"] = True  # it can be asked for the word of its brief (package 152)
        if hold:
            body["hold"] = float(hold)  # how long the door holds a call open (package 152)
        # the answer carries the turns from where this door starts reading (the start, or
        # the brief sent again when it attaches) and the index to read on from
        self.key = ""
        answer = self._took(self._request("POST", f"/api/agents/{self.name}", json=body))
        self.key = str(answer.get("key") or "")  # this seating's, sent with every call
        self.origin = int(answer.get("since") or 0)
        self.revision = int(answer.get("revision") or 0)
        self.stale = False
        return answer

    def turns(self, wait: float = 0.0) -> dict[str, Any]:
        """The turns past the cursor, waiting up to `wait` real seconds for them."""
        params = {"since": self.cursor, "wait": wait, "key": self.key, **self._ship_param()}
        path = f"/api/agents/{self.name}/turns"
        return self._took(self._request("GET", path, params=params))

    def _ship_param(self) -> dict[str, str]:
        return {"ship": self.ship} if self.ship else {}

    def reply(
        self,
        reply: Reply,
        advance: bool = True,
        cut_off: str | None = None,
        hold: float = 0.0,
    ) -> dict[str, Any]:
        """Deliver a reply; the answer carries the turns from the cursor. `advance=False`
        leaves the cursor where it is (a read made beside a call that is waiting, whose
        own poll reads the turns on from there). `hold`: the call that brought the reply
        is to be held open for the next turn, for this many seconds. `cut_off`, the
        door's words, says that no reply was to be had (package 37i, item 1): the turn
        ends with nothing done."""
        body = reply.to_dict() | {"since": self.cursor, "key": self.key, **self._ship_param()}
        if cut_off:
            body["cut_off"] = cut_off
        if hold:
            body["hold"] = float(hold)
        path = f"/api/agents/{self.name}/reply"
        answer = self._request("POST", path, json=body)
        return self._took(answer) if advance else answer

    def take_up(self, word: str) -> dict[str, Any]:
        """Give the game what the model gave for the word of its seating (package 152): the
        answer is a stationing's, with the station as it was or its brief sent again."""
        path = f"/api/agents/{self.name}/reply"
        body = {"take_up": word, "since": self.cursor, "key": self.key, **self._ship_param()}
        answer = self._took(self._request("POST", path, json=body))
        if "taken_up" in answer:
            self.key = str(answer.get("key") or self.key)
            self.origin = int(answer.get("since") or 0)
            self.revision = int(answer.get("revision") or 0)
            self.stale = False
        return answer

    def client_cut(self, after: float) -> None:
        """Tell the game that the door's client cut a held call after so many seconds
        (package 152), so that the program that follows this one has it."""
        path = f"/api/agents/{self.name}/reply"
        self._request(
            "POST", path, json={"client_cut": after, "key": self.key, **self._ship_param()}
        )

    def owner(self, text: str) -> dict[str, Any]:
        path = f"/api/agents/{self.name}/owner"
        body = {"text": text, "key": self.key, **self._ship_param()}
        answer = self._request("POST", path, json=body)
        return answer

    def release(self, reason: str) -> dict[str, Any]:
        path = f"/api/agents/{self.name}/release"
        body = {"reason": reason, "key": self.key, **self._ship_param()}
        return self._took(self._request("POST", path, json=body))

    def library(self, topic: str, section: str = "", find: str = "") -> str:
        path = f"/api/agents/{self.name}/library"
        params = {"topic": topic, "section": section, "find": find, "key": self.key}
        params.update(self._ship_param())
        answer = self._request("GET", path, params=params)
        return str(answer.get("text", ""))

    def picture(self, picture_id: str) -> tuple[str, bytes] | None:
        """A picture the game holds for this seating (package 42): its media type and its
        bytes; None when the game holds it no more."""
        import httpx

        path = f"/api/agents/{self.name}/picture/{picture_id}"
        try:
            params = {"key": self.key, **self._ship_param()}
            r = self.http.request("GET", f"{self.base}{path}", params=params)
        except httpx.HTTPError:
            return None
        if r.status_code != 200:
            return None
        media = str(r.headers.get("content-type") or "image/png").split(";")[0].strip()
        return media, bytes(r.content)

    def reset(self) -> None:
        """Forget the seating (package 37g, item 8): the game answered that it holds no
        station for this door (it was restarted). Where the door asks for its station again,
        it reads from the start."""
        self.cursor = self.origin = self.revision = 0
        self.key = ""
        self.stale = False
        self.last = {}

    def close(self) -> None:
        self.http.close()
