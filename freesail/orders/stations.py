"""The station sentences (spec M4 §11, §12): what the captain says to an agent's station.

    ask the watcher how the sails are drawing     an order, journaled: the watcher answers
    tell the watcher we make for Falmouth         an order, journaled: no answer is owed
                                                  (`say to the watcher ...` the same)
    stand down the watcher                        an order, journaled: released with a save
    resume the watcher                            an order, journaled: the answer to a pause
    show the watcher's journal                    a query, like `state`: never journaled

The deck (package 37; spec M5 §29; as package 37g has it): the officer of the watch's
deck is given and taken by the captain's word, as the period had it, and neither unseats
him.

    you have the deck                             an order, journaled: the officer takes the
    Mr Pearce, you have the deck                  deck, with the night orders said to him
    I have the deck                               the captain takes the deck and no more:
                                                  the officer stays at his station, off watch
    you may tack ship if the land closes          his word allows a named thing, his
                                                  condition kept as said
    you may shape a course for Brest              a grant means what it says: for Brest
    you may not tack ship                         and takes it back
    you may work the ship                         his general authority to work the ship
    you have general authority                    (`you have my authority`), which keeps back
                                                  the port's business (the pilot taken or
                                                  declined at his hail among it, package
                                                  37h), his standing orders, a new
                                                  destination and what cannot be undone
    you may not work the ship                     and takes it back
    the officer of the watch                      a reading: who has the deck, since when,
                                                  what his word allows (`api.readings`)

**A named grant means what it says** (package 37g, item 17; the review's 10.5: in game 9
`you may shape a course for Brest` allowed a course shaped for anywhere, since a grant
was matched by its order word alone and kept one to a word). `read_grant` reads the
captain's words: the order, the thing they name where the order's own reader knows it (a
place for a course shaped, an anchor by its name, a person sent for), which is checked
when the officer gives the order, and his other words, kept as said for the officer to
judge. Several grants of one order stand together, but that a course for one place ends one for
another (`world.leave`). A grant that resolves by its first
word to an order the officer may give already is refused, with the longer orders that
begin with the same word named (`you may set the reckoning` granted the sail verb `set`),
and so are two orders joined in one sentence (`you may tack or wear`).

`the officer` says the officer of the watch in any of them (`agent.STATION_ALIASES`).
`hand over the deck` is the officer's own (the `hand_over` tool), and the captain is
told to say `I have the deck`.

`orders.handle` hands a sentence that names a station to `handle` here before the
imperative parser sees it, as it hands the standing dialect to its grammar. The agents
are reached through `ship.extra["agents"]` (the World's `agents`, by station name) and
the journals through `ship.extra["agent_journals"]`, which outlive their agents. A
sentence to a station nobody mans is refused in words.

**In a standing order** (package 31c; the owner's finding at gate 5a, `standing order
"sea": when the sea is heavy then tell the watcher the sea is getting up`): `tell` and
`ask` may follow `then`. The standing grammar resolves each at give time
(`for_standing`) to a station aboard, or refuses it in words ("there is no lookout aboard
yet"); at a firing it is delivered as the captain's own word or question would be, and
the log names the standing order as the speaker: "By standing order 'sea': the captain to
the watcher: the sea is getting up". The runtime says which order is firing
(`standing.runtime.Runtime.firing`).

**A person nobody holds, with a director seated** (spec M7b §9; package 52). `ask` and
`tell` put to a person of the ship's company nobody holds (a station unheld that is bound
to him, `ask the first lieutenant ...` with nobody at the officer of the watch's; or a
person no station is bound to, `ask the cook ...`, `tell Mr Fox ...`, a man of the muster
by his trade among them) go to the director when one is seated (`director.ask_unheld`): the
line is said where it was said, the director answers as him with `say as` or lets it be,
and a question waits a glass. With no director seated, and for the stations whose rules
answer (the masthead's sight, the master's reckoning), everything is as it was; a person
a model or the player holds is never reached so (the rule of reach).
"""

from __future__ import annotations

import re
from typing import Any

from freesail.agents.agent import (
    CAPTAIN,
    DIRECTOR,
    OFFICER,
    STATION_ALIASES,
    STATION_NAMES,
    STATIONS_ABOARD,
    Grant,
)
from freesail.orders.errors import OrderError
from freesail.orders.vocabulary import normalise

__all__ = [
    "CONVERSATION_VERBS",
    "GENERAL_GRANT",
    "GENERAL_TAKEN",
    "STANDING_STATION_VERBS",
    "STATION_VERBS",
    "for_standing",
    "handle",
    "read_grant",
    "recognises",
    "thing_named",
]

# The canonical verbs, as `data/vocabulary.yaml` lists them with `object: station`.
STATION_VERBS: tuple[str, ...] = (
    "ask",
    "tell",
    "say",
    "hail",
    "stand down",
    "resume",
    "show the journal of",
    "you have the deck",
    "i have the deck",
    "you may",
    "you may not",
    "you may work the ship",
    "you may not work the ship",
)

# The deck's conversation (spec M6 §11; package 41): the sentences every station may
# give, with the deck or without, and the player at the prompt or at his seat: a word
# said in a place aboard (`say`; the lookout's `hail` from the masthead), a word to a
# station (`tell`) and a question put to one (`ask`). The rest of the station sentences
# are the captain's own (the owner's, and the captain's station's).
CONVERSATION_VERBS: tuple[str, ...] = ("say", "hail", "tell", "ask")

# The general grant's two sentences, by their verbs in the vocabulary (package 37g, item
# 18): the words a captain would type for each are its synonyms there.
GENERAL_GRANT = "you may work the ship"
GENERAL_TAKEN = "you may not work the ship"

# The deck's sentences (package 37): the captain's word that gives and takes it, and his
# word for the watch. The officer's name before the giving, as the period had it ("Mr
# Pearce, you have the deck"), is any words before the comma, or before the sentence
# with no comma at all ("Mr Pearce you have the deck"; package 37l, game 10, where it was
# answered "did you mean 'moor'?"); "the deck is yours" is the same word.
_GIVE_DECK = re.compile(
    r"^(?:(?P<who>[\w' ]+?)\s*(?:,\s*|\s+))?(?:you have the deck|the deck is yours)\s*$"
)
_TAKE_DECK = re.compile(r"^(?:i have the deck|i'll take the deck|the captain has the deck)\s*$")
# `you may ...` to the officer, or to a station named before the comma (package 41:
# 'master, you may heave to'; 'Mr Ellis, you may heave the lead'), as the deck's giving
# names him
_ALLOW = re.compile(
    r"^(?:(?P<who>[^,]+?)\s*,\s*)?you may (?P<not>(?:not|never|no longer|no more) )?(?P<rest>.+)$"
)
# What a captain says before his word, and names nobody by: "Aye, you may tack ship" (carried
# fault 542: "aye" was looked for among the stations, and the leave refused)
_ASSENT = re.compile(
    r"^(?:(?:aye(?: aye)?|yes|no|nay|very (?:well|good)|well|good|right|so be it|make it so|at once"
    r"|by all means|certainly|of course|indeed|granted|agreed|thank you|sir)\b[\s,.;:!]*)+",
    re.IGNORECASE,
)
# A word to somebody, whatever it holds: "say to the officer aye, you may tack ship" is `tell`'s
_SAID = re.compile(r"^(?:say|tell|ask|hail)\s", re.IGNORECASE)
_HAND_OVER = re.compile(r"^hand over the deck\s*$")
# the deck's conversation (package 41): `say <words>` (not `say to the <station>`, which
# is `tell`), and the lookout's `hail <words>` (`hail the deck <words>`)
_SAY = re.compile(r"^say\s+(?!to\s+(?:the\s+)?)(?P<q>.+)$")
# The port's `hail the pilot` is the pilot's words and nothing after them; a hail that runs
# on ("hail The pilot's cutter is out of sight to the westward") is the lookout's report
# (package 95; the brig off Falmouth's lesson 2: it was read as `hail the pilot`).
_HAIL = re.compile(
    r"^hail\s+(?:the\s+deck\s+)?"
    r"(?!(?:the\s+)?pilot(?:'s)?(?:\s+(?:boat|cutter|gig))?$|(?:the\s+)?pilots$|for\s+a\s+pilot$)"
    r"(?P<q>.+)$"
)
# A `hail` that reached the stations names no sail (`orders.signals` takes those first).
HAIL_NAMES_NO_SAIL = (
    "A hail is the lookout's, from the masthead, unless it names a sail ('hail her: <words>', "
    "'hail the <sail>: <words>', 'hail <her name>: <words>'); on the quarterdeck say the words "
    "with 'say <words>', or tell a station with 'tell the <station> ...'."
)


def _hail_of_her_boat(world: Any, words: str) -> str:
    """The refusal of a hail of her own boat (`hail the boat: ...`, `hail the launch ...`), which
    says what serves, or "" where the words do not begin with her boat (package 151, carried
    fault 514: nine such hails in three minutes were each answered with the sentence about the
    lookout, and none said that a boat is not hailed here, nor what calls her back)."""
    from freesail.world import boats

    low = " ".join(str(words or "").lower().replace(":", " ").split())
    for lead in ("the ", "our ", "my "):
        low = low.removeprefix(lead)
    first = low.split(" ")[0] if low else ""
    hull = getattr(world, "own", None)
    carried = getattr(getattr(getattr(hull, "ship", None), "spec", None), "boats", None) or []
    names = {"boat"} | {str(b.kind) for b in carried}
    names |= {str(b.name).lower().removeprefix("the ") for b in carried}
    if not first or not any(low == n or low.startswith(n + " ") for n in names):
        return ""
    state = getattr(getattr(hull, "dealings", None), "boat", None)
    mine = boats.state_boat(hull) if carried else None
    said = str(getattr(state, "boat_name", "") or "") if getattr(state, "away", False) else ""
    name = said or str(getattr(mine, "name", "") or "the boat")
    head = f"{name[:1].upper()}{name[1:]}"
    if boats.manned_hull(world, hull) is not None or boats.towing_hull(world, hull) is not None:
        return (
            f"{head} is not hailed by words here: 'the boat alongside' calls her back to the ship."
        )
    if getattr(state, "away", False) and getattr(state, "errand", "") == "to_ship":
        return (
            f"{head} is not hailed by words here: 'recall the boat' calls her back from her "
            f"errand to the {state.to_name} while she is pulling for her."
        )
    if getattr(state, "away", False):
        return f"{head} is away, {state.phase}, and is not hailed by words here."
    return f"{head} is not away: there is nobody in her to hail."


