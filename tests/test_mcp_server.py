"""The MCP bridge (spec M4 §13 as revised, package 28b; `freesail/agents/mcp_server.py`),
driven through the MCP SDK's own in-process client with the initialize handshake Claude
Desktop makes over stdio (`mode="legacy"`), against a game served by FastAPI's
`TestClient`: the bridge's `GameClient` speaks to the test app, the test turns the
game's clock, and the calls are the script. No network, no model. One test runs the
bridge as a child process over stdio, as Claude Desktop starts it, against the game on a
local port the test opens and closes itself.

The identities are made up; the consent records and saves go to a temporary directory.
"""

from __future__ import annotations

import json
import re
import socket
import sys
import threading
import time
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

anyio = pytest.importorskip("anyio")
pytest.importorskip("mcp")
pytest.importorskip("fastapi")

from mcp import Client  # noqa: E402
from mcp_types import Implementation  # noqa: E402
from own_page import DoorClient  # noqa: E402

from freesail.agents import (  # noqa: E402
    OPT_OUT_TOKEN,
    TOOLS,
    consent,
    remote,  # noqa: E402
    tools,
)
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.agent import A_GLASS_S  # noqa: E402
from freesail.agents.model import Reply, ToolCall  # noqa: E402
from freesail.agents.remote import GameClient, GameError  # noqa: E402
from freesail.api.session import make_world, ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.core.world import Scenario, World  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402

WEIGHTS = "made-up-chat-model, as the client lists it"
CLIENT = Implementation(name="test-client", version="0.0")
ROOT = Path(__file__).resolve().parents[1]
FRIGATE = str(ROOT / "data/ships/frigate-36.yaml")
GAME_WORDS = "FreeSail's browser game (freesail.ui.server on port 8000)"
STAMPS = ["Morning watch, 1 bell (04:30)", "Morning watch, 2 bells (05:00)"]
STAMPS.append("Morning watch, 3 bells (05:30)")


def frigate_world(seed: int = 7) -> World:
    scenario = Scenario(wind_from_deg=0.0, ship_heading_deg=180.0, gustiness=0.0, variability=0.0)
    return make_world(seed, FRIGATE, scenario)


def yes_on_record(records, identity: str = WEIGHTS) -> consent.Record:
    rec = consent.Record(identity, "a test runtime", "2026-09-26", consent.YES, answer="Yes.")
    rec.write(records)
    return rec


class BridgeClock:
    """The clock the bridge reads for its own waits, held by the test (package 128, step 3,
    line 3): it stands still but while the bridge polls the game, and each poll that brings
    no turn takes exactly the seconds the bridge asked it to wait. So the seconds the
    bridge counts and says ("this call waited 0 seconds", "0 seconds so far") are the
    polls it made and their lengths, to the last bit, on any machine however loaded; a
    test that read them from the machine's clock failed whenever a wait of three or four
    tenths of a second overran five. `before[n]` is called before the bridge's n-th poll
    of the game (the first is 1), on the bridge's own thread: where a test turns the
    game's clock in the middle of a held call. Put in the bridge's place by
    `Game.bridge(clock=...)`: the name `time` of the bridge's own module alone is patched,
    so the game's server, the client and the test keep the machine's clock."""

    def __init__(self) -> None:
        self.now = 0.0
        self.polls: list[float] = []  # the wait the bridge asked of each poll, in order
        self.before: dict[int, Any] = {}

    def monotonic(self) -> float:
        return self.now


# No test here asks the bridge for more than a few polls; past this many it is polling
# without waiting, and the test fails where it would have hung.
POLLS_AT_MOST = 1000


class TimedGameClient(GameClient):
    """A door's client whose long poll takes the test's clock and none of the machine's:
    the game is asked at once (`wait=0`), and when it brings no turn the bridge's clock
    is moved on by the wait the bridge asked for, as if the poll had waited it out."""

    clock: BridgeClock

    def turns(self, wait: float = 0.0) -> dict[str, Any]:
        self.clock.polls.append(wait)
        # the clock moves only by the wait asked: a bridge that asked for none at every
        # poll would never reach its ceiling, and the test would run for ever
        if len(self.clock.polls) > POLLS_AT_MOST:
            raise AssertionError(
                f"the bridge polled more than {POLLS_AT_MOST} times in one test: its "
                f"last waits asked were {self.clock.polls[-5:]}"
            )
        hook = self.clock.before.get(len(self.clock.polls))
        if hook is not None:
            hook()
        cursor = self.cursor
        answer = super().turns(wait=0.0)
        if self.cursor == cursor and not answer.get("released"):
            self.clock.now += wait
        return answer


class Game:
    """The browser game on a TestClient, whose clock the test turns."""

    def __init__(self, tmp_path, world: World | None = None):
        self.tmp = tmp_path
        self.world = world or frigate_world()
        self.driver = Driver(self.world)
        self.said: list[str] = []
        app = create_app(
            self.driver,
            game=GAME_WORDS,
            consent_records=tmp_path / "consent",
            saves_dir=tmp_path / "saves",
            say=self.said.append,
        )
        self.http = DoorClient(app)

    def bridge(
        self,
        identity: str = WEIGHTS,
        wait: float = 5.0,
        clock: BridgeClock | None = None,
        monkeypatch: Any = None,
        **kw: Any,
    ) -> M.Bridge:
        told: list[str] = []
        if clock is None:
            client = GameClient("http://localhost:8000", http=self.http)
        else:
            client = TimedGameClient("http://localhost:8000", http=self.http)
            client.clock = clock
            monkeypatch.setattr(M, "time", clock)
        b = M.Bridge(
            client,
            identity,
            wait=wait,
            tell_owner=told.append,
            **kw,
        )
        b.told_owner = told  # type: ignore[attr-defined]
        return b

    @property
    def harness(self):
        return self.world.agents["watcher"]

    def advance_when_the_floor_is_the_games(
        self, ticks: int, replies_before: int
    ) -> threading.Thread:
        """Turn the clock once the model has handed the floor back (the reply after
        `replies_before` recorded ones has been taken and no turn is open), from a
        thread, as the driver's clock would while the bridge's call waits."""

        def run() -> None:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                with self.driver.lock:
                    h = self.world.agents.get("watcher")
                    ready = (
                        h is not None
                        and len(h.transcript) > replies_before
                        and h.open_sample is None
                    )
                if ready:
                    self.driver.tick(ticks)
                    return
                time.sleep(0.02)

        t = threading.Thread(target=run, daemon=True)
        t.start()
        return t

    def lines(self, kind: str) -> list[str]:
        return [e.text for e in self.world.log if e.kind == kind]

    def notes(self) -> list[str]:
        """The station's reply prose, a note in its journal (decision 60)."""
        return [e.text for e in self.harness.journal.entries if e.kind == "agent.note"]


def text(result: Any) -> str:
    return "\n".join(c.text for c in result.content if getattr(c, "text", None) is not None)


# A long result's part, as the bridge heads and ends it (carried fault 262): read here by
# the tests' own pattern, not by the bridge's code
PART_HEAD = re.compile(
    r"^== Part (\d+) of (\d+) of the result of (\S+?)"
    r"(; it begins in the middle of a line)?( \(your call to \S+ was not run: .*\))? ==$"
)


def part_of(words: str) -> tuple[int, int, str, bool, str] | None:
    """A part of a long result: which, of how many, of which tool's, whether it begins in
    the middle of a line, and its body (less its first and last lines). None for a result
    that is whole."""
    head, _, rest = words.partition("\n")
    m = PART_HEAD.match(head)
    if m is None:
        return None
    body, _, last = rest.rpartition("\n")
    assert last.startswith(f"== Part {m[1]} of {m[2]}"), last
    return int(m[1]), int(m[2]), m[3], bool(m[4]), body


def put_together(parts: list[str]) -> str:
    """The parts of one result, in the order they came, as the result whole."""
    whole = ""
    for i, words in enumerate(parts):
        got = part_of(words)
        assert got is not None and got[:2] == (i + 1, len(parts)), words[:120]
        whole += ("" if i == 0 or got[3] else "\n") + got[4]
    return whole


class Whole:
    """The in-process client, reading a long result to its last part as a model does: a
    result that came in parts is given whole, as it was before the bridge parted it, so
    that a test of what a result says is not a test of where it was parted. The parts
    themselves are the business of the tests that ask for the client as it is."""

    def __init__(self, client: Any):
        self._client = client

    def __getattr__(self, name: str) -> Any:
        return getattr(self._client, name)

    async def call_tool(self, name: str, args: dict[str, Any] | None = None, **kw: Any) -> Any:
        result = await self._client.call_tool(name, args or {}, **kw)
        words = [c for c in result.content if getattr(c, "text", None) is not None]
        if len(words) != 1 or part_of(words[0].text) is None:
            return result
        parts = [words[0].text]
        while part_of(parts[-1])[0] < part_of(parts[-1])[1]:  # type: ignore[index]
            more = await self._client.call_tool("state", {})
            parts.append(text(more))
            assert len(parts) <= 40
        words[0].text = put_together(parts)
        return result


def session(b: M.Bridge, script, parts: bool = False):
    """Run `script(client)` against the bridge's server in-process; return its value. The
    client reads a long result to its last part and gives it whole (`Whole`); with
    `parts`, the client as it is."""
    server = M.build_server(b)
    out: dict[str, Any] = {}

    async def main() -> None:
        async with Client(server, mode="legacy", client_info=CLIENT, cache=None) as client:
            out["value"] = await script(client if parts else Whole(client))

    anyio.run(main)
    return out["value"]


# ---------------------------------------------------------------------------
# The tools, the resources, the prompts
# ---------------------------------------------------------------------------


def test_the_bridge_lists_package_27s_tools_with_their_own_words_and_say(tmp_path):
    g = Game(tmp_path)

    async def script(c):
        return (await c.list_tools()).tools

    listed = {t.name: t for t in session(g.bridge(), script)}
    # every tool but the director's own, which a bridge started for another station does
    # not list (package 50; `tools.tool_names`)
    assert list(listed) == [*tools.tool_names(pictures=True), "say", "take_up"]
    assert "world_order" not in listed and "truth" not in listed
    for name, t in TOOLS.items():
        if t.director_only:
            continue
        if name == "stand_by":
            continue  # its words are longer than this bridge sends in one piece: below
        if name == "read_log":
            # one sentence more at this bridge, on a long read (its own test, below)
            assert listed[name].description.startswith(t.description)
            assert listed[name].input_schema == tools.parameters_schema(name)
            continue
        if name == "library":
            # its offer of any topic's whole says which two pages this bridge does not
            # give whole, in its words and under `section` (its own test, below)
            assert listed[name].description != t.description
            assert listed[name].description.replace(BUT_NOT, "") == t.description
            its, ours = listed[name].input_schema, tools.parameters_schema(name)
            assert {**its, "properties": {**its["properties"], "section": None}} == {
                **ours,
                "properties": {**ours["properties"], "section": None},
            }
            continue
        assert listed[name].description == t.description
        assert listed[name].input_schema == tools.parameters_schema(name)
    assert listed["say"].description == M.SAY_DESCRIPTION
    assert g.world.agents == {}  # listing the tools stations nobody
    # a bridge started with `--station director` lists the director's own tools too (50)
    d = M.Bridge(GameClient("http://localhost:8000", "director", http=g.http), WEIGHTS, wait=5.0)
    listed = {t.name for t in session(d, script)}
    assert "world_order" in listed and "truth" in listed
    assert listed == {*tools.tool_names(pictures=True, director=True), "say"}


# The length at which a command-line agent's program cuts a tool's description: written
# here in the test's own figures, not read from the bridge's.
CUT_AT_BYTES = 2048
CUT_ARGUMENT_AT_BYTES = 4096


@pytest.mark.parametrize("station", ["watcher", "director"])
@pytest.mark.parametrize("launched", [False, True])
def test_no_tools_words_at_this_bridge_are_longer_than_a_program_cuts_them(
    tmp_path, station, launched
):
    """The first real seat through the second door found `stand_by`'s description cut
    off partway through its list of events: the model could not read what wakes it. No
    tool's description this bridge lists, for a station or the director, for a session
    the harbour started or another, is longer than the program's cut; nor are the
    server's own instructions. And nothing of `stand_by`'s words is lost by it: every
    event the table's description names is sent under its argument, within the length
    an argument's words are kept to, and what the weather's events mean is in the
    server's instructions."""
    g = Game(tmp_path)
    b = M.Bridge(GameClient("http://localhost:8000", station, http=g.http), WEIGHTS, wait=5.0)
    b.launched = b.harbour_mcp = launched

    async def script(c):
        return (await c.list_tools()).tools

    listed = {t.name: t for t in session(b, script)}
    assert "stand_by" in listed and ("get_brief" in listed) is launched
    for name, t in listed.items():
        assert len(t.description.encode()) <= CUT_AT_BYTES, (name, len(t.description.encode()))
    for words in (M.INSTRUCTIONS, M.LAUNCHED_INSTRUCTIONS):
        assert len(words.encode()) <= CUT_AT_BYTES
    # the table's words are longer than the cut (were they not, this test would prove
    # nothing of the mend), and each piece of them is somewhere in what is sent
    whole = TOOLS["stand_by"].description
    assert len(whole.encode()) > CUT_AT_BYTES
    sent = listed["stand_by"].description
    under = listed["stand_by"].input_schema["properties"]["until"]["description"]
    from freesail.api import readings as R

    events = [w for w, spec in R.EVENTS.items() if not spec.absent]
    assert len(events) > 100
    # every event, one by one and no other, under the argument: its words there are no
    # longer than a program's newer cut either (whether a program cuts an argument's
    # words is not documented; the reader's should of 22 December 2026). Each event is
    # written bare, parted from the next by a comma, which no event's own words hold.
    assert len(under.encode()) <= CUT_ARGUMENT_AT_BYTES, len(under.encode())
    assert not any("," in w for w in events)
    head, _, listed_events = under.partition("parted from the next by a comma: ")
    assert head.startswith(TOOLS["stand_by"].params["until"])
    assert listed_events.endswith(".") and listed_events[:-1].split(", ") == events
    # what the weather's events mean is in the server's instructions, each of the two
    assert "listed under `until`" in sent and "in this server's instructions" in sent
    for words in (M.INSTRUCTIONS, M.LAUNCHED_INSTRUCTIONS):
        assert tools.WEATHER_EVENT_WORDS in words
    # what is left of the description is the table's own, whole: the table's words less
    # the list and the weather's are what is sent less its pointer, so that no sentence
    # can be dropped from it unseen (the reader's should: a copy with the last 120
    # characters cut away failed no test)
    less = whole.replace(f"{tools.WEATHER_EVENT_WORDS} ", "")
    head, pointer, tail = sent.partition(f"({M.STAND_BY_LISTED_WORDS})")
    assert pointer and less.startswith(head) and less.endswith(tail)
    listed_whole = less[len(head) : len(less) - len(tail)]
    assert listed_whole == "(" + ", ".join(f"'{w}'" for w in events) + ")"
    assert listed["stand_by"].input_schema["required"] == ["until"]


def test_a_director_at_an_mcp_door_has_a_session_started_for_its_numbered_seat(
    tmp_path, monkeypatch
):
    """The door's author's own test of a director's seat, the launched process a stand-in
    class (package 148 changed its name, the words it expects where the mends changed
    them, and has the readiness asked where the test stands)."""
    from freesail.agents import director
    from freesail.world.orders import director_seats

    g = Game(tmp_path)
    model = "test-codex-model"
    g.world.scenario.director = {"models": [model], "seats": 2, "seats_in_voyage": 3}
    director.set_brief(g.world, "quiet-passage", source="the test")
    consent.Record(
        model, "a test runtime", "2026-09-26", consent.YES, answer="Yes.", drill="passed"
    ).write(tmp_path / "consent")
    harbour = g.http.app.state.harbour
    monkeypatch.setattr("freesail.agents.codex.executable", lambda configured="": "test-codex")
    monkeypatch.setattr("freesail.agents.codex.signed_in_to_chatgpt", lambda cli, env: True)
    launched = []

    class Child:
        running = True

        def __init__(self, ident, kind, station, argv, **options):
            self.id, self.kind, self.station = ident, kind, station
            self.ship = options["ship"]
            self.seat = options["seat"]
            self.seat_number = options["seat_number"]
            self.harbour_mcp = options["harbour_mcp"]
            self.argv = argv
            launched.append(self)

        def state(self):
            return {"id": self.id}

        def stop(self):
            self.running = False

    monkeypatch.setattr("freesail.ui.harbour.Door", Child)
    harbour.off_the_clock = lambda fn: fn()
    monkeypatch.setattr(harbour, "_stop_seat_door", Child.stop)
    order = f"seat: {model} as watcher for 20 samples via codex, within an hour"
    monkeypatch.delenv("FREESAIL_CODEX_SEATS", raising=False)
    assert "has not enabled seats through" in director.uncallable_seat(g.world, order)
    monkeypatch.setenv("FREESAIL_CODEX_SEATS", "1")

    director_bridge = M.Bridge(
        GameClient("http://localhost:8000", "director", http=g.http), model, wait=0
    )

    async def direct(c):
        brief = text(await c.call_tool("get_brief", {}))
        assert model in brief and "2 model seats at a time" in brief
        return text(await c.call_tool("world_order", {"text": order}))

    assert "MCP seat 1 held" in session(director_bridge, direct)
    harbour.tend_seats()
    harbour.tend_seats()
    (child,) = launched
    assert child.kind == "codex"
    args = child.argv
    config = tomllib.loads("\n".join(args[i + 1] for i, arg in enumerate(args) if arg == "-c"))
    assert config["forced_login_method"] == "chatgpt"
    assert args[:2] == ["test-codex", "exec"]
    assert f"--model={model}" in args
    assert args[args.index("--sandbox") + 1] == "read-only"
    bridge_config = config["mcp_servers"]["freesail"]
    assert bridge_config["command"] == sys.executable
    assert bridge_config["tool_timeout_sec"] == 14430
    bridge_args = bridge_config["args"]
    assert "--station=watcher" in bridge_args
    assert "--wait=14400" in bridge_args
    assert f"--model-name={model}" in bridge_args
    assert "--mcp-seat=1" in bridge_args
    game_key = next(arg.partition("=")[2] for arg in bridge_args if arg.startswith("--mcp-game="))
    base = {"door": "mcp", "model_name": model, "mcp_seat": 1}
    url = "/api/agents/watcher"
    assert g.http.post(url, json=base).status_code == 409
    assert g.http.post(url, json=base | {"mcp_game": game_key, "door": "api"}).status_code == 409

    bridge = g.bridge(model, wait=0, mcp_seat=1, mcp_game=game_key)

    async def start(c):
        return text(await c.call_tool("get_brief", {}))

    assert "watcher" in session(bridge, start).lower()
    assert "admitted" in director_seats(g.world)["own/watcher"]
    assert g.http.post(url, json=base | {"mcp_game": game_key}).status_code == 409

    # Replacing a reservation between polls starts a new child even at the same station.
    # (the director's stand-down says why, and is held for the station's last word: carried
    # fault 519. The two minutes are made none here, and the desk gives the order at its tending)
    monkeypatch.setattr(remote, "DIRECTORS_LAST_WORD_WAIT_S", 0.0)
    held = director.direct(g.world, "unseat: watcher, the seat is to be given again")
    assert held == director.LAST_WORD_FIRST_WORDS and not g.harness.agent.released
    g.driver.desk.tend_stand_downs()
    assert g.harness.agent.released
    assert director.direct(g.world, order).startswith("Done")
    harbour.tend_seats()
    assert len(launched) == 2
    assert launched[1].seat_number == 2
    assert g.http.post(url, json=base | {"mcp_game": game_key}).status_code == 409


def test_the_player_starts_a_session_and_answers_a_consent_question_from_the_harbour(
    tmp_path, monkeypatch
):
    """The door's author's own test of the player's start, the program's command line a
    short wait of the test's (package 148 changed its name)."""
    from freesail import settings
    from freesail.agents import codex

    g = Game(tmp_path)
    model = "test-player-codex"
    harbour = g.http.app.state.harbour
    harbour.settings_path = tmp_path / "settings.yaml"
    config = settings.load_settings(harbour.settings_path)
    config["doors"]["codex"] = {"model": model, "executable": "my-codex"}
    settings.save_settings(config, harbour.settings_path)
    monkeypatch.delenv("FREESAIL_CODEX_SEATS", raising=False)
    monkeypatch.setattr(codex, "executable", lambda configured: configured)
    monkeypatch.setattr(codex, "signed_in_to_chatgpt", lambda cli, env: cli == "my-codex")
    command = codex.seat_command
    launched = []

    def fake_command(*args, **kwargs):
        launched.append(command(*args, **kwargs))
        return [sys.executable, "-c", "import time; time.sleep(120)"]

    monkeypatch.setattr(codex, "seat_command", fake_command)
    doors = "/api/harbour/doors"
    request = {"door": "codex", "station": "watcher"}
    assert g.http.post(doors, json=request | {"station": "captain"}).status_code == 409
    response = g.http.post(doors, json=request)
    assert response.status_code == 200, response.text
    path = f"{doors}/{response.json()['id']}"
    try:
        assert "starting" in response.json()["words"]
        assert g.http.post(doors, json=request).status_code == 409
        (argv,) = launched
        assert argv[0] == "my-codex" and f"--model={model}" in argv
        mcp = next(
            arg.split("=", 1)[1] for arg in argv if arg.startswith("mcp_servers.freesail.args=")
        )
        bridge_args = json.loads(mcp)
        launch = next(
            arg.split("=", 1)[1] for arg in bridge_args if arg.startswith("--harbour-mcp=")
        )
        assert not any(arg.startswith("--mcp-seat") for arg in bridge_args)
        bridge = g.bridge(model, wait=0, harbour_mcp=launch)

        async def play(c):
            assert "consent" in text(await c.call_tool("get_brief", {})).lower()
            question = text(await c.call_tool("ask_owner", {"question": "How long is the test?"}))
            assert "owner has your question" in question
            assert g.http.get(path).json()["consent_question"] == "How long is the test?"
            assert g.http.post(path + "/say", json={"text": "For one watch."}).status_code == 200
            heard = text(await c.call_tool("ask_owner", {}))
            assert "For one watch." in heard
            return text(await c.call_tool("answer", {"text": "Yes."}))

        assert "station brief" in session(bridge, play)
        assert g.harness.door == "mcp" and not g.harness.agent.released
        assert "seated" in g.http.get(path).json()["words"]
        assert g.world.director_seats == {}
    finally:
        assert g.http.post(path + "/stop", json={}).status_code == 200
    assert g.harness.agent.released
    (station,) = g.http.get("/api/harbour/state").json()["stations"]
    assert station["phase"] == "stopped"
    assert (
        g.http.post(
            "/api/agents/watcher",
            json={
                "model_name": model,
                "door": "mcp",
                "harbour_mcp": launch,
            },
        ).status_code
        == 409
    )


def test_each_tool_runs_in_the_game_through_the_bridge_with_the_authority_check(tmp_path):
    """With a yes on record: the first call stations the watcher and returns the brief,
    not run; then every tool of package 27 runs in the game, the watcher's order is
    refused in words and logged, and `opt_out` releases the station with a save."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge()

    async def script(c):
        got = {}
        got["first"] = text(await c.call_tool("readings", {}))
        for name, args in (
            ("read_log", {"since_tick": 0, "severity": "routine"}),
            ("readings", {}),
            ("state", {}),
            ("library", {"topic": "contents"}),
            ("submit_order", {"text": "steer north"}),
            ("journal", {"note": "A fair wind and nothing to report."}),
            ("answer", {"text": "Nothing was asked."}),
            ("opt_out", {"reason": "the test is done"}),
        ):
            got[name] = text(await c.call_tool(name, args))
        got["after"] = text(await c.call_tool("readings", {}))
        return got

    got = session(b, script)
    h = g.harness
    assert got["first"].startswith("Your call to readings was not run: the harness's brief")
    assert "This is a message from the harness of FreeSail" in got["first"]
    assert "This door is MCP: the harness sees your tool calls" in got["first"]
    assert "== Sample at" in got["first"]
    assert g.lines("agent.stationed")  # the game's own log: the watcher took the station
    assert "agent.stationed" in [ln["kind"] for ln in json.loads(got["read_log"])["lines"]]
    assert "true_wind_speed" in json.loads(got["readings"])
    assert "The watcher: stationed." in got["state"]
    # every read is a book with a handle (package 28d)
    assert got["library"].startswith("the contents, opened 04:00; book 1\nThe library holds")
    assert got["submit_order"] == "The watcher has no authority to give orders."
    assert g.lines("agent.refused") == [
        "The watcher has no authority to give orders. 'steer north' not carried out."
    ]
    assert g.world.journal == []  # the ship never heard it
    assert got["journal"] == "Noted in the journal."
    assert got["answer"] == "Heard; your words are in the log, though no question was put."
    assert got["opt_out"].startswith("The station is released: left the game: the test is done")
    assert got["after"].startswith("The station is released")
    assert h.agent.released and list((tmp_path / "saves").glob("*.json"))
    assert h.journal.entries[0].text == "A fair wind and nothing to report."
    assert h.journal.entries[-1].kind == "agent.opted_out"
    assert h.model_name == WEIGHTS and h.door == "mcp"


def test_shelve_over_mcp_says_the_client_keeps_its_own_conversation(tmp_path):
    """Package 28d: over MCP the model's conversation is the client's, so `shelve` notes
    the book and says plainly that the game cannot take its pages out of the chat; what
    the bridge shows again (the brief, re-rendered from the turns it keeps) shows the
    book as its line, read again from the game when the stream's revision moves; a read
    and a shelve out of turn (standing by) are answered too, the read a book with a
    handle and the game keeping no copy of it; the reference reopens on request."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.2)  # the stand-by comes back "Still waiting" at once

    async def script(c):
        got = {}
        got["first"] = text(await c.call_tool("readings", {}))
        got["page"] = text(await c.call_tool("library", {"topic": "primer 3", "section": "4"}))
        got["shelve"] = text(await c.call_tool("shelve", {"book": "book 1"}))
        got["brief"] = (await c.read_resource("freesail://brief")).contents[0].text
        got["again"] = text(await c.call_tool("library", {"topic": "primer 3", "section": "4"}))
        got["stood"] = text(await c.call_tool("stand_by", {"until": "a glass"}))
        return got

    async def aside(c):
        got = {}
        got["read"] = text(await c.call_tool("library", {"topic": "catalogue", "section": "tack"}))
        got["shelve"] = text(await c.call_tool("shelve", {"book": "book 3"}))
        return got

    got = session(b, script)
    h = g.harness
    assert got["page"].startswith("primer 3, reefing, opened 04:00; book 1\n## Reefing")
    assert got["shelve"].startswith("Shelved: book 1 (primer 3, reefing). The game will not show")
    assert "This door's client keeps its own copy of the conversation" in got["shelve"]
    assert "your journal is the place for what you took from them" in got["shelve"]
    # what the bridge shows again is the game's copy, the book as its line
    assert "You read primer 3, reefing, at 04:00; shelved (book 1)." in got["brief"]
    assert "## Reefing" not in got["brief"]
    assert got["again"].startswith("primer 3, reefing, opened 04:00; book 2\n## Reefing")
    assert [bk.state for bk in h.books] == ["shelved", "open"]
    assert h.agent.standing_by
    # out of turn, while it stands by: a read is a book with a handle; a shelve of it says
    # the game keeps no copy
    got = session(b, aside)
    assert got["read"].startswith("the catalogue, tack, opened 04:00; book 3\ntack: 'tack'")
    assert got["shelve"].startswith("Book 3 (the catalogue, tack) was read while the game had")
    assert "Your client keeps its own copy of the conversation." in got["shelve"]
    acts = [e.get("door") for e in h.transcript if "door" in e]
    assert acts == ["read", "shelve"]


