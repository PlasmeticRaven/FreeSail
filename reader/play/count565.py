"""Sums fight.py's outputs: count565.py DIR [trunk]"""
import glob,sys,re,ast,collections
T=sys.argv[2] if len(sys.argv)>2 else "hash"; C=collections.Counter(); per=collections.defaultdict(collections.Counter); scn=collections.defaultdict(collections.Counter)
for f in sorted(glob.glob(sys.argv[1]+f"/*-{T}.txt")):
    L=open(f).read().splitlines(); h=L[0].split(" | ")
    if len(h)<3: print("empty",f); continue
    sc,st=h[0][3:],h[1]; n=ast.literal_eval(h[2].split("== ")[-1]); mark=None; first=None
    for l in L[1:]:
        p=[x.strip() for x in l.split(" | ")]
        if len(p)<4 or not p[2].startswith(("engage","lay")): continue
        k=collections.Counter(orders=1)
        if p[3].startswith("took"):
            who=p[3][5:]; k["foe" if "france" in who else "FRIEND"]+=1
            if p[2].startswith("engage"): mark=who
        elif p[3]=="ASKED": k["asked"]+=1; k["asked, guns on her already" if mark and "france" in mark else "asked, no mark"]+=1
        else: k["refused"]+=1; k["refused: only a friend" if "Only a friend" in l else "refused: other"]+=1
        C+=k; per[st]+=k; scn[sc]+=k
    for d in (C,per[st],scn[sc]): d["second"]+=n["second word"]; d["second failed"]+=n["second word failed"]; d["fights never on her"]+=(mark is None and n.get("fight orders",0)>0); d["fights"]+=n.get("fight orders",0)>0
print("ALL",dict(C)); [print(k,dict(v)) for k,v in per.items()]; [print(k,dict(v)) for k,v in scn.items()]
