"""V67: our signal by night to a consort in the open and behind a headland: what we log, what the page is served of her light, what she reads of ours, and a save in the middle. from a tree's root."""
import sys,shutil,tempfile; sys.path[:0]=["."]
from datetime import datetime
from pathlib import Path
from tests.test_brains import put
from tests.test_known_truths import CUTTER,_sea_at
from freesail.world import signals as S
from freesail.api import queries
for lon,name in ((-5.17,"behind the Lizard"),(-5.275,"in the open")):
    w=_sea_at(49.97,-5.24,CUTTER,datetime(1805,6,12,23,0),climatology=True,sky={"weather":"clear","visibility":"the horizon"},crewed={"cap":1})
    con=put(w,"brig-sloop","britain",{"lat_deg":49.97,"lon_deg":lon},"bound for Falmouth",intent="bound for Falmouth",name="Harpy"); w.run(60)
    for s in (w,con.crew): s.submit("heave to")
    w.run(60); a=len(w.log); b=len(con.crew.log); print("==",name,w.submit("make the signal to tack").text[:120])
    for m in range(12):
        w.run(60); s=queries.snapshot(w)
        q=[(x.get("key") or x.get("id"),round(x.get("range_m",0)),(x.get("snap") or {}).get("lights"),(x.get("snap") or {}).get("night_signals")) for x in s.get("ships") or []]
        h=[(x.seen_as,x.feature.modern) for x in con.crew.lookout.sightings if x.seen_as in("sail","light")]
        if m in (1,4,8): print("  min",m,"ours sees",[(x.seen_as) for x in w.lookout.sightings if x.seen_as in("sail","light")],"served",q,"| she sees",h,"| strangers",str((s.get("strangers") or {}).get("words"))[:80])
    print("  our log",*[(e.tick,e.kind,e.text[:150]) for e in list(w.log)[a:] if e.kind.startswith(("signal","lookout"))],sep="\n     "); print("  her log",*[(e.tick,e.kind,e.text[:150]) for e in list(con.crew.log)[b:] if e.kind.startswith(("signal","lookout"))],sep="\n     ",flush=True)
