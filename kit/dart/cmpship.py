import json,os,sys
from collections import Counter
S="/scratch/p147/sweep/"
def cmp(a,b,n,show=5):
    pa,pb=S+f"{a}-{n}.json",S+f"{b}-{n}.json"
    if not (os.path.exists(pa) and os.path.exists(pb)): return
    A,B=json.load(open(pa)),json.load(open(pb))
    ea=[tuple(e) for e in A["events"]]; eb=[tuple(e) for e in B["events"]]
    x=Counter(ea); y=Counter(eb); out=sorted((x-y).elements()); inn=sorted((y-x).elements())
    print(f"{n}: {a} {A['digest']} -> {b} {B['digest']} lines {len(ea)} {len(eb)} gone {len(out)} new {len(inn)} end same {A['end']==B['end']}")
    if out or inn:
        for e in out[:show]: print("   -",e[0],e[2],e[3][:170])
        for e in inn[:show]: print("   +",e[0],e[2],e[3][:170])
N=("prize-home","merchant-schooner-plymouth","merchant-ship","lugger-roscoff","dispatches-falmouth","merchant-brig","merchant-cutter","smack-falmouth","the-channel-observed","channel-east","spithead","blockade")
for p in sys.argv[1:]:
    a,b=p.split(":")
    for n in N: cmp(("h0" if a=="harb" and n in("channel-east","spithead","blockade") else a),b,n)
