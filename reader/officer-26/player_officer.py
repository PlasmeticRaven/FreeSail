# ruff: noqa
"""The scenes of officer_scenes.py with the PLAYER at the officer's station, and a model captain's
answer to him. make / load <dir>."""
import sys, shutil
from pathlib import Path
import officer_scenes as X
from freesail.agents.seat import seat_player
from freesail.agents.harness import holder_of
from freesail.agents.agent import captain
from freesail.agents.model import Reply
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import reports
real=X.seat
X.seat=lambda w,make,act,**k: seat_player(w,"officer",door="browser") if getattr(make,"__name__","")=="officer" else real(w,make,act,**k)
def st(w):
    a=holder_of(w,X.O).agent
    return [x[1] for x in reports.leaves_of(w.ship,a)] if hasattr(reports,"leaves_of") else (list(a.told),[g.said() for g in a.grants])
def answered():
    from tests.test_knowledge import world_at
    w=world_at(); s=seat_player(w,"officer",door="browser"); w.submit("you may tack ship"); w.run(5)
    def cap(last,turns):
        if "tool_results" in last or not w.agents["captain"].agent.question: return Reply()
        return Reply(calls=(X.call("answer",text="No, do not tack ship"),))
    real(w,lambda p,**k: captain(p,3600,**k),cap); w.run(5); s.submit("ask the captain whether I may tack ship")
    for _ in range(80):
        w.run(10)
        if [e for e in w.log if e.kind=="agent.said" and (e.data or {}).get("to")]: break
    w.run(5); return w
what,d=sys.argv[1:]; d=Path(d); d.mkdir(exist_ok=True)
for n in ("m1a","m1f","m2a","m2c","mix1","mix2","so1","so2","plain","answered"):
    p=d/f"{n}.json"
    try:
        if what=="make":
            w=answered() if n=="answered" else X.play(n)[0]; replay.save_to_file(w,p); print(n,st(w))
        else:
            w,r=replay.load_report(p,ship_factory); q=d/f"{n}-r.json"; shutil.copy(p,q); v,rr=replay.load_report(q,ship_factory,replay_anyway=True)
            print(n,"same" if st(w)==st(v) else "DIFFER",r.how,st(w),rr.how,st(v),[x.split("has lapsed: ")[1][:30] for x in r.words if "lapsed" in x])
    except Exception as e: print(n,"ERROR",type(e).__name__,str(e)[:200])
