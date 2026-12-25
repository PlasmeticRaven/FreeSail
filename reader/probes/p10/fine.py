import sys,os,math,heapq; sys.path[:0]=[".","tests","tools"]
import audit_chart as A
from freesail.world.ports import load_port
from freesail.world.regimes import tide_span
from freesail.world.geo import Position
c=A.load_chart(A.CHART_NAME); tide=A.T.load_tide()
def best(a,b,cell,pad):
    box=A.box_about(a,b,pad); r0,c0=box["south"],box["west"]; R=int((box["north"]-r0)/cell)+1; C=int((box["east"]-c0)/cell)+1; seen={}
    pos=lambda i,j:Position(r0+i*cell,c0+j*cell)
    def g(k):
        if k not in seen: e=c.elevation_at(pos(*k)); seen[k]=math.inf if e is None else e
        return seen[k]
    near=lambda p:(round((p.lat_deg-r0)/cell),round((p.lon_deg-c0)/cell)); s,e=near(a),near(b); B={s:g(s)}; came={}; q=[(B[s],0,s)]
    while q:
        t,_,k=heapq.heappop(q)
        if k==e: break
        if t>B[k]: continue
        for di in(-1,0,1):
            for dj in(-1,0,1):
                n=(k[0]+di,k[1]+dj)
                if n==k or not(0<=n[0]<R and 0<=n[1]<C): continue
                h=max(t,g(n))
                if h<B.get(n,math.inf): B[n]=h; came[n]=k; heapq.heappush(q,(h,(n[0]-e[0])**2+(n[1]-e[1])**2,n))
    if e not in B: return None
    w=[e]
    while w[-1]!=s: w.append(came[w[-1]])
    L=min(((c.least_depth_along(pos(*p),pos(*q))or(99,None)) for p,q in zip(w,w[1:])),key=lambda x:x[0]); return round(-B[e],2),round(L[0],2),str(L[1])
for spec in sys.argv[1:]:
    pid,i=spec.split(":"); p=load_port(A.PORTS_DIR/(pid+".yaml"),c); a=getattr(p,i); b=getattr(p,"anchorage" if i=="mooring" else "outer_road")
    lv=next((l for l in c.levels if l.has(a.position.lat_deg,a.position.lon_deg) and l.has(b.position.lat_deg,b.position.lon_deg)),None)
    lo,hi=tide_span(tide,p.anchorage.position); need=(a.deep_draught_ft*.3048 if a.deep_draught_ft else next((d for d in A.ships_draughts() if d<=c.depth_at(a.position)+lo),0))-hi
    print(spec,"level cell",lv.cell_sec if lv else None,"apart %.0f m"%A.bearing_and_distance(a.position,b.position)[1],"needs %.2f"%need,"berth %.1f"%c.depth_at(a.position),"| mine at 1 s, eight ways (cells, along)",best(a.position,b.position,1/3600,.03),flush=True)
