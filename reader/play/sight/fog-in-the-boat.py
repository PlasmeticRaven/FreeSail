"""Reads and prints: a pinned fog, and the captain gone to the boat, aboard a consort, and the same with the scenario's sky read off each hull."""
import sys; sys.path.insert(0,'.'); import yaml,tempfile,os
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
d=yaml.safe_load(open(sys.argv[1])); d['weather']['sky']=dict(sky='thick',weather='fog',visibility='a cable'); d['start']='1805-06-12T10:00'
f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close(); sf=load_scenario(f.name); os.unlink(f.name); w=make_scenario_world(sf); begin(w,sf)
def say(x):
    c=w.conditions; print(w.clock.tick,x,'| followed hull sees',c.visibility,c.weather,'| sails the lookout has',len([s for s in w.lookout.sightings if s.seen_as=='sail']))
say('start'); w.submit('heave to'); w.run(900); say('hove to')
e=w.submit(sys.argv[2]); print('>',sys.argv[2],e.kind,e.text[:120]); w.run(120); say('two minutes after')
for h in (getattr(w,'hulls',{}) or {}).values(): print('  hull',getattr(h,'id',None),'pinned sky in her scenario:',getattr(getattr(h,'scenario',None),'sky',None))
n=len(w.log); e=w.submit('go aboard'); print('> go aboard',e.kind,e.text[:120]); w.run(300); say('later')
