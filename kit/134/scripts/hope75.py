import sys; sys.path[:0]=["tests","."]
import test_mends_75 as T
from freesail.world import prizes as P
from freesail.world.geo import bearing_and_distance as bd
for kw in (dict(cap=0,cruiser_first=True),):
    w,brig,am=T._french_held_hope(**kw)
    print(kw)
    for i in range(12):
        w.run(60)
        rec=P.record_of(brig) or {}
        b,d=bd(am.position,brig.position)
        s=[x for x in w.squadrons.sets]
        print(int(w.clock.tick), "cruiser %.0f %.2f nm to Hope"%(b,d/1852), "| Hope", brig.state, getattr(brig.brain,'state',None), "%.1f kn"%(getattr(brig,'speed_kn',0) or 0), "crs", round(getattr(brig,'heading_deg',0) or 0), "goal",brig.intent_words, "plan",[str(x)[:60] for x in (brig.plan or [])[:1]], "retaken",rec.get("retaken"),"| am",am.state,getattr(am.brain,'state',None), "%.1f kn"%(getattr(am,'speed_kn',0) or 0), "| sets",[(x.name,x.commander,[str(m) for m in x.others()]) for x in s])
        if rec.get("retaken"): break
    print("  story", list(getattr(brig,'story',()))[-4:])
