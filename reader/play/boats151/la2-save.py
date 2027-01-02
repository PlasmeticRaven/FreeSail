"""looked-away's second ship: where do the transcript's and the acts' replay part from the game? A save after each step, each road's followed hull and logs beside the game's. la2-save.py K DIR [raven-boat|no-boat] """
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
MODE=A[3] if len(A)>3 else 'raven-boat'; w,j=scene(alone=True,company=False)
W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
while str(bowen(w).hull)!='juno': w.run(30)
say(w,'take command of her'); w.run(60)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
f=w.hulls['juno']
if MODE!='afloat':
    while not f.ship.extra.get('foundered'): w.run(60)
w.run(60)
def ck(tag):
    print('==',tag,w.clock.tick,'followed',w.followed,'hulls',list(w.hulls),'|',at(w)); save(w,'x',60)
print(w.follow('Raven').text); w.run(60); ck('looking at the Raven')
if MODE=='raven-boat': say(w,'go to the boat'); w.run(60); ck('the Raven boat down')
print(w.follow('Juno').text); w.run(60); say(w,'go to the boat'); w.run(1); ck('he in the Juno launch')
try: print(w.follow('the ship').text)
except Exception as z: print('REFUSED',z)
w.run(60); ck('follow the ship')
print(w.follow('Amazon').text); w.run(60); ck('follow Amazon'); say(w,'go to the boat'); w.run(60); ck('the Amazon boat down'); w.run(600); ck('ten minutes on')
print('ended well')
