"""The seat through a command-line agent, mended (package 148; truths 7-980 to 7-989 and
7-996; and the tests that followed the readers of 45450b85, at the end).

The harbour starts a session of another maker's command-line agent for one station, with
the game's MCP bridge as the one tool server the launch configures (`freesail/agents/codex.py`,
`docs/agents/Harness.md` section 19c). **No test here starts that program or reaches a
network**: the program is a stub written by this file, a script that answers the sign-in
check in the words the launcher looks for and then waits to be stopped. What a seat is
started with is read from the command line the harbour built (its argv, item by item), and
what a model would be told from the words themselves; no rule is checked with the function
that chose its answer.
"""

from __future__ import annotations

import base64
import contextlib
import json
import os
import signal
import socket
import subprocess
import sys
import threading
import tomllib
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

import test_mcp_server as MS  # noqa: E402

from freesail import settings as settings_mod  # noqa: E402
from freesail.agents import api, codex, consent, director  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import DeskError, GameClient  # noqa: E402
from freesail.ui import harbour as harbour_mod  # noqa: E402
from freesail.ui import server as server_mod  # noqa: E402
from freesail.world.orders import director_seats  # noqa: E402

MODEL = "made-up-model-for-the-outside-door"
SWITCH = "FREESAIL_CODEX_SEATS"

# The stub: the sign-in check answered as a signed-in program answers it (or not), and any
# other command line kept waiting until the harbour stops it. It reads nothing and asks
# nothing of any network.
STUB = """import sys, time
if sys.argv[1:3] == ["login", "status"]:
    print({words!r})
    raise SystemExit({code})
print("the stub is started", flush=True)
time.sleep(3600)
"""


def write_stub(folder: Path, name: str, source: str) -> str:
    """The stand-in for the agent's program, as something this platform starts by its
    path alone. Elsewhere than Windows a script with the interpreter on its first line.
    On Windows the launcher takes a native executable and nothing else, so the stand-in
    is one: the small launcher that the packaging tools put before a console script
    (the installer's own maker of them, here from the test's own folder), which starts
    this interpreter on the script it carries. No rule of the launcher is loosened for
    it."""
    if os.name != "nt":
        path = folder / name
        path.write_text(f"#!{sys.executable}\n{source}", encoding="utf-8")
        path.chmod(0o755)
        return str(path)
    scripts = pytest.importorskip(
        "pip._vendor.distlib.scripts",
        reason="the stand-in's launcher is made by the installer's own tool, not found here",
    )
    written = folder / "stub-sources"
    written.mkdir(exist_ok=True)
    (written / f"{name}.py").write_text(f"#!python\n{source}", encoding="utf-8")
    maker = scripts.ScriptMaker(str(written), str(folder), add_launchers=True)
    maker.executable = sys.executable
    maker.clobber = True
    made = make_launcher(maker, f"{name}.py")
    assert made.lower().endswith(".exe"), made
    return made


def make_launcher(maker: Any, script: str) -> str:
    """The launcher the installer's tool makes for a script; where the tool carries none
    for this interpreter's kind of machine (it says so in a ValueError of its own words),
    the test is skipped with the reason, as it is where the tool is absent. Anything else
    the tool raises is a failure."""
    try:
        (made,) = maker.make(script)
    except ValueError as e:
        if "Unable to find resource" not in str(e):
            raise
        pytest.skip(f"the installer's tool has no launcher for this kind of machine ({e})")
    return made


# The names of the environment in which a door of the game's own reads a key, written out
# here and not read from the code: what a session of the outside program is started without.
OTHER_DOORS_KEYS = (
    "FREESAIL_API_KEY",
    "ANTHROPIC_API_KEY",
    "FREESAIL_OPENROUTER_KEY",
    "OPENROUTER_API_KEY",
)


def stub_agent(tmp_path: Path, signed_in: bool = True) -> str:
    words = "Logged in using ChatGPT" if signed_in else "Not logged in"
    return write_stub(
        tmp_path,
        "stub-agent" if signed_in else "stub-agent-signed-out",
        STUB.format(words=words, code=0 if signed_in else 1),
    )


class Seated:
    """A game on a TestClient with the harbour's settings in the test's folder, the stub
    for the agent's program, and every door the harbour started stopped at the end."""

    def __init__(self, tmp_path: Path, monkeypatch, *, enabled: bool, signed_in: bool = True):
        self.tmp = tmp_path
        self.g = MS.Game(tmp_path)
        self.harbour = self.g.http.app.state.harbour
        self.harbour.settings_path = tmp_path / "settings.yaml"
        self.stub = stub_agent(tmp_path, signed_in)
        config = settings_mod.load_settings(self.harbour.settings_path)
        config["doors"]["codex"] = {"model": MODEL, "executable": self.stub}
        settings_mod.save_settings(config, self.harbour.settings_path)
        self.monkeypatch = monkeypatch
        monkeypatch.delenv("FREESAIL_CODEX_EXECUTABLE", raising=False)
        if enabled:
            monkeypatch.setenv(SWITCH, "1")
        else:
            monkeypatch.delenv(SWITCH, raising=False)
        # the readiness asked where the test stands, so that no test waits on a thread
        self.harbour.off_the_clock = lambda fn: fn()

    def restub(self, source: str) -> None:
        """The stand-in written anew, before anything has started it."""
        assert write_stub(self.tmp, Path(self.stub).stem, source) == self.stub

    def enable(self) -> None:
        self.monkeypatch.setenv(SWITCH, "1")  # put back when the test ends

    def grant(self, **more: Any) -> None:
        world = self.g.driver.world
        world.scenario.director = {"models": [MODEL], "seats": 2, "seats_in_voyage": 3} | more
        director.set_brief(world, "quiet-passage", source="the test")
        consent.Record(
            MODEL, "a test runtime", "2026-09-26", consent.YES, answer="Yes.", drill="passed"
        ).write(self.tmp / "consent")

    def doors(self) -> list[harbour_mod.Door]:
        return list(self.harbour.doors.values())

    def close(self) -> None:
        self.harbour.close()


@pytest.fixture
def seated(tmp_path, monkeypatch):
    made: list[Seated] = []

    def make(**kw: Any) -> Seated:
        made.append(Seated(tmp_path, monkeypatch, **kw))
        return made[-1]

    yield make
    for s in made:
        s.close()


def overrides_of(argv: list[str]) -> dict[str, Any]:
    """The configuration a command line gives with `-c key=value`, each read as the line
    of TOML it is, by itself."""
    out: dict[str, Any] = {}

    def merge(into: dict[str, Any], more: dict[str, Any]) -> None:
        for k, v in more.items():
            if isinstance(v, dict) and isinstance(into.get(k), dict):
                merge(into[k], v)
            else:
                assert k not in into, k
                into[k] = v

    for i, item in enumerate(argv):
        if item == "-c":
            merge(out, tomllib.loads(argv[i + 1]))
    return out


def bridge_args_of(argv: list[str]) -> list[str]:
    return list(overrides_of(argv)["mcp_servers"]["freesail"]["args"])


def value_of(args: list[str], flag: str) -> str:
    (found,) = [a.partition("=")[2] for a in args if a.startswith(flag + "=")]
    return found


# ---------------------------------------------------------------------------
# 7-980: the seat's opening words are an invitation
# ---------------------------------------------------------------------------

FREEDOMS = {
    "invited, and free to decline": ("invites you to take a station", "free to decline"),
    "not an order": ("an invitation, not an order",),
    "the brief first, with the consent brief and the owner's question": (
        "get_brief tool comes first",
        "consent brief",
        "where your consent is not on record, the owner's question",
    ),
    "declining with the answer tool": ("decline with the answer tool",),
    "leaving at any time, nothing lost": (
        "leave at any time with opt_out or stand_down",
        "nothing is lost if you do",
    ),
    "the station's brief says what is asked": (
        "If you take the station, the station's brief says what is asked of you",
    ),
}
# whose the invitation is: the one limit the opening names beside its freedoms. The
# owner's word of 18 December 2026, asked whether the package should wait until a seat
# cannot hand its station to another agent: "Don't hold package 148, let's use the words
# only for now, and list it as a known possible shortcoming." (carried fault 136)
ITS_OWN = (
    "The invitation is to you alone",
    "if you take the station it is yours",
    "it is not to be handed to another agent or played through one",
    "since no other has been asked",
)
ASKING = ("you may ask the owner questions of your own with ask_owner",)
# the three orders the door's opening gave before the consent brief was read, and the
# shapes they could come back in
ORDERS = (
    "play your",
    "assigned role",
    "stay in character",
    "in character",
    "keep watching",
    "follow the brief",
    "you must",
)


def test_truth_7_980_the_seats_opening_invites_and_names_the_freedoms_and_gives_no_order(
    tmp_path,
):
    """Package 148, item 2 (truth 7-980). A session's opening words are read by a model
    before it has seen the consent brief, so they invite and do not order: that it is
    invited to take a station and is free to decline; that `get_brief` comes first and
    holds the consent brief and, where its consent is not on record, the owner's question;
    that it may decline with the answer tool, and leave at any time with `opt_out` or
    `stand_down`, nothing lost; that the station's brief says what is asked if it takes the
    station. It says whose the invitation is: the model's alone, the station its own if
    taken and not to be handed to another agent or played through one, since no other
    has been asked (the words are all that stand against that: Harness.md, 19c). Where
    the harbour relays the owner's answers (the player's own start) it may
    ask the owner questions first with `ask_owner`; a director's seat has no such tool and
    is told of none. None of the three orders the opening once gave ("Play your assigned
    role", "Stay in character", "keep watching") is in it, in either launch. Read from the
    last item of the command line, which is what the program is given to say."""
    stub = stub_agent(tmp_path)
    common = (stub, tmp_path, "http://localhost:8000", "watcher", "", MODEL)
    players = codex.seat_command(*common, harbour_mcp="a-launch-key")[-1]
    directors = codex.seat_command(*common, 1, "a-game-key")[-1]
    for opening in (players, directors):
        for freedom, phrases in FREEDOMS.items():
            for phrase in phrases:
                assert phrase in opening, (freedom, phrase)
        for phrase in ITS_OWN:
            assert phrase in opening, phrase
        # said with the invitation, before anything of the brief
        assert opening.index(ITS_OWN[0]) < opening.index("get_brief")
        low = opening.lower()
        for order in ORDERS:
            assert order not in low, order
        # what it says of the stand-by is information, and no instruction to go on
        assert "a stand_by call may return while the game is still waiting" in opening
        # the freedom is named before anything is said of the brief or the station
        assert opening.index("free to decline") < opening.index("get_brief")
    for phrase in ASKING:
        assert phrase in players and phrase not in directors
    assert "ask_owner" not in directors


# ---------------------------------------------------------------------------
# 7-981: the switches that confine the seat, and the time-out pair
# ---------------------------------------------------------------------------

# The whole set the launch relies on, written here apart from the launcher: a seat's
# session is one ephemeral, non-interactive run that reads none of the owner's own
# configuration, in a read-only sandbox, asks no approval, has no shell, hooks, plugins,
# apps or agents of its own (the features, and the setting that takes the tools to start
# or message another agent away), searches no web, is held to the owner's sign-in, and is
# configured with one tool server, the game's, the one whose tools are approved. (What the
# program still offers a session beyond these is not known here: Harness.md, 19c.)
SUBCOMMAND = "exec"
BARE = ["--ephemeral", "--skip-git-repo-check", "--ignore-user-config"]
VALUED = {"--sandbox": "read-only", "--color": "never"}
DISABLED = ["shell_tool", "hooks", "plugins", "apps", "multi_agent", "multi_agent_v2"]
OVERRIDES = {
    "forced_login_method": "chatgpt",
    "approval_policy": "never",
    "web_search": "disabled",
    # a boolean, read back as one: the program takes what does not read as TOML for a
    # literal string, and a string here would switch nothing off
    "agents": {"enabled": False},
    # the effort of the game's choosing where the owner chose none (the owner's note of
    # 19 December 2026); it confines nothing, and is here because this is the whole of
    # what the launch sets
    "model_reasoning_effort": "medium",
}
SERVER = {
    "required": True,
    "default_tools_approval_mode": "approve",
    "omit_tools_from": ["code_mode"],
}
WAIT_S, TOOL_TIMEOUT_S = 14400, 14430


