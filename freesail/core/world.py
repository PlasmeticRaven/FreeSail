"""The World: owns the clock, the wind, the weather, the ship, the log and the order journal.

A World knows nothing about who is driving it. It offers exactly:
load (construct), `submit` an order, `tick` once, read `log`, query `state`,
and `save`. Determinism: same seed, same scenario, same ship, same
(tick, order) journal, same log digest.
"""

from __future__ import annotations

import math
import sys
import threading
import weakref
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import MISSING, asdict, dataclass, field, fields, replace
from datetime import datetime, timedelta
from typing import Any

from freesail import units
from freesail.core import acts
from freesail.core import fault as fault_mod
from freesail.core.clock import TICK_SECONDS as TICK_S
from freesail.core.clock import Clock
from freesail.core.events import PLAYER_SUFFIX, Event, Log, Severity, station_actor
from freesail.core.rng import Rng
from freesail.core.sun import DAY, DEFAULT_LATITUDE_DEG, Sun, served_moment
from freesail.physics import her_wake
from freesail.physics.wind import AIR_MASSES, Wind, WindParams, WindRecord
from freesail.ship.stub import NoReadingOfTheWind, OrderError, PointShip
from freesail.world.geo import Position
from freesail.world.reckoning import NAVIGATION_KINDS

ENGINE_VERSION = "0.0.1"
SAVE_FORMAT = 1
# The save's word that the followed hull's far body is kept at her truth (package 60): a save
# from before has no `followed_body`, and the format does not move for it.
FOLLOWED_BODY = "at her truth"

# The build's stamp (package 37d; the review of gate 5c's playtests, section 9 under
# "Replay"): a save and its checkpoint say which build wrote them. `BUILD_NAME` is set by
# hand at each gate (the repository's: m5c-c, from the fold-in of the owner's local
# packages 37b to 37g). The fingerprint of the rules is computed once a process,
# at the first World made (`rules_fingerprint`), from the game's own code and the data a
# replay reads: every `freesail/**/*.py` and every file under `data/` but the chart's
# tiles (`data/charts/tiles/`) and its heights' tiles (`data/charts/heights/**/*.npz`,
# package 147: binary and large, and the manifest that lists each with its bytes and its
# SHA-256 is in, so a tile changed moves the stamp by its line there), in the order of
# their paths written with forward slashes from the folder that holds
# `freesail/` and `data/`; for each the path, a zero byte, the file's bytes with every
# CR LF made LF (so that a Windows checkout and a Linux one agree), a zero byte; the
# first sixteen hex digits of the SHA-256 of the whole. `ENGINE_VERSION` and
# `SAVE_FORMAT` do not move for it, and a save without a stamp is read as "unstamped,
# before 37d" (`UNSTAMPED_WORDS`). A replay is promised only on the build that wrote the
# save (`core.replay.load`): the same fingerprint.
BUILD_NAME = "m8a"
BUILD_RULES_DIGITS = 16
UNSTAMPED_WORDS = "unstamped, before 37d"

_BUILD_RULES: str | None = None


def fingerprint_of(root: Any) -> str:
    """The fingerprint of the rules under a folder that holds `freesail/` and `data/`,
    by the set and the order written above."""
    import hashlib
    from pathlib import Path

    root = Path(root)
    code = root / "freesail"
    data = root / "data"
    tiles = data / "charts" / "tiles"
    heights = data / "charts" / "heights"
    files = [p for p in code.rglob("*.py") if "__pycache__" not in p.parts]
    if data.is_dir():
        files += [
            p
            for p in data.rglob("*")
            if p.is_file()
            and tiles not in p.parents
            and not (heights in p.parents and p.suffix == ".npz")
        ]
    h = hashlib.sha256()
    for name, path in sorted((p.relative_to(root).as_posix(), p) for p in files):
        h.update(name.encode("utf-8") + b"\0")
        h.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:BUILD_RULES_DIGITS]


def rules_fingerprint() -> str:
    """The fingerprint of the rules this process runs by, computed once (some thirty
    milliseconds for two hundred files and four megabytes) and kept."""
    global _BUILD_RULES
    if _BUILD_RULES is None:
        from pathlib import Path

        _BUILD_RULES = fingerprint_of(Path(__file__).resolve().parents[2])
    return _BUILD_RULES


def build_stamp() -> dict[str, str]:
    """This build's stamp as a save and a checkpoint carry it: {"name", "rules"}."""
    return {"name": BUILD_NAME, "rules": rules_fingerprint()}


def log_end_of(log: Any) -> dict[str, Any]:
    """A log's count of lines and its digest, as a save keeps them at its tick (package
    138), for the load to check its replay by."""
    return {"lines": len(log), "digest": log.digest()}


LOG_MARK_EVERY = 10  # lines between two marks of a save's log (package 138, its second pass)
# ticks between two of its marks by the clock (package 138, its third pass): ten minutes of
# the game, so that a load to a tick checks its log on to a mark at most this far past it
LOG_TICK_EVERY = 600


def _other_hulls(world: Any) -> list[tuple[str, Any]]:
    """The hulls a save writes blocks for, by id: each but the game's first, and none that was
    made within a second that is out of the record (`core.fault`)."""
    own, fault = world.__dict__.get("_own"), getattr(world, "fault", None)
    return [
        (str(hid), hull)
        for hid, hull in list((world.__dict__.get("hulls") or {}).items())
        if hull is not own and (fault is None or hid in fault.hulls)
    ]


def _hull_ship_name(hull: Any) -> str:
    """A hull's ship's name as a save keeps it beside her block, or "" (package 138)."""
    return str(getattr(getattr(hull, "ship", None), "name", "") or "")


def log_checks(log: Any, end: int, whole: bool = True) -> dict[str, Any]:
    """What a save keeps of a log for a load to check its replay by (package 138), in one
    reading of it: `log_end`, its count of lines and its digest at the save's tick (the
    running digest's, as `Log.digest` gives it); `log_marks`, at every `LOG_MARK_EVERY`
    lines the count, the tick of the last of them and the first sixteen figures of the
    digest of the log to there; and `log_ticks`, at every `LOG_TICK_EVERY` ticks of the
    clock before `end` (its log at the end is checked there), the tick, the count of the
    lines of that tick and before, and the digest of them (its third pass: a quiet game
    writes no line for hours, and a load to a tick between two of its line marks is checked
    on to one of these).

    The digest is of each event's whole record (`Event.to_dict`), its data with it, and not
    of the line the player reads: a replay can part by these marks before any line the player
    sees differs, and a long day's last figures, which can differ from one system to another
    (carried faults 74 and 77), part it by them too (package 138, its third pass: the loader
    says so as a parting, with the system the save was made on where it is another).

    Where the save is made in the middle of the World's second (not `whole`), the log may have
    more lines of it to come, which a replay writes: it is held to the lines it has, by a mark at
    the last of them, and has no `log_end`."""
    import hashlib
    import json

    from freesail.core.events import _canonical, _json_default

    h = hashlib.sha256()
    marks: list[list[Any]] = []
    ticks: list[list[Any]] = []
    n = 0
    due = LOG_TICK_EVERY  # the next tick of the clock to mark
    for e in log:
        while int(e.tick) > due and due < end:
            ticks.append([due, n, h.hexdigest()[:16]])
            due += LOG_TICK_EVERY
        n += 1
        h.update(
            json.dumps(_canonical(e.to_dict()), sort_keys=True, default=_json_default).encode()
        )
        h.update(b"\n")
        if n % LOG_MARK_EVERY == 0:
            marks.append([n, int(e.tick), h.hexdigest()[:16]])
    while due < end:
        ticks.append([due, n, h.hexdigest()[:16]])
        due += LOG_TICK_EVERY
    if not whole:
        if n % LOG_MARK_EVERY:
            marks.append([n, int(e.tick), h.hexdigest()[:16]])
        return {"log_marks": marks, "log_ticks": ticks}
    return {
        "log_end": {"lines": n, "digest": h.hexdigest()},
        "log_marks": marks,
        "log_ticks": ticks,
    }


def system_stamp() -> dict[str, str]:
    """The system a game was played on, as a save keeps it (package 138): the kind of
    system and Python's minor version, and nothing that names a person or a machine."""
    import platform
    import sys

    return {"kind": platform.system(), "python": f"{sys.version_info[0]}.{sys.version_info[1]}"}


def build_words(stamp: Any) -> str:
    """A stamp in words, for the doors that load a save: 'm5c-c/37d, rules
    0123456789abcdef', or 'unstamped, before 37d' for a save that carries none."""
    if not isinstance(stamp, dict) or not stamp.get("rules"):
        return UNSTAMPED_WORDS
    return f"{stamp.get('name') or 'unnamed'}, rules {stamp['rules']}"


@dataclass
class Scenario:
    """Starting conditions. Small on purpose; geography arrives in M5."""

    name: str = "Open water"
    start_time: datetime = datetime(1805, 6, 1, 4, 0, 0)
    wind_from_deg: float = 225.0
    wind_speed_kn: float = 15.0
    gustiness: float = 0.3
    variability: float = 0.3
    ship_x: float = 0.0
    ship_y: float = 0.0
    ship_heading_deg: float = 0.0
    ship_speed_kn: float = 0.0
    # her name where the scenario gives one other than her file's (package 74, step 6: a
    # new command's scenario names the ship the service gave him); None keeps the file's
    ship_name: str | None = None
    # The sun's latitude (spec M4 §5): 50 N, the Channel. Saved and restored with the rest;
    # a save from before the sun loads with the default.
    latitude_deg: float = DEFAULT_LATITUDE_DEG
    # The geographic frame (spec M5 §9, package 32; `freesail.world.geo`): where the ship
    # starts, as {"lat_deg", "lon_deg"}, in place of the bare latitude the sun used. With a
    # position the World keeps her latitude and longitude, advanced at the end of each tick
    # from the tick's run in metres, and the sun reads the ship's latitude; `latitude_deg`
    # is set from it at load. None: the endless plane of the earlier milestones, `ship_x`
    # and `ship_y` metres from the start, every constant as it was. A save from before the
    # frame loads with None.
    position: dict[str, float] | None = None
    # The chart region (spec M5 §10; `freesail.world.chart`): a region of data/charts/ by
    # its name in the manifest, loaded when the scenario names one and the position lies
    # in it; the depth, the coast, the features in sight and the grounding check read it.
    # None: no chart, and the queries read None ("no chart of these waters").
    region: str | None = None
    # The chart (spec M6 §26; package 38): a chart of the manifest's `charts:` by its name
    # (`atlantic-east`: the regions it holds and the corridor under them), loaded in place
    # of `region` when both are given; `region` is kept as the name of a chart of that one
    # region, so that every scenario and save before this field works unchanged. A save
    # from before loads with None.
    chart: str | None = None
    # Whether the world follows the historical course (decision 69; the lead's ruling of
    # 2026-11-13, "the calendar and the world"): False, the dated record seeds the world on
    # the first day (a port's holder and its dated keys as they stood) and the world is then
    # its own; True, each dated row of a port, and a regime's dated blockade, is an event of
    # the day it begins or ends, applied that day and not on every day, so that what play
    # changed lasts until the record's next event. A save from before loads with False.
    follows_history: bool = False
    # The weather script (spec M4 §19, `freesail.world.weather_script`): waypoints as plain
    # dictionaries ({"at": ISO time, "from_deg": degrees, "knots": knots}), saved with the
    # scenario and so followed again by a replay. Empty: the fixed wind above. With a
    # script, the wind at the start is the script's and `wind_from_deg` and
    # `wind_speed_kn` are not read. A save from before the script loads with none.
    weather: list[dict[str, Any]] = field(default_factory=list)
    # The weather systems (spec M5 §2, `freesail.world.weather`, package 30): scripted
    # systems as plain dictionaries ({"name", "kind", "radius_km", "fronts", "track":
    # [{"at", "x_km", "y_km", "hpa"}, ...]}), followed exactly and saved with the scenario;
    # `climatology` seeds systems from the month's table instead when none is scripted.
    # With systems and no `weather` script the systems' surface wind at the ship is the
    # base wind; with both, the pinned script wins and the systems give only the sky and
    # the glass. Neither: no sky, no glass, the wind as it was.
    systems: list[dict[str, Any]] = field(default_factory=list)
    climatology: bool = False
    # The background under scripted systems: {"hpa": the mean pressure, "gradient_hpa_per_100km",
    # "high_toward_deg"}; empty means 1015 hPa and no gradient (`weather.BACKGROUND_HPA`).
    background: dict[str, Any] = field(default_factory=dict)
    # Whether the ship carries a glass (spec M5 §5; W §1.7: the captain's own in 1805, rare
    # in a small vessel); the scenario says, and without one the glass and its tendency
    # are not to be had.
    glass: bool = False
    # The air mass under a fixed or a pinned wind (spec M5 §3 as revised by package 31b, the
    # owner's ruling at gate 5a): "warm", "neutral" or "unstable", for the gust factor, the
    # squalls and the wander (`physics.wind`). A pinned script's waypoint may say its own
    # (`air_mass` beside its wind), which holds from that waypoint on; when the systems
    # drive the wind their sector says. A save from before loads with neutral.
    air_mass: str = "neutral"
    # The sea and the ship's motion (spec M5 §4, package 31; `freesail.world.sea`,
    # `physics.motion`): kept when the wind has a cause (the systems drive it and no
    # `weather` script pins it), as the sky is, or when the scenario says `sea: true`
    # under a fixed or a pinned wind; `false` keeps none. None: the rule above. A fixed or
    # a pinned wind alone keeps no sea, which is how every truth before this one is
    # measured, so none of them moves. A save from before the sea loads with None.
    sea: bool | None = None
    # The instrument the master takes the noon sight with (spec M5 §14, package 33a;
    # `freesail.world.sights`): "sextant" (the frigate's scenario) or "octant" (the
    # everyday instrument, and the schooner's). A save from before loads with the octant.
    instrument: str = "octant"
    # The set the world has and the master does not know of (spec M5 §13, package 33a): the
    # scenario's stated current as {"knots", "toward_deg"}, moving the truth's position
    # each tick and nothing of the ship's own motion; none by default, until package 34's
    # tide gives the world its streams.
    current: dict[str, float] | None = None
    # The sky pinned (package 33a, for the passage in thick weather, spec M5 §20): {"sky",
    # "weather", "visibility"} in the readings' words, laid over the systems' conditions
    # at the ship every minute; None: the systems' own. Needs weather systems to lay over.
    sky: dict[str, str] | None = None
    # The chronometer (package 33b; spec M5 §14; `freesail.world.sights.Chronometer`): the
    # captain's own, as {"maker", "rated": ISO date, "rate_s_per_day", "drift": "seeded"
    # or seconds a day, "forgotten": [ISO dates]}; None (the default, and every save from
    # before) is a ship without one, whose longitude is by account and by lunar.
    chronometer: dict[str, Any] | None = None
    # The captain's epitome (package 34; spec M5 §16; `freesail.world.tide.Epitome`): the
    # table of high water at full and change his tide is worked from, "norie" (the hours
    # and minutes of the period's tables, a ship of war's) or "moore" (Moore 1799's points
    # of the moon's bearing, the poorer table); None chooses by the ship (a ship of war
    # carries Norie's, the rest Moore's). The world's tide is not a scenario's choice.
    epitome: str | None = None
    # Package 35 (spec M5 §22 to §24, §27): the ship's nation (None: by the names list her
    # company is drawn from, `freesail.world.nations`); her people beyond the muster's
    # ([{"role", "name", "skill", "place"}]); her papers ({"price_lists": [port ids]} she
    # starts with); her cargo and purse ({"purse_pounds", "goods": {good: tons}}); and
    # the ports' state (a list of port ids, or {id: {"closed_to": [...], "letters":
    # [...], "news": [...]}}; None: every port file when the world has a chart). A save
    # from before loads with the defaults.
    nation: str | None = None
    people: list[dict[str, Any]] = field(default_factory=list)
    papers: dict[str, Any] = field(default_factory=dict)
    cargo: dict[str, Any] = field(default_factory=dict)
    ports: Any = None
    # Package 36 (spec M5 §25 to §27): the other sail on the sea at the start, each
    # {"id", "description", "name", "nation", "position", "goal", "colours"}
    # (`freesail.world.ships.vessel_from_spec`), and the world orders by time, each
    # {"at": ISO time, "order": the words} (`freesail.world.orders`), applied by the World
    # at their ticks and journaled at the driver's mark; a replay from the saved scenario
    # applies them again (truth 72). A save from before loads with none.
    ships: list[dict[str, Any]] = field(default_factory=list)
    world_orders: list[dict[str, Any]] = field(default_factory=list)
    # Package 40 (spec M6 §4): the captain's intent in words (`intent: trade tin from
    # Falmouth to Brest`), by which the rules-based captain sails her when no model holds
    # his station; "" for a scenario sailed by its book or by the player alone. `books`
    # names the scenario's standing-orders files, for `the captain` reading, so that a
    # save says by what she was sailed. A save from before loads with neither.
    intent: str = ""
    books: list[str] = field(default_factory=list)
    # Package 43 (spec M6 §23): the owner's grant to the director, {"models": [the exact
    # names], "seats": how many at once, "seats_in_voyage": how many in all}; empty where
    # the owner gave none, and the seat hook refuses. A save from before loads with none.
    # Package 50 (spec M7b §4): `brief` beside them, the player's brief for the director
    # (a starter's name, a file, or the mapping itself), which binds the director's station
    # on the World when the game is made (`freesail.agents.director`).
    director: dict[str, Any] = field(default_factory=dict)
    # Package 43b (spec M6 §19): the world's business, `business:` in the scenario file
    # (on, off, or a density; `freesail.world.business`); None, off, for every scenario that
    # says nothing, the recorded passages among them. Left out of the dict when off, so that
    # a save of a game without it reads as it did.
    business: Any = None
    # The lead, 2026-10-17 (the owner's pace figures, TuningNotes): the crewed promotion's
    # budget, `crewed: {cap: N, range_nm: X}` in the scenario file, None for the build
    # machine's defaults (`freesail.world.crews`); the drivers' flags override it. Left out
    # of the dict when None.
    crewed: dict[str, Any] | None = None
    # Package 53b (spec M7b §17a): the things aboard or ashore at the start, each the words
    # an `aboard:` order makes one from ("a sealed packet, in the captain's keeping, from the
    # Custom House") or {name, where, description}; made with the people
    # (`People._scenario_things`). Left out of the dict when there are none, so that a save
    # of a game without them reads as it did.
    things: list[Any] = field(default_factory=list)
    # The fit of guns the ship carries (spec M7 §7; package 70): a name of her file's
    # `armament.fits`, or None for the file's default. Left out of the dict when None, so
    # that a save from before reads as it did.
    fit: str | None = None
    # The squadrons and the convoys (spec M7 §21; package 72): `squadrons:` in the scenario
    # file, each {id, name, kind, commander, members, goal, formation, interval_cables,
    # columns, rendezvous, book} (`freesail.world.squadrons.Squadron.from_spec`). Left out
    # of the dict when there are none, so that a save of a game without them reads as it did.
    squadrons: list[dict[str, Any]] = field(default_factory=list)
    # The weather's seasonal bound (R-39; package 72): `weather: {bound: seasonal}` in the
    # scenario file turns the summed field's soft clamp on; off when not said, so that no
    # recorded passage moves until the owner has judged it. Left out of the dict when off.
    weather_bound: bool = False
    # Package 82 (item 1; the design's §3): a world with no ship of the player's (`ship:
    # none` or `director: observe` in the file). The World's own hull is then the
    # observer's, a hull of no ship (a point ship at the scenario's position, moved by
    # `look at`), with no hull followed until `follow "<ship>"` names one; the business and
    # the other ships run under their captains and the drivers open at the director's.
    # Left out of the dict when off, so that every save before it reads as it did.
    observed: bool = False
    # The place's knowledge (package 65; decision 59): "place", the rule (a sample carries
    # what the person's place allows, and the player reads by his place as a model does);
    # "all", the rule off for testing (everyone reads everything, as before the package). A
    # save from before loads with the rule on.
    knowledge: str = "place"
    # The scenario's own table of the wars and the letters of marque (package 75, the Prince
    # de Neufchatel's stage 0b; her design §11.2 and §12.1 item 2): `nations: {as_of, wars,
    # letters_of_marque, source}` in the file, read and validated by `world/scenarios.py`
    # (`_nations_block`), its days as ISO words and its nations by their ids; None for a
    # scenario that says nothing, every one shipped. Kept so that a save holds it, and READ BY
    # NOTHING YET: the World's replacement of the table's wars and letters with these, where
    # it loads the table (`World.__init__`, `load_nations`), comes with her scenario (B6's).
    # Left out of the dict and of the pickled state when None, so that every save and every
    # checkpoint before it reads as it did, byte for byte.
    nations: dict[str, Any] | None = None

    def __getstate__(self) -> dict[str, Any]:
        """The scenario's state for the checkpoint, its `nations` only where the file gives
        the block (package 75), so that a scenario without it is pickled as before."""
        state = dict(self.__dict__)
        if state.get("nations") is None:
            state.pop("nations", None)
        return state

    def to_dict(self) -> dict[str, Any]:
        # a Scenario unpickled from a checkpoint of an earlier build lacks the fields
        # added since (a default-factory field is no class attribute): each is given its
        # default here, so that the save and the words read as a new game's would
        for f in fields(self):
            if not hasattr(self, f.name):
                if f.default is not MISSING:
                    setattr(self, f.name, f.default)
                elif f.default_factory is not MISSING:
                    setattr(self, f.name, f.default_factory())
        d = asdict(self)
        d["start_time"] = self.start_time.isoformat()
        if d.get("business") in (None, "", "off", 0, 0.0, False):
            d.pop("business", None)
        if not d.get("crewed"):
            d.pop("crewed", None)
        if not d.get("squadrons"):
            d.pop("squadrons", None)
        if not d.get("weather_bound"):
            d.pop("weather_bound", None)
        if not d.get("things"):
            d.pop("things", None)
        if not d.get("fit"):
            d.pop("fit", None)
        if not d.get("follows_history"):
            d.pop("follows_history", None)
        if not d.get("observed"):
            d.pop("observed", None)
        if d.get("knowledge", "place") == "place":
            d.pop("knowledge", None)
        if d.get("nations") is None:
            d.pop("nations", None)
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Scenario:
        d = dict(d)
        d["start_time"] = datetime.fromisoformat(d["start_time"])
        return cls(**d)


