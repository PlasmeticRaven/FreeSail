# ruff: noqa
"""A rules' captain's chase goes behind a head of land: the King's frigate off the Lizard, a French brig that goes round it, games by lot of two and a
quarter hours, the same on every tree for one seed. argv: seed n out"""
import json, math, random, sys, os
from datetime import datetime
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from types import SimpleNamespace
from freesail.api.session import make_world
T = SimpleNamespace(make_world=make_world, FRIGATE="data/ships/frigate-36.yaml")
from freesail.core.world import Scenario
from freesail.world.geo import Position, bearing_and_distance, destination, format_position
seed, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; got = []
def dm(p): return f"{int(p.lat_deg)} {(p.lat_deg % 1) * 60:.1f} N {int(-p.lon_deg)} {((-p.lon_deg) % 1) * 60:.1f} W"
for g in range(n):
    r = random.Random(f"chase {seed} {g}"); wind = r.choice([270.0, 270.0, 225.0, 180.0, 315.0, 90.0]); kn = r.choice([10.0, 14.0, 20.0]); turns = r.choice([4, 8, 12, 16, 22, 30]); east = r.random() < 0.6
    if east: me, he, past, into = Position(49.9867 - r.random() * .03, -5.27 - r.random() * .05), Position(49.953, -5.232), Position(49.9467, -5.183), r.choice([(50.0417, -5.0583), (50.01, -5.09), (50.08, -5.06)])
    else: me, he, past, into = Position(49.975 - r.random() * .02, -5.10 + r.random() * .04), Position(49.945, -5.15), Position(49.9467, -5.22), r.choice([(50.01, -5.29), (50.04, -5.32), (49.99, -5.265)])
    try:
        w = T.make_world(7, T.FRIGATE, Scenario(start_time=datetime(1805, 6, 12, 9, 0), wind_from_deg=wind, wind_speed_kn=kn, gustiness=0.0, variability=0.0, position={"lat_deg": 49.90, "lon_deg": -5.20}, region="channel-west", ports=["falmouth", "plymouth"], crewed={"cap": 1, "range_nm": 40.0}))
        w.submit("heave to"); k = "the station off the Lizard within 10 miles"
        for o in (f'ship: a frigate "Medusa" of Britain at {dm(me)}, patrolling off the Lizard within 10 miles, intent: keep {k}', f'ship: a merchant brig "Renard" of France at {dm(he)}, bound for {dm(past)}'): assert w.world_order(o, "t").data["result"] == "done", o
        m, f = w.vessels.find("Medusa"), w.vessels.find("Renard")
        spans = []; off = None; near = 1e9; hid = 0; st = {}; turned = False
        for i in range(135):
            if not turned and i >= turns: w.world_order(f'ship "Renard": bound for {dm(Position(*into))}', "t"); turned = True
            w.run(60)
            if m.crew is None: continue
            cap = m.crew.captain; b = cap._business; s = "standing_off" in b; st[cap.state] = st.get(cap.state, 0) + 1; hid += cap._shut_in(f.id, m.crew.clock.tick) is not None
            if s and off is None: off = i
            if not s and off is not None: spans.append((off, i)); off = None

        if off is not None: spans.append((off, 999))
    except Exception as x: print(g, type(x).__name__, str(x)[:300], file=sys.stderr); continue
    if m.crew is None: print(g, "never manned", file=sys.stderr); continue
    L = list(m.crew.log); keep = [(e.tick, e.text[:210]) for e in L if (e.kind == "order.accepted" and any(z in e.text for z in ("stand off", "chase", "way to her"))) or "shut in" in e.text or e.kind in ("ship.aground", "lookout.land_ahead") or e.kind == "order.rejected" and "chase" in e.text or "struck" in e.text]
    got.append(dict(g=g, wind=wind, kn=kn, turns=turns, east=east, aground=[(e.tick, e.text[:160]) for e in L if e.kind == "ship.aground"][:1], spans=spans, hid=hid, states=st, end=cap.state, dist=round(max(bearing_and_distance(m.position, f.position))), struck=[e.tick for e in L if "struck" in e.kind][:1], lost=[e.tick for e in L if "lost sight" in e.text or "has lost" in e.text][:2], keep=keep[:60]))
    json.dump(got, open(out, "w"))
print(seed, len(got))
