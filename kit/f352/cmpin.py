import re
S='/tmp/claude-0/s/090418368502/scratchpad/p147/f352/'
def rd(f):
    R={}
    for l in open(S+f):
        m=re.match(r"## \S+ in (\S+) \S+ w(\d+) h\d+ \| (.*?) at minute (\d+) \| anchored (\w+) \| ([\d.]+) nm from the road ([\d.]+) from the anchorage in (-?\d+) fm",l)
        if m: R[(m[1],int(m[2]))]=(m[3],int(m[4]),m[5]=='True',float(m[7]),int(m[8]))
        else: print("?",l[:150])
    return R
a,b=rd('in3-wt-352b.txt'),rd('in3-wt-352.txt')
def c(v): return 'AGROUND' if v[0]=='AGROUND' else 'in port' if 'at anchor in' in v[0] else 'anchored off' if v[2] else 'under way'
from collections import Counter
ks=[k for k in a if k in b]
print(len(a),len(b),Counter(c(a[k]) for k in ks),Counter(c(b[k]) for k in ks))
for k in sorted(ks): print(k,c(a[k]),a[k][1],a[k][3],a[k][4],'->',c(b[k]),b[k][1],b[k][3],b[k][4],'' if c(a[k])==c(b[k]) else '  *')
