"""Package 128, step 3: one long day sailed on several systems, and where they part.

A probe, not a test and not part of the game. It sails the pinned long days that the
first weekly whole suite on Windows found red (carried fault 77) and the day the push
check's newer Linux sails otherwise (carried fault 74), each built exactly as its test's
fixture builds it (the tests' own builders are imported and called), and writes for
each day:

- `events.jsonl.gz`: every line of the log (tick, kind, severity, actor, text, data);
- `ticks.bin`: for every tick of the player's world, four unsigned 32-bit numbers: the
  tick, a checksum of her ship's dynamic state, her position and the wind (every float
  to its last bit), a running checksum of every call the game has made so far into the
  mathematics library (the function, its arguments and its answer, to the last bit),
  and the count of those calls;
- `state.txt.gz`: the same state written out in hexadecimal floats, every sixtieth tick
  (every tick with `--state-every 1`);
- `calls.txt.gz`: every call into the mathematics library, whole, with the line of the
  game that made it, for the ticks named by `--calls` (default: the first thirty);
- `summary.json`: the log's digest and length, the system, its C library, the walls.

Two systems agree to a tick while their `ticks.bin` agree to that record; the first
record that differs names the tick, and whether the mathematics library answered
differently there (the third number) before her state did (the second).

`--libm` instead surveys the mathematics library itself: each function the game calls,
at twenty thousand arguments drawn from a seeded stream, every answer written to the
last bit, so that two systems' files can be compared answer by answer.

Nothing under `freesail/` is changed or patched but in this process's memory: the
functions of the `math` module are wrapped so that their calls are seen, and
`World.tick` so that each tick is. Neither wrapper changes an answer.

Run from anywhere: `python docs/dev/census/step3/probe/long_days.py --out DIR DAY ...`
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import platform
import random
import struct
import sys
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / "tests"))
os.chdir(ROOT)

# the functions whose answers a C library may round differently in the last place; the
# exact ones (sqrt, floor, fabs, radians and the rest) are left alone
WATCHED = (
    "sin cos tan asin acos atan atan2 sinh cosh tanh asinh acosh atanh "
    "exp expm1 exp2 log log1p log10 log2 pow hypot fmod cbrt erf erfc gamma lgamma"
).split()


class Trace:
    crc = 0
    count = 0
    depth = 0  # how many World.tick calls deep (a vessel's own world ticks inside hers)
    tick = -1  # the player's world's tick now being made
    calls_for: frozenset[int] = frozenset()
    calls_out = None
    main = None  # the outermost world seen ticking: the player's


T = Trace


def _hex(x) -> str:
    if isinstance(x, complex):
        return f"({x.real.hex()}+{x.imag.hex()}j)"
    return float(x).hex() if isinstance(x, (int, float)) else repr(x)


def _wrap(name: str, f, code: int | None = None):
    code = WATCHED.index(name) if code is None else code

    def watched(*a):
        r = f(*a)
        T.count += 1
        try:
            packed = struct.pack(f"<B{len(a) + 1}d", code, *a, r)
        except (struct.error, TypeError, OverflowError):
            packed = (name + ",".join(_hex(x) for x in a) + _hex(r)).encode()
        T.crc = zlib.crc32(packed, T.crc)
        if T.calls_out is not None and (T.tick < 0 or T.tick in T.calls_for):
            fr = sys._getframe(1)
            where = f"{Path(fr.f_code.co_filename).name}:{fr.f_lineno}:{fr.f_code.co_name}"
            args = ",".join(_hex(x) for x in a)
            res = _hex(r)
            T.calls_out.write(f"{T.tick}\t{T.count}\t{name}\t{args}\t{res}\t{where}\n")
        return r

    return watched


def _state_floats(world) -> list[float]:
    out: list[float] = []
    dyn = getattr(getattr(world, "ship", None), "dyn", None)
    if dyn is not None:
        out.extend(v for _, v in sorted(vars(dyn).items()) if isinstance(v, float))
    pos = getattr(world, "_position", None)
    if pos is not None:
        out.extend((pos.lat_deg, pos.lon_deg))
    wind = getattr(world, "wind", None)
    if wind is not None:
        out.extend(v for _, v in sorted(vars(wind).items()) if isinstance(v, float))
    return out


def _install(ticks_out, state_out, state_every: int) -> None:
    for name in WATCHED:
        f = getattr(math, name, None)
        if f is not None:
            setattr(math, name, _wrap(name, f))
    # the complex mathematics of the tide: `cmath` calls the C library's cos, sin and atan2
    # of itself, and the modulus of a complex number its hypot, none of them through `math`
    import cmath

    from freesail.core.world import World
    from freesail.world import reckoning, tide

    for i, name in enumerate(("rect", "phase")):
        setattr(cmath, name, _wrap(f"cmath.{name}", getattr(cmath, name), 100 + i))
    plain_abs = abs
    seen_abs = _wrap("abs(complex)", plain_abs, 110)

    def own_abs(z):
        # the trial of a mend (`--own-hypot`): the modulus by Python's own `math.hypot`,
        # which is its own code on every system, in place of the C library's
        return math.hypot(z.real, z.imag)

    seen_own = _wrap("abs(complex)", own_abs, 110)

    def watched_abs(x):
        if not isinstance(x, complex):
            return plain_abs(x)
        return seen_own(x) if SAIL.own_hypot else seen_abs(x)

    tide.abs = watched_abs
    reckoning.abs = watched_abs

    plain = World.tick

    def tick(self):
        outer = T.depth == 0
        if outer:
            T.main = self
            T.tick = self.clock.tick + 1
        T.depth += 1
        try:
            plain(self)
        finally:
            T.depth -= 1
        if outer:
            floats = _state_floats(self)
            crc = zlib.crc32(struct.pack(f"<{len(floats)}d", *floats))
            now = self.clock.tick
            ticks_out.write(struct.pack("<4I", now, crc, T.crc, T.count & 0xFFFFFFFF))
            if now % state_every == 0:
                state_out.write(f"{now}\t" + "\t".join(x.hex() for x in floats) + "\n")

    World.tick = tick


def _wardroom_officer():
    """The trade stranger's day with a scripted officer seated, as
    `tests/test_wardroom_doors.py::test_the_rules_based_captain_gives_a_seated_officer_the_
    deck_and_takes_it_back_to_evade` sails it, and on to the twentieth hour without its
    early end."""
    from freesail.agents.fake import officer_of_the_watch
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    from tests import test_wardroom_doors as WD

    sf = load_scenario("data/scenarios/trials/trial-trade-stranger.yaml")
    world = make_scenario_world(sf)
    begin(world, sf)
    WD.seated(world, WD.OFFICER, officer_of_the_watch())
    world.run(WD.C.JUDGE_FIRST_S + 1)
    world.run(14700 - world.clock.tick)
    for _ in range(16 * 12 + 4):
        world.run(300)
    return world


def _days() -> dict:
    from tests import test_captain_trials as CT
    from tests import test_known_truths as KT

    days = {
        name: (lambda n=name: CT.trial(n))
        for name in (
            "trial-station-stranger",
            "trial-station-gale",
            "trial-station-lee-shore",
            "trial-trade-stranger",
            "trial-trade-thick",
        )
    }
    days["merchant-passage"] = lambda: KT.the_scenario_whole(
        KT.GATE_5C_MERCHANT, KT.GATE_5C_MERCHANT_HOURS, KT.GATE_5C_MERCHANT_SAVE_TICK
    )[0]
    days["merchant-intent"] = lambda: KT.the_scenario_whole(
        KT.GATE_6A_INTENT, KT.GATE_6A_INTENT_HOURS, KT.GATE_6A_INTENT_SAVE_TICK
    )[0]
    days["merchant-fake-captain"] = lambda: KT.the_passage_under_the_fake_captain(
        KT.GATE_5C_MERCHANT, KT.GATE_5C_MERCHANT_HOURS, KT.GATE_6A_FAKE_CAPTAIN_ORDERS
    )[0]
    days["schooner-octant"] = lambda: KT.the_passage(
        KT.GATE_5B_PASSAGE_SCHOONER, KT.GATE_5B_SCHOONER_HOURS
    )[0]
    days["wardroom-officer"] = _wardroom_officer
    return days


def _system() -> dict:
    info = {
        "platform": platform.platform(),
        "python": sys.version,
        "libc": list(platform.libc_ver()),
        "machine": platform.machine(),
        "processor": platform.processor(),
    }
    try:
        import numpy

        info["numpy"] = numpy.__version__
    except ImportError:
        pass
    release = Path("/etc/os-release")
    if release.exists():
        info["os_release"] = release.read_text(encoding="utf-8").splitlines()[:4]
    cpu = Path("/proc/cpuinfo")
    if cpu.exists():
        for line in cpu.read_text(encoding="utf-8").splitlines():
            if line.startswith("model name"):
                info["cpu"] = line.split(":", 1)[1].strip()
                break
    return info


def sail(day: str, out: Path, calls: frozenset[int], state_every: int) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    T.crc, T.count, T.depth, T.tick, T.main = 0, 0, 0, -1, None
    T.calls_for = calls
    start = time.time()
    with (
        open(out / "ticks.bin", "wb") as ticks_out,
        gzip.open(out / "state.txt.gz", "wt", encoding="utf-8") as state_out,
        gzip.open(out / "calls.txt.gz", "wt", encoding="utf-8") as calls_out,
    ):
        T.calls_out = calls_out
        SAIL.ticks_out, SAIL.state_out = ticks_out, state_out
        world = _days()[day]()
        T.calls_out = None
    with gzip.open(out / "events.jsonl.gz", "wt", encoding="utf-8") as f:
        for e in world.log:
            row = {
                "tick": e.tick,
                "kind": e.kind,
                "severity": str(getattr(e.severity, "value", e.severity)),
                "actor": e.actor,
                "text": e.text,
                "data": e.data,
            }
            f.write(json.dumps(row, default=repr, sort_keys=True) + "\n")
    cap = getattr(world, "captain", None)
    summary = {
        "day": day,
        "lines": len(world.log),
        "digest": world.log.digest()[:16],
        "tick": world.clock.tick,
        "captain_state": getattr(cap, "state", None),
        "math_calls": T.count,
        "math_crc": T.crc,
        "wall_s": round(time.time() - start, 1),
        "system": _system(),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return summary


class SAIL:
    """Where the tick wrapper writes for the day now sailing (one wrapper serves them all)."""

    ticks_out = None
    state_out = None
    state_every = 60
    own_hypot = False


class _Now:
    """A file-like that writes to whichever file the day now sailing has open."""

    def __init__(self, which: str):
        self.which = which

    def write(self, data):
        return getattr(SAIL, self.which).write(data)


def libm(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(128)
    one = {
        "sin": lambda: rng.uniform(-7.0, 7.0),
        "cos": lambda: rng.uniform(-7.0, 7.0),
        "tan": lambda: rng.uniform(-1.5, 1.5),
        "asin": lambda: rng.uniform(-1.0, 1.0),
        "acos": lambda: rng.uniform(-1.0, 1.0),
        "atan": lambda: rng.uniform(-50.0, 50.0),
        "tanh": lambda: rng.uniform(-5.0, 5.0),
        "sinh": lambda: rng.uniform(-5.0, 5.0),
        "cosh": lambda: rng.uniform(-5.0, 5.0),
        "exp": lambda: rng.uniform(-20.0, 20.0),
        "expm1": lambda: rng.uniform(-2.0, 2.0),
        "log": lambda: math.exp(rng.uniform(-20.0, 20.0)),
        "log1p": lambda: rng.uniform(-0.9, 5.0),
        "log10": lambda: math.exp(rng.uniform(-20.0, 20.0)),
        "log2": lambda: math.exp(rng.uniform(-20.0, 20.0)),
        "cbrt": lambda: rng.uniform(-1000.0, 1000.0),
        "erf": lambda: rng.uniform(-4.0, 4.0),
    }
    two = {
        "atan2": lambda: (rng.uniform(-100.0, 100.0), rng.uniform(-100.0, 100.0)),
        "pow": lambda: (rng.uniform(0.001, 100.0), rng.uniform(-4.0, 4.0)),
        "hypot": lambda: (rng.uniform(-100.0, 100.0), rng.uniform(-100.0, 100.0)),
        "fmod": lambda: (rng.uniform(-1000.0, 1000.0), rng.uniform(0.1, 7.0)),
    }
    n = 20000
    report = {}
    import cmath

    with gzip.open(out / "libm.txt.gz", "wt", encoding="utf-8") as f:
        # the complex mathematics the tide uses, and the tide's own power of a distance
        for name, fn in (
            ("cmath.rect", lambda x, y: cmath.rect(abs(x) / 20.0, y / 10.0)),
            ("cmath.phase", lambda x, y: cmath.phase(complex(x, y) / 50.0)),
            ("abs(complex)", lambda x, y: abs(complex(x, y) / 50.0)),
            ("op_pow_2.0", lambda x, y: (abs(x) * 1852.0 + 1.0) ** 2.0),
        ):
            crc = 0
            for _ in range(n):
                x, y = two["atan2"]()
                r = fn(x, y)
                text = _hex(r)
                crc = zlib.crc32(text.encode(), crc)
                f.write(f"{name}\t{x.hex()},{y.hex()}\t{text}\n")
            report[name] = crc
        for name, draw in one.items():
            fn = getattr(math, name, None)
            crc = 0
            for _ in range(n):
                x = draw()
                r = fn(x) if fn else float("nan")
                crc = zlib.crc32(struct.pack("<2d", x, r), crc)
                f.write(f"{name}\t{x.hex()}\t{r.hex()}\n")
            report[name] = crc
        for name, draw in two.items():
            fn = getattr(math, name)
            crc = 0
            for _ in range(n):
                x, y = draw()
                r = fn(x, y)
                crc = zlib.crc32(struct.pack("<3d", x, y, r), crc)
                f.write(f"{name}\t{x.hex()},{y.hex()}\t{r.hex()}\n")
            report[name] = crc
        # the power operator calls the C library's pow of itself, unseen by a wrapper
        crc = 0
        for _ in range(n):
            x, y = two["pow"]()
            r = x**y
            crc = zlib.crc32(struct.pack("<3d", x, y, r), crc)
            f.write(f"op_pow\t{x.hex()},{y.hex()}\t{r.hex()}\n")
        report["op_pow"] = crc
        # the powers the game is likeliest to take: halves and small wholes
        crc = 0
        for _ in range(n):
            x = rng.uniform(0.001, 100.0)
            for y in (0.5, 1.5, 2.0, 2.5, 3.0, 0.25, 0.75, 1.0 / 3.0, -1.0, -0.5):
                r = x**y
                crc = zlib.crc32(struct.pack("<3d", x, y, r), crc)
                f.write(f"op_pow_common\t{x.hex()},{float(y).hex()}\t{r.hex()}\n")
        report["op_pow_common"] = crc
    (out / "libm.json").write_text(
        json.dumps({"crc": report, "system": _system()}, indent=1), encoding="utf-8"
    )
    print(json.dumps(report))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--libm", action="store_true")
    ap.add_argument(
        "--calls", default="1-30", help="ticks whose calls are written whole: a-b,c,..."
    )
    ap.add_argument("--state-every", type=int, default=60)
    ap.add_argument(
        "--own-hypot",
        action="store_true",
        help="the tide's modulus of a complex number by math.hypot, in this process's memory",
    )
    ap.add_argument("days", nargs="*")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    SAIL.own_hypot = a.own_hypot
    if a.libm:
        libm(out)
    calls: set[int] = set()
    for part in a.calls.split(","):
        if "-" in part:
            lo, hi = part.split("-")
            calls.update(range(int(lo), int(hi) + 1))
        elif part:
            calls.add(int(part))
    if a.days:
        _install(_Now("ticks_out"), _Now("state_out"), a.state_every)
    for day in a.days:
        s = sail(day, out / day, frozenset(calls), a.state_every)
        print(json.dumps({k: v for k, v in s.items() if k != "system"}), flush=True)


if __name__ == "__main__":
    main()
