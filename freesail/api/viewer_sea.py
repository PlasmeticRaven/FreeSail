"""The seaway served for the WebGL view to draw (package 135, step 8).

The WebGL pilot carried the drawn sea on its own route (`SeaCarry`, `freesail/ui/pilot_ships.py`
at 409042f, the owner's V-g36: no jump between askings). It served each train's sums along her
way over the ground (`p`, `q`) and her way over the ground (`run_ms`), and the world's seed for
the waves' draws: summed, her way over the ground is her true run, and it gives the stream's set
that her reckoning lacks (the plan's section 2, "The sea"). The carry moves here, and what is
served of it holds nothing the page could not sum for itself:

- **The waves are carried by her way through the water,** as the waves ride the water: the
  drawn sea passes her at her way through it, which the snapshot serves already. In a stream
  and in none the same sea is served.
- **Each wave by its phase at her middle, modulo a turn** (`waves[].ph`), with its constants:
  its train, its frequency over the train's peak (`c`), its bearing off the train's (`d`), and
  its height for a train a metre high (`a1`). The draws behind them are the server's; the seed
  is not served.
- **Each train as eased** toward the served over SEA_EASE_S of the game's time (judgement: the
  engine moves the wind sea once a game minute, by a little), with its targets: its height,
  period and bearing (`m`, `period_s`, `from`; `m_to`, `period_to`, `from_to`). A swell within
  CROSS_SEA_RAD of the wind sea is the same water, as the engine counts it: the greater drawn
  alone.
- **Her motion's served values as eased,** with their targets: her heavier roll, her heave and
  her roll period, to which the page scales her motion; her waterline length; and the order her
  battery has to fire on the roll (`roll_doctrine`), for the rounds drawn on the named roll.
- **`way`:** her way through the water, metres a second north and east, by which the train is
  carried from this tick to the next, the page carrying it the same way between snapshots
  (`ShipGL.trainsAt`), so that each snapshot meets the page where it has come to.

Kept beside the World, never in it, for each hull a snapshot is made from; nothing of the world
is changed, and nothing is counted from where or when the game began. A World loaded from a save
begins its drawn sea anew.

**Aboard any ship but the game's first** (carried fault 260). The World keeps a sea and a motion
for its first hull alone, and every other's are None. For her the first hull's sea is served, with
a motion of her own particulars as built (`_lent`), both kept here and set on no ship: the
integrator, the strain, the hands, the guns, the water in her and the sights read a hull's own, and
would feel them. Where the first hull is lost and her sea stands still, a copy of it is carried on
under the followed ship's mean wind, from the minute it stopped. When the view goes from one ship
to another, the waves about the new are those about the last, as they are where she lies
(`SeaCarry.laid_from`): it is one water, and does not jump.
"""

from __future__ import annotations

import copy
import hashlib
import math
import weakref
from datetime import timedelta
from typing import Any

SEA_EASE_S = 20.0
CROSS_SEA_RAD = math.radians(5 * 11.25)
SEA_TRAINS = ("sea", "swell")
SEA_PERIOD_S = 8.0  # a train's period before any is served (judgement; its height is nil then)
SEA_MOTION = ("roll_deg", "heave_m", "roll_period_s")
G_MS2 = 9.81
# each train's waves, the pilot's: SEA_N from SEA_BAND[0] to SEA_BAND[1] of its peak frequency
# by Pierson and Moskowitz's spectrum, their bearings spread SEA_SPREAD either side of the
# train's; the swell's SWELL_N narrow about its own period and bearing
TRAIN_WAVES = {
    "sea": (10, (0.75, 2.5), math.radians(35.0), 101),
    "swell": (4, (0.88, 1.15), math.radians(8.0), 202),
}
_GL_X, _GL_W = (0.9061798459386640, 0.5384693101056831), (0.2369268850561891, 0.4786286704993665)
SEA_NODES = (-_GL_X[0], -_GL_X[1], 0.0, _GL_X[1], _GL_X[0])
SEA_WEIGHTS = (_GL_W[0], _GL_W[1], 0.5688888888888889, _GL_W[1], _GL_W[0])

_CARRIES: weakref.WeakKeyDictionary[Any, weakref.WeakKeyDictionary[Any, SeaCarry]] = (
    weakref.WeakKeyDictionary()
)
_LENT: weakref.WeakKeyDictionary[Any, Lent] = weakref.WeakKeyDictionary()


def _turn(a: float, b: float) -> float:
    """The turn from `b` to `a`, within half a turn."""
    return math.atan2(math.sin(a - b), math.cos(a - b))


