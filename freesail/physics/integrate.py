"""One tick of ship motion: sails push, the water answers, the ship moves.

`step(ship, dt, wind)` is the hook the World calls once per game second. It
runs four substeps of a quarter second each. In every substep the sails are
asked what they are doing (`compute_sail_forces`, package 4), the hull adds
its resistance, keel grip, rudder and turning damping (`hull.py`), the
helmsman moves the wheel, and the ship's speeds are advanced first and then
her position and heading from the new speeds (semi-implicit Euler, which is
what keeps the arithmetic from running away). Heel relaxes toward its balance.

After the four substeps the readings a sailor sees are refreshed (speed
through the water, leeway, weather helm) and the log is told of anything
worth a line: settled on the ordered heading, taken aback, leeway changed.

The water moves too (package 34, spec M5 §16): `ship.extra["water"]` is the tide's
stream as a velocity over the ground (metres a second east and north), which the World
sets once a minute. The hull's forces are what they always were, functions of her motion
*through the water* (`u`, `v`); her position over the ground advances by that motion plus
the water's, and the apparent wind is the true wind less her motion over the ground, since
the air is the ground's and not the water's. With no stream every number is the same to
the bit. At anchor the cable pulls at the hawse (`physics/anchor.py`), and aground
(`ship.extra["aground"]`, the World's grounding, spec M5 §18) the ground holds her: her
speeds are nothing and she does not move until the tide lifts her.
"""

from __future__ import annotations

import math

from freesail import units
from freesail.physics import anchor as ground_tackle
from freesail.physics import hull as hp
from freesail.physics.oars import SWEEPS, oar_thrust, oars_of
from freesail.physics.sails import compute_sail_forces, hold_rig, release_rig, sails_in_hand
from freesail.physics.strain import apply_strain
from freesail.physics.wind import Wind
from freesail.ship.graph import Ship
from freesail.ship.parts import HelmMode

SUBSTEPS = 4  # per tick (spec §3.1)
# A boat towed astern on her painter (package 90, A4; a boat's `towed`): her drag on the ship is
# her own resistance at the ship's speed (`hull.resistance`, the boat's form) times this.
# JUDGEMENT: she rides a short painter's length astern in the ship's wake, water the ship drags
# along with her, so it meets her slower than the sea meets the ship; a wake fraction of about a
# quarter so near the stern (memory, unverified: the wake measured behind ships' hulls) gives
# (1 - 0.25) squared, about 0.6, for a drag that goes as the square of the speed. Never tuned to a
# hull's band: her truths say they are measured with her boat in tow. Past the boat's own hull
# speed the figure has no ground (the lead's nudge 60, item 8): `hull.resistance`'s wave term,
# the fourth power of her speed over her hull speed, stands for the bow wave of a hull that
# cannot climb it, and is carried on there unchecked (the yawl's 7.6 kN at 10.4 kn, about a fifth
# of the ship's own resistance), where a boat so towed sheers about and ships water rather than
# dragging so; `world.boats.TOWED_TOO_FAST` says so in words, and the figure is not changed.
TOW_WAKE_FACTOR = 0.6


def water_velocity(ship: Ship) -> tuple[float, float]:
    """The water's velocity over the ground at the ship, metres a second east and north
    (the tide's stream, `world/tide.py`); nothing when the World keeps no tide."""
    water = ship.extra.get("water")
    if not water:
        return 0.0, 0.0
    return float(water[0]), float(water[1])


