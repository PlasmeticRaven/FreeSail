"""The one reader of the game's own data files (`freesail/datafile.py`; package 128, step 3,
the lead's ruling of 2026-12-22): the YAML library's parser written in C for the files of
the game's own `data/` and `client/`, the Python parser for everything else and wherever
the C parser is absent or refuses. What is held here: that the two parsers make the same
document of every file the repository holds there; that the game is the same without the C
module; that a malformed file is told in the words it always was; that a text from outside
the game's own folders never reaches the C parser; that nothing is kept between two
readings; and that the two loaders of this hash read through the one function."""

from __future__ import annotations

import math
import pickle
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

from freesail import datafile
from freesail.ship.loader import load_spec
from freesail.ship.schema import ShipFileError
from freesail.world.ports import load_port

ROOT = Path(__file__).resolve().parents[1]
FRIGATE = ROOT / "data" / "ships" / "frigate-36.yaml"
# a port whose file places its own spots, so that it is made without a chart
A_PORT = ROOT / "data/ports/agadir.yaml"


def _the_same(a, b) -> bool:
    """Equal with the same types all the way down, and a mapping's keys in the same order."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return (
            list(a) == list(b)
            and all(type(x) is type(y) for x, y in zip(a, b, strict=True))
            and all(_the_same(a[k], b[k]) for k in a)
        )
    if isinstance(a, list):
        return len(a) == len(b) and all(_the_same(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, float):
        return a == b or (math.isnan(a) and math.isnan(b))
    return a == b


def _own_files() -> dict[str, list[Path]]:
    """Every YAML file under the game's own folders, by the folder it is dealt to: `client`,
    a file directly in `data/`, or the folder under `data/` it lies in."""
    dealt: dict[str, list[Path]] = {}
    for folder in datafile.OWN_FOLDERS:
        for path in sorted([*folder.rglob("*.yaml"), *folder.rglob("*.yml")]):
            parts = path.relative_to(ROOT).parts
            dealt.setdefault("/".join(parts[:2]) if len(parts) > 2 else parts[0], []).append(path)
    return dealt


OWN_FILES = _own_files()


def test_the_games_own_folders_are_data_and_client_and_hold_the_files_dealt_below():
    assert datafile.GAME == ROOT
    assert datafile.OWN_FOLDERS == (ROOT / "data", ROOT / "client")
    assert datafile.c_parser() is yaml.CSafeLoader, (
        "this Python's YAML library has no C parser: the game would be right and slow, and "
        "the comparison below cannot be made"
    )
    # the folders the measure found the time in, and enough files that none was missed
    assert {"data/ports", "data/ships", "data/evolutions", "data/charts", "client"} <= set(
        OWN_FILES
    )
    assert len(OWN_FILES["data/ports"]) >= 127 and len(OWN_FILES["data/ships"]) >= 24
    # every YAML file there is, found a second way (the builder's reader: with one folder
    # left out of the dealing, 27 files of 487, every test here passed)
    import os

    walked = {
        Path(folder) / name
        for own in datafile.OWN_FOLDERS
        for folder, _folders, names in os.walk(own)
        for name in names
        if name.lower().endswith((".yaml", ".yml"))
    }
    dealt = [path for paths in OWN_FILES.values() for path in paths]
    assert len(dealt) == len(set(dealt)) and set(dealt) == walked and len(walked) >= 487
    # and none named with capitals, which the dealing's own search would pass over
    assert all(path.suffix in (".yaml", ".yml") for path in walked)


@pytest.mark.parametrize("folder", sorted(OWN_FILES))
def test_every_yaml_file_of_the_games_own_gives_the_same_document_under_both_parsers(folder):
    """A file on which the two parsers part is red here, at the push that brings it: the
    same value, the same types and the same order of keys, or the same refusal. Known to
    part on malformed text (the module's own words give the count); no file here may."""
    assert OWN_FILES[folder]
    for path in OWN_FILES[folder]:
        text = path.read_text(encoding="utf-8")
        by_python = yaml.load(text, Loader=yaml.SafeLoader)  # noqa: S506
        by_c = yaml.load(text, Loader=yaml.CSafeLoader)  # noqa: S506
        assert _the_same(by_python, by_c), path.relative_to(ROOT).as_posix()
        assert datafile.is_the_games_own(path)
        assert _the_same(datafile.read_yaml(path), by_python), path.relative_to(ROOT).as_posix()


def test_the_comparison_tells_a_type_an_order_and_a_value_apart():
    assert _the_same({"a": [1, 2.0, "x", None, True]}, {"a": [1, 2.0, "x", None, True]})
    assert _the_same(float("nan"), float("nan"))
    for a, b in (
        ({"a": 1, "b": 2}, {"b": 2, "a": 1}),
        ({"a": 1}, {"a": 1.0}),
        ({"a": 1}, {"a": True}),
        ({1: "a"}, {True: "a"}),
        ({"a": ""}, {"a": None}),
        ([1, 2], [1, 2, 3]),
        ({"a": [1, {"b": "x"}]}, {"a": [1, {"b": "y"}]}),
    ):
        assert not _the_same(a, b), (a, b)


class _Spy:
    """Every call of the library's two doors, by which parser was asked."""

    def __init__(self, monkeypatch) -> None:
        self.asked: list[str] = []
        load = yaml.load

        def spied_load(stream, Loader):  # noqa: N803 - the library's own name
            self.asked.append(Loader.__name__)
            return load(stream, Loader)

        def spied_safe_load(stream):
            self.asked.append("safe_load")
            return load(stream, yaml.SafeLoader)

        monkeypatch.setattr(yaml, "load", spied_load)
        monkeypatch.setattr(yaml, "safe_load", spied_safe_load)


def test_the_two_loaders_read_the_games_own_files_through_the_one_function(monkeypatch):
    """A ship's file and a port's file of the game are parsed once each, by the C parser,
    and neither loader calls the library itself (read from the files, and seen by a spy on
    the library's doors)."""
    for module in ("freesail/ship/loader.py", "freesail/world/ports.py"):
        text = (ROOT / module).read_text(encoding="utf-8")
        assert "from freesail.datafile import read_yaml\n" in text, module
        assert "safe_load" not in text and "yaml.load" not in text and "Loader" not in text
    assert "import yaml" not in (ROOT / "freesail/world/ports.py").read_text(encoding="utf-8")
    spy = _Spy(monkeypatch)
    load_spec(FRIGATE)
    assert spy.asked == ["CSafeLoader"]
    del spy.asked[:]
    load_spec("data/ships/frigate-36.yaml")  # as a scenario names her, from the game's folder
    assert spy.asked == ["CSafeLoader"]
    del spy.asked[:]
    load_port(A_PORT)
    assert spy.asked == ["CSafeLoader"]


def test_a_file_outside_the_games_own_folders_never_reaches_the_c_parser(tmp_path, monkeypatch):
    """What a player or a model writes is parsed by the Python parser alone, as before: a
    ship's file in another folder, the same file named from another folder by a relative
    path, a path that climbs out of `data/`, and a link in the game's own folder's place
    that leads out of it."""
    theirs = tmp_path / "data" / "ships" / "frigate-36.yaml"
    theirs.parent.mkdir(parents=True)
    theirs.write_bytes(FRIGATE.read_bytes())
    assert not datafile.is_the_games_own(theirs)
    assert not datafile.is_the_games_own(ROOT / "data" / ".." / "pyproject.toml")
    assert not datafile.is_the_games_own(ROOT / "tests" / "browser_plans")
    assert not datafile.is_the_games_own("data/ships/\0.yaml")
    assert datafile.is_the_games_own(ROOT / "tests" / ".." / "data" / "ships" / "x.yaml")
    spy = _Spy(monkeypatch)
    assert replace(load_spec(theirs), source="") == replace(load_spec(FRIGATE), source="")
    assert spy.asked == ["safe_load", "CSafeLoader"]
    del spy.asked[:]
    monkeypatch.chdir(tmp_path)  # the same words now name the other file
    assert not datafile.is_the_games_own("data/ships/frigate-36.yaml")
    load_spec("data/ships/frigate-36.yaml")
    assert spy.asked == ["safe_load"]
    if sys.platform != "win32":  # a link wants a right Windows does not give every account
        own = tmp_path / "own"
        own.mkdir()
        (own / "led-out.yaml").symlink_to(theirs)
        monkeypatch.setattr(datafile, "OWN_FOLDERS", (own,))
        assert not datafile.is_the_games_own(own / "led-out.yaml")
        (own / "within.yaml").write_text("a: 1\n", encoding="utf-8")
        assert datafile.is_the_games_own(own / "within.yaml")
        del spy.asked[:]
        assert datafile.read_yaml(own / "led-out.yaml") is not None
        assert spy.asked == ["safe_load"]


def test_without_the_c_module_the_same_ship_and_the_same_port_are_made(monkeypatch):
    """A platform whose YAML library has no C module is slower and no different: the
    frigate's specification and a port, made with it and without, are equal, and to the
    byte when pickled as a save pickles them."""
    with_c = load_spec(FRIGATE), load_port(A_PORT)
    monkeypatch.delattr(yaml, "CSafeLoader")
    assert datafile.c_parser() is None
    spy = _Spy(monkeypatch)
    without = load_spec(FRIGATE), load_port(A_PORT)
    assert spy.asked == ["safe_load", "safe_load"]
    assert without == with_c and without[0] is not with_c[0]
    assert pickle.dumps(without) == pickle.dumps(with_c)


MALFORMED = {
    "a tab": "name: x\n\tclass: frigate\n",
    "a missing colon": "name x\nclass: frigate\n",
    "a bad indent": "hull:\n  length_m: 44\n beam_m: 11\nname: x\n",
    "an unclosed quote": 'name: "the quiet passage\nclass: frigate\n',
    "an unclosed bracket": "masts: [fore, main\nname: x\n",
    "not YAML at all": "{\\rtf1 hello [ } ]\n",
}


@pytest.mark.parametrize("mistake", sorted(MALFORMED))
def test_a_malformed_file_of_the_games_own_is_told_in_the_python_parsers_words(
    mistake, tmp_path, monkeypatch
):
    """The C parser's refusal names the line and no more; the Python parser's quotes the
    line and marks the place. A file of the game's own that is refused is parsed again by
    the Python parser, so that a person is told to the letter what they were told before:
    the same words from the ship's loader whether the file lies in the game's own folder or
    outside it, and those words the Python parser's."""
    spy = _Spy(monkeypatch)
    said = {}
    for where in ("own", "theirs"):
        folder = tmp_path / where
        folder.mkdir()
        if where == "own":
            monkeypatch.setattr(datafile, "OWN_FOLDERS", (folder,))
        path = folder / "ship.yaml"
        path.write_text(MALFORMED[mistake], encoding="utf-8")
        assert datafile.is_the_games_own(path) is (where == "own")
        del spy.asked[:]
        with pytest.raises(ShipFileError) as refused:
            load_spec(path)
        assert spy.asked == (["CSafeLoader", "safe_load"] if where == "own" else ["safe_load"])
        said[where] = str(refused.value).replace(path.as_posix(), "SHIP")
    assert said["own"] == said["theirs"]
    with pytest.raises(yaml.YAMLError) as python:
        yaml.load(MALFORMED[mistake], Loader=yaml.SafeLoader)  # noqa: S506
    assert said["own"] == f"SHIP: the file is not valid YAML ({python.value})."
    assert "\n" in said["own"] and "^" in said["own"]  # the line quoted, the place marked
    with pytest.raises(yaml.YAMLError) as c:
        yaml.load(MALFORMED[mistake], Loader=yaml.CSafeLoader)  # noqa: S506
    assert str(c.value) != str(python.value) and "^" not in str(c.value)


def test_where_the_two_parsers_part_on_a_malformed_text_is_known_and_kept_to_the_games_own(
    tmp_path, monkeypatch
):
    """The known differences of the first two kinds, each by one text (of 48,506 spoiled
    files: 446, 35, and one text that gave two documents, which is not made again here).
    A text the C parser refuses and the Python parser takes is taken, as before. A text the
    Python parser refuses and the C parser takes is taken ONLY in the game's own folders,
    where a test holds every file the repository has; outside them it is refused as it
    always was. If a later library closes a difference, this test says so."""
    own, theirs = tmp_path / "own", tmp_path / "theirs"
    own.mkdir()
    theirs.mkdir()
    monkeypatch.setattr(datafile, "OWN_FOLDERS", (own,))
    python_only = "crew: {hands: 2, stations:[quarterdeck, afterguard]}\n"
    c_only = "id: trim_\taff_sheet\n"
    for folder in (own, theirs):
        (folder / "python-only.yaml").write_text(python_only, encoding="utf-8")
        (folder / "c-only.yaml").write_text(c_only, encoding="utf-8")
    with pytest.raises(yaml.YAMLError):
        yaml.load(python_only, Loader=yaml.CSafeLoader)  # noqa: S506
    assert yaml.safe_load(python_only)["crew"]["hands"] == 2
    for folder in (own, theirs):
        assert datafile.read_yaml(folder / "python-only.yaml") == yaml.safe_load(python_only)
    with pytest.raises(yaml.YAMLError):
        yaml.safe_load(c_only)
    assert yaml.load(c_only, Loader=yaml.CSafeLoader) == {"id": "trim_\taff_sheet"}  # noqa: S506
    assert datafile.read_yaml(own / "c-only.yaml") == {"id": "trim_\taff_sheet"}
    with pytest.raises(yaml.YAMLError):
        datafile.read_yaml(theirs / "c-only.yaml")


def test_a_text_nested_deeper_than_any_data_file_goes_to_the_python_parser(tmp_path, monkeypatch):
    """The C library the downloads carry ends the whole process on a text nested some
    thousands deep (the builder's reader, on the locks' PyYAML 6.0.3: 2,000 brackets deep
    on a thread's stack), where the Python parser raises an error the game can tell. A text
    nested past `TOO_DEEP`, by brackets, braces or a line's indent, never reaches the C
    parser, in the game's own folders as anywhere; no file of the game's is near it."""
    assert datafile.TOO_DEEP == 100
    deepest = 0
    for paths in OWN_FILES.values():
        for path in paths:
            text = path.read_text(encoding="utf-8")
            assert not datafile.is_too_deep(text), path
            depth = most = 0
            for mark in text:
                depth += mark in "[{"
                most = max(most, depth)
                depth -= mark in "]}" and depth > 0
            deepest = max(deepest, most)
    assert deepest <= 10, deepest  # a tenth of the limit, counted as plainly as it counts
    monkeypatch.setattr(datafile, "OWN_FOLDERS", (tmp_path,))
    spy = _Spy(monkeypatch)
    for name, text, deep in (
        ("at the limit", "a: " + "[" * 100 + "]" * 100 + "\n", False),
        ("one past it", "a: " + "[" * 101 + "]" * 101 + "\n", True),
        ("braces and brackets together", "a: " + "{b: [" * 51 + "]}" * 51 + "\n", True),
        ("side by side, not nested", "a: [" + "[1], {b: 2}, " * 400 + "3]\n", False),
        ("an indent past it", "a:\n" + " " * 200 + "b: 1\n", True),
        ("an indent at it", "a:\n" + " " * 199 + "b: 1\n", False),
        ("thousands deep", "[" * 5000, True),
    ):
        path = tmp_path / "deep.yaml"
        path.write_text(text, encoding="utf-8")
        assert datafile.is_too_deep(text) is deep, name
        del spy.asked[:]
        try:
            datafile.read_yaml(path)
        except (yaml.YAMLError, RecursionError):
            pass  # as the Python parser always answered such a text
        assert spy.asked[0] == ("safe_load" if deep else "CSafeLoader"), name
        assert "CSafeLoader" not in spy.asked or not deep, name


def test_the_text_a_caller_has_read_is_the_text_parsed_and_any_error_of_the_c_parser_falls_back(
    tmp_path, monkeypatch
):
    """`read_yaml(path, text)` parses `text` and does not read the file again (the ship's
    loader reads it first, to answer for a missing file in its own words). And an error of
    the C parser's that is not a refusal of YAML (a character it cannot encode) is answered
    as the Python parser answers it, not let through."""
    monkeypatch.setattr(datafile, "OWN_FOLDERS", (tmp_path,))
    path = tmp_path / "ship.yaml"
    path.write_text("name: on the disk\n", encoding="utf-8")
    assert datafile.read_yaml(path, "name: as read\n") == {"name": "as read"}
    assert datafile.read_yaml(tmp_path / "no-such.yaml", "a: 1\n") == {"a": 1}
    outside = tmp_path.parent / "outside-the-own.yaml"
    answers = []
    for where in (path, outside):
        try:
            answers.append(repr(datafile.read_yaml(where, 'a: "\ud800"\n')))
        except Exception as e:  # noqa: BLE001
            answers.append(type(e).__name__)
    assert answers[0] == answers[1], answers
    loop = tmp_path / "loop.yaml"
    if sys.platform != "win32":
        loop.symlink_to(loop)
        assert datafile.is_the_games_own(loop) is False


def test_nothing_is_kept_between_two_readings(tmp_path, monkeypatch):
    """No document is held or shared: a file edited between two readings is read again, at
    the same size and within the same tick of the clock, and two readings of one file give
    two documents that share nothing."""
    monkeypatch.setattr(datafile, "OWN_FOLDERS", (tmp_path,))
    path = tmp_path / "port.yaml"
    path.write_text("seed: 111\nnews: [a]\n", encoding="utf-8")
    first = datafile.read_yaml(path)
    path.write_text("seed: 112\nnews: [a]\n", encoding="utf-8")
    assert datafile.read_yaml(path)["seed"] == 112 and first["seed"] == 111
    again = datafile.read_yaml(path)
    again["news"].append("b")
    assert datafile.read_yaml(path)["news"] == ["a"]
    a, b = load_spec(FRIGATE), load_spec(FRIGATE)
    assert a == b and a is not b
    assert not [n for n in vars(datafile) if "cache" in n.lower() and n != "__cached__"]


def test_the_downloads_smoke_test_asks_the_built_game_for_the_c_parser():
    """`tools/bundle_smoke.py` asks the download's own Python, started as its launcher
    starts it, whether the game's reader has the C parser and reads a ship's file with it to
    the same document, and fails the smoke test on any other answer. The question's script
    is run here by this Python, from the game's folder, and gives the one right answer."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import bundle_smoke
    finally:
        sys.path.remove(str(ROOT / "tools"))
    asked = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-c", bundle_smoke.ASK_THE_C_PARSER],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert asked.returncode == 0, asked.stderr[-2000:]
    assert asked.stdout.strip() == bundle_smoke.C_PARSER_ANSWER
    assert bundle_smoke.C_PARSER_ANSWER == "the C parser: yes - the same document: yes"
    # what is asked: the game's own reader, of a file of the game's own, against the Python
    # parser; and each "yes" is the question's own finding (a script that said yes whatever
    # it found passed every other line here)
    for words in (
        "have = datafile.c_parser() is not None and datafile.is_the_games_own(ship)\n",
        "same = datafile.read_yaml(ship) == yaml.safe_load(ship.read_text(encoding='utf-8'))\n",
        "'yes' if have else 'NO'",
        "'yes' if same else 'NO'",
    ):
        assert bundle_smoke.ASK_THE_C_PARSER.count(words) == 1, words
    without = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            "import yaml\ndel yaml.CSafeLoader\n" + bundle_smoke.ASK_THE_C_PARSER,
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert without.stdout.strip() == "the C parser: NO - the same document: yes", without.stderr
    text = (ROOT / "tools" / "bundle_smoke.py").read_text(encoding="utf-8")
    assert text.count("asked.returncode == 0 and asked.stdout.strip() == C_PARSER_ANSWER,") == 1
    assert '[str(its_python(top, machine)), "-I", "-B", "-X", "utf8", "-c", ASK_THE_C_PARSER]' in (
        text
    )
    for system, machine, python in (
        (True, "AMD64", "python/python.exe"),
        (False, "arm64", "python-arm64/bin/python3.11"),
        (False, "x86_64", "python-x86_64/bin/python3.11"),
    ):
        was = bundle_smoke.WINDOWS
        bundle_smoke.WINDOWS = system
        try:
            assert bundle_smoke.its_python(Path("top"), machine) == Path("top") / python
        finally:
            bundle_smoke.WINDOWS = was
    for launcher, python in (
        ("FreeSail.cmd", '"%HERE%python\\python.exe" -I -B -X utf8 -m freesail'),
        ("FreeSail.command", '"$PY" -I -B -X utf8 -m freesail'),
    ):
        assert python in (ROOT / "tools" / "bundle" / launcher).read_text(encoding="utf-8")
