import sys; sys.path[:0]=["."]; sys.path.insert(0,"/tmp/claude-0/s/189813301343/scratchpad/p71")
import gs; from pathlib import Path; gs.OUT=Path("/tmp/claude-0/s/189813301343/scratchpad/p74/o")
from foe import go; TAG=sys.argv[1]
for d,o,g in ((100,True,"none"),(310,True,"low"),(1450,True,"high"),(1600,True,"high"),(400,False,"low")):
    w,b=go("france","british",d,o); gs.shot(w,f"{TAG}-foe{d}",deg=b,glass=g)
