import sys; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
for off in (.2,.3,.4):
    w,h=make([(0,12),(30,20)],off_nm=off); w.run(900); setsea(w,'moderate'); q(w,'go to the boat',n=60); w.run(60); f=w.__dict__['_own']; b=w.own; setsea(w,'very heavy'); n=books(f),books(h); t=w.clock.tick; q(w,'come alongside the Harpy'); w.run(900); print('ship afloat, off',off,books(f),books(h)); show(b,t,('alongside','lost')); q(w,'go to the boat','the boat')
