# the least of it: an observed world that follows a ship, saved and loaded, own build's
import json,sys,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
q=pathlib.Path(sys.argv[1]); sf=load_scenario("data/scenarios/the-channel-observed.yaml"); w=make_scenario_world(sf); begin(w,sf)
w.run(3); w.follow('Two Brothers'); w.run(5); q.write_text(json.dumps(w.save())); g,rep=replay.load_report(q,ship_factory)
print('followed',g.followed,'log same',[(e.tick,e.text) for e in g.log.all()]==[(e.tick,e.text) for e in w.log.all()],*[x[:420] for x in rep.words],sep='\n  ')
