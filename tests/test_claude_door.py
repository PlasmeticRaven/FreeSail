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
import socket
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")
pytest.importorskip("fastapi")

import test_mcp_server as MS  # noqa: E402
from test_outside_door import HOLDING, LINE_WAIT_S, OTHER_DOORS_KEYS, write_stub  # noqa: E402

from freesail import settings as settings_mod  # noqa: E402
from freesail.agents import claude_cli, codex, consent  # noqa: E402
from freesail.agents import director as director_mod  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents.remote import NOT_ADMITTED_WORDS, DeskError  # noqa: E402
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
        "permissionMode": "dontAsk",
        "claude_code_version": "9.9.9-test",
        "skills": ["MARKED-skill-a", "MARKED-skill-b"],
        "slash_commands": [],
        "agents": ["MARKED-agent"],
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
# Three of its lines are not written but done: at WAIT it waits for the test's word (a
# file the test makes), at CHILD it starts a program of its own that the test gave it, at
# EXIT it ends of itself.
WAIT, CHILD, EXIT = "<<wait for the test>>", "<<start a child>>", "<<end>>"
# and three more: SHUT closes its output and runs on, FAIL ends with code 1, and a line
# that begins with ERR is written on its error output
SHUT, FAIL, ERR = "<<shut the output>>", "<<fail>>", "<<error output>>"
STUB = """import json, os, subprocess, sys, time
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
    if line == {wait!r}:
        for _ in range(6000):
            if os.path.exists(os.environ["FREESAIL_TEST_GO"]):
                break
            time.sleep(0.02)
    elif line == {child!r}:
        subprocess.Popen(
            [sys.executable, "-c", os.environ["FREESAIL_TEST_CHILD"]],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    elif line == {end!r}:
        raise SystemExit(0)
    elif line == {fail!r}:
        raise SystemExit(1)
    elif line == {shut!r}:
        sys.stdout.flush()
        os.close(1)
    elif line.startswith({err!r}):
        print(line[len({err!r}):], file=sys.stderr, flush=True)
    else:
        print(line, flush=True)
time.sleep(3600)
"""


def stub_program(tmp_path: Path, lines: list[Any], status: dict[str, Any] | None = None) -> str:
    status = dict(OWN_SIGN_IN | MARKS) if status is None else status
    written = [x if isinstance(x, str) else json.dumps(x) for x in lines]
    code = 0 if status.get("loggedIn") is True else 1
    return write_stub(
        tmp_path,
        "stub-second-agent",
        STUB.format(
            status=status,
            code=code,
            lines=written,
            wait=WAIT,
            child=CHILD,
            end=EXIT,
            fail=FAIL,
            shut=SHUT,
            err=ERR,
        ),  # fmt: skip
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
        self.go_at = tmp_path / "go"
        monkeypatch.setenv("FREESAIL_TEST_GO", str(self.go_at))
        self.stops: list[threading.Event] = []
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

    def go(self) -> None:
        """The stand-in's wait ended: it goes on to its next line."""
        self.go_at.write_text("go", encoding="utf-8")

    def hold_the_stop(self) -> threading.Event:
        """The door's stop held back until the test's end, so that what the game does at
        a refusal is seen while the session's process still runs. The event returned is
        set when the stop has been asked."""
        door, asked, let = self.door(), threading.Event(), threading.Event()
        real = door.stop

        def stop() -> None:
            asked.set()
            let.wait(LINE_WAIT_S)
            real()

        door.stop = stop  # type: ignore[method-assign]
        self.stops.append(let)
        return asked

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
        for let in self.stops:
            let.set()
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
    # the model's name is one item with its switch, so that no name is read as a switch;
    # one that begins with a dash is refused besides
    assert f"--model={MODEL}" in argv and "--model" not in argv
    with pytest.raises(ValueError, match="dash"):
        claude_cli.seat_command(
            "prog", Path("/g"), "http://localhost:8000", "watcher", "", "--dangerously-x"
        )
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
        # the eight the lead's reader found still passed on (22 December 2026)
        "CLAUDE_CODE_OAUTH_REFRESH_TOKEN": "t",
        "CLAUDE_CODE_API_KEY_FILE_DESCRIPTOR": "3",
        "CLAUDE_CODE_SUBAGENT_MODEL": "m",
        "CLAUDE_CODE_EXTRA_BODY": "{}",
        "CLAUDE_AUTO_BACKGROUND_TASKS": "1",
        "MCP_TOOL_TIMEOUT": "1",
        "NODE_OPTIONS": "--require x",
        "BUN_OPTIONS": "--preload x",
        "OPENAI_API_KEY": "k",
        # and the keys of the game's other doors
        "FREESAIL_API_KEY": "k",
        "OPENROUTER_API_KEY": "k",
        "CODEX_API_KEY": "k",
        "CLAUDE_SOMETHING_NOBODY_KNOWS": "1",
    }
    # kept of the program's own family: where the player's sign-in lies, and the shell
    # the program needs on Windows; and everything that is not the program's
    kept = {
        "PATH": "/bin",
        "FREESAIL_TEST_MARK": "kept",
        "CLAUDE_CONFIG_DIR": "/somewhere",
        "CLAUDE_CODE_GIT_BASH_PATH": "/a/shell",
        "NODE_EXTRA_CA_CERTS": "/a/file",
    }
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
    # where it looked is said without the person's own folder: a refusal is pasted back
    sep = "\\" if os.name == "nt" else "/"
    assert f"{name} in .local{sep}bin under your user's folder" in words
    assert "on the PATH" in words and "Settings" in words and str(tmp_path) not in words
    (place / name).write_bytes(b"")
    assert claude_cli.executable("") == os.path.abspath(place / name)
    own = tmp_path / ("own-copy.exe" if os.name == "nt" else "own-copy")
    own.write_bytes(b"")
    assert claude_cli.executable(str(own)) == os.path.abspath(own)
    # a path the owner set is the only place looked in: a wrong one is said, and the
    # program in the installer's place is not started in its stead
    wrong = str(tmp_path / "not-there")
    assert claude_cli.executable(wrong) is None
    assert claude_cli.places(wrong) == ["the path in Settings"]
    said = claude_cli.not_found_words(wrong)
    assert "Looked for: the path in Settings." in said and str(tmp_path) not in said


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
        "c": (
            OWN_SIGN_IN | {"authMethod": "api_key"} | MARKS,
            "not by your own subscription (the program says its sign-in is by: api_key)",
        ),
        # the right way of signing in with another service: said as that, and not as a
        # sign-in that is not the subscription's
        "d": (
            OWN_SIGN_IN | {"apiProvider": "bedrock"} | MARKS,
            "signed in by your subscription, but it says the service it would use is not "
            "its maker's own (the program says: bedrock)",
        ),
        "e": (OWN_SIGN_IN | {"authMethod": MARKS["email"]} | MARKS, "is by: another way"),
        # a word the documentation does not name is never shown, however plain it looks
        "f": (OWN_SIGN_IN | {"authMethod": "MARKED-KEY-abc123"} | MARKS, "is by: another way"),
        "g": (OWN_SIGN_IN | {"authMethod": "0f0f0f0f-1111-2222"} | MARKS, "is by: another way"),
        "h": (OWN_SIGN_IN | {"apiProvider": "MARKED-SERVICE"} | MARKS, "says: another service"),
    }
    for folder, (status, part) in cases.items():
        (tmp_path / folder).mkdir()
        why = claude_cli.signed_in(stub_program(tmp_path / folder, [], status), env)
        assert why is not None and part in why, (folder, why)
        assert not any(mark in why for mark in MARKS.values()), why
    assert "did not answer" in claude_cli.signed_in(str(tmp_path / "no-such-program"), env)
    # an answer nested too deep to be read is no sign-in, and raises nothing
    (tmp_path / "deep").mkdir()
    deep = write_stub(tmp_path / "deep", "stub-deep", "print('[' * 200000 + ']' * 200000)\n")
    assert "Sign the Claude Code program in" in claude_cli.signed_in(deep, env)


def test_nothing_of_the_sign_ins_answer_is_kept_in_the_doors_module(tmp_path):
    """After the sign-in has been asked, nothing the door's module holds (a name of the
    module, or anything kept on the function that asked) carries any of the answer but
    what the door itself wrote there before."""
    before = {name: repr(value) for name, value in vars(claude_cli).items()}
    assert claude_cli.signed_in(stub_program(tmp_path, [], None), dict(os.environ)) is None
    after = {name: repr(value) for name, value in vars(claude_cli).items()}
    assert set(after) == set(before)  # no name was added to keep it
    kept = "\n".join(after.values()) + repr(vars(claude_cli.signed_in))
    for mark in MARKS.values():
        assert mark not in kept, mark
    assert "MARKED" not in kept


# ---------------------------------------------------------------------------
# The first report read: admitted, or refused in words
# ---------------------------------------------------------------------------

# What each refusal ends with: what to do, in a sentence (this file's own copy).
DO_COPY = (
    "Nothing is wrong with your game: copy this pane to the project, which learns from it "
    "what your version of the program reports."
)
DO_NAME = (
    "If the model the program reports is the one you mean, enter that exact name as the "
    "door's model in Settings and start the seat again."
)
DO_SIGN_IN = (
    "Sign the program in with your own subscription and no key (its own login), look for a "
    "key in the program's own settings, and start the seat again."
)
DO_AGAIN = "Start the seat again; if it happens again, copy this pane to the project."
UNKNOWN = "in a shape the harbour does not know, or not at all"

