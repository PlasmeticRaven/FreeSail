import os,sys; exec(open(os.environ['S']+'/b2s/lib.py').read())
from freesail.world import signals as S
for own,goal,d in (('France','bound for Brest','merchant brig'),('France','bound for Brest','privateer schooner'),('France','cruise for prizes off the Lizard within 10 miles','privateer schooner'),('Britain','bound for Falmouth','merchant brig')):
  for cap in (0,3):
    w=sea(crewed={'cap':cap}); col={'France':'British','Britain':'French'}[own]; w.world_order(f'ship: a {d} "X" of {own} at 49 30.3 N 5 29.8 W, bound for Falmouth, intent: {goal}','t'); w.submit('heave to'); e=w.world_order(f'ship "X": order hoist {col} colours','t'); w.run(150); v=w.vessels.find('X'); c=S.vessel_locker(v).colours
    print('##',own,d,goal[:12],'cap',cap,'| colours',c.nation,c.state,'|',e.text[:110],'|',[i['words'][:200] for i in w.readings['strangers']['items']]); q(w,f"say to the master of the {d.split()[-1]}: what ship is that? where bound?")
