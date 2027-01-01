"""V50: an exchange of signals by night, at each distance, dark and lit, with a third ship by. `night.py` from a tree's root."""
import sys
sys.path[:0]=["tests","."]
from datetime import datetime
from freesail import units
from freesail.world import signals as S
from freesail.world.geo import destination
from tests.test_brains import put
from tests.test_known_truths import CUTTER,_sea_at
def scene(miles,ours,hers,hour=23,third=2.5,two=False):
    w=_sea_at(49.5,-5.5,CUTTER,datetime(1805,6,12,hour,0),climatology=True,sky={"weather":"clear","visibility":"the horizon"},crewed={"cap":3})
    def at(b,m): p=destination(w.position,b,m*units.NAUTICAL_MILE); return {"lat_deg":p.lat_deg,"lon_deg":p.lon_deg}
    c=put(w,"brig-sloop","britain",at(90.,miles),"bound for Falmouth",intent="bound for Falmouth",name="Harpy")
    t=put(w,"cutter","france",at(270.,third),"cruising off the Lizard within 10 miles",intent="cruise for prizes off the Lizard within 10 miles",name="Furet")
    w.run(60); w.submit("heave to"); w.world_order('ship "Harpy": under the orders of the ship')
    if ours: w.submit("hoist the stern lantern")
    if hers: S.vessel_locker(c).lights="a stern lantern"
    return w,c,t
def said(log,n,*k): return [(e.kind,e.text) for e in list(log)[n:] if e.kind.startswith(("signal.","lookout.")) and (not k or e.kind in k)]
def q(w,t):
    e=w.submit(t); return e.text[:260]
if __name__=="__main__":
    for miles,ours,hers,hour in ((.5,0,0,23),(.9,0,0,23),(1.5,0,0,23),(1.9,0,0,23),(1.9,1,1,23),(2.8,0,0,23),(3.3,0,0,23),(1.9,0,0,11)):
        w,c,t=scene(miles,ours,hers,hour); a,b,d=len(w.log),len(c.crew.log) if c.crew else 0,len(t.crew.log) if t.crew else 0
        print(f"\n=== {miles} miles, ours {'lit' if ours else 'dark'}, hers {'lit' if hers else 'dark'}, {hour}h"); print(" order:",q(w,"make the signal to tack"))
        for _ in range(12):
            w.run(60)
            if any(k=="signal.answered" for k,_x in said(w.log,a)): break
        print(" our log:",said(w.log,a)); print(" hers:",said(c.crew.log,b) if c.crew else None); print(" the enemy's, 2.5 miles the other side:",said(t.crew.log,d) if t.crew else "no crew")
        for r in ("the signals","the strangers","the signal"): print("  ",r,"->",q(w,r))
        m=S.player_locker(w); print("   our signal answered by:",[ (h.meaning[:20],h.answered_by) for h in m.flying])
