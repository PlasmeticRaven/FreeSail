"""The captain takes to the launch AFTER his ship (the game's first) has foundered under him, and then orders 'come aboard'. back-to-her.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
f=w.first_hull
for k in range(90):
    if f.ship.extra.get('foundered'): break
    w.run(60)
def st(): 
    v=f.__dict__.get('vessel'); sv=w.sea_vessels; print('  ',w.clock.tick,at(w),'| gone',f.__dict__.get('gone_from_the_sea'),'followed?',f.is_followed,'done',getattr(v,'done',None),'in the sea\'s list',any(x is v for x in sv.vessels),'afloat in the list',[x.id for x in sv.vessels])
print('foundered',f.ship.extra['foundered']); st(); w.run(60); st(); say(w,'go to the launch'); w.run(120); st()
for o in ('give way','steer east'): say(w,o)
w.run(180); st(); say(w,'come aboard'); w.run(400); st(); news(w,w.clock.tick-400,10)
for o in ('where am I','the people','the ship','go to the cabin','weigh anchor'): say(w,o)
print('ended well')
