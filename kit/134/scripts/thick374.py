"""The pinned trial in thick weather, its whole log: thick374.py OUT [TRIAL]. Run in a tree, old and new, and diff."""
import sys, os
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "tests")
import test_captain_trials as T
w = T.trial(sys.argv[2] if len(sys.argv) > 2 else "trial-trade-thick")
with open(sys.argv[1], "w") as f:
    for e in w.log: f.write(f"{e.tick} {e.severity} {e.kind} {e.actor or ''} | {e.text} | {e.data}\n")
print(len(w.log), w.log.digest()[:16], T.states(w), [e.tick for e in w.log if e.kind == "ship.anchored"], w.captain.state)
