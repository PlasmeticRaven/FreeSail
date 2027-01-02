# ruff: noqa
"""The coxswain of his launch seated under a director's seat, a model's; then she is hoisted in with her captain aboard."""
import os, sys
sys.argv = ["three.py", "none"]; sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", os.path.dirname(os.path.abspath(__file__))]
from three import *  # noqa
g, ship, x = game("his launch"); w = g.world; print(told(w, f"seat: {ONE} as coxswain for 1 hours")[:150]); c = GameClient("http://localhost:8000", "captain", http=g.http); print(c.station(ONE, "api")["words"][-90:]); print(st(w)); h = next(h for _u, h in harnesses_of(w)); g.driver.tick(70); w.submit("come aboard"); g.driver.tick(500)
print("followed", w.own.ship.name, "| the coxswain:", h.agent.state, h.agent.released_reason, "| its door", c.turns().get("released"), "| stations", st(w), "| seats", w.director_seats, "|", [e.text[:120] for e in DD.log_of(w).entries][-1:])
