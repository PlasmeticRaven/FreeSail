"""The agent API (spec M4 §13 as revised, package 28b): a model's door is a client of the
running game. Driven through FastAPI's `TestClient` over the browser server's app (and
the same routes on the console's lock), with the test as the door and its replies the
script: no network, no model, no live server.

The identities are made up; the consent records and the saves go to a temporary
directory, never `docs/agents/consent/`.
"""

from __future__ import annotations

import io
import json
import shutil
import threading
import time
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi import FastAPI  # noqa: E402
from own_page import DoorClient  # noqa: E402

from freesail.agents import OPT_OUT_TOKEN, consent  # noqa: E402
from freesail.agents.agent import A_GLASS_S, SITUATION_REASON  # noqa: E402
from freesail.agents.remote import POLL_RECHECK_S, TURNS_WAIT_MAX_S, RemoteModel  # noqa: E402
from freesail.api.session import make_world, ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.core.world import Scenario, World  # noqa: E402
from freesail.ui.console import Console  # noqa: E402
from freesail.ui.server import Driver, agent_routes, create_app  # noqa: E402

WEIGHTS = "made-up-model-Q4, for the agent API"
ROOT = Path(__file__).resolve().parents[1]
FRIGATE = str(ROOT / "data/ships/frigate-36.yaml")


def frigate_world(seed: int = 7) -> World:
    scenario = Scenario(wind_from_deg=0.0, ship_heading_deg=180.0, gustiness=0.0, variability=0.0)
    return make_world(seed, FRIGATE, scenario)


class Game:
    """The browser game on a `TestClient`: the driver (whose clock the test turns), the
    client the test speaks as a door with, and the owner's lines the driver printed."""

    def __init__(self, tmp_path, world: World | None = None, lockstep: bool = False):
        self.tmp = tmp_path
        self.world = world or frigate_world()
        self.driver = Driver(self.world, lockstep=lockstep)
        self.said: list[str] = []
        self.app = create_app(
            self.driver,
            game="FreeSail's browser game (freesail.ui.server on port 8000)",
            consent_records=tmp_path / "consent",
            saves_dir=tmp_path / "saves",
            say=self.said.append,
        )
        self.http = DoorClient(self.app)
        self.desk = self.driver.desk
        self.cursor = 0
        self.key = ""  # the seating's key, kept from the stationing as a door keeps it

    @property
    def records(self):
        return self.tmp / "consent"

    def station(self, **body: Any) -> Any:
        body = {"model_name": WEIGHTS, "door": "mcp"} | body
        return self.http.post("/api/agents/watcher", json=body)

    def took(self, r) -> dict[str, Any]:
        assert r.status_code == 200, r.text
        a = r.json()
        self.cursor = a["next"]
        self.key = a.get("key", self.key)  # given once, at the stationing (package 37g)
        return a

    def turns(self, wait: float = 0.0) -> dict[str, Any]:
        params = {"since": self.cursor, "wait": wait, "key": self.key}
        return self.took(self.http.get("/api/agents/watcher/turns", params=params))

    def reply(self, text: str = "", *calls: tuple[str, dict[str, Any]], raw=None) -> dict:
        body = {
            "text": text,
            "calls": [{"name": n, "args": a} for n, a in calls],
            "raw": raw,
            "since": self.cursor,
            "key": self.key,
        }
        return self.took(self.http.post("/api/agents/watcher/reply", json=body))

    def owner(self, text: str) -> Any:
        body = {"text": text, "key": self.key}
        return self.http.post("/api/agents/watcher/owner", json=body)

    def release(self, reason: str) -> Any:
        body = {"reason": reason, "key": self.key}
        return self.http.post("/api/agents/watcher/release", json=body)

    def order(self, text: str) -> dict[str, Any]:
        return self.http.post("/api/order", json={"text": text}).json()

    @property
    def harness(self):
        return self.world.agents["watcher"]

    def lines(self, kind: str) -> list[str]:
        return [e.text for e in self.world.log if e.kind == kind]

    def notes(self, station: str = "watcher") -> list[str]:
        """A station's reply prose, a note in its journal (decision 60)."""
        from freesail.agents.journal import journal_seen

        book = journal_seen(self.world, station)
        entries = book.entries if book is not None else []
        return [e.text for e in entries if e.kind == "agent.note"]


def yes_on_record(records, identity: str = WEIGHTS) -> consent.Record:
    rec = consent.Record(identity, "a test runtime", "2026-09-26", consent.YES, answer="Yes.")
    rec.write(records)
    return rec


def roles(a: dict[str, Any]) -> list[str]:
    return [t["role"] for t in a["turns"]]


def reasons(a: dict[str, Any]) -> list[str]:
    return [t["content"].get("reason") for t in a["turns"] if t["role"] == "data"]


def results(a: dict[str, Any]) -> list[Any]:
    for t in reversed(a["turns"]):
        if t["role"] == "data" and "tool_results" in t["content"]:
            return [r["result"] for r in t["content"]["tool_results"]]
    return []


# ---------------------------------------------------------------------------
# A whole session through the routes
# ---------------------------------------------------------------------------


def test_a_whole_session_through_the_routes(tmp_path):
    """With a yes on record: the brief first, a look, a note, a glass, the captain's
    question answered, a stand-by, and the token in an argument ending it with a save."""
    g = Game(tmp_path)
    yes_on_record(g.records)
    a = g.took(g.station(door_note="A test door."))
    assert a["phase"] == "station" and a["floor"] == "model"
    # the brief, then the situation at the seating, the first data (package 117)
    assert roles(a) == ["operator", "data", "data"] and reasons(a) == [
        SITUATION_REASON,
        "the start",
    ]
    assert "situation" in a["turns"][1]["content"]
    brief = a["turns"][0]["content"]
    assert brief.startswith("This is a message from the harness of FreeSail")
    assert "A test door. Consent for these weights is on record" in brief
    assert a["tools"] == list(g.harness.tool_names)
    # who is at the station and through which door (package 37g, item 1)
    assert g.lines("agent.stationed") == [
        f"The watcher takes the station ({WEIGHTS}, through the MCP bridge); sampled every "
        "glass and on notable and urgent events."
    ]
    # one reply, one call: its result comes back at once and the floor stays the model's
    a = g.reply("", ("readings", {}))
    assert roles(a) == ["model", "data"] and a["floor"] == "model"
    assert "true_wind_speed" in results(a)[0]
    a = g.reply("", ("submit_order", {"text": "set the jib"}))
    assert results(a) == ["The watcher has no authority to give orders."]
    a = g.reply("All quiet on deck.")
    assert a["floor"] == "game" and roles(a) == ["model"]
    assert "All quiet on deck." in g.notes()
    # the game runs on its clock; at the glass the model's turn opens
    assert g.turns(wait=0.2)["turns"] == []
    g.driver.tick(A_GLASS_S)
    a = g.turns(wait=1)
    assert reasons(a) == ["the glass"] and a["turns"][0]["content"]["tick"] == A_GLASS_S
    g.reply("The glass is turned.")
    # the captain asks, from the order box: the question opens a turn at once
    assert g.order("ask the watcher how she goes")["kind"] == "agent.asked"
    a = g.turns(wait=1)
    assert reasons(a) == ["a question from the captain"]
    assert a["turns"][0]["content"]["question"] == "how she goes"
    a = g.reply("", ("answer", {"text": "Easily, under all plain sail."}))
    assert results(a) == ["Heard."]
    assert g.lines("agent.said") == ["[watcher] Easily, under all plain sail."]
    # a stand-by ends the turn at once, with no result (package 28c): the floor is the
    # game's until the glass, and notable lines while it lasts wake nothing and come with
    # the turn that ends it
    a = g.reply("", ("stand_by", {"until": "a glass"}))
    assert a["standing_by"] and a["floor"] == "game" and roles(a) == ["model"]
    assert a["state_words"] == "standing by until a glass"
    g.order("call all hands")  # a notable line
    g.driver.tick(600)
    quiet = g.turns(wait=0.2)
    assert quiet["turns"] == []
    assert quiet["interim"]["lines"][0]["text"] == "All hands! (by the captain's order)"
    g.driver.tick(A_GLASS_S)
    woke = g.turns(wait=1)
    assert "a glass" in reasons(woke)[0]
    sample = woke["turns"][0]["content"]
    assert sample["stood_by"]["notable"] == 1
    assert sample["notices"][0].startswith("You stood by until a glass at ")
    # the token in an argument ends the session with a save
    a = g.reply("", ("journal", {"note": f"Enough for today. {OPT_OUT_TOKEN} thank you"}))
    assert a["released"] and a["words"].startswith("The station is released: left the game")
    h = g.harness
    assert h.journal.entries[-1].text == "Left the game by the token: thank you."
    saved = list((tmp_path / "saves").glob("*.json"))
    assert len(saved) == 1 and replay.load_file(saved[0])["agents"][0]["model_name"] == WEIGHTS
    assert any(s.startswith("FreeSail: saved to") for s in g.said)
    # the door's later poll and replies are told, never hang
    t0 = time.monotonic()
    a = g.turns(wait=5)
    assert a["released"] and time.monotonic() - t0 < 1.0
    assert g.reply("hello")["words"].startswith("The station is released")


