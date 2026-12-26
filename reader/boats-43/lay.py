# ruff: noqa
"""Two files of first.py laid side by side. python lay.py a.json b.json"""
import sys, json
a,b=[json.load(open(p)) for p in sys.argv[1:3]]
for s in sorted(set(a)|set(b)):
    x,y=a.get(s,{}),b.get(s,{})
    if set(x)!=set(y): print(s,"ships differ",list(x),list(y))
    for h in x:
        if h not in y: continue
        p,q=x[h]["lines"],y[h]["lines"]; same=p==q; pos="place the same" if x[h]["at"]==y[h]["at"] else f"PLACE {x[h]['at']} {y[h]['at']}"
        print(f"{s:14} {h:20} log {'the same' if same else 'DIFFERS'} | {pos}")
        if not same:
            pp,qq=[tuple(l) for l in p],[tuple(l) for l in q]
            for l in [l for l in pp if l not in qq][:5]: print("      only the first :",l[0],l[1],l[2][:150])
            for l in [l for l in qq if l not in pp][:5]: print("      only the second:",l[0],l[1],l[2][:150])
