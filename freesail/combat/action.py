"""The action's tick (spec M7 §8a, §9, §10; package 70): each World's battery served and
fired, the shot resolved against the mark's body, the lines each ship's people can see,
and the strike by morale; called from `World.tick` for the player's World and for each
crewed World alike (one brain, two bodies: a crewed ship fights the player's as the
player's fights hers).

**The mark.** The battery's target is a sail as the lookout names her (the far vessel's
id, or the player's ship under `PLAYER_ID` to a crewed enemy). Her body is her crewed
World's ship when she is crewed (the shot lands in her part graph and her muster), the
player's ship when she is the player's, or the far vessel herself when she is far (the
damage summed on her for 74 to build the far fight from). The truth of where she is, her
head and her heel comes from her body; what the firer's people **see** of the fall of shot
is the battery's minute line (struck, short, over; a spar coming down); what the mark's
people see is her own minute line (the hits as they land, the men hurt), in her own log,
by what they can see. The truth sees both (the director's `truth`).

**Recognition before fire (rule 3, the least of it).** The first shot at a mark not made
out as an enemy (her colours not read, or her nation not at war with the firer's) is not
refused: the firer's log says so and the consequence (every port and ship that hears of
it treats her as a pirate: `ship.extra["outlaw"]`, which the ports' stance reads), and the
mark's captain treats the firer as an enemy from then on (`fired_on`), whatever her
colours: the shot is written in the one record of who has fired on whom (`relations.fired`;
the lead's last list of 2026-11-14, item 2), which the far rounds write too and every judge of
the mark reads, her far brain and her hull's captain alike.

**A mark that changes hands** (the lead's last list, item 5): the battery's mark is a relation
laid on her people, and a change of hands (`relations.changed_hands`: taken, retaken, restored)
tells her World; at its next tick the one answer (`relations.still`, `MARK`) is asked of her as
she now is, and where she is no mark the fire is held and the deck told why, as a strike holds
it (`_watch_struck`). Before it the guns fired as they bore into a French prize retaken by a
British cruiser, her own people aboard and her own colours up.

**The strike.** Once a minute each ship under fire judges her morale (`morale.py`); under
the doctrine's line the colours are struck: the battery holds, the state is written for
the captain's machine and the lookout, and both logs say it.
"""

from __future__ import annotations

import math
from typing import Any

from freesail import units
from freesail.combat import filling, marks
from freesail.combat import hits as HITS
from freesail.combat.guns import Battery, FireMode, Firer, Target, battery_of
from freesail.combat.morale import UNDER_FIRE_S, morale_of
from freesail.combat.shot import range_words
from freesail.core.events import Severity
from freesail.crew.model import number_words
from freesail.crew.quarters import quarters_of
from freesail.world import relations as R
from freesail.world.geo import bearing_and_distance
from freesail.world.ships import PLAYER_ID
from freesail.world.sight import UNSEEN

__all__ = ["GUNNERY_STREAM", "strike", "target_of", "tick_action"]

GUNNERY_STREAM = "gunnery"
# how near a witness of a ship's fire must be to tell what colours she showed, in metres
WITNESS_M = 8.0 * units.NAUTICAL_MILE
_CHANGED_HANDS = R.CHANGED_HANDS


class _LazyStream:
    """The gunnery's random stream, opened at the first draw: a ship with guns that never
    fires opens no stream, and the sailing's list of streams is as it was (the strain's
    determinism test pins it)."""

    def __init__(self, world: Any) -> None:
        self._world = world
        self._stream: Any = None

    def random(self) -> float:
        if self._stream is None:
            self._stream = self._world.rng.stream(GUNNERY_STREAM)
        return self._stream.random()


