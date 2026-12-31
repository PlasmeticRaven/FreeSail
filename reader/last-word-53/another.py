# ruff: noqa
"""The harbour's end pressed; the station silent; the end pressed again, and another game begun and played before the first press has done waiting. The wait is cut to fifteen seconds for the trial, else it is the game's two minutes.
python another.py [one] (one: no second press; another game begun straight over the one in play) (cwd a tree)"""
import sys; A=sys.argv[1:]; sys.argv=sys.argv[:1]
from harbour import *
from freesail.ui import server as SV
if hasattr(SV,"LAST_WORDS_WAIT_S") and "full" not in A: SV.LAST_WORDS_WAIT_S=15.0
p,c=setup(); b=sit(c); got=[]; th=model(b,got,silent=True); time.sleep(1.5); p.driver.tick(60); print("saved:",p.driver.save("mine").text[:30]); a={}; t0=time.time()
def end(k):
    r=c.post("/api/harbour/end",json={}); a[k]=(r.status_code,str(r.json().get("lines") or r.json())[:200],round(time.time()-t0,1))
x=threading.Thread(target=end,args=("first",),daemon=True); x.start(); time.sleep(2)
if "one" not in A: end("second"); print("second press:",a["second"])
r=c.post("/api/harbour/start",json={"scenario":"data/scenarios/encounter.yaml","lose_unsaved":False}); print("another game begun:",r.status_code,str(r.json())[:160]); p.driver.tick(300); print("played on in it: tick",p.driver.world.clock.tick,p.driver.world.ship.name,"| unsaved:",str(p.driver.unsaved())[:60])
x.join(140); print("first press:",a.get("first")); print("THE GAME IN PLAY NOW: started",p.harbour.started,"tick",p.driver.world.clock.tick,"| saves",[f.name for f in (p.tmp/"saves").glob("*.json")])
