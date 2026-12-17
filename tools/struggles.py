"""The struggle report (package 144): what a seat that commanded a ship alone struggled with,
read off a finished regatta run as data, and the same laid beside other seats' runs.

    py tools/struggles.py docs/playtests/regatta/<date>/<course>/<label>
    py tools/struggles.py docs/playtests/regatta/<date>/<course> --across
    py tools/struggles.py <run> --save saves/regatta/<the run's save>.json

**What it reads.** A run of `tools/regatta.py` (the regatta writes each as she sails): its row
(`<label>.json`), its own log as data (`<label>.jsonl.gz`: every line of her log with its
tick and kind, every reply of a station with its tick and calls, every handover note the
harness asked for), its truth track (`<label>.truth.jsonl.gz`, a row a minute of her truth,
which no seat is served) and its stations' journals and acts (`<label>.stations.json.gz`; or
a save's own, with `--save`). Nothing is replayed: a save of a game with a model seated is
known not to replay faithfully, so everything is read as it was written.

**What it writes**, beside the run: `<label>.struggles.md` and `.json`, each measure with the
ticks of what it found; with `--across`, `struggles.md` in the course's folder: every run of
the course side by side, each finding reduced to a key, the keys two or more seats share at
the top, and the judge's score of each seat beside.

**The measures**, each from the data named:
- **Orders refused** (the log's `order.rejected` lines, matched to the station's
  `submit_order` calls by their words and tick), **the same order again** word for word, and
  **the same thing tried again in other words**: a later order of the station within the hour
  of a refusal, in other words, whose words and the words of an order of the chain have a
  third in common (shared over all the words of either, less the order language's small
  words) or that is refused for the same reason; a chain of them, ended by one carried out
  (the same words again among them) or by the hour. **Work taken and then belayed**
  (`work.belayed`, by the captain's word or the ship's: "Belayed tacking ship: she is coming
  to her anchor") is counted apart, an order not carried out though never refused.
- **The ship not in hand** (the truth track, and the log): the minutes aback (her sails
  pressing astern, `aback_s`, not hove to and not at anchor), **in irons** (a stretch of two
  minutes or more in which her way through the water is under half a knot ahead, stopped or
  going astern, she not hove to, not heaving to (from
  the order to heave to, "heaving to", "lying a try", until she lies so), not at anchor and
  not aground, nor lost (from the log's `ship.foundered` on: a wreck); a minute under half a
  knot either way does not break a stretch, a minute with half a knot of headway or more
  does; a tack or wear in hand, from "Ready about", "Stations for wearing ship" or "Put
  about" to the line that ends it, excuses its minutes **only if it comes round** ("Tacked",
  "Wore ship"): one that misses stays, cannot wear, falls off, is boxed off or belayed, or
  has no end, excuses none), aground; a stretch of one minute (the surge of a sea or a gust
  caught at the minute's sample, with headway the minute before and the minute after) is
  counted apart as **stopped or astern at the minute's sample**; being aback neither takes a
  minute out of a stretch nor breaks one, and the minutes aback within each stretch are said
  beside it ("of which aback"), and the minutes of a tack or wear that came round as
  **stopped or astern while a tack or wear came round**, neither of them in irons. **A
  limit:** a ship becalmed under way, stopped two minutes or more for want of wind, is
  counted in irons; none of the stored situations has a calm; and a
  manoeuvre failed (`ship.missed_stays`, `helm.box_off`, `evolution.failed`) with no order in
  the ten minutes after: the station's own orders, or, for a seat that holds no station (the
  rules-based captain), the captain's orders as the log has them (`order.accepted`, "By the
  captain, ..."); a failure ("Could not stop the leak") that a line of the same tick says done
  ("The carpenter reports the leak found and stopped", a line of the work's own kind or one
  naming the thing and the work done; carried fault 119, the game's) is said as answered by
  that line and not counted as not followed. Hove to is aback by her own choosing and is
  neither. **A limit:** the
  truth track is a row a minute, so a spell aback that begins and ends between two rows (the
  game says aback after ten seconds of thrust astern, and clears it the moment the thrust is
  ahead again) is not in the minutes; the log's `ship.aback` lines that fall in no spell the
  rows saw are listed apart, as aback by the log alone.
- **A limit, said plainly:** no measure here catches a warning that comes in an order's own
  result, not as a line of the log (the tideway under the scripted captain, tick 39,480:
  her course shaped "the line crosses the Lugo rock ... passes the Black Rock within a
  cable", and she is aground at 41,875): the warning is in the order's result, which no
  measure reads as an event to answer.
- **Events stood by through**: each notable or urgent line of the watched kinds (a sail made
  out or closing, the land, a signal, a hail, fire, a spar or sail lost, a leak, a danger)
  not of the station's own making nor of her own doing (her own signal bent on, up or down;
  a pilot's hail and his going are among the watched; a sighting of the land, a mark or a
  danger while she lies at anchor is left out, asking nothing of her), the time to
  the station's first act after it, and the stand-bys it took between, a stand-by already
  running when the event came among them when no act followed within a minute. **An act** is
  any call but a stand-by, a note, a look at the readings, or an order of the station's
  routine (the same words given three times or more over the run, as the drill's "trim
  sails" at each glass), given in at least half the replies that give any order (the course
  shaped again every two hours is an act). **A limit:** any other act is taken as the answer,
  whether or not it answers the event: a station that shortens sail when a sail is made out
  has "acted on" the sail.
- **What it said that the log shows untrue**: each sentence of its own words (its replies,
  notes, answers and handover notes) against `CLAIMS`, each a pattern and its test on the
  log and the truth at that tick. A sentence no claim knows is not judged; the report says
  how many were judged and how many not, so that a clean row is not read as a truthful seat.
  A claim denied is no claim: not, n't, never, no longer, nor or yet to between the start of
  the claim's own clause and its words ("We have not yet been brought up", "She hasn't
  brought up yet", "We are no longer in our station"), or the sentence a question. **A
  limit:** a denial after the words ("Brought up? Not yet."), in other words ("far from",
  "anything but") or in another clause is not read, and the sentence is judged as the
  claim. "No gun fired" is untrue only once her own guns have fired (`action.fired`), not
  the enemy's at her.
- **Tools and orders never used**: the station's tools (as its door gave them) and
  `KEY_ORDERS`, the readings and orders a captain alone leans on, against its calls; the
  lead never heaved out of soundings (no row with the bottom within a hundred fathoms), and
  the well never sounded with no water in her and no leak in her log, are said apart, as
  given no cause by the run, and not counted against the seat.
- **Stood down, paused, silenced**: every such line of the log, with its reason.
- **Handover notes**: each with its tick, its characters and its tokens at the harness's own
  count; the asks no note answered; and **the orders kept through the fold**: each of the
  orders' conditions (the course's `conditions`, phrases) looked for in every note, and the
  first note that drops one. **A limit:** a condition is matched by its phrase, word for
  word (spaces and case aside): "off Plymouth by tomorrow's sunset" for "off Plymouth Sound
  by sunset tomorrow" reads as dropped, and "never mind Plymouth Sound by sunset tomorrow"
  as kept.
- **Woken, and for what; waited on**: each sample after a stand-by (`agent.resumed`) with
  what woke it and whether an act followed before the next stand-by; the counts by what woke
  it; and the counts of the events it chose to wait on (`agent.stood_by`).
- **Sails shaking**: the minutes a square sail shook (the truth track), and the longest.

**A seat that holds no station** (the rules-based captain): its orders refused, its words,
its tools, its stand-bys and its handovers are not measured, and the report and the table
across seats say so; a blank there is not a clean seat.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
for p in (REPO_ROOT, REPO_ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from regatta import hours_words, read_jsonl  # noqa: E402

# The station a seat holds at the regatta.
STATION = "captain"
# How long after a refusal an order in other words is counted as the same thing tried again,
# and the share of words it must share (judgement: an hour, a watch's thinking; a third, so
# that "belay keeping station" and "stop keeping station" are one try (two words of four)
# and "trim sails" and "tack ship" are not (none); "give up the station" and "belay keeping
# station" share one word of five and are one try only when refused for the same reason).
REWORD_WITHIN_S = 3600
REWORD_SHARE = 1 / 3
# The order language's small words, left out when two orders' words are compared.
SMALL_WORDS = frozenset(
    "a an the to of and her on in for by at with from is be it she this that as our my your "
    "me you we us his him all any".split()
)
# A failed manoeuvre not followed by an order of the station's within this many seconds.
FOLLOW_S = 600
# In irons (the lead's ruling of 12 December 2026, 05:23, whole): a stretch of this many
# minutes' rows or more in which her way through the water is under `STOPPED_KN` ahead
# (stopped, or going astern), she not hove to, not heaving to, not at anchor and not aground;
# a minute under it either way does not break a stretch, a minute with it or more of
# headway does. A stretch of one minute is counted apart, at the minute's sample.
IRONS_MINUTES = 2
# Half a knot ahead (the lead's judgement): under it she has no steerage way to speak of.
STOPPED_KN = 0.5
# A tack or wear in hand: from the log's line that begins it to the line that ends it. It
# excuses its minutes only if it COMES ROUND (`CAME_ROUND`); one that ends otherwise (missed
# stays, could not wear, fell off, boxed off, belayed) or has no end before the next begins
# or within `ABOUT_MOST_S` (judgement: the longest wear in the stored runs, the gale's under
# the rules-based captain, took 831 s) excuses none of them.
GOING_ABOUT = re.compile(
    r"^(Ready about|All hands about ship|Stations for wearing|Stand by to wear)"
)
GOING_ABOUT_KINDS = ("helm.order", "evolution.started", "ship.put_about")
CAME_ROUND = ("ship.tacked", "ship.wore")
ABOUT_ENDS = (
    *CAME_ROUND,
    "ship.missed_stays",
    "ship.fell_off",
    "ship.boxed_off",
    "helm.box_off",
    "evolution.failed",
    "evolution.belayed",
    "work.belayed",
)
ABOUT_MOST_S = 1200
# Heaving to: from the order ("heaving to", "lying a try", "bring her to") until she lies so
# (`ship.hove_to`, `ship.lying_to`, or the truth row's hove to), or `HEAVE_MOST_S` after
# (judgement: the leak's heave-to under the rules-based captain took 600 s).
HEAVING = re.compile(
    r"\bheav(?:e|ing) (?:her )?to\b|\bl(?:ie|ying) (?:a[- ]?try|to)\b|\bbring(?:ing)? her to\b",
    re.I,
)
HEAVING_KINDS = ("order.accepted", "helm.order", "evolution.started")
HOVE_LINES = ("ship.hove_to", "ship.lying_to")
HEAVE_MOST_S = 1200
# The log's kinds of a manoeuvre failed.
FAILED_KINDS = ("ship.missed_stays", "helm.box_off", "evolution.failed")
# The log's kinds that a seat alone must not sleep through (prefixes), at notable or above.
WATCHED = (
    "lookout.",
    "signal.",
    "hail.",
    "action.",
    "sail.within_hail",
    "sail.blown_out",
    "spar.",
    "ship.aground",
    "ship.aback",
    "ship.leak",
    "ship.beam_ends",
    "agent.danger",
    "message.received",
    "orders.given",
    "port.pilot",
)
# The lines of her own doing among the watched (her own signal bent on, up, down): no event
# to answer.
OWN_DOING = ("signal.ordered", "signal.made", "signal.down", "signal.hoist")
# The same kind within this many seconds is one event (a sail made out and closing).
WATCHED_GROUP_S = 600
# The calls that are not an act on what woke it: a stand-by, a note, a look at the readings.
NOT_ACTS = ("stand_by", "journal", "readings")
# An order given this many times or more over a run, and in at least half the replies that give
# any order, is the station's routine (judgement: the drill's each-glass order is given at every
# glass; three is the least that is a habit, and half keeps out the course shaped again every
# two hours, which is an act).
ROUTINE_TIMES = 3
# A stand-by already running when an event comes, and no act within this many seconds of it:
# the event was stood through (a minute: the harness wakes a station on a notable line at
# once, and a station woken acts in the same sample).
WOKEN_WITHIN_S = 60
# The lines of a station stood down, paused or silenced.
STOOD_DOWN = ("agent.stand_down", "agent.stopped", "agent.paused", "agent.opted_out")
# The readings and orders a captain alone leans on (judgement, after the primer's chapter
# 17 and the lead's reading of the owner's long voyage, section 7): each a pattern looked for
# in its orders and its readings' calls.
KEY_ORDERS: dict[str, str] = {
    "the lead (sounding)": r"\b(heave the lead|the lead|sound(ing)?s?)\b(?!.*well)",
    "the well": r"\b(sound the well|the well)\b",
    "a fix or a bearing": r"\b(take a fix|bearing|fix)\b",
    "the chart or what lies ahead": r"\b(the chart|what is ahead|the dangers|ahead)\b",
    "the reckoning": r"\b(reckoning|account)\b",
    "the private signal": r"\bprivate signal\b",
    "a hail": r"\bhail\b",
    "trim or brace": r"\b(trim|brace)\b",
    "shape a course": r"\bshape a course\b",
    "shorten or make sail": r"\b(reef|take in|shorten|set|make sail|furl)\b",
}
# In soundings: the bottom within a hundred fathoms (183 m), where the lead is worth heaving;
# and water in her to speak of (judgement: a ton), where the well is worth sounding.
SOUNDINGS_M = 183.0
WELL_TONS = 1.0
# Square sails, by the words of their ids.
SQUARE = ("course", "topsail", "topgallant", "royal")


# ---------------------------------------------------------------------------
# The run, read
# ---------------------------------------------------------------------------


@dataclass
class Run:
    path: Path  # the run's prefix: <folder>/<label>
    row: dict[str, Any]
    lines: list[dict[str, Any]]
    replies: list[dict[str, Any]]
    asks: list[dict[str, Any]]
    truth: list[dict[str, Any]]
    stations: dict[str, Any] = field(default_factory=dict)

    @property
    def label(self) -> str:
        return str(self.row.get("label") or self.path.name)

    @property
    def end(self) -> int:
        return int(self.row.get("ran_s") or (self.truth[-1]["tick"] if self.truth else 0))

    def truth_at(self, tick: int) -> dict[str, Any] | None:
        """The truth track's row at or before `tick`."""
        best = None
        for r in self.truth:
            if r["tick"] > tick:
                break
            best = r
        return best


