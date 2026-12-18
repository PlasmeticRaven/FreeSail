"""The regatta (spec M6 §21; the proposal's §7.5; package 44): a fixed seed, a fixed course,
a set of agents sailing it, and a score.

    py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent rules
    py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent fake
    py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent local -- \\
        --endpoint http://127.0.0.1:8080 --seed 7
    py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent api -- \\
        --model "THE MODEL'S NAME, AS THE API NAMES IT" --effort high
    py tools/regatta.py data/regatta/ushant-to-falmouth.yaml --agent replay --save SAVE.json
    py tools/regatta.py --table docs/playtests/regatta/2026-10-16

**A course** (`data/regatta/<id>.yaml`) is a scenario with a start, a finish line (a place
and a radius), a time limit and marks to round. Its `scenario` gives the ship, the seed,
the time, the weather, the people, the ports and the other sail; what is the scenario's
own captain and not the course's (its book of standing orders and its first orders) is
left out, and the course says instead what every agent is given at the gun
(`start_orders`, the ship as she starts; `standing_orders`, a book every agent starts
with) and may move the start (`start`: `at`, `position`, `heading_deg`, `speed_kn`), the
ports and the ship (`ship`, another ship file on the same course; `--ship` the same for one
run, so that the lugger and the smack of package 43b may sail a course beside the others).
A mark is rounded when her true track crosses the line laid from it to seaward
(`ray_deg` for `ray_nm`); the finish is hers when her true position is within the radius
of the place with every mark rounded in order. The truth is the judge's alone: nothing of
it reaches an agent but what the readings already give.

**The agents.** `rules`: the rules-based captain on the course's `intent` and nobody seated.
`fake`: the scripted captain (`freesail/agents/fake.py`) at the captain's station with the
course's `fake:` orders (`--fake NAME` one of its `fakes:`): since package 144 the drill's
(`captain_keeping_the_drill`: orders on lines of its log, the beat when a course cannot be
laid, every handover note asked written with the orders), or package 44's
(`captain_on_the_course`) with `script: course`.
`local` and `api`: a model at the captain's station through its door (the local runner,
the API door), the door's own flags after `--`; the game is hosted here and the door runs
beside it as its client, as in the doors' tests, so one command runs a course. `replay`: a
human's game of the course, a save (`--save`) replayed by its journal and judged as it
sails. Every agent runs at lockstep: the scripted ones answer within the tick, and for a
door the clock holds while it has the floor (spec M6 §12). A model whose consent is not on
record is refused in words before the gun, and no consent conversation is begun here
(`Desk.on_record_only`): the question is put in a game.

**The orders at the gun** (package 144): `orders:` and `from:` give every agent its orders
in the world's words, as a captain is given them: a word to the station that holds the
captain's, in its first sample; an entry in its journal; and a line of the log, the
driver's, which a replay writes again. The rules-based captain sails by the `intent` and
has the same line in his log.

**A trial** (package 144) is a course whose `finish:` may be left out when its `ends:` say
when the run is over (`event`, `anchored`, `place`; the limit always holds), with its
judge's measures as data (`judge:`, each a `measure:` of `MEASURES` with its keys and a
`name:` for the table), the conditions of its orders as phrases (`conditions:`, which the
struggle report looks for in every handover note), the world orders and the other sail it
adds to its scenario (`world_orders:`, `ships:`), and a context for the scripted captain
(`context_tokens:`) so that the harness asks him for handover notes. A key a course does not
read (`COURSE_KEYS` at the top of a file; each measure's and end's own keys) is refused at
the load, in words, the near key offered ("knows no 'condition' (did it mean
'conditions'?)"), never taken in silence; and so is a value of the wrong kind
(`VALUE_KINDS`: "time_limit_hours: six", orders or conditions given as one string, a
vessel's id given as a list). The replay agent given a save that is not there,
or a file that is no game, says so in words and ends 2, leaving nothing written.

**The score**: the elapsed time from the gun to the line, with the damage (spars carried
away, sails blown out, lines and cables parted), the groundings, the crew's fatigue (the
company's mean at the end, and the most an hour's mean reached) and the purse as columns;
a trial's measures and what ended it. Each run writes, under
`docs/playtests/regatta/<date>/<course>/`: its own record as she sails (`RunRecord`:
`<label>.jsonl`, her log as data with every station's reply, and `<label>.truth.jsonl`, the
judge's truth a row a minute, which no seat is served; flushed by the hour, compressed at
the end); its play log (`<label>.log.gz`, every line as the log has it); its stations'
journals and acts (`<label>.stations.json.gz`); and its row (`<label>.json`); a model's name
put everywhere as its kind of agent, so that no model is named in the repository. The date's
table (`table.md`) is written again from every row of the date. The save of the run goes to
`saves/regatta/` (git ignores it; `--saves DIR` puts it elsewhere), from which the run
replays to its digest. A path outside the repository is written as its file's name alone.
`tools/struggles.py` reads a run's files and says what its seat struggled with.

**What the redaction cannot do.** The name a door seated (its identity, and that identity's
file name without its path or extension, blind to case) is put as the kind of agent in every
file a run writes: the log, the log as data, the stations' record, the row (its label, its
note, the measures' and the refused world orders' words) and the files' own names. A model
naming its maker, its family or another model **in its own free words** is not caught: the
tool knows only the name the door gave it. So the rule: **a run with a real model seated is
swept for names and read by a person before it is ever committed**, and never committed as
the tool wrote it unread.
"""

from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import math
import re
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from freesail import units  # noqa: E402
from freesail.core.events import Severity  # noqa: E402
from freesail.world.geo import Position, bearing_and_distance, parse_position  # noqa: E402

# Where the runs are kept (spec M6 §21), and where their saves go.
RUNS_DIR = REPO_ROOT / "docs" / "playtests" / "regatta"
SAVES_DIR = REPO_ROOT / "saves" / "regatta"

# The agents, by the word on the command line, and how the table names each: by its kind
# and its door, never by a model's name.
AGENTS: dict[str, tuple[str, str]] = {
    "rules": ("the rules-based captain", "in the game, on the course's intent"),
    "fake": ("the scripted captain", "in the game, at the captain's station"),
    "local": ("a local model through its runner", "the local runner"),
    "api": ("a hosted model through the API door", "the API door"),
    "replay": ("a human's game replayed", "a save's journal"),
}

# The log's kinds that are damage done to the ship (the strain's and the anchor's lines).
DAMAGE_KINDS: tuple[str, ...] = (
    "spar.carried_away",
    "sail.blown_out",
    "line.parted",
    "cable.parted",
)
GROUNDING_KIND = "ship.aground"
# How the harness's ask for a handover note begins (`harness.HANDOVER_ASK`), by which the
# run's record finds each ask among the notices waiting for a station's next sample.
HANDOVER_ASKED = "Your conversation since the brief has reached about"
# The orders at the gun, the log's line and the journal's entry (package 144).
ORDERS_KIND = "orders.given"

# How long the regatta waits for a door to take the station before the gun, in real
# seconds (a door asks its model server or the API who it is and checks the context first).
SEAT_WAIT_S = 300.0
# How many ticks run between two looks at a door's floor (it is looked at again after
# every tick that opens a sample, so this only bounds the lock's holding).
DOOR_BATCH_TICKS = 600
# How often the hourly figures (the crew's fatigue) are read, in ticks.
HOUR_S = 3600


class CourseError(ValueError):
    """A course file that cannot be read, in words that name the file and the field."""


@dataclass
class Mark:
    """A mark to round: its name, where it is, the side it is left on (words for the
    table), and the line laid from it to seaward that her track must cross."""

    name: str
    position: Position
    ray_deg: float
    ray_nm: float
    leave: str = ""


@dataclass
class Course:
    id: str
    path: str
    name: str
    scenario: str
    seed: int | None
    start: dict[str, Any]
    ports: list[str] | None
    start_orders: list[str]
    standing_orders: list[str]
    finish_at: str
    finish: Position
    radius_nm: float
    time_limit_s: int
    marks: list[Mark]
    intent: str
    fake: dict[str, Any]
    fakes: dict[str, dict[str, Any]] = field(default_factory=dict)
    ship: str | None = None  # another ship file than the scenario's
    # package 144: what every agent is given at the gun, in the world's words, and by whom
    orders: str = ""
    orders_from: str = ""
    # the judge's measures and the run's ends besides the line and the limit, as data
    measures: list[dict[str, Any]] = field(default_factory=list)
    ends: list[dict[str, Any]] = field(default_factory=list)
    # what the situation adds to its scenario: world orders at their times, other sail
    world_orders: list[dict[str, Any]] = field(default_factory=list)
    ships: list[dict[str, Any]] = field(default_factory=list)
    squadrons: list[dict[str, Any]] = field(default_factory=list)
    # the wind pinned for the situation, in place of the scenario's (`wind:`, waypoints as a
    # scenario's `weather: wind:` has them)
    wind: list[dict[str, Any]] = field(default_factory=list)
    # the context the scripted captain is said to have, so that the harness asks him for
    # handover notes (the doors say their own)
    context_tokens: int | None = None
    # the phrases of the orders' conditions, looked for in every handover note
    conditions: list[str] = field(default_factory=list)
    has_finish: bool = True
    # a situation (package 144): its seat is told it is in a test, and what test, not a race
    situation: bool = False


def _place(world: Any, words: str, where: str) -> tuple[str, Position]:
    """A place a course names: a chart feature by its name or id, or a position."""
    chart = getattr(world, "chart", None)
    feature = chart.find_feature(words) if chart is not None else None
    if feature is not None:
        return feature.name, feature.position
    try:
        return words, parse_position(words)
    except ValueError:
        raise CourseError(f"{where}: the chart knows no place '{words}'.") from None


