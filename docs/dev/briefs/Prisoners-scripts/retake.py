from scene import *
from tests.test_captain_away import BELLS
from freesail.world import prizes
from freesail.agents import tools as T

out = Path(sys.argv[1])


def go(name, act, model=None, hrs=0, mm=False):
    print("#####", name)
    w, x, h = taken(mm)
    h.model = Fake([model or BELLS], loop=True)
    x.captain.take_up_again()
    w.run(60)
    act(h)
    w.run(60 + hrs * 3600)
    print("  prize", m(x), "released", h.agent.released, "deck", h.agent.deck)
    prizes.retake(w, w.vessels.find("X"), by="a test", how="retaken")
    print("  at the retaking", m(x), x.stations.holder(CAPTAIN).name)
    w.run(60)
    print("  a minute on", m(x))
    seats(w)
    g = openit(w, out / (name.replace(" ", "_") + ".json"), name)
    h.model = Fake([BELLS], loop=True)
    w.run(1800)
    print("  half an hour on", m(x))
    if h.agent.released or h.world is not x:
        return
    try:
        r = T.call(x, CAPTAIN, "submit_order", {"text": "heave the log"})
        print("  his order:", str(r)[:120])
    except Exception as e:
        print("  order failed", repr(e)[:150])
    w.run(60)
    print("  after his order", m(x), "deck", h.agent.deck)


def pr(h):
    h.pause("t")
    h.resume("t")


go("awake", lambda h: None)
go("silent", lambda h: None, Reply(), 2)
go("paused", lambda h: h.pause("t"))
go("paused and resumed", pr)
go("model master", lambda h: None, mm=True)
