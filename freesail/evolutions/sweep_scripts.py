"""A ship's own sweeps got out, laid in and kept manned (package 90, step A7;
docs/design/Design-Ship-Xebec.md §6).

What a sweep does is the boats' law of oars (`physics/oars.py`): an `Oars` in
`ship.extra["sweeps"]`, whose `manned` is the sweeps pulled now. Here are the men. The hands at the
sweeps carry `SWEEPS_ID` in `Sailor.at`, as the hands at the pumps carry theirs, so that no other
work takes them and work given meanwhile goes short of them, and says so. They stay at the sweeps,
out and lying on them, till the sweeps are laid in.

`keep_at_the_sweeps` is called once a tick by the runner while the sweeps are out: a man hurt is
lost to them; at eight bells the watch coming on deck takes the place of the men going below, and
the men at them are so much the fresher; at quarters the men whose place is at a gun go to it, and
the sweeps keep the hands the guns leave, the soldiers first (the design's rule); and a ship that
outruns her sweeps has her men lie on them.
"""

from __future__ import annotations

from typing import Any

from freesail import units
from freesail.combat.guns import count_words
from freesail.crew import bill, hands
from freesail.crew.model import Crew, Sailor, Station
from freesail.evolutions.scripts import PhasedScript
from freesail.physics.oars import LYING_ON, Oars, stroke_words, sweeps_carried, sweeps_of
from freesail.ship.graph import Ship
from freesail.ship.parts import HelmMode

__all__ = [
    "SWEEPS_ID",
    "SWEEP_SCRIPTS",
    "InSweepsScript",
    "OutSweepsScript",
    "about_to_pull",
    "keep_at_the_sweeps",
    "man_them",
    "men_at",
    "not_now",
    "pulled_in_a_calm",
    "state_words",
]

SWEEPS_ID = "sweeps"  # what the hands at the sweeps carry in `Sailor.at`
# No ship is pulled faster than the best-manned galley, a league and a half in the first hour
# (Forfait 1788 p. 126): with more way than that on her the sweeps are no help.
OUTRUN_KN = 4.5
# In a fresh breeze and over, the sea is too broken to keep them in the water (JUDGEMENT; the
# period's accounts have them in calms and light airs).
TOO_MUCH_WIND_KN = 17.0
LIGHT_AIR_KN = 3.0  # Beaufort's light air, at the most
CALM_KN = 1.0  # and his calm, under it
# The works that weigh her anchor, or shorten her cable to
WEIGHING = ("get_under_way", "weigh_anchor", "heave_short", "heave_in")
FOR_A_WORK = "for a work"  # `Oars.told`, while the men lie on them for a work that stops her
# The stations the sweeps are manned from, the soldiers first (JUDGEMENT on Monleón's xebec, her
# oarsmen between the guns; the design's §6), the men who know the ropes last.
STATIONS = ("marines", "waisters", "afterguard", "forecastle")


def _crew(ship: Ship) -> Crew | None:
    crew = ship.extra.get("crew")
    return crew if isinstance(crew, Crew) else None


def _when(ship: Ship) -> Any:
    from freesail.evolutions.runner import DEFAULT_WATCH_TIME

    clock = getattr(ship.extra.get("evolutions"), "clock", None)
    return clock if clock is not None else DEFAULT_WATCH_TIME


def men_each(ship: Ship) -> int:
    return int(ship.spec.sweeps.men_each)


def wanted(ship: Ship) -> int:
    """The hands all her sweeps want; none where she carries none."""
    carried = sweeps_carried(ship)
    return carried * men_each(ship) if carried else 0


def men_at(ship: Ship) -> list[Sailor]:
    """The hands at her sweeps now."""
    crew = _crew(ship)
    return [s for s in crew.sailors if s.at == SWEEPS_ID and s.fit] if crew is not None else []


