"""Reads and prints: which test brings in or loses a boat by a hull that is not the game's first."""
import os
from freesail.world import boats as B
OUT = os.environ.get("BOATPROBE", "/dev/null")
def wrap(name, whose):
    f = getattr(B, name)
    def g(world, hull, *a, **k):
        try:
            root = B._root(world); ship = whose(root, hull)
            line = "%s\t%s\t%s\ttick %s\t%s\n" % (name, "FIRST" if ship is getattr(root, "first_hull", None) else "CONSORT", getattr(getattr(ship, "ship", None), "name", "?"), root.clock.tick, os.environ.get("PYTEST_CURRENT_TEST"))
        except Exception as e: line = "%s\t?\t%r\t%s\n" % (name, e, os.environ.get("PYTEST_CURRENT_TEST"))
        with open(OUT, "a") as o: o.write(line)
        return f(world, hull, *a, **k)
    setattr(B, name, g)
wrap("hoist_in", lambda w, h: B.ship_of(w, h)); wrap("lose_boat", lambda w, h: h)
