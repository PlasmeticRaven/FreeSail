"""The player's settings (package 59; spec M7b §21d): a file in his own place, outside the
repository, which the harbour (`py -m freesail`, `freesail/ui/harbour.py`) reads and
writes with a form.

    Windows   %APPDATA%\\FreeSail\\settings.yaml
    macOS     ~/Library/Application Support/FreeSail/settings.yaml
    elsewhere $XDG_CONFIG_HOME/freesail/settings.yaml (~/.config/freesail/settings.yaml)

`FREESAIL_SETTINGS` names another file (the tests', a second profile). The file holds the
model names the player uses at each door (a model's name may live here and nowhere in the
repository, a save or a log: truth 7b-110), the local runner's endpoint and its flags, the
API door's, the default seat, compression, pace and crewed budget, and where the saves, the
player's scenarios and the consent records go. **The key is never in it**: the API door
reads its key from the platform's credential store (`freesail.agents.api`, package 42;
`py -m freesail.agents.api --store-key` puts it there), and this module refuses a settings
file that holds a field named for a key or a value that is one (`SettingsError`). A flag
given on a command line wins over the file for that run.

The Windows pieces are small and tested by path (`tests/test_settings.py`): the settings'
place, the desktop client's configuration file (`desktop_config_path`, where the harbour
writes the MCP bridge's entries, one per station: `freesail-captain`, `freesail-director`,
...) and a shortcut that starts the harbour (`shortcut_path`, `shortcut_text`).
"""

from __future__ import annotations

import copy
import json
import math
import os
import re
import shutil
import sys
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
SETTINGS_ENV = "FREESAIL_SETTINGS"
SETTINGS_NAME = "settings.yaml"
# The variable that names the desktop client's configuration file where the settings name
# none (as `FREESAIL_SETTINGS` names the settings file: the tests', a second profile)
DESKTOP_CONFIG_ENV = "FREESAIL_DESKTOP_CONFIG"

# The doors the harbour knows (docs/agents/Harness.md): the desktop client's MCP bridge,
# the API door, the local runner and a command-line agent's session (the key `codex`,
# which the settings file, the page and the world order's 'via codex' all use; package 148).
DOORS = ("desktop", "api", "local", "codex", "claude")
PACES = ("rule", "lockstep", "free")
# The view's parts (package 135, step 3b; the lead's nudges 205 and 208): each part the new view
# draws, on or off, every part on by default as the owner played the pilot. The first is the view
# itself, on since the owner's word of 26 December 2026: off, the game's page opens in the plain
# drawing of her, which `?view=plain` in its address gives for one page.
VIEW_PARTS = (
    "new_view",
    "light",
    "shadows",
    "lanterns",
    "flashes",
    "smoke",
    "cloth",
    "held_sails",
    "standing_rigging",
    "sky_light",
    "wake",
    "ships",
    "coast",
    "seaway",
)
# The most ships in sight the view draws, the nearest first: a whole number, or None (left empty)
# for as many as the game may keep at full detail (`viewer_ships.most_served`; the owner,
# 2026-12-22). It is the server's to go by, and no part of the table the page is served.
SHIPS_MOST = "ships_most"
# The hull's two lights (nudge 205): the pilot's flat light by default, until the owner chooses.
HULL_LIGHTS = ("flat", "smooth")

# The reasoning effort a command-line agent's session is started with where the owner has
# chosen none (the owner's note of 19 December 2026: medium, and not whatever the program
# does when told nothing), and the word that asks for exactly that: nothing said of effort,
# the program's own. An effort is one plain word of the program's own (`codex_effort`).
DEFAULT_CODEX_EFFORT = "medium"
CODEX_EFFORT_UNSET = "unset"
_EFFORT_WORD = re.compile(r"[a-z][a-z0-9_-]{0,31}")


# The same for the other command-line agent's door (carried fault 157: the effort for each
# door). Its program takes a level by name and no other word, by its documentation as read
# for the project on 23 December 2026 (code.claude.com/docs/en/model-config): low, medium,
# high, xhigh, max. A sixth word of the program's turns on a setting besides the effort,
# and is not offered. `unset` says nothing of effort, and the program's own default for
# the model stands, which is not one figure: it differs by model.
CLAUDE_EFFORTS = ("low", "medium", "high", "xhigh", "max")
DEFAULT_CLAUDE_EFFORT = "medium"
CLAUDE_EFFORT_UNSET = "unset"


def claude_effort(value: Any, *, default: str = DEFAULT_CLAUDE_EFFORT) -> str:
    """An effort as the Claude Code door carries it: text, its ends stripped, in small
    letters; empty is `default`; anything but one of the program's five levels, or
    `unset`, is refused in words."""
    if not isinstance(value, str):
        raise SettingsError("The Claude Code door's effort must be text.")
    word = value.strip().lower() or default
    if word not in (*CLAUDE_EFFORTS, CLAUDE_EFFORT_UNSET):
        raise SettingsError(
            "The Claude Code door's effort is one of the program's own levels "
            f"({', '.join(CLAUDE_EFFORTS)}); '{CLAUDE_EFFORT_UNSET}' leaves it to the program."
        )
    return word


def codex_effort(value: Any, *, default: str = DEFAULT_CODEX_EFFORT) -> str:
    """An effort as the door carries it: text, its ends stripped, in small letters; empty
    is `default`; anything but one plain word is refused in words."""
    if not isinstance(value, str):
        raise SettingsError("The Codex effort must be text.")
    word = value.strip().lower() or default
    if word and not _EFFORT_WORD.fullmatch(word):
        raise SettingsError(
            "The Codex effort is one plain word, as the program knows it (medium, high); "
            f"'{CODEX_EFFORT_UNSET}' leaves it to the program."
        )
    return word


