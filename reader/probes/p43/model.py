"""V42: how long a model's bare ship_view holds the game (its lock is held till it is drawn), by each picture. `model.py CORES`"""
import os, sys, time
os.sched_setaffinity(0, {int(c) for c in sys.argv[1].split(",")}); sys.path[:0] = ["tests", "."]
from test_picture_gl import _sees, P
from freesail.agents import tools
from freesail.ui.painter import ORBIT, Painter
w = _sees("frigate-36.yaml", [("merchant brig", 40.0, 1300.0), ("frigate", 310.0, 1500.0), ("cutter", 170.0, 700.0)]); w.submit("set plain sail"); w.run(300)
for n, p in (("plain (before)", Painter()), ("orbit (now)", Painter(gl=True, orbit=ORBIT))):
    P.set_painter(w, p); out = []
    for _ in range(5): t = time.perf_counter(); g = tools.call(w, "captain", "ship_view", {}); out.append(round(time.perf_counter() - t, 2))
    print(sys.argv[1], n, "seconds each", out, "|", g["words"][:110], g.get("picture", {}).get("width"), g.get("picture", {}).get("height"), flush=True); p.close()
