"""People in places (spec M7b §14 and §17; package 53): a person's place as an aspect of
his state, tied to what he can do there.

A place is not a simulation of its own (the owner, 2026-10-16: "the goal of locations
needn't be super deep simulation of each location, but just an aspect of each person's
status, as well as tying in to the actions they can perform"). The places are the ship's
(`places.PLACES`) and the port's ashore (`places.port_places`); a person is in one
(`Person.where`, with `Person.ashore_at` for the place ashore and `Person.port` for the
port), and this module is the verbs that move him and the checks that tie what he may do
to where he is.

**Who goes.** The giver of the order is the one who goes: the player at the prompt is the
captain (`People.captain`), the player at his seat and a model at its station are the
station's person (`World.stations.holder`), by the order's actor (`core.world.
ORDER_ACTOR`). A standing order's firing, the rules-based captain's judgement and the
director have no person and no place, and nothing here checks them. Nothing moves a
person's place by itself but the boat and the watch's routine (the bill's sleepers, read
by `People.effective_place`, and the man sent for, who comes where he was called).

**The verbs.** `go below` (the captain to his cabin, as always; anyone else to his berth
below: the gunroom, or his trade's place), `come on deck` (the quarterdeck for the
captain and the officers, the deck for the rest), `go to the <place>` (aboard, any place
his duty allows; ashore, any of the port's places), `go aloft`, `go ashore` (by the
boat, at a port's reach, landing him at the quay and leaving him there) and `come
aboard` (the boat sent for him from the ship lying at his port). His duty allows every
place aboard but the captain's cabin, which is the captain's and his servants' and is
reached by being sent for; a man who has the deck does not go ashore with it, and the
man who keeps the reckoning does not leave the ship.

**What he can do where he is** (`check`). The deck's orders (the sails, the yards and the
lines, the helm and the course, the anchors, the hands' work) are given from the
quarterdeck or the deck: from anywhere else they are refused in words naming the way back
("You are in the cabin; go on deck to give the helm an order."). The market is ashore in
person or by the boat from aboard (`market_way`); the boat is sent from aboard. Every
other order (the people's, the port's business by the boat, the reckoning's, the book,
the deck's conversation, the readings) is given from anywhere he is, and a book is read
from anywhere (the owner's ruling of 2026-10-16: the papers kept in a place are dropped).

**The reach** (`within_hail`, spec M7b §17): every stationed person may tell and ask any
person aboard, or ashore with him at the same port; aboard and ashore are out of hail of
each other, and a letter by the boat is the way.
"""

from __future__ import annotations

from typing import Any

from freesail.core.events import Severity
from freesail.orders.errors import OrderError
from freesail.world.people import WRITING
from freesail.world.places import (
    DEFAULT_ASHORE,
    PLACES,
    Places,
    find_port_place,
    has_tops,
    place_words,
    port_places,
)

__all__ = [
    "BERTH_BELOW",
    "CABIN_ROLES",
    "DECK_NAVIGATION",
    "DECK_OBJECTS",
    "DECK_PLACES",
    "SIGNALS",
    "HELM_OBJECTS",
    "MOVE_VERBS",
    "PERSON_MOVED",
    "ashore_place_words",
    "ashore_words",
    "check",
    "come_aboard",
    "go",
    "go_ashore",
    "is_deck_order",
    "market_way",
    "person_of_actor",
    "places_ashore",
    "put_aboard",
    "where_am_i",
    "within_hail",
]

# A boat's pull between two ships at sea (package 82; the design's §2): the hail's reach
# doubled and a little, a mile; a boat is not sent across the sea (judgement). The port's
# reach (`orders.BOAT_REACH_NM`, six miles) is the shore's and the lighter's.
BOAT_BETWEEN_NM = 1.0

# The people's verbs that move the giver (`data/vocabulary.yaml`, object `person`).
MOVE_VERBS: tuple[str, ...] = (
    "go below",
    "come on deck",
    "go to",
    "go aloft",
    "go ashore",
    "come aboard",
)

# The line of a person moved about the ship or ashore (the captain's own `go below` and
# `come on deck` keep theirs, `captain.below` and `captain.on_deck`).
PERSON_MOVED = "person.moved"

# The vocabulary's object of the colours and the signals (`orders.signals`, package 71).
SIGNALS = "signals"

# The places aloft (the tops and the masthead), from which a man comes down before he goes
# down the side into the boat (package 98)
ALOFT_PLACES: frozenset[str] = frozenset({"tops", "masthead"})

# The places the deck's orders are given from (spec M7b §14: "the helm only on deck").
DECK_PLACES: frozenset[str] = frozenset({"quarterdeck", "deck"})

# The deck's orders by the vocabulary's object (`data/vocabulary.yaml`): the sails, the
# yards, the lines, the helm and the course, the evolutions said with nothing after them
# (tack, wear, heave to, all hands), the wreck, the hands' work and the ground tackle.
DECK_OBJECTS: frozenset[str] = frozenset(
    {
        "sail",
        "yards",
        "line",
        "heading",
        "points",
        "none",
        "wreck",
        "work",
        "anchor",
        "gunnery",
        "damage",  # package 73: the pumps and the carpenter's work are the deck's orders
        "fight",  # package 73: the marines and the boarders
        # package 98, step 6 (the owner's ruling of 2026-11-09): the colours, the signals,
        # the private signal, the lights and a hail across the water, by the deck's rule;
        # word passed from below to the deck to make them is a later step's
        SIGNALS,
    }
)
# The master's verbs that are the helm's: the course shaped, the chase given, the ship put
# about. The rest of his (the log and the lead, the sights, the reckoning worked below)
# are the reckoning's and given where he is.
DECK_NAVIGATION: frozenset[str] = frozenset({"put her about", "shape a course for", "give chase"})
# The orders that are the helm's, for the refusal's words.
HELM_OBJECTS: frozenset[str] = frozenset({"heading", "points"})
HELM_VERBS: frozenset[str] = DECK_NAVIGATION | frozenset(
    {
        "keep her full",
        "steady",
        "meet her",
        "right the helm",
        "helm a-lee",
        "helm a-weather",
        "tack ship",
        "wear ship",
        "heave to",
        "fill away",
        "box haul",
        "wear short round",
        "box her off",
        "scud",
    }
)

# Where a person goes when he goes below (judgement: his berth): the captain to his
# cabin, the wardroom's officers and the standing officers to the gunroom, a man of the
# muster by his trade to his trade's place (`people.TRADE_PLACES`), anyone else to the
# gunroom.
BERTH_BELOW = "gunroom"

# The roles whose place the captain's cabin is beside the captain's own (judgement: his
# clerk and his servants; a supernumerary berthed aft by the words that made him is
# allowed by his outline's place).
CABIN_ROLES: frozenset[str] = frozenset({"captain", "commander", "clerk", "steward", "servant"})


# ---------------------------------------------------------------------------
# Who
# ---------------------------------------------------------------------------


def person_of_actor(world: Any, actor: str | None) -> Any:
    """The person who gives an order by its actor: the captain for the player at the
    prompt ("captain"), the station's person for a model at its station ("the officer of
    the watch") or the player at his seat ("the master (the player)"); None for a
    standing order's firing, a rule, the driver, the director and a station bound to
    nobody named, who have no place."""
    actor = str(actor or "")
    people = getattr(world, "people", None)
    if people is None or not actor:
        return None
    if actor == "captain":
        from freesail.world import knowledge
        from freesail.world.captive import captive_person

        captive = captive_person(world)
        if captive is not None and getattr(world, "is_followed", True):
            # the player's person a captive (package 74, the design's §3.1): the followed
            # hull's prompt is his wherever it is, never the prize master's; another hull's
            # "captain" is her own captain's hand (the director's, a test's)
            return captive
        if getattr(world, "is_followed", True):
            from freesail.world.captive import remembered_person

            me = remembered_person(world)
            if me is not None and not getattr(me, "aboard", True):
                # the player's person freed and ashore while his prompt follows the hull that
                # held him (package 74, step 6; the design's §7): the prompt is his (decision
                # 62), not that hull's captain's
                return me
        visitor = knowledge.players_visitor(world)
        if visitor is not None:
            # the player aboard another ship as a visitor (decision 62; package 65, step 4):
            # the prompt is his and not her captain's
            return visitor
        landed = players_person_in_no_ship(world)
        if landed is not None:
            return landed
        in_her = players_person_in_the_boat(world)
        if in_her is not None:
            return in_her
        try:
            return people.captain
        except IndexError:
            return None
    if not actor.startswith("the "):
        return None
    station = actor.split(" (", 1)[0].removeprefix("the ").strip()
    if station == "director":
        return None
    stations = getattr(world, "stations", None)
    if stations is None:
        return None
    try:
        return stations.holder(station)
    except Exception:  # a people's build that cannot run holds nobody
        return None


def players_person_in_no_ship(world: Any) -> Any:
    """The player's person ashore or in a boat, where the prompt follows a ship that is not his:
    one he was visiting, or one he watches. The prompt is his there still (carried fault 303; the
    lead's ruling of 24 December: to follow a ship gives nobody her captain's voice). It fell to
    her captain, and she got under way at the player's word from the quay."""
    from freesail.world import knowledge
    from freesail.world.hearing import own_hull

    if not getattr(world, "is_followed", True) or knowledge._seat(world) is not None:
        return None
    person = knowledge.players_person(world)
    if person is None or person.aboard or str(getattr(person, "home", "") or "") == own_hull(world):
        return None
    return person


def players_person_in_the_boat(world: Any) -> Any:
    """The player's person at the prompt of a boat that person is in (carried fault 167): words
    said there were taken as her coxswain's, her own company's first man, so that `come aboard`
    answered "You are aboard already, on the quarterdeck" and `go below` sent "the captain" to a
    cabin in a launch. None for a hull that is no boat, a boat the player's person is not in, and
    a player seated (the seat goes with its person and names him)."""
    from freesail.world import knowledge
    from freesail.world.hearing import own_hull

    if not getattr(world, "is_followed", True) or knowledge._seat(world) is not None:
        return None
    here = hull_of(world, own_hull(world))
    if here is None or not is_boat_hull(here):
        return None
    person = knowledge.players_person(world)
    if person is None or str(getattr(person, "hull", "") or "") != str(here.id):
        return None
    return person


def _mustered(world: Any) -> bool:
    """Whether the people have been mustered (`People._build`). Until they are, nobody
    has moved from his place (every move musters them), so the place's checks have nothing
    to say and do not muster them for nothing: a world in which nobody moves is as it
    was, line for line."""
    people = getattr(world, "people", None)
    return people is not None and bool(getattr(people, "_built", True))


# ---------------------------------------------------------------------------
# Where, in words
# ---------------------------------------------------------------------------


def ashore_place_words(place_id: str, port: Any = None) -> str:
    """'on the quay', 'in the tavern', 'at the market' for a place ashore."""
    name = place_id.replace("_", " ")
    if port is not None:
        found = port_places(port).get(place_id)
        if found is not None:
            name = found.name.removeprefix("the ")
    if place_id == "quay":
        return f"on the {name}"
    if place_id in ("tavern",):
        return f"in the {name}"
    return f"at the {name}"


def _port_of(world: Any, person: Any) -> Any:
    ports = getattr(world, "dealings", None)
    pid = getattr(person, "port", None)
    if ports is None or not pid:
        return None
    return ports.ports.get(pid)


def ashore_at(world: Any, person: Any) -> str:
    """The place ashore a person ashore is at: where he went, else where his role is
    found (`places.ashore_place_of`), else the quay."""
    said = str(getattr(person, "ashore_at", "") or "")
    if said:
        return said
    port = _port_of(world, person)
    if port is None:
        return DEFAULT_ASHORE
    from freesail.world.places import ashore_place_of

    return ashore_place_of(port, getattr(person, "role", ""))


def ashore_words(world: Any, person: Any) -> str:
    """'ashore at Falmouth, at the market' for a person ashore at a port; 'ashore' for one
    the boat has landed on an errand and will bring off again."""
    port = _port_of(world, person)
    if port is None:
        return "ashore"
    return f"ashore at {port.name}, {ashore_place_words(ashore_at(world, person), port)}"


def where_words(world: Any, person: Any) -> str:
    """Where he is, for a refusal: 'in the cabin', 'ashore at Falmouth, on the quay'."""
    if not person.aboard and person.where == "shore":
        return ashore_words(world, person)
    here = str(getattr(world, "id", "") or "")
    his = str(getattr(person, "hull", "") or "")
    people = getattr(world, "people", None)
    if here and his and his != here and hasattr(people, "_her_name"):
        # in another ship, or a boat: which, and not her quarterdeck as though it were ours
        # ("Mr Pearce is on the quarterdeck, and you are on the quarterdeck: he is out of
        # hail", of a man aboard the Raven; the play of 7d2556ae)
        if is_boat_hull(hull_of(world, his)):
            return f"in {people._her_name(his)}"
        return f"aboard {people._her_name(his)}"
    return place_words(person.where)


# ---------------------------------------------------------------------------
# What he can do where he is
# ---------------------------------------------------------------------------


# What a visitor aboard another ship may order from her deck (decision 62): his own body's
# moves, his needs, a question or a reading, a free line, a word said (the stations'
# sentences are not orders of the vocabulary and come another way).
VISITOR_VERBS = frozenset(
    # package 60: `take command of` her is given aboard her as a visitor, the act's own; and
    # `transfer` her people to his ship, aboard either (step 2)
    {
        "go to",
        "go below",
        "come on deck",
        "go aloft",
        "come aboard",
        "go ashore",
        "take command of",
        "transfer",
        # his way about the shore and off it, and his own words before a court
        "hire a waterman",
        "the places ashore",
        "say to the court",
    }
)
VISITOR_OBJECTS = frozenset({"query", "needs", "free"})
# What a captive's prompt performs (package 74; the owner's play of 2026-11-09), and nothing
# else: his body's moves about the places his parole gives him (`_within_liberty`), his
# needs, a question or a reading his place allows, a free line, and a word said (the
# stations' `say to`, `ask` and `tell`: `CAPTIVE_STATION_VERBS`). He does not go ashore nor
# aboard another ship at his own word, hails nobody, makes no signal, gives no standing
# order and keeps none of her books.
CAPTIVE_VERBS = frozenset({"go to", "go below", "come on deck", "go aloft"})
CAPTIVE_STATION_VERBS = frozenset({"say", "ask", "tell"})
CAPTIVE_LEAVING_VERBS = frozenset({"go ashore", "come aboard"})


