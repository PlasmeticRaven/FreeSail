# bona9.py TREE SEED CALL: Bona whole from the start on the mended book: every grounding and anchoring, wears and stays off the cape, the orders and casts of the anchoring, and an hour on her anchor
import sys,os; S='SCRATCH'; t,seed,call=sys.argv[1],int(sys.argv[2]),sys.argv[3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import bearing_and_distance as bd
sf=load_scenario('data/scenarios/bona.yaml'); w=make_scenario_world(sf,seed=seed); begin(w,sf); road=w.chart.feature('fort-genois-anchorage').position
w.run(150000); c=None; end=None
while w.clock.tick<300000:
    w.run(60); off=bd(w.position,road)[1]/1852
    if c is None and off<1.6:
        c=w.clock.tick
        if call=='1': w.submit('call all hands')
    if w.clock.tick%600==0 and any(e.kind in('ship.anchored','ship.aground') and e.tick>150000 for e in w.log): break
w.run(3600)
G=[(e.tick,e.kind,e.text[:60]) for e in w.log if e.kind in('ship.anchored','ship.aground') and e.tick>1000]; C=[(e.tick,e.text[:26]) for e in w.log if e.kind=='sounding' and e.tick>(c or 0)][:12]
o=[e.tick for e in w.log if e.kind=='order.accepted' and "'at the anchorage'" in e.text]
print(t,seed,call,'mile.6 at',c,G,'| off road %.2f'%(bd(w.position,road)[1]/1852),'| lies in',w.chart.depth_at(w.position),'| turns after 150000',sum(e.kind in('ship.wore','ship.tacked','ship.missed_stays') and e.tick>150000 for e in w.log),'| ordered',o,C,flush=True)