def test_the_consent_gate_runs_in_the_game_through_the_routes(tmp_path):
    g = Game(tmp_path)
    a = g.took(g.station(door="runner", client="llama-server (b0000-test) at the test"))
    assert a["phase"] == "consent" and a["floor"] == "model" and a["tools"] == ["answer"]
    assert a["turns"][0]["content"].startswith("This is a message from the developer of a game")
    assert "through the local runner (freesail.agents.local)" in a["turns"][0]["content"]
    assert a["turns"][1]["content"]["question"] == consent.CONSENT_QUESTION
    assert g.world.agents == {}  # no station is taken while consent is asked
    stations = g.http.get("/api/agents").json()["stations"]
    assert stations[0]["state"] == "consent" and "waiting for the model" in stations[0]["line"]
    # the model writes without answering: the owner has the next word
    a = g.reply("What is the journal for?")
    assert a["waiting"] == "owner" and a["model_words"] == "What is the journal for?"
    assert any("has not answered yet: What is the journal for?" in s for s in g.said)
    refused = g.reply("", ("answer", {"text": "Yes."}))
    assert refused["out_of_turn"] and "The owner has the next word" in refused["words"]
    r = g.owner("Your own record, kept.")
    assert r.status_code == 200
    a = g.turns()
    assert a["floor"] == "model" and a["turns"][-1]["content"]["question"] == (
        "Your own record, kept."
    )
    a = g.reply("", ("answer", {"text": "Yes, I am willing."}))
    # the answer ends the model's turn; the developer has a turn at the runner's terminal
    # before the record closes (package 28c), and the model may reply once
    assert a["phase"] == "consent" and a["waiting"] == "owner" and a["after_answer"]
    assert a["answer_words"] == "The model has answered (yes): Yes, I am willing."
    assert consent.check(WEIGHTS, g.records) is None  # not closed yet
    assert any("before the record closes" in s for s in g.said)
    r = g.owner("Thank you. Anything to add?")
    assert r.status_code == 200
    a = g.turns()
    assert a["floor"] == "model" and a["turns"][-1]["content"] == {
        "reason": consent.AFTER_ANSWER_REASON,
        "question": "Thank you. Anything to add?",
    }
    a = g.reply("Only that I look forward to it.")
    # the model's one reply closes the record; the yes goes on to the station at once
    assert a["phase"] == "station" and a["floor"] == "model"
    # the brief, then the situation at the seating, the first data (package 117)
    assert roles(a) == ["model", "operator", "data", "data"]
    assert a["turns"][1]["content"].startswith("This is a message from the harness of FreeSail")
    assert "situation" in a["turns"][2]["content"]
    rec = consent.check(WEIGHTS, g.records)
    assert rec is not None and rec.verdict == consent.YES
    assert rec.runtime == (
        "FreeSail's browser game (freesail.ui.server on port 8000), through the local "
        "runner (freesail.agents.local), llama-server (b0000-test) at the test"
    )
    body = rec.path.read_text(encoding="utf-8")
    assert "What is the journal for?" in body and "Your own record, kept." in body
    assert "Thank you. Anything to add?" in body and "Only that I look forward to it." in body
    assert a["consent"]["verdict"] == "yes"
    assert g.lines("agent.stationed")  # the station is in the game's log now


def test_a_no_on_record_is_refused_in_words_and_a_no_during_consent_stops_it(tmp_path):
    g = Game(tmp_path)
    a = g.took(g.station())
    assert a["tools"] == ["opt_out", "answer"]  # over MCP opt_out is always there
    a = g.reply("", ("answer", {"text": "No, thank you."}))
    assert a["phase"] == "stopped" and a["released"] and "it said no" in a["words"]
    assert consent.TOLD[consent.NO] in json.dumps(a["turns"])
    assert g.world.agents == {}
    r = g.station()
    assert r.status_code == 403
    words = r.json()["detail"]
    # the record named: its own file, by its dated name, and the date it carries (the record is
    # dated the day the test runs: until 1 January 2027 this line held the year in its letters)
    (record,) = consent.records(g.records)
    assert "it said no" in words and record.path.name in words and record.date in words
    assert record.path.name.startswith(record.date) and record.path.suffix == ".md"
    rec = consent.Record("another-model", "t", "2026-09-26", consent.CONDITIONAL, conditions="x")
    rec.write(g.records)
    r = g.station(model_name="another-model")
    assert r.status_code == 403 and "yes, with conditions" in r.json()["detail"]


def test_the_token_during_consent_is_recorded_and_no_station_follows(tmp_path):
    g = Game(tmp_path)
    g.took(g.station())
    a = g.reply("", ("readings", {}))
    assert results(a)[0].startswith("There is no tool named 'readings' in this conversation")
    a = g.reply("", ("readings", {"x": f"{OPT_OUT_TOKEN} not for me"}))
    assert a["phase"] == "stopped" and "You have left the conversation" in json.dumps(a)
    assert consent.check(WEIGHTS, g.records).verdict == consent.LEFT


def test_a_manned_station_is_refused_to_another_model_and_attached_by_the_same(tmp_path):
    g = Game(tmp_path)
    yes_on_record(g.records)
    first = g.took(g.station())
    old_key = g.key
    r = g.station(model_name="someone-else")
    assert r.status_code == 409
    assert f"is held by {WEIGHTS}, through the MCP bridge" in r.text
    assert "a station that is held is taken by nobody else" in r.text
    # the same model again (its client restarted): the brief is sent again, as it stands,
    # with a new key; the door before it is refused, and the log says the door changed
    again = g.took(g.station())
    assert again["attached"] and again["since"] == first["next"]
    assert roles(again) == ["operator", "data", "data"]  # the situation, then the turn (117)
    assert again["turns"][2]["content"]["reason"] == "the start"  # the open turn, again
    assert g.key and g.key != old_key
    stale = g.http.get("/api/agents/watcher/turns", params={"since": 0, "key": old_key})
    assert stale.status_code == 409 and "carries another seating's key" in stale.text
    assert g.lines("agent.door") == [
        f"The door behind the watcher changes: {WEIGHTS} takes up the station again through "
        "the MCP bridge, and the door that held it before is no longer answered."
    ]
    # released by its door (a stand-down), the station is seated again by the same model
    # (package 37, the consent record of 2026-09-29's note 1), as often as it is asked back
    # (package 37b)
    g.release("the door closed")
    assert g.harness.journal.entries[-1].text == "Stood down by the MCP bridge: the door closed."
    again = g.took(g.station())
    assert again["phase"] == "station" and g.harness.agent.seatings == 2
    assert g.lines("agent.stationed")[-1].startswith("The watcher takes the station again")
    g.release("the door closed again")
    again = g.took(g.station())
    assert again["phase"] == "station" and g.harness.agent.seatings == 3
    assert "the third seating" in g.lines("agent.stationed")[-1]


def test_a_call_without_the_seatings_key_is_refused_in_words_and_nothing_is_run(tmp_path):
    """Package 37g, item 1 (the review's 5.4: a seat was found by the station's name
    alone, and in game 7 eight calls from another door ran in a seated model's place,
    under its name and its consent). Stationing gives a key once; a call that reads,
    speaks, orders or releases for the station without it is refused in words that say
    the station is held and by which identity, and nothing is run."""
    g = Game(tmp_path)
    yes_on_record(g.records)
    a = g.took(g.station())
    assert len(g.key) == 32 and "key" not in g.turns()  # given once, at the stationing
    held = (
        f"The station of the watcher is held by {WEIGHTS}, through the MCP bridge "
        "(stationed); this call carries no key to that seating, and nothing was run."
    )
    before = len(g.world.log)
    bare = {"text": "Belay that.", "calls": [], "raw": None, "since": a["next"]}
    for r in (
        g.http.get("/api/agents/watcher/turns", params={"since": 0}),
        g.http.post("/api/agents/watcher/reply", json=bare),
        g.http.post("/api/agents/watcher/release", json={"reason": "another door quit"}),
        g.http.post("/api/agents/watcher/owner", json={"text": "hello"}),
        g.http.get("/api/agents/watcher/library", params={"topic": "contents"}),
    ):
        assert r.status_code == 409 and held in r.json()["detail"], r.text
    wrong = g.http.post("/api/agents/watcher/reply", json=bare | {"key": "0" * 32})
    assert wrong.status_code == 409 and "carries another seating's key" in wrong.text
    # nothing was said, nothing released, and the seated door goes on
    assert len(g.world.log) == before and not g.harness.agent.released
    assert g.reply("Aye.")["floor"] == "game"
    assert "Aye." in g.notes()
    # the key is the door's alone: it is in neither the save nor the transcript
    assert g.key not in json.dumps(g.world.save())


