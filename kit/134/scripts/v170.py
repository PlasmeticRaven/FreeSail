# trial: where the plan laid today crosses the land, a lazy shortest way over the headlands' own offing marks
import sys, heapq, time, json, random
from multiprocessing import Pool
sys.path.insert(0,"/scratch")
import hl; from hl import *
from freesail.world.brains import _plan_of_legs
KIND=("headland","island","rock","ledge")
MARKS={}
def offs(pl):
    ch=pl.world.chart; k=id(ch)
    if k in MARKS: return MARKS[k]
    out={}
    for f in ch.nearby(hl.CENTRE,400*NM,KIND):
        t=ch.coast_trend(f.position,3*NM)
        brs=[(t[0]+180)%360] if t is not None else [0,90,180,270]
        for b in ([brs[0],(brs[0]+45)%360,(brs[0]-45)%360] if t is not None else brs):
            p=destination(f.position,b,C.OFFING_NM*NM)
            try:
                cd=ch.coast_distance(p); d=ch.depth_at(p)
            except Exception: continue
            if d is None or d<10 or (cd is not None and cd[0]<0.9*C.OFFING_NM*NM): continue   # the mark itself stands clear
            out[C.plain_position(p)]=p
    MARKS[k]=list(out.items()); return MARKS[k]
def way(pl,a,b,cap=400):
    D=lambda p,q: bearing_and_distance(p,q)[1]/NM
    straight=D(a,b); N=[(n,p) for n,p in offs(pl) if D(a,p)+D(p,b)<=1.8*straight+60]
    tried=0; pq=[(straight,0.0,-1,())]; best={}; ok=lambda p,q,o: pl.clear(p,q,o)
    P=lambda i:a if i==-1 else b if i==-2 else N[i][1]
    # lazy: a leg is tried only when it is the next best
    heap=[(straight,0.0,-1,-1,())]; done=set()
    while heap and tried<cap:
        f,g,i,frm,path=heapq.heappop(heap)
        if i in done: continue
        if frm!=i:
            tried+=1
            o=1.0
            if i==-2:   # the goal's own water: the last mile is the port's, tried by the land's guard alone
                L=min(1.2*NM,0.5*bearing_and_distance(P(frm),b)[1])
                if not pl.clear(P(frm),b,o,1.0,L) or crosses(pl.world,P(frm),[],b): continue
            elif not pl.clear(P(frm),P(i),o): continue
        done.add(i)
        if i==-2: return [N[k] for k in path[:-1]],tried
        for j in range(-2,len(N)):
            if j in (-1,i) or j in done: continue
            d=g+D(P(i),P(j)); heapq.heappush(heap,(d+(0 if j==-2 else D(P(j),b)),d,j,i,path+(j,)))
    return None,tried
def length(s,m,e):
    t=0;a=s
    for p in [q[1] for q in m]+[e]: t+=bearing_and_distance(a,p)[1]/NM; a=p
    return t
def one(r):
    w=hl.W["w"]; pl=C.Planner(w); s,e=Position(*r[0]),Position(*r[1]); t=time.time(); m,n=way(pl,s,e); dt=time.time()-t
    return r[0],r[1],None if m is None else [q[0] for q in m],n,dt,None if m is None else bool(crosses(w,s,m,e)),None if m is None else round(length(s,m,e)/(bearing_and_distance(s,e)[1]/NM),2)
