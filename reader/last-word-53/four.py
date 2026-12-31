# ruff: noqa
"""python four.py harbour: four stations at the harbour's ending; make|open <dir>: an officer whose door closed (stood down in the older words), and another opened game (cwd a tree)"""
import sys; A=sys.argv[1:]; sys.argv=sys.argv[:1]
from harbour import *
import json, shutil
if A[0]=="harbour":
    p,c=setup(); S={}
    for st in ("officer","lookout","master","watcher"):
        W2="made-up-"+st; consent.Record(W2,"t","2026-12-31",consent.YES,answer="Yes.",drill="passed").write(p.records); b=M.Bridge(GameClient("http://localhost:8000",st,http=c),W2,wait=30.0,slice_s=0.05,tell_owner=lambda t:None); t=b.serve("state",{})
        while "result is not whole" in t: t=b.serve("state",{})
        S[st]=(b,[]); model(b,S[st][1],note="last word of the "+st)
    time.sleep(2); p.driver.tick(60); p.driver.save("mine"); r=c.post("/api/harbour/end",json={}); print(r.status_code,r.json().get("lines")); time.sleep(.5)
    for f in (p.tmp/"saves").glob("*.json"): t=f.read_text(); print(f.name,{st:"last word of the "+st in t for st in S},"stood down once each:",[sum("was stood down by the owner" in e.text for e in p.driver.world.log)])
    print({st:[x[1][:46] for x in g] for st,(b,g) in S.items()})
else:
    from freesail.core import replay; from freesail.api.session import ship_factory
    d=Path(A[1]); d.mkdir(exist_ok=True)
    if A[0]=="make":
        p,c=setup(); b=sit(c,wait=0.0); c.post("/api/order",json={"text":"you have the deck"}); p.driver.tick(60); h=p.driver.world.agents["officer of the watch"]; h.door_act("stand_down","the client disconnected","the MCP bridge"); p.driver.tick(30); b2=sit(c,wait=0.0); p.driver.tick(30); w=p.driver.world; replay.save_to_file(w,d/"g.json"); (d/"g.was").write_text(json.dumps([w.log.digest(),[e.text for e in w.agents["officer of the watch"].journal.entries]]))
    else:
        a,j=json.loads((d/"g.was").read_text())
        for cp in (1,0):
            q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(d/"g.json",q); cp and shutil.copy(d/"g.checkpoint",q.with_suffix(".checkpoint")); g,r=replay.load_report(q,ship_factory); print(r.how,"log the same",g.log.digest()==a,"journal the same",[e.text for e in g.agents["officer of the watch"].journal.entries]==j,[t[:160] for t in r.words if "parted" in t])
        print([t for t in j if "stood down" in t.lower()])
