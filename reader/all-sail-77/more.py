# ruff: noqa
"""Leave for a part, or for a gun to leeward, after a no: what may he then give that he was told not to."""
import sys; from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_no_153 import *  # noqa
from tests.test_captains_leave_153 import _seated,HIS
for has in (WHOLE,(*WHOLE,"you may engage the brig")):
    for no,yes,then in (("engage the brig","fire a gun to leeward",("engage the brig","fire as they bear")),("set the royals","set the fore royal",("set the royals","set the main royal","make all sail")),("take in the royals","take in the fore royal",("take in the main royal",))):
        w,h=_seated(*has); b={t:tools.may_give(w,OFFICER,t) for t in then}; w.submit(f"tell the officer do not {no}"); m={t:tools.may_give(w,OFFICER,t) for t in then}; w.submit(f"you may {yes}"); print(len(has),no,"|",yes,"| before",b,"| after the no",m,"| after the leave",{t:tools.may_give(w,OFFICER,t) for t in then})
