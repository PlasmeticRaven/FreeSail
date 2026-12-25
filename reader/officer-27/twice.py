# ruff: noqa
"""Is an answer heard twice in the replay of a save of this build? The officer's own words and leave
in play, by checkpoint and by replay; the answer the last thing done, and with more after it."""
import sys, shutil
from pathlib import Path
sys.argv=["x","none",sys.argv[1]]; d=Path(sys.argv[2])
import answers as A, officer_scenes as X
from freesail.agents.harness import holder_of
from freesail.core import replay
from freesail.api.session import ship_factory
def state(w):
    a=holder_of(w,X.O).agent; return dict(bidden=a.bidden,leaves=a.leaves,ordered=a.ordered,upto=a.heard_upto)
d.mkdir(exist_ok=True)
CASES={"no_last":("you may tack ship","No, do not tack ship",[],0),"yes_last":(None,"Yes, tack ship",[],0),
"yes_then_belay":(None,"Yes, tack ship",["tell the officer belay that"],0),"yes_then_belay_later":(None,"Yes, tack ship",["tell the officer belay that"],700),
"no_then_may":("you may tack ship","No, do not tack ship",["you may tack ship"],0),"belay_answer":("tell the officer to set the royals","Belay that",["tell the officer to tack ship"],400)}
for n,(first,ans,after,run) in CASES.items():
    A.SC[n]=("M",first,ans); w=A.play(n)
    for x in after: w.submit(x)
    w.run(run+1); p=d/f"{n}.json"; replay.save_to_file(w,p); q=d/f"{n}-r.json"; shutil.copy(p,q)
    c,_=replay.load_report(p,ship_factory); v,r=replay.load_report(q,ship_factory,replay_anyway=True)
    a,b,e=state(w),state(c),state(v)
    print(n,"checkpoint same",a==b,"| replay same",a==e,"digest",w.log.digest()==v.log.digest(),"|",[x[1] for x in a["leaves"] or ()],[x[1] for x in e["leaves"] or ()]); 
    if a!=e: print("   play",a["bidden"],a["upto"],"\n   replay",e["bidden"],e["upto"])
