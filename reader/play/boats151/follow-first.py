"""No ship is hurt. He commands a second ship, the Juno, and the player looks at his first, the Amazon: a save then, opened by three roads. follow-first.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
w,j=scene(alone=True,company=False); W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
while str(bowen(w).hull)!='juno': w.run(30)
say(w,'take command of her'); w.run(60); print(w.follow('Amazon').text); w.run(60); say(w,'where am I'); w.run(60); print('the game follows',w.followed); q=O/'ff.json'; replay.save_and_say(w,q)
for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
    x=replay.load_report(q,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(q)),ship_factory,road=r); print('  opened by',r,'follows',x.followed,'every log the same',{k:[(e.tick,e.text) for e in h.log] for k,h in x.hulls.items()}=={k:[(e.tick,e.text) for e in h.log] for k,h in w.hulls.items()})
