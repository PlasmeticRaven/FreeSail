# ruff: noqa
"""The harbour's ending of a game with stations held through our bridge (scripted), in this process. python harbour.py saved|played|another|refused|runner ... (cwd a tree)"""
import sys, threading, tempfile, time
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from test_harbour import Port
from own_page import DoorClient
from freesail.agents import consent, mcp_server as M
from freesail.agents.remote import GameClient
W="made-up-chat-model"
def setup():
    p=Port(Path(tempfile.mkdtemp())); c=DoorClient(p.app); consent.Record(W,"t","2026-12-31",consent.YES,answer="Yes.",drill="passed").write(p.records)
    r=c.post("/api/harbour/start",json={"scenario":"data/scenarios/tender.yaml"}); assert r.status_code==200,r.text; p.driver.hold(); return p,c
def sit(c,st="officer",wait=30.0):
    b=M.Bridge(GameClient("http://localhost:8000",st,http=c),W,wait=wait,slice_s=0.05,tell_owner=lambda t:None); t=b.serve("state",{})
    while "result is not whole" in t: t=b.serve("state",{})
    return b
def model(b,got,note="the harbour's last word",silent=False):
    def run():
        for _ in range(8):
            t=b.serve("stand_by",{"until":"eight bells"}); got.append((round(time.time()%1000,1),t[:170].replace("\n"," ")))
            if "game exit" in t:
                if silent: return
                got.append((round(time.time()%1000,1),b.serve("journal",{"note":note})[:120]))
            elif "Your turn is open" not in t: return
    th=threading.Thread(target=run,daemon=True); th.start(); return th
def saves(p): return [(f.name,"the harbour's last word" in f.read_text()) for f in sorted((p.tmp/"saves").glob("*.json"))]
def show(p,c,r,got,t0): print("  answer",r.status_code,r.json().get("lines") or r.json(),f"in {time.time()-t0:.1f} s"); print("  the station:",*got,sep="\n     "); print("  saves:",saves(p)," game started:",p.harbour.started,"| seats",[(s.station,s.released,getattr(s,"last_word","-")) for s in p.driver.desk.seats.values()],"| clock running",p.driver.running,flush=True)
def go(kind):
    print("==",kind,flush=True); p,c=setup(); b=sit(c); c.post("/api/order",json={"text":"you have the deck"}); got=[]; th=model(b,got); time.sleep(1.5); p.driver.tick(120); time.sleep(.5)
    if kind=="saved": print("  saved:",p.driver.save("mine").text[:80])
    print("  unsaved:",p.driver.unsaved()); t0=time.time()
    if kind in("saved","refused"): r=c.post("/api/harbour/end",json={})
    if kind=="played": r=c.post("/api/harbour/end",json={"lose_unsaved":True})
    if kind=="another": r=c.post("/api/harbour/start",json={"scenario":"data/scenarios/encounter.yaml","lose_unsaved":True})
    time.sleep(1); show(p,c,r,got,t0)
    if r.status_code==409: r=c.post("/api/harbour/end",json={"lose_unsaved":True}); time.sleep(1); print("  asked again, lose it:"); show(p,c,r,got,t0)
if __name__=="__main__":
    for k in sys.argv[1:]:
        try: go(k)
        except Exception: import traceback; traceback.print_exc()