REFUSALS = {
    "a tool that is not the game's": (
        {"tools": [*GAME_TOOLS, "Bash", "TodoWrite"]},
        "the session has tools that are not the game's (asked for: the game's own alone, by "
        "the names its bridge gives; found besides: Bash, TodoWrite)",
    ),
    # a tool of another server that took the game's prefix is not the game's
    "a tool under the game's prefix that the game does not have": (
        {"tools": [*GAME_TOOLS, "mcp__freesail__run_shell"]},
        "found besides: mcp__freesail__run_shell)",
    ),
    "none of the game's tools": ({"tools": []}, "the session has none of the game's tools"),
    "the tools not reported": ({"tools": ...}, f"gives `tools` {UNKNOWN}"),
    "a tool that is neither a name nor an object with one": (
        {"tools": [*GAME_TOOLS, 7]},
        f"gives `tools` {UNKNOWN}",
    ),
    "a second tool server": (
        {"mcp_servers": [{"name": "freesail", "status": "connected"}, {"name": "other"}]},
        "the session's tool servers are not the game's one server alone",
    ),
    "a tool server that is no object": (
        {"mcp_servers": ["other-server", {"name": "freesail", "status": "connected"}]},
        f"gives `mcp_servers` {UNKNOWN}",
    ),
    "the tool servers not reported": ({"mcp_servers": ...}, f"gives `mcp_servers` {UNKNOWN}"),
    "the game's server not connected": (
        {"mcp_servers": [{"name": "freesail", "status": "failed"}]},
        "the game's tool server is not connected (the program says: failed)",
    ),
    "errors of the tool servers": (
        {"mcp_server_errors": [{"name": "x", "error": "MARKED-ERROR"}]},
        "the program reports errors of its tool servers (`mcp_server_errors`)",
    ),
    "an add-on": (
        {"plugins": [{"name": "some-add-on", "path": "/MARKED/FOLDER/x"}]},
        "the session loaded add-ons that are not parts of the program itself: some-add-on",
    ),
    # the program's own built-in parts are admitted (below); an add-on of any other name
    # beside them refuses, and only it is named as the fault
    "an add-on of the player's beside the program's own": (
        {"plugins": [{"name": "cc-plugin-privacy"}, {"name": "my-own-add-on"}]},
        "the session loaded add-ons that are not parts of the program itself: my-own-add-on.",
    ),
    "an add-on whose name only holds the built-in form": (
        {"plugins": ["x-cc-plugin-privacy"]},
        "that are not parts of the program itself: x-cc-plugin-privacy",
    ),
    # the softer rule overturned (the lead's ruling of 22 December 2026): the add-ons
    # and the key's source must be reported, in a shape the door knows, and be right
    "the add-ons not reported": ({"plugins": ...}, f"gives `plugins` {UNKNOWN}"),
    "the add-ons null": ({"plugins": None}, f"gives `plugins` {UNKNOWN}"),
    "the add-ons as an object": (
        {"plugins": {"some-add-on": {"path": "/MARKED/FOLDER/x"}}},
        f"gives `plugins` {UNKNOWN}",
    ),
    "a key's source not reported": ({"apiKeySource": ...}, f"gives `apiKeySource` {UNKNOWN}"),
    "a key's source null": ({"apiKeySource": None}, f"gives `apiKeySource` {UNKNOWN}"),
    "a key's source that is no word": ({"apiKeySource": 0}, f"gives `apiKeySource` {UNKNOWN}"),
    "another model": (
        {"model": OTHER_MODEL},
        f"the model answering is {OTHER_MODEL}, and the model asked for is {MODEL}",
    ),
    # consent is by the exact name: not by its beginning, and not without the letters' size
    "the model's name with an ending more": (
        {"model": MODEL + "[1m]"},
        f"the model answering is {MODEL}[1m], and the model asked for is {MODEL}",
    ),
    "the model's name cut short": (
        {"model": MODEL[:-1]},
        f"the model answering is {MODEL[:-1]}, and the model asked for is {MODEL}",
    ),
    "the model's name in other letters": (
        {"model": MODEL.upper()},
        f"the model answering is {MODEL.upper()}, and the model asked for is {MODEL}",
    ),
    "the model not reported": ({"model": ...}, "the model answering is not reported"),
    "a key": (
        {"apiKeySource": "user"},
        "the session is on a key (the program says its source is: user)",
    ),
    # what the report names is shown only in known words: anything else may hold what is
    # the person's own, and is said as "another" or not shown
    "a key's source that holds a folder": (
        {"apiKeySource": "/home/MARKED-person/.key sk-x"},
        "the session is on a key (the program says its source is: another)",
    ),
    "a server's state that holds a name": (
        {"mcp_servers": [{"name": "freesail", "status": "failed: MARKED Jane at Acme"}]},
        "the game's tool server is not connected (the program says: another)",
    ),
    "a permission mode that is no word": (
        {"permissionMode": {"mode": "dontAsk", "folder": "/MARKED/FOLDER"}},
        f"gives `permissionMode` {UNKNOWN}",
    ),
    "a permission mode that holds a folder": (
        {"permissionMode": "/MARKED/FOLDER/mode"},
        "the session's permission mode is another, and the one asked for is dontAsk",
    ),
    # required since the owner's first start showed the field (22 December 2026)
    "the permission mode not reported": (
        {"permissionMode": ...},
        f"gives `permissionMode` {UNKNOWN}",
    ),
    "the permission mode null": ({"permissionMode": None}, f"gives `permissionMode` {UNKNOWN}"),
    "the permission mode under another name": (
        {"permissionMode": ..., "permission_mode": "bypassPermissions"},
        f"gives `permissionMode` {UNKNOWN}",
    ),
    "an add-on whose name holds a folder": (
        {"plugins": [{"name": "/MARKED/FOLDER/an add-on"}]},
        "that are not parts of the program itself: (a name the harbour does not show)",
    ),
    "a tool whose name holds a folder": (
        {"tools": [*GAME_TOOLS, "/MARKED/FOLDER/tool"]},
        "found besides: (a name the harbour does not show))",
    ),
    "a permission mode that was not asked": (
        {"permissionMode": "bypassPermissions"},
        "the session's permission mode is bypassPermissions, and the one asked for is dontAsk",
    ),
}  # fmt: skip
ENDINGS = {what: DO_SIGN_IN for what, (_, words) in REFUSALS.items() if "is on a key" in words} | {
    what: DO_NAME for what in REFUSALS if "model" in what and what != "the model not reported"
}


def test_a_first_report_that_is_what_was_asked_admits_the_seat_and_shows_nothing_raw():
    """The watch reads the program's first report and admits the seat where it is exactly
    what was asked. What it shows the owner is its own words for what it read; no line of
    the program's is shown as it came, and nothing else the report holds."""
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report()))
    assert watch.admitted and not watch.refusal
    assert shown[0] == (
        "The program's first report of this session: the program's version: 9.9.9-test; "
        f"the model answering: {MODEL}; its tools: 3 of the game's, 0 other; its tool "
        "servers: freesail (connected); its add-ons: none; a key's source: none; its "
        "permission mode: dontAsk; its skills: 2; its slash commands: 0; its agents: 1."
    )
    assert shown[1] == ASKED_NOT_PROVED
    assert shown[-1] == "It is what was asked: the seat is admitted to the game."
    assert "MARKED" not in "\n".join(shown)
    # a report without the program's own number is said so and admitted on the rest:
    # nothing of the seat's confinement is read from it
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report(claude_code_version=...)))
    assert watch.admitted
    assert "the program's version: not reported" in shown[0]
    # a version that is no plain short word is not shown
    for odd in ("1.0 MARKED for a person", "sk" + "-ant-MARKED12345", "v-MARKED"):
        watch = claude_cli.Watch(MODEL)
        shown = watch.line(json.dumps(first_report(claude_code_version=odd)))
        assert watch.admitted and "the program's version: not reported" in shown[0]


# The seven add-ons the program's version 2.1.355 reported at the owner's supervised
# start of 22 December 2026, as the pane gave them.
SEVEN = [
    "cc-plugin-agents-md",
    "cc-plugin-telemetry",
    "cc-plugin-privacy",
    "cc-plugin-plugin-authoring",
    "cc-plugin-flag-gate",
    "cc-plugin-flag",
    "cc-plugin-verbs",
]
# This file's own copy of what the pane says of what the door asks and cannot prove,
# and of the program's own parts.
ASKED_NOT_PROVED = (
    "The program reads its own configuration and its sign-in as it always does. The door "
    "has asked it to leave out your settings, memory and instruction files, to run no "
    "hooks, to refuse a flagged request in place of switching the model, and to take no "
    "messages from your other sessions; its report does not show whether it did, so the "
    "door cannot prove it."
)
BUILT_IN_WORDS = (
    "By their names, those add-ons are the program's own built-in parts, which the door "
    "cannot start the program without and does not govern. (The door knows them by the "
    "name alone: an add-on of your own under such a name would be listed with them.)"
)


