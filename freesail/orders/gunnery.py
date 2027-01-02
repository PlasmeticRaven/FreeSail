"""The orders of the gun deck (spec M7 §8, §8a; package 70; `docs/design/Design-WorkInAction.md`).

    engage her to starboard         the mark and the side: a standing intention the battery
    engage the brig to larboard     keeps (the engaged side's guns served and fired at her);
    engage on both sides            'her' or nothing is the enemy nearest who may be fought;
                                    with none, refused: a sail named is engaged as named;
                                    refused, her own colours struck
    load with round shot            the charge the guns are loaded with from now (round, chain,
                                    grape, double, a blank cartridge); a loaded gun keeps its
                                    charge until it is fired
    run out / run in the guns       whether the guns are run out when loaded (run in, they are
                                    kept loaded behind closed ports; a tack is the easier)
    aim at her rigging              the aim's doctrine: the rigging, the hull, or between wind
                                    and water
    fire as they bear               the firing's doctrine: each gun as it is loaded and bears
    fire by divisions               (the period's independent fire); the forward and the
    hold your fire                  after division by turns; or no gun fires but by name or
                                    at the word
    fire on the up roll             the gun captain's moment: the up-roll for the rigging, the
    fire on the down roll           down-roll for the hull (spec M7 §9)
    fire on any roll                the roll left to each gun captain, as before one was said
                                    (also 'fire level'; package 136)
    fire                            the broadside at the word: the engaged side's guns that
    fire the starboard broadside    are loaded and bear, together, once; a side named fires
    fire No. 3 gun                  that side; a gun by its number or its place fires once;
    fire the bow chaser             a shot across her bows and a gun to leeward strike nothing
    fire a shot across her bows     and say so
    fire a gun to leeward
    fire the starboard lower deck   a deck's broadside guns by name, each once as it is ready:
    fire the poop carronades        the lower, the upper (or main) and the gun deck, the
                                    quarterdeck and the forecastle guns, the poop
    cease firing                    the firing's doctrine back to hold; the mark is kept
    disengage                       the fire held, the marines' and the small arms' with it, and
                                    nobody left the mark; helm, sails and guns as they stand
    strike the colours              never refused: the colours come down, the guns fall silent
                                    and she lies to; the consequence told (what follows is 74's)

Practice at the great guns (practice and resupply, between packages 72 and 73;
docs/design/Build-PracticeAndResupply.md §3.3, §6):

    heave a cask overboard          an empty cask with a flag on a staff over the side from
                                    the quarter (the lee one unless one is named) for a mark;
                                    refused by night and with no chart
    engage the cask to starboard    the cask the mark ('the mark' and 'the target' mean it
                                    while one is in the water, and a sail otherwise)
    engage a mark four cables on    a notional mark at a bearing (the bow, the beam or the
      the starboard beam            quarter, where a gun of hers bears) and a range, by
                                    night and in fog as by day
    exercise the guns               the guns served in dumb show, without powder and no shot
    exercise the starboard battery  leaving the ship; a loaded gun is run out and pointed only
    cease exercising                the dumb show over (and piped down from quarters)
    fill cartridges                 the gunner to fill cartridges from the powder below, and
    cease filling                   to fill no more until he is ordered

The heave and the gunner's two are given out of quarters as well; the rest want the hands
at quarters, as every order of the gun deck does.

The guns' cycle itself is no order's: it runs in `combat.guns.Battery` while hands and
powder last (item 1's design: a standing intention, logged when it changes something). The
hands come from the quarter bill (`crew.quarters`): the orders here are refused in words
until the hands are at quarters (`beat to quarters`, or `clear for action`), and `cast
loose the guns` has the crews cast them loose. The boarders are 73's (the vocabulary
refuses them in words). A gun's number is the pair's (No. 3 is the third pair from
forward, either side); a place is the bow chaser, the stern chaser or a swivel.

**A deck by its words** (package 75, B7.b: `docs/design/Design-Ship-Bellerophon.md` §6.4 item 5,
the owner's answer 9): "the lower deck", "the lower-deck guns", "the upper deck", "the main
deck" (the upper: Cumby's "the main and lower decks", the *Bellerophon* at Trafalgar), "the gun
deck" (the lowest deck that carries broadside guns: the lower on a two-decker, the upper on a ship
of one gun deck), "the quarterdeck guns", "the forecastle guns" (those two places named with their
guns, being places of the ship besides), "the poop" and "the poop carronades", each with a side or
without, name that deck's broadside guns (its carronades alone where "carronades" is said), in
`guns_named` and so in the director's and the world orders' slots that read it. Words that name
no gun of hers are refused as before.

**A number with its deck** (package 75, B7.d: Bel-D §5.2 item 6, the lead's answer (3) of
2026-10-29): a ship whose file numbers her guns by deck (the 74 and the 64) has a No. 3 on each
deck, each deck's pairs from No. 1 forward as the period numbered them, and her gun is named with
its deck: "No. 3 starboard gun of the lower deck" (its name), "No. 3 on the lower deck", "the
lower deck's No. 3", "No. 2 gun of the poop", the deck in the words a deck is named by above. A
bare number names no gun of hers, and "fire" refuses it in words, naming the decks that have one.
Every other ship's numbers are said as before, bare.

**A deck of a ship of three gun decks** (package 90, A9:
`docs/design/Design-Ship-PurisimaConcepcion.md` §5.5, the lead's ruling 7 of 2026-11-18), keyed on
broadside guns on a `middle` deck, which no two-decker carries: "the middle deck" names it, as it
did; "the second deck" names it too and "the third deck" her upper deck (James's words for the
Spanish prizes' middle and upper decks, vol. 2 p. 51; Falconer's "the second or middle deck"), in
every form a deck is named by above, with a number or without. "The main deck", the upper deck's
word on a two-decker, is no deck's word on her (the word is ambiguous in the period on a
three-decker), and "fire" refuses it in words naming her three gun decks (a file with guns on a
middle deck and not on all three is told the gun decks it gives: the lead's reader, nudge 94). On
a two-decker "the second deck" and "the third deck" name no gun of hers, as before, and "the main
deck" her upper deck, as before.
"""

from __future__ import annotations

import math
import re
from typing import Any

from freesail import units
from freesail.combat import marks
from freesail.combat import shot as S
from freesail.combat.guns import (
    Aim,
    Battery,
    FireMode,
    battery_of,
    pivot_arc,
)
from freesail.crew.model import number_words
from freesail.crew.quarters import quarters_of
from freesail.orders import numbers
from freesail.orders.errors import OrderError
from freesail.orders.grammar import Order
from freesail.orders.prompt import world_of
from freesail.ship.parts import (
    BARREL_LB,
    DECK_SAID,
    Charge,
    Gun,
    fit_levels,
    gun_words,
    kind_rank,
    magazine,
)
from freesail.ship.schema import DECK_WORDS

__all__ = ["GUNNERY_VERBS", "check", "execute", "guns_named"]

Result = tuple[str, str, dict[str, Any]]

GUNNERY_VERBS: tuple[str, ...] = (
    "engage",
    "load",
    "run out the guns",
    "run in the guns",
    "aim at",
    "fire as they bear",
    "fire by divisions",
    "hold your fire",
    "fire on the roll",
    "fire",
    "cease firing",
    "disengage",
    "strike the colours",
    "guns before sail",
    "sail before guns",
    # practice and resupply (between packages 72 and 73)
    "heave a cask overboard",
    "exercise the guns",
    "cease exercising",
    "fill cartridges",
    "cease filling",
)

_SIDES = {
    "starboard": "starboard",
    "larboard": "larboard",
    "port": "larboard",
    "both": "both",
    "both sides": "both",
    "either side": "both",
}
_CHARGES = {
    "round": Charge.ROUND,
    "round shot": Charge.ROUND,
    "roundshot": Charge.ROUND,
    "ball": Charge.ROUND,
    "shot": Charge.ROUND,
    "chain": Charge.CHAIN,
    "chain shot": Charge.CHAIN,
    "bar shot": Charge.CHAIN,
    "bar": Charge.CHAIN,
    "grape": Charge.GRAPE,
    "grape shot": Charge.GRAPE,
    "grapeshot": Charge.GRAPE,
    "canister": Charge.GRAPE,
    "case": Charge.GRAPE,
    "case shot": Charge.GRAPE,
    "double": Charge.DOUBLE,
    "double shot": Charge.DOUBLE,
    "two round shot": Charge.DOUBLE,
    "double shotted": Charge.DOUBLE,
    "double-shotted": Charge.DOUBLE,
    "double round shot": Charge.DOUBLE,
    "blank": Charge.BLANK,
    "a blank": Charge.BLANK,
    "blank cartridge": Charge.BLANK,
    "a blank cartridge": Charge.BLANK,
    "powder": Charge.BLANK,
    "powder alone": Charge.BLANK,
}
_AIMS = {
    "rigging": Aim.RIGGING,
    "her rigging": Aim.RIGGING,
    "the rigging": Aim.RIGGING,
    "her masts": Aim.RIGGING,
    "the masts": Aim.RIGGING,
    "her spars": Aim.RIGGING,
    "her sails": Aim.RIGGING,
    "aloft": Aim.RIGGING,
    "high": Aim.RIGGING,
    "hull": Aim.HULL,
    "her hull": Aim.HULL,
    "the hull": Aim.HULL,
    "her deck": Aim.HULL,
    "her guns": Aim.HULL,
    "low": Aim.HULL,
    "between wind and water": Aim.BETWEEN,
    "her waterline": Aim.BETWEEN,
    "the waterline": Aim.BETWEEN,
    "between": Aim.BETWEEN,
}
_HER = (
    "her",
    "him",
    "the enemy",
    "the stranger",
    "the chase",
    "the sail",
    "the mark",
    "the target",
)
_GUN_NUMBER = re.compile(r"^(?:the\s+)?(?:no|number|num)?\s*(\d+)\s*(?:gun|carronade)?$")
# A deck by its words, its side already taken out (package 75, B7.b; the module's head): the gun
# decks with "deck" and their guns or not; the quarterdeck and the forecastle with their guns;
# the poop with them or not. A trailing "to" is the side's ("the lower deck to starboard").
_WHAT = r"(?:\s+(?P<what>guns?|carronades?|battery|tier))"
# The gun decks' words before "deck": "second" and "third" a three-decker's alone (package 90, A9;
# the module's head), read by `_deck_of_word`
_GUN_DECK_WORDS = r"lower|upper|main|middle|second|third|gun"
_DECK_NAMED = re.compile(
    r"^(?:the\s+)?(?:"
    rf"(?P<gun_deck>{_GUN_DECK_WORDS})(?:\s+|-)deck(?:'s)?" + _WHAT + "?"
    r"|(?P<place>quarterdeck|quarter deck|quarter-deck|forecastle)(?:'s)?"
    + _WHAT.replace("what", "what_p")
    + r"|(?P<poop>poop)(?:'s)?"
    + _WHAT.replace("what", "what_q")
    + r"?)(?:\s+to)?$"
)
_DECK_OF_WORD = {
    "lower": "lower",
    "upper": "upper",
    "main": "upper",
    "middle": "middle",
    "second": "middle",
    "third": "upper",
    "quarterdeck": "quarterdeck",
    "quarter deck": "quarterdeck",
    "quarter-deck": "quarterdeck",
    "forecastle": "forecastle",
    "poop": "roundhouse",
}
# The words that name a deck only on a ship of three gun decks (package 90, A9), and the word that
# names none there (the module's head)
_THREE_DECKERS_WORDS = ("second", "third")
_NOT_ON_THREE_DECKS = "main"
# A number with its deck on a ship numbered by deck (package 75, B7.d; the module's head), its side
# already taken out: "No. 3 gun of the lower deck", "No. 3 on the lower deck", "the lower deck's
# No. 3", "the poop's No. 2".
_A_DECK = (
    rf"(?P<deck>(?:{_GUN_DECK_WORDS})(?:\s+|-)deck|quarterdeck|quarter deck|quarter-deck"
    r"|forecastle|poop)"
)
_A_GUN_DECK = re.compile(rf"^({_GUN_DECK_WORDS})(?:\s+|-)deck$")
_A_NUMBER = r"(?:no|number|num)?\s*(?P<n>\d+)\s*(?:gun|carronade)?"
_NUMBER_OF_A_DECK = re.compile(rf"^(?:the\s+)?{_A_NUMBER}\s+(?:of|on)\s+(?:the\s+)?{_A_DECK}$")
_A_DECKS_NUMBER = re.compile(rf"^(?:the\s+)?{_A_DECK}(?:'s)?\s+{_A_NUMBER}$")
_WORD_NUMBERS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
}


