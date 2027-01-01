"""Package 153, group D: the water in a ship (carried faults 529 and 535, met in the owner's two
long games of December 2026)."""

from __future__ import annotations

import pytest

from freesail.world.water import SETTLED_NO_MORE_SHARE, SETTLING_SHARE
from tests.test_captain import INTENT, scenario_world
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


@pytest.mark.parametrize("leak", ["the ground", "a seam", "none"])
def test_truth_7_1169_a_captain_by_the_rules_orders_the_leak_stopped(leak, tmp_path):
    """Truth 7-1169: a merchant brig off a rock at 4 knots, or with a seam started, has her
    carpenter set to it by her captain; one that makes no water has not."""
    from pathlib import Path

    text = Path(INTENT).read_text(encoding="utf-8")
    text = text.replace("topsail-schooner.yaml", "merchant-brig.yaml")
    text = text.replace("lat_deg: 50.1631, lon_deg: -5.0345", "lat_deg: 49.6, lon_deg: -5.0")
    path = tmp_path / "brig.yaml"
    path.write_text(text, encoding="utf-8")
    w = scenario_world(str(path))
    w.run(60)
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
