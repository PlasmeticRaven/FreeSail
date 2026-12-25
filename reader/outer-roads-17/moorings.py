import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world import chart as CH; from freesail.world.ports import load_port,port_files
from freesail.world.geo import Position as P,bearing_and_distance as BD
from freesail.world.tide import load_tide; from freesail.world import regimes as R
c=load_chart('atlantic-east'); t=load_tide()
for i,k,old in(('la-rochelle-harbour','la-rochelle',(46.1554,-1.1594)),('pennemane-road','lorient',(47.7333,-3.3476))):
    f=c.features[i]; q=f.position; p=load_port(port_files()[k],c); print('==',i,q,'depth at datum new %.1f old %.1f'%(c.depth_at(q),c.depth_at(P(*old))),'tide',[round(x,1) for x in R.tide_span(t,q)],'mark fathoms',f.depth_fathoms,'moved',[round(x) for x in BD(P(*old),q)],'| anchorage',p.anchorage.name,'%.2f nm'%(BD(q,p.anchorage.position)[1]/1852)); print('  says:',f.says); print('  in:',(p.tracks or {}).get('in'))
    print('  near:',sorted((round(BD(q,g.position)[1]),g.id,round(BD(q,g.position)[0]),g.kind) for g in c.features.values() if g.id!=i and BD(q,g.position)[1]<2500)[:9])
    print('  dangers whose reach takes it in:',[(g.id,round(BD(q,g.position)[1]),g.extent_m) for g in c.nearby(q,4000.0,CH._HAZARD_SEARCH_KINDS) if g.is_hazard and BD(q,g.position)[1]<max(float(g.extent_m),185.2)+185])
    print('  words that name it:',[ (g.id,g.says[:160]) for g in c.features.values() if g.id!=i and (f.name.lower() in (g.says or '').lower())][:5])
a=load_port(port_files()['st-malo'],c).anchorage.position
from freesail.world.geo import destination as D
print('St Malo, fathoms at low water of springs (datum + 1.5 m), from the road, by bearing and cables:')
for b in(45,56,67,78,90): print('  %03d'%b,[round((c.depth_at(D(a,b,185.2*n))+1.5)/1.8288,1) for n in(.5,1,1.5,2,2.5,3)])