# -- the entry -----------------------------------------------------------------------------


def execute(ship: Any, order: Order) -> Result:
    """An order of the gun deck, its answer made true of the guns (`_true_of_the_guns`). One that
    wants them fired leaves off securing from action, and says so (`Runner.leave_off_securing`)."""
    kind, text, data = _true_of_the_guns(ship, order.verb, _execute(ship, order))
    if order.verb in _WANT_THE_GUNS:
        from freesail.evolutions.runner import LEFT_OFF_SECURING

        runner = (getattr(ship, "extra", None) or {}).get("evolutions")
        leave_off = getattr(runner, "leave_off_securing", None)
        if leave_off is not None and leave_off(ship):
            text = f"{text} {LEFT_OFF_SECURING}"
    return kind, text, data


_WANT_THE_GUNS = frozenset(
    {"engage", "fire", "fire as they bear", "fire by divisions", "fire on the roll"}
)


# the orders that set the battery's standing intentions, whose answers say the guns' state
_INTENTIONS = frozenset(
    {
        "engage",
        "load",
        "run out the guns",
        "run in the guns",
        "aim at",
        "fire as they bear",
        "fire by divisions",
        "hold your fire",
        "fire on the roll",
        "cease firing",
        # every order that asks the guns to fire (the lead's reading of part D at 60af48e,
        # item 3): `fire` and its forms, a broadside, a gun by name, a gun to leeward
        "fire",
    }
)


def _guns_state(ship: Any) -> str:
    """'loose' when a gun that serves is cast loose, 'casting' while the crews cast them
    loose, else 'secured' (no gun that serves is loose)."""
    guns = [g for g in getattr(ship, "guns", {}).values() if g.serves]
    if not guns or any(g.cast_loose for g in guns):
        return "loose"
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    for inst in getattr(runner, "instances", None) or []:
        if getattr(getattr(inst, "evo", None), "id", "") == "cast_loose_guns":
            return "casting"
    return "secured"


def _true_of_the_guns(ship: Any, verb: str, result: Result) -> Result:
    """The answer to an order of the standing intentions made true of the guns (the cold
    review of 2026-11-14, 1.5 and 5.3 item 1; package 115 D1). An intention is the battery's
    and stands for the guns when they are served: with every gun secured, "The guns are
    firing as they bear already" was said of guns lashed in their ports, and the action was
    fought with them silent and nothing said why. With a gun cast loose the answer is as it
    was; with none, it says the order stands, what is so, and what to order next. Casting
    loose stays its own word (Falconer 1780, EXERCISE: "1st. Silence. 2d. Cast loose your
    guns."): the beat sends the men to quarters, the guns are cast loose at the word."""
    if verb not in _INTENTIONS:
        return result
    state = _guns_state(ship)
    if state == "loose":
        return result
    kind, text, data = result
    if verb == "engage" and state == "secured":
        # engage is the order to fight her: with the guns secured it begins casting them
        # loose itself, by the order 'cast loose the guns' and its evolution (one road, the
        # rules captain's and the player's), and says so (the owner's word of 2026-11-14:
        # "it is an explicit order for engaging, so it stands to reason that the gun would
        # be cast loose on it"; package 115 D1)
        from freesail.orders import handle

        side = data.get("side") or getattr(battery_of(ship), "engaged", None) or ""
        try:
            handle(ship, "cast loose the guns")
        except OrderError as e:
            return kind, f"{text} The guns are secured and cannot be cast loose now: {e}", data
        where = "on both sides" if side == "both" else f"to {side}" if side else ""
        if data.get("held"):
            # one true sentence, not "held" and "engages when they are" both (the lead's
            # reading of part D at 60af48e, item 6): cast loose, they stay held
            text = text.replace(
                f" The guns are held {data['held']}: 'fire as they bear' to open.", ""
            )
            text += (
                f" The guns are being cast loose, and held {data['held']} when they are: "
                "'fire as they bear' to open."
            )
        else:
            text += f" The guns are being cast loose; she engages {where} when they are."
        return kind, text.replace("  ", " "), data | {"guns": "casting", "cast_loose_by": "engage"}
    if verb == "cease firing":
        text = "Cease firing: no gun fires but at the word."
    elif verb == "fire":
        # the word stands for the guns when they are served, never "as soon as it is
        # ready" of a gun lashed in its port, nor "no gun loaded" of guns loaded and secured
        text = text.replace(
            "no gun of it is loaded and run out yet; the word stands until one bears",
            "the word stands until a gun of it is cast loose, run out and bears",
        )
        text = text.replace("as soon as it is ready", "as soon as it is cast loose and ready")
        text = text.replace("as soon as ready", "as soon as cast loose and ready")
    else:
        m = re.match(r"The guns are (.+) already\.$", text)
        if m:
            text = f"So ordered already: {m.group(1)}."
    if state == "casting":
        text += " The guns are being cast loose; they are served when it is done."
    else:
        loaded = [g for g in ship.guns.values() if g.serves and g.loaded]
        if loaded:
            # guns secured with their charge in them (secured after an action): they are
            # loaded, and lashed (the lead's reading of part D at 60af48e, item 3)
            from freesail.crew.model import number_words

            many = len(loaded)
            text += (
                f" The guns are secured, {number_words(many)} of them loaded: none is run "
                f"out or fired until they are cast loose; {_to_cast_loose(ship)}."
            )
            if many == len([g for g in ship.guns.values() if g.serves]):
                text = text.replace(f"{number_words(many)} of them loaded", "all loaded")
        else:
            text += (
                " The guns are secured: none is loaded, run out or fired until they are cast "
                f"loose; {_to_cast_loose(ship)}."
            )
    return kind, text, data | {"guns": state}


def _to_cast_loose(ship: Any) -> str:
    """The order that casts the guns loose from where she is: 'cast loose the guns' wants
    the hands at quarters and refuses before the beat (`CastLooseScript.check`), so before
    it the hint names the beat first (the lead's reading of part D at 60af48e, item 6)."""
    from freesail.crew.quarters import quarters_of

    q = quarters_of(ship)
    if q is None or not getattr(q, "at_quarters", False):
        return "say 'beat to quarters', then 'cast loose the guns'"
    return "say 'cast loose the guns'"


def _execute(ship: Any, order: Order) -> Result:
    battery = battery_of(ship)
    if battery is None:
        raise OrderError("She carries no guns.")
    verb = order.verb
    said = " ".join(str(order.object or "").split()).strip(" .")
    if verb == "strike the colours":
        return _strike(ship, battery, said)
    if verb == "cease firing":
        return _cease(ship, battery)
    if verb == "disengage":
        return _disengage(ship, battery, said)
    # practice and resupply: the cask over the side, and the gunner's filling, are no work
    # of the gun crews'
    if verb == "heave a cask overboard":
        return _heave(ship, battery, said)
    if verb == "fill cartridges":
        return _fill(ship, True)
    if verb == "cease filling":
        return _fill(ship, False)
    quarters = quarters_of(ship)
    if quarters is None or not quarters.at_quarters:
        raise OrderError(
            "The hands are not at quarters: beat to quarters (or clear for action) first, "
            "and cast loose the guns."
        )
    if verb == "engage":
        return _engage(ship, battery, said)
    if verb == "load":
        return _load(ship, battery, _charge_said(order.verb_phrase, said))
    if verb == "run out the guns":
        return _run_out(ship, battery, True)
    if verb == "run in the guns":
        return _run_out(ship, battery, False)
    if verb == "aim at":
        return _aim(ship, battery, said)
    if verb == "fire as they bear":
        return _mode(ship, battery, FireMode.AS_THEY_BEAR)
    if verb == "fire by divisions":
        return _mode(ship, battery, FireMode.BY_DIVISIONS)
    if verb == "hold your fire":
        return _mode(ship, battery, FireMode.HOLD)
    if verb == "fire on the roll":
        kind, text, data = _roll(ship, battery, order.verb_phrase)
        if "bear" in order.verb_phrase.split() or "bears" in order.verb_phrase.split():
            # 'fire as they bear on any roll' (package 136): the firing as said, too
            _, more, _ = _mode(ship, battery, FireMode.AS_THEY_BEAR)
            text = f"{text} {more}"
        return kind, text, data
    if verb == "fire":
        return _fire(ship, battery, said)
    if verb in ("guns before sail", "sail before guns"):
        return _priority(ship, quarters, verb)
    if verb == "exercise the guns":
        return _exercise(ship, battery, order.verb_phrase, said)
    if verb == "cease exercising":
        return _cease_exercise(ship, battery)
    raise OrderError(f"'{verb}' is in the vocabulary but has no meaning at the guns yet.")


def check(ship: Any, order: Order) -> None:
    """A standing order's action read whole (`orders.read_whole`): the words after the
    verb that must make sense now, with nothing done."""
    said = " ".join(str(order.object or "").split()).strip(" .")
    if order.verb == "load" and (said or "double" in order.verb_phrase):
        _charge_of(_charge_said(order.verb_phrase, said))
    elif order.verb == "aim at" and said:
        _aim_of(said)
    elif order.verb == "engage" and said:
        if _NOTIONAL.match(said):
            _notional_of(ship, said)  # a notional mark: its range and its bearing
        else:
            _side_of(said)  # the side's words; the mark is the moment's
    elif order.verb == "fire" and said:
        _fire_words(ship, said, dry=True)
    elif order.verb == "heave a cask overboard" and said:
        _heave_side(ship, said)
    elif order.verb == "exercise the guns":
        _exercise_side(order.verb_phrase, said, strict=True)


