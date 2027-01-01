"""Package 153, group E: a bearing of a ship's light by night is no bearing of a mark (carried
fault 509, met in the owner's Rochefort game of December 2026)."""

from __future__ import annotations

from datetime import datetime

from freesail.world.signals import vessel_locker
from tests.test_knowledge import world_at


def test_truth_7_1170_a_ships_light_moves_no_account_and_a_lighthouse_does():
    """Truth 7-1170: by night, with a ship's lantern to the southward and the Lizard lights to the
    northward, a bearing of the ship's light is said and moves nothing, and is no mark for a fix;
    one of the lighthouse is a line as it was."""
    w = world_at({"lat_deg": 49.86, "lon_deg": -5.2}, start=datetime(1805, 6, 10, 23, 30))
    e = w.world_order(
        'ship: a frigate "Goliath" of Britain at 49 49 N 5 12 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    ship = w.vessels.find("Goliath")
    vessel_locker(ship).lights = "stern lantern"
    w.run(60)
    ids = {s.feature.id: s.seen_as for s in w.lookout.sightings}
    assert ids.get(f"light:{ship.id}") == "light" and ids.get("lizard-lights") == "light", ids
    before = w.navigation.reckoning.position
    e = w.submit("take a bearing of the light")
    assert e.kind != "order.rejected" and "none of the chart's, and the account stands" in e.text
    after = w.navigation.reckoning.position
    assert (before.lat_deg, before.lon_deg) == (after.lat_deg, after.lon_deg)
    assert "no mark for a fix" in w.submit("take a fix by the light and the Lizard lights").text
    assert all("light:" not in s.feature.id for s in w.navigation._fix_marks())
    e = w.submit("take a bearing of the Lizard lights")
    assert "the account moved" in e.text and e.data["moved_nm"] > 0.0
