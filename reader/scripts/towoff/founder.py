import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
from freesail.world.water import water_of
def scene(state,pull=False,harpy=True):
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); setsea(w,'moderate'); f=w.__dict__['_own']; wt=water_of(w.ship); q(w,'go to the boat',n=80); b=w.own; 
    if pull: q(w,'out oars','give way','steer 90',n=60); w.run(300); q(w,'come alongside',n=100); w.run(20)
    wt.pumps_lost_tick=w.clock.tick; setsea(w,state); t=w.clock.tick; w.run(60); f.water._founder(wt,w.clock.tick); w.run(120); print('##',state,'pulling home' if pull else ''); print(' his boat:'); show(b,t,n=230); print(' ship:'); show(f,t,n=200)
    q(w,'where am I','come alongside','come alongside the Amazon','come aboard','the boat','who commands','the captain','set the topsails','where is the Amazon','the Amazon','pull for the Lizard','pull for the land','come alongside the Harpy'); w.run(900); q(w,'where am I'); print(' after:'); show(b,t+180,n=200); show(h,t,('launch','aboard','gone'),200); return w
if M=='a': scene('moderate'); scene('heavy',True)
if M=='v': scene('very heavy')
