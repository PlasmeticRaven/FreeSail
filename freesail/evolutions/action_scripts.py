"""The evolutions that move the ship between the watch bill and the quarter bill (spec M7
§8, §8a; package 70; `docs/design/Design-WorkInAction.md`): clearing for action, casting
loose the guns and securing them (the beat itself is a crew order, `orders.crew`, for the
same reason `call all hands` is: the drum does not queue behind the work in hand). Each is
an all-hands evolution of M3's kind (hands, a duration and phases) whose last phase hands
the company to the quarter bill (`crew.quarters.Quarters.beat`) or back (`stand_down`);
the guns' service after the beat is no evolution's but the battery's own cycle
(`combat.guns`).

The times are the period's by the ship's size: a frigate cleared for action in a quarter
of an hour and a cutter in five minutes (spec M7 §8; the logs of 1805 say "cleared for
action" ten to twenty minutes after "beat to quarters" in a frigate, and a cutter's
company had little to clear), scaled by her length between the two (judgement); the drum
beat and the hands at their stations in a minute and a half; the guns cast loose and
provided in a minute (Douglas 1820, part II: "Cast loose your guns", the tackles cast off
and the tompions out); the guns secured in two (run in, housed, the breechings and the
tackles frapped). Every figure is the file's to tune.

Practice at the great guns (practice and resupply, between packages 72 and 73;
docs/design/Build-PracticeAndResupply.md §6): the cask hove over the side from the quarter
for a mark (`HeaveMarkScript`), two hands' work for a minute that holds nothing of the
ship's, so that it never holds her against a tack.
"""

from __future__ import annotations

from typing import Any

from freesail.evolutions.scripts import PhasedScript
from freesail.ship.graph import Ship

__all__ = [
    "ACTION_SCRIPTS",
    "CastLooseScript",
    "ClearForActionScript",
    "HeaveMarkScript",
    "MakeSignalScript",
    "SecureFromActionScript",
    "SecureGunsScript",
]

# The frigate's quarter of an hour at her length, the cutter's five minutes at hers
# (spec M7 §8): the clearing's time by length between the two (judgement).
FRIGATE_LENGTH_M = 44.0
FRIGATE_CLEAR_S = 900.0
CUTTER_LENGTH_M = 20.0
CUTTER_CLEAR_S = 300.0


def clear_seconds(ship: Ship) -> float:
    """The seconds to clear for action by her length, the quarters' beat not counted."""
    length = float(getattr(getattr(ship, "hull", None), "length", CUTTER_LENGTH_M) or 0.0)
    if length <= CUTTER_LENGTH_M:
        return CUTTER_CLEAR_S
    if length >= FRIGATE_LENGTH_M:
        return FRIGATE_CLEAR_S
    f = (length - CUTTER_LENGTH_M) / (FRIGATE_LENGTH_M - CUTTER_LENGTH_M)
    return CUTTER_CLEAR_S + f * (FRIGATE_CLEAR_S - CUTTER_CLEAR_S)


def _quarters(ship: Ship) -> Any:
    from freesail.crew.quarters import quarters_of

    return quarters_of(ship)


# What clearing for action does to her, in its order (`ClearForActionScript`)
CLEARED_PARTS = ("bulkheads", "galley", "decks", "boats")


def parts_cleared(ship: Ship) -> list[str]:
    """The parts of her that stand cleared for action now: all of them in a ship that is cleared,
    some where the clearing or the undoing of it was left off in the middle, or none."""
    extra = getattr(ship, "extra", None) or {}
    some = extra.get("cleared_parts")
    if some is not None:
        return [p for p in CLEARED_PARTS if p in some]
    return list(CLEARED_PARTS) if extra.get("cleared") else []


def _now_cleared(ship: Ship, parts: list[str]) -> None:
    """Those parts stand cleared, and no others. She is `cleared` once all are, till none is."""
    if len(parts) == len(CLEARED_PARTS):
        ship.extra["cleared"] = True
    if not parts:
        ship.extra.pop("cleared", None)
        ship.extra.pop("cleared_boat", None)
    if 0 < len(parts) < len(CLEARED_PARTS):
        ship.extra["cleared_parts"] = parts
    else:
        ship.extra.pop("cleared_parts", None)


