"""The captain is ashore when his ship, the game's first, founders in the road; he orders 'come aboard'. ashore-then.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
f=w.first_hull; say(w,'go ashore')
for k in range(90):
    if f.ship.extra.get('foundered'): break
    w.run(60)
w.run(900); v=f.vessel; print('foundered',f.ship.extra.get('foundered'),'now',w.clock.tick,at(w),'done',v.done,'gone',f.__dict__.get('gone_from_the_sea'))
for o in ('where am I','the news','come aboard'): say(w,o)
t=w.clock.tick; w.run(3600); news(w,t,14); print('  ',w.clock.tick,at(w),'done',v.done,'gone',f.__dict__.get('gone_from_the_sea'))
for o in ('where am I','the ship','set the topsails'): say(w,o)
print('ended well')