JournalEntry = tuple[int, str, str]  # (tick, actor, order text)

# What came into the World from outside between ticks, in the order it came (package 29,
# spec M4 §21: "save at any tick ... replay reproduces the digest"): every order given by
# anyone but a standing order, whether the ship carried it out, refused it or answered it
# as a query, and every line a driver wrote into the log (a save, a file of standing
# orders read, the compression eased on an alarm). `journal` keeps the orders carried out,
# as it always has; `inputs` is what a replay gives again, so that a refusal, a query and a
# driver's line are in the replayed log where they were in the original. Entries are
# {"tick", "actor", "order"} or {"tick", "line": {severity, kind, text, actor, data}}.
InputEntry = dict[str, Any]

# The actor a standing order's firing carries (spec M4 §4); `freesail.standing.runtime`
# writes it and the World knows a firing by it.
STANDING_ACTOR_PREFIX = "standing order "
# The actor a rules-based captain's judgement carries (spec M6 §4; package 40;
# `freesail.world.captains.ACTOR_PREFIX`): a rule's order, like a firing's, not journaled.
CAPTAIN_RULE_PREFIX = "captain's rule "
RULE_ACTOR_PREFIXES = (STANDING_ACTOR_PREFIX, CAPTAIN_RULE_PREFIX)


def station_titles(game: Any) -> set[str]:
    """The stations of a game by their actors ("the officer of the watch"), kept on its
    World (`World.is_station`): every station its acts name, and every station a harness of
    it holds, added as each is met. A World of a checkpoint from before has none, and is
    given those its acts name."""
    known = game.__dict__.get("_station_titles")
    if known is None:
        known = {
            station_actor(str(a["station"]))
            for a in (getattr(game, "station_acts", None) or [])
            if a.get("station") and "note" not in a
        }
        game.__dict__["_station_titles"] = known
    return known


# The answers to an order that are the asker's alone and never a line of the log (package
# 40b): the master's slate, which an officer works his own reckoning from. `submit` hands
# such an answer back as an Event it does not record; a station reads it in its tool's
# result, and the console and the browser show it to the player who asked.
# A person's own needs (package 54: `eat`, `drink`, `sleep`, `how am I`) are answered to
# him the same way: the needs show only to the person stationed, never in the log.
# An order to a game whose clock is stopped by a fault is answered so too (`core.fault`).
UNLOGGED_KINDS = frozenset({"query.slate", "director.answer", "needs.answer", fault_mod.HELD_KIND})
# The keys of an order's result that the World reads and takes out before the line is written
# (package 100): the order's words as the log says them, and the lines after its own.
ORDER_AS_SAID = "order_as_said"
THEN_LINES = "then_lines"

# The observer's refusal (package 82, item 1): an order at the hull of no ship.
NO_SHIP_FOLLOWED = (
    "No ship followed: follow one ('follow \"Palinure\"') or give the world an order ('world: ...')"
)

# The motion's words must hold this long before the log says they changed (spec M5 §4;
# judgement: five minutes, so a roll hovering about "rolling" and "rolling easily" is
# not a line a minute).
MOTION_WORDS_HOLD_S = 300

# The log kinds an agent's harness writes (spec M4 §11, §12), listed in one place. Every
# one is written by `freesail.agents.harness` (or by a tool it runs) with the actor
# "the <station>", and the text of an answer opens with the station's mark, "[watcher]
# ...", inline in the log (owner's ruling). The free text of a reply was `agent.note`, the
# watcher's narration, until decision 60 (package 65, step 2): it is the person's own note
# in his journal and the director's log now, and no line of the play.
AGENT_LOG_KINDS: tuple[str, ...] = (
    "agent.stationed",  # an agent took a station; its policy in words
    "agent.hail",  # the lookout's words, a hail from the masthead (package 41), notable
    "agent.spoke",  # the player's `say` on the quarterdeck (an order, journaled; 41)
    "agent.said",  # an `answer` to an `ask`, notable
    "agent.asked",  # the captain's `ask the <station> ...` (an order, journaled)
    "agent.told",  # the captain's `tell the <station> ...` (an order, journaled), notable
    "agent.stand_down",  # the captain's `stand down the <station>` (an order, journaled)
    "agent.resume",  # the captain's `resume the <station>` (an order, journaled)
    "agent.refused",  # a tool call the station's authority does not allow
    "agent.stood_by",  # `stand_by(until=...)`: sampling suspended until the event or the bells
    "agent.resumed",  # sampling taken up again, after standing by or a pause
    "agent.nudged",  # the welfare detector fired once: the model told what was seen
    "agent.paused",  # the pattern went on: sampling paused, the human asked
    "agent.stopped",  # stood down: by the captain, or unattended past the bound
    "agent.opted_out",  # the token seen, or `opt_out` called
    # a station with authority (package 37, the officer of the watch)
    "agent.deck",  # the deck given, taken back, handed over; the captain's word for the watch
    "agent.handover",  # the handover note, said and journaled
)
# `show the <station>'s journal` is answered as `query.journal`, a query like `state`.

# The kinds of an order's own line that are notable rather than routine: the captain's word
# to a station (package 29, the owner's ruling: a `tell` is seen in the log at any speed),
# and work belayed at his word, with how it was left (package 29c).
NOTABLE_ORDER_KINDS = frozenset({"agent.told", "work.belayed", "agent.deck"})

# The recurring lines (package 58a; the cold review of 2026-10-22, R-31, E1-09, D7-12,
# LO2-09): a line of these kinds whose words have not changed since the last line of its
# kind is routine, not notable: it tells nobody anything new, and notable it woke every
# station standing by for a notable event and filled the director's lists (a standing
# order's trim waiting with "not hands enough" every glass, the lead's cast at anchor
# every ten minutes in the same water, the carpenter's report of the well pumped out each
# glass). The first of them, and any whose words changed, keeps its severity; an urgent
# line is never made routine; the events by kind (`a sounding`) still come.
RECURRING_KINDS = frozenset({"evolution.waiting", "sounding", "aboard.found", "well.sounded"})


# The key under which the ship holds the actor of the order being carried out (package
# 37g): there while `World.submit` runs the order's handler, and at no other time.
ORDER_ACTOR = "order_actor"
# The key under which an order kept among the inputs, or in a station's act, carries what
# was passed over when it was given (`world.ships.names_not_had`; carried fault 175).
NOT_HAD = "not_had"
ORDER_BY_STATION = "order_by_station"  # whether a station gives it (`orders.crew.whose_order`)
# ...and that it woke the man who gave it, asleep below (`world.needs`, `world.movement.check`)
FROM_HIS_COT = "from_his_cot"