# The station verbs a standing order may give (package 31c): a word and a question. The
# rest are the captain's own acts on a station, never a routine's.
STANDING_STATION_VERBS: tuple[str, ...] = ("ask", "tell")

# A sentence addressed to someone by a station verb, whoever is named: the head noun after
# the article, for the refusal of a station the ship has not got
_ADDRESSED = re.compile(r"^(?:ask|tell|say to) (?:the |a |an )?(?P<who>[\w'-]+)")

_ASK = re.compile(r"^ask (?:the )?(?P<who>.+?)(?:(?:\s*[,:]\s*|\s+)(?P<q>.+))?$")
# `tell the watcher ...` and `say to the watcher ...` (package 29): words with no answer owed
_TELL = re.compile(r"^(?:tell|say to) (?:the )?(?P<who>.+?)(?:(?:\s*[,:]\s*|\s+)(?P<q>.+))?$")
_STAND_DOWN = re.compile(
    r"^(?:stand down (?:the )?(?P<who>.+?)|stand (?:the )?(?P<who2>.+?) down)\s*$"
)
_RESUME = re.compile(r"^(?:resume|continue) (?:the )?(?P<who>.+?)\s*$")
_JOURNAL = re.compile(
    r"^(?:show (?:me )?)?(?:the )?(?P<who>.+?)(?:'s| s)? journal\s*$"
    r"|^show (?:the )?journal of (?:the )?(?P<who2>.+?)\s*$"
)


def _known(ship: Any) -> tuple[str, ...]:
    """The stations' names the sentences know: the kinds', the ship's own bound by hand
    (`world.stations`, package 41) and any this game has manned."""
    extra = getattr(ship, "extra", None) or {}
    stations = extra.get("stations")
    # the World's binding where the ship has one (a station unbound is no longer known
    # by name); the kinds' names where she has none (a ship alone, a point world). The
    # seats that are the game's and not the ship's (the director's, M7b) are known by
    # name whatever the binding says, so that 'ask the director' is refused in words.
    if stations is not None:
        names = list(stations.names())
        names += [n for n in STATION_NAMES if n not in STATIONS_ABOARD and n not in names]
    else:
        names = list(STATION_NAMES)
    for name in list(extra.get("agents") or {}) + list(extra.get("agent_journals") or {}):
        if name not in names and (stations is None or stations.aboard(name)):
            names.append(name)
    return tuple(sorted(names, key=lambda n: -len(n)))


def _person_station(who: str, ship: Any) -> tuple[str, int] | None:
    """A station addressed by its person's name or his role (package 41: 'tell the first
    lieutenant to shorten sail', 'ask Mr Ellis for a course'): the station bound to the
    person the words name, and how many words name him; None when none does. The
    person's words first, longest first ('the first lieutenant' before 'the first')."""
    extra = getattr(ship, "extra", None) or {}
    stations = extra.get("stations")
    if stations is None:
        return None
    world = stations.world
    people = getattr(world, "people", None)
    if people is None:
        return None
    words = who.split()
    for n in range(min(4, len(words)), 0, -1):
        head = " ".join(words[:n])
        try:
            person = people.find(head)
            if person is None and hasattr(people, "find_aboard"):
                person = people.find_aboard(head)  # a visitor, his voice bound to him (82b)
        except Exception:
            person = None
        if person is None:
            continue
        for name in stations.names():
            holder = stations.holder(name)
            if holder is person:
                return name, n
    return None


def _visitor_in(who: str, ship: Any) -> tuple[str, int] | None:
    """A visitor's station addressed by its words (package 82b, item 2): "the officer of the
    watch, of the Raven, aboard the Amazon", with its commas or without, or "the officer of
    the watch of the Raven"; and how many words name it. Read before the rest, so that the
    host's own "officer of the watch" is never the prefix that takes his words."""
    from freesail.world.movement import visitor_forms

    best: tuple[str, int] | None = None
    for name in _known(ship):
        for form in visitor_forms(name):
            if (who == form or who.startswith(form + " ")) and (
                best is None or len(form.split()) > best[1]
            ):
                best = (name, len(form.split()))
    return best


def _station_in(who: str, ship: Any) -> str | None:
    who = " ".join(who.split())
    visitor = _visitor_in(who, ship)
    if visitor is not None:
        return visitor[0]
    person = None
    for name in _known(ship):
        if who == name or who.startswith(name + " "):
            # a person's name that runs past the station's ("captain Pope" of the brig,
            # aboard as a visitor: package 82b) is his station's, not the host's captain's
            person = _person_station(who, ship) if person is None else person
            if person is not None and person[1] > len(name.split()):
                return person[0]
            return name
    for alias, name in STATION_ALIASES.items():
        # 'the officer' for the officer of the watch (package 37); 'the deck' only in
        # the deck's own sentences, never 'ask the deck'
        if alias != "the deck" and (who == alias or who.startswith(alias + " ")):
            return name
    found = _person_station(who, ship)
    return found[0] if found is not None else None


def _alias_words(who: str, ship: Any = None) -> int:
    """How many words of `who` name the station: the station's own name, its alias, or
    its person's name or role (package 41); the longest of them (package 68: "captain
    Bowen, land ho" names the captain in two words, not in one, and the cut kept "Bowen,")."""
    who = " ".join(who.split())
    visitor = _visitor_in(who, ship) if ship is not None else None
    if visitor is not None:
        return visitor[1]
    found = _person_station(who, ship) if ship is not None else None
    person = found[1] if found is not None else 0
    for name in sorted(_known(ship) if ship is not None else STATION_NAMES, key=lambda n: -len(n)):
        if who == name or who.startswith(name + " "):
            return max(len(name.split()), person)
    for alias in STATION_ALIASES:
        if who == alias or who.startswith(alias + " "):
            return max(len(alias.split()), person)
    return person


def _his_deck_words(text: str) -> tuple[str, str]:
    """A sentence of the deck's without what the captain says before it that names nobody ("Aye,
    ...", "Very well, ..."): as said, and as `_GIVE_DECK`, `_TAKE_DECK` and `_ALLOW` read it. A
    word to somebody ("say to the officer aye, you may ...") is none, and is left whole."""
    bare = " ".join(text.split())
    after = "" if _SAID.match(bare) else _ASSENT.sub("", bare)
    as_said = after or bare
    return as_said, normalise(as_said).replace(" , ", ", ")


def _allows(deck: str) -> re.Match[str] | None:
    return None if _SAID.match(deck) else _ALLOW.match(deck)


def _general(text: str) -> tuple[str, str] | None:
    """The general grant's sentence in the text, if it is one: (its verb, `GENERAL_GRANT`
    or `GENERAL_TAKEN`; the captain's words after it, kept as said: 'in to Brest').
    The longest of the vocabulary's phrases for either that the text begins with, so
    that `you may not work the ship` is never `you may ...` and `you have not my
    authority` never `you have my authority`."""
    from freesail.orders.vocabulary import load_vocabulary

    vocab = load_vocabulary()
    said = normalise(text).replace(" , ", " ")
    words = said.split()
    for phrase in vocab.verb_phrases:  # longest first
        verb = vocab.phrase_to_verb[phrase]
        if verb not in (GENERAL_GRANT, GENERAL_TAKEN):
            continue
        pw = phrase.split()
        if words[: len(pw)] == pw:
            tail = " ".join(words[len(pw) :]).strip(" .")
            as_said = " ".join(text.split()).rstrip(" .")
            if tail and as_said.lower().endswith(tail):
                tail = as_said[len(as_said) - len(tail) :]  # his words as he said them
            return verb, tail
    return None


def recognises(text: str, ship: Any = None) -> str | None:
    """The station verb the text is, or None. The station's name must be one the game
    knows ("ask the watcher"), so an `ask` to nobody in particular is left to the
    imperative parser's refusal."""
    norm = normalise(text).replace(" , ", " ")
    as_said, deck = _his_deck_words(text)
    if _GIVE_DECK.match(deck):
        return "you have the deck"
    if _TAKE_DECK.match(deck):
        return "i have the deck"
    if _HAND_OVER.match(deck):
        return "i have the deck"  # the captain's word for it, refused in words (handle)
    general = _general(as_said)
    if general is not None:
        return general[0]
    m = _allows(deck)
    if m is not None:
        return "you may not" if m.group("not") else "you may"
    if _HAIL.match(norm):
        return "hail"
    if _SAY.match(norm) and not _TELL.match(norm):
        return "say"
    for verb, pattern in (
        ("show the journal of", _JOURNAL),
        ("stand down", _STAND_DOWN),
        ("resume", _RESUME),
        ("ask", _ASK),
        ("tell", _TELL),
    ):
        m = pattern.match(norm)
        if m is None:
            continue
        who = m.group("who") or m.groupdict().get("who2") or ""
        if verb in ("ask", "tell"):
            # "ask the watcher how ..." : the station is the head of `who` + `q`
            whole = f"{who} {m.group('q') or ''}"
            if _visitor_named(ship, whole) is not None:
                return verb
            station = _station_in(whole, ship)
            if station is None:
                found = _unheld_person(ship, whole)
                if found is not None and found[0] is not None:
                    return verb  # a person nobody holds, for the director (package 52)
                continue
            if verb == "ask" and station == "master" and _held_now(ship, station) is None:
                # `ask the master the reckoning` with nobody at the master's station is
                # the reading's own form (package 33c: a reading asked 'after ask the
                # master'), answered by the ship's own master as it always was; with a
                # model or the player at the station, the question goes to him (41)
                return None
            return verb
        if _station_in(who, ship) is not None:
            return verb
    return None


