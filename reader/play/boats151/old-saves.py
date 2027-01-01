"""Saves made on the trunk with a boat away in every way it knows, opened by the tree under this, and the boat brought home. old-saves.py K make|open DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[3],'none']; src=open(A[1]+'/boat-alone.py').read().split("if __name__")[0]; exec(src)
CASES={'in-the-launch':['go to the launch','give way','steer east'],'pulling-for-the-quay':['go to the launch','give way','pull for the quay'],'man-across':['send the boat to the Juno with Mr Pearce'],'ashore':['send the boat ashore with Mr Ward'],'kedge':['lay out the kedge to the north'],'coming-alongside':['go to the launch','give way','come alongside the Juno']}
if A[2]=='make':
    for n,os_ in CASES.items():
        w,j=scene(); [say(w,o) for o in os_]; w.run(200); print(replay.save_and_say(w,O/(n+'.json')))
    # a company turned over by the boat, in the middle
    w,j=scene(); say(w,'transfer ten hands to the Juno by the boat'); say(w,'transfer ten hands to the Juno'); w.run(200); replay.save_and_say(w,O/'transfer.json'); count(w,j,'made')
else:
    for f in sorted(O.glob('*.json')):
        for road in ('checkpoint','transcript','acts'):
            try:
                if road=='checkpoint': w,r=replay.load_report(f,ship_factory); how=r.how
                else: w=replay.replay(json.loads(f.read_text()),ship_factory,road=dict(transcript=replay.BY_TRANSCRIPT,acts=replay.BY_ACTS)[road]); how=road
            except Exception as z: print(f.stem,road,'REFUSED',type(z).__name__,str(z)[:260]); continue
            print('==',f.stem,how,w.clock.tick); j=w.hulls['juno']; t=w.clock.tick
            if w.own is not w.players: say(w,'come alongside')
            for k in range(120):
                w.run(60)
                if w.own is w.players and not w.players.dealings.boat.away: break
            census(w,'the boat home'); print('    hands',hands(w.players),hands(j),'|',at(w)[:140],'| last:',[(e.tick,e.text[:110]) for e in w.players.log if e.tick>t and e.kind.startswith(('boat','company','person'))][-3:])
