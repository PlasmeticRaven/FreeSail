import sys,json
from freesail.core import replay
from freesail.api.session import ship_factory
p=json.loads(open(sys.argv[1]).read()); w=replay.replay(json.loads(json.dumps(p["save"])),ship_factory,road=replay.BY_TRANSCRIPT)
a=[tuple(x) for x in p["log"]]; b=[(e.tick,e.kind,e.text) for e in w.log.all()]
for x in a:
    if x not in b: print("play only  ",x[0],x[1],x[2][:150])
for x in b:
    if x not in a: print("replay only",x[0],x[1],x[2][:150])