class World:
    # The log's `wind.shift` line (package 37c, the owner's ruling of 2026-10-03, closing
    # the M5 spec's open item 11): the ten-minute mean wind, as the readings and the
    # `a wind shift` event read it, two points from where the log last put it, and held
    # there `WIND_SHIFT_HOLD_S`. The instant wind it read before chattered across the
    # threshold many times a minute in a light, shifting air (the Harpy off Penlee).
    WIND_SHIFT_LOG_THRESHOLD = 2 * units.POINT
    WIND_SHIFT_HOLD_S = 60
    # seconds the mean has stood past the threshold; a class default so that a checkpoint
    # saved before package 37c loads with it
    _wind_shift_held_s = 0
    # Package 37f (the review of gate 5c's playtests, 5.8 and 8.2 under "The log": 31 of
    # game 9's 50 wind-shift lines came with under four knots of wind, 18 of them at
    # anchor in a calm, "Wind veered to S, calm."; and the Speedwell logged 23 shifts in
    # three hours and a half of a gentle breeze among the Scilly Isles, the wind swinging
    # in a slack gradient). A wind with no direction has no shift to log:
    #   - Airs too light: no line while the ten-minute mean is under a light breeze, four
    #     knots, where Beaufort's scale and the log's own words (`units.
    #     describe_wind_strength`) pass from "light airs" to "a light breeze". "Light and
    #     variable airs." is said once when it has been so `WIND_SHIFT_HOLD_S`, and the
    #     next settled wind once, when it has stood a light breeze `WIND_SETTLE_S` (five
    #     minutes; judgement: a puff across a calm is not the wind come back).
    #   - An unsteady wind: one whose mean swings back and forth. A shift that would be
    #     the wind's second turn within `WIND_SWING_S` (an hour; judgement: it has
    #     veered, backed, and now veers again, or the other way about) is not logged as
    #     a shift: "The wind unsteady, backing and veering about NW" is said once, and
    #     nothing more until the mean has stood within the shift's own two points for
    #     `WIND_STEADY_S` (half an hour; judgement), when the settled wind is said once.
    #     A wind that backs before a front and veers at it has turned once, and is
    #     logged as it was.
    # The event `a wind shift` keeps the same floor (`api.readings`): it does not come
    # while `wind_settled` is false. Class defaults, for a checkpoint saved before the
    # package.
    # Package 58a (the cold review of 2026-10-22, R-31: in light airs "Light and variable
    # airs." and "The wind has settled at W" alternated every ten to forty minutes, each
    # notable, waking the stations and filling the director's lists): a hysteresis of a
    # point and two knots held ten minutes. The airs fall light when the mean has stood
    # under the floor `WIND_LIGHT_HOLD_S` (it was a minute); and they settle when the mean
    # has stood `WIND_SETTLE_BAND_KN` above the floor, its direction within a point of
    # where the settling began, `WIND_SETTLE_S` (it was five minutes at the floor itself,
    # whatever its direction did).
    WIND_SHIFT_FLOOR_KN = 4.0
    WIND_LIGHT_HOLD_S = 600
    WIND_SETTLE_BAND_KN = 2.0
    WIND_SETTLE_S = 600
    WIND_SWING_S = 3600
    WIND_STEADY_S = 1800
    # The wind-shift bookkeeping's state (`_wind_shift_held_s`, `wind_settled`, `_wind_*`),
    # the recurring kinds' last words (package 58a) and the dragging's lines (37f, 37k) are
    # the ship's and live on her Hull (`freesail.world.hulls.Hull`, package 84 step 1), with
    # their class defaults there for a checkpoint from before.
    # The builds this game has been played under, oldest first (package 37d): this build's
    # stamp at the start, and each later build's added when it takes the game up from a
    # checkpoint (`core.replay._rebind`); None stands for a build from before the stamp.
    # Saved as `"builds"` beside `"build"`, so that a game begun under one build, loaded
    # from its checkpoint and saved again by another is not taken for the second's own
    # and replayed without a word. None as the class default: a checkpoint from before
    # the stamp loads with it and is given [None, this build].
    played_under: list[Any] | None = None
    # Carried fault 252 (`core.left_out`): each ship a load went on without, as the save had her,
    # and each leaving no station of the game has. None in a game with none, and in every
    # checkpoint from before.
    left_out: list[dict[str, Any]] | None = None
    leavings_kept: list[dict[str, Any]] | None = None
    # ...and a record of each ship done with that something was done aboard of: her number, her
    # name, and the tick she went. Her stations' record is to be kept in it (carried fault 249).
    ships_gone: list[dict[str, Any]] | None = None
    # each time the player's body went into another ship, and the ship then followed where she is
    # not that one (`view`). It is no input, and is a save's one word for where he was and for
    # which ship an order that names none was given in (package 138, carried fault 329). None: a
    # game from a checkpoint of before it
    his_moves: list[dict[str, Any]] | None = None
    # The tick from which one who wakes by himself, or by his own order, wakes in his berth and
    # comes up by his own word (carried fault 314): nought, but in a game begun under a build
    # where every waking carried him up (`core.replay._waking_as_played`, `NeedsKeeper.wake`).
    wakes_below_from: int = 0
    # Carried fault 205 (`core.fault`): what stopped the clock, where a tick of this world
    # raised; None while every tick was whole. No save and no checkpoint holds one.
    fault: fault_mod.Fault | None = None
    # Package 60 (docs/design/Design-ShipBought.md §2): the id of the player's ship once he
    # has taken command of another than the game's first hull (`world.command.take_up`);
    # None, the first hull, until then and in every save and checkpoint from before.
    _players: str | None = None
    # Package 37n (the owner's note 5 of 2026-10-09): the player's pencil on the captain's
    # chart, the lines, rings and notes he lays down in the browser, kept with the game:
    # saved as `"chart_marks"` and taken up again by the door that draws the chart
    # (`freesail.ui.server`); a checkpoint carries them with the rest. Read by nothing in
    # the simulation, the reckoning, the standing orders or a station: not in the log, the
    # journal, the readings or the snapshot. A tuple as the class default, so that a
    # checkpoint from an earlier build loads with none.
    chart_marks: list[dict[str, Any]] | tuple[()] = ()
    # Package 42 (spec M6 §14; `core.acts`): what the stations put into the World, each at
    # its tick after its count of inputs, which a replay gives again whatever its sampling;
    # and the stations acting now. Class defaults, so that a checkpoint from before reads:
    # it journals no station's acts (a station of before has acts in no list).
    station_acts: list[dict[str, Any]] | None = None
    _acts_frames: list[Any] | None = None
    # Package 138: the count of the stations' replies and acts from outside the loop on
    # every hull (`harness.placed`), each transcript entry's place among them; and whether
    # every reply of the game was kept with its place from its start (a new game; one
    # replayed from a save that was), which its save says by `replies_placed`. Class
    # defaults: a checkpoint from before has neither, and a save of it says it.
    replies_seq: int = 0
    replies_placed: bool = False
    # Package 43 (spec M6 §23): the director's seats held on the other ships, by the
    # ship's id (`world.orders.director_seats`), how many were made in the voyage, and
    # the consent records' directory the seat hook reads (the drivers set it from
    # `--consent-records`; the repository's by default). Class defaults for a checkpoint
    # from before.
    director_seats: dict[str, dict[str, Any]] | None = None
    # package 43b: the world's business (`freesail.world.business.Business`), None when off
    business: Any = None
    # package 72: the squadrons and the convoys (`freesail.world.squadrons.Squadrons`); None
    # in a checkpoint from before
    squadrons: Any = None
    director_seats_made: int = 0
    # package 148 (carried fault 526): how many times a seat's session was started again by
    # the director's `seat again:`, so that each start has a number no session before it had
    # (`world.seats.again`); and the seats ended by their door's drop, the director's to seat
    # again, by the seat's key. Class defaults for a checkpoint from before.
    director_seats_again: int = 0
    director_seats_ended: dict[str, dict[str, Any]] | None = None
    consent_records_dir: Any = None
    # package 67: in a replay, the world orders' outcomes in play by (tick, order), which a
    # seat's consent is read from (`world.seats.hold`); None in play
    replayed_orders: dict[tuple[int, str], str] | None = None
    # carried faults 591 and 592: the same, each outcome of one order given more than once in
    # one second kept in its turn, with the words the play answered (`world.seats._played`)
    replayed_in_turn: dict[tuple[int, str], list[tuple[str, str]]] | None = None
    # carried fault 519: in a replay, the director's stand-downs that were held back in play
    # until the station had had its last word, by (tick, order): given again where the save's
    # own input gives them (`after_last_word`), not where the director said them; None in play
    replayed_after_last_word: set[tuple[int, str]] | None = None

    # -- the current hull (package 84, step 6) ---------------------------------------------
    #
    # `own` is the hull the World's per-ship names read now: the followed hull, unless a
    # block has made another current (`with world.as_hull(hull): ...`), which the tick does
    # for each hull in turn and a Hull's façade does for every call made through it. The
    # stack is per thread (a door's thread reads a hull while the driver ticks another).

    @property
    def own(self) -> Any:
        stack = _current_hulls(self)
        if stack:
            return stack[-1]
        # the followed hull by default (package 84, step 10: the drivers follow a hull), the
        # player's own hull until `follow` names another; before the hulls are made, hers
        d = self.__dict__
        hulls = d.get("hulls")
        if hulls:
            hull = hulls.get(d.get("followed"))
            if hull is not None:
                return hull
        return d["_own"]

    @own.setter
    def own(self, hull: Any) -> None:
        self.__dict__["_own"] = hull

    @contextmanager
    def as_hull(self, hull: Any) -> Iterator[Any]:
        """The block's per-ship names read `hull`'s fields."""
        stack = _current_hulls(self)
        stack.append(hull)
        try:
            yield hull
        finally:
            stack.pop()
            if not stack:
                # the stack dropped when its last block ends (package 84, step 11: the
                # thread-local kept an empty list for every World ever made)
                _CURRENT.stacks.pop(id(self), None)

    @property
    def is_followed(self) -> bool:
        """Whether the current hull is the followed hull (the player's own until `follow`
        names another; package 84, step 10): the shared parts of the tick (the clock, the
        world orders, the far bodies, the switch, the ports' jobs, the business) run for
        her alone, and the drivers read her."""
        d = self.__dict__
        hulls = d.get("hulls")
        followed = hulls.get(d.get("followed")) if hulls else None
        return self.own is (followed if followed is not None else d["_own"])

    @property
    def players(self) -> Any:
        """The player's ship, whichever hull is followed or current (package 84, step 10):
        the readers that mean the player's ship by name read her. Since package 60 (`docs/
        design/Design-ShipBought.md` §2) she is the hull `_players` names once he has taken
        command of another (`world.command.take_up`), and the game's first hull (`_own`,
        `hulls[PLAYER_ID]`) until then; the first hull keeps the sea, the seed, the
        scenario, the save's first block and the director's station whichever ship is his."""
        d = self.__dict__
        hid = d.get("_players")
        if hid:
            hull = (d.get("hulls") or {}).get(hid)
            if hull is not None:
                return hull
        return d["_own"]

    @property
    def first_hull(self) -> Any:
        """The game's first hull (package 60): the hull the scenario built, which keeps the
        sea (`sea_vessels`), the game's seed and scenario, the save's first block, the
        director's station and the id "the ship" for the whole game."""
        return self.__dict__["_own"]

    @property
    def game_scenario(self) -> Any:
        """The scenario the game was begun with: its pinned sky, its stated current, its first
        day. The World keeps it and asks it of no hull (carried fault 573): `scenario` is that of
        the hull followed, made for her when she was, and the first hull may be gone. A save from
        before it was kept has it on her."""
        return self.__dict__.get("_game_scenario") or self.first_hull.scenario

    @property
    def sea_vessels(self) -> Any:
        """The `Vessels` of the sea, whichever hull is current or followed (another hull's
        `vessels` is her view of them): kept on the game's first hull (package 60: whichever
        ship is the player's)."""
        return self.__dict__["_own"].vessels

    def follow(self, words: str, source: str = "the driver") -> Event:
        """`follow "X"` (package 84, step 10; 82's §11): the drivers' centre moves to the
        hull named, the player's ship by her name or 'the ship', another ship's hull by her
        name (made in the far shape when she has none); the World's names read her by
        default from here, the promotion's range and the lookout's are hers, and her log is
        the one the drivers show. A driver's line, journaled and replayed; refused in words
        (a `ValueError`) for a ship not on the sea or one with no captain of her own."""
        from freesail.world.orders import WorldOrderError, hull_named

        self._refuse_if_stopped()
        key = " ".join(str(words).split()).strip('"').lower()
        if key in ("nobody", "none", "no ship", "no one", "unfollow", "the view"):
            # the observer's world (package 82, item 1): the view given back
            if not self.observed:
                raise ValueError(
                    f"No ship named {words!r} is on the sea; the player's ship is followed by "
                    "her name or 'the ship' (an observed world alone has nobody to follow)"
                )
            self.followed = None
            return self.record_driver(
                "routine",
                "driver.follow",
                f"Following no ship: {self.view_words}.",
                {"ship": None, "name": "nobody"},
            )
        try:
            hull = hull_named(self, words)
        except WorldOrderError as e:
            raise ValueError(str(e)) from None
        if hull is self:
            hull = self.players  # the player's ship by her name or 'the ship'
        hid = str(hull.id)
        if hid not in self.hulls:
            raise ValueError(f"No ship followed: {words!r} names no hull of this world")
        from freesail.world.hulls import gone

        if gone(hull):
            # the game's first hull gone from the sea (carried fault 583): she is followed
            # by nobody, and is not ticked again as the hull followed
            name = str(getattr(hull.ship, "name", "") or hid)
            raise ValueError(f"No ship followed: the {name} is gone from the sea")
        self.followed = hid
        name = str(getattr(hull.ship, "name", "") or hid)
        return self.record_driver(
            "routine", "driver.follow", f"Following the {name}.", {"ship": hid, "name": name}
        )

    def follow_him(self, hid: str, put: bool = False, view: str = "", body: bool = True) -> None:
        """The ship followed is the one the player's body has gone into: a consequence of an
        order and no input, written down for a load whose replay has not that ship. `put`, by a
        load, which the next makes again; `view`, the ship he follows there by his own choice;
        not `body`, where the ship followed is another and he has not gone into her (yet)."""
        self.followed = view or hid
        self._moved(hid if body else self.his_body, put)

    def went_into(self, hid: str) -> None:
        """The player's body has gone into a ship, and the one followed is as it was: she already,
        by a driver's word, or another."""
        if hid != self.his_body:
            self._moved(hid)

    @property
    def his_body(self) -> str:
        """The ship the player's body went into last by the record, the game's first till then."""
        return str(self.his_moves[-1]["ship"] if self.his_moves else self.__dict__["_own"].id)

    def _moved(self, body: str, put: bool = False) -> None:
        if self.his_moves is None:
            return
        at = {"tick": self.clock.tick, "after_inputs": len(self.inputs), "ship": body}
        view = self.__dict__.get("followed")
        at |= ({"put": True} if put else {}) | ({"view": view} if view not in (None, body) else {})
        self.his_moves.append(at)

    @property
    def followed_words(self) -> str:
        """The followed hull's name for the drivers' words, or 'no ship followed'."""
        hulls = self.__dict__.get("hulls") or {}
        hull = hulls.get(self.__dict__.get("followed"))
        if hull is None:
            return "no ship followed"
        return str(getattr(getattr(hull, "ship", None), "name", "") or hull.id)

    @property
    def followed_line(self) -> str:
        """The drivers' line for the hull followed: 'Following the X.' or, in an observed
        world with none, where the observer's view is (package 82, item 1)."""
        if self.hulls.get(self.followed) is None:
            return f"No ship followed: {self.view_words}."
        return f"Following the {self.followed_words}."

    @property
    def observed(self) -> bool:
        """Whether this is a world with no ship of the player's (package 82, item 1;
        `Scenario.observed`): the World's own hull is the observer's."""
        from freesail.world.hulls import is_observer

        return is_observer(self.__dict__["_own"])

    @property
    def is_observer(self) -> bool:
        """Whether the current hull is the observer's: the hull of no ship an observed
        world keeps as its own (package 82, item 1). Her orders are refused in words, her
        readings of the ship answer 'no ship followed', her point is the view."""
        from freesail.world.hulls import is_observer

        return is_observer(self.own)

    @property
    def view_words(self) -> str:
        """Where the observer's view is, in words ('the observer's view at 49° 40' N,
        5° 20' W'; 'on the plane' with no position)."""
        from freesail.world.geo import format_position

        own = self.__dict__["_own"]
        pos = own.__dict__.get("_position")
        where = format_position(pos) if pos is not None else "on the plane"
        return f"the observer's view at {where}"

    def look_at(self, words: str) -> Event:
        """`look at <position or place>` (package 82, item 1): the observer's view moved
        to a position ('49 50 N 5 30 W') or a feature of the chart by its name ('the
        Lizard'); a driver's line, journaled and replayed as `follow` is. Refused in
        words (a `ValueError`) in a world with a ship of the player's (her view is hers),
        while a hull is followed ('follow nobody' first), on the plane, and for a place
        the chart has not got."""
        from freesail.world.geo import format_position, parse_position

        self._refuse_if_stopped()
        if not self.observed:
            raise ValueError(
                "The view is the ship's: there is a ship of the player's in this world "
                "(an observed world, 'ship: none', looks where it is told)"
            )
        if self.hulls.get(self.followed) is not None:
            raise ValueError(
                f"The view is the {self.followed_words}'s while she is followed: "
                "'follow nobody' first"
            )
        own = self.__dict__["_own"]
        if own.__dict__.get("_position") is None:
            raise ValueError("The view is on the plane: no position to look at")
        text = " ".join(str(words).split()).strip().strip('"')
        try:
            pos = parse_position(text)
            what = format_position(pos)
        except ValueError:
            chart = self.chart
            feature = chart.find_feature(text) if chart is not None else None
            if feature is None:
                raise ValueError(
                    f"No place named {text!r} on the chart: say a position (49 50 N 5 30 W) "
                    "or a feature's name"
                ) from None
            pos = feature.position
            what = f"{feature.name} ({format_position(pos)})"
        own.__dict__["_position"] = pos
        own.__dict__["_geo_last"] = (own.ship.x, own.ship.y)
        return self.record_driver(
            "routine",
            "driver.look_at",
            f"Looking at {what}.",
            {"words": text, "lat_deg": pos.lat_deg, "lon_deg": pos.lon_deg},
        )

    def __init__(self, seed: int, scenario: Scenario | None = None, ship: Any = None):
        # The Hull (package 84, step 1; `freesail.world.hulls`): what this World keeps of
        # one ship, behind the World's names. Made first and empty; every per-ship
        # assignment below lands on it through the properties installed after the class
        # (`hulls.PER_SHIP_FIELDS`). Her id is the vessel's for a crewed ship's World
        # (`CrewedWorld.vessel`, set before this constructor runs) and the player's
        # ship's otherwise.
        from freesail.world.hulls import Hull, own_id

        vessel = self.__dict__.pop("_vessel", None)
        self.own = Hull(self, getattr(vessel, "id", None) or own_id())
        if vessel is not None:
            self.own.vessel = vessel
        # the hulls of the world (package 84, step 6): every ship kept whole, by id, the
        # World's own first; `followed` the hull the drivers and the cap centre on, whose
        # fields the World's names read when no other hull is current (`as_hull`)
        self.hulls: dict[str, Any] = {self.own.id: self.own}
        self.followed: str | None = self.own.id
        # the offices' room (package 84, step 10; the design's 2.10): a station of the world
        # and of no hull, M8's to build; an empty mapping beside the hulls so that an office
        # may be added without touching them
        self.offices: dict[str, Any] = {}
        # The registry of the world's persons and things (package 84, step 2; `people.
        # Registry`): one for the game, so a crewed ship's World (`CrewedWorld.parent`, set
        # before this constructor runs) is given its parent's and her company is a view of
        # it; her `people` registers her hull in it below.
        from freesail.world.people import Registry

        parent = getattr(self, "parent", None)
        self.registry = parent.registry if parent is not None else Registry()
        # the build's stamp, worked once at the start (package 37d)
        self.played_under = [build_stamp()]
        self.seed = int(seed)
        self.scenario = scenario or Scenario()
        self._game_scenario = self.scenario  # the game's, whatever becomes of her (`game_scenario`)
        if self.scenario.observed:
            # the observer's world (package 82, item 1): no hull followed until `follow`
            # names one; the World's names read the observer's hull meanwhile
            self.followed = None
        # the one clock (package 84, step 6): a hull's builder (`crews.CrewedWorld`) sets the
        # World's clock before this runs, so that every tick her making stores is the game's
        self.clock = self.__dict__.get("clock") or Clock(self.scenario.start_time)
        self.rng = Rng(self.seed)
        self.log = Log()
        # The geographic frame (spec M5 §9): with a `position` the ship's latitude and
        # longitude are kept and advanced at the end of each tick from her run in metres
        # (`freesail.world.geo`), and the sun reads her latitude; without one the plane is
        # what it was and the sun reads the scenario's latitude.
        self.origin: Position | None = (
            Position.from_dict(self.scenario.position) if self.scenario.position else None
        )
        # The chart (spec M5 §10, §11) and the lookout (§12), when the scenario names a
        # region: the depth under the keel, the grounding check every tick, the coast for
        # the weather's sea breeze and fog, and what is in sight once a minute.
        self.chart: Any = None
        self.lookout: Any = None
        self._aground: bool = False
        chart_name = self.scenario.chart
        if not chart_name and self.scenario.region:
            # the chart whole in play (package 45): a region named is the region she
            # starts in on the chart that holds it; `chart:` names a chart outright
            from freesail.world.chart import chart_holding

            chart_name = chart_holding(self.scenario.region)
        if chart_name:
            from freesail.world.chart import load_chart
            from freesail.world.lookout import Lookout

            if self.origin is None:
                raise ValueError(
                    f"the scenario names the chart region '{chart_name}' but "
                    f"gives no position; a chart needs to know where she is."
                )
            self.chart = load_chart(chart_name)
            if not self.chart.contains(self.origin):
                raise ValueError(
                    f"the position {self.origin} lies outside the chart region "
                    f"'{chart_name}' ({self.chart.bounds_words()})."
                )
            self.lookout = Lookout(self.chart)
        # The tide (spec M5 §16, package 34; `freesail.world.tide`): the world's, wherever
        # the world has a chart, evaluated once a minute at the ship (`_tick_tide`): the
        # height under the lead and over the rocks that cover, the stream as the water's
        # velocity in the physics. No reading gives it. The grounding (§18,
        # `freesail.world.ground`) reads it every tick.
        self.tide: Any = None
        self.tide_state: Any = None
        self.ground: Any = None
        self._tide_was_flood: bool | None = None
        self._dragging: set[str] = set()
        if self.chart is not None:
            from freesail.world.ground import Ground
            from freesail.world.tide import load_tide

            self.tide = _tide_table(load_tide)
            self.ground = Ground(self)
        # The weather script (spec M4 §19): the base wind at every tick, from the scenario.
        self.weather: Any = None
        wind_params = WindParams.from_nautical(
            self.scenario.wind_from_deg,
            self.scenario.wind_speed_kn,
            self.scenario.gustiness,
            self.scenario.variability,
        )
        if self.scenario.weather:
            from freesail.world.weather_script import WeatherScript

            self.weather = WeatherScript.from_list(self.scenario.weather)
            direction, speed = self.weather.at(self.scenario.start_time)
            wind_params.direction_from, wind_params.speed = direction, speed
        # The weather systems (spec M5 §2): scripted by the scenario or seeded from the
        # month's climatology, from the world's own `weather` stream (never the wind's).
        self.systems: Any = None
        self.glass: Any = None
        self.conditions: Any = None  # the sky and the weather at the ship, once a minute
        self._last_conditions: Any = None
        # the fog's last step said (tick, thicker, its words' key, the sight said), for the quiet
        # between two (`_say_the_fog`); None before any, and in a checkpoint written before
        self._fog_said: tuple[int, bool, str, str] | None = None
        self.sea: Any = None  # the sea and the motion (spec M5 §4), made below
        self.motion: Any = None
        if self.scenario.systems or self.scenario.climatology:
            from freesail.world.weather import Glass, Weather, load_climatology

            climatology = load_climatology() if self.scenario.climatology else None
            # the box she starts in (package 38; spec M6 §26): by her position, the
            # climatology's default (the Channel) on the plane
            box = (
                climatology.box_at(self.origin.lat_deg, self.origin.lon_deg)
                if climatology is not None and self.origin is not None
                else None
            )
            self.systems = Weather(
                self.scenario.start_time,
                self.rng.stream("weather"),
                seed=self.seed,
                systems=self.scenario.systems,
                climatology=climatology,
                box=box,
                bound=bool(getattr(self.scenario, "weather_bound", False)),  # package 72
                background_hpa=self.scenario.background.get("hpa"),
                gradient=(
                    (
                        float(self.scenario.background.get("gradient_hpa_per_100km", 0.0)),
                        float(self.scenario.background.get("high_toward_deg", 0.0)),
                    )
                    if "gradient_hpa_per_100km" in self.scenario.background
                    else None
                ),
            )
            if self.scenario.glass:
                self.glass = Glass(self.seed)
            if self.chart is not None:
                # the coast the sea breeze and the coastal fog read (spec M5 §11; W §1.4),
                # and the coast's trend the breeze blows toward (package 37d)
                self.systems.coast = self._coast_of_plane
                self.systems.coast_trend = self._coast_trend_of_plane
        self.wind = Wind(wind_params, self.rng.stream("wind"))
        # the air mass of a fixed or a pinned wind (package 31b): the scenario's, or the
        # script's waypoint's from the first that names one
        if self.scenario.air_mass not in AIR_MASSES:
            raise ValueError(
                f"The scenario says the air is '{self.scenario.air_mass}'; say one of "
                f"{', '.join(AIR_MASSES)}."
            )
        self.wind.air_mass = self.scenario.air_mass
        if self.weather is not None:
            self.wind.air_mass = self.weather.air_mass_at(
                self.scenario.start_time, self.scenario.air_mass
            )
        # the true wind of the last ten minutes, for the mean wind reading (package 29b)
        self.wind_record = WindRecord()
        self.ship = ship or PointShip(
            x=self.scenario.ship_x,
            y=self.scenario.ship_y,
            heading=units.deg_to_rad(self.scenario.ship_heading_deg),
            speed=units.knots_to_ms(self.scenario.ship_speed_kn),
        )
        self.journal: list[JournalEntry] = []
        self.inputs: list[InputEntry] = []
        self.station_acts = []  # the stations' acts (package 42; `core.acts`)
        self._acts_frames = []
        self.replies_placed = True  # every reply kept with its place (package 138)
        # The compression the driver runs the clock at (game seconds a real second). The
        # World never reads it: the log's views do (the roll-up in an agent's samples, spec
        # M4 §20 and open item 8), and the driver sets it. Not saved, not in the digest.
        self.compression: float = 1.0
        if getattr(self.ship, "extra", None) is not None:
            self.ship.extra["rng"] = self.rng  # named streams for strain and later systems
        if self.systems is not None:
            self._observe_weather(first=True)
            if self.weather is None:
                # the systems' wind is the base: the wind starts on it (spec M5 §2)
                direction, speed = self.systems.surface_wind_at(self.ship_x_km, self.ship_y_km)
                self.wind = Wind(
                    WindParams(direction, speed, wind_params.gustiness, wind_params.variability),
                    self.rng.stream("wind"),
                )
                self.wind.air_mass = self.conditions.air_mass
        self._last_logged_wind_direction = self.wind.direction_from
        # The sea and the motion (spec M5 §4): the sea raised by the wind's ten-minute
        # mean once a minute, the motion relaxed toward what it gives every tick; the
        # ship's physics, strain and crew read the motion through `ship.extra["motion"]`.
        self._last_sea_words: str | None = None
        self._last_motion_words: str | None = None
        self._motion_pending: tuple[str, int] | None = None
        keeps_sea = self.scenario.sea
        if keeps_sea is None:
            keeps_sea = self.systems is not None and self.weather is None
        if keeps_sea:
            from freesail.physics.motion import Motion, Particulars
            from freesail.world.sea import Sea

            self.sea = Sea(self.clock.ship_time, self.wind.base_speed, self.wind.base_direction)
            self.motion = Motion(Particulars.of(self.ship))
            self._last_sea_words = self.sea.words
            self._last_sea_height = self.sea.reading().height_m
            self._last_motion_words = self.motion.words
            if getattr(self.ship, "extra", None) is not None:
                self.ship.extra["motion"] = self.motion
        # The sun (spec M4 §5): `daylight` is read from it through the registry, and the
        # World raises `sun.rise` and `sun.set` on the tick the phase crosses into and out
        # of day. The phase at the start is read and not announced: a sunrise that fell
        # before or at tick 0 (the default scenario opens at 04:00 on 1 June at 50 N, four
        # minutes after sunrise) is not an event of this log, so the first event is the
        # first crossing after the start, and a rule given at the start cannot fire on a
        # sun that rose before the book was opened.
        # The ship's position on the sphere (spec M5 §9): the origin at the start, then
        # advanced at the end of each tick from her run since the tick before.
        self._position: Position | None = self.origin
        self._geo_last: tuple[float, float] = (self.ship_x, self.ship_y)
        self.sun = Sun(
            self.origin.lat_deg if self.origin is not None else self.scenario.latitude_deg
        )
        self._daylight = self.daylight
        # The light the game began in (package 135, step 3; the lead's nudge 239): a game
        # begun by night begins with her colours down by the hour (`signals.player_locker`)
        self.began_in = self._daylight
        # The sun served to the view (package 135, step 3; `sun.Sun.served`): worked on the
        # tick its whole minute begins and kept, the moment it stands for beside it
        self._sun_served: tuple[datetime, int, float] = self._sun_worked()
        # The reckoning (spec M5 §13 to §15; package 33a; `freesail.world.reckoning`): the
        # captain's account of where she is, kept beside the truth from the first tick
        # wherever the world has a position; the master, the log-line and the lead, the
        # noon sight and the day's work. The orders reach it through `ship.extra`.
        self.navigation: Any = None
        self._nav_pending: list[tuple[str, dict[str, Any]]] = []
        if self.origin is not None:
            from freesail.world.reckoning import Navigation

            if self.scenario.instrument not in ("sextant", "octant"):
                raise ValueError(
                    f"The scenario's instrument is '{self.scenario.instrument}'; say sextant "
                    f"or octant."
                )
            self.navigation = Navigation(self, self.rng.stream("reckoning"))
            if getattr(self.ship, "extra", None) is not None:
                self.ship.extra["navigation"] = self.navigation
        if self.tide is not None:
            self._tick_tide()  # the tide at the start, before the first look
        # The nations, the places with their ledgers, the people, the papers, the ports and
        # the other sail (spec M5 §22 to §25; package 35). The people are built at their
        # first call, the crew being mustered after the World is made (as the master is);
        # the ports load their files when the world has a chart, or when the scenario
        # names them; the vessels are the pilot cutter's list until package 36.
        from freesail.world.nations import load_nations
        from freesail.world.people import People
        from freesail.world.places import Hold, Papers, Places, Purse, Stores
        from freesail.world.ports import Ports
        from freesail.world.ships import Vessels
        from freesail.world.stations import Stations

        self.nations = load_nations()
        self.places = Places(getattr(self.ship, "name", ""))
        self.people = People(self)
        # the ship's stations as data, bound at run time (package 41; spec M6 §11): which
        # stations she has and who holds each, the wardroom file's `stations:` the
        # starting state; the doors, the seat and the briefs ask it
        self.stations = Stations(self)
        self.papers = Papers(self)
        self.vessels = Vessels(self)
        hold_spec = getattr(getattr(self.ship, "spec", None), "hold", None)
        cargo = self.scenario.cargo or {}
        self.hold = Hold(float(hold_spec.capacity_tons) if hold_spec is not None else 0.0)
        for good, tons in (cargo.get("goods") or {}).items():
            self.hold.goods[str(good)] = float(tons)
        self.purse = Purse(float(cargo.get("purse_pounds", 0.0) or 0.0))
        crew_spec = getattr(getattr(self.ship, "spec", None), "crew", None)
        stores_spec = getattr(crew_spec, "stores", None)
        self.stores = Stores(
            float(getattr(stores_spec, "water_tons", 0.0) or 0.0),
            float(getattr(stores_spec, "provisions_days", 0.0) or 0.0),
        )
        # the ports of the world (package 84, step 3; `ports.Ports`): one for the game, a
        # crewed ship's World given its parent's; her dealings with them hers
        # (`dealings.Dealings`, `world.dealings`)
        from freesail.world.dealings import Dealings

        self.ports = parent.ports if parent is not None else Ports(self)
        self.dealings = Dealings(self)
        # the fishery (spec M7b §21a; package 56): the gear her file carries, the gear in
        # the water and the catch aboard; None for a ship that carries no fishing gear,
        # whose world is as it was
        from freesail.world.fishing import Fishery

        self.fishery = Fishery.of_spec(getattr(self.ship, "spec", None))
        # the needs (spec M7b §19, §20; package 54): the people's hunger, thirst and
        # fatigue, by hand at a station held and by the routine elsewhere, told to the
        # person stationed alone (`world.needs`); the stores' fall at the meals is
        # `crew.victuals`'s, ticked with them
        from freesail.world.needs import NeedsKeeper

        self.needs = NeedsKeeper(self)
        # the water in the ship (spec M7 §13; package 73): the shot holes, the ground, the
        # seams and the sea into one quantity, the well, the pumps and foundering
        # (`freesail.world.water`), ticked every tick after the ship's step; a flag the
        # keeper raises when the ship is lost
        from freesail.world.water import Water

        self.water = Water(self)
        self.ship_lost = False
        self.his_moves = []
        # the health (spec M7 §16, §16a; package 73): the wounded, the sick and the dead,
        # the surgeon's queue, the needs' ends (`freesail.crew.health`), once a minute
        from freesail.crew.health import Health

        self.health = Health(self)
        # The other sail on the sea at the start and the world orders by time (spec M5 §25
        # to §27; package 36; `freesail.world.ships`, `freesail.world.orders`): the ships
        # are the scenario's state, as the people are; the orders are applied at their
        # ticks by `_tick_world_orders` and kept in `world_orders` with their source, the
        # harness's with them (`world_order`).
        self.world_orders: list[dict[str, Any]] = []
        # the points of interest a world order has put in the world (`mark:`, package
        # 45c): features of the world, not of the shared chart, seen by the lookout
        self.marks_of_interest: list[Any] = []
        self._scenario_orders: list[tuple[int, str]] = sorted(
            (
                int(
                    (
                        datetime.fromisoformat(str(o["at"])) - self.scenario.start_time
                    ).total_seconds()
                ),
                str(o["order"]),
            )
            for o in self.scenario.world_orders
        )
        self._scenario_order_i = 0
        if self.scenario.ships:
            from freesail.world.ships import vessel_from_spec

            for spec in self.scenario.ships:
                self.vessels.serial += 1
                self.vessels.add(vessel_from_spec(self, dict(spec), self.vessels.serial))
        # the squadrons' registry (package 72; spec M7 §21), before the business, whose
        # convoys and blockades are sets; the scenario's own sets are read after the readings
        from freesail.world.squadrons import Squadrons

        self.squadrons = Squadrons(self)
        # the world's business (package 43b; spec M6 §19): the region's trade, fishermen and
        # cruisers drawn under the seed on top of the scenario's own ships, when it says so
        self.business = None
        if getattr(self.scenario, "business", None) not in (None, "", "off"):
            from freesail.world.business import Business, business_density

            density = business_density(self.scenario.business)
            if density > 0.0:
                self.business = Business(self, density)
                self.business.start()
        # The readings (spec M4 §2): one view per tick and per order, read by the standing
        # orders, the snapshot and the agents alike.
        self._readings_key: tuple[int, int] | None = None
        self._readings_view: Any = None
        # The standing orders' runtime and book (spec M4 §3, §4), evaluated last in `tick`.
        from freesail.standing.runtime import Runtime

        self.standing = Runtime(self)
        if getattr(self.ship, "extra", None) is not None:
            self.ship.extra["standing"] = self.standing
        # the squadrons and the convoys (package 72; spec M7 §21): the sets the scenario
        # names (`squadrons:`, or a ship's `squadron:` key), each a commander, the members
        # in their order of sailing, a goal and a formation (`freesail.world.squadrons`);
        # after the readings, which the player's shadow as a commander reads
        from freesail.world.squadrons import sets_from_scenario

        # the player's ship a vessel of the sea (package 84, step 7; `Vessels.own`), last in
        # the list after the scenario's and the business's, before the sets are read (a set
        # may name her); her bring-up reads the readings, made just above
        self.vessels.player_shadow(self)
        sets_from_scenario(self)
        # The agents at their stations (spec M4 §11), by station name, in the order they
        # were stationed: each is a `freesail.agents.harness.Harness`, called after the
        # standing orders on every tick (`on_tick`) and after every order (`on_order`, for
        # `ask`). The orders module reaches them through `ship.extra["agents"]` as it
        # reaches the book. Journals outlive their agents (a released station's journal
        # is still shown and saved), so they are kept apart, by station name.
        self.agents: dict[str, Any] = {}
        self.agent_journals: dict[str, Any] = {}
        # the player's seat at a station below the captain's (package 40; `agents.seat`):
        # not a harness and not in `agents`; None while he is the captain at the prompt
        self.player_seat: Any = None
        if getattr(self.ship, "extra", None) is not None:
            self.ship.extra["agents"] = self.agents
            self.ship.extra["agent_journals"] = self.agent_journals
            # the stations aboard, for the orders' station sentences (package 41)
            self.ship.extra["stations"] = self.stations
        # The rules-based captain (spec M6 §4; package 40; `freesail.world.captains`):
        # named for every ship, with the scenario's book or its intent; his judgements are
        # given only on an intent, when no model holds the captain's station with the deck,
        # after the book on every tick, so that the log reads as a captain's.
        from freesail.world.captains import Captain

        self.captain = Captain(
            self, intent=self.scenario.intent or None, books=tuple(self.scenario.books)
        )
        # The director (spec M7b §2 to §6; package 50): the player's brief, given by the
        # scenario here or at the console later (`agents.director.set_brief`, an input), the
        # day's budget, and the station bound on the World when a brief is given; a world
        # with none is as it was.
        self.director_brief: Any = None
        self.director_state: Any = None
        brief_spec = (self.scenario.director or {}).get("brief") if self.scenario.director else None
        if brief_spec:
            from freesail.agents.director import set_brief

            set_brief(self, brief_spec, source="the scenario", quiet=True)
        self.record(
            Severity.NOTABLE,
            "world.start",
            f"{self.scenario.name}. Wind {self.wind.describe()}, "
            f"{units.describe_wind_strength(self.wind.effective_speed)}. "
            + (
                f"No ship followed: {self.view_words}."
                if self.scenario.observed
                else f"Heading {units.format_heading(self.ship.heading)}."
            ),
        )
        if self.lookout is not None:
            # the lookout's first look, at the start (spec M5 §12): what is in sight is a
            # reading from tick 0, and a landfall at the start is a line like any other
            for severity, kind, text, data in self.lookout.look(self.own):
                self.record(severity, kind, text, data=data)
        # her systems bound to her own hull, not to the World (package 97; `hulls.
        # bind_to_hull`): built above with the World, they read her fields through it, and
        # so read the running hull's when another hull's block reaches them (82b's holder)
        from freesail.world.hulls import bind_to_hull

        bind_to_hull(self.__dict__["_own"], self)

    # -- the checkpoint (package 84, step 1) -----------------------------------------

    def __setstate__(self, state: dict[str, Any]) -> None:
        """A World read from a checkpoint (`core.replay._Unpickler`): one written before the
        Hull carries the per-ship fields on the World's own dict, and they are lifted into a
        Hull here (`hulls.lift_old_state`), so that the kept saves and the owner's load by
        the checkpoint road; one written since holds `own` and is read as it is."""
        from freesail.world.hulls import lift_old_state

        self.__dict__.update(lift_old_state(self, state))
        if "_fog_said" in self.__dict__:
            # kept on the World before each hull's log had its own weather: the followed hull's
            own = self.__dict__["_own"]
            followed = (self.__dict__.get("hulls") or {}).get(self.__dict__.get("followed"), own)
            followed.__dict__["_fog_said"] = self.__dict__.pop("_fog_said")
        if "hulls" not in self.__dict__:
            own = self.__dict__["_own"]
            self.hulls = {own.id: own}
            self.followed = own.id
        self._adopt_old_people()
        self._adopt_old_ports()
        self._adopt_old_crews()
        # a checkpoint of before step 7 has no vessel of the player's on the sea: made here
        # for the game's World (a crewed World of before has her view where its sea was)
        sea = self.__dict__["_own"].__dict__.get("vessels")
        if sea is not None and not hasattr(sea, "hull") and not hasattr(sea, "crew"):
            sea.player_shadow(self)
        # a checkpoint of before package 97: her systems held the World (`__init__`)
        from freesail.world.hulls import bind_to_hull

        bind_to_hull(self.__dict__["_own"], self)

    def _adopt_old_crews(self) -> None:
        """A checkpoint written before the Hull was the container (package 84, step 6): a
        crewed ship's World found on a vessel (`CrewedWorld`, its own `__setstate__` run
        first) becomes a hull of this World, her per-ship fields the ones its `own` lifted,
        her systems rebound to the hull (`crews.adopt_hull`)."""
        from freesail.world.crews import adopt_hull

        for v in self._old_sea():
            crew = getattr(v, "crew", None)
            if crew is not None and isinstance(crew, World):
                adopt_hull(self, v, crew)

    def _adopt_old_ports(self) -> None:
        """A checkpoint written before the ports' split (package 84, step 3): the one
        `Ports` object on the hull, the port files and her dealings together, parted into
        the world's `Ports` (the files) and her `Dealings` (the rest); a crewed ship's
        World's (its own `__setstate__` ran first) given the parent's ports."""
        from freesail.world.dealings import Dealings
        from freesail.world.ports import Ports

        own = self.own
        old = None
        if "dealings" not in own.__dict__:
            # the one object lifted onto the hull by a step 1 converter that knew `ports`
            # as hers, or left on the World's dict by this one, which knows it as the world's
            if "ports" in own.__dict__:
                old = own.__dict__.pop("ports")
            elif "boat" in getattr(self.__dict__.get("ports"), "__dict__", {}):
                old = self.__dict__["ports"]
        if old is not None:
            dealings = Dealings.__new__(Dealings)
            for key, value in list(old.__dict__.items()):
                if key not in ("world", "ports"):
                    dealings.__dict__[key] = value
                    del old.__dict__[key]
            dealings.world = self
            own.dealings = dealings
            ports = Ports.__new__(Ports)
            ports.world = self
            ports.ports = old.__dict__.get("ports", {})
            self.ports = ports
            for job in dealings.__dict__.get("jobs", ()) or ():
                if not getattr(job, "hull", ""):
                    job.hull = own.id
        for v in self._old_sea():
            crew = getattr(v, "crew", None)
            if crew is None or crew.__dict__.get("ports") is self.ports:
                continue
            crew.ports = self.ports

    def _old_sea(self) -> list[Any]:
        """The far bodies of a checkpoint being read, for the converters: the sea's for the
        game's World; none for a crewed ship's World of before step 6 (its own `__setstate__`
        runs first, and what it has is her view of the parent's sea, not yet adopted)."""
        sea = self.__dict__["_own"].__dict__.get("vessels")
        if sea is None or hasattr(sea, "hull") or hasattr(sea, "crew"):
            return []
        return list(getattr(sea, "vessels", None) or [])

    def _adopt_old_people(self) -> None:
        """The persons and the things of a checkpoint written before the one registry
        (package 84, step 2) taken into one: this World's own `People` into a registry made
        here, and each crewed ship's World's (its own `__setstate__` ran first, with the
        parent's dict still empty, so it made a registry of its own and may have taken the
        player's id for its hull) absorbed under her vessel's id."""
        from freesail.world.people import Registry

        if "registry" not in self.__dict__:
            self.registry = Registry()
            people = self.own.__dict__.get("people")
            if people is not None and "hull_id" not in people.__dict__:
                self.registry.adopt_old(people, self.own.id)
        for v in self._old_sea():
            crew = getattr(v, "crew", None)
            if crew is None or crew.__dict__.get("registry") is self.registry:
                continue
            was = crew.own.id
            crew.own.id = str(v.id)
            theirs = crew.__dict__.get("registry")
            if theirs is not None:
                self.registry.absorb(theirs, {was: str(v.id)} if was != v.id else None)
            crew.registry = self.registry

    # -- logging -------------------------------------------------------------

    def record(
        self,
        severity: Severity | str,
        kind: str,
        text: str,
        actor: str = "sim",
        subject: str | None = None,
        data: dict[str, Any] | None = None,
    ) -> Event:
        sev = severity if isinstance(severity, Severity) else Severity(severity)
        if kind in RECURRING_KINDS:
            said = self._recurring_said
            if said is None:
                said = self._recurring_said = {}
            if sev is Severity.NOTABLE and said.get(kind) == text:
                sev = Severity.ROUTINE  # the same words again: no news (package 58a)
            if not (data or {}).get("turn_wait"):
                # a wait behind other work (`runner.TURN_WAIT`), routine of itself, is no part
                # of the memory: the lines about it keep the severity they had without it
                said[kind] = text
        e = self.log.append(
            Event(
                tick=self.clock.tick,
                ship_time=self.clock.ship_time,
                severity=sev,
                kind=kind,
                text=text,
                actor=actor,
                subject=subject,
                data=data or {},
                station=str(actor).startswith("the ")
                and self.is_station(str(actor).removesuffix(PLAYER_SUFFIX)),
            )
        )
        if self._acts_frames:
            acts.line(self, e)  # a station's line, journaled as its act (package 42)
        needs = getattr(self, "needs", None)
        if needs is not None:
            needs.roused(e)
        if kind == "director.revealed":
            # the player asked for the director's log (spec M7b §6; package 50): the log's
            # entry and the director's notice, made or replayed alike
            from freesail.agents.director import noticed_reveal

            noticed_reveal(self, e)
        return e

    # -- the sun -------------------------------------------------------------

    @property
    def ship_x(self) -> float:
        """Metres east of the start: the ship's own easting, whatever ship she is."""
        dyn = getattr(self.ship, "dyn", None)
        if dyn is not None:
            return float(dyn.x)
        return float(getattr(self.ship, "x", 0.0))

    @property
    def ship_y(self) -> float:
        """Metres north of the start."""
        dyn = getattr(self.ship, "dyn", None)
        if dyn is not None:
            return float(dyn.y)
        return float(getattr(self.ship, "y", 0.0))

    @property
    def sun_x(self) -> float:
        """Metres east of where the game began, by which the sun is worked."""
        return self.own.sun_x

    @property
    def ship_x_km(self) -> float:
        """Kilometres east on the weather's plane (`weather_plane`), whatever ship she is."""
        return self.own.ship_x_km

    @property
    def ship_y_km(self) -> float:
        """Kilometres north on the weather's plane."""
        return self.own.ship_y_km

    @property
    def position(self) -> Position | None:
        """Where she is on the sphere (spec M5 §9): the truth, which no reading gives
        (33's reckoning is the captain's account of it); None on the endless plane."""
        return self._position

    @property
    def tide_height_m(self) -> float:
        """The tide's height above the chart's datum at the ship now (spec M5 §16): the
        truth, under the lead and over the rocks; nothing where the world keeps no tide."""
        return float(self.tide_state.height_m) if self.tide_state is not None else 0.0

    @property
    def at_anchor(self) -> bool:
        tackle = (getattr(self.ship, "extra", None) or {}).get("ground_tackle")
        return bool(tackle) and tackle.at_anchor()

    def _tick_tide(self) -> None:
        """Once a minute (package 34): the tide at the ship, the stream given to the
        physics as the water's velocity, the water over her and over her anchors kept
        up, and at anchor the turn of the tide and an anchor dragging said."""
        pos = self._position
        if pos is None or self.tide is None:
            return
        from freesail.world.sights import greenwich_time

        state = self.tide.at(pos, greenwich_time(self))
        self.tide_state = state
        extra = getattr(self.ship, "extra", None)
        if extra is None:
            return
        extra["water"] = (state.stream_east_ms, state.stream_north_ms)
        extra["tide_state"] = state  # the scripts' riding words read it; never a reading
        depth = self.chart.depth_at(pos) if self.chart is not None else None
        extra["water_depth_m"] = None if depth is None else depth + state.height_m
        extra["bottom"] = self.chart.bottom_near(pos) if self.chart is not None else ""
        tackle = extra.get("ground_tackle")
        if not tackle or not tackle.at_anchor():
            self._tide_was_flood = None
            self._dragging.clear()
            return
        for anchor in tackle.down():
            if anchor.ground_x is None or anchor.ground_y is None:
                continue
            # where the anchor lies on the chart: from the ship's own place and the
            # anchor's offset from her (package 37d, `place_of_plane`); one jump from the
            # scenario's origin by the whole voyage's displacement fell a mile and a half
            # from her at Scilly, and on the land off Cawsand ("Brought up ... in no water")
            at = self.place_of_plane(anchor.ground_x, anchor.ground_y)
            d = self.chart.depth_at(at) if self.chart is not None and at is not None else None
            if d is not None:
                anchor.depth_m = max(0.0, d + state.height_m)
        # the turn of the tide, the ship's exposure of it: the cable slackens and she
        # swings (Luce 1884 App. K; Lever 1808, 'Single Anchor')
        flood = state.flood if not state.slack else None
        if flood is not None and self._tide_was_flood is not None and flood != self._tide_was_flood:
            from freesail.physics.anchor import riding_words

            which = "the flood" if flood else "the ebb"
            self.record(
                Severity.NOTABLE,
                "ship.swung",
                f"The cable slack at the turn; she swings to {which}. "
                f"{riding_words(self.ship, state, self.wind.direction_from)}",
                data={"flood": flood} | state.to_dict(),
            )
        if flood is not None:
            self._tide_was_flood = flood

    def _tick_anchors(self) -> None:
        """Every tick at anchor: an anchor beginning to drag is an urgent line with Luce's
        answers (notable until package 37d), and one holding again a routine line
        (package 34). The judgement of the
        drag over time is the physics' (`physics.anchor.judge_cables`).

        Package 37f (the review of gate 5c's playtests, 10.4: in the Goulet the anchors
        truly came home, two cables in eight hours, and the log said so eighteen times,
        each line urgent, waking the officer and easing the clock). Urgent once, when an
        anchor begins to come home, with the advice that is left to take (not "veer more
        cable" at the bitter end, nor an anchor that is down already). While it goes on,
        a notable line no oftener than `DRAG_REPORT_S`, with how far it has come, and
        only while it is still moving. And when she is brought up by an anchor let go by
        itself, the log says so, as `come to an anchor` always has.

        Package 37k (the review's G8, 37f's own note: on bare rock in a tideway an anchor
        held six minutes and came home again, and each relapse was a new urgent line,
        eight in the Goulet's eight hours with its ground forced to rock): a dragging is
        over only when the anchor has held `DRAG_HOLDS_AGAIN_S`, a quarter of an hour,
        and then the log says "holds again" with how far it came in all; one that comes
        home again within that is the same dragging, with no second urgent line, and its
        metres are counted on from where the first spell left them."""
        from freesail.physics.anchor import (
            DRAG_HOLDS_AGAIN_S,
            DRAG_REPORT_MIN_M,
            DRAG_REPORT_S,
        )

        tackle = (getattr(self.ship, "extra", None) or {}).get("ground_tackle")
        if not tackle:
            return
        said = self._drag_said
        if said is None:
            said = self._drag_said = {}
        seen = self._drag_seen
        if seen is None:
            seen = self._drag_seen = {}
        for anchor in tackle.anchors:
            if not anchor.down:
                self._dragging.discard(anchor.id)
                said.pop(anchor.id, None)
                seen.pop(anchor.id, None)
                continue
            name = f"{anchor.name[:1].upper()}{anchor.name[1:]}"
            if anchor.id in self._dragging:
                # the metres come home since the dragging began: what the physics' figure
                # has grown by since it was last seen, or the whole of it when a new
                # spell has begun its count afresh
                last, total = seen.get(anchor.id, (anchor.drag_m, anchor.drag_m))
                grown = anchor.drag_m - last if anchor.drag_m >= last else anchor.drag_m
                seen[anchor.id] = (anchor.drag_m, total + max(grown, 0.0))
            if anchor.dragging and anchor.id not in self._dragging:
                self._dragging.add(anchor.id)
                said[anchor.id] = (self.clock.tick, anchor.drag_m)
                seen[anchor.id] = (anchor.drag_m, anchor.drag_m)
                # urgent (package 37d; the review of gate 5c's playtests, 8.2 item 13): a
                # dragging anchor is a ship adrift toward whatever lies to leeward, and
                # a station standing by must be woken for it
                self.record(
                    Severity.URGENT,
                    "anchor.dragging",
                    f"{name} is dragging: {_dragging_advice(tackle, anchor)}.",
                    data=anchor.to_dict(),
                )
            elif anchor.dragging:
                total = seen.get(anchor.id, (anchor.drag_m, anchor.drag_m))[1]
                at, far = said.get(anchor.id, (self.clock.tick, total))
                if (
                    self.clock.tick - at >= DRAG_REPORT_S
                    and total - far >= DRAG_REPORT_MIN_M
                    and anchor.hold_s < 60.0
                ):
                    said[anchor.id] = (self.clock.tick, total)
                    self.record(
                        Severity.NOTABLE,
                        "anchor.coming_home",
                        f"{name} still coming home: {_come_home_words(total)} since it began.",
                        data=anchor.to_dict() | {"come_home_m": round(total, 1)},
                    )
            elif anchor.id in self._dragging and anchor.hold_s >= DRAG_HOLDS_AGAIN_S:
                self._dragging.discard(anchor.id)
                came = said.pop(anchor.id, (0, 0.0))[1]
                came = max(came, seen.pop(anchor.id, (0.0, 0.0))[1], anchor.drag_m)
                self.record(
                    Severity.ROUTINE,
                    "anchor.holding",
                    f"{name} holds again, having come home {_come_home_words(came)}."
                    if came >= 1.0
                    else f"{name} holds again.",
                    data=anchor.to_dict(),
                )
        self._say_brought_up(tackle)

    def _say_brought_up(self, tackle: Any) -> None:
        """ "Brought up" for an anchor let go by itself (package 37f; the review's 5.8:
        `let go the anchor` never said it, six stand-bys on the event never fired, and the
        captain needed sixty-seven minutes to be sure she rode). When no anchor's work is
        in hand and the anchor she rides by has not been said to bring her up: its cable
        taut and her way over the ground under three tenths of a metre a second for ten
        seconds (the evolution's own measure), or slack and she lying still for two
        minutes (a calm at slack water), and it not dragging."""
        riding = tackle.riding_by()
        if riding is None or riding.brought_up or riding.heaving or riding.dragging:
            self._brought_up_s = 0
            return
        runner = self.ship.extra.get("evolutions")
        for inst in getattr(runner, "instances", None) or ():
            if inst.evo.id in _ANCHOR_WORK and not inst.waiting:
                self._brought_up_s = 0
                return
        from freesail.evolutions.scripts import _ground_speed

        way = _ground_speed(self.ship)
        if way < (0.3 if riding.taut else 0.1):
            self._brought_up_s += 1
        else:
            self._brought_up_s = 0
        if self._brought_up_s < (10 if riding.taut else 120):
            return
        self._brought_up_s = 0
        riding.brought_up = True
        from freesail.evolutions.scripts import _depth_words, _fathoms_words, _riding

        self.record(
            Severity.NOTABLE,
            "ship.brought_up",
            f"Brought up by {riding.name} in {_depth_words(riding.depth_m)}, "
            f"{_fathoms_words(riding.scope_fathoms)} of cable; {_riding(self.ship, self.wind)}",
            data={"anchor": riding.to_dict(), "evolution": "let_go_anchor"},
        )

    def _sun_now(self) -> Sun:
        """The sun at the ship's latitude now: the scenario's on the plane, hers with a
        position (the sun of spec M4 §5 "now reads the ship's", spec M5 §9)."""
        pos = self._position
        if pos is None or pos.lat_deg == self.sun.latitude_deg:
            return self.sun
        self.sun = Sun(pos.lat_deg)
        return self.sun

    @property
    def daylight(self) -> str:
        """'day', 'twilight' or 'night' now, from the sun at the ship's latitude and her
        easting (`freesail.core.sun`). The registry's `daylight` row reads this."""
        return self._sun_now().phase(self.clock.ship_time, self.sun_x)

    def sun_times(self) -> Any:
        """Today's dawn, sunrise, sunset and dusk by the clock (`sun.SunTimes`)."""
        return self._sun_now().times(self.clock.ship_time, self.sun_x)

    # -- the geographic frame and the chart (spec M5 §9 to §12) -----------------------

    def _tick_geo(self) -> None:
        """The tick's run in metres turned to latitude and longitude (C §5.1), at the end
        of the tick; nothing on the plane."""
        if self._position is None or self.is_observer:
            # the observer's view (package 82, item 1) is moved by `look at` alone, not
            # by the tide's stream nor the scenario's set
            return
        x, y = self.ship_x, self.ship_y
        lx, ly = self._geo_last
        dx, dy = x - lx, y - ly
        # the world's set (package 33a): the game's stated current moves her over the ground
        # and nothing of her motion through the water; the tide's stream (package 34) is the
        # physics' business, a water velocity, and sets a point ship here as the stated
        # current does. It carries off no ship that her anchor or the ground holds
        held = self.at_anchor or self._aground
        east, north = (0.0, 0.0) if held else self.stated_current()
        dx += east * TICK_S
        dy += north * TICK_S
        if (east or north) and self.own is self.first_hull:
            # the weather stands over the earth and is not carried along with the water
            e, n = self.__dict__.get("_set_run_m", (0.0, 0.0))
            self._set_run_m = (e + east * TICK_S, n + north * TICK_S)
        if self.tide_state is not None and getattr(self.ship, "dyn", None) is None:
            dx += self.tide_state.stream_east_ms * TICK_S
            dy += self.tide_state.stream_north_ms * TICK_S
        if dx != 0.0 or dy != 0.0:
            self._position = self._position.advanced(dx, dy)
            self._geo_last = (x, y)

    def stated_current(self) -> tuple[float, float]:
        """The current the scenario states, east and north in metres a second: the game's, and
        one for every hull and every far ship (carried fault 573: read from each hull's own
        scenario it set the first hull alone, and left her launch three miles in an hour)."""
        current = self.game_scenario.current
        if not current:
            return 0.0, 0.0
        ms = units.knots_to_ms(float(current.get("knots", 0.0)))
        toward = math.radians(float(current.get("toward_deg", 0.0)))
        return ms * math.sin(toward), ms * math.cos(toward)

    def place_of_plane(self, x_m: float, y_m: float) -> Position | None:
        """Where a point of the ship's plane (metres east and north of the start) lies on
        the sphere: from the ship's own position and the point's offset from her (package
        37d). The one frame for every point of the plane: her place is carried forward
        tick by tick with the stated current in it (`_tick_geo`), and a point placed by
        one jump from the scenario's origin drifts from it with the miles run (a mile
        and a half at Scilly). `_geo_last` is the plane's point her position stands for.
        None on the endless plane."""
        pos = getattr(self, "_position", None)
        if pos is None:
            if self.origin is None:
                return None
            # the World still being made (the weather's first look comes before her
            # position is set): she lies at the origin
            return self.origin.advanced(x_m - self.ship_x, y_m - self.ship_y)
        lx, ly = self._geo_last
        return pos.advanced(x_m - lx, y_m - ly)

    def plane_of(self, pos: Position) -> tuple[float, float] | None:
        """The point of the ship's plane (metres east and north of the start) where a
        place on the sphere lies, by the same frame as `place_of_plane`; None on the
        endless plane."""
        if self._position is None:
            return None
        dx, dy = self._position.offset_to(pos)
        lx, ly = self._geo_last
        return lx + dx, ly + dy

    def weather_plane(self, pos: Position) -> tuple[float, float] | None:
        """Where a place on the sphere lies on the plane the weather is kept on, in metres east
        and north of where the game began (carried fault 574): the one answer, asked for every
        hull and every far ship. The plane is the frame of the game's first hull (`_plane_pair`),
        whoever is followed; another hull counts her own easting from where she was made, and
        read by that she had the weather of the start. None on the endless plane."""
        pair = self._plane_pair()
        if pair is None:
            return None
        here, (lx, ly) = pair
        dx, dy = here.offset_to(pos)
        return lx + dx, ly + dy

    def _plane_pair(self) -> tuple[Position, tuple[float, float]] | None:
        """What the weather's plane is laid by: a place on the sphere, and the point of the plane
        it stands for. The first hull's while she swims, with the stated current's run in it,
        which is no part of her own easting; the last she had once she is gone
        (`first_hull_gone`); in an observed world, whose first hull is the eye alone, the place
        where the game began, so that no look moves any ship's weather. None on the endless
        plane, and while the World is being made."""
        kept = self.__dict__.get("_plane_kept")
        if kept is not None:
            return kept
        first = self.first_hull
        here = getattr(first, "_position", None)
        if here is None:
            return None
        game = self.game_scenario
        if game.observed:
            return first.origin, (float(game.ship_x), float(game.ship_y))
        lx, ly = first._geo_last
        east, north = self.__dict__.get("_set_run_m", (0.0, 0.0))
        return here, (lx + east, ly + north)

    def first_hull_gone(self) -> None:
        """Called once, at the moment the game's first hull goes from the sea for good: the plane
        the weather is kept on stands from here where she last laid it, so that no ship's weather
        jumps as she goes nor slides after (carried fault 573). Nothing where there is no plane."""
        pair = self._plane_pair()
        if pair is not None:
            self._plane_kept = pair

    def _place_of_weather(self, x_km: float, y_km: float) -> Position | None:
        """The place on the sphere of a point of the weather's plane: `weather_plane` the other
        way about, for the coast the weather asks after."""
        pair = self._plane_pair()
        if pair is None:
            return self.place_of_plane(x_km * 1000.0, y_km * 1000.0)  # the World being made
        here, (lx, ly) = pair
        return here.advanced(x_km * 1000.0 - lx, y_km * 1000.0 - ly)

    def _coast_of_plane(self, x_km: float, y_km: float) -> tuple[float, float] | None:
        """The weather's coast hook (spec M5 §11; W §1.4): for a point of the systems'
        plane, the distance to the nearest coast in kilometres and the bearing toward it
        in degrees, from the chart's distance field; None where the chart has no field.
        The point is placed from the ship's own position (package 37d), so the coast's
        distance at the ship is the chart's at her position."""
        if self.chart is None:
            return None
        pos = self._place_of_weather(x_km, y_km)
        if pos is None:
            return None
        found = self.chart.coast_distance(pos)  # the field alone: microseconds, no name
        if found is None:
            return None
        return found[0] / 1000.0, found[1]

    def _coast_trend_of_plane(self, x_km: float, y_km: float) -> tuple[float, float] | None:
        """The weather's second coast hook (package 37d; W §1.4): for a point of the
        systems' plane, the bearing toward the land as a whole in degrees and how steeply
        the shore's distance rises to seaward there (0 to 1), from the chart's distance
        field differenced over a baseline of kilometres (`chart.Chart.coast_trend`); None
        where the chart has no field. Read only while a sea breeze blows."""
        if self.chart is None:
            return None
        pos = self._place_of_weather(x_km, y_km)
        if pos is None:
            return None
        from freesail.world.weather import SEA_BREEZE_TREND_KM

        return self.chart.coast_trend(pos, SEA_BREEZE_TREND_KM * 1000.0)

    def _tick_chart(self) -> None:
        """Every tick the grounding check (spec M5 §11: short-circuited by the tile's
        minimum depth against the draught, the highest tide and a margin; otherwise the
        keel's cells at bow and stern); once a game minute the lookout (§12)."""
        pos = self._position
        if pos is None:
            return
        # the grounding and its consequences (spec M5 §18, package 34): the tide under
        # the keel and the charted dangers by name
        self.ground.tick()
        self._aground = self.ground.aground
        if self.at_anchor:
            self._tick_anchors()
        if self.lookout is not None and self.clock.ship_time.second == 0:
            for severity, kind, text, data in self.lookout.look(self.own):
                self.record(severity, kind, text, data=data)
        elif self.lookout is not None:
            # a sail's guns run out between the looks (package 136, `Lookout.between_looks`)
            for severity, kind, text, data in self.lookout.between_looks(self.own):
                self.record(severity, kind, text, data=data)

    def _tick_vessels(self) -> None:
        """The other sail (spec M5 §25, package 36): every far-detail vessel once a game
        minute, at the roll-up's cadence and no oftener; a near-detail one every second;
        both before the lookout looks (`_tick_chart`). The lines their own events make
        (a letter brought alongside, a stranger within hail) are recorded here."""
        business = getattr(self, "business", None)
        if business is not None and self._position is not None:
            if self.clock.ship_time.second == 0:
                business.tick()  # the draw and the ships beyond the edge (package 43b)
        # the followed hull's own vessel brought up to her truth (package 84, step 7), the
        # other hulls and the brains reading her from the sea as they read any sail
        own = self.vessels.player_shadow(self)
        # the followed hull's far body brought up to her truth too, where she is another hull
        # than the first (package 60, the design's §9.2: under `--ship`, and the player's
        # ship after a change of ship, it was left where she had been)
        body = self.own.__dict__.get("vessel") if self.own is not self.__dict__["_own"] else None
        if body is not None and body is not own and not body.done and self._position is not None:
            from freesail.world.crews import mirror

            mirror(body, self.own, self.clock.ship_time.second == 0)
        first = self.__dict__["_own"]
        if self.own is first and self.clock.ship_time.second == 0:
            # she is the hull followed, foundered, and he ashore: she goes (`crews._left`)
            from freesail.world.crews import first_hull_goes_when_left

            first_hull_goes_when_left(self)
        if self.own is not first:
            # the director's sample where the game's first hull is gone and has no second of
            # her own (carried fault 583, piece (a)): asked here, before the gates below,
            # which a sea with no other sail and no crewed ship does not pass
            self.vessels._director_in_a_hull_gone(self, first)
        if self._position is None or not any(v is not own for v in self.vessels.vessels):
            return
        if getattr(self.vessels, "crewed_ids", ()):
            # the crewed ships beside her, each a World of her own (package 43)
            self.vessels.tick_crews(self)
        lines = self.vessels.tick_near(self)
        if self.clock.ship_time.second == 0:
            lines = lines + self.vessels.tick(self)
        for severity, kind, text, data in lines:
            self.record(severity, kind, text, data=data)

    # -- the world-order channel (spec M5 §26; package 36) -----------------------------

    def world_order(self, text: str, source: str = "the harness", by: str = "") -> Event:
        """A world order from outside the scenario (the lead's test harness; the owner's
        live order; the director of milestone 7b): journaled in `inputs` at this tick with
        its source, so that a replay gives it again, then carried out and logged at the
        driver's mark. Given while a station acts (the director's, package 50) it is the
        station's act (`core.acts`, journaled as one and given again by a replay by the
        acts; a replay by the transcript gives it again through the tool), never an
        input, as a station's orders to the ship are."""
        text = " ".join(str(text).split())
        if self.fault is not None:
            return fault_mod.refused(self, text, "driver")  # as an order to the ship is
        if acts.capturing(self):
            acts.record(
                self, acts.acting_station(self), "world_order", {"text": text, "source": source}
            )
            with acts.aside(self):
                # what the order writes (the carpenter's report, the driver's line) is the
                # order's own, given again by the act, as a station's order's lines are
                return self._apply_world_order(text, source, by)
        entry: dict[str, Any] = {
            "tick": self.clock.tick,
            "world_order": text,
            "source": str(source),
        }
        if by:
            entry["by"] = str(by)  # the purview the order is given under (package 84, step 10)
        self.inputs.append(entry)
        return self._apply_world_order(text, source, by)

    def _apply_world_order(self, text: str, source: str, by: str = "") -> Event:
        """**A world order runs whole or not at all** (package 118, item 2): the one door
        every world order goes through (the director's, the owner's live order, the
        scenario's, an act given again). The order is tried first on a copy of the world
        (the checkpoint's own pickling, `core.replay.trial_copy`), and performed on the
        world itself only where the copy did it: one refused there is refused in its own
        words, and one that failed inside (any error, not the channel's refusal) is
        answered "failed" in words, the world as it was; either way it is in the record
        (`world_orders`, the driver's line). Before it, an order that failed part-way left
        its first half done and no record of it (a passenger brought aboard, then the
        station's binding raised). A world that is itself a copy (the dry run's, the
        trial's) performs the order directly. A save written before this door replays its
        orders by the door it was played under (`world_order_door_from`)."""
        if self.clock.tick < int(self.__dict__.get("world_order_door_from") or 0):
            return self._apply_world_order_before_118(text, source, by)
        from freesail.world import orders as world_orders

        channel = ""
        try:
            order = world_orders.parse(text)
            channel = order.channel
            if by:
                order = world_orders.WorldOrder(order.channel, order.text, order.reason, str(by))
        except world_orders.WorldOrderError as e:
            return self._world_order_record(
                text, source, channel, f"not carried out: {str(e).rstrip('.')}", {}, "refused"
            )
        if channel == "court":
            # the world's own rule before the order (the lead's list of 2026-11-19): a court
            # whose accused is dead or gone is dissolved at the next minute or at the next
            # form that names the court, the form refused after it; that is the court's own
            # doing and not the order's, so it is done here, on the world itself, and does not
            # hang on the order being done on the copy
            from freesail.world.court import dissolve_if_gone

            dissolve_if_gone(self)
        if not self.__dict__.get("dry_run"):
            from freesail.core.replay import trial_copy

            trial = trial_copy(self)
            if trial is not None:
                words, data, result = _performed(trial, order)
                if result != "done":
                    # refused or failed on the copy: the world itself is not touched
                    return self._world_order_record(text, source, channel, words, {}, result)
        words, data, result = _performed(self, order)
        if result == "failed" and not self.__dict__.get("dry_run"):
            # failed on the world itself, after the copy did it or where none could be made:
            # what it had done by then stands, and the record says so (the reader of
            # 2026-11-19: never "nothing of it was done" where something may have been)
            words = FAILED_PART_WORDS + words.removeprefix(FAILED_WORDS)
        return self._world_order_record(text, source, channel, words, data, result)

    def _world_order_record(
        self,
        text: str,
        source: str,
        channel: str,
        words: str,
        data: dict[str, Any],
        result: str,
    ) -> Event:
        self.world_orders.append(
            {
                "tick": self.clock.tick,
                "source": str(source),
                "order": text,
                "result": result,
                "words": words,
            }
        )
        return self.record(
            Severity.ROUTINE,
            "world.order",
            f"World order ({source}): {words}.",
            actor="driver",
            data={"order": text, "source": str(source), "channel": channel, "result": result}
            | data,
        )

    def _apply_world_order_before_118(self, text: str, source: str, by: str = "") -> Event:
        """The door as it was before package 118, for the orders of a save written under it
        (a replay's): the order performed on the world itself, and an error that is not the
        channel's refusal raised out of it with its first half done and nothing recorded,
        as the play had it (the replay passes it by, `core.replay`)."""
        from freesail.world import orders as world_orders

        channel = ""
        try:
            order = world_orders.parse(text)
            channel = order.channel
            if by:
                order = world_orders.WorldOrder(order.channel, order.text, order.reason, str(by))
            words, data = world_orders.apply(self, order)
            result = "done"
        except world_orders.WorldOrderError as e:
            words, data, result = f"not carried out: {str(e).rstrip('.')}", {}, "refused"
        return self._world_order_record(text, source, channel, words, data, result)

    def _tick_world_orders(self) -> None:
        """The scenario's world orders due at this tick, in their order (a function of
        the scenario, applied again by a replay, as the standing orders' firings are)."""
        while (
            self._scenario_order_i < len(self._scenario_orders)
            and self._scenario_orders[self._scenario_order_i][0] <= self.clock.tick
        ):
            _, text = self._scenario_orders[self._scenario_order_i]
            self._scenario_order_i += 1
            self._apply_world_order(text, "the scenario")

    def _bells_struck(self) -> int | None:
        """The bells struck this tick for the current hull, once: the clock is one (package
        84, step 6) and each hull strikes her own bell, so the once-a-tick guard the clock
        kept is hers (`Hull._bell_said`); before it each World's clock guarded its own."""
        own = self.own
        tick = self.clock.tick
        if own.__dict__.get("_bell_said", -1) == tick:
            return None
        bells = self.clock.bells_struck()
        if bells is not None:
            own._bell_said = tick
        return bells

    def _place_by_account(self) -> tuple[float, float]:
        """Where her own people have her, as the page is served it (`reckoning`): her latitude and
        the degrees she has made east of the start meridian, by the account brought up to now; an
        observer's own place, which is served as it is; and with no account kept, the scenario's
        own place. Read-only."""
        start = self.origin
        if start is None:
            return self.scenario.latitude_deg, 0.0
        nav = getattr(self, "navigation", None)
        at = self._position if self.is_observer else nav.account_now() if nav is not None else None
        if at is None:
            return start.lat_deg, 0.0
        return at.lat_deg, (at.lon_deg - start.lon_deg + 180.0) % 360.0 - 180.0

    def _sun_worked(self) -> tuple[datetime, int, float]:
        """The sun to serve the view now: the moment of the clock's last whole minute, and the
        sun's bearing and altitude then (`sun.Sun.served_to_her`): from her place on this tick
        while somebody aboard can see it, and else from the place by her own account, one fixed
        value by night; hidden by the rule that refuses the noon sight."""
        from freesail.world.sights import sky_allows

        when = self.clock.ship_time
        hidden = not sky_allows(self.conditions)[0]
        by_account = self._place_by_account()
        return (
            served_moment(when),
            *self._sun_now().served_to_her(when, self.sun_x, by_account, hidden=hidden),
        )

    def sun_served(self) -> dict[str, Any]:
        """The sun as the view is served it: its true bearing from her and its altitude, in
        degrees, as worked on the tick its minute began (`_tick_sun`); worked here, and not
        kept, only where none was worked for this minute (a checkpoint written before it was
        kept). Read-only."""
        kept = getattr(self, "_sun_served", None)
        if kept is None or kept[0] != served_moment(self.clock.ship_time):
            kept = self._sun_worked()
        return {"bearing_deg": kept[1], "altitude_deg": kept[2]}

    def _tick_sun(self) -> None:
        kept = getattr(self, "_sun_served", None)
        if kept is None or kept[0] != served_moment(self.clock.ship_time):
            self._sun_served = self._sun_worked()
        phase = self.daylight
        was = self._daylight
        # her colours by the hour (package 135, step 3; the lead's ruling 3, and nudge 244)
        from freesail.world import signals as S

        if phase != was:
            self._daylight = phase
            rising = None
            if was == DAY and phase != DAY:
                self.record(Severity.NOTABLE, "sun.set", "Sunset.", data={"daylight": phase})
                rising = False
            elif phase == DAY and was != DAY:
                self.record(Severity.NOTABLE, "sun.rise", "Sunrise.", data={"daylight": phase})
                rising = True
            if rising is not None:
                self._colours_hour(S.colours_by_the_hour(self, rising))
        # those the sun left flying while she was at quarters, down once that is over
        self._colours_hour(S.colours_after_quarters(self, phase))

    def _colours_hour(self, words: str | None) -> None:
        """The colours' line by the hour in the log, where the sun moved them."""
        if words:
            from freesail.world.signals import player_locker

            state = player_locker(self).colours.state
            self.record(Severity.ROUTINE, "colours.hour", words, data={"state": state})

    # -- the weather (spec M5 §2, §3, §5) ------------------------------------------

    def weather_of(self, hull: Any) -> Any:
        """The sky, the weather and the visibility of the place where a hull is (carried faults
        568 and 574): one answer for every hull, followed or not, awake or asleep. The sky pinned
        by the scenario (package 33a) is laid over the systems' words; it is the game's, and read
        from the game's first hull, which keeps the scenario: every other hull's pins none, and a
        fog was gone for every ship on the sea when the captain went down into his boat. Where
        the game keeps no systems, the conditions of the hull followed."""
        if self.systems is None:
            return (self.hulls.get(self.followed) or self.players).conditions
        return self._sky_at(hull.ship_x_km, hull.ship_y_km)

    def air_of(self, vessel: Any) -> tuple[Any, str]:
        """The weather, and day, twilight or night, at a ship's own place, for one who looks from
        her or at her (carried fault 575): (conditions, daylight). Worked once for each in a second
        of the game's, and kept beside the World, for no save holds it; asked between two seconds
        it is worked and not kept, so that a question from outside changes nothing."""
        pos = getattr(vessel, "position", None)
        tick, kept = _AIR.get(self, (-1, {}))
        if tick != self.clock.tick or "_in_a_second" not in self.__dict__:
            kept = {}
            _AIR[self] = (self.clock.tick, kept)
        had = kept.get(vessel.id)
        # the same position is the same place: one is frozen, and a ship that moves has another
        if had is not None and had[0] is pos:
            return had[1]
        plane = self.weather_plane(pos) if pos is not None else None
        if plane is None:
            watched = self.hulls.get(self.followed) or self.players
            return watched.conditions, str(watched.daylight)
        x, y = plane
        sky = self.weather_of(None) if self.systems is None else self._sky_at(x / 1e3, y / 1e3)
        air = sky, str(Sun(pos.lat_deg).phase(self.clock.ship_time, x))
        kept[vessel.id] = pos, air
        return air

    def _sky_at(self, x_km: float, y_km: float) -> Any:
        """The systems' sky at a point of the weather's plane, with the scenario's pin over it."""
        now = self.systems.conditions_at(x_km, y_km, self.clock.ship_time)
        pinned = {
            k: str(v)
            for k, v in (self.game_scenario.sky or {}).items()
            if k in ("sky", "weather", "visibility") and v is not None
        }
        return replace(now, **pinned) if pinned else now

    def _observe_weather(self, first: bool = False) -> None:
        """Once a minute: the sky and the weather at the ship from the systems, the glass
        read into the ship's record, the wind's air mass set from the sector (when the
        systems drive the wind)."""
        t = self.clock.ship_time
        if getattr(self, "_position", None) is not None:
            # nothing on the plane, and nothing at the first look, which comes before her
            # position is set (she is at her start, whose box the systems were seeded from)
            self._locate_the_weather()
        self.conditions = self.weather_of(self.own)
        if self.glass is not None:
            # the mercury pumps with the ship's motion (spec M5 §4)
            pumping = self.motion.pumping if self.motion is not None else 1.0
            self.glass.read(self.conditions.pressure_hpa, t, pumping)
        if self.weather is None and not first:
            self.wind.air_mass = self.conditions.air_mass
        if first:
            self._last_conditions = self.conditions
            if self.glass is not None:
                self.glass.mark_watch()  # the reference for the first change of the watch

    def _locate_the_weather(self) -> None:
        """The climatology's box and the point the next system is drawn about (package 38): a
        ship's place, and never that of whoever is watched, or two minutes' `follow` of a ship a
        thousand kilometres off would drop the systems about the player's own for good. The
        player's own ship's; in an observed world, which has none, that of the ship nearest the
        point they are drawn about now, so that it goes along with her and no ship put into the
        world far away moves it; with no ship on the sea it stays."""
        if not self.game_scenario.observed:
            his = self.players
            pos = his.position
            if pos is not None:
                self.systems.locate(pos.lat_deg, pos.lon_deg, his.ship_x_km, his.ship_y_km)
            return
        cx, cy = self.systems.centre_km
        near = None
        for v in self.sea_vessels.vessels:
            plane = None if v.done or v.position is None else self.weather_plane(v.position)
            if plane is not None:
                x, y = plane[0] / 1000.0, plane[1] / 1000.0
                off = math.hypot(x - cx, y - cy)
                if near is None or off < near[0]:
                    near = (off, v.position, x, y)
        if near is not None:
            self.systems.locate(near[1].lat_deg, near[1].lon_deg, near[2], near[3])

    def _say_the_fog(self, now: Any, was: Any) -> None:
        """The fog's sight closing or opening, said a step at a time from the sight the log
        last said of it (`_fog_said`). A step is put off within `FOG_LINE_QUIET_S` of a step
        the other way, or of the same words (the lead's list, B3: off Ushant "The fog is
        thickening." and a minute later "The fog is thinning."), and said when the quiet is
        over if the sight is not back where the log left it: the sight is read as it is, and
        the log says the fog's turn once it has held."""
        from freesail.world.weather import FOG_LINE_QUIET_S, FOG_LINES, VISIBILITY_NM

        said = self._fog_said
        if said is not None and len(said) < 4:  # a mark from before it kept the sight
            said = (*said, was.visibility)
        last = str(said[3]) if said is not None else str(was.visibility)
        if last not in VISIBILITY_NM or now.visibility == last:
            return
        thicker = VISIBILITY_NM[now.visibility] < VISIBILITY_NM[last]
        # notable where the sight a ship is handled by has changed: shut in thick, or first
        # opening from a cable; the steps between are routine
        key = (
            ("thick" if now.visibility == "a cable" else "thickening")
            if thicker
            else ("clearing" if last == "a cable" else "thinning")
        )
        if (
            said is not None
            and self.clock.tick - int(said[0]) < FOG_LINE_QUIET_S
            and (bool(said[1]) != thicker or said[2] == key)
        ):
            return  # put off: said when the quiet is over, if it has held
        self._fog_said = (self.clock.tick, thicker, key, now.visibility)
        self.record(
            Severity.NOTABLE if key in ("thick", "clearing") else Severity.ROUTINE,
            "weather.fog",
            FOG_LINES[key],
            data={
                "weather": now.weather,
                "visibility": now.visibility,
                "was": last,
                "fog": float(getattr(now, "fog", 0.0)),
            },
        )

    def _tick_weather(self) -> None:
        """The minute's weather lines: the sky and the weather when they change, the
        hour's line with the glass, and at the watch's change the glass's fall or rise
        since the watch before (spec M5 §5). No line names a front or a centre."""
        self._observe_weather()
        t = self.clock.ship_time
        now = self.conditions
        self._say_the_weathers_change()
        if t.minute != 0:
            return
        hour = units.WATCHES
        watch_change = any(t.hour == start for start, _, _ in hour)
        signs = f", {now.signs}" if now.signs else ""
        text = f"{now.sky.capitalize()}{signs}, {now.weather}"
        data: dict[str, Any] = {
            "sky": now.sky,
            "signs": now.signs,
            "weather": now.weather,
            "visibility": now.visibility,
        }
        if self.glass is not None and self.glass.reading_in is not None:
            reading = self.glass.reading_in
            data["glass_in"] = reading
            data["change_in"] = self.glass.change_over(1.0)
            text += f"; the glass {reading:.2f}"
            if watch_change:
                change = self.glass.mark_watch()
                data["since_watch_in"] = change
                if change is not None:
                    since = units.watch_of(t - timedelta(minutes=1))[1].lower()
                    text += f", {_hundredths(change)} since the {since}"
        if self.sea is not None:
            # the sea by the hour (spec M5 §4), for the roll-up
            data["sea"] = self.sea.words
            data["motion"] = self.motion.words
            text += f"; {self.sea.words}, {self.motion.words}"
        self.record(Severity.ROUTINE, "weather.hour", text + ".", data=data)

    def _say_the_weathers_change(self) -> None:
        """The sky and the weather at her, each said as it changes, and the fog's steps."""
        from freesail.world.weather import FOG_LINES, VISIBILITY_NM, WEATHER_LINES

        now, was = self.conditions, self._last_conditions
        if was is not None and now.sky != was.sky:
            signs = f", {now.signs}" if now.signs else ""
            self.record(
                Severity.ROUTINE,
                "weather.sky",
                f"The sky {now.sky}{signs}.",
                data={"sky": now.sky, "signs": now.signs, "visibility": now.visibility},
            )
        if was is not None and now.weather != was.weather:
            text = WEATHER_LINES.get((was.weather, now.weather)) or WEATHER_LINES[now.weather]
            if now.weather == "fog" and 0.0 < float(getattr(now, "fog", 0.0)) < 1.0:
                text = FOG_LINES["settling"]  # it comes on by degrees
            elif was.weather == "fog" and now.weather != "fine":
                # gone into other weather (behind a front): it lifted, and the weather said
                text = f"{WEATHER_LINES[('fog', 'fine')]} {text}"
            # the sight the log last said of a fog: as it settles, and none once it is gone
            self._fog_said = (
                (self.clock.tick, True, "settling", now.visibility)
                if now.weather == "fog"
                else None
            )
            self.record(
                Severity.NOTABLE if now.weather == "fog" else Severity.ROUTINE,
                "weather.change",
                text,
                data={"weather": now.weather, "was": was.weather, "visibility": now.visibility},
            )
        elif was is not None and now.weather == "fog" and now.visibility in VISIBILITY_NM:
            self._say_the_fog(now, was)
        self._last_conditions = now

    # -- the sea and the motion (spec M5 §4) --------------------------------------

    def _tick_sea(self) -> None:
        """Once a minute: the sea raised by the wind's ten-minute mean, and a line when
        its words change; the motion's words likewise."""
        record = self.wind_record
        mean = record.mean_speed()
        mean_from = record.mean_from()
        if mean is None or mean_from is None:
            mean, mean_from = self.wind.base_speed, self.wind.base_direction
        self.sea.tick(self.clock.ship_time, mean, mean_from)
        words = self.sea.words
        if words != self._last_sea_words:
            reading = self.sea.reading()
            rising = reading.height_m > self._last_sea_height
            self.record(
                Severity.ROUTINE,
                "sea.change",
                _sea_line(words, rising, reading.confused),
                data={"sea": words, "state": reading.state, "height_m": round(reading.height_m, 2)},
            )
            self._last_sea_words = words
        self._last_sea_height = self.sea.reading().height_m

    def _tick_motion(self) -> None:
        """Every tick: the motion toward what the sea gives on her heading; a line when
        its words have changed and held for MOTION_WORDS_HOLD_S (a roll hovering about a
        word's threshold is not a line every minute)."""
        self.motion.tick(1.0, self.sea, self.ship.heading)
        if self.clock.ship_time.second != 0:
            return
        words = self.motion.words
        if words == self._last_motion_words:
            self._motion_pending = None
            return
        if self._motion_pending is None or self._motion_pending[0] != words:
            self._motion_pending = (words, self.clock.tick)
        if self.clock.tick - self._motion_pending[1] >= MOTION_WORDS_HOLD_S:
            self._motion_pending = None
            reading = self.motion.reading()
            self.record(
                Severity.ROUTINE,
                "motion.change",
                _motion_line(words),
                data={
                    "motion": words,
                    "state": reading.state,
                    "roll_deg": round(reading.roll_deg, 1),
                    "pitch_deg": round(reading.pitch_deg, 1),
                },
            )
            self._last_motion_words = words

    def _log_squall(self) -> None:
        """A squall (spec M5 §3): notable at its start, with its veer and its wind, and at
        its end."""
        wind = self.wind
        kn = units.ms_to_knots(wind.effective_speed)
        if wind.squall_started:
            points = units.rad_to_points(wind.squall_veer)
            n = round(points)
            self.record(
                Severity.NOTABLE,
                "weather.squall",
                f"A squall: the wind veers {'a point' if n == 1 else f'{n} points'} to "
                f"{units.point_name(wind.direction_from)} and freshens to {kn:.0f} knots, "
                f"with rain.",
                data={
                    "factor": wind.squall_factor,
                    "veer_points": round(points, 2),
                    "knots": round(kn),
                    "mean_kn": round(units.ms_to_knots(self.wind_record.mean_speed() or 0.0), 1),
                    "air_mass": wind.air_mass,
                },
            )
        else:
            self.record(
                Severity.NOTABLE,
                "weather.squall_over",
                f"The squall passed; the wind {units.point_name(wind.direction_from)}, "
                f"{kn:.0f} knots.",
                data={"knots": round(kn)},
            )

    # -- readings ------------------------------------------------------------

    @property
    def readings(self) -> Any:
        """The readings registry's view of this world now (`freesail.api.readings`).

        Cached per tick and per order: the key is the tick and the log's length, since an
        order can change a line's state at once and every order writes a log line. The
        standing orders' runtime takes one view for a whole pass; the snapshot and an
        agent's `readings()` read the same one.
        """
        from freesail.api.readings import REGISTRY

        key = (self.clock.tick, len(self.log))
        if self._readings_key != key:
            # every hull's view reads her façade (package 84, step 6, for another hull's;
            # package 97 for the followed hull's, whose view over the World read the running
            # hull's fields when it was read inside another hull's block): a view is read
            # after the block that made it, whichever hull is current then
            self._readings_view = REGISTRY.at(self.own)
            self._readings_key = key
        return self._readings_view

    # -- orders --------------------------------------------------------------

    def is_station(self, actor: str) -> bool:
        """Whether `actor` is a station's of this game (package 138, carried fault 148): one
        a harness of any of its hulls holds or has held, or one its stations' acts name (in
        play as they are journaled, in a replay as they are given). The game's own fact,
        asked of the World the order is given to: before it a set kept for the whole process
        decided, which held a station any game of the process had
        built and none a replay gave orders for by its acts before it built it, and a game
        loaded from an older save and saved again journaled a visitor's every order as a
        player's input beside his act, and gave it twice at the next load."""
        from freesail.agents.harness import harnesses_of
        from freesail.world.hulls import world_of

        game = world_of(self)
        known = station_titles(game)
        if actor in known:
            return True
        held = [h for _hull, h in harnesses_of(game)]
        # the player's seat at a station is the station's too (its actor the station's with
        # the seat's word after it, journaled as the player's: `agents.seat`), as it was in
        # the set for the whole process; the needs ask it of a seated player's eating (my
        # reader's must: a player seated where no model sits could no longer eat or sleep)
        for hull in [game, *(game.__dict__.get("hulls") or {}).values()]:
            seat = getattr(hull, "player_seat", None)
            if seat is not None:
                held.append(seat)
        for h in held:
            title = getattr(getattr(h, "station", None), "title", None)
            if title:
                known.add(str(title))
        return actor in known

    def submit(
        self, text: str, actor: str = "captain", said: str | None = None, routine: bool = False
    ) -> Event:
        """An order to the current hull: the grammar's at full detail; for a hull asleep
        (package 84, steps 4 and 6) the plan layer's (`crews.submit_far`: the far orders on
        her body, the acts that want no physics through the grammar, the rest refused)."""
        own = self.own
        if self.fault is not None:
            return fault_mod.refused(self, text, actor)  # a tick left part-way: no order
        if not self.is_followed and not getattr(own, "awake", True):
            from freesail.world.crews import submit_far

            text = " ".join(text.split())
            if acts.capturing(self) and self.is_station(actor):
                # a station's order on a sleeping hull, journaled as its act (package 42)
                # before the plan layer takes it, so that a replay gives it to her again
                # (package 84, step 8: before this the far road passed the journal by)
                return acts.order(self, text, actor, said, routine)
            return submit_far(own, text, actor, said, routine)
        return self._submit_awake(text, actor=actor, said=said, routine=routine)

    def _submit_awake(
        self, text: str, actor: str = "captain", said: str | None = None, routine: bool = False
    ) -> Event:
        """Apply an order now, at the current tick. Journal it if accepted.

        A standing order's firing comes with the actor "standing order 'x'" (spec M4 §4):
        it is logged as "By standing order 'x': ..." (`said`, notable) and not journaled,
        since firings are a deterministic function of the seed and the journal. A firing
        on a cadence (`every glass then trim the sheets`, `... sound the well`) is the
        watch's routine work and its line is routine (`routine=True`, the standing runtime
        for an `every` trigger; the lead, 2026-09-30, after package 32e's tending routine
        put fifty-seven notable lines in a day): it stays in the log and the hourly roll-up
        and does not wake a watcher standing by. A query (a kind beginning `query.`, such
        as the book's listing) is answered in the log and not journaled either.
        """
        text = " ".join(text.split())
        if acts.capturing(self) and self.is_station(actor):
            # a station's order, journaled as its act and then given (package 42)
            return acts.order(self, text, actor, said, routine)
        # a firing's order, or a rules-based captain's judgement (package 40): logged as
        # the rule's and not journaled, a deterministic function of the seed and the journal
        standing = actor.startswith(RULE_ACTOR_PREFIXES)
        # an agent's station's order (package 37, the officer of the watch): given through
        # `World.submit` with the station's actor and refused by the same grammar, but not
        # journaled, since its replies are its harness's transcript and a replay gives
        # them again at their ticks (spec M4 §11; `freesail.agents.harness`)
        station = not standing and self.is_station(actor)
        if not standing and not station:
            if actor == "captain":
                from freesail.world.reports import answer_at_the_prompt

                text = answer_at_the_prompt(self, text)  # "aye", with an officer's question up
            for held in list((getattr(self, "agents", None) or {}).values()):
                held.note_who_is_there()  # before the order that may give one of them the deck
            entry: dict[str, Any] = {"tick": self.clock.tick, "actor": actor, "order": text}
            if not self.is_followed:
                entry["ship"] = self.own.id  # another hull's order (package 84, step 8)
            from freesail.world.ships import not_had_now

            passed_over = not_had_now()
            if passed_over is not None:
                # given with names the asker's deck has not had passed over (carried fault 175,
                # `api.sail_keys.as_of_no_ship`): kept with the order, for the replay to give
                # it so again
                entry[NOT_HAD] = dict(passed_over)
            self.inputs.append(entry)
        # whose order it is, for the lines that say so (package 37g, item 10: all hands
        # called by the officer of the watch were logged "by the captain's order"): kept
        # on the ship while the order is carried out and no longer (`orders.crew.
        # whose_order`), so it is never in a save or a checkpoint
        extra = getattr(self.ship, "extra", None)
        # what is given after counts from here, for a station's order alone (carried fault 368)
        runner = extra.get("evolutions") if station and isinstance(extra, dict) else None
        given = runner.orders_given() if runner is not None else 0
        if isinstance(extra, dict):
            extra[ORDER_ACTOR] = actor
            # and whether a station of this game gives it, the player's seat at one with it
            extra[ORDER_BY_STATION] = self.is_station(actor.split(" (", 1)[0])
        needs = getattr(self, "needs", None)
        if needs is not None and not standing:
            # the player who gives an order is awake (package 54): it wakes him where his
            # needs had him asleep; nothing of it is written
            if needs.heard_order(actor) and isinstance(extra, dict):
                extra[FROM_HIS_COT] = True
        try:
            try:
                if self.is_observer:
                    # the observer's hull (package 82, item 1): no ship to give it to
                    raise OrderError(NO_SHIP_FOLLOWED)
                try:
                    kind, log_text, data = self.ship.handle_order(text)
                except NoReadingOfTheWind:
                    # `trim sails` at a game's first tick (package 133, carried fault 39): the
                    # deck reads the wind and the order is given again; refused as it was
                    # where there is none to read
                    if not self._first_reading_of_the_wind():
                        raise
                    kind, log_text, data = self.ship.handle_order(text)
            finally:
                if isinstance(extra, dict):
                    extra.pop(ORDER_ACTOR, None)
                    extra.pop(ORDER_BY_STATION, None)
                    extra.pop(FROM_HIS_COT, None)
        except OrderError as e:
            head = f"{actor[0].upper()}{actor[1:]}: order" if standing else "Order"
            runtime = self.standing
            if standing and runtime is not None and not runtime.say_refused(text, str(e)):
                # a standing order's order refused as it was at its last firing: said
                # once a watch for each reason, not once a firing (package 37f); the
                # refusal goes back to the runtime all the same, unlogged
                return Event(
                    tick=self.clock.tick,
                    ship_time=self.clock.ship_time,
                    severity=Severity.ROUTINE,
                    kind="order.rejected",
                    text=f"{head} not carried out ({text!r}): {e}",
                    actor=actor,
                    data={"order": text, "reason": str(e), "unsaid": True},
                )
            return self.record(
                Severity.ROUTINE,
                "order.rejected",
                f"{head} not carried out ({text!r}): {e}",
                actor=actor,
                # the things a refusal named apart, where it named some (package 109:
                # `free.Several`), for 'the first' and 'the other' said after it
                data={"order": text, "reason": str(e), **(getattr(e, "data", None) or {})},
            )
        if kind in UNLOGGED_KINDS:
            # a reading for the one who asked and for nobody else (package 40b: the
            # master's slate), answered and not written in the log
            return Event(
                tick=self.clock.tick,
                ship_time=self.clock.ship_time,
                severity=Severity.ROUTINE,
                kind=kind,
                text=log_text,
                actor=actor,
                data=data,
                station=station,
            )
        if kind.startswith("query."):
            return self.record(Severity.ROUTINE, kind, log_text, actor=actor, data=data)
        if not standing and not station:
            self.journal.append((self.clock.tick, actor, text))
        if runner is not None:
            # a station told that its order waits for hands is told when they come to it, in
            # play and by whatever road the game is loaded (`Runner.hands_for`)
            name = actor.removeprefix("the ")
            held = (self.agents or {}).get(name)
            if held is not None:
                runner.hands_for(self.ship, given, (name, held.agent.seatings))
        if not standing and actor != "captain":
            from freesail.world.reports import leave_used

            leave_used(self, actor, text)  # what the captain's plain yes was for, once
        # the order as the log says it (package 100): a letter's words are its reader's, so
        # an order that writes one is said without them (`free.write`); the journal keeps it
        # whole, for the replay
        shown = str(data.pop(ORDER_AS_SAID, "") or text)
        then = data.pop(THEN_LINES, None) or ()
        accepted = self.record(
            Severity.NOTABLE if standing and not routine else Severity.ROUTINE,
            "order.accepted",
            f"{said}." if said else f"Order: {shown}.",
            actor=actor,
            data={"order": shown},
        )
        captain = getattr(self, "captain", None)
        if (
            captain is not None
            and actor == "captain"
            and not kind.startswith(("agent.", "seat.", "query.", "free."))
            and kind != "person.spoke"
            and self._hand_on_her(actor)
        ):
            # the player's hand on an intent scenario (decision 41; package 40c): an order
            # of the ship's at the prompt, not a station's sentence nor a reading, and the
            # rules-based captain stands aside until 'captain: carry on'; a free line
            # (package 53b) is a person's own and no order of the ship's, and so is a word
            # said, on any hull (`person.spoke`; the lead's word of 2026-11-10); nor are the
            # words of a captive or a visitor aboard a hull that is not his (package 74)
            captain.player_hand(text)
        if kind == "evolution.started" and not data.get("failed"):
            # the evolution runner writes its own "started" line; avoid saying it twice
            self._after_order()
            return accepted
        # notable by its kind, or because the order's own result says so (package 37d: a
        # fix that moved the account more than a mile; `data["notable"]`)
        notable = kind in NOTABLE_ORDER_KINDS or bool(data.get("notable"))
        severity = Severity.NOTABLE if notable else Severity.ROUTINE
        event = self.record(severity, kind, log_text, actor=actor, data=data)
        for line_severity, line_kind, line_text, line_data in then:
            # the lines that follow the order's own (package 100: a letter's words shown its
            # reader after the line that says he read it)
            self.record(line_severity, line_kind, line_text, actor=actor, data=line_data)
        self._after_order()
        return event

    def _first_reading_of_the_wind(self) -> bool:
        """The deck's first reading of the wind, taken for an order that wants it before the
        first step of her motion has written one (`physics.hull.apparent_wind`, the wind on
        deck less her way; the first tick's own reading replaces it). True if there is a
        wind to read. Nothing is read for a ship that has a reading already."""
        from freesail.physics.hull import apparent_wind

        dyn = getattr(self.ship, "dyn", None)
        if dyn is None or dyn.apparent_wind_angle != 0.0 or dyn.apparent_wind_speed != 0.0:
            return False
        water = self.ship.extra.get("water") or (0.0, 0.0)
        awa, aws = apparent_wind(self.ship, self.wind, (float(water[0]), float(water[1])))
        if aws <= 0.0:
            return False
        dyn.apparent_wind_angle, dyn.apparent_wind_speed = awa, aws
        return True

    def _hand_on_her(self, actor: str) -> bool:
        from freesail.world.movement import hand_on_her

        return hand_on_her(self, actor)

    def record_driver(
        self,
        severity: Severity | str,
        kind: str,
        text: str,
        data: dict[str, Any] | None = None,
    ) -> Event:
        """A line a driver writes into the log between ticks (a save, a file read, the
        compression eased on an alarm), with the actor "driver". Kept in `inputs`, so a
        replay writes it again at the same point and the digests agree."""
        sev = severity if isinstance(severity, Severity) else Severity(severity)
        line = {"severity": sev.value, "kind": kind, "text": text, "data": dict(data or {})}
        self.inputs.append({"tick": self.clock.tick, "line": line})
        return self.record(sev, kind, text, actor="driver", data=dict(data or {}))

    def _after_order(self) -> None:
        """An order was carried out and logged: the agents may act on it now (a question
        put by `ask` is answered on the tick it was asked, spec M4 §12)."""
        for agent in list(self.agents.values()):
            agent.on_order()

    def _log_wind_shift(self) -> None:
        """The `wind.shift` line: the ten-minute mean wind two points or more from where
        the log last put it, and held there `WIND_SHIFT_HOLD_S`; not during a squall,
        which has its own line; and not of a wind too light or too unsteady to have a
        direction (package 37f, `_wind_has_a_direction`). The words give the mean's point
        and strength."""
        mean_from = self.wind_record.mean_from()
        if mean_from is None:
            return
        shift = units.wrap_pi(mean_from - self._last_logged_wind_direction)
        if self.wind.in_squall:
            self._wind_shift_held_s = 0
            return
        if not self._wind_has_a_direction(mean_from, shift):
            return
        if abs(shift) >= self.WIND_SHIFT_LOG_THRESHOLD:
            self._wind_shift_held_s += 1
        else:
            self._wind_shift_held_s = 0
            return
        if self._wind_shift_held_s < self.WIND_SHIFT_HOLD_S:
            return
        self._wind_shift_held_s = 0
        mean_speed = self.wind_record.mean_speed() or self.wind.speed
        strength = units.describe_wind_strength(mean_speed)
        tick = self.clock.tick
        sense = 1 if shift > 0 else -1
        recent = [s for s in self._wind_shifts_said if tick - s[0] <= self.WIND_SWING_S]
        senses = [s[1] for s in recent] + [sense]
        turns = sum(1 for was, now in zip(senses, senses[1:], strict=False) if was != now)
        if turns >= 2:
            # the wind's second turn within the hour (it has veered, backed, and veers
            # again, or the other way about): it is unsteady, and that is said in place
            # of the shift
            self.wind_settled = False
            self._wind_unsettled_why = "swing"
            self._wind_swing_ref = mean_from
            self._wind_settling_s = 0
            self._wind_shifts_said = ()
            self.record(
                Severity.NOTABLE,
                "wind.variable",
                f"The wind unsteady, backing and veering about {units.point_name(mean_from)}, "
                f"{strength}.",
                data={"direction_from": mean_from, "mean_kn": _knots(mean_speed)},
            )
            self._last_logged_wind_direction = mean_from
            return
        self._wind_shifts_said = tuple(recent) + ((tick, sense),)
        self.record(
            Severity.NOTABLE,
            "wind.shift",
            f"Wind {'veered' if sense > 0 else 'backed'} to {units.point_name(mean_from)}, "
            f"{strength}.",
            data={"direction_from": mean_from, "shift": shift, "mean": True},
        )
        self._last_logged_wind_direction = mean_from

    def _wind_has_a_direction(self, mean_from: float, shift: float) -> bool:
        """Whether the wind is settled enough to have a shift logged (package 37f; see
        `WIND_SHIFT_FLOOR_KN`), keeping `wind_settled` and saying each change of it once:
        "Light and variable airs." as it falls light, and the wind's point and strength
        when it has settled again, from light airs or from swinging, which is then where
        the next shift is measured from."""
        mean_speed = self.wind_record.mean_speed() or 0.0
        light = units.ms_to_knots(mean_speed) < self.WIND_SHIFT_FLOOR_KN
        if self.wind_settled or self._wind_unsettled_why == "swing":
            # falling light, from a settled wind or from an unsteady one
            if light:
                self._wind_shift_held_s = 0
                self._wind_unsettled_s += 1
                if self._wind_unsettled_s >= self.WIND_LIGHT_HOLD_S:
                    self.wind_settled = False
                    self._wind_unsettled_why = "light"
                    self._wind_unsettled_s = self._wind_settling_s = 0
                    self._wind_shifts_said = ()
                    self.record(
                        Severity.NOTABLE,
                        "wind.variable",
                        "Light and variable airs.",
                        data={"mean_kn": _knots(mean_speed)},
                    )
                return False
            self._wind_unsettled_s = 0
            if self.wind_settled:
                return True
        if self._wind_unsettled_why == "swing":
            # unsteady: settled when the mean has stood within the shift's own two points
            # for `WIND_STEADY_S`
            ref = mean_from if self._wind_swing_ref is None else self._wind_swing_ref
            if abs(units.wrap_pi(mean_from - ref)) >= self.WIND_SHIFT_LOG_THRESHOLD:
                self._wind_swing_ref = mean_from
                self._wind_settling_s = 0
                return False
            self._wind_swing_ref = ref
            self._wind_settling_s += 1
            if self._wind_settling_s < self.WIND_STEADY_S:
                return False
        else:
            # light airs: settled when the mean has stood two knots above the floor, its
            # direction within a point of where the settling began, `WIND_SETTLE_S`
            # (package 58a: the hysteresis; a puff across the floor is not the wind back)
            band = self.WIND_SHIFT_FLOOR_KN + self.WIND_SETTLE_BAND_KN
            if units.ms_to_knots(mean_speed) < band:
                self._wind_settling_s = 0
                self._wind_settle_ref = None
                return False
            ref = self._wind_settle_ref
            if ref is None or abs(units.wrap_pi(mean_from - ref)) >= units.POINT:
                self._wind_settle_ref = mean_from
                self._wind_settling_s = 0
            self._wind_settling_s += 1
            if self._wind_settling_s < self.WIND_SETTLE_S:
                return False
        self._wind_settle_ref = None
        self.wind_settled = True
        self._wind_unsettled_why = ""
        self._wind_swing_ref = None
        self._wind_settling_s = self._wind_shift_held_s = 0
        self.record(
            Severity.NOTABLE,
            "wind.shift",
            f"The wind has settled at {units.point_name(mean_from)}, "
            f"{units.describe_wind_strength(mean_speed)}.",
            data={"direction_from": mean_from, "shift": shift, "mean": True, "settled": True},
        )
        self._last_logged_wind_direction = mean_from
        return False

    # -- time ----------------------------------------------------------------

    def _follow_weather(self) -> None:
        """The wind's base from the weather every tick: the systems moved and their
        surface wind at the ship, or the pinned script's wind (a crewed vessel's own
        World follows its parent's weather instead, `world.crews`, package 43)."""
        if not self.is_followed:
            # another hull (package 84, step 6; a crewed World's `_follow_weather` before it):
            # the systems the followed hull advanced, read at her own place; the script's wind
            # where the world sails by a script; else the followed hull's wind
            own = self.__dict__["_own"]
            if self.systems is not None and self.weather is None:
                # at her own place on the weather's plane
                if self.position is not None and own._position is not None:
                    self.wind.follow(*self.systems.surface_wind_at(self.ship_x_km, self.ship_y_km))
                # hers, by the minute's weather of her place; not the first hull's, which stands
                # still while the captain is in his boat
                if self.conditions is not None:
                    self.wind.air_mass = self.conditions.air_mass
            elif self.weather is not None:
                self.wind.follow(*self.weather.at(self.clock.ship_time))
                self.wind.air_mass = self.weather.air_mass_at(
                    self.clock.ship_time, self.scenario.air_mass
                )
            else:
                self.wind.follow(own.wind.base_direction, own.wind.base_speed)
                self.wind.air_mass = own.wind.air_mass
            return
        if self.systems is not None:
            # the systems move every tick (microseconds: a bell and two segments a system);
            # the sky and the glass are read once a minute (`_observe_weather`)
            self.systems.advance(self.clock.ship_time)
            if self.weather is None:
                self.wind.follow(*self.systems.surface_wind_at(self.ship_x_km, self.ship_y_km))
        if self.weather is not None:
            self.wind.follow(*self.weather.at(self.clock.ship_time))
            self.wind.air_mass = self.weather.air_mass_at(
                self.clock.ship_time, self.scenario.air_mass
            )

    def _tick_weather_minute(self) -> None:
        """The minute's sky and glass, where the world keeps systems; another hull's are those
        of her own place (`weather_of`), and a change of it is in her log at its own minute,
        whoever is aboard her (player B, on carried fault 568): not late, when she is followed."""
        if not self.is_followed:
            self.conditions = self.weather_of(self.own)
            if self.systems is not None:
                self._say_the_weathers_change()
            self._last_conditions = self.conditions
            return
        if self.systems is not None:
            self._tick_weather()

    def tick(self) -> None:
        """Advance the world by one game second, whole or not at all (`core.fault`): where
        the second raises, the clock is stopped for good, the second is out of the record,
        and the error goes on up to whoever ran it; a stopped clock raises
        `fault.ClockStopped`. Another hull's tick (package 84, step 6: this method run with
        her current, from `Vessels.tick_crews`) is a part of the followed hull's second.
        While it goes on the World says so: a save made then finds it half done
        (`core.replay.save_and_say`)."""
        if not self.is_followed:
            # whose second this is, said while it runs (carried fault 669: an act made in it
            # says so, `core.acts.second_of`); the followed hull's again after it
            d = self.__dict__
            outer_second = d.get("_second_of")
            d["_second_of"] = str(getattr(self.own, "id", "") or "")
            try:
                self._second()
                # (a replay by the acts gives here what was made in her second; nothing in play)
                from freesail.core import acts as acts_mod

                acts_mod.hulls_second_ended(self)
            finally:
                d["_second_of"] = outer_second
            return
        if self.fault is not None:
            raise fault_mod.ClockStopped(fault_mod.player_words(self.fault))
        from freesail.world.knowledge import players_hull_id

        kept, held, his = self.clock.tick, fault_mod.held_now(self), players_hull_id(self)
        outer, due = _DUE.get(self), []
        self.__dict__["_in_a_second"] = True
        if outer is None:
            self.__dict__["_second_of"] = str(getattr(self.own, "id", "") or "")
        _DUE[self] = due
        try:
            self._second()
        except BaseException as e:  # an interrupt leaves the second as much undone
            fault_mod.stopped(self, e, kept, held, his)
            raise
        finally:
            if outer is None:
                self.__dict__.pop("_in_a_second", None)
                self.__dict__.pop("_second_of", None)
                _DUE.pop(self, None)
            else:  # a second worked within another: what it asked waits for the outer's end
                _DUE[self] = outer
                outer += due
                due = []
            for do, what in due:
                try:
                    do()
                except Exception as e:  # noqa: BLE001 - a full disk stops no clock
                    said = f"{type(e).__name__}: {e}"
                    print(
                        f"Not done at the second's end: {what}: {said}", file=sys.stderr, flush=True
                    )

    def when_whole(self, do: Callable[[], None], what: str) -> None:
        """`do` now, or at the end of the second where the World is in the middle of one: what
        reads the World whole is not done with one ship's second played and another's not (a
        save asked by a model that leaves by its own reply, which is given within the tick).
        `what` it is, for whoever is told that it failed there."""
        due = _DUE.get(self)
        if due is None:
            do()
        else:
            due.append((do, what))

    def _refuse_if_stopped(self) -> None:
        """A driver's line that moves the game's eye, refused in words (a `ValueError`) while
        the clock is stopped by a fault."""
        if self.fault is not None:
            raise ValueError(fault_mod.player_words(self.fault))

    def _second(self) -> None:
        """One game second: the shared parts for the followed hull (the clock, the world
        orders, the far bodies and the other hulls' ticks within them, the ports' jobs, the
        seats' budgets), and the hull's own for whichever hull is current (package 84, step
        6: another hull's, in the order a crewed World's ran)."""
        followed = self.is_followed
        # THE HULL FOLLOWED IS GONE (piece (a) of the lead's ruling of 1 January 2027; player
        # B's second scene): the game's first ship sank in the road with the player's person
        # ashore, and a man ashore is in no hull, so she is followed still. THE SHARED PARTS OF
        # HER SECOND GO ON, for the whole game runs in it: the clock, the world orders, the
        # weather, the sea and the tide, the other sail, the ports, the people's moves ashore,
        # a court sitting, the seats, and the director. HER OWN SHIP's WORK IS DONE WITH: she
        # does not sail, fight, leak, keep a reckoning, a routine, a watch, a bell or a book.
        lost = followed and self.own.__dict__.get("gone_from_the_sea", False)  # (`hulls.GONE`)
        if followed:
            self.clock.advance()
            if self._scenario_order_i < len(self._scenario_orders):
                # the scenario's world orders due now, before the weather moves (package 36)
                self._tick_world_orders()
        self._follow_weather()
        # the ten-minute mean, which the gusts and squalls are drawn as multiples of (spec
        # M5 §3; under every wind since package 31b)
        self.wind.step(1.0, self.wind_record.mean_speed())
        self.wind_record.add(self.wind.effective_speed, self.wind.direction_from)
        if self.wind.squall_started or self.wind.squall_ended:
            self._log_squall()
        if self.wind.gust_started:
            mean = units.ms_to_knots(self.wind_record.mean_speed() or self.wind.speed)
            self.record(
                Severity.ROUTINE,
                "wind.gust",
                f"A gust: {units.ms_to_knots(self.wind.effective_speed):.0f} knots, the mean "
                f"{mean:.0f}.",
                data={
                    "factor": self.wind.gust_factor,
                    "mean_kn": round(mean, 1),
                    "air_mass": self.wind.air_mass,
                },
            )
        self._log_wind_shift()
        if self.clock.ship_time.second == 0:
            self._tick_weather_minute()
        if self.sea is not None:
            # the sea once a minute, the motion every tick, before the ship feels them
            if self.clock.ship_time.second == 0:
                self._tick_sea()
            self._tick_motion()
        if self.tide is not None and self.clock.ship_time.second == 0:
            # the tide once a minute (spec M5 §16), before the ship feels the stream
            self._tick_tide()
        if lost:
            self._second_of_a_ship_gone()
            return
        if "jibs_kept" in getattr(self.ship, "extra", ()):
            # a jib `shorten sail` left on her, seen through by the hands on a ship whose
            # captain gives no judgements of his own (package 125, D; `orders.storm`)
            captain = getattr(self, "captain", None)
            if captain is None or not captain.commands:
                from freesail.orders.storm import see_kept_jibs_through

                see_kept_jibs_through(self.ship)
        for note in self.ship.step(1.0, self.wind):
            if len(note) == 3:
                self.record(*note)
            else:
                severity, kind, text, subject, data = note
                if kind == "strain.warning" and "jibs_kept" in self.ship.extra:
                    # a kept jib's line does not advise an order already given (package 133,
                    # carried fault 31): said here, where it is logged; the strain's own
                    # warning is the physics' and is as it was
                    from freesail.orders.storm import kept_jib_strain_words

                    text = kept_jib_strain_words(self.ship, subject, text)
                if kind in NAVIGATION_KINDS and self.navigation is not None:
                    # the log or the lead is in (package 33a): the reckoning reads it after
                    # the tick's run is on the sphere and says the line itself
                    self._nav_pending.append((kind, dict(data or {})))
                    continue
                self.record(severity, kind, text, subject=subject, data=data)
        # the way she has come through the water, for the view's wake (package 135): kept beside
        # the World, in no save, and read by nothing of the game
        her_wake.keep(self.ship, self.clock.tick)
        # the geographic frame (spec M5 §9): the tick's run turned to latitude and
        # longitude, then the chart's grounding check and the lookout (§11, §12)
        self._tick_geo()
        # the other sail move before the lookout looks (packages 35 and 36); the other hulls
        # tick within (`Vessels.tick_crews`), each with herself current
        if followed:
            self._tick_vessels()
        # the action (spec M7 Part 7-ii; package 70): the guns served and fired, the shot
        # resolved on the mark's body, the strike; nothing on a ship without guns
        if getattr(self.ship, "guns", None):
            from freesail.combat.action import tick_action

            tick_action(self)
        # her signals' guns, fired by the game at their moments (package 135, step 4); a ship
        # with none to fire them is told so once a signal, in words
        from freesail.world.signals import fire_signal_guns

        fire_signal_guns(self)
        if self.chart is not None:
            self._tick_chart()
        # the water in the ship (spec M7 §13; package 73), after the ground has struck and
        # the shot has landed: the sources summed, the pumps' lift taken off, the well
        # written, the lines said; nothing on a ship without a hull
        water = getattr(self, "water", None)
        if water is None:
            # a checkpoint from before package 73: the keeper made now
            from freesail.world.water import Water

            water = self.water = Water(self.own)  # hers, whichever is current (97)
        water.tick()
        if self.navigation is not None:
            # the reckoning (spec M5 §13, package 33a): the traverse board, the hourly
            # log, the casts and the noon, after the lookout has looked
            pending, self._nav_pending = self._nav_pending, []
            self.navigation.tick(pending)
        # the ports (spec M5 §23, package 35): the pilot's coming and going once a minute,
        # the yard's and the pool's jobs when due; then the people's tasks done, the moves
        # in hand finished and the letters delivered through the door (§22)
        self.dealings.tick()
        if followed and self.ports.world is self:
            self.ports.tick()  # the world's ports, once, by the World that owns them
        for severity, kind, text, data in self.people.tick(self.clock.tick):
            self.record(severity, kind, text, data=data)
        # the watch routine (spec M3 §4): watch changes, all hands, fatigue and rest
        routine = (getattr(self.ship, "extra", None) or {}).get("routine")
        if routine is not None:
            for note in routine.tick(self.ship, 1.0):
                if len(note) == 3:
                    self.record(*note)
                else:
                    severity, kind, text, subject, data = note
                    self.record(severity, kind, text, subject=subject, data=data)
        # the officer of the watch's reports and calls to the captain below, the boat's
        # report at the quay and the command devolved (package 65, step 3; decision 63):
        # after the lookout and the routine, before the stations, so that a report is in
        # the tick the stations sample
        from freesail.world import reports

        reports.tick(self)
        if self.clock.ship_time.second == 0:
            # the needs once a minute (package 54): the meals' fall of the stores, which
            # writes nothing unless one runs out, and the people's needs, told to the
            # person stationed and never to the log
            self._tick_needs()
            # the prize's minute (package 74, spec M7 §18): the prisoners rising, the
            # captor's colours over hers hauled down after a day; nothing on a ship that
            # holds no prisoners and is no prize
            from freesail.world.prizes import minute as prize_minute

            prize_minute(self.own)
            if self.is_followed and self.__dict__.get("court_martial"):
                # a court martial sitting (package 74, step 6): dissolved in words where
                # its accused is dead or gone from the world; a shared part of the tick, run
                # for the followed hull alone, whose log has the court's other lines
                from freesail.world.court import minute as court_minute

                court_minute(self)
            # the fishery once a minute (package 56): the gear in the water fishing, the
            # catch's spoilage and its day line; nothing on a ship with no gear
            fishery = getattr(self, "fishery", None)
            if fishery is not None:
                for severity, kind, text, data in fishery.tick(self):
                    self.record(severity, kind, text, data=data)
            if followed and (self.director_seats or self.director_seats_ended):
                # the director's seats kept once a minute whatever sail is about (package
                # 67: a seat on her own stations or a person's voice, with no other ship);
                # and the seats kept in the book, each over once its station is taken or left
                # again (carried fault 526), though no seat is held
                from freesail.world.crews import enforce_budgets

                enforce_budgets(self)
        bells = self._bells_struck()
        if bells is not None and getattr(getattr(self.ship, "spec", None), "oars", None):
            bells = None  # a boat strikes no bell (package 82, item 4)
        if bells is not None:
            self.record(
                Severity.ROUTINE,
                "clock.bell",
                f"{units.format_bells(bells).capitalize()}.",
                data={"bells": bells},
            )
        # the sun (spec M4 §5): sunrise and sunset, before the book so that `at sunset`
        # fires on the sun's own tick
        self._tick_sun()
        # the standing orders (spec M4 §4): last, on the tick's settled readings
        self.standing.tick()
        # the rules-based captain (spec M6 §4; package 40): his judgements after the book,
        # once a minute, when they are his to give
        captain = getattr(self, "captain", None)
        if captain is not None:
            captain.tick()
        if getattr(getattr(self.ship, "spec", None), "oars", None) is not None:
            # a boat manned as a hull (package 82, item 4): the coxswain's hand each tick,
            # alongside and hoisted in, swamped in a sea above her weather once a minute
            from freesail.world.boats import tick_boat

            tick_boat(self)
        # the deck passing among the officers of the watch by the bill (spec M7b §17;
        # package 53): on the hour, where two of their stations are held
        when = self.clock.ship_time
        if (
            when.second == 0
            and when.minute == 0
            and (self.agents or getattr(self, "player_seat", None))
        ):
            from freesail.agents import watches

            watches.tick(self)
        # the agents (spec M4 §11): after the book, so a sample carries the tick whole
        for agent in list(self.agents.values()):
            agent.on_tick()

    def _second_of_a_ship_gone(self) -> None:
        """What is left of the second of a hull followed and gone, after the clock, the world
        orders and the weather (`_second`): the shared parts in the order the whole second has
        them, and nothing of her own."""
        self._tick_vessels()
        self.dealings.tick()
        if self.ports.world is self:
            self.ports.tick()
        for severity, kind, text, data in self.people.tick(self.clock.tick):
            self.record(severity, kind, text, data=data)
        if self.clock.ship_time.second == 0:
            if self.__dict__.get("court_martial"):
                from freesail.world.court import minute as court_minute

                court_minute(self)
            if self.director_seats or self.director_seats_ended:
                from freesail.world.crews import enforce_budgets

                enforce_budgets(self)
        from freesail.agents.agent import DIRECTOR

        director = self.agents.get(DIRECTOR)
        if director is not None:
            # her bell, for the director's stand-by (as `Vessels._director_in_a_hull_gone` has
            # it where another hull is followed): said while a director is there to hear it
            bells = self._bells_struck()
            if bells is not None:
                self.record(
                    Severity.ROUTINE,
                    "clock.bell",
                    f"{units.format_bells(bells).capitalize()}.",
                    data={"bells": bells},
                )
            director.on_tick()

    def run(self, ticks: int) -> None:
        for _ in range(ticks):
            self.tick()

    def _tick_needs(self) -> None:
        from freesail.crew import victuals

        for severity, kind, text, data in victuals.tick(self):
            self.record(severity, kind, text, data=data)
        needs = getattr(self, "needs", None)
        if needs is None:
            # a checkpoint from before package 54: the keeper made now
            from freesail.world.needs import NeedsKeeper

            needs = self.needs = NeedsKeeper(self.own)  # hers (97)
        needs.tick()
        health = getattr(self, "health", None)
        if health is None:
            from freesail.crew.health import Health

            health = self.health = Health(self.own)  # hers (97)
        health.tick()

    # -- queries -------------------------------------------------------------

    def state(self) -> dict[str, Any]:
        out = {
            "tick": self.clock.tick,
            "ship_time": self.clock.ship_time.isoformat(),
            "stamp": self.clock.stamp(),
            "wind": self.wind.state(),
            "ship": self.ship.state(),
        }
        if self._position is not None:
            # the truth's position, for the tests and the tools; never a reading, and not in
            # the snapshot the client receives (`api.queries.snapshot` gives the reckoning)
            out["position"] = self._position.to_dict()
        return out

    def summary_lines(self) -> list[str]:
        """The console's `state`: the clock, the wind, the ship's own lines and, with a
        crew, the watch (spec M3 §5.2). The ship's 'Sail set' line is written afresh so
        that it shows the milestone 3 states (goose-winged, unbent, spars sent down)."""
        from freesail.api import queries

        ship_lines = list(self.ship.summary_lines())
        if self.is_observer:
            ship_lines = [f"No ship followed: {self.view_words}."]
        if hasattr(self.ship, "sails"):
            ship_lines = [
                queries.sail_set_line(self.ship) if ln.startswith("Sail set:") else ln
                for ln in ship_lines
            ]
        daylight = str(self.readings["daylight"]).capitalize()  # through the registry
        anchor_lines: list[str] = []
        if self.at_anchor or self._aground:
            # the ship riding, or aground (package 34), through the registry's words
            anchor_lines.append(self.readings.words("anchor"))
            if self.at_anchor:
                anchor_lines.append(self.readings.words("cable"))
        if self.ports.ports and self.readings["port"] is not None:
            # the port she is in or near, the pilot and the boat (package 35)
            anchor_lines.append(f"Port: {self.readings.words('port')}.")
        return [
            self.clock.stamp(),
            f"Wind {self.wind.describe()}, "
            f"{units.describe_wind_strength(self.wind.effective_speed)}",
            f"{daylight}. {self.sun_times().describe()}",
            *queries.weather_lines(self),
            *queries.lookout_lines(self),
            *queries.reckoning_lines(self),
            *anchor_lines,
            *ship_lines,
            *queries.watch_lines(self),
        ]

    # -- save ----------------------------------------------------------------

    def save(self) -> dict[str, Any]:
        """Everything needed to rebuild this world by replay: seed, scenario, journal. The
        game's, whichever hull the drivers follow (package 84, step 10): the game's first
        hull is current for the writing, so the seed, the scenario, the ship and the
        stations at the top are hers and every other hull's are in `hulls` (package 60: the
        first hull's whichever ship is the player's, so that the replay builds the game it
        began as and the change of ship is given again by its order)."""
        with self.as_hull(self.__dict__["_own"]):
            out = self._save()
        hid = self.__dict__.get("_players")
        if hid:
            # for the reader alone (package 60, the design's §2.4); read by nothing at a load
            out["player_ship"] = str(hid)
        # which ship the player's person is in, or belongs to where he is in none, or null where he
        # has nobody: a load whose replay loses a ship has to know (package 138, carried fault
        # 329); a save without it is from before
        from freesail.world.knowledge import players_hull_id

        stopped = self.fault if self.fault is not None and self.fault.part_way else None
        out["player_in"] = stopped.player_in if stopped is not None else players_hull_id(self)
        return out

    def _save(self) -> dict[str, Any]:
        from freesail.api.sail_keys import salt_of
        from freesail.world.crews import crewed_at_the_start

        return {
            "format": SAVE_FORMAT,
            # the door's salt, of which each vessel's served key is made (carried fault 127,
            # the lead's nudge 253): a replay serves the keys the play served
            "sail_salt": salt_of(self),
            "engine": ENGINE_VERSION,
            # the build that wrote this save (package 37d): its name and the fingerprint
            # of its rules; a replay is promised only under the same fingerprint
            "build": build_stamp(),
            # every build the game has been played under, oldest first (null: one from
            # before the stamp); more than this build's when it came by a checkpoint
            "builds": [dict(b) if b else None for b in (self.played_under or [None])],
            "seed": self.seed,
            "scenario": self.scenario.to_dict(),
            "ship_ref": self.ship.save_ref(),
            "end_tick": self.clock.tick,
            "journal": [list(entry) for entry in self.journal],
            # every order and driver's line in the order they came, which a replay gives
            # again (package 29); a save without it replays its journal
            "inputs": [dict(entry) for entry in self.inputs],
            # the book of standing orders (spec M4 §3): the orders' text and state, for the
            # reader; a replay re-enters them from the journal
            "standing_orders": self.standing.book.save(),
            # the agents (spec M4 §11): each station, its policy, its transcript (the
            # model's replies, which a replay plays back) and its journal; since package
            # 82 a harness may be in another hull than the one it was seated on (its person
            # a visitor there), and the save groups it by the hull of its seating
            "agents": [agent.save() for agent in self._agents_seated_on(self.own.id)],
            "agent_journals": {name: j.save() for name, j in self.agent_journals.items()},
            # the world orders applied, with their ticks and sources, for the reader (spec
            # M5 §26, package 36); a replay applies the scenario's again from the scenario
            # and the harness's from `inputs`
            "world_orders": [dict(o) for o in self.world_orders],
            # the door the world orders went through (package 118): 2, whole or not at all;
            # a save without it was played under the door before, and a game loaded from
            # one keeps that door for the ticks it was played under
            "world_order_door": 2,
            "world_order_door_from": int(self.__dict__.get("world_order_door_from") or 0),
            # the tick from which one who wakes by himself wakes in his berth (carried fault 314)
            "wakes_below_from": int(self.wakes_below_from),
            # the player's pencil on the chart (package 37n), for the chart alone; a replay
            # makes none of it, and the door that draws the chart takes it up from here
            "chart_marks": [dict(m) for m in self.chart_marks],
            # the stations' acts (package 42, spec M6 §14): a replay on another build gives
            # them again at their ticks, whatever its sampling would ask
            "station_acts": acts.saved(self),
            # the stations bound and unbound by hand (package 41), for the reader and a
            # load; a replay re-makes a binding from the world order that made it (M7b)
            "stations": self.stations.to_dict() if hasattr(self, "stations") else {},
            # the director (spec M7b §4 to §6; package 50): the brief as it stands and the
            # day's budget, for the reader and a load; the director's log is the station's
            # journal (`agent_journals["director"]`), replayed as a station's notes are
            "director": self._director_block(),
            # the other hulls (package 84, step 8): each with her stations' agents, their
            # journals, her book and her bindings, as the World's own are above; her log is
            # rebuilt by the replay as the World's is, and the checkpoint keeps it
            "hulls": self._hull_blocks(),
            # the crewed budget its driver set before that was an input of the game (a game taken
            # up from an older checkpoint, carried fault 264): what it began with
            **({"crewed_settings": began} if (began := crewed_at_the_start(self)) else {}),
            # what a load went on without, and the leavings no station of the game has
            # (`core.left_out`; package 138, carried fault 252)
            **({"left_out": [dict(b) for b in self.left_out]} if self.left_out else {}),
            **({"leavings_kept": kept} if (kept := self.leavings_kept) else {}),
            **({"ships_gone": [dict(b) for b in self.ships_gone]} if self.ships_gone else {}),
            # when the game's first ship foundered, or null: her hull is kept, and a load whose
            # replay loses her has to know if play did (package 138, carried fault 329); a save
            # without it is from before. None of a second that is out of the record
            "first_ship_foundered": self._foundered(),
            **({} if self.his_moves is None else {"his_moves": [dict(m) for m in self.his_moves]}),
            # the log of each other hull with no block (package 138, its third pass: a ship
            # followed with no station aboard), for a load to check her replay's by
            **({"hull_logs": logs} if (logs := self._hull_logs()) else {}),
            # the followed hull's far body kept at her truth (package 60, the design's §9.2):
            # a save without it is from before, and one of those played aboard another ship
            # than the first parts from its game as played when it is loaded here (the
            # loader says so, `replay.followed_body_words`)
            "followed_body": FOLLOWED_BODY,
            # each station's reply kept with its place, which a replay gives it at (package
            # 138: `harness.placed`); a save without it is from before, or of a game whose
            # first part was, and a replay of it is by its stations' acts where it may be
            **({"replies_placed": 1} if self.__dict__.get("replies_placed") else {}),
            # the log at the save's tick, which a load checks its replay against, and the
            # system the game was played on (package 138: a long day's last hours can sail
            # otherwise on another system, and the loader says so where a replay parts)
            **log_checks(self.log, self.clock.tick, not self.__dict__.get("_in_a_second")),
            "system": system_stamp(),
        }

    def _foundered(self) -> int | None:
        """The tick the ship foundered at, or None (an observed world's point has no such thing)."""
        down = (getattr(self.ship, "extra", None) or {}).get("foundered")
        return int(down) if down is not None and down <= self.clock.tick else None

    def _agents_seated_on(self, hull_id: str) -> list[Any]:
        """The harnesses first seated on the hull (package 82: a harness lives where its
        person is, and a save keeps it under the hull of its seating, so that a replay by
        the transcript seats it there before the replayed moves carry it on); a harness
        from before the field is the hull's it is in."""
        from freesail.agents.harness import harnesses_of

        out = []
        for hull, h in harnesses_of(self):
            if self.fault is not None and int(h.agent.stationed_tick or 0) > self.fault.kept:
                continue  # seated within the second that is out of the record
            seated = getattr(h, "seated_on", None) or str(getattr(hull, "id", "") or "")
            if seated == str(hull_id):
                out.append(h)
        return out

    def _hull_blocks(self) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for hid, hull in _other_hulls(self):
            agents = self._agents_seated_on(hid)
            journals = hull.__dict__.get("agent_journals") or {}
            if not agents and not journals:
                continue
            standing = hull.__dict__.get("standing")
            stations = hull.__dict__.get("stations")
            out.append(
                {
                    "id": hid,
                    # her name, for the loader to name her by where a replay does not make
                    # her (package 138, its third pass)
                    **({"name": n} if (n := _hull_ship_name(hull)) else {}),
                    "agents": [agent.save() for agent in agents],
                    "agent_journals": {name: j.save() for name, j in journals.items()},
                    "standing_orders": standing.book.save() if standing is not None else {},
                    "stations": stations.to_dict() if stations is not None else {},
                    # package 138, as the World's
                    **log_checks(hull.log, self.clock.tick, not self.__dict__.get("_in_a_second")),
                }
            )
        return out

    def _hull_logs(self) -> list[dict[str, Any]]:
        """The log checks of each hull the World holds apart from the game's first that
        `_hull_blocks` writes no block for (package 138, its third pass)."""
        out: list[dict[str, Any]] = []
        for hid, hull in _other_hulls(self):
            if self._agents_seated_on(hid):
                continue
            if hull.__dict__.get("agent_journals"):
                continue
            log = getattr(hull, "log", None)
            if log is None:
                continue  # an empty log too: her replay's lines are checked against none
            named = {"name": n} if (n := _hull_ship_name(hull)) else {}
            out.append(
                {
                    "id": str(hid),
                    **named,
                    **log_checks(log, self.clock.tick, not self.__dict__.get("_in_a_second")),
                }
            )
        return out

    def _director_block(self) -> dict[str, Any]:
        from freesail.agents.director import DirectorBrief

        brief = getattr(self, "director_brief", None)
        state = getattr(self, "director_state", None)
        out: dict[str, Any] = {}
        if isinstance(brief, DirectorBrief):
            out["brief"] = brief.to_dict()
        if state is not None and hasattr(state, "to_dict"):
            out["budget"] = state.to_dict()
        return out


