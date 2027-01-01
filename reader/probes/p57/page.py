"""Each boat by rule manned at the page: page errors, what the pane says of her, under oars and under her lug. From a tree's root."""
import os, re, sys, tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import yaml, test_harbour as T
from playwright.sync_api import sync_playwright
OUT=sys.argv[1]; seen=set()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path())
    for s in sys.argv[2:]:
        port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":f"data/scenarios/zz-{s}.yaml"}); live=T.Live(port); d=port.driver; w=d.world
        errs=[]; pg=b.new_page(viewport={"width":1100,"height":700}); pg.on("pageerror",lambda e:errs.append(str(e)[:200])); pg.on("console",lambda m:errs.append("console: "+m.text[:200]) if m.type=="error" else None)
        pg.goto(live.url+"/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship",timeout=60000)
        boats=[(x.name,x.file) for x in w.ship.spec.boats]; own=w.own
        for n,f in boats:
            if f in seen: continue
            seen.add(f); own.ship.dyn.u=own.ship.dyn.speed=0.0
            t=w.submit(f"go to {n}").text
            if w.own is own: print(s,n,"NOT MANNED",t[:140]); continue
            for o in ("out oars","give way","steer south"): w.submit(o)
            d.tick(60); pg.wait_for_timeout(1200)
            txt=re.sub(r"\s+"," ",pg.inner_text("body")); i=txt.find("under oars"); k=Path(f).stem
            print(f"{s:16s} {k:20s} {w.ship.dyn.speed*1.944:.1f}kn errs={errs} title={pg.title()[:60]!r} ...{txt[max(0,i-60):i+90]!r}",flush=True)
            if k in("boat-barge-34","boat-punt-12"): pg.screenshot(path=f"{OUT}/{k}-oars.png")
            r=[w.submit(o).text[:90] for o in ("toss oars","step the mast","set the lug")]; d.tick(240); pg.wait_for_timeout(1200)
            print("      lug:",r[1:],f"{w.ship.dyn.speed*1.944:.1f}kn errs={errs}")
            if k in("boat-barge-34","boat-punt-12"): pg.screenshot(path=f"{OUT}/{k}-lug.png")
            errs.clear(); w.submit("come alongside")
            for _ in range(60):
                if w.own is own: break
                d.tick(30)
            if w.own is not own: print("      not back"); break
        pg.close(); live.close()
    b.close()
