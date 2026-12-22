"""The second command-line agent's door (package 148, its second part; `agents/claude_cli.py`).

No test here starts the real program of any maker or reaches a network: the program is a
stand-in of the test's own, written as a script this platform starts by its path, which
answers the sign-in question and writes the lines of a session as the documentation gives
them. What the door asks of the real program is therefore proved only as far as the
documentation is right; what the door does with the program's own first report (admit the
seat, or refuse it in words) is proved here.
"""

from __future__ import annotations

import json
import os
import sys
import threading
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

import test_mcp_server as MS  # noqa: E402
from test_outside_door import LINE_WAIT_S, OTHER_DOORS_KEYS, write_stub  # noqa: E402

from freesail import settings as settings_mod  # noqa: E402
from freesail.agents import claude_cli, consent  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import NOT_ADMITTED_WORDS  # noqa: E402
from freesail.ui import harbour as harbour_mod  # noqa: E402

MODEL = "made-up-model-for-the-second-door"
OTHER_MODEL = "another-made-up-model"
# Values no part of the game may ever show: the stand-in's account of its sign-in carries
# them in every field but the three the door reads.
MARKS = {
    "email": "MARKED-ADDRESS-of-the-person@example.invalid",
    "orgName": "MARKED-ORGANISATION",
    "orgId": "MARKED-ORG-ID-0000",
    "configDirectory": "/MARKED/FOLDER/of/the/person",
    "projectsDirectory": "/MARKED/FOLDER/projects",
    "subscriptionType": "MARKED-PLAN",
    "storedLoginOrganizationUuid": "MARKED-UUID-1111",
}
OWN_SIGN_IN = {"loggedIn": True, "authMethod": "claude.ai", "apiProvider": "firstParty"}

GAME_TOOLS = ["mcp__freesail__get_brief", "mcp__freesail__stand_by", "mcp__freesail__opt_out"]


def first_report(**changed: Any) -> dict[str, Any]:
    """The program's first report of a session that is exactly what the door asks, with
    fields of its own that the door has no use for (marked: they are never to be shown)."""
    report = {
        "type": "system",
        "subtype": "init",
        "model": MODEL,
        "tools": list(GAME_TOOLS),
        "mcp_servers": [{"name": "freesail", "status": "connected"}],
        "plugins": [],
        "apiKeySource": "none",
        "cwd": "/MARKED/FOLDER/of/the/session",
        "session_id": "MARKED-SESSION-ID",
        "account": dict(MARKS),
    }
    report.update(changed)
    return {k: v for k, v in report.items() if v is not ...}


# The stand-in. It answers the sign-in question with the status it was written with, and
# as a session it writes down what it was started with (its arguments, the names of its
# variables with the door's own values, its folder and what the folder held, its opening
# words) where the test told it to, then the lines it was written with, and then holds.
STUB = """import json, os, sys, time
if sys.argv[1:3] == ["auth", "status"]:
    print(json.dumps({status!r}))
    raise SystemExit({code})
words = sys.stdin.read()
seen = os.environ.get("FREESAIL_TEST_SEEN")
if seen:
    with open(seen, "w", encoding="utf-8") as f:
        json.dump({{"argv": sys.argv[1:], "env": dict(os.environ), "cwd": os.getcwd(),
                   "held": sorted(os.listdir(".")), "words": words}}, f)
for line in {lines!r}:
    print(line, flush=True)
time.sleep(3600)
"""


def stub_program(tmp_path: Path, lines: list[Any], status: dict[str, Any] | None = None) -> str:
    status = dict(OWN_SIGN_IN | MARKS) if status is None else status
    written = [x if isinstance(x, str) else json.dumps(x) for x in lines]
    code = 0 if status.get("loggedIn") is True else 1
    return write_stub(
        tmp_path, "stub-second-agent", STUB.format(status=status, code=code, lines=written)
    )


@pytest.fixture(autouse=True)
def no_real_program(tmp_path, monkeypatch):
    """No test of this file can find, and so can never start, a real program of the
    door's name: the user's folder is the test's own and the PATH holds no programs. (A
    machine that has the real program installed would otherwise have it found by the
    door's own looking, in the test of a path that is not there.)"""
    home = tmp_path / "home-of-the-test"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setenv("PATH", str(tmp_path / "no-programs-here"))