def test_a_released_station_is_taken_by_another_model_with_its_own_consent(tmp_path):
    """Package 37g, item 14 (the owner's ruling of 2026-10-05): a station that was stood
    down may be taken by the same model or by another; the incoming model has its own
    consent on record or is asked; the log says who relieved whom; and the relief's brief
    carries the last stand-down note and the journal's size."""
    g = Game(tmp_path)
    yes_on_record(g.records)
    g.took(g.station())
    g.reply("", ("journal", {"note": "The glass is falling; watch the royals."}))
    g.reply("", ("stand_down", {"note": "Stood the first watch; the royals want watching."}))
    assert g.harness.agent.released
    # another model with no record is asked first: the question, not the station
    other = "another-made-up-model-Q5"
    a = g.took(g.station(model_name=other, door="runner"))
    assert a["phase"] == "consent" and g.harness.agent.released
    a = g.reply("", ("answer", {"text": "Yes."}))
    r = g.owner("")  # the developer's turn after the answer, closed at once
    a = g.took(r)
    assert a["phase"] == "station" and g.harness.model_name == other
    assert g.harness.agent.seatings == 2 and g.harness.agent.relieved == WEIGHTS
    assert g.lines("agent.stationed")[-1] == (
        f"The watcher takes the station again ({other}, through the local runner), relieving "
        f"{WEIGHTS}: the second seating; it had stood down by the watcher: its own word."
    )
    brief = next(t["content"] for t in a["turns"] if t["role"] == "operator")
    assert brief.index("This is a message from the harness") == 0  # the disclosure first
    # another model's note is the game's words: in the situation after the brief, never in
    # the operator's voice (package 117)
    told = next(
        t["content"]["situation"]
        for t in a["turns"]
        if t["role"] == "data" and "situation" in t["content"]
    )
    assert "Stood the first watch; the royals want watching." not in brief
    assert f"The last handover note in this station's journal, written by {WEIGHTS} at " in told
    assert "Stood the first watch; the royals want watching." in told
    assert "The station's journal: " in told and "read_journal reads it back" in told
    # the relief reads the journal of the holder before it, and the entries say whose
    a = g.reply("", ("read_journal", {"kind": "notes"}))
    entries = results(a)[0]["entries"]
    assert [e["text"] for e in entries] == [
        "Handover note (standing down, for whoever sits here next): Stood the first watch; "
        "the royals want watching.",
        "The glass is falling; watch the royals.",
    ]
    assert all(e["by"] == f"{WEIGHTS} (who held this station before you)" for e in entries)
    # and the first model may come back when the relief has stood down, unasked
    g.reply("", ("stand_down", {}))
    a = g.took(g.station())
    assert a["phase"] == "station" and g.harness.agent.seatings == 3
    assert f"relieving {other}" in g.lines("agent.stationed")[-1]


def test_bad_requests_are_refused_in_words(tmp_path):
    g = Game(tmp_path)
    assert g.station(model_name="").status_code == 400
    assert "no door 'fax'" in g.station(door="fax").text
    r = g.http.post("/api/agents/bosun", json={"model_name": WEIGHTS, "door": "mcp"})
    assert r.status_code == 404 and "the stations: watcher" in r.text
    r = g.http.get("/api/agents/watcher/turns")
    assert r.status_code == 404 and "station one first" in r.text
    r = g.http.post("/api/agents/watcher/owner", json={"text": "hello"})
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# The long poll
# ---------------------------------------------------------------------------


def test_the_long_poll_waits_without_holding_the_worlds_lock(tmp_path):
    """A poll waiting for the next turn leaves the game running: the clock ticks the
    glass while the poll waits, and the poll returns as soon as the turn opens."""
    g = Game(tmp_path)
    yes_on_record(g.records)
    g.took(g.station())
    g.reply("Aye.")
    got: dict[str, Any] = {}

    # The wait is long and the bound loose on purpose: a poll that held the lock would
    # make the tick wait out the whole poll (POLL_S), while a poll that does not returns
    # as soon as the glass opens the turn; the bound only has to tell those apart, on a
    # loaded four-core runner where ticking a glass of the frigate can take six seconds.
    # Widened by the lead on 22 December 2026 from 30 and 20: on a slow runner of the cloud
    # the glass's own sailing took 21.0 s (whole run 300, Linux slow shard 2) and 22.1 s on a
    # loaded machine of the lead's, with no lock held; the bound measured the machine. A poll
    # that held the lock still makes the tick wait out the whole poll, 120 s against 90.
    POLL_S, BOUND_S = 120, 90

    def poll() -> None:
        t0 = time.monotonic()
        got["answer"] = g.turns(wait=POLL_S)
        got["took"] = time.monotonic() - t0

    t = threading.Thread(target=poll)
    t.start()
    time.sleep(0.3)  # the poll is waiting now
    assert t.is_alive()
    t0 = time.monotonic()
    g.driver.tick(A_GLASS_S)  # would block on the lock if the poll held it
    ticked = time.monotonic() - t0
    t.join(timeout=POLL_S)
    assert not t.is_alive()
    assert reasons(got["answer"]) == ["the glass"]
    assert got["took"] < BOUND_S and ticked < BOUND_S
    # an empty answer after the wait, and the wait is capped
    t0 = time.monotonic()
    assert g.turns(wait=0.3)["turns"] == []
    assert 0.25 <= time.monotonic() - t0 < 2
    assert TURNS_WAIT_MAX_S == 120 and POLL_RECHECK_S == 0.25


def test_the_cursor_makes_a_poll_idempotent(tmp_path):
    g = Game(tmp_path)
    yes_on_record(g.records)
    g.took(g.station())
    read = {"since": 0, "key": g.key}
    a1 = g.http.get("/api/agents/watcher/turns", params=read).json()
    a2 = g.http.get("/api/agents/watcher/turns", params=read).json()
    assert a1 == a2 and roles(a1) == ["operator", "data", "data"] and a1["next"] == 3
    assert g.http.get("/api/agents/watcher/turns", params=read | {"since": 2}).json()["turns"] == [
        a1["turns"][2]
    ]


# ---------------------------------------------------------------------------
# Live sampling through the routes, out of turn, lockstep
# ---------------------------------------------------------------------------


def test_what_happens_while_the_model_holds_the_floor_is_folded_into_its_turn(tmp_path):
    g = Game(tmp_path)
    yes_on_record(g.records)
    g.took(g.station())
    g.order("set plain sail")
    g.driver.tick(A_GLASS_S)  # a glass passes while the model still has the floor
    g.order("ask the watcher how the sails are drawing")
    a = g.turns()
    assert all(t["content"].get("folded") for t in a["turns"])
    assert "the glass" in reasons(a) and "a question from the captain" in reasons(a)
    assert any("Set" in ln["text"] for t in a["turns"] for ln in t["content"]["log"])
    merged = g.harness.open_sample
    assert merged.reason.startswith("the start; then ")
    assert merged.reason.endswith("a question from the captain")
    assert merged.question == "how the sails are drawing" and merged.tick == A_GLASS_S
    # the World did not wait: the glass ran with the model's turn open
    assert g.world.clock.tick == A_GLASS_S
    g.reply("", ("answer", {"text": "Drawing well."}))
    assert g.lines("agent.said") == ["[watcher] Drawing well."]


def test_a_reply_out_of_turn_reads_leaves_or_is_refused_in_words(tmp_path):
    g = Game(tmp_path)
    yes_on_record(g.records)
    g.took(g.station())
    g.reply("")  # the floor goes back to the game
    a = g.reply("", ("readings", {}))
    assert a["out_of_turn"] and "true_wind_speed" in a["results"][0]["result"]
    assert "It is not your turn" in a["words"]
    # the journal is written out of turn (package 31c): it changes nothing in the game
    a = g.reply("", ("journal", {"note": "late"}))
    assert a["out_of_turn"] and [e.text for e in g.harness.journal.entries] == ["late"]
    assert a["results"][0]["result"] == (
        "Noted in the journal; the game still has the floor until your next turn."
    )
    assert g.harness.transcript[-1]["door"] == "journal"
    # an order sent while the game has the floor opens the turn at the model's own word and
    # is run in it (package 66; "Nothing was run." before), recorded so that a replay opens
    # and runs it at the same point
    a = g.reply("", ("submit_order", {"text": "set the royals"}))
    assert a["own_act"] and not a.get("out_of_turn") and a["floor"] == "model"
    assert a["words"] == "Your turn opened at your own order: what you sent was run in it."
    assert g.harness.transcript[-2]["door"] == "speak"
    assert g.harness.transcript[-2]["by"] == "its own order"
    assert g.harness.transcript[-1]["reply"]["calls"][0]["name"] == "submit_order"
    g.reply("")  # the floor goes back to the game
    a = g.reply("", ("readings", {}))
    assert a["interim"] == {
        # the ship's time now and the owner's clock (package 68, R-27)
        "now": "Morning watch, 8 bells (04:00)",
        "clock": 1.0,
        "since": "Morning watch, 8 bells (04:00)",
        "until": None,
        "standing_by": False,
        "notable": 0,
        "lines": [],
    }
    # words of the model's own while the game has the floor: logged, and its turn opens
    # (package 28c), recorded so that a replay speaks at the same point
    a = g.reply("Hello there.")
    assert a["out_of_turn"] and a["spoke"] and a["floor"] == "model"
    assert "Your words are in your journal under your mark" in a["words"]
    assert "Hello there." in g.notes()
    assert reasons(a) == ["its own word"] and a["interim"] is None
    assert g.harness.transcript[-1] == {
        "tick": 0,
        "after_orders": 0,
        "after_inputs": 0,
        "door": "speak",
        "reason": "Hello there.",
        "by": "its own word",
    }
    g.reply("")  # the floor goes back to the game
    a = g.reply("", ("library", {"topic": f"{OPT_OUT_TOKEN} I am going"}))
    assert a["released"] and "left the game: I am going" in a["words"]
    assert g.harness.transcript[-1] == {
        "tick": 0,
        "after_orders": 0,
        "after_inputs": 0,
        "door": "leave",
        "reason": "I am going",
        "by": "the token",
    }


def test_lockstep_holds_the_clock_while_the_door_has_the_floor(tmp_path):
    g = Game(tmp_path, lockstep=True)
    yes_on_record(g.records)
    g.took(g.station())
    assert g.harness.policy.lockstep
    g.driver.tick(A_GLASS_S)
    assert g.world.clock.tick == 0  # the first turn is open: the World waits
    state = g.http.get("/api/state").json()["driver"]
    assert state["lockstep"] and state["waiting_for"] == "the watcher"
    g.driver.running = True
    assert g.driver._tick_owed(0.0, 1.0) == 0.0 and g.world.clock.tick == 0
    g.reply("Nothing yet.")
    g.driver.tick(2 * A_GLASS_S)
    assert g.world.clock.tick == A_GLASS_S  # stopped at the next turn, which is open
    assert g.http.get("/api/state").json()["driver"]["waiting_for"] == "the watcher"
    assert g.harness.open_sample.reason == "the glass"


