import re,sys
from collections import Counter
def rd(p):
    d={}
    for l in open(p):
        m=re.search(r'out\s+(\S+)\s+(\S+)\s+wind\s+(\d+)\s+hour\s+(\S+)\s+drift\s+(\S+)\s+\|\s+(.*?)\s*\|',l)
        if m:
            k=m.groups()[:5]; t=m.group(6); w=t.split(' at ')[0].strip(); d[k]=(re.split(r'\s{2,}| at ',t)[0].strip(),re.sub(r'\s+',' ',t))
    return d
A=[rd(p) for p in sys.argv[1:]]
a,b=A[0],A[-1]
print([len(x) for x in A]); print(Counter((a[k][0],b[k][0]) for k in a if k in b))
for k in b:
    if b[k][0].startswith('AGROUND') : print(' '.join(k),*(' || '+x[k][1] for x in A))
print('out before and not now')
for k in b:
    if a[k][0]=='out' and b[k][0]!='out': print(' '.join(k),*(' || '+x[k][1] for x in A))
