# ruff: noqa
"""Saved while she lies asleep in the road for the court: by both roads and never saved. python asleep_save.py <dir>"""
import sys, shutil
from pathlib import Path
from company import start, prize
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path(sys.argv[1]); d.mkdir(exist_ok=True); p=d/"a.json"; q=d/"b.json"
w=start(50.06,-4.97,when="1805-06-12T04:00"); w.submit("steer south"); h=prize(w)
while h.awake or h.vessel.state!="in port": w.run(60)
replay.save_to_file(w,p); shutil.copy(p,q); print("saved at",w.clock.tick,"asleep",not h.awake)
def end(w):
    h=prize(w); return dict(state=h.vessel.state,awake=h.awake,done=h.vessel.done,court=h.vessel.prize.get("court_due"),jobs=[j.due_tick for j in h.dealings.jobs if j.kind=="prize_court"],at=repr((h.vessel.position.lat_deg,h.vessel.position.lon_deg)),log=w.log.digest()[:10],hers=h.log.digest()[:10])
t=w.clock.tick+5400
for f in (None,p,q):
    if f:
        w,r=replay.load_report(f,ship_factory); how=r.how
    else: how="never saved"
    w.run(t-w.clock.tick); print(how,end(w),flush=True)