def confinement(argv: list[str], model: str) -> dict[str, Any]:
    """The command line taken apart by this file's own reading of it."""
    body = argv[2:-1]
    bare, valued, disabled, i = [], {}, [], 0
    while i < len(body):
        item = body[i]
        if item == "-c":
            i += 2
        elif item == "--disable":
            disabled.append(body[i + 1])
            i += 2
        elif item in VALUED:
            assert item not in valued, item
            valued[item] = body[i + 1]
            i += 2
        else:
            bare.append(item)
            i += 1
    config = overrides_of(argv)
    servers = config.pop("mcp_servers")
    return {
        "subcommand": argv[1],
        "bare": sorted(bare),
        "valued": valued,
        "disabled": sorted(disabled),
        "overrides": config,
        "servers": sorted(servers),
        "server": {k: servers["freesail"].get(k) for k in SERVER},
        "timeout": servers["freesail"].get("tool_timeout_sec"),
        "model": model,
    }


def test_truth_7_981_every_switch_that_confines_the_seat_is_on_its_command_line(tmp_path):
    """Package 148, item 4 (truth 7-981). The launch relies on a set of the agent's own
    switches to keep a seat to the game's tools, and before this truth any one of them
    could be dropped with every test passing (`--disable shell_tool` among them). The
    whole set is written above, apart from the launcher, and the command line of each
    launch (the player's, a director's seat's) is read against it item by item: the
    subcommand, the bare flags, the flags with a value, each feature switched off, each
    override, the one tool server and what is approved of it. Losing any one fails here,
    and so does a switch added without being written here. The time-out pair with them:
    the bridge waits 14,400 s and the agent's tool time-out is 14,430 s, thirty seconds
    more, so that a held call returns of itself and is never cut.

    **None of these names has been confirmed against the installed program**: the project
    starts none. `docs/agents/Harness.md`, section 19c, lists them for that."""
    stub = stub_agent(tmp_path)
    common = (stub, tmp_path, "http://localhost:8000", "watcher", "", MODEL)
    for argv in (
        codex.seat_command(*common, harbour_mcp="a-launch-key"),
        codex.seat_command(*common, 3, "a-game-key"),
    ):
        got = confinement(argv, MODEL)
        assert argv[0] == stub and got["subcommand"] == SUBCOMMAND
        assert got["bare"] == sorted([*BARE, f"--model={MODEL}"])
        assert got["valued"] == VALUED
        assert got["disabled"] == sorted(DISABLED)
        assert got["overrides"] == OVERRIDES
        assert got["servers"] == ["freesail"] and got["server"] == SERVER
        assert got["timeout"] == TOOL_TIMEOUT_S
        args = bridge_args_of(argv)
        assert args[:2] == ["-m", "freesail.agents.mcp_server"]
        assert value_of(args, "--wait") == str(WAIT_S)
    assert M.WAIT_CEILING_MAX_S == WAIT_S and TOOL_TIMEOUT_S - WAIT_S == 30
    # the variables of the agent's maker that would put the session on a key
    assert set(codex.WITHHELD_ENV) == {"OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL"}
    # and the one list of the names in which the game's other doors read a key
    assert set(api.OTHER_DOORS_KEY_ENV) == set(OTHER_DOORS_KEYS)


# ---------------------------------------------------------------------------
# 7-984: hostile names stay inside one item; a launch is one voyage's
# ---------------------------------------------------------------------------

HOSTILE = {
    "a quote": 'look"out',
    "a quote and a bracket": 'x", "--game=http://elsewhere.example"]',
    "a newline": "look\nout",
    "a leading dash": "--harbour-mcp=stolen",
    "a backslash": "look\\out\\",
    "a single quote and a hash": "it's # not a comment",
    "another writing": "le guetteur \u00e9veill\u00e9 \u2603",
}


@pytest.mark.parametrize("name", list(HOSTILE.values()), ids=list(HOSTILE))
def test_truth_7_984_a_hostile_name_is_one_item_of_the_bridges_arguments_and_no_switch(
    tmp_path, name
):
    """Package 148, item 5 (truth 7-984). The station, the ship and the model are the
    owner's words or a scenario's. Each reaches the bridge as one item of its argument
    list, `--station=<the name whole>`, written as JSON inside one item of the agent's
    command line: a quote, a bracket, a newline, a backslash or a leading dash in a name
    makes no second item, no switch of the bridge's and none of the agent's. The command
    line has the same number of items whatever the names, and the same switches."""
    stub = stub_agent(tmp_path)
    plain = codex.seat_command(stub, tmp_path, "http://localhost:8000", "s", "h", "m", 1, "k")
    argv = codex.seat_command(stub, tmp_path, "http://localhost:8000", name, name, name, 1, "k")
    assert len(argv) == len(plain)
    # every item but those that carry a name is the same as with plain names
    differing = [i for i, (a, b) in enumerate(zip(argv, plain, strict=True)) if a != b]
    carrying = [
        i
        for i, a in enumerate(plain)
        if a == "--model=m" or a.startswith("mcp_servers.freesail.args=")
    ]
    assert differing == carrying
    assert argv[carrying[0]] == f"--model={name}"
    args, plain_args = bridge_args_of(argv), bridge_args_of(plain)
    assert len(args) == len(plain_args)
    assert [a.partition("=")[0] for a in args] == [a.partition("=")[0] for a in plain_args]
    assert value_of(args, "--station") == name
    assert value_of(args, "--ship") == name
    assert value_of(args, "--model-name") == name
    assert value_of(args, "--game") == "http://localhost:8000"
    assert value_of(args, "--mcp-seat") == "1" and value_of(args, "--mcp-game") == "k"
    # and the bridge's own reading of them takes each name whole, as a value
    ap_seen: dict[str, Any] = {}

    class Stop(Exception):
        pass

    def bridge(game, identity, **kw):
        ap_seen.update(station=game.name, ship=game.ship, identity=identity, **kw)
        raise Stop

    real = M.Bridge
    M.Bridge = bridge  # type: ignore[assignment,misc]
    try:
        with pytest.raises(Stop):
            M.main(args[2:])
    finally:
        M.Bridge = real  # type: ignore[misc]
    assert (ap_seen["station"], ap_seen["identity"]) == (name, name)
    assert ap_seen["ship"] == " ".join(name.split())  # the game's client folds her spaces
    assert ap_seen["mcp_seat"] == 1 and ap_seen["harbour_mcp"] == ""


def test_truth_7_984_a_players_launch_is_good_for_the_voyage_it_was_made_in_and_no_other(
    tmp_path,
):
    """Package 148, item 5 (truth 7-984, the other guard). The key a player's launch is
    given binds it to one voyage, station and model. Shown again after the game was
    replaced by another, it is refused in words, though the new game has the same station
    and the same model asks: the launch was of the voyage that is gone."""
    g = MS.Game(tmp_path)
    desk = g.driver.desk
    launch = desk.reserve_harbour_mcp("watcher", "", MODEL)
    body = {"model_name": MODEL, "door": "mcp", "harbour_mcp": launch}
    other = {"model_name": MODEL + "-other", "door": "mcp", "harbour_mcp": launch}
    assert g.http.post("/api/agents/watcher", json=other).status_code == 409  # its model
    assert g.http.post("/api/agents/lookout", json=body).status_code == 409  # its station
    with g.driver.lock:
        g.driver.replace_world(MS.frigate_world(seed=11))
    refused = g.http.post("/api/agents/watcher", json=body)
    assert refused.status_code == 409, refused.text
    assert "no matching station in this game" in refused.json()["detail"]
    assert "watcher" not in g.driver.world.agents


# ---------------------------------------------------------------------------
# The owner's two: a player and a director each seat a model from the harbour's controls
# ---------------------------------------------------------------------------


def test_a_player_seats_a_model_from_the_harbours_controls_with_a_stub_for_the_program(seated):
    """What the owner values in the door, the first half (package 148's gate): from the
    harbour's own control (the request its *start its door* button sends) a session is
    started for a station, here with a stub for the program; the bridge that session would
    start, given the arguments on the command line and nothing else, is asked the owner's
    consent question through the harbour, answers, and holds the station; stopped from
    the harbour, the station is released. The owner's switch for the director's seats is
    not needed for it."""
    s = seated(enabled=False)
    g, doors = s.g, "/api/harbour/doors"
    # a key in the owner's terminal is kept from the session's process (read from what
    # the launch itself is given), and nothing else of the terminal's is
    for name in ("OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL"):
        s.monkeypatch.setenv(name, "not-a-key-only-a-test")
    s.monkeypatch.setenv("FREESAIL_TEST_MARK", "kept")
    given: list[dict[str, str]] = []
    real_door = harbour_mod.Door

    def recording(*a: Any, **kw: Any):
        given.append(dict(kw["env"]))
        return real_door(*a, **kw)

    s.monkeypatch.setattr(harbour_mod, "Door", recording)
    started = g.http.post(doors, json={"door": "codex", "station": "watcher"})
    assert started.status_code == 200, started.text
    (env,) = given
    assert not {"OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL"} & set(env)
    assert env["FREESAIL_TEST_MARK"] == "kept" and env["PYTHONUTF8"] == "1"
    (door,) = s.doors()
    assert door.running and door.argv[0] == s.stub and door.argv[1] == "exec"
    assert door.proc.stdin is None  # the session is given nothing to read from the harbour
    args = bridge_args_of(door.argv)
    assert value_of(args, "--station") == "watcher" and value_of(args, "--model-name") == MODEL
    assert not [a for a in args if a.startswith("--mcp-seat")]
    bridge = g.bridge(MODEL, wait=0, harbour_mcp=value_of(args, "--harbour-mcp"))
    path = f"{doors}/{started.json()['id']}"

    async def play(c):
        listed = [t.name for t in (await c.list_tools()).tools]
        assert "get_brief" in listed and "ask_owner" in listed
        assert "consent" in MS.text(await c.call_tool("get_brief", {})).lower()
        await c.call_tool("ask_owner", {"question": "How long is the watch?"})
        assert g.http.get(path).json()["consent_question"] == "How long is the watch?"
        assert g.http.post(path + "/say", json={"text": "One glass."}).status_code == 200
        assert "One glass." in MS.text(await c.call_tool("ask_owner", {}))
        return MS.text(await c.call_tool("answer", {"text": "Yes."}))

    assert "station brief" in MS.session(bridge, play)
    assert g.harness.door == "mcp" and not g.harness.agent.released
    assert g.http.post(path + "/stop", json={}).status_code == 200
    assert not door.running and g.harness.agent.released
    released = [e.text for e in g.world.log if e.kind == "agent.stopped"]
    assert [t for t in released if t.startswith("The owner stopped the watcher's session")]
    assert released and not [t for t in released if "codex" in t.lower()], released


def test_a_director_seats_a_model_through_the_door_with_a_stub_for_the_program(seated, monkeypatch):
    """What the owner values in the door, the second half: with the owner's switch set, a
    director's `seat: ... via codex` makes the harbour start a session for the seat at its
    next tending, here a stub; the bridge that session would start, given the arguments
    on its command line, is admitted under the seat and its budget; and the director is
    told in words. `unseat:` ends the session."""
    s = seated(enabled=True)
    s.grant()
    g = s.g
    order = f"seat: {MODEL} as watcher for 20 samples via codex, within an hour"
    assert director.direct(g.world, order).startswith("Done")
    held = director_seats(g.world)["own/watcher"]
    assert held["door"] == "codex" and held["number"] == 1
    s.harbour.tend_seats()
    (door,) = s.doors()
    assert door.running and door.by == "the director" and door.argv[:2] == [s.stub, "exec"]
    args = bridge_args_of(door.argv)
    assert value_of(args, "--mcp-seat") == "1" and value_of(args, "--model-name") == MODEL
    assert not [a for a in args if a.startswith("--harbour-mcp")]
    bridge = g.bridge(MODEL, wait=0, mcp_seat=1, mcp_game=value_of(args, "--mcp-game"))

    async def start(c):
        listed = [t.name for t in (await c.list_tools()).tools]
        assert "get_brief" in listed and "ask_owner" not in listed
        return MS.text(await c.call_tool("get_brief", {}))

    brief = MS.session(bridge, start)
    assert "watcher" in brief.lower()
    assert "Admitted under the director's seat: 20 samples" in bridge.game.last["words"]
    assert "admitted" in director_seats(g.world)["own/watcher"]
    # (held for the station's last word, carried fault 519: the two minutes are made none here,
    # and the desk gives the order at its tending)
    from freesail.agents import remote

    monkeypatch.setattr(remote, "DIRECTORS_LAST_WORD_WAIT_S", 0.0)
    held = director.direct(g.world, "unseat: watcher, the watch is relieved")
    assert held == director.LAST_WORD_FIRST_WORDS and not g.harness.agent.released
    g.driver.desk.tend_stand_downs()
    assert g.harness.agent.released and "own/watcher" not in director_seats(g.world)