def tick_action(world: Any) -> None:
    """One tick of the action for this World's ship."""
    ship = world.ship
    battery = battery_of(ship)
    if battery is None:
        return
    quarters = quarters_of(ship)
    if battery.exercise and (quarters is None or not quarters.at_quarters):
        # practice and resupply (between packages 72 and 73): the dumb show is the hands'
        # work at quarters, and ends when they are piped down from them; no order could end
        # it after, `cease exercising` wanting the hands at quarters (judgement)
        battery.end_exercise()
    tick = world.clock.tick
    minute = world.clock.ship_time.second == 0
    target = target_of(world, battery.target) if battery.target else None
    if target is not None and battery.target_relative_rad is None:
        her = R.ship_of(world, battery.target)
        if getattr(her, "struck", False):
            # she shows again, and struck unseen: told, and the fire on her held, before a round
            _watch_struck(world, battery, tick)
    if target is not None:
        battery.target_words = target.words
        battery.mark_had = not marks.is_mark(target.id)
    elif battery.mark_had:
        _mark_lost(world, battery, tick)
    firer = _firer(world, ship)
    # the mark's relative bearing, kept for the runner's robbing of the guns (the crews
    # from the end that bears least; `Runner._rob_the_guns`)
    battery.target_relative_rad = (
        units.wrap_pi(target.bearing_rad - firer.heading_rad) if target is not None else None
    )
    rng = _LazyStream(world)  # the gunnery's stream opened at the first shot, not before
    if _CHANGED_HANDS in (getattr(ship, "extra", None) or {}):
        _watch_changed_hands(world, battery)
    fired_before = battery.rounds_fired
    opened_before = dict(battery.opened_fire_at)
    battery.tick(1.0, quarters, firer, target, rng, tick, HITS.resolve_shot)
    if target is not None and battery.rounds_fired > fired_before:
        if marks.is_mark(target.id):
            # practice and resupply (the owner's, folded in by package 86): a mark is no
            # sail, and nobody's people see the flash; its live rounds are counted against
            # the month's allowance instead (`marks.count_live`)
            marks.count_live(world, battery.rounds_fired - fired_before)
        else:
            _fired_on(world, battery, target, tick, opened_before)
    # package 73 (spec M7 §11, §11a): the marines' and the small arms' fire within musket
    # shot of a near deck, and the fight on deck while grappled
    from freesail.combat import boarding, small_arms

    small_arms.tick(world, ship, target, firer, tick, rng)
    boarding.tick(world)
    if minute:
        line = battery.minute_line(tick, seen=target is None or _has(world, target.id))
        if line is not None:
            text, data = line
            # the flow of the game through the log (the model officer's fourth point: a
            # stand-by on 'a notable event' woken by every discharge at 1x): the minute's
            # fire is notable when a shot struck her, or when it opened the fire on her;
            # a minute of shot that fell short, over or wide is the routine of an action
            opened = bool(target is not None and target.id not in opened_before)
            notable = bool(data.get("struck")) or opened or bool(data.get("sea"))
            world.record(
                Severity.NOTABLE if notable else Severity.ROUTINE, "action.fired", text, data=data
            )
        _damage_minute(world, ship, tick)
        _judge_morale(world, ship, battery, tick)
        _watch_struck(world, battery, tick)
        # practice and resupply (the owner's, folded in by package 86): the dumb show's
        # minute line (`Battery.exercise_line`), and the gunner's filling of cartridges at
        # quarters (`filling.fill_tick`, which returns at once while the magazine is full)
        drill = battery.exercise_line(tick)
        if drill is not None:
            world.record(Severity.ROUTINE, "practice.exercise", drill[0], data=drill[1])
        filling.fill_tick(world, battery, quarters)
    # the marks' minute after the battery's and its line (practice and resupply): the cask
    # struck said, set by the stream, lost or lost to sight; nothing with no practice
    marks.tick(world, battery, tick, minute)


# -- the mark ---------------------------------------------------------------------------


def _mark_lost(world: Any, battery: Battery, tick: int) -> None:
    """The guns' mark goes out of sight: said once, and only of guns that were firing at her of
    themselves (carried fault 686). While her topsails show over the land to the masthead alone she
    is not out of sight, and nothing is said yet."""
    v = R.ship_of(world, battery.target) if battery.target else None
    look = getattr(world, "lookout", None)
    if v is not None and look is not None and look.has_of(world, v) not in UNSEEN:
        return
    battery.mark_had = False
    began, last = battery.opened_fire_at.get(battery.target or ""), battery.last_fired_tick
    firing = battery.mode in (FireMode.AS_THEY_BEAR, FireMode.BY_DIVISIONS)
    if v is None or not firing or began is None or last is None:
        return
    if last >= began and tick - last <= UNDER_FIRE_S:
        world.record(
            Severity.NOTABLE,
            "action.mark_lost",
            "The guns hold their fire: the mark is out of sight.",
            data={"target": str(v.id), "unseen": True},
        )


