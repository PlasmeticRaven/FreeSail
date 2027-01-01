# ruff: noqa
"""One order of the director's refused, a minute after one done: is the refusal the same in a replay?"""
import sys,json,tempfile
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"tests"))
from test_agent_api import WEIGHTS,Game,_granted,_door
from freesail.core import replay
from freesail.api.session import ship_factory
def go(name,*steps,seats=3):
    t=Path(tempfile.mkdtemp()); g=Game(t); _granted(g,WEIGHTS,seats=seats); w=g.world; w.consent_records_dir=str(g.records); g.driver.tick(60); last=""
    for s in steps:
        if s=="drop": a=_door(g,"officer",WEIGHTS); g.driver.tick(60); g.http.post("/api/agents/officer/release",json={"reason":"the door closed","key":a["key"]})
        else: last=w.world_order(s,"the director").text
        g.driver.tick(120)
    data=json.loads(json.dumps(w.save())); out=[]
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        c=replay.replay(data,ship_factory,road=road); d=[(x.text,y.text) for x,y in zip(w.log,c.log) if x.text!=y.text][:1]; out.append((road,c.log.digest()==w.log.digest(),[b[-110:] for _,b in d]))
    print("==",name,"| play:",last[-120:],"\n    ",out)
S=f"seat: {WEIGHTS} as "
go("seat: refused, one there already",S+"officer for 9 samples",S+"officer for 9 samples")
go("seat: refused, the seats at once are spent",S+"officer for 9 samples",S+"watcher for 9 samples",seats=1)
try: go("seat again: refused, the seats at once are spent",S+"officer for 9 samples","drop",S+"watcher for 9 samples","seat again: officer of the watch",seats=1)
except Exception as e: print(repr(e)[:200])
