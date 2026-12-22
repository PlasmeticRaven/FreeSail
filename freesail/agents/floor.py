"""The floor of waking (package 139, first step): what a stand-by keeps whatever the
station named, the clauses a station may end its stand-by's words with, and the rule for
a thing that goes on.

The owner's principle (10 December 2026): "a false-alarm wake is better than a
slept-through event." The owner's rule (17 December): every notable event wakes every
station but the director by default, "only toggled off with a warning to keep it on unless
absolutely sure of nothing happening".

**The clauses.** After its conditions a stand-by's words may carry clauses, each after a
semicolon (`stand_by(until='eight bells, or a sail sighted; not to be called for less')`):

- `not to be called for less`: the floor lowered for this one stand-by; the notable
  lines it did not name do not end it. An urgent line, a line of danger to a station with
  the deck, a word said to the station and a call end it all the same. Nothing lowered is
  remembered: the next stand-by stands on the floor again.
- `keep me told at every line`: a thing that goes on wakes at every line of it.
- `keep me told every 2 minutes` (a span from one minute to five): at that span.
- `the clock kept at 1x`: the clock is not given back when the station's sample closes;
  the door's word, since the clock is the door's and not the ship's.

A clause that reads as none of these is refused with the forms that do (`read_clauses`).

**A thing that goes on** (the owner values that a slow game does not barrage a seat). The
first line of a thing wakes; after it the same thing wakes again only at a change, or
uninvited after a bound that doubles: five minutes of the ship's time, then ten, twenty,
then a glass and a glass thereafter (`SPANS`), set back to five by any change. Repeats
between are gathered and counted for the next wake (`take_gathered`). A thing is ended
when it has been silent for twice the span then running; its next line is a first again.
"The same thing" is the same kind and subject, from the one table here (`THINGS`); for
every other notable kind, the same kind with the same words. An urgent line is gathered
only where the table names its kind (the ship touching the ground): every other urgent
line wakes each time.

The state is plain data (dicts of numbers and words) kept on the harness, so that a
checkpoint holds it and a harness from a checkpoint of before has none and starts afresh.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from freesail.core.events import Severity

__all__ = [
    "CLAUSE_FORMS",
    "FLOOR_BRIEF",
    "HANDLING_KINDS",
    "LOWERED_WARNING",
    "SPANS",
    "THINGS",
    "Clauses",
    "Thing",
    "first_or_change",
    "handling_role",
    "judge",
    "read_clauses",
    "spans_words",
    "take_gathered",
    "thing_of",
]

# The floor's own uninvited repeat of a thing that goes on, in seconds of the ship's time:
# five minutes, ten, twenty, then a glass and a glass thereafter (the lead's ruling of 21
# December 2026 on the builder's proposal; the owner's to change). Never a limit on a
# station: `keep me told ...` asks for more.
SPANS: tuple[int, ...] = (300, 600, 1200, 1800)

# the least span a station may ask (`keep me told every ...`): a minute, the pace at which
# the lines of a thing that goes on are written (the lookout's minute, a far round's three)
LEAST_TOLD_S = 60
# ...and the most: the floor's own first span. The clause asks for more than the floor
# gives, never for less (a longer span would lower the floor without its warning).
MOST_TOLD_S = 300

LOWERED = "not to be called for less"
EVERY_LINE = "keep me told at every line"
CLOCK_KEPT = "the clock kept at 1x"

# the forms a refusal names, in the order the module's notes give them
CLAUSE_FORMS = (
    f"'{LOWERED}' (notable events you did not name will not wake you, this once)",
    f"'{EVERY_LINE}' (a thing that goes on wakes you at every line of it)",
    "'keep me told every 2 minutes' (a span from one minute to five)",
    f"'{CLOCK_KEPT}' (the clock is not given back when your turn closes)",
)

# The owner's warning, said by the door whenever the floor is lowered (note 44, 17
# December 2026: "only toggled off with a warning to keep it on unless absolutely sure of
# nothing happening").
LOWERED_WARNING = (
    "notable events will NOT wake you this once. Keep the floor on unless you are "
    "absolutely sure nothing is happening. Still waking you: an urgent line, a line of "
    "danger while you have the deck, a word said to you, a call. The notable lines you are "
    "left through come counted and listed with the sample that wakes you. Your next "
    "stand-by stands on the floor again unless you say it again."
)


# What a station's brief, the stand-by tool's own words and the library's page of the
# stand-by say of the floor, in one place so that the three cannot disagree.
FLOOR_BRIEF = (
    "Whatever you stand by for, a notable line that reaches you wakes you too (the floor of "
    "waking), as an urgent line, a word or a question to you and a call do. A thing that "
    "goes on (an action in sight, the ship touching the ground, a hoist repeated) wakes you "
    "at its first line, at each change, and {spans}, the lines between counted in the "
    "next wake. A run of the ship's sail-handling wakes you at the order that began it or "
    "at its first line, and not at each sail and yard after it while it lasts. After your "
    "conditions and a semicolon you may say 'keep me told at every "
    "line' or 'keep me told every 2 minutes' to be woken by such a thing oftener, 'the "
    "clock kept at 1x' to have the clock held when your turn closes, or 'not to be called "
    "for less' to be left through notable lines for that one stand-by (the notable lines "
    "logged while you stood by then come with the sample that wakes you, counted and "
    "listed): keep the floor on unless you are absolutely sure nothing is happening. The "
    "director's station is under "
    "no floor and takes no clause."
)


@dataclass(frozen=True)
class Clauses:
    """What a stand-by's clauses ask: the floor lowered, how often a thing that goes on
    is told (`told`: None the floor's own doubling bound, 0 every line, else the span in
    seconds), and the clock kept."""

    lowered: bool = False
    told: int | None = None
    clock_kept: bool = False

    def words(self) -> str:
        """The clauses in the words they were asked in, for the log's line and the
        journal, each after its semicolon; nothing for none."""
        out: list[str] = []
        if self.lowered:
            out.append(LOWERED)
        if self.told == 0:
            out.append(EVERY_LINE)
        elif self.told:
            out.append(f"keep me told every {_span_words(self.told)}")
        if self.clock_kept:
            out.append(CLOCK_KEPT)
        return "".join(f"; {c}" for c in out)


def _span_words(seconds: int) -> str:
    minutes, rest = divmod(int(seconds), 60)
    if rest:
        return f"{seconds} seconds"
    return "minute" if minutes == 1 else f"{minutes} minutes"


def spans_words() -> str:
    """The doubling bound in words, for the stand-by's answer: 'after 5, 10 and 20
    minutes, then every 30'."""
    minutes = [s // 60 for s in SPANS]
    head = ", ".join(str(m) for m in minutes[:-2]) + f" and {minutes[-2]}"
    return f"after {head} minutes, then every {minutes[-1]}"


FLOOR_BRIEF = FLOOR_BRIEF.format(spans=spans_words())

_TOLD_EVERY = re.compile(r"^keep me told every (?P<span>.+)$")


def read_clauses(until: str, duration: Callable[[str], int | None]) -> tuple[str, Clauses] | str:
    """A stand-by's words split into its conditions and its clauses: the text before the
    first semicolon, and what the pieces after it ask. `duration` reads a span in the
    dialect's words ('2 minutes') as seconds. A piece that reads as no clause is refused in
    words that name the forms, and so is a span under a minute: nothing is passed over."""
    head, *pieces = str(until).split(";")
    lowered, told, clock_kept = False, None, False
    for piece in pieces:
        words = " ".join(piece.lower().split()).strip(" .!?,")
        words = words.removeprefix("and ")
        if not words:
            continue
        if words == LOWERED:
            lowered = True
        elif words == EVERY_LINE:
            told = 0
        elif words == CLOCK_KEPT:
            clock_kept = True
        elif (m := _TOLD_EVERY.match(words)) is not None:
            span = m.group("span")
            if span in ("minute", "a minute"):
                span = "1 minute"
            seconds = duration(span)
            if seconds is None or not LEAST_TOLD_S <= seconds <= MOST_TOLD_S:
                return (
                    f"'{piece.strip()}' gives no span a stand-by can keep: say from one "
                    "minute to five ('keep me told every 2 minutes'), or 'keep me told at "
                    "every line'. The clause asks to be woken oftener than the floor's own "
                    "five minutes, never more seldom. Nothing was changed: you are not "
                    "standing by."
                )
            told = int(seconds)
        else:
            return (
                f"'{piece.strip()}' is not a clause a stand-by reads. After the conditions, "
                f"a semicolon and any of: {'; '.join(CLAUSE_FORMS)}. Nothing was changed: "
                "you are not standing by."
            )
    if lowered and told is not None:
        # the two ask opposite things, and taking both would leave the second doing nothing
        # without a word (the lead's reader, 22 December 2026)
        oftener = f"'{EVERY_LINE}'" if told == 0 else "'keep me told every ...'"
        return (
            f"'{LOWERED}' and {oftener} ask opposite things: the first leaves you through "
            "notable lines, the second wakes you oftener at them. Say one or the other. "
            "Nothing was changed: you are not standing by."
        )
    return head, Clauses(lowered, told, clock_kept)


# ---------------------------------------------------------------------------
# A thing that goes on
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Thing:
    """One kind of thing that goes on: `subject` gives the thing a line is of (None: the
    line is of no such thing), `changed` whether this line is a change of it (it may keep
    what it measures from in `memory`), `words` the thing in words for the count a wake
    carries. `urgent`: its urgent lines are gathered as its notable ones are (the first
    always wakes); `routine`: its routine lines are lines of the thing too (they never
    begin one)."""

    subject: Callable[[Any], str | None]
    changed: Callable[[Any, dict[str, Any]], bool]
    words: Callable[[Any], str]
    urgent: bool = False
    routine: bool = False


def _never(e: Any, memory: dict[str, Any]) -> bool:
    return False


def _firing_changed(e: Any, memory: dict[str, Any]) -> bool:
    # a ship opening and the firing ceasing are changes; the minute's line is not
    return str((e.data or {}).get("phase") or "") != "goes on"


def _speed_band(knots: float) -> int:
    """How hard she struck, in steps: at no way, under two knots, under four, more."""
    return 0 if knots < 0.5 else 1 if knots < 2.0 else 2 if knots < 4.0 else 3


def _aground_changed(e: Any, memory: dict[str, Any]) -> bool:
    """She strikes elsewhere (another ground), harder than she has yet, or the tide has
    turned since her last touch."""
    data = e.data or {}
    now = (
        str(data.get("bottom") or ""),
        bool(data.get("rising")),
        _speed_band(float(data.get("speed_kn") or 0.0)),
    )
    was = memory.get("was")
    memory["was"] = [now[0], now[1], max(now[2], int(was[2]) if was else 0)]
    if was is None:
        return False
    return now[0] != was[0] or now[1] != bool(was[1]) or now[2] > int(was[2])


def _hoist_subject(e: Any) -> str | None:
    hoist = (e.data or {}).get("hoist")
    if not isinstance(hoist, dict):
        return None
    what = hoist.get("numbers") or hoist.get("meaning") or hoist.get("shown") or ""
    return f"signal:{hoist.get('book') or ''}:{what}"


def _hoist_changed(e: Any, memory: dict[str, Any]) -> bool:
    # the same hoist repeated down a line is the same thing; its meaning read after it
    # was seen is a change
    kinds = memory.setdefault("kinds", [])
    if e.kind in kinds:
        return False
    kinds.append(e.kind)
    return len(kinds) > 1


def _aback_subject(e: Any) -> str | None:
    return f"aback:{getattr(e, 'subject', None) or e.text}"


def _strain_subject(e: Any) -> str | None:
    return f"strain:{getattr(e, 'subject', None) or e.text}"


def _words_changed(e: Any, memory: dict[str, Any]) -> bool:
    """The line's words differ from the thing's last (a strain grown worse is said in
    other words: 'working' becomes 'bending like a whip')."""
    was = memory.get("text")
    memory["text"] = e.text
    return was is not None and was != e.text


# The one table of the things that go on, by the log's kind (the brief's item 1: "a long
# action in sight, a strain that repeats, a signal repeated down a line"; and the urgent
# line that repeats, the ship touching the ground while she is kedged off).
THINGS: dict[str, Thing] = {
    "lookout.firing": Thing(
        lambda e: "firing", _firing_changed, lambda e: "the firing in sight", routine=True
    ),
    "lookout.firing_close": Thing(
        lambda e: "firing", _firing_changed, lambda e: "the firing in sight", routine=True
    ),
    "action.guns_heard": Thing(lambda e: "guns heard", _never, lambda e: "the guns heard"),
    "ship.aground": Thing(
        lambda e: "aground", _aground_changed, lambda e: "the ship touching the ground", urgent=True
    ),
    "strain.warning": Thing(_strain_subject, _words_changed, lambda e: "a strain warning"),
    "signal.seen": Thing(_hoist_subject, _hoist_changed, lambda e: "a hoist repeated"),
    "signal.read": Thing(_hoist_subject, _hoist_changed, lambda e: "a hoist repeated"),
    # A sail taken aback is never the ship's handling (the lead's ruling of 22 December
    # 2026, whatever is ruled of the handling's own lines): a thing of its own, one for
    # each sail, woken for at its first line. It is named here so that no rule that
    # gathers sail-handling by kind or by spell can take it in.
    "sail.backed": Thing(_aback_subject, _never, lambda e: "a sail taken aback"),
}

# A line that ends a thing: she floats, and her next touch is a first again.
ENDS: dict[str, str] = {"ship.afloat": "aground"}


def _same_words_subject(e: Any) -> str:
    # the same kind with the same words of the same subject: two sails hailed in the same
    # words are two things (the line's data names which)
    data = e.data or {}
    return f"{e.kind}|{e.text}|{data.get('id') or ''}"


_SAME_WORDS = Thing(_same_words_subject, _never, lambda e: f"the line '{_cut(e.text)}'")


def _cut(text: str, n: int = 60) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 3].rstrip() + "..."


