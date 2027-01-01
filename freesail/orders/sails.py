"""The sail an order names, read before the order is given (carried fault 127; the lead's nudge
300).

An order that takes a ship finds her by the words said: her name, her id, or the lookout's words
for a sail in sight (package 95). The door a page's and a station's orders come in by has to know
which ship that is before the game acts on it: a key it served must go to the key's own sail, and
a name the deck has not had must find none (`api.sail_keys.door_order`). So each family's finding
of a ship by words is a function that does nothing else, called by the order and from here:

- `words_of(ship, text)`: the words of the order that stand where it takes a sail's name, those
  and no others (the ship of `send the boat to the brig with Mr Hope`, not the person); [] for
  an order that takes none there, a line of words to a person, a reading that names no sail.
- `named(ship, text)`: the ids of the vessels those words find, by the order's own finder; the
  game's refusal raised (`OrderError`) where the finder, or the place the giver stands in,
  refuses it; [] where the order is refused before a name is read (no guns, no oars, no table).

Neither gives an order, draws a random number, writes a line or makes a hull. The verbs are in
one table (`_FINDERS`); `tests/test_sail_keys_orders.py` holds it to the whole vocabulary: every
verb the game answers differently for a ship's name than for a word nothing answers to is in it.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from freesail.orders.errors import OrderError
from freesail.orders.grammar import Order
from freesail.orders.prompt import world_of

__all__ = ["SAIL_VERBS", "named", "takes_a_stranger", "words_of"]


def _said(order: Order) -> str:
    return " ".join(str(order.object or "").split())


def _id(vessel: Any) -> list[str]:
    return [str(vessel.id)] if vessel is not None else []


# -- the finders, each the order's own ------------------------------------------------------


def _chased(order: Order) -> str | None:
    """The words of a chase that name the sail, a set phrase's own rig before the clauses after
    it ('chase the brig' and 'on the larboard bow')."""
    from freesail.orders import navigation as N

    phrase = "give chase" if order.verb == "lay her aboard" else order.verb_phrase
    return N._sail_and_rest(phrase, _said(order))


def _chase(ship: Any, order: Order, to: str = "chase") -> list[str]:
    from freesail.orders import navigation as N

    world = N._world_with_lookout(ship)
    s = world.lookout.sail_said(world, _chased(order), to)
    return [str(s.feature.modern)] if s is not None else []


def _board(ship: Any, order: Order) -> list[str]:
    """`lay her aboard`: the sail the boarders' order finds, and the chase's where it leaves her to
    the chase."""
    from freesail.orders import fight
    from freesail.orders import navigation as N

    words = _said(order)
    if not words or words.lower() in fight.HER:
        return []  # "her": no sail is named by words
    s = fight.whom_to_board(ship, N._world_with_lookout(ship), words, given=False)
    return [str(s.feature.modern)] if s is not None else _chase(ship, order)


def _make_out(ship: Any, order: Order) -> list[str]:
    return _chase(ship, order, "make out")


def _glass(ship: Any, order: Order) -> list[str]:
    from freesail.orders.glass import sail_asked

    world = world_of(ship)
    lookout = getattr(world, "lookout", None) if world is not None else None
    which = sail_asked(order)
    if lookout is None or which is None:
        return []
    s = lookout.sail_said(world, which, "make out")
    return [str(s.feature.modern)] if s is not None else []


def _mark(ship: Any, order: Order) -> list[str]:
    """`take a bearing of <mark>`: a sail in sight is a mark for a bearing."""
    from freesail.orders import navigation as N

    rest = _said(order)
    if not rest:
        return []
    nav = N._navigation(ship)
    found, _transit = nav.mark_for_bearing(N.mark_in_sight(nav, rest) or rest)
    return _a_sail(found)


def _marks(ship: Any, order: Order) -> list[str]:
    """`take a fix by <marks>`: a sail is refused among them, so that none is named."""
    from freesail.orders import navigation as N

    nav = N._navigation(ship)
    marks = nav._fix_marks() if nav.world.lookout is not None else []
    for name in N._fix_names(nav, _said(order)) if nav.world.lookout is not None else []:
        nav._fix_mark_named(name, marks)
    return []


def _a_sail(sighting: Any) -> list[str]:
    if sighting is None or sighting.seen_as != "sail":
        return []
    return [str(sighting.feature.modern)]


def _bearing(ship: Any, order: Order) -> list[str]:
    """The reading `the bearing of <mark>`."""
    from freesail.orders import navigation as N

    world = world_of(ship)
    nav = getattr(world, "navigation", None) if world is not None else None
    said = _said(order)
    if nav is None or nav.world.lookout is None or not said:
        return []
    name = N.mark_in_sight(nav, said, refuse=False)
    return _a_sail(nav.in_sight_named(name or said))


def _station(ship: Any, order: Order) -> list[str]:
    from freesail.orders.navigation import _world_with_lookout
    from freesail.orders.station import _parse

    flag = _parse(_world_with_lookout(ship), order.object or "").get("flag")
    return [str(flag)] if flag else []


def _engage(ship: Any, order: Order) -> list[str]:
    from freesail.orders import gunnery as G

    quarters = G.quarters_of(ship)
    if G.battery_of(ship) is None or quarters is None or not quarters.at_quarters:
        return []  # refused before her name is read
    said = _said(order).strip(" .")
    if not said or G._notional_of(ship, said) is not None:
        return []
    _side, rest = G._side_of(said)
    if G._names_the_cask(ship, rest.strip()):
        return []
    return [G._mark(ship, rest.strip(), given=False)[0]]


def _prize(ship: Any, order: Order) -> list[str]:
    from freesail.orders import prize as P

    if (getattr(ship, "extra", None) or {}).get("struck"):
        return []  # refused before her name is read
    world = P._world(ship, order.verb)
    words = P.sail_words(order.verb, str(order.object or ""))
    return _id(P.ship_said(world, words, order.verb))


def _pull(ship: Any, order: Order) -> list[str]:
    from freesail.orders import boat as B

    world, rest = world_of(ship), _said(order)
    if world is None or B.oars_of(ship) is None or not rest or B.names_no_sail(rest):
        return []
    hull, vessel = B.sail_said(world, rest)
    return _id(hull if hull is not None else vessel)


def _come_alongside(ship: Any, order: Order) -> list[str]:
    from freesail.orders.boat import alongside_words
    from freesail.world import boats

    words = boats.other_ship_words(alongside_words(order.verb_phrase, _said(order)))
    world = world_of(ship)
    if world is None or not words or not boats.is_boat(world.own):
        return []
    return _id(boats.vessel_said(world, words))


def _send(ship: Any, order: Order) -> list[str]:
    from freesail.orders.port import sail_words, vessel_sent_to

    world, words = world_of(ship), sail_words(order.verb_phrase, _said(order))
    return _id(vessel_sent_to(world, words)) if world is not None and words else []


def _command(ship: Any, order: Order) -> list[str]:
    from freesail.orders.command import ships_said

    world = world_of(ship)
    return [i for v in ships_said(world, order) for i in _id(v)] if world is not None else []


# -- the words that stand for the sail, and no others -----------------------------------------


def _words(said: str) -> list[str]:
    return [said] if said else []


def _whole(ship: Any, order: Order) -> list[str]:
    return _words(_said(order))


def _chase_words(ship: Any, order: Order) -> list[str]:
    said = _said(order)
    return _words(_chased(order) or "") if said else []


def _fix_words(ship: Any, order: Order) -> list[str]:
    from freesail.orders import navigation as N

    parts = N._FIX_SPLIT.split(N._FIX_LEAD.sub("", _said(order).rstrip(".")))
    return [w for w in (part.strip() for part in parts) if w]


def _station_words(ship: Any, order: Order) -> list[str]:
    from freesail.orders.station import flag_words

    return _words(flag_words(_said(order)))


def _engage_words(ship: Any, order: Order) -> list[str]:
    from freesail.orders import gunnery as G

    said = _said(order).strip(" .")
    try:
        return _words(G._side_of(said)[1].strip())
    except OrderError:
        return _words(said)  # refused for the side before her name is read


def _prize_words(ship: Any, order: Order) -> list[str]:
    from freesail.orders import prize as P

    return _words(P.sail_words(order.verb, _said(order)))


def _pull_words(ship: Any, order: Order) -> list[str]:
    from freesail.orders import boat as B

    said = _said(order)
    return [] if not said or B.names_no_sail(said) else [said]


def _alongside_words(ship: Any, order: Order) -> list[str]:
    from freesail.orders.boat import alongside_words
    from freesail.world import boats

    return _words(boats.other_ship_words(alongside_words(order.verb_phrase, _said(order))))


def _send_words(ship: Any, order: Order) -> list[str]:
    from freesail.orders.port import sail_words

    return _words(sail_words(order.verb_phrase, _said(order)))


def _command_words(ship: Any, order: Order) -> list[str]:
    from freesail.orders.command import words_said

    world = world_of(ship)
    return words_said(world, order) if world is not None else []


# verb -> (the words of it that name a sail, the order's own finding of her)
_FINDERS: dict[str, tuple[Callable[..., list[str]], Callable[..., list[str]]]] = {
    "give chase": (_chase_words, _chase),
    "lay her aboard": (_chase_words, _board),
    "make her out": (_chase_words, _make_out),
    "the glass on": (_whole, _glass),
    "take a bearing of": (_whole, _mark),
    "take a fix": (_fix_words, _marks),
    "the bearing of": (_whole, _bearing),
    "keep station": (_station_words, _station),
    "engage": (_engage_words, _engage),
    "take possession of": (_prize_words, _prize),
    "take the prisoners aboard": (_prize_words, _prize),
    "burn the prize": (_prize_words, _prize),
    "scuttle the prize": (_prize_words, _prize),
    "pull for": (_pull_words, _pull),
    "come alongside": (_alongside_words, _come_alongside),
    "send the boat": (_send_words, _send),
    "take command of": (_command_words, _command),
    "transfer": (_command_words, _command),
}
# the verbs that are given of a stranger, and refuse a ship surely ours by her name
# (`Lookout.ours_so_called`)
_STRANGERS = ("engage", "give chase", "lay her aboard")
# the signal orders are read by their words before the grammar (`orders.signals`)
_SIGNALS = (
    "hail",
    "show the private signal",
    "make another nation's private signal",
    "make the private signals in succession",
)
SAIL_VERBS: tuple[str, ...] = (*_FINDERS, *_SIGNALS)


def _read(ship: Any, text: str) -> tuple[str, Order | None]:
    """(the verb, the order) the game reads the line as, by the road of `orders.handle`, where
    the order takes a sail's name; ("", None) for any other line."""
    from freesail.orders import _stores_order, stations
    from freesail.orders import signals as signal_orders
    from freesail.orders.grammar import parse
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.standing import grammar as standing
    from freesail.world import books
    from freesail.world import orders as world_channel

    if (
        world_channel.recognises(text)
        or standing.recognises(text)
        or standing.bare_book_sentence(ship, text) is not None
    ):
        return "", None
    signal = signal_orders.recognises(text, ship)
    if signal:
        return (signal, None) if signal in _SIGNALS else ("", None)
    # the stations' names are the company's to say, and asking for them musters it: before it is
    # mustered a line said to one of them is left to the grammar, which reads no verb in it
    mustered = getattr(getattr(world_of(ship), "people", None), "_built", True)
    if (mustered and stations.recognises(text, ship)) or books.recognises(text):
        return "", None
    vocab = load_vocabulary()
    if vocab.refused(text) is not None or _stores_order(text) is not None:
        return "", None
    try:
        order = parse(ship, text, vocab)
    except OrderError:
        return "", None
    return (order.verb, order) if order.verb in _FINDERS else ("", None)


