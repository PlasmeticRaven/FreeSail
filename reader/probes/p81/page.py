"""V81: the player's own glass: in the sick berth and the galley at a port, her guns run out, and in the quarter gallery, a brig on the beam. SIDE from a tree's root (it writes a scenario into the tree and takes it away)."""
import os,sys,tempfile,math
from pathlib import Path
sys.path[:0]=["tests","."]; os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml"); tag=sys.argv[1]
import test_harbour as T
from playwright.sync_api import sync_playwright
from freesail.world.geo import destination
OUT=Path("/tmp/claude-0/s/189813301343/scratchpad/p81/o"); F=Path("data/scenarios/zz-r.yaml")
F.write_text("""name: rooms
seed: 7
start: 1805-06-27T10:00
position: {lat_deg: 49.0, lon_deg: -7.0}
region: channel-west
nation: britain
ship: {file: data/ships/frigate-36.yaml, heading_deg: 0}
wind: {from: N, knots: 6, gustiness: 0.0, variability: 0.0}
ports: [falmouth]
ships:
  - {id: f0, description: merchant brig, name: F0, nation: britain, position: "49.0000 N 6.9898 W", goal: "patrolling off the Wolf within 4 miles"}
""")
try:
  with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":str(F)}); live=T.Live(port); d=port.driver; w=d.world; d.hold(); d.tick(61); errs=[]
    for x in ("beat to quarters","cast loose the guns","load"): d.submit(x); d.tick(400)
    d.submit("run out the guns"); d.tick(200); v=w.vessels.find("F0")
    pg=b.new_page(viewport={"width":1280,"height":800}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.goto(live.url+"/?deck=1"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000); pg.wait_for_timeout(2500)
    for side,bb in (("star",90),("lar",270)):
      for place in ("sick berth",):
        d.submit("come on deck"); d.tick(1); d.submit(f"go to the {place}"); v.position=destination(w.position,math.degrees(float(w.ship.heading))+bb,700.0); d.tick(1); pg.wait_for_timeout(1500); pg.evaluate("document.activeElement.blur()")
        cap=lambda: pg.inner_text("#ship-caption")
        import re
        box=pg.locator("#ship-gl").bounding_box(); cx,cy=box["x"]+box["width"]/2,box["y"]+box["height"]/2
        def look():
            c=cap(); m=re.search(r"looking (?:(\d+)° from the bow )?(to starboard|to larboard|ahead|astern)",c); h=m.group(2); t=float(m.group(1)) if m.group(1) else {"ahead":0,"astern":180}.get(h,90); t=-t if h=="to larboard" else t
            r=re.search(r"(\d+)° (up|down)",c); return t,(0 if not r else float(r.group(1))*(1 if r.group(2)=="up" else -1))
        def drag(dx,dy):
            pg.mouse.move(cx,cy); pg.mouse.down(); pg.mouse.move(cx+dx/2,cy+dy/2); pg.mouse.move(cx+dx,cy+dy); pg.mouse.up(); pg.wait_for_timeout(350)
        t0=look(); drag(-100,0); t1=look(); k=((t1[0]-t0[0]+180)%360-180)/-100.0
        drag(0,40); t2=look(); kr=(t2[1]-t1[1])/40.0
        def steer(T,R):
            for _ in range(9):
                t,r=look(); e=(T-t+180)%360-180; f=R-r
                if abs(e)<1.1 and abs(f)<1.1: break
                drag(max(-300,min(300,e/k)),max(-150,min(150,f/kr)) if kr else 0)
            return look()
        sg=1 if side=="star" else -1; shots=[]
        for T in ((60,68,76,84) if place=="sick berth" else (70,100,125) if place=="galley" else ()):
          for R in (-14,-7,-2):
            got=steer(sg*T,R); pg.keyboard.press("t"); pg.wait_for_timeout(1000)
            n=f"st-{tag}-{side}-{place.replace(' ','')}-{T}-{-R}"; pg.locator("#ship-gl").screenshot(path=str(OUT/f"{n}.png"))
            from PIL import Image,ImageStat
            i=Image.open(OUT/f"{n}.png").convert("L"); W,H=i.size; tube=pg.evaluate("FreeSailApp.tubeAt()"); eye=pg.evaluate("FreeSailApp.roomEye()"); at_port=abs(tube[1]-eye[1])>0.05 if tube else None; shots.append((got,"PORT" if at_port else "-",round(ImageStat.Stat(i.crop((int(W*.4),int(H*.3),int(W*.6),int(H*.7)))).mean[0]))); pg.keyboard.press("t"); pg.wait_for_timeout(300)
        print(tag,side,place,pg.evaluate("FreeSailApp.roomEye()"),shots,flush=True)
    print("errors",errs); b.close(); live.close()
finally: F.unlink(missing_ok=True)
