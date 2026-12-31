"""Truth 7-998, carried fault 307: a save with an entry of a kind this build does not know is a
newer build's, and is refused in plain words before anything is made of it. An input stopped the
load on a bare error; a station's act was passed over, and the game loaded was another with not a
word."""

from __future__ import annotations

import gzip
import inspect
import io
import json
import re
from pathlib import Path
from typing import Any

import pytest

from freesail.api.session import ship_factory
from freesail.core import acts, replay
from freesail.ui.console import Console
from tests.test_clock_fault import _held, frigate_world
from tests.test_crews import hove_to_world
from tests.test_ship_not_there import BRIG

SAVES = Path(__file__).resolve().parent / "fixtures" / "saves"
NEWER = {"name": "m99z", "rules": "0123456789abcdef"}
UNKNOWN = {"tick": 45, "tide_set": {"m": 2}}


def _game(folder: Path, where: str) -> Path:
    w = frigate_world()
    _held(w, "second officer", every=30)
    w.run(40)
    w.submit("say all is well")
    w.run(40)
    if where == "an input, with its checkpoint":
        w.inputs.append(dict(UNKNOWN))
        return replay.save_to_file(w, folder / "game.json")
    path = replay.save_to_file(w, folder / "game.json", checkpoint=False)
    d = json.loads(path.read_text())
    if where == "an input":
        d["inputs"].append(dict(UNKNOWN))
    else:
        d["station_acts"].append({"after_inputs": 1, "station": "second officer", **UNKNOWN})
    path.write_text(json.dumps(d))
    return path


@pytest.mark.parametrize("newer", [True, False], ids=["a newer build's", "saved again by this"])
@pytest.mark.parametrize("where", ["an input", "an act", "an input, with its checkpoint"])
def test_truth_7_998_an_entry_not_known_is_refused_in_words_however_it_is_asked_for(
    where, newer, tmp_path
):
    path = _game(tmp_path, where)
    if newer:
        path.write_text(
            json.dumps(json.loads(path.read_text()) | {"build": NEWER, "builds": [NEWER]})
        )
    for asked in ({}, {"replay_anyway": True}, {"until_tick": 20}):
        with pytest.raises(replay.ReplayRefused) as refused:
            replay.load_report(path, ship_factory, **asked)
        first, said = refused.value.report.words
        assert first == f"Not loaded: {path}." and refused.value.report.how == "refused"
        assert "was played on another build" in said and "It cannot be opened here" in said
        assert ("m99z" in said) is newer and "tide_set" not in said
    c = Console(frigate_world(), out=io.StringIO())
    in_hand = c.world
    c.handle_line(f"replay {path}")
    assert c.world is in_hand and said in c.out.getvalue()


def test_every_kind_of_input_that_is_given_again_is_known_and_no_other():
    """The list beside `_give` is its own branches, so that a new kind is not refused by the build
    that writes it, nor one passed on that it has no branch for."""
    given = set(re.findall(r'if "(\w+)" in entry', inspect.getsource(replay._give)))
    assert given | {"line"} == replay.INPUT_KINDS
    asked = set(re.findall(r'if "(\w+)" in entry', inspect.getsource(acts.give)))
    assert asked | set(acts.APPLIERS) == acts.known_kinds()


def test_every_kept_save_is_known():
    kept = sorted(p for p in SAVES.rglob("*") if p.name.endswith((".json", ".json.gz")))
    assert len(kept) >= 4
    looked = 0
    for path in kept:
        raw = path.read_bytes()
        data: Any = json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)
        if isinstance(data, dict) and "inputs" in data:
            replay.refuse_unknown(data, path)
            looked += 1
    assert looked == len(kept)


def test_a_ship_opened_and_never_seated_is_not_said_to_have_had_anything_done_aboard(tmp_path):
    """The journals' reader's eighteenth: she is not there in the replay, and that is all."""
    from freesail.world.crews import ship_opened

    w = hove_to_world()
    _held(w, "second officer", every=30)
    w.world_order(BRIG)
    w.run(40)
    ship_opened(w, "X")
    w.run(40)
    d = json.loads(json.dumps(w.save()))
    at = next(i for i, e in enumerate(d["inputs"]) if e.get("world_order") == BRIG)
    d["inputs"][at] = {"tick": d["inputs"][at]["tick"], "actor": "captain", "order": "say nothing"}
    path = tmp_path / "game.json"
    path.write_text(json.dumps(d))
    _got, report = replay.load_report(path, ship_factory)
    said = " ".join(report.words)
    assert "not there in the replay" in said and "was done aboard her" not in said
