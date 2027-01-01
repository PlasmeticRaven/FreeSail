"""The merchant brig's long-boat by her name, in a new game and in a trunk save with her towed astern. longboat.py K [SAVE]"""
import sys; A=sys.argv[:]; s=open(A[1]+'/old-brig.py').read().split("CASES=")[0]; sys.argv=[A[0],A[1],'x','/tmp']; exec(s)
def go(w,os_):
    for o in os_:
        t=w.clock.tick; say(w,o); w.run(900); print('      ',{k:v for k,v in st(w).items() if k in('name','towed','lost')},[e.text[:200] for e in w.players.log if e.tick>=t and 'boat' in e.text and not e.text.startswith('Order:')][-2:])
print('== new game'); go(brig(),['hoist out the long-boat','veer the long-boat astern','hoist in the long-boat','go to the long-boat','come alongside','send the long-boat ashore','lay out the kedge in the long-boat to the north','tow her with the long-boat'])
if len(A)>2:
    print('== a trunk save, the long-boat astern'); w,r=replay.load_report(pathlib.Path(A[2]),ship_factory); print(r.how); go(w,['hoist in the long-boat','cast off the long-boat','cut the long-boat adrift','hoist out the boat','hoist in the boat'])
