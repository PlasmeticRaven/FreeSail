"""The player's settings (package 59; spec M7b §21d; `freesail/settings.py`): the file's
place by platform, the Windows pieces tested by path (the settings' folder under
%APPDATA%, the desktop client's configuration file, the shortcut), the defaults, the
refusal of a key in any shape (truth 7b-110's first half), and the desktop client's
entries, one per station, put into its file with every other server kept.

The model names here are placeholders; the credential store is the tests' own.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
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


@pytest.mark.parametrize("said", ["abc", "50 seconds", -5, True, [50], float("nan"), float("inf")])
def test_a_desktop_wait_that_is_no_number_is_refused_in_words(tmp_path, said):
    """Carried fault 449: written into the file by hand, it was kept unasked, and the entries shown
    after it failed with an error of the server's."""
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"doors": {"desktop": {"wait": said}}}), encoding="utf-8")
    with pytest.raises(S.SettingsError, match="The desktop client's wait .* number of seconds"):
        S.load_settings(path)


@pytest.mark.parametrize(
    "said, wait", [(None, "50"), ("", "50"), (0, "50"), ("150", "150"), (90.5, "90.5")]
)
def test_a_desktop_wait_that_is_a_number_or_left_empty_goes_into_the_entry(tmp_path, said, wait):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"doors": {"desktop": {"wait": said}}}), encoding="utf-8")
    e = S.desktop_entry("captain", S.load_settings(path), "http://localhost:8001")
    assert e["args"][-2:] == ["--wait", wait]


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
    assert {k for k in view if k not in ("hull_light", S.SHIPS_MOST)} == set(S.VIEW_PARTS)
    assert view[S.SHIPS_MOST] is None  # as many as may be at full detail
    assert all(view[part] is True for part in S.VIEW_PARTS)
    assert view["hull_light"] == "flat"
    assert S.view_table({}) == {"parts": dict.fromkeys(S.VIEW_PARTS, True), "hull_light": "flat"}


@pytest.mark.parametrize(
    ("said", "kept"), [(None, None), ("", None), (0, 0), (4, 4), ("20", 20), (12.0, 12)]
)
def test_the_most_ships_the_view_draws_is_a_whole_number_or_left_empty(tmp_path, said, kept):
    path = tmp_path / "settings.yaml"
    S.save_settings({"view": {S.SHIPS_MOST: said}}, path)
    assert S.load_settings(path)["view"][S.SHIPS_MOST] == kept


def test_a_settings_file_from_before_the_most_ships_is_read_as_it_stands(tmp_path):
    """Gate m8a's file, whose view has its parts and the hull's light and no more: read, the
    rest of it kept, and the most ships as many as may be at full detail."""
    path = tmp_path / "settings.yaml"
    parts = {part: part != S.VIEW_PARTS[0] for part in S.VIEW_PARTS}
    before = {"view": {**parts, "hull_light": S.HULL_LIGHTS[-1]}}
    path.write_text(yaml.safe_dump(before), encoding="utf-8")
    view = S.load_settings(path)["view"]
    assert view == {**before["view"], S.SHIPS_MOST: None}


@pytest.mark.parametrize("said", [-1, 2.5, "many", True, [4], float("inf")])
def test_a_most_ships_that_is_no_whole_number_is_refused_in_words(tmp_path, said):
    path = tmp_path / "settings.yaml"
    with pytest.raises(S.SettingsError, match="The most ships the view draws is a whole number"):
        S.save_settings({"view": {S.SHIPS_MOST: said}}, path)
    assert not path.exists()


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


def test_what_a_model_holds_that_this_build_does_not_know_is_kept_with_her(tmp_path):
    """The API door's models are a list, and a field in one that this build does not know was read
    without a word and lost at the next keep. It is named, and goes back to the model it was
    found in, wherever she now stands in the list, however she is written there (the harbour's
    page keeps a name alone, or a name and a dialect), and goes out with her."""
    path = tmp_path / "settings.yaml"
    models = ["alone", {"name": "far", "reach": 3}, {"name": "near", "dialect": "openrouter"}]
    models += [{"name": "gone", "arms": 2}]
    held = {"doors": {"api": {"models": models}}}
    path.write_text(yaml.safe_dump(held), encoding="utf-8")
    said: list[str] = []
    settings = S.load_settings(path, said)
    assert settings["doors"]["api"]["models"] == models
    assert said and "does not know doors.api.models.arms, doors.api.models.reach," in said[0]
    for now, kept in (
        (["near", "alone", "far"], ["near", "alone", {"reach": 3, "name": "far"}]),
        (
            [{"name": "far", "dialect": "openrouter"}],
            [{"reach": 3, "name": "far", "dialect": "openrouter"}],
        ),
    ):
        settings["doors"]["api"]["models"] = now
        S.save_settings(settings, path)
        found = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert found["doors"]["api"]["models"] == kept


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


