# ruff: noqa
"""651 meets 667: a director's seat on our own ship or another, whose holder goes to another ship while the captain is aboard or in the
launch. Orders alone but where said. argv: scene.. (ours oursL drop own xs taken takenup)"""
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
from tests.test_between_hulls import _brig_alongside
from tests.test_mcp_server import Game
from tests.test_replies_placed import call
ONE = "one-made-up-model"; IDLE = Reply(calls=(call("stand_by", until="an urgent event or 'ten minutes'"),)); NOP = Reply(calls=(call("stand_by", until="a notable event"),)); MIN = Reply(calls=(call("stand_by", until="1 minute"),))
class P:
    def __init__(s):
        s.w, s.v, s.x = _brig_alongside(); s.w.world_order('ship "X": order heave to for two watches', "t"); s.d = Path(tempfile.mkdtemp()); consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(s.d / "consent")
        s.w.consent_records_dir = str(s.d / "consent"); s.w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}; s.g = Game(s.d, world=s.w); s.c = None; s.q = []; s.own = False
    def o(s, t, by="the director"): e = s.w.world_order(t, by); print(f"   [{s.w.clock.tick}] {t}:", e.data.get("result"), "|", e.text[:330]); return e
    def me(s, *t):
        for x in t: e = s.w.submit(x); print("    he:", x, "->", e.text[:120])
    def door(s, st="officer", ship=""):
        c = GameClient("http://localhost:8000", st, http=s.g.http, ship=ship)
        try: x = c.station(ONE, "api"); print(f"   [{s.w.clock.tick}] door {st} {ship}:", x["phase"], x["words"][-120:]); s.c = c
        except Exception as e: print(f"   [{s.w.clock.tick}] door {st} {ship} refused:", str(e)[:260])
    def run(s, n):
        for _ in range(n):
            s.w.tick()
            if s.own:
                for _u, h in harnesses_of(s.w):
                    if h.model_name == ONE and h.open_sample is not None and not h.agent.released:
                        if s.q: t = s.q.pop(0); k = len(h.world.log); s.c.reply(Reply(calls=(call("submit_order", text=t), MIN.calls[0]))); print(f"    [{s.w.clock.tick}] officer: {t} -> {h.world.ship.name}:", [str(x.get("result"))[:130] for z in h.turns[-3:] if isinstance(z.content, dict) for x in z.content.get("tool_results", ()) if x["name"] == "submit_order"][-1:])
                        else: s.c.reply(MIN)
            elif s.w.clock.tick % 100 == 0 and s.c:
                for _u, h in harnesses_of(s.w):
                    if h.model_name == ONE and h.open_sample is not None and not h.agent.released: s.c.reply(NOP)
    def show(s, t):
        w = s.w; print(f"  == {t} [{w.clock.tick}] followed {w.own.ship.name} | held", {k: (seats.used_words(w, k, q), q.get("waits")) for k, q in w.director_seats.items()}, "kept", {k: q.get("used") for k, q in seats.ended_seats(w).items()})
        for hull in w.hulls.values():
            for k, h in hull.agents.items(): print("      ", hull.ship.name, "|", k, h.agent.state, "samples", h.agent.samples, h.agent.released_reason[:90])
    def L(s, v): return {**{k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}, "director": [(e.tick, e.text) for e in D.log_of(v).entries], "seats": json.dumps([v.director_seats, seats.ended_seats(v)], sort_keys=True), "stations": [(k, h.model_name, h.agent.released, h.agent.samples) for hull in v.hulls.values() for k, h in hull.agents.items()]}
    def roads(s, t):
        p = s.d / "g.json"; replay.save_to_file(s.w, p)
        for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
            try: v = replay.load(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r)
            except Exception as e: print("      load", t, r, type(e).__name__, str(e)[:200]); continue
            x, y = s.L(v), s.L(s.w); bad = {k: next(((i, j) for i, j in zip(x.get(k, []), y[k]) if i != j), "length") if isinstance(y[k], list) else (x.get(k), y[k]) for k in y if x.get(k) != y[k]}; print("      load", t, r, "AS PLAYED" if not bad else str(bad)[:420], flush=True)
    def log(s): print("    director's log:", [(e.tick, e.text) for e in D.log_of(s.w).entries if e.kind == "director.seat"])
