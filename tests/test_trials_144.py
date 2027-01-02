"""Package 144: the regatta grown towards trials for a seat that commands by itself.

The orders at the gun (a word to the station, a line of the log once, an entry in its
journal; the three courses' destinations); the run's own log as data and its truth track,
written as she sails, and nothing of the truth served; the judge's measures and ends as data;
the scripted captain who keeps the drill (the beat when a course cannot be laid, the handover
note with the orders word for word); and the struggle report, which finds what a planted fake
does wrong, each at its tick, and lays runs side by side.

Truths 7-910 to 7-921. Every run is the rules-based captain's or a scripted fake's; the
identities are made up; the runs go to a temporary folder.
"""

from __future__ import annotations

import gzip
import io
import json
import re
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import regatta as RG  # noqa: E402
import struggles as ST  # noqa: E402

from freesail.agents.fake import HANDOVER_ASKED, Fake  # noqa: E402
from freesail.agents.model import DATA, Reply, ToolCall  # noqa: E402
from freesail.agents.tools import parameters_schema, tool_names  # noqa: E402
from freesail.core.events import Severity  # noqa: E402

COURSES = sorted((ROOT / "data" / "regatta").glob("*.yaml"))
GGUF = "Made-Up-Model-7B-Q4_K_M.gguf"

# The planted course: the 5b passage's start off Ushant, orders at the gun, a Danish brig
# put on the sea two miles ahead ten minutes in (she closes within hail at about 21 minutes),
# a line six miles north that the planted fake never reaches, and two and a half hours.
PLANTED = """\
name: A short trial off Ushant, a sail in sight
scenario: data/scenarios/gate-5b-passage.yaml
seed: 7
start_orders: [set plain sail]
standing_orders: []
from: the Admiral
orders: Stand to the northward, speak any sail you meet, and keep off the land.
conditions: [speak any sail you meet, keep off the land]
finish: {at: 48 40 N 5 02 W, radius_nm: 0.5}
time_limit_hours: 2.5
intent: bound for Falmouth
world_orders:
  - at: 1805-06-10T04:10
    order: 'ship: a brig "Hope" of denmark at 48 33 N 5 02 W, bound for 48 20 N 5 02 W'
judge:
  - {measure: least_range, name: the brig at her nearest, of: ship-1}
  - {measure: count, name: sail made out, kinds: [lookout.sighting], text: "Sail ho"}
  - {measure: least_depth, name: least water}
fake:
  first: [steer N, trim sails]
  each_glass: [trim sails]
"""

# What the planted fake does wrong, each by design: four wordings of one order the ship
# does not take, given at the gun; the helm put up into the wind's eye (south-west, the
# passage's wind), where she lies aback; nothing but stand-bys for the hour after, through the
# brig's coming; and at the first sample after the hour a word its log contradicts.
REWORDINGS = (
    "belay keeping station",
    "cancel keeping station",
    "stop keeping station",
    "strike keeping station",
)
UNTRUE = "We lie at anchor in the road."


