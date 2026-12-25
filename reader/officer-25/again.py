# ruff: noqa
"""An older save opened, run on, saved here and opened again by both roads; and a hearing that fails."""
import sys, shutil
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import reports
from officer_scenes import O, stands
d=Path(sys.argv[1])
for n in ("m2a","plain","so2"):
    w,r=replay.load_report(d/f"{n}.json",ship_factory); w.run(30)
    c=sum("lapsed" in x for x in w.agents[O].agent.notices); p=d/f"again_{n}.json"; replay.save_to_file(w,p)
    v,s=replay.load_report(p,ship_factory)
    print(n,"first load said",sum("lapsed" in x for x in r.words),"notices",c,"| second said",sum("lapsed" in x for x in s.words),"notices",sum("lapsed" in x for x in v.agents[O].agent.notices),stands(w),stands(v),"digest",w.log.digest()==v.log.digest())
    q=d/f"again_{n}-r.json"; shutil.copy(p,q)
    try: replay.load_report(q,ship_factory); print("   replay without the flag: taken")
    except replay.ReplayRefused as e: print("   replay without the flag: refused")
_,w=replay.read_checkpoint(d/"plain.checkpoint")
for v,words in (("take a fix","for the watch"),("shape a course","for Nowhere"),("set","the moonrakers"),("gone verb","x")):
    a=w.agents[O].agent; a.leaves=None; a.bidden=None; a.allowances={v:words}
    try: print(v,words,"->",reports.heard_at_load(w), stands(w))
    except Exception as e: print(v,words,"RAISES",type(e).__name__,str(e)[:120])
def broken(world): raise ValueError("planted")
reports.heard_at_load=broken
try: print("a failing hearing:",replay.load_report(d/"plain.json",ship_factory)[1].how)
except Exception as e: print("a failing hearing: the load ends in",type(e).__name__)