# a made-up string with a key's shape, which is nobody's
A_KEY = "sk-" + "a1B2" * 6
# a file with it in the wrong place, and where the words say it is
MISPLACED = {
    "a value": (f"doors: {{api: {{model: {A_KEY}}}}}\n", "'doors.api.model' has the shape"),
    "a value in a list": (
        f"doors: {{api: {{models: [{{name: {A_KEY}}}]}}}}\n",
        "'doors.api.models[0].name' has",
    ),
    "a section's name": (f"{A_KEY}: 1\n", "The name of a section has the shape of a key"),
    "a section's name, a table": (f"{A_KEY}: {{pace: rule}}\n", "The name of a section has"),
    "a field's name": (
        f"view: {{{A_KEY}: true}}\n",
        "The name of a field of 'view' has the shape",
    ),
    "a field's name, deeper": (
        f"doors: {{api: {{{A_KEY}: 1}}}}\n",
        "The name of a field of 'doors.api' has",
    ),
    "a field's name, in a list": (
        f"doors: {{api: {{models: [{{name: far, {A_KEY}: 1}}]}}}}\n",
        "The name of a field of 'doors.api.models[0]' has",
    ),
    "a door's name": (f"doors: {{{A_KEY}: {{}}}}\n", "The name of a field of 'doors' has"),
    "a line that is no YAML": (f"game: {{}}\n  {A_KEY}: : 1\n", "is no YAML at line 2, column"),
    "a word that stands alone": (f"game: {{}}\n{A_KEY}\n", "is no YAML at line "),
    "a mark of YAML's own": (f"game: {{}}\nview: *{A_KEY}\n", "is no YAML at line 2, column 7"),
    "a tag of YAML's own": (f"game: !{A_KEY} 1\n", "is no YAML at line 1, column 7"),
}


@pytest.mark.parametrize("case", MISPLACED)
def test_a_key_in_the_wrong_part_of_the_file_is_told_by_its_place_alone(tmp_path, caplog, case):
    """A key's shape is looked for in the names of sections and fields too, and a file that is no
    YAML is told by its line and its column: at the reading, at the refusal of a keep over it, and
    after a keep on the player's word, the words say where it is and never what (the parser's
    words quote the line, and a section this build does not know was named whole)."""
    text, words = MISPLACED[case]
    path = tmp_path / "settings.yaml"
    path.write_text(text, encoding="utf-8")
    passed_over: list[str] = []
    with pytest.raises(S.SettingsError) as read:
        S.load_settings(path, passed_over)
    assert words in str(read.value), str(read.value)
    with pytest.raises(S.SettingsNotRead) as refused:
        S.save_settings(MINE, path)
    assert words in str(refused.value)
    said: list[str] = []
    S.save_settings(MINE, path, True, said)
    everything = [str(read.value), str(refused.value), *passed_over, *said, caplog.text]
    everything += [path.read_text(encoding="utf-8")]
    assert not [w for w in everything if A_KEY[3:] in w or "a1B2a1B2" in w]


def test_the_copy_of_a_file_refused_for_a_key_is_said_to_hold_it(tmp_path, monkeypatch):
    """The old file is copied as it was, its key with it: both answers say so, and what to do.
    Said of no file refused for another reason. The credential store's own key is one as well,
    whatever its shape, in a value or a name of a section this build does not know."""
    path = tmp_path / "settings.yaml"
    monkeypatch.setattr(S, "stored_keys", lambda: ["the-store's-own"])
    held = [text for text, words in MISPLACED.values() if "no YAML" not in words]
    held += ["game: {token: x}\n", 'weather: {rain: "it is the-store\'s-own"}\n']
    held += ['weather: {"the-store\'s-own": 1}\n']
    more = "The copy holds that key too: take it out, or delete the copy."
    for text, holds in [*((t, True) for t in held), ("game: {pace: tidal}\n", False)]:
        path.write_text(text, encoding="utf-8")
        with pytest.raises(S.SettingsNotRead) as refused:
            S.save_settings(MINE, path)
        assert str(refused.value).endswith(" " + more) is holds, text
        said: list[str] = []
        S.save_settings(MINE, path, True, said)
        assert said[0].startswith("The file that was there is kept beside it: ")
        assert said[1:] == ([more] if holds else []), text
        assert "the-store's-own" not in "".join([str(refused.value), *said])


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
    "a day that is none": (
        "weather: {until: 2026-13-45}\n",
        "could not be read (it is no YAML)",
        "What it holds cannot be told.",
    ),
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