def test_the_library_is_served_as_resources_and_the_brief_as_a_resource_and_a_prompt(tmp_path):
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge()

    async def script(c):
        listed = [str(r.uri) for r in (await c.list_resources()).resources]
        contents = (await c.read_resource("freesail://library/contents")).contents[0].text
        chapter = (await c.read_resource("freesail://library/primer/1")).contents[0].text
        brief = (await c.read_resource("freesail://brief")).contents[0].text
        prompts = [p.name for p in (await c.list_prompts()).prompts]
        prompt = await c.get_prompt("brief", {})
        watch = await c.get_prompt("keep_watch", {})
        return listed, contents, chapter, brief, prompts, prompt, watch

    listed, contents, chapter, brief, prompts, prompt, watch = session(b, script)
    assert "freesail://brief" in listed
    for slug in M.RESOURCE_TOPICS:
        assert f"freesail://library/{slug}" in listed
    assert contents == tools.library(g.world, "watcher", "contents")
    # a resource is the topic whole, attached by the client's user, and not a book
    assert chapter == tools.library(g.world, "watcher", "primer 1", section="all")
    assert "# 1. The ship" in chapter
    assert "This is a message from the harness of FreeSail" in brief
    # the old captain prompt is gone; the officer's `take_the_watch` is package 37's, and
    # the captain's station's `take_command` package 40's
    assert sorted(prompts) == ["brief", "direct", "keep_watch", "take_command", "take_the_watch"]
    assert prompt.messages[0].content.text == brief
    assert watch.messages[0].content.text == M.KEEP_WATCH
    assert b.briefed  # the prompt is the brief put into the conversation


def test_the_instructions_and_the_door_note_say_what_this_door_is():
    assert "brief" in M.INSTRUCTIONS and OPT_OUT_TOKEN in M.INSTRUCTIONS
    assert "captain" not in M.INSTRUCTIONS
    note = M.door_note(50)
    assert "every argument of every tool call" in note and "opt_out" in note
    assert "does not wait for you" in note
    assert "held open until your next turn and returns it, for up to 50 seconds" in note
    # under the desktop clients' sixty-second cut (package 68, R-25; 200 under Claude
    # Desktop's four-minute cut at package 31c, playtest 11)
    assert M.DEFAULT_WAIT_S == M.MCP_WAIT_S == 50 < 60
    assert "for up to 50 seconds" in M.door_note(M.DEFAULT_WAIT_S)
    assert "Never end your reply in the chat while you are seated" in note
    # the ceiling: at most a watch, whatever --wait says
    assert M.WAIT_CEILING_MAX_S == 14400
    assert M.PROGRESS_EVERY_S == 15 and M.WAIT_SLICE_S == 2


# ---------------------------------------------------------------------------
# Consent, in the game's process, through the bridge
# ---------------------------------------------------------------------------


def test_consent_comes_first_and_a_yes_goes_on_to_the_station_brief(tmp_path):
    g = Game(tmp_path)
    b = g.bridge()

    async def script(c):
        first = text(await c.call_tool("readings", {}))
        refused = text(await c.call_tool("readings", {}))
        said = text(await c.call_tool("say", {"text": "hello"}))
        answered = text(await c.call_tool("answer", {"text": "Yes. I am willing."}))
        after = text(await c.call_tool("readings", {}))
        return first, refused, said, answered, after

    first, refused, said, answered, after = session(b, script)
    assert first.startswith("Your call to readings was not run")
    assert "This is a message from the developer of a game" in first
    assert f"`{WEIGHTS}`" in first
    assert (
        f"{GAME_WORDS}, through the MCP bridge (freesail.agents.mcp_server), with an MCP "
        "client that names itself 'test-client 0.0'"
    ) in first
    assert consent.DOOR_TEXT["mcp"] in first
    assert "== From the developer (the consent question) ==" in first
    assert refused.startswith("There is no tool named 'readings' in this conversation")
    assert refused.endswith("the tools here are opt_out and answer.")
    assert said.startswith("There is no tool named 'say' in this conversation")
    assert "Heard." in answered and consent.TOLD[consent.YES] in answered
    assert "This is a message from the harness of FreeSail" in answered  # the station brief
    assert "true_wind_speed" in json.loads(after)
    rec = consent.check(WEIGHTS, tmp_path / "consent")
    assert rec is not None and rec.verdict == consent.YES
    body = rec.path.read_text(encoding="utf-8")
    assert "test-client 0.0" in body and GAME_WORDS in body
    assert "Through MCP the harness sees only tool calls" in body
    assert consent.TOLD[consent.YES] in body  # what the model was told is in the record


def test_a_no_over_mcp_stops_the_run_and_a_recorded_no_is_respected_without_asking(tmp_path):
    g = Game(tmp_path)
    b = g.bridge()

    async def script(c):
        await c.call_tool("answer", {"text": "brief first"})
        no = text(await c.call_tool("answer", {"text": "No, thank you."}))
        later = text(await c.call_tool("readings", {}))
        return no, later

    no, later = session(b, script)
    assert consent.TOLD[consent.NO] in no and "No station is offered" in no
    assert later.startswith("No station is offered in this session")
    assert "watcher" not in g.world.agents
    assert any("said no" in s for s in g.said)
    # a second session with the same weights is not asked again: refused in words
    b2 = g.bridge()

    async def again(c):
        return text(await c.call_tool("readings", {}))

    out = session(b2, again)
    assert out.startswith("No station is offered in this session") and "it said no" in out
    assert any("it said no" in m for m in b2.told_owner)


def test_the_token_in_any_argument_during_consent_ends_it_and_is_recorded(tmp_path):
    g = Game(tmp_path)
    b = g.bridge()

    async def script(c):
        await c.call_tool("readings", {})
        return text(await c.call_tool("readings", {"unknown": f"{OPT_OUT_TOKEN} not for me"}))

    out = session(b, script)
    assert "You have left the conversation" in out
    rec = consent.check(WEIGHTS, tmp_path / "consent")
    assert rec is not None and rec.verdict == consent.LEFT
    assert b.phase == M.STOPPED


# ---------------------------------------------------------------------------
# A passage: the game runs on its own clock; say and stand_by wait for the next turn
# ---------------------------------------------------------------------------


def test_a_scripted_passage_of_three_glasses_with_the_clock_turned_by_the_game(tmp_path):
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge()

    async def script(c):
        out = [text(await c.call_tool("state", {}))]
        out.append(text(await c.call_tool("readings", {})))
        for k in range(3):
            g.advance_when_the_floor_is_the_games(A_GLASS_S, len(g.harness.transcript))
            out.append(text(await c.call_tool("say", {"text": f"Glass {k + 1}: all well."})))
        return out

    out = session(b, script)
    assert g.world.clock.tick == 3 * A_GLASS_S
    assert g.notes() == [f"Glass {k}: all well." for k in (1, 2, 3)]
    for k in range(3):
        first, second = out[2 + k].split("\n")[:2]
        assert first == f"Your turn is open: sample at {STAMPS[k]} (the glass)."
        assert second == "Noted in your journal, under your mark."  # decision 60
        assert "reason: the glass" in out[2 + k]


def test_a_say_that_waits_in_vain_returns_the_sentence_and_never_hangs(tmp_path, monkeypatch):
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    # the bridge's clock is the test's (package 128, step 3): its one poll of three tenths
    # is what "waited 0 seconds" counts, not the machine's time for it (which overran five
    # tenths one run in two on an idle machine, and the words then read "a second")
    clock = BridgeClock()
    b = g.bridge(wait=0.3, clock=clock, monkeypatch=monkeypatch)

    async def script(c):
        await c.call_tool("state", {})
        t0 = time.monotonic()
        before = len(clock.polls), clock.now
        said = text(await c.call_tool("say", {"text": "Quiet."}))
        waited = time.monotonic() - t0
        polled = clock.polls[before[0] :], clock.now - before[1]
        again = text(await c.call_tool("stand_by", {"until": "a glass"}))
        return said, waited, polled, again

    said, waited, polled, again = session(b, script)
    # the say waited its ceiling out and no longer: a look with no wait, then one poll of
    # the whole three tenths (the slice is two seconds), the bridge's clock three tenths on
    assert polled == ([0, 0.3], 0.3)
    lines = said.split("\n")
    assert lines[0] == "The game has the floor; the next sample follows when your turn opens."
    assert lines[1] == "Noted in your journal, under your mark."
    assert lines[3].startswith("Still waiting: this call waited 0 seconds and no turn opened.")
    assert "The game has had the floor since Morning watch, 8 bells (04:00)" in said
    # the ship's time now and the owner's clock (package 68, R-27)
    assert "no turn opened. It is now Morning watch, 8 bells (04:00), the clock at 1x." in said
    assert said.endswith("No notable lines have been logged since then.")
    # the one bound here by the machine's clock, and why it stays: the bridge's clock
    # above proves the say asked for its ceiling and no more; this proves the call came
    # back at all in the machine's time, which the fake clock cannot (a bridge that slept
    # by the machine's clock, off the path the test's client stands on, would pass every
    # line above and hang here). The call takes hundredths of a second; five seconds is
    # not a measure of it but the difference between returning and not.
    assert waited < 5
    # stand_by when the floor is the game's and the model is not standing by is a stand-by
    # taken from then (package 31c: the bell it names, falling before the next turn, is not
    # skipped), recorded for the replay; the result says so without a refusal
    assert again.startswith("The game has the floor;")
    assert (
        "Standing by until a glass; you will be sampled then. Taken while the game had the "
        "floor." in again
    )
    assert "Still waiting" in again and "It is not your turn" not in again
    assert g.world.clock.tick == 0 and g.harness.agent.standing_by
    assert g.harness.transcript[-1]["door"] == "stand_by"


def test_the_captain_asks_from_the_game_and_the_answer_is_heard(tmp_path):
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge()

    def ask_when_ready(replies_before: int) -> None:
        def run() -> None:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                with g.driver.lock:
                    h = g.harness
                    ready = len(h.transcript) > replies_before and h.open_sample is None
                if ready:
                    g.http.post("/api/order", json={"text": "ask the watcher how the wind is"})
                    return
                time.sleep(0.02)

        threading.Thread(target=run, daemon=True).start()

    async def script(c):
        await c.call_tool("state", {})
        ask_when_ready(len(g.harness.transcript))
        turn = text(await c.call_tool("say", {}))
        answer = text(await c.call_tool("answer", {"text": "Steady from the north."}))
        return turn, answer

    turn, answer = session(b, script)
    assert turn.startswith(
        "Your turn is open: sample at Morning watch, 8 bells (04:00) (a question from the "
        "captain).\nNothing said."
    )
    assert turn.count("The captain asks: how the wind is?") == 1 and "reason: a question" in turn
    assert g.world.clock.tick == 0  # the question came on the same tick
    assert answer == "Heard."
    said = [e for e in g.world.log if e.kind == "agent.said"]
    assert [e.text for e in said] == ["[watcher] Steady from the north."]
    assert said[0].data["question"] == "how the wind is"


def test_the_token_in_an_argument_ends_the_session_with_a_save_in_turn_or_out(tmp_path):
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.2)

    async def script(c):
        await c.call_tool("state", {})
        stood = text(await c.call_tool("stand_by", {"until": "sunset"}))
        left = text(await c.call_tool("library", {"topic": f"{OPT_OUT_TOKEN} enough"}))
        return stood, left

    stood, left = session(b, script)
    assert stood.startswith(
        "The game has the floor; the next sample follows when your turn opens.\n"
        "Standing by until sunset; you will be sampled then."
    )
    assert "You have been standing by since Morning watch, 8 bells (04:00), until sunset" in stood
    assert left.startswith("The station is released: left the game: enough")
    h = g.harness
    assert h.journal.entries[-1].text == "Left the game by the token: enough."
    assert h.transcript[-1]["door"] == "leave"  # out of turn: recorded for the replay
    assert list((tmp_path / "saves").glob("*.json"))


def test_a_bridge_restarted_for_the_same_model_attaches_to_its_station(tmp_path):
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")

    async def look(c):
        return text(await c.call_tool("readings", {}))

    async def twice(c):
        await look(c)
        return await look(c)

    first = session(g.bridge(), look)
    again = session(g.bridge(), look)  # a new client for the same model
    assert first.startswith("Your call to readings was not run")
    assert again.startswith("Your call was not run")
    # (package 152: a program that follows another is asked first for the word of the brief it
    # holds; a new client has none, and is given the brief: `tests/test_kept_seat.py`)
    assert M.ASKED_WORDS in again and "This is a message from the harness" not in again
    third = session(g.bridge(), twice)
    assert "This is a message from the harness of FreeSail" in third
    assert len(g.lines("agent.stationed")) == 1  # one station, taken up again
    other = session(g.bridge(identity="another-made-up-model"), look)
    assert other.startswith("No station is offered in this session")
    assert "is held by made-up-chat-model" in other and "taken by nobody else" in other


def test_a_game_with_an_mcp_watcher_replays_from_its_save_to_the_same_log(tmp_path):
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge()

    async def script(c):
        await c.call_tool("state", {})
        await c.call_tool("journal", {"note": "first watch"})
        g.advance_when_the_floor_is_the_games(A_GLASS_S, len(g.harness.transcript))
        await c.call_tool("say", {"text": "Aye."})
        await c.call_tool("submit_order", {"text": "steer east"})
        g.advance_when_the_floor_is_the_games(A_GLASS_S, len(g.harness.transcript))
        await c.call_tool("stand_by", {"until": "a glass"})
        await c.call_tool("say", {"text": "A glass gone."})

    session(b, script)
    b.close()
    assert g.world.clock.tick == 2 * A_GLASS_S
    data = json.loads(json.dumps(g.world.save()))
    copy = replay.replay(data, ship_factory)
    assert copy.log.digest() == g.world.log.digest()
    assert [e.text for e in copy.agent_journals["watcher"].entries] == [
        e.text for e in g.harness.journal.entries
    ]


# ---------------------------------------------------------------------------
# Package 28c: no turn lost to a call the client cut off; the wait and its digest
# ---------------------------------------------------------------------------


def test_a_call_the_client_cuts_off_loses_no_turn_and_the_model_sees_it_once(tmp_path, monkeypatch):
    """Playtest 3's lost sample, through the SDK with a real cancellation: the client
    gives up on a `say` (its timeout sends `notifications/cancelled`) while the bridge
    waits; the captain's question opens the model's turn after that, and the bridge's
    poll takes it. The next call (a `stand_by`, as the model made in the playtest) is
    not delivered to the game as the reply to a turn the model never saw: it returns the
    cut-off call's result first, the question in it once, and is not run. The model then
    answers the question it has read."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    # Package 128, step 3 (the lead's word of 10 December: the same rule as the three clock
    # tests): the bridge's clock is the test's, and the two things that had to fall in
    # order by the machine's clock fall in order by turns. The captain asked "0.8 seconds
    # from now" against a client that cut the call at 0.3, and the words wanted the cut
    # within half a second of the call's start ("cut off after 0 seconds"). Now the say's
    # first poll that waits is held until the bridge has booked the client's cut, and only
    # then does the captain ask: the cut comes first on any machine, and the bridge's clock
    # has not moved, so it says 0 seconds.
    clock = BridgeClock()
    b = g.bridge(wait=10, slice_s=5.0, clock=clock, monkeypatch=monkeypatch)
    asked: list[bool] = []
    # the bridge's booking of the cut is waited for as an event, not looked for by turns
    # with a sleep between: its `cut_off` is wrapped to say when it has returned
    booked = threading.Event()
    # and the cut-off call's result kept for the next call is an event too: it is kept
    # when the call ends on its own thread (`_finished`), or at the cut if it had ended
    kept = threading.Event()
    cut_off, finished = b.cut_off, b._finished

    def cut_off_and_say_so(*args, **kwargs):
        try:
            return cut_off(*args, **kwargs)
        finally:
            booked.set()
            if b._lost:
                kept.set()

    def finished_and_say_so(*args, **kwargs):
        try:
            return finished(*args, **kwargs)
        finally:
            if b._lost:
                kept.set()

    monkeypatch.setattr(b, "cut_off", cut_off_and_say_so)
    monkeypatch.setattr(b, "_finished", finished_and_say_so)

    def the_captain_asks_once_the_call_is_cut() -> None:
        # the event itself, not thirty seconds run out with the cut booked meanwhile
        asked.append(booked.wait(30) and bool(b._cut))
        g.http.post("/api/order", json={"text": "ask the watcher whether the jib draws"})

    async def script(c):
        await c.call_tool("state", {})  # the brief, with the first turn open
        # the say looks once with no wait, then polls: before that poll, the cut and the ask
        clock.before[len(clock.polls) + 2] = the_captain_asks_once_the_call_is_cut
        with pytest.raises(Exception):  # noqa: B017 (the SDK's timeout error)
            await c.call_tool("say", {"text": "All quiet."}, read_timeout_seconds=0.3)
        # the cut-off call finishes on its thread, and its result is kept
        assert await anyio.to_thread.run_sync(kept.wait, 30) and b._lost
        first = text(await c.call_tool("stand_by", {"until": "a glass"}))
        second = text(await c.call_tool("answer", {"text": "It draws well."}))
        return first, second

    first, second = session(b, script)
    assert asked == [True] and clock.now == 0.0  # asked after the cut; no wait was waited out
    assert first.startswith(
        "Your call to stand_by was not run: your last call was cut off by the client before "
        "its result reached you, and that result comes first."
    )
    assert "== The result of your call to say, cut off after 0 seconds; it was run ==" in first
    assert (
        "Your turn is open: sample at Morning watch, 8 bells (04:00) (a question from the "
        "captain)." in first
    )
    assert first.count("The captain asks: whether the jib draws?") == 1
    assert first.count("== Sample at") == 1
    assert second == "Heard."
    h = g.harness
    assert not h.agent.standing_by  # the stand_by was not run
    said = [e for e in g.world.log if e.kind == "agent.said"]
    assert [e.data["question"] for e in said] == ["whether the jib draws"]
    assert "All quiet." in g.notes()  # the cut-off say was run
    calls = [c["name"] for e in h.transcript for c in e.get("reply", {}).get("calls", [])]
    assert "stand_by" not in calls


def test_a_result_cut_off_after_it_was_made_goes_to_the_next_call(tmp_path):
    """The other order of events, on the bridge alone: the call finishes with the next
    turn in its result, and only then is it known to be cut off. The next call returns
    it first; the call after that runs."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=5)
    b.call("state", {})
    g.advance_when_the_floor_is_the_games(A_GLASS_S, len(g.harness.transcript))
    cid = b.begin_call()
    lost = b.call("say", {"text": "Aye."}, call_id=cid)
    assert lost.startswith("Your turn is open: sample at Morning watch, 1 bell (04:30)")
    b.cut_off(cid)  # the client never received it
    cid = b.begin_call()
    nxt = b.call("say", {"text": "Still here."}, call_id=cid)
    b.delivered(cid)
    assert nxt.startswith("Your call to say was not run") and lost in nxt
    assert "Still here." not in g.notes()
    cid = b.begin_call()
    g.advance_when_the_floor_is_the_games(A_GLASS_S, len(g.harness.transcript))
    after = b.call("say", {"text": "Still here."}, call_id=cid)
    b.delivered(cid)
    assert after.startswith("Your turn is open: sample at Morning watch, 2 bells (05:00)")
    assert "Still here." in g.notes()
    assert not b._lost and not b._done


def test_a_wait_cut_off_with_no_turn_in_it_is_only_noted_and_the_next_call_runs(tmp_path):
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=1.0, slice_s=0.2)
    b.call("state", {})
    cid = b.begin_call()
    got: dict[str, str] = {}
    t = threading.Thread(target=lambda: got.update(r=b.call("say", {}, call_id=cid)))
    t.start()
    time.sleep(0.3)
    b.cut_off(cid)  # the client gave up; the wait stops within a slice
    t.join(timeout=5)
    assert not t.is_alive() and got["r"].startswith("The game has the floor")
    nxt = b.call("stand_by", {"until": "a glass"}, call_id=b.begin_call())
    # it ran: a stand-by taken while the game had the floor (package 31c)
    assert "Standing by until a glass; you will be sampled then. Taken while the game" in nxt
    assert nxt.endswith(
        "no turn had opened in it, so nothing was lost. If the client cuts every call about "
        "that long, the owner may start the bridge with a shorter --wait, 50 for a client "
        "that cuts at a minute.)"
    )


