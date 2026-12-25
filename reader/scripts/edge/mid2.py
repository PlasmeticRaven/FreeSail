from lib import *
for who in(captain,officer):
    w=sea(); v=drawn(w); _,crew=K.station_world(w,v.name); h=seat(crew,who); v.position=Position(49.4,-5.9); v.plan=[('to',Position(49.4,-5.95),'a course W')]
    w.run(5400); a=st(w,v); h.stand_down('x',by='its own word'); w.run(5400); print(who.__name__,a,'\n   let go, 90 min:',st(w,v))
w=sea(); v=drawn(w); _,crew=K.station_world(w,v.name); h=seat(crew,captain); v.position=Position(49.4,-5.9); print(T(crew.submit('heave to',actor='the captain'),60)); w.run(600); h.stand_down('x',by='its own word'); w.run(5400); print('hove to and let go:',st(w,v))
