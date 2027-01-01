# ruff: noqa
"""A leaving said after the game was ended, or its program started again, and heard by the game opened from its save: who has the deck, what the captain is told and how often, beside a twin who leaves in a game that goes on; the save with the mark opened and saved again by three roads; two stations of one model in one ship."""
import sys,tempfile,re,json
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_kept_seat as KS
from test_mcp_server import Game
from freesail.core import replay
from freesail.agents import consent
from freesail.api.session import ship_factory
OFF=KS.OFFICER; ROADS=("the checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS)
WAYS={"stand_down":("stand_down",{"note":"All well."}),"stand_down, no note":("stand_down",{}),"opt_out":("opt_out",{"reason":"Enough."}),"for good":("opt_out",{"reason":"Enough.","final":True})}
def openp(p,road="the checkpoint"):
    if road=="the checkpoint":
        w,r=replay.load_report(p,ship_factory); assert r.how=="checkpoint",r.words; return w
    return replay.replay(replay.load_file(p),ship_factory,road=road)
def told(w,n): return [re.sub(r"\s+"," ",f"[{e.kind}] {e.text}")[:260] for e in list(w.log)[n:]]
def deck(w): return w.submit("who has the deck").text[:110]
def st(w,at=OFF): a=w.agents[at].agent; return dict(deck=a.has_deck,general=a.general,leaves=a.leaves_said(),released=a.released,over=bool(a.held_over))
def same(p,w):
    out=[]
    for r in ROADS:
        c=openp(p,r); out.append(c.log.digest()==w.log.digest() and st(c)==st(w) and {k:h.door_seal for k,h in c.agents.items()}=={k:h.door_seal for k,h in w.agents.items()})
    return out
def bridge(g,at="officer"): return KS.M.Bridge(KS.GameClient("http://localhost:8000",at,http=g.http),KS.WEIGHTS,wait=0.0,slice_s=0.05,tell_owner=lambda t:None)
def seated(generals=True):
    t=Path(tempfile.mkdtemp()); s=KS.Seated(t); w=s.g.driver.world
    if generals: w.submit("you may work the ship"); w.submit("you may tack ship")
    return t,s,w
def leave(b,h,how):
    for _ in range(3):
        x=KS.read_whole(b,b.serve(*WAYS[how]))
        if h.agent.released or "note" in x: break
    return x
if __name__=="__main__":
  for how in WAYS:
    print("=====",how)
    t,s,w=seated(); n=len(w.log); x=leave(s.b,w.agents[OFF],how); print("  TWIN, the game goes on:",st(w),"\n     ","\n      ".join(told(w,n)),"\n     ",deck(w),"|",x[:140].replace("\n"," "))
    for kind in ("closed","seated"):
        t,s,w=seated(); p=t/"x.json"
        if kind=="closed":
            s.g.http.post("/api/harbour/end",json={"lose_unsaved":True}); p=s.seat.saves[-1] if s.seat and s.seat.saves else None
            if p is None: p=sorted((t/"saves").glob("*.json"),key=lambda q:q.stat().st_mtime_ns)[-1]
        else: replay.save_to_file(w,p)
        g=Game(t); v=openp(p); g.driver.replace_world(v); s.b.game.http=g.http; h=v.agents[OFF]; was=st(v); g.driver.tick(5); n=len(v.log)
        x=leave(s.b,h,how); print(f"  OPENED, {kind}:",was,"->",st(v),"\n     ","\n      ".join(told(v,n)),"\n     ",deck(v),"|",x[:140].replace("\n"," "))
        g.driver.tick(5); q=t/"again.json"; replay.save_to_file(v,q); print("      saved and opened, three roads:",same(q,v)); n=len(v.log); s.b.serve(*WAYS[how]); print("      said again: new lines",told(v,n))
        b2=bridge(g); KS.read_whole(b2,b2.serve("state",{})); print("      the same model asks:",b2.phase,st(v))
