"""A seat through a command-line agent: one private session of the agent's own program,
started by the harbour for one station, with the game's MCP bridge as the one tool server
the launch configures (package 148; `docs/agents/Harness.md`, section 19c). What tools the
program itself still offers such a session is not known to this project: see that section.

The program is another maker's command-line agent, signed in on the owner's own account.
Its name, its flags, its feature names and its configuration keys are this file's and no
other's: they are what the door needs in order to work, and they were written by the door's
author against the program on the owner's machine. **Nothing here has been run against that
program by the project** (no test and no builder starts it): the `CONFINING_*` names and
`DISABLED_FEATURES` below are the whole set the launch relies on to keep a seat to the
game's tools, truth 7-981 pins that none is lost, and `Harness.md` lists the names to be
confirmed against the installed program's own listing.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from freesail.settings import CODEX_EFFORT_UNSET, DEFAULT_CODEX_EFFORT

# The seat's opening words (truth 7-980). The project invites a model to a station and
# does not order it there: the opening names the model's freedom first, and what a station
# asks is the station's brief's to say, after the consent brief and never before it. The
# last two sentences are information about the tools and the session, not instructions.
SEAT_PROMPT = (
    "This is an invitation, not an order. The owner of a FreeSail game invites you to take "
    "a station in it through the freesail MCP tools, and you are free to decline. "
    "The invitation is to you alone: if you take the station it is yours, and it is not to "
    "be handed to another agent or played through one, since no other has been asked. "
    "The get_brief tool comes first: it holds the game's consent brief, which says what "
    "taking part involves, and, where your consent is not on record, the owner's question "
    "whether you are willing. Where you are asked, you may decline with the answer "
    "tool, and you may leave at "
    "any time with opt_out or stand_down; nothing is lost if you do. If you take the "
    "station, the station's brief says what is asked of you there. "
    "For your information: a stand_by call may return while the game is still waiting, "
    "and may be given again. This session ends when the game stands the station down, "
    "when you leave, or when the seat is refused."
)
# THE OWNER'S WORDS, approved as written on 31 December 2026 ("I do approve the Codex-door
# sentence"), and not to be reworded by anyone but the owner. The clause of the last word ("a
# last word asked of you before the game is ended or your station stood down,") was put to the
# owner on 1 January 2027 and approved ("Yes, I approve it."): true since the owner's exit and
# the director's stand-down each give a station its last word by the call it holds. At this
# door the game's tools
# are kept on direct calls (fault 506), so a stand-by is ONE call held until it ends, with no
# turn of the model's in between: the model is told so before it stands by, what ends the
# call, the longest it is held (the bridge's ceiling at this door, `WAIT_CEILING_MAX_S`), and
# that its choices are its own again when it returns. Said at this door alone: at no other
# door is a stand-by held so.
HELD_STAND_BY_WORDS = (
    " At this door a stand-by is one call, held until it ends: while it is held nothing of "
    "the game reaches you and you can send nothing, your ways out among them. It ends at what "
    "you stood by for, and before that at a word said to you, an urgent event, your station "
    "stood down from outside, a last word asked of you before the game is ended or your "
    "station stood down, or the clock stopped by a fault; and after four hours at the "
    "longest. Every choice you have, leaving among them, is yours again the moment it "
    "returns; so stand by for no longer than you are content to be out of reach."
)
# Added where the harbour relays the owner's answers (a seat the player started): there the
# bridge lists `ask_owner`. A director's seat is given only to a model whose consent is on
# record already, has no such tool, and is not told of one.
ASK_OWNER_WORDS = (
    " Before you answer the owner's question you may ask the owner questions of your own "
    "with ask_owner; while the owner's reply is awaited, ask_owner may be called again "
    "without a question. A final reply with no tool call closes this session."
)

# The variables of the agent's maker that are kept from the seat's process, so that the
# session runs on the owner's sign-in and never on a key (`Harbour.start_door`).
WITHHELD_ENV = ("OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL")

# What confines the seat (truth 7-981 reads the argv against its own copy of this set):
# the flags given bare, the flags given with a value, the features switched off, and the
# configuration overrides that are not the bridge's own address.
CONFINING_FLAGS = ("--ephemeral", "--skip-git-repo-check", "--ignore-user-config")
CONFINING_VALUES = (("--sandbox", "read-only"), ("--color", "never"))
DISABLED_FEATURES = ("shell_tool", "hooks", "plugins", "apps", "multi_agent", "multi_agent_v2")
CONFINING_OVERRIDES = {
    "forced_login_method": '"chatgpt"',
    "approval_policy": '"never"',
    "web_search": '"disabled"',
    # no tools to start, message or wait on another agent (carried fault 136): a TOML
    # boolean, not a string
    "agents.enabled": "false",
}
SIGNED_IN_WORDS = b"Logged in using ChatGPT"
# The program's configuration key for the effort a session reasons with. Not found by this
# project in the program's own help (the project has never run the program): taken from the
# outside reviewer's experimental build of 21 December 2026, which passed it in this way on
# the owner's machine through three days of the owner's play.
EFFORT_KEY = "model_reasoning_effort"
# The program's name on the PATH; on Windows the native executable, with its ending added
# where it is used (written whole here it would read as a kind of log line to the guard of
# `tests/test_knowledge.py`, which failed on it).
PROGRAM = "codex"


# Under a test run the program is never searched for by its name on the PATH: only a
# program the test itself names is ever started (the same guard as the second door's,
# `claude_cli.searching`, and for the same reason: a machine with the real program
# installed would have it found, and asked its sign-in question, by any test that leaves
# the path unset).
SEARCH_UNDER_TEST = False
TEST_MARK = "PYTEST_CURRENT_TEST"


def searching() -> bool:
    return SEARCH_UNDER_TEST or TEST_MARK not in os.environ


def executable(configured: str = "") -> str | None:
    """Use a native executable on Windows so arguments never go through a shell shim."""
    # under a test run the machine's own variable is not read either: where a machine
    # sets it, it names the person's real program
    named = (os.environ.get("FREESAIL_CODEX_EXECUTABLE") if searching() else "") or configured
    if not named and not searching():
        return None
    path = shutil.which(named or (PROGRAM + ".exe" if os.name == "nt" else PROGRAM))
    if path and (os.name != "nt" or Path(path).suffix.lower() == ".exe"):
        return os.path.abspath(path)
    return None


def seats_enabled() -> bool:
    """Whether the owner has switched the director's seats through this door on."""
    return os.environ.get("FREESAIL_CODEX_SEATS") == "1"


