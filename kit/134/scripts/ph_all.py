"""prize-home as shipped to midnight, one seed: where the prize and the Amazon end. cwd = tree. ph_all.py TAG SEED [checkpoint 0|1]"""
import sys, os, json, time
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
from pathlib import Path
import ph221x as X
from freesail.world.geo import bearing_and_distance
S="/scratch/"; tag,seed=sys.argv[1],int(sys.argv[2]); t0=time.time()
c=Path(f"{S}ph_{seed}_21600.checkpoint")
if len(sys.argv)>3 and sys.argv[3]=="1" and c.exists():
    from freesail.core import replay as R
    _,w=R.read_checkpoint(c)
else: w=X.make(seed); w.run(21600)
hh=lambda t:None if t is None else f"{10+t//3600:02d}:{t%3600//60:02d}"
port=w.dealings.ports["falmouth"]; r={"tag":tag,"seed":seed}; n=len(w.log); said=[]
def put(k,t): r.setdefault(k,hh(t))
while w.clock.tick<50400:
    w.run(60); t=w.clock.tick; me=w.players if w.players is not None else w.own; h,v=X.prize(w)
    for x in w.log[n:]:
        if "Deux Fr" in x.text and x.kind.split(".")[0] in ("squadron","prize","action"): said.append((hh(x.tick),x.kind,x.text[:120]))
    n=len(w.log)
    def look(k,b):
        if getattr(b,"at_anchor",False): put(k+"_anchored",t)
        ag=bool((b.ship.extra or {}).get("aground"))
        if ag: put(k+"_aground",t)
        r[k+"_ends"]=("aground" if ag else "at anchor" if b.at_anchor else "under way"); r[k+"_off_road_nm"]=round(bearing_and_distance(b.position,port.outer_road.position)[1]/1852,2)
        d=w.chart.depth_at(b.position); r[k+"_depth"]=None if d is None else round(d,1)
    look("amazon",me)
    if h is not None: look("prize",h)
    elif v is None: put("prize_gone",t)
    if h is not None and getattr(h,"ship_lost",False): put("prize_lost",t)
r["said"]=said; r["wall"]=round(time.time()-t0)
with open(f"{S}pha_{tag}.jsonl","a") as f: f.write(json.dumps(r)+"\n")
print(json.dumps(r))
