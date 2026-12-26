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
from freesail.settings import CLAUDE_EFFORT_UNSET, CLAUDE_EFFORTS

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
# the one named: the program's whole families (its maker's, its own, its tool servers'),
# and these names besides; the keys of the game's other doors are withheld with them
# (`seat_env`). Nobody here knows every variable the program reads, so the families go
# whole, and the few kept are named with their reason.
WITHHELD_PREFIXES = ("ANTHROPIC_", "CLAUDE_", "MCP_")
WITHHELD_ENV = ("AWS_BEARER_TOKEN_BEDROCK", "NODE_OPTIONS", "BUN_OPTIONS")
# Kept of those families: where the player's own sign-in lies when the player has moved
# the program's folder (without it the program would not find the sign-in the door is
# for), and where the program finds the shell it needs to start at all on Windows.
KEPT_ENV = ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH")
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
PERMISSION_MODE = "dontAsk"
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
    ("--permission-mode", PERMISSION_MODE),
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
    """Where the program is looked for, in words that hold no folder of the person's own
    (a refusal is pasted back to the project): the path the owner set, and only there
    when one is set; else the place its maker's installer puts it (which leaves the PATH
    alone), then the PATH. The door does not lean on the PATH: on the owner's machine
    the installer's place was not on it."""
    name = PROGRAM + ".exe" if os.name == "nt" else PROGRAM
    if configured.strip():
        return ["the path in Settings"]  # the owner's own path, and nowhere else
    sep = "\\" if os.name == "nt" else "/"
    return [f"{name} in .local{sep}bin under your user's folder", f"{name} on the PATH"]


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
    if not configured.strip() and not searching():
        return (
            "The Claude Code program was not looked for: the harbour is running under a "
            f"test runner's mark (the variable {TEST_MARK} is set), and then starts only a "
            "program whose full path is in Settings. Put the path there, or start the "
            "harbour without that variable."
        )
    return (
        "The Claude Code program was not found. Looked for: "
        + "; ".join(places(configured))
        + ". Put its full path in Settings, or correct the one there (the maker's installer "
        "leaves the PATH alone)."
    )


def seat_env(env: Mapping[str, str]) -> dict[str, str]:
    """The environment a seat's process is given: what the harbour has, less every
    variable that could put the session on a key, another endpoint, provider or model
    (`WITHHELD_*`, but `KEPT_ENV`), less the keys of the game's other doors, with the
    door's own few set (`SET_ENV`)."""
    from freesail.agents import api, codex

    gone = set(WITHHELD_ENV) | set(api.OTHER_DOORS_KEY_ENV) | set(codex.WITHHELD_ENV)
    out = {
        k: v
        for k, v in env.items()
        if k in KEPT_ENV or (k not in gone and not k.startswith(WITHHELD_PREFIXES))
    }
    out.update(SET_ENV)
    return out


