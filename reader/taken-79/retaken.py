# ruff: noqa
"""Written out of doors.py: her prisoners rise and retake her, her first captain's model asks
for the station again. A fight to a prize with a scripted stand-in at her captain's station and another our officer,
both through the agents' door (no model, no client program). What each is told and when, who has the
station after, the lists, the save the game wrote as she was taken, and an hour on. argv: out dir."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
import rising  # noqa: E402, F401
from freesail.agents import consent, remote  # noqa: E402
from freesail.agents.harness import all_agents  # noqa: E402
from freesail.agents.model import Reply  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from tests.test_mcp_server import Game  # noqa: E402
from tests.test_replies_placed import call, first_action  # noqa: E402

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
HERS, OURS = "the made-up model of hers", "the made-up model of ours"
for name in (HERS, OURS):
    consent.Record(name, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(
        out / "consent")
g = Game(out, first_action())
w = g.world
hers = GameClient("http://localhost:8000", "captain", http=g.http, ship="Renard")
ours = GameClient("http://localhost:8000", "officer", http=g.http)
for c, name in ((hers, HERS), (ours, OURS)):
    print("seated", c.station(name, "api")["phase"])
ren = next(h for h in w.hulls.values() if getattr(h.ship, "name", "") == "Renard")
her, our = ren.agents["captain"], w.agents["officer of the watch"]
idle = call("stand_by", until="a notable event")
lends = call("hand_over", note="Fight her by the book, Mr Webster.")
fired, struck = 0, False


def turn(t, now):
    global lends, struck
    if her.open_sample is not None and not her.agent.released:
        if now and fired >= 6 and not struck:
            hers.reply(Reply(calls=(call("submit_order", text="strike the colours"),)))
            struck = True
            print(t, "she strikes")
        elif t % 7 == 0:
            hers.reply(Reply(calls=(idle if lends is None else lends,)))
            lends = None
    if t % 11 == 0 and our.open_sample is not None and not our.agent.released:
        ours.reply(Reply(calls=(idle,)))


def lists(when):
    print("==", when, w.clock.tick)
    for words, h, _ in all_agents(w):
        print("   in the list:", words, "|", h.model_name, "|", h.agent.state, "|", h.station.name,
              "| visiting", h.visiting)
    print("   the browser's:", json.dumps(g.http.get("/api/agents").json())[:900]
          if g.http.get("/api/agents").status_code == 200 else "no such page")


while not her.agent.released:
    w.tick()
    t = w.clock.tick
    if t == 1925 and ren.agents['captain'] is not her:
        print('SHE IS IN NO LIST, and not released')
        break
    assert t < 2600
    now = any(e.kind == "action.fired" and e.tick == t for e in w.log.tail(12))
    fired += now
    if not her.agent.released:
        turn(t, now)
t0 = w.clock.tick
lists("taken")
from freesail.core import replay  # noqa: E402

keep = out / "kept"
keep.mkdir(exist_ok=True)
facts = {}


def put_by(name):
    from tests.test_replies_placed import lines

    replay.save_to_file(w, keep / f"{name}.json", checkpoint=True)
    facts[name] = dict(tick=w.clock.tick, ours=lines(w), hers=lines(ren), state=w.state(),
                       her_state=ren.state(),
                       agents=[(k, h.model_name, h.agent.state) for k, h in ren.agents.items()])
    (keep / "facts.json").write_text(json.dumps(facts, default=str))


put_by("taken")
print("files", [(p.name, p.stat().st_size) for p in sorted((out / "saves").glob("*"))])
told = hers.turns()
print("SHE IS TOLD:", json.dumps(told, indent=1)[:3000])
try:
    print("a late reply:", hers.reply(Reply(calls=(idle,))))
except Exception as e:
    print("a late reply:", type(e).__name__, str(e)[:500])
print("her log:", *[(e.tick, e.kind, e.text[:230]) for e in ren.log if e.tick >= t0 - 1], sep="\n   ")
print("ours:", *[(e.tick, e.kind, e.text[:230]) for e in w.log if e.tick >= t0 - 1], sep="\n   ")
ours_told = ours.turns()
print("OURS IS TOLD:", {k: ours_told[k] for k in ("station", "phase", "released", "words", "state_words")
                       if k in ours_told}, json.dumps(ours_told["turns"][-1:])[:1500])
for who, ship in (("captain", "Renard"), ("officer", "Renard"), ("captain, taken in the prize", "Renard")):
    again = GameClient("http://localhost:8000", who, http=g.http, ship=ship)
    try:
        print("SHE ASKS AGAIN for", who, json.dumps(again.station(HERS, "api"))[:400])
    except Exception as e:
        print("SHE ASKS AGAIN for", who, type(e).__name__, str(e)[:700])

t1 = w.clock.tick
while not any(e.kind == "prize.rising_won" for e in ren.log):
    w.tick()
    turn(w.clock.tick, False)
    assert w.clock.tick < t1 + 9000
put_by("retaken")
lists("retaken")
print("her log:", *[(e.tick, e.kind, e.text[:230]) for e in ren.log
                    if e.kind.startswith(("prize", "agent", "station", "person")) and e.tick > t0 + 60],
      sep="\n   ")
mine = ours.turns()
print("OURS IS TOLD:", mine["released"], mine["words"], "|", mine.get("state_words"))
print("who commands:", ren.people.captain.name, ren.vessel.nation)
again = GameClient("http://localhost:8000", "captain", http=g.http, ship="Renard")
try:
    r = again.station(HERS, "api")
    print("SHE ASKS AGAIN:", r["phase"], r["released"] if "released" in r else "", r.get("words", "")[:300])
except Exception as e:
    print("SHE ASKS AGAIN:", type(e).__name__, str(e)[:500])
w.run(30)
s = ren.agents["captain"]
print("an order of hers:", s.open_sample is not None,
      again.reply(Reply(calls=(call("submit_order", text="steer S"),)))["state_words"]
      if s.open_sample is not None else "")
w.run(5)
print("   ", [(e.kind, e.actor, e.text[:200]) for e in ren.log if e.tick > w.clock.tick - 6])
for _ in range(600):
    w.tick()
    s = ren.agents["captain"]
    if w.clock.tick % 13 == 0 and s.open_sample is not None and not s.agent.released:
        again.reply(Reply(calls=(idle,)))
lists("ten minutes after")
put_by("seated again")
print("files", sorted(p.name for p in (out / "saves").glob("*.json")))