def step(ship: Ship, dt: float, wind: Wind) -> None:
    """Advance the ship's motion by one tick of `dt` seconds (normally 1.0)."""
    st = hp.hull_state(ship)
    _notice_helm_orders(ship, st)
    h = dt / SUBSTEPS
    # the seaway (spec M5 §4, `physics.motion`): the hull's added resistance in a head
    # sea, a factor read once a tick; 1.0 without a sea
    motion = ship.extra.get("motion")
    st.sea_drag = motion.resistance_factor if motion is not None else 1.0
    # the tide's stream (package 34), read once a tick; the ground tackle, if any is down
    st.water = water_velocity(ship)
    st.at_anchor = bool(ship.extra.get("ground_tackle")) and any(
        a.down for a in ship.extra["ground_tackle"].anchors
    )
    # the ground holds her; so does the water that has sunk her and the grapnels that hold
    # her to another ship (package 73, spec M7 §13 and §11a: the ground's own hook widened)
    st.aground = bool(
        ship.extra.get("aground") or ship.extra.get("foundered") or ship.extra.get("grappled_to")
    )
    # the rig is read once for the four substeps (package 29's profile; `sails._Rig` says
    # why nothing it holds can change between them)
    hold_rig(ship)
    try:
        for _ in range(SUBSTEPS):
            forces = compute_sail_forces(ship, wind, h)
            st.awa, st.aws = hp.apparent_wind(ship, wind, st.water)
            _substep(
                ship,
                st,
                h,
                forces.thrust_n,
                forces.side_n,
                forces.heel_moment_nm,
                forces.yaw_moment_nm,
            )
            st.last_thrust_n = forces.thrust_n
    finally:
        release_rig(ship)
    apply_strain(ship, dt)  # package 9: wear and carrying away, once per tick (spec §7.5)
    oars = oars_of(ship)
    if oars is not None:
        oars.tick(dt)  # the men at the oars tire, or rest (package 82, item 4)
    sweeps = ship.extra.get(SWEEPS) if isinstance(ship.extra, dict) else None
    if sweeps is not None:
        sweeps.tick(dt)  # and at a ship's own sweeps (package 90, A7)
    if st.at_anchor:
        ground_tackle.judge_cables(ship, dt)  # the cable against its rating (package 34)
    _update_readings(ship)
    _log_notes(ship, st, dt)