_SAY_TO = re.compile(r"^say to (?P<who>.+)$")


def nobody_to_say_it_to(text: str, ship: Any) -> str:
    """The refusal of `say to <somebody>` where the words name no station and nobody who has one
    (carried fault 384): that he is aboard and has none, or that nobody aboard answers to the name,
    and what is heard by whoever stands there. "" for any other sentence. It asks who answers to a
    name, and musters nobody to know it."""
    from freesail.orders.prompt import world_of

    m = _SAY_TO.match(normalise(text).replace(" , ", " "))
    people = getattr(world_of(ship), "people", None)
    if m is None or people is None:
        return ""
    words = m.group("who").split()
    heads = (" ".join(words[:n]) for n in range(min(4, len(words)), 0, -1))
    bare = (h.removeprefix("the ") for h in heads)

    def aboard(name: str) -> bool:  # one of hers, or a visitor
        return people.answers_to(name) or people.find_aboard(name) is not None

    who = next((h for h in bare if h != "the" and aboard(h)), "")
    if who:
        name = " ".join(w.capitalize() for w in who.split()) if who.startswith("mr ") else who
        said = f"{name} has" if who.startswith("mr ") else f"The {who} has"
        said += " no station here, and a word to one man goes to a station or to him who holds it"
    else:
        said = f"Nobody aboard is known by the words '{m.group('who')}', to have a word said to him"
    return (
        f"{said}: 'say to the master ...', 'say to the lookout ...'. 'say <words>' alone is heard "
        "by all who are near you."
    )


def _held_now(ship: Any, station: str) -> Any:
    """Who holds a station now: a harness or the player's seat, not released; None."""
    extra = getattr(ship, "extra", None) or {}
    agents = extra.get("agents") or {}
    held = _held(agents, station, extra.get("player_seat"))
    if held is None or held.agent.released or not getattr(held, "started", True):
        return None
    return held


def _split_ask(text: str, ship: Any, verb: str = "ask") -> tuple[str, str]:
    norm = " ".join(text.split())
    head = r"(?:tell|say\s+to)" if verb == "tell" else "ask"
    m = re.match(rf"^{head}\s+(?:the\s+)?(?P<rest>.+)$", norm, re.I)
    rest = m.group("rest") if m else norm
    station = _station_in(normalise(rest), ship)
    if station is None:
        if verb == "tell":
            raise OrderError("Tell whom? Say 'tell the watcher <words>'.")
        raise OrderError("Ask whom? Say 'ask the watcher <question>'.")
    # the question is what follows the station's name (or its alias, or its person's
    # name) in the text as said: counted in the normalised words and cut from the words
    # as said on the same count (package 68, R-14: "Mr Bowen," is three normalised words
    # and two said ones, and "no land in sight yet" lost its "no")
    n = _alias_words(normalise(rest), ship) or len(station.split())
    question = _after_words(rest, n).lstrip(",:").strip()
    # 'tell the first lieutenant to shorten sail', 'ask the master for a course': the
    # leading 'to' or 'for' is the sentence's, not the words'
    for lead in ("to ", "for "):
        if question.lower().startswith(lead) and len(question.split()) > 1:
            question = question[len(lead) :]
            break
    return station, question


def _after_words(said: str, n: int) -> str:
    """The words as said after the first `n` normalised words (package 68, R-14): each
    word as said counted by the normalised words it makes (`normalise` makes "Bowen," two,
    "first-lieutenant" two and a dash none), so that the count and the cut agree."""
    words = said.split()
    taken = 0
    for i, word in enumerate(words):
        if taken >= n:
            return " ".join(words[i:])
        taken += len(normalise(word).split())
    return ""


def _aboard(ship: Any) -> tuple[str, ...]:
    """The stations a standing order may address: those the ship has now (the binding
    on the World, package 41; the kinds where the ship keeps none), and any this game
    has manned."""
    extra = getattr(ship, "extra", None) or {}
    stations = extra.get("stations")
    # not the captain's station (package 40): a standing order speaks for the captain,
    # whoever holds his station, and never tells or asks him
    bound = list(stations.names()) if stations is not None else list(STATIONS_ABOARD)
    # nor the director's (package 68, R-20): above the game, nobody aboard tells or asks it
    names = [n for n in bound if n not in ("captain", DIRECTOR)]
    from freesail.agents.agent import there

    # (a station a replay has made ahead of its time is not manned yet: `there`)
    manned = [n for n, h in (extra.get("agents") or {}).items() if there(h) is not None]
    for name in manned + list(extra.get("agent_journals") or {}):
        if name not in names and name not in ("captain", DIRECTOR):
            names.append(name)
    return tuple(names)


def _not_aboard(who: str, ship: Any) -> str:
    aboard = " or the ".join(_aboard(ship))
    if who == "captain":
        return f"a standing order speaks for the captain; it may tell or ask the {aboard}."
    if who == DIRECTOR:
        return f"the director is above the game; a standing order may tell or ask the {aboard}."
    return f"there is no {who} aboard yet; a standing order may tell or ask the {aboard}."


def for_standing(ship: Any, text: str) -> tuple[str, str, str] | None:
    """A station sentence after 'then' in a standing order (package 31c), resolved when the
    order is given: (the verb, the station, the words or the question) for `tell` or
    `ask` to a station aboard, whether or not it is manned at that moment (a book read
    before the watcher takes the station; a firing to a station nobody mans is refused in
    words when it fires, as the captain's own would be). None when the text addresses no
    station (an order of the ship). OrderError in words for a station not aboard, a
    station verb a standing order does not give, or nothing to say."""
    norm = normalise(text).replace(" , ", " ")
    verb = recognises(text, ship)
    if verb is None:
        m = _ADDRESSED.match(norm)
        if m is None:
            return None
        raise OrderError(_not_aboard(m.group("who"), ship))
    if verb not in STANDING_STATION_VERBS:
        raise OrderError(
            f"'{norm}' is the captain's own to say to a station, not a standing order's; a "
            "standing order may tell or ask one."
        )
    station, words = _split_ask(text, ship, verb=verb)
    if station not in _aboard(ship):
        raise OrderError(_not_aboard(station, ship))
    if not words:
        what = "the words" if verb == "tell" else "the question"
        raise OrderError(f"{verb.capitalize()} the {station} what? Say {what} after the name.")
    return verb, station, words


def _speaker(ship: Any) -> tuple[str, str]:
    """Who speaks a station sentence now: ("", "the captain") for the captain's own, or
    ("standing order 'x'", its officer) while a standing order fires (package 31c)."""
    runtime = (getattr(ship, "extra", None) or {}).get("standing")
    firing = getattr(runtime, "firing", None)
    if firing is None:
        return "", "the captain"
    return f"standing order '{firing.name}'", firing.officer


def _station_speaking(ship: Any) -> dict[str, str] | None:
    """The station that speaks the sentence being given (package 41; the deck's
    conversation): a model at its station, or the player at his seat, by the order's
    actor (`core.world.ORDER_ACTOR`): {station, words ('the master (Mr Ellis)'), place
    ('on the quarterdeck')}; None for the captain at the prompt, a standing order's
    firing and the rules-based captain, whose sentences are the captain's own."""
    from freesail.agents.agent import place_of
    from freesail.orders.prompt import world_of
    from freesail.world.places import place_words

    extra = getattr(ship, "extra", None) or {}
    actor = str(extra.get("order_actor") or "")
    if not actor.startswith("the "):
        return None
    station = actor.split(" (", 1)[0].removeprefix("the ").strip()
    world = world_of(ship)
    if world is None:
        return None
    from freesail.agents.harness import holder_of

    held = holder_of(world, station)
    if held is None:
        return None
    person = getattr(held.station, "person", "")
    if person in ("", f"the {station}", "a person aboard"):
        who = f"the {station}"  # nobody named at it: the station alone
    else:
        who = f"the {station} ({person})"
    if actor.endswith("(the player)"):
        who += ", the player"
    place = place_of(world, station)
    where = "from the masthead" if place == "masthead" else place_words(place)
    return {"station": station, "words": who, "place": where, "place_id": place}


def _visitor_speaking(ship: Any) -> dict[str, str] | None:
    """The player at the prompt of a ship he is visiting, as a station's speaker: his word to one of
    her stations is his own, and not her captain's, which is leave (carried fault 343)."""
    from freesail.orders.prompt import world_of
    from freesail.world import knowledge
    from freesail.world.movement import hull_name, hull_of
    from freesail.world.places import place_words

    world = world_of(ship)
    visitor = knowledge.players_visitor(world) if world is not None else None
    if visitor is None:
        return None
    home = hull_of(world, getattr(visitor, "home", None))
    of = f" of the {hull_name(home)}" if home is not None else ""
    place = str(getattr(visitor, "where", "") or "quarterdeck")
    who = f"{visitor.name}, a visitor{of}"
    return {"station": "a visitor", "words": who, "place": place_words(place), "place_id": place}


