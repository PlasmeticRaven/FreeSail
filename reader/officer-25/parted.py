# ruff: noqa
"""After a leave has lapsed at a load by checkpoint, the officer's order is refused; the game is saved
here and opened by replay, which hears the leave that the checkpoint did not."""
import sys, shutil
from pathlib import Path
from freesail.core import replay
from freesail.agents import tools
from freesail.api.session import ship_factory
from officer_scenes import O, stands
d=Path(sys.argv[1])
for n in ("m2b","m2d"):
    w,_=replay.load_report(d/f"{n}.json",ship_factory)
    h=w.agents[O]; h.model.script=[None]; order="set the royals" if n=="m2d" else "fill away"
    done=[]
    class Once:
        def __call__(s,last,turns):
            from freesail.agents import call; from freesail.agents.model import Reply
            if "tool_results" in last: done.append(str(last["tool_results"])[:200]); return Reply()
            return Reply(calls=(call("submit_order",text=order),)) if not done else Reply(calls=(call("stand_by",until="a glass"),))
    from freesail.agents import Fake
    h.model=Fake([Once()],loop=True); w.submit("tell the officer good day")
    w.run(330); print(n,"officer:",done[:1])
    p=d/f"parted_{n}.json"; replay.save_to_file(w,p); q=d/f"parted_{n}-r.json"; shutil.copy(p,q)
    v,r=replay.load_report(q,ship_factory,replay_anyway=True)
    print("   ",r.how,r.road,"digest same",v.log.digest()==w.log.digest(),stands(w),stands(v)); print("   ",[x[:200] for x in r.words][-3:])
