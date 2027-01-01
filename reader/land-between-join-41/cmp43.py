import json,difflib
for d in ('merchant','fake','intent','cruise'):
    try: a,b=(json.load(open(p)) for p in(f'out39/b1-{d}.json',f'out43/gm-{d}.json'))
    except OSError as e: print(d,'not yet'); continue
    print('####',d,a['digest'],b['digest'],len(a['log']),len(b['log']),'kinds, ticks and actors same',[e[:3] for e in a['log']]==[e[:3] for e in b['log']]); n=0
    for x,y in zip(a['log'],b['log']):
        if x!=y: n+=1; print('  -',x[0],x[1],x[3]); print('  +',y[0],y[1],y[3])
    print('   lines that differ',n)