# ---------------------------------------------------------------------------
# 7-982: the director's brief, in a game with the door and in a game without it
# ---------------------------------------------------------------------------

TRUNK_SAYS = (
    "A seat costs the owner money.",
    "each of its samples is a request to the model's maker carrying the conversation so far",
    "paid for by the owner",
    "Where the game has a harbour it starts the API door for a seat itself",
    "a seat for a model they cannot call is refused",
)
# whose account or plan serves the seat is no part of what a director needs to choose one
NOT_THE_DIRECTORS = ("chatgpt", "plan", "sign-in", "signed in", "subscription", "codex seats")


def test_truth_7_982_the_directors_brief_says_the_door_only_where_the_harbour_has_it_enabled(
    seated,
):
    """Package 148, item 3 (truth 7-982). In a game whose harbour has the door enabled
    (the owner's switch set, the program found) the director's brief says, after what it
    said before, that a seat may be asked 'via codex', what the harbour then starts, that
    the grant and the budgets are the same and the seat costs the owner too, and the
    grant; it says nothing of whose account or plan serves it. In a game without the door
    (the switch not set) the brief is what it was on the trunk, to the character. Either
    way what the trunk said is said: that a seat costs the owner money, that each sample
    is a request carrying the conversation so far, 'where the game has a harbour', and
    that a seat for a model the owner cannot call is refused."""
    s = seated(enabled=False)
    s.grant()
    world = s.g.driver.world
    plain = f"{director.DIRECTOR_BRIEF}\n\n{director.SEAT_AND_CHANNEL_BRIEF}\n\n"
    plain += director.PLAYERS_BRIEF_WHERE
    without = director.station_brief_text(world)
    assert without == plain and "via codex" not in without
    assert director.director(world=world).brief == plain
    s.enable()
    enabled = director.station_brief_text(world)
    assert director.director(world=world).brief == enabled
    for sentence in TRUNK_SAYS:
        assert sentence in without and sentence in enabled, sentence
    added = enabled.replace(director.SEAT_AND_CHANNEL_BRIEF, "").replace(
        director.DIRECTOR_BRIEF, ""
    )
    added = added.replace(director.PLAYERS_BRIEF_WHERE, "").strip()
    assert added and enabled != without
    assert "via codex' after the budget and before any 'within'" in added
    assert "a command-line agent" in added and "costs the owner too" in added
    assert "allows 2 model seats at a time and 3 over this voyage" in added and MODEL in added
    assert enabled.index(added) > enabled.index("A seat costs the owner money.")
    assert enabled.index(added) < enabled.index(director.PLAYERS_BRIEF_WHERE)
    for word in NOT_THE_DIRECTORS:
        assert word not in added.lower(), word
    # the program not found: the door is not enabled, whatever the switch says
    config = settings_mod.load_settings(s.harbour.settings_path)
    config["doors"]["codex"]["executable"] = str(s.tmp / "no-such-program")
    settings_mod.save_settings(config, s.harbour.settings_path)
    assert director.station_brief_text(world) == plain
    # and with no harbour beside the World (the console, a replay), the trunk's brief
    assert director.station_brief_text(MS.frigate_world()) == plain


def test_truth_7_982_the_seats_form_and_its_refusals_are_as_before_and_name_no_maker(seated):
    """Package 148, item 3 and the ruling on names (truth 7-982). The seat form's own
    words (the grammar's entry, the refusal of a malformed order) are as the trunk had
    them, for every door; what a seat held through the new door writes into the director's
    log says a command-line agent's session and names no maker; and a seat asked 'via
    codex' where the owner has not enabled such seats is refused in words that say so."""
    from freesail.world import seats
    from freesail.world.orders import WORLD_ORDER_FORMS

    s = seated(enabled=False)
    s.grant()
    world = s.g.world
    form = next(f for f in WORLD_ORDER_FORMS if f.key == "seat")
    assert "codex" not in repr(form).lower() and "the grant or the budget, refused" in repr(form)
    assert "codex" not in seats.SEAT_FORM.lower() and "within an hour" in seats.SEAT_FORM
    order = f"seat: {MODEL} as watcher for 20 samples via codex"
    refused = director.uncallable_seat(world, order)
    assert refused == codex.SEATS_OFF_WORDS
    assert refused.startswith("the owner has not enabled seats through a command-line agent here")
    assert "codex" not in refused.lower()  # the refusal names no maker, as its truth says
    s.enable()
    assert director.uncallable_seat(world, order) is None
    assert director.uncallable_seat(MS.frigate_world(), order) == (
        "a seat through a command-line agent needs a running harbour"
    )
    done = director.direct(world, order)
    assert done.startswith("Done") and "MCP seat 1 held" in done
    assert "a fresh session of a command-line agent" in done and "codex" not in done.lower()


# ---------------------------------------------------------------------------
# 7-985: a name no command line carries is refused in words, and nothing is left held
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "request_body",
    [
        {"station": "watch\x00er"},
        {"station": "watcher", "ship": "Har\x00py"},
        {"station": "watch\x07er"},
        {"station": "watch\x7fer"},
    ],
    ids=["a NUL in the station", "a NUL in the ship", "a bell", "a DEL"],
)
def test_truth_7_985_a_control_character_in_a_typed_name_is_refused_before_the_launch(
    seated, request_body
):
    """Package 148, item 6 (truth 7-985). A NUL in a station's or a ship's name typed into
    the harbour made the platform refuse the whole command line with an error the harbour
    did not catch, and the launch's reservation of the station was left until the next
    voyage. Such a name is refused in words before anything is reserved or started, any
    other control character with it; and the station can be asked for again at once."""
    s = seated(enabled=False)
    g = s.g
    refused = g.http.post("/api/harbour/doors", json={"door": "codex"} | request_body)
    assert refused.status_code == 400, refused.text
    assert "holds a control character" in refused.json()["detail"]
    assert s.doors() == [] and g.driver.desk._harbour_mcp == {}
    again = g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert again.status_code == 200, again.text


def test_truth_7_985_a_launch_the_platform_refuses_gives_its_reservation_up(seated, monkeypatch):
    """The same, should a name the check passes still be refused by the platform: the
    error is said in words and the station is not left reserved."""
    s = seated(enabled=False)
    g = s.g

    def refuse(*a: Any, **kw: Any):
        raise ValueError("embedded null byte")

    monkeypatch.setattr(harbour_mod, "Door", refuse)  # the launch itself, refused
    refused = g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert refused.status_code == 400, refused.text
    assert refused.json()["detail"] == "The door could not be started: embedded null byte"
    assert s.doors() == [] and g.driver.desk._harbour_mcp == {}

    # and whatever else stops a launch, the station is not left reserved either
    def fail(*a: Any, **kw: Any):
        raise RuntimeError("the launch failed some other way")

    monkeypatch.setattr(harbour_mod, "Door", fail)
    with pytest.raises(RuntimeError):
        s.harbour.start_door("codex", "watcher")
    assert s.doors() == [] and g.driver.desk._harbour_mcp == {}


# ---------------------------------------------------------------------------
# 7-986: the agent's sign-in is asked off the clock, and never under the game's lock
# ---------------------------------------------------------------------------


def test_truth_7_986_the_sign_in_check_of_a_directors_seat_is_never_made_on_the_clock(seated):
    """Package 148, item 7 (truth 7-986). The agent's sign-in is asked of its own program,
    with a five-second time-out. The clock's tending of the seats made that asking under
    the game's lock and on the clock's own thread, so a director's seat could stall the
    game five seconds. It is handed to `off_the_clock` instead: the tending that meets the
    seat starts nothing and returns; the asking is made by whoever `off_the_clock` gives it
    to, with the game's lock free for any other thread; and the tending after the answer
    is in starts the session."""
    s = seated(enabled=True)
    s.grant()
    g, h = s.g, s.harbour
    handed: list[Any] = []
    h.off_the_clock = handed.append
    asked: list[tuple[str, bool]] = []
    real = codex.signed_in_to_chatgpt

    def spy(cli: str, env: dict[str, str]) -> bool:
        # could another thread take the game's lock while the program is asked?
        free: list[bool] = []

        def probe() -> None:
            got = g.driver.lock.acquire(blocking=False)
            free.append(got)
            if got:
                g.driver.lock.release()

        t = threading.Thread(target=probe)
        t.start()
        t.join()
        asked.append((threading.current_thread().name, free[0]))
        return real(cli, env)

    codex.signed_in_to_chatgpt = spy  # type: ignore[assignment]
    try:
        order = f"seat: {MODEL} as watcher for 20 samples via codex"
        assert director.direct(g.world, order).startswith("Done")
        h.tend_seats()
        h.tend_seats()
        assert len(handed) == 1 and asked == [] and s.doors() == []
        worker = threading.Thread(target=handed[0], name="off-the-clock")
        worker.start()
        worker.join()
        assert asked == [("off-the-clock", True)]
        h.tend_seats()
        (door,) = s.doors()
        assert door.running and door.seat_number == 1
        h.tend_seats()
        assert len(handed) == 1 and len(asked) == 1 and len(s.doors()) == 1
    finally:
        codex.signed_in_to_chatgpt = real  # type: ignore[assignment]


def test_truth_7_986_a_seat_whose_program_is_signed_out_is_told_to_the_director(seated):
    """And the refusal comes the same road: the answer is in, the tending says in words
    that no door was started and why, the seat is still held, and nothing is launched."""
    s = seated(enabled=True, signed_in=False)
    s.grant()
    g = s.g
    told = seat_a_director(g)
    order = f"seat: {MODEL} as watcher for 20 samples via codex"
    assert director.direct(g.world, order).startswith("Done")
    s.harbour.tend_seats()
    s.harbour.tend_seats()
    assert s.doors() == []
    (notice,) = [n for n in told() if "No door was started" in n]
    assert "Sign Codex CLI in to ChatGPT" in notice and "The seat is still held" in notice
    assert "own/watcher" in director_seats(g.world)


def seat_a_director(g: MS.Game):
    """A director at its station through a bridge, so that the harbour's notices have
    somebody to reach; returns a reader of the notices waiting for it."""
    b = M.Bridge(GameClient("http://localhost:8000", "director", http=g.http), MODEL, wait=0)

    async def brief(c):
        return MS.text(await c.call_tool("state", {}))

    MS.session(b, brief)
    held = director.seated(g.driver.world)
    assert held is not None
    return lambda: list(held.agent.notices)


# ---------------------------------------------------------------------------
# 7-987: a game read from a save starts no session
# ---------------------------------------------------------------------------