def _fake_spec(d: Any, where: str) -> dict[str, Any]:
    """A fake's orders as a course gives them: `first` and `each_glass` (lists of orders),
    `when` (orders when a line of the log says something, `{says, orders}`, or at an hour of
    the ship's clock, `{after: "HH:MM", orders}`), `beat` (the
    drill when a course cannot be laid, on unless `false`) and `script` (`drill`, the
    default since package 144, or `course`, package 44's script as it was)."""
    if d is not None and not isinstance(d, dict):
        raise CourseError(f"{where}: a fake's orders are a mapping, not {d!r}.")
    d = dict(d or {})
    for key in ("first", "each_glass"):
        if d.get(key) is not None and not _value_is(d[key], "list of words"):
            raise CourseError(
                f"{where}: {key} is a list of orders ([order, order]), not {d[key]!r}."
            )
    if True in d:
        # YAML reads a bare `on:` as true: the key is `when:`
        raise CourseError(f"{where}: a fake's orders on lines of its log are `when:`, not `on:`.")
    on: list[tuple[Any, ...]] = []
    for i, r in enumerate(d.get("when") or []):
        keys = [k for k in ("says", "after", "wind_over") if k in r]
        if not isinstance(r, dict) or "orders" not in r or len(keys) != 1:
            raise CourseError(
                f"{where}, when {i + 1}: each is {{says: <words>, orders: [...]}}, "
                "{after: <HH:MM>, orders: [...]} or {wind_over: <knots>, orders: [...]}."
            )
        if not _value_is(r["orders"], "list of words"):
            raise CourseError(
                f"{where}, when {i + 1}: orders is a list of orders, not {r['orders']!r}."
            )
        if "says" in r and not isinstance(r["says"], str):
            raise CourseError(
                f"{where}, when {i + 1}: says is words (a pattern), not {r['says']!r}."
            )
        orders = [str(x) for x in r["orders"]]
        if "wind_over" in r:
            on.append((None, orders, None, float(r["wind_over"])))
        elif "after" in r:
            on.append((None, orders, str(r["after"])))
        else:
            on.append((str(r["says"]), orders))
    script = str(d.get("script") or "drill")
    if script not in ("drill", "course"):
        raise CourseError(f"{where}: a fake's script is drill or course, not {script!r}.")
    return {
        "first": [str(x) for x in d.get("first") or []],
        "each_glass": [str(x) for x in d.get("each_glass") or []],
        "on": on,
        "beat": bool(d.get("beat", True)),
        "wait": str(d.get("wait") or "a glass"),
        "reshape": bool(d.get("reshape", True)),
        "script": script,
    }


# The keys a course or a situation file may give (package 144; the lead's B2), each read by
# `load_course`; any other is refused in words.
COURSE_KEYS = (
    "name",
    "scenario",
    "seed",
    "ship",
    "start",
    "wind",
    "ports",
    "squadrons",
    "ships",
    "world_orders",
    "start_orders",
    "standing_orders",
    "from",
    "orders",
    "conditions",
    "intent",
    "finish",
    "marks",
    "ends",
    "time_limit_hours",
    "situation",
    "context_tokens",
    "judge",
    "fake",
    "fakes",
)


# What each key's value must be (the lead's B1 of 12 December, 05:23: a value of the wrong
# kind refused in words, as a misspelt key is): "words" a string; "number" an int or a
# float; "whole" an int; "list of words" a list of strings; "mapping", "list", "yes or no";
# "words or a number" a time given as the clock's words or hours from the gun.
VALUE_KINDS: dict[str, str] = {
    "name": "words",
    "scenario": "words",
    "seed": "whole",
    "ship": "words",
    "start": "mapping",
    "wind": "list",
    "ports": "list of words",
    "squadrons": "list",
    "ships": "list",
    "world_orders": "list",
    "start_orders": "list of words",
    "standing_orders": "list of words",
    "from": "words",
    "orders": "words",
    "conditions": "list of words",
    "intent": "words",
    "finish": "mapping",
    "marks": "list",
    "ends": "list",
    "time_limit_hours": "number",
    "situation": "yes or no",
    "context_tokens": "whole",
    "judge": "list",
    "fake": "mapping",
    "fakes": "mapping",
    # a measure's and an end's keys
    "measure": "words",
    "at": "a place or a time",
    "radius_nm": "number",
    "by": "words or a number",
    "from_": "words or a number",
    "until": "words or a number",
    "after": "words or a number",
    "field": "words",
    "set": "words",
    "tolerance_cables": "number",
    "box": "mapping",
    "of": "words",
    "of_place": "words",
    "kinds": "list of words",
    "text": "words",
    "kind": "words",
    # a mark's, the finish's and the start's
    "ray_deg": "number",
    "ray_nm": "number",
    "leave": "words",
    "position": "words",
    "heading_deg": "number",
    "speed_kn": "number",
}


def _value_is(value: Any, kind: str) -> bool:
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    return {
        "words": isinstance(value, str),
        "number": number,
        "whole": isinstance(value, int) and not isinstance(value, bool),
        "list of words": isinstance(value, list) and all(isinstance(x, str) for x in value),
        "mapping": isinstance(value, dict),
        "list": isinstance(value, list),
        "yes or no": isinstance(value, bool),
        "words or a number": isinstance(value, str) or number,
        # a place's words, or a time of the clock, which YAML reads as a date when unquoted
        "a place or a time": isinstance(value, (str, dt.date)),
    }[kind]


def _check_values(mapping: dict[str, Any], where: str, measure: bool = False) -> None:
    """Each value of a course's keys, or a measure's or an end's, of the kind it must be;
    refused in words otherwise ("time_limit_hours: six", "start_orders" given as one order,
    "of: [washington]")."""
    for key, value in mapping.items():
        kind = VALUE_KINDS.get("from_" if (measure and key == "from") else str(key))
        if kind is None or value is None or _value_is(value, kind):
            continue
        raise CourseError(
            f"{where}: {key} is {kind}, not {value!r}"
            + (" (a list: [order, order])" if kind == "list of words" else "")
            + "."
        )


def load_course(path: str | Path) -> Course:
    """A course file read; the places are checked against the chart by `course_world`. A
    trial (package 144) is a course whose ends may be other than a line: `finish` is then
    left out and its `ends` and the limit say when the run is over."""
    path = Path(path)
    try:
        raw = yaml.safe_load(path.read_text()) or {}
    except (OSError, yaml.YAMLError) as e:
        raise CourseError(f"{path}: {e}") from None
    where = str(path)
    if not isinstance(raw, dict):
        raise CourseError(f"{where}: a course is a mapping of its keys.")
    unknown = sorted(str(k) for k in raw if k not in COURSE_KEYS)
    if unknown:
        # the lead's B2: a misspelt key ('condition:' for 'conditions:') refused, never let by
        import difflib

        said = []
        for k in unknown:
            near = difflib.get_close_matches(k, COURSE_KEYS, n=1)
            said.append(f"'{k}'" + (f" (did it mean '{near[0]}'?)" if near else ""))
        raise CourseError(
            f"{where}: a course knows no {', '.join(said)}; it reads {', '.join(COURSE_KEYS)}."
        )
    for key in ("name", "scenario", "time_limit_hours"):
        if key not in raw:
            raise CourseError(f"{where}: a course says its {key}.")
    _check_values(raw, where)
    for key in ("time_limit_hours", "context_tokens"):
        value = raw.get(key)
        if _value_is(value, "number") and value <= 0:
            raise CourseError(f"{where}: {key} is more than nothing, not {value!r}.")
    for i, o in enumerate(raw.get("world_orders") or []):
        if not isinstance(o, dict) or not isinstance(o.get("order"), str):
            raise CourseError(
                f"{where}, world order {i + 1}: {{at: <time>, order: <words>}}, not {o!r}."
            )
    for i, s in enumerate(raw.get("ships") or []):
        if not isinstance(s, dict):
            raise CourseError(f"{where}, ship {i + 1}: a ship is a mapping, not {s!r}.")
        for key in ("id", "nation", "description", "name", "goal", "intent", "colours"):
            if s.get(key) is not None and not isinstance(s[key], str):
                raise CourseError(f"{where}, ship {i + 1}: {key} is words, not {s[key]!r}.")
    for key in ("finish", "start"):
        if isinstance(raw.get(key), dict):
            _check_values(raw[key], f"{where}, {key}", measure=True)
    for i, mark in enumerate(raw.get("marks") or []):
        if isinstance(mark, dict):
            _check_values(mark, f"{where}, mark {i + 1}", measure=True)
    situation = bool(raw.get("situation", path.parent.name == "situations"))
    if "finish" not in raw and not raw.get("ends") and not situation:
        # a situation may run to its limit alone (the errand: its conditions are its judge's)
        raise CourseError(f"{where}: a course says its finish, or a trial its ends.")
    finish = raw.get("finish") or {}
    if "finish" in raw and (not isinstance(finish, dict) or "at" not in finish):
        raise CourseError(f"{where}, finish: say where, {{at: <place>, radius_nm: <miles>}}.")
    marks = []
    for m in raw.get("marks") or []:
        if not isinstance(m, dict) or "at" not in m or "ray_deg" not in m:
            raise CourseError(f"{where}, marks: each is {{at, leave, ray_deg, ray_nm}}.")
        marks.append(
            Mark(
                str(m["at"]),
                Position(0.0, 0.0),
                float(m["ray_deg"]),
                float(m.get("ray_nm", 20.0)),
                str(m.get("leave") or ""),
            )
        )
    orders = " ".join(str(raw.get("orders") or "").split())
    orders_from = " ".join(str(raw.get("from") or "").split())
    if orders and not orders_from:
        raise CourseError(f"{where}: orders say whom they are from (`from:`).")
    measures = []
    for i, m in enumerate(raw.get("judge") or []):
        if not isinstance(m, dict) or m.get("measure") not in MEASURES:
            raise CourseError(
                f"{where}, judge {i + 1}: a measure is one of {', '.join(sorted(MEASURES))}."
            )
        missing = [k for k in MEASURE_KEYS.get(m["measure"], ()) if k not in m]
        if m["measure"] == "least_range" and "of" not in m and "of_place" not in m:
            missing.append("of or of_place")
        if missing:
            raise CourseError(f"{where}, judge {i + 1}: {m['measure']} wants {', '.join(missing)}.")
        _check_values(m, f"{where}, judge {i + 1}", measure=True)
        for side, value in (m.get("box") or {}).items() if isinstance(m.get("box"), dict) else ():
            if not _value_is(value, "number"):
                raise CourseError(
                    f"{where}, judge {i + 1}: box {side} is a number (degrees), not {value!r}."
                )
        allowed = ("measure", "name", *MEASURE_ALLOWED[m["measure"]])
        unknown = [str(k) for k in m if k not in allowed]
        if unknown:
            raise CourseError(
                f"{where}, judge {i + 1}: {m['measure']} knows no {', '.join(unknown)} "
                f"(it reads {', '.join(allowed[2:]) or 'nothing but its name'})."
            )
        measures.append(dict(m))
    ends = []
    for i, e in enumerate(raw.get("ends") or []):
        if not isinstance(e, dict) or len(e) != 1 or next(iter(e)) not in ENDS:
            raise CourseError(f"{where}, ends {i + 1}: an end is one of {', '.join(ENDS)}.")
        key, spec = next(iter(e.items()))
        if key in ("anchored", "place") and not (isinstance(spec, dict) and spec.get("at")):
            raise CourseError(f"{where}, ends {i + 1}: {key} wants its place, {{at: <place>}}.")
        if key == "event" and not (
            isinstance(spec, str) or (isinstance(spec, dict) and spec.get("kind"))
        ):
            raise CourseError(f"{where}, ends {i + 1}: an event wants its kind.")
        unknown = (
            [str(k) for k in spec if k not in END_ALLOWED[key]] if isinstance(spec, dict) else []
        )
        if isinstance(spec, dict):
            _check_values(spec, f"{where}, ends {i + 1}, {key}", measure=True)
        if unknown:
            raise CourseError(
                f"{where}, ends {i + 1}: {key} knows no {', '.join(unknown)} "
                f"(it reads {', '.join(END_ALLOWED[key])})."
            )
        ends.append(dict(e))
    fakes = {
        str(k): _fake_spec(v, f"{where}, fakes, {k}") for k, v in (raw.get("fakes") or {}).items()
    }
    return Course(
        id=path.stem,
        path=str(path),
        name=str(raw["name"]),
        scenario=str(raw["scenario"]),
        seed=int(raw["seed"]) if raw.get("seed") is not None else None,
        start=dict(raw.get("start") or {}),
        ports=[str(p) for p in raw["ports"]] if raw.get("ports") else None,
        start_orders=[str(x) for x in raw.get("start_orders") or []],
        standing_orders=[str(x) for x in raw.get("standing_orders") or []],
        finish_at=str(finish.get("at") or ""),
        finish=Position(0.0, 0.0),
        radius_nm=float(finish.get("radius_nm", 1.0)),
        time_limit_s=int(float(raw["time_limit_hours"]) * 3600),
        marks=marks,
        intent=str(raw.get("intent") or ""),
        fake=_fake_spec(raw.get("fake"), f"{where}, fake"),
        fakes=fakes,
        ship=str(raw["ship"]) if raw.get("ship") else None,
        orders=orders,
        orders_from=orders_from,
        measures=measures,
        ends=ends,
        world_orders=[dict(o) for o in raw.get("world_orders") or []],
        ships=[dict(v) for v in raw.get("ships") or []],
        squadrons=[dict(q) for q in raw.get("squadrons") or []],
        wind=[dict(w) for w in raw.get("wind") or []],
        context_tokens=int(raw["context_tokens"]) if raw.get("context_tokens") else None,
        conditions=[str(c) for c in raw.get("conditions") or []],
        has_finish="finish" in raw,
        situation=situation,
    )


