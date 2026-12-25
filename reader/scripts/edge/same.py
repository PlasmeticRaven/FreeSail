# nobody holds a station: the business over days, base and commit: every drawn ship's end and every story
from lib import *
import time; days=float(sys.argv[1]); w=sea(); t=time.time()
for k in range(int(days*24)): w.run(3600)
rec=[(d.id,d.kind,d.ended,d.ended_tick,d.landed) for d in w.business.drawn]; from collections import Counter
print('days',days,'drawn',len(rec),Counter(r[2] for r in rec),'at sea',len(w.vessels.vessels),'digest',hashlib.sha1(json.dumps([rec,[(v.id,pos(v),str(v.plan)[:200],str(getattr(v,'story',''))) for v in w.vessels.vessels],[(e.tick,e.text) for e in w.log]],default=str).encode()).hexdigest()[:12],round(time.time()-t),'s')
