# cmp54.py DAY..: where the two logs of a day part, and her ground, backings, and end on each
import sys,json,collections
S='SCRATCH/out54/'
K=('ship.aground','ship.aback','sail.backed','ship.boxed_off','ship.wore','ship.tacked','ship.missed_stays','evolution.failed','order.rejected','lookout.land_ahead','ship.anchored','ship.brought_up','captain.state')
for d in sys.argv[1:]:
    A,B=(json.load(open(f'{S}{t}-{d}.json')) for t in('b0','gm')); a,b=A['log'],B['log']
    g=lambda e:(e['tick'],e['kind'],e['text']) if isinstance(e,dict) else (e[0],e[1],e[3])
    a,b=[g(e) for e in a],[g(e) for e in b]
    print('=====',d,A['digest'],B['digest'],len(a),len(b)); i=next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),None)
    if i is not None:
        for x in a[max(0,i-2):i+5]: print('  -',x[0],x[1],x[2][:200])
        for x in b[max(0,i-2):i+5]: print('  +',x[0],x[1],x[2][:200])
    for m,L in(('old',a),('new',b)): c=collections.Counter(e[1] for e in L); print(m,{k:c[k] for k in K})
    for m,L,T in(('old',a,A['track']),('new',b,B['track'])): print(m,'end',T[-1],[(e[0],e[2][:110]) for e in L if e[1] in('ship.aground','ship.anchored','ship.brought_up')][-6:])
    print('rows',A.get('row'),'\n    ',B.get('row'))