# What a visitor may do of the signals (`orders.signals`): hail, and make a signal to his own ship
# and haul it down. It is addressed to her by her pennants and to nobody else, so that no consort of
# the ship he visits takes it for her captain's (`visitors_ship`; nudge 524). What a ship shows of
# herself, her colours, her private signal and her lights, is her captain's to order; and so is a
# signal answered or repeated, which tells the fleet that she has read an order and will obey it.
VISITOR_SIGNALS = frozenset(
    {
        "hail",
        "make the signal",
        "make the telegraphic signal",
        "haul down the signal",
    }
)
# ...of her stations, speak to them in his own name (`orders.stations`); and of her books, read them
VISITOR_STATION_VERBS = frozenset({"say", "ask", "tell", "hail"})
VISITOR_BOOK_VERBS = frozenset({"the books", "show the book"})


def _captives_own(verb: str, obj: str) -> bool:
    return obj in VISITOR_OBJECTS or verb in CAPTIVE_VERBS


def captive_at_prompt(ship: Any, leaving: bool = False) -> str | None:
    """The captive's refusal for an order given at this ship's prompt, or None when its
    giver is no captive (or no person stands behind it): for the orders that are read before
    the vocabulary's (a hail, a signal, the colours, a standing order, a book, a station
    stood down), which the place's `check` never sees."""
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    if world is None or not _mustered(world):
        return None
    actor = (getattr(ship, "extra", None) or {}).get("order_actor") or "captain"
    person = person_of_actor(world, actor)
    if person is None:
        return None
    from freesail.world.captive import captive_words
    from freesail.world.hearing import own_hull

    return captive_words(world, person, hull_of(world, own_hull(world)), leaving=leaving)


def _visitor_words(world: Any, here: Any, home_id: str) -> str:
    home = hull_of(world, home_id)
    own = f"the {hull_name(home)}" if home is not None else "your own ship"
    return (
        f"You are a visitor aboard the {bare_name(here)}, and a visitor gives no order of her "
        f"deck: ask {_her_captain(here)} for it ('tell the captain ...'). To {own} you may hail, "
        "make a signal or send a letter; 'go to the boat' takes you off in your own boat where she "
        "lies alongside, 'come aboard' sends hers for you."
    )


def _her_captain(hull: Any) -> str:
    captain = getattr(getattr(hull, "people", None), "captain", None)
    return str(getattr(captain, "name", "") or "") or "her captain"


def visitors_ship(ship: Any) -> str:
    """The id of the ship a visitor is of, where the giver of the order is one, aboard this ship or
    ashore from her: a signal he makes from her is to that ship. "" for one of her own."""
    from freesail.orders.prompt import world_of

    if visitor_at_prompt(ship) is None:
        return ""
    actor = (getattr(ship, "extra", None) or {}).get("order_actor") or "captain"
    return str(getattr(person_of_actor(world_of(ship), actor), "home", "") or "")


def visitor_at_prompt(ship: Any) -> str | None:
    """...and a visitor's refusal, for the same orders (carried fault 343; the lead's ruling of 24
    December 2026: nothing in normal play gives anyone another ship's captain's voice): her book
    of standing orders, her officer's deck and his leave, her stations stood down, whether he is
    aboard her or ashore from her. None for one of her own, and for one in his own ship's boat."""
    from freesail.orders.prompt import world_of
    from freesail.world.hearing import own_hull

    world = world_of(ship)
    if world is None or not _mustered(world):
        return None
    actor = (getattr(ship, "extra", None) or {}).get("order_actor") or "captain"
    person = person_of_actor(world, actor)
    hers = hull_of(world, own_hull(world))
    home_id = str(getattr(person, "home", "") or "")
    if hers is None or not home_id or str(hers.id) == home_id or is_boat_hull(hers):
        return None
    if person.aboard:
        return _visitor_words(world, hers, home_id)
    home = hull_of(world, home_id)
    return (
        f"You are {where_words(world, person)}, a visitor"
        f"{' of the ' + hull_name(home) if home is not None else ''}: the {hull_name(hers)} is "
        "another captain's, and you give no order in her. 'come aboard' brings a boat for you."
    )


def out_of_hearing(ship: Any) -> str | None:
    """Of whoever speaks at the prompt from the shore, or in the boat on the way: that nobody aboard
    the ship he speaks to can hear him (his words were logged as her captain's, on her quarterdeck).
    None for one aboard, or in her boat at her side; and none for the player's own hand, where a
    model has her captain's station and it is he that is ashore."""
    from freesail.orders.prompt import world_of
    from freesail.world import knowledge
    from freesail.world.hearing import own_hull

    world = world_of(ship)
    actor = (getattr(ship, "extra", None) or {}).get("order_actor") or "captain"
    person = person_of_actor(world, actor)
    if person is None or person.aboard or _in_the_boat_at_the_side(world, person):
        return None
    if actor == "captain" and knowledge.players_person(world) is None:
        return None
    return (
        f"You are {where_words(world, person)}, too far off for anybody aboard the "
        f"{hull_name(hull_of(world, own_hull(world)))} to hear you, and her orders are given "
        "aboard. 'come aboard' brings a boat for you, and 'hire a waterman' takes you off in his."
    )


# WHAT A MAN MAY DO HIMSELF WHERE HE STANDS, out of the hearing of everybody aboard the ship he
# speaks to (the lead's nudge 561): by what an order is of (`orders._whose_order`), its verbs, or
# all of them. Everything else is an order of the ship and is refused because it is one: there is no
# list of those, for a list of what is forbidden lacks the next one ("make her out" was in it, and
# "the glass on her" was not). Her reckoning is hers, kept aboard by her master and her log.
HIS_OWN_ANYWHERE: dict[str, frozenset[str] | None] = {
    "query": None,  # what he may know from there each reading says for itself (`world.knowledge`)
    "reading": None,
    "fishing": frozenset({"the catch", "the fishing grounds"}),
    "needs": None,
    "free": None,
    "person": VISITOR_VERBS,  # his own way about, and off
    "book": frozenset({"the books", "show the book", "draft a book"}),  # his own paper
    "standing": frozenset({"standing orders", "show standing order"}),
    # his voice, heard where he is; and the player's own hand on a model's seat, no captain's word
    "station": frozenset({"say", "stand down", "resume", "show the journal of"}),
    "driver": frozenset({"muster", "hold", "go", "time"}),  # ...and on the game's clock
    "command": frozenset({"take command of"}),  # read aboard her, as the reader of it says
    "the captain": None,  # ...and on her rules captain
}
# his ship's business with the port, done ashore and in person (nudge 522)
HIS_OWN_ASHORE: dict[str, frozenset[str] | None] = {
    "port": frozenset(
        {
            "buy",
            "sell",
            "demand",
            "take in water",
            "take in provisions",
            "take in powder and shot",
            "enter",
            "take the pilot",
            "decline the pilot",
        }
    ),
    "fishing": frozenset({"sell the catch"}),
    "prize": frozenset({"say to the court"}),  # the accused's own words, ashore before it (74)
}
# the boat he is in, her own orders
HIS_OWN_IN_THE_BOAT: dict[str, frozenset[str] | None] = {
    "boat": frozenset(
        {
            "give way",
            "easy all",
            "lie on your oars",
            "boat your oars",
            "out oars",
            "pull for",
            "step the mast",
            "unstep the mast",
            "come alongside",
        }
    ),
}


def his_own_from_afar(ship: Any, verb: str, of: str) -> bool:
    """Whether an order is one that whoever speaks at the prompt may do himself, where he stands,
    with nobody aboard to hear him (`out_of_hearing`)."""
    from freesail.orders.prompt import world_of

    actor = (getattr(ship, "extra", None) or {}).get("order_actor") or "captain"
    person = person_of_actor(world_of(ship), actor)
    here = HIS_OWN_ASHORE if getattr(person, "where", "") == "shore" else HIS_OWN_IN_THE_BOAT
    for own in (HIS_OWN_ANYWHERE, here):
        if of in own and (own[of] is None or verb in own[of]):
            return True
    return False


_CAME_UP = "{} came on deck."


def comes_up_by_himself(hull: Any, person: Any) -> None:
    """A captain whom nobody plays any more, left below by whoever did, comes on deck at the next
    change of the watch, and in the morning after a night (the lead's nudge 508: the game's own
    captains come up by themselves). Never in the ship whose prompt the player has, whose captain
    is the player's again; and not where his station is taken before (`stays_below`). Nor in the
    ticks played under an older build, where he stayed (`NeedsKeeper._before_314`): a replay of them
    wrote that he came on deck, which the game never had (the door's reader on 896f9194)."""
    from freesail.world.places import PLACES

    if person is None or not person.aboard or getattr(hull, "is_followed", False):
        return
    needs = getattr(hull, "needs", None)
    if needs is not None and needs._before_314():
        return
    if str(person.hull or "") != str(getattr(hull, "id", "")):
        return
    if not PLACES.get(person.where, PLACES["deck"]).below:
        return
    now = hull.clock.ship_time
    into = now.hour * 3600 + now.minute * 60 + now.second
    watch = 4 * 3600
    due = watch - into % watch if watch <= into < 5 * watch else (watch - into) % (6 * watch)
    person.pending = ("quarterdeck", hull.clock.tick + due, _CAME_UP.format(person.name))


def stays_below(person: Any) -> None:
    """He is somebody's again, and comes up by his own word."""
    if person is not None and person.pending and person.pending[2] == _CAME_UP.format(person.name):
        person.pending = None


def hand_on_her(world: Any, actor: str | None) -> bool:
    """Whether an order given at this hull's prompt is the player's hand on her captain
    (decision 41: the rules captain stands aside at it): only where its giver is one of her
    own company and a free man. A captive's words and readings aboard his captor, and a
    visitor's aboard another ship, are a person's own and never a hand on her captain
    (package 74, the owner's play of 2026-11-09: a prisoner's 'say to Captain Penrose Yes.'
    stood the captor's captain aside, and she lay aback and took the ground with nobody
    commanding her). True where no person stands behind the actor, as before; and where
    the people have not been mustered (`_mustered`: nobody has moved, so nobody is a captive
    or a visitor, and asking for her captain would muster them for nothing and change a
    world in which nobody moves: truth 7-279's passage took the ground by it)."""
    if not _mustered(world):
        return True
    person = person_of_actor(world, actor)
    if person is None:
        return True
    from freesail.world.captive import captive_of, is_captive
    from freesail.world.hearing import own_hull

    rec = captive_of(world)
    if is_captive(person) or (rec is not None and rec.get("person") == person.name):
        return False
    here = hull_of(world, own_hull(world))
    home_id = str(getattr(person, "home", "") or "")
    if here is None or not home_id or is_boat_hull(here):
        return True
    return str(here.id) == home_id


def visitors_own(verb: str, obj: str) -> bool:
    """Whether an order is a visitor's own to give, by its verb and what it is of (the vocabulary's
    object, or the reader's name: `orders._whose_order`)."""
    if obj == SIGNALS:
        return verb in VISITOR_SIGNALS
    if obj == "station":
        return verb in VISITOR_STATION_VERBS
    if obj == "book":
        return verb in VISITOR_BOOK_VERBS
    return obj in VISITOR_OBJECTS or verb in VISITOR_VERBS


def is_deck_order(verb: str, obj: str) -> bool:
    """Whether an order is the deck's: given from the quarterdeck or the deck alone."""
    return obj in DECK_OBJECTS or verb in DECK_NAVIGATION


def _what(verb: str, obj: str) -> str:
    if obj in HELM_OBJECTS or verb in HELM_VERBS:
        return "give the helm an order"
    if obj == "sail":
        return "make or take in sail"
    if obj == "anchor":
        return "work the ground tackle"
    return "give an order of the deck"


def check(ship: Any, verb: str, obj: str) -> None:
    """The place's check of an order (spec M7b §14; truth 100): the deck's orders from the
    quarterdeck or the deck, the boat sent from aboard, a man sent for from aboard, by the
    giver of the order where he is; refused in words naming the way back. Nothing for an
    order with no person behind it (`person_of_actor`)."""
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    if world is None or not _mustered(world):
        return
    # the captain's own where the order came with no actor (`orders.handle` called
    # directly, as the primer's and the API's tests call it)
    actor = (getattr(ship, "extra", None) or {}).get("order_actor") or "captain"
    person = person_of_actor(world, actor)
    if person is None:
        return
    here = hull_of(world, getattr(person, "hull", None)) if person.aboard else None
    home_id = str(getattr(person, "home", "") or "")
    if not _captives_own(verb, obj):
        # a captive (package 74, the design's §3.1): no deck is his, this one least of all,
        # and his own ship's is a prize's; the words name his state. His going ashore or
        # aboard another ship is refused him in his own words too (the owner's play of
        # 2026-11-09: 'go ashore' met the free man's "bring her to an anchor")
        from freesail.world.captive import captive_words
        from freesail.world.hearing import own_hull

        prompt_hull = hull_of(world, own_hull(world))
        said = captive_words(world, person, prompt_hull, leaving=verb in CAPTIVE_LEAVING_VERBS)
        if said:
            raise OrderError(said)
    if (
        here is not None
        and not is_boat_hull(here)  # his own ship's boat is his to command
        and home_id
        and str(here.id) != home_id
        and not visitors_own(verb, obj)
    ):
        # a visitor aboard another ship (decision 62; package 65, step 4): a passenger's
        # reach, as a seated visitor's domain gives it (`agent.VISITOR_DOMAIN`)
        raise OrderError(_visitor_words(world, here, home_id))
    if verb in BELAY_VERBS and _in_the_boat_at_the_side(world, person):
        # a person in the boat that has not left the ship's side (package 109; the owner's
        # play of 2026-11-12, note 1) may belay her, and is on deck again when she is stood
        # down (`dealings._boat_kept`)
        return
    if is_deck_order(verb, obj):
        # where he went by his own word: the master's reckoning takes him below to his
        # sights and his day's work by its own rule (his mirror), which is not his going
        # below, and the captain who is the schooner's master gives his orders from there
        # as he always did (the owner's wardroom save, replayed: package 53)
        here = person.place if (person.mirror is not None and person.aboard) else person.where
        if person.aboard and here in DECK_PLACES:
            return
        from freesail.core.world import FROM_HIS_COT

        if person.aboard and (getattr(ship, "extra", None) or {}).get(FROM_HIS_COT):
            return  # the order that woke him, given by voice as he wakes, and he below still
        if not person.aboard and person.where == "shore":
            raise OrderError(
                f"You are {ashore_words(world, person)}; come aboard to {_what(verb, obj)}."
            )
        if not person.aboard:
            raise OrderError(
                f"You are {place_words(person.where)}; you must be aboard and on deck to "
                f"{_what(verb, obj)}."
            )
        raise OrderError(f"You are {place_words(here)}; go on deck to {_what(verb, obj)}.")
    if not person.aboard and verb in ("send the boat", "send for"):
        what = "send the boat" if verb == "send the boat" else "send for a man aboard"
        raise OrderError(
            f"You are {where_words(world, person)}; you cannot {what} from there. 'come "
            "aboard' sends the boat for you."
        )


