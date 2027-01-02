"""Grounding (spec M5 §18; package 34): touching is an event with speed, heel, tide and
bottom, and its consequences are the hull's and the log's.

Each tick the World asks whether the keel touches: the chart's cells against her draught,
heel and the tide's height (`chart.Chart.aground`, package 32's test, which the tide now
enters), and the charted dangers by name (`chart.Chart.danger_under`: the Manacles are a
dozen fathoms deep in the tiles and a mile of ledges in the pilot). When she strikes:

- **a stop**: the ground holds her (`ship.extra["aground"]`, which `physics/integrate.py`
  reads: no way through the water but the stream's past her, no swing) until the tide
  floats her off;
- **the masts**: the shock of her way checked carries the topmasts away as a squall does
  (Luce 1884, ch. XXXVI, 'Getting on Shore': "When a vessel strikes, the first step is to
  brace aback ... send down the upper yards and top-gallant masts"): the strain model's
  rule on a blow proportional to the square of her speed (`strain.shock_spars`,
  `SHOCK_SPEED_KN`: judgement, at six knots the topmasts go);
- **a leak**, by the bottom's kind and her speed: on rock her planks are stove and the
  well rises fast, on sand or mud it is a trickle (judgement in the rates, in metres of
  the well an hour, kept to the number since the hotfix of 2026-10-21); the rate is
  written to `ship.extra["leak_m_per_h"]` and the water itself is the keeper's
  (`freesail/world/water.py`, package 73, spec M7 §13): it flows into the one quantity of
  water in the ship with the shot holes' and the seams', the carpenter reports each foot,
  the pumps gain on it or lose, the carpenter caulks it (`stop the leak`) and the
  director's `aboard: the leak stopped` and `the well pumped out` stay his causes;
- **the log**: the urgent line with her speed, heel, the tide rising or falling and the
  ground, then the master's word on when she should float, which is *his* tide (the
  epitome's next high water, `tide.Epitome`), never the world's; and the world's own line
  when she floats ("She is off, and afloat again").

Getting off is the tide's business, or the anchor's: a kedge laid out by the boat
(package 35's) and hove taut. Each tick she is held, the pull of her taut cables toward
their anchors (each no more than its anchor holds: past that it comes home, the physics'
rule, `physics.anchor`) is set against the ground's grip on her, the weight the bottom
bears for the water she lacks under her keel (the sea's weight over her waterplane to
that depth) times a friction for the ground, sand or rock. When the pull is the greater
and the water a quarter of her length along it is deep enough for her, she is hove off
there ("She is hove off by the kedge, and afloat again"). Judgement throughout, and
conservative: a kedge holds only some four times its weight, so it heaves her off a
bank she lies lightly on as the tide makes, an hour or less before the flood alone would
float her, and keeps her from being driven further on; hard on at low water it comes
home, and the log says so once. Lightening her is not modelled; the hands wait for the
flood, as Luce's first case has it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from freesail import units
from freesail.core.events import Severity
from freesail.physics import strain

__all__ = [
    "GRIP_FRICTION_ROCK",
    "GRIP_FRICTION_SOFT",
    "HEAVE_OFF_STEP_FRACTION",
    "LEAK_ROCK_M_PER_H",
    "LEAK_SOFT_M_PER_H",
    "LEAK_REFERENCE_KN",
    "SHOCK_SPEED_KN",
    "Ground",
    "Grounded",
]

# The speed at which the blow of striking carries the topmasts away: judgement (a ship
# striking a rock at six knots is brought up all standing; Luce 1884 ch. XXXVI sends the
# upper masts down after a strike for what the shock has done to them).
SHOCK_SPEED_KN = 6.0
# The leak: metres of water in the well an hour at `LEAK_REFERENCE_KN`, growing with the
# square of the speed; on rock, and on sand or mud (judgement: a rock stoves her planks, a
# bank she sits on).
LEAK_ROCK_M_PER_H = 0.6
LEAK_SOFT_M_PER_H = 0.05
LEAK_REFERENCE_KN = 4.0
FOOT_M = 0.3048

# The dangers about her are read from the chart's index once a minute and tested every
# tick (the tiles' test is every tick as it was).
DANGERS_REFRESH_S = 60
# She is said to be off only with this much water under her keel beyond her draught
# (judgement: a foot; without it a ship on the edge of a bank floats and strikes again
# every minute as the tide makes, which the log would say each time).
AFLOAT_MARGIN_M = 0.3

# The kedging off (judgement): the ground's grip on her is the friction of her keel on it
# times the weight it bears, the sea's weight over her waterplane (a coefficient of her
# length by her beam) to the depth of water she lacks; sand, mud or shell grip less than
# rock, which also holds her by her stove planks.
GRIP_FRICTION_SOFT = 0.4
GRIP_FRICTION_ROCK = 0.8
WATERPLANE_COEFFICIENT = 0.75
SEAWATER_KG_M3 = 1025.0
GRAVITY_M_S2 = 9.81
# Hove off, she is moved this share of her length along the pull, where the water must be
# deep enough for her or she stays (a kedge laid toward the shoal heaves her nowhere).
HEAVE_OFF_STEP_FRACTION = 0.25
# The boat that is to tow her off lies on her oars, the line taut, while the ground holds her by
# more than this (judgement: some few times what the boats of any ship pull), so that her people
# are fresh when she lifts.
BOAT_WAITS_KN = 10.0
# The way a boat draws a ship over ground that no longer bears her (judgement: half a knot, as she
# tows a ship of any size from rest), by a launch of ten oars, and a less pull the less, as the
# square root of it; and how much less water she may be drawn over than the best she has had, and
# than she had where she lay (two inches: some four minutes of the flood, and no bottom is level).
DRAWN_MS, DRAWN_BY_KN = 0.25, 0.5
DIP_M, LIP_M, HAIR_M = 0.1, 0.05, 0.001
# How long her boat's people look for her to be clear of the ground once she floats, and by what
# steps of it: the stream has her, and the sail she has set, before the boat has given her way.
CLEAR_FOR_S, CLEAR_STEP_S = 600.0, 15.0


@dataclass
class Grounded:
    """The strike, for the log and the state."""

    tick: int
    speed_kn: float
    heel_deg: float
    tide_m: float
    rising: bool
    bottom: str
    where: str
    depth_m: float
    rock: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "tick": self.tick,
            "speed_kn": round(self.speed_kn, 1),
            "heel_deg": round(self.heel_deg, 1),
            "tide_m": round(self.tide_m, 2),
            "rising": self.rising,
            "bottom": self.bottom,
            "where": self.where,
            "depth_m": round(self.depth_m, 2),
            "rock": self.rock,
        }


class Ground:
    """The World's grounding check and its consequences."""

    # The kedging's memory (2026-10-21), at class level too: a Ground restored from a
    # checkpoint written before it has neither, and reads these until it writes its own.
    _came_home_said = False
    _anchor_dist: dict[str, float] | None = None
    # Whether the ground holds her by more than her boat would pull against (carried fault 630)
    hard_on = False
    drawn = False  # drawn off it by her boat since she took it
    drawn_tick = -1
    # The datum's depth under her where her boat took hold of her, and the best she has had since
    lay_m: float | None = None
    best_m: float | None = None

    def __init__(self, world: Any):
        self.world = world
        self.grounded: Grounded | None = None
        self._dangers: list[Any] = []
        self._dangers_tick = -DANGERS_REFRESH_S
        self._came_home_said = False
        self._anchor_dist: dict[str, float] = {}

    @property
    def aground(self) -> bool:
        return self.grounded is not None

    def tick(self) -> None:
        world = self.world
        pos = world.position
        chart = world.chart
        if pos is None or chart is None:
            return
        ship = world.ship
        if _landed_boat(ship):
            # a boat at the quay or with her stem on the beach is held by a hand, and is no
            # ship aground when the ebb leaves her (carried fault 585: held on the beach at
            # Cagliari she "took the ground on the ebb", strained and making water, and never
            # came off): her people walk her down when she is wanted (`boats.tick_boat`)
            if self.grounded is not None:
                self.grounded = None
                getattr(ship, "extra", {}).pop("aground", None)
            return
        tide_m = world.tide_height_m
        length, draught = _length(ship), _draught(ship)
        if world.clock.tick - self._dangers_tick >= DANGERS_REFRESH_S:
            self._dangers = chart.dangers_about(pos, length)
            self._dangers_tick = world.clock.tick
        touched = chart.aground(pos, ship.heading, length, draught, _heel(ship), tide_m=tide_m)
        rock = False
        if touched is None and self._dangers:
            touched = chart.danger_under(
                pos, ship.heading, length, draught, tide_m, dangers=self._dangers
            )
            rock = touched is not None
        plain = touched  # the touch at her own draught, for the grip
        if touched is None and self.grounded is not None:
            # off only with a foot under her: the test again at the deeper draught
            touched = chart.aground(
                pos, ship.heading, length, draught + AFLOAT_MARGIN_M, _heel(ship), tide_m=tide_m
            )
            if touched is None and self._dangers:
                touched = chart.danger_under(
                    pos,
                    ship.heading,
                    length,
                    draught + AFLOAT_MARGIN_M,
                    tide_m,
                    dangers=self._dangers,
                )
        if touched is not None and self.grounded is None:
            self._strike(touched, rock)
        elif touched is None and self.grounded is not None:
            self._afloat()
        elif touched is not None and self.grounded is not None:
            self._heave_off(plain)

    # -- the strike -----------------------------------------------------------------------

    def _strike(self, touched: Any, rock: bool) -> None:
        world = self.world
        ship = world.ship
        state = world.tide_state
        speed_kn = units.ms_to_knots(_speed(ship))
        heel_deg = abs(math.degrees(_heel(ship)))
        tide_m = world.tide_height_m
        rising = bool(state.rising) if state is not None else False
        bottom = touched.bottom or ""
        rock = rock or "rock" in bottom.lower()
        self.grounded = Grounded(
            world.clock.tick,
            speed_kn,
            heel_deg,
            tide_m,
            rising,
            bottom,
            touched.where,
            touched.depth_m,
            rock,
        )
        extra = getattr(ship, "extra", None)
        if extra is not None:
            extra["aground"] = self.grounded.to_dict()
            if "hove_to" in extra:
                # a ship that has taken the ground is hove to no longer (package 37f)
                from freesail.evolutions.scripts import end_lying_to

                end_lying_to(ship)
            # the way through the water is checked at once; the ground holds her
            dyn = getattr(ship, "dyn", None)
            if dyn is not None:
                dyn.u = dyn.v = dyn.r = 0.0
                dyn.speed = 0.0
        tide_words = "the tide rising" if rising else "the tide falling"
        if state is not None and state.slack:
            tide_words = "at the turn of the tide"
        words = touched.words.rstrip(".")
        if _is_boat(ship) and not rock:
            # A BOAT THAT TOUCHES on sand, mud or shingle is not a ship aground (carried fault
            # 585): nothing is strained, no master reckons her tide, and her people shove her
            # off with the oars when she is given a stroke (`boats.tick_boat`)
            world.record(
                Severity.NOTABLE,
                "ship.aground",
                f"{words}; she touches at {_knots_words(speed_kn)}, {tide_words}. Her people "
                "shove her off when she is given a stroke: 'give way'.",
                data=touched.to_dict() | self.grounded.to_dict() | {"boat": True},
            )
            return
        head = (
            f"{words}; she struck at {_knots_words(speed_kn)}, "
            f"heeling {heel_deg:.0f} degrees, {tide_words}."
        )
        world.record(
            Severity.URGENT,
            "ship.aground",
            head,
            data=touched.to_dict() | self.grounded.to_dict(),
        )
        # the masts: the blow of her way checked (strain.shock_spars)
        ratio = (speed_kn / SHOCK_SPEED_KN) ** 2
        if extra is not None and hasattr(ship, "spars"):
            strain.shock_spars(ship, ratio)
        # the leak by the bottom's kind and the speed
        rate = LEAK_ROCK_M_PER_H if rock else LEAK_SOFT_M_PER_H
        rate *= (speed_kn / LEAK_REFERENCE_KN) ** 2
        was = float(extra.get("leak_m_per_h", 0.0) or 0.0) if extra is not None else 0.0
        if extra is not None and rate >= was:
            # never less than she made before it: a soft touch cures no planks stove on a rock
            # (carried fault 556)
            extra["leak_m_per_h"] = rate
        if rate > 0.02:
            how = "stove on the rock" if rock else "strained on the ground"
            world.record(
                Severity.NOTABLE,
                "ship.leak",
                f"The carpenter reports her {how} and making water.",
                data={"leak_m_per_h": round(rate, 3), "rock": rock},
            )
        # the master's word: when she should float, by his tide (never the world's)
        self._masters_word(rising)

    def _masters_word(self, rising: bool) -> None:
        world = self.world
        nav = getattr(world, "navigation", None)
        if nav is None or getattr(nav, "epitome", None) is None:
            return
        if rising:
            text = "She took the ground on the flood; the master thinks she will float as it makes."
            world.record(Severity.NOTABLE, "ground.master", text, data={"rising": True})
            return
        said = nav.tide_by_almanac()
        text = (
            "She took the ground on the ebb: she will not float before the flood, and the "
            f"master makes it {said['next_words']} by the epitome."
        )
        world.record(Severity.NOTABLE, "ground.master", text, data={"rising": False} | said)

    # -- floating off ---------------------------------------------------------------------

    def _afloat(self, kedged: bool = False) -> None:
        world = self.world
        state = world.tide_state
        self.grounded = None
        self.hard_on, towed, self.drawn = False, self.drawn, False
        self.lay_m = self.best_m = None
        self._came_home_said = False
        self._anchor_dist = {}
        extra = getattr(world.ship, "extra", None)
        if extra is not None:
            extra.pop("aground", None)
        how = " on the flood" if state is not None and state.rising else ""
        if kedged or towed:
            by = "towed off by her boat" if not kedged else "hove off by the kedge"
            by += " and her boat" if kedged and towed else ""
            text = f"She is {by}, and afloat again{how}."
            data = ({"kedged": True} if kedged else {}) | ({"towed": True} if towed else {})
            world.record(Severity.NOTABLE, "ship.afloat", text, data=data)
        else:
            world.record(Severity.NOTABLE, "ship.afloat", f"She is off, and afloat again{how}.")

    # -- the kedging off -------------------------------------------------------------------

    def grip_kn(self, plain: Any) -> float:
        """The ground's grip on her, in kilonewtons: the friction of the ground times the
        weight it bears for the water she lacks under her keel (nothing when she has her
        draught's water and lies within the afloat margin)."""
        ship = self.world.ship
        hull = getattr(ship, "hull", None)
        if plain is None or hull is None:
            return 0.0
        short_m = max(0.0, _draught(ship) - float(plain.depth_m))
        area = WATERPLANE_COEFFICIENT * _length(ship) * float(hull.spec.beam_m)
        borne = min(
            SEAWATER_KG_M3 * GRAVITY_M_S2 * area * short_m,
            float(hull.spec.displacement_kg) * GRAVITY_M_S2,
        )
        rock = self.grounded is not None and self.grounded.rock
        friction = GRIP_FRICTION_ROCK if rock else GRIP_FRICTION_SOFT
        return friction * borne / 1000.0

    def _heave_off(self, plain: Any) -> None:
        """The pull of her taut cables against the ground's grip: past it, and with her
        water a quarter of her length along the pull, she is hove off there."""
        from freesail.ship.parts import ground_tackle

        world = self.world
        ship = world.ship
        dyn = getattr(ship, "dyn", None)
        tackle = ground_tackle(ship)
        if dyn is None or tackle is None:
            return
        if self._anchor_dist is None:
            self._anchor_dist = {}  # restored from a checkpoint written before it
        pull_kn = 0.0
        px = py = 0.0
        came_home = False
        for a in tackle.down():
            if not a.taut or a.ground_x is None or a.ground_y is None:
                continue
            dx, dy = a.ground_x - dyn.x, a.ground_y - dyn.y
            dist = math.hypot(dx, dy)
            if dist < 1e-6:
                continue
            p = min(float(a.cable_load_kn), float(a.holding_kn))
            pull_kn += p
            px += p * dx / dist
            py += p * dy / dist
            # the anchor nearer her than a tick ago while the ground holds her and a heave
            # on it is in hand: it is coming home (the physics' flag is cleared before this
            # is read); not while it lies as it was let go (package 68, CR2-01)
            before = self._anchor_dist.get(a.id)
            heaving = bool(getattr(a, "heaving", False))
            came_home = came_home or (heaving and before is not None and dist < before - 0.01)
            self._anchor_dist[a.id] = dist
        grip = self.grip_kn(plain)
        self.hard_on = grip > BOAT_WAITS_KN
        boat, bearing = self.boat_kn()
        if pull_kn <= 0.0:
            if boat > grip:
                self._drawn_along(boat, bearing)
            return
        # the boat's pull is worth what of it lies along the cables'
        pull_kn += boat * math.cos(bearing - math.atan2(px, py))
        px += boat * math.sin(bearing)
        py += boat * math.cos(bearing)
        if pull_kn <= grip:
            if came_home and not self._came_home_said:
                self._came_home_said = True
                world.record(
                    Severity.NOTABLE,
                    "ground.kedge_home",
                    "The kedge comes home along the ground: she lies too hard on for it to "
                    "heave her off, and must wait for more water.",
                    data={"pull_kn": round(pull_kn, 1), "grip_kn": round(grip, 1)},
                )
            return
        norm = math.hypot(px, py)
        if norm < 1e-9:
            return
        step = HEAVE_OFF_STEP_FRACTION * _length(ship)
        sx, sy = px / norm * step, py / norm * step
        there = world.position.advanced(sx, sy)
        chart = world.chart
        tide_m = world.tide_height_m
        length, draught = _length(ship), _draught(ship)
        if chart.aground(there, ship.heading, length, draught, _heel(ship), tide_m=tide_m):
            return  # hove toward the shoal: she lies as she is
        dangers = chart.dangers_about(there, length)
        if dangers and chart.danger_under(
            there, ship.heading, length, draught, tide_m, dangers=dangers
        ):
            return
        dyn.x += sx
        dyn.y += sy
        self._afloat(kedged=True)

    # -- towed off by her boat (carried fault 630) --------------------------------------------

    def boat_kn(self) -> tuple[float, float]:
        """The pull of the boat that tows her, in kilonewtons, and its bearing: her oars' at no way
        (`boats._tow_tick`), less the wind's force on the ship against it. It is little: a man at
        an oar gives some 53 foot-pounds a second (Rankine, A Manual of the Steam Engine, 1859,
        art. 83, after Coulomb, Navier and Poncelet), and a launch of ten oars half a kilonewton,
        where sand holds a frigate by fifteen for each centimetre of water she lacks. So no boat
        drags a ship off, nor tows her against more than an air or a little stream; she has hold of
        her, and draws her into her water when the ground bears nothing of her (`_drawn_along`). A
        wind, a stream or a sail that helps is not counted: the ground's balance is as it was but
        for the boat."""
        tow = (getattr(self.world.ship, "extra", None) or {}).get("tow") or {}
        boat = float(tow.get("force_n", 0.0) or 0.0) / 1000.0
        bearing = float(tow.get("bearing_rad", 0.0))
        return (self._less_what_sets(boat, bearing) if boat > 0.0 else 0.0), bearing

    def _less_what_sets(self, boat: float, bearing: float, stream: bool = True) -> float:
        """A boat's pull on a bearing, less what the wind on her and her sails, and the stream on
        her bottom, have against it: a knot of stream on her side is fifty launches' pull."""
        from freesail.physics.hull import resistance, sway_damping
        from freesail.physics.sails import compute_sail_forces

        ship = self.world.ship
        heading = float(ship.dyn.heading)
        f = compute_sail_forces(ship, self.world.wind)
        off = units.wrap_pi(bearing - heading)
        against = min(0.0, f.thrust_n * math.cos(off) + f.side_n * math.sin(off))
        east, north = (getattr(ship, "extra", None) or {}).get("water") or (0.0, 0.0)
        if stream:
            # held by the ground, her way through the water is the stream's turned about
            u = -(east * math.sin(heading) + north * math.cos(heading))
            v = -(east * math.cos(heading) - north * math.sin(heading))
            ahead, side = resistance(ship.hull, u), sway_damping(ship.hull, u, v)
            against += min(0.0, ahead * math.cos(off) + side * math.sin(off))
        return max(0.0, boat + against / 1000.0)

    def sets_against(self, boat: float, bearing: float) -> str:
        """What keeps a boat of this pull from drawing her on a bearing: 'the wind', 'the stream',
        or nothing."""
        if self._less_what_sets(boat, bearing, stream=False) <= 0.0:
            return "the wind"
        return "the stream" if self._less_what_sets(boat, bearing) <= 0.0 else ""

    def _carried(self, boat: float, bearing: float) -> list[tuple[float, float]]:
        """How she goes in each `CLEAR_STEP_S` of the `CLEAR_FOR_S` after she floats, in metres east
        and north, by the stream, what sail she has, the wind and her boat, on the heading she
        lies on."""
        from freesail.physics.hull import resistance, surge_mass, sway_damping, sway_mass
        from freesail.physics.sails import compute_sail_forces

        ship, dt = self.world.ship, CLEAR_STEP_S
        hull, heading = ship.hull, float(ship.dyn.heading)
        f = compute_sail_forces(ship, self.world.wind)
        off = units.wrap_pi(bearing - heading)
        ahead = f.thrust_n + 1000.0 * boat * math.cos(off)
        side = f.side_n + 1000.0 * boat * math.sin(off)
        east, north = (getattr(ship, "extra", None) or {}).get("water") or (0.0, 0.0)
        # the way she has: held by the ground, it is the stream's past her
        u, v = float(ship.dyn.u), float(ship.dyn.v)
        went = []
        for _ in range(round(CLEAR_FOR_S / dt)):
            # each force against her way taken at the end of the step, so that it only slows her
            drag = abs(resistance(hull, u)) / max(abs(u), 1e-3)
            grip = abs(sway_damping(hull, u, v)) / max(abs(v), 1e-3)
            u = (u + ahead * dt / surge_mass(hull)) / (1.0 + drag * dt / surge_mass(hull))
            v = (v + side * dt / sway_mass(hull)) / (1.0 + grip * dt / sway_mass(hull))
            x = u * math.sin(heading) + v * math.cos(heading) + east
            y = u * math.cos(heading) - v * math.sin(heading) + north
            went.append((x * dt, y * dt))
        return went

    def _by_the_chart(self, at: Any) -> float | None:
        """The least depth at the datum under her keel's three places, she lying at `at` on her
        heading; None where the chart has nothing."""
        ship = self.world.ship
        half, heading = 0.5 * _length(ship), float(ship.heading)
        hx, hy = math.sin(heading) * half, math.cos(heading) * half
        keel = [self.world.chart.depth_at(at.advanced(k * hx, k * hy)) for k in (1.0, 0.0, -1.0)]
        known = [d for d in keel if d is not None]
        return min(known) if known else None

    def _least_about(self, at: Any) -> float:
        """The least depth at the datum half her length about a place, however her head lies."""
        half, chart = 0.5 * _length(self.world.ship), self.world.chart
        ring = [
            chart.depth_at(at.advanced(half * math.sin(a), half * math.cos(a)))
            for a in (math.radians(45.0 * i) for i in range(8))
        ]
        return min((d for d in ring if d is not None), default=math.inf)

    def _dangers_near(self) -> list[Any]:
        """The charted dangers within what her boat's people look over: a cable, and what the
        stream may take her in `CLEAR_FOR_S`."""
        return self.world.chart.dangers_about(
            self.world.position, _length(self.world.ship) + 1000.0
        )

    def _she_may_lie(
        self, there: Any, draught: float, tide_m: float, near: list[Any] | None = None
    ) -> bool:
        """Whether there is this water for her at a place, and no danger under her there."""
        ship, chart = self.world.ship, self.world.chart
        length, heel = _length(ship), _heel(ship)
        if chart.aground(there, ship.heading, length, draught, heel, tide_m=tide_m):
            return False
        near = chart.dangers_about(there, length) if near is None else near
        return not chart.danger_under(there, ship.heading, length, draught, tide_m, dangers=near)

    def _drawn_along(self, boat: float, bearing: float) -> None:
        """Her boat draws her over ground that bears nothing of her: a tick's way along the pull,
        till she has her foot of water and is afloat; AND NEVER TO WHERE THERE IS LESS WATER THAN
        WHERE SHE LAY as the boat took hold of her, by more than two inches, nor by more than a
        hand's breadth less than she has had since: so she is never the later off for her boat by
        more than some minutes (the play reader, 1 January 2027: four were drawn up a bank as fast
        as the tide made on it, and left there)."""
        world = self.world
        ship = world.ship
        way = DRAWN_MS * min(1.0, math.sqrt(boat / DRAWN_BY_KN))
        dx, dy = way * math.sin(bearing), way * math.cos(bearing)
        here, there = world.position, world.position.advanced(dx, dy)
        under, then = self._by_the_chart(here), self._by_the_chart(there)
        if under is None or then is None:
            return
        if self.lay_m is None:
            self.lay_m = self.best_m = under
        self.best_m = max(float(self.best_m or under), under)
        if then < max(self.lay_m - LIP_M, self.best_m - DIP_M):
            return
        if not self._she_may_lie(there, _draught(ship), world.tide_height_m):
            return
        ship.dyn.x += dx
        ship.dyn.y += dy
        self.drawn, self.drawn_tick = True, int(world.clock.tick)

    def water_to(
        self, bearing: float, boat: float = DRAWN_BY_KN, near: list[Any] | None = None
    ) -> tuple[bool, float] | None:
        """The water for her on this bearing, as her boat's people find it with the lead: whether
        she would go clear, and the mean of what she would have under her, in metres by the datum,
        no more being counted than a fathom over what floats her. She is drawn along the bearing, a
        cable at the most, till she floats; from there, for ten minutes, she goes as the stream, the
        wind and the boat will have her (`_carried`). She stays where the water falls off, and
        is not clear if she would take the ground again. None where there is not enough for her
        close to, as the tide will have made when she lifts, or nowhere on it more than she has
        had."""
        world = self.world
        ship, at = world.ship, world.position
        step = HEAVE_OFF_STEP_FRACTION * _length(ship)
        draught, tide_m = _draught(ship), world.tide_height_m
        under = self._by_the_chart(at)
        if under is None:
            return None
        near = self._dangers_near() if near is None else near
        # the water she will have as it makes: what she lacks where she lies is not asked of it
        rising = world.tide_state is not None and world.tide_state.rising
        floats = draught - tide_m  # the datum's depth that floats her now
        rise = max(0.0, floats - under) if rising else 0.0
        floor = self.lay_m if self.lay_m is not None else under
        enough = floats - rise + AFLOAT_MARGIN_M
        ex, ny = math.sin(bearing), math.cos(bearing)
        found, lies = [], under
        for _ in range(max(1, round(units.CABLE / step))):
            if lies >= enough:
                break
            there = at.advanced(step * ex, step * ny)
            # a cast every quarter of the step: a lip between two deeps would hold her there
            casts = [
                self._by_the_chart(at.advanced(0.25 * i * step * ex, 0.25 * i * step * ny))
                for i in (1, 2, 3, 4)
            ]
            d = casts[-1]
            if None in casts or min(casts) < max(floor - LIP_M, lies - DIP_M):
                break
            # as the tide will have made, and a hair more: on a level bank the last figure of a sum
            # is not what stops her
            if not self._she_may_lie(there, draught, tide_m + rise + HAIR_M, near):
                break
            if d >= enough:
                # afloat where she first has her foot of water, and the stream has her from there
                short, far = 0.0, step
                for _halved in range(6):
                    mid = 0.5 * (short + far)
                    deep = self._by_the_chart(at.advanced(mid * ex, mid * ny))
                    short, far = (short, mid) if deep is None or deep >= enough else (mid, far)
                there = at.advanced(far * ex, far * ny)
            lies, at = d, there
            found.append(min(lies, enough + units.FATHOM))
        clear = lies >= enough
        if clear:
            carried = self._carried(boat, bearing)
            for k, (dx, dy) in enumerate(carried):
                at = at.advanced(dx, dy)
                d = self._by_the_chart(at)
                if d is None:
                    break
                # wherever she is taken (back over the place she lifted from, it may be, which has
                # no more than floats her) and whichever way her head swings, half her foot of
                # water, and a foot and a half by the end, for no such reckoning is exact
                spare = AFLOAT_MARGIN_M * (0.5 + k / len(carried))
                least = floats - rise + spare
                lies_well = self._she_may_lie(at, draught, tide_m + rise, near)
                if self._least_about(at) < least or not lies_well:
                    clear = False
                    break
                found.append(min(d, enough + units.FATHOM))
        had = under if self.best_m is None else max(under, self.best_m)
        if not found or max(found) <= had + DIP_M:
            return None
        return clear, sum(found) / len(found)

    def way_clear(self, boat: float, stern: bool) -> tuple[float | None, bool]:
        """How her boat is to tow her clear of the ground, she being afloat: the bearing to pull on,
        and whether to pull at all or to lie on her oars and let the stream have her. Of those her
        line serves (abaft her beam from the stern, and before it from the stem), the one on which
        she has the most water about her at the worst of the next five minutes, as her people find
        it, and after that the most of it. (None, False) where the chart has nothing."""
        heading, world = float(self.world.ship.dyn.heading), self.world
        most = _draught(world.ship) + 2.0 * units.FATHOM - world.tide_height_m
        ways = [math.radians(11.25 * i) for i in range(32)]
        ways = [a for a in ways if (math.cos(a - heading) < -1e-9) == stern]
        best: tuple[float, float, float | None] = (-math.inf, 0.0, None)
        for a in (None, *ways):
            at, had = world.position, []
            carried = self._carried(0.0 if a is None else boat, a or 0.0)
            for dx, dy in carried[: round(300.0 / CLEAR_STEP_S)]:
                at = at.advanced(dx, dy)
                had.append(min(most, self._least_about(at)))
            worst, mean = min(had), sum(had) / len(had)
            # she is pulled while it serves, and not left to the stream for a hand's breadth
            if (worst, mean) > (best[0] + (DIP_M if best[2] is None else 0.0), best[1]):
                best = (worst, mean, a)
        return best[2], best[2] is not None

    def to_deep_water(self, boat: float = 0.0) -> tuple[float, bool] | None:
        """The bearing of the best water about her, to a point of the compass, as her boat finds it
        with the lead, and whether she goes clear on it; of those her boat's pull (`boat`, in
        kilonewtons) can draw her on against the wind and the stream, if there are any. None for
        none."""
        pull, near = boat if boat > 0.0 else DRAWN_BY_KN, self._dangers_near()
        points = [math.radians(11.25 * i) for i in range(32)]
        found = [
            (w, -i) for i, b in enumerate(points) if (w := self.water_to(b, pull, near)) is not None
        ]
        if boat > 0.0:
            serve = [f for f in found if self._less_what_sets(boat, points[-f[1]]) > 0.0]
            found = serve or found
        if not found:
            return None
        (clear, _mean), at = max(found)
        return points[-at], clear

    def boat_words(self, pull_kn: float, bearing: float) -> str:
        """What the order to tow her off is answered with, by the wind and by the tide."""
        if self._less_what_sets(pull_kn, bearing, stream=False) <= 0.0:
            return (
                "lies on her oars, the line taut. But with this wind on her no boat can stir her, "
                "afloat or aground: 'lay out the kedge' has more force, the boat called alongside "
                "first."
            )
        if self._less_what_sets(pull_kn, bearing) <= 0.0:
            return (
                "lies on her oars, the line taut. But the stream sets on her the other way, and no "
                "boat can draw her against it till it slacks: 'lay out the kedge' has more force, "
                "the boat called alongside first."
            )
        state = self.world.tide_state
        if state is not None and state.rising:
            return "lies on her oars, the line taut, to give way as she lifts: the tide is making."
        return (
            "lies on her oars, the line taut, to give way as she lifts. But the tide is not "
            "making, and no boat will start her by pulling: "
            "'lay out the kedge' has more force, the boat called alongside first, and the next "
            "flood more than either."
        )


