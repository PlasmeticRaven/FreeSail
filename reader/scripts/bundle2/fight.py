import os; exec(open(os.environ['S']+'/b2s/lib.py').read())
from tests.test_captain import scenario_world
seam=sys.argv[1]; w=sea(FR,sky=None) if False else sea(FR)
e=put(w,'corvette','france',at(w,80,.5),'bound for Falmouth',intent='cruise for prizes off the Lizard within 10 miles',name='Renard'); w.run(61); c=e.crew
if seam=='seam': c.water.start_seam(2.0,'a seam started below the wale')
if seam=='touch': c.ship.extra['leak_m_per_h']=.0125
t=w.clock.tick; w.submit('beat to quarters'); w.submit('clear for action'); w.submit('cast loose the guns'); w.submit('load with round shot'); w.run(600)
q(w,'engage the corvette','aim at the hull','fire as you bear',n=160)
H=lambda: [h for h in (getattr(c.ship.extra.get('damage'),'holes',[]) or [])]
for i in range(20):
    w.run(600); hs=H(); under=[h for h in hs if h['z_m']<0]
    print('  +%d min'%((w.clock.tick-t)//60),c.captain.state,'holes',len(hs),'under',len(under),'open',sum(1 for h in under if h.get('plugged') is None),'tons %.0f/%.0f'%(c.water.state.tons,c.water.founder_t()),'nm %.2f'%(bearing_and_distance(w.position,c.position)[1]/1852))
    if any(x.kind=='ship.foundered' for x in c.log): break
log(c,t,'hole.plug|plugging|stop.*leak|leak.st|settl|founder|abandon|strike|struck',n=170,who='Renard')
