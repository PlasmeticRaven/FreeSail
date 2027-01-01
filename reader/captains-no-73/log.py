import sys; from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_one_deck_153 import _two,SECOND
from tests.test_clock_fault import _held
from freesail.agents.agent import OFFICER
from freesail.agents import tools
w,a,b=_two("you have the deck"); m=_held(w,"master"); w.run(3); w.submit("go below"); 
next(p for p in w.people.people if p.role=="master").where="cabin"; w.submit("tell the master the secret is Brest"); w.submit("say the word is Ushant"); w.submit("come on deck"); w.submit("tell the officer the course is Corunna"); w.run(3)
for who in (OFFICER,SECOND,"master"):
    for args in ({},{"since":"10 minutes"},{"since_tick":0}):
        t=str(tools.call(w,who,"read_log",args)); print("  ",who,args,{k:(k in t) for k in("Brest","Ushant","Corunna")},t[:60].replace("\n"," "))
for e in list(w.log)[-9:]: print("     ",e.kind,e.text[:80],{k:v for k,v in (e.data or {}).items() if k in("heard_by","speaker","station")})
