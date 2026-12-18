"""The scripted model (spec M4 §15): a deterministic fake that plays a script of replies
against the harness, so that every commitment to models is a test before a model is
asked.

A script is a list of items, one per call of the model (a sample's first reply, or the
reply after that sample's tool results): a `Reply`, a plain string (free text, no
calls), a `ToolCall` or a list of them (calls, no text), or a callable
`(last_data, turns) -> Reply` that reads the last data turn (a sample's dict, or
`{"tool_results": [...]}`) and composes its reply. `say`, `call` and `reply` write the
items in a line each:

    Fake([
        "Nothing to report.",                                # a note
        reply("Looking.", call("readings")),                 # a call...
        "The wind is fresh from the west.",                  # ...and the reply after its result
        call("stand_by", until="eight bells"),
        f"I have seen enough. {OPT_OUT_TOKEN} The rest is silence.",
    ])

When the script is spent the fake answers `when_done` (silence, by default) forever, or
starts over with `loop=True`. `Transcript` plays back a recorded transcript and returns
`None` when it is spent, which leaves the sample open: the replay of a saved game
(`harness.restore`) and the REPL's turn mode both rest on it. `narrator()` is the small
built-in script the drivers run for `--watcher fake`: a line at each sample from the
readings, and an answer to a question. `captain_on_the_course` is the regatta's scripted
captain (package 44, `tools/regatta.py`): a course's orders at the gun and at each glass;
`captain_keeping_the_drill` the trials' (package 144): the same, with orders on lines of the
log, the beat when a course cannot be laid, and the handover note kept.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Sequence
from typing import Any

from freesail.agents.model import DATA, MODEL, Reply, ToolCall, Turn

__all__ = [
    "Fake",
    "Item",
    "Transcript",
    "call",
    "captain_keeping_the_drill",
    "captain_of_the_ship",
    "captain_on_the_course",
    "keep_the_command",
    "keep_the_drill",
    "lookout_at_the_masthead",
    "master_of_the_reckoning",
    "narrator",
    "officer_of_the_watch",
    "passenger_aboard",
    "director_above_the_game",
    "point_of_sail",
    "point_trim",
    "reply",
    "say",
    "sail_the_course",
    "silence",
    "work_the_slate",
]

Item = (
    Reply | str | ToolCall | Sequence[ToolCall] | Callable[[dict[str, Any], Sequence[Turn]], Reply]
)


def say(text: str) -> Reply:
    return Reply(text=text)


def call(name: str, **args: Any) -> ToolCall:
    return ToolCall(name, dict(args))


def reply(text: str = "", *calls: ToolCall) -> Reply:
    return Reply(text=text, calls=tuple(calls))


def silence() -> Reply:
    return Reply()


def _as_reply(item: Item, last_data: dict[str, Any], turns: Sequence[Turn]) -> Reply:
    if isinstance(item, Reply):
        return item
    if isinstance(item, str):
        return Reply(text=item)
    if isinstance(item, ToolCall):
        return Reply(calls=(item,))
    if callable(item):
        return item(last_data, turns)
    return Reply(calls=tuple(item))


def last_data(turns: Sequence[Turn]) -> dict[str, Any]:
    for t in reversed(turns):
        if t.role == DATA:
            return t.content
    return {}


class Fake:
    def __init__(
        self, script: Sequence[Item], *, loop: bool = False, when_done: Reply | None = None
    ):
        self.script = list(script)
        self.loop = loop
        self.when_done = Reply() if when_done is None else when_done
        self.calls = 0  # how many times the harness has called
        self.seen: list[Sequence[Turn]] = []  # the conversation at each call, for tests

    def reply(self, turns: Sequence[Turn]) -> Reply | None:
        self.seen.append(tuple(turns))
        i = self.calls
        self.calls += 1
        if not self.script:
            return self.when_done
        if i >= len(self.script):
            if not self.loop:
                return self.when_done
            i %= len(self.script)
        return _as_reply(self.script[i], last_data(turns), turns)


class Transcript:
    """A recorded transcript played back in order; `None` when it is spent."""

    def __init__(self, replies: Sequence[Reply]):
        self.replies = list(replies)
        self.calls = 0

    def reply(self, turns: Sequence[Turn]) -> Reply | None:
        if self.calls >= len(self.replies):
            return None
        r = self.replies[self.calls]
        self.calls += 1
        return r

    def extend(self, replies: Sequence[Reply]) -> None:
        self.replies.extend(replies)


def readings_so_far(turns: Sequence[Turn]) -> dict[str, Any]:
    """The readings as the conversation has them: every sample's in turn, each after the
    first holding only what changed (package 31c), the sails as the last sample that had
    them gave them (the rows, or the one line)."""
    out: dict[str, Any] = {}
    for t in turns:
        if t.role == DATA and isinstance(t.content, dict) and "readings" in t.content:
            out.update(t.content.get("readings") or {})
    return out


def narrate(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
    """The built-in watcher's line: the readings in a sentence, and an answer to a
    question. After a tool result it says nothing more."""
    if "tool_results" in last:
        return Reply()
    r = readings_so_far(turns)
    question = last.get("question")
    reason = str(last.get("reason", ""))
    parts = []
    if r.get("true_wind_speed") and r.get("true_wind_from"):
        parts.append(f"wind {r['true_wind_from']}, {r['true_wind_speed']}")
    if r.get("heading"):
        parts.append(f"heading {r['heading']}")
    if r.get("speed"):
        parts.append(f"making {r['speed']}")
    if r.get("heel"):
        parts.append(f"heeling {r['heel']}")
    strain = r.get("strain")
    if strain and not str(strain).startswith("0.0"):
        parts.append(f"the strain at {strain}")
    line = "; ".join(parts)
    text = f"{line[0].upper()}{line[1:]}." if line else ""
    if reason.startswith("a notable event") or reason.startswith("an urgent event"):
        # an event: name it and no more; the readings come at the glass
        text = f"Noted: {reason.split(': ', 1)[-1]}".strip()
    calls: tuple[ToolCall, ...] = ()
    if question:
        sails = r.get("sails") or {}
        if isinstance(sails, str):  # the sails in one line (package 31c)
            answer = f"The sails: {sails}. {text}".rstrip()
            calls = (ToolCall("answer", {"text": f"You asked {question}. {answer}".strip()}),)
            return Reply(calls=calls)
        drawing = [n for n, s in sails.items() if s in ("set", "drawing", "goose winged")]
        shaking = [n for n, s in sails.items() if s in ("shaking", "aback")]
        if sails:
            answer = f"{len(drawing)} sails drawing"
            if shaking:
                answer += f"; {', '.join(shaking)} {'is' if len(shaking) == 1 else 'are'} not"
            answer += f". {text}".rstrip()
        else:
            answer = text or "Nothing to report."
        calls = (ToolCall("answer", {"text": f"You asked {question}. {answer}".strip()}),)
        text = ""
    return Reply(text=text, calls=calls)


def narrator() -> Fake:
    return Fake([narrate], loop=True)


# The scripted officer's thresholds (package 37), from the starter book's reasons
# (`docs/primer/11-the-starting-book.md`): the royals come in over twenty knots and go
# back under fifteen, a wind a sailor would call fresh and moderate.
OFFICER_ROYALS_IN_KN = 20
OFFICER_ROYALS_OUT_KN = 15


def _knots(words: Any) -> float | None:
    try:
        return float(str(words).split()[0])
    except (ValueError, IndexError):
        return None


def keep_the_deck(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
    """The built-in officer's turn (package 37): with the deck, the royals taken in when
    the true wind is over `OFFICER_ROYALS_IN_KN` and set again under `OFFICER_ROYALS_OUT_KN`
    (one order a turn, so a repeated refusal is the ship's and not a loop); a question
    answered from the readings; a note of the deck's giving in the journal; nothing after
    a tool result but the next thing. Without the deck it watches as the narrator does."""
    if "tool_results" in last:
        return Reply()
    r = readings_so_far(turns)
    question = last.get("question")
    if question:
        text = narrate(last, turns)
        answer = text.calls[0].args["text"] if text.calls else text.text or "Nothing to report."
        return Reply(calls=(ToolCall("answer", {"text": answer}),))
    word = str(last.get("word") or "")
    if "You have the deck" in word:
        return Reply(
            text="I have the deck, sir.",
            calls=(ToolCall("journal", {"note": "Took the deck; the night orders read."}),),
        )
    officer = r.get("officer_of_the_watch")
    has_deck = isinstance(officer, dict) and officer.get("deck")
    if not has_deck and "has the deck since" not in str(officer):
        return narrate(last, turns)
    kn = _knots(r.get("true_wind_speed"))
    sails = r.get("sails")
    royals_set = None
    if isinstance(sails, dict):
        royals = [s for n, s in sails.items() if n.endswith("royal")]
        royals_set = any(s in ("set", "drawing") for s in royals) if royals else None
    elif isinstance(sails, str):
        royals_set = "royals set" in sails or ("the royals" in sails.split(";")[0])
    if kn is not None and royals_set is not None:
        if kn > OFFICER_ROYALS_IN_KN and royals_set:
            return Reply(calls=(ToolCall("submit_order", {"text": "take in the royals"}),))
        if kn < OFFICER_ROYALS_OUT_KN and not royals_set:
            return Reply(calls=(ToolCall("submit_order", {"text": "set the royals"}),))
    return narrate(last, turns)


def officer_of_the_watch() -> Fake:
    return Fake([keep_the_deck], loop=True)


# The scripted captain (package 40; spec M6 §3, truths 78 and 79): takes the station,
# notes it in the journal, gives the direct orders it was handed one a sample (in
# `orders`), answers a question from the readings, and otherwise stands by until eight
# bells, the book holding the deck meanwhile; with `then_silent` it answers nothing once
# its orders are given, so that the silent door passes the deck to the book (truth 79).


def keep_the_command(orders: Sequence[str] = (), then_silent: bool = False) -> Any:
    given: list[str] = list(orders)
    state = {"i": 0, "took": False}

    def turn(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
        if "tool_results" in last:
            return Reply()
        question = last.get("question")
        if question:
            text = narrate(last, turns)
            answer = text.calls[0].args["text"] if text.calls else text.text or "Nothing to report."
            return Reply(calls=(ToolCall("answer", {"text": answer}),))
        if not state["took"]:
            state["took"] = True
            return Reply(
                text="I have the command.",
                calls=(ToolCall("journal", {"note": "Took the command; the book read."}),),
            )
        if state["i"] < len(given):
            text = given[state["i"]]
            state["i"] += 1
            return Reply(calls=(ToolCall("submit_order", {"text": text}),))
        if then_silent:
            return Reply()
        return Reply(calls=(ToolCall("stand_by", {"until": "eight bells"}),))

    return turn


def captain_of_the_ship(orders: Sequence[str] = (), then_silent: bool = False) -> Fake:
    """The fake at the captain's station: `orders` given one a sample after it has taken
    the command, then standing by until eight bells (or silent, `then_silent`)."""
    return Fake([keep_the_command(orders, then_silent)], loop=True)


# The scripted master (package 41; spec M6 §11, truth 80's working at the master's
# station): the traverse worked from the slate's words alone, as a model reads them.
_SLATE_POINT = r"([NESW]+(?: by [NESW]+)?)"
_SLATE_FROM = re.compile(r"(\d+)° (\d+)' ([NS]), (\d+)° (\d+)' ([EW]) by account then")
_SLATE_BOARD = re.compile(r"\((\d{3})°\) (\d+\.\d) miles([^;]*)")
_SLATE_ALSO = re.compile(r"(?:the tide|her drift hove to) (\d+\.\d) miles to the " + _SLATE_POINT)
_SLATE_SIGHT = re.compile(r"moved (\d+\.\d) miles to the " + _SLATE_POINT)


def work_the_slate(words: str, with_the_tide: bool = True) -> tuple[float, float]:
    """The traverse worked from the slate's words alone: where it begins, each board's
    course and distance and the tide and drift with it, each sight's move; (lat, lon)."""
    from freesail import units

    m = _SLATE_FROM.search(words)
    assert m, words
    lat = (int(m.group(1)) + int(m.group(2)) / 60.0) * (1 if m.group(3) == "N" else -1)
    lon = (int(m.group(4)) + int(m.group(5)) / 60.0) * (1 if m.group(6) == "E" else -1)
    boards = words.split("and its distance: ", 1)[1].split(". ", 1)[0]
    de = dn = 0.0
    for course, miles, rest in _SLATE_BOARD.findall(boards):
        c = math.radians(float(course))
        de += float(miles) * math.sin(c)
        dn += float(miles) * math.cos(c)
        for also in _SLATE_ALSO.finditer(rest):
            if with_the_tide or not also.group(0).startswith("the tide"):
                a = units.parse_compass_point(also.group(2))
                de += float(also.group(1)) * math.sin(a)
                dn += float(also.group(1)) * math.cos(a)
    for miles, point in _SLATE_SIGHT.findall(words):
        a = units.parse_compass_point(point)
        de += float(miles) * math.sin(a)
        dn += float(miles) * math.cos(a)
    lat += dn / 60.0
    lon += de / (60.0 * math.cos(math.radians(lat)))
    return lat, lon


def _position_words(lat: float, lon: float) -> str:
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    return f"{abs(lat):.4f} {ns} {abs(lon):.4f} {ew}"


def keep_the_reckoning(with_the_tide: bool = True, answer_in_time: bool = True) -> Any:
    """The built-in master's turn (package 41): when a sample's notice hands him the
    slate for a working, he works it by the traverse and gives his figure for the
    working's moment ('my reckoning is ...'), which the ship's account takes; with
    `answer_in_time` false he stands by instead and the ship's master's figure stands
    (G19's third step, the other way). A question is answered from the readings; off a
    working he notes the glass and stands by until noon or a fix."""
    state = {"took": False}

    def turn(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
        if "tool_results" in last:
            return Reply()
        question = last.get("question")
        if question:
            text = narrate(last, turns)
            answer = text.calls[0].args["text"] if text.calls else text.text or "Nothing to report."
            return Reply(calls=(ToolCall("answer", {"text": answer}),))
        if not state["took"]:
            state["took"] = True
            return Reply(
                text="I have the reckoning, sir.",
                calls=(
                    ToolCall("journal", {"note": "Took the master's station; the slate read."}),
                ),
            )
        notice = next(
            (n for n in last.get("notices") or [] if "The reckoning is to be worked" in str(n)),
            None,
        )
        if notice is not None:
            if not answer_in_time:
                return Reply(
                    text="I shall want longer than that.",
                    calls=(ToolCall("stand_by", {"until": "noon, or a fix, or eight bells"}),),
                )
            lat, lon = work_the_slate(str(notice), with_the_tide)
            return Reply(
                calls=(
                    ToolCall(
                        "submit_order", {"text": f"my reckoning is {_position_words(lat, lon)}"}
                    ),
                )
            )
        return Reply(calls=(ToolCall("stand_by", {"until": "noon, or a fix, or eight bells"}),))

    return turn


def master_of_the_reckoning(with_the_tide: bool = True, answer_in_time: bool = True) -> Fake:
    """The fake at the master's station: the slate worked by the traverse as truth 80's
    fake officer works it, the figure given within the working's time (or not,
    `answer_in_time`)."""
    return Fake([keep_the_reckoning(with_the_tide, answer_in_time)], loop=True)


def keep_a_lookout(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
    """The built-in lookout's turn (package 41): a hail for each sighting, each sail
    made out and each sail lost in the sample's log, in a lookout's words; a question
    answered; nothing when nothing is seen; then standing by for the masthead's events
    or the glass."""
    if "tool_results" in last:
        return Reply()
    question = last.get("question")
    if question:
        r = readings_so_far(turns)
        seen = r.get("in_sight") or r.get("lookout") or "nothing in sight"
        return Reply(calls=(ToolCall("answer", {"text": f"From the masthead: {seen}."}),))
    hails = []
    for line in last.get("log") or []:
        kind = str(line.get("kind") or "")
        if kind == "lookout.sighting":
            hails.append(
                f"Sail ho! {line['text']}"
                if "sail" in str(line["text"]).lower()
                else f"Land ho! {line['text']}"
            )
        elif kind in (
            "lookout.made_out",
            "lookout.sail_lost",
            "lookout.land_ahead",
            "lookout.closing",
        ):
            hails.append(f"Deck there! {line['text']}")
    if hails:
        return Reply(
            calls=tuple(ToolCall("submit_order", {"text": f"hail {h}"}) for h in hails[:3])
        )
    return Reply(
        calls=(ToolCall("stand_by", {"until": "a sighting, or a sail lost, or eight bells"}),)
    )


def lookout_at_the_masthead() -> Fake:
    """The fake at the lookout's station: a hail for what the masthead sees, nothing
    else."""
    return Fake([keep_a_lookout], loop=True)


# The scripted captain of the regatta (package 44; spec M6 §21): a course sailed by a
# script, the stand-in for a model at the captain's station on a course. It takes the
# command, gives its first orders together, and at every sample after (each glass, and any
# urgent line that wakes it) gives its orders of the glass and stands by until the next.
# `{point}` in an order is the point of sail she is on, read from the sample's words (the
# true wind's point against her heading): the trims by a point of sail are judged so.

# The points of sail by the true wind's angle off the bow, in degrees: within seven points
# close-hauled, to ten points the wind abeam, to fourteen the wind large, abaft that a run
# (the primer's chapter 2; the bounds are the points between, judgement).
POINTS_OF_SAIL: tuple[tuple[float, str], ...] = (
    (78.75, "close hauled"),
    (112.5, "the wind abeam"),
    (157.5, "the wind large"),
    (180.0, "a run"),
)


def _degrees_in(words: Any) -> float | None:
    m = re.search(r"\((\d+(?:\.\d+)?)°\)", str(words))
    return float(m.group(1)) if m else None


def point_of_sail(readings: dict[str, Any]) -> str | None:
    """The point of sail the readings' words put her on ('close hauled', 'the wind
    abeam', 'the wind large', 'a run'), or None when they do not say."""
    from freesail import units

    heading = _degrees_in(readings.get("heading"))
    wind = str(readings.get("true_wind_from") or "").removeprefix("from ").strip()
    rad = units.parse_compass_point(wind) if wind else None
    if heading is None or rad is None:
        return None
    off = abs((math.degrees(rad) - heading + 180.0) % 360.0 - 180.0)
    return next(name for most, name in POINTS_OF_SAIL if off <= most)


def point_trim(point: str) -> str:
    """The order that trims for a point of sail (package 44)."""
    return "trim to run" if point == "a run" else f"trim for {point}"


def sail_the_course(first: Sequence[str] = (), each_glass: Sequence[str] = ()) -> Any:
    state = {"took": False}

    def orders(texts: Sequence[str], turns: Sequence[Turn]) -> tuple[ToolCall, ...]:
        r = readings_so_far(turns)
        point = point_of_sail(r)
        out = []
        for text in texts:
            if "{point}" in text:
                if point is None:
                    continue
                text = text.replace("{point}", point_trim(point))
            out.append(ToolCall("submit_order", {"text": text}))
        return tuple(out)

    def turn(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
        if "tool_results" in last:
            return Reply()
        question = last.get("question")
        if question:
            text = narrate(last, turns)
            answer = text.calls[0].args["text"] if text.calls else text.text or "Nothing to report."
            return Reply(calls=(ToolCall("answer", {"text": answer}),))
        wait = ToolCall("stand_by", {"until": "a glass"})
        if not state["took"]:
            state["took"] = True
            return Reply(
                text="I have the command.",
                calls=(
                    ToolCall("journal", {"note": "Took the command at the gun."}),
                    *orders(first, turns),
                    wait,
                ),
            )
        return Reply(calls=(*orders(each_glass, turns), wait))

    return turn


def captain_on_the_course(first: Sequence[str] = (), each_glass: Sequence[str] = ()) -> Fake:
    """The fake at the captain's station on a regatta's course (package 44): `first` given
    at the gun, `each_glass` at every sample after, standing by until a glass between."""
    return Fake([sail_the_course(first, each_glass)], loop=True)


# The board the scripted captain stands on before tacking, when the game tells him a course
# shaped lies too near the wind and keeps her full and by (package 144; the lead's ruling on
# the ground report: "write the fake as a captain who knows the drill would act: it tacks
# when told she is kept full and by"): four glasses, two hours on each board (judgement: a
# working board in the Channel, long enough to fetch to windward and short enough that a
# shift is met within a watch).
BOARD_GLASSES = 4
# The course shaped again for what is left of the way every so many glasses, whether or not
# a mark has been said reached (package 144: the way's marks are reached by account, and a
# ship set off her account by the tide may never reach one, standing on for hours past it;
# the lead's reading of the owner's long voyage, lesson 9: "re-shape a course as the tide
# turns"): four glasses, two hours (judgement, a tide's quarter).
RESHAPE_GLASSES = 4
# A sample woken by danger of the land (the harness's reason, its words of the land, shoal
# water, a rock or a danger the lookout named): on a board, the captain tacks at once. Not
# her sails lifting, which the harness also calls danger.
DANGER_REASON = re.compile(
    r"^(a notable event that speaks of danger|an urgent event)\b.*\b(land|shoal|breakers|"
    r"rocks?|a danger|fathoms?|soundings|the ground)\b",
    re.I,
)
# The game's words when a course shaped cannot be laid (`orders.navigation`), which the
# scripted captain reads in his log.
KEPT_FULL_AND_BY = re.compile(r"kept full and by on the (?:starboard|larboard) tack", re.I)
# The way shaped reaching a point of it (`orders.navigation`): "By the way shaped: 50 00 n
# 4 57 w reached; the course shaped for ..."
WAY_REACHED = re.compile(r"By the way shaped: (?P<point>.+?) reached", re.I)
# What the harness asks when the conversation nears the door's context (`HANDOVER_ASK`).
HANDOVER_ASKED = "handover_note(note)"


def _shape_parts(order: str) -> tuple[str, list[str]] | None:
    """'shape a course for X via A and B' as (X, [A, B]); None for any other order."""
    m = re.match(r"\s*shape a course for (?P<dest>.+?)(?: via (?P<via>.+))?\s*$", order, re.I)
    if m is None:
        return None
    via = [p.strip() for p in re.split(r"\s+and\s+", m.group("via") or "") if p.strip()]
    return m.group("dest").strip(), via


def keep_the_drill(
    first: Sequence[str] = (),
    each_glass: Sequence[str] = (),
    on: Sequence[tuple[str, Sequence[str]]] = (),
    beat: bool = True,
    board_glasses: int = BOARD_GLASSES,
    wait: str = "a glass",
    reshape: bool = True,
) -> Any:
    """The scripted captain of a trial (package 144): the course's script, and the drill a
    captain who knows his business keeps besides it, each read from what the station is
    served and nothing else:
    - `first` at the gun and `each_glass` at every glass after, as `sail_the_course`;
    - `on`: for each (pattern, orders), the orders given once each time a line of the log
      served to him matches the pattern (a regular expression, its case ignored); or for
      each (None, orders, "HH:MM") the orders given once, at his first sample at or after
      that hour of the ship's clock (the sample's stamp); or for each (None, orders, None,
      knots) the orders given once, when his readings first give the true wind at or above
      so many knots (the log says a shift of the wind and never its rising);
    - `beat`: told that a course shaped is kept full and by (in his log, or in his own
      order's result), he stands on that board for `board_glasses` glasses of the ship's
      clock, tacks at his next sample, stands on the other as long, and shapes the course
      again for what is left of the way (the points the log has said reached dropped);
      warned of danger on a board (a sample woken by danger) he tacks at once; and off a
      board he shapes the course again for what is left of the way every `RESHAPE_GLASSES`
      glasses, the tide and his account being what they are;
    - the orders given at the gun (the sample's word) kept, and every handover note the
      harness asks for written with them word for word, and what he has ordered since;
    - between samples he stands by for `wait` ("a glass", or a shorter span in narrow
      waters, "10 minutes"), the course's `each_glass` given at a glass's sample alone."""
    state: dict[str, Any] = {
        "took": False,
        "beating": False,
        "since": 0,
        "tacked": False,
        "orders": "",
        "reached": [],
        "given": [],
    }
    shape = next((p for p in (_shape_parts(o) for o in first) if p is not None), None)
    rules = []
    for r in on:
        pattern, orders = r[0], r[1]
        after = r[2] if len(r) > 2 else None
        over = float(r[3]) if len(r) > 3 and r[3] is not None else None
        rules.append((re.compile(pattern, re.I) if pattern else None, list(orders), after, over))
    done_after: set[int] = set()

    def submit(texts: Sequence[str], turns: Sequence[Turn]) -> list[ToolCall]:
        point = point_of_sail(readings_so_far(turns))
        out = []
        for text in texts:
            if "{point}" in text:
                if point is None:
                    continue
                text = text.replace("{point}", point_trim(point))
            out.append(ToolCall("submit_order", {"text": text}))
            state["given"] = (state["given"] + [text])[-6:]
        return out

    def shape_again() -> list[str]:
        if shape is None:
            return []
        dest, via = shape
        left = [p for p in via if p.lower() not in state["reached"]]
        return [f"shape a course for {dest}" + (f" via {' and '.join(left)}" if left else "")]

    def note() -> str:
        orders = state["orders"] or "none given at the gun"
        given = "; ".join(state["given"]) or "nothing since the gun"
        board = "beating, a board of two hours each way" if state["beating"] else "on her course"
        return (
            f"The orders, as given at the gun: {orders} Ordered lately: {given}. She is "
            f"{board}. Watching for the land, a sail, and a course that cannot be laid."
        )

    def turn(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
        if "tool_results" in last:
            return Reply()
        question = last.get("question")
        if question:
            text = narrate(last, turns)
            answer = text.calls[0].args["text"] if text.calls else text.text or "Nothing to report."
            return Reply(calls=(ToolCall("answer", {"text": answer}),))
        word = str(last.get("word") or "").strip()
        if word and not state["orders"]:
            state["orders"] = " ".join(word.split())
        lines = [str(e.get("text") or "") for e in last.get("log") or [] if isinstance(e, dict)]
        if not state["took"]:
            # at the gun the log's last lines are in the brief, not the sample's log
            for t in turns:
                if isinstance(t.content, str):
                    lines += [ln.strip() for ln in t.content.splitlines() if ln.strip()]
        notices = [str(n) for n in last.get("notices") or []]
        # the results of his own orders (the shaping's words among them), which a stand-by in
        # the same reply sends back on his kept turn (`Reply.ran`), read once each
        results = []
        # the replies read, each once: by identity, every one held so that no id is reused
        # (the reader of package 144: a window of the last few re-read the oldest on a long
        # run and began the beat again for words said hours before)
        seen_ids = state.setdefault("seen_ids", set())
        held = state.setdefault("held", [])
        for t in turns:
            c = t.content
            if t.role == MODEL and isinstance(c, Reply) and c.ran and id(c) not in seen_ids:
                results += [str(r.get("result") or "") for r in c.ran]
                seen_ids.add(id(c))
                held.append(c)
        calls: list[ToolCall] = []
        tick = int(last.get("tick", 0))
        for text, said_at in [(t, tick) for t in lines + notices] + [
            (t, state.get("replied", tick)) for t in results
        ]:
            m = WAY_REACHED.search(text)
            if m:
                state["reached"].append(m.group("point").strip().lower())
            if beat and KEPT_FULL_AND_BY.search(text) and not state["beating"]:
                # the board begins when the game said it: an order's result is of his last reply
                state["beating"], state["since"], state["tacked"] = True, said_at, False
        clock = re.search(r"\((\d\d:\d\d)\)", str(last.get("stamp") or ""))
        wind = _knots(readings_so_far(turns).get("true_wind_speed"))
        for k, (pattern, orders, after, over) in enumerate(rules):
            if over is not None:
                # once, when his readings first give the wind at or above so many knots
                if k not in done_after and wind is not None and wind >= over:
                    done_after.add(k)
                    calls += submit(orders, turns)
            elif after is not None:
                # once, at his first sample at or after the hour of the ship's clock named
                if k not in done_after and clock is not None and clock.group(1) >= after:
                    done_after.add(k)
                    calls += submit(orders, turns)
            elif any(pattern.search(t) for t in lines):
                calls += submit(orders, turns)
        if any(HANDOVER_ASKED in n for n in notices):
            calls.append(ToolCall("handover_note", {"note": note()}))
        wait_call = ToolCall("stand_by", {"until": wait})
        state["replied"] = tick
        if not state["took"]:
            state["took"] = True
            calls = [
                ToolCall("journal", {"note": "Took the command at the gun."}),
                *calls,
                *submit(first, turns),
            ]
            return Reply(text="I have the command.", calls=(*calls, wait_call))
        if str(last.get("reason") or "").startswith("a glass"):
            calls += submit(each_glass, turns)
        from freesail.agents.agent import A_GLASS_S

        reason = str(last.get("reason") or "")
        if state["beating"]:
            # the boards by the ship's clock, a glass being half an hour; danger on a board
            # (the land ahead, shoal water) puts her about at once, and the board begins again
            board = board_glasses * A_GLASS_S
            on = tick - state["since"]
            if DANGER_REASON.match(reason) and tick - state.get("danger_tack", -board) >= 600:
                state["danger_tack"] = tick
                state["since"], state["tacked"] = tick, False
                calls += submit(["tack ship"], turns)
            elif on >= 2 * board:
                state["beating"] = False
                state["shaped"] = tick
                calls += submit(shape_again(), turns)
            elif on >= board and not state["tacked"]:
                state["tacked"] = True
                calls += submit(["tack ship"], turns)
        elif (
            reshape
            and shape is not None
            and tick - state.setdefault("shaped", 0) >= RESHAPE_GLASSES * A_GLASS_S
        ):
            # the course shaped again for what is left of the way, every two hours
            state["shaped"] = tick
            calls += submit(shape_again(), turns)
        return Reply(calls=(*calls, wait_call))

    return turn


def captain_keeping_the_drill(
    first: Sequence[str] = (),
    each_glass: Sequence[str] = (),
    on: Sequence[tuple[Any, ...]] = (),
    beat: bool = True,
    wait: str = "a glass",
    reshape: bool = True,
) -> Fake:
    """`keep_the_drill` at the captain's station (package 144, `tools/regatta.py`)."""
    return Fake(
        [keep_the_drill(first, each_glass, on, beat, wait=wait, reshape=reshape)], loop=True
    )


def passenger_aboard(remarks: Sequence[str] = ()) -> Fake:
    """The fake at a passenger's station (package 41): says each remark on the
    quarterdeck one a sample, answers a question, and otherwise stands by until eight
    bells."""
    given = list(remarks)
    state = {"i": 0}

    def turn(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
        if "tool_results" in last:
            return Reply()
        if last.get("question"):
            return Reply(calls=(ToolCall("answer", {"text": "A passenger knows nothing of it."}),))
        if state["i"] < len(given):
            text = given[state["i"]]
            state["i"] += 1
            return Reply(calls=(ToolCall("submit_order", {"text": f"say {text}"}),))
        return Reply(calls=(ToolCall("stand_by", {"until": "eight bells"}),))

    return Fake([turn], loop=True)


# The director's sample words for a question put to a person nobody holds (package 52;
# `director.ask_unheld`): the order it is told to answer with, and whom.
_ANSWER_AS = re.compile(r"world_order\('say as (?P<who>[^:]+): <his words>'\)")


def direct_the_voyage(
    orders: Sequence[str] = (),
    reenter: bool = True,
    answers: dict[str, str] | None = None,
) -> Any:
    """The scripted director's rule (package 50; spec M7b §2 to §5): at each sample one
    world order from the list, in order, through `world_order`; an order the channel
    doubts is entered again with a reason when `reenter` (so that the doubt and the
    re-entry are both on the record), else let be; a thought in the log after each; when
    the list is spent, a stand-by until the next watch. With `answers` (package 52, the
    director's voice), a question put to a person nobody holds is answered first, as him,
    in the words the map gives for his name (or 'Aye, sir.')."""
    state = {"i": 0, "pending": None}

    def rule(last: dict[str, Any], turns: Sequence[Turn]) -> Reply:
        if answers is not None and "tool_results" not in last:
            asked = _ANSWER_AS.findall(str(last.get("word") or ""))
            if asked:
                calls = tuple(
                    ToolCall(
                        "world_order",
                        {"text": f'say as {who}: "{answers.get(who, "Aye, sir.")}"'},
                    )
                    for who in dict.fromkeys(asked)
                )
                return Reply(text="Answered as him.", calls=calls)
        if "tool_results" in last:
            results = last["tool_results"]
            for r in results:
                if r.get("name") != "world_order":
                    continue
                said = str(r.get("result") or "")
                again = said.startswith(("Doubted", "The game has no way"))
                if again and reenter and state["pending"] is not None:
                    # the doubt read, or the game's honest answer that it has no way to do
                    # the thing as said: entered again with a reason, so that the record
                    # holds the re-entry or the attempt (the owner's refinement)
                    text = state["pending"]
                    state["pending"] = None
                    return Reply(
                        text="The answer is read; the story wants it all the same.",
                        calls=(
                            ToolCall(
                                "world_order",
                                {"text": f"{text} [reason: the story wants it; the fake's]"},
                            ),
                        ),
                    )
            state["pending"] = None
            return Reply(text="Arranged; the play log will carry what comes of it.")
        if state["i"] < len(orders):
            text = orders[state["i"]]
            state["i"] += 1
            state["pending"] = text
            return Reply(
                text=f"Arranging: {text}", calls=(ToolCall("world_order", {"text": text}),)
            )
        return Reply(calls=(ToolCall("stand_by", {"until": "a watch"}),))

    return rule


def director_above_the_game(
    orders: Sequence[str] = (), reenter: bool = True, answers: dict[str, str] | None = None
) -> Fake:
    """The scripted director (package 50): `direct_the_voyage` as a fake, looped; with
    `answers`, the voice of package 52."""
    return Fake([direct_the_voyage(orders, reenter, answers)], loop=True)