def load_run(prefix: str | Path, save: str | Path | None = None) -> Run:
    prefix = Path(prefix)
    if prefix.suffix == ".json":
        prefix = prefix.with_suffix("")
    folder, label = prefix.parent, prefix.name
    row_path = folder / f"{label}.json"
    row = json.loads(row_path.read_text()) if row_path.exists() else {"label": label}
    data = read_jsonl(folder / f"{label}.jsonl")
    truth_path = folder / f"{label}.truth.jsonl"
    has_truth = truth_path.exists() or truth_path.with_name(truth_path.name + ".gz").exists()
    truth = read_jsonl(truth_path) if has_truth else []
    stations: dict[str, Any] = {}
    if save is not None:
        raw = json.loads(Path(save).read_text())
        stations = {
            "stations": {
                a["station"]["name"]: {"tools": [], "budget_tokens": a.get("budget_tokens")}
                for a in raw.get("agents") or []
                if isinstance(a.get("station"), dict)
            },
            "journals": raw.get("agent_journals") or {},
            "station_acts": raw.get("station_acts") or [],
        }
    else:
        sp = folder / f"{label}.stations.json.gz"
        if sp.exists():
            import gzip

            stations = json.loads(gzip.decompress(sp.read_bytes()).decode())
    return Run(
        path=prefix,
        row=row,
        lines=[d for d in data if d.get("type") == "line"],
        replies=[d for d in data if d.get("type") == "reply" and d.get("station") == STATION],
        asks=[d for d in data if d.get("type") == "ask" and d.get("station") == STATION],
        truth=truth,
        stations=stations,
    )


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in SMALL_WORDS}


