"""The pilot's berth (after fault 330): every port's way in, leg by leg as he cons it, and the dangers he would lay her off: today
(size, a cable at least), by the keel's reach and half a cable, and by the lesser of the two. Read only; geometry alone."""
import math,sys,os,collections; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail import units
from freesail.world import captains as K
w=T._track_world(); ch=w.chart; H=0.5*units.CABLE
rows=[]
for pid,port in sorted(w.dealings.ports.items()):
    ms=[port.outer_road.position]+[m[1] for m in (K._mark(w,str(x)) for x in (port.tracks or {}).get("in") or []) if m]+[port.anchorage.position]
    for a,b in zip(ms,ms[1:]):
        if math.hypot(*a.offset_to(b))<1: continue
        for f,off,_ in ch.line_passes(a,b,H):
            head=f.head_above_datum_m()
            if head is None: continue
            for dr in (2.6,5.5):
                if -head>=dr+1.83: continue
                old=off<=f.berth; new=off<=f.strikes_within+H; least=off<=min(f.berth,f.strikes_within+H)
                if old or new: rows.append((pid,f.name,round(off),f.extent_m,round(f.strikes_within),dr,old,new,least))
for dr in (2.6,5.5):
    r=[x for x in rows if x[5]==dr]; print("draught",dr,"laid off today",sum(x[6] for x in r),"reach+half",sum(x[7] for x in r),"the lesser",sum(x[8] for x in r))
    for x in r:
        if x[6]!=x[7] or x[6]: print("  ",x)