class Started:
    """A game on a TestClient, the stand-in set as the door's program, and one session
    asked of the harbour; every door stopped at the end."""

    def __init__(self, tmp_path: Path, monkeypatch, lines: list[Any], status=None):
        self.tmp = tmp_path
        self.g = MS.Game(tmp_path)
        self.harbour = self.g.http.app.state.harbour
        self.harbour.settings_path = tmp_path / "settings.yaml"
        self.stub = stub_program(tmp_path, lines, status)
        config = settings_mod.load_settings(self.harbour.settings_path)
        config["doors"]["claude"] = {"model": MODEL, "executable": self.stub}
        settings_mod.save_settings(config, self.harbour.settings_path)
        self.seen_at = tmp_path / "seen.json"
        monkeypatch.setenv("FREESAIL_TEST_SEEN", str(self.seen_at))
        self.admitted = threading.Event()
        desk = self.g.driver.desk
        real = desk.admit_harbour_mcp

        def admit(launch: str) -> None:
            real(launch)
            self.admitted.set()

        monkeypatch.setattr(desk, "admit_harbour_mcp", admit)

    def start(self, **body: Any):
        return self.g.http.post(
            "/api/harbour/doors", json={"door": "claude", "station": "watcher"} | body
        )

    def door(self) -> harbour_mod.Door:
        (door,) = self.harbour.doors.values()
        return door

    def seen(self) -> dict[str, Any]:
        return json.loads(self.seen_at.read_text(encoding="utf-8"))

    def launch(self) -> str:
        servers = json.loads(value_after(self.seen()["argv"], "--mcp-config"))
        args = servers["mcpServers"]["freesail"]["args"]
        return next(a.split("=", 1)[1] for a in args if a.startswith("--harbour-mcp="))

    def read_out(self) -> list[str]:
        """The pane's lines once the session has ended and been read out."""
        door = self.door()
        door.proc.wait(timeout=LINE_WAIT_S)
        door._reader.join(LINE_WAIT_S)
        return door.output()[0]

    def close(self) -> None:
        self.harbour.close()


@pytest.fixture
def started(tmp_path, monkeypatch):
    made: list[Started] = []

    def make(lines: list[Any], status=None) -> Started:
        made.append(Started(tmp_path, monkeypatch, lines, status))
        return made[-1]

    yield make
    for s in made:
        s.close()


def value_after(argv: list[str], flag: str) -> str:
    (at,) = [i for i, a in enumerate(argv) if a == flag]
    return argv[at + 1]


# ---------------------------------------------------------------------------
# The command line, the environment, the program's place
# ---------------------------------------------------------------------------

# This test's own copy of what confines the seat, written out and not read from the code.
BARE = ["--print", "--verbose", "--no-session-persistence", "--strict-mcp-config"]
BARE.append("--disable-slash-commands")
VALUED = {
    "--output-format": "stream-json",
    "--input-format": "text",
    "--tools": "",
    "--setting-sources": "project",
    "--permission-mode": "dontAsk",
    "--permission-prompts": "none",
    "--allowedTools": "mcp__freesail__*",
    "--model": MODEL,
}
OTHER_AGENTS = ["Agent", "SendMessage", "ListAgents", "Workflow", "TaskStop", "RemoteTrigger"]
OTHER_AGENTS += ["CronCreate", "ScheduleWakeup", "Skill"]
SETTINGS = {
    "disableAllHooks": True,
    "forceLoginMethod": "claudeai",
    "switchModelsOnFlag": False,
    "crossSessionInbound": "refuse",
}


