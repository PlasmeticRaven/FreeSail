# ruff: noqa
"""d73cbf4a1: a no to one thing, then leave for another by each of his roads: does the no still stand, and may he then give each."""
import sys; from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_no_153 import *  # noqa
from tests.test_captains_leave_153 import _seated,HIS
P=[("set the royals","make all sail"),("make all sail","set the royals"),("make all sail","set the jib"),("make all sail","set plain sail"),("set the royals","set the jib"),("set the royals","set the fore royal"),("set the fore royal","set the royals"),("take in the royals","take in the fore royal"),("take in the royals","take in the topgallants and royals"),("take in the topgallants","shorten sail"),("set the topgallants","set plain sail"),("heave to","back the main topsail"),("heave to","fill away"),("tack ship","wear ship"),("wear ship","box haul"),("come to an anchor","let go the best bower"),("engage the brig","fire a gun to leeward"),("fire","engage the brig"),("steer north","steer west"),("reef the topsails","reef the fore topsail"),("set the royals","take in the royals"),("take in the royals","set the royals")]
for no,yes in P:
    o=[]
    for road in ("you may {}","tell the officer {}","ask"):
        w,h=_seated(*WHOLE); w.submit(f"tell the officer do not {no}"); f=list(h.agent.forbidden)
        if road=="ask": w.submit(f"ask the captain may I {yes}, sir?",actor=HIS); w.submit("tell the officer yes")
        else: e=w.submit(road.format(yes)); 
        o.append(("no ends" if f and not h.agent.forbidden else "no stands" if f else "never a no")+("" if tools.may_give(w,OFFICER,yes) else " BUT HE MAY NOT "+yes))
    print(f"   no: {no:26} leave: {yes:36}",o if len(set(o))>1 else o[0])