def aim_at(world: Any, vessel: Any) -> Any:
    """The place the guns and the small arms are laid on for a ship: where she is, while the
    lookout has her by the one rule of sight, by night her light with the rest (the owner, 2
    January 2027; carried fault 686), and no land stands before her deck (package 154). None
    where nobody aboard sees her: no round is fired at her till she shows again. The one place the
    aim is taken from: a mark made on where she was last seen would be given here. A deck with no
    lookout lays them on where she is."""
    look, here = getattr(world, "lookout", None), getattr(world, "position", None)
    if vessel.position is None or here is None:
        return None
    eye_m = float(getattr(look, "height_of_eye_m", 0.0) or 0.0)
    if not eye_m:
        return vessel.position
    sea = world.vessels  # a hull's is her view of the one sea, which answers
    if getattr(sea, "sea", sea).land_between(world, here, eye_m, vessel):
        return None
    if look.has_of(world, vessel) in UNSEEN:
        return None
    if not look.sees_her(world, vessel) and _no_mark_now(world, vessel):
        return None  # by her light alone nobody can see it, and she is not fired into for that
    return vessel.position


def _no_mark_now(world: Any, vessel: Any) -> bool:
    """Whether the guns' mark has struck, or has changed hands and is a mark no longer, by the
    truth: nothing is told of it till she is seen (`_watch_struck`, `_watch_changed_hands`)."""
    if getattr(vessel, "struck", False):
        return True
    told = (getattr(world.ship, "extra", None) or {}).get(_CHANGED_HANDS) or ()
    judge = getattr(world, "captain", None)
    return vessel.id in told and not R.still(
        world, _own_id(world), str(vessel.id), R.MARK, judge=judge
    )


def target_of(world: Any, target_id: str) -> Target | None:
    """The mark's body and truth for this World's battery: a far vessel (her crewed World's
    ship when crewed), or the player's ship for a crewed World; a mark for practice
    (practice and resupply, between packages 72 and 73: the cask or the notional mark,
    `marks.target_of_mark`), which needs no position of the ship's for the notional."""
    if marks.is_mark(target_id):
        return marks.target_of_mark(world, target_id)
    here = getattr(world, "position", None)
    if here is None:
        return None
    parent = getattr(world, "parent", None)
    # the mark a vessel of the sea, the player's ship among them (package 84, step 7): her
    # body her hull's ship when the hull is awake, her far body else
    sea = parent.vessels if parent is not None else world.vessels
    vessel = sea.get(target_id)
    if vessel is None or getattr(vessel, "done", False):
        return None
    crew = getattr(vessel, "crew", None)
    if crew is not None and getattr(crew, "shape", "full") == "full":
        body, tw = crew.ship, crew
        heel = math.degrees(float(getattr(body.dyn, "heel", 0.0)))
    else:
        body, tw = vessel, None
        heel = 0.0
    pos = aim_at(world, vessel)
    heading = math.radians(float(vessel.heading_deg))
    words = _words_for(world, target_id, _unnamed(world, vessel.name, target_id))
    nation = _nation_made_out(world, target_id)
    if pos is None:
        return None
    bearing, distance = bearing_and_distance(here, pos)
    length = float(getattr(getattr(body, "hull", None), "length", 0.0) or 0.0)
    if length <= 0.0:
        from freesail.world.ships import rig_height_m

        length = max(10.0, rig_height_m(getattr(body, "ship_file", "")) * 1.2)
    return Target(
        id=target_id,
        words=words,
        bearing_rad=math.radians(bearing),
        range_m=float(distance),
        heading_rad=heading,
        length_m=length,
        heel_deg=heel,
        nation=nation,
        body=body,
        world=tw,
    )


def _has(world: Any, target_id: str) -> bool:
    """Whether this deck has the ship herself in sight, and not her light alone; true of a mark for
    practice, and for a deck with no lookout."""
    look, v = getattr(world, "lookout", None), R.ship_of(world, target_id)
    return look is None or v is None or look.sees_her(world, v)


def _unnamed(world: Any, name: str, target_id: str = "") -> str:
    """What a ship is called that the lookout has no words for: the guns' mark as she was when they
    were laid on her, any other a sail; her own name, which nobody here has heard, only for a deck
    with no lookout."""
    if getattr(world, "lookout", None) is None:
        return name
    battery = battery_of(world.ship)
    mark = battery is not None and target_id and battery.target == target_id
    return (battery.target_words if mark else "") or "the sail"


