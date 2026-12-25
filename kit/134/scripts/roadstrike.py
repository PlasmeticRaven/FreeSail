"""The groundings of the fair-wind roads runs, on past the first touch: roadstrike.py PORT (run in a tree)."""
import sys, runpy, io, contextlib
sys.argv=["roads374.py",sys.argv[1],"schooner","0.02","fair"]
import os; S="/scratch/keep/roads374.py"
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(S)
w=g["w"]; road=g["road"]; bd=g["bd"]
w.run(5*3600)
print(os.path.basename(os.getcwd()), sys.argv[1], "end", w.captain.state, bool(w.at_anchor), round(bd(w.position,road)[1]/1852,2), "aground", bool(w.ship.extra.get("aground")))
for e in w.log:
    if e.kind in ("ship.aground","ship.anchored","ship.afloat","ship.floated","evolution.done") and "sail" not in e.text or e.kind.startswith("order.") and (e.data or {}).get("order") in ("come to an anchor","heave to"): print("  ",e.tick,e.kind,e.text[:260])
