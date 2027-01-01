# the places that end aground with the boat and not alone: aground by the five minutes, through high water
import re,glob; src=open(__import__('os').environ['S']+'/of/count2.py').read().split("for a,b,h,(k,f) in P[n::m]")[0]; W=sys.argv[6:] if False else None
exec(src); bad={l.strip() for l in open(os.environ['S']+'/of/bad.txt')}
for a,b,h,(k,f) in P:
    if f'{ship} {bank} {round(a,5)} {round(b,5)} {h} {k} {f}' not in bad: continue
    print('##',ship,bank,round(a,5),round(b,5),h,'wind',k,f)
    for tow in (0,1):
        w=mk(ship,(a,b),h,k,f); w.run(5); u0=w.ground._by_the_chart(w.position); p0=w.position
        if tow: w.submit('tow her with the boat')
        s='';hw=None;off=None
        for i in range(108):
            w.run(300); A=w.ground.aground; s+='#' if A else '.'
            if hw is None and not w.tide_state.rising: hw=i
            if off is None and not A: off=i
        u=w.ground._by_the_chart(w.position); print('   ','boat ' if tow else 'alone',s[:hw or 0]+'|HW|'+s[hw or 0:],'| aground after first off, min',5*s[off or 0:].count('#'),'| bottom at last vs first %.1f'%((u or 0)-u0),'| moved m',round(bearing_and_distance(p0,w.position)[1])); print('        ',[(e.tick//60,e.text[:95]) for e in w.log if e.kind in('boat.no_farther','ship.aground','ship.afloat','boat.points')][:7] if tow else ''); sys.stdout.flush()