# The per-ship fields as properties to the Hull (package 84, step 1; `freesail.world.hulls`):
# `world.ship` is `world.own.ship`, and so for every name in `PER_SHIP_FIELDS`, read, set
# and deleted alike, so that nothing that reads a World moves.
from freesail.world.hulls import PER_SHIP_FIELDS as _PER_SHIP_FIELDS  # noqa: E402
from freesail.world.hulls import delegated as _delegated  # noqa: E402

_CURRENT = threading.local()
# What waits for a World's second to be whole (`World.when_whole`), while one is worked; beside the
# World and not on it, so that a copy taken meanwhile holds none of it
_DUE: weakref.WeakKeyDictionary[World, list[tuple[Callable[[], None], str]]] = (
    weakref.WeakKeyDictionary()
)
# Each ship's own weather and daylight this tick (`World.air_of`), beside the World likewise
_AIR: weakref.WeakKeyDictionary[World, tuple[int, dict[Any, tuple[Any, str]]]] = (
    weakref.WeakKeyDictionary()
)


def _current_hulls(world: Any) -> list[Any]:
    """This thread's stack of current hulls for `world` (`World.as_hull`)."""
    stacks = getattr(_CURRENT, "stacks", None)
    if stacks is None:
        stacks = _CURRENT.stacks = {}
    return stacks.setdefault(id(world), [])


