"""The world-order channel (spec M5 §26; the proposal's §7.6; package 36).

Orders to the world, not to the ship: append a weather system or a waypoint to one; put
a ship on the sea with a goal, or change her goal; leave a message at a place or send one
by a vessel; change a port's stance or a price; name a person aboard or ashore. They are
given only by a scenario file at a time (`data/scenarios/*.yaml`, `world_orders:`) or by
the lead's test harness (`World.world_order`); never by the captain's grammar, which
refuses one in words (`REFUSAL`; truth 71). Every world order is journaled at its tick
with its source, visible after the fact in the log at the driver's mark (`world.order`,
actor "driver"), saved and replayed (truth 72): the scenario's own are a function of the
scenario and are applied again by a replay from the saved scenario, as the standing
orders' firings are; the harness's go into the save's `inputs` and are given again at
their ticks. This is the seam the director of milestone 7b fills, and the principle's
carrier rule (`docs/design/InwardAndOutward.md`): a world order can send the cutter with
a letter, it cannot put the letter on the cabin table; it can put a brig on the sea, it
cannot put a line in the captain's log. Everything a world order causes reaches the ship
through what she models: the lookout, the boat, the pilot, the messenger and the door.

The words, one order a line, the channel first:

    weather: low "the low" radius 450 km at 1805-06-13T04:00 -300 500 990
    weather: high "the old high" radius 900 km at 1805-06-13T04:00 300 -500 1024
    weather: waypoint for "the low" at 1805-06-13T16:00 -100 400 988
    ship: a merchant brig "Two Brothers" of Britain at 49 50 N 5 30 W, trading Falmouth
        to the Lizard
    ship: a brig-sloop "Harpy" of France at the Iroise, running home to Brest, no colours
    ship: a cutter "Nimble" of Britain at 49 40 N 5 10 W, carrying a letter from the port
        admiral to the ship: "Proceed with all dispatch."
    ship "Two Brothers": running home to Falmouth
    message: at Brest from the Prefect maritime: "The captain is begged to dine."
    message: by a cutter from Plymouth from the port admiral: "Rejoin without delay."
    port brest: closed to the United States
    port brest: open to the United States
    port falmouth: price of tin 130
    person: supercargo "Mr Pentreath" aboard in the cabin
    person: agent "Mr Fox" ashore at Brest
    mark: a wreck, her masts showing above the water at 49 58 N 5 16 W

A ship's goal is one of `freesail.world.ships._goal_plan`: trading A to B, bound from A
for B, patrolling off <place> within <n> miles, running home to <place>, carrying the
mail to <place>, carrying a letter to the ship. A place is a port by name, a feature of
the chart by name, or a position. The descriptions are `ships.DESCRIPTIONS`.

A point of interest (`mark:`, package 45c, the owner's note 23 of gate m6a-2): a thing of
the world with a description at a place, seen by the lookout as a mark is seen (by day and
twilight, at a mark's height), its bearing, distance and description in the log when it
comes in sight; it is the world's (`World.marks_of_interest`), not the chart's, and is
saved and replayed as every world order is.

**The director's additions (spec M7b §3; package 50).** `aboard: <a thing found aboard>`
(`data/director/aboard.yaml`: a spar found sprung, a cask stove, a seam working, the water
foul), each a report of the ship's own people in the play log with what it does in the part
graph or the stores; and **the feasibility check, which doubts and does not refuse**
(decision 50): `doubt(world, order)` says why an order is one the simulation could not have
produced on its own from where it is (a sail put inside the player's horizon in clear
weather, a low out of a steady glass or deeper than the season's floor, a cutter sent from a
port she is far from, a thing found aboard with no cause), and the director's channel
(`freesail/agents/director.py`) answers with the reason and the owner's words: entered again
with a `[reason: ...]` at its end (`parse` peels it into `WorldOrder.reason`), the order is
performed and the director's log keeps the act, the doubt and the reason together. The
scenario's and the owner's orders are never doubted: the doubt is the director's channel's.

**The director's voice (spec M7b §8, §9; package 52).** `person:` makes a person from words
and moves him (`person: make "Mr Fox", a Guernsey pilot of sixty, ashore at Brest, who knew
the captain's father`; `person: "Mr Fox" comes aboard as master`; `person: "Mr Fox" goes
ashore`; `person: "Mr Fox" leaves the ship at Falmouth`), and `say as <person>: <his
words>` (a channel of its own, `say`) puts words in the mouth of a person nobody holds: a
line of the play log in his name where he is, heard by the stations within earshot and
journaled as his, never the order. **The rule of reach**: nobody speaks as, moves or binds
a station to a person a model or the player holds (`reach`), whoever gives the order; the
refusal says which stations are held. The movements are doubted where no boat could carry
him (a port beyond `BOAT_REACH_NM`); a person made and a word said are not.

**The director's hand (spec M7b §3; package 62).** `ship "<name>": order <an order of her
own grammar>` passes the order to her captain's station as his own (`crews.hand`): crewed,
through her World as his order under his rules' actor (her grammar is his domain), at far
detail through the far shape's orders (`crews.far_order`, `submit_far`); her log says it as
his ("By the captain: heaving to"), never a line of the player's log; he holds by it a glass
or until the next order to her, then sails by his intent again (`ship "X": order carry on`
sooner). What the far shape cannot carry is answered in words naming what it can, and
within the promotion's range `ship "X": crewed` asks for her at full detail first, the cap
and its order unchanged. The rule of reach refuses it where a model or the player holds her
captain, and for the player's own ship (`reach`); the doubt bites only where her captain's
order is implausible for her (`_doubt_hand`).
"""

from __future__ import annotations

import functools
import math
import re
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from freesail import units
from freesail.core.events import Severity
from freesail.world.hulls import is_observer, own_id, players_id, world_of

__all__ = [
    "CHANNELS",
    "REFUSAL",
    "WorldOrder",
    "WorldOrderError",
    "aboard_table",
    "apply",
    "doubt",
    "parse",
    "held_stations",
    "held_words",
    "reach",
    "recognises",
    "is_hand",
    "say_as_person",
    "split_reason",
]

# The channels a world order speaks on, in the spec's order (§26), and `captain` (spec M6
# §4; package 40): the rules-based captain's intent given or changed, the director's seam;
# `mark` (package 45c): a point of interest; `seat` and `unseat` (spec M6 §23; package 43):
# the director's seat hook, a model seated as the captain of another ship for a budget,
# refused without a consent record, an owner's grant or budget, and the stand-down with
# the director's note.
CHANNELS = (
    "weather",
    "ship",
    "message",
    "port",
    "person",
    "captain",
    "mark",
    "seat",
    "unseat",
    "aboard",
    "say",
    # package 72 (spec M7 §21): the squadrons and the convoys as sets
    "squadron",
    "convoy",
    # package 74 (spec M7 §19; the design's §3.4): a cartel for the prisoners
    "cartel",
    # package 74 (spec M7 §20; the design's §7): the court martial as the director's
    # proceeding, and a new command as a scenario's start
    "court",
    "command",
    # package 82 (item 6): the drivers' centre moved by the director, `follow "X"` (a
    # driver's line through the channel, no colon in its head)
    "follow",
)

# The captain's grammar refuses a world order in these words (truth 71).
REFUSAL = (
    "That is an order to the world, not to the ship: the weather, the other sail, a "
    "message, a port and the people ashore are the scenario's and the director's to "
    "order, journaled at the driver's mark; the captain orders his ship, sends the boat "
    "and reads what the lookout sees."
)

# `say as <person>: <words>` (package 52) is the `say` channel's; a bare `say <words>` is the
# deck's conversation and no world order.
_HEAD = re.compile(
    r"^\s*(?:(weather|ship|message|port|person|captain|mark|seat|unseat|aboard|squadron|convoy"
    r"|cartel|court|command)"
    r"\b\s*(\"[^\"]*\"|[\w-]+|the\s+[\w' -]+?)?\s*:|(say)\s+as\s+[^:]+:"
    r"|(follow)\s+(?:\"[^\"]*\"|[\w' -]+?)\s*\.?\s*$)",
    re.I,
)
_FOLLOW_BODY = re.compile(r"^\s*follow\s+(?P<who>\"[^\"]*\"|[\w' -]+?)\s*\.?\s*$", re.I)
# A hull named at an `aboard` order's head (package 84, step 9): `aboard the Raven: ...`,
# `aboard "Raven": ...`; the followed hull when none is named.
_ABOARD_HULL = re.compile(
    r"^\s*aboard\s+(?:\"(?P<quoted>[^\"]+)\"|(?P<bare>the\s+[\w' -]+?))\s*:\s*(?P<body>.*)$",
    re.I | re.S,
)
# The director's reason at the end of an order entered again after a doubt (decision 50):
# `[reason: the story wants her there]`, peeled off and kept apart.
_REASON = re.compile(r"\s*\[\s*reason\s*:\s*(?P<reason>[^\]]*)\]\s*$", re.I)


class WorldOrderError(ValueError):
    """A world order that cannot be read or carried out, in words."""


@dataclass(frozen=True)
class WorldOrder:
    channel: str
    text: str  # the order as given, which is what the journal keeps (the reason peeled off)
    reason: str = ""  # the director's `[reason: ...]`, when the order was entered again
    by: str = ""  # the purview it is given under (package 84, step 10): "" and the director's whole


# ---------------------------------------------------------------------------
# The one table's judgement (package 115, part C; the cold review of 2026-11-14, decision
# 14 and 6.3 item 1): what an order IS, read where it is performed
# ---------------------------------------------------------------------------

# Whom a world order reaches. The first three are the player's: his ship (her hull, her
# people, her stores, her command; the ship his prompt is aboard counts as his while he
# is aboard her), his own person wherever his body is, and his prompt (which ship his
# orders go to). The rest is another ship, or the world she sails in.
PLAYERS_SHIP = "the player's ship"
PLAYERS_PERSON = "the player's person"
PLAYERS_PROMPT = "the player's prompt"
ANOTHER_SHIP = "another ship"
THE_WORLD = "the world"
REACHES = (PLAYERS_SHIP, PLAYERS_PERSON, PLAYERS_PROMPT, ANOTHER_SHIP, THE_WORLD)
THE_PLAYERS = frozenset((PLAYERS_SHIP, PLAYERS_PERSON, PLAYERS_PROMPT))

# What an order can do to a person: nothing, a hurt, or death. Deadly is an act that
# kills of itself (the lead's ruling of 2026-11-16): a grave wound, a boat lost with
# anyone in her. A hazard the ship can answer (a seam working, foul water, a fever, an
# enemy, the weather) is not deadly here, though men may die of it.
HARM_NONE, HARM_HURT, HARM_DEADLY = "none", "hurt", "deadly"
# In the table alone: the harm is the thing's own (`data/director/aboard.yaml`, `harm`).
HARM_BY_THE_THING = "the thing's"


@dataclass(frozen=True)
class Form:
    """One form of the world orders (package 58a; the cold review of 2026-10-22, R-42, and
    the lugger director's first ask, "a complete director grammar with verified
    examples"): its handle, its channel, its words with the slots in angle brackets, and
    examples the tests perform (`tests/test_director.py`), so that a director who did not
    write the forms need not learn them by refusal (37% of the lugger director's orders
    failed, against 7% for the director who wrote the code). The examples in the station
    brief and in the starter briefs are drawn from these, never written apart.

    Package 115, part C: the form carries whom it CAN reach (`reach`, the widest it
    reaches by any spelling: an order's own reach is judged where it is performed,
    `judged`) and whether it can kill (`harm`). The table is the channel's
    (`WORLD_ORDER_FORMS`, at the foot of this module); the director's module reads it."""

    key: str
    channel: str
    words: str
    examples: tuple[str, ...]
    note: str = ""
    reach: tuple[str, ...] = (THE_WORLD,)
    harm: str = HARM_NONE


@dataclass(frozen=True)
class Judged:
    """What a world order is, as the channel that performs it resolved it (`judged`): its
    form, whom it reaches (of `REACHES`), its harm, the words for whom it reaches, and
    what a limit may ask of it. `target` and `body` are an `aboard` order's hull and the
    order with the hull's name peeled from its head; `enemy` is (the description as said,
    the nation's name) of an enemy it puts on the sea, `weight` her rank by the tops'
    words or None where they cannot rank her."""

    form: Form
    reaches: frozenset[str] = frozenset((THE_WORLD,))
    harm: str = HARM_NONE
    whom: str = ""
    target: Any = None
    body: str = ""
    enemy: tuple[str, str] | None = None
    weight: int | None = None
    thing: str = ""
    # what the handler read of the order that a limit may ask for (a system's depth and
    # radius, a port's stance and nation, the hand's words, a new ship's colours)
    facts: tuple[tuple[str, Any], ...] = ()

    def fact(self, name: str, default: Any = None) -> Any:
        return dict(self.facts).get(name, default)

    @property
    def the_players(self) -> bool:
        """Whether the order reaches the player's ship, his person or his prompt."""
        return bool(self.reaches & THE_PLAYERS)


class _JudgedOnly(Exception):
    """Raised by `_touch` while an order is being judged and not performed: the
    judgement, carried out of the handler before it changes anything."""

    def __init__(self, judgement: Judged) -> None:
        super().__init__(judgement.form.key)
        self.judgement = judgement


# The judgement's state for the order being read on this thread, beside the World and
# never on it (no save or checkpoint holds it): whether the order is being judged only,
# and the judgement of the order being performed.
_STATE = threading.local()


def judging() -> bool:
    """Whether the order in hand is being judged and not performed (`judged`): a handler
    that would draw or make a thing to resolve a name does not, then."""
    return bool(getattr(_STATE, "judging", False))


def players_hulls(world: Any) -> frozenset[str]:
    """The ids of the hulls that are the player's: his own ship, and the ship his prompt
    is aboard (the followed hull of a played world); none in an observed world, which
    has no ship of the player's."""
    root = world_of(world) or world
    players = getattr(root, "players", None)
    if players is None or is_observer(players):
        return frozenset()
    ids = {str(getattr(players, "id", "") or own_id())}
    followed = str(getattr(root, "followed", "") or "")
    if followed:
        ids.add(followed)
    return frozenset(ids)


def _hull_id(handle: Any) -> str:
    """A hull's id from the handle a handler holds: the World (its names read the hull
    followed or current), a hull, a vessel, or an id in words."""
    if handle is None:
        return ""
    if isinstance(handle, str):
        return handle
    root = world_of(handle)
    if root is not None and handle is root:
        return str(getattr(getattr(root, "own", None), "id", "") or own_id())
    return str(getattr(handle, "id", "") or "")


def _ship_words(world: Any, hid: str) -> str:
    root = world_of(world) or world
    hull = (getattr(root, "hulls", None) or {}).get(hid)
    name = str(getattr(getattr(hull, "ship", None), "name", "") or "")
    if not name:
        vessels = getattr(root, "vessels", None)
        vessel = vessels.get(hid) if vessels is not None and hasattr(vessels, "get") else None
        name = str(getattr(vessel, "name", "") or "")
    return name


def _touch(
    world: Any,
    key: str,
    *,
    hull: Any = None,
    ships: Any = (),
    persons: Any = (),
    prompt: bool = False,
    harm: str = "",
    body: str = "",
    enemy: tuple[str, str] | None = None,
    thing: str = "",
    aboard: Any = None,
    **facts: Any,
) -> None:
    """A handler says what it is about to do, once every name is resolved and before
    anything of the game is changed (one thing may have been made on the way, as
    performing the order makes it: the hull of a far ship the order names, `hull_named`):
    the form's handle, the hull it acts aboard, the ships and the persons it acts on,
    whether it moves the player's prompt, and its harm. This is the one place an order's
    reach is read, by the code that performs it, so that no spelling of an order is judged
    as another order (package 115, part C). While the
    order is only being judged (`judged`) it stops the handler here."""
    form = form_of(key)
    hers = players_hulls(world)
    played = bool(hers)
    reaches: set[str] = set()
    said: list[str] = []
    ids = [_hull_id(hull)] if hull is not None else []
    ids += [_hull_id(x) for x in ships]
    ids = [x for x in dict.fromkeys(ids) if x]
    mine = None
    if persons:
        from freesail.world.knowledge import players_person

        try:
            mine = players_person(world_of(world) or world)
        except Exception:  # noqa: BLE001  (a world with no muster has no person of his)
            mine = None
    for p in persons:
        if p is None:
            continue
        if mine is not None and (p is mine or getattr(p, "name", None) == mine.name):
            reaches.add(PLAYERS_PERSON)
            said.append(f"the player's own person ({mine.name})")
        elif getattr(p, "aboard", False) and str(getattr(p, "hull", "") or "") in hers:
            ids.append(str(p.hull))
        elif str(getattr(p, "home", "") or "") in hers and (
            getattr(p, "sailor_id", None) or getattr(p, "station", "")
        ):
            # one of her company (a man of her muster, the holder of a station of hers)
            # ashore, in her boat or aboard another ship is hers still; a person the world
            # keeps ashore beside her people (a pilot, an agent) is the world's
            ids.append(str(p.home))
    for hid in dict.fromkeys(ids):
        if hid in hers:
            if PLAYERS_SHIP not in reaches:
                name = _ship_words(world, hid)
                own = hid == str(
                    getattr(getattr(world_of(world) or world, "players", None), "id", "")
                )
                said.append(
                    f"the player's own ship{f' (the {name})' if name else ''}"
                    if own
                    else f"the ship the player is aboard{f' (the {name})' if name else ''}"
                )
            reaches.add(PLAYERS_SHIP)
        else:
            reaches.add(ANOTHER_SHIP)
    if prompt and played:
        reaches.add(PLAYERS_PROMPT)
        said.append("the player's prompt")
    if not reaches:
        reaches.add(THE_WORLD)
    weight = None
    if enemy is not None:
        from freesail.world.captains import size_rank_of
        from freesail.world.ships import description_key

        said_whole = " ".join(str(enemy[0]).lower().split())
        desc = said_whole.removeprefix("a ").removeprefix("an ").removeprefix("the ")
        # ranked as the ship's maker reads her ('a 74' is a seventy-four), then by the
        # words as said; None where neither names a class the tops rank
        key = (description_key(said_whole) or description_key(desc)) if desc else None
        weight = size_rank_of(key) if key else None
        if weight is None:
            weight = size_rank_of(desc)
        enemy = (desc, enemy[1])
    judgement = Judged(
        form,
        frozenset(reaches),
        harm or (form.harm if form.harm != HARM_BY_THE_THING else HARM_NONE),
        " and ".join(said),
        # the hull an `aboard` order was resolved aboard, which the doubt reads her names
        # by, whether or not the order reaches her (a thing put ashore from her words)
        aboard if aboard is not None else hull,
        body,
        enemy,
        weight,
        thing,
        tuple(sorted(facts.items())),
    )
    if judging():
        raise _JudgedOnly(judgement)
    if getattr(_STATE, "touched", None) is None:
        _STATE.touched = judgement  # the order's own form: the first a handler names


def performed() -> Judged | None:
    """What the order last performed on this thread was, as its handler named it: the
    owner's and a scenario's orders are read by the same table as the director's (they
    meet no brief and no doubt; package 115, part C). None before any, or for an order
    that was refused before it named a form."""
    return getattr(_STATE, "touched", None)


def _players_own_person(world: Any) -> Any:
    """The player's one person (`knowledge.players_person`), or None where there is none."""
    from freesail.world.knowledge import players_person

    try:
        return players_person(world_of(world) or world)
    except Exception:  # noqa: BLE001  (a world with no muster has no person of his)
        return None


def _enemy_words(world: Any, description: str, nation_id: str) -> tuple[str, str] | None:
    """(her description as said, her nation's name) where a ship of that nation is an
    enemy of the player's ship (their nations at war), else None: what a brief's limit on
    an enemy's weight asks of a form that puts a ship on the sea."""
    ports = getattr(world, "dealings", None)
    own = str(getattr(ports, "ship_nation", "") or "") if ports is not None else ""
    nations = getattr(world, "nations", None)
    if not own or nations is None or not nation_id:
        return None
    try:
        if not nations.at_war(str(nation_id), own):
            return None
        name = str(nations.get(str(nation_id)).name)
    except Exception:  # noqa: BLE001  (a nation the table has not is nobody's enemy)
        return None
    return str(description), name


def _in_commission_words(world: Any, vessel: Any) -> str | None:
    """Why a ship cannot be laid up in ordinary, in words, or None (package 115, part C;
    the fault met through the director's door on the player's own ship): a ship is laid
    up by paying off her company at a port, and one that is in commission with her
    people aboard and a captain commanding her from her own deck (the player's ship, the
    ship his prompt is aboard, a ship a station of whose a model or the player holds) has
    not been paid off. The rule is the ship's state, whoever gives the order."""
    held = str(vessel.id) in players_hulls(world)
    if not held:
        crew = getattr(vessel, "crew", None)
        try:
            held = crew is not None and any(
                who != "the player at the prompt" for _st, _p, who in held_stations(crew)
            )
        except Exception:  # noqa: BLE001  (a hull with no muster holds nobody)
            held = False
    if not held:
        return None
    return (
        f"{vessel.name} is in commission, her captain commanding her and her people aboard: "
        "a ship is laid up in ordinary when her company is paid off at a port, and hers "
        "has not been"
    )


def _figure(text: Any) -> float:
    """A figure of an order read as a number, or the order refused in words (package 118:
    '4..5' or '-3.0.0' passed the pattern and raised out of the judgement and the door)."""
    try:
        return float(text)
    except (TypeError, ValueError):
        raise WorldOrderError(f"'{text}' is no figure the order can read") from None


def judged(world: Any, order: WorldOrder) -> Judged | None:
    """**What the order is** (package 115, part C): its form of the one table, whom it
    reaches and its harm, read by the handler that would perform it up to the point
    where every name is resolved, and nothing changed. The channel, the director's
    limits, the doubt and the director's log all ask this and nothing else, so that an
    order is one thing by every spelling. None for an order the channel cannot perform
    as said (its own refusal comes when it is entered); the rule of reach is apart
    (`reach`)."""
    return judged_or_why(world, order)[0]


def judged_or_why(world: Any, order: WorldOrder) -> tuple[Judged | None, str]:
    """`judged`, and where the channel cannot perform the order as said, its own refusal in
    words: (the judgement, "") or (None, why)."""
    was = getattr(_STATE, "judging", False)
    _STATE.judging = True
    try:
        apply(world, order)
    except _JudgedOnly as e:
        return e.judgement, ""
    except WorldOrderError as e:
        return None, str(e).rstrip(".")
    except Exception as e:  # noqa: BLE001  (package 118: an error in the reading, in words)
        return None, (str(e).rstrip(".") or type(e).__name__)
    finally:
        _STATE.judging = was
    raise RuntimeError(  # a handler that named no form performed the order while judging
        f"the world order '{order.text}' was performed by a handler that names no form"
    )


# The purviews a world order may be given under (package 84, step 10; the design's 2.10):
# the channels each may use, None for the whole channel; the director's and the bare order
# pass whole, and an office of M8's would name its own. An unknown purview is refused.
PURVIEWS: dict[str, frozenset[str] | None] = {"": None, "the director": None, "director": None}


def purview_allows(by: str, channel: str) -> str | None:
    """Why a world order given under the purview `by` may not use `channel`, in words, or
    None when it may (the hook an office's purview will fill)."""
    key = " ".join(str(by or "").lower().split())
    if key not in PURVIEWS:
        return f"'{by}' is no purview this world knows; the orders stand outside it"
    allowed = PURVIEWS[key]
    if allowed is not None and channel not in allowed:
        return f"a {channel} order is outside the purview of {by}"
    return None


def _follow(world: Any, body: str, by: str = "") -> tuple[str, dict[str, Any]]:
    """`follow "<ship>"` and `follow nobody` (package 82, item 6): the drivers' centre
    moved as the console moves it (`World.follow`: a driver's line, journaled and replayed),
    the source the director's."""
    m = _FOLLOW_BODY.match(body)
    if m is None:
        raise WorldOrderError("Say 'follow \"<ship>\"' or 'follow nobody'")
    _touch(world, "follow", prompt=True)
    try:
        e = world.follow(m.group("who"), source=by or "the director")
    except ValueError as err:
        raise WorldOrderError(str(err)) from None
    return e.text.rstrip("."), {"ship": (e.data or {}).get("ship")}


def recognises(text: str) -> bool:
    """Whether a line is a world order's: a channel's word and a colon, or the words
    'world order' (the captain's grammar refuses either; `orders.handle`)."""
    low = " ".join(str(text).lower().split())
    if low.startswith("world order"):
        return True
    return _HEAD.match(low) is not None


def split_reason(text: str) -> tuple[str, str]:
    """(the order, the director's reason): the `[reason: ...]` at the end peeled off,
    "" when there is none (package 50; decision 50)."""
    text = " ".join(str(text).split())
    rm = _REASON.search(text)
    if rm is None:
        return text, ""
    return text[: rm.start()].rstrip(), " ".join(rm.group("reason").split())


# A reason's bracket anywhere in what is left once the one at the end is peeled.
_REASON_LEFT = re.compile(r"\[\s*reason\s*:", re.I)


def parse(text: str) -> WorldOrder:
    """An order read from its words, once: the channel, the order with its one `[reason:
    ...]` peeled from its end, and the reason. **This is the one reading** (package 115,
    part C; the lead's list of 2026-11-16): what is judged and what is performed are the
    `WorldOrder.text` it gives, in which no reason's bracket is left; an order that carries
    a second bracket, or one that is not at its end, is refused here in words, so that no
    later reader peels what an earlier one judged."""
    text, reason = split_reason(text)
    if _REASON_LEFT.search(text):
        raise WorldOrderError(
            "an order carries one [reason: ...], at its end; this one has a second, or one "
            "in its middle. Give the order with one reason after it"
        )
    m = _HEAD.match(text)
    if m is None:
        raise WorldOrderError(
            f"'{text}' is no world order: say weather:, ship:, message:, port <id>:, person:, "
            "captain:, mark:, aboard:, seat:, unseat:, squadron:, convoy:, cartel:, court:, "
            "command: or say as <person>:."
        )
    return WorldOrder((m.group(1) or m.group(3) or m.group(4)).lower(), text, reason)


def apply(world: Any, order: WorldOrder) -> tuple[str, dict[str, Any]]:
    """Carry a world order out on the world: (the words for the journal's line, data).
    Raises `WorldOrderError` in words."""
    outside = purview_allows(order.by, order.channel)
    if outside:
        raise WorldOrderError(outside)
    if not judging():
        _STATE.touched = None  # the form the handler names as it performs (`performed`)
    body = order.text
    if order.channel == "follow":
        return _follow(world, body, order.by)
    if order.channel == "weather":
        return _weather(world, body)
    if order.channel == "ship":
        return _ship(world, body)
    if order.channel == "message":
        return _message(world, body)
    if order.channel == "port":
        return _port(world, body)
    if order.channel == "captain":
        return _captain(world, body)
    if order.channel == "mark":
        return _mark(world, body)
    if order.channel == "seat":
        return _seat(world, body)
    if order.channel == "unseat":
        return _unseat(world, body)
    if order.channel == "squadron":
        return _squadron(world, body)
    if order.channel == "convoy":
        return _convoy(world, body)
    if order.channel == "cartel":
        return _cartel(world, body)
    if order.channel == "court":
        return _court(world, body)
    if order.channel == "command":
        return _command(world, body)
    if order.channel == "aboard":
        # the hull named at the head (package 84, step 9): the thing found, made or moved
        # aboard her, her purse and her hold, by her own names; the player's when none
        target, body = _aboard_target(world, body)
        held = reach(target, WorldOrder(order.channel, body, order.reason))
        if held:
            # the rule of reach for a thing and a held person's money (package 53b)
            raise WorldOrderError(f"{held}; the stations held now: {held_words(target)}")
        words, data = _aboard(target, body)
        return _on_hull_words(world, target, words, data)
    held = reach(world, order)
    if held:
        # the rule of reach (package 52): whoever gives the order
        raise WorldOrderError(f"{held}; the stations held now: {held_words(world)}")
    if order.channel == "say":
        return _say_as(world, body)
    return _person(world, body)


# ---------------------------------------------------------------------------
# a hull named in a world order (package 84, step 9; the design's 2.8)
# ---------------------------------------------------------------------------


def vessel_named(world: Any, words: str) -> Any:
    """The vessel the words name on the sea: her name or her id (`Vessels.find`), else a sail
    in sight as her lookout names her (package 95: 'the razee', 'the brig on the larboard
    quarter'), where the world keeps a lookout; None where nothing answers. Nothing is made or
    done (`hull_named` makes her hull), so that the door reads an order's sail by it too."""
    from freesail.world.lookout import vessel_in_sight

    vessels = getattr(world, "vessels", None)
    vessel = vessels.find(words.strip().strip('"')) if vessels is not None else None
    return vessel if vessel is not None else vessel_in_sight(world, words)


def hull_named(world: Any, words: str, make: bool = True) -> Any:
    """The hull a world order names: the World itself for the player's ship (her name,
    'the ship', 'us'); another ship's hull by her name or id (her vessel's `crew`, made in
    the far shape by `crews.station_world` when she has none and `make`); refused in words
    for a ship not on the sea or one with no captain of her own to keep a hull."""
    key = " ".join(str(words).split()).strip('"').lower().removeprefix("the ")
    players = getattr(world, "players", world)
    observed = is_observer(players)
    own = "" if observed else str(getattr(getattr(world, "ship", None), "name", "") or "").lower()
    if key in ("ship", "us", "her", "this ship", "our ship") or (own and key == own):
        if observed:
            # an observed world (package 82, item 1) has no ship of the player's
            raise WorldOrderError(
                "No ship of the player's: this world is observed ('ship: none'); name a ship "
                "by her own name"
            )
        return world
    from freesail.world.ships import id_hidden

    hulls = getattr(world, "hulls", None) or {}
    if key in hulls and not id_hidden(key):
        return hulls[key]
    vessels = getattr(world, "vessels", None)
    vessel = vessel_named(world, words)
    if vessel is None or vessel.done:
        names = ", ".join(v.name for v in vessels.active() if v.description) if vessels else ""
        raise WorldOrderError(
            f"No ship named {words.strip()!r} is on the sea; the sail: {names or 'none'}"
        )
    if vessel.crew is not None:
        return vessel.crew
    if not make:
        raise WorldOrderError(f"{vessel.name} has no hull of her own yet")
    from freesail.world.crews import station_world

    try:
        return station_world(world, vessel.id)[1]
    except ValueError as e:
        raise WorldOrderError(str(e).rstrip(".")) from None


def _aboard_target(world: Any, body: str) -> tuple[Any, str]:
    """(the hull an `aboard` order is for, the order with the head's name taken out)."""
    m = _ABOARD_HULL.match(body)
    if m is None:
        if is_observer(world):
            # the observer's world with no hull followed (package 82, item 1)
            raise WorldOrderError(
                "No ship followed: name her ('aboard the Harpy: ...') or follow one "
                "('follow \"Harpy\"')"
            )
        return world, body
    name = (m.group("quoted") or m.group("bare") or "").strip()
    target = hull_named(world, name)
    return target, f"aboard: {m.group('body').strip()}"


def _on_hull_words(world: Any, target: Any, words: str, data: dict[str, Any]) -> Any:
    """The journal's words for an order carried out aboard another hull: hers named."""
    if target is world:
        return words, data
    name = str(getattr(getattr(target, "ship", None), "name", "") or target.id)
    return f"aboard the {name}: {words}", data | {"ship": str(target.id)}


# ---------------------------------------------------------------------------
# captain (package 40): the rules-based captain's intent, the director's seam
# ---------------------------------------------------------------------------

_CAPTAIN = re.compile(r"^captain\s*:\s*(?:intent\s+)?(?P<words>.+?)\s*$", re.I)


def _captain(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`captain: intent trade tin from Falmouth to Brest` (or `captain: trade ...`): the
    player's ship's rules-based captain given an intent, or his intent changed; he sails
    by it when no model holds the captain's station. Refused in words when the intent
    cannot be read."""
    m = _CAPTAIN.match(body)
    captain = getattr(world, "captain", None)
    if is_observer(world):
        # the observer's world with no hull followed (package 82, item 1)
        raise WorldOrderError(
            "No ship followed: a captain order is the followed ship's rules-based captain's; "
            "follow one ('follow \"Harpy\"') or give her captain an intent by name "
            "('ship \"Harpy\": intent <words>')"
        )
    if m is None or captain is None:
        raise WorldOrderError(
            "A captain order is 'captain: intent <the intent in words>' or 'captain: carry on'."
        )
    _touch(world, "captain", hull=world)
    try:
        if m.group("words").strip().lower() == "carry on":
            # decision 41 (package 40c): the ship given back to him after the player's hand
            words = captain.carry_on()
        else:
            was = getattr(captain.intent, "words", "")
            words = captain.set_intent(m.group("words"))
            told = _tell_her_captain(world, was)
            words += f"; {told}" if told else ""
    except ValueError as e:
        raise WorldOrderError(str(e)) from None
    return words, {"intent": captain.intent.words if captain.intent else ""}


# ---------------------------------------------------------------------------
# seat and unseat (spec M6 §23; packages 43 and 67): the director's seats
# ---------------------------------------------------------------------------

# The form and its reading are `freesail.world.seats`' (package 67 widened it to every
# station of a ship, the player's own among them, and to the voice of a person).


def director_grant(world: Any) -> dict[str, Any]:
    """The owner's grant to the director (spec M6 §23: how many model seats the director
    may hold at once and in a voyage, and which models; package 67: whether on the player's
    own ship, `seats_on_the_players_ship`, true unless he says otherwise), the scenario's
    `director:` block: {models: [names], seats: n, seats_in_voyage: m}; empty where the
    owner gave none."""
    sc = getattr(world, "scenario", None)
    grant = getattr(sc, "director", None) or {}
    return dict(grant) if isinstance(grant, dict) else {}


def director_seats(world: Any) -> dict[str, dict[str, Any]]:
    """The seats the director holds now, by the seat's key (`seats.seat_key`: the ship's id
    for her captain; kept on the World; a class default for a checkpoint from before)."""
    seats = getattr(world, "director_seats", None)
    if seats is None:
        seats = {}
        try:
            world.director_seats = seats
        except AttributeError:
            pass
    return seats


def _seat(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`seat: <model> as <station or person> [of <ship>] for <budget>[, within <time>]`
    (`seats.hold`): refused in words without a consent record's yes, the owner's grant or
    its budget, at a station held or not aboard; else the seat is held, and a door that
    comes for it under that name is admitted under its budget (`seats.match`)."""
    from freesail.world import seats

    again = seats._AGAIN.match(" ".join(str(body).split()))
    if again is not None:
        # `seat again: <station or ship>` (carried fault 526): the seat's session again
        who = again.group("who").strip().strip('"')
        vessel = world.vessels.find(who) if getattr(world, "vessels", None) else None
        if vessel is not None:
            _touch(world, "seat", ships=[str(vessel.id)])
        else:
            _touch_seat(world, "seat", who)
        return seats.again(world, body)
    m = seats._SEAT.match(" ".join(str(body).split()))
    if m is not None:
        _touch_seat(world, "seat", m.group("who"))
    return seats.hold(world, body)