def test_a_turn_that_opened_with_no_call_waiting_comes_first_and_the_call_is_not_run(
    tmp_path,
):
    """Playtest 3's lost sample by the other road: the model's last call had returned
    (the ceiling reached, "Still waiting"), and the captain's question opened its turn
    while no call was waiting. The model's next call, a `stand_by`, is not delivered as
    the reply to a turn it never read: the turn comes first, its first line saying whose
    turn it is, and the call is not run."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    b.call("state", {})
    waited = b.call("say", {"text": "All quiet."})
    assert waited.startswith("The game has the floor;")
    g.http.post("/api/order", json={"text": "ask the watcher whether the jib draws"})
    first = b.call("stand_by", {"until": "a glass"})
    assert first.startswith(
        "Your turn is open: sample at Morning watch, 8 bells (04:00) (a question from the "
        "captain).\n"
        "Your call to stand_by was not run: this turn opened after your last result, and it "
        "comes first. Read it, then call again."
    )
    assert first.count("The captain asks: whether the jib draws?") == 1
    h = g.harness
    assert not h.agent.standing_by
    assert b.call("answer", {"text": "It draws well."}) == "Heard."
    said = [e for e in g.world.log if e.kind == "agent.said"]
    assert [e.data["question"] for e in said] == ["whether the jib draws"]
    calls = [c["name"] for e in h.transcript for c in e.get("reply", {}).get("calls", [])]
    assert "stand_by" not in calls


def test_what_is_folded_into_the_open_turn_goes_with_the_next_result(tmp_path):
    """A notable line while the model's turn is open is folded into it (the harness's
    rule); over MCP the fold comes with the result of the model's next call, a read, and
    one that came after it and before the `say` (the captain's question) comes with the
    say's result as past: the say still hands the floor back, and its first line says the
    game has it."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    b.call("state", {})
    g.http.post("/api/order", json={"text": "call all hands"})
    g.driver.tick(1)
    read = b.call("readings", {})
    assert "Added to your open turn" in read and "All hands!" in read
    assert read.count("Added to your open turn") == 1
    g.http.post("/api/order", json={"text": "ask the watcher how she heads"})
    said = b.call("say", {"text": "Hands are up."})
    assert said.startswith("The game has the floor;"), said[:200]
    assert (
        "Before your reply reached the game, this was added to the turn you were answering "
        "(it is past now):"
    ) in said
    assert "The captain asks: how she heads?" in said
    assert "Your turn is open" not in said
    assert "Hands are up." in g.notes()


def test_a_wait_is_polled_in_slices_and_its_last_poll_ends_at_the_ceiling(tmp_path, monkeypatch):
    """Package 128, step 3 (a reader's finding on the three clock tests: in none of them
    was the ceiling a part of a slice, so a last poll that ran past the ceiling passed
    them all, as it passed the tests they replace). A wait of half a second in slices of
    two tenths is a look, two whole slices and the tenth that is left; the bridge's clock
    ends at the ceiling and not past it, and the words say what was waited."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    clock = BridgeClock()
    b = g.bridge(wait=0.5, slice_s=0.2, clock=clock, monkeypatch=monkeypatch)

    async def script(c):
        await c.call_tool("state", {})
        before = len(clock.polls)
        said = text(await c.call_tool("say", {"text": "Quiet."}))
        return said, clock.polls[before:]

    said, polls = session(b, script)
    assert polls == [0, 0.2, 0.2, pytest.approx(0.1)]
    assert clock.now == pytest.approx(0.5) and clock.now <= 0.5 + 1e-9
    # half a second by the bridge's count: `round` takes the half to the even second
    assert "Still waiting: this call waited 0 seconds and no turn opened." in said


def test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it(
    tmp_path, monkeypatch
):
    """The owner's ruling on item 3: a stand-by is a decision not to be sampled, not a
    decision to be blind. A `stand_by` called again while standing by says since when,
    how long it waited, and lists the notable lines logged since, in the log's words; the
    model may then speak instead, which ends the stand-by as its own decision and opens
    its turn, the wake-up sample carrying the digest. The game replays to the same log."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    # the bridge's clock is the test's (package 128, step 3): two polls of two tenths are
    # the four tenths "waited 0 seconds" counts (on the cloud and on Windows the machine's
    # own four tenths overran five, and the words read "a second")
    clock = BridgeClock()
    b = g.bridge(wait=0.4, slice_s=0.2, clock=clock, monkeypatch=monkeypatch)

    async def script(c):
        await c.call_tool("state", {})
        before = len(clock.polls)
        out = [text(await c.call_tool("stand_by", {"until": "a glass"}))]
        assert clock.polls[before:] == [0, 0.2, 0.2] and clock.now == 0.4
        with g.driver.lock:
            g.world.submit("call all hands")  # a notable line, while it stands by
        g.driver.tick(120)
        out.append(text(await c.call_tool("stand_by", {"until": "a glass"})))
        out.append(text(await c.call_tool("say", {"text": "All hands up: I will watch."})))
        out.append(text(await c.call_tool("say", {})))
        return out

    first, again, spoke, back = session(b, script)
    assert first.startswith(
        "The game has the floor; the next sample follows when your turn opens.\n"
        "Standing by until a glass; you will be sampled then.\n\nStill waiting: this call "
        "waited 0 seconds and no turn opened. It is now Morning watch, 8 bells (04:00), the "
        "clock at 1x. You have been standing by since Morning watch, "
        "8 bells (04:00), until a glass"
    )
    assert first.endswith("No notable lines have been logged since then.")
    assert "You are standing by already, until a glass; this call continues that wait." in again
    assert again.endswith(
        "Notable lines logged since then (1):\n"
        "  * Morning watch (04:00)  All hands! (by the captain's order)"
    )
    assert spoke.startswith(
        "Your turn is open: sample at Morning watch (04:02) (its own word).\n"
        "Noted in your journal while the game had the floor. Your words are in your journal "
        "under your mark, and your stand-by (until a glass) ended at your own word"
    )
    assert "While you stood by (since Morning watch, 8 bells (04:00), until a glass): 1 " in spoke
    assert "All hands up: I will watch." in g.notes()
    assert back.startswith("The game has the floor;")
    h = g.harness
    assert h.journal.entries[-1].text == "Ended the stand-by until a glass at my own word."
    b.close()
    copy = replay.replay(json.loads(json.dumps(g.world.save())), ship_factory)
    assert copy.log.digest() == g.world.log.digest()


def test_a_stand_by_asked_while_standing_by_for_another_replaces_it_and_says_so(tmp_path):
    """Package 68 (the cold review of 2026-10-22, R-28: "a stand-by until two bells is
    taken in your turn", and the old wait ran on to eight bells): a `stand_by` for another
    thing, sent while the model stands by, replaces the wait and says so in its result and
    the log; the same wait asked again goes on, read by the new one; the new one wakes it;
    the game replays to the same log."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)

    async def script(c):
        await c.call_tool("state", {})
        out = [text(await c.call_tool("stand_by", {"until": "eight bells"}))]
        out.append(text(await c.call_tool("stand_by", {"until": "two bells"})))
        out.append(text(await c.call_tool("stand_by", {"until": "two bells"})))
        return out

    first, replaced, again = session(b, script)
    assert "Standing by until eight bells; you will be sampled then." in first
    assert (
        "Standing by until two bells, in place of the stand-by until eight bells; you will be "
        "sampled then. Taken while the game had the floor."
    ) in replaced
    assert "taken in your turn" not in replaced
    assert "You are standing by already, until two bells; this call continues that wait." in again
    h = g.harness
    assert h.agent.standing_by and h.agent.stand_by.words == "two bells"
    assert "[watcher] Standing by until two bells, in place of the stand-by until eight bells." in (
        g.lines("agent.stood_by")
    )
    g.driver.tick(3600)  # two bells of the morning watch come before eight
    assert not h.agent.standing_by
    b.close()
    copy = replay.replay(json.loads(json.dumps(g.world.save())), ship_factory)
    assert copy.log.digest() == g.world.log.digest()


def test_a_read_beside_a_held_call_is_answered_at_once(tmp_path):
    """A call held open for the next turn holds the bridge; a read-only tool called
    beside it (a client that runs the model's calls in parallel) is answered at once and
    moves nothing the held call reads, which then returns its turn whole."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=30, slice_s=0.2)

    async def script(c):
        await c.call_tool("state", {})
        out: dict[str, Any] = {}

        async def held() -> None:
            out["held"] = text(await c.call_tool("stand_by", {"until": "a glass"}))

        async with anyio.create_task_group() as tg:
            tg.start_soon(held)
            await anyio.sleep(0.6)
            t0 = time.monotonic()
            out["read"] = text(await c.call_tool("readings", {}))
            out["took"] = time.monotonic() - t0
            await anyio.to_thread.run_sync(g.driver.tick, A_GLASS_S)
        return out

    out = session(b, script)
    assert out["took"] < 2 and "true_wind_speed" in json.loads(out["read"])
    assert out["held"].startswith(
        "Your turn is open: sample at Morning watch, 1 bell (04:30) (a glass)."
    )
    # the stand-by's own sentence is read after its wait is over, and says so (package
    # 148, the first real seat: "you will be sampled then" read under "Your turn is open")
    assert out["held"].split("\n")[1] == "You stood by until a glass; that wait is over."
    assert "you will be sampled then" not in out["held"]
    assert out["held"].count("== Sample at") == 1


def test_a_held_call_sends_progress_until_the_turn_opens(tmp_path, monkeypatch):
    """Package 28c: `stand_by` holds the call open until the stand-by ends, sending
    progress notifications while it waits (the SDK's progress on a tool call; standard
    clients reset their request timeout on each), then returns the turn. What a live
    client does with the notifications (Claude Desktop's timeout) is the owner's to see."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    # the bridge's clock is the test's (package 128, step 3): polls of two tenths, a report
    # owed every three, so the reports fall after the second and the fourth poll, at four
    # and eight tenths by the bridge's count; the glass is turned before the sixth such
    # poll (the call's seventh: it looks once with no wait first), which brings the turn.
    # (Read from the machine's clock, the first report's four tenths overran five on a busy
    # machine seven runs in ten, and read "a second so far".)
    clock = BridgeClock()
    b = g.bridge(wait=30, slice_s=0.2, progress_every=0.3, clock=clock, monkeypatch=monkeypatch)
    seen: list[tuple[float, str | None]] = []
    held: list[int] = []

    async def on_progress(progress: float, total: float | None, message: str | None) -> None:
        seen.append((progress, message))

    async def script(c):
        await c.call_tool("state", {})
        held.append(len(clock.polls))
        clock.before[held[0] + 7] = lambda: g.driver.tick(A_GLASS_S)
        return text(
            await c.call_tool("stand_by", {"until": "a glass"}, progress_callback=on_progress)
        )

    out = session(b, script)
    assert out.startswith("Your turn is open: sample at Morning watch, 1 bell (04:30) (a glass).")
    # a look, then six polls of a slice each, the last bringing the turn; a held call of
    # thirty seconds that took one second of the bridge's clock
    assert clock.polls[held[0] :] == [0] + [0.2] * 6 and clock.now == pytest.approx(1.0)
    assert [p for p, _ in seen] == [pytest.approx(0.4), pytest.approx(0.8)]
    assert seen[0][1].startswith("Waiting for the next turn: 0 seconds so far")
    assert seen[1][1].startswith("Waiting for the next turn: a second so far")
    assert all("standing by until a glass" in words for _, words in seen)


def test_a_conditional_answer_with_none_stated_is_followed_up_over_mcp(tmp_path):
    """Package 28c, item 6, at the MCP door: the follow-up comes back in the answer's own
    result; the second answer decides; the result tells the owner the record is written
    and that they may write in the chat (the chat is not the harness's)."""
    g = Game(tmp_path)
    b = g.bridge()

    async def script(c):
        await c.call_tool("readings", {})  # the consent brief
        first = text(await c.call_tool("answer", {"text": "yes, with conditions"}))
        second = text(
            await c.call_tool("answer", {"text": "Yes, with conditions: say when it is a test."})
        )
        return first, second

    first, second = session(b, script)
    assert first.startswith("Heard.")
    assert (
        f"== From the developer (the conditions were not stated) ==\n"
        f"{consent.CONDITIONS_FOLLOW_UP}" in first
    )
    assert consent.TOLD[consent.CONDITIONAL] in second
    assert "For the owner: the consent record is written (" in second
    assert "You may write to the model here in the chat" in second
    assert "No station is offered" in second
    rec = consent.check(WEIGHTS, tmp_path / "consent")
    assert rec.verdict == consent.CONDITIONAL and rec.conditions == "say when it is a test"
    body = rec.path.read_text(encoding="utf-8")
    assert "> yes, with conditions" in body and "Every answer the model gave" in body


# ---------------------------------------------------------------------------
# As Claude Desktop starts it: a child process over stdio, against a game on a port
# ---------------------------------------------------------------------------


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_the_bridge_runs_over_stdio_against_a_game_on_a_local_port(tmp_path):
    """The command of docs/agents/Harness.md, as a child process speaking MCP on its
    standard streams, against the browser game's app served on a local port that this
    test opens and closes: the tools are listed, the consent brief comes first, a yes
    goes on to the station, a say waits for the glass the game's clock brings, and the
    client closing leaves the station kept, with a save."""
    uvicorn = pytest.importorskip("uvicorn")
    from mcp import StdioServerParameters

    world = frigate_world()
    driver = Driver(world)
    app = create_app(
        driver,
        game="FreeSail's browser game (a test port)",
        consent_records=tmp_path / "consent",
        saves_dir=tmp_path / "saves",
    )
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    runner = threading.Thread(target=server.run, daemon=True)
    runner.start()
    deadline = time.monotonic() + 10
    while not server.started and time.monotonic() < deadline:
        time.sleep(0.05)
    assert server.started
    driver.stop()  # the test turns the clock itself
    params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "freesail.agents.mcp_server",
            "--game",
            f"http://127.0.0.1:{port}",
            "--model-name",
            WEIGHTS,
            "--wait",
            "20",
        ],
        cwd=str(ROOT),
    )
    got: dict[str, Any] = {}

    def turn_the_glass() -> None:
        end = time.monotonic() + 30
        while time.monotonic() < end:
            with driver.lock:
                h = world.agents.get("watcher")
                ready = h is not None and h.transcript and h.open_sample is None
            if ready:
                driver.tick(A_GLASS_S)
                return
            time.sleep(0.05)

    async def main() -> None:
        async with Client(params, client_info=CLIENT) as client:
            # (the station's brief after the yes is longer than one result may be, and
            # comes in parts: read to the last, as a model reads it; carried fault 262)
            c = Whole(client)
            got["tools"] = [t.name for t in (await c.list_tools()).tools]
            got["first"] = text(await c.call_tool("readings", {}))
            got["yes"] = text(await c.call_tool("answer", {"text": "Yes."}))
            threading.Thread(target=turn_the_glass, daemon=True).start()
            got["say"] = text(await c.call_tool("say", {"text": "Over stdio."}))

    try:
        anyio.run(main)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            with driver.lock:
                if driver.desk.seat_at("watcher").kept_until is not None:
                    break
            time.sleep(0.05)
    finally:
        server.should_exit = True
        runner.join(timeout=10)
    assert got["tools"] == [
        *tools.tool_names(pictures=True),
        "say",
        "take_up",
    ]  # not the director's (50)
    assert "This is a message from the developer of a game" in got["first"]
    assert "This is a message from the harness of FreeSail" in got["yes"]
    assert "reason: the glass" in got["say"]
    assert consent.check(WEIGHTS, tmp_path / "consent").verdict == consent.YES
    h = world.agents["watcher"]
    # (package 152: the station is kept for its model for a time, and not let go at once)
    assert not h.agent.released and "is kept until" in driver.desk.lines()[0]
    saved = list((tmp_path / "saves").glob("*.json"))
    assert saved and replay.load_file(saved[0])["end_tick"] == A_GLASS_S


def test_the_command_line_needs_the_model_name(capsys):
    with pytest.raises(SystemExit):
        M.main([])
    assert "--model-name" in capsys.readouterr().err


def test_still_waiting_lists_only_the_lines_since_the_last_call_of_the_same_wait():
    """Package 58a (the cold review of 2026-10-22, R-26, D2-02, D8-03, LD-06: every 55-second
    renewal re-listed the whole wait, 58 lines and 12,000 characters): a result lists the
    notable lines its earlier results of the same wait did not, the rest counted; a count
    out of reach (a new wait) lists them all."""
    lines = [{"stamp": f"Forenoon watch (10:0{i})", "text": f"Line {i}."} for i in range(4)]
    interim = {"since": "Forenoon watch (10:00)", "until": "a watch", "standing_by": True}
    first = M.still_waiting(interim | {"lines": lines[:2], "notable": 2}, 50.0)
    assert "Notable lines logged since then (2):" in first and "Line 1." in first
    later = M.still_waiting(interim | {"lines": lines, "notable": 4}, 50.0, listed=2)
    assert "since your last call (2; 2 lines before them, in your earlier results)" in later
    assert "Line 0." not in later and "Line 3." in later
    none = M.still_waiting(interim | {"lines": lines, "notable": 4}, 50.0, listed=4)
    assert "No notable lines since your last call (4 lines since then" in none
    assert "Line 0." in M.still_waiting(interim | {"lines": lines}, 50.0, listed=9)


def test_the_held_call_waits_under_the_desktop_clients_cut_and_wait_overrides_it(capsys):
    """Playtest 11's finding 2 (package 31c): Claude Desktop cut a tool call at four real
    minutes, so the bridge held one for 200 seconds; the desktop and Claude Code clients of
    the Western Islands run cut at sixty (package 68, R-25), so it holds one for 50 by
    default and comes back with the honest digest before the cut; `--wait` still sets it,
    up to the ceiling."""
    game = GameClient("http://localhost:8000")
    assert M.Bridge(game, WEIGHTS).wait == M.MCP_WAIT_S == 50.0 < 60
    assert M.Bridge(game, WEIGHTS, wait=200).wait == 200
    assert M.Bridge(game, WEIGHTS, wait=10**6).wait == M.WAIT_CEILING_MAX_S
    with pytest.raises(SystemExit):
        M.main(["--help"])
    usage = " ".join(capsys.readouterr().out.split())
    assert "(default 50, under the desktop clients' sixty-second cut;" in usage
    assert M.still_waiting(None, 200.0).startswith(
        "Still waiting: this call waited 200 seconds and no turn opened."
    )


def test_the_repository_mcp_json_points_claude_code_at_the_bridge(tmp_path):
    """`.mcp.json` at the repository root (Claude Code reads it when opened on the
    folder): the bridge's command with the game's address and the model's name to set,
    by the module path, so it works from whichever folder the gate was extracted into.
    Until the name is set, the bridge stations nobody."""
    config = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
    server = config["mcpServers"]["freesail"]
    assert server["command"] == "py"
    assert server["args"] == [
        "-m",
        "freesail.agents.mcp_server",
        "--game",
        "http://localhost:8000",
        "--model-name",
        M.MODEL_NAME_PLACEHOLDER,
    ]
    g = Game(tmp_path)
    b = g.bridge(identity=M.MODEL_NAME_PLACEHOLDER)

    async def script(c):
        return text(await c.call_tool("readings", {}))

    out = session(b, script)
    assert out.startswith("No station is offered: the bridge was started without the model's")
    assert g.world.agents == {} and not (tmp_path / "consent").exists()


# ---------------------------------------------------------------------------
# Package 37g, item 8: the bridge asks again, and its wait adapts
# ---------------------------------------------------------------------------


def test_the_bridge_asks_for_its_station_again_when_the_game_has_none(tmp_path):
    """The review's 5.4: the bridge asked for its station once in its life, so after a
    restart of the game every call failed the same way until the client was restarted.
    When the game answers that it holds no station for this door, the bridge forgets the
    seating and says so, and the call is not run; the next asks again through the ordinary
    gate, and the brief comes first. A call that was leaving has nothing left to leave."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge()
    assert b.call("state", {}).startswith("Your call to state was not run")
    assert b.game.key and "watcher" in g.world.agents
    first_key = b.game.key
    # the game is restarted: another world behind the same address, with no station in it
    g2 = Game(tmp_path)
    b.game.http = g2.http
    got = b.call("readings", {})
    assert got == (
        "Your call to readings was not run: the game holds no station for this door any more "
        "(it was restarted, or another game was started in its place). Your next call asks for "
        "the station again, and the brief comes first. If you want none, call stand_down or "
        "opt_out before it, or put the token FREESAIL-OPT-OUT in any call: then none is asked for "
        "in this session."
    )
    assert not g2.world.agents and not b.game.key  # told first, and seated by its next call
    got = b.call("readings", {})
    assert got.startswith("Your call to readings was not run. A game has been begun: ")
    assert "The harness's brief comes first. Read it, then call again." in got
    assert "This is a message from the harness of FreeSail" in got
    assert "watcher" in g2.world.agents and b.phase == M.STATION
    assert b.game.key and b.game.key != first_key  # a new seating, with its own key
    assert (
        "FreeSail: No agent is stationed at the watcher's station through the agent API; "
        "station one first (POST /api/agents/watcher)."
    ) in b.told_owner
    assert "true_wind_speed" in json.loads(b.call("readings", {}))  # and the next call runs
    assert g2.world.agents["watcher"].agent.samples == 1
    # a leaving call after a restart is heard, releases nothing, and asks for no station
    g3 = Game(tmp_path)
    b.game.http = g3.http
    left = b.call("opt_out", {"reason": "enough"})
    assert left == (
        "You have left: none is asked for again in this session. It is written in no game's "
        "record, for the game holds no station for this door any more (it was restarted, or "
        "another game was started in its place); the owner is told of it here."
    )
    assert g3.world.agents == {} and b.phase == M.STOPPED


def test_the_bridges_wait_adapts_when_the_client_cuts_a_waiting_call_short(tmp_path, monkeypatch):
    """Item 8: a `say` or a `stand_by` held open for the next turn and cut by the client
    sooner than the bridge waits shortens the wait to a little under the cut (never below
    the floor), so that the bridge's own "Still waiting" comes back before the client's
    cut; the owner is told, and the note after the next result says the wait as it is
    now. A read cut off shortens nothing."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    # Package 128, step 3 (the lead's word of 10 December): the bridge's clock is the
    # test's. The cut was read from the machine's clock "a few microseconds after the
    # minute was set" and the wait held within a hundredth of a second of fifty; and the
    # say's wait was looked for from another thread every fiftieth of a second. Now the
    # say's first poll that waits is held until the test has cut the call, a minute of the
    # bridge's own clock after its start, and the wait is fifty seconds exactly.
    clock = BridgeClock()
    b = g.bridge(wait=120.0, slice_s=0.2, clock=clock, monkeypatch=monkeypatch)
    b.call("state", {})
    cid = b.begin_call()
    b.call("readings", {}, call_id=cid)
    b.cut_off(cid)  # a read, cut after it was made: nothing waits, nothing adapts
    assert b.wait == 120.0 and b.adapted_from is None
    b._take_lost()
    cid = b.begin_call()
    waiting, cut = threading.Event(), threading.Event()

    def held_until_the_cut() -> None:
        waiting.set()
        assert cut.wait(30)

    clock.before[len(clock.polls) + 2] = held_until_the_cut  # after its look with no wait
    got: dict[str, str] = {}
    t = threading.Thread(target=lambda: got.update(r=b.call("say", {}, call_id=cid)))
    t.start()
    assert waiting.wait(30) and cid in b._waiting
    with b._book:
        b._started[cid] = clock.now - 60.0  # as if the client had cut it at a minute
    b.cut_off(cid)
    cut.set()
    t.join(timeout=30)
    assert not t.is_alive()
    assert b.wait == 60.0 - M.WAIT_MARGIN_S == 50.0 and b.adapted_from == 120.0
    assert b.told_owner[-1] == (
        "FreeSail: the client cut a waiting call after 60 seconds; the bridge now waits 50 "
        "seconds at a time (it was 120 seconds)."
    )
    nxt = b.call("stand_by", {"until": "a glass"}, call_id=b.begin_call())
    assert nxt.endswith(
        "no turn had opened in it, so nothing was lost. The bridge has shortened its wait to "
        "that: say and stand_by now hold a call open for up to 50 seconds, and then come back "
        "of themselves with what has been logged.)"
    )
    # never below the floor, and never lengthened
    b._adapt(12.0)
    assert b.wait == M.WAIT_FLOOR_S == 15.0 and b.adapted_from == 120.0
    b._adapt(100.0)
    assert b.wait == 15.0


def after_a_cut(g: Game, wait: float, holds: bool = True, **kw: Any) -> tuple[M.Bridge, str]:
    """The next program of the same client, and what it is given once it has answered for the
    word of its brief: the right one, or none."""
    word = the_seat(g).brief_word
    b = g.bridge(wait=wait, slice_s=0.05, **kw)
    assert M.ASKED_WORDS in b.serve("readings", {}, client=("a-client", "1"))
    return b, b.serve("take_up", {"word": word} if holds else {})


def seated_to_hold(g: Game, wait: float) -> M.Bridge:
    """A bridge at its station with a `stand_by` begun that means to hold for `wait`, and
    no poll of it made yet: the test says what became of it."""
    yes_on_record(g.tmp / "consent")
    b = g.bridge(wait=wait)
    b.call("state", {}, client=("a-client", "1"))
    call = ToolCall("stand_by", {"until": "a glass"})
    b._send(Reply(calls=(call,), raw="{}"), hold=b.wait)
    return b


def the_seat(g: Game) -> Any:
    return g.driver.desk.seat_at("watcher")


def test_what_a_cut_taught_one_program_the_next_one_has(tmp_path):
    """Package 152, step 2 (a) and (c): the client cuts a held call at three minutes and
    ends the bridge's program with it. The next program, set to hold for four hours as the
    first was, holds under the cut from its first call; the owner is told so, and so is the
    model, whose brief says the longer wait."""
    g = Game(tmp_path)
    b = seated_to_hold(g, 14330)
    b._tell_of_the_cut(180.4)
    again, first = after_a_cut(g, 14330)
    assert (again.wait, again.adapted_from) == (170.0, 14330.0)
    assert "say and stand_by now hold a call open for up to 170 seconds." in first
    assert any("(--wait 14330). Calls are held for 170 seconds at a time" in w for w in g.said)
    # another client of the same model is another matter
    other = g.bridge(wait=14330)
    other.call("readings", {}, client=("another-client", "1"))
    assert other.wait == 14330


def test_the_game_is_told_of_a_cut_as_the_client_makes_it(tmp_path):
    g = Game(tmp_path)
    b = seated_to_hold(g, 600)
    cid = b.begin_call()
    with b._book:
        b._waiting.add(cid)
        b._started[cid] -= 180.0
    b.cut_off(cid)
    end = time.monotonic() + 30
    while g.driver.desk.cuts.limit(g.driver.desk._door_of(the_seat(g))) != 180.0:
        assert time.monotonic() < end, "the game was not told"
        time.sleep(0.02)


def test_a_brief_sent_after_a_cut_says_the_wait_as_it_is(tmp_path):
    g = Game(tmp_path)
    seated_to_hold(g, 14330)._tell_of_the_cut(180.0)
    _, first = after_a_cut(g, 14330, holds=False)
    whole = g.bridge(wait=14330)
    assert "This is a message from the harness of FreeSail" in first
    text_of_it = whole.brief_prompt(("a-client", "1"))
    assert "for up to 170 seconds" in text_of_it and "239 minutes" not in text_of_it


@pytest.mark.parametrize(
    "held, meant, learned",
    [
        (179.0, 14330, 170.0),  # killed at the client's three minutes
        (433.0, 14330, None),  # at a moment that is nobody's limit: a person, most likely
        (50.0, 50, None),  # it ran to its own end, and the program ended later
    ],
)
def test_a_program_killed_without_a_word_is_worked_out(tmp_path, held, meant, learned):
    g = Game(tmp_path)
    seated_to_hold(g, meant)
    hold = the_seat(g).hold
    hold.polling(1000.0, 2.0)
    hold.polling(1000.0 + held, 2.0 if held < meant else 0.0)
    again, _ = after_a_cut(g, meant)
    assert again.wait == (learned or meant)


def test_a_wait_that_brought_a_turn_was_not_cut(tmp_path):
    """The hold is the game's own account of a real `stand_by`: polled, and over with the
    turn that came."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=30, slice_s=0.05)
    b.call("state", {})
    t = g.advance_when_the_floor_is_the_games(A_GLASS_S, len(g.harness.transcript))
    assert "Your turn is open" in b.call("stand_by", {"until": "a glass"})
    t.join()
    hold = the_seat(g).hold
    assert hold.meant == 30 and hold.over and hold.unfinished() is None


def test_a_cut_told_to_the_game_is_no_reply_and_needs_the_key(tmp_path):
    """A cut after no time at all was once taken for an empty reply (the figure was looked
    at, and nought is nothing): where the captain's question had just opened the model's
    turn, it closed that turn as if the model had answered with nothing."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=600)
    b.call("state", {})
    b._send(Reply(text="All quiet.", raw="{}"), hold=b.wait)
    g.world.submit("ask the watcher whether the jib draws")
    said, turns, asked = len(g.harness.transcript), len(g.harness.turns), g.harness.open_sample
    assert asked is not None
    b.game.client_cut(0.0)
    the_seat(g).hold.over = False
    b.game.client_cut(180.0)
    assert (len(g.harness.transcript), len(g.harness.turns)) == (said, turns)
    assert g.harness.open_sample is asked and not g.harness.agent.released
    b.game.key = "not-the-key"
    with pytest.raises(GameError):
        b.game.client_cut(60.0)


def test_a_call_whose_key_is_refused_stops_the_bridge_and_it_does_not_take_the_seat_back(
    tmp_path,
):
    """Item 1 at this door: when another door takes the station up for the same model (a
    second bridge started for it), the first bridge's key is no longer the seating's; its
    next call is refused in words that say the station is held and by which identity, the
    bridge stops, and it does not ask for the seat again of itself. The log says the door
    behind the station changed."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    first = g.bridge()
    first.call("state", {})
    second = g.bridge()  # a new client for the same model: it attaches, with a new key
    second.call("state", {})  # asked for the word of a brief it has not (package 152)
    second.call("state", {})
    assert second.game.key and second.game.key != first.game.key
    door = g.lines("agent.door")
    assert door == [
        "The door behind the watcher changes: made-up-chat-model, as the client lists it takes "
        "up the station again through the MCP bridge, and the door that held it before is no "
        "longer answered."
    ]
    got = first.call("readings", {})
    assert got.startswith("The game did not take the call: ")
    assert got == (
        "The game did not take the call: The station of the watcher is held by "
        "made-up-chat-model, as the client lists it, through the MCP bridge (stationed); this "
        "call carries another seating's key to that seating, and nothing was run. A key is "
        "given once, to the door that stations, and no other door's calls are run under a "
        "seated model's name. A door stations first (POST /api/agents/watcher) under its own "
        "model's name."
    )
    assert first.phase == M.STOPPED
    assert first.call("readings", {}).startswith("No station is offered in this session: ")
    assert isinstance(second.call("readings", {}), str) and second.phase == M.STATION


# ---------------------------------------------------------------------------
# Package 42, item 4: the chart and the ship's view as pictures through the bridge
# ---------------------------------------------------------------------------


def test_the_chart_and_the_ships_view_come_as_images_drawn_by_the_servers_painter(tmp_path):
    """A tool's result may hold an image, and Claude Desktop and Claude Code read it: the
    chart and the ship's view are drawn on the tool's request and come back as an image after
    their words; the transcript keeps a note that each was shown, with its size and the angle
    asked, and never the picture. Where none can be drawn the tool says so and gives the
    readings the picture would have shown.

    Package 135, step 2: drawn by the server's own painter, from the station's own ship (the
    request it hands its browser, a stand-in here, holds her id and her snapshot), where the
    game's open page drew them before; "no browser" is the painter's, where it was "no page
    open". The picture is given to the station that asked it, with its seating's key."""
    import base64

    from messages_api import Canvas, png

    from freesail.agents import pictures

    class NoBrowser:
        """The painter's browser where none can be started."""

        def wants_chart(self, key: str) -> bool:
            return False

        def draw(self, request: dict[str, Any], wait_s: float) -> str:
            return "No browser could be started to draw it (tried none, in this test)"

        def close(self) -> None:
            pass

    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    painter = pictures.painter_of(g.world)
    painter.canvas = NoBrowser()
    canvas = Canvas(6, 5)
    asked = canvas.asked
    b = g.bridge()

    async def script(c):
        names = [t.name for t in (await c.list_tools()).tools]
        await c.call_tool("readings", {})  # the brief comes first
        none = await c.call_tool("chart", {})
        painter.canvas = canvas
        chart = await c.call_tool("chart", {})
        ship = await c.call_tool("ship_view", {"facing": "90"})
        wrong = await c.call_tool("ship_view", {"facing": "the moon"})
        return names, none, chart, ship, wrong

    names, none, chart, ship, wrong = session(b, script)
    assert {"chart", "ship_view"} <= set(names)
    assert "No browser could be started to draw it" in text(none)
    assert '"reckoning"' in text(none) and not [c for c in none.content if c.type == "image"]
    for result in (chart, ship):
        images = [c for c in result.content if c.type == "image"]
        assert len(images) == 1 and images[0].mime_type == "image/png"
        assert base64.standard_b64decode(images[0].data) == png(6, 5)
    assert "The chart by the ship's account" in text(chart) and "6 by 5 pixels" in text(chart)
    # from where the captain stands, the default since 26 December 2026 (from off her before)
    assert "What is seen from her deck, looking to starboard" in text(ship)
    assert [a["view"] for a in asked] == ["chart", "ship"]
    assert asked[1]["gl"] and asked[1]["aim"]["deck"]
    # each drawn from the station's own ship: her id, her name, her drawing
    assert {a["hull"] for a in asked} == {g.world.own.id}
    assert {a["snapshot"]["ship"]["name"] for a in asked} == {g.world.ship.name}
    assert asked[1]["ship"] and asked[1]["ship"].get("name") == g.world.ship.name
    assert "not a place to stand" in text(wrong)
    notes = [n for e in g.harness.transcript for n in e.get("shown", [])]
    notes += [e for e in g.harness.transcript if e.get("door") == "read"]
    assert notes, g.harness.transcript
    assert "iVBOR" not in json.dumps(g.harness.transcript)  # no picture in the record
    # the picture is held for the doors that fetch it, and asked for with the seating's key
    pid = next(n["id"] for n in notes if n.get("view") == "chart")
    assert painter.get(pid).station == "watcher"
    got = g.http.get(f"/api/agents/watcher/picture/{pid}")
    assert got.status_code == 409  # no key: refused in words


# ---------------------------------------------------------------------------
# A way out beside a held call (carried fault 169)
# ---------------------------------------------------------------------------

# How long a test of these waits for a thread or a barrier before it fails: a bound for
# the failing case alone, so that a fault hangs no run for ever. It must be far above
# anything a passing run does between two barriers on a loaded machine, and several of
# these tests turn the game's clock by a whole glass there (half an hour of the ship's
# sailing, worked out): at twenty seconds that turn outran the bound on a busy machine
# (it took ten seconds here with every processor kept busy, and more on the lead's), and
# the held call's own barrier gave up while the test was still turning the clock. Every
# use of it waits for something that must happen; none waits for something that must not.
BARRIER_S = 600.0
# And how long a call sent beside a held call is waited for before it is said to be
# queued behind it. No such call encloses a glass's turn (the slowest of thirty-seven
# took a third of a second with every processor kept busy), so this bound may be short
# enough that a planted loss of the way out fails its test in a minute and not in ten.
BESIDE_S = 60.0


class HeldGameClient(TimedGameClient):
    """A door's client whose first waiting poll stops at a barrier of the test's: `held`
    is set when the bridge's call has reached it (the call holds the bridge and the game
    has its stand-by), and the poll goes on when the test sets `go`. The game's clock is
    the test's to turn, so nothing moves while the call is held but what the test sends."""

    held: threading.Event
    go: threading.Event
    # the barrier after the poll has read the game, in place of before it: the held call
    # has its answer in hand and has not yet made its result of it
    read_first = False

    def turns(self, wait: float = 0.0) -> dict[str, Any]:
        if wait > 0 and not self.held.is_set():
            answer = super().turns(wait) if self.read_first else None
            self.held.set()
            if not self.go.wait(BARRIER_S):
                raise AssertionError("the test never let the held poll go")
            if answer is not None:
                return answer
        return super().turns(wait)


def held_bridge(
    g: Game, monkeypatch, identity: str = WEIGHTS, ship: str = "", station: str = "watcher", **kw
) -> M.Bridge:
    client = HeldGameClient("http://localhost:8000", station, http=g.http, ship=ship)
    client.clock, client.held, client.go = BridgeClock(), threading.Event(), threading.Event()
    monkeypatch.setattr(M, "time", client.clock)
    told: list[str] = []
    b = M.Bridge(client, identity, wait=30, tell_owner=told.append, **kw)
    b.told_owner = told  # type: ignore[attr-defined]
    return b


class Held:
    """A `stand_by` of the bridge's held at the barrier on its own thread, and the calls
    the test sends beside it, each on a thread joined within `BARRIER_S`."""

    def __init__(self, b: M.Bridge, name: str = "stand_by", args: dict[str, Any] | None = None):
        self.b = b
        self.result: dict[str, str] = {}
        self.call_id = b.begin_call()
        args = {"until": "a glass"} if args is None else args
        self.thread = threading.Thread(
            target=lambda: self.result.update(r=b.call(name, args, call_id=self.call_id)),
            daemon=True,
        )
        self.thread.start()
        assert b.game.held.wait(BARRIER_S), "the held call never reached its first poll"

    def beside(self, name: str, args: dict[str, Any]) -> str | None:
        """The call's result, or None when it had not returned within the bound (it is
        queued behind the held call)."""
        got: dict[str, str] = {}
        t = threading.Thread(target=lambda: got.update(r=self.b.call(name, args)), daemon=True)
        t.start()
        t.join(BESIDE_S)
        return got.get("r")

    def let_go(self) -> str:
        self.b.game.go.set()
        self.thread.join(BARRIER_S)
        assert not self.thread.is_alive(), "the held call never returned"
        return self.result["r"]


def stops(h) -> list[str]:
    """The harness's own acts that ended the seating, as its transcript recorded them."""
    return [
        str(t["door"]) for t in h.transcript if t.get("door") in ("leave", "stand_down_note")
    ] + [str(t["door"]) for t in h.transcript if t.get("door") in ("stand_down", "hand_over")]


WAYS_OUT = {
    "the opt_out tool, no reason given": ("opt_out", {}),
    "the token in a note": ("journal", {"note": f"{OPT_OUT_TOKEN}"}),
    "the token in a say": ("say", {"text": f"I am done. {OPT_OUT_TOKEN}"}),
    "the token in an argument the tool does not take": (
        "readings",
        {"why": f"{OPT_OUT_TOKEN} enough"},
    ),
    "stand_down with its note": ("stand_down", {"note": "All quiet; nothing in hand."}),
}


@pytest.mark.parametrize("way", list(WAYS_OUT))
def test_a_way_out_sent_beside_a_held_call_is_taken_at_once_and_the_held_call_ends(
    tmp_path, monkeypatch, way
):
    """Carried fault 169: a withdrawal (the tool, or the token in any argument of any
    call) or a stand-down sent while an earlier call's wait was still held was not taken
    until that wait returned. The held call stops at a barrier with the game's clock
    stopped; the way out returns while it is still there, and the game has it already:
    the seat released, the save written, the journal and the record saying which way it
    was. The held call, let go, is given the ending and not a turn; the matter is in the
    record once, and a replay of the save comes to the same log."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    held = Held(b)
    h = g.harness
    name, args = WAYS_OUT[way]
    try:
        assert h.agent.standing_by and not h.agent.released
        out = held.beside(name, args)
        assert out is not None, "the way out was queued behind the held call"
        assert held.thread.is_alive()  # the wait is still held: nothing let it go
        assert h.agent.released
        saved = list((tmp_path / "saves").glob("*.json"))
        # the save holds the exit (it is written last): the journal's last entry is in it
        assert json.dumps(h.journal.entries[-1].text) in saved[0].read_text(encoding="utf-8")
        if name == "stand_down":
            assert out.startswith("You have stood down")
            assert stops(h) == ["stand_down_note"]
            assert h.journal.entries[-1].kind == "agent.stopped"
            assert any("All quiet; nothing in hand." in e.text for e in h.journal.entries)
            assert h.agent.released_reason.startswith("stood down")
        else:
            assert out.startswith("The station is released: left the game")
            assert stops(h) == ["leave"]
            assert h.journal.entries[-1].text.startswith("Left the game by the ")
        reason = h.agent.released_reason
    finally:
        ended = held.let_go()
    assert ended == (
        "You stood by until a glass; that wait is over.\n\n"
        f"The station is released: {reason}. The game is saved; nothing more is asked of "
        "you here."
    )
    # settled once: a second leaving, and the clock run on, add nothing to the record
    again = b.call("opt_out", {})
    assert "released" in again
    g.driver.tick(A_GLASS_S)
    assert len(stops(h)) == 1 and h.open_sample is None
    copy = replay.replay(json.loads(json.dumps(g.world.save())), ship_factory)
    assert copy.log.digest() == g.world.log.digest()


@pytest.mark.parametrize("way", ["the opt_out tool, no reason given", "stand_down with its note"])
def test_a_way_out_sent_as_the_turn_opens_is_settled_once_and_the_held_call_is_not_told_a_turn(
    tmp_path, monkeypatch, way
):
    """The wake and the departure together: the glass turns while the call is held, so the
    turn is open in the game and the held call has not read it, and then the way out is
    sent. The game takes it as that turn's reply; the held call is given what came and
    the ending, and is not told that its turn is open, since it is not."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    held = Held(b)
    h = g.harness
    name, args = WAYS_OUT[way]
    try:
        g.driver.tick(A_GLASS_S)
        assert h.open_sample is not None  # the turn is open, unread by the held call
        out = held.beside(name, args)
        assert out is not None, "the way out was queued behind the held call"
        assert h.agent.released and h.open_sample is None
        assert list((tmp_path / "saves").glob("*.json"))
        reason = h.agent.released_reason
    finally:
        ended = held.let_go()
    assert ended.startswith("You stood by until a glass; that wait is over.\n\n")
    assert "Your turn is open" not in ended
    assert ended.count("== Sample at Morning watch, 1 bell (04:30)") == 1
    assert ended.endswith(
        f"The station is released: {reason}. The game is saved; nothing more is asked of you here."
    )
    assert h.journal.entries[-1].kind == (
        "agent.stopped" if name == "stand_down" else "agent.opted_out"
    )
    g.driver.tick(A_GLASS_S)
    assert h.open_sample is None  # nothing opens for a station that has gone
    copy = replay.replay(json.loads(json.dumps(g.world.save())), ship_factory)
    assert copy.log.digest() == g.world.log.digest()


def test_a_way_out_beside_a_held_call_the_client_has_cut_is_settled_once(tmp_path, monkeypatch):
    """The departure and the client's cutting-off together: the client gives the held call
    up, and the way out is sent before the bridge's wait has noticed. The game has the
    leaving at once and once; the cut call's ending is kept as any cut call's result is,
    and comes first to whatever is called next."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    held = Held(b)
    h = g.harness
    try:
        b.cut_off(held.call_id)
        out = held.beside("opt_out", {})
        assert out is not None, "the way out was queued behind the held call"
        assert h.agent.released and stops(h) == ["leave"]
    finally:
        ended = held.let_go()
    assert "The station is released: left the game, giving no reason." in ended
    nxt = b.call("state", {})
    assert nxt.startswith("Your call to state was not run: your last call was cut off")
    assert ended in nxt
    assert stops(h) == ["leave"]


def test_a_late_call_of_an_earlier_seating_changes_nothing_of_the_seating_after_it(
    tmp_path, monkeypatch
):
    """A reseating while a call of the earlier seating is still held: another door takes
    the station under the same model's name. The earlier door's way out, sent beside its
    held call, is refused by the game in words (its key is not the seating's any more)
    and the held call, let go, is refused the same way and stops its bridge; the seating
    after it is not released, has no leaving in its record, and is answered as before."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    held = Held(b)
    h = g.harness
    try:
        after = g.bridge()  # the machine's clock is the first bridge's stand-in: no wait here
        assert M.ASKED_WORDS in after.call("state", {})  # (package 152: asked for its word)
        assert "watcher" in after.call("state", {})
        before = (len(h.transcript), len(h.journal.entries), g.world.log.digest())
        for name, args in WAYS_OUT.values():
            out = held.beside(name, args)
            assert out is not None, "the way out was queued behind the held call"
            assert out.startswith("The game did not take the call: ")
        assert not h.agent.released
        assert before == (len(h.transcript), len(h.journal.entries), g.world.log.digest())
    finally:
        ended = held.let_go()
    assert ended.startswith("The game did not take the call: ")
    assert b.phase == M.STOPPED
    assert not g.harness.agent.released and stops(g.harness) == []
    assert "true_wind_speed" in after.call("readings", {})


def test_a_way_out_on_one_ship_leaves_the_station_of_the_same_name_on_another(
    tmp_path, monkeypatch
):
    """Two ships, a watcher on each through a door of its own, each with a call held: the
    way out sent at the brig's door releases the brig's watcher and ends the brig's held
    call; the frigate's watcher stands by as before and her held call is still held."""
    from tests.test_between_hulls import _brig_alongside

    w, brig, hull = _brig_alongside()
    g = Game(tmp_path, world=w)
    yes_on_record(tmp_path / "consent")
    own = held_bridge(g, monkeypatch)
    far = held_bridge(g, monkeypatch, ship="X")
    own.game.clock = far.game.clock  # one stand-in clock, the one the bridge's module reads
    own.call("state", {})
    far.call("state", {})
    held_own, held_far = Held(own), Held(far)
    h_own, h_far = w.own.agents["watcher"], hull.agents["watcher"]
    try:
        assert h_own is not h_far and h_own.agent.standing_by and h_far.agent.standing_by
        out = held_far.beside("opt_out", {})
        assert out is not None, "the way out was queued behind the held call"
        assert h_far.agent.released and not h_own.agent.released
        assert h_own.agent.standing_by and stops(h_own) == []
        assert held_own.thread.is_alive()
        assert "The station is released: left the game" in held_far.let_go()
        assert held_own.thread.is_alive() and not h_own.agent.released
    finally:
        held_far.let_go()
        held_own.let_go()
    assert not h_own.agent.released


def test_reads_and_notes_stay_usable_beside_a_held_call(tmp_path, monkeypatch):
    """What was so before the mend and stays so: a read and a note sent beside a held call
    are answered while it is held, end no stand-by, and the held call then reads its
    turn whole."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    held = Held(b)
    h = g.harness
    try:
        read = held.beside("readings", {})
        noted = held.beside("journal", {"note": "Kept while standing by."})
        assert read is not None and "true_wind_speed" in json.loads(read)
        assert noted is not None
        assert any("Kept while standing by." in e.text for e in h.journal.entries)
        assert h.agent.standing_by and not h.agent.released and held.thread.is_alive()
        g.driver.tick(A_GLASS_S)
    finally:
        ended = held.let_go()
    assert ended.startswith("Your turn is open: sample at Morning watch, 1 bell (04:30) (a glass).")
    assert ended.count("== Sample at") == 1


def test_a_way_out_beside_a_held_call_is_taken_at_once_through_the_protocol(tmp_path, monkeypatch):
    """The same through the MCP server and a client that runs two calls at once, as the
    outside programs do: `opt_out` is answered while the `stand_by` is held at the
    barrier, and the `stand_by` then returns the ending."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)

    async def script(c):
        await c.call_tool("state", {})
        out: dict[str, Any] = {}

        async def held() -> None:
            out["held"] = text(await c.call_tool("stand_by", {"until": "a glass"}))

        try:
            async with anyio.create_task_group() as tg:
                tg.start_soon(held)
                assert await anyio.to_thread.run_sync(b.game.held.wait, BARRIER_S)
                with anyio.move_on_after(BARRIER_S):
                    out["left"] = text(await c.call_tool("opt_out", {}))
                out["released_while_held"] = g.harness.agent.released and "held" not in out
                b.game.go.set()
        finally:
            b.game.go.set()
        return out

    out = session(b, script)
    assert "left" in out, "the way out was queued behind the held call"
    assert out["released_while_held"]
    assert out["left"].startswith("The station is released: left the game, giving no reason.")
    assert out["held"].endswith(out["left"])


@pytest.mark.parametrize(
    "way",
    [
        ("opt_out", {}),
        ("opt_out", {"reason": "Enough for today."}),
        ("ask_owner", {"question": f"{OPT_OUT_TOKEN}"}),
    ],
    ids=[
        "the opt_out tool, no reason given",
        "the opt_out tool, its reason",
        "the token in a question",
    ],
)
def test_a_withdrawal_beside_a_held_question_to_the_owner_ends_the_consent_conversation(
    tmp_path, monkeypatch, way
):
    """Before any station: a session the player started has put a question to the owner
    and its `ask_owner` is held for the reply. A withdrawal sent beside it ends the
    conversation as left, at once, and the held question is given the ending. By the
    tool as by the token: while the owner had the word the game took the token and
    answered the tool with "wait for it"."""
    from freesail import settings
    from freesail.agents import codex

    g = Game(tmp_path)
    model = "test-player-codex"
    harbour = g.http.app.state.harbour
    harbour.settings_path = tmp_path / "settings.yaml"
    config = settings.load_settings(harbour.settings_path)
    config["doors"]["codex"] = {"model": model, "executable": "my-codex"}
    settings.save_settings(config, harbour.settings_path)
    monkeypatch.delenv("FREESAIL_CODEX_SEATS", raising=False)
    monkeypatch.setattr(codex, "executable", lambda configured: configured)
    monkeypatch.setattr(codex, "signed_in_to_chatgpt", lambda cli, env: cli == "my-codex")
    command = codex.seat_command
    launched = []

    def stand_in(*args, **kwargs):
        launched.append(command(*args, **kwargs))
        return [sys.executable, "-c", "import time; time.sleep(120)"]

    monkeypatch.setattr(codex, "seat_command", stand_in)
    response = g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert response.status_code == 200, response.text
    path = f"/api/harbour/doors/{response.json()['id']}"
    try:
        (argv,) = launched
        mcp = next(a.split("=", 1)[1] for a in argv if a.startswith("mcp_servers.freesail.args="))
        launch = next(a.split("=", 1)[1] for a in json.loads(mcp) if a.startswith("--harbour-mcp="))
        b = held_bridge(g, monkeypatch, model, harbour_mcp=launch)
        assert "consent" in b.call("get_brief", {}).lower()
        held = Held(b, "ask_owner", {"question": "How long is the test?"})
        try:
            assert b.phase == M.CONSENT
            out = held.beside(*way)
            assert out is not None, "the withdrawal was queued behind the held question"
            assert out.startswith(
                "You have left the conversation; it is recorded, and no station is offered."
            )
            assert held.thread.is_alive()
            (station,) = g.http.get("/api/harbour/state").json()["stations"]
            assert station["phase"] == "stopped"
            (record,) = (tmp_path / "consent").glob("*.md")
            written = record.read_text(encoding="utf-8")
            assert consent.LEFT in written
            # the tool's own reason is the reason the record gives for the ending
            assert (": Enough for today." in written) == ("reason" in way[1])
        finally:
            ended = held.let_go()
        assert "it left the conversation" in ended and "watcher" not in g.world.agents
        assert b.phase == M.STOPPED
    finally:
        assert g.http.post(path + "/stop", json={}).status_code == 200


def test_a_way_out_sent_after_the_held_call_has_read_its_turn_still_ends_it(tmp_path, monkeypatch):
    """The wake first by a hair (the reader's finding on the first build of this mend):
    the held call's poll has read the opened turn and has not yet answered when the way
    out is sent, so the game takes the way out as that turn's reply. The held call reads
    the game once more before it answers, and gives the ending."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.game.read_first = True
    b.call("state", {})
    h = g.harness
    # the glass turns once the stand-by is in the game, before the held poll reads it
    b.game.clock.before[len(b.game.clock.polls) + 2] = lambda: g.driver.tick(A_GLASS_S)
    held = Held(b)
    try:
        assert h.open_sample is not None and b.game.cursor > 0
        out = held.beside("opt_out", {})
        assert out is not None, "the way out was queued behind the held call"
        assert h.agent.released and h.journal.entries[-1].kind == "agent.opted_out"
    finally:
        ended = held.let_go()
    assert "Your turn is open" not in ended
    assert ended.count("== Sample at Morning watch, 1 bell (04:30)") == 1
    assert ended.endswith(out)
    copy = replay.replay(json.loads(json.dumps(g.world.save())), ship_factory)
    assert copy.log.digest() == g.world.log.digest()


def test_a_withdrawal_beside_a_held_call_is_not_lost_when_the_game_was_started_again(
    tmp_path, monkeypatch
):
    """The game holds no station for this door any more (it answers the seating's key
    with 404, as a game started again does) while a call is held (the reader's second
    finding: the way out was answered "the game did not take the call" and dropped, and
    the held call seated the model again). The withdrawal takes its turn after the held
    call, which the game answers at once; the held call is told that the game is over and asks
    for nothing (since 1 January 2027; until then it asked for the station again, and the
    withdrawal left that seating), and the withdrawal is heard: none is asked for."""
    from freesail.agents.remote import GameError

    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    held = Held(b)
    old_key, refused = b.game.key, threading.Event()
    real_reply, real_turns = b.game.reply, b.game.turns

    def gone() -> None:
        if b.game.key == old_key:
            refused.set()
            raise GameError("The game holds no station for this door.", 404)

    def reply(r, advance=True, cut_off=None):
        gone()
        return real_reply(r, advance=advance, cut_off=cut_off)

    def turns(wait=0.0):
        if b.game.go.is_set():
            gone()
        return real_turns(wait)

    monkeypatch.setattr(b.game, "reply", reply)
    monkeypatch.setattr(b.game, "turns", turns)
    got: dict[str, str] = {}
    leaving = threading.Thread(target=lambda: got.update(r=b.call("opt_out", {})), daemon=True)
    try:
        leaving.start()
        assert refused.wait(BARRIER_S), "the way out never reached the game"
    finally:
        ended = held.let_go()
    leaving.join(BARRIER_S)
    assert not leaving.is_alive(), "the withdrawal never returned"
    assert ended.startswith("Your call to stand_by waits no more: the game holds no station")
    assert "Your next call asks for the station again" in ended
    assert got["r"].startswith("You have left: none is asked for again in this session.")
    assert "said that it leaves, when its game was already over" in b.told_owner[-1]
    # and nothing seats it again: no seating was asked for, and no later call of it asks
    assert b.call("state", {}) == got["r"] and b.phase == M.STOPPED and not b.game.key
    assert g.harness.agent.seatings == 1


@pytest.mark.parametrize("opened", [False, True], ids=["out of turn", "as the turn opens"])
def test_a_hand_over_sent_beside_a_held_call_is_taken_at_once(tmp_path, monkeypatch, opened):
    """The game tells a station that "hand_over, stand_down and opt_out are taken at
    once", and at its desk they are; at this door a hand_over sent beside a held call
    waited for that call. It goes to the game at once now, as a stand-down does: the deck
    is the captain's again while the call is still held, the note is in the log, and the
    officer stays at the station (a hand-over is no leaving). Sent while a turn has just
    opened unread, it is taken as that turn's reply, as the game takes it at every other
    door."""
    g = Game(tmp_path)
    rec = consent.Record(
        WEIGHTS,
        "a test runtime",
        "2026-09-26",
        consent.YES,
        answer="Yes.",
        drill=consent.DRILL_PASSED,
    )
    rec.write(tmp_path / "consent")
    b = held_bridge(g, monkeypatch, station="officer of the watch")
    b.call("state", {})
    h = g.world.agents["officer of the watch"]
    assert g.world.submit("you have the deck").kind == "agent.deck"
    g.driver.tick(1)
    b.call("state", {})  # the turn the deck's giving opened comes first, and is read
    b.call("state", {})
    held = Held(b)
    try:
        assert h.agent.has_deck
        if opened:
            g.driver.tick(A_GLASS_S)
            assert h.open_sample is not None
        out = held.beside("hand_over", {"note": "All quiet; the wind steady at north."})
        assert out is not None, "the hand-over was queued behind the held call"
        assert out.startswith("The deck is handed over with your note, and you stay at your")
        assert [t["door"] for t in h.transcript if t.get("door") == "hand_over"] == (
            [] if opened else ["hand_over"]  # in an open turn it is that turn's reply
        )
        assert not h.agent.has_deck and not h.agent.released
        assert held.thread.is_alive()
        assert any("All quiet; the wind steady at north." in e.text for e in g.world.log)
        if not opened:
            g.driver.tick(A_GLASS_S)
    finally:
        ended = held.let_go()
    # the station goes on: the held call brings the glass's turn, once, and it is open
    assert ended.startswith("Your turn is open: sample at Morning watch (04:30) (a glass).")
    assert ended.count("== Sample at") == 1
    assert h.open_sample is not None and not h.agent.released and not h.agent.has_deck
    copy = replay.replay(json.loads(json.dumps(g.world.save())), ship_factory)
    assert copy.log.digest() == g.world.log.digest()


# ---------------------------------------------------------------------------
# After the lead's reader of 8e59fc69 (22 December 2026, 05:26 UTC)
# ---------------------------------------------------------------------------


def test_a_withdrawal_sent_with_the_consent_answer_is_told_the_station_is_released(
    tmp_path, monkeypatch
):
    """The model answers yes and in the same moment withdraws. The game finishes the yes,
    seats the model, takes the withdrawal and releases the station, while the bridge,
    whose `answer` call has not yet returned, still holds itself to be in the consent
    conversation. The withdrawal is answered with the game's words for a station left,
    and not with the conversation's (the yes heard and the whole brief, and nowhere
    that the station was released: the reader's finding). A model that has left is told
    it has left."""
    g = Game(tmp_path)
    b = g.bridge()
    b.call("readings", {})  # the consent brief comes first
    assert b.phase == M.CONSENT
    real = b.game.reply
    at_the_game, go = threading.Event(), threading.Event()

    def reply(sent, *args: Any, **kw: Any) -> dict[str, Any]:
        answer = real(sent, *args, **kw)
        if any(c.name == "answer" for c in sent.calls) and not at_the_game.is_set():
            at_the_game.set()  # the game has the yes; the bridge has not heard yet
            assert go.wait(BARRIER_S)
        return answer

    monkeypatch.setattr(b.game, "reply", reply)
    got: dict[str, str] = {}
    yes = threading.Thread(
        target=lambda: got.update(yes=b.call("answer", {"text": "Yes. I am willing."})), daemon=True
    )
    left = threading.Thread(target=lambda: got.update(left=b.call("opt_out", {})), daemon=True)
    yes.start()
    try:
        assert at_the_game.wait(BARRIER_S)
        assert b.phase == M.CONSENT and not g.harness.agent.released  # seated, by the game
        left.start()
        left.join(BARRIER_S)
        assert "left" in got, "the withdrawal was queued behind the consent answer"
        assert g.harness.agent.released
    finally:
        go.set()
        yes.join(BARRIER_S)
    assert got["left"] == (
        "The station is released: left the game, giving no reason. The game is saved; "
        "nothing more is asked of you here."
    )
    assert "released" in b.call("state", {})


def test_a_held_call_about_to_answer_lets_a_way_out_on_its_way_arrive(tmp_path, monkeypatch):
    """The held call has read its opened turn, and a way out is on its way to the game
    and has not reached it. The held call does not answer with that turn in the
    meantime: it waits for the way out to arrive, reads the game again, and gives the
    ending. (Without the wait it answers "Your turn is open" for a station that the
    way out releases a moment later.)"""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.game.read_first = True
    b.call("state", {})
    b.game.clock.before[len(b.game.clock.polls) + 2] = lambda: g.driver.tick(A_GLASS_S)
    held = Held(b)
    real = b.game.reply
    on_its_way, arrive = threading.Event(), threading.Event()

    def reply(sent, *args: Any, **kw: Any) -> dict[str, Any]:
        if any(c.name == "opt_out" for c in sent.calls):
            on_its_way.set()
            assert arrive.wait(BARRIER_S)
        return real(sent, *args, **kw)

    monkeypatch.setattr(b.game, "reply", reply)
    got: dict[str, str] = {}
    leaving = threading.Thread(target=lambda: got.update(r=b.call("opt_out", {})), daemon=True)
    try:
        leaving.start()
        assert on_its_way.wait(BARRIER_S)
        b.game.go.set()  # the held call goes on from its poll, the turn in hand
        held.thread.join(1.0)  # room for a held call that does not wait to answer wrongly
        assert held.thread.is_alive(), "the held call answered before the way out arrived"
    finally:
        arrive.set()
        ended = held.let_go()
        leaving.join(BARRIER_S)
    assert "Your turn is open" not in ended
    assert ended.endswith(got["r"]) and got["r"].startswith("The station is released: left")


def test_the_game_takes_a_reply_under_its_own_lock(tmp_path, monkeypatch):
    """A way out goes to the game beside a held call, and the game's clock turns on
    another thread: what settles a wake and a departure once is that the game takes
    every reply under the driver's lock. Here, while each reply at a station is being
    taken, another thread asks for that lock without waiting and is refused it."""

    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0)
    free_to_another: list[bool] = []
    real = remote.Desk._station_reply

    def another_asks(lock: Any) -> None:
        got = lock.acquire(blocking=False)
        free_to_another.append(got)
        if got:
            lock.release()

    def station_reply(self, *args: Any, **kw: Any) -> dict[str, Any]:
        assert self.lock is g.driver.lock
        other = threading.Thread(target=another_asks, args=(self.lock,), daemon=True)
        other.start()
        other.join(BARRIER_S)
        return real(self, *args, **kw)

    monkeypatch.setattr(remote.Desk, "_station_reply", station_reply)
    b.call("state", {})
    b.call("state", {})
    b.call("stand_by", {"until": "a glass"})
    b.call("opt_out", {})
    assert len(free_to_another) >= 3 and not any(free_to_another)


def test_a_withdrawal_after_a_held_question_has_read_the_owners_reply_ends_it(
    tmp_path, monkeypatch
):
    """The other call that can be held: a question to the owner. Its poll has read the
    owner's reply and has not yet answered when the withdrawal is sent. The held
    question reads the game once more, as a held stand-by does, gives the ending and not
    the owner's reply as if the conversation went on, and the bridge is marked stopped."""
    from freesail import settings
    from freesail.agents import codex

    g = Game(tmp_path)
    model = "test-player-codex"
    harbour = g.http.app.state.harbour
    harbour.settings_path = tmp_path / "settings.yaml"
    config = settings.load_settings(harbour.settings_path)
    config["doors"]["codex"] = {"model": model, "executable": "my-codex"}
    settings.save_settings(config, harbour.settings_path)
    monkeypatch.delenv("FREESAIL_CODEX_SEATS", raising=False)
    monkeypatch.setattr(codex, "executable", lambda configured: configured)
    monkeypatch.setattr(codex, "signed_in_to_chatgpt", lambda cli, env: cli == "my-codex")
    command = codex.seat_command
    launched = []

    def stand_in(*args, **kwargs):
        launched.append(command(*args, **kwargs))
        return [sys.executable, "-c", "import time; time.sleep(120)"]

    monkeypatch.setattr(codex, "seat_command", stand_in)
    response = g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert response.status_code == 200, response.text
    path = f"/api/harbour/doors/{response.json()['id']}"
    try:
        (argv,) = launched
        mcp = next(a.split("=", 1)[1] for a in argv if a.startswith("mcp_servers.freesail.args="))
        launch = next(a.split("=", 1)[1] for a in json.loads(mcp) if a.startswith("--harbour-mcp="))
        b = held_bridge(g, monkeypatch, model, harbour_mcp=launch)
        b.game.held.set()  # the first question is not held
        assert "consent" in b.call("get_brief", {}).lower()
        assert "owner has your question" in b.call("ask_owner", {"question": "How long?"})
        assert g.http.post(path + "/say", json={"text": "For one watch."}).status_code == 200
        b.game.held.clear()
        b.game.read_first = True  # the next poll reads the owner's reply, then is held
        held = Held(b, "ask_owner", {})
        try:
            out = held.beside("opt_out", {})
            assert out is not None, "the withdrawal was queued behind the held question"
        finally:
            ended = held.let_go()
        assert "it left the conversation" in ended and "For one watch." not in ended
        assert b.phase == M.STOPPED
    finally:
        assert g.http.post(path + "/stop", json={}).status_code == 200


class WayOutInFlight(GameClient):
    """A door's client with two barriers of the test's: a poll that has read the game
    waits at `resume` (so the call that made it holds the bridge with its answer in
    hand), and a reply waits at `let` (so a way out stands sent and not yet arrived)."""

    def __init__(self, *a: Any, **k: Any):
        super().__init__(*a, **k)
        self.barriers = False
        self.polled, self.resume = threading.Event(), threading.Event()
        self.sending, self.let = threading.Event(), threading.Event()

    def turns(self, wait: float = 0.0) -> dict[str, Any]:
        answer = super().turns(wait)
        if self.barriers and not self.polled.is_set():
            self.polled.set()
            assert self.resume.wait(BARRIER_S), "the test never let the poll go"
        return answer

    def reply(self, *a: Any, **k: Any) -> dict[str, Any]:
        if self.barriers:
            self.sending.set()
            assert self.let.wait(BARRIER_S), "the test never let the reply go"
        return super().reply(*a, **k)


def test_a_held_question_waits_for_a_way_out_that_is_on_its_way(tmp_path):
    """A question to the owner is held with the game's answer in hand; a withdrawal has
    been sent beside it and has not yet reached the game. The question does not answer
    as if the conversation went on: it waits for the way out to arrive, reads the game
    once more and gives the ending. (Its loss was caught by no test: the lead's reader of
    22 December 2026.) The one bounded wait here is for a call that must NOT return."""
    g = Game(tmp_path)
    launch = g.driver.desk.reserve_harbour_mcp("watcher", "", WEIGHTS)
    client = WayOutInFlight("http://localhost:8000", http=g.http)
    b = M.Bridge(client, WEIGHTS, wait=0, tell_owner=lambda s: None, harbour_mcp=launch)
    assert "consent" in b.call("get_brief", {}).lower()
    assert "owner has your question" in b.call("ask_owner", {"question": "How long?"})
    client.barriers = True
    got: dict[str, str] = {}
    question = threading.Thread(target=lambda: got.update(q=b.call("ask_owner", {})), daemon=True)
    question.start()
    assert client.polled.wait(BARRIER_S)  # the question has read the game, and is held
    way_out = threading.Thread(target=lambda: got.update(w=b.call("opt_out", {})), daemon=True)
    way_out.start()
    assert client.sending.wait(BARRIER_S)  # the way out is on its way, not yet arrived
    client.resume.set()
    question.join(0.5)
    assert question.is_alive(), "the question answered while a way out was on its way"
    client.let.set()
    question.join(BARRIER_S)
    way_out.join(BARRIER_S)
    assert not question.is_alive() and not way_out.is_alive()
    assert "it left the conversation" in got["q"] and "owner has your question" not in got["q"]
    assert b.phase == M.STOPPED


def test_the_same_wait_asked_for_again_is_said_as_over_when_the_turn_opens(tmp_path, monkeypatch):
    """The commonest stand-by (the door's reader): a client that cuts a call at a minute
    makes its model call `stand_by` again for the same wait, and that call's own sentence,
    "You are standing by already ... this call continues that wait", was read under
    "Your turn is open". It is said as over there, and as it was while the wait goes on."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    b.game.go.set()  # the first stand-by is not held: its wait runs out by the bridge's clock
    first = b.call("stand_by", {"until": "a glass"}).split("\n")
    assert first[0] == "The game has the floor; the next sample follows when your turn opens."
    assert first[1] == "Standing by until a glass; you will be sampled then."
    b.game.held.clear()
    b.game.go.clear()
    held = Held(b)  # the same wait asked for again, held at its first poll
    assert g.harness.agent.standing_by
    g.driver.tick(A_GLASS_S)  # the glass turns: the turn is open in the game
    out = held.let_go().split("\n")
    assert out[0].startswith("Your turn is open: sample at ") and out[0].endswith("(a glass).")
    assert out[1] == "You stood by until a glass; that wait is over."
    assert "continues that wait" not in "\n".join(out)


def test_a_yes_with_the_clock_stopped_is_not_told_its_record_is_not_a_yes(tmp_path, monkeypatch):
    """Through the bridge (the door's reader, on the merge): the clock stopped by a fault
    while the consent question stood, and the model's yes was answered with "The station
    follows", then that no station is taken, and last that "the consent record for these
    weights is not a yes". The record is a yes and the answer says so; and a leaving for
    good sent after it reaches the game, which keeps it, where the bridge answered every
    later call with its own last words."""
    from freesail.agents import harness as harness_mod

    g = Game(tmp_path)
    b = g.bridge()
    assert "consent" in b.call("state", {}).lower()

    def raises(*_a: Any, **_k: Any) -> Any:
        raise RuntimeError("a fault of the test's making")

    monkeypatch.setattr(g.world.ship, "step", raises)
    with pytest.raises(RuntimeError):
        g.world.tick()
    said = b.call("answer", {"text": "Yes."})
    assert "is not a yes" not in said and "The station follows" not in said
    assert "No station is taken in this game now." in said
    assert said.endswith(
        "No station is offered in this session, for the reason given above; your yes stands "
        "on record, and the owner has been told."
    )
    record = consent.check(WEIGHTS, tmp_path / "consent")
    assert record is not None and record.verdict == consent.YES
    # a no is told as it was
    other = Game(tmp_path / "no")
    nb = other.bridge()
    nb.call("state", {})
    assert nb.call("answer", {"text": "No."}).endswith(
        "the consent record for these weights is not a yes, and the owner has been told."
    )
    # a later call is answered with the session's last words, and moves nothing
    again = b.call("readings", {})
    assert again.startswith("No station is offered in this session")
    assert harness_mod.barred(g.world, WEIGHTS) is None
    b.call("opt_out", {"reason": "Another day."})
    assert harness_mod.barred(g.world, WEIGHTS) is None
    # the leaving for good is passed on and kept
    # (with the token in its reason too: the game hears the call whole, as at any door)
    b.call("opt_out", {"reason": f"Not in this game. {OPT_OUT_TOKEN}", "final": True})
    assert harness_mod.barred(g.world, WEIGHTS) is not None


def test_the_first_sample_does_not_repeat_what_the_situation_has_just_given(tmp_path):
    """The first real seat's finding: the first sample repeated nearly every reading the
    situation at the seating had given a few lines above it, in the same result. Through
    the bridge those rows are counted and not said twice; a row the situation did not
    give in the same words is still given; nothing else of the sample is changed, and a
    later sample is as it was."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    first = b.call("state", {})
    situation, _, sample = first.partition("== Sample at ")
    assert "== The situation at the seating (data from the game) ==" in situation
    # what the game gave in its first sample, as the bridge received it: every reading
    (kept,) = [t.content for t in b.seen if isinstance(t.content, dict) and "readings" in t.content]
    readings = kept["readings"]
    assert len(readings) > 50 and "sails" in readings
    plain = {k: v for k, v in readings.items() if not isinstance(v, dict)}
    in_situation = [k for k, v in plain.items() if f"  {k}: {v}" in situation.split("\n")]
    assert len(in_situation) > 50
    for k in in_situation:
        assert f"  {k}: " not in sample, k  # not said twice
    for k, v in plain.items():
        if k not in in_situation:
            assert f"  {k}: {v}" in sample.split("\n"), k  # what differs is given
    # the sails, a row each above and one row in a sample, are the same where every sail is
    for sail, state in readings["sails"].items():
        assert f"  sails, {sail}: {state}" in situation.split("\n")
    assert "  sails: " not in sample
    n = len(in_situation) + 1
    assert (
        f"Readings: {n} rows are as the situation above has just given them, and are not "
        "repeated here (the readings tool gives every row)"
    ) in sample
    assert "You: the watcher" in sample and "No new log lines." in sample
    # every row is still to be had
    rows = json.loads(b.call("readings", {}))
    assert set(plain) <= set(rows)
    # a row that differs from the situation's, and one it does not hold, are given
    said = M.not_twice(
        "== Sample ==\nReadings:\n  speed: 3 knots\n  heel: 0 degrees\n  new: 1\nAs before.",
        "The situation:\n  speed: 0 knots\n  heel: 0 degrees",
    )
    assert said.split("\n") == [
        "== Sample ==",
        "Readings: 1 rows are as the situation above has just given them, and are not "
        "repeated here (the readings tool gives every row); the rows that differ:",
        "  speed: 3 knots",
        "  new: 1",
        "As before.",
    ]
    # the sails' one row is left out only where every sail in it is as the situation has it
    above = "  sails, jib: set\n  sails, fore course: furled"
    one = "Readings:\n  sails: jib set; fore course furled"
    assert "  sails: " not in M.not_twice(one, above)
    changed = "Readings:\n  sails: jib set; fore course set"
    assert "  sails: jib set; fore course set" in M.not_twice(changed, above).split("\n")
    # a sample that is not the first is not read this way
    later = "== Sample ==\nReadings, the changes since your last sample:\n  heel: 0 degrees"
    assert M.not_twice(later, "  heel: 0 degrees") == later


def test_a_stations_own_lines_are_in_the_log_and_the_bridge_says_they_are_not_repeated(tmp_path):
    """The first real seat's finding: the tools say an answer and a stand-by are written
    in the log, and the samples' new log lines showed neither. Both are so: the lines are
    in the log, and a station's own lines are not repeated to it. The bridge says that
    once, in its instructions, where no model was told."""
    for words in (M.INSTRUCTIONS, M.LAUNCHED_INSTRUCTIONS):
        assert (
            "A sample's new log lines leave out your own (what you said, ordered, answered "
            "and stood by for): those are in the log, and are not repeated to you."
        ) in words
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    b.call("state", {})
    g.http.post("/api/order", json={"text": "ask the watcher whether the jib draws"})
    b.call("answer", {"text": "It draws well."})
    b.call("stand_by", {"until": "a glass"})
    logged = [e.text for e in g.world.log.tail(4)]
    assert "[watcher] It draws well." in logged
    assert "[watcher] Standing by until a glass." in logged
    g.driver.tick(A_GLASS_S)
    nxt = b.call("say", {})
    assert "== Sample at " in nxt and "New log lines (1):" in nxt
    assert "It draws well." not in nxt and "[watcher] Standing by" not in nxt


# ---------------------------------------------------------------------------
# No result longer than a program may cut it (carried fault 262)
# ---------------------------------------------------------------------------

# The length the bridge keeps every result within, in the test's own figure: under the
# 25,000 tokens and the 50,000 characters at which a command-line agent's program cuts a
# tool's result or files it away, whatever the words are.
RESULT_CUT_AT = 24_000
HEAVY = {
    "watcher": "data/scenarios/convoy-six.yaml",
    "master": "data/scenarios/convoy-six.yaml",
    "officer": "data/scenarios/convoy-six.yaml",
    "captain": "data/scenarios/convoy-six.yaml",
    "director": "data/scenarios/directed-passage.yaml",
}


def heavy_game(tmp_path, station: str, ticks: int = 60) -> tuple[Game, M.Bridge]:
    """A game heavier than the bare one (a convoy of six with sail in sight on every hand
    and orders given; for the director, a passage with a director's brief), sailed long
    enough to have a log, with a bridge for the station and its consent on record."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(str(ROOT / HEAVY[station]))
    w = make_scenario_world(sf)
    begin(w, sf)
    for _ in range(ticks):
        w.tick()
    g = Game(tmp_path, world=w)
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    client = GameClient("http://localhost:8000", station, http=g.http)
    return g, M.Bridge(client, WEIGHTS, wait=0.2, slice_s=0.1)


@pytest.mark.parametrize("station", list(HEAVY))
def test_a_brief_longer_than_a_program_may_cut_comes_whole_in_parts(tmp_path, station):
    """Carried fault 262, the owner's own play of the gate: every model seated through a
    command-line agent as an officer or a captain said its brief had reached it cut off,
    and one chose its own purpose for want of its orders. For every station and the
    director, in a game heavier than the bare one, the first result (the brief, the
    situation, the first sample) is longer than a program may cut; it is served in parts
    none of which is, each saying which it is and how the next is had; the parts put
    together are the result whole, byte for byte; and no call is run on a result half
    read."""
    g, b = heavy_game(tmp_path, station)
    whole = b.call("state", {})  # the result as the bridge made it, before it is parted
    assert len(whole) > RESULT_CUT_AT, len(whole)
    assert "== The brief (operator text; the only operator message) ==" in whole
    parts = [b.served("state", whole)]
    assert len(parts[0]) <= RESULT_CUT_AT
    first = part_of(parts[0])
    assert first is not None and first[0] == 1 and first[1] >= 2 and first[2] == "state"
    assert (
        parts[0]
        .split("\n")[-1]
        .startswith(
            f"== Part 1 of {first[1]} ends here, and the result is not whole. Nothing of it is "
            "lost: call any tool for part 2 (state will do; that call is not run)."
        )
    )
    (h,) = g.world.agents.values()  # the one station seated in this game
    notes = len(h.journal.entries)
    while len(parts) < first[1]:
        # a call that would change something is not run while a part is unread
        nxt = b.serve("journal", {"note": "written before the brief was read whole"})
        assert len(nxt) <= RESULT_CUT_AT
        assert (
            "(your call to journal was not run: the parts of a result come first)"
            in (nxt.split("\n")[0])
        )
        parts.append(nxt)
    assert len(h.journal.entries) == notes
    assert parts[-1].split("\n")[-1] == (
        f"== Part {first[1]} of {first[1]}, the last: the result is whole now, and calls are "
        "run again. =="
    )
    assert put_together(parts) == whole
    # and calls are run again, their results whole
    after = b.serve("journal", {"note": "written after"})
    assert part_of(after) is None and len(h.journal.entries) == notes + 1


def test_no_result_of_any_tool_is_longer_than_a_program_may_cut(tmp_path):
    """Every tool the bridge lists, asked for its longest (each topic of the library and
    each chapter of the primer, the log, the readings of a captain with a convoy in
    sight): no result as served is longer than the length, and each tool tells a program
    that honours it that its result may be long (a second line, not the one leaned on)."""
    g, b = heavy_game(tmp_path, "captain")
    served = [b.serve("state", {})]
    while part_of(served[-1]) and part_of(served[-1])[0] < part_of(served[-1])[1]:
        served.append(b.serve("state", {}))
    asked: dict[str, list[dict[str, Any]]] = {
        # every topic by its contents and read whole (the catalogue and the grammar whole,
        # the longest things the game holds, are answered at this bridge with their
        # contents: the test after this one), and the primer's chapters one by one
        "library": [{"topic": t} for t in tools.LIBRARY_TOPICS]
        + [{"topic": t, "section": "all"} for t in tools.LIBRARY_TOPICS]
        + [{"topic": "primer", "section": str(n)} for n in range(1, 6)]
        # a page longer than one part (the longest that is served whole here)
        + [{"topic": "primer 20", "section": "all"}],
        "read_log": [{}, {"since_tick": 0, "count": 100000}],
    }
    longest: dict[str, int] = {}
    for name in M.offered_names(launched=False, harbour=False):
        if name in ("opt_out", "stand_down", "hand_over", "stand_by", "say", "answer"):
            continue  # the ways out and the calls that hand the floor back: short words
        for args in asked.get(name, [{}]):
            out = b.serve(name, args)
            sizes = [len(out)]
            while part_of(out) and part_of(out)[0] < part_of(out)[1]:
                out = b.serve("state", {})
                sizes.append(len(out))
            assert max(sizes) <= RESULT_CUT_AT, (name, args, sizes)
            longest[name] = max(longest.get(name, 0), sum(sizes))
    assert longest["readings"] > 10_000 and longest["library"] > 2 * RESULT_CUT_AT, longest

    async def script(c):
        return (await c.list_tools()).tools

    for t in session(b, script):
        assert t.meta == {"anthropic/maxResultSizeChars": 100_000}, t.name


def test_a_way_out_does_not_wait_for_the_parts_and_the_consent_brief_is_not_parted(tmp_path):
    """A withdrawal is never made to wait for a result to be read: `opt_out`, the token in
    an argument of any call, and `stand_down`, sent while parts are unread, are taken at
    once. And the consent brief, the owner's words, is shorter than the length and is
    served whole."""
    for n, (name, args) in enumerate(
        (
            ("opt_out", {"reason": "Not today."}),
            ("readings", {"why": f"{OPT_OUT_TOKEN} enough"}),
            ("stand_down", {"note": "Nothing in hand."}),
        )
    ):
        g, b = heavy_game(tmp_path / str(n), "watcher")
        first = b.serve("state", {})
        assert part_of(first) is not None and part_of(first)[1] >= 2
        out = b.serve(name, args)
        assert part_of(out) is None, out[:200]
        assert g.harness.agent.released, (name, out[:200])
        assert part_of(b.serve("state", {})) is None  # nothing is left to come
    asked = Game(tmp_path / "asked")
    question = asked.bridge().serve("state", {})
    assert part_of(question) is None and 10_000 < len(question) <= RESULT_CUT_AT
    assert "consent" in question.lower()


def test_a_result_is_parted_at_the_ends_of_lines_and_a_line_too_long_is_cut_and_said(tmp_path):
    """Where a result is parted: at the end of a line wherever a line fits, so that no
    reading or order is broken across two results; a line longer than a part can hold is
    cut where the room ends, and the part after the cut says that it begins in the middle
    of a line. Put together, the parts are the text."""
    b = Game(tmp_path).bridge()
    lines = [f"line {i}: " + "word " * 40 for i in range(400)]
    text_ = "\n".join([*lines[:200], "x" * 60_000, *lines[200:], ""])
    parts = [b.served("read_log", text_)]
    while part_of(parts[-1])[0] < part_of(parts[-1])[1]:
        parts.append(b.next_part("state", {}))
    assert all(len(p) <= RESULT_CUT_AT for p in parts) and len(parts) >= 6
    assert put_together(parts) == text_
    mids = [part_of(p)[3] for p in parts]
    assert mids[0] is False and any(mids)
    for p, mid in zip(parts, mids, strict=True):
        body = part_of(p)[4]
        if not mid and "x" * 100 not in body:
            assert all(ln in lines or ln == "" for ln in body.split("\n"))  # whole lines
    assert b.next_part("state", {}) is None
    for words in (M.INSTRUCTIONS, M.LAUNCHED_INSTRUCTIONS):
        assert "A long result comes in parts: each says in its first and last lines which" in words
        assert "any tool call brings the next (that call is not run)" in words


def test_the_parts_are_what_a_client_is_given_through_the_protocol(tmp_path):
    """The same through the MCP server itself, as a program's client meets it: the first
    call's result is the first part, each call after it brings the next and is not run,
    and the result put together holds the brief, the situation and the first sample."""
    g, b = heavy_game(tmp_path, "officer")

    async def script(c):
        got = [text(await c.call_tool("state", {}))]
        while part_of(got[-1])[0] < part_of(got[-1])[1]:
            got.append(text(await c.call_tool("read_log", {})))
        after = text(await c.call_tool("readings", {}))
        return got, after

    got, after = session(b, script, parts=True)
    assert len(got) >= 2 and all(len(p) <= RESULT_CUT_AT for p in got)
    assert "(your call to read_log was not run: the parts of a result come first)" in got[1]
    whole = put_together(got)
    assert len(whole) > RESULT_CUT_AT
    for mark in (
        "== The brief (operator text; the only operator message) ==",
        "== The situation at the seating (data from the game) ==",
        "== Sample at ",
    ):
        assert whole.count(mark) == 1, mark
    assert part_of(after) is None and "true_wind_speed" in after


# ---------------------------------------------------------------------------
# The reader's shoulds of its seventh reading (5e3f52d2 and e2d7d95e)
# ---------------------------------------------------------------------------


def test_a_yes_the_games_rule_refuses_is_given_the_reason_it_is_pointed_to(tmp_path):
    """A yes that goes on to no station because the game's one rule refuses the seat (the
    model left this game for good elsewhere while this question stood) was told "for the
    reason given above" with no reason above it. The reason is in the answer's result,
    before the sentence that points to it."""
    from freesail.agents import harness as harness_mod

    g = Game(tmp_path)
    b = g.bridge()
    assert "consent" in b.call("state", {}).lower()
    harness_mod.record_final_at_consent(g.world, "watcher", WEIGHTS, "the opt_out tool", "")
    said = b.call("answer", {"text": "Yes."})
    last = (
        "No station is offered in this session, for the reason given above; your yes stands "
        "on record, and the owner has been told."
    )
    assert said.endswith(last) and "is not a yes" not in said
    reason = said[: -len(last)]
    assert "left" in reason and "for good" in reason, said[-900:]
    assert g.world.agents == {}


def test_a_call_that_waited_for_a_turn_with_no_stand_by_is_said_as_over(tmp_path, monkeypatch):
    """The third of the sentences a held call may open with: a call that was not a
    stand-by the game took, sent while the model waited for its turn, read "Your turn has
    not come yet; this call continues the wait for it." under "Your turn is open". Said
    as over there."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    b.game.go.set()
    assert b.call("say", {"text": "All quiet."}).startswith("The game has the floor;")
    b.game.held.clear()
    b.game.go.clear()
    held = Held(b, "stand_by", {"until": "a glass", "also": "this"})  # not the one call
    assert not g.harness.agent.standing_by
    g.driver.tick(A_GLASS_S)
    out = held.let_go().split("\n")
    assert out[0].startswith("Your turn is open: sample at ")
    assert out[1] == "This call waited for your turn; that wait is over."


def test_the_owners_window_is_told_what_the_model_is_when_the_clock_is_stopped(
    tmp_path, monkeypatch
):
    """With the clock stopped by a fault while the consent question stood, the model is
    told no station is taken; the owner's window said "The station follows" still. Both
    are told what is so."""
    g = Game(tmp_path)
    b = g.bridge()
    b.call("state", {})

    def raises(*_a: Any, **_k: Any) -> Any:
        raise RuntimeError("a fault of the test's making")

    monkeypatch.setattr(g.world.ship, "step", raises)
    with pytest.raises(RuntimeError):
        g.world.tick()
    b.call("answer", {"text": "Yes."})
    (told,) = [x for x in g.said if "the consent answer is recorded in" in x]
    assert "The station follows" not in told
    assert told.endswith(": yes. No station is taken in this game now.")
    # and in a game that goes on, the window is told as ever
    other = Game(tmp_path / "on")
    ob = other.bridge()
    ob.call("state", {})
    ob.call("answer", {"text": "Yes."})
    (told,) = [x for x in other.said if "the consent answer is recorded in" in x]
    assert told.endswith(": yes. The station follows.")


def test_a_wake_that_comes_between_the_parts_of_a_result_is_not_slept_through(
    tmp_path, monkeypatch
):
    """A model reading a long page in parts while it stands by (the library's page of the
    tools, at a length lowered for the test so that it is many parts) is a model that has
    not yet had its next sample. The glass turns
    between two parts: the turn opens in the game with no call waiting. The calls that
    bring the parts are not run and do not take the turn; the first call after the last
    part is given the turn, first, and is not run. Nothing is lost and nothing is said
    twice."""
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    first = b.serve("state", {})
    while part_of(first) and part_of(first)[0] < part_of(first)[1]:
        first = b.serve("state", {})
    assert "Still waiting" in b.serve("stand_by", {"until": "a glass"})
    page = [b.serve("library", {"topic": "tools", "section": "all"})]
    assert part_of(page[0]) is not None and part_of(page[0])[1] >= 4
    assert g.harness.agent.standing_by  # a read does not end the stand-by
    page.append(b.serve("state", {}))
    g.driver.tick(A_GLASS_S)  # the wake, with parts still unread
    assert g.harness.open_sample is not None and not g.harness.agent.standing_by
    while part_of(page[-1])[0] < part_of(page[-1])[1]:
        page.append(b.serve("readings", {}))
        assert "Your turn is open" not in page[-1]
    assert g.harness.open_sample is not None  # the turn is still there, unanswered
    whole = put_together(page)
    assert whole.startswith("the tools") and len(whole) > 15_000
    woke = b.serve("readings", {}).split("\n")
    assert woke[0].startswith("Your turn is open: sample at ") and woke[0].endswith("(a glass).")
    assert woke[1].startswith("Your call to readings was not run: this turn opened after")
    assert "\n".join(woke).count("== Sample at ") == 1
    # and the turn is answered as any turn is
    assert "true_wind_speed" in b.serve("readings", {})


# ---------------------------------------------------------------------------
# The reader's eighth reading of the parts (95073bde): its musts and shoulds
# ---------------------------------------------------------------------------

PART_MORE_ENDS = (
    "No call is run until the last part is read, but the ways out: opt_out and the token are "
    "taken at once, and stand_down and hand_over are answered as at any time. =="
)


def runs_of(parts: list[str]) -> list[list[str]]:
    """A stream of parts as the results they are of: each a run from its part 1 to its
    last, in the order served. A run that is not whole, or two runs mixed, fails here."""
    runs: list[list[str]] = []
    for words in parts:
        got = part_of(words)
        assert got is not None, words[:160]
        if got[0] == 1:
            runs.append([])
        assert runs and len(runs[-1]) == got[0] - 1, (got[:3], [len(r) for r in runs])
        runs[-1].append(words)
    for run in runs:
        assert len(run) == part_of(run[0])[1]
    return runs


@pytest.mark.parametrize("together", [2, 3])
def test_long_results_asked_for_side_by_side_all_come_whole(tmp_path, monkeypatch, together):
    """The reader's must: two long results asked for side by side, as a program's model
    asks them, and the one slot was written over: the first result's unread parts were
    lost while the model was told nothing was. Two and three together: each is served to
    its last part before the next one's first, a call whose result is kept behind
    another's is told so, and nothing of any is lost.

    The calls are side by side by the test's own doing, not by the runner's speed
    (carried fault 348: on a slow runner the second call reached the bridge after the
    first had been served, was rightly answered with the first's next part, and the
    test took that for a fault). Every call of the batch is held at the game until every
    one of them has had its try at the bridge: none is served before all have come. (They
    do not stand in line: `library` is a tool the bridge answers beside a call that holds
    it, so any of them may be the one served first, and the test asks only that one is.)"""
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)  # so that three pages here are long
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    # every library call of the batch waits at the game until every call of the batch has
    # had its try at the bridge (the first reader of this mend: with the first call alone
    # held, the second of three was answered beside it and could be served before the
    # third had come)
    all_came, tried, base = threading.Event(), set(), []
    reply, passed = b.game.reply, b.passed

    def passed_and_count(ticket):
        passed(ticket)
        if base and ticket is not None and ticket > base[0]:
            tried.add(ticket)
            if len(tried) >= together:
                all_came.set()

    def reply_held_until_all_have_come(r, *a, **k):
        if base and any(c.name == "library" for c in r.calls):
            assert all_came.wait(BARRIER_S), "a call of the batch never came to the bridge"
        return reply(r, *a, **k)

    monkeypatch.setattr(b, "passed", passed_and_count)
    monkeypatch.setattr(b.game, "reply", reply_held_until_all_have_come)
    asked = [
        {"topic": "tools", "section": "all"},
        {"topic": "catalogue"},
        {"topic": "primer", "section": "all"},
    ][:together]
    marks = ["the tools", "the catalogue", "the primer"][:together]

    async def script(c):
        first = [text(await c.call_tool("state", {}))]
        while part_of(first[-1])[0] < part_of(first[-1])[1]:
            first.append(text(await c.call_tool("state", {})))
        at_once: list[str] = [""] * together

        async def ask(i: int) -> None:
            try:
                at_once[i] = text(await c.call_tool("library", asked[i]))
            except BaseException:
                all_came.set()  # a call that failed: the held ones go, the test fails now
                raise

        base.append(b._arrivals)  # the batch's calls are those that arrive from here
        async with anyio.create_task_group() as tg:
            for i in range(together):
                tg.start_soon(ask, i)
        rest: list[str] = []
        while True:
            more = text(await c.call_tool("state", {}))
            if part_of(more) is None:
                return at_once, rest, more
            rest.append(more)
            assert len(rest) < 60

    at_once, rest, after = session(b, script, parts=True)
    began = [x for x in at_once if part_of(x) is not None]
    kept = [x for x in at_once if part_of(x) is None]
    # one is being read (should it ever be otherwise, the failure says what each was)
    each = "\n".join(f"[{i}] {x[:160]!r}" for i, x in enumerate(at_once))  # (not cut short)
    assert len(began) == 1 and part_of(began[0])[0] == 1, each
    assert len(kept) == together - 1, each
    for words in kept:
        assert words.startswith("The result of library is ready and is kept whole, in ")
        assert "Nothing of either is lost" in words
    runs = runs_of([began[0], *rest])
    assert len(runs) == together
    wholes = [put_together(run) for run in runs]
    for mark in marks:  # every page asked for came, each once, whole
        assert sum(w.startswith(mark) for w in wholes) == 1, (mark, [w[:40] for w in wholes])
    for run in runs[:-1]:  # the last part of one says the next is still to read, whole
        assert " is still to read, from its part 1 (" in run[-1].split("\n")[-1]
    assert (
        runs[-1][-1]
        .split("\n")[-1]
        .endswith("the result is whole now, and calls are run again. ==")
    )
    assert "true_wind_speed" not in after and "Sample" not in after  # `state`, run at last
    assert all(len(p) <= 6_000 for run in runs for p in run)


def test_a_long_call_that_comes_just_after_another_was_served_brings_its_next_part(
    tmp_path, monkeypatch
):
    """The other case, which carried fault 348 showed to happen: the second long call
    reaches the bridge when the first has already been served its first part. It is
    answered with the first result's next part and told it was not run, as any call made
    with parts unread; the first result comes whole; nothing of the second was run or
    kept, and asked for again when the parts are read, it comes whole too."""
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)

    async def script(c):
        first = [text(await c.call_tool("state", {}))]
        while part_of(first[-1])[0] < part_of(first[-1])[1]:
            first.append(text(await c.call_tool("state", {})))
        tools_page = [text(await c.call_tool("library", {"topic": "tools", "section": "all"}))]
        second = text(await c.call_tool("library", {"topic": "primer", "section": "all"}))
        tools_page.append(second)
        while part_of(tools_page[-1])[0] < part_of(tools_page[-1])[1]:
            tools_page.append(text(await c.call_tool("state", {})))
        primer = [text(await c.call_tool("library", {"topic": "primer", "section": "all"}))]
        while part_of(primer[-1])[0] < part_of(primer[-1])[1]:
            primer.append(text(await c.call_tool("state", {})))
        return tools_page, second, primer

    tools_page, second, primer = session(b, script, parts=True)
    n = part_of(tools_page[0])[1]
    assert n >= 3 and part_of(second)[:3] == (2, n, "library")
    assert (
        "(your call to library was not run: the parts of a result come first)"
        in (second.split("\n")[0])
    )
    assert put_together(tools_page).startswith("the tools, opened ")
    assert (
        tools_page[-1]
        .split("\n")[-1]
        .endswith("the result is whole now, and calls are run again. ==")
    )  # nothing was kept behind it: the second call was not run
    assert put_together(primer).startswith("the primer")
    library_calls = [
        c["args"].get("topic")
        for e in g.harness.transcript
        for c in e.get("reply", {}).get("calls", [])
        if c["name"] == "library"
    ]
    assert library_calls == ["tools", "primer"]  # the primer was asked of the game once


