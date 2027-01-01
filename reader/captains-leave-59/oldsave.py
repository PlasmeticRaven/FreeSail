# ruff: noqa
"""(vi) `make <dir>` on ce3d50fe6: "you may send for him" allowed (or not), the captain in the sick berth or the cabin; `open <dir>` on the hash, by the checkpoint and by the replay."""
import sys,json,shutil
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.core import replay
from freesail.api.session import ship_factory
from tests.test_knowledge import _officer_seated,world_at
d=Path(sys.argv[2]); C=[(l,p) for l in (True,False) for p in ("go to the sick berth","go below","")]
def may(w): return {o:(tools.judge(w,OFFICER,o)[1] or "ALLOWED")[:150] for o in ("send for Mr Harvey","send for the carpenter")}
if sys.argv[1]=="make":
    shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True)
    for i,(leave,place) in enumerate(C):
        w=world_at(); _officer_seated(w); w.run(5); x=w.submit("you may send for him").text if leave else ""
        if place: w.submit(place)
        w.run(120); replay.save_to_file(w,d/f"{i}.json"); print(i,leave,place,"|",x[-90:],"| command:",[e.text for e in w.log if e.kind=="ship.command_devolved"],may(w)["send for Mr Harvey"][:60])
else:
    for i,(leave,place) in enumerate(C):
        for cp in (True,False):
            try:
                if cp: w,r=replay.load_report(d/f"{i}.json",ship_factory); how=r.how
                else: w=replay.replay(json.loads((d/f"{i}.json").read_text()),ship_factory,road=replay.BY_ACTS); how="acts"
                a=w.agents[OFFICER].agent; w.run(60); print(i,"leave" if leave else "no leave",place or "on deck",how,"| stands",[x[1] for x in a.leaves or ()],"| command:",[e.text[:70] for e in w.log if e.kind.startswith("ship.command")],"|",may(w))
            except Exception as x: print(i,how,type(x).__name__,str(x)[:200])
