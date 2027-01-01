from lib import *
from freesail.world.ground import _draught
import collections
# on the ebb, N places: refused, and the nearest water within a cable where she has a foot to spare and may lie
R=random.Random(int(sys.argv[2])); C=collections.Counter(); n=0
while n<int(sys.argv[1]):
    s=R.choice(('cutter','frigate-36')); bank=R.choice(('fal','ply')); box=dict(fal=(50.135,50.165,-5.065,-5.015),ply=(50.325,50.365,-4.19,-4.10))[bank]; p=(R.uniform(*box[:2]),R.uniform(*box[2:])); h=R.choice((6,7,8,9,10,18,19,20))
    w=mk(s,p,h,0,90); w.run(2); g=w.ground
    if not g.aground or w.tide_state.rising or g.grounded.to_dict().get('rock') : continue
    u=g._by_the_chart(w.position); d=_draught(w.ship); t=w.tide_height_m
    if u is None or not 0<d-u-t<.9: continue
    n+=1; e=w.submit('tow her with the boat'); near=None
    for r in (10,15,20,30,40,60,80,120,185):
        for br in range(32):
            q_=w.position.advanced(r*math.sin(br*math.pi/16),r*math.cos(br*math.pi/16)); x=g._by_the_chart(q_)
            if near is None and x is not None and x+t>=d+.3 and g._she_may_lie(q_,d,t): near=(r,round(br*11.25),round(x+t-d,1))
    if n%5==0: print('TOT',n,dict(C)); sys.stdout.flush()
    k='refused' if e.kind=='order.rejected' else 'taken'; C[s,k,'water near' if near else 'none']+=1
    if k=='refused' and near: print(s,bank,'%.6f %.6f'%p,h,'short %.2f'%(d-u-t),'a foot to spare at',near, '' if 'no water about her now' in e.text else e.text[-120:])
print('TOT',dict(C))
