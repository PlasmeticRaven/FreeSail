import sys, json
from multiprocessing import Pool
from tests.test_ports import CARRICK_ROAD, world_at
from freesail.world.captains import Planner
from freesail.world import regimes as R
from freesail.world.geo import destination, bearing_and_distance
SHIPS = {"brig": "data/ships/merchant-brig.yaml", "schooner": "data/ships/topsail-schooner.yaml", "frigate": "data/ships/frigate-36.yaml"}
W = {}
def init():
    W["w"] = world_at(CARRICK_ROAD, chart="atlantic-east"); W["fig"] = {k: R.figures_of_file(f) for k, f in SHIPS.items()}
def one(pid):
    w = W["w"]; port = w.dealings.ports[pid]; pl = Planner(w); leg = pl._anchorage_leg(port); m = leg.position; out = {"port": pid}
    d = w.chart.depth_at(m); out["depth"] = None if d is None else round(float(d), 2)
    for s, fig in W["fig"].items():
        r = {}
        try:
            r["mark"] = round(float(R.on_her_circle(w.chart, w.tide, m, fig)[0]), 2)
            b = R.berth_for(w.chart, w.tide, m, fig)
            r["berth_nm"] = None if b is None else round(bearing_and_distance(m, b)[1] / 1852, 3)
            if b is not None: r["berth_uk"] = round(float(R.on_her_circle(w.chart, w.tide, b, fig)[0]), 2)
            pts = [m] + [destination(m, float(br), dd * 1852) for br in range(0, 360, 30) for dd in (0.1, 0.2, 0.3, 0.4, 0.49)]
            lo = R.tide_span(w.tide, m)[0]
            water = deep = float0 = arr = 0
            for p in pts:
                dp = w.chart.depth_at(p)
                if dp is None or dp + R.tide_span(w.tide, p)[1] < fig.draught_m: continue  # never afloat there
                water += 1
                uk = R.on_her_circle(w.chart, w.tide, p, fig)[0]
                float0 += uk >= 0; deep += uk >= R.BERTH_UNDER_KEEL_M; arr += pl.arrived(port, p, fig)
            r.update(water=water, float0=float0, fathom=deep, arrived=arr)
        except Exception as e: r["err"] = repr(e)[:120]
        out[s] = r
    return out
if __name__ == "__main__":
    w = world_at(CARRICK_ROAD, chart="atlantic-east"); ids = sorted(w.dealings.ports)
    with Pool(4, initializer=init) as p, open(sys.argv[1], "w") as f:
        for r in p.imap_unordered(one, ids): f.write(json.dumps(r) + "\n"); f.flush()
