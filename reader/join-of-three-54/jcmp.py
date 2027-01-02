import json,sys
S='SCRATCH/out54/'
for d in sys.argv[1:]:
    for t in('b0','gm'):
        D=json.load(open(f'{S}{t}-{d}.json')); L=D['log']; print('##',t,d,D['digest'],len(L),D['row']['ended_by'],D['row']['ended_tick']); print('   ',[m.get('words') for m in D['row']['measures']])
        T=D['track']; print('    track',[x for x in T if x[0]%7200<300][:40],T[-1])
        for e in L:
            if e[1] in('ship.aground','ship.anchored','ship.aboard','ship.bilged','ship.floated','captain.state') : print('     ',e[0],e[1],e[3][:150])