class _QuartersScript(PhasedScript):
    """The common ground: the quarters, the guns, and the beat as a phase."""

    def holds(self) -> set[str]:
        # no manoeuvre's hold: the drum beats through a tack or a heave-to in hand
        return set()

    def _beat(self) -> None:
        q = _quarters(self.ship)
        if q is None:
            return
        from freesail.orders.prompt import world_of

        world = world_of(self.ship)
        tick = int(world.clock.tick) if world is not None else 0
        for line in q.beat(tick):
            self.note(line, kind="quarters.beat")

    def _guns(self) -> list[Any]:
        return list(getattr(self.ship, "guns", {}).values())

    def _guns_secured(self) -> None:
        """Every gun housed and its fire held, and the company back under the watch bill."""
        for g in self._guns():
            g.cast_loose = False
            g.run_out = False
            g.primed = False
        battery = self.ship.extra.get("battery")
        if battery is not None:
            from freesail.combat.guns import FireMode

            battery.mode = FireMode.HOLD
            battery.word = None
            battery.held_by_order = ""  # secured, not held: a later engage opens fire
            battery.single = []
            # practice and resupply: the dumb show ends with the guns secured, and a mark
            # for practice is given up with them (a sail engaged is kept, as it was)
            if battery.exercise:
                battery.end_exercise()
            from freesail.combat.marks import is_mark

            if is_mark(battery.target):
                battery.target = None
                battery.target_words = ""
        q = _quarters(self.ship)
        if q is not None and q.at_quarters:
            q.stand_down()

    def _turn_up(self) -> None:
        """All hands turned up by the drum, as by the captain's own call (the runner does
        not pipe them down after)."""
        routine = self.ship.extra.get("routine")
        call = getattr(routine, "call_all_hands", None)
        if call is None:
            return
        note = call("to beat to quarters", by_order=True)
        if note is not None:
            severity, kind, text, subject, data = note
            self.ship.note(str(getattr(severity, "value", severity)), kind, text, subject, data)


class ClearForActionScript(_QuartersScript):
    """Clear for action: the cabin bulkheads down and the furniture struck below, the
    galley fire out, the decks wetted and sanded and the match tubs and shot garlands
    filled, her boat hoisted out and towed astern where her way and the sea allow
    (`world.boats.clearing_tows`) and the rest secured where they lie (`_boats_cleared_words`);
    then the drum beats to quarters. Phases `bulkheads`, `galley`, `decks`, `boats`,
    `quarters`, their seconds shares of the ship's clearing time (`clear_seconds`), the beat its
    own."""

    DEFAULTS = {"quarters": 90.0}
    SHARES = {"bulkheads": 0.35, "galley": 0.1, "decks": 0.35, "boats": 0.2}  # `CLEARED_PARTS`

    def check(self, words: dict[str, Any]) -> str | None:
        if self.ship.extra.get("cleared") and (_quarters(self.ship) or None) is not None:
            if _quarters(self.ship).at_quarters:
                return "She is cleared for action and the hands at quarters already."
        return None

    def phase_s(self, name: str) -> float:
        if name == "boats" and _boats_all_astern(self.ship):
            # her boats tow astern on their painters already: none is griped on the booms, so
            # the boats' share takes no time (package 90, A4 with the tartane's file: the lead's
            # nudge 44, point 3; old: the share given whatever the boats' place)
            return 0.0
        if name in self.SHARES:
            return self.timing_value(f"{name}_s", self.SHARES[name] * clear_seconds(self.ship))
        return super().phase_s(name)

    def begin(self, words: dict[str, Any]) -> None:
        if self.params.get("left_off"):
            self.note("Securing from action is left off; what was put back is cleared again.")
        done = parts_cleared(self.ship)
        self.start_phases([*(p for p in CLEARED_PARTS if p not in done), "quarters"])

    def end_phase(self, name: str) -> None:
        if name in CLEARED_PARTS:
            _now_cleared(self.ship, [*parts_cleared(self.ship), name])
        if name == "bulkheads":
            self.note("The bulkheads are down and the cabin furniture struck below.")
        elif name == "galley":
            self.note("The galley fire is out.")
        elif name == "decks":
            self.note("The decks wetted and sanded; the match tubs and the shot garlands filled.")
        elif name == "boats":
            from freesail.world.boats import clearing_tows

            hoisted = clearing_tows(self.ship)
            if hoisted == "towed":
                self.ship.extra["cleared_boat"] = True  # hers to hoist in again after the action
            self.note(_boats_cleared_words(self.ship, hoisted))
        elif name == "quarters":
            self._beat()

    def words(self) -> dict[str, Any]:
        q = _quarters(self.ship)
        return {"quarters": " ".join(q.describe()[:2]) if q is not None else ""}