# -- the mark and the side -----------------------------------------------------------------


def _side_of(said: str) -> tuple[str | None, str]:
    """('starboard', the words left) for 'the brig to starboard', 'on both sides'."""
    words = said.split()
    for n in (3, 2, 1):
        if len(words) >= n:
            tail = " ".join(words[-n:])
            for lead in ("to the ", "to ", "on the ", "on ", "from the ", "from ", ""):
                if tail.startswith(lead) and tail[len(lead) :] in _SIDES:
                    return _SIDES[tail[len(lead) :]], " ".join(words[:-n]).strip()
    from freesail.world.lookout import without_quarter

    for w in without_quarter(said).split():
        # a side word in the quarter she bears on ('the sixty-four on the larboard bow') is
        # her place, not a side of the guns (package 136, the owner's note 22)
        if w in ("starboard", "larboard", "port"):
            raise OrderError(
                f"Engage her to which side? Say 'engage her to {w}' (the side's guns are "
                f"the ones served) or 'engage her on both sides'."
            )
    return None, said


def _engage(ship: Any, battery: Battery, said: str) -> Result:
    if (getattr(ship, "extra", None) or {}).get("struck"):
        # her own state before any mark (the review of 0dcdb8cf, F6): a ship that has struck
        # fights nobody (`relations.still`'s holder struck), and the order's "her" said so as
        # "no enemy in sight to engage" with an enemy in sight; a mark named was taken, "the guns
        # to fire as they bear", for guns that stay silent
        raise OrderError(
            "Our own colours are struck: the guns are silent; she lies to for her captor."
        )
    # practice and resupply: a notional mark's words before the side's (`_side_of` refuses
    # a bare 'starboard' among them), and the cask's before the sail's
    notional = _notional_of(ship, said)
    if notional is not None:
        return _engage_notional(ship, battery, notional)
    side, rest = _side_of(said)
    rest = rest.strip()
    if _names_the_cask(ship, rest):
        return _engage_cask(ship, battery, side)
    target_id, words = _mark(ship, rest)
    whose = told_apart(ship, target_id)
    changed = []
    if target_id != battery.target:
        battery.target = target_id
        battery.target_words = words
        changed.append(f"the mark {words}{whose}")
    if side is not None and side != battery.engaged:
        battery.engaged = side
        changed.append(f"the {side} battery" if side != "both" else "both batteries")
    elif side is None and battery.engaged is None:
        raise OrderError(
            f"Engage {words} to which side? Say 'engage her to starboard' or 'to larboard', "
            f"or 'on both sides'."
        )
    held = battery.mode is FireMode.HOLD and _hold_binds(ship, battery)
    if battery.mode is FireMode.HOLD and not held:
        changed.append("the guns to fire as they bear")
        battery.mode = FireMode.AS_THEY_BEAR
        battery.held_by_order = ""  # the hold is loosed
    if battery.exercise:
        battery.end_exercise()  # practice and resupply: an engage ends the dumb show
        changed.append("the exercise over")
    data = {"verb": "engage", "level": 1, "target": target_id, "side": battery.engaged}
    if held:
        data["held"] = _held_words(ship, battery)
    if not changed:
        where = "on both sides" if battery.engaged == "both" else f"to {battery.engaged}"
        if held:
            # not "engaging already" of a battery that is held (the lead's reading of part
            # D at 60af48e, item 1): she has the mark and the side, and her guns are held
            text = f"She has {words}{whose} for her mark {where}, and her guns are held"
            return "guns.engage", f"{text} {data['held']}: 'fire as they bear' to open.", data
        return "guns.engage", f"She is engaging {words}{whose} {where} already.", data
    text = f"Engage {words} to {battery.engaged}: " + ", ".join(changed) + "."
    if battery.engaged == "both":
        text = f"Engage {words} on both sides: " + ", ".join(changed) + "."
    if held:
        # the later explicit order about firing stands (the lead's ruling of 2026-11-14 on
        # package 115 D1, JUDGEMENT): after 'hold your fire' or 'cease firing', engage takes
        # her for the mark and holds; before, it turned the hold into "as they bear"
        text += f" The guns are held {data['held']}: 'fire as they bear' to open."
    return "guns.engage", text, data


def told_apart(ship: Any, target_id: str) -> str:
    """Which of them the guns are laid on, for the one who gave the order: ' (on the starboard
    bow, bearing NNE, distant four cables, under French colours)' (carried fault 565: "the mark
    a frigate" told nobody that it was our own consort). The rules captain's own orders, which
    nobody reads for an answer, are as they were."""
    world = world_of(ship)
    lookout = getattr(world, "lookout", None) if world is not None else None
    if lookout is None or _by_the_rules(_order_hand(ship)):
        return ""
    for i in lookout.strangers(world, float(ship.heading)).get("items") or []:
        if str(i["id"]) == str(target_id):
            return f" ({lookout.where_and_whose(i, world)})"
    return ""


def _order_hand(ship: Any) -> str:
    """Whose order is being carried out: the actor the World keeps on the ship while its
    handler runs (`core.world.ORDER_ACTOR`; '' outside an order)."""
    return str((getattr(ship, "extra", None) or {}).get("order_actor") or "")


def _by_the_rules(actor: str) -> bool:
    """An order of the rules captain's judgement (`world.captains.actor_for`)."""
    from freesail.core.world import CAPTAIN_RULE_PREFIX

    return str(actor).startswith(CAPTAIN_RULE_PREFIX)


def _hold_binds(ship: Any, battery: Battery) -> bool:
    """Whether the battery's hold stands against this engage. The hand that held is the hand
    that must loose (the lead's ruling of 2026-11-14 on package 115 D1, JUDGEMENT, and its
    reading of part D at 60af48e, item 1): an explicit hold binds a later engage, save that a
    hold by the rules captain's book ('hold your fire (until she is within the book's
    range)', at every entry to engaging) never binds the player's own engage, which opens
    fire as it did before the ruling. A player's hold binds the rules captain's engage too,
    as at 60af48e."""
    holder = getattr(battery, "held_by_order", "") or ""
    if not holder:
        return False
    if holder is True:  # an older battery's flag, before the hand was kept
        return True
    return not (_by_the_rules(str(holder)) and not _by_the_rules(_order_hand(ship)))


def _held_words(ship: Any, battery: Battery) -> str:
    """Whose hold it is, in the answer's words: never "at your order" of an order the player
    did not give."""
    holder = getattr(battery, "held_by_order", "") or ""
    if isinstance(holder, str) and _by_the_rules(holder):
        return "by the captain's book"
    return "at your order"


def _mark(ship: Any, words: str, given: bool = True) -> tuple[str, str]:
    """The sail the words name among those in sight: 'her' or nothing is the nearest sail
    her captain holds an enemy and may fight (`_enemy_to_engage`), refused in words with
    none; otherwise the sail the lookout's one reader of a sail named by words finds
    (`Lookout.sails_named`, package 95's rule: a name the deck knows, else the kind made out
    of her with her quarter, her bearing and her distance; the closer of two), of those not
    struck (package 136, the owner's note 22: 'a ship of the line' took a struck corvette, the
    word 'ship' of a frigate being inside it, and 'a sixty-four' in every spelling was refused
    in words that listed a sixty-four in sight). Of two called by one name the guns are laid on
    the one that is not ours, and a name that only a ship surely ours answers to is refused
    (`Lookout.ours_so_called`). A struck ship is never the mark: named alone,
    the order is refused, saying so. Not `given`, the words are read and no order is
    (`Lookout.meant`)."""
    from freesail.world import relations as R

    world = world_of(ship)
    lookout = getattr(world, "lookout", None) if world is not None else None
    if world is None or lookout is None:
        raise OrderError("There is no sail in sight to engage: the ship sails alone.")
    items = list(lookout.strangers(world, float(ship.heading)).get("items") or [])
    if not items:
        behind = lookout.shut_in_words(world, None if words.lower().strip() in _HER else words)
        also = f": {behind}" if behind else ""
        raise OrderError(f"There is no sail in sight to engage{also}.")
    mark = getattr(battery_of(ship), "target", None)

    def struck(i: dict[str, Any]) -> bool:
        v = R.ship_of(world, str(i["id"]))
        return bool(v is not None and R._struck(v))

    want = words.lower().strip()
    for lead in ("the ", "a "):
        if want.startswith(lead) and want not in _HER:
            want = want[len(lead) :]
    if not want or words.lower() in _HER:
        pick = _enemy_to_engage(world, items)
        if pick is None:
            # the ship the guns are laid on already, whatever colours she shows: "engage the
            # frigate" had asked which side, and bade him say 'engage her to starboard'
            pick = next((i for i in items if str(i["id"]) == str(mark) and not struck(i)), None)
        if pick is None:
            seen = ", ".join(_name_of(world, i) for i in items)
            raise OrderError(
                f"There is no enemy in sight to engage: name the sail to engage her "
                f"('engage the brig to starboard'); in sight: {seen}."
            )
        return str(pick["id"]), _name_of(world, pick)
    ours = lookout.ours_so_called(words, world)
    if ours:
        raise OrderError(ours)
    which, sail = lookout.meant(words, world, mark, given)
    if which:
        raise OrderError(which)  # never one of two that the words answer alike (fault 565)
    by_id = {str(i["id"]): i for i in items}
    if sail is not None:
        return str(sail.feature.modern), _name_of(world, by_id[str(sail.feature.modern)])
    named = [by_id[str(s.feature.modern)] for s in lookout.sails_named(words, world, True)]
    named = [i for i in named if str(i["id"]) in by_id]
    if not named:
        from freesail.world.ships import id_hidden

        named = [i for i in items if str(i["id"]).lower() == want and not id_hidden(str(i["id"]))]

    afloat = [i for i in named if not struck(i)]
    if afloat:
        pick = min(afloat, key=lambda i: float(i.get("estimate_m") or 0.0))
        return str(pick["id"]), _name_of(world, pick)
    if named:
        name = _name_of(world, named[0])
        raise OrderError(
            f"{name[:1].upper()}{name[1:]} has struck her colours: she is no mark for the guns."
        )
    # the lookout's own refusal (the glass's and the hail's), each stranger with her quarter,
    # her bearing and her distance, so that none is listed in the words that would name her
    raise OrderError(lookout.sail_refusal(words, float(ship.heading), world))


def names_nobody(words: str) -> bool:
    """Whether the words of an order to engage name no sail of their own: "her", or none."""
    return not words.strip() or words.lower().strip() in _HER


def her_is(ship: Any, words: str) -> bool:
    """Whether "her" is the sail that other words name, as the guns would be laid by each."""
    if names_nobody(words):
        return True
    try:
        return _mark(ship, "")[0] == _mark(ship, words)[0]
    except OrderError:
        return False


