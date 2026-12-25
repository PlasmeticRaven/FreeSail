# ruff: noqa
"""Every ship's rules' captain's marks in a checkpoint, as read and as opened: whom does the mend touch? python marks.py <save.json|.checkpoint> ..."""
import sys, inspect
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
def m(w):
    out={}
    for i,h in (getattr(w,"hulls",None) or {"-":w}).items():
        c=getattr(h,"captain",None)
        if c is not None: out[h.ship.name]=(bool(getattr(c,"seated",0)),bool(getattr(c,"stand_in",0)),bool(getattr(c,"station_paused",0)),"commands" if c.commands else "-",sorted((n,a.agent.state) for n,a in h.agents.items()),"seat "+h.__dict__["player_seat"].station.name if h.__dict__.get("player_seat") is not None else "")
    return out
for f in sys.argv[1:]:
    f=Path(f); cp=f.with_suffix(".checkpoint")
    try:
        _,raw=replay.read_checkpoint(cp); a=m(raw)
        if f.with_suffix(".json").exists(): w,r=replay.load_report(f.with_suffix(".json"),ship_factory,replay_anyway=True); b=m(w); said=[x for x in r.words if "s captain's station" in x]; how=r.how
        else:
            from freesail.world.movement import with_no_captain_at_load as g
            said=g(raw); b=m(raw); how="read only"
        print(f.stem,how,"UNCHANGED" if a==b else "CHANGED",a,"" if a==b else ("->",b),said,flush=True)
    except Exception as e: print(f.stem,"ERROR",type(e).__name__,str(e)[:200])