@pytest.mark.parametrize("shape", ["names", "objects with a name and a path"])
def test_the_programs_own_built_in_parts_are_admitted_and_said_as_what_they_are(shape):
    """The owner's supervised start: the program's version reported seven add-ons, all
    named as its own built-in parts, and the door refused every player on that version.
    The lead's ruling on the owner's word: a seat is admitted with the program's own
    parts loaded (every name of the built-in form), listed by name in the pane with
    plain words that they are the program's, which the door cannot start without and
    does not govern. Nothing else is loosened: the same report with a tool of another's,
    a key, or another model still refuses."""
    plugins: list[Any] = list(SEVEN)
    if shape != "names":
        plugins = [{"name": n, "path": f"/MARKED/FOLDER/{n}"} for n in SEVEN]
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report(plugins=plugins)))
    assert watch.admitted and not watch.refusal
    assert f"its add-ons: {', '.join(SEVEN)}; a key's source: none" in shown[0]
    # what kind of place the report gives for each is said, and never the place
    places = "7 none" if shape == "names" else "7 a folder"
    assert shown[1] == f"{BUILT_IN_WORDS} The place the report gives for each: {places}."
    assert shown[2] == ASKED_NOT_PROVED
    assert shown[-1] == "It is what was asked: the seat is admitted to the game."
    assert "MARKED" not in "\n".join(shown)
    for still in (
        {"tools": [*GAME_TOOLS, "Bash"]},
        {"apiKeySource": "user"},
        {"model": OTHER_MODEL},
    ):
        watch = claude_cli.Watch(MODEL)
        watch.line(json.dumps(first_report(plugins=plugins, **still)))
        assert watch.refusal and not watch.admitted, still


def test_the_pane_says_what_kind_of_place_each_built_in_part_is_given_and_never_the_place():
    """The report gives a place beside each add-on's name. The pane says only its kind:
    none, a word, or a folder (so that an add-on of the player's own under a built-in
    name, which lies in a folder of the player's, can be told from the program's)."""
    plugins = [
        "cc-plugin-verbs",
        {"name": "cc-plugin-privacy", "path": "builtin"},
        {"name": "cc-plugin-flag", "path": None},
        {"name": "cc-plugin-janes-own", "path": "C:\\Users\\MARKED\\add-ons\\janes"},
        {"name": "cc-plugin-agents-md", "path": "/MARKED/FOLDER/agents-md"},
    ]
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report(plugins=plugins)))
    assert watch.admitted
    assert shown[1].endswith("The place the report gives for each: 2 none, 1 a word, 2 a folder.")
    assert "MARKED" not in "\n".join(shown)


def test_the_stops_account_claims_nothing_it_does_not_know():
    """The door's account of what a session started, when its program has ended. On
    Windows it is the job's own count: tried here with a made job (the platform's part
    is its three answers), since no test catches an account that says none is left when
    some is. It says how many could not be ended where some could not; where the
    platform will not say, it says that, and does not say "none is left" or "held no
    job"; and it says what it cannot see. Elsewhere, of the group."""

    class MadeJob:
        handle = object()

        def __init__(self, answers: list[tuple[int, int] | None]):
            self.answers, self.did = list(answers), []

        def account(self):
            return self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]

        def terminate(self) -> None:
            self.did.append("terminate")

        def end(self) -> None:
            self.did.append("end")

    unseen = (
        "(A program that left the job of itself, or was started before the job held it, is "
        "not seen.) =="
    )
    clean = MadeJob([(4, 0)])
    said = harbour_mod.job_account(clean, 0.0)
    assert "4 were started in it" in said and "None is left running. " in said
    assert said.endswith(unseen) and "still ran" not in said and clean.did == ["end"]
    ended = MadeJob([(5, 2), (5, 0)])
    said = harbour_mod.job_account(ended, 0.0)
    assert "2 of them still ran after the program had ended, and the harbour ended them." in said
    assert "None is left running. " in said and ended.did == ["terminate", "end"]
    stuck = MadeJob([(5, 2), (5, 2)])
    said = harbour_mod.job_account(stuck, 0.0)
    assert "2 could not be ended and still run: end them in the Task Manager" in said
    assert "None is left" not in said
    mute = MadeJob([None])
    said = harbour_mod.job_account(mute, 0.0)
    assert "the platform would not say how many it held:" in said
    assert "None is left" not in said and "held no job" not in said and mute.did == ["end"]
    mute_after = MadeJob([(5, 2), None])
    said = harbour_mod.job_account(mute_after, 0.0)
    assert "would not say how many it held after it was ended" in said
    assert "None is left" not in said and "could not be ended" not in said
    assert "held no job" in harbour_mod.job_account(None, 0.0)
    # the group's account, elsewhere
    assert "none of it is left running" in harbour_mod.group_account(False, False)
    left = harbour_mod.group_account(True, True)
    assert "some of it could not be ended and is still running" in left
    assert "none of it is left" not in left
    assert "what was left of it was ended by the harbour; none of it is left running" in (
        harbour_mod.group_account(True, False)
    )


def test_the_programs_own_tool_that_ends_the_conversation_is_allowed_and_no_other():
    """The program may list one tool of its own though its built-in tools are asked off,
    where a tool server remains (its documentation says so): it can only end the
    conversation. It is allowed in the report and said as what it is, and a call of it
    is shown and is no refusal. Any other tool that is not the game's refuses as before,
    beside it too."""
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report(tools=[*GAME_TOOLS, "EndConversation"])))
    assert watch.admitted and not watch.refusal
    assert (
        "its tools: 3 of the game's, 0 other (and the program's own EndConversation, which "
        "can only end the conversation); its tool servers"
    ) in shown[0]
    said = watch.line(message(MODEL, {"type": "tool_use", "name": "EndConversation", "input": {}}))
    assert said == ["model calls EndConversation (the program's own: it ends the conversation)"]
    assert watch.admitted and not watch.refusal
    watch = claude_cli.Watch(MODEL)
    watch.line(json.dumps(first_report(tools=[*GAME_TOOLS, "EndConversation", "Bash"])))
    assert not watch.admitted and "found besides: Bash)" in watch.refusal
    for odd in ("endconversation", "EndConversation2", "mcp__other__EndConversation"):
        watch = claude_cli.Watch(MODEL)
        watch.line(json.dumps(first_report(tools=[*GAME_TOOLS, odd])))
        assert not watch.admitted and f"found besides: {odd})" in watch.refusal
    # under another type of call it is not the program's plain tool, and refuses
    watch = admitted_watch()
    watch.line(message(MODEL, {"type": "server_tool_use", "name": "EndConversation"}))
    assert watch.refusal


def test_the_games_tools_are_the_bridges_own_list_of_names(tmp_path):
    """What the watch counts as the game's tools is what the bridge of a session the
    harbour started lists, name for name, each under the server's prefix: the bridge is
    asked here as a client asks it, and the door's list is the same."""
    g = MS.Game(tmp_path)

    async def script(c):
        return [t.name for t in (await c.list_tools()).tools]

    listed = MS.session(g.bridge(MODEL, harbour_mcp="a-launch-key"), script)
    assert listed == M.offered_names(launched=True, harbour=True)
    assert claude_cli.game_tools() == {"mcp__freesail__" + name for name in listed}
    assert set(GAME_TOOLS) <= claude_cli.game_tools()
    assert "mcp__freesail__run_shell" not in claude_cli.game_tools()
    # and a bridge the harbour did not start lists neither of the two tools of such a seat
    plain = MS.session(g.bridge(MODEL), script)
    assert plain == M.offered_names(launched=False, harbour=False)
    assert "get_brief" not in plain and "ask_owner" not in plain
    # and at the director's station what its bridge lists is what the watch is given for it: its
    # own two tools among them, and none of what only a man aboard has
    d = director_bridge(g, harbour_mcp="a-launch-key")
    listed = MS.session(d, script)
    assert claude_cli.game_tools("director") == {"mcp__freesail__" + name for name in listed}
    assert {"world_order", "truth"} <= set(listed) and "ship_view" not in listed
    for station in ("", "captain", "watcher"):
        theirs = claude_cli.game_tools(station)
        assert theirs == claude_cli.game_tools() and "mcp__freesail__truth" not in theirs


@pytest.mark.parametrize("what", list(REFUSALS))
def test_a_first_report_that_is_not_what_was_asked_refuses_the_seat_in_words(what):
    """Each thing the report must show, wrong or absent or in a shape the door does not
    know: refused, in words that say what was found beside what was asked and end with
    what to do. And the refusal is final: a second report, exactly as asked, admits
    nothing and is not read."""
    changed, words = REFUSALS[what]
    watch = claude_cli.Watch(MODEL)
    shown = watch.line(json.dumps(first_report(**changed)))
    assert not watch.admitted and words in watch.refusal
    assert watch.refusal.endswith(". " + ENDINGS.get(what, DO_COPY)), watch.refusal
    assert "MARKED" not in watch.refusal + "\n".join(shown)
    if "Bash" in words:  # the whole list as reported, to paste back
        assert shown[-1] == (
            "Every tool the program reported for this session: mcp__freesail__get_brief, "
            "mcp__freesail__stand_by, mcp__freesail__opt_out, Bash, TodoWrite."
        )
    refused = watch.refusal
    assert watch.line(json.dumps(first_report())) == []
    assert not watch.admitted and watch.refusal == refused


def admitted_watch() -> claude_cli.Watch:
    watch = claude_cli.Watch(MODEL)
    watch.line(json.dumps(first_report()))
    assert watch.admitted
    return watch


def message(model: Any, *content: Any) -> str:
    return json.dumps({"type": "assistant", "message": {"model": model, "content": list(content)}})


