# ruff: noqa
"""make (an older copy) / open (this one): a seat "for half hours" given in play on the older copy, replayed here; and the numbers refused and taken."""
import sys,json
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/"tests")]
from test_agent_api import Game,_granted,WEIGHTS
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.orders import director_seats
import tempfile
f=Path(sys.argv[2])
if sys.argv[1]=="make":
    g=Game(Path(tempfile.mkdtemp())); _granted(g,WEIGHTS,seats=3); print(g.world.world_order(f"seat: {WEIGHTS} as officer for half hours").text[:140]); g.driver.tick(130); f.write_text(json.dumps({"d":g.world.save(),"g":g.world.log.digest(),"s":str(director_seats(g.world))}))
else:
    k=json.loads(f.read_text())
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS): c=replay.replay(k["d"],ship_factory,road=r); print(r,"the play's log",c.log.digest()==k["g"],"seats",str(director_seats(c))==k["s"])
    for n in ("half hours","half an hour","0 hours","0 samples","no samples","one hour","an hour","2 hours","1.5 hours","one and a half hours"):
        g=Game(Path(tempfile.mkdtemp())); _granted(g,WEIGHTS,seats=3); e=g.world.world_order(f"seat: {WEIGHTS} as officer for {n}"); print("  ",n,"->",e.data.get("result"),e.text[28:210] if e.data.get("result")!="done" else [s["budget"] for s in director_seats(g.world).values()])
