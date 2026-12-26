import re,collections,sys
for f in sys.argv[1:]:
    c=collections.Counter(); n=0
    for l in open('/KIT/std/'+f):
        m=re.match(r'\S+\s+(in|out) (\w+)\s+\S+ wind\s+(\d+) hour\s+([\d.]+) drift\s+(-?\d+) \| (.{11})',l)
        if m: c[m[1],m[2],int(m[5]),m[6].strip()]+=1; n+=1
    print('==',f,n)
    R=['out','berth','anchored','still at it','no conn','AGROUND','lost before']
    print('   %-22s'%'given her'+''.join('%12s'%r for r in R))
    for k in sorted({x[:3] for x in c}): print('   %-22s'%(' '.join(map(str,k)))+''.join('%12s'%(c[(*k,r)] or '.') for r in R))