def test_a_settings_path_with_a_variable_the_terminal_did_not_fill_in_is_said_as_that(tmp_path):
    """A variable written for another kind of terminal stays in the path as text (the
    owner typed PowerShell's form at the Command Prompt, 22 December 2026): the settings
    would then be written in a folder of that name beside the game, and the refusal said
    only that the file "would be inside the game's folder". It says what happened."""
    data = S.load_settings(tmp_path / "none.yaml")
    for odd, name in (
        ("$env:APPDATA/FreeSail/settings.yaml", "$env:APPDATA"),
        ("%APPDATA%/FreeSail/settings.yaml", "%APPDATA%"),
        (str(tmp_path / "%LOCALAPPDATA%" / "settings.yaml"), "%LOCALAPPDATA%"),
    ):
        with pytest.raises(S.SettingsError) as refused:
            S.save_settings(data, odd)
        said = str(refused.value)
        assert f"The settings path holds '{name}', a name the terminal did not fill in" in said
        assert "%NAME%" in said and "$env:NAME" in said
    # a path that merely holds a percent sign or a dollar is written as ever
    plain = tmp_path / "100% mine $" / "settings.yaml"
    assert S.save_settings(data, plain) == plain


# What the machine's variable for its settings file held when this file was read in,
# which is at collection, before any test or fixture of the run
SETTINGS_NAMED_AT_COLLECTION = os.environ.get("FREESAIL_SETTINGS")
DESKTOP_NAMED_AT_COLLECTION = os.environ.get("FREESAIL_DESKTOP_CONFIG")
# (the variable by which the API door's client library is told its folder of profiles)
LIBRARYS_FOLDER = "ANTHROPIC_CONFIG_DIR"
LIBRARYS_FOLDER_AT_COLLECTION = os.environ.get(LIBRARYS_FOLDER)
# The names under which a machine may hold a key or a token (written out here: the API
# door's own list of its keys' names, and the client library's name for a token)
MACHINES_KEYS = (
    "FREESAIL_API_KEY",
    "ANTHROPIC_API_KEY",
    "FREESAIL_OPENROUTER_KEY",
    "OPENROUTER_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
)
KEYS_AT_COLLECTION = sorted(name for name in MACHINES_KEYS if name in os.environ)


def test_no_test_runs_under_a_settings_file_of_the_machines():
    """Under the suite the machine's variable for its settings file names a file that is
    not there and cannot be made, set by the shared fixtures before any test is
    collected (the next test runs this one on a machine that names a profile of its
    own): not the file the machine named, and not the person's own default file, which
    no test opens. Read at its default the settings are the defaults, and a write at
    the default is refused."""
    named = os.environ.get("FREESAIL_SETTINGS")
    assert named and named == SETTINGS_NAMED_AT_COLLECTION  # set by collection, not after
    path = S.settings_path()
    assert str(path) == named and path.name == "settings.yaml"
    # no file of the machine's: under the tests' own folder, where the person's is not
    tests = Path(__file__).resolve().parent
    assert tests in path.parents
    without = {k: v for k, v in os.environ.items() if k != "FREESAIL_SETTINGS"}
    persons = S.settings_path(environ=without)
    assert persons != path and tests not in persons.parents
    # not there, and not to be made: a part of its path is a file
    assert not path.exists() and any(p.is_file() for p in path.parents)
    assert S.load_settings() == S.DEFAULTS
    with pytest.raises(S.SettingsError, match="inside the game's folder"):
        S.save_settings(S.load_settings())
    assert not path.exists()
    # and the same of the desktop client's configuration file: under the suite a harbour
    # left at its default looks for it beside that file, where there is none, and not in
    # the person's own place
    named = os.environ.get("FREESAIL_DESKTOP_CONFIG")
    assert named and named == DESKTOP_NAMED_AT_COLLECTION
    desktop = S.desktop_config_path()
    assert str(desktop) == named and desktop.name == "claude_desktop_config.json"
    assert desktop.parent == path.parent and not desktop.exists()
    theirs = S.desktop_config_path(
        environ={k: v for k, v in os.environ.items() if k != "FREESAIL_DESKTOP_CONFIG"}
    )
    assert theirs != desktop and tests not in theirs.parents
    # and of the folder the API door's client library reads a person's profile from:
    # the library's own variable names one beside those files, which is not there
    folder = os.environ.get(LIBRARYS_FOLDER)
    assert folder and folder == LIBRARYS_FOLDER_AT_COLLECTION
    assert Path(folder).parent == path.parent and not Path(folder).exists()
    # and under no key or token of the machine's own, from collection on: the API door,
    # or its client library built bare, would take one
    assert KEYS_AT_COLLECTION == [] and not [n for n in MACHINES_KEYS if n in os.environ]


