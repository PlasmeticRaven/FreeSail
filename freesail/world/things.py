"""Things (spec M7b §17a; package 53b): the people's sibling, a thing with a name, a
description and where it is, and nothing more.

A thing is made from words as a person is: by the director's or the owner's `aboard:`
order (`aboard: a sealed packet, on the cabin table`; `aboard: a cask of brandy, in the
hold`; `freesail.world.orders`) or by the scenario's `things:` list ("a sealed packet, in
the captain's keeping, from the Custom House"). Where it is, is one of three: a person's
**keeping** (it is his, and goes where he goes: aboard, in the boat, ashore at the
counting house), a **place** aboard of §14's (`places.PLACES`: the cabin, the hold, ...)
with the words of its spot in it ("on the table"), or a **place ashore** at a port (the
quay, the counting house) with its spot; and a thing thrown overboard is over the side.
No weight, size or value is kept until a system needs one: the cargo's tons stay the
hold's, and a thing's price is a transaction's that names it.

It is kept by the people's machinery less their needs and their mouths: the registry is
the World's `People` (`People.things`), saved whole in a checkpoint and made again by a
replay from the order or the scenario that made it and the free lines that moved it
(`freesail.orders.free`). It shows in the people's reading ("Mr Veale, clerk: ashore at
Plymouth, at the counting house, a sealed packet in his keeping"), in the places' ("In
the cabin: a sealed packet on the table"), in the places ashore and in the truth; a world
with no thing in it reads as it did.

**Reach** (spec M7b §17a, after §14's earshot): a person reaches a thing in his keeping, or
lying where he is (aboard, in his place or within earshot of it on the open deck; ashore,
at the same place of the same port). A thing is never put into the keeping of a person a
model or the player holds, nor taken out of it, but by that holder's own act: what is
handed to him lies before him for his own hand, and the director leaves a thing where the
holder can take it and says so.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from freesail.world.places import PLACES, earshot, find_port_place, place_words

__all__ = [
    "GONE",
    "OVERBOARD",
    "Thing",
    "ThingWordsError",
    "find",
    "held_by",
    "keeper_of",
    "kept_by",
    "lying_aboard",
    "lying_ashore",
    "make",
    "name_words",
    "place_of",
    "read_where",
    "reach_why",
    "the_words",
    "things_of",
    "where_words",
]

# A thing thrown over the side: gone from the ship and the shore, kept in the registry so
# that the truth and a replay know what became of it.
OVERBOARD = "overboard"
# A thing destroyed by a person's act (package 100: burnt, torn up): gone from the ship and
# the shore, kept in the registry with how it went (`Thing.gone`), as a thing thrown over the
# side is, so that the truth and a replay know what became of it.
GONE = "gone"
# The nouns of a paper, which may be burnt or torn up (package 100); a letter is one whatever
# its name says.
PAPER_HEADS = frozenset(
    {
        "letter",
        "letters",
        "packet",
        "paper",
        "papers",
        "note",
        "dispatch",
        "despatch",
        "dispatches",
        "despatches",
        "bill",
        "chart",
        "commission",
        "orders",
        "book",
        "list",
        "warrant",
        "pass",
        "certificate",
        "manifest",
        "journal",
        "log",
        "map",
        "plan",
        "sketch",
        "card",
        "page",
        "leaf",
        "bundle",
    }
)
# A thing lying in the ship's boat (package 68; the cold review's D8): aboard while she is
# at the booms, landed on the quay when she goes ashore (`ports._land_and_take_off`).
IN_THE_BOAT = "boat"
_IN_THE_BOAT = re.compile(r"^(?:in|into)\s+(?:the\s+)?(?:ship's\s+)?boat$", re.I)

# The words a thing's name may open with, which `the_words` turns to 'the'.
_ARTICLES = ("a ", "an ", "some ", "one ", "the ")
# The places aboard a thing may be put in, by the words the places are said in, longest
# first ('sail room' before 'room'; the boat, the shore and the pilot's cutter are not).
_PLACE_WORDS: tuple[tuple[str, str], ...] = tuple(
    sorted(
        (
            [(p.name.removeprefix("the "), p.id) for p in PLACES.values() if p.aboard]
            + [("great cabin", "cabin"), ("wardroom", "gunroom"), ("waist", "deck")]
        ),
        key=lambda x: -len(x[0]),
    )
)
# A spot's first word: the preposition that puts a thing in, on or under something.
_SPOT_LEAD = re.compile(
    r"^(?:in|on|under|beneath|behind|inside|into|upon|onto|at|by|beside)\b", re.I
)
_KEEPING = (
    re.compile(r"^(?:in|into)\s+(?:the\s+)?keeping\s+of\s+(?P<who>.+)$", re.I),
    re.compile(r"^in\s+(?P<who>.+?)['’]s\s+keeping$", re.I),
    re.compile(r"^(?:kept|held|carried)\s+by\s+(?P<who>.+)$", re.I),
)
_ASHORE = re.compile(r"^ashore(?:\s+(?:at|in)\s+(?P<port>.+))?$", re.I)
# 'at the counting house at Plymouth', 'on the quay at Falmouth'
_PLACE_AT_PORT = re.compile(
    r"^(?:at|in|on)\s+(?:the\s+)?(?P<pp>.+?)\s+(?:at|of)\s+(?P<port>[\w' -]+)$", re.I
)
_AT_PORT_PLACE = re.compile(r"^(?:at|in|on)\s+(?:the\s+)?(?P<pp>.+)$", re.I)

WHERE_FORMS = (
    "'in the captain's keeping', 'in the keeping of Mr Veale', 'in the hold', 'on the cabin "
    "table', 'ashore at Plymouth, at the counting house'"
)


class ThingWordsError(ValueError):
    """Words that make or move no thing, in words."""


@dataclass
class Thing:
    """A thing aboard or ashore: its name as said ('a sealed packet'), a description (the
    rest of the words that made it: 'from the Custom House'), and where it is: in a
    person's keeping (`keeper`, his id), or lying in a place (`place`: a place aboard,
    'shore' with its `port` and `ashore_at`, or `OVERBOARD`) at a spot said in words
    (`spot`: 'on the table'). Nothing more."""

    id: str
    name: str
    description: str = ""
    keeper: str = ""
    place: str = ""
    spot: str = ""
    port: str | None = None
    ashore_at: str = ""
    # the hull it lies in, when its place is aboard or in her boat (package 84, step 2; the
    # world's one registry of things): None in a keeping, ashore or over the side
    hull: str | None = None
    # the home hull of the person who keeps it (package 84, step 4): a person's id is his
    # company's ("master", "s001"), and two hulls have a master each, so the keeper is the
    # one of that home; "" for a thing kept from before, or by a person of the world's own
    keeper_home: str = ""
    # a thing with words (package 100): a letter's text as written, its writer's name, the
    # addressee in words ("the port admiral") and the person they name where they name one of
    # the people (his id and home hull), the stamp of its writing, whether it is sealed and
    # whether its seal is broken (which shows), and how it went when it is gone ("burnt");
    # each a plain class default, so that a thing of a checkpoint from before reads as it did
    words: str = ""
    author: str = ""
    to: str = ""
    to_id: str = ""
    to_home: str = ""
    written: str = ""
    sealed: bool = False
    broken: bool = False
    gone: str = ""

    @property
    def is_letter(self) -> bool:
        """Whether the thing is a letter (package 100): it has words or an addressee."""
        return bool(self.words or self.to)

    @property
    def the(self) -> str:
        """'the sealed packet' for 'a sealed packet'."""
        return the_words(self.name)

    @property
    def head(self) -> str:
        """The thing's noun, its name's last word ('packet'); a letter's is 'letter',
        whatever its name says ('a letter to the port admiral')."""
        if self.is_letter:
            m = _LETTER_NOUN.search(self.name)
            return m.group(0).lower() if m is not None else "letter"
        words = _key(self.name).split()
        return words[-1] if words else ""

    @property
    def is_paper(self) -> bool:
        """Whether the thing is a paper, to be burnt or torn up (package 100)."""
        if self.is_letter:
            return True
        words = _key(self.name).split()
        return bool(words) and (words[-1] in PAPER_HEADS or words[0] in PAPER_HEADS)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {"id": self.id, "name": self.name}
        for k in ("description", "keeper", "place", "spot", "port", "ashore_at"):
            v = getattr(self, k)
            if v:
                d[k] = v
        # a letter's (package 100), only where it has them, so that a thing of before
        # digests as it did; never its words, which are its reader's (`letter_words`)
        for k in ("author", "to", "written", "sealed", "broken", "gone"):
            v = getattr(self, k)
            if v:
                d[k] = v
        return d


def name_words(t: Thing) -> str:
    """A thing's name as it is listed (package 100): a letter's seal shows ('a letter to
    the port admiral, sealed', '..., its seal broken'); any other thing's name as it is."""
    if t.broken:
        return f"{t.name} with its seal broken"
    if t.sealed and t.is_letter:
        low = t.name.lower()
        for a in ("a ", "an ", "one ", "the "):
            if low.startswith(a) and "sealed" not in low:
                return f"{t.name[: len(a)]}sealed {t.name[len(a) :]}".replace(
                    "an sealed", "a sealed"
                )
        return t.name if "sealed" in low else f"{t.name}, sealed"
    return t.name


def letter_words(t: Thing) -> str:
    """A letter as its reader reads it (package 100): its direction, its hand, its date and
    its words ('The letter from Mr Veale to the captain, written 10 June, 10:05: "..."')."""
    head = the_words(t.name)
    head = head[:1].upper() + head[1:]
    if t.author and " from " not in t.name.lower():
        head += f", in {t.author}'s hand"
    if t.written:
        head += f", written {t.written}"
    words = t.words.strip()
    if not words:
        return f"{head}: it is blank."
    return f'{head}: "{words}"'


def seen_words(world: Any, t: Thing) -> str:
    """A thing as it is seen when looked at (package 100): its name, its description, a
    letter's direction and seal, and where it is; never a letter's words."""
    parts = [t.name]
    if t.description:
        parts.append(t.description)
    if t.is_letter:
        if t.to and " to " not in t.name.lower():
            parts.append(f"directed to {t.to}")
        if t.author and " from " not in t.name.lower():
            parts.append(f"in {t.author}'s hand")
        if t.broken:
            parts.append("its seal broken")
        elif t.sealed:
            parts.append("sealed")
        else:
            parts.append("open")
    return ", ".join(parts) + f"; {where_words(world, t)}"


def the_words(name: str) -> str:
    """A thing's name with 'the' for its article ('the sealed packet')."""
    low = name.lower()
    for a in _ARTICLES:
        if low.startswith(a):
            return "the " + name[len(a) :]
    return name if low.startswith("the ") else f"the {name}"


def _key(words: str) -> str:
    t = str(words).lower().replace("’", "'")
    t = "".join(c if c.isalnum() or c in " '" else " " for c in t)
    t = " ".join(t.split())
    for a in (*_ARTICLES, "my ", "his ", "her ", "this ", "that ", "your ", "our "):
        if t.startswith(a):
            t = t[len(a) :]
            break
    return t


# ---------------------------------------------------------------------------
# The registry
# ---------------------------------------------------------------------------


def things_of(world: Any) -> list[Thing]:
    """The world's things, in the order made (`People.things`; none for a checkpoint
    from before, and none at all where the world keeps no people)."""
    people = getattr(world, "people", None)
    if people is None:
        return []
    if not getattr(people, "_built", True) and getattr(world.scenario, "things", None):
        _ = people.all  # the scenario's things are made with the people, at their muster
    things = getattr(people, "things", None)
    if things is None:
        things = []
        people.things = things
    return things


def keeper_of(world: Any, thing: Thing) -> Any:
    """The person who keeps the thing, or None."""
    if not thing.keeper:
        return None
    people = getattr(world, "people", None)
    if people is None:
        return None
    everyone = getattr(people, "everyone", None) or people.all  # every hull's (step 2)
    return next((p for p in everyone if _keeps(thing, p)), None)


def _keeps(thing: Thing, person: Any) -> bool:
    """Whether `person` is the thing's keeper: his id, and his home hull where the thing
    knows it (step 4)."""
    if not thing.keeper or person.id != thing.keeper:
        return False
    home = getattr(thing, "keeper_home", "")
    return not home or str(getattr(person, "home", "") or "") == home


def of_this_ship(world: Any, thing: Thing, person: Any = None) -> bool:
    """Whether a thing is one the asker may be told of: kept by one of this ship's, or lying
    in her or nowhere aboard (ashore, in a boat); not one kept by another ship's man nor lying
    in another hull (package 151, carried fault 269: a refusal aboard a consort named the
    letters in five ships' captains' hands). The `person` who asks knows his OWN ship's things
    too, wherever he stands: out of her, in her boat or on another's deck, a captain with two
    letters left in his cabin was told "there is no letter that you know of" (the first reader
    of 5793781f, its must)."""
    own = str(getattr(getattr(world, "own", None), "id", "") or "")
    if not own:
        return True
    known = {own, str(getattr(person, "home", "") or own)}
    if thing.keeper:
        home = str(getattr(thing, "keeper_home", "") or "")
        return not home or home in known
    return str(thing.hull or own) in known


def kept_by(world: Any, person: Any) -> list[Thing]:
    """The things in a person's keeping, in the order made."""
    return [t for t in things_of(world) if _keeps(t, person)]


Where = tuple[str, str | None, str, str | None]  # the place, the port, ashore at, the hull


def place_of(world: Any, thing: Thing) -> Where:
    """Where the thing is now: (the place, the port, the place ashore, the hull). In a
    person's keeping it is where he is (his place aboard his hull, 'boat' or 'cutter' off
    the ship, 'shore' at his port and his place ashore)."""
    p = keeper_of(world, thing)
    if p is None:
        return thing.place, thing.port, thing.ashore_at, thing.hull
    return _where_of_person(world, p)


def find(world: Any, words: str, gone: bool = False) -> list[Thing]:
    """The things the words name ('the packet', 'the sealed packet', 'the brandy'), not
    thrown overboard nor destroyed (`gone` true: those too, for the words that say what
    became of one): its name whole or as listed with or without its state's words, or its
    noun, or words all of its name's ending in its noun; none when the words name nothing
    known."""
    key = _key(words)
    if not key:
        return []
    bare = _bare(key)
    out = []
    for t in things_of(world):
        if t.place in (OVERBOARD, GONE) and not t.keeper and not gone:
            continue
        if t.is_letter and (key in _letter_keys(t) or _bare_letter(bare) in _letter_bares(t)):
            out.append(t)
            continue
        if bare and bare in (_bare(_key(t.name)), _bare(_key(name_words(t)))):
            # the name the game shows is a name the game takes (package 109): 'the sealed
            # letter from Mr Weston to the master' as listed, with or without its articles
            out.append(t)
            continue
        name = _key(t.name)
        words_of = set(name.split())
        said = key.split()
        if key == name or (said and said[-1] == t.head and set(said) <= words_of):
            out.append(t)
            continue
        # 'the cask' or 'the brandy' for 'a cask of brandy': either side of 'of' names it
        if " of " in name and key in name.split(" of ", 1):
            out.append(t)
    return out


def _letter_keys(t: Thing) -> set[str]:
    """The words that name a letter beside its name (package 100): 'letter', 'sealed
    letter', 'letter to <whom>', 'letter from <whom>', '<whom>'s letter'."""
    out = {"letter", t.head}
    if t.sealed or t.broken:
        out.add("sealed letter")
        out.add(f"sealed {t.head}")
    if t.to:
        out.add(f"letter to {_key(t.to)}")
        out.add(f"letter for {_key(t.to)}")
    if t.author:
        a = _key(t.author)
        out.add(f"letter from {a}")
        out.add(f"{a}'s letter")
        out.add(f"{a} s letter")
    return out


# The words of a thing's state that its listing may show and a speaker may say or leave out
# (package 109): 'the sealed letter', 'the letter with its seal broken', 'the open letter'.
_STATE_WORDS = frozenset({"sealed", "unsealed", "open", "opened", "broken", "with", "its", "seal"})
_INNER_ARTICLES = frozenset({"the", "a", "an"})
_TITLES = frozenset({"mr", "mrs", "miss", "captain", "capt", "lieutenant", "lt", "dr"})


def _bare(key: str) -> str:
    """A key's words without their articles anywhere ('letter from mr weston to master')."""
    return " ".join(w for w in key.split() if w not in _INNER_ARTICLES)


def _bare_letter(bare: str) -> str:
    """A letter's bare key without the words of its state."""
    return " ".join(w for w in bare.split() if w not in _STATE_WORDS)


def _letter_bares(t: Thing) -> set[str]:
    """The bare keys a letter is found by (package 109): its name and its listed name
    without their state's words and articles, its keys, and each with its writer's or its
    addressee's title left off ('the letter from Weston')."""
    keys = {_key(t.name), _key(name_words(t)), *_letter_keys(t)}
    if t.author and t.to:
        keys.add(f"letter from {_key(t.author)} to {_key(t.to)}")
        keys.add(f"{_key(t.author)} s letter to {_key(t.to)}")
    out = set()
    for k in keys:
        b = _bare_letter(_bare(k))
        if not b:
            continue
        out.add(b)
        untitled = " ".join(w for w in b.split() if w not in _TITLES)
        if untitled and untitled != b and len(untitled.split()) > 1:
            out.add(untitled)
    return out


def _person(world: Any, words: str) -> Any:
    people = getattr(world, "people", None)
    return people.find(words) if people is not None else None


# ---------------------------------------------------------------------------
# Where, in words
# ---------------------------------------------------------------------------


def _port(world: Any, pid: str | None) -> Any:
    ports = getattr(world, "dealings", None)
    if ports is None or not pid:
        return None
    return ports.ports.get(pid)


def _ashore_words(world: Any, port_id: str | None, ashore_at: str, spot: str = "") -> str:
    from freesail.world.movement import ashore_place_words

    port = _port(world, port_id)
    if port is None:
        return "ashore"
    at = ashore_place_words(ashore_at or "quay", port)
    if spot:
        return f"{spot}, ashore at {port.name}, {at}"
    return f"ashore at {port.name}, {at}"


def where_words(world: Any, thing: Thing, keeper_where: bool = True) -> str:
    """Where a thing is in words: 'in Mr Veale's keeping, ashore at Plymouth, at the
    counting house', 'on the table in the cabin', 'in the hold', 'over the side'."""
    p = keeper_of(world, thing)
    if p is not None:
        if not keeper_where:
            return f"in {p.name}'s keeping"
        return f"in {p.name}'s keeping, {world.people.state_words(p)}"
    if thing.place == OVERBOARD:
        return "thrown over the side"
    if thing.place == GONE:
        return thing.gone or "destroyed"
    if thing.place == IN_THE_BOAT:
        return "in the boat"
    if thing.place == "shore":
        return _ashore_words(world, thing.port, thing.ashore_at, thing.spot)
    where = place_words(thing.place) if thing.place else "aboard"
    where = _in_her(world, thing, where)
    return f"{thing.spot} {where}" if thing.spot else where


def _in_her(world: Any, thing: Thing, where: str) -> str:
    """A place aboard said with its SHIP where the thing lies in another hull than the deck
    that is told of it ("in the Lynx's cabin"): a list of two ships' things had two of them "on
    the table in the cabin", in two different cabins (the play reader's should on 5a1cf7c8)."""
    from freesail.world.hearing import own_hull

    hull = str(thing.hull or "")
    here = str(own_hull(world) or "")
    if not hull or not here or hull == here:
        return where
    people = getattr(world, "people", None)
    name = getattr(people, "_her_name", None)
    her = name(hull) if callable(name) else "another ship"
    for lead in ("in the ", "on the ", "at the "):
        if where.startswith(lead):
            return f"{lead[:-4]}{her}'s {where[len(lead) :]}"
    return f"{where} {her}" if where == "aboard" else f"{where}, aboard {her}"


def lying_aboard(world: Any) -> dict[str, list[Thing]]:
    """The things lying in each place aboard this World's own hull (in nobody's keeping),
    by place."""
    from freesail.world.hearing import own_hull

    here = own_hull(world)
    out: dict[str, list[Thing]] = {}
    for t in things_of(world):
        if (
            not t.keeper
            and t.place in PLACES
            and PLACES[t.place].aboard
            and (t.hull == here or not t.hull)
        ):
            out.setdefault(t.place, []).append(t)
    return out


def lying_ashore(world: Any, port_id: str) -> dict[str, list[Thing]]:
    """The things lying at each place ashore of a port (in nobody's keeping), by place."""
    out: dict[str, list[Thing]] = {}
    for t in things_of(world):
        if not t.keeper and t.place == "shore" and t.port == port_id:
            out.setdefault(t.ashore_at or "quay", []).append(t)
    return out


def lying_words(t: Thing) -> str:
    """'a sealed packet on the table', 'a cask of brandy': a thing as its place lists it."""
    name = name_words(t)
    return f"{name} {t.spot}" if t.spot else name


# ---------------------------------------------------------------------------
# Reach
# ---------------------------------------------------------------------------


def held_by(world: Any, person: Any) -> str | None:
    """Who holds the person's station ('a model', 'the player at his seat', 'the player
    at the prompt'), or None when nobody does (the rule of reach's question)."""
    from freesail.world.orders import held_stations

    if person is None:
        return None
    try:
        held = held_stations(world)
    except Exception:  # noqa: BLE001  (a world with no stations holds nobody)
        return None
    for _station, name, who in held:
        if name and name == person.name:
            return who
    return None


def _where_of_person(world: Any, person: Any) -> Where:
    from freesail.world.hearing import company_of, own_hull

    if person.aboard:
        people = company_of(world, person)
        place = people.effective_place(person) if people is not None else person.where
        hull = getattr(person, "hull", None)
        return place, None, "", (hull if isinstance(hull, str) and hull else own_hull(world))
    if person.where == "shore":
        from freesail.world.movement import ashore_at

        return "shore", person.port, ashore_at(world, person), None
    return person.where, None, "", (getattr(person, "home", "") or own_hull(world))


def _hull_of(where: tuple[Any, ...]) -> str | None:
    return where[3] if len(where) > 3 else None


def same_place(a: tuple[Any, ...], b: tuple[Any, ...]) -> bool:
    """Whether two places are within reach of each other: aboard, the same hull and the
    same place or the open deck's earshot; ashore, the same place of the same port; in a
    boat, the same boat (package 84, step 2: the hull in the where)."""
    if a[0] == "shore" or b[0] == "shore":
        return a[0] == b[0] and a[1] == b[1] and (a[2] or "quay") == (b[2] or "quay")
    ha, hb = _hull_of(a), _hull_of(b)
    if ha and hb and ha != hb:
        return False
    if a[0] in PLACES and PLACES[a[0]].aboard and b[0] in PLACES and PLACES[b[0]].aboard:
        return b[0] in earshot(a[0]) or a[0] == b[0]
    return a[0] == b[0]


def reach_why(world: Any, person: Any, thing: Thing) -> str | None:
    """Why the person cannot lay hands on the thing, in words, or None when he can: it
    is his, or it lies where he is."""
    if _keeps(thing, person):  # his by his ship too: not his who has the post in another (309)
        return None
    other = keeper_of(world, thing)
    if other is not None:
        return f"{thing.the} is in {other.name}'s keeping"
    if thing.place == OVERBOARD:
        return f"{thing.the} went over the side"
    if thing.place == GONE:
        return f"{thing.the} is {thing.gone or 'destroyed'}"
    here = _where_of_person(world, person)
    if same_place(here, place_of(world, thing)):
        return None
    return f"{thing.the} is {where_words(world, thing)}"


def person_reach_why(world: Any, giver: Any, other: Any) -> str | None:
    """Why the giver cannot hand a thing to the other, or None when he is within reach."""
    if same_place(_where_of_person(world, giver), _where_of_person(world, other)):
        return None
    return f"{other.name} is {world.people.state_words(other)}, out of your reach"


# ---------------------------------------------------------------------------
# Made from words
# ---------------------------------------------------------------------------


def _place_in(phrase: str) -> tuple[str, str] | None:
    """(the place aboard, the spot's words) a phrase names: 'in the hold' -> ('hold', ''),
    'on the cabin table' -> ('cabin', 'on the table'), 'on the table in the cabin' ->
    ('cabin', 'on the table'); None when it names no place aboard."""
    low = " ".join(phrase.lower().replace("’", "'").split())
    if not _SPOT_LEAD.match(low):
        return None
    for words, pid in _PLACE_WORDS:
        m = re.search(rf"\b(?:the\s+|his\s+|the\s+captain's\s+)?{re.escape(words)}\b", low)
        if m is None:
            continue
        before, after = low[: m.start()].strip(), low[m.end() :].strip()
        # 'on the table in the cabin': the place's own preposition goes with it
        for prep in (" in", " on", " aboard in", " of"):
            if before.endswith(prep) and before != prep.strip():
                before = before[: -len(prep)].strip()
                break
        spot = " ".join(x for x in (before, after) if x)
        if spot in ("in", "on", "into", "inside", "at", "in the", "on the"):
            spot = ""
        elif after and before in ("in", "on", "into", "inside", "at", "under", "beneath"):
            spot = f"{before} the {after}"  # 'on the cabin table' -> 'on the table'
        return pid, spot
    return None


def read_where(world: Any, phrase: str) -> dict[str, Any] | None:
    """The where of a phrase: {keeper}, {place, spot}, or {place: 'shore', port,
    ashore_at}; None when the phrase says no where. ThingWordsError for a keeping that
    names nobody, or a port the world has not got."""
    text = " ".join(str(phrase).split()).strip()
    low = text.lower()
    for rx in _KEEPING:
        m = rx.match(text)
        if m is not None:
            who = m.group("who").strip()
            p = _person(world, who)
            if p is None:
                raise ThingWordsError(
                    f"nobody answering to '{who}' is among the people; a person is made first "
                    "('person: make \"<name>\", <who he is>, <where>')"
                )
            return {"keeper": p.id, "keeper_home": str(getattr(p, "home", "") or "")}
    from freesail.world.hearing import own_hull

    if low in ("aboard", "on board"):
        return {}
    if _IN_THE_BOAT.match(low):
        return {"place": IN_THE_BOAT, "spot": "", "hull": own_hull(world)}
    m = _ASHORE.match(text)
    if m is not None:
        ports = getattr(world, "dealings", None)
        words = (m.group("port") or "").strip()
        if words:
            port = ports.find(words) if ports is not None else None
            if port is None:
                raise ThingWordsError(f"'{words}' is no port of the world")
        else:
            near = ports.nearest() if ports is not None else None
            if near is None:
                raise ThingWordsError("ashore where? Say 'ashore at <port>'")
            port = near[0]
        return {"place": "shore", "port": port.id, "ashore_at": "quay"}
    found = _place_in(text)
    if found is not None:
        return {"place": found[0], "spot": found[1], "hull": own_hull(world)}
    ports = getattr(world, "dealings", None)
    m = _PLACE_AT_PORT.match(text)
    if m is not None and ports is not None:
        port = ports.find(m.group("port"))
        if port is not None:
            pp = find_port_place(port, m.group("pp"))
            if pp is not None:
                return {"place": "shore", "port": port.id, "ashore_at": pp.id}
    return None


def make(world: Any, words: str) -> tuple[Thing, dict[str, Any], bool]:
    """A thing from words, '<its name>, <where it is>[, <more of it>]' (`aboard: ...`, a
    scenario's `things:`): (the thing, where as read, whether it is a thing already known
    and moved). A name that opens with 'the' and names a thing known moves it; any other
    makes one. ThingWordsError in words when no where is said or a where names nothing.

    A letter with its words (package 100): `a letter from <whom> to <whom>, <where>[,
    sealed]: "<its words>"`, the words in quotes after a colon at the end; its writer and its
    addressee read from its name, 'sealed' among the phrases sealing it."""
    text = str(words)
    letter_text: str | None = None
    m = _LETTER_TAIL.search(text)
    if m is not None:
        letter_text = m.group("words").strip()
        text = text[: m.start()]
    phrases = [" ".join(x.split()) for x in text.split(",") if x.strip()]
    if len(phrases) < 2:
        raise ThingWordsError(f"say what it is and where: '<a thing>, <where>' ({WHERE_FORMS})")
    name = phrases[0].rstrip(".")
    where: dict[str, Any] | None = None
    said: list[str] = []
    for phrase in phrases[1:]:
        phrase = phrase.rstrip(".")
        got = read_where(world, phrase)
        if got is None:
            # a place ashore after 'ashore at <port>': 'at the counting house'
            if where is not None and where.get("place") == "shore":
                m = _AT_PORT_PLACE.match(phrase)
                port = _port(world, where.get("port"))
                pp = find_port_place(port, m.group("pp")) if (m and port is not None) else None
                if pp is not None:
                    where["ashore_at"] = pp.id
                    continue
            said.append(phrase)
            continue
        if not got:
            continue  # 'aboard' said alone
        if where is None:
            where = got
        else:
            said.append(phrase)
    if where is None:
        raise ThingWordsError(f"say where {the_words(name)} is: {WHERE_FORMS}")
    known = find(world, name) if name.lower().startswith("the ") else []
    if len(known) > 1:
        raise ThingWordsError(
            f"'{name}' names {len(known)} things: "
            + "; ".join(f"{t.name}, {where_words(world, t)}" for t in known)
        )
    if known:
        thing = known[0]
        moved = True
    else:
        thing = Thing(_new_id(world, name), name)
        moved = False
        if letter_text is not None:
            _as_letter(world, thing, letter_text, said)
        if said:
            thing.description = "; ".join(said)
    if moved and letter_text is not None:
        raise ThingWordsError(
            f"{thing.the} is known already; its words are its writer's, written once"
        )
    return thing, where, moved


# A letter's noun in its name ('a sealed packet from ...': 'packet'), else 'letter'.
_LETTER_NOUN = re.compile(r"\b(?:letter|note|dispatch|despatch|packet)\b", re.I)
# A letter's words at the end of the words that make it: ': "<words>"' (package 100).
_LETTER_TAIL = re.compile(r":\s*[\"“](?P<words>[^\"”]*)[\"”]\s*\.?\s*$")
_LETTER_NAME = re.compile(
    r"^(?:a|an|one|the)?\s*(?P<sealed>sealed\s+)?(?:letter|note|dispatch|despatch|packet)"
    r"(?:\s+from\s+(?P<author>.+?))?(?:\s+(?:to|for)\s+(?P<to>.+?))?$",
    re.I,
)


def _as_letter(world: Any, thing: Thing, words: str, said: list[str]) -> None:
    """The thing made a letter with its words: its writer and addressee read from its name
    ('a letter from the agent to the captain'), 'sealed' among the phrases sealing it."""
    thing.words = words
    m = _LETTER_NAME.match(thing.name.strip())
    if m is not None:
        thing.author = (m.group("author") or "").strip()
        thing.to = (m.group("to") or "").strip()
        thing.sealed = bool(m.group("sealed"))
    for phrase in list(said):
        if phrase.lower() in ("sealed", "under seal", "sealed up"):
            thing.sealed = True
            said.remove(phrase)
    if not thing.to:
        thing.to = "the captain"
    addressed(world, thing)


def addressed(world: Any, thing: Thing) -> None:
    """The person a letter's addressee names, where the words name one of the people: his
    id and home hull kept with it (package 100), so that it is handed to him."""
    people = getattr(world, "people", None)
    finder = getattr(people, "find_anywhere", None) or getattr(people, "find", None)
    try:
        p = finder(thing.to) if finder is not None and thing.to else None
    except Exception:  # noqa: BLE001  (a world whose muster cannot be read names nobody)
        p = None
    if p is not None:
        thing.to_id = str(p.id)
        thing.to_home = str(getattr(p, "home", "") or "")


def put(thing: Thing, where: dict[str, Any]) -> None:
    """The thing put where the words say: a keeping, a place aboard with its spot, or a
    place ashore."""
    thing.keeper = str(where.get("keeper") or "")
    thing.keeper_home = str(where.get("keeper_home") or "") if thing.keeper else ""
    thing.place = "" if thing.keeper else str(where.get("place") or "")
    thing.spot = "" if thing.keeper else str(where.get("spot") or "")
    thing.port = None if thing.keeper else where.get("port")
    thing.ashore_at = "" if thing.keeper else str(where.get("ashore_at") or "")
    thing.hull = None if thing.keeper else (where.get("hull") or None)


def _new_id(world: Any, name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "_", _key(name)).strip("_") or "thing"
    ids = {t.id for t in things_of(world)}
    if base not in ids:
        return base
    n = 2
    while f"{base}_{n}" in ids:
        n += 1
    return f"{base}_{n}"
