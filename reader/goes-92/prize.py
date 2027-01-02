# ruff: noqa
"""667: OUR officer under a director's seat goes as prize master into the Renard, whose captain (another model) strikes. key=value..
budget="2 hours"|"40 samples"  again=1 (his door drops at 600; `seat again:`; his door comes back)  twice=1 (drops and comes back within the minute, no order)
launch=1 (the player goes down into the launch before she is taken)  end=none|unseat|drop|wait  after=seconds"""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent, director as D
from freesail.agents.harness import harnesses_of
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats
from tests.test_mcp_server import Game
from tests.test_replies_placed import call, first_action
a = dict(budget="2 hours", again="", twice="", launch="", end="wait", after="7500", follow=""); a.update(x.split("=", 1) for x in sys.argv[1:])
ONE, TWO = "one-made-up-model", "two-made-up-model"; print("#####", a)
d = Path(tempfile.mkdtemp())
for m in (ONE, TWO): consent.Record(m, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent")
g = Game(d, first_action()); w = g.world; w.consent_records_dir = str(d / "consent"); w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}
def order(t, by="the director"): e = w.world_order(t, by); print(f"   [{w.clock.tick}] {t!r}:", e.data.get("result"), e.text[:360]); return e
order(f"seat: {ONE} as officer for {a['budget']}")
def door(st, ship="", m=ONE):
    c = GameClient("http://localhost:8000", st, http=g.http, ship=ship)
    try: x = c.station(m, "api"); print(f"   [{w.clock.tick}] door {st} {ship}:", x["phase"], x["words"][-110:]); return c
    except Exception as e: print(f"   [{w.clock.tick}] door {st} {ship} refused:", str(e)[:300]); return None
ours = door("officer"); hers = door("captain", "Renard", TWO); him = w.agents["officer of the watch"]; ren = next(h for h in w.hulls.values() if getattr(h.ship, "name", "") == "Renard"); idle = Reply(calls=(call("stand_by", until="a notable event"),)); cap = ren.agents["captain"]
def show(t):
    print(f"  == {t} [{w.clock.tick}] followed {w.own.ship.name} | held", {k: (seats.used_words(w, k, s), {x: s.get(x) for x in ("admitted", "waits", "idle", "follows")}) for k, s in w.director_seats.items()}, "kept", {k: s.get("used") for k, s in seats.ended_seats(w).items()})
    for hull in w.hulls.values():
        for k, h in hull.agents.items(): print("      ", hull.ship.name, "|", k, h.model_name, h.agent.state, "samples", h.agent.samples, "since", h.agent.stationed_tick, h.agent.released_reason[:90])
def L(v): return {**{k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}, "director": [(e.tick, e.text) for e in D.log_of(v).entries], "seats": json.dumps([v.director_seats, seats.ended_seats(v)], sort_keys=True), "stations": [(k, h.model_name, h.agent.released, h.agent.samples) for hull in v.hulls.values() for k, h in hull.agents.items()]}
def roads(t):
    p = d / f"{t}.json"; replay.save_to_file(w, p)
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try: v = replay.load(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r)
        except Exception as e: print("      load", t, r, type(e).__name__, str(e)[:200]); continue
        x, y = L(v), L(w); bad = {k: next(((i, j) for i, j in zip(x.get(k, []), y[k]) if i != j), "length") if isinstance(y[k], list) else (x.get(k), y[k]) for k in y if x.get(k) != y[k]}; print("      load", t, r, "AS PLAYED" if not bad else str(bad)[:500], flush=True)
def tend():
    t = w.clock.tick
    if t % 11 == 0:
        for _hull, h in harnesses_of(w):
            if h.model_name == ONE and h.open_sample is not None and not h.agent.released and ours: ours.reply(idle)
lent = struck = False; fired = 0
while not any(e.kind == "prize.possessed" for e in ren.log.tail(20)):
    w.tick(); t = w.clock.tick; tend()
    if t > 3500: print("   never taken"); break
    if (a["again"] or a["twice"]) and t == 600: ours.release("the door closed"); print("   [600] his door closed:", him.agent.released_reason)
    if a["twice"] and t == 610: ours = door("officer")
    if a["again"] and t == 700: show("dropped"); order("seat again: officer")
    if a["again"] and t == 760: ours = door("officer"); show("back")
    fired += any(e.kind == "action.fired" and e.tick == t for e in w.log.tail(12))
    if cap.open_sample is not None and not cap.agent.released:
        if not struck and fired >= 6: hers.reply(Reply(calls=(call("submit_order", text="strike the colours"),))); struck = True; print(f"   [{t}] she strikes"); S0 = t
        elif t % 7 == 0: hers.reply(Reply(calls=((idle.calls[0] if lent else call("hand_over", note="By the book.")),))); lent = True
    if a["launch"] == "before" and struck and t == S0 + 5: print("    he:", w.submit("heave to").text[:90])
    if a["launch"] == "before" and struck and t > S0 + 60 and t % 10 == 0 and w.own.ship.name == "Sherbourne": e = w.submit("go to the boat"); e.kind == "order.rejected" or print(f"    [{t}] he:", e.text[:120])
him = next((h for _u, h in harnesses_of(w) if h.model_name == ONE and not h.agent.released), him)
show("taken")
if a["launch"] == "after":
    print("    he:", w.submit("heave to").text[:90])
    for _ in range(60):
        w.run(10); e = w.submit("go to the boat")
        if e.kind != "order.rejected": break
    print("    he:", e.text[:140])
w.run(65); show("past the look"); roads("past the look"); order(f"seat: {ONE} as officer for 5 samples")
if a["end"] == "unseat": order("unseat: officer")
if a["end"] == "drop": ours.release("the door closed"); order("seat again: officer"); w.run(61); order("seat again: officer"); ours2 = door("officer"); show("a door at his old post")
if a["end"] == "leaves":  # he leaves the prize again: by his own orders, aboard us
    from tests.test_replies_placed import call as C_
    for _ in range(2400):
        w.tick()
        if him.open_sample is not None and not him.agent.released:
            t = w.clock.tick; ours.reply(Reply(calls=((C_("submit_order", text="send the boat to the Sherbourne with the captain"),) if not him.visiting or him.world is ren else ()) + (C_("stand_by", until="a notable event"),)))
        if him.world is w.first_hull: break
    show("he has left the prize?"); roads("left"); order("seat again: officer")
for _ in range(int(a["after"])): w.tick(); tend()
show("after"); print("    the director's log:", [(e.tick, e.text) for e in D.log_of(w).entries if e.kind == "director.seat"]); print("    ashore of it, the officer's post:", [k for k in (w.first_hull.agents or {})]); print("    ONE's words:", him.agent.released_reason); roads("end")