def ours(launch, drop=False):
    p = P(); p.o(f"seat: {ONE} as officer for 1 hours"); p.door(); p.run(60); man = p.w.stations.holder("officer of the watch").name
    if launch: p.me("go to the boat", "out oars"); p.run(70)
    p.o(f'person: "{man}" goes aboard the X by the boat', "t"); p.run(130); p.show("visiting"); p.roads("visiting"); p.o(f"seat: {ONE} as officer for 5 samples")
    if drop:
        p.c.release("the door closed"); p.run(61); p.show("door gone on his visit"); p.o("seat again: officer"); p.door(); p.run(70); p.show("come back")
    if launch: p.me("come aboard"); p.run(60); p.show("the captain aboard again")
    p.o(f'person: "{man}" comes aboard the {p.w.first_hull.ship.name}', "t"); p.run(130); p.show("home"); p.run(3700); p.show("past the hour"); p.log(); p.roads("end")
def unseat_visit(launch):
    p = P(); p.o(f"seat: {ONE} as officer for 1 hours"); p.door(); p.run(60); man = p.w.stations.holder("officer of the watch").name
    if launch: p.me("go to the boat", "out oars"); p.run(70)
    p.o(f'person: "{man}" goes aboard the X by the boat', "t"); p.run(130); p.o("unseat: X"); p.o("unseat: officer"); p.run(70); p.show("given up"); p.log(); p.roads("given up")
def own():
    p = P(); p.o(f"seat: {ONE} as officer for 1 hours"); p.door(); p.run(60); h = p.w.agents["officer of the watch"]
    for t in ("go to the boat", "out oars"):
        for _ in range(200):
            if h.open_sample is not None: break
            p.w.tick()
            if p.w.clock.tick % 100 == 0: h.add_word("your turn", "a word from the test")
        print("    officer:", t, str(p.c.reply(Reply(calls=(call("submit_order", text=t),))))[:80]); p.w.run(3)
    p.run(130); p.show("the officer in the launch himself"); p.c.release("the door closed"); p.run(61); p.show("his door gone"); p.o("seat again: officer"); p.door(); p.run(60); p.show("back"); p.run(3700); p.show("past the hour"); p.log()
def xs():
    from freesail.world.water import WaterState
    p = P(); p.o(f"seat: {ONE} as officer of the watch of X for 1 hours"); p.door("officer", "X"); p.run(60); man = p.x.stations.holder("officer of the watch").name; p.o(f'person: "{man}" comes aboard the {p.w.ship.name}', "t"); p.run(130); p.show("X's officer visits us")
    with p.w.as_hull(p.x): p.x.water._founder(WaterState(), p.w.clock.tick)
    p.run(130); p.show("his ship sunk (by my hand)"); p.run(3600); p.show("past the hour"); p.log()
def taken(give_up):
    from freesail.world import prizes
    p = P(); p.o(f"seat: {ONE} as captain of X for 1 hours"); p.door("captain", "X"); p.run(60); p.me("go to the boat", "out oars"); p.run(130); p.show("he away, her seat kept")
    if give_up: p.o("unseat: X"); p.run(61); p.show("given up")
    p.v.struck = True; root = p.w; ownv = root.first_hull.vessel; prizes.possess(root, ownv, p.v, by="a boarding"); p.run(5); p.o("seat again: X"); p.run(61); p.show("she is taken (by my hand), he in the launch"); p.run(3600); p.show("past the hour"); p.log()
def refusal():
    p = P(); p.o(f"seat: {ONE} as officer for 1 hours"); p.door(); p.run(60); p.me("go to the boat", "out oars"); p.run(70); p.o(f"seat: {ONE} as officer for 5 samples"); p.o(f"seat: {ONE} as officer of {p.w.first_hull.ship.name} for 5 samples")