# The verbs that belay work (`data/vocabulary.yaml`, package 29c), which a person in the
# boat at the ship's side may give of her (package 109).
BELAY_VERBS = frozenset({"belay that", "belay the work", "belay all work"})


def _in_the_boat_at_the_side(world: Any, person: Any) -> bool:
    """Whether the person sits in the ship's boat on an errand that has not left her side:
    waiting for her hands, or hoisting out (package 109), or a towed boat hauled up alongside
    (package 90, A4, with the tartane's file: the lead's nudge 44, point 1; old: hoisting out
    alone, so one in a towed boat hauled alongside was told he was away in the boat)."""
    from freesail.world.dealings import OUT_PHASES

    if person.aboard or person.where != "boat":
        return False
    dealings = getattr(world, "dealings", None)
    boat = getattr(dealings, "boat", None)
    if boat is None or not boat.away or boat.phase not in OUT_PHASES:
        return False
    return str(person.id) in {str(p) for p in boat.people}


def market_way(world: Any, actor: str | None) -> Any:
    """How the giver deals at the market (spec M7b §14; truth 101): None by the boat from
    aboard (as always), or the person himself when he is ashore at the market; refused in
    words when he is ashore elsewhere, or in the boat."""
    person = person_of_actor(world, actor) if _mustered(world) else None
    if person is None or person.aboard:
        return None
    if person.where != "shore":
        raise OrderError(
            f"You are {place_words(person.where)}; the market is dealt with aboard by the "
            "boat, or ashore in person."
        )
    port = _port_of(world, person)
    if port is None:
        raise OrderError("You are ashore on the boat's errand; the market is the purser's.")
    if ashore_at(world, person) != "market":
        raise OrderError(
            f"You are {ashore_words(world, person)}; go to the market to buy and sell in person."
        )
    return person


def places_ashore(world: Any, person: Any = None) -> tuple[str, dict[str, Any]]:
    """`the places ashore`: the places of the port the asker is ashore at, or of the port
    the ship lies in, each with what is done there and who is found there, the world's
    people ashore at each by name (spec M7b §14; package 53). Refused in words at sea."""
    ports = getattr(world, "dealings", None)
    port = None
    if person is not None and not person.aboard and person.where == "shore":
        port = _port_of(world, person)
    if port is None and ports is not None and ports.ports:
        port = ports.in_port()
    if port is None:
        raise OrderError(
            "She is not in port: the places ashore are a port's, asked at anchor in its "
            "roads or ashore."
        )
    lines = ports.places_lines(port)
    return f"The places ashore at {port.name}: " + " ".join(lines), {
        "port": port.id,
        "places": lines,
    }


def within_hail(world: Any, a: Any, b: Any) -> bool:
    """Whether two people are within hail of each other (spec M7b §17): both aboard, or
    both ashore at one port; a person in the boat or the pilot's cutter alongside hails
    the ship as aboard. A person not among the people (None) is taken as aboard."""

    from freesail.world.hearing import own_hull

    def side(p: Any) -> str:
        if p is None:
            return f"aboard:{own_hull(world)}"
        if p.aboard:
            return f"aboard:{getattr(p, 'hull', None) or own_hull(world)}"
        if p.where in ("boat", "cutter"):
            return f"aboard:{getattr(p, 'home', '') or own_hull(world)}"
        return f"ashore:{getattr(p, 'port', '') or ''}"

    return side(a) == side(b)


# ---------------------------------------------------------------------------
# The verbs
# ---------------------------------------------------------------------------


def _berth(person: Any, world: Any) -> str:
    from freesail.world.people import TRADE_PLACES

    if person is world.people.captain:
        return "cabin"
    outline = getattr(person, "outline", None)
    if person.role in TRADE_PLACES:
        return TRADE_PLACES[person.role]
    if outline is not None and outline.place and PLACES.get(outline.place, PLACES["deck"]).below:
        return outline.place
    return BERTH_BELOW


def _on_deck(person: Any, world: Any) -> str:
    """Where a man comes on deck: the quarterdeck for the captain, the officers and the
    master; the deck for the rest (the boatswain, the carpenter, a man of the muster)."""
    from freesail.world.people import WATCH_KEEPERS

    officers = {"captain", "commander", "master", "first lieutenant", "pilot", *WATCH_KEEPERS}
    if person is world.people.captain or person.role in officers:
        return "quarterdeck"
    outline = getattr(person, "outline", None)
    if outline is not None and outline.place == "quarterdeck":
        return "quarterdeck"
    return "deck"


def _duty_allows(world: Any, person: Any, place_id: str) -> str | None:
    """Why his duty does not allow the place, or None when it does."""
    if place_id == "cabin":
        outline = getattr(person, "outline", None)
        if (
            person is world.people.captain
            or person.role in CABIN_ROLES
            or (outline is not None and outline.place == "cabin")
            # a prisoner on his parole has the cabin by it ("the cabin and the gunroom are
            # his"), and once out of it was told that it is the captain's (package 151)
            or "cabin" in tuple(getattr(person, "liberty", ()) or ())
        ):
            return None
        return (
            "The cabin is the captain's; a man goes there when the captain sends for him "
            "('send for')."
        )
    return None


def _no_tops(world: Any) -> str | None:
    """Why nobody goes into the tops of a ship whose file gives her none (package 135, the deck
    view's places), naming the places she has on deck and aloft; None where she has one. A world
    whose ship has no file (a bare rig in a test) keeps the place, as it was."""
    ship = getattr(world, "ship", None)
    if getattr(getattr(ship, "spec", None), "spars", None) is None or has_tops(ship):
        return None
    return (
        f"The {ship.name} has no tops. On deck she has the quarterdeck and the deck; aloft, her "
        "masthead is the lookout's."
    )


def _deck_kept(world: Any, person: Any, place_id: str) -> str | None:
    """Why a man with the deck does not go below (package 65; the lead's ruling of
    2026-10-31: the period's officer of the watch did not leave the deck, and a man with the
    deck is not blind below), or None: the place is not below, he has not the deck, or the
    deck is the captain's by right (he goes below as he always did, the deck the officer's
    or the book's). Aloft is allowed: the deck is kept from the tops, in sight of it."""
    place = PLACES.get(place_id)
    if place is None or not place.below:
        return None
    held = harness_of(world, person) or seat_of_person(world, person)
    if held is None:
        return None
    holder = held[1]
    agent = getattr(holder, "agent", None)
    if agent is None or not getattr(agent, "has_deck", False):
        return None
    domain = getattr(getattr(holder, "station", None), "domain", None)
    if domain is not None and getattr(domain, "is_captains", False):
        return None
    name = str(getattr(getattr(holder, "station", None), "name", "") or "the officer")
    return (
        f"You have the deck: it is not left for {place.name}. Hand it over first "
        f"(hand_over), or the captain takes it ('I have the deck'); the {name} with the deck "
        "keeps the deck."
    )


def _moved_line(person: Any, place_id: str) -> str:
    if place_id in DECK_PLACES:
        return f"{person.name} came on deck" + (
            ", to the quarterdeck." if place_id == "quarterdeck" else "."
        )
    if place_id == "tops":
        return f"{person.name} went aloft into the tops."
    p = PLACES[place_id]
    if p.below:
        return f"{person.name} went below to {p.name}."
    return f"{person.name} went to {p.name}."


def _within_liberty(world: Any, person: Any, verb: str, words: str, liberty: tuple) -> bool:
    """Whether a captive's move keeps to the places his parole gives him (the design's
    §3.2): the quarterdeck by day only."""
    if not liberty:
        return False
    low = " ".join(str(words or "").lower().split()).removeprefix("the ").strip()
    if verb == "go below":
        want = "cabin" if "cabin" in low else "gunroom"
    elif verb == "come on deck" or low in ("deck", "on deck", "upper deck", "quarterdeck"):
        want = "quarterdeck"
    elif verb == "go aloft":
        return False
    else:
        found = Places().find(low)
        if found is None and low in ("wardroom",):
            found = PLACES["gunroom"]
        want = found.id if found is not None else ""
    if want not in liberty:
        return False
    if want == "quarterdeck":
        light = getattr(getattr(world, "conditions", None), "light", None)
        if callable(light):
            try:
                light = light(world.clock.tick)
            except Exception:  # noqa: BLE001
                light = None
        if str(light or "").lower() == "night":
            return False
    return True


def go(world: Any, person: Any, verb: str, words: str = "") -> tuple[str, str, dict[str, Any]]:
    """`go below`, `come on deck`, `go to the <place>`, `go aloft` for the person who
    gives it: (the log's kind, its words, its data); OrderError in words for a place his
    duty does not allow, one that is none, or the place he is in already."""
    words = " ".join(str(words or "").split())
    if not person.aboard:
        if person.where == "shore":
            return _go_ashore_place(world, person, verb, words)
        raise OrderError(f"You are {place_words(person.where)}; wait until you are aboard.")
    confined = str(getattr(person, "confined_to", "") or "")
    liberty = tuple(getattr(person, "liberty", ()) or ())
    if confined and not _within_liberty(world, person, verb, words, liberty):
        # a prisoner (package 74, spec M7 §19): confined to his place by his parole or his
        # captor's word; the deck is not his to walk beyond the liberty his parole gives
        where = PLACES[confined].name if confined in PLACES else confined
        given = (
            " Your parole gives you "
            + ", ".join(PLACES[x].name for x in liberty if x in PLACES)
            + (" (the quarterdeck by day)." if "quarterdeck" in liberty else ".")
            if liberty
            else ""
        )
        raise OrderError(
            f"You are a prisoner, confined to {where}; the ship is not yours to walk about."
            f"{given} You may speak ('say to the captain: ...')."
        )
    in_boat = hull_of(world, getattr(person, "hull", None))
    to_a_boat = verb == "go to" and _names_a_boat(
        world, person, words.lower().removeprefix("the ").strip()
    )
    if in_boat is not None and is_boat_hull(in_boat) and not to_a_boat:
        # a boat has no cabin, no tops and no other deck (carried fault 167: `go below` in a
        # launch answered "The captain went below to his cabin"); `go to the barge` said in her
        # is `go_to_boat`'s to answer ("You are in the Amazon's launch already")
        raise OrderError(
            f"You are in {hull_name(in_boat)}: there is nowhere in her to go. "
            f"{home_from_the_boat(world, in_boat, person)}"
        )
    if person.occupied and person.task != WRITING:
        raise OrderError(f"You are at the {person.task}; it is not left for a walk about the ship.")
    if person.occupied and person.task == WRITING:
        # the captain's writing is his own to leave (package 65, step 6)
        world.people.free(person)
    if verb == "go below":
        place_id = "cabin" if "cabin" in words.lower() else _berth(person, world)
    elif verb == "come on deck":
        place_id = _on_deck(person, world)
    elif verb == "go aloft":
        place_id = "tops"
        why = _no_tops(world)
        if why is not None:
            raise OrderError(why)
    else:
        low = words.lower().removeprefix("the ").strip()
        if _names_a_boat(world, person, low):
            # `go to the boat` (package 82, item 4; `world.boats`): the boat manned as a hull
            # of the world and the person put aboard her, his station following
            from freesail.world import boats

            return boats.go_to_boat(world, person, low)
        if low in ("deck", "on deck", "upper deck"):
            place_id = _on_deck(person, world)
        elif low in ("below", "my berth", "berth"):
            place_id = _berth(person, world)
        else:
            found = Places().find(low)
            if found is None and low in ("wardroom", "the wardroom"):
                found = PLACES["gunroom"]
            ports = getattr(world, "dealings", None)
            port = ports.in_port() if ports is not None and ports.ports else None
            ashore = find_port_place(port, low) if port is not None else None
            if found is None and ashore is not None:
                raise OrderError(
                    f"{ashore.name[:1].upper()}{ashore.name[1:]} is ashore at {port.name}; "
                    "'go ashore' first, and the boat lands you at the quay."
                )
            if found is None:
                bare = _no_tops(world) is not None
                aboard = ", ".join(
                    p.name for p in PLACES.values() if p.aboard and not (bare and p.id == "tops")
                )
                raise OrderError(
                    f"'{words}' is no place aboard; the places are {aboard}. Say 'go to the "
                    "gunroom', 'go below', 'come on deck'."
                )
            if not found.aboard:
                if found.id == "shore":
                    raise OrderError("Say 'go ashore': the boat lands you at the quay.")
                raise OrderError(
                    f"{found.name[:1].upper()}{found.name[1:]} is not a place to walk to; "
                    "'go ashore' goes by the boat."
                )
            place_id = found.id
            why = _no_tops(world) if place_id == "tops" else None
            if why is not None:
                raise OrderError(why)
    why = _duty_allows(world, person, place_id)
    if why is not None:
        raise OrderError(why)
    why = _deck_kept(world, person, place_id)
    if why is not None:
        raise OrderError(why)
    if person.where == place_id or (place_id in DECK_PLACES and person.where == place_id):
        raise OrderError(f"You are {place_words(place_id)} already.")
    from_the_deck = person.where in DECK_PLACES or person.where in ALOFT_PLACES
    person.where = place_id
    person.up = place_id in DECK_PLACES or person.up
    text = _moved_line(person, place_id)
    if from_the_deck and PLACES[place_id].below and _is_her_captain(world, person):
        # to the gunroom or the sick berth as to his cabin (`People.captain_moves`)
        from freesail.world.reports import THE_OFFICERS_DECK, deck_as_the_captain_goes_below

        deck = deck_as_the_captain_goes_below(world)
        if deck != THE_OFFICERS_DECK:  # given, or nobody could take it: else the line as it was
            text = f"{text.rstrip('.')}; {deck}."
    return PERSON_MOVED, text, {"person": person.to_dict(), "place": place_id}


def _is_her_captain(world: Any, person: Any) -> bool:
    """Whether he is the captain of the ship he walks about in, and neither a visitor nor held."""
    people = world.people
    return person is people.captain and str(getattr(person, "hull", "") or "") in (
        "",
        str(people.hull_id),
    )


