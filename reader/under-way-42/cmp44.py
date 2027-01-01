import json,sys,difflib
d=sys.argv[1]; A,B=(json.load(open(f'out44/{t}-{d}.json')) for t in('b0','b1')); A,B=(x['log'] if isinstance(x,dict) else x for x in(A,B)); print(d,len(A),len(B))
i=next((k for k,(x,y) in enumerate(zip(A,B)) if x!=y),None); print('first differing index',i)
for x in A[max(0,i-3):i+int(sys.argv[2])]: print('  -',x[0],x[1],x[3][:200])
print()
for x in B[max(0,i-3):i+int(sys.argv[2])]: print('  +',x[0],x[1],x[3][:200])
import collections
for n,L in(('old',A),('new',B)): c=collections.Counter(e[1] for e in L); print(n,{k:c[k] for k in('ship.aground','ship.aback','sail.backed','ship.boxed_off','helm.box_off','ship.wore','ship.tacked','ship.missed_stays','ship.hove_to','evolution.failed','order.rejected')})
