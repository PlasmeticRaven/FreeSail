"""Scripted manoeuvres: tack, wear, heave to and fill away (spec §8.5).

Without a crew model these are timelines. Each script sets the helm targets
in ``ship.dyn`` (``helm_mode``, ``target_heading``, ``target_rudder``) and
moves the yards' ``brace_angle`` over time, then watches what the physics
does with the ship (her heading relative to the true wind, and her speed)
to decide how the manoeuvre ended. The physics is not touched: a script
gives orders and reads the compass, like an officer on deck.

Conventions used here (spec §4 and the package 3 Dynamics):

- ``rel`` is the true wind's bearing relative to the bow, positive when the
  wind is on the starboard side. ``sign`` is +1 on the starboard tack and
  -1 on the larboard tack.
- A yard's ``brace_angle`` is positive when it is braced up for the
  starboard tack (wind from starboard: the starboard yardarm forward, the
  lee yardarm aft) and negative for the larboard tack. So a yard braced
  sharp up on tack ``sign`` sits at ``sign * brace_limit``; braced aback for
  that tack it sits at ``-sign * brace_limit``; square is 0. The limit is
  always read from the spar, never assumed.
- "Close-hauled" for the true wind is six points (67.5 degrees) unless the
  ship carries ``ship.extra["close_hauled_angle"]`` in radians.

The timings each script uses come from the ``timing:`` block of its
evolution file, so they can be tuned without touching this code:

- ``brace_s``: seconds to swing a set of yards round (45 s in the spec).
- ``light_after_swing_s``: the tack's short after swing at "mainsail haul", for a
  schooner's light main yards (package 75, the lead's ruling 1 of 2026-11-06).
- ``brace_rate_deg_s``: how fast yards follow the wind when wearing.
- ``stays_timeout_s``: how long a tacking ship may hang in stays, from the
  moment her way is gone, before she has missed stays (package 32e).
- ``way_gone_fraction``, ``way_gone_lengths_per_min``: her way is gone when she
  makes less than this fraction of her speed at "helm's a-lee", or less than
  this many of her own lengths a minute, whichever is the more (package 32e).
- ``steady_deg``, ``steady_timeout_s``: when a manoeuvre counts as steady on
  its new course, and how long to wait for that before giving up waiting.
- ``wear_timeout_s``: how long a wear may take before it is abandoned.
- ``helm_deg``: the rudder angle for "helm a-lee" when heaving to.
- ``seconds_per_m2``, ``min_s``, ``max_s``: a sheet's trim, by the sail's size
  (`TrimSheetScript`, package 32e).

Every script keeps its own ``status`` ("running", "done" or "failed") and,
when failed, a ``reason`` in words that the evolution's ``on_fail`` line
shows.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from freesail import units
from freesail.core.slots import fill
from freesail.evolutions import trim as yard_trim
from freesail.physics import hull as hull_params
from freesail.ship import parts
from freesail.ship.graph import Ship
from freesail.ship.parts import HelmMode, LineState, Sail, SailState, Spar, sync_catharpins
from freesail.ship.schema import HELM_WHEEL, YARD_LIKE_CLASSES
from freesail.ship.stub import OrderError

if TYPE_CHECKING:
    from freesail.physics.wind import Wind

POINT = units.POINT


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def sharp_up_targets(ship: Ship, head: list[Spar], after: list[Spar]) -> dict[str, float]:
    """Each yard's unsigned angle braced sharp up on a wind, the after yards
    `trim.AFTER_YARDS_SHARPER_DEG` sharper than the head yards where the limits
    allow (spec 3b §2.2, Fincham art. 94; `trim.stagger`): the tack's final trim."""
    sync_catharpins(ship)
    targets, _ = yard_trim.stagger(ship, {y.id: y.brace_limit for y in head + after})
    return targets


def bowlines_hauled(ship: Ship) -> list[str]:
    """The sails whose bowline is hauled out now, in the ship's order (spec 3b §4)."""
    out: list[str] = []
    for line in ship.lines.values():
        if line.bowline_hauled and line.of not in out:
            out.append(line.of)
    return out


def let_go_bowlines(ship: Ship) -> bool:
    """Let go every bowline hauled out, as the yards are swung (Luce 1884, ch. XXIV,
    'Tacking': "The lee braces and the bowlines are let go"). True if any was."""
    any_hauled = False
    for line in ship.lines.values():
        if line.bowline_hauled:
            line.state = LineState.FREE
            line.hauled = 0.0
            any_hauled = True
    return any_hauled


def steady_out_bowlines(ship: Ship, sail_ids: list[str], sign: float) -> bool:
    """Haul out the weather bowline, for the tack `sign` gives (+1 starboard), of each
    sail named that is drawing: "Haul taut the lifts and weather braces! Steady out the
    bo'lines!" (Luce 1884, ch. XXIV, 'Tacking', 'Wearing'). True if any was hauled."""
    side = "starboard" if sign > 0 else "larboard"
    any_hauled = False
    for sid in sail_ids:
        sail = ship.sails.get(sid)
        if (
            sail is None
            or sail.wrecked
            or sail.state not in (SailState.SET, SailState.GOOSE_WINGED)
        ):
            continue
        line = ship.line_of(sail, "bowline", side)
        if line is None or line.state is LineState.PARTED:
            continue
        line.state = LineState.BELAYED
        line.hauled = 1.0
        any_hauled = True
    return any_hauled


# The studding sails in before going about (milestone 3b, spec 3b §7). Luce's tacking and
# wearing begin with them in (RigGeometryNotes §5), and his words for taking them in with
# all hands are "Stand by to take in the stun'sails ...! Haul taut! IN STUN'SAILS ... Rig in
# and get alongside the booms ... make up and stow away the studding-sails" (Luce 1884,
# ch. XXVII, 'Going large under all sail, to round to under single reefs'; ch. XXXIV,
# 'Having a leading wind, to run in and anchor': "Haul taut! IN STUDDING-SAILS"). The time:
# the watch's own evolutions', all at once with all hands: lowered away and hauled down (90
# s, data/evolutions/take_in_studding.yaml) and the booms rigged in (40 s,
# rig_in_studdingsail_boom.yaml); the sails are made up while she goes about.
STUDDING_IN_S = 90.0 + 40.0
BOOMS_IN_S = 40.0  # the booms alone, their sails already in (rig_in_studdingsail_boom.yaml)
_STUDDING_ALOFT = (
    SailState.SET,
    SailState.GOOSE_WINGED,
    SailState.SHEETED,
    SailState.LOOSED,
    SailState.IN_THE_GEAR,
)


def studding_work(ship: Ship) -> tuple[list[Sail], list[Spar]]:
    """The studding sails aloft (set, or on their way up or down) and the booms rigged
    out: what a tack or a wear takes in first. Both empty: nothing to do."""
    sails = [
        s
        for s in ship.sails.values()
        if s.cls == "studding" and not s.wrecked and s.state in _STUDDING_ALOFT
    ]
    booms = [
        b
        for b in ship.spars.values()
        if b.cls in parts.RIGGED_IN_CLASSES and b.rigged_out and not b.wrecked
    ]
    return sails, booms


class StuddingSailsIn:
    """The first all-hands work of a tack or a wear when studding sails are set or their
    booms out: in studding-sails and rig in the booms, then the manoeuvre proper."""

    def __init__(self, ship: Ship):
        self.ship = ship
        self.sails, self.booms = studding_work(ship)
        self.duration_s = STUDDING_IN_S if self.sails else BOOMS_IN_S
        self.progress = 0.0

    @property
    def needed(self) -> bool:
        return bool(self.sails or self.booms)

    def begin_words(self) -> str:
        if self.sails:
            return "Stand by to take in the studding-sails. Haul taut! In studding-sails!"
        return "Rig in and get alongside the studding-sail booms."

    def advance(self, dt: float, factor: float) -> bool:
        """Work on; True when the sails are in and made up and the booms rigged in."""
        self.progress = min(1.0, self.progress + dt / (self.duration_s * factor))
        if self.progress < 1.0 - 1e-9:
            return False
        for sail in self.sails:
            if not sail.wrecked and sail.state in _STUDDING_ALOFT:
                sail.state = SailState.FURLED  # made up and stowed as she goes about
        for boom in self.booms:
            if not boom.wrecked:
                boom.rigged_out = False
        return True

    def end_words(self) -> str:
        if self.sails:
            return "In studding-sails; rigged in and got alongside the booms."
        return "Rigged in the studding-sail booms."

    def remaining_s(self) -> float:
        return (1.0 - self.progress) * self.duration_s


def close_hauled_true_angle(ship: Ship) -> float:
    """The angle off the true wind at which this ship sails close-hauled."""
    return float(ship.extra.get("close_hauled_angle", 6 * POINT))


def steered_anywhere(ship: Ship) -> bool:
    """Whether she goes where she is steered whatever the wind: her sweeps pull her in a calm
    (`sweep_scripts.pulled_in_a_calm`). The one answer for whoever judges a course against the wind:
    the helm's judgement, a chase, a station, the pilot, the engaging helm, a captain's verdict on
    his leg, the course a tack, a wear, a fill away or a weighing ends on, `put her about`, and the
    helmsman's and a captain's boxing off (package 90, A7; the lead's rule of 1 January 2027: where
    each asked for itself, a chase steered her as near the wind as she would lie with no wind at
    all, and an enemy pulled away from the ship she was chasing)."""
    from freesail.evolutions.sweep_scripts import pulled_in_a_calm

    return pulled_in_a_calm(ship)


def closest_she_is_steered(ship: Ship) -> float:
    """How near the wind a course may be given her (radians): her close-hauled angle, and as near as
    any course lies, a figure under every margin, where she is steered anywhere
    (`steered_anywhere`) or is about to be, her sweeps being got out to pull her."""
    from freesail.evolutions.sweep_scripts import about_to_pull

    if steered_anywhere(ship) or about_to_pull(ship):
        return -math.pi
    return close_hauled_true_angle(ship)


# A whole lateen lies a point nearer the wind than the rest of a ship's canvas (package 90, X-9;
# carried fault 160; the owner's note of play of 21 December: "full and by, and trim for close
# hauled, only brings the xebec barely close hauled, if at all"). Measured on the model, each
# file steered at a fixed angle off a steady true wind under `trim sails` (docs/dev/TuningNotes.md,
# "X-9"): the xebec makes her best way to windward at 50 to 55 degrees off, the tartanes at 60,
# the polacres at 60 to 65, against six points (67.5) for every rig before. JUDGEMENT read from
# that measure: five points for her whole lateens' share of the canvas set, six for the rest.
LATEEN_CLOSE_HAULED_POINT = POINT


def carries_her_plain_sail(ship: Ship) -> bool:
    """Whether every fore-and-aft sail of her plain sail stands, or the whole smaller suit bent in
    their places (`in_place_of`: the xebec's small lateens): the balance her closer point was
    measured under. Short of one, or with a small sail among the large, her helm is not balanced
    for it (package 90, X-9; its reader's findings 1 and 2): under sheets hauled in for her own
    point the tartane was in irons in 18 knots with her jib in, and with her storm jib in its place,
    and the xebec with her main in fell off to 96 degrees."""
    plain = [ship.sails[sid] for sid in ship.groups.get("plain sail") or () if sid in ship.sails]
    wanted = {sl.id for sl in plain if sl.is_fore_and_aft}
    standing = [sl for sl in ship.sails.values() if sl.is_set and not sl.wrecked]
    large = {sl.id for sl in standing}
    small = {sl.in_place_of for sl in standing if sl.in_place_of}
    return wanted <= large or wanted <= small


def close_hauled_by_her_canvas(ship: Ship) -> float:
    """The angle off the true wind her own canvas lies at close-hauled (radians): her
    `close_hauled_true_angle`, less a point (`LATEEN_CLOSE_HAULED_POINT`) for the share of the
    canvas set, by area, that is whole lateens (`is_whole_lateen`): five points for the xebec
    under her lateens alone, about five and a half for the tartane and the polacre under plain
    sail. Short of a fore-and-aft sail of her plain sail (`carries_her_plain_sail`), and for a
    ship with no whole lateen set, six points, as it was (package 90, X-9). Read by `trim for
    close hauled` and by the watch that keeps her sheets for the helm full and by
    (`_haul_lateens_in_for_the_helm`); every other reading of the close-hauled point is
    `close_hauled_true_angle`'s."""
    lateen = rest = 0.0
    for sl in ship.sails.values():
        if not sl.is_set:
            continue
        area = max(float(sl.area_m2), 0.0)
        if is_whole_lateen(sl):
            lateen += area
        else:
            rest += area
    base = close_hauled_true_angle(ship)
    if lateen > 0.0 and lateens_alone(ship) and not _foremost_lateen_stands(ship):
        return base + FORESAIL_OFF_POINTS * POINT
    if lateen <= 0.0 or not carries_her_plain_sail(ship):
        return base
    return base - LATEEN_CLOSE_HAULED_POINT * lateen / (lateen + rest)


# A ship of whole lateens alone with her foremost off her is kept two points freer than her six
# (package 90, A8): nothing stands before her after lateens to hold her head off, and at six points
# she came up, lost her way and went astern till it was set again. JUDGEMENT read from the measure
# (docs/dev/TuningNotes.md, "Package 90, step A8"): at one point the xebec went astern in 35 kn in
# gusts, at two she kept four knots, at three she all but stopped.
FORESAIL_OFF_POINTS = 2.0
# Her sheets are eased to that by degrees, to this far within the wind she has: at twenty degrees
# she went astern again, and at none her mainsail was pressed aback (the same measure)
FILLS_RAD = units.deg_to_rad(8.0)


def _foremost_lateen_stands(ship: Ship) -> bool:
    """Whether a whole lateen is set on her foremost mast, the large one or the small."""
    lateens = [sl for sl in ship.sails.values() if is_whole_lateen(sl)]
    fore = max(lateens, key=lambda sl: sl.x_m)
    return any(
        sl.is_set and not sl.wrecked and ship.mast_of(sl) is ship.mast_of(fore) for sl in lateens
    )


def lateen_shifts(ship: Ship) -> list[Any]:
    """The work on hand that shifts a whole lateen for another, begun or waiting its turn."""
    runner = ship.extra.get("evolutions")
    return [
        i
        for i in getattr(runner, "instances", None) or ()
        if i.evo.id == SHIFT_SAIL and isinstance(i.subject, Sail) and is_whole_lateen(i.subject)
    ]


def whole_lateens_set(ship: Ship) -> list[Sail]:
    """Her whole lateens set and whole (`is_whole_lateen`), in her file's order."""
    sails = ship.sails.values()
    return [sl for sl in sails if sl.is_set and not sl.wrecked and is_whole_lateen(sl)]


def head_sails(ship: Ship) -> list[Sail]:
    """The head sails set: jib-headed sails with sheets, forward of the foremost mast (the
    jibs and the fore staysails), in the ship file's order (package 32e)."""
    masts = [sp for sp in ship.spars.values() if sp.cls == "mast" and not sp.wrecked]
    fore_x = max((m.x_m for m in masts), default=0.0)
    return [
        sl
        for sl in ship.sails.values()
        if sl.is_set and sl.cls == "jibheaded" and sl.x_m > fore_x and ship.sheets_of(sl)
    ]


def head_sails_carried(ship: Ship) -> list[Sail]:
    """The head sails she carries, set or not (`head_sails`' sails in any state that can still
    be set: not blown out, unbent or carried away): what a heave-to's refusal asks of a rig of
    whole lateens with nothing set to bring her to (package 90; the lead's nudge 46, item 3)."""
    masts = [sp for sp in ship.spars.values() if sp.cls == "mast" and not sp.wrecked]
    fore_x = max((m.x_m for m in masts), default=0.0)
    gone = (SailState.BLOWN_OUT, SailState.UNBENT)
    return [
        sl
        for sl in ship.sails.values()
        if sl.cls == "jibheaded"
        and sl.x_m > fore_x
        and ship.sheets_of(sl)
        and not sl.wrecked
        and sl.state not in gone
    ]


def drives_aft(sail: Sail) -> bool:
    """Whether a sail is worked as a ship's driver: a gaff sail, or a lateen cut at the
    mast, the mizen course on its yard (package 75; docs/design/Design-ShipsEngineExtensions.md
    §3.5). "Haul the mizen out, while you put at the same time the helm a-lee", its yard not
    changed (Steel 1794 vol. II p. 316); hauled up as she bears up and hauled out once the wind
    is on the new quarter (pp. 321-322): what the engine does to a spanker. The driver of the
    place is still found by its mast (`after_gaff_sails`); a sail cut at the mast is a boom
    sail with a boom or none (`boom_sails`)."""
    return sail.cls == "gaff" or sail.cut_at_mast


def boom_sails(ship: Ship) -> list[Sail]:
    """The gaff sails set on a boom (a ship's spanker, a fore-and-after's mainsail): the
    sails whose sheet a tack hauls aft and holds over (package 32e). A standing lug (a
    lugger's mizen sheeted to its outrigger, the taille-vent tacked at the foot of the
    mast) is worked as they are, its sheet hauled aft to bring her up: "les focs & le
    tapecul ... favorisent & accélèrent efficacement le mouvement giratoire" (Forfait 1788
    p. 53; package 43b); and so is a lateen cut at the mast, boom or none, hauled out as the
    helm goes a-lee as a spanker is (package 75, `drives_aft`)."""
    return [
        sl
        for sl in ship.sails.values()
        if sl.is_set
        and (
            (sl.cls == "gaff" and ship.spar_of_role(sl, "boom") is not None)
            or sl.cut_at_mast
            or (sl.cls == "lug" and not sl.dipping and not sl.sheeted_to)
        )
        and ship.sheets_of(sl)
    ]


def sheets_to(ship: Ship, sails: list[Sail], side: str | None, angle: float | None) -> None:
    """Work the sheets of these sails to `angle` (their floor when None) on `side`
    ('starboard', 'larboard', 'weather', 'lee' or None for the lee side), at once: the
    hands are at the sheets through a manoeuvre, and the time is the manoeuvre's."""
    for sl in sails:
        geo = yard_trim.sheet_geometry(ship, sl)
        yard_trim.set_sheet_angle(ship, sl, geo.floor if angle is None else angle, side)
        sl.shivering = False


def let_fly_sheets(ship: Ship, sails: list[Sail]) -> None:
    """Let the sheets of these sails run: the sails flog until they are drawn again."""
    for sl in sails:
        for ln in ship.sheets_of(sl):
            if ln.state is LineState.BELAYED:
                ln.state = LineState.FREE
                ln.hauled = 0.0
                ln.held_side = None
        sl.shivering = True


def ease_off_sheets(ship: Ship, sails: list[Sail], side: str | None = None) -> None:
    """Ease the sheets of these sails right off, belayed on the lee side: the sails luff
    (a jib eased right off with the wind ahead lies over to leeward and lifts; let fly it
    flogs, with a loose sail's windage all the while, which in the model cost the frigate
    her way in stays and a hundred metres to leeward, package 32e). `side` names the side
    where a manoeuvre knows it and the deck's reading lags (package 90, A1d: a whole lateen
    keeps the side its sheet is eased on)."""
    for sl in sails:
        geo = yard_trim.sheet_geometry(ship, sl)
        yard_trim.set_sheet_angle(ship, sl, geo.ceiling, side)
        sl.shivering = False


def draw_sheets(
    ship: Ship, sails: list[Sail], side: str | None = None, awa: float | None = None
) -> None:
    """Let these sails draw: each sheet trimmed to the apparent wind (`awa`, radians,
    else the deck's reading now) on `side` (the lee side as the deck reads it when None;
    a manoeuvre that knows the new tack names it, since the deck's reading lags as her
    head passes the wind)."""
    wind = ship.dyn.apparent_wind_angle if awa is None else awa
    for sl in sails:
        wanted = yard_trim.wanted_sheet_angle(sl.curve_class, wind)
        yard_trim.set_sheet_angle(ship, sl, wanted, side)
        sl.shivering = False


def full_and_by_apparent(ship: Ship, wind: Wind, way: float) -> float:
    """The apparent wind angle she will have on the close-hauled course she is coming to
    (`close_hauled_true_angle`) with `way` (m/s) on her: the wind a manoeuvre trims the
    sheets for before she has it (package 32e). The triangle of the true wind and the way
    she carried by the wind before the manoeuvre began (at "helm's a-lee", at "up helm"),
    since in stays she has next to none and the true wind's angle would have the sheets
    eased for a reach: the schooner and the brig were called tacked with their sails
    luffing and under a knot on them. Not the rig's luffing angle of the moment either,
    which reads the yards where they stand: squared, as the wind comes aft in a wear, it
    had the head sheets eased for a wind two points too broad, and the frigate griped up
    and lost her way coming to."""
    beta = close_hauled_true_angle(ship)
    w = max(wind.speed, 0.0)
    v = max(way, 0.0)
    return math.atan2(w * math.sin(beta), w * math.cos(beta) + v)


def shifted_sails(ship: Ship) -> list[Sail]:
    """The fore-and-aft sails set whose sheets are shifted over as she goes about and
    are neither head sails nor boom sails: the staysails abaft the fore mast and a
    schooner's loose-footed foresail, each with a sheet a side (package 32e; Lever
    1808, 'Tacking Expeditiously', p. 78: "all the Staysail Tacks and Sheets abaft the
    Fore Mast are let go, and the latter shifted over the Stays"; Luce 1884, ch. XXXIV,
    'To Wear': "when the wind is aft shift over the boom and head sheets")."""
    heads = {sl.id for sl in head_sails(ship)}
    booms = {sl.id for sl in boom_sails(ship)}
    return [
        sl
        for sl in ship.sails.values()
        if sl.is_set
        and sl.is_fore_and_aft
        and sl.id not in heads
        and sl.id not in booms
        and any(ln.side is not None for ln in ship.sheets_of(sl))
    ]


def shift_sheets_over(ship: Ship, new_lee: str, wind: Wind, way: float) -> None:
    """Shift every set fore-and-aft sail's sheet to the new tack's lee side, trimmed for
    the wind of the course she is coming to with the `way` (m/s) she had before: what a
    wear or a box-haul does as the wind comes aft, and a tack at "let go and haul"
    (package 32e)."""
    sails = head_sails(ship) + boom_sails(ship) + shifted_sails(ship)
    draw_sheets(ship, sails, new_lee, full_and_by_apparent(ship, wind, way))


def dipping_lugs(ship: Ship) -> list[Sail]:
    """The dipping lugs set (package 43b): a lugger's fore and main lugs, and a settee, the
    bilander's main (package 75), which the stern watch reads against its mast as it reads
    a lug (`orders.navigation.watch_the_stern`)."""
    return [
        sl
        for sl in ship.sails.values()
        if sl.cls == "lug" and sl.dipping and sl.is_set and ship.sheets_of(sl)
    ]


def lugger_lugs(ship: Ship) -> list[Sail]:
    """The dipping lugs set that are not settees: a lugger's fore and main lugs, which come
    down as she goes about and hove to (package 43b). For a ship with no settee, every
    dipping lug set, as `dipping_lugs` gives them (package 75;
    docs/design/Design-ShipsEngineExtensions.md §5.4)."""
    return [sl for sl in dipping_lugs(ship) if not sl.settee]


def settees(ship: Ship) -> list[Sail]:
    """The settees set (package 75; Ext §5.4): a bilander's main, a dipping lug worked in
    stays, in wearing and hove to as a ship's after sail is (`SetteeChange`), never on a
    lugger's paths."""
    return [sl for sl in dipping_lugs(ship) if sl.settee]


def settees_held(ship: Ship) -> set[str]:
    """The settees set, by id: held from the order by a manoeuvre that may change one round
    its mast (the tack, the wear, the box-haul and its kin, the fill away), so that no order of
    the settee's is begun while it may be changed (package 75, the lead's ruling (3)(iii) of
    2026-11-10, the smaller way). The runner reads an evolution's holds once, at the order
    (`Runner.start`), and the change's own ids, named once it begins, came too late: a furl
    ordered after a fill away began while its settee lay on deck to be dipped, and said it was
    furled on deck of a yard the dip had hoisted meanwhile (docs/dev/TuningNotes.md, "B2c and
    B3.3b, the review's mends"). A ship with no settee set holds nothing more."""
    return {sl.id for sl in settees(ship)}


def is_whole_lateen(sail: Sail) -> bool:
    """A whole lateen with a side to keep (package 90, A1a; docs/design/Design-Package90-Engine.md
    §2.3 item 1): a sail of class `lateen` carrying `dipping`, which the schema allows only on a
    lateen not cut at the mast. Its yard is slung on one side of its mast, as a dipping lug's is
    (`Sail.lug_side`), and on the weather side it draws with the lug's two-thirds
    (`physics.sails.against_the_mast`). The 64's and the 74's mizzen course and driver, lateens
    cut at the mast, are never one, and go about as a ship's mizen."""
    return sail.cls == "lateen" and bool(sail.dipping) and not sail.cut_at_mast


# A sail standing: set or going up, drawing or about to (`stands_apart`'s); one in its gear, furled,
# unbent or blown out stands not.
STANDING_STATES = (SailState.SET, SailState.LOOSED, SailState.SHEETED, SailState.GOOSE_WINGED)


def stands_apart(ship: Ship, sail: Sail) -> list[Sail]:
    """The sails that cannot stand on her mast with this one (the lead's nudge 90; Forfait 1788
    p. 124, the tartane's tréou and her great lateen): a lateen not cut at the mast and a square
    sail on the same mast whose foot comes down past the lateen's yard, so that the yard stands
    in its canvas. That square sail is the mast's course by the rule of yard levels, whose
    lateens these are (`Ship._find_yard_levels`: her file's great lateen carries no `dipping`);
    one whose foot is clear above the yard (her topsail) stands with it. Each of the other; []
    on a ship with no such lateen, as is every committed file but the two tartanes."""

    def great(sl: Sail) -> bool:
        return sl.cls == "lateen" and not sl.cut_at_mast

    def apart(lateen: Sail, square: Sail) -> bool:
        yard, sq_yard = ship.yard_of(lateen), ship.yard_of(square)
        if yard is None or sq_yard is None or ship.mast_of(yard) is not ship.mast_of(sq_yard):
            return False
        foot = ship.square_foot_m(square)
        return foot is not None and foot <= yard.height_m

    if great(sail):
        squares = [sl for sl in ship.sails.values() if sl.cls == "square"]
        return [sl for sl in squares if apart(sail, sl)]
    if sail.cls == "square":
        return [sl for sl in ship.sails.values() if great(sl) and apart(sl, sail)]
    return []


def set_apart(ship: Ship) -> list[tuple[Sail, list[Sail]]]:
    """Each sail of hers not standing that cannot stand with one standing on her mast
    (`stands_apart`), with those it cannot stand with: the tartane's tréou while her great lateen
    is set, which its own order sets in the lateen's place and no group sets (the owner's answer
    T-35a of 2026-12-05). [] on a ship with no such lateen, as is every committed file but the
    two tartanes."""
    out: list[tuple[Sail, list[Sail]]] = []
    for sail in ship.sails.values():
        if sail.wrecked or sail.state in STANDING_STATES:
            continue
        standing = [
            sl for sl in stands_apart(ship, sail) if sl.state in STANDING_STATES and not sl.wrecked
        ]
        if standing:
            out.append((sail, standing))
    return out


def whole_lateens(ship: Ship) -> list[Sail]:
    """The whole lateens set (`is_whole_lateen`), by the ship's order: what a manoeuvre may shift
    round its mast, the stern and bow watches read against its mast, and a heave-to finds no
    braced yard nor head sail beside (package 90, A1a)."""
    return [
        sl for sl in ship.sails.values() if is_whole_lateen(sl) and sl.is_set and ship.sheets_of(sl)
    ]


def lateens_held(ship: Ship) -> set[str]:
    """The whole lateens set, by id: held from the order by a manoeuvre that may shift one round
    its mast, as `settees_held` holds a settee, so that its shift by itself (`change_lateen`) and
    its other work wait for the manoeuvre (package 90, A1a; Design-Package90-Engine.md §2.3a, row
    2). A ship with none holds nothing more."""
    return {sl.id for sl in whole_lateens(ship)}


# The work a belay hands on (package 90; the lead's nudge 48, item 1): a `change_lateen` whose
# params carry, by sail id, the seconds still to come of each yard whose change was begun in a
# manoeuvre belayed, worked at no lighter a rate than the manoeuvre's own (`Script.handed_on`);
# begun by the runner without the preconditions of its beginning, the yards being in their gear
# already (`Runner._hand_on`), and without its first line, the belay's line saying it is in hand.
HANDED_ON = "handed_on"

# A whole lateen's yard shifted round its mast by itself (`change_lateen`; package 90, A1a): its
# seconds a metre of yard, before the weather and the hands. The lugger's dip by itself
# (`dip_lug.yaml`: 30, 60 and 60 s) for her 10.3-m main lug yard (`data/ships/lugger.yaml`), taken
# as a rate: JUDGEMENT, the lean put to the lead and not ruled (Design-Package90-Engine.md
# §2.4.4); in a manoeuvre the lead's 8.7 s a metre (A1b).
LATEEN_SHIFT_ALONE_S_PER_M = 14.6
# Its party: one able hand for each 2½ m of yard, and never fewer than four (the lead's ruling of
# 2026-11-18, nudge 18; JUDGEMENT): the settee's seven for 16 m.
LATEEN_YARD_M_A_HAND = 2.5
LATEEN_LEAST_PARTY = 4


def lateen_yard_m(ship: Ship, sail: Sail) -> float:
    """The length of a lateen's yard, metres (0 with none)."""
    yard = ship.yard_of(sail)
    return float(yard.length_m) if yard is not None else 0.0


def hands_to_give(ship: Ship) -> int | None:
    """The hands her company can put to a lateen's change: every hand fit to work on deck but
    the posts at the conn, never taken for all-hands work (the lead's ruling 11 of 2026-11-13);
    None for a ship with no company (a test's stub)."""
    crew = (getattr(ship, "extra", None) or {}).get("crew")
    if crew is None:
        return None
    from freesail.crew import hands  # local import: the crew's own rule
    from freesail.crew.model import Station

    return sum(
        1 for s in crew.sailors if hands.can_work(s, False) and s.station is not Station.QUARTERDECK
    )


def party_term(ship: Ship, party: int) -> float:
    """The party's numbers term for a lateen's change (`crew.hands.crew_factor`'s: wanted over
    got, never faster for more): the party over the hands her company can give, at least 1. The
    change is all hands' work, whose own term is the whole deck's (`crew_factor`), so the party's
    is taken here (package 90, A1a: the tartane's main, ten wanted of her eight, 10/8 of its
    seconds, Design-Package90-Engine.md §2.4.4)."""
    have = hands_to_give(ship)
    if have is None:
        return 1.0
    return max(1.0, party / max(have, 1))


def _how_it_went(ship: Ship, spar_id: str) -> str:
    """'shot away' or 'carried away': how a spar went, read from the strain's own line for it
    (`physics.strain._wreck_spar`'s `how`, which the spar does not keep), the ship's notes not yet
    drained first and then the log's last lines; 'carried away' where no line says."""
    notes = list(getattr(ship, "notes", None) or [])
    for _sev, kind, _text, subject, data in reversed(notes):
        if kind == "spar.carried_away" and subject == spar_id:
            return str((data or {}).get("how") or "carried away")
    world = _world_of(ship)
    log = getattr(world, "log", None)
    entries = log.all()[-400:] if log is not None else []
    for e in reversed(entries):
        if e.kind == "spar.carried_away" and getattr(e, "subject", None) == spar_id:
            return str((e.data or {}).get("how") or "carried away")
    return "carried away"


def lateen_shift_befallen(ship: Ship, sail: Sail) -> str | None:
    """What has befallen a whole lateen while its yard is being shifted round its mast, in words
    for the line that ends its shift, else None (package 90; the lead's nudges 46 and 48): blown
    out of its bolt-ropes; its yard or mast carried away or shot away, named where it went (the
    mast where the mast went, though its yard is wrecked with it); the halyard that peaks the yard
    parted, the yard come down and the sail hanging in its gear; or its sheet or tack parted, the
    sail hanging in its gear, which is not set with a sheet or a tack parted (as no sail is). The
    shift by itself (`ChangeLateenScript`) and the change in a manoeuvre (`LateenChange`) read it
    each tick and leave the sail as the casualty left it; before, each set it on the new side
    drawing."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    if sail.state is SailState.BLOWN_OUT:
        return "it blew out of the bolt-ropes while it was being shifted"
    gone = [sp for sp in ship.spar_chain(sail) if sp.wrecked or sp.sent_down]
    if gone:
        spar = gone[-1]  # the deepest spar gone: the mast where the mast went
        how = _how_it_went(ship, spar.id)
        return f"the {part_name(ship, spar.id)} was {how} while it was being shifted"
    if sail.wrecked:
        return "it was carried away while it was being shifted"
    halyard = ship.halyard_of(sail)
    if halyard is not None and halyard.state is LineState.PARTED:
        return (
            f"the {part_name(ship, halyard.id)} parted while it was being shifted; the yard came "
            "down and the sail hangs in its gear"
        )
    for ln in ship.lines_of(sail):
        if ln.cls in ("sheet", "tack") and ln.state is LineState.PARTED:
            return (
                f"the {part_name(ship, ln.id)} parted while it was being shifted; the sail hangs "
                f"in its gear, not set, till its {ln.cls} is rove afresh"
            )
    return None


def lateen_party(ship: Ship, sail: Sail) -> int:
    """The able hands to shift a whole lateen's yard round its mast: one for each
    `LATEEN_YARD_M_A_HAND` of yard, at least `LATEEN_LEAST_PARTY` (package 90; the lead's
    ruling)."""
    return max(LATEEN_LEAST_PARTY, math.ceil(lateen_yard_m(ship, sail) / LATEEN_YARD_M_A_HAND))


# Package 90's stage 0L (docs/design/Plan-Package90.md §5.2; Design-Package90-Engine.md §2.3
# item 3): the ship's practice for a whole lateen's yard in going about, kept on her as a plain
# dict of strings (`ship.extra["lateen_practice"]`, saved with her, as `COURSE_PENDING` is), for
# each occasion, in stays and in wearing, "shift" (the yard changed round its mast) or "leave"
# (left on the bad hand). "Shift" in both by default: the owner's "preferred" (question 3,
# 2026-11-18). Set by nothing yet; its orders (`leave the lateens in stays` and their kin), the
# tack's and the wear's reading of it and its row in the readings are the engine's step A1b.
LATEEN_PRACTICE = "lateen_practice"
LATEEN_PRACTICE_DEFAULT = (("stays", "shift"), ("wearing", "shift"))


def lateen_practice(ship: Ship) -> dict[str, str]:
    """The ship's practice for her whole lateens' yards in going about, by occasion ("stays",
    "wearing"): what `ship.extra["lateen_practice"]` keeps for each, else the default, "shift"
    in both (package 90's stage 0L). A fresh dict each time, so that changing it changes nothing
    kept. Nothing acts on it until the engine's step A1b."""
    kept = (getattr(ship, "extra", None) or {}).get(LATEEN_PRACTICE)
    if not isinstance(kept, dict):
        kept = {}
    return {occasion: kept.get(occasion, default) for occasion, default in LATEEN_PRACTICE_DEFAULT}


def lateens_alone(ship: Ship) -> bool:
    """A rig of whole lateens she carries with no head sail and no braced yard aboard, set or not
    (`has_whole_lateen`, `head_sails_carried`, `head_and_after_yards`): nothing to bring her to,
    so that `heave to` and `lie a-try` are refused in the lateens' words and name `scud`. Read from
    what she carries, not what is set (the lead's nudges 43, 46 and 290): before, a rig of whole
    lateens with none set, after `get under way` left her under none, was told "No head sail is set
    to haul to windward, nor a topsail to lay aback.", naming sails she never has. The xebec's;
    never the tartane with her jib or her topsail aboard, nor a boat or a schooner."""
    if not has_whole_lateen(ship):
        return False
    head, after = head_and_after_yards(ship)
    return not (head or after) and not head_sails_carried(ship)


def has_whole_lateen(ship: Ship) -> bool:
    """Whether the hull carries a whole lateen, set or not (package 90, A1b): the hull whose
    going-about orders take the clause ("and leave the lateens") and whose practice is ordered and
    read. Every other hull's answers are as they were."""
    return any(is_whole_lateen(sl) for sl in (getattr(ship, "sails", None) or {}).values())


def set_lateen_practice(ship: Ship, how: str, occasions: tuple[str, ...]) -> dict[str, str]:
    """The ship's practice set to `how` ("shift" or "leave") for each occasion named, the others
    kept, and kept on her as a plain dict of strings (package 90, A1b); the practice now."""
    practice = lateen_practice(ship)
    for occasion in occasions:
        practice[occasion] = how
    ship.extra[LATEEN_PRACTICE] = dict(practice)
    return practice


def lateen_practice_words(ship: Ship, practice: dict[str, str] | None = None) -> str:
    """The practice in words, as the reading gives it and the order answers it: 'the lateens left
    on the mast in stays, shifted in wearing', 'the lateens shifted in stays and in wearing'; the
    lateen by its name on a hull with one (package 90, A1b; Design-Package90-Engine.md §2.3
    item 3)."""
    practice = practice if practice is not None else lateen_practice(ship)
    lats = [sl for sl in ship.sails.values() if is_whole_lateen(sl)]
    them = names_of_sails(ship, lats) if len(lats) == 1 else "the lateens"
    said = {"shift": "shifted", "leave": "left on the mast"}
    stays = said.get(practice.get("stays", "shift"), "shifted")
    wearing = said.get(practice.get("wearing", "shift"), "shifted")
    if stays == wearing:
        return f"{them} {stays} in stays and in wearing"
    return f"{them} {stays} in stays, {wearing} in wearing"


# The settee's lines (package 75; Ext §5.5-§5.6), in the singular for one settee: hoisted on
# the new lee in stays, and in wearing once the wind is past the stern.
SETTEE_DIPPED_WORDS = "Dipped the {sail}; hoisted on the {side} side, to leeward of {mast}."
SETTEE_WORE_WORDS = (
    "Hoisted the {sail} on the {side} side, to leeward of {mast}; the wind is past the stern."
)
# The settee's change in a manoeuvre, seconds before the weather and the hands, when the
# manoeuvre's file gives no `settee_dip_s` (none does: `tests/test_catalogue.py` pins the tack's
# and the wear's timings whole): the lugger's 90 s in a manoeuvre (`dip_s`) lengthened for a
# yard of 15-17 m against her 10.3 m (judgement; Ext §5.5, E16).
SETTEE_DIP_S = 120.0

# The tack's "mainsail haul" a point on the bow while she keeps this share of the way she had at
# "helm's a-lee"; under it, with the wind ahead (`TackScript._time_to_haul`). Read only for a ship
# whose file says she is slack in stays (`ShipSpec.slack_in_stays`; the lead's ruling of
# 2026-11-27); every other ship is hauled at the point.
# JUDGEMENT, its ground the fleet's measure at the point (docs/design/Report-Package125.md §2):
# every committed square-rigger keeps 0.48 to 0.58 of her way there and comes round; the light
# corvette measured for the ships' package keeps 0.25 to 0.37, and hauled at the point her swung
# after yards turn her back in a fresh breeze. Two fifths stands between them; 0.33 and 0.35 were
# measured and do not serve (the report's §2.3).
HAUL_WAY_FRACTION = 0.4
# "With the wind ahead": her head within half a degree of the true wind, JUDGEMENT (the probe's
# reading of Luce's words; a quarter and half a point were measured and gave no better).
WIND_AHEAD_RAD = math.radians(0.5)


class SetteeChange:
    """A settee changed round its mast in a manoeuvre (package 75; Ext §5.5-§5.6): its yard
    lowered right down on deck (`Sail.yard_lowered`), passed round abaft the mast with the tack
    shifted to the new weather bow, and hoisted again on the new lee side, which takes the hands
    `seconds` by the crew's factor. Röding sets the bilander's great sail among the sails that in
    going about are first lowered and then shifted round (1794 vol. II col. 581; D1(a)). When it
    is lowered and hoisted is the manoeuvre's: in stays, as a ship's mizen is changed, last, once
    the head yards are swung (D3(b): Bourdé 1765 p. 87, Steel 1794 vol. II p. 316, Boteler
    p. 163, carried over by judgement); in wearing, lowered as she bears up and hoisted once the
    wind is past the stern (D46(d) rule 4: Steel 1794 vol. II pp. 321-322, carried over by
    judgement), which `advance`'s `may_hoist` holds it for. A ship with no settee set has
    nothing here and is done at once; the lugger's lugs are `LugDip`'s."""

    def __init__(self, ship: Ship):
        self.ship = ship
        self.ids = [sl.id for sl in settees(ship)]
        self.side: str | None = None
        self.left_s = 0.0
        self.lowered = False
        self.done = not self.ids
        self.hoisted_words = ""  # the line said when it is hoisted, the manoeuvre's

    def _sails(self) -> list[Sail]:
        return [self.ship.sails[i] for i in self.ids if not self.ship.sails[i].wrecked]

    def names(self) -> str:
        """'mainsail', the settee by its name for the log (one settee: the singular)."""
        return names_of_sails(self.ship, self._sails()).replace("the ", "", 1)

    def masts(self) -> str:
        return "the mast" if len(self._sails()) <= 1 else "the masts"

    def lower(self) -> str:
        """Lower the yards right down on deck; the order's words ("" with none)."""
        if not self.ids or self.lowered:
            return ""
        self.lowered = True
        for sl in self._sails():
            sl.state = SailState.IN_THE_GEAR
            sl.yard_lowered = True
        return f"lower the {self.names()}"

    def change(self, side: str, seconds: float, words: str = "") -> None:
        """Pass the yards round to `side` and hoist again there, over `seconds`: lowered
        first if they are not down yet; `words`, the line said at the hoist (`{sail}` the
        name, `{side}` the side, `{mast}` the mast)."""
        if not self.ids:
            return
        if not self.lowered:
            # only a settee still set is changed (one taken in meanwhile is left in its gear)
            self.ids = [i for i in self.ids if self.ship.sails[i].is_set]
            if not self.ids:
                self.done = True
                return
        self.lower()
        self.side = side
        self.left_s = max(seconds, 0.0)
        self.done = False
        self.hoisted_words = words

    def advance(
        self, dt: float, factor: float, awa: float | None = None, may_hoist: bool = True
    ) -> bool:
        """The change's work; when its time is done and `may_hoist`, the settees are hoisted
        on their side with their sheets drawn for `awa` (the deck's reading when None), as
        `LugDip.advance` draws the lugs'. Returns whether done."""
        if self.done or self.side is None:
            return self.done
        self.left_s -= dt / max(factor, 1e-6)
        if self.left_s > 0.0 or not may_hoist:
            return False
        hoisted = [sl for sl in self._sails() if sl.yard_lowered]
        for sl in hoisted:
            sl.state = SailState.SET
            sl.lug_side = self.side
            sl.yard_lowered = False
        if hoisted:
            draw_sheets(self.ship, hoisted, None, awa)
            for sl in hoisted:
                for ln in self.ship.sheets_of(sl):
                    ln.held_side = None  # its single sheet lies to leeward of the wind
            words = self.hoisted_words or SETTEE_DIPPED_WORDS
            self.ship.note(
                "routine",
                "evolution.step",
                fill(words, {"sail": self.names(), "side": self.side, "mast": self.masts()}),
                self.ship.name,
            )
        self.done = True
        return True


class LugDip:
    """The dipping lugs of a manoeuvre through the wind (package 43b; the proposal's
    §4.4): lowered right down as she goes about, the yards passed round the masts and the
    tacks shifted, and hoisted again on the new lee side, which takes the hands `seconds`
    and is not instant ("il faut, quand on vire de bord, amener tout-à-fait la vergue,
    démarrer la drisse, changer la voile de côté pour la hisser ensuite", Forfait 1788 p. 6;
    "When this is often repeated, they loose ground in stays", Steel 1794 vol. I, LUGGER).
    While they are down she goes about on her way, her jibs and her mizen ("le Bâtiment
    seroit forcé de virer sur son aire ... sans l'addition des focs & du tapecul", Forfait
    p. 53). A vessel with no dipping lug set has nothing here and is done at once. A settee
    is never among them (`lugger_lugs`, package 75): it is changed by `SetteeChange`."""

    def __init__(self, ship: Ship):
        self.ship = ship
        self.ids = [sl.id for sl in lugger_lugs(ship)]
        self.side: str | None = None
        self.left_s = 0.0
        self.lowered = False
        self.done = not self.ids

    def _lugs(self) -> list[Sail]:
        return [self.ship.sails[i] for i in self.ids if not self.ship.sails[i].wrecked]

    def names(self) -> str:
        return names_of_sails(self.ship, self._lugs()).replace("the ", "", 1)

    def lower(self) -> str:
        """Lower the lugs right down; the order's words ("" with none)."""
        if not self.ids or self.lowered:
            return ""
        self.lowered = True
        for sl in self._lugs():
            sl.state = SailState.IN_THE_GEAR
        return f"lower the {self.names()}"

    def dip(self, side: str, seconds: float) -> None:
        """Pass the yards round to `side` and hoist again there, over `seconds`."""
        if not self.ids:
            return
        self.lower()
        self.side = side
        self.left_s = max(seconds, 0.0)
        self.done = False

    def advance(self, dt: float, factor: float, awa: float | None = None) -> bool:
        """The dip's work; when it is done the lugs are hoisted on their side with their
        sheets drawn for `awa` (the deck's reading when None). Returns whether done."""
        if self.done or self.side is None:
            return self.done
        self.left_s -= dt / max(factor, 1e-6)
        if self.left_s > 0.0:
            return False
        lugs = [sl for sl in self._lugs() if sl.state is SailState.IN_THE_GEAR]
        for sl in lugs:
            sl.state = SailState.SET
            sl.lug_side = self.side
        if lugs:
            draw_sheets(self.ship, lugs, None, awa)
            for sl in lugs:
                for ln in self.ship.sheets_of(sl):
                    ln.held_side = None  # a lug's single sheet lies to leeward of the wind
            self.ship.note(
                "routine",
                "evolution.step",
                f"Dipped the {self.names()}; hoisted on the {self.side} side, to leeward of "
                "the masts.",
                self.ship.name,
            )
        self.done = True
        return True


# A whole lateen's yard shifted round its mast in a manoeuvre (package 90, A1b): the lead's
# ruling of 2026-11-18 (nudge 18), the lugger's own rate, her 90 s in a manoeuvre (`dip_s`) for
# her 10.3-m main lug yard, 8.7 s a metre of yard; the same in stays and in the wear; JUDGEMENT.
LATEEN_CHANGE_S_PER_M = 8.7


def lateen_change_s_per_m() -> float:
    """The change's seconds a metre of yard in a manoeuvre, from the change's own file
    (data/evolutions/change_lateen.yaml, `timing: in_a_manoeuvre_s_per_m`;
    Design-Package90-Engine.md §2.3 item 4), so that `tack.yaml`'s and `wear.yaml`'s timings,
    which `tests/test_catalogue.py` pins whole, do not move; `LATEEN_CHANGE_S_PER_M` where it
    gives none."""
    from freesail.evolutions import registry  # local import: the registry reads the files

    evo = registry.get("change_lateen")
    timing = evo.timing if evo is not None else {}
    return float(timing.get("in_a_manoeuvre_s_per_m", LATEEN_CHANGE_S_PER_M))


# A rig of whole lateens has paid off from her tack when her head is this near full and by on
# the new board (package 90, A1b; Design-Package90-Engine.md §2.3 item 5, §2.2a's measure of the
# mizen eased; JUDGEMENT): the tack's steady timeout ends her tack only then, or a further
# `stays_timeout_s` after it, the line then saying how she lies.
LATEEN_PAID_OFF_DEG = 10.0


def part_name_of(ship: Ship, part_id: str | Sail) -> str:
    """A part's name for the log ('mizen'), the runner's (a local import, to avoid a cycle)."""
    from freesail.evolutions.runner import part_name

    return part_name(ship, part_id if isinstance(part_id, str) else part_id.id)


def lateen_plan(ship: Ship, params: dict[str, Any], occasion: str) -> dict[str, list[str]]:
    """Which whole lateens set a going about shifts round their masts and which it leaves on the
    bad hand (package 90, A1b; Design-Package90-Engine.md §2.3 items 2-3): by the order's clause
    (`params["lateens"]`: "shift" or "leave" for a sail by its id, or for them all under "all"),
    else by the ship's practice for the occasion ("stays" or "wearing": `lateen_practice`,
    "shift" in both by default). {"shift": [...], "leave": [...]}, by the ship's order."""
    practice = lateen_practice(ship).get(occasion, "shift")
    clause = params.get("lateens") if isinstance(params.get("lateens"), dict) else {}
    plan: dict[str, list[str]] = {"shift": [], "leave": []}
    for sl in whole_lateens(ship):
        how = clause.get(sl.id, clause.get("all", practice))
        plan["leave" if how == "leave" else "shift"].append(sl.id)
    return plan


def lateen_plan_words(
    ship: Ship,
    plan: dict[str, list[str]],
    occasion: str,
    params: dict[str, Any] | None = None,
) -> str:
    """'; the lateens to be shifted in stays', '; the lateens left on the mast', or each named
    where some are shifted and some left; "" with none (package 90, A1b: the log says which).
    "The lateens" only of every whole lateen she carries: two of her three are named (the lead's
    nudge 46, item 7). A lateen the order's clause names that is not set (`params["lateens"]`)
    is said, "the mizen is not set and is let be", where before the clause was dropped without
    a word; so where she has none set at all (`plan` empty)."""
    shift, leave = plan.get("shift") or [], plan.get("leave") or []
    clause = (params or {}).get("lateens")
    clause = clause if isinstance(clause, dict) else {}
    planned = set(shift) | set(leave)
    carried = {sl.id for sl in ship.sails.values() if is_whole_lateen(sl)}
    unset = {
        how: [i for i, h in clause.items() if h == how and i in ship.sails and i not in planned]
        for how in ("shift", "leave")
    }
    if "all" in clause:
        # "the lateens" said: each she carries that is not set and not named by itself
        named_ids = set(unset["shift"]) | set(unset["leave"]) | set(clause)
        rest = [i for i in ship.sails if i in carried and i not in planned and i not in named_ids]
        unset[clause["all"] if clause["all"] in unset else "shift"] += rest
    if not shift and not leave and not unset["shift"] and not unset["leave"]:
        return ""
    when = "in stays" if occasion == "stays" else "with the wind aft"

    def named(ids: list[str]) -> str:
        if len(ids) > 1 and set(ids) == carried:
            return "the lateens"
        return names_of_sails(ship, [ship.sails[i] for i in ids])

    said = []
    if shift:
        said.append(f"{named(shift)} to be shifted {when}")
    if leave:
        said.append(f"{named(leave)} left on {'the mast' if len(leave) == 1 else 'their masts'}")
    out = "; " + ", ".join(said) if said else ""
    ids = unset["leave"] + unset["shift"]
    if ids:
        # the lead's nudge 48, item 5: in a seaman's words, whatever the clause said of it
        be = "is" if len(ids) == 1 else "are"
        out += f"; {named(ids)} {be} not set and {be} let be"
    return out


def lateens_on_their_masts(ship: Ship) -> list[Sail]:
    """The whole lateens set whose yards hang on the weather side of their masts as the deck reads
    the wind, on the bad hand (package 90): what a going about's last line names, and what the
    rules captain shifts after a board on it (A1c)."""
    lee = "larboard" if ship.dyn.apparent_wind_angle >= 0.0 else "starboard"
    return [sl for sl in whole_lateens(ship) if sl.lug_side not in (None, lee)]


# A take-in of a whole lateen held aback in a strong wind waits (package 90, A1d; Forfait 1788
# p. 119: aback, the canvas wraps the mast so that the yard cannot be lowered): over the wind
# `orders.navigation.LATEEN_TACK_KN`, read as `put her about` reads it; JUDGEMENT on the words.
LATEEN_ABACK_WAITS_WORDS = (
    "The {sail} is aback against the mast; it will not come in till she pays off."
)


def lateen_aback(ship: Ship, sail: Sail) -> bool:
    """A whole lateen set and held aback, its sheet holding its cloth on the weather side of its
    mast with the wind come round ahead onto it (package 90, A1d)."""
    return (
        is_whole_lateen(sail)
        and sail.is_set
        and bool(ship.sheets_of(sail))
        and yard_trim.read_sheet(ship, sail).held_to_windward
    )


# The orders whose first work on a set whole lateen is to brail it up to its yard, as a take-in
# is (`data/evolutions/take_in_lateen.yaml`, `furl_lateen.yaml`'s first step): held aback, each
# waits as a take-in does (the lead's nudge 60, item 2: `furl the mainsail` said "Hands to furl
# the mainsail" at once and the sail stayed set, 136 s with no word of a wait).
LATEEN_BRAILED_FIRST_VERBS = frozenset({"take_in", "furl"})


def lateen_take_in_waits(ship: Ship, evo_verb: str, subject: Any) -> bool:
    """Whether a take-in of this subject waits, or a furl, which brails it up first: a whole lateen
    set and held aback while the mean true wind is over `LATEEN_TACK_KN` (package 90, A1d); it
    goes on when it fills or is drawn over."""
    if (
        evo_verb not in LATEEN_BRAILED_FIRST_VERBS
        or not isinstance(subject, Sail)
        or not lateen_aback(ship, subject)
    ):
        return False
    from freesail.orders.navigation import LATEEN_TACK_KN, mean_true_wind_kn  # no cycle at load

    kn = mean_true_wind_kn(ship)
    return kn is not None and kn > LATEEN_TACK_KN


def lateens_drawn_words(ship: Ship, sails: list[Sail]) -> str:
    """'draw the mainsail on the mast', 'draw the lateens on their masts' (package 90, A1d;
    JUDGEMENT on the words): the lateens left on their masts drawn over at "let go and haul"."""
    if len(sails) == len(whole_lateens(ship)) and len(sails) > 1:
        return "draw the lateens on their masts"
    one = len(sails) == 1
    return f"draw {names_of_sails(ship, sails)} on {'the mast' if one else 'their masts'}"


def lateens_on_the_mast_words(ship: Ship) -> str:
    """', the mainsail on the mast' (', the lateens on their masts'): the whole lateens set that
    end a manoeuvre on the weather side of their masts, for its last line (package 90, A1b); ""
    with none, so that no other ship's line moves."""
    on = lateens_on_their_masts(ship)
    if not on:
        return ""
    if len(on) == 1:
        return f", {names_of_sails(ship, on)} on the mast"
    if len(on) == len(whole_lateens(ship)):
        return ", the lateens on their masts"
    return f", {names_of_sails(ship, on)} on their masts"


def aft_lateen(ship: Ship) -> Sail | None:
    """The whole lateen set on her aftermost mast, with a mast before it: the mizen worked as a
    ship's mizen in going about, hauled aft at helm's a-lee, eased at "up helm" (package 90, A1b;
    Design-Package90-Engine.md §2.3 item 5); None with none."""
    lats = [sl for sl in whole_lateens(ship) if ship.mast_of(sl) is not None]
    if not lats:
        return None
    sl = min(lats, key=lambda s: ship.mast_of(s).x_m)
    mast = ship.mast_of(sl)
    before = any(
        sp.cls == "mast" and not sp.wrecked and sp.x_m > mast.x_m for sp in ship.spars.values()
    )
    return sl if before else None


def fore_lateen_before_square(ship: Ship) -> Sail | None:
    """A whole lateen set on her foremost mast where a mast abaft it carries braced yards (the
    polacre's fore before her square main): eased with the head sheets at helm's a-lee and drawn
    at "let go and haul" (package 90, A1b; Pol-D §5.3 item 1); None with none."""
    lats = [sl for sl in whole_lateens(ship) if ship.mast_of(sl) is not None]
    with_yards = _masts_with_yards(ship)
    if not lats or not with_yards:
        return None
    sl = max(lats, key=lambda s: ship.mast_of(s).x_m)
    mast = ship.mast_of(sl)
    if any(m.x_m < mast.x_m for m in with_yards) and all(
        sp.x_m <= mast.x_m for sp in ship.spars.values() if sp.cls == "mast" and not sp.wrecked
    ):
        return sl
    return None


class LateenChange:
    """Whole lateens shifted round their masts in a manoeuvre (package 90, A1b; the lead's ruling
    of 2026-11-18; Design-Package90-Engine.md §2.3 item 2, §2.3a, §2.4.4): each yard peaked up and
    its car passed round abaft its mast (ruled), never lowered, the sail drawing nothing while it
    is shifted, then set on the new lee with its single sheet drawn. Each yard's seconds are its
    length at `LATEEN_CHANGE_S_PER_M` by the manoeuvre's factor, and its party one able hand for
    each `LATEEN_YARD_M_A_HAND` of yard, at least `LATEEN_LEAST_PARTY` (`lateen_party`), drawn from
    the hands the manoeuvre has called (`hands_to_give`): together where they serve every yard,
    the change done when the longest is; one after another, **the main first** (the longest yard
    first), where they do not, each by its party's numbers term over them (`party_term`), a
    lateen waiting its turn drawing where it lies. `SetteeChange` has one timer and counts no
    hands. Built only when a lateen is to be shifted; a checkpoint taken meanwhile holds it (carried
    fault 204). A lateen taken in or carried away meanwhile is let be."""

    def __init__(self, ship: Ship, ids: list[str], side: str):
        self.ship = ship
        sails = [ship.sails[i] for i in ids if i in ship.sails]
        self.ids = [sl.id for sl in sorted(sails, key=lambda sl: -lateen_yard_m(ship, sl))]
        self.side = side
        self.left: dict[str, float] = {}
        self.active: list[str] = []
        self.queue: list[str] = []
        self.done = not self.ids
        self.factor = 1.0  # the manoeuvre's last factor: no yard handed on works lighter
        self.handed: dict[str, float] = {}  # belayed: the yards handed on, their seconds
        self.waited = False  # her wear's line said, that it waits on these (`waiting_words`)

    def _name(self, ids: list[str]) -> str:
        return names_of_sails(self.ship, [self.ship.sails[i] for i in ids])

    def _words(self, ids: list[str]) -> str:
        if len(ids) == 1:
            return (
                f"Shift {self._name(ids)}: ease the parrel, cast off the runners, peak up the "
                "yard and pass the car round."
            )
        return (
            f"Shift {self._name(ids)}: ease the parrels, cast off the runners, peak up the yards "
            "and pass the cars round."
        )

    def begin(self, seconds_per_m: float = LATEEN_CHANGE_S_PER_M) -> str:
        """Begin the change: together where the hands serve every yard, else the longest yard
        first; returns the first line ("" with nothing to shift)."""
        self.ids = [i for i in self.ids if self.ship.sails[i].is_set]
        if not self.ids:
            self.done = True
            return ""
        parties = {i: lateen_party(self.ship, self.ship.sails[i]) for i in self.ids}
        have = hands_to_give(self.ship)
        together = have is None or sum(parties.values()) <= have
        for i in self.ids:
            seconds = lateen_yard_m(self.ship, self.ship.sails[i]) * seconds_per_m
            term = 1.0 if together else party_term(self.ship, parties[i])
            self.left[i] = max(seconds * term, 0.0)
        if together:
            self.active, self.queue = list(self.ids), []
        else:
            self.active, self.queue = self.ids[:1], self.ids[1:]
        for i in self.active:
            self.ship.sails[i].state = SailState.IN_THE_GEAR
        self.done = False
        return self._words(self.active)

    def waiting_words(self) -> str:
        """The lateens still to be shifted, for the line of a manoeuvre that waits on them alone
        (the owner's answer T-35b): "the mainsail and the mizen are shifted, the mainsail first"
        where they are shifted one after another, "the mizen is shifted" where one is left."""
        ids = self.active + self.queue
        are = "is" if len(ids) == 1 else "are"
        first = f", {self._name(self.active)} first" if self.queue else ""
        return f"{self._name(ids)} {are} shifted{first}"

    def left_s(self) -> float:
        """The seconds still to come, before the weather and the hands."""
        active = max((self.left.get(i, 0.0) for i in self.active), default=0.0)
        return max(active, 0.0) + sum(self.left.get(i, 0.0) for i in self.queue)

    def advance(self, dt: float, factor: float, awa: float | None = None) -> bool:
        """The change's work; each yard done is set on its side with its sheet drawn for `awa`
        (the deck's reading when None), and the next begun. Returns whether all are done."""
        if self.done:
            return True
        self.factor = max(factor, 1.0)
        for i in list(self.active):
            sl = self.ship.sails[i]
            befallen = lateen_shift_befallen(self.ship, sl)
            if befallen is not None:
                # blown out, its yard or mast carried away, or its halyard parted while it was
                # being shifted: let be as the casualty left it, and said (the lead's nudge 46,
                # item 1: a parted halyard ended "Shifted the mainsail" and set)
                self.active.remove(i)
                self.ship.note(
                    "notable",
                    "evolution.step",
                    f"Could not shift {self._name([i])}: {befallen}.",
                    self.ship.name,
                )
                continue
            if sl.wrecked or sl.state is not SailState.IN_THE_GEAR:
                self.active.remove(i)  # taken in, set by hand, or carried away: let be
                continue
            self.left[i] -= dt / max(factor, 1e-6)
            if self.left[i] > 0.0:
                continue
            self.active.remove(i)
            sl.state = SailState.SET
            sl.lug_side = self.side
            draw_sheets(self.ship, [sl], None, awa)
            for ln in self.ship.sheets_of(sl):
                ln.held_side = None  # its single sheet lies to leeward of the wind
            self.ship.note(
                "routine",
                "evolution.step",
                f"Shifted {self._name([i])}; it stands to leeward of the mast.",
                self.ship.name,
            )
        if not self.active and self.queue:
            nxt = self.queue.pop(0)
            sl = self.ship.sails[nxt]
            if sl.is_set and not sl.wrecked:
                sl.state = SailState.IN_THE_GEAR
                self.active = [nxt]
                self.ship.note("routine", "evolution.step", self._words([nxt]), self.ship.name)
        if not self.active and not self.queue:
            self.done = True
        return self.done

    def _begun(self) -> list[str]:
        """The yards whose change is in hand: peaked up and passed round, in their gear, nothing
        befallen them."""
        return [
            i
            for i in self.active
            if self.ship.sails[i].state is SailState.IN_THE_GEAR
            and not self.ship.sails[i].wrecked
            and lateen_shift_befallen(self.ship, self.ship.sails[i]) is None
        ]

    def _waiting(self) -> list[str]:
        """The yards waiting their turn, still set on their masts."""
        return [i for i in self.queue if self.ship.sails[i].is_set]

    def belay_words(self) -> str:
        """How a belay of the manoeuvre leaves the change, in words for its line (package 90; the
        lead's nudges 46 and 48): 'the mainsail, its change begun, still being shifted round to the
        larboard side; the foresail and the mizen left on their masts, not yet shifted'; "" with
        nothing in hand. Hands do not walk away from a yard peaked half round its mast: a yard
        whose change is begun is finished in its time, the work handed on (`belay`), and a yard
        not yet begun is left on its mast."""
        if self.done:
            return ""
        begun, waiting = self._begun(), self._waiting()
        said = []
        if begun:
            its = "its" if len(begun) == 1 else "their"
            said.append(
                f"{self._name(begun)}, {its} change begun, still being shifted round to the "
                f"{self.side} side"
            )
        if waiting:
            mast = "its mast" if len(waiting) == 1 else "their masts"
            said.append(f"{self._name(waiting)} left on {mast}, not yet shifted")
        return "; ".join(said)

    def belay(self) -> None:
        """The manoeuvre belayed (the lead's nudge 48, item 1: a yard begun is finished in its
        time): each yard whose change is begun is kept in its gear and handed on
        (`handed`: its seconds still to come, before the weather and the hands), for the runner
        to carry on as work in hand at no lighter a rate (`Script.handed_on`, `Runner._hand_on`);
        each waiting its turn is
        left set where it hangs; the change done (`belay_words` says which). Before, the yards
        begun were set on the new side at the belay, in one tick."""
        if self.done:
            return
        self.handed = {i: max(self.left.get(i, 0.0), 0.0) for i in self._begun()}
        self.active, self.queue = [], []
        self.done = True


def lateens_shifting(ship: Ship) -> set[str]:
    """The whole lateens whose change round the mast is in hand now, by sail id: peaked up and
    passed round in their gear, in a manoeuvre's change (`LateenChange`, held on its script as
    `lateen_change`), in a shift by itself, or handed on by a belay (`ChangeLateenScript`);
    not one waiting its turn, drawing where it lies, nor one left in its gear by a belay of its
    shift by itself, nor one whose work waits or lies held (`Runner._hold`, its hands let go:
    the lead's nudge 105, item 3). Read by the served snapshot (package 90, the lead's nudge 88,
    item 2: each yard was served only `in_the_gear` while it was shifted, as a lateen brailed up
    is). No state is kept for it: the mark is the work in hand, so no checkpoint holds more."""
    runner = ship.extra.get("evolutions") if isinstance(ship.extra, dict) else None
    out: set[str] = set()
    for inst in getattr(runner, "instances", None) or ():
        script = inst.script
        held = inst.waiting or getattr(inst, "paused", False)  # waiting, or lying held, hands gone
        if held or script is None or script.status != "running":
            continue
        change = getattr(script, "lateen_change", None)
        if isinstance(change, LateenChange) and not change.done:
            out.update(change._begun())
        if isinstance(script, ChangeLateenScript) and script.phase == "shift":
            ids = list(script.handed) if script.handed is not None else [script.sail_id]
            for i in ids:
                sl = ship.sails.get(i) if i else None
                if sl is not None and sl.state is SailState.IN_THE_GEAR and not sl.wrecked:
                    out.add(sl.id)
    return out


def innermost_head_sail(ship: Ship, standing: bool = False) -> Sail | None:
    """The head sail nearest the mast (the fore staysail, or the jib if it is alone): the
    sheet a fore-and-after hauls to windward to heave to (Luce 1884, ch. XXXIV). With
    `standing`, of those that are set and not being handed (package 37k)."""
    heads = head_sails(ship)
    if standing:
        heads = [sl for sl in heads if not being_handed(ship, sl)]
    return min(heads, key=lambda sl: sl.x_m) if heads else None


# The evolutions that take a sail in, furl it or unbend it: a sail they are at, in hand
# or waiting for hands, is not one a heave-to lays aback (package 37k).
HANDING_EVOLUTIONS = frozenset(
    {
        "take_in_square",
        "take_in_gaff",
        "take_in_jibheaded",
        "take_in_studding",
        "take_in_lateen",  # package 75: the mizen course brailed up, or furled on its yard
        "take_in_settee",  # package 75: a settee clewed up aloft, or furled on its yard
        "furl_square",
        "furl_gaff",
        "furl_jibheaded",
        "furl_lateen",
        "furl_settee",
        "unbend_sail",
        "shift_sail",
    }
)


def being_handed(ship: Ship, sail: Sail) -> bool:
    """Whether the hands are at taking this sail in, furling or unbending it, or have the
    order to (package 37k; the review's G7, game 10: the officer was hauling down the
    cutter's foresail at the pilot's hail while the captain hove her to; the heave-to
    backed that same foresail, said "Hove to", and she filled within a minute when it
    came down)."""
    runner = ship.extra.get("evolutions")
    for inst in getattr(runner, "instances", None) or ():
        if inst.evo.id in HANDING_EVOLUTIONS and sail.id in (
            inst.subject_id,
            inst.params.get("sail"),
        ):
            return True
    return False


def standing_sail_on(ship: Ship, yards: list[Spar]) -> Sail | None:
    """The first sail on these yards that a heave-to can lay to the mast: set, not being
    handed, and not a course (the heave-to hauls the courses up); or None."""
    courses = {sl.id for sl in lowest_square_sails(ship)}
    for y in yards:
        sail = ship.sail_of(y)
        if (
            sail is not None
            and sail.is_set
            and sail.id not in courses
            and not being_handed(ship, sail)
        ):
            return sail
    return None


def working_yards(ship: Ship) -> list[Spar]:
    """Every yard that can be braced: a braced yard (`Spar.is_yard`: not a lug's, which has
    no braces, package 43b), not wrecked, not sent down."""
    return [s for s in ship.spars.values() if s.is_yard and not s.wrecked and not s.sent_down]


def _masts_with_yards(ship: Ship) -> list[Spar]:
    """The masts that carry braced yards: never the bowsprit, though the spritsail yard and
    the sprit-topsail yard are crossed under it (`Ship.under_bowsprit`; package 75,
    docs/design/Design-ShipsEngineExtensions.md §4.2); nor a schooner's mast, an after mast
    whose yards are all above its lower mast (`Ship.on_schooner_mast`; package 75, B3.4, the
    lead's ruling on docs/design/Design-Ship-PrinceDeNeufchatel.md §12.2a: "an after mast with
    yards and no yard on its lower mast handles as a fore-and-after's mast"). So the
    hermaphrodite brig, a brig's fore and a schooner's main (Cobb 1841 vol. I p. 38), and a
    topsail schooner with a square main topsail have the fore alone, and are handled as
    fore-and-afters; their main's yards are still braced (`working_yards`) and are her after
    yards (`head_and_after_yards`), with every fore yard shot away too (the lead's ruling 3
    of 2026-11-06)."""
    return _masts_of(ship, working_yards(ship))


def _masts_of(ship: Ship, yards: list[Spar]) -> list[Spar]:
    """The masts these braced yards are on, by `_masts_with_yards`' rule (never the bowsprit, nor
    a schooner's mast)."""
    masts: list[Spar] = []
    for y in yards:
        if ship.under_bowsprit(y) or ship.on_schooner_mast(y):
            continue
        m = ship.mast_of(y)
        if m is not None and m not in masts:
            masts.append(m)
    return masts


def masts_with_yards_as_built(ship: Ship) -> list[Spar]:
    """`_masts_with_yards` read from every braced yard as filed, wrecked or sent down or not, as
    `_split_as_built` reads hers: a brig with every fore yard shot away has two still, and is a
    square-rigged ship (the reader's finding 4 on the words' hash, fault 94's line)."""
    return _masts_of(ship, [s for s in ship.spars.values() if s.is_yard])


def head_and_after_yards(ship: Ship) -> tuple[list[Spar], list[Spar]]:
    """Split the yards into the head yards (on the foremost mast that carries
    yards) and the after yards (all the rest). A ship whose yards are all on
    one mast, like a topsail schooner, has head yards only. The yards under the
    bowsprit are head yards, swung with the fore yards and never with the after
    yards (package 75; Ext §4.2, §4.3). A schooner's main with yards above its lower
    mast (`Ship.on_schooner_mast`, package 75, B3.4) is no mast that carries yards here,
    but its yards are among the rest: they are her after yards, swung at "mainsail haul"
    in the tack's short after swing (`TackScript._after_swing_s`, the lead's ruling 1 of
    2026-11-06) and braced up full hove to (the *Neufchatel*'s design, §12.2 item 5). With
    every fore yard shot away no mast carries yards here, and her main's working yards are
    her after yards still, with no head yards: the lead's ruling 3 of 2026-11-06, "they are
    abaft her fore and are swung as after yards while she had a working fore yard; nothing
    changes in their handling but that they are no longer left standing" (before it they
    were in neither list, and the tack and the wear left them as they stood: B3.4). With
    no mast carrying yards, any other yard is in neither list, as before."""
    masts = _masts_with_yards(ship)
    if not masts:
        return [], [y for y in working_yards(ship) if ship.on_schooner_mast(y)]
    foremost = max(masts, key=lambda m: m.x_m)
    yards = working_yards(ship)
    head = [y for y in yards if ship.mast_of(y) is foremost or ship.under_bowsprit(y)]
    after = [y for y in yards if ship.mast_of(y) is not foremost and not ship.under_bowsprit(y)]
    return head, after


# Package 90, A2: the words of a rig with no yards, mended at their cause. A line that names a
# braced yard, or its braces, is said only where she works them, read from the yards the
# evolution swings (`head_and_after_yards`), for every rig: a lugger's and a boat's lug yards are
# no braced yards (`Spar.is_yard`), and the cutter, the smack and the two schooners have head
# yards and no after yards. Before it a lugger worn was told to brace in her after yards and was
# braced up, hove to she manned the after braces, and the cutter box-hauled braced up after
# yards she has not, whatever the rig. A2's second pass (the lead's nudge 34): on a rig without
# after yards the words follow the square sails set, not the yards crossed (the smack under her
# mainsail, fore staysail and jib was told to man her head braces and lay hove to by her sheets),
# and a one-masted vessel's braces are no head braces. The words put in their place are
# JUDGEMENT; no tick, no event's kind and no figure moves (docs/dev/TuningNotes.md, "Package 90,
# A2").


def square_set_on(ship: Ship, yards: list[Spar]) -> bool:
    """Whether a square sail is set on one of these yards (package 90, A2's second pass)."""
    for y in yards:
        sail = ship.sail_of(y)
        if sail is not None and sail.cls == "square" and sail.is_set:
            return True
    return False


def _split_as_built(ship: Ship, yards: list[Spar]) -> tuple[list[Spar], list[Spar]]:
    """These braced yards, each classed head or after as she was built: a head yard on the
    foremost lower mast built with a braced yard (not a schooner's mast, `Ship.on_schooner_mast`),
    or under the bowsprit (`Ship.under_bowsprit`), which goes with the head yards; every other an
    after yard, a schooner's mast's among them. The masts are read from every braced yard as
    filed, wrecked or sent down or not, as `Ship.on_schooner_mast` reads hers: a brig whose fore
    is shot away keeps her main yards for after yards (package 90, A2's second pass, its fifth
    commit; the lead's nudge 37)."""
    built = [s for s in ship.spars.values() if s.is_yard]
    masts: list[Spar] = []
    for y in built:
        if ship.under_bowsprit(y) or ship.on_schooner_mast(y):
            continue
        m = ship.mast_of(y)
        if m is not None and m not in masts:
            masts.append(m)
    foremost = max(masts, key=lambda m: m.x_m) if masts else None
    head = [
        y
        for y in yards
        if ship.under_bowsprit(y) or (foremost is not None and ship.mast_of(y) is foremost)
    ]
    return head, [y for y in yards if y not in head]


def after_yards_as_built(ship: Ship) -> bool:
    """Whether she was built with after yards (`_split_as_built` over every braced yard as
    filed): the eight rigs with after yards; never the cutter, the smack, the two schooners, the
    lugger or a boat (package 90, A2's second pass, its third commit; the checker's finding 1)."""
    return bool(_split_as_built(ship, [s for s in ship.spars.values() if s.is_yard])[1])


def yards_told(ship: Ship) -> tuple[list[Spar], list[Spar]]:
    """The braced yards her words tell of, head and after: the yards she has left
    (`working_yards`), each classed head or after as she was built (`_split_as_built`), so that a
    brig with her main gone has head yards alone and with her fore gone after yards alone; and
    none where she has no braced yard left, or only the yards under her bowsprit, which alone
    are no yards of going about (the 74 with every mast gone). The one reader of her braces in
    words: every line that names her yards or braces head or after reads its class here, through
    `class_word`, of the yards the evolution's action swings at that phase (`told_of`, which
    reads them here too); `braces_worked` and `braces_manned` read it, and through
    `braces_worked` the scud and every other line of the going-about evolutions (package 90,
    A2's second pass, its fifth commit; the lead's nudge 37: "she is told of the yards she has
    left, each classed head or after as she was built"; its sixth commit, the lead's nudge 40:
    "the word follows the deed"). The evolutions' swings read `head_and_after_yards` still,
    unchanged: a brig with her fore gone is handled with her main yards as her head yards, and
    told of them as her after yards."""
    left = working_yards(ship)
    if all(ship.under_bowsprit(y) for y in left):
        return [], []
    return _split_as_built(ship, left)


def braces_worked(ship: Ship) -> bool:
    """Whether her braces are worked: a line that names her braces, or says her yards braced,
    braced up, squared or aback, is said only then (package 90, A2), read from the yards she is
    told of (`yards_told`) at the line's moment. On a rig built with after yards
    (`after_yards_as_built`: the eight), while she has a braced yard left, whatever she has set;
    on a rig built with head yards alone (the cutter, the smack, the two schooners), only while
    a square sail is set on one of them (A2's second pass: with none set she is handled by her
    sheets, as a lugger is, and has the lugger's words); never with no braced yard (a lugger, a
    boat), or with only the yards under her bowsprit left."""
    head, after = yards_told(ship)
    if after_yards_as_built(ship):
        return bool(head or after)
    return square_set_on(ship, head)


def one_masted(ship: Ship) -> bool:
    """A vessel of one mast (the cutter, the smack, a boat), whose yards are no head yards: her
    braces are "the braces" (package 90, A2's second pass)."""
    return sum(1 for sp in ship.spars.values() if sp.cls == "mast") < 2


def yards_on_one_lateen_mast(ship: Ship) -> bool:
    """A hull with a whole lateen (`has_whole_lateen`, set or not) whose braced yards, as built,
    stand on one mast: the tartane's topsail over her great lateen, her one yard aloft. Her yards
    are no head yards, as a vessel of one mast's are not: her braces are "the braces" (the lead's
    nudge 159, item 3: "Hands to the head braces; heave to.", "Fill away; man the head braces."
    and in her wear "Wind aft. Squared the head yards; ..." before it, her yard on her foremost
    mast built with one, `_split_as_built`; today's cutter is told "Hands to the braces; ..."). A
    yard under the bowsprit is not read. Every hull of today's has no whole lateen, and is as
    before: the topsail schooner, her yards on her fore alone, has her head braces still."""
    if not has_whole_lateen(ship):
        return False
    masts = {
        id(ship.mast_of(sp))
        for sp in ship.spars.values()
        if sp.is_yard and not ship.under_bowsprit(sp)
    }
    return len(masts) == 1


def told_of(ship: Ship, yards: list[Spar]) -> list[Spar]:
    """Of the yards an evolution's action swings at a phase, or holds unswung (its head or its
    after list, `head_and_after_yards`), those a line of that phase tells of: the ones her words
    tell of (`yards_told`), none where they are only the yards under her bowsprit. A line that
    names a bracing of them is said only where there are some, so that the word follows the
    deed: a brig with her fore gone, whose after list is empty, is not told to brace in her
    after yards as she bears up to wear, for the action braces none in then (package 90, A2's
    second pass, its sixth commit; the lead's nudge 40: "A line says a brace is hauled only
    where the evolution hauls it then")."""
    head, after = yards_told(ship)
    told = [y for y in yards if y in head or y in after]
    if all(ship.under_bowsprit(y) for y in told):
        return []
    return told


def class_word(ship: Ship, yards: list[Spar]) -> str:
    """The word before "yards" or "braces" in a line that names these yards (`told_of`): "after "
    where they are after yards as she was built (`yards_told`), else "head "; and nothing on a
    vessel of one mast (`one_masted`), whose yards are "the yards" and her braces "the braces".
    The yards under her bowsprit go with the yards they are swung with and are not read. So a
    line names the yards the action swings by their class as built, whatever list the action
    holds them in: the main yards of a brig with her fore gone, swung in her head yards' place,
    are her after yards in every line of one evolution (package 90, A2's second pass, its sixth
    commit; the lead's nudge 40: "named by their as-built class"; `head_word` before it, of the
    masts alone, its point 3 at its cause: "the head yards" and "the head braces" said of the
    cutter and the smack)."""
    if one_masted(ship) or yards_on_one_lateen_mast(ship):
        return ""
    _head, after = yards_told(ship)
    named = [y for y in yards if not ship.under_bowsprit(y)]
    if named and all(y in after for y in named):
        return "after "
    masts = {m.id: m for y in named for m in [ship.mast_of(y)] if m is not None}
    if len(masts) == 1 and head_yards_abaft_a_bare_mast(ship, named):
        # her head list's yards abaft a lower mast built with none (the polacre's main yards
        # behind her lateen fore) are no head yards in words: named by their mast (the lead's
        # nudge 259, item (f): "Squared the head yards" and "brace round the head yards" said of
        # a polacre, who has none)
        (mast,) = masts
        return f"{part_name_of(ship, mast).removesuffix(' mast')} "
    return "head "


def braces_manned(ship: Ship) -> str:
    """The braces a heave-to or a fill-away mans, by the yards she has left, each classed head or
    after as she was built (`yards_told`; package 90, A2, and its second pass's fifth commit: a
    brig with her fore gone mans her after braces still, with her main gone her head braces):
    her after braces where she has after yards left, as before; where the yards she has left are
    head yards alone and she works them (`braces_worked`), her head braces (a topsail schooner:
    "after braces" she has not), or her braces on a vessel of one mast (the cutter, the smack: A2's
    second pass, "head braces" in A2); and her sheets where she works no braces (a lugger, a
    boat, and the cutter or the smack with no square sail set), who heaves to and fills away the
    fore-and-after's way, by her sheets (Luce 1884, ch. XXXIV, 'To Heave to': "Haul flat aft the
    main sheet ... and haul the staysail sheet to windward"). The word is JUDGEMENT."""
    head, after = yards_told(ship)
    if after:
        return "after braces"
    if not braces_worked(ship):
        return "sheets"
    return f"{class_word(ship, head)}braces"


def after_square_yards(ship: Ship) -> list[Spar]:
    """The yards on the aftermost mast that carries yards (the mizzen on a
    frigate, the fore on a topsail schooner, with or without yards on her main above
    its lower mast: `_masts_with_yards`, package 75, B3.4)."""
    masts = _masts_with_yards(ship)
    if not masts:
        return []
    aftermost = min(masts, key=lambda m: m.x_m)
    return [y for y in working_yards(ship) if ship.mast_of(y) is aftermost]


def yards_to_back(ship: Ship) -> list[Spar]:
    """The yards laid aback to heave to: those on the mast carrying the most
    square sail (Luce 1866 ch. XXVI: "the main topsail to the mast"). On a
    ship-rigged vessel that is the main; on a topsail schooner the fore, being
    the only mast with yards, and so too with yards on her main above its lower mast,
    which count for no mast with yards (`Ship.on_schooner_mast`, package 75, B3.4).

    Package 75 (docs/design/Design-ShipsEngineExtensions.md §5.7; D4(a)): a mast its file
    lays aback (`Spar.heave_to_aback`, the bilander's main) gives its yards first, while it
    carries a working yard: the main topsail to the mast, the rule cited, where the fore
    carries more square sail (her main course is the settee). With none, or that mast's
    yards all shot away or sent down, the mast of the most square sail, as before; the
    heave-to's choice among sails standing (`yards_to_back_set`), lying a-try, backing and
    filling and the captains' storm topsail follow it."""
    masts = _masts_with_yards(ship)
    if not masts:
        return []
    aback = [m for m in masts if m.heave_to_aback]
    if aback:
        return [y for y in working_yards(ship) if ship.mast_of(y) is aback[0]]

    def square_area(mast: Spar) -> float:
        return sum(
            sl.area_m2
            for y in working_yards(ship)
            if ship.mast_of(y) is mast
            for sl in [ship.sail_of(y)]
            if sl is not None and sl.cls == "square"
        )

    chosen = max(masts, key=square_area)
    return [y for y in working_yards(ship) if ship.mast_of(y) is chosen]


def yards_to_back_set(ship: Ship) -> list[Spar]:
    """The yards a heave-to lays aback (package 37k): the main's as `yards_to_back` has
    them whenever a sail stands on them, set, not being handed and not a course (Luce's
    "main topsail to the mast"; with the topsail furled and the topgallant set, the
    topgallant); else those of the mast carrying the most square sail that so stands
    (Luce 1866, ch. XXVI, 'To heave to with the fore topsail to the mast'). With no such
    sail, `yards_to_back`'s, and the heave-to refuses in words."""
    masts = _masts_with_yards(ship)

    def standing_area(mast: Spar) -> float:
        yards = [y for y in working_yards(ship) if ship.mast_of(y) is mast]
        return sum(
            sl.area_m2
            for y in yards
            for sl in [ship.sail_of(y)]
            if sl is not None and sl.cls == "square" and sl is standing_sail_on(ship, [y])
        )

    best = max(masts, key=standing_area) if masts else None
    if best is None or standing_area(best) <= 0.0:
        return yards_to_back(ship)
    main = yards_to_back(ship)
    if main and standing_sail_on(ship, main) is not None:
        return main  # the main topsail to the mast, or what stands on the main (Luce)
    return [y for y in working_yards(ship) if ship.mast_of(y) is best]


def after_gaff_sails(ship: Ship) -> list:
    """The driver: gaff sails set on the aftermost lower mast (the spanker of a
    ship; a schooner's mainsail). Hove to with the main topsail aback it is
    brailed up, else it brings her head to wind and she gathers sternway
    (Luce 1866 ch. XXVI: 'regulate by easing off, or hauling aft, the spanker
    and jib sheets'; package 10 found the frigate with the spanker set lies 40
    degrees off with two knots of sternway, brailed up 55 to 60 degrees off
    with almost none). A schooner keeps her mainsail: it is her driving sail,
    not a driver, and without it she pays off broad and forereaches under her
    foresail and jibs (the period way for a fore-and-after is a jib sheet to
    windward, which the sail model cannot yet do)."""
    # Package 32b: the driver is found by place, not by counting masts. It is the gaff
    # sail on the aftermost lower mast when that mast carries square yards and another
    # mast forward of it does too (a ship's mizzen, a brig's main, whose spanker brought
    # the brig head to wind with sternway hove to, as the frigate's did before package
    # 10); a vessel whose yards are all on one mast, the schooner's fore or the cutter's
    # one mast, keeps her gaff sail, which is her driving sail. Package 75: the 64's and
    # the 74's mizen course, a lateen cut at the mast, is her driver as a spanker is
    # (`drives_aft`); and a schooner with yards on her main above its lower mast (the
    # hermaphrodite's main topgallant, a main topsail) keeps her mainsail too, that main
    # being no mast with yards here (`Ship.on_schooner_mast`, B3.4).
    with_yards = _masts_with_yards(ship)
    if len(with_yards) < 2:
        return []
    aftermost = min(with_yards, key=lambda m: m.x_m)
    lower = [sp for sp in ship.spars.values() if sp.cls == "mast" and not sp.wrecked]
    if not lower or min(lower, key=lambda m: m.x_m) is not aftermost:
        return []
    return [
        sl
        for sl in ship.sails.values()
        if drives_aft(sl) and sl.is_set and ship.mast_of(sl) is aftermost
    ]


def gaff_sails_beside_a_course(ship: Ship) -> list:
    """The boomless gaff sails, set or not, on a mast that crosses a course of her "courses"
    (package 75, B2b, the lead's ruling of 2026-11-07, beside ruling 4): the *Neufchatel*'s
    fore gaff sail abaft her fore course, her two foresails. In the gale of December 1814 she lay
    to under it until it made bad weather and was taken in (Cobb 1841 p. 79), so lie a-try hands
    it, she lying to under her mainsail and her staysails (`LieATryScript`), and the gale's
    reduction leaves it standing (the owner's ruling for the lead of 2026-11-08, package 75's
    B2c: B2b took it in with the topsails' second reef). No other file has one: the schooners'
    foresails stand on masts that cross no course, and every other gaff sail is on its boom
    (`tests/test_neufchatel.py`'s guard)."""
    masts = set()
    for sid in ship.groups.get("courses") or []:
        sail = ship.sails.get(sid)
        mast = ship.mast_of(sail) if sail is not None else None
        if mast is not None:
            masts.add(mast.id)
    out = []
    for sl in ship.sails.values():
        if sl.cls != "gaff" or "boom" in sl.roles:
            continue
        mast = ship.mast_of(sl)
        if mast is not None and mast.id in masts:
            out.append(sl)
    return out


def light_sails_forward_of(ship: Ship, backed: list[Spar]) -> list:
    """The topgallants and royals set on the masts forward of the backed
    yards' mast: the light head sails. Hove to they are clewed up (Luce 1866
    ch. XXVI: 'settle down the top-gallant sails and royals, or clew them
    up'); left set, the fore topgallant drives her ahead at a knot and a half
    and lies her a point too broad (package 10, truth 12). And the square sails
    under the bowsprit, the spritsail and the sprit topsail, set (package 75;
    docs/design/Design-ShipsEngineExtensions.md §4.3): left set, a spritsail pays her
    head off (judgement, carrying Luce's rule to them)."""
    masts = [ship.mast_of(y) for y in backed]
    if not masts or any(m is None for m in masts):
        return []
    x_backed = max(m.x_m for m in masts)
    out = []
    for sl in ship.sails.values():
        if not (sl.is_set and sl.cls == "square"):
            continue
        if ship.under_bowsprit(sl):
            out.append(sl)
            continue
        yard = ship.yard_of(sl)
        mast = ship.mast_of(sl)
        # a topgallant or a royal by its level on its mast (`Ship.yard_level`; package 90, A5)
        if (
            yard is not None
            and ship.yard_level(yard) >= 2
            and mast is not None
            and mast.x_m > x_backed
        ):
            out.append(sl)
    return out


def names_of_sails(ship: Ship, sails: list) -> str:
    """'the spanker', or 'the foresail and the mainsail', for the log."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    return " and ".join(f"the {part_name(ship, sl.id)}" for sl in sails) if sails else "the sail"


def sails_listed(ship: Ship, sails: list) -> str:
    """'the foresail, the mainsail and the mizen': sails in their order from forward aft, by their
    masts, said as a seaman lists them (package 90, the lead's nudge 77, item 5), the form a
    whole lateen hull's `shift` order takes as said (`orders.grammar`); one or two as
    `names_of_sails` says them."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    def fore_to_aft(sl: Sail) -> float:
        mast = ship.mast_of(sl)
        return -float(getattr(mast, "x_m", 0.0) or 0.0)

    names = [f"the {part_name(ship, sl.id)}" for sl in sorted(sails, key=fore_to_aft)]
    if len(names) < 3:
        return " and ".join(names) if names else "the sail"
    return f"{', '.join(names[:-1])} and {names[-1]}"


def heave_to_in_hand(ship: Ship) -> bool:
    """Whether she is coming to: a heave-to or a lie a-try begun and not done (package 90, the
    lead's nudge 77, item 3: `box her off` was taken then, and failed once she was hove to). One
    given and still waiting to begin is not: it may yet fail its own check, as the merchant
    brig's lie a-try does with her main topsail not set, and a box behind it is wanted then."""
    runner = ship.extra.get("evolutions")
    return any(
        i.evo.id in ("heave_to", "lie_a_try") and not i.waiting
        for i in getattr(runner, "instances", []) or []
    )


def driver_words(ship: Ship, drivers: list) -> str:
    """'the spanker' for the log while every driver is a gaff sail, as the words have
    always been; the sails by name otherwise (package 75: the mizen course, 'the mizen').
    With none in hand (none set as she brings up), the ship's drivers bent, set or not, say
    which: a ship whose mizen course is furled is told to brail up the mizen, not a spanker
    she has not got."""
    named = drivers or [sl for sl in after_gaff_sails_all(ship) if sl.state is not SailState.UNBENT]
    if not named:
        # no driver bent (a polacre, her mizen a whole lateen): nothing to name, and the line
        # leaves its driver out (the lead's nudge 259, item (f): "set the spanker" said of her)
        return ""
    if all(sl.cls == "gaff" for sl in named):
        return "the spanker"
    return names_of_sails(ship, named)


def lowest_square_sails(ship: Ship) -> list:
    """The courses: square sails on their lower masts' lowest yards (`Ship.yard_level` 0; package
    90, A5: a topsail yard crossing a pole mast's head is a topsail, not a course)."""
    out = []
    for y in working_yards(ship):
        sl = ship.sail_of(y)
        if ship.yard_level(y) == 0 and sl is not None and sl.cls == "square":
            out.append(sl)
    return out


def wind_rel(ship: Ship, wind: Wind) -> float:
    """The true wind's bearing from the bow, positive on the starboard side."""
    return units.relative_bearing(ship.dyn.heading, wind.direction_from)


def estimated_wind_from(ship: Ship) -> float:
    """Where the wind comes from, as the deck reads it before any tick has told
    the script the true wind: heading plus the apparent wind angle."""
    return units.wrap_2pi(ship.dyn.heading + ship.dyn.apparent_wind_angle)


def trim_angle(rel: float, limit: float, close_hauled: float) -> float:
    """The brace angle a yard wants for a given true wind bearing: sharp up
    (the limit) when by the wind, easing to square as the wind comes aft."""
    a = abs(rel)
    if a <= close_hauled:
        fraction = 1.0
    else:
        fraction = (math.pi - a) / (math.pi - close_hauled)
    return math.copysign(limit * fraction, rel) if rel != 0 else 0.0


def sail_name_on(ship: Ship, yards: list[Spar]) -> str:
    """The name of the principal sail on a group of yards, for the log."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    for y in yards:
        sail = ship.sail_of(y)
        if sail is not None and sail.is_set:
            return part_name(ship, sail.id)
    for y in yards:
        sail = ship.sail_of(y)
        if sail is not None:
            return part_name(ship, sail.id)
    return part_name(ship, yards[0].id) if yards else "the yards"


class YardSwing:
    """Moves a set of yards from where they are to their targets over a fixed
    time, scaled by the weather factor each tick."""

    def __init__(self, yards: list[Spar], targets: list[float], duration_s: float):
        self.yards = yards
        self.starts = [y.brace_angle for y in yards]
        self.targets = targets
        self.duration_s = max(duration_s, 0.0)
        self.progress = 1.0 if not yards or self.duration_s <= 0 else 0.0
        if self.progress >= 1.0:
            self._apply()

    def advance(self, dt: float, factor: float) -> bool:
        if self.progress < 1.0:
            self.progress = min(1.0, self.progress + dt / (self.duration_s * factor))
            if self.progress >= 1.0 - 1e-9:
                self.progress = 1.0
            self._apply()
        return self.progress >= 1.0

    def _apply(self) -> None:
        for y, s, t in zip(self.yards, self.starts, self.targets, strict=True):
            y.brace_angle = s + (t - s) * self.progress

    @property
    def done(self) -> bool:
        return self.progress >= 1.0

    def remaining_s(self) -> float:
        return (1.0 - self.progress) * self.duration_s


def move_toward(yards: list[Spar], targets: list[float], max_step: float) -> bool:
    """Brace each yard toward its target, moving at most ``max_step`` radians
    this tick. Returns True when every yard is at its target."""
    settled = True
    for y, target in zip(yards, targets, strict=True):
        delta = target - y.brace_angle
        if abs(delta) <= max_step:
            y.brace_angle = target
        else:
            y.brace_angle += math.copysign(max_step, delta)
            settled = False
    return settled


def follow_wind(yards: list[Spar], rel: float, close_hauled: float, max_step: float) -> bool:
    """Brace each yard toward its trim for the wind (see ``trim_angle``)."""
    targets = [trim_angle(rel, y.brace_limit, close_hauled) for y in yards]
    return move_toward(yards, targets, max_step)


# ---------------------------------------------------------------------------
# The base class
# ---------------------------------------------------------------------------


class Script:
    """One scripted manoeuvre in progress. The runner calls ``check`` before
    starting, ``begin`` when the manoeuvre starts, and ``tick`` every tick."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        self.ship = ship
        self.params = params
        self.timing = timing
        self.status = "running"
        self.reason: str | None = None
        self.phase = "ready"
        self.t = 0.0

    def timing_value(self, key: str, default: float) -> float:
        return float(self.timing.get(key, default))

    # the settees a manoeuvre holds from the order (`_hold_settees`), read by the runner
    order_settees: frozenset[str] = frozenset()

    @property
    def crew_away(self) -> bool:
        """Whether the hands this work holds are out of the ship now (the boat away from her
        side: `SendBoatScript`, `LayOutKedgeScript`), so not on board for a watch's whole number
        (`Runner._watch_whole`; package 75, the lead's ruling 11 of 2026-11-13), and a post who
        hauled at her falls stays aboard (`Runner._posts_off_the_work`). No other work takes its
        hands away."""
        return False

    def holds(self) -> set[str]:
        return {self.ship.name}

    def work(self) -> str | None:
        """The work in words by this ship, where it is hers and not the file's alone: read first
        by the one road for a work's name (`Runner._describe`), so that both its forms and every
        line that names it follow. None, the file's words (`registry.Evolution.work`, else the
        verb's): every script but the helm's mend, whose name is the helm's (`helm_words`;
        package 90, A3)."""
        return self.work_of(self.ship)

    def parts_named(self) -> str | None:
        """The parts the work is named of, where they are more than its subject: "the mainsail
        and the foresail and the mizen", read by the one road for a work's name
        (`Runner._describe`) after its verb. None, the subject alone: every script but the shift
        a belay handed on (`ChangeLateenScript`; package 90, the lead's nudge 49, item 4)."""
        return None

    @classmethod
    def work_of(cls, ship: Ship) -> str | None:
        """`work` for a ship before the work is begun, with no instance of it: what a line names
        a work by that is not in hand (`orders.work`'s belay, "Nothing in hand or waiting is
        shipping the spare tiller"), so that it names it as the runner will once it is begun
        (package 90, A3, nudge 45)."""
        return None

    def _hold_settees(self) -> set[str]:
        """The settees set (`settees_held`), held from the order by a manoeuvre that may change
        one round its mast, and kept as `order_settees`: the runner does not keep a manoeuvre that
        belays the step-list work in hand waiting behind an order of a settee's given before it
        on these alone (`Runner._settees_only`; package 75, the lead's ruling (3)(iii) of
        2026-11-10, and its review). And the whole lateens set, which the same manoeuvres may
        shift round their masts, held and kept so alike (`lateens_held`; package 90, A1a)."""
        held = settees_held(self.ship) | lateens_held(self.ship)
        self.order_settees = frozenset(held)
        return held

    def clears(self) -> set[str]:
        """The parts whose work in hand this script belays when it begins, rather than
        waiting for it or leaving it to run on (a send-down's sails: see `_Rig.held`)."""
        return set()

    def hands_wanted(self) -> int | None:
        """The hands this work wants of this ship, where that is hers and not the file's number
        alone (her sweeps: so many, so many men to each); None, the file's."""
        return None

    def wants_her_stopped(self) -> str:
        """Why the men at her sweeps lie on them while this is in hand, in words ("she is coming to
        her anchor"); "" where it does not want her way off her. The one place a work says so, and
        `sweep_scripts.not_now` the one that reads it (package 90, A7): pulled on, a ship rounding
        to never lost her way, and let go only when the work's seven minutes were out."""
        return ""

    def check(self, words: dict[str, Any]) -> str | None:
        """An extra precondition in code, the beginning's: read once, as the work begins, against
        the world as the work finds it, and free to lay the work's plan from it. Returns the
        reason it fails, or None."""
        return None

    def standing(self, words: dict[str, Any]) -> str | None:
        """What of the work's preconditions stands through it: what the world can make false
        while the work is held and its own going never does (a mast carried away by the wind
        before the axes have done; the anchor lost). Read whenever held work is taken up again
        (`Runner._failing_condition`'s `begun`), as the file's `requires` are, where `check`, the
        beginning's, is not: the work's own going makes the beginning's false (the kedge's boat
        away with it), and it lays the plan anew (the lead's (C1) of 2026-11-14). Returns the
        reason it fails, or None; None for work that has none (the whole-change review of
        80e703c7, sailing-2: with the whole check left unread on a resume, a main mast carried
        away while her cutting away lay held was cut away and wrecked a second time).

        Every script a post can hold states it, here or in its file's `requires` (the lead's last
        list of 2026-11-14, 8: the veer, backing and catting and fishing the anchor, the kedge, the
        signal and the four trims, beside the letting go, the cutting away and the fish); refused,
        the work is said in its `on_fail` and never run on (`Runner._try_resume`). The scripts a
        post can hold whose beginning nothing in the world makes false while they lie held keep
        None, each named with its reason by `tests/test_held_work.py`'s sweep."""
        return None

    def begin(self, words: dict[str, Any]) -> None:
        raise NotImplementedError

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        raise NotImplementedError

    def remaining_s(self) -> float:
        return 0.0

    def words(self) -> dict[str, Any]:
        return {}

    def data(self) -> dict[str, Any]:
        return {"phase": self.phase, "elapsed_s": round(self.t, 1)}

    def left_words(self) -> str | None:
        """How the work is left when the captain belays it, in words for the log, when
        the script has more to say than the runner's "the helm and the yards left as
        they stand" (package 37k: a belay of getting under way says where it has left
        the anchor); None for the runner's words."""
        return None

    def belayed(self) -> None:
        """Called by the runner as the captain belays the work: whatever the script holds
        that would outlive it is let go (package 37k: the capstan's pawl, an anchor's
        cable `heaving`). A manoeuvre with whole lateens being shifted round their masts
        (`lateen_change`: the tack, the wear, the fill away, the box-haul and the box off)
        finishes each yard whose change is begun and leaves each not yet begun on its mast
        (`LateenChange.belay`; package 90, the lead's nudge 46, item 2)."""
        lateens = getattr(self, "lateen_change", None)
        if lateens is not None:
            lateens.belay()

    def lateen_way(self) -> float | None:
        """The way (m/s) for which this manoeuvre draws each whole lateen's sheet as the yard is
        set on the new lee (`full_and_by_apparent`, `LateenChange.advance`): the tack's at
        "helm's a-lee", the wear's and the box-haul's before the helm; None, her way as she has
        it as each is set (the fill away's). The work a belay hands on draws its sheets for the
        same (the lead's nudge 51, item 1)."""
        return None

    def handed_on(self, factor: float = 1.0) -> list[tuple[str, str, dict[str, Any]]]:
        """The work a belay of this script hands on, read by the runner once it is removed
        (`Runner._hand_on`): the whole lateens whose change was begun when the manoeuvre was
        belayed, carried on as one shift by itself in hand (`change_lateen`, its subject the
        longest yard), each for the seconds it had left, and never less than the manoeuvre would
        have taken: worked at no lighter a rate than the manoeuvre's own at the belay (`factor`,
        the runner's for it, or the change's last where that is the heavier), so that its time
        is never under those seconds at that rate (package 90; the lead's nudge 48, item 1). []
        for any other work."""
        lateens = getattr(self, "lateen_change", None)
        handed = getattr(lateens, "handed", None) if lateens is not None else None
        if not handed:
            return []
        rate = max(factor, getattr(lateens, "factor", 1.0), 1.0)
        ids = sorted(handed, key=lambda i: -lateen_yard_m(self.ship, self.ship.sails[i]))
        params: dict[str, Any] = {"sail": ids[0], "side": lateens.side, "rate": rate}
        params["way"] = self.lateen_way()  # each sheet drawn as the manoeuvre would draw it
        params[HANDED_ON] = {i: handed[i] for i in ids}
        lateens.handed = {}
        return [("change_lateen", ids[0], params)]

    def changes_left_words(self) -> str:
        """How a belay leaves the yards the manoeuvre changes round their masts, in words for
        the runner's line after "the helm and the yards left as they stand" (package 90, the
        lead's nudge 46, item 2): the whole lateens (`LateenChange.belay_words`) and a settee
        lowered on deck and not yet dipped (package 75's words, the fill away's), so that no
        sail is left in its gear by a belay without a line that names it; "" with neither in
        hand. Before, a going about belayed so said nothing of them."""
        said = []
        lateens = getattr(self, "lateen_change", None)
        if lateens is not None:
            words = lateens.belay_words()
            if words:
                said.append(words)
        settee = getattr(self, "settee_change", None)
        if settee is not None and settee.lowered and not settee.done and settee._sails():
            said.append(f"the {settee.names()} lowered on deck, not yet dipped")
        # the lugger's dipping lugs lowered and not yet hoisted on the new side: named, words
        # alone (the lead's nudge 48, ruled on the second pass's unsure 4: the same cause)
        dip = getattr(self, "dip", None)
        if isinstance(dip, LugDip) and dip.lowered and not dip.done:
            down = [sl for sl in dip._lugs() if sl.state is SailState.IN_THE_GEAR]
            if down:
                said.append(f"{names_of_sails(self.ship, down)} lowered, not yet dipped")
        return "; ".join(said)

    def note(self, text: str, kind: str = "evolution.step") -> None:
        self.ship.note("routine", kind, text, self.ship.name)

    def fail(self, reason: str) -> None:
        self.status = "failed"
        self.reason = reason

    def finish(self) -> None:
        self.status = "done"


# ---------------------------------------------------------------------------
# The course a manoeuvre is ordered for (package 37m)
# ---------------------------------------------------------------------------

# Luffed up to go about for a course from off the wind, she is by the wind when her
# apparent wind is within this of her close-hauled angle (the tack's own `close_hauled()`
# allowance, `evolutions.runner`), or after `by_the_wind_s` whatever.
BY_THE_WIND_ALLOWANCE = units.deg_to_rad(10.0)


class CourseToSteer:
    """The course a tack or a wear was ordered for (package 37m; the owner's ruling 3 of
    2026-10-09): `steer <course>`, `shape a course for` or `give chase` across the wind
    puts her about or wears her (`orders.navigation.judge_course`), and the manoeuvre ends
    by steering the course (`params["course_deg"]`), or, ordered for a course too near the
    wind to be laid, kept full and by on the new tack (`params["full_and_by"]`), so that a
    book need not give the course again. A course handed to the manoeuvre while it is in
    hand (`give_course`) is taken the same way. With no course the manoeuvre ends
    close-hauled on a compass course, as it always has."""

    def __init__(self, params: dict[str, Any]):
        course = params.get("course_deg")
        self.course: float | None = (
            None if course is None else units.wrap_2pi(units.deg_to_rad(float(course)))
        )
        self.full_and_by = bool(params.get("full_and_by"))
        self.not_laid = ""  # why the course could not be given her at the end, in words

    @property
    def given(self) -> bool:
        return self.course is not None

    def give(self, course_deg: float, full_and_by: bool) -> None:
        self.course = units.wrap_2pi(units.deg_to_rad(float(course_deg)))
        self.full_and_by = bool(full_and_by)

    def off(self, wind_from: float, sign: float) -> float:
        """The course's angle off the wind on the tack `sign` (+1 starboard), negative
        when it lies on the other tack."""
        assert self.course is not None
        return sign * units.wrap_pi(wind_from - self.course)

    def heading(self, ship: Ship, wind_from: float, sign: float) -> tuple[float, bool]:
        """The heading she ends on, on the tack `sign`, and whether she is kept full and
        by: the course when it lies on that tack at the close-hauled angle or more (the
        judgement laid it so; a shaped course had its half point more); else close-hauled,
        and `not_laid` says why when the course was to be steered."""
        ch = close_hauled_true_angle(ship)
        by_the_wind = units.wrap_2pi(wind_from - sign * ch)
        if self.course is None:
            return by_the_wind, False
        if self.full_and_by:
            self.not_laid = ""
            return by_the_wind, True
        if steered_anywhere(ship):
            self.not_laid = ""
            return self.course, False
        off = self.off(wind_from, sign)
        said = units.format_heading(self.course)
        if off < 0.5 * POINT - math.pi:
            # dead before the wind, within half a point, lies on either tack: with the wind at N,
            # S was "on the other tack now", and lost
            self.not_laid = ""
            return self.course, False
        if off < 0.0:
            self.not_laid = f"{said} lies on the other tack now"
            return by_the_wind, True
        if off < ch - units.deg_to_rad(1.0):
            self.not_laid = f"{said} lies too near the wind to be laid now"
            return by_the_wind, True
        self.not_laid = ""
        return self.course, False

    def words(self, braced: str, paid_off: bool) -> dict[str, str]:
        """The completion line's words: how she was braced, and the course's clause. `braced`
        is "" where she works no braces (package 90, A2: `braces_worked`), and she is not
        said to be braced: she ends "full and by", or "trimmed" where the course's clause
        follows, so that "full and by" is not said twice ("trimmed for the course ordered" where
        she paid off to it). The words are JUDGEMENT."""
        if self.course is None:
            return {"braced": braced or "full and by", "course_words": ""}
        trimmed = braced or "trimmed"
        if self.not_laid:
            return {"braced": trimmed, "course_words": f", full and by ({self.not_laid})"}
        if self.full_and_by:
            return {"braced": trimmed, "course_words": ", full and by"}
        if paid_off:
            return {"braced": f"{trimmed} for the course ordered", "course_words": ""}
        return {"braced": trimmed, "course_words": ", the course ordered"}

    def data(self) -> dict[str, Any]:
        if self.course is None:
            return {}
        return {
            "course_ordered_deg": round(units.rad_to_deg(self.course), 1),
            "full_and_by": self.full_and_by or bool(self.not_laid),
        }


def true_wind_off(ship: Ship) -> float:
    """The true wind's angle off her bow (radians, unsigned) as her deck reckons it: the apparent
    wind she has less the wind of her own way, as `orders.verbs.point_wind` takes it."""
    d = ship.dyn
    ahead = d.apparent_wind_speed * math.cos(d.apparent_wind_angle) - max(d.u, 0.0)
    abeam = d.apparent_wind_speed * math.sin(d.apparent_wind_angle)
    return abs(math.atan2(abeam, ahead))


# The wind no further aft than the beam: by the wind enough to go about (package 90, X-9; the lead's
# nudge 298). Measured (docs/dev/TuningNotes.md, "X-9"), thirteen files ordered to tack from half a
# point before the beam to three points abaft it, steady and in gusts: none missed stays with the
# wind abeam or before it; the xebecs missed three of eight at half a point abaft, and every one
# from a point and a half abaft
ABEAM = math.pi / 2


def _wind_abaft_the_beam(ship: Ship) -> bool:
    """Whether the true wind is abaft her beam (`true_wind_off`): too far off the wind to stay from,
    whatever her sheets say. A sail's luff is read as it is sheeted, so that a ship with her sheets
    eased for a reach was read as by the wind at 124 degrees off, put about, and missed stays."""
    return true_wind_off(ship) > ABEAM


def _by_the_wind_now(ship: Ship) -> bool:
    """Her apparent wind no further aft than her close-hauled angle and the tack's
    allowance (`evolutions.runner`, `close_hauled()`): by the wind to go about. With whole lateens
    set, the true wind not abaft her beam as well (package 90, X-9): they had her read as by the
    wind at 124 degrees off. Every other ship put about for a course is read as she was."""
    luff = float(ship.extra.get("luff_angle", units.deg_to_rad(45.0)))
    target = luff + units.deg_to_rad(5.0)
    if abs(ship.dyn.apparent_wind_angle) - target > BY_THE_WIND_ALLOWANCE:
        return False
    return not (whole_lateens_set(ship) and _wind_abaft_the_beam(ship))


def _end_on_course(ship: Ship, steer: CourseToSteer, heading: float, full_and_by: bool) -> None:
    """The helm left on the course at the manoeuvre's end: kept full and by, or steering
    the heading."""
    dyn = ship.dyn
    dyn.steady = False
    if full_and_by:
        dyn.helm_mode = HelmMode.FULL_AND_BY
    else:
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = heading


# ---------------------------------------------------------------------------
# Tack
# ---------------------------------------------------------------------------


def head_yards_abaft_a_bare_mast(ship: Ship, head: list[Spar]) -> bool:
    """Whether a lower mast built with no braced yard stands before the mast these head yards
    are on (`head_and_after_yards`; the yards under the bowsprit read for nothing): the polacre's,
    her main's yards her head yards behind her lateen fore. Read by the tack alone
    (`TackScript`), which swings such head yards with the after yards at "mainsail haul", a
    ship's way, and leaves the boxing off to her head sheets and her fore lateen: nothing is held
    aback for "let go and haul", whose moment is then her head sheets' (the lead's nudge 177,
    item 1, reading Pol-D §5.4's text, "the mizen topsail is handled with the main's yards at
    'mainsail haul', a ship's way"). A head yard is held aback in stays because it stands before
    her pivot and boxes her head off; a yard abaft a fore-and-aft foremost mast cannot do that
    work, whatever it is called. Held aback through the wind, the polacre's main yards, abaft
    her pivot, turned her head back across it, and she missed stays or fell round by the stern
    (her builder's trace, her report §3.3 at 2f238160).

    Read by her build and never by her centre of lateral resistance (`clr_x_m`), a tuned figure
    that must not class a yard (the lead's): every braced yard as filed, wrecked or sent down or
    not, as `_split_as_built` reads them, so that a shot does not turn a ship into another rig;
    the masts by class `mast`, her lower masts. Its precedent is the schooner's main, abaft a
    fore-and-aft fore, whose yards are after yards (the rulings of 2026-11-06). The classing
    itself, `head_and_after_yards` and `_split_as_built`, is not touched, nor any other reader of
    it: the wear, the heave-to, getting under way, the box-haul, the runner and the physics read
    her main's yards as her head yards still. No committed ship has such a mast
    (`tests/test_tack_reading.py`'s guard)."""
    on = [m for y in head if not ship.under_bowsprit(y) for m in [ship.mast_of(y)] if m is not None]
    if not on:
        return False
    head_x = max(m.x_m for m in on)
    yarded = {id(m) for y in ship.spars.values() if y.is_yard for m in [ship.mast_of(y)]}
    return any(
        s.cls == "mast" and id(s) not in yarded and s.x_m > head_x for s in ship.spars.values()
    )


# The wind under which the tack reads her build (`head_yards_abaft_a_bare_mast`; the lead's
# nudges 198, 200 and 204): the start of the game's fresh breeze (`units.describe_wind_strength`, "a
# moderate breeze" under it), of the mean true wind her people feel as she is put about
# (`navigation.mean_true_wind_kn`), read once at "ready about" and kept to her tack's end. Under
# it her main's yards, her head yards behind her lateen fore, swing with her after yards at
# "mainsail haul"; at and over it they are held aback in stays, as a ship's head yards are, and
# she is told so (`TackScript._read_her_build`). Measured on the hash that read her build in every
# wind, 40 tacks a wind on each of her files: at 17 kn neither fell off on the old tack in more
# than one tack in ten (the trader none, the polacre of war four), at 20 kn the polacre of war in
# thirteen (her builder's table). JUDGEMENT (docs/dev/TuningNotes.md, "the reading by the wind").
READING_TACK_KN = 17.0
# Her line at "ready about" from a fresh breeze (`TackScript._say_held_aback`), after the wind's
# words: what the tables show and no more (the lead's nudge 240, B5), that she may miss stays in
# it, and that missing them she most often comes round by the stern. Measured on the trunk's
# tack, the polacre of war comes through by the head in ten tacks of forty in 20 kn. Before it
# (the lead's nudge 204): "she will hardly stay in it, and missing stays she is brought round by
# the stern onto the new tack; the order is carried out so.", which promised what the tables do
# not (seed 36 in 25 kn hangs, misses stays and wears round by the stern: B1).
HELD_ABACK_WORDS = (
    "she may miss stays in it, and missing them she most often comes round by the stern."
)
# And where the order given shifts her lateens in stays, the order that does as well and sooner
# (the lead's nudge 263, her builder's measure on her two files, 180 tacks in gusts and shifts of
# 0.3, seeds 1 to 10, in 17, 20 and 25 kn: `tack ship and leave the lateens` missed or came through
# as `tack ship` did in 60 of 60, the miss being in stays before her lateens are touched, and
# came through sooner, a median of 278 to 322 s against 520 to 643 s on the trader and 160 to 343
# s against 375 to 484 s on the polacre of war, ending to windward of `wear ship` in 60 of 60).
# Named as the order that serves the tack in hand (the reader of the words' follow-up, its finding
# 6): her practice for stays, read by a tack in hand whose lateens have not begun their change
# (`verbs._lateen_practice`), so that given next, at the order's warning or at "ready about", it
# leaves them in this tack; seed 7 in 17 kn, the tartane tacked in 92 s with it (621 s shifted),
# the polacre in 368 s (542), each her measured tack with her lateens left. Before, the line named
# `tack ship and leave the lateens`, which given then was a second tack behind the first: the
# tartane tacked at 621 s and then back onto her old tack at 712 s. Old: "'tack ship and leave the
# lateens' brings her round as often and sooner, her lateens left on the bad hand"
LEAVE_LATEENS_SERVES = (
    "'leave the lateens in stays', given now, leaves them on the bad hand from this tack on and "
    "brings her round as often and sooner"
)
# The cause of a slow tack where the order shifts her whole lateens round their masts in stays,
# said before `LEAVE_LATEENS_SERVES` where her head yards are not held aback (the lead's nudges 286
# and 287, the xebec's finding 1: the warning's rule restated by its cause, the tack that will be
# slow, not by head yards held aback). She is not tacked till her lateens are up on the new side
# (`TackScript._lugs_down`), so the shift is her tack's length: seed 7, settled by the wind under
# plain sail, her lateens shifted, then left, in 12, 15, 17, 20, 22 and 25 kn, the trader xebec
# 929, 965, 998, 1,052, 1,092 and 1,164 s against 333, 271, 248, 234, 224 and 153 s; the xebec 445
# to 514 s against 332 to 160 s; the tartane 571 to 719 s against 116 to 99 s; the coastguard
# tartane 348 to 423 s against 116 to 99 s; every tack of both orders came round. Said from
# `READING_TACK_KN`, a fresh breeze, as the polacre's warning is (JUDGEMENT: shifting is slower in
# every wind measured, and the warning is kept to the winds where a long tack costs most). Before,
# the tartanes and the xebecs were told nothing at "ready about" in any wind.
LATEENS_SHIFTED_WORDS = "shifting her lateens round their masts in stays, she is slow to come round"
# The mark in an ordered tack's params that the order warned of a strong wind and said there what
# the line at "ready about" would (`verbs._warn_lateen_in_stays`): she is warned once (the lead's
# ruling, package 90, A1c), and the tack says nothing of her lateens after it. A tack saved before
# it has none, and reads as it did.
STAYS_WARNED = "stays_warned"


def tack_wind_kn(ship: Ship) -> float | None:
    """The mean true wind in knots as her people feel it (`navigation.mean_true_wind_kn`), or the
    World's last true wind for her where she has no readings (`orders.storm.true_wind_kn`)."""
    from freesail.orders import storm
    from freesail.orders.navigation import mean_true_wind_kn  # no cycle at load

    kn = mean_true_wind_kn(ship)
    return storm.true_wind_kn(ship) if kn is None else kn


# The same line for a ship like to miss stays (`like_to_miss_stays`): leaving her lateens brings her
# round no oftener, `tack ship and leave the lateens` having missed or been refused wherever `tack
# ship` was (carried fault 217). Before, she was told `LEAVE_LATEENS_SERVES`.
WEAR_SERVES = (
    "no sail is set on her main mast, and without it she is like to miss stays: 'wear ship' serves"
)


def slow_shift_words(ship: Ship) -> str:
    """What a tack that shifts her lateens is told: the cause of its slowness and the order that
    serves it (`LATEENS_SHIFTED_WORDS`, `LEAVE_LATEENS_SERVES`), or, where she is like to miss
    stays, why and what serves instead (`WEAR_SERVES`)."""
    if like_to_miss_stays(ship):
        return WEAR_SERVES
    return f"{LATEENS_SHIFTED_WORDS}; {LEAVE_LATEENS_SERVES}"


class TackScript(Script):
    """Tack ship, after Luce 1866 ch. XXIV 'Tacking' (pp. 450-451) and 'Missing Stays',
    Luce 1884 ch. XXIV 'Missing Stays' ('In Irons') and ch. XXXIV 'Sloops', and Lever
    1808 'Tacking Expeditiously' (p. 78) and 'Missing Stays' (p. 94).

    Helm's a-lee: the helm is ordered to a heading twelve points round, through the
    wind, the head sheets let fly and the spanker (or a fore-and-after's main) sheet
    hauled aft, which brings her up. When her head is within a point of the wind (or, when
    her file says she is slack in stays and her way is gone, with the wind ahead:
    `_time_to_haul`, package 125), "mainsail haul": the after yards swing to the new tack, over
    ``brace_s``, or over the short ``light_after_swing_s`` when they are a schooner's light
    main yards (`_after_swing_s`); the word is "main-topsail haul" when her main course is not set
    (Luce 1884 p. 417; `_haul_words`). When her head has passed through the wind and the
    after yards are round, "let go and haul": the head yards follow, the head sheets are
    drawn on the new tack and the helm is ordered to the new close-hauled course; with her
    fore course set and her main not, its tack is kept fast at the haul and risen apart
    before it, "Rise fore tack and sheet. Let go and haul." (Luce 1884 pp. 421, 428 and 446;
    `_haul_words`). She is tacked when steady on it, or after ``steady_timeout_s`` on the new
    course order, the line then naming the tack she lies on, read from her (`words`).

    Package 32e (spec M5 open item 12): the miss-stays rule reads the vessel, and she
    is given Luce's recovery before she gives up. Her way is gone when she makes less
    than ``way_gone_fraction`` of her speed at "helm's a-lee" or less than
    ``way_gone_lengths_per_min`` of her own lengths a minute, whichever is the more.
    Way gone with her head more than a point off the wind, the after yards not yet
    swung, is a plain miss ("should she come to a stand, and fall off before the after
    yards are swung", Luce 1866). Way gone within a point of the wind, she hangs in
    stays: the helm is kept a-lee while she has way and shifted as she gathers
    sternway (the helmsman's rule, physics/hull.py: "if she gathers sternboard, Shift
    the helm!"), the head yards stay aback to box her head off on to the new tack, the
    head sheets are held to windward (the old lee side, aback once she is through: Luce
    1884, 'Sloops': "trim the jib sheet to windward again as she passes the direction
    of the wind"), and the spanker's or main's boom is hauled over to windward ("haul
    the spanker boom well over to the windward", Luce 1866). Only when she has plainly
    fallen back on the old tack (two points off the wind on the old side) or hung for
    ``stays_timeout_s`` from the moment her way went is it "missed stays": the yards
    are then squared as a brace with hands and time, the head sheets flattened in, the
    spanker sheet eased off (Luce 1866: "Flatten in the head sheets! ease off the
    spanker sheet") and the helm put up as an order the helmsman carries out.
    """

    given_paying_off = False  # a class default, for a checkpoint from an earlier build

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        # her head yards abaft a bare foremast are read at "ready about", by her build and the
        # wind (`_read_her_build`; the lead's nudges 177 and 200)
        self.head, self.after = head_and_after_yards(ship)
        self.sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
        self.through = False
        self.swing: YardSwing | None = None
        self.old_heading = ship.dyn.heading
        self.new_course = ship.dyn.heading
        self.t_steady = 0.0
        self.bowlined: list[str] = []  # sails whose bowlines were hauled out before going about
        self.studding: StuddingSailsIn | None = None
        # package 32e: the recovery
        self.speed_at_helm = ship.dyn.speed
        self.way_gone_at: float | None = None
        self.way_gone_since: float | None = None
        self.hung = False
        self.heads: list[Sail] = []
        self.booms: list[Sail] = []
        self.shifted: list[Sail] = []  # the staysails abaft the fore mast, a foresail
        self.squaring: YardSwing | None = None
        self.miss_reason = ""
        # package 37m: the course she is put about for, and her paying off to it
        self.steer = CourseToSteer(params)
        self.paying: YardSwing | None = None
        self.dip: LugDip | None = None  # package 43b: the dipping lugs
        self.settee_change: SetteeChange | None = None  # package 75: a settee changed last

    # class defaults for the fields package 37m added (a checkpoint from an earlier build)
    steer: CourseToSteer | None = None
    paying: YardSwing | None = None
    dip: LugDip | None = None
    settee_change: SetteeChange | None = None  # package 75, the same
    paid_off = False
    pay_t = 0.0
    retrim_in = 0.0
    last_trim = False
    by_wind_drawn = False
    # package 75, B3.4b: set on the script only when true, so that a tack's pickle is as it was
    # unless one arises: the fore tack kept fast at the haul, to be risen at "let go and haul"
    # (`_haul_words`); and the tack ended by `steady_timeout_s`, not steady on her course
    # (`words`)
    fore_rise = False
    timed_out = False
    # package 90, A1b: set on the script only where she has a whole lateen set, so that every
    # other ship's tack pickles as it did: which lateens are shifted in stays and which left
    # (`lateen_plan`), their change (`LateenChange`), the aftermost lateen eased as she pays off
    # with no head sail set, and the end's words where it came before she had paid off
    lateen_plan: dict[str, list[str]] | None = None
    lateen_change: LateenChange | None = None
    mizen_eased = False
    not_paid_off = ""
    # fault 85 (the lead's nudge 177): set on the script only where her stern comes within the
    # beam of the wind, so that every other tack pickles as it did: the side the wind was on
    # abaft her beam (+1 the old tack's, -1 the new), and whether it has crossed her stern since
    # her order (`_watch_the_stern`)
    aft_side = 0.0
    by_the_stern = False
    # the lead's nudge 200: set on the script only where her build is read and the wind is at or
    # over `READING_TACK_KN`, so that every other tack pickles as it did: the mean true wind she
    # was put about in, her head yards held aback in stays (`_read_her_build`)
    held_aback_kn: float | None = None
    # the lead's nudges 286 and 287: set on the script only where her head yards are not held
    # aback, the order shifts her whole lateens in stays and the wind is at or over
    # `READING_TACK_KN`, so that every other tack pickles as it did, and a tack saved before it
    # reads as it did: the mean true wind she was put about in (`_read_the_shift`)
    shifting_kn: float | None = None

    def holds(self) -> set[str]:
        held = {self.ship.name} | {y.id for y in self.head + self.after}
        held |= self._hold_settees()  # from the order (package 75, the lead's (3)(iii))
        change = self.settee_change
        if change is not None and not change.done:
            held |= set(change.ids)  # a settee being changed, till it is hoisted (package 75)
        lateens = self.lateen_change
        if lateens is not None and not lateens.done:
            held |= set(lateens.ids)  # a lateen being shifted, till it is set (package 90)
        return held

    def lateen_way(self) -> float | None:
        return float(self.speed_at_helm)  # at "helm's a-lee", as `advance` is given it

    def give_course(self, course_deg: float, full_and_by: bool) -> None:
        """A course handed to the tack in hand (package 37m): steered when she is round."""
        if self.steer is None:
            self.steer = CourseToSteer({})
        self.steer.give(course_deg, full_and_by)
        self.given_paying_off = self.phase == "pay_off"

    # -- the vessel's way ------------------------------------------------------------

    def way_gone_speed(self) -> float:
        """The speed below which her way is gone, m/s: the larger of a fraction of her
        speed at helm's a-lee and so many of her lengths a minute (the file's timing)."""
        fraction = self.timing_value("way_gone_fraction", 0.25)
        per_min = self.timing_value("way_gone_lengths_per_min", 1.0)
        return max(fraction * self.speed_at_helm, per_min * self.ship.hull.length / 60.0)

    def old_side(self, weather: bool) -> str:
        """The old tack's weather or lee side by name."""
        weather_side = "starboard" if self.sign > 0 else "larboard"
        lee_side = "larboard" if self.sign > 0 else "starboard"
        return weather_side if weather else lee_side

    def _boom_words(self) -> str:
        return names_of_sails(self.ship, self.booms) if self.booms else ""

    def _through_words(self) -> str:
        """Her line as her head comes through the wind after she hung in stays: what her own
        canvas does (the lead's nudges 286 and 287, the xebec's finding 2). Her head sails held
        to windward (`_hang`) are aback and pay her off: her jibs as "the head sails", as before,
        or a lateen held with them named (the polacre's fore lateen, her jibs furled); with none,
        her after sail hauled over to windward is let draw on the new tack, as it is here, and is
        said so. Before, every ship was told "the head sails aback pay her off", the xebec too,
        who has no head sail."""
        if self._jibs():
            return "Her head is through the wind; the head sails aback pay her off."
        if self.heads:
            names = names_of_sails(self.ship, self.heads)
            verb = "pay" if len(self.heads) > 1 else "pays"
            return f"Her head is through the wind; {names} aback {verb} her off."
        if self.booms:
            names = names_of_sails(self.ship, self.booms)
            verb = "are" if len(self.booms) > 1 else "is"
            return f"Her head is through the wind; {names} {verb} let draw on the new tack."
        return "Her head is through the wind."

    def _jibs(self) -> list[Sail]:
        """The head sails among the sheets eased at helm's a-lee: not the polacre's fore lateen,
        which is eased with them (package 90, A1b) but is no jib (nudge 48)."""
        return [sl for sl in self.heads if sl.cls == "jibheaded"]

    def _boom_names(self, sails: list[Sail]) -> str:
        """'foresail': sails by name, the article dropped, for a sheet's words."""
        return names_of_sails(self.ship, sails).replace("the ", "", 1)

    def _after_swing_s(self) -> float:
        """The after swing's time at "mainsail haul", before the weather and the hands: the
        short after swing, ``light_after_swing_s``, when every after yard is on a schooner's
        mast (`Ship.on_schooner_mast`: a topsail schooner's main topsail, the *Neufchatel*'s
        main topgallant), else ``brace_s``. Package 75, the lead's ruling 1 of 2026-11-06 on
        place 2's timing, after Luce 1884 p. 417: the after yards hauled with the wind ahead
        or a point on the bow, "for then the wind on the weather leeches of the sails forces
        them around smartly", before the head yards and never with them. The swing is the
        same `YardSwing`, its time shorter, and "let go and haul" still waits on it. Read
        for a schooner's light yards alone: a brig's and a frigate's after yards swing in
        ``brace_s`` as before (the lead's), and so does an after list with a yard on a mast
        that has a lower yard among it, whose heavy yards rule the time (judgement; no rig
        filed or in memory has one)."""
        brace_s = self.timing_value("brace_s", 45.0)
        if self.after and all(self.ship.on_schooner_mast(y) for y in self.after):
            return self.timing_value("light_after_swing_s", 20.0)
        return brace_s

    def _courses_drawing(self) -> tuple[bool, bool]:
        """Her fore course and her main course, each drawing or not, for the words of the tack
        (`_haul_words`). Of her courses as her file names them (its "courses" group, as the
        gale's reduction reads them, `orders.storm._after_sail_lines`), the main course is the
        one on the foremost of the after yards' masts (`Ship.mast_of`): the main course of a
        ship and of a brig; a schooner's main crosses none, so hers is never set. The fore course
        is any other (in every rig filed or in memory the one on her fore, her "courses" holding
        no third). The bilander's settee, bent on her main in the course's place and named her
        mainsail (`tests/rig_fixtures.py`, her main yard dry), is in her "courses" but is no course
        hauled at the order: it is kept drawing as a ship's mizen is, its tack not risen, and
        changed last (D3(b); `SetteeChange`, package 75, B3.3), so it counts for neither. A
        course is drawing when it is set or goose-winged, its weather clew down and drawing, as
        the readings count a sail drawing (judgement: the ruling's "none bent, or hauled up"
        names neither); hauled up or in the gear, furled, loosed, blown out, unbent, or its
        yard shot away or sent down, it is not."""
        ship = self.ship
        masts = [m for m in (ship.mast_of(y) for y in self.after) if m is not None]
        main_mast = max(masts, key=lambda m: m.x_m) if masts else None
        fore_set = main_set = False
        for sid in ship.groups.get("courses") or []:
            sl = ship.sails.get(sid)
            if sl is None or sl.settee:
                continue
            yard = ship.yard_of(sl)
            standing = yard is None or not (yard.wrecked or yard.sent_down)
            drawing = standing and (
                sl.is_set or (sl.state is SailState.GOOSE_WINGED and not sl.wrecked)
            )
            if not drawing:
                continue
            if main_mast is not None and ship.mast_of(sl) is main_mast:
                main_set = True
            else:
                fore_set = True
        return fore_set, main_set

    def _risen_course_mast(self) -> str:
        """The mast word of the course risen apart at "let go and haul" (`fore_rise`): the course
        drawing on a mast of her head yards, "fore" on a ship and a brig; on the polacre, whose
        head yards are her main's behind her lateen fore (`head_yards_abaft_a_bare_mast`), held
        aback in a fresh breeze, "main" (the lead's nudge 263: "Rise fore tack and sheet." was said
        of the polacre of war, who has no fore course)."""
        ship = self.ship
        masts = {id(m) for m in (ship.mast_of(y) for y in self.head) if m is not None}
        for sid in ship.groups.get("courses") or []:
            sl = ship.sails.get(sid)
            mast = ship.mast_of(sl) if sl is not None else None
            if mast is not None and id(mast) in masts and sl.is_set:
                return mast.id.split(".", 1)[0]
        return "fore"

    def _haul_words(self) -> str:
        """The order as the after yards are hauled, after Luce 1884 pp. 416-417: "RISE TACKS AND
        SHEETS!", the fore and main tacks and sheets let go and the courses' clews hauled up by
        the clew-garnets, then "Haul taut! MAINSAIL HAUL!"; and when "the mainsail is not set,
        to haul the after yards, order— MAIN-TOPSAIL HAUL!" (p. 417, the line's first word lost
        to the scan; p. 446, the mainsail hauled up, "a late 'maintopsail haul'"). Package 75,
        the lead's ruling 2 of 2026-11-06: "Main-topsail haul!" for every ship whose main
        course is not set (none bent, or hauled up), "Rise tacks and sheets. Mainsail haul."
        kept for both courses set. Her courses are read by `_courses_drawing`.

        The word's two cases, the lead's ruling (2) of 2026-11-07 (B3.4b), each course risen
        apart by its name as Luce rises it: (a) her fore course set and her main not, the haul
        is "Main-topsail haul" alone, the fore tack kept fast, and it is risen apart before the
        head yards are hauled, "Rise fore tack and sheet. Let go and haul." (the tick's
        `fore_rise`: Luce 1884 p. 421, under double-reefed topsails, "RISE FORE TACK AND SHEET!
        and when the after sails fill, Haul well taut! LET GO AND HAUL!"; p. 428, the fore tack
        "should not be eased until after 'mainsail haul'"; p. 446, the mainsail hauled up, "RISE
        FORE TACK! and LET GO AND HAUL!"); (b) her main course set and her fore not, "Rise main
        tack and sheet. Mainsail haul" (p. 417, "RISE MAIN TACK AND SHEET!" with the fore tack
        kept fast; p. 421; p. 446). With neither set, "Main-topsail haul" alone, every course's
        clews being up already and nothing to rise (Luce's own gloss of the order). The order
        names the haul of the after yards, not a sail (the lead's ruling (2)(c): p. 417 gives it
        whenever the mainsail is not set, p. 446 with it hauled up), so the *Neufchatel*'s main
        topgallant yards and a schooner's main topsail yard are hauled by it, no source giving a
        schooner's own word; and the bilander's after yards by it at every tack, "none bent"
        meaning no square course bent to her dry main yard (the ruling's (2)(d)): her fore
        course set, her line is "Main-topsail haul." and "Rise fore tack and sheet. Let go and
        haul." after it, as any ship's with her mainsail hauled up."""
        fore, main = self._courses_drawing()
        if not main:
            return "Main-topsail haul"
        return f"{'Rise tacks and sheets' if fore else 'Rise main tack and sheet'}. Mainsail haul"

    def begin(self, words: dict[str, Any]) -> None:
        # the studding sails first, if any are set or their booms out (spec 3b §7)
        studding = StuddingSailsIn(self.ship)
        if studding.needed:
            self.studding = studding
            self.phase = "in_studding_sails"
            self.note(studding.begin_words())
            return
        self._go_about()

    def _go_about(self) -> None:
        """Ready about; or, put about for a course from off the wind (package 37m), luffed
        up and braced up first and then put about as from close-hauled: Luce's tack
        begins by the wind (1866, ch. XXIV, 'Tacking'), and the tack ordered by its own
        word is refused off the wind ("bring her by the wind before going about",
        `tack.yaml`); bringing her to it first for a course is judgement.

        So is a tack ordered by its own word and let through with the true wind abaft her beam,
        her sheets eased for a reach (package 90, X-9; the lead's nudge 298): the refusal reads her
        luff as she is sheeted, and passed her. Before, she was put about from there and missed
        stays, the owner's xebec every time. Every ship refused is refused as she was."""
        given = self.steer is not None and self.steer.given
        ready = _by_the_wind_now(self.ship) if given else not _wind_abaft_the_beam(self.ship)
        if ready:
            self._ready_about()
            return
        self.t = 0.0
        dyn = self.ship.dyn
        sign = 1.0 if dyn.tack == "starboard" else -1.0
        sharp = sharp_up_targets(self.ship, self.head, self.after)
        yards = self.head + self.after
        self.swing = YardSwing(
            yards,
            [sign * sharp.get(y.id, y.brace_limit) for y in yards],
            self.timing_value("brace_s", 45.0),
        )
        # the helmsman luffs her up full and by; the heading she comes to is close-hauled
        dyn.helm_mode = HelmMode.FULL_AND_BY
        ch = close_hauled_true_angle(self.ship)
        dyn.target_heading = units.wrap_2pi(estimated_wind_from(self.ship) - sign * ch)
        dyn.steady = False
        self.by_wind_drawn = False
        self.phase = "by_the_wind"
        # braced up only where she works her braces (package 90, A2: `braces_worked`)
        worked = braces_worked(self.ship)
        luff = "Luff up and brace up" if worked else "Luff up"
        self.note(f"{luff}: she is brought by the wind to go about.", "helm.order")

    def _by_the_wind(self, dt: float, wind: Wind, factor: float) -> None:
        """Luffing up to go about: the yards braced up and the sheets drawn for the wind
        she comes to; ready about when she is by the wind or `by_the_wind_s` has passed."""
        self.t += dt
        ship = self.ship
        if not self.by_wind_drawn:
            self.by_wind_drawn = True
            sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
            sails = head_sails(ship) + boom_sails(ship) + shifted_sails(ship)
            # her whole lateens and her dipping lugs with them (package 90, X-9), which were left
            # eased for the reach: the lugger was kept at 98 degrees by them, not luffed at all
            sails += [sl for sl in whole_lateens_set(ship) + dipping_lugs(ship) if sl not in sails]
            draw_sheets(
                ship, sails, _lee_name(sign), full_and_by_apparent(ship, wind, ship.dyn.speed)
            )
        braced = self.swing is None or self.swing.advance(dt, factor)
        late = self.t >= self.timing_value("by_the_wind_s", 120.0)
        # ordered by its own word she was luffed for the wind abaft her beam, and is up when it is
        # not; for a course, when she is by the wind as that is read
        given = self.steer is not None and self.steer.given
        if (
            braced and _by_the_wind_now(ship) and (given or not _wind_abaft_the_beam(ship))
        ) or late:
            self.swing = None
            self._ready_about()

    def _read_her_build(self) -> None:
        """Her head yards abaft a bare foremast (`head_yards_abaft_a_bare_mast`), read once at
        "ready about" with the mean true wind her people feel (`tack_wind_kn`; the lead's nudge
        200): under `READING_TACK_KN` they are swung with her after yards at "mainsail haul", the
        yards under her bowsprit, if any, still her head yards (nudge 177); at and over it they
        are held aback in stays as a ship's head yards are, and the wind is kept for her line
        (`held_aback_kn`). Read with no wind known, her build alone decides. Every other ship's
        yards are as `head_and_after_yards` gives them."""
        ship = self.ship
        if not head_yards_abaft_a_bare_mast(ship, self.head):
            return
        kn = tack_wind_kn(ship)
        if kn is not None and kn >= READING_TACK_KN:
            self.held_aback_kn = kn
            return
        swung = [y for y in self.head if not ship.under_bowsprit(y)]
        self.head = [y for y in self.head if ship.under_bowsprit(y)]
        self.after = swung + self.after

    def _read_the_shift(self) -> None:
        """Her lateens shifted in stays by the order (`lateen_plan`'s "shift"), read once at
        "ready about" with the mean true wind her people feel, where her head yards are not held
        aback (`held_aback_kn`, whose line names the order that leaves them already): at and over
        `READING_TACK_KN` the wind is kept for her line (`shifting_kn`)."""
        if self.held_aback_kn is not None or not (self.lateen_plan or {}).get("shift"):
            return
        if self.params.get(STAYS_WARNED):
            return  # said at the order, with its strong wind: warned once
        kn = tack_wind_kn(self.ship)
        if kn is not None and kn >= READING_TACK_KN:
            self.shifting_kn = kn

    def _say_slow_shift(self) -> None:
        """Her line at "ready about" where the order shifts her whole lateens in stays in a fresh
        breeze or more and her head yards are not held aback (`_read_the_shift`): the cause, and
        the order that serves (`slow_shift_words`)."""
        assert self.shifting_kn is not None
        kn = round(self.shifting_kn)
        strength = units.describe_wind_strength(units.knots_to_ms(kn))
        self.ship.note(
            "notable",
            "ship.tack_warned",
            f"The wind {kn} knots, {strength}: {slow_shift_words(self.ship)}.",
            self.ship.name,
            data={"wind_kn": round(self.shifting_kn, 1), "reading_tack_kn": READING_TACK_KN},
        )

    def _say_held_aback(self) -> None:
        """Her line at "ready about" where her build is read and the wind is a fresh breeze or
        more (`READING_TACK_KN`): what she will do, true for her (the lead's nudges 200 and 204,
        where the lateen's line at the order said "she is put in stays as ordered", which is no
        longer said of her: `orders.verbs._warn_lateen_in_stays`). The wind as said, in whole
        knots, and its words read from them."""
        assert self.held_aback_kn is not None
        kn = round(self.held_aback_kn)
        strength = units.describe_wind_strength(units.knots_to_ms(kn))
        words = HELD_ABACK_WORDS
        if (self.lateen_plan or {}).get("shift"):
            # the order given shifts her lateens: the one that leaves them is named (nudge 263)
            words = f"{HELD_ABACK_WORDS[:-1]}; {LEAVE_LATEENS_SERVES}."
        self.ship.note(
            "notable",
            "ship.tack_warned",
            f"The wind {kn} knots, {strength}: {words}",
            self.ship.name,
            data={"wind_kn": round(self.held_aback_kn, 1), "reading_tack_kn": READING_TACK_KN},
        )

    def _ready_about(self) -> None:
        self.t = 0.0  # the stays are timed from "ready about"
        end_lying_to(self.ship)  # a ship going about is hove to no longer (package 37f)
        dyn = self.ship.dyn
        self.sign = 1.0 if dyn.tack == "starboard" else -1.0
        self.bowlined = bowlines_hauled(self.ship)
        self.old_heading = dyn.heading
        self.speed_at_helm = dyn.speed
        self._read_her_build()
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = units.wrap_2pi(dyn.heading + self.sign * 12 * POINT)
        dyn.steady = False
        self.phase = "helm_down"
        # "Helm's a-lee!" and the head sheets eased off (Luce 1866, ch. XXIV, 'Tacking':
        # the head sheets let go as the helm goes down; eased right off here rather than
        # let fly, see `ease_off_sheets`); the spanker sheet hauled aft "as the sail
        # lifts"; a sloop's main sheet the same ("trim aft the main sheet", Luce 1884,
        # ch. XXXIV)
        self.heads = head_sails(self.ship)
        self.booms = boom_sails(self.ship)
        # a settee is kept drawing as a ship's mizen is (package 75; D3(b), Ext §5.5): its
        # sheet hauled aft at helm's a-lee with the boom sails, held over to windward with
        # them if she hangs, eased off with them if she misses, and drawn on the new tack
        # with them, its yard on the old side until it is changed last (`SetteeChange`)
        self.booms += [sl for sl in settees(self.ship) if sl not in self.booms]
        if whole_lateens(self.ship):
            # package 90, A1b (Design-Package90-Engine.md §2.3 item 5): which lateens are shifted
            # in stays and which left, by the order's clause or her practice; the aftermost one,
            # with a mast before it, hauled aft as a ship's mizen is; a foremost one before a
            # square main eased with the head sheets and drawn at "let go and haul"
            self.lateen_plan = lateen_plan(self.ship, self.params, "stays")
            aft = aft_lateen(self.ship)
            if aft is not None and aft not in self.booms:
                self.booms.append(aft)
            fore = fore_lateen_before_square(self.ship)
            if fore is not None and fore not in self.heads:
                self.heads.append(fore)
        self.shifted = shifted_sails(self.ship)
        ease_off_sheets(self.ship, self.heads)
        sheets_to(self.ship, self.booms, None, None)
        words = "Ready about. Helm's a-lee"
        if self._jibs():
            words += "; ease off the head sheets"
        elif self.heads:
            # the polacre's fore lateen alone, her jibs furled: named, not "the head sheets"
            # (package 90, the lead's nudge 48, item 5; the lateens' road, never today's ships)
            words += f"; ease off the {self._boom_names(self.heads)} sheet"
        if self.booms:
            words += f"; haul aft the {self._boom_words().replace('the ', '')} sheet"
            if any(sl.cut_at_mast for sl in self.booms):
                # the mizen course on its yard (package 75): "brace the bowline quite to
                # leeward" (Steel 1794 vol. II p. 316), words for a line no order works
                words += " and brace the bowline to leeward"
            if any(sl.settee for sl in self.booms):
                # the settee's heel rope, its ourse (Lescallier 1791 p. 390, the English
                # bowline), braced to leeward as the helm goes down (Bourdé 1765 p. 87; Steel
                # 1794 vol. II p. 316, of a ship's mizen): words for a line no order works
                words += " and brace the ourse to leeward"
        # a lugger's dipping lugs come down as she goes about (package 43b); never a settee
        self.dip = LugDip(self.ship)
        lowered = self.dip.lower()
        if lowered:
            words += f"; {lowered}"
        if self.lateen_plan is not None:
            words += lateen_plan_words(
                self.ship, self.lateen_plan, "stays", self.params
            )  # package 90, A1b
        elif isinstance(self.params.get("lateens"), dict) and has_whole_lateen(self.ship):
            # every whole lateen taken in: the clause's lateens said, not set (nudge 48)
            words += lateen_plan_words(self.ship, {}, "stays", self.params)
        self.note(words + ".", "helm.order")
        if self.held_aback_kn is not None:
            self._say_held_aback()
        self._read_the_shift()
        if self.shifting_kn is not None:
            self._say_slow_shift()

    def _lugs_down(self) -> bool:
        """The dipping lugs not yet hoisted again (package 43b), or a settee not yet changed
        round and hoisted (package 75), or a whole lateen not yet shifted round its mast (package
        90, A1b): she is not tacked till it is up."""
        if self.settee_change is not None and not self.settee_change.done:
            return True
        if self.lateen_change is not None and not self.lateen_change.done:
            return True
        return self.dip is not None and not self.dip.done

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        if self.phase == "in_studding_sails":
            assert self.studding is not None
            if self.studding.advance(dt, factor):
                self.note(self.studding.end_words())
                self._go_about()
            return
        if self.phase == "by_the_wind":
            self._by_the_wind(dt, wind, factor)
            return
        if self.phase == "pay_off":
            self._pay_off(dt, wind, factor)
            return
        self.t += dt
        dyn = self.ship.dyn
        rel = wind_rel(self.ship, wind)
        self._watch_the_stern(rel)
        ch = close_hauled_true_angle(self.ship)
        brace_s = self.timing_value("brace_s", 45.0)
        if self.dip is not None:
            self.dip.advance(dt, factor, full_and_by_apparent(self.ship, wind, self.speed_at_helm))
        if self.settee_change is not None:
            awa = full_and_by_apparent(self.ship, wind, self.speed_at_helm)
            self.settee_change.advance(dt, factor, awa)
        if self.lateen_change is not None:  # package 90, A1b
            awa = full_and_by_apparent(self.ship, wind, self.speed_at_helm)
            self.lateen_change.advance(dt, factor, awa)
        if self.phase == "missed":
            # the yards squared as a brace, with hands and time; then she has missed stays
            assert self.squaring is not None
            squared = self.squaring.advance(dt, factor)
            if squared and not self._lugs_down():
                self.fail(self.miss_reason)
            return
        if not self.through and self.sign * rel < 0 and abs(rel) < math.pi / 2:
            self.through = True
            if self.dip is not None and self.dip.ids:
                # through the wind: the lugs dipped round to the new lee side (package 43b)
                self.dip.dip(self.old_side(weather=True), self.timing_value("dip_s", 90.0))
                self.note(f"Dip the {self.dip.names()}; shift the tacks to the weather bow.")
            if self.hung:
                self.note(self._through_words())
                # the boom no longer held over: its sail draws on the new tack
                sheets_to(self.ship, self.booms, None, None)
        if not self.through:
            # her way is gone when she has made less than `way_gone_speed` for
            # `hang_after_s`: a dip as she comes head to wind is the ordinary tack
            if dyn.speed < self.way_gone_speed():
                self.way_gone_since = self.t if self.way_gone_since is None else self.way_gone_since
            else:
                self.way_gone_since = None
            way_gone = (
                self.way_gone_since is not None
                and self.t - self.way_gone_since >= self.timing_value("hang_after_s", 15.0)
            )
            if not self.hung and way_gone:
                if abs(rel) > POINT and self.phase == "helm_down":
                    # "should she come to a stand, and fall off before the after yards
                    # are swung" (Luce 1866): a plain miss
                    self._miss_stays("she lost her way before her head came up to the wind")
                    return
                self._hang()
            elif self.hung:
                assert self.way_gone_at is not None
                if self.t - self.way_gone_at > self.timing_value("stays_timeout_s", 180.0):
                    self._miss_stays("she hung in stays and would not come round")
                    return
                if self.sign * rel > 2 * POINT:
                    self._miss_stays("she fell off on the old tack")
                    return
            elif self.t > 3.0 * self.timing_value("stays_timeout_s", 180.0):
                self._miss_stays("she hung in stays and would not come round")
                return
        if self.phase == "helm_down":
            if self._time_to_haul(rel) or self.through:
                self.phase = "mainsail_haul"
                # "The lee braces and the bowlines are let go, and the yards swung
                # around briskly by the weather braces" (Luce 1884, ch. XXIV, 'Tacking');
                # the staysails' sheets abaft the fore mast let go, to be shifted over
                # (Lever 1808, p. 78)
                bowlines = let_go_bowlines(self.ship)
                let_fly_sheets(self.ship, self.shifted)
                if self.after:
                    haul = self._haul_words()
                    self.note(f"{haul}; let go the bowlines." if bowlines else f"{haul}.")
                    fore, main = self._courses_drawing()
                    if fore and not main:
                        # the fore tack kept fast, to be risen apart at "let go and haul"
                        # (package 75, B3.4b; Luce 1884 pp. 421, 428 and 446)
                        self.fore_rise = True
                elif bowlines:
                    self.note("Let go the bowlines.")
                self.swing = YardSwing(
                    self.after,
                    [-self.sign * y.brace_limit for y in self.after],
                    self._after_swing_s(),
                )
        if self.phase == "mainsail_haul":
            assert self.swing is not None
            if self.swing.advance(dt, factor) and self.through:
                self.phase = "let_go_and_haul"
                # the head yards to the final trim: the after yards stand sharper
                # (spec 3b §2.2, Fincham art. 94); the head sheets drawn on the new tack
                # ("Draw jib!", Luce 1884: "trim aft the head sheets"): the head sheets and
                # the boom's sheet trimmed on the new tack's lee side for the full-and-by
                # wind she is coming to (the deck's reading lags as her head passes the
                # wind). Flat aft they stall her: a spanker or a main kept flat holds her
                # head up while the head yards come round ("if she flies up into the wind,
                # let go the main sheet", Luce 1866, 'Tacking'), and the brig with her head
                # sheets flat made a knot and a half at four points off after seven minutes
                # (package 32e); trimmed for the wind, three and a half knots.
                new_lee = self.old_side(weather=True)
                self._draw_on_new_tack(new_lee, wind)
                left = self._draw_lateens_over(new_lee, wind)  # package 90, A1d
                aft = aft_lateen(self.ship) if self.lateen_plan is not None else None
                if aft is not None and not head_sails(self.ship):
                    # with no head sail set the aftermost lateen is eased as she pays off on the
                    # new board, as a ship's spanker is, and drawn when she has (package 90, A1b;
                    # measured on the bare xebec, Design-Package90-Engine.md §2.2a: 192 m lost
                    # against 1,064; JUDGEMENT on the act); eased on the new lee, which the
                    # deck's reading has not yet (A1d: a whole lateen keeps its sheet's side)
                    ease_off_sheets(self.ship, [aft], new_lee)
                    self.mizen_eased = True
                draw = " Draw jib; trim aft the head sheets." if self._jibs() else ""
                drawn_lateens = [sl for sl in self.heads if is_whole_lateen(sl)]
                if drawn_lateens and draw:
                    # the fore lateen drawn with the jibs, named with them (the lead's nudge 60,
                    # item 6: "Draw jib; trim aft the head sheets; draw the mizen on the mast."
                    # named every sail but the polacre's foresail; JUDGEMENT on the words)
                    sheets = "sheet" if len(drawn_lateens) == 1 else "sheets"
                    draw = (
                        " Draw jib; trim aft the head sheets and the "
                        f"{self._boom_names(drawn_lateens)} {sheets}."
                    )
                elif self.heads and not draw:
                    # the fore lateen alone drawn on the new board (package 90, nudge 48)
                    draw = f" Draw the {self._boom_names(self.heads)}; trim aft its sheet."
                # a lateen drawn with the head sheets is named there alone (the lead's nudge 53,
                # item 6: "Draw the foresail; trim aft its sheet; draw the lateens on their
                # masts" named the polacre's foresail twice)
                left = [sl for sl in left if sl not in self.heads]
                if left:
                    on = lateens_drawn_words(self.ship, left)
                    draw = f"{draw[:-1]}; {on}." if draw else f" {on[0].upper()}{on[1:]}."
                # her head yards hauled in words only where she works her braces; with no
                # square sail set and head sheets to draw she has the lugger's line; with none
                # to draw either, the helm's word, the helm given her new course now (package
                # 90, A2's second pass: "Let go and haul." whatever she had set before it; the
                # words JUDGEMENT)
                hauled = braces_worked(self.ship)
                if self.head and hauled:
                    # the fore tack kept fast at the haul is risen now, by its name, while its
                    # course still draws (package 75, B3.4b; `_haul_words`)
                    rise = self.fore_rise and self._courses_drawing()[0]
                    said = "Let go and haul." + draw
                    mast = self._risen_course_mast()
                    self.note(f"Rise {mast} tack and sheet. {said}" if rise else said)
                elif draw:
                    self.note(draw.strip())
                elif self.head:
                    self.note("Meet her with the helm.")
                sharp = sharp_up_targets(self.ship, self.head, self.after)
                self.swing = YardSwing(
                    self.head, [-self.sign * sharp[y.id] for y in self.head], brace_s
                )
                self.new_course = units.wrap_2pi(wind.direction_from + self.sign * ch)
                dyn.target_heading = self.new_course
                dyn.steady = False
        elif self.phase == "let_go_and_haul":
            assert self.swing is not None
            if self.swing.advance(dt, factor):
                self.phase = "steady"
                self.t_steady = 0.0
                # the tack's final trim: the yards braced up, the sheets trimmed for the
                # full-and-by wind of the course she is ordered to, on the new tack's lee
                # side (to the wind of the moment they come flat while she is still coming
                # round, and she stalls); the trim order and the book's tending routine
                # take them from there
                self._draw_on_new_tack(self.old_side(weather=True), wind)
                if steady_out_bowlines(self.ship, self.bowlined, -self.sign):
                    self.note("Haul taut the lifts and weather braces. Steady out the bowlines.")
                # the settee changed last, the head yards swung (package 75; D3(b), Ext §5.5:
                # "set in the lee braces fore and aft; shift the mizen", Boteler p. 163): its
                # yard lowered, passed round abaft the mast and hoisted on the new lee side
                # over `settee_dip_s` by the crew's factor; she is not tacked till it is up.
                # One whose yard hangs on the new lee side already (left on the weather side
                # before the tack, as a box-off from aback or a change cut short can leave it)
                # is to leeward of its mast now and is left as it is, as the dip order leaves
                # it (`dip_settee`'s precondition; B3.3's review)
                new_lee = self.old_side(weather=True)
                change = SetteeChange(self.ship)
                change.ids = [i for i in change.ids if self.ship.sails[i].lug_side != new_lee]
                change.done = not change.ids
                if change.ids:
                    self.settee_change = change
                    change.change(
                        new_lee,
                        self.timing_value("settee_dip_s", SETTEE_DIP_S),
                        SETTEE_DIPPED_WORDS,
                    )
                    self.note(
                        f"Dip the {change.names()}: lower the yard, pass it round abaft "
                        f"{change.masts()} and shift the tack to the weather bow."
                    )
                self._shift_lateens(new_lee)  # package 90, A1b: changed last, as the settee
        elif self.phase == "steady":
            self.t_steady += dt
            self.new_course = units.wrap_2pi(wind.direction_from + self.sign * ch)
            dyn.target_heading = self.new_course
            error = abs(units.wrap_pi(dyn.heading - self.new_course))
            steady = error <= units.deg_to_rad(self.timing_value("steady_deg", 5.0))
            paid_off = self._paid_off(wind, ch)
            if self.mizen_eased and paid_off:
                # she has paid off: the aftermost lateen drawn on the new board (package 90)
                self.mizen_eased = False
                aft = aft_lateen(self.ship)
                if aft is not None:
                    awa = full_and_by_apparent(self.ship, wind, self.speed_at_helm)
                    draw_sheets(self.ship, [aft], self.old_side(weather=True), awa)
            timeout = self.timing_value("steady_timeout_s", 120.0)
            if (
                not steady
                and self.t_steady >= timeout
                and self._lateen_rig()
                and not paid_off
                and self.t_steady < timeout + self.timing_value("stays_timeout_s", 180.0)
            ):
                return  # a lateen rig waits for her to pay off (package 90, A1b; ruled)
            if (steady or (self.t_steady >= timeout)) and not self._lugs_down():
                if has_whole_lateen(self.ship) and self.sign * rel > 2 * POINT:
                    # ended with the wind on her old side past two points, as the hung tack's
                    # miss reads it: she has not come round and has missed stays, said in the
                    # game's own words, her lateens then said where they lie (`words`; the
                    # lead's nudge 51, item 4: the polacre probe ended "Tacked; braced up on the
                    # starboard tack, ... but she has not paid off: she lies 143° off the wind",
                    # her yards shifted to the bad hand). On a hull with a whole lateen only, so
                    # that no other ship's end moves (package 75, B3.4b, names the tack she
                    # lies on); read at the end, so that a tack fallen back that comes round
                    # before it is a tack, as before
                    self._miss_stays("she fell off on the old tack")
                    return
                if not steady and not has_whole_lateen(self.ship):
                    # package 125, C: a tack that ends by the timeout with her fallen back on
                    # her old tack, or lying with her head in the wind, has not come round, and
                    # is not said to have (the brig in twenty knots came through the wind,
                    # gathered sternway and fell back through it on to her old tack, and was
                    # logged "Tacked; braced up on the starboard tack"). Read at the end, as the
                    # whole lateen's is above, so that a tack that comes round before it is a
                    # tack; a missed stay's words, severity and recovery
                    if self.sign * rel > 2 * POINT:
                        self._miss_stays("she came through the wind and fell back on her old tack")
                        return
                    if abs(rel) <= 2 * POINT:
                        self._miss_stays("she lies in irons, her head in the wind")
                        return
                if not (self.steer is not None and self.steer.given):
                    # the end's line says how she lies, on a hull with a whole lateen (nudge 48)
                    lies = self._how_she_lies_words(wind, ch)
                    if lies:
                        self.not_paid_off = lies
                if not steady:
                    # ended by the timeout, not steady on her course: the line names the tack
                    # she lies on, read from her (package 75, B3.4b; `words`)
                    self.timed_out = True
                if self.steer is not None and self.steer.given:
                    self._to_the_course(wind)
                else:
                    self.finish()

    # -- the whole lateens (package 90, A1b) -----------------------------------------------

    def _shift_lateens(self, new_lee: str) -> None:
        """The lateens her plan shifts in stays begun, once her head is through the wind and her
        head yards swung (changed last, as a settee is): each to be shifted that hangs off the
        new lee (`LateenChange`); one on the new lee already, left on the weather side before the
        tack, is to leeward of its mast now and is let be. The plan is read again here, so that a
        practice set while she is in stays, before her change has begun, is the one this tack
        reads (Design-Package90-Engine.md §2.3 item 3); the order's clause stands over it."""
        if self.lateen_plan is None:
            return
        plan = self.lateen_plan = lateen_plan(self.ship, self.params, "stays")
        ids = [i for i in plan.get("shift") or [] if self.ship.sails[i].lug_side != new_lee]
        if not ids:
            return
        change = LateenChange(self.ship, ids, new_lee)
        said = change.begin(lateen_change_s_per_m())
        if said:
            self.lateen_change = change
            self.note(said)

    def _draw_lateens_over(self, new_lee: str, wind: Wind) -> list[Sail]:
        """At "let go and haul" every whole lateen still set has its sheet drawn over to the new
        lee with the head sheets (package 90, A1d; Design-Package90-Engine.md §2.4.3a): through
        the wind its cloth lies aback against its mast on the old side, and drawn it fills, on
        the bad hand where its yard is left, until it is changed at the swing's end or by order.
        Returns those its order or her practice leaves there, for the line's words."""
        lats = whole_lateens(self.ship)
        if not lats:
            return []
        draw_sheets(
            self.ship, lats, new_lee, full_and_by_apparent(self.ship, wind, self.speed_at_helm)
        )
        leave = set((self.lateen_plan or {}).get("leave") or [])
        return [sl for sl in lats if sl.id in leave and sl.lug_side not in (None, new_lee)]

    def _watch_the_stern(self, rel: float) -> None:
        """Whether the wind has crossed her stern since her order (fault 85, the lead's nudge 177):
        a ship that falls back, goes round before the wind and comes to the new tack by the stern
        has missed stays and worn, and the end's line says so (`words`; before it, "Tacked", as
        the polacre's builder found her, her report §3.3 at 2f238160). Read from the wind on her
        each tick, `rel` (radians), its side against her old tack: abaft her beam on one side and
        then on the other, the wind has crossed her stern; forward of the beam the side is
        forgotten, so that a ship that falls off on the old tack and comes up again is not said to
        have worn. Read each tick until her end: one paying off on the new tack to a course abaft
        her beam has the wind on the new side alone, and is not said to have worn."""
        if abs(rel) <= math.pi / 2.0:
            if self.aft_side:
                self.aft_side = 0.0
            return
        side = 1.0 if self.sign * rel > 0.0 else -1.0
        if self.aft_side and side != self.aft_side:
            self.by_the_stern = side < 0.0  # crossed to the new tack's side, or back again
        if side != self.aft_side:
            self.aft_side = side

    def _lateen_rig(self) -> bool:
        """A rig of whole lateens: a whole lateen set and no square sail (package 90, A1b: the
        lead's ruling, keyed on a whole lateen only, so that no other rig's end moves)."""
        return bool(whole_lateens(self.ship)) and not any(
            sl.cls == "square" and sl.is_set for sl in self.ship.sails.values()
        )

    def _paid_off(self, wind: Wind, ch: float) -> bool:
        """Her head paid off to within `LATEEN_PAID_OFF_DEG` of full and by on the new board."""
        rel = wind_rel(self.ship, wind)
        return -self.sign * rel >= ch - units.deg_to_rad(LATEEN_PAID_OFF_DEG)

    def _how_she_lies_words(self, wind: Wind, aim: float, to_it: bool = False) -> str:
        """The end's words on a hull that carries a whole lateen, set or not (the lead's nudge 48,
        item 5: the end's line says what she is): ', but she has not paid off: ...' where her
        head is short of `aim` (her angle off the wind the line claims: full and by on the new
        board, or the course ordered) by more than `LATEEN_PAID_OFF_DEG`, and ', but she has
        fallen off: ...' where it is past it by more; "" within it, and on every other hull, whose
        end is as it was. `to_it`, after "trimmed for the course ordered": '... not paid off to
        it', '... fallen off past it'. Before, only a rig of whole lateens alone was read, and the
        polacre probe with her jibs furled ended "braced up" forty degrees off with sternway; and
        before the lead's nudge 49, item 2, an end with a course given was not read at all."""
        if not has_whole_lateen(self.ship):
            return ""
        rel = -self.sign * wind_rel(self.ship, wind)
        margin = units.deg_to_rad(LATEEN_PAID_OFF_DEG)
        if rel < aim - margin:
            return self._not_paid_off_words(
                wind, "but she has not paid off to it" if to_it else "but she has not paid off"
            )
        if rel > aim + margin:
            return self._not_paid_off_words(
                wind, "but she has fallen off past it" if to_it else "but she has fallen off"
            )
        return ""

    def _not_paid_off_words(self, wind: Wind, how: str = "but she has not paid off") -> str:
        """', but she has not paid off: she lies three points and a half off the wind with a knot of
        way' (package 90, A1b; JUDGEMENT on the words), for a tack's end that came before she had
        (or, `how`, after she fell off past full and by): 'with a knot of sternway' going astern,
        'with no way on her' under half a knot either way (the lead's nudge 46, item 7: "with no way
        of way" was said of her going astern). Her head off the wind in points to the half point,
        as the heave-to says it (`_points_off_words`; the lead's nudge 263: "she lies 39° off the
        wind" before)."""
        from freesail.crew.model import number_words  # local import: the words' home

        off = _points_off_words(wind_rel(self.ship, wind))
        u_kn = units.ms_to_knots(self.ship.dyn.u)
        kn = round(abs(u_kn))
        knots = "a knot" if kn == 1 else f"{number_words(kn)} knots"
        if kn == 0:
            way = "no way on her"
        elif u_kn < 0.0:
            way = f"{knots} of sternway"
        else:
            way = f"{knots} of way"
        return f", {how}: she lies {off} off the wind with {way}"

    # -- the course she was put about for (package 37m) ---------------------------------

    def _to_the_course(self, wind: Wind) -> None:
        """Steady by the wind on the new tack: the course she was put about for is given
        her. Kept full and by, the helmsman sails her by the wind; a course within half a
        point of close-hauled is steered with the yards as they are; one further off the
        wind she pays off to, her yards and sheets trimmed as the wind draws aft (as
        filling away for a course does, `FillAwayScript._pay_off`)."""
        assert self.steer is not None
        new_sign = -self.sign
        heading, full_and_by = self.steer.heading(self.ship, wind.direction_from, new_sign)
        self.new_course = heading
        ch = close_hauled_true_angle(self.ship)
        if full_and_by or self.steer.off(wind.direction_from, new_sign) <= ch + 0.5 * POINT:
            _end_on_course(self.ship, self.steer, heading, full_and_by)
            # the end's line held to her state on a hull with a whole lateen, as the plain
            # order's is (the lead's nudge 49, item 2): "full and by" read against her
            # close-hauled angle, "the course ordered" against the course
            aim = ch if full_and_by else self.steer.off(wind.direction_from, new_sign)
            lies = self._how_she_lies_words(wind, aim)
            if lies:
                self.not_paid_off = lies
            self.finish()
            return
        dyn = self.ship.dyn
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = heading
        dyn.steady = False
        self.phase = "pay_off"
        self.paid_off = True
        self.pay_t = 0.0
        self.retrim_in = 0.0
        self.last_trim = False
        self.paying = None

    def _pay_off(self, dt: float, wind: Wind, factor: float) -> None:
        """Paying off to the course: the yards trimmed to the wind on her bow every
        `retrim_s` as it draws aft, and to the course's own wind at the last."""
        if self.given_paying_off:
            # a later course, and she was paying off to the one before it: to this one now
            # (carried fault 571: she was told it was given her, and ended on the other)
            self.given_paying_off = False
            self._to_the_course(wind)
            return
        ship = self.ship
        new_sign = -self.sign
        ship.dyn.target_heading = self.new_course
        self.pay_t += dt
        self.retrim_in -= dt
        if self.paying is not None and self.paying.advance(dt, factor):
            self.paying = None
        on_course = new_sign * units.wrap_pi(wind.direction_from - self.new_course)
        if self.last_trim:
            if self.paying is None:
                # trimmed for the course ordered: on a hull with a whole lateen the line says
                # where she lies if she is not on it (the lead's nudge 49, item 2)
                lies = self._how_she_lies_words(wind, on_course, to_it=True)
                if lies:
                    self.not_paid_off = lies
                self.finish()
            return
        ch = close_hauled_true_angle(ship)
        now = new_sign * wind_rel(ship, wind)
        there = now >= on_course - 0.5 * POINT
        late = self.pay_t >= self.timing_value("pay_off_timeout_s", 240.0)
        every = self.timing_value("retrim_s", 20.0)
        if there or late:
            aim = on_course if there else max(ch, min(now, on_course))
            self.last_trim = True
        elif self.retrim_in > 0.0:
            return
        else:
            aim = max(ch, min(now, on_course))
            self.retrim_in = every
        yards = self.head + self.after
        targets = [trim_angle(new_sign * aim, y.brace_limit, ch) for y in yards]
        self.paying = YardSwing(yards, targets, every)
        draw_sheets(ship, self.heads + self.booms + self.shifted, _lee_name(new_sign), aim)

    def _draw_on_new_tack(self, new_lee: str, wind: Wind) -> None:
        """The sheets drawn on the new tack's lee side, for the full-and-by wind she is
        coming to with the way she carried to "helm's a-lee" (`full_and_by_apparent`).
        Eased a point fuller "until she has way" they were tried and found wrong in this
        model, whose head sails want their working angle of attack to draw at all: the
        frigate lost a hundred and fifty metres to leeward with them so (package 32e).

        The aftermost lateen eased as she pays off (A1b, `mizen_eased`) is left eased, for
        the paid-off branch to draw: a ship with no head yards to swing came to this final
        trim a second after the ease and drew it again (the xebec's report §4 and §8,
        question 2; the lead's nudge 178, item 2, ruling (a))."""
        full_and_by = full_and_by_apparent(self.ship, wind, self.speed_at_helm)
        sails = self.heads + self.booms + self.shifted
        if self.mizen_eased:
            eased = aft_lateen(self.ship)
            sails = [s for s in sails if s is not eased]
        draw_sheets(self.ship, sails, new_lee, full_and_by)

    def _time_to_haul(self, rel: float) -> bool:
        """The moment of "mainsail haul", by how she is coming round (Luce 1884, ch. XXIV,
        'Tacking', p. 417: the after yards are hauled "with the wind ahead or a point on the
        bow"). A ship that comes round smartly, keeping `HAUL_WAY_FRACTION` of the way she had
        at "helm's a-lee", has the after yards hauled with her head a point off the wind, as
        before; one that is slack in stays, her way gone below it, has them hauled with the
        wind ahead (within `WIND_AHEAD_RAD`), so that the swung yards do not take what swing
        she has left and turn her back. What the deck reads: her way through the water now and
        at the helm's a-lee, and where the wind is. Her passing through the wind hauls them in
        any case (the caller's `self.through`).

        The second moment is a habit of the ship, said in her file (`ShipSpec.slack_in_stays`;
        the lead's ruling of 2026-11-27): her people know her slack in stays. A ship without it
        is hauled at the point whatever her way, as before package 125; of today's ship files
        the corvette's alone sets it (her builder's, by her measure; the lead's nudge 102)."""
        off = abs(rel)
        if off > POINT:
            return False
        spec = getattr(self.ship, "spec", None)
        if not getattr(spec, "slack_in_stays", False):
            return True
        if self.ship.dyn.speed >= HAUL_WAY_FRACTION * self.speed_at_helm:
            return True
        return off <= WIND_AHEAD_RAD

    def _hang(self) -> None:
        """Her way is gone within a point of the wind: she hangs in stays, and the
        recovery begins (Luce 1866, 'Tacking' and 'Missing Stays'; Luce 1884, 'Sloops')."""
        self.hung = True
        self.way_gone_at = self.t
        # the head sheets held to windward: on the old lee side, so that they are aback
        # on the new weather bow as she passes the wind and pay her head off
        sheets_to(self.ship, self.heads, self.old_side(weather=False), None)
        # the spanker's (or the main's) boom hauled well over to windward: aback at the
        # stern, it pushes the stern to leeward and her head up to the wind; an aftermost whole
        # lateen hauled to windward with them, held aback against its mast (A1b's place). A1d
        # eased it on the old lee instead, reasoning that it cannot be hauled over its mast as a
        # boom is (JUDGEMENT, no source); measured, the ease cost her stays and bought nothing,
        # so it is put back (the lead's nudge 53, item 5): of 1,536 probe tacks (the three
        # probes, 12 to 25 kn, 64 seeds a set) 22 hung, all the polacre's, and all 22 missed
        # eased and came round hauled, her mizen's yard at 0.03 to 0.17 of its rating either
        # way (docs/dev/TuningNotes.md, "the lateen hulls' list")
        sheets_to(self.ship, self.booms, self.old_side(weather=True), None)
        words = ["Her way is gone; she hangs in stays. Helm kept a-lee"]
        # her head yards, held unswung by the action, aback in words only where she works her
        # braces (package 90, A2's second pass: said of every head yard crossed before it, a
        # square sail set or none), named by their class as built (`class_word`: "the yards" on
        # a vessel of one mast, "the head yards" before it; a brig's main yards with her fore
        # gone, which the tack holds as her head yards, her after yards: its sixth commit)
        held = told_of(self.ship, self.head)
        if held and braces_worked(self.ship):
            words.append(f"the {class_word(self.ship, held)}yards aback to box her off")
        if self.heads:
            words.append("the head sheets held to windward")
        if self.booms:
            booms = self.booms
            names = names_of_sails(self.ship, booms).replace("the ", "")
            # the mizen course cut at the mast has no boom, nor has a settee or a whole lateen:
            # its sheet hauls the sail itself over (package 75; package 90, nudge 53, item 5);
            # with a boom, or for a lugger's standing lug, the words are as they were
            boomless = all(
                (sl.cut_at_mast or sl.settee or is_whole_lateen(sl))
                and self.ship.spar_of_role(sl, "boom") is None
                for sl in booms
            )
            words.append(
                f"the {names} hauled over to windward"
                if boomless
                else f"the {names} boom hauled over to windward"
            )
        self.note("; ".join(words) + ".", "helm.order")

    def _miss_stays(self, why: str) -> None:
        """Missed stays: the urgent line now; the yards squared as a brace with hands and
        time, the head sheets flattened in and the driver's sheet eased off (Luce 1866,
        'Missing Stays': "Flatten in the head sheets! ease off the spanker sheet"), the
        helm put up as an order; the evolution fails when the yards are square."""
        dyn = self.ship.dyn
        self.miss_reason = why
        self.phase = "missed"
        yards = self.head + self.after
        self.squaring = YardSwing(yards, [0.0] * len(yards), self.timing_value("brace_s", 45.0))
        if self.dip is not None and self.dip.lowered:
            # the lugs hoisted again where they lie, on the old tack's lee side (package 43b)
            self.dip.dip(self.old_side(weather=False), self.timing_value("hoist_lugs_s", 45.0))
        # the head sheets flattened in on the old tack; the boom's sheet eased right off
        sheets_to(self.ship, self.heads, self.old_side(weather=False), None)
        for sl in self.booms:
            geo = yard_trim.sheet_geometry(self.ship, sl)
            yard_trim.set_sheet_angle(self.ship, sl, geo.ceiling, None)
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = self.old_heading
        dyn.steady = False
        orders = ["Up helm"]
        # the yards squared in words only where she works her braces (package 90, A2's second
        # pass: "square the yards" of every yard crossed before it)
        if yards and braces_worked(self.ship):
            orders.append("square the yards")
        if self.heads:
            orders.append("flatten in the head sheets")
        if self.booms:
            orders.append(f"ease off the {self._boom_words().replace('the ', '')} sheet")
        # a whole lateen shifted before she fell back lies on the weather side of its mast, said
        # as she misses (the lead's nudge 51, item 4: "the mizen on the mast"); "" for every
        # other ship, and for a lateen not yet shifted
        lateens = lateens_on_the_mast_words(self.ship)
        self.ship.note(
            "urgent",
            "ship.missed_stays",
            f"Missed stays: {why}{lateens}. {'; '.join(orders)}.",
            self.ship.name,
            {"reason": why, "old_tack": self.words()["old_tack"], **self.data()},
        )

    def _settee_to_change_s(self) -> float:
        """The settee's change still to come before she is tacked (package 75; B3.3's review):
        `settee_dip_s` while a settee is set off the new lee side and its change not begun, in
        the work-seconds the other estimates use; 0 with none."""
        if self.settee_change is not None:
            return 0.0
        new_lee = self.old_side(weather=True)
        if any(sl.lug_side != new_lee for sl in settees(self.ship)):
            return self.timing_value("settee_dip_s", SETTEE_DIP_S)
        return 0.0

    def _lateens_to_change_s(self) -> float:
        """The lateens' change still to come before she is tacked (package 90, A1b): the longest
        yard's seconds by the ruled rate for those her plan shifts that hang off the new lee,
        while the change is not begun; 0 with none (the estimate counts them together)."""
        plan = self.lateen_plan
        if plan is None or self.lateen_change is not None:
            return 0.0
        new_lee = self.old_side(weather=True)
        rate = lateen_change_s_per_m()
        yards = [
            lateen_yard_m(self.ship, self.ship.sails[i])
            for i in plan.get("shift") or []
            if self.ship.sails[i].lug_side != new_lee
        ]
        return max(yards, default=0.0) * rate

    def remaining_s(self) -> float:
        brace_s = self.timing_value("brace_s", 45.0)
        swings = self._after_swing_s() + brace_s  # the after yards', then the head yards'
        settee_s = self._settee_to_change_s() + self._lateens_to_change_s()
        if self.phase == "in_studding_sails" and self.studding is not None:
            return self.studding.remaining_s() + 60.0 + swings + 30.0 + settee_s
        if self.phase == "helm_down":
            return 60.0 + swings + 30.0 + settee_s
        if self.phase == "mainsail_haul" and self.swing is not None:
            return self.swing.remaining_s() + brace_s + 30.0 + settee_s
        if self.phase == "let_go_and_haul" and self.swing is not None:
            return self.swing.remaining_s() + 30.0 + settee_s
        if self.phase == "missed" and self.squaring is not None:
            return self.squaring.remaining_s()
        if self.phase == "by_the_wind":
            return brace_s + 60.0 + swings + 30.0 + settee_s
        if self.phase == "pay_off":
            return max(0.0, self.timing_value("pay_off_timeout_s", 240.0) - self.pay_t)
        change = self.settee_change
        if self.phase == "steady" and change is not None and not change.done:
            return max(30.0, change.left_s)  # a settee being changed (package 75)
        lateens = self.lateen_change
        if self.phase == "steady" and lateens is not None and not lateens.done:
            return max(30.0, lateens.left_s())  # a whole lateen being shifted (package 90)
        return 30.0

    def words(self) -> dict[str, Any]:
        """The lines' words. The new tack is the one she was put about for, but for a tack
        ended by ``steady_timeout_s`` and not steady on her course, which names the tack she
        lies on, read from her: package 75, the lead's ruling (3) of 2026-11-07 (B3.4b), so
        that a ship fallen back on the old tack is not said to lie on the new one (the main
        topgallant's rig with her fore yards shot away, before the lead's ruling 3 of
        2026-11-06, lay 76.7 degrees off on the old tack at 1.5 kn when it said "Tacked;
        braced up on the larboard tack": B3.4)."""
        old = "starboard" if self.sign > 0 else "larboard"
        new = "larboard" if self.sign > 0 else "starboard"
        heading = self.new_course
        if self.timed_out:
            new = self.ship.dyn.tack
            # and the heading she lies on, read from her, not the course she was put about
            # for (the cold review of 2026-11-14, 5.3 item 9; package 115 D4: "Tacked; braced
            # up on the starboard tack, heading SSE (158°)" with her head at NE)
            heading = self.ship.dyn.heading
        if self.not_paid_off:
            # where the line says she lies otherwise than the course, her head and not the
            # course (the lead's nudge 51, item 3: "heading E by N (79°), but she has not paid
            # off to it: she lies 44° off the wind", the course named as her heading); said
            # only on a hull with a whole lateen (`_how_she_lies_words`)
            heading = self.ship.dyn.heading
        steer = self.steer if self.steer is not None else CourseToSteer({})
        # package 90, A2: "braced up" and "squared the yards" only where she works her braces
        # ("Tacked; braced up on the larboard tack" of the lugger before it; and of the cutter
        # with no square sail set before A2's second pass: `braces_worked`)
        braced = braces_worked(self.ship)
        said = steer.words("braced up" if braced else "", self.paid_off)
        if self.not_paid_off and said.get("braced") == "full and by":
            # not "full and by" of a ship that has not paid off (the lead's nudge 46, item 7):
            # she is through the wind on the new tack, and the line says how she lies
            said["braced"] = "through the wind"
        if self.not_paid_off and steer.course is not None:
            # nor ", full and by" nor ", the course ordered" after a course given, where she
            # lies otherwise (the lead's nudge 49, item 2): the line says how she lies
            said["course_words"] = ""
        lateens_said = lateens_on_the_mast_words(self.ship) + self.not_paid_off
        before = self._before_the_wind_words()
        if before:
            # before the wind she is braced up on no tack (the lead's nudge 240, B4): her head
            # and where the wind is, and none of the course's words nor of her falling off
            heading = self.ship.dyn.heading
            said["course_words"] = ""
            lateens_said = lateens_on_the_mast_words(self.ship)
        return {
            # come to the new tack by the stern, she has missed stays and worn (fault 85, the
            # lead's nudge 177: "Tacked" before it, whatever road she took; `_watch_the_stern`)
            "tacked": "Missed stays and wore round" if self.by_the_stern else "Tacked",
            "old_tack": old,
            "new_tack": new,
            # the end's "braced up on the larboard tack", or how she lies before the wind
            "braced_on": before or f"{said['braced']} on the {new} tack",
            "new_course": units.format_heading(heading),
            "fell_off": "Squared the yards; she fell off" if braced else "She fell off",
            # the tack she lies on as the line is said, for a tack that failed (package 133, a
            # reader's finding and the lead's ruling: come through the wind with sternway on her
            # and fallen off on the other tack, the commodore's brig of the convoy's scenario
            # was said to have fallen off "on the larboard tack" with the wind 35 degrees on
            # her starboard bow). A hull with a whole lateen is told as she was, the tack she
            # was put about from: the polacre probe, fallen back and still paying off with the
            # wind nine degrees from dead astern as the line is said, lies on that tack two
            # minutes on
            "lies_tack": old if has_whole_lateen(self.ship) else (self.ship.dyn.tack or old),
            # package 90, A1b: a whole lateen left on its mast, and an end before she paid off
            "lateens_said": lateens_said,
        } | said

    def _before_the_wind_words(self) -> str:
        """How she lies where her end finds her `BEFORE_THE_WIND_DEG` or more off the wind (the
        lead's nudge 240, B4): "she lies before the wind, the wind on her larboard quarter", in
        place of "braced up on the starboard tack", and "" short of it. The trading polacre's
        tacks that missed stays and wore round in 17 and 20 kn ended 153 to 172 degrees off,
        told "braced up on the larboard tack, ..., but she has fallen off: she lies 172° off the
        wind"."""
        world = _world_of(self.ship)
        wind_from = (
            world.wind.direction_from if world is not None else estimated_wind_from(self.ship)
        )
        rel = units.wrap_pi(wind_from - self.ship.dyn.heading)
        if abs(units.rad_to_deg(rel)) < BEFORE_THE_WIND_DEG:
            return ""
        side = "starboard" if rel > 0.0 else "larboard"
        return f"she lies before the wind, the wind on her {side} quarter"

    def data(self) -> dict[str, Any]:
        d = super().data()
        d.update(
            {
                "through_the_wind": self.through,
                "new_course": self.new_course,
                "hung_in_stays": self.hung,
                "way_gone_at_s": self.way_gone_at,
            }
        )
        if self.by_the_stern:
            d["by_the_stern"] = True  # fault 85: come round before the wind (`words`)
        if self.steer is not None:
            d.update(self.steer.data())
        return d


# ---------------------------------------------------------------------------
# Wear
# ---------------------------------------------------------------------------


class WearScript(Script):
    """Wear ship, after Luce 1866 ch. XXIV 'Wearing'.

    Up helm: the helm is ordered dead before the wind and the after yards
    are braced in as she falls off, the head yards following once the wind
    is abaft the beam. When the wind is aft, the helm is ordered to the new
    close-hauled course and all yards are braced up as she comes to. She has
    worn when steady on it. Six to twelve minutes for a frigate is the truth
    to hit; the time is set by how fast the physics turns her, not by this
    script, which only sets the targets.
    """

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.head, self.after = head_and_after_yards(ship)
        self.sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
        self.way_before = ship.dyn.speed  # by the wind, before "up helm" (for the sheets)
        self.new_course = ship.dyn.heading
        self.bowlined: list[str] = []  # sails whose bowlines were hauled out before wearing
        self.studding: StuddingSailsIn | None = None
        self.brailed: list = []  # the driver brailed up at "up helm" (package 32b)
        # package 37m: the course she is worn for, and whether her yards are trimmed for
        # it rather than braced sharp up
        self.steer = CourseToSteer(params)
        self.dip: LugDip | None = None  # package 43b: the dipping lugs
        self.settee_change: SetteeChange | None = None  # package 75: a settee lowered

    # class defaults for the fields package 37m added (a checkpoint from an earlier build)
    steer: CourseToSteer | None = None
    dip: LugDip | None = None
    settee_change: SetteeChange | None = None  # package 75, the same
    for_the_course = False
    full_and_by = False
    # package 90, A1b: set only where she has a whole lateen set (every other ship's wear pickles
    # as it did): which are shifted with the wind aft and which left, their change, and the
    # aftermost one eased at "up helm" to be hauled aft as she comes to
    lateen_plan: dict[str, list[str]] | None = None
    lateen_change: LateenChange | None = None
    mizen_eased = False
    # the lead's nudge 178, item 1: the seconds a lateen change the wear ordered was under way,
    # not counted against her limit (set only where one was)
    lateen_s = 0.0
    # A1b's other road (the lead's nudge 240; the ship session's word after a4d3bed1): worn at
    # her limit with yards short of their marks, how many of how many and the most by how much
    # in degrees, for the line (`_short_of_their_marks`; set only there)
    yards_short: tuple[int, int, int] | None = None
    # the wear's own end: her way where she has none yet, for the line (`way_yet_words`)
    way_yet = ""

    def holds(self) -> set[str]:
        held = {self.ship.name} | {y.id for y in self.head + self.after}
        held |= self._hold_settees()  # from the order (package 75, the lead's (3)(iii))
        change = self.settee_change
        if change is not None and not change.done:
            held |= set(change.ids)  # a settee lowered, till it is hoisted (package 75)
        lateens = self.lateen_change
        if lateens is not None and not lateens.done:
            held |= set(lateens.ids)  # a lateen being shifted, till it is set (package 90)
        return held | {s.id for s in after_gaff_sails(self.ship)}

    def lateen_way(self) -> float | None:
        return float(self.way_before)  # by the wind before the helm, as `advance` is given it

    def give_course(self, course_deg: float, full_and_by: bool) -> None:
        """A course handed to the wear in hand (package 37m): she comes to it."""
        if self.steer is None:
            self.steer = CourseToSteer({})
        self.steer.give(course_deg, full_and_by)

    def begin(self, words: dict[str, Any]) -> None:
        # the studding sails first, if any are set or their booms out (spec 3b §7)
        studding = StuddingSailsIn(self.ship)
        if studding.needed:
            self.studding = studding
            self.phase = "in_studding_sails"
            self.note(studding.begin_words())
            return
        self._up_helm()

    def _up_helm(self) -> None:
        self.t = 0.0  # the wear is timed from "up helm"
        end_lying_to(self.ship)  # a ship wearing is hove to no longer (package 37f)
        dyn = self.ship.dyn
        self.sign = 1.0 if dyn.tack == "starboard" else -1.0
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = units.wrap_2pi(estimated_wind_from(self.ship) + math.pi)
        dyn.steady = False
        self.phase = "bear_away"
        # "Put the helm up! Clear away the bo'lines! and as she falls off, BRACE IN THE
        # AFTER YARDS!" (Luce 1884, ch. XXIV, 'Wearing'), the spanker brailed up as the
        # helm goes up ("Brail up the spanker!", the same) and hauled out again as she comes
        # to. Package 32b: the brig, whose spanker is a fifth of her plain sail, would not
        # pay off with it set and came to on the new tack past close-hauled into the wind;
        # the driver is found by place (`after_gaff_sails`), so a fore-and-after keeps hers.
        self.brailed = after_gaff_sails(self.ship)
        for sl in self.brailed:
            sl.state = SailState.IN_THE_GEAR
        brail = f"; brail up {names_of_sails(self.ship, self.brailed)}" if self.brailed else ""
        # a settee is lowered as she bears up, passed round and hoisted on the new lee once
        # the wind is past the stern (package 75; D46(d) rule 4, Ext §5.6: a ship's mizen is
        # hauled up as she bears up and hauled out "as soon as the stern has passed the wind",
        # Steel 1794 vol. II pp. 321-322, carried over by judgement); its time starts now
        change = SetteeChange(self.ship)
        if change.ids:
            self.settee_change = change
            brail += f"; {change.lower()}"
            new_lee = "starboard" if self.sign > 0 else "larboard"
            change.change(
                new_lee, self.timing_value("settee_dip_s", SETTEE_DIP_S), SETTEE_WORE_WORDS
            )
        if whole_lateens(self.ship):
            # package 90, A1b (Design-Package90-Engine.md §2.3 items 2 and 5): which lateens are
            # shifted with the wind aft and which left, by the order's clause or her practice in
            # wearing; the aftermost, with a mast before it, eased as she bears up, as a ship's
            # mizen is hauled up, and hauled aft again as she comes to; the lateens keep drawing
            # as she bears up, their change begun only at "wind aft" (not the settee's "up helm")
            self.lateen_plan = lateen_plan(self.ship, self.params, "wearing")
            aft = aft_lateen(self.ship)
            if aft is not None:
                ease_off_sheets(self.ship, [aft])
                self.mizen_eased = True
                brail += f"; ease off the {part_name_of(self.ship, aft)} sheet"
            brail += lateen_plan_words(self.ship, self.lateen_plan, "wearing", self.params)
        elif isinstance(self.params.get("lateens"), dict) and has_whole_lateen(self.ship):
            # every whole lateen taken in: the clause's lateens said, not set (nudge 48)
            brail += lateen_plan_words(self.ship, {}, "wearing", self.params)
        self.bowlined = bowlines_hauled(self.ship)
        # the after yards braced in as she falls off, said only where the action braces some in
        # now (`told_of` its after list; the head yards follow once the wind is abaft the beam,
        # unsaid) and she works her braces, named by their class as built (`class_word`; package
        # 90, A2: the lugger, the boats, the cutter, the smack and the schooners were told to
        # before it; A2's second pass, its sixth commit, the lead's nudge 40, "the word follows
        # the deed": a brig with her fore gone, her main yards in the action's head list, has
        # none braced in now, nor one with her main gone)
        braced_in = told_of(self.ship, self.after)
        brace_in = (
            f"; brace in the {class_word(self.ship, braced_in)}yards"
            if braced_in and braces_worked(self.ship)
            else ""
        )
        if let_go_bowlines(self.ship):
            self.note(
                f"Stand by to wear ship. Up helm; clear away the bowlines{brail}{brace_in}.",
                "helm.order",
            )
        else:
            self.note(f"Stand by to wear ship. Up helm{brail}{brace_in}.", "helm.order")

    def _haul_out(self) -> str:
        """Haul out the driver brailed up at 'up helm', as she comes to; the words."""
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        words = []
        for sl in self.brailed:
            if sl.state is SailState.IN_THE_GEAR and _chain_standing(self.ship, sl):
                sl.state = SailState.SET
                words.append(f"Haul out the {part_name(self.ship, sl.id)}!")
        self.brailed = []
        return (" " + " ".join(words)) if words else ""

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        if self.phase == "in_studding_sails":
            assert self.studding is not None
            if self.studding.advance(dt, factor):
                self.note(self.studding.end_words())
                self._up_helm()
            return
        self.t += dt
        dyn = self.ship.dyn
        rel = wind_rel(self.ship, wind)
        ch = close_hauled_true_angle(self.ship)
        max_step = units.deg_to_rad(self.timing_value("brace_rate_deg_s", 1.0)) * dt / factor
        if self.lateen_change is not None and not self.lateen_change.done:
            self.lateen_s += dt
        if self.t - self.lateen_s > self.timing_value("wear_timeout_s", 900.0):
            self._at_her_limit(rel, ch, wind)
            return
        if self.phase == "bear_away":
            dyn.target_heading = units.wrap_2pi(wind.direction_from + math.pi)
            follow_wind(self.after, rel, ch, max_step)
            if abs(rel) > math.pi / 2:
                follow_wind(self.head, rel, ch, max_step)
            wind_aft = abs(rel) >= units.deg_to_rad(165.0)
            crossed = self.sign * rel < 0 and abs(rel) > math.pi / 2
            if wind_aft or crossed:
                self.phase = "come_to"
                # "when the wind is aft shift over the boom and head sheets" (Luce 1884,
                # ch. XXXIV, 'To Wear'; package 32e): every fore-and-aft sheet to the new
                # tack's lee side (the old weather side), trimmed for the wind she comes to
                new_lee = "starboard" if self.sign > 0 else "larboard"
                shift_sheets_over(self.ship, new_lee, wind, self.way_before)
                # a lugger's dipping lugs are not gybed: lowered and dipped round to the new
                # lee side as the wind comes aft (package 43b; the gybe as an evolution of
                # its own is M7's, the owner's note 7)
                self.dip = LugDip(self.ship)
                dipped = ""
                if self.dip.ids:
                    dipped = f" Lowered the {self.dip.names()} to dip them."
                    self.dip.dip(new_lee, self.timing_value("dip_s", 90.0))
                # "you have now the wind directly aft ... LAY THE HEAD YARDS SQUARE! Shift over
                # the head sheets!" (Luce 1884 p. 424), the after yards braced in as she fell
                # off (p. 423) and braced up as she comes to: with no head yards (a lugger, a
                # boat, a schooner whose fore yards are all shot away) there are none to square
                # and the words say nothing of them (package 75, the lead's ruling (3) of
                # 2026-11-07, B3.4b; "Squared the head yards" before it, whatever she had); and
                # with no braced yard at all (a lugger, a boat) none is braced up (package 90,
                # A2: "hauled out and braced up" before it, whatever she had); and where she
                # works no braces (head yards alone and no square sail set, A2's second pass:
                # `braces_worked`) she is worn by her sheets and has the lugger's words; the yards
                # squared, the action's head list, named by their class as built (`class_word`:
                # "the yards" on a vessel of one mast, "the head yards" before it; a brig's main
                # yards with her fore gone, her after yards, squared here as they followed the
                # wind abaft the beam: A2's second pass, its sixth commit, the lead's nudge 40)
                worked = braces_worked(self.ship)
                swung = told_of(self.ship, self.head)
                yards = f"{class_word(self.ship, swung)}yards"
                squared = f"Squared the {yards}; shifted" if swung and worked else "Shifted"
                braced = "; hauled out and braced up" if worked else ""
                over = self._lateens_over(new_lee, wind)  # package 90, A1d
                self.note(f"Wind aft. {squared} over the sheets{over}{braced}." + dipped)
                self._shift_lateens(new_lee)  # package 90, A1b: the lateens' change begun
        if self.dip is not None:
            self.dip.advance(dt, factor, full_and_by_apparent(self.ship, wind, self.way_before))
        if self.settee_change is not None:
            # hoisted on the new lee when its time is done and the wind is on the new side of
            # the stern (package 75; Ext §5.6): stricter than a time alone
            past = self.sign * rel < 0
            awa = full_and_by_apparent(self.ship, wind, self.way_before)
            self.settee_change.advance(dt, factor, awa, may_hoist=past)
        if self.lateen_change is not None:  # package 90, A1b
            awa = full_and_by_apparent(self.ship, wind, self.way_before)
            self.lateen_change.advance(dt, factor, awa)
        if self.phase == "come_to":
            sharp_up = -self.sign  # braced sharp up for the new tack
            course_rel = 0.0
            steer = self.steer if self.steer is not None and self.steer.given else None
            if steer is not None:
                # worn for a course (package 37m): she comes to it on the new tack, or by
                # the wind when it is not to be laid there
                self.new_course, self.full_and_by = steer.heading(
                    self.ship, wind.direction_from, sharp_up
                )
                course_rel = units.wrap_pi(wind.direction_from - self.new_course)
                self.for_the_course = (
                    not self.full_and_by and sharp_up * course_rel > ch + 0.5 * POINT
                )
            else:
                self.new_course = units.wrap_2pi(wind.direction_from + self.sign * ch)
            changed = abs(units.wrap_pi(dyn.target_heading - self.new_course)) > 1e-6
            dyn.target_heading = self.new_course
            if changed:
                # the helmsman's "steady" stands while the yards are trimmed and is said once,
                # for a course ordered or by the wind, and afresh only when the heading she
                # comes to moves (the owner's answer T-35b of 2026-12-05: with no course it was
                # made afresh each tick and said every twenty seconds while her lateens were
                # shifted, 35 times in one wear of the trader in 35 kn)
                dyn.steady = False
            error = abs(units.wrap_pi(dyn.heading - self.new_course))
            steady = error <= units.deg_to_rad(self.timing_value("steady_deg", 5.0))
            # The driver brailed up at "up helm" is hauled out as she comes to, once she is
            # by the wind: hauled out with the wind aft, the brig's (a fifth of her plain
            # sail) rounded her up through the wind before the helm could meet her.
            if steady and self.brailed:
                said = "On her course." if self.for_the_course else "By the wind."
                self.note(said + self._haul_out())
            if steady and self.mizen_eased:
                # the aftermost lateen hauled aft as she comes to, by the wind (package 90, A1b)
                self.mizen_eased = False
                aft = aft_lateen(self.ship)
                if aft is not None:
                    awa = full_and_by_apparent(self.ship, wind, self.way_before)
                    draw_sheets(self.ship, [aft], _lee_name(sharp_up), awa)
            if self.for_the_course:
                # the yards follow the wind round as she comes to the course, and are
                # trimmed to the course's own wind when she is steady on it ("When the wind
                # draws on the other beam, meet her with the helm, jib, and lee head braces
                # as she comes to", Luce 1884, ch. XXIV, 'Remarks on Wearing': braced to
                # the wind of her course, not past it)
                if steady:
                    yards = self.after + self.head
                    targets = [trim_angle(course_rel, y.brace_limit, ch) for y in yards]
                    after_done = head_done = move_toward(yards, targets, max_step)
                else:
                    follow_wind(self.after + self.head, rel, ch, max_step)
                    after_done = head_done = False
            else:
                # The after yards go sharp up at once to bring her to; the head yards
                # follow the wind, keeping their sails full, until she is by the wind.
                # (All yards end at their limits, as at milestone 2: spec 3b §2.2 asks
                # the after yards' trim of the tack's final trim and the orders only.)
                after_done = move_toward(
                    self.after, [sharp_up * y.brace_limit for y in self.after], max_step
                )
                if steady:
                    head_done = move_toward(
                        self.head, [sharp_up * y.brace_limit for y in self.head], max_step
                    )
                else:
                    follow_wind(self.head, rel, ch, max_step)
                    head_done = False
            lugs_up = self.dip is None or self.dip.done
            settee_up = self.settee_change is None or self.settee_change.done  # package 75
            lateens = self.lateen_change
            if lateens is not None and not lateens.done:
                said = getattr(lateens, "waited", False)  # a change pickled before it
                if steady and after_done and head_done and lugs_up and settee_up and not said:
                    # by the wind with all else done, she waits on her lateens alone: said once
                    # (the owner's answer T-35b: the trader stood on for up to nine minutes on
                    # her new tack with no word of why the wear was still in hand)
                    lateens.waited = True
                    lead = "On her course" if self.for_the_course else "By the wind"
                    self.note(f"{lead}; she is worn when {lateens.waiting_words()}.")
                settee_up = False  # a whole lateen not yet shifted (package 90, A1b)
            if steady and after_done and head_done and lugs_up and settee_up:
                # her way said where she has none yet (`way_yet_words`; the lead's nudges 249
                # and 251, the wear's own end): she sails on by herself from here, so she is
                # worn, and the line says no more of her way than is true at that second
                self.way_yet = way_yet_words(units.ms_to_knots(dyn.u))
                self._worn()

    def _worn(self) -> None:
        """She has worn: the sheets trimmed for the course she is worn for, or the bowlines
        steadied out, and the wear's end."""
        sharp_up = -self.sign
        if self.for_the_course:
            # a settee hoisted again is trimmed for the course with them (package 75)
            sails = head_sails(self.ship) + boom_sails(self.ship) + settees(self.ship)
            draw_sheets(self.ship, sails + shifted_sails(self.ship), _lee_name(sharp_up))
        # "When by the wind, right the helm, trim the yards, Haul taut the lifts
        # and weather braces! Steady out the bowlines!" (Luce 1884, 'Wearing')
        elif steady_out_bowlines(self.ship, self.bowlined, sharp_up):
            self.note("Haul taut the lifts and weather braces. Steady out the bowlines.")
        steer = self.steer if self.steer is not None and self.steer.given else None
        if steer is not None:
            _end_on_course(self.ship, steer, self.new_course, self.full_and_by)
        self.finish()

    def _at_her_limit(self, rel: float, ch: float, wind: Wind) -> None:
        """At her limit her heading and her way tell what she has done (the lead's nudges 178,
        item 1 (b), 186, item 3, and 240, A1, A1b and B6), `rel` the wind's bearing from her
        head. Worn (`_worn_at_her_limit`), she is told so, on the heading she is on where she has
        no course to steer, and her yards are left as they are: short of their marks for the tack
        or the course, the line says how far and names the order that braces or trims them
        (`_short_of_their_marks`; A1b's other road, the ship session's word after a4d3bed1, which
        braced them on to their marks before the line and left the seventy-four in irons in 25
        kn); her lugs, settees and lateens are left as a wear given up leaves them. Come round
        onto the new side and not worn, the line says how she lies and names the order that
        serves (`wear_come_round_words`); not come round, "she would not come round", as
        before."""
        if self._worn_at_her_limit(rel, ch):
            if not self._steady_on_her_new_course() and (
                self.steer is None or not self.steer.given
            ):
                self.new_course = self.ship.dyn.heading  # the line names her heading
            self.yards_short = self._short_of_their_marks(ch, wind)
            self._worn()
            return
        if self.phase == "come_to" and self.sign * rel < 0.0:
            least = ch - units.deg_to_rad(self.timing_value("steady_deg", 5.0))
            past = self._braced_for_the_other_tack()
            old = "starboard" if self.sign > 0 else "larboard"
            aback = (*past, old) if past is not None else None
            self.fail(
                wear_come_round_words(self.ship, rel, least, self._short_of_sharp_up(), aback)
            )
            return
        self.fail(f"she would not come round{lateen_wear_given_up(self.ship, abs(rel))}")

    def _worn_at_her_limit(self, rel: float, ch: float) -> bool:
        """At her limit, whether she has worn: come to with headway (`WAY_ON_KN`), and either
        steady on her new course (`_steady_on_her_new_course`) or by the wind on her new tack
        (`_by_the_wind_on_her_new_tack`). With no headway, or closer to the wind than her course
        by it, she has not (the lead's nudge 240, A1: the topsail-schooner off Groix in 14 kn
        was told "Wore ship; braced sharp up on the larboard tack" 42.8 degrees off with 0.29
        kn of sternway, in irons). Nor has she, by the wind, with yards still braced for the tack
        she came from (`_braced_for_the_other_tack`; the lead's nudge 255, item 5: the sixty-four
        lying beam-on at 1.6 kn, her yards 103 degrees from their marks, was told "Wore ship;
        come to on the larboard tack")."""
        if self.phase != "come_to" or units.ms_to_knots(self.ship.dyn.u) < WAY_ON_KN:
            return False
        if self._braced_for_the_other_tack():
            return False
        return self._steady_on_her_new_course() or self._by_the_wind_on_her_new_tack(rel, ch)

    def _steady_on_her_new_course(self) -> bool:
        """At her limit, her heading tells what she has done (the lead's nudge 178, item 1, ruling
        (b)): come to and steady on her new course, she has worn. The merchant xebec's wear was
        given up at 901 s, steady on ENE since 894 s (her report §8, question 1). Of a wear for a
        course with the wind abaft her beam the one test that tells it (the lead's nudge 240,
        B3); by the wind, `_by_the_wind_on_her_new_tack` tells it too."""
        if self.phase != "come_to":
            return False
        error = abs(units.wrap_pi(self.ship.dyn.heading - self.new_course))
        return error <= units.deg_to_rad(self.timing_value("steady_deg", 5.0))

    def _by_the_wind_on_her_new_tack(self, rel: float, ch: float) -> bool:
        """At her limit, come round onto her new tack with her head forward of the beam on it and
        no closer to the wind than her course by it (`ch`, less `steady_deg`), `rel` the wind's
        bearing from her head: whatever her course by the wind is, she is by it (the lead's
        nudge 186, item 3). Both tartanes under their topsail and jib after `get under way`,
        worn in 6 kn, came round to 74.4 degrees off on the new tack and stood on at 1.3 kn,
        seven degrees short of her course by the wind under the sail she had; at 901 s she was
        told "Could not wear: she would not come round." Closer than her course by the wind she
        lies in irons, and has not worn (the lead's nudge 240, A1)."""
        if self.phase != "come_to" or self.sign * rel >= 0.0:
            return False
        least = ch - units.deg_to_rad(self.timing_value("steady_deg", 5.0))
        return least <= abs(rel) <= 0.5 * math.pi

    def _short_of_sharp_up(self) -> bool:
        """Given up at her limit come round onto the new side, whether any of her yards is short
        of sharp up for the tack she lies on by more than `AT_ITS_MARK_DEG`, so that the line
        names `brace sharp up` (`come_round_way_out`); never where she works no braces
        (`braces_worked`)."""
        yards = self.after + self.head
        if not yards or not braces_worked(self.ship):
            return False
        at = units.deg_to_rad(AT_ITS_MARK_DEG)
        return any(abs(y.brace_angle + self.sign * y.brace_limit) > at for y in yards)

    def _braced_for_the_other_tack(self) -> tuple[int, int] | None:
        """At her limit, worn by the wind and come round onto the new side, how many of her
        yards are still braced for the tack she came from, `ABACK_FROM_MARK_DEG` or more from
        sharp up for the tack she lies on, of how many: aback on it (the lead's nudge 255, items
        3 and 5). None where none is, she works no braces (`braces_worked`), or she is worn for
        a course."""
        yards = self.after + self.head
        if not yards or self.for_the_course or not braces_worked(self.ship):
            return None
        far = units.deg_to_rad(ABACK_FROM_MARK_DEG)
        aback = [y for y in yards if abs(y.brace_angle + self.sign * y.brace_limit) >= far]
        return (len(aback), len(yards)) if aback else None

    def _short_of_their_marks(self, ch: float, wind: Wind) -> tuple[int, int, int] | None:
        """Worn at her limit, her yards against the marks her come-to braces them to (sharp up
        for the new tack, or trimmed for the course she is worn for): how many are short of them
        by more than `AT_ITS_MARK_DEG`, of how many, and the most by how much in whole degrees;
        None where every one is at its mark, or she works no braces (`braces_worked`), so that
        the line's "braced sharp up" is said only when it is true (the lead's nudge 240, A1b:
        the brig in 15 kn was told so at 450 s with her fore royal at 63.0 degrees of 66 and her
        main royal at 62.0 of 68, and so they stayed)."""
        yards = self.after + self.head
        if not yards or not braces_worked(self.ship):
            return None
        if self.for_the_course:
            course_rel = units.wrap_pi(wind.direction_from - self.new_course)
            marks = [trim_angle(course_rel, y.brace_limit, ch) for y in yards]
        else:
            marks = [-self.sign * y.brace_limit for y in yards]
        short = [abs(y.brace_angle - m) for y, m in zip(yards, marks, strict=True)]
        short = [s for s in short if s > units.deg_to_rad(AT_ITS_MARK_DEG)]
        if not short:
            return None
        return len(short), len(yards), round(units.rad_to_deg(max(short)))

    def _lateens_over(self, new_lee: str, wind: Wind) -> str:
        """With the wind aft every whole lateen still set goes over to the new lee with the other
        sheets (package 90, A1d; Design-Package90-Engine.md §2.4.3a): one its order or her
        practice leaves goes over against its mast, on the bad hand, and the line says so ("; the
        mainsail over against the mast"); one to be changed is changed next. A wear never holds
        a lateen aback."""
        lats = whole_lateens(self.ship)
        if not lats:
            return ""
        # the aftermost, eased at "up helm" (A1b), goes over eased and is hauled aft as she
        # comes to, as before; the rest drawn for the wind she comes to
        aft = aft_lateen(self.ship) if self.mizen_eased else None
        drawn = [sl for sl in lats if sl is not aft]
        awa = full_and_by_apparent(self.ship, wind, self.way_before)
        draw_sheets(self.ship, drawn, new_lee, awa)
        if aft is not None:
            ease_off_sheets(self.ship, [aft], new_lee)
        leave = set((self.lateen_plan or {}).get("leave") or [])
        left = [sl for sl in lats if sl.id in leave and sl.lug_side not in (None, new_lee)]
        if not left:
            return ""
        if len(left) > 1 and len(left) == len(lats):
            return "; the lateens over against their masts"
        mast = "the mast" if len(left) == 1 else "their masts"
        return f"; {names_of_sails(self.ship, left)} over against {mast}"

    def _shift_lateens(self, new_lee: str) -> None:
        """The lateens her plan shifts in wearing begun with the wind aft (package 90, A1b): each
        that hangs off the new lee (`LateenChange`); one on it already is let be. The plan read
        again here, as the tack's is, for a practice set since "up helm"."""
        if self.lateen_plan is None:
            return
        plan = self.lateen_plan = lateen_plan(self.ship, self.params, "wearing")
        ids = [i for i in plan.get("shift") or [] if self.ship.sails[i].lug_side != new_lee]
        if not ids:
            return
        change = LateenChange(self.ship, ids, new_lee)
        said = change.begin(lateen_change_s_per_m())
        if said:
            self.lateen_change = change
            self.note(said)

    def remaining_s(self) -> float:
        first = self.studding.remaining_s() if self.studding is not None else 0.0
        return first + max(0.0, self.timing_value("wear_estimate_s", 480.0) - self.t)

    def words(self) -> dict[str, Any]:
        old = "starboard" if self.sign > 0 else "larboard"
        new = "larboard" if self.sign > 0 else "starboard"
        steer = self.steer if self.steer is not None else CourseToSteer({})
        braced = "braced" if self.for_the_course else "braced sharp up"
        if not braces_worked(self.ship):
            braced = ""  # no braces worked (package 90, A2: `CourseToSteer.words`)
        yards_short = ""
        if self.yards_short is not None:
            # worn at her limit with yards short of their marks, left as they are (A1b's other
            # road): she has come to, not been braced, and the line says how far they are short
            # and names the order that braces or trims them (`AT_ITS_MARK_DEG`)
            braced = "come to"
            yards_short = yards_short_words(*self.yards_short, self.for_the_course)
        return {
            "old_tack": old,
            "new_tack": new,
            "new_course": units.format_heading(self.new_course),
            "lateens_said": lateens_on_the_mast_words(self.ship),  # package 90, A1b
            "yards_short": yards_short,
            "way_yet": self.way_yet,
        } | steer.words(braced, self.for_the_course)

    def data(self) -> dict[str, Any]:
        d = super().data()
        if self.steer is not None:
            d.update(self.steer.data())
        return d


# ---------------------------------------------------------------------------
# Heave to and fill away
# ---------------------------------------------------------------------------


# Hove to, a driver that is kept has its sheet eased to the trim of a wind six points on
# the bow (package 32e; judgement, measured on the brig: sheeted for five points she
# comes up head to wind and falls off, for eight she lies nearly abeam; for six she lies
# 69 degrees off, forereaching a knot and a half). Luce 1866, ch. XXVI: "regulate by
# easing off, or hauling aft, the spanker and jib sheets".
HOVE_TO_DRIVER_APPARENT = 6 * POINT

# A rig of whole lateens with no head sail set and no braced yard will not lie to (package 90,
# A1a; Design-Package90-Engine.md §2.3 item 1; the xebec's design, her A1 (7)): the heave-to's
# refusal in her words, keyed on a whole lateen set, so that the five boats and a schooner are
# refused as before. Her lying to under her lateens (the cape) is the hulls' research, not built.
# The order that serves is named after it (the lead's nudges 286 and 287, the xebec's finding 3:
# refused ten times in her gale day with nothing named): `scud`, which bears her up and runs her
# before the wind and is refused only to a ship lying to (`ScudScript.check`), which she cannot
# be; it runs her with her fore lateen standing, or with none (docs/dev/TuningNotes.md, "Package
# 90, the words' follow-up sent back"). Old: "She will not lie to under her lateens: there is no
# sail to bring her to."
# And `lie a-try` refused to the same rig, which has no topsail (the lead's nudge 290, the xebec's
# §38.7): what serves named as the heave-to's refusal names it. Old: "She has no topsail to lie
# a-try under.", every other rig's words as they are.
LATEENS_WILL_NOT_LIE_A_TRY = (
    "She has no topsail to lie a-try under, nor any sail to bring her to; 'scud' runs her before "
    "the wind instead."
)
LATEENS_WILL_NOT_LIE_TO = (
    "She will not lie to under her lateens: there is no sail to bring her to; 'scud' runs her "
    "before the wind instead."
)
# From this true wind a ship under her last sail, or that cannot lie to, is told of `scud`: a gale
# by Beaufort's scale, the game's own line for one (`world.orders.HAND_GALE_KN`). JUDGEMENT: under
# it her own next order serves her better.
SCUD_NAMED_KN = 34.0
# With sail abaft her foremost mast still standing `scud` bears her up only with this much way on
# her (package 90, the second reading of the words' follow-up, its must 2: named to the tartane at a
# knot or two it failed). Measured (docs/dev/TuningNotes.md): thirteen ships in 36 and 42 kn, 351
# scuds from each state of their canvas: it failed in 126, all with sail abaft and none with more
# than 3.7 kn of way, and in each of them it served once those sails were in.
WAY_TO_BEAR_UP_KN = 4.0
# Before the wind: her apparent wind this far from ahead or further, on her quarter
ON_HER_QUARTER = math.radians(135.0)


def bears_her_off(ship: Ship, sail: Sail) -> bool:
    """Whether this sail bears her head off the wind, by her build as filed and never by her centre
    of lateral resistance (a tuned figure: `head_yards_abaft_a_bare_mast`): a head sail before her
    foremost mast, or a sail of that mast itself. A gaff sail of the foremost mast, its luff on the
    mast, does so only with another mast abaft it: a cutter's mainsail holds her to the wind, a
    schooner's foresail does not. Every other sail stands abaft and holds her up (package 90, the
    lead's nudges 306 and 307)."""
    masts = [sp for sp in ship.spars.values() if sp.cls == "mast"]
    if not masts:
        return True
    foremost = max(masts, key=lambda m: m.x_m)
    mast = ship.mast_of(sail)
    if mast is None or mast.cls != "mast" or sail.x_m > foremost.x_m:
        return True
    if mast is not foremost:
        return False
    return sail.cls not in ("gaff", "jibheaded") or len(masts) > 1


def left_standing(ship: Ship) -> list[Sail]:
    """The sails that will stand when the hands have in what they are taking in
    (`storm.coming_off`): what a line that names an order counts on. A sail being hauled down is
    set still, and was counted so: the corvette in 30 kn, hove to and fallen off, her fore topmast
    staysail a second from being in, was told that `fill away` fills her, and went astern under
    that order for the most of an hour."""
    from freesail.orders.storm import coming_off  # local import to avoid a cycle

    off = coming_off(ship)
    return [
        sl
        for sl in ship.sails.values()
        if sl.state in STANDING_STATES and not sl.wrecked and sl.id not in off
    ]


def holding_her_up(ship: Ship, up: list[Sail] | None = None) -> list[Sail]:
    """The sails that keep her head to the wind where nothing stands forward to bear it off
    (`bears_her_off`), the aftermost first; none with a sail standing forward, or with only sails
    `scud` brails up itself (`after_gaff_sails`). Under them alone she comes up and goes astern, and
    neither `scud` nor the helm puts her before the wind (docs/dev/TuningNotes.md, nudge 306). Of
    the sails given (`up`), or of all that stand now."""
    brailed = {sl.id for sl in after_gaff_sails(ship)}
    if up is None:
        up = [sl for sl in ship.sails.values() if sl.state in STANDING_STATES and not sl.wrecked]
    if any(bears_her_off(ship, sl) for sl in up):
        return []
    return sorted((sl for sl in up if sl.id not in brailed), key=lambda sl: sl.x_m)


def abaft_her_foremast(ship: Ship) -> list[Sail]:
    """The sails standing that hold her head up (not `bears_her_off`), the aftermost first, whatever
    stands forward of them; not those `scud` brails up itself (`after_gaff_sails`)."""
    brailed = {sl.id for sl in after_gaff_sails(ship)}
    up = [sl for sl in ship.sails.values() if sl.state in STANDING_STATES and not sl.wrecked]
    abaft = [sl for sl in up if sl.id not in brailed and not bears_her_off(ship, sl)]
    return sorted(abaft, key=lambda sl: sl.x_m)


def like_to_miss_stays(ship: Ship) -> bool:
    """A ship of whole lateens with sail set on her fore mast and none on her main, nor, unless she
    carries lateens alone (`lateens_alone`, the xebecs), on her mizen: she has not the after sail
    to bring her through the wind. Carried fault 217 (the lead's nudge 348), measured in 6 to 35 kn
    (docs/dev/TuningNotes.md). The xebecs under the fore lateen, alone or with the mizen, came round
    on no tack and wore on nearly all; the polacres under theirs, a jib with it or not, missed
    often and lost 1 to 4 km by it, where the wear lost 130 to 370 m. The polacres with the mizen
    lateen too, the xebecs with the main, and the tartanes, whose great lateen is on the main,
    tack."""
    if not has_whole_lateen(ship):
        return False
    up = [sl for sl in ship.sails.values() if sl.state in STANDING_STATES and not sl.wrecked]
    masts = {mast.id for sl in up if (mast := ship.mast_of(sl)) is not None}
    if "fore.mast" not in masts or "main.mast" in masts:
        return False
    return lateens_alone(ship) or "mizzen.mast" not in masts


def lets_her_pay_off(ship: Ship) -> str:
    """The orders that let her bear away where she has not, for a line's end: "'take in the mizzen
    lateen' lets her pay off, then 'scud'": every sail that holds her up (`abaft_her_foremast`), or
    the lateens or lugs she stands under alone and has no headway with; "" where none stands. Every
    one is named, whatever stands forward: before, one weak sail forward (a jib, a topsail) had her
    told nothing (the second reading's should 1). One coming in already is not named; with all of
    them coming in: "'scud' runs her before the wind once the mizzen lateen is in". Before, work of
    any kind on one of them, a trim of its sheet, had her told nothing here and the old words
    said."""
    from freesail.orders import storm  # local imports to avoid a cycle
    from freesail.orders.errors import join_names
    from freesail.orders.resolve import display_name

    up = [sl for sl in ship.sails.values() if sl.state in STANDING_STATES and not sl.wrecked]
    sails = abaft_her_foremast(ship)
    if not sails and ship.dyn.u <= 0.0:
        lone = all(sl.cls in ("lateen", "lug") and bears_her_off(ship, sl) for sl in up)
        sails = up if lone else []
    if not sails:
        return ""
    off = storm.coming_off(ship)
    left = [sl for sl in sails if sl.id not in off]
    if not left:
        names = [f"the {display_name(ship, sl.id)}" for sl in sails]
        coming = join_names(names, "and", limit=len(names))
        return (
            f"'scud' runs her before the wind once {coming} {'is' if len(names) == 1 else 'are'} in"
        )
    named = [f"'take in the {display_name(ship, sl.id)}'" for sl in left]
    orders = join_names(named, "and", limit=len(named))
    return f"{orders} {'lets' if len(left) == 1 else 'let'} her pay off, then 'scud'"


def may_scud(ship: Ship) -> bool:
    """Whether `scud` is worth naming to her as she stands: it would be taken and is worth it in
    this wind (`scud_is_open`), and she would bear away (package 90, the lead's nudges 303, should
    2, and 306): not under after sail alone (`holding_her_up`), nor with sail abaft and less way
    than `WAY_TO_BEAR_UP_KN`, nor going astern under lateens or lugs alone, whose helm does nothing
    for her till she gathers way."""
    return scud_is_open(ship) and would_bear_up(ship)


def would_bear_up(ship: Ship) -> bool:
    """Whether `scud` would bear her up under the sail she stands under and with the way she has
    (`may_scud`): under what stands now, and under what will when the work in hand has in what it
    takes in (`left_standing`)."""
    if abaft_her_foremast(ship) and ship.dyn.u < units.knots_to_ms(WAY_TO_BEAR_UP_KN):
        return False
    now = [sl for sl in ship.sails.values() if sl.state in STANDING_STATES and not sl.wrecked]
    for up in (now, left_standing(ship)):
        if holding_her_up(ship, up):
            return False
        pays_off = any(sl.cls in ("square", "jibheaded") and bears_her_off(ship, sl) for sl in up)
        if up and not pays_off and ship.dyn.u <= 0.0:
            return False
    return True


def scud_is_open(ship: Ship, least_kn: float = SCUD_NAMED_KN) -> bool:
    """Whether `scud` would be taken from her and is worth it in this wind: it blows `least_kn` or
    more, the order is not refused nor in hand, she is free of the ground and her anchors and not
    lying to, and she does not run before it already."""
    wind = ship.extra.get("true_wind_kn")
    if not isinstance(wind, int | float) or wind < least_kn:
        return False
    if "hove_to" in ship.extra or ship.extra.get("aground"):
        return False
    tackle = ship.extra.get("ground_tackle")
    if tackle is not None and any(a.down for a in tackle.anchors):
        return False
    if abs(units.wrap_pi(ship.dyn.apparent_wind_angle)) >= ON_HER_QUARTER:
        return False
    runner = ship.extra.get("evolutions")
    if any(i.evo.id == "scud" for i in getattr(runner, "instances", None) or ()):
        return False
    return not (hasattr(runner, "refusal") and runner.refusal(ship, "scud", "ship", now=True))


def lateens_will_not(ship: Ship, words: str) -> str:
    """The lateens' refusals of `heave to` and `lie a-try` (`LATEENS_WILL_NOT_LIE_TO`,
    `LATEENS_WILL_NOT_LIE_A_TRY`): where she would not bear up as she stands (`would_bear_up`),
    what lets her first in `scud`'s place. The xebec in 36 kn, her fore lateen in by her player's
    own order, was told `scud`, and it left her 39 degrees off going astern."""
    out = "" if would_bear_up(ship) else lets_her_pay_off(ship)
    return words.replace("'scud' runs her before the wind instead", out) if out else words


def scud_instead(ship: Ship) -> str:
    """The heave-to's refusal in a gale names what serves instead, as a rig of lateens' does
    (`LATEENS_WILL_NOT_LIE_TO`): "; 'scud' runs her before the wind instead"; where she would not
    bear up as she stands, what lets her first (`lets_her_pay_off`: the tartane under her main
    lateen and her mizen, told `scud`, lay 65 degrees off going astern at its end); or "". A ship of
    lateens going astern is told it in any wind (the lead's nudge 306: from 20 kn she is not left
    so with nothing said; the tartanes under the mizen alone in 22 and 28 were)."""
    if may_scud(ship):
        return "; 'scud' runs her before the wind instead"
    astern = has_whole_lateen(ship) and ship.dyn.u < 0.0
    out = lets_her_pay_off(ship) if scud_is_open(ship, 0.0 if astern else SCUD_NAMED_KN) else ""
    return f"; {out}" if out else ""


# An all-lateen hull (`all_lateen`) lies to (the lead's nudge 132, item 3): her head between
# `near_points` and `far_points` from the wind with her way, ahead or astern, under
# `way_off_kn` (a knot and a half: JUDGEMENT, measured on the tartane's two files hove to by
# night in 20 to 35 kn, her sheets tended, 59 to 64 degrees off at 1.07 to 1.47 kn of headway),
# and no other way: never forereaching under her drawing lateens nor drifting off the wind with
# sternway, which a fore-and-after's way of lying to (her way steady, whatever it is; or her
# head anywhere before the beam at the evolution's end) let pass as hove to. Fallen off past
# the beam (`LATEEN_ABAFT_POINTS`) or with more way than that once hove to, she is hove to no
# longer, said with the way out.
LATEEN_ABAFT_POINTS = 8.0
# The way out of a heave-to she cannot make or keep, by how she lies and by her way together
# when she is told (the lead's nudges 137 and 141, `lateen_way_out`), each measured from her
# failures to do what it says:
# her head past the beam, or with no headway past the heave-to's far point, fallen off or aback,
# she is worn round and filled on the other tack. Measured on her files' nine failures in the
# road by night and by day (20 to 35 kn, each watch), 82.7 to 121.5 degrees off with up to 1.5 kn
# of sternway:
# `wear ship` had every one close-hauled on the other tack, 66 to 68 degrees off at 4.8 to 6.8
# kn, within 300 s, where `trim sails` alone left three rounded up or stalled with the helm
# amidships, and `box her off` three;
LATEEN_WAY_OUT = "'Wear ship' fills her on the other tack, and she stands on"
# The way out every other hull's failed heave-to names (fault 79's cause elsewhere, the trunk's
# note at b37b133a: "another failure line naming no order"). Such a hull's heave-to fails only
# fallen off past the beam or forereaching at `way_most_kn` and more (on her tack with the wind
# before the beam she is said hove to at `way_off_timeout_s`), and the line named nothing: the
# fill-away it seemed to want was refused ("She is not hove to."). Measured from each failure
# (`docs/dev/TuningNotes.md`, fault 79): the six of the twenty-two files' 132 cases by day and by
# night in 8, 15 and 25 kn (the cutter, the smack, the privateer and topsail schooners and the
# hermaphrodite brig twice, each in 25 kn, 54 to 56 degrees off forereaching at 5.2 to 6.2 kn, a
# sail aback), and the four whose after sails were furled first (the cutter, the hermaphrodite
# brig and both schooners in 8 kn, 133 to 138 degrees off at 1.5 to 1.8 kn): `wear ship` had all
# ten close-hauled on the other tack, 67 to 69 degrees off at 2.1 to 8.8 kn, within 600 s, where
# `trim sails` left the smack and the furled brig before the wind. Her head in irons the heave-to
# was not found to fail: put 4 degrees off with no way, the brig, the cutter, the frigate and the
# 74 each fell off and lay to.
HEAVE_TO_WAY_OUT = LATEEN_WAY_OUT
# with headway and her head before the beam, her helm keeps her on her course: the probes' 18
# failures so (the xebec in 6 to 30 kn, the tartane probe at a metre's balance in 20 and 25 kn by
# night), 51 to 59 degrees off at 1.6 to 5.3 kn, each close-hauled from it (`trim sails` ran the
# xebec off before the wind). Past the beam with headway she is worn: the tartane probe at a
# balance of -3 m (lee-helmed) in 10 kn by day, told 139 degrees off at 2.6 kn, was left 133
# degrees off by `full and by` and close-hauled on the other tack by `wear ship`;
LATEEN_FULL_AND_BY = "'Full and by' keeps her on her course"
# with no headway and her head inside the far point, in irons or drifting astern four or five
# points off, nearer irons than fallen off, `fill away` is taken (`lateen_in_irons`) and casts
# her head if she will not pay off by herself (`tend_lateen_cast`): of the tartane probe's 42
# failures so at balances of 1.0 to 2.0 m in 6 to 30 kn, by day and by night, with the wind
# shifted and not, 16 to 51 degrees off with up to 1.8 kn of sternway, 33 were on her course
# from it, and `wear ship` served 7. The other 9 are carried (the probe at 2.0 m in 15 to 30 kn,
# and at 1.0 and 1.5 m in 30 kn by night), where no order tried serves and the cast's own
# give-up says so
LATEEN_FILL_AWAY = "'Fill away' fills her, and casts her head if she will not pay off"
# the mark of an all-lateen hull left in irons by her heave-to, which `fill away` takes from
LATEEN_IN_IRONS = "lateen_in_irons"
# An all-lateen hull told to heave to with the wind more than this abaft her beam is brought to
# the wind first, her head to within this of the beam for `lie_s`, and laid to there (the lead's
# nudge 148, item 4; `HeaveToScript._come_to`); at most `LATEEN_COME_TO_S` coming. Laid to at
# once from a broad reach, her topsail aback, her jib to windward and her lateens trimmed for the
# wind on her quarter, she came up to four or five points, the topsail stopped her, and she fell
# off again to 76 to 105 degrees with no way, past the far point: on her road 112 degrees off,
# her two files failed 107 heave-tos of 144 (her report c5344e3d, §32.4: 102), and none from the
# beam. Brought to the beam first, with her sheets hauled in as a seaman brings her to the wind,
# she lies to 69 to 72 degrees off from 112 and 135 degrees (`docs/dev/TuningNotes.md`, nudge
# 148). The five degrees: her road on the beam, steered 90 degrees off, is laid to at once as
# before, and every one of its heave-tos held.
LATEEN_COME_TO_NEAR = units.deg_to_rad(5.0)
LATEEN_COME_TO_S = 120.0


def lateen_way_out(ship: Ship, off: float, far: float, way_off: float) -> str:
    """The words of the way out for an all-lateen hull her heave-to leaves, or that is hove to no
    longer, by how she lies and by her way together (the lead's nudge 141, item 1: `off` from the
    wind, `far` the heave-to's far point, `way_off` its way in m/s): with headway and her head
    before the beam, her helm keeps her on her course (`LATEEN_FULL_AND_BY`); with none and her
    head inside the far point, in irons or nearer them than fallen off, marked so that `fill away`
    is taken (`LATEEN_FILL_AWAY`); else fallen off or aback (`LATEEN_WAY_OUT`). Old (nudge 137): in
    irons only inside the near point, so that a hull drifting astern four or five points off was
    told to wear, which did not get her out."""
    if ship.dyn.u >= way_off and off <= LATEEN_ABAFT_POINTS * POINT:
        ship.extra.pop(LATEEN_IN_IRONS, None)
        return LATEEN_FULL_AND_BY
    if ship.dyn.u < way_off and off <= far:
        ship.extra[LATEEN_IN_IRONS] = True
        return LATEEN_FILL_AWAY
    ship.extra.pop(LATEEN_IN_IRONS, None)
    return LATEEN_WAY_OUT


def lateen_wear_given_up(ship: Ship, off: float | None = None) -> str:
    """The words after "she would not come round" where an all-lateen hull's wear is given up with
    no headway (the lead's nudges 141 and 148, item 4 (c)), `off` her head from the wind (radians;
    read from the wind where it is not given): that she will not pay off, and the order that fills
    her from there. With a sail to the mast and her head inside the heave-to's far point, `fill
    away`, taken from there as after item 5's line (`LATEEN_LEFT_ABACK`); past the far point, or
    with nothing to the mast, `box her off`. Measured (`docs/dev/TuningNotes.md`, nudge 148): her
    two files' 91 wears given up so on her road from 112 degrees, laid to at once as before the
    come-to, each past the far point, were each filled by `box her off`; the tartane probe's 212 at
    balances of 1.0 to 2.0 m, hove to on her road from 112 to 158 degrees and worn, inside it, by
    `fill away` in 166 (from the beam, 42 of 60). Old (nudge 141): "nothing she sets fills her in
    this wind, and she lies as she is" wherever she had no headway, which of the probe's 213 was
    so in 35. With headway, and for every other ship, the words as before. A hull with no head
    yards to brace abox is told what lets her pay off (`lets_her_pay_off`): both xebecs, their fore
    lateens in, were named `box her off`, which they are refused. So are the polacres, no
    all-lateen hull, which were told "she would not come round" and nothing more, going astern."""
    if not has_whole_lateen(ship) or ship.dyn.u >= units.knots_to_ms(1.5):
        return ""
    if not (all_lateen(ship) and head_and_after_yards(ship)[0]):
        out = lets_her_pay_off(ship)
        if out:
            return f", nor pay off; {out}"
        return ", nor pay off" if all_lateen(ship) else ""
    dyn = ship.dyn
    if off is None:
        world = _world_of(ship)
        wind_from = world.wind.direction_from if world is not None else estimated_wind_from(ship)
        off = abs(units.relative_bearing(dyn.heading, wind_from))
    sign = 1.0 if dyn.tack == "starboard" else -1.0
    aback = lateen_left_aback(ship, sign)
    far = float(lying_to_timing().get("far_points", 7.0)) * POINT
    if aback and off <= far:
        ship.extra.pop(LATEEN_IN_IRONS, None)
        ship.extra[LATEEN_LEFT_ABACK] = sign
        it = "it" if len(aback) == 1 else "them"
        return (
            f", nor pay off, {names_of_sails(ship, aback)} to the mast. 'Fill away' braces {it} "
            "full and fills her"
        )
    ship.extra.pop(LATEEN_LEFT_ABACK, None)
    return f", nor pay off. {LATEEN_BOX_OFF}"


# A wear given up at her limit come round and not come to, from abaft her new beam
# (`wear_come_round_words`; the lead's nudge 240, B6): `box her off` hauls up her after sails and
# braces her head yards abox, and she comes to the wind on the tack she lies on and fills. Measured
# with her limit cut to 150, 200 and 250 s, `wear ship` a minute after `get under way` off Groix
# road in 6, 10 and 14 kn (sixteen committed ships, twelve of them so given up): of the 44 given
# up between 90 and 169 degrees off, each was by the wind on that tack 600 s after the order, 62
# to 75 degrees off at 0.96 to 5.37 knots (docs/dev/TuningNotes.md, "The wear's end at her
# limit"). From `WEAR_BOX_OFF_DEG` it was not: of the three so given up, 175 to 178 degrees off,
# the tartane's two lay 103 degrees off at 0.7 kn on the other tack and the corvette came to on
# it, and no order is named there.
BOX_OFF_TO_THE_WIND = "'Box her off' brings her to the wind on this tack and fills her"
WEAR_BOX_OFF_DEG = 170.0
# The lead's nudge 255, item 2: on more roads and in stronger winds `box her off` did not always
# do what those words say. On the trial of nudge 255 (seven roads, 6 to 25 kn, her limit 900,
# 250 and 400 s, the seventeen committed ships that are no boat; docs/dev/TuningNotes.md, "The
# wear's limit on seven roads"), of the 130 given up so on eleven ships and told `box her off`,
# 600 and 960 s on it had 94 by the wind on the tack she lay on, 28 on the other (the corvette in
# 25 kn 113 degrees on her quarter, the sixty-four in 20 kn at 162: each round again by the stern
# and 67.5 degrees off on the tack she came from) and 8 on neither. Her yards short of sharp up for
# the tack she lies on, as all 130 were, `brace sharp up` is her come-to's own last step, and it
# had her by the wind on that tack in 119; of its 11 misses, 8 were the merchant brig's, where
# `box her off` served. So: a settee set with head yards, `box her off`, which hauls it up (the
# bilander's two so given up, both served); her yards short of sharp up, `brace sharp up`; other
# head yards, `box her off`, as before.
BRACE_TO_THE_WIND = "'Brace sharp up' brings her to the wind on this tack and fills her"
# A boat (`oars:` in her file) has no head yards, and `box her off` is refused her ("She has no
# head yards to brace abox."), so it is named only to a ship that has them (the lead's nudge 251,
# item 4: the five boats of today's twenty-two were told it at 4801). Her one sail serves her:
# the five, worn on the twenty-two's road and given up at 900 s 99 to 100 degrees abaft the
# larboard beam at 0.6 kn with the lug not set, after `set the lug` lay 67 to 68 degrees off on
# that tack 300 s on, at 3.4 to 4.2 kn in 15 kn by day and 4.8 to 5.7 kn in 25 kn by night, and
# so at 960 s; with no order each lay as she was (docs/dev/TuningNotes.md, "The order named at
# her limit"). A lugger has no head yards either and no boat's lug: no order is known to serve
# her there, and none is named (no committed lugger was so given up on the roads measured).
SET_THE_LUG_TO_THE_WIND = "'Set the lug' brings her to the wind on this tack and fills her"
# From here she lies before the wind (the lead's nudge 240, B4 and B6), the wind on her quarter;
# short of ten points, abaft her beam (`units.wind_bearing_words`' bands)
BEFORE_THE_WIND_DEG = 150.0
# A wear worn at her limit with her yards left short of their marks (A1b's other road, the ship
# session's word after a4d3bed1; `WearScript._short_of_their_marks`): a yard within half a degree
# of its mark is at it (JUDGEMENT), and the order named braces or trims the rest. Measured, the
# yards left as they were at the line and the order given then: the seventy-four in 25 kn by
# night (today's twenty-two), twelve yards short by up to 43 degrees, `brace sharp up` had every
# one at its mark in 90 s; she lost her way to 0.22 kn, 50 degrees off, and was 67.5 degrees off
# at 9.75 kn from 450 s on (at 7.02 kn 960 s on with no order; at 9.3 after `trim sails`). The
# brig by the wind in 15 kn, seven short by up to 6 degrees: 4.44 kn 120 s on and 4.47 at 960
# s (4.09 with no order, 3.98 after `trim sails`). Worn for a course, `trim sails`: the brig
# worn for SW, the wind 140 degrees on her quarter, eight short of the course's trim by up to 55
# degrees, 5.46 kn 120 s on and 5.61 at 960 s (3.42 with no order, 4.99 after `brace sharp
# up`). docs/dev/TuningNotes.md, "The wear's yards at her limit".
AT_ITS_MARK_DEG = 0.5
# A yard a right angle or more from sharp up for the tack she lies on is braced round for the
# other, well past square, and aback (`WearScript._braced_for_the_other_tack`; the lead's nudge
# 255, items 3 and 5). JUDGEMENT, by the trial of seven roads (docs/dev/TuningNotes.md, "The
# wear's limit on seven roads"): of the 46 worn there by the wind at her limit with a yard past
# square, the five with one 90 degrees or more from its mark (97 to 103) each fell off before the
# wind left alone and `brace sharp up` had each by the wind on her tack; of the 41 short of it
# (62 to 89), 30 sailed on by the wind left alone. Read with any yard just past square (the first
# build) it made all 46 "Could not wear" and had the schooners told `brace sharp up` where only
# `set the jibs` served.
ABACK_FROM_MARK_DEG = 90.0
BRACE_THEM_UP = "'Brace sharp up' braces them"
TRIM_THEM = "'Trim sails' trims them"


def yards_short_words(short: int, of: int, most_deg: int, for_the_course: bool) -> str:
    """The clause after a wear's end worn at her limit with yards left short of their marks
    (`WearScript._short_of_their_marks`, A1b's other road): "; seven of her yards short of sharp
    up, by up to 6°. 'Brace sharp up' braces them", "her yards" where every one is short, and of
    a wear for a course "short of their trim for it" and `trim sails`; of a ship whose one braced
    yard is short, "her yard short of sharp up, by 12°. 'Brace sharp up' braces it" (the lead's
    nudge 255, item 5: "one of her yards" was said of her). The words are JUDGEMENT."""
    from freesail.crew.model import number_words  # local import: the words' home

    order = TRIM_THEM if for_the_course else BRACE_THEM_UP
    if of == 1:
        mark = "its trim for it" if for_the_course else "sharp up"
        order = order.removesuffix(" them") + " it"
        return f"; her yard short of {mark}, by {most_deg}°. {order}"
    if short == of:
        yards = "her yards"
    elif short == 1:
        yards = "one of her yards"
    else:
        yards = f"{number_words(short)} of her yards"
    mark = "their trim for it" if for_the_course else "sharp up"
    return f"; {yards} short of {mark}, by up to {most_deg}°. {order}"


# Her way is said to the nearest quarter of a knot at a wear's end at her limit
# (`quarter_knots`), so under an eighth of a knot, which a quarter would round up from, none is
# said: "with no way on her" (`wear_come_round_words`), and no sternway after "Wore ship"
# (`way_yet_words`). JUDGEMENT, the half of the step the way is said in; the lead's nudge 255,
# item 5: it was a bare 0.125 in both places
WAY_SAID_KN = 0.125


def quarter_knots(kn: float) -> str:
    """'a quarter knot', 'three quarters of a knot', 'a knot and a quarter', 'two knots': a way
    to the nearest quarter of a knot (`kn` not under `WAY_SAID_KN`), for the wear's line at her
    limit (the lead's nudge 251, item 4: to the half knot, `_knots`, 0.29 kn was said "half a
    knot")."""
    from freesail.crew.model import number_words  # local import: the words' home

    whole, quarters = divmod(max(math.floor(kn * 4.0 + 0.5), 1), 4)
    part = {1: "a quarter", 2: "a half", 3: "three quarters"}.get(quarters, "")
    if not whole:
        return {1: "a quarter knot", 2: "half a knot", 3: "three quarters of a knot"}[quarters]
    said = "a knot" if whole == 1 else f"{number_words(whole)} knots"
    return f"{said} and {part}" if part else said


def way_yet_words(u_kn: float) -> str:
    """The clause after a wear's own end where she has sternway yet (`WearScript`, the come-to's
    end; the lead's nudges 249 and 251, item 2): "; she has sternway yet" with an eighth of a knot
    of sternway or more, nothing otherwise (the harness that turns her with no water under her,
    her way 0, is told as it always was). She is worn and sails on by herself from there, so "in
    irons" is not said: the
    seventy-four in 25 kn by night, her limit made 3000 s, worn at 5053 63 degrees off with 1.6
    kn of sternway, made 9.47 kn by 5490; the sixty-four of today's twenty-two in 25 kn, worn at
    4643 and 4671 so. (The lead's reader had the frigate in 25 kn from the starboard tack at tick
    1563, 63.9 degrees off with 0.60 kn of sternway, and the bilander in 12 kn at 2131.) Before,
    "Wore ship; braced sharp up" was said with her sternway left unsaid."""
    return "; she has sternway yet" if u_kn <= -WAY_SAID_KN else ""


def wear_come_round_words(
    ship: Ship,
    rel: float,
    least: float,
    short_up: bool = False,
    aback: tuple[int, int, str] | None = None,
) -> str:
    """The words after "Could not wear: " for a wear given up at her limit, come round onto the new
    side and not worn (`WearScript._at_her_limit`), `rel` the wind's bearing from her head and
    `least` the nearest to it she is by the wind (her course by it less `steady_deg`; radians), and
    the order that serves, where one is known to; `short_up` where her yards are short of sharp up
    for the tack she lies on (`WearScript._short_of_sharp_up`); `aback`, how many of how many are
    still braced for the tack she came from, and its name (`WearScript._braced_for_the_other_tack`).

    - From abaft her beam: "she came round but would not come to, the wind 125° on the larboard
      quarter" (abaft the beam short of ten points; from `BEFORE_THE_WIND_DEG`, "and lies before the
      wind, the wind 159° on her larboard quarter"), and short of `WEAR_BOX_OFF_DEG` the order that
      brings her to the wind on that tack (`to_the_wind_out`): `brace sharp up` where her yards
      are short of sharp up for it, `box her off` for a ship with a settee set or other head
      yards, `set the lug` for a boat with her lug not set. Before the lead's nudge 240, B6, "on
      the quarter" from the beam and no order named; before nudge 251, `box her off` to the boats;
      before nudge 255, item 2, `box her off` to every ship with head yards.

    - Forward of it, with no headway or closer to the wind than `least`: "she came round and lies
      43° off the wind in irons, with a quarter knot of sternway" ("in irons" closer than `least`
      with no headway; with it, "closer than her course by it"), her way to the quarter knot
      (`quarter_knots`; "no way on her" under an eighth of a knot), and the order that serves
      (`come_round_way_out`), said for what it does there. Before the lead's nudge 240, A1,
      "Wore ship; braced sharp up on the larboard tack" of the topsail-schooner 42.8 degrees off
      with 0.29 kn of sternway, and of the guarda-costa 46.5 degrees off with 0.58 kn of it; before
      nudge 251, item 4, her way to the half knot, 0.29 kn "half a knot".

    - By the wind with headway, her yards still braced for the tack she came from: "she came
      round and lies 88° off the wind, with a knot and a half of headway, her yards still braced
      for the starboard tack", and the order that braces them (the lead's nudge 255, item 5: told
      "Wore ship; come to on the larboard tack" before)."""
    off = abs(rel)
    deg = int(round(units.rad_to_deg(off)))
    side = "starboard" if rel > 0.0 else "larboard"
    if off > 0.5 * math.pi:
        if units.rad_to_deg(off) >= BEFORE_THE_WIND_DEG:
            where = f", and lies before the wind, the wind {deg}° on her {side} quarter"
        elif off >= 10 * POINT:
            where = f", the wind {deg}° on the {side} quarter"
        else:
            where = f", the wind {deg}° abaft the {side} beam"
        said = f"she came round but would not come to{where}"
        if units.rad_to_deg(off) < WEAR_BOX_OFF_DEG:
            return with_the_way_out(said, to_the_wind_out(ship, short_up))
        return said
    u_kn = units.ms_to_knots(ship.dyn.u)
    if abs(u_kn) < WAY_SAID_KN:
        way = ", with no way on her"
    else:
        way = f", with {quarter_knots(abs(u_kn))} of {'sternway' if u_kn < 0.0 else 'headway'}"
    if off >= least:
        lies = ""
    elif u_kn < WAY_ON_KN:
        lies = " in irons"
    else:
        lies = ", closer than her course by it"
    still = ""
    if aback is not None:
        from freesail.crew.model import number_words  # local import: the words' home

        n, of, old = aback
        yards = "her yards" if n == of else f"{number_words(n)} of her yards"
        if n == 1:
            yards = "her yard" if of == 1 else "one of her yards"
        still = f", {yards} still braced for the {old} tack"
    said = f"she came round and lies {deg}° off the wind{lies}{way}{still}"
    out = come_round_way_out(ship, short_up, closer=off < least, aback=aback is not None)
    return with_the_way_out(said, out)


def to_the_wind_out(ship: Ship, short_up: bool = False) -> str | None:
    """The order that brings a wear given up abaft her new beam to the wind on the tack she lies
    on (`wear_come_round_words`), by the measure above `BRACE_TO_THE_WIND`: `box her off` where
    she has a settee set with head yards, `brace sharp up` where her yards are short of sharp up
    for that tack (`short_up`; `BRACE_TO_THE_WIND`), `box her off` where she has other head yards
    to brace abox (`BOX_OFF_TO_THE_WIND`), `set the lug` for a boat whose lug is not set and
    whose mast is stepped (`SET_THE_LUG_TO_THE_WIND`), and none otherwise."""
    if head_and_after_yards(ship)[0]:
        if short_up and not settees(ship):
            return BRACE_TO_THE_WIND
        return BOX_OFF_TO_THE_WIND
    lug = ship.sails.get("lug")
    masts = [sp for sp in ship.spars.values() if sp.cls == "mast"]
    if (
        getattr(ship.spec, "oars", None) is not None
        and lug is not None
        and not lug.is_set
        and not lug.wrecked
        and lug.state is not SailState.UNBENT
        and any(not m.sent_down for m in masts)
    ):
        return SET_THE_LUG_TO_THE_WIND
    return None


# A wear given up at her limit forward of her new beam, in irons, closer than her course by the
# wind, or by it with no headway (`come_round_way_out`; the lead's nudges 250, item 2, and 251,
# item 3: name the order that serves wherever one does, and say by what the game tells which).
# Measured from the line itself, the order named and no order each tried from the same state, on
# three roads (by the wind on the larboard tack under plain sail, trimmed, then `wear ship`; the
# same with her jibs taken in and a tack first; Groix road, `get under way`, `set plain sail`, then
# `wear ship`) in 6 to 25 kn with her limit at 900, 250 and 400 s: of the 71 so given up on twelve
# committed ships, the order named had her full and by on that tack 600 and 960 s on (55 to 100
# degrees off at a knot or more) in 62. In five no order tried served (the bilander in 6 and 10 kn,
# the frigate in 25 kn with nearly six knots of sternway, both schooners in 20 kn); in four another
# did (the bilander twice, set the jibs; the merchant brig, `box her off`; the frigate in 25 kn,
# `brace sharp up` or `box her off`) (docs/dev/TuningNotes.md, "The order named at her limit").
# Each order is said for what it does there: closer than her course by the wind, it pays her off;
# by the wind with no headway, it gives her way. By what she has:
# - a settee set, with head yards (the bilander): `box her off`, which hauls it up with her after
#   sails and braces her head yards abox; it served 10 of her 14, where `set the jibs` served 3;
# - her jibs all in: `set the jibs`, which served 35 of 40, and the brig of nudge 251, item 3, in
#   20 and 25 kn, 68 degrees off at 6.85 and 8.14 kn 300 s on (left alone, in irons with sternway
#   960 s on; `box her off` left her so in 25 kn, and `set plain sail`, her jib alone);
# - her yards short of sharp up for the tack she lies on: `brace sharp up`, which served all 15;
# - otherwise `no_way_out`'s order: for an all-lateen hull with her plain sail set `trim sails`
#   (both so given up, the guarda-costa), and for a ship short of plain sail under a strong
#   breeze `set plain sail` (the topsail-schooner off Groix in 14 kn, her jib set: full and by at
#   six knots 300 s on).
# The lead's nudge 255, items 1 and 3, on the trial of seven roads (docs/dev/TuningNotes.md, "The
# wear's limit on seven roads"):
# - her yards short of sharp up AND her jibs all in, rows nothing pinned the order of: which serves
#   goes by her yards. Where any is `ABACK_FROM_MARK_DEG` or more from sharp up, braced for the
#   tack she came from (`WearScript._braced_for_the_other_tack`), `brace sharp up` served all 7 so
#   given up and `set the jibs` 3, letting her fall off before the wind (the frigate in 25 kn at
#   1,710, her yards 106 degrees from their marks: 160 degrees off at 3.6 kn 960 s on, against
#   67.5 at 7.4); short of it `set the jibs` served where `brace sharp up` did not (the frigate in
#   20 kn by night, 12 degrees short: 67.5 degrees off at 6.6 kn, braced in irons). So `brace
#   sharp up` comes first where her yards are braced for the other tack, `set the jibs` first
#   otherwise;
# - in irons or closer than her course with none of the rows above, her plain sail set and a
#   spanker set (the brig by night in 15 kn: "lies 43° off the wind in irons, with a knot and a
#   quarter of sternway", no order named): `take in the spanker`, which alone served her there
#   (67.5 degrees off at 4.2 kn 600 s on; left alone, in irons with sternway).
WAY_OUT_PAYS_OFF = "pays her head off and fills her"
WAY_OUT_LETS_PAY_OFF = "fills her and lets her pay off"
WAY_OUT_GIVES_WAY = "fills her and gives her way"


def spankers_set(ship: Ship) -> list[Sail]:
    """Her spankers set ("main.spanker", "mizzen.spanker"), which `take in the spanker` takes in
    (`come_round_way_out`)."""
    return [sl for sl in ship.sails.values() if sl.id.split(".")[-1] == "spanker" and sl.is_set]


def come_round_way_out(ship: Ship, short_up: bool, closer: bool, aback: bool = False) -> str | None:
    """The order a wear given up at her limit forward of her new beam names
    (`wear_come_round_words`), by the rule and the measure above `WAY_OUT_PAYS_OFF`, said for what
    it does there (`closer` than her course by the wind: it pays her off; by it with no headway: it
    gives her way); her watch's cast in hand said in its place (`NO_WAY_CASTING`); None where none
    is known to serve. `aback`: her yards still braced for the tack she came from."""
    if LATEEN_CAST in ship.extra:
        return NO_WAY_CASTING
    order = None
    head_yards = bool(head_and_after_yards(ship)[0])
    jibs = [ship.sails[s] for s in ship.groups.get("jibs", ()) if s in ship.sails]
    gone = (SailState.BLOWN_OUT, SailState.UNBENT)
    can_set = [sl for sl in jibs if not sl.wrecked and sl.state not in gone]
    if head_yards and settees(ship):
        order = "box her off"
    elif short_up and aback:
        order = "brace sharp up"
    elif can_set and not any(sl.is_set for sl in jibs):
        order = "set the jibs"
    elif short_up:
        order = "brace sharp up"
    else:
        order = {NO_WAY_TRIM: "trim sails", NO_WAY_SET_PLAIN_SAIL: "set plain sail"}.get(
            no_way_out(ship) or ""
        )
    if order is None and closer and head_yards and spankers_set(ship):
        order = "take in the spanker"
    if order is None and closer and not head_yards and abaft_her_foremast(ship):
        # no head yards and none of the rows above: what holds her up comes in, and `scud`
        # (`out_of_irons`' measure; the xebec under her main lateen and her mizen in 25 kn, told
        # she lay in irons with sternway and nothing more)
        return _opening(lets_her_pay_off(ship)) or None
    if order is None:
        return None
    if not closer:
        does = WAY_OUT_GIVES_WAY
    elif order in ("box her off", "set the jibs"):
        does = WAY_OUT_PAYS_OFF
    else:
        does = WAY_OUT_LETS_PAY_OFF
    return f"'{order[:1].upper()}{order[1:]}' {does}"


# `lie a-try` refused an all-lateen hull (the lead's nudge 159, item 2): her lateens would drive her
# on under the topsail, and her heave-to is her way of lying to
LATEEN_NO_TRY = (
    "Her lateens would drive her on under the topsail; 'heave to' is her way of lying to."
)


def lateen_no_try_words(ship: Ship) -> str:
    """`lie a-try` refused an all-lateen hull: her heave-to named (`LATEEN_NO_TRY`), or, where that
    would be refused as she stands, its refusal, which says what she wants and, in a gale or going
    astern, names what serves (`scud_instead`). The tartanes with their topsail and jib in,
    in 36 kn going astern, were told `heave to`, and it was refused (the lead's nudge 306: every
    order a refusal names serves)."""
    runner = ship.extra.get("evolutions")
    if not hasattr(runner, "refusal"):
        return LATEEN_NO_TRY
    refused = runner.refusal(ship, "heave_to", "ship", now=True)
    if not refused:
        return LATEEN_NO_TRY
    refused = refused[:1].lower() + refused[1:]
    return f"Her lateens would drive her on, and she cannot heave to: {refused}"


# with her head in the wind and no headway, `box her off` pays it off (`lateen_wear_given_up`;
# filled away and come up head to wind, `lateen_astray`)
LATEEN_BOX_OFF = "'Box her off' pays her head off and fills her"
# `box her off` refused a ship with no head yards to brace abox; one of whole lateens is told the
# order that fills her taken aback (the lead's nudge 181; the xebec's report §20, refused it three
# times aback on her gale day). Measured (docs/dev/TuningNotes.md, nudge 181): the xebec's two
# files, the xebec probe and her shape, settled by the wind in 15 to 35 kn and taken aback by a
# shift of six to eight points, 48 cases: `wear ship` had each filled within 600 s, 2.2 to 8.8 kn
# with no sail aback in the last 300 (40 within 300 s at three knots or more); the helm put up
# served none of them, `trim sails` two and nothing three. A boat, or the lugger, is told as before.
NO_HEAD_YARDS = "She has no head yards to brace abox."
LATEEN_NO_HEAD_YARDS = f"{NO_HEAD_YARDS} Taken aback, 'wear ship' fills her."


def no_head_yards_words(ship: Ship) -> str:
    """The refusal of `box her off` to a ship with no head yards: with whole lateens, the order that
    fills her named (`LATEEN_NO_HEAD_YARDS`), or, her fore lateen in and sail standing abaft it,
    what lets her pay off, since `wear ship` does not always fill her so (`out_of_irons`); else, or
    with the wind on her quarter, the words as before: she has paid off."""
    if not any(is_whole_lateen(sl) for sl in ship.sails.values()):
        return NO_HEAD_YARDS
    if abs(units.wrap_pi(ship.dyn.apparent_wind_angle)) >= ON_HER_QUARTER:
        return NO_HEAD_YARDS
    out = out_of_irons(ship)[2:]
    if out.startswith("'wear ship'"):
        return LATEEN_NO_HEAD_YARDS
    return f"{NO_HEAD_YARDS} {_opening(out)}."


def _opening(out: str) -> str:
    """Orders that serve (`lets_her_pay_off`) as a sentence's opening, their first word's capital
    inside its quotes: "'Take in the mizen' lets her pay off, then 'scud'"."""
    return f"{out[:1]}{out[1:2].upper()}{out[2:]}"


WEAR_FILLS_HER = ": 'wear ship' fills her"


def out_of_irons(ship: Ship) -> str:
    """What serves a ship with no head yards, aback or in irons, for the end of the line that says
    so (`keep_full_and_by`, `lateen_astray_words`): with her foremost mast's own lateen standing,
    or no sail abaft that mast, `wear ship`, which fills her (`LATEEN_NO_HEAD_YARDS`); else the
    sails that hold her up are to come in (`lets_her_pay_off`). Measured (docs/dev/TuningNotes.md),
    the wind shifted seven points ahead in 10, 16 and 25 kn, each state of their canvas. The xebecs
    `wear ship` filled in all 8 met with the fore lateen standing, and in 12 of 18 without it; the
    lugger it left in irons 7 times of 9, her fore lug standing in one. In each of the 27 without
    that lateen the sails abaft taken in, `scud` ran her."""
    lateen = any(sl.cls == "lateen" and bears_her_off(ship, sl) for sl in left_standing(ship))
    out = lets_her_pay_off(ship) if abaft_her_foremast(ship) and not lateen else ""
    return f"; {out}" if out else WEAR_FILLS_HER


def lateen_astray(ship: Ship, sign: float) -> tuple[str, float] | None:
    """How an all-lateen hull filled away for the tack `sign` lies where she is not on it (the
    lead's nudge 159, item 1): ("wind", rel) with her head within half a point of the wind,
    ("round", rel) come round through it onto the other tack, `rel` the wind's bearing on her bow
    (radians, read from the wind itself); None where she lies on the tack more than half a point
    off the wind. On her road in 25 and 30 kn, filled away from her heave-to with sternway on her,
    the trader came up through the wind and was said "Braced full on the larboard tack", "She
    gathers headway; filled away on the larboard tack." and "Filled away, she has lost her way
    ..." on the starboard tack, 146 and 86 degrees off."""
    world = _world_of(ship)
    wind_from = world.wind.direction_from if world is not None else estimated_wind_from(ship)
    rel = units.wrap_pi(wind_from - ship.dyn.heading)
    off = sign * rel
    if off >= 0.5 * POINT:
        return None
    return ("wind" if off > -0.5 * POINT else "round", rel)


def lateen_astray_words(ship: Ship, astray: tuple[str, float], way_said: bool = True) -> str:
    """The words of how she lies (`lateen_astray`), her way, and the order that fills her: with
    her head in the wind `box her off`; come round, `wear ship`, which fills her on the tack she
    was filled for. Measured on the trader's road in 25 kn by day, where she came round: at the
    line, 66 s on, with her cast given up and 900 s on, each filled by either order, 67.5 to 82
    degrees off at 5.5 to 6.7 kn; `fill away` refused ("She is not hove to.") and `full and by`
    left her aback. "her head has come up in the wind, and she makes three knots of sternway.
    'Box her off' pays her head off and fills her"; her way left out where the line says it
    (`way_said` False)."""
    how, rel = astray
    u_kn = units.ms_to_knots(ship.dyn.u)
    if u_kn <= -WAY_ON_KN:
        way = f"makes {_knots(-u_kn)} of sternway"
    elif u_kn < WAY_ON_KN:
        way = "has no way on her"
    else:
        way = f"has {_knots(u_kn)} of headway"
    if how == "wind":
        lies = "her head has come up in the wind"
        out = LATEEN_BOX_OFF if head_and_after_yards(ship)[0] else _opening(out_of_irons(ship)[2:])
    else:
        tack = "starboard" if rel >= 0.0 else "larboard"
        lies = (
            f"she has come round through the wind onto the {tack} tack, the wind "
            f"{units.wind_bearing_words(rel)}"
        )
        out = LATEEN_WAY_OUT
    return f"{lies}, and she {way}. {out}" if way_said else f"{lies}. {out}"


def lateen_in_irons(ship: Ship) -> bool:
    """Whether `fill away` is taken from where she lies: an all-lateen hull her heave-to left in
    irons (`lateen_way_out`), with no way on her ahead yet."""
    way_off = units.knots_to_ms(1.5)
    return bool(ship.extra.get(LATEEN_IN_IRONS)) and ship.dyn.u < way_off


# the mark of an all-lateen hull said hove to no longer with a sail still to the mast from her
# heave-to, the tack she hove to on (the lead's nudge 142), which `fill away` takes from
LATEEN_LEFT_ABACK = "lateen_left_aback"


def lateen_left_aback(ship: Ship, sign: float) -> list[Sail]:
    """The square sails an all-lateen hull's heave-to left to the mast for the tack `sign`, still
    so: set on yards braced for the other tack (`_yards_aback_for`)."""
    return [sl for y in _yards_aback_for(ship, sign) if (sl := ship.sail_of(y)) is not None]


def lateen_fill_away_taken(ship: Ship) -> bool:
    """Whether `fill away` is taken from an all-lateen hull that is not hove to: her heave-to left
    her in irons (`lateen_in_irons`), or she was said hove to no longer with a sail still to the
    mast from it, and it is so yet (the lead's nudge 142: as it is taken after a failed heave-to;
    and it fills her, every yard aback braced full and her sheets trimmed, as for a ship hove
    to). Every other ship as before: not hove to, refused."""
    if lateen_in_irons(ship):
        return True
    sign = ship.extra.get(LATEEN_LEFT_ABACK)
    return sign is not None and bool(lateen_left_aback(ship, float(sign)))


def lateen_no_longer(ship: Ship, sign: float, off: float, far: float, way_off: float) -> str:
    """The end of an all-lateen hull's line that she is hove to no longer, after "hove to no
    longer" (the lead's nudges 141 and 142): with a sail still to the mast from her heave-to, that
    she is left so (`LATEEN_LEFT_ABACK`, from which `fill away` is taken), and the order that fills
    her: inside the heave-to's far point `fill away`, which braces it full; past it `wear ship`, as
    for her heave-to failed there (`lateen_way_out`; the lead's nudge 148, item 4 (b): on her two
    files' road from 45 to 79 degrees off, of the 17 so past the beam `wear ship` served 17 and
    `fill away` 15). Else the way out by her lie and her way (`lateen_way_out`), named where it is
    an order and none where her watch's helm keeps her on her course."""
    aback = lateen_left_aback(ship, sign)
    if aback:
        ship.extra.pop(LATEEN_IN_IRONS, None)
        ship.extra[LATEEN_LEFT_ABACK] = sign
        if off > far:
            return f", {names_of_sails(ship, aback)} still to the mast. {LATEEN_WAY_OUT}."
        it = "it" if len(aback) == 1 else "them"
        return (
            f", {names_of_sails(ship, aback)} still to the mast. 'Fill away' braces {it} full and "
            "fills her."
        )
    ship.extra.pop(LATEEN_LEFT_ABACK, None)
    said = lateen_way_out(ship, off, far, way_off)
    return "." if said == LATEEN_FULL_AND_BY else f". {said}."


def lateens_unset(ship: Ship) -> str | None:
    """An all-lateen hull's lateens to set before she lies to (fault 79, the trunk's note at
    b37b133a), said in her order ("the mainsail and the mizen"): her whole lateens bent and whole,
    where none is set (`whole_lateens`) nor has its setting in hand or waiting; "" where there are
    none to set; None where one is set or going up, or she is no all-lateen hull. She lies to under
    her lateens (`HeaveToScript`'s lateen path); under her topsail and jib alone nothing abaft the
    topsail keeps her to, and `heave to` and `lie a-try` are refused naming them, as a square rig
    with nothing abaft her fore topsail is (package 133, fault 32). Before, the heave-to was begun
    and failed ten minutes on with no order named, her topsail aback and her head 177 degrees off,
    and `lie a-try` was said lying a-try 110 to 132 degrees off at up to 4.7 knots."""
    if not all_lateen(ship) or whole_lateens(ship):
        return None
    lateens = [sl for sl in ship.sails.values() if is_whole_lateen(sl)]
    in_hand = _sets_in_hand(ship)
    if any(sl.id in in_hand for sl in lateens):
        return None
    bent = [sl for sl in lateens if sl.state is not SailState.UNBENT and not sl.wrecked]
    return sails_listed(ship, bent) if bent else ""


def lateens_unset_refusal(ship: Ship, then: str = "") -> str | None:
    """The refusal of a lying-to (`heave to`, or `lie a-try` with `then` "then 'heave to'") on an
    all-lateen hull with no lateen set nor going up (`lateens_unset`), naming the lateens to set;
    None where it is not refused."""
    names = lateens_unset(ship)
    if names is None:
        return None
    if not names:
        return "She has no lateen set to lie to under, and none bent to set."
    if then:
        return f"She lies to under her lateens, and none is set: set {names}, {then}."
    return f"She has no lateen set to lie to under: set {names} first."


def all_lateen(ship: Ship) -> bool:
    """An all-lateen hull for her heave-to (the lead's nudge 132, item 3): a whole lateen in her
    rig (`has_whole_lateen`), and no square course in her plain sail (`Ship.yard_level` 0), read
    from her rig and not from what is set, so that it holds as the heave-to hauls up her courses
    and with her lateens furled. A topsail over a lateen is not a course (the tartane's and the
    guarda-costa's over the great lateen; nudge 39), nor is a course kept out of plain sail (the
    tartane's tréou), so they and the xebec are; the polacre, her square main course in her plain
    sail, heaves to as before, and today's ships carry no lateen.

    Fault 79 (the trunk's note at b37b133a): before, a whole lateen SET was asked first, so that
    the tartane under her topsail and jib alone, her lateens furled as she weighed, was taken down
    the square-rigged path: hove to with the topsail aback and nothing abaft it, she ran off 177
    degrees at three to five knots and the failure named no order. A lateen hull is a lateen hull
    by her rig and not by what she has set."""
    if not has_whole_lateen(ship):
        return False
    for sid in ship.groups.get("plain sail", ()):
        sl = ship.sails.get(sid)
        yard = sl.roles.get("yard") if sl is not None and sl.cls == "square" else None
        if yard is not None and ship.yard_level(yard) == 0:
            return False
    return True


# An all-lateen hull's head as she lies, her yaw smoothed over this long (seconds): the mean the
# watch reads her past the beam by (`_lateen_abaft`). JUDGEMENT: on her road from 56 degrees her
# files yawed 89 to 97 degrees off, inside the beam for 6 to 11 s in each 40, and from 90 to 118.
LATEEN_LIE_MEAN_S = 30.0


def _lateen_abaft(record: dict[str, Any], off: float, dt: float, timing: dict[str, float]) -> bool:
    """Whether an all-lateen hull has lain past the beam (`LATEEN_ABAFT_POINTS`) for the watch's
    `abaft_s`, by her head's mean (`LATEEN_LIE_MEAN_S`) kept in her record (`off_mean`, with the
    count `abaft_s`), as her heave-to brings her to and while she is hove to (the lead's nudge 159,
    item 4). By her head alone, as before, the count began again whenever she yawed inside the
    beam: hove to, her files yawed about it with a knot of sternway and were not told in 900 s;
    and as she was brought to she was told only by the heave-to's own `way_off_timeout_s`."""
    mean = record.get("off_mean")
    mean = off if mean is None else mean + (off - mean) * (1.0 - math.exp(-dt / LATEEN_LIE_MEAN_S))
    record["off_mean"] = mean
    if mean > LATEEN_ABAFT_POINTS * POINT:
        record["abaft_s"] = float(record.get("abaft_s", 0.0)) + dt
    else:
        record["abaft_s"] = 0.0
    return record["abaft_s"] >= float(timing.get("abaft_s", 120.0))


def _lateen_lies(record: dict[str, Any], off: float) -> float:
    """Her head off the wind as the watch judged her past the beam (`_lateen_abaft`): its mean, her
    yaw smoothed, by which her line says where the wind is and names the way out; her head now
    where no mean is kept. Hove to on her road in 25 knots she yawed 89 to 104 degrees off: told
    at a yaw of 94 she lay 98 to 100 by the mean, the wind on her quarter, abaft the beam."""
    mean = record.get("off_mean")
    return off if mean is None else float(mean)


def _knots(kn: float) -> str:
    """'a knot and a half', 'three knots': a way to the half knot, as the deck says it (the lead's
    nudge 159, item 5: to the whole knot before, so that 1.52 knots was said "two knots"). Read
    by the lines of an all-lateen hull's way, said with a knot and a half or more, and by the line
    of a ship lying to under more than her lying-to canvas (`_say_canvas_short`)."""
    from freesail.crew.model import number_words  # local import: the words' home

    halves = max(math.floor(kn * 2.0 + 0.5), 1)
    whole, half = divmod(halves, 2)
    if not whole:
        return "half a knot"
    said = "a knot" if whole == 1 else f"{number_words(whole)} knots"
    return f"{said} and a half" if half else said


# Hove to, a settee (package 75; docs/design/Design-ShipsEngineExtensions.md §5.7): kept with
# its sheet eased to the driver's trim where her backed yards are on her aftermost mast, by the
# engine's driver rule, which the lead's ruling on Ext §14 item 3 holds for it "unless the
# measured figures say otherwise"; False, clewed up aloft there too, D4(a)'s words. Measured on
# the settee brig in memory, both ways, in the tuning notes ("The settee in the engine").
SETTEE_KEPT_HOVE_TO = True

# Lying to, and the watch that keeps her so (package 37f; the review of gate 5c's
# playtests, 5.8 and 10.3 under the owner's note 6: "the helm and sails need to try to
# keep her hove to properly on the tack she hove to on"). Until this package the script
# braced the yards aback, put the helm a-lee and ended, and nobody tended her: from seven
# knots the fixed helm carried the brig's head through the wind inside a minute, and in a
# shifting light air she came round in six minutes and in twenty, to lie for hours with
# the wind abaft the other beam. Now the helm is eased as she comes up and her way is
# taken off before she is said to be hove to (`HeaveToScript`), and while the record
# stands the watch tends the helm and the sheets (`keep_lying_to`, once a tick from the
# runner), as Luce has it: "regulate by easing off, or hauling aft, the spanker and jib
# sheets" (Luce 1866, ch. XXVI, 'To heave to'). Every figure is the `timing:` block of
# data/evolutions/heave_to.yaml (`lying_to_timing`); the defaults written here are the
# file's.
LYING_TO_HANDS = "lying_to#watch"  # what the hands at the sheets carry in `Sailor.at`
# Sternway beyond which the helm is shifted lying to (m/s): the helmsman's own figure
# (`physics.hull.STERNWAY_SHIFT_SPEED`), written here so that the scripts do not import
# the physics.
LYING_TO_STERNWAY = 0.15
# Her way lying to is read smoothed over this long, seconds, for where the watch holds her.
LYING_TO_WAY_SMOOTH_S = 60.0
# The manoeuvres that have the helm and the yards while they are in hand: the watch's
# tending stands off for them (a ship being filled away is not held to her old tack).
# Package 116 (card 5; the lead's word of 2026-11-16): the wheel shot away. The helm does
# not answer until the relieving tackles are rove or the wheel is repaired
# (`ship.extra["helm_lost"]`, `combat.hits`; the rudder held where it was,
# `physics.hull.steer`): a helm order and a manoeuvre that drives the helm are refused in
# these words, by the order's own road (`orders.verbs`) and the runner's
# (`Runner._failing_condition`), so that the player, a standing order and the game's own
# captain meet the one refusal. Heave to is not among them: tried with the helm dead, the
# brig came to by her sails alone (the main topsail to the mast, the head sheets aft), later
# and with more way on, and its lines say that the helm does not answer.
HELM_LOST_WORDS = (
    "The wheel is shot away and the helm does not answer: rig the relieving tackles "
    "('rig the relieving tackles') to steer her from below, or repair the wheel "
    "('repair the wheel')."
)
HELM_LOST_ASIDE = "the helm not answering, the wheel shot away"
# Package 90, A3 (docs/design/Plan-Package90.md §6 A3; GroundReport-Package90-2026-11.md §2.2):
# the helm's words by what she steers by (`HullSpec.helm`, one of `schema.HELM_KINDS`), the one
# place every line where a helm is shot away, rigged round or mended reads them, so that a hull
# steered by a tiller is not told her wheel is shot away and mended with new wheel-ropes. The
# wheel's row is package 116's words exactly (`HELM_LOST_WORDS` and `HELM_LOST_ASIDE` the wheel's
# still). The tiller's are the lead's ruling of the ground report's draft (nudge 22, "as drafted":
# the tackles hooked to the stump of the tiller and manned on deck, the spare tiller shipped by the
# carpenter's crew aft at the rudder head; JUDGEMENT, plan §13.1 item 3); the times and the hands
# are the wheel's, the files' own. `helm` is what she steers by, as a place's words name it (the
# quarterdeck "where ... the wheel is", `api.readings`' `the places`; nudge 47). `lost` is the
# state the hit writes (`ship.extra["helm_lost"]`)
# and the minute's words; `mend` the order that mends her and its work's name; `holds` what the
# mend holds while the tackles hold the tiller, so that the two go on together on either helm.
HELM_WORDS: dict[str, dict[str, str]] = {
    HELM_WHEEL: {
        "helm": "the wheel",
        "lost": "the wheel shot away",
        "hit": "The wheel is shot away; the helm is lost until the relieving tackles are rove: "
        "'rig the relieving tackles'.",
        "refusal": HELM_LOST_WORDS,
        "aside": HELM_LOST_ASIDE,
        "tackles_begin": "Rig the relieving tackles! Hands below to the tiller.",
        "tackles_rove": "The relieving tackles are rove to the tiller and manned below: the helm "
        "answers again, steered by the tackles, and more slowly than by the wheel.",
        "mended": "the wheel is repaired",
        "mend": "repair the wheel",
        "mend_begin": "Repair the wheel! The carpenter's crew to the wheel; new wheel-ropes to be "
        "rove.",
        "mend_done": "The wheel is repaired and new wheel-ropes rove: she steers by the wheel "
        "again",
        "whole": "the wheel is whole and she steers by it",
        "not_mended": "the wheel not mended",
        "holds": "the wheel",
    },
    "tiller": {
        "helm": "the tiller",
        "lost": "the tiller shot away",
        "hit": "The tiller is shot away; the helm is lost until the relieving tackles are rove: "
        "'rig the relieving tackles'.",
        "refusal": "The tiller is shot away and the helm does not answer: rig the relieving "
        "tackles ('rig the relieving tackles') to steer her by them, or ship the spare tiller "
        "('ship the spare tiller').",
        "aside": "the helm not answering, the tiller shot away",
        "tackles_begin": "Rig the relieving tackles! Hands aft to the tiller.",
        "tackles_rove": "The relieving tackles are hooked to the stump of the tiller and manned on "
        "deck: the helm answers again, steered by the tackles, and more slowly than by the "
        "tiller.",
        "mended": "the spare tiller is shipped",
        "mend": "ship the spare tiller",
        "mend_begin": "Ship the spare tiller! The carpenter's crew aft to the rudder head.",
        "mend_done": "The spare tiller is shipped in the rudder head: she steers by the tiller "
        "again",
        "whole": "the tiller is whole and she steers by it",
        "not_mended": "the spare tiller not shipped",
        "holds": "the rudder head",
    },
}


def helm_words(ship: Any) -> dict[str, str]:
    """The helm's words for her (`HELM_WORDS`), by what her file says she steers by: the wheel's
    where it says nothing, and for a ship with no hull spec (package 90, A3)."""
    spec = getattr(getattr(ship, "hull", None), "spec", None)
    return HELM_WORDS[getattr(spec, "helm", HELM_WHEEL)]


def helm_lost(ship: Any) -> bool:
    """The helm shot away, her wheel or her tiller, and no relieving tackles rove
    (`combat.hits`)."""
    return bool((getattr(ship, "extra", None) or {}).get("helm_lost"))


HELM_MANOEUVRES = frozenset(
    {
        "heave_to",
        "fill_away",
        "tack",
        "wear",
        "boxhaul",
        "box_off",
        "wear_short_round",
        "lie_a_try",
        "scud",
        "back_and_fill",
        "come_to_anchor",
        "get_under_way",
    }
)


def lying_to_timing() -> dict[str, float]:
    """The heave-to's own figures (data/evolutions/heave_to.yaml, `timing:`), for the
    tending that goes on after its script has ended."""
    from freesail.evolutions import registry  # local import: the registry reads the files

    evo = registry.get("heave_to")
    return evo.timing if evo is not None else {}


def lying_off(ship: Ship, wind: Wind, sign: float) -> float:
    """Her head's angle from the wind on the tack `sign` (+1 starboard), radians:
    positive while the wind is on that side, negative once it has come round her bow
    (or her stern) to the other."""
    return sign * wind_rel(ship, wind)


def _tack_name(sign: float) -> str:
    return "starboard" if sign > 0 else "larboard"


def _lee_name(sign: float) -> str:
    return "larboard" if sign > 0 else "starboard"


def _kept_after_sails(ship: Ship, info: dict[str, Any]) -> list[Sail]:
    """The after sails whose sheets the watch regulates lying to: the gaff sails set on
    a boom (a brig's or a ship's spanker when it is kept, a fore-and-after's mainsail), and
    a settee kept set as the driver is (package 75, `SETTEE_KEPT_HOVE_TO`); one clewed up is
    not set, and is not among them. Her rig's mizen lateen laid to (`info["band"]`), set (the
    lead's nudge 232, rule 2)."""
    booms = boom_sails(ship)
    kept = booms + [sl for sl in settees(ship) if sl not in booms]
    if info.get("band"):
        # her rig's mizen lateen, laid to (`HOVE_TO_AFTER_LATEEN`; the lead's nudge 232, rule 2):
        # its sheet worked as a spanker's, hauled aft as she falls off and eased as she comes up
        yards = [ship.spars[y] for y in info.get("yards", ()) if y in ship.spars]
        kept += [sl for sl in lateens_abaft_of(ship, yards) if sl.is_set and sl not in kept]
    return kept


def tend_lying_to(
    ship: Ship,
    info: dict[str, Any],
    dt: float,
    wind: Wind,
    timing: dict[str, float],
    sheets: bool = True,
    nearer: bool = True,
) -> float:
    """One tick of the tending: the helm, and with hands for them (`sheets`) the spanker
    and jib sheets, worked to hold her head between `near_points` and `far_points` from
    the wind on the tack `info["sign"]`. Returns her head's angle from the wind on that
    tack (`lying_off`).

    The helm. She lies with `helm_deg` of lee helm when her head is midway between the
    two; it is eased as she comes up, righted a quarter point outside `near_points` and
    put up (to leeward) nearer the wind than that; more of it as she falls off, to
    `helm_max_deg`. The helmsman meets her swing `helm_lead_s` ahead, so a ship rounding
    to with way on has the helm righted before her head is where it is to lie. With
    sternway the rudder works the other way and the helm is shifted (the helmsman's own
    rule, `physics/hull.py`).

    The sheets (Luce 1866, ch. XXVI: "regulate by easing off, or hauling aft, the spanker
    and jib sheets"). Within three quarters of a point of either bound nothing is touched.
    Falling off past that, the spanker (or a fore-and-after's main) sheet is hauled aft
    and the head sheets eased, in proportion, all of it a point further on; coming up,
    the spanker sheet is eased off and the head sheets kept flat; and nearer the wind than
    `aback_points` the innermost head sail's sheet is hauled to windward, to box her head
    off, until she is a half point inside her bounds again. The hands work a sheet from
    one end of that to the other in `sheet_s`.
    """
    dyn = ship.dyn
    sign = float(info.get("sign", 1.0))
    off = lying_off(ship, wind, sign)
    coming_up = sign * dyn.r  # rad/s: her head swinging toward the wind
    near = float(timing.get("near_points", 4.0)) * POINT
    far = float(timing.get("far_points", 7.0)) * POINT
    # -- where she is held ---------------------------------------------------------------
    # Midway between her bounds with `lie_kn` of headway; a point nearer the wind for each
    # knot she forereaches beyond that (her head yards lift and her way falls), a point
    # further off for each knot short of it or astern (they fill and she comes ahead). The
    # helm is given a mark no nearer either bound than a quarter of a point, the sheets
    # one no nearer than three quarters. Her way is read smoothed over a minute, so that
    # she is not hunted about by it.
    margin = 0.75 * POINT
    middle = 0.5 * (near + far)
    way_kn = units.ms_to_knots(dyn.u)
    smooth = float(info.get("way_kn", way_kn))
    smooth += (way_kn - smooth) * min(1.0, dt / LYING_TO_WAY_SMOOTH_S)
    info["way_kn"] = smooth
    lean = (float(timing.get("lie_kn", 0.5)) - smooth) * float(timing.get("lean_points_kn", 1.0))
    if not nearer:
        lean = max(lean, 0.0)  # bringing her to: not nearer the wind for the way she carries
    mark = max(near + 0.25 * POINT, min(far - 0.25 * POINT, middle + lean * POINT))
    aim = max(near + margin, min(far - margin, mark))
    # -- the helm -------------------------------------------------------------------
    helm = units.deg_to_rad(float(timing.get("helm_deg", 15.0)))
    hard = units.deg_to_rad(ship.hull.spec.rudder.max_angle_deg)
    most = min(hard, units.deg_to_rad(float(timing.get("helm_max_deg", 25.0))))
    ahead = off - coming_up * float(timing.get("helm_lead_s", 15.0))
    turn = helm * (ahead - mark) / (1.25 * POINT)  # + to bring her head up
    if dyn.u < -LYING_TO_STERNWAY:
        # sternway: the rudder works the other way, and the lee helm she carries with
        # headway is not wanted (a-lee, it throws her head off)
        wanted = max(-most, min(most, -turn))
    else:
        wanted = max(-hard, min(most, helm + turn))  # + is a-lee, toward the wind
    if not info.get("helm_by_order"):
        # a conning word given while she lies to (`helm a-weather`, `right the helm`) is
        # the captain's helm: the watch leaves it where he put it and tends the sheets
        dyn.helm_mode = HelmMode.RUDDER
        dyn.target_rudder = sign * wanted
    if not sheets:
        return off
    # -- the sheets ------------------------------------------------------------------
    looked = off - coming_up * float(timing.get("sheet_lead_s", 20.0))
    if looked > aim + margin:
        demand = min(1.0, (looked - (aim + margin)) / POINT)  # falling off: bring her up
    elif looked < aim - margin:
        demand = -min(1.0, ((aim - margin) - looked) / POINT)  # coming up: pay her off
    else:
        demand = 0.0
    now = float(info.get("sheets", 0.0))
    step = dt / max(float(timing.get("sheet_s", 30.0)), 1.0)
    new = now + max(-step, min(step, demand - now))
    boxed = bool(info.get("boxed"))
    box = looked < float(timing.get("aback_points", 2.5)) * POINT or (
        boxed and looked < near + 0.5 * POINT
    )
    if abs(new - now) < 1e-9 and box == boxed and info.get("sheets_set"):
        return off
    info["sheets"] = new
    info["boxed"] = box
    info["sheets_set"] = True
    _work_lying_to_sheets(ship, info, new, box)
    return off


def _work_lying_to_sheets(ship: Ship, info: dict[str, Any], demand: float, box: bool) -> None:
    """The sheets as the tending wants them: `demand` from -1 (pay her off) through 0 (as
    the heave-to left them) to +1 (bring her up); `box` the innermost head sail's sheet to
    windward. The sides are named by the tack she hove to on, not read from the wind of
    the moment, which is on either bow as she comes head to it."""
    sign = float(info.get("sign", 1.0))
    lee, weather = _lee_name(sign), _tack_name(sign)
    fore_and_aft = len(_masts_with_yards(ship)) < 2
    for sl in _kept_after_sails(ship, info):
        geo = yard_trim.sheet_geometry(ship, sl)
        # as the heave-to left it: a fore-and-after's main flat aft, a brig's spanker
        # eased for a wind six points on the bow
        rest = (
            HOVE_TO_AFTER_LATEEN
            if info.get("band") and is_whole_lateen(sl)
            else geo.floor
            if fore_and_aft
            else yard_trim.wanted_sheet_angle(sl.curve_class, HOVE_TO_DRIVER_APPARENT)
        )
        to = geo.floor if demand > 0 else geo.ceiling
        yard_trim.set_sheet_angle(ship, sl, rest + (to - rest) * abs(demand), lee)
        sl.shivering = False
    heads = head_sails(ship)
    held = info.get("headsail")
    inner = min(heads, key=lambda sl: sl.x_m) if heads else None
    for sl in heads:
        geo = yard_trim.sheet_geometry(ship, sl)
        eased = geo.floor + (geo.ceiling - geo.floor) * max(demand, 0.0)
        if sl.id == held:
            # the fore-and-after's way: her staysail's sheet to windward, eased to let
            # her come up
            yard_trim.set_sheet_angle(ship, sl, eased, weather)
        elif fore_and_aft:
            continue  # her other head sails draw as they were trimmed
        elif box and sl is inner:
            yard_trim.set_sheet_angle(ship, sl, geo.floor, weather)
        else:
            yard_trim.set_sheet_angle(ship, sl, eased, lee)
        sl.shivering = False


def end_lying_to(ship: Ship) -> bool:
    """She is hove to no longer: the record cleared and the watch's hands let go. Called
    by whatever ends it without filling away (an anchor let go, the anchor aweigh, a tack
    or a wear begun, the ground: package 37f, the review's 5.8 and 10.3, where the record
    outlived a night at anchor and refused her a course four times with the anchor up).
    True if she was."""
    was = ship.extra.pop("hove_to", None) is not None
    lying_to_hands_off(ship)
    return was


def lying_to_hands_off(ship: Ship) -> None:
    from freesail.crew import hands  # local import: the crew is not the scripts' business
    from freesail.crew.model import Crew

    crew = ship.extra.get("crew")
    if isinstance(crew, Crew) and ship.extra.pop("lying_to.hands", None):
        hands.release(crew, LYING_TO_HANDS)


def _lying_to_hands_on(ship: Ship, info: dict[str, Any], clock: Any, timing: dict) -> bool:
    """The hands the tending costs the watch on deck (`keep_hands` of them, at the
    spanker and the head sheets): taken when she is hove to, given back and taken afresh
    from the relief when the watch changes, and asked for again every ten seconds while
    none are to be had. True when the sheets are manned. A ship without a crew has them
    (milestone 2's rule: every request met)."""
    from freesail.crew import bill, hands
    from freesail.crew.model import Crew
    from freesail.evolutions.runner import DEFAULT_WATCH_TIME

    crew = ship.extra.get("crew")
    if not isinstance(crew, Crew):
        return True
    when = clock if clock is not None else DEFAULT_WATCH_TIME
    watch = bill.watch_on_deck(crew, when).value
    held = int(ship.extra.get("lying_to.hands") or 0)
    if held and info.get("watch") == watch:
        return True
    kept = float(info.get("kept_s", 0.0))
    if not held and kept - float(info.get("hands_asked_s", -1e9)) < 10.0:
        return False
    info["hands_asked_s"] = kept
    if held:
        hands.release(crew, LYING_TO_HANDS)  # the watch relieved: the relief takes them
        ship.extra.pop("lying_to.hands", None)
    want = hands.CrewRequest(
        hands=max(1, int(timing.get("keep_hands", 4))),
        stations=("afterguard", "forecastle"),
    )
    got = hands.request(crew, bill.on_deck(crew, when), LYING_TO_HANDS, want, None)
    info["watch"] = watch
    if got.outcome == hands.TOO_FEW:
        return False
    ship.extra["lying_to.hands"] = got.got
    return True


def _aback_now(ship: Ship, info: dict[str, Any]) -> bool:
    """Whether anything of hers is aback as a ship hove to has it: a square sail set and
    pressed to its mast, or a head sail held aback by its sheet."""
    for sl in ship.sails.values():
        if not sl.is_set:
            continue
        if sl.cls == "square" and sl.backed:
            return True
        if sl.is_fore_and_aft and sl.backed:
            return True
    return False


def _yards_aback_for(ship: Ship, sign: float) -> list[Spar]:
    """The yards that are braced aback for the tack `sign` with a square sail set on
    them: braced up for the other tack."""
    out = []
    for y in working_yards(ship):
        sl = ship.sail_of(y)
        if sl is None or not sl.is_set or sl.cls != "square":
            continue
        if y.brace_angle * sign < -units.deg_to_rad(5.0):
            out.append(y)
    return out


def _judge_lying_to(
    ship: Ship,
    info: dict[str, Any],
    dt: float,
    wind: Wind,
    timing: dict[str, float],
    runner: Any = None,
) -> None:
    """If she is forced round all the same (a shift of many points, a squall), one urgent
    line says so and the record follows what she is doing (package 37f, item 1). Her
    head through the wind and `round_points` on the other bow for `round_s`: she has come
    round, and lies on the other tack with whatever of her yards is now aback (hove to
    on it, and kept on it), or with nothing aback is hove to no longer. And on either
    tack, with nothing of hers aback and more way on than `way_off_kn` for `fill_s`, she
    has filled and gathers way: hove to no longer, urgently (the review's 5.8: "she filled
    in a squall and sailed toward the land for an hour with no alert, the game still
    answering 'She is hove to'").

    Package 75, the lead's ruling (3)(i) of 2026-11-10: hove to no longer in the forced
    round's branch (round with nothing aback, or hove to on the other tack and then filled or
    fallen off), a settee left lying against its mast is dipped by the watch (`runner`, which
    gives the order; `_hove_to_no_longer`), keyed on a settee: a ship with none set is as
    before."""
    dyn = ship.dyn
    sign = float(info.get("sign", 1.0))
    off = lying_off(ship, wind, sign)
    a_try = info.get("how") == "a-try"
    way_off = units.knots_to_ms(float(timing.get("way_off_kn", 1.5)))
    # -- through the wind -------------------------------------------------------------
    across = float(timing.get("round_points", 1.0)) * POINT
    if off < -across and off > -math.pi + across:
        info["round_s"] = float(info.get("round_s", 0.0)) + dt
    else:
        info["round_s"] = 0.0
    if info["round_s"] >= float(timing.get("round_s", 20.0)):
        new_sign = -sign
        aback = [] if a_try else _yards_aback_for(ship, new_sign)
        old, new = _tack_name(sign), _tack_name(new_sign)
        if aback:
            what = sail_name_on(ship, aback)
            info.update(
                {
                    "sign": new_sign,
                    "yards": [y.id for y in aback],
                    "round_s": 0.0,
                    "full_s": 0.0,
                    "sheets": 0.0,
                    "boxed": False,
                    "sheets_set": False,
                    "forced": True,
                }
            )
            info.pop("headsail", None)
            ship.note(
                "urgent",
                "ship.forced_round",
                f"She has been forced round through the wind and lies on the {new} tack, the "
                f"{what} to the mast: hove to on it. To stand on, fill away.",
                ship.name,
                {"old_tack": old, "tack": new, "yards": info["yards"], "hove_to": True},
            )
            return
        _hove_to_no_longer(
            ship,
            f"She has been forced round through the wind onto the {new} tack with nothing "
            f"aback: hove to no longer.",
            {"old_tack": old, "tack": new, "hove_to": False, "why": "forced round"},
            runner,
        )
        return
    if a_try:
        return
    # forced round onto this tack and hove to on it: the watch dips a settee left against its
    # mast when she is hove to no longer (package 75, the lead's ruling (3)(i))
    forced = runner if info.get("forced") else None
    # -- fallen off, the wind abaft the beam -----------------------------------------------
    # more than `abaft_points` from the wind for `abaft_s`: the helm and the sheets have
    # not brought her to (a brig under her topsails alone has no sheet to regulate by),
    # and a ship lying with the wind abaft her beam is not hove to. An all-lateen hull
    # (`all_lateen`) past the beam (`LATEEN_ABAFT_POINTS`; the lead's nudge 132, item 3), and
    # said with the way out
    lateen = all_lateen(ship)
    abaft = LATEEN_ABAFT_POINTS if lateen else float(timing.get("abaft_points", 9.0))
    if lateen:
        # her head's mean, her yaw smoothed (`_lateen_abaft`; the lead's nudge 159, item 4): by
        # her head alone the count began again each time she yawed inside the beam, and she lay
        # past it with sternway unsaid for the rest of the watch
        fallen = _lateen_abaft(info, off, dt, timing)
    elif off > abaft * POINT:
        info["abaft_s"] = float(info.get("abaft_s", 0.0)) + dt
    else:
        info["abaft_s"] = 0.0
    if not lateen:
        fallen = info["abaft_s"] >= float(timing.get("abaft_s", 120.0))
    if fallen:
        far = float(timing.get("far_points", 7.0)) * POINT
        sign = float(info.get("sign", 1.0))
        # an all-lateen hull said as she lies by her head's mean, which the watch judged her by
        lies = _lateen_lies(info, off) if lateen else off
        rel = sign * lies if lateen else wind_rel(ship, wind)
        out = lateen_no_longer(ship, sign, lies, far, way_off) if lateen else "."
        _hove_to_no_longer(
            ship,
            f"She has fallen off, the wind {units.wind_bearing_words(rel)}, and the helm and "
            f"the sheets will not bring her to: hove to no longer{out}",
            {
                "tack": _tack_name(1.0 if rel > 0 else -1.0),
                "hove_to": False,
                "why": "fallen off",
            },
            forced,
        )
        return
    # -- filled, and gathering way ------------------------------------------------------
    # nothing of hers aback and more way on than she lies to with; or, forced round onto
    # the other tack, her after yards full there and the same way on her. An all-lateen hull
    # with that way on her, ahead or astern, aback or not: her lateens drawing drive her
    # through it (the lead's nudge 132, item 3)
    if lateen:
        # the record's own count, kept for an all-lateen hull alone (every other ship's as before)
        moving = abs(dyn.u) > way_off and not info.get("forced")
        info["way_s"] = float(info.get("way_s", 0.0)) + dt if moving else 0.0
    if lateen and info["way_s"] >= float(timing.get("fill_s", 60.0)):
        rel = wind_rel(ship, wind)
        way = units.ms_to_knots(abs(dyn.u))
        how = "forereaches" if dyn.u > 0.0 else "drifts astern"
        # with a sail still to the mast from her heave-to she is said so, and `fill away` named
        # (nudge 142); else forereaching, the watch's own helm keeps her full and by
        # (`_hove_to_no_longer`), and no order is named beside it; in irons, or aback with
        # sternway, the way out is
        far = float(timing.get("far_points", 7.0)) * POINT
        out = lateen_no_longer(ship, float(info.get("sign", 1.0)), off, far, way_off)
        _hove_to_no_longer(
            ship,
            f"She {how} at {_knots(way)}, the wind {units.wind_bearing_words(rel)}: hove to no "
            f"longer{out}",
            {"tack": _tack_name(1.0 if rel > 0 else -1.0), "hove_to": False, "why": how},
            forced,
        )
        return
    if dyn.u > way_off and (info.get("forced") or not _aback_now(ship, info)):
        info["full_s"] = float(info.get("full_s", 0.0)) + dt
    else:
        info["full_s"] = 0.0
    if info["full_s"] >= float(timing.get("fill_s", 60.0)):
        rel = wind_rel(ship, wind)
        where = units.wind_bearing_words(rel)
        how = "Her after yards full, she" if info.get("forced") else "She has filled and"
        _hove_to_no_longer(
            ship,
            f"{how} gathers way, the wind {where}: hove to no longer.",
            {"tack": _tack_name(1.0 if rel > 0 else -1.0), "hove_to": False, "why": "filled"},
            forced,
        )


def _lateens_against_their_masts(ship: Ship) -> list[Sail]:
    """The whole lateens set whose yards hang on the weather side of their masts as the deck reads
    the wind, the side `change_lateen`'s precondition reads (package 90, A1b): forced round lying
    to, a lateen's yard stays where she hove to, as a settee's does."""
    lee = "larboard" if ship.dyn.apparent_wind_angle >= 0.0 else "starboard"
    on = [sl for sl in whole_lateens(ship) if sl.lug_side not in (None, lee)]
    return sorted(on, key=lambda sl: -lateen_yard_m(ship, sl))  # the main first


def _settees_against_their_masts(ship: Ship) -> list[Sail]:
    """The settees set whose yards hang on the weather side of their masts as the deck reads
    the wind, the side the dip order reads (`dip_settee`'s `against_the_mast`): forced round
    lying to, a kept settee's yard stays where she hove to (package 75, B3.3b)."""
    lee = "larboard" if ship.dyn.apparent_wind_angle >= 0.0 else "starboard"
    return [sl for sl in settees(ship) if sl.lug_side not in (None, lee)]


def _hove_to_no_longer(
    ship: Ship, text: str, data: dict[str, Any], forced_round: Any = None
) -> None:
    """The record cleared with an urgent line, and the helm told to keep her full and by
    on the tack she is on: a ship sailing off with her helm where the tending left it is
    nobody's, and a heading held might be the wind's eye.

    Package 75, the lead's ruling (3)(i) of 2026-11-10: where she was forced round through the
    wind lying to (`forced_round`, the runner, given by the record's forced-round branch), a
    settee set and lying against its mast is dipped by the watch, as fill away dips one
    (B3.3b), and the line says so. Left so, she sailed on full and by with it drawing two-thirds
    against its mast and nothing said (docs/dev/TuningNotes.md, B3.3b's "Found on the way" 1).
    The watch gives the settee's own dip (`dip_settee`), as the helmsman's watch boxes her off
    and braces up for him by the order (`keep_full_and_by`): its hands from the watch on deck,
    its times and words, its holds keeping every other order of the settee off it till it is
    hoisted to leeward, and its sheet as it lies; two judgements, for the lead, measured in the
    tuning notes ("The settee and the runner").

    The line is worded on what the dip does, its own lines after it (docs/dev/TuningNotes.md,
    "The review's mends of the two builds"):
    begun, "The watch dips the mainsail, lying against its mast."; begun by all hands called for
    it, the watch on deck too few (the bilander's larboard watch of two by night; the settee's
    files' `too_few: all hands`, the lead's ruling (1) of 2026-11-10), "The watch calls all hands
    to dip the mainsail, lying against its mast.", the call's own line after it; waiting, for
    hands or its turn, "The mainsail, lying against its mast, is to be dipped.", and it begins
    when there are hands for it (the watch changed, or all hands called); refused, nothing of a
    dip, and the refusal's line. Worded before it was begun, the line said the watch dipped it on
    the tick the dip was found to wait for hands, and the settee stayed against its mast to the
    watch's end."""
    dyn = ship.dyn
    end_lying_to(ship)
    dyn.helm_mode = HelmMode.FULL_AND_BY
    dyn.steady = False
    data = {**data, "speed_kn": round(units.ms_to_knots(dyn.u), 1), "heading": dyn.heading}
    dip = _settees_against_their_masts(ship) if forced_round is not None else []
    # package 90, A1b: a whole lateen left on its mast so is shifted by the watch, its own order
    # (`change_lateen`: all hands called, its party the yard's), as the settee is dipped
    shift = _lateens_against_their_masts(ship) if forced_round is not None else []
    notes = getattr(ship, "notes", None)
    at = len(notes) if isinstance(notes, list) else 0  # the line goes before the dip's own
    begun: list[Sail] = []
    called: list[Sail] = []  # begun by all hands called for it (`Runner._watch_too_few`)
    waiting: list[Sail] = []
    after: list[tuple[str, str, str]] = []
    for sl in dip:
        try:
            line = forced_round.start(ship, "dip_settee", sl.id, say_wait=False)
        except OrderError as e:
            why = str(e).strip().rstrip(".")
            why = why[:1].lower() + why[1:]
            after.append(
                ("evolution.failed", f"Could not dip {names_of_sails(ship, [sl])}: {why}.", sl.id)
            )
            continue
        inst = next(
            (
                i
                for i in reversed(forced_round.instances)
                if i.evo.id == "dip_settee" and i.subject_id == sl.id
            ),
            None,
        )
        if inst is None:
            continue  # failed as it began: the dip's own line says so
        if not inst.waiting:
            begun.append(sl)
            if inst.all_hands:
                called.append(sl)  # the dip's own file is a watch's work: all hands were called
            continue
        waiting.append(sl)
        if inst.waiting_for is None:
            after.append(("evolution.queued", line, sl.id))  # its turn behind other work
    shifted: list[Sail] = []
    shift_waiting: list[Sail] = []
    for sl in shift:
        try:
            line = forced_round.start(ship, "change_lateen", sl.id, say_wait=False)
        except OrderError as e:
            why = str(e).strip().rstrip(".")
            why = why[:1].lower() + why[1:]
            after.append(
                ("evolution.failed", f"Could not shift {names_of_sails(ship, [sl])}: {why}.", sl.id)
            )
            continue
        inst = next(
            (
                i
                for i in reversed(forced_round.instances)
                if i.evo.id == "change_lateen" and i.subject_id == sl.id
            ),
            None,
        )
        if inst is None:
            continue
        if not inst.waiting:
            shifted.append(sl)
            continue
        shift_waiting.append(sl)
        if inst.waiting_for is None:
            after.append(("evolution.queued", line, sl.id))
    said = ""
    if shifted:
        mast = "its mast" if len(shifted) == 1 else "their masts"
        said += (
            f" The watch calls all hands to shift {names_of_sails(ship, shifted)}, lying on {mast}."
        )
        data["lateens_shifted"] = [sl.id for sl in shifted]
    if shift_waiting:
        one = len(shift_waiting) == 1
        mast, be = ("its mast", "is") if one else ("their masts", "are")
        names = names_of_sails(ship, shift_waiting)
        said += f" {names[:1].upper() + names[1:]}, lying on {mast}, {be} to be shifted."
        data["lateens_to_be_shifted"] = [sl.id for sl in shift_waiting]
    if begun:
        mast = "its mast" if len(begun) == 1 else "their masts"
        who = "The watch calls all hands to dip" if called else "The watch dips"
        said += f" {who} {names_of_sails(ship, begun)}, lying against {mast}."
        data["settees_dipped"] = [sl.id for sl in begun]
        if called:
            data["all_hands_called"] = True
    if waiting:
        one = len(waiting) == 1
        mast, be = ("its mast", "is") if one else ("their masts", "are")
        names = names_of_sails(ship, waiting)
        said += f" {names[:1].upper() + names[1:]}, lying against {mast}, {be} to be dipped."
        data["settees_to_be_dipped"] = [sl.id for sl in waiting]
    note = (
        "urgent",
        "ship.filled",
        f"{text} The helm keeps her full and by.{said}",
        ship.name,
        data,
    )
    if isinstance(notes, list):
        notes.insert(min(at, len(notes)), note)
    else:
        ship.note(*note)
    for kind, line, sid in after:
        ship.note("notable" if kind == "evolution.failed" else "routine", kind, line, sid)


# The order her rig's line names at the heave-to's limit, she not lying to in her band (the lead's
# nudge 232, rule 1). She is not hove to then, her main topsail to the mast, and `fill away` is not
# taken (it is a ship hove to's order); `wear ship` fills her on the other tack, as it does every
# other hull whose heave-to fails (`HEAVE_TO_WAY_OUT`).
BAND_WAY_OUT = HEAVE_TO_WAY_OUT
# The order her watch's line names when she is told out of her band once said hove to: she is hove
# to, and `fill away` fills her on her tack.
BAND_FILL_AWAY = "'Fill away' fills her, and she stands on"


def band_lies_words(ship: Ship, off: float, near: float, off_kn: float) -> str:
    """How her rig lies outside her band, in true words (the lead's nudge 232, rule 1): her head
    from the wind, fallen off past `HOVE_TO_BAND_FAR` or come up inside `near`, and her way through
    the water at `off_kn` or more, forereaching, making a sternboard or sagging to leeward:
    "she has fallen off, her head seven points from the wind, with a knot and a half of
    sternway"."""
    dyn = ship.dyn
    ahead = units.ms_to_knots(dyn.u)
    through = units.ms_to_knots(dyn.speed)
    head = f"her head {_points_off_words(off)} from the wind"
    if off > HOVE_TO_BAND_FAR:
        said = f"she has fallen off, {head}"
    elif off < near:
        said = f"she has come up, {head}"
    else:
        said = f"she lies with {head}"
    if ahead >= off_kn:
        said += f", forereaching at {_knots(ahead)}"
    elif -ahead >= off_kn:
        said += f", with {_knots(-ahead)} of sternway"
    elif through >= off_kn:
        said += f", sagging to leeward at {_knots(through)}"
    return said


def _in_her_band(ship: Ship, off: float, timing: dict[str, float]) -> bool:
    """Whether her rig lies inside truth 12's band: her head between `near_points` and
    `HOVE_TO_BAND_FAR` from the wind, and her way through the water under `HOVE_TO_BAND_KN`."""
    near = float(timing.get("near_points", 4.0)) * POINT
    way = units.ms_to_knots(ship.dyn.speed)
    return way < HOVE_TO_BAND_KN and near <= off <= HOVE_TO_BAND_FAR


def out_of_her_lie(ship: Ship) -> str:
    """How a ship on record as hove to lies where she does not lie to, in the watch's own words
    (`band_lies_words`); "" while she does, and for a ship not on record. Read from her head and her
    way as they are this second, never from the heave-to's record: by the watch's own band where
    she is minded in one (`_in_her_band`); every other rig as her watch tends her, her head from
    `near_points` to `far_points` from the wind in the half points the watch says it in, and no
    more than `way_off_kn` of way on her, ahead or astern. Must 2 of the reader of the lateen
    words' follow-up (the lead's nudge 351)."""
    info, world = ship.extra.get("hove_to"), _world_of(ship)
    if not isinstance(info, dict) or world is None:
        return ""
    timing = lying_to_timing()
    off = lying_off(ship, world.wind, float(info.get("sign", 1.0)))
    near = float(timing.get("near_points", 4.0))
    way = float(timing.get("way_off_kn", 1.5))
    if info.get("band"):
        lies = _in_her_band(ship, off, timing)
    else:
        points = round(units.rad_to_points(off) * 2.0) / 2.0
        far = float(timing.get("far_points", 7.0))
        lies = near <= points <= far and abs(units.ms_to_knots(ship.dyn.u)) <= way
    return "" if lies else band_lies_words(ship, off, near * POINT, way)


def _say_out_of_band(
    ship: Ship, info: dict[str, Any], dt: float, wind: Wind, timing: dict[str, float]
) -> None:
    """Her rig said hove to (`info["band"]`) and out of her band since, her way through the water
    `way_off_kn` or more or her head outside `near_points` to `HOVE_TO_BAND_FAR`, for `fill_s`
    together (the lead's nudge 232, rule 1: "the same watch on her head as on her way"): said once
    a lying to, notable, in true words and naming the order that serves. Where she forereaches
    under more than her lying-to canvas the canvas's own line says it (`_say_canvas_short`), and
    this one is not said beside it."""
    if info.get("band_said") or info.get("canvas_short_said"):
        return
    off_kn = float(timing.get("way_off_kn", 1.5))
    near = float(timing.get("near_points", 4.0)) * POINT
    off = lying_off(ship, wind, float(info.get("sign", 1.0)))
    way = units.ms_to_knots(ship.dyn.speed)
    short = way >= HOVE_TO_BAND_KN and lying_to_canvas_short(ship)
    if short or _in_her_band(ship, off, timing):
        info.pop("band_out_s", None)
        return
    held = float(info.get("band_out_s", 0.0)) + dt
    info["band_out_s"] = held
    if held < float(timing.get("fill_s", 60.0)):
        return
    info["band_said"] = True
    info.pop("band_out_s", None)
    lies = band_lies_words(ship, off, near, off_kn)
    ship.note(
        "notable",
        "ship.lying_to",
        f"{lies[0].upper()}{lies[1:]}: out of her lie. {BAND_FILL_AWAY}.",
        ship.name,
        {
            "band": False,
            "off_points": round(units.rad_to_points(off), 1),
            "speed_kn": round(way, 2),
        },
    )


def keep_lying_to(ship: Ship, dt: float, wind: Wind, runner: Any = None) -> None:
    """Once a tick, from the runner: while she is hove to (`ship.extra["hove_to"]`) and no
    manoeuvre has the helm, the watch tends the helm and the sheets to hold her on her
    tack (`tend_lying_to`), which costs it `keep_hands` hands; she is judged
    (`_judge_lying_to`); and once a watch a routine line says how she lies. Lying a-try
    (`how: a-try`) keeps the helm its own script gave it and is judged only."""
    info = ship.extra.get("hove_to")
    if not isinstance(info, dict):
        if ship.extra.get("lying_to.hands"):
            lying_to_hands_off(ship)
        return
    for inst in getattr(runner, "instances", None) or ():
        if inst.evo.id in HELM_MANOEUVRES and not inst.waiting and inst.script is not None:
            return
    timing = lying_to_timing()
    kept = float(info.get("kept_s", 0.0)) + dt
    info["kept_s"] = kept
    clock = getattr(runner, "clock", None)
    a_try = info.get("how") == "a-try"
    if not a_try:
        manned = _lying_to_hands_on(ship, info, clock, timing)
        tend_lying_to(ship, info, dt, wind, timing, sheets=manned)
    _judge_lying_to(ship, info, dt, wind, timing, runner)
    if ship.extra.get("hove_to") is not info:
        return
    if not a_try:
        _say_canvas_short(ship, info, dt, timing)
        if info.get("band"):
            _say_out_of_band(ship, info, dt, wind, timing)
    # the routine line, one a watch: at the change of the watch by the ship's clock, or
    # every four hours of lying to where the runner has been given none
    if clock is not None:
        name = clock.watch()
        due = info.get("said_watch") not in (None, name)
        info["said_watch"] = name
    else:
        due = int(kept // 14400.0) > int((kept - dt) // 14400.0)
    if due:
        sign = float(info.get("sign", 1.0))
        off = lying_off(ship, wind, sign)
        data = {
            "tack": _tack_name(sign),
            "off_points": round(units.rad_to_points(off), 1),
            "speed_kn": round(units.ms_to_knots(ship.dyn.u), 1),
        }
        tack = _tack_name(sign)
        if info.get("band_said") and not _in_her_band(ship, off, timing):
            # told out of her lie, and out of it still: the watch's line says so, and not "lying
            # to" (the lead's nudge 259, item (a): "Lying to on the starboard tack, her head one
            # point and a half from the wind" was said sixteen seconds after she was told she had
            # come up out of her lie)
            near = float(timing.get("near_points", 4.0)) * POINT
            lies = band_lies_words(ship, off, near, float(timing.get("way_off_kn", 1.5)))
            text = (
                f"Out of her lie on the {tack} tack: {lies}; the watch tending the helm and the "
                f"sheets. {BAND_FILL_AWAY}."
            )
            data["band"] = False
        else:
            text = (
                f"Lying to on the {tack} tack, her head {_points_off_words(off)} from the wind; "
                "the watch tending the helm and the sheets."
            )
        ship.note("routine", "ship.lying_to", text, ship.name, data)


def _say_canvas_short(
    ship: Ship, info: dict[str, Any], dt: float, timing: dict[str, float]
) -> None:
    """She lies to under more than her lying-to canvas in a wind that wants it
    (`lying_to_canvas_short`: hove to by another road, in less wind, which has risen, or a reef
    shaken out since) and forereaches out of her lie, her way through the water `way_off_kn` or
    more for `fill_s` together (the lead's nudge 188, item 6): said once a lying to, notable, and
    naming the order that lays her to under it, as fault 80's line names the order that serves
    (`no_way_out`): "She forereaches at a knot and a half, lying to under more sail than her
    lying-to canvas, her main topsail and foresail not reefed. 'Heave to' takes the reefs in and
    lays her to again under it." A sail with a reef in, short of its bands, is "not close
    reefed". Nothing for any other ship."""
    if info.get("canvas_short_said"):
        return
    way = units.ms_to_knots(ship.dyn.speed)
    if way < float(timing.get("way_off_kn", 1.5)) or not lying_to_canvas_short(ship):
        info.pop("canvas_short_s", None)
        return
    held = float(info.get("canvas_short_s", 0.0)) + dt
    info["canvas_short_s"] = held
    if held < float(timing.get("fill_s", 60.0)):
        return
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle
    from freesail.orders.errors import join_names  # local import: the words' home

    info["canvas_short_said"] = True
    info.pop("canvas_short_s", None)
    yards = [ship.spars[y] for y in info.get("yards", ()) if y in ship.spars]
    short = lying_to_reefs(ship, yards)
    # a sail with a reef in, short of all its bands, is not close reefed; with none, not reefed
    none = [part_name(ship, sl.id) for sl, _ in short if sl.reefs <= 0]
    some = [part_name(ship, sl.id) for sl, _ in short if sl.reefs > 0]
    names = " and ".join(
        [f"{join_names(none, 'and')} not reefed"] * bool(none)
        + [f"{join_names(some, 'and')} not close reefed"] * bool(some)
    )
    ship.note(
        "notable",
        "ship.lying_to",
        f"She forereaches at {_knots(way)}, lying to under more sail than her lying-to canvas, "
        f"her {names}. 'Heave to' takes the reefs in and lays her to again under it.",
        ship.name,
        {"canvas_short": True, "speed_kn": round(way, 2)},
    )


def _points_off_words(off: float) -> str:
    """'six points', 'five points and a half', to the half point; in words to dead before the wind,
    'sixteen points' (the reader of the lead's nudge 372)."""
    from freesail.combat.guns import count_words  # local import: the words past twelve

    halves = max(0, int(round(units.rad_to_points(abs(off)) * 2.0)))
    whole, half = divmod(halves, 2)
    if whole == 0:
        return "half a point" if half else "no points"
    noun = "point" if whole == 1 else "points"
    return f"{count_words(whole)} {noun}{' and a half' if half else ''}"


def _sets_in_hand(ship: Ship) -> dict[str, Any]:
    """The sails whose setting is in hand or waiting, by id, with the runner's work for each."""
    runner = ship.extra.get("evolutions")
    return {
        inst.subject_id: inst
        for inst in getattr(runner, "instances", None) or ()
        if inst.evo.verb == "set" and inst.subject_id in ship.sails
    }


# The mark, in its params, of an after sail's setting held till she has paid off (said once;
# `Runner.start`, `Runner._start_waiting`).
HELD_TO_PAY_OFF = "held_to_pay_off"


def sail_still_making(ship: Ship) -> bool:
    """Whether sail she has been ordered to set, and stays under, is still to be set or going
    up: a setting of a sail of hers waiting, in hand or belayed for other work (not an after
    sail held till she has paid off, `HELD_TO_PAY_OFF`, which waits on the very turn). While it
    is so the helm does not, of its own judgement, take her across the wind's eye for a course
    (`orders.navigation`; package 133, the lead's ruling of 2026-12-04). Never on a hull with a
    whole lateen.

    On a vessel of one mast (the cutter, the smack) a square sail still making does not count:
    a cutter does not wait for her flying square topsail to go about; she stays under her
    mainsail and head sails, and is put about as she was before with her square topsail still
    to set or going up, its setting belayed for the tack as a tack always has. JUDGEMENT (the
    lead's word of 2026-12-04 on these measures), and no wider than one mast:

    - held for it, the cutter of the first action (data/scenarios/first-action.yaml), who on
      the trunk is put about at five minutes with 3.45 kn under mainsail, foresail and jib
      (tacked 512 s, topsail set 756 s, 39 guns fired in her hour), stood on south from her
      station, and her captain, chasing and engaging from that tack, took her round by the
      stern by the helm and aback: twenty-seven minutes pressed aback and no gun fired in the
      hour. Not held, she is the trunk's again at each of those points (512 s, 756 s, 39 guns);
    - the cutter of package 126's cruise (tests/test_mends_126.py, `CRUISE`): held, fifteen
      minutes pressed aback in the hour and off her course at the end; not held, the trunk's
      (tacked 511 s, two minutes);
    - the wider form, every fore-and-after (yards on fewer than two masts), was tried and was
      worse: the two schooners of the same cruise, not held for their fore topsail, tacked 645
      s and were taken aback five times, nearly nine minutes pressed aback; held, tacked 1,166
      s and a minute and a half (the trunk's, worn round, five minutes). A schooner's fore
      topsail is sail she stays under, and holds her.

    Nor on a lugger (her dipping lugs, `_lugs_all`): she goes about, or round by the stern, by
    dipping her lugs, which is an order of her captain's and none of the helm's, and without
    her mizen she will not keep full and by to wait. Measured on the lugger of the same cruise:
    held for her mizen she fell off five points in a minute and a half, the course then lay by
    the stern and was given her as a gybe by the helm, her lugs against their masts, and she
    lay taken aback three times and five minutes pressed aback in the hour, ending in irons
    with sternway; not held she is the trunk's (put about at five minutes, missed stays, and
    stood on with her way)."""
    if has_whole_lateen(ship) or _lugs_all(ship):
        return False
    one_mast = sum(1 for p in ship.spars.values() if p.cls == "mast") == 1
    for sail_id, inst in _sets_in_hand(ship).items():
        if inst.params.get(HELD_TO_PAY_OFF):
            continue
        if one_mast and ship.sails[sail_id].cls == "square":
            continue
        return True
    return False


def _sets_not_begun(ship: Ship, keep: set[str]) -> list[Any]:
    """Every setting of a sail of hers that waits (its turn or its hands) and is not held, of a
    sail outside `keep` that no hands are setting. A sail ordered twice (a scenario's `set plain
    sail` and the game's captain's) has two settings: both are given where both wait, and
    neither where the hands are at one, which is left to them."""
    runner = ship.extra.get("evolutions")
    sets = [
        inst
        for inst in getattr(runner, "instances", None) or ()
        if inst.evo.verb == "set" and inst.subject_id in ship.sails
    ]
    begun = {inst.subject_id for inst in sets if not inst.waiting}
    return [
        inst
        for inst in sets
        if inst.waiting
        and not inst.paused
        and inst.subject_id not in keep
        and inst.subject_id not in begun
    ]


def sails_to_lie_to_under(ship: Ship) -> set[str]:
    """The sails a ship with yards on two masts or more lies to under, set or not, by id: her
    topsails, her head sails and her driver (Luce 1884, ch. XXVI, pp. 440-441: the courses
    hauled up, a topsail to the mast and the others full, the jib sheet flat aft, the spanker
    sheet eased; the topgallant sails and royals settled or clewed up). What a heave-to waits
    for while it is still going up, and what it does not stop (`HeaveToScript`, package 133,
    carried fault 32)."""
    out = {
        sl.id
        for y in working_yards(ship)
        for sl in [ship.sail_of(y)]
        if sl is not None and sl.cls == "square" and ship.yard_level(y) == 1
    }
    out |= {sl.id for sl in _jib(ship)} | {sl.id for sl in after_gaff_sails_all(ship)}
    masts = [sp for sp in ship.spars.values() if sp.cls == "mast" and not sp.wrecked]
    fore_x = max((m.x_m for m in masts), default=0.0)
    out |= {
        sl.id
        for sl in ship.sails.values()
        if sl.cls == "jibheaded" and sl.x_m > fore_x and "topmast_staysail" in sl.id
    }
    return out


def sail_a_heave_to_stops(ship: Ship) -> list[Any]:
    """The runner's work a heave-to stops at the order (package 133, carried fault 32; the lead's
    ruling of 2026-12-04): the setting, not yet begun, of sail she does not need to lie to
    (`sails_to_lie_to_under`: every course, topgallant, royal, staysail and flying jib still
    waiting its turn or its hands). Sail the hands are already setting is left to them: begun
    work is not dropped, and what it sets forward of the backed yards is clewed up as she is
    brought to, as it always was (`light_sails_forward_of`). Before, plain sail went on being
    set over a ship heaving to: the corvette in 30 kn had her topgallants set after the order,
    one of them on the backed yards, forereached at five knots and a half and failed to heave
    to. Nothing for a fore-and-after or a hull with a whole lateen."""
    if len(_masts_with_yards(ship)) < 2 or has_whole_lateen(ship):
        return []
    return _sets_not_begun(ship, sails_to_lie_to_under(ship))


def sail_a_lie_a_try_stops(ship: Ship) -> list[Any]:
    """The runner's work a `lie a-try` stops at the order: the setting, not yet begun, of sail
    she does not lie a-try under (every sail but the topsail she lies under, her lying-to
    staysails and her storm canvas). Heaving to's rule (`sail_a_heave_to_stops`) carried to
    the one order (package 133, the lead's ruling of 2026-12-04). Before, plain sail ordered
    before a gale went on being set after the order: the bilander under the game's captain had
    her jib and her fore topmast staysail set in 35 kn, two and a half hours after `set plain
    sail`, and both blew out. Sail the hands are already setting is left to them. Nothing for
    a vessel with yards on one mast, one with no topsail to lie under, or a hull with a whole
    lateen."""
    if len(_masts_with_yards(ship)) < 2 or has_whole_lateen(ship):
        return []
    topsails = _topsails_on(ship, yards_to_back(ship))
    if not topsails:
        return []
    keep = {sl.id for sl in topsails}
    keep |= set(ship.groups.get("lying-to staysails") or [])
    keep |= set(ship.groups.get("storm canvas") or [])
    return _sets_not_begun(ship, keep)


def _square_stands_abaft(ship: Ship, backed: list[Spar]) -> bool:
    """Whether a square sail that can be kept full stands on a mast abaft the backed yards'."""
    masts = [ship.mast_of(y) for y in backed]
    if not masts or any(m is None for m in masts):
        return False
    x_backed = min(m.x_m for m in masts)
    return any(
        standing_sail_on(ship, [y]) is not None
        for y in working_yards(ship)
        if (m := ship.mast_of(y)) is not None and m.x_m < x_backed - 1e-9
    )


# The lying-to canvas of a ship with a whole lateen forward of the yards she lays to the mast (the
# polacre's fore lateen, her main topsail aback; the lead's nudge 188, after nudge 187's measure,
# docs/dev/TuningNotes.md, "The polacre's lying-to canvas"). Hove to as every other ship is, her
# main topsail to the mast and her fore lateen drawing at the trim it had full and by, she
# forereached out of truth 12's band from 12 kn on the polacre-of-war and 13 kn on the trader.
# Under this canvas, taken in before she is laid to, she lay inside it from 8 kn on both files.
# Every figure is JUDGEMENT, and the same for any ship the rule reaches; today that is her two files
# alone of the committed and her probe (`tests/rig_fixtures.py`), no other ship having a whole
# lateen forward of the yards she backs:
# - the topsails on the yards she lays to the mast close reefed, every band;
# - each whole lateen set forward of them reefed by its band (one reef), its sheet held at the
#   trim of a kept driver hove to (`HOVE_TO_DRIVER_APPARENT`);
# - her lying-to staysails (the file's `lying-to staysails`, her main staysail) set, sheeted flat
#   on the lee; none at or above the storm line (`orders.storm.STORM_CANVAS_KN`), as `lie
#   a-try`'s.
# From `LYING_TO_CANVAS_KN` of the mean true wind on (`navigation.mean_true_wind_kn`, read at the
# order): the game's moderate breeze (`units.describe_wind_strength`, a gentle breeze under it).
# Under it she lies as she did, unreefed: so she lay inside the band at 10 to 11 kn on both files,
# and under the canvas at 10 to 12, so that the band holds across the line whichever side of it
# the mean reads.
LYING_TO_CANVAS_KN = 11.0
# The mark, in its params, of a reef a heave-to orders itself for her lying-to canvas
# (`orders.verbs`): its start, and a wait for hands, are said by the heave-to's line at the order
# (`Runner._begin`, `Runner._take_hands`), and the heave-to waits behind it (`HeaveToScript`).
CANVAS_REEF = "canvas_reef"
# The mark, in its params, of a setting a heave-to orders itself for a sail her rig is laid to
# under (`lying_to_sets`; the lead's nudge 224): said by the heave-to's line at the order, as a
# reef's is, and waited behind; its reef, where her lying-to canvas wants one, given behind it.
CANVAS_SET = "canvas_set"
# A heave-to's own work for her lying-to canvas (`canvas_work`) waiting for hands is waited for no
# longer than the heave-to's own limit once begun (`way_off_timeout_s`, ten minutes), counted from
# its own turn, once no hand is at the work it waits behind (her weighing, or the order's other work
# done "in turn": `Runner._waits_its_turn`); past it the work is belayed, said, and she is laid to
# under what she has (`Runner._canvas_waits`; the lead's nudge 233, A5: its wait had no limit, nor
# the heave-to's behind it). Its time waited is kept in its params (`CANVAS_WAITED_S`).
CANVAS_WAIT_LIMIT_S = 600.0
CANVAS_WAITED_S = "canvas_waited_s"
# The mark, in a heave-to's params, of whether she takes her lying-to canvas, decided at the order
# (`orders.verbs`); with none (work started without an order), read from the wind as it begins.
LYING_CANVAS = "lying_canvas"
# The mark, in a heave-to's params, that it was given as she lay to under more than her lying-to
# canvas (`lying_to_canvas_short`): she is laid to again under it.
LAID_TO_AGAIN = "laid_to_again"
# Her rig's after lateen (`lateens_abaft_of`), laid to: its sheet hauled aft to this angle, as her
# people trim it to bring her to the wind, and from there worked by her watch as a spanker's sheet
# is (`_kept_after_sails`): one rule for her rig in every wind, by what she files (the lead's nudge
# 232, rule 2, "about 26 degrees in 25 kn"). Measured on both her files at `e9ea7836`, by night,
# from close-hauled, the wind abeam, on the quarter and dead aft in 8 to 25 kn
# (docs/dev/TuningNotes.md, "Her mizen lateen lying to"): its sheet left where it was hauled, at 20
# degrees, flatter, she came up to 27 degrees off under the canvas's line, at 32 she was not hove
# to from three roads in 25 kn, and at 26 she fell off to 69 to 77 degrees from the quarter and
# dead aft in 8 kn. Worked by her watch at 26, with her fore lateen at the kept driver's trim
# (`_lay_to`), she lay inside her band from every road in every wind.
HOVE_TO_AFTER_LATEEN = units.deg_to_rad(26.0)
# Her rig is said hove to only inside her band (the lead's nudge 232, rule 1): her way through the
# water under `HOVE_TO_BAND_KN` and her head between `near_points` and this from the wind, both held
# for `HOVE_TO_BAND_HOLD_S`, her watch's own minute (`fill_s`, by which she is told out of it: the
# same watch on her head as on her way). Truth 12's band, 45 to 65 degrees off and under 1.6 kn:
# out of it a minute once said hove to, she is told so (`_say_out_of_band`). Her minute is held
# under `way_off_kn`, a knot and a half, as she comes to, and from the heave-to's limit under this
# figure, the band's own (the lead's nudge 259, item (c)): at the limit she lay at 1.5 to 1.59 kn
# inside truth 12's band and was told she would not lie to. Held under this figure from the order,
# she was said hove to 7 to 55 s sooner on 90 of the 94 roads of her table measured (docs/dev/
# TuningNotes.md, nudge 259), nearly every tick of her rig's heave-to moved.
HOVE_TO_BAND_FAR = units.deg_to_rad(65.0)
HOVE_TO_BAND_KN = 1.6
HOVE_TO_BAND_HOLD_S = 60.0
# Her head's swing, read ahead this long at the rate it swings, when her minute in the band is held
# (`HeaveToScript._swinging_out`; the lead's nudge 259, item (a)): the word waits while it would
# carry her out of her band, and is said when her head is still or swings back into it. Before,
# under bare poles in 8 kn she was said hove to as her head came up past 46 degrees at a fifth of a
# degree a second, and was told out of her lie, come up to three points, a minute later.
HOVE_TO_BAND_SWING_S = 20.0


def lateens_forward_of(ship: Ship, yards: list[Spar]) -> list[Sail]:
    """The whole lateens bent on a mast forward of the masts of these yards (the polacre's fore
    lateen, of her main topsail's yards): what the lying-to canvas's rule reaches
    (`LYING_TO_CANVAS_KN`). None where there is no yard, or no whole lateen forward of them."""
    masts = [m for y in yards for m in [ship.mast_of(y)] if m is not None]
    if not masts:
        return []
    fore = max(m.x_m for m in masts)
    out = []
    for sl in ship.sails.values():
        if not is_whole_lateen(sl) or sl.state is SailState.UNBENT:
            continue
        yard = ship.yard_of(sl)
        mast = ship.mast_of(yard) if yard is not None else None
        if mast is not None and mast.x_m > fore + 1e-6:
            out.append(sl)
    return out


def lateens_abaft_of(ship: Ship, yards: list[Spar]) -> list[Sail]:
    """The whole lateens bent on a mast abaft the masts of these yards (the polacre's mizzen
    lateen, of her main topsail's yards), where a whole lateen is bent forward of them as well
    (`lateens_forward_of`): part of her lying-to canvas, its sheet hauled aft to lie to
    (`HOVE_TO_AFTER_LATEEN`; the lead's nudge 232, rule 2). None for any other ship."""
    if not lateens_forward_of(ship, yards):
        return []
    aft = min(m.x_m for y in yards for m in [ship.mast_of(y)] if m is not None)
    out = []
    for sl in ship.sails.values():
        if not is_whole_lateen(sl) or sl.state is SailState.UNBENT:
            continue
        yard = ship.yard_of(sl)
        mast = ship.mast_of(yard) if yard is not None else None
        if mast is not None and mast.x_m < aft - 1e-6:
            out.append(sl)
    return out


def _mean_wind_kn(ship: Ship) -> float | None:
    """The mean true wind in knots as the deck reads it (`navigation.mean_true_wind_kn`), or the
    World's last true wind for her where she has no readings (`orders.storm.true_wind_kn`)."""
    from freesail.orders import storm
    from freesail.orders.navigation import mean_true_wind_kn  # no cycle at load

    kn = mean_true_wind_kn(ship)
    return storm.true_wind_kn(ship) if kn is None else kn


def lying_to_canvas_wanted(ship: Ship, yards: list[Spar]) -> bool:
    """Whether a heave-to laying these yards aback takes her lying-to canvas: a whole lateen
    forward of them (`lateens_forward_of`) and `LYING_TO_CANVAS_KN` of mean true wind or more."""
    if not lateens_forward_of(ship, yards):
        return False
    kn = _mean_wind_kn(ship)
    return kn is not None and kn >= LYING_TO_CANVAS_KN


def lying_to_reefs(ship: Ship, yards: list[Spar]) -> list[tuple[Sail, int]]:
    """The reefs her lying-to canvas wants that are not in, each sail with how many, of the sails
    set and not being taken in (`canvas_reefs_wanted`): a topsail on these yards close reefed,
    every band; a whole lateen forward of them reefed by its band."""
    return [
        (sl, n)
        for sl in _topsails_on(ship, yards) + lateens_forward_of(ship, yards)
        if sl.is_set and not being_handed(ship, sl)
        for n in [canvas_reefs_wanted(ship, sl, yards)]
        if n
    ]


def canvas_reefs_wanted(ship: Ship, sail: Sail, yards: list[Spar]) -> int:
    """How many reefs her lying-to canvas wants in this sail that are not in, set or not: a topsail
    on these yards every band (close reefed), a whole lateen forward of them its band (one reef);
    none for a sail set flying, wrecked or with no band, which cannot be reefed. A sail being
    taken in at the order (`being_handed`) is set again by the heave-to and reefed behind it
    (`lying_to_sets`; the lead's nudge 224): before, its reef went behind the furl and failed,
    "it must be set to be reefed"."""
    if sail.flying or sail.wrecked or not sail.reef_bands:
        return 0
    if sail in _topsails_on(ship, yards):
        return max(sail.reef_bands - sail.reefs, 0)
    if sail in lateens_forward_of(ship, yards):
        return max(1 - sail.reefs, 0)
    return 0


def lying_to_staysails(ship: Ship) -> list[Sail]:
    """The file's `lying-to staysails` her lying-to canvas sets (her main staysail): bent and
    sound; none at or above the storm line, as `lie a-try`'s (`LieATryScript`)."""
    from freesail.orders import storm

    wind = storm.true_wind_kn(ship)
    if wind is not None and wind >= storm.STORM_CANVAS_KN:
        return []
    return [
        ship.sails[sid]
        for sid in ship.groups.get("lying-to staysails", [])
        if sid in ship.sails
        and not ship.sails[sid].wrecked
        and ship.sails[sid].state not in (SailState.UNBENT, SailState.BLOWN_OUT)
    ]


def lying_to_sails(ship: Ship, yards: list[Spar]) -> list[Sail]:
    """The sails her rig is laid to under, set or not (the lead's nudges 224 and 232, rule 3): the
    topsail on the yards she lays to the mast, each whole lateen forward of them and each abaft
    them (her main topsail, her fore lateen and her mizzen lateen). None for a ship the lying-to
    canvas's rule does not reach (`lateens_forward_of`)."""
    forward = lateens_forward_of(ship, yards)
    if not forward:
        return []
    return _topsails_on(ship, yards) + forward + lateens_abaft_of(ship, yards)


def lying_to_sets(ship: Ship, yards: list[Spar]) -> list[Sail]:
    """The sails of `lying_to_sails` a heave-to sets itself, at its order (the lead's nudges 224 and
    232, rule 3): furled or in the gear, not going up already (`_sets_in_hand`, which it waits
    for), bent and not blown out nor wrecked. `heave to` given alone ends with her hove to (the
    lead's nudge 188): before, she was laid to without them, and as she weighed, her lateens
    furled, she lay 64 to 90 degrees off the wind and the lead's probe failed from 20 kn. A sail
    the hands are taking in at the order (`being_handed`) is not set, nor reefed: its reef given
    behind the furl failed when the furl was done, "it must be set to be reefed" (the lead's find
    (a)). None at or above the storm line (`STORM_CANVAS_KN`), where her canvas sets nothing."""
    from freesail.orders import storm  # no cycle at load

    wind = storm.true_wind_kn(ship)
    if wind is not None and wind >= storm.STORM_CANVAS_KN:
        return []
    going = _sets_in_hand(ship)
    return [
        sl
        for sl in lying_to_sails(ship, yards)
        if sl.id not in going
        and not sl.wrecked
        and sl.state not in (SailState.UNBENT, SailState.BLOWN_OUT)
        and not sl.is_set
        and not being_handed(ship, sl)
    ]


def no_topsail_to_lay_aback(ship: Ship) -> str:
    """Her rig's refusal with no topsail on the yards she lays to the mast standing, going up, or
    to be set by the order (`lying_to_sets`), in words that name it, why, and the order that
    serves (the lead's nudge 232, rule 4): "The hands are taking in the main topsail, and no sail
    is left to lay aback: 'heave to' sets it once it is in." Before, "No sail is set on the
    mainsail to lay aback.", naming no order, and said with her mainsail set. "" for any other
    ship, and for her rig with no topsail bent on those yards."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    main = yards_to_back(ship)
    tops = _topsails_on(ship, main) if lateens_forward_of(ship, main) else []
    if not tops:
        return ""
    sail = tops[0]
    name = part_name(ship, sail.id)
    if sail.wrecked:
        return f"The {name} is wrecked: no sail is left to lay aback, and she cannot heave to."
    if sail.state is SailState.BLOWN_OUT:
        return (
            f"The {name} is blown out, and no sail is left to lay aback: 'shift the {name}' bends "
            "a new one."
        )
    if sail.state is SailState.UNBENT:
        return f"The {name} is not bent: no sail is left to lay aback. 'Bend the {name}' does it."
    if being_handed(ship, sail):
        return (
            f"The hands are taking in the {name}, and no sail is left to lay aback: 'heave to' "
            "sets it once it is in."
        )
    return f"No sail is set on the {name} to lay aback: 'set the {name}' sets it."


def lying_to_going_up(ship: Ship, yards: list[Spar]) -> list[Sail]:
    """The sails of `lying_to_sails` whose setting is in hand or waiting: the heave-to waits for
    them (`HeaveToScript._awaited`) and gives their canvas reef behind them (the lead's nudge
    224: "if the lateen is going up, the heave-to waits for it")."""
    going = _sets_in_hand(ship)
    return [sl for sl in lying_to_sails(ship, yards) if sl.id in going]


def lying_to_staysails_lost(ship: Ship, stays: list[Sail]) -> list[str]:
    """Her lying-to staysails she cannot set (`lying_to_staysails` passes them over), each said as
    she is laid to without it, with the order that gives her one (the lead's nudge 224: "said
    plainly in one line that names the order that serves"): "her main staysail is blown out, and
    she lies to without it: 'shift the main staysail' bends a new one". Unbent, `bend` bends it;
    wrecked, no order. None at or above the storm line, where the canvas sets none."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle
    from freesail.orders import storm

    wind = storm.true_wind_kn(ship)
    if wind is not None and wind >= storm.STORM_CANVAS_KN:
        return []
    out = []
    for sid in ship.groups.get("lying-to staysails", []):
        sl = ship.sails.get(sid)
        if sl is None or sl in stays:
            continue
        name = part_name(ship, sid)
        said = f"her {name} is {sl.describe_state()}, and she lies to without it"
        if sl.wrecked:
            out.append(said)
        elif sl.state is SailState.BLOWN_OUT:
            out.append(f"{said}: 'shift the {name}' bends a new one")
        else:
            out.append(f"{said}: 'bend the {name}' bends it")
    return out


def canvas_work(params: dict[str, Any]) -> bool:
    """Whether work is a heave-to's own, given at its order for the sails her rig is laid to under:
    a reef of her lying-to canvas (`CANVAS_REEF`) or a setting (`CANVAS_SET`). Its start and any
    wait for hands are said by the heave-to's line at the order, and the heave-to waits for it."""
    return bool(params.get(CANVAS_REEF) or params.get(CANVAS_SET))


def canvas_work_in_hand(ship: Ship) -> set[str]:
    """The sails whose setting or reef for a heave-to (`canvas_work`) is in hand or waiting."""
    runner = ship.extra.get("evolutions")
    return {
        inst.subject_id
        for inst in getattr(runner, "instances", None) or ()
        if canvas_work(inst.params) and inst.subject_id in ship.sails
    }


def lying_to_canvas_short(ship: Ship) -> bool:
    """She lies to (the heave-to's record; not a-try) under more than her lying-to canvas in a wind
    that wants it: hove to by another road (in less wind, which has risen; or under the canvas,
    and a reef shaken out since), a reef her canvas wants not in (`lying_to_reefs`). `heave to` is
    taken then, and lays her to again under it (`LAID_TO_AGAIN`)."""
    record = ship.extra.get("hove_to")
    if not isinstance(record, dict) or record.get("how") == "a-try":
        return False
    yards = [ship.spars[y] for y in record.get("yards", ()) if y in ship.spars]
    return lying_to_canvas_wanted(ship, yards) and bool(lying_to_reefs(ship, yards))


def _reefed_words(ship: Ship, sail: Sail) -> str:
    """'main topsail close reefed', 'foresail reefed': a sail of her lying-to canvas as it stands
    (a sail of one band is reefed, never close reefed)."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    name = part_name(ship, sail.id)
    if sail.reefs <= 0:
        return name
    if sail.reefs >= sail.reef_bands > 1:
        return f"{name} close reefed"
    return f"{name} reefed"


def lying_to_canvas_words(ship: Ship, ids: list[str], backed: str = "") -> list[str]:
    """Her lying-to canvas as it stands, for a line: each set sail of `ids` reefed, or a lying-to
    staysail set ("foresail reefed", "main staysail set"); any other is not named, nor the sail
    laid to the mast (`backed`, its part name), which the line names in its own words."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    stays = set(ship.groups.get("lying-to staysails") or ())
    out = []
    for sid in ids:
        sl = ship.sails.get(sid)
        if sl is None or not sl.is_set or part_name(ship, sid) == backed:
            continue
        if sl.reefs > 0:
            out.append(_reefed_words(ship, sl))
        elif sid in stays:
            out.append(f"{part_name(ship, sid)} set")
    return out


class HeaveToScript(Script):
    """Heave to (after Luce 1866 ch. XXVI 'To heave to'): haul up the courses, lay the
    yards of the mast carrying the most square sail aback (the main topsail to the mast),
    the rest full, and put the helm a-lee. Hauling up the courses is done directly here
    rather than through their own evolutions, which is milestone 2's simplification.

    Package 37f: her way is taken off first. The helm is not lashed a-lee: it is tended
    from the first tick as the watch tends it afterwards (`tend_lying_to`), eased and
    righted as she comes up, so that the way she carries does not take her head through
    the wind. "Hove to" is said when she lies on her tack between `near_points` and
    `far_points` from the wind with less than `way_off_kn` of way and her head quiet for
    `lie_s`; or at `way_off_timeout_s`, if she is on her tack with the wind before the
    beam, and otherwise the evolution fails in words. The backed yards and the tack are
    then written in ``ship.extra["hove_to"]``: the record that she is hove to, which the
    watch keeps her by (`keep_lying_to`) and which fill away, or whatever else ends it,
    clears (`end_lying_to`).

    A ship with a whole lateen forward of the yards she lays to the mast (the polacre; the lead's
    nudge 188) is laid to in a moderate breeze and more under her lying-to canvas
    (`LYING_TO_CANVAS_KN`): the reefs it wants are given at the order (`orders.verbs`) and the
    heave-to waits behind them (`_awaited`); as she is laid to her lying-to staysails are set flat
    and her forward lateen's sheet held at a kept driver's trim (`_lying_to_canvas`), and the line
    names the canvas she lies under. Reefed beforehand, she is laid to under it at once. In every
    wind, under her canvas or unreefed, she is said hove to by her way through the water
    (`by_way`; the lead's nudge 202)."""

    # class defaults for the fields package 37f added, so that a heave-to caught mid-way
    # in a checkpoint from an earlier build loads and goes on
    def wants_her_stopped(self) -> str:
        return "she is heaving to"

    headsail: Sail | None = None
    full: tuple | list = ()
    info: dict[str, Any] | None = None
    quiet_s = 0.0
    off = 0.0
    way_was = 0.0
    slowing = 1.0
    coming: dict | None = None  # her coming to the beam first (`_come_to`), while it lasts
    canvas = False  # laid to under her lying-to canvas (the lead's nudge 188), read as she begins
    by_way = False  # said hove to by her way, her rig in every wind (the lead's nudge 202)
    luffing = False  # her rig's way no longer falling: luffed for it as the watch does (202)
    off_was: float | None = None  # her head from the wind a tick before (`swinging`)
    swinging = 0.0  # radians a second her head swings from the wind by, smoothed (nudge 259 (a))
    lateens_awaited_said = False  # its wait for her lateens said (`waits_yet`), set once said
    # read at the order before it gives the sails her rig is laid to under (`orders.verbs`): the
    # topsail it will set counts as one to lay to the mast (`_sets_its_topsail`). Never so when it
    # begins, when it is set or she is refused as before.
    sets_coming = False

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.yards = yards_to_back(ship)
        self.sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
        self.swing: YardSwing | None = None
        self.headsail: Sail | None = None
        self.full: list[Spar] = []  # the yards that stay full, braced up for the tack
        self.info: dict[str, Any] = {}
        self.quiet_s = 0.0
        # given behind her lateens' setting, the runner's line at the order says it waits for
        # it ("will follow 'set the mainsail'"), and `waits_yet` says no second; the reefs of
        # her lying-to canvas, which the order gives itself, are not her lateens
        self.lateens_awaited_said = bool(self._awaited() - canvas_work_in_hand(ship))
        self.off = 0.0
        self.way_was = units.ms_to_knots(abs(ship.dyn.u))
        self.slowing = 1.0  # knots a second her way is falling by, smoothed

    def holds(self) -> set[str]:
        return {self.ship.name} | {y.id for y in working_yards(self.ship)} | self._awaited()

    def _lateens_awaited(self) -> set[str]:
        """An all-lateen hull's whole lateens whose setting is in hand or waiting, set or not
        set the others; empty for any other hull. She lies to under them both: with her main
        lateen alone she failed in 25 kn (fault 79's measure)."""
        ship = self.ship
        if not all_lateen(ship):
            return set()
        lateens = {sl.id for sl in ship.sails.values() if is_whole_lateen(sl)}
        return lateens & set(_sets_in_hand(ship))

    def waits_yet(self) -> bool:
        """Kept waiting, on an all-lateen hull, while the setting of her lateens is in hand or
        waits, whether it was given before the heave-to or after it (the
        runner reads `_awaited` as the order is given, and work waits behind work given before
        it); said once. She lies to under them (fault 79). The lead's nudge 185, item 2: given
        while she weighed, with `set the mainsail and the mizen` after it, the heave-to began as
        she came under way, its check read with her lateens' setting waiting and taken for it,
        and they waited behind it for hands; she fell off past the beam and it failed 180 s on.
        With none going up when it would begin, its check refuses it in fault 79's words."""
        awaited = self._lateens_awaited()
        if not awaited:
            return False
        if not self.lateens_awaited_said:
            self.lateens_awaited_said = True
            names = sails_listed(self.ship, [self.ship.sails[i] for i in sorted(awaited)])
            self.ship.note(
                "routine",
                "evolution.waiting",
                f"'Heave to' waits for {names} to be set: she lies to under her lateens.",
                self.ship.name,
            )
        return True

    def yields_to(self, other: Any) -> bool:
        """Whether, waiting for her lateens (`waits_yet`), it stands out of the way of their
        setting given after it, which waited behind it for its hold on them (`_awaited`)."""
        return getattr(other.evo, "verb", "") == "set" and (
            other.subject_id in self._lateens_awaited()
        )

    def _awaited(self) -> set[str]:
        """The sails she lies to under that are still going up (`sails_to_lie_to_under`, their
        setting in hand or waiting): held, so that the heave-to waits its turn behind their
        setting as work waits behind work on the same part, and the log says so in the runner's
        words ("'Heave to' will follow 'set the main topsail', which the hands are still at.").
        Package 133, carried fault 32: given while the main topsail was being set, the heave-to
        passed it over, laid the fore topsail aback alone, and she paid off. Luce has the main
        topsail to the mast (1884, ch. XXVI); a seaman waits the minute for it. Nothing for a
        fore-and-after or a hull with a whole lateen, but two waits, each where it applies: an
        all-lateen hull's whole lateens going up where none is set, since she lies to under them
        (fault 79, `lateens_unset`; given with none set nor going up, she is refused); and the
        reefs of her lying-to canvas, in hand or waiting (`canvas_work_in_hand`; the lead's
        nudge 188), which the heave-to that gave them waits behind, holding no hands, and begins
        when they are in. A hull that has both waits for both (the trunk's merge, nudge 221). Her
        rig (a whole lateen forward of the yards she lays to the mast) waits for the sails it is
        laid to under going up, too, whether the heave-to gave them (`lying_to_sets`) or they were
        given before it (the lead's nudge 224: her fore lateen set as she weighed)."""
        ship = self.ship
        canvas = canvas_work_in_hand(ship)
        if all_lateen(ship) and not whole_lateens(ship):
            lateens = {sl.id for sl in ship.sails.values() if is_whole_lateen(sl)}
            return (lateens & set(_sets_in_hand(ship))) | canvas
        if has_whole_lateen(ship):
            return canvas | {sl.id for sl in lying_to_going_up(ship, yards_to_back(ship))}
        if self.fore_and_after():
            return canvas
        return (sails_to_lie_to_under(ship) & set(_sets_in_hand(ship))) | canvas

    def _sets_its_topsail(self) -> bool:
        """Her rig's topsail on the yards she lays to the mast is not standing and the order sets
        it (`lying_to_sets`; the lead's nudges 224 and 232, rule 3), furled or in the gear, or it
        is going up and the order waits for it (`lying_to_going_up`; the lead's find (d): given
        while her main topsail was still going up, the heave-to was refused, "No sail is set on
        the mainsail to lay aback")."""
        main = yards_to_back(self.ship)
        if standing_sail_on(self.ship, main) is not None:
            return False
        tops = {sl.id for sl in _topsails_on(self.ship, main)}
        coming = lying_to_sets(self.ship, main) + lying_to_going_up(self.ship, main)
        return bool(tops & {sl.id for sl in coming})

    def _no_after_sail(self) -> bool:
        """The yards she would back are her foremost mast's (the fore topsail to the mast) and
        nothing can be kept full abaft them: no square sail standing on a mast abaft, and no
        driver set. A ship of three masts with her main topsail alone to lay aback is hove to
        under it as she always was."""
        ship = self.ship
        with_yards = _masts_with_yards(ship)
        backed_masts = {ship.mast_of(y).id for y in self.yards if ship.mast_of(y)}
        foremost = max(with_yards, key=lambda m: m.x_m).id if with_yards else None
        if len(with_yards) < 2 or backed_masts != {foremost}:
            return False
        if _square_stands_abaft(ship, self.yards):
            return False
        return not any(sl.is_set for sl in after_gaff_sails_all(ship))

    def fore_and_after(self) -> bool:
        """A vessel whose yards are all on one mast (a topsail schooner, a cutter): hove to
        the fore-and-after's way (package 32e; Luce 1884, ch. XXXIV, 'To Heave to':
        "Haul flat aft the main sheet, putting the helm down, and haul the staysail sheet
        to windward"), with her topsail to the mast as well if it is set. Yards on a
        schooner's main above its lower mast count for no mast with yards (package 75, B3.4,
        `Ship.on_schooner_mast`): she is hove to so with her fore topsail to the mast, and her
        main's yards are braced up full with the rest."""
        return len(_masts_with_yards(self.ship)) < 2

    def _backed_name(self) -> str:
        """The sail laid to the mast, for the log: the first on the backed yards that is
        set and not being handed (package 37k: says which), else as `sail_name_on`."""
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        sail = standing_sail_on(self.ship, self.yards)
        return (
            part_name(self.ship, sail.id)
            if sail is not None
            else sail_name_on(self.ship, self.yards)
        )

    def check(self, words: dict[str, Any]) -> str | None:
        # Package 37k: a sail that is set is laid aback, never one furled or in the gear,
        # nor one the hands are taking in (`being_handed`); the yards and the head sail
        # are chosen afresh when the work begins, since it may have waited its turn.
        self.yards = yards_to_back_set(self.ship)
        square_set = standing_sail_on(self.ship, self.yards) is not None
        if self.sets_coming and self._sets_its_topsail():
            # her rig: the topsail she lays to the mast is set by the order (`lying_to_sets`; the
            # lead's nudge 224), and she is laid to under it when it is set, not under another
            self.yards = yards_to_back(self.ship)
            square_set = True
        if self.fore_and_after():
            if not square_set and innermost_head_sail(self.ship, standing=True) is None:
                if lateens_alone(self.ship):
                    # a rig of whole lateens with no head sail and no braced yard aboard: nothing
                    # to bring her to, and her lying to under her lateens is not built (package
                    # 90, A1a; the xebec's words, her A1 (7)); a boat's and a schooner's refusal
                    # as it was. It is what she carries, not what is set, of the yards and the
                    # head sails alike (the lead's nudges 43 and 46, item 3): a yard with its sail
                    # furled, or a jib furled, can still be set, and she is told what is not set
                    return lateens_will_not(self.ship, LATEENS_WILL_NOT_LIE_TO)
                return (
                    "No head sail is set to haul to windward, nor a topsail to lay aback"
                    f"{scud_instead(self.ship)}."
                )
            if not square_set:
                self.yards = []
        elif not self.yards:
            return "She has no square yards to lay aback."
        elif not square_set:
            # her rig: the topsail she lays to the mast named, why it cannot be, and the order that
            # serves (the lead's nudge 232, rule 4); every other ship's words as before
            lost = no_topsail_to_lay_aback(self.ship)
            if lost:
                return lost
            return f"No sail is set on the {sail_name_on(self.ship, self.yards)} to lay aback."
        elif not has_whole_lateen(self.ship) and self._no_after_sail():
            # one topsail forward to lay aback and nothing abaft it to keep full (package 133,
            # carried fault 32): with the fore topsail to the mast the after sails keep her by
            # the wind (Luce 1884, ch. XXVI, p. 440); with none she pays off before it. Refused,
            # naming what would serve; before, it was begun, and failed ten minutes on with her
            # head off the wind and the helm amidships.
            from freesail.evolutions.runner import part_name  # local import to avoid a cycle

            aback = self._backed_name()
            backed = {sl.id for y in self.yards for sl in [self.ship.sail_of(y)] if sl}
            tops = [
                sl
                for sl in _topsails_on(self.ship, yards_to_back(self.ship))
                if sl.id not in backed
            ]
            serve = [
                f"the {part_name(self.ship, sl.id)}"
                for sl in tops[:1] + after_gaff_sails_all(self.ship)
                if sl.state is not SailState.UNBENT and not sl.wrecked
            ]
            if not serve:
                return f"She has no after sail to lie to with the {aback} to the mast."
            return (
                f"She has no after sail set to lie to with the {aback} to the mast: set "
                f"{' or '.join(serve)} first."
            )
        wanted = self.params.get("tack")
        if wanted in ("port",):
            wanted = "larboard"
        if wanted and wanted != self.ship.dyn.tack:
            return (
                f"She is on the {self.ship.dyn.tack} tack; "
                f"tack or wear first to heave to on the {wanted}."
            )
        if "hove_to" in self.ship.extra and not self.params.get(LAID_TO_AGAIN):
            return "She is hove to already."
        # an all-lateen hull lies to under her lateens: with none set nor going up, refused,
        # naming them (fault 79; `lateens_unset`)
        return lateens_unset_refusal(self.ship)

    def begin(self, words: dict[str, Any]) -> None:
        dyn = self.ship.dyn
        self.sign = 1.0 if dyn.tack == "starboard" else -1.0
        # her lying-to canvas, as the order decided it, or by the wind now (the lead's nudge 188)
        decided = self.params.get(LYING_CANVAS)
        if lying_to_canvas_wanted(self.ship, self.yards) if decided is None else bool(decided):
            self.canvas = True  # else the class default: a heave-to without it pickles as before
        if lateens_forward_of(self.ship, self.yards):
            self.by_way = True  # her rig, whatever the wind (the lead's nudge 202)
        if self.params.get(LAID_TO_AGAIN):
            # lying to under more than her lying-to canvas, she is laid to again under it: the
            # record she lay by is laid aside, and written anew when she lies to
            self.ship.extra.pop("hove_to", None)
        self.ship.extra.pop(LATEEN_IN_IRONS, None)  # a heave-to anew: the last one's mark gone
        self.ship.extra.pop(LATEEN_LEFT_ABACK, None)
        if all_lateen(self.ship):
            world = _world_of(self.ship)
            wind_from = (
                world.wind.direction_from if world is not None else estimated_wind_from(self.ship)
            )
            off = self.sign * units.relative_bearing(dyn.heading, wind_from)
            if off > LATEEN_ABAFT_POINTS * POINT + LATEEN_COME_TO_NEAR:
                self._come_to(wind_from)
                return
        self._lay_to()

    def _come_to(self, wind_from: float) -> None:
        """An all-lateen hull with the wind abaft her beam is brought to the wind before she is
        laid to (the lead's nudge 148, item 4): her head steered up to the beam, every yard with
        its sail braced for the wind there and her lateens' and head sheets hauled in to the
        wind she has as she comes (`_coming_to`), and laid to there (`_lay_to`). Laid to at once
        from a broad reach, her topsail aback and her lateens trimmed for the wind on her
        quarter, she came up and fell off again past the far point with no way, and failed
        (`LATEEN_COME_TO_NEAR`'s note)."""
        dyn = self.ship.dyn
        beam = LATEEN_ABAFT_POINTS * POINT
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = units.wrap_2pi(wind_from - self.sign * beam)
        dyn.steady = False
        ch = close_hauled_true_angle(self.ship)
        yards = [y for y in working_yards(self.ship) if self.ship.sail_of(y) is not None]
        self.swing = YardSwing(
            yards,
            [trim_angle(self.sign * beam, y.brace_limit, ch) for y in yards],
            self.timing_value("brace_s", 45.0),
        )
        self.phase = "come_to"
        self.coming = {"near_s": 0.0, "t": 0.0}
        self.note(
            "Luffed her up to bring the wind abeam, trimming the yards and sheets as she comes."
        )

    def _lay_to(self) -> None:
        """Lay her to: her yards aback and full, her courses hauled up, her sheets and her helm
        (every ship from the order; an all-lateen hull brought to the beam first, `_come_to`)."""
        dyn = self.ship.dyn
        # The yards that stay full are braced up for the tack as she comes to (Luce 1884,
        # ch. XXVI, 'To heave to, having the wind aft, or on the quarter': "brace the
        # mizzen topsail sharp up ... meet her, as she comes to, with the helm, and by
        # bracing up the head yards, and hauling aft the head sheets"). Package 37f: left
        # as they were trimmed for a wind on the quarter they are all but square, and
        # with her head five points from the wind every sail she has is then aback: the
        # brig brought to from a run so went astern at a knot and a half for as long as
        # she lay. By the wind already they do not move.
        head, after = head_and_after_yards(self.ship)
        sharp = sharp_up_targets(self.ship, head, after)
        self.full = [y for y in working_yards(self.ship) if y not in self.yards]
        braced_up = any(
            abs(self.sign * sharp.get(y.id, y.brace_limit) - y.brace_angle) > units.deg_to_rad(3.0)
            and self.ship.sail_of(y) is not None
            and self.ship.sail_of(y).is_set
            for y in self.full
        )
        self.swing = YardSwing(
            self.yards + self.full,
            [-self.sign * y.brace_limit for y in self.yards]
            + [self.sign * sharp.get(y.id, y.brace_limit) for y in self.full],
            self.timing_value("brace_s", 45.0),
        )
        dyn.helm_mode = HelmMode.RUDDER
        dyn.target_rudder = self.sign * units.deg_to_rad(self.timing_value("helm_deg", 15.0))
        dyn.steady = False
        self.phase = "back_after_yards"
        courses = [sl for sl in lowest_square_sails(self.ship) if sl.is_set]
        for sl in courses:
            sl.state = SailState.IN_THE_GEAR
        # a lugger (package 43b): her dipping lugs are lowered as a ship's courses are
        # hauled up, and she lies to under her topsails, the main to the mast, her jib and
        # her mizen sheeted flat (judgement: a lug cannot be laid aback, and a great lug
        # aback is the accident "qui ne se peut sauver que par un miracle", Forfait 1788
        # p. 52; under the fore lug alone she forereached at nearly five knots). Never a
        # settee (package 75, `lugger_lugs`): below.
        lowered = lugger_lugs(self.ship)
        for sl in lowered:
            sl.state = SailState.IN_THE_GEAR
        if lowered:
            sheets_to(self.ship, boom_sails(self.ship), None, None)
        drivers = after_gaff_sails(self.ship)
        # The driver: brailed up on a ship whose backed yards are amidships and whose
        # mizzen topsail, full, balances her (package 10; the frigate with it set came head
        # to wind with sternway). Kept, with its sheet eased, on a vessel whose backed
        # yards are on her aftermost mast (a brig's main): no square sail is then full
        # abaft the backed one, and brailed up she falls off to a run (package 32e; Luce
        # 1866, ch. XXVI: "regulate by easing off ... the spanker ... sheets").
        eased: list[Sail] = []
        with_yards = _masts_with_yards(self.ship)
        backed_masts = {self.ship.mast_of(y).id for y in self.yards if self.ship.mast_of(y)}
        aftermost = min(with_yards, key=lambda m: m.x_m).id if with_yards else None
        backed_aft = aftermost in backed_masts and len(with_yards) > 1
        if drivers and not backed_aft and not _square_stands_abaft(self.ship, self.yards):
            # the fore topsail to the mast and no square sail to keep full abaft it (a brig
            # with her main topsail in): the driver is her after sail and is kept, its sheet
            # eased, as where the backed yards are aftermost (package 133, carried fault 32;
            # Luce 1884, ch. XXVI, p. 441, "To heave to with the fore topsail to the mast": "it
            # may be necessary to ... ease the spanker sheet"). Brailed up, as it was, she had
            # nothing abaft and fell off before the wind.
            backed_aft = True
        if drivers and backed_aft:
            eased = drivers
            draw_sheets(self.ship, drivers, None, HOVE_TO_DRIVER_APPARENT)
            drivers = []
        for sl in drivers:
            sl.state = SailState.IN_THE_GEAR
        # A settee, her after sail (package 75; Ext §5.7): never lowered as the lugger's lugs
        # are, but worked by the driver's rule, which the lead's ruling on Ext §14 item 3
        # holds for it unless the measured figures say otherwise: kept with its sheet eased
        # where the backed yards are on her aftermost mast with yards (the bilander's main,
        # laid aback by its file's `heave_to_aback`), else clewed up aloft, its yard standing
        # (D4(a); `SETTEE_KEPT_HOVE_TO` False clews it up there too).
        clewed: list[Sail] = []
        setts = settees(self.ship)
        if setts and backed_aft and SETTEE_KEPT_HOVE_TO:
            eased = eased + setts
            draw_sheets(self.ship, setts, None, HOVE_TO_DRIVER_APPARENT)
        else:
            for sl in setts:
                sl.state = SailState.IN_THE_GEAR
                sl.yard_lowered = False
            clewed = setts
        words = []
        if courses:
            words.append("hauled up the courses")
        if lowered:
            words.append(f"lowered {names_of_sails(self.ship, lowered)}")
        if clewed:
            words.append(f"clewed up {names_of_sails(self.ship, clewed)}")
        if drivers:
            words.append(f"brailed up {names_of_sails(self.ship, drivers)}")
        if eased:
            sheet = names_of_sails(self.ship, eased).replace("the ", "")
            words.append(f"eased off the {sheet} sheet")
        if words:
            text = "; ".join(words) + "."
            self.note(text[0].upper() + text[1:])
        light = light_sails_forward_of(self.ship, self.yards)
        for sl in light:
            sl.state = SailState.IN_THE_GEAR
        if light:
            # with the sails under the bowsprit among them, named as a list ("the fore
            # topgallant, the spritsail and the sprit topsail": package 75, Ext §4.3); every
            # other ship's words as they have always been
            sprit = any(self.ship.under_bowsprit(sl) for sl in light)
            names = _names(self.ship, light) if sprit else names_of_sails(self.ship, light)
            self.note(f"Clewed up {names}.")
        self.headsail = None
        if self.fore_and_after():
            # the fore-and-after's way (Luce 1884, ch. XXXIV, 'To Heave to'): the main
            # sheet flat aft, the staysail sheet to windward, the helm down
            self.headsail = innermost_head_sail(self.ship, standing=True)
            booms = boom_sails(self.ship)
            sheets_to(self.ship, booms, None, None)
            if self.headsail is not None:
                sheets_to(self.ship, [self.headsail], "weather", None)
            words = []
            if booms:
                boom_names = names_of_sails(self.ship, booms).replace("the ", "")
                words.append(f"Hauled flat aft the {boom_names} sheet")
            if self.headsail is not None:
                words.append(f"{names_of_sails(self.ship, [self.headsail])} sheet to windward")
            if self.yards:
                words.append(f"braced the {self._backed_name()} aback")
            text = "; ".join(words) + f"; {self._helm_words()}."
            self.note(text[0].upper() + text[1:])
        else:
            # "regulate by easing off, or hauling aft, the spanker and jib sheets" (Luce
            # 1866, ch. XXVI): the head sheets hauled aft, so that the jibs draw as she
            # comes up and hold her head off (package 32e, measured on the frigate: with
            # them eased she came head to wind and gathered sternway; hauled aft she lies
            # five points off at a knot, truth 12)
            sheets_to(self.ship, head_sails(self.ship), None, None)
            up = "; braced up the other yards" if braced_up else ""
            self.note(
                f"Braced the {self._backed_name()} aback{up}; hauled aft the "
                f"head sheets; {self._helm_words()}."
            )
        # The other fore-and-aft sails that stay drawing (the staysails abaft the fore
        # mast, a schooner's foresail, a fore-and-after's jib): a sheet eased for a wind
        # free is hauled aft to the trim of a wind six points on the bow, where she is to
        # lie ("hauling aft the head sheets", Luce 1884, ch. XXVI, of heaving to with the
        # wind on the quarter). Left eased they shake when she has come to, and the
        # schooner brought to from a run went astern for it (package 37f). One held on
        # the weather side (a ship that has been taken aback and come round with her
        # sheets where they were) is shifted over to leeward the same way.
        others = shifted_sails(self.ship)
        if self.fore_and_after():
            others += [sl for sl in head_sails(self.ship) if sl is not self.headsail]
        lee = _lee_name(self.sign)
        for sl in others:
            wanted = yard_trim.wanted_sheet_angle(sl.curve_class, HOVE_TO_DRIVER_APPARENT)
            reading = yard_trim.read_sheet(self.ship, sl)
            eased = reading.angle > wanted + units.deg_to_rad(1.0)
            if reading.free or reading.held_to_windward or eased:
                yard_trim.set_sheet_angle(self.ship, sl, min(reading.angle, wanted), lee)
                sl.shivering = False
        # An all-lateen hull (`all_lateen`; the lead's nudge 132, item 3; the tartane's report
        # §26.7): her lateens' sheets trimmed to the wind she has as she is brought to, as her
        # yards are braced, the trim `trim sails` gives them. A sheet hauled flat by a trim made
        # while she swung, her sail going up, held the guarda-costa's head off past the beam
        # with sternway on her, and `trim sails` given first brought her to. Trimmed for her lie
        # six points on the bow instead, her files lay to in every road, but the probe filled
        # away from that lie into irons in 51 scenes of 70 (old: 8). Every other ship is as
        # before.
        lateens = [sl for sl in whole_lateens(self.ship) if sl is not self.headsail]
        if lateens and all_lateen(self.ship):
            # Kept full and by, her sheets hauled in by the watch for a point nearer than six
            # (X-9), they are eased to the trim of a wind six points on the bow, where she is to
            # lie. Left as they were hauled, the tartanes were hove to from full and by on 155 roads
            # of 216 in 8 to 30 kn, for 168 before the watch hauled them; eased, on all 216. Every
            # lie taken so was begun with the wind nearer than six points, 1,200 of 1,200
            # (docs/dev/TuningNotes.md, X-9).
            hauled = hauled_for_the_helm(self.ship)
            draw_sheets(self.ship, lateens, lee, HOVE_TO_DRIVER_APPARENT if hauled else None)
            names = names_of_sails(self.ship, lateens)
            sheet = "sheet" if len(lateens) == 1 else "sheets"
            self.note(f"Trimmed {names} {sheet} to {'lie to' if hauled else 'the wind'}.")
        self.info = {"yards": [y.id for y in self.yards], "sign": self.sign}
        if self.headsail is not None:
            self.info["headsail"] = self.headsail.id
        # her rig's after lateen (the lead's nudge 232, rule 2): its sheet hauled aft to lie to, as
        # her people trim it to bring her to the wind. Left as the course she came from had it, from
        # a free wind she forereached at 1.7 to 2.4 kn in 20 and 25 kn, 61 to 63 degrees off.
        after = [sl for sl in lateens_abaft_of(self.ship, self.yards) if sl.is_set]
        for sl in after:
            yard_trim.set_sheet_angle(self.ship, sl, HOVE_TO_AFTER_LATEEN, lee)
            sl.shivering = False
        if self.by_way:
            self.info["band"] = True  # minded in her band by the watch (`_say_out_of_band`)
        if self.canvas:
            self._lying_to_canvas(lee, after)
        elif self.by_way:
            # under the canvas's line her fore lateen eased to the kept driver's trim, as under
            # her canvas (the lead's nudge 232, rule 2: one rule for her rig in every wind). Left
            # drawing as the course she came from had it, with her mizen worked by her watch, she
            # fell off to 68 to 82 degrees from the quarter and dead aft in 8 and 10 kn; eased,
            # her mizen's sheet left where it was hauled, she came up to 44 degrees off from
            # close-hauled, abeam and the quarter (docs/dev/TuningNotes.md)
            forward = [sl for sl in lateens_forward_of(self.ship, self.yards) if sl.is_set]
            draw_sheets(self.ship, forward, lee, HOVE_TO_DRIVER_APPARENT)
            said = []
            if forward:
                sheet = "sheet" if len(forward) == 1 else "sheets"
                said.append(f"eased {names_of_sails(self.ship, forward)} {sheet}")
            if after:
                names = names_of_sails(self.ship, after).replace("the ", "")
                sheet = "sheet" if len(after) == 1 else "sheets"
                said.append(f"hauled aft the {names} {sheet}")
            if said:
                text = " and ".join(said) + " to lie to."
                self.note(text[0].upper() + text[1:])

    def _lying_to_canvas(self, lee: str, after: list[Sail] | None = None) -> None:
        """Her lying-to canvas as she is laid to (`LYING_TO_CANVAS_KN`; the lead's nudge 188): her
        lying-to staysails set and sheeted flat on the lee, and each whole lateen set forward of
        the backed yards held at a kept driver's trim (`HOVE_TO_DRIVER_APPARENT`), its reef taken
        before; said in one line, and the canvas written in the record for the lines after
        (`words`, the fill away's). The watch's tending works neither sheet (`tend_lying_to`)."""
        ship = self.ship
        stays = lying_to_staysails(ship)
        newly = [sl for sl in stays if not sl.is_set]
        for sl in newly:
            sl.state = SailState.SET
            sl.reefs = 0
        sheets_to(ship, stays, lee, None)
        forward = [sl for sl in lateens_forward_of(ship, self.yards) if sl.is_set]
        draw_sheets(ship, forward, lee, HOVE_TO_DRIVER_APPARENT)
        said = []
        if newly:
            sheets = "its sheet" if len(newly) == 1 else "their sheets"
            said.append(f"set {names_of_sails(ship, newly)}, {sheets} flat aft")
        elif stays:
            sheets = "sheet" if len(stays) == 1 else "sheets"
            names = names_of_sails(ship, stays).replace("the ", "")
            said.append(f"hauled flat aft the {names} {sheets}")
        worked = []
        if forward:
            sheet = "sheet" if len(forward) == 1 else "sheets"
            worked.append(f"eased {names_of_sails(ship, forward)} {sheet}")
        if after:
            # her after lateen's sheet, hauled aft by `_lay_to` (the lead's nudge 232, rule 2)
            sheet = "sheet" if len(after) == 1 else "sheets"
            names = names_of_sails(ship, after).replace("the ", "")
            worked.append(f"hauled aft the {names} {sheet}")
        if worked:
            said.append(" and ".join(worked) + " to lie to")
        said += lying_to_staysails_lost(ship, stays)
        if said:
            text = "; ".join(said) + "."
            self.note(text[0].upper() + text[1:])
        backed = [sl.id for sl in _topsails_on(ship, self.yards) if sl.is_set]
        self.info["canvas"] = backed + [sl.id for sl in forward + stays]

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        if self.phase == "come_to":
            self._coming_to(dt, wind, factor)
            return
        self.t += dt
        assert self.swing is not None
        dyn = self.ship.dyn
        if self.info is None:  # begun under an earlier build: the record as it wrote it
            self.info = {"yards": [y.id for y in self.yards], "sign": self.sign}
            if self.headsail is not None:
                self.info["headsail"] = self.headsail.id
        swung = self.swing.advance(dt, factor)
        # the helm and the sheets tended from the first: eased as she comes up, so that
        # her way does not carry her head through the wind (the hands at the braces and
        # the sheets are the evolution's own); and her rig, once her way is no longer falling,
        # luffed a point for each knot she carries, as the watch keeps her (`luffing`)
        self.off = tend_lying_to(self.ship, self.info, dt, wind, self.timing, nearer=self.luffing)
        if self.off_was is not None and dt > 0.0:
            self.swinging = 0.9 * self.swinging + 0.1 * (self.off - self.off_was) / dt
        self.off_was = self.off
        if not swung:
            return
        self.phase = "take_way_off"
        near = self.timing_value("near_points", 4.0) * POINT
        far = self.timing_value("far_points", 7.0) * POINT
        way = units.ms_to_knots(abs(dyn.u))
        quiet = abs(dyn.r) <= units.deg_to_rad(self.timing_value("quiet_deg_s", 0.25))
        # her way off: under `way_off_kn`, or no longer falling (a fore-and-after hove to
        # forereaches a knot or two in a breeze, and that is her way of lying to)
        self.slowing = 0.9 * self.slowing + 0.1 * (self.way_was - way) / max(dt, 1e-9)
        self.way_was = way
        off_kn = self.timing_value("way_off_kn", 1.5)
        most_kn = self.timing_value("way_most_kn", 4.5)
        ahead_kn = units.ms_to_knots(dyn.u)
        # her way no longer changing, ahead or astern (package 37p: with sternway she lies
        # to with the way she has, drifting, where the heave-to waited for a way that
        # never came and failed in the captain's trials' gale, five knots astern)
        settled = (
            abs(self.slowing) <= self.timing_value("way_steady_kn_s", 0.004) and ahead_kn < most_kn
        )
        if self.by_way and settled:
            # her rig said hove to by her way (below): her way no longer falling under the
            # heave-to's tending, which does not luff her for the way she carries as she is
            # brought to, she is luffed for it from here as the watch keeps her lying to
            # (`keep_lying_to`). The lead's nudge 202: said by her way with no luff, she lay at
            # 1.6 to 1.7 kn in 10 to 10.9 kn, unreefed, and was said hove to at the heave-to's
            # limit out of truth 12's band; luffed, she comes under `way_off_kn` within a minute,
            # 49 to 57 degrees off, as she did in the watch's hands once said hove to before.
            self.luffing = True
        lateen = all_lateen(self.ship)
        # an all-lateen hull lies to with her way under `way_off_kn` alone
        # (`LATEEN_ABAFT_POINTS`'s note); a ship under her lying-to canvas with her way through
        # the water under it, her drift with it (the lead's nudge 188, item 4: said when her way
        # was no longer falling, she was said hove to at 1.61 to 1.88 knots in 25 to 35 kn, above
        # truth 12's band, and lay inside it at a knot and less within five minutes); and her rig
        # so in every wind, unreefed under the canvas's line as well (the lead's nudge 202: said
        # when her way was no longer falling, she was said hove to at 1.62 to 1.87 knots in 9.5 to
        # 10.9 kn, just under `LYING_TO_CANVAS_KN`)
        # the heave-to's limit: from it her rig's minute is held under her band's own figure
        limit = self.t >= self.timing_value("way_off_timeout_s", 600.0)
        if self.canvas or self.by_way:
            band_kn = HOVE_TO_BAND_KN if self.by_way and limit else off_kn
            way_off = units.ms_to_knots(dyn.speed) < band_kn
        else:
            way_off = way < off_kn if lateen else way < off_kn or settled
        # her rig said hove to only inside her band (the lead's nudge 232, rule 1): her head no
        # further off than `HOVE_TO_BAND_FAR` and her way off, held `HOVE_TO_BAND_HOLD_S`; her head
        # need not be still as well, the band being what she lies in (in 8 kn she yaws a point
        # about her mark, and was never still a minute together)
        band_far = HOVE_TO_BAND_FAR if self.by_way else far
        if near <= self.off <= band_far and way_off and (quiet or self.by_way):
            self.quiet_s += dt
        else:
            self.quiet_s = 0.0
        # an all-lateen hull lying past the beam as she is brought to, by her head's mean with her
        # yaw smoothed, for the watch's own time (`abaft_s`): she will not lie to, and is told so
        # then (the lead's nudge 159, item 4: told at `way_off_timeout_s` alone before, so that on
        # her road from 56 degrees she drifted astern past the beam unsaid for up to 580 s)
        past = lateen and _lateen_abaft(self.info, self.off, dt, self.timing)
        hold = HOVE_TO_BAND_HOLD_S if self.by_way else self.timing_value("lie_s", 20.0)
        # her rig inside her band at the limit is given the rest of its hold: she is said hove to
        # when it is held, or told how she lies the tick she leaves it
        if self.quiet_s >= hold and not (self.by_way and self._swinging_out(near, band_far)):
            self._hove_to()
        elif (limit and not (self.by_way and self.quiet_s > 0.0)) or past:
            if self.by_way:
                # her rig at the limit out of her band: never said hove to, but how she lies, in
                # true words, and the order that serves (the lead's nudge 232, rule 1). Before, on
                # her tack with the wind before the beam, she was said hove to all the same,
                # forereaching at up to 3.3 kn.
                dyn.target_rudder = 0.0
                self.fail(self._out_of_band_words(near, off_kn))
            elif not lateen and POINT < self.off < 8 * POINT and ahead_kn < most_kn:
                self._hove_to()  # on her tack, the wind before the beam: she lies to
            else:
                dyn.target_rudder = 0.0
                # told past the beam by her head's mean, she is said as she lies by it
                lies = _lateen_lies(self.info, self.off) if past else self.off
                rel = self.sign * lies if past else wind_rel(self.ship, wind)
                why = (
                    f"she would not lie to on the {_tack_name(self.sign)} tack, the wind "
                    f"{units.wind_bearing_words(rel)}; the "
                    f"{self._backed_name()} left aback and the helm amidships"
                    if self.yards
                    else f"she would not lie to on the {_tack_name(self.sign)} tack; the helm "
                    "amidships"
                )
                if lateen:
                    if way >= off_kn and near <= lies <= far:
                        how = "forereaches" if ahead_kn > 0.0 else "drifts astern"
                        why += f", and she {how} at {_knots(way)}"
                    way_off = units.knots_to_ms(off_kn)
                    said = lateen_way_out(self.ship, lies, far, way_off)
                    aback = lateen_left_aback(self.ship, self.sign)
                    if said == LATEEN_FULL_AND_BY and aback:
                        # her helm keeps her on her course, but the topsail stays to the mast: the
                        # order named braces it full, and `fill away` is taken from here (the
                        # lead's nudge 146, item 1, as item 5 of nudge 142 for the watch's line)
                        self.ship.extra[LATEEN_LEFT_ABACK] = self.sign
                        it = "it" if len(aback) == 1 else "them"
                        said = f"'Fill away' braces {it} full and fills her"
                    why += f". {said}"
                else:
                    why += f". {HEAVE_TO_WAY_OUT}"
                self.fail(why)

    def _swinging_out(self, near: float, far: float) -> bool:
        """Whether her head, at the rate it swings (`swinging`), would be out of her band within
        `HOVE_TO_BAND_SWING_S`: then the word "Hove to" waits (the lead's nudge 259, item (a))."""
        ahead = self.off + self.swinging * HOVE_TO_BAND_SWING_S
        return not near <= ahead <= far

    def _out_of_band_words(self, near: float, off_kn: float) -> str:
        """Her rig at the heave-to's limit outside her band (the lead's nudge 232, rule 1): how she
        lies, in true words (`band_lies_words`), with the sail left aback, and the order that
        serves: "she will not lie to on the starboard tack, and has fallen off, her head seven
        points from the wind; ...". After "Could not heave to: " it has no colon of its own, and
        "her band" is the measure's word, not a seaman's (the lead's nudge 259: "she will not lie
        to in her band on the starboard tack: she has fallen off, ..." before)."""
        lies = band_lies_words(self.ship, self.off, near, off_kn).removeprefix("she ")
        left = f"the {self._backed_name()} left aback and the helm amidships"
        return (
            f"she will not lie to on the {_tack_name(self.sign)} tack, and {lies}; {left}. "
            f"{BAND_WAY_OUT}."
        )

    def _coming_to(self, dt: float, wind: Wind, factor: float) -> None:
        """Her head coming up to the beam (`_come_to`): the yards braced as she comes, the lateens'
        and the head sheets drawn to the wind she has; laid to once her head has been within
        `LATEEN_COME_TO_NEAR` of the beam for `lie_s`, or after `LATEEN_COME_TO_S` all the same.
        The heave-to's own time begins when she is laid to."""
        assert self.swing is not None and self.coming is not None
        self.swing.advance(dt, factor)
        lee = _lee_name(self.sign)
        sails = [sl for sl in whole_lateens(self.ship) + head_sails(self.ship) if sl.is_set]
        draw_sheets(self.ship, sails, lee, None)
        off = lying_off(self.ship, wind, self.sign)
        beam = LATEEN_ABAFT_POINTS * POINT
        self.coming["t"] += dt
        near = abs(off - beam) <= LATEEN_COME_TO_NEAR
        self.coming["near_s"] = self.coming["near_s"] + dt if near else 0.0
        if (
            self.coming["near_s"] >= self.timing_value("lie_s", 20.0)
            or self.coming["t"] >= LATEEN_COME_TO_S
        ):
            self._lay_to()

    def _hove_to(self) -> None:
        # the count of her time past the beam as she was brought to (`_lateen_abaft`) begins again
        # once she lies to: the watch's own (nudge 159, item 4); only an all-lateen hull has one
        self.info.pop("abaft_s", None)
        self.ship.extra["hove_to"] = self.info
        self.ship.extra.pop(LATEEN_IN_IRONS, None)
        self.ship.extra.pop(LATEEN_LEFT_ABACK, None)
        self.finish()

    def remaining_s(self) -> float:
        brace = self.swing.remaining_s() if self.swing else self.timing_value("brace_s", 45.0)
        if self.phase == "take_way_off":
            return max(0.0, self.timing_value("lie_s", 20.0) - self.quiet_s)
        return brace + self.timing_value("lie_s", 20.0)

    def words(self) -> dict[str, Any]:
        tack = _tack_name(self.sign)
        astern = units.ms_to_knots(-self.ship.dyn.u)
        drifting = ""
        if astern >= self.timing_value("way_off_kn", 1.5):
            # package 37p: she lies to with the way she has, and the line says so
            from freesail.crew.model import number_words  # local import: the words' home

            drifting = f"; she has {number_words(round(astern))} knots of sternway, and drifts"
        if not self.yards and getattr(self, "headsail", None) is not None:
            # no yards to lay aback (a fore-and-after with no topsail set, a lugger, a schooner
            # whose fore yards are all shot away): hove to under her fore-and-aft canvas, her
            # main sheet flat aft and her staysail's sheet to windward (Luce 1884, ch. XXXIV,
            # 'To Heave to'), with nothing "to the mast" (package 75, the lead's ruling (3) of
            # 2026-11-07, B3.4b; "..., fore staysail sheet to windward, to the mast, ..."
            # before it)
            from freesail.evolutions.runner import part_name  # local import to avoid a cycle

            held = part_name(self.ship, self.headsail.id)
            lying = f"under her fore-and-aft canvas, {held} sheet to windward"
            return {
                "backed": held,
                "lying": lying,
                "hove_tack": tack,
                "drifting": drifting,
                "helm": self._helm_words(),
                "braces": braces_manned(self.ship),  # the first line's (package 90, A2)
            }
        backed = self._backed_name()
        lying = f"{backed} to the mast"
        canvas = (self.info or {}).get("canvas")
        if canvas:
            # under her lying-to canvas (the lead's nudge 188): "main topsail close reefed to the
            # mast, foresail reefed, main staysail set"
            sail = standing_sail_on(self.ship, self.yards)
            if sail is not None and sail.reefs > 0:
                lying = f"{_reefed_words(self.ship, sail)} to the mast"
            rest = lying_to_canvas_words(self.ship, list(canvas), backed)
            lying = ", ".join([lying, *rest])
        return {
            "backed": backed,
            "lying": lying,
            "hove_tack": tack,
            "drifting": drifting,
            "helm": self._helm_words(),
            "braces": braces_manned(self.ship),  # the first line's (package 90, A2)
        }

    def _helm_words(self) -> str:
        """`helm a-lee`, or that it does not answer with the helm shot away (package 116:
        she is brought to by her sails alone), in the words of her helm (package 90, A3)."""
        return helm_words(self.ship)["aside"] if helm_lost(self.ship) else "helm a-lee"

    def data(self) -> dict[str, Any]:
        d = super().data()
        d.update(
            {
                "tack": _tack_name(self.sign),
                "off_points": round(units.rad_to_points(self.off), 1),
                "speed_kn": round(units.ms_to_knots(self.ship.dyn.u), 1),
            }
        )
        return d


class FillAwayScript(Script):
    """Fill away after lying to (Luce 1866 ch. XXVI 'To fill away, after lying
    to with the main topsail to the mast': 'Right the helm, haul aft the head
    sheets ... As she falls off, brace up the after yards ... and trim to the
    course'). Hove to she lies close to the wind with little way or some
    sternway; braced full from there she is only taken aback. So first she is
    let fall off: the helm is kept a-lee while she has sternway (the rudder
    then throws her head off) and put up once she gathers headway, until her
    head is ``fill_off_deg`` off the true wind (far enough for the backed
    sails to fill when braced) or ``fall_off_timeout_s`` has passed. Lying
    hove to as heave_to leaves her, five points off, she needs no falling
    off and is braced at once. Then every yard that is aback is braced round
    full over ``brace_s`` and the helm given its course. The courses and driver
    that heaving to hauled up stay as they are: setting them again is the
    captain's order.

    Package 37f (the review's 5.8 and 10.3: "fill away picks the old course or the wrong
    tack"): she is filled on the tack she is on, the side the wind is on now, and not on
    the tack the record says she hove to on; a ship that had put herself about was taken
    back through the wind by it with every sail aback, three times in game 9. The yards
    braced round are those that are aback for that tack, whichever mast they are on.
    `fill away and steer <course>` (`params["course_deg"]`): when she is full the helm
    has that course, if it can be laid on the tack she is on (more than half a point
    outside close-hauled, the wind on the same side). She is braced full by the wind
    first, as with no course, and then pays off to it, her yards and sheets trimmed to
    the wind she has every `retrim_s` as it draws aft (Luce: "As she falls off ... trim to
    the course"), and to the course's own wind when her head is within half a point of
    it or `pay_off_timeout_s` has passed; braced at once for a course with the wind
    abaft the beam, as this first did, the frigate's topsails lifted with her head
    still five points from the wind and the log said "Her sails aback". A course that
    cannot be laid so is said, and she is kept full and by on her tack. With no course
    she is steered close-hauled on her tack, as before.

    Package 75, B3.3b (Ext §5.7): a settee kept set hove to whose yard hangs on the weather side
    of the tack she is to be filled on, as one forced round through the wind lying to leaves it
    (`_judge_lying_to` changes her tack and her yards, not its side), is dipped to her lee first,
    as she lies (`_dip_settee`): lowered, passed round abaft the mast with its tack shifted to the
    weather bow and hoisted on the lee over `settee_dip_s` by the crew's factor, its sheet drawn
    for the wind she will have full and by, as the tack changes it (`SetteeChange`, the tack's
    words), while her hands tend the helm and the head sheets as the watch does
    (`tend_lying_to`); then she is let fall off and filled away as from any heave-to. Left so, it
    drew against its mast at two-thirds and no line said so; dipped as she fell off instead, the
    settee down while she had next to no way, it brought the bilander's head to the wind when it
    was hoisted, and she was taken aback after "Filled away" (docs/dev/TuningNotes.md, B3.3b).
    Two judgements, for the lead: dipped first, as she lies, and not as the tack changes it; and
    its sheet as hoisted, for full and by with the way she has, never trimmed again by the fill
    away (as it trims no kept settee: "trim sails" is the captain's). B3.3b's review: with a
    settee set, whether it is dipped is read at the first tick from the wind itself, as the tack
    is (`_first_tick`), not at the order from the deck's reading; belayed while it is being
    dipped, the settee is said to be left lowered on deck (`left_words`)."""

    # class defaults for the fields package 37f added (a checkpoint from an earlier build)
    course: float | None = None
    not_laid = ""
    signed = False
    phase_t = 0.0
    retrim_in = 0.0
    last_trim = False
    # package 75, B3.3b: set on the script only when a settee is to be dipped, so that a fill
    # away's pickle is as it was unless one arises (a checkpoint from an earlier build loads too):
    # the dip, the record her hands tend her by meanwhile, and when she began to fall off
    settee_change: SetteeChange | None = None
    lying: dict[str, Any] | None = None
    fall_t0 = 0.0
    # B3.3b's review: true from the order to the first tick when a settee is set, the dip read
    # then by the wind (`_first_tick`); the field is gone again once read
    wind_to_read = False
    # package 90, A1b: a whole lateen on her weather side, shifted first as she lies, as a
    # settee is dipped (set on the script only when one is, the pickle otherwise as before)
    lateen_change: LateenChange | None = None
    # the lead's nudge 159, item 1: an all-lateen hull not on her tack as she is braced full, how
    # she lies and the order that fills her (`lateen_astray_words`), for the line; set only then
    astray = ""
    # the lead's nudge 188, item 5: her lying-to canvas as the heave-to's record named it, said
    # in the line as it stands when she fills (`lying_to_canvas_words`); set only where there was
    canvas_left: tuple[str, ...] = ()

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
        self.yards: list[Spar] = working_yards(ship)
        self.swing: YardSwing | None = None
        self.new_course = ship.dyn.heading
        course = params.get("course_deg")
        self.course: float | None = (
            None if course is None else units.wrap_2pi(units.deg_to_rad(float(course)))
        )
        self.not_laid = ""  # why the course said could not be given her, in words
        self.signed = False  # the tack read from the true wind, at the first tick

    def holds(self) -> set[str]:
        held = {self.ship.name} | {y.id for y in self.yards}
        held |= self._hold_settees()  # from the order (package 75, the lead's (3)(iii))
        change = self.settee_change
        if change is not None and not change.done:
            held |= set(change.ids)  # a settee being dipped, till it is hoisted (package 75)
        lateens = self.lateen_change
        if lateens is not None and not lateens.done:
            held |= set(lateens.ids)  # a lateen being shifted, till it is set (package 90)
        return held

    def check(self, words: dict[str, Any]) -> str | None:
        # an all-lateen hull her heave-to left in irons, or said hove to no longer with a sail
        # still to the mast, is filled from where she lies (the lead's nudges 137 and 142); every
        # other ship as before
        if "hove_to" not in self.ship.extra and not lateen_fill_away_taken(self.ship):
            return "She is not hove to."
        return None

    def _dip_settee(self) -> bool:
        """A settee set on the weather side of the tack she is to be filled on, dipped to her lee
        before she is let fall off (package 75, B3.3b; Ext §5.7): True if one is, and she is in
        the phase `dip_settee` till it is up. Kept hove to by the driver rule, its yard hangs
        where she hove to, and forced round through the wind lying to it is on the weather side of
        the tack she lies on, against its mast. Dipped as the tack changes it (D3(b), Ext §5.5:
        `SetteeChange`, with the tack's words), the hands at its jeers and tack; one on her lee
        is left as it is. A ship with no settee set has nothing here."""
        lee = _lee_name(self.sign)
        change = SetteeChange(self.ship)
        change.ids = [i for i in change.ids if self.ship.sails[i].lug_side != lee]
        # package 90, A1b: a whole lateen on that tack's weather side, shifted first as she lies
        # (`LateenChange`, the tack's rate), as the settee is dipped; one on her lee is let be
        lateens = [sl.id for sl in whole_lateens(self.ship) if sl.lug_side != lee]
        if not change.ids and not lateens:
            return False
        if change.ids:
            self.settee_change = change  # first, as before, so that its pickle is as it was
        self.lying = {"sign": self.sign}  # the tending's own record, on the tack she is on
        self.phase = "dip_settee"
        self.ship.dyn.steady = False
        if change.ids:
            change.change(lee, self.timing_value("settee_dip_s", SETTEE_DIP_S), SETTEE_DIPPED_WORDS)
            self.note(
                f"Dip the {change.names()}: lower the yard, pass it round abaft "
                f"{change.masts()} and shift the tack to the weather bow."
            )
        if lateens:
            shift = LateenChange(self.ship, lateens, lee)
            said = shift.begin(lateen_change_s_per_m())
            if said:
                self.lateen_change = shift
                self.note(said)
        return True

    def _dip_tick(self, dt: float, wind: Wind, factor: float, rel: float) -> None:
        """The settee being dipped as she lies (package 75, B3.3b): her hands tend the helm and
        the head sheets to keep her on her tack as the watch would (`tend_lying_to`, the
        heave-to's figures); the tack read from the wind itself, its yard is hoisted on that
        tack's lee with its sheet drawn for the wind she will have full and by with the way she
        has, as the tack hoists it (`full_and_by_apparent`); then she is let fall off."""
        change = self.settee_change
        lateens = self.lateen_change  # package 90, A1b: a whole lateen shifted as she lies
        lying = self.lying
        assert (change is not None or lateens is not None) and lying is not None
        if not self.signed and abs(rel) > 0.5 * POINT:
            # the tack she is on, by the wind itself, read once as `tick` reads it (the deck's
            # reading lags a ship that has just come round)
            self.signed = True
            sign = 1.0 if rel > 0 else -1.0
            if sign != self.sign:
                self.sign = sign
                lying.clear()
                lying["sign"] = sign
                if change is not None:
                    change.side = _lee_name(sign)
                if lateens is not None:
                    lateens.side = _lee_name(sign)
        tend_lying_to(self.ship, lying, dt, wind, lying_to_timing())
        awa = full_and_by_apparent(self.ship, wind, self.ship.dyn.u)
        done = change.advance(dt, factor, awa) if change is not None else True
        if lateens is not None:
            done = lateens.advance(dt, factor, awa) and done
        if done:
            self.fall_t0 = self.t
            self._fall_off()

    def begin(self, words: dict[str, Any]) -> None:
        # her lying-to canvas, read from the heave-to's record when the work begins (the lead's
        # nudge 233, A2): read when the order was queued, behind a heave-to still waiting for its
        # reefs, there was no record yet, and the line said nothing of her reefs
        record = self.ship.extra.get("hove_to")
        if isinstance(record, dict) and record.get("canvas"):
            self.canvas_left = tuple(record["canvas"])
        self.ship.extra.pop(LATEEN_IN_IRONS, None)
        self.ship.extra.pop(LATEEN_LEFT_ABACK, None)
        self.sign = 1.0 if self.ship.dyn.tack == "starboard" else -1.0
        if settees(self.ship) or whole_lateens(self.ship):  # package 90, A1b: a lateen too
            # package 75, B3.3b's review: with a settee set, whether it is dipped first is read
            # at the first tick from the wind itself (`_first_tick`), not from the deck's
            # reading, which lags a ship just come round: by the deck's alone one on her lee was
            # lowered and hoisted again on the side it hung on, and one on her weather side was
            # found only after she had been let fall off, the head sheets' line said twice
            self.wind_to_read = True
            lying_to_hands_off(self.ship)  # the watch's tending ends: her hands tend her
            return
        self._fall_off()

    def _first_tick(self, dt: float, wind: Wind, factor: float, rel: float) -> bool:
        """The first tick with a settee set (package 75, B3.3b's review): the tack she is on read
        from the wind, as `tick` reads it (the deck's reading standing within half a point of the
        wind), then a settee on that tack's weather side dipped first, as she lies, or else she
        is let fall off as from any heave-to. True if the dip began, its first tick done."""
        del self.wind_to_read  # read now: the class default again, the pickle as before
        if abs(rel) > 0.5 * POINT:
            self.signed = True
            self.sign = 1.0 if rel > 0 else -1.0
        if self._dip_settee():
            self._dip_tick(dt, wind, factor, rel)
            return True
        self._fall_off()
        return False

    def _fall_off(self) -> None:
        """The helm kept a-lee to let her fall off, the head sheets hauled aft."""
        dyn = self.ship.dyn
        ch = close_hauled_true_angle(self.ship)
        if not self.signed:  # the tack read from the wind itself stands (package 75, B3.3b)
            self.sign = 1.0 if dyn.tack == "starboard" else -1.0
        self.new_course = units.wrap_2pi(estimated_wind_from(self.ship) - self.sign * ch)
        dyn.helm_mode = HelmMode.RUDDER
        dyn.target_rudder = self.sign * units.deg_to_rad(self.timing_value("helm_deg", 20.0))
        dyn.steady = False
        self.phase = "fall_off"
        # the watch's tending ends here: the hands at the sheets are the evolution's
        lying_to_hands_off(self.ship)
        # the head sheets hauled aft (Luce 1866, ch. XXVI): a head sail held to windward
        # to heave to (package 32e) is let draw, and the boom sails trimmed to the wind,
        # on the lee side of the tack she is on; and a settee kept set as the driver is
        # (package 75, `_kept_after_sails`)
        drawn = head_sails(self.ship)
        kept = _kept_after_sails(self.ship, {})
        change = self.settee_change
        if change is not None:  # a settee just dipped keeps its trim as hoisted (package 75)
            kept = [sl for sl in kept if sl.id not in change.ids]
        draw_sheets(self.ship, drawn + kept, _lee_name(self.sign))
        self.note(
            "Hauled aft the head sheets; kept the helm a-lee to let her fall off.", "helm.order"
        )

    def _course_for(self, wind: Wind) -> float:
        """The course she is given when full: the one said, if it can be laid on the tack
        she is on; else close-hauled on it, and `not_laid` says why."""
        ch = close_hauled_true_angle(self.ship)
        by_the_wind = units.wrap_2pi(wind.direction_from - self.sign * ch)
        if self.course is None:
            return by_the_wind
        if steered_anywhere(self.ship):
            self.not_laid = ""
            return self.course
        # the wind's bearing on her bow when she is on the course, on this tack's side
        off = self.sign * units.wrap_pi(wind.direction_from - self.course)
        said = units.format_heading(self.course)
        tack = _tack_name(self.sign)
        if off < 0.0:
            self.not_laid = (
                f"{said} lies on the other tack; she is kept full and by on the {tack} "
                f"tack: tack or wear for it"
            )
            return by_the_wind
        if off < ch + 0.5 * POINT:
            self.not_laid = (
                f"{said} lies too near the wind to be laid; she is kept full and by on "
                f"the {tack} tack"
            )
            return by_the_wind
        self.not_laid = ""
        return self.course

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        dyn = self.ship.dyn
        rel = wind_rel(self.ship, wind)
        if self.wind_to_read and self._first_tick(dt, wind, factor, rel):
            return  # a settee set, on her weather side by the wind: dipped first (package 75)
        if self.phase == "dip_settee":  # package 75, B3.3b: a settee dipped as she lies
            self._dip_tick(dt, wind, factor, rel)
            return
        if not self.signed and abs(rel) > 0.5 * POINT:
            # the tack she is on, by the wind itself (the deck's reading lags a ship that
            # has just come round)
            self.signed = True
            sign = 1.0 if rel > 0 else -1.0
            if sign != self.sign:
                self.sign = sign
                draw_sheets(
                    self.ship,
                    head_sails(self.ship) + _kept_after_sails(self.ship, {}),
                    _lee_name(self.sign),
                )
                if self.phase == "fall_off" and self._dip_settee():
                    # a settee on this tack's weather side, dipped first (package 75): found
                    # so only when she lay within half a point of the wind at the first tick
                    return
        self.new_course = self._course_for(wind)
        if self.phase == "fall_off":
            helm = units.deg_to_rad(self.timing_value("helm_deg", 20.0))
            # with sternway the rudder works the other way: the helm a-lee throws
            # her head off; with headway it is the helm up that does it
            dyn.target_rudder = self.sign * helm if dyn.u < 0.0 else -self.sign * helm
            wanted = units.deg_to_rad(self.timing_value("fill_off_deg", 55.0))
            fallen_off = self.sign * rel >= wanted
            falling_s = self.t - self.fall_t0  # since she was let fall off (package 75)
            if fallen_off or falling_s >= self.timing_value("fall_off_timeout_s", 180.0):
                self.phase = "brace_full"
                aback = _yards_aback_for(self.ship, self.sign)
                what = sail_name_on(self.ship, aback) if aback else "yards"
                head, after = head_and_after_yards(self.ship)
                # with no braces worked (a lugger, a boat; the cutter or the smack with no square
                # sail set, A2's second pass) nothing is braced full: the helm is righted for her
                # course, which is what this moment is for her (package 90, A2: "Braced the yards
                # full." before it, whatever the rig; the words JUDGEMENT)
                worked = braces_worked(self.ship)
                full = f"braced the {what} full" if worked else "right the helm"
                if falling_s > 1.0:
                    self.note(f"Fallen off; {full}.")
                else:
                    self.note(f"{full[0].upper()}{full[1:]}.")
                sharp = sharp_up_targets(self.ship, head, after)
                # every yard that is aback, or braced up for the other tack with nothing
                # set, is braced round for this tack, sharp up by the wind (the after
                # yards the sharper, spec 3b §2.2): full for where her head is now,
                # whatever course she is to have
                swung: list[Spar] = []
                targets: list[float] = []
                for y in self.yards:
                    if y.brace_angle * self.sign >= 0.0 and y not in aback:
                        continue  # full on this tack already: left as it is
                    swung.append(y)
                    targets.append(self.sign * sharp.get(y.id, y.brace_limit))
                self.swing = YardSwing(swung, targets, self.timing_value("brace_s", 45.0))
                dyn.helm_mode = HelmMode.HEADING
                dyn.target_heading = self.new_course
                dyn.target_rudder = 0.0
                dyn.steady = False
            return
        if self.course is None or self.not_laid:
            dyn.target_heading = self.new_course  # by the wind: the wind's own point
        if self.phase == "pay_off":
            self._pay_off(dt, wind, factor, rel)
            return
        assert self.swing is not None
        if self.swing.advance(dt, factor):
            ch = close_hauled_true_angle(self.ship)
            on_course = self.sign * units.wrap_pi(wind.direction_from - self.new_course)
            if self.course is not None and not self.not_laid and on_course > ch + 0.5 * POINT:
                # full: now she pays off to the course ordered, trimmed as she goes
                dyn.target_heading = self.new_course
                self.phase = "pay_off"
                self.phase_t = 0.0
                self.retrim_in = 0.0
                self.swing = None
                return
            end_lying_to(self.ship)
            self._watch_her_way()
            self.finish()

    def _watch_her_way(self) -> None:
        """Filled away, her way watched until she has it, or for `FILLED_WATCH_S`
        (`watch_filled_away`): the line at the end says "Filled away" only of a ship with
        headway, and one with none yet is said to be braced full and told of when she gathers
        it; one filled with way on her that then loses it and goes astern is told of then. A
        mark in `ship.extra` while it is watched, gone when it is said or the watch is out."""
        ship = self.ship
        astray = lateen_astray(ship, self.sign) if all_lateen(ship) else None
        if astray is not None:
            # an all-lateen hull come up in the wind or round through it as she is braced full:
            # her line says how she lies and names the order that fills her (the lead's nudge
            # 159, item 1); her watch is kept as before, and works her as before
            self.astray = lateen_astray_words(ship, astray)
        ahead = ship.dyn.u >= units.knots_to_ms(WAY_ON_KN)
        ship.extra[FILLED_WATCH] = {
            "t": 0.0,
            "ahead": ahead,
            "tack": _tack_name(self.sign),
        }
        if whole_lateens(ship):
            # how far off she was let fall before she was braced full, from which her watch reads
            # whether she comes up again (`_cast_if_she_luffs`; the lead's nudge 107): set only on
            # a hull with a whole lateen set, so that every other pickle is as it was
            fill_off = units.deg_to_rad(self.timing_value("fill_off_deg", 55.0))
            ship.extra[FILLED_WATCH]["furthest_off"] = fill_off

    def _pay_off(self, dt: float, wind: Wind, factor: float, rel: float) -> None:
        """Full and gathering way, she pays off to the course ordered: her yards and
        sheets trimmed to the wind on her bow as it draws aft, and to the course's own
        wind at the last. A settee kept set is trimmed with the boom sails (package 75, the
        lead's ruling (3)(ii) of 2026-11-10, `_kept_after_sails`): left out, it kept the trim
        the fill away gave it for full and by, dipped or not, with the wind drawn aft. Every
        sheet here is drawn for `aim`, the true wind's angle on her bow, as if it were the
        apparent wind's: found eased past the deck's trim on a beam course, for the lead (the
        tuning notes, "The settee and the runner")."""
        ship = self.ship
        dyn = ship.dyn
        dyn.target_heading = self.new_course
        self.phase_t += dt
        self.retrim_in -= dt
        if self.swing is not None and self.swing.advance(dt, factor):
            self.swing = None
        if self.last_trim:
            if self.swing is None:
                end_lying_to(ship)
                self._watch_her_way()
                self.finish()
            return
        ch = close_hauled_true_angle(ship)
        on_course = self.sign * units.wrap_pi(wind.direction_from - self.new_course)
        now = self.sign * rel
        there = now >= on_course - 0.5 * POINT
        late = self.phase_t >= self.timing_value("pay_off_timeout_s", 240.0)
        if there or late:
            aim = on_course if there else max(ch, min(now, on_course))
            self.last_trim = True  # done when this swing is
        elif self.retrim_in > 0.0:
            return
        else:
            aim = max(ch, min(now, on_course))
            self.retrim_in = self.timing_value("retrim_s", 20.0)
        every = self.timing_value("retrim_s", 20.0)
        targets = [trim_angle(self.sign * aim, y.brace_limit, ch) for y in self.yards]
        self.swing = YardSwing(list(self.yards), targets, every)
        drawn = head_sails(ship) + _kept_after_sails(ship, {})
        draw_sheets(ship, drawn, _lee_name(self.sign), aim)

    def remaining_s(self) -> float:
        brace_s = self.timing_value("brace_s", 45.0)
        fall_s = self.timing_value("fall_off_timeout_s", 180.0)
        if self.phase == "dip_settee" and self.settee_change is not None:
            return self.settee_change.left_s + fall_s + brace_s  # package 75, B3.3b
        if self.phase == "dip_settee" and self.lateen_change is not None:
            return self.lateen_change.left_s() + fall_s + brace_s  # package 90, A1b
        if self.wind_to_read:
            # a settee set, the first tick to come (package 75, B3.3b's review): its dip
            # counted if the deck has it on her weather side, as the wind will mostly agree
            lee = _lee_name(self.sign)
            dip = any(sl.lug_side != lee for sl in settees(self.ship))
            dip_s = self.timing_value("settee_dip_s", SETTEE_DIP_S) if dip else 0.0
            rate = lateen_change_s_per_m()
            yards = [lateen_yard_m(self.ship, sl) for sl in whole_lateens(self.ship)]
            if any(sl.lug_side != lee for sl in whole_lateens(self.ship)):
                dip_s = max(dip_s, max(yards, default=0.0) * rate)  # package 90, A1b
            return dip_s + fall_s + brace_s
        if self.phase == "fall_off":
            return max(0.0, fall_s - (self.t - self.fall_t0)) + brace_s
        if self.phase == "pay_off":
            return max(0.0, self.timing_value("pay_off_timeout_s", 240.0) - self.phase_t)
        return self.swing.remaining_s() if self.swing else brace_s

    def left_words(self) -> str | None:
        """'the helm and the yards left as they stand; the mainsail lowered on deck, not yet
        dipped': belayed while a settee is being dipped (package 75, B3.3b's review), the
        settee in its gear on deck, which the runner's words, naming the phase, did not say;
        None otherwise, for the runner's words (which name the changes in hand too). A whole
        lateen being shifted as she lies is finished at the belay and said so, one waiting its
        turn left on its mast (`Script.changes_left_words`; package 90, the lead's nudge 46,
        item 2: before, "... in its gear, not yet shifted round the mast", and left so)."""
        if self.phase != "dip_settee":
            return None
        also = self.changes_left_words()
        return f"the helm and the yards left as they stand; {also}" if also else None

    def words(self) -> dict[str, Any]:
        course = units.format_heading(self.new_course)
        if self.not_laid:
            course_words = f"steering {course}, full and by ({self.not_laid})"
        elif self.course is not None:
            course_words = f"steering {course}, the course ordered"
        else:
            course_words = f"steering {course}"
        # package 90, A2: braced full, and the braces manned, by her rig (`braces_manned`);
        # with no braces worked she is not said to be braced ("braced full and" before it)
        worked = braces_worked(self.ship)
        watch = self.ship.extra.get(FILLED_WATCH)
        if self.astray:
            # not on her tack: braced full for it, and how she lies said (nudge 159, item 1)
            filled = "Braced full" if worked else "Her sheets drawn"
            course_words, yet, braced = self.astray, "", ""
        elif isinstance(watch, dict) and not watch.get("ahead"):
            # no headway on her yet: braced full, or her helm righted, and not "Filled away",
            # which is said when she gathers way (`watch_filled_away`); before, it was said
            # with sternway on her, the lugger and the bilander lying to as they had lain
            filled = "Braced full" if worked else "Her sheets drawn"
            # the way she has, said as it is at the line: no headway yet, or a little, a tick
            # before she has the half knot that is way on her (said "no headway" at 0.54 before)
            yet = (
                "; she has no headway on her yet"
                if self.ship.dyn.u <= 0.0
                else "; she has but little way on her yet"
            )
            braced = ""
        else:
            filled, yet = "Filled away", ""
            braced = "braced full and " if worked else ""
        return {
            "new_course": course,
            "filled_tack": _tack_name(self.sign),
            "course_words": course_words + yet + self._canvas_left_words(),
            "braces": braces_manned(self.ship),
            "braced_full": braced,
            "filled": filled,
        }

    def _canvas_left_words(self) -> str:
        """Her lying-to canvas left on her as she fills (the lead's nudge 188, item 5): the fill
        away puts back none of what the heave-to took in, as it sets no course it hauled up, and
        the line says what she is under, so that the reefs are known to be in: "; her lying-to
        canvas still on her, main topsail close reefed, foresail reefed and main staysail set".
        Nothing where she was hove to without it, or it is gone since."""
        from freesail.orders.errors import join_names  # local import: the words' home

        left = lying_to_canvas_words(self.ship, list(self.canvas_left))
        if not left:
            return ""
        return f"; her lying-to canvas still on her, {join_names(left, 'and', limit=len(left))}"

    def data(self) -> dict[str, Any]:
        d = super().data()
        d.update(
            {
                "tack": _tack_name(self.sign),
                "course_deg": round(units.rad_to_deg(self.new_course), 1),
                "course_ordered": self.course is not None and not self.not_laid,
                "not_laid": self.not_laid,
            }
        )
        return d


# ---------------------------------------------------------------------------
# Milestone 3, package 19: the catalogue to forty
# ---------------------------------------------------------------------------
#
# The scripts below do crew work that one step list cannot express, because it
# changes several parts at once (every topgallant mast and the yards on it),
# keeps a count (the spare sails in the sail room) or steers the ship. Each
# follows the contract above: its timings come from the file's `timing:`
# block (`<phase>_s`), it keeps `status` and `reason`, it says which parts it
# `holds()`, and it reports its `data()`. It gives orders (helm targets, brace
# angles, sail states) and reads the compass; it never touches the physics.
#
# Work aloft: a phase named in the file's `params.aloft` list is work on the
# yards or in the tops, and `script.aloft` is true while it runs, so that the
# crew factor (spec M3 §3.3) can use the hands' skill aloft for it.

MAST_CLASSES = frozenset({"mast", "topmast", "topgallant_mast", "royal_mast"})
DRAWING = frozenset({SailState.SET, SailState.SHEETED, SailState.GOOSE_WINGED})
HANGING = frozenset({SailState.LOOSED, SailState.IN_THE_GEAR})
DEFAULT_SPARE_SAILS = parts.DEFAULT_SPARE_SAILS  # made-up sails when the file gives no stores


def _names(ship: Ship, parts: list) -> str:
    """'the fore royal', 'the fore royal and the main royal', for the log."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    names = [f"the {part_name(ship, p.id)}" for p in parts]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _in_ship_order(ship: Ship, parts: list) -> list:
    order = {pid: i for i, pid in enumerate(ship.parts)}
    seen: dict[str, Any] = {}
    for p in parts:
        seen.setdefault(p.id, p)
    return sorted(seen.values(), key=lambda p: order.get(p.id, 0))


def _nearest_mast(ship: Ship, part: Any) -> Spar | None:
    """The mast, topmast, topgallant mast or royal mast a part is carried on."""
    for sp in ship.spar_chain(part):
        if sp.cls in MAST_CLASSES:
            return sp
    return None


def _chain_standing(ship: Ship, part: Any) -> bool:
    """True when nothing the part stands on is wrecked or sent down."""
    return not any(sp.wrecked or sp.sent_down for sp in ship.spar_chain(part))


def _spar_words(ship: Ship, spars: list[Spar], mast_cls: str) -> str:
    """The spars for the log, without the poles and booms that go with them:
    'the fore topgallant yard and the fore royal yard, with their studding sail
    booms', 'the fore topgallant mast and the main topgallant mast'."""
    heads = [s for s in spars if s.cls == mast_cls]
    if heads:
        return _names(ship, heads)
    yards = [s for s in spars if s.is_yard]
    booms = [s for s in spars if s.cls == "studdingsail_boom"]
    text = _names(ship, yards or spars)
    if yards and booms:
        text += ", with their studding sail booms"
    return text


def mast_inventory(ship: Ship) -> str:
    """What masts she has, for a refusal: 'the fore mast and fore topmast, and the
    main mast and main topmast'."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    groups: list[str] = []
    for lower in ship.spars.values():
        if lower.cls != "mast":
            continue
        chain = [lower] + [
            d for d in ship.dependents(lower) if isinstance(d, Spar) and d.cls in MAST_CLASSES
        ]
        names = [part_name(ship, m.id) for m in _in_ship_order(ship, chain)]
        group = "the " + (
            names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
        )
        if ship.is_pole_mast(lower):
            # package 90, A6: no topmast to strike, send down or fid on a pole
            group += " (a pole, the mast and topmast in one stick)"
        groups.append(group)
    if not groups:
        return "she has no masts"
    return "her masts are " + (
        groups[0] if len(groups) == 1 else ", ".join(groups[:-1]) + ", and " + groups[-1]
    )


def spare_sails(ship: Ship) -> int:
    """The sails in the sail room, counted (spec M3 §6; spec 3b §6.3 keeps the count).

    The room itself is `parts.sail_room(ship)`: the ship file's list of sails
    (`crew.stores.sails`), or for a file that gives only `spare_sails` that many
    made-up sails that fit any yard, else DEFAULT_SPARE_SAILS of them. The count
    is also kept in ``ship.extra["spare_sails"]`` for anything that reads it."""
    return len(parts.sail_room(ship))


def _subject_sail(ship: Ship, params: dict[str, Any], words: dict[str, Any] | None):
    """The sail a sail script works on: `params["sail"]` (the verbs pass it), or
    the subject the runner names in its words."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    sid = params.get("sail")
    if isinstance(sid, str) and sid in ship.sails:
        return ship.sails[sid]
    name = (words or {}).get("subject")
    for sail in ship.sails.values():
        if part_name(ship, sail.id) == name:
            params["sail"] = sail.id
            return sail
    return None


class PhasedScript(Script):
    """Work done in named phases, one after another. Each phase takes
    ``timing[<phase>_s]`` seconds (else the class default) stretched by the
    factor the runner passes. A subclass lists its phases in ``begin`` with
    ``start_phases`` and says in ``end_phase`` what each one changes; a phase
    that has nothing to do is simply left out of the list."""

    DEFAULTS: dict[str, float] = {}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.plan: list[str] = []
        self.index = -1
        self.progress = 0.0
        self.aloft_phases = frozenset(str(p) for p in (params.get("aloft") or ()))

    @property
    def aloft(self) -> bool:
        """True while the phase under way is work aloft (the file's `params.aloft`)."""
        return self.phase in self.aloft_phases

    def phase_s(self, name: str) -> float:
        return self.timing_value(f"{name}_s", self.DEFAULTS.get(name, 60.0))

    def start_phases(self, phases: list[str]) -> None:
        self.plan = list(phases)
        self.index = -1
        self._next_phase()

    def _next_phase(self) -> None:
        self.index += 1
        self.progress = 0.0
        if self.index >= len(self.plan):
            self.phase = "done"
            self.finish()
            return
        self.phase = self.plan[self.index]
        self.start_phase(self.phase)

    def start_phase(self, name: str) -> None:
        """Called as a phase begins; nothing by default."""

    def end_phase(self, name: str) -> None:
        """Called as a phase ends: apply what it did."""

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        if self.status != "running" or not (0 <= self.index < len(self.plan)):
            return
        duration = self.phase_s(self.phase)
        if duration <= 0:
            self.progress = 1.0
        else:
            self.progress = min(1.0, self.progress + dt / (duration * factor))
        if self.progress >= 1.0 - 1e-9:
            self.end_phase(self.phase)
            if self.status == "running":
                self._next_phase()

    def remaining_s(self) -> float:
        if not (0 <= self.index < len(self.plan)):
            return 0.0
        this = (1.0 - self.progress) * self.phase_s(self.phase)
        return this + sum(self.phase_s(p) for p in self.plan[self.index + 1 :])

    def data(self) -> dict[str, Any]:
        d = super().data()
        d["aloft"] = self.aloft
        return d


# ---------------------------------------------------------------------------
# Sending spars down and up: topgallant masts, their yards, topmasts
# ---------------------------------------------------------------------------


class _Rig:
    """The upper spars of one class across the ship: for each mast of the class
    (the *head*), the masts that go with it (a royal pole on a topgallant mast),
    the yards and booms they carry, and the sails bent or hanked to them."""

    def __init__(self, ship: Ship, mast_cls: str, poles: tuple[str, ...]):
        self.heads: list[Spar] = [
            s for s in ship.spars.values() if s.cls == mast_cls and not s.wrecked
        ]
        self.group: dict[str, list[Spar]] = {}
        self.yards: dict[str, list[Spar]] = {}
        self.sails: dict[str, list] = {}
        self.above: dict[str, list[Spar]] = {}
        for head in self.heads:
            deps = ship.dependents(head)
            group = [head] + [
                d for d in deps if isinstance(d, Spar) and d.cls in poles and not d.wrecked
            ]
            ids = {m.id for m in group}
            carried = [d for d in deps if isinstance(d, Sail) and not d.wrecked]
            yards = [
                d
                for d in deps
                if isinstance(d, Spar)
                and d.cls not in MAST_CLASSES
                and not d.wrecked
                and (_nearest_mast(ship, d) or head).id in ids
            ]
            sails = [
                s for s in carried if (m := _nearest_mast(ship, s)) is not None and m.id in ids
            ]
            self.group[head.id] = _in_ship_order(ship, group)
            self.yards[head.id] = _in_ship_order(ship, yards)
            self.sails[head.id] = _in_ship_order(ship, sails)
            self.above[head.id] = _in_ship_order(
                ship,
                [
                    d
                    for d in deps
                    if isinstance(d, Spar)
                    and d.cls in MAST_CLASSES
                    and d.id not in ids
                    and not d.wrecked
                ],
            )

    def held(self, sails: bool = True) -> set[str]:
        """What a send-down or sway-up holds against other evolutions: the masts,
        and the sails on them unless ``sails`` is false. Held, a sail being set
        is finished first and one ordered meanwhile waits. Sending down the
        topgallant masts holds the masts alone and belays the sail work in hand on
        those masts' sails instead of waiting for it (`Script.clears`): the masts
        come down, and a royal cannot be set on a mast being struck; what was
        belayed is refused when it takes up again on a spar sent down. The rest of
        the sail work in hand runs on: all hands is a pool action (the owner's
        ruling of 2026-09-29 at gate 4c, spec M3 §3.4). Not the yards: a brace on
        one is harmless, and one ordered after it is down is refused."""
        out: set[str] = set()
        for head in self.heads:
            out |= {p.id for p in self.group[head.id]}
            if sails:
                out |= {p.id for p in self.sails[head.id]}
        return out


class SendDownScript(PhasedScript):
    """Send down upper spars: the topgallant and royal yards, the topgallant
    masts with them, or the topmasts (Luce 1884, ch. XX 'To send down topgallant
    and royal yards and topgallant masts'; ch. XXIX 'Preparations for a Gale':
    "send down top-gallant masts ... as it eases her considerably").

    The file's params say which: ``mast`` (the class of mast, e.g.
    ``topgallant_mast``), ``poles`` (classes that go down with it, e.g. the
    royal mast), ``with_masts`` (false to send down only the yards on them),
    ``clear_away`` (true to clew up anything still set first; false to refuse
    instead) and the words for the log (``what``, ``doing``, ``first``).

    Phases: ``clear_away`` (clew up what is drawing on those spars),
    ``yards`` (the yards and booms sent down, their sails furled on them),
    ``mast`` (unfid and lower the masts). Everything sent down is marked
    ``sent_down``; the strain model then puts no load on it, the physics no
    windage, and nothing on it can be set until it is swayed up again."""

    DEFAULTS = {"clear_away": 60.0, "yards": 300.0, "mast": 420.0}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.mast_cls = str(params.get("mast") or "topgallant_mast")
        self.poles = tuple(str(p) for p in (params.get("poles") or ()))
        self.with_masts = bool(params.get("with_masts", True))
        self.clear_away = bool(params.get("clear_away", True))
        self.rig = _Rig(ship, self.mast_cls, self.poles)
        self.masts: list[Spar] = []
        self.yards: list[Spar] = []
        self.sails: list = []
        self.clew: list = []
        self.sent: list[Spar] = []

    def holds(self) -> set[str]:
        return {self.ship.name} | self.rig.held(bool(self.params.get("hold_sails", True)))

    def clears(self) -> set[str]:
        if bool(self.params.get("hold_sails", True)):
            return set()
        return self.rig.held(sails=True) - self.rig.held(sails=False)

    def _what(self) -> str:
        return str(self.params.get("what") or self.mast_cls.replace("_", " ") + "s")

    def _survey(self) -> None:
        """What is still aloft to be sent down, now."""
        self.rig = _Rig(self.ship, self.mast_cls, self.poles)
        heads = [h for h in self.rig.heads if not h.sent_down]
        self.masts, self.yards, self.sails = [], [], []
        for h in heads:
            if self.with_masts:
                self.masts += [m for m in self.rig.group[h.id] if not m.sent_down]
                self.sails += self.rig.sails[h.id]
                self.yards += [y for y in self.rig.yards[h.id] if not y.sent_down]
            else:
                self.yards += [y for y in self.rig.yards[h.id] if not y.sent_down]
                yard_ids = {y.id for y in self.yards}
                self.sails += [
                    s
                    for s in self.rig.sails[h.id]
                    if (chain := self.ship.spar_chain(s)) and chain[0].id in yard_ids
                ]
        self.clew = [s for s in self.sails if s.state in DRAWING]

    def check(self, words: dict[str, Any]) -> str | None:
        ship = self.ship
        what = self._what()
        verb = str(self.params.get("verb_words") or "send down")
        if not self.rig.heads:
            return f"She has no {what} to {verb}; {mast_inventory(ship)}."
        self._survey()
        if self.with_masts and not self.masts:
            return f"The {what} are sent down already."
        if not self.with_masts:
            if all(h.sent_down for h in self.rig.heads):
                masts = self.mast_cls.replace("_", " ") + "s"
                return f"The {masts} are on deck; there are no yards aloft on them to {verb}."
            if not self.yards:
                return f"The {what} are on deck already."
        standing = [
            m
            for h in self.rig.heads
            if not h.sent_down
            for m in self.rig.above[h.id]
            if not m.sent_down and m.parent == h.id  # the mast stepped on it, not its pole
        ]
        if standing:
            first = str(self.params.get("first") or "send down the masts above")
            return (
                f"{first[:1].upper()}{first[1:]} first: {_names(ship, standing)} "
                f"{'is' if len(standing) == 1 else 'are'} still aloft."
            )
        if not self.clear_away and self.clew:
            # the work's name from the runner's one road (`Runner._format_context`'s 'doing'),
            # where the file kept a copy of its own in its params, "striking the topmasts", beside
            # the runner's (the lead's last list of 2026-11-14, 9); the file's `work:` now (the
            # review of 0dcdb8cf, F7)
            doing = str(words.get("doing") or "the work")
            return (
                f"{_names(ship, self.clew)[:1].upper()}{_names(ship, self.clew)[1:]} "
                f"{'is' if len(self.clew) == 1 else 'are'} set; take "
                f"{'it' if len(self.clew) == 1 else 'them'} in before {doing}."
            )
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self._survey()
        phases = []
        if self.clew:
            phases.append("clear_away")
            self.note(f"Clew up {_names(self.ship, self.clew)}; stand by to send down.")
        if self.yards:
            phases.append("yards")
        if self.masts:
            phases.append("mast")
        self.start_phases(phases)

    def end_phase(self, name: str) -> None:
        ship = self.ship
        if name == "clear_away":
            for s in self.clew:
                if s.state in DRAWING:
                    s.state = SailState.IN_THE_GEAR
            self.note(f"Clewed up {_names(ship, self.clew)}; hands aloft to send down.")
        elif name == "yards":
            for y in self.yards:
                y.sent_down = True
                y.brace_angle = 0.0
            yard_ids = {y.id for y in self.yards}
            for s in self.sails:
                chain = ship.spar_chain(s)
                if chain and chain[0].id in yard_ids:
                    self._stow(s)
            self.sent += self.yards
            self.note(f"Sent down on deck {_spar_words(ship, self.yards, self.mast_cls)}.")
        elif name == "mast":
            for s in self.sails:
                self._stow(s)
            for m in self.masts:
                m.sent_down = True
            self.sent += self.masts
            self.note(f"Unfidded and lowered away {_spar_words(ship, self.masts, self.mast_cls)}.")

    @staticmethod
    def _stow(sail) -> None:
        if sail.state not in (SailState.UNBENT, SailState.BLOWN_OUT):
            sail.state = SailState.FURLED

    def words(self) -> dict[str, Any]:
        return {"sent": _spar_words(self.ship, self.sent, self.mast_cls)}

    def data(self) -> dict[str, Any]:
        d = super().data()
        d["sent_down"] = [p.id for p in self.sent]
        return d


class SwayUpScript(PhasedScript):
    """Sway up and fid what SendDownScript sent down: the topgallant masts and
    their yards, the yards alone, or the topmasts (Luce 1884, ch. XX 'To send up
    topgallant masts and topgallant and royal yards': "Sway aloft and fid ...
    Sway across! Bend the gear!"). Params as for SendDownScript; ``below``
    names the order that must come first when the mast below is struck.

    Phases: ``mast`` (sway aloft and fid) and ``yards`` (cross the yards,
    square). The sails come up furled on their yards, to be set by order."""

    DEFAULTS = {"mast": 480.0, "yards": 360.0}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.mast_cls = str(params.get("mast") or "topgallant_mast")
        self.poles = tuple(str(p) for p in (params.get("poles") or ()))
        self.with_masts = bool(params.get("with_masts", True))
        self.rig = _Rig(ship, self.mast_cls, self.poles)
        self.masts: list[Spar] = []
        self.yards: list[Spar] = []
        self.crossed: list[Spar] = []

    def holds(self) -> set[str]:
        return {self.ship.name} | self.rig.held(bool(self.params.get("hold_sails", True)))

    def clears(self) -> set[str]:
        if bool(self.params.get("hold_sails", True)):
            return set()
        return self.rig.held(sails=True) - self.rig.held(sails=False)

    def _what(self) -> str:
        return str(self.params.get("what") or self.mast_cls.replace("_", " ") + "s")

    def _survey(self) -> None:
        self.rig = _Rig(self.ship, self.mast_cls, self.poles)
        self.masts, self.yards = [], []
        for h in self.rig.heads:
            if self.with_masts:
                if not h.sent_down:
                    continue
                self.masts += [m for m in self.rig.group[h.id] if m.sent_down]
                self.yards += [y for y in self.rig.yards[h.id] if y.sent_down]
            elif not h.sent_down:
                self.yards += [y for y in self.rig.yards[h.id] if y.sent_down]

    def check(self, words: dict[str, Any]) -> str | None:
        ship = self.ship
        what = self._what()
        verb = str(self.params.get("verb_words") or "sway up")
        if not self.rig.heads:
            return f"She has no {what} to {verb}; {mast_inventory(ship)}."
        self._survey()
        if not self.with_masts and all(h.sent_down for h in self.rig.heads):
            masts = self.mast_cls.replace("_", " ") + "s"
            return f"The {masts} are on deck; sway them up before crossing the yards."
        if not self.masts and not self.yards:
            return f"The {what} are aloft already."
        struck = []
        for m in self.masts:
            below = ship.parent_of(m)
            if below is not None and below.id not in {x.id for x in self.masts}:
                if below.sent_down or below.wrecked:
                    struck.append(below)
        if struck:
            first = str(self.params.get("below") or "sway up the masts below")
            return (
                f"{first[:1].upper()}{first[1:]} first: {_names(ship, struck)} "
                f"{'is' if len(struck) == 1 else 'are'} struck."
            )
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self._survey()
        phases = []
        if self.masts:
            phases.append("mast")
            what = _spar_words(self.ship, self.masts, self.mast_cls)
            self.note(f"Man the mast-ropes; sway aloft {what}.")
        if self.yards:
            phases.append("yards")
        self.start_phases(phases)

    def end_phase(self, name: str) -> None:
        ship = self.ship
        if name == "mast":
            for m in self.masts:
                m.sent_down = False
            self.crossed += self.masts
            what = _spar_words(ship, self.masts, self.mast_cls)
            self.note(f"Swayed aloft and fidded {what}; set up the rigging.")
        elif name == "yards":
            for y in self.yards:
                y.sent_down = False
                y.brace_angle = 0.0
            self.crossed += self.yards
            self.note(f"Crossed {_spar_words(ship, self.yards, self.mast_cls)}; bent the gear.")

    def words(self) -> dict[str, Any]:
        return {"swayed": _spar_words(self.ship, self.crossed, self.mast_cls)}

    def data(self) -> dict[str, Any]:
        d = super().data()
        d["swayed_up"] = [p.id for p in self.crossed]
        return d


# ---------------------------------------------------------------------------
# Bending, unbending and shifting a sail
# ---------------------------------------------------------------------------
#
# Milestone 3b (package 22, spec 3b §6.3): the sail room holds sails, not a count. A sail
# unbent goes down to it with its canvas number and condition; bending draws the best
# spare of the kind (`parts.SailRoom.choose`), or the one the order names:
#   params["canvas_no"]  a number: "bend the No. 1 fore topsail"
#   params["heavy"]      true: "shift the fore topsail for the heavy one"
#   params["for"]        another sail's id (or name) bent in the subject's place:
#                        "shift the spanker for the storm mizzen"
# A sail bent in place of another (`Sail.in_place_of`: the storm mizzen for the spanker, a
# schooner's storm trysail for her mainsail, her storm jib for the jib) is bent only when
# the other is unbent: the one refusal spec 3b §6.4 names. Two sails bent in one place (the
# 64's driver and her storm mizzen, each in the mizen course's: package 75) are each in the
# other's, so only one of the three is ever bent.


def _sail_named(ship: Ship, value: Any) -> Sail | None:
    """A sail by id, alias or a sailor's name for it."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    if not isinstance(value, str) or not value:
        return None
    if value in ship.sails:
        return ship.sails[value]
    target = ship.aliases.get(value)
    if target in ship.sails:
        return ship.sails[target]
    for sail in ship.sails.values():
        if part_name(ship, sail.id) == value:
            return sail
    # a sailor's name as the grammar hands it on, its hyphens read as spaces ("the taille vent" for
    # the lugger's "taille-vent"): before, `shift the mainsail for the taille-vent` was refused,
    # "There is no sail called the taille vent ..." (the reader of the words' follow-up, its
    # finding 3, where a refusal came to name that order)
    plain = value.replace("-", " ").lower()
    for sail in ship.sails.values():
        if part_name(ship, sail.id).replace("-", " ").lower() == plain:
            return sail
    # and the grammar's own name for it, where the file's differs ("the fore storm staysail" for
    # the polacres' fore storm staysail): `set the storm staysails` shifts it in by that name, and
    # from 40 knots each polacre was refused it at every `reduce sail`, "There is no sail called
    # the fore storm staysail ..." (the lead's nudge 303, must 1)
    from freesail.orders.resolve import display_name  # local import to avoid a cycle

    for sail in ship.sails.values():
        if display_name(ship, sail.id).replace("-", " ").lower() == plain:
            return sail
    return None


# The driver's boom rigged out with the sail or in with it, each way (package 75; Ext §17.11):
# judgement. 45 s for a studding-sail boom, by `SPAR_WORK["boom"]` 2.0 is 90 s, and more for a
# spar of 65 ft on tackles. In the DEFAULTS of the three scripts below; the crew is the evolution's.
DRIVER_BOOM_S = 120.0


def _in_each_others_place(a: Sail, b: Sail) -> bool:
    """Whether two sails hold one place, only one of them bent at a time: one is bent in the
    other's place, or the two in a third's (package 75; docs/design/Design-ShipsEngineExtensions.md
    §17.4: "shift the driver for the storm mizzen"). No sail is in its own place, so "shift the
    storm mizzen for the storm mizzen" is refused as it was."""
    return (
        a.in_place_of == b.id
        or b.in_place_of == a.id
        or (a is not b and a.in_place_of is not None and a.in_place_of == b.in_place_of)
    )


def driver_boom(ship: Ship, sail: Sail) -> Spar | None:
    """The boom of a sail cut at the mast, rigged out with the sail and in with it, or None
    (package 75; docs/design/Design-ShipsEngineExtensions.md §17.11, the owner's: the driver's
    boom out only while the driver is bent). Its class stays `boom`, so `RIGGED_IN_CLASSES`,
    `studding_work` and `StuddingSailsIn` never touch it: it does not come in for a tack or a
    wear, and it stays out while the driver is brailed. A boom whose file does not say
    `rigged_out` stands out all the voyage, and gives None: every sail is worked as it was
    before the key, which is what keeps the key inert until a ship's file carries it."""
    if not sail.cut_at_mast:
        return None
    boom = ship.spar_of_role(sail, "boom")
    if boom is None:
        return None
    filed = next((s for s in ship.spec.spars if s.id == boom.id), None)
    return boom if filed is not None and filed.rigged_out is not None else None


class _SailWork(PhasedScript):
    """A script on one sail, the evolution's subject. The verbs pass the sail's
    id as `params["sail"]`; without it the sail is found from the runner's
    words. Holds nothing beyond the sail, which the runner holds for it.

    `target` is the sail that is bent (the subject, or the one a shift names
    with `params["for"]`) and `spare` the sail chosen for it from the sail
    room, chosen at the check so that a refusal comes at once."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.sail = _subject_sail(ship, params, None)
        self.target: Sail | None = None
        self.spare: parts.SpareSail | None = None

    def holds(self) -> set[str]:
        return set()

    # Unbending takes a sail out of a wreck (package 30b); bending and shifting want its
    # spars standing
    WORKS_IN_A_WRECK = False

    def _find(self, words: dict[str, Any]) -> str | None:
        if self.sail is None:
            self.sail = _subject_sail(self.ship, self.params, words)
        if self.sail is None:
            return "Name the sail to work on."
        ship, sail = self.ship, self.sail
        root = wreck_root(ship, sail)
        if root is not None and (sail.wrecked or not self.WORKS_IN_A_WRECK):
            # the part graph keeps a wreck's consequences until a spare replaces the spar
            # (package 30b): the refusal names the spar and the order that clears it
            return self._wreck_refusal(root)
        if not _chain_standing(ship, sail):
            return f"The {self._name()}'s yard or mast is wrecked or sent down."
        return None

    def _wreck_refusal(self, root: Spar, sail: Sail | None = None) -> str | None:
        """Why this sail cannot be worked while a spar it needs is carried away, or None when
        it can (a wrecked sail unbent where it hangs: package 30b). `sail`: the sail a shift
        would bend in this one's place, which lies in the sail room and hangs in no wreck."""
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        ship, in_the_room = self.ship, sail is not None
        sail = sail if in_the_room else self.sail
        spar = part_name(ship, root.id)
        name = self._name(sail)
        if not root.sent_down:  # the wreck still hangs
            if root.cls in OVER_THE_SIDE_CLASSES:
                return f"The {name} went over the side with the {spar}; cut away the wreck."
            if self.WORKS_IN_A_WRECK:
                return None  # cut out of the wreck where it hangs and sent down
            if sail.wrecked and not in_the_room:
                return (
                    f"The {name} hangs in the wreck of the {spar}; cut away the wreck, "
                    f"then shift the {spar} for a spare."
                )
            return (
                f"The wreck of the {spar} still hangs aloft; cut it away and shift the {spar} "
                f"for a spare before the {name} can be bent."
            )
        gone = gone_spar(ship, sail)
        what = part_name(ship, gone.id) if gone is not None else spar
        return f"The {what} is carried away; shift it for a spare first."

    def _name(self, sail: Sail | None = None) -> str:
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        sail = sail if sail is not None else self.sail
        return part_name(self.ship, sail.id) if sail is not None else "sail"

    def room(self) -> parts.SailRoom:
        return parts.sail_room(self.ship)

    def _rival(self, sail: Sail, but: Sail | None = None) -> Sail | None:
        """A bent sail that holds this one's place (spec 3b §6.4), other than `but`."""
        for other in self.ship.sails.values():
            if other is sail or other is but or other.state is SailState.UNBENT:
                continue
            if _in_each_others_place(sail, other):
                return other
        return None

    def _choose(self, target: Sail) -> str | None:
        """Choose the sail to bend to `target` from the room, or say why there is none."""
        room = self.room()
        name = self._name(target)
        raw_no = self.params.get("canvas_no")
        canvas_no = int(raw_no) if isinstance(raw_no, int | float) and raw_no else None
        heavy = bool(self.params.get("heavy"))
        self.spare = room.choose(target.id, canvas_no=canvas_no, heavy=heavy)
        if self.spare is not None:
            return None
        fits = room.fitting(target.id)
        if not fits:
            return (
                f"There is no spare sail left in the sail room to bend in place of the "
                f"{name}; the sailmaker must make one first."
            )
        there = "; ".join(room.describe(s, target.id)[4:] for s in fits)
        if canvas_no is not None:
            return (
                f"There is no {name} of No. {canvas_no} canvas in the sail room; it holds {there}."
            )
        return f"There is no heavy-weather {name} in the sail room; it holds {there}."

    def _draw(self) -> bool:
        """Take the chosen sail out of the room (choosing again if another evolution has
        taken it meanwhile). False, with the evolution failed, when there is none left."""
        room = self.room()
        if self.spare is None or not any(s is self.spare for s in room.sails):
            reason = self._choose(self.target)
            if reason:
                self.fail(reason)
                return False
        room.take(self.spare)
        self.ship.extra["spare_sails"] = len(room)
        return True

    def _stow(self, sail: Sail) -> None:
        """The unbent sail goes down to the sail room with its canvas and condition."""
        room = self.room()
        room.stow(parts.SpareSail(kind=sail.id, canvas_no=sail.canvas_no, condition=sail.condition))
        self.ship.extra["spare_sails"] = len(room)

    def _bend_spare(self) -> None:
        target = self.target
        target.state = SailState.FURLED
        target.reefs = 0
        if is_whole_lateen(target):
            target.lug_side = None  # its yard was on deck: its side is found as it is set
        spare = self.spare
        target.bend_canvas(
            spare.canvas_no if spare is not None else None,
            spare.condition if spare is not None else 100.0,
        )

    def _rig_boom(self, sail: Sail, out: bool) -> None:
        """The boom of a sail cut at the mast rigged out or in as its phase ends (Ext §17.11);
        one carried away meanwhile is passed over, and its spare lands rigged in."""
        boom = driver_boom(self.ship, sail)
        if boom is None or boom.wrecked:
            return
        boom.rigged_out = out
        self.note(f"Rigged {'out' if out else 'in'} the {self._name(boom)}.")

    def belayed(self) -> None:
        """Belayed with the sail below, its boom does not stand out over no sail (Ext §17.11's
        rule): the hands bring it in, in the belay's own time, as the wreck's clearing brings it
        in. Left out, no order at sea could: "rig in" names the bending, for which the canvas
        drawn at `send_up` is no longer in the room. A boom carried away is passed over."""
        for sail in (self.sail, self.target):
            boom = driver_boom(self.ship, sail) if sail is not None else None
            if boom is not None and not boom.wrecked and sail.state is SailState.UNBENT:
                boom.rigged_out = False

    def _spare_words(self) -> str:
        """'No. 1 canvas, new' for the sail chosen."""
        if self.spare is None or self.target is None:
            return "new"
        room = self.room()
        no = room.number_of(self.spare, self.target.id)
        cond = parts.condition_words(self.spare.condition)
        return f"No. {no} canvas, {cond}" if no is not None else cond

    def words(self) -> dict[str, Any]:
        n = spare_sails(self.ship)
        return {
            "spare_sails": f"{n} spare sail{'s' if n != 1 else ''}",
            "bent": self._name(self.target or self.sail),
            "canvas": self._spare_words(),
            # how a shift leaves the new sail: set in a drawing sail's place, else furled
            "left": "set"
            if getattr(self, "was_drawing", False) or self.params.get(AND_SET)
            else "furled",
        }

    def data(self) -> dict[str, Any]:
        d = super().data()
        d["spare_sails"] = spare_sails(self.ship)
        if self.target is not None:
            d["bent"] = self.target.id
        if self.spare is not None:
            d["canvas_no"] = self.spare.canvas_no
            d["condition"] = self.spare.condition
        return d


class UnbendScript(_SailWork):
    """Unbend a sail from its yard, gaff or stay and send it down (Luce 1884, ch. XX 'To
    unbend sail': "Trice up! Lay out and unbend! ... Ease away! Lower
    together!"). Phases ``unbend`` (aloft: cast off the robands and head
    earings) and ``lower`` (on deck: lower it down by the buntlines and stow
    it), and for a driver ``rig_in_boom`` after them (Ext §17.11), a boom
    carried away being passed over. A sound sail goes back to the sail room with
    its canvas number and condition; a blown-out one is condemned and does not."""

    # rig_in_boom: `DRIVER_BOOM_S`, 120 s, judgement (Ext §17.11).
    DEFAULTS = {"unbend": 180.0, "lower": 90.0, "rig_in_boom": DRIVER_BOOM_S}
    WORKS_IN_A_WRECK = True
    from_wreck = False  # set as the work begins: the sail hung in a wreck

    def check(self, words: dict[str, Any]) -> str | None:
        reason = self._find(words)
        if reason:
            return reason
        sail = self.sail
        if sail.state is SailState.UNBENT:
            return f"The {self._name()} is unbent already; there is no sail on the yard."
        if sail.state in DRAWING and not sail.wrecked:
            # a sail in a wreck hangs to leeward whatever it was doing: its robands and
            # earings are cut where it hangs (Luce 1884, ch. XXXI, 'Topgallant Yard Carried
            # Away': "Cut adrift the clewlines from the clews, cut robands and head earings")
            return f"The {self._name()} is set; take it in before unbending it."
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.from_wreck = self.sail.wrecked
        boom = driver_boom(self.ship, self.sail)
        rig_in = boom is not None and not boom.wrecked
        self.start_phases(["unbend", "lower", "rig_in_boom"] if rig_in else ["unbend", "lower"])

    def end_phase(self, name: str) -> None:
        if name == "rig_in_boom":
            self._rig_boom(self.sail, False)
        elif name == "lower":
            sound = self.sail.state is not SailState.BLOWN_OUT
            self.sail.state = SailState.UNBENT
            self.sail.reefs = 0
            self.sail.wrecked = False  # out of the wreck: on deck, in the sail room or gone
            self.sail.load_kn = 0.0
            cut = (
                "Cut the {} clear of the wreck, lowered it" if self.from_wreck else "Lowered the {}"
            )
            head = cut.format(self._name())
            if sound:
                self._stow(self.sail)
                self.note(f"{head} on deck and stowed it in the sail room.")
            else:
                self.note(f"{head} down on deck; the rags are condemned.")


class BendScript(_SailWork):
    """Bend a sail from the sail room to a bare yard, gaff or stay (Luce 1884, ch.
    XX 'Bending sail': "Sway aloft! ... Haul out! Lay out! And bring to!").
    Phases ``send_up`` (on deck: rouse the sail up from the sail room and sway
    it aloft), for a driver ``rig_out_boom`` (Ext §17.11), and ``bend`` (aloft:
    haul out the head, pass the robands and head earings, bend the gear). The sail
    bent is the best of its kind in the room or the one the order names, and brings
    its canvas number and condition to the part. It is left furled, to be set by
    order."""

    # rig_out_boom: `DRIVER_BOOM_S`, 120 s, judgement (Ext §17.11).
    DEFAULTS = {"send_up": 120.0, "bend": 240.0, "rig_out_boom": DRIVER_BOOM_S}

    def check(self, words: dict[str, Any]) -> str | None:
        reason = self._find(words)
        if reason:
            return reason
        if self.sail.state is not SailState.UNBENT:
            return (
                f"The {self._name()} is bent already ({self.sail.describe_state()}); "
                f"to change it for another, shift it."
            )
        rival = self._rival(self.sail)
        if rival is not None:
            return (
                f"The {self._name(rival)} is bent in the {self._name()}'s place; unbend it first, "
                f"or shift the {self._name(rival)} for the {self._name()}."
            )
        self.target = self.sail
        return self._choose(self.sail)

    def begin(self, words: dict[str, Any]) -> None:
        rig_out = driver_boom(self.ship, self.sail) is not None
        self.start_phases(["send_up", "rig_out_boom", "bend"] if rig_out else ["send_up", "bend"])

    def end_phase(self, name: str) -> None:
        if name == "send_up":
            if self._draw():
                self.note(
                    f"Roused up the {self._name()} from the sail room ({self._spare_words()}) "
                    f"and swayed it aloft."
                )
        elif name == "rig_out_boom":
            self._rig_boom(self.sail, True)
        elif name == "bend":
            self._bend_spare()


# A shift's first line after "Stand by to shift the <sail>!" (data/evolutions/shift_sail.yaml),
# by the sail: a square sail's, Luce's, and a whole lateen's, whose yard comes down on deck to
# unbend and bend there and goes up again with the new sail (the lead's nudge 290, the xebec's
# §38.7: her lateens were shifted in a square rig's words, "Aloft topmen; lay out, furl and
# unbend"). JUDGEMENT on the lateen's words: Forfait's lateen yards lowered to the deck to change
# their sails (1788, p. 119, the tartane's in a blow), no source for the order's own words.
SHIFT_ALOFT_WORDS = "Aloft topmen; lay out, furl and unbend."
SHIFT_LATEEN_WORDS = "Brail it up and lower the yard on deck; unbend there."
# And of one not set, brailed up in its gear or furled already
SHIFT_LATEEN_IN_WORDS = "Lower the yard on deck; unbend there."
# A shift of a sail (data/evolutions/shift_sail.yaml), and the mark in its params that the new sail
# is set when it is bent though the old was not (`set plain sail` with her small lateens in their
# gear; package 90, A8)
SHIFT_SAIL = "shift_sail"
AND_SET = "and_set"


class ShiftScript(_SailWork):
    """Shift a sail: take it in if it is drawing, unbend it and bend another in
    its place, and set the new one if the old was drawing. Luce's shift begins
    with the sail set: 'To shift a topsail (by the wind, under all plain sail)'
    opens "Clew up! ... Settle away the topsail halliards ... Lay out! Furl
    and unbend! ... Lower the sail down to leeward by the buntlines. Send up
    the new sail ... Bring to and bend the sail ... Let fall! Sheet home!"
    (Luce 1866, ch. XXXII Shifting Sails and Spars), and 'To shift a jib'
    opens "Haul the sail down". So the phases are ``take_in`` (on deck, only
    for a drawing sail), ``unbend`` (aloft), ``send_up`` (on deck: the old sail
    down to the sail room, unless it is in rags, and the new one up), ``bend``
    (aloft) and ``set`` (only when the old sail was drawing; a furled or
    hauled-up sail is shifted where it hangs and the new one left furled, as
    the port drill has it). A driver's boom goes with its sail (Ext §17.11):
    ``rig_in_boom`` between ``unbend`` and ``send_up`` when the old sail has one,
    ``rig_out_boom`` between ``send_up`` and ``bend`` when the new one has, and
    neither when a driver is shifted for another on the one boom, which stays
    out. The new sail is the best of the kind in the room,
    or the one the order names: a number, the heavy one, or another sail bent
    in this one's place ("shift the spanker for the storm mizzen", Luce 1884
    ch. XXVII: "the storm mizzen is a substitute for the spanker"). Gate 4a's
    ruling (2026-09-27): shifting a sail is the whole of taking in and
    replacing it, so a set sail is not refused.

    Package 90, A8: a ship of whole lateens alone (`lateens_alone`, the xebec's rig) shifts them
    **one at a time**, each waiting its turn behind the last (`holds`), and has her aftermost
    brailed up while her foremost is off her by the wind (``brail_after``, ``set_after``;
    `_after_sail_to_brail`). Measured on the xebec full and by (docs/dev/TuningNotes.md, "Package
    90, step A8"): the three shifted at once left her under none for eighteen minutes in 30 kn;
    in turn, her mainsail first and then her foresail with her mizen brailed up, she kept four
    knots and more in 25 to 40 kn in gusts and was never astern; with the mizen standing she went
    astern for ten minutes."""

    # brail_after and set_after: the same work as `take_in` and `set`, on her aftermost lateen.
    # take_in: the take-in evolutions' steps run 45 s (a head sail's downhaul) to
    # 105 s (a course clewed up and hauled up); 90 s is the gaff sail's, taken as the
    # middle. set: the set evolutions' hoist or sheet-home-and-hoist steps, 75 s to
    # 150 s; 120 s. Both judgement from data/evolutions/take_in_*.yaml, set_*.yaml.
    # rig_out_boom, rig_in_boom: `DRIVER_BOOM_S`, 120 s each way, judgement (Ext §17.11).
    DEFAULTS = {
        "brail_after": 90.0,
        "take_in": 90.0,
        "unbend": 180.0,
        "send_up": 150.0,
        "bend": 240.0,
        "set": 120.0,
        "set_after": 120.0,
        "rig_out_boom": DRIVER_BOOM_S,
        "rig_in_boom": DRIVER_BOOM_S,
    }

    def check(self, words: dict[str, Any]) -> str | None:
        reason = self._find(words)
        if reason:
            return reason
        sail = self.sail
        if sail.state is SailState.UNBENT:
            return f"The {self._name()} is unbent; there is nothing to shift. Bend a new one."
        self.was_drawing = sail.state in DRAWING
        target = sail
        wanted = self.params.get("for")
        if wanted:
            target = _sail_named(self.ship, wanted)
            if target is None:
                return f"There is no sail called the {wanted} to shift the {self._name()} for."
            if not _in_each_others_place(sail, target):
                return (
                    f"The {self._name(target)} is not bent in the {self._name()}'s place; "
                    f"shift the {self._name()} for another of its kind."
                )
            if target.state is not SailState.UNBENT:
                return f"The {self._name(target)} is bent already."
            rival = self._rival(target, but=sail)
            if rival is not None:
                return (
                    f"The {self._name(rival)} is bent in the {self._name(target)}'s place; "
                    f"unbend it first."
                )
        # the driver's foot is spread on its boom and its head on the yard, whichever sail it is
        # shifted from: the storm mizzen hangs on the mast alone, so `_find` asks neither (Ext
        # §17.11; §17.10 item 6 for the driver)
        if driver_boom(self.ship, target) is not None:
            gone = gone_spar(self.ship, target)
            if gone is not None:
                return self._wreck_refusal(wreck_root(self.ship, gone), target)
        self.target = target
        return self._choose(target)

    brailed: Sail | None = None  # her aftermost lateen, in while her foremost is off her
    foremost_off = False  # her foremost lateen is the one shifted, by the wind (the same rule)
    course: float | None = None  # the course she is kept off meanwhile (`_keep_her_full`)

    def _lateen_of_lateens_alone(self) -> bool:
        """Whether the sail is a whole lateen of a rig of whole lateens alone."""
        sail = self.sail
        return sail is not None and is_whole_lateen(sail) and lateens_alone(self.ship)

    def holds(self) -> set[str]:
        """The lateens being shifted or waiting to be, as the order is given, in a ship of lateens
        alone with this one set: held, so that it waits its turn behind them, and the runner says
        so ("'Shift the foresail' will follow 'shift the mainsail', which the hands are still
        at."). One not set is shifted beside another, as at her anchor, and this waits for it only
        where its new sail is to be set: the one begun five minutes ago is in its gear already, and
        with it not waited for she had no sail set."""
        if not self._lateen_of_lateens_alone():
            return set()
        bending = {
            i.subject_id
            for i in lateen_shifts(self.ship)
            if getattr(i.script, "target", None) is self.sail
        }
        if bending or self.sail.state not in DRAWING:
            return bending  # itself being bent yet, in another's place: shifted when it stands
        runner = self.ship.extra.get("evolutions")
        if whole_lateens(self.ship) == [self.sail]:
            # the only sail she stands under, and others being set or waiting for hands to be: after
            # them, or she lies bare for the twenty minutes of it
            setting = {
                i.subject_id
                for i in getattr(runner, "instances", None) or ()
                if i.evo.id == "set_lateen" and i.subject is not self.sail
            }
            if setting:
                return setting
        return {
            i.subject_id
            for i in getattr(runner, "instances", None) or ()
            if i.evo.id == SHIFT_SAIL
            and i.subject is not self.sail
            and isinstance(i.subject, Sail)
            and is_whole_lateen(i.subject)
            and (
                i.subject.state in DRAWING
                or i.params.get(AND_SET)
                or getattr(i.script, "was_drawing", False)
            )
        }

    # ... and a taking in of the sail, given while its shift waits, is done at once (`Runner.start`)
    YIELDS_AT_THE_ORDER = True

    def yields_to(self, other: Any) -> bool:
        """Waiting its turn, it stands out of the way of its own sail's taking in: in a rising
        gale the hands do not wait an hour to brail up the foresail. It is shifted then where it
        hangs, and left furled."""
        return (
            self._lateen_of_lateens_alone()
            and getattr(other.evo, "verb", "") in ("take_in", "furl")
            and other.subject_id == self.sail.id
        )

    def _after_sail_to_brail(self) -> Sail | None:
        """Her aftermost whole lateen set, brailed up while her foremost is off her: kept full and
        by, or on a course with the wind forward of her quarter, with no head sail to hold her head
        off and a lateen standing abaft, she comes up into the wind under it and is taken aback.
        None for any other sail's shift, with the wind on her quarter or aft, at anchor and hove
        to. Full and by
        is asked first: while her mainsail is off her she falls off past her beam, and comes up
        when the small one is set."""
        sail = self.sail
        if not self._lateen_of_lateens_alone() or sail.state not in DRAWING:
            return None
        tackle = self.ship.extra.get("ground_tackle")
        if tackle is not None and any(a.down for a in tackle.anchors):
            return None
        if head_sails(self.ship) or "hove_to" in self.ship.extra:
            return None
        others = [sl for sl in whole_lateens(self.ship) if sl is not sail]
        if not others or any(sl.x_m > sail.x_m for sl in others):
            return None
        if self._wind_abaft_her_course():
            return None
        self.foremost_off = True
        # the only other she has set is left to her, or she lies under bare poles till it is done
        return min(others, key=lambda sl: sl.x_m) if len(others) > 1 else None

    def begin(self, words: dict[str, Any]) -> None:
        drawing = getattr(self, "was_drawing", False)
        phases = ["unbend", "send_up", "bend"]
        boom_in = driver_boom(self.ship, self.sail)
        boom_out = driver_boom(self.ship, self.target)
        if boom_in is not boom_out:
            if boom_in is not None:
                phases.insert(1, "rig_in_boom")
            if boom_out is not None:
                phases.insert(phases.index("bend"), "rig_out_boom")
        if drawing:
            phases = ["take_in", *phases, "set"]
        elif self.params.get(AND_SET):
            phases = [*phases, "set"]
        self.brailed = self._after_sail_to_brail()
        if self.brailed is not None:
            phases = ["brail_after", *phases, "set_after"]
        elif self.foremost_off:
            self._keep_her_full()
        self.start_phases(phases)

    def _sheet_for_her_wind(self, sail: Sail) -> None:
        """The sheet of a whole lateen set here hauled aft for the wind, as `set_lateen` hauls it:
        left as the old sail's stood, flat for the wind of an hour ago, it drew her up into irons.
        The wind she will have on the course she is steered, where she has fallen off from it."""
        from freesail.orders import verbs  # local import: the orders read the scripts

        dyn = self.ship.dyn
        wind = dyn.apparent_wind_angle
        if dyn.helm_mode is HelmMode.HEADING:
            sign = 1.0 if dyn.tack == "starboard" else -1.0
            wind = verbs.point_wind(self.ship, verbs.THE_COURSE, sign)
        wanted = yard_trim.wanted_sheet_angle(sail.curve_class, wind)
        yard_trim.set_sheet_angle(self.ship, sail, wanted)
        # and the watch's from now: not taken for a sheet other hands have put where it stands
        hull = self.ship.extra.get("hull")
        kept = hull.extra.get("hauled_for_helm") if hull is not None else None
        if kept is not None:
            kept["left"].pop(sail.id, None)
            kept["others"] = [sid for sid in kept["others"] if sid != sail.id]

    def _wind_abaft_her_course(self) -> bool:
        """The wind on her quarter or aft by the course she is steered, and not by her head: while
        her great mainsail is off her she falls off far to leeward of it, and comes up again as the
        small one is set."""
        dyn = self.ship.dyn
        if dyn.helm_mode is HelmMode.FULL_AND_BY:
            return False
        if dyn.helm_mode is HelmMode.HEADING:
            off = dyn.target_heading - estimated_wind_from(self.ship)
        else:
            off = dyn.apparent_wind_angle
        return abs(units.wrap_pi(off)) >= ON_HER_QUARTER

    def _keep_her_full(self) -> None:
        """Her foremost lateen coming off her, and her course nearer the wind than she is kept by
        her canvas then (`FORESAIL_OFF_POINTS`, and a point): she is kept full and by till it is
        set, the watch easing her sheets for it, and her course is hers again after. Held to it she
        griped up through the wind and lay going astern for seven to fourteen minutes."""
        dyn = self.ship.dyn
        if dyn.helm_mode is not HelmMode.HEADING or helm_lost(self.ship):
            return
        off = abs(units.wrap_pi(dyn.target_heading - estimated_wind_from(self.ship)))
        if off > close_hauled_true_angle(self.ship) + (FORESAIL_OFF_POINTS + 1.0) * POINT:
            return
        self.course = dyn.target_heading
        dyn.helm_mode, dyn.steady = HelmMode.FULL_AND_BY, False
        self.note(
            f"Keep her full and by while the {self._name(self.sail)} is off her; "
            f"{units.format_heading(self.course)} is her course again when it is set."
        )

    def _her_course_again(self) -> None:
        """The course she was kept off, given her again and her sheets trimmed for it by the watch,
        unless she has had another order since."""
        from freesail.orders import verbs  # local import: the orders read the scripts

        dyn = self.ship.dyn
        if self.course is not None and dyn.helm_mode is HelmMode.FULL_AND_BY:
            dyn.helm_mode, dyn.target_heading = HelmMode.HEADING, self.course
            dyn.steady = False
            self.note(f"Steer {units.format_heading(self.course)} again.")
            verbs.trim_sheets_for_the_course(self.ship)
        self.course = None

    def belayed(self) -> None:
        super().belayed()
        self._her_course_again()

    def leave_it_in(self) -> None:
        """The lateen brailed up for this shift, ordered taken in meanwhile: not set again."""
        self.brailed = None
        if "set_after" in self.plan[self.index + 1 :]:
            self.plan.remove("set_after")

    def set_it_too(self) -> None:
        """The new sail ordered set while this is in hand, and it was to be left furled as the old
        one was: set when it is bent (package 90, A8)."""
        self.params[AND_SET] = True
        if self.plan and "set" not in self.plan:
            self.plan.insert(self.plan.index("bend") + 1, "set")

    def words(self) -> dict[str, Any]:
        """`_SailWork`'s words, and the order's first line by the sail (`how_shifted`): a whole
        lateen is shifted with its yard lowered on deck, never by topmen laid out on it (the
        lead's nudge 290, the xebec's §38.7). On the shift alone: the bend and the unbend, which
        share `_SailWork`, say their own first lines."""
        said = super().words()
        sail = getattr(self, "sail", None)
        if sail is not None and is_whole_lateen(sail) and not sail.cut_at_mast:
            first = SHIFT_LATEEN_WORDS if sail.is_set else SHIFT_LATEEN_IN_WORDS
            said["how_shifted"] = first + self._after_sail_words()
        else:
            said["how_shifted"] = SHIFT_ALOFT_WORDS
        return said

    def _after_sail_words(self) -> str:
        """The rest of the order's first line where her aftermost lateen is brailed up with the one
        being shifted (`_after_sail_to_brail`): " Brail up the small mizen with it, or her head
        comes up."; and that she lies under bare poles till it is done, where she has no other sail
        set. "" for every other shift.

        Before (the lead's nudge 290), "'bear away two points' keeps her full while it is shifted,
        or she may come up and be taken aback". Measured on her trader in 15 kn, it served then; the
        helm full and by has changed since (X-9), and it no longer does. Given it in 15 kn, both
        xebecs went astern for ten minutes where without it they stood on; six points did no better
        in 25 and 35."""
        if self.brailed is None:
            others = [sl for sl in whole_lateens(self.ship) if sl is not self.sail]
            if others or not self._lateen_of_lateens_alone() or self.sail.state not in DRAWING:
                return ""
            return " She has no other sail set, and lies under bare poles till it is done."
        return f" Brail up the {self._name(self.brailed)} with it, or her head comes up."

    @property
    def aloft(self) -> bool:
        """Never for a whole lateen: its yard is lowered on deck, and its sail unbent and bent
        there, so that no topman is laid out on it and the roll does not slow it as it slows them
        (package 90, A8)."""
        sail = getattr(self, "sail", None)
        return super().aloft and not (sail is not None and is_whole_lateen(sail))

    def waits_yet(self) -> bool:
        """Kept waiting while its sail is being taken in by an order given after it, or is to be
        (`yields_to`), so that two works are never on one sail."""
        runner = self.ship.extra.get("evolutions")
        return any(self.yields_to(i) for i in getattr(runner, "instances", None) or ())

    def end_phase(self, name: str) -> None:
        if name == "brail_after":
            if self.brailed.state in DRAWING:
                self.brailed.state = SailState.IN_THE_GEAR
                self.note(f"Brailed up the {self._name(self.brailed)}.")
            else:
                self.brailed = None  # taken in by an order meanwhile, and not this work's to set
            self._keep_her_full()
        elif name == "set_after":
            if self.brailed is not None and self.brailed.state is SailState.IN_THE_GEAR:
                self.brailed.state = SailState.SET
                self._sheet_for_her_wind(self.brailed)
                self.ship.note(
                    "notable",
                    "sail.set",
                    f"Set the {self._name(self.brailed)} again.",
                    self.brailed.id,
                )
            self._her_course_again()
        elif name == "take_in":
            # the sail hauled up in its gear or hauled down its stay, the hands standing
            # by to unbend it; the same state the take-in evolutions leave
            self.old_state = self.sail.state
            self.sail.state = SailState.IN_THE_GEAR
            if self.foremost_off:
                # the watch's haul for the trim she wanted under it, let go: her sheets are eased
                # now (`_haul_lateens_in_for_the_helm`)
                _let_go_the_haul(self.ship, self.ship.extra["evolutions"])
            lateen = is_whole_lateen(self.sail) and not self.sail.cut_at_mast
            verb = (
                "Hauled down"
                if self.sail.cls == "jibheaded"
                else "Brailed up"
                if lateen
                else "Clewed up"
            )
            self.note(f"{verb} the {self._name()} to shift it.")
        elif name == "unbend":
            if getattr(self, "old_state", None) is None:
                self.old_state = self.sail.state
            self.sail.state = SailState.UNBENT
            self.sail.reefs = 0
            if is_whole_lateen(self.sail) and not self.sail.cut_at_mast:
                self.note(f"Lowered the yard on deck and unbent the {self._name()}.")
            else:
                self.note(f"Unbent the {self._name()} and lowered it down on deck.")
        elif name == "set":
            # the new sail let fall and set in the old one's place (Luce: "Let fall!
            # Sheet home!"); its sheet and yard stand as the old sail's did, but a whole lateen's
            # yard, which was on deck, goes up to leeward of its mast, as one is set that has no
            # side yet (`set_lateen`'s `find_its_side`; package 90, A8: before, it had no side at
            # all, and never lay on the mast till her next going about)
            if is_whole_lateen(self.target):
                wind = self.ship.dyn.apparent_wind_angle
                self.target.lug_side = "larboard" if wind >= 0.0 else "starboard"
                self._sheet_for_her_wind(self.target)
            self.target.state = SailState.SET
            self.ship.note(
                "notable",
                "sail.set",
                f"Set the {self._name(self.target)} in the {self._name()}'s place.",
                self.target.id,
            )
            if self.brailed is None:
                self._her_course_again()
        elif name == "send_up":
            # draw the new sail first, so the old one going down is not sent straight back up
            if not self._draw():
                return
            if getattr(self, "old_state", None) is not SailState.BLOWN_OUT:
                # the old sail is sound: it goes down to the sail room for the sailmaker
                self._stow(self.sail)
            if is_whole_lateen(self.sail) and not self.sail.cut_at_mast:
                self.note(
                    f"Got up the {self._name(self.target)} ({self._spare_words()}) and bent it to "
                    "the yard on deck."
                )
            else:
                self.note(f"Swayed aloft the {self._name(self.target)} ({self._spare_words()}).")
        elif name == "rig_in_boom":
            self._rig_boom(self.sail, False)
        elif name == "rig_out_boom":
            self._rig_boom(self.target, True)
        elif name == "bend":
            self._bend_spare()


# ---------------------------------------------------------------------------
# Wrecks: clearing away a spar carried away, and shifting it for a spare (package 30b)
# ---------------------------------------------------------------------------
#
# A spar that carries away takes with it everything that stands on it, hangs from it or is
# of it (`physics/strain.py`, `_wreck_spar`: all of it marked `wrecked`, hanging to leeward
# and dragging). Clearing the wreck (`clear_wreck.yaml`) saves what can be saved and cuts
# adrift what cannot: a sail that is whole goes down to the sail room, the rags of one
# blown out go over the side, the spars' remains are sent down on deck, and a lower mast
# or the bowsprit, which goes over the side, is cut adrift with all it carries (Luce 1884,
# ch. XXXI Carrying Away Masts and Spars: "When a mast goes over the side, first, get clear
# of the wreck"). The spars stay `wrecked`, now `sent_down` as well: on deck or gone, they
# catch no wind and bear no load, and the part graph keeps the wreck's consequences (a boom
# gone means no studding sail on it) until `shift the <spar>` (`shift_spar.yaml`) puts a
# spare of its class in its place from the booms (`parts.booms`).

# The spars whose wreck goes over the side and is cut adrift rather than sent down: a lower
# mast or the bowsprit carries away at the deck or the knightheads, and the wreck lies in
# the water (Luce 1884, ch. XXXI, 'Bowsprit Carried Away or Sprung': "Should the wreck be in
# the water under the bows ... Clear away the wreck"; 'Lower Mast Carried Away or Sprung':
# "Clear away the wreck ... Cut the rigging clear"). Every other spar's wreck hangs aloft
# and is sent down ('Main Topmast Carried Away': "Send the wreck down ... Send the stump
# down next"; 'Topgallant Mast Carried Away': "send down the wreck as convenient").
OVER_THE_SIDE_CLASSES = frozenset({"mast", "bowsprit"})

# The work in a spar, sending its wreck down or a spare aloft, relative to a studding-sail
# boom's (judgement, from how much of Luce 1884 ch. XXXII each shift takes: 'To Shift a
# Topmast Studding-sail Boom' a whip and a guy; 'To Shift a Topgallant Mast' the mast-rope
# and the light yards; 'To Shift a Topsail Yard' the yard purchase, burtons and every piece
# of its gear; 'To Shift a Topmast' the top pendants, the topgallant mast and the topsail
# yard out of the way). A class not listed counts as a yard.
SPAR_WORK: dict[str, float] = {
    "studdingsail_boom": 1.0,
    "flying_jib_boom": 1.5,
    "royal_mast": 1.5,
    "yard": 2.0,
    "lug_yard": 2.0,
    "lateen_yard": 2.0,
    "gaff": 2.0,
    "boom": 2.0,
    "sprit": 2.0,
    "jib_boom": 2.5,
    "topgallant_mast": 2.5,
    "topmast": 6.0,
    "bowsprit": 8.0,
    "mast": 10.0,
}


def spar_work(spar: Spar) -> float:
    return SPAR_WORK.get(spar.cls, SPAR_WORK["yard"])


def sail_spars(ship: Ship, sail: Sail) -> list[Spar]:
    """Every spar a sail needs standing: the chain of its principal spar, and each spar it
    names in a role (a studding sail's boom beside its yard, a gaff sail's boom) or whose
    stay it is hanked to, with the chains of those."""
    out = list(ship.spar_chain(sail))
    for target in sail.roles.values():
        if target in ship.spars:
            chain = ship.spar_chain(target)
        elif target in ship.lines:
            chain = ship.spar_chain(ship.lines[target])
        else:
            continue
        out.extend(sp for sp in chain if sp not in out)
    return out


def gone_spar(ship: Ship, sail: Sail) -> Spar | None:
    """The first spar the sail needs that is carried away, or None."""
    return next((sp for sp in sail_spars(ship, sail) if sp.wrecked), None)


def wreck_root(ship: Ship, part: Any) -> Spar | None:
    """The spar that carried away and took this part with it: for a spar carried away, the
    lowest spar of its chain carried away with it; for a sail, that of the first spar it
    needs that is carried away. None when nothing the part needs is carried away."""
    if isinstance(part, Sail):
        part = gone_spar(ship, part)
    if not isinstance(part, Spar) or not part.wrecked:
        return None
    root = part
    parent = ship.parent_of(root)
    while parent is not None and parent.wrecked:
        root, parent = parent, ship.parent_of(parent)
    return root


def wrecks(ship: Ship) -> list[Any]:
    """Every wreck still to be cleared, in the ship file's order: each spar carried away
    whose wreck still hangs (not yet sent down or cut adrift) and that stands on nothing
    carried away, and each sail blown out on spars that stand (its rags)."""
    out: list[Any] = [
        sp
        for sp in ship.spars.values()
        if sp.wrecked and not sp.sent_down and wreck_root(ship, sp) is sp
    ]
    out += [
        s
        for s in ship.sails.values()
        if s.state is SailState.BLOWN_OUT and not s.wrecked and gone_spar(ship, s) is None
    ]
    return out


def regear(ship: Ship) -> list:
    """Reeve afresh the gear of the parts that stand again (a spare shifted in a spar's
    place): every line the wreck took whose part stands whole now is no longer wrecked.
    The gear of a sail waits for every spar the sail needs."""
    back = []
    for ln in ship.lines.values():
        if not ln.wrecked:
            continue
        target = ship.parts.get(ln.of)
        if isinstance(target, Sail):
            standing = not target.wrecked and gone_spar(ship, target) is None
        elif isinstance(target, Spar):
            standing = not any(sp.wrecked for sp in ship.spar_chain(target))
        else:
            standing = False
        if standing:
            ln.wrecked = False
            ln.load_kn = 0.0
            back.append(ln)
    return back


def _subject_part(ship: Ship, params: dict[str, Any], words: dict[str, Any] | None):
    """The part a wreck script works on: `params["part"]` (the verbs pass it), or the
    subject the runner names in its words."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    pid = params.get("part")
    if isinstance(pid, str) and pid in ship.parts:
        return ship.parts[pid]
    name = (words or {}).get("subject")
    for p in list(ship.spars.values()) + list(ship.sails.values()):
        if part_name(ship, p.id) == name:
            params["part"] = p.id
            return p
    return None


def _joined(names: list[str]) -> str:
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


class ClearWreckScript(PhasedScript):
    """Clear away the wreck of a spar carried away, or the rags of a sail blown out
    (Luce 1884, ch. XXXI Carrying Away Masts and Spars: "No explicit rule can be given for
    sending down broken spars. The first thing to be attended to is their being steadied
    and prevented from falling on deck or tearing the sails"; Falconer 1780, *Veering*:
    "the mizen-mast must instantly be cut away"). The part named may be the spar carried
    away, any spar or sail that went with it (the whole wreck is cleared), or a blown-out
    sail on standing spars.

    Phases, each left out when it has nothing to do:
      secure      aloft: the wreck steadied with burtons and tripping-lines
      sails       aloft: robands and earings cut, each sail that is whole lowered on deck
                  for the sail room, the rags of one blown out cut adrift over the side
                  ('Topgallant Yard Carried Away': "Cut adrift the clewlines from the
                  clews, cut robands and head earings, and lower")
      send_down   on deck: the spars' remains sent down ('Main Topmast Carried Away':
                  "Send the wreck down ... Send the stump down next")
      cut_adrift  on deck: the lanyards and lashings cut and the wreck of a lower mast or
                  the bowsprit let go over the side with everything on it ('Lower Mast
                  Carried Away': "Cut the rigging clear")
    `params["send_down"]` (the order `send down <the spar>`) refuses a wreck that must be
    cut adrift. The sails phase takes its time for the first sail and half as much again for
    each other (the hands at several at once), the others by the work in the spars
    (`SPAR_WORK`); all judgement."""

    DEFAULTS = {"secure": 60.0, "sails": 120.0, "send_down": 90.0, "cut_adrift": 60.0}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.part = _subject_part(ship, params, None)
        self.root: Spar | None = None
        self.rags: Sail | None = None  # a blown-out sail on standing spars: its rags alone
        self.spars: list[Spar] = []
        self.sails: list[Sail] = []  # aloft in the wreck
        self.stowed: list[Sail] = []  # in the sail room, wrecked with the spars they need
        self.saved: list[Sail] = []
        self.lost: list[Sail] = []
        self.over_side = False
        if self.part is not None:
            self._survey()

    def _name(self, part: Any) -> str:
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        return part_name(self.ship, part.id)

    def _survey(self) -> None:
        ship, part = self.ship, self.part
        self.root = wreck_root(ship, part)
        self.rags = None
        if self.root is None:
            if isinstance(part, Sail) and part.state is SailState.BLOWN_OUT:
                self.rags = part
                self.sails = [part]
            return
        deps = ship.dependents(self.root)
        self.spars = [self.root] + [d for d in deps if isinstance(d, Spar)]
        wrecked = [d for d in deps if isinstance(d, Sail) and d.wrecked]
        self.sails = [s for s in wrecked if s.state is not SailState.UNBENT]
        self.stowed = [s for s in wrecked if s.state is SailState.UNBENT]
        self.over_side = self.root.cls in OVER_THE_SIDE_CLASSES

    def holds(self) -> set[str]:
        return {p.id for p in self.spars + self.sails}

    def check(self, words: dict[str, Any]) -> str | None:
        ship = self.ship
        if self.part is None:
            self.part = _subject_part(ship, self.params, words)
        part = self.part
        if part is None:
            return "Name the spar or the sail whose wreck is to be cleared."
        self._survey()
        name = self._name(part)
        if self.root is None and self.rags is None:
            if isinstance(part, Sail):
                if part.state is SailState.UNBENT:
                    return f"The {name} is unbent; there is nothing aloft to cut away."
                return (
                    f"The {name} is sound and {part.describe_state()}; there is no wreck to cut "
                    f"away. To send it down, unbend it."
                )
            if isinstance(part, Spar) and part.sent_down:
                return f"The {name} is sent down on deck, not carried away; there is no wreck."
            return f"The {name} stands sound; there is no wreck to cut away."
        if self.rags is not None:
            if self.params.get("send_down"):
                return f"The {name} is blown out; unbend it to send it down, or cut it away."
            return None
        root = self._name(self.root)
        if self.root.sent_down:
            return f"The wreck of the {root} is cleared already; shift the {root} for a spare."
        if self.over_side and self.params.get("send_down"):
            return (
                f"The {root} went over the side; its wreck cannot be sent down. Cut away the wreck."
            )
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self._survey()
        phases = ["secure"]
        if self.sails and not self.over_side:
            phases.append("sails")
        if self.spars:
            phases.append("cut_adrift" if self.over_side else "send_down")
        self.start_phases(phases)

    def phase_s(self, name: str) -> float:
        base = super().phase_s(name)
        if name == "sails":
            return base * (1.0 + 0.5 * max(0, len(self.sails) - 1))
        if name == "send_down":
            return base * max(1.0, sum(spar_work(s) for s in self.spars))
        return base

    def end_phase(self, name: str) -> None:
        ship = self.ship
        if name == "secure":
            if self.rags is not None:
                self.note(f"Hands aloft to cut the rags of the {self._name(self.rags)} adrift.")
            else:
                self.note(
                    f"Steadied the wreck of the {self._name(self.root)} with burtons and "
                    f"tripping-lines."
                )
        elif name == "sails":
            for s in self.sails:
                whole = s.state is not SailState.BLOWN_OUT
                s.state = SailState.UNBENT
                s.reefs = 0
                s.wrecked = False
                s.load_kn = 0.0
                boom = driver_boom(ship, s)
                if boom is not None and not boom.wrecked:
                    boom.rigged_out = False  # in with its sail, the hands at it (Ext §17.11)
                if whole:
                    room = parts.sail_room(ship)
                    spare = parts.SpareSail(kind=s.id, canvas_no=s.canvas_no, condition=s.condition)
                    room.stow(spare)
                    ship.extra["spare_sails"] = len(room)
                    self.saved.append(s)
                else:
                    self.lost.append(s)
            for s in self.stowed:
                s.wrecked = False  # in the sail room all along
            said = []
            if self.saved:
                said.append(f"lowered {self._the(self.saved)} on deck for the sail room")
            if self.lost:
                said.append(f"cut the rags of {self._the(self.lost)} adrift over the side")
            self.note("Cut the robands and earings; " + "; ".join(said) + ".")
        elif name in ("send_down", "cut_adrift"):
            for sp in self.spars:
                sp.sent_down = True  # on deck, or gone: no wind on it, no load
                sp.brace_angle = 0.0
                sp.load_kn = 0.0
                if sp.cls in parts.RIGGED_IN_CLASSES:
                    sp.rigged_out = False
            # a driver in the sail room all along, its boom hit on the booms (Ext §17.11): whole,
            # with no `sails` phase to say so. A frigate's ringtail is as it was, for the lead.
            for s in self.stowed:
                if driver_boom(ship, s) is not None:
                    s.wrecked = False
            if name == "cut_adrift":
                for s in self.sails:
                    s.state = SailState.UNBENT
                    s.reefs = 0
                    s.wrecked = False
                    s.load_kn = 0.0
                    self.lost.append(s)
                for s in self.stowed:
                    s.wrecked = False
                self.note(
                    f"Cut the lanyards and lashings; the wreck of the {self._name(self.root)} "
                    f"went over the side{self._with()}."
                )
            else:
                self.note(
                    f"Sent down on deck the remains of the {self._name(self.root)}"
                    f"{self._with()}; the gear that went with it unrove and cleared."
                )

    def _the(self, items: list) -> str:
        """'the fore royal and the fore royal yard', for the log."""
        return _joined([f"the {self._name(p)}" for p in items])

    def _with(self) -> str:
        return f", with {self._the(self.spars[1:])}" if len(self.spars) > 1 else ""

    def _account(self) -> str:
        """What was saved and what went over the side, for the log."""
        if self.rags is not None:
            return "its rags cut adrift and over the side"
        if self.over_side:
            gone = self.spars[1:] + self.lost
            return "cut adrift and over the side" + (f" with {self._the(gone)}" if gone else "")
        pieces = ["its remains sent down on deck" + self._with()]
        if self.saved:
            pieces.append(f"{self._the(self.saved)} saved to the sail room")
        if self.lost:
            pieces.append(f"the rags of {self._the(self.lost)} over the side")
        else:
            pieces.append("nothing went over the side")
        return "; ".join(pieces)

    def _spares(self) -> str:
        """What the booms hold for the spar carried away, for the log."""
        if self.root is None:
            return ""
        n = parts.booms(self.ship).have(self.root.cls)
        words = parts.spar_class_words(self.root.cls, n if n else 1)
        if n:
            return f" The booms hold {n} spare {words}."
        return f" There is no spare {words} aboard."

    def words(self) -> dict[str, Any]:
        part = self.root if self.root is not None else self.rags or self.part
        return {
            "wreck": self._name(part) if part is not None else "wreck",
            "account": self._account() if (self.root or self.rags) else "",
            "spares": self._spares(),
        }

    def data(self) -> dict[str, Any]:
        d = super().data()
        d["wreck"] = self.root.id if self.root is not None else None
        d["spars"] = [s.id for s in self.spars]
        d["saved"] = [s.id for s in self.saved]
        d["over_the_side"] = [s.id for s in self.lost] + (
            [s.id for s in self.spars] if self.over_side else []
        )
        return d


class ShiftSparScript(PhasedScript):
    """Shift a spar carried away for a spare of its class from the booms (Luce 1884, ch.
    XXXII Shifting Sails and Spars, 'To Shift a Topmast Studding-sail Boom', 'To Shift a
    Topgallant Mast', 'To Shift a Topsail Yard', 'To Shift a Topmast': "Send the stump
    down next, and proceed to send aloft a new topmast", ch. XXXI). The wreck must be
    cleared first, and the spar it stands on must stand. Phases:
      get_up  on deck: the spare got out of the booms and its gear put on it
      sway    aloft: swayed aloft and fidded, crossed, or landed in its irons
      rig     aloft: the gear rove and the rigging set up
    each taking its time by the work in the spar (`SPAR_WORK`). The spar stands again,
    whole; the gear the wreck took is rove afresh where its parts stand (`regear`); a sail
    that belongs on it is left in the sail room, to be bent by order."""

    DEFAULTS = {"get_up": 60.0, "sway": 120.0, "rig": 90.0}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.spar = _subject_part(ship, params, None)

    def _name(self, part: Any) -> str:
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        return part_name(self.ship, part.id)

    def holds(self) -> set[str]:
        if not isinstance(self.spar, Spar):
            return set()
        return {self.spar.id} | {s.id for s in self.ship.sails_using(self.spar)}

    def check(self, words: dict[str, Any]) -> str | None:
        ship = self.ship
        if self.spar is None:
            self.spar = _subject_part(ship, self.params, words)
        spar = self.spar
        if not isinstance(spar, Spar):
            return "Name the spar to shift for a spare."
        name = self._name(spar)
        if not spar.wrecked:
            if spar.sent_down:
                return (
                    f"The {name} is sent down on deck, not carried away; there is nothing to shift."
                )
            return f"The {name} is sound; only a spar carried away is shifted for a spare."
        root = wreck_root(ship, spar) or spar
        if not root.sent_down:
            return f"The wreck of the {self._name(root)} still hangs aloft; cut it away first."
        if root is not spar:
            first = self._name(root)
            return f"The {name} went with the {first}; shift the {first} first."
        parent = ship.parent_of(spar)
        if parent is not None and parent.sent_down:
            return f"The {self._name(parent)} is sent down; sway it up before shifting the {name}."
        if parts.booms(ship).have(spar.cls) == 0:
            return (
                f"No spare {parts.spar_class_words(spar.cls)} aboard; the dockyard must supply one."
            )
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.start_phases(["get_up", "sway", "rig"])

    def phase_s(self, name: str) -> float:
        base = super().phase_s(name)
        return base * spar_work(self.spar) if isinstance(self.spar, Spar) else base

    def end_phase(self, name: str) -> None:
        ship, spar = self.ship, self.spar
        name_ = self._name(spar)
        what = parts.spar_class_words(spar.cls)
        if name == "get_up":
            store = parts.booms(ship)
            if store.have(spar.cls) == 0:  # taken by another shift meanwhile
                self.fail(f"No spare {what} aboard; the dockyard must supply one")
                return
            store.take(spar.cls)
            ship.extra["spare_spars"] = len(store)
            self.note(f"Got the spare {what} out of the booms and put its gear on it.")
        elif name == "sway":
            spar.wrecked = False
            spar.sent_down = False
            spar.condition = 100.0
            spar.load_kn = 0.0
            spar.brace_angle = 0.0
            if spar.cls in parts.RIGGED_IN_CLASSES:
                spar.rigged_out = False  # landed in its irons, rigged in, ready to rig out
            elif any(driver_boom(ship, s) is spar for s in ship.sails_using(spar)):
                spar.rigged_out = False  # on the booms: its wreck left the driver below
            if spar.cls in MAST_CLASSES:
                done = f"Swayed aloft and fidded the new {name_}"
            elif spar.cls in YARD_LIKE_CLASSES:
                done = f"Swayed aloft and crossed the new {name_}"
            elif spar.cls in parts.RIGGED_IN_CLASSES:
                done = f"Landed the new {name_} in its irons and clamped it"
            elif spar.cls in ("jib_boom", "flying_jib_boom"):
                done = f"Rigged out and pointed the new {name_}"
            else:
                done = f"Swayed up and shipped the new {name_}"
            self.note(f"{done}.")
        elif name == "rig":
            regear(ship)
            self.note(f"Rove the {name_}'s gear and set up the rigging.")

    def words(self) -> dict[str, Any]:
        ship, spar = self.ship, self.spar
        if not isinstance(spar, Spar):
            return {}
        n = parts.booms(ship).have(spar.cls)
        left = (
            f"{n} spare {parts.spar_class_words(spar.cls, n)} left on the booms"
            if n
            else f"no spare {parts.spar_class_words(spar.cls)} left aboard"
        )
        after = []
        unbent = [
            s
            for s in ship.sails_using(spar)
            if s.state is SailState.UNBENT and gone_spar(ship, s) is None
        ]
        if unbent:
            names = _joined([f"the {self._name(s)}" for s in unbent])
            after.append(f"{names} may be bent to it again")
        wanting = [d for d in ship.dependents(spar) if isinstance(d, Spar) and d.wrecked]
        if wanting:
            names = _joined([f"the {self._name(d)}" for d in wanting])
            verb = "is" if len(wanting) == 1 else "are"
            after.append(f"{names}, carried away with it, {verb} still to be shifted")
        return {"left": left, "after": "; " + "; ".join(after) if after else ""}

    def data(self) -> dict[str, Any]:
        d = super().data()
        if isinstance(self.spar, Spar):
            d["spar"] = self.spar.id
            d["spare_spars"] = len(parts.booms(self.ship))
        return d


# ---------------------------------------------------------------------------
# Routine sail work for the whole ship: loosing to dry, furling everything
# ---------------------------------------------------------------------------


class LooseToDryScript(PhasedScript):
    """Loose sails to dry (Luce 1884, ch. XX 'To loose sail to the buntlines'
    (port routine): "Loose sail! ... Let fall! ... Topgallant-sails and royals
    hang down, their clews hauled up snug. The head sails are spread on the
    booms, heads of fore and aft sails hauled about half-way out"). Every
    furled sail on a standing spar, except the studding sails, which are
    stowed below, is loosed to hang in its gear. One phase, ``loose``
    (aloft). Refused when it blows more than ``max_wind_kn`` across the deck."""

    DEFAULTS = {"loose": 180.0}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.sails = self._furled()

    def _furled(self) -> list:
        return [
            s
            for s in self.ship.sails.values()
            if s.state is SailState.FURLED
            and s.cls != "studding"
            and not s.flying  # package 57: a flying sail sent down is on deck, not aloft
            and not s.wrecked
            and _chain_standing(self.ship, s)
        ]

    def holds(self) -> set[str]:
        return {self.ship.name} | {s.id for s in self.sails}

    def check(self, words: dict[str, Any]) -> str | None:
        limit = self.timing_value("max_wind_kn", 20.0)
        across = units.ms_to_knots(self.ship.dyn.apparent_wind_speed)
        if across > limit:
            return (
                f"It blows too hard to loose sails to dry: {across:.0f} knots across the deck; "
                f"wait for it to fall below {limit:.0f}."
            )
        self.sails = self._furled()
        if not self.sails:
            return "There is no furled sail to loose; they are all set, in the gear or below."
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.sails = self._furled()
        self.start_phases(["loose"])

    def end_phase(self, name: str) -> None:
        for s in self.sails:
            if s.state is SailState.FURLED:
                s.state = SailState.LOOSED
        self.note("Let fall; the sails hang in their gear to dry.")

    def words(self) -> dict[str, Any]:
        return {"count": len(self.sails)}


class FurlAllScript(PhasedScript):
    """Furl every sail (Luce 1884, ch. XX 'To furl sail': "Furl sail! ... Lay
    out! ... Furl away! ... Lay in! Down booms! Lay down from aloft!"). What is
    drawing is clewed up, hauled down or brailed first (phase ``clew_up``, on
    deck), then everything that hangs loose is furled or stowed (phase
    ``furl``, aloft). Studding sails are made up and sent below."""

    DEFAULTS = {"clew_up": 90.0, "furl": 240.0}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.sails = self._loose()

    def _loose(self) -> list:
        return [
            s
            for s in self.ship.sails.values()
            if (s.state in DRAWING or s.state in HANGING)
            and not s.wrecked
            and _chain_standing(self.ship, s)
        ]

    def holds(self) -> set[str]:
        return {self.ship.name} | {s.id for s in self.sails}

    def check(self, words: dict[str, Any]) -> str | None:
        self.sails = self._loose()
        if not self.sails:
            return "Every sail is furled already."
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.sails = self._loose()
        drawing = [s for s in self.sails if s.state in DRAWING]
        self.start_phases((["clew_up"] if drawing else []) + ["furl"])

    def end_phase(self, name: str) -> None:
        if name == "clew_up":
            drawing = [s for s in self.sails if s.state in DRAWING]
            for s in drawing:
                s.state = SailState.IN_THE_GEAR
            self.note(f"Clewed up, hauled down and brailed up {_names(self.ship, drawing)}.")
        elif name == "furl":
            for s in self.sails:
                if s.state in DRAWING or s.state in HANGING:
                    s.state = SailState.FURLED

    def words(self) -> dict[str, Any]:
        return {"count": len(self.sails)}


# ---------------------------------------------------------------------------
# Ship handling: box-hauling, lying a-try, scudding, backing and filling
# ---------------------------------------------------------------------------


def _after_courses(ship: Ship) -> list:
    """The courses abaft the foremost mast that carries yards: the mainsail of a
    ship (Luce: "Up mainsail and spanker!")."""
    head, _after = head_and_after_yards(ship)
    head_ids = {y.id for y in head}
    return [
        sl
        for sl in lowest_square_sails(ship)
        if sl.is_set and ship.yard_of(sl) is not None and ship.yard_of(sl).id not in head_ids
    ]


def _after_sail(ship: Ship) -> list:
    """What is hauled up to box-haul: the courses abaft the head yards and the
    gaff sails set on the aftermost mast (Luce: "Up mainsail and spanker!"; on a
    schooner, whose after sail is her main gaff sail, that is lowered), or the mizen course
    cut at the mast in the spanker's stead (package 75, `drives_aft`)."""
    masts = [sp for sp in ship.spars.values() if sp.cls == "mast" and not sp.wrecked]
    drivers: list = []
    if masts:
        aftermost = min(masts, key=lambda m: m.x_m)
        drivers = [
            sl
            for sl in ship.sails.values()
            if drives_aft(sl) and sl.is_set and ship.mast_of(sl) is aftermost
        ]
    return _after_courses(ship) + drivers


class BoxHaulScript(Script):
    """Box-haul her: wear short round by bracing the head yards abox (Luce 1884,
    ch. XXIV 'Box-hauling'; Luce 1866 ch. XXIV 'Box Hauling').

    ``luff``: "Put the helm down! ... Up mainsail and spanker!" The helm is put
    a-lee and the mainsail and spanker hauled up; she flies up toward the wind
    and loses her way. (``luff_first`` 0 skips this for wearing short round:
    the helm is put hard up at once.)
    ``box``: "Square away the after yards! Brace abox the head yards!" The
    after yards are squared and the head yards laid aback over ``brace_s``;
    the helm is left a-lee, which is right for the sternboard.
    ``fall_off``: she gathers sternway and her head falls off; "as the after
    sails lift, brace them in to keep them lifting", and the head yards are
    squared once the wind is abaft the beam. "As soon as the sails on the
    foremast give her headway, shift the helm."
    ``come_to``: with the wind across the stern, the mainsail and spanker are
    set again and she comes to on the new tack, the after yards sharp up and
    the head yards braced up as she comes, as at the end of a wear.

    She has box-hauled when steady on the new close-hauled course; she fails
    if it takes longer than ``box_timeout_s``."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.head, self.after = head_and_after_yards(ship)
        self.sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
        self.way_before = ship.dyn.speed  # by the wind, before the helm (for the sheets)
        self.hauled_up: list = []
        self.swing: YardSwing | None = None
        self.new_course = ship.dyn.heading
        self.sternway = False
        self.helm_shifted = False
        self.settee_change: SetteeChange | None = None  # package 75: a settee lowered

    # package 75: a settee is lowered with the after sail and hoisted on the new lee (Ext §5.4,
    # the untried manoeuvres); class defaults too, for a checkpoint from an earlier build.
    # `by_the_bow`: her head gone through the wind by the bow on the sternboard, the wind on the
    # new side forward of the beam, so that it never passed her stern (B3.3's review); kept only
    # for a ship with a settee
    settee_change: SetteeChange | None = None
    by_the_bow = False
    # package 90, A1b: a whole lateen's change, set only when one is shifted (the pickle as before)
    lateen_change: LateenChange | None = None

    def _lateens_at_box(self) -> None:
        """The lateens at the box (package 90, A1b): box-hauling and wearing short round shift
        theirs as the wind comes aft (`_lateens_at_come_to`), so nothing here."""

    def _lateens_at_come_to(self, lee: str) -> None:
        """The wind aft and she comes to (package 90, A1b; Design-Package90-Engine.md §2.3a row 8):
        the whole lateens her practice shifts in wearing that hang off her new lee are shifted
        round their masts (`LateenChange`); a change begun at the box (box her off) is carried to
        this lee."""
        change = self.lateen_change
        if change is not None and not change.done:
            change.side = lee
            return
        plan = lateen_plan(self.ship, self.params, "wearing")
        ids = [i for i in plan["shift"] if self.ship.sails[i].lug_side != lee]
        if not ids:
            return
        change = LateenChange(self.ship, ids, lee)
        said = change.begin(lateen_change_s_per_m())
        if said:
            self.lateen_change = change
            self.note(said)

    def _settee_at_box(self) -> tuple[SetteeChange, str, str]:
        """The settees lowered at the box, the side each is to be hoisted on, and the line said
        then (package 75; Ext §5.4's untried manoeuvres): box-hauling and wearing short round go
        round by the stern, so every one set comes down as the mainsail is hauled up and is
        hoisted on the new tack's lee, the old weather side, once she is coming to with the
        wind past the stern, as in wearing (D46(d) rule 4). Left set, it went round by the
        stern drawing and was left against its mast with no word said (B3.3's run)."""
        side = "starboard" if self.sign > 0 else "larboard"
        return SetteeChange(self.ship), side, SETTEE_WORE_WORDS

    def _settee_at_come_to(self) -> None:
        """The wind aft and she comes to (package 75): a settee lowered at the box is hoisted
        from now, once its time is done. If her head went round by the bow on the sternboard
        the wind never passed her stern, and its line does not say it did (B3.3's review)."""
        change = self.settee_change
        if change is not None and not change.done and self.by_the_bow:
            change.hoisted_words = SETTEE_DIPPED_WORDS

    def holds(self) -> set[str]:
        held = {self.ship.name} | {y.id for y in self.head + self.after}
        held |= {s.id for s in _after_sail(self.ship)}
        held |= self._hold_settees()  # from the order (package 75, the lead's (3)(iii))
        change = self.settee_change
        if change is not None and not change.done:
            held |= set(change.ids)
        lateens = self.lateen_change
        if lateens is not None and not lateens.done:
            held |= set(lateens.ids)  # package 90, A1b
        return held

    def lateen_way(self) -> float | None:
        return float(self.way_before)  # by the wind before the helm, as `advance` is given it

    def check(self, words: dict[str, Any]) -> str | None:
        if not self.head:
            # left as it is, "head" said to the five boats of one mast too: the refusal is
            # also the rejected order's event's data (its reason), which package 90, A2's
            # second pass holds the same (words only); for the lead. A ship of whole lateens is
            # told the order that fills her (nudge 181, `no_head_yards_words`)
            return no_head_yards_words(self.ship)
        if "hove_to" in self.ship.extra:
            return "She is hove to; fill away first, or wear."
        return None

    def begin(self, words: dict[str, Any]) -> None:
        dyn = self.ship.dyn
        self.sign = 1.0 if dyn.tack == "starboard" else -1.0
        helm = units.deg_to_rad(self.timing_value("helm_deg", 25.0))
        dyn.helm_mode = HelmMode.RUDDER
        dyn.steady = False
        if self.timing_value("luff_first", 1.0) > 0:
            dyn.target_rudder = self.sign * helm
            self.phase = "luff"
            # the braces of the yards to be braced abox, the action's head list, named by their
            # class as built (`class_word`: "the braces" on a vessel of one mast, package 90,
            # A2's second pass, "the lee head braces" before it; a brig's main braces with her
            # fore gone, her after braces: its sixth commit), and checked only where she works
            # them (`braces_worked`: a rig of head yards alone with no square sail set, the
            # smack under her plain sail, is given the helm's words alone)
            abox = told_of(self.ship, self.head)
            checked = (
                f"; checked the lee {class_word(self.ship, abox)}braces"
                if abox and braces_worked(self.ship)
                else ""
            )
            self.note(f"Ready about. Helm's a-lee{checked}.", "helm.order")
        else:
            dyn.target_rudder = -self.sign * helm
            self._box()

    def _box(self) -> None:
        """Up mainsail and spanker (as the sails lift, in box-hauling; at once, in
        wearing short round), square the after yards and brace the head yards abox."""
        self.phase = "box"
        self.hauled_up = _after_sail(self.ship)
        for sl in self.hauled_up:
            sl.state = SailState.IN_THE_GEAR
        up = ""
        if self.hauled_up:
            from freesail.evolutions.runner import part_name  # local import to avoid a cycle

            up = "Up " + " and ".join(part_name(self.ship, sl.id) for sl in self.hauled_up) + "! "
        # a settee, her mainsail, is lowered as the mainsail is hauled up, passed round, and
        # hoisted on its side (package 75; D1(a), rule 4: Ext §5.6; `_settee_at_box`)
        change, side, said = self._settee_at_box()
        if change.ids:
            self.settee_change = change
            lowered = change.lower()
            up = f"{lowered[0].upper()}{lowered[1:]}! {up}"
            change.change(side, self.timing_value("settee_dip_s", SETTEE_DIP_S), said)
        self._lateens_at_box()  # package 90, A1b
        targets = [-self.sign * y.brace_limit for y in self.head] + [0.0 for _ in self.after]
        self.swing = YardSwing(self.head + self.after, targets, self.timing_value("brace_s", 45.0))
        # the yards squared and the yards braced abox, the action's after and head lists, each
        # named by its class as built (`class_word`: "the yards" on a vessel of one mast,
        # package 90, A2's second pass, "Brace abox the head yards!" before it; a brig with her
        # fore gone braces her main yards abox, her after yards: its sixth commit)
        squared, abox = told_of(self.ship, self.after), told_of(self.ship, self.head)
        yards = f"{class_word(self.ship, abox)}yards"
        if squared:
            after = f"{class_word(self.ship, squared)}yards"
            text = f"Square away the {after}! Brace abox the {yards}!"
        elif abox and braces_worked(self.ship):
            text = f"Brace abox the {yards}!"
        else:
            # no square sail set to box her head off with (a rig of head yards alone): her
            # yards are swung abox bare, and the line says what is hauled up, or, with
            # nothing, the helm as she has it (package 90, A2's second pass, the checker's
            # finding 2: "Brace abox the yards!" before it; the words JUDGEMENT)
            alee = self.ship.dyn.target_rudder * self.sign > 0.0
            text = "" if up else ("Keep the helm a-lee." if alee else "Keep the helm up.")
        self.note((up + text).strip())

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        dyn = self.ship.dyn
        rel = wind_rel(self.ship, wind)
        ch = close_hauled_true_angle(self.ship)
        helm = units.deg_to_rad(self.timing_value("helm_deg", 25.0))
        max_step = units.deg_to_rad(self.timing_value("brace_rate_deg_s", 1.0)) * dt / factor
        if self.t > self.timing_value("box_timeout_s", 900.0):
            self._restore()
            self.fail("she would not come round")
            return
        if self.phase == "luff":
            stopped = dyn.u <= units.knots_to_ms(self.timing_value("stop_kn", 1.0))
            head_to_wind = abs(rel) <= POINT or self.sign * rel < 0
            if stopped or head_to_wind or self.t >= self.timing_value("luff_timeout_s", 120.0):
                self._box()
        if self.phase in ("box", "fall_off"):
            # sternway throws her head off with the helm a-lee; headway needs it up
            dyn.target_rudder = self.sign * helm if dyn.u < 0.0 else -self.sign * helm
            if dyn.u < 0.0:
                self.sternway = True
            elif self.sternway and not self.helm_shifted:
                self.helm_shifted = True
                self.note("She gathers headway. Shift the helm!", "helm.order")
            if self.settee_change is not None or settees(self.ship):
                # package 75: the wind on the new side forward of the beam is her head gone
                # through it by the bow; back on the old side, it has not
                if self.sign * rel < 0 and abs(rel) < math.pi / 2:
                    self.by_the_bow = True
                elif self.sign * rel >= 0:
                    self.by_the_bow = False
        if self.settee_change is not None:
            # hoisted on the new lee once its time is done and she is coming to, the wind past
            # the stern, with the mainsail and spanker set again (package 75): the wind on the
            # new side alone is no gate, for her head goes through it by the bow on the
            # sternboard in a light air (B3.3's review: 8 kn, seed 7)
            awa = full_and_by_apparent(self.ship, wind, self.way_before)
            hoist = self.phase == "come_to" and self.sign * rel < 0
            self.settee_change.advance(dt, factor, awa, may_hoist=hoist)
        if self.lateen_change is not None:  # package 90, A1b
            awa = full_and_by_apparent(self.ship, wind, self.way_before)
            self.lateen_change.advance(dt, factor, awa)
        if self.phase == "box":
            assert self.swing is not None
            if self.swing.advance(dt, factor):
                self.phase = "fall_off"
                self.note("Her head falls off.")
        elif self.phase == "fall_off":
            follow_wind(self.after, rel, ch, max_step)
            if abs(rel) > math.pi / 2:
                follow_wind(self.head, rel, ch, max_step)
            crossed = self.sign * rel < 0 and abs(rel) > math.pi / 2
            if crossed or abs(rel) >= units.deg_to_rad(165.0):
                self.phase = "come_to"
                words = self._restore()
                self._settee_at_come_to()  # package 75
                # the sheets shifted over to the new tack's lee side, the old weather side
                # (package 32e), the mainsail and spanker set again among them
                shift_sheets_over(
                    self.ship, "starboard" if self.sign > 0 else "larboard", wind, self.way_before
                )
                # the after yards braced up as she comes to, said only where the action braces
                # some up now (`told_of` its after list; the head yards follow the wind, unsaid),
                # named by their class as built (`class_word`; package 90, A2: the cutter, the
                # smack and the schooners box-hauled, worn short round or boxed off round by the
                # stern were told so before it; A2's second pass, its sixth commit, the lead's
                # nudge 40: a brig with her fore gone, her main yards in the action's head list,
                # has none braced up now, nor one with her main gone)
                up = told_of(self.ship, self.after)
                after = f"braced up the {class_word(self.ship, up)}yards; " if up else ""
                self.note(f"Wind aft; {after}shifted over the sheets.{words}")
                # package 90, A1b: the lateens' change begun with the wind aft
                self._lateens_at_come_to("starboard" if self.sign > 0 else "larboard")
        if self.phase == "come_to":
            self.new_course = units.wrap_2pi(wind.direction_from + self.sign * ch)
            dyn.helm_mode = HelmMode.HEADING
            dyn.target_heading = self.new_course
            dyn.steady = False
            sharp_up = -self.sign
            error = abs(units.wrap_pi(dyn.heading - self.new_course))
            steady = error <= units.deg_to_rad(self.timing_value("steady_deg", 5.0))
            after_done = move_toward(
                self.after, [sharp_up * y.brace_limit for y in self.after], max_step
            )
            if steady:
                head_done = move_toward(
                    self.head, [sharp_up * y.brace_limit for y in self.head], max_step
                )
            else:
                follow_wind(self.head, rel, ch, max_step)
                head_done = False
            settee_up = self.settee_change is None or self.settee_change.done  # package 75
            if self.lateen_change is not None and not self.lateen_change.done:
                settee_up = False  # a whole lateen not yet shifted (package 90, A1b)
            if steady and after_done and head_done and settee_up:
                self.finish()

    def _restore(self) -> str:
        """Set again the mainsail and spanker that were hauled up for the evolution;
        the words for the log ("Main tack and sheet! Haul out the spanker!")."""
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        words = []
        for sl in self.hauled_up:
            if sl.state is SailState.IN_THE_GEAR and _chain_standing(self.ship, sl):
                sl.state = SailState.SET
                name = part_name(self.ship, sl.id)
                if sl.cls == "square":
                    tack = name.replace("sail", "").replace("course", "").strip()
                    words.append(f"Board the {tack} tack and haul aft the sheet!")
                else:
                    words.append(f"Haul out the {name}!")
        self.hauled_up = []
        return (" " + " ".join(words)) if words else ""

    def remaining_s(self) -> float:
        return max(0.0, self.timing_value("box_estimate_s", 360.0) - self.t)

    def words(self) -> dict[str, Any]:
        old = "starboard" if self.sign > 0 else "larboard"
        new = "larboard" if self.sign > 0 else "starboard"
        # the end line's "braced sharp up", or "full and by" where she works no braces, as
        # the tack's and the wear's ends (package 90, A2's second pass, the checker's finding
        # 2: "braced sharp up" whatever she had set before it)
        worked = braces_worked(self.ship)
        return {
            "old_tack": old,
            "new_tack": new,
            "new_course": units.format_heading(self.new_course),
            "braced": "braced sharp up" if worked else "full and by",
        }


class BoxOffScript(BoxHaulScript):
    """Box her off (package 37p; Luce 1866, ch. XXV, Wind Baffling, 'To Box Off': "if she
    still comes to against the helm, ... Up mainsail and spanker! ... Brace abox the head
    yards! If the wind is not already on the port bow this will effect your object, by
    boxing her off; and when the after sails fill, let go and haul as in tacking").

    She has come to against the helm, or been taken aback, on the tack the wind is on: the
    mainsail and spanker are hauled up, the after yards squared and the head yards braced
    abox at once (box-hauling's `box` phase, no luffing first), and the helm put for the
    way she has, a-lee with sternway, up with headway (`BoxHaulScript`'s rule). The head
    yards aback press her head off to leeward; when she has fallen off `fill_off_deg`
    from the wind on the same tack, the after sails will take: "let go and haul", every
    yard braced sharp up for that tack (the after yards the sharper, spec 3b §2.2), the
    mainsail and spanker set again, and the helm keeps her full and by. If she goes round
    by the stern instead (the wind on the other bow already, Luce's next case), she comes
    to on the other tack as a box-haul ends. The helm full and by orders it itself after
    `BOX_OFF_AFTER_S` aback (`keep_full_and_by`).

    A settee (package 75; Ext §5.4's untried manoeuvres) whose yard hangs on the lee side of
    the tack she is boxed off on is left set, as B3.3's run from coming to found it. One on that
    tack's weather side, against its mast, as she is left when taken aback by a shift onto the
    other bow (the case `keep_full_and_by` and the captains box her off for), is lowered as the
    mainsail is hauled up, passed round, and hoisted on that tack's lee once its time is done
    and she has fallen off and the after sails take; she is boxed off when it is up. Left set,
    it stayed against its mast on the tack she was boxed off on with no word said (B3.3's
    review). Gone round by the stern instead, a settee is hoisted on the other tack's lee, as in
    box-hauling (`_settee_at_come_to`)."""

    def _settee_at_box(self) -> tuple[SetteeChange, str, str]:
        """Only a settee on the weather side of the tack she is on is changed (package 75):
        lowered at the box and hoisted on that tack's lee, the old lee side being the side the
        wind now blows on."""
        lee = _lee_name(self.sign)
        change = SetteeChange(self.ship)
        change.ids = [i for i in change.ids if self.ship.sails[i].lug_side not in (None, lee)]
        change.done = not change.ids
        return change, lee, SETTEE_DIPPED_WORDS

    def _settee_at_come_to(self) -> None:
        """Gone round by the stern instead (package 75): she comes to on the other tack, whose
        lee is the old weather side. A settee lowered at the box is hoisted there, once its time
        is done, the wind past the stern; one still set on that tack's weather side is changed
        round to it, as in wearing."""
        lee = "starboard" if self.sign > 0 else "larboard"
        said = SETTEE_DIPPED_WORDS if self.by_the_bow else SETTEE_WORE_WORDS
        change = self.settee_change
        if change is not None and not change.done:
            change.side, change.hoisted_words = lee, said
            return
        change = SetteeChange(self.ship)
        change.ids = [i for i in change.ids if self.ship.sails[i].lug_side not in (None, lee)]
        if not change.ids:
            return
        self.settee_change = change
        change.change(lee, self.timing_value("settee_dip_s", SETTEE_DIP_S), said)
        self.note(
            f"Dip the {change.names()}: lower the yard, pass it round abaft {change.masts()} "
            "and shift the tack to the weather bow."
        )

    def _lateens_at_box(self) -> None:
        """Only a whole lateen on the weather side of the tack she is boxed off on is shifted
        (package 90, A1b; Design-Package90-Engine.md §2.3a row 9, the settee's silent case): begun
        at the box, set on that tack's lee when its time is done, she boxed off when it is."""
        lee = _lee_name(self.sign)
        ids = [sl.id for sl in whole_lateens(self.ship) if sl.lug_side not in (None, lee)]
        if not ids:
            return
        change = LateenChange(self.ship, ids, lee)
        said = change.begin(lateen_change_s_per_m())
        if said:
            self.lateen_change = change
            self.note(said)

    def begin(self, words: dict[str, Any]) -> None:
        dyn = self.ship.dyn
        self.sign = 1.0 if dyn.tack == "starboard" else -1.0
        helm = units.deg_to_rad(self.timing_value("helm_deg", 25.0))
        dyn.helm_mode = HelmMode.RUDDER
        dyn.steady = False
        dyn.target_rudder = self.sign * helm if dyn.u < 0.0 else -self.sign * helm
        self._box()

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        if self.phase != "haul":
            rel = wind_rel(self.ship, wind)
            off = units.deg_to_rad(self.timing_value("fill_off_deg", 80.0))
            if self.phase == "fall_off" and self.sign * rel >= off:
                self._haul(factor)
                return
            super().tick(dt, wind, factor)
            return
        self.t += dt
        assert self.swing is not None
        swung = self.swing.advance(dt, factor)
        change = self.settee_change
        if change is not None:
            # a settee lowered at the box, hoisted on her lee once its time is done (package 75)
            change.advance(dt, factor, full_and_by_apparent(self.ship, wind, self.way_before))
        lateens = self.lateen_change
        if lateens is not None:  # a lateen shifted from the box (package 90, A1b)
            lateens.advance(dt, factor, full_and_by_apparent(self.ship, wind, self.way_before))
        if swung and (change is None or change.done) and (lateens is None or lateens.done):
            self.finish()

    def _haul(self, factor: float) -> None:
        """'Let go and haul!': every yard braced sharp up for her tack, the mainsail and
        spanker set again, and the helm keeps her full and by."""
        self.phase = "haul"
        ship = self.ship
        words = self._restore()
        head, after = self.head, self.after
        sharp = sharp_up_targets(ship, head, after)
        yards = head + after
        targets = [self.sign * sharp.get(y.id, y.brace_limit) for y in yards]
        self.swing = YardSwing(yards, targets, self.timing_value("brace_s", 45.0))
        dyn = ship.dyn
        dyn.helm_mode = HelmMode.FULL_AND_BY
        dyn.target_rudder = 0.0
        dyn.steady = False
        self.new_course = dyn.heading
        tack = _tack_name(self.sign)
        # her yards hauled and braced up in words only where she works her braces; else the
        # helm, kept full and by now (package 90, A2's second pass, the checker's finding 2;
        # the words JUDGEMENT)
        if braces_worked(ship):
            said = f"Her after sails take. Let go and haul! Brace up for the {tack} tack."
        else:
            said = "Her after sails take; keep her full and by."
        self.note(f"{said}{words}")

    def remaining_s(self) -> float:
        return max(0.0, self.timing_value("box_estimate_s", 240.0) - self.t)

    def words(self) -> dict[str, Any]:
        # the first line's braces, of the yards to be braced abox (the action's head list),
        # named by their class as built (`class_word`: "the braces" on a vessel of one mast,
        # package 90, A2's second pass, "the head braces" whatever her masts before it; a brig's
        # main braces with her fore gone, her after braces: its sixth commit), stood by only
        # where she works them, and the end line's "braced sharp up", or "trimmed" before its
        # "full and by" where she works none (the checker's finding 2)
        worked = braces_worked(self.ship)
        abox = told_of(self.ship, self.head)
        stand_by = f" Stand by the {class_word(self.ship, abox)}braces." if abox and worked else ""
        return {
            "tack": _tack_name(self.sign),
            "new_tack": _tack_name(self.sign),
            "stand_by": stand_by,
            "braced": "braced sharp up" if worked else "trimmed",
        }


# Taken aback full and by, the helm boxes her off itself after this long (package 37p;
# the brief's two minutes: long enough for a gust's heading to pass and for the shifted
# helm to pay her off with the sternway she gathers, `physics/hull.py`; short of the hour
# the captain's trials lay aback). Judgement.
BOX_OFF_AFTER_S = 120.0
# In irons (package 37p): going astern faster than this with her head in the wind, full
# and by; judgement, the sternway at which the keel's grip astern begins to act
# (`hull.STERNWAY_YAW_FROM_KN`), below which she is only losing her way.
IN_IRONS_KN = 1.0


# A ship filled away is watched for her way so long (`watch_filled_away`): JUDGEMENT, the
# minutes a ship braced full from lying to takes to gather way and steer, with room.
FILLED_WATCH_S = 600.0
# Way on her, knots through the water: the aback line's "way to lose" (`physics.hull`).
WAY_ON_KN = hull_params.WAY_ON_KN
# The mark of the watch in `ship.extra`: {"t": seconds since she was filled, "ahead": whether
# she had headway then, "tack": the tack she was filled on}; on a hull with a whole lateen set,
# also "furthest_off", her head's furthest off the wind since, and, while it is read whether she
# pays off by herself, "luffed" (`_cast_if_she_luffs`), and "cast" once her head is cast; such a
# hull is watched its ten minutes for a luff, past her headway gathered ("ahead" then) or lost
# ("lost", its line said once).
FILLED_WATCH = "filled_away_watch"


def watch_filled_away(ship: Ship, runner: Any, dt: float = 1.0) -> None:
    """Her way after she is filled away, said once (`FillAwayScript._watch_her_way`): braced
    full with no headway on her yet, "She gathers headway; filled away on the larboard tack."
    when she has it, or, ten minutes on and none, that she has not; filled away with way on
    her, a line if she then loses it and makes sternway, the wind's angle on her bow with it.
    Before, "Filled away ..." was said at the brace, with sternway on her or with way she lost
    again, and nothing after: the cutter, after `lie a-try` and `fill away` in a moderate
    breeze, went astern for an hour on that line. The watch ends, unsaid, when she heaves to
    or a whole-ship manoeuvre begins; it reads her way and says it, and touches nothing."""
    watch = ship.extra.get(FILLED_WATCH)
    if not isinstance(watch, dict):
        return
    if "hove_to" in ship.extra or any(
        not i.waiting and i.evo.id in HELM_MANOEUVRES and i.evo.id != "fill_away"
        for i in getattr(runner, "instances", [])
    ):
        ship.extra.pop(FILLED_WATCH, None)
        return
    watch["t"] = float(watch.get("t", 0.0)) + dt
    _cast_if_she_luffs(ship, runner, watch)  # a whole lateen hull's, where she will not pay off
    u_kn = units.ms_to_knots(ship.dyn.u)
    tack = str(watch.get("tack") or "")
    if not watch.get("ahead"):
        if u_kn >= WAY_ON_KN:
            if whole_lateens(ship) and not watch.get("cast"):
                # a whole lateen hull still watched for a luff, which can take her way again:
                # ended here, she gathered half a knot, lost it, came up into irons and was not
                # cast (her file by night in 20 kn; the lead's nudge 113's reader)
                watch["ahead"] = True
            else:
                ship.extra.pop(FILLED_WATCH, None)
            sign = 1.0 if tack == "starboard" else -1.0
            astray = lateen_astray(ship, sign) if all_lateen(ship) else None
            if astray is not None:
                # an all-lateen hull gathering way where she is not on her tack is not filled away
                # on it: said how she lies, and the order that fills her (the lead's nudge 159, item
                # 1; before, "She gathers headway; filled away on the larboard tack." on the
                # starboard); her watch goes on as before
                said = f"She gathers way, but {lateen_astray_words(ship, astray, way_said=False)}."
            else:
                said = f"She gathers headway; filled away on the {tack} tack."
            ship.note("notable", "ship.way", said)
        elif watch["t"] >= FILLED_WATCH_S:
            ship.extra.pop(FILLED_WATCH, None)
            sign = 1.0 if tack == "starboard" else -1.0
            astray = lateen_astray(ship, sign) if all_lateen(ship) else None
            none_yet = "Braced full ten minutes, she has gathered no headway"
            if astray is not None:
                # how she lies, and the order that fills her (nudge 159, item 1)
                said = f"{none_yet}; {lateen_astray_words(ship, astray)}."
            else:
                said = _no_way_words(ship, u_kn, none_yet)
            ship.note("notable", "ship.way", said)
        return
    if u_kn <= -WAY_ON_KN and not watch.get("lost"):
        watched = whole_lateens(ship) and not watch.get("cast")
        if watched:
            watch["lost"] = True  # said once, and a whole lateen hull watched still for a luff
        else:
            ship.extra.pop(FILLED_WATCH, None)
        sign = 1.0 if tack == "starboard" else -1.0
        astray = lateen_astray(ship, sign) if all_lateen(ship) else None
        if astray is not None:
            # nor is she said filled away with sternway on the other tack (the lead's nudge 159,
            # item 1: "Filled away, she has lost her way and makes sternway, under a knot, the
            # wind 88° on the starboard bow." on the starboard, filled for the larboard)
            said = f"Her way lost, {lateen_astray_words(ship, astray)}."
        else:
            said = _no_way_words(ship, u_kn, "Filled away, she has lost her way", watched)
        ship.note("notable", "ship.way", said)
    elif watch["t"] >= FILLED_WATCH_S:
        ship.extra.pop(FILLED_WATCH, None)


# A hull with a whole lateen set, filled away, that will not pay off by herself: her head cast by
# her watch (the lead's nudges 104 and 107; the tartane's report §18.4). Its state, set only on
# such a hull while she is cast: the tack's sign, each cast sail's trim to be given back by id,
# the seconds cast, the course her helm had, and her head's mark off the wind with the second it
# was made; gone when the cast ends, so every other pickle is as it was. Steerage way is a knot
# (JUDGEMENT): the lateen trimmed at the half knot luffed her again.
LATEEN_CAST = "lateen_cast"
CAST_WAY_KN = 1.0
CAST_GIVE_UP_S = 420.0
# She is not paying off by herself (JUDGEMENT): come up in the wind with less than steerage way,
# two minutes and she has not bettered her way by a twentieth of a knot. The tartane probe at her
# file's balance, by night, gathers way so by herself at 0.05 to 0.1 knots a minute and is under
# way at 484 s; her file lies 40 degrees off with steady sternway and never is.
CAST_GRACE_S = 120.0
CAST_GAIN_KN = 0.05


def _cast_sails(ship: Ship) -> tuple[list[Sail], list[Sail]]:
    """The sails a hull with a whole lateen set casts her head by: her head sails set, held to
    windward, and her aftermost whole lateen, eased, where a sail is set before it to draw her
    ahead. Both empty on a ship with no whole lateen set, as is every committed file but the two
    tartanes with theirs set."""
    lateens = whole_lateens(ship)
    if not lateens:
        return [], []

    def aft_x(sl: Sail) -> float:
        mast = ship.mast_of(sl)
        return float(getattr(mast, "x_m", 0.0) or 0.0)

    aftermost = min(lateens, key=aft_x)
    before = [
        sl
        for sl in ship.sails.values()
        if sl.is_set and sl is not aftermost and aft_x(sl) > aft_x(aftermost)
    ]
    return head_sails(ship), [aftermost] if before else []


def _cast_if_she_luffs(ship: Ship, runner: Any, watch: dict[str, Any]) -> None:
    """Filled away and watched (`watch_filled_away`), a hull with a whole lateen set has her head
    cast by her watch only where she is not paying off by herself (the lead's nudge 107,
    JUDGEMENT). She has come up a point or more toward the wind from the furthest off she has
    fallen since she was filled away (the fill away's own angle, `fill_off_deg`, at the least),
    nearer the wind than her close-hauled angle and with less than steerage way (`CAST_WAY_KN`).
    Then she is watched two minutes (`CAST_GRACE_S`), and each time she betters her way by a
    twentieth of a knot (`CAST_GAIN_KN`) she is gathering way and is watched afresh. That is her
    lateens luffing her as her helm cannot bear her away: her file by night lies 40 degrees off
    with steady sternway and is never under way. The tartane probe at her file's balance gathers
    way by herself and is let be. Cast at the fall-off whatever she did, as first built, the
    probes in light airs were full later than without it and ended no better; cast as soon as
    she came up, the probe at her balance was held aback while she was gathering way. Once a fill
    away, and not while work is in hand on the sails it casts by."""
    if watch.get("cast") or not whole_lateens(ship):
        return
    sign = 1.0 if watch.get("tack") == "starboard" else -1.0
    off = sign * units.wrap_pi(estimated_wind_from(ship) - ship.dyn.heading)
    furthest = max(float(watch.get("furthest_off", off)), off)
    watch["furthest_off"] = furthest
    u_kn = units.ms_to_knots(ship.dyn.u)
    if u_kn >= CAST_WAY_KN or off >= close_hauled_true_angle(ship):
        watch.pop("luffed", None)  # under way, or paid off to her angle: no cast wanted
        return
    seen = watch.get("luffed")
    if not isinstance(seen, dict):
        if off <= furthest - POINT:
            watch["luffed"] = {"t": watch["t"], "best": u_kn}  # come up: watched from now
        return
    if u_kn >= float(seen["best"]) + CAST_GAIN_KN:
        watch["luffed"] = {"t": watch["t"], "best": u_kn}  # gathering way by herself
        return
    if watch["t"] - float(seen["t"]) < CAST_GRACE_S:
        return
    jibs, eased = _cast_sails(ship)
    by = {sl.id for sl in jibs + eased}
    busy = any(not i.waiting and i.subject_id in by for i in getattr(runner, "instances", []))
    if not by or busy:
        return
    watch["cast"] = True  # once a fill away
    dyn = ship.dyn
    course = dyn.target_heading if dyn.helm_mode is HelmMode.HEADING else None
    ship.extra[LATEEN_CAST] = {
        "sign": sign,
        "sheets": {sl.id: sl.sheet_angle for sl in jibs + eased},
        "t": 0.0,
        "course": course,
        "mark": off,  # her head off the wind as she is cast, then each point further off
        "t_mark": 0.0,
    }
    sheets_to(ship, jibs, _tack_name(sign), None)
    ease_off_sheets(ship, eased, _lee_name(sign))
    dyn.steady = False
    held = []
    if jibs:
        held.append(f"{names_of_sails(ship, jibs)} sheet to windward")
    if eased:
        held.append(f"ease off {names_of_sails(ship, eased)} sheet")
    helm = "the helm a-lee" if dyn.u < 0.0 else "the helm up"
    ship.note(
        "notable",
        "helm.order",
        f"She comes up to the wind with no way on her; cast her head: {' and '.join(held)}; "
        f"{helm}.",
    )


def _give_back(ship: Ship, cast: dict[str, Any], sails: list[Sail]) -> None:
    """The cast's sails given back the trims they had as she began to cast."""
    lee = _lee_name(float(cast["sign"]))
    for sl in sails:
        if sl.is_set:
            yard_trim.set_sheet_angle(ship, sl, float(cast["sheets"][sl.id]), lee)
            sl.shivering = False
        del cast["sheets"][sl.id]


def _sail_mark(ship: Ship, sail: Sail) -> tuple[Any, ...]:
    """A sail's state, trim and every line of it and its yard, as an order finds them."""
    lines = list(ship.lines_of(sail))
    yard = ship.yard_of(sail)
    for ln in [ship.halyard_of(sail), *(ship.lines_of(yard) if yard is not None else [])]:
        if ln is not None and ln not in lines:
            lines.append(ln)
    return (
        sail.state,
        sail.sheet_angle,
        getattr(yard, "brace_angle", None),
        tuple((ln.id, ln.hauled, ln.state, ln.held_side) for ln in lines),
    )


def cast_holds(ship: Ship, sail_id: str) -> bool:
    """Whether her cast (`tend_lateen_cast`) holds this sail now."""
    cast = ship.extra.get(LATEEN_CAST)
    return isinstance(cast, dict) and sail_id in cast["sheets"]


def cast_marks(ship: Ship) -> dict[str, Any] | None:
    """Her helm, and each sail her cast holds as an order given in the cast finds it
    (`leave_off_for_an_order`); None where her head is not being cast."""
    cast = ship.extra.get(LATEEN_CAST)
    if not isinstance(cast, dict):
        return None
    dyn = ship.dyn
    return {
        "helm": (dyn.helm_mode, dyn.target_rudder, dyn.target_heading),
        "sails": {i: _sail_mark(ship, ship.sails[i]) for i in cast["sheets"] if i in ship.sails},
    }


def _sails_named(ship: Ship, ids: Iterable[str]) -> set[str]:
    """The sails an order's subjects are, or are lines of, or are the yards of."""
    out: set[str] = set()
    for pid in ids:
        part = ship.parts.get(pid)
        if part is not None and not isinstance(part, (Sail, Spar)):
            part = ship.parts.get(getattr(part, "of", None) or "")
        if isinstance(part, Spar):
            part = ship.sail_of(part)
        if isinstance(part, Sail):
            out.add(part.id)
    return out


def leave_off_for_an_order(
    ship: Ship, before: dict[str, Any] | None, helm: bool, named: Iterable[str] = ()
) -> str:
    """An order carried out while her head is cast (`cast_marks` read before it): where it took
    the helm (`helm`, or her helm changed) or worked a sail the cast holds (named among its
    subjects, `named`, or its trim, its lines or its yard changed), the cast is left off as a
    seaman leaves it off for an officer's order. The sails the order did not touch are given
    back the trims they had as she began to cast, her helm her course again unless the order
    took it, and what the order did stands. The reader's finding on 06b65dd: `steer west` was
    answered and the cast kept the helm; `haul aft the mizen sheet` was answered as done, and
    at 491 s the cast put the mizen back to its trim from before the cast. The words, said
    before the order's own answer: "Left off casting her head; the jib and the fore staysail as
    before she was cast." A sail the order worked is its as the order left it; where the cast
    had it aback and it is aback still, nobody is left to shift its weather sheet, and the
    words say so with the order that draws it (the lead's nudge 132, item 2: `ease the jib
    halyard` given in a cast left the jib aback for good, unsaid): "...; the jib is left aback,
    and 'let draw the jib' lets it draw." Empty, touching nothing, where the order touched
    neither, or the cast is gone (left off by the work the order began,
    `leave_off_lateen_cast`)."""
    cast = ship.extra.get(LATEEN_CAST)
    after = cast_marks(ship)
    if before is None or after is None or not isinstance(cast, dict):
        return ""
    ordered = {i for i, mark in before["sails"].items() if after["sails"].get(i) != mark}
    ordered |= _sails_named(ship, named) & set(cast["sheets"])
    helm = helm or after["helm"] != before["helm"]
    if not helm and not ordered:
        return ""
    for i in ordered:
        del cast["sheets"][i]  # the order's now, as it left it
    rest = [ship.sails[i] for i in list(cast["sheets"]) if i in ship.sails]
    given = [sl for sl in rest if sl.is_set]
    _give_back(ship, cast, rest)
    ship.extra.pop(LATEEN_CAST, None)
    if not helm and cast.get("course") is not None:
        ship.dyn.helm_mode = HelmMode.HEADING
        ship.dyn.target_heading = float(cast["course"])
        ship.dyn.target_rudder = 0.0
    words = ["Left off casting her head"]
    if given:
        words.append(f"{names_of_sails(ship, given)} as before she was cast")
    for i in ship.sails:
        sl = ship.sails[i]
        if i in ordered and sl.is_set and yard_trim.read_sheet(ship, sl).held_to_windward:
            name = names_of_sails(ship, [sl])
            words.append(f"{name} is left aback, and 'let draw {name}' lets it draw")
    return "; ".join(words) + "."


def leave_off_lateen_cast(ship: Ship, runner: Any) -> bool:
    """A cast (`tend_lateen_cast`) left off where she is hove to, or a whole-ship manoeuvre, or
    work on a sail it casts by, is in hand or given: each sail given back the trim it had as the
    cast began, her helm her course again, and said. Read before the runner ticks or begins any
    work (`Runner.step`), so that the new work finds her sheets and helm as the fill away left
    them and sets its own: read after, a `heave to` given in a cast had its foresail backed at
    its first step and then given back drawn, and a `trim sails` left her helm hard over (the
    lead's nudge 107, item 5). Read so as each piece of work begins (`Runner._begin`), and each
    tick for work given and waiting. False, touching nothing, where she is not cast."""
    cast = ship.extra.get(LATEEN_CAST)
    if not isinstance(cast, dict):
        return False
    instances = list(getattr(runner, "instances", []))
    if "hove_to" not in ship.extra and not any(
        i.evo.id in HELM_MANOEUVRES or i.subject_id in cast["sheets"] for i in instances
    ):
        return False
    _give_back(ship, cast, [ship.sails[i] for i in list(cast["sheets"]) if i in ship.sails])
    ship.extra.pop(LATEEN_CAST, None)
    if cast.get("course") is not None:
        ship.dyn.helm_mode = HelmMode.HEADING
        ship.dyn.target_heading = float(cast["course"])
        ship.dyn.target_rudder = 0.0
    ship.note(
        "routine", "helm.order", "Left off casting her head; her sheets as before she was cast."
    )
    return True


def tend_lateen_cast(ship: Ship, runner: Any, dt: float = 1.0) -> None:
    """Her head cast by her watch (`_cast_if_she_luffs`), each tick: her helm a-lee while she
    has sternway and up once she has headway; her jib let draw when her head is her close-hauled
    angle off the wind with way on her (`WAY_ON_KN`), or four points past it whatever her way; her
    lateen trimmed once the jib draws and she has steerage way; each given back the trim it had as
    she began, and said; then her helm her course again. Every road ends, in words true of why
    she stops, each sail given back as she lies and her helm her course, as a seaman leaves off
    a cast that does not answer: "She will not cast" where her head has not fallen off a point
    further in two minutes (`CAST_GRACE_S`) with her jib held, or her jib is held at
    `CAST_GIVE_UP_S`; "She has not gathered steerage way" where only the lateen is eased then
    (light airs: the probe at a balance of a metre in three knots, gathering way still). Hove to,
    a whole-ship manoeuvre or work on a sail it casts by given, the cast is left off
    (`leave_off_lateen_cast`)."""
    cast = ship.extra.get(LATEEN_CAST)
    if not isinstance(cast, dict) or leave_off_lateen_cast(ship, runner):
        return
    dyn = ship.dyn
    held = [ship.sails[i] for i in list(cast["sheets"]) if i in ship.sails]
    cast["t"] = float(cast["t"]) + dt
    sign = float(cast["sign"])
    jibs = [sl for sl in held if sl.cls == "jibheaded"]
    eased = [sl for sl in held if sl not in jibs]
    if jibs or dyn.u < 0.0:
        helm = units.deg_to_rad(20.0)
        dyn.helm_mode = HelmMode.RUDDER
        dyn.target_rudder = sign * helm if dyn.u < 0.0 else -sign * helm
    elif cast.get("course") is not None:
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = float(cast["course"])
    off = sign * units.wrap_pi(estimated_wind_from(ship) - dyn.heading)
    ch = close_hauled_true_angle(ship)
    u_kn = units.ms_to_knots(dyn.u)
    if off >= float(cast["mark"]) + POINT:
        cast["mark"], cast["t_mark"] = off, cast["t"]  # her head falling off: she casts
    # Two minutes and her head not fallen off a point further, she will not cast.
    stuck = bool(jibs) and cast["t"] - float(cast["t_mark"]) >= CAST_GRACE_S
    late = cast["t"] >= CAST_GIVE_UP_S or stuck
    cast_off = off >= ch + 4.0 * POINT or (off >= ch and u_kn >= WAY_ON_KN)
    steerage = off >= ch and u_kn >= CAST_WAY_KN
    if late:
        given = held
    else:
        given = list(jibs) if cast_off else []
        if eased and steerage and (cast_off or not jibs):
            given += eased  # the lateen trimmed once her jib draws, with steerage way on her
    if not given:
        return
    _give_back(ship, cast, given)
    drawn = [sl for sl in given if sl.cls == "jibheaded" and sl.is_set]
    trimmed = [sl for sl in given if sl.cls != "jibheaded" and sl.is_set]
    said = []
    if drawn:
        said.append(f"draw {names_of_sails(ship, drawn)}")
    if trimmed:
        said.append(f"trim {names_of_sails(ship, trimmed)}")
    if late and drawn:
        how = "She will not cast"
    elif late:
        how = "She has not gathered steerage way"
    elif drawn:
        how = "She has cast"
    else:
        how = "She has way on her"
    tail = " as she lies" if late else ""
    ship.note(
        "notable",
        "helm.order",
        f"{how}; {' and '.join(said)}{tail}." if said else f"{how}.",
    )
    if cast["sheets"]:
        return
    ship.extra.pop(LATEEN_CAST, None)
    if cast.get("course") is not None:
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = float(cast["course"])
        dyn.target_rudder = 0.0


# The order that gives way to a ship filled away with none (`_no_way_words`; fault 80, the trunk's
# note at b37b133a: "Braced full ten minutes, she has gathered no headway and lies without way"
# named no order, and `fill away` again was refused, "She is not hove to."). The lead's nudges 185
# and 186: the order named must serve when it is given, tried in the state the line is said in,
# and where none is known to serve the line names none (`docs/dev/TuningNotes.md`, fault 80, and
# `tests/test_anchor_words.py`, which tries it in 8, 15, 25 and 35 kn):
# - a hull with a whole lateen whose watch is still watching her for a luff, or is casting her
#   head (`_cast_if_she_luffs`), is told so and no order: the trader tartane on her road in 25 kn
#   by night, told `trim sails` (as an all-lateen hull was), had her cast left off by it and lay 28
#   to 44 degrees off with sternway 600 and 1,500 s on, where left alone her cast filled her, full
#   and by at 4.5 to 8.1 knots in each of the six states her line was said in;
# - an all-lateen hull whose watch is done (ten minutes braced full and no headway): `trim sails`,
#   which had the tartane and the guarda-costa full and by in each of the five states so measured;
# - a ship short of plain sail in less than a strong breeze (`NO_WAY_PLAIN_SAIL_KN`): `set plain
#   sail`, which had the 64, the 74 and the corvette full and by in 8 and 15 kn at 2.3 to 5.6
#   knots, where `trim sails`, `wear ship` and `box her off` left each without way. In a strong
#   breeze and more no order is named: plain sail is more than a ship carries by the wind there,
#   whatever way it gave in the harness, and no order served each ship: after it the 74 in 25 kn
#   lay 26 to 30 degrees off with sternway (the lead's reader), and the frigate on the station
#   gale day (seed 4, 42 kn) made two and a half knots of sternway; `trim sails`, `wear ship` and
#   `box her off` each left one or more of them without way;
# - a fore-and-after (fewer than two masts with yards, `_masts_with_yards`, and no whole lateen),
#   short of plain sail: `set plain sail` to a gale (`NO_WAY_FORE_AND_AFT_KN`), and none over it
#   (fault 94, the lead's nudges 196 and 221: the 22-knot line is right for a square-rigged ship
#   and took the order from a fore-and-after it serves: the cutter in 24 and 25 kn was told
#   nothing and lay with a knot and a half of sternway, where `set plain sail` had her full and by
#   at 8.4 kn). Measured in the harness by day and by night, the wind 23, 25, 30 and 35 kn, and
#   by day 38, 40 and 45: it had the cutter, both schooners and the hermaphrodite brig full and
#   by in every one, 67.5 degrees off at 8.0 to 10.9 knots and nothing aback 600 and 1,500 s on,
#   where `trim sails` and `wear ship` never served the cutter and `box her off` failed her in 35
#   kn and failed the schooners and the hermaphrodite in some of 23 and 25; the smack and the
#   lugger lay so in none. The gale is the figure because over it the line would name an order
#   the game itself doubts (no master makes plain sail in a gale), and because her heel under it
#   there nears her beam ends: in 35 kn the cutter heeled 32 degrees, the schooners 38.7 and the
#   hermaphrodite 26; in 38 kn the schooners 43 and in 40 kn the cutter 39, the beam ends being
#   40 (`physics.hull.BEAM_ENDS_HEEL`). A hull with a whole lateen keeps the strong breeze's line
#   (not measured past it; the polacre's square main is her one mast with yards);
# - any other ship, none (no committed hull lay so in the harness with her plain sail all set).
NO_WAY_SET_PLAIN_SAIL = "'Set plain sail' gives her way"
NO_WAY_TRIM = "'Trim sails' fills her and gives her way"
NO_WAY_CAST_COMING = "if she comes up to the wind, her watch casts her head"
NO_WAY_CASTING = "her watch is casting her head"
# Beaufort's strong breeze, as `navigation.LATEEN_TACK_KN`: a ship by the wind has her topgallants
# in, and plain sail is more than she carries (JUDGEMENT on the figure; the mean true wind).
NO_WAY_PLAIN_SAIL_KN = 22.0
# A fore-and-after's line (fault 94): the gale of the hand's doubt (`world.orders.HAND_GALE_KN`,
# force 8: "no master makes plain sail in it"), the order named in a wind not over it.
NO_WAY_FORE_AND_AFT_KN = 34.0


def no_way_out(ship: Ship, cast_coming: bool = False) -> str | None:
    """What gives way to a ship filled away and lying without it (by the measure under
    `NO_WAY_SET_PLAIN_SAIL`), or None where no order is known to: her watch's cast, in hand or
    to come where her watch still watches her for a luff (`cast_coming`), said and no order named;
    an all-lateen hull's `trim sails` (`all_lateen`); `set plain sail` where her plain sail is not
    all set and the mean true wind is under `NO_WAY_PLAIN_SAIL_KN`, or on a fore-and-after with no
    whole lateen is not over `NO_WAY_FORE_AND_AFT_KN` (fault 94: the line by her rig)."""
    from freesail.orders.navigation import mean_true_wind_kn  # no cycle at load

    if LATEEN_CAST in ship.extra:
        return NO_WAY_CASTING
    if cast_coming:
        return NO_WAY_CAST_COMING
    unset = [
        sl
        for sid in ship.groups.get("plain sail", ())
        for sl in [ship.sails.get(sid)]
        if sl is not None
        and sl.state is not SailState.UNBENT
        and not sl.wrecked
        and sl.state not in STANDING_STATES
    ]
    if unset:
        kn = mean_true_wind_kn(ship)
        if kn is None:
            return None
        # her rig as built (`masts_with_yards_as_built`): a square-rigged ship with her fore yards
        # shot away is no fore-and-after here (the reader's finding 4 on the words' hash; the
        # lead's nudge 287, measured before the mend, fault 94's harness by day, 600 s after the
        # order: the brig with every fore yard shot away was told `set plain sail` in 23, 25 and 34
        # kn and had 0.95, 1.25 and 1.79 kn of sternway after it; the frigate with her fore and
        # mizzen yards shot away was told it in 23 to 34 kn and had 0.68 kn of sternway in 23 and
        # 0.28 kn of headway in 30, 7.5 kn in 25 and 34). Before fault 94 she was told nothing
        # over `NO_WAY_PLAIN_SAIL_KN`, and is again.
        if len(masts_with_yards_as_built(ship)) < 2 and not has_whole_lateen(ship):
            return NO_WAY_SET_PLAIN_SAIL if kn <= NO_WAY_FORE_AND_AFT_KN else None
        return NO_WAY_SET_PLAIN_SAIL if kn < NO_WAY_PLAIN_SAIL_KN else None
    if all_lateen(ship):
        return NO_WAY_TRIM
    return None


def _no_way_words(ship: Ship, u_kn: float, what: str, cast_coming: bool = False) -> str:
    """'Filled away, she has lost her way and makes a knot of sternway, the wind 39° on the
    larboard bow. 'Set plain sail' gives her way.' The order named is the one known to give her
    way, and none where none is (`no_way_out`; fault 80: before, none was named); her watch's cast
    is said in its place."""
    from freesail.crew.model import number_words  # local import: the words' one home

    rel = units.wrap_pi(estimated_wind_from(ship) - ship.dyn.heading)
    side = "starboard" if rel >= 0 else "larboard"
    deg = int(round(abs(units.rad_to_deg(rel))))
    if u_kn <= -WAY_ON_KN:
        knots = int(round(-u_kn))
        if -u_kn < 1.0:
            way = "sternway, under a knot"  # said as it is under a knot (0.54 was "a knot")
        elif knots == 1:
            way = "a knot of sternway"
        else:
            way = f"{number_words(knots)} knots of sternway"
        doing = f"makes {way}"
    else:
        doing = "lies without way"
    said = f"{what} and {doing}, the wind {deg}° on the {side} bow"
    return f"{with_the_way_out(said, no_way_out(ship, cast_coming))}."


def with_the_way_out(said: str, out: str | None) -> str:
    """The one join of a line and what gives her way (`no_way_out`, or the order a wear given up
    at her limit names, `wear_come_round_words`): her watch's cast, which is no order, after a
    semicolon ("...; her watch is casting her head"), an order as a sentence of its own ("...
    'Set plain sail' gives her way"), nothing where none is known. The lead's nudge 250, item 3:
    the wear's line joined each with a full stop, "... sternway. her watch is casting her head"."""
    if not out:
        return said
    if out in (NO_WAY_CAST_COMING, NO_WAY_CASTING):
        return f"{said}; {out}"
    return f"{said}. {out}"


def keep_full_and_by(ship: Ship, runner: Any, dt: float = 1.0) -> None:
    """Once a tick, from the runner: the helmsman keeping her full and by who finds her
    aback `BOX_OFF_AFTER_S` together (`physics.hull`'s count of her net thrust astern with
    her sails pressed), or in irons as long (her head in the wind, her sails shaking and
    not pressed, going astern faster than `IN_IRONS_KN`: the lee-shore trial's last hours,
    an hour and more at a knot and a half astern with the helm hard over), with no
    manoeuvre in hand, not lying to and free of the anchor and the ground, has her boxed
    off (`BoxOffScript`), once an episode, with a line that says why."""
    dyn = ship.dyn
    st = ship.extra.get("hull")
    if dyn.helm_mode is not HelmMode.FULL_AND_BY:
        if st is not None and st.extra.pop("hauled_for_helm", None):
            _let_go_the_haul(ship, runner)  # she is given a course: her sheets are not wanted in
        if st is not None and dyn.u >= 0.0 and "boxed_off" in st.extra:
            # told what serves, a ship with no head yards wears and is on a course: she has way on
            # her, and the episode is over. Kept, the flag held her line back for good (the
            # independent reader of X-9: the xebec astern again 25 minutes on, and told nothing)
            if not head_and_after_yards(ship)[0]:
                st.extra.pop("boxed_off")
        if (
            st is not None
            and dyn.helm_mode is HelmMode.HEADING
            and (dyn.u < 0.0 or "astern_s" in st.extra or "told_astern" in st.extra)
        ):
            _tell_her_astern(ship, runner, st.extra, dt)
        return
    if st is None:
        return
    aback = float(getattr(st, "seconds_aback", 0.0))
    memo = st.extra
    _brace_up_for_the_helm(ship, runner, memo)
    _haul_lateens_in_for_the_helm(ship, runner, memo)
    if dyn.u < -units.knots_to_ms(IN_IRONS_KN):
        memo["in_irons_s"] = float(memo.get("in_irons_s", 0.0)) + dt
    else:
        memo.pop("in_irons_s", None)
    irons = float(memo.get("in_irons_s", 0.0))
    if dyn.u < 0.0 or "astern_s" in memo or "told_astern" in memo:
        _tell_her_astern(ship, runner, memo, dt, watched=max(aback, irons) > 0.0)
    if aback <= 0.0 and irons <= 0.0:
        memo.pop("boxed_off", None)
        return
    if max(aback, irons) < BOX_OFF_AFTER_S or memo.get("boxed_off"):
        return
    if "hove_to" in ship.extra or ship.extra.get("aground") or steered_anywhere(ship):
        return
    tackle = ship.extra.get("ground_tackle")
    if tackle is not None and any(a.down for a in tackle.anchors):
        return
    for inst in getattr(runner, "instances", None) or ():
        if inst.evo.id in HELM_MANOEUVRES or inst.evo.id == "box_off":
            return
    memo["boxed_off"] = True
    why = "aback" if aback >= BOX_OFF_AFTER_S else "in irons, going astern,"
    if not head_and_after_yards(ship)[0]:
        # she has no head yards to brace abox, and is told what serves her instead (package 90,
        # the lead's nudge 306); before, "box her off!" and at once "Could not box her off: She
        # has no head yards to brace abox."
        ship.note(
            "notable",
            "helm.box_off",
            f"Two minutes {why} and she has not paid off{out_of_irons(ship)}.",
            ship.name,
            {"seconds_aback": round(aback), "seconds_in_irons": round(irons)},
        )
        return
    ship.note(
        "notable",
        "helm.box_off",
        f"Two minutes {why} and she will not pay off: box her off!",
        ship.name,
        {"seconds_aback": round(aback), "seconds_in_irons": round(irons)},
    )
    try:
        runner.start(ship, "box_off", "ship", {})
    except OrderError as e:
        ship.note("notable", "evolution.failed", f"Could not box her off: {e}", ship.name)


# A ship is told she lies going astern from this much sternway (carried faults 188, 209 and 214:
# the tartanes lay so at 0.7 to 1.6 kn, the polacres at 0.7 to 1.0, JUDGEMENT on the half)
LIES_ASTERN_KN = 0.5


CLOSE_HAULED_FILLS_HER = ": 'trim for close hauled' and then 'full and by' fill her"
# The same two orders where they serve on some roads and not on others, and are not promised: a
# fore-and-after with yards on her foremost mast alone (`_serves_her_astern`).
CLOSE_HAULED_MAY_FILL_HER = (
    ": 'trim for close hauled' and then 'full and by' may fill her, but are not sure to"
)

# A tartane's jib is eased as it was set, and not trimmed to the wind, with its sheet so far off her
# keel (degrees). Read at the second she is told, 49 roads in 22 to 37 knots: 58 to 60 on
# every one of the 22 in 27 knots and more caught as she made sail, 27 to 52 on the 13 with her
# sails trimmed and the wind come ahead (docs/dev/TuningNotes.md, X-9). JUDGEMENT between the two.
# With the wind abaft her beam a jib so far off is trimmed: on three roads in 27 knots, the wind
# come ahead, she lay so, 113 to 115 degrees off; `wear ship` served on all, `trim sails` on none.
JIB_EASED_DEG = 55.0


def _serves_her_astern(ship: Ship) -> str:
    """The order that serves a ship lying astern, for the end of the line that says so
    (`_tell_her_astern`); empty where none is named. Measured from two minutes astern
    (docs/dev/TuningNotes.md, X-9), by how she is kept and what bears her head off:

    - no whole lateen, on a course: `box her off`, with a square sail set on a head yard to brace
      abox; `wear ship` left the hermaphrodite brig and the corvette astern. With none set yet
      (the schooners under their gaff sails, the topsail loosed) it served none, and left alone
      they filled as it went up. A fore-and-after with yards on her foremost mast alone (the
      schooners, the cutter) is boxed off as her sails go up; caught with no work on them in hand,
      the wind come ahead, `trim for close hauled` and `full and by` served on 123 roads of 140
      and `box her off` on 96. In 6 to 10 knots they served on 75 of 97 and `box her off` on 66,
      and no order tried was sure, so they are named as orders that may fill her;
    - whole lateens and a yard to throw her head off (the tartanes' topsail, the polacres), on a
      course: `wear ship`, and so by her rig with every lateen in and a square sail set, where the
      polacres made a knot and a half by it on 63 roads of 64 and by `box her off` on 40; the
      tartanes with their jib's sheet still eased as they made sail
      (`JIB_EASED_DEG`), `trim sails`. With her plain sail trimmed and the wind come ahead `wear
      ship` served them on 13 roads of 13 and `trim sails` on 9; caught making sail in 27 and 32
      knots, on 7 of 17 and on all;
    - lateens alone, the xebecs, on a course: `trim for close hauled` and then `full and by`.
      `wear ship` did not fill them, nor `trim sails` alone keep them full. Short of the sails
      that bear her off, `out_of_irons` has what must come in first;
    - whole lateens kept full and by: the all-lateen hull by `out_of_irons`, the other `trim
      sails` (carried fault 209), since a wear does not bring her round from there."""
    full_and_by = ship.dyn.helm_mode is HelmMode.FULL_AND_BY
    head = {y.id for y in head_and_after_yards(ship)[0]}
    if not whole_lateens(ship):
        boxes = any(
            sl.cls == "square" and sl.is_set and sl.roles.get("yard") in head
            for sl in ship.sails.values()
        )
        if not boxes or full_and_by:
            return ""
        if has_whole_lateen(ship):
            return WEAR_FILLS_HER
        runner = ship.extra.get("evolutions")
        at_sails = any(i.subject_id in ship.sails for i in getattr(runner, "instances", None) or ())
        if at_sails or head_and_after_yards(ship)[1]:
            return ": 'box her off' fills her"
        return CLOSE_HAULED_MAY_FILL_HER
    if not all_lateen(ship):
        return ": 'trim sails' fills her" if full_and_by else WEAR_FILLS_HER
    out = out_of_irons(ship)
    if full_and_by or out != WEAR_FILLS_HER:
        return out
    if head:
        jibs = [ship.sails[sid] for sid in ship.groups.get("jibs") or () if sid in ship.sails]
        eased = not _wind_abaft_the_beam(ship) and any(
            sl.is_set and math.degrees(yard_trim.read_sheet(ship, sl).angle) >= JIB_EASED_DEG
            for sl in jibs
        )
        return ": 'trim sails' fills her" if eased else WEAR_FILLS_HER
    return CLOSE_HAULED_FILLS_HER


def _tell_her_astern(
    ship: Ship, runner: Any, memo: dict[str, Any], dt: float, watched: bool = False
) -> None:
    """A ship gone astern `BOX_OFF_AFTER_S` together with no manoeuvre in hand, not lying to and
    free of the anchor and the ground, is told so once an episode, and the order that serves her
    (`_serves_her_astern`). Words alone: it stops, starts and delays nothing of the watch's
    (`keep_full_and_by`), which counts a ship full and by from a knot astern or her sails
    pressed: while it counts (`watched`) its own line or its boxing off is to come, and once come
    stands for this one.

    The ships of whole lateens (carried fault 188: the tartanes, taken aback as their plain sail
    went up on a course, lay so for good, and nothing named an order) are told with no work in hand
    on their sails, which changes what serves. The square-rigged (carried fault 214: the bilander
    and the brig, caught the same way) are told with their sails still going up, since that is the
    work of half an hour and more and `box her off` serves in the midst of it."""
    if ship.dyn.u >= 0.0:
        memo.pop("astern_s", None)
        memo.pop("told_astern", None)
        return
    tackle = ship.extra.get("ground_tackle")
    lateens = bool(whole_lateens(ship))
    at_work = any(
        i.evo.id in HELM_MANOEUVRES
        or i.evo.id in ("brace", "trim_sails")
        or (lateens and i.subject_id in ship.sails)
        for i in getattr(runner, "instances", None) or ()
    )
    if (
        at_work
        or "hove_to" in ship.extra
        or ship.extra.get("aground")
        or (tackle is not None and any(a.down for a in tackle.anchors))
        or helm_lost(ship)  # every order named works the helm, and is refused; the hit said so
        or not (serves := _serves_her_astern(ship))
    ):
        memo.pop("astern_s", None)
        return
    memo["astern_s"] = float(memo.get("astern_s", 0.0)) + dt
    if memo["astern_s"] < BOX_OFF_AFTER_S or watched:
        return
    if ship.dyn.u > -units.knots_to_ms(LIES_ASTERN_KN):
        return
    if memo.get("told_astern") or memo.get("boxed_off"):
        return
    memo["told_astern"] = True
    ship.note(
        "notable",
        "helm.box_off",
        f"Two minutes going astern and she has not paid off{serves}.",
        ship.name,
        {"seconds_astern": round(memo["astern_s"])},
    )


# The yards stand braced for a wind this much abaft the helmsman's widest full and by
# (`hull.FULL_AND_BY_MOST`) before the watch braces up for him: a point (package 45).
BRACE_FOR_HELM_RAD = POINT


def _brace_up_for_the_helm(ship: Ship, runner: Any, memo: dict[str, Any]) -> None:
    """Full and by with the yards braced for another wind (package 45; the frigate off
    Falmouth, boxed off after a gust, her yards then trimmed for the quartering wind
    she had paid off to: the helm hard over at a knot and a half for an hour, the sails
    at their luff and no way to come up with; the gale trial's frigate the same with her
    yards square after running): the sails' mean luff as braced lies more than a point
    abaft the helmsman's widest angle, so the watch braces sharp up for him, once an
    episode, with no manoeuvre or bracing in hand, not lying to, free of the anchor and
    the ground; the trim at steady then finds the period's angles. Luce 1884 ch. XXIV:
    "By the wind" is the yards braced up as well as the helm."""
    from freesail.physics.hull import FULL_AND_BY_MARGIN, FULL_AND_BY_MOST

    luff = ship.extra.get("luff_angle")
    if not isinstance(luff, int | float):
        return
    if float(luff) + FULL_AND_BY_MARGIN <= FULL_AND_BY_MOST + BRACE_FOR_HELM_RAD:
        memo.pop("braced_for_helm", None)
        return
    if memo.get("braced_for_helm"):
        return
    if "hove_to" in ship.extra or ship.extra.get("aground"):
        return
    tackle = ship.extra.get("ground_tackle")
    if tackle is not None and any(a.down for a in tackle.anchors):
        return
    if not any(sl.is_set and sl.cls == "square" for sl in ship.sails.values()):
        return
    for inst in getattr(runner, "instances", None) or ():
        if inst.evo.id in HELM_MANOEUVRES or inst.evo.id in ("box_off", "brace", "trim_sails"):
            return
    memo["braced_for_helm"] = True
    from freesail import orders

    try:
        _, text, _ = orders.handle(ship, "brace sharp up")
    except OrderError as e:
        ship.note("notable", "evolution.failed", f"Could not brace up for the helm: {e}", ship.name)
        return
    ship.note(
        "notable",
        "helm.brace_up",
        "The yards stand braced for a wind abaft the beam and she is kept full and by: brace "
        f"up for the helm. {text}",
        ship.name,
        {"luff_deg": round(math.degrees(float(luff)), 1)},
    )


# A sheet of a ship with whole lateens set stands eased this much beyond its trim for her
# close-hauled point before the watch hauls it in for the helm kept full and by (package 90, X-9):
# two degrees, twice the trim's own tolerance (`orders.verbs.SHEET_TRIM_TOLERANCE`). JUDGEMENT.
HAUL_FOR_HELM_RAD = units.deg_to_rad(2.0)


# A sheet's trim that is the watch's own haul for the helm (`orders.verbs.haul_in_for_the_helm`)
FOR_THE_HELM = "for_the_helm"


def _let_go_the_haul(ship: Ship, runner: Any) -> None:
    """The watch's own haul for the helm given up, the sheets left as far in as they are."""
    hauls = [i for i in runner.instances if i.params.get(FOR_THE_HELM)]
    if hauls:
        runner.belay(ship, hauls)


def kept_by_her_lateens(ship: Ship) -> bool:
    """Kept full and by with whole lateens set and no square sail's mark for the helmsman
    (`helm_mark`: the polacre's): her sheets are then trimmed for her own close-hauled point, by
    the watch and by `trim sails` alike (package 90, X-9)."""
    return (
        ship.dyn.helm_mode is HelmMode.FULL_AND_BY
        and not isinstance(ship.extra.get("helm_mark"), int | float)
        and bool(whole_lateens_set(ship))
    )


def hauled_for_the_helm(ship: Ship) -> bool:
    """Whether she is kept full and by with the watch minding her lateens' sheets for it
    (`_haul_lateens_in_for_the_helm`), as she was when an order found her."""
    hull = ship.extra.get("hull")
    return hull is not None and "hauled_for_helm" in hull.extra


def _haul_lateens_in_for_the_helm(ship: Ship, runner: Any, memo: dict[str, Any]) -> None:
    """Full and by, a ship with whole lateens set, her sheets eased for a wider wind (package 90,
    X-9; carried fault 160). The helmsman keeps her at her sails' luff and its margin
    (`physics.hull`'s `full_and_by_angle`), and a lateen's luff is its sheet's angle and its
    cloth's, so that a sheet eased for a reach keeps her off the wind: the owner found the xebec
    "barely close hauled, if at all", and off a broad reach she was kept at 95 to 114 degrees and
    missed stays from there. The watch hauls in each sheet so eased to its trim for her
    close-hauled point by her own canvas, at the way she has (`orders.verbs.haul_in_for_the_helm`),
    as it braces a square rig's yards up for him (`_brace_up_for_the_helm`), with no manoeuvre in
    hand and no work on that sail, not lying to, free of the anchor and the ground.

    Every fore-and-aft sail set is hauled, her jib with her lateens: with the lateens alone in, the
    tartane's jib left eased, her after canvas drove her up into the wind off a broad reach and she
    lay at 35 degrees with a knot of way. Her trim for the point comes in as she gathers way, and
    she is hauled again as it does: hauled once, for the knot of way she had as she came round, the
    xebec lay at 83 degrees. Short of a sail of her plain sail she is a six-point ship again
    (`carries_her_plain_sail`), and the watch eases what it had hauled.

    Said once for each time she is put full and by. A rig whose helmsman takes his mark from a
    square sail (`helm_mark`: the polacre's) is left to that mark. JUDGEMENT; the measure is in
    docs/dev/TuningNotes.md, "X-9".

    It is the watch's tending and gives way: to any order that waits, to a course given her, and to
    a sheet other hands have eased since she was put full and by, or short of a sail hauled flat
    (the watch had let it out again within the second), which is left where they put it until they
    haul it in, or let it out, again (`memo["left"]`, each sheet as the watch last saw it;
    `memo["others"]`, those left alone, with any the hands cannot trim)."""
    if not kept_by_her_lateens(ship):
        return
    if "hove_to" in ship.extra or ship.extra.get("aground"):
        return
    tackle = ship.extra.get("ground_tackle")
    if tackle is not None and any(a.down for a in tackle.anchors):
        return
    in_now = memo.get("hauled_for_helm")
    if in_now is not None:
        # a sheet is remembered while its sail stands: one set again is hauled by her hands for the
        # wind she has, and was taken for a sheet they had eased, and left (package 90, A8)
        for sail in ship.sails.values():
            if not sail.is_set and sail.id in in_now["left"]:
                del in_now["left"][sail.id]
                in_now["others"] = [sid for sid in in_now["others"] if sid != sail.id]
    foremost_off = lateens_alone(ship) and not _foremost_lateen_stands(ship)
    waits = any(
        i.waiting
        and not i.params.get(FOR_THE_HELM)
        and not (
            i.evo.id == SHIFT_SAIL and isinstance(i.subject, Sail) and is_whole_lateen(i.subject)
        )
        for i in runner.instances
    )
    if waits and not foremost_off:
        # an order waits: the watch's own tending gives way to it (carried fault 108's kind), and
        # is taken up again when nothing does. Before, `tack ship` given as the xebec was hauled
        # in waited two minutes and a half behind it. Not for a lateen's shift waiting its turn
        # behind another's (`ShiftScript.holds`; package 90, A8), which may be for most of an hour:
        # her sheets not eased for the sail that is off her, she came up and went astern. And while
        # her foremost is off her they are eased whatever waits: it is one hand at the pin
        _let_go_the_haul(ship, runner)
        return
    from freesail.orders import verbs  # local import: the orders read the scripts

    kept = memo.setdefault("hauled_for_helm", {"said": False, "left": {}, "others": []})
    left, others = kept["left"], kept["others"]
    sheets = verbs.sheets_for_the_helm(ship)
    own = {i.subject_id for i in runner.instances if i.params.get(FOR_THE_HELM)}
    short = not carries_her_plain_sail(ship)
    for sail, angle, wanted in sheets:
        last = left.get(sail.id, angle)
        # further in, as she last had it, than the watch wants it
        flat = short and min(angle, last) < wanted - HAUL_FOR_HELM_RAD
        if sail.id in own:
            left[sail.id] = angle
        elif sail.id not in others:
            # by other hands than the watch's: eased beyond its trim, or short of a sail hauled flat
            let_out = angle > last + HAUL_FOR_HELM_RAD
            if let_out and angle > wanted + HAUL_FOR_HELM_RAD:
                others.append(sail.id)
            elif flat and angle < last - HAUL_FOR_HELM_RAD:
                others.append(sail.id)
            left[sail.id] = angle if let_out else min(angle, last)
        elif (
            angle > last + HAUL_FOR_HELM_RAD
            if flat
            else angle < last - HAUL_FOR_HELM_RAD and angle <= wanted + HAUL_FOR_HELM_RAD
        ):
            others.remove(sail.id)  # let out again by them, or hauled in: the watch's once more
            left[sail.id] = angle
        else:  # how far they have put it off its trim, so that a slow return is seen
            left[sail.id] = min(angle, last) if flat else max(angle, last)
    if own:
        if not foremost_off or any(
            i.params.get(FOR_THE_HELM) and not i.waiting for i in runner.instances
        ):
            return  # the watch is at it
        # her foresail off her, and the watch's trim waiting for hands who are at it: let go, and
        # her sheets eased by a hand at the pin (package 90, A8: the trader, her eighteen all told,
        # waited twenty minutes for it and went astern)
        _let_go_the_haul(ship, runner)
    if any(
        i.evo.id in HELM_MANOEUVRES or i.evo.id in ("box_off", "brace", "trim_sails")
        for i in runner.instances
    ):
        return
    # a sail with work of its own in hand is left to it, and the rest are seen to: held off by her
    # jib's shift for the storm jib, the watch left the tartane's sheets flat and her in
    # irons. A lateen whose shift waits its turn has none yet (package 90, A8): her mainsail's sheet
    # was left flat so while her foresail was shifted, and she lay in irons under it
    # And while her foremost is off her no work that waits keeps a hand from the pin
    worked = {
        i.subject_id
        for i in runner.instances
        if not (i.waiting and (foremost_off or i.evo.id == SHIFT_SAIL))
    }
    wrong = [
        sail
        for sail, angle, wanted in sheets
        if sail.id not in others
        and sail.id not in worked
        and (angle > wanted + HAUL_FOR_HELM_RAD or (short and angle < wanted - HAUL_FOR_HELM_RAD))
    ]
    if not wrong:
        return
    if short:
        # eased by a hand at the pin, as `ease the sheet` is: her people are at the sail that has
        # come off her, and a trim waited for them while the tartane went into irons
        slack = [
            (sail, wanted) for sail, angle, wanted in sheets if sail in wrong and angle < wanted
        ]
        if foremost_off and ship.dyn.u > units.knots_to_ms(WAY_ON_KN):
            # no further than the wind she has now: eased at once for the wind she is kept away to,
            # her mainsail was pressed aback till she had paid off to it (package 90, A8). With her
            # way gone they are let run: held in by this, at 40 degrees off, she never paid off
            most = abs(units.wrap_pi(ship.dyn.apparent_wind_angle)) - FILLS_RAD
            now = {sail.id: angle for sail, angle, _ in sheets}
            slack = [(sl, min(wanted, max(most, now[sl.id]))) for sl, wanted in slack]
            slack = [(sl, to) for sl, to in slack if to > now[sl.id] + HAUL_FOR_HELM_RAD]
        for sail, wanted in slack:
            yard_trim.set_sheet_angle(ship, sail, wanted)
            left[sail.id] = yard_trim.read_sheet(ship, sail).angle
        if slack:
            what = "sheet" if len(slack) == 1 else "sheets"
            ship.note(
                "routine",
                "line.eased",
                f"Eased the {what} of {names_of_sails(ship, [sail for sail, _ in slack])} for the "
                "helm, short of a sail.",
                ship.name,
                {"sails": [sail.id for sail, _ in slack]},
            )
        eased = {sail.id for sail, _ in slack}
        wrong = [sail for sail in wrong if sail.id not in eased]
    if waits or foremost_off:
        # no haul then, which wants hands: the trader's, all at the shift, never came to it, and it
        # was let go and begun again, and said, at every second
        return
    # eased by a hand at the pin, but not hauled while work of its own waits for it: the haul waited
    # behind that, was let go and begun again, and the deck was told so at every second
    worked = {i.subject_id for i in runner.instances}
    if lateens_alone(ship):
        # nor the after ones ahead of her foresail, where that cannot be hauled: with it eased for
        # the beam yet and her mainsail flat behind it she came up into irons
        foremost = max(whole_lateens_set(ship), key=lambda sl: sl.x_m)
        if foremost.id in worked and any(
            sail is foremost and angle > wanted + HAUL_FOR_HELM_RAD
            for sail, angle, wanted in sheets
        ):
            return
    wrong = [sail for sail in wrong if sail.id not in worked]
    if not wrong:
        return
    text, failed = verbs.haul_in_for_the_helm(ship, wrong)
    others.extend(failed)  # a sheet parted and to be rove afresh: not tried at every tick
    if kept["said"] or not text:
        return
    kept["said"] = True
    ship.note(
        "notable",
        "helm.haul_in",
        f"Her sheets are eased for a wider wind and she is kept full and by: haul in for the "
        f"helm. {text}",
        ship.name,
        {"sails": [sl.id for sl in wrong if sl.id not in failed]},
    )


# From rest a fore-and-after must pay off for her course when it lies more than this further from
# the wind than her head does (two points: JUDGEMENT; within it she is steered to it as she
# gathers way, as she was).
PAY_OFF_FOR_COURSE_RAD = 2.0 * POINT


def sail_order_to_pay_off(ship: Ship, ordered: Iterable[str] = ()) -> tuple[set[str], set[str]]:
    """From rest, with a course steered that she must pay off to reach, a fore-and-after's sail
    is made in the order the course wants (package 133, carried fault 29; the lead's ruling of
    2026-12-04): her head sails first, and her after sail when she has paid off. Returns (the
    head sails' ids, the after sail's ids), both empty where the rule does not hold: the
    runner tries a waiting head sail's setting before any other sail's and holds the after
    sail's until it lapses (`Runner._turn_order`, `_start_waiting`).

    Before, plain sail went up in her file's order whatever the course: the two schooners from
    rest, lying 292 with the wind at 003 and given south, had their foresail and mainsail set
    before a head sail, rounded up under them with no way, and in two gusty seeds of six never
    bore away. A fore-and-after is cast by her head sails with her after sail kept off her till
    she has paid off (Luce 1884, ch. XXXIV, "Sloops": the jib sheet to windward; ch. XXII, pp.
    382-383: the spanker set when she has fallen off; and the game's own getting under way,
    which eases her main sheet till she has cast).

    It holds only: for a fore-and-after (yards on fewer than two masts) that is no lugger and
    has no whole lateen; with under a knot of way (`GETTING_UNDER_WAY_KN`); the helm steering
    a course, or one held for her till she has way; that course more than two points further
    from the wind than her head (`PAY_OFF_FOR_COURSE_RAD`); and a head sail of hers set, being
    set or waiting to be. Where she must come up to her course, or has way, nothing is
    changed."""
    none: tuple[set[str], set[str]] = (set(), set())
    if len(_masts_with_yards(ship)) >= 2 or _lugs_all(ship) or has_whole_lateen(ship):
        return none
    dyn = ship.dyn
    if dyn.u >= units.knots_to_ms(GETTING_UNDER_WAY_KN):
        return none  # headway: a ship driven astern has no way on her to steer by
    from freesail.orders.prompt import world_of  # local import: the orders read the scripts

    wind = getattr(world_of(ship), "wind", None)
    if wind is None:
        return none
    pending = ship.extra.get("course_pending")
    if dyn.helm_mode is HelmMode.HEADING:
        course = float(dyn.target_heading)
    elif isinstance(pending, dict) and pending.get("course_deg") is not None:
        course = math.radians(float(pending["course_deg"]))
    else:
        return none
    wind_from = float(wind.direction_from)
    off_head = abs(units.wrap_pi(dyn.heading - wind_from))
    off_course = abs(units.wrap_pi(course - wind_from))
    if off_course - off_head <= PAY_OFF_FOR_COURSE_RAD:
        return none
    heads = {sl.id for sl in _head_sails_all(ship) if sl.state is not SailState.UNBENT}
    runner = ship.extra.get("evolutions")
    in_hand = {
        inst.subject_id
        for inst in getattr(runner, "instances", None) or ()
        if inst.evo.verb == "set"
    }
    in_hand |= set(ordered)  # the sails of the order now being given (`verbs._sail_evolution`)
    if not any(ship.sails[sid].is_set or sid in in_hand for sid in heads):
        return none
    mains = _boom_mainsails(ship)
    after = {min(mains, key=lambda sl: sl.x_m).id} if mains else set()
    return heads, after - heads


# Getting under way, the watch braces her yards for the course when a lower yard stands more than
# this from where the course's wind wants it (a point: JUDGEMENT, the figure of
# `BRACE_FOR_HELM_RAD`), and counts her as getting under way while she has less than this of way
# (a knot: the lead's ruling of 2026-12-04 on carried fault 27, the figure `gathering_way` uses).
BRACE_FOR_COURSE_RAD = POINT
GETTING_UNDER_WAY_KN = 1.0
# The mark, in `ship.extra`, that her braces have been worked since her yards stood square as
# rigged: set by the runner as a brace, or a scripted manoeuvre that holds a yard, begins.
YARDS_WORKED = "yards_worked"
# The mark, in `ship.extra`, that the watch has braced her yards for the course she steers in
# this making of sail (`brace_for_the_course` has acted): set there, and let go when no sail
# of hers is making any longer (`orders.navigation.keep_course_pending`). The helm holds a
# course for her sail only where it is set (`orders.navigation._judge_course`).
WATCH_BRACED = "watch_braced"
# The mark, in a brace's params, of the watch's own bracing for the course, ordered as a
# sail's setting ends: it goes with that sail, before the sail not begun (`Runner.
# _turn_order`).
BRACED_WITH_THE_SAIL = "with_the_sail"


def brace_for_the_course(ship: Ship, runner: Any) -> None:
    """A square sail is set while the helm steers a course: getting under way, the watch braces
    her yards for that course (package 133, carried fault 27; the lead's ruling of 2026-12-04).
    Called by the runner as a square sail's setting ends, so that the hands that set it are the
    hands free for the braces, and the braces are given them before the next sail (`Runner.
    _turn_order`: this bracing is marked `BRACED_WITH_THE_SAIL` and goes with the sail just
    set, before the sail not begun; no other brace-up or trim does). And she is marked
    `WATCH_BRACED`: braced for a course, she is a ship the helm may hold on her tack while
    her sail is making (`orders.navigation._judge_course`).

    Before, nothing braced her yards for a course steered by compass: they stood square as they
    were rigged, `set plain sail` and `steer` left them so, and the merchant brig from rest with
    the wind abeam of her course lay 16 degrees off it twenty minutes on, her sails lifting and
    aback by turns ("the yards are not trimmed for this course"), until `trim sails` was given.
    Luce 1884, ch. XXII, "To get under way and stand out on a wind", pp. 381-382: the braces
    are tended as the topsails are hoisted, the yards braced for the cast and the course, "trim
    the yards and stand out to sea, making sail as required"; Lever (1827 printing), "Casting",
    p. 110.

    Only getting under way: while her braces have not been worked since her yards stood square
    as rigged (`YARDS_WORKED`, which the runner marks as a brace or a manoeuvre that takes her
    yards begins), or while she has under a knot of way (`GETTING_UNDER_WAY_KN`) with her head
    far enough from the wind to fill. A ship under way with her yards braced by an order is
    her captain's to trim, as she was; and a ship lying in irons with yards a manoeuvre has
    placed (squared to pay her off when she missed stays) is left to them: braced again for
    the course there, the sixty-four lay in irons four minutes where she had paid off in one.
    Only for a course she can lie (`close_hauled_true_angle`, a degree allowed): steered in the
    wind's eye she is not braced "for" it, to be taken aback by turns; she is as she was. Not
    kept full and by (the helm braces up for itself, `_brace_up_for_the_helm`); not with a
    manoeuvre, a getting under way or a brace in hand or waiting; not lying to, at anchor or
    aground; and never a hull with a whole lateen. Done where a lower yard stands more than a
    point from the course's trim."""
    from freesail.orders import verbs  # local import: the orders read the scripts

    dyn = ship.dyn
    if dyn.helm_mode is not HelmMode.HEADING or has_whole_lateen(ship):
        return
    if "hove_to" in ship.extra or ship.extra.get("aground"):
        return
    tackle = ship.extra.get("ground_tackle")
    if tackle is not None and any(a.down for a in tackle.anchors):
        return
    for inst in getattr(runner, "instances", None) or ():
        if inst.evo.id in HELM_MANOEUVRES or inst.evo.id in ("box_off", "brace", "get_under_way"):
            return
    from freesail.orders.prompt import world_of  # local import: the orders read the scripts

    wind = getattr(world_of(ship), "wind", None)
    if wind is None or dyn.apparent_wind_speed < 0.5:
        return
    wind_from = float(wind.direction_from)
    closest = close_hauled_true_angle(ship) - units.deg_to_rad(1.0)
    if abs(units.wrap_pi(dyn.target_heading - wind_from)) < closest:
        return  # a course she cannot lie
    if ship.extra.get(YARDS_WORKED):
        if dyn.speed >= units.knots_to_ms(GETTING_UNDER_WAY_KN):
            return  # under way, her yards braced by an order: her captain's to trim
        if abs(units.wrap_pi(dyn.heading - wind_from)) < closest:
            return  # in irons, her yards as a manoeuvre left them
    wanted = verbs.yards_wanted_for_the_course(ship)
    if not wanted or all(
        abs(angle - ship.spars[yid].brace_angle) <= BRACE_FOR_COURSE_RAD
        for yid, angle in wanted.items()
    ):
        return
    before = {id(inst) for inst in getattr(runner, "instances", None) or ()}
    try:
        _, text, _ = verbs.trim_yards_for_the_course(ship)
    except OrderError:
        return  # nothing of hers to brace, or every yard refused: the watch says nothing
    for inst in getattr(runner, "instances", None) or ():
        if id(inst) not in before and inst.evo.id == "brace":
            inst.params[BRACED_WITH_THE_SAIL] = True
    ship.extra[WATCH_BRACED] = True
    ship.note(
        "notable",
        "helm.brace_for_course",
        f"Sail is made and she is steered {units.format_heading(dyn.target_heading)}: the "
        f"watch braces her yards for the course. {text}",
        ship.name,
        {"course_deg": round(units.rad_to_deg(dyn.target_heading), 1)},
    )


def _topsails_on(ship: Ship, yards: list[Spar]) -> list:
    """The topsails among a mast's yards: square sails on yards of the topsail's level
    (`Ship.yard_level` 1; package 90, A5)."""
    out = []
    for y in yards:
        sl = ship.sail_of(y)
        if sl is not None and sl.cls == "square" and ship.yard_level(y) == 1:
            out.append(sl)
    return out


class LieATryScript(Script):
    """Lie a-try (lie to in a gale) under the close-reefed topsail of the mast
    that carries the most square sail and the staysails (Luce 1884, ch. XXIX
    'In a Gale': "The ship is now 'lying to' under close-reefed main topsail,
    fore storm staysail, and probably single reefed trysail").

    Phase ``hand_sails`` (``hand_s``): every other square sail is clewed up
    or hauled up, the studding sails taken in, the jibs hauled down (the ship
    file's ``jibs`` group) and the driver brailed up (``after_gaff_sails``: the
    spanker of a ship, which is far bigger than Luce's trysail and brings her
    head to the wind with sternway, as package 10 found for heaving to; a
    schooner keeps her gaff sails); a settee, a bilander's main course, is clewed
    up aloft with the courses (package 75). The staysails stand. Phase ``brace``: the
    topsail yards braced sharp up for the tack she is on and the helm put a
    little a-lee (``helm_deg``); she comes up to about five points off and
    lies there, drifting to leeward. How much reef is in the topsail is the
    captain's order before this one. She is left lying to as ``heave_to``
    leaves her (``ship.extra["hove_to"]``, the topsail yards already full),
    so ``fill away`` ends it."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.yards = yards_to_back(ship)
        self.topsails = _topsails_on(ship, self.yards)
        self.sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
        self.handed: list = []
        self.swing: YardSwing | None = None
        self.progress = 0.0

    def wants_her_stopped(self) -> str:
        return "she is being laid a-try"

    def _to_hand(self) -> list:
        ship = self.ship
        keep = {s.id for s in self.topsails}
        jibs = set(ship.groups.get("jibs", []))
        # a boomless gaff sail beside a course, the *Neufchatel*'s fore gaff sail, is handed
        # too, here and not before (Cobb 1841 p. 79): she lies to under her mainsail and her
        # staysails (package 75, B2b; the owner's ruling for the lead of 2026-11-08, B2c)
        beside = {sl.id for sl in gaff_sails_beside_a_course(ship)}
        out = []
        for sl in ship.sails.values():
            if sl.id in keep or not (sl.state in DRAWING or sl.state is SailState.LOOSED):
                continue
            # a settee, the bilander's main course and her after sail (package 75; E15, Ext
            # §5.1's "courses"), is clewed up aloft with the courses, as a brig's mainsail and
            # spanker are handed and as the gale's reduction has it in before she lies a-try
            # (Ext §5.8). Left standing, the line named the main topsail and the staysails
            # alone (B3.3's review)
            if sl.cls in ("square", "studding") or sl.id in jibs or sl.settee or sl.id in beside:
                out.append(sl)
        drivers = {sl.id for sl in after_gaff_sails(ship)}
        out += [sl for sl in ship.sails.values() if sl.id in drivers and sl not in out]
        return out

    def _lying_staysails(self) -> list:
        """The ship file's `lying-to staysails` (package 57) that are bent, sound and not
        set: the main staysail of a ship or a brig; none over the storm line, where the
        storm staysails stand for it (`orders.storm.STORM_CANVAS_KN`; Steel 1794 vol. II:
        "preferable when it blows strong enough for that sail to support the rolling of the
        ship")."""
        from freesail.orders import storm

        ship = self.ship
        wind = storm.true_wind_kn(ship)
        if wind is not None and wind >= storm.STORM_CANVAS_KN:
            return []
        return [
            ship.sails[sid]
            for sid in ship.groups.get("lying-to staysails", [])
            if sid in ship.sails
            and not ship.sails[sid].wrecked
            and ship.sails[sid].state in (SailState.FURLED, SailState.LOOSED, SailState.IN_THE_GEAR)
        ]

    # the topsail held, as the order was taken, only that its setting may be waited for (a class
    # default, so that a `lie a-try` caught waiting in a checkpoint of an earlier build loads)
    held_for_setting: frozenset[str] = frozenset()

    def holds(self) -> set[str]:
        self.held_for_setting = frozenset(self._awaited())
        return (
            {self.ship.name}
            | {y.id for y in self.yards}
            | {s.id for s in self._to_hand()}
            | {s.id for s in self._lying_staysails()}
            | self.held_for_setting
        )

    @property
    def awaits_setting(self) -> frozenset[str]:
        """The parts this order holds only that their setting may be waited for (`Runner.
        _in_the_way`): her topsail still going up. Any other work on that sail (its reefing by
        an order given before), and a second setting of it once it is set, is not in this
        order's way, as neither was before the wait."""
        return self.held_for_setting

    def _awaited(self) -> set[str]:
        """The topsail she lies a-try under while it is still going up (its setting in hand or
        waiting): held, so that the order waits its turn behind that setting, as a heave-to
        waits for the sail she lies to under (`HeaveToScript._awaited`), and the log says so
        in the runner's words. Package 133, a fault of its own belay (`sail_a_lie_a_try_stops`
        stops every setting not begun but that topsail's): the merchant brig in 30 kn, five
        minutes into `set plain sail`, was given `lie a-try`; it waited behind her foresail,
        belayed seven sails as it was taken, and 156 s on, at its turn, was refused for want
        of the main topsail, the one sail it had left waiting. Only where that belay acts: a
        vessel with yards on two masts or more, and no hull with a whole lateen. It waits for
        the topsail's setting and for nothing else of that sail (`awaits_setting`): held behind
        a second setting of it too, ordered twice and waiting its turn with nothing to do, the
        bilander of the gale passage began to lie a-try 973 s later, lay a-try 144 s later, and
        parted her main topmast staysail's sheet where the trunk's held."""
        ship = self.ship
        if len(_masts_with_yards(ship)) < 2 or has_whole_lateen(ship):
            return set()
        return {s.id for s in self.topsails} & set(_sets_in_hand(ship))

    def check(self, words: dict[str, Any]) -> str | None:
        if not self.topsails:
            if lateens_alone(self.ship):
                return lateens_will_not(self.ship, LATEENS_WILL_NOT_LIE_A_TRY)
            return "She has no topsail to lie a-try under."
        if "hove_to" in self.ship.extra:
            return "She is lying to already."
        if all_lateen(self.ship):
            # an all-lateen hull, her topsail over her great lateen: lie a-try hands her jib and
            # leaves her lateens drawing, and she sails on (the lead's nudge 159, item 2: "Lying
            # a-try under the topsail, helm a-lee." was said of the trader making five knots, and
            # `trim sails` was then refused as hove to). Her heave-to lies her to, or says what
            # fills her where she will not lie; today's ships carry no lateen and are as before.
            # With none set, read from her rig since fault 79 (`lateens_unset`), the lateens to
            # set are named with it: under her topsail alone she was said "Lying a-try" running
            # 110 to 132 degrees off at up to 4.7 knots
            return lateens_unset_refusal(self.ship, "then 'heave to'") or lateen_no_try_words(
                self.ship
            )
        if not any(s.is_set for s in self.topsails):
            # close-reefed where it has the bands to be (package 90, A5: the smack's topsail,
            # a topsail by its level now, has none)
            reefed = ", close-reefed," if any(s.reef_bands > 0 for s in self.topsails) else ""
            return (
                f"The {names_of_sails(self.ship, self.topsails)[4:]} is not set; set it{reefed} "
                f"to lie a-try under it."
            )
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.sign = 1.0 if self.ship.dyn.tack == "starboard" else -1.0
        self.handed = self._to_hand()
        if self.handed:
            self.phase = "hand_sails"
            self.note(f"Hands to shorten sail: {_names(self.ship, self.handed)}.")
        else:
            self._brace()

    def _brace(self) -> None:
        self.phase = "brace"
        self.swing = YardSwing(
            self.yards,
            [self.sign * y.brace_limit for y in self.yards],
            self.timing_value("brace_s", 45.0),
        )
        dyn = self.ship.dyn
        dyn.helm_mode = HelmMode.RUDDER
        dyn.target_rudder = self.sign * units.deg_to_rad(self.timing_value("helm_deg", 5.0))
        dyn.steady = False
        # package 57: the staysail she lies to under set with them, Steel's main staysail
        # (1794 vol. II, 'Lying-to under the main staysail': "a mean between the two others
        # ... the ship will veer under that sail"; "the preferable way is under the fore
        # staysail, the main staysail, and mizen staysail"), the ship file's `lying-to
        # staysails`, where it is bent and not set; its sheet aft as the head sails'
        lying = self._lying_staysails()
        for sl in lying:
            sl.state = SailState.SET
            sl.reefs = 0
        if lying:
            sheets_to(self.ship, lying, None, None)
            self.note(f"Set {_names(self.ship, lying)} to lie to under.")
        # the staysails' sheets hauled aft (package 32e: the sheet holds the trim, and a
        # staysail left at a reaching trim lets her come up inside five points)
        sheets_to(self.ship, head_sails(self.ship), None, None)
        self.note(
            f"Braced the {sail_name_on(self.ship, self.yards)} sharp up; hauled aft the head "
            "sheets; helm a-lee.",
            "helm.order",
        )

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        if self.phase == "hand_sails":
            self.progress = min(
                1.0, self.progress + dt / (self.timing_value("hand_s", 120.0) * factor)
            )
            if self.progress >= 1.0 - 1e-9:
                for sl in self.handed:
                    if sl.state in DRAWING or sl.state is SailState.LOOSED:
                        sl.state = (
                            SailState.FURLED if sl.cls == "studding" else SailState.IN_THE_GEAR
                        )
                self.note(f"Took in {_names(self.ship, self.handed)}.")
                self._brace()
            return
        assert self.swing is not None
        if self.swing.advance(dt, factor):
            # the topsail yard is already full: fill away braces it where it is
            yards = [y.id for y in self.yards]
            self.ship.extra["hove_to"] = {"yards": yards, "sign": self.sign, "how": "a-try"}
            self.finish()

    def remaining_s(self) -> float:
        brace = self.timing_value("brace_s", 45.0)
        if self.phase == "hand_sails":
            return (1.0 - self.progress) * self.timing_value("hand_s", 120.0) + brace
        return self.swing.remaining_s() if self.swing else brace

    def words(self) -> dict[str, Any]:
        topsail = names_of_sails(self.ship, self.topsails)[4:]
        return {"topsail": topsail, "under": self._under_words(topsail)}

    def _under_words(self, topsail: str) -> str:
        """What she lies a-try under, for the line: "the main topsail and the staysails"; with
        a boomless gaff sail beside a course (the *Neufchatel*'s fore gaff sail; package 75,
        B2b) her gaff sails are named, those standing among what she lies under and that one
        taken in: "the fore topsail, the mainsail and the staysails, the fore-and-aft foresail
        taken in". The staysails are named as they stand (`_staysails_set`; the lead's ruling
        (13)(iv) of 2026-11-09, found on the bilander's file, her fore topmast staysail blown out
        and her storm staysails not yet up): "the staysails" where two or more are set, the one
        by its name, and none where none is."""
        stays = self._staysails_set()
        named = [names_of_sails(self.ship, stays)] if len(stays) == 1 else []
        stay_words = ["the staysails"] if len(stays) > 1 else named
        beside = gaff_sails_beside_a_course(self.ship)
        if not beside:
            return _joined([f"the {topsail}", *stay_words])
        sails = self.ship.sails.values()
        standing = [sl for sl in sails if sl.cls == "gaff" and sl.is_set and sl not in beside]
        under = [f"the {topsail}"] + [names_of_sails(self.ship, [sl]) for sl in standing]
        taken_in = names_of_sails(self.ship, beside)
        return _joined([*under, *stay_words]) + f", {taken_in} taken in"

    def _staysails_set(self) -> list:
        """The staysails standing as she lies a-try: the jib-headed sails set of the ship
        file's staysails, storm staysails and storm canvas (a fore-and-after's storm jib stands
        for a storm staysail, `orders.storm.storm_staysails`) and of her head sails, her jibs
        being hauled down."""
        ship = self.ship
        jibs = set(ship.groups.get("jibs", []))
        groups = ("staysails", "storm staysails", "storm canvas", "headsails", "lying-to staysails")
        ids = {sid for g in groups for sid in ship.groups.get(g, [])} - jibs
        return [
            sl for sl in ship.sails.values() if sl.id in ids and sl.cls == "jibheaded" and sl.is_set
        ]


class ScudScript(Script):
    """Scud before a gale (Luce 1884, ch. XXIX 'To scud': "a vessel may scud
    before it, under such sail as the force of the wind will allow ... The best
    sails for scudding are a close-reefed main topsail and single or
    double-reefed foresail ... The fore topmast staysail should always be
    set"). The helm is put up and she is steered with the wind ``quarter_deg``
    on the weather quarter (not dead aft, where she would be brought by the
    lee); the driver is brailed up so that she will bear up; every yard is
    braced in to the wind as she goes off (``brace_rate_deg_s``). She is
    scudding when steady on that course with the yards trimmed, or after
    ``scud_timeout_s`` with the wind on her quarter and way on her; where she has
    not paid off by then, the last line says so (`_end`; package 90, nudge 306).
    What sail she carries is the captain's order before this one; the helmsman
    keeps the course afterwards."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
        self.course = ship.dyn.heading
        self.drivers: list = []

    def holds(self) -> set[str]:
        return (
            {self.ship.name}
            | {y.id for y in working_yards(self.ship)}
            | {s.id for s in after_gaff_sails(self.ship)}
        )

    def check(self, words: dict[str, Any]) -> str | None:
        if "hove_to" in self.ship.extra:
            return "She is lying to; fill away first, then bear up to scud."
        return None

    def _course_for(self, wind_from: float) -> float:
        q = units.deg_to_rad(self.timing_value("quarter_deg", 15.0))
        return units.wrap_2pi(wind_from - self.sign * (math.pi - q))

    def begin(self, words: dict[str, Any]) -> None:
        dyn = self.ship.dyn
        self.sign = 1.0 if dyn.tack == "starboard" else -1.0
        self.course = self._course_for(estimated_wind_from(self.ship))
        self.drivers = after_gaff_sails(self.ship)
        for sl in self.drivers:
            sl.state = SailState.IN_THE_GEAR
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = self.course
        dyn.steady = False
        self.phase = "bear_up"
        brailed = f"; brailed up {names_of_sails(self.ship, self.drivers)}" if self.drivers else ""
        # the yards braced in only where she works her braces (package 90, A2: `braces_worked`)
        brace_in = "; brace in the yards as she goes off" if braces_worked(self.ship) else ""
        self.note(f"Up helm{brailed}{brace_in}.", "helm.order")

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        dyn = self.ship.dyn
        rel = wind_rel(self.ship, wind)
        ch = close_hauled_true_angle(self.ship)
        max_step = units.deg_to_rad(self.timing_value("brace_rate_deg_s", 0.5)) * dt / factor
        self.course = self._course_for(wind.direction_from)
        dyn.target_heading = self.course
        yards = working_yards(self.ship)
        settled = follow_wind(yards, rel, ch, max_step)
        error = abs(units.wrap_pi(dyn.heading - self.course))
        steady = error <= units.deg_to_rad(self.timing_value("steady_deg", 5.0))
        if (steady and settled) or self.t >= self.timing_value("scud_timeout_s", 600.0):
            self._end(rel)

    def _end(self, rel: float) -> None:
        """Her last line read from her head and her way (package 90, the lead's nudge 306, carried
        fault 180): she scuds with the wind on her quarter (`ON_HER_QUARTER`) and no sternway;
        else she has not borne up, and is told how she lies and what serves (`lets_her_pay_off`).
        Before, `scud_timeout_s` ended it with "Scudding before it" however she lay: the xebec under
        her mizen alone, 67 to 73 degrees off and going astern."""
        dyn = self.ship.dyn
        astern = way_yet_words(units.ms_to_knots(dyn.u))
        if abs(rel) >= ON_HER_QUARTER and not astern:
            self.finish()
            return
        off = round(abs(units.rad_to_deg(rel)))
        going = ", going astern" if astern else ""
        out = lets_her_pay_off(self.ship)
        said = f"she has not paid off, and lies {off}° off the wind{going}"
        self.fail(f"{said}; {out}" if out else said)

    def remaining_s(self) -> float:
        return max(0.0, self.timing_value("scud_estimate_s", 180.0) - self.t)

    def words(self) -> dict[str, Any]:
        side = "starboard" if self.sign > 0 else "larboard"
        # the braces stood by only where she works them (package 90, A2); and where she works
        # none, the up-helm said once, by the line before this one ("Up helm." and at once "Up
        # helm. Bear up and scud." in A2: A2's second pass), on every rig: a brig with every
        # mast gone too, who is told of no yard (`yards_told`; the lead's nudge 37)
        up_helm = "Up helm; stand by the braces. " if braces_worked(self.ship) else ""
        return {"course": units.format_heading(self.course), "quarter": side, "up_helm": up_helm}


class BackAndFillScript(Script):
    """Back and fill (Luce 1884, Appendix I 'In a Tideway', 'Backing and
    Filling': "by backing, filling, or shivering the main yard, either to keep
    in the best of the tide, or to make way for other vessels"; Luce 1866 ch.
    XXII). The yards of the mast that carries the most square sail are laid
    aback and she drops astern, then braced full and she forereaches, ``cycles``
    times, each board held for ``hold_s`` after a brace of ``brace_s``. As in
    heaving to, the courses are hauled up, the driver brailed up and the light
    sails forward clewed up first; the helm is a-lee (``helm_deg``) while she
    is aback and amidships while she forereaches. She ends with the yards
    aback, lying to as ``heave_to`` leaves her, so ``fill away`` stands her on.
    There are no tides yet (milestone 5), so what she keeps is her place, not a
    channel."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.yards = yards_to_back(ship)
        self.sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
        self.boards: list[str] = []
        self.board = -1
        self.swing: YardSwing | None = None
        self.hold = 0.0

    def wants_her_stopped(self) -> str:
        return "she is backing and filling"

    def holds(self) -> set[str]:
        return {self.ship.name} | {y.id for y in self.yards}

    def check(self, words: dict[str, Any]) -> str | None:
        if not self.yards:
            return "She has no square yards to back and fill."
        if not any(s.is_set for y in self.yards for s in [self.ship.sail_of(y)] if s):
            return f"No sail is set on the {sail_name_on(self.ship, self.yards)} to back and fill."
        return None

    def begin(self, words: dict[str, Any]) -> None:
        info = self.ship.extra.get("hove_to")
        if info:
            self.sign = float(info.get("sign", self.sign))
        else:
            self.sign = 1.0 if self.ship.dyn.tack == "starboard" else -1.0
        cycles = max(1, int(round(self.timing_value("cycles", 2.0))))
        boards = ["back", "fill"] * cycles + ["back"]
        if info and info.get("yards"):
            boards = boards[1:]  # already aback: begin by filling
        self.boards = boards
        dyn = self.ship.dyn
        dyn.helm_mode = HelmMode.RUDDER
        dyn.target_rudder = 0.0
        dyn.steady = False
        self.ship.extra.pop("hove_to", None)
        # as for heaving to: the courses hauled up, the driver brailed up and the
        # light sails forward clewed up, or she flies up into the wind when backed; and a
        # settee, her mainsail and one of her courses, clewed up aloft with them (package
        # 75, Ext §5.4's untried manoeuvres: left drawing, it took her head through the wind
        # at the first board and she was forced round)
        handed = [sl for sl in lowest_square_sails(self.ship) if sl.is_set]
        handed += after_gaff_sails(self.ship) + light_sails_forward_of(self.ship, self.yards)
        handed += settees(self.ship)
        for sl in handed:
            sl.state = SailState.IN_THE_GEAR
        if handed:
            self.note(f"Hauled up {_names(self.ship, handed)}.")
        self._next_board()

    def _next_board(self) -> None:
        self.board += 1
        if self.board >= len(self.boards):
            self.ship.extra["hove_to"] = {"yards": [y.id for y in self.yards], "sign": self.sign}
            self.finish()
            return
        self.phase = self.boards[self.board]
        aback = self.phase == "back"
        target = [(-self.sign if aback else self.sign) * y.brace_limit for y in self.yards]
        self.swing = YardSwing(self.yards, target, self.timing_value("brace_s", 45.0))
        self.hold = 0.0
        # the helm a-lee while she drops astern keeps her head from falling off
        # (sternway reverses the rudder); amidships while she forereaches
        helm = units.deg_to_rad(self.timing_value("helm_deg", 15.0))
        self.ship.dyn.target_rudder = self.sign * helm if aback else 0.0
        what = sail_name_on(self.ship, self.yards)
        if aback:
            self.note(f"Backed the {what}; her way checked.")
        else:
            self.note(f"Filled the {what}; she forereaches.")

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        assert self.swing is not None
        if not self.swing.advance(dt, factor):
            return
        self.hold += dt
        last = self.board == len(self.boards) - 1
        if last or self.hold >= self.timing_value("hold_s", 90.0):
            self._next_board()

    def remaining_s(self) -> float:
        left = len(self.boards) - self.board - 1
        each = self.timing_value("brace_s", 45.0) + self.timing_value("hold_s", 90.0)
        now = self.swing.remaining_s() if self.swing else 0.0
        return now + max(0, left) * each

    def words(self) -> dict[str, Any]:
        return {"backed": sail_name_on(self.ship, self.yards)}


# ---------------------------------------------------------------------------
# A parted line rove afresh, or spliced (package 31b; playtest 11's finding 7)
# ---------------------------------------------------------------------------

# Fathoms of rope a new line of each class takes from the coil, for a frigate's rig:
# judgement from each line's lead (a topsail sheet from the clew through the yardarm
# sheave and the quarter block to the deck, both parts of a double sheet; a halyard's tye
# and fall; a brace's pendant and its fall led aft to the deck; a course's tack short and
# doubled, "twice the length of the single tacks", Steel 1794, vol. I, the note to the
# tables). Steel's tables of the lengths of running rigging by rate are at the end of his
# second volume and their figures did not survive the OCR, so these are not read from
# them (docs/dev/TuningNotes.md, M5a, package 31b). Scaled by the ship's length on the
# waterline against the frigate's (`REEVE_REFERENCE_LENGTH_M`), so the schooner's lines
# take about three fifths.
LINE_FATHOMS: dict[str, float] = {
    "sheet": 30.0,
    "tack": 15.0,
    "halyard": 40.0,
    "throat_halyard": 30.0,
    "peak_halyard": 40.0,
    "brace": 35.0,
    "lift": 20.0,
    "clewline": 30.0,
    "buntline": 30.0,
    "bowline": 25.0,
    "downhaul": 25.0,
    "reef_tackle": 20.0,
    "vang": 15.0,
    "outhaul": 15.0,
}
DEFAULT_LINE_FATHOMS = 25.0
REEVE_REFERENCE_LENGTH_M = 41.8  # the frigate's length on the waterline (her ship file)
# A spliced rope is "weaker than the main part of the rope by about one-eighth" (Luce
# 1884, ch. II Knotting and Splicing, 'Splicing'): a spliced line's rating, of its own.
SPLICED_STRENGTH = 7.0 / 8.0
# The lines whose hauled part is slack when new-rove: the next set hauls them home.
_ROVE_SLACK_CLASSES = frozenset(
    {"sheet", "tack", "halyard", "throat_halyard", "peak_halyard", "clewline", "buntline"}
    | {"downhaul", "reef_tackle", "outhaul", "bowline", "vang"}
)


def line_fathoms(ship: Ship, line: Any) -> float:
    """The fathoms a new line of this class takes from the coil, for this ship's size."""
    base = LINE_FATHOMS.get(getattr(line, "cls", ""), DEFAULT_LINE_FATHOMS)
    hull = getattr(getattr(ship, "hull", None), "spec", None)
    length = getattr(hull, "length_waterline_m", None)
    scale = float(length) / REEVE_REFERENCE_LENGTH_M if length else 1.0
    return float(round(base * max(0.3, min(scale, 2.0))))


def reeve_refusal(ship: Ship, line: Any, splice: bool = False) -> str | None:
    """Why this line cannot be rove afresh (or spliced) now, in a sentence, or None: it
    is standing rigging, it went with a spar that carried away (its gear is rove again
    when the spar is shifted for a spare, `regear`), it is sound, or the boatswain's
    store has not the rope for it."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    if not isinstance(line, parts.Line):
        return "Name the line to reeve."
    name = part_name(ship, line.id)
    if line.is_standing:
        return (
            f"The {name} is standing rigging, set up with deadeyes and lanyards; it is not "
            f"rove, and nothing here sets it up afresh yet."
        )
    if line.wrecked:
        return (
            f"The {name} went with its spar when it carried away; clear the wreck and shift "
            f"the spar for a spare, and its gear is rove again with the rest."
        )
    if line.state is not LineState.PARTED:
        done = "spliced" if splice else "rove afresh"
        return f"The {name} is sound and rove; only a parted line is {done}."
    if not splice:
        store = parts.cordage(ship)
        wants = line_fathoms(ship, line)
        if store.fathoms + 1e-9 < wants:
            have = round(store.fathoms)
            if have <= 0:
                return (
                    f"There is no spare cordage in the boatswain's store to reeve a new "
                    f"{name}; splice it instead, or wait for the dockyard."
                )
            return (
                f"There {'is' if have == 1 else 'are'} but {have} fathom{'s' if have != 1 else ''} "
                f"of spare cordage in the boatswain's store; a new {name} wants {wants:g}. "
                f"Splice it instead."
            )
    return None


def _line_part(ship: Ship, params: dict[str, Any], words: dict[str, Any] | None) -> Any:
    """The line a reeve works on: `params["line"]` (the verbs pass it), or the subject the
    runner names in its words."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    lid = params.get("line")
    if isinstance(lid, str) and lid in ship.lines:
        return ship.lines[lid]
    name = (words or {}).get("subject")
    for ln in ship.lines.values():
        if part_name(ship, ln.id) == name:
            params["line"] = ln.id
            return ln
    return None


class ReeveScript(PhasedScript):
    """Reeve a new line in the place of one that has parted, from the coil in the
    boatswain's store, or splice the parted ends (`params.splice`): package 31b, from
    playtest 11's finding 7. Running rigging is what "reeves through blocks, or sheave
    holes" (Lever 1808, 'Rigging'), "got out in the coil, and cut to proper lengths when
    reeved on board" (Steel 1794, vol. I); "ropes reeving through blocks are joined by a
    long splice ... the splice is weaker than the main part of the rope by about
    one-eighth" (Luce 1884, ch. II). Phases:
      cut     on deck: the coil roused up, the length measured off and cut
      reeve   aloft: the new line rove through its blocks and belayed slack
      splice  aloft: the two ends brought together and spliced (a splice alone)
    A new line is whole at the ship file's rating; a spliced one at seven eighths. A
    yard that swung when its brace parted is a yard again (to be braced by order); a
    sail that came down or flogged is set again by order, its gear being whole."""

    DEFAULTS = {"cut": 60.0, "reeve": 240.0, "splice": 300.0}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.line = _line_part(ship, params, None)
        self.splice = bool(params.get("splice"))
        self.fathoms = 0.0

    def _name(self, part: Any) -> str:
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        return part_name(self.ship, part.id)

    def holds(self) -> set[str]:
        """The line, and the sail or the yard it serves, so that a set or a brace given
        behind the reeve waits its turn."""
        if not isinstance(self.line, parts.Line):
            return set()
        held = {self.line.id}
        if self.line.of in self.ship.parts:
            held.add(self.line.of)
        return held

    def check(self, words: dict[str, Any]) -> str | None:
        if self.line is None:
            self.line = _line_part(self.ship, self.params, words)
        return reeve_refusal(self.ship, self.line, self.splice)

    def begin(self, words: dict[str, Any]) -> None:
        self.start_phases(["splice"] if self.splice else ["cut", "reeve"])

    def end_phase(self, name: str) -> None:
        ship, line = self.ship, self.line
        if name == "cut":
            store = parts.cordage(ship)
            wants = line_fathoms(ship, line)
            if store.fathoms + 1e-9 < wants:  # taken by another reeve meanwhile
                self.fail(
                    f"there {'is' if round(store.fathoms) == 1 else 'are'} but "
                    f"{round(store.fathoms)} fathoms of spare cordage left in the boatswain's "
                    f"store, and a new {self._name(line)} wants {wants:g}"
                )
                return
            store.take(wants)
            ship.extra["spare_cordage_fathoms"] = store.fathoms
            self.fathoms = wants
            self.note(
                f"Roused up the coil and measured off {wants:g} fathoms for the new "
                f"{self._name(line)}."
            )
        elif name in ("reeve", "splice"):
            self._make_whole(new=name == "reeve")

    def _make_whole(self, new: bool) -> None:
        ship, line = self.ship, self.line
        line.state = LineState.FREE if line.cls == "bowline" else LineState.BELAYED
        line.hauled = 0.0 if line.cls in _ROVE_SLACK_CLASSES else 1.0
        line.load_kn = 0.0
        if new:
            spec = next((ln for ln in ship.spec.lines if ln.id == line.id), None)
            if spec is not None and spec.rating_kn:
                line.rating_kn = float(spec.rating_kn)
            line.condition = 100.0
        else:
            line.rating_kn = line.rating_kn * SPLICED_STRENGTH
        target = ship.parts.get(line.of)
        if line.cls == "brace" and isinstance(target, Spar):
            from freesail.physics.strain import strain_state  # local import to avoid a cycle

            strain_state(ship).swung.discard(target.id)

    def _ready_words(self) -> str:
        """What the whole line lets the captain do: 'the fore topsail may be sheeted home
        and set', 'the main topsail yard may be braced again'."""
        ship, line = self.ship, self.line
        target = ship.parts.get(line.of)
        if isinstance(target, Sail):
            if line.cls == "sheet":
                return f"the {self._name(target)} may be sheeted home and set"
            if line.cls in ("halyard", "throat_halyard", "peak_halyard"):
                return f"the {self._name(target)} may be hoisted again"
            return f"the {self._name(target)} may be worked again"
        if isinstance(target, Spar):
            if line.cls == "brace":
                return f"the {self._name(target)} may be braced again"
            if line.cls in ("halyard", "throat_halyard", "peak_halyard"):
                sails = ship.sails_using(target)
                if sails:
                    return f"the {self._name(sails[0])} may be hoisted again"
            return f"the {self._name(target)} may be worked again"
        return "it may be worked again"

    def words(self) -> dict[str, Any]:
        ship, line = self.ship, self.line
        if not isinstance(line, parts.Line):
            return {}
        name = self._name(line)
        store = parts.cordage(ship)
        if self.splice:
            begin = f"Splice the {name}! A marline-spike and a fid aloft."
            done = f"Spliced the {name}, an eighth the weaker for it; {self._ready_words()}."
        else:
            begin = f"Reeve a new {name}! Rouse up the coil from the boatswain's store."
            done = (
                f"Rove a new {name}; {self._ready_words()}. {store.describe().capitalize()} "
                f"left in the boatswain's store."
            )
        return {
            "begin": begin,
            "done": done,
            "verb_word": "splice" if self.splice else "reeve",
            "fathoms": self.fathoms,
            "cordage_left": store.describe(),
        }

    def data(self) -> dict[str, Any]:
        d = super().data()
        if isinstance(self.line, parts.Line):
            d["line"] = self.line.id
        d["splice"] = self.splice
        d["fathoms"] = self.fathoms
        d["cordage_left_fathoms"] = round(parts.cordage(self.ship).fathoms, 1)
        return d


# ---------------------------------------------------------------------------
# Package 32e: the sheet holds the trim (spec M5 open item 13)
# ---------------------------------------------------------------------------


class TrimSheetScript(Script):
    """Trim a fore-and-aft sail's sheet: hands work the sheet to the length the wanted
    angle needs, over a time set by the sail's size, and belay it (`trim_gaff_sheet.yaml`,
    `trim_jib_sheet.yaml`). The angle wanted is `params["angle_deg"]`, or the trim for
    the apparent wind as the script begins (`trim.wanted_sheet_angle`); the side is
    `params["side"]` (weather, lee or none: the lee side). A sheet let fly is taken up and
    hauled as part of it; of a pair the other sheet is let go, as "Draw jib!" has it.
    The sail's angle reading follows the sheet as it is worked, so the physics feels the
    change progressively, as a brace's ramp is felt."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.sail: Sail | None = None
        self.line: Any = None
        self.start_hauled = 1.0
        self.target_hauled = 1.0
        self.target_angle = 0.0
        self.duration_s = 30.0
        self.progress = 0.0
        self.last_set = 1.0

    def holds(self) -> set[str]:
        held: set[str] = set()
        sail = _subject_sail(self.ship, self.params, None)
        if sail is not None:
            held.add(sail.id)
            held |= {ln.id for ln in self.ship.sheets_of(sail)}
        return held

    def check(self, words: dict[str, Any]) -> str | None:
        sail = _subject_sail(self.ship, self.params, words)
        if sail is None:
            return "no such sail"
        if not sail.is_fore_and_aft:
            return f"the {words.get('subject', 'sail')} is trimmed by its yard, not a sheet"
        if not self.ship.sheets_of(sail):
            return f"the {words.get('subject', 'sail')} has no sheet"
        return None

    def begin(self, words: dict[str, Any]) -> None:
        sail = _subject_sail(self.ship, self.params, words)
        assert sail is not None
        self.sail = sail
        geo = yard_trim.sheet_geometry(self.ship, sail)
        self._aim(geo)
        side = self.params.get("side")
        side = side if side in ("weather", "lee", "starboard", "larboard") else None
        self.line = yard_trim.working_sheet(self.ship, sail, side)
        if self.line is not None:
            if self.line.state is LineState.FREE:
                # a sheet let fly is taken up first: its scope is what it ran out to
                self.line.hauled = min(self.line.hauled, 0.0)
            self.line.state = LineState.BELAYED
            self.start_hauled = self.line.hauled
            if self.line.side is None:
                lee = yard_trim.side_name(yard_trim.lee_side_sign(self.ship))
                weather = "larboard" if lee == "starboard" else "starboard"
                if not yard_trim.keeps_its_side(sail) or side == "weather":
                    self.line.held_side = weather if side == "weather" else None
                elif side in (None, "lee") and self.line.held_side == weather:
                    # a whole lateen's sheet held to what is now the weather side, the wind come
                    # across her stern or her bow since it was drawn, is trimmed on the lee: on the
                    # bad hand its cloth is pressed against its mast, never hauled aback across her
                    # deck (her report's section 35.13, the owner's preview: `steer 270` from a
                    # run, then `trim sails`, and she was taken aback and spun; the lead's nudge
                    # 167). A sheet held to windward on purpose is a heave-to's, whose `trim sails`
                    # is declined while she lies to.
                    self.line.held_side = lee
                # a whole lateen's sheet is trimmed on the side it is drawn to, and keeps it
                # (package 90, A1d: "a side its sheet is drawn to is kept"). Its side cleared, its
                # cloth was read on its yard's side, on the bad hand to windward of its mast:
                # trimmed there, she was held aback (the lead's nudge 108)
            else:
                for other in self.ship.sheets_of(sail):
                    if other is not self.line and other.state is LineState.BELAYED:
                        other.state = LineState.FREE
                        other.hauled = 0.0
        else:
            self.start_hauled = self.target_hauled
        yard_trim.refresh_reading(self.ship, sail)
        self.last_set = self.line.hauled if self.line is not None else self.start_hauled
        per_m2 = self.timing_value("seconds_per_m2", 0.3)
        lo, hi = self.timing_value("min_s", 15.0), self.timing_value("max_s", 120.0)
        self.duration_s = max(lo, min(hi, per_m2 * sail.area_m2))
        self.progress = 0.0
        self.phase = "hauling" if self.target_hauled >= self.start_hauled else "easing"

    def _aim(self, geo: yard_trim.SheetGeometry) -> None:
        """The trim wanted: the angle ordered, or the trim for the apparent wind as it
        stands now (the hands trim to the wind they feel, not the one at the order)."""
        assert self.sail is not None
        angle = self.params.get("angle_deg")
        if isinstance(angle, int | float):
            wanted = units.deg_to_rad(float(angle))
        else:
            awa = self.ship.dyn.apparent_wind_angle
            wanted = yard_trim.wanted_sheet_angle(self.sail.curve_class, awa)
        self.target_angle = max(geo.floor, min(geo.ceiling, wanted))
        self.target_hauled = geo.hauled_from_angle(self.target_angle)

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        if self.sail is None:
            self.fail("no sail to trim")
            return
        if self.line is not None and (
            self.line.state is not LineState.BELAYED or abs(self.line.hauled - self.last_set) > 1e-9
        ):
            # other hands have the sheet (a manoeuvre's, or an order at the pin): the
            # party gives way, and the sheet stands where they put it
            self.line = None
            self.finish()
            return
        self._aim(yard_trim.sheet_geometry(self.ship, self.sail))
        self.progress = min(1.0, self.progress + dt / (self.duration_s * factor))
        if self.line is not None:
            self.line.hauled = self.start_hauled + (self.target_hauled - self.start_hauled) * (
                self.progress
            )
            self.line.state = LineState.BELAYED
            self.last_set = self.line.hauled
        yard_trim.refresh_reading(self.ship, self.sail)
        if self.progress >= 1.0 - 1e-9:
            if self.line is not None:
                self.line.hauled = self.target_hauled
            yard_trim.refresh_reading(self.ship, self.sail)
            self.finish()

    def remaining_s(self) -> float:
        return (1.0 - self.progress) * self.duration_s

    def words(self) -> dict[str, Any]:
        angle = self.sail.sheet_angle if self.sail is not None else self.target_angle
        held = ""
        if self.line is not None and self.params.get("side") == "weather":
            held = " to windward"
        return {"angle_words": yard_trim.angle_words(angle) + held}

    def data(self) -> dict[str, Any]:
        d = super().data()
        d["sheet_deg"] = round(units.rad_to_deg(self.target_angle), 1)
        return d


# ---------------------------------------------------------------------------
# Package 34: the ground tackle (spec M5 §18; decision 30)
# ---------------------------------------------------------------------------
#
# The anchor's evolutions, as Luce 1866 ch. XXI and XXXIV, Lever 1808 and Steel 1794 vol.
# II have them (the files under data/evolutions/ cite the pages). Each script works the
# ship's `GroundTackle` (`ship.parts.ground_tackle`): the anchors' states, the cable
# veered or hove in by the fathom at the file's rates; the physics of the cable's pull,
# the holding and the dragging is `physics/anchor.py`, and the World says the riding, the
# turn of the tide and an anchor dragging. The depth the anchor goes down in is the
# truth's (the World keeps `ship.extra["water_depth_m"]` up each minute: the chart's depth
# and the tide), which is what the lead in the chains calls as the cable runs.


def _tackle(ship: Ship) -> Any:
    from freesail.ship.parts import ground_tackle

    return ground_tackle(ship)


def _kedge_depth(ship: Ship, x_m: float, y_m: float) -> float | None:
    """The depth of water at a point of the ship's plane, by the chart and the tide now
    (package 68): where a kedge is let go, as the World reads an anchor's depth."""
    world = _world_of(ship)
    chart = getattr(world, "chart", None) if world is not None else None
    if world is None or chart is None:
        return None
    at = world.place_of_plane(x_m, y_m)
    d = chart.depth_at(at) if at is not None else None
    if d is None:
        return None
    return max(0.0, float(d) + float(getattr(world, "tide_height_m", 0.0)))


def _water_depth(ship: Ship) -> float | None:
    depth = ship.extra.get("water_depth_m")
    return None if depth is None else float(depth)


def _hawse(ship: Ship) -> tuple[float, float]:
    from freesail.physics.anchor import hawse_position

    return hawse_position(ship)


def _ground_speed(ship: Ship) -> float:
    """Her speed over the ground, metres a second."""
    from freesail.physics.integrate import water_velocity

    d = ship.dyn
    wx, wy = water_velocity(ship)
    ex, ey = units.heading_vector(d.heading)
    return math.hypot(d.u * ex + d.v * ey + wx, d.u * ey - d.v * ex + wy)


def _headway_over_ground(ship: Ship) -> float:
    """Her way along her head over the ground, metres a second (negative astern)."""
    from freesail.physics.integrate import water_velocity

    d = ship.dyn
    wx, wy = water_velocity(ship)
    ex, ey = units.heading_vector(d.heading)
    return d.u + wx * ex + wy * ey


def _fathoms_words(fathoms: float) -> str:
    from freesail.world.reckoning import number_words

    n = int(round(fathoms))
    return f"{number_words(n)} fathom{'s' if n != 1 else ''}"


def _depth_words(depth_m: float | None) -> str:
    from freesail.world.chart import fathoms_words

    return "no bottom" if depth_m is None else fathoms_words(depth_m)


def _cap(words: str) -> str:
    return words[:1].upper() + words[1:]


def _riding(ship: Ship, wind: Wind | None) -> str:
    from freesail.physics.anchor import riding_words

    state = ship.extra.get("tide_state")
    wind_from = wind.direction_from if wind is not None else float(ship.dyn.heading)
    return riding_words(ship, state, wind_from)


def _not_down(anchor: Any, riding: Any) -> str:
    """An anchor that is not down, beside the one she rides by: 'the small bower is a-cockbill,
    not down; she rides by the best bower'."""
    return f"{anchor.name} is {anchor.state.value}, not down; she rides by {riding.name}"


class _AnchorScript(Script):
    """What the anchor scripts share: the tackle found, the anchor named, the cable
    veered or hove by the fathom at a rate."""

    # the scope each other anchor had before its cable was veered to follow this one's
    # coming in (package 37f); a class default for a checkpoint from an earlier build
    followed: dict[str, float] | None = None

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.tackle = _tackle(ship)
        self.anchor: Any = None
        self.wind: Wind | None = None
        self.followed = None

    def holds(self) -> set[str]:
        return {self.ship.name}

    def goes_on_beside(self, mine: str, other: Any) -> bool:
        """Whether this work, its evolution `mine`, goes on beside `other` though both hold the ship
        (`Runner._in_the_way`, asked of work that waits): an order the game names to a ship whose
        anchor drags (`DRAGGING_ORDERS`), beside her coming to an anchor, while she drags
        (carried fault 185)."""
        return mine in DRAGGING_ORDERS and other.evo.id == "come_to_anchor" and self._drags()

    def _drags(self) -> bool:
        """Whether she drags by the last that was said of it: from "... is dragging" until "holds
        again" (`World._dragging`), which is ten minutes past the physics' own mark
        (`Anchor.dragging`; DRAG_HOLDS_AGAIN_S and DRAG_SETTLE_S). Read by that mark, an order she
        had been told to give waited out those ten minutes and was then dropped (the lead's nudge
        335). With no World, the physics' mark."""
        world = _world_of(self.ship)
        down = self.tackle.down()
        if world is None:
            return any(a.dragging for a in down)
        return any(a.id in world._dragging for a in down)

    def _no_tackle(self) -> str | None:
        if self.tackle is None or not self.tackle.anchors:
            return "she carries no ground tackle"
        return None

    def _named(self, words: Any) -> Any:
        anchor = self.tackle.by_words(words if isinstance(words, str) else None)
        return anchor

    def _worked(self) -> str | None:
        """The anchor an order to veer or heave in works: the one it names
        (`params["anchor"]`), which must be down, or the one she rides by. Sets
        `self.anchor`; returns the refusal in words, which name the anchor she rides by
        (package 37f: `veer the small bower to 80 fathoms` veered the best bower, and
        `weigh the small bower` weighed it, without a word)."""
        riding = self.tackle.riding_by()
        if riding is None:
            return self._none_down()
        named = self.params.get("anchor")
        if not named:
            self.anchor = riding
            return None
        anchor = self._named(named)
        if anchor is None:
            return f"no anchor aboard answers to '{named}'; she rides by {riding.name}"
        if not anchor.down:
            return _not_down(anchor, riding)
        self.anchor = anchor
        return None

    def _none_down(self) -> str:
        """No anchor down, in words: where one hangs at the bows, where (package 37k: in game 10
        `weigh the best bower` was answered "no anchor is down" with the best bower hanging at
        the bows after a belay)."""
        hanging = hanging_anchor(self.tackle, self.params.get("anchor"))
        if hanging is not None:
            return f"no anchor is down: {anchor_left_words(hanging)}"
        return "no anchor is down"

    def _still_down(self) -> str | None:
        """What work on an anchor down needs still true as it is taken up after lying held
        (`Script.standing`): the anchor it works still down, which its own going never changes
        and the world does (a cable parted while the work lay held, `physics.anchor`). In the
        beginning's words (`_worked`): no anchor down, or the anchor's state and the one she
        rides by. None while it is down, or before the work has an anchor."""
        if self.anchor is None or self.anchor.down:
            return None
        riding = self.tackle.riding_by()
        if riding is None:
            return self._none_down()
        return _not_down(self.anchor, riding)

    def _veer(self, dt: float, factor: float, target_m: float, rate_key: str) -> bool:
        """The cable veered toward `target_m` at the file's rate; True when there."""
        rate = units.fathoms_to_m(self.timing_value(rate_key, 1.0)) / max(factor, 1e-9)
        limit = min(target_m, units.fathoms_to_m(self.anchor.cable_fathoms))
        self.anchor.scope_m = min(limit, self.anchor.scope_m + rate * dt)
        return self.anchor.scope_m >= limit - 1e-6

    def _heave(self, dt: float, factor: float, target_m: float, rate_key: str) -> bool:
        """The cable hove in toward `target_m` at the capstan's rate; True when there."""
        rate = units.fathoms_to_m(self.timing_value(rate_key, 0.1)) / max(factor, 1e-9)
        self.anchor.scope_m = max(target_m, self.anchor.scope_m - rate * dt)
        return self.anchor.scope_m <= target_m + 1e-6

    def _follow(self, dt: float, factor: float) -> None:
        """Another anchor down while this one's cable comes in: its cable veered to
        follow (`_veer_to_follow`), and what it had out before remembered for the words.
        Without it a moored ship hove toward one anchor drags the other home (package
        37f: the review's table of the ground-tackle orders, run moored)."""
        others = [a for a in self.tackle.down() if a is not self.anchor]
        if not others:
            return
        if self.followed is None:
            self.followed = {a.id: a.scope_m for a in others}
        _veer_to_follow(
            self.ship, self.anchor, others, dt, factor, self.timing_value("veer_fathoms_per_s", 1.0)
        )

    def _followed_words(self) -> str:
        """'; the small bower's cable veered to ninety fathoms as it came in', or nothing."""
        said = []
        for a in self.tackle.down() if self.tackle is not None else []:
            before = (self.followed or {}).get(a.id)
            if before is not None and a.scope_m > before + units.fathoms_to_m(1.0):
                said.append(
                    f"{a.name}'s cable veered to {_fathoms_words(a.scope_fathoms)} as it came in"
                )
        return ("; " + "; ".join(said)) if said else ""

    def left_words(self) -> str | None:
        """'the best bower aweigh and hanging at the bows, to be let go again or catted
        and fished': where the work leaves the anchor (package 37k)."""
        if self.anchor is None:
            return None
        return anchor_left_words(self.anchor)

    def belayed(self) -> None:
        if self.anchor is not None:
            self.anchor.heaving = False  # the bars unshipped: she rides by it again

    def words(self) -> dict[str, Any]:
        anchor = self.anchor.name if self.anchor is not None else "the anchor"
        fathoms = self.anchor.scope_fathoms if self.anchor is not None else 0.0
        depth = self.anchor.depth_m if self.anchor is not None else _water_depth(self.ship)
        return {
            "anchor": anchor,
            "anchor_cap": _cap(anchor),
            "fathoms": _fathoms_words(fathoms),
            "depth": _depth_words(depth),
            "riding": _riding(self.ship, self.wind),
            "followed": self._followed_words(),
        }

    def data(self) -> dict[str, Any]:
        d = super().data()
        if self.anchor is not None:
            d["anchor"] = self.anchor.to_dict()
        return d


# The work that waits on at anchor when she comes to (package 45c): the boat's errand; and
# the order to weigh or unmoor given while the sail was furled (package 60: given by the new
# captain at his taking command, as she finished coming to under her late master, it was
# belayed with no word and she lay at anchor two hours), which is anchor work, not sail work. The
# boat's own place, veered astern or hoisted in (`veer the boat astern`, `hoist in the boat`), is
# boat work as her errand is, and goes when the hands are free (fault 81, the trunk's note at
# b37b133a: given while she came to, it was told "Not hands enough on deck to veer the boat
# astern" and was then gone as she brought up, with no word; the owner's "ghosted boat" again).
ANCHOR_WORK_KEPT = frozenset(
    {"send_boat", "weigh_anchor", "unmoor", "veer_boat_astern", "hoist_in_boat"}
)
# The orders the game names to a ship whose anchor drags (`core.world._dragging_advice`: "veer more
# cable; let go the small bower, or back her with the stream"). While she drags each is begun at
# once beside the coming to an anchor and by its hands (`_AnchorScript.goes_on_beside`), and one
# that waits behind another of them is not belayed as the coming-to ends (carried fault 185: each
# waited behind it a quarter of an hour, she driving, and was then dropped). While she does not
# drag, and as she gets under way, they are belayed in words with the rest (the lead's nudge 322:
# kept then too, she let an anchor go in the second she was under way, her sails set).
DRAGGING_ORDERS = frozenset({"veer_cable", "let_go_anchor", "back_anchor"})
# The work a post's leaving held (`Runner._hold`, the lead's ruling 11 of 2026-11-13) that coming to
# anchor or getting under way does not do away with, by its subject's class: the ship's own work
# (battening down, the cable, the kedge, the small arms) and her repairs (a spar cut away, fished
# or shifted, a wreck cleared, a line rove). It stays held and is taken up where it stood when the
# hands are piped down (`Runner._try_resume`), as the boat's errand waits on (the whole-change
# review of 80e703c7, sailing-1 and engine-1). The ship's work on her sails, all of them at once
# (furling all sail, loosing them to dry), is sail work and goes with it.
HELD_ON_AT_ANCHOR = frozenset({"ship", "spar", "part", "line"})
SAIL_WORK_OF_THE_SHIP = frozenset({"furl_all", "loose_sails_to_dry"})


def coming_to_anchor(ship: Ship) -> bool:
    """Whether her coming to anchor is in hand (`come to an anchor` begun and not yet ended with
    her sails furled): the boat's work waits for it (`_BoatPlaceScript.waits_yet`), and her way
    meanwhile is the come-to's and refuses none of it (`world.boats.veer_astern_refused`)."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return any(
        getattr(i.evo, "id", "") == "come_to_anchor" and not i.waiting
        for i in getattr(runner, "instances", None) or ()
    )


def _belay_held_work(
    ship: Ship, why: str = "she has come to her anchor", drags: bool = False
) -> None:
    """The sail work the manoeuvre belayed, or that waited its turn for hands while all
    hands were at the anchor, is not taken up at anchor (the runner resumes a manoeuvre's
    belayed work when all hands are done, decision 25; a sail half set when she came to
    anchor is furled with the rest and its order is done with, and a trim that waited
    finds no sail to trim). The boat's errand is not sail work and is anchor work: it
    waits on for its hands and goes when they are free (package 45c, the owner's ghosted
    boat: sent ashore at Guernsey while all hands brought her to, it was belayed here with
    no line, and the boat's state left 'hoisting out' for ever).

    The pause has two causes since the lead's ruling 11 (`Instance.held_for`): a manoeuvre's
    belay, which holds the step-list sail work in hand, and a post's leaving work under half its
    hands, which holds any work, scripted or not. Work a post's leaving held is belayed here only
    where it is sail work; the ship's own work and her repairs (`HELD_ON_AT_ANCHOR`) stay held and
    are taken up after the pipe-down. Read as decision 25's, a hatch half battened down by three
    and the master, the master gone to the conn for coming to anchor, was ended here without a word
    after its "Belayed battening down" had said it would be taken up (the whole-change review of
    80e703c7, sailing-1 and engine-1).

    What is belayed here is said in one line, with `why` ("Belayed setting the fore topsail,
    bracing the fore yard, bracing the fore topsail yard and 14 more: she has come to her
    anchor."): work told it waited for hands, or held to be taken up again, was otherwise gone
    with no word (fault 81, the trunk's note at b37b133a: never an accepted order dropped
    unsaid). `drags` is the coming-to's own, she having come to an anchor that drags: what the
    game names to such a ship is kept too (`DRAGGING_ORDERS`)."""
    from freesail.evolutions.runner import HELD_BY_POST, MAX_WORK_NAMED
    from freesail.orders.errors import join_names

    runner = ship.extra.get("evolutions")
    if runner is None or not hasattr(runner, "belay"):
        return

    anchor_work = ANCHOR_WORK_KEPT | DRAGGING_ORDERS if drags else ANCHOR_WORK_KEPT

    def kept(i: Any) -> bool:
        evo = getattr(i, "evo", None)
        if getattr(evo, "id", "") in anchor_work:
            return True
        if getattr(i, "paused", False) and getattr(i, "held_for", None) == HELD_BY_POST:
            cls = str((getattr(evo, "applies_to", None) or {}).get("class"))
            return cls in HELD_ON_AT_ANCHOR and getattr(evo, "id", "") not in SAIL_WORK_OF_THE_SHIP
        return False

    held = [
        i
        for i in runner.instances
        if (getattr(i, "paused", False) or getattr(i, "waiting", False)) and not kept(i)
    ]
    if not held:
        return
    belayed = runner.belay(ship, held)
    doings = list(dict.fromkeys(str(b["doing"]) for b in belayed))
    if doings:
        ship.note(
            "notable",
            "work.belayed",
            f"Belayed {join_names(doings, 'and', limit=MAX_WORK_NAMED)}: {why}.",
            ship.name,
            {"belayed": belayed},
        )


# The states of an anchor that can be let go (package 37k): at the bows, catted and
# fished; a-cockbill; hanging at the cat-head, catted and not fished ("suspended at the
# cat-head by its stopper, ready to be sunk from the bow at a moment's warning", Falconer
# 1780, ANCHOR a cock-bill); and aweigh, broken out and hanging by its cable under the
# hawse, which is let go by letting the cable run. In game 10 the best bower was left
# aweigh by a belay of getting under way and every order to let it go was refused ("the
# best bower is aweigh") until it had been catted and fished, fourteen minutes; an
# anchor hanging at the bows is the one that can be let go soonest.
LET_GO_STATES = ("at the bows", "a-cockbill", "aweigh", "catted")


def can_let_go(anchor: Any) -> bool:
    return anchor.state.value in LET_GO_STATES


def hanging_anchor(tackle: Any, named: Any = None) -> Any:
    """The anchor the words name if it hangs at the bows (aweigh or catted), else the
    first that does when none is named; None when none does."""
    from freesail.ship.parts import AnchorState

    hanging = (AnchorState.AWEIGH, AnchorState.CATTED)
    if named:
        anchor = tackle.by_words(named if isinstance(named, str) else None)
        return anchor if anchor is not None and anchor.state in hanging else None
    return next((a for a in tackle.anchors if a.state in hanging), None)


def anchor_left_words(anchor: Any) -> str:
    """Where an anchor is, in the forecastle's words, for a belay's line and a refusal
    (package 37k): 'the best bower on the bottom with forty fathoms of cable out'; 'the
    best bower aweigh and hanging at the bows, to be let go again or catted and fished';
    'the best bower at the cat-head, not yet fished, ready to let go'; 'the best bower
    catted and fished'."""
    from freesail.ship.parts import AnchorState

    name = anchor.name
    state = anchor.state
    if state is AnchorState.DOWN:
        return f"{name} on the bottom with {_fathoms_words(anchor.scope_fathoms)} of cable out"
    if state is AnchorState.AWEIGH:
        where = "off the ground under the bows" if anchor.ground_x is not None else "at the bows"
        return f"{name} aweigh and hanging {where}, to be let go again or catted and fished"
    if state is AnchorState.CATTED:
        return f"{name} at the cat-head, not yet fished, ready to let go"
    if state is AnchorState.STOWED:
        return f"{name} catted and fished"
    if state is AnchorState.READY:
        return f"{name} a-cockbill, ready to let go"
    return f"{name} {state.value}"


def _let_go(ship: Ship, anchor: Any, depth_m: float) -> None:
    """The anchor let go where the hawse is: on the bottom, the cable out to the depth,
    the ground the chart's bottom note."""
    from freesail.ship.parts import AnchorState

    hx, hy = _hawse(ship)
    anchor.state = AnchorState.DOWN
    anchor.ground_x, anchor.ground_y = hx, hy
    anchor.depth_m = depth_m
    anchor.scope_m = depth_m
    if end_lying_to(ship):
        # brought to her anchor she is hove to no longer (package 37f): the record
        # cleared and the helm righted
        ship.dyn.helm_mode = HelmMode.RUDDER
        ship.dyn.target_rudder = 0.0
    anchor.bottom = str(ship.extra.get("bottom", "") or "")
    anchor.taut = False
    anchor.dragging = False
    anchor.cable_load_kn = 0.0
    anchor.drag_s = anchor.hold_s = anchor.drag_m = anchor.moved_m = 0.0
    # she is not yet brought up by it: the evolution says when she is, or the World
    # (`World._say_brought_up`, for an anchor let go by itself)
    anchor.brought_up = False


def _scope_wanted(ship: Ship, anchor: Any, depth_m: float, fathoms: Any) -> float:
    from freesail.physics.anchor import scope_wanted_m

    if fathoms:
        return units.fathoms_to_m(float(fathoms))
    return scope_wanted_m(depth_m)


def _scope_plan(anchor: Any, depth_m: float, fathoms: Any) -> tuple[float, str]:
    """The cable an anchor let go in this depth will be given, metres, and the words for
    it as the anchor goes (package 37f; the owner's ruling of 2026-10-07: `let go` keeps
    veering the scope the depth wants, says the figure as it lets go, and takes a number
    when one is given): 'veering to a hundred and thirty fathoms, five times the depth';
    'veering to forty-five fathoms and no further'; or all the cable she has to it, when
    the depth wants more."""
    from freesail.physics.anchor import RIDING_SCOPE_PER_DEPTH, scope_wanted_m
    from freesail.world.reckoning import number_words

    whole_m = units.fathoms_to_m(anchor.cable_fathoms)
    if fathoms:
        target = min(units.fathoms_to_m(float(fathoms)), whole_m)
        return target, f"veering to {_fathoms_words(units.m_to_fathoms(target))} and no further"
    wanted = scope_wanted_m(depth_m)
    times = number_words(int(round(RIDING_SCOPE_PER_DEPTH)))
    if wanted > whole_m + 1e-6:
        return whole_m, (
            f"veering all the cable bent to it, {_fathoms_words(anchor.cable_fathoms)}, "
            f"where {times} times the depth wants {_fathoms_words(units.m_to_fathoms(wanted))}"
        )
    return wanted, (
        f"veering to {_fathoms_words(units.m_to_fathoms(wanted))}, {times} times the depth"
    )


def _low_water_warning(ship: Ship, depth_m: float) -> str | None:
    """'By the master's tide there will be two fathoms here at low water, and she draws
    eleven feet.': the warning as an anchor goes, when the water the lead finds less the
    fall the master reckons to low water (his own tide by the epitome, never the
    world's) is less than her draught; else None (package 37f; the review's 5.8:
    "Nothing checks depth against draught")."""
    world = _world_of(ship)
    nav = getattr(world, "navigation", None)
    fall = getattr(nav, "tide_height_by_master_m", None)
    if fall is None:
        return None
    at_low = depth_m - float(fall())
    draught = float(ship.hull.spec.draught_m)
    if at_low >= draught:
        return None
    feet = int(round(units.m_to_feet(draught)))
    there = "no water" if at_low <= 0.0 else _depth_words(at_low)
    return (
        f"By the master's tide there will be {there} here at low water, and she draws {feet} feet."
    )


def _anchoring_warnings(
    ship: Ship, anchor: Any, depth_m: float, scope_m: float, fathoms: Any = None
) -> None:
    """The notable lines as an anchor goes: the scope when it is more than the cable she
    has, the swinging room on the scope to be veered, and the water at low water against
    her draught."""
    for kind, text in (
        ("anchor.depth_warning", _deep_road_warning(depth_m)),
        ("anchor.scope_warning", _cable_warning(anchor, depth_m, fathoms)),
        ("anchor.scope_warning", _scope_warning(ship, anchor, depth_m, scope_m)),
        ("anchor.depth_warning", _low_water_warning(ship, depth_m)),
    ):
        if text:
            ship.note("notable", kind, text, ship.name, {})


# The deep road (package 37k; the review's G8, game 10: the cutter anchored twice in 45
# to 48 fathoms with nearly the whole of her best bower's cable out, and the officer's
# `let go the small bower` in the same water was refused). What the period did:
# Falconer 1780, ANCHOR-ground, "a bottom which is neither too deep, too shallow, nor
# rocky; as in the first the cable bears too nearly perpendicular, and is thereby apt to
# jerk the anchor out of the ground"; Luce 1866, ch. XXXIV, p. 568, three times the depth
# the old rule of scope and five or six the safer; Luce 1884, ch. XXXIV, "Always
# double-bitt before anchoring in deep water, as at Madeira, and similar anchorages",
# deep water being the exception he names; and the directions this game's charts are
# drawn from put the roads of these waters in three to seventeen fathoms (Carrick Road
# seven to seventeen, St Just Pool fourteen or fifteen, Bertheaume eight to twelve, the
# Bay of Brest eight to sixteen, St Mary's Road four and five). The rule: an anchor is
# not let go where its whole cable gives under three times the depth (`_too_deep`, the
# old rule's scope, the least a ship rides by; the refusal names an anchor whose cable
# would reach), and past `DEEP_ROAD_FATHOMS` the anchor goes with a notable warning that
# this is no road (`_deep_road_warning`). Twenty fathoms: deeper than any road of the
# directions, by three; judgement.
DEEP_ROAD_FATHOMS = 20.0


def cannot_anchor(
    ship: Ship, anchor: Any, depth_m: float | None, where: str = "here"
) -> str | None:
    """Can she anchor here by this anchor in this depth: the one answer the let-go
    evolutions and a ship woken at her anchor ask (package 60, the lead's fourth round: one
    question, one answer): None where she can; else why, in the forecastle's words: no anchor
    that can be let go, the anchor lost or not ready, no bottom here, or the ground too deep
    for her cable (`_too_deep`). The evolutions' own checks before it (no tackle, at anchor
    already, aground, an anchor named that she has not) stay theirs."""
    from freesail.ship.parts import AnchorState, ground_tackle

    if anchor is None:
        return "she has no anchor that can be let go"
    if anchor.state is AnchorState.LOST:
        return f"{anchor.name} is lost"
    if not can_let_go(anchor):
        return f"{anchor.name} is {anchor.state.value}"
    if depth_m is None:
        return "no bottom here to anchor in"
    return _too_deep(ground_tackle(ship), anchor, depth_m, where)


def _too_deep(tackle: Any, anchor: Any, depth_m: float, where: str) -> str | None:
    """'no anchoring ground here: forty-four fathoms and a half, and the small bower's
    hundred and twenty fathoms of cable give less than three times the depth, the least
    she will ride by; the best bower has two hundred and forty': the refusal when the
    anchor's whole cable is under three times the depth (Luce's old rule of scope;
    Falconer's ground too deep), naming an anchor whose cable would reach; else None."""
    from freesail.physics.anchor import SHORT_SCOPE_PER_DEPTH
    from freesail.world.reckoning import number_words

    def reaches(a: Any) -> bool:
        return depth_m <= units.fathoms_to_m(a.cable_fathoms) / SHORT_SCOPE_PER_DEPTH

    if reaches(anchor):
        return None
    times = number_words(int(round(SHORT_SCOPE_PER_DEPTH)))
    cable = _fathoms_words(anchor.cable_fathoms)
    why = (
        f"no anchoring ground {where}: {_depth_words(depth_m)}, and {anchor.name}'s {cable} "
        f"of cable give less than {times} times the depth, the least she will ride by"
    )
    other = next(
        (
            a
            for a in (tackle.anchors if tackle is not None else ())
            if a is not anchor and can_let_go(a) and reaches(a)
        ),
        None,
    )
    if other is not None:
        why += f"; {other.name} has {_fathoms_words(other.cable_fathoms)}"
    return why


def _deep_road_warning(depth_m: float) -> str | None:
    """'Forty-five fathoms is deep water to anchor in: the roads lie in seventeen fathoms
    and less, and here she rides on a steep cable and will be long heaving it in.': the
    warning as an anchor goes in more than `DEEP_ROAD_FATHOMS`; else None."""
    if units.m_to_fathoms(depth_m) <= DEEP_ROAD_FATHOMS:
        return None
    return (
        f"{_cap(_depth_words(depth_m))} is deep water to anchor in: the roads lie in "
        "seventeen fathoms and less, and here she rides on a steep cable and will be long "
        "heaving it in."
    )


def _cable_warning(anchor: Any, depth_m: float, fathoms: Any) -> str | None:
    """'The best bower has a hundred and twenty fathoms of cable bent to it, and five
    times the depth wants a hundred and thirty: she will have all of it and no more.':
    the warning when the scope ordered, or the scope the depth wants, is more than the
    cable she has; else None (package 37f, item 7)."""
    from freesail.physics.anchor import RIDING_SCOPE_PER_DEPTH, scope_wanted_m
    from freesail.world.reckoning import number_words

    whole = float(anchor.cable_fathoms)
    if fathoms:
        asked = float(fathoms)
        why = f"{_fathoms_words(asked)} were ordered"
    else:
        asked = units.m_to_fathoms(scope_wanted_m(depth_m))
        times = number_words(int(round(RIDING_SCOPE_PER_DEPTH)))
        why = f"{times} times the depth wants {_fathoms_words(asked)}"
    if asked <= whole + 0.5:
        return None
    return (
        f"{_cap(anchor.name)} has {_fathoms_words(whole)} of cable bent to it, and {why}: "
        "she will have all of it and no more."
    )


# A ship at anchor swings about it with the wind and the tide: the circle's radius is the
# cable along the ground and her own length. The scope is warned of when the circle comes
# within this of the nearest land, as the lookout judges it (package 37f; a cable: the
# brief's figure, the least a prudent officer leaves under his stern).
SWINGING_ROOM_M = units.CABLE


def _scope_warning(ship: Ship, anchor: Any, depth_m: float, scope_m: float) -> str | None:
    """'With a hundred and thirty fathoms out she will swing within a cable of the land to
    the northward.': the warning as the scope is said, when her swinging circle on that
    scope comes within `SWINGING_ROOM_M` of the nearest land by the lookout's judgement
    (his distance by estimation, never the chart's), else None. In game 9 the officer
    veered a hundred and twenty-eight fathoms in a berth two cables from the shore."""
    from freesail.world.reckoning import ward_words

    world = _world_of(ship)
    lookout = getattr(world, "lookout", None)
    if lookout is None:
        return None
    land = lookout.nearest_land(float(ship.dyn.heading))
    if not land:
        return None
    along = math.sqrt(max(scope_m * scope_m - depth_m * depth_m, 0.0))
    room = float(land["metres"]) - (along + ship.hull.length)
    if room >= SWINGING_ROOM_M:
        return None
    toward = units.parse_compass_point(str(land.get("bearing") or ""))
    where = f" {ward_words(toward)}" if toward is not None else ""
    out = _fathoms_words(units.m_to_fathoms(scope_m))
    how = "onto" if room <= 0.0 else "within a cable of"
    return f"With {out} out she will swing {how} the land{where}."


# The water a master wants under her keel at low water where he lets go (package 43b; the
# trade trial's schooner decided in five fathoms by the chart and let go five minutes and
# four cables on in two and a half, and took the ground aft riding to the ebb): a fathom,
# judgement ("good ground" in the period's words is a depth she rides in at every state of
# the tide; Falconer 1780, ANCHOR-ground: "neither too deep, too shallow, nor rocky").
UNDER_KEEL_AT_LOW_M = units.FATHOM
# Standing back for good water (package 43b): she is given this long to come back to the
# water of the sounding that decided the anchorage before the let-go is refused.
STAND_BACK_TIMEOUT_S = 600.0
# ...and stands back a minute at least before the place of that sounding rounds her to
# again (judgement: a cable and more at three knots).
STAND_BACK_LEAST_S = 60.0


def too_little_water(ship: Ship, depth_m: float) -> str | None:
    """The cast before the let-go (package 43b): 'the lead gives four fathoms and a half;
    by the master's tide two fathoms at low water, and she draws eleven feet' when the
    water the lead finds, less the fall the master reckons to low water (his own tide,
    `_low_water_warning`'s), leaves her less than `UNDER_KEEL_AT_LOW_M` under her keel;
    else None. With no master's tide to reckon by, None."""
    world = _world_of(ship)
    nav = getattr(world, "navigation", None)
    fall = getattr(nav, "tide_height_by_master_m", None)
    if fall is None:
        return None
    at_low = depth_m - float(fall())
    draught = float(ship.hull.spec.draught_m)
    if at_low >= draught + UNDER_KEEL_AT_LOW_M:
        return None
    feet = int(round(units.m_to_feet(draught)))
    there = "no water" if at_low <= 0.0 else _depth_words(at_low)
    return (
        f"the lead gives {_depth_words(depth_m)}; by the master's tide {there} at low water, "
        f"and she draws {feet} feet"
    )


def _lateens_that_bring_her_to(ship: Ship) -> list[Sail]:
    """The whole lateens set on her aftermost mast, another mast forward of it: her mizen, kept as
    she rounds to her anchor to bring her head to the wind, as a ship's spanker is (Luce 1866 p.
    569) and a lugger's mizen, and brailed up when her cable is veered (carried fault 181)."""
    masts = [sp for sp in ship.spars.values() if sp.cls == "mast"]
    if len(masts) < 2:
        return []
    aftermost = min(masts, key=lambda m: m.x_m)
    return [sl for sl in whole_lateens(ship) if ship.mast_of(sl) is aftermost]


def _clew_up_words(ship: Ship, sails: list[Sail]) -> str:
    """What is taken in as she rounds to her anchor, in her rig's own words. A ship that carries
    no whole lateen: Luce's words, as they always were. One that does (the tartane, the polacre,
    the xebec) is told the sails that come in, and no others: her square sails clewed up, her head
    sails hauled down, her lateens brailed up (carried fault 181; before, she was told of topsail
    sheets and a jib whatever she carried, and every lateen stayed set to the furl)."""
    if not any(is_whole_lateen(sl) for sl in ship.sails.values()):
        return "Let go the topsail sheets; clew up; haul down the jib."
    told = [
        ("clew up", [sl for sl in sails if sl.cls == "square"]),
        ("haul down", [sl for sl in sails if sl.cls == "jibheaded"]),
        ("brail up", [sl for sl in sails if is_whole_lateen(sl)]),
    ]
    words = "; ".join(f"{do} {sails_listed(ship, these)}" for do, these in told if these)
    return f"{_cap(words)}." if words else ""


class ComeToAnchorScript(_AnchorScript):
    """Come to an anchor as Luce has it (data/evolutions/come_to_anchor.yaml).

    Package 43b (the trade trial's grounding, package 43's strict expected failure): the
    lead is cast again before the let-go. Where the water, less the master's fall to low
    water, leaves her under a fathom beneath her keel (`too_little_water`), the anchor is
    not let go: she stands back for the water of the sounding that decided the anchorage,
    her topsails and head sails sheeted home again, and rounds to there; a second cast as
    short refuses the let-go in words, as a master would."""

    let_go_depth: float | None = None  # "in twelve fathoms": the depth to let go in, metres
    # package 43b: where the anchorage was decided (the plane's metres) and its water, the
    # sails taken in to round to, and whether she has stood back for good water once
    decided_at: tuple[float, float] | None = None
    decided_depth: float | None = None
    rounded_in: tuple[str, ...] = ()
    stood_back = False

    # the stroke her sweeps were pulled at when the men lay on them for this work, and whether the
    # deck has been told her helm is kept for it over another course
    swept = 0.0
    kept_told = False

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.target: float = 0.0
        self.heading_target: float | None = None
        self.swing: YardSwing | None = None
        self.phase_t = 0.0

    def wants_her_stopped(self) -> str:
        """From the order, but not while she stands on for the water he named, nor back for it."""
        if self.phase in ("ready", "stand_on", "stand_back"):
            return ""
        return "she is coming to her anchor"

    def check(self, words: dict[str, Any]) -> str | None:
        if (why := self._no_tackle()) is not None:
            return why
        if self.tackle.at_anchor():
            riding = self.tackle.riding_by()
            return f"she is at anchor already, riding by {riding.name}"
        if self.ship.extra.get("aground"):
            return "she is aground"
        self.anchor = self._named(self.params.get("anchor"))
        if self.anchor is None:
            return f"no anchor aboard answers to '{self.params.get('anchor')}'"
        depth = _water_depth(self.ship)
        wanted = self.params.get("depth_fathoms")
        if wanted and depth is not None and can_let_go(self.anchor):
            # "come to an anchor in twelve fathoms": the depth to let go in, as the primer
            # has it; she stands on until the lead calls it (package 37f)
            self.let_go_depth = units.fathoms_to_m(float(wanted))
            depth = self.let_go_depth
        if why := cannot_anchor(self.ship, self.anchor, depth, "there" if wanted else "here"):
            return why
        whole = units.fathoms_to_m(self.anchor.cable_fathoms)
        scope = self.params.get("fathoms")
        if scope and units.fathoms_to_m(float(scope)) < depth:
            return (
                f"{_fathoms_words(float(scope))} of cable will not reach the bottom in "
                f"{_depth_words(depth)}"
            )
        if scope and units.fathoms_to_m(float(scope)) > whole + 1e-6:
            return (
                f"{self.anchor.name} has but {_fathoms_words(self.anchor.cable_fathoms)} of "
                f"cable bent to it"
            )
        return None

    def begin(self, words: dict[str, Any]) -> None:
        ship = self.ship
        depth = _water_depth(ship)
        self.decided_at = (float(ship.dyn.x), float(ship.dyn.y))
        self.decided_depth = depth
        if self.let_go_depth is not None and (depth is None or depth > self.let_go_depth):
            self.phase = "stand_on"
            self.phase_t = 0.0
            self.note(
                f"Stand on until the lead calls {_depth_words(self.let_go_depth)}; the anchor "
                "clear for letting go."
            )
            return
        self._shorten_sail()

    def _shorten_sail(self) -> None:
        ship = self.ship
        self.phase = "shorten_sail"
        self.phase_t = 0.0
        light = [
            sl
            for sl in ship.sails.values()
            if sl.is_set and (sl.cls == "studding" or _is_upper_square(ship, sl))
        ]
        taken = light + [sl for sl in lowest_square_sails(ship) if sl.is_set]
        for sl in taken:
            sl.state = SailState.IN_THE_GEAR
        if any(is_whole_lateen(sl) for sl in ship.sails.values()):
            if taken:  # her square sails by name (carried fault 181): she has no studding sails
                self.note(f"Haul taut! Clew up {sails_listed(ship, taken)}.")
        elif light or any(True for _ in lowest_square_sails(ship)):
            self.note("Haul taut! In studding sails, royals and topgallants; up courses.")

    def _stand_back(self, short: str) -> bool:
        """Too little water at the let-go (package 43b): the topsails and the head sails
        taken in to round to are sheeted home again and she stands back for the water of
        the sounding that decided the anchorage. False when there is no such place to go
        back to (an anchoring with no sounding at its start)."""
        from freesail.evolutions.sweep_scripts import give_way_again

        if self.decided_at is None or self.decided_depth is None:
            return False
        if too_little_water(self.ship, self.decided_depth):
            return False  # the water she decided in was as short: nothing to go back to
        ship = self.ship
        self.stood_back = True
        self.phase = "stand_back"
        self.phase_t = 0.0
        give_way_again(ship, self.swept)
        set_again = []
        for sid in self.rounded_in:
            sl = ship.sails.get(sid)
            if sl is not None and sl.state is SailState.IN_THE_GEAR and not sl.wrecked:
                sl.state = SailState.SET
                set_again.append(sl)
        heads = [sl for sl in set_again if sl.cls == "jibheaded"]
        if heads:
            draw_sheets(ship, heads)
        dyn = ship.dyn
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = self._bearing_to_decided()
        dyn.steady = False
        home = "Sheet home again; stand back"
        if any(is_whole_lateen(sl) for sl in ship.sails.values()):  # carried fault 181
            again = f"Set {sails_listed(ship, set_again)} again; " if set_again else ""
            home = _cap(f"{again}stand back")
        self.note(
            f"Belay the anchor: {short}. {home} for "
            f"{_depth_words(self.decided_depth)}, where the lead called the ground good."
        )
        return True

    def _bearing_to_decided(self) -> float:
        assert self.decided_at is not None
        dx = self.decided_at[0] - float(self.ship.dyn.x)
        dy = self.decided_at[1] - float(self.ship.dyn.y)
        return units.wrap_2pi(math.atan2(dx, dy))

    def _standing_back(self, wind: Wind) -> None:
        """Back for good water: rounded to again where the lead gives it, or at the place
        of the sounding that decided; refused after `STAND_BACK_TIMEOUT_S`."""
        ship = self.ship
        assert self.decided_at is not None
        dx = self.decided_at[0] - float(ship.dyn.x)
        dy = self.decided_at[1] - float(ship.dyn.y)
        depth = _water_depth(ship)
        good = depth is not None and too_little_water(ship, depth) is None
        # back at the place of the sounding that decided, after a minute of standing back
        # at least (a let-go refused within a cable of it would otherwise round her to
        # again where she lies, in the same short water)
        back = math.hypot(dx, dy) <= units.CABLE and self.phase_t >= STAND_BACK_LEAST_S
        if good or back:
            for sid in self.rounded_in:
                sl = ship.sails.get(sid)
                if sl is not None and sl.is_set:
                    sl.state = SailState.IN_THE_GEAR
            self.phase = "round_to"
            self.phase_t = 0.0
            self.heading_target = self._stronger(wind)
            dyn = ship.dyn
            dyn.helm_mode = HelmMode.HEADING
            dyn.target_heading = self.heading_target
            dyn.steady = False
            told = "Clew up; haul down the jib."
            if any(is_whole_lateen(sl) for sl in ship.sails.values()):  # carried fault 181
                again = [ship.sails[sid] for sid in self.rounded_in if sid in ship.sails]
                told = _clew_up_words(ship, again)
            helm = f"{told} Helm down for {units.point_name(self.heading_target)}.".lstrip()
            self.note(f"The lead calls {_depth_words(depth)}. {helm}")
            return
        ship.dyn.target_heading = math.atan2(dx, dy) % (2.0 * math.pi)
        if self.phase_t >= STAND_BACK_TIMEOUT_S:
            self.fail(
                f"she could not get back to the water she decided in; {_depth_words(depth)} here"
            )

    def _swept_in_light_airs(self, wind: Wind) -> bool:
        from freesail.evolutions.sweep_scripts import LIGHT_AIR_KN

        return self.swept > 0.0 and units.ms_to_knots(wind.speed) <= LIGHT_AIR_KN

    def _keep_her_helm_down(self, wind: Wind) -> None:
        """Pulled by her sweeps in a calm, it is not her sails that drive her: she is rounded to at
        once, while the hands shorten sail, and loses her way in the turn (package 90, A7). And her
        helm is kept so, as it is when she stands back: with the pilot's next course taken, or her
        captain's next leg, she never came to, and the flood set her over the banks."""
        dyn = self.ship.dyn
        if self.heading_target is None:
            self.heading_target = self._stronger(wind)
            self.note(f"Helm down for {units.point_name(self.heading_target)}.")
        elif dyn.helm_mode is HelmMode.HEADING and dyn.target_heading == self.heading_target:
            return
        elif not self.kept_told:
            self.kept_told = True
            point = units.point_name(self.heading_target)
            self.note(f"She is coming to her anchor: her helm is kept for {point}.")
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = self.heading_target
        dyn.steady = False

    def _stronger(self, wind: Wind) -> float:
        """The heading to come to: the stream's if it runs stronger than
        `stem_tide_kn`, else the wind's (Luce 1866 ch. XXXIV, p. 573). In the light air she was
        pulled in by her sweeps a stream is the stronger from `stem_tide_calm_kn`: rounded to for
        the wind, three of twelve sent into Falmouth on the flood were set on the banks."""
        from freesail.physics.integrate import water_velocity

        calm = self._swept_in_light_airs(wind)
        stem_kn = self.timing_value(
            *(("stem_tide_calm_kn", 0.2) if calm else ("stem_tide_kn", 1.5))
        )
        wx, wy = water_velocity(self.ship)
        stream_kn = units.ms_to_knots(math.hypot(wx, wy))
        if stream_kn >= stem_kn:
            # head to the stream: the way it comes from
            return units.wrap_2pi(math.atan2(-wx, -wy))
        return units.wrap_2pi(wind.direction_from)

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        self.phase_t += dt
        self.wind = wind
        ship = self.ship
        dyn = ship.dyn
        from freesail.evolutions.sweep_scripts import no_wind_to_mind

        if self.phase == "stand_on":
            depth = _water_depth(ship)
            assert self.let_go_depth is not None
            if depth is not None and depth <= self.let_go_depth:
                self.note(f"The lead calls {_depth_words(depth)}.")
                self._shorten_sail()
            elif self.phase_t >= self.timing_value("stand_on_timeout_s", 3600.0):
                self.fail(
                    f"the lead has not called {_depth_words(self.let_go_depth)} in an hour's "
                    f"standing on; {_depth_words(depth)} here"
                )
            return
        if self.phase in ("shorten_sail", "round_to") and self.swept and no_wind_to_mind(ship):
            self._keep_her_helm_down(wind)
        if self.phase == "shorten_sail":
            if self.phase_t >= self.timing_value("clew_up_s", 150.0) * factor:
                self.phase = "round_to"
                self.phase_t = 0.0
                self.heading_target = self._stronger(wind)
                dyn.helm_mode = HelmMode.HEADING
                dyn.target_heading = self.heading_target
                dyn.steady = False
                # the topsails clewed up and the jib hauled down as she comes to; the
                # spanker kept to bring her up (Luce p. 569); a lugger's dipping lugs lowered,
                # her mizen kept (package 43b); a settee in its gear too, which for it is
                # clewed up with its yard aloft (package 75; Ext §5.8); a whole lateen brailed
                # up, the mizen lateen kept to bring her to (carried fault 181)
                # Pulled in by her sweeps in a light air none is kept: her rudder brings her to, and
                # heading the stream, the wind aft, her driver pulled her on at near a knot
                calm = self._swept_in_light_airs(wind)
                kept = [] if calm else _lateens_that_bring_her_to(ship)
                driving = [
                    sl for sl in ship.sails.values() if calm and sl.is_set and sl.cls == "gaff"
                ]
                rounded_in = []
                for sl in ship.sails.values():
                    if sl.is_set and (
                        sl.cls == "square"
                        or sl.cls == "jibheaded"
                        or (sl.cls == "lug" and (sl.dipping or bool(sl.sheeted_to)))
                        or (is_whole_lateen(sl) and sl not in kept)
                        or sl in driving
                    ):
                        sl.state = SailState.IN_THE_GEAR
                        rounded_in.append(sl.id)
                self.rounded_in = tuple(rounded_in)
                # the sail work waiting for hands finds no sail now
                _belay_held_work(ship, "she is coming to her anchor")
                told = _clew_up_words(ship, [ship.sails[sid] for sid in rounded_in])
                if driving:
                    told = f"{told.rstrip('.')}; brail up {sails_listed(ship, driving)}."
                if calm:  # her helm is down already
                    self.note(told)
                    return
                self.note(f"{told} Helm down for {units.point_name(self.heading_target)}.".lstrip())
            return
        if self.phase == "round_to":
            depth = _water_depth(ship)
            way = _headway_over_ground(ship)
            timeout = self.timing_value("lose_way_timeout_s", 420.0)
            if way <= 0.3 or self.phase_t >= timeout:
                if depth is None:
                    self.fail("no bottom here to anchor in")
                    return
                short = too_little_water(ship, depth)
                if short and self.let_go_depth is None:
                    if not self.stood_back and self._stand_back(short):
                        return
                    self.fail(f"{short}; too little water to let go in")
                    return
                self.phase = "veer"
                self.phase_t = 0.0
                _let_go(ship, self.anchor, depth)
                self.target, plan = _scope_plan(self.anchor, depth, self.params.get("fathoms"))
                self.note(
                    f"Stand clear of the cable; stream the buoy; let go {self.anchor.name}! "
                    f"Let go in {_depth_words(depth)}."
                )
                ship.note(
                    "notable",
                    "ship.anchored",
                    f"{_cap(self.anchor.name)} let go in {_depth_words(depth)}; {plan}.",
                    ship.name,
                    {
                        "anchor": self.anchor.to_dict(),
                        "scope_fathoms": round(units.m_to_fathoms(self.target), 1),
                    },
                )
                _anchoring_warnings(
                    ship, self.anchor, depth, self.target, self.params.get("fathoms")
                )
            return
        if self.phase == "stand_back":
            self._standing_back(wind)
            return
        if self.phase == "veer":
            if self._veer(dt, factor, self.target, "veer_fathoms_per_s"):
                self.phase = "brought_up"
                self.phase_t = 0.0
                drivers = after_gaff_sails(ship)
                lateens = _lateens_that_bring_her_to(ship)
                for sl in drivers + lateens:
                    if sl.is_set:
                        sl.state = SailState.IN_THE_GEAR
                driver = driver_words(ship, drivers)
                if any(sl.id in self.rounded_in for sl in after_gaff_sails_all(ship) + lateens):
                    driver = ""  # in already: she rounded to without it (`_swept_in_light_airs`)
                elif lateens and not drivers:
                    driver = sails_listed(ship, lateens)
                brail = f"; brail up {driver}" if driver else ""
                if not drivers and any(sl.settee for sl in after_gaff_sails_all(ship)):
                    # a settee, her after sail, was clewed up aloft with the square sails as
                    # she rounded to (package 75; Ext §5.8): there is no driver to brail up
                    brail = ""
                self.note(f"Veered to {_fathoms_words(self.anchor.scope_fathoms)}{brail}.")
            return
        if self.phase == "brought_up":
            settled = self.anchor.taut and _ground_speed(ship) < 0.3
            if settled or self.phase_t >= self.timing_value("settle_s", 240.0):
                self.phase = "furl"
                self.phase_t = 0.0
                dyn.helm_mode = HelmMode.RUDDER
                dyn.target_rudder = 0.0
                yards = working_yards(ship)
                self.swing = YardSwing(
                    yards, [0.0 for _ in yards], self.timing_value("furl_s", 600.0)
                )
                self.anchor.brought_up = True  # the evolution's own line says so
                # the yards squared only where she has a braced yard (package 90, A2: the
                # lugger was told to square hers before it). Read from the yards crossed, not the
                # square sails set (A2's second pass, `braces_worked`, read under sail): this is
                # the furl's line, which squares every yard and furls every sail not furled, and
                # every square sail is clewed up by now ("Let go the topsail sheets; clew up"),
                # so that a reading of the sails set would drop it from every rig of head yards
                # alone, a topsail schooner's whose topsail is in its gear to be furled among them
                square = "; square the yards" if yards else ""
                self.note(f"Brought up. Stations for furling sail{square}.")
            return
        if self.phase == "furl":
            if self.swing is not None:
                self.swing.advance(dt, factor)
            if self.phase_t >= self.timing_value("furl_s", 600.0) * factor:
                for sl in ship.sails.values():
                    if (
                        sl.state
                        in (
                            SailState.SET,
                            SailState.IN_THE_GEAR,
                            SailState.LOOSED,
                            SailState.SHEETED,
                            SailState.GOOSE_WINGED,
                        )
                        and not sl.wrecked
                    ):
                        sl.state = SailState.FURLED
                _belay_held_work(ship, drags=self._drags())
                self.finish()

    def remaining_s(self) -> float:
        return (
            max(0.0, self.timing_value("furl_s", 600.0) - self.phase_t)
            if self.phase == "furl"
            else 600.0
        )


def _is_upper_square(ship: Ship, sail: Any) -> bool:
    """A square sail above the topsails: on a topgallant or royal yard, by its level
    (`Ship.yard_level`; package 90, A5)."""
    if sail.cls != "square":
        return False
    yard = ship.yard_of(sail)
    return yard is not None and ship.yard_level(yard) >= 2


class LetGoAnchorScript(_AnchorScript):
    """Let go an anchor where she is (data/evolutions/let_go_anchor.yaml). It veers the
    scope the depth wants, five times the depth, and its first line says the figure; with
    a number (`let go the best bower and veer to 45 fathoms`) it veers to that and no
    further (package 37f; the owner's ruling of 2026-10-07: the officer of game 9 met the
    scope as a veer that "ran past its number")."""

    # class defaults for the fields package 37f added (a checkpoint from an earlier build)
    plan = ""
    depth0: float | None = None
    warned = True

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.target = 0.0
        self.plan = ""
        self.depth0: float | None = None
        self.warned = False

    def wants_her_stopped(self) -> str:
        return "her anchor is let go"

    def check(self, words: dict[str, Any]) -> str | None:
        if (why := self._no_tackle()) is not None:
            return why
        if self.ship.extra.get("aground"):
            return "she is aground"
        self.anchor = self._named(self.params.get("anchor"))
        if self.anchor is None:
            return f"no anchor aboard answers to '{self.params.get('anchor')}'"
        from freesail.ship.parts import AnchorState

        if self.anchor.state is AnchorState.DOWN:
            return f"{self.anchor.name} is down already"
        depth = _water_depth(self.ship)
        if (why := cannot_anchor(self.ship, self.anchor, depth, "here")) is not None:
            return why
        whole = units.fathoms_to_m(self.anchor.cable_fathoms)
        scope = self.params.get("fathoms")
        if scope and units.fathoms_to_m(float(scope)) < depth:
            return (
                f"{_fathoms_words(float(scope))} of cable will not reach the bottom in "
                f"{_depth_words(depth)}"
            )
        if scope and units.fathoms_to_m(float(scope)) > whole + 1e-6:
            return (
                f"{self.anchor.name} has but {_fathoms_words(self.anchor.cable_fathoms)} of "
                f"cable bent to it"
            )
        return None

    def standing(self, words: dict[str, Any]) -> str | None:
        """Through the work: she is not aground and the anchor is not lost; and before it is let
        go (`stand_clear`), a bottom here within reach of her cable (she may drift while the work
        lies held)."""
        if self.ship.extra.get("aground"):
            return "she is aground"
        from freesail.ship.parts import AnchorState

        if self.anchor is not None and self.anchor.state is AnchorState.LOST:
            return f"{self.anchor.name} is lost"
        if self.phase == "stand_clear" and self.anchor is not None:
            depth = _water_depth(self.ship)
            if depth is None:
                return "no bottom here to anchor in"
            if (why := _too_deep(self.tackle, self.anchor, depth, "here")) is not None:
                return why
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = "stand_clear"
        # what it will do, said as the order is given: the depth here and the scope
        self.depth0 = _water_depth(self.ship)
        if self.depth0 is not None:
            self.target, self.plan = _scope_plan(
                self.anchor, self.depth0, self.params.get("fathoms")
            )

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        self.wind = wind
        if self.phase == "stand_clear":
            if not self.warned and self.depth0 is not None:
                self.warned = True
                _anchoring_warnings(
                    self.ship, self.anchor, self.depth0, self.target, self.params.get("fathoms")
                )
            if self.t >= self.timing_value("stand_clear_s", 15.0) * factor:
                depth = _water_depth(self.ship)
                if depth is None:
                    self.fail("no bottom here to anchor in")
                    return
                _let_go(self.ship, self.anchor, depth)
                self.target, self.plan = _scope_plan(self.anchor, depth, self.params.get("fathoms"))
                self.phase = "veer"
            return
        if self._veer(dt, factor, self.target, "veer_fathoms_per_s"):
            self.finish()

    def words(self) -> dict[str, Any]:
        d = super().words()
        depth = self.depth0 if self.depth0 is not None else _water_depth(self.ship)
        d["let_go_depth"] = _depth_words(depth)
        d["plan"] = self.plan or "veering to the scope the depth wants"
        return d

    def data(self) -> dict[str, Any]:
        d = super().data()
        d["scope_fathoms"] = round(units.m_to_fathoms(self.target), 1)
        return d

    def remaining_s(self) -> float:
        if self.anchor is None:
            return 60.0
        left = max(0.0, self.target - self.anchor.scope_m)
        return units.m_to_fathoms(left) / max(self.timing_value("veer_fathoms_per_s", 1.0), 0.01)


class VeerCableScript(_AnchorScript):
    """Veer cable on the anchor she rides by, or on the one named
    (data/evolutions/veer_cable.yaml)."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.target = 0.0

    def check(self, words: dict[str, Any]) -> str | None:
        if (why := self._no_tackle()) is not None:
            return why
        if (why := self._worked()) is not None:
            return f"{why} to veer on" if why == "no anchor is down" else why
        whole = units.fathoms_to_m(self.anchor.cable_fathoms)
        fathoms = self.params.get("fathoms")
        if fathoms:
            wanted = units.fathoms_to_m(float(fathoms))
            self.target = wanted if self.params.get("to") else self._given() + wanted
        else:
            self.target = self._given() * 4.0 / 3.0
        if self.target <= self.anchor.scope_m + 1e-6:
            out = _fathoms_words(self.anchor.scope_fathoms)
            return (
                f"{self.anchor.name} has {out} out already; to have less out, heave in to "
                f"{float(fathoms):g} fathoms"
                if fathoms
                else f"{self.anchor.name} has {out} out already"
            )
        if self.anchor.scope_m >= whole - 1e-6:
            whole_words = _fathoms_words(self.anchor.cable_fathoms)
            return f"the whole cable is out on {self.anchor.name}, {whole_words}"
        self.target = min(self.target, whole)
        return None

    def _given(self) -> float:
        """The cable (m) this anchor has or is being given: what is out, or what her coming to an
        anchor, beside which this is done as she drags, is veering it to still. Reckoned from what
        was out, `veer cable` gave a frigate a fathom more than she was getting (carried fault
        196)."""
        runner = (getattr(self.ship, "extra", None) or {}).get("evolutions")
        veering = [
            i.script.target
            for i in getattr(runner, "instances", None) or ()
            if i.evo.id == "come_to_anchor"
            and i.script.phase == "veer"
            and i.script.anchor is self.anchor
        ]
        return max([self.anchor.scope_m, *veering])

    def standing(self, words: dict[str, Any]) -> str | None:
        """Through the work: the anchor it veers on still down (`_still_down`), refused in the
        beginning's words; the scope and its target are the beginning's plan, which the veer's
        own going makes false and is not read again. A veer held by a post's leaving, its anchor
        lost while it lay held, veered the lost anchor's cable to the target when it was taken up
        ("Veered to fifty-six fathoms on the best bower.", the lead's last list of 2026-11-14, 8;
        cda12ec9, which read the whole check again, refused it in these words)."""
        why = self._still_down()
        return f"{why} to veer on" if why == "no anchor is down" else why

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = "veer"

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        self.wind = wind
        if self._veer(dt, factor, self.target, "veer_fathoms_per_s"):
            self.finish()

    def remaining_s(self) -> float:
        if self.anchor is None:
            return 60.0
        left = max(0.0, self.target - self.anchor.scope_m)
        return units.m_to_fathoms(left) / max(self.timing_value("veer_fathoms_per_s", 0.5), 0.01)


class HeaveShortScript(_AnchorScript):
    """Heave in to a short stay (data/evolutions/heave_short.yaml)."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.target = 0.0

    def check(self, words: dict[str, Any]) -> str | None:
        if (why := self._no_tackle()) is not None:
            return why
        if (why := self._worked()) is not None:
            return why
        per = self.timing_value("short_stay_per_depth", 1.5)
        self.target = max(self.anchor.depth_m * per, self.anchor.depth_m)
        if self.anchor.scope_m <= self.target + 1e-6:
            out = _fathoms_words(self.anchor.scope_fathoms)
            if self.params.get("anchor"):
                return f"{self.anchor.name} is hove short already, {out} out"
            return f"she is hove short already, {out} out"
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = "rig_capstan"
        self.anchor.heaving = True

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        self.wind = wind
        if self.phase == "rig_capstan":
            if self.t >= self.timing_value("rig_capstan_s", 180.0) * factor:
                self.phase = "heave"
                self.note("The messenger passed, the bars shipped and swiftered; heave round!")
            return
        self._follow(dt, factor)
        if self._heave(dt, factor, self.target, "heave_fathoms_per_s"):
            self.anchor.heaving = False
            self.finish()

    def remaining_s(self) -> float:
        if self.anchor is None:
            return 60.0
        left = max(0.0, self.anchor.scope_m - self.target)
        return units.m_to_fathoms(left) / max(self.timing_value("heave_fathoms_per_s", 0.1), 0.01)


class HeaveInScript(_AnchorScript):
    """Heave in so much cable, or to a scope, at the capstan (data/evolutions/heave_in.yaml;
    package 37f: `heave in 70 fathoms` ran as `heave short`, and 163 fathoms came in). On
    the anchor named, or the one she rides by; never to less than the depth, which is the
    cable up and down and the anchor breaking out: that is `weigh`."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.target = 0.0

    def check(self, words: dict[str, Any]) -> str | None:
        if (why := self._no_tackle()) is not None:
            return why
        if (why := self._worked()) is not None:
            return why
        fathoms = self.params.get("fathoms")
        if not fathoms or float(fathoms) <= 0.0:
            return "heave in how much? Say 'heave in twenty fathoms' or 'heave in to eighty'"
        wanted = units.fathoms_to_m(float(fathoms))
        out = _fathoms_words(self.anchor.scope_fathoms)
        if self.params.get("to"):
            self.target = wanted
            if self.target >= self.anchor.scope_m - 1e-6:
                return (
                    f"{self.anchor.name} has but {out} out; to have more out, veer to "
                    f"{float(fathoms):g} fathoms"
                )
        else:
            self.target = self.anchor.scope_m - wanted
        if self.target < self.anchor.depth_m - 1e-6:
            per = self.timing_value("short_stay_per_depth", 1.5)
            short = _fathoms_words(units.m_to_fathoms(self.anchor.depth_m * per))
            left = _fathoms_words(units.m_to_fathoms(max(self.target, 0.0)))
            return (
                f"{left} of cable in {_depth_words(self.anchor.depth_m)} of water would have "
                f"{self.anchor.name} off the ground ({out} are out): to heave it up say "
                f"'weigh', and for a short stay, {short}, 'heave short'"
            )
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = "rig_capstan"
        self.anchor.heaving = True

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        self.wind = wind
        if self.phase == "rig_capstan":
            if self.t >= self.timing_value("rig_capstan_s", 180.0) * factor:
                self.phase = "heave"
                self.note("The messenger passed, the bars shipped and swiftered; heave round!")
            return
        self._follow(dt, factor)
        if self._heave(dt, factor, self.target, "heave_fathoms_per_s"):
            self.anchor.heaving = False
            self.finish()

    def remaining_s(self) -> float:
        if self.anchor is None:
            return 60.0
        left = max(0.0, self.anchor.scope_m - self.target)
        return units.m_to_fathoms(left) / max(self.timing_value("heave_fathoms_per_s", 0.1), 0.01)


class WeighAnchorScript(_AnchorScript):
    """Weigh: heave in, break the anchor out, hove up to the bows, cat and fish
    (data/evolutions/weigh_anchor.yaml).

    Package 37f: the anchor named is the one weighed (`weigh the small bower`); with none
    named, the one she rides by. While another anchor holds her, she is hove up to this one
    by the unmoor's method, the other cable veered as this one comes in (Luce 1866, ch.
    XXXIV, 'Unmooring'); where the other cable has not the length to let her come over
    this anchor, the order is refused in words that name the anchor she rides by and what
    would do it. Never another anchor in silence."""

    others: tuple | list = ()  # a class default: a weigh in a checkpoint from an earlier build

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.phase_t = 0.0
        self.hoist_s = 0.0
        self.others: list[Any] = []  # the anchors that still hold her, their cables veered

    def check(self, words: dict[str, Any]) -> str | None:
        if (why := self._no_tackle()) is not None:
            return why
        if (why := self._worked()) is not None:
            return why
        if self.ship.extra.get("aground"):
            return "she is aground"
        riding = self.tackle.riding_by()
        self.others = [a for a in self.tackle.down() if a is not self.anchor]
        for other in self.others:
            need = _reach_m(self.ship, self.anchor, other)
            if need is None:
                continue
            whole = units.fathoms_to_m(other.cable_fathoms)
            if need > whole + 1e-6:
                apart = _fathoms_words(units.m_to_fathoms(need))
                return (
                    f"{self.anchor.name} cannot be hove up while {other.name} holds her: to "
                    f"come over it she must have {apart} of {other.name}'s cable, which is "
                    f"{_fathoms_words(other.cable_fathoms)} in all. Weigh {other.name} first"
                    f"{', or unmoor' if len(self.tackle.down()) == 2 else ''}; she rides by "
                    f"{riding.name}"
                )
        return None

    def begin(self, words: dict[str, Any]) -> None:
        per = self.timing_value("short_stay_per_depth", 1.5)
        short = max(self.anchor.depth_m * per, self.anchor.depth_m)
        self.phase = "rig_capstan" if self.anchor.scope_m > short + 1e-6 else "heave"
        self.phase_t = 0.0
        self.anchor.heaving = True

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        from freesail.ship.parts import AnchorState

        self.t += dt
        self.phase_t += dt
        self.wind = wind
        ship = self.ship
        if self.phase == "rig_capstan":
            if self.phase_t >= self.timing_value("rig_capstan_s", 180.0) * factor:
                self.phase = "heave"
                self.phase_t = 0.0
                self.note("The messenger passed, the bars shipped and swiftered; heave round!")
            return
        if self.phase == "heave":
            up_and_down = max(self.anchor.depth_m, 1.0)
            # the cables of the anchors that still hold her veered as this one comes in,
            # so that she is hove up to it and not held between the two
            _veer_to_follow(
                ship,
                self.anchor,
                list(self.others),
                dt,
                factor,
                self.timing_value("veer_fathoms_per_s", 1.0),
            )
            if self._heave(dt, factor, up_and_down, "heave_fathoms_per_s"):
                self.phase = "break_out"
                self.phase_t = 0.0
                self.note(
                    f"{_cap(self.anchor.name)}'s cable is up and down."
                    if self.others
                    else "The cable is up and down."
                )
            return
        if self.phase == "break_out":
            if self.phase_t >= self.timing_value("break_out_s", 60.0) * factor:
                self.anchor.state = AnchorState.AWEIGH
                end_lying_to(ship)  # weighing, she is hove to no longer (package 37f)
                self.anchor.heaving = False
                self.anchor.taut = False
                self.anchor.dragging = False
                self.anchor.cable_load_kn = 0.0
                self.anchor.holding_kn = 0.0
                self.phase = "hoist"
                self.phase_t = 0.0
                self.hoist_s = units.m_to_fathoms(self.anchor.depth_m) / max(
                    self.timing_value("hoist_fathoms_per_s", 0.2), 0.01
                )
                ship.note(
                    "notable",
                    "ship.aweigh",
                    f"{_cap(self.anchor.name)} is aweigh.",
                    ship.name,
                    {"anchor": self.anchor.to_dict()},
                )
            return
        if self.phase == "hoist":
            if self.phase_t >= self.hoist_s * factor:
                self.anchor.scope_m = 0.0
                self.anchor.ground_x = self.anchor.ground_y = None
                self.phase = "cat_and_fish"
                self.phase_t = 0.0
                self.note(
                    f"{_cap(self.anchor.name)} up to the bows; avast heaving, pawl the capstan. "
                    f"Hook the cat."
                )
            return
        if self.phase == "cat_and_fish":
            if self.phase_t >= self.timing_value("cat_and_fish_s", 300.0) * factor:
                self.anchor.state = AnchorState.STOWED
                self.finish()

    def remaining_s(self) -> float:
        if self.anchor is None:
            return 60.0
        heave = units.m_to_fathoms(max(0.0, self.anchor.scope_m - self.anchor.depth_m)) / max(
            self.timing_value("heave_fathoms_per_s", 0.1), 0.01
        )
        return (
            heave
            + self.timing_value("break_out_s", 60.0)
            + self.timing_value("cat_and_fish_s", 300.0)
        )

    def words(self) -> dict[str, Any]:
        d = super().words()
        riding = self.tackle.riding_by() if self.tackle is not None else None
        if riding is not None and riding is not self.anchor:
            d["after"] = f"she rides by {riding.name}, {_fathoms_words(riding.scope_fathoms)} out"
        else:
            d["after"] = "she is under way"
        return d


def _reach_m(ship: Ship, anchor: Any, other: Any) -> float | None:
    """The cable `other` must have out for the ship to lie over `anchor`: from her hawse
    there to where `other` lies, with the water over it; None if either is not placed."""
    if None in (anchor.ground_x, anchor.ground_y, other.ground_x, other.ground_y):
        return None
    apart = math.hypot(other.ground_x - anchor.ground_x, other.ground_y - anchor.ground_y)
    return math.hypot(apart, max(other.depth_m, 0.0))


def _veer_to_follow(
    ship: Ship, anchor: Any, others: list[Any], dt: float, factor: float, rate_fm_s: float
) -> None:
    """The cables of the anchors that still hold her veered as `anchor`'s comes in (the
    unmoor's method, for any anchor weighed while another is down: Luce 1866, ch. XXXIV,
    'Unmooring', "veer away on the weather cable as the lee one comes in"). Each is given
    what lets her lie between the two anchors at the scope now out on the one being hove:
    their distance apart less that scope along the ground, with the water over it and a
    fiftieth to spare, as far as it has cable; never taken in. She is so kept riding by the
    other anchor till she is over this one, and the other cable is not run out to let her
    swing round it."""
    rate = units.fathoms_to_m(rate_fm_s) / max(factor, 1e-9)
    if anchor.ground_x is None or anchor.ground_y is None:
        return
    along = math.sqrt(max(anchor.scope_m**2 - max(anchor.depth_m, 0.0) ** 2, 0.0))
    for other in others:
        if not other.down or other.ground_x is None or other.ground_y is None:
            continue
        apart = math.hypot(other.ground_x - anchor.ground_x, other.ground_y - anchor.ground_y)
        line = math.hypot(max(apart - along, 0.0), max(other.depth_m, 0.0))
        wanted = min(1.02 * line, units.fathoms_to_m(other.cable_fathoms))
        if other.scope_m < wanted:
            other.scope_m = min(wanted, other.scope_m + rate * dt)


class CatAndFishScript(_AnchorScript):
    """Cat and fish an anchor left aweigh (data/evolutions/cat_and_fish_anchor.yaml)."""

    def check(self, words: dict[str, Any]) -> str | None:
        from freesail.ship.parts import AnchorState

        if (why := self._no_tackle()) is not None:
            return why
        named = self.params.get("anchor")
        hanging = [
            a for a in self.tackle.anchors if a.state in (AnchorState.AWEIGH, AnchorState.CATTED)
        ]
        self.anchor = self._named(named) if named else (hanging[0] if hanging else None)
        if self.anchor is None:
            return "no anchor is aweigh to cat and fish"
        if self.anchor.state is AnchorState.STOWED:
            return f"{self.anchor.name} is catted and fished already"
        if self.anchor.state not in (AnchorState.AWEIGH, AnchorState.CATTED):
            return f"{self.anchor.name} is {self.anchor.state.value}"
        return None

    def standing(self, words: dict[str, Any]) -> str | None:
        """Until it is catted and fished at its end: the anchor still hanging at the bows, aweigh
        or catted (its own going takes it from the one to the other), refused in the beginning's
        words where it is not (let go again while the work lay held: the lead's last list of
        2026-11-14, 8)."""
        from freesail.ship.parts import AnchorState

        if self.anchor is not None and self.anchor.state not in (
            AnchorState.AWEIGH,
            AnchorState.CATTED,
        ):
            return f"{self.anchor.name} is {self.anchor.state.value}"
        return None

    def begin(self, words: dict[str, Any]) -> None:
        from freesail.ship.parts import AnchorState

        self.phase = "fish" if self.anchor.state is AnchorState.CATTED else "cat"

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        from freesail.ship.parts import AnchorState

        self.t += dt
        self.wind = wind
        if self.phase == "cat":
            if self.t >= self.timing_value("cat_s", 150.0) * factor:
                self.anchor.state = AnchorState.CATTED
                self.phase = "fish"
                self.note(f"Hooked the cat; {self.anchor.name} up to the cat-head.")
            return
        total = self.timing_value("cat_s", 150.0) + self.timing_value("fish_s", 150.0)
        if self.t >= total * factor:
            self.anchor.state = AnchorState.STOWED
            self.finish()

    def remaining_s(self) -> float:
        return max(
            0.0, self.timing_value("cat_s", 150.0) + self.timing_value("fish_s", 150.0) - self.t
        )


class BackAnchorScript(_AnchorScript):
    """Back the riding anchor with the stream (data/evolutions/back_anchor.yaml)."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.stream: Any = None

    def check(self, words: dict[str, Any]) -> str | None:
        from freesail.ship.parts import AnchorState

        if (why := self._no_tackle()) is not None:
            return why
        self.anchor = self.tackle.riding_by()
        if self.anchor is None:
            return "no anchor is down to back"
        self.stream = next((a for a in self.tackle.anchors if a.kind == "stream"), None)
        if self.stream is None:
            return "she carries no stream anchor"
        if self.stream.state is not AnchorState.STOWED:
            return f"the stream anchor is {self.stream.state.value}"
        return None

    def standing(self, words: dict[str, Any]) -> str | None:
        """Until the stream goes down at its end: the anchor it backs still down (its cable not
        parted while the work lay held) and the stream still at the bows, refused in the
        beginning's words (the lead's last list of 2026-11-14, 8)."""
        from freesail.ship.parts import AnchorState

        if self.anchor is not None and not self.anchor.down:
            riding = self.tackle.riding_by()
            return "no anchor is down to back" if riding is None else _not_down(self.anchor, riding)
        if self.stream is not None and self.stream.state is not AnchorState.STOWED:
            return f"the stream anchor is {self.stream.state.value}"
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = "shackle"

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        from freesail.ship.parts import AnchorState

        self.t += dt
        self.wind = wind
        if self.t >= self.timing_value("shackle_s", 240.0) * factor:
            # the stream goes down on the riding cable's line and holds with the bower
            self.stream.state = AnchorState.DOWN
            self.stream.ground_x, self.stream.ground_y = self.anchor.ground_x, self.anchor.ground_y
            self.stream.depth_m = self.anchor.depth_m
            self.stream.scope_m = self.anchor.scope_m
            self.stream.bottom = self.anchor.bottom
            self.finish()

    def remaining_s(self) -> float:
        return max(0.0, self.timing_value("shackle_s", 240.0) - self.t)


# ---------------------------------------------------------------------------
# The port (package 35; spec M5 §23): getting under way as Luce has it, mooring and
# unmooring, a kedge laid out by the boat, and the boat sent ashore
# ---------------------------------------------------------------------------


def _world_of(ship: Ship) -> Any:
    """The World the ship sails in, through the standing runtime the World attaches to
    every ship it makes (`orders.prompt.world_of`); None for a ship alone."""
    runtime = ship.extra.get("standing")
    return getattr(runtime, "world", None)


def _topsails(ship: Ship) -> list[Sail]:
    """The topsails: the square sails whose yard is of the topsail's level (`Ship.yard_level` 1;
    package 90, A5: a topmast's, or a pole mast's head over its lower yard)."""
    out = []
    for sl in ship.sails.values():
        if sl.cls != "square" or sl.wrecked:
            continue
        yard = ship.yard_of(sl)
        if yard is not None and ship.yard_level(yard) == 1:
            out.append(sl)
    return out


def _plain_sail_topsails(ship: Ship) -> list[Sail]:
    """The topsails she gets under way under (package 90, nudge 39 ruling 3): getting under way
    makes her plain sail, so a topsail not of her plain sail (the smack's, set over it only at the
    player's word) is not loosed by the cast; ruled by the plain sail, not by the vessel. A file
    with no plain sail group, every topsail, as before."""
    plain = ship.groups.get("plain sail")
    tops = _topsails(ship)
    return tops if plain is None else [sl for sl in tops if sl.id in plain]


def _cast_hoisted_words(ship: Ship) -> str:
    """The sails a fore-and-after's cast hoists, in words: the topsail of her plain sail and her
    mainsail on its boom, "the topsail and the mainsail", or either alone; "" for neither."""
    names = (["the topsail"] if _plain_sail_topsails(ship) else []) + (
        ["the mainsail"] if _boom_mainsails(ship) else []
    )
    return " and ".join(names)


def _boom_mainsails(ship: Ship) -> list[Sail]:
    """A fore-and-after's gaff sails on a boom (the mainsail she gets under way under),
    set or not; nothing on a ship with yards on two masts (her spanker is set last). Yards
    on a schooner's main above its lower mast make no second mast (`_masts_with_yards`;
    package 75, B3.4): she gets under way under her mainsail as a schooner."""
    if len(_masts_with_yards(ship)) >= 2:
        return []
    return [
        sl
        for sl in ship.sails.values()
        if sl.cls == "gaff" and not sl.wrecked and ship.spar_of_role(sl, "boom") is not None
    ]


def _cast_lateens(ship: Ship) -> list[Sail]:
    """The whole lateens of her plain sail that she is got under way under when her cast hoists
    nothing else: no jib, no topsail, no mainsail on a boom, no boat's lug, and no lugger's lugs.
    Set on the lee side of the tack when she has cast (`_set_fore_and_aft`, as a lugger's lugs),
    so that she is got under way under her own canvas (the lead's nudge 290, the xebec's §38.7:
    "Under way on the starboard tack, under the jib; ... full and by." with no sail set, 0.69 kn
    astern and nothing set 600 s on). The xebec's three; never the tartane, who casts by her jib
    and topsail, nor the polacre, a ship; empty for every other hull."""
    if _cast_hoisted_words(ship) or _jib(ship) or _boat_lug(ship) or _lugs_all(ship):
        return []
    gone = (SailState.UNBENT, SailState.BLOWN_OUT)
    lateens: list[Sail] = []
    for sid in ship.groups.get("plain sail") or ():
        sail = ship.sails.get(sid)
        if sail is not None and sail.state is SailState.UNBENT:
            # her small lateen bent in its place counts as it (the reader of the words'
            # follow-up: with her small lateens bent she was got under way under bare poles)
            sail = next(
                (
                    o
                    for o in ship.sails.values()
                    if o.state not in gone and _in_each_others_place(o, sail)
                ),
                None,
            )
        if (
            sail is not None
            and is_whole_lateen(sail)
            and sail.state not in gone
            and not sail.wrecked
        ):
            lateens.append(sail)
    return lateens


def _boat_lug(ship: Ship) -> list[Sail]:
    """A boat's one standing lug, where that is all she has to get under way under: no head
    sail bent, no braced yard, no mainsail on a boom, no dipping lug (a lugger is got under way
    as a lugger). Empty for every other hull. The five ship's boats (package 133, carried fault
    34): got under way from the grapnel by the fore-and-after's road, each was told to man and
    hoist and draw a jib she has not, to haul aft a main sheet she has not, was said to be
    "under way ... under the jib", and was left with no sail set."""
    if _head_sails_all(ship) or working_yards(ship) or _boom_mainsails(ship) or _lugs_all(ship):
        return []
    lugs = [
        sl
        for sl in ship.sails.values()
        if sl.cls == "lug"
        and not sl.dipping
        and not sl.wrecked
        and sl.state is not SailState.UNBENT
    ]
    return lugs if len(lugs) == 1 and not has_whole_lateen(ship) else []


def _head_sails_all(ship: Ship) -> list[Sail]:
    """The jibs and fore staysails that are bent, set or not: the jib-headed sails
    forward of the foremost mast with sheets, inboard first."""
    masts = [sp for sp in ship.spars.values() if sp.cls == "mast" and not sp.wrecked]
    fore_x = max((m.x_m for m in masts), default=0.0)
    out = [
        sl
        for sl in ship.sails.values()
        if sl.cls == "jibheaded"
        and not sl.wrecked
        and sl.state is not SailState.UNBENT
        and sl.x_m > fore_x
        and ship.sheets_of(sl)
    ]
    return sorted(out, key=lambda sl: sl.x_m)


def _jib(ship: Ship) -> list[Sail]:
    """The jib she casts under: the sail named so among the head sails bent, else the
    outermost of them (a cutter's single jib, a schooner's)."""
    heads = _head_sails_all(ship)
    named = [sl for sl in heads if sl.id.split(".")[-1] == "jib"]
    if named:
        return named[:1]
    return heads[-1:]


def _set_fore_and_aft(ship: Ship, sails: list[Sail], tack: str) -> None:
    """Set these fore-and-aft sails and draw their sheets on the lee side of `tack`."""
    lee = "larboard" if tack == "starboard" else "starboard"
    for sl in sails:
        if sl.state in (SailState.FURLED, SailState.LOOSED, SailState.IN_THE_GEAR):
            sl.state = SailState.SET
            sl.reefs = 0
        if sl.dipping:
            sl.lug_side = lee  # a dipping lug hoisted on the tack's lee side (package 43b)
        if sl.settee:
            sl.yard_lowered = False  # a settee set with its yard aloft (package 75)
    drawing = [sl for sl in sails if sl.is_set]
    if drawing:
        draw_sheets(ship, drawing, lee)


def _lugs_all(ship: Ship) -> list[Sail]:
    """A lugger's dipping lugs, set or not (the fore lug and the main lug), foremost
    first (package 68). Never a settee (package 75; Ext §5.4, §5.8): a bilander is got under
    way as a ship, her topsails loosed aloft and cast with her head yards, and her settee set
    after the cast as her after sail (`after_gaff_sails_all`); she has no storm lug (the
    captains' `_lugger_storm_lug`), and her first words are a ship's."""
    lugs = [
        sl
        for sl in ship.sails.values()
        if sl.cls == "lug" and sl.dipping and not sl.settee and not sl.wrecked
    ]
    return sorted(lugs, key=lambda sl: -sl.x_m)


def _standing_lugs_all(ship: Ship) -> list[Sail]:
    """A lugger's mizen, set or not: the standing lug on the aftermost mast, sheeted to its
    outrigger (not the taille-vent, unbent in fair weather, nor the lug topsails)."""
    lugs = [
        sl
        for sl in ship.sails.values()
        if sl.cls == "lug"
        and not sl.dipping
        and not sl.wrecked
        and sl.state is not SailState.UNBENT
        and "topsail" not in sl.id
    ]
    return sorted(lugs, key=lambda sl: sl.x_m)[:1]


# The first words of getting under way (`data/evolutions/get_under_way.yaml`'s on_start):
# a ship's, and a lugger's, who has a windlass and no sail-loosers to send aloft (package
# 68; the cold review of 2026-10-22, R-45).
# A pole sail's words by the yard below it (package 90, nudge 39 ruling 2): lowered onto a braced
# yard crossed below it on the mast, or, where none is (the tartane's topsail over her great
# lateen), to the hounds, and furled there on its own yard.
POLE_WORDS_ON_THE_YARD_BELOW = {
    "pole_lowered": "down onto the yard below",
    "pole_hanging": "lowered on the yard below",
    "pole_furl_from": "Lay out on the yard below",
    "pole_furled_on": "on the yard below",
}
POLE_WORDS_AT_THE_HOUNDS = {
    "pole_lowered": "down to the hounds",
    "pole_hanging": "lowered to the hounds",
    "pole_furl_from": "Lay aloft to the hounds",
    "pole_furled_on": "on its own yard, lowered to the hounds",
}


def pole_words(ship: Ship, sail: Sail) -> dict[str, str]:
    """The words of `take_in_pole` and `furl_pole` for this sail: the yard below's where a braced
    yard is crossed below its yard on the same mast, the hounds' where none is. A yard whose sail
    is set flying and furled is not crossed: it is sent down on deck with its sail (package 57;
    the tartane's tréou in her plain sail), as a wrecked yard is not there to lower onto."""
    yard = ship.yard_of(sail)
    if yard is None:
        return dict(POLE_WORDS_AT_THE_HOUNDS)
    order = list(ship.spars)
    at = (yard.height_m, order.index(yard.id))

    def crossed(y: Spar) -> bool:
        on_it = ship.sail_of(y)
        sent_down = on_it is not None and on_it.flying and on_it.state is SailState.FURLED
        return not y.wrecked and not sent_down

    below = [
        y
        for y in ship.spars.values()
        if y.cls == "yard"
        and y.parent == yard.parent
        and (y.height_m, order.index(y.id)) < at
        and crossed(y)
    ]
    return dict(POLE_WORDS_ON_THE_YARD_BELOW if below else POLE_WORDS_AT_THE_HOUNDS)


UNDER_WAY_START_WORDS = (
    "All hands up anchor! Pass the messenger, ship the bars; send the ready-men aloft to "
    "get the sails ready for loosing."
)
UNDER_WAY_START_WORDS_LUGGER = (
    "All hands up anchor! Man the windlass, ship the handspikes; the lugs to be got ready "
    "for hoisting on deck, no hand aloft."
)


UNDER_WAY_START_WORDS_ON_DECK = (
    "All hands up anchor! Pass the messenger, ship the bars; the sails to be got ready for "
    "hoisting on deck, no hand aloft."
)
# A ship whose cast hoists nothing, having no jib, no topsail and no mainsail on a boom to cast
# by, nor a boat's lug (the lead's nudges 286 and 287, the xebec's finding 2: a rig of whole
# lateens with no head sail is cast by her helm, and was told her sails were to be got ready)
UNDER_WAY_START_WORDS_BARE = (
    "All hands up anchor! Pass the messenger, ship the bars; no sail to be got ready, no hand "
    "aloft: she is cast by her helm."
)


def under_way_start_words(ship: Ship) -> str:
    """The order's first line, by her rig (package 68), and by what her cast looses aloft: a
    fore-and-after with nothing of her plain sail furled aloft (the smack, whose topsail is not
    of it: `_plain_sail_topsails`) sends no ready-men aloft, as the lugger sends none."""
    if _lugs_all(ship):
        return UNDER_WAY_START_WORDS_LUGGER
    if not _cast_looses_aloft(ship):
        if not (_cast_hoisted_words(ship) or _jib(ship) or _boat_lug(ship) or _cast_lateens(ship)):
            return UNDER_WAY_START_WORDS_BARE
        return UNDER_WAY_START_WORDS_ON_DECK
    return UNDER_WAY_START_WORDS


def _cast_looses_aloft(ship: Ship) -> bool:
    """Whether getting under way looses a sail aloft: a topsail of her plain sail, or a settee
    furled on its yard (`GetUnderWayScript._begin_loose`); a ship with yards on two masts always
    (her plain sail's topsails)."""
    if len(_masts_with_yards(ship)) >= 2:
        return True
    return bool(_plain_sail_topsails(ship)) or any(sl.settee for sl in after_gaff_sails_all(ship))


CASTS = (("starboard", 1.0), ("larboard", -1.0))
CLEAR_RUN_NM, CLEAR_RUN_STEP_NM = 3.0, 0.1  # how far ahead her water is asked for (judgement)


def _clear_run_nm(world: Any, heading: float) -> float:
    """How far she may stand on from here on a heading before the chart has less water than she
    draws and half as much again, to three miles."""
    from freesail.world.geo import destination

    chart, here = getattr(world, "chart", None), getattr(world, "position", None)
    if chart is None or here is None:
        return CLEAR_RUN_NM
    wants = 1.5 * float(world.ship.hull.spec.draught_m)
    tide, run = float(getattr(world, "tide_height_m", 0.0) or 0.0), 0.0
    while run < CLEAR_RUN_NM:
        ahead = destination(
            here, math.degrees(heading) % 360.0, CLEAR_RUN_STEP_NM * units.NAUTICAL_MILE
        )
        least = chart.least_depth_along(here, ahead)
        if least is not None and least[0] + tide < wants:
            break
        here, run = ahead, run + CLEAR_RUN_STEP_NM
    return run


class GetUnderWayScript(_AnchorScript):
    """Get under way as Luce has it (data/evolutions/get_under_way.yaml): heave short,
    loose and sheet home the topsails, weigh, cast her on the tack wanted; the anchor
    catted and fished as she pays off.

    Package 37f (the review of gate 5c's playtests, 5.8, "Getting under way"): a vessel
    whose yards are all on one mast (yards on a schooner's main above its lower mast not
    counted: `_masts_with_yards`, package 75, B3.4) casts as a fore-and-after does, her
    jib's sheet held to windward, her mainsail's eased till she has cast, and her helm
    tended (a-lee while she drops astern, up when she has headway); and "paid off" is
    never said on a timeout: at cast_timeout_s she is taken as she lies, on the tack
    wanted, on the other (which the line says, and she is got under way on it), or
    hanging head to wind, when she is given till cast_give_up_s and the evolution then
    fails in words.

    Package 68 (the cold review of 2026-10-22, R-45: the Éclair was got under way with a
    square-rigger's words, no lug set, and stood under the jib alone a cable off
    Pergueridre, twice): a lugger is got under way as a lugger. Her cable is hove at the
    windlass; no sail-loosers go aloft and no topsail is set; her lugs are made ready on
    deck while she heaves short, the tacks to the lee side of the tack she casts on. At
    the aweigh her fore lug is hoisted on that side with the jib, its sheet to windward,
    and the helm a-lee; when she has paid off the jib is drawn, the main lug hoisted on
    the same side and the mizen set (Forfait 1788, p. 53: "les focs & le tapecul ...
    favorisent & accélèrent efficacement le mouvement giratoire"; the main lug held till
    she has cast, as a schooner's mainsail is eased, so that it does not bring her head
    back to the wind). Cast the other way, her lugs are dipped round to the new lee side."""

    fore_and_aft = False  # a class default, for a checkpoint from an earlier build
    main_eased = False  # the same: her main sheet eased off as she pays off
    lugger = False  # the same (package 68): her dipping lugs got under way as a lugger's
    aft_waits = False  # the same: her after yards and sail not yet filled (carried fault 613)
    bring_to = False  # the same: cast from before the wind, to be brought by the wind on her tack

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.phase_t = 0.0
        self.tack = "starboard"
        self.course: float | None = None
        self.sign = 1.0
        self.swing: YardSwing | None = None
        self.short_m = 0.0
        self.hoist_s = 0.0
        self.anchor_t = 0.0  # the anchor's own clock from the break-out: hoisting, catting
        self.anchor_phase = ""
        self.cast_done = False
        self.fore_and_aft = False
        self.sails_words = "under topsails and jib"
        self.pilot_course = False
        self.course_not_laid: float | None = None

    def check(self, words: dict[str, Any]) -> str | None:
        if (why := self._no_tackle()) is not None:
            return why
        down = self.tackle.down()
        if not down:
            return "no anchor is down: she is under way already, or adrift"
        if len([a for a in down if a.kind == "bower"]) >= 2:
            return "she is moored; unmoor first, to single anchor"
        if self.ship.extra.get("aground"):
            return "she is aground"
        world = _world_of(self.ship)
        ports = getattr(world, "dealings", None)
        if ports is not None and ports.boat.away:
            return f"{ports.boat.boat_name} is away; she cannot leave without her boat"
        self.anchor = self.tackle.riding_by()
        tack = self.params.get("tack")
        if tack in ("port",):
            tack = "larboard"
        pilot = ports.pilot_reading() if ports is not None else None
        if tack in ("starboard", "larboard"):
            self.tack = tack
        elif pilot is not None:
            self.tack = str(pilot.get("cast") or "starboard")
        course = self.params.get("course_deg")
        if course is not None:
            self.course = units.deg_to_rad(float(course))
        elif pilot is not None and pilot.get("course_out_deg") is not None:
            self.course = units.deg_to_rad(float(pilot["course_out_deg"]))
            self.pilot_course = True
        self.sign = 1.0 if self.tack == "starboard" else -1.0
        return None

    def begin(self, words: dict[str, Any]) -> None:
        per = self.timing_value("short_stay_per_depth", 1.5)
        self.short_m = max(self.anchor.depth_m * per, self.anchor.depth_m)
        self.phase = "rig_capstan" if self.anchor.scope_m > self.short_m + 1e-6 else "loose"
        self.phase_t = 0.0
        self.anchor.heaving = True
        self.fore_and_aft = len(_masts_with_yards(self.ship)) < 2
        self.lugger = bool(_lugs_all(self.ship))
        if self.lugger:
            self.fore_and_aft = True  # her helm tended and her jib aback, as a cutter's
        if self.params.get("by_hand") and self.params.get("tack") and not self.params.get("again"):
            self._say_what_lies_on_that_tack()
        if self.phase == "loose":
            self._begin_loose()

    def _runs(self, wind: Wind) -> dict[str, float]:
        """How far she may stand on upon each tack, by the wind, in miles (`_clear_run_nm`)."""
        by = close_hauled_true_angle(self.ship) + 0.5 * POINT
        blows, world = float(wind.direction_from), _world_of(self.ship)
        return {t: _clear_run_nm(world, blows - s * by) for t, s in CASTS}

    def _say_what_lies_on_that_tack(self) -> None:
        """A person's tack is the one she is cast on; where it stands her into the land or a shoal
        within a mile, and the other has a mile of water more, they are told so as the work begins,
        with twenty minutes in which to think again."""
        from freesail.world.geo import distance_words

        world = _world_of(self.ship)
        wind = getattr(world, "wind", None)
        if wind is None or self.course is not None or steered_anywhere(self.ship):
            return
        runs, other = self._runs(wind), "larboard" if self.tack == "starboard" else "starboard"
        if runs[self.tack] >= 1.0 or runs[other] < runs[self.tack] + 1.0:
            return
        off = distance_words(max(runs[self.tack], CLEAR_RUN_STEP_NM) * units.NAUTICAL_MILE)
        self.note(
            f"On the {self.tack} tack, by the wind, she has water for {off} and no more by the "
            f"chart; on the {other} for {distance_words(runs[other] * units.NAUTICAL_MILE)}."
        )

    def _sheer_helm(self) -> None:
        """A fore-and-after's helm, tended from the first heave till she has cast
        (package 37f): put over to sheer her head across the wind for the tack wanted
        while she has way through the water (heaving up to her anchor she has, and in a
        stream), a-lee for the stern-board when she has none or drops astern. Left where
        the last course had it, as it was, the helmsman steered for that course as the
        capstan drew her ahead, and sheered her as often the wrong way as the right: the
        wind was then three and four points on the wrong bow when the anchor broke out,
        and no jib will throw her head across the wind from there."""
        dyn = self.ship.dyn
        helm = units.deg_to_rad(15.0)
        dyn.helm_mode = HelmMode.RUDDER
        dyn.steady = False
        dyn.target_rudder = -self.sign * helm if dyn.u > 0.15 else self.sign * helm

    def _steady_boom_over(self) -> None:
        """Her main boom steadied over to the side she is to cast toward (see the tick)."""
        mains = [sl for sl in _boom_mainsails(self.ship) if sl.is_set]
        angle = units.deg_to_rad(self.timing_value("cast_boom_deg", 30.0))
        sheets_to(self.ship, mains, _lee_name(self.sign), angle)
        for sl in mains:
            for ln in self.ship.sheets_of(sl):
                if ln.side is None and ln.state is LineState.BELAYED:
                    # held there whichever bow the wind is on (a sheet worked to the lee
                    # side of the moment is not held, and the boom would swing across)
                    ln.held_side = _lee_name(self.sign)
            yard_trim.refresh_reading(self.ship, sl)

    def _begin_loose(self) -> None:
        ship = self.ship
        self.phase = "loose"
        self.phase_t = 0.0
        if self.lugger:
            # a lugger's lugs made ready on deck, the tacks to the lee side of the tack
            # she is to cast on; nothing loosed aloft (package 68)
            lugs = _lugs_all(ship) + _standing_lugs_all(ship)
            names = names_of_sails(ship, lugs).replace(" and the ", ", the ")
            self.sails_words = f"under {names} and the jib"
            self.note(
                "Pawl the windlass; stopper the cable. Cast off the gaskets of the lugs, "
                f"their tacks to {_lee_name(self.sign)} for the {self.tack} tack; the "
                "halliards manned on deck."
            )
            return
        tops = _plain_sail_topsails(ship)
        mains = _boom_mainsails(ship)
        # a settee furled on its yard aloft is loosed with them, to be set after the cast
        # (package 75; Ext §5.8: `set_settee` looses it aloft first; B3.3's review)
        loosed = tops + [sl for sl in after_gaff_sails_all(ship) if sl.settee]
        for sl in loosed:
            if sl.state is SailState.FURLED:
                sl.state = SailState.LOOSED
        names = []
        if tops:
            names.append("topsails" if len(tops) > 1 else "the topsail")
        if mains:
            names.append("the mainsail")
        # her jib named only where she has one (the lead's nudges 286 and 287, the xebec's finding
        # 2: a rig of whole lateens with no head sail was told to cast off the jib's gaskets, man
        # its halliards, hoist it and draw it, and was said to be under way "under the jib", her
        # lateens furled throughout; with none, she is cast by her helm and said so, under bare
        # poles where nothing is set, which is what her canvas does on this road)
        jib = ["the jib"] if _jib(ship) else []
        lateens = _cast_lateens(ship)
        self.sails_words = (
            "under " + " and ".join(names + jib)
            if names + jib
            else f"under {names_of_sails(ship, lateens)}"
            if lateens
            else "under bare poles"
        )
        boat_lug = _boat_lug(ship)
        if boat_lug:
            # a boat under her one lug (package 133, carried fault 34): her lug made ready on
            # deck, and she is got under way under it
            self.sails_words = f"under {names_of_sails(ship, boat_lug)}"
            self.note(
                "Stopper the cable. Stations for making sail! Cast off the gaskets of "
                f"{names_of_sails(ship, boat_lug)}; the halliard manned."
            )
            return
        if loosed:
            self.note(
                "Pawl the capstan; stopper the cable. Stations for loosing sail! Lay aloft, "
                "sail-loosers! Man the topsail sheets and halliards."
            )
        else:
            # nothing of her plain sail furled aloft (the smack, her topsail not of it): her
            # canvas is made ready on deck, and no sail-loosers go aloft (before, this line was
            # said of her, and "Hoist away the topsail" after it, her topsail furled throughout)
            lateens = _cast_lateens(ship)
            hoisted = (
                _cast_hoisted_words(ship)
                or ("the jib" if _jib(ship) else "")
                or (names_of_sails(ship, lateens) if lateens else "")
            )
            self.note(
                "Pawl the capstan; stopper the cable. Stations for making sail! Cast off the "
                f"gaskets of {hoisted}; the halliards manned on deck."
                if hoisted
                else "Pawl the capstan; stopper the cable. No sail is made ready: she has no head "
                "sail to cast her by, and is cast by her helm."
            )

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        from freesail.ship.parts import AnchorState

        self.t += dt
        self.phase_t += dt
        self.wind = wind
        ship = self.ship
        dyn = ship.dyn
        if self.swing is not None:
            self.swing.advance(dt, factor)
        if self.fore_and_aft and self.phase in (
            "rig_capstan",
            "heave_short",
            "loose",
            "heave",
            "break_out",
        ):
            self._sheer_helm()
        if self.phase == "rig_capstan":
            if self.phase_t >= self.timing_value("rig_capstan_s", 180.0) * factor:
                self.phase = "heave_short"
                self.phase_t = 0.0
                self.note(
                    "The windlass manned, the handspikes shipped; heave round!"
                    if self.lugger
                    else "The messenger passed, the bars shipped and swiftered; heave round!"
                )
            return
        if self.phase == "heave_short":
            if self._heave(dt, factor, self.short_m, "heave_fathoms_per_s"):
                self._begin_loose()
            return
        if self.phase == "loose" and self.lugger:
            if self.phase_t >= self.timing_value("loose_s", 240.0) * factor:
                _belay_held_work(ship, "she is getting under way")
                self.phase = "heave"
                self.phase_t = 0.0
                self.note("The lugs ready for hoisting. Man the windlass; heave round!")
            return
        if self.phase == "loose":
            if self.phase_t >= self.timing_value("loose_s", 240.0) * factor:
                if not self.fore_and_aft and self._held_for_the_tack(wind):
                    return
                tops = _plain_sail_topsails(ship)
                for sl in tops:
                    if sl.state in (SailState.LOOSED, SailState.FURLED, SailState.IN_THE_GEAR):
                        sl.state = SailState.SET
                        sl.reefs = 0
                mains = _boom_mainsails(ship)
                _set_fore_and_aft(ship, mains, self.tack)
                # A fore-and-after's mainsail is hoisted with its boom steadied over to
                # the side she is to cast toward, the lee side of the tack wanted (package
                # 37f; Luce 1884, ch. XXXIV, 'Getting under way.--Schooners': "To cast to
                # starboard, heave up the anchor, putting the helm a starboard, main boom
                # steadied over to starboard ... hoist the staysail, or staysail and jib,
                # with the port sheets aft"). So held, the wind ahead or on either bow
                # takes it on its fore side and drives her stern the other way: she is
                # sheered for the tack while the anchor still holds her, and cast when it
                # is aweigh. Set flat aft for the tack, as it was, it held her head to the
                # wind, and all three of a schooner's casts in the playtests timed out
                # (the review's 5.8).
                self._steady_boom_over()
                self.fore_and_aft = len(_masts_with_yards(ship)) < 2
                head, after = head_and_after_yards(ship)
                yards = head + after
                targets = [-self.sign * y.brace_limit for y in head] + [
                    self.sign * y.brace_limit for y in after
                ]
                _belay_held_work(ship, "she is getting under way")
                self.phase = "heave"
                self.phase_t = 0.0
                if self.fore_and_aft:
                    # Her topsail is hoisted with its yard square and laid abox only when
                    # the anchor is aweigh (package 37f). Abox while the anchor still holds
                    # her by the bow, it swings her stern and not her head: the schooner
                    # and the cutter were so sheered the wrong way at the breakout, and
                    # cast on the wrong tack or hung till the timeout.
                    # the sails her cast hoists, by her plain sail: "the topsail and the
                    # mainsail" of the cutter, as it was; "the mainsail" of the smack, whose
                    # topsail stays furled (`_plain_sail_topsails`); "Let fall! Sheet home!"
                    # only of a sail loosed aloft
                    hoisted = _cast_hoisted_words(ship)
                    aloft = "Let fall! Sheet home! " if _plain_sail_topsails(ship) else ""
                    # her boom said only where she has one (the lead's nudge 107, item 4: a
                    # whole lateen hull's topsail hoisted, "the main boom steadied over" of none)
                    boom = (
                        f"the main boom steadied over to {_lee_name(self.sign)}"
                        if _boom_mainsails(ship)
                        else ""
                    )
                    hoist = (
                        f"Hoist away {', '.join(w for w in (hoisted, boom) if w)}. "
                        if hoisted
                        else f"{boom[:1].upper()}{boom[1:]}. "
                        if boom
                        else ""
                    )
                    self.note(f"{aloft}{hoist}Man the bars; heave round!")
                else:
                    self.swing = YardSwing(yards, targets, self.timing_value("brace_s", 60.0))
                    # her after and head lists braced up and abox, each named by its class as
                    # built (`class_word`; package 90, A2's second pass, its sixth commit: a ship
                    # with her fore gone lays her main yards abox, after yards); with two masts
                    # of yards she has both lists
                    up = class_word(ship, told_of(ship, after))
                    abox = class_word(ship, told_of(ship, head))
                    self.note(
                        f"Let fall! Sheet home! Hoist away the topsails! Brace up the {up}"
                        f"yards for the {self.tack} tack, the {abox}yards abox. Man the bars; "
                        "heave round!"
                    )
            return
        if self.phase == "heave":
            up_and_down = max(self.anchor.depth_m, 1.0)
            if self._heave(dt, factor, up_and_down, "heave_fathoms_per_s"):
                self.phase = "break_out"
                self.phase_t = 0.0
                boat_lug = _boat_lug(ship)
                self.note(
                    "The cable is up and down. Man the fore lug halliard and the jib halliards!"
                    if self.lugger
                    else f"The cable is up and down. Man {names_of_sails(ship, boat_lug)} halliard!"
                    if boat_lug
                    else "The cable is up and down. Man the jib halliards!"
                    if _jib(ship)
                    else "The cable is up and down."
                )
            return
        if self.phase == "break_out":
            if self.phase_t >= self.timing_value("break_out_s", 60.0) * factor:
                self.anchor.state = AnchorState.AWEIGH
                end_lying_to(ship)  # weighing, she is hove to no longer (package 37f)
                self.anchor.heaving = False
                self.anchor.taut = False
                self.anchor.dragging = False
                self.anchor.cable_load_kn = 0.0
                self.anchor.holding_kn = 0.0
                self.hoist_s = units.m_to_fathoms(self.anchor.depth_m) / max(
                    self.timing_value("hoist_fathoms_per_s", 0.2), 0.01
                )
                self.anchor_t = 0.0
                self.anchor_phase = "hoist"
                ship.note(
                    "notable",
                    "ship.aweigh",
                    f"{_cap(self.anchor.name)} is aweigh.",
                    ship.name,
                    {"anchor": self.anchor.to_dict()},
                )
                # the jib hoisted and the helm a-lee for the stern-board (Luce)
                _set_fore_and_aft(ship, _jib(ship), self.tack)
                self.fore_and_aft = self.lugger or len(_masts_with_yards(ship)) < 2
                if self.lugger:
                    # her fore lug hoisted on the lee side of the tack she casts on (68)
                    _set_fore_and_aft(ship, _lugs_all(ship)[:1], self.tack)
                if self.fore_and_aft:
                    # a fore-and-after casts by her jib: its sheet held to windward of the
                    # tack she is to cast on, aback, which pays her head off (Luce 1884,
                    # ch. XXXIV, 'Sloops': "trim the jib sheet to windward"); sheeted to
                    # leeward, as it was, it did nothing for her head to wind. And her
                    # topsail yard abox now that she is free to turn.
                    sheets_to(ship, [sl for sl in _jib(ship) if sl.is_set], self.tack, None)
                    head, _after = head_and_after_yards(ship)
                    self.swing = YardSwing(
                        head,
                        [-self.sign * y.brace_limit for y in head],
                        self.timing_value("abox_s", 20.0),
                    )
                dyn.helm_mode = HelmMode.RUDDER
                dyn.target_rudder = self.sign * units.deg_to_rad(15.0)
                dyn.steady = False
                self.phase = "cast"
                self.phase_t = 0.0
                if self.lugger:
                    from freesail.evolutions.runner import part_name

                    self.note(
                        f"Hoist away the {part_name(ship, _lugs_all(ship)[0].id)}, to "
                        f"{_lee_name(self.sign)}! Let go the downhauls, hoist away the jib, its "
                        "sheet to windward! Helm a-lee for the stern-board."
                    )
                    return
                boat_lug = _boat_lug(ship)
                if boat_lug:
                    # a boat under her one lug: it is hoisted on the lee side of the tack she is
                    # to cast on with its sheet eased right off, so that it does not hold her
                    # head up while she drops astern and pays off under her helm; the sheet is
                    # hauled aft when she has cast (package 133, carried fault 34: before, no
                    # sail of hers was set at all)
                    _set_fore_and_aft(ship, boat_lug, self.tack)
                    ease_off_sheets(ship, boat_lug)
                    self.note(
                        f"Hoist away {names_of_sails(ship, boat_lug)}, its sheet eased off! "
                        "Helm a-lee for the stern-board."
                    )
                    return
                # her topsail yard laid abox only where she has one: a boat at her grapnel has no
                # braced yard (package 90, A2: "The topsail yard abox." whatever she had); and
                # only where she works her braces (A2's second pass: `braces_worked`)
                abox = ""
                cast_head = head_and_after_yards(ship)[0]
                if self.fore_and_aft and cast_head and braces_worked(ship):
                    abox = " The topsail yard abox."
                hoist = (
                    "Let go the downhauls, hoist away the jib, its sheet to windward!"
                    if self.fore_and_aft
                    else "Let go the downhauls, hoist away the jib!"
                )
                if not _jib(ship):
                    hoist = ""  # no jib to hoist: she is cast by her helm alone
                said = f"{hoist}{abox} Helm a-lee for the stern-board.".lstrip()
                self.note(said)
            return
        if self.phase in ("cast", "under_way"):
            # the anchor hove up, catted and fished meanwhile
            self.anchor_t += dt
            if self.anchor_phase == "hoist" and self.anchor_t >= self.hoist_s * factor:
                self.anchor.scope_m = 0.0
                self.anchor.ground_x = self.anchor.ground_y = None
                self.anchor_phase = "cat_and_fish"
                self.anchor_t = 0.0
                self.note(
                    f"{_cap(self.anchor.name)} up to the bows; avast heaving, pawl the "
                    f"{'windlass' if self.lugger else 'capstan'}. Hook the cat."
                )
            elif (
                self.anchor_phase == "cat_and_fish"
                and self.anchor_t >= self.timing_value("cat_and_fish_s", 300.0) * factor
            ):
                self.anchor.state = AnchorState.STOWED
                self.anchor_phase = "done"
            if self.phase == "cast":
                rel = units.wrap_pi(float(wind.direction_from) - float(dyn.heading))
                side = "starboard" if rel > 0 else "larboard"
                off = units.rad_to_points(abs(rel))
                if self.fore_and_aft:
                    # her helm tended as she casts: a-lee while she drops astern, which
                    # throws her head off, and put up as soon as she gathers headway
                    self._sheer_helm()
                    boom = units.deg_to_rad(self.timing_value("cast_boom_deg", 30.0))
                    if not self.main_eased and side == self.tack and abs(rel) > boom:
                        # the wind now abaft the boom's own angle on the bow she is cast
                        # on, the mainsail would fill and hold her head up: its sheet is
                        # eased right off till she has paid off
                        self.main_eased = True
                        ease_off_sheets(ship, [sl for sl in _boom_mainsails(ship) if sl.is_set])
                before = self._before_the_wind(off)
                cast = off >= self.timing_value("cast_points", 7.0) and side == self.tack or before
                self.bring_to = before and side != self.tack and not steered_anywhere(self.ship)
                how = "She has paid off"
                if not cast and off >= self.timing_value("cast_points", 7.0):
                    # cast the other way, plainly: she is got under way on the tack she
                    # has taken, and the line says so (never the tack wanted, in silence)
                    cast = True
                    how = (
                        f"She would not cast on the {self.tack} tack: she has paid off on "
                        f"the {side}"
                    )
                    self.tack = side
                    self.sign = 1.0 if side == "starboard" else -1.0
                if not cast and self.phase_t >= self.timing_value("cast_timeout_s", 420.0):
                    # Package 37f: "paid off" is never said on a timeout. At cast_timeout_s
                    # she is taken as she lies: paid off four points or more on the tack
                    # wanted, she has cast; as far on the other, she has cast the wrong
                    # way and is got under way on that tack, and the line says so; hanging
                    # nearer the wind than that she is given till cast_give_up_s, and then
                    # the evolution fails in words, the anchor aweigh.
                    enough = self.timing_value("cast_enough_points", 4.0)
                    if off >= enough and side == self.tack:
                        cast = True
                        how = f"She has paid off {_points_off_words(abs(rel))} and no further"
                    elif off >= enough:
                        cast = True
                        how = (
                            f"She would not cast on the {self.tack} tack: she has paid off on "
                            f"the {side}"
                        )
                        self.tack = side
                        self.sign = 1.0 if side == "starboard" else -1.0
                    elif self.phase_t >= self.timing_value("cast_give_up_s", 900.0):
                        dyn.target_rudder = 0.0
                        by_hand = (
                            "with the helm and her oars"
                            if _boat_lug(ship)
                            else "by hand with the jib sheet to windward and the helm"
                            if _jib(ship)
                            else "by her helm"
                        )
                        self.fail(
                            f"she hangs {_points_off_words(abs(rel))} from the wind and will "
                            f"not cast, {self.anchor.name} aweigh; let go again, or cast her "
                            f"{by_hand}"
                        )
                        return
                if cast and self.lugger:
                    # the jib drawn, the main lug hoisted on the lee side and the mizen
                    # set; her lugs dipped round when she cast the other way (package 68)
                    self.cast_done = True
                    lugs = _lugs_all(ship)
                    _set_fore_and_aft(ship, lugs + _standing_lugs_all(ship), self.tack)
                    draw_sheets(ship, [sl for sl in _jib(ship) if sl.is_set], _lee_name(self.sign))
                    self._steer_out(wind)
                    self.phase = "under_way"
                    self.phase_t = 0.0
                    lee = _lee_name(self.sign)
                    rest = names_of_sails(ship, lugs[1:]) if len(lugs) > 1 else ""
                    hoist = f", hoist away {rest} to {lee}" if rest else ""
                    if how.startswith("She would not cast") and lugs:
                        hoist = f", dip {names_of_sails(ship, lugs[:1])} to {lee}{hoist}"
                    self.note(f"{how}; right the helm, draw the jib{hoist}, set the mizen.")
                    return
                if cast and _boat_lug(ship):
                    # a boat under her one lug: its sheet hauled aft for the wind she now has
                    self.cast_done = True
                    lug = [sl for sl in _boat_lug(ship) if sl.is_set]
                    draw_sheets(ship, lug, _lee_name(self.sign), abs(rel))
                    self._steer_out(wind)
                    self.phase = "under_way"
                    self.phase_t = 0.0
                    sheet = names_of_sails(ship, _boat_lug(ship)).replace("the ", "")
                    self.note(f"{how}; right the helm, haul aft the {sheet} sheet.")
                    return
                if cast:
                    self.cast_done = True
                    head, after = head_and_after_yards(ship)
                    if self.fore_and_aft:
                        # let draw: the jib's sheet shifted to leeward and the main sheet
                        # hauled aft, both for the wind she now has
                        fore_aft = [sl for sl in _jib(ship) + _boom_mainsails(ship) if sl.is_set]
                        draw_sheets(ship, fore_aft, _lee_name(self.sign), abs(rel))
                    # the head yards braced round for the tack (and the after yards with
                    # them, if she has cast the other way from the one they were braced for)
                    # the after yards braced in till the sails on them lift, edge to the wind, and
                    # her after sail not set, till she has way (`_fill_aft_when_she_has_way`)
                    drivers = after_gaff_sails_all(ship)
                    self.aft_waits = not self.fore_and_aft and bool(after or drivers)
                    if not self.aft_waits:
                        _set_fore_and_aft(ship, drivers, self.tack)
                    lifted = after if self.aft_waits else []
                    edge = max(0.0, 0.5 * math.pi - abs(rel))
                    self.swing = YardSwing(
                        head + after,
                        [
                            self.sign * (min(edge, y.brace_limit) if y in lifted else y.brace_limit)
                            for y in head + after
                        ],
                        self.timing_value("brace_s", 60.0),
                    )
                    # her whole lateens hoisted on the lee side where her cast hoisted nothing
                    lateens = _cast_lateens(ship) if self.fore_and_aft else []
                    _set_fore_and_aft(ship, lateens, self.tack)
                    self._steer_out(wind)
                    self.phase = "under_way"
                    self.phase_t = 0.0
                    # the topsail yard braced round only where she has one (package 90, A2), and
                    # works her braces (A2's second pass: `braces_worked`)
                    worked = head and braces_worked(ship)
                    brace = ", brace round the topsail yard" if worked else ""
                    # her main sheet said where she has a mainsail set on its boom to haul it
                    # aft, on every rig: a whole lateen hull's great lateen is not set by her
                    # cast, and she was told to haul its sheet aft (the lead's nudge 107, item
                    # 4); nor has a ship's boat under her one lug a mainsail on a boom, and she
                    # was told the same (the five boats' words, till now a lateen hull's mend
                    # alone)
                    main = ", haul aft the main sheet"
                    if not [sl for sl in _boom_mainsails(ship) if sl.is_set]:
                        main = ""
                    # the head list braced round, named by its class as built (`class_word`; A2's
                    # second pass, its sixth commit: a ship with her fore gone, her main yards)
                    rounded = class_word(ship, told_of(ship, head))
                    hoist = ""
                    if lateens:
                        hoist = f", hoist away {names_of_sails(ship, lateens)} to "
                        hoist += _lee_name(self.sign)
                    self.note(
                        f"{how}; right the helm{', draw the jib' if _jib(ship) else ''}"
                        f"{hoist}{main}{brace}."
                        if self.fore_and_aft
                        else f"{how}; right the helm, brace round the {rounded}yards."
                    )
                return
            if self.bring_to:
                on = self.sign * units.wrap_pi(float(wind.direction_from) - float(dyn.heading))
                late = self.phase_t >= self.timing_value("after_wait_s", 600.0)
                if on > 0.0 or late:
                    self.bring_to = False
                    self._steer_out(wind)
            if self.aft_waits:
                self._fill_aft_when_she_has_way()
            round_ = self.swing is None or self.swing.done
            if self.anchor_phase == "done" and round_ and not self.aft_waits and not self.bring_to:
                self.finish()

    def _held_for_the_tack(self, wind: Wind) -> bool:
        """At a short stay, her sails loosed and not yet set: whether she is held there, lying to
        the tide with the wind `cast_enough_points` or more on the bow that is the other tack's
        (carried fault 617). Weighed for the tack wanted she makes a long stern-board, towards
        whatever is astern of her, and pays off on the other after all. With a tack ordered by a
        person the hands say how she lies and which order casts her so, and wait; the same order
        again (`again`, `orders.ground_tackle`) does it all the same. For a book, a rule, a pilot,
        none of whom has a second word to give, or with no tack ordered, she is cast as she lies,
        and it is said."""
        rel = units.wrap_pi(float(wind.direction_from) - float(self.ship.dyn.heading))
        side = "starboard" if rel > 0 else "larboard"
        off = units.rad_to_points(abs(rel))
        if off < self.timing_value("cast_enough_points", 4.0) or self._before_the_wind(off):
            self._take_the_tack_that_serves(wind, off)
            return False
        if side == self.tack:
            return False
        lies = f"she lies to the tide with the wind {_points_off_words(abs(rel))} on the {side} bow"
        if self.params.get("again"):
            return False
        if self.params.get("by_hand"):
            self.anchor.heaving = False
            self.anchor.held_for = (self.tack, self.anchor.scope_m)
            self.fail(
                f"{lies}, and would drive astern before she cast on the {self.tack}; she is held "
                f"at a short stay. 'Get under way on the {side} tack' casts her as she lies; the "
                f"same order given again casts her for the {self.tack} all the same"
            )
            return True
        self.tack = side
        self.sign = 1.0 if side == "starboard" else -1.0
        self.note(f"{_cap(lies)}, and is cast on that tack.")
        return False

    def _before_the_wind(self, off: float) -> bool:
        """Whether, lying to the tide, she has paid off already, the wind `cast_points` or more
        from her bow, on the beam or abaft it: she may take either tack then, for she makes no
        stern-board, and the side it is on is the chance of her sheer over the tide, not the same
        two minutes together (the chart's reader, 1 January 2027: a frigate in Dover's road was
        told off for the larboard tack so, and put ashore; player B: one ordered on a tack was held
        for a stern-board she would not have made)."""
        return not self.fore_and_aft and off >= self.timing_value("cast_points", 7.0)

    def _take_the_tack_that_serves(self, wind: Wind, off: float) -> None:
        """Where either tack is open to her, the wind nearly ahead or nearly aft, and nobody has
        named one: the tack her course is on, or with no course the one that has the more water
        before her, close-hauled; alike, the starboard. It was the starboard always."""
        world = _world_of(self.ship)
        dealings = getattr(world, "dealings", None)
        if self.params.get("tack") or (dealings is not None and dealings.pilot_reading()):
            return
        blows, serves = float(wind.direction_from), ""
        if self.course is not None:
            on = units.wrap_pi(blows - self.course)
            tack = "starboard" if on > 0 else "larboard"
            serves = "for her course"
        else:
            runs = self._runs(wind)
            tack = max(runs, key=lambda t: (runs[t], t == self.tack))
            serves = "with the more water before her"
        if tack == self.tack:
            return
        self.tack = tack
        self.sign = 1.0 if tack == "starboard" else -1.0
        free = self._before_the_wind(off)
        lies = "her head paid off already" if free else "the wind nearly ahead"
        self.note(
            f"She lies to the tide, {lies}, and is to be cast on the {self.tack} tack, {serves}."
        )

    def _fill_aft_when_she_has_way(self) -> None:
        """Her after yards braced up and her after sail set once her head yards are round and she
        goes ahead at `after_way_kn`, the helm having hold of her; after `after_wait_s` all the
        same. Filled at once, the two topsails abaft and the spanker had the better of the fore:
        a ship that had lain to the tide, the wind abeam, and so had "paid off" before her anchor
        was up, came round head to wind with her helm hard up, and drove ashore sternmost (carried
        fault 613, at Dover and Ceuta)."""
        ship = self.ship
        round_ = self.swing is None or self.swing.done
        way = units.knots_to_ms(self.timing_value("after_way_kn", 2.0))
        late = self.phase_t >= self.timing_value("after_wait_s", 600.0)
        if not late and not (round_ and float(ship.dyn.u) >= way):
            return
        self.aft_waits = False
        _head, after = head_and_after_yards(ship)
        self.swing = YardSwing(
            after,
            [self.sign * y.brace_limit for y in after],
            self.timing_value("brace_s", 60.0),
        )
        drivers = after_gaff_sails_all(ship)
        _set_fore_and_aft(ship, drivers, self.tack)
        driver = driver_words(ship, [sl for sl in drivers if sl.is_set])
        work = f"brace up the {class_word(ship, told_of(ship, after))}yards" if after else ""
        work = ", ".join(filter(None, [work, f"set {driver}" if driver else ""]))
        if work:
            said = f"{work[0].upper()}{work[1:]}" if late else f"She has way on her; {work}"
            self.note(f"{said}.")

    def _steer_out(self, wind: Wind) -> None:
        """The course steered once she has cast: the pilot's, unless it lies closer to the
        wind than she will sail, when she is kept full and by (a helm held to a course she
        cannot lie pinches her into irons)."""
        dyn = self.ship.dyn
        closest = closest_she_is_steered(self.ship) + 0.5 * POINT
        if self.bring_to:
            # the wind on her other side, abaft the beam: her helm is put so that it comes across
            # her stern to her own tack's, two points upon the quarter, and never round by the
            # wind's eye; then she is steered out as she is ordered (`tick`)
            before = float(wind.direction_from) - self.sign * (math.pi - 2.0 * POINT)
            dyn.helm_mode, dyn.steady = HelmMode.HEADING, False
            dyn.target_heading = units.wrap_2pi(before)
            return
        if self.course is not None and (
            abs(units.wrap_pi(self.course - float(wind.direction_from))) >= closest
        ):
            dyn.helm_mode = HelmMode.HEADING
            dyn.target_heading = units.wrap_2pi(self.course)
        else:
            dyn.helm_mode = HelmMode.FULL_AND_BY
            if self.course is not None:
                self.course_not_laid = self.course
                self.pilot_course = False
                self.course = None
        dyn.steady = False

    # what the work was at, for a belay's line (package 37k)
    _DOING = {
        "rig_capstan": "the capstan rigging",
        "heave_short": "heaving short",
        "loose": "loosing sail",
        "heave": "heaving in",
        "break_out": "breaking the anchor out",
        "cast": "casting",
        "under_way": "under way",
    }

    def left_words(self) -> str | None:
        """'the helm and the yards left as they stand, casting; the best bower aweigh and
        hanging at the bows, to be let go again or catted and fished' (package 37k: in
        game 10 a belay of getting under way left the anchor aweigh and said nothing of
        it, and every order to let it go was refused)."""
        doing = self._DOING.get(self.phase)
        head = "the helm and the yards left as they stand" + (f", {doing}" if doing else "")
        if self.anchor is None:
            return head
        return f"{head}; {anchor_left_words(self.anchor)}"

    def words(self) -> dict[str, Any]:
        d = super().words()
        if self.course is not None:
            how = f"steering {units.format_heading(self.course)}"
            how += ", the pilot's course" if self.pilot_course else ""
        else:
            how = "full and by"
            if self.course_not_laid is not None:
                how += (
                    f" ({units.format_heading(self.course_not_laid)} lying too near the wind "
                    "to be laid)"
                )
        d.update({"tack": self.tack, "sail_words": self.sails_words, "course_words": how})
        return d

    def data(self) -> dict[str, Any]:
        d = super().data()
        d.update(
            {
                "tack": self.tack,
                "course_deg": None
                if self.course is None
                else round(units.rad_to_deg(self.course), 1),
                "pilot_course": self.pilot_course,
                "sails": self.sails_words,
            }
        )
        if self.anchor is not None:
            d["anchor"] = self.anchor.to_dict()
        return d

    def remaining_s(self) -> float:
        if self.anchor is None:
            return 600.0
        heave = units.m_to_fathoms(max(0.0, self.anchor.scope_m - self.anchor.depth_m)) / max(
            self.timing_value("heave_fathoms_per_s", 0.1), 0.01
        )
        return (
            heave + self.timing_value("loose_s", 240.0) + self.timing_value("cat_and_fish_s", 300.0)
        )


def after_gaff_sails_all(ship: Ship) -> list[Sail]:
    """The driver, set or not: the gaff sail on the aftermost of two or more masts with
    yards (a ship's spanker, a brig's main), or the mizen course cut at the mast (package
    75, `drives_aft`); nothing on a fore-and-after, a schooner with yards on her main above
    its lower mast among them (`_masts_with_yards`, B3.4). And a settee on that mast, the
    bilander's main (package 75; Ext §5.4, §5.8): set after the cast as her after sail, on the
    lee side, the words naming it ("set the mainsail"). It is no driver in a manoeuvre:
    `after_gaff_sails`, which the heave-to, the wear and the gale read, never gives it."""
    with_yards = _masts_with_yards(ship)
    if len(with_yards) < 2:
        return []
    aftermost = min(with_yards, key=lambda m: m.x_m)
    return [
        sl
        for sl in ship.sails.values()
        if (drives_aft(sl) or sl.settee) and not sl.wrecked and ship.mast_of(sl) is aftermost
    ]


def _anchor_bearing(ship: Ship, anchor: Any) -> float | None:
    """The bearing from the ship to an anchor on the ground, radians true."""
    if anchor.ground_x is None or anchor.ground_y is None:
        return None
    d = ship.dyn
    return units.wrap_2pi(math.atan2(anchor.ground_x - d.x, anchor.ground_y - d.y))


class MoorScript(_AnchorScript):
    """Moor with two anchors and the hawse open (data/evolutions/moor.yaml)."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.second: Any = None
        self.phase_t = 0.0
        self.riding_m = 0.0
        self.far_m = 0.0

    def wants_her_stopped(self) -> str:
        return "she is mooring"

    def check(self, words: dict[str, Any]) -> str | None:
        from freesail.ship.parts import AnchorState

        if (why := self._no_tackle()) is not None:
            return why
        down = self.tackle.down()
        if not down:
            return "no anchor is down to moor from; come to an anchor first"
        if len([a for a in down if a.kind == "bower"]) >= 2:
            return "she is moored already"
        if self.ship.extra.get("aground"):
            return "she is aground"
        self.anchor = self.tackle.riding_by()
        named = self.params.get("anchor")
        self.second = self.tackle.by_words(named) if named else self.tackle.by_words("second")
        if self.second is None or self.second is self.anchor:
            return "no second anchor is to be had"
        if self.second.state not in (AnchorState.STOWED, AnchorState.READY):
            return f"{self.second.name} is {self.second.state.value}"
        depth = max(self.anchor.depth_m, 1.0)
        self.riding_m = _scope_wanted(self.ship, self.anchor, depth, None)
        whole = units.fathoms_to_m(self.anchor.cable_fathoms)
        self.far_m = min(2.0 * self.riding_m, whole - units.fathoms_to_m(5.0))
        if self.far_m <= self.anchor.scope_m + 1e-6:
            out = _fathoms_words(self.anchor.scope_fathoms)
            return f"{self.anchor.name} has {out} out already; there is no cable to moor with"
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = "veer"
        self.phase_t = 0.0

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        self.phase_t += dt
        self.wind = wind
        ship = self.ship
        if self.phase == "veer":
            if self._veer(dt, factor, self.far_m, "veer_fathoms_per_s"):
                self.phase = "let_go"
                self.phase_t = 0.0
                self.note(
                    f"Veered to {_fathoms_words(self.anchor.scope_fathoms)}; stand clear of "
                    f"{self.second.name}'s cable!"
                )
            return
        if self.phase == "let_go":
            if self.phase_t >= self.timing_value("stand_clear_s", 15.0) * factor:
                depth = _water_depth(ship)
                if depth is None:
                    self.fail("no bottom here to let go the second anchor in")
                    return
                _let_go(ship, self.second, depth)
                ship.note(
                    "notable",
                    "ship.anchored",
                    f"{_cap(self.second.name)} let go in {_depth_words(depth)}, the second "
                    f"anchor of the moor.",
                    ship.name,
                    {"anchor": self.second.to_dict()},
                )
                self.phase = "rig_capstan"
                self.phase_t = 0.0
                self.anchor.heaving = True
            return
        if self.phase == "rig_capstan":
            if self.phase_t >= self.timing_value("rig_capstan_s", 180.0) * factor:
                self.phase = "middle"
                self.phase_t = 0.0
                self.note(
                    f"Bring to on {self.anchor.name}'s cable and heave in; veer away on "
                    f"{self.second.name}'s."
                )
            return
        if self.phase == "middle":
            first_done = self._heave(dt, factor, self.riding_m, "heave_fathoms_per_s")
            rate = units.fathoms_to_m(self.timing_value("veer_fathoms_per_s", 1.0)) / max(
                factor, 1e-9
            )
            limit = min(self.riding_m, units.fathoms_to_m(self.second.cable_fathoms))
            self.second.scope_m = min(limit, self.second.scope_m + rate * dt)
            if first_done and self.second.scope_m >= limit - 1e-6:
                self.anchor.heaving = False
                self.second.brought_up = True  # moored: the moor's own line says how she lies
                self.finish()

    def words(self) -> dict[str, Any]:
        d = super().words()
        ship = self.ship
        b1 = _anchor_bearing(ship, self.anchor) if self.anchor is not None else None
        b2 = _anchor_bearing(ship, self.second) if self.second is not None else None
        wind_from = self.wind.direction_from if self.wind is not None else float(ship.dyn.heading)
        d.update(
            {
                "second": self.second.name if self.second is not None else "the second anchor",
                "first_point": units.point_name(b1) if b1 is not None else "one hand",
                "second_point": units.point_name(b2) if b2 is not None else "the other",
                "open_point": units.point_name(wind_from),
                "fathoms": _fathoms_words(units.m_to_fathoms(self.riding_m)),
            }
        )
        return d

    def remaining_s(self) -> float:
        return 1200.0 if self.phase != "middle" else 600.0


class UnmoorScript(_AnchorScript):
    """Unmoor: the lee anchor hove up first, to single anchor (data/evolutions/unmoor.yaml)."""

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.second: Any = None  # the anchor she rides by when it is done
        self.phase_t = 0.0
        self.hoist_s = 0.0
        self.riding_m = 0.0

    def check(self, words: dict[str, Any]) -> str | None:
        if (why := self._no_tackle()) is not None:
            return why
        down = [a for a in self.tackle.down() if a.kind == "bower"]
        if len(down) < 2:
            return (
                "she is not moored; she rides at single anchor"
                if self.tackle.down()
                else "no anchor is down"
            )
        if self.ship.extra.get("aground"):
            return "she is aground"
        world = _world_of(self.ship)
        wind_from = (
            float(world.wind.direction_from) if world is not None else float(self.ship.dyn.heading)
        )
        downwind = units.wrap_2pi(wind_from + math.pi)

        def lee_ness(a: Any) -> float:
            b = _anchor_bearing(self.ship, a)
            return abs(units.wrap_pi(b - downwind)) if b is not None else math.pi

        down.sort(key=lee_ness)
        self.anchor, self.second = down[0], down[1]
        self.riding_m = _scope_wanted(self.ship, self.second, max(self.second.depth_m, 1.0), None)
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = "rig_capstan"
        self.phase_t = 0.0
        self.anchor.heaving = True

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        from freesail.ship.parts import AnchorState

        self.t += dt
        self.phase_t += dt
        self.wind = wind
        ship = self.ship
        if self.phase == "rig_capstan":
            if self.phase_t >= self.timing_value("rig_capstan_s", 180.0) * factor:
                self.phase = "heave"
                self.phase_t = 0.0
                self.note("The messenger passed on the lee cable; heave round!")
            return
        if self.phase == "heave":
            # the weather cable veered to the riding scope as the lee one comes in
            rate = units.fathoms_to_m(self.timing_value("veer_fathoms_per_s", 1.0)) / max(
                factor, 1e-9
            )
            limit = min(self.riding_m, units.fathoms_to_m(self.second.cable_fathoms))
            if self.second.scope_m < limit:
                self.second.scope_m = min(limit, self.second.scope_m + rate * dt)
            if self._heave(dt, factor, max(self.anchor.depth_m, 1.0), "heave_fathoms_per_s"):
                self.phase = "break_out"
                self.phase_t = 0.0
                self.note(f"{_cap(self.anchor.name)}'s cable is up and down.")
            return
        if self.phase == "break_out":
            if self.phase_t >= self.timing_value("break_out_s", 60.0) * factor:
                self.anchor.state = AnchorState.AWEIGH
                end_lying_to(ship)  # weighing, she is hove to no longer (package 37f)
                self.anchor.heaving = False
                self.anchor.taut = False
                self.anchor.dragging = False
                self.anchor.cable_load_kn = 0.0
                self.anchor.holding_kn = 0.0
                self.hoist_s = units.m_to_fathoms(self.anchor.depth_m) / max(
                    self.timing_value("hoist_fathoms_per_s", 0.2), 0.01
                )
                ship.note(
                    "notable",
                    "ship.aweigh",
                    f"{_cap(self.anchor.name)} is aweigh.",
                    ship.name,
                    {"anchor": self.anchor.to_dict()},
                )
                self.phase = "hoist"
                self.phase_t = 0.0
            return
        if self.phase == "hoist":
            if self.phase_t >= self.hoist_s * factor:
                self.anchor.scope_m = 0.0
                self.anchor.ground_x = self.anchor.ground_y = None
                self.phase = "cat_and_fish"
                self.phase_t = 0.0
                self.note(f"{_cap(self.anchor.name)} up to the bows; hook the cat.")
            return
        if self.phase == "cat_and_fish":
            if self.phase_t >= self.timing_value("cat_and_fish_s", 300.0) * factor:
                self.anchor.state = AnchorState.STOWED
                self.finish()

    def words(self) -> dict[str, Any]:
        d = super().words()
        d["second"] = self.second.name if self.second is not None else "the other anchor"
        d["fathoms"] = _fathoms_words(self.second.scope_fathoms) if self.second is not None else ""
        return d

    def remaining_s(self) -> float:
        return 1500.0 if self.phase in ("rig_capstan", "heave") else 400.0


def _boat_out_s(script: Any) -> float:
    """The seconds to get the errand's boat out: hoisted out by the yard and stay tackles
    (`hoist_out_s`), or a boat towed astern hauled up alongside by her painter
    (`haul_alongside_s`; package 90, A4)."""
    from freesail.world.ports import BOAT_HAUL_ALONGSIDE_S

    if script.towed:
        return script.timing_value("haul_alongside_s", float(BOAT_HAUL_ALONGSIDE_S))
    return script.timing_value("hoist_out_s", 300.0)


def _boat_in_s(script: Any) -> float:
    """The seconds to have the errand's boat back: hoisted in (`hoist_in_s`), or a towed boat
    veered astern on her painter again (`veer_astern_s`; package 90, A4)."""
    from freesail.world.ports import BOAT_VEER_ASTERN_S

    if script.towed:
        return script.timing_value("veer_astern_s", float(BOAT_VEER_ASTERN_S))
    return script.timing_value("hoist_in_s", 300.0)


def _boat_out_words(script: Any) -> str:
    """The order that gets the errand's boat out: 'Hoist out the launch', or of a towed boat
    'Haul the boat up alongside' (package 90, A4)."""
    if script.towed:
        return f"Haul {script.boat_name} up alongside"
    return f"Hoist out {script.boat_name}"


def _alongside_phase(script: Any) -> str:
    """The boat's state back at the side: hoisting in, or a towed boat veering astern."""
    return "alongside, veering astern" if script.towed else "alongside, hoisting in"


class LayOutKedgeScript(_AnchorScript):
    """A kedge carried out by the boat and let go (data/evolutions/lay_out_kedge.yaml).
    Holds the ship and the boat (package 82, item 5: the boat's keeper reads the scripts
    that hold her, so that the kedge's boat is not denied while she is out)."""

    holds_subject = True
    # a boat towed astern on her painter (package 90, A4; a boat's `towed`), set by `check`
    # only for her: hauled up alongside and veered astern again, not hoisted out and in
    towed = False

    # the phases with the boat's crew in her, away from the ship's side (hoisting out, slinging
    # the kedge and hoisting in are deck work): the review of the lead's ruling 11
    CREW_AWAY_PHASES = ("pull_out", "pull_back")

    @property
    def crew_away(self) -> bool:
        return self.phase in self.CREW_AWAY_PHASES

    def wants_her_stopped(self) -> str:
        """She waits for her boat, which could not pull ahead of her; aground she has no way."""
        return "" if self.ship.extra.get("aground") else "the boat is laying out the kedge"

    def holds(self) -> set[str]:
        return {self.ship.name, "the boat"}

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.phase_t = 0.0
        self.out_m = 0.0
        self.pull_s = 0.0
        self.toward = 0.0
        self.boat_name = "the boat"
        self.ports: Any = None

    def check(self, words: dict[str, Any]) -> str | None:
        from freesail.ship.parts import AnchorState

        if (why := self._no_tackle()) is not None:
            return why
        self.anchor = next((a for a in self.tackle.anchors if a.kind == "kedge"), None)
        if self.anchor is None:
            return "she carries no kedge"
        if self.anchor.state not in (AnchorState.STOWED, AnchorState.READY):
            return f"the kedge is {self.anchor.state.value}"
        # aground is the kedge's own work: carried out to deep water and hove taut, its
        # strain heaves her off as the ground's grip lessens (`world.ground`)
        world = _world_of(self.ship)
        self.ports = getattr(world, "dealings", None)
        boat = self.ports.boat_spec() if self.ports is not None else None
        if boat is None:
            return "she carries no boat to lay it out with"
        if self.ports.boat.away:
            return f"{boat.name} is away"
        from freesail.world.boats import lost_boats

        lost = lost_boats(self.ship).get(boat.id)
        if lost:
            # a boat lost (swamped, cut adrift, or stove by a shot as she towed: the lead's
            # nudge 77, item 1) lays out no kedge till the yard replaces her, as she is sent on
            # no errand (`Dealings`) and manned by nobody (`boats.man_boat`); in the errands'
            # words, the yard's new one said (the lead's reader at nudge 86)
            return f"{boat.name} is lost: {lost['words']}; a new one is the yard's"
        from freesail.world.boats import too_much_sea

        sea = too_much_sea(world, world.own, boat)
        if sea:
            return f"there is too much sea for {boat.name} ({sea}): she would be swamped under it"
        self.boat_name = boat.name
        if getattr(boat, "towed", False):
            self.towed = True
        if _water_depth(self.ship) is None:
            return "no bottom here to lay a kedge in"
        toward = self.params.get("toward_deg")
        if toward is not None:
            self.toward = units.wrap_2pi(units.deg_to_rad(float(toward)))
        else:
            self.toward = float(self.ship.dyn.heading)
        fathoms = self.params.get("fathoms")
        whole = units.fathoms_to_m(self.anchor.cable_fathoms)
        self.out_m = (
            min(whole, units.fathoms_to_m(float(fathoms)))
            if fathoms
            else whole * self.timing_value("hawser_fraction", 0.75)
        )
        pace = units.knots_to_ms(self.timing_value("boat_pace_kn", 4.0))
        self.pull_s = self.out_m / max(pace, 0.1)
        return None

    # the phases before the kedge is let go from the boat (at the end of `pull_out`)
    BEFORE_LET_GO = ("ready", "hoist_out", "sling", "pull_out")
    # the phases with the boat alongside, hoisting out or in (deck work)
    ALONGSIDE = ("hoist_out", "sling", "hoist_in")

    def standing(self, words: dict[str, Any]) -> str | None:
        """Until the kedge is let go from the boat: the kedge still in the ship, and a bottom here
        to lay it in (she may drift while the work lies held: her cable parted), refused in the
        beginning's words (the lead's last list of 2026-11-14, 8). The boat away with it and the
        hawser's length are the beginning's, which its own going makes so; once the kedge is let
        go nothing of its beginning stands, the boat pulling back and hoisted in."""
        from freesail.ship.parts import AnchorState

        if self.phase not in self.BEFORE_LET_GO or self.anchor is None:
            return None
        if self.anchor.state not in (AnchorState.STOWED, AnchorState.READY):
            return f"the kedge is {self.anchor.state.value}"
        if _water_depth(self.ship) is None:
            return "no bottom here to lay a kedge in"
        return None

    def belayed(self) -> None:
        """Belayed, or refused as it is taken up, with the boat alongside (hoisting out, the kedge
        slinging, hoisting in): the boat is in the ship again and free, not left away on an errand
        nobody runs on (the lead's last list of 2026-11-14, 8: before it the boat's state stayed
        'hoisting out' for good, and every kedge after was refused, "the long-boat is away").
        Away from her side the boat is left as she is."""
        if self.ports is None or self.phase not in self.ALONGSIDE:
            return
        from freesail.world.ports import BoatState

        self.ports.boat = BoatState(boat_id=self.ports.boat.boat_id, boat_name=self.boat_name)

    def begin(self, words: dict[str, Any]) -> None:
        from freesail.world.ports import BoatState

        self.phase = "hoist_out"
        self.phase_t = 0.0
        if self.ports is not None:
            boat = self.ports.boat_spec()
            self.ports.boat = BoatState(
                away=True,
                boat_id=boat.id,
                boat_name=boat.name,
                errand="laying out the kedge",
                phase="hauling alongside" if self.towed else "hoisting out",
                since_tick=0,
            )

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        from freesail.ship.parts import AnchorState

        self.t += dt
        self.phase_t += dt
        self.wind = wind
        ship = self.ship
        if self.phase == "hoist_out":
            if self.phase_t >= _boat_out_s(self) * factor:
                self.phase = "sling"
                self.phase_t = 0.0
                if self.ports is not None:
                    self.ports.boat.phase = "the kedge slinging"
            return
        if self.phase == "sling":
            if self.phase_t >= self.timing_value("sling_s", 300.0) * factor:
                self.phase = "pull_out"
                self.phase_t = 0.0
                if self.ports is not None:
                    self.ports.boat.phase = "pulling out with the kedge"
                self.note(
                    f"{_cap(self.boat_name)} away with the kedge over her stern, paying out the "
                    f"hawser toward {units.point_name(self.toward)}."
                )
            return
        if self.phase == "pull_out":
            if self.phase_t >= self.pull_s:
                depth = _water_depth(ship)
                if depth is None:
                    self.fail("no bottom to let the kedge go in")
                    return
                hx, hy = _hawse(ship)
                ex, ey = units.heading_vector(self.toward)
                self.anchor.state = AnchorState.DOWN
                self.anchor.ground_x, self.anchor.ground_y = (
                    hx + ex * self.out_m,
                    hy + ey * self.out_m,
                )
                # the depth where the kedge lies, not under the ship, and the hawser paid
                # out to reach it there, slack along the ground till it is hove taut
                # (package 68; the cold review's CR2-01: the scope was the boat's
                # horizontal run, the first depth refresh over-stretched it, and the kedge
                # "came home" a minute after it was let go, before anyone hove)
                there = _kedge_depth(ship, self.anchor.ground_x, self.anchor.ground_y)
                depth = depth if there is None else there
                self.anchor.depth_m = depth
                self.anchor.scope_m = math.hypot(self.out_m, depth)
                self.anchor.bottom = str(ship.extra.get("bottom", "") or "")
                self.anchor.taut = False
                self.anchor.dragging = False
                self.anchor.cable_load_kn = 0.0
                ship.note(
                    "notable",
                    "ship.anchored",
                    f"The kedge let go from {self.boat_name} "
                    f"{_fathoms_words(units.m_to_fathoms(self.out_m))} to the "
                    f"{units.point_name(self.toward)}.",
                    ship.name,
                    {"anchor": self.anchor.to_dict()},
                )
                self.phase = "pull_back"
                self.phase_t = 0.0
                if self.ports is not None:
                    self.ports.boat.phase = "pulling back"
            return
        if self.phase == "pull_back":
            if self.phase_t >= self.pull_s:
                self.phase = "hoist_in"
                self.phase_t = 0.0
                if self.ports is not None:
                    self.ports.boat.phase = _alongside_phase(self)
            return
        if self.phase == "hoist_in":
            if self.phase_t >= _boat_in_s(self) * factor:
                if self.ports is not None:
                    from freesail.world.ports import BoatState

                    self.ports.boat = BoatState(
                        boat_id=self.ports.boat.boat_id, boat_name=self.boat_name
                    )
                self.finish()

    def words(self) -> dict[str, Any]:
        d = super().words()
        d.update(
            {
                "boat": self.boat_name,
                "boat_out": _boat_out_words(self),
                "fathoms": _fathoms_words(units.m_to_fathoms(self.out_m)),
                "point": units.point_name(self.toward),
            }
        )
        return d

    def remaining_s(self) -> float:
        return max(60.0, 2.0 * self.pull_s)


class SendBoatScript(Script):
    """The boat sent ashore and back (data/evolutions/send_boat.yaml): a passage by
    distance at a boat's pace; what she does ashore and brings back is the port's
    (`freesail.world.dealings.Dealings.boat_phase`). Holds the boat and not the ship."""

    holds_subject = False
    # a boat towed astern on her painter (package 90, A4; a boat's `towed`), set by `check`
    # only for her: hauled up alongside and veered astern again, not hoisted out and in
    towed = False

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.phase_t = 0.0
        self.pull_s = 0.0
        self.ashore_s = 0.0
        self.boat_name = "the boat"
        self.ports: Any = None

    # the phases with her crew in her, away from the ship's side (hoisting out and in is deck work)
    CREW_AWAY_PHASES = ("pull_out", "ashore", "pull_back")

    def left_words(self) -> str | None:
        """'the helm and the yards left as they stand, the boat veered astern again on her
        painter': belayed as her boat towed astern is hauled up alongside (the lead's nudge 104,
        from the tartane's report §18.8), in the tow's words, and where the belay leaves her: in
        tow, as her snapshot reads her once her dealings stand her errand down (nudge 107, item
        5: "the boat hauling up alongside" was true for the moment of the order alone). The
        runner's said the phase by its name, "... left as they stand at hoist out", of a boat
        never hoisted out. None otherwise, for the runner's words as before: a boat on the booms
        is hoisted out. (Coming back, she is away on her errand until she is veered astern, and
        no work of the deck's to belay.)"""
        if not self.towed or self.phase != "hoist_out":
            return None
        return (
            f"the helm and the yards left as they stand, {self.boat_name} veered astern again on "
            "her painter"
        )

    @property
    def crew_away(self) -> bool:
        return self.phase in self.CREW_AWAY_PHASES

    def holds(self) -> set[str]:
        return {"the boat"}

    def check(self, words: dict[str, Any]) -> str | None:
        world = _world_of(self.ship)
        self.ports = getattr(world, "dealings", None)
        if self.ports is None:
            return "there is no port here to send her to"
        port = self.ports.ports.get(str(self.params.get("port") or ""))
        if port is None:
            return "no port is named for the boat to go to"
        boat = self.ports.boat_spec()
        if boat is None:
            return "she carries no boat"
        self.boat_name = boat.name
        if getattr(boat, "towed", False):
            self.towed = True
        from freesail.world.ports import BOAT_ASHORE_S, LIGHTER_S_PER_TON

        distance = self.ports.to_shore_m(port)
        pace = units.knots_to_ms(self.timing_value("boat_pace_kn", 4.0))
        self.pull_s = distance / max(pace, 0.1)
        errand = str(self.params.get("errand") or "prices")
        # goods go by the port's lighter while the boat is at the quay: so many tons
        tons = sum(
            float(item.get("tons", 0.0))
            for item in self.ports.boat.carrying
            if item.get("kind") in ("purchase", "sale")
        )
        self.ashore_s = float(BOAT_ASHORE_S.get(errand, 1800)) + tons * LIGHTER_S_PER_TON
        # what she carries on the errand, kept by the errand itself: the boat's state is made
        # afresh when she is lost (`world.boats.lose_boat`), and the goods with it
        self.carried = [
            dict(item)
            for item in self.ports.boat.carrying
            if item.get("kind") in ("purchase", "sale")
        ]
        self.port_id = self.ports.boat.port_id  # the market of her errand, kept with them
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = "hoist_out"
        self.phase_t = 0.0

    def _say(self, phase: str) -> None:
        if self.ports is None:
            return
        for severity, kind, text, data in self.ports.boat_phase(phase):
            self.ship.note(severity.value, kind, text, self.ship.name, data)

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        if self.ports is not None and getattr(self.ports.boat, "lost", None):
            # the boat lost on her errand (stove, swamped, gone adrift): the errand ends there,
            # and what was bought or sold in her is said lost with her, paid once and never
            # again (the lead's word of 2026-11-14 on package 115 D2); she is not hoisted in
            # a sale is had when the goods are landed: lost before she reached the quay, it
            # is void (the lead's reading of part D at 60af48e, item 4)
            landed = self.phase in ("ashore", "pull_back", "hoist_in")
            carried = list(getattr(self, "carried", []) or [])
            port_id = getattr(self, "port_id", None)
            self.fail(self.ports.lost_on_errand(carried, landed=landed, port_id=port_id))
            return
        self.t += dt
        self.phase_t += dt
        if self.phase == "hoist_out":
            if self.phase_t >= _boat_out_s(self) * factor:
                self.phase = "pull_out"
                self.phase_t = 0.0
                self._say("away")
            return
        if self.phase == "pull_out":
            if self.phase_t >= self.pull_s:
                self.phase = "ashore"
                self.phase_t = 0.0
                self._say("ashore")
            return
        if self.phase == "ashore":
            if self.phase_t >= self.ashore_s:
                self.phase = "pull_back"
                self.phase_t = 0.0
                self._say("returning")
            return
        if self.phase == "pull_back":
            if self.phase_t >= self.pull_s:
                self.phase = "hoist_in"
                self.phase_t = 0.0
                if self.ports is not None:
                    self.ports.boat.phase = _alongside_phase(self)
            return
        if self.phase == "hoist_in":
            if self.phase_t >= _boat_in_s(self) * factor:
                self._say("alongside")
                self.finish()

    def words(self) -> dict[str, Any]:
        back = "veered astern on her painter again" if self.towed else "hoisted in"
        if self.ports is not None and getattr(self.ports.boat, "lost", None):
            back = "is left there"  # her ship gone down meanwhile (carried fault 641)
        return {
            "boat": self.boat_name,
            "boat_cap": _cap(self.boat_name),
            "boat_out": _boat_out_words(self),
            "boat_back": back,
        }

    def remaining_s(self) -> float:
        # the boat out and in again: 300 s each, or a towed boat's (package 90, A4)
        out_s, in_s = (_boat_out_s(self), _boat_in_s(self)) if self.towed else (300.0, 300.0)
        left = {
            "hoist_out": 2 * self.pull_s + self.ashore_s + out_s + in_s,
            "pull_out": self.pull_s + self.ashore_s + in_s + self.pull_s,
            "ashore": self.ashore_s + self.pull_s + in_s,
            "pull_back": self.pull_s + in_s,
            "hoist_in": in_s,
        }
        return max(0.0, left.get(self.phase, 600.0) - self.phase_t)


class _BoatPlaceScript(PhasedScript):
    """The errands' boat moved between the booms and the tow, unmanned, by the ship's hands (the
    owner's T-h and B-1 to B-7 of 2026-12-05; docs/design/Design-Package90-Boat.md §2.2): one
    boat stands for all (`world.boats.errands_boat`), and her place is her `towed`. Two phases of
    the port's own figures, stretched by the runner's factor for a company short of hands. Holds
    the boat and not the ship, as her errands do, so that the sails are tended meanwhile. Refused
    at the order, as it begins, and as it is taken up after lying held (`standing`), in the words
    of `world.boats`."""

    boat_id = ""  # the boat ordered; "" in a game saved before it was kept

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        from freesail.world.boats import errands_boat

        super().__init__(ship, params, timing)
        self.boat_name = "the boat"
        boat = errands_boat(ship)
        if boat is not None:
            self.boat_id, self.boat_name = boat.id, boat.name

    @property
    def holds_subject(self) -> bool:
        """Not the ship, as her errands hold her not (`Runner._holds`); but given while she is
        coming to her anchor, the ship too, so that it waits behind her coming to and is said to
        ("'Veer the boat astern' will follow 'come to anchor', which the hands are still at.";
        fault 81, the trunk's note at b37b133a: it was told it waited for hands, and was gone
        when she brought up). Given before, `waits_yet` keeps it."""
        return self.index < 0 and coming_to_anchor(self.ship)

    def waits_yet(self) -> bool:
        """Kept waiting while she comes to her anchor, given before her coming to as after it
        (the runner reads `holds_subject` as the order is given, and work waits behind work
        given before it): her way till she has brought up is the come-to's (fault 81: the
        cutter's veer given 240 s before `come to an anchor`, waiting behind her setting of
        plain sail, was begun as her hands came free to furl, with her falling back on her cable
        at 0.6 knots, and was refused for her sternway, "wait until she has headway")."""
        return coming_to_anchor(self.ship)

    def holds(self) -> set[str]:
        return {"the boat"}

    def refused(self, world: Any, dealings: Any) -> str:
        raise NotImplementedError

    def _lost(self) -> str | None:
        """The words where the boat ordered is lost since: the order was for her and not for the
        next of them, who was said to be "aboard, griped on the booms" in her stead (carried fault
        682)."""
        from freesail.world.boats import lost_boats

        lost = lost_boats(self.ship).get(self.boat_id)
        if not lost:
            return None
        return f"{lost['name']} is lost: {lost['words']}; a new one is the yard's"

    def _refusal(self) -> str | None:
        world = _world_of(self.ship)
        return self._lost() or self.refused(world, getattr(world, "dealings", None)) or None

    def check(self, words: dict[str, Any]) -> str | None:
        return self._refusal()

    def standing(self, words: dict[str, Any]) -> str | None:
        """Through the work, as at its beginning (`world.boats`'s refusals, read afresh and not
        through `check`): the boat still the ship's to work (not lost, stove or away), her place
        not yet moved, and the ship's way and the sea still such as she may be moved in. Held
        while the ship gathers way, the sea gets up, or the boat is stove, it is refused when
        taken up and not run on (the lead's last list of 2026-11-14, 8). Her own going moves
        none of these till its last phase ends."""
        return self._refusal()

    # the place the order puts her in: in tow (veered astern) or on the booms (hoisted in)
    to_tow = True

    def done_already(self) -> bool:
        """Whether, refused, it is because she is in the place ordered already
        (`world.boats.placed_already`): the runner then says the refusal's words as done, in its
        routine line, and not as a failure (`Runner._done_already`; fault 81's words)."""
        from freesail.world.boats import placed_already

        if self._lost():
            return False
        world = _world_of(self.ship)
        return placed_already(self.ship, getattr(world, "dealings", None), self.to_tow)

    def words(self) -> dict[str, Any]:
        return {"boat": self.boat_name, "boat_cap": _cap(self.boat_name)}


class VeerBoatAsternScript(_BoatPlaceScript):
    """`veer the boat astern` (data/evolutions/veer_boat_astern.yaml): the boat hoisted out by the
    yard and stay tackles and veered astern on her painter, in tow from then (her drag on the
    ship, `world.boats.keep_in_tow`). Belayed while she is hoisted out, she is left on the booms;
    once she is veered, in tow."""

    DEFAULTS = {"hoist_out": 300.0, "veer_astern": 60.0}

    def refused(self, world: Any, dealings: Any) -> str:
        from freesail.world.boats import veer_astern_refused

        return veer_astern_refused(world, self.ship, dealings)

    def begin(self, words: dict[str, Any]) -> None:
        self.start_phases(["hoist_out", "veer_astern"])

    def end_phase(self, name: str) -> None:
        if name == "veer_astern":
            from freesail.world.boats import put_in_tow

            put_in_tow(self.ship)

    def belayed(self) -> None:
        super().belayed()
        if self.phase == "veer_astern":
            from freesail.world.boats import put_in_tow

            put_in_tow(self.ship)  # in the water: left in tow (no place alongside is kept)

    def left_words(self) -> str | None:
        if self.phase == "veer_astern":
            return (
                f"the helm and the yards left as they stand, {self.boat_name} veered astern on "
                "her painter"
            )
        return f"the helm and the yards left as they stand, {self.boat_name} left on the booms"


class HoistInBoatScript(_BoatPlaceScript):
    """`hoist in the boat` (data/evolutions/hoist_in_boat.yaml): the boat in tow hauled up
    alongside by her painter and hoisted in by the yard and stay tackles, griped on the booms
    (her drag off the ship at once, `world.boats.take_aboard`). Belayed before she is in, she is
    veered astern on her painter again and left in tow."""

    DEFAULTS = {"haul_alongside": 60.0, "hoist_in": 300.0}
    to_tow = False

    def refused(self, world: Any, dealings: Any) -> str:
        from freesail.world.boats import hoist_in_refused

        return hoist_in_refused(world, self.ship, dealings)

    def begin(self, words: dict[str, Any]) -> None:
        self.start_phases(["haul_alongside", "hoist_in"])

    def end_phase(self, name: str) -> None:
        if name == "hoist_in":
            from freesail.world.boats import take_aboard

            take_aboard(self.ship)

    def left_words(self) -> str | None:
        return (
            f"the helm and the yards left as they stand, {self.boat_name} veered astern on her "
            "painter again"
        )


# ---------------------------------------------------------------------------
# The fishing gear (package 56; spec M7b §21a)
# ---------------------------------------------------------------------------


class FishingGearScript(Script):
    """The gear shot or hauled (data/evolutions/shoot_*.yaml, haul_*.yaml): one phase of
    the file's time with the hands at it (`shoot_s` or `haul_s`, stretched by the
    weather's factor); shot, the gear is in the water fishing (`world.fishing.GearOut`,
    the World's fishery, which takes the catch a minute at a time by the one catch
    function); hauled, its take is struck below into the well and the hold. Holds the
    gear (and the boat, for the seine) and not the ship, so that the helm and the sheets
    are worked while the hands are at it. The orders' checks are `orders.fishing`'s."""

    holds_subject = False

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.kind = str(params.get("gear") or "")
        self.action = str(params.get("action") or "shoot")
        self.ground_id = str(params.get("ground") or "")
        self.catch_words = ""
        self.phase_t = 0.0

    def holds(self) -> set[str]:
        return {"the fishing gear", "the boat"} if self.kind == "seine" else {"the fishing gear"}

    def _fishery(self) -> Any:
        world = _world_of(self.ship)
        return getattr(world, "fishery", None) if world is not None else None

    def check(self, words: dict[str, Any]) -> str | None:
        fishery = self._fishery()
        if fishery is None or fishery.carries(self.kind) is None:
            return f"she carries no {self.kind}"
        if self.action == "shoot" and fishery.out is not None:
            return f"{fishery.out.name} is in the water already"
        if self.action == "haul" and (fishery.out is None or fishery.out.kind != self.kind):
            return f"the {self.kind} is not in the water"
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.phase = self.action
        self.phase_t = 0.0
        if self.action == "haul":
            fishery = self._fishery()
            if fishery is not None and fishery.out is not None:
                fishery.out.state = "hauling"

    def _duration(self) -> float:
        return self.timing_value(f"{self.action}_s", 1800.0)

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        self.phase_t += dt
        if self.status != "running":
            return
        if self.phase_t < self._duration() * factor:
            return
        from freesail.world import fishing

        world = _world_of(self.ship)
        fishery = self._fishery()
        if world is None or fishery is None:
            self.fail("she is in no world to fish in")
            return
        if self.action == "shoot":
            gear = fishery.carries(self.kind)
            fishery.out = fishing.GearOut(
                gear.id, self.kind, gear.name, self.ground_id, world.clock.tick
            )
            self.catch_words = ""
            fishing.rig_gear_drag(world, fishery)
        else:
            self.catch_words, _ = fishing.haul_into(world, fishery)
        self.finish()

    def belayed(self) -> None:
        # a haul belayed leaves the gear in the water, fishing again; a shot belayed is
        # hauled back aboard empty, as it went
        fishery = self._fishery()
        if self.action == "haul" and fishery is not None and fishery.out is not None:
            fishery.out.state = "fishing"

    def remaining_s(self) -> float:
        return max(0.0, self._duration() - self.phase_t)

    def words(self) -> dict[str, Any]:
        fishery = self._fishery()
        gear = fishery.carries(self.kind) if fishery is not None else None
        name = gear.name if gear is not None else f"the {self.kind}"
        return {"gear": name, "Gear": _cap(name), "catch": self.catch_words}


class ChangeLateenScript(Script):
    """A whole lateen's yard shifted round its mast by itself, standing on her course (package
    90, A1a; `data/evolutions/change_lateen.yaml`; Design-Package90-Engine.md §2.3 items 2 and
    3): the parrel eased and the weather runners cast off, the yard peaked up by its halyard and
    its car passed round abaft the mast (the lead's ruling), the tack shifted to the new weather
    side and the runners set up again, the sheet drawn on the new lee. The yard is never lowered,
    as a lug's and a settee's are. The sail draws nothing while it is shifted (in its gear), and
    is set again on the lee side of the wind as the deck reads it when the work is done
    (`Sail.lug_side`), its single sheet to leeward. Its seconds are its yard's length at
    `LATEEN_SHIFT_ALONE_S_PER_M`, by the weather and the hands (the runner's factor), and its
    party one able hand for each `LATEEN_YARD_M_A_HAND` of yard, at least `LATEEN_LEAST_PARTY`:
    all hands are called for it, and the party's numbers term over the hands her company can give
    is taken here (`party_term`), so that no post holds it and a small company has the hands at
    any hour. Belayed, it is left in its gear where its yard
    hangs, and the line says so (`left_words`). Its file's preconditions refuse a lateen cut at
    the mast, blown out, unbent or not set, and one to leeward of its mast already."""

    # class defaults (a checkpoint from before the lead's nudge 48): the yards a belay of a
    # manoeuvre handed on, by sail id, their seconds still to come before the weather and the
    # hands (`HANDED_ON`), worked at no lighter a rate than the manoeuvre's (`params["rate"]`),
    # and the yard the last line names
    handed: dict[str, float] | None = None
    said_id: str | None = None

    def __init__(self, ship: Ship, params: dict[str, Any], timing: dict[str, float]):
        super().__init__(ship, params, timing)
        self.sail_id: str | None = (
            params.get("sail") if isinstance(params.get("sail"), str) else None
        )
        self.side: str | None = None
        self.left_s = 0.0

    def _sail(self) -> Sail | None:
        return self.ship.sails.get(self.sail_id) if self.sail_id else None

    def standing(self, words: dict[str, Any]) -> str | None:
        """Through the work: the sail and its yard and mast standing (read as it is taken up
        again after a belay; its file's preconditions read them as it begins)."""
        sail = self._sail() or _subject_sail(self.ship, self.params, words)
        if sail is None:
            return None
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        name = part_name(self.ship, sail.id)
        if sail.wrecked:
            return f"the {name} is wrecked"
        if any(sp.wrecked for sp in self.ship.spar_chain(sail)):
            return f"the {name}'s yard or mast is wrecked"
        return None

    def parts_named(self) -> str | None:
        """The yards a belay handed on and still in hand, named all, so that the work is "shifting
        the mainsail and the foresail and the mizen" wherever it is named: the work the hands
        are at, the belay of it, the call (the lead's nudge 49, item 4: before, "the watch is
        shifting the mainsail" was said of three yards). None for the shift by itself."""
        handed = self.handed if self.handed is not None else self.params.get(HANDED_ON)
        if not isinstance(handed, dict) or not handed:
            return None
        return names_of_sails(self.ship, [self.ship.sails[i] for i in handed])

    def holds(self) -> set[str]:
        held = {self.sail_id} if self.sail_id else set()
        # read by the runner as the work is made, before it begins: the yards handed on by the
        # params, then by what is left of them
        handed = self.handed if self.handed is not None else self.params.get(HANDED_ON)
        if isinstance(handed, dict):
            held |= set(handed)
            if handed:
                # work handed on holds the ship as the manoeuvre it stands for held her, so that
                # no manoeuvre begins while a lateen of hers is in its gear in it: it waits
                # behind the work, and its order says so (the lead's nudge 51, item 1: before,
                # a fill away belayed a second into its change and given again began at once,
                # "Filled away" at 49 s against 254 and 544 m further to windward in half an
                # hour on the polacre probe)
                held.add(self.ship.name)
        return held

    def begin(self, words: dict[str, Any]) -> None:
        handed = self.params.get(HANDED_ON)
        if isinstance(handed, dict) and handed:
            # handed on by a manoeuvre belayed (the lead's nudge 48, item 1): the yards are in
            # their gear already, each with the seconds it had left, going round to the side the
            # manoeuvre took them
            self.handed = {i: float(v) for i, v in handed.items() if i in self.ship.sails}
            self.side = str(self.params.get("side") or "") or None
            self.phase = "shift"
            return
        sail = _subject_sail(self.ship, self.params, words)
        self.sail_id = sail.id if sail is not None else None
        if sail is None:
            self.fail("there is no such lateen")
            return
        # the new lee, the side opposite the wind as the deck reads it: where the yard goes
        self.side = "larboard" if self.ship.dyn.apparent_wind_angle >= 0.0 else "starboard"
        seconds = lateen_yard_m(self.ship, sail) * self.timing_value(
            "shift_s_per_m", LATEEN_SHIFT_ALONE_S_PER_M
        )
        # its party's numbers term (all hands are called, the party the yard's): a company too
        # small for the party takes the longer, never the shorter for more hands
        self.left_s = max(seconds, 0.0) * party_term(self.ship, lateen_party(self.ship, sail))
        sail.state = SailState.IN_THE_GEAR  # peaked up and passed round: drawing nothing
        self.phase = "shift"

    def _set_on_its_side(self, sail: Sail, awa: float | None = None) -> None:
        sail.state = SailState.SET
        sail.lug_side = self.side
        draw_sheets(self.ship, [sail], None, awa)
        for ln in self.ship.sheets_of(sail):
            ln.held_side = None  # its single sheet lies to leeward of the wind

    def _lies(self, sail: Sail) -> str:
        """'it stands to leeward of the mast', or, set on the weather side (a yard handed on goes
        round to the side the manoeuvre took it), 'it lies on the mast, to windward'."""
        lee = "larboard" if self.ship.dyn.apparent_wind_angle >= 0.0 else "starboard"
        if sail.lug_side == lee:
            return "it stands to leeward of the mast"
        return "it lies on the mast, to windward"

    def tick(self, dt: float, wind: Wind, factor: float) -> None:
        self.t += dt
        if self.handed is not None:
            self._tick_handed(dt, factor, self._handed_awa(wind))
            return
        sail = self._sail()
        if sail is None or self.side is None:
            return
        befallen = lateen_shift_befallen(self.ship, sail)
        if befallen is not None:
            # blown out, its yard or mast carried away, its halyard, sheet or tack parted while
            # it was being shifted: the work ends in its own words, the sail as the casualty left
            # it (the lead's nudges 46 and 48: before, it ended "Shifted the mainsail" set)
            self.fail(befallen)
            return
        self.left_s -= dt / max(factor, 1e-6)
        if self.left_s > 0.0:
            return
        self._set_on_its_side(sail)
        self.finish()

    def _handed_awa(self, wind: Wind) -> float | None:
        """The apparent wind each yard handed on has its sheet drawn for: the manoeuvre's own,
        close-hauled on the way it reckoned with (`Script.lateen_way`; None, her way now), so
        that a belay leaves no sail trimmed otherwise than the manoeuvre would have left it
        (the lead's nudge 51, item 1: before, the deck's reading as it was set, the xebec's
        foresail hauled to 0.90 against the fill away's 0.70, and 29 m further to windward in
        half an hour). Handed on by a save from before, which names no way: the deck's
        reading, as then."""
        if "way" not in self.params:
            return None
        way = self.params.get("way")
        return full_and_by_apparent(self.ship, wind, float(self.ship.dyn.u if way is None else way))

    def _tick_handed(self, dt: float, factor: float, awa: float | None = None) -> None:
        """The yards a belay handed on: each set on its side when its seconds are done, worked at
        no lighter a rate than the manoeuvre's at the belay, so never sooner than it would have
        been, and said; each that something befalls let be and said; the work done with the
        last."""
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        assert self.handed is not None
        for i in list(self.handed):
            sail = self.ship.sails[i]
            befallen = lateen_shift_befallen(self.ship, sail)
            if befallen is None:
                # never lighter than the manoeuvre's rate at the belay
                rate = max(factor, float(self.params.get("rate") or 1.0), 1e-6)
                self.handed[i] -= dt / rate
                if self.handed[i] > 0.0:
                    continue
                self._set_on_its_side(sail, awa)
            del self.handed[i]
            self.said_id = i
            if not self.handed:
                if befallen is not None:
                    self.fail(befallen)
                else:
                    self.finish()
                return
            name = part_name(self.ship, i)
            if befallen is not None:
                text = f"Could not shift the {name}: {befallen}."
                self.ship.note("notable", "evolution.failed", text, self.ship.name)
            else:
                text = f"Shifted the {name}; {self._lies(sail)}."
                self.ship.note("notable", "sail.dipped", text, self.ship.name)

    def remaining_s(self) -> float:
        if self.handed:
            rate = float(self.params.get("rate") or 1.0)
            return max(0.0, max(self.handed.values()) * rate)
        return max(0.0, self.left_s)

    def left_words(self) -> str | None:
        """'the mainsail in its gear, its yard not yet shifted round the mast': belayed, the
        sail is left drawing nothing where its yard hangs; so the yards a belay handed on, belayed
        in their turn (the lead's nudge 48: allowed as built, there being no gain in it)."""
        if self.status != "running" or self.side is None:
            return None
        if self.handed:
            sails = [self.ship.sails[i] for i in self.handed]
            if len(sails) == 1:
                return (
                    f"{names_of_sails(self.ship, sails)} in its gear, its yard not yet shifted "
                    "round the mast"
                )
            return (
                f"{names_of_sails(self.ship, sails)} in their gear, their yards not yet shifted "
                "round their masts"
            )
        sail = self._sail()
        if sail is None:
            return None
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        name = part_name(self.ship, sail.id)
        return f"the {name} in its gear, its yard not yet shifted round the mast"

    def words(self) -> dict[str, Any]:
        out: dict[str, Any] = {"side": self.side or ""}
        said = self.ship.sails.get(self.said_id) if self.said_id else self._sail()
        if said is not None:
            out["it_stands"] = self._lies(said)
        if self.said_id:
            from freesail.evolutions.runner import part_name  # local import to avoid a cycle

            out["sail"] = part_name(self.ship, self.said_id)
        return out


SCRIPTS: dict[str, type[Script]] = {
    "tack": TackScript,
    "change_lateen": ChangeLateenScript,  # package 90, A1a
    "trim_sheet": TrimSheetScript,
    "wear": WearScript,
    "heave_to": HeaveToScript,
    "fill_away": FillAwayScript,
    "send_down": SendDownScript,
    "sway_up": SwayUpScript,
    "unbend": UnbendScript,
    "bend": BendScript,
    "shift": ShiftScript,
    "clear_wreck": ClearWreckScript,
    "shift_spar": ShiftSparScript,
    "reeve": ReeveScript,
    "loose_to_dry": LooseToDryScript,
    "furl_all": FurlAllScript,
    "boxhaul": BoxHaulScript,
    "box_off": BoxOffScript,
    "lie_a_try": LieATryScript,
    "scud": ScudScript,
    "back_and_fill": BackAndFillScript,
    # the ground tackle (package 34)
    "come_to_anchor": ComeToAnchorScript,
    "let_go_anchor": LetGoAnchorScript,
    "veer_cable": VeerCableScript,
    "heave_short": HeaveShortScript,
    "heave_in": HeaveInScript,
    "weigh_anchor": WeighAnchorScript,
    "cat_and_fish": CatAndFishScript,
    "back_anchor": BackAnchorScript,
    # the port (package 35)
    "get_under_way": GetUnderWayScript,
    "moor": MoorScript,
    "unmoor": UnmoorScript,
    "lay_out_kedge": LayOutKedgeScript,
    "send_boat": SendBoatScript,
    "veer_boat_astern": VeerBoatAsternScript,
    "hoist_in_boat": HoistInBoatScript,
    # the fishing gear (package 56)
    "fishing_gear": FishingGearScript,
}

# the quarters' evolutions (package 70): clearing for action, the beat, the guns cast
# loose and secured, in their own module (it builds on `PhasedScript`, so the import is
# this late one)
from freesail.evolutions.action_scripts import ACTION_SCRIPTS  # noqa: E402

SCRIPTS.update(ACTION_SCRIPTS)
from freesail.evolutions.repair_scripts import REPAIR_SCRIPTS  # noqa: E402

SCRIPTS.update(REPAIR_SCRIPTS)  # package 73: the damage control's evolutions
from freesail.evolutions.fight_scripts import FIGHT_SCRIPTS  # noqa: E402

SCRIPTS.update(FIGHT_SCRIPTS)  # package 73: the grapple and the small arms served
from freesail.evolutions.sweep_scripts import SWEEP_SCRIPTS  # noqa: E402

SCRIPTS.update(SWEEP_SCRIPTS)  # package 90, A7: a ship's own sweeps
