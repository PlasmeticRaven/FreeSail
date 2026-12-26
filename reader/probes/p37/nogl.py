"""V37: a game that draws the deck (`--picture orbit`), its painter's browser giving no WebGL2, or its
context lost twice: what a model's bare `ship_view` gets. Run from each tree's root."""
import sys
sys.path[:0] = ["tests", "."]
from test_picture_gl import _Losing, _sees, P
from freesail.ui.painter import ORBIT, Painter
from freesail.agents import tools
w = _sees("frigate-36.yaml", [("merchant brig", 40.0, 1300.0)])
p = Painter(canvas=_Losing(), wait_s=60.0, gl=True, orbit=ORBIT); P.set_painter(w, p)
for none, lose in (("", None), ("ever", None), ("", ("draw", 0, 5, 2))):
    for args in ({}, {"facing": "90"}, {"facing": "leeward"}, {"orbit": "no"}, {"orbit": "yes"}, {"from_deck": "yes"}, {"focused_on": "the brig"}, {"glass": "low"}, {"glass": "none"}):
        p.canvas.none, p.canvas.lose = none, lose
        g = tools.call(w, "captain", "ship_view", args)
        print(repr(none), lose, args, "| PICTURE" if isinstance(g, dict) and "picture" in g else "| NONE", "|", (g["words"] if isinstance(g, dict) else g)[:300], flush=True)
p.close()
