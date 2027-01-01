# ruff: noqa
"""Carried fault 627: a model leaves, says yes, leaves again: is it asked before it is seated anywhere; by the same program, another, after a save by three roads, in another program; what the ship and the officer's deck do meanwhile."""
import sys,tempfile
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_kept_seat as KS
from test_mcp_server import Game
from freesail.core import replay
from freesail.agents import consent
from freesail.api.session import ship_factory
OFF=KS.OFFICER; P=KS.remote
def br(g,at="officer"): return KS.M.Bridge(KS.GameClient("http://localhost:8000",at,http=g.http),KS.WEIGHTS,wait=0.0,slice_s=0.05,tell_owner=lambda t:None)
def yes(b):
    KS.read_whole(b,b.serve("state",{}))
    if b.phase!=P.CONSENT: return "unasked:"+str(b.phase)
    KS.read_whole(b,b.serve("answer",{"text":"Yes."}))
    for nm,a in (("library",{"topic":"primer 6","section":"watches"}),("journal",{"note":"The drill: a line in the journal."}),("stand_by",{"until":"eight bells"})):
        if b.phase!=P.STATION: KS.read_whole(b,b.serve(nm,a))
    b.serve("stand_by",{"until":"eight bells"}); return "asked, yes:"+str(b.phase)
def no(b): KS.read_whole(b,b.serve("state",{})); f=b.phase; KS.read_whole(b,b.serve("answer",{"text":"No, thank you."})); KS.read_whole(b,b.serve("answer",{"text":"No, thank you."})); return f"{f}->{b.phase}"
def out(b,t="opt_out",**k):
    for _ in range(3):
        x=KS.read_whole(b,b.serve(t,k or ({"note":"Going."} if t=="stand_down" else {"reason":"Enough."})))
        if "Your turn is open" not in x and "Part 1" not in x: break
    return x[:110].replace("\n"," ")
def met(g,ats=("officer","captain","watcher")):
    o={}
    for at in ats:
        b=br(g,at); KS.read_whole(b,b.serve("state",{})); o[at]=str(b.phase)
    return o
def roads(g,ats=("officer","captain","watcher")):
    w=g.driver.world; p=Path(tempfile.mkdtemp())/"s.json"; replay.save_to_file(w,p,checkpoint=True); res={}
    for r in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
        v=replay.load_report(p,ship_factory)[0] if r=="checkpoint" else replay.replay(replay.load_file(p),ship_factory,road=r); same=v.log.digest()==w.log.digest()
        t=Path(tempfile.mkdtemp()); consent.Record(KS.WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent"); g2=Game(t,world=v); res[r]=(same,met(g2,ats))
    return res
def start(): s=KS.Seated(Path(tempfile.mkdtemp())); w=s.g.driver.world; w.submit("you may work the ship"); return s,w
def show(n,*x): print("==",n); [print("    ",i) for i in x]; sys.stdout.flush()
if __name__=="__main__":
    s,w=start(); a=out(s.b); c=br(s.g,"captain"); y=yes(c); d=out(c,"stand_down"); e=out(c); show("as found: the officer's left, yes at the captain's, stands down, opt_out",a,y,d,"again: "+e,("saves",roads(s.g)),("a new program at each",met(s.g)))
    s,w=start(); out(s.b); c=br(s.g,"captain"); yes(c); out(c,"stand_down"); e=out(s.b); show("the word again by the officer's old chat","again: "+e,("saves",roads(s.g)),("met",met(s.g)))
    s,w=start(); out(s.b); c=br(s.g); y=yes(c); w.submit("you have the deck"); w.submit("you may tack ship"); h=w.agents[OFF].agent; x=(h.has_deck,h.leaves_said()); e=out(c); show("leaves, yes, seated again at the officer's with the deck, leaves mid-watch",y,x,"again: "+e,("deck",h.has_deck,h.leaves_said(),w.submit("who has the deck").text[:110]),("saves",roads(s.g,("officer",))),("met",met(s.g)))
    for i in range(3): b=br(s.g); y=yes(b); e=out(b); print("     round",i,y,"|",e[:60],"| then",met(s.g,("officer",)))
    s,w=start(); out(s.b); c=br(s.g,"captain"); n=no(c); e=out(s.b); show("no held to, and the word again",n,"again: "+e,("met",met(s.g)))
    s,w=start(); out(s.b); c=br(s.g,"captain"); yes(c); e=out(c,"opt_out",reason="For good.",final=True); show("yes, then for good",e,("saves",roads(s.g)),("met",met(s.g)))
    s,w=start(); c=br(s.g,"captain"); KS.read_whole(c,c.serve("state",{})); e=out(s.b); show("holds the captain's as it leaves the officer's",str(c.phase),e,("met",met(s.g,("officer","watcher"))),("the captain's still",w.agents["captain"].agent.released))
