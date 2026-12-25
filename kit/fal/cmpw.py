import json,sys
from collections import Counter
S="/scratch/p147/fal/"
a,b=sys.argv[1:3]; show=int(sys.argv[3]) if len(sys.argv)>3 else 6
import os
for k in ("5b","merchant","fake","intent"):
    pa,pb=S+f"w-{a}-{k}.json",S+f"w-{b}-{k}.json"
    if not(os.path.exists(pa) and os.path.exists(pb)): print(k,"missing"); continue
    A,B=json.load(open(pa)),json.load(open(pb)); x=Counter((t,kd,tx) for t,_,kd,tx,*_ in A["lines"]); y=Counter((t,kd,tx) for t,_,kd,tx,*_ in B["lines"])
    out=sorted((x-y).elements()); inn=sorted((y-x).elements())
    print(f"== {k}: {A['digest'][:16]} -> {B['digest'][:16]} lines {len(A['lines'])} {len(B['lines'])} out {len(out)} in {len(inn)} end same {A.get('end')==B.get('end')}")
    for e in out[:show]: print("   -",e[0],e[1],e[2][:190])
    for e in inn[:show]: print("   +",e[0],e[1],e[2][:190])
