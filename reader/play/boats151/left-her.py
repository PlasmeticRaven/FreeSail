"""A ship founders with him aboard, he takes to her launch and pulls off, then tries to go back; then another ship, and a day on. left-her.py K DIR first|second"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
CASE=A[3]; w,j=scene(alone=True,company=False)
if CASE=='second':
    W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
    while str(bowen(w).hull)!='juno': w.run(30)
    say(w,'take command of her'); w.run(60)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
f=w.hulls['juno'] if CASE=='second' else w.first_hull; name=f.ship.name; other='Amazon' if CASE=='second' else 'Juno'
while not f.ship.extra.get('foundered'): w.run(60)
t=f.ship.extra['foundered']; w.run(60); print('foundered',t,at(w)); say(w,'go to the launch'); [say(w,o) for o in ('give way','steer east')]
def st(): print('  ',w.clock.tick,at(w),'| hulls',list(w.hulls),'gone',f.__dict__.get('gone_from_the_sea'))
w.run(1); st(); w.run(119); st(); save(w,'left-'+CASE); census(w,'left her'); news(w,t-1,12)
for o in ('come aboard','come alongside','pull for the '+name,'recall the boat','where am I','the people','the boat','the strangers','the squadron','go to the cabin','follow her'): say(w,o)
for x in (name,'the ship',other):
    try: print('   follow',x,':',replay.trial_copy(w,raising=True).follow(x).text[:120])
    except Exception as z: print('   follow',x,'REFUSED',str(z)[:160])
say(w,'give way'); say(w,f'come alongside the {other}')
for k in range(90):
    w.run(60)
    if str(bowen(w).hull)==('the ship' if other=='Amazon' else 'juno'): break
st(); news(w,w.clock.tick-90,6); [say(w,o) for o in ('where am I','the people','set the topsails','come aboard','hail the Raven')]; save(w,'boarded-'+CASE)
W(w,f'command: a new command for Captain Bowen: the frigate "{other}" at Torbay'); say(w,'take command of her'); w.run(60); st(); census(w,'in command')
try:
    for h in range(8): w.run(3600)
except Exception as z: print('STOPPED',type(z).__name__,z); import traceback; traceback.print_exc()
st(); census(w,'eight hours on'); print('ended well')
