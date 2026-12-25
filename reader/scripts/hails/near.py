from lib import *
from freesail.core.events import Severity
for u in('a sail within hail','close enough to hail','when she can be hailed','near enough to hail','a ship in hail'):
    w=load(make()); h=seat(w,officer,(lambda l:(lambda a,b:l.pop() if l else Reply()))([sb(u)])); w.run(2); at=w.clock.tick; took=h.agent.standing_by
    a=[str(t.content) for t in h.turns if 'Standing by until' in str(t.content)]; v=w.vessels.find('Nancy')
    w.record(Severity.ROUTINE,'sail.within_hail','A merchant brig is within hail (put in the log by the reader).',data={'id':v.id}); w.run(3)
    print(f'{u:26} taken {took} woken when a sail is within hail: {bool(woke(h,at))} |',a[-1][a[-1].index('Standing by'):][:110] if a else '')
