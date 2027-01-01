# ruff: noqa
"""Two ships put on the sea together: each one's nation, the list asked for, and who she gets."""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from tests.test_knowledge import world_at
from freesail.api import session
was = session._crew_of_her_nation
def told(world):
    c = was(world); v = getattr(world, "vessel", None); print("    mustering", world.ship.name, "vessel", v and (v.name, v.nation), "->", c.names, "tick", world.clock.tick); return c
session._crew_of_her_nation = told
def go(ships, wait=61):
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}); w.submit("heave to"); w.run(30)
    for name, what, nation, pos, port in ships:
        w.world_order(f'ship: a {what} "{name}" of {nation} at {pos}, bound for {port}', "t"); w.world_order(f'ship "{name}": intent bound for {port}', "t")
    w.run(wait)
    for s in ships:
        v = w.vessels.find(s[0]); print("  ", s[0], "of", s[2], "->", v.nation, [p.name for p in v.crew.people.people][:4] if v.crew else None)
A = ("X", "corvette", "Britain", "49 30.3 N 5 30 W", "Falmouth"); B = ("Nancy", "merchant brig", "France", "49 30 N 5 29.6 W", "Brest"); C = ("Gull", "topsail schooner", "Spain", "49 36 N 5 30 W", "Ferrol")
for sh in ([A, B], [B, A], [B, C], [A, B, C]): print("##", [s[0] for s in sh]); go(sh)