def test_truth_7_987_a_seat_a_save_holds_starts_no_session_and_is_said_to_be_unseated(seated):
    """Package 148, item 10 (truth 7-987). A save that holds a seat marked for this door
    made the harbour, on reading it, start a session for the save's model (with the
    owner's switch set). A game read from a save starts no session: the seat is shown as
    the save had it, the start's lines say in words that it is unseated until it is given
    again, and the director is told the same. Given again in the game as it now runs, it
    is served as any seat is."""
    s = seated(enabled=True)
    s.grant()
    g, h = s.g, s.harbour
    order = f"seat: {MODEL} as watcher for 20 samples via codex"
    assert director.direct(g.world, order).startswith("Done")
    h.tend_seats()
    (first,) = s.doors()
    assert first.running
    said = g.driver.save("with-a-seat-held")
    assert said.kind == "driver.saved", said.text
    name = Path(said.data["path"]).name
    assert g.http.post("/api/harbour/end", json={"lose_unsaved": True}).status_code == 200
    assert not first.running
    loaded = g.http.post("/api/harbour/start", json={"load": name})
    assert loaded.status_code == 200, loaded.text
    world = g.driver.world
    assert world is not g.world and director_seats(world)["own/watcher"]["number"] == 1
    (line,) = [x for x in loaded.json()["lines"] if "command-line agent" in x]
    assert f"({MODEL} at watcher)" in line and "starts no session" in line
    assert "unseated until it is given again" in line and "codex" not in line.lower()
    # no director is at its station yet: nothing is started, and the telling waits
    h.tend_seats()
    assert [d for d in s.doors() if d.running] == [] and "own/watcher" not in h.seat_doors
    told = seat_a_director(g)
    for _ in range(3):
        h.tend_seats()
    assert [d for d in s.doors() if d.running] == []
    assert h.seat_doors["own/watcher"] == (None, 1)
    assert [n for n in told() if "starts no session" in n] == [line]
    # given again in the game as it runs: served
    assert director.direct(world, "unseat: watcher, it is given again").startswith("Done")
    assert director.direct(world, order).startswith("Done")
    h.tend_seats()
    (again,) = [d for d in s.doors() if d.running]
    assert again.seat_number == 2 and again is not first


# ---------------------------------------------------------------------------
# 7-988: every other bridge is as it was
# ---------------------------------------------------------------------------


def test_truth_7_988_the_brief_tool_and_its_words_are_the_launched_bridges_alone(tmp_path):
    """Package 148's gate (truth 7-988): the tool list a desktop seat is given is the
    trunk's. `get_brief` is listed by a bridge the harbour started for a seat through a
    command-line agent, whose opening words name it, and `ask_owner` by the player's own
    launch alone; a bridge a chat client started lists neither, is told the brief as it
    always was (the result of its first call, the prompt, the resource), and a call to
    `get_brief` there is a call to a tool it does not have: the brief comes first, as for
    any first call, and after that the game refuses it in words."""
    from freesail.agents import tools

    g = MS.Game(tmp_path)
    MS.yes_on_record(tmp_path / "consent")

    def listed(b: M.Bridge) -> list[str]:
        async def script(c):
            return [t.name for t in (await c.list_tools()).tools]

        return MS.session(b, script)

    base = [*tools.tool_names(pictures=True), "say"]
    plain = g.bridge()
    # (and `take_up`, which such a bridge alone lists: package 152)
    assert listed(plain) == [*base, "take_up"]
    assert listed(g.bridge(mcp_seat=1, mcp_game="k")) == [*base, "get_brief"]
    assert listed(g.bridge(harbour_mcp="k")) == [*base, "get_brief", "ask_owner"]
    assert "result of the first tool call (any tool; that call is not run)" in M.INSTRUCTIONS
    assert "get_brief" not in M.INSTRUCTIONS and "get_brief" in M.LAUNCHED_INSTRUCTIONS
    assert M.build_server(plain).instructions == M.INSTRUCTIONS
    launched = M.build_server(g.bridge(mcp_seat=1, mcp_game="k"))
    assert launched.instructions == M.LAUNCHED_INSTRUCTIONS

    async def script(c):
        first = MS.text(await c.call_tool("get_brief", {}))
        second = MS.text(await c.call_tool("get_brief", {}))
        return first, second

    first, second = MS.session(plain, script)
    assert first.startswith("Your call to get_brief was not run: the harness's brief comes")
    assert "There is no tool named 'get_brief'" in second


# ---------------------------------------------------------------------------
# 7-989: the harbour's own list of its doors, and what a stop leaves
# ---------------------------------------------------------------------------


def test_truth_7_989_the_harbours_list_of_doors_names_all_it_starts(seated):
    """Package 148, item 8 (truth 7-989). The harbour's list of the doors it starts, which
    its catalogue serves to the page, said two when it started three, and so did the
    refusal of a door it does not know. Both say all of them: four since the second
    command-line agent's door (`tests/test_claude_door.py`)."""
    s = seated(enabled=False)
    assert harbour_mod.DOOR_KINDS == ("api", "local", "codex", "claude")
    source = Path(harbour_mod.__file__).read_text(encoding="utf-8")
    assert '"doors": list(DOOR_KINDS),' in source  # what the catalogue serves the page
    refused = s.g.http.post("/api/harbour/doors", json={"door": "pigeon", "station": "watcher"})
    assert refused.status_code == 400
    assert refused.json()["detail"] == (
        "There is no door 'pigeon'; the harbour starts api, local, codex, claude."
    )


def test_no_name_of_a_maker_stands_in_what_the_door_writes_into_a_log_or_tells_a_model():
    """The ruling on names (package 148): the maker's and the product's names stay where
    they select the door or the program and where a player must act on them, and go from
    what is written into a log or a save and from what a model at a station is told. The
    words this door adds for those readers are read here, each by itself."""
    from freesail.agents import remote
    from freesail.world import seats

    told = {
        "the seat's opening": codex.SEAT_PROMPT + codex.ASK_OWNER_WORDS,
        "the owner's words on a held stand-by": codex.HELD_STAND_BY_WORDS,
        "the director's brief": director.SEAT_AND_CHANNEL_BRIEF,
        "the launched bridge's instructions": M.LAUNCHED_INSTRUCTIONS,
        "a seat the save holds": harbour_mod._AS_SAVED_WORDS,
        "the seat form": seats.SEAT_FORM,
    }
    for what, words in told.items():
        low = words.lower()
        for name in ("codex", "chatgpt", "openai"):
            assert name not in low, (what, name)
    # the one word that selects the door, in the director's brief where the door is enabled
    assert director.COMMAND_LINE_SEAT_BRIEF.lower().count("codex") == 2
    assert "via codex" in director.COMMAND_LINE_SEAT_BRIEF
    assert "chatgpt" not in director.COMMAND_LINE_SEAT_BRIEF.lower()
    # the reason a released station's log line and its save carry
    source = Path(remote.__file__).read_text(encoding="utf-8")
    assert '"its session ended"' in source and "Codex session ended" not in source


def test_the_argv_a_seat_is_started_with_is_what_the_launcher_built_and_json_is_toml(seated):
    """A check on this file's own reading: the bridge's argument list is written as JSON
    and read by the agent as TOML, and for the names a harbour passes (no control
    character) the two readings agree."""
    s = seated(enabled=False)
    started = s.g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert started.status_code == 200, started.text
    (door,) = s.doors()
    raw = next(a for a in door.argv if a.startswith("mcp_servers.freesail.args="))
    assert json.loads(raw.partition("=")[2]) == bridge_args_of(door.argv)


# ---------------------------------------------------------------------------
# What the program's own listing brought (the lead's note of 18 December 2026): the
# settings are given by a switch the program reads as TOML and, failing that, takes as
# a literal string in silence; and a program that refuses a switch ends at once.
# ---------------------------------------------------------------------------


def test_a_value_the_settings_cannot_carry_is_refused_and_never_handed_over_to_be_misread(
    tmp_path,
):
    """The program reads a setting given on its command line as TOML and, where that
    fails, takes the text as a literal string without a word. So the launcher reads back
    every string and list it writes, and a name that would not come back as it went (here
    a character TOML's strings do not carry, which JSON writes bare) is refused in words:
    no command line is built for it. The harbour refuses such a name before this, at the
    control; this is the launcher's own guard, for a caller that is not the harbour."""
    for where in ("station", "ship", "model"):
        names = {"station": "watcher", "ship": "", "model": MODEL} | {where: "look\x7fout"}
        with pytest.raises(ValueError, match="a character the session's settings cannot carry"):
            codex.seat_command(
                "agent",
                tmp_path,
                "http://localhost:8000",
                names["station"],
                names["ship"],
                names["model"],
            )
    # and the text refused is one TOML does not read, so the silence was there to fall into
    with pytest.raises(tomllib.TOMLDecodeError):
        tomllib.loads('v = "look\x7fout"')


REFUSING_STUB = """import sys
if sys.argv[1:3] == ["login", "status"]:
    print("Logged in using ChatGPT")
    raise SystemExit(0)
print("error: unexpected argument found", flush=True)
raise SystemExit(2)
"""


def test_a_program_that_refuses_what_it_is_started_with_seats_nobody_and_its_exit_is_told(
    seated,
):
    """A build of the program that refuses a switch or a setting of the launch ends at
    once with a code of its own. Nobody is seated by it: the seat is held and not
    admitted, the session's door is given up, and the director is told in words that the
    session ended, with the code, and that the program may have refused what it was
    started with; what the program said is in the harbour's pane. No second session is
    started for the same seat."""
    s = seated(enabled=True)
    s.restub(REFUSING_STUB)
    s.grant()
    g = s.g
    told = seat_a_director(g)
    assert director.direct(
        g.world, f"seat: {MODEL} as watcher for 20 samples via codex"
    ).startswith("Done")
    s.harbour.tend_seats()
    (door,) = s.doors()
    assert door.proc.wait(timeout=30) == 2
    s.harbour.tend_seats()
    (notice,) = [n for n in told() if "ended" in n]
    assert "The session started for MCP seat 1 ended (exit code 2: its program may have " in notice
    assert "refused what it was started with). Its status and output are in the harbour." in notice
    held = director_seats(g.world)["own/watcher"]
    assert "admitted" not in held
    s.harbour.tend_seats()
    assert len(s.doors()) == 1 and not door.running  # no second session for the seat
    door._reader.join(timeout=30)
    assert "error: unexpected argument found" in door.lines  # in the harbour's pane


# ---------------------------------------------------------------------------
# 7-996: nothing of a game in play is written to the disk as a picture
# ---------------------------------------------------------------------------

REPOSITORY = Path(__file__).resolve().parents[1]
PICTURE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".svg"}
PICTURE_STARTS = (b"\x89PNG", b"\xff\xd8\xff", b"GIF8", b"BM", b"II*\x00", b"MM\x00*")
NOT_THE_GAMES = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", "node_modules"}


def pictures_under(root: Path) -> set[str]:
    """Every file under a folder that is a picture by its name or by its first bytes, read
    from the disk: this file's own reading, which asks nothing of the game."""
    found: set[str] = set()
    for folder, folders, files in os.walk(root):
        folders[:] = [f for f in folders if f not in NOT_THE_GAMES]
        for name in files:
            path = Path(folder) / name
            try:
                with open(path, "rb") as f:
                    start = f.read(12)
            except OSError:
                continue  # gone while it was read: some other test's scratch file
            webp = start[:4] == b"RIFF" and start[8:12] == b"WEBP"
            if path.suffix.lower() in PICTURE_SUFFIXES or webp or start.startswith(PICTURE_STARTS):
                found.add(str(path))
    return found


def test_truth_7_996_a_game_played_and_saved_leaves_no_picture_of_itself_on_the_disk(tmp_path):
    """Package 148 (truth 7-996; the lead's word of 18 December 2026). The program a seat's
    session runs in offers its agent a tool that opens a picture by its path, and was seen
    to open one under the game's folder (Harness.md, 19c). So nothing a station must not
    know may lie there as a picture. Here a station is held through the bridge, asks for
    the chart and the ship's view (which the open page draws and the game hands on as
    pictures, so pictures did pass through the game), the game is saved to a file and
    handed down as a download, and the station stands down. Afterwards no file in the
    folders the game wrote to (its saves, its consent records) is a picture, by name or by
    first bytes, and the repository holds no picture it did not hold before."""
    from messages_api import png

    before = pictures_under(REPOSITORY)
    g = MS.Game(tmp_path)
    MS.yes_on_record(tmp_path / "consent")

    def page(message: dict[str, Any]) -> None:
        if message.get("type") != "picture":
            return
        pid = message["id"]
        threading.Thread(
            target=lambda: g.http.post(
                f"/api/picture/{pid}?width=6&height=5",
                content=png(6, 5),
                headers={"content-type": "image/png"},
            ),
            daemon=True,
        ).start()

    g.driver.add_listener(page)
    bridge = g.bridge()

    async def play(c):
        await c.call_tool("readings", {})
        chart = await c.call_tool("chart", {})
        ship = await c.call_tool("ship_view", {"facing": "90"})
        return chart, ship

    for shown in MS.session(bridge, play):
        assert [c for c in shown.content if c.type == "image"], MS.text(shown)
    kept = tmp_path / "saves" / "kept.json"
    kept.parent.mkdir(parents=True, exist_ok=True)
    saved = g.http.post("/api/driver", json={"action": "save", "value": str(kept)})
    assert saved.status_code == 200 and kept.exists(), saved.text
    down = g.http.get("/api/save")
    assert down.status_code == 200
    # and the save holds no picture inside it either: the transcript keeps a note of each
    drawn = base64.b64encode(png(6, 5)).decode("ascii")
    assert drawn not in kept.read_text(encoding="utf-8") and drawn not in down.text
    assert sorted(p.name for p in tmp_path.rglob("*") if p.is_file())  # the game did write
    assert pictures_under(tmp_path) == set()
    assert pictures_under(REPOSITORY) - before == set()


