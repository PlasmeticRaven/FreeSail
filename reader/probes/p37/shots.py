"""V37: the pictures from the four places and the orbit, drawn. `shots.py outdir places|same`; `same` draws what 17d7f044 also drew."""
import sys, json, hashlib
from pathlib import Path
sys.path[:0] = ["tests", "."]
from test_picture_gl import _sees, _seat, SHIP, P, MILE
from freesail.ui.painter import ORBIT, Painter
try: from freesail.world import stands
except ImportError: stands = None
out = Path(sys.argv[1]); out.mkdir(exist_ok=True); mode = sys.argv[2]
OTH = [("merchant brig", 40.0, 1300.0), ("frigate", 310.0, 1500.0), ("cutter", 170.0, 700.0)]
ps = {"orbit": Painter(gl=True, wait_s=60.0, orbit=ORBIT)}
if mode == "same": ps |= {"webgl": Painter(gl=True, wait_s=60.0), "plain": Painter(wait_s=60.0)}
for ship in sys.argv[3:]:
    w = _sees(ship + ".yaml", OTH); w.submit("set plain sail"); w.run(500)
    if mode == "places":
        from freesail.world.lookout import masthead
        sts = {"quarterdeck": "quarterdeck", "deck": "deck", "tops": "tops", "masthead": "masthead"}
        for pl in sts:
            st = stands.served(w, stands.Stand("", pl))
            for i, (f, a) in enumerate((("", {}), ("leeward", {}), ("180", {}), ("", {"focused_on": "the brig"}))):
                pic = ps["orbit"].paint_for(w, _seat(w), SHIP, f, "now", "", {"deck": True, "stand": st, **a})
                if isinstance(pic, str): print(ship, pl, f, a, "NONE", pic); continue
                (out / f"{ship}-{pl}-{i}.png").write_bytes(pic.data); print(ship, pl, st, "|", pic.words().split(" It is a book")[0], flush=True)
    else:
        for n, p in ps.items():
            for f in ("leeward", "0", "200"):
                pic = p.paint_for(w, _seat(w), SHIP, f, "now")
                (out / f"{ship}-{n}-{f}.png").write_bytes(pic.data); print(ship, n, f, hashlib.sha256(pic.data).hexdigest()[:10], pic.words()[:260], flush=True)
        for a in ({"deck": True}, {"deck": True, "focused_on": "the brig"}, {"focused_on": "the brig"}):
            pic = ps["orbit"].paint_for(w, _seat(w), SHIP, "", "now", "", a)
            (out / f"{ship}-aim{len(a)}{'focused_on' in a}.png").write_bytes(pic.data); print(ship, a, hashlib.sha256(pic.data).hexdigest()[:10], pic.words()[:330], flush=True)
for p in ps.values(): p.close()