def _draw(seed: int, tag: int, j: int, k: int) -> float:
    """A number in [0, 1) for a wave's draw, from the world's seed: the same World draws the
    same sea."""
    digest = hashlib.blake2b(f"{seed}:{tag}:{j}:{k}".encode(), digest_size=8).digest()
    return int.from_bytes(digest, "little") / 2.0**64


def waves_of(seed: int) -> list[dict[str, Any]]:
    """Each train's waves as constants: their train, `c`, `d`, `a1` and the phase they start
    from (`ph0`), the server's alone."""
    out = []
    for name, (n, band, spread, tag) in TRAIN_WAVES.items():
        step = math.log(band[1] / band[0]) / n
        spec = []
        for i in range(n):
            c = band[0] * math.exp(step * (i + 0.5))
            # the spectrum's shape at w = c wp, whatever wp: w^-5 exp(-1.25 (wp/w)^4) w dlog w
            spec.append((c, c**-4 * math.exp(-1.25 * c**-4) * step))
        total = sum(e for _, e in spec)
        for j, (c, e) in enumerate(spec):
            out.append(
                {
                    "train": name,
                    "c": c,
                    "d": spread * (2 * _draw(seed, tag, j, 1) - 1),
                    "a1": math.sqrt(2 * e / total) / 4,
                    "ph0": 2 * math.pi * _draw(seed, tag, j, 2),
                }
            )
    return out


def _targets(served: dict[str, float]) -> dict[str, dict[str, float]]:
    m = {name: max(float(served[f"{name}_m"] or 0.0), 0.0) for name in SEA_TRAINS}
    if abs(_turn(served["swell_from"], served["sea_from"])) <= CROSS_SEA_RAD:
        m["sea" if m["swell"] > m["sea"] else "swell"] = 0.0
    return {
        name: {
            "m": m[name],
            "period_s": float(served[f"{name}_period_s"] or 0.0),
            "from": float(served[f"{name}_from"] or 0.0),
        }
        for name in SEA_TRAINS
    }


def carried(tr: dict[str, float], tau: float, way: tuple[float, float]) -> dict[str, float]:
    """A train carried on `tau` seconds of the game's time by her way through the water `way`
    (m/s north and east), as the page carries it (`ShipGL.trainsAt`, the same rule): its height,
    period and bearing eased toward their targets by e = exp(-tau / ease_s); its peak frequency
    summed over the time (`omega`), in closed form; and its square summed along her way, along
    the train's bearing (`p`) and across it (`q`), over the five points of Gauss and Legendre."""
    big_e, vn, ve = tr["ease_s"], way[0], way[1]
    e = math.exp(-tau / big_e)
    t_to, d_per = tr["period_to"], tr["period_s"] - tr["period_to"]
    turn = _turn(tr["from_to"], tr["from"])
    out = dict(tr)
    out["omega"] = tr["omega"] + (2 * math.pi / t_to) * (
        tau + big_e * math.log((t_to + d_per * e) / (t_to + d_per))
    )
    p, q = tr["p"], tr["q"]
    for x, w in zip(SEA_NODES, SEA_WEIGHTS, strict=True):
        s = tau * (1 + x) / 2
        es = math.exp(-s / big_e)
        wp = 2 * math.pi / (t_to + d_per * es)
        f = tr["from"] + turn * (1 - es)
        k = w * tau / 2 * wp * wp
        p += k * (math.cos(f) * vn + math.sin(f) * ve)
        q += k * (math.cos(f) * ve - math.sin(f) * vn)
    out["p"], out["q"] = p, q
    out["m"] = tr["m_to"] + (tr["m"] - tr["m_to"]) * e
    out["period_s"] = t_to + d_per * e
    out["from"] = (tr["from"] + turn * (1 - e)) % (2 * math.pi)
    return out


