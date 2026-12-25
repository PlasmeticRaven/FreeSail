# ruff: noqa
"""Does the officer's model get the words of the load? A save of 37d opened by the new road, and with
the captain's general authority given on that real save first; what a scripted model is then shown."""
import sys
from freesail.core import replay
from freesail.world import reports
from freesail.agents import Fake, tools
from freesail.agents.model import Reply
from tests.test_checkpoint import _the_37d_save
O="officer of the watch"
for general in (False,True):
    _,w=replay.read_checkpoint(replay.checkpoint_path(_the_37d_save()))
    if general: w.submit("you may work the ship")
    reports.no_leave_at_load(w); h=w.agents[O]; seen=[]
    def look(last,turns):
        seen.append(last); return Reply()
    h.model=Fake([look],loop=True); h.start() if not h.started else None
    w.submit("tell the officer good day"); w.run(60)
    for m in seen[:1]:
        t=str(m); print("general",general,"| shown the notice:", "No leave the captain had given" in t, "| notices:",m.get("notices")); i=t.find("general authority"); print("    also shown:",t[max(0,i-150):i+230] if i>=0 else "nothing of a general authority")
    if not seen: print("general",general,"no sample; state",h.agent.words(),h.model)
