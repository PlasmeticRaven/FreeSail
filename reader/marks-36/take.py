# ruff: noqa
"""Each of those opened here; then each checkpoint beside another's save. python take.py <dir>"""
import sys, shutil, tempfile
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path(sys.argv[1]); t=Path(tempfile.mkdtemp())
def op(js,cp):
    p=t/"x.json"; shutil.copy(js,p); shutil.copy(cp,p.with_suffix(".checkpoint"))
    try:
        w,r=replay.load_report(p,ship_factory,replay_anyway=True); x=next((h for h in w.hulls.values() if h.ship.name=="X"),None)
        return w,r,f"{r.how:10} {type(w).__name__} tick {w.clock.tick} ours {w.first_hull.log.digest()[:8]} hers {x.log.digest()[:8] if x else None} {[(k,a.agent.state) for h in w.hulls.values() for k,a in h.agents.items()]} | {str(r.checkpoint)[:170]}"
    except Exception as e: return None,None,f"RAISES {type(e).__name__}: {str(e)[:200]}"
for n in "abcd": print(n,op(d/f"{n}.json",d/f"{n}.checkpoint")[2],flush=True)
for js,cp in ("ab","ba","ac","ca","ad","da"): print(f"save {js}, checkpoint {cp}:",op(d/f"{js}.json",d/f"{cp}.checkpoint")[2],flush=True)