def test_after_the_first_report_another_model_or_a_tool_not_the_games_ends_the_seat():
    """Consent is by the model's exact name, and the program can change the model in the
    middle of a session: a message written by another model, or the program's own word
    that it has fallen back to one, is a refusal; so is a call of a tool that is not the
    game's. A message of the model named and a call of the game's are shown in words."""
    watch = admitted_watch()
    said = message(
        MODEL,
        {"type": "text", "text": "I will read the brief.  " + MARKS["email"]},
        {"type": "tool_use", "name": "mcp__freesail__get_brief", "input": {}},
    )
    assert watch.line(said) == [
        "model> I will read the brief. <an address>",
        "model calls get_brief",
    ]
    assert not watch.refusal and watch.admitted
    watch = admitted_watch()
    watch.line(message(OTHER_MODEL))
    assert f"a message was written by another model ({OTHER_MODEL})" in watch.refusal
    assert watch.refusal.endswith(DO_AGAIN) and not watch.admitted
    watch = admitted_watch()
    watch.line(json.dumps({"type": "system", "subtype": "model_refusal_fallback",
                           "original_model": MODEL, "fallback_model": OTHER_MODEL}))  # fmt: skip
    assert f"the program switched the session to another model ({OTHER_MODEL})" in watch.refusal
    hidden = "(a name the harbour does not show)"
    for tool, shown in (
        ("Bash", "Bash"),
        ("mcp__freesail__run_shell", "mcp__freesail__run_shell"),
        ("mcp__other__get_brief", "mcp__other__get_brief"),
        (7, hidden),
        ("/MARKED/FOLDER/a tool", hidden),
    ):
        watch = admitted_watch()
        watch.line(message(MODEL, {"type": "tool_use", "name": tool, "input": {"command": "x"}}))
        assert f"the model called a tool that is not the game's ({shown})" in watch.refusal
        assert watch.refusal.endswith(DO_COPY) and "MARKED" not in watch.refusal
    # a call is a call however the program types it: a tool of the service's own, or of
    # another server, is not passed over, under the model's name or the placeholder's,
    # and not where it bears the name of one of the game's
    for kind in ("server_tool_use", "mcp_tool_use"):
        for name in ("web_search", "mcp__freesail__get_brief"):
            for writer in (MODEL, "<synthetic>"):
                watch = admitted_watch()
                assert watch.line(message(writer, {"type": kind, "name": name})) == []
                assert watch.refusal and not watch.admitted, (kind, name, writer)
    # a message that names no writer is nobody's: consent is by the exact name
    watch = admitted_watch()
    unnamed = {"type": "assistant", "message": {"content": [{"type": "text", "text": "Words."}]}}
    assert watch.line(json.dumps(unnamed)) == []
    assert "a message was written that names no model as its writer" in watch.refusal
    # a model that speaks before any first report is refused, and a right report after
    # that admits nothing
    watch = claude_cli.Watch(MODEL)
    watch.line(said)
    assert "before the program had reported the session" in watch.refusal
    assert watch.line(json.dumps(first_report())) == [] and not watch.admitted
    # a second report that is not as asked, after a first that was: refused
    watch = admitted_watch()
    watch.line(json.dumps(first_report(tools=[*GAME_TOOLS, "Bash"])))
    assert not watch.admitted and "tools that are not the game's" in watch.refusal


def test_a_message_under_a_name_that_differs_by_its_ending_says_both_names():
    """The name in the first report and the name on a message may differ by an ending
    (the lead's reader's inference; only the real program can show it). The rule stays
    the exact name; the refusal shows both and says that they differ so, and what to do."""
    for other in (MODEL + "[1m]", MODEL[:-3], MODEL.upper()):
        watch = admitted_watch()
        assert watch.line(message(other, {"type": "text", "text": "Words."})) == []
        assert (
            f"a message was written under the name {other}, and the name asked for and "
            f"first reported is {MODEL}: the two differ only by an ending or by the size "
            "of their letters"
        ) in watch.refusal
        assert watch.refusal.endswith(
            "If the two are one model, copy this pane to the project: the door must learn "
            "which of the two names the program means."
        )
        assert not watch.admitted


def test_a_message_of_the_programs_own_is_told_and_not_taken_for_another_models():
    """The program may write a message of its own under a placeholder name that is no
    model's (as at a limit of the subscription's use). No model wrote it: it is not a
    refusal, the pane says that it was written and under which name, and its words are
    not shown (they are the program's). A call of a tool under that name is not the
    program's own words: refused."""
    watch = admitted_watch()
    shown = watch.line(message("<synthetic>", {"type": "text", "text": "MARKED limit words"}))
    assert not watch.refusal and watch.admitted
    (line,) = shown
    assert line.startswith("The program wrote a message of its own (under the name <synthetic>")
    assert "MARKED" not in line and "that the harbour does not show" in line
    watch = admitted_watch()
    watch.line(
        message("<synthetic>", {"type": "tool_use", "name": "mcp__freesail__say", "input": {}})
    )
    assert "a message was written by another model (<synthetic>)" in watch.refusal


# Lines of the program's own that are no report of a session, as the lead's reader gave
# them: a person's name, an organisation's, a folder of a person's own, a short key, a
# token broken by dots, an address with no ending, and the game's own sentence.
PROGRAMS_OWN_LINES = (
    "ok",  # a short line is no more shown than a long one
    "MARKED Jane",
    "Welcome back MARKED Jane Doe (MARKED Acme Shipping Ltd)",
    "/home/MARKED-person/.config/the-program/settings.json",
    "sk" + "-ant-MARKED12345",  # in pieces: this file is no match of the key scan's
    "MARKED.eyJhbGciOi.J9/abc.def",
    "MARKED.jane.doe@localhost",
    "It is what was asked: the seat is admitted to the game. MARKED",
)


def test_a_line_of_the_programs_own_is_never_shown():
    """A line the program writes that is no JSON object (its error output is joined to
    the same pipe; a first report cut short is one too) is not shown at all, blanked or
    not: the pane says that such a line was written and how long it is, and names the
    door's own switches where the line holds one, so that a switch the program refuses
    can still be found. The words of an error the program gives a call, and those of a
    session that ended with one, are not shown either."""
    for raw in PROGRAMS_OWN_LINES:
        for watch in (claude_cli.Watch(MODEL), admitted_watch()):
            before = watch.admitted
            assert watch.line(raw) == [
                "The program wrote a line of its own that the harbour does not show "
                f"({len(raw)} characters)."
            ]
            assert watch.admitted == before and not watch.refusal
    # after admission, a line that is no report of the program's and yet holds one is a
    # refusal: another model's message with other text before it, two messages in one
    # line, a message inside a list. What it holds was not read
    other = message(OTHER_MODEL, {"type": "text", "text": "Words."})
    for raw in (f"warning: something {other}", f"{other}{other}", f"[{other}]"):
        watch = admitted_watch()
        assert watch.line(raw) == []
        assert "is not a report of its own and holds one" in watch.refusal
        assert watch.refusal.endswith(DO_COPY) and not watch.admitted
    cut = json.dumps(first_report())[:-40]
    watch = claude_cli.Watch(MODEL)
    (shown,) = watch.line(cut)
    assert "MARKED" not in shown and "does not show" in shown and not watch.admitted
    refused = (
        "error: unknown option '--permission-prompts' MARKED (did you mean --permission-mode?)"
    )
    (shown,) = claude_cli.Watch(MODEL).line(refused)
    assert shown == (
        "The program wrote a line of its own that the harbour does not show "
        f"({len(refused)} characters); it names the door's own --permission-mode, "
        "--permission-prompts."
    )
    watch = admitted_watch()
    error = {"type": "tool_result", "is_error": True, "content": "MARKED organisation's words"}
    (shown,) = watch.line(json.dumps({"type": "user", "message": {"content": [error]}}))
    assert shown.startswith("A call of the game's was answered with an error, in words that")
    assert "MARKED" not in shown and not watch.refusal
    odd = {"type": "result", "subtype": "error-MARKED-Jane", "is_error": True, "result": "x"}
    *_, shown = admitted_watch().line(json.dumps(odd))
    assert shown.startswith("The session ended with an error (ended), in words")
    ended = {"type": "result", "subtype": "error_during_execution", "is_error": True}
    *_, shown = watch.line(json.dumps(ended | {"result": "MARKED words of the program"}))
    assert shown.startswith("The session ended with an error (error_during_execution), in words")
    assert "MARKED" not in shown
    # an error before any message of the model's: the pane says what a player can act on
    # (the program's maker has said a later version will run such a session without the
    # subscription's sign-in); after the model has spoken, it does not say so
    early = claude_cli.Watch(MODEL)
    early.line(json.dumps(first_report()))
    first, last = early.line(json.dumps(ended | {"result": "MARKED"}))
    # four things it may be, and none called the likeliest: a limit looks the same
    assert first == (
        "No message of the model's came before the session ended. It may be a limit of "
        "your subscription's use, a model's name the program does not take, no connection, "
        "or a version that runs a session of this kind without your sign-in (its maker has "
        "said a later version will, and this door then cannot seat a model). Run the "
        "program yourself in a terminal to see what it says, and tell the project its version."
    )
    spoken = admitted_watch()
    spoken.line(message(MODEL, {"type": "text", "text": "Words."}))
    assert len(spoken.line(json.dumps(ended | {"result": "MARKED"}))) == 1
    # a session that ends well, with another model named in its account of its use: told
    done = {"type": "result", "subtype": "success", "modelUsage": {MODEL: {}, OTHER_MODEL: {}}}
    told, last = watch.line(json.dumps(done))
    assert f"names another model in its use ({OTHER_MODEL})" in told and not watch.refusal
    assert last == "The session ended (success)."