# Whether a ship with a station held aboard is kept at full detail however far off (carried fault
# 443), as `world.crews.crewed_settings_of` reads a scenario's `crewed: {stationed: ...}`.
CREWED_STATIONED = ("always", "by the cap")

DEFAULTS: dict[str, Any] = {
    "server": {"host": "127.0.0.1", "port": 8000, "open_browser": True},
    "game": {
        "seat": "",  # '' the captain at the prompt; officer, master, lookout, director, ...
        "compression": 1.0,
        "pace": "rule",  # the pace rule; lockstep; free (free-running)
        # None: the build machine's; '' as the scenario says (`CREWED_STATIONED`)
        "crewed": {"cap": None, "range_nm": None, "stationed": ""},
    },
    "places": {
        "saves": "",  # '' the settings' own place, saves/
        "scenarios": "",  # '' the settings' own place, scenarios/
        # '' the game's own (docs/agents/consent); from a download, consent/ beside these
        "consent_records": "",
        "desktop_config": "",  # '' the platform's place for the desktop client's file
    },
    "doors": {
        "desktop": {"model_name": "", "command": "", "wait": None},
        "api": {
            "model": "",
            "dialect": "anthropic",
            "effort": "",
            "flags": [],
            # package 67: the other models the API door can call for a director's seat,
            # each a name or {name, dialect} (the door's own dialect by default); and the
            # seated door's handover fold, in tokens or as a share of the model's context
            # ('' two fifths of it, the game's default)
            "models": [],
            "seat_budget_tokens": "",
        },
        "local": {"endpoint": "http://127.0.0.1:8080", "model": "", "flags": []},
        # `director_seats`: the owner's switch for a director's seats through this door, off
        # until ticked on the door's card (the environment's variable turns them on as well)
        "codex": {
            "model": "",
            "executable": "",
            "effort": DEFAULT_CODEX_EFFORT,
            "director_seats": False,
        },
        # the second command-line agent's door (`agents/claude_cli.py`): the model's exact
        # name as its program knows it, and the program's full path where it is not found
        # `director_seats`: the owner's own switch for a director's seats through this door
        # (carried fault 261), off until the owner turns it on in the harbour
        "claude": {
            "model": "",
            "executable": "",
            "effort": DEFAULT_CLAUDE_EFFORT,
            "director_seats": False,
        },
    },
    "view": {
        **{part: True for part in VIEW_PARTS},
        "hull_light": HULL_LIGHTS[0],
        SHIPS_MOST: None,  # None: as many as may be at full detail
    },
}

HEAD = """\
# FreeSail's settings (package 59), kept by the harbour (py -m freesail) and yours to edit.
# A flag given on a command line wins over this file for that run. No key is kept here:
# the API door reads its key from the credential store (py -m freesail.agents.api
# --store-key), and the game refuses a settings file that holds one. The model names
# below live here and nowhere in the repository, a save or a log.
"""

# A field named so is a key's, never a setting's.
KEY_FIELDS = ("key", "api_key", "apikey", "token", "secret", "password", "credential")
_KEYISH = re.compile(r"^(sk-|sk_|rk-|key-|AKIA)[A-Za-z0-9_\-]{12,}$")
_LONG_TOKEN = re.compile(r"^[A-Za-z0-9_\-]{40,}$")


class SettingsError(ValueError):
    """Settings that cannot be read or kept, in words."""


class SettingsHoldAKey(SettingsError):
    """Settings refused for a key among them, or for what has a key's shape: in words that say
    where, and not what."""


class SettingsNotRead(SettingsError):
    """Settings not kept, since the file they would be written over was refused: in words, with
    what it holds that would be lost (carried fault 234). Kept over it only on the player's word."""


# ---------------------------------------------------------------------------
# Places
# ---------------------------------------------------------------------------


def _windows(platform: str) -> bool:
    return platform.startswith("win")


def _mac(platform: str) -> bool:
    return platform == "darwin"


def config_home(
    platform: str = sys.platform, environ: Mapping[str, str] | None = None, home: Path | None = None
) -> Path:
    """The folder the platform keeps an application's settings in: `%APPDATA%` on Windows,
    `~/Library/Application Support` on macOS, the XDG config place elsewhere."""
    environ = os.environ if environ is None else environ
    home = Path.home() if home is None else home
    if _windows(platform):
        appdata = environ.get("APPDATA")
        return Path(appdata) if appdata else home / "AppData" / "Roaming"
    if _mac(platform):
        return home / "Library" / "Application Support"
    xdg = environ.get("XDG_CONFIG_HOME")
    return Path(xdg) if xdg else home / ".config"


def settings_dir(
    platform: str = sys.platform, environ: Mapping[str, str] | None = None, home: Path | None = None
) -> Path:
    """FreeSail's own folder in the player's place (`%APPDATA%\\FreeSail` on Windows)."""
    name = "freesail" if not (_windows(platform) or _mac(platform)) else "FreeSail"
    return config_home(platform, environ, home) / name


def settings_path(
    platform: str = sys.platform, environ: Mapping[str, str] | None = None, home: Path | None = None
) -> Path:
    """The settings file: `FREESAIL_SETTINGS` when it is set, else `settings.yaml` in
    FreeSail's folder of the player's place."""
    environ = os.environ if environ is None else environ
    named = environ.get(SETTINGS_ENV)
    if named:
        return Path(named).expanduser()
    return settings_dir(platform, environ, home) / SETTINGS_NAME