def _enemy_to_engage(world: Any, items: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The order's 'her' (the lead's last list of 2026-11-14, item 1): the nearest sail in sight
    (`items` are the lookout's, nearest first) that her captain holds an enemy (by her colours at
    war with his nation, her shot at him, the private signal or the hail: `Captain._is_enemy`, his
    judgement of the stimuli) and may fight (the one answer, `relations.MARK`: not struck, nobody's
    prize, none of his side); None with none such, for the order is then refused in words. One
    rule for the player's order and the rules captain's ("engage her", given when his own judgement
    has an enemy in range), so that no sail is chosen the rule would not choose: before it, with no
    enemy who might be fought in sight (a British merchant brig taken by the French, the only
    enemy), the order took the first sail in sight, whoever she was, and laid the guns on a British
    brig-sloop a third of a mile off."""
    from freesail.world import relations as R
    from freesail.world.signals import own_id

    captain = getattr(world, "captain", None)
    is_enemy = getattr(captain, "_is_enemy", None)
    nations = getattr(world, "nations", None)
    ports = getattr(world, "dealings", None)
    own = getattr(ports, "ship_nation", None)
    me = own_id(world)
    for i in items:
        if callable(is_enemy):
            enemy = bool(is_enemy(i))
        else:
            shown = i.get("nation")
            at_war = bool(shown and own and nations is not None)
            fired = R.has_fired(world, str(i.get("id") or ""), me)
            enemy = (at_war and nations.at_war(str(shown), str(own))) or fired
        if enemy and R.still(world, me, str(i.get("id") or ""), R.MARK, judge=captain):
            return i
    return None


def _name_of(world: Any, item: dict[str, Any]) -> str:
    lookout = getattr(world, "lookout", None)
    if lookout is not None:
        try:
            name = lookout.sail_name(f"sail:{item['id']}", "")
            if name:
                return name
        except Exception:  # noqa: BLE001
            pass
    return str(item.get("known") or "the sail")


# -- the standing intentions ---------------------------------------------------------------


def _charge_said(verb_phrase: str, said: str) -> str:
    """The words of the charge, where the order's own verb names it (package 149): 'double shot
    the guns' and 'load double' are double shot, and were read as a bare 'load', round shot."""
    if "double" not in verb_phrase.lower().replace("-", " ").split():
        return said
    rest = said.lower().strip()
    for lead in ("shot the guns", "the guns", "with"):
        rest = rest.removeprefix(lead).strip()
    if not rest or _CHARGES.get(rest) in (Charge.ROUND, Charge.DOUBLE):
        return "double"
    raise OrderError(
        f"Double shot is two round shot to a gun: say 'double shot the guns', or 'load with "
        f"{rest}' for that alone."
    )


def _charge_of(said: str) -> Charge:
    w = said.lower().strip()
    for lead in ("the guns with ", "with ", "the guns ", "them with "):
        if w.startswith(lead):
            w = w[len(lead) :]
    w = w.strip()
    if w in _CHARGES:
        return _CHARGES[w]
    raise OrderError(
        f"Load with what? Say round shot, chain, grape, double (two round shot) or a blank "
        f"cartridge; '{said}' is none of them."
    )


def _load(ship: Any, battery: Battery, said: str) -> Result:
    charge = _charge_of(said) if said else Charge.ROUND
    words = {
        Charge.ROUND: "round shot",
        Charge.CHAIN: "chain shot",
        Charge.GRAPE: "grape",
        Charge.DOUBLE: "double shot",
        Charge.BLANK: "blank cartridge",
    }[charge]
    if charge is battery.charge:
        return (
            "guns.load",
            f"The guns are loading with {words} already.",
            {"verb": "load", "level": 1, "charge": str(charge)},
        )
    battery.charge = charge
    return (
        "guns.load",
        f"Load with {words}: the guns take it from now; a gun loaded keeps its charge "
        f"until it is fired.",
        {"verb": "load", "level": 1, "charge": str(charge)},
    )


def _run_out(ship: Any, battery: Battery, out: bool) -> Result:
    if battery.run_out_wanted == out:
        state = "run out as they are loaded" if out else "kept run in"
        return (
            "guns.run_out",
            f"The guns are {state} already.",
            {"verb": "run out the guns" if out else "run in the guns", "level": 1},
        )
    battery.run_out_wanted = out
    if out:
        text = "Run out: the crews run the guns out as they are loaded."
    else:
        text = (
            "Run in: the guns are kept loaded and run in behind the ports; nothing fires "
            "until they are run out again."
        )
        for g in ship.guns.values():
            if g.kind != "swivel":
                g.run_out = False
    verb = "run out the guns" if out else "run in the guns"
    return "guns.run_out", text, {"verb": verb, "level": 1}


def _aim_of(said: str) -> Aim:
    w = said.lower().strip()
    if w in _AIMS:
        return _AIMS[w]
    if _is_mark_words(w):
        # practice and resupply: `fire at the mark` is an `aim at` synonym
        raise OrderError(
            f"Aim at what? Say her rigging, her hull, or between wind and water; '{said}' is "
            f"none of them; to fire at the mark, say 'engage the mark to starboard' and 'fire'."
        )
    raise OrderError(
        f"Aim at what? Say her rigging, her hull, or between wind and water; '{said}' is "
        f"none of them."
    )


def _aim(ship: Any, battery: Battery, said: str) -> Result:
    aim = _aim_of(said) if said else Aim.HULL
    if aim is battery.aim:
        return (
            "guns.aim",
            f"The guns are laid for {_aim_words(aim)} already.",
            {"verb": "aim at", "level": 1, "aim": str(aim)},
        )
    battery.aim = aim
    return (
        "guns.aim",
        f"Aim at {_aim_words(aim)}: the gun captains lay for it from now.",
        {"verb": "aim at", "level": 1, "aim": str(aim)},
    )


def _aim_words(aim: Aim) -> str:
    words = {
        Aim.HULL: "her hull",
        Aim.RIGGING: "her rigging",
        Aim.BETWEEN: "between wind and water",
    }
    return words[aim]


def _mode(ship: Any, battery: Battery, mode: FireMode) -> Result:
    words = {
        FireMode.AS_THEY_BEAR: "Fire as they bear: each gun as it is loaded and bears.",
        FireMode.BY_DIVISIONS: "Fire by divisions: the forward and the after guns by turns.",
        FireMode.HOLD: "Hold your fire: no gun fires but by name or at the word.",
    }[mode]
    if mode is not FireMode.HOLD and battery.target is None:
        # no mark standing (none engaged, or one given up when she changed hands: the lead's last
        # list, item 5): the doctrine stands for the mark to come, and the order is answered as
        # one to fire with no mark is (`_fire`), never as if a gun would fire
        battery.mode = mode
        battery.word = None
        return (
            "guns.mode",
            f"{words} No mark is engaged: say 'engage her to starboard' to lay the guns.",
            {"verb": "fire mode", "level": 1, "mode": str(mode), "no_mark": True},
        )
    if battery.mode is mode:
        if mode is FireMode.HOLD:
            battery.held_by_order = _order_hand(ship) or "captain"  # said, though held
        return (
            "guns.mode",
            f"The guns are {'holding their fire' if mode is FireMode.HOLD else f'firing {mode}'} "
            f"already.",
            {"verb": "fire mode", "level": 1, "mode": str(mode)},
        )
    battery.mode = mode
    battery.word = None
    # an explicit hold stands against a later engage (`_engage`); an order to fire ends it
    # (whose hold it is, by the order's actor: `_hold_binds`)
    battery.held_by_order = (_order_hand(ship) or "captain") if mode is FireMode.HOLD else ""
    return "guns.mode", words, {"verb": "fire mode", "level": 1, "mode": str(mode)}


_UP_ROLL = frozenset({"up", "uproll", "upward"})
_DOWN_ROLL = frozenset({"down", "downroll", "downward"})
_ANY_ROLL = frozenset({"any", "either", "level"})


def _roll(ship: Any, battery: Battery, phrase: str) -> Result:
    """The roll the gun captains wait for: up, down, or none (package 136, the owner's note 25:
    'fire on any roll', 'fire level' and 'fire at the level' leave it to each gun captain, as
    before any roll was said; the vocabulary's 'uproll' and 'downroll' are the up and down
    roll, where only the separate words were read)."""
    words = set(phrase.lower().replace("-", " ").split())
    up = bool(words & _UP_ROLL)
    down = bool(words & _DOWN_ROLL)
    if words & _ANY_ROLL and not up and not down:
        data = {"verb": "fire on the roll", "level": 1, "roll": None}
        if battery.roll_doctrine is None:
            return (
                "guns.roll",
                "The gun captains fire on any roll already, each as his gun bears.",
                data,
            )
        battery.roll_doctrine = None
        return (
            "guns.roll",
            "Fire on any roll: the gun captains wait for no roll, each fires as his gun bears.",
            data,
        )
    if not up and not down:
        raise OrderError(
            "Fire on which roll? Say 'fire on the up roll', 'fire on the down roll', or "
            "'fire on any roll'."
        )
    want = "up" if up else "down"
    if battery.roll_doctrine == want:
        return (
            "guns.roll",
            f"The gun captains fire on the {want}-roll already.",
            {"verb": "fire on the roll", "level": 1, "roll": want},
        )
    battery.roll_doctrine = want
    why = "for her rigging" if want == "up" else "for her hull"
    return (
        "guns.roll",
        f"Fire on the {want}-roll ({why}): the gun captains wait for it.",
        {"verb": "fire on the roll", "level": 1, "roll": want},
    )


# -- the one-shot orders -------------------------------------------------------------------


def _fire_words(ship: Any, said: str, dry: bool = False) -> dict[str, Any]:
    """What 'fire ...' names: {} for the word; {'side': ...} for a broadside by side;
    {'guns': [ids]} for a gun by number or place; {'across': True}, {'leeward': True}."""
    w = said.lower().strip()
    for lead in ("the ", "a ", "away "):
        if w.startswith(lead):
            w = w[len(lead) :]
    if not w or w in ("broadside", "all", "away", "the guns", "guns"):
        return {}
    if re.search(r"across\s+(?:her|his|the)\s+bows?", w) or w in ("warning shot", "a warning shot"):
        return {"across": True}
    if "leeward" in w or "to lee" in w or w in ("gun to leeward", "a gun to leeward"):
        return {"leeward": True}
    if "windward" in w or "weather gun" in w:
        return {"leeward": True, "windward": True}
    for name, side in (("starboard", "starboard"), ("larboard", "larboard"), ("port", "larboard")):
        if w in (
            f"{name} broadside",
            f"{name} battery",
            f"{name} guns",
            f"{name} side",
            name,
            f"{name} carronades",
        ):
            return {"side": side}
    if w in ("both broadsides", "both batteries", "both sides"):
        return {"side": "both"}
    guns = _guns_named(ship, w)
    if not guns:
        # "fire the quarterdeck", "fire the forecastle": after the word "fire" the place is its
        # guns, as "fire the lower deck" and "fire the poop" are theirs (said bare anywhere else
        # they are places of the ship and name no gun: `guns_named` is as it was)
        as_guns = _a_bare_place_as_its_guns(w)
        if as_guns:
            w = as_guns
            guns = _guns_named(ship, w)
    if guns:
        deck = _deck_said(w)
        if not deck:
            return {"guns": guns}
        return {"guns": guns, "deck": deck, "deck_side": _side_said(w)}
    on_each = _a_number_on_each_deck(ship, w)
    if on_each:
        raise OrderError(on_each)
    main_deck = _the_main_deck_of_three(ship, w)
    if main_deck:
        raise OrderError(main_deck)
    raise OrderError(
        f"Fire what? Say 'fire' for the broadside at the word, 'fire the starboard broadside', "
        f"'fire No. 3 gun{_of_her_gun_deck(ship)}', 'fire the bow chaser', 'fire the pivot gun', "
        f"'fire a shot across her bows' or 'fire a gun to leeward'; '{said}' names no gun of hers."
    )


