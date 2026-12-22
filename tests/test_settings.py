"""The player's settings (package 59; spec M7b §21d; `freesail/settings.py`): the file's
place by platform, the Windows pieces tested by path (the settings' folder under
%APPDATA%, the desktop client's configuration file, the shortcut), the defaults, the
refusal of a key in any shape (truth 7b-110's first half), and the desktop client's
entries, one per station, put into its file with every other server kept.

The model names here are placeholders; the credential store is the tests' own.
"""

from __future__ import annotations

import json
import re
from pathlib import Path, PureWindowsPath

import pytest
import yaml

from freesail import settings as S

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER = "placeholder-model-name"  # no model is named here


# ---------------------------------------------------------------------------
# The places, by platform
# ---------------------------------------------------------------------------


def test_the_settings_live_in_appdata_on_windows_and_the_xdg_place_elsewhere():
    win = {"APPDATA": r"C:\Users\Owner\AppData\Roaming", "USERPROFILE": r"C:\Users\Owner"}
    home = Path("/home/owner")
    p = S.settings_path("win32", win, home)
    assert PureWindowsPath(str(p)).parts[-3:] == ("Roaming", "FreeSail", "settings.yaml")
    assert str(p).startswith(r"C:\Users\Owner\AppData\Roaming")
    # no APPDATA: the profile's own Roaming folder
    assert S.settings_path("win32", {}, home) == (
        home / "AppData" / "Roaming" / "FreeSail" / "settings.yaml"
    )
    assert S.settings_path("linux", {}, home) == home / ".config" / "freesail" / "settings.yaml"
    assert S.settings_path("linux", {"XDG_CONFIG_HOME": "/x"}, home) == Path(
        "/x/freesail/settings.yaml"
    )
    assert S.settings_path("darwin", {}, home) == (
        home / "Library" / "Application Support" / "FreeSail" / "settings.yaml"
    )
    # FREESAIL_SETTINGS names another file outright
    assert S.settings_path("win32", {**win, S.SETTINGS_ENV: "/elsewhere/s.yaml"}) == Path(
        "/elsewhere/s.yaml"
    )


def test_the_desktop_clients_file_and_the_python_command_by_platform():
    win = {"APPDATA": r"C:\Users\Owner\AppData\Roaming"}
    p = S.desktop_config_path("win32", win, Path("/h"))
    assert str(p).startswith(r"C:\Users\Owner\AppData\Roaming")
    assert PureWindowsPath(str(p)).parts[-2:] == ("Claude", "claude_desktop_config.json")
    assert S.desktop_config_path("darwin", {}, Path("/h")) == Path(
        "/h/Library/Application Support/Claude/claude_desktop_config.json"
    )
    assert S.desktop_config_path("linux", {}, Path("/h")) == Path(
        "/h/.config/Claude/claude_desktop_config.json"
    )
    assert S.python_command("win32") == "py" and S.python_command("linux") == "python3"


def test_the_shortcut_goes_to_the_game_folder_and_starts_the_harbour():
    win = {"USERPROFILE": r"C:\Users\Owner"}
    p = S.shortcut_path("win32", win, Path("/h"))
    assert str(p).startswith(r"C:\Users\Owner")
    assert PureWindowsPath(str(p)).parts[-2:] == ("Desktop", "FreeSail.cmd")
    text = S.shortcut_text("win32", Path(r"D:\Projects\FreeSail"))
    assert text == '@echo off\r\ncd /d "D:\\Projects\\FreeSail"\r\npy -m freesail\r\n'
    assert S.shortcut_path("linux", {}, Path("/h")) == Path(
        "/h/.local/share/applications/freesail.desktop"
    )
    assert "python3 -m freesail" in S.shortcut_text("linux", Path("/g"))
    assert S.shortcut_path("darwin", {}, Path("/h")) == Path("/h/Desktop/FreeSail.command")


# ---------------------------------------------------------------------------
# The file
# ---------------------------------------------------------------------------