# ---------------------------------------------------------------------------
# The readers' findings on 45450b85 (the lead's list of 18 December 2026): rules that
# held and were pinned by no test, and two things served that were not true
# ---------------------------------------------------------------------------

# A stub whose sign-in answer is read anew, each time it is asked, from a file beside it:
# "in" while the file is there, "out" when it is gone.
CHANGING_STUB = """import pathlib, sys, time
if sys.argv[1:3] == ["login", "status"]:
    signed_in = pathlib.Path({mark!r}).exists()
    print("Logged in using ChatGPT" if signed_in else "Not logged in")
    raise SystemExit(0 if signed_in else 1)
print("the stub is started", flush=True)
time.sleep(3600)
"""


def test_the_sign_in_is_asked_before_every_session_and_an_old_answer_is_never_used_again(seated):
    """The program's sign-in is asked before every session and not once for the harbour:
    a first session is started while the program is signed in; the program is signed out;
    the second session is refused in words and nothing is started. The same for a
    director's seat: its second seat, given after the signing out, starts no session and
    the director is told why."""
    s = seated(enabled=True)
    mark = s.tmp / "signed-in"
    mark.write_text("", encoding="utf-8")
    s.restub(CHANGING_STUB.format(mark=str(mark)))
    s.grant()
    g, doors = s.g, "/api/harbour/doors"
    first = g.http.post(doors, json={"door": "codex", "station": "watcher"})
    assert first.status_code == 200, first.text
    assert len(s.doors()) == 1
    assert g.http.post(f"{doors}/{first.json()['id']}/stop", json={}).status_code == 200
    mark.unlink()  # the program is signed out between the two sessions
    second = g.http.post(doors, json={"door": "codex", "station": "watcher"})
    assert second.status_code != 200 and "Sign Codex CLI in to ChatGPT" in second.text
    assert len(s.doors()) == 1 and not s.doors()[0].running
    # and signed in again, the third is started: the refusal was no answer kept either
    mark.write_text("", encoding="utf-8")
    third = g.http.post(doors, json={"door": "codex", "station": "watcher"})
    assert third.status_code == 200, third.text
    assert g.http.post(f"{doors}/{third.json()['id']}/stop", json={}).status_code == 200
    # a director's seats: the first while signed in, the second after the signing out
    told = seat_a_director(g)
    assert director.direct(
        g.world, f"seat: {MODEL} as watcher for 20 samples via codex"
    ).startswith("Done")
    s.harbour.tend_seats()
    s.harbour.tend_seats()
    by_director = [d for d in s.doors() if d.by]
    assert len(by_director) == 1 and by_director[0].running
    mark.unlink()
    assert director.direct(g.world, "unseat: watcher, the watch is relieved").startswith("Done")
    assert director.direct(
        g.world, f"seat: {MODEL} as watcher for 20 samples via codex"
    ).startswith("Done")
    s.harbour.tend_seats()
    s.harbour.tend_seats()
    assert len([d for d in s.doors() if d.by]) == 1  # no second session for the seats
    assert [n for n in told() if "No door was started" in n and "Sign Codex CLI in" in n]


def test_a_directors_seat_whose_model_has_no_consent_on_record_is_refused_at_the_desk(seated):
    """A director's seat is given only to a model with consent on record, and the desk
    holds the same rule when the session comes: with the record gone between the seat's
    giving and the session's joining, the desk refuses in words that send the model to a
    regular door for the consent step, admits nobody under the seat, and starts no
    consent conversation in the seat's name."""
    s = seated(enabled=True)
    s.grant()
    g = s.g
    order = f"seat: {MODEL} as watcher for 20 samples via codex"
    assert director.direct(g.world, order).startswith("Done")
    s.harbour.tend_seats()
    (door,) = s.doors()
    args = bridge_args_of(door.argv)
    records = list((s.tmp / "consent").glob("*.md"))
    assert records
    for record in records:
        record.unlink()
    bridge = g.bridge(MODEL, wait=0, mcp_seat=1, mcp_game=value_of(args, "--mcp-game"))

    async def start(c):
        return MS.text(await c.call_tool("get_brief", {}))

    said = MS.session(bridge, start)
    assert "No station is offered" in said
    assert "o consent is on record for them. Complete the consent step at a regular" in said
    assert g.driver.desk.seats == {}  # nobody seated, nobody in a consent conversation
    assert "admitted" not in director_seats(g.world)["own/watcher"]
    assert g.world.agents.get("watcher") is None or g.world.agents["watcher"].agent.released


def test_a_fixed_setting_that_does_not_read_as_written_stops_the_launch(monkeypatch):
    """Every setting of the launch is read back before it goes on the command line, the
    fixed ones with the rest: one that does not read as TOML (which the program would take
    as a literal string and say nothing) stops the launch in words that name it, and no
    command line is returned."""
    root = Path(__file__).resolve().parents[1]
    good = codex.seat_command("agent", root, "http://localhost:1", "watcher", "", MODEL)
    assert "approval_policy" in overrides_of(good)
    fixed = dict(codex.CONFINING_OVERRIDES)
    for key, unreadable in (
        ("approval_policy", "never"),  # a string without its quotes
        ("agents.enabled", "False"),  # another language's boolean
        ("web_search", '"disabled'),  # a string never closed
    ):
        monkeypatch.setattr(codex, "CONFINING_OVERRIDES", {**fixed, key: unreadable})
        with pytest.raises(ValueError, match="does not read as written") as refused:
            codex.seat_command("agent", root, "http://localhost:1", "watcher", "", MODEL)
        assert key in str(refused.value)


def test_the_settings_of_the_door_are_text_and_anything_else_is_refused_in_words(tmp_path):
    """The door's settings (the model, the program's path and the reasoning effort) are
    text: a number, a list or nothing at all in their place is refused in words when the
    settings are checked, and never carried to a launch; text is kept, with the blanks at
    its ends taken off. Settings written before there was an effort read as medium."""
    for name in ("model", "executable", "effort"):
        for wrong in (7, ["a", "b"], None, {"a": 1}, True):
            config = settings_mod.load_settings(tmp_path / "absent.yaml")
            config["doors"]["codex"][name] = wrong
            with pytest.raises(settings_mod.SettingsError, match="must be text"):
                settings_mod.check_settings(config)
    config = settings_mod.load_settings(tmp_path / "absent.yaml")
    config["doors"]["codex"] = {"model": f"  {MODEL} ", "executable": " /somewhere/agent  "}
    kept = settings_mod.check_settings(config)["doors"]["codex"]
    assert kept == {
        "model": MODEL,
        "executable": "/somewhere/agent",
        "effort": "medium",
        "director_seats": False,  # the owner's switch, off where the settings say nothing of it
    }


def test_a_line_sent_to_a_directors_seats_session_is_answered_truly(seated):
    """A director's seat's session is started with nothing to read from the harbour, and
    the page shows no field for it. A line sent to it all the same (the harbour's own
    request, made by hand) is refused in words that say so: not that the session "is not
    running", which it is."""
    s = seated(enabled=True)
    s.grant()
    g = s.g
    order = f"seat: {MODEL} as watcher for 20 samples via codex"
    assert director.direct(g.world, order).startswith("Done")
    s.harbour.tend_seats()
    (door,) = s.doors()
    assert door.running and door.proc.stdin is None
    answer = g.http.post(f"/api/harbour/doors/{door.id}/say", json={"text": "a word"})
    assert answer.status_code == 409
    assert "takes no line from the harbour" in answer.text
    assert "not running" not in answer.text and door.running
    assert not [line for line in door.output()[0] if "a word" in line]


# What the mends changed for the doors that were there before, each held by a test of
# its own (the lead's list, item 8). No door's program is started: where one would be, the
# harbour's own `Door` or `start_door` is put aside for something that refuses.


def api_model_in_the_settings(s: Seated) -> None:
    config = settings_mod.load_settings(s.harbour.settings_path)
    config["doors"]["api"]["model"] = MODEL
    settings_mod.save_settings(config, s.harbour.settings_path)


def test_a_released_station_reads_stopped_in_the_harbour_whatever_door_held_it(seated):
    """A station the game has released is nobody's, and the harbour's table says so with
    the phase "stopped" for every door, not for a command-line agent's alone: here a
    bridge joined by hand, stationed and then stood down by the captain."""
    s = seated(enabled=False)
    s.grant()
    g = s.g

    async def brief(c):
        return MS.text(await c.call_tool("get_brief", {}))

    MS.session(g.bridge(MODEL, wait=0), brief)
    (held,) = s.harbour.stations()
    assert held["door"] == "mcp" and held["phase"] == "station"
    with g.driver.lock:
        g.world.submit("stand down the watcher")
    (after,) = s.harbour.stations()
    assert "released" in after["line"] and after["phase"] == "stopped"


def test_a_directors_api_seat_whose_start_fails_in_any_way_is_told_once_and_not_tried_again(
    seated,
):
    """A director's seat through the API door whose start meets anything at all (not only
    the harbour's own refusal in words) is told to the director once, in words, and is
    never started for again at the next tending: the clock's thread does not die of it."""
    s = seated(enabled=False)
    s.grant()
    api_model_in_the_settings(s)
    g = s.g
    told = seat_a_director(g)
    tried: list[str] = []

    def refuses(kind: str, *a: Any, **kw: Any):
        tried.append(kind)
        raise RuntimeError("the platform said no")

    s.harbour.start_door = refuses  # type: ignore[method-assign]
    assert director.direct(g.world, f"seat: {MODEL} as watcher for 20 samples").startswith("Done")
    s.harbour.tend_seats()
    s.harbour.tend_seats()
    s.harbour.tend_seats()
    assert tried == ["api"]
    (notice,) = [n for n in told() if "No door was started" in n]
    assert "the platform said no" in notice and "held as a record" in notice
    assert "own/watcher" in director_seats(g.world)


def test_a_value_the_platform_will_not_carry_is_said_in_words_for_the_other_doors_too(
    seated, monkeypatch
):
    """A door's launch that the platform refuses for a value it cannot carry (a ValueError:
    a NUL in an argument) is said in words by the harbour for the API door and the local
    runner as for a command-line agent's session, and no door is listed for it."""
    s = seated(enabled=False)
    s.grant()
    api_model_in_the_settings(s)
    g = s.g

    def refuses(*a: Any, **kw: Any):
        raise ValueError("embedded null byte")

    monkeypatch.setattr(harbour_mod, "Door", refuses)
    for kind in ("api", "local"):
        answer = g.http.post("/api/harbour/doors", json={"door": kind, "station": "watcher"})
        assert answer.status_code == 400, (kind, answer.text)
        assert "The door could not be started: embedded null byte" in answer.text
    assert s.doors() == []


def test_a_players_session_gone_and_not_yet_read_out_is_not_said_to_be_a_session_still(
    seated, monkeypatch
):
    """A session whose process has gone is shown "running" until the harbour has its exit
    code and its last line (the read-out, held here). In that moment the pane's words
    for a player's session said what a living session's say ("starting", "released",
    "seated") beside it. They say "ending" there; once read out, the pane says ended."""
    s = seated(enabled=False)
    s.restub(REFUSING_STUB)
    held = threading.Event()

    class HeldDoor(harbour_mod.Door):
        def _read(self) -> None:
            held.wait(30)
            super()._read()

        def _now(self) -> float:
            return 0.0

    monkeypatch.setattr(harbour_mod, "Door", HeldDoor)
    g, doors = s.g, "/api/harbour/doors"
    started = g.http.post(doors, json={"door": "codex", "station": "watcher"})
    assert started.status_code == 200, started.text
    (door,) = s.doors()
    path = f"{doors}/{started.json()['id']}"
    try:
        assert door.proc.wait(timeout=30) == 2
        shown = g.http.get(path).json()
        assert shown["state"] == "running" and not door.running
        assert shown["words"].endswith(": ending.")
        for living in ("starting", "released", "seated", "consent"):
            assert living not in shown["words"]
    finally:
        held.set()
        door._reader.join(timeout=30)
    after = g.http.get(path).json()
    assert after["state"] == "ended" and after["code"] == 2
    assert "ending" not in str(after.get("words", ""))


