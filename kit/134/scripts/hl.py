"""instrumented twin of Planner._round_headland, and a hunt for cycles"""
import sys, json, random, math
from multiprocessing import Pool
import freesail.world.captains as C
from freesail import units
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.ships import land_crossing
NM=units.NAUTICAL_MILE
def trace(pl, start, end, rounds=C.PLANNER_ROUNDS, off_nm=C.OFFING_NM, berth=C.DANGER_BERTH_NM, skip=units.CABLE):
    ch=pl.world.chart; marks=[]; a=start; why="rounds spent"
    for _ in range(rounds):
        if pl.clear(a,end,off_nm,berth,skip): why="clear"; break
        shore=ch.line_shore(a,end,off_nm*NM,skip_end_m=skip); where=shore[1] if shore is not None else None
        if where is None:
            for f,_o,cr in ch.line_passes(a,end,berth*NM):
                if cr: where=f.position; break
        if where is None: why="nothing found in the way"; break
        heads=ch.nearby(where,6*NM,("headland","island","rock","ledge"))
        if not heads: why="no headland within six miles"; break
        head=min(heads,key=lambda f: bearing_and_distance(where,f.position)[1])
        bearing,_=bearing_and_distance(head.position,where); trend=ch.coast_trend(head.position,3*NM)
        away=(trend[0]+180)%360 if trend is not None else bearing
        o=destination(head.position,away,off_nm*NM); m=(C.plain_position(o),o,head.name)
        if marks and marks[-1][0]==m[0]: why="same mark at once"; break
        marks.append(m); a=o
    names=[m[0] for m in marks]
    cyc=len(set(names))<len(names)
    return marks, why, cyc
def crosses(w,start,marks,end): return land_crossing(w,start,[("to",m[1],m[0]) for m in marks]+[("to",end,"the end")])
def sea(ch,p,least_m=20.0,off_m=2*NM):
    d=ch.depth_at(p)
    if d is None or d<least_m: return False
    c=ch.coast_distance(p); return c is None or c[0]>off_m
W={}
BOX={"channel-west":(48.0,50.6,-6.5,-3.3),"channel-east":(49.4,51.3,-2.5,1.6),"biscay-north":(46.0,48.0,-5.5,-1.5),"strait":(35.6,37.0,-7.5,-3.5)}
def init(region):
    from datetime import datetime
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    a,b,c,d=BOX[region]
    W["w"]=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":(a+b)/2,"lon_deg":(c+d)/2},region=region,ports=[])); W["b"]=BOX[region]
def hunt(seed):
    w=W["w"]; pl=C.Planner(w); r=random.Random(seed); a,b,c,d=W["b"]; out=[]
    def pt(l,o):
        while True:
            p=Position(round(r.uniform(a,b),2),round(r.uniform(c,d),2))
            try:
                if sea(w.chart,p,l,o): return p
            except Exception: pass
    n=0
    for _ in range(60):
        s,e=pt(20,3*NM),pt(5,300)
        if pl.clear(s,e): continue
        n+=1; m,why,cyc=trace(pl,s,e); x=crosses(w,s,m,e)
        out.append((s.lat_deg,s.lon_deg,e.lat_deg,e.lon_deg,why,cyc,x,[(q[0],q[2]) for q in m]))
    return n,out
if __name__=="__main__":
    reg=sys.argv[1]
    with Pool(4,initializer=init,initargs=(reg,)) as p:
        rows=[x for n,o in p.imap_unordered(hunt,range(int(sys.argv[2]))) for x in o]
    json.dump(rows,open(f"/scratch/hunt_{reg}.json","w"))
    from collections import Counter
    print(reg,"blocked lines",len(rows)); print(Counter((r[4],"cycle" if r[5] else "-","crosses" if r[6] else "clear of land") for r in rows))
    for r in [r for r in rows if r[5]][:12]: print(r)
