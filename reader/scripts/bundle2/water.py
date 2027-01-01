import os; exec(open(os.environ['S']+'/b2s/lib.py').read()); m=sys.argv[1]
from tests.test_captain import scenario_world,INTENT
from pathlib import Path
def capt(ship,lat=49.6,lon=-5.0):
    t=Path(INTENT).read_text().replace('topsail-schooner.yaml',ship+'.yaml').replace('lat_deg: 50.1631, lon_deg: -5.0345',f'lat_deg: {lat}, lon_deg: {lon}')
    p=Path(os.environ['S'])/f'b2s/sc-{ship}-{os.getpid()}.yaml'; p.write_text(t); w=scenario_world(str(p)); p.unlink(); w.run(60); return w
PAT='leak|hole|settl|founder|pumps|well|abandon|carpenter|strike the col|boats'
def holes(w,n,z=-.5,d=.13):
    from freesail.combat.damage import damage_of
def tell(w,tag): wa=w.water; print('  ',tag,'tick',w.clock.tick,'tons %.1f of %.0f'%(wa.state.tons,wa.founder_t()),[(l.kind,round(l.t_per_h,1)) for l in wa.leaks()])
def punch(w,n):
    from freesail.combat.hits import damage_of
    k=damage_of(w.ship)
    for i in range(n): k.holes.append({'tick':w.clock.tick,'side':'starboard','x_m':float(i),'z_m':-.5,'diameter_m':.12,'plugged':None})
if m=='both':
    ship,n,first=sys.argv[2],int(sys.argv[3]),sys.argv[4]
    w=capt(ship); print('##',ship,n,'holes; before them:',first,'state',w.captain.state)
    if first=='seam': w.water.start_seam(2.0,'a seam started below the wale')
    if first=='touch': w.ship.extra['leak_m_per_h']=.0125; w.water.state.ground_rock=False  # a soft touch at two knots
    w.run(900); t=w.clock.tick; punch(w,n); tell(w,'holed')
    for h in range(10):
        w.run(1800); tell(w,f'+{(h+1)*30} min'); 
        if any(e.kind=='ship.foundered' for e in w.log): break
    log(w,t,'hole|leak|settl|founder|pumps|abandon|boats')
