"""Figures for the audit of foul water (fault 330, point 5): what a cast every five minutes at five knots would tell before each
charted danger; the ports whose way in is longer than the lead's six miles; who has a pilot and a tide for coming in. Read only."""
import math,sys,os,collections; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail import units
from freesail.world.geo import destination, bearing_and_distance as bd
w=T._track_world(); ch=w.chart; NM=units.NAUTICAL_MILE; FM=units.fathoms_to_m(1)
P=w.dealings.ports; c=collections.Counter(); far=[]
for pid,p in sorted(P.items()):
    d=bd(p.outer_road.position,p.anchorage.position)[1]/NM
    if d>6: far.append((pid,round(d,1)))
    t=getattr(p,"tide",None) or {}
    c["ports"]+=1; c["enter_on"]+=bool(t.get("enter_on")); c["leave_on"]+=bool(t.get("leave_on")); c["pilot"]+=bool(getattr(p,"pilot",None))
    c["in marks"]+=bool((p.tracks or {}).get("in"))
print(dict(c),"road farther than 6 miles:",far)
ds=[f for f in ch.features.values() if getattr(f,"is_ground",False) and f.head_above_datum_m() is not None]
print("dangers with a head",len(ds),"of",sum(bool(getattr(f,"is_ground",False)) for f in ch.features.values()))
V5=units.knots_to_ms(5.0)
for run in (300,60,900):
    n=collections.Counter()
    for f in ds:
        tell=0; asked=0
        for k in range(8):
            off=destination(f.position,k*45.0,f.strikes_within+0.5*run*V5); wide=destination(f.position,k*45.0,f.strikes_within+1.5*NM)
            a,b=ch.depth_at(off),ch.depth_at(wide)
            if a is None or b is None or a<=0 or b<=0: continue
            asked+=1; tell+= a<=5*FM or a<=0.5*b
        if asked==0: n["no open water round it"]+=1; continue
        s=tell/asked; n["told from every side" if s==1 else "from half the sides or more" if s>=0.5 else "from fewer" if s>0 else "from none"]+=1
    print("a cast every",run,"s:",dict(n))
tr=[f for f in ch.features.values() if "transit" in str(getattr(f,"kind","")) or getattr(f,"transit",None)]
print("transits",len(getattr(ch,"transits",()) or tr))
