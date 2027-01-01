# ruff: noqa
"""A director's seat on the player's own ship while he goes to his launch, to a ship he takes
command of, and back, by scripted stand-ins at the agents' own door (no model, no client program).
argv: out dir, scene.."""
import json, os, sys
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from tests.test_mcp_server import Game
WEIGHTS = "made-up-model-of-the-watch-9"
from freesail.agents import consent, director as D
from freesail.agents.harness import all_agents
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.world import seats
from freesail.world.orders import director_seats
from tests.test_replies_placed import call

OFF = "officer of the watch"
IDLE = call("stand_by", until="a notable event")
OTHER = "made-up-model-of-the-dog-7"


class Play:
    def __init__(self, out, fly=False):
        out.mkdir(parents=True, exist_ok=True)
        for m in (WEIGHTS, OTHER):
            consent.Record(m, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(out / "consent")
        if fly:
            from tests.test_ship_changed import fly_given_at_falmouth
            w, self.fly = fly_given_at_falmouth()
        else:
            from freesail.world.scenarios import begin, load_scenario, make_scenario_world
            sf = load_scenario("data/scenarios/lesson-falmouth.yaml"); w = make_scenario_world(sf); begin(w, sf)
        self.g = Game(out, world=w); self.w = w; self.d = self.g.driver; self.out = out
        w.consent_records_dir = str(out / "consent")
        w.scenario.director = {"models": [WEIGHTS, OTHER], "seats": 4, "seats_in_voyage": 9}
        D.set_brief(w, "quiet-passage", source="the test")
        if not fly:
            self.d.tick(600); self.d.submit("heave to"); self.d.tick(600)
        self.ship = w.own; self.cl = {}

    def order(self, text):
        with self.d.lock: e = self.w.world_order(text, "the director")
        print(f"  [{self.w.clock.tick}] DIRECTOR {text} -> {e.data.get('result')}: {e.text[:330]}"); return e

    def door(self, station="officer", model=WEIGHTS, ship=""):
        c = GameClient("http://localhost:8000", station, http=self.g.http, ship=ship)
        try: a = c.station(model, "api"); print(f"  [{self.w.clock.tick}] DOOR {station} {ship} -> {a['phase']}: {a.get('words','')[-230:]}")
        except Exception as e: print(f"  [{self.w.clock.tick}] DOOR {station} {ship} -> {type(e).__name__}: {str(e)[:330]}"); return None
        self.cl[station] = c; return c

    def run(self, s, answer=True):
        for _ in range(s // 20):
            self.d.tick(20)
            for h in [h for _, h, _ in all_agents(self.w)]:
                if answer and h.open_sample is not None and not h.agent.released:
                    h.deliver(Reply(calls=(IDLE,)))

    def me(self, *words):
        for x in words:
            e = self.d.submit(x); print(f"  [{self.w.clock.tick}] CAPTAIN {x} -> {(e.text if e else '')[:160]}")

    def show(self, when):
        w = self.w
        print(f"  == {when} [{w.clock.tick}] followed {w.own.id}, his ship {w.players.id}")
        for k, s in director_seats(w).items():
            h = seats.holder_of_seat(w, k, s)
            print("     seat", k, {a: b for a, b in s.items() if a in ("model", "budget", "unit", "hull", "what", "admitted", "samples_at")}, "|", seats.used_words(w, k, s), "| holder", h and (h.world.id if hasattr(h.world, "id") else "world", h.station.name, h.agent.state, h.agent.samples))
        if not director_seats(w): print("     NO SEAT")
        for name, h, _ in all_agents(w): print("     station", name, "|", h.model_name, h.agent.state, "samples", h.agent.samples, h.agent.released_reason[:80])
        print("     told:", [x.text[:170] for x in D.log_of(w).entries if x.kind == "director.seat"][-3:])

    def roads(self, what):
        from freesail.api.session import ship_factory
        from freesail.core import replay
        p = self.out / f"{what}.json"; replay.save_to_file(self.w, p, checkpoint=True)
        for road in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
            try:
                v = replay.load(p, ship_factory)[0] if road == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=road)
            except Exception as e: print("    ", what, road, "RAISED", type(e).__name__, str(e)[:200]); continue
            print("    ", what, road, "log", v.log.digest() == self.w.log.digest(), "seats", json.dumps(director_seats(v), default=str) == json.dumps(director_seats(self.w), default=str), "director's log", [x.text for x in D.log_of(v).entries] == [x.text for x in D.log_of(self.w).entries],
                  "stations", [(n, h.agent.state, h.agent.samples) for n, h, _ in all_agents(v)] == [(n, h.agent.state, h.agent.samples) for n, h, _ in all_agents(self.w)], flush=True)


LAUNCH = ("go to the boat", "out oars", "give way")


def back(p): p.me("come alongside"); p.run(600); p.me("come aboard"); p.run(120)


def launch(p):
    "the officer seated for 30 samples; he is in his launch; the budget runs out there"
    p.order(f"seat: {WEIGHTS} as officer for 1 hours"); p.door(); p.run(120); p.show("seated"); p.me(*LAUNCH); p.run(600); p.show("ten minutes away"); p.roads("away"); p.run(3600); p.show("past its hour, he is away"); back(p); p.show("back"); p.roads("back")


def door_comes(p):
    "held before he goes; the door comes while he is in his launch; and when he is back"
    p.order(f"seat: {WEIGHTS} as officer for 6 samples, within 1 hour"); p.me(*LAUNCH); p.run(120); p.door(); p.run(180); p.show("the door came"); back(p); p.door(); p.run(120); p.show("back, the door again")


def from_launch(p):
    "seats ordered while he is in the launch: whose master"
    p.me(*LAUNCH); p.run(60); p.order(f"seat: {WEIGHTS} as master for 50 samples"); p.order(f"seat: {OTHER} as officer for 50 samples"); p.show("ordered"); p.door("master"); p.run(120); p.show("its door came"); back(p); p.show("back")
    p.order(f"seat: {OTHER} as master for 50 samples"); p.door("master", OTHER); p.run(120); p.show("the ship's master asked for"); p.order("unseat: master"); p.show("unseated"); p.roads("launch")


def fly(p):
    "seated at his old ship; he takes command of the Fly"
    p.order(f"seat: {WEIGHTS} as officer for 1 hours"); p.door(); p.run(120); p.show("seated"); take_fly(p); p.show("he has the Fly"); p.run(600); p.show("ten minutes on"); p.roads("fly"); p.order(f"seat: {OTHER} as officer for 50 samples"); p.run(3600); p.show("past its hour"); p.roads("fly late")


def take_fly(p):
    from freesail.world import knowledge
    p.me("go to the boat", "come alongside the Fly")
    me = knowledge.players_person(p.w)
    for _ in range(60):
        p.run(60)
        if str(me.hull) == str(p.fly.id): break
    p.me("take command of her"); p.run(60)


def fly_door(p):
    "held at his old ship with no door yet; he takes command of the Fly; then the door comes"
    p.order(f"seat: {WEIGHTS} as officer for 6 samples"); take_fly(p); p.show("he has the Fly"); p.door(); p.show("the door came"); p.run(300); p.show("five minutes on"); p.run(7200); p.show("two hours on"); p.roads("fly door")


def again_away(p):
    "seated; he is in his launch; the door goes and the model asks again at a new door"
    p.order(f"seat: {WEIGHTS} as officer for 50 samples"); c = p.door(); p.run(120); p.me(*LAUNCH); p.run(120); p.show("away")
    print("  leaves:", str(c.leave("the client went away") if hasattr(c, "leave") else c.close())[:200]); p.run(120); p.show("its door gone"); p.order("seat again: officer"); p.door(); p.run(120); p.show("asked again"); back(p); p.show("back")


def held_there(p):
    "a seat ordered while he is in the launch; he is back before its door comes"
    p.me(*LAUNCH); p.run(60); p.order(f"seat: {WEIGHTS} as officer for 6 samples"); back(p); p.door(); p.run(300); p.show("back, and the door came"); p.roads("there")


out = Path(sys.argv[1])
for name in sys.argv[2:]:
    f = globals()[name]; print(f"##### {name}: {f.__doc__}", flush=True); f(Play(out / name, fly=name.startswith("fly")))
