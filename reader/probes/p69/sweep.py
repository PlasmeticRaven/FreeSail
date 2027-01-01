"""V68: over many places, hours and tides: every thing served beside the lookout's own rule at that hour; the bytes; what the numbers tell."""
from shot import *; import random,json
random.seed(5); n=bad=0; extra={}; miss={}; R=set(); worst=0; sunk=[]; fl=[]
F=[f for f in CH.features.values() if M._drawn_kind(f) and f.id not in M.UNDRAWN]
import time; t0=time.time()
while time.time()-t0<float(sys.argv[1]):
    f=random.choice(F); p=destination(f.position,random.uniform(0,360),random.choice((.3,.8,2,5))*1852)
    try: dep=CH.depth_at(p)
    except Exception: continue
    if dep is None or dep<4: continue
    when=datetime(1805,random.randint(1,12),random.randint(1,28),random.randint(0,23),0)
    w=world(p,when); I=ids(w); s=served(w); n+=1; worst=max(worst,len(json.dumps(s.get("marks",[]))))
    truth={x.feature.id:x.seen_as for x in CH.in_sight(w.position,w.lookout.height_of_eye_m,w.conditions.visibility_nm if w.conditions else None,w.daylight,w.clock.ship_time,w.lookout.moonlit,tide_m=w.tide_height_m or 0)}
    for k,v in I.items():
        if k not in truth: extra.setdefault((w.daylight,CH.features[k].kind),[]).append(k)
        if v.burning and truth.get(k)!="light": bad+=1; print("BURNS",k,w.daylight)
    for k,a in truth.items():
        if M._drawn_kind(CH.features[k]) and k not in I and k not in M.UNDRAWN: miss.setdefault((w.daylight,CH.features[k].kind,a),[]).append(k)
    for m in s.get("marks",[]):
        for q in m.get("lights",[]): R.add(q["range_m"])
print("places",n,"bad",bad,"bytes of marks at most",worst); print("served and not by the lookout's rule now",{k:(len(v),sorted(set(v))[:5]) for k,v in extra.items()}); print("the lookout has and the page not",{k:(len(v),sorted(set(v))[:5]) for k,v in miss.items()}); print("range_m values",sorted(R))
