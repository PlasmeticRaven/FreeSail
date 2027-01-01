"""The captain in his own launch, his ship swimming: to the quay, ashore, down to the boat again, off the beach and home. quay.py K"""
import sys; sys.argv+=['/tmp','none']; src=open(sys.argv[1]+'/boat-alone.py').read().split("if __name__")[0]; exec(src)
w,j=scene(); t=w.clock.tick; [say(w,o) for o in ('go to the launch','give way','pull for the quay')]
for k in range(90):
    w.run(60)
    if (w.own.ship.extra.get('oars') and not w.own.ship.extra['oars'].stroke): break
print('  ',at(w)); [say(w,o) for o in ('where am I','go ashore')]; w.run(300); print('  ',at(w)); [say(w,o) for o in ('where am I','go to the boat','go down to the boat','come aboard')]; w.run(300); print('  ',at(w)); [say(w,o) for o in ('give way',)]; w.run(120); [say(w,o) for o in ('steer east',)]; w.run(300); say(w,'come alongside'); 
for k in range(60):
    w.run(60)
    if str(bowen(w).hull)=='the ship': break
print('  ',at(w)); census(w,'home'); news(w,t,30)