def _names_a_boat(world: Any, person: Any, low: str) -> bool:
    """Whether the words of `go to <the words>` name a boat of his ship's (package 82)."""
    from freesail.world.boats import BOAT_WORDS

    key = low.removeprefix("my ").removeprefix("her ").strip()
    if key in BOAT_WORDS:
        return True
    here = hull_of(world, getattr(person, "hull", None))
    spec = getattr(getattr(here, "ship", None), "spec", None) if here is not None else None
    for b in getattr(spec, "boats", None) or []:
        if key in (b.name.lower().removeprefix("the "), b.id.lower().replace("_", " ")):
            return True
    return False


def _go_ashore_place(
    world: Any, person: Any, verb: str, words: str
) -> tuple[str, str, dict[str, Any]]:
    """A person ashore moves among the port's places (`go to the market`)."""
    port = _port_of(world, person)
    if port is None:
        raise OrderError("You are ashore on the boat's errand; it brings you off again.")
    if str(getattr(person, "ashore_at", "") or "") == "agent_for_prisoners":
        # one landed a prisoner is in the agent's keeping (package 151, step 1): `go to` is a
        # captive's own verb for the places his parole gives him aboard, and ashore it walked
        # him out to the tavern, the player's person as a model's
        from freesail.world.captive import captive_words

        held = captive_words(world, person, None)
        if held:
            raise OrderError(held)
    if verb != "go to":
        raise OrderError(
            f"You are {ashore_words(world, person)}; 'come aboard' sends the boat for you."
        )
    found = find_port_place(port, words)
    if found is None:
        from freesail.world.boats import lying_for, step_into_her

        boat = lying_for(_game(world), person)
        said = " ".join(words.lower().replace("-", " ").split()).removeprefix("the ")
        if boat is not None and (
            said == "boat" or said in hull_name(boat).lower().replace("-", " ")
        ):
            # down the steps into the boat that lies there for him, and she stays where she is
            return step_into_her(_game(world), person, boat, home=False)
        names = ", ".join(p.name for p in port_places(port).values())
        raise OrderError(f"{port.name} has no '{words}'; its places are {names}.")
    if ashore_at(world, person) == found.id:
        raise OrderError(f"You are {ashore_place_words(found.id, port)} already.")
    person.ashore_at = found.id
    text = f"{person.name} went to {found.name} at {port.name}: {found.done}."
    return (
        PERSON_MOVED,
        text,
        {"person": person.to_dict(), "port": port.id, "ashore_at": found.id},
    )


def go_ashore(world: Any, person: Any) -> tuple[str, str, dict[str, Any]]:
    """`go ashore`: the boat lands him at the quay of the port she lies in, and comes back
    without him (spec M7b §14, "by the boat, at a port's reach")."""
    ports = getattr(world, "dealings", None)
    if not person.aboard:
        raise OrderError(f"You are {where_words(world, person)} already.")
    here = hull_of(world, getattr(person, "hull", None))
    if here is not None and is_boat_hull(here):
        from freesail.world.boats import step_ashore

        return step_ashore(_game(world), person, here)
    if person.mirror is not None and person is not world.people.captain:
        raise OrderError(
            f"You keep the reckoning, {person.name}; the master does not leave the ship."
        )
    aloft = str(getattr(person, "where", "") or "")  # by his own word, as `come on deck` reads
    if aloft in ALOFT_PLACES:
        # the boat is not reached from the tops (package 98, the lead's addition (c))
        raise OrderError(
            f"You are {place_words(aloft)}; come down on deck first ('come on deck') and then "
            "go ashore."
        )
    agents = getattr(world, "agents", None) or {}
    for name, harness in agents.items():
        st = getattr(harness, "station", None)
        if (
            st is not None
            and st.person == person.name
            and getattr(harness.agent, "deck", False)
            and name != "captain"
        ):
            raise OrderError(f"You have the deck as the {name}; hand it over before you go ashore.")
    seat = getattr(world, "player_seat", None)
    if (
        seat is not None
        and not seat.agent.released
        and seat.station.person == person.name
        and getattr(seat.agent, "deck", False)
    ):
        raise OrderError("You have the deck; hand it over before you go ashore.")
    if ports is None or not ports.ports:
        raise OrderError(
            "There is no shore within a boat's pull: the ship is not in a world with ports."
        )
    return ports.land_person(person)


def by_waterman(world: Any, person: Any) -> tuple[str, str, dict[str, Any]]:
    """`hire a waterman` (package 68, R-62): a shore boat between the ship and the
    quay of the port she lies at, her own boat away or not (`Ports.waterman`)."""
    ports = getattr(world, "dealings", None)
    if ports is None or not ports.ports:
        raise OrderError("There is no port, and no waterman to hire.")
    return ports.waterman(person)


def come_aboard(world: Any, person: Any) -> tuple[str, str, dict[str, Any]]:
    """`come aboard`: the boat sent for him from the ship lying at his port."""
    from freesail.world.boats import gone_down, lying_for, step_into_her

    if (boat := lying_for(_game(world), person)) is not None:
        return step_into_her(_game(world), person, boat, home=True)
    ports = getattr(world, "dealings", None)
    in_boat = hull_of(world, getattr(person, "hull", None)) if person.aboard else None
    if in_boat is not None and is_boat_hull(in_boat):
        return _home_in_the_boat(world, in_boat, person)
    if person.aboard:
        home_id = str(getattr(person, "home", "") or "")
        if home_id and str(getattr(person, "hull", "") or "") != home_id:
            # a visitor in another hull (package 82): her boat takes him home, where his
            # own ship lies within a boat's pull; else the words say the way
            home = hull_of(world, home_id)
            if home is not None and getattr(person, "paroled", None):
                from freesail.world.prizes import is_prize

                if is_prize(getattr(home, "vessel", None)):
                    # one released on his parole (road A): the boat took him back to the prize
                    raise OrderError(
                        f"You are aboard the {bare_name(hull_of(world, person.hull))} on your "
                        f"parole, and the {bare_name(home)} is your captor's prize: there is no "
                        "ship of yours to go back to. Whoever has you aboard may land you ('go "
                        "ashore' where she lies in a port) or carry you where he is bound."
                    )
            first = getattr(_game(world), "first_hull", None)
            if home is None and first is not None and str(first.id) == home_id and gone_down(first):
                # the game's first ship, gone down and given up (package 151's 583): the ships
                # session's refusal stands for her, as while she was not yet given up (641)
                raise OrderError(
                    f"The {hull_name(first)}, your own ship, has gone down: there is no ship to go "
                    f"back to. You are aboard the {hull_name(hull_of(world, person.hull))}."
                )
            if home is None:
                lost = lost_ship(world, home_id)
                if lost is not None:
                    raise OrderError(
                        f"You are aboard the {bare_name(hull_of(world, person.hull))}, and "
                        f"your own ship, the {lost['name']}, {lost['how']}: there is no ship "
                        "of yours to go back to. Whoever has you aboard may land you ('go "
                        "ashore' where she lies in a port) or carry you where he is bound."
                    )
                raise OrderError(
                    f"You are aboard the {hull_name(hull_of(world, person.hull))}; your own "
                    "ship has no hull on this sea to go back to."
                )
            if gone_down(home):
                raise OrderError(
                    f"The {hull_name(home)}, your own ship, has gone down: there is no ship to go "
                    f"back to. You are aboard the {hull_name(hull_of(world, person.hull))}."
                )
            if ports is None:
                raise OrderError("There is no boat here to take you back to your ship.")
            text, data = ports.send_boat_to(home, [person], [])
            return (
                "evolution.started",
                text,
                {"ship": home.id, "errand": "to_ship", "people": [person.id]} | data,
            )
        raise OrderError(f"You are aboard already, {place_words(person.where)}.")
    if person.where != "shore":
        raise OrderError(f"You are {place_words(person.where)}; the boat brings you aboard.")
    if getattr(person, "paroled", None):
        from freesail.world.prizes import is_prize

        home = hull_of(world, str(getattr(person, "home", "") or ""))
        if home is None or is_prize(getattr(home, "vessel", None)):
            # one released on his parole (road A): his ship is his captor's prize, or gone
            name = f"the {bare_name(home)}" if home is not None else "your own ship"
            raise OrderError(
                f"You are {ashore_words(world, person)} on your parole, and {name} is your "
                "captor's prize: there is no ship of yours to send a boat for you. You are "
                "free where you are until you are exchanged."
            )
    if ports is None or not ports.ports:
        raise OrderError("There is no ship's boat to send for you.")
    # the ship he came ashore from, where she lies there still, and else his own, or his own where
    # the first can send no boat
    why = None
    for hid in dict.fromkeys((person.left_hull, str(getattr(person, "home", "") or ""))):
        hull = hull_of(world, hid)
        port = hull.dealings.in_port() if hull is not None else None
        if port is not None and port.id == person.port:
            try:
                return hull.dealings.fetch_person(person)
            except OrderError as e:
                why = why or e
    if why is not None:
        raise why
    return ports.fetch_person(person)


def has_her(world: Any, boat: Any, person: Any) -> bool:
    """Whether a man in a manned boat has her: the one `settle_boat` wrote, and, where nobody
    is written (a boat manned in an older build's checkpoint), any man of her ship's."""
    who = boat_commander(world, boat)
    return (
        who == str(getattr(person, "name", "") or "") if who else _of_her_ship(world, boat, person)
    )


def home_from_the_boat(world: Any, boat: Any, person: Any) -> str:
    """The word that takes a man in a manned boat home, for a refusal that must name it."""

    ship = _her_ship(world, boat)
    late = late_ship(world, boat)[1]
    if ship is None and late:
        return (
            f"The {late} is gone, and no word takes you home to her: 'come alongside the "
            "<ship>' puts you aboard a ship in sight, and 'pull for the quay' takes her to a "
            "shore within a boat's pull."
        )
    if has_her(world, boat, person):
        return f"'come aboard' takes you back to the {bare_name(ship)}."
    who = boat_commander(world, boat) or "her coxswain"
    return (
        f"She is {who}'s to command: ask him to put you aboard your ship ('say ...'); from a "
        "ship's deck 'come aboard' takes you home."
    )


def _home_in_the_boat(world: Any, boat: Any, person: Any) -> tuple[str, str, dict[str, Any]]:
    """`come aboard` from a manned boat (carried fault 167; the standard's fourth point: a station
    always has a word that brings it home). It answered "She carries no boat: the ship's file lists
    none", the boat's own file being asked for a boat. For the man who commands his own ship's
    boat it is `come alongside`: she pulls for her ship and he is aboard her again. For a man
    carried in a boat another commands it is refused in words that say whose she is."""
    from freesail.world import boats

    if not has_her(world, boat, person):
        raise OrderError(f"You are in {hull_name(boat)}. {home_from_the_boat(world, boat, person)}")
    if not _of_her_ship(world, boat, person):
        raise OrderError(f"You are in {hull_name(boat)}, and she is not your own ship's boat.")
    text = boats.come_alongside(_game(world), boat, "")
    return "boat.alongside", text, {"boat": str(boat.id), "people": [person.id]}


# WHAT A MODEL IS TOLD WHEN ITS PERSON's OWN SHIP IS LOST WHILE HE IS OUT OF HER, and when its
# person is lost with the ship he is in (carried fault 216; the owner, 26 December 2026: "the
# station staying with the person with it, the station only ending if the person dies"). THE
# WORDS AT A PERSON's DEATH ARE THE OWNER's TO SETTLE, and both are kept here in one place: the
# builder's proposal, put to the owner through the lead before any play copy has them.
SHIP_LOST_WORDS = (
    "Your own ship, the {ship}, {how}. You were not in her: you are {where}, and your station "
    "is yours still, where you are. You have no ship to go back to; whoever has you aboard "
    "may land you or carry you where he is bound."
)
LOST_WITH_HER_WORDS = (
    "the {ship} {how} with {person} in her, and he is lost with her: a station ends when its "
    "person dies, and only then"
)
LOST_SHIPS_KEY = "lost_ships"  # on the registry: {her id: {"name", "tick", "how"}}


def lost_ship(world: Any, hull_id: str) -> dict[str, Any] | None:
    """What is kept of a ship that is no more, for the people of hers who are somebody still:
    her name, when and how she went. None for a hull that is on the sea, or was never one."""
    registry = getattr(_game(world), "registry", None)
    table = getattr(registry, "__dict__", {}).get(LOST_SHIPS_KEY) or {}
    return table.get(str(hull_id or ""))


def at_her_end(world: Any, vessel: Any, hull: Any) -> list[Any]:
    """A vessel gone from the world (`crews.release_done`): WHO OF HER COMPANY IS SOMEBODY STILL.
    Everyone of hers who was not in her (aboard another ship, ashore, in a boat) stays in the
    world, of a ship that is no more, where he is; a model that holds one is told his ship is
    gone, and so is the deck he stands on. Where she SANK, whoever was in her is lost with her,
    of whatever company, until a ship that goes down can be left by her boats (step 5): his
    station ends, the model told why. The company was discharged whole, wherever each man was,
    and no station was told anything. Returns those to keep in the registry."""
    from freesail.core.events import Severity

    game = _game(world)
    registry = getattr(game, "registry", None)
    hid = str(getattr(hull, "id", "") or "")
    if registry is None or not hid:
        return []
    company = list(registry.by_home.get(hid, ()))
    name = bare_name(hull)
    sunk = getattr(vessel, "sunk", None) is not None
    how = "has gone down" if sunk else "is gone from the sea"
    kept = [p for p in company if not getattr(p, "dead", False) and str(p.hull or "") != hid]
    if is_boat_hull(hull):
        return kept  # a boat hoisted in or lost: her people are moved or lost by that road
    if kept or sunk:
        registry.__dict__.setdefault(LOST_SHIPS_KEY, {})[hid] = {
            "name": name,
            "tick": int(game.clock.tick),
            "how": how,
        }
    if sunk:
        for p in [p for p in registry.aboard(hid) if not getattr(p, "dead", False)]:
            held = harness_of(game, p)
            if str(getattr(p, "home", "") or "") == hid:
                p.dead, p.hull, p.where = True, None, "lost"
            # ...one of ANOTHER ship's in her is lost with her by the people's own road at her
            # discharge (`People._others_in_her_at_her_end`, carried fault 561), which tells his
            # own deck who; his station, if one is held, is told here as hers are
            if held is not None:
                why = LOST_WITH_HER_WORDS.format(ship=name, how=how, person=p.name)
                held[1].stand_down(why, by="the sea")
    for p in kept:
        here = hull_of(game, getattr(p, "hull", None))
        where = where_words(game, p) if here is None else f"aboard the {bare_name(here)}"
        held = harness_of(game, p)
        if held is not None:
            words = SHIP_LOST_WORDS.format(ship=name, how=how, where=where)
            held[1].add_word(words, "your own ship is lost")
        if here is not None:
            here.record(
                Severity.NOTABLE,
                "person.ship_lost",
                f"The {name} {how}: {p.name}, of her, is aboard us still, with no ship of his "
                "own to go back to.",
                data={"person": p.name, "ship": hid, "sunk": sunk},
            )
    return kept