_A_BARE_PLACE = re.compile(r"^(quarterdeck|quarter deck|quarter-deck|forecastle)(?:'s)?(\s+to)?$")


def _a_bare_place_as_its_guns(w: str) -> str:
    """The words with "guns" put after a quarterdeck or a forecastle said bare, its side kept
    ('starboard quarterdeck' gives 'starboard quarterdeck guns'), or "" where the words are not
    such a place alone. For the order `fire` only, whose object can be nothing but guns."""
    words = w.lower().replace(".", " ").split()
    sides = [x for x in words if x in ("starboard", "larboard", "port")]
    m = _A_BARE_PLACE.match(" ".join(x for x in words if x not in sides))
    if m is None:
        return ""
    return " ".join(sides + [m.group(1), "guns"])


def _numbered_by_deck(guns: dict[str, Gun]) -> bool:
    """Whether her guns are numbered by deck (package 75, B7.d: her file's armament says so)."""
    return any(g.by_deck for g in guns.values())


def _of_three_gun_decks(broadside: list[Gun]) -> bool:
    """Whether her broadside guns stand on a `middle` deck: a ship of three gun decks (package 90,
    A9), the only ships whose deck words differ."""
    return any(g.deck == "middle" for g in broadside)


def _deck_of_word(word: str, broadside: list[Gun]) -> str | None:
    """The deck a gun deck's word names on her (`_DECK_OF_WORD`), or None where it names none of
    hers: "the second deck" and "the third deck" off a ship of three gun decks, and "the main
    deck" on one (package 90, A9; the module's head); "the gun deck" her lowest deck with
    broadside guns, None with none."""
    if word == "gun":
        decks = [g.deck for g in broadside if g.deck in DECK_WORDS]
        return min(decks, key=DECK_WORDS.index) if decks else None
    three = _of_three_gun_decks(broadside)
    if (word in _THREE_DECKERS_WORDS and not three) or (word == _NOT_ON_THREE_DECKS and three):
        return None
    return _DECK_OF_WORD[word]


def _the_main_deck_of_three(ship: Any, w: str) -> str:
    """The words "the main deck" refused on a ship of three gun decks, naming the gun decks she
    carries guns on (package 90, A9; the lead's ruling 7 of 2026-11-18): on the three-decker,
    'She has three gun decks, the lower deck, the middle deck and the upper deck, and 'the main
    deck' names none of them: name the deck, as 'fire the middle deck' (or 'the second deck';
    'the third deck' is the upper).' A file with guns on a middle deck and not on all three is told
    what it gives (the lead's reader, nudge 94; old: 'She has three gun decks' and the decks with
    guns alone, untrue, and a stray comma before 'and' with one): 'She has guns on two gun decks,
    the middle deck and the upper deck, and 'the main deck' names neither of them: ...', or on one
    gun deck, 'and 'the main deck' does not name it', the third deck's word given only where she
    has guns on her upper deck. Empty where the words do not name the main deck, or she is no ship
    of three gun decks."""
    guns: dict[str, Gun] = getattr(ship, "guns", {}) or {}
    broadside = [g for g in guns.values() if g.place == "broadside"]
    if not _of_three_gun_decks(broadside):
        return ""
    words = [x for x in w.lower().replace(".", " ").split() if x not in ("starboard", "larboard")]
    if not re.search(r"\bmain(?:\s+|-)deck", " ".join(x for x in words if x != "port")):
        return ""
    decks = [d for d in ("lower", "middle", "upper") if any(g.deck == d for g in broadside)]
    said = _and([DECK_SAID[d] for d in decks])
    if len(decks) == 3:
        head = f"She has three gun decks, {said}, and 'the main deck' names none of them"
    elif len(decks) == 2:
        head = f"She has guns on two gun decks, {said}, and 'the main deck' names neither of them"
    else:
        head = f"She has guns on one gun deck, {said}, and 'the main deck' does not name it"
    third = "; 'the third deck' is the upper" if "upper" in decks else ""
    return f"{head}: name the deck, as 'fire the middle deck' (or 'the second deck'{third})."


def _of_her_gun_deck(ship: Any) -> str:
    """' of the lower deck' after a number in a refusal's example on a ship numbered by deck
    (package 75, B7.d), her lowest deck with broadside guns, else ''."""
    guns: dict[str, Gun] = getattr(ship, "guns", {}) or {}
    if not _numbered_by_deck(guns):
        return ""
    decks = [g.deck for g in guns.values() if g.place == "broadside" and g.deck in DECK_WORDS]
    return f" of {DECK_SAID[min(decks, key=DECK_WORDS.index)]}" if decks else ""


def _a_number_on_each_deck(ship: Any, w: str) -> str:
    """A bare number refused in words on a ship numbered by deck (package 75, B7.d; Bel-D §5.2
    item 6): 'She has a No. 3 starboard gun on the lower deck, the upper deck and the
    quarterdeck: name the deck, as 'fire No. 3 starboard gun of the lower deck'.' Empty where
    the words are no bare number, her guns are numbered on across her decks, or no deck of hers
    has the number (the words then name no gun of hers, as before)."""
    guns: dict[str, Gun] = getattr(ship, "guns", {}) or {}
    if not _numbered_by_deck(guns):
        return ""
    words = [str(_WORD_NUMBERS.get(x, x)) for x in w.replace(".", " ").split()]
    side = _side_said(w)
    m = _GUN_NUMBER.match(" ".join(x for x in words if x not in ("starboard", "larboard", "port")))
    if m is None:
        return ""
    n = int(m.group(1))
    decks = {
        g.deck
        for g in guns.values()
        if g.place == "broadside"
        and g.number == n
        and g.deck in DECK_WORDS
        and (side is None or g.side == side)
    }
    if not decks:
        return ""
    said = [DECK_SAID[d] for d in sorted(decks, key=DECK_WORDS.index)]
    gun = f"No. {n} {side + ' ' if side else ''}gun"
    return f"She has a {gun} on {_and(said)}: name the deck, as 'fire {gun} of {said[0]}'."


def guns_named(ship: Any, words: str) -> list[str]:
    """The guns the words name ('No. 3 starboard gun', 'the bow chaser', 'the swivels'),
    by id; empty when none (the director's `aboard:` slot and `say as` read it too)."""
    w = " ".join(str(words).lower().split())
    for lead in ("the ", "a "):
        if w.startswith(lead):
            w = w[len(lead) :]
    return _guns_named(ship, w)


def _side_said(w: str) -> str | None:
    """The side the words say ('starboard', 'larboard' for either name), or None."""
    words = w.lower().replace(".", " ").split()
    side = next((x for x in words if x in ("starboard", "larboard", "port")), None)
    return "larboard" if side == "port" else side


def _deck_said(w: str) -> str | None:
    """The words of a deck's guns named ('the starboard lower-deck guns', 'the poop carronades')
    for the reply, or None where the words name no deck (package 75, B7.b)."""
    words = w.lower().replace(".", " ").split()
    side = next((x for x in words if x in ("starboard", "larboard", "port")), None)
    rest = " ".join(x for x in words if x not in ("starboard", "larboard", "port"))
    m = _DECK_NAMED.match(rest)
    if m is None:
        return None
    side_words = f"{'larboard' if side == 'port' else side} " if side else ""
    what = m.group("what") or m.group("what_p") or m.group("what_q") or ""
    guns = "carronades" if what.startswith("carronade") else "guns"
    if m.group("gun_deck"):
        return f"the {side_words}{m.group('gun_deck')}-deck {guns}"
    if m.group("place"):
        return f"the {side_words}{_DECK_OF_WORD[m.group('place')]} {guns}"
    return f"the {side_words}poop {guns}"


def _guns_of_a_deck(guns: dict[str, Gun], w2: str, side: str | None) -> list[str] | None:
    """The broadside guns of the deck the words name, its carronades alone where they are said
    (package 75, B7.b; the module's head), on the side if one was said; None where the words
    name no deck, and [] where the deck carries no gun of hers, or the word names no deck of hers
    (`_deck_of_word`: package 90, A9)."""
    m = _DECK_NAMED.match(w2)
    if m is None:
        return None
    broadside = [g for g in guns.values() if g.place == "broadside"]
    if m.group("gun_deck"):
        deck = _deck_of_word(m.group("gun_deck"), broadside)
        if deck is None:
            return []
    elif m.group("place"):
        deck = _DECK_OF_WORD[m.group("place")]
    else:
        deck = "roundhouse"
    what = m.group("what") or m.group("what_p") or m.group("what_q") or ""
    only = "carronade" if what.startswith("carronade") else None
    return [
        g.id
        for g in broadside
        if g.deck == deck and (side is None or g.side == side) and (only is None or g.kind == only)
    ]


def _number_on_a_deck(guns: dict[str, Gun], w2: str, side: str | None) -> list[str] | None:
    """The broadside guns of the number on the deck the words name ('No. 3 gun of the lower deck',
    'the lower deck's No. 3', 'No. 2 on the poop'; package 75, B7.d, on a ship numbered by deck),
    on the side if one was said; None where the words say no number with a deck, and [] where
    that deck has no such number of hers, or the word names no deck of hers (`_deck_of_word`:
    package 90, A9)."""
    m = _NUMBER_OF_A_DECK.match(w2) or _A_DECKS_NUMBER.match(w2)
    if m is None:
        return None
    broadside = [g for g in guns.values() if g.place == "broadside"]
    said = m.group("deck")
    gun_deck = _A_GUN_DECK.match(said)
    if gun_deck is None:
        deck = _DECK_OF_WORD[said]
    else:
        deck = _deck_of_word(gun_deck.group(1), broadside)
        if deck is None:
            return []
    n = int(m.group("n"))
    return [
        g.id
        for g in broadside
        if g.deck == deck and g.number == n and (side is None or g.side == side)
    ]