# Clearing for action's boat, as `world.boats.clearing_tows` leaves her: hoisted out by it and
# towing astern, or left on the booms with sternway on the ship (the owner's B-8), or too much
# way or sea for it
_CLEARING_TOW_WORDS = {
    "towed": "{boat} hoisted out and towing astern on her painter",
    "sternway": "{boat} left griped on the booms, the ship making sternway",
    "way": "{boat} left griped on the booms, too much way on her to hoist her out",
    "sea": "{boat} left griped on the booms, too much sea to hoist her out",
}


def _boats_cleared_words(ship: Ship, hoisted: str = "") -> str:
    """The boats' line as the ship is cleared, by where her boats are: griped fast on the booms
    (Falconer 1780, 'Gripes': the lashings that secure the boats on deck at sea), or towing
    astern on their painters (a boat's `towed`, her place now), and the ship clear. `hoisted`,
    what clearing did with her boat (`world.boats.clearing_tows`; the owner's T-h, B-3 and B-4
    of 2026-12-05): "towed", hoisted out by it and towing astern; "sternway" (B-8), "way" or
    "sea", left on the booms and why; "" for nothing done, as before it. The others are griped
    fast on the booms, where a shot may stave them (`combat.hits`): one boat stands for all, the
    largest. A ship with no boats is clear. Her boat lost (swamped, cut adrift, or stove by a
    shot as she towed: package 90, the lead's nudges 77 and 80) is said lost by her file's name,
    and not griped fast nor towing."""
    spec = getattr(ship, "spec", None)
    if getattr(spec, "oars", None) is not None:
        return "The boat is clear."  # a boat's own clearing: she carries no boats of her own
    boats = list(getattr(spec, "boats", None) or [])
    lost = _lost_boat(ship)
    if lost is not None:
        boats = [b for b in boats if b.id != lost.id]
    said: list[str] = []
    if hoisted in _CLEARING_TOW_WORDS:
        from freesail.world.boats import errands_boat

        boat = errands_boat(ship)
        boats = [b for b in boats if b is not boat]
        said.append(_CLEARING_TOW_WORDS[hoisted].format(boat=boat.name))
    towed = [b for b in boats if getattr(b, "towed", False)]
    booms = [b for b in boats if not getattr(b, "towed", False)]
    if booms and said:
        said.append(
            f"{_names(booms)} griped fast on the booms"
            if len(booms) <= 2
            else "the other boats griped fast on the booms"
        )
    elif booms:
        said.append(
            f"{booms[0].name} griped fast on the booms"
            if len(booms) == 1
            else "the boats griped fast on the booms"
        )
    if towed:
        said.append(
            f"{towed[0].name} towing astern on her painter"
            if len(towed) == 1
            else "the boats towing astern on their painters"
        )
    if lost is not None:
        said.append(f"{lost.name} lost")
    if not said:
        return "The ship is clear."
    head = "; ".join(said)
    return f"{head[:1].upper()}{head[1:]}; the ship is clear."


def _boats_all_astern(ship: Ship) -> bool:
    """Whether every boat she has, none lost, tows astern now (a boat's `towed`, her place at run
    time, the owner's B-1) and none is on the booms: then clearing for action has no boat to
    secure. A ship with a boat on the booms, or with none, clears as she always did."""
    boats = list(getattr(getattr(ship, "spec", None), "boats", None) or [])
    lost = _lost_boat(ship) if boats else None
    if lost is not None:
        boats = [b for b in boats if b.id != lost.id]
    return bool(boats) and all(getattr(b, "towed", False) for b in boats)


def _names(boats: list[Any]) -> str:
    """'the cutter', or 'the cutter and the jolly boat'."""
    return " and ".join(b.name for b in boats)


