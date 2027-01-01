# ruff: noqa
"""argv: what (captain|pilot|out) jobs(i/n) out.jsonl ships... : every game of a table on the tree in the working folder."""
import sys,json,itertools,time,math
from datetime import datetime
from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_ports import world_at,at_anchor_in,_pilot_aboard,events,FRIGATE,SCHOONER,CARRICK_ROAD
from freesail import units
BRIG="data/ships/merchant-brig.yaml"; SHIPS={"schooner":SCHOONER,"brig":BRIG,"frigate":FRIGATE}
FROM={"south":((50+5/60),-(5+1/60),0.0),"east":((50+8/60),-(4+54/60),270.0)}
FAR={"south":((49+54/60),-(5+4/60),10.0),"east":((50+8/60),-(4+42/60),270.0),"mouth":((50+7.5/60),-(5+1.2/60),340.0)}
WINDS={"N":0.,"E":90.,"S":180.,"SW":225.,"W":270.,"NW":315.}; HOURS=((5,30),(11,30))
def nm(a,b): return math.hypot((a.lat_deg-b.lat_deg)*60,(a.lon_deg-b.lon_deg)*60*math.cos(math.radians(a.lat_deg)))
def go(w,limit_h,done):
    rocks={k:w.chart.feature(k).position for k in ("black-rock-falmouth",)}; near=9.; least=99.; t0=w.clock.tick; how="time"
    while w.clock.tick-t0<limit_h*3600:
        w.run(20); d=w.chart.depth_at(w.position); near=min(near,min(nm(w.position,p) for p in rocks.values())*1852/1000); least=min(least,(d or 99)+w.tide_height_m)
        if events(w,"ship.aground") or getattr(w,"sunk",False): how="aground"; break
        x=done(w)
        if x: how=x; break
    o=w.ports.ports["falmouth"]; p=w.position
    g=events(w,"ship.aground")
    return dict(how=how,min=round((w.clock.tick-t0)/60),near_rock_km=round(near,2),least_m=round(least,1),at=f"{p.lat_deg:.4f} {p.lon_deg:.4f}",carrick=round(nm(p,o.anchorage.position),2),outer=round(nm(p,o.outer_road.position),2),anchored=bool(w.at_anchor),text=(g[-1].text[:140] if g else ""),said=[e.text[:170] for e in w.log if e.kind in("captain.plan","port.conn","port.pilot_berth","port.pilot_waits","port.pilot_conn","ship.anchored")][-4:])
def one(what,ship,frm,wind,hm):
    st=datetime(1805,6,12,*hm)
    if what=="out":
        w=at_anchor_in(CARRICK_ROAD,ship=SHIPS[ship],start=st,wind=WINDS[wind],nation="britain",intent="bound for Brest"); s=w.ports.ports["falmouth"].outer_road.position
        return go(w,6,lambda w:"out" if nm(w.position,s)>2.5 and w.position.lat_deg<50.10 else None)
    la,lo,hd=(FAR if what=="captain" else FROM)[frm]; kw=dict(ship=SHIPS[ship],heading=hd,speed=3.,start=st,wind=WINDS[wind],nation="britain")
    if what=="captain":
        w=world_at({"lat_deg":la,"lon_deg":lo},intent="bound for Falmouth",**kw); w.submit("set plain sail"); since=[None]
        def done(w):
            if w.at_anchor:
                since[0]=since[0] or w.clock.tick
                if nm(w.position,w.ports.ports["falmouth"].anchorage.position)<0.8 and w.clock.tick-since[0]>1200: return "anchored in Carrick Road"
            else: since[0]=None
        r=go(w,16,done)
        if r["how"]=="time": r["how"]="anchored outside" if w.at_anchor else "at sea"
        return r
    w=world_at({"lat_deg":la,"lon_deg":lo},**kw); _pilot_aboard(w); w.submit("set plain sail"); e=w.submit("let the pilot take her in"); asked=[False]
    def done(w):
        if events(w,"port.pilot_berth") and not asked[0]: w.submit("come to an anchor"); asked[0]=True
        if asked[0] and w.at_anchor and events(w,"ship.brought_up"): return "berthed"
    r=go(w,5,done); r["order"]=e.text[:160]
    if r["how"]=="time": r["how"]="anchored outside, waiting" if w.at_anchor else "at sea"
    return r
if __name__=="__main__":
    what,part,out,*ships=sys.argv[1:]; i,n=map(int,part.split("/")); J=[(what,s,f,wd,h) for s in ships for f in ({"out":("berth",),"captain":FAR}.get(what,FROM)) for wd in WINDS for h in HOURS]
    with open(out,"a") as f:
        for k,j in enumerate(J):
            if k%n!=i: continue
            t=time.time()
            try: r=one(*j)
            except Exception as e: r={"how":"RAISED "+type(e).__name__+" "+str(e)[:200]}
            f.write(json.dumps({"game":j,**r,"wall":round(time.time()-t)})+"\n"); f.flush()