# ---------------------------------------------------------------------------
# The last small hash: the stand-in's launcher, the session's own processes, its environment
# ---------------------------------------------------------------------------


def test_where_the_tool_has_no_launcher_for_the_machine_the_stand_in_is_skipped_in_words():
    """The installer's tool carries a launcher for some kinds of machine and not for
    every one. Where it has none it says so; the test that needs the stand-in is then
    skipped with that reason, and is not an error. Any other refusal of the tool's is not
    hidden."""

    class NoLauncher:
        def make(self, script: str) -> list[str]:
            raise ValueError("Unable to find resource t64-arm.exe in package distlib")

    class Broken:
        def make(self, script: str) -> list[str]:
            raise ValueError("The shebang is not decodable from utf-8")

    class Makes:
        def make(self, script: str) -> list[str]:
            return [script.replace(".py", ".exe")]

    with pytest.raises(pytest.skip.Exception) as skipped:
        make_launcher(NoLauncher(), "stub-agent.py")
    assert "no launcher for this kind of machine" in str(skipped.value)
    assert "t64-arm.exe" in str(skipped.value)
    with pytest.raises(ValueError, match="shebang"):
        make_launcher(Broken(), "stub-agent.py")
    assert make_launcher(Makes(), "stub-agent.py") == "stub-agent.exe"


# A stand-in that starts a program of its own, as a command-line agent starts its tools
# and its bridge. The child holds a line open to the test, so the test knows the moment
# it is gone: the line closes. `stays` whether the stand-in itself goes on running or ends
# at once and leaves its child behind.
PARENT_STUB = """import subprocess, sys, time
if sys.argv[1:3] == ["login", "status"]:
    print("Logged in using ChatGPT")
    raise SystemExit(0)
subprocess.Popen(
    [sys.executable, "-c", {child!r}],
    stdin=subprocess.DEVNULL,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
print("the stub has started a program of its own", flush=True)
if {stays}:
    time.sleep(3600)
"""
# the child that holds its line and does nothing else
HOLDING = (
    "import socket, time; s = socket.create_connection(('127.0.0.1', {port})); time.sleep(3600)"
)
# the child that has work to finish on its way out, as the game's bridge has its station
# to release: it is not ended by the interrupt, says it is there, and then finishes in three
# steps, each when the test lets it
LEAVING = (
    "import signal, socket; signal.signal(signal.SIGINT, signal.SIG_IGN); "
    "s = socket.create_connection(('127.0.0.1', {port})); s.sendall(b'i'); "
    "s.recv(1); s.sendall(b'a'); s.recv(1); s.sendall(b'b'); s.recv(1); s.sendall(b'd')"
)
# the child that holds its line and the program's own output as well, as a tool of the
# program's may
HOLDING_THE_PIPE = (
    "import socket, sys, time; s = socket.create_connection(('127.0.0.1', {port})); "
    "print('the child has the pipe', flush=True); time.sleep(3600)"
)
PARENT_SHARING_ITS_OUTPUT = """import subprocess, sys
if sys.argv[1:3] == ["login", "status"]:
    print("Logged in using ChatGPT")
    raise SystemExit(0)
subprocess.Popen([sys.executable, "-c", {child!r}], stdin=subprocess.DEVNULL)
print("the stub has started a program of its own", flush=True)
"""
# a stranger that makes a group of its own, starts a child in it and is gone: the group
# lives on with no process of its own number. The child holds a line and answers on it.
GONE_LEADER = (
    "import subprocess, sys; subprocess.Popen([sys.executable, '-c', {child!r}], "
    "stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)"
)
# a process that is nobody's of the game's: it holds a line, and answers on it when asked
BYSTANDER = (
    "import socket; s = socket.create_connection(('127.0.0.1', {port})); "
    "s.recv(1); s.sendall(b'd'); s.recv(1)"
)
LINE_WAIT_S = 60.0
# The grace a test gives what a session left where the thing left never goes of itself:
# short, so that no test's passing rests on the real two seconds fitting in anything.
TEST_GRACE_S = 0.2


@pytest.mark.parametrize("stays", [True, False], ids=["stopped", "ended of itself"])
def test_a_session_stopped_leaves_nothing_its_program_started_running(seated, monkeypatch, stays):
    """A command-line agent starts programs of its own. When its session is stopped from
    the harbour, nothing it started is left running: neither where the session's program
    was running still, nor where it had ended of itself (as it does when the game releases
    its station) and left its child behind. The child here holds a line to the test and
    the test reads that line closed; it is not asked of the code under test whether the
    child is gone."""
    s = seated(enabled=False)
    g, doors = s.g, "/api/harbour/doors"
    # the test's own short grace: the child here never leaves of itself, and what is read
    # is its line closed, within a wide bound, not how long the harbour gave it
    monkeypatch.setattr(harbour_mod, "GROUP_GRACE_S", TEST_GRACE_S)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(LINE_WAIT_S)
        child = HOLDING.format(port=listener.getsockname()[1])
        s.restub(PARENT_STUB.format(child=child, stays=stays))
        started = g.http.post(doors, json={"door": "codex", "station": "watcher"})
        assert started.status_code == 200, started.text
        (door,) = s.doors()
        line, _ = listener.accept()  # the child lives, and holds its line
        with line:
            line.settimeout(LINE_WAIT_S)
            if not stays:
                assert door.proc.wait(timeout=LINE_WAIT_S) == 0
            stopped = g.http.post(f"{doors}/{started.json()['id']}/stop", json={})
            assert stopped.status_code == 200, stopped.text
            try:
                left = line.recv(1)
            except ConnectionError:
                left = b""  # the line broken and not closed: the child is gone as well
            assert left == b""
    assert not door.running


def test_a_session_is_started_without_the_keys_of_the_games_other_doors_and_with_all_else(
    seated,
):
    """The outside program's session is started with the environment the harbour has,
    less the names in which the game's other doors read a key (they are not the
    session's to hold) and less the three of the program's own maker that would put the
    session on a key and not on the owner's sign-in, as before. Nothing else is taken
    out: every other variable the harbour has reaches the session with its value, a
    variable of another maker's that is no key of a door among them, and the sign-in is
    asked of the program with the same environment."""
    s = seated(enabled=False)
    g = s.g
    maker_keys = ("OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL")
    stays = {
        "FREESAIL_TEST_MARK": "kept",
        "ANTHROPIC_LOG": "info",
        "ANTHROPIC_BASE_URL": "http://127.0.0.1:9",
        "OPENAI_ORG_ID": "an-organisation",
        "CODEX_HOME": str(s.tmp / "codex-home"),
        "HTTPS_PROXY_FOR_THE_TEST": "http://127.0.0.1:9",
    }
    for name in (*OTHER_DOORS_KEYS, *maker_keys):
        s.monkeypatch.setenv(name, "not-a-key-only-a-test")
    for name, value in stays.items():
        s.monkeypatch.setenv(name, value)
    had = dict(os.environ)
    asked: list[dict[str, str]] = []
    real_check = codex.signed_in_to_chatgpt

    def check(cli: str, env: dict[str, str]) -> bool:
        asked.append(dict(env))
        return real_check(cli, env)

    s.monkeypatch.setattr(codex, "signed_in_to_chatgpt", check)
    given: list[dict[str, str]] = []
    real_door = harbour_mod.Door

    def recording(*a: Any, **kw: Any):
        given.append(dict(kw["env"]))
        return real_door(*a, **kw)

    s.monkeypatch.setattr(harbour_mod, "Door", recording)
    started = g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert started.status_code == 200, started.text
    (env,) = given
    (at_sign_in,) = asked
    taken = set(OTHER_DOORS_KEYS) | set(maker_keys)
    assert set(had) - set(env) == taken
    assert set(had) - set(at_sign_in) == taken
    for name, value in had.items():
        if name not in taken and name != "PYTHONPATH":
            assert env[name] == value, name
    assert {k: env[k] for k in stays} == stays
    # what the harbour adds for its own bridge, and nothing more
    assert set(env) - set(had) <= {"PYTHONUTF8", "PYTHONUNBUFFERED", "PYTHONPATH"}


# ---------------------------------------------------------------------------
# After the reader of the small hash: three mends
# ---------------------------------------------------------------------------


def test_what_the_program_started_is_given_time_to_leave_before_it_is_ended(seated, monkeypatch):
    """The game's bridge, which the program starts, releases its station on its way out.
    So what the program started is not ended the moment the program's own process has
    gone: the harbour asks whether anything is left, and asks again, before it ends
    anything. Here the child finishes its leaving in three steps, one each time the harbour
    asks; a harbour that ended the group at once, or looked once and ended what it saw,
    would cut the child off before its last word."""
    s = seated(enabled=False)
    g, doors = s.g, "/api/harbour/doors"
    lines: list[socket.socket] = []
    said: list[bytes] = []

    class Asked(harbour_mod.Door):
        def _group_left(self) -> bool:
            if len(said) < 3:
                lines[0].sendall(b"g")
                said.append(lines[0].recv(1))
            return super()._group_left()

    monkeypatch.setattr(harbour_mod, "Door", Asked)
    # a grace as long as the test's own bound: the child's three steps are waited for,
    # each on its line, and the grace ends when the child has gone, not when a clock says
    monkeypatch.setattr(harbour_mod, "GROUP_GRACE_S", LINE_WAIT_S)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(LINE_WAIT_S)
        child = LEAVING.format(port=listener.getsockname()[1])
        s.restub(PARENT_STUB.format(child=child, stays=True))
        started = g.http.post(doors, json={"door": "codex", "station": "watcher"})
        assert started.status_code == 200, started.text
        line, _ = listener.accept()
        with line:
            line.settimeout(LINE_WAIT_S)
            lines.append(line)
            assert line.recv(1) == b"i"  # the child is there
            stopped = g.http.post(f"{doors}/{started.json()['id']}/stop", json={})
            assert stopped.status_code == 200, stopped.text
            assert said == [b"a", b"b", b"d"]  # it finished, and was not cut off
            try:
                left = line.recv(1)
            except ConnectionError:
                left = b""
            assert left == b""  # and is gone


def test_a_later_stop_never_ends_a_process_that_holds_an_ended_sessions_old_number(seated):
    """Every door the harbour ever started is stopped again when the harbour closes,
    hours after some of them ended. By then the platform may have given an ended
    session's number to a process that is nobody's of the game's. Such a process is not
    signalled: here one holds the number of a session that has ended (the number put
    there by the test, since the platform cannot be asked to give it out), leads a group
    of its own as the session did, and answers on its line after the session is stopped
    again and the harbour closed."""
    s = seated(enabled=False)
    s.restub(REFUSING_STUB)
    g = s.g
    started = g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert started.status_code == 200, started.text
    (door,) = s.doors()
    assert door.proc.wait(timeout=LINE_WAIT_S) == 2
    door.stop()
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(LINE_WAIT_S)
        own_group: dict[str, Any] = {} if os.name == "nt" else {"start_new_session": True}
        other = subprocess.Popen(
            [sys.executable, "-c", BYSTANDER.format(port=listener.getsockname()[1])],
            **own_group,
        )
        try:
            line, _ = listener.accept()
            with line:
                line.settimeout(LINE_WAIT_S)
                door.proc.pid = other.pid
                # asked outright, the number is said not to be the session's
                assert door._group_left() is False
                door.stop()
                s.harbour.close()
                line.sendall(b"g")
                assert line.recv(1) == b"d"  # it lives, and was never signalled
        finally:
            other.kill()
            other.wait(timeout=LINE_WAIT_S)


class _Closes:
    """A stand-in for the app with its harbour: it counts the closings."""

    def __init__(self) -> None:
        self.closed = 0
        self.state = self
        self.harbour = self

    def close(self) -> None:
        self.closed += 1


