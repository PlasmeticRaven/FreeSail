"""Whose ship is lost is somebody still (package 151, step 1; the brief's point 1; carried fault
216; the standard's first point: "Nobody is ever in no ship and no boat").

The owner, 26 December 2026, on a station whose ship is lost: "we build leaving the sinking ship
by boat and the station staying with the person with it, the station only ending if the person
dies." The boats are step 5's; the rule is here from step 1: a station stays with its person
wherever he is, and ends, the model told why, only when he dies.

What the game did (tried on the trunk at 0335b5bf): a ship gone from the world discharged her
whole company wherever each man was. A captain aboard another ship when his own went down was in
no list after: `where am i` answered "no people are kept: the ship is not in a world", `come
aboard` "Nobody is named at the ... station", and nothing told him or anyone his ship was gone.
And a station whose person went down with his ship stayed seated, in silence.

The founder is made by the test's hand on her keeper (`WaterState`): no order sinks a ship, and a
leak that beats the pumps takes hours of the game. Everything after it is the game's own.
"""

from __future__ import annotations

import json

from freesail.agents.agent import captain, officer
from freesail.world.water import WaterState
from tests import test_boat_command as T
from tests.test_prisoners_station import words_told


def _founders(w, hull) -> None:
    with w.as_hull(hull):
        hull.water._founder(WaterState(), w.clock.tick)
    w.run(70)  # the minute's switch gives up her World


def test_truth_7_1139_a_captain_aboard_another_ship_when_his_own_goes_down_is_somebody_still():
    """The Nancy's captain, a model's, aboard the frigate in his own boat; the Nancy founders. He
    stays where he is, in the registry and in his station; he is told that his ship is gone, and
    so is the frigate's log; `where am i` and `come aboard` say so in words; his `say` is heard."""
    w = T._made()
    v = w.vessels.find("Nancy")
    hull = v.crew
    s = T.Bid(w, hull, captain)
    man = hull.people.captain
    s.order("send the boat to the frigate with the captain")
    T.until(w, lambda: man.hull == w.players.id, "he never came aboard the frigate")
    _founders(w, hull)
    assert hull.id not in w.hulls and v.done
    assert any(p is man for p in w.registry.persons()), "he is in no list"
    assert man.hull == w.players.id and not man.dead
    assert not s.h.agent.released and s.h.world is w.players
    told = words_told(s)
    assert "Your own ship, the Nancy, has gone down. You were not in her" in told
    assert "you are aboard the Amazon, and your station is yours still" in told
    here = s.order("where am i")
    assert "aboard the Amazon" in here and "of the Nancy, which has gone down" in here
    assert "ship-1" not in here and "not in a world" not in here
    home = s.order("come aboard")
    assert "your own ship, the Nancy, has gone down" in home and "no ship of yours" in home
    assert "Heard by" in s.order("say good day")
    lost = [e.text for e in w.players.log if e.kind == "person.ship_lost"]
    assert lost == [
        f"The Nancy has gone down: {man.name}, of her, is aboard us still, with no ship of his "
        "own to go back to."
    ]
    data = json.loads(json.dumps(w.save()))  # and the game saves with him in it
    assert data["end_tick"] == w.clock.tick


def test_truth_7_1139_a_station_ends_when_its_person_goes_down_with_his_ship_and_only_then():
    """Her captain's station and her officer's, models', both in her when she founders: each
    person is lost with her, and each station ends, told why. (Until step 5 gives the boats, a
    ship that goes down takes whoever is in her.) It stayed seated, in silence."""
    w = T._made()
    hull = w.vessels.find("Nancy").crew
    cap, off = T.Bid(w, hull, captain), T.Bid(w, hull, officer)
    w.run(12)
    cman, oman = hull.people.captain, hull.stations.holder("officer of the watch")
    _founders(w, hull)
    for b, man in ((cap, cman), (off, oman)):
        assert man.dead and man.hull is None and man.where == "lost"
        assert b.h.agent.released, "seated still, in a ship that is gone"
        why = str(b.h.agent.released_reason)
        assert f"the Nancy has gone down with {man.name} in her, and he is lost with her" in why
        assert "a station ends when its person dies, and only then" in why
