"""He commands a second ship, and she founders with him ABOARD her (CASE juno); or his first ship founders while he is in her launch and he then takes command of the second (CASE take). second-aboard.py K DIR CASE"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
CASE=A[3]; w,j=scene(alone=True,company=False)
W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay')
def seams(n=900): [w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE) for k in range(n)]
if CASE=='take': seams()
for o in ('go to the launch',)+(('give way','steer east') if CASE=='take' else ('come alongside the Juno',)): say(w,o)
if CASE=='take':
    f=w.first_hull
    for k in range(90):
        w.run(60)
        if f.ship.extra.get('foundered'): break
    w.run(120); print('  ',at(w)); [say(w,o) for o in ('give way','come alongside the Juno')]
for k in range(60):
    w.run(60)
    if str(bowen(w).hull)=='juno': break
say(w,'take command of her'); w.run(60); print('  ',at(w)); census(w,'in command of the Juno')
if CASE=='juno':
    seams(); J=w.hulls['juno']
    for k in range(120):
        try: w.run(60)
        except Exception as z: print('STOPPED',type(z).__name__,z); import traceback; traceback.print_exc(); break
        if J.ship.extra.get('foundered') or 'juno' not in w.hulls: break
    t=w.clock.tick; w.run(120); print('  ',t,at(w)); news(w,t-90,12); census(w,'the Juno lost')
for o in ('where am I','the people','the boat','weigh anchor','make sail','go to the launch','give way','come aboard'): say(w,o)
w.run(300); print('  ',at(w)); say(w,'where am I'); save(w,'sec-'+CASE)
try:
    for h in range(6): w.run(3600)
except Exception as z: print('STOPPED',type(z).__name__,z); import traceback; traceback.print_exc()
print('  six hours on',at(w),list(w.hulls)); census(w,'six hours on'); print('ended well')