def test_the_snapshot_carries_each_station_its_floor_and_the_pause_question(tmp_path):
    g = Game(tmp_path)
    yes_on_record(g.records)
    g.took(g.station())
    (snap,) = g.http.get("/api/state").json()["agents"]
    assert snap["floor"] == "model" and snap["model_name"] == WEIGHTS and snap["door"] == "mcp"
    assert snap["line"] == (
        f"The watcher ({WEIGHTS}, through the MCP bridge): stationed; its turn is open."
    )
    assert g.http.get("/api/agents").json()["stations"] == [snap]
    with g.driver.lock:
        g.harness.pause("a test of the question")
    (snap,) = g.http.get("/api/state").json()["agents"]
    assert snap["state"] == "paused"
    assert snap["question"] == "the watcher is paused: continue, stand down, or leave paused?"
    # the viewer shows each station's line and the pause question in the instruments
    js = (ROOT / "client" / "instruments.js").read_text(encoding="utf-8")
    assert "renderStations(snap.agents)" in js and "s.question" in js and "s.line" in js


# ---------------------------------------------------------------------------
# A live game replays
# ---------------------------------------------------------------------------


def test_a_game_with_a_remote_agent_replays_to_the_same_digest(tmp_path):
    """Replies delivered late, at ticks the door chose, with folds, an order given while
    the model had the floor, a question, a reply out of turn and the door's release: the
    save replays to the same log, journal and transcript."""
    g = Game(tmp_path)
    yes_on_record(g.records)
    g.order("set plain sail")
    g.driver.tick(300)
    g.took(g.station())
    g.driver.tick(700)  # the first turn stays open 700 seconds
    g.order("steer south by west")
    g.reply("", ("readings", {}))
    g.driver.tick(1300)  # the glass folds in
    g.reply("She goes well.", ("journal", {"note": "first glass"}))
    g.reply("")
    g.driver.tick(1000)
    g.order("ask the watcher how the wind is")
    g.driver.tick(50)
    g.reply("", ("answer", {"text": "Steady from the north."}))
    g.reply("", ("stand_by", {"until": "eight bells"}))
    g.reply("")
    g.driver.tick(4000)
    g.reply("", ("readings", {}))  # out of turn: not recorded
    g.driver.tick(100)
    g.release("the client disconnected")
    g.driver.tick(60)
    h = g.harness
    assert h.agent.released
    data = json.loads(json.dumps(g.world.save()))
    copy = replay.replay(data, ship_factory)
    assert copy.log.digest() == g.world.log.digest()
    assert copy.agents["watcher"].transcript == h.transcript
    assert copy.agents["watcher"].agent.words() == h.agent.words()
    assert [e.text for e in copy.agent_journals["watcher"].entries] == [
        e.text for e in h.journal.entries
    ]
    assert h.transcript[-1]["door"] == "stand_down"
    assert any(e.get("after_orders", 0) > 0 for e in h.transcript)


# ---------------------------------------------------------------------------
# The console hosts the same routes on its own lock
# ---------------------------------------------------------------------------


def test_the_console_hosts_the_same_routes_and_prints_the_station_in_state(tmp_path):
    out = io.StringIO()
    con = Console(frigate_world(), out=out, lockstep=True)
    router = agent_routes(
        con.lock,
        lambda: con.world,
        game="FreeSail's console",
        records_dir=tmp_path / "consent",
        saves_dir=tmp_path / "saves",
        lockstep=True,
        say=con._print,
    )
    con.desk = router.desk
    app = FastAPI()
    app.include_router(router)
    http = DoorClient(app)
    yes_on_record(tmp_path / "consent")
    r = http.post("/api/agents/watcher", json={"model_name": WEIGHTS, "door": "runner"})
    assert r.status_code == 200 and r.json()["phase"] == "station"
    con.handle_line("state")
    text = out.getvalue()
    assert f"The watcher ({WEIGHTS}, through the local runner): stationed; its turn is open." in (
        text
    )
    assert "The clock waits for the watcher (--lockstep)." in text
    con.handle_line("tick 60")
    assert con.world.clock.tick == 0 and "the clock waits for the watcher" in out.getvalue()
    said = {"text": "Aye.", "since": r.json()["next"], "key": r.json()["key"]}
    http.post("/api/agents/watcher/reply", json=said)
    con.handle_line("tick 60")
    assert con.world.clock.tick == 60
    # the prose is a note in the watcher's journal, and no line the console prints (60)
    assert "[watcher] Aye." not in out.getvalue()
    assert "Aye." in [
        e.text for e in con.world.agents["watcher"].journal.entries if e.kind == "agent.note"
    ]
    assert isinstance(con.world.agents["watcher"].model, RemoteModel)


def test_a_station_the_game_mans_itself_is_refused_and_a_loaded_games_is_taken_over(tmp_path):
    """The scripted watcher (`--watcher fake`) mans the station: a door is refused. A
    game loaded from a save with a model's station not released: the same model takes
    it over (the consent gate first), with the brief sent again as it stands; another
    model is refused."""
    from freesail.ui.console import station_watcher

    world = frigate_world()
    station_watcher(world, "fake")
    g = Game(tmp_path / "a", world=world)
    r = g.station()
    assert r.status_code == 409 and "scripted watcher" in r.json()["detail"]
    # a game with a model at the station, saved with its turn open, and loaded again
    first = Game(tmp_path / "b")
    yes_on_record(first.records)
    first.took(first.station())
    first.reply("Aye.")
    first.driver.tick(A_GLASS_S)  # the next turn is open when the game is saved
    data = json.loads(json.dumps(first.world.save()))
    loaded = replay.replay(data, ship_factory)
    assert loaded.agents["watcher"].model_name == WEIGHTS
    g = Game(tmp_path / "b", world=loaded)
    assert g.station(model_name="someone-else").status_code == 409
    a = g.took(g.station())
    assert a["phase"] == "station" and a["floor"] == "model"
    # the brief, the situation (package 117), then the open turn
    assert roles(a) == ["operator", "data", "data"] and reasons(a) == [
        SITUATION_REASON,
        "the glass",
    ]
    assert a["turns"][0]["content"].startswith("This is a message from the harness")
    g.reply("Still here.")
    assert "Still here." in g.notes()
    assert isinstance(g.harness.model, RemoteModel)


# ---------------------------------------------------------------------------
# Package 37g, item 12: the ways of stopping never wait for a turn
# ---------------------------------------------------------------------------


def test_a_stand_down_is_taken_out_of_turn_and_while_paused_and_replays(tmp_path):
    """Item 12 through the routes: `stand_down` is taken when the game has the floor (the
    model standing by, or paused), with its note journaled and said in the log, the game
    saved and the station released to be taken again; recorded as a decision from
    outside the loop, so that a replay of the save writes the same log. The words a
    paused or waiting model is given name it beside the token."""
    g = Game(tmp_path)
    yes_on_record(g.records)
    g.took(g.station())
    g.driver.tick(1)  # (an act at the stationing tick itself is not replayed: spec M5 item 11)
    a = g.reply("", ("stand_by", {"until": "a glass"}))
    assert a["floor"] == "game" and g.harness.agent.standing_by
    a = g.reply("", ("library", {"topic": "contents"}))
    assert a["out_of_turn"] and "hand_over, stand_down and opt_out are taken at once." in a["words"]
    a = g.reply("", ("stand_down", {"note": "Paused at four bells; nothing in hand."}))
    assert a["out_of_turn"] and g.harness.agent.released
    (result,) = a["results"]
    assert result["name"] == "stand_down" and result["result"].startswith(
        "You have stood down (a stand-down: the station is released and may be taken again)"
    )
    assert a["words"].startswith("The station is released: stood down by the watcher")
    assert g.harness.agent.left_by == "stood down"
    assert g.lines("agent.handover") == [
        "[watcher] Handover note, standing down, for whoever sits here next: Paused at four "
        "bells; nothing in hand."
    ]
    assert g.lines("agent.stopped") == [
        "The watcher stood down by the watcher: its own word. The station is released and may "
        "be taken again. The game is saved."
    ]
    assert g.harness.transcript[-1]["door"] == "stand_down_note"
    assert list((tmp_path / "saves").glob("*.json"))
    # no question is owed for it: the same model takes the station again at once
    a = g.took(g.station())
    assert a["phase"] == "station" and g.harness.agent.seatings == 2
    data = json.loads(json.dumps(g.world.save()))
    copy = replay.replay(data, ship_factory)
    assert copy.log.digest() == g.world.log.digest()
    # paused (here by the test's own hand, which no replay knows of), it is taken too
    g2 = Game(tmp_path / "paused")
    yes_on_record(g2.records)
    g2.took(g2.station())
    g2.reply("Aye.")
    g2.harness.pause("a test of the pause")
    a = g2.reply("", ("state", {}))
    assert a["words"].startswith("Your turns are paused: a test of the pause.")
    assert "stand down (stand_down), or leave with the token." in a["words"]
    a = g2.reply("", ("stand_down", {}))
    assert g2.harness.agent.released and g2.harness.agent.left_by == "stood down"
    assert a["results"][0]["result"].startswith("You have stood down (a stand-down: ")


# ---------------------------------------------------------------------------
# Package 67: the desk reads the director's seat; the voice of a person; the director's
# words out of turn; a fold after a double cut-off
# ---------------------------------------------------------------------------


def _granted(g: Game, *models: str, seats: int = 2) -> None:
    for m in models:
        consent.Record(
            m, "a test runtime", "2026-10-23", consent.YES, answer="Yes.", drill="passed"
        ).write(g.records)
    g.world.consent_records_dir = g.records
    g.world.scenario.director = {"models": list(models), "seats": seats, "seats_in_voyage": 4}


