"""V70: her guns through their states by orders, drawn and served; lids; a round fired. SHIP"""
from gs import *; from freesail.api import queries; from collections import Counter
ship=sys.argv[1]; w=world(ship); w.run(5)
def st(tag):
    s=queries.snapshot(w); print(tag,w.clock.tick,Counter((g["state"],g["shut"]) for g in s["guns"]),"carriages",s.get("carriages")); shot(w,f"{ship}-{tag}",deg=60); shot(w,f"{ship}-{tag}-orbit",deg=90,orbit=True)
st("0-secured"); say(w,"beat to quarters"); w.run(900); st("1-quarters")
for o in ("cast loose the guns","load","run out the starboard guns","run out the guns"): say(w,o); w.run(300)
st("2-out"); say(w,"fire the starboard broadside"); say(w,"fire"); w.run(2); st("3-fired"); w.run(40); st("4-after")
for o in ("secure the guns","secure from quarters"): say(w,o); w.run(900)
st("5-secured")