def _guns_named(ship: Any, w: str) -> list[str]:
    guns: dict[str, Gun] = getattr(ship, "guns", {}) or {}
    words = w.replace(".", " ").split()
    words = [str(_WORD_NUMBERS.get(x, x)) for x in words]
    w2 = " ".join(words)
    side = None
    for name, s in (("starboard", "starboard"), ("larboard", "larboard"), ("port", "larboard")):
        if name in words:
            side = s
            w2 = " ".join(x for x in words if x != name)
    numbered_by_deck = _numbered_by_deck(guns)
    if numbered_by_deck:
        on_a_deck = _number_on_a_deck(guns, w2, side)
        if on_a_deck is not None:
            return on_a_deck
    of_a_deck = _guns_of_a_deck(guns, w2, side)
    if of_a_deck is not None:
        return of_a_deck
    m = _GUN_NUMBER.match(w2)
    if m:
        if numbered_by_deck:
            # a No. 3 on each deck (package 75, B7.d): a bare number names none of them, and
            # 'fire' says so (`_a_number_on_each_deck`)
            return []
        n = int(m.group(1))
        out = [
            g.id
            for g in guns.values()
            if g.place == "broadside" and g.number == n and (side is None or g.side == side)
        ]
        return out
    place = None
    # PROVISIONAL (2026-10-25): the pivot gun, the long Tom
    if "pivot" in words or w2 in ("long tom", "tom"):
        return [g.id for g in guns.values() if g.place == "pivot"][:1]
    if "bow" in words or "chaser" in words and "stern" not in words:
        place = "bow"
    if "stern" in words:
        place = "stern"
    if "swivel" in words or "swivels" in words:
        place = "rail"
    if place is not None:
        out = [g.id for g in guns.values() if g.place == place and (side is None or g.side == side)]
        if "chasers" not in words and "swivels" not in words and len(out) > 1 and side is None:
            out = out[:1]  # 'the bow chaser': the first of the pair
        return out
    return []


def _fire_a_deck(ship: Any, battery: Battery, what: dict[str, Any], data: dict[str, Any]) -> Result:
    """A deck's guns fired by name (package 75, B7.b; the module's head), each once as it is
    ready, the reply naming the deck. A deck is a broadside of it, so the dumb show refuses it as
    it refuses the broadside at the word (a gun by name still fires); a deck said without a side
    is the engaged side's, as 'fire' alone is, and is refused with no side engaged; the guns
    behind ports the sea has shut are left out and said once, and a deck all behind them is
    refused in the broadside's words (the review's mends, 2026-11-10)."""
    if battery.exercise:
        raise OrderError(
            "The battery is exercising in dumb show: no deck is fired at the word; say "
            "'cease exercising' first."
        )
    guns, words = list(what["guns"]), what["deck"]
    if what.get("deck_side") is None and len({ship.guns[g].side for g in guns}) > 1:
        side = battery.engaged
        if side is None:
            example = words.replace("the ", "the starboard ", 1)
            raise OrderError(
                f"Fire {words} of which side? No side is engaged: say 'fire {example}', or "
                f"'engage her to starboard' first."
            )
        if side != "both":
            guns = [g for g in guns if ship.guns[g].side == side]
            words = words.replace("the ", f"the {side} ", 1)
    shut = [g for g in guns if g in battery._shut]
    guns = [g for g in guns if g not in battery._shut]
    if not guns:
        raise OrderError(f"{_cap(words)}' ports are shut; the sea is at their sills.")
    for gid in guns:
        if gid not in battery.single:
            battery.serve_by_name(gid)
            battery.single.append(gid)
    data["guns"] = guns
    n = len(guns)
    many = f"{number_words(n)} gun{'s' if n != 1 else ''}"
    text = f"{_cap(words)} to fire each as soon as it is ready, {many}"
    if shut:
        k = len(shut)
        text += f"; {number_words(k)} {'is' if k == 1 else 'are'} behind ports the sea has shut"
    return "guns.fire", text + ".", data


def _of_the_side_meant(ship: Any, battery: Battery, guns: list[str]) -> list[str]:
    """A number names the pair (the ships session's find of 2026-11-10: 'fire No. 1 gun'
    fired the larboard No. 1 too, away from a starboard mark, the named guns firing with no
    check of what bears): broadside guns named with no side are the guns of the side
    engaged, else of the side the mark is on; said with a side they are that side's (the
    words chose already); with no side engaged and no mark, the pair as before."""
    named = [ship.guns[g] for g in guns]
    if any(g.place != "broadside" for g in named) or len({g.side for g in named}) < 2:
        return guns
    side = battery.engaged if battery.engaged in ("starboard", "larboard") else None
    relative = battery.target_relative_rad
    if side is None and battery.engaged is None and battery.target and relative is not None:
        side = "starboard" if relative >= 0.0 else "larboard"
    if side is None:
        return guns
    return [g.id for g in named if g.side == side]


def _fire(ship: Any, battery: Battery, said: str) -> Result:
    what = _fire_words(ship, said)
    data: dict[str, Any] = {"verb": "fire", "level": 1}
    if what.get("across") or what.get("leeward"):
        # a single gun, the shot to strike nothing: the chaser that bears, else the first
        # gun loaded on the engaged or the lee side
        gun = _a_gun_for_a_signal(
            ship, battery, lee=bool(what.get("leeward")), windward=bool(what.get("windward"))
        )
        battery.serve_by_name(gun.id)
        battery.single.append(gun.id)
        battery.across_bows = bool(what.get("across"))
        if what.get("across"):
            text = f"A shot across her bows: {gun.name} fires as soon as it is ready."
        elif what.get("windward"):
            text = (
                f"A gun to windward: {gun.name} fires as soon as it is ready "
                f"(the signal of defiance)."
            )
        else:
            text = (
                f"A gun to leeward: {gun.name} fires as soon as it is ready (the signal of amity)."
            )
        data.update({"gun": gun.id, "across_bows": bool(what.get("across"))})
        return "guns.fire", text, data
    if what.get("deck"):
        return _fire_a_deck(ship, battery, what, data)
    if what.get("guns"):
        names = []
        guns = _of_the_side_meant(ship, battery, list(what["guns"]))
        for gid in guns:
            if gid not in battery.single:
                battery.serve_by_name(gid)
                battery.single.append(gid)
            names.append(ship.guns[gid].name)
        data["guns"] = guns
        return "guns.fire", f"{_cap(_and(names))} to fire as soon as ready.", data
    if battery.exercise:
        # practice and resupply: the dumb show fires no gun at the word; a gun by name and
        # the gun to leeward fire as they did
        raise OrderError(
            "The battery is exercising in dumb show: no gun is fired at the word; say "
            "'cease exercising' first."
        )
    side = what.get("side") or battery.engaged
    if side is None:
        raise OrderError(
            "Fire which broadside? No side is engaged: say 'engage her to starboard' first, "
            "or 'fire the starboard broadside'."
        )
    if battery.target is None:
        raise OrderError("Fire at what? No mark is engaged: say 'engage her to starboard' first.")
    battery.word = side
    ready = [
        g
        for g in ship.guns.values()
        if battery.ready(g) and (side == "both" or g.side == side or g.place != "broadside")
    ]
    data.update({"side": side, "ready": len(ready)})
    which = "both broadsides" if side == "both" else f"the {side} broadside"
    if not ready:
        return (
            "guns.fire",
            f"Fire {which}: no gun of it is loaded and run out yet; the word stands until "
            f"one bears.",
            data,
        )
    if len(ready) == 1:
        # one gun is no broadside to go together (package 75, the lead's ruling (13)(iii) of
        # 2026-11-09, found on the bilander's armed fit: "1 guns ready")
        return "guns.fire", f"Fire {which}: 1 gun ready to go as it bears.", data
    return "guns.fire", f"Fire {which}: {len(ready)} guns ready to go together as they bear.", data


def _a_gun_for_a_signal(ship: Any, battery: Battery, lee: bool, windward: bool) -> Gun:
    guns = [g for g in ship.guns.values() if g.serves and g.cast_loose]
    if not guns:
        guns = [g for g in ship.guns.values() if g.serves]
    if not guns:
        raise OrderError("She has no gun that can be fired.")
    heel = float(getattr(ship.dyn, "heel", 0.0))
    lee_side = "starboard" if heel > 0.0 else "larboard"
    if windward:
        lee_side = "larboard" if lee_side == "starboard" else "starboard"
    chasers = [g for g in guns if g.place in ("bow", "stern")]
    if chasers and not lee:
        return chasers[0]
    on_side = [g for g in guns if g.side == lee_side] if lee else guns
    pool = on_side or guns
    loaded = [g for g in pool if battery.ready(g)]
    return (loaded or pool)[0]


def _priority(ship: Any, quarters: Any, verb: str) -> Result:
    """The fighting book's priority (spec M7 §8a): under `sail before guns` sail work short
    of hands takes them from the guns by the bill; under `guns before sail` nothing is lent
    and the sail work waits or goes short with the trimmers alone."""
    if quarters.priority == verb:
        return (
            "guns.priority",
            f"The bill stands at {verb} already.",
            {"verb": verb, "level": 1, "priority": verb},
        )
    quarters.priority = verb
    words = (
        "the sail work takes its hands from the guns as it needs them, and the guns go short"
        if verb == "sail before guns"
        else "the guns keep their crews, and sail work has the trimmers alone"
    )
    return (
        "guns.priority",
        f"{verb.capitalize()}: {words}.",
        {"verb": verb, "level": 1, "priority": verb},
    )


def _cease(ship: Any, battery: Battery) -> Result:
    was = battery.mode
    battery.mode = FireMode.HOLD
    # an explicit order about firing (see `_engage`), kept with whose order it was
    battery.held_by_order = _order_hand(ship) or "captain"
    battery.word = None
    battery.single = []
    battery.across_bows = False
    if was is FireMode.HOLD:
        return (
            "guns.cease",
            "The guns are silent already.",
            {"verb": "cease firing", "level": 1},
        )
    return (
        "guns.cease",
        "Cease firing: the guns are loaded and run out and no gun fires but at the word.",
        {"verb": "cease firing", "level": 1},
    )


def _is_the_hidden_mark(ship: Any, battery: Battery, said: str) -> bool:
    """Whether the words are the mark's own ('the brig' of 'a merchant brig'), she being out of
    sight, where no search of the sails in sight finds her."""
    from freesail.combat.action import target_of

    world = world_of(ship)
    if world is None or target_of(world, battery.target) is not None:
        return False
    key = said.lower().strip().removeprefix("from ").removeprefix("the ").strip()
    called = battery.target_words.lower()
    return bool(key) and bool(re.search(rf"(?<![\w-]){re.escape(key)}(?![\w-])", called))


def _disengage(ship: Any, battery: Battery, said: str) -> Result:
    """`disengage` (the owner, 2 January 2027: "clear whatever is engaged"): `cease firing` keeps
    the mark, and a later "fire as they bear" went back to her. Nobody is the mark after it, no
    side of the guns is the engaged one, and the fire is held; whether a later `engage` opens is
    as it would have been (`held_by_order` is not touched). Her helm, her sails and her guns are
    as they stand."""
    from freesail.combat.action import give_up_the_mark

    data: dict[str, Any] = {"verb": "disengage", "level": 1, "target": battery.target}
    was = battery.target is not None
    her = re.sub(r"^an? ", "the ", battery.target_words or "her")
    if was and not names_nobody(said) and not _names_the_cask(ship, said):
        # another ship named is not the one engaged: nothing is broken off by a mistake. The words
        # are read and not obeyed (`given`): a friend engaged in error is the one to be let go
        try:
            other = _mark(ship, said, given=False)[0]
        except OrderError:  # several, or a friend, or nobody in sight
            other = None
        if other != battery.target and not _is_the_hidden_mark(ship, battery, said):
            raise OrderError(f"She is engaged with {her}: say 'disengage' to leave off with her.")
    guns, arms = give_up_the_mark(ship, battery)
    battery.engaged = None
    battery.single = []
    battery.across_bows = False
    held = " and ".join(w for w, on in (("the guns", guns), ("the small arms", arms)) if on)
    if was:
        then = (
            f"{held} hold their fire, and have no mark now" if held else "the guns have no mark now"
        )
        text = f"Disengage from {her}: {then}."
    else:
        text = f"Nothing is engaged; {held} hold their fire." if held else "Nothing is engaged."
    return "guns.disengage", text, data | {"guns": guns, "small_arms": arms}


