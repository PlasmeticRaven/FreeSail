from lib import *
ship=sys.argv[1]; n,m=int(sys.argv[2]),int(sys.argv[3]); R=random.Random(5)
w=mk(ship,(49.9,-4.9),10,0,90); d0=w.ship.hull.spec.draught_m; P=[]; c=w.chart
# tide through the day on the bank
T={}
for h in range(2,20): x=mk(ship,(50.145,-5.03),h,0,90); x.run(2); T[h]=(x.tide_height_m,x.tide_state.rising)
if n==0: print('draught',d0,{h:(round(a,1),'F' if b else 'E') for h,(a,b) in T.items()})
while len(P)<26:
    p=Position(R.uniform(50.135,50.165),R.uniform(-5.065,-5.015)); x=c.depth_at(p); h=R.choice(list(T))
    if x is None: continue
    sh=d0-(x+T[h][0])
    if .02<sh<1.3: P.append((p.lat_deg,p.lon_deg,h,R.choice([(0,90),(1.5,200),(3,270),(3,90),(5,300)]),sh,T[h][1]))
for a,b,h,(k,f),sh,fl in P[n::m]:
    r={}; txt=''
    for tow in (0,1):
        w=mk(ship,(a,b),h,k,f); w.run(5)
        if not w.ground.aground: r=None; break
        g=grip(w)
        if tow: e=w.submit('tow her with the boat'); txt=('REFUSED ' if e.kind=='order.rejected' else '')+re.sub("^.*?(points|waterx)","..",e.text)
        r[tow]=run(w,300)
    if r: print(f'{ship} {a:.4f} {b:.4f} {h:02d}h {"flood" if fl else "ebb"} wind {k}/{f} short {sh:.2f} grip {g[0]} | alone off {r[0][0]} again {r[0][1]} end {"AGR" if r[0][2] else "ok"} {r[0][3]}m | tow off {r[1][0]} again {r[1][1]} end {"AGR" if r[1][2] else "ok"} {r[1][3]}m | {txt[:190]}'); sys.stdout.flush()