def _say(ship: Any, verb: str, text: str) -> tuple[str, str, dict[str, Any]]:
    """`say <words>` and the lookout's `hail <words>` (package 41): the words a line in
    the log with where the speaker stood, heard by every station within hearing (the
    player at the prompt is where the captain is: the quarterdeck, or the cabin when he
    has gone below); a hail from the masthead is heard on deck. From a station the line
    is the station's own kind (`agent.hail` for the lookout, which wakes a station with
    the deck that stands by; `agent.spoke` otherwise); from the player, the captain's
    `agent.spoke`. Since package 65 (step 2; the lead's word of 2026-11-05) the hearers
    are every hull's stations within hearing (`hearing.stations_everywhere`,
    `within_hearing`: aboard the same hull within earshot, which a visitor's voice there
    is; ashore at the same place of the same port; in the same boat), and the line is
    written as heard into each hearing hull's log too, with that hull's hearers named."""
    from freesail.agents.agent import CAPTAIN, LOOKOUT, place_of
    from freesail.agents.harness import holder_of
    from freesail.core.events import Severity
    from freesail.orders.prompt import world_of
    from freesail.world.hearing import (
        own_hull,
        spot_words,
        station_spot,
        station_spot_on,
        stations_everywhere,
        within_hearing,
    )
    from freesail.world.places import place_words

    norm = " ".join(text.split())
    m = (_HAIL if verb == "hail" else _SAY).match(normalise(norm))
    words = (m.group("q") if m else "").strip(" ,:")
    # the words as said, not normalised
    said = norm.split(None, 1)[1] if " " in norm else ""
    if said.lower().startswith("the deck "):
        said = said[len("the deck ") :]
    words = said.strip(" ,:") or words
    if not words:
        raise OrderError(f"{verb.capitalize()} what? Say the words after '{verb}'.")
    world = world_of(ship)
    if world is None:
        raise OrderError("There is nobody to hear it: the ship is not in a world.")
    speaker = _station_speaking(ship)
    visitor = None
    if speaker is None:
        if verb == "hail":
            raise OrderError(_hail_of_her_boat(world, words) or HAIL_NAMES_NO_SAIL)
        station, who = CAPTAIN, "the captain"
        place = place_of(world, CAPTAIN)
        from freesail.world import knowledge

        visitor = knowledge.players_visitor(world)
        if visitor is not None:
            # the player aboard another ship as a visitor (decision 62; package 65, step 8):
            # his words are his own, in his name and from his spot, and not her captain's
            from freesail.world.movement import hull_name, hull_of

            home = hull_of(world, getattr(visitor, "home", None))
            who = f"{visitor.name}, a visitor" + (
                f" of the {hull_name(home)}" if home is not None else ""
            )
            place = str(getattr(visitor, "where", "") or place)
        where = place_words(place)
        kind = "agent.spoke"
        is_hail = False
    else:
        station, who, where, place = (
            speaker["station"],
            speaker["words"],
            speaker["place"],
            speaker["place_id"],
        )
        stations = getattr(world, "stations", None)
        is_hail = (stations.kind_of(station) if stations is not None else station) == LOOKOUT
        if verb == "hail" and place in ("tops", "masthead"):
            is_hail = True  # a man aloft calls down to his own deck, whatever he is
        if verb == "hail" and not is_hail:
            # the hail of a sail the words do not name, refused and not said on his own deck
            # (the owner's second test, 2026-10-31: the Raven's captain answered three hails
            # with 'hail the sixty-four: ...', each a remark on her quarterdeck, 'heard by'
            # her own people, and none of them reached the ship that hailed her)
            raise OrderError(_hail_of_her_boat(world, words) or HAIL_NAMES_NO_SAIL)
        kind = "agent.hail" if is_hail else "agent.spoke"
    if is_hail:
        aloft = {"masthead": "from the masthead", "tops": "from the tops"}
        where = aloft.get(place, f"a hail, {where}")
    said_at = station_spot(world, station)
    if place == "shore":
        # ashore (package 66): heard at the same place of the same port, not anywhere
        # ashore (the captain at the market does not hear the counting house)
        where = spot_words(world, said_at)  # 'ashore at Plymouth, at the counting house'
    here = own_hull(world)
    line = f"{who[:1].upper()}{who[1:]}, {where}: {words}"
    hearers: list[str] = []  # this hull's
    elsewhere: dict[Any, list[str]] = {}  # each other hearing hull's, by the hull
    me = holder_of(world, station) if visitor is None else None
    for hull, other in stations_everywhere(world):
        same_hull = own_hull(hull) == here
        if other is me or (
            me is None and visitor is None and same_hull and other.station.name == station
        ):
            continue
        at = station_spot_on(hull, other.station.name)  # read in its own hull's block
        if is_hail:
            # a hail from the masthead carries over her own deck, and no further
            hears = at[0] == "aboard" and at[1] == here and at[2] in ("quarterdeck", "deck")
        else:
            hears = within_hearing(said_at, at)
        if not hears:
            continue
        other.hear(line)
        (hearers if same_hull else elsewhere.setdefault(hull, [])).append(other.station.name)
    from freesail.world import knowledge

    data = {
        "station": station,
        "words": words,
        "place": place,
        "where": where,
        "hail": is_hail,
        "heard_by": hearers,
        # where the speaker stood as he spoke (package 120): a hail from her masthead, else
        # his station's spot
        **knowledge.said_at(world, spot=("aboard", here, place) if is_hail else said_at),
    }
    if is_hail or (speaker is not None and station != CAPTAIN):
        # a hail, and a station's word on deck, are notable (a station with authority
        # speaks notably, package 37g); the player's own say is routine, as his orders
        data["notable"] = True
    for hull, names in elsewhere.items():
        # the word as heard aboard another ship, in her log, for her people's samples
        hull.record(
            Severity.NOTABLE if data.get("notable") else Severity.ROUTINE,
            kind,
            line,
            actor=str((getattr(ship, "extra", None) or {}).get("order_actor") or "the captain"),
            data={**data, "heard_by": names, "said_from": here},
        )
    return kind, line, data


def _captive_to_the_captain(ship: Any, words: str, speaker: Any) -> tuple | None:
    """The player's person a prisoner aboard her speaking to her captain: his words a line
    of her log where he stands (`person.spoke`), heard by the stations within earshot, read
    for his parole while one is asked (`captive.hear_parole`); None when the speaker is no
    captive of hers."""
    from freesail.orders.prompt import world_of
    from freesail.world import knowledge
    from freesail.world.captive import hear_parole, is_captive
    from freesail.world.places import place_words

    world = world_of(ship)
    if world is None:
        return None
    if speaker is not None:
        # a prisoner whose station stayed with him (carried fault 257): his answer to the
        # parole's question is read as the player's is. It went to "the captain" as a word
        # for a station nobody holds, was "kept in its journal for whoever takes it", and his
        # parole stayed asked, while the refusals told him "You may speak ('say to the
        # captain: ...')"
        try:
            person = world.stations.holder(str(speaker.get("station") or ""))
        except Exception:  # noqa: BLE001  (a hull whose stations cannot be read)
            person = None
        if person is None or str(getattr(person, "hull", "") or "") != str(world.own.id):
            return None
    else:
        person = knowledge.players_visitor(world)
    if person is None or not is_captive(person):
        return None
    place = str(getattr(person, "where", "") or "cabin")
    line = f"{person.name}, {place_words(place)}, to the captain: {words}"
    from freesail.world.captive import _hearers

    for h in _hearers(world, place):
        h.hear(line)
    read = hear_parole(world, world, person, words)
    data = {"station": CAPTAIN, "words": words, "place": place, "parole_read": read}
    return "person.spoke", line, data


def _visitor_to_the_captain(
    ship: Any, words: str, speaker: Any, asked: bool = False
) -> tuple | None:
    """The player's person a visitor aboard another ship (no captive) speaking to her
    captain (package 98, the lead's addition (b) of 2026-11-10: refused "The captain tells
    himself nothing", the visitor's prompt being the captain's): his word or his question
    to the man commanding the hull he stands in, a line of her log where he stands
    (`person.spoke`, his own and shown him), heard by her stations within earshot; None
    when the speaker is no visitor, or a captive (package 74's road)."""
    from freesail.orders.prompt import world_of
    from freesail.world import knowledge
    from freesail.world.captive import _hearers, is_captive
    from freesail.world.movement import hull_name, hull_of
    from freesail.world.places import place_words

    world = world_of(ship)
    if world is None or speaker is not None:
        return None
    person = knowledge.players_visitor(world)
    if person is None or is_captive(person):
        return None
    words = " ".join(str(words).split())
    if not words:
        what, verb = ("the question", "Ask") if asked else ("the words", "Tell")
        raise OrderError(f"{verb} the captain what? Say {what} after the name.")
    place = str(getattr(person, "where", "") or "quarterdeck")
    home = hull_of(world, str(getattr(person, "home", "") or ""))
    of = f", a visitor of the {hull_name(home)}" if home is not None else ", a visitor"
    who = f"{person.name}{of}, {place_words(place)}"
    if asked:
        question = words.rstrip("?")
        line = f"{who}, asks the captain: {question}?"
    else:
        line = f"{who}, to the captain: {words}"
    for h in _hearers(world, place):
        h.hear(line)
    data = {"station": CAPTAIN, "words": words, "place": place}
    return "person.spoke", line, data


def handle(ship: Any, text: str) -> tuple[str, str, dict[str, Any]]:
    """The station sentence carried out; a word told or a question put with where it was said and
    who heard it (`hearing.said_between`), as a `say` has them."""
    kind, line, data = _handle(ship, text)
    if kind in ("agent.told", "agent.asked") and not data.get("by") and "heard_by" not in data:
        from freesail.orders.prompt import world_of
        from freesail.world.hearing import said_between

        data = data | said_between(world_of(ship), str(data.get("speaker") or ""))
    return kind, line, data


