src=open(__import__('os').environ['S']+'/of/count2.py').read().split("for a,b,h,(k,f) in P[n::m]")[0]; exec(src)
refs=[l.split()[1:7] for f in __import__('glob').glob(os.environ['S']+'/of/tw2/n.*') for l in open(f) if ' REF ' in l]
from freesail.world.ground import _draught
for a,b,h,(k,f) in P:
    if [ship,bank,str(round(a,5)),str(round(b,5)),str(h),str(k)] not in refs: continue
    w=mk(ship,(a,b),h,k,f); w.run(5); g=w.ground; u=g._by_the_chart(w.position); d=_draught(w.ship); L=w.ship.hull.spec.length_waterline_m
    first=[(r,round(max(x for br in range(64) if (x:=g._by_the_chart(w.position.advanced(r*math.sin(br*math.pi/32),r*math.cos(br*math.pi/32)))) is not None)-u,2)) for r in (5,10,20,40,80,120,150,185)]
    print('REF',ship,bank,round(a,6),round(b,6),h,'short %.2f'%(d-u-w.tide_height_m),'rising',w.tide_state.rising,'| better by, at (r):',first)
