"""He is hoisted in to a sunk ship and leaves her a second time. A save by the trunk with him in her launch after she sank is opened by its checkpoint HERE (A), or the trunk plays the hoisting in itself and saves with him aboard the sunk ship (B); then he leaves her. Also (C) here from the start: may he be hoisted in at all. second-leaving.py K make|open|here DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[3],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
def st(w): f=w.first_hull; print('  ',w.clock.tick,at(w),'| gone',f.__dict__.get('gone_from_the_sea'),'hulls',list(w.hulls),flush=True)
def sunk():
    w,j=scene(alone=True,company=False)
    for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
    while not w.first_hull.ship.extra.get('foundered'): w.run(60)
    w.run(60); return w
def leave(w):
    st(w); say(w,'come aboard'); w.run(400); st(w); say(w,'where am I'); say(w,'go to the launch'); [say(w,o) for o in ('give way','steer east')]; w.run(180); st(w); news(w,w.clock.tick-600,5); say(w,'come aboard'); w.run(400); st(w); say(w,'where am I'); census(w,'end')
if A[2]=='make':
    w=sunk(); say(w,'go to the launch'); w.run(20); replay.save_and_say(w,O/'in-launch.json'); st(w); say(w,'come aboard'); w.run(600); st(w); replay.save_and_say(w,O/'aboard-again.json'); w.run(1200); replay.save_and_say(w,O/'aboard-later.json')
elif A[2]=='here':
    w=sunk(); say(w,'go to the launch'); say(w,'come aboard'); print(' (hoisted in again in the same second)'); w.run(60); leave(w); save(w,'second-here')
else:
    for f in sorted(O.glob('*.json')):
        if 'again-' in f.name or 'out-' in f.name: continue
        for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try: w=replay.load_report(f,ship_factory)[0] if road=='checkpoint' else replay.replay(json.load(open(f)),ship_factory,road=road)
            except Exception as z: print('==',f.stem,road,'REFUSED',str(z)[:200]); continue
            print('==',f.stem,road); w.run(60); leave(w); keep=O; globals()['O']=O; save(w,f'out-{f.stem}-{str(road)[:5]}')
