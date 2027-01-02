"""Package 153, group D: the water in a ship (carried faults 529 and 535, met in the owner's two
long games of December 2026)."""

from __future__ import annotations

import pytest

from freesail.evolutions.repair_scripts import caulking_in_hand
from freesail.world.water import SETTLED_NO_MORE_SHARE, SETTLING_SHARE
from tests.test_captain import INTENT, scenario_world
from tests.test_damage_control import _hole, _world
from tests.test_knowledge import world_at


def _kinds(w, kind: str) -> list[str]:
    return [e.text for e in w.log if e.kind == kind]


def test_truth_7_1168_a_ship_that_settles_no_more_is_said_to_and_may_settle_again():
    """Truth 7-1168: the word that she is settling is taken back once, when the water has fallen
    well below the mark, and is ready to be said again."""
    w = world_at()
    w.run(5)
    st, founder = w.water.state, w.water.founder_t()

    def with_water(share: float) -> tuple[int, int]:
        st.tons = share * founder
        w.run(1)
        return len(_kinds(w, "ship.settling")), len(_kinds(w, "ship.settling_no_more"))

    assert with_water(SETTLING_SHARE + 0.02) == (1, 0)
    assert with_water(SETTLING_SHARE - 0.02) == (1, 0)  # on the edge of it, nothing is said
    assert with_water(SETTLED_NO_MORE_SHARE - 0.02) == (1, 1)
    assert "She is no longer settling" in _kinds(w, "ship.settling_no_more")[0]
    assert with_water(0.1) == (1, 1)
    assert with_water(SETTLING_SHARE + 0.02) == (2, 1)
    assert w.water.pump_out() > 0 and len(_kinds(w, "ship.settling_no_more")) == 2


def _at_sea_under_her_captain(tmp_path, ship: str = "merchant-brig"):
    from pathlib import Path

    text = Path(INTENT).read_text(encoding="utf-8")
    text = text.replace("topsail-schooner.yaml", f"{ship}.yaml")
    text = text.replace("lat_deg: 50.1631, lon_deg: -5.0345", "lat_deg: 49.6, lon_deg: -5.0")
    path = tmp_path / "hers.yaml"
    path.write_text(text, encoding="utf-8")
    w = scenario_world(str(path))
    w.run(60)
    return w


@pytest.mark.parametrize("leak", ["the ground", "a seam", "none"])
def test_truth_7_1169_a_captain_by_the_rules_orders_the_leak_stopped(leak, tmp_path):
    """Truth 7-1169: a merchant brig off a rock at 4 knots, or with a seam started, has her
    carpenter set to it by her captain; one that makes no water has not."""
    w = _at_sea_under_her_captain(tmp_path)
    if leak == "the ground":
        w.ship.extra["leak_m_per_h"], w.water.state.ground_rock = 0.6, True
    elif leak == "a seam":
        w.water.start_seam(2.0, "a seam started in the bow")
    w.run(700)
    given = [e.text for e in w.log if "stopping the leak" in e.text]
    if leak == "none":
        assert not given
        return
    assert len(given) == 1 and "By the captain" in given[0], given
    assert any("Stop the leak!" in t for t in _kinds(w, "evolution.started"))


def test_a_soft_touch_after_a_strike_on_rock_cures_nothing_of_the_leak():
    """Carried fault 556: the leak was set afresh at each grounding."""
    from types import SimpleNamespace

    w = world_at()
    w.run(5)
    touched = SimpleNamespace(
        words="She has struck.", bottom="", where="a rock", depth_m=2.0, to_dict=dict
    )

    def strikes(rock: bool, knots: float) -> float:
        w.ship.dyn.u, w.ship.dyn.v = knots / 1.943844, 0.0
        w.ship.dyn.speed = w.ship.dyn.u
        w.ground.grounded = None
        w.ground._strike(touched, rock)
        w.water.leaks()
        return w.ship.extra["leak_m_per_h"]

    stove = strikes(True, 4.0)
    assert stove == pytest.approx(0.6, rel=0.02) and w.water.state.ground_rock
    assert strikes(False, 1.0) == stove and w.water.state.ground_rock
    assert strikes(True, 6.0) > stove