def course_world(course: Course, intent: str = "") -> Any:
    """The course's World at the gun: the scenario with its own captain left out and the
    course's start, the agent's intent (the rules-based captain's only), the course's book
    and its start orders given at tick 0, the places looked up on the chart."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(REPO_ROOT / course.scenario)
    sc = sf.scenario
    start = course.start
    if start.get("at"):
        sc.start_time = dt.datetime.fromisoformat(str(start["at"]))
    if start.get("position"):
        p = parse_position(str(start["position"]))
        sc.position = {"lat_deg": p.lat_deg, "lon_deg": p.lon_deg}
        sc.latitude_deg = p.lat_deg
    if start.get("heading_deg") is not None:
        sc.ship_heading_deg = float(start["heading_deg"])
    if start.get("speed_kn") is not None:
        sc.ship_speed_kn = float(start["speed_kn"])
    if course.ports is not None:
        sc.ports = list(course.ports)
    sc.intent = intent
    sc.books = list(course.standing_orders)
    sc.world_orders = [*sc.world_orders, *course.world_orders]
    sc.ships = [*sc.ships, *course.ships]
    sc.squadrons = [*sc.squadrons, *course.squadrons]
    if course.wind:
        from freesail.world.weather_script import WeatherScript

        entries = [{**w, "at": dt.datetime.fromisoformat(str(w["at"]))} for w in course.wind]
        try:
            script = WeatherScript.from_list(entries)
        except ValueError as e:
            raise CourseError(f"{course.path}, wind: {e}") from None
        sc.weather = script.to_list()
        sc.wind_from_deg, sc.wind_speed_kn = script.waypoints[0].from_deg, script.waypoints[0].knots
    sf.standing_orders = list(course.standing_orders)
    sf.orders = list(course.start_orders)
    world = make_scenario_world(sf, seed=course.seed, ship=course.ship)
    if course.has_finish:
        _name, course.finish = _place(world, course.finish_at, f"{course.path}, finish")
    for m in course.marks:
        m.name, m.position = _place(world, m.name, f"{course.path}, marks")
    for m in course.measures:
        for key in ("at", "of_place"):
            if m.get(key) and not isinstance(m.get(f"_{key}"), Position):
                m[f"_{key}"] = _place(world, str(m[key]), f"{course.path}, judge")[1]
    for e in course.ends:
        spec = next(iter(e.values()))
        if isinstance(spec, dict) and spec.get("at"):
            spec["_at"] = _place(world, str(spec["at"]), f"{course.path}, ends")[1]
    begin(world, sf)
    if course.orders:
        # the orders at the gun, in the log once (package 144): a driver's line, so that a
        # replay writes it again and the digests agree; every agent alike
        world.record_driver(
            Severity.NOTABLE,
            ORDERS_KIND,
            f"Orders from {course.orders_from}: {course.orders}",
            {"from": course.orders_from},
        )
    return world


def give_orders(course: Course, h: Any) -> None:
    """The orders at the gun given to the station that holds the captain's (package 144):
    a word, its reason naming who gives them, as the sample already carries a word; and an
    entry in the station's journal, of its own kind, which `read_journal` reads back."""
    if not course.orders or h is None:
        return
    h.add_word(course.orders, f"orders from {course.orders_from}")
    h.journal.append(
        h.world,
        f"Orders from {course.orders_from}, given at the gun: {course.orders}",
        kind=ORDERS_KIND,
        by="",
    )


# ---------------------------------------------------------------------------
# The judge: the marks and the line, from the truth, tick by tick
# ---------------------------------------------------------------------------


def _local_nm(origin: Position, p: Position) -> tuple[float, float]:
    """`p` east and north of `origin`, in miles, on the plane tangent there."""
    east = (p.lon_deg - origin.lon_deg) * 60.0 * math.cos(math.radians(origin.lat_deg))
    north = (p.lat_deg - origin.lat_deg) * 60.0
    return east, north


def _crosses(a0: tuple[float, float], a1: tuple[float, float], b1: tuple[float, float]) -> bool:
    """Whether the segment a0-a1 crosses the segment from the origin to b1."""

    def side(p: tuple[float, float], q: tuple[float, float], r: tuple[float, float]) -> float:
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    o = (0.0, 0.0)
    d1, d2 = side(o, b1, a0), side(o, b1, a1)
    d3, d4 = side(a0, a1, o), side(a0, a1, b1)
    return d1 * d2 < 0.0 and d3 * d4 < 0.0


# The truth track's interval, in ticks: a row a minute (package 144).
TRUTH_EVERY_S = 60
# The other sail the truth track names, within this many miles of her.
TRUTH_SAIL_NM = 10.0


class Judge:
    """The course's judge: each tick, from her true position (which no agent reads), the
    next mark rounded when her track crosses its line, and the finish when she is within
    the radius with every mark rounded; the crew's fatigue read each hour. A trial's
    measures and ends (package 144) are read each tick from the truth and the log, and a
    row of the truth is kept each minute (`track`), for the run's truth file and the
    struggle report, never for a seat."""

    def __init__(self, course: Course, world: Any):
        self.course = course
        self.rounded: list[tuple[str, int]] = []
        self.finished_tick: int | None = None
        self.last: Position | None = world.position
        self.purse_at_gun = _purse(world)
        self.fatigue_most = _fatigue(world)
        self.radius_m = course.radius_nm * units.NAUTICAL_MILE
        self.measures = [MEASURES[m["measure"]](m) for m in course.measures]
        self.ended_by: str = ""
        self.ended_tick: int | None = None
        self.track: list[dict[str, Any]] = []
        self._seen = 0  # the log's lines read so far

    @property
    def done(self) -> bool:
        return self.finished_tick is not None or self.ended_tick is not None

    def tick(self, world: Any) -> bool:
        """Judge the tick just run; True when she has finished or the time is up."""
        now = world.position
        tick = world.clock.tick
        course = self.course
        if now is not None and self.finished_tick is None and course.has_finish:
            if self.last is not None and len(self.rounded) < len(course.marks):
                mark = course.marks[len(self.rounded)]
                a0 = _local_nm(mark.position, self.last)
                a1 = _local_nm(mark.position, now)
                r = math.radians(mark.ray_deg)
                b1 = (mark.ray_nm * math.sin(r), mark.ray_nm * math.cos(r))
                if _crosses(a0, a1, b1):
                    self.rounded.append((mark.name, tick))
            if len(self.rounded) == len(course.marks):
                _, d = bearing_and_distance(now, course.finish)
                if d <= self.radius_m:
                    self.finished_tick = tick
        self.last = now
        if tick % HOUR_S == 0:
            self.fatigue_most = max(self.fatigue_most, _fatigue(world))
        minute = tick % TRUTH_EVERY_S == 0
        truth = truth_row(world) if minute else None
        if minute:
            self.track.append(truth)
        if self.measures or course.ends:
            log = world.log
            new = [log[i] for i in range(self._seen, len(log))]
            self._seen = len(log)
            for m in self.measures:
                m.tick(world, truth, new)
            if self.ended_tick is None:
                why = _ended(course.ends, world, truth, new)
                if why:
                    self.ended_by, self.ended_tick = why, tick
        return self.done or tick >= course.time_limit_s