def test_the_keys_the_suite_puts_aside_are_every_name_the_api_door_reads():
    """The shared fixtures' list of the names is written out there; it holds every name
    the API door reads a key from, so that a name added to the door's list and not put
    aside by the suite fails here."""
    import conftest

    from freesail.agents import api

    assert set(api.OTHER_DOORS_KEY_ENV) <= set(conftest.MACHINES_KEYS)
    assert set(conftest.MACHINES_KEYS) == set(MACHINES_KEYS)
    # the token's name by name: it is on neither list but these two written by hand, and
    # struck from both nothing else would fail
    assert "ANTHROPIC_AUTH_TOKEN" in conftest.MACHINES_KEYS


def test_the_clients_own_file_is_the_platforms_whatever_the_variable_names(tmp_path):
    """The desktop client knows nothing of the game's variable: its own file is where the
    platform keeps it, and a file named otherwise is told from it."""
    named = {"FREESAIL_DESKTOP_CONFIG": str(tmp_path / "x.json")}
    own = Path("/h/.config/Claude/claude_desktop_config.json")
    assert S.clients_own_desktop_config("linux", named, Path("/h")) == own
    assert S.clients_own_desktop_config("linux", {}, Path("/h")) == own
    theirs = S.clients_own_desktop_config()
    assert S.not_the_clients_own(tmp_path / "x.json") == str(theirs)
    assert S.not_the_clients_own(theirs) == ""
    assert S.not_the_clients_own(S.desktop_config_path()) == str(theirs)  # (the suite's)


def test_a_clients_file_path_the_terminal_did_not_fill_in_is_said_as_that(tmp_path):
    """The door's reader, on bca3207b: a variable written for another kind of terminal
    stayed in the path as text; a folder of that name was made and the page said
    "Written to". The entries are not written, nothing is made, and the refusal says
    what happened, as the settings file's own path does."""
    entries = {"freesail-captain": {"command": "py", "args": []}}
    for odd, name in (
        (str(tmp_path / "$env:APPDATA" / "Claude" / "c.json"), "$env:APPDATA"),
        (str(tmp_path / "%APPDATA%" / "Claude" / "c.json"), "%APPDATA%"),
    ):
        with pytest.raises(S.SettingsError) as refused:
            S.write_desktop_config(odd, entries)
        said = str(refused.value)
        assert f"The path of the client's file holds '{name}', a name the terminal did not" in said
        assert "%NAME%" in said and "$env:NAME" in said
    assert list(tmp_path.iterdir()) == []
    plain = tmp_path / "100% mine $" / "c.json"
    assert S.write_desktop_config(plain, entries) is None and plain.exists()


def test_a_variable_names_the_desktop_clients_file_where_the_settings_name_none(tmp_path):
    """`FREESAIL_DESKTOP_CONFIG` names the desktop client's configuration file, as
    `FREESAIL_SETTINGS` names the settings file; unset or empty, the platform's place
    as before; and a place the settings name comes before either (the harbour's rule)."""
    named = tmp_path / "another" / "claude_desktop_config.json"
    assert S.desktop_config_path("linux", {"FREESAIL_DESKTOP_CONFIG": str(named)}) == named
    assert S.desktop_config_path("win32", {"FREESAIL_DESKTOP_CONFIG": str(named)}) == named
    for environ in ({}, {"FREESAIL_DESKTOP_CONFIG": ""}):
        assert S.desktop_config_path("linux", environ, Path("/h")) == Path(
            "/h/.config/Claude/claude_desktop_config.json"
        )


