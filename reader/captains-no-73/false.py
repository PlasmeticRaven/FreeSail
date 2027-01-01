# ruff: noqa
"""Open water, no danger: what an ordinary watch's log gives an officer for his own word past a no; and what he can make himself."""
import sys; from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_no_153 import *  # noqa
from tests.test_captains_leave_153 import _seated,HIS
from tests.test_clock_fault import _held
def opens(w): return tools.judge(w,OFFICER,"heave to","breakers")[1]==""
for n,f in (("nothing",lambda w:None),("a seated lookout hails that all is well",lambda w:(_held(w,"lookout"),w.run(2),w.submit("hail the deck: All is well aloft, sir",actor="the lookout"))),("he puts her up to the wind himself",lambda w:(tools.call(w,OFFICER,"submit_order",{"text":"helm a lee"}),w.run(120))),("he backs the topsails himself",lambda w:(tools.call(w,OFFICER,"submit_order",{"text":"back the main topsail"}),w.run(300))),("an hour of the watch",lambda w:w.run(3600))):
    w,h=_seated(*WHOLE); w.submit("tell the officer do not heave to"); f(w); print("  ",n,"| opens",opens(w),"|",tools.danger_there(w,h)[:110],"|",[e.text[:80] for e in list(w.log)[-3:]] if "hail" in n else "")
