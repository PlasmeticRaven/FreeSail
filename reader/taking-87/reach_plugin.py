# ruff: noqa
"""pytest -p reach_plugin: wherever the new rule answers otherwise than the station's holder, a line of where (REACH=<file>)."""
import os
from freesail.world import seats
old = seats.holder_of_seat; n = [0, 0]; seen = set()
def holder(world, key, seat):
    h = old(world, key, seat); was = seats._at_its_station(world, key, seat); n[0] += 1
    if h is not was:
        n[1] += 1; x = (os.environ.get("PYTEST_CURRENT_TEST", "?")[:150], key, "no door" if seat.get("admitted") is None else "admitted", was and was.station.name, was and was.visiting, was and was._home and str(was._home[0]), any(getattr(k, "_kept_as", "") for k in seats._stations_there(world, key, seat).values()))
        if x not in seen: seen.add(x); open(os.environ["REACH"], "a").write(repr(x) + "\n")
    return h
seats.holder_of_seat = holder
def pytest_sessionfinish(session): open(os.environ["REACH"], "a").write(f"asked {n[0]}, answered otherwise {n[1]}\n")
