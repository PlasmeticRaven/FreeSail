# ruff: noqa
"""He leaves, sits again in the same chat or in another program, is given the deck, and the game ends and is opened in the same program: the desk's memory of his first leaving must not touch the second seating."""
from after593 import *
def start(s,p): r=s.g.http.post("/api/harbour/start",json={"load":str(p),"lose_unsaved":True}); assert r.status_code==200,r.text; return s.g.driver.world

for chat in ("the same chat","another program"):
  for how in ("stand_down","opt_out"):
    t,s,w=seated(); k0=s.b.game.key; leave(s.b,w.agents[OFF],how); print("==",chat,how,"| left",st(w)["released"],"remembered",len(s.desk._said_to_leave))
    b=s.b if chat=="the same chat" else bridge(s.g)
    x=KS.read_whole(b,b.serve("state",{}))
    print("   asks again:",b.phase,x[:160].replace("\n"," "))
    if b.phase==KS.remote.CONSENT:
        for a in ("Yes.","Yes, I am willing.","I understand; yes."):
            if b.phase!=KS.remote.CONSENT: break
            y=KS.read_whole(b,b.serve("answer",{"text":a})); print("      answer ->",b.phase,y[:160].replace("\n"," "))
    if b.phase!="station": continue
    w.submit("you have the deck"); w.submit("you may tack ship"); b.serve("stand_by",{"until":"eight bells"}); print("   seated again:",st(w),"a new key",b.game.key!=k0)
    (t/"saves").mkdir(exist_ok=True); mid=t/"saves"/"mid.json"; replay.save_to_file(w,mid)
    s.g.http.post("/api/harbour/end",json={"lose_unsaved":True}); end=sorted((t/"saves").glob("*.json"),key=lambda q:q.stat().st_mtime_ns)[-1]
    for nm,p in (("the ended game",end),("the save between",mid)):
        v=start(s,p); n=len(v.log); c=bridge(s.g); KS.read_whole(c,c.serve("state",{})); print("   opened",nm,p.name,c.phase,st(v)); print("       ","\n        ".join(told(v,n)))