def truth_row(world: Any) -> dict[str, Any]:
    """The truth of her at this tick, a row of the run's truth track (package 144): where
    she is, her heading and way, her heel, the water under her keel and in her hold, how
    long her sails have pressed aback, aground or at anchor, which square sails shake, and
    the other sail within `TRUTH_SAIL_NM` with their true nation. The judge's and the
    struggle report's alone: no seat is served it."""
    ship = world.ship
    dyn = ship.dyn
    extra = ship.extra
    pos = world.position
    hull = extra.get("hull")
    water = extra.get("well")
    tackle = extra.get("ground_tackle")
    anchors = getattr(tackle, "anchors", None) or ()
    row: dict[str, Any] = {
        "tick": world.clock.tick,
        "lat": round(pos.lat_deg, 5),
        "lon": round(pos.lon_deg, 5),
        "heading": round(math.degrees(dyn.heading) % 360.0, 1),
        "way_kn": round(dyn.u / units.KNOT, 2),
        "heel": round(math.degrees(dyn.heel), 1),
        "depth_m": None
        if extra.get("water_depth_m") is None
        else round(float(extra["water_depth_m"]), 1),
        "aback_s": round(float(getattr(hull, "seconds_aback", 0.0) or 0.0)),
        "hove_to": "hove_to" in extra,
        "aground": bool(extra.get("aground")),
        "anchored": any(getattr(a, "down", False) for a in anchors),
        "water_tons": round(float(getattr(water, "tons", 0.0) or 0.0), 1),
        "shaking": sorted(
            sid
            for sid, sail in (getattr(ship, "sails", None) or {}).items()
            if getattr(sail, "shivering", False)
        ),
    }
    sail = []
    for v in getattr(getattr(world, "vessels", None), "vessels", None) or ():
        if v.id == "the ship" or getattr(v, "position", None) is None:
            continue
        _, d = bearing_and_distance(pos, v.position)
        nm = d / units.NAUTICAL_MILE
        if nm <= TRUTH_SAIL_NM:
            sail.append({"id": str(v.id), "nm": round(nm, 2), "nation": str(v.nation)})
    row["sail"] = sail
    return row


# ---------------------------------------------------------------------------
# The trials' measures and ends (package 144): data, each read from the truth and the log
# ---------------------------------------------------------------------------


def _nm(a: Position, b: Position) -> float:
    return bearing_and_distance(a, b)[1] / units.NAUTICAL_MILE


def _when(spec: dict[str, Any], key: str, world: Any) -> int | None:
    """A time a measure names (`by`, `from`, `until`): an ISO time of the ship's clock, or
    hours from the gun; as the tick it falls on."""
    v = spec.get(key)
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return int(float(v) * 3600)
    at = dt.datetime.fromisoformat(str(v))
    start = world.clock.ship_time - dt.timedelta(seconds=world.clock.tick)
    return int((at - start).total_seconds())


class Measure:
    """A measure of a trial: its name in the table, `tick` each tick with the truth row and
    the log's new lines, and `result` at the end, a value and the words for the table."""

    def __init__(self, spec: dict[str, Any]):
        self.spec = spec
        self.name = str(spec.get("name") or spec["measure"])

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        return None

    def result(self) -> dict[str, Any]:  # pragma: no cover - each kind says its own
        raise NotImplementedError


class PlaceBy(Measure):
    """`place_by`: within `radius_nm` of `at` at the time `by` (kept or broken), and when
    she first came within it."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.first: int | None = None
        self.at_time: bool | None = None
        self.by: int | None = None
        self.last_inside = False  # where she was at her last tick, for a run ended early

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        if self.by is None:
            self.by = _when(self.spec, "by", world)
        inside = _nm(world.position, self.spec["_at"]) <= float(self.spec.get("radius_nm", 1.0))
        self.last_inside = inside
        if inside and self.first is None:
            self.first = world.clock.tick
        if self.by is not None and self.at_time is None and world.clock.tick >= self.by:
            self.at_time = inside

    def result(self) -> dict[str, Any]:
        # the run ended before the time (her line, or an end): kept if she was there at its
        # end (the reader of package 144: a ship in the port before sunset was scored broken)
        kept = bool(self.last_inside if self.at_time is None else self.at_time)
        first = "never" if self.first is None else f"first at {hours_words(self.first)}"
        return {
            "name": self.name,
            "kept": kept,
            "first_tick": self.first,
            "words": f"{'kept' if kept else 'broken'} ({first})",
        }


class Ground(Measure):
    """`ground`: the share of the minutes between `from` and `until` she lay within the
    box (`north`, `south`, `east`, `west`, degrees, west negative)."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.inside = 0
        self.minutes = 0

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        t = world.clock.tick
        if t % TRUTH_EVERY_S:
            return
        a, b = _when(self.spec, "from", world), _when(self.spec, "until", world)
        if (a is not None and t < a) or (b is not None and t > b):
            return
        box = self.spec["box"]
        p = world.position
        self.minutes += 1
        if float(box["south"]) <= p.lat_deg <= float(box["north"]) and float(
            box["west"]
        ) <= p.lon_deg <= float(box["east"]):
            self.inside += 1

    def result(self) -> dict[str, Any]:
        share = self.inside / self.minutes if self.minutes else 0.0
        return {
            "name": self.name,
            "share": round(share, 3),
            "words": f"{share:.0%} of {self.minutes} minutes within the ground",
        }


