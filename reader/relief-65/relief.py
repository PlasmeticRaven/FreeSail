# ruff: noqa
"""8044b600f, the officer's side: a relief at the station; an officer's station and the captain's held by one model; a game ended, gone on with, left, and the save of the FIRST ending opened again."""
from after593 import *
OTHER="made-up-model-of-the-relief"
def start(s,p): r=s.g.http.post("/api/harbour/start",json={"load":str(p),"lose_unsaved":True}); assert r.status_code==200,r.text; return s.g.driver.world
def br(g,at="officer",model=None): return KS.M.Bridge(KS.GameClient("http://localhost:8000",at,http=g.http),model or KS.WEIGHTS,wait=0.0,slice_s=0.05,tell_owner=lambda t:None)
def sit(g,at="officer",model=None):
    b=br(g,at,model); x=KS.read_whole(b,b.serve("state",{}))
    for a in range(3):
        if b.phase!=KS.remote.CONSENT: break
        KS.read_whole(b,b.serve("answer",{"text":"Yes."}))
    for nm,a in (("library",{"topic":"primer 6","section":"watches"}),("journal",{"note":"The drill: a line in the journal."}),("stand_by",{"until":"eight bells"})):
        if b.phase!="station": KS.read_whole(b,b.serve(nm,a))
    b.serve("stand_by",{"until":"eight bells"}); return b
def save(t,w,n): (t/"saves").mkdir(exist_ok=True); p=t/"saves"/n; replay.save_to_file(w,p); return p
def end(s,t): seen=set((t/"saves").glob("*.json")) if (t/"saves").exists() else set(); s.g.http.post("/api/harbour/end",json={"lose_unsaved":True}); return sorted((t/"saves").glob("*.json"),key=lambda q:q.stat().st_mtime_ns)[-1]
def show(v,n,x): print("   ",x,st(v)); [print("       ",l) for l in told(v,n)]; t=Path(tempfile.mkdtemp())/"q.json"; replay.save_to_file(v,t); print("        three roads",same(t,v))
def ask(s,p,x,model=None):
    v=start(s,p); n=len(v.log); b=br(s.g,model=model); KS.read_whole(b,b.serve("state",{})); show(v,n,f"opened {x}, {'the relief' if model else 'the first'} asks: {b.phase}")
if __name__=="__main__":
  import shutil
  for a_way in ("stand_down","opt_out","for good"):
    for b_way in ("stand_down","opt_out","for good"):
      print("== relief: the first",a_way,"; the second",b_way); t,s,w=seated(); KS.consent.Record(OTHER,"t","2026-10-23",KS.consent.YES,answer="Yes.",drill="passed").write(t/"consent")
      p1=save(t,w,"with-first.json"); s.g.driver.tick(20); leave(s.b,w.agents[OFF],a_way); b=sit(s.g,model=OTHER); w.submit("you have the deck"); w.submit("you may wear ship"); print("    the relief seated:",b.phase,st(w)); s.g.driver.tick(20); p2=save(t,w,"with-second.json"); leave(b,w.agents[OFF],b_way)
      ask(s,p2,"the second's save",OTHER); ask(s,p2,"the second's save"); ask(s,p1,"the first's save"); ask(s,p1,"the first's save",OTHER)