def _handle(ship: Any, text: str) -> tuple[str, str, dict[str, Any]]:
    verb = recognises(text, ship)
    extra = getattr(ship, "extra", None) or {}
    agents = extra.get("agents")
    seat = extra.get("player_seat")  # the player's seat at a station (package 40)
    journals = extra.get("agent_journals") or {}
    if agents is None:
        raise OrderError("This world has no stations for agents; it was made without them.")
    norm = normalise(text).replace(" , ", " ")
    by, officer = _speaker(ship)
    said_by = {"by": by} if by else {}
    speaker = _station_speaking(ship) if not by else None
    if verb in ("ask", "tell", "show the journal of"):
        # the director is above the game (spec M7b §6; package 50): nobody asks it or tells
        # it on deck, and its journal is its log, read by name and never in the play log
        named = _station_named(norm, verb, ship)
        if named == "director":
            raise OrderError(
                "The director is above the game: nobody asks or tells it on deck, and its "
                "log is read by name, 'the director's log', at the prompt (the player's "
                "brief is given with 'director: brief ...', and his word to it apart from "
                "the game with 'director: <words>')."
            )
    if verb in ("say", "hail"):
        return _say(ship, verb, text)
    if verb in (
        "you have the deck",
        "i have the deck",
        "you may",
        "you may not",
        GENERAL_GRANT,
        GENERAL_TAKEN,
    ):
        if by:
            raise OrderError(
                f"'{norm}' is the captain's own word to the {OFFICER}, not a standing order's."
            )
        return _deck(ship, agents, verb, text, seat)
    if verb in ("ask", "tell") and not by:
        _within_hail(ship, text, verb)
        routed = _to_a_visitor(ship, text, verb, speaker)
        if routed is None:
            routed = _to_the_director(ship, text, verb, speaker)
        if routed is not None:
            return routed
    if verb == "ask":
        station, question = _split_ask(text, ship)
        if station == CAPTAIN and not by:
            heard = _visitor_to_the_captain(ship, question, speaker, asked=True)
            if heard is not None:
                return heard
        if not by and _player_captain(ship, station, agents, seat):
            return _to_the_player_captain(station, question, speaker, asked=True)
        speaker = speaker or (_visitor_speaking(ship) if not by else None)
        if not by and _kind_of(ship, station) == "lookout" and _held_now(ship, station) is None:
            # package 45c (the owner's interview of 2026-10-15): the masthead answers from
            # what is in sight when nobody holds the station, as its own hails are made
            return _the_masthead_answers(ship, station, question, speaker, said_by)
        if station == CAPTAIN and speaker is not None and _held(agents, station, seat) is None:
            raise OrderError(
                "Her captain here goes by his own orders, and answers no question; nobody else is "
                "at the captain's station."
            )
        agent = _manned(agents, station, seat)
        if speaker is not None and speaker["station"] == station:
            raise OrderError(f"The {station} asks itself nothing; ask another station.")
        return (
            "agent.asked",
            agent.put_question(question, by=by, officer=officer, speaker=speaker),
            {"station": station, "question": question, **said_by}
            | ({"speaker": speaker["station"]} if speaker else {}),
        )
    if verb == "tell":
        station, words = _split_ask(text, ship, verb="tell")
        if speaker is not None and speaker["station"] == station:
            # a station's own word is never its wake (package 65, step 2)
            raise OrderError(f"The {station} tells itself nothing; tell another station.")
        if station == CAPTAIN and not by:
            # a captive's words to the captor's captain (package 74, the design's §3.2): read
            # for his parole while one is asked of him, the line said where he stands
            heard = _captive_to_the_captain(ship, words, speaker)
            if heard is None:
                # a visitor's to her captain (package 98, the lead's addition (b))
                heard = _visitor_to_the_captain(ship, words, speaker)
            if heard is not None:
                return heard
        if not by and _player_captain(ship, station, agents, seat):
            return _to_the_player_captain(station, words, speaker)
        speaker = speaker or (_visitor_speaking(ship) if not by else None)
        held = _held(agents, station, seat)
        if (held is None or not held.started or held.agent.released) and not by:
            # the captain's own word is kept (a station a replay has yet to seat is held by
            # nobody yet); a standing order's firing to nobody is refused as it always was,
            # or a book would fill the journal every glass
            kept = _keep_word(ship, station, words, speaker)
            if _kind_of(ship, station) == "lookout":
                # package 45c: the ship's own lookout at the masthead answers the word
                kind, said, data = kept
                return (
                    kind,
                    f"{said}. The masthead answers: aye aye, sir; in sight: "
                    f"{_in_sight_words(ship)}",
                    {**data, "by_rule": True},
                )
            return kept
        agent = _manned(agents, station, seat)
        if not by and (speaker is None or speaker["station"] == CAPTAIN):
            given = _authority_told(agent, station, words)
            if given is not None:
                return given
        return (
            "agent.told",
            agent.put_word(words, by=by, officer=officer, speaker=speaker),
            {"station": station, "words": words, **said_by}
            | ({"speaker": speaker["station"]} if speaker else {}),
        )
    if verb in ("show the journal of", "stand down", "resume") and _a_model_speaks(speaker):
        _refuse_to_a_model(verb, norm, ship, speaker)
    if verb == "show the journal of":
        m = _JOURNAL.match(norm)
        assert m is not None
        station = _station_in(m.group("who") or m.group("who2") or "", ship) or ""
        from freesail.agents.journal import journal_seen
        from freesail.orders.prompt import world_of

        world = world_of(ship)
        journal = journal_seen(world, station) if world is not None else journals.get(station)
        if journal is None:
            raise OrderError(f"There is no {station}'s journal; no {station} has been stationed.")
        # a query, like `state` and the book's listing: answered in the log, not journaled
        return "query.journal", "\n".join(journal.lines()), {"station": station}
    m = (_STAND_DOWN if verb == "stand down" else _RESUME).match(norm)
    assert m is not None
    station = _station_in(m.group("who") or m.groupdict().get("who2") or "", ship) or ""
    agent = _manned(agents, station, seat)
    if verb == "stand down":
        return (
            "agent.stand_down",
            agent.request_stand_down("the captain's order", by="the captain"),
            {"station": station},
        )
    return "agent.resume", agent.resume("the captain"), {"station": station}


# The words a model's station is refused with when it gives the human's orders to another
# station (package 117; the consent brief's *Being stopped* and *The journal*: the stop
# and the pause are the human's, and a journal is its keeper's)
REFUSED_TO_A_MODEL = {
    "stand down": (
        "Standing a station down is the human's to do, at the prompt, and not a station's: "
        "the {station} keeps its station. Its holder may stand down by its own word."
    ),
    "resume": (
        "A pause is answered by the human, at the prompt, and not by a station: the {station} "
        "stays as it is until the human resumes it or stands it down."
    ),
    "show the journal of": (
        "The {station}'s journal is its keeper's, read by the human at the prompt and by a "
        "later holder of the station, and not by another station while it is held."
    ),
}


def _a_model_speaks(speaker: dict[str, str] | None) -> bool:
    """Whether the sentence is a model's at its station (`_station_speaking`), not the
    player's at his seat (whose words are the human's)."""
    return speaker is not None and not speaker.get("words", "").endswith(", the player")


def _refuse_to_a_model(verb: str, norm: str, ship: Any, speaker: dict[str, str]) -> None:
    """`stand down`, `resume` and `show the journal of` another station, from a model's
    station: refused in words (package 117). A station's own journal is its own to read."""
    if verb == "show the journal of":
        m = _JOURNAL.match(norm)
        who = (m.group("who") or m.group("who2") or "") if m else ""
    else:
        m = (_STAND_DOWN if verb == "stand down" else _RESUME).match(norm)
        who = (m.group("who") or m.groupdict().get("who2") or "") if m else ""
    station = _station_in(who, ship) or who or "station"
    if verb == "show the journal of":
        if station == speaker.get("station"):
            return  # its own
        extra = getattr(ship, "extra", None) or {}
        held = _held(extra.get("agents") or {}, station, extra.get("player_seat"))
        if held is None or not getattr(held, "started", True) or held.agent.released:
            return  # a journal nobody holds now is read as before
    raise OrderError(REFUSED_TO_A_MODEL[verb].format(station=station))


def _addressed(ship: Any, text: str, verb: str) -> tuple[Any, Any, Any] | None:
    """(the world, whoever speaks, whom his word or his question is to); None where the people have
    not been mustered (nobody has moved), nobody stands behind the actor, or the words name
    nobody."""
    from freesail.orders.prompt import world_of
    from freesail.world import movement

    world = world_of(ship)
    if world is None or not movement._mustered(world):
        return None
    actor = str((getattr(ship, "extra", None) or {}).get("order_actor") or "captain")
    me = movement.person_of_actor(world, actor)
    if me is None:
        return None
    norm = " ".join(text.split())
    head = r"(?:tell|say\s+to)" if verb == "tell" else "ask"
    m = re.match(rf"^{head}\s+(?:the\s+)?(?P<rest>.+)$", norm, re.I)
    rest = normalise(m.group("rest") if m else norm)
    station = _station_in(rest, ship)
    stations = getattr(world, "stations", None)
    them = None
    if station is not None and stations is not None:
        try:
            them = stations.holder(station)
        except Exception:  # a binding that cannot be read names nobody
            them = None
    else:
        words = rest.split()
        for n in range(min(4, len(words)), 0, -1):
            try:
                them = world.people.find(" ".join(words[:n]))
            except Exception:
                them = None
            if them is not None:
                break
    return None if them is None else (world, me, them)


def to_one_beside_him(ship: Any, text: str, verb: str) -> bool:
    """Whether a word or a question of a man ashore, or in the boat, is to one who is there with
    him: it is no order called across to the ship."""
    from freesail.world import movement

    found = _addressed(ship, text, verb) if verb in ("tell", "ask") else None
    if found is None:
        return False
    world, me, them = found
    there = not (me is them or me.aboard or them.aboard) and me.where == them.where
    return there and movement.within_hail(world, me, them)


def _within_hail(ship: Any, text: str, verb: str) -> None:
    """The reach of a word or a question (spec M7b §17; package 53): to a person aboard
    from aboard, or ashore from ashore at the same port; aboard and ashore are out of hail
    of each other, and the refusal says so and what reaches him (a letter by the boat).
    Nothing is checked where the people have not been mustered (nobody has moved)."""
    from freesail.world import movement

    found = _addressed(ship, text, verb)
    if found is None:
        return
    world, me, them = found
    if them is me or movement.within_hail(world, me, them):
        return
    raise OrderError(
        f"{them.name} is {movement.where_words(world, them)}, and you are "
        f"{movement.where_words(world, me)}: he is out of hail. A letter by the boat reaches "
        "him, or go where he is."
    )