@contextlib.contextmanager
def _signals_put_back():
    """The interrupt's, the terminate's and the hang-up's handlers as the test found
    them, put back after it: `run_server` sets some for the life of its process."""
    numbers = [getattr(signal, n) for n in ("SIGINT", "SIGTERM", "SIGHUP") if hasattr(signal, n)]
    before = [signal.getsignal(number) for number in numbers]
    try:
        yield
    finally:
        for number, handler in zip(numbers, before, strict=True):
            signal.signal(number, handler)


def test_the_harbours_doors_are_stopped_however_the_server_is_ended(monkeypatch):
    """A session of a command-line agent is in a process group of its own, so the
    terminal's signal does not reach it: the server stops it. The orderly shutdown does;
    a second Ctrl-C makes the runner leave without one, and then the harbour is closed all
    the same, on the way out of `run_server`, whatever ended the run. Both of the game's
    mains run the server through it and through nothing else."""
    import inspect

    import uvicorn

    import freesail.__main__ as main_mod

    for ending in (None, KeyboardInterrupt(), SystemExit(1), RuntimeError("the runner died")):
        app = _Closes()

        def run(served: Any, ending: Any = ending, **kw: Any) -> None:
            assert kw["host"] == "127.0.0.1" and kw["port"] == 8123
            if ending is not None:
                raise ending

        monkeypatch.setattr(uvicorn, "run", run)
        with _signals_put_back():
            if ending is None:
                server_mod.run_server(app, "127.0.0.1", 8123)
            else:
                with pytest.raises(type(ending)):
                    server_mod.run_server(app, "127.0.0.1", 8123)
        assert app.closed == 1, ending
    for main in (main_mod.main, server_mod.main):
        source = inspect.getsource(main)
        assert "run_server(app, args.host, args.port)" in source
        assert "uvicorn.run" not in source


def test_the_terminal_closed_is_taken_as_the_ask_to_end(monkeypatch):
    """Where the platform has a hang-up (a terminal closed), the server takes it as the
    ask to end that the runner already answers in an orderly way, so the doors are
    stopped: the hang-up arriving while the server runs reaches the runner as its own
    signal to end. Where the platform has none there is nothing to take."""
    import uvicorn

    hang_up = getattr(signal, "SIGHUP", None)
    if hang_up is None:
        assert os.name == "nt"
        return
    asked: list[int] = []
    app = _Closes()

    def run(served: Any, **kw: Any) -> None:
        # the runner's own handler for the ask to end, as it sets one while it runs
        signal.signal(signal.SIGTERM, lambda number, frame: asked.append(number))
        signal.raise_signal(hang_up)

    monkeypatch.setattr(uvicorn, "run", run)
    before = signal.getsignal(hang_up), signal.getsignal(signal.SIGTERM)
    # a hang-up the server did not take would end this very process: caught here instead
    signal.signal(hang_up, lambda number, frame: asked.append(number))
    try:
        server_mod.run_server(app, "127.0.0.1", 8123)
    finally:
        signal.signal(hang_up, before[0])
        signal.signal(signal.SIGTERM, before[1])
    assert asked == [signal.SIGTERM] and app.closed == 1


# ---------------------------------------------------------------------------
# After the second reader: the group done with once; the closing unbroken, and at once
# ---------------------------------------------------------------------------


def test_a_later_stop_never_ends_a_group_that_took_the_number_after_its_leader_left(seated):
    """Once a session's group has emptied, its number is free, and the platform may give
    it to a process that makes a group, starts a child and is gone: a group of that
    number then lives with no process of that number, which is just what the session's
    own leavings look like. So the session's group is ended once, when its program ends,
    and never asked about again. Here such a stranger's group is given an ended and
    stopped session's number (put there by the test); the session is stopped again and
    the harbour closed; the stranger's child then answers on its line."""
    s = seated(enabled=False)
    s.restub(REFUSING_STUB)
    g = s.g
    started = g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert started.status_code == 200, started.text
    (door,) = s.doors()
    assert door.proc.wait(timeout=LINE_WAIT_S) == 2
    door.stop()
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(LINE_WAIT_S)
        child = BYSTANDER.format(port=listener.getsockname()[1])
        own_group: dict[str, Any] = {} if os.name == "nt" else {"start_new_session": True}
        leader = subprocess.Popen(
            [sys.executable, "-c", GONE_LEADER.format(child=child)], **own_group
        )
        line, _ = listener.accept()
        with line:
            line.settimeout(LINE_WAIT_S)
            try:
                assert leader.wait(timeout=LINE_WAIT_S) == 0  # the leader is gone, and reaped
                if os.name != "nt":
                    os.killpg(leader.pid, 0)  # and its group lives on without it
                door.proc.pid = leader.pid
                door.stop()
                s.harbour.close()
                line.sendall(b"g")
                assert line.recv(1) == b"d"  # the stranger's child lives
            finally:
                line.sendall(b"x")  # and is let go


def test_what_a_session_leaves_is_ended_when_its_program_ends_with_no_stop_asked(
    seated, monkeypatch
):
    """A session whose program has ended is shut, and what it left serves nobody: it is
    ended then, by the harbour's own waiting on the program, and not at whatever stop
    comes hours later. Nor does that wait on the reading of the session's output, which
    the child here holds open, as a tool the program started may. No stop is asked in
    this test until the child's line has closed."""
    monkeypatch.setattr(harbour_mod, "GROUP_GRACE_S", TEST_GRACE_S)  # the test's own
    s = seated(enabled=False)
    g = s.g
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(LINE_WAIT_S)
        child = HOLDING_THE_PIPE.format(port=listener.getsockname()[1])
        s.restub(PARENT_SHARING_ITS_OUTPUT.format(child=child))
        started = g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
        assert started.status_code == 200, started.text
        (door,) = s.doors()
        line, _ = listener.accept()
        with line:
            line.settimeout(LINE_WAIT_S)
            assert door.proc.wait(timeout=LINE_WAIT_S) == 0
            try:
                left = line.recv(1)
            except ConnectionError:
                left = b""
            assert left == b""
    assert not door.stopped  # nobody stopped it: it ended, and its leavings with it


def test_the_closing_of_the_harbour_is_not_cut_short_by_a_further_signal(monkeypatch):
    """When the runner has returned it has put the platform's own handlers back: a
    further Ctrl-C, a terminate or a hang-up would then end the process in the middle of
    the harbour's closing and leave a session running. So the three are ignored until
    the closing is done, and put back as they were after it. Here each is raised from
    inside a stand-in harbour's closing, which finishes all the same."""
    import uvicorn

    numbers = [getattr(signal, n) for n in ("SIGINT", "SIGTERM", "SIGHUP") if hasattr(signal, n)]
    caught: list[int] = []
    finished: list[bool] = []
    during: list[Any] = []

    class Closing(_Closes):
        def close(self) -> None:
            for number in numbers:
                during.append(signal.getsignal(number))
                if os.name != "nt":
                    signal.raise_signal(number)
            finished.append(True)

    def run(served: Any, **kw: Any) -> None:
        # the runner on its way out: the handlers as it leaves them, each one here made
        # to note the signal, where the platform's own would end the test's process
        for number in numbers:
            signal.signal(number, lambda n, frame: caught.append(n))

    monkeypatch.setattr(uvicorn, "run", run)
    before = [signal.getsignal(number) for number in numbers]
    try:
        server_mod.run_server(Closing(), "127.0.0.1", 8123)
        left = [signal.getsignal(number) for number in numbers]
    finally:
        for number, handler in zip(numbers, before, strict=True):
            signal.signal(number, handler)
    assert finished == [True] and caught == []
    assert during == [signal.SIG_IGN] * len(numbers)
    # put back as the runner left them
    assert all(callable(h) and h not in (signal.SIG_IGN, signal.SIG_DFL) for h in left)


def test_the_harbour_stops_its_doors_together_when_it_closes(seated):
    """The harbour's closing stops its doors all at once, so that it takes about the
    longest single stop and not their sum. Here three doors' stops each wait at a
    barrier for the other two: stopped one after another, the first would wait there
    alone until the barrier broke."""
    s = seated(enabled=False)
    together = threading.Barrier(3, timeout=LINE_WAIT_S)
    met: list[int] = []

    class Waits:
        harbour_mcp = ""

        def stop(self) -> None:
            met.append(together.wait())

    s.harbour.doors = {f"d{i}": Waits() for i in range(3)}  # type: ignore[assignment]
    try:
        s.harbour.close()
    finally:
        s.harbour.doors = {}
    assert sorted(met) == [0, 1, 2]


# ---------------------------------------------------------------------------
# After the reader of aa6c7220 (the lead's list of 22 December 2026, 01:37 UTC)
# ---------------------------------------------------------------------------


def test_a_terminate_as_the_runner_closes_leaves_by_an_exit_and_the_doors_are_stopped(
    monkeypatch,
):
    """After a second Ctrl-C the runner puts back the terminate's handler as it found it
    and only then lets its cancelled lifespan close the doors. Were that the platform's
    own, a terminate (or the terminal closed, which is taken as one) arriving then would
    end the process in the middle of the closing and leave a session running. So the
    server leaves the runner a handler of its own to find: a terminate then leaves by an
    exit with the status a shell gives a terminated process, and the harbour is closed
    on the way out. A handler that was somebody's already is left as it was."""
    import uvicorn

    found: list[Any] = []

    def run(served: Any, **kw: Any) -> None:
        # the runner on its way out after a second Ctrl-C: the handler it found is back
        found.append(signal.getsignal(signal.SIGTERM))
        if found[-1] is signal.SIG_DFL:
            raise AssertionError("the platform's own handler: a terminate would end the test")
        signal.raise_signal(signal.SIGTERM)

    monkeypatch.setattr(uvicorn, "run", run)
    app = _Closes()
    with _signals_put_back():
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        with pytest.raises(SystemExit) as left:
            server_mod.run_server(app, "127.0.0.1", 8123)
    assert left.value.code == 143 and app.closed == 1
    noted: list[int] = []

    def own(number: int, frame: Any) -> None:
        noted.append(number)

    app = _Closes()
    with _signals_put_back():
        signal.signal(signal.SIGTERM, own)
        server_mod.run_server(app, "127.0.0.1", 8123)
    assert found[-1] is own and noted == [signal.SIGTERM] and app.closed == 1


@pytest.mark.parametrize("gone", [BrokenPipeError(32, "Broken pipe"), ValueError("closed file")])
def test_a_console_that_is_gone_does_not_stop_the_closing(monkeypatch, gone):
    """The closing says a line where a door is still open. With the console gone (the
    terminal closed, a pipe nobody reads) the saying fails; the doors are stopped all
    the same."""
    import uvicorn

    def no_console(*args: Any, **kw: Any) -> None:
        raise gone

    class Open(_Closes):
        class _Door:
            running = True

        doors = {"a": _Door()}

    monkeypatch.setattr(uvicorn, "run", lambda served, **kw: None)
    monkeypatch.setattr(server_mod, "print", no_console, raising=False)
    app = Open()
    with _signals_put_back():
        server_mod.run_server(app, "127.0.0.1", 8123)
    assert app.closed == 1


def test_a_hang_up_already_ignored_stays_ignored(monkeypatch):
    """A server started so that the hang-up is ignored (under `nohup`) is not ended by
    the hang-up it was told to ignore: the server takes the hang-up as the ask to end
    only where nobody has said to ignore it."""
    import uvicorn

    hang_up = getattr(signal, "SIGHUP", None)
    if hang_up is None:
        assert os.name == "nt"
        return
    during: list[Any] = []

    def run(served: Any, **kw: Any) -> None:
        during.append(signal.getsignal(hang_up))
        signal.raise_signal(hang_up)  # ignored: nothing comes of it

    monkeypatch.setattr(uvicorn, "run", run)
    app = _Closes()
    with _signals_put_back():
        signal.signal(hang_up, signal.SIG_IGN)
        server_mod.run_server(app, "127.0.0.1", 8123)
    assert during == [signal.SIG_IGN] and app.closed == 1


