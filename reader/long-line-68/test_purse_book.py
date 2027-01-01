# ruff: noqa
"""A seat whose sessions never join, started again once, then left till it is put in the book, and started again from there: how many sessions; an owner's own order too; one that joins between gives one more."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent.parent/"long-line-61")]
from test_purse import *  # noqa
from test_seat_again import _ordered
for _n in ("test_over_and_over","test_hours_dead_session","test_owner_stop"): globals().pop(_n,None)
def kill(d): x=list(d.harbour.doors.values())[-1]; x.proc.kill(); x.proc.wait(5); d.tend()
@pytest.mark.parametrize("wait",[180,700])
def test_from_the_book(directed_harbour,monkeypatch,wait):
    d=directed_harbour(); e=Ended(d,monkeypatch); f,b=up(d,e); print("\n== admitted once; each fresh session dies unjoined;",wait,"s run between")
    for i in range(6):
        kill(d); d.s.g.driver.tick(wait); d.tend(); w="held" if director_seats(d.world) else "in the book" if seats.ended_seats(d.world) else "gone"; r=text(_ordered(d)); d.tend(); time.sleep(.3); print("  ",i,w,"->",r[:12],"| sessions",len(d.harbour.doors),"|",r[60:330] if "refused" in r else "")
    data=json.loads(json.dumps(d.world.save()))
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS): c=replay.replay(data,ship_factory,road=road); print("  ",road,"digest",c.log.digest()==d.world.log.digest(),"again",c.director_seats_again==d.world.director_seats_again)
def test_never_joined_from_the_book(directed_harbour,monkeypatch):
    d=directed_harbour(); e=Ended(d,monkeypatch); print("\n== never admitted at all"); print("  ",d.order().data.get("result")); d.tend(); time.sleep(.3)
    for i in range(6):
        kill(d); d.s.g.driver.tick(700); d.tend(); w="held" if director_seats(d.world) else "in the book" if seats.ended_seats(d.world) else "gone"; r=text(_ordered(d)); d.tend(); time.sleep(.3); print("  ",i,w,"->",r[:12],"| sessions",len(d.harbour.doors),"|",r[60:330] if "refused" in r else "")
