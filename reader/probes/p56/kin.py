"""V52: courses and manoeuvres queued behind the anchor, in Carrick Road with a fair northerly. `kin.py [names]` from a tree's root; each: what was said, where she is, how her helm, her yards and her hands stand."""
import sys, math, json
sys.path[:0]=["tests","."]
from datetime import datetime
from tests.test_ports import at_anchor_in, events
from freesail.ship.parts import HelmMode
ROAD={"lat_deg":50.1631,"lon_deg":-5.0345}
def scene(wind=0.0,pos=ROAD,heading=0.0):
    w=at_anchor_in(pos,heading=heading,wind=wind,start=datetime(1805,6,14,10,0)); w.submit("get under way")
    while w.at_anchor: w.run(10)
    w.run(240); return w
def state(w):
    s=w.ship; d=s.dyn; r=s.extra["evolutions"]; x={k:str(v)[:90] for k,v in s.extra.items() if ("course" in k or "pend" in k or "cast" in k or "hove" in k) and v}
    crew=s.extra["crew"]
    return dict(head=round(math.degrees(d.heading)%360,1),helm=d.helm_mode.name,target=round(math.degrees(getattr(d,"target_heading",0) or 0)%360,1),tack=d.tack,u=round(d.u/0.5144,2),yards=[round(y.angle if hasattr(y,"angle") else 0,2) for y in list(getattr(s,"yards",{}).values())[:3]] if isinstance(getattr(s,"yards",None),dict) else "",all_hands=crew.all_hands_called,queue=[(i.evo.id,i.waiting) for i in r.instances],extra=x)
def report(w,tag,m):
    ev=[(e.tick,e.kind,e.text[:150]) for e in w.log if e.kind in("ship.wore","ship.tacked","ship.aground","evolution.done_already","evolution.failed","order.rejected","ship.in_irons","ship.missed_stays") or "not wanted" in e.text]
    print(f"## {tag} at {m} min"); [print("    ",x) for x in ev]; print("    ",json.dumps(state(w),default=str)[:620],flush=True)
def give(w,*orders,gap=60):
    for o in orders: e=w.submit(o); print("   >",o,"|",e.text[:170]); w.run(gap)
K={
 "once":lambda w:give(w,"steer SE by S"),
 "twice":lambda w:give(w,"steer SE by S","steer SE by S"),
 "thrice":lambda w:give(w,*["steer SE by S"]*3),
 "changed_same_tack":lambda w:give(w,"steer SE by S","steer SSE"),
 "changed_other_tack":lambda w:give(w,"steer SE by S","steer SW"),
 "changed_and_back":lambda w:give(w,"steer SE by S","steer SW","steer SE by S"),
 "then_wear_by_name":lambda w:give(w,"steer SE by S","wear ship"),
 "wear_then_course":lambda w:give(w,"wear ship","steer SE by S"),
 "tack_then_course":lambda w:give(w,"tack ship","steer SE by S"),
 "course_then_full_and_by":lambda w:give(w,"steer SE by S","steer SE by S","keep her full and by"),
 "course_then_heave_to":lambda w:give(w,"steer SE by S","steer SE by S","heave to"),
 "course_then_anchor":lambda w:give(w,"steer SE by S","steer SE by S","let go the anchor"),
}
if __name__=="__main__":
    for n in sys.argv[1:] or K:
        w=scene(); K[n](w); w.run(15*60-int(0)); report(w,n,"~17"); w.run(600); print("     at 27:",json.dumps(state(w),default=str)[:420],"aground",len(events(w,"ship.aground")))
