"""V62: trunk saves opened here: what is given and said, what else differs; the boats used, saved again, opened again by both roads. given.py DIR"""
import os, sys, shutil, tempfile, json
from pathlib import Path
from freesail.core import replay, gained
from freesail.api.session import ship_factory
D=Path(sys.argv[1]); T=Path(tempfile.mkdtemp())
def boats(w): s=(w.players if hasattr(w,"players") else w.own).ship.spec.boats; return [(b.id,(b.file or "-").split("/")[-1][5:-5]) for b in s]
def other(w):
    p=(w.players if hasattr(w,"players") else w.own); s=p.ship; d=s.spec.model_dump() if hasattr(s.spec,"model_dump") else {k:str(v) for k,v in vars(s.spec).items() if k!="boats"}; d.pop("boats",None); return json.dumps(d,default=str)
def quiet(*a): return []
real=gained._boats_hulls_given
for f in sorted(D.glob("*.json")):
    n=f.stem
    gained._boats_hulls_given=quiet; w0,_=replay.load_report(f,ship_factory); gained._boats_hulls_given=real
    w,r=replay.load_report(f,ship_factory); p=w.players
    print("##",n,r.how,"| boats",boats(w0),"->",boats(w)); print("   said",r.words[1:]); print("   the rest of her file the same",other(w)==other(w0),"log",w.log.digest()==w0.log.digest())
    a=[x.wetted_area for x in p.ship.extra.get("boat_in_tow") or ()]; w.run(600); w0.run(600); b=[round(x.wetted_area,1) for x in p.ship.extra.get("boat_in_tow") or ()]; q,q0=p.position,w0.players.position
    print("   ten minutes on: log",w.log.digest()==w0.log.digest(),"place",(q.lat_deg,q.lon_deg)==(q0.lat_deg,q0.lon_deg),"astern",[round(x,1) for x in a],"->",b)
    g=T/n; g.mkdir(); replay.save_to_file(w,g/"s.json"); w2,r2=replay.load_report(g/"s.json",ship_factory); print("   saved here and opened: says",r2.words,"log",w2.log.digest()==w.log.digest())
    j=g/"j"; j.mkdir(); shutil.copy(g/"s.json",j)
    try: w3,r3=replay.load_report(j/"s.json",ship_factory); print("   by its journal:",r3.how,w3.log.digest()==w.log.digest(),[x[:170] for x in r3.words])
    except Exception as e: print("   by its journal:",type(e).__name__,str(e)[:260])