def desktop_config_path(
    platform: str = sys.platform, environ: Mapping[str, str] | None = None, home: Path | None = None
) -> Path:
    """The desktop client's configuration file, where its MCP servers are listed
    (docs/agents/Harness.md, section 3): `%APPDATA%\\Claude\\claude_desktop_config.json`
    on Windows, the same name under the platform's place elsewhere;
    `FREESAIL_DESKTOP_CONFIG` names another file, when it is set."""
    environ = os.environ if environ is None else environ
    named = environ.get(DESKTOP_CONFIG_ENV)
    if named:
        return Path(named).expanduser()
    return config_home(platform, environ, home) / "Claude" / "claude_desktop_config.json"


def clients_own_desktop_config(
    platform: str = sys.platform, environ: Mapping[str, str] | None = None, home: Path | None = None
) -> Path:
    """Where the desktop client itself keeps its configuration file, which is the only
    place it reads: `desktop_config_path` without `FREESAIL_DESKTOP_CONFIG`, a variable
    of the game's that the client knows nothing of."""
    environ = os.environ if environ is None else environ
    without = {k: v for k, v in environ.items() if k != DESKTOP_CONFIG_ENV}
    return desktop_config_path(platform, without, home)


def not_the_clients_own(path: str | Path) -> str:
    """The client's own file's path where `path` is another file than that, else ""."""
    own = clients_own_desktop_config()
    here = os.path.normcase(os.path.abspath(Path(path).expanduser()))
    return "" if here == os.path.normcase(os.path.abspath(own)) else str(own)


def python_command(platform: str = sys.platform) -> str:
    """The command that starts Python in an entry another program runs: the launcher `py`
    on Windows, `python3` elsewhere."""
    return "py" if _windows(platform) else "python3"


def shortcut_path(
    platform: str = sys.platform, environ: Mapping[str, str] | None = None, home: Path | None = None
) -> Path:
    """Where the harbour's shortcut goes: a command file on the desktop on Windows
    (`%USERPROFILE%\\Desktop\\FreeSail.cmd`) and macOS (`FreeSail.command`), a desktop
    entry among the applications elsewhere."""
    environ = os.environ if environ is None else environ
    home = Path.home() if home is None else home
    if _windows(platform):
        profile = environ.get("USERPROFILE")
        return (Path(profile) if profile else home) / "Desktop" / "FreeSail.cmd"
    if _mac(platform):
        return home / "Desktop" / "FreeSail.command"
    data = environ.get("XDG_DATA_HOME")
    return (Path(data) if data else home / ".local" / "share") / "applications" / "freesail.desktop"


def shortcut_text(platform: str = sys.platform, root: Path = ROOT) -> str:
    """The shortcut's text: go to the game's folder and start the harbour."""
    if _windows(platform):
        return f'@echo off\r\ncd /d "{root}"\r\npy -m freesail\r\n'
    if _mac(platform):
        return f'#!/bin/sh\ncd "{root}" && exec python3 -m freesail\n'
    return (
        "[Desktop Entry]\nType=Application\nName=FreeSail\n"
        "Comment=The harbour: start a game, make a scenario, open the doors\n"
        f"Exec=sh -c 'cd \"{root}\" && exec python3 -m freesail'\nTerminal=true\n"
    )


def inside_repository(path: str | Path, root: Path = ROOT) -> bool:
    try:
        Path(path).expanduser().resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


# ---------------------------------------------------------------------------
# The file
# ---------------------------------------------------------------------------