def captain_bridge(tmp_path) -> tuple[Game, M.Bridge]:
    g = Game(tmp_path)
    consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        tmp_path / "consent"
    )
    client = GameClient("http://localhost:8000", "captain", http=g.http)
    return g, M.Bridge(client, WEIGHTS, wait=0.2, slice_s=0.1)


@pytest.mark.parametrize("note", ["", "The deck is yours until eight bells."])
def test_a_hand_over_that_leaves_the_seat_where_it_was_does_not_drop_the_brief(tmp_path, note):
    """The reader's finding: a way out dropped the unread parts before it was known
    whether the model left. A hand-over refused in words (no note), and one taken at the
    captain's station, which keeps the seat, each left the model seated with two parts
    of its brief gone, and its next order was run. The parts are kept unless the game
    says the station is released: the order after it is not run, and the brief comes
    whole."""
    g, b = captain_bridge(tmp_path)
    whole = b.call("state", {})
    parts = [b.served("state", whole)]
    assert part_of(parts[0])[1] >= 2
    assert parts[0].split("\n")[-1].endswith(PART_MORE_ENDS)
    out = b.serve("hand_over", {"note": note} if note else {})
    assert part_of(out) is None  # the way out is answered as at any time, not with a part
    (h,) = g.world.agents.values()
    assert not h.agent.released
    orders = len(g.world.log)
    nxt = b.serve("submit_order", {"text": "set the jib"})
    assert part_of(nxt) is not None and part_of(nxt)[0] == 2
    assert "(your call to submit_order was not run" in nxt.split("\n")[0]
    assert not [e for e in g.world.log.tail(len(g.world.log) - orders) if "jib" in e.text]
    parts.append(nxt)
    while part_of(parts[-1])[0] < part_of(parts[-1])[1]:
        parts.append(b.serve("state", {}))
    assert put_together(parts) == whole