def test_no_file_gives_the_defaults_and_a_kept_file_reads_back(tmp_path):
    path = tmp_path / "s" / "settings.yaml"
    assert S.load_settings(path) == S.DEFAULTS
    s = S.load_settings(path)
    s["game"]["seat"] = "officer"
    s["game"]["pace"] = "lockstep"
    s["doors"]["api"]["model"] = PLACEHOLDER
    s["doors"]["local"]["flags"] = "--ctx 32768"  # words are split into the flags
    S.save_settings(s, path)
    back = S.load_settings(path)
    assert back["game"]["seat"] == "officer" and back["game"]["pace"] == "lockstep"
    assert back["doors"]["local"]["flags"] == ["--ctx", "32768"]
    assert back["doors"]["api"]["model"] == PLACEHOLDER
    text = path.read_text(encoding="utf-8")
    assert text.startswith("# FreeSail's settings") and "No key is kept here" in text
    # the places beside the file unless named
    assert S.place(back, "scenarios", path) == path.parent / "scenarios"


@pytest.mark.parametrize(
    "field,value",
    [
        (("doors", "api", "key"), "anything"),
        (("doors", "api", "api_key"), "anything"),
        (("doors", "local", "token"), "x"),
        # put together here, so that no file of the repository holds a key's shape
        (("doors", "api", "model"), "sk" + "-ant-abcdefghijklmnopqrstuvwxyz0123"),
        (("doors", "api", "flags"), ["--key-file", "sk" + "-or-v1-0123456789abcdefABCDEF"]),
        (("doors", "desktop", "model_name"), "Ab3" * 20),
    ],
)
def test_a_key_in_any_shape_is_refused_and_nothing_is_written(tmp_path, field, value):
    path = tmp_path / "settings.yaml"
    s = S.load_settings(path)
    node = s
    for k in field[:-1]:
        node = node[k]
    node[field[-1]] = value
    with pytest.raises(S.SettingsError, match="key"):
        S.save_settings(s, path)
    assert not path.exists()


def test_the_key_the_credential_store_holds_is_refused_anywhere_in_the_file(tmp_path, monkeypatch):
    from messages_api import fake_store

    from freesail.agents.api import KEYRING_ACCOUNT, KEYRING_SERVICE

    store = fake_store(monkeypatch)
    key = "plain-words-key"  # not of a key's shape: found by the store's own copy
    store.set_password(KEYRING_SERVICE, KEYRING_ACCOUNT, key)
    s = S.load_settings(tmp_path / "x.yaml")
    s["doors"]["api"]["effort"] = key
    with pytest.raises(S.SettingsError, match="credential store has"):
        S.save_settings(s, tmp_path / "x.yaml")
    words = S.credential_words()
    assert any("is in the credential store" in w for w in words)
    assert not any(key in w for w in words)


def test_the_settings_and_the_players_places_are_never_inside_the_repository(tmp_path):
    with pytest.raises(S.SettingsError, match="outside the repository"):
        S.save_settings(S.DEFAULTS, ROOT / "settings.yaml")
    s = S.load_settings(tmp_path / "s.yaml")
    s["places"]["scenarios"] = str(ROOT / "data" / "scenarios")
    with pytest.raises(S.SettingsError, match="inside the game's folder"):
        S.save_settings(s, tmp_path / "s.yaml")
    with pytest.raises(S.SettingsError, match="pace"):
        S.check_settings({"game": {"pace": "fast"}})
    with pytest.raises(S.SettingsError, match="no section"):
        S.check_settings({"keys": {}})


# ---------------------------------------------------------------------------
# The desktop client's entries
# ---------------------------------------------------------------------------


def test_one_entry_per_station_in_the_mcp_json_form():
    s = S.load_settings(Path("/nonexistent/settings.yaml"))
    assert S.entry_name("captain") == "freesail-captain"
    assert S.entry_name("officer of the watch") == "freesail-officer-of-the-watch"
    assert S.entry_name("captain", "Palinure") == "freesail-captain-palinure"
    e = S.desktop_entry("director", s, "http://localhost:8000", platform="win32", root=ROOT)
    assert e["command"] == "py"
    assert e["args"][:2] == ["-m", "freesail.agents.mcp_server"]
    assert e["args"][e["args"].index("--station") + 1] == "director"
    assert e["args"][e["args"].index("--game") + 1] == "http://localhost:8000"
    assert e["args"][e["args"].index("--model-name") + 1] == S.MODEL_NAME_PLACEHOLDER
    assert e["env"] == {"PYTHONPATH": str(ROOT), "PYTHONUTF8": "1"}
    # the repository's own .mcp.json is of the same form
    mcp = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["freesail"]
    assert set(mcp) <= set(e) and mcp["args"][:2] == e["args"][:2]
    s["doors"]["desktop"]["model_name"] = PLACEHOLDER
    e = S.desktop_entry("captain", s, "http://localhost:8001", ship="Palinure", platform="linux")
    assert e["command"] == "python3"
    assert e["args"][e["args"].index("--ship") + 1] == "Palinure"
    assert e["args"][e["args"].index("--model-name") + 1] == PLACEHOLDER
    # the bridge's wait in every entry, under the desktop clients' sixty-second cut
    # (package 68, R-25), or the settings' own
    assert e["args"][-2:] == ["--wait", "50"]
    s["doors"]["desktop"]["wait"] = 200
    e = S.desktop_entry("captain", s, "http://localhost:8001", platform="linux")
    assert e["args"][-2:] == ["--wait", "200"]