def _visitor_named(ship: Any, who: str) -> tuple[Any, int] | None:
    """A visitor aboard whom nobody holds, whom the words begin with ("Mr Gray", "the carpenter of
    the Archer"), and how many words name him; None for none (carried fault 323)."""
    from freesail.orders.prompt import world_of
    from freesail.world import orders as world_orders

    world = world_of(ship)
    people = getattr(world, "people", None)
    words = str(who).replace(" , ", " ").split()
    if people is None or not words or not getattr(people, "_built", False):
        return None
    aboard = people.visitors()
    if not aboard:
        return None
    held = {person for _st, person, _who in world_orders.held_stations(world) if person}
    for n in range(min(8, len(words)), 0, -1):
        found = people.find_aboard(" ".join(words[:n]))
        if found is not None and any(found is p for p in aboard):
            return None if found.name in held else (found, n)
    return None


def _to_a_visitor(
    ship: Any, text: str, verb: str, speaker: dict[str, str] | None
) -> tuple[str, str, dict[str, Any]] | None:
    """A word or a question to a visitor whom nobody holds, named by his name or by his post in his
    own ship: put to the director where one is seated, else a word is said to him where he is, and
    a question is refused, for nobody would answer it. None for anybody else."""
    from freesail.agents import director as director_mod
    from freesail.orders.prompt import world_of

    norm = " ".join(text.split())
    head = r"(?:tell|say\s+to)" if verb == "tell" else "ask"
    m = re.match(rf"^{head}\s+(?:the\s+)?(?P<rest>.+)$", norm, re.I)
    found = _visitor_named(ship, normalise(m["rest"])) if m is not None else None
    if found is None:
        return None
    person, n = found
    world = world_of(ship)
    words = _after_words(m["rest"], n).lstrip(",:").strip()
    if verb == "ask" and director_mod.seated(world) is None:
        raise OrderError(f"{person.name} is a visitor here, and nobody answers for him.")
    try:
        return director_mod.ask_unheld(world, person, words, verb, speaker)
    except ValueError as e:
        raise OrderError(str(e)) from None


def _unheld_person(ship: Any, who: str) -> tuple[Any, int] | None:
    """A person nobody holds whom the words begin with (package 52), and how many words
    name him, while a director is seated: one of the people or a man of the muster by his
    trade (`People.of_the_company`, drawing nobody), not a person a model or the player
    holds. None with no director seated, so that the rules answer as they did."""
    from freesail.agents import director as director_mod
    from freesail.orders.prompt import world_of
    from freesail.world import orders as world_orders

    world = world_of(ship)
    if world is None or director_mod.seated(world) is None:
        return None
    people = getattr(world, "people", None)
    if people is None:
        return None
    held = {person for _st, person, _who in world_orders.held_stations(world) if person}
    words = " ".join(str(who).split()).split()
    for n in range(min(4, len(words)), 0, -1):
        head = " ".join(words[:n])
        try:
            person = people.of_the_company(head, draw=False)
        except Exception:  # a world with no muster
            person = None
        if person is not None:
            return (None, n) if person.name in held else (person, n)
    return None


def _to_the_director(
    ship: Any, text: str, verb: str, speaker: dict[str, str] | None
) -> tuple[str, str, dict[str, Any]] | None:
    """`ask` or `tell` put to a person nobody holds, with a director seated (package 52):
    the line, the director told (`director.ask_unheld`); None where the sentence is the
    rules' as before (no director, a station held, the masthead, a person held)."""
    from freesail.agents import director as director_mod
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    if world is None or director_mod.seated(world) is None:
        return None
    norm = " ".join(text.split())
    head = r"(?:tell|say\s+to)" if verb == "tell" else "ask"
    m = re.match(rf"^{head}\s+(?:the\s+)?(?P<rest>.+)$", norm, re.I)
    rest = m.group("rest") if m else norm
    station = _station_in(normalise(rest), ship)
    if station is not None:
        if _held_now(ship, station) is not None or _kind_of(ship, station) == "lookout":
            return None
        stations = getattr(world, "stations", None)
        person = stations.holder(station) if stations is not None else None
        found = _unheld_person(ship, person.name) if person is not None else None
        if found is None or found[0] is None:
            return None
        station, words = _split_ask(text, ship, verb=verb)
        if verb == "tell":
            # the word kept for whoever takes the station, as before, and the director told
            kept = _keep_word(ship, station, words, speaker)
            director_mod.ask_unheld(world, found[0], words, "tell", speaker, journal=False)
            return kept
    else:
        found = _unheld_person(ship, normalise(rest))
        if found is None or found[0] is None:
            return None
        n = found[1]
        words = _after_words(rest, n).lstrip(",:").strip()
        for lead in ("to ", "for "):
            if words.lower().startswith(lead) and len(words.split()) > 1:
                words = words[len(lead) :]
                break
    if speaker is not None and found[0] is not None:
        bound = getattr(world, "stations", None)
        if bound is not None and bound.holder(speaker["station"]) is found[0]:
            raise OrderError(f"The {speaker['station']} asks itself nothing; ask another.")
    person = found[0]
    if person not in world.people.all:
        # a man of the muster by his trade, drawn now that he is spoken to
        person = world.people.of_the_company(person.role) or person
    try:
        return director_mod.ask_unheld(world, person, words, verb, speaker)
    except ValueError as e:
        raise OrderError(str(e)) from None


def _station_named(norm: str, verb: str, ship: Any) -> str | None:
    """The station a sentence names, for the director's refusal (package 50)."""
    if verb == "show the journal of":
        m = _JOURNAL.match(norm)
        who = (m.group("who") or m.group("who2") or "") if m else ""
        return _station_in(who, ship)
    try:
        station, _ = _split_ask(norm, ship, verb=verb)
    except OrderError:
        return None
    return station


def _kind_of(ship: Any, station: str) -> str:
    """The kind of the station of that name aboard (package 45c): its binding's, else the
    name."""
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    stations = getattr(world, "stations", None) if world is not None else None
    binding = stations.binding(station) if stations is not None else None
    return binding.kind if binding is not None else station


# The words of a question to the masthead that ask for the land, or for the other sail
# (package 45c); any other question is answered with everything in sight.
_LAND_WORDS = ("land", "shore", "coast", "light", "mark", "headland", "rock", "breakers")
_SAIL_WORDS = ("sail", "ship", "stranger", "vessel", "brig", "cutter", "frigate", "colours")


def _in_sight_words(ship: Any, about: str = "") -> str:
    """What the ship's own lookout can say from the readings (package 45c): the strangers
    with what is made out of each when the question is of the other sail, the land when
    it is of the land, else everything in sight by the last look."""
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    view = getattr(world, "readings", None) if world is not None else None
    if view is None:
        return "nothing to be seen from the masthead"
    q = about.lower()
    if any(w in q for w in _SAIL_WORDS):
        got = view.value("strangers")
        if isinstance(got, dict):
            return str(got.get("words") or "no sail in sight")
    if any(w in q for w in _LAND_WORDS):
        got = view.value("land")
        if isinstance(got, dict):
            nearest = got.get("nearest")
            if isinstance(nearest, dict) and nearest.get("words"):
                return str(nearest["words"])
            return f"land {got.get('words') or 'not in sight'}"
    got = view.value("in_sight")
    if isinstance(got, dict):
        return str(got.get("words") or "nothing in sight")
    return "nothing to be seen from the masthead"


def _the_masthead_answers(
    ship: Any, station: str, question: str, speaker: Any, said_by: dict[str, Any]
) -> tuple[str, str, dict[str, Any]]:
    """`ask the lookout <question>` with nobody at the lookout's station (package 45c; the
    owner's interview of 2026-10-15, models addressing the lookout when nobody held it):
    the ship's own lookout answers from the readings, as his hails are made, and the
    answer is the order's line, so that the asker has it at once."""
    if not " ".join(str(question).split()):
        raise OrderError(f"Ask the {station} what? Say the question after the name.")
    words = _in_sight_words(ship, question)
    who = f"the {speaker['station']}" if speaker else "the captain"
    return (
        "agent.asked",
        f"The masthead answers {who} (nobody holds the {station}'s station; the ship's own "
        f"lookout): {words}.",
        {"station": station, "question": question, "by_rule": True, **said_by}
        | ({"speaker": speaker["station"]} if speaker else {}),
    )


def _player_captain(ship: Any, station: str, agents: dict[str, Any], seat: Any) -> bool:
    """Whether a word or a question goes to the captain held by the player at the prompt
    (package 68, R-13): the captain's station named, no harness or seat holding it, and
    the player at the prompt holding it by the rule of reach (`world.orders.
    held_stations`: no model at the captain's station and the player seated nowhere
    else). Every model officer's report to a player captain was kept for "nobody" before."""
    if station != CAPTAIN or _held(agents, station, seat) is not None:
        return False
    from freesail.orders.prompt import world_of
    from freesail.world.orders import held_stations

    world = world_of(ship)
    if world is None or not _the_players(world):
        return False  # a consort's captain is the game's own, and no question reaches the player
    return any(
        name == CAPTAIN and who == "the player at the prompt"
        for name, _person, who in held_stations(world)
    )


def _the_players(world: Any) -> bool:
    """Whether the hull at hand is the one the player at the prompt commands."""
    players = getattr(world, "players", None)
    own = getattr(world, "own", world)
    return players is None or players is own or players is world


def captain_answers(world: Any) -> bool:
    """Whether a question to the captain of the hull at hand reaches anyone: a model at his
    station, the player seated there or at the prompt."""
    from freesail.agents.harness import holder_of

    if holder_of(world, CAPTAIN) is not None:
        return True
    return _player_captain(world.ship, CAPTAIN, getattr(world, "agents", None) or {}, None)


def _to_the_player_captain(
    station: str, words: str, speaker: dict[str, str] | None, asked: bool = False
) -> tuple[str, str, dict[str, Any]]:
    """A word or a question to the captain held by the player at the prompt (package 68,
    R-13): the line itself is what reaches him, notable in the play log under the
    speaker's own mark and place; nothing is kept in a journal for nobody."""
    words = " ".join(str(words).split())
    if not words:
        what, verb = ("the question", "Ask") if asked else ("the words", "Tell")
        raise OrderError(f"{verb} the {station} what? Say {what} after the name.")
    if speaker is None or speaker["station"] == station:
        raise OrderError(f"The {station} tells himself nothing; tell another station.")
    who = f"{speaker['words'][:1].upper()}{speaker['words'][1:]}"
    data: dict[str, Any] = {"station": station, "speaker": speaker["station"], "to_player": True}
    if asked:
        question = words.rstrip("?")
        line = f"{who}, {speaker['place']}, asks the {station}: {question}?"
        return "agent.told", line, data | {"question": question}
    line = f"{who}, {speaker['place']}, to the {station}: {words}"
    return "agent.told", line, data | {"words": words}