for _name in _PER_SHIP_FIELDS:
    setattr(World, _name, _delegated("own", _name))


def _sea_get(self: Any) -> Any:
    # `world.vessels` is the sea whichever hull is current (package 84, step 6): the readers
    # of a parent World's vessels (the action, the signals, the stations by flag, the hail)
    # want the sea; a hull's own view of it is `hull.vessels`, read through her façade
    return self.__dict__["_own"].vessels


def _sea_set(self: Any, value: Any) -> None:
    self.own.vessels = value


World.vessels = property(_sea_get, _sea_set)


def _vessel_get(self: Any) -> Any:
    # `world.vessel` is the current hull's far body (package 84, step 6), None for the
    # followed hull: the action, the signals and the stations tell the player's ship from
    # another by it, as they told her World from a crewed ship's; before the World's own hull
    # is made (`CrewedWorld.__init__` names the vessel first) the builder's own
    own = self.__dict__.get("_own")
    return self.own.vessel if own is not None else self.__dict__.get("_vessel")


def _vessel_set(self: Any, vessel: Any) -> None:
    if self.__dict__.get("_own") is not None:
        self.own.vessel = vessel
    else:
        self.__dict__["_vessel"] = vessel


World.vessel = property(_vessel_get, _vessel_set)


def _parent_get(self: Any) -> Any:
    # `world.parent` is the followed hull's façade while another hull is current (package
    # 84, step 6), None for the followed hull: the shared code given the World in a hull's
    # tick (the action's mark, the hail, the stations by flag) tells the player's ship from
    # another by it, as it told her World from a crewed ship's; a hull's building World
    # (`CrewedWorld.__init__`) names the game's World its parent before the fields are made
    parent = self.__dict__.get("_parent")
    if parent is not None:
        return parent
    own = self.__dict__.get("_own")
    if own is None:
        return None
    current = self.own
    # the followed hull's façade, or the World's own (the observer's, package 82) with none
    return None if current is own else (self.hulls.get(self.followed) or own)