def _manned_by(ship: Ship, men: int) -> int:
    """The sweeps so many men pull, as many of a side as of the other."""
    return min(2 * (men // (2 * men_each(ship))), sweeps_carried(ship))


def _count(ship: Ship, sweeps: Oars) -> None:
    """The sweeps pulled by the men at them; those over, too few for another pair, let go."""
    if _crew(ship) is None:
        return
    men = men_at(ship)
    sweeps.manned = _manned_by(ship, len(men))
    for s in men[sweeps.manned * men_each(ship) :]:
        s.at = None


def state_words(ship: Ship) -> str:
    """ "Her sixteen sweeps out, three men to each, giving way together"; "twelve of her sixteen
    sweeps manned" where the hands are short."""
    sweeps = ship.extra.get("sweeps")
    carried = count_words(sweeps_carried(ship))
    if sweeps is None or not sweeps.out:
        return f"her {carried} sweeps laid in"
    if sweeps.manned <= 0:
        return f"her {carried} sweeps out and nobody at them"
    men = "one man" if men_each(ship) == 1 else f"{count_words(men_each(ship))} men"
    if sweeps.manned < sweeps.number:
        said = f"{count_words(sweeps.manned)} of her {carried} sweeps manned, {men} to each"
    else:
        said = f"her {carried} sweeps out, {men} to each"
    how = stroke_words(sweeps.stroke).replace("oars", "sweeps")
    tired = f", the men {sweeps.hours:.1f} hours at them" if sweeps.hours >= 0.5 else ""
    return f"{said}, {how}{tired}"


def _cap(words: str) -> str:
    return f"{words[:1].upper()}{words[1:]}"


def not_now(ship: Ship, to_pull: bool = True) -> str:
    """Why her sweeps would be no help to her now, in words; "" where they would. At her anchor they
    may be got out to lie ready, and are not pulled till it is being weighed, whoever has her."""
    from freesail.orders.storm import true_wind_kn

    if (work := _wants_her_stopped(ship)) is not None:
        return work.wants_her_stopped()
    if to_pull and _lies_at_anchor(ship):
        return "she lies at her anchor ('get under way' weighs it)"
    if units.ms_to_knots(ship.dyn.u) >= OUTRUN_KN:
        return "she has more way on her than sweeps can give her"
    if (true_wind_kn(ship) or 0.0) >= TOO_MUCH_WIND_KN:
        return "it blows too fresh, and the sea would not let them be worked"
    return ""


def _wants_her_stopped(ship: Ship) -> Any:
    """The work begun that wants her way off her (`Script.wants_her_stopped`), or None."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return next(
        (
            i.script
            for i in getattr(runner, "instances", None) or ()
            if not i.waiting and i.script is not None and i.script.wants_her_stopped()
        ),
        None,
    )


def _lies_at_anchor(ship: Ship) -> bool:
    """At her anchor and no hand weighing it; not aground with a kedge laid out to haul off by."""
    tackle = ship.extra.get("ground_tackle")
    if tackle is None or ship.extra.get("aground") or not tackle.at_anchor():
        return False
    runner = ship.extra.get("evolutions")
    return not any(
        i.evo.id in WEIGHING and not i.waiting for i in getattr(runner, "instances", None) or ()
    )


def give_way_again(ship: Ship, stroke: float) -> None:
    """The stroke the men lay on for a work that wants her to have way again (she stands back for
    good water to anchor in); nothing where they pulled none."""
    sweeps = ship.extra.get("sweeps")
    if stroke > LYING_ON and sweeps is not None and sweeps.out and sweeps.stroke <= LYING_ON:
        sweeps.stroke = stroke
        _say(ship, f"Give way again at the sweeps: {state_words(ship)}.")


def pulled_in_a_calm(ship: Ship) -> bool:
    """Whether she goes where she is steered whatever the wind: her sweeps pulled, and either no
    sail set or no more than a light air (three knots) to lay one aback."""
    sweeps = (getattr(ship, "extra", None) or {}).get("sweeps")
    return sweeps is not None and sweeps.pulling and no_wind_to_mind(ship)


def no_wind_to_mind(ship: Ship) -> bool:
    from freesail.orders.storm import true_wind_kn

    return (true_wind_kn(ship) or 0.0) <= LIGHT_AIR_KN or not any(
        sl.is_set for sl in ship.sails.values()
    )


def about_to_pull(ship: Ship) -> bool:
    """Whether her sweeps are being got out to pull her at once (`sweep her`, `give way`), where she
    will go as she is steered when they do (`pulled_in_a_calm`)."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return any(
        i.evo.id == "out_sweeps" and float(i.script.params.get("stroke", LYING_ON)) > LYING_ON
        for i in getattr(runner, "instances", None) or ()
    ) and no_wind_to_mind(ship)


def man_them(ship: Ship) -> int:
    """More hands to sweeps that are out and short of them, from those idle on deck; at quarters
    from the hands the guns leave. Returns how many came."""
    crew, sweeps = _crew(ship), ship.extra.get("sweeps")
    if crew is None or sweeps is None:
        return 0
    short = wanted(ship) - len(men_at(ship))
    came = _idle(ship, crew)[: max(0, short)]
    for s in came:
        s.at = SWEEPS_ID
    _count(ship, sweeps)
    return sum(1 for s in came if s.at == SWEEPS_ID)


def _idle(ship: Ship, crew: Crew) -> list[Sailor]:
    """The hands on deck with nothing in hand who may be told off to the sweeps, in the order they
    are taken; at quarters not those the bill keeps to the helm, the powder and below."""
    from freesail.evolutions.runner import KEEP_THEIR_STATIONS

    idle = [
        s
        for s in bill.on_deck(crew, _when(ship))
        if s.at is None
        and hands.can_work(s, aloft=False)
        and not (s.quarters and s.quarters in KEEP_THEIR_STATIONS)
    ]
    order = {st: n for n, st in enumerate(STATIONS)}
    return sorted(idle, key=lambda s: (order.get(s.station.value, len(order)), s.id))


class OutSweepsScript(PhasedScript):
    """`out sweeps` (data/evolutions/out_sweeps.yaml): her sweeps cast loose, run out through their
    ports and manned. Holds the sweeps and not the ship, so that the helm and the sails are worked
    meanwhile. Its hands stay at the sweeps when it ends."""

    holds_subject = False
    DEFAULTS = {"run_out": 180.0}

    def holds(self) -> set[str]:
        return {"her sweeps"}

    def hands_wanted(self) -> int | None:
        return wanted(self.ship) or None

    def check(self, words: dict[str, Any]) -> str | None:
        if sweeps_carried(self.ship) <= 0:
            return "she carries no sweeps"
        sweeps = sweeps_of(self.ship)
        if sweeps is not None and sweeps.out:
            return "they are out already"
        return self.standing(words)

    def standing(self, words: dict[str, Any]) -> str | None:
        """Held, she may gather more way or wind than they can be worked in."""
        to_pull = float(self.params.get("stroke", LYING_ON)) > LYING_ON
        return not_now(self.ship, to_pull) or None

    def begin(self, words: dict[str, Any]) -> None:
        self.start_phases(["run_out"])

    def end_phase(self, name: str) -> None:
        sweeps = sweeps_of(self.ship)
        if sweeps is None:
            return
        sweeps.out = True
        sweeps.stroke = float(self.params.get("stroke", LYING_ON))
        crew = _crew(self.ship)
        if crew is None:
            sweeps.manned = sweeps.number  # a ship alone, with no company mustered
            return
        runner = self.ship.extra.get("evolutions")
        mine = next((i for i in getattr(runner, "instances", ()) if i.script is self), None)
        for s in crew.sailors:
            if mine is not None and s.at == mine.inst_id:
                s.at = SWEEPS_ID
        _count(self.ship, sweeps)

    def left_words(self) -> str | None:
        return "the sweeps laid in again"

    def words(self) -> dict[str, Any]:
        carried = count_words(sweeps_carried(self.ship))
        done = _cap(state_words(self.ship))
        sweeps = self.ship.extra.get("sweeps")
        if sweeps is not None and sweeps.out and sweeps.stroke <= LYING_ON:
            done += ": 'give way' pulls her"
        return {"carried": carried, "done": done}


class InSweepsScript(PhasedScript):
    """`in sweeps` (data/evolutions/in_sweeps.yaml): the stroke stopped at once, and the sweeps laid
    in and lashed by the men at them, who go back to the deck when it is done."""

    holds_subject = False
    DEFAULTS = {"lay_in": 90.0}

    def holds(self) -> set[str]:
        return {"her sweeps"}

    def check(self, words: dict[str, Any]) -> str | None:
        sweeps = self.ship.extra.get("sweeps")
        return None if sweeps is not None and sweeps.out else "they are in already"

    def begin(self, words: dict[str, Any]) -> None:
        self.ship.extra["sweeps"].stroke = LYING_ON
        self.start_phases(["lay_in"])

    def end_phase(self, name: str) -> None:
        sweeps = self.ship.extra["sweeps"]
        sweeps.out, sweeps.manned, sweeps.stroke = False, 0, LYING_ON
        crew = _crew(self.ship)
        if crew is not None:
            hands.release(crew, SWEEPS_ID)

    def left_words(self) -> str | None:
        return "the sweeps out yet, the men lying on them"

    def words(self) -> dict[str, Any]:
        return {"carried": count_words(sweeps_carried(self.ship))}


def keep_at_the_sweeps(ship: Ship) -> None:
    """Her sweeps out, the men at them kept as the module says; once a tick."""
    sweeps, crew = ship.extra.get("sweeps"), _crew(ship)
    if sweeps is None or not sweeps.out:
        return
    if sweeps.stroke > LYING_ON and (why := not_now(ship)):
        work = _wants_her_stopped(ship)
        if hasattr(work, "swept"):
            work.swept = sweeps.stroke
        sweeps.stroke = LYING_ON
        said = "She outruns her sweeps, and the men lie on them."
        if work is not None:
            said = f"The men lie on the sweeps: {why}. 'In sweeps' frees their hands."
            sweeps.told = FOR_A_WORK
        elif units.ms_to_knots(ship.dyn.u) < OUTRUN_KN:
            said = f"The men lie on the sweeps: {why}. 'In sweeps' lays them in."
        _say(ship, said)
    _steady_her(ship, sweeps)
    _say_she_lies(ship, sweeps)
    if crew is None:
        return
    before = sweeps.manned
    quarters = ship.extra.get("quarters")
    if quarters is not None and getattr(quarters, "at_quarters", False):
        to_guns = [s for s in men_at(ship) if quarters.crews.get(s.quarters) is not None]
        if to_guns:
            for s in to_guns:
                s.at = None
            quarters.tick()  # to their guns, before others are told off in their place
            came = man_them(ship)
            n = f"{count_words(len(to_guns))} hands"
            fresh = f", and {count_words(came)} the guns can spare take their place" if came else ""
            _say(ship, f"{_cap(n)} go from the sweeps to their guns{fresh}: {state_words(ship)}.")
            return
    else:
        _relieve(ship, crew, sweeps)
    _count(ship, sweeps)
    if sweeps.manned < before:
        _say(ship, f"The sweeps are short of hands: {state_words(ship)}.")


def _steady_her(ship: Ship, sweeps: Oars) -> None:
    """Kept full and by, her sweeps pulling her in a calm and no course held for her: there is no
    wind to be full by but what her own way makes, and steered by that she goes round and round. The
    helmsman steadies her as her head lies."""
    from freesail.evolutions.scripts import helm_lost
    from freesail.orders.navigation import SWEEPS_COURSE, manoeuvre_in_hand
    from freesail.orders.storm import true_wind_kn

    dyn = ship.dyn
    if dyn.helm_mode is not HelmMode.FULL_AND_BY or not sweeps.pulling:
        return
    if (true_wind_kn(ship) or 0.0) >= CALM_KN or helm_lost(ship):
        return
    if not {"course_pending", SWEEPS_COURSE}.isdisjoint(ship.extra):
        return
    if manoeuvre_in_hand(ship) is not None:
        return
    dyn.helm_mode, dyn.target_heading, dyn.steady = HelmMode.HEADING, dyn.heading, False
    shown = units.format_heading(dyn.heading)
    _say(ship, f"No wind to keep her full by: under her sweeps she is steadied on {shown}.")


def _say_she_lies(ship: Ship, sweeps: Oars) -> None:
    """A word, once, where they pull a ship that lies hove to, off the wind she lies by: they are
    her captain's to lay in, for he may have his reason. And one where they lie on them for a work
    given up (`Script.wants_her_stopped`), and she is neither anchored nor hove to."""
    tackle = ship.extra.get("ground_tackle")
    anchored = tackle is not None and tackle.at_anchor()
    lies = "hove to" if "hove_to" in ship.extra and not anchored else ""
    if sweeps.told == FOR_A_WORK:
        if _wants_her_stopped(ship) is not None:
            return
        if not (anchored or lies or sweeps.pulling):
            _say(ship, "The men lie on the sweeps still: 'give way' pulls her on.")
    if not sweeps.pulling:
        lies = ""
    if lies and lies != sweeps.told:
        _say(ship, f"She lies {lies}, and her sweeps pull her still: 'in sweeps' lays them in.")
    sweeps.told = lies


def _relieve(ship: Ship, crew: Crew, sweeps: Oars) -> None:
    """Once a minute, the watch on deck takes the place of those at the sweeps whose watch below it
    is, as far as it has hands idle; the rest stay, as a hand at work does (spec M3 §4.1). The men
    at the sweeps have then, one with another, the hours of those who stayed."""
    when = bill.when_of(_when(ship))
    if when.second != 30 or crew.all_hands_called:  # the bells struck and the deck relieved
        return
    watch, up = bill.watch_on_deck(crew, when), bill.idlers_up(when)
    men = men_at(ship)
    below = [
        s
        for s in men
        if not s.turned_up and (not up if s.station is Station.IDLERS else s.watch is not watch)
    ]
    fresh = _idle(ship, crew)[: len(below)]
    if not fresh:
        return
    for tired, relief in zip(below, fresh, strict=False):
        tired.at, relief.at = None, SWEEPS_ID
    sweeps.hours *= 1.0 - len(fresh) / len(men)
    all_of_them = "" if len(fresh) == len(below) else f"{count_words(len(fresh))} of "
    _say(ship, f"The {watch.value} watch relieves {all_of_them}the men at the sweeps.", "routine")


def _say(ship: Ship, text: str, severity: str = "notable") -> None:
    sweeps = ship.extra["sweeps"]
    data = {"sweeps": sweeps.manned, "of": sweeps.number, "men": len(men_at(ship))}
    ship.note(severity, "ship.sweeps", text, ship.name, data)


SWEEP_SCRIPTS = {"out_sweeps": OutSweepsScript, "in_sweeps": InSweepsScript}
