# ruff: noqa
"""518 further: the player as her captain (a seat, `--ship`, command taken); an intent refused after the
word is given; the word to the officer of the same ship; a visiting captain's own station."""
import json, os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import captain, officer
from freesail.agents.fake import call
from freesail.agents.model import Reply
from freesail.agents.seat import seat_player
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.ui.console import aboard_ship
from tests.test_knowledge import world_at
W = "Your orders are changed"
def order(w, x): e = w.world_order(x, "the director"); print("   DIRECTOR", x, "->", e.data["result"], e.text[e.text.index(":") + 1:][:330]); return e
def met():
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}); w.submit("heave to"); w.world_order('ship: a corvette "X" of Britain at 49 30.3 N 5 30 W, bound for Falmouth', "t"); w.world_order('ship "X": intent bound for Falmouth', "t"); w.run(61); return w, w.vessels.find("X")
def fake(hull, make, name): h = Harness(hull, make(SamplingPolicy.in_lockstep(600, "urgent", "urgent"), world=hull), Fake([Reply(calls=(call("stand_by", until="eight bells"),))], loop=True), save=lambda *_: None); h.model_name = name; h.start(); return h
if "seat" in sys.argv:
    print("## the player seated at her captain's station"); w, b = met()
    try:
        s = seat_player(b.crew, "captain"); print("   seated", s.station.name, s.agent.state)
        order(w, 'ship "X": intent bound for Plymouth'); print("   told", s.agent.told, "| journal", [e.text[:90] for e in s.journal.entries][-2:], "| her log", [e.text[:120] for e in b.crew.log if W in e.text or "orders are changed" in e.text])
        print("   what he reads:", str(getattr(s, "reading", lambda: "")())[:300])
        for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
            v = replay.replay(json.loads(json.dumps(w.save())), ship_factory, road=road); k = getattr(v.vessels.find("X").crew, "player_seat", None); print("   ", road, k and k.agent.told)
    except BaseException as e: print("   ", type(e).__name__, str(e)[:300])
    print("## --ship X"); w, b = met()
    try: aboard_ship(w, "X", lambda s: None); print("   followed", w.own.id, "seat", getattr(b.crew, "player_seat", None)); n = len(b.crew.log); order(w, 'ship "X": intent bound for Plymouth'); w.run(5); print("   her log says", [e.text[:150] for e in list(b.crew.log)[n:]])
    except BaseException as e: print("   ", type(e).__name__, str(e)[:300])
    print("## command taken"); from tests.test_ship_changed import fly_taken_up
    w, fly, me, e = fly_taken_up(); n = len(fly.crew.log); order(w, 'ship "Fly": intent bound for Plymouth'); w.run(5); print("   brain", fly.brain, "her log", [e.text[:150] for e in list(fly.crew.log)[n:]], "| ours", [e.text[:150] for e in w.log if W in e.text])
if "refused" in sys.argv:
    print("## refused after the word"); w, b = met(); h = fake(b.crew, captain, "a made-up captain"); o = fake(b.crew, officer, "a made-up officer"); w.run(5)
    for x in ("bound for Timbuktu", "bound for Paris", "trade 10 tons of wine from Brest to Plymouth", "bound for Gibraltar", "cruise off the Lizard within 5 miles", "blockade Brest", "escort the X", "bound for Basel", "keep company with the Amazon", "lie at anchor in Falmouth", "chase the Amazon", "bound for Dresden", "bound for the North Pole", "bound for New York"):
        h.agent.word = None; o.agent.word = None; e = order(w, f'ship "X": intent {x}'); print("       captain's word:", h.agent.word, "| officer's:", o.agent.word, "| her intent now:", b.crew.captain.intent.words)