def _parent_set(self: Any, parent: Any) -> None:
    self.__dict__["_parent"] = parent


World.parent = property(_parent_get, _parent_set)
del _name

# The ground-tackle evolutions (`data/evolutions/`): while one is in hand the World does
# not say "Brought up" of itself (the evolution says its own, or the cable is still running).
_ANCHOR_WORK = frozenset(
    {
        "come_to_anchor",
        "let_go_anchor",
        "veer_cable",
        "heave_short",
        "heave_in",
        "weigh_anchor",
        "moor",
        "unmoor",
        "get_under_way",
        "back_anchor",
    }
)


def _come_home_words(metres: float) -> str:
    """How far an anchor has come home, in the log's words: 'three fathoms', 'half a
    cable', 'a cable', 'a cable and a half', 'two cables'."""
    from freesail.world.reckoning import number_words

    halves = int(round(metres / (units.CABLE / 2.0)))
    if halves < 1:
        fathoms = max(1, int(round(units.m_to_fathoms(metres))))
        return f"{number_words(fathoms)} fathom{'s' if fathoms != 1 else ''}"
    whole, half = divmod(halves, 2)
    if whole == 0:
        return "half a cable"
    if whole == 1:
        return "a cable and a half" if half else "a cable"
    return f"{number_words(whole)} cables{' and a half' if half else ''}"