def test_the_entries_go_into_the_clients_file_beside_its_other_servers(tmp_path):
    path = tmp_path / "Claude" / "claude_desktop_config.json"
    s = S.load_settings(tmp_path / "none.yaml")
    entries = {
        S.entry_name(st): S.desktop_entry(st, s, "http://localhost:8000")
        for st in ("captain", "director")
    }
    assert S.write_desktop_config(path, entries) is None  # a new file: no copy kept
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert sorted(doc["mcpServers"]) == ["freesail-captain", "freesail-director"]
    other = {
        "mcpServers": {"other": {"command": "x"}, "freesail-captain": {"command": "old"}},
        "theme": "dark",
    }
    path.write_text(json.dumps(other), encoding="utf-8")
    backup = S.write_desktop_config(path, entries)
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert doc["theme"] == "dark" and doc["mcpServers"]["other"] == {"command": "x"}
    assert doc["mcpServers"]["freesail-captain"]["args"][1] == "freesail.agents.mcp_server"
    assert backup is not None and json.loads(backup.read_text(encoding="utf-8")) == other
    path.write_text("{ not json", encoding="utf-8")
    with pytest.raises(S.SettingsError, match="not JSON"):
        S.write_desktop_config(path, entries)
    with pytest.raises(S.SettingsError, match="inside the game's folder"):
        S.write_desktop_config(ROOT / "claude_desktop_config.json", entries)


# ---------------------------------------------------------------------------
# The view's parts (package 135, step 3b; the lead's nudges 205 and 208)
# ---------------------------------------------------------------------------


def test_the_views_table_has_every_part_on_and_the_flat_light_by_default():
    """Every part the new view draws is on by default, as the owner played the pilot, and the
    hull's light is the pilot's flat one (nudge 205); the table names every part, built or not."""
    view = S.check_settings({})["view"]
    assert {k for k in view if k != "hull_light"} == set(S.VIEW_PARTS)
    assert all(view[part] is True for part in S.VIEW_PARTS)
    assert view["hull_light"] == "flat"
    assert S.view_table({}) == {"parts": dict.fromkeys(S.VIEW_PARTS, True), "hull_light": "flat"}


def test_a_settings_file_without_the_views_table_reads_as_every_part_on(tmp_path):
    """A file written before the table, or with no `view` in it, reads as every part on."""
    path = tmp_path / "settings.yaml"
    path.write_text("game:\n  pace: rule\n", encoding="utf-8")
    s = S.load_settings(path)
    assert S.view_table(s) == {"parts": dict.fromkeys(S.VIEW_PARTS, True), "hull_light": "flat"}


def test_a_part_and_the_hulls_light_are_kept_and_read_back(tmp_path):
    """A part set off and the smooth light are kept in the file and read back; the other parts
    stay on."""
    path = tmp_path / "settings.yaml"
    S.save_settings({"view": {"shadows": False, "coast": False, "hull_light": "smooth"}}, path)
    table = S.view_table(S.load_settings(path))
    assert table["hull_light"] == "smooth"
    assert [p for p, on in table["parts"].items() if not on] == ["shadows", "coast"]


@pytest.mark.parametrize(
    ("view", "words"),
    [
        ({"light": "no"}, "The view's light is on or off (true or false)."),
        ({"sky": True}, "The view has no part sky"),
        ({"hull_light": "bright"}, "The hull's light is flat or smooth, not 'bright'."),
    ],
)
def test_a_part_that_is_not_on_or_off_or_not_the_views_is_refused_in_words(tmp_path, view, words):
    """A part's setting is true or false, the hull's light one of its two words, and a name
    that is no part of the view is refused; nothing is written."""
    path = tmp_path / "settings.yaml"
    with pytest.raises(S.SettingsError) as refused:
        S.save_settings({"view": view}, path)
    assert words in str(refused.value)
    assert not path.exists()


