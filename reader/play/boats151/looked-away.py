"""A ship founders with the captain aboard (or he is ashore), and the player only looks at another ship: `follow "Raven"`. Is the captain still in the game, and what may the player do? looked-away.py K DIR first|second|ashore"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
from freesail.world import knowledge as KN; CASE=A[3]; w,j=scene(alone=True,company=False)
if CASE=='second':
    W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
    while str(bowen(w).hull)!='juno': w.run(30)
    say(w,'take command of her'); w.run(60)
if CASE=='ashore': say(w,'go ashore'); 
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
f=w.hulls['juno'] if CASE=='second' else w.first_hull; me_=bowen(w)
while not f.ship.extra.get('foundered'): w.run(60)
w.run(600)
def st(tag):
    R=w.registry; p=KN.players_person(w); print('  ',tag,w.clock.tick,'followed',w.followed,'hulls',list(w.hulls),'gone',f.__dict__.get('gone_from_the_sea'),"| THE PLAYER'S PERSON",getattr(p,'name',None),getattr(p,'role',None),'| Captain Bowen in the registry',any(x is me_ for x in R.persons()),'hull',me_.hull,'where',me_.where,'dead',getattr(me_,'dead',None),flush=True)
st('sunk'); print('   ',w.follow('Raven').text); w.run(1); st('a second on'); w.run(120); st('two minutes on')
for o in ('where am I','the people','go on deck','go to the cabin','go to the boat','come aboard','set the topsails'): say(w,o)
for x in (f.ship.name,'the ship','Juno' if CASE!='second' else 'Amazon'):
    try: print('   follow',x,':',w.follow(x).text[:120]); w.run(60); st('after'); [say(w,o) for o in ('where am I','go to the cabin','go to the boat')]
    except Exception as z: print('   follow',x,'REFUSED',str(z)[:200])
w.run(3600); st('an hour on')
f_=O/'looked.json'; replay.save_and_say(w,f_)
for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
    try: x=replay.load_report(f_,ship_factory)[0] if road=='checkpoint' else replay.replay(json.load(open(f_)),ship_factory,road=road); print('   saved and opened by',road,getattr(KN.players_person(x),'name',None),x.followed)
    except Exception as z: print('   saved and opened by',road,'REFUSED',type(z).__name__,str(z)[:300])
print('ended well')