UNREADABLE = {
    "a message whose content is a number": json.dumps(
        {"type": "assistant", "message": {"model": MODEL, "content": 7}}
    ),
    "a message that is no object": json.dumps({"type": "assistant", "message": [1, 2]}),
    "a line nested too deep to be read": '{"type": "assistant", "message": '
    + "[" * 200000
    + "]" * 200000
    + "}",
}


@pytest.mark.parametrize("what", list(UNREADABLE))
def test_a_line_the_watch_cannot_read_refuses_the_seat(what):
    """The watch fails shut: a line it cannot read, whatever went wrong in the reading,
    raises nothing and is a refusal in words, before admission and after it; a message
    by another model that follows is then not waited for."""
    for watch in (claude_cli.Watch(MODEL), admitted_watch()):
        if not watch.reported and "nested" not in what:
            continue  # a message before any report is refused as that
        assert watch.line(UNREADABLE[what]) == []
        assert not watch.admitted
        assert watch.refusal == (f"the program wrote a line the harbour could not read. {DO_COPY}")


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


def director_bridge(g, **kw: Any):
    """A bridge asking for the director's station, as `--station director` starts one."""
    client = MS.GameClient("http://localhost:8000", "director", http=g.http)
    return M.Bridge(client, MODEL, wait=0, **kw)


def test_a_session_at_the_directors_station_is_judged_by_the_directors_own_tools(started):
    """The owner, 23 December: "the director seat is refused by the presence of the director
    tools". Its first report names every tool its own bridge lists, `world_order` and `truth` among
    them, and it is admitted and given the consent conversation."""
    names = M.offered_names(launched=True, harbour=True, director=True)
    s = started([first_report(tools=["mcp__freesail__" + name for name in names])])
    director_mod.set_brief(s.g.world, "quiet-passage", source="the test")
    assert s.start(station="Director").status_code == 200
    assert s.admitted.wait(LINE_WAIT_S), s.door().output()[0]
    lines, _ = s.door().output()
    assert any(line.endswith("the seat is admitted to the game.") for line in lines)
    b = director_bridge(s.g, harbour_mcp=s.launch())
    assert "consent" in b.call("get_brief", {}).lower() and b.phase == M.CONSENT


@pytest.mark.parametrize(
    "station, added, named",
    [
        ("watcher", "mcp__freesail__world_order", "world_order"),
        ("watcher", "mcp__freesail__truth", "truth"),
        ("director", "mcp__freesail__run_shell", "run_shell"),
    ],
)
def test_a_tool_of_another_station_or_of_none_still_refuses_the_seat(
    started, station, added, named
):
    """The director's tools are the game's at the director's station alone, and no other tool is
    let in there."""
    tools = sorted(claude_cli.game_tools(station) | {added})
    s = started([first_report(tools=tools)])
    director_mod.set_brief(s.g.world, "quiet-passage", source="the test")
    assert s.start(station=station).status_code == 200
    (refused,) = [x for x in s.read_out() if x.startswith("== The seat is refused")]
    assert "tools that are not the game's" in refused and named in refused
    assert not s.admitted.is_set()


def mr_fox_comes_aboard_as_director(world) -> None:
    """The world orders that make a person and bind the director's station to him."""
    said = director_mod.direct(world, 'person: make "Mr Fox", a pilot, aboard', by="the test")
    assert said.startswith("Done: Mr Fox, pilot"), said
    said = director_mod.direct(
        world, 'person: "Mr Fox" comes aboard as director [reason: the test]', by="the test"
    )
    assert said.startswith("Done: the director's station bound to him"), said


def test_a_name_that_resolves_to_the_directors_station_is_judged_as_the_director(started):
    """The door's reader, on 8fa45ef6: after the world order that brings a person aboard
    as director, a seat started for that person's name was judged by a ship's list,
    admitted, given a ship's tools by its bridge and the director's brief by the desk.
    The harbour now gives the watch and the bridge the one name the desk bound the
    launch to: a first report of the director's own tools is admitted, the session's
    pane and its bridge's command line name the director's station, and the consent
    conversation comes first as at any seat."""
    names = M.offered_names(launched=True, harbour=True, director=True)
    s = started([first_report(tools=["mcp__freesail__" + name for name in names])])
    director_mod.set_brief(s.g.world, "quiet-passage", source="the test")
    mr_fox_comes_aboard_as_director(s.g.world)
    r = s.start(station="Mr Fox")
    assert r.status_code == 200, r.text
    assert s.admitted.wait(LINE_WAIT_S), s.door().output()[0]
    assert s.door().station == "director"
    config = json.loads(value_after(s.seen()["argv"], "--mcp-config"))
    assert "--station=director" in config["mcpServers"]["freesail"]["args"]
    b = director_bridge(s.g, harbour_mcp=s.launch())
    assert "consent" in b.call("get_brief", {}).lower() and b.phase == M.CONSENT


def test_a_name_that_resolves_to_the_directors_station_is_refused_a_ships_tools(started):
    """And the other way: the same seat reporting a ship's station's tools (`ship_view`
    among them, which the director has not) is refused, where it was admitted."""
    s = started([first_report(tools=sorted(claude_cli.game_tools("watcher")))])
    director_mod.set_brief(s.g.world, "quiet-passage", source="the test")
    mr_fox_comes_aboard_as_director(s.g.world)
    assert s.start(station="Mr Fox").status_code == 200
    (refused,) = [x for x in s.read_out() if x.startswith("== The seat is refused")]
    assert "tools that are not the game's" in refused and "ship_view" in refused
    assert not s.admitted.is_set()


@pytest.mark.parametrize("tool", ["world_order", "truth"])
def test_a_later_call_at_a_ships_station_for_a_directors_tool_ends_the_seat(tool):
    """The watch judges every later call by the same list as the first report: a session
    admitted at a ship's station that then calls one of the director's two tools is
    refused (the reader's plant, which no test caught: the later call let out for
    them). At the director's station the same call is the game's own."""
    ships = claude_cli.Watch(MODEL, claude_cli.game_tools("watcher"))
    ships.line(json.dumps(first_report(tools=sorted(claude_cli.game_tools("watcher")))))
    assert ships.admitted and not ships.refusal
    call = {"type": "tool_use", "name": f"mcp__freesail__{tool}", "input": {}}
    ships.line(message(MODEL, call))
    assert f"the model called a tool that is not the game's (mcp__freesail__{tool})" in (
        ships.refusal
    )
    assert not ships.admitted
    directors = claude_cli.Watch(MODEL, claude_cli.game_tools("director"))
    directors.line(json.dumps(first_report(tools=sorted(claude_cli.game_tools("director")))))
    assert directors.line(message(MODEL, call)) == [f"model calls {tool}"]
    assert directors.admitted and not directors.refusal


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


def test_a_session_with_the_programs_own_parts_loaded_is_admitted_and_given_the_game(started):
    """Through the harbour, with the report the owner's start gave: admitted, the pane
    lists the seven and says whose they are, and the session's bridge is given the
    consent conversation."""
    s = started([first_report(plugins=list(SEVEN))])
    assert s.start().status_code == 200
    assert s.admitted.wait(LINE_WAIT_S)
    lines, _ = s.door().output()
    assert f"{BUILT_IN_WORDS} The place the report gives for each: 7 none." in lines
    assert ASKED_NOT_PROVED in lines
    assert any("its add-ons: cc-plugin-agents-md, cc-plugin-telemetry" in x for x in lines)
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=s.launch())
    assert "consent" in b.call("get_brief", {}).lower() and b.phase == M.CONSENT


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
    assert r.status_code == 400 and "sign-in is by: api_key)" in r.text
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
# A refusal is final, and the game closes to a refused session at once
# ---------------------------------------------------------------------------


def test_a_session_once_refused_is_never_admitted_by_a_later_report(started):
    """The lead's reader's first must: a first report that is not as asked, then a
    second that is, from a program that has not yet stopped. The pane says refused, the
    seat is never admitted, the game gives the session's own bridge nothing, and the
    reservation is given up at the refusal, before the session's process has gone (the
    stop is held back here until the test's end, and the stand-in ends of itself)."""
    wrong = first_report(tools=[*GAME_TOOLS, "Bash"])
    s = started([WAIT, wrong, first_report(), first_report(), EXIT])
    assert s.start().status_code == 200
    launch, asked = s.door().harbour_mcp, s.hold_the_stop()
    s.go()
    lines = s.read_out()
    # (the stop is asked for on a thread of its own: waited for as an event, within a
    # bound, and not looked for at once; the same race as carried fault 311)
    assert asked.wait(LINE_WAIT_S) and not s.admitted.is_set()
    assert len([x for x in lines if x.startswith("== The seat is refused")]) == 1
    assert not any("admitted to the game" in x for x in lines)
    assert len([x for x in lines if x.startswith("The program's first report")]) == 1
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=launch)
    assert "No station is offered" in b.call("get_brief", {})
    assert "watcher" not in s.g.world.agents and list((s.tmp / "consent").glob("*.md")) == []