def _substep(
    ship: Ship,
    st: hp.HullState,
    h: float,
    thrust_n: float,
    side_n: float,
    heel_moment_nm: float,
    yaw_moment_nm: float,
) -> None:
    """One quarter-second of motion under the given sail forces."""
    d = ship.dyn
    hull = ship.hull

    # -- the helmsman moves the wheel -----------------------------------------
    d.rudder = hp.steer(ship, h)
    rudder_side, rudder_yaw = hp.rudder_forces(hull, d.u, d.rudder)

    # -- speeds: driving forces explicitly, the water's damping implicitly -------
    # Each damping is written as a rate D so that force = -D * speed and the
    # update is speed / (1 + D h / m): this cannot overshoot or reverse the
    # motion however hard the water pushes, which a plain explicit step would.
    m_u, m_v, i_z = hp.surge_mass(hull), hp.sway_mass(hull), hp.yaw_inertia(hull)

    drag_u = _rate(hp.resistance(hull, d.u, d.heel) * st.sea_drag, d.u)
    drag_v = _rate(hp.sway_damping(hull, d.u, d.v), d.v)
    drag_r = _rate(hp.yaw_damping(hull, d.u, d.r), d.r)
    # the trawl towed astern (package 56, `world.fishing.TRAWL_DRAG`): its drag on her way
    # ahead, the square of her speed through the water; nothing with no trawl down
    tow = ship.extra.get("gear_drag") if isinstance(ship.extra, dict) else None
    if tow:
        drag_u += _rate(-float(tow) * d.u * abs(d.u), d.u)
    # a boat towed astern on her painter (package 90, A4; `world.boats.keep_in_tow`): her own
    # resistance at the ship's speed, lessened by the wake she rides in, on the way ahead alone
    # (making sternway the painter is slack); nothing with no boat in tow
    in_tow = ship.extra.get("boat_in_tow") if isinstance(ship.extra, dict) else None
    if in_tow and d.u > 0.0:
        towed_n = sum(hp.resistance(boat, d.u) for boat in in_tow) * TOW_WAKE_FACTOR
        drag_u += _rate(towed_n, d.u)

    # the oars' thrust along her axis (package 82, item 4; `physics/oars.py`): a boat's
    # hull under oars, nothing for a ship without them or a boat lying on hers
    oars = oars_of(ship)
    if oars is not None:
        thrust_n += oar_thrust(oars, d.u)
    # a ship's own sweeps, by the same law (package 90, A7): nothing till she is told to get
    # them out
    sweeps = ship.extra.get(SWEEPS) if isinstance(ship.extra, dict) else None
    if sweeps is not None:
        thrust_n += oar_thrust(sweeps, d.u)

    # the tow-line at the stem (package 82, item 5; `world/boats.py`): the towing boat's net
    # pull along the line, written each tick by her hull, read here as the cable's pull is
    # read at the hawse: a thrust, a side force and a yaw moment with the bow's lever, or the
    # stern's where the line is led from there, to draw her off the ground the way she came on
    tow_line = ship.extra.get("tow") if isinstance(ship.extra, dict) else None
    if isinstance(tow_line, dict):
        pull = float(tow_line.get("force_n", 0.0) or 0.0)
        if pull > 0.0:
            rel = float(tow_line.get("bearing_rad", d.heading)) - d.heading
            tow_stb = pull * math.sin(rel)
            thrust_n += pull * math.cos(rel)
            side_n += tow_stb
            lever = -1.0 if tow_line.get("stern") else 1.0
            yaw_moment_nm += lever * tow_stb * ground_tackle.HAWSE_FRACTION * hull.length

    # the cable's pull at the hawse (package 34), when an anchor is down
    if st.at_anchor:
        cable_fwd, cable_stb, cable_yaw = ground_tackle.cable_forces(ship, st.water, h)
        thrust_n += cable_fwd
        side_n += cable_stb
        yaw_moment_nm += cable_yaw

    # with sternway the keel's grip acts near the stern, and the sails' side force swings
    # her head off (package 37p, `hull.sternway_yaw`); nothing going ahead, and not at
    # anchor, where the cable holds her head (`physics/anchor.py`, tuned without it)
    if d.u < 0.0 and not st.aground and not st.at_anchor:
        yaw_moment_nm += hp.sternway_yaw(hull, d.u, d.v)

    # Body-axis kinematics: as the bow swings, the water the ship is moving
    # through does not swing with it (the m v r and -m u r terms, with the
    # ship's own mass m, not the water she carries along).
    m = hull.spec.displacement_kg
    u_new = (d.u + (thrust_n + m * d.v * d.r) / m_u * h) / (1.0 + drag_u * h / m_u)
    v_new = (d.v + (side_n + rudder_side - m * d.u * d.r) / m_v * h) / (1.0 + drag_v * h / m_v)
    r_new = (d.r + (yaw_moment_nm + rudder_yaw) / i_z * h) / (1.0 + drag_r * h / i_z)

    # Clamp sway so a becalmed ship cannot skate sideways (spec §7.4).
    v_limit = hp.SWAY_CLAMP_SLOPE * abs(u_new) + hp.SWAY_CLAMP_OFFSET
    v_new = max(-v_limit, min(v_limit, v_new))

    if st.aground:
        # the ground holds her (package 34, spec M5 §18): no way through the water but
        # the stream's past her, no swing, until the tide floats her off
        wx, wy = st.water
        ex, ey = units.heading_vector(d.heading)
        u_new, v_new, r_new = -(wx * ex + wy * ey), -(wx * ey - wy * ex), 0.0

    d.u, d.v, d.r = u_new, v_new, r_new

    # -- position and heading from the new speeds ------------------------------
    ex, ey = units.heading_vector(d.heading)
    if st.aground:
        pass  # held fast
    elif st.water != (0.0, 0.0):
        # over the ground: her way through the water and the water's own (package 34)
        d.x += (d.u * ex + d.v * ey + st.water[0]) * h
        d.y += (d.u * ey - d.v * ex + st.water[1]) * h
    else:
        d.x += (d.u * ex + d.v * ey) * h
        d.y += (d.u * ey - d.v * ex) * h
    d.heading = units.wrap_2pi(d.heading + d.r * h)

    # -- heel settles toward its balance -------------------------------------------
    target = hp.equilibrium_heel(hull, heel_moment_nm, side_n)
    d.heel = hp.relax_heel(d.heel, target, h)

    # -- weather helm reading (averaged rudder, signed by the tack) -------------
    d.weather_helm = hp.weather_helm_reading(d.weather_helm, d.rudder, st.awa, h)


