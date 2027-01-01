# ruff: noqa
"""The real desk: a chat client's officer whose client is gone; the same model back; its asking before it stood down and came again; a game saved while nobody is there, and opened."""
import sys,tempfile,json
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_kept_seat as KS
from freesail.core import replay
from freesail.api.session import ship_factory
OFF=KS.OFFICER
def sub(w,o): e=w.submit(o); print(f"    {o!r} ->",e.text[-190:]); return e
def W():
    st=KS.Seated(Path(tempfile.mkdtemp())); w=st.g.driver.world; w.submit("I have the deck"); return st,w
def acts(w): return [a for a in (getattr(w,"station_acts",None) or []) if "nobody there" in json.dumps(a,default=str)]
print("== the client gone, the captain below, and the client back"); st,w=W(); st.b.close(); sub(w,"go below"); print("   deck",st.h.agent.deck,"nobody there",st.h.agent.nobody_there,"acts",len(acts(w)))
d=json.loads(json.dumps(w.save()))
for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS): c=replay.replay(d,ship_factory,road=road); print("  ",road,"the play's log",c.log.digest()==w.log.digest(),"deck",c.agents[OFF].agent.deck)
p=st.g.tmp/"k.json"; replay.save_to_file(w,p); c,r=replay.load_report(p,ship_factory); print("   opened by",r.how,"nobody there",c.agents[OFF].agent.nobody_there); c.submit("come on deck"); print("   then below again, nobody at any door:",c.submit("go below").text); 
b,t=st.program(); KS.read_whole(b,t); print("   back: nobody there",st.h.agent.nobody_there); st.g.driver.tick(2); print("   a tick on:",st.h.agent.nobody_there); sub(w,"come on deck"); sub(w,"go below")
print("== a yes to a kept station whose client is gone"); st,w=W(); st.b.serve("say",{"text":"Sir."}); st.b.serve("submit_order",{"text":"ask the captain may I tack ship?"}); st.b.close(); sub(w,"tell the officer Aye"); print("   leaves",st.h.agent.leaves_said(),"notices",[n[:120] for n in st.h.agent.notices if "leave" in n])
print("== the SAME model stands down and comes again within the minute, and the captain answers"); st,w=W(); st.b.serve("say",{"text":"Sir."}); st.b.serve("submit_order",{"text":"ask the captain may I tack ship?"}); st.b.serve("stand_down",{"note":"Going."}); b,t=st.program(); KS.read_whole(b,t); sub(w,"tell the officer Aye"); print("   he is told",[n[:150] for n in st.h.agent.notices if "leave" in n])