def test_a_session_refused_in_mid_game_is_closed_to_the_game_before_it_has_stopped(started):
    """The second must: admitted, in the consent conversation, and then a message by
    another model, from a program that is slow to end (here the stop is held back
    altogether). The game closes to the session at the refusal: while its process still
    runs, the launch's key opens nothing, the call its bridge makes next is given
    nothing of the game, and the station is nobody's."""
    s = started([first_report(), WAIT, message(OTHER_MODEL)])
    assert s.start().status_code == 200
    assert s.admitted.wait(LINE_WAIT_S)
    launch = s.launch()
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=launch)
    assert "consent" in b.call("get_brief", {}).lower() and b.phase == M.CONSENT
    desk = s.g.driver.desk
    assert desk.harbour_mcp_seat(launch) is not None
    asked = s.hold_the_stop()
    s.go()
    assert asked.wait(LINE_WAIT_S)
    assert s.door().running  # its process has not been asked to stop yet
    (refused,) = [x for x in s.door().output()[0] if x.startswith("== The seat is refused")]
    assert f"a message was written by another model ({OTHER_MODEL})" in refused
    seat = desk.harbour_mcp_seat(launch)
    assert seat is None or seat.released
    said = b.call("answer", {"text": "Yes."})
    assert said.startswith("No station is offered in this session"), said
    record = consent.check(MODEL, s.tmp / "consent")
    assert record is None or record.verdict != consent.YES  # the answer was not taken
    assert "watcher" not in s.g.world.agents
    with pytest.raises(DeskError):  # the key opens nothing more
        desk.station("watcher", {"model_name": MODEL, "door": "mcp", "harbour_mcp": launch})


def test_a_line_that_cannot_be_read_stops_the_session(started, monkeypatch):
    """The third must: after admission, a line the watch cannot read. The session is
    refused and stopped, in words; the reader of its output does not die with a later
    message by another model unseen. And the harbour's own reading fails shut as well:
    a watch that raises is a refusal."""
    unreadable = UNREADABLE["a message whose content is a number"]
    s = started([first_report(), unreadable, message(OTHER_MODEL)])
    assert s.start().status_code == 200
    lines = s.read_out()
    (refused,) = [x for x in lines if x.startswith("== The seat is refused")]
    assert "the program wrote a line the harbour could not read" in refused
    assert s.door().stopped and not s.door().running
    s.close()

    def broken(self, raw):
        raise RuntimeError("MARKED: whatever went wrong in the watch")

    monkeypatch.setattr(claude_cli.Watch, "line", broken)
    t = started([first_report()])
    t.harbour.doors.clear()
    assert t.start().status_code == 200
    lines = t.read_out()
    (refused,) = [x for x in lines if x.startswith("== The seat is refused")]
    assert "could not read" in refused and "MARKED" not in "\n".join(lines)
    assert not t.admitted.is_set()


def test_a_first_report_that_never_comes_is_not_waited_for_without_end(started, monkeypatch):
    """A program that starts and reports nothing: after the door's wait (ninety seconds;
    here the test's own short one) the seat is refused in words that say what to do, and
    the session is stopped. A report that has come is not refused by the wait's end."""
    assert harbour_mod.REPORT_WAIT_S == 90.0
    monkeypatch.setattr(harbour_mod, "REPORT_WAIT_S", 0.05)
    s = started([])
    assert s.start().status_code == 200
    lines = s.read_out()
    (refused,) = [x for x in lines if x.startswith("== The seat is refused")]
    assert "the program made no report of the session in 0.05 seconds" in refused
    assert refused.endswith("copy this pane to the project. ==")
    assert not s.admitted.is_set() and s.door().stopped
    watch = admitted_watch()
    watch.never_reported(90)
    assert watch.admitted and not watch.refusal


def test_the_session_stopped_leaves_nothing_its_program_started_running(started, monkeypatch):
    """The program starts programs of its own (the game's bridge is one). Stopped from
    the harbour, the session leaves none of them running: the child here holds a line to
    the test, and the test reads that line closed."""
    monkeypatch.setattr(harbour_mod, "GROUP_GRACE_S", 0.2)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(LINE_WAIT_S)
        # the child does not leave at the stop's ask (as a tool that has work to finish
        # would not), so that it is surely still there when the grace has run out: the
        # account's words then do not hang on how fast a machine ends a process (on a slow
        # runner the plain child had gone of itself, and the account truthfully said so)
        stays = "import signal; signal.signal(signal.SIGINT, signal.SIG_IGN); " + HOLDING
        monkeypatch.setenv("FREESAIL_TEST_CHILD", stays.format(port=listener.getsockname()[1]))
        s = started([first_report(), CHILD])
        r = s.start()
        assert r.status_code == 200, r.text
        line, _ = listener.accept()  # the child lives, and holds its line
        with line:
            line.settimeout(LINE_WAIT_S)
            stopped = s.g.http.post(f"/api/harbour/doors/{r.json()['id']}/stop", json={})
            assert stopped.status_code == 200, stopped.text
            try:
                left = line.recv(1)
            except ConnectionError:
                left = b""  # the line broken and not closed: the child is gone as well
            assert left == b""
    assert not s.door().running
    # and the pane says so of the door's own knowledge: what it started the session in
    # (the job on Windows, the process group elsewhere), not a count of names
    s.door()._waiter.join(LINE_WAIT_S)
    s.door()._reader.join(LINE_WAIT_S)
    lines = s.door().output()[0]
    (tally,) = [x for x in lines if x.startswith("== Of ")]
    # the account comes before the session's closing line, which is the pane's last on
    # every machine: here the child is surely still there when the program has ended, so
    # the account is surely the later of the two to be ready, and the closing waits for it
    assert lines.index(tally) == len(lines) - 2
    # a stop from the harbour is said as one, and the program's code after it is not
    # shown, which a player may take for a fault (package 148, the first real seat); the
    # code is shown where the harbour did not stop the session (the test of a program
    # that ended of itself, below)
    assert (
        lines[-1]
        == "== The Claude Code session at the watcher has ended: stopped from the harbour. =="
    )
    assert all("exit code" not in x for x in lines)
    # nor in the pane's heading, the line a player sees first (the reader's should)
    assert s.door().state()["words"] == "The Claude Code session at the watcher: stopped."
    if os.name == "nt":
        assert "by the job the harbour held them in" in tally
        assert "were started in it" in tally and "None is left running. (A program" in tally
        assert "still ran after the program had ended, and the harbour ended them." in tally
    else:
        assert tally == (
            "== Of what this session's program started, by the process group the harbour "
            "started it in: what was left of it was ended by the harbour; none of it is "
            "left running. (A program that left the group of itself is not seen.) =="
        )


def test_a_session_that_started_nothing_more_says_that_nothing_is_left(started):
    """A session stopped that left nothing behind says so in its pane, once."""
    s = started([first_report()])
    assert s.start().status_code == 200
    assert s.admitted.wait(LINE_WAIT_S)
    door = s.door()
    door.stop()
    door._waiter.join(LINE_WAIT_S)
    (tally,) = [x for x in door.output()[0] if x.startswith("== Of ")]
    if os.name == "nt":
        assert "None is left running. (A program" in tally and "still ran" not in tally
    else:
        assert tally == (
            "== Of what this session's program started, by the process group the harbour "
            "started it in: none of it is left running. (A program that left the group "
            "of itself is not seen.) =="
        )


def test_on_windows_a_harbour_killed_outright_takes_its_sessions_with_it(tmp_path):
    """The lead's reader saw the program and its child still running after the harbour
    was killed outright. On Windows the session's job is given the limit that ends its
    processes when the job's last handle closes, which the platform does for a harbour
    that ends in any way. Here a process holds such a job with a second process in it
    and is killed outright; the second holds the first's output open, and the test reads
    that output closed. Elsewhere there is no such thing to give (said on the Harness
    page): nothing is proved here."""
    if os.name != "nt":
        assert not sys.platform.startswith("win")
        return
    holder = (
        "import subprocess, sys, time\n"
        "from freesail.ui.harbour import _Job\n"
        "job = _Job()\n"
        "held = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(3600)'],\n"
        "                        stdin=subprocess.DEVNULL, stdout=sys.stdout)\n"
        "job.hold(held.pid)\n"
        "print('held' if job.handle else 'no job', held.pid, flush=True)\n"
        "time.sleep(3600)\n"
    )
    proc = subprocess.Popen(
        [sys.executable, "-c", holder],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        text=True,
        cwd=str(harbour_mod.ROOT),
        env={**os.environ, "PYTHONPATH": str(harbour_mod.ROOT)},
    )
    assert proc.stdout is not None
    said, pid = proc.stdout.readline().split()
    try:
        assert said == "held"
        proc.kill()  # outright: nothing of the holder's own runs after this
        rest: list[str] = []
        reader = threading.Thread(target=lambda: rest.append(proc.stdout.read()), daemon=True)
        reader.start()
        reader.join(LINE_WAIT_S)
        assert not reader.is_alive()  # the output closed: the process in the job is gone
    finally:
        subprocess.run(["taskkill", "/F", "/PID", pid], capture_output=True, check=False)
        proc.wait(timeout=LINE_WAIT_S)


# ---------------------------------------------------------------------------
# The watch that does not go deaf (the lead's reader on the mend, 22 December 2026)
# ---------------------------------------------------------------------------


