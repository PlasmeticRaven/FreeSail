from lib import *
ship=sys.argv[1]; n,m=int(sys.argv[2]),int(sys.argv[3]); R=random.Random(11)
from freesail.api.session import make_world
# places that take her at some hour: sought on the chart about Falmouth, St Mawes and Plymouth
w=mk(ship,(49.9,-4.9),10,0,90); d0=w.ship.hull.spec.draught_m; P=[]
BOX=[(50.13,50.17,-5.08,-5.0),(50.03,50.06,-5.07,-5.03),(50.32,50.36,-4.18,-4.10),(50.29,50.32,-4.15,-4.0)]
while len(P)<36:
    a,b,c,d=BOX[len(P)%4]; p=Position(R.uniform(a,b),R.uniform(c,d)); x=w.chart.depth_at(p)
    if x is not None and d0-4.5<x<d0+.3: P.append((p.lat_deg,p.lon_deg,round(x,1)))
J=[(p,h,k,f) for i,p in enumerate(P) for h in [(2,5,8,11,14,17)[i%6]] for k,f in [[(0,90),(1.5,90),(4,270),(8,180)][(i//6+i)%4]]]
for p,h,k,f in J[n::m]:
    r={}
    for tow in (0,1):
        w=mk(ship,p[:2],h,k,f); w.run(5)
        if not w.ground.aground: break
        s=w.tide_state; g=grip(w); txt=''
        if tow: e=w.submit('tow her with the boat'); txt=('REFUSED ' if e.kind=='order.rejected' else '')+e.text
        else: w.run(0)
        r[tow]=run(w,420)
    if len(r)==2: print(f'{ship} {p[0]:.4f} {p[1]:.4f} chart {p[2]} {h:02d}h {"flood" if s.rising else "ebb"} wind {k} from {f} grip {g[0]} | alone off {r[0][0]} again {r[0][1]} end aground {r[0][2]} moved {r[0][3]}m | tow off {r[1][0]} again {r[1][1]} end aground {r[1][2]} moved {r[1][3]}m | {re.sub("^.*?(points|gives)","..",txt)[:150]}'); sys.stdout.flush()