def _words_for(world: Any, target_id: str, fallback: str) -> str:
    lookout = getattr(world, "lookout", None)
    if lookout is not None:
        try:
            return lookout.sail_name(f"sail:{target_id}", "").removeprefix("the ") or fallback
        except Exception:  # noqa: BLE001 - the lookout's names are words, never a failure
            return fallback
    return fallback


def _nation_made_out(world: Any, target_id: str) -> str | None:
    """Her nation as the firer's people have made it out (the lookout's strangers), None
    while she is a stranger."""
    lookout = getattr(world, "lookout", None)
    if lookout is None:
        return None
    try:
        items = lookout.strangers(world, float(world.ship.heading)).get("items") or []
    except Exception:  # noqa: BLE001
        return None
    for i in items:
        if i.get("id") == target_id:
            return i.get("nation")
    return None


def _firer(world: Any, ship: Any) -> Firer:
    motion = getattr(world, "motion", None)
    sea = getattr(world, "sea", None)
    runner = ship.extra.get("evolutions")
    return Firer(
        heel_deg=math.degrees(float(ship.dyn.heel)),
        roll_deg=float(getattr(motion, "roll_deg", 0.0) or 0.0) if motion is not None else 0.0,
        sea_height_m=float(sea.reading().height_m) if sea is not None else 0.0,
        weather_factor=float(getattr(runner, "_last_factor", 1.0) or 1.0),
        half_beam_m=float(ship.hull.spec.beam_m) / 2.0,
        heading_rad=float(ship.heading),
        position=world.position,
    )


# -- being fired on -------------------------------------------------------------------------


def _fired_on(world: Any, battery: Battery, target: Target, tick: int, opened_before) -> None:
    """A shot went at the mark: her people see the flash (the first time, a line of her
    own: 'she opens fire'), her captain knows his enemy, and the recognition's consequence
    is told the firer the first time he fires on a sail not made out as an enemy."""
    firer_id = _own_id(world)
    first = target.id not in opened_before
    # the last shot this tick a signal (across her bows, or a blank): no fire opened
    last = battery.volleys[-1] if battery.volleys else None
    signal = last is not None and last.outcome in ("across her bows", "blank")
    if target.world is not None:
        keeper = HITS.damage_of(target.world.ship)
        if keeper is not None:
            words = _words_in(
                target.world, firer_id, _unnamed(target.world, world.ship.name, firer_id)
            )
            where, told = where_she_fires(target.world, firer_id, world.position, target.range_m)
            if signal:
                if last.outcome == "across her bows" and firer_id not in keeper.warned_by:
                    keeper.warned_by.add(firer_id)
                    target.world.record(
                        Severity.URGENT,
                        "action.warning_shot",
                        f"{_cap(words)} fires a shot across our bows.",
                        data=told,
                    )
                return
            keeper.struck_by[firer_id] = tick  # under fire from her, from now
            if firer_id not in keeper.opened_by:
                keeper.opened_by.add(firer_id)
                target.world.record(
                    Severity.URGENT,
                    "action.fired_at",
                    f"{_cap(words)} opens fire on us{where}.",
                    data=told,
                )
        R.fired(world, firer_id, target.id)  # her captain's and her brain's one record
    else:
        if signal:
            return
        R.fired(world, firer_id, target.id)
    _colours_for_the_action(world)
    if first:
        _recognition(world, target)


def where_she_fires(
    here: Any, firer_id: str, there: Any, range_m: float
) -> tuple[str, dict[str, Any]]:
    """Where the one fired on has the ship that fires, and the line's data: the range, of a ship
    in sight; by ear the quarter alone."""
    if _has(here, firer_id):
        data = {"firer": firer_id, "range_m": round(range_m)}
        return f" at {range_words(range_m)}", data
    from freesail.world.lookout import relative_words

    bearing_deg, _ = bearing_and_distance(here.position, there)
    quarter = relative_words(math.radians(bearing_deg) - float(here.ship.heading))
    return f", {quarter}", {"firer": firer_id, "unseen": True}


def _colours_for_the_action(world: Any) -> None:
    """Her true colours hoisted as she opens fire by night where they are down by the hour
    alone, one line in the log (package 135, step 3; the lead's nudge 239), before the shot is
    judged: `_recognition`'s rule is unchanged, and colours struck or hauled down by order stay
    down (`signals.colours_for_the_action`)."""
    from freesail.world.signals import colours_for_the_action, player_locker

    words = colours_for_the_action(world)
    if words:
        colours = player_locker(world).colours
        world.record(
            Severity.NOTABLE,
            "colours.action",
            words,
            data={"state": colours.state, "nation": colours.nation},
        )


