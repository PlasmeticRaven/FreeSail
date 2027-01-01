import re,glob
S="/tmp/claude-0/s/268865888708/scratchpad/fo/"; rep=new=0; per={}
for f in sorted(glob.glob(S+"*-hash.txt")):
    mark=None; asked=[]
    for l in open(f):
        p=[x.strip() for x in l.split(" | ")]
        if len(p)<4 or not p[2].startswith(("engage","lay")): continue
        if p[2].startswith("engage") and p[3].startswith("took"): mark=p[3][5:]
        if p[3]=="ASKED":
            asked.append((int(p[1]),"repeat" if mark else "first"))
            if mark: rep+=1
            else: new+=1
    if asked: per[f[len(S):-9]]=asked
print("asked with the guns on a mark already:",rep,"| before any:",new)
for k,v in per.items(): print(k,len(v),[a for a,_ in v])
