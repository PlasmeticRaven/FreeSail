"""The trunk's own saves of the merchant brig with the long-boat astern, and cut adrift before the save: is she reached; then which boat each order takes, and what the one record does with one boat out or in tow and the other wanted. reached.py K SAVES [new]"""
import sys; A=sys.argv[:]; s=open(A[1]+'/old-brig.py').read().split("CASES=")[0]; sys.argv=[A[0],A[1],'x','/tmp']; exec(s)
def show(w): d=st(w); d.pop('tow'); return d|dict(drag=bool(w.players.ship.extra.get('boat_in_tow')))
def go(w,os_,k=900):
    for o in os_:
        t=w.clock.tick; say(w,o); w.run(k); print('      ',show(w),[e.text[:130] for e in w.players.log if e.tick>=t and 'boat' in e.text and not e.text.startswith('Order')][-2:],flush=True)
if 'new' not in A:
    for o in ('hoist in the boat','hoist in the long-boat','cut the long-boat adrift','cut the boat adrift','the boat'):
        for how in ('checkpoint',):
            w,r=replay.load_report(pathlib.Path(A[2])/'astern.json',ship_factory); print('== astern,',r.how,show(w)); go(w,[o,'veer the boat astern'])
    w,r=replay.load_report(pathlib.Path(A[2])/'lost.json',ship_factory); print('== cut adrift before the save',r.how,show(w)); w.run(3000); print('   later',show(w)); go(w,['the boat','go to the boat','hoist in the long-boat','send the boat ashore'])
else:
    w0=brig(); c=lambda: replay.trial_copy(w0,raising=True)
    for o in ('lay out the kedge to the north','veer the boat astern','send the boat ashore','send the boat to the Juno with the mate','send the boat to the Juno with two hands','send the long-boat ashore','send the jolly boat ashore','send the long-boat to the Juno with the mate','send the pinnace ashore','veer the jolly boat astern','go to the boat','go to the long-boat'):
        print('==',o); go(c(),[o],300)
    print('== the long-boat astern, the jolly boat on an errand, then the long-boat wanted'); w=c(); go(w,['veer the boat astern','send the boat to the Juno with the mate']); w.run(1500); print('   home',show(w)); f=pathlib.Path('/tmp')/f'reached-{A[3]}.json'; replay.save_and_say(w,f); go(w,['hoist in the boat','hoist in the long-boat']); w,r=replay.load_report(f,ship_factory); print('   the same, saved and opened',r.how,show(w)); go(w,['cut the long-boat adrift','the boat'])
    print('== the jolly boat lost: can the long-boat work'); w=c(); say(w,'send the boat to the Juno with the mate'); w.run(300); W(w,'aboard: the boat swamped'); print('  ',show(w)); go(w,['lay out the kedge to the north','go to the long-boat'])
    print('== the jolly boat away: the long-boat wanted'); w=c(); say(w,'send the boat to the Juno with the mate'); w.run(300); go(w,['lay out the kedge to the north','veer the boat astern','go to the long-boat','recall the boat'],300)