def _touch_seat(world: Any, key: str, who: str) -> None:
    """A seat, or its giving up, says whom it is for by the seats' own reading (`seats.
    _resolve`): a station of another ship is hers; a station of this ship is this ship's; the
    voice of a person is his (aboard this ship it is done aboard her; ashore, and no man of
    her company, it is the world's). Words the seats cannot read name nothing here: the
    seats' own refusal follows, in their own order (the consent record before the ship)."""
    from freesail.world import seats

    try:
        target = seats._resolve(world, who)
    except WorldOrderError:
        return
    if target.get("ship"):
        _touch(world, key, ships=[str(target["ship"])])
    elif target.get("person"):
        people = getattr(world, "people", None)
        person = people.find(str(target["person"])) if people is not None else None
        aboard = bool(target.get("aboard", True))
        _touch(world, key, hull=world if aboard else None, persons=() if aboard else [person])
    else:
        _touch(world, key, hull=world)


def _unseat(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`unseat: <ship>[, <note>]`, or the station or the person as the seat named it
    (`seats.give_up`): the seat given up, the station released with the director's note."""
    from freesail.world import seats

    m = seats._UNSEAT.match(" ".join(str(body).split()))
    if m is not None:
        who = m.group("who").strip().strip('"')
        vessel = world.vessels.find(who) if getattr(world, "vessels", None) else None
        if vessel is not None:
            _touch(world, "unseat", ships=[str(vessel.id)])
        else:
            _touch_seat(world, "unseat", who)
    return seats.give_up(world, body)


# ---------------------------------------------------------------------------
# mark (package 45c): a point of interest
# ---------------------------------------------------------------------------

# the description greedy, so that the last ' at ' is the place's
_MARK = re.compile(r"^mark:\s*(?P<desc>.+)\s+at\s+(?P<where>.+?)\s*$", re.I)
# a mark's height above the sea for the horizon (judgement: a hull and her masts, a
# boat, a cask, a raft: a mark's ten metres, `chart.DEFAULT_HEIGHT_M["mark"]`)
MARK_HEIGHT_M = 10.0


def _mark(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`mark: <description> at <place>`: a point of interest put in the world, which the
    lookout sees as a mark when it is in sight (`Lookout.look`)."""
    from freesail.world.chart import Feature
    from freesail.world.ships import place_position

    m = _MARK.match(body)
    if m is None:
        raise WorldOrderError("A mark order is 'mark: <description> at <place or position>'.")
    desc = m.group("desc").strip().strip('"').strip()
    if not desc:
        raise WorldOrderError("A mark wants a description: 'mark: <description> at <place>'.")
    _touch(world, "mark")
    found = place_position(world, m.group("where"))
    if found is None:
        raise WorldOrderError(f"'{m.group('where')}' is no position and no place of the chart.")
    marks = world.marks_of_interest
    fid = f"interest-{len(marks) + 1}"
    pos = found[0]
    marks.append(
        Feature(
            id=fid,
            kind="mark",
            name=desc,
            lat_deg=pos.lat_deg,
            lon_deg=pos.lon_deg,
            height_m=MARK_HEIGHT_M,
            source="a world order",
            says=desc,
        )
    )
    return f"a mark put in the world, {desc}, at {found[1]}", {
        "id": fid,
        "description": desc,
        "lat_deg": round(pos.lat_deg, 5),
        "lon_deg": round(pos.lon_deg, 5),
    }


# ---------------------------------------------------------------------------
# weather
# ---------------------------------------------------------------------------

_WAYPOINT = re.compile(
    r"^weather:\s*waypoint\s+for\s+\"(?P<name>[^\"]+)\"\s+at\s+(?P<at>\S+)\s+"
    r"(?P<x>-?[\d.]+)\s+(?P<y>-?[\d.]+)\s+(?P<hpa>[\d.]+)\s*$",
    re.I,
)
_SYSTEM = re.compile(
    r"^weather:\s*(?P<kind>low|high)\s+\"(?P<name>[^\"]+)\"(?:\s+radius\s+(?P<r>[\d.]+)\s*km)?"
    r"(?:\s+fronts\s+(?P<warm>[\d.]+)\s+(?P<cold>[\d.]+))?"
    r"\s+at\s+(?P<at>\S+)\s+(?P<x>-?[\d.]+)\s+(?P<y>-?[\d.]+)\s+(?P<hpa>[\d.]+)\s*$",
    re.I,
)


def _time(text: str) -> datetime:
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        raise WorldOrderError(f"'{text}' is not a time like 1805-06-13T04:00.") from None


def _weather(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    systems = getattr(world, "systems", None)
    if systems is None:
        raise WorldOrderError(
            "The world keeps no weather systems (the scenario pins its wind alone); there is "
            "nothing to append to."
        )
    m = _WAYPOINT.match(body)
    if m:
        at = _time(m.group("at"))
        name = m.group("name")
        _touch(
            world,
            "weather.waypoint",
            # the same appending, for a limit to try on a copy of the systems
            append=lambda trial, name=name, at=at, m=m: (
                trial.append_waypoint(
                    name, at, _figure(m.group("x")), _figure(m.group("y")), _figure(m.group("hpa"))
                ),
                trial.find(name),
            )[1],
        )
        try:
            reached = systems.append_waypoint(
                name, at, _figure(m.group("x")), _figure(m.group("y")), _figure(m.group("hpa"))
            )
        except ValueError as e:
            raise WorldOrderError(str(e)) from None
        words = f"a waypoint appended to {name}"
        if reached is not None and reached != at:
            # its track had ended: from where it stands now, an hour on at the soonest
            # (package 58a, R-39)
            words += (
                f", reached at {reached.isoformat(timespec='minutes')} from where it stands now"
            )
        return words, {"system": name, "at": (reached or at).isoformat()}
    m = _SYSTEM.match(body)
    if m:
        at = _time(m.group("at"))
        name = m.group("name")
        d: dict[str, Any] = {
            "name": name,
            "kind": m.group("kind").lower(),
            "radius_km": _figure(m.group("r") or 500.0),
            "track": [
                {
                    "at": at.isoformat(),
                    "x_km": _figure(m.group("x")),
                    "y_km": _figure(m.group("y")),
                    "hpa": _figure(m.group("hpa")),
                }
            ],
        }
        if m.group("warm"):
            d["fronts"] = {
                "warm_deg": _figure(m.group("warm")),
                "cold_deg": _figure(m.group("cold")),
            }
        _touch(
            world,
            f"weather.{d['kind']}",
            append=lambda trial, d=d: trial.append_system(dict(d)),
        )
        try:
            systems.append_system(d)
        except ValueError as e:
            raise WorldOrderError(str(e)) from None
        return f"{d['kind']} {name!r} appended to the weather", {"system": name}
    raise WorldOrderError(
        'A weather order is \'weather: low "<name>" radius <km> km at <time> <x_km> <y_km> '
        "<hPa>' or 'weather: waypoint for \"<name>\" at <time> <x_km> <y_km> <hPa>'."
    )


# ---------------------------------------------------------------------------
# ship
# ---------------------------------------------------------------------------

_SHIP_NEW = re.compile(
    r"^ship:\s*(?P<desc>(?:a|an|the)\s+[\w' -]+?)\s+\"(?P<name>[^\"]+)\"\s+of\s+"
    r"(?P<nation>[\w' -]+?)\s+at\s+(?P<where>.+?)\s*,\s*(?P<goal>.+?)\s*$",
    re.I,
)
_SHIP_GOAL = re.compile(r"^ship\s+\"(?P<name>[^\"]+)\"\s*:\s*(?P<goal>.+?)\s*$", re.I)
# The tails after a new ship's goal (package 43): `, no colours` and `, intent: <the
# intent in words>` (a brain on her far body, `captains.FarCaptain`), in either order; and
# `ship "X": intent <words>`, a brain given to a ship on the sea or her intent changed.
_SHIP_TAIL = re.compile(r",\s*(?P<tail>no\s+colours|intent:?\s+[^,]+?)\s*$", re.I)
_INTENT_TAIL = re.compile(r"^intent:?\s+(?P<words>.+?)\s*$", re.I)
# Package 68 (the cold review of 2026-10-22, R-43): the intent is everything after its
# word, commas and all; and any clause of her colours ("British colours", "colours shown",
# "flying French colours", "no colours") is read as one, never as her goal.
_INTENT_AT = re.compile(r",\s*intent:?\s+", re.I)
_COLOURS_TAIL = re.compile(r",\s*(?P<tail>[^,]*\bcolou?rs\b[^,]*)\s*$", re.I)
_NO_COLOURS = re.compile(r"^\s*(?:no|without|showing\s+no|hiding\s+her)\b", re.I)
# A ship put on the sea within this many miles of a port's roads or anchorage is made in
# its harbour and goes out by the port's track (package 68, spec M7b §21i's simple half;
# judgement: the roads of the period's ports lie within a mile or so of the anchorage).
HARBOUR_NM = 1.5
# The least depth of water a ship put on the sea is found in, for the nearest water named
# in the refusal of a place on the land (package 68; judgement: a small vessel's draught).
SHIP_WATER_M = 3.0
# The director's hand (spec M7b §3; package 62): `ship "X": order <an order of her own
# grammar>`, given to her captain's station as his own; and `ship "X": crewed`, a far ship
# within the promotion's range asked for at full detail first.
_HAND_TAIL = re.compile(r"^order:?\s+(?P<words>.+?)\s*$", re.I)
_CREWED_TAIL = re.compile(r"^(?:crewed|at\s+full\s+detail)\.?$", re.I)


_ANCHOR_TAIL = re.compile(r"(?:^|,)\s*((?:lying\s+)?at\s+(?:an\s+)?anchor|anchored)\s*$", re.I)


def _peel_anchor(goal: str) -> tuple[str, str]:
    """(her words without it, "at anchor") where a new ship is said to lie at anchor, by a clause of
    its own anywhere after her place; else her words as they are, and ""."""
    m = _INTENT_AT.search(goal)
    head, tail = (goal[: m.start()], goal[m.start() :]) if m is not None else (goal, "")
    clauses = head.split(",")
    kept = [c for c in clauses if _ANCHOR_TAIL.match(c) is None]
    if len(kept) == len(clauses):
        return goal, ""
    return (",".join(kept) + tail).strip(" ,"), "at anchor"


def _peel_tails(goal: str) -> tuple[str, bool, str]:
    """(the goal, no colours, the intent's words) from a new ship's words after her
    place, the tails peeled from the end in either order. The intent is everything after
    its word, commas and all, but a colours clause at its end; a colours clause is any
    clause that names her colours, shown ("British colours", "colours shown") or not ("no
    colours"), so that it is never read as her goal (package 68, R-43)."""
    no_colours, intent = False, ""
    m = _INTENT_AT.search(goal)
    if m is not None:
        goal, intent = goal[: m.start()], goal[m.end() :]
        while (c := _COLOURS_TAIL.search(intent)) is not None:
            no_colours = no_colours or bool(_NO_COLOURS.match(c.group("tail")))
            intent = intent[: c.start()]
        intent = intent.strip()
    while (c := _COLOURS_TAIL.search(goal)) is not None:
        no_colours = no_colours or bool(_NO_COLOURS.match(c.group("tail")))
        goal = goal[: c.start()]
    return goal.strip(), no_colours, intent


_LETTER = re.compile(
    r"^(?P<goal>carrying\s+a\s+(?:letter|message|dispatch|despatch)(?:\s+from\s+"
    r"(?P<origin>.+?))?\s+to\s+the\s+ship)\s*:\s*\"(?P<text>[^\"]*)\"\s*$",
    re.I,
)


_SHIP_TAKEN = re.compile(
    r"^ship\s+\"(?P<name>[^\"]+)\"\s*:\s*(?P<how>a\s+prize\s+of|struck\s+to)\s+(?:the\s+)?"
    r"(?P<captor>\"[^\"]+\"|[\w' -]+?)\s*\.?\s*$",
    re.I,
)


def _taken_parts(world: Any, m: re.Match[str]) -> tuple[Any, Any, str]:
    """(the ship taken, her captor, how) from `ship "<name>": a prize of the <captor>` or
    `ship "<name>": struck to the <captor>` (package 74, step 7): the player's own ship by
    her name or 'the ship'."""
    sea = world.vessels
    name = m.group("name").strip()
    captor_words = m.group("captor").strip().strip('"')
    # the player's ship's vessel (package 60: his now; the first hull's shadow until then)
    own = getattr(getattr(world, "players", None), "vessel", None) or getattr(sea, "own", None)
    own_name = str(
        getattr(getattr(world, "players", None), "ship", None) and world.players.ship.name or ""
    )

    def find(words: str) -> Any:
        key = " ".join(words.lower().split())
        if key in ("the ship", "the player's ship", "our ship") or (
            own_name and key == own_name.lower()
        ):
            return own
        return sea.find(words)

    taken, captor = find(name), find(captor_words)
    if taken is None:
        raise WorldOrderError(f"No ship named {name!r} is on the sea.")
    if captor is None:
        raise WorldOrderError(f"No ship named {captor_words!r} is on the sea to take her.")
    if taken is captor:
        raise WorldOrderError(f"{taken.name} cannot take herself.")
    return taken, captor, " ".join(m.group("how").lower().split())


def _taken(world: Any, m: re.Match[str]) -> tuple[str, dict[str, Any]]:
    """A ship made a prize by the director's word, or struck to another and possessed (the
    scenarios' start: `prize-home.yaml`, `captive.yaml`; a cause given in play is doubted
    after the first minute): the taking by `prizes.possess`, her captor promoted where the
    player's ship is the one struck, so that the captive is aboard a real hull."""
    from freesail.combat import action
    from freesail.world import prizes as P

    taken, captor, how = _taken_parts(world, m)
    hers = str(taken.id) in players_hulls(world)
    _touch(
        world,
        "ship.struck" if how.startswith("struck") else "ship.prize",
        ships=[str(taken.id), str(captor.id)],
        # her captain is carried a prisoner aboard her captor, and the prompt with him
        persons=[_players_own_person(world)] if hers else (),
        prompt=hers,
        # taken by an enemy's ship she is an enemy's from now on: weighed as one put on
        # the sea is (the lead's list of 2026-11-16)
        enemy=_enemy_words(
            world,
            str(getattr(taken, "description", "") or getattr(taken, "what", "") or ""),
            str(captor.nation),
        ),
    )
    if P.is_prize(taken):
        raise WorldOrderError(f"{taken.name} is a prize already.")
    if str(taken.id) == players_id(world) and getattr(captor, "crew", None) is None:
        from freesail.world.crews import promote

        promote(world, captor)
    hull = P._hull(taken)
    if hull is not None and not hull.ship.extra.get("struck"):
        action.strike(hull, False, f"to the {captor.name}")
    taken.struck = True
    # the record's `how` is served (the reading `the prizes`, the possession's line, the
    # loss in her captain's record, the truth's row): the world's word, "taken" or "struck";
    # that it was the director's cause is in his own reply and the journal, which are the
    # record's alone (85's rule; the lead's find of 2026-11-11)
    by = "struck" if how.startswith("struck") else "taken"
    rec = P.possess(world, captor, taken, by=by, said=False)
    ports = getattr(getattr(world, "ports", None), "ports", {}) or {}
    goal = str(getattr(ports.get(str(rec.get("goal") or "")), "name", None) or "his company")
    words = (
        f"{taken.name} {how.replace('a prize of', 'a prize of the')} {captor.name}: "
        f"{rec.get('master') or 'a prize master'} and {rec.get('crew', 0)} hands aboard her, "
        f"{rec.get('prisoners', 0)} of her people prisoners, bound for {goal}"
    )
    return words, {
        "prize": str(taken.id),
        "captor": str(captor.id),
        "how": how,
        "crew": rec.get("crew", 0),
        "prisoners": rec.get("prisoners", 0),
        "goal": rec.get("goal"),
    }


def _doubt_taken(world: Any, m: re.Match[str]) -> str | None:
    try:
        taken, captor, how = _taken_parts(world, m)
    except WorldOrderError:
        return None
    if int(world.clock.tick) > 60:
        return (
            f"{taken.name} taken by {captor.name} by no action of the sea's: a ship is made a "
            "prize at a scenario's start; afterwards she strikes to the guns"
        )
    return None


def _ship(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    from freesail.world.ships import vessel_from_spec

    tm = _SHIP_TAKEN.match(body)
    if tm is not None:
        return _taken(world, tm)
    m = _SHIP_GOAL.match(body)
    if m:
        hm = _HAND_TAIL.match(m.group("goal"))
        if hm or _CREWED_TAIL.match(m.group("goal")):
            return _hand(world, m.group("name"), hm.group("words") if hm else None)
        vessel = world.vessels.find(m.group("name"))
        if vessel is None:
            raise WorldOrderError(f"No ship named {m.group('name')!r} is on the sea.")
        im = _INTENT_TAIL.match(m.group("goal"))
        if im:
            _touch(world, "ship.intent", ships=[str(vessel.id)])
            # a brain given to a ship on the sea, or her intent changed (package 43); words
            # no form reads are taken as a free intent, said with the warning and why the
            # rules-based captain cannot sail by them (the owner's lead, 2026-10-26)
            from freesail.world.brains import FarCaptain
            from freesail.world.captains import FREE, FREE_WARNING, read_intent

            refused = told = ""
            try:
                read_intent(world, im.group("words"))
            except ValueError as e:
                refused = str(e)
            try:
                vessel.warning = ""  # the guard's word on her goal's legs: her captain plans anew
                if vessel.brain is None:
                    vessel.brain = FarCaptain(world, vessel, im.group("words"), free=True)
                    vessel.intent_words = vessel.brain.intent_words
                    vessel.brain._plan()
                    words = f"the captain of {vessel.name} given an intent"
                else:
                    if vessel.crew is not None and getattr(vessel.crew, "captain", None):
                        was = getattr(vessel.crew.captain.intent, "words", "")
                        vessel.crew.captain.set_intent(im.group("words"), free=True)
                        told = _tell_her_captain(vessel.crew, was)
                    vessel.brain.set_intent(im.group("words"), free=True)
                    vessel.intent_words = vessel.brain.intent_words
                    words = f"the intent of {vessel.name}'s captain changed"
            except ValueError as e:
                raise WorldOrderError(str(e)) from None
            if vessel.warning:
                raise WorldOrderError(f"{vessel.name} {vessel.warning}")
            vessel.done = False
            data = {"id": vessel.id, "intent": vessel.brain.intent.words}
            if vessel.brain.intent.kind == FREE:
                data["free"] = True
            if told:
                data["told"] = True
                return f"{words}: {vessel.brain.intent.words}; {told}", data
            if vessel.brain.intent.kind == FREE and _seated_captain(vessel.crew) is None:
                return (
                    f"{words}: {vessel.brain.intent.words} ({FREE_WARNING}; {refused})",
                    data,
                )
            return f"{words}: {vessel.brain.intent.words}", data
        om = _ORDERS_OF_TAIL.match(m.group("goal"))
        if om:
            return _orders_of(world, vessel, om.group("boss"))
        rm = _IN_ORDINARY_TAIL.match(m.group("goal"))
        if rm:
            return _in_ordinary(world, vessel, rm.group("port"))
        cm = _COMMISSION_TAIL.match(m.group("goal"))
        if cm:
            return _commissioned(world, vessel, cm.group("words"), cm.group("when"))
        from freesail.world.ships import _goal_plan

        try:
            plan, cycle, goal = _goal_plan(world, m.group("goal"), vessel.position)
        except ValueError as e:
            raise WorldOrderError(str(e)) from None
        _touch(world, "ship.goal", ships=[str(vessel.id)])
        vessel.plan, vessel.cycle, vessel.goal, vessel.tack = plan, cycle, goal, 0.0
        vessel.done = False
        return f"the goal of {vessel.name} changed: {goal}", {"id": vessel.id, "goal": goal}
    spec = new_ship_spec(world, body)
    _touch(
        world,
        "ship.new",
        enemy=_enemy_words(world, spec["description"], spec["nation"]),
        colours=str(spec.get("colours") or ""),
        said=" ".join(body.lower().split()),
    )
    world.vessels.serial += 1
    try:
        vessel = vessel_from_spec(world, spec, world.vessels.serial)
    except (ValueError, KeyError) as e:
        said = f"the intent '{spec['intent']}': " if spec.get("intent") else ""
        raise WorldOrderError(f"{said}{e}") from None
    nation = world.nations.get(spec["nation"])
    world.vessels.add(vessel)
    brain = f", her captain's intent {vessel.intent_words}" if vessel.brain is not None else ""
    guard = f" ({vessel.warning})" if vessel.warning else ""
    words = f"{vessel.what} {vessel.name!r} of {nation.name} put on the sea, {vessel.goal}"
    data = {"id": vessel.id, "goal": vessel.goal, "nation": nation.id}
    if vessel.intent_words:
        data["intent"] = vessel.intent_words  # on a ship with a brain only: the old pins stand
    return words + brain + guard, data


_ORDERS_OF_TAIL = re.compile(r"^under\s+the\s+orders\s+of\s+(?P<boss>.+)$", re.I)
# package 72 (spec M7 §22): the regimes' two forms on a ship: laid up in ordinary at a port
# (a hull with no company and no intent) and commissioned for an intent, at once or after
# the regime's delay ('commissioned for bound for Lorient in three days')
_IN_ORDINARY_TAIL = re.compile(
    r"^(?:laid\s+up\s+)?in\s+ordinary(?:\s+at\s+(?P<port>.+?))?\.?$", re.I
)
_COMMISSION_TAIL = re.compile(
    r"^commissioned\s+(?:for\s+)?(?P<words>.+?)(?:\s+(?P<when>at\s+once|now|in\s+[\w\s]+?(?:hours?|days?)))?\.?$",
    re.I,
)


def _in_ordinary(world: Any, vessel: Any, port_words: str | None) -> tuple[str, dict[str, Any]]:
    """`ship "X": in ordinary at <port>`: she is laid up at the port's anchorage (the port
    she lies in when none is named), her brain and intent gone, her sortie none until a
    commission; the business commissions a nation's ships in ordinary by its knobs."""
    from freesail.world.regimes import put_in_ordinary

    _touch(world, "ship.regime", ships=[str(vessel.id)])
    in_commission = _in_commission_words(world, vessel)
    if in_commission:
        raise WorldOrderError(in_commission)
    ports = getattr(world, "dealings", None)
    port = None
    if port_words:
        port = ports.find(port_words.strip()) if ports is not None and ports.ports else None
        if port is None:
            raise WorldOrderError(f"The chart knows no port named {port_words!r} in play.")
    else:
        from freesail.world.regimes import _port_of

        port = _port_of(world, vessel)
        if port is None:
            raise WorldOrderError(
                f"{vessel.name} lies at no port's anchorage; say 'in ordinary at <port>'."
            )
    from freesail.world.regimes import berth_words, laid_up_berth

    # where she floats at the anchorage (fault 38): its mark, else her berth by her draught;
    # refused in words, nothing changed, where no berth within a mile floats her
    berth, why = laid_up_berth(world, vessel, port)
    if berth is None:
        raise WorldOrderError(f"{vessel.name} is not laid up at {port.name}: {why}.")
    sets = getattr(world, "squadrons", None)
    sq = sets.of(vessel.id) if sets is not None else None
    if sq is not None:
        sq.leave(world, vessel.id, "laid up in ordinary")
    crew = getattr(vessel, "crew", None)
    if crew is not None and getattr(crew, "shape", "full") == "full":
        from freesail.world.crews import demote

        demote(world, vessel)
    vessel.position = berth
    put_in_ordinary(world, vessel, port)
    where = (
        "a hull at the anchorage"
        if berth is port.anchorage.position
        else f"a hull at the anchorage, in her berth {berth_words(port.anchorage.position, berth)}"
    )
    return (
        f"{vessel.name} laid up in ordinary at {port.name}: {where}, no company and no intent",
        {
            "id": vessel.id,
            "regime": "in ordinary",
            "port": port.id,
        },
    )


def _commissioned(
    world: Any, vessel: Any, words: str, when: str | None
) -> tuple[str, dict[str, Any]]:
    """`ship "X": commissioned for <intent> [at once | in <n> hours | in <n> days]`: a ship
    in ordinary given her company and an intent, sailing at once or when the delay is up
    (the regime's two to five days when none is said)."""
    from freesail.orders.numbers import read_all
    from freesail.world.regimes import commission, regime_knob

    if getattr(vessel, "regime", "") != "in ordinary":
        raise WorldOrderError(
            f"{vessel.name} is not in ordinary (she is {vessel.state}); a ship on the sea is "
            "given an intent with 'ship \"X\": intent <words>'."
        )
    _touch(
        world,
        "ship.regime",
        ships=[str(vessel.id)],
        enemy=_enemy_words(
            world, str(getattr(vessel, "description", "") or ""), str(vessel.nation)
        ),
    )
    delay_s = 0
    low = (when or "").lower().strip()
    if not low:
        lo, hi = regime_knob("in ordinary", "commission_delay_h", [48, 120])
        rng = world.rng.stream("business")
        delay_s = int((float(lo) + (float(hi) - float(lo)) * rng.random()) * 3600.0)
    elif low not in ("at once", "now"):
        m = re.match(r"^in\s+(?P<n>[\w\s]+?)\s+(?P<unit>hours?|days?)$", low)
        n = read_all(m.group("n")) if m else None
        if m is None or n is None:
            raise WorldOrderError(
                f"'{when}' is no delay; say 'at once', 'in 3 days' or 'in 12 hours'."
            )
        delay_s = int(float(n) * (86400.0 if m.group("unit").startswith("day") else 3600.0))
    try:
        said = commission(world, vessel, words, delay_s=delay_s)
    except ValueError as e:
        raise WorldOrderError(f"the intent '{words}': {e}") from None
    return f"{vessel.name} {said}", {"id": vessel.id, "intent": words, "delay_s": delay_s}


def _orders_of(world: Any, vessel: Any, boss: str) -> tuple[str, dict[str, Any]]:
    """`ship "<name>": under the orders of <the ship | <ship> | nobody>` (package 71, spec
    M7 §3: the least relation). She reads and performs the signals of the ship named from
    now on, as the scenario's `under_the_orders_of` sets it; `nobody` releases her."""
    who = " ".join(str(boss).split()).strip(" .'\"")
    low = who.lower()
    _touch(world, "ship.orders_of", ships=[str(vessel.id)])
    if low in ("nobody", "no one", "none", "herself", "her own captain"):
        vessel.under_orders_of = ""
        crew = getattr(vessel, "crew", None)
        if crew is not None:
            crew.under_orders_of = ""
        return f"{vessel.name} released: under nobody's orders, she sails by her own captain", {
            "id": vessel.id,
            "under_orders_of": "",
        }
    if low in ("the ship", "us", "me", "the player", "the player's ship", "our ship"):
        # the player's ship by her id (package 60): "the ship" until he takes command of
        # another, hers after it (her own id, as the signals read `own_id`)
        boss_id, boss_words = players_id(world), "the ship"
    else:
        other = world.vessels.find(who.removeprefix("the ").removeprefix("The "))
        if other is None:
            raise WorldOrderError(
                f"No ship named {who!r} is on the sea to be under the orders of; say 'the "
                "ship' for the player's, a ship's name, or 'nobody'."
            )
        if other is vessel:
            raise WorldOrderError(f"{vessel.name} cannot be under her own orders; say 'nobody'.")
        boss_id, boss_words = str(other.id), other.name
    vessel.under_orders_of = boss_id
    crew = getattr(vessel, "crew", None)
    if crew is not None:
        crew.under_orders_of = boss_id
    return (
        f"{vessel.name} under the orders of {boss_words}: she answers {boss_words}'s signals "
        "with the pendant and performs them, and nobody else's",
        {"id": vessel.id, "under_orders_of": boss_id},
    )


# ---------------------------------------------------------------------------
# squadron and convoy (package 72; spec M7 §21): the sets
# ---------------------------------------------------------------------------

_SQUADRON_ACT = re.compile(r"^squadron\s+\"(?P<name>[^\"]+)\"\s*:\s*(?P<act>.+?)\s*$", re.I)
_SQUADRON_NEW = re.compile(
    r"^squadron:\s*\"(?P<name>[^\"]+)\"\s+of\s+(?P<nation>[\w' -]+?)\s+under\s+(?P<cdr>.+?)"
    r"(?:\s+with\s+(?P<with>.+?))?\s*,\s*(?P<goal>.+?)\s*$",
    re.I,
)
_CONVOY_NEW = re.compile(
    r"^convoy:\s*(?P<n>\w+)\s+(?:merchantmen|merchant\s+brigs|ships|sail)\s+under\s+"
    r"(?P<escort>.+?)\s+from\s+(?P<a>.+?)\s+(?:for|to)\s+(?P<b>.+?)\s*$",
    re.I,
)


def _seated_captain(hull: Any) -> Any:
    """The model that holds her captain's station and can hear, or None: with one there she does not
    lie to for want of a captain."""
    from freesail.agents.agent import CAPTAIN
    from freesail.agents.harness import holder_of

    held = holder_of(hull, CAPTAIN) if hull is not None else None
    return None if held is None or held.agent.released or held.agent.paused else held


# The owner's words, approved on 1 and 2 January 2027: the sentence a captain is told, before the
# orders themselves, and why the station is sampled, which the model reads as the reason of its turn
# and in the notice that ends a stand-by
ORDERS_CHANGED_SAID = "Your orders are changed: "
ORDERS_CHANGED = "your orders are changed"


def _tell_her_captain(hull: Any, was: str) -> str:
    """Her intent changed, told to the model that holds her captain's station (the player has no
    seat at one): a word that wakes a captain standing by (carried fault 518: the change was written
    nowhere that could wake anyone, and the director was told that nobody held the station). The
    sentence is the owner's, approved on 1 January 2027. Nothing is told where the intent is the one
    it `was`. Returns what the order's answer says of it; "" where nobody is told."""
    from freesail.agents.agent import CAPTAIN
    from freesail.agents.harness import holder_of

    held, now = _seated_captain(hull), hull.captain.intent.words
    if now == was:
        return ""
    if held is None:
        # one paused has the word when resumed (the officer's reader's should); nobody has it yet
        held = holder_of(hull, CAPTAIN)
        if held is not None and not held.agent.released:
            held.add_word(f"{ORDERS_CHANGED_SAID}{now}.", ORDERS_CHANGED)
        return ""
    held.add_word(f"{ORDERS_CHANGED_SAID}{now}.", ORDERS_CHANGED)
    return "it is put to whoever holds her captain's station, as orders changed"


_DIVISION = re.compile(
    r"^detach\s+(?P<ships>.+?)\s+as\s+the\s+(?P<div>[\w' -]+?)\s+division"
    r"(?:\s+under\s+(?P<lead>.+?))?$",
    re.I,
)
_FORM = re.compile(
    r"^form\s+(?:the\s+)?(?P<formation>line\s+ahead|line\s+abreast|order\s+of\s+sailing|"
    r"close\s+order)(?:\s+in\s+(?P<cols>\w+)\s+columns?)?$",
    re.I,
)
_RECALL = re.compile(r"^recall\s+(?:the\s+)?(?P<div>[\w' -]+?)(?:\s+division)?$", re.I)
_SQUADRON_FORMS_WORDS = (
    "join <ship>; detach <ship>; detach <ship>, <ship> as the <name> division [under <ship>]; "
    "recall the <name> division; form the line ahead | the line abreast | the order of sailing "
    "[in N columns] | close order; goal <words>; commander <ship>; rendezvous <place>; dissolve"
)


def _ship_named(world: Any, words: str, what: str) -> Any:
    who = " ".join(str(words).split()).strip(" .'\"")
    low = who.lower()
    if low in ("the ship", "us", "me", "the player", "the player's ship", "our ship"):
        return "the ship"
    v = world.vessels.find(who.removeprefix("the ").removeprefix("The "))
    if v is None:
        raise WorldOrderError(f"No ship named {who!r} is on the sea to {what}.")
    return v


def _ids_named(world: Any, words: str, what: str) -> list[str]:
    parts = [p for p in re.split(r"\s*,\s*|\s+and\s+", words) if p.strip()]
    out = []
    for part in parts:
        v = _ship_named(world, part, what)
        out.append("the ship" if v == "the ship" else str(v.id))
    return out


def _ships_and_goal(world: Any, first: str, rest: str) -> tuple[str, str]:
    """The list of ships and the goal of `squadron: ... with <ship>, <ship>, <goal>`: the goal is
    the last of it, from the first clause no ship on the sea is named by (carried fault 532: the
    list ended at its first comma, and the other ships were the squadron's goal). A clause with a
    ship's name only misspelt, and more after it, is refused as no ship."""
    clauses = [c.strip() for c in rest.split(",") if c.strip()]
    ships = [first]
    while len(clauses) > 1:
        try:
            _ids_named(world, clauses[0].removeprefix("and "), "join the squadron")
        except WorldOrderError:
            if _GOAL_BEGINS.match(clauses[0]) is None:
                raise
            break
        ships.append(clauses.pop(0).removeprefix("and "))
    return ", ".join(ships), ", ".join(clauses)


# how a goal begins, as `captains.read_intent` and a set's goal have it
_GOAL_BEGINS = re.compile(
    r"^(?:bound|run|running|trad|keep|carry|cruis|blockad|escort|patrol|watch|chas|sail|for|to|home"
    r"|off|in|find|convoy|look|hold|stand|land|take|lie|proceed|make|join|guard|protect)\w*\b",
    re.I,
)


def _same_nation_or_refuse(world: Any, nation_id: str, vid: str, set_name: str) -> None:
    """A set is one nation's: a ship of another joins it only as a prize (74's), and the
    player's ship is her scenario's nation."""
    if vid == "the ship":
        ports = getattr(world, "dealings", None)
        own = str(getattr(ports, "ship_nation", "") or "") if ports is not None else ""
    else:
        own = str(getattr(world.vessels.get(vid), "nation", "") or "")
    if nation_id and own and own != nation_id:
        n = world.nations.get(own)
        raise WorldOrderError(
            f"{'The ship' if vid == 'the ship' else world.vessels.get(vid).name} is "
            f"{n.adjective}, and {set_name} is {world.nations.get(nation_id).adjective}: a ship "
            "of another nation sails in a set only as a prize."
        )


def _set_named(world: Any, name: str) -> Any:
    sets = getattr(world, "squadrons", None)
    sq = sets.find(name) if sets is not None else None
    if sq is None:
        known = ", ".join(s.name for s in (sets.sets if sets is not None else [])) or "none"
        raise WorldOrderError(
            f"No squadron named {name!r} is on the sea (the squadrons: {known}); make one with "
            "'squadron: \"<name>\" of <nation> under <ship> with <ship>, <ship>, <goal>'."
        )
    return sq


def _squadron(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`squadron "<name>": <act>` on a set, and `squadron: "<name>" of <nation> under <ship>
    [with <ship>, <ship>], <goal>` making one of ships on the sea."""
    from freesail.world.prizes import is_prize
    from freesail.world.squadrons import FORMATIONS, Squadron

    m = _SQUADRON_ACT.match(body)
    if m:
        sq = _set_named(world, m.group("name"))
        act = " ".join(m.group("act").split()).rstrip(".")
        low = act.lower()
        data: dict[str, Any] = {"squadron": sq.id}

        def acted(*more: str) -> None:
            # the set's own ships and whichever the act names: an act on a set is done to
            # every ship of it
            _touch(world, "squadron.act", ships=[*sq.members, str(sq.commander), *more])

        dm = _DIVISION.match(act)
        if dm:
            ids = _ids_named(world, dm.group("ships"), "be detached")
            lead = ids[0]
            if dm.group("lead"):
                v = _ship_named(world, dm.group("lead"), "lead the division")
                lead = "the ship" if v == "the ship" else str(v.id)
            for vid in ids:
                if vid not in sq.members:
                    raise WorldOrderError(
                        f"{sq._name_of(world, vid)} is no member of {sq.name}; the members: "
                        + ", ".join(sq._name_of(world, x) for x in sq.members)
                    )
            acted(lead, *ids)
            d = sq.detach(world, dm.group("div").strip(), lead, ids)
            world.record(
                Severity.NOTABLE,
                "squadron.detached",
                f"The {d.name} division detached from {sq.name} under {sq._name_of(world, lead)}.",
                data={"squadron": sq.id, "division": d.name, "leader": lead},
            )
            return (
                f"the {d.name} division of {sq.name} detached under {sq._name_of(world, lead)}: "
                + ", ".join(sq._name_of(world, x) for x in [lead, *d.members]),
                data | {"division": d.name, "leader": lead, "members": list(d.members)},
            )
        if low.startswith("join "):
            v = _ship_named(world, act[5:], "join the squadron")
            vid = "the ship" if v == "the ship" else str(v.id)
            _same_nation_or_refuse(world, sq.nation, vid, sq.name)
            acted(vid)
            other = world.squadrons.of(vid)
            if other is not None and other is not sq:
                other.leave(world, vid, f"to join {sq.name}")
            # a prize let go and taken back is a prize of the set again (carried fault 221)
            sq.join(world, vid, as_prize=v != "the ship" and is_prize(v))
            return f"{sq._name_of(world, vid)} joins {sq.name}", data | {"id": vid}
        if low.startswith("detach "):
            v = _ship_named(world, act[7:], "be detached")
            vid = "the ship" if v == "the ship" else str(v.id)
            if vid not in sq.members:
                raise WorldOrderError(f"{sq._name_of(world, vid)} is no member of {sq.name}.")
            if vid == sq.commander:
                raise WorldOrderError(
                    f"{sq._name_of(world, vid)} commands {sq.name}; name another commander "
                    f"first ('squadron \"{sq.name}\": commander <ship>')."
                )
            acted(vid)
            sq.leave(world, vid, "detached by order")
            brain = getattr(v, "brain", None) if v != "the ship" else None
            if brain is not None:
                brain.planned = False
                brain.state = None
            return f"{sq._name_of(world, vid)} detached from {sq.name}, on her own", data | {
                "id": vid
            }
        rm = _RECALL.match(act)
        if rm:
            name = rm.group("div").strip()
            acted()
            d = sq.recall(world, name)
            if d is None:
                raise WorldOrderError(
                    f"{sq.name} has no division named {name!r} detached"
                    + (f"; detached: {', '.join(sq.divisions)}" if sq.divisions else "")
                    + "."
                )
            world.record(
                Severity.NOTABLE,
                "squadron.recalled",
                f"The {d.name} division recalled to {sq.name}.",
                data={"squadron": sq.id, "division": d.name},
            )
            return f"the {d.name} division recalled to {sq.name}", data | {"division": d.name}
        fm = _FORM.match(act)
        if fm:
            formation = " ".join(fm.group("formation").lower().split())
            if formation not in FORMATIONS:
                raise WorldOrderError(
                    f"'{formation}' is no formation; say one of {', '.join(FORMATIONS)}."
                )
            acted()
            sq.formation = formation
            if fm.group("cols"):
                from freesail.orders.numbers import read_all

                cols = read_all(fm.group("cols"))
                if cols:
                    sq.columns = max(1, int(cols))
            sq._stations_tick = -1
            sq._note(world, f"{formation} by order")
            return f"{sq.name} forms the {formation}", data | {"formation": formation}
        if low.startswith("goal "):
            words = act[5:].strip()
            acted()
            sq._set_goal(world, words)
            sq.goal = words
            sq.made.pop("__goals__", None)  # a goal given is the set's own, not to be restored
            return f"the goal of {sq.name}: {words}", data | {"goal": words}
        if low.startswith("commander "):
            v = _ship_named(world, act[10:], "command the squadron")
            vid = "the ship" if v == "the ship" else str(v.id)
            acted(vid)
            sq.set_commander(world, vid)
            return f"{sq._name_of(world, vid)} commands {sq.name}", data | {"commander": vid}
        if low.startswith("rendezvous "):
            from freesail.world.ships import place_position

            place = act[11:].strip()
            found = place_position(world, place)
            if found is None:
                raise WorldOrderError(f"The chart knows no place named {place!r} for a rendezvous.")
            acted()
            sq.rendezvous = found[1]
            return f"the rendezvous of {sq.name}: {found[1]}", data | {"rendezvous": found[1]}
        if low in ("dissolve", "dissolved", "disperse", "part company"):
            acted()
            world.squadrons.remove(sq, world)
            return f"{sq.name} dissolved: every ship on her own", data
        raise WorldOrderError(f"'{act}' is nothing a squadron does; say {_SQUADRON_FORMS_WORDS}.")
    m = _SQUADRON_NEW.match(body)
    if m is None:
        raise WorldOrderError(
            "Say 'squadron \"<name>\": <act>' (the acts: "
            + _SQUADRON_FORMS_WORDS
            + ") or 'squadron: \"<name>\" of <nation> under <ship> with <ship>, <ship>, <goal>'."
        )
    nation = world.nations.find(m.group("nation").strip())
    if nation is None:
        raise WorldOrderError(f"'{m.group('nation')}' is no nation of the table.")
    with_words, goal = m.group("with"), m.group("goal").strip()
    if with_words:
        with_words, goal = _ships_and_goal(world, with_words, goal)
    cdr = _ship_named(world, m.group("cdr"), "command the squadron")
    cdr_id = "the ship" if cdr == "the ship" else str(cdr.id)
    members = [cdr_id]
    if with_words:
        members += [x for x in _ids_named(world, with_words, "join the squadron") if x != cdr_id]
    for x in members:
        _same_nation_or_refuse(world, nation.id, x, m.group("name"))
    merchant = sum(
        1
        for x in members
        if x != "the ship" and "merchant" in str(getattr(world.vessels.get(x), "description", ""))
    )
    kind = "convoy" if merchant >= max(1, len(members) // 2) else "squadron"
    _touch(world, "squadron.new", ships=list(members))
    sets = world.squadrons
    for x in members:
        other = sets.of(x)
        if other is not None:
            other.leave(world, x, f"to join {m.group('name')}")
    try:
        sq = Squadron.from_spec(
            world,
            {
                "name": m.group("name"),
                "kind": kind,
                "nation": nation.id,
                "commander": cdr_id,
                "members": members,
                "goal": goal,
            },
        )
        sets.add(sq, world)
    except ValueError as e:
        raise WorldOrderError(str(e)) from None
    if cdr_id != "the ship":
        brain = getattr(cdr, "brain", None)
        if brain is not None:
            try:
                brain.set_intent(goal)
                brain._plan()
            except ValueError as e:
                sets.remove(sq, world)
                raise WorldOrderError(f"the goal '{goal}': {e}") from None
            cdr.intent_words = brain.intent_words
    return (
        f"{sq.name} formed, a {kind} of {nation.name} under {sq._name_of(world, cdr_id)}: "
        + ", ".join(sq._name_of(world, x) for x in sq.members)
        + f"; the goal {goal}",
        {"squadron": sq.id, "kind": kind, "members": list(sq.members), "goal": goal},
    )


def _convoy(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`convoy: <n> merchantmen under <ship> from <port> for <port>`: a convoy the world's
    business draws now, in port at the first port bound for the second, under an escort of
    the nation's kind (or the ship named, when she is on the sea)."""
    m = _CONVOY_NEW.match(body)
    if m is None:
        raise WorldOrderError(
            "Say 'convoy: <n> merchantmen under <ship or a brig-sloop> from <port> for <port>'."
        )
    business = getattr(world, "business", None)
    if business is None:
        raise WorldOrderError(
            "The world's business is off in this scenario (`business: on`), and the convoys "
            "are its; put the ships on the sea with 'ship:' and form them with 'squadron:' "
            "instead."
        )
    from freesail.orders.numbers import read_all

    n = read_all(m.group("n"))
    if not n or int(n) < 1:
        raise WorldOrderError(f"'{m.group('n')}' is no number of merchantmen.")
    _touch(world, "convoy", enemy=_convoy_escort(world, m.group("escort"), m.group("a")))
    try:
        sq = business.draw_convoy(
            int(n), m.group("escort").strip(), m.group("a").strip(), m.group("b").strip()
        )
    except ValueError as e:
        raise WorldOrderError(str(e)) from None
    return (
        f"{sq.name} drawn: {len(sq.members) - 1} merchantmen under "
        f"{sq._name_of(world, sq.commander)}, {sq.goal}",
        {"squadron": sq.id, "members": list(sq.members), "goal": sq.goal},
    )


def _convoy_escort(world: Any, escort_words: str, from_port: str) -> tuple[str, str] | None:
    """(the escort's description, her nation's name) where a convoy's escort is an enemy
    of the player's ship, else None, read as the business draws her (`draw_convoy`): a
    description's own, of the first port's nation; a ship named, one of her kind and
    nation."""
    from freesail.world.ships import description_key

    words = " ".join(str(escort_words).split()).removeprefix("a ").removeprefix("an ")
    ports = getattr(world, "ports", None)
    a = ports.find(from_port.strip()) if ports is not None and ports.ports else None
    nation = str(getattr(a, "nation", "") or "")
    desc = description_key(words)
    if desc is None:
        v = world.vessels.find(words.removeprefix("the "))
        if v is None:
            return None  # no escort the business can draw: its own refusal follows
        desc, nation = str(v.description), str(v.nation)
    return _enemy_words(world, desc, nation)


def new_ship_spec(world: Any, body: str) -> dict[str, Any]:
    """A new ship's spec from `ship: a <description> "<name>" of <nation> at <place>,
    <goal>[, colours][, intent: <words>]`, each clause read and checked in turn, the
    refusal naming the clause at fault (package 68; the cold review of 2026-10-22, R-43:
    24 of a small model's 29 `ship:` orders refused, the errors blaming the wrong clause).
    Nothing is put on the sea: the director's channel checks the form with it before the
    doubt (R-41). A port in the `of` slot is her home port, and her nation its; a place on
    the land is refused with the nearest water named (61's simple half); a ship made in a
    port's harbour goes out by the port's track."""
    from freesail.world.ships import _goal_plan, description_key, place_position

    m = _SHIP_NEW.match(body)
    if m is None:
        raise WorldOrderError(
            "A ship order is 'ship: a <description> \"<name>\" of <nation> at <place>, <goal>' "
            "(then ', no colours' and ', intent: <the intent>' as wanted) or 'ship \"<name>\": "
            "<goal>' or 'ship \"<name>\": intent <the intent>'."
        )
    desc = " ".join(m.group("desc").split())
    if description_key(desc) is None:
        from freesail.world.ships import DESCRIPTIONS

        raise WorldOrderError(
            f"the description '{desc}' is no description a far-detail ship takes; say one of "
            f"{', '.join(DESCRIPTIONS)} (with any words before it: 'a French lugger')"
        )
    said_nation = " ".join(m.group("nation").split())
    nation = world.nations.find(said_nation)
    home = None
    if nation is None:
        ports = getattr(world, "dealings", None)
        home = ports.find(said_nation) if ports is not None and ports.ports else None
        if home is not None:
            nation = world.nations.find(str(getattr(home, "nation", "") or ""))
    if nation is None:
        raise WorldOrderError(
            f"the nation '{said_nation}' is no nation of the table and no port of the world"
        )
    where = " ".join(m.group("where").split())
    found = place_position(world, where)
    if found is None:
        raise WorldOrderError(
            f"the place '{where}' is no position and no place of the chart (say '49 30 N 5 "
            "50 W', a port or a named feature)"
        )
    on_land = _on_the_land(world, found[0])
    if on_land:
        raise WorldOrderError(f"the place '{where}' {on_land}")
    said, lies = _peel_anchor(m.group("goal"))
    goal, no_colours, intent = _peel_tails(said)
    letter: dict[str, Any] | None = None
    lm = _LETTER.match(goal)
    if lm:
        goal = lm.group("goal")
        letter = {"text": lm.group("text"), "origin": (lm.group("origin") or "").strip()}
    try:
        _goal_plan(world, goal or "bound for Falmouth", found[0])
    except ValueError as e:
        raise WorldOrderError(f"the goal '{goal}': {e}") from None
    spec: dict[str, Any] = {
        "description": desc,
        "name": m.group("name"),
        "nation": nation.id,
        "position": where,
        "goal": goal,
        "colours": "none" if no_colours else "shown",
    }
    harbour = _harbour_of(world, found[0])
    if harbour is not None:
        # made in a port's harbour, she goes out by its track (the pilot's way out), not
        # across the land
        spec["departing"] = harbour.id
    if intent:
        spec["intent"] = intent
    if lies:
        from freesail.world.ships import said_at_anchor, too_deep_to_anchor

        spec["lies"] = lies
        try:
            said_at_anchor(spec)
        except ValueError as e:
            raise WorldOrderError(str(e)) from None
        deep = too_deep_to_anchor(world, found[0])
        if deep:
            raise WorldOrderError(f"she cannot be at anchor at '{where}': {deep}")
    if letter is not None:
        spec["letter"] = {
            "text": letter["text"],
            "origin": letter["origin"] or m.group("name"),
        }
    return spec


def _on_the_land(world: Any, pos: Any) -> str:
    """Why a place is no place to put a ship (package 68; the cold review of 2026-10-22,
    R-43 and E2 F15: a hull put "on the land by the chart" on a reason that did not answer
    it): on the land by the chart, with the nearest water a ship floats in named; "" for a
    place in the water or off the chart."""
    from freesail.world.geo import Position, bearing_and_distance, format_position

    chart = getattr(world, "chart", None)
    if chart is None or not chart.contains(pos):
        return ""
    depth = chart.depth_at(pos)
    if depth is None or depth > 0.0:
        return ""
    water = None
    step = units.CABLE / 2
    for k in range(1, 101):  # out to five miles, by half cables
        r = k * step
        for i in range(32):
            a = math.radians(i * 11.25)
            p = pos.advanced(r * math.sin(a), r * math.cos(a))
            if chart.contains(p):
                d = chart.depth_at(p)
                if d is not None and d >= SHIP_WATER_M:
                    water = p
                    break
        if water is not None:
            break
    if water is None:
        return "is on the land by the chart, and no water a ship floats in lies within five miles"
    bearing, metres = bearing_and_distance(pos, water)
    near = format_position(Position(water.lat_deg, water.lon_deg))
    return (
        f"is on the land by the chart, and no ship is put there; the nearest water she floats "
        f"in is {units.point_name(units.deg_to_rad(bearing))} of it, "
        f"{metres / units.CABLE:.0f} cables off, at {near}"
    )


def _harbour_of(world: Any, pos: Any) -> Any:
    """The port in whose harbour the place lies (its roads or its anchorage within
    `HARBOUR_NM`), or None (package 68)."""
    ports = getattr(world, "dealings", None)
    if ports is None or not getattr(ports, "ports", None):
        return None
    best = None
    for port in ports.ports.values():
        try:
            _spot, nm = port.nearest_spot(pos)
        except Exception:  # noqa: BLE001  (a port with no spots)
            continue
        if nm <= HARBOUR_NM and (best is None or nm < best[1]):
            best = (port, nm)
    return best[0] if best is not None else None


def form_error(world: Any, order: WorldOrder) -> str | None:
    """Why an order's form cannot be performed, in words, or None (package 68; the cold
    review of 2026-10-22, R-41: the doubt was judged before the form, so a malformed
    order came back only "doubted", and a small model took it for a working template):
    checked before the doubt, so that a doubted order is one that can be performed. The
    new ship's form (`new_ship_spec`) today; every other form is checked as it is
    performed, as before."""
    if order.channel != "ship" or _SHIP_GOAL.match(order.text) is not None:
        return None
    try:
        new_ship_spec(world, order.text)
    except WorldOrderError as e:
        return str(e)
    return None


def is_hand(order: WorldOrder) -> bool:
    """Whether the order is the director's hand (`ship "X": order ...`; package 62)."""
    if order.channel != "ship":
        return False
    m = _SHIP_GOAL.match(order.text)
    return m is not None and _HAND_TAIL.match(m.group("goal")) is not None


def _players_ship(world: Any, name: str) -> bool:
    """Whether a ship's name in an order is the player's own ship's."""
    key = " ".join(str(name).lower().split()).removeprefix("the ")
    ship = getattr(world, "ship", None)
    own = " ".join(str(getattr(ship, "name", "") or "").lower().split()).removeprefix("the ")
    return bool(key) and key in ("ship", own)


def _hand_reach(world: Any, name: str) -> str | None:
    """The rule of reach for the hand (spec M7b §3; package 62): why no order may be given
    through her captain, in words, or None. The player's own ship is never the hand's (her
    captain is the player's at the prompt, or a model's); a ship whose captain's station a
    model or the player holds is his holder's to order."""
    if _players_ship(world, name):
        from freesail.agents.agent import CAPTAIN

        if is_observer(getattr(world, "players", world)):
            # an observed world (package 82, item 1) has no ship of the player's
            return (
                "No ship of the player's: this world is observed ('ship: none'); name a ship "
                "by her own name"
            )
        who = next((w for st, _p, w in held_stations(world) if st == CAPTAIN), "the player")
        players = getattr(world, "players", None)
        if players is not None and getattr(world, "own", None) is not players:
            # the followed ship, whose prompt is the player's (package 82, item 2)
            return (
                f"{name} is the followed ship, and her captain is held by {who}: the "
                "director moves no sail of hers and gives no order of hers (follow another "
                "to hand her back to her own captain)"
            )
        return (
            f"{name} is the player's own ship, and her captain is held by {who}: the director "
            "moves no sail of hers and gives no order of hers"
        )
    vessel = world.vessels.find(name)
    if vessel is None or vessel.done:
        return None
    from freesail.world.crews import captain_held_by

    held = captain_held_by(vessel)
    if held is None:
        return None
    person, who = held
    return (
        f"{vessel.name}'s captain ({person}) is held by {who}: his orders are his holder's own, "
        "and nobody gives one through him; write to him instead ('message: ...')"
    )


def _hand(world: Any, name: str, words: str | None) -> tuple[str, dict[str, Any]]:
    """`ship "X": order <words>` (the hand) or `ship "X": crewed` (words None): see
    `crews.hand` and `crews.ask_crewed`; the rule of reach whoever gives it."""
    from freesail.world import crews

    held = _hand_reach(world, name)
    if held:
        raise WorldOrderError(held)
    vessel = world.vessels.find(name)
    if vessel is None or vessel.done:
        raise WorldOrderError(f"No ship named {name!r} is on the sea.")
    _touch(
        world,
        "ship.crewed" if words is None else "ship.hand",
        ships=[str(vessel.id)],
        hand=" ".join(str(words or "").split()),
    )
    try:
        if words is None:
            said = crews.ask_crewed(world, vessel)
        else:
            said = crews.hand(world, vessel, words)
    except ValueError as e:
        raise WorldOrderError(str(e).rstrip(".")) from None
    data: dict[str, Any] = {"id": vessel.id}
    if words is None:
        data["crewed"] = True
    else:
        data["hand"] = " ".join(words.split())
    return said, data


# ---------------------------------------------------------------------------
# message
# ---------------------------------------------------------------------------

_MESSAGE_AT = re.compile(
    r"^message:\s*at\s+(?P<port>[\w' -]+?)\s+from\s+(?P<origin>.+?)"
    r"(?:\s+for\s+\"(?P<for>[^\"]+)\")?\s*:\s*\"(?P<text>[^\"]*)\"\s*$",
    re.I,
)
_MESSAGE_BY = re.compile(
    r"^message:\s*by\s+(?:a|the)\s+cutter\s+from\s+(?P<port>[\w' -]+?)\s+from\s+"
    r"(?P<origin>.+?)(?:\s+to\s+(?P<to>the\s+[\w' -]+?|\"[^\"]+\"))?"
    r"(?:\s+for\s+\"(?P<for>[^\"]+)\")?\s*:\s*\"(?P<text>[^\"]*)\"\s*$",
    re.I,
)


def _message(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    from freesail.world.people import Message

    ports = getattr(world, "dealings", None)
    m = _MESSAGE_AT.match(body)
    if m:
        port = ports.find(m.group("port")) if ports is not None else None
        if port is None:
            raise WorldOrderError(f"'{m.group('port')}' is no port of the world.")
        # a letter for one of the people (package 100, step 2): `for "<name>"`, handed him
        # sealed when it comes aboard; else the captain's
        addressee = (m.group("for") or "").strip()
        _touch(world, "message.at")
        port.letters.append(
            Message(m.group("text"), m.group("origin").strip(), addressee or "captain")
        )
        said = f"a letter from {m.group('origin').strip()} left at {port.name}"
        data = {"port": port.id, "origin": m.group("origin").strip()}
        if addressee:
            said += f" for {addressee}"
            data["for"] = addressee
        return said, data
    m = _MESSAGE_BY.match(body)
    if m:
        port = ports.find(m.group("port")) if ports is not None else None
        if port is None:
            raise WorldOrderError(f"'{m.group('port')}' is no port of the world.")
        origin = m.group("origin").strip()
        _touch(world, "message.by")  # she comes to a ship from outside, by what she models
        to_words = (m.groupdict().get("to") or "").strip()
        target = hull_named(world, to_words) if to_words else world
        spec = {
            "description": "cutter",
            "name": f"the {port.name} cutter",
            "nation": port.nation,
            "position": port.shore.position,
            "goal": "carrying a letter to the ship",
            "letter": {"text": m.group("text"), "origin": origin},
        }
        addressee = (m.group("for") or "").strip()
        if addressee:
            spec["letter"]["to"] = addressee  # package 100, step 2
        from freesail.world.ships import vessel_from_spec

        world.vessels.serial += 1
        vessel = vessel_from_spec(world, spec, world.vessels.serial)
        vessel.letter.carried_by = f"the {port.name} cutter"
        words = f"a cutter sent from {port.name} with a letter from {origin}"
        data = {"port": port.id, "origin": origin, "id": vessel.id}
        if addressee:
            words += f" for {addressee}"
            data["for"] = addressee
        if target is not world:
            # a letter to another hull (package 84, step 9): the cutter steers for her body
            # and the letter comes aboard her within hail (`Vessels.tick`)
            vessel.letter.to_hull = str(target.id)
            words += f" for the {getattr(target.ship, 'name', target.id)}"
            data["ship"] = str(target.id)
        world.vessels.add(vessel)
        return words, data
    raise WorldOrderError(
        "A message order is 'message: at <port> from <origin>: \"<text>\"' or 'message: by a "
        'cutter from <port> from <origin>: "<text>"\'.'
    )


# ---------------------------------------------------------------------------
# port
# ---------------------------------------------------------------------------

_PORT = re.compile(
    r"^port\s+(?P<port>\"[^\"]+\"|[\w-]+)\s*:\s*"
    r"(?P<what>closed to|open to|price of|the court condemns|the court restores)\s+"
    r"(?P<rest>.+?)\s*$",
    re.I,
)


def _port(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    ports = getattr(world, "dealings", None)
    m = _PORT.match(body)
    if m is None:
        raise WorldOrderError(
            "A port order is 'port <id>: closed to <nation>', 'port <id>: open to <nation>' or "
            "'port <id>: price of <good> <pounds>'."
        )
    port = ports.find(m.group("port").strip('"')) if ports is not None else None
    if port is None:
        raise WorldOrderError(f"'{m.group('port')}' is no port of the world.")
    what, rest = m.group("what").lower(), m.group("rest").strip()
    if what in ("the court condemns", "the court restores"):
        # the prize court's sentence by the director's word (package 74, the design's §5.2):
        # the court's whim is a plausible cause; doubted where the rule gives otherwise
        return _court_word(world, port, what, rest)
    if what in ("closed to", "open to"):
        nation = world.nations.find(rest)
        if nation is None:
            raise WorldOrderError(f"'{rest}' is no nation of the table.")
        _touch(world, "port", stance=what, nation=str(nation.id))
        if what == "closed to":
            if nation.id not in port.closed_to:
                port.closed_to.append(nation.id)
            words = f"{port.name} closed to {nation.people}"
        else:
            port.closed_to = [n for n in port.closed_to if n != nation.id]
            words = f"{port.name} open to {nation.people}"
        return words, {"port": port.id, "nation": nation.id, "closed_to": list(port.closed_to)}
    pm = re.match(r"^(?P<good>.+?)\s+(?P<pounds>[\d.]+)$", rest)
    if pm is None:
        raise WorldOrderError("Say 'port <id>: price of <good> <pounds a ton>'.")
    good = port.market.find(pm.group("good"))
    if good is None:
        raise WorldOrderError(f"{port.name} deals in no '{pm.group('good')}'.")
    _touch(world, "port", stance="price of")
    good.price = _figure(pm.group("pounds"))
    return f"the price of {good.good} at {port.name} set at £{good.price:g} a ton", {
        "port": port.id,
        "good": good.good,
        "pounds": good.price,
    }


# ---------------------------------------------------------------------------
# person
# ---------------------------------------------------------------------------

_PERSON = re.compile(
    r"^person:\s*(?P<role>[\w' -]+?)\s+\"(?P<name>[^\"]+)\"\s+"
    r"(?:(?P<aboard>aboard)(?:\s+in\s+the\s+(?P<place>[\w' -]+))?|ashore\s+at\s+(?P<port>[\w' -]+))"
    r"(?:,\s*skill\s+(?P<skill>[\d.]+))?\s*$",
    re.I,
)


# A person made from words (spec M7b §8; package 52): `person: make "<name>"` and, after
# commas, what the words say of him in any order: a role ('a Guernsey pilot', with an age
# at its end, 'of sixty'), an age ('aged sixty', 'sixty years old'), a place aboard ('aboard
# in the cabin', 'in the gunroom') or ashore ('ashore at Brest', 'at Brest'), and any other
# words as his line of history.
_MAKE = re.compile(r'^person:\s*make\s+"(?P<name>[^"]+)"\s*(?:,\s*(?P<rest>.*?))?\s*$', re.I)
# A person moved: `person: "Mr Fox" comes aboard [as <station>]`, `... goes ashore`,
# `... leaves the ship at <port>` (the name quoted, or bare before the verb).
_MOVE = re.compile(
    r'^person:\s*(?:"(?P<name>[^"]+)"|(?P<bare>.+?))\s+(?P<move>comes\s+aboard'
    r"(?:\s+(?P<ship>the\s+[\w' -]+?|\"[^\"]+\"))?"
    r"(?:\s+as\s+(?:the\s+|a\s+|an\s+)?(?P<station>.+?))?|goes\s+ashore"
    r"|goes\s+aboard\s+(?P<to>the\s+[\w' -]+?|\"[^\"]+\")(?:\s+by\s+the\s+boat)?"
    r"|(?P<within>(?:goes|comes)\s+on\s+deck|(?:goes\s+|comes\s+)?to\s+the\s+[\w ]+?)"
    r"|leaves\s+the\s+ship\s+at\s+(?P<port>.+?))\s*$",
    re.I,
)
_AGE = re.compile(
    r"^(?:aged\s+(?P<a>[\w -]+?)(?:\s+years?)?|(?P<b>[\w -]+?)\s+years?(?:\s+old|\s+of\s+age)?"
    r"|of\s+(?P<c>[\w -]+?)(?:\s+years?(?:\s+of\s+age)?)?)$",
    re.I,
)
_ROLE_AGE = re.compile(
    r"^(?P<head>.+?)\s+of\s+(?P<n>[\w -]+?)(?:\s+years?(?:\s+of\s+age)?)?$", re.I
)
_ABOARD_AT = re.compile(r"^(?:aboard|on\s+board)(?:\s+(?:in|on)\s+(?P<place>.+))?$", re.I)
_IN_PLACE = re.compile(r"^(?:in|on|onto|into)\s+(?P<place>.+)$", re.I)
# A ship named in a made person's words (package 68; the cold review of 2026-10-22, R-15:
# "aboard the Two Brothers" fell into his history and "on the quarterdeck" made him the
# player's, three foreign captains on the Sherbourne's quarterdeck): "aboard the Lydia",
# "on board the Lydia", "onto the Sherbourne's quarterdeck", "on the quarterdeck of
# Cudlip's Boat". The player's own ship by her name is aboard, at the place said; another
# is refused in words, the people of other ships being no people of this world's.
_ABOARD_SHIP = re.compile(r"^(?:aboard|on\s+board(?:\s+of)?)\s+(?P<ship>.+)$", re.I)
_SHIPS_PLACE = re.compile(
    r"^(?:in|on|onto|into)\s+(?:the\s+)?(?P<ship>.+?)['\u2019]s?\s+(?P<place>[\w ]+)$", re.I
)
_PLACE_OF_SHIP = re.compile(
    r"^(?:in|on|onto|into|aboard)\s+(?:the\s+)?(?P<place>[\w ]+?)\s+of\s+(?P<ship>.+)$", re.I
)
_ASHORE_AT = re.compile(r"^ashore(?:\s+(?:at|in)\s+(?P<port>.+))?$", re.I)
_AT_PORT = re.compile(r"^(?:at|of)\s+(?P<port>.+)$", re.I)
# A person put ashore or taken aboard by a boat within this many miles of the port's roads
# (judgement: a shore boat or the pilot's comes off to a ship lying off the port, and the
# pilots board at their stations some miles out; spec M7b §8's movements are doubted beyond).
BOAT_REACH_NM = 6.0
# A person made from words with no skill said has the old form's (`person: ... skill`).
MADE_SKILL = 0.7


def _age_of(words: str) -> int:
    """An age in years from the words ('sixty', '60', 'sixty two'), or 0."""
    from freesail.orders.numbers import read_all

    n = read_all(" ".join(str(words).replace("-", " ").split()))
    return int(n) if n is not None and 0 < n < 120 else 0


def _role_of(words: str) -> tuple[str, list[str]]:
    """(the role, the words that qualify it) from 'Guernsey pilot', 'merchant of Brest',
    'retired master's mate': the role the people's table knows at its end, else its last
    word; the rest kept as said."""
    from freesail.world.people import ROLE_WORDS

    quals: list[str] = []
    om = re.match(r"^(?P<head>.+?)\s+(?P<of>of\s+.+)$", words, re.I)
    if om is not None:
        words, quals = om.group("head"), [om.group("of")]
    parts = words.split()
    low = [w.lower() for w in parts]
    for n in range(min(3, len(parts)), 0, -1):
        tail = " ".join(low[-n:])
        if tail in ROLE_WORDS:
            head = " ".join(parts[:-n])
            return ROLE_WORDS[tail], [x for x in [head, *quals] if x]
    head = " ".join(parts[:-1])
    return (low[-1] if low else ""), [x for x in [head, *quals] if x]


def _port_miles(world: Any, port: Any) -> float | None:
    """The miles from the ship to the port's nearest roads or mooring, or None."""
    pos = getattr(world, "position", None)
    if pos is None or port is None:
        return None
    return float(port.nearest_spot(pos)[1])


def _ship_said(world: Any, phrase: str, places: Any) -> tuple[bool, str] | None:
    """A ship named in a made person's words (package 68, R-15): (whether she is the
    player's own, the place aboard said with her, or ""), None where the phrase names no
    ship. 'aboard <words>' names a ship whatever the words, unless they are the places'
    form ('aboard, in the cabin'); "<ship>'s <place>" and "<place> of <ship>" only where
    the ship is a vessel of the world or the player's own, or the place one aboard."""
    own = " ".join(str(getattr(getattr(world, "ship", None), "name", "") or "").split())
    vessels = getattr(world, "vessels", None)

    def _is_own(words: str) -> bool:
        key = " ".join(words.lower().split()).removeprefix("the ")
        if key in ("her", "us", "here", "ship", "this ship", "our ship"):
            return True
        name = own.lower().removeprefix("the ")
        return bool(name) and (key == name or key.startswith(name + " "))

    def _vessel(words: str) -> Any:
        if vessels is None:
            return None
        parts = words.split()
        for n in range(len(parts), 0, -1):
            found = vessels.find(" ".join(parts[:n]))
            if found is not None:
                return found
        return None

    m = _ABOARD_SHIP.match(phrase)
    if m is not None and _ABOARD_AT.match(phrase) is None:
        return _is_own(m.group("ship")), ""
    m = _PLACE_OF_SHIP.match(phrase)
    if m is not None:
        found = places.find(m.group("place"))
        ship = m.group("ship")
        if (found is not None and found.aboard) or _is_own(ship) or _vessel(ship) is not None:
            return _is_own(ship), (found.id if found is not None and found.aboard else "")
    m = _SHIPS_PLACE.match(phrase)
    if m is not None:
        ship = m.group("ship")
        found = places.find(m.group("place"))
        aboard_place = found is not None and found.aboard
        if _is_own(ship) or _vessel(ship) is not None or (aboard_place and not _a_person(ship)):
            return _is_own(ship), (found.id if aboard_place else "")
    return None


def _a_person(words: str) -> bool:
    """Whether the words before a "'s" name a person or a role ('the master's cabin',
    'the captain's', "Mr Fox's"), not a ship (package 68)."""
    from freesail.world.people import ROLE_WORDS

    key = " ".join(str(words).lower().split()).removeprefix("the ")
    if key in ROLE_WORDS or key in ("captain", "his", "her", "my", "our", "your"):
        return True
    return key.startswith(("mr ", "mrs ", "captain ", "capitaine ", "monsieur ", "senhor "))


def _ship_words_of(phrase: str) -> str:
    """The ship's words of a phrase that names one ('aboard the Raven' -> 'the Raven')."""
    for pat in (_ABOARD_SHIP, _PLACE_OF_SHIP, _SHIPS_PLACE):
        m = pat.match(phrase)
        if m is not None:
            return m.group("ship").strip()
    return phrase


def _name_borne(world: Any, name: str) -> bool:
    """Whether a name is borne already, for the refusal of a second person made by it
    (package 118, as the lead drew the line on 2026-11-19): one the World's own people
    answer to (`People.find`, by his name or his surname, as before); or the whole name,
    with or without 'Mr', borne by a person made or named by a world order, or by anybody
    ashore. Never by the company of another hull (a director cannot know them, and two men
    of one name in two ships is the world as it is)."""
    if world.people.find(name) is not None:
        return True
    from freesail.world.hulls import world_of
    from freesail.world.people import bears_the_name

    root = world_of(world)
    key = " ".join(str(name).lower().split()).removeprefix("mr ").removeprefix("mister ")
    if key in (root.__dict__.get("names_by_orders") or ()):
        return True
    registry = getattr(root, "registry", None)
    everyone = registry.persons() if registry is not None else []
    return any(bears_the_name(p, name) and not getattr(p, "aboard", True) for p in everyone)


def _named_by_an_order(world: Any, name: str) -> None:
    """The whole name of a person a world order made or named, kept on the World for the
    refusal of a second making (`_name_borne`), whatever hull he is of."""
    from freesail.world.hulls import world_of

    root = world_of(world)
    key = " ".join(str(name).lower().split()).removeprefix("mr ").removeprefix("mister ")
    root.__dict__["names_by_orders"] = tuple(root.__dict__.get("names_by_orders") or ()) + (key,)


def _make_person(world: Any, name: str, rest: str) -> tuple[str, dict[str, Any]]:
    """`person: make "<name>", <the words>`: a person with an outline from the words, among
    the world's people from now on (spec M7b §8; package 52)."""
    from freesail.world.people import TRADE_PLACES, Outline, Person
    from freesail.world.places import PLACES, Places, place_words

    name = " ".join(str(name).split())
    if not name:
        raise WorldOrderError(
            "A person made from words wants a name: 'person: make \"Mr Fox\", ...'."
        )
    if _name_borne(world, name):
        raise WorldOrderError(f"{name} is among the people already.")
    ports = getattr(world, "dealings", None)
    places = Places()
    role, quals, age, history, rank = "", [], 0, [], ""
    aboard: bool | None = None
    place, port_words = "", ""
    ashore_said: list[tuple[str, str]] = []
    for phrase in [" ".join(x.split()) for x in str(rest).split(",") if x.strip()]:
        low = phrase.lower()
        am = _AGE.match(low)
        if am is not None and _age_of(am.group("a") or am.group("b") or am.group("c") or ""):
            age = _age_of(am.group("a") or am.group("b") or am.group("c") or "")
            continue
        said = _ship_said(world, phrase, places)
        if said is not None:
            own, at = said
            if not own:
                # another ship's hull (package 84, step 9): he is made aboard her, of her
                # company, by her own names; the other phrases as said
                ship_words = _ship_words_of(phrase)
                target = hull_named(world, ship_words)
                others = [
                    x
                    for x in [" ".join(y.split()) for y in str(rest).split(",") if y.strip()]
                    if x != phrase
                ]
                rest_hers = ", ".join(others + [f"aboard{', in the ' + at if at else ''}"])
                words, data = _make_person(target, name, rest_hers)
                return _on_hull_words(world, target, words, data)
            aboard, place = True, (at or place)
            continue
        m = _ABOARD_AT.match(phrase)
        if m is not None:
            aboard = True
            found = places.find(m.group("place")) if m.group("place") else None
            if m.group("place") and (found is None or not found.aboard):
                raise WorldOrderError(
                    f"'{m.group('place')}' is no place aboard; the places are "
                    f"{', '.join(p.name for p in PLACES.values() if p.aboard)}."
                )
            place = found.id if found is not None else ""
            continue
        m = _ASHORE_AT.match(phrase)
        if m is not None:
            aboard, port_words = False, (m.group("port") or "").strip()
            continue
        if not role and low.startswith(("a ", "an ", "the ")):
            words = phrase.split(None, 1)[1] if " " in phrase else ""
            rm = _ROLE_AGE.match(words)
            if rm is not None and _age_of(rm.group("n")):
                age, words = _age_of(rm.group("n")), rm.group("head")
            role, quals = _role_of(words)
            rank = " ".join(words.split())  # who he is, as said: 'Guernsey pilot'
            continue
        m = _IN_PLACE.match(phrase)
        found = places.find(m.group("place")) if m is not None else None
        if found is not None and found.aboard:
            aboard, place = True, found.id
            continue
        m = _AT_PORT.match(phrase)
        if m is not None and ports is not None and ports.find(m.group("port")) is not None:
            aboard, port_words = False, m.group("port").strip()
            continue
        # a place ashore ('in the tavern', 'at the counting house'; package 53), read once
        # the port is known, and his history's words else
        m = _IN_PLACE.match(phrase) or _AT_PORT.match(phrase)
        if m is not None:
            ashore_said.append((phrase, m.groupdict().get("place") or m.group("port") or ""))
        history.append(phrase)
    port = None
    if aboard is False:
        if port_words:
            port = ports.find(port_words) if ports is not None else None
            if port is None:
                raise WorldOrderError(f"'{port_words}' is no port of the world.")
        else:
            near = ports.nearest() if ports is not None else None
            if near is None:
                raise WorldOrderError("Ashore where? Say 'ashore at <port>'.")
            port = near[0]
    else:
        aboard = True
        place = place or TRADE_PLACES.get(role, "cabin")
    ashore_at = ""
    if not aboard and port is not None:
        from freesail.world.places import find_port_place

        for phrase, words in ashore_said:
            found = find_port_place(port, words)
            if found is not None:
                ashore_at = found.id
                history.remove(phrase)
                break
    _touch(world, "person.make", hull=world if aboard else None)
    outline = Outline(
        role=role,
        rank=rank or role,
        place=place if aboard else "",
        history="; ".join(history),
        age=age,
        said=" ".join(str(rest).split()),
    )
    pid = re.sub(r"[^a-z0-9]+", "_", f"{role} {name}".lower()).strip("_")
    person = Person(
        pid,
        name,
        role,
        MADE_SKILL,
        place=place if aboard else "shore",
        aboard=bool(aboard),
        port=port.id if port is not None else None,
        outline=outline,
        ashore_at=ashore_at,
    )
    world.people.add(person)
    _named_by_an_order(world, name)
    where = place_words(place) if aboard else f"ashore at {port.name}"
    if ashore_at:
        from freesail.world.movement import ashore_place_words

        where += f", {ashore_place_words(ashore_at, port)}"
    data: dict[str, Any] = {"id": pid, "name": name, "role": role, "aboard": bool(aboard)}
    if age:
        data["age"] = age
    if aboard:
        data["place"] = place
    else:
        data["port"] = port.id
        if ashore_at:
            data["ashore_at"] = ashore_at
    return f"{person.outline_words().rstrip('.')}; made from words, {where}", data


def _ship_words_own(world: Any, words: str) -> bool:
    key = " ".join(str(words).split()).strip('"').lower().removeprefix("the ")
    own = str(getattr(getattr(world, "ship", None), "name", "") or "").lower()
    return key in ("ship", "us", "her", "this ship", "our ship") or (bool(own) and key == own)


def _person_anywhere(world: Any, name: str) -> Any:
    """A person by his name among every hull's company (the one registry; package 84,
    step 9), the World's own asked first."""
    found = world.people.find(name)
    if found is not None:
        return found
    key = " ".join(str(name).lower().split())
    registry = getattr(world, "registry", None)
    everyone = registry.persons() if registry is not None else []
    # the name whole first; the surname only when one person of the world bears it (the
    # lead's review of step 9: two Mr Popes on two hulls)
    from freesail.world.people import bears_the_name

    for p in everyone:
        if bears_the_name(p, key):  # whole, with or without 'Mr' (package 118)
            return p
    surname = key.removeprefix("mr ").removeprefix("mister ")
    by_surname = [p for p in everyone if str(getattr(p, "surname", "")).lower() == surname]
    return by_surname[0] if len(by_surname) == 1 else None


def _no_held_person(world: Any, person: Any, how: str = "goes by his own word") -> None:
    """THE ONE CHECK of the two forms by which the director's hand walks a person about: `goes
    to the <place>` and `goes aboard ... by the boat`. Is this MAN (and not a man of his name)
    the person of a station somebody holds, in ANY ship? A model's own person is its body in the
    world, and is walked about by nobody but that model and his ship's own orders (the door's
    reader's must on 32885671: a stand-in seated as the Lynx's officer of the watch was put in
    her hold by the director, "done"). The rule of reach (`_touch`) looks a name up among the
    giving ship's people alone; this asks over every ship, for the man. NOT asked of `comes
    aboard the <ship>`: that is the director's own placing of a person, by which a held station
    is carried to another ship and home again, and it stands as it was (`tests/
    test_between_hulls.py`, `tests/test_captain_away.py`, which a first cut of this check
    broke)."""
    hulls = [world, *(getattr(world, "hulls", None) or {}).values()]
    for hull in {id(h): h for h in hulls}.values():
        stations = getattr(hull, "stations", None)
        try:
            held = held_stations(hull)
        except Exception:  # noqa: BLE001  (a hull with no muster binds nobody)
            continue
        for st, _who, holder in held:
            try:
                him = stations.holder(st) if stations is not None else None
            except Exception:  # noqa: BLE001
                him = None
            if him is person:
                raise WorldOrderError(
                    f"{person.name} holds the {st}'s station ({holder}); the director moves no "
                    f"held person: his holder {how}"
                )


def _ship_of_words(world: Any, person: Any) -> str:
    """'the Lynx': the ship a person is of, for telling two of one name apart."""
    from freesail.world.movement import hull_name, hull_of

    home = str(getattr(person, "home", "") or "")
    hull = hull_of(world, home)
    if hull is not None:
        return f"the {hull_name(hull).removeprefix('the ')}"
    return str(world.people._her_name(home))


def _the_man(world: Any, name: str) -> Any:
    """One man by his name among every ship's people, for a form that moves him where he
    stands: `"Mr Newton"`, or `"Mr Newton of the Lynx"` where two ships each have a man of that
    name. TWO OF ONE NAME ARE ASKED ABOUT, never the first found (the door's reader on
    32885671, made general by the lead's ruling); None for nobody."""
    from freesail.world.people import bears_the_name

    registry = getattr(world, "registry", None)
    everyone = [p for p in (registry.persons() if registry is not None else [])]
    said = " ".join(str(name).split())
    m = re.match(r"^(?P<who>.+?)\s+of\s+(?:the\s+)?(?P<ship>[\w' -]+)$", said, re.I)
    if m is not None:
        ship = m.group("ship").strip().lower()
        hers = [
            p
            for p in everyone
            if bears_the_name(p, m.group("who"))
            and _ship_of_words(world, p).removeprefix("the ").lower() == ship
        ]
        if len(hers) == 1:
            return hers[0]
    named = [p for p in everyone if bears_the_name(p, said)]
    if len(named) > 1:
        each = ", ".join(f"{p.name} of {_ship_of_words(world, p)}" for p in named)
        raise WorldOrderError(
            f"{len(named)} men answer to '{said}': {each}. Say which, with his ship, as "
            f"'{named[0].name} of {_ship_of_words(world, named[0])}'"
        )
    if named:
        return named[0]
    return (
        world.people.find(said) or world.people.find_aboard(said) or _person_anywhere(world, said)
    )


def _goes_aboard_by_the_boat(world: Any, name: str, to_words: str) -> tuple[str, dict[str, Any]]:
    """`person: "<name>" goes aboard the <ship> by the boat` (package 82; the design's
    §2): a person of any hull's company put aboard another by his ship's boat, the boat's
    errand (`Dealings.send_boat_to`) as his captain would send it; refused in words for a
    person ashore or in a boat, for a held station's person (the rule of reach) and where
    the two hulls are beyond a boat's pull of each other."""
    from freesail.orders.errors import OrderError
    from freesail.world.movement import hull_name, hull_of

    person = _person_anywhere(world, name)
    if person is None:
        raise WorldOrderError(
            f"Nobody named {name} is among the people; make him first: 'person: make "
            f'"{name}", ...\'.'
        )
    target = hull_named(world, to_words)
    if target is world:
        target = world.players
    here = hull_of(world, getattr(person, "hull", None))
    if here is None:
        from freesail.world.places import place_words

        raise WorldOrderError(
            f"{person.name} is {place_words(getattr(person, 'where', 'shore'))}: a person "
            "goes aboard another ship by the boat from the ship he is in ('comes aboard' "
            "brings him off the shore)"
        )
    if str(target.id) == str(here.id):
        raise WorldOrderError(f"{person.name} is aboard the {hull_name(target)} already")
    _no_held_person(world, person, "goes aboard by his own word")
    dealings = getattr(here, "dealings", None)
    if dealings is None:
        raise WorldOrderError(f"the {hull_name(here)} has no boat to send")
    try:
        text, data = dealings.send_boat_to(
            target, [person], [], by_the_director=True, said=hull_name(target)
        )
    except OrderError as e:
        raise WorldOrderError(str(e).rstrip(".")) from None
    return text.rstrip("."), {"person": person.name, "ship": str(target.id)} | data


def _comes_aboard_hull(
    world: Any, target: Any, person: Any, station: str | None
) -> tuple[str, dict[str, Any]]:
    """A person of any company come aboard another hull (package 84, step 9): his
    whereabouts hers, her log says so, and a station of hers bound to him when named."""
    from freesail.world.hearing import own_hull
    from freesail.world.movement import put_aboard

    hid = own_hull(target)
    data: dict[str, Any] = {"person": person.name}
    said = []
    if not (getattr(person, "aboard", False) and getattr(person, "hull", "") == hid):
        ports = getattr(world, "dealings", None)
        came = ports.ports.get(person.port) if (ports is not None and person.port) else None
        if came is not None and not getattr(person, "aboard", False):
            # from the shore: the port he was at, said (the words of package 84's step 9); by the
            # one road, his station following (the code reader on f8be637e)
            put_aboard(world, person, target, "quarterdeck", by="the director", said=False)
            whence = f" from {came.name}"
            target.record(
                Severity.NOTABLE,
                "person.aboard",
                f"{person.name} came aboard{whence}.",
                data={"person": person.name, "from": came.id},
            )
        else:
            # from another hull or a boat (package 82): the one road, his station following
            _k, text, _d = put_aboard(world, person, target, "quarterdeck", by="the director")
            whence = text.removeprefix(f"{person.name} came aboard").rstrip(".")
        said.append(f"{person.name} came aboard{whence}")
        data["came_aboard"] = True
    if station:
        key = _station_key(station)
        stations = getattr(target, "stations", None)
        if stations is not None and (stations.aboard(key) or key in stations.kinds()):
            stations.bind(key, person, quiet=True)
            person.station = key
            said.append(f"the {key}'s station bound to him")
            data["station"] = key
        else:
            role = " ".join(station.lower().split())
            person.role = role
            said.append(f"borne as {role} (no station of that name aboard)")
            data["role"] = role
    if not said:
        raise WorldOrderError(f"{person.name} is aboard her already.")
    return "; ".join(said), data


def _station_key(words: str) -> str:
    from freesail.agents.agent import station_name

    return station_name(" ".join(str(words).lower().split()).removesuffix("'s station"))


def _move_person(world: Any, m: re.Match[str]) -> tuple[str, dict[str, Any]]:
    """`person: "Mr Fox" comes aboard [as <station>]`, `... goes ashore`, `... leaves the
    ship at <port>` (spec M7b §8; package 52): the person moved, his coming or going a
    line of the play log, a station bound to him or unbound from him with its own line."""
    from freesail.world.places import place_words

    name = " ".join(str(m.group("name") or m.group("bare") or "").split()).strip('"')
    if m.groupdict().get("within"):
        return _goes_within(world, name, m.group("within"))
    if m.groupdict().get("to"):
        # by his own ship's boat: he is taken out of her, and her boat with him
        _touch(world, "person.move", hull=world, persons=[world.people.find(name)])
        return _goes_aboard_by_the_boat(world, name, m.group("to"))
    ship_words = (m.groupdict().get("ship") or "").strip()
    if ship_words and _ship_words_own(world, ship_words) is False:
        # `comes aboard the Raven` (package 84, step 9): aboard her, by her own names
        target = hull_named(world, ship_words)
        person = _person_anywhere(world, name)
        if person is None:
            raise WorldOrderError(
                f"Nobody named {name} is among the people; make him first: 'person: make "
                f'"{name}", ...\'.'
            )
        _touch(world, "person.move", hull=target, persons=[person])
        words, data = _comes_aboard_hull(world, target, person, m.group("station"))
        return _on_hull_words(world, target, words, data)
    person = world.people.find(name)
    if person is None:
        raise WorldOrderError(
            f"Nobody named {name} is among the people; make him first: 'person: make "
            f'"{name}", ...\'.'
        )
    move = " ".join(m.group("move").lower().split())
    stations = world.stations
    ports = getattr(world, "dealings", None)
    data: dict[str, Any] = {"person": person.name}
    # aboard her he comes, or out of her he goes: either way it is done to this ship
    _touch(world, "person.move", hull=world, persons=[person])
    if move.startswith("comes aboard"):
        from freesail.world.movement import hull_of, put_aboard

        home = hull_of(world, str(getattr(person, "home", "") or ""))
        if person.aboard and home is not None and str(person.hull or home.id) != str(home.id):
            # one of ours who is in another ship: fetched home, and not "aboard already"
            return _comes_aboard_hull(world, home, person, m.group("station"))
        said = []
        if not person.aboard:
            came = ports.ports.get(person.port) if (ports is not None and person.port) else None
            if home is not None:
                put_aboard(world, person, home, "quarterdeck", by="the director", said=False)
            else:
                person.aboard = True
                person.where = "quarterdeck"
            whence = f" from {came.name}" if came is not None else ""
            world.record(
                Severity.NOTABLE,
                "person.aboard",
                f"{person.name} came aboard{whence}.",
                data={"person": person.name, "from": came.id if came is not None else ""},
            )
            said.append(f"{person.name} came aboard{whence}")
            data["came_aboard"] = True
        station = m.group("station")
        if station:
            key = _station_key(station)
            if stations.aboard(key) or key in stations.kinds():
                stations.bind(key, person, quiet=True)
                person.station = key
                said.append(f"the {key}'s station bound to him")
                data["station"] = key
            else:
                role = " ".join(station.lower().split())
                person.role = role
                said.append(f"borne as {role} (no station of that name aboard)")
                data["role"] = role
        if not said:
            raise WorldOrderError(
                f"{person.name} is aboard already ({world.people.state_words(person)})."
            )
        return "; ".join(said), data
    # ashore: by the boat, at the nearest port or the one named
    if not person.aboard:
        raise WorldOrderError(f"{person.name} is {place_words(person.where)} already.")
    if person is world.people.captain or person.mirror is not None:
        does = "commands" if person is world.people.captain else "keeps the reckoning"
        raise WorldOrderError(
            f"{person.name} {does} and cannot be put ashore by the game yet (the player "
            "ashore, and a ship left to her officers, are spec M7b §14's)"
        )
    if move.startswith("goes ashore"):
        near = ports.nearest() if ports is not None else None
        if near is None:
            raise WorldOrderError(
                "No port is near to put him ashore at; say 'leaves the ship at <port>'."
            )
        port = near[0]
    else:
        port = ports.find(m.group("port")) if ports is not None else None
        if port is None:
            raise WorldOrderError(f"'{m.group('port')}' is no port of the world.")
    for st in stations.names():
        try:
            holder = stations.holder(st)
        except Exception:  # a people's build that cannot run binds nobody
            holder = None
        if holder is not person:
            continue
        # the station goes back to the person the wardroom file binds it to, where he is
        # aboard and another (Mr Fox, brought aboard as master, leaves: the master's is Mr
        # Harvey's again); else it is unbound, with nobody left to hold it
        try:
            kept = stations._file_holder(st)
        except Exception:  # a people's build that cannot run binds nobody
            kept = None
        if kept is not None and kept is not person and kept.aboard:
            stations.bind(st, kept, quiet=True)
        else:
            stations.unbind(st, why=f"{person.name} went ashore at {port.name}", quiet=True)
    person.station = ""
    person.aboard = False
    person.place = "shore"
    person.port = port.id
    verb = "went ashore at" if move.startswith("goes") else "left the ship at"
    world.record(
        Severity.NOTABLE,
        "person.ashore",
        f"{person.name} {verb} {port.name}.",
        data={"person": person.name, "port": port.id},
    )
    data["port"] = port.id
    return f"{person.name} {verb} {port.name}", data


def _goes_within(world: Any, name: str, words: str) -> tuple[str, dict[str, Any]]:
    """`person: "<name>" goes on deck`, `... goes to the <place>` (package 151, carried fault
    516, step S-A: the director was refused `"Don Esteban Arteche" goes on deck` and a man to
    the cabin, and no refusal named a road that works): one of this ship's company, or a visitor
    aboard her, goes to a place aboard as one sent for goes, a minute on the way
    (`People.goes_to`). The captain is moved by his own orders, and a held station's person by
    his holder's."""
    from freesail.orders.errors import OrderError
    from freesail.world.places import PLACES

    low = " ".join(words.lower().split())
    if low.endswith("on deck"):
        place = "quarterdeck"
    else:
        said = low.split("to the ", 1)[1].strip()
        place = next(
            (
                p.id
                for p in PLACES.values()
                if said in (p.id.replace("_", " "), p.name.removeprefix("the ").lower())
            ),
            "",
        )
    aboard = [p for p in PLACES if p not in ("boat", "shore", "cutter")]
    if place not in aboard:
        raise WorldOrderError(
            f"'{words}' names no place aboard; the places are "
            f"{', '.join(PLACES[p].name for p in aboard)}. Ashore and into another ship he "
            "goes by 'goes ashore' and 'goes aboard the <ship> by the boat'."
        )
    from freesail.world.movement import hull_of

    person = _the_man(world, name)
    if person is None:
        raise WorldOrderError(f"Nobody named {name} is among the people of any ship.")
    # in whatever ship he stands, he goes about HER (a visitor aboard us about ours, one of
    # another ship's people about his own)
    target = hull_of(world, str(getattr(person, "hull", "") or "")) or world
    if str(getattr(target, "id", "")) == str(getattr(getattr(world, "own", None), "id", "")):
        target = world
    _touch(world, "person.move", hull=target, persons=[person])
    _no_held_person(world, person)
    try:
        words_done, data = target.people.goes_to(person, place)
    except OrderError as e:
        raise WorldOrderError(str(e)) from None
    return _on_hull_words(world, target, words_done, data)


def _person(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    from freesail.world.people import Person
    from freesail.world.places import PLACES

    mm = _MAKE.match(body)
    if mm is not None:
        return _make_person(world, mm.group("name"), mm.group("rest") or "")
    ex = _EXCHANGED.match(body)
    if ex is not None:
        return _exchanged(world, ex)
    mv = _MOVE.match(body)
    if mv is not None:
        return _move_person(world, mv)
    m = _PERSON.match(body)
    if m is None:
        raise WorldOrderError(
            'A person order is \'person: make "<name>", <who he is, his age, where he is, his '
            "history>', 'person: \"<name>\" comes aboard [as <station>]', 'person: \"<name>\" "
            "goes ashore', 'person: \"<name>\" leaves the ship at <port>', 'person: <role> "
            '"<name>" aboard in the <place>\' or \'person: <role> "<name>" ashore at <port>\'. '
            "One aboard goes about the ship by 'person: \"<name>\" goes on deck' or '... goes to "
            "the <place>'; the captain's own word for it is 'send for <him>'."
        )
    role = m.group("role").strip().lower()
    name = m.group("name").strip()
    skill = _figure(m.group("skill") or 0.7)
    pid = re.sub(r"[^a-z0-9]+", "_", f"{role} {name}".lower()).strip("_")
    if _name_borne(world, name):
        raise WorldOrderError(f"{name} is among the people already.")
    _touch(world, "person.named", hull=world if m.group("aboard") else None)
    if m.group("aboard"):
        place = (m.group("place") or "cabin").strip().lower().replace(" ", "_")
        if place not in PLACES:
            raise WorldOrderError(
                f"'{place}' is no place aboard; the places are {', '.join(PLACES)}."
            )
        world.people.add(Person(pid, name, role, skill, place=place))
        _named_by_an_order(world, name)
        return f"{name}, {role}, aboard {PLACES[place].name}", {
            "id": pid,
            "role": role,
            "place": place,
        }
    ports = getattr(world, "dealings", None)
    port = ports.find(m.group("port")) if ports is not None else None
    if port is None:
        raise WorldOrderError(f"'{m.group('port')}' is no port of the world.")
    world.people.add(Person(pid, name, role, skill, place="shore", aboard=False, port=port.id))
    _named_by_an_order(world, name)
    return f"{name}, {role}, ashore at {port.name}", {"id": pid, "role": role, "port": port.id}


# ---------------------------------------------------------------------------
# say as (spec M7b §9; package 52): words in the mouth of a person nobody holds
# ---------------------------------------------------------------------------

_SAY_AS = re.compile(r"^say\s+as\s+(?P<who>[^:]+?)\s*:\s*(?P<words>.*?)\s*$", re.I)
# "say as Mr Burke, hailing the Nimble: ...": by the trumpet to a ship within hail
_HAILING = re.compile(r"\s*,?\s+(?:hailing|hails|to)\s+(?P<ship>(?:the\s+)?.+)$", re.I)
# ...and words that say it themselves: "Frigate ahoy! My name is Burke!"
_AHOY = re.compile(r"^\W*(?:the\s+)?(?P<ship>[^,.!?:;]{2,40}?),?\s+ahoy\b", re.I)
# The log's kind for a person's words said by the director's voice: a word on deck.
PERSON_SPOKE_KIND = "person.spoke"
_QUOTES = "\"'\u201c\u201d\u2018\u2019"


def _gun_captain(world: Any, people: Any, who: str, draw: bool) -> Any:
    """The captain of a gun by the gun's name (package 70: 'the captain of No. 3 gun',
    'No. 3 gun's captain', 'the gun captain of the bow chaser'): the senior hand of its
    crew by the quarter bill, drawn from the muster under his own name as a man of a
    trade is (`People.of_the_company`); None when she is not at quarters or no gun answers."""
    import re

    ship = getattr(world, "ship", None)
    if ship is None or not getattr(ship, "guns", None):
        return None
    w = " ".join(str(who).lower().split())
    m = re.match(r"^(?:the\s+)?(?:gun\s+)?captain\s+of\s+(.+)$", w) or re.match(
        r"^(.+?)'?s?\s+(?:gun\s+)?captain$", w
    )
    if m is None:
        return None
    from freesail.orders.gunnery import guns_named

    ids = guns_named(ship, m.group(1).strip())
    quarters = (getattr(ship, "extra", None) or {}).get("quarters")
    if not ids or quarters is None or not getattr(quarters, "at_quarters", False):
        return None
    gc = quarters.crew_of(ship.guns[ids[0]])
    members = [s for s in (gc.members if gc is not None else []) if s.fit]
    if not members:
        return None
    sailor = max(members, key=lambda s: (float(s.skill_deck), s.name))
    return people.draw_sailor(sailor, f"captain of {ship.guns[ids[0]].name}", draw=draw)


def _say_as_parts(world: Any, body: str, draw: bool) -> tuple[Any, str]:
    """(the person, his words) of a `say as` order; the man of the muster by his trade
    drawn into the people only when `draw` (`People.of_the_company`)."""
    m = _SAY_AS.match(body)
    if m is None:
        raise WorldOrderError("A word put in a mouth is 'say as <person>: <his words>'.")
    words = m.group("words").strip()
    if len(words) >= 2 and words[0] in _QUOTES and words[-1] in _QUOTES:
        words = words[1:-1].strip()
    if not words:
        raise WorldOrderError("Say what as him? Put his words after the colon.")
    who = " ".join(m.group("who").split()).strip(_QUOTES)
    hers = _her_captain(world, who)
    if hers is None:
        who = _HAILING.sub("", who)
    if hers is not None:
        return hers, words
    people = getattr(world, "people", None)
    # one of the people by role or name first, as before; then a station's person or one
    # of the ship's own voices (package 66); then a man of the muster by his trade
    person = people.find_anywhere(who) if people is not None else None
    if person is None:
        person = _by_station_or_voice(world, who)
    if person is None:
        person = people.of_the_company(who, draw=draw) if people is not None else None
    if person is None and people is not None:
        person = _gun_captain(world, people, who, draw)  # package 70
    if person is None:
        raise WorldOrderError(
            f"nobody answering to '{who}' is among the people or the ship's company; a person "
            'ashore or a stranger aboard is made first (\'person: make "<name>", <who he is>, '
            "<where>'); the people of another ship are not kept, and none is made aboard her"
        )
    return person, words


@dataclass
class Voice:
    """A speaker of the ship's who is no person of the people (package 66; the dispatches
    test's finding 2): the lookout at the masthead, whose hail reaches the deck, and the
    hands on deck. He speaks where he is, is journaled by his name, and is never drawn
    into the people."""

    name: str  # "the lookout", "the hands"
    role: str
    place: str  # "masthead", "deck"
    station: str = ""  # the station whose holder's words would be his ('lookout')
    aboard: bool = True
    port: str | None = None

    @property
    def where(self) -> str:
        return self.place


@dataclass
class HerCaptain:
    """The captain of another ship, spoken for by her name (`say as the captain of the Nancy:
    ...`; carried fault 346, and docs/agents/Harness.md §21d): his words go by the trumpet to the
    ship that hailed her, and he is drawn into no people."""

    name: str  # "the captain of the Nancy"
    vessel: Any


_HER_CAPTAIN = re.compile(
    r"^(?:the\s+)?(?:captain|master|commander)\s+of\s+(?:the\s+)?(?P<of>.+)$"
    r"|^(?:the\s+)?(?P<whose>.+?)['’]s\s+(?:captain|master|commander)$",
    re.I,
)


def _her_captain(world: Any, who: str) -> HerCaptain | None:
    """The captain of another ship on the sea, named by her ("the captain of the Nancy", "the
    Nancy's captain"); None for any other person, the player's own ship's captain among them."""
    m = _HER_CAPTAIN.match(" ".join(str(who).split()))
    if m is None or getattr(world, "vessels", None) is None:
        return None
    name = (m.group("of") or m.group("whose")).strip().strip('"')
    if _players_ship(world, name):
        return None
    vessel = vessel_named(world, name)
    if vessel is None or vessel.done or vessel.boat:
        return None
    return HerCaptain(f"the captain of the {vessel.name.removeprefix('the ')}", vessel)


def captain_not_the_directors(world: Any, vessel: Any) -> str | None:
    """Who holds a ship's captain, in words, so that nobody speaks for him: the player at the
    prompt of the ship he follows, a model or the player at his station; None where nobody does."""
    from freesail.world.crews import captain_held_by
    from freesail.world.hail import gone_visiting
    from freesail.world.movement import harness_of, seat_of_person

    if str(vessel.id) in players_hulls(world):
        return "the player at the prompt"
    held = captain_held_by(vessel)
    if held is not None:
        return held[1]
    # gone visiting, he holds no station in his own ship, and is his holder's wherever he is
    away = gone_visiting(vessel.crew) if vessel.crew is not None else None
    if away is None:
        return None
    root = world_of(world) or world
    if harness_of(root, away) is not None:
        return "a model"
    return "the player at his seat" if seat_of_person(root, away) is not None else None


def answers_a_hail(world: Any, text: str, within_s: int) -> bool:
    """Whether a `say as` order gives the words of a captain nobody holds whose ship was hailed
    within `within_s` seconds and has not been heard since: an answer, which costs no act."""
    from freesail.world.hail import hailed_by

    person = say_as_person(world, text)
    if not isinstance(person, HerCaptain) or _away_from_her(person.vessel) is not None:
        return False  # out of her, he answers nothing by her trumpet
    hailed = hailed_by(world, person.vessel, within_s)
    return hailed is not None and hailed[1]


def _away_from_her(vessel: Any) -> Any:
    """Her captain where he is not aboard her (`hail.captain_away`), or None; a far ship with no
    hull has him always aboard."""
    from freesail.world.hail import captain_away

    return captain_away(vessel.crew) if getattr(vessel, "crew", None) is not None else None


def _hull_he_is_in(world: Any, man: Any) -> Any:
    """The hull a man is aboard, for a word said there; the world itself in a boat or ashore."""
    from freesail.world.movement import hull_of

    hull = hull_of(world, man.hull) if getattr(man, "hull", None) else None
    return hull if hull is not None else world


def _say_as_her_captain(world: Any, captain: HerCaptain, words: str) -> tuple[str, dict[str, Any]]:
    """The words of another ship's captain, by the trumpet: heard on the deck of the ship that
    hailed her last (within a glass), else of the player's own, while she lies within hail."""
    from freesail import units
    from freesail.agents.director import QUESTION_BOUND_S
    from freesail.world.geo import bearing_and_distance
    from freesail.world.hail import hailed_by, her_words
    from freesail.world.ships import HAIL_NM

    vessel = captain.vessel
    _touch(world, "say", ships=[vessel.id])
    root = world_of(world) or world
    hailed = hailed_by(root, vessel, QUESTION_BOUND_S)
    hearer = hailed[0] if hailed is not None else getattr(root, "players", None)
    here = getattr(hearer, "position", None)
    if here is None:
        raise WorldOrderError(
            f"no ship has hailed the {vessel.name}, and there is none to hear her"
        )
    name = str(getattr(hearer.ship, "name", "") or "ship").removeprefix("the ")
    _, metres = bearing_and_distance(here, vessel.position)
    if metres > HAIL_NM * units.NAUTICAL_MILE:
        raise WorldOrderError(
            f"she is {metres / units.CABLE:.1f} cables from the {name}, beyond hail; within four "
            "cables her captain's words are heard"
        )
    her_words(root, vessel, hearer, words)
    said = f"{captain.name} hailed the {name}: '{words}'"
    return said, {"person": captain.name, "ship": str(vessel.id), "heard_aboard": str(hearer.id)}


# The words that name the ship's own voices, by their key (`_words`-like, lower case).
VOICE_WORDS: dict[str, tuple[str, str, str, str]] = {
    "lookout": ("the lookout", "lookout", "masthead", "lookout"),
    "the lookout": ("the lookout", "lookout", "masthead", "lookout"),
    "the lookout at the masthead": ("the lookout", "lookout", "masthead", "lookout"),
    "the masthead": ("the lookout", "lookout", "masthead", "lookout"),
    "the masthead lookout": ("the lookout", "lookout", "masthead", "lookout"),
    "the hands": ("the hands", "hands", "deck", ""),
    "hands": ("the hands", "hands", "deck", ""),
    "the people": ("the hands", "hands", "deck", ""),
    "the men": ("the hands", "hands", "deck", ""),
    "the watch": ("the hands", "hands", "deck", ""),
    "the watch on deck": ("the hands", "hands", "deck", ""),
}


def _by_station_or_voice(world: Any, who: str) -> Any:
    """`say as` by station or trade (package 66): the person a station of the ship is
    bound to ('the officer of the watch', 'the second officer', 'the lookout' where the
    wardroom file binds one), or one of the ship's own voices (`VOICE_WORDS`: the lookout
    at the masthead, the hands on deck); None for anything else, which is found among the
    people and the muster as before."""
    key = " ".join(str(who).lower().replace("’", "'").split()).strip(".")
    stations = getattr(world, "stations", None)
    name = key.removeprefix("the ")
    if stations is not None:
        try:
            names = list(stations.names())
        except Exception:  # noqa: BLE001  (a world whose stations cannot be read)
            names = []
        if name in names:
            try:
                bound = stations.holder(name)
            except Exception:  # noqa: BLE001
                bound = None
            if bound is not None:
                return bound
    voice = VOICE_WORDS.get(key)
    if voice is None:
        return None
    return Voice(*voice)


def say_as_person(world: Any, body: str) -> Any:
    """The person a `say as` order names, drawn into nothing (for the director's door and
    the rule of reach); None when it names nobody."""
    try:
        return _say_as_parts(world, body, draw=False)[0]
    except WorldOrderError:
        return None


def _hearers(world: Any, place: str) -> list[Any]:
    """The stations held (not the director's, which has no place aboard) within earshot of
    a word said in `place` (`places.earshot`), each with its place."""
    from freesail.agents.agent import DIRECTOR, place_of
    from freesail.agents.harness import _stations_held
    from freesail.world.places import earshot

    near = earshot("quarterdeck" if place == "deck" else place) | earshot(place)
    return [
        h
        for h in _stations_held(world)
        if h.station.name != DIRECTOR and place_of(world, h.station.name) in near
    ]


def _say_as(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`say as <person>: <his words>`: a line of the play log in his name where he is
    (`person.spoke`, notable: a word on deck for the stand-bys), heard by the stations
    within earshot in their next samples, journaled as his (`journal.person_journal`); an
    answer to a question put to him while nobody held him goes back to the asker
    (`director.answer_questions`). A person ashore is heard aboard only while the ship
    lies within a boat's reach of his port."""
    from freesail.agents.journal import SAID_KIND, person_journal
    from freesail.world.places import place_words

    # judged only, nobody is drawn into the people: the man is named and no more
    person, words = _say_as_parts(world, body, draw=not judging())
    if isinstance(person, HerCaptain):
        away = _away_from_her(person.vessel)
        if away is None:
            return _say_as_her_captain(world, person, words)
        # a captain the game holds speaks from where he stands (the lead's word, nudge 555's
        # shoulds): aboard the ship he is visiting, on her deck and in her log
        person, world = away, _hull_he_is_in(world, away)
    voice = isinstance(person, Voice)
    # a voice of the ship's own, or a person aboard her, speaks aboard her; ashore, he does not
    # (a man of the muster named and not yet drawn has no hull of his own to read: he is of
    # this ship's company, and aboard her)
    hulls = getattr(world_of(world) or world, "hulls", None) or {}
    elsewhere = not voice and (
        not getattr(person, "aboard", True) or str(getattr(person, "hull", "") or "") in hulls
    )
    _touch(
        world,
        "say",
        hull=None if elsewhere else world,
        persons=[person] if elsewhere else (),
    )
    theirs = world
    if elsewhere and getattr(person, "aboard", True):
        # one aboard another ship speaks there, and is heard and written there (carried fault 512:
        # her first lieutenant's words were heard on our quarterdeck from a hundred miles off)
        world = _hull_he_is_in(world, person)
    people = world.people
    hails = _whom_he_hails(world, person, body, words)
    if voice and person.place == "masthead":
        # the lookout's hail from the masthead reaches the deck (package 66)
        place, where = "masthead", "from the masthead"
        heard = _hearers(world, "quarterdeck")
        heard += [h for h in _hearers(world, "masthead") if h not in heard]
    elif voice:
        place = person.place
        where = place_words(place)
        heard = _hearers(world, place)
    elif person.aboard:
        place = people.effective_place(person)
        where = place_words(place)
        heard = _hearers(world, place)
        if place in ("tops", "masthead"):
            # a man aloft is heard on deck, as the lookout is (carried fault 515)
            where = f"from {PLACES_ALOFT[place]}"
            heard += [h for h in _hearers(world, "quarterdeck") if h not in heard]
    else:
        ports = getattr(world, "dealings", None)
        port = ports.ports.get(person.port) if (ports is not None and person.port) else None
        miles = _port_miles(world, port)
        # package 66: heard by the stations held at the same place of the same port (the
        # captain at the counting house hears the clerk there; at the market he does not);
        # since package 84 (step 4) the stations of every hull and the persons of the one
        # registry at his place, so that a word said ashore reaches another ship's captain
        # landed there with the player's ship a day's sail off
        heard = _hearers_ashore(world, person) if port is not None else []
        near = port is not None and miles is not None and miles <= BOAT_REACH_NM
        if port is None or not (near or heard or _at_his_place(world, person)):
            at = f" at {port.name}, {miles:.0f} miles off" if (port and miles is not None) else ""
            raise WorldOrderError(
                f"nobody can hear {person.name}: he is {place_words(person.where)}{at}, and "
                "nobody of any ship is at his place; a letter carries his words ('message: at "
                f'<port> from {person.name}: "..."\'), or he comes aboard'
            )
        place, where = "shore", f"ashore at {port.name}"
    role = person.role
    tail = f", the {role}" if role and role not in ("captain", "commander") else ""
    if role and role.lower() in person.name.lower():
        tail = ""
    if tail and not voice:
        from freesail.agents.director import of_his_ship

        tail += of_his_ship(world, person)  # another ship's man is not read as ours (fault 323)
    line = f"{person.name}{tail}, {where}: {words}"
    if voice:
        line = line[:1].upper() + line[1:]  # 'The lookout, from the masthead: ...'
    for h in heard:
        h.hear(line)
    names = [h.station.name for h in heard]
    from freesail.world import knowledge

    if voice:
        # a voice of the ship's own speaks aboard the ship whose log this is (package 120:
        # her hull written, so that the masthead's hail is never heard aboard another)
        here = str(world.own.id)
        spoken = knowledge.said_at(
            world, spot=("aboard", here, "quarterdeck" if place == "deck" else place)
        )
    else:
        spoken = knowledge.said_at(world, person)
    world.record(
        Severity.NOTABLE,
        PERSON_SPOKE_KIND,
        line,
        data={
            "person": person.name,
            "role": role,
            "place": place,
            "where": where,
            "words": words,
            "heard_by": names,
            **spoken,
        },
    )
    person_journal(world, person).append(world, f"Said, {where}: {words}", kind=SAID_KIND)
    across = ""
    if hails is not None:
        from freesail.world.hail import hailed_from_the_deck

        across = "; " + hailed_from_the_deck(world, hails, person.name, words)
    if not voice:
        # a free line in his mouth is his own act (package 84, step 4): the thing given,
        # taken or put by the rule of reach, said in the log as a free line of his
        from freesail.orders import free

        acted = free.spoken(world, person, words)
        if acted is not None:
            kind, line, data = acted
            world.record(Severity.NOTABLE, kind, line, data=data)
    from freesail.agents.director import answer_questions

    answered = answer_questions(world, person, words, where)
    # who heard it (package 66): the people within hearing by name, the stations held
    # among them, or nobody and where the stations held are
    from freesail.world.hearing import heard_words, spot_of

    spot = (
        ("aboard", str(world.own.id), "quarterdeck")
        if place in PLACES_ALOFT
        else spot_of(world, person)
    )
    said = heard_words(world, spot, person, names, absent=_wanted(world))
    data: dict[str, Any] = {"person": person.name, "heard_by": names}
    if answered:
        data["answered"] = answered
    aboard = ""
    if str(world.own.id) != str(theirs.own.id):
        from freesail.world.movement import bare_name

        aboard = f", aboard the {bare_name(world)}"
    return f"{person.name} spoke {where}{aboard}, {said}{across}", data


PLACES_ALOFT = {"tops": "the tops", "masthead": "the masthead"}


def _whom_he_hails(world: Any, person: Any, body: str, words: str) -> Any:
    """The ship that a person on deck or aloft hails (carried fault 515): named in the order ("say
    as Mr Burke, hailing the Nimble: ..."), and then refused where she is not within hail; or by the
    words themselves ("Frigate ahoy! ..."), and then None where she is not."""
    from freesail import units
    from freesail.orders.errors import OrderError
    from freesail.world.geo import bearing_and_distance
    from freesail.world.hail import _addressee
    from freesail.world.ships import HAIL_NM

    named = _HAILING.search(" ".join(_SAY_AS.match(body).group("who").split()))
    said = named or _AHOY.match(words)
    if said is None or getattr(world, "vessels", None) is None:
        return None
    her = said.group("ship").strip(_QUOTES)
    voice = isinstance(person, Voice)
    at = person.place if voice else world.people.effective_place(person)
    why, vessel = "", None
    if not getattr(person, "aboard", True):
        why = f"{person.name} is not aboard a ship to hail from"
    elif at not in ("quarterdeck", "deck", *PLACES_ALOFT):
        why = f"{person.name} is below; a ship is hailed from the deck or aloft"
    else:
        try:
            vessel = _addressee(world, her)
        except OrderError as e:
            why = str(e).rstrip(".")
        if vessel is None:
            why = why or f"no ship in sight of the {world.ship.name} answers to '{her}'"
        else:
            _, metres = bearing_and_distance(world.position, vessel.position)
            bare = vessel.name.removeprefix("the ")
            if metres > HAIL_NM * units.NAUTICAL_MILE:
                why = (
                    f"the {bare} is {metres / units.CABLE:.1f} cables "
                    "off, beyond hail; within four cables he is heard aboard her"
                )
    if why and named is not None:
        raise WorldOrderError(why)
    return None if why else vessel


def _at_his_place(world: Any, person: Any) -> bool:
    """Whether any named person of the one registry is within hearing of `person` where he
    stands ashore (package 84, step 4)."""
    from freesail.world.hearing import people_hearing, spot_of

    return bool(people_hearing(world, spot_of(world, person), exclude=person))


def _hearers_ashore(world: Any, person: Any) -> list[Any]:
    """The stations held whose person is at the same place ashore as `person` (package
    66; the director's has no place)."""
    from freesail.agents.agent import DIRECTOR
    from freesail.world.hearing import spot_of, station_spot, stations_everywhere, within_hearing

    here = spot_of(world, person)
    return [
        h
        for w, h in stations_everywhere(world)
        if h.station.name != DIRECTOR and within_hearing(here, station_spot(w, h.station.name))
    ]


def _wanted(world: Any) -> Any:
    """The person a word put in a mouth is most likely for, named where nobody heard it:
    the captain's (the station held by a model or the player at the prompt)."""
    people = getattr(world, "people", None)
    try:
        return people.captain if people is not None else None
    except Exception:  # noqa: BLE001  (a world with no muster)
        return None


def held_stations(world: Any) -> list[tuple[str, str, str]]:
    """The stations of the ship held now, as (the station, its person's name or "", who
    holds it): a model's, the player's seat, and the captain's by the player at the prompt
    while no model holds it and the player is seated nowhere else (package 52; the rule of
    reach)."""
    from freesail.agents.agent import CAPTAIN, DIRECTOR
    from freesail.agents.harness import _stations_held

    out: list[tuple[str, str, str]] = []
    stations = getattr(world, "stations", None)
    seat = getattr(world, "player_seat", None)
    held: set[str] = set()
    for h in _stations_held(world):
        name = h.station.name
        if name == DIRECTOR:
            continue
        try:
            holder = stations.holder(name) if stations is not None else None
        except Exception:  # a people's build that cannot run binds nobody
            holder = None
        who = "the player at his seat" if h is seat else "a model"
        out.append((name, holder.name if holder is not None else "", who))
        held.add(name)
    if CAPTAIN not in held and (seat is None or seat.agent.released) and _players_own(world):
        # ...of the ONE ship the player is in (package 151, carried fault 164): asked of every
        # hull, every captain nobody held was "held by the player at the prompt", and the
        # director was refused his voice ("say as Captain Hudson", in the middle of a rescue)
        people = getattr(world, "people", None)
        try:
            cap = people.captain if people is not None else None
        except Exception:  # a world with no muster
            cap = None
        out.append((CAPTAIN, cap.name if cap is not None else "", "the player at the prompt"))
    return out


def _players_own(world: Any) -> bool:
    """Whether this hull is the one the player is in: the game's `players`. A World asked
    with no hulls of its own to tell apart (a ship that sails alone) is the player's."""
    from freesail.world.hulls import world_of

    try:
        root = world_of(world)
    except Exception:  # noqa: BLE001  (a bare world in a test)
        return True
    players = getattr(root, "players", None)
    if players is None:
        return True
    mine = getattr(world, "own", world)
    return (
        mine is players
        or world is players
        or str(getattr(mine, "id", "")) == str(getattr(players, "id", ""))
    )


def held_stations_everywhere(world: Any) -> list[tuple[str, str, str]]:
    """Every hull's held stations as `held_stations` gives them (package 84, step 9): the
    rule of reach over the hulls, so that a word said as a person of the Raven's held
    station, or his moving, is refused as the player's ship's would be."""
    out = list(held_stations(world))
    for hull in list((getattr(world, "hulls", None) or {}).values()):
        if hull is getattr(world, "own", None) or hull is world:
            continue
        try:
            out.extend(held_stations(hull))
        except Exception:  # noqa: BLE001  (a hull with no muster binds nobody)
            continue
    return out


def held_words(world: Any) -> str:
    """The stations held now in words, for the rule of reach's refusal and the truth."""
    parts = []
    for station, person, who in held_stations(world):
        parts.append(f"the {station} ({person + ', ' if person else ''}{who})")
    return "; ".join(parts) if parts else "none"


def reach(world: Any, order: WorldOrder) -> str | None:
    """**The rule of reach** (spec M7b §9; package 52): why the order would speak as, move,
    or bind a station to a person a model or the player holds, in words, or None. The
    director speaks as anyone nobody holds and never as a held station, whose words are
    its holder's own; and so moves nobody held and binds nobody to a held station."""
    if order.channel == "ship":
        # the director's hand (package 62): no order through a captain a model or the
        # player holds, and none of the player's own ship
        m = _SHIP_GOAL.match(order.text)
        if m is None or _HAND_TAIL.match(m.group("goal")) is None:
            return None
        return _hand_reach(world, m.group("name"))
    if order.channel == "aboard":
        # package 53b: a thing into or out of a held person's keeping, and his money
        return _aboard_reach(world, order.text)
    if order.channel not in ("say", "person"):
        return None
    everywhere = held_stations_everywhere(world)
    held = {person: (station, who) for station, person, who in everywhere if person}
    stations_held = {station: who for station, _person, who in everywhere}
    if order.channel == "say":
        person = say_as_person(world, order.text)
        if isinstance(person, HerCaptain):
            who = captain_not_the_directors(world, person.vessel)
            if who is None:
                return None
            return (
                f"{person.name} is held by {who}: his words are his holder's own, and nobody "
                "speaks as a held station"
            )
        if isinstance(person, Voice) and person.station in stations_held:
            # the lookout's station held (package 66): his hail is his holder's own
            return (
                f"the {person.station}'s station is held by {stations_held[person.station]}: "
                "his words are his holder's own, and nobody speaks as a held station"
            )
        if person is not None and person.name in held:
            station, who = held[person.name]
            return (
                f"{person.name} is the {station}'s, held by {who}: his words are his holder's "
                "own, and nobody speaks as a held station"
            )
        return None
    m = _MOVE.match(order.text)
    if m is None:
        return None
    name = " ".join(str(m.group("name") or m.group("bare") or "").split()).strip('"')
    person = world.people.find(name)
    if person is not None and person.name in held:
        station, who = held[person.name]
        return (
            f"{person.name} is the {station}'s, held by {who}: nobody moves or binds a person "
            "a model or the player holds"
        )
    if m.group("station"):
        key = _station_key(m.group("station"))
        if key in stations_held:
            return (
                f"the {key}'s station is held by {stations_held[key]}: nobody binds another "
                "person to a station a model or the player holds"
            )
        passed = _held_station_a_rank_passes(world, m, person or _person_anywhere(world, name))
        if passed:
            return (
                f"{passed}, and goes with that rank: nobody binds another person to a station a "
                "model or the player holds"
            )
    return None


def _held_station_a_rank_passes(world: Any, m: re.Match[str], person: Any) -> str:
    """The station that the rank an order gives a person would take from the man who has it, a
    model or the player seated at it ("the second officer's station is held by a model"), or "".
    A ship's file binds some stations by rank, to the first of her people who has it."""
    from freesail.agents.harness import _stations_held

    if person is None:
        return ""
    ship_words = (m.groupdict().get("ship") or "").strip()
    target = world
    if ship_words and _ship_words_own(world, ship_words) is False:
        try:
            target = hull_named(world, ship_words)
        except WorldOrderError:
            return ""
    key, stations = _station_key(m.group("station")), getattr(target, "stations", None)
    if stations is None or stations.aboard(key) or key in stations.kinds():
        return ""  # a station, and no rank

    hulls = {id(h): h for h in [world, *(getattr(world, "hulls", None) or {}).values()]}
    held = [(hull, h) for hull in hulls.values() for h in _stations_held(hull)]

    def holders() -> list[Any]:
        out = []
        for hull, h in held:
            try:
                out.append(hull.stations.holder(h.station.name))
            except Exception:  # noqa: BLE001  (a people's build that cannot run binds nobody)
                out.append(None)
        return out

    before, was = holders(), person.role
    person.role = " ".join(m.group("station").lower().split())
    try:
        after = holders()
    finally:
        person.role = was
    for (hull, h), one, other in zip(held, before, after, strict=True):
        if one is not None and other is not one:
            seated = h is getattr(hull, "player_seat", None)
            who = "the player at his seat" if seated else "a model"
            return f"the {h.station.name}'s station is held by {who}"
    return ""


# ---------------------------------------------------------------------------
# aboard (spec M7b §3; package 50): a thing found aboard, from the table
# ---------------------------------------------------------------------------

ABOARD_PATH = Path(__file__).resolve().parents[2] / "data" / "director" / "aboard.yaml"
# A spar found sprung keeps this much of its condition when the table gives no figure.
SPRUNG_CONDITION = 30.0
# The watch the strain is looked back over for a spar found sprung (`strained`).
STRAINED_LOOKBACK_S = 4 * 3600
# The mean wind, in knots, above which a spar may spring without a strain line of its own.
STRAINED_WIND_KN = 20.0


# The conditions under which a deadly thing of the table kills (`deadly_when`; package
# 115, part C): `manned`, while anyone is in the ship's boat, who is lost with her.
DEADLY_WHEN = ("manned",)


@functools.lru_cache(maxsize=1)
def aboard_table(path: str = str(ABOARD_PATH)) -> list[dict[str, Any]]:
    """The things that may be found aboard (`data/director/aboard.yaml`), as the file has
    them."""
    import yaml

    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    out = []
    for d in raw.get("things") or []:
        if not isinstance(d, dict) or not d.get("id") or not d.get("words"):
            raise ValueError(f"{path}: each thing wants an id and its words.")
        # a key the game does not know is the table's mistake, said at the load rather than
        # passed over in play
        for field_name, known in (
            ("effect", ABOARD_EFFECT_KEYS),
            ("plausible_when", ABOARD_PLAUSIBLE_KEYS),
        ):
            unknown = sorted(set(d.get(field_name) or {}) - known)
            if unknown:
                raise ValueError(
                    f"{path}: {d['id']}: {field_name} has no key {', '.join(unknown)}; "
                    f"the keys are {', '.join(sorted(known))}."
                )
        harm = str(d.get("harm", HARM_NONE) or HARM_NONE).lower()
        if harm not in (HARM_NONE, HARM_HURT, HARM_DEADLY):
            raise ValueError(f"{path}: {d['id']}: harm is none, hurt or deadly, not {harm!r}.")
        when = str(d.get("deadly_when") or "").lower()
        if when and (when not in DEADLY_WHEN or harm != HARM_DEADLY):
            raise ValueError(
                f"{path}: {d['id']}: deadly_when is one of {', '.join(DEADLY_WHEN)}, on a "
                "thing whose harm is deadly."
            )
        slots = {m.group(1) for form in d["words"] for m in _SLOT.finditer(str(form))}
        if len(slots) > 1 or any(len(_SLOT.findall(str(form))) > 1 for form in d["words"]):
            raise ValueError(f"{path}: {d['id']}: a thing names one slot in its words, once.")
        for key in d.get("effect") or {}:
            want = ABOARD_EFFECT_SLOTS.get(key)
            if want is not None and (
                slots != {want} or not all(f"{{{want}}}" in str(form) for form in d["words"])
            ):
                raise ValueError(
                    f"{path}: {d['id']}: the effect {key} wants every form to name the "
                    f"{{{want}}} it falls on."
                )
        out.append(dict(d))
    return out


def _key(words: str) -> str:
    return " ".join(str(words).lower().split()).removeprefix("the ").strip()


def _part_by_name(ship: Any, words: str, of: str) -> str | None:
    """A part of the ship by her own name for it, among her `of` (`spars`, `sails`,
    `lines`): 'the fore topmast', 'the fore topsail', 'the starboard main brace'; a line
    or a sail by its name without the side ('the main brace') where the full name finds
    none, the first of the pair. None when nothing of hers is called so."""
    from freesail.orders.resolve import display_name, family_name

    key = _key(words)
    ids = list(getattr(ship, of, None) or ())
    for pid in ids:
        if _key(display_name(ship, pid)) == key:
            return pid
    for pid in ids:
        if _key(family_name(ship, pid)) == key:
            return pid
    return None


def _spar_by_name(ship: Any, words: str) -> str | None:
    """A spar of the ship by her own name for it ('the fore topmast'), or None."""
    return _part_by_name(ship, words, "spars")


def _anchor_by_name(ship: Any, words: str) -> str | None:
    """An anchor of the ship by its name ('the best bower', 'the small bower'), or None."""
    from freesail.ship.parts import ground_tackle

    tackle = ground_tackle(ship) if ship is not None else None
    key = _key(words)
    for a in getattr(tackle, "anchors", None) or ():
        if _key(a.name) in (key, f"{key} anchor") or _key(a.name).removesuffix(" anchor") == key:
            return a.id
    return None


def _good_by_name(world: Any, words: str) -> str | None:
    """A good in the hold by its name ('tin', 'the brandy'), or None."""
    hold = getattr(world, "hold", None)
    key = _key(words)
    for good, tons in (getattr(hold, "goods", None) or {}).items():
        if tons > 1e-9 and _key(good) == key:
            return good
    return None


# The table's slots for a part of the ship or a thing of hers, each named by her own name
# for it in the words ('the {spar} is found sprung': 'the fore topmast is found sprung'),
# and how it is found from the words.
SLOTS: dict[str, Any] = {
    "spar": lambda world, words: _part_by_name(getattr(world, "ship", None), words, "spars"),
    "sail": lambda world, words: _part_by_name(getattr(world, "ship", None), words, "sails"),
    "line": lambda world, words: _part_by_name(getattr(world, "ship", None), words, "lines"),
    "anchor": lambda world, words: _anchor_by_name(getattr(world, "ship", None), words),
    "good": _good_by_name,
    "gun": lambda world, words: _gun_by_name(getattr(world, "ship", None), words),
    # package 73: a person by his role or his name ('the first lieutenant', 'Mr Pearce')
    "person": lambda world, words: _person_by_name(world, words),
}
_SLOT = re.compile(r"\{(" + "|".join(SLOTS) + r")\}")


def _slot_of(thing: dict[str, Any]) -> str | None:
    """The slot the table's thing names in its words (`spar`, `sail`, ...), or None."""
    for form in thing.get("words") or ():
        m = _SLOT.search(str(form))
        if m is not None:
            return m.group(1)
    return None


def _person_by_name(world: Any, words: str) -> str | None:
    """A person of the ship's company by his role or his name (package 73): his id."""
    people = getattr(world, "people", None)
    if people is None:
        return None
    try:
        p = people.find(words)
    except Exception:  # noqa: BLE001
        return None
    return p.id if p is not None and getattr(p, "aboard", True) else None


def _gun_by_name(ship: Any, words: str) -> str | None:
    """A gun by the gun deck's words ('No. 3 starboard gun', 'the bow chaser'; package 70),
    the first of a pair when no side is said."""
    if ship is None or not getattr(ship, "guns", None):
        return None
    from freesail.orders.gunnery import guns_named

    ids = guns_named(ship, words)
    return ids[0] if ids else None


def _target_words(world: Any, thing: dict[str, Any], target: str | None) -> str:
    """The target in the report's words: 'the fore topmast', 'the best bower', 'tin'."""
    from freesail.orders.resolve import display_name

    if target is None:
        return ""
    slot = _slot_of(thing)
    ship = getattr(world, "ship", None)
    if slot in ("spar", "sail", "line"):
        return f"the {display_name(ship, target)}"
    if slot == "anchor":
        from freesail.ship.parts import ground_tackle

        tackle = ground_tackle(ship)
        a = next((a for a in tackle.anchors if a.id == target), None) if tackle else None
        return a.name if a is not None else target
    if slot == "gun":
        gun = (getattr(ship, "guns", None) or {}).get(target)
        return gun.name if gun is not None else str(target)
    if slot == "person":
        people = getattr(world, "people", None)
        p = next((x for x in getattr(people, "people", []) if x.id == target), None)
        return p.name if p is not None else str(target)
    return str(target)


def _fill(words: str, thing: dict[str, Any], name: str) -> str:
    """The table's words with its slot filled by the target's name."""
    return _SLOT.sub(name, str(words))


def _form_words(thing: dict[str, Any]) -> str:
    """The thing's first form for the channel's answer, its slot as '<spar>' and so on."""
    return _SLOT.sub(lambda m: f"the <{m.group(1)}>", str(thing["words"][0]))


def _aboard_match(world: Any, body: str) -> tuple[dict[str, Any], str | None] | None:
    """The table's thing the words name and, for one with a slot, the target the slot
    names (a spar's, a sail's or a line's id, an anchor's id, a good's name): None when no
    thing's words fit."""
    said = " ".join(re.sub(r"^aboard\s*:", "", body, flags=re.I).split()).lower().rstrip(".")
    for thing in aboard_table():
        for form in thing["words"]:
            form = " ".join(str(form).lower().split())
            m = _SLOT.search(form)
            if m is None:
                if said == form:
                    return thing, None
                continue
            head, tail = form[: m.start()].strip(), form[m.end() :].strip()
            if not (said.startswith(head) and said.endswith(tail)):
                continue
            inner = said[len(head) : len(said) - len(tail)].strip()
            if not inner:
                continue
            target = SLOTS[m.group(1)](world, inner)
            if target is not None:
                return thing, target
    return None


# ---------------------------------------------------------------------------
# aboard (spec M7b §17a; package 53b): a thing made or moved, and the transactions
# ---------------------------------------------------------------------------

# A sum paid into the purse by someone, or from it to someone; a cargo freighted; a debt
# owed to someone or by someone. Each changes the purse or the hold by a transaction with
# its cause in the ledger, never a figure set (the owner's question and the lead's answer
# of 2026-10-19).
_PAID_IN = re.compile(
    r"^(?P<sum>.+?)\s+paid\s+(?:into|in\s+to|to)\s+the\s+purse(?:\s+by\s+(?P<who>.+?))?"
    r"(?:\s+for\s+(?P<for>.+))?$",
    re.I,
)
_PAID_OUT = re.compile(
    r"^(?P<sum>.+?)\s+paid\s+(?:from|out\s+of)\s+the\s+purse(?:\s+to\s+(?P<who>.+?))?"
    r"(?:\s+for\s+(?P<for>.+))?$",
    re.I,
)
_FREIGHT = re.compile(
    r"^(?P<tons>.+?)\s+tons?\s+of\s+(?P<good>.+?)\s+freighted(?:\s+by\s+(?P<who>.+?))?"
    r"(?:\s+at\s+(?P<at>.+?))?(?:\s+for\s+(?P<dest>.+))?$",
    re.I,
)
_DEBT = re.compile(
    r"^a\s+debt\s+of\s+(?P<sum>.+?)\s+owed\s+(?P<dir>to|by)\s+(?P<who>.+?)"
    r"(?:\s+for\s+(?P<for>.+))?$",
    re.I,
)
# The money's units in pounds (a guinea twenty-one shillings; a crown five shillings).
MONEY_UNITS: dict[str, float] = {
    "pound": 1.0,
    "pounds": 1.0,
    "guinea": 1.05,
    "guineas": 1.05,
    "crown": 0.25,
    "crowns": 0.25,
    "shilling": 0.05,
    "shillings": 0.05,
    "penny": 1.0 / 240.0,
    "pence": 1.0 / 240.0,
}
# A sum in the clerk's figures: '£30', '£6 10s', '£6 10s 6d'.
_STERLING = re.compile(
    r"^£\s*(?P<l>\d+(?:\.\d+)?)(?:\s+(?P<s>\d+)\s*s\.?)?(?:\s+(?P<d>\d+)\s*d\.?)?"
)
# The forms the channel's thing and transaction orders take, for its answer in words.
ABOARD_FORMS = (
    "a thing made or moved ('aboard: a sealed packet, on the cabin table'; 'aboard: a cask "
    "of brandy, in the hold'; 'aboard: the packet, in the keeping of Mr Veale'), a sum "
    "('aboard: twenty guineas paid into the purse by Mr Veale'; 'aboard: £6 paid from the "
    "purse to the pilot'), a freight ('aboard: ten tons of wool freighted by Mr Veale at the "
    "quay for Falmouth'), a debt ('aboard: a debt of £30 owed to the chandler at Plymouth'), "
    "a letter with its words ('aboard: a letter from the agent to the captain, on the cabin "
    "table, sealed: \"Your cargo waits.\"') or a thing removed ('aboard: remove the packet')"
)

# A thing removed by the director's form (package 100): 'remove the packet', 'the packet
# removed', 'take away the cask'.
_REMOVE = (
    re.compile(r"^(?:remove|take\s+away)\s+(?P<thing>.+?)\.?$", re.I),
    re.compile(r"^(?P<thing>.+?)\s+(?:removed|taken\s+away)\.?$", re.I),
)


def _removal(body: str) -> str | None:
    """The thing's words of a removal (`aboard: remove the packet`), or None."""
    words = _thing_words(body)
    for rx in _REMOVE:
        m = rx.match(words)
        if m is not None:
            return m.group("thing").strip()
    return None


def _removed_thing(world: Any, words: str) -> Any:
    """The one thing a removal names, or the refusal in words."""
    from freesail.world import things as TH

    found = TH.find(world, words)
    if not found:
        raise WorldOrderError(f"no thing answering to '{words}' is in the world to remove")
    if len(found) > 1:
        raise WorldOrderError(
            f"'{words}' names {len(found)} things: "
            + "; ".join(f"{t.name}, {TH.where_words(world, t)}" for t in found)
        )
    return found[0]


def _aboard_remove(world: Any, words: str) -> tuple[str, dict[str, Any]]:
    """`aboard: remove <a thing>` (package 100): the thing taken out of the world, as if it
    had never been; no line of the play log, the director's log keeping the act."""
    from freesail.world import things as TH

    thing = _removed_thing(world, words)
    was = TH.where_words(world, thing, keeper_where=False)
    things = TH.things_of(world)
    things[:] = [t for t in things if t is not thing]
    return f"{thing.the} removed: it was {was}", {
        "thing": thing.id,
        "name": thing.name,
        "removed": True,
    }


def read_sum(words: str) -> float | None:
    """A sum of money in pounds from the words ('twenty guineas', '£30', '£6 10s', 'thirty
    pounds ten shillings', 'a guinea'), or None when the words are no sum."""
    from freesail.orders.numbers import read

    text = " ".join(str(words).lower().replace(",", " ").split())
    total = 0.0
    said = False
    m = _STERLING.match(text)
    if m is not None:
        shillings, pence = int(m.group("s") or 0), int(m.group("d") or 0)
        total += _figure(m.group("l")) + shillings / 20.0 + pence / 240.0
        text, said = text[m.end() :].strip(), True
    tokens = [t for t in text.replace("-", " ").split() if t not in ("and", "sterling")]
    i = 0
    while i < len(tokens):
        got = read(tokens, i)
        if got is None or i + got[1] >= len(tokens):
            return None
        unit = MONEY_UNITS.get(tokens[i + got[1]])
        if unit is None:
            return None
        total += got[0] * unit
        i += got[1] + 1
        said = True
    return round(total, 4) if said and total > 0 else None


def _party(world: Any, words: str) -> tuple[Any, str]:
    """(the person the words name, or None; the party in words: his name, else the words
    as said)."""
    words = " ".join(str(words or "").split()).strip(" .")
    people = getattr(world, "people", None)
    p = people.find(words) if (people is not None and words) else None
    return p, (p.name if p is not None else words)


def _transaction(body: str) -> tuple[str, re.Match[str]] | None:
    """(the kind, the match) of a transaction's words, or None."""
    said = " ".join(re.sub(r"^aboard\s*:", "", body, flags=re.I).split()).rstrip(".")
    for kind, rx in (
        ("received", _PAID_IN),
        ("paid", _PAID_OUT),
        ("freight", _FREIGHT),
        ("debt", _DEBT),
    ):
        m = rx.match(said)
        if m is not None:
            return kind, m
    return None


def _thing_words(body: str) -> str:
    return " ".join(re.sub(r"^aboard\s*:", "", body, flags=re.I).split()).rstrip(".")


def _aboard_thing(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`aboard: <a thing>, <where>[, <more of it>]`: a thing made, or a thing known moved
    (spec M7b §17a): never a line of the play log, which carries the thing where it is met
    (the people's reading, the places', the truth)."""
    from freesail.world import things as TH

    try:
        thing, where, moved = TH.make(world, _thing_words(body))
    except TH.ThingWordsError as e:
        raise WorldOrderError(str(e)) from None
    # where it is put, and where a thing known is taken from: aboard this ship, or in the
    # keeping of one aboard her, it is done to her; ashore, it is the world's (package 115,
    # part C: `aboard: a cask of brandy, ashore at Falmouth` is no act upon the ship)
    keeper = None
    if where.get("keeper"):
        people = getattr(world, "people", None)
        keeper = next((x for x in people.all if x.id == where["keeper"]), None) if people else None
    here = getattr(keeper, "aboard", True) if where.get("keeper") else where.get("place") != "shore"
    if moved and TH.place_of(world, thing)[0] != "shore":
        here = True
    letter = _thing_words(body).lower().startswith(("a letter from", "letter from"))
    _touch(
        world,
        "aboard.letter" if letter else "aboard.thing",
        hull=world if here else None,
        persons=[keeper] if keeper is not None and not here else (),
        body=body,
        aboard=world,
    )
    was = TH.where_words(world, thing, keeper_where=False) if moved else ""
    TH.put(thing, where)
    if not moved:
        TH.things_of(world).append(thing)
    now = TH.where_words(world, thing, keeper_where=False)
    data: dict[str, Any] = {"thing": thing.id, "name": thing.name, **thing.to_dict()}
    if moved:
        data["moved"] = True
        return f"{thing.the} moved: it was {was}, and is {now}", data
    desc = f" ({thing.description})" if thing.description else ""
    return f"{thing.name}{desc} made, {now}", data


def _aboard_transaction(world: Any, kind: str, m: re.Match[str]) -> tuple[str, dict[str, Any]]:
    """A transaction of the purse or the hold (spec M7b §17a): written in its own ledger
    with its cause, a notable line of the play log saying it as the purser's books do (the
    effect, never the order), the director's log keeping the act."""
    from freesail.world.places import pounds_words

    purse = getattr(world, "purse", None)
    now = world.clock.tick
    if kind == "freight":
        return _freight(world, m)
    pounds = read_sum(m.group("sum"))
    said = " ".join(m.group("sum").split())
    if pounds is None:
        raise WorldOrderError(
            f"'{said}' is no sum the purse reads: say '£30', '£6 10s', 'twenty guineas', "
            "'thirty pounds'"
        )
    if purse is None:
        raise WorldOrderError("she keeps no purse")
    who, party = _party(world, m.group("who") or "")
    why = f" for {m.group('for').strip()}" if m.groupdict().get("for") else ""
    sum_words = said if said.startswith("£") else f"{said} ({pounds_words(pounds)})"
    data: dict[str, Any] = {"kind": kind, "pounds": round(pounds, 2), "party": party}
    if kind == "received":
        if not party:
            raise WorldOrderError(
                "say who paid it: 'aboard: twenty guineas paid into the purse by Mr Veale'"
            )
        line = purse.receive(pounds, party, f"{sum_words}{why}", now)
        text = f"Paid into the purse by {party}, {sum_words}{why}; the purse {purse.words()}."
        world.record(Severity.NOTABLE, "purse.received", text, data=data | {"ledger": line})
        return f"{sum_words} paid into the purse by {party}; the purse {purse.words()}", data
    if kind == "paid":
        if not party:
            raise WorldOrderError(
                "say to whom it is paid: 'aboard: £6 paid from the purse to the pilot'"
            )
        if pounds > purse.pounds + 1e-9:
            raise WorldOrderError(
                f"the purse holds {purse.words()}, not {pounds_words(pounds)}: nothing is paid "
                "below nothing"
            )
        line = purse.pay_to(pounds, party, f"{sum_words}{why}", now)
        text = f"Paid from the purse to {party}, {sum_words}{why}; the purse {purse.words()}."
        world.record(Severity.NOTABLE, "purse.paid", text, data=data | {"ledger": line})
        return f"{sum_words} paid from the purse to {party}; the purse {purse.words()}", data
    to_us = m.group("dir").lower() == "by"
    line = purse.owe(pounds, party, f"{sum_words}{why}", now, to_us=to_us)
    text = f"{line[:1].upper()}{line[1:]}, entered in the purser's books."
    world.record(Severity.NOTABLE, "purse.owed", text, data=data | {"to_us": to_us})
    return line, data | {"to_us": to_us}


def _freight(world: Any, m: re.Match[str]) -> tuple[str, dict[str, Any]]:
    """`aboard: ten tons of wool freighted by Mr Veale at the quay for Falmouth`: the
    market's own form at no price (spec M7b §17a): the freight entered in the hold's ledger
    and the manifest with its cause, the goods off by the port's lighter where she lies in
    port, struck down at once where the freighter is aboard; refused in words where the hold
    has no room (the hold's tons are the game's, and no reason stows more)."""
    from freesail.orders.numbers import read_all
    from freesail.world.ports import BOAT_ASHORE_S, BOAT_PACE_KN, LIGHTER_S_PER_TON, Job

    tons = read_all(" ".join(m.group("tons").lower().replace("-", " ").split()))
    if tons is None or tons <= 0:
        raise WorldOrderError(f"'{m.group('tons')}' is no number of tons")
    good = " ".join(m.group("good").lower().split())
    hold = getattr(world, "hold", None)
    if hold is None or hold.capacity_tons <= 0:
        raise WorldOrderError("she has no hold for a cargo")
    ports = getattr(world, "dealings", None)
    coming = _tons_coming(ports)
    room = max(0.0, hold.room_tons - coming)
    if tons > room + 1e-9:
        bought = f" ({coming:g} tons bought are coming off)" if coming > 0 else ""
        raise WorldOrderError(
            f"there is room in the hold for {room:g} tons and no more{bought}; {tons:g} tons "
            f"of {good} will not stow"
        )
    who, party = _party(world, m.group("who") or "")
    port = ports.in_port() if (ports is not None and ports.ports) else None
    at = " ".join((m.group("at") or "").split())
    dest = " ".join((m.group("dest") or "").split())
    words = f"{tons:g} tons of {good} freighted" + (f" by {party}" if party else "")
    if port is not None:
        words += f" at {port.name}"
    elif at:
        words += f" at {at}"
    if dest:
        words += f" for {dest}"
    now = world.clock.tick
    hold.freight(tons, good, words, now)
    papers = getattr(world, "papers", None)
    if papers is not None:
        world.record(
            Severity.ROUTINE,
            "paper.written",
            papers.write("the manifest", words),
            data={"paper": "the manifest"},
        )
    data: dict[str, Any] = {"kind": "freight", "tons": tons, "good": good, "party": party}
    if port is not None and (who is None or not who.aboard):
        pull_s = ports.to_shore_m(port) / (BOAT_PACE_KN * units.KNOT)
        due = now + int(BOAT_ASHORE_S["purchase"] + tons * LIGHTER_S_PER_TON + pull_s)
        ports.jobs.append(
            Job(due, "lighter", port.id, {"items": [{"good": good, "tons": tons, "freight": 1}]})
        )
        text = f"{words[:1].upper()}{words[1:]}; the lighter brings it off."
        data |= {"port": port.id, "due_tick": due}
        said = f"{words}; off by the lighter"
    else:
        hold.stow(good, tons)
        text = (
            f"{words[:1].upper()}{words[1:]}, struck down into the hold; the manifest "
            f"{hold.words()}."
        )
        said = f"{words}; struck down into the hold"
    world.record(Severity.NOTABLE, "hold.freighted", text, data=data)
    return said, data


def _tons_coming(ports: Any) -> float:
    """The tons bought or freighted and not yet in the hold: in the boat on her errand of a
    purchase, or in the port's lighter (the hold's room is the room left after them)."""
    if ports is None:
        return 0.0
    tons = 0.0
    boat = getattr(ports, "boat", None)
    if boat is not None and getattr(boat, "away", False):
        for item in getattr(boat, "carrying", None) or []:
            if item.get("kind") == "purchase":
                tons += float(item.get("tons") or 0.0)
    for job in getattr(ports, "jobs", None) or []:
        if job.kind == "lighter":
            tons += sum(float(i.get("tons") or 0.0) for i in job.payload.get("items") or [])
    return tons


def _aboard_reach(world: Any, body: str) -> str | None:
    """The rule of reach for the `aboard:` channel (package 53b): no thing put into or
    taken out of the keeping of a person a model or the player holds but by his own act,
    and no sum paid, freight sent or debt owed by him but by his own word."""
    from freesail.world import things as TH

    tx = _transaction(body)
    if tx is not None:
        kind, m = tx
        if kind in ("received", "freight") or (kind == "debt" and m.group("dir").lower() == "by"):
            who, _party_words = _party(world, m.group("who") or "")
            held = TH.held_by(world, who)
            if who is not None and held:
                return (
                    f"{who.name} is held by {held}: a sum, a freight or a debt of his is his "
                    "holder's own word, and nobody gives it for him"
                )
        return None
    removal = _removal(body)
    if removal is not None:
        # package 100: nothing removed out of a held person's keeping
        try:
            thing = _removed_thing(world, removal)
        except WorldOrderError:
            return None
        owner = TH.keeper_of(world, thing)
        held = TH.held_by(world, owner)
        if owner is not None and held:
            return (
                f"{thing.the} is in {owner.name}'s keeping, and he is held by {held}: nothing "
                "is taken out of a held person's keeping but by his own act"
            )
        return None
    try:
        thing, where, moved = TH.make(world, _thing_words(body))
    except TH.ThingWordsError:
        return None
    if moved and thing.keeper:
        owner = TH.keeper_of(world, thing)
        held = TH.held_by(world, owner)
        if owner is not None and held:
            return (
                f"{thing.the} is in {owner.name}'s keeping, and he is held by {held}: nothing "
                "is taken out of a held person's keeping but by his own act"
            )
    if where.get("keeper"):
        people = getattr(world, "people", None)
        to = next((p for p in people.all if p.id == where["keeper"]), None) if people else None
        held = TH.held_by(world, to)
        if to is not None and held:
            return (
                f"{to.name} is held by {held}: nothing is put into a held person's keeping but "
                "by his own act; leave it where he can take it ('on the cabin table') and say so"
            )
    return None


def _doubt_aboard_new(world: Any, body: str) -> str | None:
    """The doubt of a transaction (package 53b): a sum from nobody, or from a person the
    world does not know; a payer, a payee or a freighter neither aboard nor at a port she
    lies within a boat's reach of; a sum beyond a port's means by the business's figures; a
    freight with no lighter to bring it (she lies in no port and the freighter is not
    aboard). A thing moved from one port to another, or between the ship and a port beyond
    a boat's reach, by no hand that could carry it. A thing made is never doubted."""
    from freesail.world import things as TH
    from freesail.world.places import pounds_words

    tx = _transaction(body)
    removal = _removal(body) if tx is None else None
    if removal is not None:
        return _doubt_removal(world, removal)
    if tx is None:
        try:
            thing, where, moved = TH.make(world, _thing_words(body))
        except TH.ThingWordsError:
            return None
        if not moved:
            return None
        return _doubt_thing_moved(world, thing, where)
    kind, m = tx
    if kind == "debt":
        return None
    who, party = _party(world, m.group("who") or "")
    if kind in ("received", "freight") and not party:
        return "money or goods from nobody: no payer is named, and nothing comes aboard of itself"
    if who is None and party:
        return (
            f"nobody answering to '{party}' is among the people: money or goods from nobody "
            "the world knows ('person: make ...' first, or give a reason)"
        )
    ports = getattr(world, "dealings", None)
    port = None
    if who is not None and not who.aboard and who.where != "boat":
        port = ports.ports.get(who.port) if (ports is not None and who.port) else None
        miles = _port_miles(world, port)
        if port is None or miles is None or miles > BOAT_REACH_NM:
            off = f" at {port.name}, {miles:.0f} miles off" if (port and miles is not None) else ""
            return (
                f"{who.name} is {world.people.state_words(who)}{off}: neither aboard nor at a "
                f"port she lies within a boat's reach of ({BOAT_REACH_NM:g} miles), so no hand "
                "carries it"
            )
    if kind == "freight":
        in_port = ports.in_port() if (ports is not None and ports.ports) else None
        if in_port is None and (who is None or not who.aboard):
            return "she lies in no port: no lighter brings a freight off to her at sea"
        return None
    pounds = read_sum(m.group("sum"))
    if pounds is None:
        return None
    if port is None and ports is not None and ports.ports:
        port = ports.in_port()
        if port is None:
            near = ports.nearest()
            port = near[0] if near is not None else None
    from freesail.world.business import port_means_pounds

    means = port_means_pounds(world, port) if port is not None else None
    if means is not None and pounds > means:
        return (
            f"{pounds_words(pounds)} in one sum is beyond {port.name}'s means by the business's "
            f"figures (a full lading of its dearest good, {pounds_words(means)})"
        )
    return None


def _doubt_removal(world: Any, words: str) -> str | None:
    """The doubt of a thing removed (package 100): it lies before the eyes of a person a
    model or the player holds (within his reach), who would see it go by no hand."""
    from freesail.world import things as TH

    try:
        thing = _removed_thing(world, words)
    except WorldOrderError:
        return None
    people = getattr(world, "people", None)
    if people is None:
        return None
    for _station, name, who in held_stations_everywhere(world):
        person = people.find_anywhere(name) if name else None
        if person is not None and TH.reach_why(world, person, thing) is None:
            return (
                f"{thing.the} lies within the reach of {person.name}, held by {who}, who would "
                "see it go by no hand"
            )
    return None


def _doubt_thing_moved(world: Any, thing: Any, where: dict[str, Any]) -> str | None:
    from freesail.world import things as TH

    here_place, here_port, _, _hull = TH.place_of(world, thing)
    if where.get("keeper"):
        people = getattr(world, "people", None)
        everyone = getattr(people, "everyone", None) or people.all  # any hull's (step 2)
        # the man meant, by his id AND his ship where the words gave it (`things._keeps`'s
        # question; the second reader of 5793781f: the first "captain" of any ship was taken)
        home = str(where.get("keeper_home") or "")
        to = next(
            (
                p
                for p in everyone
                if p.id == where["keeper"] and (not home or str(p.home or "") == home)
            ),
            None,
        )
        if to is None:
            return None
        if to.aboard or to.where in ("boat", "cutter"):
            there_place, there_port = "aboard", None
        else:
            there_place, there_port = "shore", to.port
    else:
        there_place, there_port = str(where.get("place") or ""), where.get("port")
    here_ashore = here_place == "shore"
    there_ashore = there_place == "shore"
    if here_ashore and there_ashore and here_port != there_port:
        return (
            f"{thing.the} would go from one port to another in a word, by no hand that carries it"
        )
    if here_ashore != there_ashore:
        ports = getattr(world, "dealings", None)
        pid = here_port if here_ashore else there_port
        port = ports.ports.get(pid) if (ports is not None and pid) else None
        miles = _port_miles(world, port)
        if port is not None and miles is not None and miles > BOAT_REACH_NM:
            return (
                f"{thing.the} would cross between the ship and {port.name}, {miles:.0f} miles "
                f"off: no boat carries it so far ({BOAT_REACH_NM:g} miles at the most)"
            )
    return None


def _aboard(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`aboard: <a thing found aboard>`, the table's (package 50); else a transaction of
    the purse or the hold, or a thing made or moved (package 53b); else a captive's parole
    set (package 74, the design's §3.2: `aboard the Renard: the parole of Captain Bowen
    given`); else refused in words naming the forms."""
    found = _aboard_match(world, body)
    if found is None:
        from freesail.world.captive import _captives_aboard, read_parole_form, set_parole

        parole = read_parole_form(_thing_words(body))
        if parole is not None:
            name, given = parole
            captive = next(
                (p for p in _captives_aboard(world) if p.name.lower() == name.lower()), None
            )
            _touch(world, "prize.parole", hull=world, persons=[captive], body=body)
            # the line is the captor's log's, heard by the captive aboard her: it says what
            # he did and names no director (85's rule; the lead's find of 2026-11-11)
            text = set_parole(world, world, name, given, "")
            return text, {"parole": name, "given": given}
        tx = _transaction(body)
        if tx is not None:
            key = {"received": "aboard.paid_in", "paid": "aboard.paid_out"}.get(tx[0])
            _touch(world, key or f"aboard.{tx[0]}", hull=world, body=body)
            return _aboard_transaction(world, *tx)
        removal = _removal(body)
        if removal is not None:
            _touch(world, "aboard.removed", hull=world, body=body)
            return _aboard_remove(world, removal)
        if "," in _thing_words(body):
            return _aboard_thing(world, body)
        forms = "; ".join(_form_words(t) for t in aboard_table())
        raise WorldOrderError(
            f"An aboard order is one of the table's things ({forms}), or {ABOARD_FORMS}."
        )
    thing, slot = found
    hurt = None
    if _slot_of(thing) == "person" and slot is not None:
        hurt = next((x for x in world.people.people if x.id == slot), None)
    _touch(
        world,
        "aboard.found",
        hull=world,
        persons=[hurt],
        harm=thing_harm(world, thing),
        body=body,
        thing=str(thing["id"]),
    )
    return _aboard_found(world, body)


def thing_harm(world: Any, thing: dict[str, Any]) -> str:
    """The harm of a thing found aboard as it would fall now (`data/director/aboard.yaml`,
    `harm`; package 115, part C): the table's word, a `deadly` thing with a `deadly_when`
    being deadly only while its condition holds (`manned`: anyone is in the ship's boat,
    who is lost with her) and harmless else."""
    harm = str(thing.get("harm", HARM_NONE) or HARM_NONE).lower()
    when = str(thing.get("deadly_when") or "").lower()
    if harm != HARM_DEADLY or not when:
        return harm
    if when == "manned":
        from freesail.world.boats import manned_hull

        try:
            manned = manned_hull(world, world.own) is not None
        except Exception:  # noqa: BLE001  (a ship with no boat has nobody in one)
            manned = False
        return HARM_DEADLY if manned else HARM_NONE
    raise ValueError(f"the aboard table's deadly_when has no condition '{when}'")


def _aboard_found(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`aboard: <a thing found aboard>`: the thing's effect in the part graph or the
    stores, and its people's report as a notable line of the play log (the order itself
    is for the record only, decision 46). A thing's effect that wants what she lacks (a
    chronometer, a glass, spare canvas) changes nothing and is refused in words."""
    found = _aboard_match(world, body)
    if found is None:
        forms = "; ".join(_form_words(t) for t in aboard_table())
        raise WorldOrderError(f"An aboard order is one of the table's things: {forms}.")
    thing, target = found
    effect = dict(thing.get("effect") or {})
    name = _target_words(world, thing, target)
    for key in effect:
        lacking = _ABOARD_LACKS.get(key)
        why = lacking(world) if lacking is not None else None
        if why:
            # the game has no way to do it as said: nothing changed, and the words say why
            raise WorldOrderError(why)
    data: dict[str, Any] = {"thing": thing["id"]}
    whats = [
        _ABOARD_EFFECTS[key](world, thing, target, name, value, data)
        for key, value in effect.items()
        if key in _ABOARD_EFFECTS
    ]
    if not whats:
        unmodelled = str(thing.get("unmodelled") or "nothing of it is modelled yet")
        whats = [f"{thing['id'].replace('_', ' ')} reported ({unmodelled})"]
        data["report_only"] = True
    report = _fill(str(thing.get("report") or ""), thing, name)
    report = report[:1].upper() + report[1:]
    world.record(Severity.NOTABLE, "aboard.found", report, data=data)
    return f"found aboard: {'; '.join(whats)}", data


# The effects a thing found aboard may have (`data/director/aboard.yaml`, `effect:`), each
# a change to what the ship models, by the table's key: `(world, thing, target, the
# target's name, the table's value, the line's data) -> the change in words`. Several keys
# in one thing are each done, in the table's order. `report_only` (or no key) changes
# nothing and says so.


def _cut_condition(world: Any, target: str, value: Any, data: dict[str, Any], key: str) -> float:
    part = world.ship.parts[target]
    was = float(getattr(part, "condition", 100.0))
    part.condition = min(was, float(value if value is not None else SPRUNG_CONDITION))
    data.update({key: target, "condition": part.condition, "was": was})
    return part.condition


def _fx_spar(world, thing, target, name, value, data) -> str:
    c = _cut_condition(world, target, value or SPRUNG_CONDITION, data, "spar")
    return f"{name} {thing.get('state') or 'sprung'} (its condition {c:g})"


def _fx_part(world, thing, target, name, value, data) -> str:
    c = _cut_condition(world, target, value, data, "part")
    return f"{name} {thing.get('state') or 'worn'} (its condition {c:g})"


def _fx_cable(world, thing, target, name, value, data) -> str:
    from freesail.ship.parts import ground_tackle

    anchor = next(a for a in ground_tackle(world.ship).anchors if a.id == target)
    was = float(anchor.cable_condition)
    anchor.cable_condition = min(was, float(value))
    data.update({"anchor": target, "cable_condition": anchor.cable_condition, "was": was})
    return f"{name}'s cable chafed (its condition {anchor.cable_condition:g})"


def _fx_water_tons(world, thing, target, name, value, data) -> str:
    stores = getattr(world, "stores", None)
    lost = float(value)
    if stores is not None:
        taken = min(lost, max(0.0, float(stores.water_tons)))
        stores.water_tons = max(0.0, float(stores.water_tons) - lost)
        data.update({"water_tons_lost": taken, "water_tons": stores.water_tons})
    return f"{lost:g} ton{'' if lost == 1 else 's'} of water lost"


def _fx_water_share(world, thing, target, name, value, data) -> str:
    stores = world.stores
    lost = max(0.0, float(stores.water_tons)) * min(max(float(value), 0.0), 1.0)
    stores.water_tons = max(0.0, float(stores.water_tons) - lost)
    data.update({"water_tons_lost": round(lost, 3), "water_tons": stores.water_tons})
    return f"{lost:.1f} tons of water lost, {float(value):.0%} of what was in the tier"


def _fx_water_foul(world, thing, target, name, value, data) -> str:
    stores = getattr(world, "stores", None)
    if stores is not None:
        stores.foul = True
    data["water_foul"] = True
    return "the water found foul"


def _fx_provisions_share(world, thing, target, name, value, data) -> str:
    stores = world.stores
    lost = max(0.0, float(stores.provisions_days)) * min(max(float(value), 0.0), 1.0)
    stores.provisions_days = max(0.0, float(stores.provisions_days) - lost)
    data.update({"provisions_days_lost": round(lost, 3), "provisions_days": stores.provisions_days})
    return f"{lost:.1f} days of provisions lost, {float(value):.0%} of what was in store"


def _fx_provisions_days(world, thing, target, name, value, data) -> str:
    stores = world.stores
    lost = min(float(value), max(0.0, float(stores.provisions_days)))
    stores.provisions_days = max(0.0, float(stores.provisions_days) - lost)
    data.update({"provisions_days_lost": round(lost, 3), "provisions_days": stores.provisions_days})
    return f"{lost:.1f} days of provisions lost"


def _fx_cargo(world, thing, target, name, value, data, share: bool = False) -> str:
    from freesail.world.places import _tons

    hold = world.hold
    have = hold.goods.get(target, 0.0)
    tons = have * min(max(float(value), 0.0), 1.0) if share else float(value)
    cause = str(thing.get("cause") or "found spoiled")
    tons = min(tons, have)
    words = f"{_tons(tons)} of {target} struck off the manifest, {cause}"
    lost = hold.lose(target, tons, words, world.clock.tick)
    data.update({"good": target, "tons_lost": round(lost, 3), "tons": hold.goods.get(target, 0.0)})
    return f"{_tons(lost)} of {target} struck off, {cause}"


def _fx_cargo_share(world, thing, target, name, value, data) -> str:
    return _fx_cargo(world, thing, target, name, value, data, share=True)


def _fx_spare_sails(world, thing, target, name, value, data) -> str:
    from freesail.ship.parts import sail_room

    room = sail_room(world.ship)
    bar = float(value)
    hit = 0
    for spare in room.sails:
        if spare.condition > bar:
            spare.condition = bar
            hit += 1
    data.update({"spare_sails_worn": hit, "spare_sails_condition": bar})
    return f"{hit} spare sail{'' if hit == 1 else 's'} in the sail room worn to {bar:g}"


def _fx_cordage_share(world, thing, target, name, value, data) -> str:
    from freesail.ship.parts import cordage

    store = cordage(world.ship)
    lost = max(0.0, float(store.fathoms)) * min(max(float(value), 0.0), 1.0)
    store.take(lost)
    data.update({"cordage_fathoms_lost": round(lost, 1), "cordage_fathoms": store.fathoms})
    return f"{lost:.0f} fathoms of spare cordage lost"


def _fx_chronometer(world, thing, target, name, value, data) -> str:
    c = world.navigation.chronometer
    c.going = False
    c.stopped = str(value) if isinstance(value, str) else "stopped of itself in its box"
    data.update({"chronometer_stopped": True})
    return f"{c.name} stopped"


def _fx_glass(world, thing, target, name, value, data) -> str:
    world.glass = None
    world.ship.extra["glass_broken"] = True
    data["glass_broken"] = True
    return "the glass broken"


def _fx_leak_stopped(world, thing, target, name, value, data) -> str:
    # the ground's leak and every started seam stopped (package 73: the keeper's, as the
    # carpenter's caulking stops them); the shot holes are the carpenter's plugs
    extra = world.ship.extra
    was = float(extra.get("leak_m_per_h", 0.0) or 0.0)
    stopped = world.water.stop_leaks(int(world.clock.tick))
    data.update({"leak_stopped": True, "leak_m_per_h_was": round(was, 3), "stopped": stopped})
    return "the leak stopped"


def _fx_well_pumped(world, thing, target, name, value, data) -> str:
    hull = world.ship.hull
    was = float(hull.water_in_well_m)
    tons = world.water.pump_out()
    data.update({"well_pumped": True, "well_m_was": round(was, 2), "tons": round(tons, 1)})
    return f"the well pumped dry ({was:.2f} m of water pumped out)"


def _fx_leak_started(world, thing, target, name, value, data) -> str:
    """A seam found working (package 73: modelled now): a leak of so many tons an hour
    from a started seam, until the carpenter caulks it (`stop the leak`)."""
    seam = world.water.start_seam(float(value), "a seam started below the wale")
    data.update({"leak_t_per_h": float(value), "seam_since": seam["since"]})
    return f"a seam started, making {float(value):g} tons an hour"


def _fit_men(world: Any) -> list[Any]:
    crew = (getattr(world.ship, "extra", None) or {}).get("crew")
    if crew is None:
        return []
    from freesail.crew.model import Station

    return [
        s for s in crew.sailors if s.fit and not s.hurt and s.station is not Station.QUARTERDECK
    ]


def _fx_sick_men(world, thing, target, name, value, data) -> str:
    """So many men taken ill (package 73): on the sick list by the health keeper, with the
    thing's `cause` words."""
    from freesail.crew.model import number_words

    n = max(1, int(value or 1))
    rng = world.rng.stream("health")
    pool = _fit_men(world)
    taken = []
    while pool and len(taken) < n:
        taken.append(pool.pop(int(rng.random() * len(pool)) % len(pool)))
    how = str(thing.get("cause") or "a fever")
    sick = world.health.make_sick(taken, how, int(world.clock.tick))
    data.update({"sick": [s.id for s in sick], "names": [s.name for s in sick], "how": how})
    return f"{number_words(len(sick))} on the sick list ({how})"


def _fx_sick_share(world, thing, target, name, value, data) -> str:
    """That share of the fit men taken ill (package 73): the fever in the ship."""
    pool = _fit_men(world)
    n = max(1, int(round(float(value or 0.1) * len(pool))))
    return _fx_sick_men(world, thing, target, name, n, data)


def _fx_person_hurt(world, thing, target, name, value, data) -> str:
    """A person of the company hurt by the director's hand (package 73): the health
    keeper's wound, light or grave as the thing says, his station told its roads as the
    shot's hit tells them."""
    people = world.people
    p = next((x for x in people.people if x.id == target), None)
    crew = (getattr(world.ship, "extra", None) or {}).get("crew")
    sailor = (
        crew.by_id.get(getattr(p, "sailor_id", None))
        if crew is not None and p is not None
        else None
    )
    if sailor is None:
        raise WorldOrderError(f"{name} is no man of the muster to be hurt")
    if sailor.hurt:
        raise WorldOrderError(f"{name} is {sailor.hurt} already")
    grave = str(value or "light").lower() == "grave"
    how = str(thing.get("cause") or "a fall")
    rng = world.rng.stream("health")
    world.health.hit(sailor, False, rng, int(world.clock.tick), how=how)
    sailor.wound = "grave" if grave else "light"
    data.update({"person": p.id, "sailor": sailor.id, "wound": sailor.wound, "how": how})
    return f"{name} wounded ({how}, {'dangerously' if grave else 'lightly'})"


def _fx_surgeon_sick(world, thing, target, name, value, data) -> str:
    """The surgeon taken ill (package 73): off his work, the wounded to their messmates
    and his mates until he is up."""
    surgeon = world.health.surgeon()
    sick = world.health.make_sick(
        [surgeon], str(thing.get("cause") or "a fever"), int(world.clock.tick)
    )
    data.update({"sick": [s.id for s in sick], "names": [s.name for s in sick]})
    return f"the surgeon, {surgeon.name}, on his own sick list"


def _fx_gun_dismounted(world, thing, target, name, value, data) -> str:
    """A gun found dismounted (package 70): the same state a shot leaves (`combat.hits`),
    the gun out of the bill until 73's carpenter remounts it."""
    gun = world.ship.guns[target]
    was = gun.dismounted
    gun.dismounted = True
    battery = (getattr(world.ship, "extra", None) or {}).get("battery")
    if battery is not None and hasattr(battery, "services"):
        svc = battery.services.get(gun.id)
        if svc is not None:
            svc.phase = -1
    data.update({"gun": target, "was_dismounted": was})
    return f"{name} dismounted (out of the bill)"


def _fx_cartridges_damp(world, thing, target, name, value, data) -> str:
    """Cartridges found damp (package 70): that share of every calibre's cartridges
    struck off the gunner's count, as a shot hole at the magazine or a leak would."""
    from freesail.ship.parts import magazine

    mag = magazine(world.ship)
    share = float(value if value is not None else 0.25)
    lost = mag.spoil(share)
    data.update({"share": share, "cartridges_lost": lost})
    return f"{lost} cartridges damp and struck off the gunner's count"


def _fx_boat_lost(world, thing, target, name, value, data) -> str:
    """The boat lost by the director's word (`world.boats.lose_boat`): stove, swamped or
    gone adrift, with her people if any are in her; sent on no errand and manned by nobody
    until the yard replaces her."""
    from freesail.world.boats import lose_boat

    how = str(value or "stove")
    words = {
        "stove": "stove against the side",
        "swamped": "swamped alongside",
        "cut adrift": "gone adrift, her painter parted",
    }.get(how, how)
    text = lose_boat(world, world.own, how, words)
    data.update({"boat_lost": how})
    return text


_ABOARD_EFFECTS: dict[str, Any] = {
    "gun_dismounted": _fx_gun_dismounted,
    "cartridges_damp": _fx_cartridges_damp,
    "spar_condition": _fx_spar,
    "sail_condition": _fx_part,
    "line_condition": _fx_part,
    "cable_condition": _fx_cable,
    "water_tons": _fx_water_tons,
    "water_share": _fx_water_share,
    "water_foul": _fx_water_foul,
    "provisions_share": _fx_provisions_share,
    "provisions_days": _fx_provisions_days,
    "cargo_tons": _fx_cargo,
    "cargo_share": _fx_cargo_share,
    "spare_sails_condition": _fx_spare_sails,
    "cordage_share": _fx_cordage_share,
    "chronometer_stopped": _fx_chronometer,
    "glass_broken": _fx_glass,
    "leak_stopped": _fx_leak_stopped,
    "well_pumped": _fx_well_pumped,
    "leak_tons_per_h": _fx_leak_started,
    # package 73 (item 8): the people's health by the director's hand
    "sick_men": _fx_sick_men,
    "sick_share": _fx_sick_share,
    "person_hurt": _fx_person_hurt,
    "surgeon_sick": _fx_surgeon_sick,
    # package 82 (item 6): the boat stove, swamped or gone adrift by the director's word
    "boat_lost": _fx_boat_lost,
}


def _lacks_boat(world: Any) -> str | None:
    dealings = getattr(world, "dealings", None)
    boats = getattr(getattr(world.ship, "spec", None), "boats", None) or []
    if dealings is None or not boats:
        return "she carries no boat"
    state = dealings.boat
    if state.lost:
        return f"the boat is lost already ({state.lost_words})"
    return None


def _lacks_stores(world: Any) -> str | None:
    return None if getattr(world, "stores", None) is not None else "she keeps no stores"


def _lacks_chronometer(world: Any) -> str | None:
    nav = getattr(world, "navigation", None)
    c = getattr(nav, "chronometer", None)
    if c is None:
        return "she carries no chronometer"
    if not c.going:
        return f"{c.name} is stopped already"
    return None


def _lacks_glass(world: Any) -> str | None:
    if getattr(world, "glass", None) is not None:
        return None
    extra = getattr(getattr(world, "ship", None), "extra", None) or {}
    return "the glass is broken already" if extra.get("glass_broken") else "she carries no glass"


def _lacks_sail_room(world: Any) -> str | None:
    from freesail.ship.parts import sail_room

    return None if len(sail_room(world.ship)) else "there is no spare canvas in the sail room"


def _lacks_cordage(world: Any) -> str | None:
    from freesail.ship.parts import cordage

    return None if cordage(world.ship).fathoms > 0 else "there is no spare cordage in the store"


def _lacks_hull(world: Any) -> str | None:
    return None if getattr(world.ship, "hull", None) is not None else "she has no hull modelled"


# What a thing's effect wants of the ship before it is done (else the game has no way to
# do it as said, and nothing changes): by the effect's key, the reason she lacks it or None.
def _lacks_muster(world: Any) -> str | None:
    crew = (getattr(getattr(world, "ship", None), "extra", None) or {}).get("crew")
    if crew is None or getattr(world, "health", None) is None:
        return "she keeps no muster"
    return None


def _lacks_surgeon(world: Any) -> str | None:
    why = _lacks_muster(world)
    if why:
        return why
    if world.health.surgeon() is None:
        return "she bears no surgeon, or he is ill already"
    return None


_ABOARD_LACKS: dict[str, Any] = {
    "sick_men": _lacks_muster,
    "sick_share": _lacks_muster,
    "person_hurt": _lacks_muster,
    "surgeon_sick": _lacks_surgeon,
    "water_share": _lacks_stores,
    "provisions_share": _lacks_stores,
    "provisions_days": _lacks_stores,
    "spare_sails_condition": _lacks_sail_room,
    "cordage_share": _lacks_cordage,
    "chronometer_stopped": _lacks_chronometer,
    "glass_broken": _lacks_glass,
    "well_pumped": _lacks_hull,
    "boat_lost": _lacks_boat,  # package 82, item 6
}
# The keys the table's things may use: the effects and `report_only`.
ABOARD_EFFECT_KEYS = frozenset(_ABOARD_EFFECTS) | {"report_only"}
# The effects that fall on the target a slot names, by the slot every form must name.
ABOARD_EFFECT_SLOTS: dict[str, str] = {
    "gun_dismounted": "gun",  # package 70
    "spar_condition": "spar",
    "sail_condition": "sail",
    "line_condition": "line",
    "cable_condition": "anchor",
    "cargo_tons": "good",
    "cargo_share": "good",
}
# The keys the table's `plausible_when` may use (`_doubt_aboard`).
ABOARD_PLAUSIBLE_KEYS = frozenset(
    {
        "under_fire",  # package 70: a shot has struck her within the last ten minutes
        "at_quarters",  # package 70: the hands at quarters, or not
        "strained",
        "sea_above",
        "days_out",
        "days_since_watered",
        "wind_above",
        "at_anchor",
        "leaking",
        "well_above",
        "pumps_cannot",  # package 73: the ship's own pumps could not do it
    }
)


# ---------------------------------------------------------------------------
# The feasibility check (spec M7b §3; decision 50): doubted, not refused
# ---------------------------------------------------------------------------

# The sentence the director is answered with after the doubt's reason (the owner's words,
# decision 50).
REENTER_WORDS = (
    "If you think the action you requested is still reasonable, you may enter it again "
    "along with a [reason: ...], and it will be logged and performed."
)
# A cutter with a letter is sent from a port within this of the ship; sent from farther, a
# port could not know where to find her (judgement: a day's sail for a cutter).
LETTER_REACH_NM = 60.0
# A price changed by more than this share of its standing is a market out of its ordinary.
PRICE_SWING = 0.3
# A low appended with its centre within this of the ship, deep, is a gale out of a steady
# glass: the glass would have been falling for a day before such a centre came so near.
LOW_NEAR_KM = 300.0
# ...and "deep" is an anomaly below this many hPa under the month's background.
LOW_DEEP_HPA = 12.0
# The visibility, in miles, at or above which the weather is clear for the horizon's doubt.
CLEAR_NM = 10.0
# A sail's height for the horizon a new ship is doubted inside (a brig's trucks, metres).
SAIL_HEIGHT_M = 30.0


# ---------------------------------------------------------------------------
# cartel (package 74, the design's §3.4): a vessel under a flag of truce for the prisoners
# ---------------------------------------------------------------------------

_CARTEL = re.compile(
    r"^\s*cartel\s*:\s*(?:a\s+)?cartel\s+from\s+(?P<port>[\w' -]+?)\s+for\s+(?P<who>.+?)\s*\.?\s*$",
    re.I,
)
_CARTEL_PRISONERS_OF = re.compile(
    r"^the\s+prisoners\s+of\s+(?:the\s+)?(?P<ship>[\w' -]+)$|^the\s+prisoners$", re.I
)


def _cartel_parts(world: Any, body: str) -> tuple[Any, list[Any], Any, str]:
    """(the port, the persons, the hull that holds them, the words) from the form; refused
    in words for a port the world has not, a person nobody holds prisoner."""
    from freesail.world.captive import _captives_aboard

    m = _CARTEL.match(body)
    if m is None:
        raise WorldOrderError(
            "A cartel order is 'cartel: a cartel from <port> for <persons>' ('for Captain "
            "Bowen', 'for the prisoners of the Amazon', 'for the prisoners')."
        )
    port = _port_named(world, m.group("port"))
    who = " ".join(m.group("who").split()).strip('"')
    hulls = getattr(world, "hulls", None) or {}
    holders: list[tuple[Any, list[Any]]] = []
    for hull in hulls.values():
        captives = _captives_aboard(hull)
        if captives:
            holders.append((hull, captives))
    pm = _CARTEL_PRISONERS_OF.match(who)
    if pm is not None:
        ship = (pm.group("ship") or "").strip().lower()
        for hull, captives in holders:
            picked = [
                p
                for p in captives
                if not ship
                or str(getattr(getattr(hull, "ship", None), "name", "")).lower() == ship
                or _home_name(world, p).lower() == ship
            ]
            if picked:
                return port, picked, hull, who
        whose = who.replace("the prisoners", "").strip() or "of any ship"
        raise WorldOrderError(f"Nobody holds prisoners {whose}; a cartel is for persons held.")
    names = [n.strip() for n in re.split(r",|\s+and\s+", who) if n.strip()]
    for hull, captives in holders:
        picked = [p for p in captives if any(p.name.lower() == n.lower() for n in names)]
        if picked:
            return port, picked, hull, who
    raise WorldOrderError(f"Nobody holds {who} prisoner; a cartel is for persons held.")


def _home_name(world: Any, person: Any) -> str:
    hulls = getattr(world, "hulls", None) or {}
    home = hulls.get(str(getattr(person, "home", "") or ""))
    return str(getattr(getattr(home, "ship", None), "name", "") or "")


def _port_named(world: Any, words: str) -> Any:
    ports = getattr(getattr(world, "ports", None), "ports", None) or {}
    key = " ".join(str(words).lower().split())
    for port in ports.values():
        if port.id.lower() == key or port.name.lower() == key:
            return port
    names = ", ".join(p.name for p in ports.values())
    raise WorldOrderError(f"No port named {words!r} is on this chart; the ports: {names}.")


def _cartel(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    from freesail.world.captive import put_cartel

    port, persons, holder, who = _cartel_parts(world, body)
    _touch(world, "prize.cartel", hull=holder, persons=persons)
    v = put_cartel(world, port, persons, holder, who)
    names = ", ".join(p.name for p in persons)
    text = (
        f"A cartel from {port.name} under a flag of truce, for {names}, held aboard the "
        f"{holder.ship.name}: she sails from {port.name}'s road."
    )
    world.record(
        Severity.NOTABLE,
        "prize.cartel_sent",
        text,
        data={"cartel": v.id, "port": port.id, "persons": [p.name for p in persons]},
    )
    return text, {"cartel": v.id, "port": port.id, "persons": [p.name for p in persons]}


def _court(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """The court martial's three forms (package 74, step 6; the design's §7.1): `court: sits
    on <person> for the loss of the <ship> at <port>`, `court: read the log of the action`,
    `court: the verdict on <person>: <verdict>`; refused in the court's own words."""
    from freesail.world import court as CM

    low = " ".join(body.lower().split())
    root = world_of(world) or world
    try:
        if low.startswith("court: read") or low.startswith("court: the verdict"):
            # the court that sits is on a person: the accused is whom its words reach
            rec = CM.sitting(world)
            accused = CM._accused(root, rec) if rec is not None else None
            key = "court.read" if low.startswith("court: read") else "court.verdict"
            _touch(world, key, persons=[accused])
            if key == "court.read":
                return CM.read_log(world, body)
            return CM.verdict(world, body)
        _touch(world, "court.sits", persons=[CM._parts_sit(root, body)[0]])
        return CM.sit(world, body)
    except CM.CourtError as e:
        raise WorldOrderError(str(e)) from None


def _command(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`command: a new command for <person>: the <description> "<name>" at <port>` (the
    design's §7.2): the scenario written under the saves."""
    from freesail.world import court as CM

    try:
        _touch(world, "command.new", persons=[CM._parts_command(world_of(world) or world, body)[0]])
        return CM.new_command(world, body)
    except CM.CourtError as e:
        raise WorldOrderError(str(e)) from None


_EXCHANGED = re.compile(
    r'^person:\s*(?:"(?P<name>[^"]+)"|(?P<bare>.+?))\s+is\s+exchanged(?:\s+at\s+(?P<port>.+?))?'
    r"\s*\.?\s*$",
    re.I,
)


def _exchanged(world: Any, m: re.Match[str]) -> tuple[str, dict[str, Any]]:
    """`person: "<name>" is exchanged at <port>` (the design's §8): a captive landed as a
    prisoner freed at the port by cartel or exchange, the plausible cause the director gives:
    ashore at the port's quay, his confinement gone, the exchange in his record."""
    from freesail.world import court as CM
    from freesail.world.captive import captive_of, release

    name = " ".join(str(m.group("name") or m.group("bare") or "").split()).strip('"')
    person = _person_anywhere(world, name)
    if person is None:
        raise WorldOrderError(f"No person of the world is named {name!r}.")
    rec = captive_of(world)
    mine = rec is not None and rec.get("person") == person.name
    held = bool(getattr(person, "confined_to", "") or getattr(person, "liberty", ()))
    landed = not getattr(person, "aboard", True) and (
        str(getattr(person, "ashore_at", "")) == "agent_for_prisoners"
    )
    if not (mine or held or landed):
        raise WorldOrderError(
            f"{person.name} is no prisoner: an exchange frees a prisoner of war held aboard or "
            "landed to the agent for prisoners."
        )
    if m.group("port"):
        port = _port_named(world, m.group("port"))
    else:
        ports = getattr(getattr(world, "ports", None), "ports", {}) or {}
        port = ports.get(str(getattr(person, "port", "") or ""))
        if port is None:
            raise WorldOrderError(f"Say at which port {person.name} is exchanged.")
    was = f"ashore at {_port_words_of(world, person)}" if not person.aboard else "held aboard"
    _touch(world, "person.exchanged", persons=[person])
    person.aboard = False
    person.where = "shore"
    person.port = port.id
    person.ashore_at = "quay"
    person.occupied_until = None
    person.occupied_with = ""
    person.pending = None
    person.cartel = ""
    release(world, person, f"exchanged at {port.name}")
    CM.note(world, person, "exchanged", f"exchanged as a prisoner of war, landed at {port.name}")
    text = f"{person.name}, {was}, is exchanged and landed at {port.name}, a prisoner no more"
    world.record(
        Severity.NOTABLE,
        "prize.exchanged",
        f"{text}.",
        data={"person": person.name, "port": port.id, "place": "shore"},
    )
    return text, {"person": person.name, "port": port.id}


def _port_words_of(world: Any, person: Any) -> str:
    ports = getattr(getattr(world, "ports", None), "ports", {}) or {}
    p = ports.get(str(getattr(person, "port", "") or ""))
    return str(getattr(p, "name", None) or "a port")


def _doubt_exchanged(world: Any, m: re.Match[str]) -> str | None:
    """An exchange within a day of his landing wants its time (the cartel's passage, the
    agent's list, the commissioners' letters)."""
    from freesail.world.captive import captive_of

    name = " ".join(str(m.group("name") or m.group("bare") or "").split()).strip('"')
    rec = captive_of(world)
    if rec is None or str(rec.get("person", "")).lower() != name.lower():
        return None
    landed = rec.get("landed_at")
    if landed is None:
        return f"{name} is held aboard still, not landed: an exchange is made ashore, by the agents"
    ago = int(world.clock.tick) - int(landed)
    if ago < 86400:
        return (
            f"{name} was landed {ago // 3600} hours ago: an exchange takes its time (the agents' "
            "lists, the commissioners' letters, the cartel's passage)"
        )
    return None


def _doubt_cartel(world: Any, body: str) -> str | None:
    from freesail.world.captive import cartel_doubt

    port, _persons, _holder, _who = _cartel_parts(world, body)
    return cartel_doubt(world, port)


def _doubt_parole(world: Any, body: str) -> str | None:
    """A parole set by the director for a captive nobody asked is a mind's word and never
    doubted; one set where the captor's captain has asked and waits is doubted: the answer
    is the captive's to give."""
    from freesail.world.captive import _captives_aboard, _prisoners, read_parole_form

    target, rest = _aboard_target(world, body)
    name, _given = read_parole_form(_thing_words(rest)) or ("", True)
    pris = _prisoners(target)
    for p in _captives_aboard(target):
        if (
            p.name.lower() == name.lower()
            and pris is not None
            and pris.parole.get(p.name) == "asked"
        ):
            return (
                f"the captain has asked {p.name} his parole and waits his answer: it is his to give"
            )
    return None


def doubt(world: Any, order: WorldOrder) -> str | None:
    """Why the order is one the simulation could not have produced on its own from where
    it is, in words, or None when it is a plausible cause. Never a refusal: the channel
    says the reason and the director decides (decision 50). The checks, by channel:
    `ship:` a new sail inside the player's horizon in clear weather by day, or on the
    land; `mark:` a mark inside the horizon by day; `weather:` a low deeper than the
    season's floor, a near deep low out of a steady glass, a waypoint faster than the
    season's lows move or deeper than its floor; `message: by a cutter from <port>` beyond
    the letter's reach; `port: price of` beyond the market's ordinary swing; `aboard:` a
    thing with no cause (the table's `plausible_when`); `person:` a person moved where no
    boat could carry him (package 52); `ship "X": order ...` (the hand, package 62) an
    anchor let go too deep for her cables, plain sail in a gale, a chase by a merchantman,
    an Indiaman, a fisherman or a packet. The rest (`ship "X": intent`, a person made or named,
    `say as`, `captain:`, `seat:`, `unseat:`, a letter left at a port, a port closed or
    opened) are never doubted: a mind changed, a person's errand, a man's words and the
    owner's grant want no cause of the sea's."""
    # the check is the form's, and the hull is the one the order was resolved to (package
    # 115, part C): `aboard the Amazon: ...` is doubted as `aboard: ...` is, whatever hull
    # is named at its head
    j = judged(world, order)
    if j is None:
        return None  # an order the channel cannot perform is its own refusal, not a doubt
    check = _DOUBTS.get(j.form.key)
    if check is None:
        return None
    try:
        return check(world, order.text, j)
    except WorldOrderError:
        return None  # a malformed order is the channel's own refusal, not a doubt


def _doubt_court(world: Any, body: str, j: Judged) -> str | None:
    from freesail.world.court import court_doubt

    return court_doubt(world, body)


def _doubt_command(world: Any, body: str, j: Judged) -> str | None:
    from freesail.world.court import command_doubt

    return command_doubt(world, body)


# The doubt's check by the form's handle (`WORLD_ORDER_FORMS`); a form with none is never
# doubted (a mind changed, a person's errand, a man's words, the owner's grant).
_DOUBTS: dict[str, Any] = {
    "ship.new": lambda w, body, j: _doubt_ship(w, body),
    "ship.hand": lambda w, body, j: _doubt_ship(w, body),
    "ship.prize": lambda w, body, j: _doubt_ship(w, body),
    "ship.struck": lambda w, body, j: _doubt_ship(w, body),
    "mark": lambda w, body, j: _doubt_mark(w, body),
    "weather.low": lambda w, body, j: _doubt_weather(w, body),
    "weather.high": lambda w, body, j: _doubt_weather(w, body),
    "weather.waypoint": lambda w, body, j: _doubt_weather(w, body),
    "message.at": lambda w, body, j: _doubt_message(w, body),
    "message.by": lambda w, body, j: _doubt_message(w, body),
    "port": lambda w, body, j: _doubt_port(w, body),
    "port.court": lambda w, body, j: _doubt_port(w, body),
    "prize.cartel": lambda w, body, j: _doubt_cartel(w, body),
    "court.sits": _doubt_court,
    "court.read": _doubt_court,
    "court.verdict": _doubt_court,
    "command.new": _doubt_command,
    # aboard: on the hull the order was resolved to, by her own names
    "aboard.found": lambda w, body, j: _doubt_aboard(j.target, j.body),
    "prize.parole": lambda w, body, j: _doubt_parole(w, body),
    "aboard.thing": lambda w, body, j: _doubt_aboard_new(j.target, j.body),
    "aboard.letter": lambda w, body, j: _doubt_aboard_new(j.target, j.body),
    "aboard.removed": lambda w, body, j: _doubt_aboard_new(j.target, j.body),
    "aboard.paid_in": lambda w, body, j: _doubt_aboard_new(j.target, j.body),
    "aboard.paid_out": lambda w, body, j: _doubt_aboard_new(j.target, j.body),
    "aboard.freight": lambda w, body, j: _doubt_aboard_new(j.target, j.body),
    "aboard.debt": lambda w, body, j: _doubt_aboard_new(j.target, j.body),
    "person.named": lambda w, body, j: _doubt_person(w, body),
    "person.make": lambda w, body, j: _doubt_person(w, body),
    "person.move": lambda w, body, j: _doubt_person(w, body),
    "person.exchanged": lambda w, body, j: _doubt_person(w, body),
}


def _horizon(world: Any) -> tuple[float | None, bool]:
    """(the lookout's reach in miles now, whether it is clear daylight): the horizon the
    masthead gives a sail, cut to the visibility (`sight.reach_nm`); None without a chart or a
    position."""
    lookout = getattr(world, "lookout", None)
    pos = getattr(world, "position", None)
    if lookout is None or pos is None:
        return None, False
    from freesail.world.sight import reach_nm

    daylight = str(getattr(world, "daylight", ""))
    conditions = getattr(world, "conditions", None)
    vis = conditions.visibility_nm if conditions is not None else math.inf
    reach = reach_nm(lookout.height_of_eye_m, SAIL_HEIGHT_M, vis, daylight)
    return reach, daylight == "day" and vis >= CLEAR_NM


def _doubt_ship(world: Any, body: str) -> str | None:
    from freesail.world.geo import bearing_and_distance
    from freesail.world.ships import place_position

    tm = _SHIP_TAKEN.match(body)
    if tm is not None:
        return _doubt_taken(world, tm)
    g = _SHIP_GOAL.match(body)
    hm = _HAND_TAIL.match(g.group("goal")) if g is not None else None
    if g is not None and hm is not None:
        return _doubt_hand(world, g.group("name"), hm.group("words"))
    m = _SHIP_NEW.match(body)
    if m is None:
        return None  # a goal or an intent changed: a mind changed wants no cause
    found = place_position(world, m.group("where"))
    if found is None:
        return None
    pos = found[0]
    # a place on the land is refused with the form, the nearest water named (package 68):
    # no reason puts a hull ashore (the cold review's E2 F15)
    reach, clear = _horizon(world)
    here = getattr(world, "position", None)
    if reach is None or here is None or not clear:
        return None
    nm = bearing_and_distance(here, pos)[1] / units.NAUTICAL_MILE
    if nm <= reach:
        return (
            f"a sail put on the sea {nm:.1f} miles off is inside the lookout's horizon "
            f"({reach:.0f} miles in this visibility, by day): she would have been seen coming "
            "up over it, and appears from nothing"
        )
    return None


# The hand's doubt (package 62; the lead's reading: a captain's order is always a plausible
# cause, so the doubt bites only where the order itself is implausible for her). An anchor
# let go deeper than this many fathoms by the chart (judgement: a bower's cable of a hundred
# to a hundred and twenty fathoms wants a scope of three or four, and the period's roads lie
# in five to twenty; beyond thirty no master lets go); plain sail made in a wind at her over
# this many knots (force 8, a gale, the top of force 7 being 33); a chase given by a master
# whose doctrine is these roles', who runs from a stranger or keeps his course: the
# Indiaman's among them (package 75, SW-4's words step: her book is the merchant's but for
# the figures of the fight, hauling off from a hostile stranger and giving chase to nobody),
# the revenue cutter's not (an armed vessel of the Crown, whose book chases: the lead's ruling
# at SW-4's merge).
HAND_ANCHOR_FATHOMS = 30.0
HAND_GALE_KN = 34.0
HAND_PEACEFUL_ROLES = ("merchant", "fisherman", "packet", "indiaman")
# the doctrine's name in the doubt's words, where the role's own word is not the period's
_HAND_ROLE_WORDS = {"indiaman": "Indiaman"}
_HAND_ANCHOR = re.compile(
    r"^(?:come to (?:an |the )?anchor|let go the (?:best |small |sheet )?(?:bower|anchor)|anchor)"
    r"\b",
    re.I,
)
_HAND_SAIL = re.compile(
    r"^(?:make (?:all )?sail|set (?:all )?(?:plain )?sail|set all plain sail|set the "
    r"(?:royals|topgallants|topgallant sails|studdingsails))\b",
    re.I,
)
_HAND_CHASE = re.compile(r"^(?:give chase|chase\b|stand after)", re.I)


def _doubt_hand(world: Any, name: str, words: str) -> str | None:
    """Why the order given through her captain is implausible for her, or None (package
    62): an anchor let go too deep for her cables, plain sail in a gale, a chase by a
    merchantman, an Indiaman, a fisherman or a packet. A captain's order is a plausible
    cause, so the rest are never doubted."""
    vessel = world.vessels.find(name)
    if vessel is None or vessel.done:
        return None
    low = " ".join(str(words).lower().split()).rstrip(".")
    if _HAND_ANCHOR.match(low):
        chart = getattr(world, "chart", None)
        depth = None
        if chart is not None and chart.contains(vessel.position):
            depth = chart.depth_at(vessel.position)
        fathoms = None if depth is None else float(depth) / units.FATHOM
        if fathoms is not None and fathoms > HAND_ANCHOR_FATHOMS:
            return (
                f"{vessel.name} lies in {fathoms:.0f} fathoms by the chart, deeper than any "
                f"scope of her cables would hold in (no master lets go beyond "
                f"{HAND_ANCHOR_FATHOMS:.0f})"
            )
        return None
    if _HAND_SAIL.match(low):
        kn = units.ms_to_knots(float(vessel._wind_at(world)[1]))
        if kn > HAND_GALE_KN:
            return (
                f"the wind at {vessel.name} is {kn:.0f} knots, a gale: no master makes plain "
                "sail in it"
            )
        return None
    if _HAND_CHASE.match(low):
        crew = getattr(vessel, "crew", None)
        if crew is not None and crew.shape == "full":
            role = str(getattr(crew.captain, "role", "") or "")
        else:
            role = str(getattr(vessel.brain, "role", "") or "")
        if role in HAND_PEACEFUL_ROLES:
            return (
                f"{vessel.name}'s master sails by the {_HAND_ROLE_WORDS.get(role, role)}'s "
                "doctrine: he runs from a stranger or keeps his course, and gives chase to nobody"
            )
    return None


def _doubt_mark(world: Any, body: str) -> str | None:
    from freesail.world.geo import bearing_and_distance
    from freesail.world.ships import place_position

    m = _MARK.match(body)
    if m is None:
        return None
    found = place_position(world, m.group("where"))
    reach, clear = _horizon(world)
    here = getattr(world, "position", None)
    if found is None or reach is None or here is None or not clear:
        return None
    nm = bearing_and_distance(here, found[0])[1] / units.NAUTICAL_MILE
    if nm <= reach:
        return (
            f"a mark put {nm:.1f} miles off is inside the lookout's horizon ({reach:.0f} "
            "miles in this visibility, by day): it would have been in sight already"
        )
    return None


def _month_table(world: Any) -> Any:
    """The climatology's table for the month and the box she is in (the Channel's where
    the world keeps none), for the season's bounds."""
    from freesail.world.weather import load_climatology

    systems = getattr(world, "systems", None)
    try:
        if systems is not None and getattr(systems, "climatology", None) is not None:
            return systems._table(world.clock.ship_time)
        clim = load_climatology()
        origin = getattr(world, "origin", None)
        box = (
            clim.box_at(origin.lat_deg, origin.lon_deg) if origin is not None else clim.default_box
        )
        return box.month(world.clock.ship_time.month)
    except Exception:  # noqa: BLE001  (no table: no bound to doubt by)
        return None


def _glass_steady(world: Any) -> bool:
    """Whether the glass has not been falling: no glass, no tendency yet, or its words
    steady or rising."""
    glass = getattr(world, "glass", None)
    tendency = glass.tendency() if glass is not None else None
    if not tendency:
        return True
    words = str(tendency.get("words", "")).lower()
    return not words.startswith("falling")


# A high is doubted like a low (package 58a; the cold review of 2026-10-22, R-39: highs had
# no doubt, and two appended highs on the season's own gave 1041 hPa off Brest in June):
# above the season's ceiling, the month's background with its strongest high's anomaly
# and this margin over (judgement: the spread of a season's highs about its table), or a
# strong one put near her out of a glass that has not been rising. The margin lives with
# the weather since package 72's seasonal bound uses the same ceiling.
from freesail.world.weather import HIGH_CEILING_MARGIN_HPA  # noqa: E402


def _high_ceiling(table: Any) -> float:
    return float(table.background_hpa) + float(table.high_anomaly_hpa[1]) + HIGH_CEILING_MARGIN_HPA


def _glass_rising(world: Any) -> bool:
    """Whether the glass has been rising (its tendency's words); False with no glass."""
    glass = getattr(world, "glass", None)
    tendency = glass.tendency() if glass is not None else None
    if not tendency:
        return False
    return str(tendency.get("words", "")).lower().startswith("rising")


def _doubt_high(world: Any, m: re.Match[str], table: Any, systems: Any) -> str | None:
    hpa = _figure(m.group("hpa"))
    if table is not None and hpa > _high_ceiling(table):
        return (
            f"a high of {hpa:g} hPa is above the season's ceiling for these waters "
            f"({_high_ceiling(table):g} hPa in {table.name})"
        )
    if systems is not None:
        x, y = _figure(m.group("x")), _figure(m.group("y"))
        near = math.hypot(x - world.ship_x_km, y - world.ship_y_km)
        background = float(systems.background_hpa)
        if near <= LOW_NEAR_KM and hpa - background >= LOW_DEEP_HPA and not _glass_rising(world):
            return (
                f"a high {hpa - background:.0f} hPa strong put {near:.0f} km from the ship "
                "out of a glass that has not been rising: the glass would have been rising "
                "for a day before such a centre came so near"
            )
    return None


def _doubt_weather(world: Any, body: str) -> str | None:
    systems = getattr(world, "systems", None)
    table = _month_table(world)
    m = _SYSTEM.match(body)
    if m is not None and m.group("kind").lower() == "high":
        return _doubt_high(world, m, table, systems)
    if m is not None and m.group("kind").lower() == "low":
        hpa = _figure(m.group("hpa"))
        if table is not None and hpa < table.central_hpa[2]:
            return (
                f"a low of {hpa:g} hPa is deeper than the season's floor for these waters "
                f"({table.central_hpa[2]:g} hPa in {table.name})"
            )
        if systems is not None:
            x, y = _figure(m.group("x")), _figure(m.group("y"))
            near = math.hypot(x - world.ship_x_km, y - world.ship_y_km)
            background = float(systems.background_hpa)
            if near <= LOW_NEAR_KM and background - hpa >= LOW_DEEP_HPA and _glass_steady(world):
                return (
                    f"a low {background - hpa:.0f} hPa deep put {near:.0f} km from the ship "
                    "out of a steady glass: the glass would have been falling for a day before "
                    "such a centre came so near"
                )
        return None
    m = _WAYPOINT.match(body)
    if m is not None and systems is not None:
        system = systems.find(m.group("name"))
        if system is None or not system.track or table is None:
            return None
        last = system.track[-1]
        at = _time(m.group("at"))
        from_at, from_x, from_y = last.at, last.x_km, last.y_km
        now = getattr(systems, "now", None)
        if now is not None and last.at < now:
            # a track already ended: the waypoint is reached from where the system stands
            # now, an hour after the order at the soonest (package 58a)
            from freesail.world.weather import APPEND_RAMP_S

            from_at, from_x, from_y = now, system.x_km, system.y_km
            at = max(at, now + timedelta(seconds=APPEND_RAMP_S))
        hours = (at - from_at).total_seconds() / 3600.0
        if hours <= 0:
            return None
        km = math.hypot(_figure(m.group("x")) - from_x, _figure(m.group("y")) - from_y)
        fastest = table.speed_kn[1] * 1.852 * 1.5  # the season's fastest low, with a half over
        if km / hours > fastest:
            return (
                f"the waypoint moves {system.name} at {km / hours:.0f} km an hour, faster than "
                f"the season's lows move ({table.speed_kn[1]:g} knots at the most in {table.name})"
            )
        if system.kind == "low" and _figure(m.group("hpa")) < table.central_hpa[2]:
            return (
                f"the waypoint deepens {system.name} to {_figure(m.group('hpa')):g} hPa, below "
                f"the season's floor ({table.central_hpa[2]:g} hPa in {table.name})"
            )
        if system.kind == "high" and _figure(m.group("hpa")) > _high_ceiling(table):
            return (
                f"the waypoint builds {system.name} to {_figure(m.group('hpa')):g} hPa, above "
                f"the season's ceiling ({_high_ceiling(table):g} hPa in {table.name})"
            )
    return None


def _doubt_message(world: Any, body: str) -> str | None:
    from freesail.world.geo import bearing_and_distance

    m = _MESSAGE_BY.match(body)
    ports = getattr(world, "dealings", None)
    here = getattr(world, "position", None)
    if m is None or ports is None or here is None:
        return None
    port = ports.find(m.group("port"))
    if port is None:
        return None
    nm = bearing_and_distance(here, port.shore.position)[1] / units.NAUTICAL_MILE
    if nm > LETTER_REACH_NM:
        return (
            f"a cutter sent from {port.name} with a letter for a ship {nm:.0f} miles off: the "
            f"port could not know where to find her beyond {LETTER_REACH_NM:g} miles"
        )
    return None


def _court_word(world: Any, port: Any, what: str, rest: str) -> tuple[str, dict[str, Any]]:
    """`port <id>: the court condemns | restores the <prize>`: the sentence on a prize lying
    at the port (a hull of the sea in her road, or a far record at her goal), performed by the
    director's word."""
    from freesail.world import prize_court as PC
    from freesail.world import prizes as P
    from freesail.world.hulls import world_of

    root = world_of(world)
    prize = _prize_named(root, rest)
    if prize is None:
        raise WorldOrderError(f"No prize named {rest!r} is on the sea.")
    if not P.is_prize(prize) and not (P.record_of(prize) or {}).get("recaptor"):
        raise WorldOrderError(f"The {prize.name} is no prize; the court has nothing to sentence.")
    override = "condemned" if what.endswith("condemns") else "restored"
    # the sentence is done to the prize herself, and to her captor's prize money
    record = P.record_of(prize) or {}
    _touch(
        world,
        "port.court",
        ships=[str(prize.id), str(record.get("captor") or "")],
        stance=what,
        # restored, she is her old nation's again, her captain commanding her: where that
        # nation is an enemy's she is an enemy put back on the sea, and is weighed as one
        # made, struck or taken is (the lead's list of 2026-11-16)
        enemy=_enemy_words(
            world,
            str(getattr(prize, "description", "") or getattr(prize, "what", "") or ""),
            str(record.get("nation_was") or ""),
        )
        if override == "restored"
        else None,
    )
    account = PC.sentence(root, prize, port, override=override, by="the director")
    said = "condemns" if override == "condemned" else "restores"
    words = f"{PC.court_name(port, False)} {said} the {prize.name}"
    return words, {
        "port": port.id,
        "prize": str(prize.id),
        "sentence": override,
        "account": account,
    }


def _prize_named(root: Any, words: str) -> Any:
    from freesail.world import prizes as P

    sea = getattr(root, "vessels", None)
    key = " ".join(str(words).lower().split()).removeprefix("the ").strip('"')
    if sea is None:
        return None
    for v in list(sea.vessels):
        if v.done or not P.record_of(v):
            continue
        if (
            v.id.lower() == key
            or v.name.lower() == key
            or v.name.lower().removeprefix("the ") == key
        ):
            return v
    return None


def _doubt_court_word(world: Any, body: str) -> str | None:
    """Doubted where the rule gives otherwise: the court's own sentence against the word."""
    from freesail.world import prize_court as PC
    from freesail.world import prizes as P
    from freesail.world.hulls import world_of

    m = _PORT.match(body)
    ports = getattr(world, "dealings", None)
    if m is None or ports is None:
        return None
    port = ports.find(m.group("port").strip('"'))
    root = world_of(world)
    prize = _prize_named(root, m.group("rest").strip())
    if port is None or prize is None:
        return None
    rule, why = PC.verdict(root, prize, dict(P.record_of(prize) or {}), port)
    want = "condemned" if m.group("what").lower().endswith("condemns") else "restored"
    if rule != want:
        return f"the court's rule gives {rule} ({why}); the word gives {want}"
    return None


def _doubt_port(world: Any, body: str) -> str | None:
    m = _PORT.match(body)
    ports = getattr(world, "dealings", None)
    if m is not None and m.group("what").lower().startswith("the court"):
        return _doubt_court_word(world, body)
    if m is None or ports is None or m.group("what").lower() != "price of":
        return None
    port = ports.find(m.group("port").strip('"'))
    pm = re.match(r"^(?P<good>.+?)\s+(?P<pounds>[\d.]+)$", m.group("rest").strip())
    if port is None or pm is None:
        return None
    good = port.market.find(pm.group("good"))
    if good is None or not good.price:
        return None
    swing = abs(_figure(pm.group("pounds")) - float(good.price)) / float(good.price)
    if swing > PRICE_SWING:
        return (
            f"the price of {good.good} at {port.name} moved by {swing:.0%} in a word, where a "
            f"market moves by a few parts in ten; it stood at £{good.price:g} a ton"
        )
    return None


def _doubt_person(world: Any, body: str) -> str | None:
    """A person moved where no boat could carry him (package 52): coming aboard from a port
    she is beyond a boat's reach of, going ashore with no port within it, leaving the ship
    at a port beyond it. A person made from words, and a word said, are never doubted: a
    supernumerary the story names, and a man's words, want no cause of the sea's."""
    from freesail.world.places import place_words

    ex = _EXCHANGED.match(body)
    if ex is not None:
        return _doubt_exchanged(world, ex)
    m = _MOVE.match(body)
    if m is None:
        return None
    name = " ".join(str(m.group("name") or m.group("bare") or "").split()).strip('"')
    person = _person_anywhere(world, name)
    ports = getattr(world, "dealings", None)
    if person is None or ports is None or getattr(world, "position", None) is None:
        return None
    move = " ".join(m.group("move").lower().split())
    if move.startswith("goes aboard"):
        # package 82: a person put aboard another ship by his ship's boat, doubted where the
        # two lie beyond a boat's pull of each other (`movement.BOAT_BETWEEN_NM`)
        from freesail.world.geo import bearing_and_distance
        from freesail.world.movement import BOAT_BETWEEN_NM, hull_name, hull_of

        try:
            target = hull_named(world, m.group("to") or "", make=False)
        except WorldOrderError:
            # a ship with no hull yet: her far body's place
            vessels = getattr(world, "vessels", None)
            target = vessels.find((m.group("to") or "").strip('"')) if vessels else None
            if target is None or target.done:
                return None
        here = hull_of(world, getattr(person, "hull", None))
        if target is world or here is None or getattr(target, "position", None) is None:
            return None
        if here.position is None or target is here:
            return None
        nm = bearing_and_distance(here.position, target.position)[1] / units.NAUTICAL_MILE
        if nm > BOAT_BETWEEN_NM:
            return (
                f"the {hull_name(target)} is {nm:.1f} miles from the {hull_name(here)}: a boat "
                f"is not sent so far between two ships ({BOAT_BETWEEN_NM:g} mile at the most)"
            )
        return None
    if move.startswith("comes aboard"):
        if person.aboard:
            return None
        port = ports.ports.get(person.port) if person.port else None
        miles = _port_miles(world, port)
        if port is not None and miles is not None and miles > BOAT_REACH_NM:
            return (
                f"{person.name} is {place_words(person.where)} at {port.name}, and she is "
                f"{miles:.0f} miles from it: no boat brings a man off so far "
                f"({BOAT_REACH_NM:g} miles at the most)"
            )
        return None
    if move.startswith("goes ashore"):
        near = ports.nearest()
        if near is not None and near[1] > BOAT_REACH_NM:
            return (
                f"the nearest port, {near[0].name}, is {near[1]:.0f} miles off: no boat puts a "
                f"man ashore so far ({BOAT_REACH_NM:g} miles at the most)"
            )
        return None
    port = ports.find(m.group("port") or "")
    miles = _port_miles(world, port)
    if port is not None and miles is not None and miles > BOAT_REACH_NM:
        return (
            f"she is {miles:.0f} miles from {port.name}: no boat puts a man ashore there from "
            f"so far ({BOAT_REACH_NM:g} miles at the most)"
        )
    return None


def _doubt_aboard(world: Any, body: str) -> str | None:
    """The doubt of a thing found aboard (the table's `plausible_when`): every condition it
    names must hold, else the thing's own `doubt` words."""
    found = _aboard_match(world, body)
    if found is None:
        return None
    thing, target = found
    when = dict(thing.get("plausible_when") or {})
    why = _fill(
        str(thing.get("doubt") or "the thing has no cause in the ship's state"),
        thing,
        _target_words(world, thing, target),
    )
    for key, value in when.items():
        if not _PLAUSIBLE[key](world, target, value):
            return why
    return None


def _mean_wind_kn(world: Any) -> float | None:
    record = getattr(world, "wind_record", None)
    mean = record.mean_speed() if record is not None else None
    return units.ms_to_knots(mean) if mean is not None else None


def _plausible_strained(world: Any, target: str | None, value: Any) -> bool:
    """A strain line of the part's (or any above the figure) in the last watch, a fresh
    mean wind, or the part above the figure now."""
    bar = float(value)
    since = world.clock.tick - STRAINED_LOOKBACK_S
    for e in reversed(world.log.all()):
        if e.tick < since:
            break
        if e.kind.startswith("strain.") and (
            e.data.get("part") == target or float(e.data.get("ratio", 0.0) or 0.0) >= bar
        ):
            return True
    mean = _mean_wind_kn(world)
    if mean is not None and mean >= STRAINED_WIND_KN:
        return True
    parts = getattr(getattr(world, "ship", None), "parts", None) or {}
    part = parts.get(target) if target is not None else None
    return part is not None and float(getattr(part, "strain_ratio", 0.0)) >= bar


def _plausible_sea_above(world: Any, target: str | None, value: Any) -> bool:
    """The sea beyond the words named: she has been working."""
    sea = getattr(world, "sea", None)
    words = str(getattr(sea, "words", "") or "").lower() if sea is not None else ""
    calm = [str(w).lower() for w in (value or [])]
    return sea is not None and not any(words == c or words.startswith(c) for c in calm)


def _plausible_days_out(world: Any, target: str | None, value: Any) -> bool:
    """So many days of the ship's time since the voyage began."""
    return world.clock.tick / 86400.0 >= float(value)


def _plausible_days_since_watered(world: Any, target: str | None, value: Any) -> bool:
    """So many days since she last took in water (the voyage's start, if she has not)."""
    watered = int(getattr(getattr(world, "stores", None), "watered_tick", 0) or 0)
    return (world.clock.tick - watered) / 86400.0 >= float(value)


def _plausible_wind_above(world: Any, target: str | None, value: Any) -> bool:
    """The mean wind at or above so many knots."""
    mean = _mean_wind_kn(world)
    return mean is not None and mean >= float(value)


def _plausible_at_anchor(world: Any, target: str | None, value: Any) -> bool:
    """She lies at anchor (an anchor down), or with `false` she does not."""
    from freesail.ship.parts import ground_tackle

    tackle = ground_tackle(getattr(world, "ship", None))
    down = any(a.down for a in getattr(tackle, "anchors", None) or ())
    return down == bool(value)


def _plausible_leaking(world: Any, target: str | None, value: Any) -> bool:
    """She is making water from a grounding or a started seam (the keeper's leaks of the
    ground's and a seam's kinds, package 73), or with `false` she is not."""
    water = getattr(world, "water", None)
    leaking = water is not None and any(lk.kind in ("the ground", "a seam") for lk in water.leaks())
    return leaking == bool(value)


def _plausible_pumps_idle(world: Any, target: str | None, value: Any) -> bool:
    """The ship's own pumps cannot do it (package 73): she has no pumps, or no company to
    man them, or they are manned and losing; with pumps and hands idle the well pumped out
    by a cause is doubted (the captain's `man the pumps` does it)."""
    water = getattr(world, "water", None)
    ship = getattr(world, "ship", None)
    if water is None or ship is None:
        return bool(value)
    pumps = water.pumps
    crew = (getattr(ship, "extra", None) or {}).get("crew")
    if not pumps.specs() or crew is None:
        return bool(value)
    if pumps.manned:
        st = water.state
        return bool(value) == bool(st is not None and st.gaining is False)
    return not bool(value)


def _plausible_well_above(world: Any, target: str | None, value: Any) -> bool:
    """More than so many metres of water in the well."""
    hull = getattr(getattr(world, "ship", None), "hull", None)
    return hull is not None and float(hull.water_in_well_m) > float(value)


def _plausible_under_fire(world: Any, target: str | None, value: Any) -> bool:
    """She has been fired on within the last ten minutes (`combat.hits.Damage`)."""
    from freesail.combat.hits import damage_of
    from freesail.combat.morale import UNDER_FIRE_S

    keeper = damage_of(world.ship)
    tick = int(world.clock.tick)
    recent = keeper is not None and any(tick - t <= UNDER_FIRE_S for t in keeper.struck_by.values())
    return recent == bool(value)


def _plausible_at_quarters(world: Any, target: str | None, value: Any) -> bool:
    quarters = (getattr(world.ship, "extra", None) or {}).get("quarters")
    at = bool(quarters is not None and getattr(quarters, "at_quarters", False))
    return at == bool(value)


_PLAUSIBLE: dict[str, Any] = {
    "under_fire": _plausible_under_fire,
    "at_quarters": _plausible_at_quarters,
    "strained": _plausible_strained,
    "sea_above": _plausible_sea_above,
    "days_out": _plausible_days_out,
    "days_since_watered": _plausible_days_since_watered,
    "wind_above": _plausible_wind_above,
    "at_anchor": _plausible_at_anchor,
    "leaking": _plausible_leaking,
    "well_above": _plausible_well_above,
    "pumps_cannot": _plausible_pumps_idle,  # package 73
}


# ---------------------------------------------------------------------------
# The one table of the world-order forms (package 58a; package 115, part C)
# ---------------------------------------------------------------------------

# Every form the channel performs, in the grammar's order (`freesail.world.orders`).
WORLD_ORDER_FORMS: tuple[Form, ...] = (
    Form(
        "weather.low",
        "weather",
        'weather: low "<name>" radius <km> km [fronts <warm°> <cold°>] at <time> <x_km> '
        "<y_km> <hPa>",
        ('weather: low "the low" radius 450 km fronts 140 300 at 1805-06-13T04:00 -300 500 990',),
        "a low appended to the systems, its centre km east and north of the start, at a time "
        "of its track; it grows from nothing at the order's tick to its figure (an hour at "
        "the least, else by its first point's time); a low deeper than the season's floor, or "
        "a deep one near her out of a steady glass, is doubted",
    ),
    Form(
        "weather.high",
        "weather",
        'weather: high "<name>" radius <km> km at <time> <x_km> <y_km> <hPa>',
        ('weather: high "the ridge" radius 900 km at 1805-06-13T04:00 300 -500 1024',),
        "a high, the same; one above the season's ceiling, or a strong one near her out of a "
        "glass that has not been rising, is doubted",
    ),
    Form(
        "weather.waypoint",
        "weather",
        'weather: waypoint for "<name>" at <time> <x_km> <y_km> <hPa>',
        ('weather: waypoint for "the low" at 1805-06-13T16:00 -100 400 988',),
        "a waypoint after the last of a system's track; from a track already ended the "
        "system goes from where it is now, reaching the waypoint an hour after the order at "
        "the soonest; faster than the season's lows move, or deeper than its floor, doubted",
    ),
    Form(
        "ship.new",
        "ship",
        'ship: <a description> "<name>" of <nation> at <place or position>, <goal>[, no '
        "colours][, at anchor | , intent: <words>]",
        (
            'ship: a brig-sloop "Harpy" of France at 48 44 N 5 20 W, bound for the Start, no '
            "colours, intent: run home to Brest",
            'ship: a merchant brig "Two Brothers" of Britain at 49 50 N 5 30 W, trading '
            "Falmouth to the Lizard",
            'ship: a frigate "Medusa" of Britain at 49 55 N 4 35 W, bound for Plymouth, '
            "intent: keep the station off the Deadman within 8 miles",
        ),
        "a ship put on the sea: the description a kind the ships know ('a brig-sloop', 'a "
        "French lugger', 'a small fishing lugger'), the goal 'bound for <place>', 'trading A "
        "to B', 'patrolling off <place> within <n> miles', 'running home to <place>'; on the "
        "land refused with the nearest water named; inside her horizon by day, doubted",
    ),
    Form(
        "ship.intent",
        "ship",
        'ship "<name>": intent <words>',
        ('ship "Harpy": intent keep the station off Ushant within 15 miles',),
        "her captain's intent given or changed: a mind changed wants no cause; words no "
        "intent's form reads are her free intent, the goal told to a model at her captain's "
        "station, which her rules-based captain does not sail by: he lies her to, her "
        "service's doctrine kept; the player's own ship named so, it is her rules-based "
        "captain's, as 'captain: intent' is",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "ship.goal",
        "ship",
        'ship "<name>": <goal>',
        ('ship "Harpy": running home to Brest',),
        "the goal of a ship on the sea changed ('bound for <place>', 'trading A to B', "
        "'patrolling off <place> within <n> miles', 'running home to <place>'): her plan "
        "laid anew from where she is; a mind changed wants no cause",
        reach=(PLAYERS_SHIP, ANOTHER_SHIP),
    ),
    Form(
        "ship.hand",
        "ship",
        'ship "<name>": order <an order of her own grammar>[ for a watch | for two glasses | '
        "for an hour | until <a sail within hail | a sail in sight | a landfall | hove to | at "
        "anchor>]",
        (
            'ship "Harpy": order heave to',
            'ship "Harpy": order give chase until a sail within hail',
            'ship "Harpy": order carry on',
            # the starter briefs' own (`data/director/briefs/*.yaml`, drawn from here)
            'ship "Harpy": order give chase',
            'ship "Harpy": order haul off',
            'ship "Medusa": order give chase',
            'ship "Medusa": order give chase until a sail within hail',
            'ship "Medusa": order heave to',
            'ship "Medusa": order fill away',
            'ship "Lark": order shape a course for Falmouth',
            'ship "Nancy": order heave to',
            # package 71: the colours, the signals and the hail by her own grammar
            'ship "Harpy": order hoist false colours',
            'ship "Harpy": order hoist the colours',
            'ship "Medusa": order make the signal to tack in succession',
            'ship "Medusa": order make the signal enemy in sight bearing SW',
            'ship "Medusa": order answer the signal',
            'ship "Medusa": order hail her',
        ),
        "the hand: her captain's order as his own, held a glass or as named; refused where a "
        "model or the player holds her captain",
        reach=(ANOTHER_SHIP,),
    ),
    Form(
        "ship.crewed",
        "ship",
        'ship "<name>": crewed',
        ('ship "Harpy": crewed',),
        "a far ship within the player's range made a full ship, the cap allowing",
        reach=(ANOTHER_SHIP,),
    ),
    Form(
        "aboard.found",
        "aboard",
        "aboard: <a thing found aboard, in the table's words>",
        (
            "aboard: the fore topmast is found sprung",
            "aboard: a cask found stove",
            "aboard: a seam found working",
            "aboard: the water found foul",
            "aboard: the leak stopped",
            "aboard: the well pumped out",
            "aboard: No. 3 starboard gun found dismounted",
            "aboard: the cartridges found damp",
            # package 73: the people's health
            "aboard: a man taken ill",
            "aboard: the fever in the ship",
            "aboard: the first lieutenant is hurt",
            "aboard: the surgeon taken ill",
            "aboard the Harpy: a cask found stove",
        ),
        "a report of the ship's own people with what it does; with no cause (the table's "
        "conditions), doubted",
        reach=(
            PLAYERS_SHIP,
            PLAYERS_PERSON,
            ANOTHER_SHIP,
        ),
        harm=HARM_BY_THE_THING,
    ),
    Form(
        "aboard.thing",
        "aboard",
        "aboard: <a thing>, <where: a place aboard | ashore at <port>, at <place> | in the "
        "keeping of <person>>[, <a few words of it>]",
        (
            "aboard: a sealed packet, on the cabin table, from the Custom House",
            "aboard: a cask of brandy, in the hold",
            "aboard: a letter for the port admiral, on the cabin table",
            "aboard: the packet, in the keeping of Mr Veale",
            "aboard the Harpy: a cask of brandy, in the hold",
        ),
        "a thing made, or moved when it is known; never into a held person's keeping",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "aboard.letter",
        "aboard",
        'aboard: a letter from <whom> to <whom>, <where>[, sealed]: "<its words>"',
        (
            'aboard: a letter from the agent to the captain, on the cabin table, sealed: "Your '
            'cargo waits at the quay."',
            'aboard: a letter from Mr Veale to the first lieutenant, in the gunroom: "Ask for '
            'me at the Ship."',
        ),
        "a letter with its words, read by whoever has it in reach and breaks its seal; its "
        "words shown to its reader alone",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "aboard.removed",
        "aboard",
        "aboard: remove <a thing>",
        ("aboard: remove the sealed packet", "aboard: the packet removed"),
        "a thing taken out of the world, as if it had never been; never out of a held "
        "person's keeping, and doubted where it lies before a held person's eyes",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "aboard.paid_in",
        "aboard",
        "aboard: <a sum> paid into the purse by <person>[ for <what>]",
        ("aboard: twenty guineas paid into the purse by Mr Veale",),
        "a transaction with its cause, in the purse's ledger; from nobody, or from a payer "
        "out of a boat's reach, doubted",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "aboard.paid_out",
        "aboard",
        "aboard: <a sum> paid from the purse to <person>[ for <what>]",
        ("aboard: £6 paid from the purse to the pilot",),
        "the same, out of the purse; below nothing, no way",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "aboard.freight",
        "aboard",
        "aboard: <n> tons of <good> freighted by <person> at <place> for <port>",
        ("aboard: ten tons of wool freighted by Mr Veale at the quay for Falmouth",),
        "a freight in the hold's manifest; more than the hold has room for, no way",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "aboard.debt",
        "aboard",
        "aboard: a debt of <a sum> owed <to | by> <person>[ for <what>]",
        ("aboard: a debt of £30 owed to the chandler at Plymouth",),
        "a debt in the purse's books",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "message.at",
        "message",
        'message: at <port> from <whom>: "<words>"',
        ('message: at Brest from the agent: "The tin will fetch its price."',),
        "a letter left at a port, for the boat to bring off when she is there",
    ),
    Form(
        "message.by",
        "message",
        'message: by a cutter from <port> from <whom>: "<words>"',
        (
            'message: by a cutter from Plymouth from the port admiral: "Rejoin without delay."',
            'message: by a cutter from Falmouth from the agent to the Harpy: "Your cargo waits."',
        ),
        "a letter sent out to her by a cutter; from a port she is far from, doubted",
    ),
    Form(
        "port",
        "port",
        "port <id>: <closed to | open to> <nation>; port <id>: price of <good> <pounds>",
        ("port brest: closed to Britain", "port falmouth: price of tin 130"),
        "a port's stance or a price; a price moved beyond the market's swing, doubted",
    ),
    Form(
        "port.court",
        "port",
        "port <id>: the court condemns | restores the <prize>",
        ("port falmouth: the court condemns the Furet",),
        "the prize court's sentence on a prize lying at the port, by the director's word: "
        "condemned to her captors or restored to her owners, the account in the prize's "
        "record; refused for a ship that is no prize, doubted where the court's own rule "
        "gives otherwise",
        reach=(PLAYERS_SHIP, ANOTHER_SHIP),
    ),
    Form(
        "mark",
        "mark",
        "mark: <a description> at <place or position>",
        ("mark: a wreck, her masts showing at 49 58 N 5 16 W",),
        "a point of interest the lookout sees as a mark; inside her horizon by day, doubted",
    ),
    Form(
        "person.named",
        "person",
        'person: <role> "<name>" <aboard[ in the <place>] | ashore at <port>>',
        (
            'person: supercargo "Mr Pentreath" aboard in the cabin',
            'person: agent "Mr Fox" ashore at Brest',
        ),
        "a person named, by role",
        reach=(
            PLAYERS_SHIP,
            THE_WORLD,
        ),
    ),
    Form(
        "person.make",
        "person",
        'person: make "<name>", <who he is>, <where>, <a line of his history>',
        (
            'person: make "Mr Fox", a Guernsey pilot of sixty, ashore at Brest, who knew the '
            "captain's father",
            'person: make "Mr Gill", a merchant of forty, aboard the Harpy, in the cabin',
        ),
        "a person made from words, who stays in the world; aboard another ship, refused",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
            THE_WORLD,
        ),
    ),
    Form(
        "person.move",
        "person",
        'person: "<name>" <comes aboard[ the <ship>][ as <station>] | goes ashore | goes '
        "aboard the <ship> by the boat | leaves the ship at <port> | goes on deck | goes to "
        "the <place>>",
        (
            'person: "Mr Fox" comes aboard as master',
            'person: "Mr Fox" goes ashore',
            'person: "Mr Fox" leaves the ship at Falmouth',
            'person: "Mr Veale" goes aboard the Medusa by the boat',
            'person: "Mr Fox" goes on deck',
        ),
        "a person moved, or bound to a station; where no boat could carry him, doubted; a "
        "held station's person, refused; aboard another ship by his ship's boat, where she "
        "lies within a boat's pull, his station following him as a visitor's; about his own "
        "ship, to a place aboard, a minute on the way as one sent for",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "ship.orders_of",
        "ship",
        'ship "<name>": under the orders of <ship | the ship | nobody>',
        (
            'ship "Harpy": under the orders of the ship',
            'ship "Harpy": under the orders of the Medusa',
            'ship "Harpy": under the orders of nobody',
        ),
        "whose signals command her: "
        "the player's ship, another by her name, or nobody; a ship under orders answers "
        "and obeys that ship's signals and no other's",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "ship.regime",
        "ship",
        'ship "<name>": in ordinary at <port>; ship "<name>": commissioned for <intent> [at '
        "once | in <n> days]",
        (
            'ship "Harpy": in ordinary at Falmouth',
            'ship "Harpy": commissioned for cruise off the Lizard within 10 miles in 2 days',
        ),
        "the regimes: a hull laid up at a port's anchorage with no "
        "company and no intent, and a ship in ordinary commissioned for an intent, at once or "
        "after the regime's delay (two to five days when none is said); the business "
        "commissions a nation's ships in ordinary by its knobs when the blockade is off",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "squadron.new",
        "squadron",
        'squadron: "<name>" of <nation> under <ship | the ship> [with <ship>, <ship>], <goal>',
        (
            'squadron: "the inshore squadron" of Britain under the Medusa with the Nimble, keep '
            "the station off the Deadman within 8 miles",
        ),
        "a set made of ships on the sea: the commander, the members "
        "in their order of sailing, the goal his intent; a convoy when the members are "
        "merchantmen; the members keep their stations on him at far detail and by their "
        "books when crewed, and read his signals",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "squadron.act",
        "squadron",
        'squadron "<name>": <join <ship> | detach <ship> | detach <ship>, <ship> as the <name> '
        "division [under <ship>] | recall the <name> division | form the line ahead | form the "
        "line abreast | form the order of sailing [in N columns] | form close order | goal "
        "<words> | commander <ship> | rendezvous <place> | dissolve>",
        (
            'squadron "the Channel squadron": join the Harpy',
            'squadron "the Channel squadron": form the line abreast',
            'squadron "the Channel squadron": detach the Nimble as the inshore division',
            'squadron "the Channel squadron": recall the inshore division',
            'squadron "the Channel squadron": detach the Nimble',
            'squadron "the Channel squadron": goal keep the station off Ushant within 12 miles',
            'squadron "the Channel squadron": rendezvous the Lizard',
        ),
        "the set changed by the world: a ship joined or detached (she sails on her own), a "
        "division detached under a leader and recalled, the formation, the goal (every "
        "leader's intent), the commander, the rendezvous; dissolved, every ship her own",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "convoy",
        "convoy",
        "convoy: <n> merchantmen under <ship | a brig-sloop> from <port> for <port>",
        ("convoy: four merchantmen under a brig-sloop from Falmouth for Plymouth",),
        "a convoy the world's business draws now, lying in the first port bound for the second "
        "under an escort of the nation's kind; refused where the business is off",
    ),
    Form(
        "say",
        "say",
        "say as <person, station or trade>: <his words>",
        ('say as the cook: "Pease and pork, sir."', 'say as Mr Fox: "I knew your father, sir."'),
        "words in the mouth of a person nobody holds, heard where he is; as 'the captain of the "
        "<ship>' nobody holds, by the trumpet, heard aboard the ship that hailed her, within hail",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
            THE_WORLD,
        ),
    ),
    Form(
        "captain",
        "captain",
        "captain: intent <words>",
        ("captain: intent trade tin from Falmouth to Brest",),
        "the followed ship's rules-based captain given an intent: the followed ship is the "
        "player's own unless the drivers follow another, and he makes sail and steers her "
        "by it until the player's next order takes her back",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "seat",
        "seat",
        "seat: <the model's exact name> as captain of <ship> for <n> <samples | hours>",
        ("seat: <the model's exact name> as captain of <ship> for 20 samples",),
        "a model seated as the captain of another ship under the owner's grant; without "
        "its consent record, the grant or the budget, refused",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "seat.again",
        "seat",
        "seat again: <the seat's station | its ship>",
        ("seat again: <the seat's station>",),
        "a seat's session started again with no seat of the voyage counted and its budget "
        "counted on: for a seat held through a command-line agent whose session is gone (a "
        "game read from a save starts none), and for a seat that ended when its session "
        "dropped; within the owner's grant",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "follow",
        "follow",
        'follow "<ship>" | follow nobody',
        ('follow "the ship"',),
        "the drivers' centre moved to the ship named, the player's by her name or 'the "
        "ship', another's by her name (her hull made and woken under the cap); 'follow "
        "nobody' gives an observed world its view back; a driver's line, not a world order, "
        "costing no act; it moves the player's prompt, whose orders go to the ship followed",
        reach=(
            PLAYERS_PROMPT,
            THE_WORLD,
        ),
    ),
    Form(
        "unseat",
        "unseat",
        "unseat: <ship | the seat's station>, <the reason>",
        ("unseat: <ship>, <the reason>",),
        "the seat stood down; the reason is told to the station, which has its last word "
        "first where its door can give it one",
        reach=(
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    # package 74 (spec M7 §19; docs/design/Design-Prizes.md §3): the captive's channel
    Form(
        "prize.parole",
        "aboard",
        'aboard the <ship>: the parole of "<name>" given | refused',
        (
            "aboard the Medusa: the parole of Captain Bowen given",
            "aboard the Medusa: the parole of Captain Bowen refused",
        ),
        "a captive's parole set for a prisoner of rank aboard her whom nobody asks: given, "
        "the cabin and the gunroom are his and the quarterdeck by day, his sword returned; "
        "refused, the gunroom alone and a sentry at the door; doubted while her captain has "
        "asked and waits his answer (the answer is the captive's to give), refused for a "
        "person who is no prisoner of hers",
        reach=(
            PLAYERS_PERSON,
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "prize.cartel",
        "cartel",
        "cartel: a cartel from <port> for <persons>",
        (
            "cartel: a cartel from Brest for Captain Bowen",
            "cartel: a cartel from Brest for the prisoners of the Amazon",
        ),
        "a cartel (a merchant brig under a flag of truce, whom no captain fires on and the "
        "far captures pass by) put on the sea at the port's road for the persons named, who "
        "steers for the hull that holds them, takes them off by the boat within hail and "
        "lands them free at her port; refused for a person nobody holds prisoner, doubted "
        "beyond a day's sail of the port",
        reach=(
            PLAYERS_PERSON,
            PLAYERS_SHIP,
            ANOTHER_SHIP,
        ),
    ),
    # package 74, step 7: a ship made a prize or struck at a scenario's start (the director's
    # cause, doubted after the first minute)
    Form(
        "ship.prize",
        "ship",
        'ship "<name>": a prize of the <captor>',
        ('ship "Harpy": a prize of the Medusa',),
        "a ship on the sea made a prize of another's by the director's word: her captor's "
        "prize crew and prize master aboard her, her people prisoners, bound for his port; a "
        "scenario's start (doubted after the first minute: afterwards she strikes to the guns)",
        reach=(
            PLAYERS_SHIP,
            PLAYERS_PERSON,
            PLAYERS_PROMPT,
            ANOTHER_SHIP,
        ),
    ),
    Form(
        "ship.struck",
        "ship",
        'ship "<name>": struck to the <captor>',
        ('ship "the ship": struck to the Harpy',),
        "a ship struck to another and possessed, the player's own by her name or 'the ship' "
        "(her captor promoted, the player a prisoner aboard her: chapter 27); a scenario's "
        "start, doubted after the first minute",
        reach=(
            PLAYERS_SHIP,
            PLAYERS_PERSON,
            PLAYERS_PROMPT,
            ANOTHER_SHIP,
        ),
    ),
    # package 74 (spec M7 §20; docs/design/Design-Prizes.md §7): the court martial as the
    # director's proceeding, and a new command as a scenario's start
    Form(
        "person.exchanged",
        "person",
        'person: "<name>" is exchanged at <port>',
        ('person: "Captain Bowen" is exchanged at Falmouth',),
        "a prisoner of war landed or held is exchanged and set ashore at the port's quay, a "
        "prisoner no more, the exchange in his record; refused for a person who is no "
        "prisoner, doubted within a day of his landing",
        reach=(
            PLAYERS_PERSON,
            PLAYERS_SHIP,
            THE_WORLD,
        ),
    ),
    Form(
        "court.sits",
        "court",
        "court: sits on <person> for the loss of the <ship> at <port>",
        ("court: sits on Captain Bowen for the loss of the Amazon at Falmouth",),
        "a court martial sat at a place of the port on a person whose record has the loss of "
        "a ship (refused for one who lost none): the president and the judge advocate found "
        "there, the accused before them; its questions in-world ('say as the president of the "
        "court: ...' heard at the place, the accused's 'say to the court: ...'); doubted where "
        "he is not ashore at a port of his own nation",
        reach=(
            PLAYERS_PERSON,
            THE_WORLD,
        ),
    ),
    Form(
        "court.read",
        "court",
        "court: read the log of the action",
        ("court: read the log of the action",),
        "the judge advocate reads the action's lines of the lost ship's log to the court, so "
        "that the proceeding has the facts without the director inventing them; refused while "
        "no court sits",
        reach=(
            PLAYERS_PERSON,
            THE_WORLD,
        ),
    ),
    Form(
        "court.verdict",
        "court",
        "court: the verdict on <person>: <verdict>",
        ("court: the verdict on Captain Bowen: acquitted with honour",),
        "the sentence (acquitted with honour, acquitted, reprimanded, dismissed the ship, "
        "dismissed the service) entered in his record and read as the court's, the order "
        "never shown as sent; the court rises; refused for a sentence the court does not know",
        reach=(
            PLAYERS_PERSON,
            THE_WORLD,
        ),
    ),
    Form(
        "command.new",
        "command",
        'command: a new command for <person>: the <description> "<name>" at <port>',
        ('command: a new command for Captain Bowen: the cutter "Alert" at Plymouth',),
        "a scenario file written under the saves' folder with his name as her captain, his "
        "people who followed him and a copy of his record in his keeping, to be given to "
        "either driver with --scenario (the answer names it, 'saves/<name>'; the world hears "
        "the appointment alone); refused for a man dismissed the service or where a file of "
        "that name stands that is not this appointment's, doubted for one dismissed his ship "
        "within the year",
        reach=(
            PLAYERS_PERSON,
            THE_WORLD,
        ),
    ),
)


def form_of(key: str) -> Form:
    """The form by its handle (`WORLD_ORDER_FORMS`)."""
    for f in WORLD_ORDER_FORMS:
        if f.key == key:
            return f
    raise KeyError(key)
