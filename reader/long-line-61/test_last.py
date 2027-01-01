# ruff: noqa
"""519 by scenes of my own: the order given twice; the spent seat told it is stood down with the clock held; a game saved while the order waits; the owner's exit meanwhile; the two sentences against the trunk's record."""
import sys,json,re,os,subprocess
from pathlib import Path
import pytest
sys.path.insert(0,str(Path.cwd()/"tests"))
from test_directors_last_word import *  # noqa
from freesail.agents import remote
def line(u,n): print(f"   {n}: released {u.h.agent.released} | seat {KEY in director_seats(u.g.world)} | waiting {len(u.desk._stand_downs)} | clock running {u.g.driver.running} | why {u.h.agent.released_reason!r}")
def test_owner_words():
    rec=Path(os.environ["RECORD"]).read_text(); 
    for s in (remote.DIRECTORS_LAST_WORD_WORDS,remote.DIRECTORS_LAST_WORD_DONE): print("\n  in the trunk's record word for word:", s.replace("{reason}","<the director's reason>") in rec)
@pytest.mark.parametrize("second",[ORDER,"unseat: officer, I said so already"])
def test_twice(tmp_path,second):
    u=Under(tmp_path); u.g.driver.go(); print("\n== the order given again while it waits:",second); print("  1:",u.direct()[:60]); line(u,"after the first"); print("  2:",u.direct(second)[:160]); line(u,"after the second")
    u.b.wait=0.0; print("   the station's next call:",u.b.serve("stand_by",UNTIL)[:260].replace("\n"," ")); u.desk.tend_stand_downs(); line(u,"tended"); u.g.driver.hold(); print("   director's log:",u.seat_log()[-3:])
def test_spent_clock_held(tmp_path):
    u=Under(tmp_path,budget="2 samples"); u.b.wait=0.0; u.b.serve("say",{"text":"A word."}); u.b.serve("stand_by",UNTIL); u.desk.tend_stand_downs(); u.b.wait=5.0
    print("\n== spent, the clock held by the owner"); print("  told:",u.held()[:110]); print("  then:",u.held()[:150]); u.desk.tend_stand_downs(); line(u,"after it was told it is stood down"); u.b.wait=0.0
    n=u.h.agent.samples
    with u.g.driver.lock: u.g.world.submit("tell the officer: what do you see?")
    for k in range(3): r=u.b.serve("say",{"text":"Sir."}); print("   it calls on:",r[:150].replace("\n"," ")); 
    print("   samples",n,"->",u.h.agent.samples,"of 2"); u.g.driver.tick(120); line(u,"two minutes run")
def test_saved_while_it_waits(tmp_path):
    u=Under(tmp_path); u.g.driver.tick(60); u.direct(); s=u.g.driver.save("waiting"); print("\n== saved while it waits:",s.kind,s.text[:120]); w,r=replay.load_report(Path(s.data["path"]),ship_factory); print("   opened by the",r.how,": the seat held",KEY in director_seats(w),"released",w.agents[OFFICER].agent.released,"| director's log",[e.text[:110] for e in D.log_of(w).entries][-2:])
def test_exit(tmp_path):
    u=Under(tmp_path); u.direct(); n=u.desk.ask_last_word(); print("\n== the owner ends the game meanwhile: asked",n); u.b.wait=5.0; print("   told:",u.held()[:120]); print("   awaited:",u.desk.last_words_awaited()); print("   then:",u.held()[:120])
def test_replays_a_note_and_two_ships(tmp_path):
    u=Under(tmp_path); u.g.driver.tick(61); u.direct(); u.held(); u.b.serve("journal",{"note":NOTE}); u.b.serve("submit_order",{"text":"tell the master the watch is yours"}); u.held(); u.desk.tend_stand_downs(); u.g.driver.tick(300); data=json.loads(json.dumps(u.g.world.save()))
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS): c=replay.replay(data,ship_factory,road=road); print("\n ",road,"the play's digest:",c.log.digest()==u.g.world.log.digest(),"director's log the same:",[e.text for e in D.log_of(c).entries]==u.seat_log(),end="")
    print()