# ---------------------------------------------------------------------------
# A run of sail-handling (the owner's word of 22 December 2026: "a run of sail-handling is
# probably better gathered into one wake"; the rule is the lead's reader's least one)
# ---------------------------------------------------------------------------
#
# 1. An order always wakes, and opens a spell (`order.accepted` by anyone's word: the
#    captain's, the rules captain's, an officer's; never gathered, countermand or not).
# 2. Sails set, taken in and reefed, yards braced, "not hands enough" and a standing order
#    firing are the handling: gathered while the spell lasts, and five minutes' quiet ends
#    it. The first line of a spell that no order opened wakes.
# 3. A sail taken aback is never handling (`THINGS["sail.backed"]`).
# 4. All hands, and everything else, as it was.
#
# Only the waking is gathered: every line stays on the log as written, and the next wake
# carries the count. A station that asked `keep me told ...` is woken within a spell as it
# asked. Nothing lowered or slept through is remembered: a spell that a lowered stand-by or
# a sleeper was left through is no spell to the next stand-by, whose first line of it wakes.
HANDLING_KINDS = frozenset(
    {"sail.set", "sail.taken_in", "sail.reefed", "yard.braced", "evolution.waiting"}
)
ORDER_KIND = "order.accepted"
STANDING_ORDER_ACTOR = "standing order"
SPELL_QUIET_S = 300
HANDLING = "handling"
HANDLING_WORDS = "the ship's handling"