def _dragging_advice(tackle: Any, anchor: Any) -> str:
    """Luce's answers to an anchor coming home, those that are left to take (package 37f:
    "veer more cable" was said at the bitter end, and of the second anchor when it was
    down already): veer more cable, while there is cable; let go another anchor, a bower
    first and then the sheet; back her with the stream, if it is at the bows."""
    from freesail.ship.parts import AnchorState

    advice = []
    if anchor.scope_fathoms < anchor.cable_fathoms - 1.0:
        advice.append("veer more cable")
    ready = (AnchorState.STOWED, AnchorState.READY)
    spare = [
        a
        for a in tackle.anchors
        if a is not anchor and a.state in ready and a.kind in ("bower", "sheet")
    ]
    spare.sort(key=lambda a: 0 if a.kind == "bower" else 1)
    if spare:
        advice.append(f"let go {spare[0].name}")
    stream = next((a for a in tackle.anchors if a.kind == "stream" and a.state in ready), None)
    if stream is not None and anchor.kind != "stream":
        advice.append("back her with the stream")
    if not advice:
        return "the whole of its cable is out and there is no anchor left to let go"
    if len(advice) == 1:
        return advice[0]
    if len(advice) == 2:
        return f"{advice[0]}, or {advice[1]}"
    return f"{advice[0]}; {advice[1]}, or {advice[2]}"