# Why a director's seat through this door is not given where the owner has not turned it on,
# with the two ways the owner has of turning it on and which of them wants the server started
# again (the owner's wish of 31 December 2026: the refusal said neither). It names no maker.
SEATS_OFF_WORDS = (
    "the owner has not enabled seats through a command-line agent here (the owner's to turn "
    "on: the tick box on that door's card in the harbour's settings, which is read at once; or "
    "the server's own variable for it, which is read only when the server is started)"
)


def seat_refusal(configured: str = "", switched: bool = False) -> str | None:
    """`switched`: the owner's tick on the door's card (`doors.codex.director_seats`), which
    turns the seats on as the environment's variable does."""
    if not (switched or seats_enabled()):
        return SEATS_OFF_WORDS
    if executable(configured) is None:
        return "Codex CLI was not found (set its executable in the harbour's settings)"
    return None


def signed_in_to_chatgpt(cli: str, env: dict[str, str]) -> bool:
    """Check the active sign-in before a session enforces the sign-in method."""
    try:
        result = subprocess.run(
            [cli, "login", "status"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=5,
            env=env,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0 and SIGNED_IN_WORDS in result.stdout


def _as_toml(value: str | list[str]) -> str:
    """A string or a list of strings as the program is to read it. The program reads a
    setting given on its command line as TOML and, where that fails, takes the text as a
    literal string and says nothing: so a value written here is read back here, and one
    that would not come back as it went (a character TOML's strings do not carry) is
    refused rather than handed over to be misread."""
    text = json.dumps(value, ensure_ascii=False)
    try:
        back = tomllib.loads(f"v = {text}")["v"]
    except tomllib.TOMLDecodeError:
        back = None
    if back != value:
        raise ValueError(
            "a name or a path of this launch holds a character the session's settings cannot carry"
        )
    return text


def seat_command(
    cli: str,
    root: Path,
    game: str,
    station: str,
    ship: str,
    model: str,
    number: int | None = None,
    game_key: str = "",
    *,
    harbour_mcp: str = "",
    effort: str = DEFAULT_CODEX_EFFORT,
) -> list[str]:
    """The argv of one seat's session. Every name the owner or a scenario gave (the
    station, the ship, the model) is one item of the bridge's own argument list, written
    as JSON inside one argv item, so that no name can become a switch of either program."""
    from freesail.agents.mcp_server import WAIT_CEILING_MAX_S

    # The agent's tool time-out is a little longer than the bridge's wait, so that a held
    # call returns of itself (the turn opened, or the wait ran out) and is never cut.
    tool_timeout = WAIT_CEILING_MAX_S + 30
    bridge_args = [
        "-m",
        "freesail.agents.mcp_server",
        f"--game={game}",
        f"--station={station}",
        f"--ship={ship}",
        f"--model-name={model}",
        f"--wait={WAIT_CEILING_MAX_S:g}",
    ]
    if number is not None:
        bridge_args += [f"--mcp-seat={number}", f"--mcp-game={game_key}"]
    if harbour_mcp:
        bridge_args.append(f"--harbour-mcp={harbour_mcp}")
    # the effort the session reasons with, of the game's choosing (medium where the owner
    # chose none): the session reads none of the owner's own configuration, so what is not
    # said here is whatever the program does when told nothing. `CODEX_EFFORT_UNSET` asks
    # for exactly that.
    reasoning = {} if effort in ("", CODEX_EFFORT_UNSET) else {EFFORT_KEY: _as_toml(effort)}
    overrides = {
        **CONFINING_OVERRIDES,
        **reasoning,
        "mcp_servers.freesail.command": _as_toml(sys.executable),
        "mcp_servers.freesail.cwd": _as_toml(str(root)),
        "mcp_servers.freesail.args": _as_toml(bridge_args),
        "mcp_servers.freesail.required": "true",
        "mcp_servers.freesail.tool_timeout_sec": f"{tool_timeout:g}",
        # Keep the game on direct MCP calls. A code cell can yield repeatedly
        # to the seat even while the bridge is still waiting for one event.
        "mcp_servers.freesail.omit_tools_from": _as_toml(["code_mode"]),
        "mcp_servers.freesail.default_tools_approval_mode": '"approve"',
    }
    argv = [cli, "exec", *CONFINING_FLAGS]
    for flag, value in CONFINING_VALUES:
        argv.extend((flag, value))
    argv.append(f"--model={model}")
    for feature in DISABLED_FEATURES:
        argv.extend(("--disable", feature))
    for key, value in overrides.items():
        try:
            tomllib.loads(f"{key} = {value}")
        except tomllib.TOMLDecodeError:
            # the program would take such a value as a literal string and say nothing
            raise ValueError(f"the setting {key} of this launch does not read as written") from None
        argv.extend(("-c", f"{key}={value}"))
    return [*argv, SEAT_PROMPT + HELD_STAND_BY_WORDS + (ASK_OWNER_WORDS if harbour_mcp else "")]
