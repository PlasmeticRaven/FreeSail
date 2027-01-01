from lib import *
from freesail.world.ground import _draught
for s,a,b,h in (('cutter',50.15409,-5.04701,20),('cutter',50.16063,-5.05572,20),('cutter',50.15955,-5.02801,9),('frigate-36',50.35149,-4.16525,10),('cutter',50.14284,-5.0328,7),('frigate-36',50.33838,-4.1749,20),('cutter',50.14104,-5.03363,6)):
  for k in (0,3):
    w=mk(s,(a,b),h,k,90); w.run(5); g=w.ground; 
    if not g.aground: print('afloat',s,a,k); continue
    st=w.tide_state; sp=[x.text for x in w.log if x.kind=='ship.aground'][-1:]
    print('##',s,a,b,h,'wind',k,'rising',st.rising,'slack',st.slack,'grip',grip(w),sp[0][:130] if sp else '')
    d=_draught(w.ship); t=w.tide_height_m; row=[]
    for r in (5,10,20,40,80,160):
        xs=[(g._by_the_chart(p:=w.position.advanced(r*math.sin(br*math.pi/16),r*math.cos(br*math.pi/16))),br,p) for br in range(32)]; xs=[x for x in xs if x[0] is not None]
        m=max(xs,key=lambda x:x[0]); row.append((r,round(m[0]+t-d,2),round(m[1]*11.25),g._she_may_lie(m[2],d,t)))
    print('   best clear of her keel (r, m over her draught, bearing, she may lie there):',row,'dangers near',[getattr(x,'name',x.__class__.__name__) for x in g._dangers_near()][:3]); q(w,'tow her with the boat',n=250)
