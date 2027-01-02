"""V73: the frigate by states. From a tree's root; TAG names the output."""
import sys; sys.path[:0]=["."]; sys.path.insert(0,"/tmp/claude-0/s/189813301343/scratchpad/p71")
import gs,math
from pathlib import Path
from datetime import datetime
TAG=sys.argv[1]; gs.OUT=Path("/tmp/claude-0/s/189813301343/scratchpad/p74/o")
w=gs.world(wind=14); gs.say(w,"set plain sail"); w.run(900); gs.say(w,"trim for close hauled"); gs.say(w,"full and by"); w.run(900)
def s(n,*a,**k): gs.shot(w,f"{TAG}-{n}",*a,**k)
s("orb90",90,orbit=True); s("orb270",270,orbit=True); s("qd0",0); s("qd60",60); s("qd300",300); s("top0",0,place="tops"); s("top180",180,place="tops"); s("top90",90,place="tops")
gs.say(w,"beat to quarters"); w.run(900); gs.say(w,"cast loose the guns"); w.run(600); gs.say(w,"run out the guns"); w.run(600); s("guns-orb60",60,orbit=True); s("guns-qd30",30)
