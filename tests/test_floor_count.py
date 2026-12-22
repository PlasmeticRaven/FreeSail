"""Scene 7, the quiet watch (package 139; truth 7-1046): a night passage in which nothing
notable happens costs a station with the deck no more wakes than it did before the floor.

The count of wakes a watch in four scenes, before and after, is the package's report's
(`tools/wake_count.py`, run on the trunk and on the package's hash); this file keeps the
one scene of it that is a promise: where nothing notable happens, the floor wakes nobody.
"""

from __future__ import annotations

from datetime import datetime

from freesail.agents.agent import officer, passenger
from freesail.core.events import Severity
from tests.test_floor_of_waking import seat, wakes

SIX_HOURS = 6 * 3600


def test_scene_7_truth_7_1046_a_quiet_watch_wakes_the_deck_no_oftener_than_before():
    """The frigate under plain sail up Channel with the wind free, from nine in the evening
    to three in the morning (after the sunset's line and before the sunrise's): nothing
    notable is logged. The officer of the watch, with the deck, standing by for eight
    bells, is woken at eight bells and by nothing else, as on the trunk. A station off
    watch standing by for an event that does not come is woken once, at the eight bells
    that now bound its wait (item 4 (f): one more a watch, where it had none)."""
    from tools.wake_count import _frigate

    w = _frigate({"lat_deg": 49.5, "lon_deg": -5.5}, datetime(1805, 6, 10, 19, 0), 90.0)
    w.submit("set plain sail")
    w.run(2 * 3600)  # her sail set and settled, the sun down: nine in the evening
    deck = seat(w, "eight bells", make=officer)
    w.submit("you have the deck")
    off = seat(w, "a sail sighted", make=passenger)
    w.run(5)
    assert deck.agent.has_deck and deck.agent.standing_by and off.agent.standing_by
    t0 = int(w.clock.tick)
    w.run(SIX_HOURS)
    # nothing notable happened: the scene is what it says it is
    loud = [
        e
        for e in w.log
        if e.tick >= t0 and e.severity is not Severity.ROUTINE and not e.kind.startswith("agent.")
    ]
    assert not loud, [(e.kind, e.text) for e in loud]
    bells = [
        e.tick for e in w.log if e.kind == "clock.bell" and e.data["bells"] == 8 and e.tick >= t0
    ]
    assert len(bells) == 1
    # the deck: the bell it named, and nothing else (the trunk's count: one)
    woke = wakes(deck, t0)
    assert [reason for _, reason in woke] == ["eight bells"]
    assert woke[0][0] - bells[0] <= 1
    # off watch: the bound, once
    woke = wakes(off, t0)
    assert [reason for _, reason in woke] == ["eight bells, and a sail sighted has not come"]


def test_the_convoys_two_orders_wake_a_seat_in_the_midst_of_her_handling():
    """The owner's word of 22 December 2026: a run of sail-handling is gathered into one
    wake. By name, from the convoy's own watch (the commodore's brig, worked by the rules
    captain): the captain's order to signal the ships astern (at 1260 of her clock) and the
    private signal shown to a strange sail (at 2940) each wake a watcher who named neither,
    though the brig is being handled about them; the sails set and the yards braced one by
    one between do not, and every one of those lines is on the log as written."""
    from freesail.agents import floor
    from freesail.agents.agent import watcher
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    from tools.wake_count import ROOT

    sf = load_scenario(str(ROOT / "data/scenarios/convoy-six.yaml"))
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(120)
    h = seat(w, "eight bells", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    w.run(3000 - t0)
    woke = {t: r for t, r in wakes(h, t0)}
    orders = [
        e
        for e in w.log
        if e.kind == "order.accepted" and e.tick >= t0 and floor.handling_role(e) == "order"
    ]
    astern = [e for e in orders if "the ships astern to make more sail" in e.text]
    private = [e for e in orders if "showing the private signal" in e.text]
    assert astern and private, [e.text for e in orders]
    for e in (astern[0], private[0]):
        assert any(r.endswith(e.text) and 0 <= t - e.tick <= 1 for t, r in woke.items()), (
            e.tick,
            e.text,
            sorted(woke.items()),
        )
    # every order woke her; the handling woke her far less often than it was logged
    handled = [e for e in w.log if e.tick >= t0 and floor.handling_role(e) == "handling"]
    by_handling = [r for r in woke.values() if any(r.endswith(e.text) for e in handled)]
    assert len(handled) >= 20 and len(by_handling) <= len(handled) // 3, (
        len(handled),
        by_handling,
    )
    # and no order was slept through: each has a wake at its own tick (named in it, or in
    # the sample of a wake by another notable line of the same second)
    for e in orders:
        assert any(0 <= t - e.tick <= 1 for t in woke), (e.tick, e.text)