def _merge(base: dict[str, Any], over: Mapping[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in over.items():
        if isinstance(v, Mapping) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def _walk(value: Any, where: str = "") -> list[tuple[str, str, Any]]:
    """Every name and every value: (where it stands, its name, None) of a section or a field,
    `where` the table it is in ('' the file itself), before anything under it; then (its place
    by name, '', the value)."""
    out: list[tuple[str, str, Any]] = []
    if isinstance(value, Mapping):
        for k, v in value.items():
            out.append((where, str(k), None))
            out += _walk(v, f"{where}.{k}" if where else str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            out += _walk(v, f"{where}[{i}]")
    else:
        out.append((where, "", value))
    return out


def _given_as(value: Any) -> str:
    """How a value that should have been a table was given, in words."""
    if value is None:
        return "left empty"
    if isinstance(value, bool):
        return f"given as {'true' if value else 'false'}"
    if isinstance(value, list):
        return "given as a list"
    return f"given as '{value}'"


def _tables(given: Mapping[str, Any], base: Mapping[str, Any], where: str = "") -> None:
    """Each section of the settings, and each table within one (a door, the crewed budget), is
    a table of its fields where the defaults have one. One left empty (`view:` with nothing
    under it), or given as a single value or a list, is refused in words; it is never merged
    in its table's place (the reader's nudge 283: the harbour did not come up, and the owner
    edits this file by hand)."""
    for k, v in given.items():
        if not isinstance(base.get(k), dict):
            continue
        name = f"{where}.{k}" if where else str(k)
        if not isinstance(v, Mapping):
            raise SettingsError(
                f"'{name}' in the settings is a table, each of its fields on a line of its own "
                f"under it; it was {_given_as(v)}."
            )
        _tables(v, base[k], name)


def looks_like_a_key(value: Any) -> bool:
    """Whether a value has a credential's shape: a provider's prefix (sk-, ...) or a long
    unbroken token of the kind keys are and a model's name is not."""
    if not isinstance(value, str):
        return False
    v = value.strip()
    if " " in v or "/" in v or "." in v:
        return False
    if _KEYISH.match(v):
        return True
    return (
        bool(_LONG_TOKEN.match(v)) and any(c.isdigit() for c in v) and any(c.isupper() for c in v)
    )


def stored_keys() -> list[str]:
    """The keys the credential store holds for the doors (read only to refuse a settings
    file that holds one, never shown or sent); none where the store cannot be read."""
    try:
        from freesail.agents.api import KEYRING_ACCOUNT, KEYRING_SERVICE, OPENROUTER_ACCOUNT
    except ImportError:  # the agents' extra not installed
        return []
    try:
        import keyring
    except ImportError:
        return []
    out = []
    for account in (KEYRING_ACCOUNT, OPENROUTER_ACCOUNT):
        try:
            key = keyring.get_password(KEYRING_SERVICE, account)
        except Exception:  # noqa: BLE001  (a store that is locked, absent or refuses)
            key = None
        if key and key.strip():
            out.append(key.strip())
    return out


def credential_words() -> list[str]:
    """Whether the credential store holds the doors' keys, in words, never the key."""
    try:
        from freesail.agents.api import KEYRING_ACCOUNT, KEYRING_SERVICE, OPENROUTER_ACCOUNT
    except ImportError:
        return ['The agents\' extra is not installed (py -m pip install -e ".[agents]").']
    try:
        import keyring
    except ImportError:
        return [
            "The keyring package is not installed; the API door reads its key from the "
            "environment instead (docs/agents/Harness.md)."
        ]
    out = []
    for account in (KEYRING_ACCOUNT, OPENROUTER_ACCOUNT):
        try:
            held = bool((keyring.get_password(KEYRING_SERVICE, account) or "").strip())
        except Exception as e:  # noqa: BLE001
            out.append(
                f"The credential store could not be read for {account} ({type(e).__name__})."
            )
            continue
        out.append(
            f"A key for {account} is in the credential store (service {KEYRING_SERVICE})."
            if held
            else f"No key for {account} is in the credential store; put it there once with "
            f"py -m freesail.agents.api --store-key"
            + (" --dialect openrouter." if account == OPENROUTER_ACCOUNT else ".")
        )
    return out


def _no_key(data: Any, keys: list[str] | None = None) -> None:
    """Refuse, in words, a field named for a key, and a value, or the name of a section or a
    field, with a key's shape or holding a key the credential store has (`keys`): anywhere in the
    settings, known to this build or not (truth 7b-110). The words say where, and not what: a
    name is told by the table it stands in, whose own name was read before it."""
    for where, name, value in _walk(data):
        if name.strip().lower() in KEY_FIELDS:
            named = f"{where}.{name}" if where else name
            raise SettingsHoldAKey(
                f"The settings hold no key ('{named}'): the key stays in the credential store "
                "(py -m freesail.agents.api --store-key)."
            )
        said = name or value
        what = f"'{where}'"
        if name:
            what = f"The name of a field of '{where}'" if where else "The name of a section"
        if looks_like_a_key(said):
            raise SettingsHoldAKey(
                f"{what} has the shape of a key, and the settings hold no key: it stays in "
                "the credential store (py -m freesail.agents.api --store-key)."
            )
        if isinstance(said, str) and any(k and k in said for k in (keys or [])):
            raise SettingsHoldAKey(
                f"{what} holds the key the credential store has; the settings hold no key."
            )


def check_settings(data: Mapping[str, Any], keys: list[str] | None = None) -> dict[str, Any]:
    """The settings as kept: the defaults under what was given, every field checked. A
    field named for a key, a value with a key's shape, or a value holding a key the
    credential store has (`keys`), is refused in words (truth 7b-110); so is an unknown
    pace or door, a compression that is no number, a section or a table within one that is
    no table, or a place inside the repository for the player's scenarios or the settings'
    own folders."""
    if not isinstance(data, Mapping):
        raise SettingsError("The settings are a mapping of server, game, places, doors and view.")
    _no_key(data, keys)
    unknown = [k for k in data if k not in DEFAULTS]
    if unknown:
        raise SettingsError(
            f"The settings have no section {', '.join(map(str, unknown))}; they are "
            f"{', '.join(DEFAULTS)}."
        )
    _tables(data, DEFAULTS)
    out = _merge(DEFAULTS, data)
    game = out["game"]
    if game.get("pace") not in PACES:
        raise SettingsError(f"The pace is one of {', '.join(PACES)}, not '{game.get('pace')}'.")
    try:
        game["compression"] = float(game.get("compression") or 1.0)
        port = int(out["server"].get("port") or 8000)
    except (TypeError, ValueError):
        raise SettingsError("The compression and the port are numbers.") from None
    out["server"]["port"] = port
    game["seat"] = " ".join(str(game.get("seat") or "").split())
    crewed = game.get("crewed") or {}
    try:
        game["crewed"] = {
            "cap": None if crewed.get("cap") in (None, "") else int(crewed["cap"]),
            "range_nm": None if crewed.get("range_nm") in (None, "") else float(crewed["range_nm"]),
            "stationed": " ".join(str(crewed.get("stationed") or "").lower().split()),
        }
    except (TypeError, ValueError):
        raise SettingsError("The crewed budget's cap and range are numbers.") from None
    if game["crewed"]["stationed"] not in ("", *CREWED_STATIONED):
        raise SettingsError(
            "A ship with a station held is kept at full detail 'always' or 'by the cap' "
            f"(`game.crewed.stationed`), not '{crewed['stationed']}'."
        )
    for door in out["doors"]:
        if door not in DOORS:
            raise SettingsError(f"There is no door '{door}'; the doors: {', '.join(DOORS)}.")
        flags = out["doors"][door].get("flags", [])
        if isinstance(flags, str):
            flags = flags.split()
        if not isinstance(flags, list):
            raise SettingsError(f"The {door} door's flags are a list of words.")
        if "flags" in out["doors"][door]:
            out["doors"][door]["flags"] = [str(f) for f in flags]
    for name in ("model", "executable"):
        value = out["doors"]["codex"].get(name)
        if not isinstance(value, str):
            raise SettingsError(f"The Codex {name} must be text.")
        out["doors"]["codex"][name] = value.strip()
    for name in ("model", "executable"):
        value = out["doors"]["claude"].get(name)
        if not isinstance(value, str):
            raise SettingsError(f"The Claude Code door's {name} must be text.")
        out["doors"]["claude"][name] = value.strip()
    if not isinstance(out["doors"]["codex"].get("director_seats", False), bool):
        raise SettingsError(
            "The Codex door's director_seats is true or false: whether the director may start "
            "seats through it."
        )
    out["doors"]["codex"]["director_seats"] = bool(out["doors"]["codex"].get("director_seats"))
    if not isinstance(out["doors"]["claude"].get("director_seats", False), bool):
        raise SettingsError(
            "The Claude Code door's director_seats is true or false: whether the director may "
            "start seats through it."
        )
    out["doors"]["claude"]["director_seats"] = bool(out["doors"]["claude"].get("director_seats"))
    out["doors"]["codex"]["effort"] = codex_effort(
        out["doors"]["codex"].get("effort", DEFAULT_CODEX_EFFORT)
    )
    out["doors"]["claude"]["effort"] = claude_effort(
        out["doors"]["claude"].get("effort", DEFAULT_CLAUDE_EFFORT)
    )
    out["doors"]["desktop"]["wait"] = _desktop_wait(out["doors"]["desktop"].get("wait"))
    api = out["doors"].get("api") or {}
    try:
        callable_models(out)
    except SettingsError:
        raise
    except (TypeError, ValueError, AttributeError):
        raise SettingsError(
            "The API door's models are a list of names, or of {name, dialect}."
        ) from None
    budget = api.get("seat_budget_tokens")
    if budget not in (None, ""):
        try:
            seat_budget_tokens(budget, 1_000_000)
        except ValueError as e:
            raise SettingsError(str(e)) from None
    view = out["view"]
    unknown_parts = [k for k in view if k not in VIEW_PARTS and k not in ("hull_light", SHIPS_MOST)]
    if unknown_parts:
        raise SettingsError(
            f"The view has no part {', '.join(map(str, unknown_parts))}; its parts, as the file "
            f"names them: {', '.join(VIEW_PARTS)}, hull_light and {SHIPS_MOST}."
        )
    for part in VIEW_PARTS:
        if not isinstance(view[part], bool):
            words = part.replace("_", " ")
            raise SettingsError(f"The view's {words} is on or off (true or false).")
    if view["hull_light"] not in HULL_LIGHTS:
        raise SettingsError(
            f"The hull's light is {' or '.join(HULL_LIGHTS)}, not '{view['hull_light']}'."
        )
    view[SHIPS_MOST] = _ships_most(view[SHIPS_MOST])
    for name in ("saves", "scenarios"):
        place = str(out["places"].get(name) or "")
        if place and inside_repository(place):
            raise SettingsError(
                f"The {name} place {place} is inside the game's folder; name one outside it, "
                "where the repository never holds what you make."
            )
    return out


def _ships_most(value: Any) -> int | None:
    """The most ships in sight the view draws: a whole number, nought or more, or None for as
    many as may be at full detail; anything else refused in words."""
    if value is None or value == "":
        return None
    try:
        most = None if isinstance(value, bool) or float(value) != int(value) else int(value)
    except (TypeError, ValueError, OverflowError):
        most = None
    if most is None or most < 0:
        raise SettingsError(
            f"The most ships the view draws is a whole number, not '{value}'; leave it empty for "
            "as many as are sailed at full detail."
        )
    return most


def view_table(settings: Mapping[str, Any]) -> dict[str, Any]:
    """The view's table as the game's page is served it (package 135, step 3b): each part on or
    off, and the hull's light; no place and no other setting. A settings file without the table
    reads as every part on."""
    view = _merge(DEFAULTS["view"], settings.get("view") or {})
    return {
        "parts": {part: bool(view[part]) for part in VIEW_PARTS},
        "hull_light": view["hull_light"] if view["hull_light"] in HULL_LIGHTS else HULL_LIGHTS[0],
    }


API_DIALECTS = ("anthropic", "openrouter")


def callable_models(settings: Mapping[str, Any]) -> dict[str, str]:
    """The models the settings can call through the API door (package 67; spec M7b §2a: the
    grant's models are the models the settings can call), by name to the dialect it is
    called in: the API door's own model and the `models` beside it. A model's name lives
    here and in the door's command line, never in the repository, a save or a log."""
    api = ((settings.get("doors") or {}).get("api")) or {}
    dialect = str(api.get("dialect") or "anthropic")
    out: dict[str, str] = {}
    if api.get("model"):
        out[str(api["model"])] = dialect
    for entry in api.get("models") or []:
        if isinstance(entry, Mapping):
            name, said = str(entry.get("name") or ""), str(entry.get("dialect") or dialect)
        else:
            name, said = str(entry), dialect
        if not name.strip():
            continue
        if said not in API_DIALECTS:
            raise SettingsError(
                f"The API door speaks {', '.join(API_DIALECTS)}, not '{said}' (for {name})."
            )
        out[name.strip()] = said
    return out


# The seated door's handover fold where the settings name none: two fifths of the model's
# context (the owner's review of package 67's brief, 2026-10-23).
SEAT_BUDGET_SHARE = 0.4


def seat_budget_tokens(value: Any, context: int | None) -> int | None:
    """The settings' `seat_budget_tokens` in tokens: a whole number of tokens, or a share
    of the model's context between 0 and 1 ('0.4', '40%', '2/5'); None where it is '' (the
    game's default then) or a share with no context known. Refused in words otherwise."""
    if value in (None, ""):
        return None
    t = str(value).strip().replace(",", "").replace("_", "")
    share: float | None = None
    try:
        if t.endswith("%"):
            share = float(t[:-1]) / 100.0
        elif "/" in t:
            a, b = t.split("/", 1)
            share = float(a) / float(b)
        else:
            v = float(t)
            if 0.0 < v < 1.0:
                share = v
            elif v >= 1.0 and v == int(v):
                return int(v)
    except (ValueError, ZeroDivisionError):
        share = None
    if share is not None and 0.0 < share < 1.0:
        return int(share * context) if context else None
    raise ValueError(
        f"The seated door's fold ({value!r}) is a number of tokens (80000) or a share of the "
        "model's context between 0 and 1 (0.4, 40% or 2/5)."
    )


def _unknown(data: Any, base: Mapping[str, Any] = DEFAULTS) -> dict[str, Any]:
    """What a settings file holds that this build does not know, in the file's own shape and as it
    was found: a whole section, or a field of one (a part of the view, a door, any other)."""
    out: dict[str, Any] = {}
    for k, v in data.items() if isinstance(data, Mapping) else ():
        if k not in base:
            out[k] = v
        elif isinstance(v, Mapping) and isinstance(base[k], Mapping):
            within = _unknown(v, base[k])
            if within:
                out[k] = within
    return out


MODEL_FIELDS = ("name", "dialect")  # of an entry of `doors.api.models` that is more than a name


def _models_unknown(settings: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """What the API door's models hold that this build does not know, by each model's name: they
    are a list, which `_unknown` does not look into."""
    out: dict[str, dict[str, Any]] = {}
    for entry in settings["doors"]["api"].get("models") or []:
        if isinstance(entry, Mapping):
            more = {k: v for k, v in entry.items() if k not in MODEL_FIELDS}
            if more:
                out[str(entry.get("name") or "").strip()] = more
    return out


def _models_with(models: Any, more: Mapping[str, dict[str, Any]]) -> list[Any]:
    """`models` as they are to be kept, each with what the file held of it that this build does not
    know (`_models_unknown`); one the player took out takes hers with it."""
    out = []
    for entry in models or []:
        fields = dict(entry) if isinstance(entry, Mapping) else {"name": entry}
        found = more.get(str(fields.get("name") or "").strip())
        out.append(found | fields if found else entry)
    return out


def _less(data: Mapping[str, Any], unknown: Mapping[str, Any], base: Mapping[str, Any] = DEFAULTS):
    """`data` with what this build does not know (`_unknown`) left out."""
    out = {}
    for k, v in data.items():
        if k not in unknown:
            out[k] = v
        elif k in base:
            out[k] = _less(v, unknown[k], base[k])
    return out


def _fields(data: Any, base: Mapping[str, Any] | None = None, where: str = "") -> dict[str, Any]:
    """Every field of the settings by its name as a line of words would have it (`server.port`),
    a list whole; within `base`, a table it does not know named whole."""
    out: dict[str, Any] = {}
    for k, v in data.items() if isinstance(data, Mapping) else ():
        name = f"{where}.{k}" if where else str(k)
        known = base is None or isinstance(base.get(k), Mapping)
        if isinstance(v, Mapping) and v and known:
            out |= _fields(v, None if base is None else base[k], name)
        else:
            out[name] = v
    return out


def _read_file(p: Path) -> Any:
    """What the settings file at `p` holds, unchecked; `SettingsError` where it cannot be read. A
    file that is no YAML is told by its line and its column alone: the parser's own words quote
    the line, and it may hold a key."""
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except OSError as e:
        why = str(e)
    except UnicodeError:
        why = "it is not text in UTF-8"
    except (yaml.YAMLError, ValueError) as e:  # a value: a date that is none ('2026-13-45')
        mark = getattr(e, "problem_mark", None)
        place = f" at line {mark.line + 1}, column {mark.column + 1}" if mark is not None else ""
        why = f"it is no YAML{place}"
    raise SettingsError(f"The settings file {p} could not be read ({why}).")


def _checked(data: Any, passed_over: list[str] | None = None) -> dict[str, Any]:
    """A settings file's settings, checked, with what this build does not know passed over and
    said in a word (`passed_over`): a file a later build kept costs the player that alone, and
    not every other setting (the lead's nudge 334; whole sections too, carried fault 234). What is
    given to be kept is still refused by `check_settings`."""
    unknown = _unknown(data)
    if unknown:
        _no_key(data)  # what is passed over holds no key either
    kept = check_settings(_less(data, unknown) if unknown else data)
    of_models = {k for more in _models_unknown(kept).values() for k in more}
    names = [*_fields(unknown, DEFAULTS), *(f"doors.api.models.{k}" for k in sorted(of_models))]
    if names and passed_over is not None:
        passed_over.append(
            f"This build does not know {', '.join(names)}, which the settings file names: passed "
            "over here, and left in the file as found when the settings are kept."
        )
    return kept


def load_settings(
    path: str | Path | None = None, passed_over: list[str] | None = None
) -> dict[str, Any]:
    """The settings at `path` (`settings_path()` by default), the defaults where the file
    is silent or absent. `SettingsError` in words for a file that cannot be read or kept; a
    section, or a field of one, that this build does not know is passed over, the words added to
    `passed_over` where the caller gives it."""
    p = Path(path) if path is not None else settings_path()
    if not p.exists():
        return copy.deepcopy(DEFAULTS)
    return _checked(_read_file(p), passed_over)


def _set_aside(p: Path) -> Path:
    """The settings file at `p` copied beside itself under the hour's name, over no other file."""
    stem = f"{p.stem}-{datetime.now():%Y-%m-%d-%H%M%S}"
    aside, n = p.with_name(stem + p.suffix), 2
    while aside.exists():
        aside, n = p.with_name(f"{stem}-{n}{p.suffix}"), n + 1
    try:
        shutil.copy2(p, aside)
    except OSError as e:
        raise SettingsError(
            f"The settings file {p} could not be copied beside itself ({e}), so nothing was "
            "written over it."
        ) from None
    return aside


# A variable's name left in a path as text: PowerShell's form, or the Command Prompt's.
_UNFILLED = re.compile(r"\$env:[A-Za-z_][A-Za-z0-9_]*|%[A-Za-z_][A-Za-z0-9_()]*%")


# what both answers say more where a file was refused for a key: it is copied as it is
COPY_HOLDS_IT = "The copy holds that key too: take it out, or delete the copy."


def _nameless(data: Any, keys: list[str]) -> Any:
    """`data` with every name that is a key, or has a key's shape, put as what it is."""
    if isinstance(data, list):
        return [_nameless(v, keys) for v in data]
    if not isinstance(data, Mapping):
        return data
    out = {}
    for k, v in data.items():
        name = str(k)
        is_key = looks_like_a_key(name) or any(key and key in name for key in keys)
        out["(a name with a key's shape)" if is_key else k] = _nameless(v, keys)
    return out


def _refused_words(p: Path, why: SettingsError, kept: Mapping[str, Any], keys: list[str]) -> str:
    """Why settings are not kept over a file that was refused, and what would be lost by it."""
    try:
        found = _fields(_nameless(_read_file(p), keys), DEFAULTS)
    except SettingsError:
        found = {}
    ours = _fields(kept)
    lost = [name for name, v in found.items() if name not in ours or ours[name] != v]
    holds = (
        f"The file's own {', '.join(lost)} would be lost to the game."
        if lost
        else "What it holds cannot be told."
        if not found
        else "It holds nothing these have not."
    )
    return (
        f"Not kept: the settings file there was refused, and these would take its place. {why} "
        f"{holds} Kept in its place all the same, the file as it is now is first copied beside "
        "itself, under the date and the hour."
        + (f" {COPY_HOLDS_IT}" if isinstance(why, SettingsHoldAKey) else "")
    )


def save_settings(
    data: Mapping[str, Any],
    path: str | Path | None = None,
    replace: bool = False,
    said: list[str] | None = None,
) -> Path:
    """Write the settings (checked first, the credential store's keys among what is
    refused), outside the repository only, with the file's head saying what it holds. What the
    file there holds that this build does not know is written back as it was found. A file there
    that was refused, for any reason, is written over only on the player's word (`replace`; else
    `SettingsNotRead`, saying what would be lost), and is first copied beside itself, the copy
    named in `said` (carried fault 234: one button from every choice kept by a later build)."""
    p = Path(path) if path is not None else settings_path()
    unfilled = _UNFILLED.search(str(p))
    if unfilled:
        # a variable written for another terminal (`$env:APPDATA` typed at the Command
        # Prompt, `%APPDATA%` in PowerShell) stays as text, and the path is then a folder
        # of that name beside the game: said as what it is
        raise SettingsError(
            f"The settings path holds '{unfilled.group(0)}', a name the terminal did not "
            "fill in: it was written for another kind of terminal. In the Command Prompt a "
            "variable is written %NAME%; in PowerShell, $env:NAME. Set it again in the way "
            "of the window you are in, or leave it unset."
        )
    if inside_repository(p):
        raise SettingsError(
            f"The settings file {p} would be inside the game's folder; the settings live in "
            "the player's own place, outside the repository."
        )
    keys = stored_keys()
    kept = check_settings(data, keys=keys)
    if p.exists():
        try:
            found = _read_file(p)
            _checked(found)
            _no_key(_unknown(found), keys)  # what is written back as found, by the store's keys too
        except SettingsError as e:
            if not replace:
                raise SettingsNotRead(_refused_words(p, e, kept, keys)) from None
            aside = _set_aside(p)
            if said is not None:
                said.append(f"The file that was there is kept beside it: {aside}.")
                if isinstance(e, SettingsHoldAKey):
                    said.append(COPY_HOLDS_IT)
        else:
            kept = _merge(kept, _unknown(found))
            api = kept["doors"]["api"]
            api["models"] = _models_with(api.get("models"), _models_unknown(_checked(found)))
    p.parent.mkdir(parents=True, exist_ok=True)
    body = yaml.safe_dump(kept, sort_keys=False, allow_unicode=True, default_flow_style=False)
    p.write_text(HEAD + body, encoding="utf-8")
    return p


def place(settings: Mapping[str, Any], name: str, path: Path | None = None) -> Path:
    """A place the settings name (`saves`, `scenarios`), else its folder beside the
    settings file."""
    given = str((settings.get("places") or {}).get(name) or "")
    if given:
        return Path(given).expanduser()
    return (Path(path) if path is not None else settings_path()).parent / name


# ---------------------------------------------------------------------------
# The desktop client's entries (package 59, item 3)
# ---------------------------------------------------------------------------

ENTRY_PREFIX = "freesail-"
# The bridge's wait in a desktop entry, seconds (`mcp_server.MCP_WAIT_S`, kept here so that
# the settings need not load the MCP SDK): under the clients' sixty (package 68).
DESKTOP_WAIT_S = 50.0
# The desktop client's chat cuts a held call at 180 seconds (measured on 26 December 2026,
# package 152) and closes the bridge's program with it; ten seconds under that is the longest
# wait that is not remarked on
DESKTOP_WAIT_MOST_S = 170.0
MODEL_NAME_PLACEHOLDER = "SET THE MODEL'S EXACT NAME HERE"


def entry_name(station: str, ship: str = "") -> str:
    """The desktop client's name for a station's bridge: `freesail-captain`, and on another
    ship `freesail-captain-<her>`."""
    words = [station] + ([ship] if ship else [])
    slug = "-".join(re.sub(r"[^a-z0-9]+", "-", w.lower()).strip("-") for w in words)
    return ENTRY_PREFIX + slug


def _desktop_wait(given: Any) -> float | None:
    """The desktop client's wait as the settings have it, None for the game's own; refused in words
    where it is no number of seconds, as one written into the file by hand may be (carried fault
    449: it was kept unasked, and the entries then failed with an error of the server's)."""
    if given in (None, ""):
        return None
    try:
        wait = math.nan if isinstance(given, bool) else float(given)
    except (TypeError, ValueError, OverflowError):
        wait = math.nan
    if not math.isfinite(wait) or wait < 0:
        raise SettingsError(
            "The desktop client's wait (`doors.desktop.wait`) is a number of seconds, or left "
            f"empty for the game's own {DESKTOP_WAIT_S:g}, not '{given}'."
        )
    return given if isinstance(given, (int, float)) else wait


def long_wait_words(settings: Mapping[str, Any]) -> str:
    """What the harbour says of a desktop client's wait that its chat would cut, as the number
    is kept and as an entry is written with it; "" for one that is under. A word and no limit:
    the client's Code tab, which reads the same entry, has held a call for longer."""
    wait = float(((settings.get("doors") or {}).get("desktop") or {}).get("wait") or 0.0)
    if wait <= DESKTOP_WAIT_MOST_S:
        return ""
    return (
        f"The desktop client's wait is {wait:g} seconds. The app's chat cuts a call at 180 "
        "seconds and closes the bridge with it; 150 is under that."
    )


def desktop_entry(
    station: str,
    settings: Mapping[str, Any],
    game: str,
    *,
    ship: str = "",
    platform: str = sys.platform,
    root: Path = ROOT,
) -> dict[str, Any]:
    """The MCP bridge's entry for one station, in `.mcp.json`'s form: the command (`py` on
    Windows, `python3` elsewhere, or the settings' own), the game's address, the station,
    the model's name from the settings, and the game's folder on `PYTHONPATH`."""
    door = (settings.get("doors") or {}).get("desktop") or {}
    args = ["-m", "freesail.agents.mcp_server", "--game", game, "--station", station]
    if ship:
        args += ["--ship", ship]
    args += ["--model-name", str(door.get("model_name") or MODEL_NAME_PLACEHOLDER)]
    # the bridge's wait written into every entry, the settings' own or fifty seconds, under
    # the sixty after which the desktop clients cut a call (package 68, R-25)
    args += ["--wait", f"{float(door.get('wait') or DESKTOP_WAIT_S):g}"]
    return {
        "command": str(door.get("command") or python_command(platform)),
        "args": args,
        "env": {"PYTHONPATH": str(root), "PYTHONUTF8": "1"},
    }


def merged_desktop_config(
    existing: str | None, entries: Mapping[str, dict[str, Any]]
) -> dict[str, Any]:
    """The desktop client's configuration with these entries put in: every other server and
    setting the file holds kept as it was, an entry of the same name replaced."""
    try:
        doc = json.loads(existing) if existing and existing.strip() else {}
    except json.JSONDecodeError as e:
        raise SettingsError(
            f"The desktop client's configuration is not JSON ({e.msg} at line {e.lineno}); "
            "mend it or move it aside, and write the entries again."
        ) from None
    if not isinstance(doc, dict):
        raise SettingsError("The desktop client's configuration is not a JSON object.")
    servers = doc.get("mcpServers")
    if servers is None:
        servers = {}
    if not isinstance(servers, dict):
        raise SettingsError("The desktop client's configuration's mcpServers is not an object.")
    doc["mcpServers"] = {**servers, **{k: dict(v) for k, v in entries.items()}}
    return doc


def write_desktop_config(path: str | Path, entries: Mapping[str, dict[str, Any]]) -> Path | None:
    """Put the entries in the desktop client's configuration file, keeping the file as it
    was beside it (`.bak`) first. Returns the copy's path, or None for a new file. Refused
    inside the repository (an entry holds a model's name)."""
    p = Path(path)
    unfilled = _UNFILLED.search(str(p))
    if unfilled:
        # (as for the settings file's own path, `save_settings`: a folder of that name
        # was made and the page said "Written to")
        raise SettingsError(
            f"The path of the client's file holds '{unfilled.group(0)}', a name the terminal "
            "did not fill in: it was written for another kind of terminal. In the Command "
            "Prompt a variable is written %NAME%; in PowerShell, $env:NAME. Set it again in "
            "the way of the window you are in, or leave it unset."
        )
    if inside_repository(p):
        raise SettingsError(f"{p} is inside the game's folder; the client's file is not.")
    existing = p.read_text(encoding="utf-8") if p.exists() else None
    doc = merged_desktop_config(existing, entries)
    backup = None
    if existing is not None:
        backup = p.with_name(p.name + ".bak")
        backup.write_text(existing, encoding="utf-8")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return backup
