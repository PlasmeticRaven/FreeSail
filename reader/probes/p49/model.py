"""V47: the picture a seated model is given and the owner's page, at one moment: is she rolled alike. From a tree's root."""
import os, sys, tempfile, json
from pathlib import Path
sys.path[:0]=["tests","."]
os.environ["FREESAIL_SETTINGS"]=str(Path(tempfile.mkdtemp())/"none.yaml")
import test_harbour as T, test_picture_gl as Q
from playwright.sync_api import sync_playwright
port=T.Port(Path(tempfile.mkdtemp())); port.harbour.start({"scenario":"data/scenarios/tender.yaml"}); live=T.Live(port); d=port.driver; w=d.world; d.tick(400)
HEEL=(Path(__file__).parent/"same.py").read_text().split('HEEL="')[1].split('"\nAT=')[0]
painter=Q.Painter(gl=True,wait_s=60.0,orbit=Q.ORBIT) if hasattr(Q,"ORBIT") else Q.Painter(gl=True,wait_s=60.0)
got=[]
for k in range(4):
    d.tick(3); rows=[]
    for aim in ("",):
        pic,rec=Q._paint(painter,w); rows.append((rec["gl"] or {}).get("roll"))
    got.append((w.clock.tick,rows[0]*57.29578 if rows[0] is not None else None))
painter.close() if hasattr(painter,"close") else None
d.hold()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); g=b.new_page(viewport={"width":700,"height":520}); g.goto(live.url+"/"); g.wait_for_function("window.FreeSailApp && FreeSailApp.state.ship && FreeSailApp.state.snapshot",timeout=60000); g.wait_for_timeout(2500)
    print("model's pictures:",[(t,round(r,4) if r is not None else r) for t,r in got]); print("the owner's page:",g.evaluate(HEEL)); b.close()
live.close()