def boats_settled_at_load(world: Any) -> list[str]:
    """For the door that loads a checkpoint: a held station an older build left in its own ship's
    boat with a visitor's voice and no command of her (carried faults 167 and 478). Who has each
    manned boat is settled as the game is taken up, and the load says so; nothing where every
    boat has her commander written already."""
    from freesail.world.boats import ship_of

    game = _game(world)
    said: list[str] = []
    for boat in list((getattr(game, "hulls", None) or {}).values()):
        if not is_boat_hull(boat) or ship_of(game, boat) is None:
            continue
        was = boat_commander(game, boat)
        settle_boat(game, boat)
        now = boat_commander(game, boat)
        if now and now != was:
            said.append(
                f"{now} was in {hull_name(boat)} with no command of her, as an older build left "
                "him: she is his to command, and 'come aboard' takes him home."
            )
    return said


def in_no_boat_at_load(world: Any) -> list[str]:
    """For the door that loads a checkpoint: a person an older build left "in the boat" when it had
    taken another man for him (carried fault 303), and whom no boat has: every word was refused him.
    He is put aboard his own ship again, and the load says so."""
    registry = getattr(world, "registry", None)
    hulls = [h for h in (getattr(world, "hulls", None) or {}).values() if hasattr(h, "dealings")]
    out = []
    for p in list(registry.persons()) if registry is not None else ():
        home = hull_of(world, str(getattr(p, "home", "") or ""))
        if p.aboard or p.where != "boat" or getattr(p, "dead", False) or home is None:
            continue
        him = (None, str(home.id))
        if any(h.dealings.has_in_a_boat(p.id, him) for h in hulls):
            continue
        put_aboard(world, p, home, by="the load", said=False)
        out.append(
            f"{p.name} was in no boat and no ship: an older build had left him so when a boat "
            f"took another man in his place. He is aboard the {hull_name(home)} again."
        )
    return out


def with_no_captain_at_load(world: Any) -> list[str]:
    """For the door that loads a checkpoint: a ship whose rules' captain an older build left marked
    as held (carried fault 425). A model captain had let his station go aboard another ship, and
    his own was not told (carried fault 391, mended since where it is let go), so that nobody
    commanded her: beside the player, on a lee shore, she was aground within the day. He is told
    here, and the load says so; her log has no line of it, which no replay would make again.

    What tells her from a ship that is held is whether anybody has her captain's station for his
    post now, wherever he is (`own_post`): one away on a visit has it, and so has one paused, or
    silent, or who has lent his deck, whose own marks these are not."""
    from freesail.agents.agent import CAPTAIN
    from freesail.agents.harness import harnesses_of

    hulls = getattr(world, "hulls", None) or {}
    seats = [h for _hull, h in harnesses_of(world)]
    seats += [s for h in hulls.values() if (s := h.__dict__.get("player_seat")) is not None]
    posts = [own_post(s) for s in seats if not s.agent.released]
    held = {str(ship) for ship, station in posts if station.name == CAPTAIN}
    out = []
    for hid, hull in hulls.items():
        cap = getattr(hull, "captain", None)
        if cap is None or not getattr(cap, "seated", False) or str(hid) in held:
            continue
        cap.seated = cap.stand_in = cap.station_paused = False
        then = (
            "The rules-based captain has her again."
            if cap.active
            else "The station may be taken again."
        )
        out.append(
            f"The {hull_name(hull)}'s captain's station was let go in an older build, which left "
            f"it marked as held, and nobody commanded her. {then}"
        )
    return out


def with_a_captain_at_load(world: Any) -> list[str]:
    """...and the other way about (carried faults 433 and 439): a ship whose captain's station a
    model has, and her rules' captain marked by an older build otherwise than this one marks him.
    He was not told of a captain seated again (carried fault 381, mended since at the seating), and
    till the first order he traded with that captain's purse; or he was marked as held while that
    captain was away aboard another ship, and nobody commanded her. Every station held is told of
    again here as play tells him of it (`Harness._sync_captain`), and the load says so where that
    moved his marks: in a game of this build's it moves none. Her log has no line of it. One who
    has the station no longer, a prize's old captain who is our prisoner, is not taken to hold her.

    The marks are the same where the station was let go and he rightly commands her: it is asked of
    the seats, as above, so that the two never speak of one ship. The player's own seat never marks
    him, in this build or before it, and is not looked at."""
    from freesail.agents.agent import CAPTAIN
    from freesail.agents.harness import harnesses_of

    out = []
    for _hull, h in list(harnesses_of(world)):
        if h.agent.released or not h.started:
            continue
        ship, post = own_post(h)
        hers = hull_of(world, ship)
        cap = getattr(hers, "captain", None)
        if post.name != CAPTAIN or cap is None:
            continue
        seated, stood_in = cap.seated, cap.stand_in
        h._sync_captain()
        if (cap.seated, cap.stand_in) == (seated, stood_in) or (seated and not cap.active):
            continue
        if not cap.seated:
            # he has not her station, though it was his: a prize's old captain, our prisoner
            alone = "" if stood_in else ", and nobody commanded her"
            has = " The rules-based captain has her." if cap.active else ""
            out.append(
                f"The {hull_name(hers)}'s captain's station was marked by an older build as held "
                f"by one who has it no longer{alone}.{has}"
            )
            continue
        said = f"The {hull_name(hers)}'s captain's station is held, and an older build left it "
        if not cap.active:
            out.append(f"{said}marked as held by nobody. It is marked as held now.")
            continue
        if not seated:
            was = "as held by nobody, so that the rules-based captain went on with her business. He"
        elif not stood_in:
            was = "so that nobody commanded her. The rules-based captain"
        else:
            was = "as if its holder had not the deck. The rules-based captain"
        till = "while her captain is away" if is_a_visitors(h.station) else "till the first order"
        now = (
            f"stands in now {till}, and neither trades nor sails her from port"
            if cap.stand_in
            else "stands aside now"
        )
        out.append(f"{said}marked {was} {now}.")
    return out


# ---------------------------------------------------------------------------
# A person moved between hulls (package 82; `docs/design/Design-BoatAndPersonAboard.md` §2)
# ---------------------------------------------------------------------------


def hull_of(world: Any, hull_id: str | None, kept: bool = False) -> Any:
    """A hull of the one world by her id, or None (ashore, in a boat, a hull not made, or the
    game's first hull gone from the sea: `hulls.gone`, whose object is kept and is answered
    only to one who asks for it `kept`)."""
    if not hull_id:
        return None
    hulls = getattr(world, "hulls", None) or {}
    hull = hulls.get(str(hull_id))
    if hull is not None and not kept:
        from freesail.world.hulls import gone

        if gone(hull):
            return None
    return hull


def hull_name(hull: Any) -> str:
    return str(getattr(getattr(hull, "ship", None), "name", "") or getattr(hull, "id", "") or "")


def bare_name(hull: Any) -> str:
    """A hull's name to be said after "the": a boat's carries its own article ("the Nancy's jolly
    boat"), and "aboard the the Nancy's jolly boat" was served for it (carried fault 167)."""
    return hull_name(hull).removeprefix("the ")


def is_boat_hull(hull: Any) -> bool:
    """Whether a hull is a ship's boat manned as a hull (package 82, item 4): her file has oars."""
    ship = getattr(hull, "ship", None)
    return getattr(getattr(ship, "spec", None), "oars", None) is not None


def seat_of_person(world: Any, person: Any) -> tuple[Any, Any] | None:
    """(the hull it is on, the player's seat) when the player holds a station through a
    seat whose person is `person`, on any hull of the game (package 82, item 2); None
    otherwise."""
    name = str(getattr(person, "name", "") or "")
    for hull in list((getattr(world, "hulls", None) or {}).values()):
        seat = getattr(hull, "player_seat", None)
        if seat is None or seat.agent.released:
            continue
        named = str(getattr(seat.station, "person", "") or "")
        if named == name:
            return hull, seat  # his voice, or his own station made for him by name
        if named:
            continue  # a station that names another (package 82b: never by the holder)
        try:
            holder = hull.stations.holder(seat.station.name)
        except Exception:  # noqa: BLE001  (a muster that cannot run binds nobody)
            holder = None
        if holder is person:
            return hull, seat
    return None


def harness_of(world: Any, person: Any) -> tuple[Any, Any] | None:
    """(the hull it is in, the harness) of the station a person holds through a door, on
    any hull of the game (package 82: a harness lives where its person is); None when no
    model holds him. A station that names its person is his by that name alone (package
    82b): the binding's holder of a hull is read through the people of the hull whose block
    is running, so while his boat's arrival runs in his own hull's block another hull's
    "captain" read as him, and her captain's harness was carried into the visitor's station
    (one harness at two stations; the owner's notes of 2026-11-01 and 11-05)."""
    from freesail.agents.harness import harnesses_of

    name = str(getattr(person, "name", "") or "")
    for hull, h in harnesses_of(world):
        if getattr(h.agent, "released", False) or not h.started:
            continue  # one that a replay has made and not seated yet is held by nobody
        named = str(getattr(h.station, "person", "") or "")
        if named == name:
            return hull, h
        if named:
            continue
        stations = getattr(hull, "stations", None)
        try:
            holder = stations.holder(h.station.name) if stations is not None else None
        except Exception:  # noqa: BLE001  (a people's build that cannot run binds nobody)
            holder = None
        if holder is person:
            return hull, h
    return None


def visitor_words(station: Any, home: Any, host: Any) -> str:
    """A visitor's station in words (package 82b, item 2; `Design-DoorAndVisitor.md` §3): his
    own station's name, his ship's and his host's, "officer of the watch, of the Raven,
    aboard the Amazon". `station` a `Station` or its name, `home` and `host` hulls or names."""
    from freesail.agents.agent import station_name

    words = station_name(str(getattr(station, "name", station) or ""))
    of = hull_name(home) if not isinstance(home, str) else home
    at = hull_name(host) if not isinstance(host, str) else host
    # a boat's name has its own article ("aboard the the nancy's jolly boat", carried fault 167)
    at = at[4:] if at.lower().startswith("the ") else at
    return f"{words}, of the {of}, aboard the {at}"


def visitor_name(world: Any, person: Any, host: Any, home_station: Any = None) -> str:
    """The station a visitor holds in `host` (package 82b, item 2): `visitor_words` as a
    station's key, lower-case as every station's name is, from his own station at home
    (`home_station`); his voice's name (package 67's, his own name) when he holds none.
    Never a station of the host's own, nor one that a prefix of it names: the comma follows
    his station's words. One function for the binding, the unbinding and the replay."""
    from freesail.world.seats import _voice_name

    if home_station is None or not str(getattr(home_station, "name", home_station) or ""):
        return _voice_name(person)
    home = hull_of(world, getattr(person, "home", "")) or str(getattr(person, "home", "") or "")
    return " ".join(visitor_words(home_station, home, host).lower().split())


def visitor_forms(name: str) -> tuple[str, ...]:
    """The words a visitor's station is addressed by in the host's sentences, as the
    sentences' `normalise` gives them (a comma spaced): his station's whole name, with its
    commas or without, and "<his station> of the <his ship>" (package 82b, item 2); none for
    a name that is not a visitor's."""
    if ", of the " not in name or ", aboard the " not in name:
        return ()
    station, _, rest = name.partition(", of the ")
    ship = rest.rpartition(", aboard the ")[0]
    whole = name.replace(",", " , ")
    short = f"{station} of the {ship}"
    forms = (whole, name.replace(",", ""), f"{station} , of the {ship}", short)
    return tuple(" ".join(f.split()) for f in forms)


def visiting_station(hull: Any, person: Any, policy: Any = None, home_station: Any = None) -> Any:
    """The station a visitor holds in a hull not his own (the design's §2): his voice, a
    station of the passenger's kind named by his own station, his ship and hers (package
    82b: `visitor_name`; his own name where he holds no station at home), bound to him
    quietly for as long as he is in her; he reads her deck as a passenger reads it and
    gives none of her orders."""
    import dataclasses

    from freesail.agents.agent import VISITOR_DOMAIN
    from freesail.world.seats import VOICE_ACTOR, VOICE_KIND, voice_station

    name = visitor_name(hull.world, person, hull, home_station)
    stations = hull.stations
    if stations.holder(name) is not person:
        stations.bind(name, person, kind=VOICE_KIND, quiet=True, actor=VOICE_ACTOR)
    station = voice_station(hull, name, policy)
    from freesail.agents.agent import PERSON_WORDS

    # the brief in the code's words alone (package 117): the person, his role and both
    # ships' names are the game's, and go in the situation (`visitor_where`)
    brief = VISITOR_BRIEF.format(person=PERSON_WORDS)
    return dataclasses.replace(station, brief=brief, domain=VISITOR_DOMAIN)


def seat_of_a_prize_gone(world: Any, person: Any) -> None:
    """The seat of a prize's captain whose prize is gone while he is out of her, he being of his
    own ship again: no post of the prize's, which is none now, nor the one he left to take her,
    which is nobody's (the lead's nudge 559). In his own ship he is told that he has none
    (`station_without_a_post`), and in another he is a visitor by his own name."""
    held = [x for x in (harness_of(world, person), seat_of_person(world, person)) if x is not None]
    for hull, seat in held:
        if getattr(seat, "_home", None) is None or not is_a_visitors(seat.station):
            continue
        was_name = str(seat.station.name)
        seat.no_post = True
        policy = getattr(seat, "policy", None)
        if str(hull.id) == str(person.home):
            station = station_without_a_post(hull, person, policy)
        else:
            station = visiting_station(hull, person, policy, own_post(seat, person)[1])
        seat.move_to(hull, station, seat._home)
        _unbind_visit(hull, person, f"{person.name} is a prize's captain no longer", was_name)


