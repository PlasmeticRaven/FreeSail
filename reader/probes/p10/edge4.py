# the widest way by the chart's own along-reading on each edge, half-second cells, eight ways: the best there is
import sys,math,heapq,time; sys.path[:0]=[".","tests","tools"]
import audit_chart as A
from freesail.world.ports import load_port
from freesail.world.regimes import tide_span
from freesail.world.geo import Position
c=A.load_chart(A.CHART_NAME); tide=A.T.load_tide(); cell=.5/3600
for spec in sys.argv[1:]:
    t0=time.time(); pid,i=spec.split(":"); p=load_port(A.PORTS_DIR/(pid+".yaml"),c); a=getattr(p,i); b=getattr(p,"anchorage" if i=="mooring" else "outer_road")
    lo,hi=tide_span(tide,p.anchorage.position); dr=a.deep_draught_ft*.3048 if a.deep_draught_ft else next(d for d in A.ships_draughts() if d<=c.depth_at(a.position)+lo); need=dr-hi
    a,b=a.position,b.position; box=A.box_about(a,b,.03); r0=math.floor((box["south"]+90)/cell); c0=math.floor((box["west"]+180)/cell); R=math.ceil((box["north"]+90)/cell)-r0; C=math.ceil((box["east"]+180)/cell)-c0
    pos=lambda k:Position((r0+k[0]+.5)*cell-90,(c0+k[1]+.5)*cell-180); of=lambda p:(math.floor((p.lat_deg+90)/cell)-r0,math.floor((p.lon_deg+180)/cell)-c0)
    s,e=of(a),of(b); seen={}
    def g(k):
        if k not in seen: v=c.elevation_at(pos(k)); seen[k]=math.inf if v is None else v
        return seen[k]
    B={s:g(s)}; q=[(g(s),0,s)]; done=set(); came={}
    while q:
        t,_,k=heapq.heappop(q)
        if k in done: continue
        done.add(k)
        if k==e or time.time()-t0>85: break
        for di in(-1,0,1):
            for dj in(-1,0,1):
                n=(k[0]+di,k[1]+dj)
                if n==k or (di and dj) or n in done or not(0<=n[0]<R and 0<=n[1]<C): continue
                h=max(t,g(n))
                if h>=B.get(n,math.inf): continue
                L=c.least_depth_along(pos(k),pos(n)); h=max(h,-L[0]) if L else math.inf
                if h<B.get(n,math.inf): B[n]=h; came[n]=(k,L); heapq.heappush(q,(h,(n[0]-e[0])**2+(n[1]-e[1])**2,n))
    ok=e in done; w=None
    if ok:
        k=e; w=(99,None)
        while k!=s: k,L=came[k]; w=min(w,L,key=lambda x:x[0])
    print(spec,"draught %.2f needs %.3f"%(dr,need),"best way holds","%.3f at %s"%(-B[e],w[1]) if ok else "not finished; so far no better than %.3f"%(-t),"SHUT" if (ok and -B[e]<need) or (not ok and -t<need) else "OPEN","%.0f s"%(time.time()-t0),flush=True)
    # the least water a hull's breadth to each side along that way, and the tool's own answer
    if ok:
        W=[e]; k=e
        while k!=s: k=came[k][0]; W.append(k)
        nar=sorted((min(-g((k[0]+x,k[1]+y)) for x in(-1,0,1) for y in(-1,0,1)),str(pos(k))) for k in W)[:1]
        print("   way of",len(W),"cells; the shoalest cell beside it",nar)
    got=A.best_way(c,a,b,A.box_about(a,b,.03)); print("   the tool: %.2f at %s"%(got[0],got[1]))