# The ways of signing in the program's documentation names: only these are ever shown of
# the program's word for its sign-in (anything else is "another way": the word is the
# program's, and nobody here knows what an unknown one holds). The services likewise.
KNOWN_METHODS = (
    "none",
    OWN_SUBSCRIPTION,
    "oauth_token",
    "api_key",
    "api_key_helper",
    "third_party",
)
KNOWN_PROVIDERS = (OWN_PROVIDER, "bedrock", "vertex", "foundry")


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
    except (ValueError, RecursionError):
        pass
    del result
    logged_in, method, provider = three
    if logged_in is not True:
        return (
            "Sign the Claude Code program in with your own subscription before seating a "
            "model through it (run it once in a terminal and use its login)."
        )
    if method != OWN_SUBSCRIPTION:
        how = method if method in KNOWN_METHODS else "another way"
        return (
            "The Claude Code program is signed in, but not by your own subscription (the "
            f"program says its sign-in is by: {how}). This door seats a model only on the "
            "player's own subscription sign-in, never on a key or another provider. Sign "
            "the program in with your subscription (its own login), and start the seat again."
        )
    if provider != OWN_PROVIDER:
        which = provider if provider in KNOWN_PROVIDERS else "another service"
        return (
            "The Claude Code program is signed in by your subscription, but it says the "
            f"service it would use is not its maker's own (the program says: {which}). This "
            "door seats a model only with the maker's own service. Look in the program's "
            "own settings for a provider chosen there, and start the seat again."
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
    effort: str = "",
) -> list[str]:
    """The argv of one seat's session. `effort` is the reasoning effort asked of the
    program for this one session (`--effort=LEVEL`, one of `settings.CLAUDE_EFFORTS`), or
    empty or `unset` to say nothing of it and leave the program's own default for the
    model. Every name the owner or a scenario gave (the
    station, the ship, the model) is one item of the bridge's own argument list, inside
    one JSON argument, and the model's name is one item with its switch, so that no name
    can become a switch of either program; a model's name that begins with a dash is
    refused besides. The opening words are not here: they are given on the session's
    standard input (`seat_words`), so that they cannot be read as the value of a switch
    that takes a list."""
    from freesail.agents.mcp_server import WAIT_CEILING_MAX_S

    if model.startswith("-"):
        raise ValueError("a model's name does not begin with a dash")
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
    argv.append(f"--model={model}")
    if effort and effort != CLAUDE_EFFORT_UNSET:
        if effort not in CLAUDE_EFFORTS:
            raise ValueError("an effort is one of the program's own levels")
        argv.append(f"{EFFORT_FLAG}={effort}")
    argv.extend(("--mcp-config", json.dumps(servers, ensure_ascii=False)))
    return argv


# The program's switch for the reasoning effort of one session, and what the pane says of
# it. By the program's documentation the effort in force is in neither its first report
# nor its last, and a variable of its own in the environment would overrule the switch;
# the seat is not handed that variable (`seat_env` withholds every name that begins
# CLAUDE_ but the two it keeps), and the pane says what was asked, never what is in force.
EFFORT_FLAG = "--effort"
EFFORT_ASKED_WORDS = (
    "== Asked of the program for this session: the reasoning effort {effort}. The program "
    "does not report the effort it uses, so the harbour cannot check it; where the model "
    "has no such level, the program takes the nearest below it and says nothing. =="
)
EFFORT_UNSET_WORDS = (
    "== Nothing is asked of the program about reasoning effort for this session: its own "
    "default for the model stands, which the program does not report. =="
)


def effort_words(effort: str) -> str:
    """The pane's line on the effort a session was started with: what was asked."""
    if not effort or effort == CLAUDE_EFFORT_UNSET:
        return EFFORT_UNSET_WORDS
    return EFFORT_ASKED_WORDS.format(effort=effort)


# The door's own switches, by name: a line of the program's own that the harbour does not
# show is still said to name one of these where it does, so that a switch the program has
# renamed or refuses can be found without the line being shown.
OWN_SWITCHES = (
    *CONFINING_FLAGS,
    *(flag for flag, _ in CONFINING_VALUES),
    "--disallowedTools",
    "--settings",
    "--model",
    "--effort",
    "--mcp-config",
)


def seat_words(harbour_mcp: str = "") -> str:
    """The seat's opening words, the same invitation the other command-line door gives
    (truth 7-980): given on the session's standard input."""
    return SEAT_PROMPT + (ASK_OWNER_WORDS if harbour_mcp else "")


def game_tools(station: str = "") -> frozenset[str]:
    """The names of the tools the game's own bridge offers a seat the harbour started at
    `station`, as the program reports them (each with the server's prefix): the bridge's
    own list, not a prefix, so that a tool of another server that took the game's name is
    not counted as the game's. The director's has tools no other station has (the truth and
    the world's orders) and is without some of theirs: judged by a ship's list, every
    session at the director's station was refused for the game's own tools (the owner, 23
    December)."""
    from freesail.agents.agent import DIRECTOR
    from freesail.agents.mcp_server import offered_names

    names = offered_names(launched=True, harbour=True, director=station == DIRECTOR)
    return frozenset(TOOL_PREFIX + name for name in names)


