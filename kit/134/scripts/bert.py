"""Depth along lines into the road of Bertheaume: bert.py (run in a tree)."""
import os, sys; sys.path.insert(0, os.getcwd())
from freesail.world.scenarios import load_scenario, make_scenario_world
w = make_scenario_world(load_scenario("data/scenarios/captive.yaml"))
def dep(a, o):
    try: d = w.chart.depth_at(a, o)
    except TypeError:
        from freesail.world.geo import Position; d = w.chart.depth_at(Position(a, o))
    return d if isinstance(d, (int, float)) else getattr(d, "depth_m", d)
M = {"m2": (48.275, -4.8), "m3": (48.305, -4.725), "m4": (48.33, -4.69), "road": (48.34181, -4.6934), "left m3 at": (48.3150, -4.7297)}
import math
def line(a, b, n=24):
    A, B = M[a], M[b]; nm = math.hypot((B[0]-A[0])*60, (B[1]-A[1])*60*math.cos(math.radians(48.3)))
    ds = [dep(A[0]+(B[0]-A[0])*i/n, A[1]+(B[1]-A[1])*i/n) for i in range(n+1)]
    print(f"{a} -> {b}: {nm:.2f} nm; least {min(ds):.1f} m;", " ".join(f"{d:.0f}" for d in ds))
line("m2", "m3"); line("m3", "m4"); line("m4", "road"); line("m3", "road"); line("left m3 at", "m4"); line("left m3 at", "road")
