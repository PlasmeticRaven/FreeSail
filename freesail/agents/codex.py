"""Launch a private, one-seat Codex CLI session using the owner's ChatGPT sign-in."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SEAT_PROMPT = (
    "Play your assigned role in FreeSail using the freesail MCP tools. First, call "
    "get_brief and follow the brief. Stay in character. Use stand_by to wait for game "
    "turns, and keep watching when it reports that the game is still waiting. A game "
    "stand-down, your own choice to leave, or a refused seat ends the session. "
    "Use the game's opt_out or stand_down tool if you choose to leave."
)


def executable(configured: str = "") -> str | None:
    """Use a native executable on Windows so arguments never go through a shell shim."""
    path = shutil.which(
        os.environ.get("FREESAIL_CODEX_EXECUTABLE")
        or configured
        or ("codex.exe" if os.name == "nt" else "codex")
    )
    if path and (os.name != "nt" or Path(path).suffix.lower() == ".exe"):
        return os.path.abspath(path)
    return None


def seat_refusal(configured: str = "") -> str | None:
    if os.environ.get("FREESAIL_CODEX_SEATS") != "1":
        return "the owner has not enabled Codex seats for this harbour"
    if executable(configured) is None:
        return "Codex CLI was not found (set its executable in the harbour's settings)"
    return None


def signed_in_to_chatgpt(cli: str, env: dict[str, str]) -> bool:
    """Check the active login before a session enforces the ChatGPT login method."""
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
    return result.returncode == 0 and b"Logged in using ChatGPT" in result.stdout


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
) -> list[str]:
    from freesail.agents.mcp_server import WAIT_CEILING_MAX_S

    # Let Codex wait a little longer than the bridge, which returns when a turn opens.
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
    overrides = {
        "forced_login_method": '"chatgpt"',
        "approval_policy": '"never"',
        "web_search": '"disabled"',
        "mcp_servers.freesail.command": json.dumps(sys.executable, ensure_ascii=False),
        "mcp_servers.freesail.cwd": json.dumps(str(root), ensure_ascii=False),
        "mcp_servers.freesail.args": json.dumps(bridge_args, ensure_ascii=False),
        "mcp_servers.freesail.required": "true",
        "mcp_servers.freesail.tool_timeout_sec": f"{tool_timeout:g}",
        "mcp_servers.freesail.default_tools_approval_mode": '"approve"',
    }
    argv = [
        cli,
        "exec",
        "--ephemeral",
        "--skip-git-repo-check",
        "--ignore-user-config",
        "--sandbox",
        "read-only",
        "--color",
        "never",
        f"--model={model}",
        "--disable",
        "shell_tool",
        "--disable",
        "hooks",
        "--disable",
        "plugins",
        "--disable",
        "apps",
        "--disable",
        "multi_agent",
        "--disable",
        "multi_agent_v2",
    ]
    for key, value in overrides.items():
        argv.extend(("-c", f"{key}={value}"))
    prompt = SEAT_PROMPT
    if harbour_mcp:
        prompt += (
            " If you have a question for the owner before deciding about consent, "
            "call ask_owner with your question. If it is still waiting, call ask_owner "
            "again without a question. Your final reply closes this session."
        )
    return [*argv, prompt]
