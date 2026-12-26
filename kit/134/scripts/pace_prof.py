"""Truth 51's own thousand ticks profiled, calls and time by function: pace_prof.py OUT.json (cwd = the tree)."""
import cProfile, json, os, pstats, sys
sys.path.insert(0, ".")
import tests.test_known_truths as K
w, _, _ = K.the_gate_day(until=1000, saves=())
p = cProfile.Profile(); p.enable(); w.run(1000); p.disable()
r = {}
for (f, l, n), (cc, nc, tt, ct, _) in pstats.Stats(p).stats.items():
    k = f"{os.path.relpath(f) if f.startswith('/') else f}:{n}"
    a = r.setdefault(k, [0, 0.0, 0.0]); a[0] += nc; a[1] += tt; a[2] += ct
json.dump(r, open(sys.argv[1], "w"))