def _recognition(world: Any, target: Target) -> None:
    """Rule 3, completed (package 71): the first shot at a mark is judged twice. Under
    her own false or no colours the firer's shot is a pirate's act by the law of nations,
    told once, the ports' stance turned (`ship.extra["outlaw"]`) and every captain whose
    people had her in sight holding her a pirate from then on (`pirates`). Then the mark:
    an enemy by the colours she shows and the wars, by the private signal answered wrong
    or not at all, by the hail, or by her own shot (`captain.recognised`, `fired_on`) is
    fired on with nothing said; a sail made out by none of these is 70's
    `action.unrecognised`, now the exception, said with its consequence and not refused."""
    from freesail.world.signals import player_locker

    nations = getattr(world, "nations", None)
    ports = getattr(world, "dealings", None)
    own = getattr(ports, "ship_nation", None) if ports is not None else None
    tick = int(world.clock.tick)
    colours = player_locker(world).colours
    if colours.state in ("false", "none") and colours.fired_under_false is None:
        colours.fired_under_false = tick
        under = (
            f"false colours ({colours.words(nations)})"
            if colours.state == "false"
            else "no colours"
        )
        world.ship.extra["outlaw"] = f"fired into {target.words} under {under}"
        world.record(
            Severity.URGENT,
            "action.false_colours",
            f"Fired into {target.words} under {under}: a pirate's act by the law of nations; "
            "every ship that saw it and every port that hears of it will hold us so.",
            data={"target": target.id, "colours": colours.state, "nation": colours.nation},
        )
        _witnessed(world, tick)
    captain = getattr(world, "captain", None)
    known = None
    if captain is not None and hasattr(captain, "_known_enemy"):
        known = captain._known_enemy({"id": target.id})
    if known:
        return
    enemy = bool(
        target.nation and own and nations is not None and nations.at_war(str(target.nation), own)
    )
    if enemy or known is not None:
        return
    if target.nation is None:
        why = "her colours not made out, no private signal made to her and no hail"
    else:
        whose = nations.get(target.nation).adjective if nations else target.nation
        why = f"a {whose} vessel by her colours, no enemy of ours"
    world.ship.extra["outlaw"] = f"fired into {target.words}, {why}"
    world.record(
        Severity.URGENT,
        "action.unrecognised",
        f"Fired into {target.words}, {why}: every port and ship that hears of it will "
        "hold us pirates (the stance of the ports is turned).",
        data={"target": target.id, "nation": target.nation},
    )


def _witnessed(world: Any, tick: int) -> None:
    """Every captain whose people had the firer in sight at her shot under false or no
    colours holds her a pirate from then on (the witnesses; the word reaches the ports
    with the complaint and nobody else)."""
    from freesail.world.hulls import world_of

    root = world_of(world)
    firer = _own_id(world)
    here = world.position
    if here is None:
        return
    body = root.vessels.get(firer)

    def saw(v: Any) -> bool:
        """Whether a ship's people had her in sight, by the one rule (`sight.sees`), and near
        enough to tell what she showed."""
        if body is None or bearing_and_distance(here, v.position)[1] > WITNESS_M:
            return False
        return root.vessels.look_for(root, v.position, v.eye_m, body, v) not in UNSEEN

    for v in list(getattr(root.vessels, "vessels", []) or []):
        if v.id == firer or getattr(v, "done", False):
            continue
        if not saw(v):
            continue
        brain = getattr(v, "brain", None)
        if brain is not None:
            brain.pirates.add(firer)
        crew = getattr(v, "crew", None)
        cap = getattr(crew, "captain", None) if crew is not None else None
        if cap is not None and hasattr(cap, "pirates"):
            cap.pirates.add(firer)
    # the player's ship a witness of another's fire: hers by `players_id` (package 60: after
    # he takes command of another, the root's own reading is his new ship, and the firer's
    # id was hers, so he marked his own ship a pirate)
    from freesail.world.hulls import players_id

    players = getattr(root, "players", None) or root
    hers = root.vessels.get(players_id(root))
    if firer != players_id(root) and hers is not None:
        if saw(hers):
            cap = getattr(players, "captain", None)
            if cap is not None and hasattr(cap, "pirates"):
                cap.pirates.add(firer)


