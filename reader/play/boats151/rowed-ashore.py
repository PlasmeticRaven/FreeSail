"""He is being rowed ashore in her boat ('go ashore') when she founders, and the player is looking at another ship (`follow Raven`), or not. Is he ever landed? rowed-ashore.py K DIR first|second look|stay [save] [back: he has landed, and is being rowed back to her as she founders]"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False)
if A[3]=='second':
    W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
    while str(bowen(w).hull)!='juno': w.run(30)
    say(w,'take command of her'); w.run(60)
f=w.hulls['juno'] if A[3]=='second' else w.first_hull
def seams(): [w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE) for k in range(900)]
if 'back' not in A: seams()
def st(tag): b=f.dealings.boat; print('  ',tag,w.clock.tick,at(w),'| gone',f.__dict__.get('gone_from_the_sea'),'hulls',list(w.hulls),'| her boat away',b.away,b.phase,flush=True)
say(w,'go ashore'); st('ordered')
if 'back' in A:
    while bowen(w).where!='shore': w.run(30)
    st('landed')
    while f.dealings.boat.away: w.run(30)
    say(w,'come aboard')
    while bowen(w).where!='boat': w.run(20)
    seams(); seams(); st('in her boat again, for the ship')
if 'look' in A: print('  ',w.follow('Raven').text)
while not f.ship.extra.get('foundered') and w.clock.tick<9000: w.run(10)
t=f.ship.extra.get('foundered'); st(f'foundered {t}')
if 'save' in A: w.run(5); st('saved here'); save(w,'rowed-mid',7200); w.run(70); save(w,'rowed-mid2',7200)
for k in (1,1,3,10,45): w.run(60*k); st('on')
for o in ('where am I','come aboard','the people'): say(w,o)
try: print('   follow',f.ship.name,w.follow(f.ship.name).text)
except Exception as z: print('   follow',f.ship.name,'REFUSED',z)
for o in ('where am I','come aboard','go ashore','go to the tavern','hire a waterman'): say(w,o)
w.run(3600); st('an hour more'); news(w,t-1,8); W(w,'command: a new command for Captain Bowen: the frigate "%s" at Torbay'%('Juno' if A[3]=='first' else 'Amazon'))
for o in ('take command of her','where am I'): say(w,o)
w.run(3600); st('another hour')
if 'save' in A: save(w,'rowed')
print('ended well')