def _lost_boat(ship: Ship) -> Any:
    """Her boat lost, her file's entry for it, or None (package 90, the lead's nudge 77, item 1:
    the ship's `BoatState.lost`, through the World her standing runtime holds)."""
    from freesail.evolutions.scripts import _world_of

    if not isinstance(getattr(ship, "extra", None), dict):
        return None  # a ship alone, with no World about her (truth 7-786's)
    dealings = getattr(_world_of(ship), "dealings", None)
    if dealings is None or not dealings.boat.lost:
        return None
    return dealings.boat_spec()


def _crews_present_share(ship: Ship) -> float:
    """The share of the gun crews' hands at their guns now (the men still coming up, or
    at sail work, are not): the time the crews' work takes stretches by its inverse, a
    quarter of them at the least."""
    q = _quarters(ship)
    if q is None or not q.at_quarters:
        return 1.0
    wanted = sum(gc.wanted for gc in q.crews.values())
    at = sum(len(gc.hands) for gc in q.crews.values())
    if wanted <= 0:
        return 1.0
    return max(0.25, min(1.0, at / wanted))


class CastLooseScript(_QuartersScript):
    """Cast loose the guns: the crews cast off the tackles and the breechings' lashings,
    take out the tompions and provide the guns (Douglas 1820, part II); one phase,
    `cast_loose`. Wanted at quarters; refused in words before the beat."""

    DEFAULTS = {"cast_loose": 60.0}

    def check(self, words: dict[str, Any]) -> str | None:
        q = _quarters(self.ship)
        if q is None or not q.at_quarters:
            return "the hands are not at quarters; beat to quarters first"
        if all(g.cast_loose or not g.serves for g in self._guns()):
            return "the guns are cast loose already"
        return None

    def phase_s(self, name: str) -> float:
        return super().phase_s(name) / _crews_present_share(self.ship)

    def begin(self, words: dict[str, Any]) -> None:
        self.start_phases(["cast_loose"])

    def end_phase(self, name: str) -> None:
        n = 0
        for g in self._guns():
            if g.serves and not g.cast_loose:
                g.cast_loose = True
                n += 1
        self.count = n

    def words(self) -> dict[str, Any]:
        return {"count": getattr(self, "count", 0)}


class SecureGunsScript(_QuartersScript):
    """Secure the guns: run in, housed and the tackles frapped, the tompions in; one
    phase, `secure`; at its end the company goes back under the watch bill (the quarters
    stood down), and the runner pipes the hands down as after any all-hands work."""

    DEFAULTS = {"secure": 120.0}

    def check(self, words: dict[str, Any]) -> str | None:
        q = _quarters(self.ship)
        at_quarters = q is not None and q.at_quarters
        if not at_quarters and all(not g.cast_loose for g in self._guns()):
            return "the guns are secured already and the hands under the watch bill"
        return None

    def phase_s(self, name: str) -> float:
        return super().phase_s(name) / _crews_present_share(self.ship)

    def begin(self, words: dict[str, Any]) -> None:
        self.start_phases(["secure"])

    def end_phase(self, name: str) -> None:
        self._guns_secured()

    def words(self) -> dict[str, Any]:
        loaded = sum(1 for g in self._guns() if g.loaded)
        return {"loaded": loaded}