def test_the_command_line_holds_every_switch_that_confines_the_seat_and_one_tool_server():
    """The seat's command line as the door builds it: every confining switch (this
    test's own list), no built-in tool (the switch followed by an empty argument, itself
    an item), the tools by which an agent starts or messages another named besides, the
    four settings, and one tool server, the game's, started with this interpreter and
    given a limit a little over the bridge's own longest wait. The opening words are not
    on it. A name with spaces, quotes and dashes is one item of the bridge's arguments."""
    odd = 'second "officer" --model=x; rm'
    argv = claude_cli.seat_command(
        "prog", Path("/the/game"), "http://localhost:8000", odd, "the Bonne Citoyenne", MODEL,
        harbour_mcp="K",
    )  # fmt: skip
    assert argv[0] == "prog"
    for flag in BARE:
        assert argv.count(flag) == 1, flag
    for flag, value in VALUED.items():
        assert value_after(argv, flag) == value, flag
    denied = value_after(argv, "--disallowedTools").split(",")
    assert set(OTHER_AGENTS) <= set(denied) and {"Bash", "PowerShell", "Read", "Write"} <= set(
        denied
    )
    assert json.loads(value_after(argv, "--settings")) == SETTINGS
    servers = json.loads(value_after(argv, "--mcp-config"))
    assert list(servers) == ["mcpServers"] and list(servers["mcpServers"]) == ["freesail"]
    server = servers["mcpServers"]["freesail"]
    assert server["command"] == sys.executable and server["type"] == "stdio"
    assert server["args"][:2] == ["-m", "freesail.agents.mcp_server"]
    assert f"--station={odd}" in server["args"] and "--ship=the Bonne Citoyenne" in server["args"]
    assert f"--model-name={MODEL}" in server["args"] and "--harbour-mcp=K" in server["args"]
    assert f"--wait={M.WAIT_CEILING_MAX_S:g}" in server["args"]
    assert server["timeout"] == (M.WAIT_CEILING_MAX_S + 30) * 1000  # milliseconds
    assert server["env"]["PYTHONPATH"] == str(Path("/the/game"))
    assert not any("invitation" in a for a in argv)
    for bad in ("--bare", "--safe-mode", "--fallback-model", "--dangerously-skip-permissions"):
        assert bad not in argv, bad
    words = claude_cli.seat_words("K")
    assert words.startswith("This is an invitation, not an order.") and "ask_owner" in words


def test_the_seats_environment_holds_no_key_and_nothing_that_puts_it_elsewhere():
    """A seat's process is given what the harbour has, less every variable that could
    put the session on a key, another endpoint, another provider or another model, with
    the door's own few set. Everything else reaches it with its value."""
    gone = {
        "ANTHROPIC_API_KEY": "k",
        "ANTHROPIC_AUTH_TOKEN": "t",
        "ANTHROPIC_BASE_URL": "u",
        "ANTHROPIC_MODEL": "m",
        "ANTHROPIC_DEFAULT_SOMETHING_MODEL": "m",
        "ANTHROPIC_FOUNDRY_API_KEY": "k",
        "CLAUDE_CODE_USE_BEDROCK": "1",
        "CLAUDE_CODE_USE_VERTEX": "1",
        "CLAUDE_CODE_OAUTH_TOKEN": "t",
        "AWS_BEARER_TOKEN_BEDROCK": "t",
        "CLAUDE_CODE_MAX_TURNS": "3",
    }
    kept = {"PATH": "/bin", "FREESAIL_TEST_MARK": "kept", "CLAUDE_CONFIG_DIR": "/somewhere"}
    env = claude_cli.seat_env(gone | kept | {"DISABLE_AUTOUPDATER": "0"})
    assert not set(gone) & set(env)
    assert {k: env[k] for k in kept} == kept
    assert env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] == "1"
    assert env["CLAUDE_CODE_DISABLE_CLAUDE_MDS"] == "1"
    assert env["ENABLE_CLAUDEAI_MCP_SERVERS"] == "false"
    assert env["DISABLE_AUTOUPDATER"] == "1"
    assert env["CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS"] == "0"