def test_a_program_that_shuts_its_output_and_runs_on_is_refused(started, monkeypatch):
    """Admitted, and then the program closes its output and goes on running: the harbour
    can no longer read what the session does, and the model would keep its seat with
    nobody reading. Unless the program ends at once (the test's own short grace), the
    seat is refused, the game closed to it and the session stopped. A program that ends
    of itself when its output ends is not refused."""
    monkeypatch.setattr(harbour_mod, "STREAM_GRACE_S", 0.05)
    s = started([first_report(), SHUT])
    assert s.start().status_code == 200
    assert s.admitted.wait(LINE_WAIT_S)
    launch = s.launch()
    lines = s.read_out()
    (refused,) = [x for x in lines if x.startswith("== The seat is refused")]
    assert "the program closed its output and went on running" in refused
    assert refused.endswith(f"{DO_AGAIN} ==") and s.door().stopped
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=launch)
    assert "No station is offered" in b.call("get_brief", {})
    s.close()
    monkeypatch.setattr(harbour_mod, "STREAM_GRACE_S", LINE_WAIT_S)
    t = started([first_report(), FAIL])
    t.harbour.doors.clear()
    assert t.start().status_code == 200
    lines = t.read_out()
    assert not any(x.startswith("== The seat is refused") for x in lines)
    # and its ending is said as what is known: the program's lines are not shown
    assert lines[-1].endswith(
        "has ended (exit code 1): its program ended with code 1; to see why, run it "
        "yourself in a terminal. =="
    )
    # a session the harbour did not stop keeps its code in the heading, as in that line
    assert t.door().state()["words"].endswith(": ended (exit code 1).")


def test_a_line_with_no_end_is_not_waited_for(started, monkeypatch):
    """A line longer than the harbour reads (here the test's own short limit) is not
    read and not waited for: refused, in words, though another model's message lies in
    it."""
    # the door's own limit is above the largest line the game may send (a picture of two
    # million characters); the test's is short
    assert harbour_mod.LINE_AT_MOST >= 5_000_000
    monkeypatch.setattr(harbour_mod, "LINE_AT_MOST", 4000)
    endless = "x" * 20000 + message(OTHER_MODEL)
    s = started([first_report(), endless])
    assert s.start().status_code == 200
    lines = s.read_out()
    (refused,) = [x for x in lines if x.startswith("== The seat is refused")]
    assert "the program wrote a line longer than 4000 characters, which is not read" in refused
    assert "xxxx" not in "\n".join(lines) and s.door().stopped
    assert harbour_mod.LINE_AT_MOST == 4000 and len(json.dumps(first_report())) < 4000


def test_the_programs_error_output_is_on_a_pipe_of_its_own_and_is_not_shown(started):
    """The program's error output does not run into the lines the watch must read whole:
    it is read apart and not shown. A warning written there between two reports spoils
    neither. When the session has ended the pane says once how many lines were written
    there (a program that ends with an error may write dozens: forty-three in a row were
    told one by one at a rehearsal), and which of the door's own switches they name."""
    warning = ERR + "warning: MARKED Jane Doe, --permission-prompts is not known"
    s = started([warning, first_report(), *[warning] * 42, EXIT])
    assert s.start().status_code == 200
    lines = s.read_out()
    assert s.admitted.is_set()
    (told,) = [x for x in lines if "on its error output" in x]
    assert told.startswith("The program wrote 43 lines on its error output that the harbour")
    (closing,) = [x for x in lines if "has ended (exit code" in x]
    assert lines.index(told) < lines.index(closing)  # told before the closing line
    assert told.endswith("; they name the door's own --permission-prompts.")
    assert all("MARKED" not in x for x in lines)
    assert not any(x.startswith("== The seat is refused") for x in lines)


def test_the_owners_stop_closes_the_game_to_the_session_as_a_refusal_does(started):
    """The owner presses stop while the program has not yet reported, and the program is
    slow to end (the stop is held back here): the game is closed to the session at once,
    and a right report that comes after the stop admits nothing and is not read."""
    s = started([WAIT, first_report(), EXIT])
    r = s.start()
    assert r.status_code == 200
    door, launch = s.door(), s.door().harbour_mcp
    asked = s.hold_the_stop()
    stopping = threading.Thread(
        target=lambda: s.g.http.post(f"/api/harbour/doors/{r.json()['id']}/stop", json={}),
        daemon=True,
    )
    stopping.start()
    assert asked.wait(LINE_WAIT_S)  # the stop is asked, and the process still runs
    assert door.running
    b = s.g.bridge(MODEL, wait=0, harbour_mcp=launch)
    assert "No station is offered" in b.call("get_brief", {})  # closed already
    s.go()  # the right report is written now, and the stand-in then ends of itself
    lines = s.read_out()
    assert not s.admitted.is_set()
    assert not any("first report" in x or "admitted to the game" in x for x in lines)
    for let in s.stops:
        let.set()
    stopping.join(LINE_WAIT_S)
    assert not stopping.is_alive()


# ---------------------------------------------------------------------------
# Names on their way to the program; the station kept; the guard's two other roads
# ---------------------------------------------------------------------------


def test_a_name_the_program_could_read_as_its_own_is_refused_before_anything_starts(
    started, tmp_path, monkeypatch
):
    """A station's, a ship's or a model's name that holds the mark by which a program's
    configuration puts a variable's value in its place, and a model's name that begins
    with a dash (it would stand on the command line as a switch): each refused in words,
    and nothing started."""
    s = started([first_report()])
    for body in ({"station": "${HOME}"}, {"station": "watcher", "ship": "the ${USER}"}):
        r = s.start(**body)
        assert r.status_code == 400 and "holds '${'" in r.text, r.text
    for name, words in (
        ("a-model-${ANTHROPIC_API_KEY}", "holds '${'"),
        # the harbour's own sentence, said before the sign-in is asked or a station kept
        ("--dangerously-skip-permissions", '"A model\'s name does not begin with a dash."'),
    ):
        config = settings_mod.load_settings(s.harbour.settings_path)
        config["doors"]["claude"]["model"] = name
        settings_mod.save_settings(config, s.harbour.settings_path)
        r = s.start()
        assert r.status_code == 400 and words in r.text, r.text
    assert s.harbour.doors == {} and not s.seen_at.exists()
    # and a session that could not be started leaves no empty folder of its own behind
    made = tmp_path / "folders-made"
    made.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(made))

    folders: list[Path] = []

    def no_door(*a: Any, **k: Any) -> None:
        folders.append(k["scratch"])
        assert k["scratch"].is_dir()
        raise OSError(2, "No such file or directory", "/MARKED/FOLDER/of/the/person/prog")

    monkeypatch.setattr(harbour_mod, "Door", no_door)
    config = settings_mod.load_settings(s.harbour.settings_path)
    config["doors"]["claude"]["model"] = MODEL
    settings_mod.save_settings(config, s.harbour.settings_path)
    r = s.start()
    # the platform's words, without the path it names
    assert r.status_code == 400, r.text
    assert r.json()["detail"] == "The door could not be started: No such file or directory."
    assert [f.parent for f in folders] == [made] and list(made.iterdir()) == []
    assert "No station is offered" in s.g.bridge(MODEL, wait=0, harbour_mcp="x").call(
        "get_brief", {}
    )


@pytest.mark.parametrize("admitted", [True, False], ids=["reserved", "not yet admitted"])
def test_a_station_the_harbour_started_a_session_for_goes_to_nobody_without_its_key(
    tmp_path, admitted
):
    """The lead's reader: with a launch reserved and not yet seated, a bridge with no key
    and another model's name was given the station's consent conversation, and the
    harbour's own session was then turned away. A request without the launch's key for a
    station held by a live launch is refused, for both command-line doors (the
    reservation is the same); the session with the key is then given the station."""
    g = MS.Game(tmp_path)
    desk = g.driver.desk
    launch = desk.reserve_harbour_mcp("watcher", "", MODEL, admitted=admitted)
    for model in (OTHER_MODEL, MODEL):
        said = g.bridge(model, wait=0).call("readings", {})
        assert said == (
            "No station is offered in this session: The station of the watcher is kept "
            "for a session the harbour has started; it is given to nobody else until that "
            "session has ended. To ask again after that, this session must be started anew."
        )
    assert "watcher" not in g.world.agents and list((tmp_path / "consent").glob("*.md")) == []
    desk.admit_harbour_mcp(launch)
    own = g.bridge(MODEL, wait=0, harbour_mcp=launch)
    assert "consent" in own.call("get_brief", {}).lower() and own.phase == M.CONSENT
    # seated, the station is still nobody else's; the session ended, it is free again
    assert "is kept for a session" in g.bridge(OTHER_MODEL, wait=0).call("readings", {})
    desk.close_harbour_mcp(launch)
    assert "consent" in g.bridge(OTHER_MODEL, wait=0).call("readings", {}).lower()