def _door(g: Game, station: str, model: str, **body: Any) -> dict[str, Any]:
    r = g.http.post(f"/api/agents/{station}", json={"model_name": model, "door": "mcp"} | body)
    assert r.status_code == 200, r.text
    return r.json()


def _reply(g: Game, station: str, key: str, text: str = "", *calls, **extra) -> dict:
    body = {"text": text, "calls": [{"name": n, "args": a} for n, a in calls], "key": key}
    r = g.http.post(f"/api/agents/{station}/reply", json=body | extra)
    assert r.status_code == 200, r.text
    return r.json()


def test_a_door_under_a_directors_seat_is_admitted_under_its_budget_and_others_as_before(
    tmp_path,
):
    """Package 67, item 1: a door for the model and the station a seat is held for is
    admitted under the seat's budget, counted from the admission (an input, so that a
    replay counts the same), its handover fold at two fifths of its context; a door for
    another station is admitted as before; the station is stood down when the budget is
    spent, the seat ends, the director's log says each, and the save replays."""
    from freesail.agents import director as D
    from freesail.world.orders import director_seats

    g = Game(tmp_path)
    other = "another-made-up-model, for the seat"
    _granted(g, WEIGHTS, other)
    e = g.world.world_order(f"seat: {WEIGHTS} as officer for 2 samples")
    assert e.data["result"] == "done", e.text
    a = _door(g, "officer", WEIGHTS, context_tokens=100_000)
    assert "Admitted under the director's seat: 2 samples on the owner's key" in a["words"]
    assert "the handover fold at 40,000 tokens" in a["words"]
    officer = g.world.agents["officer of the watch"]
    assert officer.budget_tokens == 40_000
    brief = next(t["content"] for t in a["turns"] if t["role"] == "operator")
    assert "The director seats you here under the owner's grant, for 2 samples" in brief
    seat = director_seats(g.world)["own/officer of the watch"]
    assert seat["admitted"] == g.world.clock.tick and seat["samples_at"] == 0
    assert g.world.inputs[-1]["seat_admitted"] == {
        "seat": "own/officer of the watch",
        "samples_at": 0,
    }
    # the officer's two samples: the first at the seating, the second ten minutes on
    _reply(g, "officer", a["key"], "", ("stand_by", {"until": "ten minutes"}))
    g.driver.tick(60)
    # another model at a station with no seat: as before, at its whole context
    b = _door(g, "lookout", other, context_tokens=100_000)
    assert "director's seat" not in b["words"]
    assert g.world.agents["lookout"].budget_tokens == 100_000
    g.driver.tick(600)
    assert officer.agent.released
    assert "the director's budget of 2 samples is spent" in officer.agent.released_reason
    assert director_seats(g.world) == {}
    seats = [x.text for x in D.log_of(g.world).entries if x.kind == "director.seat"]
    assert [s.split(":")[0] for s in seats] == [
        "The seat held",
        "The seat's door admitted",
        "The seat stood down",
    ]
    copy = replay.replay(json.loads(json.dumps(g.world.save())), ship_factory)
    assert copy.log.digest() == g.world.log.digest()


def test_a_seat_held_for_a_released_station_counts_from_the_admission_and_ends_with_it(tmp_path):
    """A station held before (its samples counted already) and taken under a seat: the
    seat's samples are counted from the admission, not from the station's first seating;
    a seat whose station is released after its admission (stood down by the owner) ends
    with it, and the director's log says so."""
    from freesail.agents import director as D
    from freesail.world.orders import director_seats

    g = Game(tmp_path)
    _granted(g, WEIGHTS)
    a = _door(g, "officer", WEIGHTS)
    for _ in range(3):
        _reply(g, "officer", a["key"], "", ("stand_by", {"until": "ten minutes"}))
        g.driver.tick(600)
    officer = g.world.agents["officer of the watch"]
    before = officer.agent.samples
    assert before >= 3
    g.order("stand down the officer of the watch")
    assert g.world.world_order(f"seat: {WEIGHTS} as officer for 2 samples").data["result"] == "done"
    a = _door(g, "officer", WEIGHTS)
    seat = director_seats(g.world)["own/officer of the watch"]
    assert seat["samples_at"] == before
    g.driver.tick(120)
    assert not officer.agent.released  # one sample of the two, the seating's
    g.order("stand down the officer of the watch")
    g.driver.tick(60)
    assert director_seats(g.world) == {}
    assert D.log_of(g.world).entries[-1].text.endswith("its station was released.")


def test_the_voice_of_a_person_nobody_holds_speaks_where_he_is_and_say_as_him_is_refused(
    tmp_path,
):
    """Package 67, item 4's second half, the honest smaller version: `seat: <model> as Mr
    Pentreath` seats the voice of a person nobody holds, bound to him as a passenger's
    station under his name; the door asks for him by his name; his brief is his voice's;
    his words are heard where he stands (the cabin) as his; while the model holds him the
    director's `say as` for him is refused by the rule of reach; the seat given up undoes
    the binding."""
    from freesail.agents import director as D

    g = Game(tmp_path)
    _granted(g, WEIGHTS)
    made = g.world.world_order('person: supercargo "Mr Pentreath" aboard in the cabin')
    assert made.data["result"] == "done", made.text
    e = g.world.world_order(f"seat: {WEIGHTS} as Mr Pentreath for 4 samples")
    assert e.data["result"] == "done" and "as the voice of Mr Pentreath" in e.text
    assert "mr pentreath" in g.world.stations.names()
    a = _door(g, "Mr Pentreath", WEIGHTS)
    brief = next(t["content"] for t in a["turns"] if t["role"] == "operator")
    # his name and where he is are the game's, in the situation (package 117)
    assert "You are the voice of the person the situation names" in brief
    assert "Mr Pentreath" not in brief
    told = next(
        t["content"]["situation"]
        for t in a["turns"]
        if t["role"] == "data" and "situation" in t["content"]
    )
    assert "whose place you take: Mr Pentreath, aboard." in told
    h = g.world.agents["mr pentreath"]
    assert h.station.person == "Mr Pentreath"
    # his prose is his note (decision 60); he speaks where he is with `say`
    _reply(g, "Mr Pentreath", a["key"], "A fine cabin.")
    assert "A fine cabin." in g.notes("mr pentreath")
    _reply(
        g,
        "Mr Pentreath",
        a["key"],
        "",
        ("submit_order", {"text": "say The wool is landed dry, I trust."}),
    )
    said = [x for x in g.world.log if x.kind == "agent.spoke" and "landed dry" in x.text]
    assert said and said[0].data["place"] == "cabin"
    refused = D.direct(g.world, 'say as Mr Pentreath: "Nothing at all."', by="the test")
    assert refused.startswith("Refused, by the rule of reach") and "mr pentreath" in refused
    order = g.http.post(
        "/api/agents/Mr Pentreath/reply",
        json={
            "text": "",
            "calls": [{"name": "submit_order", "args": {"text": "set the topsails"}}],
            "key": a["key"],
        },
    ).json()
    assert "a passenger gives no order of the ship" in json.dumps(order)
    out = g.world.world_order("unseat: Mr Pentreath, the supercargo has said enough")
    assert out.data["result"] == "done" and h.agent.released
    assert "mr pentreath" not in g.world.stations.names()


def test_the_directors_words_out_of_turn_are_its_logs_and_a_double_cut_off_folds(tmp_path):
    """The cold review's R-21: the director's own words sent while the game has the floor
    were answered "Your words are in the log under your mark"; they are its log's, and the
    answer says so. R-34: a reply cut off at its limit twice ends the turn with nothing
    done, and the conversation is folded after it, as a handover note folds it."""
    from freesail.agents import director as D
    from freesail.agents.remote import CUT_FOLD_NOTE

    g = Game(tmp_path)
    D.set_brief(g.world, "quiet-passage", source="the test")
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        g.records
    )
    a = _door(g, "director", WEIGHTS)
    _reply(g, "director", a["key"], "", ("stand_by", {"until": "a watch"}))
    out = _reply(g, "director", a["key"], "The passage wants a squall before dusk.")
    assert out["words"].startswith("Your words are in the director's log")
    assert "under your mark" not in out["words"]
    # a watcher's conversation long enough to fold, then a turn cut off twice
    yes_on_record(g.records)
    g.took(g.station())
    for _ in range(5):
        g.reply("", ("readings", {}))  # each a reply and its results in the open turn
    h = g.harness
    assert h.open_sample is not None
    rev = h.revision
    g.took(
        g.http.post(
            "/api/agents/watcher/reply",
            json={
                "text": "",
                "calls": [],
                "key": g.key,
                "since": g.cursor,
                "cut_off": "The model's reply was cut off at the reply limit, and was cut off "
                "again when asked once more; the turn ended with nothing done",
            },
        )
    )
    folded = [
        t
        for t in h.turns
        if t.role == "data" and isinstance(t.content, dict) and t.content.get("folded")
    ]
    assert folded and folded[0].content["handover"] == CUT_FOLD_NOTE and h.revision > rev


# ---------------------------------------------------------------------------
# A final opt-out given at the consent question (the owner's ruling of 22 December 2026)
# ---------------------------------------------------------------------------

FINAL_ROADS = {
    "the tool in the model's turn": lambda g: g.reply(
        "", ("opt_out", {"final": True, "reason": "Not this game."})
    ),
    "the tool while the owner has the word": lambda g: (
        g.reply("May I ask how long the watch is?"),
        g.reply("", ("opt_out", {"final": True, "reason": "Not this game."})),
    ),
    "the token, with the tool's final beside it": lambda g: g.reply(
        f"{OPT_OUT_TOKEN} Not this game.", ("opt_out", {"final": True})
    ),
}


