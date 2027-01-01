from lib import *
# my own count: each place alone and towed. count2.py <ship> <n> <m> <N> <bank: fal|ply> <seed>
ship=sys.argv[1]; n,m=int(sys.argv[2]),int(sys.argv[3]); N=int(sys.argv[4]); bank=sys.argv[5]; R=random.Random(int(sys.argv[6]))
BOX=dict(fal=(50.135,50.165,-5.065,-5.015),ply=(50.325,50.365,-4.19,-4.10))[bank]
w=mk(ship,(49.9,-4.9),10,0,90); d0=w.ship.hull.spec.draught_m; c=w.chart; P=[]
if bank=='fal': T={11:1.4,12:1.6,13:2.3,14:3.2,15:4.1,2:3.4,3:4.3}
else:
    T={}
    for h in range(2,20):
        x=mk(ship,(50.33,-4.15),h,0,90); x.run(2)
        if x.tide_state.rising and h not in (4,16,17): T[h]=x.tide_height_m
while len(P)<N:
    p=Position(R.uniform(*BOX[:2]),R.uniform(*BOX[2:])); x=c.depth_at(p); h=R.choice(list(T))
    if x is None: continue
    if .1<d0-(x+T[h])<.8: P.append((p.lat_deg,p.lon_deg,h,R.choice([(0,90),(1.5,200),(2,270),(2,90)])))
def best(w):
    g=w.ground; L=w.ship.hull.spec.length_waterline_m; here=c.depth_at(w.position); o=[]
    for r in (.25,.5,1,2,4):
        ds=[c.depth_at(w.position.advanced(r*L*math.sin(b*math.pi/16),r*L*math.cos(b*math.pi/16))) for b in range(32)]; o.append(round(max([x for x in ds if x is not None] or [0])-(here or 0),1))
    return o
for a,b,h,(k,f) in P[n::m]:
    w=mk(ship,(a,b),h,k,f); w.run(5)
    if not w.ground.aground: continue
    bb=best(w); e=w.submit('tow her with the boat'); ref=e.kind=='order.rejected'; t=run(w,200); w=mk(ship,(a,b),h,k,f); w.run(5); al=run(w,200)
    print('RES',ship,bank,round(a,5),round(b,5),h,k,f,'alone',al[0],'tow',t[0],'REF' if ref else 'ok','endA',al[2],'endT',t[2],'again',al[1],t[1],'deeper by',bb,'|',e.text[-190:] if ref else ''); sys.stdout.flush()
