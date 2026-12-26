# ruff: noqa
"""A flagship makes a signal once and leaves it flying; the X's captain, a scripted model, read it, left her hove to and is aboard the flagship. Four hours; then home. python flag.py"""
from freesail.world import movement, signals as S
import tests.test_signal_long_past as L
w,x,h=L._signalled(L._paused); r=L._read(x)[0]; hoist=r["hoist"]; t0=w.clock.tick
L._aboard_us(w,x,h)
def st(t): print(f"  {t:10} {(w.clock.tick-t0)/3600:5.2f} h flying",hoist.flying(w.clock.tick),"handled",r["handled"],"left",repr(x.captain.left),"obeyed",len(L._obeyed(x)),"pendants seen by us",len(L._pendants(w)),flush=True)
st("he goes")
for i in range(8): w.run(1800); st("")
print("   our log of it:",[e.text[:120] for e in w.log if e.kind.startswith("signal")][-4:])
w.world_order(f"person: {x.people.captain.name} comes aboard the X"); w.run(120); st("home"); print("   told:",h.agent.notices[-2:])
h.pause("a test"); w.run(300); st("he is paused"); print("   X's log:",[e.text[:120] for e in x.log if e.kind.startswith("signal")][-3:])
