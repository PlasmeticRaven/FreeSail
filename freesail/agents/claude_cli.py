"""A seat through a second command-line agent: a sibling of `codex.py` (package 148, its
second part; `docs/agents/Harness.md`). One private session of the agent's own program,
started by the harbour for one station, with the game's MCP bridge as the one tool server.

**The limit of this door, by the owner's word of 22 December 2026:** each player on their
own account, for their own play, and nothing more. The door starts the player's own
unmodified program, on the player's own machine, under the player's own sign-in. It
handles no credential: it never asks for, reads, stores or passes on a key or a token, it
keeps the environment's keys from the session, and of the program's own account of its
sign-in it reads three fields and no other (`signed_in`).

**Nothing here has been run against the program by the project** (no test and no builder
starts it). Its switches are the documentation's and the program's own help text as the
owner pasted it on 22 December 2026 (version 2.1.354). They drift, so the door does not
trust them: it reads the program's own first report of the session and refuses the seat in
plain words where that is not exactly what was asked (`Watch`). The owner's first start is
therefore itself the check, and says what it found.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from freesail.agents.codex import ASK_OWNER_WORDS, SEAT_PROMPT

# The program's name; on Windows the native executable, its ending added where it is used.
PROGRAM = "claude"
# The door's key: in the settings file, on the page, in the harbour's kinds.
DOOR = "claude"
# The one tool server of a seat, and the prefix the program gives its tools.
SERVER = "freesail"
TOOL_PREFIX = f"mcp__{SERVER}__"

# The three fields read of the program's account of its sign-in, and what each must be for
# a seat: signed in, by the player's own subscription, with the maker's own service. The
# account holds much else (the person's address, an organisation's name and ids, folders
# of the machine): none of it is read into anything that outlives `signed_in`.
SIGNED_IN, AUTH_METHOD, API_PROVIDER = "loggedIn", "authMethod", "apiProvider"
OWN_SUBSCRIPTION = PROGRAM + ".ai"
OWN_PROVIDER = "firstParty"

# Variables kept from the seat's process, so that the session runs on the player's own
# sign-in and never on a key, another endpoint, another provider or another model than
# the one named: every variable of these families, and these names.
WITHHELD_PREFIXES = ("ANTHROPIC_", "CLAUDE_CODE_USE_")
WITHHELD_ENV = ("CLAUDE_CODE_OAUTH_TOKEN", "AWS_BEARER_TOKEN_BEDROCK", "CLAUDE_CODE_MAX_TURNS")
# Variables set for the seat's process: no memory of the program's own, no instruction
# files, none of the account's own connectors, no update in the middle of a game, and a
# held call never put in the background.
SET_ENV = {
    "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
    "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1",
    "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
    "DISABLE_AUTOUPDATER": "1",
    "CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS": "0",
}

# What confines the seat on its command line (a test reads the argv against its own copy):
# the switches given bare, and those given with a value.
CONFINING_FLAGS = (
    "--print",
    "--verbose",
    "--no-session-persistence",
    "--strict-mcp-config",
    "--disable-slash-commands",
)
CONFINING_VALUES = (
    ("--output-format", "stream-json"),
    ("--input-format", "text"),
    # no built-in tool at all; the game's server's tools are not built-in
    ("--tools", ""),
    # the user's own settings left out; the session's folder is an empty one the harbour
    # makes, so the project's source is empty too
    ("--setting-sources", "project"),
    ("--permission-mode", "dontAsk"),
    ("--permission-prompts", "none"),
    ("--allowedTools", f"{TOOL_PREFIX}*"),
)
# Named besides, should the switch above ever leave one: the tools by which an agent
# starts, messages or schedules another (carried fault 136 is this door's too), the shell,
# the files and the web.
DENIED_TOOLS = (
    "Agent",
    "SendMessage",
    "ListAgents",
    "Workflow",
    "TaskStop",
    "RemoteTrigger",
    "CronCreate",
    "ScheduleWakeup",
    "Skill",
    "Bash",
    "PowerShell",
    "Monitor",
    "REPL",
    "Write",
    "Edit",
    "NotebookEdit",
    "Read",
    "Glob",
    "Grep",
    "LSP",
    "WebFetch",
    "WebSearch",
)
# Settings given on the command line: no hooks; the sign-in by the subscription and no
# other way; a flagged request refused in place of the model being switched; no message
# taken from the player's other sessions on the machine.
CONFINING_SETTINGS = {
    "disableAllHooks": True,
    "forceLoginMethod": "claudeai",
    "switchModelsOnFlag": False,
    "crossSessionInbound": "refuse",
}


# Under a test run the program is never searched for: only a path the test itself sets is
# ever started. A machine that has the real program installed would otherwise have it found
# by the door's own looking, in any test that leaves the path unset, and asked its sign-in
# question (it happened once, on 22 December 2026, and is said in the package's report).
# The guard is here, in the door, and not in a fixture that the next test written could
# forget: the test runner marks every test it runs in the environment, and the search
# reads that mark. The one test of the search itself switches the search on, with a
# user's folder and a PATH of its own.
SEARCH_UNDER_TEST = False
TEST_MARK = "PYTEST_CURRENT_TEST"


def searching() -> bool:
    """Whether the program may be looked for beyond a path that was set: always, but
    under a test run, where it may not unless the test says so."""
    return SEARCH_UNDER_TEST or TEST_MARK not in os.environ


def places(configured: str = "") -> list[str]:
    """Where the program is looked for: the path the owner set, and only there when one
    is set; else the place its maker's installer puts it (which leaves the PATH alone),
    then the PATH. The door does not lean on the PATH: on the owner's machine the
    installer's place was not on it."""
    name = PROGRAM + ".exe" if os.name == "nt" else PROGRAM
    if configured.strip():
        return [configured.strip()]  # the owner's own path, and nowhere else
    return [str(Path.home() / ".local" / "bin" / name), f"{name} on the PATH"]


