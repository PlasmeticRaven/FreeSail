import sys,json
from freesail.core import replay as R
from freesail.api import session as Se
f=sys.argv[1]; data=json.load(open(f)); old=json.load(open(f+".log"))
import inspect
fac=next((getattr(Se,n) for n in ("ship_factory","ship_from_ref","make_ship") if hasattr(Se,n)),None)
rep=R.check_replay(data,f,True)
print("same build",getattr(rep,"same_build",None))
w=R.replay(data,fac)
new=[[e.tick,e.kind,e.severity.value,e.text] for e in w.log]
print("replayed to",w.clock.tick,"of",data["end_tick"],"lines",len(new),"was",len(old))
a={tuple(x) for x in old}; b={tuple(x) for x in new}
print(" gone",[x for x in old if tuple(x) not in b][:6]); print(" new",[x for x in new if tuple(x) not in a][:8])
try:
    h,c=R.read_checkpoint(f+".checkpoint"); t=c.clock.tick; [c.tick() for _ in range(600)]; print("checkpoint read at",t,"sails on to",c.clock.tick,"place at",c.position)
    from freesail.api import queries; s=queries.snapshot(c); print(" snapshot ok, sun",s["sun"],"ships",len(s["ships"]))
except Exception as e: import traceback; traceback.print_exc()
