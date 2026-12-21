"""Measure the unmodified driver's delivered rate without external inference."""

import time

from freesail.ui.server import Driver
from tools.playtest_pace import build


def main():
    for n in (0, 7, 12):
        w, ships = build(n)
        w.run(120)
        d = Driver(w, compression=60)
        d.go()
        t0 = time.perf_counter()
        start = w.clock.tick
        d.start()
        try:
            time.sleep(8)
            with d.lock:
                dt = time.perf_counter() - t0
                ticks = w.clock.tick - start
                full = sum(v.crew.shape == "full" for v in ships)
                print(
                    f"others {n} full {full} requested {d.compression} running {d.running} "
                    f"seconds {dt:.3f} ticks {ticks} actual x {ticks / dt:.1f}",
                    flush=True,
                )
        finally:
            d.stop()


if __name__ == "__main__":
    main()
