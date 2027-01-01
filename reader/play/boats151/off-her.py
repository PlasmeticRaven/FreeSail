"""The captain is ABOARD the game's first ship when she founders; then the drivers are moved off her (follow), or he takes to her launch late. Is he lost from the books? off-her.py K DIR CASE(follow|launch|boat)"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
CASE=A[3]; w,j=scene(alone=True,company=False)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
f=w.first_hull
for k in range(90):
    if f.ship.extra.get('foundered'): break
    w.run(60)
print('foundered',f.ship.extra.get('foundered'),at(w)); w.run(60)
if CASE=='follow': print('   follow',w.follow('Juno').text[:100])
elif CASE=='launch': say(w,'go to the launch')
else: say(w,'go to the boat')
for k in range(4):
    w.run(60); print('  ',w.clock.tick,at(w),'followed',w.followed,'gone',f.__dict__.get('gone_from_the_sea'))
news(w,int(f.ship.extra['foundered'])-1,14); census(w,'after')
for o in ('where am I','the people','the boat','come alongside the Juno','go to the cabin','go on deck','set the topsails'): say(w,o)
w.run(900); print('  ',at(w),'followed',w.followed); say(w,'where am I'); save(w,'off-'+CASE); print('ended well')