def _is_boat(ship: Any) -> bool:
    """Whether she is a ship's boat manned as a hull: her file has oars."""
    return getattr(getattr(ship, "spec", None), "oars", None) is not None


def _landed_boat(ship: Any) -> bool:
    """Whether she is a boat at the quay or on the beach (`boats._landed`, the coxswain's mark)."""
    if not _is_boat(ship):
        return False
    from freesail.physics.oars import oars_of

    oars = oars_of(ship)
    return bool((getattr(oars, "pulling_for", None) or {}).get("landed"))


def sound_well(world: Any) -> tuple[str, dict[str, Any]]:
    """`sound the well`: the carpenter's rod down the pump well (Falconer 1780, PUMP; the
    carpenter to sound it "twice at least in each watch", spec M3's reading of the
    Regulations), the water in feet and inches, and against his last sounding whether she
    gains. The water is the keeper's (`freesail/world/water.py`, package 73: the shot holes,
    the ground, the seams and the sea, less the pumps); the sounding is kept in
    `ship.extra["well_sounded"]` (tick, metres, words) for the reading `the well`, and a
    replay of the order makes it again."""
    ship = world.ship
    hull = getattr(ship, "hull", None)
    metres = float(hull.water_in_well_m) if hull is not None else 0.0
    words = well_words(metres)
    before = ship.extra.get("well_sounded")
    trend = ""
    if before is not None:
        change = metres - float(before[1])
        if change > INCH_M:
            trend = ", and gaining"
        elif change < -INCH_M:
            trend = ", less than at the last sounding"
        else:
            trend = ", the same as at the last sounding"
    ship.extra["well_sounded"] = (world.clock.tick, metres, words)
    said = "she is dry" if words == "the well dry" else words.removesuffix(" in the well")
    text = f"The carpenter sounds the well: {said}{trend}."
    return text, {"well_m": round(metres, 3), "words": words}


