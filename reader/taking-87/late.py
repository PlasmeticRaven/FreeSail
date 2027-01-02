# ruff: noqa
"""A director's seat of her captain, whose session drops, and is started again or not before she is taken by our officer, of one model.
argv: key=value..: join=1500 (her door comes) strike=1660 gap=230 (seat again so long after the drop; 0: never given) budget="1 hours" master=model|rules
save=both (a save 5 s after the taking, before the look, and one at the end) after=7300 ours=stay|drop new=1 (a NEW seat after the taking and our drop)"""
import os, sys, tempfile, json
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent, remote, director as D
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats
from tests.test_mcp_server import Game
from tests.test_replies_placed import call, first_action
a = dict(join="1500", strike="1660", gap="230", budget="1 hours", master="model", after="7300", ours="stay", new="", keep=""); a.update(x.split("=", 1) for x in sys.argv[1:])
ONE, AGAIN = "one-made-up-model", "seat again: Renard"; print("#####", a)
d = Path(tempfile.mkdtemp()); consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent")
g = Game(d, first_action()); w = g.world; w.consent_records_dir = str(d / "consent"); w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}
def order(t, by="the director"):
    e = w.world_order(t, by); print(f"   [{w.clock.tick}] {t!r}:", e.data.get("result"), e.text[:330]); return e
order(f"seat: {ONE} as captain of Renard for {a['budget']}")
ren = next(h for h in w.hulls.values() if getattr(h.ship, "name", "") == "Renard")
ours = None
if a["master"] == "model": ours = GameClient("http://localhost:8000", "officer", http=g.http); print(ours.station(ONE, "api")["phase"])
idle = Reply(calls=(call("stand_by", until="a notable event"),)); hers = None; lent = False; drop = None; given = False
def show(t):
    print(f"  == {t} [{w.clock.tick}] held", {k: (seats.used_words(w, k, s), {x: s.get(x) for x in ("admitted", "waits", "idle")}) for k, s in w.director_seats.items()}, "kept", {k: s.get("used") for k, s in seats.ended_seats(w).items()})
    for hull in w.hulls.values():
        for k, h in hull.agents.items(): print("      ", hull.ship.name, "|", k, h.model_name, h.agent.state, "samples", h.agent.samples, h.agent.released_reason[:90])
def L(v): return {"ours": [(e.tick, e.kind, e.text) for e in v.log], "hers": [(e.tick, e.kind, e.text) for e in v.hulls[ren.id].log], "director": [(e.tick, e.text) for e in D.log_of(v).entries], "seats": json.dumps([v.director_seats, seats.ended_seats(v)], sort_keys=True), "stations": [(k, h.model_name, h.agent.released, h.agent.samples) for hull in v.hulls.values() for k, h in hull.agents.items()]}
def roads(t, v=None):
    p = d / f"{t}.json"; replay.save_to_file(w, p)
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try: v = replay.load(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r)
        except Exception as e: print("      load", t, r, type(e).__name__, str(e)[:200]); continue
        x, y = L(v), L(w); print("      load", t, r, {k: x[k] == y[k] for k in x}, flush=True)
        if r == "checkpoint" and a["keep"]: v.run(70); print("        and run on a minute:", list(v.director_seats), list(seats.ended_seats(v)))
    if a["keep"]: 
        import shutil; shutil.copytree(d, a["keep"] + "-" + t, dirs_exist_ok=True)
def taken(): return bool((ren.ship.extra.get("prisoners") is not None) or "captain, taken in the prize" in ren.agents or any(e.kind == "prize.possessed" for e in ren.log.tail(20)))
h = None
while not taken():
    w.tick(); t = w.clock.tick
    if t > 3000: print("   never taken"); break
    if t == int(a["join"]): hers = GameClient("http://localhost:8000", "captain", http=g.http, ship="Renard"); x = hers.station(ONE, "api"); print(f"   [{t}] hers:", x["phase"], x["words"][-130:]); h = ren.agents["captain"]
    if h is not None and not h.agent.released and h.open_sample is not None:
        if t >= int(a["strike"]): hers.reply(Reply(calls=(call("submit_order", text="strike the colours"),))); hers.release("the door closed"); drop = t; print(f"   [{t}] struck, her door closed", h.agent.released_reason)
        elif not lent: hers.reply(Reply(calls=(call("hand_over", note="By the book."),))); lent = True
    if drop and not given and int(a["gap"]) and t >= drop + int(a["gap"]): given = True; order(AGAIN)
    if ours and t % 11 == 0 and w.agents.get("officer of the watch") and w.agents["officer of the watch"].open_sample is not None: ours.reply(idle)
show("taken"); w.run(5)
if a["ours"] == "drop" and ours: ours.release("the door closed")
roads("window"); order(AGAIN); w.run(61); show("past the look"); order(AGAIN)
if a["new"]:
    order(f"seat: {ONE} as captain of Renard for 1 hours"); c = GameClient("http://localhost:8000", "captain", http=g.http, ship="Renard")
    try: x = c.station(ONE, "api"); print("    a door for it:", x["phase"], x["words"][-130:])
    except Exception as e: print("    a door for it refused:", str(e)[:200])
    w.run(600); show("the new seat, ten minutes"); c.release("the door closed"); w.run(61); show("its door gone"); w.run(1200); order(AGAIN)
    try: x = c.station(ONE, "api"); print("    a door again:", x["phase"], x["words"][-130:])
    except Exception as e: print("    a door again refused:", str(e)[:200])
w.run(int(a["after"])); show("after"); print("    the director's log:", [(e.tick, e.text) for e in D.log_of(w).entries if e.kind == "director.seat"]); roads("end")
