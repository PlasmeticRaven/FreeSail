# ruff: noqa
"""The client gone and back by the real road: is the game told that somebody is there again?"""
import sys,tempfile
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_kept_seat as KS
from freesail.agents import kept
for yes in (False,True):
    st=KS.Seated(Path(tempfile.mkdtemp())); w=st.g.driver.world; w.submit("I have the deck"); st.b.serve("say",{"text":"Sir."}); st.b.serve("submit_order",{"text":"ask the captain may I tack ship?"}); st.b.close(); st.g.driver.tick(1); print("== gone: nobody there",st.h.agent.nobody_there,"kept",kept.is_kept(st.h))
    if yes: print("   ",w.submit("tell the officer Aye").text[-110:])
    b,t=st.program(); 
    for n,a in (("get_brief",{}),("state",{}),("stand_by",{"until":"eight bells"})):
        r=KS.read_whole(b,b.serve(n,a)); print("   ",n,"->",r[:90].replace("\n"," "),"| tells of the yes:", "this once" in r or ": Aye" in r, "| kept",kept.is_kept(st.h),"nobody there",st.h.agent.nobody_there)
    st.g.driver.tick(1); print("    a tick on: nobody there",st.h.agent.nobody_there,"| go below:",w.submit("go below").text[-60:])