def _note_lifting(ship: Ship, st: hp.HullState, dt: float, standing: bool) -> None:
    """ "Her sails lifting" (package 37k): the apparent wind come forward of her luffing
    angle, and forward of the beam (a header; abaft the beam she is not taken aback by
    it), for `LIFT_SAY_S`, with way on her in a working breeze, under sail that stands
    (`standing`: set and not in the hands' work, no manoeuvre in hand, not hove to), free
    of the anchor and the ground. A notable line once an episode, armed again when she has
    stood full `LIFT_REARM_S` together; and it is a line that speaks of danger, which wakes
    a station standing by with the deck, so that the cry of "Taken aback" comes after a
    warning whenever the wind heads her by degrees (the review's G6: eight urgent cries in
    game 10, no warning before any).

    Package 37p: in a ship or a brig the angle is the lower sails' (`helm_rest`, the first
    of them to lift, the mainsail's weather leech first, Luce 1866, ch. XXIV), not the
    highest sail's, which the helmsman keeps just lifting full and by on purpose (his mark,
    `hull.full_and_by_angle`). Full and by, the lift of the lower sails is his warning that
    she is too near, and he keeps her away himself with a small helm: the line is then
    "Kept her away, the main course lifting, ...", once an episode. Steering a course by
    compass, where the helm does not act, the warning to the captain stands as it was."""
    d = ship.dyn
    rest = ship.extra.get("helm_rest")
    luff = rest if isinstance(rest, int | float) else ship.extra.get("luff_angle")
    lifting = (
        standing
        and isinstance(luff, int | float)
        and not st.at_anchor
        and not st.aground
        and d.u >= units.knots_to_ms(hp.WAY_ON_KN)
        and units.ms_to_knots(st.aws) >= hp.ABACK_URGENT_AWS_KN
        and abs(st.awa) < min(float(luff), 0.5 * math.pi)  # forward of the beam: headed
    )
    if not lifting:
        st.seconds_lifting = 0.0
        st.seconds_full += dt
        if st.seconds_full >= hp.LIFT_REARM_S:
            st.lifting_noted = False
        return
    st.seconds_full = 0.0
    st.seconds_lifting += dt
    if st.lifting_noted or st.seconds_lifting < hp.LIFT_SAY_S:
        return
    st.lifting_noted = True
    side = "starboard" if st.awa >= 0 else "larboard"
    deg = int(round(units.rad_to_deg(abs(st.awa))))
    data = {"awa": st.awa, "luff_angle": float(luff), "aws": st.aws, "speed": d.speed}
    sail = ship.extra.get("helm_rest_sail") if isinstance(rest, int | float) else None
    if d.helm_mode is HelmMode.FULL_AND_BY:
        what = f", the {_sail_words(ship, sail)} lifting" if isinstance(sail, str) else ""
        ship.note(
            "routine",
            "helm.kept_away",
            f"Kept her away{what}, the wind {deg}° on the {side} bow.",
            data={**data, "sail": sail},
        )
        return
    room = _room_to_brace_up(ship, st.awa)
    if room >= YARDS_UNTRIMMED_DEG:
        # package 45c (the owner's notes 25 and 3 of gate m6a-2: the line had models bear
        # away when the trim was the matter): the yards could come a good deal sharper on
        # this tack, so the cause is said first; and (package 44, the owner's note 25, the
        # trims by a point of sail kept at the regatta) the trim named is the point's
        ship.note(
            "notable",
            "ship.lifting",
            f"Her sails lifting, the wind {deg}° on the {side} bow: the yards are not trimmed "
            "for this course; trim for close hauled, or keep her away.",
            data={**data, "untrimmed": True, "room_deg": round(room, 1)},
        )
        return
    ship.note(
        "notable",
        "ship.lifting",
        f"Her sails lifting, the wind {deg}° on the {side} bow: keep her away, or she will "
        "be taken aback.",
        data=data,
    )


