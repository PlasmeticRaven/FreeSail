"""The captain is aboard the Juno when his own ship, the game's first, founders. Nothing moved by a probe: a save, by the three roads; then 'follow' of the ship he is in. juno-aboard.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
[say(w,o) for o in ('go to the launch','come alongside the Juno')]; w.run(500); print('  ',w.clock.tick,at(w)); save(w,'ja-before')
f=w.first_hull
for k in range(90):
    if f.ship.extra.get('foundered'): break
    w.run(60)
w.run(120); print('  ',w.clock.tick,at(w),'gone',f.__dict__.get('gone_from_the_sea')); save(w,'ja-after')
for x in ('Juno','the Juno','Raven','Juno','the Juno'):
    try: print('   follow',x,':',w.follow(x).text[:160])
    except Exception as z: print('   follow',x,'REFUSED',str(z)[:200])
    w.run(60); print('      ',at(w))
save(w,'ja-followed'); print('ended well')
