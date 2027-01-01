import json,sys,collections
n,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); A,B=(json.load(open(f'out49/{t}-{n}.json'))['log'] for t in('b0','b1'))
i=next(k for k,(x,y) in enumerate(zip(A,B)) if x!=y); print('first differs',i,A[i][0],B[i][0])
skip=('ship.leeway','clock.bell','wind.gust','sky')
for m,L in(('-',A),('+',B)):
    print('=====',m); [print(m,e[0],e[1],e[3][:185]) for e in L if a<=e[0]<=b and e[1] not in skip and not any(x in e[3] for x in('hands enough','hands to the'))]
for m,L in(('old',A),('new',B)): c=collections.Counter(e[1] for e in L); print(m,{k:c[k] for k in('ship.aground','ship.aback','ship.boxed_off','helm.box_off','ship.wore','ship.tacked','ship.missed_stays','evolution.failed','order.rejected','lookout.land_ahead')})