def _knots(speed_ms: float) -> float:
    return round(units.ms_to_knots(speed_ms), 1)


_TIDE: Any = None


def _tide_table(loader: Any) -> Any:
    """The tide's tables, read once and shared between Worlds (pure data; each World
    keeps its own state)."""
    global _TIDE
    if _TIDE is None:
        _TIDE = loader()
    return _TIDE


def _ship_length_m(ship: Any) -> float:
    """The waterline length, for the keel's cells at bow and stern; a point ship has
    none and is checked at one cell."""
    hull = getattr(ship, "hull", None)
    return float(hull.spec.length_waterline_m) if hull is not None else 0.0


def _ship_draught_m(ship: Any) -> float:
    hull = getattr(ship, "hull", None)
    return float(hull.spec.draught_m) if hull is not None else 0.0


def _ship_heel(ship: Any) -> float:
    dyn = getattr(ship, "dyn", None)
    return float(dyn.heel) if dyn is not None else 0.0


def _ship_speed(ship: Any) -> float:
    dyn = getattr(ship, "dyn", None)
    return float(dyn.speed) if dyn is not None else float(getattr(ship, "speed", 0.0))


def _sea_line(words: str, rising: bool, confused: bool) -> str:
    """The log's line when the sea's words change: 'A heavy sea getting up.', 'A short
    chopping sea, the sea going down.', 'A confused sea, the swell from the westward.'"""
    head = words[:1].upper() + words[1:]
    if confused:
        return f"{head}."
    return f"{head} getting up." if rising else f"{head}, the sea going down."


def _motion_line(words: str) -> str:
    """'Rolling heavily.', 'Pitching into it.', 'She is easy.'"""
    if words == "easy":
        return "She is easy in it."
    return words[:1].upper() + words[1:] + "."


def _hundredths(change_in: float) -> str:
    """'fallen three hundredths', 'risen a tenth', 'steady': a change of the glass in the
    log's words (inches to the hundredth, as the vernier reads)."""
    n = round(abs(change_in) * 100)
    if n == 0:
        return "steady"
    verb = "risen" if change_in > 0 else "fallen"
    if n == 1:
        amount = "a hundredth"
    elif n == 10:
        amount = "a tenth"
    elif n == 20:
        amount = "two tenths"
    else:
        amount = f"{n} hundredths"
    return f"{verb} {amount}"


def _performed(world: Any, order: Any) -> tuple[str, dict[str, Any], str]:
    """A world order performed on `world`: (its words, its data, its result), the result
    "done", "refused" (the channel's refusal in its own words) or "failed" (an error inside
    it, in words; package 118)."""
    from freesail.world import orders as world_orders

    try:
        words, data = world_orders.apply(world, order)
        return words, data, "done"
    except world_orders.WorldOrderError as e:
        return f"not carried out: {str(e).rstrip('.')}", {}, "refused"
    except Exception as e:  # noqa: BLE001  (any error inside an order: failed, in words)
        why = str(e).rstrip(".") or type(e).__name__
        return f"{FAILED_WORDS}{why}", {}, "failed"


# The words of a world order that failed inside (package 118): nothing of it is done.
FAILED_WORDS = "failed, and nothing of it was done: "
# ... and of one that failed on the world itself, part-way: what it had done stands.
FAILED_PART_WORDS = "failed part-way, and what it had done by then stands: "
