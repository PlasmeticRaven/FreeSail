import sys,os,math; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import regimes as R; from freesail.world.geo import Position as P,destination as D,bearing_and_distance as BD
w=make_world(7,'data/ships/cutter.yaml',Scenario(start_time=datetime(1805,6,12,5,0),wind_from_deg=315.,wind_speed_kn=12.,position={"lat_deg":50.20,"lon_deg":-3.40},region='channel-west',ports=["dartmouth"],nation="britain"))
p=w.ports.ports['dartmouth']; c=w.chart; T=p.tracks; print({k:len(v) for k,v in T.items()} if isinstance(T,dict) else T)
def pos(x):
    if isinstance(x,str) and x in fe: return fe[x].position
    if isinstance(x,str): t=x.split(); return P(float(t[0])+float(t[1])/60,-float(t[3])-float(t[4])/60)
    return getattr(x,'position',x) if not isinstance(x,tuple) else P(*x[:2])
FE=0
fe={f.id:f for f in (c.features.values() if isinstance(c.features,dict) else c.features) if 50.32<f.position.lat_deg<50.36 and -3.60<f.position.lon_deg<-3.52}
for i,f in fe.items(): print('  feature',i,f.kind,f.position.lat_deg,f.position.lon_deg,'bearing/dist from Range mark',[round(x) for x in BD(p.outer_road.position,f.position)],'chart depth there',round(c.depth_at(f.position) or -99,1),'reach',getattr(f,'radius_m',None))
for k,v in (T.items() if isinstance(T,dict) else []):
    q=[pos(x) for x in v]; q=([p.anchorage.position]+q) if k=='to_sea' else q
    for a,b in zip(q,q[1:]):
        d,at=c.least_depth_along(a,b); near=min(((min(BD(D(a,BD(a,b)[0],s*BD(a,b)[1]/40),f.position)[1] for s in range(41)),i) for i,f in fe.items() if f.kind in('rock','ledge','shoal','reef','sand')),default=None)
        wide=min((c.depth_at(D(D(a,BD(a,b)[0],s*BD(a,b)[1]/40),(BD(a,b)[0]+o)%360,m)) or -9) for s in range(41) for o in(90,270) for m in(25,50))
        print(k,'%.4f %.4f -> %.4f %.4f'%(a.lat_deg,a.lon_deg,b.lat_deg,b.lon_deg),'least %.2f at %.4f %.4f'%(d,at.lat_deg,at.lon_deg),'| least within 50 m either side %.1f'%wide,'| nearest rock',near and (round(near[0]),near[1]))
# Imray's three facts
bp=P(50.3355,-3.5632); B=fe['the-blackstone-dartmouth'].position; H=fe['the-homestone'].position; K=[f for i,f in fe.items() if 'kingswear' in i][0].position
var=21.5; C=lambda a,b:(round((BD(a,b)[0]+var)%360,1),round(BD(a,b)[1]))
print('compass (var 21.5 W): Homestone->Blackstone',C(H,B),' Homestone->Kingswear Castle',C(H,K),'NE by N is 33.75; 4 cables 741 (or 731)'); print('Blackstone Point as laid = Blackstone back along N by W 3/4 W, a cable:',D(B,(180+ (180-11.25-8.4375) -var)%360,185))

# the Checkstone: on the leading line (Battery and Kingswear points touching), outermost of the rocks off Battery Point
KP=P(50.3479,-3.5738); BP=P(50.3416,-3.5650); b,dd=BD(KP,BP); print('line of the two points, true',round((b+180)%360,1),'by Imray N by W 3/4 W less 21.5 =',round(360-19.7-21.5,1))
for m in range(0,601,50): q=D(BP,b,m); print('  %3d m outside Battery Point on that line, depth at the datum'%m,round(c.depth_at(q),1),'100 m to the west of it',round(c.depth_at(D(q,270,100)),1),'%.4f %.4f'%(q.lat_deg,q.lon_deg))