INCH_M = 0.0254
_SMALL = (
    "no",
    "an",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
)


def well_words(metres: float) -> str:
    """'the well dry', 'four inches of water in the well', 'a foot and three inches of
    water in the well', 'two feet of water in the well': to the inch."""
    inches = int(round(max(0.0, metres) / INCH_M))
    if inches == 0:
        return "the well dry"
    feet, inches = divmod(inches, 12)
    parts = []
    if feet:
        parts.append("a foot" if feet == 1 else f"{_count(feet)} feet")
    if inches:
        parts.append("an inch" if inches == 1 else f"{_SMALL[inches]} inches")
    return f"{' and '.join(parts)} of water in the well"


def _count(n: int) -> str:
    return _SMALL[n] if 1 < n < len(_SMALL) else str(n)


def _length(ship: Any) -> float:
    hull = getattr(ship, "hull", None)
    return float(hull.spec.length_waterline_m) if hull is not None else 0.0


def _draught(ship: Any) -> float:
    hull = getattr(ship, "hull", None)
    return float(hull.spec.draught_m) if hull is not None else 0.0


def _heel(ship: Any) -> float:
    dyn = getattr(ship, "dyn", None)
    return float(dyn.heel) if dyn is not None else 0.0


def _speed(ship: Any) -> float:
    dyn = getattr(ship, "dyn", None)
    return float(dyn.speed) if dyn is not None else float(getattr(ship, "speed", 0.0))


def _knots_words(kn: float) -> str:
    from freesail.world.reckoning import knots_words

    return knots_words(round(kn * 2.0) / 2.0) if kn >= 0.25 else "no way"
