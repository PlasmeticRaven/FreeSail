exec(open(__import__('os').environ['S']+'/dz/f.py').read())
w,f,_=fight(); go(w,f,120); q(w,'pipe down',n=90); go(w,f,120); t=w.clock.tick; q(w,'beat to quarters',n=700); r=battery_of(w.ship).rounds_fired; h=battery_of(f.crew.ship).rounds_fired; go(w,f,600); print('in ten minutes at quarters: ours',battery_of(w.ship).rounds_fired-r,'hers',battery_of(f.crew.ship).rounds_fired-h,bt(w)); log(w,t,'guns|held|silent|struck|hold',lim=8)
q(w,'the guns','the fighting',n=400)
