from lib import *
for who in('officer','visitor','paused','captain','nobody'):
    w=sea(); v=drawn(w); _,crew=K.station_world(w,v.name); s,n,west,e=w.business.bounds; v.position=Position(49.2,west-0.08); w.crewed_settings={'stationed':'always','cap':4}; h=None
    v.plan=[('to',Position(49.2,west-3.0),'a course W')]
    if who in('officer','paused','captain'): h=seat(crew,officer if who=='officer' else captain)
    if who=='paused': h.pause('a test')
    if who=='captain': crew.submit('steer west',actor='the captain')
    if who=='visitor': u=drawn(w,'trade',1); _,c2=K.station_world(w,u.name); h=seat(c2,captain); M.put_aboard(w,c2.people.captain,crew,'quarterdeck')
    w.run(5); aw=crew.awake; w.run(300); print(who,'awake',aw,st(w,v), 'hull',pos(crew))
    if h and not v.done:
        w.run(1200); print('    25 min',st(w,v)); h.stand_down('x',by='its own word'); k=0
        while not v.done and k<20: w.run(60); k+=1
        print('    let go:',k,'min done',v.done,D(w,v).ended)
