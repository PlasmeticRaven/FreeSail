# ruff: noqa
"""Where a save made by old_save.py parts when it is replayed: the log's first lines that differ, the seats'."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"tests"))
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.orders import director_seats
from freesail.agents import director as D
d=Path(sys.argv[1]); w,r=replay.load_report(next((d/"saves").glob("*.json")),ship_factory); data=json.loads((d/"plain.json").read_text()); A=[(e.tick,e.kind,e.text) for e in w.log]
for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
    c=replay.replay(data,ship_factory,road=road); B=[(e.tick,e.kind,e.text) for e in c.log]; print("##",road,len(A),len(B)); n=0
    for i,(x,y) in enumerate(zip(A,B)):
        if x!=y: print("  play  ",x[0],x[1],x[2][:400]); print("  replay",y[0],y[1],y[2][:400]); n+=1
        if n>3: break
    P,Q=director_seats(w),director_seats(c)
    for k in {*P,*Q}:
        if P.get(k)!=Q.get(k): print("   seat",k,{f:(P.get(k,{}).get(f),Q.get(k,{}).get(f)) for f in {*P.get(k,{}),*Q.get(k,{})} if P.get(k,{}).get(f)!=Q.get(k,{}).get(f)})
