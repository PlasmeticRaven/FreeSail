# ruff: noqa
"""A stranger by night a mile and a half off, by her light alone, who makes a signal; what is served of her, by the log, the readings and the page. python stranger.py <nation> (cwd a tree)"""
import sys,json; sys.argv=[sys.argv[0]]+(sys.argv[1:] or ["france"])
from night import sea, lines
from freesail.api import sail_keys
from freesail.agents import tools
w,v,c=sea(1.5,nation=sys.argv[1],name="Didon",kind="frigate"); c.submit("hoist the stern lantern"); w.run(120); n=len(w.log)
print("her id",v.id,"| in sight",[(s.seen_as,s.feature.id) for s in w.lookout.sightings if "ship" in s.feature.id or v.id in s.feature.id])
for o in (["make the signal to tack"] if sys.argv[1]!="britain" else ["make the signal to tack","make the private signal"]):
    print(o,"->",c.submit(o).text[:120]); w.run(300)
ev=[e for e in list(w.log)[n:] if e.kind.startswith(("signal","lookout"))]
for e in ev:
    d=sail_keys.served(w,{"text":e.text,"data":e.data}); s=json.dumps(d); print("  ",e.tick,e.kind,e.text[:150],"| id in the game's data:",e.data.get("id"),"| served:",d["data"].get("id"),"| true id or name leaks:",v.id in s or "Didon" in s or v.id in s)
for q in ("the signals","the strangers","the sail in sight","make her out","the lights","what signals","the company"):
    e=w.submit(q); print("  ",q,"->",e.text[:330])
print("the log digest",w.log.digest()[:12])