MINE = {
    "game": {"compression": 6.0},
    "server": {"port": 8123},
    "view": {"shadows": False, "hull_light": "smooth"},
}
# what a later build may have kept beside them: a section, a part of the view, a door and a field
LATER = {
    "weather": {"rain": True, "gusts": [1, 2.5, "a squall"], "until": None},
    "view": {"rain": True, "rigging": False},
    "doors": {"telegraph": {"model": "", "arms": 2}},
    "game": {"crewed": {"boats": 3}},
}


def _kept_by_a_later_build(path):
    """A settings file with `MINE` in it and `LATER` beside, as a later build would write it, and
    what this build makes of `MINE` alone."""
    S.save_settings(MINE, path)
    mine = S.load_settings(path)
    path.write_text(yaml.safe_dump(S._merge(mine, LATER), sort_keys=False), encoding="utf-8")
    return mine


def test_what_a_later_build_kept_costs_the_player_that_alone(tmp_path):
    """A file kept by a build with a section, a part of the view, a door or a field this one has
    not: each is passed over and named in words, and every other setting of the file is read as it
    was kept (the lead's nudge 334 and carried fault 234: the whole file was refused, and the
    harbour came up on its defaults). Given to be kept, a section, a part or a door is still
    refused; and any other mistake in the file is still refused whole."""
    path = tmp_path / "settings.yaml"
    mine = _kept_by_a_later_build(path)
    said: list[str] = []
    assert S.load_settings(path, said) == mine == S.load_settings(path)
    assert said == [
        "This build does not know game.crewed.boats, doors.telegraph, view.rain, view.rigging, "
        "weather, which the settings file names: passed over here, and left in the file as found "
        "when the settings are kept."
    ]
    assert mine["game"]["compression"] == 6.0 and mine["server"]["port"] == 8123
    assert mine["view"]["shadows"] is False and mine["view"]["hull_light"] == "smooth"
    for more, words in (
        ({"view": LATER["view"]}, "The view has no part rain, rigging"),
        ({"weather": LATER["weather"]}, "The settings have no section weather"),
        ({"doors": LATER["doors"]}, "There is no door 'telegraph'"),
    ):
        with pytest.raises(S.SettingsError, match=words):
            S.check_settings(more)
    later = path.read_text(encoding="utf-8")
    path.write_text(later.replace("shadows: false", "shadows: 3"), encoding="utf-8")
    with pytest.raises(S.SettingsError, match="The view's shadows is on or off"):
        S.load_settings(path)


def test_what_this_build_does_not_know_is_in_the_file_after_a_keep(tmp_path):
    """The settings kept over a file holding what this build does not know: each is written back
    as it was found, beside what was changed, and is there again after a second keep (carried
    fault 234: the section was dropped, and the later build that made it lost its choices)."""
    path = tmp_path / "settings.yaml"
    mine = _kept_by_a_later_build(path)
    for compression in (2.0, 3.0):
        changed = S._merge(mine, {"game": {"compression": compression}})
        assert S.save_settings(changed, path) == path
        assert S.load_settings(path) == changed
        found = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert found == S._merge(changed, LATER)
        assert found["weather"] == LATER["weather"]
        assert found["view"]["rain"] is True and found["doors"]["telegraph"]["arms"] == 2
    assert list(tmp_path.iterdir()) == [path]  # and no copy was wanted


def test_what_this_build_does_not_know_may_hold_no_key_either(tmp_path):
    """A key in a section this build does not know is a key: the file is refused as ever, never
    passed over with it nor written back (truth 7b-110)."""
    path = tmp_path / "settings.yaml"
    for held in ({"token": "x"}, {"word": "sk-" + "a1B2" * 6}):
        path.write_text(yaml.safe_dump({"weather": held}), encoding="utf-8")
        with pytest.raises(S.SettingsError, match="the settings hold no key|hold no key"):
            S.load_settings(path)
        with pytest.raises(S.SettingsNotRead):
            S.save_settings(MINE, path)


