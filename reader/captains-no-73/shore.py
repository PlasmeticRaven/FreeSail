# ruff: noqa
"""The officer obeys a no to heaving to, standing in for the land at the ship's own speed: when is a danger first there for his own word, and how long before she strikes; by day and night, thick and clear, several shores. And what makes a danger in open water that is none."""
import sys
from pathlib import Path
from datetime import datetime
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_no_153 import *  # noqa
from tests.test_captains_leave_153 import HIS
from tests.test_knowledge import _officer_seated
from tests.test_ports import world_at as pw,FRIGATE
def run(name,la,lo,hd,when,wind,fog=False,lead=False):
    w=pw({"lat_deg":la,"lon_deg":lo},ship=FRIGATE,heading=hd,speed=5.,start=when,wind=wind); h=_officer_seated(w); w.run(5)
    for o in ("you have the deck","you may work the ship","set plain sail","tell the officer do not heave to"): w.submit(o)
    if fog: print("    ",w.world_order("weather: fog, wind 180 12 knots","the owner").text[:120])
    w.submit("go below"); first=None; seen=[]
    for m in range(240):
        w.run(60); d=tools.danger_there(w,h)
        if lead and m%10==0: w.submit("heave the lead")
        if d and (not seen or seen[-1][1]!=d): seen.append((m,d[:90]))
        if d and first is None: first=m; may=tools.judge(w,OFFICER,"heave to","the land")[1]
        if any(e.kind=="ship.aground" for e in w.log): break
    g=[e for e in w.log if e.kind=="ship.aground"]; gap=[m for m,_ in seen]; holes=0
    print("  ",name,"| struck at",m if g else None,"min | danger first at",first,"| refused then" if first is not None and may else "|",seen[:3],flush=True)
N=datetime(1805,6,10,23,0); D=datetime(1805,6,10,10,0)
for nm,la,lo,hd in (("Falmouth's west shore, N",50.05,-5.03,350.),("the Lizard from the S",49.88,-5.20,0.),("Ushant from the W",48.45,-5.30,90.)):
    for w_,t in (("day",D),("night",N)): run(f"{nm}, {w_}",la,lo,hd,t,180. if hd<10 or hd>340 else 270.)
run("the Lizard, night, the lead every ten minutes",49.88,-5.20,0.,N,180.,lead=True); run("the Lizard, day, thick",49.88,-5.20,0.,D,180.,fog=True)
