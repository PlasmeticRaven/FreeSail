# ruff: noqa
"""VERDICT-85's third edge: one made-up model in both ships. argv: scene..
samples N / hours N: her captain under the director's seat, admitted; taken; our officer her prize master.
nodoor N: the seat held for her captain's station and no door come (her rules' captain fights); then the same.
ours N: OUR officer under the director's seat, as he goes to her as prize master.
both N: both under seats. again: a new seat asked for her captain's station while he has her."""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent, director as D
from freesail.agents.harness import harnesses_of
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats
from tests import test_replies_placed as scenes
ONE = "one-made-up-model"; first, sits = scenes.first_action, scenes.seat
def play(hers, ours, door=True, ticks=1915, after=3900):
    game, d = [], Path(tempfile.mkdtemp()); consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent")
    def granted():
        w = first(); w.consent_records_dir = str(d / "consent"); w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}
        for who, b in (("captain of Renard", hers), ("officer", ours)):
            if b: e = w.world_order(f"seat: {ONE} as {who} for {b}", "the director"); print("   ", e.data.get("result"), e.text[:140])
        game.append(w); return w
    def as_one(hull, station, _n):
        h = sits(hull, station, ONE if (door or station.name != "captain") else "another-model"); w = game[0]
        key = seats.match(w, str(hull.id) if station.name == "captain" else "", station.name, ONE)
        if key and (door or station.name != "captain"): seats.taken(w, key, 0)
        return h
    scenes.first_action, scenes.seat = granted, as_one
    try: w, ren, struck = scenes.strike_scene(ticks)
    finally: scenes.first_action, scenes.seat = first, sits
    def show(t):
        print(f"  == {t} [{w.clock.tick}] seats", {k: (seats.used_words(w, k, s), s.get("admitted")) for k, s in w.director_seats.items()}); [print("      ", hull.id, k, h.model_name, h.agent.state, "samples", h.agent.samples, h.agent.released_reason[:80]) for hull in w.hulls.values() for k, h in hull.agents.items()]
    show("before she is taken"); w.run(120); show("taken"); w.run(after); show("after")
    print("    the director's log:", [(e.tick, e.text) for e in D.log_of(w).entries if e.kind == "director.seat"])
    return w, ren
def roads(w, ren):
    p = Path(tempfile.mkdtemp()) / "g.json"; replay.save_to_file(w, p); L = lambda v: ([(e.tick, e.kind, e.text) for e in v.log], [(e.tick, e.kind, e.text) for e in v.hulls[ren.id].log], [e.text for e in D.log_of(v).entries], sorted(v.director_seats))
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        v = replay.load(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r); print("      load", r, [a == b for a, b in zip(L(v), L(w))], flush=True)
for a in sys.argv[1:]:
    k, _, b = a.partition("="); print("#####", k, b)
    if k == "hers": w, r = play(b, "")
    if k == "nodoor": w, r = play(b, "", door=False)
    if k == "ours": w, r = play("", b)
    if k == "both": w, r = play(b, b)
    if k == "again": w, r = play(b, "", after=120); e = w.world_order(f"seat: {ONE} as captain of Renard for 5 samples", "the director"); print("    asked again:", e.data.get("result"), e.text[:260])
    roads(w, r)