# What may stand for an address or a long secret in words of the model's own, which the
# pane shows: these are blanked. (A line of the program's own is not shown at all.)
_ADDRESS = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_LONG_RUN = re.compile(r"[A-Za-z0-9_\-]{32,}")
SHOWN_AT_MOST = 2000
# A version as the pane shows it: it begins with a digit, and is short and plain.
_VERSION = re.compile(r"[0-9][0-9A-Za-z.+_-]{0,39}")
# A name the program reports is shown only where it is one plain word (a tool's, a
# server's, an add-on's) or a model's name as such names are written; anything else may
# hold what is the person's own (a folder, a name), and is not shown.
_PLAIN_WORD = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.:-]{0,99}")
_MODEL_NAME = re.compile(r"[A-Za-z0-9_<][A-Za-z0-9_.:<>\[\]-]{0,119}")
NOT_SHOWN_NAME = "(a name the harbour does not show)"
# The words the documentation gives for a tool server's state, a key's source, a
# permission mode and a session's ending: only these are shown, else "another".
KNOWN_STATUSES = ("connected", "failed", "needs-auth", "pending", "disabled")
KNOWN_SOURCES = ("none", "user", "project", "org", "temporary")
KNOWN_MODES = ("default", "manual", "acceptEdits", "plan", "auto", "dontAsk", "bypassPermissions")
KNOWN_ENDINGS = (
    "success",
    "error_max_turns",
    "error_during_execution",
    "error_max_budget_usd",
    "error_max_structured_output_retries",
)
# The program's own built-in parts, which its report lists among the add-ons: every one
# is named with this at its head. The door cannot start the program without them and does
# not govern them (the lead's ruling of 22 December 2026, on the owner's word and a study
# of the program's documentation: no list by name, since the set changes with nearly
# every version). An add-on of any other name is the player's or another's, and refuses.
BUILT_IN_ADD_ON = "cc-plugin-"
# The one tool of the program's own that may be listed though its built-in tools are
# asked off, where a tool server remains (the documentation says so): it can only end
# the conversation.
ENDS_THE_CONVERSATION = "EndConversation"
# What the pane says of what the door asks and cannot prove.
ASKED_NOT_PROVED = (
    "The program reads its own configuration and its sign-in as it always does. The door "
    "has asked it to leave out your settings, memory and instruction files, to run no "
    "hooks, to refuse a flagged request in place of switching the model, and to take no "
    "messages from your other sessions; its report does not show whether it did, so the "
    "door cannot prove it."
)
# Said where a session ends with an error before any message of the model's. The
# program's documentation says that its "bare" mode "will become the default" for
# sessions of this kind in a future release, and that mode does not use a subscription
# sign-in: the door's check before the start asks the program whether it is signed in,
# which would still say yes, and the session would then fail in words the pane does not
# show. So the pane says what a player can act on.
NO_WORD_OF_THE_MODELS = (
    "No message of the model's came before the session ended. It may be a limit of your "
    "subscription's use, a model's name the program does not take, no connection, or a "
    "version that runs a session of this kind without your sign-in (its maker has said a "
    "later version will, and this door then cannot seat a model). Run the program "
    "yourself in a terminal to see what it says, and tell the project its version."
)
BUILT_IN_WORDS = (
    "By their names, those add-ons are the program's own built-in parts, which the door "
    "cannot start the program without and does not govern. (The door knows them by the "
    "name alone: an add-on of your own under such a name would be listed with them.)"
)
# The name under which the program writes messages of its own, which no model wrote (as
# at a usage limit).
PROGRAMS_OWN_NAMES = ("<synthetic>",)

# What a refusal ends with: what to do, in a sentence.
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


def _plain(text: Any) -> str:
    """Words of the model's as the pane shows them: one line, bounded, with anything
    shaped like an address or a long secret blanked."""
    said = " ".join(str(text).split())
    said = _LONG_RUN.sub("<a long run of characters>", _ADDRESS.sub("<an address>", said))
    return said if len(said) <= SHOWN_AT_MOST else said[:SHOWN_AT_MOST] + " ..."