def handling_role(e: Any) -> str | None:
    """What a line is to a run of sail-handling: 'order' (an order given: it always wakes
    and opens a spell), 'handling' (a line of the run, a standing order's firing among
    them), or None for a line that is neither. A routine or an urgent line is neither."""
    if e.severity is not Severity.NOTABLE:
        return None
    if e.kind == ORDER_KIND:
        by_standing_order = str(getattr(e, "actor", "") or "").startswith(STANDING_ORDER_ACTOR)
        return "handling" if by_standing_order else "order"
    return "handling" if e.kind in HANDLING_KINDS else None


_HANDLING = Thing(lambda e: HANDLING, _never, lambda e: HANDLING_WORDS)


def _judge_handling(
    state: dict[str, Any],
    tick: int,
    role: str,
    told: int | None,
    awake: bool,
    stamp: str,
    unheard: bool,
) -> str | None:
    st = state.get(HANDLING)
    if unheard:
        # left through it (the floor lowered, or asleep below): nothing of the spell is
        # kept, so the next stand-by is woken by its next line
        state.pop(HANDLING, None)
        return None
    if st is None or tick - int(st["last"]) >= SPELL_QUIET_S:
        state[HANDLING] = {
            "first": tick,
            "since": stamp,
            "changed": tick,
            "woke": tick,
            "last": tick,
            "span": 0,
            "gathered": 0,
            "words": HANDLING_WORDS,
            "memory": {},
        }
        return "first"
    st["last"] = tick
    if role == "order":
        st["changed"] = st["woke"] = tick
        return "first"
    if awake:
        st["woke"] = tick
        return "told"
    if told == 0 or (told and tick - int(st["woke"]) >= told):
        st["woke"] = tick
        return "asked"
    st["gathered"] = int(st["gathered"]) + 1
    return None


