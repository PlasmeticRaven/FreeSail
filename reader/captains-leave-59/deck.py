# ruff: noqa
"""The deck as the captain goes below: the officer paused, ashore, kept with nobody behind, his session gone; the other roads below (bed, a boat); who has it after."""
import sys,tempfile,traceback
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import tests.test_captains_leave_153 as T
from freesail.agents.agent import OFFICER
def sub(w,o,actor="captain"): e=w.submit(o,actor=actor); print(f"    {o!r} ->",e.kind,e.text[:200]); return e
def who(w): print("      who has the deck:",w.submit("who has the deck").text[:200])
def s(f):
    print("==",f.__doc__)
    try: f()
    except Exception: traceback.print_exc(limit=-2,file=sys.stdout)
def a():
    "paused"
    w,h=T._seated(); sub(w,"pause the officer"); print("    state",h.agent.state); sub(w,"go below"); print("    deck",h.agent.deck); who(w); sub(w,"come on deck")
def b():
    "the roads to bed"
    for o in ("turn in","go to bed","go to my cabin","go to the cabin","go to sleep"): w,h=T._seated(); sub(w,o); print("    where",w.people.captain.where,"deck",h.agent.deck)
def c():
    "the captain goes over the side: a boat, ashore"
    w,h=T._seated(); sub(w,"heave to"); w.run(300); sub(w,"go to the launch"); print("    deck",h.agent.deck)
def d():
    "a chat client's officer whose client is gone, the station kept"
    import test_kept_seat as KS
    st=KS.Seated(Path(tempfile.mkdtemp())); w=st.g.driver.world; sub(w,"I have the deck"); st.b.close(); h=st.h; print("    kept",st.seat.kept_until is not None,"released",h.agent.released); sub(w,"go below"); print("    deck",h.agent.deck); who(w); st.g.driver.tick(2400); print("    after forty minutes: released",h.agent.released,"deck",h.agent.deck,[e.text[:160] for e in w.log if "line was lost" in e.text or "deck" in e.text][-3:]); who(w)
def e():
    "asleep by the game's own needs, and waking: nobody has the deck; then he wakes"
    w,h=T._seated(); p=w.stations.holder(OFFICER); p.needs.asleep="turned in"; sub(w,"go below"); p.needs.asleep=""; w.run(60); print("    woken: deck",h.agent.deck); who(w); sub(w,"you have the deck"); print("    deck",h.agent.deck)
if __name__=="__main__":
    for f in (a,b,c,d,e): s(f)