def _name(text: Any) -> str:
    """A name the program reports (a tool, a server, an add-on) as the pane shows it:
    whole where it is one plain word, since the refusals turn on its exact letters; not
    shown otherwise."""
    return text if isinstance(text, str) and _PLAIN_WORD.fullmatch(text) else NOT_SHOWN_NAME


def _model(text: Any) -> str:
    """A model's name as the pane shows it: whole where it is written as such names are
    (consent turns on its exact letters); not shown otherwise."""
    return text if isinstance(text, str) and _MODEL_NAME.fullmatch(text) else NOT_SHOWN_NAME


def _known(text: Any, known: tuple[str, ...]) -> str:
    """One of the documented words, or "another"."""
    return text if isinstance(text, str) and text in known else "another"


def _not_shown(what: str, text: Any) -> str:
    """The pane's words for text of the program's own, which is never shown: that it was
    written, how long it is, and which of the door's own switches it names, if any."""
    text = text if isinstance(text, str) else json.dumps(text, ensure_ascii=False)
    named = [s for s in OWN_SWITCHES if re.search(re.escape(s) + r"(?![A-Za-z-])", text)]
    return (
        f"{what} that the harbour does not show ({len(text)} characters)"
        + (f"; it names the door's own {', '.join(named)}" if named else "")
        + "."
    )


def _places(listed: Any, names: list[str]) -> str:
    """What kind of place the report gives beside each of the named add-ons, and never
    the place itself: none, a word, or a folder."""
    kinds = {"none": 0, "a word": 0, "a folder": 0}
    for item in listed if isinstance(listed, list) else []:
        if isinstance(item, str):
            name, path = item, None
        elif isinstance(item, dict):
            name, path = item.get("name"), item.get("path")
        else:
            continue
        if name not in names:
            continue
        if not isinstance(path, str) or not path:
            kinds["none"] += 1
        elif "/" in path or "\\" in path:
            kinds["a folder"] += 1
        else:
            kinds["a word"] += 1
    said = ", ".join(f"{n} {kind}" for kind, n in kinds.items() if n)
    return f"The place the report gives for each: {said}."


class _Unknown(Exception):
    """A field of the report in a shape the door does not know."""


def _names(value: Any, what: str) -> list[str]:
    """A list of names from the program's report: strings, or objects with a name.
    Anything else is a shape the door does not know."""
    if not isinstance(value, list):
        raise _Unknown(what)
    out = []
    for item in value:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict) and isinstance(item.get("name"), str):
            out.append(item["name"])
        else:
            raise _Unknown(what)
    return out


