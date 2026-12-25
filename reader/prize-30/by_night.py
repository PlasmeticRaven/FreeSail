# ruff: noqa
"""Let go by night out of his deck's sight: what the log, `the prizes` and `the squadron` say, minute by minute. python by_night.py <hour> <miles astern>"""
import sys
from company import start, prize
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
from freesail.world.ships import _seen_from_her_deck
hour,mi=int(sys.argv[1]),float(sys.argv[2]); w=start(50.045,-4.97,when=f"1805-06-12T{hour:02d}:30",run=125); h=prize(w); v=h.vessel; N=units.NAUTICAL_MILE
if mi:
    from freesail.world.geo import Position
    p=w.players.position; v.position=h._position=Position(p.lat_deg-mi/60,p.lon_deg)
def words(q): return str((w.readings.value(q) or {}).get("words"))[:330]
last=None
while w.clock.tick<3*3600:
    w.run(60); seen=_seen_from_her_deck(w,(None,"squadron.aground","",{"id":v.id})); sq=w.squadrons.commanded_by(w.players.id)
    told=[e.text for e in w.log if e.kind=="squadron.parted"]
    k=("parted" in words("prize"),bool(told),"Deux" in words("squadron"))
    if k!=last: print(w.clock.tick,"miles apart %.1f"%(bd(w.players.position,v.position)[1]/N),"made out",seen,"| told",told,"\n   the prizes:",words("prize"),"\n   the squadron:",words("squadron"),flush=True); last=k
    if told and w.clock.tick>5400: break
print("END",w.clock.tick,told)
