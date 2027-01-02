# pil51.py TREE FAR STEM WINDFROM KNOTS MIN [HOUR]: the anchoring scene; FAR new|old (578's rows and floor put back in memory)
import sys,os,math; S='SCRATCH'; t,far,stem,wf,kn,mins=sys.argv[1:7]; hr=int(sys.argv[7]) if len(sys.argv)>7 else 14; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.world.ships as SH
if far=="old":
    SH.POLAR_WINDS_KN=(8.0,15.0,25.0); o=SH.Vessel.pace_kn
    def f(self,c,wf_,wk):
        k=o(self,c,wf_,wk); off=abs((c-wf_+180)%360-180)
        return max(1.0,k) if self.pace_override_kn is None and off>=self.polar.closest_deg else k
    SH.Vessel.pace_kn=f
from datetime import datetime
from tests.test_ports import world_at
from freesail.world.geo import bearing_and_distance as bd
w=world_at({"lat_deg":50.095,"lon_deg":-5.005},f"data/ships/{stem}.yaml",340.0,1.0,datetime(1805,6,14,hr,0),float(wf),float(kn),ports=["falmouth"])
w.submit("set plain sail"); w.captain.set_intent("bound for Falmouth"); w.run(420)
L=w.captain.legs; w.captain.leg_i=next(i for i,l in enumerate(L) if "outer road" in l.words); w.captain._shape_leg(why="on the last legs")
n=0; anch=None; brd=None
KW=("pilot","anchor","aground","sweeps","Sail ho","cutter")
for m in range(7,int(mins)):
    w.run(60)
    for e in list(w.log)[n:]:
        if e.kind in("captain.state","order.accepted","helm.order","captain.leg","captain.said","port.pilot_aboard","ship.aground","order.rejected","port.pilot","captain.note","port.pilot_warns") and "lead" not in e.text or "ilot" in e.kind: print(f"   {e.tick//60}m {e.kind}: {e.text[:170]}")
    n=len(w.log)
    if m%15==0:
        v=[x for x in w.vessels.vessels if "ilot" in (x.name+x.id)]
        print("   LEG",w.captain.leg_i,len(w.captain.legs),w.captain.legs[min(w.captain.leg_i,len(w.captain.legs)-1)].words if w.captain.legs else None);print(f"{m}m brig {w.position.lat_deg:.4f},{w.position.lon_deg:.4f} u {w.ship.dyn.u*1.944:.2f} {w.captain.state}",*[f"| {x.id} {bd(x.position,w.position)[1]/1852:.2f}nm off at {x.position.lat_deg:.3f},{x.position.lon_deg:.3f} {x.speed_kn:.2f}kn hd {x.heading_deg:.0f} {x.plan[:1]} {x.detail} sw {getattr(x,'at_sweeps',None)}" for x in v],flush=True)
    if w.at_anchor or any(e.kind=="ship.aground" for e in list(w.log)[-20:]): print("END",m,"at anchor",w.at_anchor); break
print(t,far,stem,wf,kn,"ends",m,"%.4f,%.4f"%(w.position.lat_deg,w.position.lon_deg))
