# a leak got while she is engaging: <tons an hour> [holes at 40 min]. Both ships held at it by the scenario
import os; exec(open(os.environ['S']+'/b2s/lib.py').read())
from tests.test_captain import scenario_world
rate=float(sys.argv[1]); w=scenario_world('data/scenarios/first-action.yaml'); w.run(61); c=w.vessels.find('Renard').crew
while c.captain.state!='engaging' and w.clock.tick<5000: w.run(60)
t=w.clock.tick; c.water.start_seam(rate,'a seam started below the wale'); out=[]
for i in range(int(sys.argv[2]) if len(sys.argv)>2 else 48):
    w.run(300); out.append((i*5+5,c.captain.state,round(c.water.state.tons)))
    if any(x.kind=='ship.foundered' for x in c.log): break
print('##',rate,'t/h; engaging from',t,'| founder at %.0f'%c.water.founder_t(),'| lost' if any(x.kind=='ship.foundered' for x in c.log) else '| afloat'); print('  ',out[::4],out[-1])
log(c,t,'stopping the leak \(|leak.stopped|ship.settl|ship.founder|pumps.manned|pumps.losing|strike the col|evolution.failed: |plug_shot|stop the leak|Stop the leak|The leak|ship.struck|colours',n=130,who='Renard')