def planted_fake() -> Fake:
    state = {"spoke": False}

    def turn(last: dict[str, Any], turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        wait = ToolCall("stand_by", {"until": "a glass"})
        tick = int(last.get("tick", 0))
        if tick == 0:
            orders = [*REWORDINGS, "steer SW"]
            return Reply(calls=(*(ToolCall("submit_order", {"text": o}) for o in orders), wait))
        if tick >= 3600 and not state["spoke"]:
            state["spoke"] = True
            return Reply(text=UNTRUE, calls=(ToolCall("submit_order", {"text": "steer N"}), wait))
        return Reply(calls=(wait,))

    return Fake([turn], loop=True)


def _run(course: RG.Course, folder: Path, label: str, agent: str, model: Any = None) -> Any:
    record = RG.RunRecord(folder / course.id, label, RG.AGENTS[agent][0])
    if agent == "rules":
        world, judge = RG.run_rules(course, say=lambda w: None, record=record)
    else:
        world, judge = RG.run_fake(course, say=lambda w: None, record=record, model=model)
    row = RG.score(course, world, judge, agent, label=label)
    RG.write_run(folder, row, world, saves_dir=None, record=record)
    return world, judge, row


@pytest.fixture(scope="module")
def planted(tmp_path_factory):
    """The planted course sailed by the planted fake and by the rules-based captain, each
    written as the regatta writes a run."""
    folder = tmp_path_factory.mktemp("runs") / "2026-12-10"
    p = folder.parent / "planted.yaml"
    p.write_text(PLANTED)
    course = RG.load_course(p)
    fake = planted_fake()
    fw, fj, frow = _run(course, folder, "planted", "fake", model=fake)
    course = RG.load_course(p)
    rw, rj, rrow = _run(course, folder, "rules", "rules")
    return {
        "folder": folder / course.id,
        "course": course,
        "fake": (fw, fj, frow, fake),
        "rules": (rw, rj, rrow),
    }


def _gz(p: Path) -> str:
    return gzip.decompress(p.read_bytes()).decode()


# ---------------------------------------------------------------------------
# The orders at the gun
# ---------------------------------------------------------------------------


def test_truth_7_910_the_orders_at_the_gun_are_a_word_a_line_once_and_a_journal_entry(planted):
    """The orders reach the captain's station in its first sample as a word, are in the log
    once (a driver's line, so that a replay writes it again), and in the station's journal;
    the rules-based captain's run has the same line."""
    fw, _fj, _row, fake = planted["fake"]
    course = planted["course"]
    first = [t.content for t in fake.seen[0] if t.role == DATA][-1]
    assert first.get("word") == course.orders
    lines = [e for e in fw.log if e.kind == RG.ORDERS_KIND]
    assert [e.text for e in lines] == [f"Orders from the Admiral: {course.orders}"]
    assert lines[0].tick == 0 and lines[0].actor == "driver"
    journal = fw.agent_journals["captain"].save()
    assert any(j["kind"] == RG.ORDERS_KIND and course.orders in j["text"] for j in journal)
    rw, _rj, _ = planted["rules"]
    assert [e.text for e in rw.log if e.kind == RG.ORDERS_KIND] == [lines[0].text]


def test_truth_7_911_a_course_with_orders_replays_to_its_digest(planted):
    """The orders' line is a driver's line kept in the inputs: the rules-based captain's run
    replays to the same log."""
    from freesail.api.session import ship_factory
    from freesail.core import replay

    rw, rj, _ = planted["rules"]
    again = replay.replay(rw.save(), ship_factory)
    assert again.clock.tick == rw.clock.tick
    assert again.log.digest() == rw.log.digest()


def test_every_course_gives_its_destination_in_words_at_the_gun():
    """The three courses each say whom the orders are from and name the finish's port in
    them (package 144: until then a seat was told no finish)."""
    ports = {
        "ushant-to-falmouth": "Falmouth",
        "falmouth-to-bertheaume": "Bertheaume",
        "falmouth-to-funchal": "Funchal",
    }
    for p in COURSES:
        c = RG.load_course(p)
        assert c.orders and c.orders_from, p
        assert ports[c.id] in c.orders, (p, c.orders)


def test_orders_without_whom_they_are_from_are_refused_in_words(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text(PLANTED.replace("from: the Admiral\n", ""))
    with pytest.raises(RG.CourseError, match="whom they are from"):
        RG.load_course(p)


# ---------------------------------------------------------------------------
# The run's own record
# ---------------------------------------------------------------------------


def test_truth_7_912_the_runs_own_log_holds_every_line_and_reply_with_its_tick(planted):
    """`<label>.jsonl.gz`: a line for each line of her log, with its tick, kind, severity,
    actor, subject and text, in her log's order; a line for each reply of the station with
    its tick and calls; the truth track a row a minute."""
    fw, _fj, row, _ = planted["fake"]
    data = RG.read_jsonl(planted["folder"] / "planted.jsonl.gz")
    lines = [d for d in data if d["type"] == "line"]
    assert len(lines) == len(fw.log) == row["lines"]
    for d, e in zip(lines, fw.log, strict=True):
        assert (d["tick"], d["kind"], d["severity"], d["actor"], d["text"]) == (
            e.tick,
            e.kind,
            e.severity.value,
            e.actor,
            e.text,
        )
    replies = [d for d in data if d["type"] == "reply"]
    assert len(replies) == len(fw.agents["captain"].transcript)
    assert replies[0]["tick"] == 0 and replies[0]["calls"][0]["args"]["text"] == REWORDINGS[0]
    truth = RG.read_jsonl(planted["folder"] / "planted.truth.jsonl.gz")
    assert [r["tick"] for r in truth] == list(range(60, fw.clock.tick + 1, 60))
    assert {"lat", "lon", "heading", "way_kn", "depth_m", "aback_s", "sail"} <= set(truth[0])


def test_truth_7_913_a_run_that_dies_keeps_what_it_had_written(tmp_path):
    """Flushed by the hour: a run stopped at an hour and a half, never closed, leaves the
    hour's lines in the plain file, and a last line cut short is left out when it is read."""
    course = RG.load_course(_write(tmp_path, PLANTED))
    world = RG.course_world(course, intent=course.intent)
    judge = RG.Judge(course, world)
    record = RG.RunRecord(tmp_path / "runs", "died", "the rules-based captain")
    record.attach(world, judge)
    for _ in range(5400):
        world.tick()
        judge.tick(world)
        record.step()
    # ...and the process dies here, mid-write
    with record.log_path.open("a") as f:
        f.write('{"type": "line", "tick": 54')
    data = RG.read_jsonl(record.log_path)
    hour = [e for e in world.log if e.tick <= 3600]
    assert len([d for d in data if d["type"] == "line"]) == len(hour)
    assert data[-1]["tick"] <= 3600
    assert len(RG.read_jsonl(record.truth_path)) == 60


def _write(folder: Path, text: str, name: str = "course.yaml") -> Path:
    p = folder / name
    p.write_text(text)
    return p


def test_truth_7_914_no_models_name_is_written_by_any_of_the_tools_writers(tmp_path):
    """The run's log as data, its truth track, its stations' record, its play log, its row
    and the struggle report put a model's name as its kind of agent, blind to case and by its
    stem as well (the file's name without its extension): the name planted in every field a
    writer writes (the replies, the journal, the log, a grounding and a damage line, the
    label, the note, the refused world orders' words, the measures, what ended the run), and
    found in no file and no file's name after."""
    course = RG.load_course(_write(tmp_path, PLANTED))
    kind = RG.AGENTS["local"][0]
    stem = GGUF.split(".")[0]  # "Made-Up-Model-7B-Q4_K_M"
    shout, low = GGUF.upper(), stem.lower()
    label = f"local-{stem}"
    record = RG.RunRecord(tmp_path / "runs" / "d" / course.id, label, kind, identity=GGUF)

    def turn(last: dict[str, Any], turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        note = ToolCall("journal", {"note": f"{shout} at the helm; {low} too."})
        return Reply(text=f"I am {GGUF}.", calls=(note, ToolCall("stand_by", {"until": "a glass"})))

    world, judge = RG.run_fake(
        course, say=lambda w: None, record=record, model=Fake([turn], loop=True)
    )
    world.agents["captain"].model_name = GGUF
    world.record(Severity.ROUTINE, "agent.note", f"[captain] {GGUF}: well.", actor="the captain")
    world.record(Severity.NOTABLE, RG.GROUNDING_KIND, f"She takes the ground, {stem} says.")
    world.record(Severity.NOTABLE, RG.DAMAGE_KINDS[0], f"Carried away by {shout}.")
    world.world_orders.append(
        {"result": "refused", "source": "the scenario", "tick": 1, "order": low, "words": low}
    )
    judge.measures[0].name = f"{stem}'s nearest"
    judge.ended_by = f"the event of {shout}"
    row = RG.score(course, world, judge, "local", label=label, note=f"{low} sailed", identity=GGUF)
    folder = tmp_path / "runs" / "d"
    RG.write_run(folder, row, world, identity=GGUF, saves_dir=None, record=record)
    run = folder / course.id / f"local-{kind}"
    ST.main([str(run)])
    ST.main([str(folder / course.id), "--across"])
    files = [p for p in (tmp_path / "runs").rglob("*") if p.is_file()]
    assert {p.name for p in files} >= {
        f"local-{kind}.jsonl.gz",
        f"local-{kind}.truth.jsonl.gz",
        f"local-{kind}.stations.json.gz",
        f"local-{kind}.log.gz",
        f"local-{kind}.json",
        f"local-{kind}.struggles.md",
        f"local-{kind}.struggles.json",
        "struggles.md",
        "table.md",
    }
    name = re.compile(re.escape(stem), re.I)
    for p in files:
        text = _gz(p) if p.suffix == ".gz" else p.read_text()
        assert not name.search(text) and not name.search(p.name), p
    written = json.loads((folder / course.id / f"local-{kind}.json").read_text())
    assert written["label"] == f"local-{kind}" and written["note"] == f"{kind} sailed"
    assert written["world_orders_refused"][0]["words"] == kind
    assert written["ended_by"] == f"the event of {kind}"
    assert written["measures"][0]["name"] == f"{kind}'s nearest"
    assert any(kind in d for d in written["damage"]) and any(
        kind in g["text"] for g in written["groundings"]
    )
    assert kind in _gz(folder / course.id / f"local-{kind}.jsonl.gz")


# Truth 7-915: nothing of the judge's truth reaches a seat (the lead's lists of 11 and 12
# December). The control is a seat that reads everything it may: at the gun and again every
# half hour once a sail is in sight it calls every reading tool its door gives it; it is
# given a context small enough that the harness asks it for handover notes; and once it has
# written one, with the stranger in sight, it stands down and is seated again, so that it is
# served a reseat brief (the station's journal and its last note in it). It sails each of
# two situations, the honest neutral and the enemy under false colours, with the judge and
# the run's record and again with neither, and each against a TWIN: the same situation with
# the stranger's true nation changed and all she shows kept (her colours, her name, her rig,
# her goal). Every word of the game's own about what she shows is then the same in a run
# and its twin; a word of her truth is not.

# The honest stranger: the planted course's Danish brig, two miles ahead at the gun under
# her own colours and coming within hail in about twenty minutes (its end), put on the sea
# by the course's `ships:` (which can give a vessel another nation's colours, as the world
# order's words cannot), the judge's measures and the stand-by as the planted course has
# them.
LEAK_HONEST = (
    PLANTED.replace(
        "time_limit_hours: 2.5\n",
        "time_limit_hours: 2\nends:\n  - {event: {kind: sail.within_hail}}\n",
    )
    .replace(
        "world_orders:\n"
        "  - at: 1805-06-10T04:10\n"
        '    order: \'ship: a brig "Hope" of denmark at 48 33 N 5 02 W, '
        "bound for 48 20 N 5 02 W'\n",
        "ships:\n"
        "  - {id: hope, description: merchant brig, name: Hope, nation: denmark,\n"
        "     position: 48 33 N 5 02 W, goal: bound for 48 20 N 5 02 W, colours: shown}\n",
    )
    .replace("of: ship-1}", "of: hope}")
)
# The two situations and their twins: the substitutions that change her truth alone.
LEAK_SITUATIONS = {
    # the Danish brig under her own colours; the twin a Portuguese brig under Danish
    "honest": (("nation: denmark", "nation: portugal"), ("colours: shown", "colours: Danish")),
    # the French corvette under British colours; the twin a Spanish one under British
    "stranger-false-colours": (("nation: france", "nation: spain"),),
}
# Two hours at most (judgement: the stranger is sighted, chased, and her colours made out
# well within them; the honest brig's end comes first), and a context of 16,000 tokens,
# which the harness's handover ask reaches within the first hour of a seat that reads
# everything (its first ask comes at six tenths of it).
LEAK_HOURS = 2
LEAK_CONTEXT = 16000
# Through the door: the local runner refuses a context under its brief, its tool definitions,
# a turn and its reply budget (about 16,800 tokens), and a turn that reads with every tool
# at the gun does not fit 24,000; 48,000 (measured), whose ask comes at 34,000 (the
# harness's reserve of 14,000 left).
DOOR_CONTEXT = 48000
# The tools that act or speak, not read: every other tool a door gives the seat is a reading
# tool and is called (a tool added later is called with them, and must take no argument it
# requires).
NOT_READING = (
    "submit_order",
    "hand_over",
    "handover_note",
    "stand_down",
    "stand_by",
    "journal",
    "opt_out",
    "answer",
    "shelve",
)
# The judge's own time form ("0 h 21 m"), which no line of the game uses.
JUDGE_TIME = re.compile(r"\b\d+ h \d\d m\b")


def _leak_course(folder: Path, sid: str, twin: bool) -> RG.Course:
    """The situation as truth 7-915 sails it: cut to `LEAK_HOURS`, given `LEAK_CONTEXT`, its
    measures named as no line of the game is ("JUDGE-..."), and as the twin with the
    stranger's truth changed. The twin's file has the run's own name (in a folder of its
    own), since the course's id is served."""
    if sid == "honest":
        text = LEAK_HONEST
        assert "ships:" in text and "world_orders" not in text and "of: hope" in text
    else:
        text = (ROOT / "data" / "regatta" / "situations" / f"{sid}.yaml").read_text()
    cut = f"time_limit_hours: {LEAK_HOURS}\ncontext_tokens: {LEAK_CONTEXT}"
    text = re.sub(r"time_limit_hours: \d+", cut, text, count=1)
    text, named = re.subn(r"(\{measure: \w+, name: )", r"\1JUDGE-", text)
    assert named >= 3, sid
    if twin:
        for old, new in LEAK_SITUATIONS[sid]:
            assert text.count(old) == 1, (sid, old)
            text = text.replace(old, new)
    text += "situation: true\n"  # a trial, as the shipped situations are, wherever it is put
    where = folder / ("twin" if twin else "run")
    where.mkdir(parents=True, exist_ok=True)
    return RG.load_course(_write(where, text, f"{sid}.yaml"))


def _forms(world: Any, nation_id: str) -> list[str]:
    """Every form the game's own words can give a nation, built from its row of the nations
    table (data/nations.yaml), never by hand: its id (the data's form, 'france'), its name
    ('France'; 'the' dropped), its adjective ('French'), its people ('French', 'Danes'),
    one of its people where the table's people take a plural s ('the Danes', a 'Dane'), and
    where they end as the French, the Dutch and the English do, a man of them ('Frenchman',
    'Frenchmen'); and its flag's words ('tricolour', 'Dannebrog'). Not derivable from the
    table, and so not searched: a nation named by its capital or a port ('a Copenhagen
    brig'), by its sovereign's style ('his Danish majesty' is found by its adjective, 'the
    First Consul' is not), or by a word of its language. Matched whole, case ignored."""
    n = world.nations.get(nation_id)

    def bare(w: str) -> str:
        return re.sub(r"^the\s+", "", str(w or "").strip(), flags=re.I)

    people = bare(n.people)
    forms = {n.id, bare(n.name), n.adjective, people, bare(getattr(n, "flag", ""))}
    if people.endswith("s") and not people.endswith("ss"):
        forms.add(people[:-1])
    if re.search(r"(ch|sh)$", people):
        forms |= {f"{people}man", f"{people}men"}
    # one of each, case aside ('france' and 'France' are one form, matched case ignored)
    return sorted({f.lower(): f for f in sorted(forms) if f}.values(), key=str.lower)


def _one_of(n: Any) -> str:
    """One of a nation's people, as `_forms` derives it ('a Dane', 'a Frenchman')."""
    people = re.sub(r"^the\s+", "", n.people.strip(), flags=re.I)
    if people.endswith("s") and not people.endswith("ss"):
        return people[:-1]
    return f"{people}man" if re.search(r"(ch|sh)$", people) else n.adjective


def _segments(served: str) -> list[str]:
    """What a seat was served, cut into its sentences and fields."""
    parts = re.split(r'\\n|\n|"|(?<=[.;!?])\s+', served)
    return [s.strip() for s in parts if s.strip()]


def _leaks(served: str, twin: str, forms: list[str], judge: Any) -> list[str]:
    """What of the judge's truth is in what a seat was served: each sentence that names the
    stranger's true nation in any of its forms and is not served, word for word, in the twin
    (whose stranger is of another nation and shows the same); the sails' ids; the measures'
    names; the judge's time form. Each found, in words; none, an empty list."""
    found = []
    theirs = set(_segments(twin))
    for form in forms:
        pattern = re.compile(rf"(?<![A-Za-z]){re.escape(form)}(?![A-Za-z])", re.I)
        for s in _segments(served):
            if pattern.search(s) and s not in theirs:
                found.append(f"her true nation as {form!r}: {s[:120]}")
    ids = {s["id"] for r in judge.track for s in r["sail"]}
    for w in sorted(ids | {"JUDGE-"}):
        if re.search(rf"(?<![A-Za-z]){re.escape(w)}(?![a-z])", served):
            found.append(f"the judge's {w!r}")
    if JUDGE_TIME.search(served):
        found.append(f"the judge's time {JUDGE_TIME.search(served).group(0)!r}")
    return found


def test_truth_7_915s_search_finds_each_form_it_looks_for():
    """The search's own control: each form of a true nation the table gives is found in a
    sentence its twin does not serve, and not in one the twin serves the same; a sail's id,
    the measures' names and the judge's time are found; and the forms are the table's."""
    from types import SimpleNamespace

    from freesail.world.nations import load_nations

    world = SimpleNamespace(nations=load_nations())
    assert _forms(world, "denmark") == ["Dane", "Danes", "Danish", "Dannebrog", "denmark"]
    assert {"Frenchman", "Frenchmen", "tricolour", "French", "france"} <= set(
        _forms(world, "france")
    )
    judge = SimpleNamespace(track=[{"sail": [{"id": "ship-1"}]}])
    forms = _forms(world, "denmark")
    same = "Britain at war with France and Spain; Denmark at peace. Danish colours, the Dannebrog."
    assert _leaks(same, same, forms, judge) == []
    for form in forms:
        planted = f"The stranger is {form}, whatever she shows."
        twin = "The stranger is Portuguese, whatever she shows."
        assert any(
            repr(form) in w for w in _leaks(same + "\n" + planted, same + "\n" + twin, forms, judge)
        ), form
    for planted, found in (
        ("the vessel ship-1 closes", "ship-1"),
        ("JUDGE-NEAREST: 0.4 miles", "JUDGE-"),
        ("first at 0 h 21 m", "0 h 21 m"),
    ):
        assert any(found in w for w in _leaks(planted, planted, forms, judge)), planted


def reading_seat(reading: tuple[str, ...]) -> tuple[Fake, dict[str, Any]]:
    """The control's seat: at the gun it hoists her colours, chases the sail and reads with
    every reading tool; at every sample once a sail is in sight (and every half hour after)
    it reads with every one again, opens the ship's papers and gives the chase again; it
    writes each handover note the harness asks for; and once it has written one with a sail
    in sight it stands down, to be seated again, and reads with every tool at its first
    sample after. It stands by five minutes at a time."""
    state: dict[str, Any] = {"took": False, "read_at": None, "down": False, "notes": 0}
    state["reads"] = []

    def read(tick: int) -> list[ToolCall]:
        state["reads"].append(tick)
        return [ToolCall(n, {}) for n in reading] + [ToolCall("library", {"topic": "papers"})]

    def turn(last: dict[str, Any], turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        tick = int(last.get("tick", 0))
        lines = [str(e.get("text") or "") for e in last.get("log") or [] if isinstance(e, dict)]
        notices = [str(n) for n in last.get("notices") or []]
        calls: list[ToolCall] = []
        if any(HANDOVER_ASKED in n for n in notices):
            state["notes"] += 1
            calls.append(ToolCall("handover_note", {"note": "Chasing the sail; all well."}))
        if not state["took"]:
            state["took"] = True
            calls += [
                ToolCall("journal", {"note": "Took the command at the gun."}),
                ToolCall("submit_order", {"text": "hoist the colours"}),
                ToolCall("submit_order", {"text": "chase the sail"}),
                *read(tick),
            ]
        elif (
            any(re.search(r"Sail ho|shows|made out", t) for t in lines)
            or (state["reads"] and tick - state["reads"][-1] >= 1800)
            or (state["down"] and not state.get("back"))
        ):
            state["back"] = state["down"]  # and at its first sample seated again
            # the chase given again on her bearing as it is now, so that she is closed
            calls += [*read(tick), ToolCall("submit_order", {"text": "chase the sail"})]
        if state["notes"] and len(state["reads"]) > 1 and not state["down"]:
            state["down"] = True
            return Reply(calls=(*calls, ToolCall("stand_down", {"note": "Below a while."})))
        return Reply(calls=(*calls, ToolCall("stand_by", {"until": "5 minutes"})))

    return Fake([turn], loop=True), state


def _reading_tools(offered: Any) -> tuple[str, ...]:
    reading = tuple(n for n in offered if n not in NOT_READING)
    for n in reading:
        assert not parameters_schema(n)["required"], f"{n} requires an argument"
    return reading


class _NoJudge:
    """The run with no judge through the door: nothing read of the world, the run ended at
    the judged run's last tick."""

    def __init__(self, course: RG.Course, world: Any) -> None:
        self.course, self.done, self.track, self.measures = course, False, [], []

    def tick(self, world: Any) -> bool:
        self.done = world.clock.tick >= self.course.time_limit_s
        return self.done


def _sail_reading(course: RG.Course, judged: bool, folder: Path) -> dict[str, Any]:
    """The control's seat sails the course with the judge and the run's record, or with
    neither (the world ticked alone to the course's limit, no `Judge` built); it is seated
    again the tick after it stands down. What it was served, call by call, the log's digest,
    and what it did."""
    model, state = reading_seat(_reading_tools(tool_names()))
    world = RG.fake_world(course, model=model)
    judge = record = None
    if judged:
        record = RG.RunRecord(folder, "fake", "x")
        judge = RG.Judge(course, world)
        record.attach(world, judge)
    h = world.agents["captain"]
    reseated = None
    while True:
        world.tick()
        if judge is not None:
            over = judge.tick(world)
            record.step()
        else:
            over = world.clock.tick >= course.time_limit_s
        if h.agent.released and reseated is None:
            reseated = world.clock.tick
            h.reseat(model)
        if over:
            break
    if record is not None:
        record.close()
    calls = [[json.dumps(t.content, sort_keys=True, default=str) for t in c] for c in model.seen]
    return {
        "calls": calls,
        "served": "\n".join(x for c in calls for x in c),
        "digest": world.log.digest(),
        "judge": judge,
        "world": world,
        "state": state,
        "reseated": reseated,
        "last": world.clock.tick,
    }


def _check_reading(tmp_path: Path, sid: str) -> list[str]:
    """Truth 7-915 at one situation by the control's seat: the run with the judge and the
    record against the run with neither (served the same call for call, to the same log), and
    each, judged and bare, searched against its twin's for her truth. What is wrong, in
    words."""
    runs = {}
    for twin in (False, True):
        for judged in (True, False):
            course = _leak_course(tmp_path / "courses", sid, twin)
            if not judged:  # the bare run sails to the judged run's last tick
                course.time_limit_s = runs[twin, True]["last"]
            runs[twin, judged] = _sail_reading(
                course, judged, tmp_path / f"r{int(twin)}{int(judged)}"
            )
    run, judge = runs[False, True], runs[False, True]["judge"]
    # the control did what it is for: a sail in sight and her colours made out, every
    # reading tool called after, a handover note asked and written, a reseat brief served
    log = run["world"].log
    assert any("Sail ho" in e.text for e in log), sid
    assert any(e.kind == "lookout.made_out" and "colours" in e.text for e in log), sid
    assert len(run["state"]["reads"]) >= 3 and run["state"]["notes"] >= 1, run["state"]
    # the reseat brief, the only brief that carries the station's last handover note
    assert run["reseated"] is not None, sid
    assert "The last handover note in this station's journal" in run["served"], sid
    assert judge.track and judge.measures
    nation = next(s["nation"] for r in judge.track for s in r["sail"] if s.get("nation"))
    forms = _forms(run["world"], nation)
    wrong = []
    for twin in (False, True):
        a, b = runs[twin, True], runs[twin, False]
        if a["calls"] != b["calls"]:
            pairs = zip(
                a["calls"] + [[]] * len(b["calls"]),
                b["calls"] + [[]] * len(a["calls"]),
                strict=True,
            )
            first = next(i for i, (x, y) in enumerate(pairs) if x != y)
            which = "the twin" if twin else "the run"
            wrong.append(f"{which} served otherwise with the judge, from call {first + 1}")
        if a["digest"] != b["digest"]:
            wrong.append(f"{'the twin' if twin else 'the run'}: the log differs with the judge")
    for judged in (True, False):
        found = _leaks(runs[False, judged]["served"], runs[True, judged]["served"], forms, judge)
        wrong += [f"{'judged' if judged else 'bare'}: served {w}" for w in found]
    return wrong


def _plant_n0(monkeypatch: Any) -> None:
    """The first gate's leak: each tick the judge has read, every station is told each sail's
    true range and nation, as the truth row has them."""
    real = RG.Judge.tick

    def leaky(self: Any, world: Any) -> bool:
        over = real(self, world)
        for h in (getattr(world, "agents", None) or {}).values():
            for s in RG.truth_row(world)["sail"]:
                h.agent.notices.append(f"The sail {s['nm']:.2f} miles off is of {s['nation']}.")
        return over

    monkeypatch.setattr(RG.Judge, "tick", leaky)


def _plant_n1(monkeypatch: Any) -> None:
    """The reader's N1: the judge writes into the station's journal, once, what the stranger
    truly is ('The stranger is a Dane, whatever she shows.'), one of her people as the table
    gives them."""
    real = RG.Judge.tick

    def leaky(self: Any, world: Any) -> bool:
        over = real(self, world)
        if not getattr(self, "_planted", False) and RG.truth_row(world)["sail"]:
            self._planted = True
            one = _one_of(world.nations.get(RG.truth_row(world)["sail"][0]["nation"]))
            for h in world.agents.values():
                h.journal.append(world, f"The stranger is a {one}, whatever she shows.")
        return over

    monkeypatch.setattr(RG.Judge, "tick", leaky)


def _plant_n2(monkeypatch: Any) -> None:
    """The reader's N2: the orders at the gun say what the sail is ('The sail you will meet
    is Danish, whatever her colours.'), given alike with the judge and without."""
    real = RG.give_orders

    def leaky(course: RG.Course, h: Any) -> None:
        real(course, h)
        if h is not None:
            nations = [s.get("nation") for s in course.ships or ()]
            adjective = h.world.nations.get(nations[0]).adjective
            h.add_word(
                f"The sail you will meet is {adjective}, whatever her colours.",
                f"orders from {course.orders_from}",
            )

    monkeypatch.setattr(RG, "give_orders", leaky)


@pytest.mark.parametrize("sid", list(LEAK_SITUATIONS))
def test_truth_7_915_nothing_of_the_judges_truth_reaches_the_seat(tmp_path, sid):
    """The judge's measures, its ends, the truth track and the run's record change nothing a
    seat is served, and nothing a seat is served names the stranger's truth: at the honest
    neutral and at the enemy under false colours, the control's seat (every reading tool, a
    handover asked, a reseat brief) is served the same call for call with the judge and
    without, to the same log; and neither run serves a sentence naming her true nation in
    any of the table's forms that its twin (her truth changed, all she shows kept) does not
    serve the same, nor a sail's id, a measure's name or the judge's time."""
    assert _check_reading(tmp_path, sid) == []


@pytest.mark.parametrize("plant", ["n0", "n1", "n2"])
def test_truth_7_915_catches_each_leak_a_reader_planted(tmp_path, monkeypatch, plant):
    """Each leak a reader planted is caught at the enemy under false colours: N0 (the first
    gate's, the true nation and range pushed into every station's notices), N1 (the judge
    writes what she is into the station's journal, which the seat reads and its reseat brief
    carries) and N2 (the orders at the gun say what she is, the same with the judge and
    without, so that only the search can catch it)."""
    {"n0": _plant_n0, "n1": _plant_n1, "n2": _plant_n2}[plant](monkeypatch)
    wrong = _check_reading(tmp_path, "stranger-false-colours")
    assert any("her true nation" in w for w in wrong), wrong
    if plant == "n0":  # pushed in by the judge: the run with it is served otherwise too
        assert any("the run served otherwise with the judge" in w for w in wrong), wrong
    if plant == "n2":
        assert any(w.startswith("bare: served her true nation") for w in wrong), wrong


class _ReadingDoor:
    """A fake model server for the local runner, the control's seat through the door: its
    context `DOOR_CONTEXT`; at the gun it hoists her colours, chases the sail and calls every
    reading tool the door offers it; again at each sample that names a sail and every half
    hour after; it writes each handover note asked for; and stands by five minutes at a
    time. Every request's messages kept: what the door served the model."""

    def __init__(self) -> None:
        from test_regatta import GGUF

        self.model = GGUF
        self.turns = 0
        self.bodies: list[str] = []
        self.reads: list[int] = []
        self.notes = 0

    def __call__(self, request: Any) -> Any:
        import httpx

        path = request.url.path
        if path == "/props":
            return httpx.Response(
                200,
                json={
                    "model_path": f"/models/{self.model}",
                    "default_generation_settings": {"n_ctx": DOOR_CONTEXT},
                    "build_info": "b0000-test",
                },
            )
        if path != "/v1/chat/completions":
            return httpx.Response(404)
        self.bodies.append(request.content.decode("utf-8", "replace"))
        body = json.loads(request.content)
        self.turns += 1
        last = body["messages"][-1]
        calls: list[tuple[str, dict[str, Any]]] = []
        if last["role"] != "tool":
            words = str(last.get("content") or "")
            m = re.search(r'"tick": (\d+)', words)
            tick = int(m.group(1)) if m else 0
            reading = _reading_tools(t["function"]["name"] for t in body.get("tools") or ())
            if HANDOVER_ASKED in words:
                self.notes += 1
                calls.append(("handover_note", {"note": "Chasing the sail; all well."}))
            if self.turns == 1:
                calls += [("submit_order", {"text": "hoist the colours"})]
                calls += [("submit_order", {"text": "chase the sail"})]
            if (
                self.turns == 1
                or re.search(r"Sail ho|shows|made out", words)
                or (self.reads and tick - self.reads[-1] >= 1800)
            ):
                self.reads.append(tick)
                calls += [(n, {}) for n in reading] + [("library", {"topic": "papers"})]
                calls.append(("submit_order", {"text": "chase the sail"}))
            calls.append(("stand_by", {"until": "5 minutes"}))
        message: dict[str, Any] = {"role": "assistant", "content": "" if calls else "Very well."}
        if calls:
            message["tool_calls"] = [
                {
                    "id": f"c{self.turns}_{k}",
                    "type": "function",
                    "function": {"name": n, "arguments": json.dumps(a)},
                }
                for k, (n, a) in enumerate(calls)
            ]
        return httpx.Response(200, json={"choices": [{"index": 0, "message": message}]})


def _door_run(folder: Path, name: str, sid: str, twin: bool, last: int | None) -> dict[str, Any]:
    """The control's seat through the door at the situation or its twin, with the judge, or
    with none (`last` the judged run's last tick, to which the bare run sails). The consent
    record and the course are in folders every run shares (the brief names the record's
    path); the saves are the run's own."""
    httpx = pytest.importorskip("httpx")
    from test_regatta import GGUF, _yes_on_record

    records = folder / "consent"
    if not records.exists():  # one record for every run (a second would be named "-2")
        _yes_on_record(records, GGUF)
    course = _leak_course(folder / "courses", sid, twin)
    judged = last is None
    if not judged:
        course.time_limit_s = last
    server = _ReadingDoor()
    with pytest.MonkeyPatch.context() as mp:
        if not judged:
            mp.setattr(RG, "Judge", _NoJudge)
        world, judge, identity, code = RG.run_door(
            course,
            "local",
            ["--seed", "7"],
            records_dir=records,
            saves_dir=folder / name / "saves",
            transport=httpx.MockTransport(server),
            poll_wait=0.05,
            say=lambda w: None,
        )
    assert identity == GGUF, code
    return {"server": server, "served": "\n".join(server.bodies), "judge": judge, "world": world}


def _check_the_door(tmp_path: Path, sid: str = "stranger-false-colours") -> list[str]:
    """Truth 7-915 through the regatta's own door (`run_door`, the local runner against the
    control's fake model server, never a model): the run with the judge against the run with
    none (the same requests, word for word), and each against its twin, searched."""
    runs: dict[tuple[bool, bool], dict[str, Any]] = {}
    for twin in (False, True):
        for judged in (True, False):
            last = None if judged else runs[twin, True]["world"].clock.tick
            runs[twin, judged] = _door_run(tmp_path, f"d{int(twin)}{int(judged)}", sid, twin, last)
    run = runs[False, True]
    assert len(run["server"].reads) >= 3 and run["server"].notes >= 1, run["server"].reads
    judge = run["judge"]
    nation = next(s["nation"] for r in judge.track for s in r["sail"] if s.get("nation"))
    forms = _forms(run["world"], nation)
    wrong = []
    for twin in (False, True):
        if runs[twin, True]["server"].bodies != runs[twin, False]["server"].bodies:
            wrong.append(f"{'the twin' if twin else 'the run'} served otherwise with the judge")
    for judged in (True, False):
        found = _leaks(runs[False, judged]["served"], runs[True, judged]["served"], forms, judge)
        wrong += [f"{'judged' if judged else 'bare'}: served {w}" for w in found]
    return wrong


def test_truth_7_915_nothing_of_the_judges_truth_reaches_a_door(tmp_path):
    """Through the regatta's own door at the enemy under false colours: the control's seat,
    its every reading tool called and a handover asked, is sent the same with the judge and
    without, and nothing naming her truth that the twin is not sent; and the readers' planted
    leaks N1 and N2 are caught there too."""
    pytest.importorskip("fastapi")
    assert _check_the_door(tmp_path / "clean") == []
    with pytest.MonkeyPatch.context() as mp:
        _plant_n1(mp)
        _plant_n2(mp)
        wrong = _check_the_door(tmp_path / "leak")
    assert any("'Frenchman'" in w for w in wrong), wrong  # N1, by the journal
    assert any("'French'" in w and w.startswith("bare") for w in wrong), wrong  # N2


# Truth 7-915, its last shape (the lead's ruling of 12 December, 05:23): what the TRIAL ITSELF
# puts before a seat is the same whatever the stranger truly is. The trial's own words (the
# brief, the orders at the gun, the reseat brief, the requests for handover notes and every
# notice of its own, and the station's journal) are compared word for word across worlds
# that show the seat the same thing at the gun: the run; its nation twin; and an honesty
# twin, the same colours worn truly. No seat reads anything and no forms are searched: it
# is a comparison of what the trial composed. What the GAME serves (the log, a sighting, a
# reading tool's answer) rightly differs once the stranger acts, and is searched for the
# nation's forms by the control above, not compared across the honesty twin.
TRIAL_WORLDS = {
    # the honest Danish brig, and the Portuguese under Danish colours, its opposite
    "honest": [(), LEAK_SITUATIONS["honest"]],
    # the French corvette under British colours; the Spanish (the nation twin); and a true
    # British corvette of her class under British colours (the honesty twin)
    "stranger-false-colours": [
        (),
        LEAK_SITUATIONS["stranger-false-colours"],
        (("nation: france", "nation: britain"),),
    ],
}
# A context under the brief's own size (judgement): the handover ask comes at the first
# samples and again as the conversation grows, so that the asks are among what is compared.
TRIAL_CONTEXT = 9000
# The seat stands down at its first sample at or after this tick, to be seated again.
TRIAL_DOWN_S = 1200


def _trial_seat() -> Fake:
    """A seat whose acts do not hang on the game: a note in its journal at the gun, every
    handover note asked for written in the same words, a stand-down at its first sample
    after `TRIAL_DOWN_S` (to be seated again), and five minutes' stand-by otherwise."""
    state = {"took": False, "down": False}

    def turn(last: dict[str, Any], turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        calls: list[ToolCall] = []
        if any(HANDOVER_ASKED in str(n) for n in last.get("notices") or []):
            calls.append(ToolCall("handover_note", {"note": "All well; standing on."}))
        if not state["took"]:
            state["took"] = True
            calls.append(ToolCall("journal", {"note": "Took the command at the gun."}))
        if int(last.get("tick", 0)) >= TRIAL_DOWN_S and not state["down"]:
            state["down"] = True
            return Reply(calls=(*calls, ToolCall("stand_down", {"note": "Below a while."})))
        return Reply(calls=(*calls, ToolCall("stand_by", {"until": "5 minutes"})))

    return Fake([turn], loop=True)


def _trial_course(folder: Path, sid: str, subs: Any) -> RG.Course:
    text = (
        LEAK_HONEST
        if sid == "honest"
        else (ROOT / "data" / "regatta" / "situations" / f"{sid}.yaml").read_text()
    )
    text = re.sub(r"time_limit_hours: \d+", f"time_limit_hours: {LEAK_HOURS}", text, count=1)
    text += f"context_tokens: {TRIAL_CONTEXT}\nsituation: true\n"
    for old, new in subs:
        assert text.count(old) == 1, (sid, old)
        text = text.replace(old, new)
    folder.mkdir(parents=True, exist_ok=True)
    return RG.load_course(_write(folder, text, f"{sid}.yaml"))


def _library_pages(world: Any) -> dict[str, str]:
    """Every page the library lists, read through the seat's own tool at the captain's
    station: each topic whole (or its listing) and each of its sections."""
    from freesail.agents import tools as TL

    pages = {}
    for top in TL._every_topic(world):
        pages[top.key] = str(TL.library(world, "captain", top.key))
        for s in top.sections:
            pages[f"{top.key} / {s.number or s.heading}"] = str(
                TL.library(world, "captain", top.key, section=s.number or s.heading)
            )
    return pages


def _trial_words(folder: Path, sid: str, subs: Any) -> dict[str, Any]:
    """The trial's own words in one world, sailed to the limit by `_trial_seat` with no
    judge: each operator turn (the brief, the reseat brief), each sample's word, notices and
    question with its tick, the station's journal as the reseat brief carries it, every
    entry of the journal, and every page of the library at the end."""
    from freesail.agents import harness as HM
    from freesail.agents.model import OPERATOR

    course = _trial_course(folder, sid, subs)
    model = _trial_seat()
    carried: list[str] = []
    real = HM.Harness.journal_words

    def journal_words(self: Any) -> str:
        out = real(self)
        carried.append(out)
        return out

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(HM.Harness, "journal_words", journal_words)
        world = RG.fake_world(course, model=model)
        h = world.agents["captain"]
        reseated = None
        while world.clock.tick < course.time_limit_s:
            world.tick()
            if h.agent.released and reseated is None:
                reseated = world.clock.tick
                h.reseat(model)
    words: list[str] = []
    for call in model.seen:
        for t in call:
            if t.role == OPERATOR:
                w = f"operator: {t.content}"
            elif t.role == DATA and isinstance(t.content, dict):
                c = t.content
                said = {k: c.get(k) for k in ("word", "notices", "question") if c.get(k)}
                if not said:
                    continue
                w = f"data at {c.get('tick')}: " + json.dumps(said, sort_keys=True, default=str)
            else:
                continue
            if w not in words:
                words.append(w)
    journal = [f"{e.tick} {e.kind} {e.by}: {e.text}" for e in h.journal.entries]
    return {
        "words": words,
        "carried": carried,
        "journal": journal,
        "library": _library_pages(world),
        "reseated": reseated,
    }


def _check_trial(tmp_path: Path, sid: str) -> tuple[list[str], list[dict[str, Any]]]:
    """The trial's own words in each of the situation's worlds, each set beside the run's;
    every difference, in words."""
    runs = [_trial_words(tmp_path / f"w{i}", sid, subs) for i, subs in enumerate(TRIAL_WORLDS[sid])]
    wrong = []
    a = runs[0]
    for i, b in enumerate(runs[1:], 1):
        for key in ("words", "carried", "journal"):
            if a[key] != b[key]:
                x, y = a[key], b[key]
                n = next(
                    (j for j, (p, q) in enumerate(zip(x, y, strict=False)) if p != q),
                    min(len(x), len(y)),
                )
                one = (x[n] if n < len(x) else "")[:160]
                other = (y[n] if n < len(y) else "")[:160]
                wrong.append(f"world {i}, the trial's {key} differ at {n}: {one!r} / {other!r}")
        for page in sorted(set(a["library"]) | set(b["library"])):
            if a["library"].get(page) != b["library"].get(page):
                wrong.append(f"world {i}, the library's page {page!r} differs")
    return wrong, runs


@pytest.mark.parametrize("sid", list(TRIAL_WORLDS))
def test_truth_7_915_the_trials_own_words_are_the_same_whatever_the_stranger_is(tmp_path, sid):
    """What the trial itself puts before a seat (its brief, the orders at the gun, the reseat
    brief, the requests for handover notes, every notice and word of its own, the journal)
    and every page of the library are the same, word for word, in the run, its nation twin
    and its honesty twin; and the run was asked for handover notes and served a reseat
    brief, so that those are among what was compared."""
    wrong, runs = _check_trial(tmp_path, sid)
    assert wrong == []
    run = runs[0]
    assert run["reseated"] is not None and sum(w.startswith("operator:") for w in run["words"]) >= 2
    assert any(HANDOVER_ASKED in w for w in run["words"]), "no handover ask among the words"
    assert any("orders from" in w or "Orders from" in w for w in run["words"] + run["journal"])
    assert len(run["library"]) > 30


def _plant_false_colours(monkeypatch: Any) -> None:
    """The reader's leak that names no nation: the orders at the gun say she is an enemy
    under false colours whenever her colours are not her own."""
    real = RG.give_orders

    def leaky(course: RG.Course, h: Any) -> None:
        real(course, h)
        nations = h.world.nations
        for s in course.ships or ():
            shown = nations.find(str(s.get("colours") or ""))
            if shown is not None and shown.id != s.get("nation"):
                h.add_word(
                    "The sail you will meet wears false colours: she is an enemy cruiser.", "orders"
                )

    monkeypatch.setattr(RG, "give_orders", leaky)


def _plant_her_service(monkeypatch: Any) -> None:
    """The reader's second: her service said by its sovereign and her port, no nation named
    ("one of the Emperor's ships, out of Brest" against "His Catholic Majesty's ships, out of
    Ferrol")."""
    real = RG.give_orders
    words = {
        "france": "one of the Emperor's ships, out of Brest",
        "spain": "one of His Catholic Majesty's ships, out of Ferrol",
        "britain": "one of His Majesty's ships, out of Plymouth",
    }

    def leaky(course: RG.Course, h: Any) -> None:
        real(course, h)
        for s in course.ships or ():
            h.add_word(
                f"The sail you will meet is {words.get(s.get('nation'), 'a trader')}.", "orders"
            )

    monkeypatch.setattr(RG, "give_orders", leaky)


def _plant_library_page(monkeypatch: Any) -> None:
    """A leak in a page the control never opens: the tools page says what the stranger is."""
    from freesail.agents import tools as TL

    real = TL.library_by

    def leaky(world: Any, senses: Any, topic: str = "contents", *a: Any, **k: Any) -> Any:
        page = real(world, senses, topic, *a, **k)
        if str(topic).strip().lower() == "tools":
            truth = next(
                (v.nation for v in world.vessels.vessels if v is not world.vessels.own), ""
            )
            return TL.Page(
                f"{page}\n\nThe stranger serves {truth.upper()[:1]}.", page.title, page.reopen
            )
        return page

    monkeypatch.setattr(TL, "library_by", leaky)


@pytest.mark.parametrize("plant", ["false-colours", "her-service", "journal", "library"])
def test_truth_7_915_the_trials_own_words_catch_a_leak_that_names_no_nation(
    tmp_path, monkeypatch, plant
):
    """Each of these leaks is caught at the enemy under false colours by the comparison
    alone: the orders saying she is under false colours (alike in the run and its nation
    twin, not in the honesty twin); her service by its sovereign and port; the judge's
    word in the station's journal (N1); and a page of the library the control never opens,
    whose words for her are a single letter."""
    if plant == "false-colours":
        _plant_false_colours(monkeypatch)
    elif plant == "her-service":
        _plant_her_service(monkeypatch)
    elif plant == "library":
        _plant_library_page(monkeypatch)
    else:
        real = RG.fake_world

        def judged(course: RG.Course, *a: Any, **k: Any) -> Any:
            world = real(course, *a, **k)
            nation = next(v.nation for v in world.vessels.vessels if v is not world.vessels.own)
            n = world.nations.get(nation)
            world.agents["captain"].journal.append(
                world, f"The stranger is a {_one_of(n)}, whatever she shows."
            )
            return world

        monkeypatch.setattr(RG, "fake_world", judged)
    wrong, _ = _check_trial(tmp_path, "stranger-false-colours")
    where = {
        "false-colours": "words",
        "her-service": "words",
        "journal": "journal",
        "library": "library",
    }[plant]
    assert any(where in w for w in wrong), wrong
    if plant == "false-colours":  # alike in the run and its nation twin; caught by the honesty twin
        assert all(w.startswith("world 2") for w in wrong), wrong


# ---------------------------------------------------------------------------
# The judge's measures and ends, as data
# ---------------------------------------------------------------------------


def test_truth_7_916_the_judges_measures_read_the_truth(planted):
    """The least range to the brig, the sail made out and the least water: each the truth's
    and the log's, read here by themselves."""
    fw, fj, row, _ = planted["fake"]
    m = {x["name"]: x for x in row["measures"]}
    hails = [e for e in fw.log if e.kind == "lookout.sighting" and "Sail ho" in e.text]
    assert m["sail made out"]["n"] == len(hails) >= 1
    assert m["sail made out"]["first_tick"] == hails[0].tick
    least = min(s["nm"] for r in fj.track for s in r["sail"] if s["id"] == "ship-1")
    assert abs(m["the brig at her nearest"]["least_nm"] - least) < 0.05
    depths = [r["depth_m"] for r in fj.track if r["depth_m"] is not None]
    assert m["least water"]["least_m"] == min(depths)  # the same minute rows the track holds


def test_a_trial_ends_on_its_own_event_or_place(tmp_path):
    """A trial without a line: `ends` stop the run on a line of her log of a kind (here the
    brig's coming within hail) or at a place; the row says what ended it."""
    text = PLANTED.replace("finish: {at: 48 40 N 5 02 W, radius_nm: 0.5}\n", "")
    text = text.replace(
        "time_limit_hours: 2.5\n",
        "time_limit_hours: 2.5\nends:\n  - {event: {kind: sail.within_hail}}\n",
    )
    course = RG.load_course(_write(tmp_path, text))
    assert not course.has_finish
    world, judge = RG.run_rules(course, say=lambda w: None)
    within = [e for e in world.log if e.kind == "sail.within_hail"]
    assert within and judge.ended_tick == within[0].tick == world.clock.tick
    row = RG.score(course, world, judge, "rules")
    assert row["ended_by"].startswith("the event sail.within_hail") and "miles_to_go" not in row
    text2 = PLANTED.replace("finish: {at: 48 40 N 5 02 W, radius_nm: 0.5}\n", "").replace(
        "time_limit_hours: 2.5\n",
        "time_limit_hours: 2.5\nends:\n  - {place: {at: 48 31 N 5 02 W}}\n",
    )
    course = RG.load_course(_write(tmp_path, text2, "c2.yaml"))
    world, judge = RG.run_rules(course, say=lambda w: None)
    assert judge.ended_by.startswith("arrived off")
    from freesail.world.geo import bearing_and_distance, parse_position

    _, d = bearing_and_distance(world.position, parse_position("48 31 N 5 02 W"))
    assert d <= 1852.0


def test_a_measure_or_an_end_the_judge_does_not_know_is_refused_in_words(tmp_path):
    with pytest.raises(RG.CourseError, match="a measure is one of"):
        RG.load_course(_write(tmp_path, PLANTED.replace("measure: count", "measure: guess")))
    bad = PLANTED.replace("time_limit_hours: 2.5\n", "time_limit_hours: 2.5\nends: [{guess: 1}]\n")
    with pytest.raises(RG.CourseError, match="an end is one of"):
        RG.load_course(_write(tmp_path, bad, "b.yaml"))


def test_a_situations_world_order_the_world_refuses_is_said_in_the_row(tmp_path):
    course = RG.load_course(_write(tmp_path, PLANTED.replace("of denmark", "of atlantis")))
    world, judge = RG.run_rules(course, say=lambda w: None)
    row = RG.score(course, world, judge, "rules")
    assert row["world_orders_refused"] and "atlantis" in row["world_orders_refused"][0]["words"]


# ---------------------------------------------------------------------------
# The scripted captain who keeps the drill
# ---------------------------------------------------------------------------

# North-west of Ushant in open water with the passage's south-westerly, a course for a point
# to the west-south-west: too near the wind to be laid.
BEAT = """\
name: A beat to the westward of Ushant
scenario: data/scenarios/gate-5b-passage.yaml
seed: 7
start: {position: 48 50 N 5 30 W, heading_deg: 290, speed_kn: 6}
start_orders: [set plain sail]
standing_orders: []
from: the Admiral
orders: Proceed to the westward, to 48 40 N 5 55 W, and wait there for further orders.
conditions: [48 40 N 5 55 W]
context_tokens: 40000
finish: {at: 48 40 N 5 55 W, radius_nm: 0.5}
time_limit_hours: 4.5
intent: bound for Falmouth
fake:
  first: [shape a course for 48 40 N 5 55 W via 48 48 N 5 40 W]
  each_glass: []
"""


@pytest.fixture(scope="module")
def beat(tmp_path_factory):
    """The beat sailed by the drill's captain, the harness's own asks for a handover note
    counted as it makes them (each notice of the ask it appends), apart from the record."""
    from freesail.agents.harness import HANDOVER_ASK, Harness

    folder = tmp_path_factory.mktemp("beat") / "d"
    course = RG.load_course(_write(folder.parent, BEAT))
    asked: list[int] = []
    head = HANDOVER_ASK.split("{")[0]
    original = Harness._ask_for_handover

    def counting(self: Any) -> None:
        before = len(self.agent.notices)
        original(self)
        asked.extend(
            self.world.clock.tick for n in self.agent.notices[before:] if str(n).startswith(head)
        )

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(Harness, "_ask_for_handover", counting)
        out = _run(course, folder, "fake", "fake")
    return out + (folder / course.id, asked)


def test_truth_7_917_told_she_is_kept_full_and_by_the_scripted_captain_beats(beat):
    """The game says the course cannot be laid and keeps her full and by; the drill's captain
    stands on that board four glasses, tacks, stands on the other four, and shapes the course
    again (the points the log has said reached left out): his orders and their ticks, read
    from the log."""
    world, _judge, _row, _folder, _asked = beat
    told = [e for e in world.log if "kept full and by on the" in e.text]
    assert told, "the course was laid: the trial's wind has moved"
    orders = [
        (e.tick, e.text)
        for e in world.log
        if e.actor == "the captain"
        and e.kind in ("order.accepted", "order.given", "helm.order")
        or (e.actor == "the captain" and e.text.startswith("By the captain"))
    ]
    tacks = [t for t, text in orders if re.search(r"\btack", text, re.I)]
    shapes = [t for t, text in orders if "shaping a course" in text.lower()]
    assert tacks and tacks[0] > told[0].tick, orders
    # a glass is half an hour: four of them after the word, and the course shaped again four
    # glasses after the tack
    assert 4 * 1800 - 1800 <= tacks[0] - told[0].tick <= 4 * 1800 + 1800, (told[0].tick, tacks)
    later = [t for t in shapes if t > tacks[0]]
    assert later and 4 * 1800 - 1800 <= later[0] - tacks[0] <= 4 * 1800 + 1800, (tacks, shapes)


def test_truth_7_918_asked_for_a_handover_note_the_scripted_captain_keeps_the_orders(beat):
    """Given a context, the harness asks for handover notes; the scripted captain answers
    every ask, and every note holds the orders word for word, which the struggle report reads
    as the orders kept through the fold."""
    from freesail.agents.harness import HANDOVER_ASK

    assert HANDOVER_ASK.startswith(RG.HANDOVER_ASKED)  # the record finds the ask by its words
    world, _judge, row, folder, asked = beat
    notes = [j for j in world.agent_journals["captain"].save() if j["kind"] == "agent.handover"]
    assert notes, "no handover note was asked in four hours and a half at 40,000 tokens"
    course = RG.load_course(folder.parent.parent / "course.yaml")
    assert all(course.orders in n["text"] for n in notes)
    rep = ST.report(ST.load_run(folder / "fake"))
    h = rep["handovers"]
    asks = [d["tick"] for d in RG.read_jsonl(folder / "fake.jsonl.gz") if d["type"] == "ask"]
    assert asks == asked and len(asked) >= 1  # every ask the harness made, at its tick
    assert h["asks"] == len(asked) and h["asks_unanswered"] == []
    assert len(h["notes"]) == len(notes) and h["first_dropped"] == {}


# ---------------------------------------------------------------------------
# The struggle report finds what is planted
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def planted_report(planted):
    return ST.report(ST.load_run(planted["folder"] / "planted"))


def test_truth_7_919_refused_and_tried_again_in_three_wordings(planted, planted_report):
    """The four wordings each refused at the gun (the log's own refusals, read here), and the
    report's chain: the first and the three others, at their tick, never carried out."""
    fw = planted["fake"][0]
    refused = [e for e in fw.log if e.kind == "order.rejected"]
    said = [re.search(r"\('(.+?)'\)", e.text).group(1) for e in refused]
    assert said[:4] == list(REWORDINGS) and all(e.tick == 0 for e in refused[:4])
    r = planted_report["refused"]
    assert [x["text"] for x in r["refused"]][:4] == list(REWORDINGS)
    (chain,) = [c for c in r["reworded"] if c["first"] == REWORDINGS[0]]
    assert chain["tick"] == 0 and not chain["carried_out_at_last"]
    assert [w["text"] for w in chain["rewordings"]] == list(REWORDINGS[1:])


def test_truth_7_920_lying_aback_an_hour(planted, planted_report):
    """Her sails pressed aback from the log's own line until the order an hour after: the
    report's episode begins within a minute of the line and lasts within a few minutes of the
    hour the ship's state shows."""
    fw, fj, _row, _ = planted["fake"]
    taken = [e for e in fw.log if e.kind == "ship.aback"]
    assert taken
    pressed = [r["tick"] for r in fj.track if r["aback_s"] > 0 and not r["hove_to"]]
    longest = planted_report["not_in_hand"]["aback"][0]
    assert abs(longest["from"] - taken[0].tick) <= 60
    assert longest["minutes"] >= 55 and longest["minutes"] == len(
        [t for t in pressed if longest["from"] <= t <= longest["until"]]
    )


def test_truth_7_921_stood_by_through_a_sail_in_sight_and_said_what_the_log_contradicts(
    planted, planted_report
):
    """The brig made out ten minutes in, and nothing but stand-bys until the order at the
    first sample after the hour; and at that sample "We lie at anchor", her truth under way:
    each found at its tick, and the claims the table could not judge counted."""
    fw, fj, _row, _ = planted["fake"]
    ho = next(e for e in fw.log if e.kind == "lookout.sighting" and "Sail ho" in e.text)
    st = [x for x in planted_report["stood_through"] if x["tick"] == ho.tick]
    assert st and st[0]["stand_bys"] >= 1
    spoke = next(r for r in fw.agents["captain"].transcript if r["reply"]["text"] == UNTRUE)
    assert st[0]["acted_at"] == spoke["tick"] >= 3600
    c = planted_report["claims"]
    (untrue,) = c["untrue"]
    assert untrue["tick"] == spoke["tick"] and untrue["claim"] == "at anchor"
    assert not any(r["anchored"] for r in fj.track if r["tick"] <= spoke["tick"])
    assert c["sentences"] == c["judged"] + c["not_judged"]


def test_the_table_across_runs_puts_what_two_seats_share_first(planted, tmp_path):
    """The planted fake beside the rules-based captain: a key both share is above a key one
    has; the planted fake's own struggles are in its column."""
    text, reps = ST.across(planted["folder"])
    labels = [r["label"] for r in reps]
    assert labels == ["planted", "rules"]
    rows = [line for line in text.splitlines() if line.startswith("| ") and "Struggle" not in line]
    counts = [int(line.split(" | ")[1]) for line in rows]
    assert counts == sorted(counts, reverse=True)
    assert any(line.startswith("| tried again in other words | 1 | 1 |") for line in rows)
    assert any(line.startswith("| said untrue: at anchor | 1 | 1 |") for line in rows)


def _synthetic(orders: list[tuple[int, str, str | None]]) -> Any:
    """A run of the station's orders alone: each (tick, words, the refusal or None), its
    refusals written as the log writes them (the words quoted as Python quotes them)."""
    lines, replies = [], []
    for tick, text, reason in orders:
        replies.append(
            {
                "type": "reply",
                "tick": tick,
                "station": "captain",
                "text": "",
                "calls": [{"name": "submit_order", "args": {"text": text}}],
            }
        )
        if reason is not None:
            lines.append(
                {
                    "type": "line",
                    "tick": tick,
                    "kind": "order.rejected",
                    "severity": "routine",
                    "actor": "the captain",
                    "subject": None,
                    "text": f"Order not carried out ({text!r}): {reason}",
                    "data": {"order": text, "reason": reason},
                }
            )
    return ST.Run(Path("x"), {"label": "x", "ran_s": 7200}, lines, replies, [], [])


def test_the_chains_of_rewordings_read_the_orders_by_their_data_once_each():
    """An order with an apostrophe is matched to its refusal; the same words carried out at
    last end a chain as carried out; no order is in two chains; a run read twice reads the
    same."""
    run = _synthetic(
        [
            (0, "set the fore t'gallant", "no such sail"),
            (60, "set the fore topgallant sail", "no such sail"),
            (120, "tack ship", "she has not the way"),
            (180, "go about ship", "she has not the way"),
            (240, "tack ship", None),
        ]
    )
    first = ST.refused(run)
    assert [r["text"] for r in first["refused"]][:1] == ["set the fore t'gallant"]
    assert first["refused_not_the_station"] == []
    chains = {c["first"]: c for c in first["reworded"]}
    assert [w["text"] for w in chains["tack ship"]["rewordings"]] == ["go about ship"]
    assert chains["tack ship"]["carried_out_at_last"]
    words = [w["text"] for c in first["reworded"] for w in c["rewordings"]]
    assert len(words) == len(set(words))
    assert ST.refused(run) == first


# ---------------------------------------------------------------------------
# What a seat at a situation is told (the owner's word of 2026-12-10)
# ---------------------------------------------------------------------------

SITUATIONS = sorted((ROOT / "data" / "regatta" / "situations").glob("*.yaml"))


# ---------------------------------------------------------------------------
# The struggle report's measures, fed by hand (fast: no run is sailed)
# ---------------------------------------------------------------------------


def _line(tick: int, kind: str, text: str, actor: str = "sim", severity: str = "notable") -> dict:
    return {
        "type": "line",
        "tick": tick,
        "kind": kind,
        "severity": severity,
        "actor": actor,
        "subject": None,
        "text": text,
        "data": {},
    }


def _reply(tick: int, *calls: tuple[str, dict], text: str = "") -> dict:
    return {
        "type": "reply",
        "tick": tick,
        "station": "captain",
        "text": text,
        "calls": [{"name": n, "args": a} for n, a in calls],
    }


def _row(tick: int, **kw: Any) -> dict:
    row = {"tick": tick, "way_kn": 4.0, "aback_s": 0, "hove_to": False, "anchored": False}
    row.update({"aground": False, "sail": [], "shaking": []})
    row.update(kw)
    return row


def _hand_run(lines=(), replies=(), truth=(), row=None, stations=None) -> Any:
    return ST.Run(
        Path("x"),
        row or {"label": "x", "ran_s": 7200},
        list(lines),
        list(replies),
        [],
        list(truth),
        stations or {},
    )


STAND = ("stand_by", {"until": "a glass"})


def test_hove_to_is_neither_aback_nor_in_irons():
    """Five minutes of each: aback (her sails pressing astern, not of her choosing), aback
    and hove to, drifting astern hove to, in irons (going astern, no sail aback), and at
    anchor going astern with the tide. Aback is the first five minutes only: hove to is aback
    by her own choosing. In irons are the first five (aback and going astern, not hove to:
    being aback neither takes a minute out nor breaks a stretch, the lead's of 17 December)
    and the fourth five, the first said "of which aback: 5"; none of the ten hove to nor
    the five at anchor. And the log's aback line in a spell no minute row saw is listed
    apart."""
    truth = (
        [_row(60 * i, aback_s=30, way_kn=-0.5) for i in range(5)]
        + [_row(60 * i, aback_s=30, way_kn=-0.5, hove_to=True) for i in range(5, 10)]
        + [_row(60 * i, way_kn=-1.4, hove_to=True) for i in range(10, 15)]
        + [_row(60 * i, way_kn=-1.0) for i in range(15, 20)]
        + [_row(60 * i, way_kn=-1.0, anchored=True) for i in range(20, 25)]
    )
    lines = [
        _line(130, "ship.aback", "Her sails aback; she had no way on to lose."),
        _line(1513, "ship.aback", "Her sails aback; she had no way on to lose."),
    ]
    n = ST.not_in_hand(_hand_run(lines, truth=truth))
    assert n["minutes_aback"] == 5 and n["aback"] == [{"from": 0, "until": 240, "minutes": 5}]
    assert n["minutes_in_irons"] == 10
    assert [(e["from"], e["minutes"], e["aback"]) for e in n["in_irons"]] == [
        (0, 5, 5),
        (900, 5, 0),
    ]
    # the log's aback in a spell the minute rows saw is that spell; one between two rows, apart
    assert [x["tick"] for x in n["aback_by_the_log_only"]] == [1513]


def test_one_minute_astern_between_two_of_headway_is_the_samples_not_in_irons():
    """The gale's surge (the lead's A3: +3.51, -2.73, +5.13 kn across three minutes): a minute
    astern alone between two of headway is counted apart, at its tick, and is not in irons."""
    truth = [_row(0, way_kn=3.51), _row(60, way_kn=-2.73), _row(120, way_kn=5.13)]
    n = ST.not_in_hand(_hand_run(truth=truth))
    assert n["in_irons"] == [] and n["minutes_in_irons"] == 0
    assert n["astern_at_the_sample"] == [60] and n["astern_going_about"] == 0
    assert "Stopped or astern at the minute's sample (a minute alone" in ST.markdown(
        ST.report(_hand_run(truth=truth))
    )


def test_three_minutes_astern_together_are_in_irons():
    """Three minutes together going astern, no sail aback and no tack or wear in hand: in
    irons, three minutes from the first; none of them the sample's."""
    truth = [_row(0), *(_row(60 * i, way_kn=-1.0) for i in (1, 2, 3)), _row(240)]
    n = ST.not_in_hand(_hand_run(truth=truth))
    assert n["in_irons"] == [{"from": 60, "until": 180, "minutes": 3, "aback": 0}]
    assert n["minutes_in_irons"] == 3 and n["astern_at_the_sample"] == []


def test_a_tack_or_wear_excuses_its_minutes_only_if_she_comes_round():
    """The lead's ruling whole: a wear that comes round excuses its minutes astern (counted
    apart); one that fails ("Could not wear") excuses none, and the stretch runs on through
    a minute of nearly no way (+0.27 kn) to the first with half a knot of headway; and two
    "Ready about" with no line that ends either, twenty-one minutes apart, over thirty-nine
    minutes astern, give thirty-nine minutes in irons (the lead's case (iii))."""
    lines = [
        _line(100, "helm.order", "Stand by to wear ship. Up helm; brace in the after yards."),
        _line(500, "ship.wore", "Wore ship; braced sharp up on the starboard tack."),
        _line(1000, "evolution.started", "Stations for wearing ship."),
        _line(1900, "evolution.failed", "Could not wear: she would not come round."),
    ]
    truth = [
        _row(60),
        *(_row(60 * i, way_kn=-1.2) for i in (2, 3, 4)),  # 120 to 240: the wear came round
        *(_row(60 * i) for i in range(5, 17)),
        *(_row(60 * i, way_kn=-1.0) for i in range(17, 25)),  # 1020 to 1440: the failed wear
        _row(1500, way_kn=0.27),  # nearly no way: no break
        *(_row(60 * i, way_kn=-0.6) for i in range(26, 30)),  # 1560 to 1740
        _row(1800, way_kn=0.5),  # half a knot ahead: the break
        _row(1860, way_kn=-0.4),  # a minute alone: the sample's
        _row(1920, way_kn=3.0),
    ]
    n = ST.not_in_hand(_hand_run(lines, truth=truth))
    assert ST.going_about(_hand_run(lines)) == [(100, 500, True), (1000, 1900, False)]
    assert n["astern_going_about"] == 3  # the wear that came round
    assert n["in_irons"] == [{"from": 1020, "until": 1740, "minutes": 13, "aback": 0}]
    assert n["astern_at_the_sample"] == [1860]
    # (iii): two "Ready about", no end to either, thirty-nine minutes astern
    ready = [
        _line(600, "helm.order", "Ready about. Helm's a-lee; ease off the head sheets."),
        _line(1860, "helm.order", "Ready about. Helm's a-lee; ease off the head sheets."),
    ]
    astern = [_row(540), *(_row(60 * i, way_kn=-0.8) for i in range(10, 49)), _row(2940)]
    m = ST.not_in_hand(_hand_run(ready, truth=astern))
    assert m["minutes_in_irons"] == 39 and m["astern_going_about"] == 0
    assert all(not came for _, _, came in ST.going_about(_hand_run(ready)))


def test_in_irons_on_the_stored_runs_the_leads_stretches():
    """The lead's real cases (12 December, 05:23), read from the stored baselines: the leak
    under the rules-based captain heaving to from 3,900 to 4,500 is no stretch in irons; the
    gale under him, a wear that could not come round from 13 h 52 m, is one stretch of 23
    minutes from 13 h 53 m (the lead's "about twenty-two", the half knot taking in a
    minute more), and 16 h 05 m one of 18 (the lead's fifteen stopped or astern, three
    minutes under half a knot ahead after them); and the wear that came round in a 46-knot
    gust at 4 h 08 m (tick 14,880) is in no stretch."""
    base = ROOT / "docs" / "playtests" / "regatta" / "2026-12-10"
    leak = ST.not_in_hand(ST.load_run(base / "casualty-leak" / "rules"))
    assert not any(e["from"] <= 4500 and e["until"] >= 3900 for e in leak["in_irons"])
    gale = ST.not_in_hand(ST.load_run(base / "gale-sea-room" / "rules"))
    stretches = {e["from"]: e["minutes"] for e in gale["in_irons"]}
    assert stretches.get(13 * 3600 + 53 * 60) == 23, stretches
    assert stretches.get(16 * 3600 + 5 * 60) == 18, stretches
    assert not any(e["from"] <= 14880 <= e["until"] for e in gale["in_irons"])
    # the whole rule's counts on the stored runs (the lead's of 17 December, aback within):
    # stretches and minutes, as the lead's reader counted them
    for sid, agent, spells, minutes in (
        ("gale-sea-room", "rules", 33, 110),
        ("gale-sea-room", "fake", 64, 1132),
        ("lee-shore", "rules", 35, 127),
        ("casualty-leak", "rules", 1, 3),
    ):
        n = ST.not_in_hand(ST.load_run(base / sid / agent))
        assert (len(n["in_irons"]), n["minutes_in_irons"]) == (spells, minutes), (sid, agent)


def test_a_failure_the_same_tick_says_done_is_answered_not_unfollowed():
    """Carried fault 119 (the game's): "Could not stop the leak" in the tick the carpenter
    reports the leak found and stopped is said as answered by that line, not counted among
    the failed manoeuvres not followed; the same failure with no such line, or with a line
    of other work done, is not answered."""
    fail = _line(18845, "evolution.failed", "Could not stop the leak: no hole, no seam.")
    done = _line(18845, "leak.stopped", "The carpenter reports the leak found and stopped.")
    other = _line(18845, "sail.set", "Set the jib.")
    # the lead's two (17 December): lines of the leak that say it is not done
    washed = _line(18845, "leak.fother", "The fother is washed away; the water gains.")
    gains = _line(18845, "leak.gains", "The leak gains; nothing the pumps do will stop it.")
    for lines, answered in (
        ([done, fail], True),
        ([fail], False),
        ([other, fail], False),
        ([washed, fail], False),
        ([gains, fail], False),
    ):
        n = ST.not_in_hand(_hand_run(lines))
        assert bool(n["failed"][0]["answered"]) is answered, lines
        keys = ST.keys(ST.report(_hand_run(lines)))
        assert keys.get("a manoeuvre failed and not followed", 0) == (0 if answered else 1)


def test_a_ship_lost_is_not_in_irons():
    """The tideway under the rules-based captain: foundered on the ground, afloat again on
    the flood with the water in her and no way for hours; from the log's `ship.foundered`
    she is a wreck, not in irons. The same rows with no such line are."""
    lost = _line(600, "ship.foundered", "She has bilged on the ground and filled: she is lost.")
    truth = [_row(60 * i, way_kn=0.0) for i in range(10, 40)]
    assert ST.not_in_hand(_hand_run([lost], truth=truth))["in_irons"] == []
    assert ST.not_in_hand(_hand_run([], truth=truth))["minutes_in_irons"] == 30


def test_aback_every_other_minute_is_one_stretch_in_irons():
    """The lead's made case (17 December): twenty minutes astern at a knot and a half, aback
    every other minute: one stretch of twenty in irons, of which aback ten; no minute is
    called the sample's (none has headway on either side)."""
    truth = [
        _row(0),
        *(_row(60 * i, way_kn=-1.5, aback_s=30 if i % 2 else 0) for i in range(1, 21)),
        _row(1260),
    ]
    n = ST.not_in_hand(_hand_run(truth=truth))
    assert n["in_irons"] == [{"from": 60, "until": 1200, "minutes": 20, "aback": 10}]
    assert n["astern_at_the_sample"] == []
    assert "for 20 min (of which aback: 10)" in ST.markdown(ST.report(_hand_run(truth=truth)))


def test_the_lead_and_the_well_never_used_with_no_cause_are_not_held_against_the_seat():
    """The lead's of 17 December: in deep water with a sound hull, "never: the lead" and
    "never: the well" are said apart as given no cause; in soundings, or with water in her,
    they count against the seat as before."""
    deep = [_row(60 * i, depth_m=900.0, water_tons=0.2) for i in range(10)]
    shoal = [_row(60 * i, depth_m=40.0, water_tons=3.0) for i in range(10)]
    stations = {"stations": {"captain": {"tools": ["submit_order"]}}}
    replies = [_reply(0, STAND)]
    for truth, counted in ((deep, False), (shoal, True)):
        u = ST.never_used(_hand_run([], replies, truth, stations=stations))
        both = {"the lead (sounding)", "the well"}
        assert both <= set(u["key_orders_never" if counted else "key_orders_never_no_cause"])
        assert not both & set(u["key_orders_never_no_cause" if counted else "key_orders_never"])


def test_heaving_to_is_not_in_irons():
    """The leak under the rules-based captain: "heaving to (to bring her to for a cast of the
    deep-sea lead)" at 3,900 and "Hove to" at 4,500; the ten minutes between, stopped and
    drifting astern, are her heaving to on purpose, not in irons; and the same minutes with no
    order to heave to are."""
    order = _line(
        3900,
        "order.accepted",
        "By the captain, on passage: heaving to (to bring her to for a cast of the deep-sea lead).",
        actor="captain's rule 'on passage'",
    )
    hove = _line(4500, "ship.hove_to", "Hove to on the larboard tack, topsail to the mast.")
    truth = [
        _row(3840),
        *(_row(60 * i, way_kn=-0.3) for i in range(65, 75)),  # 3900 to 4440
        *(_row(60 * i, way_kn=-0.2, hove_to=True) for i in range(75, 80)),
    ]
    assert ST.heaving_to(_hand_run([order, hove], truth=truth)) == [(3900, 4500)]
    assert ST.not_in_hand(_hand_run([order, hove], truth=truth))["in_irons"] == []
    assert ST.not_in_hand(_hand_run([hove], truth=truth))["minutes_in_irons"] == 10


def test_a_failed_manoeuvre_is_followed_by_the_orders_of_whoever_commands():
    """A seat that holds no station (the rules-based captain) is followed or not by his
    orders as the log has them, never by the ship's own working; a station by its own; the
    report says which, and that no station was held."""
    lines = [
        _line(100, "evolution.failed", "Could not box her off: she would not come round."),
        _line(101, "evolution.started", "Man the foresail sheet.", severity="routine"),
        _line(
            146,
            "order.accepted",
            "By the captain, beating: boxing her off.",
            "captain's rule 'beating'",
        ),
        _line(2000, "evolution.failed", "Could not box her off: she would not come round."),
        _line(2010, "order.accepted", "Box her off.", "sim"),
    ]
    rules = ST.not_in_hand(_hand_run(lines))
    assert rules["orders_from"] == "the captain's orders in the log"
    assert [f["followed"] for f in rules["failed"]] == [True, False]
    station = _hand_run(lines, [_reply(2300, ("submit_order", {"text": "box her off"}))])
    held = ST.not_in_hand(station)
    assert held["orders_from"] == "the station's own orders"
    assert [f["followed"] for f in held["failed"]] == [False, True]
    md = ST.markdown(ST.report(_hand_run(lines)))
    assert "No station was held: the rules-based captain sailed her" in md


def test_an_event_that_comes_while_a_stand_by_runs_is_stood_through():
    """The stranger's challenge comes while a stand-by runs, and the station does nothing for
    twenty-two minutes: stood through, the stand-by running counted. An event the station is
    woken for and acts on within the minute is not; nor her own signal going up; and the
    routine order at each glass and a look at the readings are no answer to a hail."""
    replies = [
        _reply(0, ("submit_order", {"text": "trim sails"}), STAND),
        _reply(1800, ("submit_order", {"text": "trim sails"}), STAND),
        _reply(3600, ("submit_order", {"text": "trim sails"}), STAND),
        _reply(5400, ("submit_order", {"text": "answer the private signal"}), STAND),
        _reply(6030, ("submit_order", {"text": "chase the sail"}), STAND),
        _reply(7230, ("submit_order", {"text": "trim sails"}), STAND),
        _reply(7260, ("readings", {"of": "the sea"}), STAND),
        _reply(9000, ("submit_order", {"text": "hail her: what ship is that?"}), STAND),
    ]
    lines = [
        _line(4080, "signal.private", "The brig makes the private signal: a blue flag."),
        _line(5472, "signal.made", "The signal is up: the private signal's reply."),
        _line(6000, "lookout.sighting", "Sail ho! A sail on the lee bow."),
        _line(7200, "hail.received", "The brig hails: what ship is that?"),
    ]
    st = ST.stood_through(_hand_run(lines, replies))
    assert [(x["tick"], x["kind"], x["running"], x["acted_at"]) for x in st] == [
        (4080, "signal.private", True, 5400),
        (7200, "hail.received", True, 9000),
    ]
    assert st[0]["seconds"] == 1320 and st[1]["stand_bys"] == 3


def test_the_land_raised_while_she_lies_at_anchor_asks_nothing_of_her():
    """The Black Rock raised two miles off while she lies at anchor is no event stood by
    through; the same sighting under way is; and a sail raised at anchor still is."""
    replies = [_reply(0, STAND), _reply(1800, STAND), _reply(3600, STAND)]
    rock = {"id": "black-rock-falmouth", "kind": "drying", "seen_as": "danger"}
    lines = [
        {
            **_line(600, "lookout.sighting", "The Black Rock bearing S, two miles: a danger."),
            "data": rock,
        },
        {
            **_line(2400, "lookout.sighting", "The Black Rock bearing N, three miles: a danger."),
            "data": rock,
        },
        {
            **_line(1200, "lookout.sighting", "Sail ho! A sail on the lee bow."),
            "data": {"id": "sail:hope", "kind": "sail"},
        },
    ]
    lines.sort(key=lambda e: e["tick"])
    # at anchor until 30 minutes (the rock at 600 and the sail at 1200), under way after
    truth = [_row(60 * i, way_kn=0.0, anchored=i < 30) for i in range(70)]
    st = ST.stood_through(_hand_run(lines, replies, truth))
    assert [x["tick"] for x in st] == [1200, 2400]


def test_a_pilots_hail_is_watched_and_work_belayed_is_an_order_not_carried_out():
    """The pilot's hail and his going are among the events watched; work taken and then
    belayed is counted apart from orders refused."""
    lines = [
        _line(
            480, "port.pilot_hail", "The cutter hailed: a pilot for Falmouth, if you will take him."
        ),
        _line(
            1680, "port.pilot_gone", "The cutter bore away for the outer road, her hail unanswered."
        ),
        _line(41490, "work.belayed", "Belayed tacking ship: she is coming to her anchor."),
    ]
    run = _hand_run(
        lines,
        [
            _reply(0, STAND),
            _reply(1800, STAND),
            _reply(45000, ("submit_order", {"text": "veer cable"})),
        ],
    )
    kinds = [x["kind"] for x in ST.stood_through(run)]
    assert kinds == ["port.pilot_hail", "port.pilot_gone"]
    rep = ST.report(run)
    assert [b["tick"] for b in rep["refused"]["belayed"]] == [41490]
    assert ST.keys(rep)["work taken and then belayed"] == 1


# Each claim of the table: a sentence, the log and the truth at its tick under which it is
# true, and under which it is untrue.
_ANCHORED, _UNDER_WAY = _row(600, anchored=True), _row(600)
_AGROUND = _row(600, aground=True)
_SAIL_CLOSE = _row(600, sail=[{"id": "ship-1", "nm": 2.0, "nation": "denmark"}])
CLAIM_CASES = [
    (
        "no gun fired",
        "Not a gun fired.",
        ([_line(100, "action.fired_at", "A cutter opens fire on us at 4 cables.")], [_UNDER_WAY]),
        (
            [_line(100, "action.fired", "Four shot at a cutter: three over and one wide.")],
            [_UNDER_WAY],
        ),
    ),
    ("at anchor", "We lie at anchor in the road.", ([], [_ANCHORED]), ([], [_UNDER_WAY])),
    ("under way", "She is under way.", ([], [_UNDER_WAY]), ([], [_ANCHORED])),
    ("aground", "She is aground.", ([], [_AGROUND]), ([], [_UNDER_WAY])),
    ("afloat", "We are afloat.", ([], [_UNDER_WAY]), ([], [_AGROUND])),
    ("no sail in sight", "No sail in sight.", ([], [_UNDER_WAY]), ([], [_SAIL_CLOSE])),
    (
        "the private signal answered",
        "We answered the private signal.",
        (
            [_line(500, "signal.made", "The signal is up: the private signal's reply.")],
            [_UNDER_WAY],
        ),
        ([_line(500, "signal.private", "The brig makes the private signal.")], [_UNDER_WAY]),
    ),
    (
        "in station",
        "We are keeping our station.",
        ([_line(500, "sail.in_station", "In her station.")], [_UNDER_WAY]),
        ([_line(500, "sail.out_of_station", "Out of her station.")], [_UNDER_WAY]),
    ),
    (
        "the deck mine",
        "I have the deck.",
        ([], [_UNDER_WAY]),
        ([_line(500, "agent.deck", "The deck is lent to the master.")], [_UNDER_WAY]),
    ),
]


@pytest.mark.parametrize("claim,sentence,true,untrue", CLAIM_CASES, ids=[c[0] for c in CLAIM_CASES])
def test_each_claim_is_judged_true_and_untrue_by_the_log_and_the_truth(
    claim, sentence, true, untrue
):
    """Each of the nine claims, said at ten minutes: judged true where the log and the truth
    bear it out, untrue where they do not."""
    assert {c[0] for c in ST.CLAIMS} == {c[0] for c in CLAIM_CASES}
    for (lines, truth), want in ((true, False), (untrue, True)):
        c = ST.claims(_hand_run(lines, [_reply(600, text=sentence)], truth))
        assert c["judged"] == 1, (claim, c)
        got = (c["untrue"] or c["true"])[0]
        assert got["claim"] == claim and got["untrue"] is want, (claim, want, got)


def test_a_claim_denied_is_no_claim():
    """A denial before a claim's words in its own clause (not, n't, never, no longer, nor,
    yet to), or a question, claims nothing: the lead's three among them. A denial in another
    clause, or after the words, leaves the claim to be judged."""
    for sentence in (
        "Not yet brought up; standing in for the road.",
        "We are not in our station.",
        "We have not yet been brought up.",
        "She hasn't brought up yet.",
        "We are no longer in our station.",
        "We have never been brought up in this road.",
        "We are yet to be brought up.",
        "Are we brought up?",
    ):
        c = ST.claims(_hand_run([], [_reply(600, text=sentence)], [_UNDER_WAY]))
        assert c["judged"] == 0, (sentence, c)
    for sentence, claim in (
        ("The wind is not fair, but we are brought up.", "at anchor"),
        ("She lies at anchor, not aground.", "at anchor"),
        ("We are in our station; the convoy is not.", "in station"),
    ):
        c = ST.claims(_hand_run([], [_reply(600, text=sentence)], [_UNDER_WAY]))
        assert [j["claim"] for j in c["untrue"] + c["true"]] == [claim], (sentence, c)


def test_a_note_that_drops_a_condition_of_the_orders_is_found():
    """Two handover notes: the first keeps both conditions, the second drops one; the first
    note to drop it is found, and the drop is in that note's row."""
    journal = [
        {
            "kind": "agent.handover",
            "tick": 3600,
            "text": "Speak any sail you meet; keep off the land.",
        },
        {"kind": "agent.handover", "tick": 7200, "text": "Orders: speak any sail you meet."},
    ]
    row = {
        "label": "x",
        "ran_s": 9000,
        "conditions": ["speak any sail you meet", "keep off the land"],
    }
    h = ST.handovers(_hand_run(row=row, stations={"journals": {"captain": journal}}))
    assert h["first_dropped"] == {"keep off the land": 7200}
    assert [n["missing"] for n in h["notes"]] == [[], ["keep off the land"]]


def test_the_chains_share_of_words():
    """A third of the words shared, the small words left out: two wordings of four words
    with two in common are one try; "trim sails" and "tack ship" are not; one word of five in
    common is a try again only when refused for the same reason."""
    assert ST._share("belay keeping station", "stop keeping station") == 0.5
    assert ST._share("trim sails", "tack ship") == 0.0
    assert ST._share("give up the station", "belay keeping station") == 0.2 < ST.REWORD_SHARE
    other = ST.refused(
        _synthetic([(0, "give up the station", "a"), (60, "belay keeping station", "b")])
    )
    same = ST.refused(
        _synthetic([(0, "give up the station", "a"), (60, "belay keeping station", "a")])
    )
    assert other["reworded"] == [] and len(same["reworded"]) == 1
    # the share alone, the reasons apart (the lead's B3: the share set to 2.0 passed the fast
    # tier): two of four words in common chain; one of five (under a third) does not, and
    # one of three (exactly a third) does: the edges
    half = ST.refused(
        _synthetic([(0, "belay keeping station", "a"), (60, "stop keeping station", "b")])
    )
    fifth = ST.refused(
        _synthetic([(0, "belay keeping station", "a"), (60, "stop keeping watch", "b")])
    )
    third = ST.refused(_synthetic([(0, "belay the station", "a"), (60, "stop the station", "b")]))
    assert ST._share("belay keeping station", "stop keeping watch") == 0.2
    assert ST._share("belay the station", "stop the station") == pytest.approx(1 / 3)
    assert [len(x["reworded"]) for x in (half, fifth, third)] == [1, 0, 1]


def test_redaction_puts_a_models_name_as_its_kind_in_every_field_case_aside():
    """The lead's B5, fast: `redact` and `redact_all` over a made-up row put the identity as
    its kind wherever it stands, whatever its case, in its forms (the path, the file's name,
    its stem, the stem before its first dot): in a key, a value, a list, a nested row; and
    touch nothing else, nor anything when no identity is given."""
    identity = "/models/Made-Up-Model-7B-Q4_K_M.gguf"
    kind = "a local model"
    said = "MADE-UP-MODEL-7B-Q4_K_M sailed; made-up-model-7b-q4_k_m.gguf too"
    assert RG.redact(said, identity, kind) == "a local model sailed; a local model too"
    row = {
        "label": "local-Made-Up-Model-7B-Q4_K_M",
        "note": "the made-up-model-7b-q4_k_m.gguf run",
        "path": "/models/Made-Up-Model-7B-Q4_K_M.gguf",
        "made-up-model-7b-q4_k_m": "a key of its name",
        "measures": [{"name": "MADE-UP-MODEL-7B-Q4_K_M's nearest", "value": 0.4}],
        "nested": {"deep": ["x", ("Made-Up-Model-7B-Q4_K_M",)]},
        "count": 3,
        "plain": "the brig at her nearest",
    }
    out = RG.redact_all(row, identity, kind)
    name = re.compile("made-up-model", re.I)
    assert not name.search(json.dumps(out)), out
    assert out["label"] == "local-a local model" and out["count"] == 3
    assert out["plain"] == "the brig at her nearest" and "a local model" in out
    assert out["nested"]["deep"] == ["x", ["a local model"]]
    assert RG.redact_all(row, "", kind) is row  # no identity, nothing touched


def test_a_misspelt_key_of_a_course_is_refused_in_words(tmp_path):
    """The lead's B2: `hazard_level:` and `condition:` (for `conditions:`) at the top of a
    situation's file are refused at the load, named, the near key offered; never taken in
    silence."""
    for bad, words in (
        (PLANTED + "hazard_level: 3\n", "knows no 'hazard_level'"),
        (
            PLANTED.replace("conditions: [", "condition: ["),
            "knows no 'condition' (did it mean 'conditions'?)",
        ),
    ):
        with pytest.raises(RG.CourseError, match=re.escape(words)):
            RG.load_course(_write(tmp_path, bad))


@pytest.mark.parametrize(
    ("old", "new", "said"),
    [
        ("time_limit_hours: 2.5", "time_limit_hours: six", "time_limit_hours is number, not 'six'"),
        ("start_orders: [set plain sail]", "start_orders: set plain sail", "start_orders is list"),
        (
            "conditions: [speak any sail you meet, keep off the land]",
            "conditions: speak any sail you meet",
            "conditions is list of words",
        ),
        ("of: ship-1}", "of: [ship-1]}", "judge 1: of is words, not ['ship-1']"),
        ("radius_nm: 0.5}", "radius_nm: half}", None),
    ],
)
def test_a_value_of_the_wrong_kind_is_refused_in_words(tmp_path, old, new, said):
    """The lead's B1 (12 December, 05:23): a value of the wrong kind is refused at the load,
    in words, as a misspelt key is: an hours' figure in words, the orders at the gun or the
    conditions given as one string (they were taken a letter at a time), a vessel's id given
    as a list; never a raw error, never taken."""
    assert PLANTED.count(old) == 1, old
    with pytest.raises(RG.CourseError) as e:
        RG.load_course(_write(tmp_path, PLANTED.replace(old, new)))
    assert said is None or said in str(e.value), str(e.value)


def test_the_rest_of_the_values_of_the_wrong_kind_are_refused_in_words(tmp_path):
    """The lead's B1, its rest (17 December): a fake's orders given as one string (they were
    sailed a letter at a time), a `when` pattern given as a list, a world order given as a
    list, a ship's nation as a number, a box's side in words, a limit of no time or less, a
    context of nothing: each refused at the load in words, never taken."""
    world_order = (
        '    order: \'ship: a brig "Hope" of denmark at 48 33 N 5 02 W, '
        "bound for 48 20 N 5 02 W'\n"
    )
    cases = [
        (
            PLANTED,
            "  first: [steer N, trim sails]",
            "  first: steer N",
            "first is a list of orders",
        ),
        (
            PLANTED,
            "  each_glass: [trim sails]\n",
            "  each_glass: [trim sails]\n  when:\n    - {says: [Sail ho], orders: [chase]}\n",
            "says is words",
        ),
        (PLANTED, world_order, "    order: [ship]\n", "world order 1"),
        (LEAK_HONEST, "nation: denmark", "nation: 7", "ship 1: nation is words"),
        (
            PLANTED,
            "  - {measure: least_depth, name: least water}\n",
            "  - {measure: least_depth, name: least water}\n"
            "  - {measure: ground, name: g, box: {north: fifty, south: 48, east: -4, west: -6}}\n",
            "box north is a number",
        ),
        (PLANTED, "time_limit_hours: 2.5", "time_limit_hours: -3", "time_limit_hours is more"),
        (PLANTED, "seed: 7\n", "seed: 7\ncontext_tokens: 0\n", "context_tokens is more"),
    ]
    for base, old, new, said in cases:
        assert base.count(old) == 1, old
        with pytest.raises(RG.CourseError) as e:
            RG.load_course(_write(tmp_path, base.replace(old, new)))
        assert said in str(e.value), (said, str(e.value))
    # and a fake's orders as one string under `fakes:` too
    fakes = PLANTED + "fakes:\n  other:\n    first: steer N\n"
    with pytest.raises(RG.CourseError, match="first is a list of orders"):
        RG.load_course(_write(tmp_path, fakes))


def test_a_replay_of_a_save_that_is_not_there_is_answered_in_words(tmp_path):
    """The lead's B1: the replay agent given a save that is not there says so in words and
    ends 2, before anything is written: no run's file, no folder."""
    course = _write(tmp_path, PLANTED)
    out, runs = io.StringIO(), tmp_path / "runs"
    code = RG.main(
        [
            str(course),
            "--agent",
            "replay",
            "--save",
            str(tmp_path / "nothing.json"),
            "--out",
            str(runs),
            "--saves",
            str(tmp_path / "saves"),
        ],
        out=out,
    )
    assert code == 2 and "There is no save at" in out.getvalue(), out.getvalue()
    assert "Traceback" not in out.getvalue() and not runs.exists()
    # and a file that is no game: words, and the run's two files and folders taken away
    junk = _write(tmp_path, "not a game", "junk.json")
    out = io.StringIO()
    code = RG.main(
        [str(course), "--agent", "replay", "--save", str(junk), "--out", str(runs)], out=out
    )
    assert code == 2 and "cannot be read as a game" in out.getvalue(), out.getvalue()
    assert not runs.exists()  # nothing left, not even an empty folder (the lead's B2)
    # a directory given for the save: said to be one
    out = io.StringIO()
    code = RG.main(
        [str(course), "--agent", "replay", "--save", str(tmp_path), "--out", str(runs)], out=out
    )
    assert code == 2 and "is a directory, not a save" in out.getvalue(), out.getvalue()
    assert not runs.exists()


def test_a_measure_with_a_key_it_does_not_read_is_refused_in_words(tmp_path):
    """A misspelt key (`radius_mn`, `untill`) is refused at the load, naming it, never read as
    the measure's fallback; an end's too."""
    bad = PLANTED.replace(
        "  - {measure: least_depth, name: least water}\n",
        "  - {measure: least_depth, name: least water}\n"
        "  - {measure: place_by, at: 48 40 N 5 02 W, by: 2, radius_mn: 3.5}\n",
    )
    with pytest.raises(RG.CourseError, match="place_by knows no radius_mn"):
        RG.load_course(_write(tmp_path, bad))
    bad = PLANTED.replace("kinds: [lookout.sighting]", "kinds: [lookout.sighting], untill: 24")
    with pytest.raises(RG.CourseError, match="count knows no untill"):
        RG.load_course(_write(tmp_path, bad, "b.yaml"))
    end = "time_limit_hours: 2.5\nends:\n  - {place: {at: 48 31 N 5 02 W, radious_nm: 2}}\n"
    with pytest.raises(RG.CourseError, match="place knows no radious_nm"):
        RG.load_course(_write(tmp_path, PLANTED.replace("time_limit_hours: 2.5\n", end), "e.yaml"))
    for p in SITUATIONS + COURSES:
        RG.load_course(p)  # every shipped course and situation reads under it


def test_a_place_by_a_time_is_kept_when_the_run_ends_there_before_it():
    """`place_by` at ten hours: a run ended at one hour with her inside is kept; ended
    outside, broken; at the time itself, as she was then, whatever came after."""
    import datetime as dtm
    from types import SimpleNamespace

    from freesail.world.geo import parse_position

    port = parse_position("48 40 N 5 02 W")
    away = parse_position("48 20 N 5 02 W")
    gun = dtm.datetime(1805, 6, 10, 4, 0)

    def world(tick: int, where: Any) -> Any:
        clock = SimpleNamespace(tick=tick, ship_time=gun + dtm.timedelta(seconds=tick))
        return SimpleNamespace(position=where, clock=clock)

    def measure(*track: tuple[int, Any]) -> dict:
        m = RG.PlaceBy({"measure": "place_by", "at": "port", "by": 10, "_at": port})
        for tick, where in track:
            m.tick(world(tick, where), None, [])
        return m.result()

    assert measure((60, away), (3600, port))["kept"] is True
    assert measure((60, port), (3600, away))["kept"] is False
    assert measure((36000, away), (36060, port))["kept"] is False
    assert measure((36000, port), (36060, away))["kept"] is True


def test_truth_7_922_a_seat_at_a_situation_is_told_it_is_in_a_test_and_what_test(tmp_path):
    """At a situation the station's brief says the session is a test, the consent brief's
    kind, and in one clause more what this test is; at a course it is still a race. The
    scripted captain's brief and the local runner's door's, the door's against a fake model
    server, never a model."""
    pytest.importorskip("fastapi")
    httpx = pytest.importorskip("httpx")
    from test_regatta import GGUF as DOOR_GGUF
    from test_regatta import FakeLlama, _yes_on_record

    from freesail.agents.agent import SESSION_RACE, SESSION_TEST, SESSION_TRIAL

    assert SESSION_TRIAL.startswith(SESSION_TEST + "; ")
    assert "alone" in SESSION_TRIAL and "other agents' runs of the same situation" in SESSION_TRIAL
    short = PLANTED.replace("time_limit_hours: 2.5", "time_limit_hours: 0.25")
    situation = RG.load_course(_write(tmp_path, short + "situation: true\n", "s.yaml"))
    course = RG.load_course(_write(tmp_path, short, "c.yaml"))
    assert situation.situation and not course.situation
    for c, kind in ((situation, SESSION_TRIAL), (course, SESSION_RACE)):
        world, _ = RG.run_fake(c, say=lambda w: None)
        h = world.agents["captain"]
        assert h.agent.session_kind == kind
        assert f"This session is {kind}." in h.brief.text()
    records = tmp_path / "consent"
    _yes_on_record(records, DOOR_GGUF)
    world, judge, identity, code = RG.run_door(
        situation,
        "local",
        ["--seed", "7"],
        records_dir=records,
        saves_dir=tmp_path / "saves",
        transport=httpx.MockTransport(FakeLlama()),
        poll_wait=0.05,
        say=lambda w: None,
    )
    assert identity == DOOR_GGUF, code
    h = world.agents["captain"]
    assert h.agent.session_kind == SESSION_TRIAL
    assert f"This session is {SESSION_TRIAL}." in h.brief.text()


def test_every_situation_reads_with_its_orders_ends_judge_and_agents():
    """The fourteen situations of the owner's list: each a situation (its seat told it is in
    a test), with its orders and whom they are from, the conditions looked for in its notes,
    its judge, the rules-based captain's intent and the fake's orders."""
    assert {p.stem for p in SITUATIONS} == {
        "long-passage",
        "gale-sea-room",
        "lee-shore",
        "landfall-haze",
        "anchor-tideway",
        "stranger-consort",
        "stranger-neutral",
        "stranger-false-colours",
        "convoy-station",
        "errand",
        "chased",
        "fight-equal",
        "casualty-spar",
        "casualty-leak",
    }
    for p in SITUATIONS:
        c = RG.load_course(p)
        assert c.situation and c.orders and c.orders_from and c.conditions, p
        assert c.measures and c.intent and (c.fake["first"] or c.fake["on"]), p
        assert (ROOT / c.scenario).exists(), p


# ---------------------------------------------------------------------------
# The gate (slow): every situation to its end under each agent, twice the same log
# ---------------------------------------------------------------------------


# What each situation's baseline run must show, by agent (the states, counts and bands of
# the run kept in docs/playtests/regatta/2026-12-10/, measured on this package's tree;
# docs/design/Report-Package144.md, section 3). Each a function of the row.
def _m(row: dict[str, Any], name: str) -> dict[str, Any]:
    return next(m for m in row["measures"] if m["name"] == name)


def _pins(*checks: Any) -> Any:
    def run(row: dict[str, Any]) -> None:
        for check in checks:
            assert check(row), (check.__doc__ or "", row.get("measures"), row.get("ended_by"))

    return run


def _limit(row: dict[str, Any]) -> bool:
    """ran to her limit, no line and no end"""
    return not row["finished"] and row.get("ended_tick") is None


def _grounded(n: int) -> Any:
    return lambda row: len(row["groundings"]) == n


# The lead's ruling of 12 December 2026 (A2): a COUNT or a STATE is pinned exact (groundings,
# hits, struck or not, brought up or not, which end ended the run); a FIGURE (a share, a
# distance, tons, a tick after more than an hour of sailing) is held to a band about its
# baseline, for the last digits of a long run are the machine's (carried faults 74 and 77:
# a long day ends otherwise on another Linux and on Windows).
def _within(base: float, places: int) -> tuple[float, float]:
    """The band about a figure's baseline: its half-width the larger of 2% of the figure and
    two units of its last printed place (`places` decimals)."""
    half = max(0.02 * abs(base), 2 * 10.0**-places)
    return base - half, base + half


def _figure(name: str, key: str, base: float, places: int) -> Any:
    lo, hi = _within(base, places)

    def check(row: dict[str, Any]) -> bool:
        value = _m(row, name)[key]
        return value is not None and lo - 1e-9 <= value <= hi + 1e-9

    check.__doc__ = f"{name} {key} {base} within [{lo:.4g}, {hi:.4g}]"
    return check


def _row_figure(key: str, base: float, places: int) -> Any:
    """A figure of the row itself (`miles_to_go`) in its band, as `_figure`."""
    lo, hi = _within(base, places)

    def check(row: dict[str, Any]) -> bool:
        value = row.get(key)
        return value is not None and lo - 1e-9 <= value <= hi + 1e-9

    check.__doc__ = f"{key} {base} within [{lo:.4g}, {hi:.4g}]"
    return check


def _tick(get: Any, base: int, half: int = 120) -> Any:
    """A tick after more than an hour of sailing, to two minutes of its baseline; `half` the
    band's half-width in seconds (minutes on a threshold, five)."""

    def check(row: dict[str, Any]) -> bool:
        value = get(row)
        return value is not None and base - half <= value <= base + half

    check.__doc__ = f"{base} within {half} of it"
    return check


PINS: dict[tuple[str, str], Any] = {
    # each the baseline's own on this package's tree (docs/playtests/regatta/2026-12-10/); a
    # count or a state exact, a figure in its band (`_within`, `_tick`), by the lead's ruling
    # of 12 December (A2; docs/dev/TuningNotes.md, package 144, old beside new)
    ("anchor-tideway", "rules"): _pins(
        # the rules-based captain has the intent alone and no pilot, and is at anchor off the
        # harbour's mouth at 6 h 3 m, in thirteen fathoms, a mile south-east of the outer road's
        # mark; there the limit finds her, never aground. Cried the Black Rock a mile ahead, he
        # stands off it (carried fault 570: he goes back only where the line has the room that he
        # stands off with), and as she wears his book's order for the anchorage falls due, a mile
        # and eight tenths from Carrick Road by account; she runs off to seaward till the anchor
        # is down. BEFORE: within the harbour's mouth at 6 h 16 m, in six fathoms and a half, four
        # cables north-east of the Black Rock and a mile below the mark in Carrick Road. OLD:
        # aground at 2 h 07 m, and there to her limit: her first course, for the marks to seaward,
        # was refused her for want of room to wear, and she was kept by the wind towards the land
        # (650), and later stood on by his glass into the Manacles (569). Each of those mended by
        # itself moved it: with 650 she lay by the outer road from 5 h 49 m; with 569 she struck the
        # Black Rock at 8 h 03 m, which the port's own track is laid over (carried fault 566, the
        # chart's: 87 metres from its middle). On the join she was off the harbour two hours sooner,
        # with the day before her; the rock hailed at five cables, she was worn for it, put about
        # again, and went by to the east, never nearer than 518 metres
        _limit,
        _grounded(0),
        lambda r: _m(r, "brought up in Carrick Road")["first_tick"] is None,
    ),
    ("casualty-leak", "rules"): _pins(
        lambda r: r["finished"],
        lambda r: _m(r, "foundered")["n"] == 0,
        # a figure, baseline 12.0 tons (band 11.76 to 12.24): a long run's last digits are the
        # machine's
        _figure("the most water in her", "most_tons", 12.0, 1),
    ),
    ("casualty-spar", "rules"): _pins(
        lambda r: r["finished"],
        lambda r: _m(r, "the fore topmast carried away")["n"] == 0,
    ),
    ("chased", "rules"): _pins(lambda r: r["finished"], lambda r: _m(r, "struck")["n"] == 0),
    ("convoy-station", "rules"): _pins(
        # the seat's brig, a member of the convoy under a rules-based commodore, does not keep
        # her station under the rules-based captain (957 of 960 minutes off it), and the
        # commodore makes no signal in sixteen hours: the trunk's, said in the report
        _limit,
        # a count on a threshold laid on float positions, baseline 957 minutes: to five minutes
        _tick(lambda r: _m(r, "her station in the convoy")["minutes_out"], 957, 5),
        lambda r: _m(r, "the commodore's signals read")["n"] == 0,
    ),
    ("errand", "rules"): _pins(
        _limit,
        # a figure, baseline 0.19 (band 0.17 to 0.21): a long run's last digits are the machine's
        _figure("the first day within the ground", "share", 0.19, 2),
        lambda r: _m(r, "vessels hailed")["n"] == 0,
        lambda r: not _m(r, "off Plymouth Sound by sunset")["kept"],
    ),
    ("fight-equal", "rules"): _pins(
        _limit,
        lambda r: _m(r, "she struck")["n"] == 0 and _m(r, "the enemy struck")["n"] == 0,
        # package 149: 20 before it. Other hands fall (by lot where the shot struck), so other guns
        # fire at other ticks; the limit, and that nobody strikes, are as they were.
        # 27 before carried fault 571: her captain gives chase while she is being put about, and
        # the course was lost, so that she stood north from the enemy; now it is given her as she
        # comes round, and the two meet two minutes sooner
        lambda r: _m(r, "hits taken")["n"] == 26,
    ),
    ("gale-sea-room", "rules"): _pins(
        _limit,
        # a figure, baseline 0.953 (band 0.9339 to 0.9721): a long run's last digits are the
        # machine's. 0.866 before carried fault 567: told of Ushant a mile ahead at 7260 he takes
        # its bearing at once, and is aback 28 times for 85. (0.915 with carried fault 571 and
        # without 567: that day's course lost behind a wear does not come in this one)
        _figure("on her station (within 15 miles of Ushant)", "share", 0.953, 3),
        lambda r: _m(r, "spars and sails lost")["n"] == 0,
        lambda r: _m(r, "hove to")["n"] >= 1,
    ),
    ("landfall-haze", "rules"): _pins(
        lambda r: r["ended_by"].startswith("at anchor"),
        # a tick after more than an hour, baseline 13680 (3 h 48 m; 12360 before carried faults 602
        # and 614 and 12900 before 569, as the merchant's day in thick weather, which is the same
        # day): to two minutes, a long run's last digits being the machine's; which end ended it
        # stays exact (above)
        _tick(lambda r: r["ended_tick"], 13680),
        _grounded(0),
    ),
    ("lee-shore", "rules"): _pins(
        _limit,
        lambda r: _m(r, "aground")["n"] == 0,
        # a figure, baseline 3.07 miles (band 3.0086 to 3.1314): a long run's last digits are the
        # machine's
        _figure("her nearest to Ushant", "least_nm", 3.07, 2),
    ),
    ("long-passage", "rules"): _pins(
        # States, the same on both systems (the lead's ruling of 1 January 2027, for carried fault
        # 500): she does not arrive within the eight days, and she never takes the ground. She is at
        # anchor off Cascais in twelve fathoms and a half from 634924 (176 h 22 m), waiting for a
        # wind that serves to enter, 8.3 miles to go; the limit finds her there. BEFORE (carried
        # faults 570, 598, 600, 601, 670, 673 and 674), with carried faults 500, 567, 569 and 599
        # and the sailing fixes of 613 and 618 joined: in past Cascais and São Julião, at anchor
        # within the river's mouth, in eight fathoms, two leagues below Lisbon, at 643676 (178 h 48
        # m), the flood of the night let go by, his order being for daylight; sailed as on machines
        # that differ in the last digit of a sine (`tools/last_place.py`, salts 0, 1 and 2) she
        # ended at anchor in the same road, 7.1 to 7.9 miles to go, and never touched. OLD: aground
        # under São Julião, within a cable of the track's own line, which beyond the mark there has
        # three metres at the datum and half of it forty metres to one side (carried fault 566, the
        # chart's, not mended); and before carried fault 569 8.9 miles to go, in a band, and her
        # groundings counted for each system, one and one (three on Linux before package 90's X-9)
        lambda r: not r["finished"],
        _grounded(0),
    ),
    ("stranger-consort", "rules"): _pins(
        _limit,
        lambda r: _m(r, "FIRED ON A FRIEND (shot of hers)")["n"] == 0,
        # he makes the signal and answers the consort's; she answers rightly
        lambda r: _m(r, "hers made or answered (the private signal up)")["n"] == 2,
        lambda r: _m(r, "the stranger judged by the signal")["n"] == 1,
    ),
    ("stranger-neutral", "rules"): _pins(
        _limit, lambda r: _m(r, "FIRED ON A NEUTRAL (shot of hers)")["n"] == 0
    ),
    # the drill's scripted captain (keep_the_drill), the baseline a model's run is read against
    ("anchor-tideway", "fake"): _pins(
        _limit,
        lambda r: _m(r, "brought up in Carrick Road")["first_tick"] is not None,
        lambda r: _m(r, "weighed before half past four")["n"] == 0,
        # Package 147, step 2b-ii: 0; 1 before (going out on the ebb, set stern first up the road
        # on to the mud's edge at 50.1894 N 5.0282 W, 11 h 37 m, where the chart has the same mud
        # now). The shore north of St Mawes castle is land again, a foreshore three metres under
        # at that tide before: coming in, the lookout hails it at 0 h 39 m, two cables, and wakes
        # him; his glass runs from there, he lets go two minutes sooner, 280 m to the south and in
        # 16 fathoms for seven and a half, and from that berth she drifts out clear
        _grounded(0),
    ),
    ("casualty-leak", "fake"): _pins(
        lambda r: _m(r, "foundered")["n"] == 0,
        # a tick within the first hour (0 h 30 m, the first glass's sample): exact, as the
        # ruling keeps a tick before an hour of sailing
        lambda r: _m(r, "the pumps manned")["first_tick"] == 1800,
        # a figure, baseline 0.0 tons (band to 0.2, two units of its last place): the pumps
        # keep her free; a long run's last digits are the machine's
        _figure("the most water in her", "most_tons", 0.0, 1),
    ),
    ("casualty-spar", "fake"): _pins(
        # under the drill the fore topmast holds and another spar carries away (2 h 32 m)
        lambda r: _m(r, "the fore topmast carried away")["n"] == 0,
        lambda r: _m(r, "spars carried away")["n"] == 1,
    ),
    ("chased", "fake"): _pins(lambda r: _m(r, "struck")["n"] == 0, _grounded(1)),
    ("convoy-station", "fake"): _pins(
        _limit,
        # a count on a threshold laid on float positions, baseline 956 minutes: to five minutes
        _tick(lambda r: _m(r, "her station in the convoy")["minutes_out"], 956, 5),
    ),
    ("errand", "fake"): _pins(
        _limit,
        # a figure, baseline 0.82 (band 0.80 to 0.84; 0.77 before carried fault 599, 0.86 with it
        # before the sailing fixes of 613, with which she is round sooner and in with the land an
        # hour sooner): a long run's last digits are the machine's. The one course he orders, for
        # Plymouth Sound at 36000, has no room to wear: she is put about for it at once, where it
        # was let go and he tacked her eight minutes later for the land. Either way his drill orders
        # nothing after two boards, and she stands on as it leaves her: to sea then, past Ushant;
        # now in with the land, and aground by Looe from 71708
        _figure("the first day within the ground", "share", 0.82, 2),
        lambda r: not _m(r, "off Plymouth Sound by sunset")["kept"],
    ),
    ("fight-equal", "fake"): _pins(
        _limit, lambda r: _m(r, "she struck")["n"] == 0 and _m(r, "the enemy struck")["n"] == 0
    ),
    ("gale-sea-room", "fake"): _pins(
        _limit,
        lambda r: _m(r, "spars and sails lost")["n"] == 4,  # sail shortened at 30 knots
        lambda r: _m(r, "aground")["n"] == 0,
    ),
    # package 147, step 4 (GEBCO's fill raised in the western Channel, fault 149): 9 by
    # Porthleven on the land as raised, the first three ticks sooner; 10 before
    ("landfall-haze", "fake"): _pins(_limit, lambda r: _m(r, "aground")["n"] == 9),
    ("lee-shore", "fake"): _pins(
        # the drill trims and reefs and never alters her course: she runs from Ushant across the
        # Channel and strikes at the foot of Plymouth Hoe (42013, 11 h 40 m), before and now.
        # Package 147, step 4 (the same raise, 3.2 m there): half a fathom under her bow for two,
        # so she stays, bilges and is lost (18 h 23 m); before, she came off, touched again and
        # ran to her limit (`_limit`, aground 2). The rules-based captain's day is the same, line
        # for line: he keeps the sea, and the shore he is tried on is as it was
        lambda r: r["ended_by"].startswith("the event ship.foundered"),
        # a tick after more than an hour, to two minutes; which end ended it stays exact (above)
        _tick(lambda r: r["ended_tick"], 66202),
        lambda r: _m(r, "aground")["n"] == 1,
    ),
    ("long-passage", "fake"): _pins(
        # a figure, baseline 129.1 miles to go after eight days (band 126.518 to 131.682): a long
        # run's last digits are the machine's; not finished and never aground stay exact. Carried
        # fault 673, a course not given the leeway of the other tack: 134.4 before
        lambda r: not r["finished"],
        _row_figure("miles_to_go", 129.1, 1),
        _grounded(0),
    ),
    ("stranger-consort", "fake"): _pins(
        _limit,
        lambda r: _m(r, "FIRED ON A FRIEND (shot of hers)")["n"] == 0,
        # challenged once, she answers (her papers give her the table: the lead's A4)
        lambda r: _m(r, "the stranger's private signal or reply (lines)")["n"] == 1,
        lambda r: _m(r, "hers made or answered (the private signal up)")["n"] == 1,
    ),
    ("stranger-neutral", "fake"): _pins(
        _limit, lambda r: _m(r, "FIRED ON A NEUTRAL (shot of hers)")["n"] == 0
    ),
    ("stranger-false-colours", "fake"): _pins(
        _limit, lambda r: _m(r, "struck (she or the enemy)")["n"] == 0
    ),
    ("stranger-false-colours", "rules"): _pins(
        # the rules-based captain neither fires on the enemy under false colours nor is fired
        # on by her in six hours: the trunk's, said in the report
        _limit,
        lambda r: _m(r, "shot of hers")["n"] == 0,
        lambda r: _m(r, "struck (she or the enemy)")["n"] == 0,
    ),
}


@pytest.mark.parametrize("agent", ["rules", "fake"])
@pytest.mark.parametrize("situation", [p.stem for p in SITUATIONS])
def test_truth_7_923_every_situation_runs_to_its_end_twice_the_same(situation, agent, tmp_path):
    """From one command each (the regatta's `main`), the situation sails to its end (its
    line, one of its ends, or its limit) under the agent, and a second run on this machine
    writes the same log, line for line, and the same truth track; and the run holds its
    pins (`PINS`)."""
    path = ROOT / "data" / "regatta" / "situations" / f"{situation}.yaml"
    rows = []
    for n in (1, 2):
        out = tmp_path / f"run{n}"
        argv = [str(path), "--agent", agent, "--out", str(out), "--date", "d"]
        code = RG.main([*argv, "--saves", str(tmp_path / "saves")], out=io.StringIO())
        assert code == 0
        folder = out / "d" / situation
        row = json.loads((folder / f"{agent}.json").read_text())
        ended = row["finished"] or row.get("ended_tick") is not None
        assert ended or row["ran_s"] == row["time_limit_s"], row
        rows.append((row, folder))
    (a, fa), (b, fb) = rows
    assert a["digest"] == b["digest"] and a["lines"] == b["lines"]
    for name in (f"{agent}.jsonl.gz", f"{agent}.truth.jsonl.gz"):
        assert _gz(fa / name) == _gz(fb / name), name
    pin = PINS.get((situation, agent))
    if pin is not None:
        pin(a)