def words_of(ship: Any, text: str) -> list[str]:
    """The words of an order that stand where it takes a sail's name."""
    from freesail.orders import signals as signal_orders

    verb, order = _read(ship, text)
    if not verb:
        return []
    if order is None:
        said = signal_orders.sail_words(ship, text, verb)
        return [said] if said else []
    return _FINDERS[verb][0](ship, order)


def takes_a_stranger(ship: Any, text: str) -> bool:
    """Whether the order is given of a stranger, and never of a ship surely ours by her name:
    engage her, chase her, lay her aboard."""
    return _read(ship, text)[0] in _STRANGERS


def named(ship: Any, text: str) -> list[str]:
    """The ids of the vessels an order names, by the order's own finder, nothing done; [] for an
    order that names no sail by words; raises the game's own `OrderError` where it refuses
    them."""
    from freesail.orders import signals as signal_orders
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import movement
    from freesail.world.hail import _addressee

    verb, order = _read(ship, text)
    if not verb:
        return []
    if order is None:
        said = signal_orders.sail_words(ship, text, verb)
        if not said:
            return []
        movement.check(ship, verb, movement.SIGNALS)
        world = world_of(ship)
        if world is None:
            return []
        if verb == "hail":
            return _id(_addressee(world, said))
        if not signal_orders.table_aboard(world, text, verb):
            return []
        return _id(signal_orders.sail_signalled(world, said))
    vocab = load_vocabulary()
    spec = vocab.verbs.get(verb)
    if spec is not None and verb not in vocab.readings:
        # as the game has it (`orders.handle`): a reading asked is answered before the place's
        # check, to a visitor aboard another ship as to anybody; read here as refused, his
        # question by a name no deck of his had had was no guess, and was answered
        movement.check(ship, verb, spec.object)
    return _FINDERS[verb][1](ship, order)