def station_without_a_post(hull: Any, person: Any, policy: Any = None) -> Any:
    """The station of a man aboard his own ship whose post in her another holds: his voice there,
    by his own name (package 67's), and no post of hers, nor a visitor's."""
    import dataclasses

    from freesail.agents.agent import PERSON_WORDS
    from freesail.world.seats import VOICE_ACTOR, VOICE_KIND, _voice_name, voice_station

    name = _voice_name(person)
    if hull.stations.holder(name) is not person:
        hull.stations.bind(name, person, kind=VOICE_KIND, quiet=True, actor=VOICE_ACTOR)
    brief = WITHOUT_A_POST_BRIEF.format(person=PERSON_WORDS)
    return dataclasses.replace(voice_station(hull, name, policy), brief=brief)


def visitor_where(hull: Any, station: Any) -> str:
    """Where a visitor is and whose he is, for the situation's first line (package 117):
    "the lieutenant of the Raven, aboard the Amazon as a visitor"; "" for a station that is
    no visitor's. Read from the world at each brief, so the names are those of the moment."""
    commands = commands_her_boat(station)
    if not is_a_visitors(station) and not commands:
        return ""
    try:
        person = hull.stations.holder(station.name)
    except Exception:  # noqa: BLE001  (a hull with no stations binds nobody)
        person = None
    if person is None:
        return ""
    world = getattr(hull, "world", hull)
    home = hull_of(world, getattr(person, "home", ""))
    role = str(getattr(person, "role", "") or "a person")
    of = hull_name(home) if home is not None else "his own ship"
    if is_boat_hull(hull):
        # in a boat (carried fault 167): hers to command, or whose she is to command
        return f"{role} of the {of}, {in_the_boat_words(world, hull, person, commands)}"
    if is_a_prisoners(station):
        return f"{role} of the {of}, a prisoner aboard the {bare_name(hull)}"
    return f"{role} of the {of}, aboard the {hull_name(hull)} as a visitor"


def in_the_boat_words(world: Any, boat: Any, person: Any, commands: bool) -> str:
    """Where a man in a manned boat is and whose she is to command, for the lines that tell him
    (carried fault 167): "in the Nancy's jolly boat, in command of her"; "in the Nancy's jolly
    boat, which Mr Bradley commands"; "in the Nancy's jolly boat, in her coxswain's charge"."""
    if commands:
        return f"in {hull_name(boat)}, in command of her"
    who = boat_commander(world, boat)
    if who and who != str(getattr(person, "name", "") or ""):
        return f"in {hull_name(boat)}, which {who} commands"
    return f"in {hull_name(boat)}, in her coxswain's charge"


def record_of(world: Any, boat: Any) -> Any:
    """THE ONE DOOR TO THE RECORD OF A MANNED BOAT (carried fault 584): her ship's record of her
    while she has a ship (`Dealings.boat`, which names her hull), and her own after, which went
    with her when her ship ended (`boat_without_her_ship`). None for a hull with neither. Who
    commands her, and whatever else is asked of her record, is asked here: a record for each boat
    (the page's A1) changes what stands behind this door and not its readers."""
    own = getattr(boat, "__dict__", {}).get("own_record")
    if own is not None:
        return own
    state = getattr(getattr(_her_ship(world, boat), "dealings", None), "boat", None)
    if state is not None and str(getattr(state, "hull", "") or "") == str(getattr(boat, "id", "")):
        return state
    return None


def _her_ship(world: Any, boat: Any) -> Any:
    """The hull of the ship a manned boat is of; None once her ship has ended and her record is
    her own (from the moment of the ending, a tick before the ship's hull leaves the world)."""
    from freesail.world.boats import ship_of

    if getattr(boat, "__dict__", {}).get("own_record") is not None:
        return None
    return ship_of(_game(world), boat)


def late_ship(world: Any, boat: Any) -> tuple[str, str]:
    """The id and the name of the ship a boat was of, who is on the sea no more; ("", "") for a
    boat whose ship swims, and for a hull that was never a ship's boat."""
    kept = getattr(boat, "__dict__", {})
    sid = str(kept.get("boat_of") or "")
    if not sid or kept.get("own_record") is None:
        return "", ""
    return sid, str(kept.get("late") or "ship")


def boat_commander(world: Any, boat: Any) -> str:
    """The name of the man who commands a manned boat (`BoatState.commander`, written by
    `settle_boat`), "" where nobody in her who gives orders has her."""
    return str(getattr(record_of(world, boat), "commander", "") or "")


def boat_without_her_ship(world: Any, ship: Any, her: str, sank: bool) -> None:
    """A SHIP ENDS WITH HER BOAT MANNED AND AWAY (carried fault 584; the owner's first check,
    "if a player or station ends up aboard a boat from being sunk, can they actually control
    that boat?"). Her record of the boat goes with the boat (`record_of`); who has her is
    settled among all in her; and the boat's deck is told, once: that the ship is gone, which
    boat this is, who is in her, who has her, and what serves from here."""
    from freesail.core.events import Severity

    game = _game(world)
    state = getattr(getattr(ship, "dealings", None), "boat", None)
    boat = (getattr(game, "hulls", None) or {}).get(str(getattr(state, "hull", "") or ""))
    registry = getattr(game, "registry", None)
    if boat is None or registry is None or not is_boat_hull(boat):
        return
    boat.__dict__["own_record"] = state
    boat.__dict__["late"] = her
    gone = "has gone down" if sank else "is gone from these waters"
    inside = [p for p in registry.aboard(str(boat.id)) if not getattr(p, "dead", False)]
    who = [p.name for p in inside if str(getattr(p, "home", "") or "") != str(boat.id)]
    with_whom = f"; in her: {', '.join(who)}" if who else ""
    was = str(getattr(state, "commander", "") or "")
    state.commander = ""  # settled anew among all in her, and said here
    settle_boat(world, boat)
    has = str(getattr(state, "commander", "") or "")
    hers = f"{has} has her" if has else "she is in her coxswain's charge"
    boat.record(
        Severity.URGENT,
        "boat.ship_gone",
        f"The {her} {gone}. This is {hull_name(boat)}, a boat of no ship now{with_whom}; {hers}. "
        "'pull for' a sail, a point or the quay; 'come alongside the <ship>' puts her people "
        "aboard a ship in sight.",
        data={"ship": str(getattr(ship, "id", "")), "sank": sank, "was": was, "commander": has},
    )


def _game(world: Any) -> Any:
    """The one World behind a hull's façade (`hulls` and `registry` are the World's)."""
    from freesail.world.hulls import Hull

    root = world
    while isinstance(root, Hull):
        root = root.world
    return root


def commands_her_boat(station: Any) -> bool:
    """Whether a station is that of one who commands his own ship's boat (`agent.BOAT_DOMAIN`)."""
    from freesail.agents.agent import BOAT_DOMAIN

    return getattr(station, "domain", None) == BOAT_DOMAIN


def commanding_station(hull: Any, person: Any, policy: Any = None, home_station: Any = None) -> Any:
    """The station of one who commands his own ship's boat (carried fault 167; the design's §2:
    "in his own ship's boat he is her commander"): bound and named as a visitor's is, so that the
    binding, the unbinding, the save and the replay are the visitor's own roads, and with the
    boat's whole surface (`agent.BOAT_DOMAIN`) where a visitor has a passenger's reach."""
    import dataclasses

    from freesail.agents.agent import BOAT_DOMAIN, PERSON_WORDS

    station = visiting_station(hull, person, policy, home_station)
    brief = BOAT_BRIEF.format(person=PERSON_WORDS)
    return dataclasses.replace(station, brief=brief, domain=BOAT_DOMAIN)


def _of_her_ship(world: Any, boat: Any, person: Any) -> bool:
    """Whether a man is of the company of the ship a manned boat belongs to."""

    ship = _her_ship(world, boat)
    if ship is None and late_ship(world, boat)[0]:
        return True  # her ship gone, whoever is in her is of the boat (carried fault 584)
    return ship is not None and str(getattr(person, "home", "") or "") == str(ship.id)


def station_let_go_or_taken(seat: Any) -> None:
    """A station let go (stood down, opted out, its door gone) or taken again while its person is
    in a manned boat: who has her is settled again. It was settled only when somebody MOVED, so a
    captain's station stood down in his boat left his mate told that "Mr Bradley commands" her,
    refused her oars, and told to ask a man nobody held to put him aboard (the ships session's
    must on d0947089, 26 December 2026)."""
    hull = getattr(seat, "world", None)
    if hull is not None and is_boat_hull(hull):
        settle_boat(hull, hull)


def settle_boat(world: Any, boat: Any) -> None:
    """WHO COMMANDS A MANNED BOAT, settled each time anybody goes into her or leaves her, and each
    time a station in her is let go or taken again (`station_let_go_or_taken`; carried fault 167).
    Of the men of her own ship in her who give orders (one a model or the player holds
    at a station, and the player's own person at the prompt), the senior by their ship's muster has
    her: his station in her is her commander's (`commanding_station`). Every other held station in
    her, a junior of her ship or a man of another, is carried: a visitor's, told whose she is.
    Written in her record's `BoatState.commander` (`record_of`), and said in the boat's log when
    it changes. HER SHIP GONE (carried fault 584), whoever in her gives orders may have her: her
    late ship's people first, then the others."""
    from freesail.core.events import Severity
    from freesail.world import knowledge

    game = _game(world)
    ship = _her_ship(world, boat)
    registry = getattr(game, "registry", None)
    late = late_ship(world, boat)[0]
    if (
        (ship is None and not late)
        or registry is None
        or str(boat.id) not in (getattr(game, "hulls", None) or {})
    ):
        return
    inside = [p for p in registry.aboard(str(boat.id)) if not getattr(p, "dead", False)]
    seats = {}
    for p in inside:
        held = harness_of(game, p) or seat_of_person(game, p)
        if held is not None and held[0] is boat:
            seats[id(p)] = held[1]
    try:
        player = knowledge.the_player(game)
    except Exception:  # noqa: BLE001  (a world whose people cannot be read)
        player = None
    of = str(ship.id) if ship is not None else late
    company = list(registry.company(of))
    if ship is None:
        # HER SHIP IS GONE (carried fault 584; the owner's first check): whoever in her gives
        # orders may have her, her late ship's people first by their muster, then the others
        # as the world lists them; before her coxswain, who has her where nobody does
        company += [p for p in registry.persons() if not any(p is q for q in company)]
    hers = [
        p
        for p in inside
        if (ship is None or str(getattr(p, "home", "") or "") == of)
        and (id(p) in seats or p is player)
    ]

    def seniority(p: Any) -> int:
        return next((i for i, q in enumerate(company) if q is p), len(company))

    commander = min(hers, key=seniority, default=None)
    for p in inside:
        seat = seats.get(id(p))
        if seat is None or getattr(seat, "_home", None) is None:
            continue
        post = own_post(seat, p)[1]
        policy = getattr(seat, "policy", None)
        if p is commander and not commands_her_boat(seat.station):
            station = commanding_station(boat, p, policy, post)
        elif p is not commander and commands_her_boat(seat.station):
            station = visiting_station(boat, p, policy, post)
        else:
            continue
        was_name = str(seat.station.name)
        if station.name != was_name:
            # a station an older build named with the boat's article doubled (carried fault
            # 478: taken up by its checkpoint): carried to its name as it is now
            seat.move_to(boat, station, seat._home)
            _unbind_visit(boat, p, f"{p.name} has her", was_name)
            continue
        seat.station = seat.agent.station = station  # the same name: her `agents` hold it still
        if hasattr(seat, "_told"):
            seat._told = None  # his next sample says the station as it is now
    state = record_of(world, boat)
    if state is None:
        return
    name = str(getattr(commander, "name", "") or "")
    was = str(getattr(state, "commander", "") or "")
    if name == was:
        return
    state.commander = name
    if name and not was:
        return  # the first to have her: `go_to_boat` says that he takes her
    if name and was:
        said = f"{name} has her: {was} commands her no longer."
    elif any(str(getattr(p, "name", "") or "") == was for p in inside):
        said = f"{was}'s station is let go, and nobody at a station has her: she is in her "
        said += "coxswain's charge."
    else:
        said = f"{was} has left her: she is in her coxswain's charge."
    boat.record(Severity.NOTABLE, "boat.commanded", said, data={"commander": name, "was": was})


# A visitor's brief (package 82): what a model whose person is aboard another ship has and
# has not there, in the consent brief's voice; the station's kind is the passenger's. Since
# package 117 in the code's words alone: "your own ship" and "the ship you are aboard" where
# it named both, the person by `agent.PERSON_WORDS`, the names in the situation.
_TWO_WAYS_TO_STOP = (
    "Two ways to stop, which are not one another:\n"
    "- Stand down: stand_down(note). The game is saved, your note is journaled, and the "
    "station is released.\n"
    "- Withdraw: the token, or opt_out, as said above.\n\n"
    "Candour: say what you see and what you do; an order refused is a refusal in words."
)
VISITOR_BRIEF = (
    "You are {person}, aboard another ship as a visitor: your station has gone with you "
    "from your own ship, and here you have a passenger's reach and no more. You read every "
    "reading and every query of the ship you are aboard ('where am I' says where you stand), "
    "speak and ask by the deck's conversation, give and take what lies before you, keep your "
    "journal, stand by until an event or a bell, and leave. You give no order of her deck, "
    "and none of your own ship's from here: hail her, make a signal or send a letter. Your "
    "own station on your own ship stands bound to you meanwhile; 'come aboard' sends the boat "
    "of the ship you are aboard to take you home where your own ship lies within a boat's "
    "pull, and your station is yours again with its whole surface when you are aboard her. "
    "There is no deck at this station.\n\n" + _TWO_WAYS_TO_STOP
)

# The brief of one who commands his own ship's boat (carried fault 167; the design's §2), in the
# visitor's form: what he has in her, the word that takes him home, the two ways to stop.
BOAT_BRIEF = (
    "You are {person}, in your own ship's boat, and she is yours to command as the senior "
    "officer in her: your station has gone down into her with you. Her coxswain steers and her "
    "people pull at your word: the oars ('out oars', 'give way', 'easy all', 'lie on your "
    "oars', 'boat your oars'), 'pull for <a point, a bearing, the ship, the shore, a sail in "
    "sight>', the mast and the lug ('step the mast', 'set the lug'), the helm ('steer "
    "<course>'), the hail, and 'come alongside the <ship>' to go aboard another. 'come aboard' "
    "takes you home: she pulls for your own ship, and alongside her you are aboard again at "
    "your own station with its whole surface. You read every reading and every query of the "
    "boat ('where am I' says where she lies), speak and ask by the conversation, keep your "
    "journal, and stand by until an event or a bell. No order of your ship's deck is yours "
    "from the boat: hail her. There is no deck at this station.\n\n" + _TWO_WAYS_TO_STOP
)