def test_the_program_is_found_where_its_installer_puts_it_without_the_path(tmp_path, monkeypatch):
    """The maker's installer puts the program in a folder of the user's own and leaves
    the PATH alone (so on the owner's machine). The door looks there, after the path the
    owner set and before the PATH, and where it finds nothing says where it looked."""
    name = "claude.exe" if os.name == "nt" else "claude"
    home = tmp_path / "home"
    place = home / ".local" / "bin"
    place.mkdir(parents=True)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setenv("PATH", str(tmp_path / "nothing-here"))
    (place / name).write_bytes(b"")
    # under a test run the door does not search at all, whatever lies in its places:
    # only this test, which has made the user's folder and the PATH its own, switches
    # the search on
    assert claude_cli.TEST_MARK in os.environ and not claude_cli.searching()
    assert claude_cli.executable("") is None
    (place / name).unlink()
    monkeypatch.setattr(claude_cli, "SEARCH_UNDER_TEST", True)
    assert claude_cli.executable("") is None
    words = claude_cli.not_found_words("")
    assert str(place / name) in words and "on the PATH" in words and "Settings" in words
    (place / name).write_bytes(b"")
    assert claude_cli.executable("") == os.path.abspath(place / name)
    own = tmp_path / ("own-copy.exe" if os.name == "nt" else "own-copy")
    own.write_bytes(b"")
    assert claude_cli.executable(str(own)) == os.path.abspath(own)
    # a path the owner set is the only place looked in: a wrong one is said, and the
    # program in the installer's place is not started in its stead
    wrong = str(tmp_path / "not-there")
    assert claude_cli.executable(wrong) is None and claude_cli.places(wrong) == [wrong]
    assert wrong in claude_cli.not_found_words(wrong)


# ---------------------------------------------------------------------------
# The sign-in: three fields, and nothing else of it
# ---------------------------------------------------------------------------


def test_the_sign_in_is_the_players_own_subscription_or_the_seat_is_refused(tmp_path):
    """Signed in, by the subscription, with the maker's own service: None. Anything else
    is refused in words that name what is wrong and hold nothing else of the program's
    account of itself."""
    env = dict(os.environ)
    ok = stub_program(tmp_path / "a", [], None) if (tmp_path / "a").mkdir() is None else ""
    assert claude_cli.signed_in(ok, env) is None
    cases = {
        "b": ({"loggedIn": False} | MARKS, "Sign the Claude Code program in"),
        "c": (OWN_SIGN_IN | {"authMethod": "api_key"} | MARKS, "it says: api_key"),
        "d": (OWN_SIGN_IN | {"apiProvider": "bedrock"} | MARKS, "not by your own subscription"),
        "e": (OWN_SIGN_IN | {"authMethod": MARKS["email"]} | MARKS, "it says: another way"),
    }
    for folder, (status, part) in cases.items():
        (tmp_path / folder).mkdir()
        why = claude_cli.signed_in(stub_program(tmp_path / folder, [], status), env)
        assert why is not None and part in why, (folder, why)
        assert not any(mark in why for mark in MARKS.values()), why
    assert "did not answer" in claude_cli.signed_in(str(tmp_path / "no-such-program"), env)


# ---------------------------------------------------------------------------
# The first report read: admitted, or refused in words
# ---------------------------------------------------------------------------

REFUSALS = {
    "a tool that is not the game's": (
        {"tools": [*GAME_TOOLS, "Bash", "TodoWrite"]},
        "the session has tools that are not the game's (asked for: the game's own alone, each "
        "named mcp__freesail__...; found besides: Bash, TodoWrite)",
    ),
    "none of the game's tools": ({"tools": []}, "the session has none of the game's tools"),
    "the tools not reported": ({"tools": ...}, "did not report the session's tools"),
    "a second tool server": (
        {"mcp_servers": [{"name": "freesail", "status": "connected"}, {"name": "other"}]},
        "the session's tool servers are not the game's one server alone",
    ),
    "the game's server not connected": (
        {"mcp_servers": [{"name": "freesail", "status": "failed"}]},
        "the game's tool server is not connected (the program says: failed)",
    ),
    "an add-on": (
        {"plugins": [{"name": "some-add-on", "path": "/MARKED/FOLDER/x"}]},
        "the session loaded add-ons: some-add-on",
    ),
    "another model": (
        {"model": OTHER_MODEL},
        f"the model answering is {OTHER_MODEL}, and the model asked for is {MODEL}",
    ),
    "a key": ({"apiKeySource": "ANTHROPIC_API_KEY"}, "the session is on a key"),
}  # fmt: skip


