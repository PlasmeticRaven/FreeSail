# ruff: noqa
"""A seat in the director's book (ended by its door's drop): what happens to the station or the
model between, then `seat again:`; and the budget over many drops."""
import sys, tempfile, traceback, json
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "tests"))
from test_agent_api import WEIGHTS, Game, _door, _granted, _reply
from test_seat_again import KEY, OFFICER, _seated, _stand_by, _the_door_drops
from freesail.agents import consent, director as D
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import seats
from freesail.world.orders import director_seats
OTHER = "another-made-up-model, for the seat"

def say(e): return f"[{e.data.get('result')}] {e.text}"[:330]
def state(g):
    s = director_seats(g.world).get(KEY); b = seats.ended_seats(g.world).get(KEY)
    o = g.world.agents.get("officer of the watch")
    print("   seat:", s and {k: s[k] for k in s if k in ("samples_at","admitted","budget")}, "used words:", s and seats.used_words(g.world, KEY, s),
          "| book used:", b and b["used"], "| station:", o and (o.model_name[:12], "released" if o.agent.released else "here", o.agent.samples))
def take(g, model=WEIGHTS):
    r = g.http.post("/api/agents/officer", json={"model_name": model, "door": "mcp"})
    a = r.json()
    w = a.get("words", a.get("detail"))
    print("   door:", r.status_code, str(w)[-330:])
    return a if r.status_code == 200 else None
def drop(g, key):
    g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": key}); g.driver.tick(120)
def yes(g, model): consent.Record(model, "a test runtime", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(g.records)

def leaves_later(t, how):
    "after the drop the owner seats the same model there at a chat door, and it leaves"
    g, a = _seated(t, "10 samples"); _stand_by(g, a["key"], 3); _the_door_drops(g, a["key"]); state(g)
    b = take(g); state(g)
    _stand_by(g, b["key"], 2)
    if how == "captain": print("   captain:", g.order("stand down the officer")["text"])
    elif how == "opt_out": r = _reply(g, "officer", b["key"], "", ("opt_out", {"note": "I do not want this."}))
    else: r = _reply(g, "officer", b["key"], "", ("stand_down", {"note": "I would rather not go on."}))
    g.driver.tick(120); state(g)
    print("   budget line:", D.budget_words(g.world)[-330:])
    print("   seat again:", say(g.world.world_order(OFFICER, "the director")))
    take(g); state(g)

def held_by_other(t):
    "another model holds the station between"
    g, a = _seated(t, "10 samples"); yes(g, OTHER); _stand_by(g, a["key"], 3); _the_door_drops(g, a["key"]); state(g)
    b = take(g, OTHER); _stand_by(g, b["key"], 6)
    print("   while it is held:", say(g.world.world_order(OFFICER, "the director")))
    drop(g, b["key"]); state(g)
    print("   after it left:", say(g.world.world_order(OFFICER, "the director"))); state(g)
    c = take(g); state(g)
    if c:
        n0 = g.world.agents["officer of the watch"].agent.samples
        for i in range(14):
            o = g.world.agents["officer of the watch"]
            if o.agent.released: break
            _stand_by(g, c["key"], 1)
        print("   samples it had in the second taking before the stand-down:", o.agent.samples - n0 + 1, "(first 4)"); state(g)

def gives(t):
    "the captain or owner gives up / takes back after the drop"
    g, a = _seated(t, "10 samples"); _stand_by(g, a["key"], 3); _the_door_drops(g, a["key"])
    for w in ("stand down the officer", "I have the deck"): print("  ", w, ":", g.order(w)["text"][:200])
    print("   unseat:", say(g.world.world_order("unseat: officer of the watch", "the director"))); state(g)
    print("   again:", say(g.world.world_order(OFFICER, "the director")))

def final_elsewhere(t, v):
    g, a = _seated(t, "10 samples"); _stand_by(g, a["key"], 3); _the_door_drops(g, a["key"])
    b = _door(g, "lookout", WEIGHTS)
    if v == "opt_out": _reply(g, "lookout", b["key"], "", ("opt_out", {"note": "enough"}))
    else: _reply(g, "lookout", b["key"], "", ("stand_down", {"note": "enough"}))
    print("   left the lookout by", v, "; record:", [ (p.read_text()[:0], ) for p in g.records.glob('*')] and consent.find(g.records, WEIGHTS).verdict if hasattr(consent,'find') else '')
    print("   again:", say(g.world.world_order(OFFICER, "the director"))); take(g); state(g)

def cycles(t, unit):
    g, a = _seated(t, "10 samples" if unit == "samples" else "2 hours"); tot = 0
    for i in range(12):
        _stand_by(g, a["key"], 1)
        o = g.world.agents["officer of the watch"]
        if o.agent.released: print("   stood down in round", i, [x.by for x in o.agent.leavings][-1]); break
        g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": a["key"]}); g.driver.tick(60)
        e = g.world.world_order(OFFICER, "the director")
        print("  ", i, e.data.get("result"), "| line:", D.budget_words(g.world).split("owner's key:")[-1][-120:], "| samples at the station", o.agent.samples, "made", g.world.director_seats_made, "again", g.world.director_seats_again)
        if e.data.get("result") != "done": print("    ", say(e)); break
        r = g.http.post("/api/agents/officer", json={"model_name": WEIGHTS, "door": "mcp"}).json()
        if "key" not in r: print(r); break
        a = r
    state(g)
    print("   again after the end:", say(g.world.world_order(OFFICER, "the director")))

def record_gone(t):
    g, a = _seated(t, "10 samples"); _stand_by(g, a["key"], 3); _the_door_drops(g, a["key"])
    for p in g.records.glob("*"): p.unlink()
    print("   again:", say(g.world.world_order(OFFICER, "the director")))

scenes = [(leaves_later, "captain"), (leaves_later, "opt_out"), (leaves_later, "stand_down"), (held_by_other,), (gives,), (final_elsewhere, "opt_out"), (final_elsewhere, "stand_down"), (cycles, "samples"), (cycles, "hours"), (record_gone,)]
for f, *args in scenes:
    print("\n==", f.__name__, *args)
    with tempfile.TemporaryDirectory() as t:
        try: f(Path(t), *args)
        except Exception: traceback.print_exc(limit=-3, file=sys.stdout)
