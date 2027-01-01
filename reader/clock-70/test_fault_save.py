# ruff: noqa
"""A fault in a tick while a last word is awaited; the word had; the game saved then, and opened."""
import sys; from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent)]
from test_clock import *  # noqa
for n in ("test_owner","test_fault","test_other_things","test_replaced"): globals().pop(n)
def test_it(tmp_path):
    u=Under(tmp_path); d=u.g.driver; w=u.g.world; d.tick(61); u.direct(); m=pytest.MonkeyPatch(); strike(u,"in a tick, run by hand",m); n=len(w.log); word(u)
    print("\n  lines written after the broken second",[e.text[:90] for e in list(w.log)[n:]],"released",u.h.agent.released,u.h.agent.released_reason[:80]); s=d.save("x"); print("  ",s.kind,s.text[:200])
    for road in ("load",replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            c,r=replay.load_report(Path(s.data["path"]),ship_factory) if road=="load" else (replay.replay(replay.load_file(Path(s.data["path"])),ship_factory,road=road),None); c.run(5); print("  ",road,r and r.how,"tick",c.clock.tick,"released",c.agents[OFFICER].agent.released,"seats",list(director_seats(c)),[x[:120] for x in (r.words if r else [])])
        except Exception as e: print("  ",road,type(e).__name__,str(e)[:200])
