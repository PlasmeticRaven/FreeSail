import sys,os; sys.path.insert(0,os.getcwd())
from pathlib import Path; import tempfile
from tests import test_friend_and_foe_136 as F
from tests.test_people import _behind
kind=sys.argv[1]; seed=int(sys.argv[2]) if len(sys.argv)>2 else 7
w=F._challenge_world(Path(tempfile.mkdtemp()),seed=seed)
told=[]
if kind=='deck': F._kept(w,"asleep, the rules' officer's watch")
elif kind=='seat': F._kept(w,"asleep, a station at the officer's")
else:
    w.needs.listen(lambda e:None); w.run(60)
    if kind in('cabin',): w.submit('go below')
    cap=w.people.captain; w.needs.take_in_hand(cap); _behind(w,cap.needs,awake=40); print(w.submit('sleep').text[:60])
w.needs.listen(lambda e:told.append((w.clock.tick,e.text)))
cap=w.people.captain; last=None; again=False; n=len(w.log)
t=lambda k:str(w.clock.ship_time)[11:19]
while w.clock.tick<7200:
    w.run(1); s=(cap.where,cap.needs.asleep if cap.needs else '')
    for e in list(w.log)[n:]:
        if e.severity.value=='urgent' or e.kind.startswith(('hail','report.called','signal.private','action','prize')): print('  ',str(e.ship_time)[11:19],e.severity.value,e.kind,e.text[:170])
    n=len(w.log)
    for x in told: print('        TOLD',x[1])
    told.clear()
    if s!=last: print('  ',t(0),'== captain',s); last=s
    if kind=='again' and not cap.needs.asleep and not again:
        w.run(300); _behind(w,cap.needs,awake=20); print('  ',t(0),'> sleep again:',w.submit('sleep').text[:80]); again=True
print(kind,seed,'shots at us:',not F._no_shot_between(w,'amethyst','the ship') if F._no_shot_between(w,'amethyst','the ship') is not None else None,'struck',[e.text for e in w.log if e.kind in('action.struck','prize.possessed')])
