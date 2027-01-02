# lay.py DAY: the join, its successor and 675 laid line by line (difflib), what lines are other
import json,sys,difflib,collections; S='SCRATCH/out54/'
for d in sys.argv[1:]:
    L={}
    for t in('gm','b1','p1'):
        try: L[t]=[(e['tick'],e['kind'],e['text']) for e in json.load(open(f'{S}{t}-{d}.json'))['log']]
        except FileNotFoundError: continue
    for a,b in(('gm','b1'),('b1','p1')):
        if a not in L or b not in L: continue
        A,B=L[a],L[b]; ca,cb=collections.Counter(A),collections.Counter(B); o=list((ca-cb).elements()); n=list((cb-ca).elements())
        print('==',d,a,b,len(A),len(B),'out',len(o),'in',len(n),collections.Counter(x[1] for x in o),collections.Counter(x[1] for x in n))
        for x in sorted([('-',)+y for y in o]+[('+',)+y for y in n],key=lambda z:z[1])[:34]: print('  ',x[0],x[1],x[2],x[3][-330:] if b=='p1' else x[3][:170])