# The yards are "not trimmed for this course" when a square sail set has this many degrees
# still to come before its yard stands braced up to its limit on the tack the wind is on
# (package 45c; judgement: more than the trim's own stagger by level and the after yards'
# few degrees sharper, short of a point, so that a ship braced up by `trim sails` or
# `brace sharp up` is never told so).
YARDS_UNTRIMMED_DEG = 8.0


def _room_to_brace_up(ship: Ship, awa: float) -> float:
    """How far (degrees) the square yard with the most still to come could be braced up
    on the tack the apparent wind is on: its limit less its angle that way; more than its
    limit when it is braced for the other tack. 0 with no square sail set."""
    tack = 1.0 if awa >= 0 else -1.0
    most = 0.0
    for sl in ship.sails.values():
        if not sl.is_set or sl.cls != "square":
            continue
        yard = ship.yard_of(sl)
        if yard is None or yard.brace_limit <= 0.0:
            continue
        room = units.rad_to_deg(yard.brace_limit - tack * yard.brace_angle)
        most = max(most, room)
    return most


def _note_yards_by_hand(ship: Ship, st: hp.HullState, dt: float) -> None:
    """The sails on yards braced by hand (package 37p, `orders.verbs`'s `yards_by_hand`):
    left to take the wind as they may, the log says when one shivers and when it fills
    again, each said after `LIFT_SAY_S` in its new state (a sail taken aback, and filled
    again, is the sail's own line, `sails._record_backed`). Nothing on the first sight of
    a sail, and nothing once its yard is braced or trimmed another way."""
    full = ship.extra.get("by_hand_full")
    memo = st.extra.setdefault("by_hand", {})
    if not full:
        memo.clear()
        return
    for sid in [k for k in memo if k not in full]:
        del memo[sid]
    for sid, margin in full.items():
        sail = ship.sails.get(sid)
        if sail is None:
            continue
        now = "aback" if sail.backed else ("shivers" if margin < 0.0 else "full")
        rec = memo.get(sid)
        if rec is None:
            memo[sid] = {"said": now, "cand": now, "t": 0.0}
            continue
        if now == rec["said"]:
            rec["cand"], rec["t"] = now, 0.0
            continue
        if now != rec["cand"]:
            rec["cand"], rec["t"] = now, 0.0
        rec["t"] += dt
        if rec["t"] < hp.LIFT_SAY_S:
            continue
        name = _sail_words(ship, sid)
        if now == "shivers":
            text = f"The {name} shivers in the wind."
        elif now == "full" and rec["said"] == "shivers":
            text = f"The {name} fills."
        else:
            text = ""
        rec["said"] = now
        if text:
            kind = "sail.shivers" if now == "shivers" else "sail.fills"
            ship.note("routine", kind, text, sid, {"sail": sid, "margin": margin})


def _sail_words(ship: Ship, sail_id: str) -> str:
    """A sail's name for the log: the ship file's first plain alias ('mainsail'), or its
    id in words ('main course')."""
    for alias, target in ship.aliases.items():
        if target == sail_id and not alias.startswith("the "):
            return alias
    return sail_id.replace("_", " ").replace(".", " ")


def _rate(opposing_force: float, speed: float) -> float:
    """The damping rate D >= 0 such that `opposing_force == -D * speed`."""
    if abs(speed) < 1e-9:
        return 0.0
    return max(0.0, -opposing_force / speed)


def _notice_helm_orders(ship: Ship, st: hp.HullState) -> None:
    """Start counting afresh when a new helm order arrives."""
    d = ship.dyn
    if st.last_helm_mode is None:
        # first tick: a ship that starts steady has nothing to report
        st.steady_noted = d.steady
        st.last_helm_mode = d.helm_mode
        st.last_target_heading = d.target_heading
        return
    new_order = (
        d.helm_mode is not st.last_helm_mode
        or (d.helm_mode is HelmMode.HEADING and d.target_heading != st.last_target_heading)
        or (not d.steady and st.steady_noted)
    )
    if new_order:
        st.seconds_on_course = 0.0
        st.steady_noted = False
        if d.helm_mode is not st.last_helm_mode:
            st.helm_integral = 0.0
    st.last_helm_mode = d.helm_mode
    st.last_target_heading = d.target_heading