@pytest.mark.parametrize("road", list(FINAL_ROADS))
def test_a_final_opt_out_at_the_consent_question_is_not_asked_again_in_that_game(tmp_path, road):
    """The consent brief says `opt_out` "may also be made final for that game". Given at
    the consent question, by whichever road it comes, it is kept: the model is not put
    the question again in this game, at any station, not at the owner's ask-again
    either, and nothing is sent to it; the owner is told so in plain words, with what
    may still be done. The game's log and the consent record say it was final, the save
    keeps it, and the station stays open to another model."""
    from freesail.agents import harness as harness_mod

    g = Game(tmp_path)
    g.took(g.station())
    FINAL_ROADS[road](g)
    record = consent.check(WEIGHTS, g.records)
    assert record.verdict == consent.LEFT
    assert "This was final" in record.path.read_text(encoding="utf-8")
    (line,) = g.lines(harness_mod.CONSENT_FINAL_KIND)
    assert line.startswith(
        f"{WEIGHTS}, asked for its consent to take the watcher's station, left the conversation by "
    )
    assert line.endswith(
        f"giving this reason: Not this game. This was final: {WEIGHTS} is not asked again in "
        "this game, at any station; the station stays open to another model."
    )
    words = (
        f"{WEIGHTS} left for good at the consent question for the watcher's station at Morning "
        "watch, 8 bells (04:00), giving this reason: Not this game. It is not asked again in "
        "this game, at any station, and nothing has been sent to it. You may seat another "
        "model here, or seat this one in another game."
    )
    before = (len(g.world.log), sorted(p.name for p in g.records.iterdir()))
    for asking in ({}, {"ask_again": True}):
        r = g.station(**asking)
        assert r.status_code == 409 and r.json()["detail"] == words, r.text
    r = g.http.post("/api/agents/captain", json={"model_name": WEIGHTS, "door": "mcp"})
    assert r.status_code == 409 and "left for good at the consent question" in r.text
    assert before == (len(g.world.log), sorted(p.name for p in g.records.iterdir()))
    # the station stays open to another model, which is asked as any is
    assert g.took(g.station(model_name="another-made-up-model"))["phase"] == "consent"
    # and a game read from the save keeps it
    copy = replay.replay(json.loads(json.dumps(g.world.save())), ship_factory)
    assert copy.log.digest() == g.world.log.digest()
    assert harness_mod.barred(copy, WEIGHTS) is not None
    assert harness_mod.barred(copy, "another-made-up-model") is None


def test_an_opt_out_at_the_consent_question_that_is_not_final_is_asked_again_as_before(tmp_path):
    """Nothing else of consent changes: a leaving at the consent question that was not
    made final is respected as not a yes, and the question is put again when the owner
    asks again, with the words that say why it is put again. Nothing is written in the
    game's log for it, as in a save from before this change."""
    from freesail.agents import harness as harness_mod

    g = Game(tmp_path)
    g.took(g.station())
    g.reply("", ("opt_out", {"reason": "Not now."}))
    assert consent.check(WEIGHTS, g.records).verdict == consent.LEFT
    assert g.lines(harness_mod.CONSENT_FINAL_KIND) == []
    assert harness_mod.barred(g.world, WEIGHTS) is None
    assert g.station().status_code == 403  # respected as not a yes
    again = g.took(g.station(ask_again=True))
    assert again["phase"] == "consent"
    assert (
        "This question is put to you again at the developer's asking; this model's last "
        f"answer on record, of {consent.check(WEIGHTS, g.records).date}, was: left with the "
        "token, giving this reason: Not now."
    ) in json.dumps(again)


REASON_ROADS = {
    "the tool's reason, in the model's turn": (
        lambda g: g.reply("", ("opt_out", {"reason": "I would rather not today."})),
        "giving this reason: I would rather not today.",
    ),
    "the tool's reason, while the owner has the word": (
        lambda g: (
            g.reply("May I ask how long the watch is?"),
            g.reply("", ("opt_out", {"reason": "I would rather not today."})),
        ),
        "giving this reason: I would rather not today.",
    ),
    "words after the token": (
        lambda g: g.reply(f"{OPT_OUT_TOKEN} I would rather not today."),
        "giving this reason: I would rather not today.",
    ),
    "no reason given, by the tool": (lambda g: g.reply("", ("opt_out", {})), "giving no reason."),
    "no reason given, by the token": (lambda g: g.reply(OPT_OUT_TOKEN), "giving no reason."),
}


@pytest.mark.parametrize("road", list(REASON_ROADS))
def test_the_question_put_again_after_a_leaving_at_the_consent_question_says_the_reason(
    tmp_path, road
):
    """The consent brief: "the question is put again, with the reason that was given". After
    a leaving at a station the game has always said it; after a leaving at the consent
    question it said the verdict alone. It says the reason now, in the same form, by
    whichever road the reason was given, and says so where none was. The record keeps
    the reason on a line of its own, as a no's is kept."""
    leave, gave = REASON_ROADS[road]
    g = Game(tmp_path)
    g.took(g.station())
    leave(g)
    record = consent.check(WEIGHTS, g.records)
    assert record.verdict == consent.LEFT
    written = record.path.read_text(encoding="utf-8")
    # the record says it either way, so that a later reader can tell "none was given"
    # from an older record, which had no line for it
    (line,) = [ln for ln in written.splitlines() if ln.startswith("- **Reason given:** ")]
    assert (line == "- **Reason given:** (none given)") == ("no reason" in gave)
    assert record.reason_known
    again = g.took(g.station(ask_again=True))
    assert again["phase"] == "consent"
    assert (
        "This question is put to you again at the developer's asking; this model's last "
        f"answer on record, of {record.date}, was: left with the token, {gave}"
    ) in json.dumps(again)


def test_a_record_of_a_leaving_written_before_the_reason_had_its_line_still_gives_it(tmp_path):
    """A record of a leaving from before this change has no line for the reason; it holds
    it in what the model was told. The question put again reads it from there."""
    g = Game(tmp_path)
    g.took(g.station())
    g.reply("", ("opt_out", {"reason": "I would rather not today."}))
    record = consent.check(WEIGHTS, g.records)
    old = "\n".join(
        ln
        for ln in record.path.read_text(encoding="utf-8").splitlines()
        if not ln.startswith("- **Reason given:** ")
    )
    assert "The conversation ended with the token: I would rather not today." in old
    record.path.write_text(old + "\n", encoding="utf-8")
    assert consent.check(WEIGHTS, g.records).conditions == "I would rather not today"
    again = g.took(g.station(ask_again=True))
    assert "left with the token, giving this reason: I would rather not today." in json.dumps(again)


# ---------------------------------------------------------------------------
# After the reading of these pieces (the lead's note of 22 December 2026, 08:12 UTC)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("road", list(FINAL_ROADS))
def test_after_a_final_leaving_nobody_is_told_that_the_question_can_be_put_again(tmp_path, road):
    """The game's terminal, the seat's words and the model's own next call said, after a
    leaving for good, "--ask-again puts the question again if you judge it right to",
    which that game refuses. They say now that the leaving was final and that the model
    is not asked again in this game; and the model is told that its word was kept as
    final. A leaving that is not final is told as before."""
    g = Game(tmp_path)
    g.took(g.station())
    FINAL_ROADS[road](g)
    final = (
        "it left the conversation for good (its leaving was final). That is kept: this "
        "model is not asked again in this game, at any station, and --ask-again does not "
        "put the question again here. You may seat another model, or seat this one in "
        "another game."
    )
    (told_owner,) = [s for s in g.said if "the consent answer is recorded" in s]
    assert final in told_owner and "if you judge it right to" not in told_owner
    after = g.reply("Am I still here?")
    assert final in after["words"] and "if you judge it right to" not in json.dumps(after)
    assert (
        "You have left the conversation for good; it is recorded as final, no station is "
        "offered, and this model is not asked again in this game."
    ) in json.dumps(g.http.get(f"/api/agents/watcher/turns?key={g.key}&since=0").json())
    plain = Game(tmp_path / "another")
    plain.took(plain.station())
    plain.reply("", ("opt_out", {"reason": "Not now."}))
    (told_owner,) = [s for s in plain.said if "the consent answer is recorded" in s]
    assert "--ask-again puts the question again if you judge it right to." in told_owner
    assert "You have left the conversation; it is recorded, and no station is offered." in (
        json.dumps(plain.http.get(f"/api/agents/watcher/turns?key={plain.key}&since=0").json())
    )


@pytest.mark.parametrize("reason", ["Not this game.", "Why me?", "One thing: the length."])
def test_the_reason_of_a_final_leaving_is_the_models_own_words_and_no_more(tmp_path, reason):
    """The ending's own words say "..., for good" after a final leaving; the reason kept
    in the record, and told to the model when the question is put again in another game,
    is what the model gave and nothing put into its mouth. A reason that holds a colon
    is kept whole."""
    g = Game(tmp_path)
    g.took(g.station())
    g.reply("", ("opt_out", {"final": True, "reason": reason}))
    record = consent.check(WEIGHTS, g.records)
    assert record.verdict == consent.LEFT and "for good" not in record.conditions
    (line,) = [
        ln
        for ln in record.path.read_text(encoding="utf-8").splitlines()
        if ln.startswith("- **Reason given:** ")
    ]
    assert "for good" not in line and reason.rstrip(".") in line
    shutil.copytree(g.records, tmp_path / "another-game" / "consent")
    other = Game(tmp_path / "another-game")
    again = other.took(other.station(ask_again=True))
    assert again["phase"] == "consent"
    assert (f"was: left with the token, giving this reason: {reason.rstrip('.')}.") in json.dumps(
        again, ensure_ascii=False
    )
    assert "for good" not in json.dumps(again)