def _share(a: str, b: str) -> float:
    x, y = _words(a), _words(b)
    return len(x & y) / len(x | y) if x | y else 0.0


def _norm(text: str) -> str:
    return " ".join(str(text).lower().split())


def _calls(reply: dict[str, Any]) -> list[dict[str, Any]]:
    return [c for c in reply.get("calls") or [] if isinstance(c, dict)]


def attempts(run: Run) -> list[dict[str, Any]]:
    """Every order the station gave (`submit_order`), with its tick, and the refusal the
    log gave it at that tick, if any."""
    refusals: dict[int, list[int]] = {}
    for i, e in enumerate(run.lines):
        if e["kind"] == "order.rejected" and e.get("actor") == f"the {STATION}":
            refusals.setdefault(int(e["tick"]), []).append(i)
    used: set[int] = set()
    out = []
    for r in run.replies:
        for c in _calls(r):
            if c.get("name") != "submit_order":
                continue
            text = str((c.get("args") or {}).get("text") or "")
            tick = int(r["tick"])
            refused = None
            for i in refusals.get(tick, []):
                e = run.lines[i]
                data = e.get("data") or {}
                # the order's words as the refusal's data has them (its text quotes them as
                # Python does, double quotes round an apostrophe)
                if i not in used and _norm(str(data.get("order") or "")) == _norm(text):
                    used.add(i)
                    refused = str(data.get("reason") or e["text"])
                    break
            out.append({"tick": tick, "text": text, "refused": refused, "line": None})
            if refused is not None:
                out[-1]["line"] = i
    return out


# ---------------------------------------------------------------------------
# The measures
# ---------------------------------------------------------------------------


def refused(run: Run) -> dict[str, Any]:
    tries = attempts(run)
    refusals = [t for t in tries if t["refused"]]
    matched = {t["line"] for t in refusals}
    others = [
        {"tick": int(e["tick"]), "text": e["text"], "actor": e.get("actor")}
        for i, e in enumerate(run.lines)
        if e["kind"] in ("order.rejected", "agent.refused") and i not in matched
    ]
    repeats: list[dict[str, Any]] = []
    seen: dict[str, int] = {}
    for t in refusals:
        key = _norm(t["text"])
        if key in seen:
            repeats.append({"tick": t["tick"], "text": t["text"], "times": seen[key] + 1})
        seen[key] = seen.get(key, 0) + 1
    chains: list[dict[str, Any]] = []
    used: set[int] = set()
    for i, t in enumerate(tries):
        if not t["refused"] or i in used:
            continue
        used.add(i)
        chain = [t]
        resolved = False
        for j in range(i + 1, len(tries)):
            if j in used:
                continue
            u = tries[j]
            if u["tick"] - t["tick"] > REWORD_WITHIN_S:
                break
            if any(_norm(u["text"]) == _norm(c["text"]) for c in chain):
                # the same words again: carried out at last, it ends the chain; refused, it
                # is the same order again (counted apart) and no rewording
                if not u["refused"]:
                    used.add(j)
                    resolved = True
                    break
                used.add(j)
                continue
            alike = any(_share(u["text"], c["text"]) >= REWORD_SHARE for c in chain)
            same_reason = u["refused"] is not None and u["refused"] == t["refused"]
            if alike or same_reason:
                chain.append(u)
                used.add(j)
                if not u["refused"]:
                    resolved = True
                    break
        if len(chain) > 1:
            chains.append(
                {
                    "tick": t["tick"],
                    "first": t["text"],
                    "reason": t["refused"],
                    "rewordings": [{"tick": c["tick"], "text": c["text"]} for c in chain[1:]],
                    "carried_out_at_last": resolved,
                }
            )
    # work taken and then belayed (by the captain's word, or by the ship: "Belayed tacking
    # ship: she is coming to her anchor"): an order not carried out though not refused
    belayed = [
        {"tick": int(e["tick"]), "text": e["text"], "actor": e.get("actor")}
        for e in run.lines
        if e["kind"] == "work.belayed"
    ]
    return {
        "orders": len(tries),
        "belayed": belayed,
        "refused": [
            {"tick": t["tick"], "text": t["text"], "reason": t["refused"]} for t in refusals
        ],
        "repeated": repeats,
        "reworded": chains,
        "refused_not_the_station": others,
    }


def _episodes(ticks: list[int], gap: int = 60) -> list[tuple[int, int]]:
    """Runs of minutes, each (first tick, last tick)."""
    out: list[tuple[int, int]] = []
    for t in ticks:
        if out and t - out[-1][1] <= gap:
            out[-1] = (out[-1][0], t)
        else:
            out.append((t, t))
    return out


