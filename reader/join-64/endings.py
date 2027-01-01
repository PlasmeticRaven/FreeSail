# ruff: noqa
"""152's join, the officer's side: a chat client's officer with the deck; each ending; who has the deck in the save opened; what the model that left, or stayed, has again; the log beside a twin's."""
import sys,tempfile,re
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_kept_seat as KS
from test_mcp_server import Game,frigate_world
from freesail.core import replay
from freesail.api.session import ship_factory
OFF=KS.OFFICER
def lines(w): return [re.sub(r"\s+"," ",e.text) for e in w.log if e.kind.startswith(("agent","captain"))]
def last_save(g,t):
    f=sorted([*(t/"saves").glob("*.json")],key=lambda p:p.stat().st_mtime_ns); return f[-1] if f else None
for ending in ("the owner's exit with the last word","another game begun"):
  for out in (None,("stand_down",{"note":"I go."}),("opt_out",{"reason":"Enough."}),("opt_out",{"reason":"Enough.","final":True})):
    t=Path(tempfile.mkdtemp()); s=KS.Seated(t); g=s.g; w=g.driver.world; w.submit("you may work the ship"); w.submit("you may tack ship"); h=s.h; n=len(w.log); g.driver.save("before")
    if ending.startswith("the owner"): s.desk.ask_last_word(); s.b.wait=3.0; a=s.b.serve("stand_by",{"until":"eight bells"}); b=s.b.serve("stand_by",{"until":"eight bells"}); s.desk.stand_down_asked()
    g.driver.replace_world(frigate_world(seed=11)); s.b.wait=0.0
    said=s.b.serve(*out) if out else s.b.serve("readings",{})
    p=last_save(g,t); print(f"== {ending}; then {out and out[0]+(' for good' if out[1].get('final') else '')}:",KS.read_whole(s.b,said)[:150].replace("\n"," ")); print("   the old log:",[x[:110] for x in lines(w)][-2:])
    c,r=replay.load_report(p,ship_factory); print("   the save",p.name,"| opened: deck",c.agents[OFF].agent.has_deck,"released",c.agents[OFF].agent.released,"|",c.submit("who has the deck").text[18:120])
    g2=Game(t,c); cl=KS.GameClient("http://localhost:8000","officer",http=g2.http); nb=KS.M.Bridge(cl,KS.WEIGHTS,wait=0.0,tell_owner=lambda x:None); q=KS.read_whole(nb,nb.serve("state",{})); x=c.agents[OFF].agent; print("   the same model asks:",nb.phase,"| released",x.released,"deck",x.has_deck,"general",x.general,x.leaves_said(),"|",q[:120].replace("\n"," "))
