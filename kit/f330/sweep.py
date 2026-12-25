"""Every port's ways, leg by leg, against the reach the keel is struck within. python3 sweep.py ROOT [PORT]"""
import sys,os,math,json; root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from types import SimpleNamespace
from freesail import units
from freesail.world.chart import load_chart
from freesail.world import tide as T, regimes as R
from freesail.world.ports import load_port, port_files
from freesail.world.captains import Planner, Intent
from freesail.world.geo import Position as P, bearing_and_distance as bd
c=load_chart("atlantic-east"); t=T.load_tide(); files=port_files(); only=sys.argv[2] if len(sys.argv)>2 else None
D=[f for f in c.features.values() if f.is_ground and f.head_above_datum_m() is not None]
def off(a,b,q):
    bx,by=a.offset_to(b); qx,qy=a.offset_to(q); L=math.hypot(bx,by)
    if L<1: return math.hypot(qx,qy),0
    s=max(0.0,min(1.0,(qx*bx+qy*by)/L/L)); return math.hypot(qx-s*bx,qy-s*by),s
out=[]
for pid,path in sorted(files.items()):
    if only and pid!=only: continue
    port=load_port(path,c); w=SimpleNamespace(chart=c,dealings=SimpleNamespace(ports={pid:port}),ports=None); pl=Planner(w)
    ways={}
    for name in port.tracks: 
        try: ways[name]=[(l.words,l.position) for l in pl._port_track(port,name)]
        except Exception as e: ways[name]=None
    if ways.get("to_sea"): ways["to_sea"]=[(port.anchorage.name,port.anchorage.position)]+ways["to_sea"]
    if ways.get("in"): ways["in"]=[(port.outer_road.name,port.outer_road.position)]+ways["in"]+[(port.anchorage.name,port.anchorage.position)]
    if not port.tracks: ways["straight"]=[(port.outer_road.name,port.outer_road.position),(port.anchorage.name,port.anchorage.position)]
    lo,hi=R.tide_span(t,port.anchorage.position)
    for name,legs in ways.items():
        if not legs: continue
        for f in D:
            if bd(legs[0][1],f.position)[1]>60000: continue
            best=min(((off(a[1],b[1],f.position)[0],b[0]) for a,b in zip(legs,legs[1:])),default=None)
            if best is None: continue
            reach=max(float(f.extent_m),units.CABLE); head=f.head_above_datum_m()
            if best[0]<reach: out.append(dict(port=pid,way=name,leg=best[1],danger=f.id,name=f.name,kind=f.kind,off=round(best[0]),extent=round(float(f.extent_m)),reach=round(reach),over_low=round(lo-head,1),over_high=round(hi-head,1),chart=round(c.depth_at(f.position) or -99,1)))
json.dump(out,open("/scratch/p147/f330/%s%s.json"%(os.path.basename(root),"-"+only if only else ""),"w"),indent=0)
for o in out: print("%-16s %-9s to %-34s %-34s off %4d reach %4d (own %4d) water over it %5.1f to %5.1f  chart there %5.1f"%(o["port"],o["way"],o["leg"][:34],o["name"][:34],o["off"],o["reach"],o["extent"],o["over_low"],o["over_high"],o["chart"]))
print(len(out),"meetings;",len({o["port"] for o in out}),"ports; dangers",len(D))