def halves(pl,a,b,depth=0,used=None):
    """the docstring's own words: both halves tried again; the next headland where the nearest has been used"""
    ch=pl.world.chart; used=set() if used is None else used
    L=min(1.2*NM,0.5*bearing_and_distance(a,b)[1])
    if pl.clear(a,b,1.0,1.0,L) and not crosses(pl.world,a,[],b): return []
    if depth>5: return None
    sh=ch.line_shore(a,b,1.0*NM,skip_start_m=0.5*NM,skip_end_m=L) or ch.line_shore(a,b,1.0*NM); 
    where=sh[1] if sh else next((f.position for f,_o,cr in ch.line_passes(a,b,NM) if cr),None)
    if where is None: return None
    for f in sorted(ch.nearby(where,25*NM,KIND),key=lambda f:bearing_and_distance(where,f.position)[1])[:8]:
        t=ch.coast_trend(f.position,3*NM)
        aw=(t[0]+180)%360 if t is not None else bearing_and_distance(f.position,where)[0]
        o=destination(f.position,aw,C.OFFING_NM*NM); n=C.plain_position(o)
        if n in used: continue
        cd=ch.coast_distance(o)
        if cd is not None and cd[0]<NM: continue
        used.add(n); x=halves(pl,a,o,depth+1,used)
        if x is None: continue
        y=halves(pl,o,b,depth+1,used)
        if y is not None: return x+[(n,o)]+y
    return None
if __name__=="__main__" and sys.argv[1]=="17":
    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from datetime import datetime
    w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.8,"lon_deg":-5.3},region="channel-west"))
    hl.CENTRE=Position(49.3,-4.9); pl=C.Planner(w); t=time.time(); n=len(offs(pl)); print("marks",n,"made in",round(time.time()-t,1),"s")
    PP={"falmouth":[(50.4,-5.6)],"plymouth":[(50.4,-5.6)],"brest":[(50.4,-5.6)],"roscoff":[(48.0,-5.6),(49.6,-3.6),(50.4,-5.6),(48.15,-4.9)],"morlaix":[(48.0,-5.6),(48.15,-4.9),(48.6,-6.0),(50.4,-5.6)],"dartmouth":[(49.8,-5.3),(49.9,-6.0),(50.0,-4.6),(50.4,-5.6),(48.15,-4.9)],"st-marys":[(48.15,-4.9)]}
    for p,ss in PP.items():
        port=w.dealings.ports[p]; ap=pl._port_track(port,"from_sea"); e=ap[0].position if ap else port.outer_road.position
        for s in ss:
            a=Position(*s); t=time.time(); m,k=way(pl,a,e); d1=time.time()-t; t=time.time(); h=halves(pl,a,e); d2=time.time()-t; st=bearing_and_distance(a,e)[1]/NM
            print(f"{p:10}{s} straight {st:.0f} | graph {None if m is None else (round(length(a,m,e)),[q[0] for q in m],'CROSSES' if crosses(w,a,m,e) else 'ok')} legs {k} {d1:.1f}s | halves {None if h is None else (round(length(a,h,e)),len(h),'CROSSES' if crosses(w,a,h,e) else 'ok')} {d2:.1f}s")
elif __name__=="__main__":
    for reg in sys.argv[2:]:
        a,b,c,d=BOX[reg]; hl.CENTRE=Position((a+b)/2,(c+d)/2)
        rows=[r for r in json.load(open(f"/scratch/mend_{reg}.json")) if r[4]]; random.Random(1).shuffle(rows); rows=rows[:int(sys.argv[1])]
        def ini(reg=reg):
            init(reg); hl.CENTRE=Position((a+b)/2,(c+d)/2); offs(C.Planner(hl.W["w"]))
        with Pool(4,initializer=ini) as p: R=p.map(one,rows,chunksize=1)
        f=[x for x in R if x[2] is not None]; T=sorted(x[4] for x in R)
        print(reg,"refused lines",len(R),"a way found",len(f),"of them crossing the land",sum(x[5] for x in f),"legs tried median/max",sorted(x[3] for x in R)[len(R)//2],max(x[3] for x in R),"seconds median/max",round(T[len(T)//2],2),round(T[-1],1),"length over straight median",sorted(x[6] for x in f)[len(f)//2] if f else None)
        for x in f[:3]: print("  ",x[:4],x[6])
        for x in [x for x in R if x[2] is None][:4]: print("   none:",x[:2],x[3])
