from scene import *
from tests.test_captain_away import BELLS
from tests.test_prizes import _frigate
from tests.test_ship_lost_in_the_replay import _held_by
from freesail.agents.seat import seat_player

out = Path(sys.argv[1])


def go(name, act, model=None, hrs=0):
    w, x, h = taken()
    h.model = Fake([model or BELLS], loop=True)
    x.captain.take_up_again()
    w.run(60)
    act(h)
    w.run(60 + hrs * 3600)
    openit(w, out / f"{name}.json", name)


def again(h):
    h.door_act("stand_down", "to rest", "its own word")
    h.reseat(Fake([BELLS], loop=True), identity="another", door="runner")
    h.save_fn = lambda *_: None


go("silent an hour and more", lambda h: None, Reply(), 2)
go("prisoner paused", lambda h: h.pause("t"))


def pr(h):
    h.pause("t")
    h.resume("t")


go("prisoner paused and resumed", pr)
go("prisoner stood down, seated again", again)
go("prisoner stood down", lambda h: h.door_act("stand_down", "to rest", "its own word"))
# player as prize master, old captain below in her
w = _frigate()
w.submit("set plain sail")
w.submit("heave to")
w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest')
w.world_order('ship "X": intent bound for Brest')
w.run(61)
w.world_order('ship "X": order heave to for a watch')
w.run(60)
x = w.vessels.find("X").crew
h = _held_by(x, CAPTAIN, "old")
w.run(60)
x.submit("strike the colours")
w.run(65)
w.world_order(f"person: Mr Ward comes aboard as {W}")
s = seat_player(w, "officer", door="console")
w.submit("take possession of her")
w.run(60)
print("player at", s.world.id, s.station.name)
openit(w, out / "pl.json", "player prize master, prisoner below")
# no prize
w = _frigate()
w.world_order('ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth')
w.world_order('ship "X": intent bound for Falmouth')
w.run(61)
x = w.vessels.find("X").crew
h = _held_by(x, CAPTAIN, "hers")
w.run(60)
openit(w, out / "np.json", "no prize")
x.captain.seated = False
openit(w, out / "np2.json", "no prize, older marks")
