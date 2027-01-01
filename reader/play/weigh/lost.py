"""The ships lost that were not: a plain order to get under way, no course; what the captain is told, second by second, before she strikes; then the same with ONE ordinary order given at the first warning. lost.py SHIP PORT WIND HOUR KNOTS"""
import sys; A=sys.argv[:]; sys.argv=['x',A[1],A[4],A[5],A[2],'25']; exec(open(A[0].rsplit('/',1)[0]+'/sweep.py').read().split("pts='N")[0])
for cure in (None,'let go the best bower','put her about','wear ship'):
    w=begin(A[2],float(A[3])); w.submit('get under way'); n=w.clock.tick; done=None
    for k in range(4800):
        w.tick()
        if w.ground.aground: break
        if cure and done is None and any(e.tick==w.clock.tick and e.kind in('lookout.land_ahead','port.pilot_warns') for e in w.log): done=w.clock.tick; e=w.submit(cure)
    un=next((e.tick for e in w.log if e.kind=='ship.under_way'),None)
    print(f"== {A[1]} {A[2]} wind {A[3]} cure {cure} given {done} {(e.kind,e.text[:150]) if done else ''}: {'AGROUND' if w.ground.aground else 'afloat, at anchor' if w.at_anchor else 'afloat'} at {w.clock.tick}, under way {un}",flush=True)
    if cure is None:
        for e in w.log:
            if e.tick>=n and e.kind.startswith(('evolution.st','evolution.f','lookout.land','ship.','port.','anchor','evolution.no','get')) and 'leeway' not in e.kind: print('    ',e.tick,e.kind,e.text[:230])
