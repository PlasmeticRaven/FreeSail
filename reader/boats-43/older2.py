# ruff: noqa
"""As older.py, the captain's journal and an order taken in the boat given in its own turns. python older2.py make|open <file>"""
import sys, json, tempfile, shutil
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call
from freesail.agents.agent import captain
from freesail.world import boats as B
from tests import test_boat_command as C
f=Path(sys.argv[2])
if sys.argv[1]=="make":
    w=C._made(); x=C.nancy(w); todo=[[call("submit_order",text="go to the boat")],[call("journal",note="Cold in the boat.")],[call("submit_order",text="look round")],[call("submit_order",text="take a bearing of the frigate")]]
    def act(l,t):
        if "tool_results" in l: return Reply()
        return Reply(calls=todo.pop(0)) if todo else Reply()
    h=Harness(x,captain(SamplingPolicy.in_lockstep(10,"notable","urgent"),world=x),Fake([act],loop=True),save=lambda *_:None); h.model_name,h.door="the fake","runner"; h.start(); w.run(90); f.parent.mkdir(exist_ok=True); replay.save_to_file(w,f)
    print("acts there:",[[k for k in e if k in("order","line","note")] for e in json.loads(f.read_text())["station_acts"] if "boat" in str(e.get("station"))])
def show(g): 
    b=B.manned_hull(g,g.vessels.find("Nancy").crew); return len(b.log),[e.text[:70] for e in b.log if e.kind.startswith(("order","agent","query","bear"))],{k[-24:]:[e.text for e in j.entries if e.kind=="note"] for h in g.hulls.values() for k,j in (h.__dict__.get("agent_journals") or {}).items()}
if sys.argv[1]=="make": print("played",show(w))
for road in("checkpoint","transcript","acts"):
    q=Path(tempfile.mkdtemp())/"g.json"; d=json.loads(f.read_text())
    if road=="acts": d|={"build":{"name":"another","rules":"0"*16},"builds":[{"name":"another","rules":"0"*16}]}
    q.write_text(json.dumps(d))
    if road=="checkpoint": shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
    g,r=replay.load_report(q,ship_factory,replay_anyway=True); print(road,r.how,r.road,show(g))
