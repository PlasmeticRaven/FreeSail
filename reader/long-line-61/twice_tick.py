# ruff: noqa
"""The same order of the director's twice at one tick (the clock held): done, then refused; the save replayed by both roads. argv: plain | again"""
import sys,json,tempfile
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"tests"))
from test_agent_api import WEIGHTS,Game,_granted
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.orders import director_seats
t=Path(tempfile.mkdtemp()); g=Game(t); _granted(g,WEIGHTS,seats=3); w=g.world; w.consent_records_dir=str(g.records); g.driver.tick(60)
def o(x): e=w.world_order(x,"the director"); print("  ",e.data.get("result"),e.text[:200].replace("\n"," "))
if sys.argv[1]=="plain": o(f"seat: {WEIGHTS} as officer for 10 samples"); o(f"seat: {WEIGHTS} as officer for 10 samples")
else: o(f"seat: {WEIGHTS} as watcher for 5 samples via codex"); g.driver.tick(60); o("seat again: watcher"); o("seat again: watcher")
g.driver.tick(60); data=json.loads(json.dumps(w.save()))
for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
    c=replay.replay(data,ship_factory,road=road); print("  ",road,"the play's log:",c.log.digest()==w.log.digest(),"| seats the same:",director_seats(c)==director_seats(w),list(director_seats(c)))
p=t/"s.json"; w.consent_records_dir=str(g.records); s=g.driver.save("x"); c,r=replay.load_report(Path(s.data["path"]),ship_factory); print("   the load:",r.how,director_seats(c)==director_seats(w))
