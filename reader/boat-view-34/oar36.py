# oar36.py : what the ship's deck is served of her own launch pulling away, by day, by dusk, by night, and in fog
import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api import viewer_ships as V, queries
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
import dataclasses
def go(name,start=None,sky=None,pull='pull south',hours=1.6):
    sf=load_scenario('data/scenarios/lesson-falmouth.yaml')
    if start: sf.scenario.start_time=start
    if sky: sf.scenario.sky=sky
    w=make_scenario_world(sf); begin(w,sf); w.run(600); w.submit('heave to'); w.run(240); ship=w.own
    w.submit('go to the launch'); w.run(30); boat=w.own; w.submit('out oars'); w.submit('give way'); print('##',name,w.daylight,w.submit(pull).text[:80])
    last=None
    for k in range(int(hours*60)):
        w.run(60)
        with w.as_hull(ship):
            L=V.ships(w,12); it=[i for i in (w.readings['strangers'] or {}).get('items',[])]
        o=[(round(s['range_m']),s['made_out'],s.get('name'),s['snap'].get('oars')) for s in L if s['length_m']<15]
        cur=(bool(o),o and o[0][1],o and str(o[0][3]))
        from freesail.world.geo import bearing_and_distance
        d=round(bearing_and_distance(ship.position,boat.position)[1])
        if cur!=last or k%15==0: print('  ',k+1,'min',d,'m',o[:1],[ (i.get('known') or i.get('words') or '')[:40] for i in it][:2] if o else 'not in sight')
        last=cur
go('fog',sky={"sky":"thick","weather":"fog","visibility":"a cable"},hours=.3); go('night',start=datetime(1805,6,12,23,0),hours=.5)
