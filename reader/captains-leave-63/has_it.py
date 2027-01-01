# ruff: noqa
"""The officer may do the thing already (the deck and the general authority; leave by name): he reports, the captain says "Very well"."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import tests.test_captains_leave_153 as T
from freesail.agents import tools
def go(name,lines,said,yes="Very well",order="tack ship"):
    w,h=T._seated(*lines); w.submit(said,actor=T.HIS); h.agent.notices.clear(); e=w.submit("tell the officer "+yes); why=tools.judge(w,T.OFFICER,order)[1]
    print(f"== {name}: {said[15:]!r}\n   he may {order} already: {not why}\n   the captain's line: {e.text[-130:]}\n   his next brief: {[n[:230] for n in h.agent.notices if 'leave' in n]}")
A=["you have the deck","you may work the ship"]
go("the deck and the general authority, a report of what he does",A,"say to the captain I am about to tack ship, sir")
go("the same, of what is done",A,"say to the captain I have ordered the watch to set the royals","Very well","set the royals")
go("the same, a plan",A,"say to the captain I shall tack ship at the turn of the glass","Aye")
go("the same, asked",A,"ask the captain may I tack ship?","Aye")
go("the same, asked with terms",A,"ask the captain may I tack ship when the brig is clear?","Aye")
go("leave by name, without the deck",["you may set the royals"],"say to the captain I am about to set the royals","Very well","set the royals")
go("neither",[],"say to the captain I am about to tack ship, sir")