def _strike(ship: Any, battery: Battery, said: str) -> Result:
    if said and not any(w in said for w in ("colour", "flag", "ensign")):
        raise OrderError(
            f"Strike what? 'Strike the colours' hauls down the ensign; the topmasts are "
            f"'strike the topmasts'; '{said}' is neither."
        )
    if ship.extra.get("struck"):
        return (
            "action.struck",
            "The colours are struck already.",
            {"verb": "strike the colours", "level": 1},
        )
    world = world_of(ship)
    from freesail.combat.action import strike
    from freesail.combat.small_arms import Musketry

    m = ship.extra.get("musketry")
    arms = isinstance(m, Musketry) and (
        m.mode != "hold" or (m.served and m.small_arms_mode != "hold")
    )
    if world is not None:
        strike(world, by_rule=False, words="by the captain's order")
    else:
        ship.extra["struck"] = True
        from freesail.world.signals import locker_of, set_colours

        set_colours(locker_of(ship).colours, None, "struck", "", 0)
        battery.mode = FireMode.HOLD
        if isinstance(m, Musketry):
            m.mode = "hold"
            m.small_arms_mode = "hold"
    enemy = battery.target_words or "the enemy"
    text = (
        f"The colours are struck: the ensign comes down and the guns "
        f"{'and the small arms ' if arms else ''}fall silent; she lies to "
        f"for {enemy}. What follows (the prize crew, the prisoners, the captive's channel) is "
        f"not in this game yet."
    )
    return "action.struck", text, {"verb": "strike the colours", "level": 1, "by_rule": False}


# -- practice at the great guns (practice and resupply, between packages 72 and 73) --------

# A notional mark's words, read before the side's: 'a mark four cables on the starboard
# beam', 'the notional mark 2 cables off the larboard quarter'.
_NOTIONAL = re.compile(
    r"^(?:a|the)\s+(?:notional\s+)?mark\s+(.+?)\s+cables?\s+(?:on|off|broad on)\s+the\s+"
    r"(starboard|larboard|port)\s+(bow|beam|quarter)$"
)
# Where a notional mark lies from her head (judgement): four points on the bow, eight on
# the beam, twelve on the quarter.
_NOTIONAL_DEG = {"bow": 45.0, "beam": 90.0, "quarter": 135.0}
# The words that name the mark for practice (`aim at`'s refusal, and the cask's engage).
_MARK_WORDS = frozenset({"mark", "the mark", "a mark", "cask", "the cask", "the target", "target"})
_CASK_ONLY = frozenset({"cask", "the cask", "a cask"})
_MARK_OR_CASK = frozenset({"mark", "the mark", "target", "the target"})
# The words a heave may be given with beside its side.
_HEAVE_FILLER = frozenset(
    {"from", "the", "over", "off", "quarter", "side", "for", "a", "mark", "to", "on", "of"}
)
# The words an exercise may be given with beside its side.
_EXERCISE_FILLER = frozenset(
    {"the", "guns", "great", "battery", "batteries", "side", "sides", "to", "on", "in"}
    | {"dumb", "show", "at", "a", "both", "starboard", "larboard", "port"}
)
_FIRE_WORDS = {
    FireMode.AS_THEY_BEAR: "the guns to fire as they bear",
    FireMode.BY_DIVISIONS: "the guns to fire by divisions",
    FireMode.AT_THE_WORD: "the guns to fire at the word",
    FireMode.HOLD: "the guns holding their fire",
}
# The notional mark the refusals suggest is laid on the beam at four cables, or at the
# whole cables her longest random shot reaches when that is less (`_example`).
EXAMPLE_CABLES = 4


def _is_mark_words(w: str) -> bool:
    return w in _MARK_WORDS or w.startswith(("the mark ", "a mark "))


def _names_the_cask(ship: Any, words: str) -> bool:
    """'the cask' always names the cask; 'the mark' and 'the target' only while one is in
    the water, and a sail otherwise (decision 22: a rules captain's 'her' never picks a
    cask)."""
    w = " ".join(words.lower().split())
    if w in _CASK_ONLY:
        return True
    return w in _MARK_OR_CASK and marks.cask_in_water(ship) is not None


def _cables_words(n: float) -> str:
    """'four cables', 'one cable', 'two and a half cables', '2.3 cables'."""
    whole = int(n)
    if abs(n - whole) < 1e-9:
        return f"{number_words(whole)} cable{'' if whole == 1 else 's'}"
    if abs(n - whole - 0.5) < 1e-9 and whole >= 1:
        return f"{number_words(whole)} and a half cables"
    return f"{n:g} cables"


def _kinds_of(ship: Any, guns: list[Gun] | None = None) -> dict[str, float]:
    """Her guns' kinds in the deck's words, plural, with each one's random shot in metres,
    the longest first: of all her guns, or of `guns`."""
    reach: dict[str, float] = {}
    every = getattr(ship, "guns", {}).values() if guns is None else guns
    for g in every:
        words = f"{g.kind_words}s"
        if words not in reach:
            reach[words] = S.ballistics_of(g.kind, g.pounder).random_m
    return dict(sorted(reach.items(), key=lambda kv: -kv[1]))


def _example(ship: Any, side: str = "starboard") -> str:
    """The notional mark the refusals suggest: on the beam, where the broadside bears, at
    four cables, or at the whole cables her longest random shot reaches when that is less
    (the King's cutter's 12-pounder carronades throw 3.95 cables: three), and never nearer
    than the cable a mark is laid at."""
    reach = _kinds_of(ship)
    longest = max(reach.values(), default=EXAMPLE_CABLES * units.CABLE)
    n = max(1, min(EXAMPLE_CABLES, int(longest / units.CABLE + 1e-9)))
    return f"engage a mark {_cables_words(float(n))} on the {side} beam"


def _guns_bearing(ship: Any, relative_deg: float) -> list[Gun]:
    """Her guns that can bear on a notional mark at this bearing from her head, which it
    keeps as she turns: each gun by its arc (`Battery.bears`), and a pivot gun by its arc
    over either side alone, being trained round to the mark (`Battery._train_pivots`)."""
    battery = (getattr(ship, "extra", None) or {}).get("battery")
    if not isinstance(battery, Battery):
        battery = Battery(ship)  # a stand-in kept nowhere: the arcs are the guns' own
    rad = math.radians(relative_deg)
    bearing = []
    for g in getattr(ship, "guns", {}).values():
        if g.place == "pivot":
            lo, hi = pivot_arc(g)
            if lo <= abs(relative_deg) <= hi:
                bearing.append(g)
        elif battery.bears(g, rad):
            bearing.append(g)
    return bearing


def _notional_of(ship: Any, said: str) -> tuple[float, float, str, str, list[str]] | None:
    """A notional mark's words read: (degrees from her head, starboard positive; the range
    in metres; the side; the mark's words; her guns' kinds that do not carry so far), or
    None when the words are not a notional mark's. The mark keeps its bearing from her
    head, so some gun must bear on it there (no broadside gun bears on the bow or the
    quarter, nor a chaser; a swivel or a pivot may). The range runs from a cable to the
    longest random shot of the guns that bear (`Battery._fire` fires no gun beyond its
    own)."""
    m = _NOTIONAL.match(" ".join(said.lower().split()))
    if m is None:
        return None
    n, rest = numbers.number_in(m.group(1))
    if n is None or rest.strip():
        raise OrderError(
            f"A mark how many cables off? Say '{_example(ship)}'; '{m.group(1)}' is no "
            f"number of cables."
        )
    side = "starboard" if m.group(2) == "starboard" else "larboard"
    point = m.group(3)
    relative = _NOTIONAL_DEG[point] * (1.0 if side == "starboard" else -1.0)
    range_m = float(n) * units.CABLE
    cables = _cables_words(float(n))
    every = _kinds_of(ship)
    if not every:
        raise OrderError("She carries no guns.")
    bearing = _guns_bearing(ship, relative)
    if not bearing:
        # practice and resupply (from the review): a mark no gun can ever bear on is
        # refused, since no shot would be fired at it (the words are judgement)
        beam = f"engage a mark {cables} on the {side} beam"
        within = units.CABLE - 1e-6 <= range_m <= max(every.values()) + 1e-6
        raise OrderError(
            f"No gun of hers bears on the {side} {point}, and a notional mark keeps its "
            f"bearing from her head as she turns: say '{beam if within else _example(ship, side)}'."
        )
    if range_m < units.CABLE - 1e-6:
        raise OrderError(
            f"A notional mark is laid no nearer than a cable: say 'engage a mark one cable on "
            f"the {side} {point}' or further off."
        )
    reach = _kinds_of(ship, bearing)
    longest_words, longest = next(iter(reach.items()))
    if range_m > longest + 1e-6:
        said_cables = longest / units.CABLE
        figure = f"{said_cables:.1f}"
        if round(said_cables, 1) >= float(n):
            figure = f"{said_cables:.2f}"  # 3.95 is not "4.0" against four cables asked
        # her longest gun names itself; a shorter one is named as the longest that bears
        that = "" if longest_words == next(iter(every)) else f" that bears on the {side} {point}"
        raise OrderError(
            f"No gun of hers{that} carries {cables}: her {longest_words}' random shot is "
            f"{figure} cables."
        )
    short = [words for words, r in reach.items() if r < range_m]
    words = f"the mark {cables} on the {side} {point}"
    return relative, range_m, side, words, short


def _engage_notional(
    ship: Any, battery: Battery, notional: tuple[float, float, str, str, list[str]]
) -> Result:
    relative, range_m, side, words, short = notional
    world = world_of(ship)
    marks.lay_notional(world if world is not None else _ShipAlone(ship), relative, range_m, words)
    cables = words.removeprefix("the mark ").split(" on the ")[0]
    extra = f"; her {_and(short)} do not carry {cables}" if short else ""
    return _engage_mark(ship, battery, marks.NOTIONAL_ID, words, side, extra, say_side=False)


class _ShipAlone:
    """A ship with no World, for `marks.lay_notional` (which reads `world.ship` alone)."""

    def __init__(self, ship: Any) -> None:
        self.ship = ship


