# does water allow a way for each of the refused passages? a grid of one mile, a mile off the land, ten metres and more
import sys, heapq, math
sys.path.insert(0,"/scratch")
import hl; from hl import *
init("channel-west"); w=hl.W["w"]; ch=w.chart
LAT0,LAT1,LON0,LON1=47.6,50.9,-6.9,-3.2; ST=1/60
def cell(p): return round((p.lat_deg-LAT0)/ST), round((p.lon_deg-LON0)/(ST*1.5))
def pos(c): return Position(LAT0+c[0]*ST, LON0+c[1]*ST*1.5)
memo={}
def ok(c,off):
    k=(c,off)
    if k not in memo:
        p=pos(c); v=False
        if LAT0<=p.lat_deg<=LAT1 and LON0<=p.lon_deg<=LON1:
            d=ch.depth_at(p)
            if d is not None and d>=10:
                try: cd=ch.coast_distance(p); v= cd is None or cd[0]>=off*NM
                except Exception: v=True
        memo[k]=v
    return memo[k]
def way(a,b,off=1.0):
    s,g=cell(a),cell(b)
    near=lambda c:[(c[0]+i,c[1]+j) for i in range(-3,4) for j in range(-3,4)]
    goals={c for c in near(g) if ok(c,off)} or {g}; pq=[]; best={}
    for c in near(s):
        if ok(c,off): best[c]=0.0; heapq.heappush(pq,(0.0,c))
    while pq:
        d,c=heapq.heappop(pq)
        if c in goals: return d
        if d>best[c]: continue
        for i in(-1,0,1):
            for j in(-1,0,1):
                n=(c[0]+i,c[1]+j)
                if (i or j) and ok(n,off):
                    e=d+math.hypot(i*1.0,j*1.5*math.cos(math.radians(49.5)))
                    if e<best.get(n,1e9): best[n]=e; heapq.heappush(pq,(e,n))
    return None
E={"Falmouth":(49+52/60,-5.1),"Plymouth":(50+11/60,-4.3),"Brest":(48.26,-4.95),"Roscoff":(48.752,-4.07),"Morlaix":(48.75,-3.88),"Dartmouth":(50+19.48/60,-(3+28.33/60)),"St Mary's":(49+51.35/60,-(6+17.84/60))}
w2=w
for p,ss in {"Falmouth":[(50.4,-5.6)],"Plymouth":[(50.4,-5.6)],"Brest":[(50.4,-5.6)],"Roscoff":[(48.0,-5.6),(49.6,-3.6),(50.4,-5.6),(48.15,-4.9)],"Morlaix":[(48.0,-5.6),(48.15,-4.9),(48.6,-6.0),(50.4,-5.6)],"Dartmouth":[(49.8,-5.3),(49.9,-6.0),(50.0,-4.6),(50.4,-5.6),(48.15,-4.9)],"St Mary's":[(48.15,-4.9)]}.items():
    for s in ss:
        a,b=Position(*s),Position(*E[p]); print(p,s,"straight",round(bearing_and_distance(a,b)[1]/NM),"a way of",[None if (d:=way(a,b,o)) is None else round(d) for o in (3.0,1.0)],"miles, three miles and one off the land")
