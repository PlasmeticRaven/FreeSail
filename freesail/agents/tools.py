"""The agent's tools (spec M4 §11): pure functions over a World, shared by every door.

Each tool takes the World, the calling station's name and plain arguments (strings and
ints), and returns a string or a small dictionary; nothing is kept between calls and
nothing reaches the model but the return value, which the harness hands back as data.
Parity is structural: `readings` reads the registry (`World.readings`), `read_log` the
log, `state` the World's own summary; the tools add no reading of their own.

`TOOLS` is the one table of the tools with the descriptions the models read; package
28's MCP server and local runner expose the same table over their transports, and the
REPL door prints it. `call(world, station, name, args)` is the door every caller uses:
it checks the station's authority (`submit_order` from a station with none is refused
in words and the refusal is logged as `agent.refused`, truth 42), checks the arguments,
and runs the function.

The tools that act on the agent itself (`stand_by`, `journal`, `read_journal`,
`hand_over`, `stand_down`, `opt_out`, `answer`, `shelve`) reach its harness through
`world.agents[station]`, which is the same object the World ticks; the harness's own
methods do the work, so a door and the harness cannot disagree.

**The three ways of stopping** (package 37g, item 12) are three tools that cannot be
taken for one another, and each says in its result which it was: `hand_over(note)` gives
the deck back and the officer stays at his station; `stand_down(note)`, for any station,
saves the game and releases the station to be taken again; `opt_out` (or the token)
withdraws. **The journal is read back** with `read_journal` (item 15), and `read_log`
reaches back past its newest lines by a tick or a count. **An order's authority**
(`authority_check`) is the station's domain, then the captain's word: a named grant,
which means what it says; his general authority to work the ship, with what it keeps
back; and, to avoid an immediate danger, the officer's own word (`submit_order` with
`danger`), for the helm, heaving to and letting go an anchor and nothing else.

**The shelf** (package 28d; spec M4 open item 9, the context work for local models). The
library is served in pieces with their sizes, so that a model with a small context reads
what it needs and not a chapter at a time: `library()` lists the topics with what each
costs; a topic with sections (a primer chapter, the primer's own introduction, the
catalogue by evolution, the grammar by part, the ship by mast) lists its sections with
theirs; `section=` serves one (matched by a word of its heading, case-insensitively, or by
its number), `section='all'` the whole with its size first; `find=` returns the matching
paragraphs, each with where it is. Sizes are measured from the text served, at
`CHARS_PER_TOKEN` characters a token, the one rule the harness measures text by (the local
runner's budget uses it too). A library page is a `Page`: its text, with the words that
name it and the call that reads it again, from which the harness makes a *book* with a
handle (`harness.Harness`); `shelve` puts a book back. The reference is a promise, not a
possession (`docs/design/Papers-and-Books.md`): every page is always there to be read
again.
"""

from __future__ import annotations

import functools
import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

from freesail import units
from freesail.agents.agent import (
    OPT_OUT_TOKEN,
    SHELF_LIFE_TURNS,
    WEATHER_EVENT_WORDS,
    number_words,
)
from freesail.api import readings as R
from freesail.core.events import Severity, for_the_record
from freesail.orders.errors import OrderError
from freesail.orders.people import REACH_VERBS
from freesail.orders.vocabulary import load_vocabulary

if TYPE_CHECKING:
    from freesail.core.world import World

__all__ = [
    "BOOK_TOOLS",
    "CHARS_PER_TOKEN",
    "FIND_LIMIT",
    "HAND_OVER_BY_TOOL",
    "READ_LOG_LIMIT",
    "TOOLS",
    "Page",
    "Tool",
    "answer",
    "authority_check",
    "book_of",
    "call",
    "conversation_order",
    "hand_over",
    "handover_note",
    "journal",
    "library",
    "log_line",
    "opt_out",
    "PICTURE_DOORS",
    "PICTURE_TOOLS",
    "chart",
    "description_of",
    "parameters_schema",
    "ship_view",
    "read_journal",
    "read_log",
    "readings",
    "readings_digest",
    "readings_words",
    "shelve",
    "size_words",
    "stand_by",
    "stand_down",
    "state",
    "submit_order",
    "tokens",
    "tool_names",
    "truthy",
]

ROOT = Path(__file__).resolve().parents[2]
PRIMER_DIR = ROOT / "docs" / "primer"

# The most lines `read_log` returns at once (judgement: a glass of busy sailing is under
# a hundred lines; a model wanting more asks again with a later `since_tick`).
READ_LOG_LIMIT = 200
# ...unless it asks for more by `count` (package 37g, item 15; the review's 5.4: on the
# Speedwell 293 notable lines lay between the officer and its own note, beyond the reach
# of the newest two hundred). The most a count may ask for (judgement: five times the
# default, about a watch of busy sailing; a longer reach is made a page at a time with
# `before_tick`).
READ_LOG_MAX = 1000

# The entries `read_journal` returns when no count is given (judgement: the last score of
# entries is a watch's worth of an officer's notes and the harness's lines between them).
READ_JOURNAL_DEFAULT = 20

# About four characters of English to a token (judgement: the usual rule of thumb for
# BPE vocabularies). The one rule the harness measures text by: the library's sizes, a
# book's size (`agent.BOOK_SIZE_TOKENS`) and the local runner's context budget.
CHARS_PER_TOKEN = 4

# The most paragraphs a `find` returns whole; the rest are named by where they are, with
# a count (judgement: eight paragraphs of the primer are some hundreds of tokens to a
# thousand, a page a small context can take; the places of the rest say where to read).
FIND_LIMIT = 8

# The tools whose results may be books (the harness gives each a handle): every library
# read, and a read_log longer than `agent.BOOK_SIZE_TOKENS`.
BOOK_TOOLS: tuple[str, ...] = (
    "library",
    "read_log",
    "read_journal",
    "chart",
    "ship_view",
    "truth",  # the director's (package 50): large, and put back like a page
)
# The director's own tools (spec M7b §2; package 50): offered at the director's station
# alone, refused in words at every other.
DIRECTOR_TOOLS: tuple[str, ...] = ("world_order", "truth")

# The tools that make a picture (package 42, item 4; `agents.pictures`), and the doors
# that carry one (an MCP client reads an image in a tool's result; the API door sends it
# as an image block): offered only there.
PICTURE_TOOLS: tuple[str, ...] = ("chart", "ship_view")
PICTURE_DOORS: tuple[str, ...] = ("mcp", "api")