def thing_of(e: Any) -> tuple[Thing, str] | None:
    """The thing a line is of and its subject, or None for a line that is of none and
    wakes by itself each time: a notable line by its kind in the table, else by its kind
    and words; an urgent or a routine line only where the table says so."""
    if e.kind in ENDS:
        return None  # it ends a thing and is itself no repeat: it wakes each time
    role = handling_role(e)
    if role is not None:
        # an order wakes by itself each time; a line of the handling is of the run
        return None if role == "order" else (_HANDLING, HANDLING)
    thing = THINGS.get(e.kind)
    severity = e.severity
    if severity is Severity.URGENT:
        if thing is None or not thing.urgent:
            return None
    elif severity is Severity.ROUTINE:
        if thing is None or not thing.routine:
            return None
    elif thing is None:
        thing = _SAME_WORDS
    subject = thing.subject(e)
    return None if subject is None else (thing, subject)


def judge(
    state: dict[str, Any],
    e: Any,
    tick: int,
    told: int | None = None,
    awake: bool = False,
    stamp: str = "",
    mute: bool = False,
    asleep: bool = False,
) -> str | None:
    """Whether a line of a thing that goes on wakes a station standing by, and why: `first`
    (the thing's first line), `change`, `asked` (the station asked for every line, or its
    own span has run), `bound` (the floor's own span has run); None when it is gathered.
    A line of no thing is `first`. `state` is the harness's (one entry a subject), kept
    here; `awake` is a station that is not standing by, which is told the line anyway:
    the thing's state moves as if it had woken, and nothing is gathered."""
    ended = ENDS.get(e.kind)
    if ended is not None:
        state.pop(ended, None)
    role = handling_role(e)
    if role is not None:
        return _judge_handling(state, tick, role, told, awake, stamp, mute or asleep)
    found = thing_of(e)
    if found is None:
        return None if e.severity is Severity.ROUTINE else "first"
    thing, subject = found
    # a stand-by with the floor lowered is not woken by a notable line: the thing's state
    # must not move as if it had been, or the next stand-by on the floor would wait out a
    # span the station never had (an urgent line wakes it all the same, and is not muted)
    mute = mute and e.severity is not Severity.URGENT
    st = state.get(subject)
    if st is not None and tick - int(st["last"]) > 2 * SPANS[int(st["span"])]:
        st = None  # silent for twice the span then running: the thing ended
    if st is None:
        if e.severity is Severity.ROUTINE:
            return None  # a routine line never begins a thing
        st = state[subject] = {
            "first": tick,
            "since": stamp,
            "changed": tick,
            "woke": tick - SPANS[-1] if mute else tick,
            "last": tick,
            "span": 0,
            "gathered": 0,
            "words": thing.words(e),
            "memory": {},
        }
        thing.changed(e, st["memory"])  # what a change is measured from
        if mute:
            st["gathered"] = 1
            return None
        return "first"
    st["last"] = tick
    why: str | None = None
    changed = thing.changed(e, st["memory"])
    if changed:
        st["changed"] = tick
    if mute:
        if changed:
            st["span"], st["woke"] = 0, tick - SPANS[-1]
        st["gathered"] = int(st["gathered"]) + 1
        return None
    if changed:
        why = "change"
        st["span"] = 0
    elif awake:
        why = "told"
    elif told == 0 or (told and tick - int(st["woke"]) >= told):
        why = "asked"
    elif told is None and tick - int(st["woke"]) >= SPANS[int(st["span"])]:
        why = "bound"
        st["span"] = min(int(st["span"]) + 1, len(SPANS) - 1)
    if why is None:
        st["gathered"] = int(st["gathered"]) + 1
        return None
    st["woke"] = tick
    if awake:
        st["gathered"] = 0
    return why


def first_or_change(state: dict[str, Any], e: Any) -> bool:
    """Whether a line already judged was its thing's first or a change of it (for the lines
    that fell while a station's call was on its way): true of a line of no thing."""
    found = thing_of(e)
    if found is None:
        return True  # an order among them: it wakes by itself each time
    st = state.get(found[1])
    if found[0] is _HANDLING:
        # a line of the handling is a first only where it opened the spell
        return st is None or int(e.tick) == int(st["first"])
    return st is None or int(st.get("changed", st["first"])) >= int(e.tick)


def take_gathered(state: dict[str, Any], tick: int) -> list[tuple[str, int, str]]:
    """What was gathered since the last wake, for the wake that carries it: each thing in
    words, how many of its lines were gathered, and the stamp of its first line; the counts
    set back to nothing, and the things long ended let go."""
    out: list[tuple[str, int, str]] = []
    for subject in list(state):
        st = state[subject]
        n = int(st.get("gathered") or 0)
        if n:
            out.append((str(st.get("words") or subject), n, str(st.get("since") or "")))
            st["gathered"] = 0
        elif tick - int(st["last"]) > 2 * SPANS[-1]:
            del state[subject]
    return out