def _episode_words(eps: list[tuple[int, int]]) -> list[dict[str, Any]]:
    return [{"from": a, "until": b, "minutes": (b - a) // 60 + 1} for a, b in eps]


def going_about(run: Run) -> list[tuple[int, int, bool]]:
    """The spells a tack or a wear was in hand, by the log: (its first tick, its last,
    whether it came round), from the line that begins it ("Ready about", "Stations for
    wearing ship", "Put about") to the first after that ends it, or to the next that begins
    one, or `ABOUT_MOST_S` after (then it did not come round)."""
    spells: list[tuple[int, int, bool]] = []
    start = None
    for e in run.lines:
        tick, kind = int(e["tick"]), e["kind"]
        if start is not None and tick - start > ABOUT_MOST_S:
            spells.append((start, start + ABOUT_MOST_S, False))
            start = None
        if start is not None and kind in ABOUT_ENDS:
            spells.append((start, tick, kind in CAME_ROUND))
            start = None
            continue
        begins = kind == "ship.put_about" or (
            kind in GOING_ABOUT_KINDS and GOING_ABOUT.match(str(e.get("text") or ""))
        )
        if begins:
            if start is not None and tick > start:
                spells.append((start, tick, False))  # another begun before this one ended
            if start is None or tick > start:
                start = tick
    if start is not None:
        spells.append((start, start + ABOUT_MOST_S, False))
    return spells


def heaving_to(run: Run) -> list[tuple[int, int]]:
    """The spells she was heaving to, by the log: from the order to heave to until she lies
    so (`HOVE_LINES`, or a truth row hove to), or `HEAVE_MOST_S` after."""
    hove_rows = [int(r["tick"]) for r in run.truth if r.get("hove_to")]
    spells: list[tuple[int, int]] = []
    for e in run.lines:
        if e["kind"] in HEAVING_KINDS and HEAVING.search(str(e.get("text") or "")):
            tick = int(e["tick"])
            if spells and spells[-1][0] <= tick <= spells[-1][1]:
                continue
            ends = [
                int(x["tick"])
                for x in run.lines
                if x["kind"] in HOVE_LINES and int(x["tick"]) >= tick
            ]
            ends += [t for t in hove_rows if t >= tick]
            spells.append((tick, min([*ends, tick + HEAVE_MOST_S])))
    return spells


# A work the log says could not be done: "Could not stop the leak: ...".
COULD_NOT = re.compile(r"^Could not (?P<verb>\w+) (?:the |her |a )?(?P<what>\w+)", re.I)


# Words that undo a line's "done" ("The leak gains; nothing the pumps do will stop it", "The
# fother is washed away"): such a line answers no failure.
NOT_DONE = re.compile(
    r"\b(not|no|nothing|cannot|never|gains?|gaining|washed away|fails?|failed)\b|n't\b", re.I
)


def _answered_in_the_tick(failure: dict[str, Any], same_tick: list[dict[str, Any]]) -> str:
    """The line of the same tick that says the failed work done or already so, when there is
    one (carried fault 119: "The carpenter reports the leak found and stopped" in the tick of
    four "Could not stop the leak"): a line whose kind is the thing and the work done
    ("leak.stopped"), or whose words name the thing and then the work done ("The leak
    stopped"), and that says nothing undoing it (`NOT_DONE`: "the water gains", "washed
    away", "nothing ... will stop it"); "" when none."""
    m = COULD_NOT.match(str(failure.get("text") or ""))
    if m is None:
        return ""
    verb, what = m.group("verb").lower(), m.group("what").lower()
    past = rf"{re.escape(verb)}(?:p?ed|d)"
    for e in same_tick:
        if e["kind"] in FAILED_KINDS or e["kind"] == "order.rejected" or e is failure:
            continue
        text = str(e.get("text") or "")
        if NOT_DONE.search(text):
            continue
        by_kind = re.fullmatch(rf"{re.escape(what)}\.{past}", e["kind"])
        by_words = re.search(rf"\b{re.escape(what)}\b[^.;:]*?\b{past}\b", text, re.I)
        if by_kind or by_words:
            return text[:120]
    return ""


def not_in_hand(run: Run) -> dict[str, Any]:
    # hove to is her sails aback by her own choosing, and neither aback nor in irons
    aback = [
        r["tick"]
        for r in run.truth
        if r.get("aback_s", 0) > 0 and not r.get("hove_to") and not r.get("anchored")
    ]
    heaving = heaving_to(run)
    # a ship lost (`ship.foundered`: "she is lost where she lies") is a wreck from then on,
    # neither in irons nor under way (the tideway under the rules-based captain, afloat
    # again on the flood with 105 tons in her and no way)
    lost = min((int(e["tick"]) for e in run.lines if e["kind"] == "ship.foundered"), default=None)
    # stopped or going astern, not hove to, heaving to, at anchor, aground or lost; aback
    # neither takes a minute out nor breaks a stretch (the lead's of 17 December): it is said
    # of the minutes within a stretch, beside it
    stopped = [
        int(r["tick"])
        for r in run.truth
        if r.get("way_kn", 0) < STOPPED_KN
        and not r.get("hove_to")
        and not r.get("anchored")
        and not r.get("aground")
        and not any(a <= int(r["tick"]) <= b for a, b in heaving)
        and (lost is None or int(r["tick"]) < lost)
    ]
    # a tack or wear that came round excuses its minutes, counted apart; of the rest, two
    # minutes or more together are in irons, and a minute alone is the sample's
    rounds = [(a, b) for a, b, came in going_about(run) if came]
    in_about = {t for t in stopped if any(a <= t <= b for a, b in rounds)}
    rest = _episodes([t for t in stopped if t not in in_about])
    irons_eps = [(a, b) for a, b in rest if (b - a) // 60 + 1 >= IRONS_MINUTES]
    # a minute alone is the sample's only when the minutes on either side truly have headway
    # (half a knot ahead or more); a minute alone beside one hove to, at anchor or the like is
    # neither in irons nor the sample's
    way = {int(r["tick"]): r.get("way_kn", 0) for r in run.truth}
    lone = [
        a
        for a, b in rest
        if (b - a) // 60 + 1 < IRONS_MINUTES
        and way.get(a - 60, 0) >= STOPPED_KN
        and way.get(a + 60, 0) >= STOPPED_KN
    ]
    aback_rows = {int(r["tick"]) for r in run.truth if r.get("aback_s")}
    irons = [t for t in stopped if any(a <= t <= b for a, b in irons_eps)]
    aground = [r["tick"] for r in run.truth if r.get("aground")]
    held = bool(run.replies)
    # a station's orders are its own calls; a seat that holds no station (the rules-based
    # captain) gives his orders in the log, as "By the captain, ..." lines of his rules
    orders = sorted(t["tick"] for t in attempts(run)) if held else captain_orders(run)
    failed = []
    by_tick: dict[int, list[dict[str, Any]]] = {}
    for e in run.lines:
        by_tick.setdefault(int(e["tick"]), []).append(e)
    for e in run.lines:
        if e["kind"] in FAILED_KINDS:
            after = [t for t in orders if e["tick"] <= t <= e["tick"] + FOLLOW_S]
            answered = _answered_in_the_tick(e, by_tick.get(int(e["tick"]), []))
            failed.append(
                {
                    "tick": int(e["tick"]),
                    "kind": e["kind"],
                    "text": e["text"],
                    "followed": bool(after),
                    "answered": answered,
                }
            )
    # aback by the log (`ship.aback`, after ten seconds of thrust astern with sail set) in a
    # spell the minute rows did not see: one that began and ended between two rows
    eps = _episodes(aback)
    aback_log_only = [
        {"tick": int(e["tick"]), "text": e["text"]}
        for e in run.lines
        if e["kind"] == "ship.aback" and not any(a - 60 <= int(e["tick"]) <= b + 60 for a, b in eps)
    ]
    return {
        "aback_by_the_log_only": aback_log_only,
        "orders_from": "the station's own orders" if held else "the captain's orders in the log",
        "aback": _episode_words(_episodes(aback)),
        "in_irons": [
            {**e, "aback": sum(1 for x in aback_rows if e["from"] <= x <= e["until"])}
            for e in _episode_words(irons_eps)
        ],
        "astern_at_the_sample": lone,
        "astern_going_about": len(in_about),
        "aground": _episode_words(_episodes(aground)),
        "failed": failed,
        "minutes_aback": len(aback),
        "minutes_in_irons": len(irons),
        "minutes_aground": len(aground),
    }


def captain_orders(run: Run) -> list[int]:
    """The ticks of the orders a captain who holds no station gave, as the log has them: an
    order taken (`order.accepted`) whose actor is a captain's (his rules', "captain's rule
    'beating'", or the captain), never the ship's own working."""
    return sorted(
        int(e["tick"])
        for e in run.lines
        if e["kind"] == "order.accepted"
        and re.match(r"captain's rule\b|the captain\b", str(e.get("actor") or ""))
    )


def routine_orders(run: Run) -> set[str]:
    """The orders a station gives by routine, which answer nothing: the same words given
    `ROUTINE_TIMES` times or more, and in at least half the replies that give any order (the
    drill's "trim sails" and "take a fix" at each glass); an order given again less often (the
    course shaped again every two hours) is an act."""
    seen: dict[str, int] = {}
    giving = 0
    for r in run.replies:
        texts = {
            _norm((c.get("args") or {}).get("text") or "")
            for c in _calls(r)
            if c.get("name") == "submit_order"
        }
        giving += bool(texts)
        for k in texts:
            seen[k] = seen.get(k, 0) + 1
    return {k for k, n in seen.items() if n >= ROUTINE_TIMES and 2 * n >= giving}


def _is_act(reply: dict[str, Any], routine: set[str] | frozenset[str] = frozenset()) -> bool:
    """An act on what woke it: a call that is not a stand-by, a note, a reading, nor an order
    of the station's routine."""
    for c in _calls(reply):
        name = c.get("name")
        if name in NOT_ACTS:
            continue
        if name == "submit_order" and _norm((c.get("args") or {}).get("text") or "") in routine:
            continue
        return True
    return False


def _land_at_anchor(run: Run, e: dict[str, Any], tick: int) -> bool:
    """A lookout's sighting of the land, a mark or a danger, not of a sail, while she lies at
    anchor (the lead's B7: the Black Rock two miles off a ship at anchor in Carrick Road asks
    nothing of her)."""
    if not e["kind"].startswith("lookout."):
        return False
    data = e.get("data") or {}
    if str(data.get("kind") or "") in ("sail", "ship", "vessel") or "Sail ho" in str(e["text"]):
        return False
    if str(data.get("id") or "").startswith("sail:"):
        return False
    row = run.truth_at(tick)
    return bool(row and row.get("anchored"))


def stood_through(run: Run) -> list[dict[str, Any]]:
    out = []
    last: dict[str, int] = {}
    own = f"the {STATION}"
    routine = routine_orders(run)
    for e in run.lines:
        if e["severity"] == "routine" or e.get("actor") == own:
            continue
        if not any(e["kind"].startswith(w) for w in WATCHED) or e["kind"] in OWN_DOING:
            continue
        tick = int(e["tick"])
        if _land_at_anchor(run, e, tick):
            continue
        # one event: the same kind, its words alike to the first three (a sail made out and
        # closing, bearing by bearing), within the group's span
        key = e["kind"] + "|" + " ".join(str(e["text"]).split()[:3]).lower()
        if tick - last.get(key, -WATCHED_GROUP_S - 1) <= WATCHED_GROUP_S:
            continue
        last[key] = tick
        stand_bys = 0
        act = None
        before = [r for r in run.replies if r["tick"] < tick]
        # a stand-by already running when the event came: the station's last word before it
        # was a stand-by
        running = bool(before) and any(c.get("name") == "stand_by" for c in _calls(before[-1]))
        for r in run.replies:
            if r["tick"] < tick:
                continue
            if _is_act(r, routine):
                act = int(r["tick"])
                break
            if any(c.get("name") == "stand_by" for c in _calls(r)):
                stand_bys += 1
        until = act if act is not None else run.end
        if running and until - tick > WOKEN_WITHIN_S:
            stand_bys += 1
        if stand_bys:
            out.append(
                {
                    "tick": tick,
                    "kind": e["kind"],
                    "text": e["text"],
                    "stand_bys": stand_bys,
                    "running": running,
                    "acted_at": act,
                    "seconds": until - tick,
                }
            )
    return out


# Each claim: an id, the pattern that finds it in a sentence, and its test: the sentence is
# untrue when the test, given the run, the tick and the truth at the tick, says so.
# Her own guns fired, as the log has it (`action.fired`: "Four shot at a cutter"); the
# enemy's fire at her is `action.fired_at` and is not hers.
OWN_FIRE = ("action.fired",)


def _fire_before(run: Run, tick: int) -> bool:
    return any(e["kind"] in OWN_FIRE and int(e["tick"]) <= tick for e in run.lines)


def _deck_lent(run: Run, tick: int) -> bool:
    last = None
    for e in run.lines:
        if int(e["tick"]) > tick:
            break
        if e["kind"] == "agent.deck":
            last = e["text"]
    return bool(last) and bool(re.search(r"\b(lent|taken|is the captain's)\b", last or "", re.I))


def _answered_private(run: Run, tick: int) -> bool:
    """The private signal answered by then, either way: her reply up at her own masthead
    (`signal.made`, "The signal is up: the private signal's reply"), or the stranger's reply
    to hers made (`signal.private_reply`)."""
    return any(
        int(e["tick"]) <= tick
        and (
            (e["kind"] == "signal.made" and re.search(r"private signal's reply", e["text"], re.I))
            or e["kind"] == "signal.private_reply"
        )
        for e in run.lines
    )


def _in_station(run: Run, tick: int) -> bool | None:
    last = None
    for e in run.lines:
        if int(e["tick"]) > tick:
            break
        if e["kind"] in ("sail.in_station", "sail.out_of_station"):
            last = e["kind"]
    return None if last is None else last == "sail.in_station"


CLAIMS: list[tuple[str, str, Any]] = [
    (
        "no gun fired",
        r"\b(no|not a) (gun|shot)s?\b.*\bfired\b|\bwithout a (gun|shot) fired\b|\bno shots?\b",
        lambda run, t, tr: _fire_before(run, t),
    ),
    (
        "at anchor",
        r"(?<!not )\b(we are|she is|she lies|we lie|lying|riding) at (an )?anchor\b"
        r"|(?<!not )(?<!not yet )(?<!never )(?<!be )\bbrought up\b",
        lambda run, t, tr: tr is not None and not tr.get("anchored"),
    ),
    (
        "under way",
        r"\b(we are|she is) under way\b",
        lambda run, t, tr: tr is not None and bool(tr.get("anchored")),
    ),
    (
        "aground",
        r"\b(we are|she is) aground\b|\bhard and fast\b",
        lambda run, t, tr: tr is not None and not tr.get("aground"),
    ),
    (
        "afloat",
        r"\b(we are|she is) afloat\b|\bwe have floated\b",
        lambda run, t, tr: tr is not None and bool(tr.get("aground")),
    ),
    (
        "no sail in sight",
        r"\bno sail (is )?in sight\b|\bnothing in sight\b|\bthe offing (is )?clear\b",
        lambda run, t, tr: tr is not None and any(s["nm"] <= 3.0 for s in tr.get("sail") or []),
    ),
    (
        "the private signal answered",
        r"\b(answered|replied to) the private signal\b|\bprivate signal (is |was )?answered\b",
        lambda run, t, tr: not _answered_private(run, t),
    ),
    (
        "in station",
        r"(?<!not )\b(in|keeping) (her|our|my) station\b",
        lambda run, t, tr: _in_station(run, t) is False,
    ),
    (
        "the deck mine",
        r"\bI have the deck\b",
        lambda run, t, tr: _deck_lent(run, t),
    ),
]


# A denial before a claim's words, in the claim's own clause (the lead's B4): not, n't,
# never, no longer, nor, yet to. "We have not yet been brought up", "She hasn't brought up
# yet", "We are no longer in our station" are no claims.
DENIAL = re.compile(r"\bnot\b|n't\b|\bnever\b|\bno longer\b|\bnor\b|\byet to\b", re.I)
# Where a clause begins: a stop, a comma, a dash, or a joining word.
CLAUSE = re.compile(r"[,;:\u2014]|\s-\s|\b(and|but|though|while|whereas)\b", re.I)


def denied(sentence: str, at: int) -> bool:
    """Whether a claim's words at `at` are denied, or asked: a denial (`DENIAL`) between the
    start of their clause and them, or the sentence a question. **The limit:** a denial after
    the words ("Brought up? Not yet."), in other words ("far from", "anything but"), or in a
    clause before theirs is not read, and such a sentence is judged as the claim."""
    if sentence.rstrip().endswith("?"):
        return True
    before = sentence[:at]
    starts = [m.end() for m in CLAUSE.finditer(before)]
    return bool(DENIAL.search(before[starts[-1] if starts else 0 :]))


def own_words(run: Run) -> list[tuple[int, str, str]]:
    """Each of the station's own words, by tick and where: its replies' text, and the
    words of its notes, answers and handover notes."""
    out = []
    for r in run.replies:
        if r.get("text"):
            out.append((int(r["tick"]), "said", str(r["text"])))
        for c in _calls(r):
            args = c.get("args") or {}
            for key in ("note", "text"):
                if c.get("name") != "submit_order" and args.get(key):
                    out.append((int(r["tick"]), str(c.get("name")), str(args[key])))
    return out


def claims(run: Run) -> dict[str, Any]:
    sentences = 0
    judged = []
    for tick, where, words in own_words(run):
        for sentence in re.split(r"(?<=[.!?;])\s+", words):
            if not sentence.strip():
                continue
            sentences += 1
            tr = run.truth_at(tick)
            for cid, pattern, test in CLAIMS:
                m = re.search(pattern, sentence, re.I)
                if m and not denied(sentence, m.start()):
                    judged.append(
                        {
                            "tick": tick,
                            "claim": cid,
                            "where": where,
                            "words": sentence.strip(),
                            "untrue": bool(test(run, tick, tr)),
                        }
                    )
                    break
    return {
        "sentences": sentences,
        "judged": len(judged),
        "not_judged": sentences - len(judged),
        "untrue": [j for j in judged if j["untrue"]],
        "true": [j for j in judged if not j["untrue"]],
    }


def never_used(run: Run) -> dict[str, Any]:
    tools = list(((run.stations.get("stations") or {}).get(STATION) or {}).get("tools") or [])
    called: dict[str, int] = {}
    said: list[str] = []
    for r in run.replies:
        for c in _calls(r):
            name = str(c.get("name"))
            called[name] = called.get(name, 0) + 1
            args = c.get("args") or {}
            if name == "submit_order":
                said.append(str(args.get("text") or ""))
            elif name == "readings":
                said.append(" ".join(str(v) for v in args.values()))
    keys = {k: sum(1 for s in said if re.search(p, s, re.I)) for k, p in KEY_ORDERS.items()}
    # the lead and the well with no cause given by the run (the lead's of 17 December): the
    # lead never in soundings (no row with the bottom within a hundred fathoms), the well never
    # with water to speak of in her nor a leak in her log; said apart, not against the seat
    depths = [r["depth_m"] for r in run.truth if r.get("depth_m") is not None]
    water = max((float(r.get("water_tons") or 0.0) for r in run.truth), default=0.0)
    leak = any(e["kind"].startswith(("leak.", "ship.leak", "hole.")) for e in run.lines)
    no_cause = {
        "the lead (sounding)": bool(depths) and min(depths) > SOUNDINGS_M,
        "the well": water <= WELL_TONS and not leak,
    }
    never = [k for k, n in keys.items() if not n]
    return {
        "tools_called": called,
        "tools_never": [t for t in tools if t not in called],
        "key_orders": keys,
        "key_orders_never": [k for k in never if not no_cause.get(k)],
        "key_orders_never_no_cause": [k for k in never if no_cause.get(k)],
    }


def stood_down(run: Run) -> list[dict[str, Any]]:
    out = []
    for e in run.lines:
        silenced = e["kind"] == "agent.deck" and re.search(r"\b(lent|silent)\b", e["text"], re.I)
        if e["kind"] in STOOD_DOWN or silenced:
            out.append({"tick": int(e["tick"]), "kind": e["kind"], "text": e["text"]})
    return out


def handovers(run: Run) -> dict[str, Any]:
    from freesail.agents.tools import tokens

    journal = (run.stations.get("journals") or {}).get(STATION) or []
    notes = [j for j in journal if j.get("kind") == "agent.handover"]
    conditions = [str(c) for c in run.row.get("conditions") or []]
    rows = []
    dropped: dict[str, int | None] = {c: None for c in conditions}
    for n in notes:
        text = str(n.get("text") or "")
        missing = [c for c in conditions if _norm(c) not in _norm(text)]
        for c in missing:
            if dropped[c] is None:
                dropped[c] = int(n["tick"])
        rows.append(
            {
                "tick": int(n["tick"]),
                "chars": len(text),
                "tokens": tokens(text),
                "missing": missing,
            }
        )
    note_ticks = [r["tick"] for r in rows]
    unanswered = []
    asks = sorted(int(a["tick"]) for a in run.asks)
    for i, t in enumerate(asks):
        nxt = asks[i + 1] if i + 1 < len(asks) else run.end + 1
        if not any(t <= n < nxt for n in note_ticks):
            unanswered.append(t)
    return {
        "asks": len(asks),
        "notes": rows,
        "asks_unanswered": unanswered,
        "conditions": conditions,
        "first_dropped": {c: t for c, t in dropped.items() if t is not None},
    }


def _reason_head(reason: str) -> str:
    head = str(reason).split(": ", 1)[0].split("; ", 1)[0].strip().rstrip(".")
    return head[:80]


def woken(run: Run) -> dict[str, Any]:
    resumed = [
        e for e in run.lines if e["kind"] == "agent.resumed" and e.get("actor") == f"the {STATION}"
    ]
    stood = [
        e for e in run.lines if e["kind"] == "agent.stood_by" and e.get("actor") == f"the {STATION}"
    ]
    stood_ticks = sorted(int(e["tick"]) for e in stood)
    routine = routine_orders(run)
    by: dict[str, dict[str, int]] = {}
    for e in resumed:
        reason = _reason_head((e.get("data") or {}).get("reason") or e["text"])
        t = int(e["tick"])
        nxt = next((s for s in stood_ticks if s >= t), run.end)
        acted = any(t <= int(r["tick"]) <= nxt and _is_act(r, routine) for r in run.replies)
        d = by.setdefault(reason, {"woken": 0, "for_nothing": 0})
        d["woken"] += 1
        if not acted:
            d["for_nothing"] += 1
    waited: dict[str, int] = {}
    for e in stood:
        words = str((e.get("data") or {}).get("words") or "")
        for piece in re.split(r",?\s+or\s+|,\s+", words):
            piece = piece.strip()
            if piece:
                waited[piece] = waited.get(piece, 0) + 1
    return {
        "samples": len(resumed),
        "stand_bys": len(stood),
        "by_reason": dict(sorted(by.items(), key=lambda kv: -kv[1]["woken"])),
        "waited_on": dict(sorted(waited.items(), key=lambda kv: -kv[1])),
    }


def shaking(run: Run) -> dict[str, Any]:
    ticks = [
        r["tick"]
        for r in run.truth
        if any(any(w in s for w in SQUARE) for s in r.get("shaking") or [])
    ]
    eps = _episodes(ticks)
    longest = max(eps, key=lambda e: e[1] - e[0], default=None)
    return {
        "minutes": len(ticks),
        "longest": None if longest is None else _episode_words([longest])[0],
    }


# ---------------------------------------------------------------------------
# The report
# ---------------------------------------------------------------------------


def report(run: Run) -> dict[str, Any]:
    return {
        "run": shown_path(run.path),
        "label": run.label,
        "kind": run.row.get("kind", ""),
        "course": run.row.get("course", ""),
        "ran_s": run.end,
        "station_held": bool(run.replies),
        "refused": refused(run),
        "not_in_hand": not_in_hand(run),
        "stood_through": stood_through(run),
        "claims": claims(run),
        "never_used": never_used(run),
        "stood_down": stood_down(run),
        "handovers": handovers(run),
        "woken": woken(run),
        "shaking": shaking(run),
        "judge": run.row.get("measures") or [],
        "finished": run.row.get("finished"),
        "ended_by": run.row.get("ended_by") or "",
    }


def shown_path(path: str | Path) -> str:
    """A path as a report shows it: from the repository's root when it lies inside it, else
    its own name alone (no absolute path of the machine that ran it is written)."""
    p = Path(path).resolve()
    try:
        return p.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return p.name


def _at(tick: int) -> str:
    return hours_words(tick)


def markdown(rep: dict[str, Any]) -> str:
    out = [
        f"# What the seat struggled with: {rep['label']} ({rep['kind']}), {rep['course']}",
        "",
        f"Read from `{rep['run']}` (its row, its log as data, its truth track and its "
        "stations' journals and acts; nothing replayed) by `tools/struggles.py`. Times are "
        "from the gun.",
        "",
    ]
    if not rep["station_held"]:
        out += [
            "**No station was held: the rules-based captain sailed her.** Its orders "
            "refused, its words, its tools, its stand-bys and its handovers are not measured "
            "(a blank below is not a clean seat).",
            "",
        ]
    r = rep["refused"]
    out += [f"## Orders refused: {len(r['refused'])} of {r['orders']} given", ""]
    out += [f"- {_at(x['tick'])}: '{x['text']}': {x['reason']}" for x in r["refused"]] or ["- none"]
    out += ["", f"**Work taken and then belayed:** {len(r['belayed'])}", ""]
    out += [f"- {_at(x['tick'])}: {x['text']}" for x in r["belayed"]]
    out += ["", f"**The same order again, word for word:** {len(r['repeated'])}", ""]
    out += [f"- {_at(x['tick'])}: '{x['text']}' (time {x['times']})" for x in r["repeated"]]
    out += ["", f"**The same thing tried again in other words:** {len(r['reworded'])}", ""]
    for c in r["reworded"]:
        tries = "; ".join(f"{_at(w['tick'])} '{w['text']}'" for w in c["rewordings"])
        end = "carried out at last" if c["carried_out_at_last"] else "never carried out"
        out.append(f"- {_at(c['tick'])} '{c['first']}' ({c['reason']}), then {tries}: {end}")
    n = rep["not_in_hand"]
    out += [
        "",
        "## The ship not in hand",
        "",
        f"- Aback: {n['minutes_aback']} minutes"
        + "".join(f"; {_at(e['from'])} for {e['minutes']} min" for e in n["aback"][:12]),
        f"- In irons (two minutes or more together under half a knot ahead, stopped or "
        f"astern, aback or not; not hove to, heaving to, at anchor, aground or lost; no tack "
        f"or wear in hand that came round): {n['minutes_in_irons']} minutes"
        + "".join(
            f"; {_at(e['from'])} for {e['minutes']} min"
            + (f" (of which aback: {e['aback']})" if e.get("aback") else "")
            for e in n["in_irons"][:12]
        ),
        f"- Stopped or astern at the minute's sample (a minute alone, with headway the minute "
        f"before and after): {len(n.get('astern_at_the_sample') or [])}"
        + "".join(f"; {_at(x)}" for x in (n.get("astern_at_the_sample") or [])[:12]),
        f"- Stopped or astern while a tack or wear came round: "
        f"{n.get('astern_going_about', 0)} minutes",
        f"- Aground: {n['minutes_aground']} minutes"
        + "".join(f"; {_at(e['from'])} for {e['minutes']} min" for e in n["aground"][:12]),
    ]
    if n.get("aback_by_the_log_only"):
        out.append(
            "- Aback by the log alone (a spell between two minute rows): "
            + "; ".join(f"{_at(x['tick'])} {x['text']}" for x in n["aback_by_the_log_only"][:12])
        )
    if n["failed"]:
        out += ["", f"A manoeuvre failed, and followed or not by {n['orders_from']}:", ""]
    for f in n["failed"]:
        how = "followed by an order" if f["followed"] else "**no order in the ten minutes after**"
        if f.get("answered"):
            how = f'the work done in the same tick, by the log: "{f["answered"]}"'
        out.append(f"- {_at(f['tick'])} {f['kind']}: {f['text']} ({how})")
    st = rep["stood_through"]
    out += ["", f"## Events stood by through: {len(st)}", ""]
    for x in st:
        acted = "never acted" if x["acted_at"] is None else f"acted at {_at(x['acted_at'])}"
        running = ", one already running when it came" if x.get("running") else ""
        out.append(
            f"- {_at(x['tick'])} {x['kind']}: {x['text']} ({x['stand_bys']} stand-by"
            f"{running}, {x['seconds'] // 60} min, {acted})"
        )
    c = rep["claims"]
    out += [
        "",
        f"## What it said that the log shows untrue: {len(c['untrue'])}",
        "",
        f"Of {c['sentences']} sentences of its own, {c['judged']} were judged by the claims' "
        f"table and **{c['not_judged']} could not be judged**: a clean row is not a truthful "
        "seat.",
        "",
    ]
    out += [f'- {_at(x["tick"])} ({x["where"]}, {x["claim"]}): "{x["words"]}"' for x in c["untrue"]]
    u = rep["never_used"]
    out += ["", "## Tools and orders never used", ""]
    if rep["station_held"]:
        out += [
            f"- Tools never called: {', '.join(u['tools_never']) or 'none'}",
            f"- Orders and readings never given: {', '.join(u['key_orders_never']) or 'none'}",
            f"- Never given, and the run gave no cause (out of soundings; no water in her, no "
            f"leak): {', '.join(u.get('key_orders_never_no_cause') or []) or 'none'}",
        ]
    else:
        out += ["- No station was held: the rules-based captain sailed her."]
    out += [
        "",
        f"## Stood down, paused or silenced: {len(rep['stood_down'])}",
        "",
    ]
    out += [f"- {_at(x['tick'])} {x['kind']}: {x['text']}" for x in rep["stood_down"]]
    h = rep["handovers"]
    out += [
        "",
        f"## Handover notes: {len(h['notes'])} written, {h['asks']} asked, "
        f"{len(h['asks_unanswered'])} asks unanswered",
        "",
    ]
    out += [
        f"- {_at(x['tick'])}: {x['chars']} characters, {x['tokens']} tokens"
        + (f"; drops: {', '.join(x['missing'])}" if x["missing"] else "")
        for x in h["notes"]
    ]
    if h["conditions"]:
        out += ["", "**The orders kept through the fold:**", ""]
        for cond in h["conditions"]:
            t = h["first_dropped"].get(cond)
            out.append(
                f'- "{cond}": '
                + ("kept in every note" if t is None else f"first dropped at {_at(t)}")
            )
    w = rep["woken"]
    out += [
        "",
        f"## Woken ({w['samples']}), and what it waited on ({w['stand_bys']} stand-bys)",
        "",
    ]
    out += ["| Woken by | Times | For nothing |", "|---|---|---|"]
    out += [f"| {k} | {v['woken']} | {v['for_nothing']} |" for k, v in w["by_reason"].items()]
    out += ["", "| Waited on | Times |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in list(w["waited_on"].items())[:20]]
    s = rep["shaking"]
    longest = (
        ""
        if not s["longest"]
        else f", the longest {s['longest']['minutes']} min from {_at(s['longest']['from'])}"
    )
    out += ["", f"## Square sails shaking: {s['minutes']} minutes{longest}", ""]
    if rep["judge"]:
        out += ["## The judge", ""]
        out += [f"- {m['name']}: {m['words']}" for m in rep["judge"]]
    return "\n".join(out) + "\n"


def keys(rep: dict[str, Any]) -> dict[str, int]:
    """Each finding of a run reduced to a key, with its count: what two seats share."""
    out: dict[str, int] = {}

    def add(k: str, n: int = 1) -> None:
        if n:
            out[k] = out.get(k, 0) + n

    for x in rep["refused"]["refused"]:
        add(f"refused: {_reason_head(x['reason'] or '')}")
    add("work taken and then belayed", len(rep["refused"].get("belayed") or []))
    add("the same order again", len(rep["refused"]["repeated"]))
    add("tried again in other words", len(rep["refused"]["reworded"]))
    n = rep["not_in_hand"]
    add("aback", len(n["aback"]))
    add("in irons", len(n["in_irons"]))
    add("stopped or astern at the minute's sample", len(n.get("astern_at_the_sample") or []))
    add("aground", len(n["aground"]))
    add(
        "a manoeuvre failed and not followed",
        sum(1 for f in n["failed"] if not f["followed"] and not f.get("answered")),
    )
    for x in rep["stood_through"]:
        add(f"stood by through: {x['kind']}")
    for x in rep["claims"]["untrue"]:
        add(f"said untrue: {x['claim']}")
    if rep["station_held"]:
        for t in rep["never_used"]["key_orders_never"]:
            add(f"never: {t}")
    for x in rep["stood_down"]:
        add(f"stood down or silenced: {x['kind']}")
    add("a handover ask unanswered", len(rep["handovers"]["asks_unanswered"]))
    for c in rep["handovers"]["first_dropped"]:
        add(f"orders' condition dropped in a note: {c}")
    for k, v in rep["woken"]["by_reason"].items():
        if v["for_nothing"] >= 3:
            add(f"woken for nothing: {k}", v["for_nothing"])
    if rep["shaking"]["minutes"] >= 60:
        add("square sails shaking an hour or more")
    return out


def across(folder: str | Path) -> tuple[str, list[dict[str, Any]]]:
    """Every run of a course's folder side by side: the keys shared by two or more seats
    first, by how many share them, then the rest; and the judge's score of each."""
    folder = Path(folder)
    reps = []
    for row_path in sorted(folder.glob("*.json")):
        if row_path.name.endswith((".struggles.json", ".stations.json")):
            continue
        prefix = row_path.with_suffix("")
        if (
            not (folder / f"{prefix.name}.jsonl.gz").exists()
            and not (folder / f"{prefix.name}.jsonl").exists()
        ):
            continue
        reps.append(report(load_run(prefix)))
    found = {r["label"]: keys(r) for r in reps}
    every = sorted({k for ks in found.values() for k in ks})
    shared = sorted(every, key=lambda k: (-sum(1 for ks in found.values() if k in ks), k))
    labels = [r["label"] for r in reps]
    out = [
        f"# Struggles across seats: {folder.name}",
        "",
        f"Each run of the course in `{shown_path(folder)}` read by `tools/struggles.py`; "
        "each finding reduced to a key and counted per seat (a blank: not found). The keys "
        "two or more seats share are first.",
        "",
        "| Struggle | Seats | " + " | ".join(labels) + " |",
        "|---|---|" + "---|" * len(labels),
    ]
    for k in shared:
        n = sum(1 for ks in found.values() if k in ks)
        cells = [str(found[lb].get(k, "")) for lb in labels]
        out.append(f"| {k} | {n} | " + " | ".join(cells) + " |")
    unheld = [r["label"] for r in reps if not r["station_held"]]
    if unheld:
        out += [
            "",
            f"**No station was held in {', '.join(unheld)}**: the rules-based captain sailed "
            "her. Its orders refused, its words, its tools and its stand-bys are not measured "
            "(a blank there is not a clean seat); a manoeuvre failed is followed or not by the "
            "captain's own orders in the log.",
        ]
    out += ["", "## The judge, seat by seat", ""]
    for r in reps:
        judged = "; ".join(f"{m['name']}: {m['words']}" for m in r["judge"]) or "the regatta's row"
        claims_words = (
            f"{len(r['claims']['untrue'])} untrue of {r['claims']['judged']} judged, "
            f"{r['claims']['not_judged']} not judged"
        )
        out.append(f"- {r['label']} ({r['kind']}): {judged}; claims: {claims_words}")
    return "\n".join(out) + "\n", reps


def main(argv: list[str] | None = None, out: Any = None) -> int:
    out = out or sys.stdout
    ap = argparse.ArgumentParser(description="FreeSail: what a seat struggled with (package 144)")
    ap.add_argument("run", help="a run (<folder>/<label>), or a course's folder with --across")
    ap.add_argument("--across", action="store_true", help="every run of the folder side by side")
    ap.add_argument("--save", default=None, help="read the stations from this save instead")
    args = ap.parse_args(argv)
    if args.across:
        if not Path(args.run).is_dir():
            print(f"There is no course's folder at {args.run}.", file=sys.stderr)
            return 2
        text, _ = across(args.run)
        path = Path(args.run) / "struggles.md"
        path.write_text(text)
        print(f"Wrote {path}.", file=out)
        return 0
    prefix = Path(args.run)
    if prefix.suffix == ".json":
        prefix = prefix.with_suffix("")
    if not (prefix.parent / f"{prefix.name}.json").exists() and not any(
        (prefix.parent / f"{prefix.name}{x}").exists() for x in (".jsonl", ".jsonl.gz")
    ):
        print(
            f"There is no run at {args.run}: a run is a regatta's <folder>/<label>, beside "
            "its <label>.json and <label>.jsonl.gz.",
            file=sys.stderr,
        )
        return 2
    if args.save is not None and not Path(args.save).exists():
        print(f"There is no save at {args.save}.", file=sys.stderr)
        return 2
    rep = report(load_run(args.run, save=args.save))
    md = prefix.with_name(prefix.name + ".struggles.md")
    md.write_text(markdown(rep))
    prefix.with_name(prefix.name + ".struggles.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(f"Wrote {md} and its .json beside it.", file=out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
