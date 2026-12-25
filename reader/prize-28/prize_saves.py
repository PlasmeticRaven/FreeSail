# ruff: noqa
"""Saves with a prize: make <dir> <company|going_in> on a build; load <dir> <name> <hours> on another:
opened by checkpoint and by replay and sailed on, and beside them the game that was never saved."""
import sys, shutil, json
from pathlib import Path
from company import start, prize
from freesail import units
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance as bd
what,d,name=sys.argv[1:4]; d=Path(d); d.mkdir(exist_ok=True); p=d/f"{name}.json"
def end(w):
    h=prize(w); road=w.dealings.ports["falmouth"].outer_road.position
    return dict(state=h.captain.state,anchor=h.at_anchor,aground=bool(h.ship.extra.get("aground")) or any(e.kind=="ship.aground" for e in h.log),road_nm=round(bd(h.position,road)[1]/units.NAUTICAL_MILE,3),brought=[e.tick for e in h.log if e.kind=="ship.brought_up"],parted=[(e.tick,e.text) for e in w.log if e.kind=="squadron.parted"],digest=w.log.digest()[:10],hers=h.log.digest()[:10],at=repr((h.position.lat_deg,h.position.lon_deg)))
if what=="make":
    w=start(50.04,-4.99) if name=="company" else start(50.06,-4.97)
    if name=="going_in": w.run(900)
    replay.save_to_file(w,p); print(name,w.clock.tick,end(w))
else:
    until=int(float(sys.argv[4])*3600); q=d/f"{name}-r.json"; shutil.copy(p,q)
    road=sys.argv[5]
    w,r=replay.load_report(p if road=="checkpoint" else q,ship_factory,replay_anyway=True); at=w.clock.tick
    if road=="unsaved": w=start(50.04,-4.99) if name=="company" else start(50.06,-4.97)
    w.run(until-w.clock.tick); print(name,road,r.how if road!="unsaved" else "","from",at,end(w),"\n   ",[x[:200] for x in r.words] if road!="unsaved" else "",flush=True)
