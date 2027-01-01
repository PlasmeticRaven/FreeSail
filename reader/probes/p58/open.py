"""V49: a save opened with its checkpoint put aside, as an older build's or a copied save is: what road, does the log agree, what is said."""
import sys,json,shutil,tempfile
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
for n in sys.argv[2:]:
    f=next(Path(sys.argv[1]).glob(n+"_*.json")); p=json.loads(f.with_suffix(".play").read_text()); d=Path(tempfile.mkdtemp())/f.name; shutil.copy(f,d)
    for road in (None,replay.BY_ACTS):
        try:
            g,r=replay.load_report(d,ship_factory,**({"road":road} if road else {})); print(f.stem,"| asked",road,"| opened by",r.how,getattr(r,"road",""),"|","agrees" if g.log.digest()==p["digest"] else "PARTS","| seated:",[k for k,h in g.agents.items() if not h.agent.released],"| said",[x[:330] for x in r.words],flush=True)
        except Exception as e: print(f.stem,road,type(e).__name__,str(e)[:200])
