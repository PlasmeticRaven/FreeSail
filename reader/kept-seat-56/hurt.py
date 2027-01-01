# ruff: noqa
"""The first lieutenant hurt or sick by the director's order while nobody is at the watch whose deck is held over; and the same with him seated."""
import sys,tempfile
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K
import others
for order in ("aboard: hurt Mr Pearce","aboard: Mr Pearce is hurt"):
  for who in ("seated","empty"):
    w=K.Watch(Path(tempfile.mkdtemp())); world=w.g.world
    if who=="empty": world=K._opened(K._closed(w),"the checkpoint")
    e=world.world_order(order); print("==",who,order,"->",e.data.get("result"),e.text[:200])
    if e.data.get("result")!="done": break
    world.run(120)
    if who=="empty": h=K._again(world); print("    again",others.st(h),[x.text for x in world.log if "takes the station again" in x.text][-1][-110:])
    world.run(120); print("    at the end",others.st(world.agents[K.OFFICER]),[x.text[:140] for x in world.log if "Pearce" in x.text][-2:])
