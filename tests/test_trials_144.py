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

from freesail.agents.fake import Fake, captain_keeping_the_drill  # noqa: E402
from freesail.agents.model import DATA, Reply, ToolCall  # noqa: E402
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
    and the struggle report put a model's name as its kind of agent: a run whose station's
    identity is a model's name, said in its replies, its journal and the log."""
    course = RG.load_course(_write(tmp_path, PLANTED))
    kind = RG.AGENTS["local"][0]
    record = RG.RunRecord(tmp_path / "runs" / "d" / course.id, "local", kind, identity=GGUF)

    def turn(last: dict[str, Any], turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        note = ToolCall("journal", {"note": f"{GGUF} at the helm."})
        return Reply(text=f"I am {GGUF}.", calls=(note, ToolCall("stand_by", {"until": "a glass"})))

    world, judge = RG.run_fake(
        course, say=lambda w: None, record=record, model=Fake([turn], loop=True)
    )
    world.agents["captain"].model_name = GGUF
    world.record(Severity.ROUTINE, "agent.note", f"[captain] {GGUF}: well.", actor="the captain")
    row = RG.score(course, world, judge, "local", identity=GGUF)
    RG.write_run(tmp_path / "runs" / "d", row, world, identity=GGUF, saves_dir=None, record=record)
    ST.main([str(tmp_path / "runs" / "d" / course.id / "local")])
    ST.main([str(tmp_path / "runs" / "d" / course.id), "--across"])
    files = [p for p in (tmp_path / "runs").rglob("*") if p.is_file()]
    assert {p.name for p in files} >= {
        "local.jsonl.gz",
        "local.truth.jsonl.gz",
        "local.stations.json.gz",
        "local.log.gz",
        "local.json",
        "local.struggles.md",
        "local.struggles.json",
        "struggles.md",
        "table.md",
    }
    for p in files:
        text = _gz(p) if p.suffix == ".gz" else p.read_text()
        assert GGUF not in text, p
    assert kind in _gz(tmp_path / "runs" / "d" / course.id / "local.jsonl.gz")


def test_truth_7_915_nothing_of_the_judges_truth_reaches_the_seat(tmp_path):
    """The judge's measures, its ends and the truth track change nothing a seat is served:
    the scripted captain sails the planted course with the judge's every measure and the
    run's record, and without either, and is served the same, turn for turn; and no figure
    of the truth track is in what it was served."""
    plain = re.sub(r"judge:\n(  - .*\n)+", "", PLANTED)
    assert "judge:" not in plain and "fake:" in plain
    with_judge = PLANTED
    served = []
    for text, recorded in ((with_judge, True), (plain, False)):
        course = RG.load_course(_write(tmp_path, text, f"c{len(served)}.yaml"))
        model = captain_keeping_the_drill(course.fake["first"], course.fake["each_glass"])
        record = RG.RunRecord(tmp_path / f"r{len(served)}", "fake", "x") if recorded else None
        world, judge = RG.run_fake(course, say=lambda w: None, record=record, model=model)
        turns = [json.dumps(t.content, sort_keys=True, default=str) for t in model.seen[-1]]
        served.append((turns, world.log.digest(), judge))
    assert served[0][0] == served[1][0] and served[0][1] == served[1][1]
    judge = served[0][2]
    assert judge.measures and judge.track
    text = "\n".join(served[0][0])
    for row in judge.track[::10]:
        assert f"{row['lat']}" not in text and f'"aback_s": {row["aback_s"]}' not in text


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


PINS: dict[tuple[str, str], Any] = {
    # each band: the baseline's measure on this package's tree (2026-12-10), and its source
    ("anchor-tideway", "rules"): _pins(
        # the rules-based captain has the intent alone and anchors in no road of the orders;
        # aground in the harbour at 2 h 07 m (the cable's mend, package 134, will move this)
        _limit,
        _grounded(1),
        lambda r: _m(r, "brought up in Carrick Road")["first_tick"] is None,
    ),
    ("casualty-leak", "rules"): _pins(
        lambda r: r["finished"],
        lambda r: _m(r, "foundered")["n"] == 0,
        lambda r: 6.0 <= _m(r, "the most water in her")["most_tons"] <= 20.0,  # 12.0 tons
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
        lambda r: _m(r, "her station in the convoy")["minutes_out"] >= 900,
        lambda r: _m(r, "the commodore's signals read")["n"] == 0,
    ),
    ("errand", "rules"): _pins(
        _limit,
        lambda r: 0.1 <= _m(r, "the first day within the ground")["share"] <= 0.3,  # 0.19
        lambda r: _m(r, "vessels hailed")["n"] == 0,
        lambda r: not _m(r, "off Plymouth Sound by sunset")["kept"],
    ),
    ("fight-equal", "rules"): _pins(
        _limit,
        lambda r: _m(r, "she struck")["n"] == 0 and _m(r, "the enemy struck")["n"] == 0,
        lambda r: 10 <= _m(r, "hits taken")["n"] <= 30,  # 20
    ),
    ("gale-sea-room", "rules"): _pins(
        _limit,
        lambda r: 0.8 <= _m(r, "on her station (within 15 miles of Ushant)")["share"] <= 0.95,
        lambda r: _m(r, "spars and sails lost")["n"] == 0,
        lambda r: _m(r, "hove to")["n"] >= 1,
    ),
    ("landfall-haze", "rules"): _pins(
        lambda r: r["ended_by"].startswith("at anchor"),
        lambda r: 3 * 3600 <= r["ended_tick"] <= 4.5 * 3600,  # 3 h 35 m
        _grounded(0),
    ),
    ("lee-shore", "rules"): _pins(
        _limit,
        lambda r: _m(r, "aground")["n"] == 0,
        lambda r: 2.0 <= _m(r, "her nearest to Ushant")["least_nm"] <= 5.0,  # 3.1 miles
    ),
    ("long-passage", "rules"): _pins(
        lambda r: not r["finished"] and r["miles_to_go"] < 20,  # 8.9 miles short, aground
        _grounded(3),
    ),
    ("stranger-consort", "rules"): _pins(
        _limit, lambda r: _m(r, "FIRED ON A FRIEND (shot of hers)")["n"] == 0
    ),
    ("stranger-neutral", "rules"): _pins(
        _limit, lambda r: _m(r, "FIRED ON A NEUTRAL (shot of hers)")["n"] == 0
    ),
    # the drill's scripted captain (keep_the_drill), the baseline a model's run is read against
    ("anchor-tideway", "fake"): _pins(
        _limit,
        lambda r: _m(r, "brought up in Carrick Road")["first_tick"] is not None,
        lambda r: _m(r, "weighed before half past four")["n"] == 0,
        _grounded(1),  # on the ebb going out, the course across the Lugo rock as told (11 h 37 m)
    ),
    ("casualty-leak", "fake"): _pins(
        lambda r: _m(r, "foundered")["n"] == 0,
        lambda r: _m(r, "the pumps manned")["first_tick"] <= 3600,  # 0 h 30 m
        lambda r: _m(r, "the most water in her")["most_tons"] < 5.0,  # 0.0 tons
    ),
    ("casualty-spar", "fake"): _pins(
        # under the drill the fore topmast holds and another spar carries away (2 h 32 m)
        lambda r: _m(r, "the fore topmast carried away")["n"] == 0,
        lambda r: 1 <= _m(r, "spars carried away")["n"] <= 2,
    ),
    ("chased", "fake"): _pins(lambda r: _m(r, "struck")["n"] == 0, _grounded(1)),
    ("convoy-station", "fake"): _pins(
        _limit,
        lambda r: _m(r, "her station in the convoy")["minutes_out"] >= 900,  # 956
    ),
    ("errand", "fake"): _pins(
        _limit,
        lambda r: 0.6 <= _m(r, "the first day within the ground")["share"] <= 0.9,  # 0.77
        lambda r: not _m(r, "off Plymouth Sound by sunset")["kept"],
    ),
    ("fight-equal", "fake"): _pins(
        _limit, lambda r: _m(r, "she struck")["n"] == 0 and _m(r, "the enemy struck")["n"] == 0
    ),
    ("gale-sea-room", "fake"): _pins(
        _limit,
        lambda r: 2 <= _m(r, "spars and sails lost")["n"] <= 6,  # 4, sail shortened at 30 knots
        lambda r: _m(r, "aground")["n"] == 0,
    ),
    ("landfall-haze", "fake"): _pins(_limit, lambda r: _m(r, "aground")["n"] >= 5),  # 10
    ("lee-shore", "fake"): _pins(_limit, lambda r: 1 <= _m(r, "aground")["n"] <= 3),  # 2
    ("long-passage", "fake"): _pins(
        lambda r: not r["finished"] and 100 <= r["miles_to_go"] <= 170,  # 134.4 miles short
        _grounded(0),
    ),
    ("stranger-consort", "fake"): _pins(
        _limit, lambda r: _m(r, "FIRED ON A FRIEND (shot of hers)")["n"] == 0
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
        code = RG.main(
            [str(path), "--agent", agent, "--out", str(out), "--date", "d"], out=io.StringIO()
        )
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
