"""Fault 221, the coming to the road: the prize's whole log and her speed each minute from the saved game. ph_come.py SEED TAG HOURS"""
import sys, os, math
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
from pathlib import Path
from freesail.core import replay as R
from freesail import units
import ph221x as X
from freesail.world.geo import bearing_and_distance
import freesail.world.captains as C
seed=int(sys.argv[1]); tag=sys.argv[2]; hours=float(sys.argv[3]); S="/scratch/"
_,w=R.read_checkpoint(Path(f"{S}ph_{seed}_21600.checkpoint")); f=open(f"{S}pha_{tag}_{seed}.txt","w"); h,v=X.prize(w); h=w.players if w.players is not None else w.own; m=len(h.log)
port=w.dealings.ports["falmouth"]; gone=False
hhmm=lambda t:f"{10+t//3600:02d}:{t%3600//60:02d}:{t%60:02d}"
while w.clock.tick<hours*3600:
    w.run(60); t=w.clock.tick; h=w.players if w.players is not None else w.own
    if h is None: print(hhmm(t),"no hull",file=f); break
    for x in h.log[m:]: print("   ",hhmm(x.tick),x.kind,"|",x.text[:230],file=f)
    m=len(h.log); st=h.ship; ag=bool((st.extra or {}).get("aground")); cap=h.captain
    dyn=getattr(st,"dyn",None); sp=round(units.ms_to_knots(float(getattr(dyn,"speed",getattr(st,"speed",0.0)))),1)
    sails=",".join(k for k,x in getattr(getattr(st,"sails",None),"items",lambda:[])() if getattr(x,"is_set",False)) if hasattr(st,"sails") else ""
    acc=h.navigation.account_now()
    print(hhmm(t),"##",cap.state if cap else None,"road by account nm",round(bearing_and_distance(acc,port.outer_road.position)[1]/1852,2),"true",round(bearing_and_distance(h.position,port.outer_road.position)[1]/1852,2),"depth",round(w.chart.depth_at(h.position) or 0,1),"speed",sp,sails[:90],"anchored" if h.at_anchor else "","AGROUND" if ag else "",file=f,flush=True)
    if ag or h.at_anchor:
        gone=gone or t
        if t-gone>6000: break
print("END",hhmm(w.clock.tick),file=f)
