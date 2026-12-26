"""A ship said to lie at anchor lies there (standard cases 2, 3, 4 and 6 of `docs/dev/
StandardCases.md`, played in `tender` on 26 December 2026: the Raven, "to lie in Brixham road in
her company", had never an anchor down, made leeway to 6 km in two hours, and three good boat trips
became people left behind).

`lies: at anchor` of a scenario's ship, or `at anchor` in the director's `ship:`, says it; it is
never guessed. She stays till she is told to weigh, far off and at full detail alike."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

from freesail.world.geo import bearing_and_distance
from freesail.world.orders import WorldOrderError, new_ship_spec
from freesail.world.scenarios import ScenarioError, load_scenario

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checkpoint_names import scenario_world  # noqa: E402

TENDER = ROOT / "data" / "scenarios" / "tender.yaml"
TWO_HOURS = 7200


def _begun(tmp_path: Path, near: bool) -> tuple[Any, Any]:
    """The scenario begun as the harbour begins it, a minute on, and the Raven: far off, as it is
    shipped, or at full detail."""
    text = TENDER.read_text(encoding="utf-8")
    assert "lies: at anchor" in text and "crewed: {cap: 0}" in text
    if near:
        text = text.replace("crewed: {cap: 0}", "crewed: {cap: 2, range_nm: 4}")
    path = tmp_path / "tender.yaml"
    path.write_text(text, encoding="utf-8")
    w = scenario_world(path, 60)
    raven = w.vessels.find("Raven")
    assert (raven.crew is not None and raven.crew.awake) is near
    return w, raven


def _off(w: Any, v: Any) -> float:
    return bearing_and_distance(w.position, v.position)[1]


def _until(w: Any, there: Any, minutes: int) -> bool:
    for _ in range(minutes):
        if there():
            return True
        w.run(60)
    return bool(there())


@pytest.mark.parametrize("near", [False, True], ids=["far", "at full detail"])
def test_she_lies_in_the_road_and_the_boat_goes_and_comes(tmp_path, near):
    """Two hours in the road, and at the end of them our boat takes an officer to her and fetches
    him home, by the orders a player gives."""
    w, raven = _begun(tmp_path, near)
    began = _off(w, raven)
    w.run(TWO_HOURS)
    assert abs(_off(w, raven) - began) < 100.0, _off(w, raven)
    if near:
        assert raven.crew.at_anchor
    mate = w.people.find("Mr Pearce")
    assert w.submit("send the boat to the Raven with Mr Pearce").kind != "order.rejected"
    assert _until(w, lambda: str(mate.hull) == str(raven.id) and not w.dealings.boat.away, 90)
    assert w.submit("send the boat to the Raven for Mr Pearce").kind != "order.rejected"
    assert _until(w, lambda: str(mate.hull) == str(w.own.id) and not w.dealings.boat.away, 90)
    assert abs(_off(w, raven) - began) < 100.0


@pytest.mark.parametrize("near", [False, True], ids=["far", "at full detail"])
def test_she_weighs_at_our_signal_and_is_in_the_world_still(tmp_path, near):
    w, raven = _begun(tmp_path, near)
    w.run(1800)
    began = _off(w, raven)
    assert w.submit("make the signal to weigh").kind != "order.rejected"
    w.run(3600)
    assert w.vessels.find("Raven") is raven and not raven.done
    assert not (raven.crew.at_anchor if near else raven.plan[0][0] == "anchor")
    assert abs(_off(w, raven) - began) > 200.0


def _said(tmp_path: Path, old: str, new: str) -> str:
    text = TENDER.read_text(encoding="utf-8")
    assert text.count(old) == 1
    path = tmp_path / "said.yaml"
    path.write_text(text.replace(old, new), encoding="utf-8")
    with pytest.raises((ScenarioError, ValueError)) as refused:
        load_scenario(path)
        scenario_world(path, 1)
    return str(refused.value)


def test_what_cannot_be_is_refused_in_words(tmp_path):
    assert "no way a ship is said to lie" in _said(tmp_path, "lies: at anchor", "lies: hove to")
    words = _said(tmp_path, "free_intent: ", "intent: ")
    assert "a ship at anchor is given no intent" in words


def test_the_director_says_it_in_the_ships_own_order(tmp_path):
    w, _raven = _begun(tmp_path, near=False)
    form = 'ship: a cutter "Lark" of Britain at 50 24.7 N 3 29.2 W, bound for Plymouth, at anchor'
    spec = new_ship_spec(w, form)
    assert spec["lies"] == "at anchor" and spec["goal"] == "bound for Plymouth"
    w.world_order(form)
    lark = w.vessels.find("Lark")
    began = lark.position
    w.run(TWO_HOURS)
    assert lark.plan[0][0] == "anchor" and bearing_and_distance(began, lark.position)[1] < 10.0
    for bad, why in (
        (f"{form}, intent: run home to Plymouth", "is given no intent"),
        (form.replace("50 24.7 N 3 29.2 W", "49 40 N 4 30 W"), "fathoms"),
    ):
        with pytest.raises(WorldOrderError, match=why):
            new_ship_spec(w, bad)


def _riding(raven: Any) -> list[str]:
    from freesail.ship.parts import AnchorState, ground_tackle

    return [a.id for a in ground_tackle(raven.crew.ship).anchors if a.state is AnchorState.DOWN]


def _far_off(w: Any, raven: Any, far: bool) -> None:
    """She sleeps as beyond the range of full detail, or is met again within it. By the range's own
    two steps in the test's hand: the sail out of it and back is hours of play."""
    from freesail.world import crews

    crews.set_crewed(w, {"cap": 0 if far else 2, "range_nm": 4})
    w.run(1)
    if raven.crew.awake is far:
        (crews.demote if far else crews.promote)(w, raven)
    assert raven.crew.awake is not far


def test_met_at_anchor_left_and_met_again_under_way_she_has_no_anchor_down(tmp_path):
    """The officer's reader's must: she weighed as she slept, and came to full detail again under
    her sails with the best bower on the ground, dragging it."""
    w, raven = _begun(tmp_path, near=True)
    assert _riding(raven)
    _far_off(w, raven, True)
    began = raven.position
    w.submit("make the signal to weigh")
    w.run(1800)
    assert w.vessels.find("Raven") is raven and not raven.done, "a plan of none is a voyage over"
    assert raven.plan[0][0] != "anchor" and bearing_and_distance(began, raven.position)[1] > 50.0
    _far_off(w, raven, False)
    w.run(300)
    assert not _riding(raven) and not raven.crew.at_anchor
    assert not [e for e in raven.crew.log if "dragging" in e.text or "coming home" in e.text]


def test_met_under_way_left_and_anchored_asleep_she_is_met_at_her_anchor(tmp_path):
    w, raven = _begun(tmp_path, near=True)
    w.submit("make the signal to weigh")
    w.run(3600)  # her anchor catted and fished, and she under way
    assert not _riding(raven)
    _far_off(w, raven, True)
    assert raven.plan[0][0] != "anchor", "she weighed since she was met, and is not at it still"
    w.submit("make the signal to anchor")
    w.run(900)
    lies = raven.position
    w.run(1800)
    assert bearing_and_distance(lies, raven.position)[1] < 1.0
    _far_off(w, raven, False)
    w.run(600)
    assert _riding(raven) and raven.crew.at_anchor
    assert bearing_and_distance(lies, raven.position)[1] < 300.0
