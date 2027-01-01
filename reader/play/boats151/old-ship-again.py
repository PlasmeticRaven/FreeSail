"""His second ship, the Juno, sunk under him while he is in her launch; he boards the Amazon, his first, left to Mr Pearce. Can he have her again? old-ship-again.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False); W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
while str(bowen(w).hull)!='juno': w.run(30)
say(w,'take command of her'); w.run(60)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
[say(w,o) for o in ('go to the launch','give way','steer east')]; w.run(300); say(w,'lie on your oars')
while 'juno' in w.hulls: w.run(60)
w.run(60); print(at(w)); [say(w,o) for o in ('give way','come alongside the Amazon')]
while str(bowen(w).hull)!='the ship': w.run(30)
w.run(60); print(at(w))
for o in ('where am I','the people','take command of her','take command','relieve Mr Pearce','set the topsails','go to the cabin','go on deck'): say(w,o)
W(w,'command: a new command for Captain Bowen: the frigate "Amazon" at Torbay'); say(w,'take command of her'); w.run(60); say(w,'set the topsails'); print(at(w)); print('ended well')
