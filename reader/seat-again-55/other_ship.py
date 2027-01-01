# ruff: noqa
"""A seat on another ship and a voice's, dropped, kept and held again (the builder said not tried)."""
import sys, tempfile, traceback
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "tests"))
from test_agent_api import WEIGHTS, Game, _granted
from test_seat_hook import granted_world
from freesail.agents import director as D
from freesail.world import seats
from freesail.world.orders import director_seats
with tempfile.TemporaryDirectory() as t:
    g = Game(Path(t), world=granted_world(Path(t))); _granted(g, WEIGHTS, seats=3); g.driver.tick(61)
    o = lambda x: print("  ", g.world.world_order(x, "the director").text[:330])
    def door(station, ship=None):
        r = g.http.post(f"/api/agents/{station}", json={"model_name": WEIGHTS, "door": "mcp"} | ({"ship": ship} if ship else {})); a = r.json(); print("   door", r.status_code, str(a.get("words", a.get("detail")))[-200:]); return a
    o(f"seat: {WEIGHTS} as captain of X for 10 samples"); a = door("captain", "X")
    print("   key", list(director_seats(g.world)))
    for i in range(2):
        r = g.http.post("/api/agents/captain/reply", json={"text": "", "calls": [{"name": "stand_by", "args": {"until": "ten minutes"}}], "key": a["key"], "ship": "X"}); print("   reply", r.status_code); g.driver.tick(600)
    r = g.http.post("/api/agents/captain/release", json={"reason": "the door closed", "key": a["key"], "ship": "X"}); print("   release", r.status_code, r.text[:80]); g.driver.tick(120)
    print("   held", list(director_seats(g.world)), "book", {k: (v["used"]) for k, v in seats.ended_seats(g.world).items()})
    print("   line:", D.budget_words(g.world)[-200:])
    o("seat again: X"); print("   held", list(director_seats(g.world)), "book", list(seats.ended_seats(g.world)))
    door("captain", "X"); print("   ", D.budget_words(g.world)[-130:])
