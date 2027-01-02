# cmp52.py DAY..: the two logs laid side by side, every field; and the truth at each changed line
import sys,json
S='SCRATCH/out52/'
for d in sys.argv[1:]:
    A,B=(json.load(open(f'{S}{t}-{d}.json')) for t in('b0','b1')); a,b=A['log'],B['log']; n=0; ticks=[]
    print('=====',d,A['digest'],B['digest'],'lines',len(a),len(b))
    def flat(x,p=''):
        if isinstance(x,dict):
            return {k2:v2 for k,v in x.items() for k2,v2 in flat(v,p+'.'+k).items()}
        return {p:x}
    for x,y in zip(a,b):
        if x!=y:
            fx,fy=flat(x),flat(y); ks=[k for k in sorted(set(fx)|set(fy)) if fx.get(k)!=fy.get(k)]; n+=1; ticks.append(x['tick'])
            print(x['tick'],x['kind'],ks); print('    -',x['text'][:400]); print('    +',y['text'][:400])
            for k in ks:
                if k not in('.text',): print('      ',k,repr(fx.get(k))[:140],'->',repr(fy.get(k))[:140])
    print('differ',n,ticks)
    for r in B['rec']: print('  T',json.dumps({k:v for k,v in r.items()}))
    print('   other lost lines same tick set',[r['tick'] for r in A['rec']]==[r['tick'] for r in B['rec']])
