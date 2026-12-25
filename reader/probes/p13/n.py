import json,sys,pathlib
sys.path.insert(0,'.')
import pytest
from tests.test_leaving_in_a_broken_second import *
from tests.test_leaving_in_a_broken_second import _broken_as_they_leave
from tests.test_clock_fault import ROADS
mp=pytest.MonkeyPatch(); tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
w,held=_broken_as_they_leave([OURS,HERS],'for good',mp,fails=OURS); mp.undo()
print(w.fault.trace[-900:])
print('stopped game: barred',not seating(w,'captain',OURS).ok)
d=json.loads(json.dumps(w.save())); b0=d['build']
for r in ROADS:
  for to in (None,w.fault.kept,w.fault.kept-1):
    b={'name':'another','rules':'0000aaaa1111bbbb'} if r==replay.BY_ACTS else b0
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]}))
    g,rep=replay.load_report(p,ship_factory,until_tick=to)
    print(r,to,'barred ours',not seating(g,'captain',OURS).ok,'hers',not seating(g,'captain',HERS).ok,[(h.station.name,h.model_name,h.started,h.agent.released) for x in g.hulls.values() for h in x.agents.values()],[x[:120] for x in rep.words if 'for good' in x])
g=replay.replay(d,ship_factory,road=ROADS[0]); print('kept',g.leavings_kept,[h.agent.leavings for x in g.hulls.values() for h in x.agents.values()])
print('acts',[(a.get('tick'),a.get('act'),str(a.get('state'))[:160]) for a in d['station_acts']][-4:],'end',d['end_tick'])
print([ (r.get('model_name'),r.get('state'),[e for e in r['transcript']][-1:]) for r in d['agents']])
from freesail.agents.remote import Desk,DeskError
import threading
desk=Desk(threading.RLock(),lambda:g,saves_dir=tmp/'s',records_dir=tmp/'r',say=lambda x:None)
for m in (OURS,'another model'):
    try: print(desk.station('officer of the watch',{'model_name':m,'door':'api'})['phase'])
    except DeskError as e: print(m,e.words[:200])
g.run(65); print([(h.station.name,h.agent.released) for h in g.agents.values()])
