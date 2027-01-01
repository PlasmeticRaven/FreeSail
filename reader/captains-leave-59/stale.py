# ruff: noqa
"""A yes long after the asking; after another holder has come; after the thing asked was done by the captain himself; the two doors' silence; a model captain's `tell`."""
import sys,tempfile
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import tests.test_captains_leave_153 as T
from freesail.agents import tools
from freesail.agents.agent import OFFICER
ask=lambda w,q="may I tack ship?": w.submit("ask the captain "+q,actor=T.HIS)
def out(w,h,n,yes="Very well"): e=w.submit("tell the officer "+yes); print(f"== {n}:",e.text[-130:],"| leaves",T._leaves(h))
w,h=T._seated(); ask(w); w.run(8*3600); out(w,h,"eight hours after")
w,h=T._seated(); ask(w,"may I set the royals?"); w.submit("set the royals"); w.submit("take in the royals"); out(w,h,"the captain has set them and taken them in himself since")
import test_kept_seat as KS
st=KS.Seated(Path(tempfile.mkdtemp())); w=st.g.driver.world; w.submit("I have the deck"); st.b.serve("say",{"text":"Aye."}); st.b.serve("submit_order",{"text":"ask the captain may I tack ship?"}); print("   last talk:",[e.text[:90] for e in w.log if e.kind in("agent.asked","agent.told")][-1:]); st.b.serve("stand_down",{"note":"Going."}); b=st.g.bridge(wait=0.0) if False else st.program()[0]; KS.read_whole(b,b.serve("get_brief",{})); h=w.agents[OFFICER]; print("   seatings",h.agent.seatings,"released",h.agent.released); out(w,h,"another seating since the asking")
w,h=T._seated(); ask(w); w.submit("I have the deck") ; out(w,h,"Aye to an officer, then the deck given","Aye"); w.submit("you have the deck"); print("   leaves kept",T._leaves(h)); print("   refused reason w/o deck after use:",end=" "); w.submit("tack ship",actor=T.HIS); print(T._leaves(h),[e.text[:110] for e in w.log][-2:])
