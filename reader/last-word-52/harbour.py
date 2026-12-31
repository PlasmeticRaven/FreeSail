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
def press(gap,silent):
    print("== ended twice,",gap,"s between; the station",("says nothing" if silent else "writes late")); p,c=setup(); b=sit(c); got=[]
    def run():
        for _ in range(6):
            t=b.serve("stand_by",{"until":"eight bells"}); got.append(t[:90].replace("\n"," "))
            if "game exit" in t:
                time.sleep(6); got.append("journal: "+b.serve("journal",{"note":"the harbour's last word"})[:150]); return
            if "Your turn is open" not in t: return
    threading.Thread(target=run,daemon=True).start(); time.sleep(1.5); p.driver.tick(60); print("  saved:",p.driver.save("mine").text[:40]); t0=time.time(); a={}
    def end(k):
        try: r=c.post("/api/harbour/end",json={}); a[k]=(r.status_code,str(r.json().get("lines") or r.json())[:230],round(time.time()-t0,1))
        except Exception as e: a[k]=repr(e)[:200]
    x=threading.Thread(target=end,args=("first",),daemon=True); x.start(); time.sleep(gap); y=threading.Thread(target=end,args=("second",),daemon=True); y.start(); y.join(140); print("  second press:",a.get("second")); time.sleep(8); x.join(130); print("  first press:",a.get("first")); print("  station:",*got,sep="\n     "); print("  saves:",saves(p))
def go(kind):
    if kind=="twice": return press(2.0,False)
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
