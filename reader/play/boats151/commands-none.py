"""His SECOND ship, the Juno, sinks by the game's own hand while he is in her launch; he boards the Amazon, his first, left to Mr Pearce. What is he told while he commands none; and her given him by the owner's order, by the director's, by nobody; or the Raven given him instead; and the saves. commands-none.py K DIR owner|director|nobody|raven|notlost|kept (kept: the Juno not lost, and no order that sends him away before the Amazon is given him)"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
CASE=A[3]; w,j=scene(alone=True,company=False); W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
while str(bowen(w).hull)!='juno': w.run(30)
say(w,'take command of her'); w.run(60)
def board(name,hid):
    [say(w,o) for o in ('give way',f'come alongside the {name}')]
    for k in range(200):
        w.run(30)
        if str(bowen(w).hull)==hid: break
    w.run(60); print('  ',at(w))
if CASE not in('notlost','kept'):
    for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
    [say(w,o) for o in ('go to the launch','give way','steer east')]; w.run(300); say(w,'lie on your oars')
    while 'juno' in w.hulls: w.run(60)
    w.run(60); print('  ',at(w)); print('   -- in the launch, commanding none'); [say(w,o) for o in ('where am I','who commands','take command of her','the people')]
else: say(w,'go to the launch')
board('Amazon','the ship'); print('   -- aboard the Amazon')
ALL=('where am I','who commands','the people','take command of her','set the topsails','go to the cabin','go on deck','the boat','the ship','my ship','hail the Amazon','hail the Juno','hail the Raven','make signal to the Juno: come within hail','signal the Amazon: come within hail','send a letter to the Juno','send a letter to my ship: all is well','come aboard','send the boat ashore','the squadron','my orders','tell the captain to set the topsails')
for o in (ALL if CASE!='kept' else ALL[:5]): say(w,o)
save(w,'none-'+CASE)
GIVE={'owner':('command: a new command for Captain Bowen: the frigate "Amazon" at Torbay',knowledge.OWNER_SOURCE),'director':('command: a new command for Captain Bowen: the frigate "Amazon" at Torbay','the director'),'kept':('command: a new command for Captain Bowen: the frigate "Amazon" at Torbay',knowledge.OWNER_SOURCE),'notlost':('command: a new command for Captain Bowen: the frigate "Amazon" at Torbay',knowledge.OWNER_SOURCE),'raven':('command: a new command for Captain Bowen: the cutter "Raven" at Torbay',knowledge.OWNER_SOURCE)}
if CASE in GIVE: e=w.world_order(GIVE[CASE][0],source=GIVE[CASE][1]); print('   GIVEN by',GIVE[CASE][1],e.data.get('result'),e.text[:240])
if CASE=='raven': say(w,'go to the boat'); board('Raven','raven')
say(w,'take command of her'); w.run(60); print('  ',at(w)); census(w,'after')
for o in ('where am I','who commands','the people','set the topsails','take command of her','go to the cabin','go on deck','the boat','hail the Raven','come aboard','weigh anchor','make sail'): say(w,o)
news(w,w.clock.tick-61,8); [print('     ',h.id,e.tick,e.kind,e.text[:200]) for h in w.hulls.values() for e in h.log if e.kind in('ship.taken_up','captain.state','person.command') and e.tick>1000]
save(w,'after-'+CASE)
try: w.run(3*3600)
except Exception as z: print('STOPPED',type(z).__name__,z)
print('  three hours on',at(w),'anchored',w.at_anchor); say(w,'who commands'); print('ended well')