class Watch:
    """The reader of a seat's session, one line of the program's output at a time. The
    program writes one JSON object a line; no line is shown as it came, and a line that
    is no such object is not shown at all. From the first report it decides whether the
    seat is exactly what was asked (`admitted`), or says in plain words why not
    (`refusal`); after it, it watches for a model other than the one named and for a tool
    that is not the game's. `line` returns what the pane shows.

    A refusal is final: no line is read after one, and nothing admits a seat that was
    refused. A line the watch cannot read (whatever went wrong in reading it) is a
    refusal: the watch fails shut."""

    def __init__(self, model: str, tools: frozenset[str] | None = None):
        self.model = model
        self.tools = game_tools() if tools is None else tools
        self.admitted = False
        self.refusal = ""
        self.reported = False
        self.spoke = False  # whether a message of the model named has been seen

    def _refuse(self, why: str, do: str = DO_COPY) -> None:
        if not self.refusal:
            self.refusal = f"{why}. {do}"
            self.admitted = False

    def unread(self) -> None:
        """A line that could not be read at all: the seat is refused."""
        self._refuse("the program wrote a line the harbour could not read")

    def too_long(self, at_most: int) -> None:
        """A line longer than the harbour reads: not waited for, and not read."""
        self._refuse(
            f"the program wrote a line longer than {at_most} characters, which is not read"
        )

    def stream_closed(self) -> None:
        """The program's output has ended and the program runs on: it is no longer
        watched, so the seat is not kept."""
        self._refuse(
            "the program closed its output and went on running, so the harbour can no "
            "longer read what the session does",
            DO_AGAIN,
        )

    def error_lines(self, lines: list[str]) -> list[str]:
        """The program's error output, when it has ended: told in one line (how many
        lines, how long together, which of the door's own switches they name), and
        never shown."""
        if not lines:
            return []
        text = "\n".join(line.strip() for line in lines)
        named = [s for s in OWN_SWITCHES if re.search(re.escape(s) + r"(?![A-Za-z-])", text)]
        return [
            f"The program wrote {len(lines)} line{'s' if len(lines) != 1 else ''} on its error "
            f"output that the harbour does not show ({len(text)} characters in all)"
            + (f"; they name the door's own {', '.join(named)}" if named else "")
            + "."
        ]

    def never_reported(self, seconds: float) -> None:
        """The session's first report has not come in the time allowed."""
        if not self.reported:
            self._refuse(
                f"the program made no report of the session in {seconds:g} seconds, so "
                "nothing of the game was given to it",
                "If the program's own window opens and asks something when you run it "
                "yourself, answer it there first; then start the seat again, and if it "
                "happens again copy this pane to the project.",
            )

    def line(self, raw: str) -> list[str]:
        if self.refusal:
            return []  # a refusal is final: nothing after it is read
        try:
            return self._line(raw)
        except Exception:  # whatever it was: not read, so not trusted
            self.unread()
            return []

    def _line(self, raw: str) -> list[str]:
        raw = raw.strip()
        if not raw:
            return []
        try:
            event = json.loads(raw)
        except ValueError:
            event = None
        if not isinstance(event, dict):
            if self.admitted and "{" in raw:
                # after admission, a line that is no report and yet holds one (a message
                # with other text before it, two in one line, one inside a list): what
                # it holds was not read, so it is not trusted
                self._refuse(
                    "the program wrote a line that is not a report of its own and holds "
                    "one, which the harbour could not read as it must"
                )
                return []
            return [_not_shown("The program wrote a line of its own", raw)]
        kind, subtype = event.get("type"), event.get("subtype")
        if kind == "system" and subtype == "init":
            return self._first_report(event)
        if "fallback" in str(subtype or "") or "fallback_model" in event:
            other = _model(event.get("fallback_model") or "another model")
            self._refuse(
                f"the program switched the session to another model ({other}); consent is "
                f"kept for {self.model} and for no other",
                DO_AGAIN,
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
        if self.reported:
            # a second report of a session already admitted: judged as the first was
            self.admitted = False
        self.reported = True
        found: list[str] = []
        wrong: list[str] = []
        do: list[str] = []
        listed: list[str] = []  # the whole of a list that differed, to paste back

        def unknown(field: str, said: str) -> None:
            found.append(f"{said}: in a shape the harbour does not know")
            wrong.append(
                f"the program's report gives `{field}` in a shape the harbour does not "
                "know, or not at all"
            )

        version = event.get("claude_code_version", event.get("version"))
        found.append(
            "the program's version: "
            + (
                version
                if isinstance(version, str) and _VERSION.fullmatch(version)
                else "not reported"
            )
        )
        model = event.get("model")
        named = isinstance(model, str) and bool(model)
        found.append(f"the model answering: {_model(model) if named else 'not reported'}")
        if model != self.model:
            wrong.append(
                f"the model answering is {_model(model) if named else 'not reported'}, and "
                f"the model asked for is {self.model} (consent is kept by the exact name, "
                "letter for letter)"
            )
            if named:
                do.append(DO_NAME)
        try:
            tools = _names(event.get("tools"), "tools")
        except _Unknown:
            unknown("tools", "its tools")
        else:
            ours = [t for t in tools if t in self.tools]
            ends = ENDS_THE_CONVERSATION in tools
            others = sorted(t for t in tools if t not in self.tools and t != ENDS_THE_CONVERSATION)
            found.append(
                f"its tools: {len(ours)} of the game's, {len(others)} other"
                + (
                    f" (and the program's own {ENDS_THE_CONVERSATION}, which can only end "
                    "the conversation)"
                    if ends
                    else ""
                )
            )
            if others:
                wrong.append(
                    "the session has tools that are not the game's (asked for: the game's "
                    "own alone, by the names its bridge gives; found besides: "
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
        if not isinstance(servers, list) or not all(
            isinstance(s, dict) and isinstance(s.get("name"), str) for s in servers
        ):
            unknown("mcp_servers", "its tool servers")
        else:
            said = [(s["name"], str(s.get("status"))) for s in servers]
            found.append(
                "its tool servers: "
                + (
                    ", ".join(f"{_name(n)} ({_known(s, KNOWN_STATUSES)})" for n, s in said)
                    or "none"
                )
            )
            if [n for n, _ in said] != [SERVER]:
                wrong.append("the session's tool servers are not the game's one server alone")
            elif said[0][1] != "connected":
                wrong.append(
                    "the game's tool server is not connected (the program says: "
                    f"{_known(said[0][1], KNOWN_STATUSES)})"
                )
        if event.get("mcp_server_errors"):
            wrong.append("the program reports errors of its tool servers (`mcp_server_errors`)")
        built_in: list[str] = []
        try:
            plugins = _names(event.get("plugins"), "plugins")
        except _Unknown:
            unknown("plugins", "its add-ons")
        else:
            found.append("its add-ons: " + (", ".join(map(_name, plugins)) or "none"))
            built_in = [p for p in plugins if p.startswith(BUILT_IN_ADD_ON)]
            foreign = [p for p in plugins if not p.startswith(BUILT_IN_ADD_ON)]
            if foreign:
                wrong.append(
                    "the session loaded add-ons that are not parts of the program itself: "
                    + ", ".join(map(_name, foreign))
                )
        source = event.get("apiKeySource")
        if not isinstance(source, str) or not source:
            unknown("apiKeySource", "a key's source")
        else:
            found.append(f"a key's source: {_known(source, KNOWN_SOURCES)}")
            if source != "none":
                wrong.append(
                    "the session is on a key (the program says its source is: "
                    f"{_known(source, KNOWN_SOURCES)}) and not on your own "
                    "subscription sign-in"
                )
                do.append(DO_SIGN_IN)
        # required, as the add-ons and the key's source are: the owner's first start
        # showed the field under this name (22 December 2026, version 2.1.355)
        mode = event.get("permissionMode")
        if not isinstance(mode, str) or not mode:
            unknown("permissionMode", "its permission mode")
        else:
            found.append(f"its permission mode: {_known(mode, KNOWN_MODES)}")
            if mode != PERMISSION_MODE:
                wrong.append(
                    f"the session's permission mode is {_known(mode, KNOWN_MODES)}, and the "
                    f"one asked for is {PERMISSION_MODE}"
                )
        # shown for the record of what a version reports, and not judged: with no tool
        # but the game's none of these can act
        for field, said in (
            ("skills", "skills"),
            ("slash_commands", "slash commands"),
            ("agents", "agents"),
        ):
            listed_there = event.get(field)
            found.append(
                f"its {said}: "
                + (str(len(listed_there)) if isinstance(listed_there, list) else "not reported")
            )
        shown = ["The program's first report of this session: " + "; ".join(found) + "."]
        if built_in:
            shown.append(BUILT_IN_WORDS + " " + _places(event.get("plugins"), built_in))
        shown.append(ASKED_NOT_PROVED)
        shown += listed
        if wrong:
            if len(do) < len(wrong):
                do.append(DO_COPY)
            self._refuse("; ".join(wrong), " ".join(dict.fromkeys(do)))
        elif not self.refusal:
            self.admitted = True
            shown.append("It is what was asked: the seat is admitted to the game.")
        return shown

    def _message(self, message: Any) -> list[str]:
        if not self.reported:
            self._refuse("the model spoke before the program had reported the session")
            return []
        if not isinstance(message, dict):
            raise _Unknown("message")
        model = message.get("model")
        content = message.get("content")
        if content is None:
            content = []
        if not isinstance(content, list):
            raise _Unknown("content")
        # a call is any part whose type ends in "tool_use", however the program types it
        # (a tool of the service's own, a tool of another server): none is passed over
        calls = [
            p for p in content if isinstance(p, dict) and str(p.get("type")).endswith("tool_use")
        ]
        if model in PROGRAMS_OWN_NAMES and not calls:
            # the program's own words under its placeholder name, which no model wrote
            # (as at a usage limit): told, and not shown; a call under that name is not
            # the program's own words, and is judged as another model's below
            return [
                _not_shown(
                    f"The program wrote a message of its own (under the name {model}, "
                    "which is no model's; it may say why the session cannot go on, as at "
                    "a limit of your subscription's use: the program's own window says "
                    "it when you run it yourself)",
                    [p.get("text") for p in content if isinstance(p, dict)],
                )
            ]
        if model is None:
            # consent is by the exact name: a message that names no writer is nobody's
            self._refuse(
                "a message was written that names no model as its writer; consent is kept "
                f"for {self.model} and for no other",
                DO_AGAIN,
            )
            return []
        if model != self.model:
            written = _model(model)
            if isinstance(model, str) and (
                model.lower().startswith(self.model.lower())
                or self.model.lower().startswith(model.lower())
            ):
                self._refuse(
                    f"a message was written under the name {written}, and the name asked "
                    f"for and first reported is {self.model}: the two differ only by an "
                    "ending or by the size of their letters, and consent is kept by the "
                    "exact name, so the session is stopped",
                    "If the two are one model, copy this pane to the project: the door "
                    "must learn which of the two names the program means.",
                )
            else:
                self._refuse(
                    f"a message was written by another model ({written}); consent is kept "
                    f"for {self.model} and for no other",
                    DO_AGAIN,
                )
            return []
        self.spoke = True
        shown = []
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "text" and str(part.get("text") or "").strip():
                shown.append(f"model> {_plain(part['text'])}")
            elif str(part.get("type")).endswith("tool_use"):
                name = part.get("name")
                if part.get("type") == "tool_use" and name == ENDS_THE_CONVERSATION:
                    shown.append(
                        f"model calls {ENDS_THE_CONVERSATION} (the program's own: it ends "
                        "the conversation)"
                    )
                    continue
                if part.get("type") != "tool_use" or name not in self.tools:
                    self._refuse(f"the model called a tool that is not the game's ({_name(name)})")
                    return []
                shown.append(f"model calls {name[len(TOOL_PREFIX) :]}")
        return shown

    def _results(self, message: Any) -> list[str]:
        shown = []
        content = message.get("content") if isinstance(message, dict) else None
        for part in content if isinstance(content, list) else []:
            if (
                isinstance(part, dict)
                and part.get("type") == "tool_result"
                and part.get("is_error")
            ):
                shown.append(
                    _not_shown(
                        "A call of the game's was answered with an error, in words",
                        part.get("content"),
                    )
                )
        return shown

    def _result(self, event: dict[str, Any]) -> list[str]:
        subtype = event.get("subtype")
        ended = subtype if subtype in KNOWN_ENDINGS else "ended"
        shown = []
        usage = event.get("modelUsage")
        others = [m for m in usage if m != self.model] if isinstance(usage, dict) else []
        if others:
            # told, and not a refusal: it may be a call of the program's own, and no
            # message of another model's was seen
            shown.append(
                "The program's account of the session names another model in its use ("
                + ", ".join(map(_model, others))
                + "): no message by it was seen. Tell the project."
            )
        if event.get("is_error") and not self.spoke:
            # an error before the model has said anything: most often the sign-in
            shown.append(NO_WORD_OF_THE_MODELS)
        if event.get("is_error"):
            return shown + [
                _not_shown(
                    f"The session ended with an error ({ended}), in words of the program's",
                    event.get("result") or "",
                )
            ]
        return shown + [f"The session ended ({ended})."]
