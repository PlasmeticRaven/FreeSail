"""Carried fault 261: the director's seat through the second command-line door (package 148).

The owner, 26 December 2026, word for word: "A director should be able to seat freely by the
seating budget and model allocation, the consent can be completed by the director starting or
the player." Read with the owner's two answers of the same morning: the seating budget is the
grant's seats at once and in the voyage with each seat's own budget; the allocation is the
grant's models; a model with no consent on record may be asked for at this door alone, its
session opening with the consent conversation; a no on record stays a refusal.

1. **The order and what a save holds** (this section): `seat: ... via claude` is held under the
   same grant, with its door and its number; an input of a kind of its own goes into the save,
   so that a build from before refuses the save in words; a replay holds the seat as the play
   had it and starts nothing.

No program of any maker is started by any test here.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from freesail.agents import consent
from freesail.agents import director as D
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from freesail.world import seats
from tests.test_director import SEATED, directed, granted

UNASKED = "made-up-model-never-asked-4"
DECLINED = "made-up-model-that-said-no-5"
ORDER = "seat: {} as lookout for 20 samples{}"


def _world(tmp_path: Path, **grant: Any) -> World:
    """The directed frigate with a grant naming three models: one with a yes on record, one never
    asked, one whose record is a no."""
    w = granted(directed(), tmp_path, **grant)
    w.scenario.director["models"] = [SEATED, UNASKED, DECLINED]
    consent.Record(DECLINED, "a test runtime", "2026-10-23", consent.NO, answer="No.").write(
        Path(w.consent_records_dir)
    )
    return w


def _seat(w: World, model: str, via: str = "") -> Any:
    return w.world_order(ORDER.format(model, f" via {via}" if via else ""), "the director")


def test_a_seat_via_this_door_is_held_under_the_same_grant_with_its_door_and_number(tmp_path):
    w = _world(tmp_path, seats=1, seats_in_voyage=2)
    e = _seat(w, SEATED, "claude")
    assert e.data.get("result") == "done", e.text
    (held,) = w.director_seats.values()
    assert (held["model"], held["budget"], held["unit"]) == (SEATED, 20, "samples")
    assert (held["door"], held["number"]) == ("claude", 1)
    assert "second command-line agent" in e.text and "not yours to speak in" in e.text
    # the grant's seats at once, then its seats in the voyage, stop the next ones in words
    e = w.world_order(f"seat: {SEATED} as master for 5 samples via claude", "the director")
    assert e.data.get("result") == "refused" and "seats at once are spent (1)" in e.text
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    assert _seat(w, SEATED, "claude").data.get("result") == "done"
    assert next(iter(w.director_seats.values()))["number"] == 2
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    e = _seat(w, SEATED, "claude")
    assert e.data.get("result") == "refused" and "seats in this voyage are spent (2)" in e.text


def test_a_model_the_grant_does_not_name_is_refused_at_this_door_as_at_any(tmp_path):
    w = _world(tmp_path)
    e = _seat(w, "made-up-model-nobody-granted-6", "claude")
    assert e.data.get("result") == "refused" and "The owner's grant does not name" in e.text
    assert not w.director_seats
    w.scenario.director = {}
    e = _seat(w, SEATED, "claude")
    assert e.data.get("result") == "refused" and "granted the director no seats" in e.text


@pytest.mark.parametrize("via", ["", "codex", "claude"])
def test_no_record_is_opened_at_this_door_alone_and_a_no_on_record_at_none(tmp_path, via):
    """Only the absence of a record is opened, and only here: the other doors refuse a model never
    asked as they did, and a no on record is a refusal at every door."""
    w = _world(tmp_path)
    e = _seat(w, UNASKED, via)
    if via == "claude":
        assert e.data.get("result") == "done", e.text
        assert "opens with the consent conversation" in e.text
        assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    else:
        assert e.data.get("result") == "refused" and "No consent is on record" in e.text
    e = _seat(w, DECLINED, via)
    assert e.data.get("result") == "refused", e.text
    assert "the director seats no model whose yes does not stand" in e.text
    assert not w.director_seats


def _door_inputs(inputs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [e["seat_door"] for e in inputs if "seat_door" in e]


def test_the_save_holds_the_door_and_the_number_and_a_replay_holds_the_seat_the_same(tmp_path):
    w = _world(tmp_path)
    assert _seat(w, SEATED).data.get("result") == "done"
    assert _door_inputs(w.inputs) == []  # a seat by the game's own door writes no such input
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    assert _seat(w, UNASKED, "claude").data.get("result") == "done"
    (key,) = w.director_seats
    assert _door_inputs(w.inputs) == [{"seat": key, "door": "claude", "number": 2}]
    w.run(120)
    data = json.loads(json.dumps(w.save()))
    # nothing of a session, a program or an account: the entry is those three fields
    (entry,) = [e for e in data["inputs"] if "seat_door" in e]
    assert set(entry) == {"tick", "seat_door"}
    copy = replay.replay(data, ship_factory)
    assert copy.director_seats == w.director_seats
    assert _door_inputs(copy.inputs) == _door_inputs(w.inputs)
    assert len(copy.inputs) == len(w.inputs)
    assert copy.save()["inputs"] == w.save()["inputs"]
    assert [(e.kind, e.text) for e in copy.log.all()] == [(e.kind, e.text) for e in w.log.all()]
    told = [[e.text for e in D.log_of(x).entries if e.kind == "director.seat"] for x in (copy, w)]
    assert told[0] == told[1] and len(told[1]) == 3, told


def test_a_build_from_before_this_doors_seats_refuses_such_a_save_in_words(tmp_path, monkeypatch):
    """The build before knew no `seat_door`: its list of the kinds it gives again is this one's
    less that kind, and by its own rule the save is refused in words, where the order replayed
    would have been refused for its form and the game loaded another."""
    w = _world(tmp_path)
    assert _seat(w, SEATED, "claude").data.get("result") == "done"
    data = json.loads(json.dumps(w.save()))
    replay.refuse_unknown(data)  # this build knows it
    monkeypatch.setattr(replay, "INPUT_KINDS", replay.INPUT_KINDS - {"seat_door"})
    with pytest.raises(replay.ReplayRefused) as refused:
        replay.refuse_unknown(data)
    said = " ".join(refused.value.report.words)
    assert "there are things in it that this one" in said and "It cannot be opened here" in said
    # and a save with no such seat in it is opened by that build as before
    plain = _world(tmp_path)
    assert _seat(plain, SEATED, "codex").data.get("result") == "done"
    replay.refuse_unknown(json.loads(json.dumps(plain.save())))


def test_the_form_takes_either_door_and_no_third(tmp_path):
    for words, door in (("", None), (" via codex", "codex"), (" via Claude", "Claude")):
        m = seats._SEAT.match(ORDER.format(SEATED, words) + ", within an hour")
        assert m is not None and m.group("door") == door and m.group("within") == "an hour"
    w = _world(tmp_path)
    e = _seat(w, SEATED, "telegraph")
    assert e.data.get("result") == "refused" and not w.director_seats
