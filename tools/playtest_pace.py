"""Local measurements. From the checkout run python -B -m tools.playtest_pace MODE.
Use a fresh process for each mode to avoid carrying warm chart tiles to the next.
These are measurements, without thresholds or calls to external models.
"""

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from freesail.agents.agent import captain, officer
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from tests.test_crews import K, hove_to_world, put
from tests.test_knowledge import call, reply, seated
from tools.pace import seventy_fours_crewed


def build(n, policy="always", cap=12, role=captain):
    w = hove_to_world()
    w.crewed_settings = {"cap": cap, "stationed": policy}
    ships = []
    for i in range(n):
        name = f"Brig{i}"
        v = put(
            w,
            "merchant brig",
            "britain",
            f"49 {40 + i} N 5 30 W",
            "bound for Falmouth",
            "bound for Falmouth",
            name=name,
        )
        _, hull = K.station_world(w, name)
        seated(hull, [reply("", call("stand_by", until="a glass"))], make=role)
        ships.append(v)
    return w, ships


def pace(w, ships, policy, cap):
    w.crewed_settings = {"cap": cap, "stationed": policy}
    w.run(120)
    batches = []
    for _ in range(3):
        start = time.perf_counter()
        w.run(120)
        batches.append(round(120 / (time.perf_counter() - start), 1))
    print(
        len(ships),
        policy,
        cap,
        "full",
        len(K.crewed(w)),
        "held",
        sum(K.model_held(v) for v in ships),
        "ticks/s",
        batches,
        flush=True,
    )


def stations():
    for n in (0, 3, 7, 12):
        w, ships = build(n)
        if n == 7:
            pace(w, ships, "by the cap", 3)
            pace(w, ships, "always", 3)
        pace(w, ships, "always", 12)
    w, ships = build(1, role=officer)
    print("officer alone before", ships[0].crew.shape, flush=True)
    w.run(61)
    print("after", ships[0].crew.shape, "captain held", K.model_held(ships[0]), flush=True)


def convoy():
    def time_case(w, label):
        samples = []
        for _ in range(3):
            t = time.perf_counter()
            w.run(120)
            samples.append(round(120 / (time.perf_counter() - t), 1))
        print(label, "full", len(K.crewed(w)), "ticks/s", samples, flush=True)

    for cap in [0, 3, 12]:
        s = load_scenario("data/scenarios/convoy-six.yaml")
        w = make_scenario_world(s)
        begin(w, s)
        w.crewed_settings = {"cap": cap}
        w.run(600)
        time_case(w, "convoy cap " + str(cap))
    w = seventy_fours_crewed()
    time_case(w, "three 74s")


def coast(reuse):
    c = load_chart("channel-west")
    places = [(48.7356, -4.0160), (50.1631, -5.0345), (48.39, -4.49), (50.34, -4.14)]
    grids = [V.CoastGrid() for _ in places]

    def read(i, run, reach=24000):
        lat, lon = places[i]
        t = time.perf_counter()
        a = V.coast_from(
            c,
            lat + run / V.M_PER_DEG,
            lon,
            0.0,
            reach,
            run,
            anchor=(lat, lon),
            grid=grids[i] if reuse else None,
        )
        size = len(json.dumps(a, separators=(",", ":")))
        return round(1000 * (time.perf_counter() - t), 1), size

    for i in range(4):
        print(
            "location",
            i,
            "first ms,bytes",
            read(i, 0),
            "warm ms",
            [read(i, j)[0] for j in [5, 65, 120]],
            flush=True,
        )
    for k in [1, 2, 4]:
        with ThreadPoolExecutor(max_workers=k) as pool:
            times = []
            for run in [130, 135, 140]:
                t = time.perf_counter()
                list(pool.map(lambda i, run=run: read(i, run), range(k)))
                times.append(round(1000 * (time.perf_counter() - t), 1))
            print("simultaneous", k, "batch ms", times, flush=True)
    print("Bas 4km ms,bytes", [read(0, j, 4000) for j in [5, 65, 120]], flush=True)


def combined():
    """Seven remote hulls with concurrent synthetic coast requests, excluding image painting."""
    chart = load_chart("channel-west")
    places = [(48.7356, -4.0160), (50.1631, -5.0345), (48.39, -4.49), (50.34, -4.14)]
    grids = [V.CoastGrid() for _ in places]

    def coast(i, offset):
        lat, lon = places[i]
        data = V.coast_from(
            chart,
            lat + offset / V.M_PER_DEG,
            lon,
            0.0,
            24000,
            offset,
            anchor=(lat, lon),
            grid=grids[i],
        )
        return len(json.dumps(data, separators=(",", ":")))

    for i in range(4):
        coast(i, 0)
    with ThreadPoolExecutor(4) as pool:
        for views in (0, 1, 4):
            w, ships = build(7)
            w.run(120)
            times = []
            for j in range(3):
                start = time.perf_counter()
                for k in range(4):
                    pending = [pool.submit(coast, i, 40 * (j * 4 + k)) for i in range(views)]
                    w.run(30)
                    for f in pending:
                        assert f.result() > 0
                times.append(round(120 / (time.perf_counter() - start), 1))
            print(
                "views",
                views,
                "full",
                sum(v.crew.shape == "full" for v in ships),
                "ticks/s",
                times,
                flush=True,
            )


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "stations":
        stations()
    elif mode == "convoy":
        convoy()
    elif mode == "combined":
        combined()
    elif mode in ("rebuild", "reuse"):
        coast(mode == "reuse")
    else:
        raise SystemExit("Use stations, convoy, rebuild, reuse or combined")