def test_a_first_report_that_is_what_was_asked_admits_the_seat_and_shows_nothing_raw():
    """The watch reads the program's first report and admits the seat where it is exactly
    what was asked. What it shows the owner is its own words for the five things read;
    no line of the program's is shown as it came, and nothing else the report holds."""
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report()))
    assert watch.admitted and not watch.refusal
    assert shown[0] == (
        f"The program's first report of this session: the model answering: {MODEL}; its "
        "tools: 3 of the game's, 0 other; its tool servers: freesail (connected); its "
        "add-ons: none; a key's source: none."
    )
    assert shown[-1] == "It is what was asked: the seat is admitted to the game."
    assert "MARKED" not in "\n".join(shown)
    # a version that reports neither add-ons nor a key's source is said so, and admitted
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report(plugins=..., apiKeySource=...)))
    assert watch.admitted and "its add-ons: not reported by this version" in shown[0]


@pytest.mark.parametrize("what", list(REFUSALS))
def test_a_first_report_that_is_not_what_was_asked_refuses_the_seat_in_words(what):
    changed, words = REFUSALS[what]
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report(**changed)))
    assert not watch.admitted and words in watch.refusal
    assert "MARKED" not in watch.refusal + "\n".join(shown)
    if "Bash" in words:  # the whole list as reported, to paste back
        assert shown[-1] == (
            "Every tool the program reported for this session: mcp__freesail__get_brief, "
            "mcp__freesail__stand_by, mcp__freesail__opt_out, Bash, TodoWrite."
        )


def test_after_the_first_report_another_model_or_a_tool_not_the_games_ends_the_seat():
    """Consent is by the model's exact name, and the program can change the model in the
    middle of a session: a message written by another model, or the program's own word
    that it has fallen back to one, is a refusal; so is a call of a tool that is not the
    game's. A message of the model named and a call of the game's are shown in words."""

    def admitted() -> claude_cli.Watch:
        watch = claude_cli.Watch(MODEL)
        watch.line(json.dumps(first_report()))
        return watch

    watch = admitted()
    said = {"type": "assistant", "message": {"model": MODEL, "content": [
        {"type": "text", "text": "I will read the brief.  " + MARKS["email"]},
        {"type": "tool_use", "name": "mcp__freesail__get_brief", "input": {}},
    ]}}  # fmt: skip
    assert watch.line(json.dumps(said)) == [
        "model> I will read the brief. <an address>",
        "model calls get_brief",
    ]
    assert not watch.refusal
    watch = admitted()
    watch.line(json.dumps({"type": "assistant", "message": {"model": OTHER_MODEL, "content": []}}))
    assert f"a message was written by another model ({OTHER_MODEL})" in watch.refusal
    watch = admitted()
    watch.line(json.dumps({"type": "system", "subtype": "model_refusal_fallback",
                           "original_model": MODEL, "fallback_model": OTHER_MODEL}))  # fmt: skip
    assert f"the program switched the session to another model ({OTHER_MODEL})" in watch.refusal
    watch = admitted()
    watch.line(json.dumps({"type": "assistant", "message": {"model": MODEL, "content": [
        {"type": "tool_use", "name": "Bash", "input": {"command": "x"}}]}}))  # fmt: skip
    assert "the model called a tool that is not the game's (Bash)" in watch.refusal
    # a model that speaks before any first report is refused, and a line that is no
    # report of the program's is shown as its words, with an address blanked
    watch = claude_cli.Watch(MODEL)
    watch.line(json.dumps(said))
    assert "before the program had reported the session" in watch.refusal
    assert claude_cli.Watch(MODEL).line(f"Signed in as {MARKS['email']}") == [
        "program> Signed in as <an address>"
    ]


# ---------------------------------------------------------------------------
# Through the harbour, with the stand-in
# ---------------------------------------------------------------------------