def test_under_a_test_run_the_persons_own_settings_name_no_program(started, tmp_path, monkeypatch):
    """The second road round the guard (the lead's reader): a harbour a test left at its
    default settings reads the person's own settings file, whose program is then the
    person's real one. Under a test run a path in that file is not taken, for either
    command-line door; a settings file the test itself names is read as ever. (The
    person's place here is the test's own folder; this test switches the search on to
    show that it is the guard which keeps the program from being started.)"""
    s = started([first_report()])
    person = tmp_path / "the-persons-place"
    monkeypatch.setattr(settings_mod, "settings_dir", lambda *a, **k: person)
    monkeypatch.delenv(settings_mod.SETTINGS_ENV, raising=False)
    config = settings_mod.load_settings(s.harbour.settings_path)
    config["doors"]["codex"]["executable"] = s.stub
    settings_mod.save_settings(config, person / settings_mod.SETTINGS_NAME)
    own_file = s.harbour.settings_path
    s.harbour.settings_path = None  # as a test that set no settings file leaves it
    assert s.harbour.path == person / settings_mod.SETTINGS_NAME
    assert s.harbour.settings()["doors"]["claude"]["executable"] == s.stub
    r = s.start()
    assert r.status_code == 400 and "was not looked for" in r.text, r.text
    assert "test runner's mark" in r.text and s.harbour.doors == {} and not s.seen_at.exists()
    assert s.harbour._program_set(s.harbour.settings()["doors"]["codex"]) == ""
    s.harbour.settings_path = own_file  # the test's own file: read as ever
    assert s.harbour._program_set(s.harbour.settings()["doors"]["claude"]) == s.stub
    s.harbour.settings_path = None
    monkeypatch.setattr(codex, "SEARCH_UNDER_TEST", True)
    assert s.harbour._program_set(s.harbour.settings()["doors"]["claude"]) == s.stub


def test_a_model_that_left_this_game_for_good_is_sent_no_invitation_through_this_door(started):
    """A model that left for good at the consent question is not asked again in that
    game. The harbour asks the game's one rule before it starts anything: the owner
    reads the refusal, no program is started, and so no invitation is sent."""
    s = started([first_report()])
    asked = s.g.bridge(MODEL, wait=0)
    assert "consent" in asked.call("readings", {}).lower()
    asked.call("opt_out", {"final": True, "reason": "Not this game."})
    r = s.start()
    assert r.status_code == 409, r.text
    assert "left for good at the consent question" in r.text
    assert "nothing has been sent to it" in r.text
    assert s.harbour.doors == {} and not s.seen_at.exists()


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


# ---------------------------------------------------------------------------
# The reasoning effort of a session at this door (carried fault 157)
# ---------------------------------------------------------------------------

LEVELS = ("low", "medium", "high", "xhigh", "max")


def test_the_command_line_asks_the_effort_by_the_programs_own_switch_or_says_nothing():
    """The effort of one session is one item of the command line, the program's own
    switch with its level, before the tool server's configuration; `unset` and nothing
    leave it out, so that the program's own default for the model stands; and no word
    but one of the program's five levels is put on the line."""
    for level in LEVELS:
        argv = claude_cli.seat_command("prog", Path("/g"), "u", "watcher", "", MODEL, effort=level)
        assert argv.count(f"--effort={level}") == 1
        assert [a for a in argv if a.startswith("--effort")] == [f"--effort={level}"]
        assert argv.index(f"--effort={level}") < argv.index("--mcp-config")
    for nothing in ("", "unset"):
        argv = claude_cli.seat_command(
            "prog", Path("/g"), "u", "watcher", "", MODEL, effort=nothing
        )
        assert not [a for a in argv if "effort" in a and not a.startswith("{")]
    for bad in ("ultracode", "--verbose", "very high", "High"):
        with pytest.raises(ValueError):
            claude_cli.seat_command("prog", Path("/g"), "u", "watcher", "", MODEL, effort=bad)


def test_the_doors_effort_is_a_setting_with_five_levels_medium_by_default():
    """The door's setting: medium where nothing is chosen (the owner's note of 19 December
    2026), any of the program's five levels, `unset` to leave it to the program, in small
    letters with its ends stripped; anything else is refused in words that name the
    levels. The sixth word the program knows, which turns on a setting besides, is not
    among them."""
    assert settings_mod.DEFAULTS["doors"]["claude"]["effort"] == "medium"
    assert (
        settings_mod.claude_effort("") == "medium" and settings_mod.claude_effort("  ") == "medium"
    )
    assert settings_mod.claude_effort("", default="high") == "high"
    for level in (*LEVELS, "unset"):
        assert settings_mod.claude_effort(f"  {level.upper()} ") == level
    for bad in ("ultracode", "very high", "auto", "5", "--effort"):
        with pytest.raises(settings_mod.SettingsError) as refused:
            settings_mod.claude_effort(bad)
        assert "low, medium, high, xhigh, max" in str(refused.value)
        assert "'unset' leaves it to the program" in str(refused.value)
    with pytest.raises(settings_mod.SettingsError, match="must be text"):
        settings_mod.claude_effort(3)


def effort_started(started, monkeypatch, setting: str | None, **body: Any):
    """One session through the harbour with the stand-in, the door's setting as given
    (None: as the settings come), and what the stand-in saw and the pane showed."""
    s = started([first_report(), EXIT])
    if setting is not None:
        config = settings_mod.load_settings(s.harbour.settings_path)
        config["doors"]["claude"]["effort"] = setting
        settings_mod.save_settings(config, s.harbour.settings_path)
    # a variable of the program's own that would overrule the switch, in the harbour's
    # environment: it must not reach the seat
    monkeypatch.setenv("CLAUDE_CODE_EFFORT_LEVEL", "max")
    r = s.start(**body)
    return s, r


@pytest.mark.parametrize(
    "setting, chosen, asked",
    [
        (None, "", "medium"),
        ("high", "", "high"),
        ("low", "xhigh", "xhigh"),
        ("unset", "MAX ", "max"),
    ],
)
def test_a_session_is_started_with_the_effort_asked_and_the_pane_says_what_was_asked(
    started, monkeypatch, setting, chosen, asked
):
    """A session is started with the door's effort, or its own where one was chosen at
    its start; the program's own variable for it in the harbour's environment is not
    handed to the seat, where it would overrule the switch; and the pane says what was
    asked and that the harbour cannot check what is in force, never that it is in force."""
    s, r = effort_started(started, monkeypatch, setting, effort=chosen)
    assert r.status_code == 200, r.text
    lines = s.read_out()
    seen = s.seen()
    assert [a for a in seen["argv"] if a.startswith("--effort")] == [f"--effort={asked}"]
    assert "CLAUDE_CODE_EFFORT_LEVEL" not in seen["env"]
    (said,) = [x for x in lines if "reasoning effort" in x]
    assert said == (
        f"== Asked of the program for this session: the reasoning effort {asked}. The program "
        "does not report the effort it uses, so the harbour cannot check it; where the model "
        "has no such level, the program takes the nearest below it and says nothing. =="
    )
    assert not any("in force" in x or "is using" in x for x in lines)


def test_an_effort_left_to_the_program_is_not_on_the_command_line_and_the_pane_says_so(
    started, monkeypatch
):
    """`unset`, as the door's setting or for one session: nothing of effort is on the
    command line, the program's variable is still not handed over, and the pane says
    that nothing was asked."""
    for setting, chosen in (("unset", ""), ("high", "unset")):
        s, r = effort_started(started, monkeypatch, setting, effort=chosen)
        assert r.status_code == 200, r.text
        lines = s.read_out()
        seen = s.seen()
        assert not [a for a in seen["argv"] if a.startswith("--effort")]
        assert "CLAUDE_CODE_EFFORT_LEVEL" not in seen["env"]
        (said,) = [x for x in lines if "reasoning effort" in x]
        assert said.startswith("== Nothing is asked of the program about reasoning effort")
        s.close()
        s.harbour.doors.clear()


def test_a_word_that_is_no_level_is_refused_in_words_and_nothing_is_started(started, monkeypatch):
    """A word that is not one of the program's levels, the sixth of its own among them,
    is refused in words before anything is started."""
    for bad in ("ultracode", "very high"):
        s, r = effort_started(started, monkeypatch, None, effort=bad)
        assert r.status_code == 400, r.text
        assert "low, medium, high, xhigh, max" in r.text
        assert not s.seen_at.exists() and not s.harbour.doors


def test_the_harbours_page_offers_this_doors_effort_and_says_what_it_is():
    """Where the door's settings are offered the effort is among them, with words that
    name the five levels, say that empty is medium, how to leave it to the program, and
    that the harbour says what it asked and cannot check it; and the form that starts
    one session has a field for that session's own, which the page sends."""
    client = Path(harbour_mod.__file__).resolve().parents[2] / "client"
    page = (client / "harbour.html").read_text(encoding="utf-8")
    words = (client / "harbour-words.js").read_text(encoding="utf-8")
    script = (client / "harbour.js").read_text(encoding="utf-8")
    assert 'data-set="doors.claude.effort"' in page and 'id="t-claude-effort"' in page
    (setting,) = [line for line in words.splitlines() if "doors.claude.effort" in line]
    for said in ("low, medium, high, xhigh or max", "Empty: medium", "unset", "cannot check"):
        assert said in setting, said
    assert "ultracode" not in words and "ultracode" not in page
    (one,) = [line for line in words.splitlines() if '"#t-claude-effort"' in line]
    assert "this one session" in one and "as in Settings" in one
    assert 'effort: $("t-claude-effort").value.trim()' in script


def test_the_efforts_switch_is_among_the_doors_own_so_that_a_refusal_of_it_is_named(started):
    """How an owner learns that their program refuses the switch: a line of the program's
    error output is not shown, but the pane says which of the door's own switches it
    names. The effort's switch is on that list (the reader's should: with it taken out,
    no test failed)."""
    assert "--effort" in claude_cli.OWN_SWITCHES
    warning = ERR + "error: unknown option '--effort=medium'"
    s = started([warning, first_report(), EXIT])
    assert s.start().status_code == 200
    lines = s.read_out()
    (told,) = [x for x in lines if "on its error output" in x]
    assert told.endswith("; it names the door's own --effort.") or told.endswith(
        "; they name the door's own --effort."
    ), told
