# ruff: noqa
"""Each save of a directory opened by its checkpoint: her captain's marks as saved and as opened, and what the load says. python open33.py <dir>"""
import sys
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
def m(w): return {h.ship.name:"".join(str(int(bool(getattr(h.captain,a,0)))) for a in("seated","stand_in","station_paused","commands")) for h in w.hulls.values() if h.captain}
for f in sorted(Path(sys.argv[1]).glob("*.json")):
    try:
        _,raw=replay.read_checkpoint(f.with_suffix(".checkpoint")); a=m(raw); d0=[h.log.digest() for h in raw.hulls.values()]
        w,r=replay.load_report(f,ship_factory,replay_anyway=True); b=m(w)
        print(f.stem,r.how,a,"->",b if b!=a else "same","| logs as saved",[h.log.digest() for h in w.hulls.values()]==d0,"|",[t[:260] for t in r.words if "captain" in t],flush=True)
    except Exception as e: print(f.stem,"RAISES",type(e).__name__,str(e)[:160])