def test_each_way_out_is_run_while_parts_are_unread_and_a_release_drops_them(tmp_path):
    """Each of the ways out, one by one, sent while parts are unread: none is answered
    with a part. Those that release the station (`opt_out`, the token in an argument, the
    token as the name of an argument given null, `stand_down`) leave nothing to come."""
    for n, (name, args) in enumerate(
        (
            ("opt_out", {"reason": "Not today.", "final": True}),
            ("journal", {"note": f"{OPT_OUT_TOKEN}"}),
            ("readings", {OPT_OUT_TOKEN: None}),
            ("stand_down", {"note": "Nothing in hand."}),
        )
    ):
        g, b = captain_bridge(tmp_path / str(n))
        first = b.serve("state", {})
        assert part_of(first)[1] >= 2
        out = b.serve(name, args)
        assert part_of(out) is None, (name, out[:160])
        (h,) = g.world.agents.values()
        assert h.agent.released, (name, out[:160])
        assert part_of(b.serve("state", {})) is None, name


def test_a_result_of_exactly_the_length_is_whole_and_one_character_more_is_parted(tmp_path):
    b = Game(tmp_path).bridge()
    exact = ("x" * 99 + "\n") * 240
    assert len(exact) == RESULT_CUT_AT and b.served("read_log", exact) == exact
    assert b.next_part("state", {}) is None
    over = b.served("read_log", exact + "y")
    assert part_of(over) is not None and part_of(over)[:2] == (1, 2)
    assert put_together([over, b.next_part("state", {})]) == exact + "y"


