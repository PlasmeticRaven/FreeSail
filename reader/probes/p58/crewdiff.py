"""Where another ship's log parts by the transcript from the acts. SAVE.play"""
import sys,json
from freesail.core import replay
from freesail.api.session import ship_factory
p=json.loads(open(sys.argv[1]).read()); L=[]
for r in (replay.BY_ACTS,replay.BY_TRANSCRIPT):
    w=replay.replay(json.loads(json.dumps(p["save"])),ship_factory,road=r); L.append([(e.tick,e.kind,str(e.severity),e.text) for v in w.vessels.vessels if v.crew is not None for e in v.crew.log.all()])
print(len(L[0]),len(L[1]))
for a,b in zip(*L):
    if a!=b: print("acts",a,"\ntranscript",b)
