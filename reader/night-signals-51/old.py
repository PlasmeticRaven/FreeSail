# ruff: noqa
"""A night game in company, our signal to tack made at a mile and a half, saved; opened by each road. python old.py make|open <dir> (cwd a tree)"""
import sys, json, shutil, tempfile
from datetime import datetime
from pathlib import Path
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.api.session import make_world, ship_factory
st=lambda w: json.loads(json.dumps({str(k):(h.log.digest()[:12],len(h.log)) for k,h in w.hulls.items()}))
d=Path(sys.argv[2]); d.mkdir(exist_ok=True); f=d/"g.json"
if sys.argv[1]=="make":
    w=make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,12,23,0),wind_from_deg=270.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.5,"lon_deg":-5.5},region="channel-west",ports=["falmouth"],crewed={"cap":2,"range_nm":8}))
    for o in ('ship: a brig-sloop "Harpy" of Britain at 49 30.9 N 5 28.6 W, bound for Falmouth, intent: bound for Falmouth','ship "Harpy": under the orders of the ship'): print(w.world_order(o).text[:120])
    w.submit("set plain sail"); w.submit("steer north-east"); w.submit("hoist the stern lantern"); w.run(240); print([(s.seen_as,round(s.distance_m/1852,2)) for h in w.hulls.values() for s in h.lookout.sightings if s.seen_as in("sail","light")]); w.submit("make the signal to tack"); w.run(400); replay.save_to_file(w,f); a=st(w); w.run(300); (d/"g.was").write_text(json.dumps([a,st(w)])); print("signal lines aboard her:",[(e.tick,e.kind) for h in list(w.hulls.values())[1:] for e in h.log if e.kind.startswith("signal")])
else:
    a,b=json.loads((d/"g.was").read_text())
    for cp in (1,0):
        q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); cp and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint")); g,r=replay.load_report(q,ship_factory); x=st(g); g.run(300); print(r.how,"opened",x==a,"on",st(g)==b,[t[:330] for t in r.words if "parted" in t])