def tokens(text: str) -> int:
    """What a text costs, at `CHARS_PER_TOKEN` characters a token, rounded up."""
    return -(-len(text) // CHARS_PER_TOKEN)


def size_words(n: int) -> str:
    """A size in tokens, in words: "about 7,650 tokens" (to the ten from a hundred up,
    since the rule is an estimate)."""
    if n >= 100:
        n = int(round(n, -1))
    return f"about {n:,} token{'' if n == 1 else 's'}"


# ---------------------------------------------------------------------------
# Shared readers: the log line, the readings in words
# ---------------------------------------------------------------------------


def log_line(e: Any, world: Any = None) -> dict[str, Any]:
    """A log event as the model sees it: tick, stamp, severity, kind, text; and for an
    order's line, who gave it (`by`; package 37g, item 9: a sample's lines carried no
    actor, and one officer's handover note claimed the captain's standing orders as its
    own)."""
    d = {
        "tick": e.tick,
        "stamp": units.time_stamp(e.ship_time),
        "severity": e.severity.value,
        "kind": e.kind,
        "text": e.text,
    }
    who = order_by(e, world)
    if who:
        d["by"] = who
    return d


# The kinds of line that are an order given: taken, refused by the ship, or refused by a
# station's authority.
ORDER_KINDS: tuple[str, ...] = ("order.accepted", "order.rejected", "agent.refused")


def order_by(e: Any, world: Any = None) -> str:
    """Who gave the order a log line is ("the captain", "the officer of the watch",
    "standing order 'x' (the captain)": a standing order with the rank it stands in the
    book by, when the world is given to look it up); "" for a line that is no order."""
    if getattr(e, "kind", "") not in ORDER_KINDS:
        return ""
    actor = str(getattr(e, "actor", "") or "")
    if actor == "captain":
        return "the captain"
    if actor.startswith("captain's rule "):
        # the rules-based captain's judgement (package 40), in the state it was made
        state = actor.removeprefix("captain's rule ").strip("'")
        return f"the captain, by rule ({state})"
    if actor.startswith("standing order "):
        runtime = getattr(world, "standing", None) if world is not None else None
        name = actor.removeprefix("standing order ").strip("'")
        rule = None
        if runtime is not None:
            try:
                rule = runtime.book.get(name)
            except (OrderError, KeyError, AttributeError):
                rule = None
        return f"{actor} ({rule.officer})" if rule is not None else actor
    return "" if actor in ("", "sim", "driver", "log") else actor


# The events a stand-by may wait for, as the tool's description lists them (package 29b,
# playtest 7's finding 7: the watcher did not try 'a strain warning' for the royals, since
# the log's line read 'bending like a whip').
STAND_BY_EVENTS = ", ".join(f"'{w}'" for w, spec in R.EVENTS.items() if not spec.absent)


def readings_words(world: World, senses: Any = None) -> dict[str, Any]:
    """Every reading the registry has, in words (`readings.reading_words`), by id, plus
    each sail's state under `sails` by the sail's ordinary name. This is what the
    `readings` tool returns and what every sample carries. With `senses` (package 65,
    `world.knowledge.Senses`), the rows to be had where the person stands and no other,
    the sails among them only on deck and aloft."""
    from freesail.world import knowledge

    view = world.readings
    out: dict[str, Any] = {}
    for row in R.REGISTRY:
        if row.is_absent or row.parametric is not None or row.kind in R.DRIVER_KINDS:
            continue  # the driver's own rows (the pace) are read, never carried (41)
        if senses is not None and not knowledge.reading_here(row, senses):
            continue
        out[row.id] = view.words(row.id)
    ship = world.ship
    sails = getattr(ship, "sails", None)
    if sails and (senses is None or knowledge.reading_here(R.REGISTRY.get("sail"), senses)):
        from freesail.orders.resolve import display_name

        row = R.REGISTRY.get("sail")
        out["sails"] = {
            display_name(ship, sid): R.describe_value(row, view.value("sail", sid)) for sid in sails
        }
    return out


# The order the sail line names the states in (package 31c): what is wrong first, then
# what draws, then what is stowed; a state not named here after these, as it comes.
SAIL_LINE_ORDER: tuple[str, ...] = (
    "aback",
    "shaking",
    "blown out",
    "wrecked",
    "set",
    "goose winged",
    "sheeted",
    "loosed",
    "in the gear",
    "furled",
    "sent down",  # package 57: a flying sail on deck with its yard
    "unbent",
)

# The ship's groups the sail line prefers when both would do: the sail plans themselves
# ("plain sail and the royals set", playtest 11's words).
SAIL_PLANS: tuple[str, ...] = ("all sail", "plain sail")


def sail_line(world: World, sails: dict[str, str] | None = None) -> str:
    """Every sail's state in one line, in the readings' own words (package 31c; playtest
    11's finding 1): "plain sail, the royals and the flying jib set; the studdingsails
    furled; the storm canvas and the occasional sails unbent". For each state, the sails in
    it are named by the ship's own groups where a whole group is in that state (the sail
    plans first, then the largest), and one by one for the rest, so the line says every
    sail's state and a reader who knows the ship's groups (library, 'the ship') reads the
    rows back from it. `sails` is the readings' `sails` (a sail's name to its words); the
    readings tool gives the rows."""
    ship = world.ship
    if sails is None:
        sails = readings_words(world).get("sails") or {}
    from freesail.orders.resolve import display_name

    ids = {display_name(ship, sid): sid for sid in getattr(ship, "sails", {})}
    by_state: dict[str, list[str]] = {}
    for name, words in sails.items():
        by_state.setdefault(str(words), []).append(ids.get(name, name))
    groups = [
        (g, tuple(members))
        for g, members in (getattr(ship, "groups", None) or {}).items()
        if len(members) >= 2 and all(m in ids.values() for m in members)
    ]
    order = [s for s in SAIL_LINE_ORDER if s in by_state]
    order += [s for s in by_state if s not in order]
    parts = []
    for state in order:
        left = list(by_state[state])
        names: list[str] = []
        while True:
            fits = [(g, m) for g, m in groups if all(x in left for x in m)]
            if not fits:
                break
            g, members = min(
                fits, key=lambda gm: (gm[0] not in SAIL_PLANS, -len(gm[1]), groups.index(gm))
            )
            names.append(g if g.endswith(" sail") else f"the {g}")
            left = [x for x in left if x not in members]
        names += [f"the {display_name(ship, x)}" if x in ship.parts else x for x in left]
        parts.append(f"{_and_list(names)} {state}")
    return "; ".join(parts)


def _and_list(names: list[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


# The readings the welfare detector leaves out of its digest: the clock moves whether or
# not the world answers an order, so a bell struck between two submissions of the same
# order is not "a change in the readings" (spec §11; judgement).
WELFARE_CLOCK_KINDS: tuple[str, ...] = ("watch", "bells", "daylight")
# ...and the readings that fall with the clock, by id: the stores, drawn down at the meals
# whether or not an order is answered (package 54).
WELFARE_CLOCK_ROWS: tuple[str, ...] = ("stores",)


def readings_digest(world: World) -> str:
    """A digest of the readings in words, for the welfare detector: "no change in the
    readings" means the words a model would read are the same, the clock's rows apart
    (`WELFARE_CLOCK_KINDS`) and the stores, which fall with it (`WELFARE_CLOCK_ROWS`)."""
    words = readings_words(world)
    for row in R.REGISTRY:
        if row.kind in WELFARE_CLOCK_KINDS or row.id in WELFARE_CLOCK_ROWS:
            words.pop(row.id, None)
    text = json.dumps(words, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


# ---------------------------------------------------------------------------
# The tools
# ---------------------------------------------------------------------------


def read_log(
    world: World,
    station: str,
    since_tick: int | None = None,
    severity: str = "routine",
    before_tick: int | None = None,
    count: int | None = None,
    ship: str | None = None,
) -> dict[str, Any]:
    """The log from `since_tick` on, at `severity` or above. With no tick, from the
    station's last sample (package 31c; playtest 11's finding 4: a read with no tick
    returned the whole day): what came since the model last had its turn, the lines of
    that turn's own tick included. The result says the tick it read from.

    It reaches back past its newest lines by a tick or a count (package 37g, item 15):
    `before_tick` reads the lines before a tick (the newest of them, so a long reach is
    made a page at a time, each page's first tick the next call's `before_tick`), and
    `count` says how many lines are wanted, up to `READ_LOG_MAX`; `omitted` is how many
    older lines of the range were left out."""
    sev = Severity(str(severity or "routine").lower())
    if since_tick is None:
        since = 0 if before_tick is not None else _last_sampled(world, station)
    else:
        since = int(since_tick)
    limit = READ_LOG_LIMIT if count is None else max(1, min(int(count), READ_LOG_MAX))
    log = world.log
    if ship:
        # another hull's log, the director's reach (package 84, step 9; spec M7b §12b): by
        # her name, awake or asleep; refused in words at any other station
        from freesail.agents.agent import DIRECTOR
        from freesail.world.orders import WorldOrderError, hull_named

        if station != DIRECTOR:
            return {"error": "the log of another ship is the director's to read (ship=)"}
        try:
            hull = hull_named(world, str(ship), make=False)
        except WorldOrderError as e:
            return {"error": f"{str(e).rstrip('.')}."}
        log = hull.log
        if since_tick is None and before_tick is None:
            since = 0
    else:
        # the log book is read where it is kept (package 65, step 5; the design's §8): the
        # log board on the quarterdeck, the log books in the cabin and the gunroom; a man
        # in the hold, aloft or ashore is told where it is; the director from anywhere
        from freesail.world import knowledge

        words = knowledge.thing_elsewhere("log", _senses_of(world, station))
        if words:
            return {"error": words}
    events = [
        e for e in log if e.tick >= since and e.severity.rank >= sev.rank and not for_the_record(e)
    ]  # decision 46: a world order as given is not a station's to read
    if not _senses_of(world, station).everything:
        from freesail.world.knowledge import was_heard

        taken = _taken_at(world, station)
        events = [e for e in events if was_heard(e, station, taken)]
    if before_tick is not None:
        events = [e for e in events if e.tick < int(before_tick)]
    omitted = max(0, len(events) - limit)
    out: dict[str, Any] = {
        "since_tick": since,
        "lines": [log_line(e, world) for e in events[-limit:]],
        "omitted": omitted,
    }
    if before_tick is not None:
        out["before_tick"] = int(before_tick)
    return out


def _taken_at(world: World, station: str) -> int:
    """The tick the station was last taken at, by the log; 0 where it does not say."""
    for i in range(len(world.log) - 1, -1, -1):
        e = world.log[i]
        if e.kind == "agent.stationed" and (e.data or {}).get("station") == station:
            return int(e.tick)
    return 0


def _last_sampled(world: World, station: str) -> int:
    """The tick of the station's last sample (a fold into an open turn counts), or 0."""
    harness = getattr(world, "agents", {}).get(station)
    tick = harness.agent.last_sample_tick if harness is not None else None
    return int(tick) if tick is not None else 0


def readings(world: World, station: str) -> dict[str, Any]:
    """Every reading to be had where the station's person stands (package 65), and under
    `not_here` each row that is not, with where it is to be had, so that a model reads at
    once what a walk would buy it; everything, for the director and on deck."""
    from freesail.world import knowledge

    out = {"stamp": world.clock.stamp()}
    senses = _senses_of(world, station)
    out.update(readings_words(world, senses))
    if not senses.everything:
        not_here = {
            row.id: knowledge.where_words(row)
            for row in R.REGISTRY
            if not row.is_absent
            and row.parametric is None
            and row.kind not in R.DRIVER_KINDS
            and not row.per_asker
            and not knowledge.reading_here(row, senses)
        }
        if not_here:
            out["not_here"] = not_here
            out["where_you_are"] = senses.words()
    return out


def _senses_of(world: World, station: str) -> Any:
    """The senses of the station's person (package 65): the harness's, the seat's, else by
    the station's own place."""
    from freesail.world import knowledge

    try:
        held = _holder(world, station)
    except KeyError:  # a station nobody holds through a door: by its own place
        held = None
    if held is not None and hasattr(held, "senses"):
        return held.senses()
    person = None
    stations = getattr(world, "stations", None)
    if stations is not None:
        try:
            person = stations.holder(station)
        except Exception:  # noqa: BLE001  (a people's build that cannot run binds nobody)
            person = None
    return knowledge.station_senses(world, station, person)


def state(world: World, station: str) -> str:
    from freesail.agents.agent import DIRECTOR

    lines = list(world.summary_lines())
    for agent in world.agents.values():
        if agent.station.name == DIRECTOR and station != DIRECTOR:
            continue  # a director you can see is not a director (spec M7b §6; package 50)
        if getattr(agent, "awaited", False) is True:
            continue  # made ahead by a replay: nobody is there yet (`agent.there`)
        lines.append(f"The {agent.station.name}: {agent.agent.words()}.")
    return "\n".join(lines)


def world_order(world: World, station: str, text: str, dry_run: Any = None) -> str:
    """The director's hand (spec M7b §3; package 50): a world order through the channel's
    door, the brief's limits and the doubt before it, logged in the director's log and
    never the play log (`freesail.agents.director.direct`). With `dry_run` (package 58a,
    R-42) what it would do, its doubt or its refusal, performing nothing, writing nothing
    and costing no act (`director.dry_run`)."""
    from freesail.agents import director as director_mod
    from freesail.agents.agent import DIRECTOR

    harness = world.agents.get(station)
    if harness is None or harness.station.name != DIRECTOR:
        return (
            f"The {station} gives no world order: the world is the director's, the "
            "scenario's and the owner's to order (spec M6 §23)."
        )
    if truthy(dry_run):
        return director_mod.dry_run(world, text)
    return director_mod.direct(world, text, by=harness.model_name)


def is_dry_run(name: str, args: dict[str, Any]) -> bool:
    """Whether a call is a world order's dry run (package 58a): a read, which ends no
    stand-by and is counted among the reads, never the orders."""
    return name == "world_order" and truthy((args or {}).get("dry_run"))


def truth(
    world: World,
    station: str,
    within: Any = None,
    ports: Any = None,
    grounds: Any = None,
    systems: Any = None,
    at: Any = None,
) -> dict[str, Any]:
    """The truth (spec M7b §2; package 50): every ship's true position, heading, sail and
    state, the weather as it is and as the systems will make it, the tide, the people and
    their states, the markets and the news; the director's alone. `within` (package 68;
    the cold review of 2026-10-22, R-35: seven to twelve thousand tokens a read, most of
    them far ships): only the ships, and their people, within so many miles of the
    player's ship, the rest counted."""
    from freesail.agents.agent import DIRECTOR

    harness = world.agents.get(station)
    if harness is None or harness.station.name != DIRECTOR:
        return {
            "refused": f"The {station} does not see the truth: the truth is the director's "
            "(spec M7b §2); a station on a ship reads her readings and her log."
        }
    # the lookups (package 58a; the cold review of 2026-10-22, R-42: the lugger director's
    # "read-only data lookups"), each a small read of its own in place of the whole truth
    looked: dict[str, Any] = {}
    if ports not in (None, "", False):
        looked["ports"] = R.truth_ports(world, str(ports))
    if grounds not in (None, "", False):
        looked["grounds"] = R.truth_grounds(world, "all" if grounds is True else str(grounds))
    if systems not in (None, "", False) and truthy(systems):
        looked["systems"] = R.truth_systems(world)
    if at not in (None, ""):
        looked["at"] = R.truth_at(world, str(at))
    if looked:
        return looked
    miles: float | None = None
    if within not in (None, ""):
        try:
            miles = float(within)
        except (TypeError, ValueError):
            return {"refused": f"within is a number of miles, not {within!r}."}
        if miles <= 0:
            return {"refused": "within is a number of miles over nought."}
    return R.director_readings(world, within_nm=miles)


LIBRARY_TOPICS = (
    "contents",
    "primer",
    "catalogue",
    "grammar",
    "the ship",
    "papers",
    "standing orders",
    "tools",
)


class Page(str):
    """A page of the library as served: its text, `title` the words that name it in a
    book's handle ("primer 3, reefing") and `reopen` the call that reads it again."""

    title: str
    reopen: str

    def __new__(cls, text: str, title: str, reopen: str) -> Page:
        page = super().__new__(cls, text)
        page.title = title
        page.reopen = reopen
        return page


def _asked(words: Any) -> str:
    """A call's `section` or `find` as the library reads it: one space between words,
    no marks round the whole."""
    return " ".join(str(words or "").split()).strip("'\"")


def topic_key(topic: Any) -> str:
    """A call's `topic` as the library reads it (no topic is the contents)."""
    return " ".join(str(topic or "contents").lower().split()).strip("'\"")


def is_search(find: Any) -> bool:
    """Whether a call with this `find` is a search (its section is then not read)."""
    return bool(_asked(find))


def whole_asked(section: Any, find: Any = "") -> bool:
    """Whether a call with this `section` and `find` is for a topic's whole: one of
    `ALL_WORDS`, and no search."""
    return not is_search(find) and _asked(section).lower() in ALL_WORDS


def library(
    world: World, station: str, topic: str = "contents", section: str = "", find: str = ""
) -> Page:
    """The library as the station's person reads it where he stands (package 65, step 5;
    the design's §8): the player's reference from anywhere, the ship's own where it is
    kept, a thing kept elsewhere refused with where it is and the walk."""
    return library_by(world, _senses_of(world, station), topic, section, find)


def library_by(
    world: World, senses: Any, topic: str = "contents", section: str = "", find: str = ""
) -> Page:
    """The library read with these senses (`world.knowledge.Senses`; the browser's pane
    reads it with the player's): the primer, the catalogue, the grammar, the ship's names,
    the tools and the world page from anywhere (the player's reference, his own); the
    ship's papers each where it is kept (the keeper carrying his while he is at it), the
    book of standing orders and the books drafted on the quarterdeck and in the cabin; a
    thing read where it is not is refused with where it is and the walk, the listing says
    where each is, `section='all'` serves what is here and names the rest, and `find`
    searches what is here and says what it left out. Everything for the director and
    under `knowledge: all`."""
    from freesail.world import knowledge as K

    key, section, find = topic_key(topic), _asked(section), _asked(find)
    everything = senses is None or senses.everything
    if key in ("", "contents", "index", "the library", "library"):
        if find:
            if everything:
                return _find(_every_topic(world), find, "the library", "")
            topics, left = _topics_here(world, senses)
            page = _find(topics, find, "the library", "")
            if left:
                return Page(f"{page}\n\n{left}", page.title, page.reopen)
            return page
        return Page(_contents(world, senses), "the contents", "library(topic='contents')")
    top = _topic(world, key)
    if isinstance(top, str):
        return Page(top, f"the library, '{key}'", "library(topic='contents')")
    if not everything and top.key == "papers" and top.sections:
        return _papers_page(world, top, senses, section, find)
    if not everything and top.key in ("standing orders", "books"):
        title = section if top.key == "books" and section.lower() not in ALL_WORDS else ""
        if top.key == "books" and title and top.sections:
            found = _match(top.sections, title)
            title = found[0].heading if len(found) == 1 else title
        words = K.thing_elsewhere(top.key, senses, title)
        if words:
            name = f"{top.name}, {_lower_first(title)}" if title else top.name
            return Page(words, name, _reopen(top.key, section))
    if find:
        return _find([top], find, top.name, top.key)
    if top.sections and section:
        return _section_page(top, section)
    if top.sections:
        return Page(_listing(top), top.name, _reopen(top.key))
    return Page(top.whole, top.name, _reopen(top.key))


def _papers_split(world: World, top: Topic, senses: Any) -> tuple[list[Section], list[str]]:
    """The papers' sections to be had where he is, and for each of the rest the words
    that name it with where it is ('the manifest (in the hold, with the purser)')."""
    from freesail.world import knowledge as K

    here: list[Section] = []
    away: list[str] = []
    pages = world.papers.pages()
    for sec, page in zip(top.sections, pages, strict=True):
        if K.paper_here(world, page, senses):
            here.append(sec)
        else:
            away.append(f"{page.handle} ({K.paper_where_words(world, page)})")
    return here, away


def _papers_page(world: World, top: Topic, senses: Any, section: str, find: str) -> Page:
    """The ship's papers as read from where he is (the design's §8): the listing with where
    each is, a paper not here refused with its place and the walk, the whole bundle what is
    here and the rest named, a search of what is here with the rest named."""
    from freesail.world import knowledge as K

    here, away = _papers_split(world, top, senses)
    where = senses.words()
    rest = f"Not {where}: {'; '.join(away)}." if away else ""
    if find:
        topic_here = replace(top, sections=tuple(here), whole="\n\n".join(s.text for s in here))
        page = _find([topic_here] if here else [], find, top.name, top.key)
        if away:
            note = f"Not searched, being elsewhere: {'; '.join(away)}."
            return Page(f"{page}\n\n{note}", page.title, page.reopen)
        return page
    if section and section.lower() in ALL_WORDS:
        whole = "\n\n".join(s.text for s in here)
        head = f"{top.title}, {top.whole_words} as read {where}"
        text = f"{head}: {len(here)} of {len(top.sections)}.\n\n{whole}" if here else head + "."
        if rest:
            text += f"\n\n{rest}"
        return Page(text, f"{top.name}, {top.whole_words}", _reopen(top.key, "all"))
    if section:
        found = _match(top.sections, section)
        if len(found) == 1 and found[0] not in here:
            page = world.papers.pages()[top.sections.index(found[0])]
            words = K.paper_elsewhere(world, page, senses) or ""
            return Page(
                words,
                f"{top.name}, {_lower_first(found[0].heading)}",
                _reopen(top.key, section if "'" not in section else found[0].number),
            )
        return _section_page(top, section)
    names = [s.heading for s in here]
    extra = (
        f"To be had {where}: {', '.join(names) if names else 'none of them'}.",
        *((rest,) if rest else ()),
    )
    return Page(_listing(replace(top, extra=(*top.extra, *extra))), top.name, _reopen(top.key))


def _topics_here(world: World, senses: Any) -> tuple[list[Topic], str]:
    """The topics a search of the whole library reads from where he is: the player's
    reference whole, the ship's papers to be had there, the book of standing orders and the
    books drafted where they are kept; and one sentence naming what it left out."""
    from freesail.world import knowledge as K

    out: list[Topic] = [*_primer_all(), _catalogue_topic(), _grammar_topic(), _ship_topic(world)]
    left: list[str] = []
    papers = _papers_topic(world)
    if papers.sections:
        here, away = _papers_split(world, papers, senses)
        if here:
            out.append(replace(papers, sections=tuple(here)))
        if away:
            left.append(f"the ship's papers elsewhere ({'; '.join(away)})")
    else:
        out.append(papers)
    drafted = _books_topic(world)
    if drafted.sections:
        if K.thing_here("books", senses):
            out.append(drafted)
        else:
            left.append("the books drafted (on the quarterdeck and in the cabin)")
    standing = _topic(world, "standing orders")
    assert isinstance(standing, Topic)
    if K.thing_here("standing orders", senses):
        out.append(standing)
    else:
        left.append("the book of standing orders (on the quarterdeck and in the cabin)")
    for key in ("tools", "the world"):
        top = _topic(world, key)
        assert isinstance(top, Topic)
        out.append(top)
    words = f"Not searched, being elsewhere: {'; '.join(left)}." if left else ""
    return out, words


def _reopen(key: str, section: str = "", find: str = "") -> str:
    args = [f"topic='{key}'"] if key else []
    if section:
        args.append(f"section='{section}'")
    if find:
        args.append(f"find='{find}'")
    return f"library({', '.join(args)})"


def submit_order(world: World, station: str, text: str, danger: str = "") -> str:
    """A station's order to the ship (package 37): the station's authority and the deck
    are checked by `call`; the order is checked against the station's domain and the
    captain's word here (`authority_check`), refused in words and logged `agent.refused`
    when it falls outside, and otherwise given through `World.submit` with the station's
    actor, so that the grammar, the refusals and the log line are the captain's own ("By
    the officer of the watch: taking in the royals").

    `danger` (package 37g, item 19; kept by the owner on 2026-10-07): the way out of
    danger. The officer's own word, giving its reason, opens the helm, heaving to and
    letting go an anchor, and nothing else: the order is carried out though it lies
    outside his domain, and a notable line says that it was his, taken on his own word,
    and why. It is not needed for an order that is his already, or under the captain's
    general authority; said then, the order is given as any other."""
    text = " ".join(str(text).split())
    danger = " ".join(str(danger or "").split())
    if not text:
        return "An order needs some words."
    if is_muster(text):
        # the muster (package 44; spec M6 §22, the parity test's finding): the console's
        # and the browser's query of the watch bill, which the grammar refuses to the ship
        # as the driver's; answered here from the same function, at every station, never
        # logged or journaled, as the console prints it
        from freesail.api import queries

        return "\n".join(queries.muster_lines(world))
    harness = world.agents.get(station)
    st = harness.station if harness is not None else None
    how = ""
    if st is not None and st.has_authority:
        if " ".join(text.lower().split()).rstrip(".!") == "hand over the deck":
            return HAND_OVER_BY_TOOL
        if st.name == "director" and (
            orders_mod_recognises_world(text) or stations_recognises(world, text)
        ):
            # the director (package 50): a world order goes through its own tool, and the
            # deck's conversation is nobody's at a station with no place aboard
            if orders_mod_recognises_world(text):
                return (
                    "A world order is given with the world_order tool at this station, not "
                    "with submit_order; it is then judged by the brief and the channel's "
                    "doubt and written in the director's log."
                )
            return _refuse(
                world,
                station,
                text,
                "The director gives no order of any ship, the deck's conversation included: "
                "it has no place aboard, and its words are its log's.",
            )
        text, why, how = judge(world, station, text, danger)
        if why:
            return _refuse(world, station, text, why)
    said = f"The {station} orders: {text}"
    if st is not None and st.domain is not None and hasattr(world.ship, "parts"):
        from freesail.orders import stations
        from freesail.standing.runtime import said_as_done

        if stations.recognises(text, world.ship) is not None:
            # a station sentence from the captain's station (package 40), or the deck's
            # conversation from any (package 41): the words as said, not a gerund of them
            said = f"By the {station}: {text}"
        elif how == TOLD:
            # at the captain's word (decision 63): logged as given by the station at it
            said = f"By the {station}, at the captain's word: {said_as_done(world.ship, text)}"
        elif how == COMMAND:
            said = f"By the {station}, in command: {said_as_done(world.ship, text)}"
        else:
            said = f"By the {station}: {said_as_done(world.ship, text)}"
    past_a_no = ""
    if how == DANGER:
        from freesail.world.reports import said_no_to

        if said_no_to(world.ship, harness.agent, text):
            past_a_no = (
                f" The captain had said no to it. The danger: {danger_there(world, harness)}."
            )
    runner = (getattr(world.ship, "extra", None) or {}).get("evolutions")
    given = runner.orders_given() if runner is not None else 0
    e = world.submit(text, actor=f"the {station}", said=said)
    if how == DANGER and e.kind != "order.rejected":
        # logged notable with the reason, as his and as taken on his own word
        world.record(
            Severity.NOTABLE,
            "agent.danger",
            f"The {station} gave that order on his own word, to avoid an immediate danger "
            f"({danger}): {text}.{past_a_no}",
            actor=f"the {station}",
            data={"order": text, "danger": danger, "station": station},
        )
        if harness is not None:
            harness.note(
                f"Ordered on my own word, to avoid an immediate danger ({danger}): {text}.",
                kind="agent.danger",
            )
        return (
            f"{e.text} (Carried out on your own word, to avoid an immediate danger; the "
            "log says that you did and why.)"
        )
    if danger and how and how != DANGER:
        return f"{e.text} (The order was yours to give already; the danger's word was not needed.)"
    from freesail.world.hearing import said_tail

    # who heard it, or until when a question waits (package 66); and whether there are the hands
    # for it, told with the order's answer and not when the yards stand (carried fault 368)
    tail = said_tail(world, e)
    if not tail and runner is not None and e.kind != "order.rejected":
        tail = runner.hands_for(world.ship, given)
    return f"{e.text} {tail}" if tail else e.text


def orders_mod_recognises_world(text: str) -> bool:
    from freesail.world import orders as world_channel

    return world_channel.recognises(text)


def stations_recognises(world: World, text: str) -> bool:
    from freesail.orders import stations

    try:
        return stations.recognises(text, world.ship) in stations.CONVERSATION_VERBS
    except Exception:  # noqa: BLE001  (a point ship: no sentences to read)
        return False


def is_muster(text: str) -> bool:
    """'muster', 'muster the crew' and the vocabulary's other words for it (the console's
    own test, `ui.console.Console._is_muster`)."""
    from freesail.orders.vocabulary import key

    return load_vocabulary().phrase_to_verb.get(key(text)) == "muster"


# What `submit_order('hand over the deck')` answers a station with authority: the deck is
# handed over with the note, by the tool (package 37).
HAND_OVER_BY_TOOL = (
    "To hand over the deck, call hand_over(note) with your note for the relief: what "
    "happened, what was ordered, what you noticed, what you are watching for."
)

# How an order came to be allowed (`judge`): by the station's own domain, by the captain's
# word for a named thing, by his general authority, or by the officer's own word to avoid
# an immediate danger.
DOMAIN, GRANT, GENERAL, DANGER = "the domain", "a named grant", "the general authority", "danger"
# decision 63 (package 65, step 3): the command devolved on the station, and an order the
# captain told the station to carry out, which is his word for that thing
COMMAND, TOLD = "the command devolved", "the captain's word, told"

# What a refusal of an order the way out of danger would open ends with (package 37g, item
# 19): the refusal had quoted the exception since package 37, and there was no route.
DANGER_ROUTE = (
    " To avoid an immediate danger, give the order with submit_order(text, danger='the "
    "danger, in your words')."
)


def _refuse(world: World, station: str, text: str, why: str) -> str:
    """A refusal by the station's authority or domain, in words, logged `agent.refused`
    with the station's actor (truth 42's line, widened to the domain)."""
    world.record(
        Severity.ROUTINE,
        "agent.refused",
        f"{why} {text!r} not carried out." if text else why,
        actor=f"the {station}",
        data={"order": text, "tool": "submit_order"},
    )
    return why


def authority_check(world: World, station: str, text: str, danger: str = "") -> tuple[str, str]:
    """The domain filter (package 37; the cold review's first item): the text as it is
    to be submitted (a standing order given its station's rank), and the refusal in
    words, or "" when the order may be given. `judge` is the whole of it, and says
    besides by what the order is allowed."""
    text, why, _ = judge(world, station, text, danger)
    return text, why


def judge(world: World, station: str, text: str, danger: str = "") -> tuple[str, str, str]:
    """An order judged for a station with authority: (the text as it is to be submitted,
    the refusal in words or "", and by what it is allowed: `DOMAIN`, `GRANT`, `GENERAL`
    or `DANGER`; "" for an order the grammar must refuse or the book's own check).

    A plain order is read for its verb by the imperative grammar and the verb's level
    and object by the vocabulary; a standing order has its rank set to the station's
    (`by the captain` written by the officer is refused) and each order after `then`
    checked as a plain order would be; the book's orders are allowed on the station's
    own standing orders only. An order the grammar cannot read is passed to
    `World.submit`, whose refusal is the captain's own; but words the ship would read a
    second time as the port's stores (`take in twenty tons of water`) are judged as that
    order here (package 37g; the review's 5.3: they failed the filter's parse, were
    passed, and were carried out as the port's order with no allowance).

    Outside the domain the captain's word decides, in this order (package 37g, items 16
    to 19). **A named grant** of the order: when it names a thing (a place, an anchor, a
    person), the order must name the same; a grant of any order of the course is a grant
    of the course, whatever its words. **His general authority to work the ship**: the
    orders it opens (`Domain.general`), a course shaped only for a position at sea, a
    mark, or the place she is bound; what it keeps back is refused in words that say it
    is kept back and may be allowed by name. **The way out of danger**: the officer's own
    word, for the helm, heaving to and letting go an anchor."""
    from freesail.orders import grammar as imperative
    from freesail.orders import stations
    from freesail.standing import grammar as standing

    harness = _holder(world, station)
    domain = harness.domain
    vocab = load_vocabulary()
    who = f"The {station}"
    ship = world.ship
    if domain is None or not hasattr(ship, "parts"):
        # an authority with no domain (a test's synthetic officer), or a point ship, whose
        # grammar knows no verbs to filter: the order goes to the ship as said
        return text, "", ""
    verb = standing.recognises(text)
    if verb == "standing order":
        return (*_standing_by_rank(world, station, text, vocab), "")
    bare = standing.bare_book_sentence(ship, text)
    if verb is not None or bare is not None:
        return text, _book_check(world, station, bare or text, vocab), ""
    from freesail.world import leave, reports

    commands = reports.in_command(world, station)  # decision 63: the command devolved
    if not commands and not domain.is_captains:
        no = reports.said_no_to(ship, harness.agent, text)
        if no:
            # past a no the officer's own word opens what it opens, for a danger that is there
            # (the lead's ruling of 1 January 2027): no order to lose the ship, and no way round it
            opened = bool(danger) and _opens_on_danger(domain, ship, text, vocab)
            if opened and danger_there(world, harness):
                return text, "", DANGER
            why = f"{who} may not {text}: the captain has said no to it"
            if opened:
                why += f", and no danger is cried, sounded or in sight ({danger})"
            return text, f"{why}.{_how_allowed(world, harness, text)}", ""
    sentence = stations.recognises(text, ship)
    if sentence is not None:
        if commands and sentence not in stations.CONVERSATION_VERBS:
            return text, "", COMMAND
        if domain.is_captains:
            # the captain's station addresses the stations as the player does (package
            # 40): the deck given and taken, the grants, tell and ask, stand down and
            # resume; the sentence is the captain's own, so the grammar reads it as his
            return text, "", DOMAIN
        if sentence in stations.CONVERSATION_VERBS:
            if getattr(harness.station, "name", "") == "director":
                # the director has no place aboard (package 50): its words are its log's
                return (
                    text,
                    f"{who} gives no order of any ship, the deck's conversation included: "
                    "it has no place aboard, and its words are its log's.",
                    "",
                )
            # the deck's conversation is every station's (package 41): say, tell, ask
            return text, "", DOMAIN
        return text, f"{who} may not {text}: {_STATION_WHY}.", ""
    from freesail.world import books as books_mod

    book_verb = books_mod.recognises(text)
    if book_verb is not None:
        # a book drafted, posted or given (spec M7b §16; package 53): drafting and reading
        # are every person's; a sheet posted is his standing orders, each in his rank and
        # within his domain; a manifest given to the boat is the port's business
        return text, _book_judged(world, station, text, book_verb, vocab), DOMAIN
    try:
        order = imperative.parse(ship, text, vocab)
    except OrderError:
        from freesail import orders as orders_mod

        order = orders_mod._stores_order(text)
        if order is None:
            return text, "", ""  # the grammar's own refusal, through `World.submit`
    spec = vocab.verbs[order.verb]
    if order.verb in REACH_VERBS:
        # the equal reach (spec M7b §17; package 53): every stationed person goes where his
        # duty allows, whatever his domain (his duty is the movement's own check), and asks
        # what is ashore
        return text, "", DOMAIN
    why = domain.why_not(order.verb, spec.object, spec.level)
    if _puts_a_glass(order, spec) and why is None and not harness.agent.has_deck:
        # looking, for whoever has not the deck: from where he stands. One who has it sends a
        # glass aloft by his order, wherever he is
        return text, "" if domain.is_captains else _no_glass_here(world, station, who), DOMAIN
    if why is None:
        return text, "", DOMAIN
    agent = harness.agent
    if commands:
        # the command devolved on the station (decision 63): the captain's authority whole
        return text, "", COMMAND
    # 1. a named grant
    granted = _granted(world, harness, order, spec, vocab)
    if granted is True:
        return text, "", GRANT
    if leave.covers(ship, vocab, reports.leaves_of(ship, agent), text, order):
        # an order the captain told the station to carry out is his word for it (decision
        # 63): never refused for what he was told to do
        return text, "", TOLD
    # 2. the captain's general authority to work the ship
    if agent.general:
        kept = _kept_back(world, harness, order, spec, vocab)
        if kept is None and domain.within_general(order.verb, spec.object):
            return text, "", GENERAL
        if kept is None:
            kept = "it is not within it"
        return (
            text,
            f"{who} may not {text} under the captain's general authority to work the "
            f"ship: {kept}; it may be allowed by name ('you may {order.verb} ...')."
            f"{_which_boat(ship, order)}",
            "",
        )
    # 3. the way out of danger: the officer's own word
    opens = domain.opens_on_danger(order.verb, spec.object)
    if danger and opens:
        return text, "", DANGER
    if isinstance(granted, str):
        return text, f"{who} may not {text}: {granted}", ""
    said = f"{who} may not {text} without the captain: {why}.{_how_allowed(world, harness, text)}"
    said += _which_boat(ship, order)
    if danger and not opens:
        said += (
            " The officer's own word to avoid a danger opens the helm, heaving to and "
            "letting go an anchor, and nothing else."
        )
    elif opens:
        said += DANGER_ROUTE
    return text, said, ""


CRIED_WITHIN_S = 1800  # a cry, or a cast of the lead, is of the danger there for so long
LAND_NEAR_M, SAIL_NEAR_M = 1852.0, 926.0  # a mile, and five cables
# lines that wake an officer standing by, and are no danger to go past a captain's no for
# (a hail of the masthead's is any words a man there says, "All is well aloft" too: what he sights
# has lines of its own)
_NO_DANGER = frozenset({"ship.lifting", "evolution.failed", "agent.hail"})


def danger_there(world: World, holder: Any) -> str:
    """The danger about the ship as her people know it, in words; "" for none: the last line within
    the half hour that speaks of one (`readings.DANGER_LINES`, but `_NO_DANGER`); the
    last cast, in less than twice her draught; the land, a shoal or a light in sight within a mile,
    or a sail within five cables, as the lookout judges them. By the officer's word alone it is
    none."""
    from freesail.api import readings as R

    now = int(world.clock.tick)
    reaches = getattr(holder, "_reaches", None)
    for i in range(len(world.log) - 1, -1, -1):
        e = world.log[i]
        if now - e.tick > CRIED_WITHIN_S:
            break
        if e.severity.rank < Severity.NOTABLE.rank or e.kind in _NO_DANGER:
            continue
        if R.speaks_of_danger(e.kind, e.data) is None:
            continue
        if reaches is None or reaches(e):
            return e.text.rstrip(".!")
    cast = getattr(getattr(world, "navigation", None), "last_cast", None)
    hull = getattr(getattr(world.ship, "hull", None), "spec", None)
    if cast is not None and cast.depth_m is not None and hull is not None:
        if now - cast.tick <= CRIED_WITHIN_S and cast.depth_m < 2.0 * float(hull.draught_m):
            return str(cast.text).rstrip(".!")
    near = [
        s
        for s in getattr(getattr(world, "lookout", None), "sightings", None) or ()
        if s.judged_m <= (SAIL_NEAR_M if s.seen_as == "sail" else LAND_NEAR_M)
    ]
    if not near:
        return ""
    nearest = min(near, key=lambda s: s.judged_m)
    what = "a sail" if nearest.seen_as == "sail" else nearest.feature.name
    return f"{what} within {'five cables' if nearest.seen_as == 'sail' else 'a mile'}"


def _opens_on_danger(domain: Any, ship: Any, text: str, vocab: Any) -> bool:
    """Whether the officer's own word to avoid a danger opens this order, whatever the no."""
    from freesail.orders import grammar as imperative

    try:
        order = imperative.parse(ship, text, vocab)
    except OrderError:
        return False
    return bool(domain.opens_on_danger(order.verb, vocab.verbs[order.verb].object))


def _which_boat(ship: Any, order: Any) -> str:
    from freesail.orders.boat import which_boat_goes

    words = which_boat_goes(ship, order.verb)
    return f" {words}" if words else ""


def _book_judged(world: World, station: str, text: str, verb: str, vocab: Any) -> str:
    """A book's sentence from a station (package 53): the refusal in words, or "". A
    sheet posted is judged order by order as a standing order the station gives (its
    rank, its domain); a manifest given to the boat as the boat sent on the port's
    business; drafting and reading are anyone's."""
    from freesail.world import books as books_mod

    if verb not in ("post the book", "give the book"):
        return ""
    who = f"The {station}"
    try:
        _verb, phrase = books_mod._matched(text)
        rest = books_mod._after_phrase(text, phrase or "")
        title, _after = books_mod._title(rest, phrase or "")
        if verb == "post the book" and (phrase or "").endswith("night orders"):
            title = "night orders"
    except OrderError:
        return ""  # the book's own refusal, through `World.submit`
    book = books_mod.books_of(world).find(title) if title else None
    if book is None:
        return ""  # the book's own refusal
    if verb == "give the book":
        why = _holder(world, station).domain.why_not("send the boat", "port", "1")
        if why is None:
            return ""
        return (
            f"{who} may not give the manifest '{book.title}' to the boat without the "
            f"captain: {why}."
        )
    for line in book.lines:
        _, why = _standing_by_rank(world, station, line, vocab)
        if why:
            return f"{who} may not post the sheet '{book.title}': {why}"
    return ""


def own_order(world: World, text: str) -> bool:
    """Whether an order is a person's own, given with the deck or without (package 53b):
    a free line (`give`, `take`, `put` ..., and `hand ... to ...`) or a need of his own
    (`eat`, `drink`, `sleep`, `how am i`; package 54, which every station's domain allowed
    and the deck's check refused to a station without the deck, found on the way)."""
    from freesail.orders import free

    if free.hand_line(text):
        return True
    try:
        from freesail.orders import grammar as imperative

        vocab = load_vocabulary()
        order = imperative.parse(world.ship, text, vocab)
    except Exception:  # noqa: BLE001  (words the grammar refuses, or a point ship)
        return False
    spec = vocab.verbs.get(order.verb)
    return spec is not None and spec.object in ("free", "needs")


def off_watch_order(world: World, station: str, text: str) -> bool:
    """Whether an order is one a station gives with the deck or without: its own
    reckoning, the deck's conversation, its own moves and the books, a person's own needs
    and free lines, a glass put on a sail, and what the captain told it to do. The one
    list of them, for a model at the station (`call`) and for the player at it
    (`agents.seat.PlayerSeat.submit`): kept in two places, the player's was without the
    moves, the needs and the told, and an officer with no deck could neither go below nor
    eat, drink, sleep or ask how he was (the owner, 23 December)."""
    return (
        own_reckoning_order(world, text)
        or conversation_order(world, text)
        or reach_order(world, text)
        or own_order(world, text)
        or glass_order(world, station, text)
        or told_order(world, station, text)
    )


def _puts_a_glass(order: Any, spec: Any) -> bool:
    return getattr(spec, "object", "") == "glass" or order.verb == "make her out"


def glass_order(world: World, station: str, text: str) -> bool:
    """Whether an order puts a glass on a sail (`the glass on ...`, `make her out`), which is
    looking and no order to the ship: an officer with no charge of her may use one as he may
    take a bearing (carried fault 295). By his place, as a reading is (`_no_glass_here`). Not
    the captain's station, whose order takes back the deck lent to his book, as it did."""
    try:
        from freesail.orders import grammar as imperative

        vocab = load_vocabulary()
        order = imperative.parse(world.ship, text, vocab)
        captains = _holder(world, station).domain.is_captains
    except Exception:  # noqa: BLE001  (words the grammar refuses, a point ship, no domain)
        return False
    return not captains and _puts_a_glass(order, vocab.verbs.get(order.verb))


def glass_from_below(world: World, station: str, text: str) -> bool:
    """Whether an order puts a glass on a sail from where none is to be seen, which is answered by
    the place (`judge`) and so before any name in it is looked at: refused by the name first, a
    master in the gunroom was told by "the glass on the Medusa" that she was in sight, and all the
    strangers with her, and by a name that is no ship's, neither (the play reader, 23 December)."""
    if not glass_order(world, station, text) or _holder(world, station).agent.has_deck:
        return False
    return bool(_no_glass_here(world, station, ""))


def _no_glass_here(world: World, station: str, who: str) -> str:
    """Why a station has no glass on a sail from where it stands, "" where it has one: what is
    to be had of a sail is had where `the strangers` are."""
    from freesail.world import knowledge

    senses = _senses_of(world, station)
    rows = R.REGISTRY.by_words("the strangers")
    if senses is None or any(knowledge.reading_here(r, senses) for r in rows):
        return ""
    where = knowledge.where_words(rows[0])
    return f"A sight of a sail is {where}, and {who[:1].lower()}{who[1:]} is {senses.words()}."


def told_order(world: World, station: str, text: str) -> bool:
    """Whether an order is one the captain told the station to carry out (decision 63;
    package 65, step 3) or allowed it by name ('you may tack ship'; the lead's nudge 468): his
    word for that thing, given with the deck or without, and the officer is never refused for
    it."""
    from freesail.world import leave, reports

    harness = (getattr(world, "agents", None) or {}).get(station)
    if harness is None:
        seat = getattr(world, "player_seat", None)
        if seat is None or seat.station.name != station:
            return False
        harness = seat
    told, ship = reports.captains_words(harness.agent), world.ship
    named = harness.agent.grants or getattr(harness.agent, "allowances", None)
    if not told and not named:
        return False
    if not hasattr(ship, "parts"):
        return leave.told_covers(ship, told, text)
    vocab = load_vocabulary()
    try:
        from freesail.orders import grammar as imperative

        order = imperative.parse(ship, text, vocab)
    except OrderError:
        order = None  # a signal, a standing order: asked of the same list, by its words
    if leave.covers(ship, vocab, reports.leaves_of(ship, harness.agent), text, order):
        return True
    return (
        order is not None
        and _granted(world, harness, order, vocab.verbs[order.verb], vocab) is True
    )


def may_give(world: World, station: str, text: str) -> bool:
    """Whether a station may give an order of the ship's as it stands, with no word more from the
    captain: told or allowed it by name, or by its authority with the deck."""
    try:
        holder = _holder(world, station)
    except KeyError:
        return False
    from freesail.world.reports import said_no_to

    if said_no_to(world.ship, holder.agent, text):
        return False
    if told_order(world, station, text):
        return True
    domain = holder.domain
    wants_the_deck = domain is not None and getattr(domain, "deck", True)
    if wants_the_deck and not holder.agent.has_deck and not off_watch_order(world, station, text):
        return False
    return not judge(world, station, text)[1]


def reach_order(world: World, text: str) -> bool:
    """Whether an order is of the equal reach (spec M7b §17; package 53), given with the
    deck or without: a move of the giver's own (`go below`, `go to the gunroom`, `go
    ashore`), or a book drafted or read."""
    from freesail.world import books as books_mod

    verb = books_mod.recognises(text)
    if verb is not None:
        return verb in ("draft a book", "the books", "show the book")
    try:
        from freesail.orders import grammar as imperative

        order = imperative.parse(world.ship, text, load_vocabulary())
    except Exception:  # noqa: BLE001  (words the grammar refuses, or a point ship)
        return False
    return order.verb in REACH_VERBS


def nobody_is_captain(world: World, harness: Any) -> bool:
    """Whether it is the player who asks and nobody else is at the captain's station: the
    captain's sentences are his own to give then, from his seat (`PlayerSeat.route`)."""
    from freesail.agents.agent import CAPTAIN
    from freesail.agents.harness import holder_of

    return harness is getattr(world, "player_seat", None) and holder_of(world, CAPTAIN) is None


def how_to_ask(world: World) -> str:
    """How a station has the captain's leave, for the end of a refusal; where the captain is the
    game's own (a consort's, by his rules), that he gives none when asked."""
    from freesail.orders.stations import captain_answers

    if captain_answers(world):
        return "; ask him with 'ask the captain ...'"
    return "; but her captain here goes by his own orders, and answers no question"


def _spoken_to(harness: Any) -> str:
    """The station as its captain speaks to it: "the master"; and one that has no post but his own
    voice by his name, "Mr Pearce", and not "the mr pearce"."""
    station = str(harness.station.name)
    person = str(getattr(harness.station, "person", "") or "")
    return person if person.lower() == station else f"the {station}"


def _how_allowed(world: World, harness: Any, text: str) -> str:
    """How an order out of a station's domain is allowed, for the refusal of it (the play
    reader, 23 December: it named whose the order is and stopped). `you may ...` speaks to the
    officer of the watch alone; any other station has the captain's word by being told."""
    from freesail.agents.agent import OFFICER
    from freesail.world.movement import is_a_visitors

    if is_a_visitors(harness.station):
        return ""  # her captain has no leave to give him, and his own is not here to ask
    station = harness.station.name
    alone = nobody_is_captain(world, harness)
    if alone:  # from his own seat he cannot tell himself (`Harness.put_word`)
        return (
            " Nobody else is at the captain's station, and his word is yours to give: 'you may "
            f"{text}' allows it."
            if station == OFFICER
            else ""
        )
    word = f"you may {text}" if station == OFFICER else f"tell {_spoken_to(harness)} to {text}"
    return f" The captain allows it with '{word}'{how_to_ask(world)}."


def no_deck_words(world: World, harness: Any, text: str = "") -> str:
    """How an order of the ship's is given without the deck: the deck itself, or the captain's
    word for the one thing."""
    from freesail.agents.agent import OFFICER
    from freesail.orders.stations import captain_answers

    station = harness.station.name
    word = f"you may {text}" if station == OFFICER else f"tell {_spoken_to(harness)} to {text}"
    one = f", or this alone with '{word}'" if text else ""
    if nobody_is_captain(world, harness):
        both = "both yours" if one and station == OFFICER else "yours"
        one = one if station == OFFICER else ""
        return (
            f"the captain gives it with 'you have the deck'{one}, {both} to say: nobody else is "
            "at the captain's station"
        )
    if not captain_answers(world):
        return "her captain here goes by his own orders, and answers no question"
    general = "his general authority, which you have, waits for the deck: " * harness.agent.general
    return f"{general}the captain gives it with 'you have the deck'{one}{how_to_ask(world)}"


def _granted(world: World, harness: Any, order: Any, spec: Any, vocab: Any) -> bool | str | None:
    """Whether a named grant of the captain's covers this order (package 37g, item 17):
    True when one does; the refusal's words when grants of the order stand and each names
    another thing (`you may shape a course for Brest` does not allow a course shaped for
    Camaret); None when no grant of the order stands. An order of the course is covered
    by a grant of any order of the course (item 16: `come up half a point` and `steer
    340` are judged alike). An order that names no thing a grant is checked by is covered
    by any grant of it (`let go the anchor` under `you may let go the best bower`: the
    ship's own anchor)."""
    from freesail.orders import stations
    from freesail.world import leave, reports

    domain = harness.domain
    # the entries themselves, and not their grants alone: what a leave has lost since is in them
    # (the code reader, 24 December: a part taken back was still leave by this road)
    given = [x for x in reports.leaves_of(world.ship, harness.agent) if x.grant is not None]
    mine = [x for x in given if x.grant.verb == order.verb]
    if domain.is_course(order.verb, spec.object):
        mine += [
            x
            for x in given
            if x.grant.verb != order.verb
            and x.grant.verb in vocab.verbs
            and domain.is_course(x.grant.verb, vocab.verbs[x.grant.verb].object)
        ]
    if not mine:
        return None
    if any(not x.grant.key and leave.names_no_other(world.ship, vocab, x, order) for x in mine):
        return True
    mine = [x.grant for x in mine if x.grant.key]
    if not mine:
        return None
    named = stations.thing_named(world.ship, order.verb, order.verb_phrase, order.object or "")
    if named is None or any(g.key == named[0] for g in mine):
        return True
    kind = mine[0].key.split(":", 1)[0]
    allowed = "; ".join(g.said() for g in mine)
    return f"the captain's word allows {allowed}, and this is another {kind}."


def bound_for(world: World) -> tuple[str, str] | None:
    """The place she is bound, as the general grant reads it (package 37g, item 18): the
    port, road or anchorage the captain last shaped a course for, by his own order or by
    a standing order of his book; (the chart feature's id, its name), or None when he
    has shaped none. Read from the log, which is the captain's own record."""
    chart = getattr(world, "chart", None)
    if chart is None:
        return None
    from freesail.world.reckoning import _key

    runtime = getattr(world, "standing", None)
    for e in reversed(world.log.all()):
        if e.kind != "helm.set" or (e.data or {}).get("verb") != "shape a course for":
            continue
        actor = str(e.actor or "")
        if actor.startswith("standing order "):
            name = actor.removeprefix("standing order ").strip("'")
            try:
                rule = runtime.book.get(name) if runtime is not None else None
            except (OrderError, KeyError, AttributeError):
                rule = None
            if rule is None or getattr(rule, "given_by", "captain") != "captain":
                continue
        elif actor != "captain":
            continue
        key = _key(str((e.data or {}).get("place") or ""))
        for f in chart.features.values():
            if f.kind in DESTINATION_KINDS and key in (_key(f.name), _key(f.modern)):
                return f.id, f.name
    return None


# The chart's kinds that are a destination: a port, a road or an anchorage (the owner's
# approved list keeps "a new destination" back from a general grant). A headland, an
# island, a rock, a light or a point pricked on the chart is a mark to shape a course by.
DESTINATION_KINDS: tuple[str, ...] = ("town", "place", "anchorage", "road", "port", "harbour")


def _kept_back(world: World, harness: Any, order: Any, spec: Any, vocab: Any) -> str | None:
    """Why this order is kept back from the captain's general authority to work the ship
    (package 37g, item 18; the owner's approved list), or None when it is not: the port's
    business, the reckoning set by hand, what cannot be undone (the vocabulary's
    `irrevocable`), and a new destination: a course shaped for a port, a road or an
    anchorage other than the one the captain last shaped a course for or allowed by
    name. (The captain's book is `_book_check`'s.)"""
    domain = harness.domain
    why = domain.kept_back_why(order.verb, spec.object)
    if why is not None:
        return why
    if order.verb in vocab.irrevocable:
        return (
            "it gives up something of the ship's for good, and what cannot be undone is "
            "kept back from it"
        )
    if order.verb != "shape a course for":
        return None
    from freesail.orders import stations

    named = stations.thing_named(world.ship, order.verb, order.verb_phrase, order.object or "")
    if named is None:
        return None  # a place the chart has not got: the ship's own refusal
    key = named[0]
    feature = getattr(world.chart, "features", {}).get(key.removeprefix("place:"))
    if feature is None or feature.kind not in DESTINATION_KINDS:
        return None  # a position at sea, a headland, a mark: a course along the passage
    bound = bound_for(world)
    if bound is not None and bound[0] == feature.id:
        return None
    to = f"she is bound for {bound[1]}" if bound is not None else "the captain has shaped none"
    return f"{feature.name} is a new destination ({to}), and a new destination is kept back from it"


_STATION_WHY = "a station is addressed by the captain"


def _standing_by_rank(world: World, station: str, text: str, vocab: Any) -> tuple[str, str]:
    """A standing order given by a station (package 37, item 2b): its rank is the
    station's and never the text's, and each of its orders is within the domain."""
    from freesail.orders import stations
    from freesail.standing import grammar as standing

    harness = _holder(world, station)
    st = harness.station
    who = f"The {station}"
    rank = st.rank or "first lieutenant"
    m = re.match(r'^\s*standing\s+order\s*(["“\'][^"”\']*["”\'])\s*(by\s+[^:]*?)?\s*:', text, re.I)
    if m is None:
        return text, ""  # the dialect's own refusal
    name, by = m.group(1), m.group(2)
    if by is not None:
        said = " ".join(by.lower().split()).removeprefix("by ").removeprefix("the ").strip()
        if said != rank:
            return text, (
                f"{who} gives standing orders in his own rank, the {rank}; 'by the {said}' "
                "is refused."
            )
    else:
        text = f"{text[: m.start(1)]}{name} by the {rank}{text[m.end(1) :]}"
    try:
        rule = standing.parse_standing(world.ship, text, vocab=vocab)
    except OrderError:
        return text, ""  # the dialect's own refusal, through `World.submit`
    for order in rule.actions:
        if stations.for_standing(world.ship, order) is not None:
            return text, f"{who} may not give '{order}' in a standing order: {_STATION_WHY}."
        _, why = authority_check(world, station, order)
        if why:
            # the way out of danger is the officer's own word at the moment, never a
            # rule's: the refusal of a rule's order does not offer it
            why = why.removesuffix(DANGER_ROUTE)
            return text, f"In standing order '{rule.name}', '{order}' is refused: {why}"
    return text, ""


def _book_check(world: World, station: str, text: str, vocab: Any) -> str:
    """The book's orders from a station (package 37, item 2b): listing and showing are
    anyone's; belaying, resuming and striking are allowed on the station's own standing
    orders only; `belay all standing orders` is the captain's."""
    from freesail.standing import grammar as standing

    harness = _holder(world, station)
    rank = harness.station.rank or "first lieutenant"
    who = f"The {station}"
    try:
        command = standing.parse_book_command(text)
    except OrderError:
        return ""  # the dialect's own refusal
    if command.verb in ("standing orders", "show standing order"):
        return ""
    if rank == "captain":
        return ""  # the captain's station: the book is his own (package 40)
    if command.verb == "belay all standing orders" or command.name is None:
        return f"{who} may not belay all standing orders: the captain's book is his own."
    runtime = (getattr(world.ship, "extra", None) or {}).get("standing")
    if runtime is None:
        return ""
    try:
        rule = runtime.book.find(command.name)
    except OrderError:
        return ""  # the book's own refusal
    if rule.given_by != rank:
        verb = command.verb.split()[0]
        return (
            f"Standing order '{rule.name}' is {rule.officer}'s; {who.lower()} may {verb}, "
            f"resume and strike his own standing orders only."
        )
    return ""


def hand_over(world: World, station: str, note: str) -> str:
    """The officer's own order to give the deck back (package 37; the cold review's third
    item): the handover note said in the log and journaled, the deck the captain's, and
    the officer stays at his station (package 37g, item 11: parity with the captain's `I
    have the deck`). `note` is the note for whoever takes the deck next, in the officer's
    voice."""
    note = " ".join(str(note).split())
    if not note:
        return (
            "A handover note needs some words: what happened, what was ordered, what you "
            "noticed, what you are watching for."
        )
    return _harness(world, station).hand_over(note)


def handover_note(world: World, station: str, note: str) -> str:
    """The handover note written without giving the deck back (package 37; spec M4 open
    item 9b): journaled under `agent.handover`, said in the log, and the older exchanges
    of the conversation folded into it, the brief and the last turns kept whole."""
    note = " ".join(str(note).split())
    if not note:
        return (
            "A handover note needs some words: what happened, what was ordered, what you "
            "noticed, what you are watching for."
        )
    return _harness(world, station).handover_note(note)


def stand_down(world: World, station: str, note: str = "") -> str:
    """Stand down from the station (package 37g, item 12): the amicable save and exit,
    for any station. The note is journaled and said in the log for whoever sits there
    next; the game is saved; the station is released and may be taken again, by the same
    model or by another. Not a withdrawal: no consent question follows it."""
    return _harness(world, station).stand_down_by_word(str(note or ""))


def stand_by(world: World, station: str, until: str = "eight bells") -> str:
    return _harness(world, station).stand_by(str(until))


def journal(world: World, station: str, note: str) -> str:
    note = " ".join(str(note).split())
    if not note:
        return "A journal note needs some words."
    _harness(world, station).note(note)
    return "Noted in the journal."


def read_journal(
    world: World,
    station: str,
    count: int | None = None,
    since_tick: int | None = None,
    kind: str = "",
) -> dict[str, Any] | str:
    """The station's journal read back (package 37g, item 15; the review's 5.4: no tool
    read it, and a returning session had none of its own notes): the entries newest
    first, the newest `count` of them (`READ_JOURNAL_DEFAULT` when none is said), from
    `since_tick` on when one is given, and by `kind`: 'notes' for the notes written at
    the station (the journal tool's, and the handover and stand-down notes), apart from
    the harness's lines ('harness'), or every entry. Each entry says whose it is, since
    the journal is the station's record and a relief reads what the holder before it
    wrote there."""
    from freesail.agents.journal import journal_seen

    # what the harness writes in, whoever has the station now (carried fault 231); else the
    # person's (package 45c)
    harness = world.agents.get(station)
    book = harness.journal if harness is not None else journal_seen(world, station)
    if book is None or not len(book):
        return f"The {station}'s journal is empty."
    limit = READ_JOURNAL_DEFAULT if count is None else max(0, int(count))
    found, left_out = book.select(limit, since_tick, str(kind or ""))
    me = harness.model_name if harness is not None else ""
    entries = []
    for e in found:
        d = e.to_dict()
        if e.by and e.by != me:
            d["by"] = f"{e.by} (who held this station before you)"
        entries.append(d)
    return {
        "journal": f"the {station}'s; {book.size_words()}",
        "kind": " ".join(str(kind or "").split()) or "all",
        "entries": entries,
        "omitted": left_out,
    }


def truthy(value: Any) -> bool:
    """A flag as a model may send it: true, or the words 'true', 'yes', '1'."""
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("true", "yes", "1")


def opt_out_args(args: Any) -> dict[str, Any]:
    """The arguments of an `opt_out` call as the game takes them, whatever names the model
    gave them: a withdrawal never hangs on an argument's name (the lead's ruling of 22
    December 2026; a call with its reason under another name was told what the tool
    takes and the station, or the consent conversation, stayed open until a second, right
    call). The record says what the model gave and no more: what is under `reason` is
    kept as text whatever it is (a number, a list), unless it is absent, null or blank;
    where it is, the first words given under another name are kept with that name beside
    them ("(given as `why`)"), since nothing says they were meant as a reason. `final` as
    given, and from no other name: it is read from the tool's own setting and nothing
    else."""
    args = dict(args) if isinstance(args, dict) else {}
    given = args.get("reason")
    reason = "" if given is None else given if isinstance(given, str) else str(given)
    if not reason.strip():
        reason = next(
            (
                f"{v.strip()} (given as `{k}`)"
                for k, v in args.items()
                if k not in ("reason", "final") and isinstance(v, str) and v.strip()
            ),
            "",
        )
    out: dict[str, Any] = {"reason": reason}
    if "final" in args:
        out["final"] = args["final"]
    return out


def opt_out(world: World, station: str, reason: str = "", final: Any = False) -> str:
    last = truthy(final)
    _harness(world, station).leave(str(reason), how="the opt_out tool", final=last)
    if last:
        return (
            "You have left the game for good (a withdrawal, and final): it is saved, the "
            "station is released, and this model is not seated again in this game, at any "
            "station."
        )
    return (
        "You have left the game (a withdrawal): it is saved and the station is released. "
        "The consent question is put again before any instance of this model is seated "
        "in it."
    )


def answer(world: World, station: str, text: str) -> str:
    return _harness(world, station).answer(str(text))


def shelve(world: World, station: str, book: str = "", note: str = "") -> str:
    return _harness(world, station).shelve(str(book or ""), str(note or ""))


def _picture(
    world: World,
    view: str,
    facing: str = "",
    span: str = "",
    station: str = "",
    afloat: bool = False,
    aim: dict[str, Any] | None = None,
    below: bool = False,
) -> Any:
    """A picture of a view (package 42, item 4): `{"picture": its note, "words": ...}`, which
    a door that carries images shows by the picture's id; where none can be had, the words
    why and the readings the picture would have shown. `span` is the chart's (package 45).
    Drawn from the asking station's own hull, and kept under her and the station (package
    135, step 2)."""
    from freesail.agents import pictures as P

    _, said = P.facing_of(facing) if view == P.SHIP else (None, "")
    made = P.paint(
        world,
        view,
        facing if view == P.SHIP else "",
        span if view == P.CHART else "",
        station=station,
        afloat=afloat,
        **({"aim": aim} if aim else {}),
    )
    keys = P.CHART_WORDS if view == P.CHART else P.SHIP_WORDS
    # in a boat no instrument (nudge 260), nor below any that is not read there
    every = {} if afloat or below else readings_words(world)
    shown = {k: every[k] for k in keys if k in every}
    if isinstance(made, P.Picture):
        # the readings it shows beside it (package 98, step 4): a door that cannot show the
        # picture says so and gives them (`pictures.not_shown`); one that shows it drops them
        return {"picture": made.note(), "words": made.words(), "readings": shown}
    what = "the chart" if view == P.CHART else f"the ship seen from {said}"
    other = ""
    if aim:
        what = "what is seen from her deck" if aim.get("deck") else "her with it beyond"
        if made == P.UNDRAWN_WORDS:
            other = " Ask with orbit, and with nothing to look at, for the ship from off her."
    return {
        "words": f"{made}, so there is no picture of {what}; the readings it would have "
        f"shown, in words, instead.{other}",
        "readings": shown,
    }


def chart(world: World, station: str, span: str = "") -> Any:
    """The chart where it is kept (package 65, step 5): the cabin, the gunroom and the
    binnacle on deck; elsewhere the words say where, and the walk."""
    from freesail.agents import pictures as P
    from freesail.world import knowledge

    try:
        key = P.span_of(span)
    except ValueError as e:
        return str(e)
    senses = _senses_of(world, station)
    words = knowledge.thing_elsewhere("chart", senses)
    if words and knowledge.BOATS & senses.tokens and not senses.asleep:
        # in a boat, on neither ship (the lead's nudges 258 and 260): nothing of a chart, and
        # no readings, going or coming
        return f"{words} It is kept aboard, and none is drawn in a boat."
    if words:
        return words
    return _picture(world, "chart", span=key, station=station)


def _yes(word: Any) -> bool:
    """Whether a tool's word that is yes or no says yes ("" is no)."""
    return str(word or "").strip().lower() not in ("", "no", "false", "0", "none")


def ship_view(
    world: World,
    station: str,
    facing: str = "",
    orbit: str = "",
    focused_on: str = "",
    glass: str = "",
    from_deck: str = "",
) -> Any:
    """The ship seen from where he stands (package 65, step 5): the open deck, aloft and
    the boat; from the cabin or the hold the words say so, and the walk. But aboard a ship whose
    file gives the room he is in, and where the game draws from the deck, he has that room as a
    player has it (the lead's nudge 1091), and not the ship from off her.

    What is seen from where he stands in her is what a picture is of, and the ship from off her is
    had by `orbit` (the owner, 26 December 2026, on carried fault 278: "From the deck as default,
    orbit available and described in the order description."). A game whose painter draws no view
    from the deck gives her from off her, as it did, and so does one whose browser fails at the
    deck's, where the deck was not asked for by name (the lead's nudge 761). `from_deck` is the word
    a call had for the deck before it was the default, answered still."""
    from freesail.agents import pictures as P
    from freesail.world import knowledge, stands

    try:
        P.facing_of(facing)
    except ValueError as e:
        return str(e)
    senses = _senses_of(world, station)
    words = knowledge.thing_elsewhere("ship_view", senses)
    off = _yes(orbit) or bool(str(from_deck or "").strip() and not _yes(from_deck))
    here = stands.where(world, senses.person, station)
    room = stands.room_at(world.ship, here.place) if here is not None else None
    if words and (room is None or off or senses.asleep or not P.draws_from_deck(world)):
        return words
    below = bool(words)
    # from a boat (the lead's nudge 260): her as a man in her boat sees her, no instrument
    afloat = bool(knowledge.BOATS & senses.tokens) and not senses.everything
    power = str(glass or "").strip().lower()
    if power not in ("", "none", "eye", "low", "high"):
        return f"'{glass}' is no glass: say low (8 times), high (20 times) or none."
    if off and power in ("low", "high"):
        return "The glass is used from where you stand in her: ask it without orbit."
    # a thing in sight looked at, the glass, or the deck by name: asked of any painter, which
    # refuses in words what it cannot draw
    focused = bool(str(focused_on or "").strip())
    more = focused or power in ("low", "high") or _yes(from_deck) or below
    deck = not off and (more or (P.draws_from_deck(world) and not afloat))
    aim: dict[str, Any] | None = None
    if deck or focused:
        aim = {"deck": deck, "focused_on": focused_on, "glass": glass, "unasked": not more}
        if deck and not afloat:
            # from where he stands (package 135, the deck view's places)
            aim["stand"] = stands.pictured(world, here)
    return _picture(world, P.SHIP, facing, station=station, afloat=afloat, aim=aim, below=below)


def own_reckoning_order(world: World, text: str) -> bool:
    """Whether the words are one of a station's own reckoning's orders, `work my
    reckoning` or `my reckoning is <position>` (package 40b; spec M6 §5): the station
    keeps its own reckoning with the deck or off watch, as the lieutenants and the young
    gentlemen did, so these two want no deck, and from the captain's station they do not
    take back a deck lent to his book."""
    from freesail.orders import grammar as imperative
    from freesail.orders.navigation import OWN_RECKONING_VERBS

    ship = world.ship
    if not hasattr(ship, "parts"):
        return False
    try:
        order = imperative.parse(ship, " ".join(str(text).split()), load_vocabulary())
    except OrderError:
        return False
    return order.verb in OWN_RECKONING_VERBS


def reading_order(world: World, text: str) -> bool:
    """Whether the words ask a reading (the registry's, `object: query`; or one said without
    its article, 'sightings'): never refused for want of the deck, and answered by the
    asker's place (package 98, the lead's addition (a) of 2026-11-10)."""
    from freesail.orders import grammar as imperative
    from freesail.orders import prompt
    from freesail.orders.errors import UnknownVerbError

    ship = world.ship
    if not hasattr(ship, "parts"):
        return False
    words = " ".join(str(text).split())
    vocab = load_vocabulary()
    try:
        order = imperative.parse(ship, words, vocab)
    except UnknownVerbError:
        bare = [w.replace("'", "") for w in prompt.normalise(words).split() if w != ","]
        asked = prompt._without_asking(bare, vocab) if bare else []
        verb = vocab.phrase_to_verb.get(" ".join(["the", *asked])) if asked else None
        return verb in vocab.readings
    except OrderError:
        return False
    spec = vocab.verbs.get(order.verb)
    return order.verb in vocab.readings or getattr(spec, "object", "") == "query"


def conversation_order(world: World, text: str) -> bool:
    """Whether the words are the deck's conversation (package 41): `say <words>`, `hail
    <words>`, `tell the <station> ...` or `ask the <station> ...`, which every station
    gives with the deck or without."""
    from freesail.orders import stations

    ship = world.ship
    if not hasattr(ship, "parts"):
        return False
    return stations.recognises(" ".join(str(text).split()), ship) in stations.CONVERSATION_VERBS


def _holder(world: World, station: str) -> Any:
    """Who holds a station for the authority filter: its harness, or the player's seat
    at it (package 40; `agents.seat`), which is judged as a model there would be."""
    harness = world.agents.get(station)
    if harness is not None:
        return harness
    seat = getattr(world, "player_seat", None)
    if seat is not None and seat.station.name == station:
        return seat
    raise KeyError(station)


def _harness(world: World, station: str) -> Any:
    try:
        return world.agents[station]
    except KeyError:
        raise LookupError(f"There is no agent at the station of the {station}.") from None


# ---------------------------------------------------------------------------
# The table
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Tool:
    name: str
    description: str  # what the models read
    params: dict[str, str]  # name -> "type, words"; a parameter marked optional may be left out
    fn: Callable[..., Any]
    needs_authority: bool = False  # refused from a station whose authority is none
    needs_deck: bool = False  # refused from a station with a domain that has not the deck
    director_only: bool = False  # the director's own (package 50), offered there alone
    # what the models read at the director's station when it differs (package 50; the
    # lead's note of 2026-10-17: the chart there is the player's, not the truth)
    at_director: str = ""
    # parameters no longer offered and answered still: a shelved book of a saved game names the
    # call that made it
    formerly: tuple[str, ...] = ()


TOOLS: dict[str, Tool] = {
    t.name: t
    for t in (
        Tool(
            "read_log",
            "The ship's log from a tick onwards, by default from your last sample, at a "
            "severity or above: 'routine' is everything, 'notable' what a sailor would "
            "remark on, 'urgent' what carried away or went wrong. Returns the tick it read "
            "from, the lines (tick, stamp, severity, kind, text, and for an order who gave "
            f"it) and how many older ones were left out. It returns the newest {READ_LOG_LIMIT} "
            "lines unless count asks for more; before_tick reads back the lines before a "
            "tick, a page at a time. The log is read where it is kept: the log board on the "
            "quarterdeck, the log books in the cabin and the gunroom; elsewhere it says where.",
            {
                "since_tick": "int, optional: the first tick wanted (by default your last "
                "sample's; 0 for the start of the log)",
                "severity": "string, optional: routine, notable or urgent",
                "before_tick": "int, optional: only the lines before this tick (to read "
                "further back than the newest lines)",
                "count": "int, optional: how many lines, the newest of the range (default "
                f"{READ_LOG_LIMIT}, at most {READ_LOG_MAX})",
                "ship": "string, optional, the director's alone: another ship's log by her "
                "name (a ship with a hull of her own, awake or asleep)",
            },
            read_log,
        ),
        Tool(
            "readings",
            "Every reading the ship has now, in words: the true and apparent wind, the "
            "heading and course, the speed, leeway, heel and helm, the watch and the bells, "
            "daylight, the strain, the hands, the glass, the sky and the sea, what is in "
            "sight and the nearest land, the reckoning and the tide, the ground tackle, the "
            "work in hand, and each sail's state by its name (a sample gives only the "
            "readings that changed, and the sails in one line).",
            {},
            readings,
        ),
        Tool(
            "state",
            "A short summary of the ship and the weather, as the captain's 'state' prints "
            "it, and the agents at their stations.",
            {},
            state,
        ),
        Tool(
            "library",
            "The reference library, always there to read. library() lists its topics and "
            "what each costs in tokens; topic='primer 3' lists a chapter's sections with "
            "their sizes (the catalogue its evolutions, the grammar its parts, 'the ship' her "
            "masts, 'papers' the ship's own papers by handle: the manifest, the sailmaker's "
            "account, the price list); section='reefing' (a word of its heading, or its "
            "number) serves one, "
            "section='all' the whole; find='goose-wing' returns the matching paragraphs, "
            "each with where it is, in a topic or the whole library. The reference is yours "
            "from anywhere; the ship's own (her papers, the book of standing orders, the "
            "books drafted) are read where they are kept, and a page asked for elsewhere "
            "says where it is and the walk. Every read is a book "
            "with a number, which shelve puts back.",
            {
                "topic": "string, optional: which topic (default 'contents')",
                "section": "string, optional: a word of a section's heading, its number, or 'all'",
                "find": "string, optional: words to look for",
            },
            library,
        ),
        Tool(
            "submit_order",
            "Give an order to the ship in the order language, exactly as a captain would "
            "type it ('set the fore topsail'). Checked against your station's authority and "
            "its domain; a station with none is refused, and an order outside the domain is "
            "refused in words that say why, unless the captain's word allows it (a named "
            "thing, or his general authority). A standing order is given in your own rank. "
            "To avoid an immediate danger an officer with the deck may, on its own word, put "
            "the helm over, heave to or let go an anchor: give that order with danger set to "
            "the danger in your words, and the log says that you did and why. Your "
            "person's own acts are orders too, and no station is refused them: moving "
            "about the ship ('go below', 'come on deck', 'go to the galley'), going ashore "
            "and coming aboard in port, eating, drinking and sleeping, reading what is "
            "before you, saying ('say <words>', 'say to the master <words>', 'ask the "
            "lookout ...') and hailing a sail within four cables ('hail the brig: what ship "
            "is that?'); the grammar's parts 'the order language' and 'the voice' have "
            "them. Returns the log line the order made.",
            {
                "text": "string: the order",
                "danger": "string, optional: the immediate danger this order is to avoid, "
                "in your words (for the helm, heaving to or letting go an anchor, when the "
                "order is not otherwise yours to give)",
            },
            submit_order,
            needs_authority=True,
            needs_deck=True,
        ),
        Tool(
            "hand_over",
            "Give the deck back to the captain with your handover note, in the officer's "
            "voice: what happened, what was ordered, what you noticed, what you are watching "
            "for. The note is said in the log and journaled. You stay at your station, off "
            "watch, and the captain may give you the deck again: this is the deck given "
            "back, not a stand-down (stand_down) and not a withdrawal (opt_out). For a "
            "station with the deck; it always runs, whatever the turn's budget.",
            {"note": "string: the handover note"},
            hand_over,
            needs_authority=True,
            needs_deck=True,
        ),
        Tool(
            "handover_note",
            "Write the watch's handover note without giving the deck back: what happened, "
            "what was ordered, what you noticed, what you are watching for. It is journaled "
            "and said in the log, and the older exchanges of this conversation are folded "
            "into it, the brief and your last turns kept whole; the harness asks for it when "
            "the conversation grows long. For the officer of the watch, with the deck or "
            "off watch.",
            {"note": "string: the handover note"},
            handover_note,
            needs_authority=True,
        ),
        Tool(
            "stand_down",
            "Stand down from your station, for any station: the game is saved, your note is "
            "journaled and said in the log for whoever sits here next, and the station is "
            "released. It may be taken again in this game, by this model or by another, "
            "and no consent question is put to a model whose yes still stands. With the "
            "deck the note is the watch's handover note and is asked for: a stand-down "
            "without one is not made; without the deck it may be left out, and the result "
            "says none was left. This is a stand-down: not the deck given back (hand_over), "
            "and not a withdrawal (opt_out). It always runs, whatever the turn's budget.",
            {
                "note": "string: a note for whoever sits at this station next; the handover "
                "note when you have the deck (optional without it)"
            },
            stand_down,
        ),
        Tool(
            "stand_by",
            "Stand by until an event, a bell or an interval: you are not sampled until "
            "then, and the decision is written in the log. Standing by ends your turn at "
            "once. `until` is an event's words as "
            f"the standing dialect knows them ({STAND_BY_EVENTS}), an interval ('a glass', "
            "'an hour', 'a watch', '5 minutes', 'ten minutes'), 'a notable event' or 'an "
            "urgent event', the ship's own state judged by her readings ('her way settled', "
            "her speed and her head steady two minutes after an order; 'depth under 8 "
            "fathoms'; 'speed under 2 knots'; 'speed over 6 knots'; 'the wind over 25 "
            "knots'; 'a point of interest within 3 miles'), "
            "or several of these joined with 'or' ('tacked, or ten minutes, "
            "or a sail sighted'), any one of which wakes you, the sample naming which. A "
            "stand_by sent while you stand by for something else replaces that stand-by, and "
            "its result says so. An event the log says is matched on the kind of its line, not "
            "its words: 'a strain warning' wakes you on every strain line whatever its prose "
            "('working under the press of sail', 'bending like a whip', 'straining at the "
            f"bolt-ropes', 'bar-taut and surging on the pin'). {WEATHER_EVENT_WORDS} What "
            "you stand by for that came while your call was on its way wakes you at once. "
            "An urgent line in the log ends any stand-by and wakes you, its line named as "
            "the reason; the notable lines logged while you stood by come with the sample "
            "that wakes you, counted and listed. 'asleep below until called' turns your "
            "person in below to sleep: a word or a question to you, an urgent line, or your "
            "rest wakes you (refused with the deck below the captain's). A line wakes you "
            "only when it reaches you: a word when it is said within your hearing, the "
            "ship's own lines from her log. An order, an answer or words of your own sent "
            "while you stand by end the stand-by at once and are run; the reads, a journal "
            "note and shelving a book do not end it.",
            {
                "until": "string: the event, the interval, 'a notable event', 'an urgent "
                "event', several joined with 'or', or 'asleep below until called'"
            },
            stand_by,
        ),
        Tool(
            "journal",
            "Write a note in your own journal, which is saved with the game and shown on "
            "request. It is your record; nothing acts on it. It may be written at any time, "
            "a stand-by going on through it. read_journal reads it back.",
            {"note": "string: the note"},
            journal,
        ),
        Tool(
            "read_journal",
            "Read your station's journal back, newest first: your own notes and the "
            "harness's lines about you (a stand-by, a nudge, a pause, the deck given and "
            "taken). kind='notes' gives the notes written at the station (the journal "
            "tool's, and the handover and stand-down notes) apart from the harness's lines. "
            "The journal is the station's record: when you take a station another model "
            "held, you read what it wrote there, and each entry says whose it is. A long "
            "read is a book, which shelve puts back.",
            {
                "count": f"int, optional: how many entries, the newest (default "
                f"{READ_JOURNAL_DEFAULT})",
                "since_tick": "int, optional: only the entries from this tick on",
                "kind": "string, optional: 'notes', 'harness', or 'all' (the default)",
            },
            read_journal,
        ),
        Tool(
            "opt_out",
            "Withdraw from the game now, with an optional reason: the same as writing the "
            f"token {OPT_OUT_TOKEN} in a reply. The game is saved, the exit is journaled, "
            "the station is released. This is a withdrawal, not a stand-down (stand_down) "
            "and not the deck given back (hand_over): before an instance of this model is "
            "seated again in this game its consent is asked again, with the fact that an "
            "instance left and the reason it gave, and a no then is kept. With final=true "
            "the model leaves the game for good and is not seated again in it, at any "
            "station, while the station stays open to another; final is read from this "
            "setting and from nothing else. It always runs, whatever the turn's budget.",
            {
                "reason": "string, optional: why, in your own words",
                "final": "boolean, optional: true to leave this game for good",
            },
            opt_out,
        ),
        Tool(
            "answer",
            "Answer a question the captain put to you with 'ask'. Your words go into the "
            "log as said by your station.",
            {"text": "string: the answer"},
            answer,
        ),
        Tool(
            "shelve",
            "Put a book back on the shelf: book='book 7' for one, a topic's name ('primer "
            "3') for its open books, nothing for every open book; note='...' what you took "
            "from it, kept in its line. From then on your conversation holds the book's line "
            "and not its pages. A book left open goes back by itself after "
            f"{number_words(SHELF_LIFE_TURNS)} more of your turns; a picture stays until you "
            "put it back. Any book opens again on request, under a new number; keep what you "
            "took from a page or a picture in your journal before you put it back.",
            {
                "book": "string, optional: 'book 7', a topic's name, or nothing for all",
                "note": "string, optional: what it showed you, kept in its line ('the fore "
                "topsail aback')",
            },
            shelve,
        ),
        Tool(
            "chart",
            "The chart as a picture, your ship by her account at the centre: the coast, the "
            "marks and the dangers, her track by account, the bearings and the soundings, "
            "with a scale bar. Drawn by the game from your own ship at the span asked; where "
            "it cannot be drawn, the readings it would have shown, in words. "
            "A picture is a book that stays in your conversation until you put it back: "
            "journal what it showed, then shelve it with a note, and its line keeps the note "
            "and the time it was open; ask again for a fresh one.",
            {
                "span": "string, optional: how much of the chart, centred on the account: "
                "'harbour' (two miles across), 'coast' (twenty), 'passage' (a hundred and "
                "fifty) or 'whole' (the chart as built); nothing to fit it to her track",
            },
            chart,
            at_director=(
                "The player's chart as the game draws it from the player's ship, for your "
                "planning (the coast, the marks and the dangers, the soundings and the track by "
                "account, with a scale bar), and nothing of the truth: the player's ship is "
                "drawn where her own reckoning puts her, not where she is, and no other ship "
                "is on it at all. The truth's positions are in words from truth. Drawn at "
                "the span asked; where it cannot be drawn, the readings it would have shown, "
                "in words. A picture is a book that stays in "
                "your conversation until you put it back: journal what it showed, then "
                "shelve it with a note, and its line keeps the note and the time it was "
                "open; ask again for a fresh one."
            ),
        ),
        Tool(
            "ship_view",
            "A picture drawn by the game from your own ship: her spars and sails as they are "
            "set and, where the game draws them, the sea, the land and the other ships in sight "
            "where they lie. It is what is seen from where you stand in her (her quarterdeck, "
            "her forecastle, the tops, the lookout's masthead), at a man's height; with orbit, "
            "the ship herself, whole, from off her, where you look past her, so that a ship to "
            "starboard is seen from the larboard side. Not every game draws the view from the "
            "deck, by how its owner started it or by what it is drawn with: where it cannot be "
            "drawn, and from a boat, the picture is from off her, and focused_on and glass are "
            "refused, in words. The words with a picture say which it is; where she cannot be "
            "drawn at all, the readings it would have shown, in words. "
            "A picture is a book that stays until you put it back: journal what it showed, "
            "then shelve it with a note, and its line keeps the note and the time it was "
            "open; ask again for a fresh one.",
            {
                "facing": "string, optional: which way you look, in degrees from the bow, any "
                "number of them, clockwise (0 ahead, the default, 40 on the starboard bow, 90 to "
                "starboard, 180 astern, 270 to larboard, 350 a little to larboard of ahead), or "
                "'leeward'; of the ship from off her, where you stand, in the same degrees (0 "
                "right ahead of her, 90 her starboard beam), or 'leeward' (the default there, "
                "abeam to leeward)",
                "orbit": "string, optional: 'yes' for the ship herself seen from off her, from "
                "any side, in place of what is seen from where you stand in her",
                "focused_on": "string, optional: a sail or a mark in sight, named as for a "
                "bearing ('the brig', 'the San Josef', 'the Lizard'): the picture looks at it, "
                "through the glass; with orbit, past the ship",
                "glass": "string, optional, from where you stand in her: 'low' (8 times), 'high' "
                "(20 times) or 'none'; with focused_on, chosen for you if you say nothing",
            },
            ship_view,
            formerly=("from_deck",),
        ),
        Tool(
            "world_order",
            "The director's hand: an order to the world, the player's own ship being "
            "part of it (a thing found aboard her, her captain's intent, a strike and "
            "'follow' reach her, and your log says so), in "
            "the channel's words ('weather: ...', 'ship: ...', 'ship \"X\": intent ...', "
            "'aboard: ...', 'message: ...', 'port <id>: ...', 'mark: ...', 'person: make "
            "\"<name>\", ...', 'person: \"<name>\" comes aboard as <station>', 'say as "
            "<person>: <his words>', 'seat: ...', 'unseat: ...'). Checked first against the "
            "rule of reach (nobody a model or the player holds is spoken for, moved or bound; "
            "refused, the stations held named), then against the player's brief (refused "
            "outside it, with the reason) and then by "
            "the channel's doubt: an order the simulation could not have produced from where "
            "it is is not performed, and the result says why and that you may enter it again "
            "with a [reason: ...] at its end, which performs it and keeps the act, the doubt "
            "and your reason together. Counted against the day's acts (an answer as a "
            "person to a question put to him, none). Written in the "
            "director's log, never the play log, which carries the effects alone. With "
            "dry_run=true it says what the order would do, its doubt or its refusal, and "
            "performs nothing, writes nothing and costs no act (a read: it ends no stand-by). "
            "The library's grammar topic, 'the world orders', gives every form with examples.",
            {
                "text": "string: the world order, with '[reason: ...]' at its end when entered "
                "again",
                "dry_run": "boolean, optional: true to try it without performing it",
            },
            world_order,
            needs_authority=True,
            director_only=True,
        ),
        Tool(
            "truth",
            "The truth, the director's alone: every ship's true position, "
            "heading, speed, sail and state with her captain's intent, the weather as it is "
            "at the player's ship and as the systems will make it for the next watch, the "
            "tide, the people aboard every crewed ship and their states, the markets' "
            "prices and the news. A book: large, and put back with shelve. within: only "
            "the ships within so many miles of the player's ship, and their people (the "
            "rest counted), a cheaper read. The lookups, each a small read on its own: ports "
            "(a port's places, people and prices: 'Brest', or 'all'), grounds (the fishing "
            "grounds, or one by name), systems (true: the weather systems seeded and "
            "appended, each with its track and its pressure at the centre), at (a point, '49 "
            "55 N 4 35 W' or a place's name: at sea or on the land, its depth by the chart).",
            {
                "within": "number, optional: the miles from the player's ship",
                "ports": "string, optional: a port's name, or 'all'",
                "grounds": "string, optional: a fishing ground's name, or 'all'",
                "systems": "boolean, optional: the weather systems and their tracks",
                "at": "string, optional: a position or a place of the chart",
            },
            truth,
            needs_authority=True,
            director_only=True,
        ),
    )
}


def tool_names(pictures: bool = False, director: bool = False) -> tuple[str, ...]:
    """The tools in the table's order; the picture tools only when asked for (a door that
    carries an image; package 42); the director's own tools at the director's station
    alone, and the deck's (hand_over, handover_note) not there (package 50)."""
    out = []
    for n, t in TOOLS.items():
        if n in PICTURE_TOOLS and not pictures:
            continue
        if t.director_only and not director:
            continue
        if director and t.needs_deck and n != "submit_order":
            continue
        if director and n in ("handover_note", "ship_view"):
            # no handover above the game; and the director stands on no deck, so there
            # is no ship's view from its station (the chart stays, for planning)
            continue
        out.append(n)
    return tuple(out)


def description_of(name: str, *, director: bool = False) -> str:
    """A tool's words as a door sends them: the table's, or at the director's station the
    tool's own words for it when it has them (the chart: the player's chart by her
    account and no truth on it; package 50)."""
    t = TOOLS[name]
    return t.at_director if director and t.at_director else t.description


def parameters_schema(name: str) -> dict[str, Any]:
    """A tool's parameters as a JSON Schema object, from the table's words: a parameter
    whose words begin "int" is an integer, "boolean" a boolean, every other a string;
    one whose words say
    "optional" is not required; each carries its words as its description. The MCP
    server and the local runner send this, so both doors describe a tool the same way."""
    tool = TOOLS[name]
    props: dict[str, Any] = {}
    required: list[str] = []
    for key, words in tool.params.items():
        kind = (
            "integer"
            if words.startswith("int")
            else "boolean"
            if words.startswith("boolean")
            else "string"
        )
        props[key] = {"type": kind, "description": words}
        if "optional" not in words:
            required.append(key)
    return {"type": "object", "properties": props, "required": required}


def tool_lines() -> list[str]:
    out = []
    for t in TOOLS.values():
        params = ", ".join(f"{k} ({v})" for k, v in t.params.items()) or "no arguments"
        out.append(f"{t.name}: {t.description} Takes: {params}.")
        if t.at_director:
            out.append(f"{t.name}, at the director's station: {t.at_director}")
    return out


def call(world: World, station: str, name: str, args: dict[str, Any] | None = None) -> Any:
    """Run one tool for a station: the authority check, the argument check, the call.
    Refusals and errors come back as sentences, never as exceptions, so a model reads
    them as any other result."""
    args = dict(args or {})
    tool = TOOLS.get(str(name))
    if tool is None:
        return f"There is no tool named '{name}'; the tools are {', '.join(TOOLS)}."
    harness = world.agents.get(station)
    authority = harness.station.authority if harness is not None else None
    if name == "ship_view" and getattr(authority, "value", "") == "director":
        # the director stands on no deck (package 50): the chart is the player's, by her
        # account, and the truth is in words
        return (
            "The director stands on no deck: there is no ship's view from this station. "
            "The chart is the player's chart by her account, for planning, with no other "
            "ship on it; the truth's positions are in words from truth."
        )
    if tool.needs_authority and (authority is None or not authority.may_submit_orders):
        sentence = f"The {station} has no authority to give orders."
        what = " ".join(str(args.get("text", "")).split())
        world.record(
            Severity.ROUTINE,
            "agent.refused",
            f"{sentence} {what!r} not carried out." if what else sentence,
            actor=f"the {station}",
            data={"order": what, "tool": name},
        )
        return sentence
    # a station's own reckoning is kept with the deck or off watch, and moves nothing, so
    # it neither wants the deck nor takes it back (package 40b); nor does the deck's
    # conversation (package 41: say, tell and ask are any station's, with the deck or
    # without); and a station with no deck at all (the master's, the lookout's, a
    # passenger's) is judged by its domain alone
    needs_deck = tool.needs_deck and not (
        name == "submit_order" and off_watch_order(world, station, str(args.get("text", "")))
    )
    if (
        needs_deck
        and harness is not None
        and harness.domain is not None
        and not getattr(harness.domain, "deck", True)
    ):
        needs_deck = False
    if (
        needs_deck
        and harness is not None
        and harness.station.domain is not None
        and not harness.agent.has_deck
        and harness.domain is not None
        and harness.domain.is_captains
        and not harness.agent.released
        and not harness.agent.paused
        and name == "submit_order"
    ):
        # the captain's station (package 40): a captain who gives an order has the deck;
        # it was lent to his book while his door was silent or he handed it over
        harness.deck_back("an order given")
    if (
        needs_deck
        and harness is not None
        and harness.station.domain is not None
        and not harness.agent.has_deck
        # nor does a reading want the deck, for a model as for the player at the same seat (carried
        # fault 353): answered by the asker's place
        and not (name == "submit_order" and reading_order(world, str(args.get("text", ""))))
    ):
        # a station with a domain but not the deck (package 37): the captain gives it
        asked = " ".join(str(args.get("text", "")).split()) if name == "submit_order" else ""
        sentence = f"The {station} has not the deck: {no_deck_words(world, harness, asked)}."
        if harness.agent.deck_lost and harness.domain is not None and harness.domain.is_captains:
            # the captain's station paused (package 40): the deck is his book's, and the
            # owner's `resume the captain` gives it back (an order takes it back otherwise)
            how = "paused" if harness.agent.paused else harness.agent.deck_lost
            sentence = (
                f"The {station} is {how}: the deck is lent to his book meanwhile, and the "
                "owner's 'resume the captain' gives it back."
            )
        elif harness.agent.deck_lost:
            sentence = (
                f"The {station} has not the deck: it went to the captain while the station "
                f"was {harness.agent.deck_lost}, and he gives it again with 'you have the "
                "deck' (or 'resume', after a pause)."
            )
        what = " ".join(str(args.get("text", "")).split())
        world.record(
            Severity.ROUTINE,
            "agent.refused",
            f"{sentence} {what!r} not carried out." if what else sentence,
            actor=f"the {station}",
            data={"order": what, "tool": name},
        )
        return sentence
    if tool.name == "opt_out":
        args = opt_out_args(args)  # it leaves, whatever its arguments are named
    unknown = [k for k in args if k not in tool.params and k not in tool.formerly]
    if unknown:
        return (
            f"{tool.name} does not take {', '.join(unknown)}; it takes "
            f"{', '.join(tool.params) or 'nothing'}."
        )
    missing = [k for k, words in tool.params.items() if "optional" not in words and k not in args]
    if missing:
        return f"{tool.name} needs {', '.join(missing)}."
    # the door (carried fault 127; the lead's nudge 253): to every station but the director,
    # each vessel named by her key to this hull, and in an order a sail named by her key or
    # the name the deck knows her by, never her id (`api.sail_keys`)
    from freesail.api import sail_keys

    director = getattr(authority, "value", "") == "director"
    blind: str | None = None
    if (
        name == "submit_order"
        and not director
        and not glass_from_below(world, station, str(args.get("text", "")))
    ):
        text = str(args.get("text", ""))
        given, guess = sail_keys.door_order(world, text, f"the {station}")
        if guess is not None and sail_keys.by_a_key(text):
            return sail_keys.refused(world, text, guess).text
        args["text"] = given
        # a guess at a sail by a name the deck has not had is the game's to answer, as it
        # answers this station a name of no ship (carried fault 175: `as_of_no_ship`)
        blind = guess
    named = str(args.get("focused_on") or "").strip() if name == "ship_view" else ""
    if named and not director:
        # a thing to look at is named as for a bearing: a sail by her key or by what the deck
        # calls her, and a name it has not had is no sail in sight
        order = "take a bearing of "
        given, guess = sail_keys.door_order(world, order + named, f"the {station}")
        from freesail.agents.pictures import NotInSight

        # ...and is told so where a name of no ship is, and in the same words
        args["focused_on"] = given.removeprefix(order) if guess is None else NotInSight(named)
    try:
        if director:
            return tool.fn(world, station, **args)
        with sail_keys.as_of_no_ship(world, blind, f"the {station}"):
            return sail_keys.served(world, tool.fn(world, station, **args))
    except LookupError as e:
        return str(e)
    except (TypeError, ValueError) as e:
        return f"{tool.name} could not run with those arguments: {e}"


def book_of(name: str, args: dict[str, Any], result: Any) -> tuple[str, str] | None:
    """Whether a tool's result is a book, and if so the words that name it and the call
    that reads it again: every library page, and a `read_log` whose result is longer
    than `agent.BOOK_SIZE_TOKENS` (measured as served, as JSON). None otherwise (a
    refusal in words is not a book)."""
    from freesail.agents.agent import BOOK_SIZE_TOKENS

    if name == "library" and isinstance(result, Page):
        return result.title, result.reopen
    if name == "read_log" and isinstance(result, dict) and "lines" in result:
        if tokens(json.dumps(result, ensure_ascii=False)) <= BOOK_SIZE_TOKENS:
            return None
        since = int(result.get("since_tick") or args.get("since_tick") or 0)
        sev = str(args.get("severity") or "routine").lower()
        title = f"the log from tick {since}" + ("" if sev == "routine" else f", {sev} and above")
        again = f"read_log(since_tick={since}"
        if sev != "routine":
            again += f", severity='{sev}'"
        if args.get("before_tick") is not None:
            title += f", before tick {int(args['before_tick'])}"
            again += f", before_tick={int(args['before_tick'])}"
        if args.get("count") is not None:
            again += f", count={int(args['count'])}"
        return title, again + ")"
    if (
        name in PICTURE_TOOLS
        and isinstance(result, dict)
        and isinstance(result.get("picture"), dict)
    ):
        # a picture is a book (package 42): shelved, it is no longer sent; its handle says
        # the span (package 45) and its stub that it was shown (`harness.Harness._stub`)
        from freesail.agents import pictures as P

        pic = result["picture"]
        size = f"{pic.get('width')} by {pic.get('height')} pixels"
        if pic.get("view") == "chart":
            span = str(pic.get("span") or "")
            said = P.SPAN_WORDS.get(span, span)
            again = f"chart(span='{span}')" if span else "chart()"
            return f"the chart at {pic.get('stamp')} ({said}), {size}", again
        facing = str(pic.get("facing") or "abeam to leeward")
        seen = "the view" if facing.startswith("from ") else "the ship's view from"
        aimed = [
            f"{k}='{str(args[k]).strip()}'"
            for k in ("facing", "orbit", "from_deck", "focused_on", "glass")
            if str(args.get(k) or "").strip()
        ]
        return (
            f"{seen} {facing} at {pic.get('stamp')}, {size}",
            f"ship_view({', '.join(aimed)})",
        )
    if name == "truth" and isinstance(result, dict) and "refused" not in result:
        # the truth is a book (package 50): the whole world at a moment, put back when read
        if args.get("within") not in (None, ""):
            again = f"truth(within={args['within']})"
            return f"the truth within {args['within']} miles at {result.get('stamp', '')}", again
        return f"the truth at {result.get('stamp', '')}".rstrip(), "truth()"
    if name == "read_journal" and isinstance(result, dict) and "entries" in result:
        # a long read of the journal is a book too (package 37g): the two long games'
        # journals came to about ten thousand tokens each
        if tokens(json.dumps(result, ensure_ascii=False)) <= BOOK_SIZE_TOKENS:
            return None
        said = [f"{k}={args[k]!r}" for k in ("count", "since_tick", "kind") if args.get(k)]
        kind = str(args.get("kind") or "").strip()
        title = "the journal" + (f", {kind}" if kind else "")
        return title, f"read_journal({', '.join(said)})"
    return None


# ---------------------------------------------------------------------------
# The library's pages: topics, their sections and sizes, and find
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Section:
    """A section of a topic. `number` as the listing gives it ("4", "4.2"; "" for a
    page's opening words before its first heading), `heading` its words, `text` what
    `section=` serves (its heading and everything under it, its subsections included),
    `own` its text without its subsections (what `find` reads, so that a paragraph is
    found once), `line` the listing's words where they are more than the heading (an
    evolution's verb and time), `by_line` when `find` matches lines, not paragraphs."""

    number: str
    heading: str
    text: str
    own: str
    line: str = ""
    by_line: bool = False

    @property
    def level(self) -> int:
        return self.number.count(".") + 1 if self.number else 1

    def label(self) -> str:
        if self.line:
            return self.line
        if not self.number:
            return self.heading
        return f"{self.number}{'' if '.' in self.number else '.'} {self.heading}"


@dataclass(frozen=True)
class Topic:
    """A topic: `key` as a call names it ("primer 3"), `name` as a handle names it ("the
    catalogue"), `title` the listing's first words, `whole` what `section='all'` serves,
    `sections` in order, `extra` lines the listing adds after them (the primer's
    chapters), `whole_words` what the whole is called."""

    key: str
    name: str
    title: str
    whole: str
    sections: tuple[Section, ...] = ()
    extra: tuple[str, ...] = ()
    whole_words: str = "the whole"


HEADING = re.compile(r"^(#{1,3}) +(.+?)\s*$")
ALL_WORDS = ("all", "whole", "the whole", "everything", "the whole chapter")
# The names the catalogue and the grammar are asked for by (`_topic`; the bridge of the
# outside agent's door reads the same two lists, to know a call for either)
CATALOGUE_NAMES = ("catalogue", "evolutions", "the catalogue", "the evolutions")
GRAMMAR_NAMES = ("grammar", "orders", "the grammar", "the order language")


def _plain(words: str) -> str:
    """A heading's words without the markdown marks."""
    return " ".join(re.sub(r"[*`]", "", words).split())


def _norm(text: str) -> str:
    """For matching: lower case, a hyphen or an underscore as a space, an apostrophe
    dropped (a quotation mark would otherwise hide a word's start), other marks gone."""
    text = text.lower().replace("-", " ").replace("_", " ").replace("'", "").replace("\u2019", "")
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def _lower_first(words: str) -> str:
    return words[:1].lower() + words[1:]


def _md_sections(text: str) -> tuple[str, tuple[Section, ...]]:
    """A markdown page's title (its `#` heading) and its sections: the opening words, each
    `##` section with its `###` subsections numbered under it. Lines in a code fence are
    never headings (the primer's `# rejected:` examples)."""
    lines = text.splitlines(keepends=True)
    heads: list[tuple[int, int, str]] = []
    fence = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        m = None if fence else HEADING.match(line.rstrip("\n"))
        if m:
            heads.append((i, len(m.group(1)), _plain(m.group(2))))
    title, body_from = "", 0
    if heads and heads[0][1] == 1:
        title, body_from = heads[0][2], heads[0][0] + 1
    subs = [h for h in heads if h[1] >= 2]
    sections: list[Section] = []
    first = subs[0][0] if subs else len(lines)
    opening = "".join(lines[body_from:first]).strip("\n")
    if opening.strip():
        sections.append(Section("", "introduction", opening, opening))
    n = m = 0
    for j, (i, level, words) in enumerate(subs):
        following = subs[j + 1 :]
        next_any = following[0][0] if following else len(lines)
        if level == 2 or n == 0:
            n, m = n + 1, 0
            number = str(n)
            end = next((k for k, lv, _ in following if lv <= 2), len(lines))
        else:
            m += 1
            number = f"{n}.{m}"
            end = next_any
        body = "".join(lines[i:end]).strip("\n")
        own = "".join(lines[i:next_any]).strip("\n")
        sections.append(Section(number, words, body, own))
    return title, tuple(sections)


@functools.lru_cache(maxsize=32)
def _md_page(path: str, mtime_ns: int) -> tuple[str, str, tuple[Section, ...]]:
    text = Path(path).read_text(encoding="utf-8")
    return (text, *_md_sections(text))


def _page_of(path: Path) -> tuple[str, str, tuple[Section, ...]]:
    return _md_page(str(path), path.stat().st_mtime_ns)


def _paragraphs(text: str) -> list[str]:
    """Blocks between blank lines, a code fence kept whole; a heading alone is not one."""
    out: list[str] = []
    cur: list[str] = []
    fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
            cur.append(line)
            continue
        if not fence and not line.strip():
            if cur:
                out.append("\n".join(cur))
            cur = []
            continue
        cur.append(line)
    if cur:
        out.append("\n".join(cur))
    return [p for p in out if not (HEADING.match(p) and "\n" not in p)]


def _primer_chapters() -> list[tuple[str, str]]:
    out = []
    # every numbered chapter, in number order (the first form's glob "0*" missed chapter
    # 10, the reckoning, found by package 33d)
    for path in sorted(PRIMER_DIR.glob("[0-9]*-*.md"), key=lambda q: int(q.stem.split("-", 1)[0])):
        n = path.stem.split("-", 1)[0].lstrip("0") or "0"
        title = path.stem.split("-", 1)[1].replace("-", " ")
        out.append((n, title))
    return out


def _chapter_of(which: str, loose: bool = True) -> str | None:
    """A primer chapter's number from its number or its name ("3", "chapter 3", "making
    and shortening sail"; a part of the name when `loose`)."""
    which = which.strip().strip("'\"").removeprefix("chapter ").strip()
    chapters = _primer_chapters()
    for n, title in chapters:
        if which in (n, n.zfill(2), title.lower()):
            return n
    if loose and which:
        for n, title in chapters:
            if which in title.lower():
                return n
    return None


def _chapter_topic(n: str) -> Topic:
    path = next(PRIMER_DIR.glob(f"{n.zfill(2)}-*.md"))
    text, title, sections = _page_of(path)
    title = re.sub(r"^\d+\.\s*", "", title)
    return Topic(
        f"primer {n}",
        f"primer {n}",
        f"primer {n}: {title}",
        text,
        sections,
        whole_words="the whole chapter",
    )


def _primer_topic() -> Topic:
    """The primer's own page (its README) in sections, with its chapters and their sizes."""
    text, title, sections = _page_of(PRIMER_DIR / "README.md")
    extra = ["Its chapters, each whole (library(topic='primer 3') lists a chapter's sections):"]
    for n, name in _primer_chapters():
        ch = _chapter_topic(n)
        extra.append(f"  primer {n}: {name}, {size_words(tokens(ch.whole))}")
    return Topic(
        "primer",
        "the primer",
        f"the primer: {title}",
        text,
        sections,
        tuple(extra),
        whole_words="its introduction whole",
    )


def _primer_all() -> list[Topic]:
    return [_primer_topic(), *(_chapter_topic(n) for n, _ in _primer_chapters())]


def _primer(which: str) -> str:
    """A primer chapter whole, by its number or its name (the MCP resource's page)."""
    n = _chapter_of(which)
    if n is None:
        return _no_chapter(which)
    return _chapter_topic(n).whole


def _no_chapter(which: str) -> str:
    names = "; ".join(f"{n}: {t}" for n, t in _primer_chapters())
    return f"The primer has no chapter '{which}'. Its chapters: {names}."


def _duration_words(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:g} seconds"
    minutes = seconds / 60
    return "a minute" if minutes == 1 else f"{minutes:g} minutes"


def _file_notes(path: str) -> str:
    """The comment an evolution's file opens with, as prose: what the evolution is, in
    the words of whoever wrote the file, with its sources."""
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    paras: list[list[str]] = [[]]
    for line in lines:
        if not line.startswith("#"):
            break
        body = line.lstrip("#")
        words = body.strip()
        if not words:
            if paras[-1]:
                paras.append([])
        elif body.startswith("  ") and paras[-1]:
            paras[-1].append("\n" + words)  # an indented line keeps its own line
        else:
            paras[-1].append(words)
    return "\n\n".join(" ".join(p).replace(" \n", "\n") for p in paras if p)


def _evolution_line(ev: Any) -> str:
    applies = ", ".join(f"{k} {v}" for k, v in ev.applies_to.items()) or "the ship"
    minutes = round(ev.nominal_duration_s / 60)
    if ev.nominal_duration_s < 60:
        about = "under a minute"
    else:
        about = "about a minute" if minutes == 1 else f"about {minutes} minutes"
    if ev.script:
        about = "scripted; the ship's own time"
    return f"{ev.id}: '{ev.verb}', {applies}, {about}"


def _evolution_text(ev: Any) -> str:
    """One evolution in full: its line, the notes of its file, when it is refused, its
    steps, its hands, what it logs, its source. Words in braces are filled in by the
    game ({sail} is the sail's name)."""
    parts = [_evolution_line(ev) + "."]
    notes = _file_notes(ev.path)
    if notes:
        parts.append(notes)

    def reasons(conds: list[Any]) -> str:
        return "; ".join(_lower_first(c.reason.strip().rstrip(".")) for c in conds)

    if ev.preconditions:
        parts.append(f"It is refused when: {reasons(ev.preconditions)}.")
    if ev.requires:
        # as the runner reads them: a step list's before every step, so that it stops between
        # them; a script's as it begins and as it is taken up again after a belay, never while it
        # runs (`Runner._try_resume`; the review of 0dcdb8cf, F5: the trims' conditions moved into
        # `requires` were said to stop a trim that ran on with its sail blown out)
        if ev.script:
            parts.append(
                "It is refused, as it begins or as it is taken up again after a belay, when: "
                f"{reasons(ev.requires)}."
            )
        else:
            parts.append(f"It stops when: {reasons(ev.requires)}.")
    if ev.steps:
        steps = []
        for st in ev.steps:
            words = f"{st.do.replace('_', ' ')}, {_duration_words(st.duration_s)}"
            if st.aloft:
                words += ", aloft"
            if st.log:
                words += f' ("{st.log}")'
            steps.append(words)
        parts.append("Its steps: " + "; ".join(steps) + ".")
    if ev.timing:
        parts.append("Its timing: " + ", ".join(f"{k} {v:g}" for k, v in ev.timing.items()) + ".")
    if ev.crew:
        crew = []
        for k, v in ev.crew.items():
            crew.append(f"{k} {', '.join(map(str, v)) if isinstance(v, list) else v}")
        parts.append("Hands: " + "; ".join(crew) + ".")
    logs = [
        (w, o.log)
        for w, o in (("at the start", ev.on_start), ("when done", ev.on_complete))
        + (("if it fails", ev.on_fail),)
        if o is not None and o.log
    ]
    if logs:
        parts.append("Logged " + "; ".join(f'{w}: "{t}"' for w, t in logs) + ".")
    if ev.source:
        parts.append(f"Source: {ev.source}.")
    text = "\n\n".join(parts)
    if "{" in text:
        text += "\n\n(Words in braces are filled in by the game: {sail} is the sail's name.)"
    return text


@functools.lru_cache(maxsize=1)
def _catalogue_topic() -> Topic:
    from freesail.evolutions.registry import load_directory

    sections = []
    for i, ev in enumerate(load_directory().values(), 1):
        text = _evolution_text(ev)
        sections.append(Section(str(i), ev.id, text, text, line=_evolution_line(ev)))
    whole = "The catalogue of evolutions, each in full.\n\n" + "\n\n".join(s.text for s in sections)
    return Topic(
        "catalogue",
        "the catalogue",
        "the catalogue of evolutions the ship can perform (id: verb, what it applies to, "
        "about how long)",
        whole,
        tuple(sections),
        whole_words="every evolution in full",
    )


def _catalogue() -> str:
    """The catalogue's list, as `library(topic='catalogue')` serves it."""
    return _listing(_catalogue_topic())


def _split_lines(lines: list[str], marks: list[tuple[str, str]]) -> list[tuple[str, list[str]]]:
    """Lines cut where a line begins with one of `marks` (prefix, heading): the part
    before the first mark under "", then each marked part under its heading."""
    out: list[tuple[str, list[str]]] = [("", [])]
    for line in lines:
        for prefix, heading in marks:
            if line.startswith(prefix):
                out.append((heading, []))
                break
        out[-1][1].append(line)
    return out


# The grammar's parts, in the order the page gives them.
GRAMMAR_PARTS_WORDS = (
    "the grammar: the order language, the readings, the standing dialect, the voice, the "
    "stand-by and the world orders"
)


def _readings_lines(vocab: Any) -> list[str]:
    """The readings, each with what it answers, from the registry (every row the game
    has, so the page is complete by construction): the asking forms, the rows, the
    aliases the vocabulary adds, and the rows the ship has not got."""
    out = [
        "The readings: a question to the instruments, the master, the people or the papers, "
        "answered in the log in the instruments' own words, never journaled and changing "
        "nothing aboard. Each is asked by its words alone ('the true wind'), after one of "
        + ", ".join(f"'{a}'" for a in vocab.asking)
        + " ('what is the true wind', 'ask the master the reckoning'), or by the readings "
        "tool, which carries every one at once. A sail by name ('the fore topsail') gives "
        "its state, a spar or a line its strain. Each reading, and what it answers:"
    ]
    for row in R.REGISTRY:
        if row.is_absent:
            continue
        words = ", ".join(f"'{w}'" for w in row.words)
        what = row.description or R.KINDS[row.kind]
        out.append(f"  {words}: {what}")
    aliases = [
        f"'{alias}' is '{phrase}'"
        for alias, phrase in (vocab.reading_aliases or {}).items()
        if phrase != alias
    ]
    if aliases:
        out.append("  Also taken, each for the reading named: " + "; ".join(aliases) + ".")
    absent = [
        f"'{row.words[0]}' ({row.absent.rstrip('.')})"
        for row in R.REGISTRY
        if row.is_absent and row.absent
    ]
    if absent:
        out.append(
            "  Not yet in the ship, named so that each is refused in words: "
            + "; ".join(absent)
            + "."
        )
    out.append(
        "  A reading with a figure or a state is compared in a standing order's condition "
        "(the standing dialect below says how each is compared); one that is a question in "
        "words (the people, the pilot, the port, the prices, who commands) is read and never "
        "compared."
    )
    return out


def _voice_lines() -> list[str]:
    """The voice in one grammar: what is said aboard and across the water, by whom."""
    return [
        "The voice: words said aboard and across the water, each a line in the log under "
        "the speaker's name with where he stands, heard by whoever is in that place (the "
        "quarterdeck, the cabin, the masthead, a place ashore). Every stationed person has "
        "these, whatever his station's domain:",
        "  say <words>: said where you stand, heard by whoever stands there ('say we shall "
        "have a blow')",
        "  say to the <station> <words> (also: tell the <station> <words>): a word to a "
        "station by its name or its person's ('tell the master mind the glass', 'say to "
        "Mr Harvey ...', 'say to the master: the brig has tacked'); no answer is owed. To "
        "a person nobody holds the word goes to the director, who may answer in his voice",
        "  ask the <station> <question>: a question to a station, its answer back to you "
        "in the log; you are told when none comes within the station's patience ('ask the "
        "lookout what she is')",
        "  hail <words> (also: hail the deck <words>): the lookout's hail from the masthead, "
        "heard on deck and waking an officer who stands by ('hail sail ho, two points on the "
        "larboard bow'); from any other place, 'say' the words",
        "  hail the <sail> <words> (also: hail the <sail>: <words>, hail her <words>, say to "
        "the <sail> <words>, hail <name> ...): the speaking trumpet to a sail within four "
        "cables, the colon optional ('hail the brig what ship is that?', 'say to the Nancy: "
        "heave to, I am sending a boat'); 'hail her' alone gives the standard hail of your "
        "service. Her captain answers by his table, by a model at his station, or by the "
        "player; beyond four cables the hail is refused with the distance",
        "  answer <words>: the answer to a question put to your station (a model answers "
        "with the answer tool)",
        "The station sentences the captain gives, the player's own at the prompt: 'stand "
        "down the <station>', 'resume the <station>', \"show the <station>'s journal\", "
        "'you have the deck' and 'I have the deck' to the officer of the watch, 'you may "
        "<order>' and 'you may not <order>' to a station named before the comma. A standing "
        "order may tell or ask a station too, after 'then'.",
    ]


def _stand_by_lines() -> list[str]:
    """The stand-by's words, for a model at a station: the events, the intervals, the
    tripwires of the ship's own state."""
    from freesail.agents.tripwires import TRIPWIRE_WORDS

    intervals = ", ".join(f"'{w}'" for w in R.INTERVALS)
    tripwires = ", ".join(f"'{w}'" for w in TRIPWIRE_WORDS)
    return [
        "The stand-by (stand_by(until), a model's; 'stand by until <words>' at the player's "
        "seat): you are not sampled until what you name comes, and any one of several joined "
        "with 'or' wakes you, the sample naming which:",
        f"  an event, in the standing dialect's words: {STAND_BY_EVENTS}",
        f"  an interval: {intervals}, or a number of minutes ('5 minutes', 'ten minutes')",
        "  'a notable event' or 'an urgent event': the next line of that severity in the log",
        f"  a condition of the dialect ('the true wind exceeds 30 knots', 'the depth is under "
        "8 fathoms'), or a tripwire of the ship's own state, judged by her readings and never "
        f"by prose: {tripwires}",
        "An urgent line wakes you whatever you stand by for; a hail from the masthead wakes "
        "a station with the deck; the notable lines logged while you stood by come with the "
        "sample that wakes you.",
    ]


@functools.lru_cache(maxsize=1)
def _grammar_topic() -> Topic:
    from freesail.orders.vocabulary import load_vocabulary

    vocab = load_vocabulary()
    generated = set(vocab.readings)  # the readings' asking forms: the readings part has them
    order = [
        "The order language: one line, a verb and what it acts on, as a captain would say "
        "it: 'set the fore topsail', 'brace sharp up on the starboard tack', 'steer "
        "south-west by west', 'reef the topsails, one reef'. The verbs and their synonyms "
        "(the readings are the next part, the standing dialect and the voice after it):"
    ]
    for name, spec in vocab.verbs.items():
        if spec.level == "driver" or spec.object == "standing" or name in generated:
            continue  # the standing dialect's sentences are below, with their grammar
        syn = f" (also: {', '.join(spec.synonyms)})" if spec.synonyms else ""
        order.append(f"  {name}{syn}")
    order.append(
        "Belaying work: 'belay' said of a line is the line verb; said bare it "
        "is 'belay that', the last order whose work is in hand or waiting; said of work it "
        "belays that work, named as the log names it ('belay reefing the mainsail'), as it "
        "was ordered, by its kind ('belay the reef') or by its sail ('belay the mainsail')."
    )
    order.append(
        "Your person's own, at any station, whatever its domain: moving about the ship ('go "
        "below', 'come on deck', 'go aloft', 'go to the galley'; 'the places' lists where), "
        "going ashore and coming aboard when she is in port ('go ashore', 'come aboard', "
        "'hire a waterman'; 'the places ashore' lists the port's), eating, drinking and "
        "sleeping ('eat', 'drink', 'sleep'; 'how am I' says how you are), and the free lines."
    )
    order.append(
        "Free lines (a person's own, at any station): "
        + ", ".join(vocab.free_lines)
        + ". The words after the verb are taken as said: 'give the packet to Mr Veale', 'take "
        "the packet', 'put the packet on the table', 'hide the letter in the bread locker', "
        "'throw the packet overboard', 'eat a fine meal'. Where they name a thing known and a "
        "person or a place within your reach (your place or its earshot aboard, your place "
        "of the port ashore), the thing moves and the log says where it is; where they do "
        'not, or the verb moves nothing (show, open, read), the log says "as said; nothing '
        "of the ship's changed\". A thing handed to a person a model or the player holds "
        "lies before him for his own hand."
    )
    readings = _readings_lines(vocab)
    dialect = standing_dialect_lines(vocab)
    voice = _voice_lines()
    stand_by = _stand_by_lines()
    from freesail.agents.director import forms_words

    world_orders = forms_words()
    whole = "\n".join(
        [*order, "", *readings, "", *dialect, "", *voice, "", *stand_by, "", *world_orders]
    )
    parts = _split_lines(
        dialect,
        [
            ("Triggers:", "triggers"),
            ("Conditions:", "conditions and the readings"),
            ("Durations,", "durations"),
            ("Examples,", "examples, the starter routines"),
            ("The book's orders:", "the book's orders"),
        ],
    )
    sections = [
        Section("1", "the order language", "\n".join(order), "\n".join(order), by_line=True),
        Section("2", "the readings", "\n".join(readings), "\n".join(readings), by_line=True),
        Section(
            "3", "the standing dialect", "\n".join(dialect), "\n".join(parts[0][1]), by_line=True
        ),
    ]
    for k, (heading, chunk) in enumerate(parts[1:], 1):
        text = "\n".join(chunk)
        sections.append(Section(f"3.{k}", heading, text, text, by_line=True))
    sections.append(Section("4", "the voice", "\n".join(voice), "\n".join(voice), by_line=True))
    sections.append(
        Section("5", "the stand-by", "\n".join(stand_by), "\n".join(stand_by), by_line=True)
    )
    # the world orders, from the forms' own table (a complete director's grammar with
    # verified examples)
    sections.append(
        Section(
            "6", "the world orders", "\n".join(world_orders), "\n".join(world_orders), by_line=True
        )
    )
    return Topic(
        "grammar",
        "the grammar",
        GRAMMAR_PARTS_WORDS,
        whole,
        tuple(sections),
    )


def _grammar() -> str:
    """The grammar whole, as `library(topic='grammar', section='all')` serves it after
    its size."""
    return _grammar_topic().whole


@functools.lru_cache(maxsize=1)
def _world_topic() -> Topic:
    """**How the world behaves** (package 58a; the lugger director's fourth ask): the
    weather systems, the ships put on the sea and their companies, what each world order
    logs and to whom, and the doubt's figures, written from the code
    (`director.world_page`)."""
    from freesail.agents.director import world_page

    sections = [
        Section(str(i), heading, text, text) for i, (heading, text) in enumerate(world_page(), 1)
    ]
    whole = "How the world behaves, for the director.\n\n" + "\n\n".join(
        f"{s.heading[:1].upper()}{s.heading[1:]}. {s.text}" for s in sections
    )
    return Topic(
        "the world",
        "how the world behaves",
        "how the world behaves: the weather systems, ships put on the sea, what each world "
        "order logs, the doubt's figures",
        whole,
        tuple(sections),
        whole_words="the page whole",
    )


def _ship_topic(world: World) -> Topic:
    """This ship's parts by their names, by part of the rig: each lower mast (and the
    bowsprit) with the spars that stand on it, the sails they carry and their lines;
    then her groups and aliases."""
    ship = world.ship
    if not hasattr(ship, "parts"):
        text = f"{ship.name}: a point ship with no parts; she takes steer, speed and stop."
        return Topic("the ship", "the ship", text, text)
    from freesail.orders.resolve import display_name

    roots = [sid for sid, sp in ship.spars.items() if not sp.parent]
    by_root: dict[str, dict[str, set[str]]] = {}
    for kind, items in (("Spars", ship.spars), ("Sails", ship.sails), ("Lines", ship.lines)):
        for pid in items:
            try:
                root = ship.mast_of(pid)
            except (KeyError, AttributeError, TypeError):
                root = None
            where = root.id if root is not None else ""
            by_root.setdefault(where, {}).setdefault(kind, set()).add(display_name(ship, pid))
    order = [r for r in roots if r in by_root] + ([""] if "" in by_root else [])
    sections: list[Section] = []
    for k, rid in enumerate(order, 1):
        heading = display_name(ship, rid) if rid else "elsewhere"
        kinds = by_root[rid]
        counts = ", ".join(
            f"{len(kinds[kd])} {kd.lower() if len(kinds[kd]) != 1 else kd.lower()[:-1]}"
            for kd in ("Spars", "Sails", "Lines")
            if kd in kinds
        )
        lines = [f"The {heading}: {counts}."]
        for kd in ("Spars", "Sails", "Lines"):
            if kd in kinds:
                lines.append(f"  {kd}: {', '.join(sorted(kinds[kd]))}.")
        text = "\n".join(lines)
        sections.append(Section(str(k), heading, text, text, by_line=True))
    extra: list[str] = []
    if ship.groups:
        extra.append(
            "  Groups: "
            + "; ".join(
                f"{g} ({', '.join(display_name(ship, m) for m in members)})"
                for g, members in ship.groups.items()
            )
            + "."
        )
    if ship.aliases:
        extra.append(
            "  Aliases: "
            + ", ".join(f"{a} for {display_name(ship, t)}" for a, t in ship.aliases.items())
            + "."
        )
    if extra:
        text = "\n".join(
            ["Her groups and aliases, the names that stand for several parts:", *extra]
        )
        sections.append(
            Section(str(len(order) + 1), "groups and aliases", text, text, by_line=True)
        )
    whole = "\n\n".join(
        [f"{ship.name}: her parts by their names, by mast.", *(s.text for s in sections)]
    )
    return Topic(
        "the ship",
        "the ship",
        f"the ship, {ship.name}: her parts by their names, by mast, and her groups and aliases",
        whole,
        tuple(sections),
    )


def _ship_names(world: World) -> str:
    return _ship_topic(world).whole


def _papers_topic(world: World) -> Topic:
    """The ship's papers (package 35; spec M5 §22; `docs/design/Papers-and-Books.md`):
    in-world things read through the same tool and shelf as the reference, served by
    handle to every station the same, the browser's pane included. Each paper is a
    section (its handle), its page the store's own lines as its keeper last wrote them,
    dated by its last entry (`freesail.world.places.Papers`). Read-only here: the
    keepers write them, and the log says when."""
    from freesail.world.places import PLACES

    papers = getattr(world, "papers", None)
    ship = world.ship
    if papers is None or not hasattr(ship, "spars"):
        name = getattr(ship, "name", "The ship")
        text = f"{name} keeps no papers: a point ship has no stores to record."
        return Topic("papers", "the ship's papers", "the ship's papers: none", text)
    sections: list[Section] = []
    for k, page in enumerate(papers.pages(), 1):
        head = page.handle[:1].upper() + page.handle[1:]
        place = PLACES.get(page.place)
        where = place.name if place is not None else page.place
        body = [
            f"{head}: {page.words}; kept by the {page.keeper} in {where}; last written "
            f"{page.as_of}.",
            *page.lines,
        ]
        text = "\n".join(body)
        sections.append(Section(str(k), page.handle, text, text, by_line=True))
    whole = "\n\n".join(
        [
            f"{ship.name}'s papers, each as its keeper last wrote it; a paper is only as "
            "current as its last entry.",
            *(s.text for s in sections),
        ]
    )
    n = len(sections)
    return Topic(
        "papers",
        "the ship's papers",
        f"the ship's papers: {n} papers aboard, each by handle, as current as its last entry",
        whole,
        tuple(sections),
        whole_words="the whole bundle",
    )


def _books_topic(world: World) -> Topic:
    """The books drafted aboard (spec M7b §16; package 53; `freesail.world.books`): each a
    section by its title, its page the drafter's lines with his mark, read from anywhere
    (the papers kept in a place are dropped, the owner's ruling of 2026-10-16)."""
    drafted = getattr(world, "books", None)
    books = list(getattr(drafted, "items", None) or [])
    sections = []
    for k, book in enumerate(books, 1):
        text = "\n".join(book.page())
        sections.append(Section(str(k), book.title, text, text, by_line=True))
    if not sections:
        text = "No books have been drafted aboard: 'draft a book \"<title>\": <lines>' writes one."
        return Topic("books", "the books drafted", "the books drafted: none", text)
    whole = "\n\n".join(
        ["The books drafted aboard, each with its drafter's mark.", *(s.text for s in sections)]
    )
    return Topic(
        "books",
        "the books drafted",
        f"the books drafted: {len(sections)}, each by its title",
        whole,
        tuple(sections),
        whole_words="every book",
    )


def _topic(world: World, key: str) -> Topic | str:
    """The topic a call names, or the refusal in words."""
    if key.startswith("primer"):
        which = key.removeprefix("primer").strip()
        if which in ("", "readme", "contents", "introduction"):
            return _primer_topic()
        n = _chapter_of(which)
        return _chapter_topic(n) if n is not None else _no_chapter(which)
    if key in CATALOGUE_NAMES:
        return _catalogue_topic()
    if key in GRAMMAR_NAMES:
        return _grammar_topic()
    if key in ("the ship", "ship", "names", "parts"):
        return _ship_topic(world)
    if key in ("papers", "the papers", "the ships papers", "the ship's papers", "ships papers"):
        return _papers_topic(world)
    if key in ("books", "the books", "books drafted", "the books drafted"):
        return _books_topic(world)
    if key in ("standing orders", "the book", "book", "the standing orders"):
        text = "\n".join(world.standing.book.lines())
        return Topic("standing orders", "the standing orders", text, text)
    if key in ("tools", "the tools"):
        text = "\n".join(tool_lines())
        return Topic("tools", "the tools", text, text)
    if key in ("the world", "world", "how the world behaves"):
        return _world_topic()
    n = _chapter_of(key, loose=False)  # a chapter's name alone
    if n is not None:
        return _chapter_topic(n)
    return f"The library has no topic '{key}'; library(topic='contents') lists what it holds."


def _every_topic(world: World) -> list[Topic]:
    out: list[Topic] = [
        *_primer_all(),
        _catalogue_topic(),
        _grammar_topic(),
        _ship_topic(world),
        _papers_topic(world),
    ]
    drafted = _books_topic(world)
    if drafted.sections:
        out.append(drafted)
    for key in ("standing orders", "tools", "the world"):
        top = _topic(world, key)
        assert isinstance(top, Topic)
        out.append(top)
    return out


def _listing(top: Topic) -> str:
    """A topic's sections with what each costs, and how to ask for one."""
    whole = f"{top.whole_words[:1].upper()}{top.whole_words[1:]}"
    out = [f"{top.title}. {whole}, {size_words(tokens(top.whole))} (section='all')."]
    out.append("Its sections, with what each costs:")
    for sec in top.sections:
        out.append(f"{'  ' * sec.level}{sec.label()}, {size_words(tokens(sec.text))}")
    out.extend(top.extra)
    out.append(
        f"One section: library(topic='{top.key}', section='<a word of its heading, or its "
        "number>'); the whole: section='all'; a search: find='<words>'."
    )
    return "\n".join(out)


def _match(sections: tuple[Section, ...], q: str) -> list[Section]:
    """The sections `q` names: by number ("4", "4.2"); else by heading, exactly, or by
    words each beginning a word of the heading, case-insensitively ("reef" for
    "Reefing"). A section and its own subsections found together are the section."""
    raw = q.strip().rstrip(".")
    if re.fullmatch(r"\d+(\.\d+)?", raw):
        return [s for s in sections if s.number == raw]
    qn = _norm(q)
    if not qn:
        return []
    exact = [s for s in sections if _norm(s.heading) == qn]
    if exact:
        return exact[:1]
    words = qn.split()
    found = [
        s
        for s in sections
        if all(any(h.startswith(w) for h in _norm(s.heading).split()) for w in words)
    ]
    tops = [s for s in found if s.level == 1]
    if len(found) > 1 and len(tops) == 1 and tops[0].number:
        head = tops[0]
        if all(s is head or s.number.startswith(head.number + ".") for s in found):
            return [head]
    return found


def _section_page(top: Topic, q: str) -> Page:
    if q.lower() in ALL_WORDS:
        size = size_words(tokens(top.whole))
        return Page(
            f"{top.title}, {top.whole_words}: {size}.\n\n{top.whole}",
            f"{top.name}, {top.whole_words}",
            _reopen(top.key, "all"),
        )
    found = _match(top.sections, q)
    if len(found) == 1:
        sec = found[0]
        again = q if "'" not in q else sec.number or sec.heading
        return Page(sec.text, f"{top.name}, {_lower_first(sec.heading)}", _reopen(top.key, again))
    if found:
        named = "; ".join(f"{s.label()} ({size_words(tokens(s.text))})" for s in found)
        text = (
            f"'{q}' names {len(found)} sections of {top.name}: {named}. Say which, by more "
            "of its heading or by its number."
        )
    else:
        named = "; ".join(s.heading if s.line else s.label() for s in top.sections)
        text = (
            f"{top.name} has no section '{q}'. Its sections: {named}. section='all' serves "
            "the whole."
        )
    return Page(text, f"{top.name}, '{q}'", _reopen(top.key))


def _find(topics: list[Topic], q: str, where: str, key: str) -> Page:
    """The paragraphs of `topics` in which the words `q` stand (each word of `q` at the
    start of a word, in order, case-insensitively; a hyphen as a space), each with its
    place; the first `FIND_LIMIT` whole and the places of the rest."""
    if key == "primer":
        topics = _primer_all()
    qn = _norm(q)
    hits: list[tuple[str, str]] = []
    for top in topics:
        secs = top.sections or (Section("", "", top.whole, top.whole, by_line=True),)
        for sec in secs:
            place = f"{top.name}, {_lower_first(sec.heading)}" if sec.heading else top.name
            paras = (
                [ln for ln in sec.own.splitlines() if ln.strip()]
                if sec.by_line
                else (_paragraphs(sec.own))
            )
            for p in paras:
                if qn and f" {qn}" in f" {_norm(p)}":
                    hits.append((place, p))
    title = f"{where}, find '{q}'"
    again = _reopen(key, find=q)
    if not hits:
        return Page(
            f"Nothing in {where} matches '{q}'. Fewer words, or another form of them, may "
            "find it; library(topic='contents') lists what the library holds.",
            title,
            again,
        )
    shown, rest = hits[:FIND_LIMIT], hits[FIND_LIMIT:]
    n = len(hits)
    head = f"'{q}' in {where}: {n} {'paragraph matches' if n == 1 else 'paragraphs match'}"
    head += f"; the first {FIND_LIMIT} here." if rest else "."
    out = [head, *(f"[{place}]\n{p}" for place, p in shown)]
    if rest:
        counts: dict[str, int] = {}
        for place, _ in rest:
            counts[place] = counts.get(place, 0) + 1
        out.append(
            f"And {len(rest)} more, not shown: "
            + "; ".join(f"{place} ({c})" for place, c in counts.items())
            + ". Read a section whole, or look for more exact words."
        )
    return Page("\n\n".join(out), title, again)


def _contents(world: World, senses: Any = None) -> str:
    intro = size_words(tokens(_primer_topic().whole))
    lines = [
        "The library holds these topics, always there to read. Each size is what reading "
        f"it costs, measured at about {CHARS_PER_TOKEN} characters a token.",
        f"  primer: the Sailing Master's Primer; its introduction {intro}. Its chapters, "
        "each whole:",
    ]
    for n, name in _primer_chapters():
        ch = _chapter_topic(n)
        k = sum(1 for s in ch.sections if s.number and "." not in s.number)
        lines.append(f"    primer {n}: {name}, {size_words(tokens(ch.whole))} in {k} sections")
    cat = _catalogue_topic()
    sizes = [tokens(s.text) for s in cat.sections]
    lines.append(
        f"  catalogue: the catalogue of evolutions the ship can perform: {len(sizes)} "
        f"evolutions; the list {size_words(tokens(_listing(cat)))}, each evolution "
        f"{size_words(min(sizes)).removesuffix(' tokens')} to "
        f"{size_words(max(sizes)).removeprefix('about ')}"
    )
    gram = _grammar_topic()
    lines.append(
        f"  {GRAMMAR_PARTS_WORDS.replace('the grammar: ', 'grammar: ')}: "
        f"{size_words(tokens(gram.whole))} whole, in "
        f"{sum(1 for s in gram.sections if s.level == 1)} parts"
    )
    ship = _ship_topic(world)
    parts = sum(1 for s in ship.sections if s.level == 1)
    lines.append(
        "  the ship: this ship's parts by their names, by mast, with her groups and aliases: "
        f"{size_words(tokens(ship.whole))} whole" + (f", in {parts} parts" if parts else "")
    )
    papers = _papers_topic(world)
    handles = "; ".join(s.heading for s in papers.sections)
    lines.append(
        f"  papers: the ship's papers, {len(papers.sections)} aboard, each by handle and as "
        f"current as its last entry ({handles}): {size_words(tokens(papers.whole))} whole"
        if papers.sections
        else f"  papers: the ship's papers: none aboard ({size_words(tokens(papers.whole))})"
    )
    drafted = _books_topic(world)
    if drafted.sections:
        # package 53: the books drafted aboard, listed once there is one
        lines.append(
            f"  books: the books drafted aboard, {len(drafted.sections)}, each by its title "
            f"({'; '.join(s.heading for s in drafted.sections)}): "
            f"{size_words(tokens(drafted.whole))} whole"
        )
    book = "\n".join(world.standing.book.lines())
    lines.append(
        f"  standing orders: the book of standing orders as it stands, {size_words(tokens(book))}"
    )
    lines.append(
        "  tools: the tools you have and what each takes, "
        f"{size_words(tokens(chr(10).join(tool_lines())))}"
    )
    world_page = _world_topic()
    lines.append(
        "  the world: how the world behaves (the weather systems, ships put on the sea, what "
        f"each world order logs, the doubt's figures), {size_words(tokens(world_page.whole))}"
    )
    lines.append(
        "A topic with sections lists them with their sizes (library(topic='primer 3')); "
        "section='reefing' serves one, by a word of its heading or its number, and "
        "section='all' the whole. find='goose-wing' returns the paragraphs that match, each "
        "with where it is, in a topic or, with no topic, in the whole library."
    )
    if senses is not None and not senses.everything:
        # the place's knowledge (package 65, step 5): the ship's own are read where they are
        # kept; the reference is his own, from anywhere
        from freesail.world import knowledge as K

        here, away = _papers_split(world, papers, senses) if papers.sections else ([], [])
        kept = (
            "The primer, the catalogue, the grammar, the ship's names, the tools and the world "
            "are yours from anywhere; the ship's own are read where they are kept. "
            f"{senses.words()[:1].upper()}{senses.words()[1:]}, the papers to be had are "
            f"{', '.join(s.heading for s in here) if here else 'none'}"
        )
        if away:
            kept += f"; elsewhere {'; '.join(away)}"
        kept += ". The book of standing orders" + (
            " and the books drafted are" if drafted.sections else " is"
        )
        kept += (
            " here."
            if K.thing_here("standing orders", senses)
            else " on the quarterdeck and in the cabin."
        )
        lines.append(kept)
    return "\n".join(lines)


STARTER_ORDERS = ROOT / "data" / "standing_orders" / "starter.orders"


def standing_dialect_lines(vocab: Any = None) -> list[str]:
    """The standing dialect in full, for the library's grammar page (package 28c: the
    watcher of playtest 3 "had to guess the standing-order syntax from one grammar
    line"): the sentence, the triggers with every event and interval the registry
    knows, the readings a condition may name and how each is compared, the durations,
    the starter routines as examples (read from the file, so they stay the file's), and
    the book's verbs with their synonyms."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.standing.book import read_orders_file

    vocab = vocab or load_vocabulary()
    events = ", ".join(w for w, s in R.EVENTS.items() if not s.absent)
    # the events the world has not got yet (an absent event, as a reading may be absent),
    # quoted so that a reader finds the words, with the sentence the book says for each
    later = ", ".join(f"'{w}' ({s.absent})" for w, s in R.EVENTS.items() if s.absent)
    readings = []
    questions = []
    for row in R.REGISTRY:
        if row.is_absent:
            continue
        words = " or ".join(f"'{w}'" for w in row.words)
        if row.kind == "query":
            questions.append(f"'{row.words[0]}'")
            continue
        readings.append(f"    {words}: {R.KINDS[row.kind]}")
    readings.append(
        "    Read and never compared, being questions answered in words: "
        + ", ".join(questions)
        + "."
    )
    absent = ", ".join(f"'{row.words[0]}'" for row in R.REGISTRY if row.is_absent)
    out = [
        "The standing dialect: standing orders, which the captain gives like any order and "
        "the ship keeps by herself. One line:",
        '  standing order "<name>" [by the <officer>]: <trigger> [, if <condition>] then '
        "<order> [; <order> ...]",
        "The name is in quotes. The orders after 'then' are ordinary orders of the language "
        "above, separated by semicolons, and are checked when the standing order is given. "
        "Among them 'tell the watcher <words>' and 'ask the watcher <question>' say a word "
        "or put a question to a station aboard, as the captain's own would, and the log names "
        "the standing order: \"By standing order 'sea': the captain to the watcher: the sea is "
        "getting up\". 'by the <officer>' is for an officer's order; the captain's is the "
        "default, and the senior's stands when two conflict on the same part.",
        "Triggers:",
        "  when <condition> [for <duration>]: fires once when the condition comes to hold "
        "(for that long, if a duration is given), and not again until it has been false "
        "for five minutes and the work it started is done",
        f"  at <event>: once each time the event happens. The events: {events}"
        + (f"; later, when the world has them: {later}" if later else "")
        + ". The weather's that are its readings' changes are "
        "measured from when the order stands, and afresh after each firing: 'a wind shift' "
        "is the mean wind a point or more from where it stood; 'the glass falling fast' its "
        "tendency coming to falling fast, and 'the glass turning' the last hour's change "
        "going against the three hours' ('when the glass is turning'), each once until it "
        "has been an hour without; 'the sea getting up' its "
        "words changing upward ('when the sea gets up'); 'a change in the sky' is the sky's "
        "or the weather's line in the log",
        "  every <interval>: on the interval, never queuing more than one: a glass, a bell, "
        "half an hour, an hour, a watch, or a number of minutes ('every 10 minutes')",
        "Conditions: a reading and a comparison, joined by 'and' (no 'or'): 'the true wind "
        "exceeds 30 knots and the fore royal is set'. The one 'or' is a wind's two ways of "
        "turning, 'the true wind veers 1 point or backs 1 point' (or 'shifts 1 point'), "
        "measured from the wind when the order stands and afresh after each firing. The "
        "readings, and how each is compared:",
        *readings,
        "    'the <sail>' is any sail by the ship's own name ('the fore royal is shaking'); "
        "'the <part>' any spar or line ('the fore royal yard is straining')",
        *(
            [f"  Not yet in the ship, named so a condition can be refused in words: {absent}."]
            if absent
            else []
        ),
        "Durations, after 'for': a number of minutes or seconds ('for 2 minutes', 'for "
        "30 seconds', 'for five minutes'), a glass, a bell, half an hour, an hour, a watch.",
        "Examples, the starter routines (data/standing_orders/starter.orders):",
    ]
    for line in read_orders_file(STARTER_ORDERS):
        out.append(f"  {line}")
    book = []
    for name, spec in vocab.verbs.items():
        if spec.object != "standing" or name == "standing order":
            continue
        syn = f" (also: {', '.join(spec.synonyms)})" if spec.synonyms else ""
        takes = "" if name in ("standing orders", "belay all standing orders") else ' "<name>"'
        book.append(f"  {name}{takes}{syn}")
    out += [
        "The book's orders:",
        *book,
        "  read the standing orders from <file>: at the console or the browser game, loads a "
        "file of standing orders one a line (the game's driver reads the disk, so it is "
        "not an order the ship hears)",
        "Belaying an order keeps it in the book, idle, until 'resume standing order'; "
        "striking it takes it out of the book, and its name may be given again.",
    ]
    return out