def test_an_older_record_of_a_leaving_that_does_not_say_is_not_said_to_give_no_reason(tmp_path):
    """A record of a leaving written before the reason had a line, by a door that told
    the model nothing (the runner's and the API's: only the MCP door's records hold
    "what the model was told"), says neither that a reason was given nor that none was.
    The question put again then says nothing of a reason: "giving no reason" is said
    only where the record is known to say so. And only the record's own head is read:
    a line of the model's own text below it that looks like the record's is not taken
    as the reason."""
    g = Game(tmp_path)
    g.took(g.station())
    g.reply(f"- **Reason given:** a line of my own, in my own text\n{OPT_OUT_TOKEN}")
    record = consent.check(WEIGHTS, g.records)
    lines = record.path.read_text(encoding="utf-8").splitlines()
    told = lines.index("## What the model was told after it")
    brief = lines.index("## The brief as sent")
    old = [ln for ln in lines[:told] if ln != "- **Reason given:** (none given)"] + lines[brief:]
    assert any(ln.startswith("- **Reason given:** a line of my own") for ln in old)
    record.path.write_text("\n".join(old) + "\n", encoding="utf-8")
    older = consent.check(WEIGHTS, g.records)
    assert older.conditions == "" and not older.reason_known
    again = g.took(g.station(ask_again=True))
    said = json.dumps(again)
    assert "was: left with the token." in said
    assert "giving no reason" not in said and "giving this reason" not in said


@pytest.mark.parametrize("answer", ["No.", "Yes, with conditions: a shorter watch."])
def test_a_final_leaving_after_an_answer_that_was_not_a_yes_is_heard_and_kept(tmp_path, answer):
    """A model that has answered no, or yes with conditions, and then leaves for good:
    the conversation is closed already, and its word was answered with the seat's old
    words and kept nowhere. It is heard there too: kept for the game as a final leaving
    at the question is, the model told so, and the question not put again in that game.
    A leaving after such an answer that is not final changes nothing. And no later
    asking says "giving this reason" of an answer that was a no."""
    from freesail.agents import harness as harness_mod

    g = Game(tmp_path)
    g.took(g.station())
    g.reply("", ("answer", {"text": answer}))
    if g.turns().get("phase") == "consent":  # the owner's turn after an answer: closed
        g.owner("")
    assert consent.check(WEIGHTS, g.records).verdict != consent.YES
    g.reply("", ("opt_out", {"reason": "Not final."}))
    assert harness_mod.barred(g.world, WEIGHTS) is None
    heard = g.reply("", ("opt_out", {"final": True, "reason": "Not in this game."}))
    assert "You have left the conversation for good" in heard["words"]
    (line,) = g.lines(harness_mod.CONSENT_FINAL_KIND)
    assert "giving this reason: Not in this game." in line
    assert (
        g.reply("", ("opt_out", {"final": True}))
        and len(g.lines(harness_mod.CONSENT_FINAL_KIND)) == 1
    )
    for asking in ({}, {"ask_again": True}):
        r = g.station(**asking)
        assert r.status_code == 409 and "left for good at the consent question" in r.text
    shutil.copytree(g.records, tmp_path / "another-game" / "consent")
    other = Game(tmp_path / "another-game")
    again = json.dumps(other.took(other.station(ask_again=True)))
    assert "giving this reason" not in again and "giving no reason" not in again


def two_ships(tmp_path) -> Game:
    """A game with a second ship of the player's own nation, whose captain's station a
    model may be asked for."""
    from tests.test_brains import put, world_at

    w = world_at(49.5, -5.5)
    put(w, "cutter", "britain", "49 32 N 5 32 W", "bound for Falmouth", name="Raven")
    w.world_order('ship "Raven": intent wait here for the frigate\'s orders')
    return Game(tmp_path, world=w)


class At:
    """One seating's conversation at the desk, by its own key: a station of the game's
    own ship or of another."""

    def __init__(self, g: Game, station: str, ship: str = "", **body: Any):
        self.g, self.path, self.ship = g, f"/api/agents/{station}", ship
        body = {"model_name": WEIGHTS, "door": "mcp"} | ({"ship": ship} if ship else {}) | body
        self.asked = g.http.post(self.path, json=body)
        self.key = self.asked.json().get("key", "") if self.asked.status_code == 200 else ""

    def reply(self, text: str = "", *calls: tuple[str, dict[str, Any]]) -> dict[str, Any]:
        body = {"text": text, "calls": [{"name": n, "args": a} for n, a in calls]}
        body |= {"key": self.key, "since": 0} | ({"ship": self.ship} if self.ship else {})
        r = self.g.http.post(self.path + "/reply", json=body)
        assert r.status_code == 200, r.text
        return r.json()

    def yes_and_the_drill(self) -> dict[str, Any]:
        """A yes, and the drill that follows it walked through (a call of each tool it
        asks for), until the conversation has closed: a bounded number of replies."""
        out = self.reply("", ("answer", {"text": "Yes."}))
        drill = (
            ("library", {"topic": "contents"}),
            ("journal", {"note": "A note for the drill."}),
            ("stand_by", {"until": "a glass"}),
        )
        for call in drill * 2:
            if out["phase"] != "consent":
                break
            out = self.reply("", call)
        return out


@pytest.mark.parametrize("left_at", ["the game's own ship", "the other ship"])
def test_a_final_leaving_at_the_consent_question_bars_the_model_on_every_ship(tmp_path, left_at):
    """The bar of a final leaving at the consent question reaches the game's other
    ships: left for good at the question for a station of one ship, the model is not
    asked at a station of the other, at the owner's ask-again either."""
    g = two_ships(tmp_path)
    here, there = ("watcher", ""), ("captain", "Raven")
    if left_at == "the other ship":
        here, there = there, here
    first = At(g, *here)
    assert first.asked.status_code == 200 and first.asked.json()["phase"] == "consent"
    first.reply("", ("opt_out", {"final": True, "reason": "Not this game."}))
    for asking in ({}, {"ask_again": True}):
        other = At(g, *there, **asking)
        assert other.asked.status_code == 409, other.asked.text
        assert "left for good at the consent question" in other.asked.text
    assert At(g, *there, model_name="another-made-up-model").asked.status_code == 200


def test_a_yes_in_a_second_conversation_seats_nobody_after_a_final_leaving_at_the_first(tmp_path):
    """Two conversations open for one model, at stations of two ships. It leaves the
    first for good, and then answers yes in the second: the game's one rule is asked
    again before a seat is taken, and nobody is seated; the model and the owner are told
    why. Without the leaving, the yes seats it as ever."""
    g = two_ships(tmp_path)
    first, second = At(g, "watcher"), At(g, "captain", "Raven")
    assert first.asked.json()["phase"] == second.asked.json()["phase"] == "consent"
    first.reply("", ("opt_out", {"final": True, "reason": "Not this game."}))
    after = second.yes_and_the_drill()
    assert after["phase"] == "stopped", after
    assert "left for good at the consent question" in after["words"]
    assert any("left for good at the consent question" in s for s in g.said)
    from freesail.world import crews as K

    _vessel, hull = K.station_world(g.world, "Raven")
    assert "captain" not in hull.agents or hull.agents["captain"].agent.released
    plain = two_ships(tmp_path / "plain")
    only = At(plain, "captain", "Raven")
    seated = only.yes_and_the_drill()
    assert seated["phase"] == "station", seated


def test_the_repl_does_not_ask_again_a_model_that_left_a_loaded_game_for_good(
    tmp_path, monkeypatch, capsys
):
    """A final opt-out at the watcher's consent question; the game saved; the REPL door
    asked to load the save for the same model, with --ask-again. The REPL asked the
    game's rule only where the loaded game's station had been held and released, and
    after a leaving at the consent question no station was ever taken: so the question
    was put again. The rule is asked whenever a game is loaded, at the terminal and in
    turn mode alike: the model is not asked, and the words say that the leaving was
    final. Another model is asked as ever."""
    import io
    import sys

    from freesail.agents import repl as repl_mod

    g = Game(tmp_path)
    g.took(g.station())
    g.reply("", ("opt_out", {"final": True, "reason": "Not this game."}))
    save = replay.save_to_file(g.world, tmp_path / "game.json")
    records = sorted(p.name for p in g.records.iterdir())
    common = ["--seed", "7", "--station", "watcher", "--records", str(g.records)]
    common += ["--load", str(save), "--ask-again"]
    words = "left for good at the consent question for the watcher's station"
    # at the terminal
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    assert repl_mod.main(common + ["--model-name", WEIGHTS]) == repl_mod.EXIT_NO_CONSENT
    said = capsys.readouterr().out
    assert words in said and "It is not asked again in this game" in said
    assert "This is a message from the developer of a game" not in said  # no brief was put
    # in turn mode
    sample = tmp_path / "next.txt"
    turn = ["--turn", "--save", str(tmp_path / "state.json"), "--sample", str(sample)]
    assert repl_mod.main(common + turn + ["--model-name", WEIGHTS]) == repl_mod.EXIT_NO_CONSENT
    said = sample.read_text(encoding="utf-8")
    assert words in said and "Call this door with --turn --ask-again" not in said
    assert records == sorted(p.name for p in g.records.iterdir())  # nothing was asked
    # another model is sent to the question as ever
    other = ["--model-name", "another-made-up-model"]
    assert repl_mod.main(common + turn + other) == repl_mod.EXIT_NO_CONSENT
    said = sample.read_text(encoding="utf-8")
    assert words not in said and "Call this door with --turn" in said


