from lib import *
w=load(make()); dh=director(w,"a watch"); oh=told_officer(w); w.run(1)
for h,n in():
    for u in('a hail','hailed','a sail within hail','a hail answered','a hail or 10 minutes','a hail or an urgent event','a hail or a glass','a hail or a sail sighted'):
        h.stand_by('a watch'); print(f'{n:9}{u:28}',str(h.stand_by(u))[:330])
w=load(make()); dh=director(w,"a hail"); at=w.clock.tick
while clock(w)<'12:01:00': w.run(60)
print('none came:',[(t['stamp'],t.get('reason'),(t.get('notices') or [])[-1:]) for t in woke(dh,at)],dh.agent.standing_by)
again(w,dh,'a hail'); at=w.clock.tick; w.submit(HAIL); w.run(3); print('a hail after:',[(t['stamp'],t.get('reason')) for t in woke(dh,at)])
w=load(make()); dh=director(w,"a hail")
while clock(w)<'11:58:00': w.run(60)
while clock(w)<'11:59:59': w.run(1)
at=w.clock.tick; w.submit(HAIL); w.run(5); print('a hail at the bell itself:',[(t['stamp'],t.get('reason'),'what ship' in str(t.get('word'))) for t in woke(dh,at)])
