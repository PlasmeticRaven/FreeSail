# ruff: noqa
"""The stand-down sent back for its note: not taken, he stays; taken with the note; the captain's own order meanwhile. Then an earlier save, made while he sat, opened in the same program. And the leaving heard while the captain is below, or has given the deck elsewhere."""
from after593 import *
def start(s,p): r=s.g.http.post("/api/harbour/start",json={"load":str(p),"lose_unsaved":True}); assert r.status_code==200,r.text; return s.g.driver.world
def show(x,v,n): print("   ",x,st(v),"\n       ","\n        ".join(told(v,n)),"\n       ",deck(v))
for then in ("he stays","the note after","the captain stands him down","the note after the captain's order","he opts out after"):
    t,s,w=seated(); (t/"saves").mkdir(exist_ok=True); early=t/"saves"/"early.json"; replay.save_to_file(w,early); s.g.driver.tick(30); n=len(w.log)
    x=KS.read_whole(s.b,s.b.serve("stand_down",{}))
    if "handover note" not in x: x=KS.read_whole(s.b,s.b.serve("stand_down",{}))
    assert "handover note" in x; print("==",then,"|",x[:60]); print("    sent back:",st(w),"new lines",told(w,n),"remembered",len(s.desk._said_to_leave))
    if then=="the note after": s.b.serve("stand_down",{"note":"All well."})
    if "captain" in then: w.submit("stand down the officer of the watch"); s.g.driver.tick(1)
    if then.startswith("the note after the"): s.b.serve("stand_down",{"note":"All well."})
    if "opts" in then: s.b.serve("opt_out",{"reason":"Enough."})
    print("    then:",st(w),"remembered",len(s.desk._said_to_leave)); s.g.driver.tick(5); late=t/"saves"/"late.json"; replay.save_to_file(w,late); print("    the save by three roads:",same(late,w))
    for nm,p in (("the late save",late),("the early save",early)):
        v=start(s,p); n=len(v.log); print("    opened",nm,"before anyone asks:",st(v)["deck"]); b=s.program()[0]; show(f"{nm}, asked: {b.phase}",v,n); q=t/"z.json"; replay.save_to_file(v,q); print("        three roads",same(q,v))
print("== a leaving heard by the opened game while ...")
for what in (["go below"],["I have the deck"],["I have the deck","go below"]):
  for how in ("stand_down","opt_out"):
    t,s,w=seated(); p=t/"x.json"; replay.save_to_file(w,p); g=Game(t); v=openp(p); g.driver.replace_world(v); s.b.game.http=g.http
    for o in what: v.submit(o)
    g.driver.tick(3); n=len(v.log); leave(s.b,v.agents[OFF],how); show(f"{what} {how}",v,n); q=t/"y.json"; replay.save_to_file(v,q); print("       ",same(q,v))
