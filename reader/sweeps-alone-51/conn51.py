# conn51.py TREE FAR STEM: the same last legs in breezes: when the pilot boards, when he is given the conn, how she ends
import sys,os,subprocess; S='SCRATCH'; t,far,stem=sys.argv[1:4]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.world.ships as SH
if far=="old":
    SH.POLAR_WINDS_KN=(8.0,15.0,25.0); o=SH.Vessel.pace_kn
    def f(self,c,wf_,wk):
        k=o(self,c,wf_,wk); off=abs((c-wf_+180)%360-180)
        return max(1.0,k) if self.pace_override_kn is None and off>=self.polar.closest_deg else k
    SH.Vessel.pace_kn=f
from datetime import datetime
from tests.test_ports import world_at
if os.environ.get("CONN"):
    from freesail.world import captains as C
    o2=C.Captain._passage
    def g(self,p,ev,k):
        if p.pilot_aboard and not p.pilot_conn and self._inner_leg() and not self._business.get("conn_given") and not self._business.get("conn_refused") and self._leg_serves(self.legs[self.leg_i],p) and self.leg_i<len(self.legs): self._shape_leg()
        return o2(self,p,ev,k)
    C.Captain._passage=g; far+="+conn"
KN=[float(x) for x in sys.argv[4].split(',')]; W=[float(x) for x in sys.argv[5].split(',')]
for kn in KN:
  for wf in W:
    w=world_at({"lat_deg":50.095,"lon_deg":-5.005},f"data/ships/{stem}.yaml",340.0,1.0,datetime(1805,6,14,14,0),wf,kn,ports=["falmouth"])
    w.submit("set plain sail"); w.captain.set_intent("bound for Falmouth"); w.run(420)
    L=w.captain.legs; w.captain.leg_i=next(i for i,l in enumerate(L) if "outer road" in l.words); w.captain._shape_leg(why="on the last legs")
    end="sailing"
    for m in range(300):
        w.run(60)
        if w.at_anchor: end="anchor"; break
        if any(e.kind=="ship.aground" for e in list(w.log)[-40:]): end="AGROUND"; break
    f=lambda g: next((e.tick//60 for e in w.log if g(e)),None)
    print(t,far,stem,kn,wf,end,m+7,"%.4f,%.4f"%(w.position.lat_deg,w.position.lon_deg),"carrick leg",f(lambda e:"shaping a course for carrick" in e.text),"pilot",f(lambda e:e.kind=="port.pilot_aboard"),"conn",f(lambda e:"letting the pilot take her in" in e.text),"stop",[e.text[:110] for e in w.log if "coming to an anchor" in e.text][-1:],flush=True)