def _plugged_in(w, hole: dict, within_s: int) -> int | None:
    begun = w.clock.tick
    while w.clock.tick < begun + within_s and hole.get("plugged") is None:
        w.run(60)
    return None if hole.get("plugged") is None else hole["plugged"] - begun


@pytest.mark.parametrize("seam", [True, False])
def test_a_shot_hole_takes_the_carpenter_off_the_caulking_of_a_seam(seam, tmp_path):
    """A seam of two tons an hour kept him at it three hours, and a hole under water that came
    meanwhile was not plugged: she foundered where she had been saved (the play reader). She is
    plugged as soon as if there had been no seam, and the seam is stopped after."""
    w = _at_sea_under_her_captain(tmp_path, "topsail-schooner")
    if seam:
        w.water.start_seam(2.0, "a seam started in the bow")
    w.run(900)
    assert bool(caulking_in_hand(w.ship)) is seam
    took = _plugged_in(w, _hole(w, -0.5), 3600)
    assert took is not None and took <= 2100, took  # his next round of repairs, and the plugging
    if seam:
        left = [e.text for e in w.log if "leaves the caulking" in e.text]
        assert left == ["The carpenter leaves the caulking for the shot holes."]
        w.run(1200)
        assert caulking_in_hand(w.ship)


@pytest.mark.parametrize(
    ("z_m", "plugs", "at_once"), [(-0.3, 8, True), (1.5, 8, False), (-0.3, 0, False)]
)
def test_the_order_to_plug_a_hole_that_lets_in_water_does_not_wait_for_the_caulking(
    z_m, plugs, at_once
):
    """But one high and dry waits for it, and so does one he has no plug for."""
    from freesail.evolutions.repair_scripts import shot_plugs

    w = _world(sail=False)
    w.water.start_seam(2.0, "a seam started in the bow")
    w.submit("stop the leak")
    w.run(300)
    assert caulking_in_hand(w.ship)
    hole = _hole(w, z_m)
    shot_plugs(w.ship).count = plugs
    w.submit("plug the shot holes")
    w.run(60)
    assert bool(caulking_in_hand(w.ship)) is not at_once
    assert (_plugged_in(w, hole, 2400) is not None) is at_once


@pytest.mark.parametrize("gains", [True, False])
def test_in_action_the_guns_hands_are_not_sent_to_a_seam_the_pumps_can_hold(gains, tmp_path):
    w = _at_sea_under_her_captain(tmp_path)
    w.run(600)
    w.water.start_seam(2.0, "a seam started in the bow")
    given = []
    w.captain.give = lambda text, why="": given.append(text)
    w.captain.state = "engaging"
    w.captain._stop_the_leak(w.water, w.clock.tick, gains)
    assert given == (["stop the leak"] if gains else [])
    w.captain.state = "on passage"
    w.captain._stop_the_leak(w.water, w.clock.tick, False)
    assert given == ["stop the leak"]


def test_the_caulking_is_not_said_to_be_the_plugging_of_shot_holes():
    """A ship with a seam started and no hole was said to be plugging shot holes, in her log and by
    an enemy's glass."""
    w = _world(sail=False)
    w.water.start_seam(2.0, "a seam started in the bow")
    w.submit("stop the leak")
    w.run(300)
    (work,) = caulking_in_hand(w.ship)
    runner = w.ship.extra["evolutions"]
    assert runner._doing(work) == "stopping the leak"
    assert "stopping the leak" in w.submit("belay stopping the leak").text
    _hole(w, -0.3)
    w.submit("plug the shot holes")
    w.run(60)
    assert [runner._doing(i) for i in runner.instances] == ["plugging the shot holes"]


@pytest.mark.parametrize(
    ("z_m", "verb", "caulks"),
    [
        (1.5, "stop the leak", True),
        (-0.3, "stop the leak", False),
        (1.5, "plug the shot holes", False),
    ],
)
def test_a_hole_that_lets_in_no_water_waits_for_a_leak_that_does(z_m, verb, caulks):
    w = _world(sail=False)
    w.water.start_seam(20.0, "a seam started in the bow")
    _hole(w, z_m)
    w.submit(verb)
    w.run(60)
    assert bool(caulking_in_hand(w.ship)) is caulks