def _damage_minute(world: Any, ship: Any, tick: int) -> None:
    """The mark's own line for the minute's hits, by what her people can see."""
    keeper = HITS.damage_of(ship)
    if keeper is None or not keeper.minute and not keeper.minute_men:
        return
    parts = _counted([words for _kind, words in keeper.minute])
    men = keeper.minute_men
    killed = sum(1 for s in men if s.hurt == "killed")
    wounded = len(men) - killed
    if men:
        said = []
        if killed:
            said.append(f"{number_words(killed)} killed")
        if wounded:
            said.append(f"{number_words(wounded)} wounded")
        named = [s.name for s in men if _is_named(world, s)]
        parts.append(" and ".join(said) + (f" ({', '.join(named)} among them)" if named else ""))
    firers = [fid for fid, t in keeper.struck_by.items() if tick - t <= 120]
    who = _words_in(world, firers[0], "the enemy") if firers else "the enemy"
    text = f"Shot from {who}: {'; '.join(parts)}."
    grave = killed or any(k in ("spar", "helm") for k, _ in keeper.minute)
    severity = Severity.URGENT if grave else Severity.NOTABLE
    world.record(
        severity,
        "action.hit",
        text,
        data={
            "hits": len(keeper.minute),
            "killed": killed,
            "wounded": wounded,
            "kinds": [k for k, _ in keeper.minute],
            "from": firers,
        },
    )
    for s in men:
        if _is_named(world, s):
            world.record(
                Severity.URGENT,
                "person.hurt",
                f"{s.name} is {s.hurt}.",
                data={"sailor": s.id, "hurt": s.hurt},
            )
    keeper.minute = []
    keeper.minute_men = []


def _is_named(world: Any, sailor: Any) -> bool:
    people = getattr(world, "people", None)
    if people is None or not getattr(people, "_built", False):
        return False
    return any(p.sailor_id == sailor.id for p in people.all)


# -- the strike ---------------------------------------------------------------------------


def _judge_morale(world: Any, ship: Any, battery: Battery, tick: int) -> None:
    keeper = HITS.damage_of(ship)
    if keeper is None or ship.extra.get("struck"):
        return
    recent = [t for t in keeper.struck_by.values() if tick - t <= UNDER_FIRE_S]
    engaged = battery.last_fired_tick is not None and tick - battery.last_fired_tick <= UNDER_FIRE_S
    if not recent and not engaged and not keeper.hits:
        return
    captain = getattr(world, "captain", None)
    doctrine = getattr(captain, "doctrine", None) if captain is not None else None
    m = morale_of(ship, doctrine)
    enemy_lb = _enemy_weight(world, keeper, tick)
    complement = int(getattr(getattr(ship.spec, "crew", None), "complement", 0) or 0)
    m.judge(ship, complement, enemy_lb, under_fire=bool(recent))
    # the colours come down under fire that has told: a company does not haul down to shot
    # that missed, whatever the odds (judgement; the merchant brig's truth, 7-137)
    if recent and keeper.hits > 0 and m.value < m.strike_below:
        strike(world, by_rule=True)


def _enemy_weight(world: Any, keeper: Any, tick: int) -> float:
    """The weight of broadside of the ship whose shot struck last, in pounds."""
    recent = sorted(keeper.struck_by.items(), key=lambda kv: -kv[1])
    for fid, _t in recent:
        body = _body_of(world, fid)
        guns = list(getattr(body, "guns", {}).values()) if body is not None else []
        if guns:
            return sum(g.pounder for g in guns if g.side == "starboard" or g.place != "broadside")
        if body is not None and getattr(body, "ship_file", None):
            return _far_weight(body)
    return 0.0


def _far_weight(vessel: Any) -> float:
    from freesail.ship.loader import load_spec

    try:
        spec = load_spec(vessel.ship_file)
    except Exception:  # noqa: BLE001
        return 0.0
    if spec.armament is None:
        return 0.0
    fit = spec.armament.fit(getattr(vessel, "fit", "") or None)
    if fit is None:
        return 0.0  # her fit "unarmed" (package 75): no guns, as a file with no armament
    return sum(g.pounder for g in fit.guns if g.side == "starboard" or g.place != "broadside")