REFUSED = {
    "a pace of a later build's": (
        "game:\n  pace: tidal\n  seat: master\nserver:\n  port: 9000\nweather: {rain: true}\n",
        "The pace is one of",
        "The file's own game.pace, game.seat, server.port, weather would be lost to the game.",
    ),
    "a section left empty": (
        "view:\nserver:\n  port: 8000\n",
        "'view' in",
        "The file's own view, server.port would be",
    ),
    "a list": ("- one\n- two\n", "The settings are a mapping", "What it holds cannot be told."),
    "no YAML": ("game: {pace: rule\n", "could not be read", "What it holds cannot be told."),
    "no text": (b"\xff\xfe\x00g", "could not be read", "What it holds cannot be told."),
}


@pytest.mark.parametrize("case", REFUSED)
def test_a_refused_file_is_never_written_over_in_silence(tmp_path, case):
    """A settings file refused, for any reason, is left byte for byte as it was by a keep, and the
    refusal says why and what of it would be lost. On the player's word it is kept over, and the
    old file is beside it, whole, under the date and the hour; and a second in the same second
    takes no other copy's name (carried fault 234: the harbour was up on its defaults, and "keep
    the settings" wrote them over every choice the file held)."""
    held, why, lost = REFUSED[case]
    held = held if isinstance(held, bytes) else held.encode()
    path = tmp_path / "settings.yaml"
    for copies in (1, 2):
        path.write_bytes(held)
        with pytest.raises(S.SettingsNotRead) as refused:
            S.save_settings(MINE, path)
        words = str(refused.value)
        assert words.startswith("Not kept: ") and why in words and lost in words, words
        assert path.read_bytes() == held and len(list(tmp_path.iterdir())) == copies
        said: list[str] = []
        S.save_settings(MINE, path, True, said)
        assert S.load_settings(path)["server"]["port"] == 8123
        aside = [p for p in tmp_path.iterdir() if p != path]
        assert len(aside) == copies and all(p.read_bytes() == held for p in aside)
        assert re.fullmatch(r"settings-\d{4}-\d\d-\d\d-\d{6}(-2)?\.yaml", aside[-1].name)
        assert len(said) == 1 and any(str(p) in said[0] for p in aside)


def test_a_refused_file_that_cannot_be_copied_is_not_written_over(tmp_path, monkeypatch):
    """The old file's copy first: where it cannot be made nothing is written, whatever the word."""
    path = tmp_path / "settings.yaml"
    path.write_text("game: {pace: tidal}\n", encoding="utf-8")

    def full(*_a, **_k):
        raise OSError("No space left on device")

    monkeypatch.setattr(S.shutil, "copy2", full)
    with pytest.raises(S.SettingsError, match="nothing was written over it"):
        S.save_settings(MINE, path, True)
    assert path.read_text(encoding="utf-8") == "game: {pace: tidal}\n"


def _no_table(name: str, how: str) -> str:
    return (
        f"'{name}' in the settings is a table, each of its fields on a line of its own under it; "
        f"it was {how}."
    )


NO_TABLES = [
    *[(f"{section}:\n", _no_table(section, "left empty")) for section in S.DEFAULTS],
    *[(f"doors:\n  {door}:\n", _no_table(f"doors.{door}", "left empty")) for door in S.DOORS],
    ("game:\n  crewed:\n", _no_table("game.crewed", "left empty")),
    ("game:\n  crewed: 5\n", _no_table("game.crewed", "given as '5'")),
    ("view: true\n", _no_table("view", "given as true")),
    ("view: off\n", _no_table("view", "given as false")),
    ("view: [light]\n", _no_table("view", "given as a list")),
    ("game: lockstep\n", _no_table("game", "given as 'lockstep'")),
]


@pytest.mark.parametrize(
    ("text", "words"), NO_TABLES, ids=[" ".join(t.split()) for t, _ in NO_TABLES]
)
def test_a_section_left_empty_or_given_as_one_value_is_refused_in_words(tmp_path, text, words):
    """Each section of the file, each door and the crewed budget is a table of its fields: one
    left empty (`view:` with nothing under it), or given as a single value or a list, is
    refused in words when the file is read, as every other mistake is, never raised as an
    error of the code (the A2 reader's nudge 283: the harbour did not come up); and the same
    given to be kept writes nothing."""
    path = tmp_path / "settings.yaml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(S.SettingsError) as refused:
        S.load_settings(path)
    assert str(refused.value) == words
    kept = tmp_path / "kept.yaml"
    with pytest.raises(S.SettingsError) as refused:
        S.save_settings(yaml.safe_load(text), kept)
    assert str(refused.value) == words
    assert not kept.exists()