def _keep_word(
    ship: Any, station: str, words: str, speaker: dict[str, str] | None = None
) -> tuple[str, str, dict[str, Any]]:
    """`tell the <station> <words>` to a station nobody holds (package 37l; the review of
    gate 5c's playtests, G17: the words were refused and lost): kept in the station's
    journal and passed to whoever takes it next, in its first sample; the log says so,
    under the speaker's own mark (package 68, R-13: "The captain to the captain" was
    printed whoever spoke). What it takes back of what is held over there for the model that was
    is ended, and said (package 152: `reports.take_back_held_over`)."""
    from freesail.agents.journal import WORD_KEPT_KIND, journal_of
    from freesail.orders.prompt import world_of

    words = " ".join(str(words).split())
    if not words:
        raise OrderError(f"Tell the {station} what? Say the words after the name.")
    world = world_of(ship)
    journals = (getattr(ship, "extra", None) or {}).get("agent_journals")
    if world is None or journals is None:
        raise OrderError(f"There is no {station} at the station; nobody has been stationed there.")
    journal = journal_of(world, station)  # the person's (package 45c)
    ended = ""
    last = (getattr(world, "agents", None) or {}).get(station)
    if last is not None and last.agent.released:
        from freesail.world import reports

        ended = reports.take_back_held_over(ship, last.agent, words, speaker)
        ended = f". {ended}" if ended else ""
    if speaker is not None:
        if speaker["station"] == station:
            raise OrderError(f"The {station} tells itself nothing; tell another station.")
        who = f"{speaker['words'][:1].upper()}{speaker['words'][1:]}"
        journal.append(
            world,
            f"A word from {speaker['words']}, kept for whoever takes the station: {words}",
            WORD_KEPT_KIND,
        )
        return (
            "agent.told",
            f"{who}, {speaker['place']}, to the {station}: {words} (nobody holds the "
            f"station; the words are kept in its journal for whoever takes it){ended}",
            {"station": station, "words": words, "kept": True, "speaker": speaker["station"]},
        )
    journal.append(
        world, f"The captain's word, kept for whoever takes the station: {words}", WORD_KEPT_KIND
    )
    return (
        "agent.told",
        f"The captain to the {station}: {words} (nobody holds the station; the words are kept "
        f"in its journal for whoever takes it){ended}",
        {"station": station, "words": words, "kept": True},
    )


def _manned(agents: dict[str, Any], station: str, seat: Any = None) -> Any:
    agent = _held(agents, station, seat)
    if agent is None:
        raise OrderError(f"There is no {station} at the station; nobody has been stationed there.")
    return agent


def _held(agents: dict[str, Any], station: str, seat: Any = None) -> Any:
    """Who holds a station: its harness, or the player's seat at it (package 40;
    `agents.seat`), to which the captain's sentences go as to a harness. One that a replay has
    made ahead of its time (`Harness.awaited`) holds nothing (nudge 555)."""
    agent = agents.get(station)
    if getattr(agent, "awaited", False):
        agent = None
    if agent is None and seat is not None and seat.station.name == station:
        return None if seat.agent.released else seat
    return agent


def _deck(
    ship: Any, agents: dict[str, Any], verb: str, text: str, seat: Any = None
) -> tuple[str, str, dict[str, Any]]:
    """The deck's sentences (package 37), carried out by the officer's harness, or by
    the player's seat at the station (package 40)."""
    from freesail.world.movement import is_a_visitors

    text, deck = _his_deck_words(text)
    if _HAND_OVER.match(deck):
        raise OrderError(
            f"'hand over the deck' is the {OFFICER}'s own order, given with his note; the "
            "captain takes the deck with 'I have the deck'."
        )
    # a grant to a station named before the comma (package 41: 'master, you may heave
    # to'), the officer's otherwise; the deck's own sentences are the officer's
    target = OFFICER
    if verb in ("you may", "you may not"):
        m_who = _ALLOW.match(deck)
        who_said = " ".join((m_who.group("who") or "").split()) if m_who else ""
        if who_said:
            named = _station_in(who_said, ship)
            if named is None:
                raise OrderError(
                    f"'{who_said}' names no station aboard to allow a thing to; say the "
                    "station or its person before the comma ('master, you may heave to')."
                )
            target = named
    elif verb in ("you have the deck", "i have the deck"):
        target = _officer_meant(ship, agents, verb, deck, seat)
    agent = _held(agents, target, seat)
    kept = verb == "i have the deck" and agent is not None and agent.agent.deck_held_over
    if verb in ("you have the deck", "i have the deck") and (
        not kept
        and (
            agent is None
            or agent.agent.released
            or (verb == "i have the deck" and _has_none(agent))
        )
    ):
        _say_who_could(ship, verb, target)
    if agent is None:
        if target == OFFICER:
            raise OrderError(
                f"There is no {OFFICER} at the station; a model's door seats one first "
                "(docs/agents/Harness.md), and then the captain gives the deck."
            )
        raise OrderError(f"There is no {target} at the station; nobody has been stationed there.")
    if is_a_visitors(agent.station):
        # "Mr Newton, you may weigh", of a visitor from another ship: his own weighed by it when he
        # was home (the play's reader on de02c661, nudge 568; the rule of carried fault 343)
        who = str(getattr(agent.station, "person", "") or f"the {target}")
        raise OrderError(
            f"{who} is a visitor here, of another ship's company: a captain gives leave to work a "
            "ship to his own officers."
        )
    if verb == "you have the deck":
        m = _GIVE_DECK.match(deck)
        assert m is not None
        who = " ".join((m.group("who") or "").split())
        if who and target != OFFICER and _station_in(normalise(who), ship) == target:
            who = ""  # the station named by its number or its person: he is the one meant
        return (
            "agent.deck",
            agent.give_deck(
                by="the captain", name=who, by_a_model=_a_model_speaks(_station_speaking(ship))
            ),
            {"station": target, "deck": "given", "name": who},
        )
    if verb == "i have the deck":
        from freesail.agents import watches
        from freesail.orders.prompt import world_of

        taken = agent.take_deck(by="the captain")
        others = watches.taken_from_the_others(world_of(ship), agent, "the captain")
        return (
            "agent.deck",
            f"{taken} {others}".rstrip(),
            {"station": target, "deck": "taken"},
        )
    if verb == GENERAL_GRANT:
        _, words = _general(text) or (verb, "")
        return (
            "agent.deck",
            agent.allow_general(words),
            {"station": OFFICER, "general": True, "words": words},
        )
    if verb == GENERAL_TAKEN:
        return (
            "agent.deck",
            agent.disallow_general(),
            {"station": OFFICER, "general": False},
        )
    m = _ALLOW.match(deck)
    assert m is not None
    from freesail.world import reports

    given = _authority_told(agent, target, f"{verb} {m.group('rest')}")
    if given is not None:
        return given  # "Mr Pearce, you may work the ship"
    held = agent.agent  # his state: the named leave is his word like any other (`world.leave`)
    rest = reports.whom_he_means(ship, held, m.group("rest").strip(" ."))
    if (who := re.fullmatch(r"(?:send|pass the word) for (him|her|them)", rest)) is not None:
        raise OrderError(
            f"Nobody has been named that '{who[1]}' could be: say whom the {target} may send for "
            "('you may send for the carpenter')."
        )
    grant = read_grant(ship, None, rest, said=True, station=target)
    if verb == "you may not":
        data = {"station": target, "disallowed": grant.verb, "thing": grant.thing}
        if not any(g.verb == grant.verb for g in agent.grants()):
            # leave he gave by telling him, and not by name, is ended by the same words
            change = reports.keep_captains_word(ship, held, f"you may not {rest}")
            if not (change.ended or change.less or change.note) and not grant.words:
                # "you may not set": whatever he had told him to set
                change = reports.disallow_by_name(ship, held, grant, rest) or change
            if change.ended or change.less or change.note:
                return "agent.deck", agent.told_no(rest, change), data
        return "agent.deck", agent.disallow(grant.verb, grant=grant, as_said=rest), data
    if held.released and (bounded := reports.bound_held_over(ship, held, grant, rest)):
        # nobody is there, and the leave held over for the model that was takes his bound
        data = {"station": target, "allowed": grant.verb, "words": grant.words}
        agent.note(f"{bounded} Nobody was at the station.", kind="agent.deck")
        said = f"Nobody is at the {target}'s station. {bounded}"
        return "agent.deck", said, data | {"thing": grant.thing}
    if (held.has_deck or not agent.station.has_authority) and not reports.said_no_to(
        ship, held, rest
    ):
        _not_his_already(agent, grant, rest)
    return (
        "agent.deck",
        agent.allow(grant.verb, grant.words, grant=grant, as_said=rest),
        {"station": target, "allowed": grant.verb, "words": grant.words, "thing": grant.thing},
    )


def _authority_told(agent: Any, station: str, words: str) -> tuple[str, str, dict[str, Any]] | None:
    """`you may work the ship` and its like said to an officer by name, or told him, which gives the
    captain's general authority as the sentence alone does (carried fault 621: it gave nothing and
    said nothing), and the taking back of it, where he has it; None for other words."""
    found = _general(_ASSENT.sub("", " ".join(words.split())))
    if found is None:
        return None
    verb, tail = found
    if verb == GENERAL_GRANT:
        data = {"station": station, "general": True, "words": tail}
        return "agent.deck", agent.allow_general(tail), data
    if not agent.agent.general:
        return None
    return "agent.deck", agent.disallow_general(), {"station": station, "general": False}


def _has_none(held: Any) -> bool:
    return not (held.agent.deck or held.agent.deck_lost)


