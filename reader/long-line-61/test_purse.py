# ruff: noqa
"""The purse and the hours, in the harbour with stand-in sessions: an ADMITTED seat whose sessions never join, started over and over; a session that dies by itself with the clock running, by a seat of hours; the counts over a save; the owner's Stop."""
import sys,time,json
from pathlib import Path
import pytest
sys.path.insert(0,str(Path.cwd()/"tests"))
from test_claude_door import no_real_program, started  # noqa
from test_director_door import Ended, directed_harbour  # noqa
from test_seat_again import WATCHER, _ordered
from freesail.agents.remote import STATION
from freesail.agents import director as D
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import seats
from freesail.world.orders import director_seats
def text(e): return (e if isinstance(e,str) else f"[{e.data.get('result')}] {e.text}")
def up(d,ended,budget=""):
    assert d.order(budget=budget).data.get("result")=="done"; d.tend(); f=ended.started_and_admitted(); b=d.bridge(harbour_mcp=d.s.launch()); b.call("get_brief",{}); b.call("answer",{"text":"Yes."}); assert b.phase==STATION; d.tend(); return f,b
def st(d,n): a=d.world.agents["watcher"].agent; print(f"   {n}: seat {list(director_seats(d.world))} book {list(seats.ended_seats(d.world))} | station released {a.released} | line {D.budget_words(d.world)[-210:]}")
def test_over_and_over(directed_harbour,monkeypatch):
    d=directed_harbour(); e=Ended(d,monkeypatch); f,b=up(d,e); print("\n== admitted once; then each fresh session dies before it joins")
    for i in range(6):
        x=list(d.harbour.doors.values())[-1]; x.proc.kill(); x.proc.wait(5); d.tend(); r=text(_ordered(d)); d.tend(); time.sleep(.5)
    print("  ",r[:300]); print("   sessions started",len(d.harbour.doors),"made",d.world.director_seats_made,"again",d.world.director_seats_again); st(d,"now"); print("   log",[x.text[-110:] for x in D.log_of(d.world).entries][-2:])
    p=d.s.tmp/"c.json"; replay.save_to_file(d.world,p); w,r=replay.load_report(p,ship_factory); print("   opened by",r.how,": again",w.director_seats_again,"| line",D.budget_words(w)[-120:]); data=json.loads(json.dumps(d.world.save()))
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS): c=replay.replay(data,ship_factory,road=road); print("  ",road,"again",c.director_seats_again,"line the same",D.budget_words(c)==D.budget_words(d.world))
def test_hours_dead_session(directed_harbour,monkeypatch):
    d=directed_harbour(); e=Ended(d,monkeypatch); f,b=up(d,e,"2 hours"); dr=d.s.g.driver; dr.tick(600); st(d,"ten minutes"); print("\n== the session's program dies by itself, the clock running on, nobody ordering anything"); f.proc.kill(); f.proc.wait(5); d.told.clear(); d.tend(); print("   told:",[t[:330] for t in d.told]); st(d,"just after")
    for k in (1800,1800,3600): dr.tick(k); d.tend(); st(d,f"+{k} s")
@pytest.mark.parametrize("after",["running","ended"])
def test_owner_stop(directed_harbour,monkeypatch,after):
    d=directed_harbour(); e=Ended(d,monkeypatch); f,b=up(d,e); print("\n== the owner's Stop from the page, the session",after); 
    if after=="ended": f.proc.kill(); f.proc.wait(5); d.tend()
    d.told.clear(); r=d.s.g.http.post(f"/api/harbour/doors/{f.id}/stop"); print("  ",r.status_code,"told",d.told); st(d,"at once"); print("   again:",text(_ordered(d))[:260]); d.s.g.driver.tick(120); d.tend(); st(d,"two minutes"); print("   again:",text(_ordered(d))[:200])
