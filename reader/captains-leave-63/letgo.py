# ruff: noqa
"""The station is LET GO (stood down) after its asking; the captain says yes."""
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
st,w=W(); st.b.serve("say",{"text":"Sir."}); st.b.serve("submit_order",{"text":"ask the captain may I tack ship?"}); st.b.serve("stand_down",{"note":"Going."}); a=st.h.agent
print("released",a.released); sub(w,"tell the officer Aye"); print("   leaves",a.leaves_said()); b,t=st.program(); KS.read_whole(b,t); print("   seated again: leaves",st.h.agent.leaves_said(),[n[:150] for n in st.h.agent.notices if "leave" in n])