class SeaCarry:
    """One hull's drawn sea: each train eased toward the served and summed over the game's time
    and her way through the water, her motion's served values eased, and the waves' constants.
    Each snapshot's tick carries them on from the last by the last's targets and way, then takes
    the new served values as its targets; a tick asked again is served the same."""

    def __init__(self, seed: int) -> None:
        self.waves = waves_of(seed)
        self.tick: int | None = None
        self.way = (0.0, 0.0)
        self.trains: dict[str, dict[str, float]] = {}
        self.motion: dict[str, float] = {}
        self.served: dict[str, Any] | None = None

    def at(self, tick: int, served: dict[str, float], way: tuple[float, float]) -> dict[str, Any]:
        if self.served is not None and tick == self.tick:
            return self.served
        targets = _targets(served)
        if self.tick is None or tick < self.tick:
            self.trains = {
                name: {
                    "m": t["m"],
                    "period_s": t["period_s"] or SEA_PERIOD_S,
                    "from": t["from"],
                    "ease_s": SEA_EASE_S,
                    "omega": 0.0,
                    "p": 0.0,
                    "q": 0.0,
                }
                for name, t in targets.items()
            }
            self.motion = {name: float(served[name]) for name in SEA_MOTION}
        else:
            dt = float(tick - self.tick)
            if (
                not self.motion
            ):  # laid from another ship's: the water is hers, the motion this one's
                self.motion = {name: float(served[name]) for name in SEA_MOTION}
                self.motion |= {f"{name}_to": float(served[name]) for name in SEA_MOTION}
            for name, tr in self.trains.items():
                self.trains[name] = carried(tr, dt, self.way)
            e = math.exp(-dt / SEA_EASE_S)
            for name in SEA_MOTION:
                to = self.motion[f"{name}_to"]
                self.motion[name] = to + (self.motion[name] - to) * e
        for name, tr in self.trains.items():
            t = targets[name]
            tr["m_to"] = t["m"]
            tr["period_to"] = t["period_s"] or tr["period_s"]
            tr["from_to"] = t["from"]
        for name in SEA_MOTION:
            self.motion[f"{name}_to"] = float(served[name])
        self.motion["ease_s"] = SEA_EASE_S
        self.tick, self.way = tick, way
        waves = []
        for wv in self.waves:
            tr = self.trains[wv["train"]]
            c, d = wv["c"], wv["d"]
            ph = wv["ph0"] - c * c / G_MS2 * (math.cos(d) * tr["p"] + math.sin(d) * tr["q"])
            ph -= c * tr["omega"]
            waves.append(
                {
                    "train": wv["train"],
                    "c": round(c, 6),
                    "d": round(d, 6),
                    "a1": round(wv["a1"], 6),
                    "ph": round(ph % (2 * math.pi), 6),
                }
            )
        trains = {
            name: {
                k: round(tr[k], 6)
                for k in ("m", "m_to", "period_s", "period_to", "from", "from_to", "ease_s")
            }
            for name, tr in self.trains.items()
        }
        self.served = {
            "tick": tick,
            "trains": trains,
            "waves": waves,
            "motion": {k: round(v, 6) for k, v in self.motion.items()},
            "way": [round(way[0], 6), round(way[1], 6)],
        }
        return self.served

    def laid_from(self, last: SeaCarry, tick: int, apart: tuple[float, float]) -> None:
        """Her sea begun, or begun again, as the water about the ship `last` was carried for,
        `apart` metres north and east of that ship: its trains carried on to `tick`, and each
        wave's phase as it is there."""
        if last.tick is None or last.tick > tick or last is self:
            return
        north, east = apart
        self.trains, self.motion, self.served = {}, {}, None
        for name, tr in last.trains.items():
            tr = self.trains[name] = carried(tr, float(tick - last.tick), last.way)
            square = (2 * math.pi / tr["period_s"]) ** 2
            tr["p"] += square * (math.cos(tr["from"]) * north + math.sin(tr["from"]) * east)
            tr["q"] += square * (math.cos(tr["from"]) * east - math.sin(tr["from"]) * north)
        self.tick = tick


class Lent:
    """What is kept beside a World for the ships whose own hulls keep no sea: each one's motion
    and the tick it was last carried to, the first hull's sea carried on where it has stopped, and
    the ship last followed."""

    def __init__(self) -> None:
        self.motions: weakref.WeakKeyDictionary[Any, tuple[Any, int]] = weakref.WeakKeyDictionary()
        self.sea: Any = None
        self.followed: weakref.ref[Any] | None = None


def _sea_of_the_first(world: Any, hull: Any, lent: Lent) -> Any:
    """The first hull's sea as it is now: hers while it is ticked, and from when it stops (she is
    lost) a copy carried on, minute by minute, under the ten-minute mean wind of `hull`."""
    from freesail.world.sea import SEA_TICK_S

    sea = getattr(world.__dict__.get("_own"), "sea", None)
    now, minute = world.clock.ship_time, timedelta(seconds=SEA_TICK_S)
    if sea is None or now - sea.now <= 2 * minute:
        lent.sea = None
        return sea
    if lent.sea is None or lent.sea.now < sea.now or lent.sea.now > now:
        lent.sea = copy.deepcopy(sea)
    record, wind = hull.wind_record, hull.wind
    mean, mean_from = record.mean_speed(), record.mean_from()
    if mean is None or mean_from is None:
        mean, mean_from = wind.base_speed, wind.base_direction
    while now - lent.sea.now >= minute:
        lent.sea.tick(lent.sea.now + minute, mean, mean_from)
    return lent.sea