class SecureFromActionScript(_QuartersScript):
    """Secure from action: all that `ClearForActionScript` did, undone (the owner's V-g96). Phases:
    `guns`, where a gun is cast loose or the hands are at quarters, with nobody left the mark; then
    what was cleared and is not yet put back: `boats` (the boat that the clearing hoisted out, left
    astern where she cannot be hoisted in now), `decks`, `galley`, `bulkheads`. Left off in the
    middle, what is put back stays so (`parts_cleared`): to clear again has that to do, and to
    secure again the rest. So with a clearing left off for it. It is the carpenter's, the cook's and
    the day men's work: it holds neither the ship nor her guns, and she is tacked, hove to or
    anchored meanwhile (the play reader's must on 891eb7bc5: each waited for its end); and it is
    left off where her guns are wanted (`Runner.leave_off_securing`)."""

    DEFAULTS = {"guns": 120.0, "boats": 360.0}
    holds_subject = False

    def _in_the_guns(self) -> bool:
        q = _quarters(self.ship)
        return bool(q is not None and q.at_quarters) or any(g.cast_loose for g in self._guns())

    def check(self, words: dict[str, Any]) -> str | None:
        runner = self.ship.extra.get("evolutions")
        if any(
            i.evo.id == "secure_from_action" and i.script is not self
            for i in getattr(runner, "instances", None) or []
        ):
            return "the hands are at it already"
        if self.params.get("left_off"):
            return None  # the clearing was left off for it, whatever there is to put back
        if not parts_cleared(self.ship) and not self._in_the_guns():
            return "she is not cleared for action, nor her hands at quarters"
        return None

    def phase_s(self, name: str) -> float:
        if name == "guns":
            return super().phase_s(name) / _crews_present_share(self.ship)
        if name == "boats":
            return super().phase_s(name) if self._boat_waits() == "" else 0.0
        share = ClearForActionScript.SHARES[name] * clear_seconds(self.ship)
        return self.timing_value(f"{name}_s", share)

    def _boat_waits(self) -> str | None:
        """Why the boat that the clearing hoisted out cannot be hoisted in now, "" where she can;
        None where there is none (never hoisted out by it, or aboard, lost or away since)."""
        from freesail.evolutions.scripts import _world_of
        from freesail.world.boats import errands_boat, hoist_in_refused, placed_already

        world, boat = _world_of(self.ship), errands_boat(self.ship)
        dealings = getattr(world, "dealings", None)
        if not self.ship.extra.get("cleared_boat") or boat is None or dealings is None:
            return None
        if not placed_already(self.ship, dealings, towed=True):
            return None
        return hoist_in_refused(world, self.ship, dealings)

    def begin(self, words: dict[str, Any]) -> None:
        if self.params.get("left_off"):
            self.note("Clearing for action is left off.")
        left = reversed(parts_cleared(self.ship))
        self.start_phases([*(["guns"] if self._in_the_guns() else []), *left])

    def end_phase(self, name: str) -> None:
        if name == "guns":
            from freesail.combat.action import give_up_the_mark
            from freesail.combat.guns import battery_of

            self._guns_secured()
            battery = battery_of(self.ship)
            if battery is not None:
                give_up_the_mark(self.ship, battery)
                battery.engaged = None
            self.note("The guns are secured, and the hands from quarters.")
            return
        if name == "boats":
            from freesail.world.boats import errands_boat, take_aboard

            waits = self._boat_waits()
            if waits is not None:
                boat = errands_boat(self.ship).name
                boat = f"{boat[:1].upper()}{boat[1:]}"
                if waits:
                    self.note(f"{boat} is left towing astern: {waits}.")
                else:
                    take_aboard(self.ship)
                    self.note(f"{boat} hoisted in and griped on the booms.")
            self.ship.extra.pop("cleared_boat", None)  # aboard, or the deck's to hoist in later
        elif name == "decks":
            self.note("The decks dried down; the match tubs and the shot garlands struck below.")
        elif name == "galley":
            self.note("The galley fire is lit.")
        elif name == "bulkheads":
            self.note("The bulkheads are up, and the cabin furniture in its place.")
        _now_cleared(self.ship, [p for p in parts_cleared(self.ship) if p != name])


