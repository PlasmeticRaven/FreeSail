# the thirteen excepted: the water at the mark and about it, and the nearest place where a merchant brig floats on her whole circle, with its depth
import sys,os,yaml; sys.path.insert(0,os.getcwd())
from freesail.world import regimes as R
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files; from freesail.world.tide import load_tide
from freesail.world.geo import destination as D
c=load_chart('atlantic-east'); t=load_tide(); f=R.figures_of_file('data/ships/merchant-brig.yaml')
for k in 'arrecife djidjelli ustica genoa palermo palma oporto paimboeuf poole collo morlaix san-sebastian-de-la-gomera santa-cruz-de-tenerife'.split():
    p=load_port(port_files()[k],c); m=p.anchorage.position; g=c.feature(p.anchorage.feature_id)
    dry=[(b,r) for r in range(10,400,10) for b in range(0,360,15) if (c.depth_at(D(m,b,r)) or -1)<=0][:1]
    near=[]
    for r in range(0,1500,50):
        for b in range(0,360,15):
            q=D(m,b,r); d=c.depth_at(q)
            if d and d>5 and R.floats_on_her_circle(c,t,q,f): near.append((r,b,round(d/1.8288,1)))
        if near: break
    print('##',k,'figure',g.depth_fathoms,'fm; chart %.1f fm'%(c.depth_at(m)/1.8288),'low',round(R.tide_span(t,m)[0],1),'| nearest dry',dry,'| clear for a brig',near[:3],'|',g.name); print('    ',str(g.source)[:420]); print('     FIX',str(getattr(g,'fix','') or '')[:300])
