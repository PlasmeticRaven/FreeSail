import os,sys; exec(open(os.environ['S']+'/b2s/lib.py').read())
from freesail.world import signals as S
for own,goal in (('France','bound for Brest'),('France','cruise for prizes off the Lizard within 10 miles'),('Britain','cruise for prizes off the Lizard within 10 miles')):
  for d in ('merchant brig','privateer schooner','privateer','lugger'):
    for cap in (0,3):
      for how in ('laid so','by order','by rules'):
        if how=='by rules' and (cap==0 or 'priv' not in d): continue
        w=sea(crewed={'cap':cap}); col={'France':'British','Britain':'French'}[own]
        e=w.world_order(f'ship: a {d} "X" of {own} at 49 30.3 N 5 29.8 W, bound for Falmouth, intent: {goal}'+(f', colours: {"britain" if own=="France" else "france"}' if how=='laid so' else ''),'t')
        if e.data.get('result')!='done': print(own,d,how,'NOT LAID',e.text[:160]); continue
        w.submit('heave to'); w.run(30); v=w.vessels.find('X')
        if how=='by order': e=w.world_order(f'ship "X": order hoist {col} colours','t'); w.run(20)
        if how=='by rules': w.run(150)
        c=S.vessel_locker(v).colours; role=getattr(v.brain,'role',None) or getattr(getattr(v.crew,'captain',None),'role',None)
        a=[w.submit(f'say to the master of the {x}: what ship is that? where bound?') for x in ('brig','schooner','lugger')]; a=next((x.text for x in a if x.kind.startswith('hail')),a[0].text)
        print(own,d,goal[:12],'cap',cap,how,'| colours',c.nation,c.state,'role',role,'|',a.split('answers:')[-1][:190] , '' if e.data.get('result','done')=='done' else e.text[:120])
