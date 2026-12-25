# trial: a way over a coarse grid of the open sea, pulled tight into marks; used only where today's plan crosses the land
import sys, heapq, time, json, random
from multiprocessing import Pool
sys.path.insert(0,"/scratch")
import hl; from hl import *
ST=1/60; MEMO={}; OFF=(3.0,1.0)
def cell(p): return math.floor(p.lat_deg/ST), math.floor(p.lon_deg/(ST*1.5))
def pos(c): return Position((c[0]+.5)*ST,(c[1]+.5)*ST*1.5)
def room(ch,c):
    if c not in MEMO:
        p=pos(c); r=-1.0
        try:
            d=ch.depth_at(p)
            if d is not None and d>=10:
                cd=ch.coast_distance(p); r=99.0 if cd is None else cd[0]/NM
                if r>=1.0 and any(cr for _f,_o,cr in ch.line_passes(p,p.advanced(60,60),NM)): r=0.5
        except Exception: r=-1.0
        MEMO[c]=r
    return MEMO[c]
def legok(pl,a,b,ends):
    ch=pl.world.chart; L=bearing_and_distance(a,b)[1]
    s0=min(1.5*NM,.45*L) if ends[0] else units.CABLE; s1=min(1.5*NM,.45*L) if ends[1] else units.CABLE
    h=ch.line_shore(a,b,0.9*NM,skip_start_m=s0,skip_end_m=s1)
    if h is not None: return False
    if ch.line_shore(a,b,units.CABLE,skip_start_m=units.CABLE,skip_end_m=units.CABLE) not in (None,) and ch.line_shore(a,b,units.CABLE,skip_start_m=units.CABLE,skip_end_m=units.CABLE)[2]: return False
    return not any(cr for _f,_o,cr in ch.line_passes(a,b,units.CABLE))
def way(pl,a,b):
    ch=pl.world.chart; kx=1.5*math.cos(math.radians((a.lat_deg+b.lat_deg)/2)); ca,cb=cell(a),cell(b); n=0
    near=lambda c,o:[(c[0]+i,c[1]+j) for i in range(-3,4) for j in range(-3,4) if room(ch,(c[0]+i,c[1]+j))>=o]
    H=lambda c:math.hypot(c[0]-cb[0],(c[1]-cb[1])*kx)
    for o in OFF:
        G=set(near(cb,1.0)); pq=[]; best={}; prev={}
        for c in near(ca,1.0): best[c]=0.0; heapq.heappush(pq,(H(c),c))
        end=None; seen=set()
        while pq:
            f,c=heapq.heappop(pq)
            if c in seen: continue
            seen.add(c); n+=1
            if c in G: end=c; break
            if n>60000: break
            for i in(-1,0,1):
                for j in(-1,0,1):
                    q=(c[0]+i,c[1]+j)
                    if not(i or j) or q in seen: continue
                    r=room(ch,q)
                    if r<1.0: continue
                    d=best[c]+math.hypot(i,j*kx)*(1.0 if r>=o else 4.0)
                    if d<best.get(q,1e9): best[q]=d; prev[q]=c; heapq.heappush(pq,(d+H(q),q))
        if end is None: continue
        path=[end]
        while path[-1] in prev: path.append(prev[path[-1]])
        P=[a]+[pos(c) for c in reversed(path)]+[b]; out=[]; i=0
        while i<len(P)-1:
            j=len(P)-1
            while j>i+1 and not legok(pl,P[i],P[j],(i==0,j==len(P)-1)): j=max(i+1,j-max(1,(j-i)//12))
            if j<len(P)-1: out.append((C.plain_position(P[j]),P[j]))
            i=j
        return out,n
    return None,n
def length(s,m,e):
    t=0;a=s
    for p in [q[1] for q in m]+[e]: t+=bearing_and_distance(a,p)[1]/NM; a=p
    return t
def one(r):
    w=hl.W["w"]; pl=C.Planner(w); s,e=Position(*r[0]),Position(*r[1]); t=time.time(); m,n=way(pl,s,e); return r[0],r[1],None if m is None else [q[0] for q in m],time.time()-t,None if m is None else bool(crosses(w,s,m,e)),None if m is None else length(s,m,e)/(bearing_and_distance(s,e)[1]/NM)
if __name__=="__main__":
    if sys.argv[1]=="17":
        init("channel-west"); 
        from freesail.api.session import make_world
        from freesail.core.world import Scenario
        from datetime import datetime
        w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.8,"lon_deg":-5.3},region="channel-west")); pl=C.Planner(w)
        PP={"falmouth":[(50.4,-5.6)],"plymouth":[(50.4,-5.6)],"brest":[(50.4,-5.6)],"roscoff":[(48.0,-5.6),(49.6,-3.6),(50.4,-5.6),(48.15,-4.9)],"morlaix":[(48.0,-5.6),(48.15,-4.9),(48.6,-6.0),(50.4,-5.6)],"dartmouth":[(49.8,-5.3),(49.9,-6.0),(50.0,-4.6),(50.4,-5.6),(48.15,-4.9)],"st-marys":[(48.15,-4.9)]}
        for p,ss in PP.items():
            port=w.dealings.ports[p]; ap=pl._port_track(port,"from_sea"); e=ap[0].position if ap else pl._port_track(port,"in")[0].position if pl._port_track(port,"in") else port.outer_road.position
            for s in ss:
                a=Position(*s); t=time.time(); m,n=way(pl,a,e); print(f"{p:10}{s} straight {bearing_and_distance(a,e)[1]/NM:.0f}", None if m is None else (round(length(a,m,e)),[q[0] for q in m],crosses(w,a,m,e) or "off the land"), n, f"{time.time()-t:.2f}s")
        print("cells read",len(MEMO))
    else:
        for reg in sys.argv[2:]:
            rows=[r for r in json.load(open(f"/scratch/mend_{reg}.json")) if r[4]]; random.Random(1).shuffle(rows); rows=rows[:int(sys.argv[1])]
            with Pool(4,initializer=init,initargs=(reg,)) as p: R=p.map(one,rows,chunksize=1)
            f=[x for x in R if x[2] is not None]; T=sorted(x[3] for x in R)
            print(reg,"refused",len(R),"found",len(f),"crossing",sum(x[4] for x in f),"marks median/max",sorted(len(x[2]) for x in f)[len(f)//2],max(len(x[2]) for x in f),"s median/max",round(T[len(T)//2],2),round(T[-1],2),"length/straight",round(sorted(x[5] for x in f)[len(f)//2],2)); print("   not found",[x[:2] for x in R if x[2] is None][:3])