def executable(configured: str = "") -> str | None:
    """The program's own executable, or None. A path the owner set is the only place
    looked in when one is set: a wrong path is said, and no other program of the name is
    started in its stead. On Windows a native executable only, so that no argument goes
    through a launcher script."""
    name = PROGRAM + ".exe" if os.name == "nt" else PROGRAM

    def usable(path: str | None) -> str | None:
        if path and Path(path).is_file() and (os.name != "nt" or path.lower().endswith(".exe")):
            return os.path.abspath(path)
        return None

    if configured.strip():
        return usable(configured.strip())
    if not searching():
        return None
    return usable(str(Path.home() / ".local" / "bin" / name)) or usable(shutil.which(name))


def not_found_words(configured: str = "") -> str:
    return (
        "The Claude Code program was not found. Looked for: "
        + "; ".join(places(configured))
        + ". Put its full path in Settings, or correct the one there (the maker's installer "
        "leaves the PATH alone)."
    )


def seat_env(env: Mapping[str, str]) -> dict[str, str]:
    """The environment a seat's process is given: what the harbour has, less every
    variable that could put the session on a key, another endpoint, provider or model
    (`WITHHELD_*`), with the door's own few set (`SET_ENV`)."""
    out = {
        k: v
        for k, v in env.items()
        if k not in WITHHELD_ENV and not k.startswith(WITHHELD_PREFIXES)
    }
    out.update(SET_ENV)
    return out