def test_a_stop_that_never_returns_does_not_hold_the_harbours_closing(seated, monkeypatch):
    """The closing waits for its doors' stops within one bound and then goes on: a door
    whose stop never returns is left behind. Here the bound is the test's own short one
    and the stop waits on the test; the closing is read finished while it still waits."""
    s = seated(enabled=False)
    let_go, reached = threading.Event(), threading.Event()

    class Hangs:
        harbour_mcp = ""

        def stop(self) -> None:
            reached.set()
            let_go.wait(LINE_WAIT_S)

    monkeypatch.setattr(harbour_mod, "CLOSE_WAIT_S", TEST_GRACE_S)
    s.harbour.doors = {"d": Hangs()}  # type: ignore[assignment]
    closing = threading.Thread(target=s.harbour.close, daemon=True)
    try:
        closing.start()
        assert reached.wait(LINE_WAIT_S)
        closing.join(LINE_WAIT_S / 2)
        assert not closing.is_alive(), "the closing waited on a stop that never returned"
    finally:
        let_go.set()
        s.harbour.doors = {}


def test_the_stops_ask_is_not_sent_to_a_group_done_with_or_whose_program_has_ended(
    seated, monkeypatch
):
    """The stop's first ask goes to the session's group by its number. It is sent only
    while the program is not yet reaped and its group not done with, looked at under the
    ending's own lock: here a session is stopped with its group marked done, and another
    whose program has ended since the stop's look found it running; the group is asked
    in neither. A session that is simply running is asked, as before."""
    if os.name == "nt":
        return  # no group and no number there: the job is asked, and is the session's own
    asked: list[int] = []
    real = os.killpg

    def killpg(pid: int, number: int) -> None:
        if number == signal.SIGINT:
            asked.append(pid)
        real(pid, number)

    monkeypatch.setattr(harbour_mod.os, "killpg", killpg)
    monkeypatch.setattr(harbour_mod, "STOP_WAIT_S", TEST_GRACE_S)
    monkeypatch.setattr(harbour_mod, "GROUP_GRACE_S", TEST_GRACE_S)

    def started(stub: str):
        s = seated(enabled=False)
        s.restub(stub)
        made = s.g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
        assert made.status_code == 200, made.text
        (door,) = s.doors()
        return door

    running = started(PARENT_STUB.format(child="pass", stays=True))
    running.stop()
    assert asked == [running.proc.pid]  # asked, as before
    del asked[:]
    done = started(PARENT_STUB.format(child="pass", stays=True))
    done._group_done = True
    done.stop()
    assert asked == [] and not done.running  # ended all the same, by the stop's kill
    ended = started(REFUSING_STUB)
    assert ended.proc.wait(timeout=LINE_WAIT_S) == 2
    ended._waiter.join(LINE_WAIT_S)
    ended._group_done = False  # as in the moment after the reaping, before the ending
    monkeypatch.setattr(ended.proc, "poll", lambda: None)  # the stop's look: running
    ended.stop()
    assert asked == []


# ---------------------------------------------------------------------------
# The reasoning effort of a session (the owner's notes of 19 December 2026)
# ---------------------------------------------------------------------------


def effort_of(argv: list[str]) -> Any:
    """What a command line says of the reasoning effort; None where it says nothing."""
    return overrides_of(argv).get("model_reasoning_effort")


def test_the_command_the_door_builds_holds_medium_where_no_effort_is_chosen_and_the_doors_own(
    tmp_path,
):
    """The session reads none of the owner's own configuration of the program, so the
    effort it reasons with is what the door gives it: medium where nothing is chosen, the
    chosen word where one is, written as a string the program reads back as that word.
    The word "unset" says nothing of effort at all, so that a program which will not take
    the setting can still be started."""
    common = (stub_agent(tmp_path), tmp_path, "http://localhost:8000", "watcher", "", MODEL)
    for more in ({"harbour_mcp": "a-launch-key"}, {"number": 3, "game_key": "a-game-key"}):
        assert effort_of(codex.seat_command(*common, **more)) == "medium"
        assert effort_of(codex.seat_command(*common, **more, effort="high")) == "high"
        said_nothing = codex.seat_command(*common, **more, effort="unset")
        assert effort_of(said_nothing) is None
        # and nothing else of the launch differs for it
        with_medium = codex.seat_command(*common, **more)
        at = with_medium.index(f"model_reasoning_effort={json.dumps('medium')}")
        assert with_medium[at - 1] == "-c"
        assert with_medium[: at - 1] + with_medium[at + 1 :] == said_nothing


def test_the_effort_is_a_setting_of_the_door_and_may_be_chosen_for_one_session(seated):
    """The effort is a setting of the door beside its others, medium until the owner
    writes another; a session the owner starts may be given its own for that session
    alone, and the settings are not changed by it. A word that is not one plain word is
    refused before anything is started, in the settings and at a start alike."""
    s = seated(enabled=False)
    g, doors = s.g, "/api/harbour/doors"

    def started_with(**more: Any) -> Any:
        answer = g.http.post(doors, json={"door": "codex", "station": "watcher"} | more)
        assert answer.status_code == 200, answer.text
        (door,) = [d for d in s.doors() if d.id == answer.json()["id"]]
        said = effort_of(door.argv)
        assert g.http.post(f"{doors}/{door.id}/stop", json={}).status_code == 200
        return said

    def set_effort(word: str) -> None:
        config = settings_mod.load_settings(s.harbour.settings_path)
        config["doors"]["codex"]["effort"] = word
        settings_mod.save_settings(config, s.harbour.settings_path)

    assert started_with() == "medium"
    assert started_with(effort="  High ") == "high"
    assert started_with() == "medium"  # the one session's choice was its own
    set_effort("low")
    assert started_with() == "low"
    assert started_with(effort="high") == "high"
    assert started_with(effort="unset") is None
    set_effort("")
    assert started_with() == "medium"
    set_effort("unset")
    assert started_with() is None
    before = len(s.doors())
    for bad in ('high" --sandbox danger', "two words", "-c", "x=y", "h\u00efgh"):
        refused = g.http.post(doors, json={"door": "codex", "station": "watcher", "effort": bad})
        assert refused.status_code == 400, refused.text
        assert "one plain word" in refused.text
        config = settings_mod.load_settings(s.harbour.settings_path)
        config["doors"]["codex"]["effort"] = bad
        with pytest.raises(settings_mod.SettingsError, match="one plain word"):
            settings_mod.check_settings(config)
    assert len(s.doors()) == before


def test_a_directors_seat_is_started_with_the_doors_effort(seated):
    """A seat the director starts through the door takes the effort the settings hold
    when its session is started: medium where the owner wrote none."""
    for word, said in (("", "medium"), ("high", "high")):
        s = seated(enabled=True)
        s.grant()
        config = settings_mod.load_settings(s.harbour.settings_path)
        config["doors"]["codex"]["effort"] = word
        settings_mod.save_settings(config, s.harbour.settings_path)
        order = f"seat: {MODEL} as watcher for 20 samples via codex, within an hour"
        assert director.direct(s.g.world, order).startswith("Done")
        s.harbour.tend_seats()
        (door,) = s.doors()
        assert door.by == "the director" and effort_of(door.argv) == said
        s.close()


def test_the_harbours_page_offers_the_effort_and_says_what_it_is():
    """Where the door's settings are offered the effort is among them, with words that
    say what it is, that empty is medium and how to leave it to the program; and the
    form that starts one session has a field for that session's own."""
    client = Path(harbour_mod.__file__).resolve().parents[2] / "client"
    page = (client / "harbour.html").read_text(encoding="utf-8")
    words = (client / "harbour-words.js").read_text(encoding="utf-8")
    script = (client / "harbour.js").read_text(encoding="utf-8")
    assert 'data-set="doors.codex.effort"' in page and 'id="t-codex-effort"' in page
    (setting,) = [line for line in words.splitlines() if "doors.codex.effort" in line]
    for said in ("reason", "Empty: medium", "unset", "director's seats"):
        assert said in setting, said
    (one,) = [line for line in words.splitlines() if '"#t-codex-effort"' in line]
    assert "this one session" in one and "as in Settings" in one
    assert 'effort: $("t-codex-effort").value.trim()' in script


# ---------------------------------------------------------------------------
# No test finds a real program (the lead's ruling of 22 December 2026, 06:24 UTC)
# ---------------------------------------------------------------------------


def test_under_a_test_run_the_program_is_not_searched_for_on_the_path(tmp_path, monkeypatch):
    """A test that leaves the door's program unset must not have a real one found on the
    machine's PATH and asked its sign-in question (it happened once at the second door,
    on a machine that had that program installed). Under a test run the door does not
    search: here a program of the door's own name lies first on the PATH, and is found
    only when the test itself switches the search on. A program the test names is taken
    as before."""
    name = "codex.exe" if os.name == "nt" else "codex"
    there = tmp_path / "bin"
    there.mkdir()
    (there / name).write_bytes(b"")
    (there / name).chmod(0o755)
    monkeypatch.setenv("PATH", str(there))
    monkeypatch.delenv("FREESAIL_CODEX_EXECUTABLE", raising=False)
    assert codex.TEST_MARK in os.environ and not codex.searching()
    assert codex.executable("") is None
    assert codex.seat_refusal("") is not None
    assert codex.executable(str(there / name)) == os.path.abspath(there / name)
    # nor is the door's own variable read under a test run: where a machine sets it, it
    # names the person's real program (the lead's reader's first road round the guard)
    monkeypatch.setenv("PATH", str(tmp_path / "no-programs-here"))
    monkeypatch.setenv("FREESAIL_CODEX_EXECUTABLE", str(there / name))
    assert codex.executable("") is None and codex.seat_refusal("") is not None
    monkeypatch.setattr(codex, "SEARCH_UNDER_TEST", True)
    assert codex.executable("") == os.path.abspath(there / name)
    monkeypatch.delenv("FREESAIL_CODEX_EXECUTABLE")
    assert codex.executable("") is None
    monkeypatch.setenv("PATH", str(there))
    assert codex.executable("") == os.path.abspath(there / name)


# ---------------------------------------------------------------------------
# A model that left the game for good is sent no invitation (the lead's reader of
# 22 December 2026: the rule was asked only after the program had been started)
# ---------------------------------------------------------------------------


def test_a_model_that_left_this_game_for_good_is_sent_no_invitation_by_the_player(seated):
    """The player starts a session for a model that left for good at the consent
    question of this game: the game's one rule is asked before a launch is reserved,
    the refusal is the owner's to read, and no program is started."""
    s = seated(enabled=False)
    asked = s.g.bridge(MODEL, wait=0)
    assert "consent" in asked.call("readings", {}).lower()
    asked.call("opt_out", {"final": True, "reason": "Not this game."})
    r = s.g.http.post("/api/harbour/doors", json={"door": "codex", "station": "watcher"})
    assert r.status_code == 409, r.text
    assert "left for good at the consent question" in r.text
    assert "nothing has been sent to it" in r.text
    assert s.doors() == []
    with pytest.raises(DeskError, match="left for good at the consent question"):
        s.g.driver.desk.reserve_harbour_mcp("watcher", "", MODEL)
    # another model is reserved for as ever
    assert s.g.driver.desk.reserve_harbour_mcp("watcher", "", "another-made-up-model")


def test_a_directors_seat_for_a_model_that_left_for_good_starts_no_session(seated):
    """So for a seat the director asks for through the door: no session is started for
    the barred model, and the seat is not asked for twice."""
    from freesail.agents import harness as harness_mod

    s = seated(enabled=True)
    s.grant()
    order = f"seat: {MODEL} as watcher for 20 samples via codex, within an hour"
    # a seat held before the model left for good (the order is itself refused after, below)
    assert director.direct(s.g.world, order).startswith("Done")
    harness_mod.record_final_at_consent(
        s.g.world, "watcher", MODEL, "the opt_out tool", "Not this game."
    )
    s.harbour.tend_seats()
    s.harbour.tend_seats()
    assert s.doors() == []
    ((door, _number),) = s.harbour.seat_doors.values()
    assert door is None  # refused, and remembered so
    # and since the officer's reader's must (1 January 2027) the director's order for such a
    # model is refused where it is given, in the words of the game's one rule of seating: no
    # seat is held, so nothing is there to start
    assert director.direct(s.g.world, "unseat: watcher, it left for good").startswith("Done")
    refused = director.direct(s.g.world, order)
    assert "left for good" in refused and not refused.startswith("Done")
    assert not director_seats(s.g.world)
    s.harbour.tend_seats()
    assert s.doors() == []
