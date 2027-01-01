# ruff: noqa
"""`seat again:` of a seat in the book, and the clock then runs on before the new session has come."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "tests"))
from test_agent_api import WEIGHTS, _door
from test_seat_again import KEY, OFFICER, _seated, _stand_by, _the_door_drops
from freesail.agents import director as D
from freesail.world import seats
from freesail.world.orders import director_seats
for wait in (0, 30, 60, 120, 600):
    with tempfile.TemporaryDirectory() as t:
        g, a = _seated(Path(t), "10 samples"); _stand_by(g, a["key"], 3); _the_door_drops(g, a["key"])
        e = g.world.world_order(OFFICER, "the director")
        if wait: g.driver.tick(wait)
        print(f"== {e.data['result']}; the clock runs {wait} s: held {KEY in director_seats(g.world)}, in the book {KEY in seats.ended_seats(g.world)}")
        print("   log:", [x.text[:140] for x in D.log_of(g.world).entries][-2:])
        d = _door(g, "officer", WEIGHTS); print("   the door that comes:", d["words"][-110:])