def _say_who_could(ship: Any, verb: str, target: str) -> None:
    """The refusal of a word about the deck that finds nobody to have it at the station meant, where
    another officer is there (carried fault 572: it did not speak of him); else the older one."""
    from freesail.agents import watches
    from freesail.agents.harness import holder_of
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    others = watches.who_else_could(world, target) if world is not None else ""
    if not others:
        return
    if verb == "i have the deck":
        raise OrderError(f"No officer has the deck; it is the captain's already. {others}")
    if holder_of(world, target) is None:
        raise OrderError(f"There is no {target} at the station. {others}")


def _officer_meant(ship: Any, agents: dict[str, Any], verb: str, deck: str, seat: Any) -> str:
    """Which officer's station the deck's sentence is to, where a ship has several of the
    kind (package 53; spec M7b §17): `Mr Russell, you have the deck` or `third officer,
    you have the deck` to the station his name or its own names; `I have the deck` from
    whichever of them has it; the officer of the watch's otherwise, as always."""
    from freesail.agents.agent import officer_stations
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    if world is None:
        return OFFICER
    officers = officer_stations(world)
    if len(officers) < 2:
        return OFFICER
    if verb == "you have the deck":
        m = _GIVE_DECK.match(deck)
        who = " ".join(((m.group("who") if m else "") or "").split())
        named = _station_in(normalise(who), ship) if who else None
        if named in officers:
            return named
        return OFFICER
    for mark in ("deck", "deck_lost"):  # he who has it; else one paused who would have it again
        for name in officers:
            held = _held(agents, name, seat)
            if held is not None and not held.agent.released and getattr(held.agent, mark, False):
                return name
    for name in officers:  # nobody has it: one whose deck is held over, with nobody there
        held = _held(agents, name, seat)
        if held is not None and getattr(held.agent, "deck_held_over", False):
            return name
    return OFFICER


def _verb_in(rest: str) -> tuple[str | None, str]:
    """The vocabulary's verb the captain's allowance names, longest first, and his words
    after it (his condition, kept as said)."""
    verb, _, words = _verb_and_phrase(rest)
    return verb, words


def _verb_and_phrase(rest: str) -> tuple[str | None, str, str]:
    """(the verb, the phrase of it the words began with, the words after it); (None, "",
    "") when the words begin with no order the officer could be allowed."""
    from freesail.orders.vocabulary import load_vocabulary

    vocab = load_vocabulary()
    words = rest.split()
    # an order whose phrase ends in a word that wants a thing after it, granted whole:
    # 'you may shape a course' is `shape a course for`, for any place
    if " ".join(words) in _WHOLE:
        verb = _WHOLE[" ".join(words)]
        return verb, verb, ""
    for phrase in vocab.verb_phrases:  # longest first
        pw = phrase.split()
        if words[: len(pw)] == pw:
            verb = vocab.phrase_to_verb[phrase]
            spec = vocab.verbs[verb]
            if spec.level in ("driver", "reading") or spec.object in ("standing", "station"):
                return None, "", ""
            return verb, phrase, " ".join(words[len(pw) :])
    return None, "", ""


_WHOLE = {
    "shape a course": "shape a course for",
    "shape courses": "shape a course for",
}


# The words that begin the captain's condition after the thing a grant names: 'you may
# shape a course for Brest if the wind serves'.
_CONDITION = re.compile(
    r"\s+(?=(?:if|when|whenever|unless|until|till|while|once|after|before|as|should|"
    r"provided|so long as|but only|only)\b)"
)


def thing_named(ship: Any, verb: str, phrase: str, said: str) -> tuple[str, str] | None:
    """The thing an order names, where the order's own reader knows it (package 37g, item
    17): (what it is checked by, the order with it in words), or None when the order
    names nothing a grant is checked by. A place for `shape a course for` (a feature of
    the chart by its name, or a position pricked on it), an anchor by its name for the
    ground tackle's orders, a person for `send for`. `phrase` is the verb's words as
    said (an anchor or a person may be named in them: `weigh the small bower`, `call
    the carpenter`), `said` the words after them."""
    from freesail.orders.vocabulary import load_vocabulary

    spec = load_vocabulary().verbs.get(verb)
    if spec is None:
        return None
    said = " ".join(str(said or "").split())
    if verb == "shape a course for":
        if not said:
            return None
        from freesail.orders.navigation import _position_in

        pricked = _position_in(said)
        if pricked is not None:
            from freesail.world.geo import format_position

            where = format_position(pricked)
            return f"place:{where}", f"{verb} {where}"
        nav = (getattr(ship, "extra", None) or {}).get("navigation")
        chart = getattr(getattr(nav, "world", None), "chart", None)
        if chart is None:
            return None
        from freesail.world.reckoning import _key

        key = _key(said)
        for f in chart.features.values():
            if _key(f.name) == key or _key(f.modern) == key:
                return f"place:{f.id}", f"{verb} {f.name}"
        return None
    if spec.object == "anchor":
        from freesail.orders.ground_tackle import _anchor_in_phrase

        name = _anchor_in_phrase(f"{phrase} {said}")
        if name is None:
            return None
        head = phrase if _anchor_in_phrase(phrase) else f"{verb}, the {name}"
        return f"anchor:{name}", head
    if verb == "send for":
        who = said
        if phrase.startswith("call the "):
            who = f"{phrase.removeprefix('call the ')} {said}".strip()
        nav = (getattr(ship, "extra", None) or {}).get("navigation")
        people = getattr(getattr(nav, "world", None), "people", None)
        person = people.find(who) if people is not None and who else None
        if person is None:
            return None
        return f"person:{person.name}", f"send for {person.name}"
    return None


def allowed_in(ship: Any, text: str) -> tuple[str, str, str] | None:
    """(the station, "may" | "may not", his words) of a sentence that allows or forbids a station an
    order by name; None of any other."""
    m = _allows(_his_deck_words(text)[1])
    if m is None:
        return None
    who = " ".join((m.group("who") or "").split())
    station = _station_in(who, ship) if who else OFFICER
    kind = "may not" if m.group("not") else "may"
    return None if station is None else (station, kind, m.group("rest").strip(" ."))


def read_grant(
    ship: Any, verb: str | None, rest: str, said: bool = False, station: str = OFFICER
) -> Grant:
    """The captain's grant from his words (package 37g, item 17). With `verb` None, `rest`
    is everything after `you may`: the order is the vocabulary's verb they begin with,
    longest first (refused in words when they begin with none, or when two orders are
    joined in one sentence); with a verb given, `rest` is his words after it (a grant a
    checkpoint from before this package holds, read as one given today). The thing the
    words name, where the order's own reader knows it, is what the grant is checked by;
    the words after it, or all of them when they name no such thing, are his condition,
    kept as said. A place the chart has not got is refused when the grant is said
    (`said`), as the order itself would be."""
    phrase = verb or ""
    if verb is None:
        verb, phrase, words = _verb_and_phrase(rest)
        if verb is None:
            raise OrderError(
                f"'{rest}' names no order the {station} could be allowed; say the order's "
                "words first ('you may tack ship if the land closes within two miles'), or "
                "'you may work the ship' for his general authority."
            )
        first = words.split()[0] if words.split() else ""
        if first in ("and", "or"):
            raise OrderError(
                f"'{rest}' joins two orders, and a grant names one: say each in its own "
                f"sentence ('you may {phrase}', and then the other)."
            )
    else:
        words = rest
    words = " ".join(str(words).split())
    head, tail = words, ""
    found = thing_named(ship, verb, phrase, head)
    if found is None and words:
        # his condition after the thing: tried at each place a condition's word begins
        for m in _CONDITION.finditer(words):
            head, tail = words[: m.start()], words[m.end() :]
            found = thing_named(ship, verb, phrase, head)
            if found is not None:
                break
    if found is None:
        if said and verb == "shape a course for" and words:
            # a place the chart has not got, refused now in the order's own words
            nav = (getattr(ship, "extra", None) or {}).get("navigation")
            if nav is not None and getattr(nav.world, "chart", None) is not None:
                place = _CONDITION.split(words)[0]
                raise OrderError(
                    f"The chart has no place named '{place}', so no course for it can be "
                    "allowed; name a place of the chart, or say 'you may shape a course' "
                    "for any."
                )
        return Grant(verb, words)
    key, thing = found
    return Grant(verb, tail, thing=thing, key=key)


def _not_his_already(agent: Any, grant: Grant, rest: str) -> None:
    """A grant that resolves to an order the officer may give already grants nothing, and
    is refused with the longer orders that begin with the same word named (package 37g,
    item 17; the report's 8.2, item 13: `You may set the reckoning` was logged "may set
    (the reckoning)", the sail verb, and the order was refused three seconds later;
    `You may let go` granted nothing for the anchor)."""
    from freesail.orders.vocabulary import load_vocabulary

    domain = getattr(agent, "domain", None)
    if domain is None:
        return
    vocab = load_vocabulary()
    spec = vocab.verbs[grant.verb]
    if domain.why_not(grant.verb, spec.object, spec.level) is not None:
        return
    first = rest.split()[0] if rest.split() else ""
    longer: list[str] = []
    for phrase in vocab.verb_phrases:
        if not phrase.startswith(first + " "):
            continue
        verb = vocab.phrase_to_verb[phrase]
        vs = vocab.verbs[verb]
        if vs.level in ("driver", "reading") or vs.object in ("standing", "station"):
            continue
        if domain.why_not(verb, vs.object, vs.level) is None:
            continue
        if phrase == verb and verb not in longer:
            longer.append(verb)
    named = (
        " The longer orders that begin with the same word: "
        + ", ".join(f"'you may {v}'" for v in longer)
        + "."
        if longer
        else " No longer order begins with that word; say the order as the officer would "
        "give it ('you may steer', 'you may tack ship')."
    )
    station = getattr(getattr(agent, "station", None), "name", OFFICER)
    raise OrderError(
        f"'{rest}' reads as the order '{grant.verb}', which the {station} may give "
        f"already, so it would allow nothing.{named}"
    )
