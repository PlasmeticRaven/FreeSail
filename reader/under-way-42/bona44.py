import sys,os,json,pickle; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from pathlib import Path
from freesail import units; from freesail.core import replay
from freesail.world.geo import bearing_and_distance; from freesail.world.scenarios import begin,load_scenario,make_scenario_world
sf=load_scenario(Path('data/scenarios/bona.yaml')); w=make_scenario_world(sf,seed=7); begin(w,sf); road=w.chart.feature('fort-genois-anchorage').position
off=lambda: bearing_and_distance(w.position,road)[1]/1852
ff=lambda p:(w.chart.depth_at(p) or 0)/1.8288
w.run(180000)
while off()>3.0 and w.clock.tick<230000: w.run(60)
p=replay.write_checkpoint(w,f'{S}/out44/{t}-bona3.checkpoint'); base=w.clock.tick; print(t,'three miles off at',base,flush=True)
json.dump([[e.tick,e.kind,str(e.actor),e.text] for e in w.log],open(f'{S}/out44/{t}-bona.json','w'))
print('depth at the mark by chart, fathoms',round(ff(road),1))
for call in ('none',2.0,1.6,1.4,1.28,1.1,1.0,.9,.7,'211530'):
    w=replay.read_checkpoint(p)[1]; n=len(w.log); called=None
    while w.clock.tick<base+30000:
        if called is None and call!='none' and ((call=='211530' and w.clock.tick>=211530) or (call!='211530' and off()<=call)): called=w.clock.tick; w.submit('call all hands')
        w.run(30)
        if any(e.kind in('ship.anchored','ship.aground') for e in list(w.log)[n:]): break
    w.run(1200); L=list(w.log)[n:]
    a=[e for e in L if e.kind in('ship.anchored','ship.aground')]; cs=[(e.tick,round(e.data.get('depth_m',0)/1.8288,1)) for e in L if e.kind=='sounding'][-6:]
    print(t,'called at',call,called,'|',[(e.tick,e.kind,e.text[:110],e.data.get('scope_fathoms')) for e in a],'| lies',round(off(),2),'miles off in',round(ff(w.position),1),'| casts',cs,'| held',len([e for e in L if 'hands on deck' in e.text and e.kind=='standing.held']),'| let go order',[(e.tick,e.text[:90]) for e in L if e.kind=='order.accepted' and 'let go' in e.text.lower() or 'letting go' in e.text.lower()][:2],flush=True)
