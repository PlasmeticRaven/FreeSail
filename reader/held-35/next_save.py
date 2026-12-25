# ruff: noqa
"""An older save opened and mended, sailed on, and saved again: that save by its checkpoint and by replay, beside the game never saved. python next_save.py <old save> <dir> [seconds before, seconds after]"""
import sys, shutil
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
f,d=Path(sys.argv[1]),Path(sys.argv[2]); d.mkdir(exist_ok=True); a,b=int(sys.argv[3]),int(sys.argv[4])
said=lambda r:[t[:330] for t in r.words if "nobody commanded" in t or "part" in t]
def st(w):
    out={}
    for h in w.hulls.values():
        p=h.position; out[h.ship.name]=(h.captain.seated,h.captain.commands,round(p.lat_deg,5),round(p.lon_deg,5),h.log.digest()[:8],h.captain.state)
    return out
_,raw=replay.read_checkpoint(f.with_suffix(".checkpoint")); before={h.ship.name:(len(h.log),h.log.digest()) for h in raw.hulls.values()}
w,r=replay.load_report(f,ship_factory); print("OPENED",r.how,said(r)); print("  her logs as saved:",{h.ship.name:(len(h.log),h.log.digest())==before[h.ship.name] for h in w.hulls.values()})
w.run(a) if a else None; p,q=d/"n.json",d/"n-r.json"; replay.save_to_file(w,p); shutil.copy(p,q); s0=st(w); w.run(b); s1=st(w); print("NEVER SAVED",s0,"->",s1)
for g in (p,q):
    v,r=replay.load_report(g,ship_factory); print(r.how.upper(),said(r)); t0=st(v)==s0; v.run(b); print("   the same at the save",t0,"and after",st(v)==s1,"" if st(v)==s1 else st(v))