def _body_of(world: Any, ship_id: str) -> Any:
    parent = getattr(world, "parent", None)
    sea = parent.vessels if parent is not None else world.vessels
    v = sea.get(ship_id)
    if v is None:
        return None
    crew = getattr(v, "crew", None)
    return crew.ship if crew is not None and crew.shape == "full" else v


def strike(world: Any, by_rule: bool, words: str = "") -> str:
    """The colours struck: the battery holds, the state written for the captain's machine
    and the lookout, the log saying why. Returns the line."""
    ship = world.ship
    tick = world.clock.tick
    ship.extra["struck"] = tick
    from freesail.world.signals import locker_of, set_colours

    set_colours(locker_of(ship).colours, getattr(world, "nations", None), "struck", "", tick)
    battery = battery_of(ship)
    if battery is not None:
        battery.mode = FireMode.HOLD
        battery.word = None
        battery.single = []
        if battery.exercise:
            battery.end_exercise()  # practice and resupply: the dumb show ends with the colours
    arms = _hold_small_arms(ship)  # package 136 (the owner's note 14): the muskets too
    vessel = getattr(world, "vessel", None)
    if vessel is not None:
        vessel.struck = True
        from freesail.world.prize_court import note_in_sight

        note_in_sight(world, vessel)  # the sharers of the prize money (package 74, §5.3)
    m = ship.extra.get("morale")
    if by_rule:
        why = m.reasons if m is not None else "the hands will not stand to the guns"
        text = (
            f"The colours are struck: {why}; the hands will not stand to the guns. The guns "
            + ("and the small arms " if arms else "")
            + "fall silent and she lies to for her captor."
        )
    else:
        text = (
            "The colours are struck"
            + (f" ({words})" if words else "")
            + (": the guns and the small arms fall silent" if arms else ": the guns fall silent")
            + " and she lies to for her captor."
        )
    world.record(
        Severity.URGENT,
        "action.struck",
        text,
        data={
            "by_rule": by_rule,
            "morale": round(m.value, 2) if m is not None else None,
            "strike_below": m.strike_below if m is not None else None,
            "reasons": m.reasons if m is not None else "",
        },
    )
    captain = getattr(world, "captain", None)
    if captain is not None and hasattr(captain, "strike_state"):
        captain.strike_state()
    return text


def _watch_struck(world: Any, battery: Battery, tick: int) -> None:
    """A mark whose colours have come down, seen from this ship: said once, and the
    battery's book ceases on her (`cease firing` is the captain's book's by `at the enemy
    strikes`; here the mark is dropped as a target so nothing fires at a struck ship)."""
    seen = world.ship.extra.setdefault("struck_seen", set())
    parent = getattr(world, "parent", None)
    sea = parent.vessels if parent is not None else getattr(world, "vessels", None)
    if sea is None:
        return
    candidates = list(getattr(sea, "vessels", []) or [])  # the player's ship among them (step 7)
    here = world.position
    own = _own_id(world)
    look = getattr(world, "lookout", None)
    for v in candidates:
        if v.id in seen and not getattr(v, "struck", False) and v.id != own:
            if look is None or look.sees_her(world, v):
                seen.discard(v.id)  # her colours seen flying again
        if not getattr(v, "struck", False) or v.id in seen or v.id == own:
            continue  # her own body in the parent's list is not a sail she watches
        if here is None or bearing_and_distance(here, v.position)[1] > 4.0 * units.NAUTICAL_MILE:
            continue
        if look is not None and not look.sees_her(world, v):
            continue  # behind the land, in the fog or the night, or a light: seen as she shows
        seen.add(v.id)
        words = _words_in(world, v.id, _unnamed(world, v.name, v.id))
        world.record(
            Severity.URGENT,
            "action.enemy_struck",
            f"{_cap(words)} has struck her colours!",
            data={"id": v.id},
        )
        if battery.target == v.id:
            battery.mode = FireMode.HOLD
            battery.word = None
            _hold_small_arms(world.ship)  # package 136: the marines and the small arms too


def _hold_small_arms(ship: Any) -> bool:
    """The marines and the small-arms men told to hold their fire (package 136, the owner's
    note 14: after the colours came down the musketry went on); True when they were firing or
    ready to, as `_watch_changed_hands` holds them for a mark that has changed hands."""
    from freesail.combat.small_arms import Musketry

    m = (getattr(ship, "extra", None) or {}).get("musketry")
    if not isinstance(m, Musketry):
        return False
    firing = m.mode != "hold" or (m.served and m.small_arms_mode != "hold")
    m.mode = "hold"
    m.small_arms_mode = "hold"
    return bool(firing)


