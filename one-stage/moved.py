# what moved in each day: the join against each of its two sides. moved.py JOIN SIDE_A SIDE_B [DAY...]
import sys,json,difflib,os
S=os.path.dirname(os.path.abspath(__file__))+"/logs/"; J,A,B=sys.argv[1:4]; days=sys.argv[4:] or ["stranger","gale","lee","thick","privateer","day5a","passage","schooner","cruise","merchant","intent","fake"]
def rd(t,d):
    p=f"{S}{t}/{d}.log"
    return [json.loads(l) for l in open(p,encoding="utf-8")] if os.path.exists(p) else None
def key(e): return (e.get("tick"),e.get("kind"),e.get("text") or e.get("message") or "")
def fin(t,d):
    try: return json.loads(open(f"{S}{t}/{d}.out",encoding="utf-8").read().strip().splitlines()[-1])
    except Exception: return {}
for d in days:
    j=rd(J,d); f=fin(J,d)
    if not f: print(f"## {d}: not sailed on {J}"); continue
    print(f"## {d}: join {f['digest']} {f['lines']} lines, tick {f['tick']}")
    for t in (A,B):
        o=rd(t,d); g=fin(t,d)
        if not g: print(f"  {t}: not sailed"); continue
        a,b=[key(e) for e in o],[key(e) for e in j]; sm=difflib.SequenceMatcher(None,a,b,autojunk=False); out=[];inn=[]
        same=0; data=0
        for op,i1,i2,j1,j2 in sm.get_opcodes():
            if op=="equal":
                same+=i2-i1; data+=sum(o[i1+k]!=j[j1+k] for k in range(i2-i1))
            else: out+=a[i1:i2]; inn+=b[j1:j2]
        print(f"  against {t} ({g['digest']}, {g['lines']}): {same} lines the same ({data} of them with a figure otherwise), {len(out)} out, {len(inn)} in")
        for s,l in (("-",out),("+",inn)):
            for x in l[:14]: print(f"    {s} {x[0]} {x[1]}: {x[2][:230]}")
            if len(l)>14: print(f"    {s} ... {len(l)-14} more")