def test_a_session_whose_first_report_is_as_asked_is_admitted_and_only_then_given_the_game(
    started, monkeypatch
):
    """From the harbour's page: the player's own program is started in an empty folder of
    its own, with its opening words on its standard input, without the keys of the
    game's other doors or its maker's own. The game gives the session's bridge nothing
    until the harbour has read the program's first report; then the bridge is given the
    consent conversation, as at any door."""
    for name in (*OTHER_DOORS_KEYS, "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK"):
        monkeypatch.setenv(name, "set-in-the-harbour")
    s = started([first_report()])
    r = s.start()
    assert r.status_code == 200, r.text
    assert s.admitted.wait(LINE_WAIT_S)
    seen = s.seen()
    assert seen["words"] == claude_cli.seat_words("a launch") and seen["held"] == []
    assert Path(seen["cwd"]).resolve() != harbour_mod.ROOT.resolve()
    for name in (*OTHER_DOORS_KEYS, "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK"):
        assert name not in seen["env"], name
    assert seen["env"]["ENABLE_CLAUDEAI_MCP_SERVERS"] == "false"
    assert value_after(seen["argv"], "--tools") == ""  # the empty argument arrived as one
    lines, _ = s.door().output()
    assert any(line.endswith("the seat is admitted to the game.") for line in lines)
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=s.launch())
    assert "consent" in b.call("get_brief", {}).lower() and b.phase == M.CONSENT
    assert "Claude Code session at the watcher" in s.g.http.get("/api/harbour/state").text
    # a second session for the same station is refused while this one holds it
    assert s.start().status_code == 409


def test_a_session_is_given_nothing_of_the_game_before_the_harbour_has_admitted_it(started):
    """The program has started and has reported nothing yet (or the harbour has not read
    it): its bridge asks for the station and is told to wait, in the game's own words,
    and is not stopped for good; no station and no consent question is given."""
    s = started([])  # a session that never reports
    assert s.start().status_code == 200
    door = s.door()
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=door.harbour_mcp)
    assert b.call("get_brief", {}) == NOT_ADMITTED_WORDS
    assert b.phase is None and not s.admitted.is_set()
    assert "watcher" not in s.g.world.agents and list((s.tmp / "consent").glob("*.md")) == []


@pytest.mark.parametrize("what", ["a tool that is not the game's", "another model", "an add-on"])
def test_a_session_whose_first_report_is_not_as_asked_is_refused_and_stopped(started, what):
    """The harbour says in the session's pane what the program reported beside what was
    asked, stops the session and gives its reservation up: the game gave it nothing, and
    the station is free for another start."""
    changed, words = REFUSALS[what]
    s = started([first_report(**changed)])
    assert s.start().status_code == 200
    launch = s.door().harbour_mcp
    lines = s.read_out()
    (refused,) = [x for x in lines if x.startswith("== The seat is refused")]
    assert words in refused and not s.admitted.is_set()
    assert s.door().stopped and not s.door().running
    s.harbour.tend_seats()  # the harbour's own tending gives the reservation up
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=launch)
    assert "No station is offered" in b.call("get_brief", {})
    assert "watcher" not in s.g.world.agents


def test_a_model_that_changes_in_the_middle_of_a_session_is_stood_down(started):
    """Admitted, seated in the consent conversation, and then the program's stream shows
    a message written by another model: the session is stopped, the pane says why, and
    what its bridge held at the game is released."""
    other = {"type": "assistant", "message": {"model": OTHER_MODEL, "content": []}}
    s = started([first_report(), other])
    assert s.start().status_code == 200
    lines = s.read_out()
    (refused,) = [x for x in lines if x.startswith("== The seat is refused")]
    assert f"a message was written by another model ({OTHER_MODEL})" in refused
    assert f"consent is kept for {MODEL} and for no other" in refused


def test_nothing_else_of_the_programs_account_of_its_sign_in_is_ever_shown(started, monkeypatch):
    """The program's account of its sign-in holds the person's address, an organisation's
    name and ids and folders of the machine. The door reads three fields of it. Here the
    stand-in's account carries marked values in every other field, and its first report
    carries marked values of its own: after a session has been started, admitted, seated
    for the consent question and stopped, no mark is in the session's pane, the harbour's
    state, the game's terminal lines, the game's log, a save, the consent record or the
    settings file."""
    said: list[str] = []
    monkeypatch.setattr("builtins.print", lambda *a, **k: said.append(" ".join(map(str, a))))
    s = started([first_report()])
    assert s.start().status_code == 200
    assert s.admitted.wait(LINE_WAIT_S)
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=s.launch())
    b.call("get_brief", {})
    b.call("opt_out", {"reason": "Enough."})
    state = s.g.http.get("/api/harbour/state").text
    door = s.door()
    pane = s.g.http.get(f"/api/harbour/doors/{door.id}").text
    door.stop()
    everything = [state, pane, "\n".join(door.output()[0]), "\n".join(s.g.said), "\n".join(said)]
    everything.append(json.dumps(s.g.world.save()))
    everything += [e.text for e in s.g.world.log]
    everything += [p.read_text(encoding="utf-8") for p in (s.tmp / "consent").glob("*.md")]
    everything.append(s.harbour.settings_path.read_text(encoding="utf-8"))
    for mark in MARKS.values():
        assert not any(mark in text for text in everything), mark
    assert not any("MARKED" in text for text in everything)