def hold_the_fire(ship: Any, battery: Battery) -> tuple[bool, bool]:
    """The guns hold their fire, and the marines and the small arms with them; (whether the guns
    were firing, or had a word waiting; whether the others were). The mark is kept."""
    guns = not (battery.mode is FireMode.HOLD and battery.word is None)
    if guns:
        battery.mode = FireMode.HOLD
        battery.word = None
    return guns, _hold_small_arms(ship)


def give_up_the_mark(ship: Any, battery: Battery) -> tuple[bool, bool]:
    """Nobody is the guns' mark any more, and the fire laid on her is held (`hold_the_fire`, whose
    answer this is). For a mark that has changed hands, and by the order `disengage`."""
    battery.target = None
    battery.target_words = ""
    battery.target_relative_rad = None
    return hold_the_fire(ship, battery)


def _watch_changed_hands(world: Any, battery: Battery) -> None:
    """The battery's mark has changed hands since she was laid on (the module's head;
    `relations.changed_hands` tells her World): asked of her as she now is by the one answer
    (`relations.MARK`, her captain's judgement). Where she is no mark, the battery loses her as its
    mark whether or not it was firing (the lead's last list, item 5, as sent back: a mark left
    standing in a held battery was fired into by a later "fire as they bear", or by a book's
    standing "open fire" reading her range), the fire laid on her is held (the guns, and the marines
    and the small arms, who fire at the battery's mark), and the deck is told once; still a mark to
    her by the one answer, she stays the mark and the fire goes on."""
    from freesail.world import prizes as P

    extra = world.ship.extra
    target = str(battery.target or "")
    v, look = R.ship_of(world, target) if target else None, getattr(world, "lookout", None)
    if v is not None and look is not None and not look.sees_her(world, v):
        return  # nobody here has seen it: when she shows again
    told = extra.pop(_CHANGED_HANDS, None) or ()
    if not target or target not in told:
        return
    judge = getattr(world, "captain", None)
    if R.still(world, _own_id(world), target, R.MARK, judge=judge):
        return
    called = _words_in(world, target, battery.target_words or "the mark")
    # she is no mark: given up as the battery's mark, firing or not, so that nothing reads her
    guns, arms = give_up_the_mark(world.ship, battery)
    v = R.ship_of(world, target)
    rec = P.record_of(v) if v is not None else None
    back = (rec or {}).get("retaken") or (rec or {}).get("restored")
    how = f"is {back[0]}" if isinstance(back, (tuple, list)) and back else "has changed hands"
    words = called
    if guns or arms:
        held = " and ".join(x for x, on in (("the guns", guns), ("the small arms", arms)) if on)
        said = f"{_cap(words)} {how}: {held} hold their fire."
    else:
        said = f"{_cap(words)} {how}: she is the guns' mark no longer."
    world.record(
        Severity.URGENT,
        "action.mark_changed_hands",
        said,
        data={"id": target, "guns": guns, "small_arms": arms, "mark_given_up": True},
    )


# -- names ---------------------------------------------------------------------------------


def _own_id(world: Any) -> str:
    vessel = getattr(world, "vessel", None)
    return str(vessel.id) if vessel is not None else PLAYER_ID


def _counted(words: list[str]) -> list[str]:
    """The same words said once with their number: 'a shot through the side to starboard'
    twice is 'two shot through the side to starboard'."""
    out: list[str] = []
    counts: dict[str, int] = {}
    for w in words:
        if w not in counts:
            out.append(w)
        counts[w] = counts.get(w, 0) + 1
    said = []
    for w in out:
        n = counts[w]
        if n > 1 and w.startswith("a shot "):
            said.append(f"{number_words(n)} shot {w[len('a shot ') :]}")
        elif n > 1:
            said.append(f"{w} ({number_words(n)} times)")
        else:
            said.append(w)
    return said


def _words_in(world: Any, ship_id: str, fallback: str) -> str:
    """A ship's words in this World's log: the lookout's name for her where he has one."""
    lookout = getattr(world, "lookout", None)
    if lookout is not None:
        try:
            name = lookout.sail_name(f"sail:{ship_id}", "")
            if name:
                return name
        except Exception:  # noqa: BLE001
            pass
    return fallback


def _cap(words: str) -> str:
    return words[:1].upper() + words[1:]
