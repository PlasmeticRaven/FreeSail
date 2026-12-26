"""The 42 captains, old beside new: cmp42.py OLD NEW. Class, minute, miles from the anchorage, fathoms."""
import re,sys
from collections import Counter
def rd(f):
    R={}
    for l in open(f):
        m=re.match(r"## \S+ in (\S+) \S+ w(\d+) h(\d+) \| (.*?) at minute (\d+) \| anchored (\w+) \| ([\d.]+) nm from the road ([\d.]+) from the anchorage in (-?\d+) fm",l)
        if m: R[(m[1],int(m[2]),int(m[3]))]=(m[4],int(m[5]),m[6]=='True',float(m[8]),int(m[9]))
        elif l.startswith('##'): print("?",l[:150])
    return R
a,b=rd(sys.argv[1]),rd(sys.argv[2])
def c(v): return 'AGROUND' if v[0]=='AGROUND' else 'in port' if 'at anchor in' in v[0] else 'anchored off' if v[2] else 'under way'
ks=sorted(k for k in a if k in b); print(len(a),len(b),'only one side:',sorted(set(a)^set(b)))
print('old',dict(Counter(c(a[k]) for k in ks))); print('new',dict(Counter(c(b[k]) for k in ks)))
for k in ks:
    x,y=a[k],b[k]
    if x==y: print(k,'same',c(x),x[1:]); continue
    print(k,c(x),x[1],x[3],x[4],'->',c(y),y[1],y[3],y[4],'  *' if c(x)!=c(y) else '')