# ...and one who is aboard his own again, and has no post in her
WITHOUT_A_POST_BRIEF = (
    "You are {person}, aboard your own ship and without a post in her: the station you left, as "
    "you were given another ship's, is yours no longer. You read every reading and every query "
    "of her ('where am I' says where you stand), speak and ask by the deck's conversation, keep "
    "your journal, stand by until an event or a bell, and leave. No order of her deck is yours "
    "to give until you have a post in her: a station that nobody holds is had by asking for it "
    "at your door. There is no deck at this station.\n\n" + _TWO_WAYS_TO_STOP
)


def is_a_visitors(station: Any) -> bool:
    """Whether a station is a visitor's voice in a ship not his own, and no post of hers: a
    visitor's, and a prisoner's, who is held where he is and has no post there either."""
    from freesail.agents.agent import PRISONER_DOMAIN, VISITOR_DOMAIN

    return getattr(station, "domain", None) in (VISITOR_DOMAIN, PRISONER_DOMAIN)


def is_a_prisoners(station: Any) -> bool:
    """Whether a station is that of one taken prisoner with his ship (`agent.PRISONER_DOMAIN`)."""
    from freesail.agents.agent import PRISONER_DOMAIN

    return getattr(station, "domain", None) == PRISONER_DOMAIN


# WHAT A MODEL IS TOLD AT THE MOMENT ITS PERSON IS MADE A PRISONER (carried fault 257). THE OWNER's
# WORDS TO SETTLE, AND SETTLED: proposed by the builder on 26 December 2026, sent back by the owner
# ("We should include in the statement that freedom is possible and that the confinement is not
# interminable. This also included in the design, such that a station taken prisoner can actually
# be freed either by the ship being retaken or the captive being freed by other means."), revised,
# and approved the same day, word for word: "Yes, the revised words are approved, and the routes to
# freedom as well, as proposed." NO WORD OF IT IS CHANGED WITHOUT THE OWNER, THROUGH THE LEAD. It is
# served to a model only in a build that has the captor's release on parole (the lead's ruling:
# so that it is true of an ordinary game the first time it is served); its clause on the exchange
# and the cartel rests on the director's forms until the exchange by the agent ashore is built.
TAKEN_PRISONER_WORDS = (
    "Your ship is taken. {captor} has possession of her, and you are a prisoner{where}. This "
    "is the game's doing and not a fault of yours or of your station. It is not without end, "
    "and freedom is possible: you are a prisoner no longer if your ship is retaken, by her "
    "people rising or by a ship of your own nation; and a prisoner whom his captor lands at a "
    "port is in the keeping of the agent for prisoners there, from whom he may be exchanged or "
    "sent home in a cartel. Your station is yours still, as a prisoner's: you may speak and be "
    "spoken to, and you give no order of any ship. If your captor asks your parole and you give "
    "it, you have the liberty of his cabin, his gunroom, and his quarterdeck by day. You are "
    "free to leave the station now, or at any time after, by stand_down, and nothing is held "
    "against a station that does; if you stay, you are told what a prisoner where you are held "
    "would see and hear."
)
# WHAT A HELD PRISONER IS TOLD WHEN HIS CAPTOR OFFERS HIM HIS RELEASE ON PAROLE, and when he is
# released (package 151, step 1, road A). Both are said to a model, so both are the owner's to
# settle through the lead: proposed by the builder on 26 December 2026 (the first revised at the
# lead's ruling: what silence does, and that he may be asked again), and IN NOTHING NAMED UNTIL
# THE OWNER's YES.
RELEASE_ASKED_WORDS = (
    "{captain} offers you your release on your parole: give your word not to serve again until "
    "you are exchanged, and you are put {where} a free man. 'say to the captain: I give my "
    "parole' takes it; 'say to the captain: I refuse' keeps you as you are. He waits a quarter "
    "of an hour. If you say nothing in that time you stay a prisoner as you are, nothing is held "
    "against you for it, and he may ask you again; a refusal closes nothing either."
)
RELEASED_ON_PAROLE_WORDS = (
    "You are released on your parole and are a prisoner no longer: you are {where}, free. You "
    "have given your word not to serve again until you are exchanged: until then you take no "
    "post and give no order in a ship of your nation, and such an order is refused you in "
    "words. Your ship is still your captor's prize, so there is no ship of yours to go back to. "
    "Your station is yours, a free man's voice in your own name."
)
# ...and when his ship is his own people's again
FREED_WORDS = (
    "Your ship is retaken: she is her own people's again, you are a prisoner no longer, and "
    "your own station is yours again with its whole surface."
)

# A prisoner's brief, in the visitor's form, for a station seated again while its person is held
PRISONER_BRIEF = (
    "You are {person}, a prisoner: your ship is taken, and your station has gone with you into "
    "your captor's hands. You have a passenger's reach where you are confined and no more: you "
    "read what a man held there could read ('where am I' says where you are and how you are "
    "held), speak and ask by the conversation, go where your parole gives you liberty, keep "
    "your journal, stand by until an event or a bell, and leave. You give no order of any "
    "ship. You leave your captor where he lands you, by a cartel, by an exchange, or when your "
    "ship is retaken; no word of your own frees you. There is no deck at this station.\n\n"
    + _TWO_WAYS_TO_STOP
)


def prisoners_station(hull: Any, person: Any, policy: Any = None, home_station: Any = None) -> Any:
    """The station of one taken prisoner with his ship (carried fault 257): bound and named as a
    visitor's is in the hull he is held in (his own ship a prize, or his captor), so that the
    binding, the save and the replay are the visitor's own roads, with a prisoner's reach and a
    prisoner's words."""
    import dataclasses

    from freesail.agents.agent import PERSON_WORDS, PRISONER_DOMAIN

    station = visiting_station(hull, person, policy, home_station)
    brief = PRISONER_BRIEF.format(person=PERSON_WORDS)
    return dataclasses.replace(station, brief=brief, domain=PRISONER_DOMAIN)


def made_prisoner(world: Any, hull: Any, person: Any, captor: str = "") -> bool:
    """A model's station kept with its person as he is made a prisoner in `hull` (carried fault
    257; the owner's note 3: "Stations should not be stood down when taken prisoner"). It was
    stood down ("taken in the prize"), and the captain's was left at the prize's captain's
    station, which is her prize master's from that moment: the model of the captain who struck
    commanded his captor's prize. The station becomes a prisoner's where he is held, the post he
    had kept for his release (`_home`), and the model is told so at once and that it may leave
    (`TAKEN_PRISONER_WORDS`). True where a station was kept. The player's own seat is not this
    function's: it is stood down as it was, and the prompt goes with the player's person."""
    held = harness_of(world, person)
    if held is None:
        return False
    _from, h = held
    if is_a_prisoners(h.station):
        return False
    post = own_post(h, person)
    was_name = str(getattr(h.station, "name", "") or "")
    h.move_to(hull, prisoners_station(hull, person, h.policy, post[1]), h._home or post)
    if _from is not None and _from is not hull:
        _unbind_visit(_from, person, f"{person.name} is a prisoner", was_name)
    place = PLACES[person.where].name if person.where in PLACES else ""
    where = f", confined to {place} of the {bare_name(hull)}" if place else ""
    words = TAKEN_PRISONER_WORDS.format(captor=captor or "Your captor", where=where)
    h.add_word(words, "your ship is taken, and you are a prisoner")
    return True


def freed_in_her(world: Any, hull: Any, person: Any) -> bool:
    """A prisoner's station his own again as his ship is her own people's (retaken, restored, her
    prisoners risen): the post he had, bound again where the taking unbound it, and the model told
    (`FREED_WORDS`). True where a station came home."""
    held = harness_of(world, person)
    if held is None or not is_a_prisoners(held[1].station):
        return False
    from_hull, h = held
    home = h._home
    if home is None or str(home[0]) != str(hull.id) or from_hull is not hull:
        return False
    was_name = str(h.station.name)
    own = home[1]
    stations = getattr(hull, "stations", None)
    taken = (getattr(hull, "agents", None) or {}).get(own.name, h) is not h
    if taken:
        return False  # another has his post: he stays as he is, a voice in her
    if stations is not None and not stations.aboard(own.name):
        try:
            stations.bind(own.name, person, quiet=True)
        except ValueError:
            return False
    h.move_to(hull, own, None)
    _unbind_visit(hull, person, f"{person.name} is a prisoner no longer", was_name)
    h.add_word(FREED_WORDS, "your ship is retaken")
    return True


def freed_on_parole(world: Any, person: Any, where: str) -> bool:
    """A prisoner's station a free man's voice as he is released on his parole (road A): the
    visitor's reach where he is, by the name it has (a prisoner's station is named as a visitor's
    is, so nothing of the save's keys moves), and the model told (`RELEASED_ON_PAROLE_WORDS`).
    True where a station was told."""
    import dataclasses

    from freesail.agents.agent import PERSON_WORDS, VISITOR_DOMAIN

    held = harness_of(world, person)
    if held is None:
        return False
    hull, h = held
    if is_a_prisoners(h.station):
        brief = VISITOR_BRIEF.format(person=PERSON_WORDS)
        station = dataclasses.replace(h.station, brief=brief, domain=VISITOR_DOMAIN)
        agents = getattr(hull, "agents", None)
        if isinstance(agents, dict) and agents.get(h.station.name) is h:
            agents[station.name] = h
        h.station = station
        h.agent.station = station
    h.add_word(RELEASED_ON_PAROLE_WORDS.format(where=where), "you are released on your parole")
    return True


def own_post(seat: Any, person: Any = None) -> tuple[str, Any]:
    """(the ship's id, the station) of the post a seat's man has in his own ship: a harness's, or
    the player's seat's. A STATION IS ITS SHIP'S POST (the lead's nudges 511, 530 and 556): one
    who visits keeps the post he came from (`_home`); one who went into a prize as her captain is
    hers from then on, and it is HER post he keeps on a visit, to our ship as to any other, though
    `_home` has the station he was first seated at, by which a save seats him (`Harness.save`). A
    prize's captain whose prize is gone has none (`no_post`): his own name in his ship."""
    import dataclasses

    from freesail.agents.agent import captain as captain_station
    from freesail.world.seats import _voice_name

    home = getattr(seat, "_home", None)
    here = str(getattr(seat.world, "id", "") or "")
    if home is None:
        return here, seat.station
    if person is None:
        named = str(getattr(seat.station, "person", "") or "")
        registry = getattr(seat.world, "registry", None)
        everyone = registry.persons() if registry is not None else ()
        person = next((p for p in everyone if p.name == named), None)
    if not is_a_visitors(seat.station) and str(getattr(person, "home", "") or here) == here:
        return here, seat.station
    if getattr(seat, "no_post", False) and person is not None:
        return str(home[0]), dataclasses.replace(home[1], name=_voice_name(person))
    his = hull_of(seat.world, str(getattr(person, "home", "") or ""))
    if his is not None and str(his.id) != str(home[0]):
        stations = getattr(his, "stations", None)
        if stations is not None and stations.holder("captain") is person:
            return str(his.id), captain_station(getattr(seat, "policy", None), world=his)
    return home


def station_with_its_person(harness: Any) -> bool:
    """A station let go, by a stand-down or a client gone, put where it is to be taken again
    (carried fault 318). A STATION IS ITS SHIP'S POST (the lead's ruling of 24 December 2026, nudge
    511): it goes with its man while he is on a visit and holds the post still, a visitor's in the
    ship he is in and his own again at home; where he has left her company for another's (a prize
    master, a man turned over) or another is bound to it, it is in his ship, for whoever holds it.
    Held, it goes with him; let go, it stayed where it was, and whoever was seated at it next had a
    visitor's voice with nobody at it, and every order was refused. Asked as he comes aboard
    (`put_aboard`), and at a reseating for a save that has such a station already. Which ship's post
    a station is, is told by the station and not by where its holder came from (nudge 521): a
    prize's captain's is the prize's, though her prize master had another ship's watch before, and
    it stays in her. False, and nothing moved, where it is there already, he is in no ship, or a
    station of the name is held."""
    if getattr(harness, "_home", None) is not None and not is_a_visitors(harness.station):
        return False
    was = harness.world
    here = str(getattr(was, "id", "") or "")
    home_id, own = own_post(harness)
    registry = getattr(was, "registry", None)
    named = str(getattr(harness.station, "person", "") or "")
    everyone = registry.persons() if registry is not None else ()
    person = next((p for p in everyone if p.name == named), None)
    post = hull_of(was, str(home_id))
    if person is None or post is None:
        return False
    stations = getattr(post, "stations", None)
    # (one turned over to another ship holds no post of his old one: `Stations.holder`)
    his = stations is not None and stations.holder(own.name) is person
    if his and not person.aboard:
        return False
    hull = hull_of(was, str(person.hull or "")) if his else post
    if hull is None or str(hull.id) == here:
        return False
    was_name = str(harness.station.name)
    at_home = hull is post
    station = own if at_home else visiting_station(hull, person, harness.policy, own)
    if station.name in (getattr(hull, "agents", None) or {}):
        return False
    # what he was seated as is kept while he has another ship's post, for the save (`own_post`)
    seated_as = getattr(harness, "_home", None) or (home_id, own)
    harness.move_to(hull, station, None if at_home and seated_as[0] == home_id else seated_as)
    harness._let_go_at = (here, was_name)
    if not his:
        why = f"the {own.name} is the {hull_name(post)}'s"
    else:
        why = f"{person.name} is in the {hull_name(hull)}{' again' if at_home else ''}"
    _unbind_visit(was, person, why, was_name)
    return True


def _what_he_let_go_follows(world: Any, person: Any) -> None:
    """A station of his let go, which nobody holds, goes where he does (carried fault 318)."""
    from freesail.agents.harness import harnesses_of

    for _hull, h in list(harnesses_of(world)):
        named = str(getattr(h.station, "person", "") or "")
        if h.agent.released and named == person.name:
            station_with_its_person(h)


def _unbind_visit(hull: Any, person: Any, why: str, name: str = "") -> None:
    """A visitor's voice unbound from the hull he left (its harness taken out first, so
    that the unbinding stands nobody down), by the name it was bound under there (package
    82b: the station's name before the move; his own name's voice when none is given)."""
    from freesail.world.seats import VOICE_KIND, _voice_name

    name = name or _voice_name(person)
    stations = getattr(hull, "stations", None)
    if stations is None or not stations.aboard(name) or stations.kind_of(name) != VOICE_KIND:
        return
    from freesail.agents.agent import there

    agents = getattr(hull, "agents", None)
    if isinstance(agents, dict) and there(agents.get(name)) is not None:
        # (one a replay has made ahead under that name is not there yet: carried fault 595)
        return  # a model holds the voice by a seat of its own: not this move's to end
    stations.unbind(name, why=why, quiet=True)


