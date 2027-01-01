"""V58: the same, the player's setting of ships drawn at twenty. The page's cost with boats in sight: N manned launches about the frigate, and about a launch. many.py N; a picture kept. From a tree's root."""
import os,sys,json,tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
from freesail.world.ships import Vessel
from freesail.world.crews import make_hull
from freesail.world.boats import _oars
N=int(sys.argv[1]); OUT=sys.argv[2]
s=open(__file__.rsplit("/",1)[0]+"/boat.py").read(); SC=s.split('SC="""')[1].split('"""')[0]
Path(f"data/scenarios/zz-many{N}.yaml").write_text(SC)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":f"data/scenarios/zz-many{N}.yaml"}); live=T.Live(port); d=port.driver; w=d.world
    d.tick(5)
    for k in range(N):
        a=6.283*k/max(N,1); import math
        v=Vessel.boat_of("the ship",{"kind":"a boat","name":f"boat {k}","pace_kn":0.0},id=f"b{k}",ship_file="data/ships/boat-launch-31.yaml",nation="britain",position=w.position.advanced((90+12*(k%4))*math.sin(a),(90+12*(k%4))*math.cos(a)),heading_deg=float((k*40)%360),speed_kn=0.0,plan=[("lie_to",math.inf)],sail_state="under oars",what="a boat")
        w.vessels.add(v); h=make_hull(w,v); o=_oars(h); o.out=True; o.manned=o.number; o.stroke=1.0
    d.ships_most=20; d.tick(61); errs=[]
    pg=b.new_page(viewport={"width":1300,"height":850}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(4000)
    pg.evaluate("()=>{const G=ShipGL,r=G.render,c=FreeSailApp;window.__n=0;window.__t=0;const m=G.meshOf;window.__m=0;G.meshOf=function(){const t=performance.now();const x=m.apply(this,arguments);window.__m+=performance.now()-t;return x};G.render=function(){const t=performance.now();const x=r.apply(this,arguments);window.__n++;window.__t+=performance.now()-t;return x}}")
    import time; d.go(); pg.wait_for_timeout(8000); q=pg.evaluate("[__n,__t,__m]"); d.hold(); n=pg.evaluate("FreeSailApp.shipsDrawn?FreeSailApp.shipsDrawn().length:-1"); bytes_=len(json.dumps(pg.evaluate("FreeSailApp.state.snapshot")))
    print(f"{N} boats: served {len(pg.evaluate('FreeSailApp.state.snapshot.ships||[]'))} drawn {n}; {q[0]/8:.1f} pictures a second, {q[1]/max(q[0],1):.1f} ms of script each, mesh {q[2]/8:.1f} ms a second; snapshot {bytes_/1024:.0f} KB; errs {errs}",flush=True)
    pg.screenshot(path=f"{OUT}/many{N}.png"); pg.close(); b.close(); live.close()