def inner_environment(profile: Path) -> dict[str, str]:
    """The environment of a suite started on a machine that names `profile` as its
    settings file: this run's, less what is this run's own and not the machine's (the
    shard it was dealt, which would deal the inner run's one test away; pytest's and
    its workers' own variables), so that the inner run is the same wherever the outer
    one is started."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "FREESAIL_"))}
    desktop = profile.with_name("claude_desktop_config.json")
    theirs = {
        "FREESAIL_SETTINGS": str(profile),
        "FREESAIL_DESKTOP_CONFIG": str(desktop),
        LIBRARYS_FOLDER: str(profile.with_name("the machine's own profiles")),
        # (made-up values, of no key's shape: the machine holds something under each)
        **{name: "the machine's own, not a key" for name in MACHINES_KEYS},
    }
    return {**env, **theirs}


def test_the_inner_runs_environment_holds_nothing_of_this_runs_own(tmp_path, monkeypatch):
    """The second reader's finding: started in a shard, the outer run handed its shard
    to the inner one, which then dealt its one test away and failed in five shards of
    six. Whatever the outer run was given (a shard, a worker's own variables, options
    for pytest), the inner run gets none of it, and the machine's profile alone."""
    for name, value in (
        ("FREESAIL_SHARD", "2/6"),
        ("PYTEST_ADDOPTS", "-k nothing"),
        ("PYTEST_XDIST_WORKER", "gw9"),
        ("PYTEST_XDIST_WORKER_COUNT", "12"),
        ("PYTEST_CURRENT_TEST", "a test"),
    ):
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("PATH", os.environ.get("PATH", "") or "somewhere")
    env = inner_environment(tmp_path / "settings.yaml")
    assert not [k for k in env if k.startswith("PYTEST_")]
    ours = sorted(k for k in env if k.startswith("FREESAIL_"))
    assert ours == [
        "FREESAIL_API_KEY",
        "FREESAIL_DESKTOP_CONFIG",
        "FREESAIL_OPENROUTER_KEY",
        "FREESAIL_SETTINGS",
    ]
    assert all(env[name] == "the machine's own, not a key" for name in MACHINES_KEYS)
    assert env["FREESAIL_DESKTOP_CONFIG"] == str(tmp_path / "claude_desktop_config.json")
    assert env[LIBRARYS_FOLDER] == str(tmp_path / "the machine's own profiles")
    assert env["FREESAIL_SETTINGS"] == str(tmp_path / "settings.yaml")
    assert env["PATH"] == os.environ["PATH"]  # the machine's own is kept


@pytest.mark.parametrize("workers", ["0", "2"])
def test_the_suite_puts_the_machines_settings_variable_aside_before_any_test(tmp_path, workers):
    """A machine whose own environment names a real profile (package 148: the one road
    round the guard that only the shared fixtures can close). The suite, started there,
    runs the test above with the machine's name gone before this file was read in, in
    the one process and in workers, and nothing is read from or written beside the
    profile it named."""
    profile = tmp_path / "a real profile" / "settings.yaml"
    # started in the game's own folder, as the suite is, so that the game read is this one
    root = Path(__file__).resolve().parent.parent
    inner = f"tests/{Path(__file__).name}::test_no_test_runs_under_a_settings_file_of_the_machines"
    report = tmp_path / "ran.xml"
    ran = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-n", workers]
        + [f"--junitxml={report}", inner],
        cwd=root,
        env=inner_environment(profile),
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert ran.returncode == 0, ran.stdout[-2000:] + ran.stderr[-2000:]
    # the one test was run, and passed (a run that collected nothing would also end well)
    said = report.read_text(encoding="utf-8")
    assert re.search(r'tests="1"', said) and re.search(r'failures="0"', said), said[:400]
    assert 'errors="0"' in said and 'skipped="0"' in said
    assert not profile.parent.exists()


def test_fault_443_whether_a_ship_with_a_station_held_is_kept_in_full_is_a_setting(tmp_path):
    """A settings file of before has no word of it, and is as the scenario says; the words are
    those a scenario's `crewed: {stationed: ...}` is read by; any other is refused in words."""
    from freesail.world.crews import crewed_settings_of

    path = tmp_path / "settings.yaml"
    path.write_text("game:\n  crewed:\n    cap: 6\n    range_nm: null\n", encoding="utf-8")
    assert S.load_settings(path)["game"]["crewed"] == {"cap": 6, "range_nm": None, "stationed": ""}
    for word in S.CREWED_STATIONED:
        S.save_settings({"game": {"crewed": {"stationed": word}}}, path)
        kept = S.load_settings(path)["game"]["crewed"]
        assert kept == {"cap": None, "range_nm": None, "stationed": word}
        assert crewed_settings_of(kept) == {"stationed": word}
    path.write_text("game:\n  crewed:\n    stationed: sometimes\n", encoding="utf-8")
    with pytest.raises(S.SettingsError) as refused:
        S.load_settings(path)
    assert str(refused.value) == (
        "A ship with a station held is kept at full detail 'always' or 'by the cap' "
        "(`game.crewed.stationed`), not 'sometimes'."
    )
