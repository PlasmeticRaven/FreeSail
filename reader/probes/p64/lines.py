"""V63: what the driver serves a page when the player is lost in the boat, and when he is hoisted in. from a tree's root."""
import sys,tempfile,os
from pathlib import Path
sys.path[:0]=["tests",".",str(Path(__file__).parent)]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
from freesail.ui.server import Driver
from caught import *
from freesail.world import knowledge as K
for how in ("lost","in"):
    w=make("cutter",30.0) if how=="lost" else make("cutter",12.0); w.run(3); own=w.own
    if how=="lost": w=make("cutter",24.4); w.run(3); own=w.own
    d=Driver(w); got=[]; d._listeners.append(lambda m:got.append((m.get("type"),(m.get("event") or {}).get("kind"),(m.get("event") or {}).get("text","")[:150]))); print("==",how,w.submit("go to the boat").text[:60]); b=w.own
    if how=="in": print(w.submit("come alongside").text[:60])
    for k in range(200):
        d.tick(60)
        if w.own is not b: break
    d.tick(120); print("  served:",*[g for g in got if g[0]=="event"][-7:],sep="\n    ")
    print("  ship's log:",*[(e.tick,e.kind,e.text[:130]) for e in own.log][-5:],sep="\n    ")
    print("  player",getattr(K.players_person(w),"name",None),"|",K.players_station(w),"|",w.submit("who am I").text[:160],"|",w.submit("report the officers").text[:200])
