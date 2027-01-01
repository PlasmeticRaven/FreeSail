# ruff: noqa
"""Talk in the cabin and on deck, with the officer on deck: what his log reads back; and two officers' questions answered at the prompt."""
import sys; from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_one_deck_153 import _two,SECOND
from tests.test_clock_fault import _held
from freesail.agents.agent import OFFICER
from freesail.agents import tools
w,a,b=_two("you have the deck"); m=_held(w,"master"); w.run(3); w.submit("go below"); 
master=next(p for p in w.people.people if p.role=="master"); master.where="cabin"; w.submit("tell the master the secret is Brest"); w.submit("say the word is Ushant"); w.submit("come on deck"); w.submit("tell the officer the course is Corunna"); w.run(3)
for who in (OFFICER,SECOND,"master"): t=str(tools.call(w,who,"read_log",{})); print("  ",who,{k:(k in t) for k in("Brest","Ushant","Corunna")})
print("== two ask"); w,a,b=_two("you have the deck")
w.submit("ask the captain may I tack ship?",actor="the officer of the watch"); w.run(20); w.submit("ask the captain may I take in the royals?",actor="the second officer"); w.run(5)
for o in ("aye","aye","no, Mr Pearce","aye"): e=w.submit(o); print("  ",o,"->",e.kind,e.text[:170],"|",{n:(h.agent.leaves_said(),h.agent.forbidden) for n,h in w.agents.items()})