def signed_in(cli: str, env: Mapping[str, str]) -> str | None:
    """None where the program says it is signed in by the player's own subscription; else
    the refusal in words. The program's account of its sign-in is read for three fields
    (`SIGNED_IN`, `AUTH_METHOD`, `API_PROVIDER`) and everything else in it is dropped
    here: no other field is returned, raised, printed, logged or kept."""
    try:
        result = subprocess.run(
            [cli, "auth", "status"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=10,
            env=dict(env),
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "The Claude Code program did not answer when asked whether it is signed in."
    three: tuple[Any, Any, Any] = (None, None, None)
    try:
        said = json.loads(result.stdout.decode("utf-8", "replace"))
        if isinstance(said, dict):
            three = (said.get(SIGNED_IN), said.get(AUTH_METHOD), said.get(API_PROVIDER))
        del said  # the three fields are taken; nothing else of the answer is kept
    except ValueError:
        pass
    del result
    logged_in, method, provider = three
    if logged_in is not True:
        return (
            "Sign the Claude Code program in with your own subscription before seating a "
            "model through it (run it once in a terminal and use its login)."
        )
    if method != OWN_SUBSCRIPTION or provider != OWN_PROVIDER:
        how = (
            method
            if isinstance(method, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", method)
            else "another way"
        )
        return (
            "The Claude Code program is signed in, but not by your own subscription (it "
            f"says: {how}). This door seats a model only on the player's own subscription "
            "sign-in, never on a key or another provider."
        )
    return None


def seat_command(
    cli: str,
    root: Path,
    game: str,
    station: str,
    ship: str,
    model: str,
    *,
    harbour_mcp: str = "",
) -> list[str]:
    """The argv of one seat's session. Every name the owner or a scenario gave (the
    station, the ship, the model) is one item of the bridge's own argument list, inside
    one JSON argument, so that no name can become a switch of either program. The opening
    words are not here: they are given on the session's standard input (`seat_words`),
    so that they cannot be read as the value of a switch that takes a list."""
    from freesail.agents.mcp_server import WAIT_CEILING_MAX_S

    bridge_args = [
        "-m",
        "freesail.agents.mcp_server",
        f"--game={game}",
        f"--station={station}",
        f"--ship={ship}",
        f"--model-name={model}",
        f"--wait={WAIT_CEILING_MAX_S:g}",
    ]
    if harbour_mcp:
        bridge_args.append(f"--harbour-mcp={harbour_mcp}")
    servers = {
        "mcpServers": {
            SERVER: {
                "type": "stdio",
                # the interpreter the harbour itself runs under, never one found by name
                "command": sys.executable,
                "args": bridge_args,
                "env": {"PYTHONPATH": str(root), "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"},
                # the program's limit on one call, in milliseconds: a little longer than
                # the bridge's own wait, so that a held call returns of itself and is
                # never cut (the program's default cuts an idle call at thirty minutes)
                "timeout": int((WAIT_CEILING_MAX_S + 30) * 1000),
            }
        }
    }
    argv = [cli, *CONFINING_FLAGS]
    for flag, value in CONFINING_VALUES:
        argv.extend((flag, value))
    argv.extend(("--disallowedTools", ",".join(DENIED_TOOLS)))
    argv.extend(("--settings", json.dumps(CONFINING_SETTINGS)))
    argv.extend(("--model", model))
    argv.extend(("--mcp-config", json.dumps(servers, ensure_ascii=False)))
    return argv


def seat_words(harbour_mcp: str = "") -> str:
    """The seat's opening words, the same invitation the other command-line door gives
    (truth 7-980): given on the session's standard input."""
    return SEAT_PROMPT + (ASK_OWNER_WORDS if harbour_mcp else "")


# What may stand for an address or a long secret in a line the program wrote of itself:
# such a line is shown to the owner with these blanked, since nobody knows what it says.
_ADDRESS = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_LONG_RUN = re.compile(r"[A-Za-z0-9_\-]{32,}")
SHOWN_AT_MOST = 2000


def _plain(text: Any) -> str:
    """Words of the program's or the model's as the pane shows them: one line, bounded,
    with anything shaped like an address or a long secret blanked."""
    said = " ".join(str(text).split())
    said = _LONG_RUN.sub("<a long run of characters>", _ADDRESS.sub("<an address>", said))
    return said if len(said) <= SHOWN_AT_MOST else said[:SHOWN_AT_MOST] + " ..."


def _name(text: Any) -> str:
    """A name the program reports (a model, a tool, a server, an add-on) as the pane shows
    it: whole, since consent and the refusals turn on its exact letters, but one line,
    bounded, and with anything shaped like an address blanked."""
    said = _ADDRESS.sub("<an address>", " ".join(str(text).split()))
    return said if len(said) <= 160 else said[:160] + " ..."


def _names(value: Any) -> list[str] | None:
    """A list of names from the program's report: strings, or objects with a name. None
    where the report holds no such list."""
    if not isinstance(value, list):
        return None
    out = []
    for item in value:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict) and isinstance(item.get("name"), str):
            out.append(item["name"])
        else:
            out.append("(unnamed)")
    return out


class Watch:
    """The reader of a seat's session, one line of the program's output at a time. The
    program writes one JSON object a line; none is shown raw. From the first report it
    decides whether the seat is exactly what was asked (`admitted`), or says in plain
    words why not (`refusal`); after it, it watches for a model other than the one named
    and for a tool that is not the game's. `line` returns what the pane shows."""

    def __init__(self, model: str):
        self.model = model
        self.admitted = False
        self.refusal = ""
        self._reported = False

    def _refuse(self, why: str) -> None:
        if not self.refusal:
            self.refusal = why

    def line(self, raw: str) -> list[str]:
        raw = raw.strip()
        if not raw:
            return []
        try:
            event = json.loads(raw)
        except ValueError:
            event = None
        if not isinstance(event, dict):
            return [f"program> {_plain(raw)}"]
        kind, subtype = event.get("type"), event.get("subtype")
        if kind == "system" and subtype == "init":
            return self._first_report(event)
        if "fallback" in str(subtype or "") or "fallback_model" in event:
            other = _name(event.get("fallback_model") or "another model")
            self._refuse(
                f"the program switched the session to another model ({other}); consent is "
                f"kept for {self.model} and for no other"
            )
            return []
        if kind == "assistant":
            return self._message(event.get("message"))
        if kind == "user":
            return self._results(event.get("message"))
        if kind == "result":
            return self._result(event)
        return []

    def _first_report(self, event: dict[str, Any]) -> list[str]:
        self._reported = True
        found: list[str] = []
        wrong: list[str] = []
        listed: list[str] = []  # the whole of a list that differed, to paste back
        model = event.get("model")
        found.append(f"the model answering: {_name(model) if model else 'not reported'}")
        if model != self.model:
            wrong.append(
                f"the model answering is {_name(model) if model else 'not reported'}, and "
                f"the model asked for is {self.model} (consent is kept by the exact name: "
                "set the door's model to the name the program reports, if that is the "
                "model you mean)"
            )
        tools = _names(event.get("tools"))
        if tools is None:
            found.append("its tools: not reported")
            wrong.append("the program did not report the session's tools")
        else:
            ours = [t for t in tools if t.startswith(TOOL_PREFIX)]
            others = sorted(t for t in tools if not t.startswith(TOOL_PREFIX))
            found.append(f"its tools: {len(ours)} of the game's, {len(others)} other")
            if others:
                wrong.append(
                    "the session has tools that are not the game's (asked for: the game's "
                    f"own alone, each named {TOOL_PREFIX}...; found besides: "
                    + ", ".join(map(_name, others))
                    + ")"
                )
                listed.append(
                    "Every tool the program reported for this session: "
                    + ", ".join(map(_name, tools))
                    + "."
                )
            if not ours:
                wrong.append("the session has none of the game's tools")
        servers = event.get("mcp_servers")
        if not isinstance(servers, list):
            found.append("its tool servers: not reported")
            wrong.append("the program did not report the session's tool servers")
        else:
            said = [
                (str(s.get("name")), str(s.get("status"))) for s in servers if isinstance(s, dict)
            ]
            found.append(
                "its tool servers: "
                + (", ".join(f"{_name(n)} ({_name(s)})" for n, s in said) or "none")
            )
            if [n for n, _ in said] != [SERVER]:
                wrong.append("the session's tool servers are not the game's one server alone")
            elif said[0][1] != "connected":
                wrong.append(
                    "the game's tool server is not connected (the program says: "
                    f"{_name(said[0][1])})"
                )
        plugins = _names(event.get("plugins"))
        if plugins is None:
            found.append("its add-ons: not reported by this version")
        else:
            found.append("its add-ons: " + (", ".join(map(_name, plugins)) or "none"))
            if plugins:
                wrong.append("the session loaded add-ons: " + ", ".join(map(_name, plugins)))
        source = event.get("apiKeySource")
        if source is None:
            found.append("a key's source: not reported by this version")
        else:
            found.append(f"a key's source: {_name(source)}")
            if source != "none":
                wrong.append(
                    f"the session is on a key ({_name(source)}) and not on your own "
                    "subscription sign-in"
                )
        shown = ["The program's first report of this session: " + "; ".join(found) + "."]
        shown.append(
            "Asked of the program and not shown by its report (so not confirmed here): no "
            "hooks, no switching of the model on a flagged request, no messages from your "
            "other sessions."
        )
        shown += listed
        if wrong:
            self._refuse("; ".join(wrong))
        else:
            self.admitted = True
            shown.append("It is what was asked: the seat is admitted to the game.")
        return shown

    def _message(self, message: Any) -> list[str]:
        if not self._reported:
            self._refuse("the model spoke before the program had reported the session")
            return []
        if not isinstance(message, dict):
            return []
        model = message.get("model")
        if model is not None and model != self.model:
            self._refuse(
                f"a message was written by another model ({_name(model)}); consent is kept "
                f"for {self.model} and for no other"
            )
            return []
        shown = []
        for part in message.get("content") or []:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "text" and str(part.get("text") or "").strip():
                shown.append(f"model> {_plain(part['text'])}")
            elif part.get("type") == "tool_use":
                name = str(part.get("name") or "")
                if not name.startswith(TOOL_PREFIX):
                    self._refuse(f"the model called a tool that is not the game's ({_name(name)})")
                    continue
                shown.append(f"model calls {name[len(TOOL_PREFIX) :]}")
        return shown

    def _results(self, message: Any) -> list[str]:
        shown = []
        for part in (message.get("content") if isinstance(message, dict) else None) or []:
            if (
                isinstance(part, dict)
                and part.get("type") == "tool_result"
                and part.get("is_error")
            ):
                shown.append(
                    "The program answered a call of the game's with an error of its own: "
                    + _plain(json.dumps(part.get("content"), ensure_ascii=False))
                )
        return shown

    def _result(self, event: dict[str, Any]) -> list[str]:
        ended = _plain(event.get("subtype") or "ended")
        if event.get("is_error"):
            return [
                f"The session ended with an error ({ended}): {_plain(event.get('result') or '')}"
            ]
        return [f"The session ended ({ended})."]
