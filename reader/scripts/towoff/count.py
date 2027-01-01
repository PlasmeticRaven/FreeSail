from lib import *
ship=sys.argv[1]; n,m=int(sys.argv[2]),int(sys.argv[3]); N=int(sys.argv[4]); R=random.Random(23)
w=mk(ship,(49.9,-4.9),10,0,90); d0=w.ship.hull.spec.draught_m; P=[]; c=w.chart
T={11:1.4,12:1.6,13:2.3,14:3.2,15:4.1,2:3.4,3:4.3}
while len(P)<N:
    p=Position(R.uniform(50.135,50.165),R.uniform(-5.065,-5.015)); x=c.depth_at(p); h=R.choice(list(T))
    if x is None: continue
    if .1<d0-(x+T[h])<.8: P.append((p.lat_deg,p.lon_deg,h,R.choice([(0,90),(1.5,200),(2,270),(2,90)])))
for a,b,h,(k,f) in P[n::m]:
    w=mk(ship,(a,b),h,k,f); w.run(5)
    if not w.ground.aground: continue
    e=w.submit('tow her with the boat')
    if e.kind=='order.rejected': print('RES',ship,'refused'); continue
    t=run(w,200); w=mk(ship,(a,b),h,k,f); w.run(5); al=run(w,200)
    print('RES',ship,round(a,4),round(b,4),h,k,f,'alone',al[0],'tow',t[0],'drawn',t[3],'again',al[1],t[1]); sys.stdout.flush()
