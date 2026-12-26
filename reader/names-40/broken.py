# ruff: noqa
"""A game stopped by a fault of its own, whose station leaves where another game's save has the name, and where its own has. python broken.py"""
from names import *
import pytest
from tests.test_stopped_saves import _stopped
mp=pytest.MonkeyPatch()
def stopped(o): w=game(o); _stopped(w,mp); return w
d=Path(tempfile.mkdtemp()); a,b=stopped("fill away"),stopped("beat to quarters")
print("stopped at",a.clock.tick,b.clock.tick)
p=leaves(a,d); q=leaves(b,d); q2=leaves(b,d,L); print(p.name,q.name,q2.name,sorted(x.name for x in d.iterdir()))
for x,w in((p,a),(q,b)):
    g,r=replay.load_report(x,ship_factory); print("  ",x.name,r.how,"in it, its own order:",[e[1] if len(e)>1 else e for e in g.journal][-1:])
