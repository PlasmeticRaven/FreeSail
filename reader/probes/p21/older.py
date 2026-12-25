# a trunk save with such an order, replayed here: is anything but the new line and the wake another?
import sys,json,pathlib; sys.path.insert(0,'.')
from freesail.api.session import ship_factory
from freesail.core import replay
D=pathlib.Path(sys.argv[1]); T=[tuple(x) for x in json.loads((D/'log.json').read_text())]; w,rep=replay.load_report(D/'q_acts.json',ship_factory); A=[(e.tick,e.kind,e.text) for e in w.log]
print('only in play',[x for x in T if x not in A][:9]); print('only replayed',[x for x in A if x not in T][:9])