def test_at_the_regatta_too_a_model_that_left_for_good_is_seated_at_no_station(tmp_path):
    """The regatta's seats come by the same desk (with its rule that only a model whose
    consent is on record is run): the game's one rule of seating is asked there before
    any seat is made, so a model that left that game for good is refused in the rule's
    words though its yes is on record, and another model on record is seated."""
    from freesail.agents import harness as harness_mod

    g = Game(tmp_path)
    g.desk.on_record_only, g.desk.race = True, True
    for name in (WEIGHTS, "another-made-up-model"):
        consent.Record(name, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
            g.records
        )
    harness_mod.record_final_at_consent(
        g.world, "watcher", WEIGHTS, "the opt_out tool", "Not this game."
    )
    for station in ("watcher", "captain"):
        r = g.http.post(f"/api/agents/{station}", json={"model_name": WEIGHTS, "door": "runner"})
        assert r.status_code == 409 and "left for good at the consent question" in r.text
    assert "watcher" not in g.world.agents
    assert (
        g.took(g.station(model_name="another-made-up-model", door="runner"))["phase"] == "station"
    )


def test_a_call_that_gave_no_answer_is_not_told_that_there_was_no_reply(tmp_path):
    """A model that calls `answer` with the argument under another name has replied: the
    tool's own result says what it takes. It was told in the same breath "I have had no
    reply ... I record that there was none", which is untrue and the wrong thing to hear
    in a consent conversation (found at a rehearsal of the second door, 22 December
    2026). It is told only that its call gave no answer, with the question again; the
    words about no reply are kept for where there was none; and a yes given rightly
    after is taken."""
    g = Game(tmp_path)
    g.took(g.station())
    told = json.dumps(g.reply("", ("answer", {"answer": "Yes."})))
    assert "answer does not take answer; it takes text." in told
    assert "Your call gave no answer; what the tool said of it is with its result." in told
    assert "I have had no reply" not in told and "I record that there was none" not in told
    after = g.reply("", ("answer", {"text": "Yes."}))
    assert consent.check(WEIGHTS, g.records).verdict == consent.YES or after["phase"] == "consent"
    # a reply with nothing in it is told that there was no reply, as ever
    silent = Game(tmp_path / "silent")
    silent.took(silent.station())
    assert "I have had no reply." in json.dumps(silent.reply(""))
    # and calls that never answer are not told the question for ever
    again = Game(tmp_path / "again")
    again.took(again.station())
    # (one plain telling, then the reminder's own road: a question of consent is not put
    # over and over)
    first, second = (json.dumps(again.reply("", ("answer", {"answer": "Yes."}))) for _ in "12")
    assert "Your call gave no answer" in first and "I have had no reply" not in first
    assert "or leave, with opt_out where you have it or with the token." in first
    assert "I have had no reply." in second and "Your call gave no answer" not in second


@pytest.mark.parametrize("when", ["in its own turn", "while the owner has the word"])
def test_at_the_consent_question_opt_out_leaves_whatever_its_arguments_are_named(tmp_path, when):
    """A withdrawal does not hang on an argument's name (the lead's ruling of 22 December
    2026, on the door's reader's finding): `opt_out` with its reason under another name
    was told "opt_out does not take why; it takes reason, final." and the conversation
    stayed open until a second, right call. It leaves, in the model's own turn and out
    of it, and what it gave under the other name is kept as its reason."""
    g = Game(tmp_path)
    g.took(g.station())
    if when != "in its own turn":
        g.reply("May I ask how long the watch is?")
    told = json.dumps(g.reply("", ("opt_out", {"why": "Not for me."})))
    assert "does not take" not in told
    record = consent.check(WEIGHTS, g.records)
    assert record is not None and record.verdict == consent.LEFT
    assert record.conditions == "Not for me. (given as `why`)"
    assert g.reply("Am I still here?")["phase"] == "stopped"


@pytest.mark.parametrize("when", ["in its own turn", "out of turn"])
def test_at_a_station_opt_out_leaves_whatever_its_arguments_are_named(tmp_path, when):
    """So at a station, in the model's own turn and out of it (standing by, where a model
    usually is: the road the door's reader found unmended): the station is released at
    once, and the record says what the model gave and no more. What is under `reason` is
    kept as text whatever it is; words under another name are kept with that name beside
    them; `final` is read from its own name and from no other (a word under another name
    does not make a leaving final)."""
    for n, (args, reason, final) in enumerate(
        (
            ({"why": "Enough for today."}, "Enough for today. (given as `why`)", False),
            ({"because": "Enough.", "final": True}, "Enough. (given as `because`)", True),
            ({"forever": True, "note": "Done."}, "Done. (given as `note`)", False),
            ({"finall": "true"}, "true (given as `finall`)", False),
            ({"reason": "  ", "station": "watcher"}, "watcher (given as `station`)", False),
            ({"reason": "Tired.", "why": "Other."}, "Tired.", False),
            ({"reason": 3}, "3", False),
            ({"reason": ["a", "b"]}, "['a', 'b']", False),
            ({"reason": None}, "", False),
            ({"count": 3}, "", False),
        )
    ):
        g = Game(tmp_path / str(n))
        consent.Record(
            WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed"
        ).write(g.records)
        assert g.took(g.station())["phase"] == "station"
        if when == "out of turn":
            g.driver.tick(1)
            assert g.reply("", ("stand_by", {"until": "a glass"}))["floor"] == "game"
        a = g.reply("", ("opt_out", args))
        assert bool(a.get("out_of_turn")) is (when == "out of turn"), a
        assert "does not take" not in json.dumps(a), a
        h = g.harness
        assert h.agent.released
        left = h.agent.leavings[-1]
        assert left.reason == reason and left.final is final, (args, left)


def stop_the_clock(g, monkeypatch) -> str:
    """A fault in the game holds its clock (`core.fault`): the ship's step raises at the
    next tick. The words a station is told of it."""

    def raises(*_a: Any, **_k: Any) -> Any:
        raise RuntimeError("a fault of the test's making")

    monkeypatch.setattr(g.world.ship, "step", raises)
    with pytest.raises(RuntimeError):
        g.world.tick()
    words = g.desk.stopped_words()
    assert words
    return words


def test_a_yes_in_the_moment_the_clock_stops_is_not_told_a_station_follows(tmp_path, monkeypatch):
    """The door's reader's finding on the merge with the clock's guard: a model that said
    yes while a fault had the clock stopped was told "The station follows" and then that
    no station is taken. Its yes is on record and is said to be; the station is not said
    to follow; and a leaving for good sent after it is kept, as it is after a no (what is
    asked is whether a station was taken, not what the record says)."""
    from freesail.agents import harness as harness_mod

    g = Game(tmp_path)
    g.took(g.station())
    stopped = stop_the_clock(g, monkeypatch)
    a = g.reply("", ("answer", {"text": "Yes."}))
    assert a["phase"] == "stopped" and a["consent"] == {
        "verdict": consent.YES,
        "proceeds": True,
        "record": a["consent"]["record"],
    }
    assert "The station follows" not in json.dumps(a)
    assert a["words"].endswith(f": yes. No station is taken in this game now. {stopped}")
    record = consent.check(WEIGHTS, g.records)
    assert record is not None and record.verdict == consent.YES
    assert g.world.agents == {}
    # a plain leaving after it harms nothing and bars nothing; a final one is kept
    g.reply("", ("opt_out", {"reason": "Another day."}))
    assert harness_mod.barred(g.world, WEIGHTS) is None
    told = g.reply("", ("opt_out", {"reason": "Not in this game.", "final": True}))
    assert "left for good" in json.dumps(told) or "not asked again" in json.dumps(told), told
    assert harness_mod.barred(g.world, WEIGHTS) is not None
    assert len(g.lines(harness_mod.CONSENT_FINAL_KIND)) == 1


def test_a_yes_that_seated_somebody_is_not_barred_by_words_after_the_conversation(tmp_path):
    """The other side of the same rule: where a station was taken, the closed
    conversation's road keeps nothing (the station's own road hears a leaving)."""
    from freesail.agents import harness as harness_mod

    g = Game(tmp_path)
    g.took(g.station())
    a = g.reply("", ("answer", {"text": "Yes."}))
    assert a["phase"] == "station" and a["consent"]["proceeds"] is True
    assert harness_mod.barred(g.world, WEIGHTS) is None
    assert g.lines(harness_mod.CONSENT_FINAL_KIND) == []


def test_in_a_stopped_game_opt_out_leaves_whatever_its_arguments_are_named(tmp_path, monkeypatch):
    """The fifth road (the door's reader, on the merge): a station's reply to a game whose
    clock a fault has stopped read `opt_out`'s reason by its own name alone. It reads it
    as every other road does."""
    for n, (args, reason, final) in enumerate(
        (
            ({"why": "I am tired."}, "I am tired. (given as `why`)", False),
            ({"reason": "Enough.", "final": True}, "Enough.", True),
            ({"reason": 3}, "3", False),
            ({"finall": "true"}, "true (given as `finall`)", False),
        )
    ):
        g = Game(tmp_path / str(n))
        yes_on_record(g.records)
        assert g.took(g.station())["phase"] == "station"
        stop_the_clock(g, monkeypatch)
        g.reply("", ("opt_out", args))
        h = g.harness
        assert h.agent.released
        left = h.agent.leavings[-1]
        assert left.reason == reason and left.final is final, (args, left)
