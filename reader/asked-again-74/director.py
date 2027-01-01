# ruff: noqa
"""An officer under a director's seat, with the deck, leaves mid-watch; the director seats the same model again: what each is told; the ship meanwhile; over a save."""
import sys; from pathlib import Path
from again import *
from test_agent_api import _granted,Game as G
from freesail.world.orders import director_seats
W=KS.WEIGHTS="made-up-model-of-the-watch-9"
def sit(g):
    b=br(g); y=yes(b); return b,y
def rec(t): consent.Record(W,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(t/"consent")
for over in (False,True):
    t=Path(tempfile.mkdtemp()); rec(t); g=Game(t); w=g.driver.world; w.consent_records_dir=str(t/"consent"); w.scenario.director={"models":[W],"seats":2,"seats_in_voyage":9}
    print("== over a save" if over else "== in one game"); print("  seat:",w.world_order(f"seat: {W} as officer for 20 samples","the director").text[:110]); b,y=sit(g); w.submit("you have the deck"); w.submit("steer west"); g.driver.tick(5)
    print("  sits:",y,"| leaves:",out(b)); print("   ",[ (e.kind,e.text[:130]) for e in list(w.log)[-2:]],"| deck",w.agents[OFF].agent.has_deck,"| seat",list(director_seats(w))); g.driver.tick(300); print("    five minutes on: heading",round(float(w.ship.heading)),"seat",list(director_seats(w)),w.submit("who has the deck").text[:90])
    if over:
        p=Path(tempfile.mkdtemp())/"s.json"; w.consent_records_dir=str(t/"consent"); replay.save_to_file(w,p,checkpoint=True); w=replay.load_report(p,ship_factory)[0]; t=Path(tempfile.mkdtemp()); rec(t); g=Game(t,world=w); w.consent_records_dir=str(t/"consent")
    print("  the director again:",w.world_order(f"seat: {W} as officer for 9 samples","the director").text[:230])
    for i in range(2):
        b,y=sit(g); print("  its door:",y,"| deck",w.agents[OFF].agent.has_deck,"| seat",[(k,v.get("admitted")) for k,v in director_seats(w).items()]); print("  leaves again:",out(b)); b=br(g); KS.read_whole(b,b.serve("state",{})); print("   then asked:",b.phase); g.driver.tick(90); w.world_order(f"seat: {W} as officer for 9 samples","the director")
