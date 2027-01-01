import os; exec(open(os.environ['S']+'/b2s/lib.py').read())
from tests.test_captain import scenario_world
seam,hrs=sys.argv[1],float(sys.argv[2]); w=scenario_world('data/scenarios/first-action.yaml'); w.run(61); e=w.vessels.find('Renard'); c=e.crew
S2=[('us',w),('Renard',c)]
if seam=='seam': [x.water.start_seam(2.0,'a seam started below the wale') for _,x in S2]
t=w.clock.tick
for i in range(int(hrs*6)):
    w.run(600)
    if i==2 and len(sys.argv)>3:
        from freesail.combat.hits import damage_of
        for k in range(int(sys.argv[3])): damage_of(c.ship).holes.append({'tick':w.clock.tick,'side':'starboard','x_m':float(k),'z_m':-.5,'diameter_m':.12,'pounder':12.0,'below':True}); print('   one shot hole under water in the Renard, engaging')
    for n,x in S2:
        hs=getattr(x.ship.extra.get('damage'),'holes',[]) or []; u=[h for h in hs if h['z_m']<.3]
        if i%3==2: print('  +%d min'%((w.clock.tick-t)//60),n,x.captain.state if x.captain else None,'holes',len(hs),'low',len(u),'open',sum(1 for h in u if h.get('plugged') is None),'tons %.1f/%.0f'%(x.water.state.tons,x.water.founder_t()))
for n,x in S2: log(x,t,'hole.plugged|plugging the shot|stopping the leak|leak.stopped|ship.settl|ship.founder|strike the col|ship.struck',n=150,who=n) if True else 0
