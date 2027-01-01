# ruff: noqa
"""`make <dir>` on debcf0115 (the older shape of what is held over), `open <dir>` on the new hash: by three roads, the captain's orders and the seating."""
import sys,json,tempfile,traceback,shutil
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K
d=Path(sys.argv[2])
if sys.argv[1]=="make":
    shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True); w=K.Watch(d); p=K._closed(w); world=K._opened(p,"the checkpoint"); print(p, "held over:",str(world.agents[K.OFFICER].agent.held_over)[:200]); (d/"p").write_text(str(p))
else:
    p=Path((d/"p").read_text())
    for road in ("the checkpoint","BY_TRANSCRIPT","BY_ACTS"):
        r=road
        for o in ("run","I have the deck","you may not tack ship","stand down the officer of the watch","tell the officer: do not tack ship on any account"):
            try:
                world=K._opened(p,r if road!="the checkpoint" else road); a=world.agents[K.OFFICER].agent
                if o=="run": print("##",road,"held over:",str(a.held_over)[:90],"| leaves",a.leaves_said(),a.general); world.run(60); t="ran"
                else: e=world.submit(o); t=e.kind+" "+e.text[:150]
                h=K._again(world); print("  ",o,"->",t,"| seated again holds",h.agent.has_deck,h.agent.general,h.agent.leaves_said())
            except Exception as x: print("  ",o,"RAISES",type(x).__name__,str(x)[:200], traceback.extract_tb(x.__traceback__)[-1].name)
