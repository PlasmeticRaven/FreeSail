# ruff: noqa
"""Two officers and the deck: random orders of every road that moves it; after each, how many have it; nobody awake with it as the captain sleeps or is below, where an officer could; then the two replays and the checkpoint. argv: seeds"""
import sys,json,random,tempfile
from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_one_deck_153 import _two,SECOND,_has_it
from tests.test_captains_leave_153 import _tired
from freesail.agents.agent import OFFICER
from freesail.agents import kept
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.needs import needs_of
C=["you have the deck","second officer, you have the deck","I have the deck","go below","come on deck","sleep","tell the officer do not tack ship","you may work the ship","pause the officer of the watch","resume the officer of the watch","pause the second officer","resume the second officer","Mr Pascoe, you have the deck","go to the gunroom","go aloft","T1800","T5","Khead","Ksecond","Uhead","Usecond","stand down the second officer","officer of the watch, you have the deck","go ashore"]
bad=0
for seed in range(*map(int,sys.argv[1:3])):
    R=random.Random(seed); w,a,b=_two(); trail=[]; hs={OFFICER:a,SECOND:b}; poked=False
    for i in range(22):
        o=R.choice(C); t=""
        if o[0] in "T" and o[1:].isdigit(): w.run(int(o[1:]))
        elif o in("Khead","Ksecond"): h=a if o=="Khead" else b; (not h.agent.released) and kept.keep(h,True); w.run(1); poked=True
        elif o in("Uhead","Usecond"): h=a if o=="Uhead" else b; (not h.agent.released) and kept.keep(h,False); w.run(1); poked=True
        else: t=w.submit(o).text
        trail.append((o,t[:130])); n=_has_it(w); cap=w.people.captain
        if len(n)>1: print("TWO",seed,n,trail[-4:]); bad+=1; break
        asleep=bool(needs_of(cap).asleep); free=[k for k,h in hs.items() if not h.agent.released and not h.agent.paused and not getattr(h.agent,"nobody_there",False)]
        if asleep and not n and free and o=="sleep" and "rested" not in t and "not carried" not in t: print("ASLEEP, NOBODY",seed,free,trail[-4:]); bad+=1
        if o=="go below" and "nobody has it" in t and free: print("BELOW, NOBODY",seed,free,trail[-3:]); bad+=1
    for h in hs.values():
        if h.agent.released and h.agent.deck: print("RELEASED WITH IT",seed); bad+=1
    d=json.loads(json.dumps(w.save())); out=[]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        c=replay.replay(d,ship_factory,road=r); out.append(c.log.digest()==w.log.digest() and _has_it(c)==_has_it(w) and all(c.agents[k].agent.forbidden==w.agents[k].agent.forbidden for k in hs))
    p=Path(tempfile.mkdtemp())/"x.json"; replay.save_to_file(w,p,checkpoint=True); c,rep=replay.load_report(p,ship_factory); out.append(rep.how=="checkpoint" and _has_it(c)==_has_it(w))
    print(".",end="",flush=True)
    if not all(out): print("ROADS",seed,out,"kept by hand" if poked else "",[x[0] for x in trail]); bad+=1
print("seeds",sys.argv[1:3],"bad",bad)