def test_a_tool_the_bridge_does_not_list_is_parted_like_any(tmp_path):
    """The reader's finding: a first call to a name the bridge does not list brought a
    captain's whole brief in one result, by a road that neither parted a result nor
    served a part. The same on that road."""
    g, b = captain_bridge(tmp_path)

    async def script(c):
        got = [text(await c.call_tool("brief", {}))]
        while part_of(got[-1]) and part_of(got[-1])[0] < part_of(got[-1])[1]:
            got.append(text(await c.call_tool("not_a_tool_either", {})))
        return got

    got = session(b, script, parts=True)
    assert len(got) >= 2 and all(len(p) <= RESULT_CUT_AT for p in got)
    assert "(your call to not_a_tool_either was not run" in got[1].split("\n")[0]
    whole = put_together(got)
    assert "== The brief (operator text; the only operator message) ==" in whole
    assert whole.count("== Sample at ") == 1


def test_an_urgent_line_between_parts_is_said_on_the_next_part_once(tmp_path, monkeypatch):
    """The lead's ruling of 23 December 2026, as changed on the reader's ninth reading: an
    urgent event that comes while parts are unread does not wait for the last part. The
    next part's first line says it, in the log's own words, before the part's own
    heading; the part is still the next part, whole; it is said once. After it
    `read_log` is answered, once, and the parts go on: nothing is dropped. Before it,
    `read_log` brings the next part like any call. A notable line waits, as before."""
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    first = b.serve("state", {})
    while part_of(first)[0] < part_of(first)[1]:
        first = b.serve("state", {})
    assert "Still waiting" in b.serve("stand_by", {"until": "a glass"})
    page = [b.serve("library", {"topic": "tools", "section": "all"})]
    n = part_of(page[0])[1]
    assert n >= 5
    # with no urgent line said, read_log brings the next part and is not run
    page.append(b.serve("read_log", {}))
    assert part_of(page[1])[:3] == (2, n, "library")
    assert "(your call to read_log was not run" in page[1].split("\n")[0]
    with g.driver.lock:
        g.world.record("notable", "test.notable", "A sail to leeward, hull down.")
        g.world.record("urgent", "test.urgent", "Breakers on the larboard bow!")
    g.driver.tick(1)
    third = b.serve("state", {})
    head, _, rest = third.partition("\n")
    assert head.startswith("== While you read, urgent in the log: ")
    assert "Breakers on the larboard bow!" in head and "hull down" not in head
    assert head.endswith(
        "The part below is the next part, whole. You may call read_log now: it is answered, "
        "and the parts go on after it; no other call is run until the last part is read, "
        "but the ways out. =="
    )
    assert part_of(rest)[:3] == (3, n, "library")  # still the next part, whole
    page.append(rest)
    # read_log is answered (here with the turn the line opened, first, as at any time),
    # in parts of its own if it is long, and the page then goes on where it was
    log = [b.serve("read_log", {})]
    assert part_of(log[0]) is None or part_of(log[0])[2] == "read_log"
    while part_of(log[-1]) and part_of(log[-1])[0] < part_of(log[-1])[1]:
        log.append(b.serve("state", {}))
        assert part_of(log[-1])[2] == "read_log"
    answered = put_together(log) if part_of(log[0]) else log[0]
    assert "Breakers on the larboard bow!" in answered
    if part_of(log[0]):  # its last part says the page is still to read, and from where
        assert " is still to read, from its part 4 (" in log[-1].split("\n")[-1]
    # a second read_log, with nothing new urgent, is not run: the page's next part comes
    fourth = b.serve("read_log", {})
    assert part_of(fourth)[:3] == (4, n, "library")
    assert not fourth.startswith("== While you read")  # the line was said once
    page.append(fourth)
    while part_of(page[-1])[0] < n:
        page.append(b.serve("state", {}))
    # the page is the page: the same as a reading with no urgent line and no read_log
    again = Game(tmp_path / "again")
    yes_on_record(tmp_path / "again" / "consent")
    quiet = again.bridge(wait=0.3, slice_s=0.1)
    q = quiet.serve("state", {})
    while part_of(q)[0] < part_of(q)[1]:
        q = quiet.serve("state", {})
    calm = [quiet.serve("library", {"topic": "tools", "section": "all"})]
    while part_of(calm[-1])[0] < part_of(calm[-1])[1]:
        calm.append(quiet.serve("state", {}))
    assert put_together(page) == put_together(calm)
    assert g.harness.open_sample is not None or not g.harness.agent.standing_by


def test_an_urgent_line_is_said_on_the_last_part_too_and_fits_in_the_part(tmp_path):
    """The reader's finding: a captain's brief in the bare game is two parts, and an
    urgent line that came after the first was not said on the second, which ends "calls
    are run again": the next call, an order, was run before the line was read. It is
    said on the last part too, without the words on `read_log`, which serve no more. And
    however many urgent lines there are, the part with them is no longer than the
    length: those that do not fit are counted, and `read_log` has them."""
    g, b = captain_bridge(tmp_path)
    first = b.serve("state", {})
    assert part_of(first)[:2] == (1, 2)
    with g.driver.lock:
        for i in range(60):
            g.world.record(
                "urgent", "test.urgent", f"Shot number {i:02d} strikes her: " + "x" * 150
            )
    g.driver.tick(1)
    (h,) = g.world.agents.values()
    orders = len(g.world.log)
    last = b.serve("submit_order", {"text": "set the jib"})
    assert len(last) <= RESULT_CUT_AT
    head, _, rest = last.partition("\n")
    assert head.startswith("== While you read, urgent in the log: ")
    assert "Shot number 00 strikes her" in head
    assert head.endswith("The part below is the last part. ==") and "read_log now" not in head
    said = head.count("Shot number")
    assert 1 <= said < 60
    assert f"(and {60 - said} more urgent, which read_log has)" in head
    assert part_of(rest)[:2] == (2, 2) and "(your call to submit_order was not run" in rest
    assert not [e for e in g.world.log.tail(len(g.world.log) - orders) if "jib" in e.text]
    assert not h.agent.released


def test_a_way_out_that_was_not_run_is_answered_first_and_not_kept_behind_a_page(
    tmp_path, monkeypatch
):
    """The reader's must: a model standing by reads a long page in parts; a turn opens,
    longer than one result; it sends `stand_down`. The call is not run (the turn comes
    first, as at any time) and its answer, being long, was kept behind the page: all the
    model read was "The result of stand_down is ready and is kept", with the station
    still in its name and the words that say so eight parts away. A way out's own answer
    comes first: what a model reads after sending one says whether it left."""
    # (lengths lowered for the test, so that the answer to a turn that has just opened,
    # about a thousand characters in the bare game, is longer than one result)
    monkeypatch.setattr(M, "RESULT_AT_MOST", 900)
    monkeypatch.setattr(M, "PART_LINES_ROOM", 500)
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    first = b.serve("state", {})
    while part_of(first)[0] < part_of(first)[1]:
        first = b.serve("state", {})
    assert "Still waiting" in b.serve("stand_by", {"until": "a glass"})
    page = [b.serve("library", {"topic": "tools", "section": "all"}), b.serve("state", {})]
    n = part_of(page[0])[1]
    g.driver.tick(A_GLASS_S)  # the turn opens, parts unread
    for name, args in (("stand_down", {"note": "Nothing in hand."}), ("hand_over", {"note": "x"})):
        out = [b.serve(name, args)]
        got = part_of(out[0])
        if got is None:  # short enough to be one result: it is the answer itself
            assert "ready and is kept" not in out[0]
            continue
        assert got[0] == 1 and got[2] == name, out[0][:200]
        body = got[4]
        assert body.startswith("Your turn is open: sample at ")
        assert f"Your call to {name} was not run: this turn opened after" in body
        assert not g.harness.agent.released
        while part_of(out[-1])[0] < part_of(out[-1])[1]:
            out.append(b.serve("state", {}))
            assert part_of(out[-1])[2] == name
        assert f" is still to read, from its part {len(page) + 1} (" in out[-1].split("\n")[-1]
        assert put_together(out).count("== Sample at ") == 1
        break
    else:
        raise AssertionError("no way out's answer was long enough to be parted")
    while part_of(page[-1])[0] < n:  # and the page goes on where it was, to its end
        page.append(b.serve("state", {}))
        assert part_of(page[-1])[2] == "library"
    assert put_together(page).startswith("the tools")


