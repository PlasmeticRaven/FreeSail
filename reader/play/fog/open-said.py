"""Reads and prints. open-save.py SAVE checkpoint|transcript|acts TICKS: a save opened by a road, its digest, then played on."""
import sys,json,gzip,shutil,tempfile; sys.path.insert(0,'.'); from pathlib import Path
from freesail.core import replay; from freesail.api.session import ship_factory
p,road,n=Path(sys.argv[1]),sys.argv[2],int(sys.argv[3])
if road=='checkpoint': w,rep=replay.load_report(p,ship_factory); how=rep.how
else: w=replay.replay(json.loads((gzip.open if p.suffix=='.gz' else open)(p,'rt',encoding='utf-8').read()),ship_factory,road=dict(transcript=replay.BY_TRANSCRIPT,acts=replay.BY_ACTS)[road]); how=road
if road=="checkpoint": print("   LOAD SAYS:",getattr(rep,"words",None) if not callable(getattr(rep,"words",None)) else rep.words())
print(p.name,how,'tick',w.clock.tick,'log',len(w.log),'digest',w.log.digest()[:20],end=' ')
if n: w.run(n); print('| played on to',w.clock.tick,'log',len(w.log),'digest',w.log.digest()[:20],end=' ')
seen=[(v.id,[(s['id'],s['estimate_m']) for s in w.vessels.strangers_of(w,v,set())]) for v in w.vessels.vessels if not v.done]
import hashlib; print('| eyes',hashlib.sha256(repr(seen).encode()).hexdigest()[:12])
