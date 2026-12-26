"""V40: every ship file: her lookout's height by each road that gives it: the lookout's own, the far ship's, the view's stand; and her rig's."""
import sys; sys.path[:0] = ["tests", "."]
from pathlib import Path
from freesail.ship.loader import load_ship
from freesail.world import lookout as L, ships as V, stands
from types import SimpleNamespace
for p in sorted(Path("data/ships").glob("*.yaml")):
    s = load_ship(p); st = stands.served(SimpleNamespace(ship=s), stands.Stand("", "masthead"))
    a, b, c, r = L.height_of_eye(s), V.eye_height_m(str(p)), st.get("eye_m"), V.rig_height_m(str(p))
    f = V.Vessel("v", "V", "a", str(p), "britain", None).eye_m
    print(p.stem, round(a, 2), "all the same" if a == b == f and abs(c - a) < 1e-3 else f"DIFFER {a, b, f, c}", "| seen by her rig at", round(r, 2), "| moved" if abs(a - r) > 0.005 else "")