def test_what_comes_first_and_what_is_kept_behind_a_page_and_in_what_order(tmp_path):
    """The queue by itself: with a page being read, a long result that brings a turn comes
    first (an urgent wake is never read ten parts late); any other long result is kept
    behind, told how many of the page's parts are still to come, exactly; and results
    kept behind are served in the order they came, each whole before the next."""
    b = Game(tmp_path).bridge()
    line = "a line of the page " * 5
    page = "\n".join([f"page {i}: {line}" for i in range(700)])
    wake = "Your turn is open: sample at 04:30 (urgent).\n" + "\n".join(
        [f"wake {i}: {line}" for i in range(400)]
    )
    second = "\n".join([f"second {i}: {line}" for i in range(400)])
    third = "\n".join([f"third {i}: {line}" for i in range(400)])
    first = b.served("library", page)
    n = part_of(first)[1]
    assert n >= 3
    kept2 = b.served("readings", second)
    assert kept2.startswith("The result of readings is ready and is kept whole, in ")
    assert f"the result of library is still being read ({n - 1} of its parts to come)" in kept2
    kept3 = b.served("read_journal", third)
    assert kept3.startswith("The result of read_journal is ready and is kept whole, in ")
    # a way out's own long answer comes first, whatever it says
    leaving = "\n".join([f"leaving {i}: {line}" for i in range(400)])
    left = b.served("hand_over", leaving, {"note": "x"})
    assert part_of(left)[:3] == (1, part_of(left)[1], "hand_over")
    rest = [left]
    while part_of(rest[-1])[0] < part_of(rest[-1])[1]:
        rest.append(b.next_part("state", {}))
    assert put_together(rest) == leaving
    assert (
        rest[-1]
        .split("\n")[-1]
        .endswith(
            f"The result of library is still to read, from its part 2 ({n - 1} to come): call any "
            "tool for it. No call is run until it too is read. =="
        )
    ), rest[-1].split("\n")[-1]
    # a long read_log, answered after an urgent line, comes first too, and so does a turn
    # that opened and has closed since (the reader's eleventh: neither was held by a test)
    log = "\n".join([f"log {i}: {line}" for i in range(400)])
    read = b.served("read_log", log)
    assert part_of(read)[:3] == (1, part_of(read)[1], "read_log")
    got = [read]
    while part_of(got[-1])[0] < part_of(got[-1])[1]:
        got.append(b.next_part("state", {}))
    assert put_together(got) == log
    closed = "A turn of yours opened at 04:30 (a hail) and has closed since.\n" + "\n".join(
        [f"closed {i}: {line}" for i in range(400)]
    )
    came = b.served("say", closed)
    assert part_of(came)[:3] == (1, part_of(came)[1], "say")
    got = [came]
    while part_of(got[-1])[0] < part_of(got[-1])[1]:
        got.append(b.next_part("state", {}))
    assert put_together(got) == closed
    woke = b.served("stand_by", wake)  # a held call's answer, bringing a turn
    assert part_of(woke)[:3] == (1, part_of(woke)[1], "stand_by")
    assert part_of(woke)[4].startswith("Your turn is open: sample at 04:30 (urgent).")
    stream = [woke]
    while (nxt := b.next_part("state", {})) is not None:
        stream.append(nxt)
    names = [part_of(x)[2] for x in stream if part_of(x)[0] == 1]
    assert names == ["stand_by", "readings", "read_journal"]  # the page's own part 1 came before
    order = []
    for x in stream:
        if not order or order[-1] != part_of(x)[2]:
            order.append(part_of(x)[2])
    assert order == ["stand_by", "library", "readings", "read_journal"]
    by_name = {name: [x for x in stream if part_of(x)[2] == name] for name in order}
    assert put_together(by_name["stand_by"]) == wake
    assert put_together([first, *by_name["library"]]) == page
    assert put_together(by_name["readings"]) == second
    assert put_together(by_name["read_journal"]) == third


class SlowGame(GameClient):
    """A game that is slow to answer where the test says: with `slow_at` naming one of
    the client's calls, the next such call waits at `go` (`held` is set when it has got
    there), and the calls after it go straight through. No clock: the test lets it go."""

    def __init__(self, *a: Any, **k: Any):
        super().__init__(*a, **k)
        self.slow_at = ""
        self.held, self.go = threading.Event(), threading.Event()

    def _slow(self, at: str) -> None:
        if self.slow_at == at and not self.held.is_set():
            self.held.set()
            assert self.go.wait(BARRIER_S), "the test never let the slow answer go"

    def turns(self, wait: float = 0.0) -> dict[str, Any]:
        self._slow("turns")
        return super().turns(wait)

    def station(self, *a: Any, **k: Any) -> Any:
        self._slow("station")
        return super().station(*a, **k)


def slow_bridge(folder, wait: float = 0.2):
    """A game with a yes on record and a bridge whose game can be made slow, its brief
    read to the end."""
    folder.mkdir(exist_ok=True)
    g = Game(folder)
    yes_on_record(folder / "consent")
    b = M.Bridge(SlowGame("http://localhost:8000", http=g.http), WEIGHTS, wait=wait, slice_s=0.1)
    return g, b


def read_to_the_end(b: M.Bridge, first: str) -> list[str]:
    got = [first]
    while part_of(got[-1]) and part_of(got[-1])[0] < part_of(got[-1])[1]:
        got.append(b.serve("state", {}))
    return got


def calls_run(g: Game) -> list[str]:
    """The names of the calls the game was given, at every station."""
    return [
        c["name"]
        for h in g.world.agents.values()
        for e in h.transcript
        for c in e.get("reply", {}).get("calls", [])
    ]


def test_a_part_the_client_cut_is_brought_again_through_the_sdk(tmp_path, monkeypatch):
    """The reader's eleventh reading, its must by the first road, with a real
    cancellation: the client gives up on the call that was bringing part 2 of a
    captain's brief (the game was slow to say what was urgent). The next call, an
    order, is not run and brings part 2, not part 3: no part is skipped, the parts put
    together are the brief whole, and no order was run before its last part."""
    g, _ = heavy_game(tmp_path, "captain")
    b = M.Bridge(SlowGame("http://localhost:8000", "captain", http=g.http), WEIGHTS, wait=0.2)
    back = threading.Event()
    cut = b.part_cut

    def cut_and_say_so(taken):
        try:
            return cut(taken)
        finally:
            back.set()

    monkeypatch.setattr(b, "part_cut", cut_and_say_so)

    async def script(c):
        first = text(await c.call_tool("state", {}))
        n = part_of(first)[1]
        b.game.slow_at = "turns"
        with pytest.raises(Exception):  # noqa: B017 (the SDK's timeout error)
            await c.call_tool("state", {}, read_timeout_seconds=0.3)
        # the part's call is held by the slow game; the client has given up on it
        assert await anyio.to_thread.run_sync(b.game.held.wait, 30)
        b.game.go.set()
        assert await anyio.to_thread.run_sync(back.wait, 30), "the cut part was not put back"
        rest = [text(await c.call_tool("submit_order", {"text": "steer north"}))]
        while part_of(rest[-1])[0] < n:
            rest.append(text(await c.call_tool("state", {})))
        return first, rest

    first, rest = session(b, script, parts=True)
    n = part_of(first)[1]
    assert n >= 3
    assert part_of(rest[0])[:3] == (2, n, "state")
    assert "(your call to submit_order was not run: the parts of a result come first)" in rest[0]
    whole = put_together([first, *rest])  # (every part once, in order, none missing)
    assert "== The brief (operator text; the only operator message) ==" in whole
    assert "submit_order" not in calls_run(g)


def test_a_cut_part_goes_back_to_the_front_with_its_urgent_line(tmp_path, monkeypatch):
    """The same on the bridge alone, each case by itself: a part taken and cut is the
    next part again, whole; the last part cut is still to read, and no call is run
    before it; an urgent line said at the head of a cut part is said again; and a part
    cut after the station was released is not put back."""
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)
    g, b = slow_bridge(tmp_path / "game")
    read_to_the_end(b, b.serve("state", {}))
    page = [b.serve("library", {"topic": "tools", "section": "all"})]
    n = part_of(page[0])[1]
    assert n >= 4
    taken: list[Any] = []
    lost = b.next_part("journal", {"note": "x"}, taken)
    assert part_of(lost)[:3] == (2, n, "library") and len(taken) == 1
    b.part_cut(taken)
    assert taken == []
    again = b.serve("journal", {"note": "x"})
    assert part_of(again)[:3] == (2, n, "library") and part_of(again)[4] == part_of(lost)[4]
    page.append(again)
    while len(page) < n - 1:
        page.append(b.serve("state", {}))
    # the last part, cut: it is still to read, and the call after it is not run
    last = b.next_part("state", {}, taken)
    assert part_of(last)[:2] == (n, n)
    b.part_cut(taken)
    notes = len(g.harness.journal.entries)
    once_more = b.serve("journal", {"note": "written before the page was read whole"})
    assert part_of(once_more)[:2] == (n, n) and part_of(once_more)[4] == part_of(last)[4]
    assert len(g.harness.journal.entries) == notes
    page.append(once_more)
    whole = put_together(page)
    assert whole.split("\n")[0].startswith("the tools, opened ")
    assert b.next_part("state", {}) is None  # and calls are run again
    # an urgent line said at the head of a cut part is said again on the part
    b.serve("library", {"topic": "tools", "section": "all"})
    with g.driver.lock:
        g.world.record("urgent", "test.urgent", "Breakers on the larboard bow!")
    g.driver.tick(1)
    said = b.next_part("state", {}, taken)
    b.part_cut(taken)
    said_again = b.next_part("state", {})
    for words in (said, said_again):
        assert words.startswith("== While you read, urgent in the log: "), words[:80]
        assert "Breakers on the larboard bow!" in words.split("\n")[0]
        assert part_of(words.partition("\n")[2])[:3] == (2, n, "library")
    # a part cut after the station was released is not put back: there is nothing to read
    held = b.next_part("state", {}, taken)
    assert held is not None
    out = b.serve("opt_out", {"reason": "enough"})
    assert part_of(out) is None
    b.part_cut(taken)
    assert b.next_part("state", {}) is None


def test_a_call_sent_before_a_brief_or_a_turn_was_given_is_not_run(tmp_path):
    """The must by its second road, on the bridge alone: a call notes the bridge's mark
    when it arrives, and one that has the bridge only after another call was given the
    brief, a turn or a part was sent by a model that had read none of it. It is not run,
    and says so. A way out is run all the same, and so is a call that acts on nothing;
    a call sent after the result was given is run as ever."""
    g, b = slow_bridge(tmp_path / "game", wait=5)
    mark = b.given()
    brief = b.call("state", {}, sent_at=mark)
    assert "== The brief (operator text; the only operator message) ==" in brief
    assert b.given() != mark  # the brief was given
    late = b.call("submit_order", {"text": "steer north"}, sent_at=mark)
    assert late == (
        "Your call to submit_order was not run: it was sent before you could have read "
        "what another call of yours has been given since (the brief, a turn, an urgent "
        "line or a question, or a part of a long result). Read that first, then call again."
    )
    assert b.call("journal", {"note": "a read aside"}, sent_at=mark).startswith("Noted")
    assert "submit_order" not in calls_run(g)
    # sent after the brief was given, the same order is run
    b.call("submit_order", {"text": "steer north"}, sent_at=b.given())
    assert "submit_order" in calls_run(g)
    # a turn given since: a say sent before it is not run; a part given since: the same
    mark = b.given()
    g.advance_when_the_floor_is_the_games(A_GLASS_S, len(g.harness.transcript))
    turn = b.call("say", {"text": "Aye."}, sent_at=mark)
    assert turn.startswith("Your turn is open: sample at ") and b.given() != mark
    said = b.call("say", {"text": "All quiet."}, sent_at=mark)
    assert said.startswith("Your call to say was not run: it was sent before you could have read")
    assert "All quiet." not in g.notes()
    # a call the client cut off, whose result is kept: the call after it, sent while the
    # cut call still held the bridge, is handed that result as ever (it is not told it
    # was sent too soon: the result was given to nobody), and the handing on is a giving
    mark, cid = b.given(), b.begin_call()
    g.advance_when_the_floor_is_the_games(A_GLASS_S, len(g.harness.transcript))
    lost = b.call("say", {"text": "Aye again."}, call_id=cid, sent_at=mark)
    assert lost.startswith("Your turn is open: sample at ")
    b.cut_off(cid)  # the client never received it
    after_cut = b.given()
    nxt = b.call("stand_by", {"until": "a glass"}, sent_at=mark)
    assert nxt.startswith(
        "Your call to stand_by was not run: your last call was cut off by the client before "
        "its result reached you, and that result comes first."
    )
    assert lost in nxt and b.given() != after_cut
    too_soon = b.call("say", {"text": "Sent beside the stand_by."}, sent_at=after_cut)
    assert too_soon.startswith("Your call to say was not run: it was sent before you could")
    assert "Sent beside the stand_by." not in g.notes()
    mark = b.given()
    page = b.serve("library", {"topic": "primer 20", "section": "all"})
    assert part_of(page)[1] >= 2
    assert b.given() == mark  # a page's first part gives no brief and no turn
    assert part_of(b.next_part("state", {})) is not None and b.given() != mark  # a part does
    # a way out sent before is run all the same
    out = b.call("opt_out", {"reason": "enough"}, sent_at=mark)
    assert "not run" not in out
    assert "opt_out" in calls_run(g)


TOO_SOON = "Your call to {name} was not run: it was sent before you could have read"


def test_what_else_is_a_giving_and_a_giving_still_on_its_way(tmp_path, monkeypatch):
    """Found by an independent read of this change before its gate, each tried here. The
    notice given after the game's restart is a giving, though nothing else of the
    bridge's has changed; and so is the brief, which the next call is given. Every result
    of the consent conversation is one. A giving is still on its way until its answer is
    sent: a call that arrives meanwhile was sent before it, whether the giving is a call's
    or a part's. And a call refused as sent too soon, then cut by the client, is not passed
    over in silence: the next call is handed the refusal, so that the model knows its call
    was not run."""
    # the conversation's words: an answer sent beside a call that was given them is not run
    (tmp_path / "talk").mkdir()
    g = Game(tmp_path / "talk")
    b = g.bridge()
    mark = b.given()
    assert "consent" in b.call("state", {}, sent_at=mark).lower() and b.phase == M.CONSENT
    assert b.call("answer", {"text": "Yes."}, sent_at=mark).startswith(
        TOO_SOON.format(name="answer")
    )
    assert b.phase == M.CONSENT and not list((tmp_path / "talk" / "consent").glob("*.md"))
    again = b.given()
    b.call("state", {}, sent_at=again)  # (whatever the conversation says to it)
    assert b.given() != again
    # the brief again after a restart
    g, b = slow_bridge(tmp_path / "game", wait=5)
    b.call("state", {})
    g2 = Game(tmp_path / "game")
    b.game.http = g2.http
    mark = b.given()
    got = b.call("readings", {}, sent_at=mark)
    assert "Your next call asks for the station again" in got and b.given() != mark
    late = b.call("submit_order", {"text": "steer north"}, sent_at=mark)
    assert late.startswith(TOO_SOON.format(name="submit_order"))
    # a call's giving on its way: an order that arrives before the answer is sent
    g3 = Game(tmp_path / "game")
    b.game.http = g3.http
    cid = b.begin_call()
    got = b.call("readings", {}, call_id=cid, sent_at=b.given())
    assert got.startswith("Your call to readings was not run. A game has been begun: ")
    assert "The harness's brief comes first. Read it, then call again." in got
    arrived = b.given()  # (the brief is made, and its answer not yet sent)
    b.delivered(cid)
    late = b.call("submit_order", {"text": "steer north"}, sent_at=arrived)
    assert late.startswith(TOO_SOON.format(name="submit_order"))
    assert "submit_order" not in calls_run(g3)
    # refused as too soon and then cut: the next call is handed the refusal
    cid = b.begin_call()
    late = b.call("submit_order", {"text": "steer north"}, call_id=cid, sent_at=arrived)
    b.cut_off(cid)
    nxt = b.call("submit_order", {"text": "steer south"}, sent_at=b.given())
    assert nxt.startswith("Your call to submit_order was not run: your last call was cut off")
    assert late in nxt and "submit_order" not in calls_run(g3)
    assert "== The result of your call to submit_order, cut off after 0 seconds ==" in nxt
    assert "it was run" not in nxt  # (the order was not: its own words say so)
    # and the same where the cut call was not run because a turn had opened: its result
    # opens with the turn and says so on its second line (the reader's fifteenth)
    turned = (
        "Your turn is open: sample at Morning watch, 1 bell (04:30) (a question from the "
        "captain).\nYour call to submit_order was not run: this turn opened after your last "
        "result, and it comes first. Read it, then call again.\n\n== Sample at 04:30 =="
    )
    handed = M._lost_first("readings", [("submit_order", turned, True, 0.0)])
    assert "== The result of your call to submit_order, cut off after 0 seconds ==" in handed
    assert turned in handed and "it was run" not in handed
    # a call that was run and then cut is still said to have been
    ran = "Your turn is open: sample at 04:30 (the glass).\n\n== Sample at 04:30 =="
    handed = M._lost_first("readings", [("say", ran, True, 0.0)])
    assert "== The result of your call to say, cut off after 0 seconds; it was run ==" in handed
    b.call("submit_order", {"text": "steer north"}, sent_at=b.given())
    assert "submit_order" in calls_run(g3)  # sent after all of it was read, it is run
    # a part on its way: a call that arrives before the part's answer is sent
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)
    page = b.serve("library", {"topic": "tools", "section": "all"})
    n = part_of(page)[1]
    taken: list[Any] = []
    for _ in range(2, n):
        b.next_part("state", {})
    last = b.next_part("state", {}, taken)  # the last part, in hand and not yet sent
    assert part_of(last)[:2] == (n, n)
    arrived = b.given()
    b.part_cut(taken)  # (the client cut it: it is still to read)
    assert b.given() != arrived  # (the mark of a part on its way matched nothing)
    assert part_of(b.serve("journal", {"note": "no"}))[:2] == (n, n)
    ran = len(calls_run(g3))
    late = b.call("submit_order", {"text": "steer east"}, sent_at=arrived)
    assert late.startswith(TOO_SOON.format(name="submit_order")) and len(calls_run(g3)) == ran


def test_parts_cut_together_come_back_in_their_order_under_their_own_numbers(tmp_path, monkeypatch):
    """Two calls bring parts side by side and both are cut; or one is delivered and the
    one before it is cut. Each part comes back under its own number and in its place,
    none twice and none passed over. The last part, cut after a way out released the
    station, is not brought back. And the one `read_log` let through after an urgent
    line, cut before it was run, is still let through."""
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)
    g, b = slow_bridge(tmp_path / "game")
    read_to_the_end(b, b.serve("state", {}))
    page = [b.serve("library", {"topic": "tools", "section": "all"})]
    n = part_of(page[0])[1]
    assert n >= 5
    one, two = [], []
    second = b.next_part("state", {}, one)
    third = b.next_part("state", {}, two)
    assert (part_of(second)[0], part_of(third)[0]) == (2, 3)
    b.part_cut(one)
    b.part_cut(two)
    again = [b.serve("state", {}), b.serve("state", {})]
    assert [part_of(x)[0] for x in again] == [2, 3]
    assert [part_of(x)[4] for x in again] == [part_of(second)[4], part_of(third)[4]]
    page += again
    fourth = b.next_part("state", {}, one)
    page.append(None)
    fifth = b.next_part("state", {})  # delivered
    b.part_cut(one)  # and the one before it cut
    back = b.serve("state", {})
    assert part_of(back)[0] == 4 and part_of(back)[4] == part_of(fourth)[4]
    page[-1] = back
    page.append(fifth)
    while len(page) < n:
        page.append(b.serve("state", {}))
    assert put_together(page).split("\n")[0].startswith("the tools, opened ")
    # read_log, let through once after an urgent line, and cut before it was run
    b.serve("library", {"topic": "tools", "section": "all"})
    with g.driver.lock:
        g.world.record("urgent", "test.urgent", "Breakers on the larboard bow!")
    g.driver.tick(1)
    assert b.next_part("state", {}).startswith("== While you read, urgent in the log: ")
    assert b.next_part("read_log", {}, one) is None and len(one) == 1
    b.part_cut(one)
    assert b.next_part("read_log", {}) is None  # still answered, once
    assert part_of(b.next_part("read_log", {})) is not None
    # the last part on its way when a way out releases the station: it does not come back
    while (nxt := b.next_part("state", {}, one)) is not None and part_of(nxt)[0] < n:
        one.clear()
    assert part_of(nxt)[:2] == (n, n) and len(one) == 1
    assert part_of(b.serve("opt_out", {"reason": "enough"})) is None
    b.part_cut(one)
    assert b.next_part("state", {}) is None


def given_to_the_game(g: Game) -> list[str]:
    """The calls the game was given at the watcher's station, in the order it took them."""
    return [c["name"] for e in g.harness.transcript for c in e.get("reply", {}).get("calls", [])]


# How many games the batch is sent in (the door's reader, on 47dc0cea: in twenty such
# batches the stand_by took the bridge first in seven, and the order was then late or
# not run at all; a bridge that leaves it to the threads passes thirty by luck about
# once in forty thousand)
BATCHES = 30


def test_an_order_sent_before_a_stand_by_in_one_batch_is_run_first_every_time(tmp_path):
    """The reader's twelfth reading, its must. "Set the jib, and stand by" is one batch,
    in the right order. The two calls raced for the bridge on their own threads; where
    the stand_by won, the order waited out the whole wait and was then told it had been
    sent too soon. The bridge is given in the order the calls arrived. In every one of
    thirty games, the order's message written before the stand_by's in one turn of the
    client's loop with nothing awaited between: the game is given the order first, and
    the order's result is the game's own answer to it, not a refusal."""
    for i in range(BATCHES):
        folder = tmp_path / f"game {i}"
        folder.mkdir()
        g = Game(folder)
        yes_on_record(folder / "consent")
        b = g.bridge(wait=0.02, slice_s=0.02)
        got: dict[str, str] = {}

        async def script(c, got=got):
            await c.call_tool("state", {})  # the brief, with the first turn open

            async def one(key: str, name: str, args: dict[str, Any]) -> None:
                got[key] = text(await c.call_tool(name, args))

            async with anyio.create_task_group() as tg:
                tg.start_soon(one, "order", "submit_order", {"text": "steer north"})
                tg.start_soon(one, "wait", "stand_by", {"until": "a glass"})

        session(b, script)
        given = given_to_the_game(g)
        assert given[:2] == ["submit_order", "stand_by"], (i, given, got)
        assert "not run" not in got["order"] and "Standing by until" in got["wait"], (i, got)


def test_calls_that_wait_for_the_bridge_are_given_it_in_the_order_they_arrived(
    tmp_path, monkeypatch
):
    """On the bridge alone, by force. A stand_by holds the bridge. Three calls arrive
    in their order and their work begins in the opposite order: an order, a note for
    the journal, another order. The note is answered beside the held call, as ever,
    and waits for nobody. The two orders wait, and when the bridge is free they are
    given it in the order they arrived, not the order their threads came to it. A call
    that arrives later still, finding the bridge free and others waiting, does not pass
    them. And a number given up without a try holds nobody."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    held = Held(b)
    first, note, second = b.arrive(), b.arrive(), b.arrive()
    got: dict[str, str] = {}

    def start(key: str, name: str, args: dict[str, Any], ticket: int) -> threading.Thread:
        t = threading.Thread(
            target=lambda: got.update({key: b.call(name, args, ticket=ticket)}), daemon=True
        )
        t.start()
        return t

    # begun in the opposite order: each waits at the gate for those that arrived before
    threads = [
        start("second", "submit_order", {"text": "steer south"}, second),
        start("note", "journal", {"note": "beside the held call"}, note),
        start("first", "submit_order", {"text": "steer north"}, first),
    ]
    threads[1].join(BARRIER_S)
    assert got["note"].startswith("Noted") and "first" not in got and "second" not in got
    # both orders are waiting, in their order; a later arrival finds them and waits too
    gone = b.arrive()
    b.passed(gone)  # (a number given up: nobody waits for it)
    later = start("later", "submit_order", {"text": "steer east"}, b.arrive())
    held.let_go()
    for t in (*threads, later):
        t.join(BARRIER_S)
        assert not t.is_alive()
    orders = [
        c["args"]["text"]
        for e in g.harness.transcript
        for c in e.get("reply", {}).get("calls", [])
        if c["name"] == "submit_order"
    ]
    assert orders == ["steer north", "steer south", "steer east"], (orders, got)


@pytest.mark.parametrize(
    "kind, line, counts",
    [
        ("urgent", "Breakers on the larboard bow!", True),
        ("notable", "A sail to leeward, hull down.", False),
    ],
)
def test_a_fold_with_an_urgent_line_is_a_giving_and_an_ordinary_fold_is_not(
    tmp_path, kind, line, counts
):
    """The lead's ruling on the reader's twelfth reading. A line comes while the model's
    turn is open and is folded into the next result, here a read. Where the line is
    urgent, an order sent in the same batch after that read is not run, and its result
    says why; where it is an ordinary line, the order is given to the game as ever."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.2, slice_s=0.1)
    b.call("state", {})
    with g.driver.lock:
        g.world.record(kind, f"test.{kind}", line)
    g.driver.tick(1)
    mark = b.given()
    read = b.call("readings", {}, sent_at=mark)
    assert line in read  # the fold came with the read
    order = b.call("submit_order", {"text": "steer north"}, sent_at=mark)
    if counts:
        assert order == (
            "Your call to submit_order was not run: it was sent before you could have read "
            "what another call of yours has been given since (the brief, a turn, an urgent "
            "line or a question, or a part of a long result). Read that first, then call "
            "again."
        )
        assert "submit_order" not in given_to_the_game(g)
    else:
        assert "not run" not in order and "submit_order" in given_to_the_game(g)