def word(launch, how):
    """he goes by his own orders; the captain aboard, or with him in the launch"""
    p = P(); p.own = True; p.o(f"seat: {ONE} as officer for 1 hours"); p.door(); p.run(20)
    p.q = ["go to the boat"]; p.run(130)
    if launch: p.me("go to the boat", "out oars", "come alongside the X"); p.run(900); p.show("alongside"); p.q = ["go aboard the X"]; p.run(200)
    else: p.q = ["out oars", "come alongside the X"]; p.run(900); p.q = ["go aboard the X"]; p.run(200)
    p.show("he has gone"); p.roads("gone"); p.o(f"seat: {ONE} as officer for 5 samples")
    if how == "drop": p.c.release("the door closed"); p.run(61); p.show("door gone"); p.o("seat again: officer"); p.door(); p.run(130); p.show("come back"); p.roads("come back")
    if how == "unseat": p.o("unseat: X"); p.o("unseat: officer"); p.run(70)
    p.run(3800); p.show("past the hour"); p.log(); p.roads("end")
def grant():
    p = P(); p.me("go to the boat", "out oars", "come alongside the X"); p.run(1250); print("   followed", p.w.own.ship.name); p.o(f"seat: {ONE} as officer of the watch of X for 5 samples"); p.o(f"seat: {ONE} as officer for 5 samples")
def byhand(launch):
    """he is put aboard the X by the game's own road, called by my hand; the captain aboard or in the launch; his door drops and comes back; he goes home"""
    from freesail.world import movement as M
    p = P(); p.o(f"seat: {ONE} as officer for 1 hours"); p.door(); p.run(60); man = p.w.stations.holder("officer of the watch")
    if launch: p.me("go to the boat", "out oars"); p.run(70)
    M.put_aboard(p.w, man, p.x, by="the boat"); p.run(130); p.show("on a visit"); p.o(f"seat: {ONE} as officer for 5 samples")
    p.c.release("the door closed"); p.run(61); p.show("his door gone"); p.o("seat again: officer"); p.door(); p.run(130); p.show("his door back"); M.put_aboard(p.w, man, p.w.first_hull, by="the boat"); p.run(130); p.show("home"); p.run(3800); p.show("past the hour"); p.log()
def xcaptain(how):
    """the X's captain, a model's under a director's seat, comes aboard us by his own orders; given up there, or spent"""
    p = P(); p.own = True; p.o(f"seat: {ONE} as captain of X for " + ("1 hours" if how == "unseat" else "50 samples")); p.door("captain", "X"); p.run(130); p.q = ["send the boat to the frigate with the captain"]
    for _ in range(30):
        p.run(60)
        if any(h.visiting for _u, h in harnesses_of(p.w)): break
        if not p.q and p.w.clock.tick % 240 < 60: p.q = ["send the boat to the frigate with the captain"]
    p.show("he has come"); p.run(61); p.roads("come")
    if how == "unseat": p.o("unseat: X"); p.run(70)
    if how == "last": p.w.tick()
    p.run(1200 if how != "spent" else 2400); p.show("after"); p.log(); p.roads("end")
S = {"xu": lambda: xcaptain("unseat"), "xn": lambda: xcaptain("spent"), "h": lambda: byhand(False), "hL": lambda: byhand(True), "grant": grant, "w": lambda: word(False, ""), "wd": lambda: word(False, "drop"), "wu": lambda: word(False, "unseat"), "wL": lambda: word(True, ""), "wLd": lambda: word(True, "drop"), "wLu": lambda: word(True, "unseat"), "ours": lambda: ours(False), "oursL": lambda: ours(True), "drop": lambda: ours(False, True), "dropL": lambda: ours(True, True), "up": lambda: unseat_visit(False), "upL": lambda: unseat_visit(True), "own": own, "xs": xs, "taken": lambda: taken(False), "takenup": lambda: taken(True), "refusal": refusal}
for k in sys.argv[1:]:
    print("#####", k)
    try: S[k]()
    except Exception as e: import traceback; traceback.print_exc()