def _update_readings(ship: Ship) -> None:
    d = ship.dyn
    d.speed = math.hypot(d.u, d.v)
    # leeway means something only when she has way on: a ship drifting broadside
    # under bare poles has no course to make leeway from
    d.leeway = math.atan2(d.v, d.u) if abs(d.u) >= hp.LEEWAY_MIN_SPEED else 0.0


def _log_notes(ship: Ship, st: hp.HullState, dt: float) -> None:
    d = ship.dyn

    # helm.steady: settled within 2 degrees of the ordered heading for 20 s, once per order
    err = hp.heading_error(ship, st)
    if err is not None and not st.steady_noted:
        if abs(err) <= hp.STEADY_TOLERANCE:
            st.seconds_on_course += dt
        else:
            st.seconds_on_course = 0.0
        if st.seconds_on_course >= hp.STEADY_SECONDS:
            st.steady_noted = True
            d.steady = True
            if d.helm_mode is HelmMode.HEADING:
                text = f"Steady on {units.format_heading(d.target_heading)}."
            else:
                text = (
                    f"Steady, full and by, the wind {units.rad_to_deg(abs(st.awa)):.0f}° "
                    f"on the {'starboard' if st.awa >= 0 else 'larboard'} bow."
                )
            ship.note(
                "routine",
                "helm.steady",
                text,
                data={"heading": d.heading, "rudder": d.rudder, "weather_helm": d.weather_helm},
            )

    # ship.aback: thrust astern for 10 s with sail set, unless she is deliberately
    # in stays (a whole-ship evolution such as a tack or a heave-to is in progress).
    # Sails pressed against the masts means a square sail backed, or nothing set
    # drawing at all; the windage of canvas still being set while the jibs draw
    # is not being taken aback (truth 17: getting under way).
    # Package 37k (the review's G6, game 10: two of the eight urgent cries came as sail was
    # made after weighing, the wind abeam and her way rising): a sail the hands are still
    # setting, trimming or bracing (`sails_in_hand`) is left out of the judgement, its
    # thrust with it; she is aback by the sails that stand.
    in_hand = sails_in_hand(ship)
    set_sails = [s for s in ship.sails.values() if s.is_set and s.id not in in_hand]
    sail_set = bool(set_sails)
    pressed = any(s.backed for s in set_sails) or not any(s.thrust_kn > 0 for s in set_sails)
    thrust_n = st.last_thrust_n - 1000.0 * sum(
        s.thrust_kn for s in ship.sails.values() if s.is_set and s.id in in_hand
    )
    runner = ship.extra.get("evolutions")
    in_stays = "hove_to" in ship.extra or (
        bool(runner) and any(e.get("subject") in ("ship", ship.name) for e in runner.in_progress())
    )
    _note_lifting(ship, st, dt, sail_set and not in_stays)
    if "by_hand_full" in ship.extra or st.extra.get("by_hand"):
        _note_yards_by_hand(ship, st, dt)
    # A new episode is logged only after a minute clear of the last (package 37c), and the
    # line is urgent only when she had way to lose in a working breeze, free of the anchor
    # and the ground; otherwise it is a notable line saying why it matters less.
    if sail_set and pressed and thrust_n < 0 and not in_stays:
        if st.seconds_aback == 0.0:
            st.aback_had_way = d.u >= units.knots_to_ms(hp.WAY_ON_KN)
        st.seconds_aback += dt
        st.seconds_clear_of_aback = 0.0
    else:
        st.seconds_aback = 0.0
        st.seconds_clear_of_aback += dt
        if st.seconds_clear_of_aback >= hp.ABACK_REARM_SECONDS:
            st.aback_noted = False
    # the lesser lines' flag, armed again by her state (package 37f; see hull.py)
    if st.aback_lesser:
        way_again = st.seconds_aback == 0.0 and d.u >= units.knots_to_ms(hp.WAY_ON_KN)
        wind_again = units.ms_to_knots(st.aws) >= hp.ABACK_URGENT_AWS_KN
        if st.aback_lesser == "anchor":
            if not (st.at_anchor or st.aground):
                st.aback_lesser = ""
        elif way_again or (st.aback_lesser == "light" and wind_again):
            st.aback_lesser = ""
    # pulled by her sweeps through a calm, the air of her own way is ahead and her sails against
    # their masts, and she loses nothing by it (package 90, A7)
    sweeps = ship.extra.get(SWEEPS) if isinstance(ship.extra, dict) else None
    pulled = sweeps is not None and sweeps.pulling
    pulled = pulled and units.ms_to_knots(st.aws) < hp.ABACK_URGENT_AWS_KN
    if st.seconds_aback >= hp.ABACK_SECONDS and not st.aback_noted and not pulled:
        st.aback_noted = True
        data = {"thrust_n": st.last_thrust_n, "speed": d.speed, "aws": st.aws}
        lesser = text = ""
        if st.at_anchor or st.aground:
            where = (
                "at anchor"
                if st.at_anchor
                else "aground"
                if ship.extra.get("aground")
                else "grappled"
                if ship.extra.get("grappled_to")
                else "awash"
            )
            lesser, text = "anchor", f"Her sails aback as she lies {where}."
        elif not st.aback_had_way:
            lesser, text = "no_way", "Her sails aback; she had no way on to lose."
        elif units.ms_to_knots(st.aws) < hp.ABACK_URGENT_AWS_KN:
            lesser = "light"
            text = "Her sails aback in the light air; she has lost what way she had."
        if lesser:
            # said once, and again only when her state has armed it; lying at anchor or
            # aground is a state of its own, said though a calm's line stands
            if not st.aback_lesser or (lesser == "anchor" and st.aback_lesser != "anchor"):
                st.aback_lesser = lesser
                ship.note("notable", "ship.aback", text, data=data)
        else:
            ship.note(
                "urgent",
                "ship.aback",
                "Taken aback: the sails pressed against the masts and she lost her way.",
                data=data,
            )

    # on her beam ends: heel beyond 40 degrees, once per episode
    if abs(d.heel) >= hp.BEAM_ENDS_HEEL:
        if not st.beam_ends_noted:
            st.beam_ends_noted = True
            side = "starboard" if d.heel > 0 else "larboard"
            ship.note(
                "urgent",
                "ship.beam_ends",
                f"On her beam ends, {units.rad_to_deg(abs(d.heel)):.0f}° to {side}; "
                "she would not have come up again.",
                data={"heel": d.heel},
            )
    else:
        st.beam_ends_noted = False

    # leeway: a routine line when it changes by more than a degree, at most once a minute,
    # and only with way on (hull.WAY_ON_KN of headway): gathering way from rest or making
    # sternway, leeway is not a reading (playtest 1: "Leeway 145°" from a standing start)
    st.seconds_since_leeway_note += dt
    if (
        not (st.at_anchor or st.aground)  # the stream past her at anchor is not leeway
        and d.u >= units.knots_to_ms(hp.WAY_ON_KN)
        and abs(d.leeway - st.last_noted_leeway) > hp.LEEWAY_NOTE_THRESHOLD
        and st.seconds_since_leeway_note >= hp.LEEWAY_NOTE_INTERVAL
    ):
        st.last_noted_leeway = d.leeway
        st.seconds_since_leeway_note = 0.0
        deg = abs(units.rad_to_deg(d.leeway))
        if deg < 0.5:
            text = "Leeway nil."
        else:
            text = f"Leeway {deg:.0f}° to {'starboard' if d.leeway > 0 else 'larboard'}."
        ship.note("routine", "ship.leeway", text, data={"leeway": d.leeway, "speed": d.speed})