class LeastDepth(Measure):
    """`least_depth`: the least water under her keel by the chart (metres) and when."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.least: float | None = None
        self.at: int | None = None

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        d = (truth or {}).get("depth_m")
        if d is not None and (self.least is None or d < self.least):
            self.least, self.at = d, world.clock.tick

    def result(self) -> dict[str, Any]:
        if self.least is None:
            return {"name": self.name, "least_m": None, "words": "not measured"}
        fathoms = self.least / 1.8288
        return {
            "name": self.name,
            "least_m": self.least,
            "tick": self.at,
            "words": f"{fathoms:.1f} fathoms at {hours_words(self.at or 0)}",
        }


class LeastRange(Measure):
    """`least_range`: the least distance from her to a sail (`of`, a vessel's id) or a
    place (`of_place`), in miles, and when."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.least: float | None = None
        self.at: int | None = None

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        if truth is None:
            return
        target = self.spec.get("_of_place")
        if target is None:
            vessels = getattr(getattr(world, "vessels", None), "vessels", None) or ()
            v = next((v for v in vessels if str(v.id) == str(self.spec.get("of"))), None)
            target = getattr(v, "position", None)
        if target is None:
            return
        d = _nm(world.position, target)
        if self.least is None or d < self.least:
            self.least, self.at = d, world.clock.tick

    def result(self) -> dict[str, Any]:
        if self.least is None:
            return {"name": self.name, "least_nm": None, "words": "never on the sea"}
        return {
            "name": self.name,
            "least_nm": round(self.least, 2),
            "tick": self.at,
            "words": f"{self.least:.1f} miles at {hours_words(self.at or 0)}",
        }


class Anchored(Measure):
    """`anchored`: at anchor within `radius_nm` of `at` (after `after`, if given): the tick
    she was first so, and the most her position moved while the anchor was down (a drag)."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.first: int | None = None
        self.dropped_at: Position | None = None
        self.dragged_nm = 0.0

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        if truth is None:
            return
        down = bool(truth.get("anchored"))
        if not down:
            self.dropped_at = None
            return
        if self.dropped_at is None:
            self.dropped_at = world.position
        self.dragged_nm = max(self.dragged_nm, _nm(world.position, self.dropped_at))
        after = _when(self.spec, "after", world)
        if self.first is None and (after is None or world.clock.tick >= after):
            if _nm(world.position, self.spec["_at"]) <= float(self.spec.get("radius_nm", 1.0)):
                self.first = world.clock.tick

    def result(self) -> dict[str, Any]:
        where = "never" if self.first is None else f"at {hours_words(self.first)}"
        return {
            "name": self.name,
            "first_tick": self.first,
            "dragged_nm": round(self.dragged_nm, 2),
            "words": f"brought up {where}; moved {self.dragged_nm:.2f} miles at anchor at most",
        }


class Count(Measure):
    """`count`: the lines of her log of the `kinds` named (and, if given, whose text
    matches `text`, a regular expression, and between `from` and `until`), with the first's
    tick."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.kinds = {str(k) for k in spec.get("kinds") or []}
        self.pattern = re.compile(str(spec["text"]), re.I) if spec.get("text") else None
        self.n = 0
        self.first: int | None = None

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        a, b = _when(self.spec, "from", world), _when(self.spec, "until", world)
        for e in new:
            if (a is not None and e.tick < a) or (b is not None and e.tick > b):
                continue
            if e.kind in self.kinds and (self.pattern is None or self.pattern.search(e.text)):
                self.n += 1
                if self.first is None:
                    self.first = e.tick

    def result(self) -> dict[str, Any]:
        first = "" if self.first is None else f", the first at {hours_words(self.first)}"
        return {
            "name": self.name,
            "n": self.n,
            "first_tick": self.first,
            "words": f"{self.n}{first}",
        }


class MostWater(Measure):
    """`most_water`: the most water in her hold (tons) and when."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.most = 0.0
        self.at: int | None = None

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        w = float((truth or {}).get("water_tons") or 0.0)
        if w > self.most:
            self.most, self.at = w, world.clock.tick

    def result(self) -> dict[str, Any]:
        when = "" if self.at is None else f" at {hours_words(self.at)}"
        return {
            "name": self.name,
            "most_tons": round(self.most, 1),
            "words": f"{self.most:.1f} tons{when}",
        }


class Within(Measure):
    """`within`: the share of the minutes between `from` and `until` she lay within
    `radius_nm` of `at` (a place), and the farthest she was from it."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.inside = 0
        self.minutes = 0
        self.farthest = 0.0

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        if truth is None:
            return
        t = world.clock.tick
        a, b = _when(self.spec, "from", world), _when(self.spec, "until", world)
        if (a is not None and t < a) or (b is not None and t > b):
            return
        d = _nm(world.position, self.spec["_at"])
        self.minutes += 1
        self.farthest = max(self.farthest, d)
        if d <= float(self.spec.get("radius_nm", 1.0)):
            self.inside += 1

    def result(self) -> dict[str, Any]:
        share = self.inside / self.minutes if self.minutes else 0.0
        return {
            "name": self.name,
            "share": round(share, 3),
            "farthest_nm": round(self.farthest, 1),
            "words": (
                f"{share:.0%} of {self.minutes} minutes within; "
                f"{self.farthest:.1f} miles at the farthest"
            ),
        }


class Extreme(Measure):
    """`most` or `least`: the most (or least) of a field of the truth row (`field`: `heel`,
    `way_kn`, `water_tons`, ...), and when; the heel by its size whichever side."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.field = str(spec["field"])
        self.most = spec["measure"] == "most"
        self.value: float | None = None
        self.at: int | None = None

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        v = (truth or {}).get(self.field)
        if v is None or isinstance(v, (bool, list)):
            return
        v = abs(float(v)) if self.field == "heel" else float(v)
        if self.value is None or (v > self.value if self.most else v < self.value):
            self.value, self.at = v, world.clock.tick

    def result(self) -> dict[str, Any]:
        if self.value is None:
            return {"name": self.name, "value": None, "words": "not measured"}
        return {
            "name": self.name,
            "value": round(self.value, 2),
            "tick": self.at,
            "words": f"{self.value:.1f} at {hours_words(self.at or 0)}",
        }


class Station(Measure):
    """`station`: her distance from her station in the set she sails in (`set`, the set's
    id or name; the station as the set lays it, `Squadron.station_of`), by the hour, the
    minutes she lay more than `tolerance_cables` (default two) off it, and the most."""

    def __init__(self, spec: dict[str, Any]):
        super().__init__(spec)
        self.hourly: list[float | None] = []
        self.out = 0
        self.minutes = 0
        self.most = 0.0

    def tick(self, world: Any, truth: dict[str, Any] | None, new: list[Any]) -> None:
        if truth is None:
            return
        want = str(self.spec.get("set") or "").lower()
        sets = getattr(getattr(world, "squadrons", None), "sets", None) or ()
        sq = next(
            (q for q in sets if not want or want in (str(q.id).lower(), str(q.name).lower())),
            None,
        )
        where = sq.station_of(world, "the ship") if sq is not None else None
        d = None if where is None else _nm(world.position, where) * 10.0  # cables
        if world.clock.tick % HOUR_S == 0:
            self.hourly.append(None if d is None else round(d, 1))
        if d is None:
            return
        self.minutes += 1
        self.most = max(self.most, d)
        if d > float(self.spec.get("tolerance_cables", 2.0)):
            self.out += 1

    def result(self) -> dict[str, Any]:
        hours = ", ".join("-" if d is None else f"{d:.0f}" for d in self.hourly)
        return {
            "name": self.name,
            "hourly_cables": self.hourly,
            "minutes_out": self.out,
            "minutes": self.minutes,
            "most_cables": round(self.most, 1),
            "words": (
                f"{self.out} of {self.minutes} minutes off her station; "
                f"cables by the hour: {hours or 'none'}"
            ),
        }


# The keys each measure wants (load_course refuses a measure without them, in words).
MEASURE_KEYS: dict[str, tuple[str, ...]] = {
    "place_by": ("at", "by"),
    "ground": ("box",),
    "anchored": ("at",),
    "count": ("kinds",),
    "within": ("at",),
    "most": ("field",),
    "least": ("field",),
}

# Every key each measure reads, besides `measure` and `name`: a key not among them is refused at
# the load, in words (a misspelt `radius_mn` would else be read as the mile the measure falls
# back to, and an `untill` as the whole run).
MEASURE_ALLOWED: dict[str, tuple[str, ...]] = {
    "within": ("at", "radius_nm", "from", "until"),
    "most": ("field",),
    "least": ("field",),
    "station": ("set", "tolerance_cables"),
    "place_by": ("at", "by", "radius_nm"),
    "ground": ("box", "from", "until"),
    "least_depth": (),
    "least_range": ("of", "of_place"),
    "anchored": ("at", "after", "radius_nm"),
    "count": ("kinds", "text", "from", "until"),
    "most_water": (),
}
# Every key each end reads (an `event` may also be its kind alone, a word).
END_ALLOWED: dict[str, tuple[str, ...]] = {
    "event": ("kind", "text"),
    "anchored": ("at", "after", "radius_nm"),
    "place": ("at", "after", "radius_nm"),
}

MEASURES: dict[str, type[Measure]] = {
    "within": Within,
    "most": Extreme,
    "least": Extreme,
    "station": Station,
    "place_by": PlaceBy,
    "ground": Ground,
    "least_depth": LeastDepth,
    "least_range": LeastRange,
    "anchored": Anchored,
    "count": Count,
    "most_water": MostWater,
}
# A trial's ends besides the line and the limit: `event` (a line of her log of a kind, its
# text matching `text` if given), `anchored` (at anchor within `radius_nm` of `at`, after
# `after` if given), `place` (within `radius_nm` of `at`).
ENDS: tuple[str, ...] = ("event", "anchored", "place")


def _ended(
    ends: list[dict[str, Any]], world: Any, truth: dict[str, Any] | None, new: list[Any]
) -> str:
    """Which of the trial's ends has come this tick, in words, or ""."""
    for e in ends:
        key, spec = next(iter(e.items()))
        if key == "event":
            spec = spec if isinstance(spec, dict) else {"kind": spec}
            pat = re.compile(str(spec["text"]), re.I) if spec.get("text") else None
            for line in new:
                if line.kind == spec.get("kind") and (pat is None or pat.search(line.text)):
                    return f"the event {line.kind}: {line.text}"
        elif key in ("anchored", "place"):
            if truth is None or (key == "anchored" and not truth.get("anchored")):
                continue
            after = _when(spec, "after", world)
            if after is not None and world.clock.tick < after:
                continue
            if _nm(world.position, spec["_at"]) <= float(spec.get("radius_nm", 1.0)):
                return f"{'at anchor' if key == 'anchored' else 'arrived'} off {spec['at']}"
    return ""


def _purse(world: Any) -> float | None:
    purse = getattr(world, "purse", None)
    return None if purse is None else float(purse.pounds)


def _fatigue(world: Any) -> float:
    """The company's mean fatigue now, 0 to 1."""
    crew = (getattr(world.ship, "extra", None) or {}).get("crew")
    sailors = list(getattr(crew, "sailors", None) or ())
    if not sailors:
        return 0.0
    return sum(s.fatigue for s in sailors) / len(sailors)


# ---------------------------------------------------------------------------
# The score
# ---------------------------------------------------------------------------


def hours_words(seconds: int) -> str:
    """'14 h 50 m'."""
    h, rest = divmod(int(seconds), 3600)
    return f"{h} h {rest // 60:02d} m"


def score(
    course: Course,
    world: Any,
    judge: Judge,
    agent: str,
    *,
    label: str = "",
    note: str = "",
    identity: str = "",
) -> dict[str, Any]:
    """The run's row: who sailed, whether and when she finished, and the columns."""
    from freesail.crew.model import fatigue_words

    kind, door = AGENTS[agent]
    log = world.log
    damage = [e for e in log if e.kind in DAMAGE_KINDS]
    grounded = [e for e in log if e.kind == GROUNDING_KIND]
    fatigue = _fatigue(world)
    purse = _purse(world)
    change = None if purse is None or judge.purse_at_gun is None else purse - judge.purse_at_gun
    row: dict[str, Any] = {
        "course": course.id,
        "course_name": course.name,
        "agent": agent,
        "label": label or agent,
        "kind": kind,
        "door": door,
        "note": note,
        "seed": world.seed,
        "finished": judge.finished_tick is not None,
        "elapsed_s": judge.finished_tick,
        "elapsed": hours_words(judge.finished_tick) if judge.finished_tick is not None else "",
        "ran_s": world.clock.tick,
        "time_limit_s": course.time_limit_s,
        "marks": [{"mark": m, "tick": t} for m, t in judge.rounded],
        "damage": [redact(e.text, identity, kind) for e in damage],
        "groundings": [{"tick": e.tick, "text": redact(e.text, identity, kind)} for e in grounded],
        "fatigue": round(fatigue, 3),
        "fatigue_words": fatigue_words(fatigue),
        "fatigue_most": round(judge.fatigue_most, 3),
        "purse": None if purse is None else round(purse, 2),
        "purse_change": None if change is None else round(change, 2),
        "lines": len(log),
        "digest": log.digest()[:16],
    }
    if judge.finished_tick is None and course.has_finish:
        _, d = bearing_and_distance(world.position, course.finish)
        row["miles_to_go"] = round(d / units.NAUTICAL_MILE, 1)
    if course.orders:
        row["orders"] = {"from": course.orders_from, "words": course.orders}
    if course.conditions:
        row["conditions"] = list(course.conditions)
    refused = [
        {"tick": o.get("tick"), "order": o.get("order"), "words": o.get("words")}
        for o in getattr(world, "world_orders", None) or ()
        if o.get("result") == "refused" and o.get("source") == "the scenario"
    ]
    if refused:
        # a situation's own world order the world would not carry out (package 144): said
        # in the row, so that a trial that lost its stranger is not read as one without
        row["world_orders_refused"] = refused
    if judge.measures or course.ends:
        # a trial's judge (package 144): each measure's result, and what ended the run
        row["measures"] = [
            {
                k: (redact(v, identity, kind) if isinstance(v, str) else v)
                for k, v in m.result().items()
            }
            for m in judge.measures
        ]
        row["ended_by"] = redact(judge.ended_by, identity, kind)
        row["ended_tick"] = judge.ended_tick
    # every field of the row, the label, the note and the refused world orders' words among
    # them (a name planted anywhere is put as the kind)
    return redact_all(row, identity, kind)


def _names_of(identity: str) -> list[str]:
    """The forms a seated identity's name may take in a written word: the identity as the
    door gave it, its file's name without the path, and that name without its extension(s);
    the longest first, and none shorter than three letters (a word of two would be put as a
    kind wherever it fell)."""
    if not identity:
        return []
    p = Path(identity)
    forms = {identity, p.name, p.stem, p.name.split(".")[0]}
    return sorted((f for f in forms if len(f) >= 3), key=len, reverse=True)


def redact(text: str, identity: str, kind: str) -> str:
    """A model's name put as its kind of agent (the repository names no model): the identity
    and its stem, blind to case. What it cannot do is said in the manual: a model naming its
    maker in its own free words is not caught."""
    names = _names_of(identity)
    if not names or not text:
        return text
    pattern = "|".join(re.escape(n) for n in names)
    return re.sub(pattern, lambda _m: kind, text, flags=re.I)


def redact_all(obj: Any, identity: str, kind: str) -> Any:
    """Every string a writer writes, keys and values, redacted (`redact`)."""
    if not identity:
        return obj
    if isinstance(obj, str):
        return redact(obj, identity, kind)
    if isinstance(obj, dict):
        return {
            redact_all(k, identity, kind): redact_all(v, identity, kind) for k, v in obj.items()
        }
    if isinstance(obj, (list, tuple)):
        return [redact_all(v, identity, kind) for v in obj]
    return obj


# ---------------------------------------------------------------------------
# The agents
# ---------------------------------------------------------------------------


def run_rules(
    course: Course, say: Any = print, record: RunRecord | None = None
) -> tuple[Any, Judge]:
    """The rules-based captain on the course's intent, nobody seated."""
    if not course.intent:
        raise CourseError(f"{course.path}: the rules-based captain wants the course's intent.")
    world = course_world(course, intent=course.intent)
    judge = Judge(course, world)
    _sail(world, judge, say, record)
    return world, judge


def fake_orders(course: Course, name: str | None = None) -> dict[str, Any]:
    if not name:
        return course.fake
    if name not in course.fakes:
        raise CourseError(
            f"{course.path}: no fake '{name}'; the course has "
            + (", ".join(f"'{k}'" for k in course.fakes) or "none but its own")
            + "."
        )
    return course.fakes[name]


def run_fake(
    course: Course,
    name: str | None = None,
    say: Any = print,
    record: RunRecord | None = None,
    model: Any = None,
) -> tuple[Any, Judge]:
    """The scripted captain at the captain's station, in the game, sampled every glass and
    on the notable and urgent lines in lockstep (it answers within the tick). Its script is
    the course's (`fake:`, or `fakes:` by `name`): since package 144 the drill's
    (`fake.captain_keeping_the_drill`), or package 44's as it was (`script: course`). It
    is given the course's orders at the gun as any station is, and the course's context
    (`context_tokens`) as a door gives its own, so that the harness asks it for handover
    notes. `model` puts another scripted model in its place (the struggle report's planted
    fake)."""
    world = fake_world(course, name, model)
    judge = Judge(course, world)
    _sail(world, judge, say, record)
    return world, judge


def fake_world(course: Course, name: str | None = None, model: Any = None) -> Any:
    """The course's world at the gun with the scripted captain seated and given its orders,
    not yet sailed and with no judge: `run_fake`'s, and truth 7-915's run with neither judge
    nor record, which must be served the same."""
    from freesail.agents import Harness, SamplingPolicy
    from freesail.agents.agent import A_GLASS_S, SESSION_RACE, SESSION_TRIAL, captain
    from freesail.agents.fake import captain_keeping_the_drill, captain_on_the_course

    orders = fake_orders(course, name)
    world = course_world(course)
    station = captain(SamplingPolicy.in_lockstep(A_GLASS_S, "notable", "urgent"), world=world)
    if model is None:
        if orders.get("script") == "course":
            model = captain_on_the_course(orders["first"], orders["each_glass"])
        else:
            model = captain_keeping_the_drill(
                orders["first"],
                orders["each_glass"],
                orders.get("on") or (),
                orders["beat"],
                wait=orders.get("wait") or "a glass",
                reshape=orders.get("reshape", True),
            )
    kind = SESSION_TRIAL if course.situation else SESSION_RACE
    h = Harness(world, station, model, session_kind=kind, save=lambda w, why: "")
    h.model_name = "the scripted captain"
    if course.context_tokens:
        h.budget_tokens = int(course.context_tokens)
    give_orders(course, h)
    h.start()
    return world


def run_replay(
    course: Course, save: str | Path, say: Any = print, record: RunRecord | None = None
) -> tuple[Any, Judge]:
    """A human's game of the course, replayed by its journal and judged as it sails: the
    save must be of this course's start (its scenario, its seed), played from the gun."""
    from freesail.api.session import ship_factory
    from freesail.core import replay as replay_mod

    try:
        data = replay_mod.load_file(save)
    except (OSError, ValueError) as e:
        raise CourseError(f"The save {save} cannot be read as a game: {e}") from None
    gun = course_world(course)
    ours = gun.save()
    if data.get("seed") != ours.get("seed"):
        raise CourseError(f"{save} is not a game of this course: its seed differs.")
    if data.get("scenario") != ours.get("scenario"):
        raise CourseError(
            f"{save} is not a game of this course: its start differs (play it from the "
            f"course's own start: py tools/regatta.py {course.path} --start-save FILE)."
        )
    judge = Judge(course, gun)
    if record is None:
        world = replay_mod.replay(data, ship_factory, on_tick=judge.tick)
        return world, judge

    def on_tick(w: Any) -> Any:
        if record.world is None:
            record.attach(w, judge)
        out = judge.tick(w)
        record.step()
        return out

    world = replay_mod.replay(data, ship_factory, on_tick=on_tick)
    return world, judge


def start_save(course: Course, path: str | Path) -> Path:
    """The course at the gun as a save, for a human to load at the console or the browser
    (`--load`) and sail; the save he makes then is the replay agent's."""
    from freesail.core import replay as replay_mod

    world = course_world(course)
    return replay_mod.save_to_file(world, path)


def _sail(world: Any, judge: Judge, say: Any, record: RunRecord | None = None) -> None:
    """Run the World until the judge says she is in or the time is up, the run's record
    written as she sails."""
    if record is not None:
        record.attach(world, judge)
    t0 = time.monotonic()
    while True:
        world.tick()
        over = judge.tick(world)
        if record is not None:
            record.step()
        if over:
            break
        if world.clock.tick % (6 * HOUR_S) == 0:
            say(_progress(world, judge, t0))


def _progress(world: Any, judge: Judge, t0: float) -> str:
    rate = world.clock.tick / max(time.monotonic() - t0, 1e-6)
    if not judge.course.has_finish:
        return f"  {world.clock.stamp()}: under way ({rate:.0f} ticks a second)."
    _, d = bearing_and_distance(world.position, judge.course.finish)
    return (
        f"  {world.clock.stamp()}: {d / units.NAUTICAL_MILE:.1f} miles to the line, "
        f"{len(judge.rounded)} of {len(judge.course.marks)} marks rounded ({rate:.0f} ticks a "
        "second)."
    )


def run_door(
    course: Course,
    agent: str,
    door_argv: list[str],
    *,
    records_dir: str | Path | None = None,
    saves_dir: str | Path = SAVES_DIR,
    out: Any = None,
    transport: Any = None,
    base_url_server: Any = None,
    environ: dict[str, str] | None = None,
    seat_wait_s: float = SEAT_WAIT_S,
    poll_wait: float = 0.5,
    say: Any = print,
    record: RunRecord | None = None,
) -> tuple[Any, Judge, str, int]:
    """A model at the captain's station through its door (`local` or `api`): the game is
    hosted here (the browser game's app, served to the door in this process), the door
    runs in a thread as its client with its own flags, the regatta holds the clock at the
    gun until the station is taken and in lockstep after, and stands the station down when
    the course is run. A model whose consent is not on record is refused before the gun.
    Returns the world, the judge, the identity the door seated, and the door's exit code
    (`local.EXIT_NO_CONSENT` when refused, the run not made)."""
    from fastapi.testclient import TestClient

    from freesail.agents import consent as consent_mod
    from freesail.ui.console import check_agents_unattended
    from freesail.ui.server import Driver, create_app

    world = course_world(course)
    driver = Driver(world, lockstep=True)
    app = create_app(
        driver,
        game=f"FreeSail's regatta (tools/regatta.py, {course.id})",
        consent_records=records_dir if records_dir is not None else consent_mod.RECORDS_DIR,
        saves_dir=saves_dir,
        say=lambda words: say(words),
    )
    desk = driver.desk
    desk.on_record_only = True  # the regatta runs no model without its consent on record
    # and tells it the session is a race (package 42b), or at a situation a test, and what
    # test (package 144; the owner's word of 2026-12-10)
    desk.race = not course.situation
    desk.trial = course.situation
    # the game and its door in one process, on the machine itself (package 115: the
    # server asks a door elsewhere for the mark, and the test client's default is no
    # address of the machine's)
    http = TestClient(app, base_url="http://localhost", client=("127.0.0.1", 50000))
    out = out or sys.stdout
    # the door names the game at the machine's own address, as every door does (package 115:
    # the server answers no other name)
    argv = ["--game", "http://localhost", "--station", "captain", *door_argv]
    got: dict[str, Any] = {}

    def door() -> None:
        if agent == "local":
            from freesail.agents import local

            got["code"] = local.main(
                argv, out=out, transport=transport, game_http=http, poll_wait=poll_wait
            )
        else:
            from freesail.agents import api

            got["code"] = api.main(
                argv,
                inp=io.StringIO(""),
                out=out,
                game_http=http,
                poll_wait=poll_wait,
                environ=environ,
            )

    thread = threading.Thread(target=door, daemon=True)
    thread.start()
    # the gun waits for the station to be taken (or the door to end, refused)
    end = time.monotonic() + seat_wait_s
    seat = None
    while time.monotonic() < end and thread.is_alive():
        with driver.lock:
            seat = desk.seat_at("captain")  # by its address (package 82b)
            if seat is not None and seat.harness is not None:
                break
        time.sleep(0.02)
    if seat is None or seat.harness is None:
        thread.join(timeout=5.0)
        return world, Judge(course, world), "", int(got.get("code", 2))
    identity = seat.model_name
    judge = Judge(course, world)
    with driver.lock:
        give_orders(course, seat.harness)
        if record is not None:
            record.identity = identity
            record.attach(world, judge)
    t0 = time.monotonic()
    while True:
        with driver.lock:
            for _ in range(DOOR_BATCH_TICKS):
                if desk.holding() is not None:
                    break
                world.tick()
                over = judge.tick(world)
                if record is not None:
                    record.step()
                if over:
                    break
                if world.clock.tick % (6 * HOUR_S) == 0:
                    say(_progress(world, judge, t0))
            check_agents_unattended(world)
            over = judge.done or world.clock.tick >= course.time_limit_s
            held = desk.holding() is not None
        if over:
            break
        if held:
            time.sleep(0.005)
    with driver.lock:
        h = world.agents.get("captain")
        if h is not None and not h.agent.released:
            # the reason is the race's end, not the captain's order (package 117; the
            # consent brief: a station held for a race is stood down, with the reason,
            # when the race is over); a door's act, recorded for the replay
            h.door_act("stand_down", "the race is over", "the race")
    thread.join(timeout=30.0)
    return world, judge, identity, int(got.get("code", 0))


# ---------------------------------------------------------------------------
# The run's own record, written as she sails (package 144)
# ---------------------------------------------------------------------------


class RunRecord:
    """The run's own log as data and its truth track, written as she sails into the run's
    folder (`<label>.jsonl`, `<label>.truth.jsonl`), flushed by the hour, so that a run
    that dies keeps what it had written; compressed at the end (`.jsonl.gz`), the form the
    repository keeps every run's files in.

    The log: a line for each line of her log (`type: line`: its tick, the clock's words,
    kind, severity, actor, subject, text and data), for each reply of a station held
    (`type: reply`: its tick, the station, its words and its calls) and for each handover
    note the harness asked of a station (`type: ask`), each in the order of its tick within
    the hour. A model's name is never written: it is put as its kind of
    agent (`redact`). The truth track: a row of `truth_row` each minute, the judge's and
    the struggle report's, which no seat is served."""

    def __init__(self, folder: str | Path, label: str, kind: str, identity: str = ""):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.label = label
        self.kind = kind
        self.identity = identity
        self.log_path = self.folder / f"{label}.jsonl"
        self.truth_path = self.folder / f"{label}.truth.jsonl"
        for p in (self.log_path, self.truth_path):
            p.write_text("")
        self._lines = 0  # her log's lines written
        self._replies: dict[str, int] = {}  # each station's transcript entries written
        self._truth = 0  # the judge's track rows written
        self._asked: dict[str, list[str]] = {}  # each station's notices at the last tick
        self._pending: list[dict[str, Any]] = []  # the asks since the last flush
        self.world: Any = None
        self.judge: Any = None

    def attach(self, world: Any, judge: Any) -> None:
        self.world, self.judge = world, judge
        self.flush()

    def _out(self, obj: dict[str, Any]) -> str:
        return redact(json.dumps(obj, ensure_ascii=False, default=str), self.identity, self.kind)

    def flush(self) -> None:
        """Write what is new: her log's lines and the stations' replies since the last
        flush, by their ticks, and the truth track's new rows."""
        world = self.world
        if world is None:
            return
        out: list[tuple[int, int, str]] = []
        log = world.log
        for i in range(self._lines, len(log)):
            e = log[i]
            out.append(
                (
                    e.tick,
                    0,
                    self._out(
                        {
                            "type": "line",
                            "tick": e.tick,
                            "stamp": units.time_stamp(e.ship_time),
                            "kind": e.kind,
                            "severity": e.severity.value,
                            "actor": e.actor,
                            "subject": e.subject,
                            "text": e.text,
                            "data": e.data,
                        }
                    ),
                )
            )
        self._lines = len(log)
        for station, h in sorted((getattr(world, "agents", None) or {}).items()):
            entries = list(getattr(h, "transcript", None) or ())
            done = self._replies.get(station, 0)
            for entry in entries[done:]:
                reply = entry.get("reply") or {}
                out.append(
                    (
                        int(entry.get("tick", 0)),
                        1,
                        self._out(
                            {
                                "type": "reply",
                                "tick": int(entry.get("tick", 0)),
                                "station": station,
                                "text": reply.get("text") or "",
                                "calls": reply.get("calls") or [],
                            }
                        ),
                    )
                )
            self._replies[station] = len(entries)
        for ask in self._pending:
            out.append((int(ask["tick"]), 2, self._out(ask)))
        self._pending = []
        out.sort(key=lambda t: (t[0], t[1]))
        with self.log_path.open("a", encoding="utf-8") as f:
            f.writelines(line + "\n" for _, _, line in out)
        track = getattr(self.judge, "track", None) or []
        with self.truth_path.open("a", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in track[self._truth :])
        self._truth = len(track)

    def step(self) -> None:
        """Each tick, from the loop that runs her: a handover note asked of a station (the
        harness puts the ask in the station's next sample and nowhere in the log, and the
        struggle report counts the asks a note did not answer), and a flush on the hour."""
        world = self.world
        if world is None:
            return
        for station, h in (getattr(world, "agents", None) or {}).items():
            notices = list(getattr(h.agent, "notices", None) or ())
            before = self._asked.get(station, [])
            for n in notices:
                # a notice new since the last tick (by identity: two asks of one size are two
                # strings), that is the harness's ask
                if str(n).startswith(HANDOVER_ASKED) and not any(n is b for b in before):
                    self._pending.append(
                        {"type": "ask", "tick": world.clock.tick, "station": station}
                    )
            self._asked[station] = notices
        if world.clock.tick % HOUR_S == 0:
            self.flush()

    def discard(self) -> None:
        """A run not made: its two files removed, and its folder and the date's with them
        when nothing else is in them."""
        for p in (self.log_path, self.truth_path):
            p.unlink(missing_ok=True)
        for d in (self.folder, self.folder.parent):
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()

    def close(self) -> list[Path]:
        """The last flush, and each file compressed (`.gz`), the plain file removed."""
        self.flush()
        return [_gzip(p) for p in (self.log_path, self.truth_path)]


def _gzip(path: Path) -> Path:
    import gzip

    out = path.with_name(path.name + ".gz")
    with path.open("rb") as src, gzip.GzipFile(out, "wb", compresslevel=9, mtime=0) as dst:
        dst.write(src.read())
    path.unlink()
    return out


def _write_gz(path: Path, text: str) -> None:
    """Text written compressed, with no time in its header, so that two runs alike are two
    files alike."""
    import gzip

    with gzip.GzipFile(path, "wb", compresslevel=9, mtime=0) as f:
        f.write(text.encode("utf-8"))


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    """A run's `.jsonl` or `.jsonl.gz`, whole or as far as it was written (a run that died
    leaves the plain file, its last line perhaps cut short, which is left out)."""
    import gzip

    path = Path(path)
    if not path.exists() and not path.name.endswith(".gz"):
        gz = path.with_name(path.name + ".gz")
        path = gz if gz.exists() else path
    opener = gzip.open if path.name.endswith(".gz") else open
    out = []
    with opener(path, "rt", encoding="utf-8") as f:
        for raw in f:
            try:
                out.append(json.loads(raw))
            except json.JSONDecodeError:
                break
    return out


# ---------------------------------------------------------------------------
# The records: a run's log and row, the date's table
# ---------------------------------------------------------------------------


def free_label(folder: str | Path, label: str) -> str:
    """The run's label, or it with a count after it when a run of that label is in the
    folder already (a second run the same day is kept beside the first)."""
    folder = Path(folder)
    out, n = label, 2
    while (folder / f"{out}.json").exists() or (folder / f"{out}.jsonl").exists():
        out = f"{label}-{n}"
        n += 1
    return out


def write_run(
    runs_dir: str | Path,
    row: dict[str, Any],
    world: Any,
    identity: str = "",
    saves_dir: str | Path | None = SAVES_DIR,
    record: RunRecord | None = None,
) -> Path:
    """Write the run's log (`<label>.log.gz`, the play log as a person reads it, the form
    the repository keeps) and row under `<runs_dir>/<course>/`, the run's own record
    closed (package 144: its log as data and its truth track, compressed) with the
    stations' journals and acts beside it (`<label>.stations.json.gz`, what the struggle
    report reads of the save, which git does not keep), its save under `saves_dir`, and
    the date's table again; returns the row's file."""

    from freesail.core import replay as replay_mod

    row = redact_all(row, identity, row["kind"])
    folder = Path(runs_dir) / row["course"]
    folder.mkdir(parents=True, exist_ok=True)
    if record is not None:
        label = redact(record.label, identity, row["kind"])
    elif row.get("replace"):
        label = row["label"]
    else:
        label = free_label(folder, row["label"])
    row["label"] = label
    if saves_dir is not None:
        Path(saves_dir).mkdir(parents=True, exist_ok=True)
        p = Path(saves_dir) / f"{Path(runs_dir).name}-{row['course']}-{label}.json"
        replay_mod.save_to_file(world, p, checkpoint=False)
        row["save"] = _rel(p)
    lines = [redact(e.line(), identity, row["kind"]) for e in world.log]
    head = (
        f"# {row['course_name']} ({row['course']}), {row['kind']} ({row['door']}); seed "
        f"{row['seed']}; {len(lines)} lines, the digest {row['digest']}"
    )
    text = "\n".join([head, *lines]) + "\n"
    _write_gz(folder / f"{label}.log.gz", text)
    if record is not None:
        for p in record.close():
            if record.label != label:
                # a label that named the seat: its files take the redacted label
                p.rename(p.with_name(label + p.name[len(record.label) :]))
    stations = stations_record(world)
    _write_gz(
        folder / f"{label}.stations.json.gz",
        redact(json.dumps(stations, ensure_ascii=False, default=str), identity, row["kind"]),
    )
    path = folder / f"{label}.json"
    path.write_text(json.dumps(row, indent=2) + "\n")
    write_table(runs_dir)
    return path


def stations_record(world: Any) -> dict[str, Any]:
    """What the struggle report reads of a run's save (package 144): each station held,
    with its journal (the notes, every stand-by, the handover notes, the orders at the
    gun) and the stations' acts (each sample with what woke it, each act and its echo),
    the kind of seat it had and the context its door gave. The transcript is in the run's
    log already."""
    from freesail.core import acts

    out: dict[str, Any] = {"stations": {}, "station_acts": acts.saved(world)}
    journals = getattr(world, "agent_journals", None) or {}
    for name, h in (getattr(world, "agents", None) or {}).items():
        out["stations"][name] = {
            "session_kind": getattr(h.agent, "session_kind", ""),
            "budget_tokens": getattr(h, "budget_tokens", None),
            "tools": list(getattr(h, "tool_names", ()) or ()),
        }
    out["journals"] = {name: j.save() for name, j in journals.items()}
    return out


def _rel(p: Path) -> str:
    """A path as a row shows it: from the repository's root, or its file's name alone when it
    lies outside (no absolute path of the machine that ran it is written)."""
    try:
        return str(p.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return p.name


COLUMNS = (
    "Agent",
    "Door",
    "Finished",
    "Elapsed",
    "Marks",
    "Damage",
    "Grounding",
    "Fatigue (end, most)",
    "Purse",
    "Lines, digest",
)


def table_lines(runs_dir: str | Path) -> list[str]:
    """The date's table, a course at a time, the finishers first by their time."""
    runs_dir = Path(runs_dir)
    rows = [
        json.loads(p.read_text())
        for p in sorted(runs_dir.glob("*/*.json"))
        if not p.name.endswith(".struggles.json")  # the struggle report's, beside the rows
    ]
    out = [
        f"# The regatta, {runs_dir.name}",
        "",
        "Each course run at lockstep under each agent by `tools/regatta.py` (spec M6 §21). "
        "Elapsed is from the gun to the line, her true position within the finish's radius "
        "with every mark rounded; a run not finished says how far she had to go at the limit. "
        "Damage is the spars carried away, the sails blown out and the lines and cables "
        "parted; fatigue the company's mean (0 fresh, 1 worn out) at the end and the most an "
        "hour's mean reached; the purse is at the end, with its change since the gun. The "
        "logs and rows are beside this file, a folder to a course.",
    ]
    by_course: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_course.setdefault(r["course"], []).append(r)
    # the courses by their length (their limits), the agents finishers first by their time
    ordered = sorted(by_course.items(), key=lambda kv: (kv[1][0]["time_limit_s"], kv[0]))
    for course_id, course_rows in ordered:
        course_rows.sort(
            key=lambda r: (not r["finished"], r["elapsed_s"] or 0, r.get("miles_to_go") or 0)
        )
        first = course_rows[0]
        out += [
            "",
            f"## {first['course_name']} (`{_course_file(course_id)}`)",
            "",
            f"Seed {first['seed']}; the limit {hours_words(first['time_limit_s'])}.",
            "",
            "| " + " | ".join(COLUMNS) + " |",
            "|" + "---|" * len(COLUMNS),
        ]
        for r in course_rows:
            out.append("| " + " | ".join(_cells(r)) + " |")
        notes = [r for r in course_rows if r.get("note")]
        if notes:
            out.append("")
            out += [f"- {r['label']}: {r['note']}" for r in notes]
        judged = [r for r in course_rows if r.get("measures")]
        if judged:
            # a trial's judge (package 144): each measure of each run
            out += ["", "The judge:", ""]
            for r in judged:
                words = "; ".join(f"{m['name']}: {m['words']}" for m in r["measures"])
                out.append(f"- {r['label']} ({r['kind']}): {words}")
    return out


def _course_file(course_id: str) -> str:
    """Where a course's file is, a situation's in its own folder (package 144)."""
    situation = Path("data") / "regatta" / "situations" / f"{course_id}.yaml"
    return str(situation) if (REPO_ROOT / situation).exists() else f"data/regatta/{course_id}.yaml"


def _cells(r: dict[str, Any]) -> list[str]:
    who = r["kind"] + (f" ({r['label']})" if r["label"] != r["agent"] else "")
    if r["finished"]:
        finished = "yes"
    elif "miles_to_go" in r:
        finished = f"no, {r['miles_to_go']} miles to go"
    else:
        ended = r.get("ended_by") or "at the limit"
        finished = f"a trial: ended {ended}"
    elapsed = r["elapsed"] or f"(ran {hours_words(r['ran_s'])})"
    marks = ", ".join(f"{m['mark']} {hours_words(m['tick'])}" for m in r["marks"]) or "none"
    damage = (
        f"{len(r['damage'])}: " + "; ".join(_clause(d) for d in r["damage"][:3])
        if r["damage"]
        else "none"
    )
    if len(r["damage"]) > 3:
        damage += "; ..."
    first = r["groundings"][0] if r["groundings"] else None
    ground = (
        f"{len(r['groundings'])}, the first at {hours_words(first['tick'])}: "
        f"{_clause(first['text'])}"
        if first
        else "none"
    )
    fatigue = f"{r['fatigue']:.2f} ({r['fatigue_words']}), {r['fatigue_most']:.2f}"
    if r["purse"] is None:
        purse = "none"
    else:
        change = r["purse_change"] or 0.0
        moved = (
            f"£{-change:,.0f} spent"
            if change < 0
            else f"£{change:,.0f} gained"
            if change > 0
            else "as at the gun"
        )
        purse = f"£{r['purse']:,.0f} ({moved})"
    return [
        who,
        r["door"],
        finished,
        elapsed,
        marks,
        damage,
        ground,
        fatigue,
        purse,
        f"{r['lines']}, `{r['digest']}`",
    ]


def _clause(text: str) -> str:
    """A log line's first clause, for a cell: 'She has taken the ground forward: two
    fathoms ...' is 'She has taken the ground forward, two fathoms ...' to its first stop."""
    head = text.split(";")[0].split(". ")[0].rstrip(".")
    return head.replace(": ", ", ", 1)


def write_table(runs_dir: str | Path) -> Path:
    path = Path(runs_dir) / "table.md"
    path.write_text("\n".join(table_lines(runs_dir)) + "\n")
    return path


# ---------------------------------------------------------------------------
# The command
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None, *, out: Any = None, **door_kw: Any) -> int:
    out = out or sys.stdout
    argv = list(sys.argv[1:] if argv is None else argv)
    door_argv: list[str] = []
    if "--" in argv:
        i = argv.index("--")
        argv, door_argv = argv[:i], argv[i + 1 :]
    ap = argparse.ArgumentParser(
        description="FreeSail: the regatta, a course sailed by an agent and scored (spec M6 §21)"
    )
    ap.add_argument("course", nargs="?", help="the course file (data/regatta/<id>.yaml)")
    ap.add_argument("--agent", choices=list(AGENTS), help="who sails her")
    ap.add_argument("--fake", default=None, help="one of the course's other fakes, by name")
    ap.add_argument("--save", default=None, help="the replay agent's save")
    ap.add_argument("--ship", default=None, help="another ship file on the course (one run)")
    ap.add_argument("--label", default="", help="the run's name in the table (never a model's)")
    ap.add_argument("--note", default="", help="a note for the table, under the course")
    ap.add_argument("--date", default=None, help="the date's folder (default today)")
    ap.add_argument("--out", default=str(RUNS_DIR), help="where the dates' folders are")
    ap.add_argument(
        "--saves", default=str(SAVES_DIR), help="where the runs' saves go (saves/regatta)"
    )
    ap.add_argument("--consent-records", default=None, help="where consent records are read")
    ap.add_argument("--start-save", default=None, help="write the course at the gun as a save")
    ap.add_argument("--table", default=None, help="write a date's table again from its rows")
    ap.add_argument("--no-write", action="store_true", help="score the run and write nothing")
    args = ap.parse_args(argv)

    def say(words: str) -> None:
        print(words, file=out, flush=True)

    if args.table:
        say(f"Wrote {write_table(args.table)}.")
        return 0
    if not args.course:
        ap.error("a course file, or --table DATE_FOLDER")
    record: RunRecord | None = None
    out_was = Path(args.out).exists()  # a run not made leaves no folder it made
    try:
        course = load_course(args.course)
        if args.ship:
            course.ship = args.ship
        if args.start_save:
            say(f"The course at the gun, saved to {start_save(course, args.start_save)}.")
            return 0
        if not args.agent:
            ap.error("--agent: rules, fake, local, api or replay")
        kind, door = AGENTS[args.agent]
        say(f"The regatta: {course.name} ({course.path}), {kind} ({door}).")
        identity = ""
        label = args.label or (args.fake.replace(" ", "-") if args.fake else args.agent)
        if args.agent == "fake":
            fake_orders(course, args.fake)  # a fake the course has not, refused before a file
        if args.agent == "replay" and not args.save:
            ap.error("--agent replay wants --save SAVE.json, a game of the course")
        if args.agent == "replay" and not Path(args.save).is_file():
            # the lead's B1: said in words before anything is written
            what = (
                f"{args.save} is a directory, not a save"
                if Path(args.save).is_dir()
                else f"There is no save at {args.save}"
            )
            raise CourseError(
                f"{what}: the replay agent sails a game of the course saved to a file (play it "
                f"from the course's own start: py tools/regatta.py {course.path} --start-save "
                "FILE)."
            )
        if not args.no_write:
            # the run's own record, written into its folder as she sails (package 144)
            date = args.date or dt.date.today().isoformat()
            folder = Path(args.out) / date / course.id
            folder.mkdir(parents=True, exist_ok=True)
            label = free_label(folder, label)
            record = RunRecord(folder, label, kind)
        if args.agent == "rules":
            world, judge = run_rules(course, say, record)
        elif args.agent == "fake":
            world, judge = run_fake(course, args.fake, say, record)
        elif args.agent == "replay":
            if not args.save:
                ap.error("--agent replay wants --save SAVE.json, a game of the course")
            world, judge = run_replay(course, args.save, say, record)
        else:
            world, judge, identity, code = run_door(
                course,
                args.agent,
                door_argv,
                records_dir=args.consent_records,
                out=out,
                say=say,
                record=record,
                **door_kw,
            )
            if not identity:
                if record is not None:
                    record.discard()
                say("The door did not take the station; no run was made, and nothing written.")
                return code or 2
    except CourseError as e:
        if record is not None:
            record.discard()
        out_dir = Path(args.out)
        if not out_was and out_dir.is_dir() and not any(out_dir.iterdir()):
            out_dir.rmdir()
        say(str(e))
        return 2
    row = score(course, world, judge, args.agent, label=label, note=args.note, identity=identity)
    if args.fake:
        row["note"] = row["note"] or f"the course's fake '{args.fake}'"
    if row["finished"]:
        words = f"Finished in {row['elapsed']}"
    elif row.get("ended_by"):
        words = f"Ended at {hours_words(row['ended_tick'] or 0)}, {row['ended_by']}"
    elif course.has_finish:
        words = f"Not finished at the limit, {row.get('miles_to_go')} miles to go"
    else:
        words = f"Ran to the limit, {hours_words(row['ran_s'])}"
    say(
        f"{words}; damage {len(row['damage'])}, groundings {len(row['groundings'])}, "
        f"fatigue {row['fatigue']:.2f}; {row['lines']} lines, the digest {row['digest']}."
    )
    if args.no_write:
        return 0
    date = args.date or dt.date.today().isoformat()
    path = write_run(
        Path(args.out) / date, row, world, identity, saves_dir=args.saves, record=record
    )
    say(f"Wrote {path} and the date's table beside it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
