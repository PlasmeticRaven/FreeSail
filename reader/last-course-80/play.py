# ruff: noqa
"""One game: a ship, a place, a wind, a list of orders with the seconds after each; where she ends
and what her log said. Used by the other scripts here. Run with PYTHONPATH and cwd = the tree."""
import math
import os
import sys
from datetime import datetime

sys.path.insert(0, os.getcwd())
from tests.test_ports import at_anchor_in, events, world_at  # noqa: E402

CARRICK = {"lat_deg": 50.1631, "lon_deg": -5.0345}
SEA = {"lat_deg": 49.6, "lon_deg": -5.4}
DEG = dict(N=0, NNE=22.5, NE=45, E=90, ESE=112.5, SE=135, SSE=157.5, S=180, SSW=202.5, SW=225,
           W=270, NW=315)
DEG |= {"SE by S": 146.25, "W by N": 281.25, "S by E": 168.75, "S by W": 191.25}
KINDS = ("work.belayed", "evolution.done_already", "helm.", "ship.wore", "ship.tack", "ship.came",
         "evolution.failed", "order.rejected", "ship.missed", "ship.aground", "ship.aback",
         "evolution.rejected", "ship.collision", "ship.anch")


def scene(where, ship="frigate-36", wind=0.0, kn=12.0, head=None, work=None, aweigh=0):
    f = f"data/ships/{ship}.yaml"
    if where == "road":
        w = at_anchor_in(CARRICK, ship=f, heading=0.0 if head is None else head, wind=wind,
                         wind_kn=kn, start=datetime(1805, 6, 14, 10, 0))
        w.submit("get under way")
        for _ in range(240):
            if not w.at_anchor:
                break
            w.run(10)
        w.run(aweigh)
    else:
        h = {"larboard": wind + 90.0, "starboard": wind - 90.0}[where] if head is None else head
        w = world_at(SEA, ship=f, heading=h % 360, wind=wind, wind_kn=kn, speed=4.0)
        w.submit("set plain sail")
        w.run(900)
        if work:
            w.submit(work)
            w.run(2)
    return w


def give(w, orders, after=2700):
    """orders: (text, seconds after). -> dict of the end."""
    n, t0 = len(w.log), w.clock.tick
    said = []
    for text, gap in orders:
        e = w.submit(text)
        said.append((w.clock.tick - t0, text, e.kind, e.text))
        w.run(gap)
    for _ in range(int(after // 60)):
        if events(w, "ship.aground"):
            break
        w.run(60)
    d = w.ship.dyn
    log = [(e.tick - t0, e.kind, e.text) for e in list(w.log)[n:]
           if e.kind.startswith(KINDS) or "not wanted" in e.text or "Could not" in e.text
           or "Missed stays" in e.text]
    t = d.target_heading
    return dict(mode=d.helm_mode.value, target=None if t is None else round(math.degrees(t) % 360),
                head=round(math.degrees(d.heading) % 360), kn=round(d.u * 1.944, 1), tack=d.tack,
                held=w.ship.extra.get("course_pending"), aground=bool(events(w, "ship.aground")),
                ground_s=next((e.tick - t0 for e in events(w, "ship.aground")), None),
                said=said, log=log, work=[(i.evo.id, i.waiting) for i in
                                          w.ship.extra["evolutions"].instances])


def show(name, r, full=True):
    print(f"## {name}: {r['mode']} {r['target']} head {r['head']} {r['kn']} kn {r['tack']} held "
          f"{r['held']} aground {r['ground_s']} work {r['work']}", flush=True)
    if full:
        for s in r["said"]:
            print("   >", s[0], s[1], "|", s[2], s[3][:260])
        for e in r["log"]:
            if e[1] != "helm.order":
                print("    ", e[0], e[1], e[2][:260])
