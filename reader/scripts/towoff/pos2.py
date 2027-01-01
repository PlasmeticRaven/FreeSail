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
for p in P: print(*p[:3],*p[3])
