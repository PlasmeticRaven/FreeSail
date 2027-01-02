"""The player is ALREADY looking at another ship when the captain's own ship founders with him aboard: `follow "Raven"` first, then she goes down. looking-before.py K DIR first|second"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
from freesail.world import knowledge as KN; CASE=A[3]; w,j=scene(alone=True,company=False)
if CASE=='second':
    W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
    while str(bowen(w).hull)!='juno': w.run(30)
    say(w,'take command of her'); w.run(60)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
f=w.hulls['juno'] if CASE=='second' else w.first_hull; me_=bowen(w); print('   ',w.follow('Raven').text)
def st(tag): p=KN.players_person(w); print('  ',tag,w.clock.tick,'followed',w.followed,'hulls',list(w.hulls),'gone',f.__dict__.get('gone_from_the_sea'),"| THE PLAYER'S PERSON",getattr(p,'name',None),'| Bowen in the registry',any(x is me_ for x in w.registry.persons()),'hull',me_.hull,me_.where,'dead',getattr(me_,'dead',None),flush=True)
for k in range(200):
    w.run(20)
    if f.ship.extra.get('foundered'): break
st('sunk'); w.run(180); st('three minutes on')
t=int(f.ship.extra['foundered']); [print('     ',h.id,e.tick,e.kind,e.text[:220]) for h in w.hulls.values() for e in h.log if e.tick>=t-1][:12]
for x in (f.ship.name,'the ship'):
    try: print('   follow',x,':',w.follow(x).text[:120]); w.run(60); st('after'); [say(w,o) for o in ('where am I','go to the launch','give way')]; w.run(180); st('left her'); say(w,'come aboard')
    except Exception as z: print('   follow',x,'REFUSED',str(z)[:200])
save(w,'before-'+CASE); print('ended well')
