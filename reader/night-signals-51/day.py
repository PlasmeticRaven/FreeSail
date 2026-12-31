# ruff: noqa
"""Shipped scenarios run <seconds>: every hull's log digest. python day.py <seconds> <name>... (cwd a tree)"""
import sys
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
for n in sys.argv[2:]:
    w=scenario_world(R/f"data/scenarios/{n}.yaml",int(sys.argv[1])); print(n,w.clock.stamp(),str(w.daylight),{str(k):(h.log.digest()[:10],len(h.log)) for k,h in w.hulls.items()},flush=True)