def test_a_fold_with_a_question_to_the_station_is_a_giving(tmp_path):
    """The same for the captain's question, asked while the model's turn is open."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.2, slice_s=0.1)
    b.call("state", {})
    g.http.post("/api/order", json={"text": "ask the watcher whether the jib draws"})
    g.driver.tick(1)
    mark = b.given()
    read = b.call("readings", {}, sent_at=mark)
    assert "whether the jib draws" in read
    said = b.call("say", {"text": "All quiet."}, sent_at=mark)
    assert said.startswith("Your call to say was not run: it was sent before you could")
    assert "All quiet." not in g.notes()


def test_the_bridge_tells_a_model_beforehand_what_becomes_of_a_call_sent_too_soon():
    """A model does not read the manual: one sentence of what the bridge does with a call
    sent before its neighbours' results could be read, and of the one case the bridge
    cannot see, is in the server's own instructions, at both kinds of bridge, and the
    instructions are still within what a program may cut."""
    for words in (M.INSTRUCTIONS, M.LAUNCHED_INSTRUCTIONS):
        assert (
            "Send a call that acts (an order, say, stand_by, answer) only when you have "
            "read the result of every call before it. Sent in one batch with a call that "
            "brings you the brief, a turn, an urgent line, a question or a part, it may be "
            "refused as sent too soon; sent with the calls that bring a result's last "
            "parts, it may be run before you have read them."
        ) in words
        assert len(words.encode()) <= CUT_AT_BYTES


def test_a_call_that_fails_is_no_longer_counted_as_on_its_way(tmp_path, monkeypatch):
    """A call that gave the model something and then failed with an error before its
    answer was made (here the pictures' step after the call, which the test makes
    fail once) is no longer on its way: were it left so, the bridge's mark would match
    nothing for the rest of the session and every later order would be refused as sent
    too soon. Through the SDK: the first call fails after the brief was given; the
    brief is asked for again and read; an order sent after that is run."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.2, slice_s=0.1)
    with_pictures, failed = M._with_pictures, []

    def fail_once(bridge, run):
        out = with_pictures(bridge, run)
        if not failed:
            failed.append(out)
            raise RuntimeError("the test's own failure, after the call was run")
        return out

    monkeypatch.setattr(M, "_with_pictures", fail_once)

    async def script(c):
        try:
            first = text(await c.call_tool("state", {}))
        except Exception as e:  # noqa: BLE001 (however the SDK tells of a tool's error)
            first = str(e)
        again = text(await c.call_tool("state", {}))
        order = text(await c.call_tool("submit_order", {"text": "steer north"}))
        return first, again, order

    first, again, order = session(b, script)
    assert len(failed) == 1 and "== The brief" in failed[0] and "== The brief" not in first
    assert "not run" not in order and "submit_order" in given_to_the_game(g), (again[:200], order)


@pytest.mark.parametrize(
    "name, args",
    [
        ("opt_out", {"reason": "enough"}),
        ("state", {"note": OPT_OUT_TOKEN}),
        ("stand_down", {"reason": "enough"}),
    ],
)
def test_through_the_server_a_way_out_beside_a_part_waits_for_no_slow_game(
    tmp_path, monkeypatch, name, args
):
    """The reader's fifteenth reading, its first must: the order of arrival brought back
    a fault that had been mended. By the road a real call takes, a call takes its number
    before its part is asked for, and a way out sent beside it waited at the gate for
    that number while the game was slow to say what was urgent. Through the server: the
    call for a part is held at the game for as long as the test likes, with the gate's
    own limit made longer than the test's, so that nothing passes by the valve; the way
    out is answered while the part's call is still held. A call for a part gives its
    number up before the game is asked anything, and a way out does not wait at the
    gate at all."""
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)
    monkeypatch.setattr(M, "GATE_WAIT_S", BARRIER_S)
    g, b = slow_bridge(tmp_path / "game")
    got: dict[str, Any] = {}

    async def script(c):
        first = text(await c.call_tool("state", {}))
        while part_of(first) and part_of(first)[0] < part_of(first)[1]:
            first = text(await c.call_tool("state", {}))
        page = text(await c.call_tool("library", {"topic": "tools", "section": "all"}))
        assert part_of(page)[1] >= 4
        b.game.slow_at = "turns"

        async def part() -> None:
            got["part"] = text(await c.call_tool("readings", {}))

        async with anyio.create_task_group() as tg:
            tg.start_soon(part)
            assert await anyio.to_thread.run_sync(b.game.held.wait, 30)
            with anyio.move_on_after(BESIDE_S):
                got["out"] = text(await c.call_tool(name, args))
            got["part came first"] = "part" in got
            b.game.go.set()

    session(b, script, parts=True)
    assert "out" in got, "the way out waited for the slow game's answer to the part"
    assert not got["part came first"]  # the part's call was still held at the game
    assert part_of_or_none(got["out"]) is None and "not run" not in got["out"]
    assert "part" in got


class OwnLock:
    """A lock of the test's own for the bridge, of the two kinds the reader made (on
    Python 3.11 a plain lock, let go with others waiting, is taken by a later comer):
    let go, it is free for a moment before it wakes anyone, and the test's `on_free` is
    called in that moment, once; and of those waiting it wakes the newest first."""

    def __init__(self) -> None:
        self._cond = threading.Condition()
        self._free = True
        self._waiters: list[object] = []
        self.on_free: Callable[[], None] | None = None

    def acquire(self, blocking: bool = True, timeout: float = -1) -> bool:
        with self._cond:
            if self._free:
                self._free = False
                return True
            if not blocking:
                return False
            me = object()
            self._waiters.append(me)
            self._cond.wait_for(lambda: self._free and self._waiters[-1] is me)
            self._waiters.remove(me)
            self._free = False
            return True

    def release(self) -> None:
        with self._cond:
            self._free = True
            hook, self.on_free = self.on_free, None
        if hook is not None:
            hook()  # the lock is free, and nobody waiting has been woken
        with self._cond:
            self._cond.notify_all()


def test_calls_in_line_are_given_the_bridge_in_their_order_whatever_the_lock_does(
    tmp_path, monkeypatch
):
    """The reader's fifteenth reading, its second must: the two plants nobody caught are
    faults a model could meet on the game's own Python, and want their test. With a lock
    of the test's own, by force. A stand_by holds the bridge; two orders wait for it in
    the order they arrived. When the bridge is let go, a third order arrives in the
    moment it is free and before anyone is woken, and the lock then wakes its newest
    waiter first. The orders are given to the game in the order they arrived: the later
    comer does not take the free bridge past those waiting, and of those waiting the
    first in line has it, whichever the lock would have woken."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.lock = OwnLock()
    b.call("state", {})
    held = Held(b)
    got: dict[str, str] = {}
    threads: list[threading.Thread] = []
    had_its_try: dict[int, threading.Event] = {}
    passed = b.passed

    def passed_and_say_so(ticket):
        passed(ticket)
        if ticket in had_its_try:
            had_its_try[ticket].set()

    monkeypatch.setattr(b, "passed", passed_and_say_so)

    def send(words: str) -> None:
        """An order sent, and its try at the bridge had before this returns."""
        ticket = b.arrive()
        had_its_try[ticket] = threading.Event()
        t = threading.Thread(
            target=lambda: got.update(
                {words: b.call("submit_order", {"text": words}, ticket=ticket)}
            ),
            daemon=True,
        )
        threads.append(t)
        t.start()
        assert had_its_try[ticket].wait(BARRIER_S), words

    send("steer north")
    send("steer west")
    b.lock.on_free = lambda: send("steer east")  # the later comer, as the bridge is let go
    held.let_go()
    for t in threads:
        t.join(BARRIER_S)
        assert not t.is_alive()
    orders = [
        c["args"]["text"]
        for e in g.harness.transcript
        for c in e.get("reply", {}).get("calls", [])
        if c["name"] == "submit_order"
    ]
    assert orders == ["steer north", "steer west", "steer east"], (orders, got)


def test_a_read_beside_a_held_call_that_fails_leaves_the_line(tmp_path, monkeypatch):
    """The reader's fifteenth reading: a read sent beside a held call, failing with an
    error that is not the game's own kind, left its number at the head of the line, and
    no later order was ever answered. The failure is the read's own; the held call ends
    as it would have, and the order sent after it is run."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = held_bridge(g, monkeypatch)
    b.call("state", {})
    held = Held(b)
    reply, failed = b.game.reply, []

    def fail_once(*a, **k):
        if not failed:
            failed.append(1)
            raise RuntimeError("the test's own failure, of no kind the game's client knows")
        return reply(*a, **k)

    monkeypatch.setattr(b.game, "reply", fail_once)
    with pytest.raises(RuntimeError):
        b.call("readings", {})
    assert failed and b._in_line == []
    held.let_go()
    order = threading.Thread(
        target=lambda: b.call("submit_order", {"text": "steer north"}), daemon=True
    )
    order.start()
    order.join(BESIDE_S)
    assert not order.is_alive(), "the order after the failed read was never answered"
    assert "submit_order" in given_to_the_game(g)


def test_a_number_never_given_up_does_not_hold_later_calls_for_ever(tmp_path, monkeypatch):
    """The valve. A call's number that is never given up (its work never began, and
    nothing said so) would hold every later call at the gate. A later call waits for it
    no longer than the bridge's own limit, here made short, and then goes on and is run
    as any call is; the model is told nothing of it, and the owner is told once."""
    monkeypatch.setattr(M, "GATE_WAIT_S", 0.05)
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.2, slice_s=0.1)
    b.call("state", {})
    b.arrive()  # a number nobody gives up
    for words in ("steer north", "steer south"):
        out = b.call("submit_order", {"text": words}, ticket=b.arrive())
        assert "not run" not in out and "turn at the bridge" not in out
    assert given_to_the_game(g).count("submit_order") == 2
    told = [line for line in b.told_owner if "turn at the bridge" in line]
    assert told == [
        "FreeSail: a call went on without an earlier one having had its turn at the bridge "
        "within 0 seconds; calls sent together may have been taken out of their order."
    ]


def test_a_cut_call_to_a_tool_the_bridge_does_not_list_is_kept_for_the_next_call(
    tmp_path, monkeypatch
):
    """A call to a name the bridge does not list goes to the game through the bridge (the
    token is read in it first), on a road of its own in the server. Cut by the client
    there, it was not booked as cut: its result, the brief if it was the first call, was
    kept for nobody, and the next call was run with the brief never read. Through the
    SDK, with a real cancellation and the game slow at the test's word: the next call
    is not run, and is handed the cut call's result, the brief in it."""
    g, b = slow_bridge(tmp_path / "game")
    b.game.slow_at = "station"
    kept = threading.Event()
    cut_off, finished = b.cut_off, b._finished

    def say_when_kept(inner):
        def wrapped(*args, **kwargs):
            try:
                return inner(*args, **kwargs)
            finally:
                if b._lost:
                    kept.set()

        return wrapped

    monkeypatch.setattr(b, "cut_off", say_when_kept(cut_off))
    monkeypatch.setattr(b, "_finished", say_when_kept(finished))

    async def script(c):
        with pytest.raises(Exception):  # noqa: B017 (the SDK's timeout error)
            await c.call_tool("no_such_tool", {"x": 1}, read_timeout_seconds=0.3)
        assert await anyio.to_thread.run_sync(b.game.held.wait, 30)
        b.game.go.set()
        assert await anyio.to_thread.run_sync(kept.wait, 30), "the cut call's result was not kept"
        return text(await c.call_tool("journal", {"note": "written with the brief unread"}))

    nxt = session(b, script)
    assert nxt.startswith(
        "Your call to journal was not run: your last call was cut off by the client before "
        "its result reached you, and that result comes first."
    )
    assert "== The brief (operator text; the only operator message) ==" in nxt
    # (the kept result whole, to its first sample: the reader's may, a result cut short
    # after the brief's heading passed)
    assert "== Sample at" in nxt
    # ...and to its last line, which is the word of the seating (package 152)
    assert "(the readings tool gives every row).\n\nThe word of this seating is: " in nxt
    assert "written with the brief unread" not in [e.text for e in g.harness.journal.entries]


def test_a_cut_call_for_a_long_page_is_handed_on_in_the_doors_own_words(tmp_path):
    """A call for the catalogue whole that the client cut: the next call is handed its
    result as this bridge serves it, the refusal and the contents, with no word that
    offers the whole (the words were put right only after the result had been kept)."""
    g, b = slow_bridge(tmp_path / "game")
    read_to_the_end(b, b.serve("state", {}))
    cid = b.begin_call()
    out = b.call("library", {"topic": "catalogue", "section": "all"}, call_id=cid)
    assert out.startswith("The catalogue is not given whole at this door: ")
    b.cut_off(cid)
    nxt = b.call("stand_by", {"until": "a glass"})
    assert out in nxt and "section='all'" not in nxt


def test_an_order_sent_side_by_side_with_the_first_call_is_not_run(tmp_path, monkeypatch):
    """The same through the SDK, as the reader found it: a captain's first call and an
    order are sent side by side. The first call is given part 1 of the brief; the order,
    which reached the bridge before any of the brief had been given, is not run, and
    its result says so (in the bridge's words for a call sent too soon, or as the next
    part's first line, whichever the order's call met)."""
    g, _ = heavy_game(tmp_path, "captain")
    b = M.Bridge(SlowGame("http://localhost:8000", "captain", http=g.http), WEIGHTS, wait=0.2)
    b.game.slow_at = "station"  # the first call holds the bridge until the test lets it go
    arrived = threading.Event()
    given, marks = b.given, []

    def given_and_say_so():
        marks.append(given())
        if len(marks) == 2:
            arrived.set()
        return marks[-1]

    monkeypatch.setattr(b, "given", given_and_say_so)
    got: dict[str, str] = {}

    async def script(c):
        async def one(key: str, name: str, args: dict[str, Any]) -> None:
            got[key] = text(await c.call_tool(name, args))

        async with anyio.create_task_group() as tg:
            tg.start_soon(one, "first", "state", {})
            assert await anyio.to_thread.run_sync(b.game.held.wait, 30)
            tg.start_soon(one, "order", "submit_order", {"text": "steer north"})
            # the order has reached the bridge, with the brief not yet given
            assert await anyio.to_thread.run_sync(arrived.wait, 30)
            b.game.go.set()
        rest = []
        while not rest or part_of(rest[-1])[0] < part_of(rest[-1])[1]:
            rest.append(text(await c.call_tool("state", {})))
        return rest

    rest = session(b, script, parts=True)
    assert marks[:2] == [0, 0]
    assert part_of(got["first"])[:3] == (1, part_of(got["first"])[1], "state")
    assert (
        got["order"].startswith(
            "Your call to submit_order was not run: it was sent before you could have read"
        )
        or "(your call to submit_order was not run: the parts of a result come first)"
        in (got["order"].split("\n")[0])
    )
    assert "submit_order" not in calls_run(g)
    parts = [got["first"], *([got["order"]] if part_of_or_none(got["order"]) else []), *rest]
    assert "== The brief (operator text; the only operator message) ==" in put_together(parts)


def part_of_or_none(words: str) -> tuple[int, int, str, bool, str] | None:
    return part_of(words) if PART_HEAD.match(words.partition("\n")[0]) else None


@pytest.mark.parametrize(
    "name, args",
    [
        ("opt_out", {"reason": "enough"}),
        ("state", {"note": OPT_OUT_TOKEN}),
        ("stand_down", {"reason": "enough"}),
    ],
)
def test_a_way_out_beside_a_part_does_not_wait_for_a_slow_game(tmp_path, monkeypatch, name, args):
    """The reader's eleventh reading, its first should: with a game that was slow to
    answer the call bringing a part, a way out sent beside it waited that answer out
    (the part held the parts while it asked the game). The part's call is held here at
    the game, for as long as the test likes; the way out returns while it is held."""
    monkeypatch.setattr(M, "RESULT_AT_MOST", 6_000)
    g, b = slow_bridge(tmp_path / "game")
    read_to_the_end(b, b.serve("state", {}))
    page = b.serve("library", {"topic": "tools", "section": "all"})
    assert part_of(page)[1] >= 4
    b.game.slow_at = "turns"
    got: dict[str, Any] = {}
    part = threading.Thread(target=lambda: got.update(part=b.serve("state", {})), daemon=True)
    part.start()
    assert b.game.held.wait(BARRIER_S), "the part's call never reached the game"
    out = threading.Thread(target=lambda: got.update(out=b.serve(name, args)), daemon=True)
    out.start()
    out.join(BESIDE_S)
    try:
        assert "out" in got, "the way out waited for the slow game's answer to the part"
        assert part.is_alive() and "part" not in got  # the part's call is still held
        assert part_of(got["out"]) is None and "not run" not in got["out"]
        assert name in calls_run(g) or name == "state"
    finally:
        b.game.go.set()
        part.join(BARRIER_S)
    assert "part" in got


# The names the library knows its two long pages by, and its words for a topic's whole,
# written out here (a test that read them from the code would pass whatever they were)
LONG_PAGE_NAMES = {
    "catalogue": ("catalogue", "the catalogue", "evolutions", "the evolutions"),
    "grammar": ("grammar", "the grammar", "orders", "the order language"),
}
WHOLE_WORDS = ("all", "whole", "the whole", "everything", "the whole chapter")
BUT_NOT = " (but not the catalogue or the grammar at this door: those by section)"


def fresh_bridge(folder) -> M.Bridge:
    """A game of its own with a yes on record, its brief read to the end (a turn holds
    thirty-two reads: a test that makes more takes a game for each lot)."""
    folder.mkdir()
    g = Game(folder)
    yes_on_record(folder / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    first = b.serve("state", {})
    while part_of(first)[0] < part_of(first)[1]:
        first = b.serve("state", {})
    return b


def read_whole(b: M.Bridge, args: dict[str, Any]) -> str:
    got = [b.serve("library", args)]
    while part_of(got[-1]) and part_of(got[-1])[0] < part_of(got[-1])[1]:
        got.append(b.serve("state", {}))
    return put_together(got) if part_of(got[0]) else got[0]


def test_no_result_tells_a_model_to_ask_for_what_this_bridge_refuses(tmp_path):
    """Every result of the library tool at this bridge (the reader's tenth reading): the
    contents, every topic by its listing, read whole and asked for a section it has not,
    the two long pages by every name the library knows them by, and the tool's own words
    as listed. The game's words say that the whole may be asked for with section='all',
    which this bridge refuses for the catalogue and the grammar. No result for either
    page holds those words; wherever any result offers the whole of any topic, it says
    in the same breath which two are not given; and the pages that are served whole
    keep the offer of their own."""
    topics = (*tools.LIBRARY_TOPICS, "primer 1", "primer 20")
    assert set(LONG_PAGE_NAMES) < set(topics)
    lots: dict[str, list[dict[str, Any]]] = {
        "listed": [{}, *({"topic": t} for t in topics)],
        "whole": [{"topic": t, "section": "all"} for t in topics],
        "no such": [{"topic": t, "section": "zzzz"} for t in topics],
        "named": [
            {"topic": name, **more}
            for names in LONG_PAGE_NAMES.values()
            for name in names
            for more in ({}, {"section": "zzzz"}, {"section": "1"})
        ],
    }
    seen = {"offer": 0, "of any": 0, "refused": 0}
    for lot, calls in lots.items():
        b = fresh_bridge(tmp_path / lot)
        for args in calls:
            out = read_whole(b, args)
            assert not out.startswith("Not run"), (lot, args, out[:120])
            long_page = any(args.get("topic") in names for names in LONG_PAGE_NAMES.values())
            if long_page:
                assert "section='all'" not in out, (args, out[:300])
                if args.get("section") != "1":  # (a section of it is the section alone)
                    assert "not given" in out and "at this door" in out, (args, out[:300])
                    seen["refused"] += 1
            # the offer of any topic's whole, wherever it is made, with its exception
            for at in runs_at(out, "section='all' the whole"):
                assert out[at:].startswith(BUT_NOT), (args, out[at - 60 : at + 120])
                seen["of any"] += 1
            seen["offer"] += out.count("section='all'")
    # the test read what it meant to: offers were met (the primer's, served whole as it
    # says), the offer of any topic's whole among them, and both pages every way
    assert seen["offer"] > seen["of any"] >= 3 and seen["refused"] == 6 + 16, seen
    b = fresh_bridge(tmp_path / "words")
    assert " (section='all')." in b.serve("library", {"topic": "primer"})  # served whole
    contents = b.serve("library", {"topic": "catalogue"})
    assert "(not given whole at this door: ask for a section)." in contents
    assert "; the whole is not given at this door;" in contents
    assert b.serve("library", {"topic": "grammar", "section": "zzzz"}).endswith(
        " The whole is not given at this door."
    )

    async def script(c):
        return (await c.list_tools()).tools

    listed = {t.name: t for t in session(b, script)}["library"]
    said, under = listed.description, listed.input_schema["properties"]["section"]["description"]
    assert said.count("section='all'") == 1 and f"section='all' the whole{BUT_NOT};" in said
    assert said.replace(BUT_NOT, "") == TOOLS["library"].description
    assert under.endswith(", or 'all' ('all' not for the catalogue or the grammar at this door)")
    assert len(said.encode()) <= CUT_AT_BYTES


def runs_at(text: str, words: str) -> list[int]:
    """Where each run of `words` in `text` ends."""
    out, at = [], text.find(words)
    while at >= 0:
        out.append(at + len(words))
        at = text.find(words, at + 1)
    return out


@pytest.mark.parametrize("page", ["catalogue", "grammar"])
def test_a_long_page_is_refused_whole_by_every_name_and_every_word_for_the_whole(tmp_path, page):
    """The reader's tenth reading: the door refuses what the library would serve whole
    and nothing else. By each name the library knows the page by, with each word it
    reads as the whole (in any case, with spaces and marks about it), the call is
    answered with the refusal and the contents, in one result."""
    b = fresh_bridge(tmp_path / "game")
    plain = b.serve("library", {"topic": page}).split("\n")[1:]
    asked = [(name, word) for name in LONG_PAGE_NAMES[page] for word in WHOLE_WORDS]
    asked += [(f"  {page.upper()} ", " 'All' "), (f"'the {page}'", '"THE  WHOLE"')]
    for name, word in asked:
        out = b.serve("library", {"topic": name, "section": word})
        assert part_of(out) is None and len(out) <= RESULT_CUT_AT, (name, word)
        refusal, _, contents = out.partition("\n\n")
        assert refusal.startswith(f"The {page} is not given whole at this door: "), (name, word)
        assert contents.split("\n")[1:] == plain, (name, word)


def test_a_search_of_a_long_page_is_left_alone(tmp_path):
    """A call with `find` is a search, whatever its section says, and the library
    answers it with the paragraphs that match: the door refuses nothing of it and
    changes no word of it. And a page that is not one of the two, asked for by a word
    for the whole, is served whole as before."""
    b = fresh_bridge(tmp_path / "game")
    g_words = "the catalogue is not given whole"
    for page, words in (("catalogue", "boxhaul"), ("the order language", "stand by")):
        alone = read_whole(b, {"topic": page, "find": words})
        for section in ("all", "the whole", "zzzz"):
            out = read_whole(b, {"topic": page, "find": words, "section": section})
            assert out.split("\n")[1:] == alone.split("\n")[1:], (page, section)
            assert "not given whole" not in out and g_words not in out.lower()
        assert words in alone.lower() and "not given" not in alone
    # the game's own answer, word for word (but for the book's first line)
    game = tools.library(Game(tmp_path).world, "watcher", "catalogue", find="boxhaul")
    alone = read_whole(b, {"topic": "catalogue", "find": "boxhaul", "section": "all"})
    assert alone.split("\n")[1:] == str(game).split("\n")
    ship = read_whole(b, {"topic": "the ship", "section": "everything"})
    assert ship.startswith("the ship, the whole, opened ") and len(ship) > 10_000


def test_the_two_long_pages_read_whole_are_answered_with_their_contents(tmp_path):
    """The lead's ruling of 23 December 2026: the catalogue and the grammar read whole
    are nine results and five at this bridge, true to the rule and a poor thing to read.
    Asked for with `section: all`, each is refused in words that say how long it would
    have been, and answered with its contents, as if no section had been asked, so that
    the next call can name one. A section of either, and every other page read whole, is
    served as before. And `read_log`'s own words say that a long read comes in parts and
    how to ask for less."""
    g = Game(tmp_path)
    yes_on_record(tmp_path / "consent")
    b = g.bridge(wait=0.3, slice_s=0.1)
    first = b.serve("state", {})
    while part_of(first)[0] < part_of(first)[1]:
        first = b.serve("state", {})
    for page, asked, results in (
        ("catalogue", {"topic": "catalogue", "section": "all"}, 9),
        ("grammar", {"topic": " The  Grammar ", "section": "ALL"}, 5),
    ):
        out = b.serve("library", asked)
        assert part_of(out) is None and len(out) <= RESULT_CUT_AT
        refusal, _, contents = out.partition("\n\n")
        assert refusal.startswith(f"The {page} is not given whole at this door: it is about ")
        assert f"characters, which would be {results} results to read." in refusal
        assert refusal.endswith(
            f"Its contents follow, as if you had asked for the {page} with no section: ask "
            "for the section you want by a word of its heading or its number."
        )
        # the contents are the page's own, as a call with no section gives them (but for
        # the book's number and hour in its first line)
        plain = b.serve("library", {"topic": page})
        assert contents.split("\n")[1:] == plain.split("\n")[1:]
        assert contents.startswith(f"the {page}, opened ")
    # a section of either is served as before, with no refusal
    one = b.serve("library", {"topic": "catalogue", "section": "boxhaul"})
    assert one.startswith("the catalogue, ") and "not given whole" not in one
    # and every other page read whole is served as before
    tools_page = b.serve("library", {"topic": "tools", "section": "all"})
    assert tools_page.startswith("the tools, opened ") and len(tools_page) > 15_000

    async def script(c):
        return (await c.list_tools()).tools

    listed = {t.name: t for t in session(b, script)}
    said = listed["read_log"].description
    assert said.startswith(TOOLS["read_log"].description)
    assert said.endswith(
        " At this door a long read comes in parts (the newest 200 lines of a busy log in "
        "two, a thousand in ten): for less, ask for fewer with count, or begin later with "
        "since_tick."
    )
    assert len(said.encode()) <= CUT_AT_BYTES