class MakeSignalScript(PhasedScript):
    """Make a signal (spec M7 §3; package 71): the flags bent on and run up, a phase a
    hoist of `hoist_s` (a telegraphic sentence a phase a word), the hoist breaking out on
    the ship's body when the hands have the first hoist up and complete when they have the
    last (`signals.Hoist.breaks_out`, `complete_at`, set at the phases' ends and not when
    it was ordered, so a hoist queued behind other work waits its hands, and one the watch
    is slow at is seen when it is up and not by the book's minute). Fails with the hoist
    hauled down when the hands cannot be had."""

    DEFAULTS = {"hoist": 60.0}

    def holds(self) -> set[str]:
        return set()  # the halyards are nobody's hold: a signal is made through any work

    def _tick(self) -> int:
        from freesail.orders.prompt import world_of

        world = world_of(self.ship)
        return int(world.clock.tick) if world is not None else 0

    def _hoist(self) -> Any:
        from freesail.world.signals import locker_of

        key = str(self.params.get("hoist_key") or "")
        locker = locker_of(self.ship)
        for h in [*locker.flying, *reversed(locker.made)]:
            if h.key == key:
                return h
        return None

    def check(self, words: dict[str, Any]) -> str | None:
        return None if self._hoist() is not None else "no signal is bent on"

    def standing(self, words: dict[str, Any]) -> str | None:
        """Through the work: the hoist still bent on, in the locker and not hauled down (the
        locker hauls down a hoist never run up after a glass, `Locker.tidy`, which a signal held
        by a post's leaving may lie past), which its own going never does but by failing; refused
        in the beginning's words, and never run up hauled down (the lead's last list of
        2026-11-14, 8)."""
        h = self._hoist()
        return "no signal is bent on" if h is None or h.down is not None else None

    def phase_s(self, name: str) -> float:
        return self.timing_value("hoist_s", 60.0)

    def begin(self, words: dict[str, Any]) -> None:
        n = max(1, int(self.params.get("hoists") or 1))
        self.start_phases([f"hoist_{i + 1}" for i in range(n)])

    def end_phase(self, name: str) -> None:
        h = self._hoist()
        if h is None:
            return
        i = int(name.rsplit("_", 1)[-1]) - 1
        tick = self._tick()
        if i == 0:
            h.breaks_out = tick  # the first hoist up: seen from here
        if i == len(self.plan) - 1 and h.complete_at is not None:
            h.complete_at = tick  # the last: read from here
        if h.book != "telegraphic":
            return
        if 0 <= i < len(h.words_made):
            self.note(
                f"The telegraph: hoist {i + 1} of {len(h.words_made)}, '{h.words_made[i]}' "
                f"({h.numbers[i]}).",
                kind="signal.hoist",
            )

    def fail(self, reason: str) -> None:
        super().fail(reason)
        h = self._hoist()
        if h is not None and h.down is None:
            h.down = self._tick()

    def words(self) -> dict[str, Any]:
        return {"words": str(self.params.get("words") or "the signal")}


class AnswerPrivateScript(MakeSignalScript):
    """The reply to the private signal (package 136; `data/evolutions/answer_private_signal.yaml`):
    made as any signal is, a minute a hoist, but holding nothing of the ship, not even the ship
    herself, so that it never waits behind a manoeuvre or another hoist, and wanting no hands of
    the watch bill (its crew line is none): it goes up at once, whatever work the watch is at."""

    holds_subject = False


class HeaveMarkScript(PhasedScript):
    """Heave a cask overboard for a mark (practice and resupply, between packages 72 and
    73; `data/evolutions/heave_mark.yaml`): two hands at the quarter, an empty cask with a
    flag on a staff over the side; one phase, `heave`, at whose end the cask is in the
    water (`combat.marks.drop_cask`) from the quarter of the `side` param, four points
    abaft the beam. Holds nothing of the ship's (the boat away's precedent,
    `SendBoatScript`), so two hands at the quarter never hold her against a tack."""

    DEFAULTS = {"heave": 60.0}
    holds_subject = False

    def holds(self) -> set[str]:
        return set()

    def _world(self) -> Any:
        from freesail.orders.prompt import world_of

        return world_of(self.ship)

    def check(self, words: dict[str, Any]) -> str | None:
        world = self._world()
        if world is None or getattr(world, "position", None) is None:
            return "the ship sails alone, with no chart, and a cask over the side could not be seen"
        return None

    def begin(self, words: dict[str, Any]) -> None:
        self.start_phases(["heave"])

    def end_phase(self, name: str) -> None:
        world = self._world()
        if world is None or getattr(world, "position", None) is None:
            self.fail("the ship sails alone, with no chart")
            return
        from freesail.combat.marks import drop_cask

        drop_cask(world, self._side())

    def _side(self) -> str:
        return "starboard" if str(self.params.get("side")) == "starboard" else "larboard"

    def words(self) -> dict[str, Any]:
        return {"side": self._side()}


ACTION_SCRIPTS: dict[str, type[PhasedScript]] = {
    "clear_for_action": ClearForActionScript,
    "cast_loose_guns": CastLooseScript,
    "secure_guns": SecureGunsScript,
    "secure_from_action": SecureFromActionScript,
    "make_signal": MakeSignalScript,
    "answer_private_signal": AnswerPrivateScript,
    "heave_mark": HeaveMarkScript,
}