def test_the_door_refuses_in_words_before_anything_is_started(started, tmp_path):
    """Not signed in by the player's own subscription, no model named, the program not
    found: each is refused in words, and no session is started."""
    s = started([first_report()], status=OWN_SIGN_IN | {"authMethod": "api_key"} | MARKS)
    r = s.start()
    assert r.status_code == 400 and "not by your own subscription (it says: api_key)" in r.text
    assert not any(m in r.text for m in MARKS.values()) and s.harbour.doors == {}
    config = settings_mod.load_settings(s.harbour.settings_path)
    config["doors"]["claude"] = {"model": MODEL, "executable": str(tmp_path / "not-there")}
    settings_mod.save_settings(config, s.harbour.settings_path)
    r = s.start()
    assert r.status_code == 400 and "was not found. Looked for: " in r.text
    config["doors"]["claude"] = {"model": "", "executable": s.stub}
    settings_mod.save_settings(config, s.harbour.settings_path)
    r = s.start()
    assert r.status_code == 400 and "Enter the model's exact name" in r.text
    assert s.harbour.doors == {} and not s.seen_at.exists()
    assert consent.check(MODEL, s.tmp / "consent") is None


# ---------------------------------------------------------------------------
# For the player's own play: a warning where the game is served to other devices
# ---------------------------------------------------------------------------

WARNING = (
    "This game is served to other devices. A seat through this door is on your own "
    "subscription, for your own play: the other device is for you (a tablet of your own), "
    "and another person's questions to such a seat are outside what this door is for."
)


@pytest.mark.parametrize("host", ["0.0.0.0", "192.168.1.20", "the-machines-name", "::"])
def test_the_door_starts_with_a_warning_while_the_game_is_served_to_other_devices(started, host):
    """The owner's word: "The command-line door should start with a warning in the case
    given, for tablet use." A game served beyond the machine itself can be played from
    another device; the door starts there as anywhere, and says, on the page before the
    start and as the first line of the session's pane for as long as it runs, that the
    seat is on the player's own subscription for the player's own play."""
    s = started([first_report()])
    s.harbour.served_hosts = (host,)
    assert s.g.http.get("/api/harbour/state").json()["own_play_warning"] == WARNING
    assert s.start().status_code == 200
    assert s.admitted.wait(LINE_WAIT_S)
    lines, _ = s.door().output()
    assert lines[0] == f"== {WARNING} =="
    assert any(line.endswith("the seat is admitted to the game.") for line in lines)


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "::1"])
def test_a_game_served_to_this_machine_alone_has_the_door_and_no_warning(started, host):
    s = started([first_report()])
    s.harbour.served_hosts = (host,)
    assert s.g.http.get("/api/harbour/state").json()["own_play_warning"] == ""
    assert s.start().status_code == 200
    assert s.admitted.wait(LINE_WAIT_S)
    assert not any("served to other devices" in line for line in s.door().output()[0])


def test_the_server_tells_the_harbour_the_address_it_was_started_at(tmp_path):
    """The address is fixed at the server's start and given to the harbour there: a game
    started for other devices is known to be, and one started with nothing said is this
    machine's alone."""
    from freesail.ui.server import Driver, create_app

    made = create_app(Driver(MS.frigate_world()), hosts=("0.0.0.0",), saves_dir=tmp_path)
    assert made.state.harbour.served_beyond_this_machine()
    plain = create_app(Driver(MS.frigate_world()), saves_dir=tmp_path)
    assert not plain.state.harbour.served_beyond_this_machine()