def _lent(world: Any, hull: Any, ship: Any) -> tuple[Any, Any]:
    """The first hull's sea and a motion in it for `ship`, whose hull `hull` keeps neither, by her
    particulars as built; (None, None) where the first hull keeps no sea. Her motion is the sea's
    whole when she is first asked for, and carried on by the game's time from then."""
    from freesail.api.viewer_ships import _as_built
    from freesail.physics.motion import Motion

    lent = _LENT.setdefault(world, Lent())
    sea = _sea_of_the_first(world, hull, lent)
    if sea is None:
        return None, None
    tick = int(world.clock.tick)
    motion, last = lent.motions.get(ship, (None, tick))
    if motion is None or last > tick:
        motion, last = Motion(_as_built(ship)), -math.inf
    if last < tick:
        motion.tick(tick - last, sea, float(ship.heading))
    lent.motions[ship] = (motion, tick)
    return sea, motion


def _apart(world: Any, a: Any, b: Any) -> tuple[float, float] | None:
    """How far the ship `b` lies north and east of the ship `a`, metres; None where a place of
    either is not had."""
    from freesail.world.geo import bearing_and_distance

    at = [next((h.position for h in world.hulls.values() if h.ship is s), None) for s in (a, b)]
    if at[0] is None or at[1] is None:
        return None
    bearing, dist = bearing_and_distance(*at)
    return dist * math.cos(math.radians(bearing)), dist * math.sin(math.radians(bearing))


def _follow(world: Any, ship: Any, carries: Any, carry: SeaCarry) -> None:
    """Where the drivers follow `ship` and were following another when last asked, her sea laid
    from that one's."""
    hulls = getattr(world, "hulls", None) or {}
    if getattr(hulls.get(getattr(world, "followed", None)), "ship", None) is not ship:
        return
    lent = _LENT.setdefault(world, Lent())
    last = lent.followed() if lent.followed is not None else None
    if last is not None and last is not ship and last in carries:
        apart = _apart(world, last, ship)
        if apart is not None:
            carry.laid_from(carries[last], int(world.clock.tick), apart)
    lent.followed = weakref.ref(ship)


def water_way(ship: Any) -> tuple[float, float]:
    """Her way through the water, metres a second north and east: her headway and leeway, with
    nothing of the stream."""
    dyn = getattr(ship, "dyn", None)
    if dyn is None:
        return (0.0, 0.0)
    h = float(dyn.heading)
    return (
        round(float(dyn.u) * math.cos(h) - float(dyn.v) * math.sin(h), 6),
        round(float(dyn.u) * math.sin(h) + float(dyn.v) * math.cos(h), 6),
    )


def seaway(world: Any, ship: Any | None = None) -> dict[str, Any] | None:
    """The seaway about `ship` (the current hull's by default) as served (above), or None where
    the World's first hull keeps no sea."""
    from freesail.world.hulls import world_of

    sea, motion = getattr(world, "sea", None), getattr(world, "motion", None)
    ship = ship if ship is not None else getattr(world, "ship", None)
    game = world_of(world)
    if sea is None and ship is not None and getattr(ship, "dyn", None) is not None:
        sea, motion = _lent(game, world, ship)
    if sea is None or motion is None or ship is None:
        return None
    seed = int(getattr(game.__dict__.get("_own"), "seed", getattr(world, "seed", 0)) or 0)
    r, m = sea.reading(), motion.reading()
    served = {
        "sea_m": r.sea_m,
        "sea_from": r.sea_from_rad,
        "sea_period_s": sea.sea_period_s,
        "swell_m": r.swell_m,
        "swell_from": r.swell_from_rad,
        "swell_period_s": r.swell_period_s,
        "roll_deg": m.roll_deg,
        "heave_m": m.heave_m,
        "roll_period_s": m.roll_period_s,
    }
    try:
        carries = _CARRIES.setdefault(world, weakref.WeakKeyDictionary())
        carry = carries.get(ship)
        if carry is None:
            carry = carries[ship] = SeaCarry(seed)
        if world is game:
            _follow(world, ship, carries, carry)
    except TypeError:  # a hull that cannot be weakly kept: carried for this snapshot alone
        carry = SeaCarry(seed)
    out = dict(carry.at(int(world.clock.tick), served, water_way(ship)))
    extra = getattr(ship, "extra", None)
    battery = extra.get("battery") if isinstance(extra, dict) else None
    out["length_m"] = round(float(motion.particulars.length_m), 2)
    out["roll_doctrine"] = getattr(battery, "roll_doctrine", None)
    return out
