import copy,base64,io,sys,os,math
sys.path[:0]=[".","tests"]
import numpy as np
from PIL import Image
import pytest
from tests.test_brains import put
from tests.test_ship_gl_ships import MIXED
def _probe(p,w,_paint):
    real=p.canvas.draw; keep=[]
    p.canvas.draw=lambda r,s:(keep.append(copy.deepcopy(r)),real(r,s))[1]
    def px(r): return np.asarray(Image.open(io.BytesIO(base64.b64decode(real(copy.deepcopy(r),60)["png"].split(",")[1]))).convert("RGB")).astype(int)
    _paint(p,w,"90"); r=keep[-1]; full=px(r); c=[]
    for s in r["snapshot"]["ships"]:
        q=copy.deepcopy(r); q["snapshot"]["ships"]=[x for x in q["snapshot"]["ships"] if x["key"]!=s["key"]]
        c.append(int((abs(px(q)-full).max(axis=2)>8).sum()))
    print("PIXELS each ship changes",c,flush=True)
def test_a_models_picture_with_twelve_ships_comes_well_within_the_tools_wait():
    """The lead's limit (nudges 444 and 446): with as many ships in its frame as a model's picture
    may have (V-g59), a mixed twelve, the median picture comes in half the time its tool waits for
    one. What it holds is that a picture comes, not the owner's 1.5 seconds, which twelve ships pass
    on a machine that draws without a graphics card.

    It gates nothing and is measured beside nothing: under workers it is skipped, for the page's
    clock runs on while they hold the cores (2.60 s against 2.05 alone, by the view's reader). No
    job of the cloud runs it as the workflows stand: the shards and the fast tier leave it out or
    skip it, and the pace job has no browser. By hand, on a quiet machine:
    `python -m pytest --slow -m pace tests/test_ship_gl_ships.py`."""
    import os
    import statistics
    import time

    from test_picture_gl import CRUISE, _drawn_or_skip, _paint, _world, destination, put

    from freesail import units
    from freesail.agents.pictures import PAINT_WAIT_GL_S
    from freesail.api import viewer_ships
    from freesail.ui.painter import Painter

    if os.environ.get("PYTEST_XDIST_WORKER"):
        pytest.skip("a pace test, measured with no workers beside it")
    assert len(MIXED) == viewer_ships.SHIPS_PICTURED
    w = _world(12)
    w.crewed_settings = {"cap": 0}
    ships = []
    for i, (kind, nation) in enumerate(MIXED):
        off = destination(w.position, 0.0, (4.0 + i) * units.CABLE)
        where = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
        ships.append(put(w, kind, nation, where, CRUISE, name=f"Ship {i}"))
    w.run(61)  # each in the lookout's sight
    w.crewed_settings = {"cap": len(MIXED)}
    # laid across the frame as she is seen from her starboard beam: beyond her to larboard, four to
    # fifteen cables off, spread over her own length as the eye 400 m off has it
    eye_m, heading = 400.0, math.degrees(float(w.ship.heading))
    for i, v in enumerate(ships):
        beyond = (4.0 + i) * units.CABLE
        across = (((i * 5) % 12) - 5.5) / 5.5 * 20.0 * (eye_m + beyond) / eye_m
        bearing = heading - 90.0 + math.degrees(math.atan2(across, beyond))
        v.position = destination(w.position, bearing % 360.0, math.hypot(across, beyond))
    painter = Painter(gl=True, wait_s=60.0)
    try:
        _paint(painter, w, "90")  # started, the coast's blocks read
        times = []
        for _ in range(3):
            t0 = time.perf_counter()
            _pic, rec = _paint(painter, w, "90")
            times.append(time.perf_counter() - t0)
        drawn = _drawn_or_skip(rec)
        print("TIMES",[round(x,2) for x in times],"page",round(drawn["total_ms"]),flush=True); _probe(painter,w,_paint)
        assert drawn["ships"] == len(MIXED)
        # every one of them within her own width in the picture
        low, high = drawn["bounds"]["minX"], drawn["bounds"]["maxX"]
        with w.as_hull(w.own):
            at = [s["at"] for s in viewer_ships.ships(w, len(MIXED))]
        seen = [ahead * eye_m / (eye_m - starboard) for ahead, starboard in at]
        assert len(seen) == len(MIXED) and all(low < x < high for x in seen), (low, high, seen)
        assert statistics.median(times) <= PAINT_WAIT_GL_S / 2, times
    finally:
        painter.close()

test_a_models_picture_with_twelve_ships_comes_well_within_the_tools_wait()
os._exit(0)
