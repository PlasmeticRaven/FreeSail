# ground11.py TREE SEED: every grounding, floating, anchoring of Bona to 306,000 s, and where she lies each hour from 200,000
import sys,os; S='SCRATCH'; os.chdir(f'{S}/{sys.argv[1]}'); sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import bearing_and_distance as bd
sf=load_scenario('data/scenarios/bona.yaml'); w=make_scenario_world(sf,seed=int(sys.argv[2])); begin(w,sf); road=w.chart.feature('fort-genois-anchorage').position
w.run(240000)
while w.clock.tick<306000:
    print(w.clock.tick,'%.4f %.4f'%(w.position.lat_deg,w.position.lon_deg),'off road %.2f'%(bd(w.position,road)[1]/1852),'kn %.1f'%(w.ship.dyn.u*1.944),'depth',w.chart.depth_at(w.position),flush=True); w.run(3600)
for e in w.log:
    if e.kind.startswith('ship.aground') or 'aground' in e.kind or 'afloat' in e.kind or e.kind in('ship.anchored','ground.master','ship.floated','ship.refloated','ship.bumped'): print(e.tick,e.kind,e.text[:170])
