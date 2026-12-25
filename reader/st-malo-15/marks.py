# the mark, the anchorage and the water at St Malo; three other ports; reads and prints only
import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.tide import load_tide; from freesail.world import regimes as R
from freesail.world.geo import Position as P,destination as D,bearing_and_distance as BD
c=load_chart('atlantic-east'); t=load_tide(); F=c.features; pf=port_files()
p=load_port(pf['st-malo'],c); a=p.anchorage.position; f=F['st-malo-road']
print('mark',f.position.lat_deg,f.position.lon_deg,'anchorage',a.lat_deg,a.lon_deg,'apart %.0f m'%BD(a,f.position)[1],'depth at the datum %.2f'%c.depth_at(a),'= fathoms at Bellin low water %.2f'%((c.depth_at(a)+1.5)/1.8288),'file says',p.anchorage.depth_m,'span',[round(x,2) for x in R.tide_span(t,a)])
for i in ('pierre-de-rance','st-malo','st-malo-church'):
    if i in F: print('  ',i,[round(x) for x in BD(a,F[i].position)])
for h in ('merchant-brig','corvette-20','frigate-36','sixty-four','seventy-four'):
    g=R.figures_of_file(f'data/ships/{h}.yaml'); d,at=R.on_her_circle(c,t,a,g)[:2]; print('  ',h,'draught %.2f'%g.draught_m,'least under her on her swing at the lowest %.2f'%d,'at',[round(x) for x in BD(a,at)],R.floats_on_her_circle(c,t,a,g))
print('fathoms at low water of springs about the anchorage (100 m each; right is east; up is north)')
for y in range(500,-501,-100): print('%5d'%y,' '.join('%5.1f'%(((c.depth_at(D(D(a,90 if x>=0 else 270,abs(x)),0 if y>=0 else 180,abs(y))) or 0)+1.5)/1.8288) for x in range(-600,701,100)))
for k in [x for x in sys.argv[1:] if x in pf]:
    q=load_port(pf[k],c); s=q.anchorage; m=F.get(s.feature_id) ; print('==',k,'|',s.name,'|',s.feature_id,round(s.position.lat_deg,4),round(s.position.lon_deg,4),'%.0f m apart'%BD(s.position,m.position)[1],'depth at datum %.1f'%c.depth_at(s.position),'file fathoms',s.depth_m and round(s.depth_m/1.8288,1),'mark fathoms',m.depth_fathoms); print('   source:',str(getattr(m,'source',''))[:700]); print('   says:',str(getattr(m,'says',''))[:300])
