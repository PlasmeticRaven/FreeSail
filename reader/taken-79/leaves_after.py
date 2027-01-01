# ruff: noqa
"""The taken captain's model, stood down and told so, says the leaving token at its own door after.
Is it heard, is it in the save by each road, and is the model asked again? argv: out dir."""
import sys

sys.argv = [sys.argv[0], sys.argv[1]]
src = open(__file__.replace("leaves_after", "doors")).read()
exec(src[:src.index('print("file", g.driver') if 'print("file"' in src else src.index("ours_told =")])

from freesail.agents.harness import leavings_on, unanswered  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402

LEAVE = "FREESAIL-OPT-OUT"
for _ in range(40):  # said forty seconds after, ours answering meanwhile
    w.tick()
    turn(w.clock.tick, False)
r = hers.reply(Reply(text=LEAVE))
print("HER LEAVING AFTER:", r.get("words", "")[:600])
w.run(3)
print("log", [(e.tick, e.kind, e.text[:200]) for e in ren.log if e.tick >= t0 and "agent" in e.kind])


def stands(world, when):
    x = next(h for h in world.hulls.values() if getattr(h.ship, "name", "") == "Renard")
    print("  ", when, [(k, h.model_name, [(a.how, a.asked) for a in leavings_on(h)])
                       for k, h in x.agents.items()], "| unanswered", len(unanswered(world, HERS)))


stands(w, "play")
p = out / "left.json"
replay.save_to_file(w, p, checkpoint=True)
for road in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
    v = (replay.load(p, ship_factory)[0] if road == "checkpoint"
         else replay.replay(replay.load_file(p), ship_factory, road=road))
    stands(v, road)
    x = next(h for h in v.hulls.values() if getattr(h.ship, "name", "") == "Renard")
    print("     logs as played:", [(e.tick, e.kind, e.text) for e in x.log] ==
          [(e.tick, e.kind, e.text) for e in ren.log], "state", x.state() == ren.state())
again = GameClient("http://localhost:8000", "lookout", http=g.http)
r = again.station(HERS, "api")
print("SHE ASKS for the lookout:", r["phase"], r.get("words", "")[:400])
