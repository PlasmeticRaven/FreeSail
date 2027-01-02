"""V79: the player's page: from the cabin into the starboard quarter gallery, looking abeam, a brig there; and the coach and the galley with the guns run out. From a tree's root."""
import os,sys,tempfile,json
from pathlib import Path
sys.path[:0]=["tests","."]; os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
OUT=Path("/tmp/claude-0/s/189813301343/scratchpad/p79/o")
B=int(sys.argv[1]); from math import cos,sin,radians
Path("data/scenarios/zz-r.yaml").write_text(f"""name: rooms
seed: 7
start: 1805-06-27T10:00
position: {{lat_deg: 49.0, lon_deg: -7.0}}
region: channel-west
nation: britain
ship: {{file: data/ships/frigate-36.yaml, heading_deg: 0}}
wind: {{from: N, knots: 6, gustiness: 0.0, variability: 0.0}}
ports: [falmouth]
ships:
  - {{id: f0, description: merchant brig, name: F0, nation: britain, position: "{49+0.4*cos(radians(B))/60:.5f} N {7-0.4*sin(radians(B))/60/0.656:.5f} W", goal: "patrolling off the Wolf within 4 miles"}}
""")
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/zz-r.yaml"}); live=T.Live(port); d=port.driver; w=d.world; d.hold(); d.tick(61); errs=[]
    pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/?deck=1"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(3000)
    from freesail.world.geo import bearing_and_distance
    v=w.vessels.find("F0"); import math; print("brig bears",[round(x) for x in bearing_and_distance(w.position,v.position)],"head",round(math.degrees(float(w.ship.heading))%360))
    print(d.submit("go to the cabin").text[:80]); d.tick(1); pg.wait_for_timeout(2500)
    box=pg.locator("#ship-gl").bounding_box(); pg.mouse.move(box["x"]+box["width"]/2,box["y"]+box["height"]/2)
    def wheel(n):
        for _ in range(n): pg.mouse.wheel(0,-100); pg.wait_for_timeout(60)
        pg.wait_for_timeout(1200)
    def key(k,n):
        for _ in range(n): pg.keyboard.press(k)
        pg.wait_for_timeout(300)
    pg.evaluate("document.activeElement.blur()")
    wheel(7); key("[",8); wheel(4); key("[",8); wheel(2); key("]",8); wheel(25)
    print(pg.evaluate("FreeSailApp.roomEye()"),pg.inner_text("#ship-caption")); pg.locator("#ship-gl").screenshot(path=str(OUT/f"pg-gallery-{B}.png"))
    pg.keyboard.press("t"); pg.wait_for_timeout(1500); print(pg.inner_text("#ship-caption"),pg.evaluate("FreeSailApp.shipsDrawn&&FreeSailApp.shipsDrawn()")); pg.locator("#ship-gl").screenshot(path=str(OUT/f"pg-gallery-glass-{B}.png"))
    print(errs); b.close(); live.close()
Path("data/scenarios/zz-r.yaml").unlink()
