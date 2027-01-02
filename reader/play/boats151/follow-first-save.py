"""Nothing sunk. He commands his second ship; the player looks at his first (`follow Amazon`); a save. Whom does each road follow? follow-first-save.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False); W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
while str(bowen(w).hull)!='juno': w.run(30)
say(w,'take command of her'); w.run(60); print(w.follow('Raven').text); w.run(60); print(w.follow('Amazon').text); w.run(60); print(at(w)); save(w,'back'); print('ended well')