# -- LEAVING A HULL: the mover's two other hands (package 151, H2) ---------------------------------
#
# `put_aboard` below is the one function for a person's coming INTO a hull. His going OUT of one
# was written by hand wherever it happened, in three shapes, some thirty times: into the boat of
# an errand, landed at a place of a port, and aboard his own ship again from the shore. Each is
# one function here, the only writer of its kind of move, and each answers what he was, so that
# an order refused after it puts him back by `put_back` (the standard cases' second playing, case
# 8: a refused boat left a man "in the boat" for good).


def _was(person: Any) -> tuple[Any, ...]:
    return (person.hull, person.where, person.left_hull, person.port, person.ashore_at)


def put_back(person: Any, was: tuple[Any, ...]) -> None:
    """A move undone: he is where he was, hull, place and all."""
    person.hull, person.where, person.left_hull, person.port, person.ashore_at = was


def put_in_the_boat(person: Any) -> tuple[Any, ...]:
    """Into the boat of an errand (the ship's boat away, or a waterman's): out of every hull,
    "in the boat", the place of the shore he stood at let go; the ship he left is kept on him
    (`left_hull`). Returns what he was, for `put_back`."""
    was = _was(person)
    person.aboard = False
    person.where = "boat"
    person.ashore_at = ""
    return was


def put_ashore(person: Any, port: Any, place: str = "quay") -> tuple[Any, ...]:
    """Landed at a place of a port (`places.port_places`): out of every hull, ashore there.
    Returns what he was, for `put_back`."""
    was = _was(person)
    person.aboard = False
    person.where = "shore"
    person.port = str(getattr(port, "id", port))
    person.ashore_at = place
    return was


def put_home(person: Any, place: str = "deck") -> tuple[Any, ...]:
    """Aboard his OWN ship again from the shore or the boat, by the boat: in her, at the place.
    One who comes aboard a ship not his own, or whose station or prompt is still in the ship he
    was visiting, comes by `put_aboard`, which brings them with him. Returns what he was."""
    was = _was(person)
    person.aboard = True
    person.where = place
    return was


def put_aboard(
    world: Any,
    person: Any,
    hull: Any,
    place: str = "quarterdeck",
    *,
    seat: str = "follows",
    why: str = "",
    by: str = "",
    said: bool = True,
) -> tuple[str, str, dict[str, Any]]:
    """**One function for every change of a person's hull** (package 82; the design's §2):
    by the boat alongside another ship, by boarding (the deck won), by capture (74's
    captive) or by the director's word. His whereabouts hers (`Person.hull`, his place in
    her, nothing of the shore); a station he holds through a door goes with him (`seat`
    "follows": the harness carried into her as his voice there, or as his own station
    again when she is his home; "stands down": stood down with `why`, the handover's rule,
    for a captive); his own station on his home hull stands bound to him meanwhile. Said
    in her log (notable, `person.aboard`, with the hull he came from) and in the log of the
    hull he left (routine, `person.moved`) when `said`. Returns the arrival's (kind, text,
    data)."""
    from freesail.core.events import Severity

    hid = str(getattr(hull, "id", "") or "")
    was = hull_of(world, getattr(person, "hull", None))
    was_where = str(getattr(person, "where", "") or "")
    if was is hull:
        return "person.aboard", f"{person.name} is aboard the {bare_name(hull)} already.", {}
    whence = ""
    if was is not None:
        came_from = hull_name(was)  # "the Amazon's launch" carries its own article
        the = "" if came_from.lower().startswith("the ") else "the "
        whence = f" from {the}{came_from}"
    elif was_where in ("boat", "cutter"):
        home = hull_of(world, getattr(person, "home", ""))
        whence = f" from the {hull_name(home)}'s boat" if home is not None else " from the boat"
    elif was_where == "shore":
        whence = " from the shore"
    person.hull = hid
    person.where = place
    person.port = None
    person.ashore_at = ""
    held = harness_of(world, person)
    if held is not None:
        from_hull, h = held
        if seat == "stands down":
            h.stand_down(why or f"put aboard the {bare_name(hull)}", by=by or "the handover")
        else:
            home_id = str(getattr(person, "home", "") or "")
            was_name = str(getattr(h.station, "name", "") or "")
            if hid == home_id and h.visiting:
                # home again: his own station his, the voice he held unbound where he was
                own_id, own_station = own_post(h, person)
                taken = (getattr(hull, "agents", None) or {}).get(own_station.name, h) is not h
                h.no_post = h.no_post or taken
                if not h.no_post:
                    h.move_to(hull, own_station, None if own_id == h._home[0] else h._home)
                else:
                    # another has his post, and he has none: it is free to whoever asks for it
                    # when it is let go (the lead's nudges 530 and 546). No order brings a man
                    # home so with his seat still held but from a prize that is gone
                    h.move_to(hull, station_without_a_post(hull, person, h.policy), h._home)
                if from_hull is not None and str(getattr(from_hull, "id", "")) != own_id:
                    _unbind_visit(
                        from_hull,
                        person,
                        f"{person.name} went aboard the {_aboard_name(world, from_hull, hull)}",
                        was_name,
                    )
            elif hid != home_id:
                # a visitor: his voice in her, his own station kept for his return
                post = own_post(h, person)
                station = visiting_station(hull, person, h.policy, post[1])
                if is_a_prisoners(h.station):
                    # a prisoner carried into another hull is a prisoner there (fault 257)
                    station = prisoners_station(hull, person, h.policy, post[1])
                h.move_to(hull, station, h._home or post)  # in a boat: `settle_boat` below
                if from_hull is not None and str(getattr(from_hull, "id", "")) != post[0]:
                    _unbind_visit(
                        from_hull,
                        person,
                        f"{person.name} went aboard the {_aboard_name(world, from_hull, hull)}",
                        was_name,
                    )
    else:
        _what_he_let_go_follows(world, person)
    seated = seat_of_person(world, person)
    if seated is not None:
        # the player's seat goes with its person as a harness does (package 82, item 2)
        from_hull, s = seated
        if seat == "stands down":
            s.stand_down_quietly(why or f"put aboard the {bare_name(hull)}")
        else:
            home_id = str(getattr(person, "home", "") or "")
            was_name = str(getattr(s.station, "name", "") or "")
            if hid == home_id and s.visiting:
                own_id, own_station = own_post(s, person)
                s.move_to(hull, own_station, None if own_id == s._home[0] else s._home)
                if from_hull is not None and str(getattr(from_hull, "id", "")) != own_id:
                    _unbind_visit(
                        from_hull,
                        person,
                        f"{person.name} went aboard the {_aboard_name(world, from_hull, hull)}",
                        was_name,
                    )
            elif hid != home_id:
                post = own_post(s, person)
                station = visiting_station(hull, person, home_station=post[1])
                s.move_to(hull, station, s._home or post)
                if from_hull is not None and str(getattr(from_hull, "id", "")) != post[0]:
                    _unbind_visit(
                        from_hull,
                        person,
                        f"{person.name} went aboard the {_aboard_name(world, from_hull, hull)}",
                        was_name,
                    )
    data = {
        "person": person.name,
        "ship": hid,
        "from": str(getattr(was, "id", "") or ""),
        "by": by,
    }
    text = f"{person.name} came aboard{whence}."
    for boat in (was, hull):
        if boat is not None and is_boat_hull(boat):
            settle_boat(world, boat)  # who commands her now (carried fault 167)
    _drivers_follow(world, person, hull)
    if said:
        left = was
        if left is None and was_where in ("boat", "cutter"):
            left = hull_of(world, getattr(person, "home", ""))  # from his ship's boat
        if left is not None and left is not hull:
            # the ship he went aboard as the deck he left names her (the lead's nudge 290; my
            # reader's finding 3: "Mr Harvey went aboard the X" of a brig never spoken)
            from freesail.world.boats import _called_hull, ship_of

            game = _game(world)
            if is_boat_hull(hull) and ship_of(game, hull) is left:
                # into her own boat, by her name; her deck's lookout had made the boat out as
                # "the sail" ("Mr Bowen went aboard the sail", the owner's cutter of 24 December)
                went = f"{person.name} went down into {hull_name(hull)}."
            elif is_boat_hull(left) and ship_of(game, left) is hull:
                went = f"{person.name} went aboard the {bare_name(hull)}."  # the boat's own ship
            else:
                went = f"{person.name} went aboard the {_called_hull(world, left, hull)}."
            left.record(
                Severity.ROUTINE,
                PERSON_MOVED,
                went,
                data={"person": person.to_dict(), "ship": hid},
            )
        hull.record(Severity.NOTABLE, "person.aboard", text, data=data)
    return "person.aboard", text, data


def _drivers_follow(world: Any, person: Any, hull: Any) -> None:
    """The prompt follows the player's person's body (decision 62; package 65, step 4):
    when he is the player's one person (`knowledge.players_person`) and his hull changes,
    the drivers follow him into it, as `boats.follow_boat` has them follow him into the
    boat: a routine line `hull.followed` of her log, a consequence of his order and never
    a driver's input, so that a replay moves it the same. The owner's `follow` stands for
    his own choice."""
    from freesail.world import knowledge
    from freesail.world.hulls import Hull

    root = world
    while isinstance(root, Hull):
        root = root.world  # the one World behind a façade (`followed` is the World's)
    hulls = getattr(root, "hulls", None)
    if not isinstance(hulls, dict) or str(getattr(hull, "id", "")) not in hulls:
        return
    try:
        his, player = knowledge.players_person(root), knowledge.the_player(root)
    except Exception:  # noqa: BLE001  (a world whose people cannot be read)
        his = player = None
    if his is not person or getattr(root, "followed", None) == hull.id:
        if player is person:
            root.went_into(str(hull.id))  # written down, whichever ship is followed
        return
    root.follow_him(str(hull.id))
    # a sleeping hull he goes aboard is woken (package 60, the lead's second reading of
    # 4dda3dfe, item 3): followed she is stepped, and asleep she sailed on with her file's
    # sail set and no anchor down; woken by the trunk's wake, and where her far body rode at
    # an anchor laid at it whole (`command.laid_at_her_anchor`, the cut's ruling 3: this is
    # where a ship he takes up asleep is woken, before his order)
    vessel = getattr(hull, "vessel", None)
    sleeping = getattr(vessel, "crew", None)
    if vessel is not None and sleeping is not None and not sleeping.awake and not vessel.done:
        from freesail.world.command import woken_at_her_anchor

        woken_at_her_anchor(root, vessel)
    with root.as_hull(hull):
        root.record(
            Severity.ROUTINE,
            "hull.followed",
            f"The drivers follow {person.name} aboard the {bare_name(hull)}: her readings are his.",
            data={"ship": str(hull.id), "person": person.name},
        )


def where_am_i(world: Any, person: Any) -> str:
    """Where a person is, for the reading `where am I` (package 82): aboard his own hull
    and his place; aboard another as a visitor, hers named; in a boat; ashore at his port's
    place."""
    if person is None:
        return "nobody is named at your station, and nobody is anywhere"
    if not getattr(person, "aboard", True):
        if person.where == "shore":
            return ashore_words(world, person)
        home = hull_of(world, getattr(person, "home", ""))
        whose = f"the {hull_name(home)}'s " if home is not None else "the "
        return f"in {whose}boat" if person.where == "boat" else place_words(person.where)
    here = hull_of(world, getattr(person, "hull", None))
    if here is not None and is_boat_hull(here):
        # in a boat manned as a hull (package 82, item 4): hers named, the oars' or the
        # lug's state, and the coxswain's mark
        from freesail.physics.oars import oars_of

        oars = oars_of(here.ship)
        how = oars.words() if oars is not None else "under oars"
        mark = dict(getattr(oars, "pulling_for", {}) or {})
        for_words = ""
        if mark.get("fast"):
            for_words = f", made fast alongside {mark.get('name') or 'the ship'}"
        elif mark.get("landed"):
            for_words = ", on the beach" if mark.get("beach") else ", at the quay"
        elif mark.get("alongside"):
            # her own ship, or another as her people name her (the lead's nudge 290)
            # (a mark of an older save has no name for her: the ship)
            other = mark.get("name") if mark.get("board") else None
            for_words = f", pulling for {other or 'the ship'}"
        elif mark.get("quay"):
            for_words = ", pulling for the quay"
        elif mark:
            for_words = f", pulling for {mark.get('name') or 'the mark'}"
        return f"in {hull_name(here)}, {how}{for_words}"
    people = getattr(here, "people", None) if here is not None else getattr(world, "people", None)
    try:
        place = people.effective_place(person) if people is not None else person.where
    except Exception:  # noqa: BLE001  (a world whose people cannot be read)
        place = getattr(person, "where", "")
    words = place_words(place) if place else "aboard"
    home_id = str(getattr(person, "home", "") or "")
    if here is not None and (getattr(person, "confined_to", "") or getattr(person, "liberty", ())):
        # a prisoner aboard her (package 74, the design's §3.1): his state and his own ship
        from freesail.world.captive import state_words

        home = hull_of(world, home_id) if home_id and str(here.id) != home_id else None
        of = f", of the {hull_name(home)}" if home is not None else ""
        return f"aboard the {hull_name(here)}, {words}, {state_words(world, person)}{of}"
    if here is not None and home_id and str(here.id) != home_id:
        home = hull_of(world, home_id)
        of = f", of the {hull_name(home)}" if home is not None else ""
        lost = lost_ship(world, home_id) if home is None else None
        if lost is not None:
            of = f", of the {lost['name']}, which {lost['how']}"
        # his station there, by its own name, his ship's and hers (package 82b, item 2)
        held = harness_of(world, person) or seat_of_person(world, person)
        station = ""
        if held is not None and isinstance(getattr(held[1], "_home", None), tuple):
            if not getattr(held[1], "no_post", False):
                post = own_post(held[1], person)[1]
                whose = home or (lost["name"] if lost is not None else home_id)
                station = f", standing as the {visitor_words(post, whose, here)}"
        return f"aboard the {hull_name(here)}, {words}, a visitor{of}{station}"
    if here is not None:
        return f"aboard the {hull_name(here)}, {words}"
    return words


def _aboard_name(world: Any, deck: Any, hull: Any) -> str:
    """The ship he went aboard, as the deck he left names her (`boats.called`)."""
    from freesail.world.boats import _called_hull

    return _called_hull(world, deck, hull) if deck is not None else hull_name(hull)
