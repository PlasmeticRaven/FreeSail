import re,sys
vol,pat,n=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 14
import glob
p=glob.glob(f"/home/user/wt-352/docs/references/pilots/admiralty-{vol}-*")[0]; L=open(p,errors="replace").read().split("\n")
hits=[i for i,l in enumerate(L) if re.search(pat,l)]
out=set()
for h in hits:
    for j in range(h,min(len(L),h+140)):
        if re.search(r"(?i)^\W*(\w+ )?anchorages?\b.{0,40}[—.-]|best anchorage|good anchorage|anchor(age)? in",L[j]): out.add(j)
last=-99
for j in sorted(out):
    if j-last<n: continue
    last=j; print(f"[{j}]"," ".join(x.strip() for x in L[max(0,j-1):j+n] if x.strip())[:1100]); print()
