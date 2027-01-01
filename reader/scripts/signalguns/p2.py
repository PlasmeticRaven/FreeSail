import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/sg/play.py').read())
def hs(w): return [(h.shown,h.guns_fired,h.ready_at,len(h.made_ready),h.unfired_said) for h in S.player_locker(w).flying] if hasattr(S,'player_locker') else ''
if M=='raced':
    w,c=begin(loaded=R); t=w.clock.tick; q(w,O); w.run(5); q(w,'beat to quarters','cast loose the guns')
    for k in range(9): w.run(60); print('  +',w.clock.tick-t,hs(w)); state(w)
    both(w,c,t)
if M=='stale':
    w,c=begin(loose=True,loaded=R); t=w.clock.tick; q(w,O); w.run(600); q(w,'make the signal to tack')
    print(hs(w)); 
    for g in w.ship.guns.values(): g.cast_loose=False
    w.run(60); q(w,'make the signal to lie to'); w.run(500); print(hs(w)); both(w,c,t)
if M=='squad':   # a commodore by the rules with her convoy by night, a wind shift: does the company act
    from tests import test_squadrons as Q; print([x for x in dir(Q) if 'night' in x.lower()][:20])
