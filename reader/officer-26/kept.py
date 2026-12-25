# ruff: noqa
"""Every checkpoint kept in the repository, opened: whose leave there was, what stands, what is said."""
import subprocess, time
from freesail.core import replay
from freesail.world import reports
for p in subprocess.check_output(["git","ls-files"],text=True).split("\n"):
    if not p.endswith(".checkpoint"): continue
    try: _,w=replay.read_checkpoint(p)
    except Exception as e: print(p.split("/")[-1],"cannot be read:",type(e).__name__,str(e)[:80]); continue
    held=[h for x in w.hulls.values() for h in x.agents.values()]; was={h.station.name:(len(h.agent.told),[g.said() for g in h.agent.grants],dict(h.agent.allowances),h.agent.released,len([e for e in w.log if e.kind=="agent.told"])) for h in held}
    t=time.time()
    try: said=reports.heard_at_load(w)
    except Exception as e: said="RAISES "+repr(e)
    print(p.split("/")[-2][-22:]+"/"+p.split("/")[-1][:34],"|",was,"->",{h.station.name:h.agent.leaves_said() for h in held},said,round(time.time()-t,2),"s")
