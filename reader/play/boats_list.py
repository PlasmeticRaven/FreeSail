"""Which ships have which boats, and which is 'the boat'. Reads and prints."""
import os, sys; sys.path.insert(0, os.getcwd())
from pathlib import Path
from types import SimpleNamespace as N
from freesail.api.session import ship_factory
from freesail.world import boats as B
from freesail.ship import loader as L
for p in sorted(Path("data/ships").glob("*.yaml")):
    if p.name.startswith("boat-"): continue
    try: spec = L.load_spec(p)
    except Exception as e: print(p.name, type(e).__name__, e); continue
    bs = list(spec.boats or [])
    if not bs: print(p.stem, "no boats"); continue
    h = N(ship=N(spec=spec)); b = B.boat_named(h, "boat")
    print(f"{p.stem:20} {spec.crew.complement:4} men | the boat: {b.name if b else None} ({getattr(b,'crew',None)}) | " + "; ".join(f"{x.name} {getattr(x,'length',getattr(x,'length_ft',''))} crew {x.crew}{'' if x.file else ' NO FILE'}" for x in bs))
