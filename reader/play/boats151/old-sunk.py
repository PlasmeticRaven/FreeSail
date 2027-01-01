"""A save by an older build with his first ship foundered and he in her launch (she never given up there): opened here by three roads, `come aboard` tried; then, opened by its checkpoint, played on, saved again and opened by three roads. old-sunk.py K make|open DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[3],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
ROADS=('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS)
def op(f,road): return replay.load_report(f,ship_factory)[0] if road=='checkpoint' else replay.replay(json.load(open(f)),ship_factory,road=road)
def gone(w): return w.first_hull.__dict__.get('gone_from_the_sea')
if A[2]=='make':
    w,j=scene(alone=True,company=False)
    for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
    f=w.first_hull
    while not f.ship.extra.get('foundered'): w.run(60)
    w.run(60); say(w,'go to the launch'); [say(w,o) for o in ('give way','steer east')]; w.run(180); replay.save_and_say(w,O/'left-late.json'); print(at(w),gone(w)); say(w,'come alongside the Juno'); w.run(1500); print(at(w),gone(w)); replay.save_and_say(w,O/'aboard-juno.json')
else:
    for f in sorted(O.glob('*.json')):
        if 'again' in f.name: continue
        for road in ROADS:
            try: w=op(f,road)
            except Exception as z: print('==',f.stem,road,'REFUSED',str(z)[:300]); continue
            print('==',f.stem,road,w.clock.tick,at(w),'gone',gone(w)); w.run(120); print('   two minutes on: gone',gone(w),list(w.hulls)); say(w,'come aboard'); w.run(600); print('  ',at(w)); news(w,w.clock.tick-720,8); say(w,'where am I'); census(w,'then')
            g=O/f'{f.stem}-again-{str(road)[:5]}.json'; replay.save_and_say(w,g); L=lambda x:[(e.tick,e.kind,e.text) for h in x.hulls.values() for e in h.log]; w.run(600)
            for r2 in ROADS:
                try: x=op(g,r2); x.run(w.clock.tick-x.clock.tick); print('      saved again, by',r2,'same place',at(x)==at(w),'every log the same',L(x)==L(w),'gone',gone(x))
                except Exception as z: print('      saved again, by',r2,'REFUSED',type(z).__name__,str(z)[:300])