def _engage_cask(ship: Any, battery: Battery, side: str | None) -> Result:
    p = marks.practice_of(ship)
    cask = p.cask if p is not None else None
    if cask is not None and cask.gone == "struck":
        raise OrderError("The mark is knocked to pieces: heave another cask overboard for a mark.")
    if cask is None or cask.gone:
        raise OrderError(
            "There is no cask in the water: say 'heave a cask overboard' first, or "
            f"'{_example(ship)}'."
        )
    world = world_of(ship)
    if world is None or not marks.cask_in_sight(world, cask):
        raise OrderError("The mark is not in sight from the masthead.")
    if side is None and battery.engaged is None:
        raise OrderError(
            "Engage the cask to which side? Say 'engage the cask to starboard' or 'to "
            "larboard', or 'on both sides'."
        )
    return _engage_mark(ship, battery, cask.id, "the cask", side, "")


def _engage_mark(
    ship: Any,
    battery: Battery,
    target_id: str,
    words: str,
    side: str | None,
    extra: str,
    say_side: bool = True,
) -> Result:
    """The battery laid for a mark: the mark and the side, the guns to fire as they bear
    when they were holding, and the dumb show over; the answer says the battery's state."""
    exercising = battery.exercise is not None
    already = (
        battery.target == target_id
        and battery.target_words == words
        and (side is None or side == battery.engaged)
        and battery.mode is not FireMode.HOLD
        and not exercising
    )
    battery.target = target_id
    battery.target_words = words
    if side is not None:
        battery.engaged = side
    if battery.mode is FireMode.HOLD:
        battery.mode = FireMode.AS_THEY_BEAR
    if exercising:
        battery.end_exercise()
    engaged = battery.engaged or "both"
    data = {
        "verb": "engage",
        "level": 1,
        "target": target_id,
        "side": engaged,
        "mark": "notional" if target_id == marks.NOTIONAL_ID else "cask",
    }
    where = "on both sides" if engaged == "both" else f"to {engaged}"
    if already:
        return "guns.engage", f"She is engaging {words} {where} already.", data
    battery_words = "both batteries" if engaged == "both" else f"the {engaged} battery"
    parts = [battery_words, _FIRE_WORDS[battery.mode]]
    if exercising:
        parts.append("the exercise over")
    head = f"Engage {words} {where}" if say_side else f"Engage {words}"
    return "guns.engage", f"{head}: " + ", ".join(parts) + extra + ".", data


def _exercise_side(phrase: str, said: str, strict: bool = False) -> str | None:
    """The side the exercise names in its verb's words and after them: 'starboard',
    'larboard', 'both', or None for none said. `strict` (a standing order read whole)
    refuses words that are neither a side nor the dumb show's."""
    words = f"{phrase} {said}".lower().replace(",", " ").split()
    side = None
    if "both" in words:
        side = "both"
    elif "starboard" in words:
        side = "starboard"
    elif "larboard" in words or "port" in words:
        side = "larboard"
    if strict and said:
        if any(w not in _EXERCISE_FILLER for w in said.lower().replace(",", " ").split()):
            raise OrderError(
                "Exercise which guns? Say 'exercise the guns', 'exercise the starboard "
                f"battery' or 'exercise both batteries'; '{said}' is none of them."
            )
    return side


def _exercise(ship: Any, battery: Battery, phrase: str, said: str) -> Result:
    """The guns exercised in dumb show (`Battery.begin_exercise`): allowed at quarters
    before the guns are cast loose, so that the cycle begins empty (decision 21); never
    while a sail is engaged."""
    if battery.target and not marks.is_mark(battery.target):
        raise OrderError(
            f"She is engaged with {battery.target_words or 'the enemy'}; the guns are not "
            f"exercised in dumb show while an enemy is engaged."
        )
    side = _exercise_side(phrase, said) or battery.engaged or "both"
    which = "both batteries" if side == "both" else f"the {side} battery"
    data: dict[str, Any] = {"verb": "exercise the guns", "level": 1, "side": side}
    if battery.exercise == side:
        verb = "are" if side == "both" else "is"
        return "guns.exercise", f"{_cap(which)} {verb} exercising in dumb show already.", data
    loaded = list(battery.begin_exercise(side) or [])
    text = (
        f"Exercise {which} in dumb show: the guns served without powder, and no shot leaves "
        "the ship"
    )
    if len(loaded) == 1:
        text += "; the one gun loaded keeps its charge and is run out and pointed only"
    elif loaded:
        text += (
            f"; the {len(loaded)} guns loaded keep their charges and are run out and pointed only"
        )
    text += "."
    if not any(g.cast_loose for g in ship.guns.values() if g.serves):
        text += " The guns are not yet cast loose: say 'cast loose the guns'."
    data["loaded"] = loaded
    return "guns.exercise", text, data


def _cease_exercise(ship: Any, battery: Battery) -> Result:
    data = {"verb": "cease exercising", "level": 1}
    if not battery.exercise:
        return "guns.exercise", "The guns are not being exercised.", data
    battery.end_exercise()
    return (
        "guns.exercise",
        "Cease exercising: the dumb show is over; the empty guns are left run in and "
        "unprimed, and a loaded gun keeps its charge.",
        data,
    )


def _heave_side(ship: Any, said: str) -> str:
    """The quarter the cask goes over from: the one named, else the lee one by her heel
    (positive to starboard), as the log is hove from the lee quarter."""
    heel = float(getattr(getattr(ship, "dyn", None), "heel", 0.0) or 0.0)
    lee = "starboard" if heel > 0.0 else "larboard"
    weather = "larboard" if lee == "starboard" else "starboard"
    words = said.lower().replace(",", " ").split()
    for w in words:
        if w == "starboard":
            return "starboard"
        if w in ("larboard", "port"):
            return "larboard"
        if w in ("lee", "leeward"):
            return lee
        if w in ("weather", "windward"):
            return weather
    if any(w not in _HEAVE_FILLER for w in words):
        raise OrderError(
            "Heave it over from which quarter? Say 'heave a cask overboard from the starboard "
            "quarter', or name none for the lee quarter."
        )
    return lee


def _heave(ship: Any, battery: Battery, said: str) -> Result:
    """`heave a cask overboard`: two hands at the quarter for a minute (`heave_mark`, the
    runner's, holding nothing of the ship's), the cask still in the water given up. Refused
    with no chart (nothing could see it) and by night (the masthead would not)."""
    world = world_of(ship)
    if (
        world is None
        or getattr(world, "lookout", None) is None
        or getattr(world, "position", None) is None
    ):
        raise OrderError(
            "The ship sails alone, with no chart: a cask over the side could not be seen. "
            f"Say '{_example(ship)}'."
        )
    if str(world.daylight) == "night":
        raise OrderError(
            "It is dark: a cask over the side would not be seen from the masthead; a "
            f"notional mark serves by night ('{_example(ship)}')."
        )
    side = _heave_side(ship, said)
    data = {"verb": "heave a cask overboard", "level": 1, "side": side}
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    if runner is None or not hasattr(runner, "instances"):
        marks.drop_cask(world, side)
        return (
            "evolution.started",
            f"The mark is over the side from the {side} quarter, an empty cask with a flag on "
            "a staff.",
            data,
        )
    line = runner.start(ship, "heave_mark", "her", {"side": side})
    marks.abandon(world, battery)
    return "evolution.started", line, data


def _levels(ship: Any, mag: Any) -> dict[tuple[str, float], int]:
    """The fit's filled allowance by kind and calibre: the magazine's own (`level`), else
    the fit's (`fit_levels`)."""
    level = getattr(mag, "level", None)
    if isinstance(level, dict) and level:
        return {(str(k[0]), float(k[1])): int(n) for k, n in level.items()}
    return fit_levels(getattr(ship, "fit_spec", None))


def _kind_words(ship: Any, kind: str, pounder: float) -> str:
    """'12-pounder carronades', 'long 18-pounders', 'long 12-pounder' for the one gun: the
    guns of a kind and calibre, counted on her deck (`parts.gun_words`; the review's
    finding: the privateer's one pivot gun was 'the long 12-pounders'), more where she
    carries none."""
    n = sum(
        1
        for g in getattr(ship, "guns", {}).values()
        if g.kind == kind and float(g.pounder) == float(pounder)
    )
    return gun_words(kind, pounder, n or 2)


def _barrels_words(lb: float) -> str:
    """'2 barrels below', '1 barrel and 31 pounds below', 'no powder below'."""
    whole = int(max(0.0, lb) // BARREL_LB)
    rest = int(round(max(0.0, lb) - whole * BARREL_LB))
    if rest >= int(BARREL_LB):
        whole, rest = whole + 1, 0
    parts = []
    if whole:
        parts.append(f"{whole} barrel{'' if whole == 1 else 's'}")
    if rest:
        parts.append(f"{rest} pound{'' if rest == 1 else 's'}")
    return (" and ".join(parts) + " below") if parts else "no powder below"


def _fill(ship: Any, fill: bool) -> Result:
    """`fill cartridges` and `cease filling`: the gunner's filling let go or held (the
    magazine's `filling_held`, which the filling reads); `fill cartridges` asks him to
    report the cartridges filled to the allowance (`report_filled`)."""
    mag = magazine(ship)
    levels = _levels(ship, mag)
    order = sorted(levels, key=lambda k: (kind_rank(k[0]), -k[1]))
    filled = {k: mag.filled_of(k[0], k[1]) for k in order}
    short = [k for k in order if filled[k] < levels[k]]
    powder = float(getattr(mag, "powder_lb", 0.0) or 0.0)
    can = [k for k in short if powder >= mag.charge_of(k[0], k[1])]
    below = _barrels_words(powder)
    verb = "fill cartridges" if fill else "cease filling"
    data: dict[str, Any] = {
        "verb": verb,
        "level": 1,
        "short": len(short),
        "powder_lb": round(powder, 1),
    }
    if not fill:
        in_hand = bool(can) and not mag.filling_held
        mag.filling_held = True
        if not in_hand:
            return "guns.fill_order", "The gunner is not filling.", data
        return (
            "guns.fill_order",
            "The gunner fills no more cartridges until he is ordered; the magazine shut.",
            data,
        )
    mag.filling_held = False
    if not short:
        each = ", ".join(f"{filled[k]} for the {_kind_words(ship, *k)}" for k in order)
        return (
            "guns.fill_order",
            f"The cartridges are filled to the allowance already: {each}; {below}.",
            data,
        )
    if not can:
        if powder > 1e-9:
            # some powder below, under every short kind's charge: said so, with what is
            # there, as the magazine's reading and the gunner's report say it (the review's
            # finding: 3 pounds below was "no powder below")
            return (
                "guns.fill_order",
                f"The powder below is too little to fill another cartridge: {below}; the "
                "filled cartridges are all she has.",
                data,
            )
        return (
            "guns.fill_order",
            "There is no powder below to fill: the filled cartridges are all she has.",
            data,
        )
    mag.report_filled = True
    each = ", ".join(f"{filled[k]} of {levels[k]} for the {_kind_words(ship, *k)}" for k in short)
    return (
        "guns.fill_order",
        f"The gunner fills cartridges from the powder below: {each}, {below}; by day, and at "
        "quarters with a man of the powder to spare.",
        data,
    )


# -- words ---------------------------------------------------------------------------------


def _and(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def range_cables(m: float) -> str:
    return f"{m / units.CABLE:.1f} cables" if hasattr(units, "CABLE") else f"{m:.0f} m"
