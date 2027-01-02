"""The orders of the colours, the signals, the private signal, the lights and the hail
(spec M7 §1 to §5; package 71; `docs/design/Design-Signals.md`).

    hoist the colours               her own colours shown (the ensign and the jack)
    hoist French colours            another nation's: false colours, the ruse the law allowed
    hoist false colours             until the first shot (the principal enemy's when none named)
    haul down the colours           none shown; under fire it is the strike, and says so
    hoist the ensign union down     the signal of distress (with `fire a gun to leeward`, 70's)
    strike the colours              70's, kept in the gunnery; the state is written here
    show the private signal         the month's challenge, to the stranger in hand or named
    answer the private signal       the month's reply (refused in words with no table aboard)
    make the signal to tack         a signal of the book by its meaning: the numerary by day,
    make the signal: enemy in       the night book by night, the fog book's gun in fog; the
      sight bearing NW              qualifiers read from the words; `No. 16` by number
    make the telegraphic signal:    Popham's free sentence, a hoist a word (a well-built book
      England expects ...           with a dictionary; refused in words otherwise)
    answer the signal               the answering pendant to the last signal read (by night
                                    her night book's light)
    repeat the signal               the last signal read, made again (the repeating ship)
    haul down the signal            the hoists flying come down
    hoist the lights                a stern lantern (or `hoist the top lights`) by night
    show no lights                  darken ship
    keep the fog signals            the bell at anchor, the gun or the drum under way, in fog
    cease the fog signals
    hoist the broad pendant         a commodore's broad pendant at the main (package 76)
    hoist a second ensign at the    the ensigns doubled, the second at the main topgallant
      main                          masthead, as in action
    hoist the jack                  the jack at the jackstaff at anchor, at the fore under way
    make the Spanish private        another nation's challenge, where the ship holds that
      signal                        nation's table (a captured book, an ally's papers)
    make the private signals in     every table held, one after another, three minutes a
      succession                    hoist for the answer (the Java's move, 1812)
    hail her / hail the brig        the speaking trumpet within hail: the standard hail, or
    hail the Nancy: what ship is    the words given, answered by her body (`world.hail`);
    hail the brig what ship is that the colon optional, the sail told from the words
      that?
    say to the brig: heave to

The making of a signal is an evolution (`data/evolutions/make_signal.yaml`: three hands at
the halyards, a minute a hoist); the hoist breaks out on the ship's body where every
lookout sees it. The orders are recognised by their words before the vocabulary
(`recognises`), because the signal's meaning and the hail's words are free text.
"""

from __future__ import annotations

import re
from typing import Any

from freesail.orders.errors import OrderError
from freesail.orders.grammar import Order
from freesail.orders.prompt import world_of

__all__ = ["SIGNAL_VERBS", "execute", "handle", "read", "recognises"]

Result = tuple[str, str, dict[str, Any]]

SIGNAL_VERBS: tuple[str, ...] = (
    "hoist the colours",
    "hoist false colours",
    "haul down the colours",
    "hoist the ensign union down",
    "show the private signal",
    "answer the private signal",
    "make the signal",
    "make the telegraphic signal",
    "answer the signal",
    "repeat the signal",
    "haul down the signal",
    "hoist the lights",
    "show no lights",
    "keep the fog signals",
    "cease the fog signals",
    "hail",
    # package 76 (item 8): the flags of command and identity, and the private signal in
    # another nation's form
    "hoist the broad pendant",
    "hoist a second ensign",
    "hoist the jack",
    "make another nation's private signal",
    "make the private signals in succession",
    # package 102 (step 4): the ship dressed in the fashion of the day, and undressed
    "dress ship",
    "undress ship",
)

_FORMS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "hoist the colours",
        re.compile(
            r"^(?:hoist|show|run up|set|wear)\s+(?:our|the|her|your)?\s*(?:own\s+|true\s+)?"
            r"(?:colours|colors|ensign|flag)(?:\s+(?:again|up))?$"
        ),
    ),
    (
        "hoist false colours",
        re.compile(
            r"^(?:hoist|show|run up|wear)\s+(?:the\s+|a\s+)?(?P<nation>false|the enemy's|enemy|"
            r"[a-z-]+(?:\s+[a-z-]+)?)\s+(?:colours|colors|ensign|flag)$"
        ),
    ),
    (
        "haul down the colours",
        re.compile(
            r"^(?:haul down|lower|take in|douse)\s+(?:the|our)\s+(?:colours|colors|ensign|flag)$"
        ),
    ),
    (
        "hoist the ensign union down",
        re.compile(
            r"^(?:hoist|show|make)\s+(?:the\s+)?(?:ensign union down|signal of distress|"
            r"a signal of distress|the signal of distress|distress signal|union down)$"
        ),
    ),
    (
        "show the private signal",
        re.compile(
            r"^(?:show|make|hoist)\s+(?:the|our|her)\s+private signal(?:\s+to\s+(?P<to>.+))?$"
        ),
    ),
    (
        "answer the private signal",
        re.compile(r"^(?:answer|reply to)\s+(?:the|her|their)\s+private signal$"),
    ),
    (
        "make the telegraphic signal",
        re.compile(
            r"^(?:make|hoist)\s+(?:the\s+)?telegraphic signal(?:\s*[:,]\s*|\s+)(?P<words>.+)$",
            re.IGNORECASE,
        ),
    ),
    (
        "make the signal",
        re.compile(
            r"^(?:make|hoist)\s+(?:the|a)\s+(?:(?P<book>night|fog|convoy)\s+)?signal"
            r"(?:\s*[:,]\s*|\s+)(?P<words>.+)$",
            re.IGNORECASE,
        ),
    ),
    (
        "answer the signal",
        re.compile(
            r"^(?:answer|acknowledge)\s+(?:the|her|it|his|their)?\s*(?:signal|it)?$|"
            r"^hoist the answering (?:pennant|pendant)$"
        ),
    ),
    (
        "repeat the signal",
        re.compile(r"^repeat\s+(?:the|her|his|it|that)\s*(?:signal)?$|^repeat it$"),
    ),
    (
        "haul down the signal",
        re.compile(
            r"^(?:haul|take)\s+(?:it\s+)?down(?:\s+the\s+signals?)?$|^haul down the signals?$"
        ),
    ),
    (
        "hoist the lights",
        re.compile(
            r"^(?:hoist|show|light|burn)\s+(?:the|a|our)?\s*(?P<which>stern lantern|stern light|"
            r"top lights|toplights|lights|lanterns|poop lantern|a light)$"
        ),
    ),
    (
        "show no lights",
        re.compile(r"^(?:show no lights|douse (?:the|all) lights|no lights|darken ship)$"),
    ),
    (
        "keep the fog signals",
        re.compile(
            r"^(?:keep|make|begin)\s+(?:the\s+)?fog signals?$|^ring the bell$|"
            r"^(?:keep the bell going|fire the fog gun|fire the fog guns)$"
        ),
    ),
    (
        "cease the fog signals",
        re.compile(r"^(?:cease|stop|belay)\s+(?:the\s+)?(?:fog signals?|bell)$"),
    ),
    # package 76 (item 8): appended, so that the forms above keep their places
    (
        "hoist the broad pendant",
        re.compile(
            r"^(?:hoist|wear|break out|fly|show)\s+(?:the|a|his|my|our)\s+"
            r"(?:commodore's\s+)?broad (?:pendant|pennant)$"
        ),
    ),
    (
        "hoist a second ensign",
        re.compile(
            r"^(?:hoist|show|run up|wear)\s+(?:a\s+)?(?:second|another)\s+(?:ensign|colours)"
            r"(?:\s+at\s+the\s+main(?:\s+topgallant\s+mast-?head)?)?$|"
            r"^double the (?:ensigns|colours)$"
        ),
    ),
    (
        "hoist the jack",
        re.compile(r"^(?:hoist|show|run up|wear)\s+(?:the|a|our)\s+(?:union\s+)?jack$"),
    ),
    (
        "make another nation's private signal",
        re.compile(
            r"^(?:make|show|hoist)\s+the\s+(?P<nation>[a-z]+(?:\s+[a-z]+)?)\s+private signal"
            r"(?:\s+to\s+(?P<to>.+))?$"
        ),
    ),
    (
        "make the private signals in succession",
        re.compile(
            r"^(?:make|show|hoist)\s+the\s+private signals\s+in\s+succession"
            r"(?:\s+to\s+(?P<to>.+))?$"
        ),
    ),
    # package 98, step 7 (the owner's further note of 2026-11-09): each flag of command
    # hauled down by its name, as its hoist; appended, so that the forms above keep places
    (
        "haul down the broad pendant",
        re.compile(
            r"^(?:haul down|strike|lower|take in|haul in)\s+(?:the|his|my|our)\s+"
            r"(?:commodore's\s+)?broad (?:pendant|pennant)$"
        ),
    ),
    (
        "haul down the second ensign",
        re.compile(
            r"^(?:haul down|strike|lower|take in)\s+(?:the\s+)?(?:second|other)\s+"
            r"(?:ensign|colours)(?:\s+at\s+the\s+main(?:\s+topgallant\s+mast-?head)?)?$"
        ),
    ),
    (
        "haul down the jack",
        re.compile(r"^(?:haul down|strike|lower|take in)\s+(?:the|our)\s+(?:union\s+)?jack$"),
    ),
    # package 102 (step 4): appended, so that the forms above keep their places
    (
        "dress ship",
        re.compile(
            r"^dress\s+(?:the\s+|our\s+)?ship(?:\s+overall|\s+with\s+(?:the\s+|her\s+)?flags)?$"
        ),
    ),
    (
        "undress ship",
        re.compile(
            r"^(?:undress\s+(?:the\s+|our\s+)?ship|take\s+down\s+the\s+dressing|"
            r"haul\s+down\s+the\s+dressing(?:\s+flags)?)$"
        ),
    ),
)
# The addressee of a hail: 'her', a name, 'the <sail>' or 'a <sail>'; the words after a colon
# or a comma, or after a space with no colon (the colon optional: 'hail the brig what ship
# is that'), the sail's words then told from the words said by `hail_parts`. The verb in any
# capitals (the owner's second test, 2026-10-31: 'Hail the schooner' was refused as the
# lookout's eleven times, and 'hail the schooner' taken); the addressee's capital still
# tells a name from the lookout's words.
# (carried fault 543: a name in small letters is a name too, where a ship is known by it).
_ADDRESSEE = r"(?P<rest>\S.*)"
_HAIL = re.compile(rf"^(?i:hail)\s+{_ADDRESSEE}$")
_SAY_TO = re.compile(rf"^(?i:say\s+to)\s+{_ADDRESSEE}$")
# The words after 'the' that address the deck or a station, never a sail: a hail of these
# is the lookout's hail of the deck or a station sentence (`orders.stations`).
_NOT_A_SAIL = ("deck", "masthead", "lookout", "watcher", "master", "captain", "officer", "boat")
# The words that stand for whichever sail is meant, and so name none after 'a': 'hail a sail
# two points on the bow' is the lookout's.
_ANY_SAIL = ("her", "him", "them", "stranger", "sail", "chase", "enemy", "ship", "vessel", "boat")
_SAIL_WORDS = (
    *_ANY_SAIL,
    "brig",
    "cutter",
    "frigate",
    "schooner",
    "lugger",
    "smack",
    "sloop",
    "privateer",
    "merchantman",
    "stranger's",
    # the rates and the rigs the lookout calls a ship by (`world.ships.DESCRIPTIONS`): the
    # hail is heard as 'A sixty-four, within hail, hails us', and is answered in those words
    "sixty-four",
    "seventy-four",
    "razee",
    "brig-sloop",
    "chasse-maree",
    "chasse-marée",
    # package 90's men of war, keyed before their files come (docs/design/Plan-Package90.md
    # §5.1 item 7)
    "corvette",
    "xebec",
    "three-decker",
    "polacre",
    "tartane",
    "bilander",
)


# the rest of 'a ship of the line', 'a brig of war', which end in no sail's word
_OF = ("of the line", "of war")
# a sail's word that may stand before the key a page gives her ('the brig KEY'); never a word for
# whichever is in hand, nor 'the boat', which is ours to send
SAIL_NOUNS = tuple(w for w in _SAIL_WORDS if w not in ("her", "him", "them", "chase", "boat"))


def _norm(text: str) -> str:
    s = " ".join(str(text).split()).strip().rstrip(".!")
    s = s.replace("’", "'")
    if len(s) > 1 and s[0] == s[-1] and s[0] in "\"'":
        s = s[1:-1].strip().rstrip(".!")  # the whole line in quotes, as the grammar reads it
    return s


def sail_words(ship: Any, text: str, verb: str) -> str:
    """The words of a signal order (`recognises`' verb) that name the sail it is made to: a
    hail's, a private signal's; "" where the order names none."""
    s = _norm(text)
    if verb == "hail":
        m = _HAIL.match(s) or _SAY_TO.match(s)
        parts = hail_parts(ship, m) if m is not None else None
        return parts[0] if parts is not None else ""
    if "to" in (pat := _form_of(verb)).groupindex and (m := pat.match(s.lower())) is not None:
        return m.group("to") or ""
    return ""


def table_aboard(world: Any, text: str, verb: str) -> bool:
    """Whether the ship holds the table a private signal is made from (`_private` and
    `_private_of` refuse the order without it before they read the sail's words)."""
    from freesail.world import signals as S

    if verb == "show the private signal":
        return S.table_of(world) is not None
    held = S.held_tables(world)
    if verb == "make another nation's private signal":
        m = _form_of(verb).match(_norm(text).lower())
        return m is not None and _nation_words(world.ship, m.group("nation")) in held
    return bool(held)


def recognises(text: str, ship: Any = None) -> str | None:
    """The signal order the words are (its canonical verb), or None. A hail is
    recognised only when it names a sail (else it is the lookout's hail of the deck)."""
    s = _norm(text)
    low = s.lower()
    for verb, pat in _FORMS:
        if pat.match(low if verb not in ("make the signal", "make the telegraphic signal") else s):
            if verb == "hoist false colours" and not _nation_words(
                ship, pat.match(low).group("nation")
            ):
                continue
            if verb == "make another nation's private signal" and _nation_words(
                ship, pat.match(low).group("nation")
            ) in (None, "enemy"):
                continue
            return verb
    m = _HAIL.match(s) or _SAY_TO.match(s)
    if m is not None and hail_parts(ship, m) is not None:
        return "hail"
    return None


def hail_parts(ship: Any, m: re.Match[str]) -> tuple[str, str] | None:
    """(the sail's words, the words to say) from a hail's or a 'say to' match, or None
    when the line hails no sail (the lookout's 'hail sail ho', 'say to the watcher').
    With a colon or a comma the sail is what stands before the first of them, when that
    names a sail ('hail the brig: what ship is that?', 'say to her, heave to'); without
    one, or when it does not, the sail is the shortest head of the line that names a sail
    in sight ('the brig', 'the fore topsail schooner', 'her') and the rest is said to her
    ('hail the brig what ship is that', 'say to the Nancy heave to, I am sending a
    boat'). A name without 'the' ('hail Nancy what ship is that') is a sail only when a
    sail of that name is on the sea, so that the lookout's 'hail Sail ho' stays his. The
    sail by 'a' ('hail a topsail schooner: ho there', as the log calls her) wants her rig
    or her rate, and is never the lookout's own report ('hail a brig on the lee bow'). The
    head never crosses a colon or a comma: 'say to the master: the brig has tacked' and
    'hail the deck: the brig is bearing away' hail no sail (the master's word, the
    lookout's hail), whatever sail the words after the mark name."""
    rest = m.group("rest").strip()
    tokens = rest.split()
    low = tokens[0].lower()
    by_rig = low in ("a", "an")
    from freesail.world import lookout

    if _the_lookout_speaks(ship) and (lookout.SAIL_BY_NAME or by_rig):
        # the lookout hails the deck, never a sail (package 95; the brig off Falmouth's
        # lesson 2: "hail The pilot's cutter is out of sight" is his report of her)
        return None
    cut = re.match(r"^(?P<who>[^:,]+?)\s*[:,]\s*(?P<words>.*)$", rest)
    if low.rstrip(",:") in ("her", "him", "them"):
        # 'hail her Pilot cutter, we have no need': she is hailed, and all the rest is said
        return tokens[0].rstrip(",:"), " ".join(tokens[1:]).strip(" ,:")
    hers = _HER_MASTER.match(cut.group("who")) if cut is not None and m.re is _SAY_TO else None
    if hers is not None and _the_master_of_a_sail(ship, hers):
        return hers.group("sail"), cut.group("words")
    if m.re is _SAY_TO and _begins_with_a_person(ship, tokens):
        return None  # 'say to Pearce: well done' is said to Mr Pearce, whatever ship is the Pearce
    if tokens[0][:1].islower() and low != "the" and not by_rig:
        return _by_a_small_name(ship, rest, cut)
    if cut is not None and _names_a_sail(ship, cut.group("who"), by_rig):
        who = cut.group("who")
        if not (_a_sails_word(who.lower()) and _names_a_sail_sooner(ship, who.split(), by_rig)):
            return who, cut.group("words")
    if low != "the" and not by_rig:
        name = tokens[0].rstrip(",:")
        return (name, " ".join(tokens[1:]).strip(" ,:")) if _found_on_the_sea(ship, name) else None
    # the heads stop at the first token that ends in a colon or a comma
    last = len(tokens)
    for i, token in enumerate(tokens):
        if token.endswith((":", ",")):
            last = i + 1
            break
    for n in range(2, last + 1):
        head = " ".join(tokens[:n]).rstrip(",:")
        if n < last and " ".join(tokens[n : n + 3]).lower().startswith(_OF):
            continue  # 'the ship', of 'the ship of the line'
        if _names_a_sail(ship, head, by_rig):
            n = _longest_sail_head(ship, tokens, n, last, by_rig)
            head = " ".join(tokens[:n]).rstrip(",:")
            return head, " ".join(tokens[n:]).strip(" ,:")
    return None


# 'say to the master of the brig: where bound?': the one who commands a sail in sight, hailed
_HER_MASTER = re.compile(
    r"^(?i:the\s+)?(?i:master|captain|commander|skipper|commodore)\s+of\s+(?P<sail>(?i:the)\s+\S.*)$"
)


def _the_master_of_a_sail(ship: Any, m: re.Match[str]) -> bool:
    """Whether the words are for the one who commands another sail, and for nobody aboard here
    (the play reader: they went to this ship's own master)."""
    sail = m.group("sail")
    people = getattr(world_of(ship) if ship is not None else None, "people", None)
    if sail.lower() == "the ship" or not _names_a_sail(ship, sail):
        return False
    return getattr(people, "find_aboard", lambda _w: None)(m.group(0)) is None


def _names_a_sail_sooner(ship: Any, tokens: list[str], by_rig: bool) -> bool:
    """Whether a sail is named before the words end, which then run on into what is said to her:
    'the brig we have seen a boat', and not 'the merchant brig' or 'the brig of war'."""
    for n in range(2, len(tokens)):
        if not " ".join(tokens[n : n + 3]).lower().startswith(_OF):
            if _names_a_sail(ship, " ".join(tokens[:n]), by_rig):
                return True
    return False


def _known_by_name(ship: Any, name: str) -> bool:
    """Whether a ship is known by this whole name, in whatever letters: the lookout's name for a
    sail in sight, or that of a ship on the sea whose name is not hidden from this deck."""
    from freesail.world.lookout import sail_known_as
    from freesail.world.ships import name_hidden

    world = world_of(ship) if ship is not None else None
    said = " ".join(name.lower().split())
    if world is None or not said or said in _SAIL_WORDS:
        return False
    if sail_known_as(world, said) is not None:
        return True
    return any(
        str(v.name).lower().removeprefix("the ") == said and not name_hidden(str(v.id))
        for v in getattr(getattr(world, "vessels", None), "vessels", None) or ()
        if not getattr(v, "done", False)
    )


def _by_a_small_name(ship: Any, rest: str, cut: re.Match[str] | None) -> tuple[str, str] | None:
    """'hail archer: ...', 'hail archer what news': the ship known by the name, and the words; None
    where none is, and the hail is the lookout's ('hail sail ho')."""
    if cut is not None:
        who = cut.group("who")
        return (who, cut.group("words")) if _known_by_name(ship, who) else None
    tokens = rest.split()
    for n in range(min(4, len(tokens)), 0, -1):
        if _known_by_name(ship, " ".join(tokens[:n])):
            return " ".join(tokens[:n]), " ".join(tokens[n:])
    return None


def _the_lookout_speaks(ship: Any) -> bool:
    """Whether the order is the lookout's, by its actor (a model or the player at his
    station)."""
    from freesail.agents.agent import LOOKOUT

    actor = str((getattr(ship, "extra", None) or {}).get("order_actor") or "")
    world = world_of(ship) if ship is not None else None
    stations = getattr(world, "stations", None) if world is not None else None
    if stations is None or not actor.startswith("the "):
        return False
    return stations.kind_of(actor.split(" (", 1)[0].removeprefix("the ")) == LOOKOUT


def _found_on_the_sea(ship: Any, name: str) -> bool:
    world = world_of(ship) if ship is not None else None
    sea = getattr(world, "vessels", None) if world is not None else None
    if sea is None:
        return False
    try:
        return sea.find(name.strip()) is not None
    except Exception:  # noqa: BLE001 - a view with no finder
        return False


def _begins_with_a_person(ship: Any, tokens: list[str]) -> bool:
    """Whether what is said is said to a person aboard, by name or by post, with whom the words
    begin, and no sail is known by that name (carried fault 536: 'say to Mr Chambers Then pass the
    word to him, ...' was taken for a hail to a ship, for the "him" before its comma)."""
    from freesail.world.lookout import sail_known_as

    world = world_of(ship) if ship is not None else None
    people = getattr(world, "people", None) if world is not None else None
    if not hasattr(people, "answers_to"):
        return False
    head: list[str] = []
    for token in tokens[:8]:
        head.append(token.rstrip(",:.;!?"))
        who = " ".join(head)
        bare = who[4:] if who.lower().startswith("the ") else who
        if bare.lower() not in ("the", "a", "an", "mr", "captain"):
            aboard = people.answers_to(bare) or people.find_aboard(bare) is not None
            if aboard and sail_known_as(world, bare) is None:
                return True
        if token != head[-1]:
            break  # the name ends at its comma or its colon
    return False


def _a_sails_word(words: str) -> bool:
    """Whether the words end in a sail's: her rig, her rate, 'of the line', 'of war'."""
    return words.split()[-1] in _SAIL_WORDS or words.endswith(_OF)


def _names_a_sail(ship: Any, who: str, by_rig: bool = False) -> bool:
    w = " ".join(str(who or "").lower().split())
    for article in ("the ", "an ", "a "):
        if w.startswith(article):
            w = w[len(article) :]
            break
    if not w or w.split(" ")[0] in _NOT_A_SAIL:
        return False
    if by_rig:
        return _a_sails_word(w) and w.split()[-1] not in _ANY_SAIL
    if _a_sails_word(w):
        return True
    if _sail_with_clauses(w):
        return True  # 'the brig on the larboard quarter', 'the sail bearing NE' (package 95)
    world = world_of(ship) if ship is not None else None
    sea = getattr(world, "vessels", None) if world is not None else None
    if sea is not None:
        try:
            if sea.find(who.strip()) is not None:
                return True
        except Exception:  # noqa: BLE001 - a view with no finder
            pass
    # the name a sail in sight has given, a false one too, as the lookout says her (carried
    # fault 186: every other order took her by it, and a hail found no such sail)
    from freesail.world.lookout import sail_known_as

    return world is not None and sail_known_as(world, w) is not None


def _sail_with_clauses(words: str) -> bool:
    """Whether the words name a sail by her kind and the lookout's clauses (her quarter,
    her bearing, her distance, her side of us by the wind; package 95): a clause said, and
    before it a sail's word or none ('the sail on the starboard bow', 'the brig bearing NE by
    N distant a mile')."""
    from freesail.world import lookout

    said = lookout.read_sail_words(words) if lookout.SAIL_BY_NAME else None
    if said is None:
        return False
    if (said.quarter, said.bearing_deg, said.distance_m, said.ward) == (None,) * 4:
        return False
    return not said.name or _a_sails_word(said.name)


def _longest_sail_head(ship: Any, tokens: list[str], n: int, last: int, by_rig: bool) -> int:
    """The head of a hail's line that names a sail, from its shortest (`n` words) out to
    the lookout's clauses after it ('hail the brig on the larboard quarter what ship is
    that' hails the brig on the larboard quarter; package 95); `n` when no clause
    follows, as before."""
    from freesail.world.lookout import read_sail_words

    short = read_sail_words(" ".join(tokens[:n]).rstrip(",:"))
    for m in range(last, n, -1):
        head = " ".join(tokens[:m]).rstrip(",:")
        said = read_sail_words(head)
        if said is None or short is None or said.name != short.name:
            continue
        if _sail_with_clauses(head) and _names_a_sail(ship, head, by_rig):
            return m
    return n


def _nation_words(ship: Any, words: str) -> str | None:
    """The nation id the words name ('french', 'the enemy's'), or None."""
    w = " ".join(str(words or "").lower().split())
    if w in ("false", "the enemy's", "enemy", "enemys"):
        return "enemy"
    world = world_of(ship) if ship is not None else None
    nations = getattr(world, "nations", None) if world is not None else None
    if nations is None:
        from freesail.world.nations import load_nations

        nations = load_nations()
    found = nations.find(w)
    if found is None and w.endswith("'s"):
        found = nations.find(w[:-2])
    return found.id if found is not None else None


def read(ship: Any, text: str) -> Order:
    """The order read whole (a standing order's action at give time): the verb and the
    words after it, nothing done."""
    verb = recognises(text, ship)
    if verb is None:
        raise OrderError(f"'{text}' is no signal order.")
    s = _norm(text)
    return Order(text=s.lower(), verb=verb, verb_phrase=verb, object=s)


def handle(ship: Any, text: str) -> Result:
    """Carry out a signal order from its words."""
    verb = recognises(text, ship)
    if verb is None:
        raise OrderError(f"'{text}' is no signal order.")
    return execute(
        ship, Order(text=_norm(text).lower(), verb=verb, verb_phrase=verb, object=_norm(text))
    )


# The orders after which what flies where is set again at once (package 76, item 8)
_FLAG_VERBS = (
    "hoist the colours",
    "hoist false colours",
    "haul down the colours",
    "hoist the ensign union down",
    "hoist the broad pendant",
    "hoist a second ensign",
    "hoist the jack",
    "haul down the broad pendant",
    "haul down the second ensign",
    "haul down the jack",
)

# The flag of command each haul-down order names (package 98, step 7), the key of
# `world.flags.ORDERED` and the locker's `ordered_flags`.
_HAULED_DOWN = {
    "haul down the broad pendant": "broad pendant",
    "haul down the second ensign": "second ensign",
    "haul down the jack": "jack",
}


def execute(ship: Any, order: Order) -> Result:
    result = _execute(ship, order)
    if order.verb in _FLAG_VERBS:
        from freesail.world.flags import refresh_world

        world = world_of(ship)
        if world is not None:
            refresh_world(world)
    return result


def _tell_the_director(ship: Any, world: Any, hail: dict[str, Any]) -> None:
    """The hail put to the director where one is seated (`director.hail_passed`; carried fault
    346), said as the one who gave it: a station by its words, a visitor by his name, else her
    captain, and his ship where she is not the player's."""
    from freesail.agents import director
    from freesail.orders.stations import _station_speaking
    from freesail.world import knowledge

    if director.seated(world) is None:
        return
    vessel = world.vessels.get(str(hail["id"]))
    if vessel is None:
        return
    speaker = _station_speaking(ship)
    visitor = knowledge.players_visitor(world) if speaker is None else None
    who = speaker["words"] if speaker else visitor.name if visitor is not None else "the captain"
    hull = getattr(world, "own", None) or world
    if hull is not director.director_hull(world):
        who += f", of the {str(ship.name).removeprefix('the ')},"
    director.hail_passed(hull, vessel, str(hail["words"]), hail.get("answer"), who)


def _form_of(verb: str) -> re.Pattern[str]:
    return next(pat for v, pat in _FORMS if v == verb)


def _execute(ship: Any, order: Order) -> Result:
    from freesail.world import signals as S

    world = world_of(ship)
    if world is None:
        raise OrderError("She sails alone, with no other sail to see a flag: no world.")
    verb = order.verb
    raw = str(order.object or order.text)
    low = raw.lower()
    locker = S.player_locker(world)
    tick = int(world.clock.tick)
    nations = getattr(world, "nations", None)
    if verb == "hoist the colours":
        return _hoist_own(world, locker, tick)
    if verb == "hoist false colours":
        m = _FORMS[1][1].match(low)
        return _hoist_false(world, locker, tick, m.group("nation") if m else "false")
    if verb == "haul down the colours":
        return _haul_down_colours(world, locker, tick)
    if verb == "hoist the ensign union down":
        if locker.colours.state == "struck":
            raise OrderError("The colours are struck; nothing flies to turn union down.")
        S.set_colours(locker.colours, nations, "distress", S.own_nation(world), tick)
        text = (
            "The ensign hoisted union down: the signal of distress to every ship in sight "
            "(a gun to leeward with it is the custom: 'fire a gun to leeward')."
        )
        return (
            "colours.changed",
            text,
            {"verb": verb, "level": 1, "state": "distress", "own": True, "notable": True},
        )
    if verb == "show the private signal":
        m = _FORMS[4][1].match(low)
        return _private(world, locker, tick, reply=False, to_words=m.group("to") if m else None)
    if verb == "answer the private signal":
        return _private(world, locker, tick, reply=True)
    if verb == "make the telegraphic signal":
        m = _FORMS[6][1].match(raw)
        return _telegraphic(world, locker, tick, m.group("words") if m else "")
    if verb == "make the signal":
        m = _FORMS[7][1].match(raw)
        book = (m.group("book") or "").lower() if m else ""
        return _make(world, locker, tick, m.group("words") if m else raw, book)
    if verb == "answer the signal":
        return _answer(world, locker, tick)
    if verb == "repeat the signal":
        return _repeat(world, locker, tick)
    if verb == "haul down the signal":
        from freesail.world.movement import visitors_ship

        his = visitors_ship(ship)
        down = locker.haul_down(tick, to=his)
        if not down and his:
            raise OrderError(
                "No signal of yours is flying to haul down; her own are her captain's."
            )
        if not down:
            raise OrderError("No signal is flying to haul down.")
        text = "The signal hauled down: " + "; ".join(h.words() for h in down) + "."
        return "signal.down", text, {"verb": verb, "level": 1}
    if verb == "hoist the lights":
        # its form by its verb (fault 112: by its place, `_FORMS[10]`, it read "haul down the
        # signal"'s, matched nothing, and every light hoisted was the stern lantern)
        m = _form_of(verb).match(low)
        which = (m.group("which") if m else "lights") or "lights"
        kind = "top lights" if "top" in which else "stern lantern"
        locker.lights = kind
        text = (
            f"The {kind} hoisted"
            + (" (a stern lantern, as a ship in company shows)" if kind == "stern lantern" else "")
            + "; she may be seen at the range a light carries by night."
        )
        return "lights.changed", text, {"verb": verb, "level": 1, "lights": kind}
    if verb in ("hoist the broad pendant", "hoist a second ensign", "hoist the jack"):
        return _hoist_flag(world, locker, verb)
    if verb in _HAULED_DOWN:
        return _haul_down_flag(world, locker, verb)
    if verb == "make another nation's private signal":
        m = _form_of(verb).match(low)
        nid = _nation_words(world.ship, m.group("nation")) if m else None
        return _private_of(world, locker, tick, [nid or ""], m.group("to") if m else None)
    if verb == "make the private signals in succession":
        m = _form_of(verb).match(low)
        held = list(S.held_tables(world))
        return _private_of(world, locker, tick, held, m.group("to") if m else None)
    if verb == "dress ship":
        return _dress(world, locker, tick)
    if verb == "undress ship":
        return _undress(world, locker, tick)
    if verb == "show no lights":
        locker.lights = "none"
        text = "No lights shown: the lanterns doused, the ship darkened."
        return "lights.changed", text, {"verb": verb, "level": 1, "lights": "none"}
    if verb == "keep the fog signals":
        return _fog_signals(world, locker, tick, True)
    if verb == "cease the fog signals":
        return _fog_signals(world, locker, tick, False)
    if verb == "hail":
        from freesail.world import hail as H

        m = _HAIL.match(raw) or _SAY_TO.match(raw)
        who, words = hail_parts(ship, m) or (m.group("rest"), "")
        result = H.hail_order(world, who, words)
        _tell_the_director(ship, world, result[2])
        return result
    raise OrderError(f"'{order.text}' is no signal order the ship knows.")


# -- the colours ---------------------------------------------------------------------------


def _sev(name: str) -> Any:
    from freesail.core.events import Severity

    return getattr(Severity, name)


def _hoist_own(world: Any, locker: Any, tick: int) -> Result:
    from freesail.world import signals as S

    own = S.own_nation(world)
    c = locker.colours
    if c.state == "struck":
        raise OrderError(
            "The colours are struck: they are not hoisted again in this game (what follows a "
            "strike is the prize's package)."
        )
    was = c.state
    if was == "shown" and c.nation == own:
        return (
            "colours.changed",
            f"Her own colours are flying already ({c.words(world.nations)}).",
            {
                "verb": "hoist the colours",
                "level": 1,
                "state": "shown",
                "own": True,
                "notable": True,
            },
        )
    S.set_colours(c, world.nations, "shown", own, tick)
    words = c.words(world.nations)
    if was == "false":
        text = f"Her true colours hoisted: {words}, the false ones down."
    elif was == "distress":
        text = f"The ensign hoisted right way up again: {words}."
    else:
        text = f"The colours hoisted: {words}."
    world.record(
        _sev("NOTABLE"),
        "colours.changed",
        text,
        data={"state": "shown", "nation": own, "own": True},
    )
    return (
        "colours.changed",
        text,
        {"verb": "hoist the colours", "level": 1, "state": "shown", "own": True, "notable": True},
    )


def _hoist_false(world: Any, locker: Any, tick: int, nation_words: str) -> Result:
    from freesail.world import signals as S

    own = S.own_nation(world)
    nations = world.nations
    nid = _nation_words(world.ship, nation_words)
    if nid == "enemy":
        enemies = nations.enemies_of(own)
        if not enemies:
            raise OrderError(
                f"{nations.get(own).name} is at war with nobody: say whose colours to show "
                "('hoist Danish colours')."
            )
        nid = enemies[0]
    if nid is None:
        raise OrderError(f"'{nation_words}' names no nation of the table.")
    if nid == own:
        return _hoist_own(world, locker, tick)
    c = locker.colours
    if c.state == "struck":
        raise OrderError("The colours are struck; no flag is hoisted over a strike.")
    S.set_colours(c, nations, "false", nid, tick)
    words = c.words(nations)
    text = (
        f"False colours hoisted: {words}. The ruse is the law's until the first shot; a gun "
        "fired under them makes her a pirate to every nation."
    )
    world.record(
        _sev("NOTABLE"),
        "colours.changed",
        text,
        data={"state": "false", "nation": nid, "own": True},
    )
    return (
        "colours.changed",
        text,
        {"verb": "hoist false colours", "level": 1, "state": "false", "own": True, "notable": True},
    )


def _haul_down_colours(world: Any, locker: Any, tick: int) -> Result:
    from freesail.world import signals as S

    c = locker.colours
    if c.state == "struck":
        return ("action.struck", "The colours are struck already.", {"level": 1})
    if c.state == "none":
        if S.down_by_the_hour(c):
            # down by the hour, now by order (package 135, step 3; the lead's nudge 239): they
            # stay down at sunrise and in action, and a shot under them is what the law says
            c.by_hour, c.hour_state, c.hour_words = None, "", ""
            text = "No colours are flying: they stay down by order."
            return ("colours.changed", text, {"level": 1, "state": "none"})
        return ("colours.changed", "No colours are flying.", {"level": 1, "state": "none"})
    # under fire, hauling down the colours is the strike by the custom of the sea
    keeper = (getattr(world.ship, "extra", None) or {}).get("damage")
    under_fire = False
    if keeper is not None:
        from freesail.combat.morale import UNDER_FIRE_S

        under_fire = any(tick - t <= UNDER_FIRE_S for t in keeper.struck_by.values())
    if under_fire:
        from freesail.combat.action import strike

        text = strike(world, by_rule=False, words="the colours hauled down under fire")
        return (
            "action.struck",
            text,
            {"verb": "haul down the colours", "level": 1, "by_rule": False},
        )
    S.set_colours(c, world.nations, "none", "", tick)
    text = "The colours hauled down: she shows none."
    return (
        "colours.changed",
        text,
        {
            "verb": "haul down the colours",
            "level": 1,
            "state": "none",
            "own": True,
            "notable": True,
        },
    )


# -- the signals -----------------------------------------------------------------------------


def _start_hoist(
    world: Any, locker: Any, hoist: Any, hoists: int, words: str, evolution: str = "make_signal"
) -> str:
    """The evolution that makes it: the hands at the halyards; the hoist breaks out at the
    end of its minute (`MakeSignalScript` sets the tick when the work begins). The reply to the
    private signal is `answer_private_signal`'s (package 136): at once, behind no work."""
    from freesail.world import signals as S

    ship = world.ship
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    if runner is None:
        return ""
    # the hoist breaks out when the hands run it up, not when it was ordered (a hoist
    # queued behind a wear was read by the other ship before it was up)
    hoist.breaks_out = S.NOT_YET
    hoist.complete_at = None if hoist.complete_at is None else S.NOT_YET
    try:
        text = runner.start(
            ship,
            evolution,
            None,
            {"hoists": int(hoists), "hoist_key": hoist.key, "words": words},
        )
    except OrderError:
        locker.flying = [h for h in locker.flying if h is not hoist]
        raise
    # the signal's own line carries the runner's words, its wait with them: the runner's line of
    # the wait is not said again
    notes = getattr(ship, "notes", None)
    if isinstance(notes, list):
        notes[:] = [n for n in notes if not _turn_wait_of(n, text)]
    return text


def _in_the_book(world: Any, words: str, book: str) -> Any:
    """The book's entry and its qualifiers for the words of a signal; None for none."""
    from freesail.world import signals as S

    books = S.books_for(world)
    if book == "numerary" and _convoy_commodore(world):
        return books.find(words, "convoy") or books.find(words, "numerary")
    found = books.find(words, book)
    if found is None and book == "numerary":
        found = books.find(words, "convoy")
    return found


def signal_meant(ship: Any, text: str) -> tuple[str, Any, dict[str, Any]] | None:
    """The signal an order to make one is of, whether by its words or by its number: (the book, the
    number or, where it has none, the meaning, its qualifiers); None where the words are no such
    order or no signal of the book's."""
    from freesail.world import signals as S

    world = world_of(ship)
    said = _norm(text)
    if world is None or recognises(said, ship) != "make the signal":
        return None
    m = _form_of("make the signal").match(said)
    words, book = (m.group("words"), (m.group("book") or "").lower()) if m else (said, "")
    book = book or S.BOOKS_BY_LIGHT[S.light_now(world)]
    found = _in_the_book(world, _AT_PLACE.sub("", words), book)
    if found is None:
        return None
    entry, qualifiers = found
    return entry.book, entry.number or entry.meaning, dict(qualifiers)


_LITTLE_WORDS = frozenset(
    "a an and are as at be by for from i in is it my no of on or our she so that the their there "
    "they this to us we with you your signal have has not do".split()
)


def _nearest_meanings(world: Any, books: Any, book: str, words: str, most: int = 3) -> str:
    """The book's signals nearest the words he said, with their numbers, for the refusal of a
    signal it has not got (carried fault 494); "" where none shares a word of weight. Two words are
    one where they begin alike ("friendly" and "a friend", "landfall" and "land"). The number is
    said only where it makes that signal as it is given: a commodore with a convoy has it read in
    the convoy's book first, where No. 11 is the order to anchor and no land in sight."""

    def stems(text: str) -> set[str]:
        said = re.findall(r"[a-z]+", str(text).lower())
        return {w[:6] for w in said if len(w) > 2 and w not in _LITTLE_WORDS}

    def alike(a: str, b: str) -> bool:
        return a[:5] == b[:5] or min(len(a), len(b)) > 3 and (a.startswith(b) or b.startswith(a))

    said = stems(words)
    scored = []
    for i, e in enumerate(books.book(book)):
        best = 0.0
        for form in (e.meaning, *e.words):
            has = stems(form)
            shared = sum(any(alike(a, b) for b in has) for a in said)
            if shared:
                best = max(best, shared + shared / len(has | said))
        if best:
            scored.append((-best, i, e))
    scored.sort(key=lambda x: x[:2])

    def by_number(e: Any) -> bool:
        found = _in_the_book(world, f"No. {e.number}", book) if e.number else None
        return found is not None and found[0] is e

    return "; ".join(
        (f"No. {e.number}, " if by_number(e) else "") + f"'{_lower(e.meaning)}'"
        for score, _, e in scored[:most]
        if score <= scored[0][0] / 2
    )


def _make(world: Any, locker: Any, tick: int, words: str, book_said: str) -> Result:
    from freesail.world import movement
    from freesail.world import signals as S

    books = S.books_for(world)
    light = S.light_now(world)
    book = book_said or S.BOOKS_BY_LIGHT[light]
    # package 102 (step 3): a flag signal may name where it flies ('make the signal to tack
    # at the fore', '... at the main yardarm'); the words before the place are the signal's
    place = ""
    m_at = _AT_PLACE.search(words) if book in ("numerary", "convoy") else None
    if m_at is not None:
        from freesail.world.flags import place_of_words

        place = place_of_words(m_at.group("place"))
        if place:
            words = words[: m_at.start()].rstrip(" ,;")
    found = _in_the_book(world, words, book)
    if found is None:
        hint = {
            "numerary": "the book's meanings ('make the signal to chase', 'make the signal: "
            "enemy in sight bearing NW', 'make the signal No. 16')",
            "night": "the night book's few meanings (tack, wear, make sail, shorten sail, "
            "bring to, anchor, chase, the enemy in sight)",
            "fog": "the fog book's few meanings (tack, wear, make sail, shorten sail, bring "
            "to, anchor, the enemy in sight)",
            "convoy": "the convoy instructions' meanings",
        }[book]
        near = _nearest_meanings(world, books, book, words)
        if near:
            raise OrderError(
                f"'{words}' is no signal of the {books.nation} {book} book. The nearest in it: "
                f"{near}. Say the meaning, or the number ('make the signal No. ...')."
                if "No. " in near
                else f"'{words}' is no signal of the {books.nation} {book} book. The nearest in "
                f"it: {near}. Say the meaning."
                if book in ("numerary", "convoy")
                else f"'{words}' is no signal of the {books.nation} {book} book. The nearest in "
                f"it: {near}."
            )
        raise OrderError(
            f"'{words}' is no signal of the {books.nation} {book} book; say one of {hint}."
        )
    entry, qualifiers = found
    if (
        "compass" in entry.qualifiers
        and "compass" not in qualifiers
        and "{compass}" in str(entry.does.get("order", ""))
    ):
        raise OrderError(f"'{entry.meaning}' wants a bearing: '{entry.meaning} bearing NW'.")
    to = None
    if qualifiers.get("ship"):
        v = world.vessels.find(str(qualifiers["ship"]))
        to = v.id if v is not None else None
    # a visitor's is to his own ship and to no other (carried fault 343; nudge 524)
    his = movement.visitors_ship(world.ship)
    if his and to not in (None, his):
        raise OrderError(movement.visitor_at_prompt(world.ship) or "")
    to = his or to
    hoist = S.make_hoist(locker, books, entry, qualifiers, S.own_id(world), tick, to=to)
    if place and entry.book in ("numerary", "convoy"):
        hoist.place = place
    if entry.book == "fog":
        # guns are the signal, and the flags are not to be seen: the hoist is heard when the
        # first gun fires, and the game fires each of its guns at its moment from its words
        # (`world.signals.fire_signal_guns`, package 135's hash B), so that the battery fires
        # no gun of its own for it
        hoist.breaks_out = tick + 30
        text = f"In the fog the signal is made by gun: {entry.fire}, {_lower(entry.meaning)}."
        return (
            "signal.made",
            text,
            {"verb": "make the signal", "level": 1, "hoist": hoist.to_dict(), "notable": True},
        )
    line = _start_hoist(world, locker, hoist, 1, hoist.words())
    text = (
        f"{line.rstrip('.')} ({hoist.words()}, the {_adjective(world)} {entry.book} book; a "
        f"minute to run it up{_to_his_ship(world, his)})."
    )
    text += _nothing_to_see(light, locker, hoist)
    return "signal.ordered", text, {"verb": "make the signal", "level": 1, "hoist": hoist.to_dict()}


# A flag signal's place named at the end of its words (package 102): 'at the fore', 'at the
# mizen topgallant masthead', 'at the main yardarm', 'at the fore topsail yardarm', 'at the peak'
_AT_PLACE = re.compile(
    r"\s+(?:at|from)\s+(?P<place>the\s+(?:(?:fore|main|mizen|mizzen)(?:\s+(?:top|topgallant|royal)"
    r"\s*mast\s*-?\s*head|\s+(?:(?:topsail|topgallant|royal)\s+)?yard\s*-?\s*arm)?|peak))\s*$",
    re.IGNORECASE,
)


def _convoy_commodore(world: Any) -> bool:
    """Whether this ship has merchantmen under her orders (then her signals to them are
    the convoy book's, which is what they read)."""
    own = _own_id(world)
    sea = getattr(world, "vessels", None)
    for v in getattr(sea, "vessels", []) or []:
        if str(getattr(v, "under_orders_of", "") or "") == own and "merchant" in str(
            getattr(v, "description", "")
        ):
            return True
    return False


def sail_signalled(world: Any, to_words: str) -> Any:
    """The vessel a private signal is made to: a ship of the sea by her name, else a sail in
    sight as the lookout names her, as the boat and the chase take her (package 95; the lead's
    nudge 300: a page and a station name a sail by her key, which the door puts into those
    words); refused in words where nothing answers. It asks a stranger who she is: of two called
    by one name, the one that is not ours."""
    from freesail.world.lookout import sail_known_as, vessel_in_sight

    v = sail_known_as(world, to_words, stranger=True)
    if v is None:
        v = world.vessels.find(to_words.strip())
    if v is None:
        v = vessel_in_sight(world, to_words)
    if v is None:
        raise OrderError(_no_sail(world, to_words))
    return v


def _no_sail(world: Any, to_words: str) -> str:
    """The refusal of a signal to a sail nothing answers to: the lookout's own, the strangers
    listed (the lead's nudge 290: one refusal, so that a name the deck has not had, refused at
    the door, reads as any name nothing answers to)."""
    lookout = getattr(world, "lookout", None)
    if hasattr(lookout, "sail_refusal"):
        return str(lookout.sail_refusal(to_words, float(world.ship.heading), world))
    from freesail.world.lookout import quoted_words

    return f"Nothing in sight answers to {quoted_words(to_words)!r}."


def _own_id(world: Any) -> str:
    from freesail.world import signals as S

    return S.own_id(world)


def _to_his_ship(world: Any, his: str) -> str:
    """For a visitor's signal, whom it is to: ", to the Amazon by her pennants"."""
    from freesail.world.movement import hull_name, hull_of

    ship = hull_of(world, his) if his else None
    return f", to the {hull_name(ship)} alone by her pennants" if ship is not None else ""


def _telegraphic(world: Any, locker: Any, tick: int, sentence: str) -> Result:
    from freesail.world import movement
    from freesail.world import signals as S

    books = S.books_for(world)
    light = S.light_now(world)
    if light != "day":
        raise OrderError(
            "The telegraphic signal is flags, and flags are for daylight; by night the night "
            "book's lights, in fog the gun ('make the signal to tack')."
        )
    try:
        hoists = books.encode(sentence)
    except S.BookFileError as e:
        raise OrderError(str(e)[:1].upper() + str(e)[1:] + ".") from None
    if not hoists:
        raise OrderError("Say the words of the telegraphic signal after the colon.")
    hoist = S.Hoist(
        book="telegraphic",
        meaning=sentence.strip(),
        by=S.own_id(world),
        since=tick,
        breaks_out=tick + books.hoist_s,
        numbers=tuple(n for n, _ in hoists),
        root=books.root,
        words_made=[w for _, w in hoists],
        complete_at=tick + books.hoist_s * len(hoists),
        to=movement.visitors_ship(world.ship) or None,
    )
    locker.hoist(hoist)
    line = _start_hoist(
        world, locker, hoist, len(hoists), f"the telegraphic signal, {sentence.strip()}"
    )
    minutes = len(hoists) * books.hoist_s // 60
    spelt = [w for n, w in hoists if len(w) == 1]
    text = (
        f"{line.rstrip('.')} ({len(hoists)} hoists, {minutes} minutes, the telegraph flag over "
        "each: "
        + ", ".join(f"{w} {n}" for n, w in hoists)
        + (
            f"; spelt letter by letter where the book has no word: {''.join(spelt)}"
            if spelt
            else ""
        )
        + ")."
    )
    return (
        "signal.ordered",
        text,
        {"verb": "make the telegraphic signal", "level": 1, "hoists": len(hoists)},
    )


def _last_read(locker: Any, kinds: tuple[str, ...] = ("signal.read",)) -> dict[str, Any] | None:
    """The last signal of these kinds; never an answer, which a stranger's light by night may be
    (a light seen, and its meaning not known): there is nothing in it to answer or to repeat."""
    for entry in reversed(locker.log):
        if entry.get("kind") in kinds and entry.get("book") != "answer":
            return entry
    return None


def _answer(world: Any, locker: Any, tick: int) -> Result:
    from freesail.world import signals as S

    books = S.books_for(world)
    last = _last_read(locker, ("signal.read", "signal.seen"))
    if last is None:
        raise OrderError("No signal has been seen to answer.")
    if last["key"] in locker.answered:
        return ("signal.answered", "That signal is answered already.", {"level": 1})
    locker.answered.add(last["key"])
    light = S.light_now(world)
    hoist = S.make_answer(locker, books, S.own_id(world), tick, str(last["by"]), light=light)
    # by day the work is called by its flag, as it always was: a day saved then replays to the word
    words = hoist.words() if S.shows_light(hoist.shown) else "the answering pendant"
    line = _start_hoist(world, locker, hoist, 1, words)
    about = (
        f"the signal read, {_lower(last['hoist'].meaning)}"
        if last.get("kind") == "signal.read"
        else "a signal not of our book"
    )
    text = f"{line.rstrip('.')} (to {about})."
    return "signal.ordered", text, {"verb": "answer the signal", "level": 1, "to": last["by"]}


def _nothing_to_see(light: str, locker: Any, hoist: Any) -> str:
    """What the order's reply adds where a signal by night is of guns alone and her own stern is
    dark (carried fault 559); else ""."""
    from freesail.world import signals as S

    if light != "night" or locker.lights != "none" or S.shows_light(hoist.shown):
        return ""
    return (
        " No light goes with it, and she shows none: a ship more than a mile off will not "
        "see it; 'hoist the stern lantern' shows her."
    )


def _repeat(world: Any, locker: Any, tick: int) -> Result:
    from freesail.world import signals as S

    last = _last_read(locker)
    if last is None:
        raise OrderError("No signal has been read to repeat.")
    h = last["hoist"]
    books = S.books_for(world)
    copy = S.Hoist(
        book=h.book,
        meaning=h.meaning,
        by=S.own_id(world),
        since=tick,
        breaks_out=tick + books.hoist_s,
        numbers=h.numbers,
        shown=h.shown,
        qualifiers=dict(h.qualifiers),
        does=dict(h.does),
        in_succession=h.in_succession,
        root=h.root,
        to=h.to,
        form=h.form,
    )
    locker.hoist(copy)
    line = _start_hoist(world, locker, copy, 1, copy.words())
    return (
        "signal.ordered",
        f"{line.rstrip('.')} (repeated).{_nothing_to_see(S.light_now(world), locker, copy)}",
        {"verb": "repeat the signal", "level": 1},
    )


def _private(
    world: Any, locker: Any, tick: int, reply: bool, to_words: str | None = None
) -> Result:
    from freesail.world import signals as S

    books = S.books_for(world)
    table = S.table_of(world)
    if table is None:
        raise OrderError(
            "There is no private signal aboard: the month's table is issued to the King's ships "
            "under seal, and this ship carries none (a merchantman, a privateer or a prize's "
            "want of it is the tell)."
        )
    light = S.light_now(world)
    to = None
    if not reply:
        if to_words:
            to = sail_signalled(world, to_words).id
        else:
            to = getattr(locker, "in_hand", "") or _nearest_stranger_id(world)
        if to is not None:
            locker.challenges[str(to)] = {"tick": tick, "verdict": None}
    else:
        last = _last_read(locker, ("signal.private",))
        if last is None:
            raise OrderError("No private signal has been made to us to answer.")
        to = str(last["by"])
    hoist = S.make_private(locker, books, table, light, S.own_id(world), tick, reply=reply, to=to)
    what = "the private signal's reply" if reply else "the private signal"
    line = _start_hoist(
        world, locker, hoist, 1, what, "answer_private_signal" if reply else "make_signal"
    )
    text = f"{line.rstrip('.')} ({hoist.shown}; the table for {_month_words(world)})."
    return (
        "signal.ordered",
        text,
        {"verb": "answer the private signal" if reply else "show the private signal", "level": 1},
    )


def _hoist_flag(world: Any, locker: Any, verb: str) -> Result:
    """A flag of command or identity hoisted beside the colours (package 76, item 8): the
    broad pendant at the main, a second ensign at the main topgallant masthead, the jack at
    the jackstaff at anchor and at the fore under way; kept in the locker until the colours
    come down."""
    from freesail.world.flags import ORDERED, file_for_nation

    c = locker.colours
    if c.state in ("none", "struck"):
        raise OrderError(
            "Her colours are down: no flag of hers flies until they are hoisted ('hoist the "
            "colours')."
        )
    key = {"hoist the broad pendant": "broad pendant", "hoist a second ensign": "second ensign"}
    key = key.get(verb, "jack")
    kind = ORDERED[key][0]
    f = file_for_nation(world.nations, c.nation)
    flag = f.first_of(kind)
    if flag is None:
        raise OrderError(f"The {kind} of her nation is not in her locker: she has none to hoist.")
    ordered = list(getattr(locker, "ordered_flags", None) or [])
    if key in ordered:
        return (
            "flags.changed",
            f"The {kind} is flying already.",
            {"verb": verb, "level": 1, "flag": key},
        )
    ordered.append(key)
    locker.ordered_flags = ordered
    where = {
        "broad pendant": "at the main",
        "second ensign": "at the main topgallant masthead, the ensigns doubled",
        "jack": "at the jackstaff" if getattr(world, "at_anchor", False) else "at the fore",
    }[key]
    text = f"{_cap_first(flag.words)} hoisted {where}."
    return "flags.changed", text, {"verb": verb, "level": 1, "flag": key, "notable": True}


def _dress(world: Any, locker: Any, tick: int) -> Result:
    """The ship dressed in the fashion of the day (package 102, step 4;
    data/signals/basic/dressing.yaml): her flags and pendants in the yards, the stays and the
    shrouds, her colours flying as they do; kept until `undress ship`, sunset, or her colours
    coming down. Refused with her colours down, and by night."""
    from freesail.world import signals as S
    from freesail.world.flags import fashion_for

    c = locker.colours
    # by night first: her colours are down by the hour then (package 135, step 3), and the
    # colours' refusal would send her to hoist them only to be refused again
    if S.light_now(world) == "night":
        raise OrderError("A ship dresses by day: the flags would come down at sunset.")
    if c.state in ("none", "struck", "distress", "truce"):
        raise OrderError(
            "A ship dresses with her own colours flying: hoist the colours first ('hoist the "
            "colours')."
        )
    if getattr(locker, "dressed", False):
        return "colours.dressed", "She is dressed already.", {"verb": "dress ship", "level": 1}
    locker.dressed, locker.dressed_since = True, int(tick)
    year = int(world.clock.ship_time.year)
    fashion = fashion_for(S.books_for(world).root, year)
    how = fashion.words if fashion is not None else "dressed with her flags"
    text = f"Dress ship: the hands aloft with the flags, and the ship {how}."
    return "colours.dressed", text, {"verb": "dress ship", "level": 1, "notable": True}


def _undress(world: Any, locker: Any, tick: int) -> Result:
    """The dressing hauled down (package 102, step 4), the colours left flying."""
    if not getattr(locker, "dressed", False):
        raise OrderError("She is not dressed: there is no dressing to take down.")
    locker.dressed, locker.dressed_since = False, 0
    text = "Undress ship: the flags hauled down from the yards and the stays, and stowed."
    return "colours.undressed", text, {"verb": "undress ship", "level": 1}


def _haul_down_flag(world: Any, locker: Any, verb: str) -> Result:
    """A flag of command hauled down by its name (package 98, step 7): taken out of the
    locker's ordered flags, the colours left as they are; refused in words where it is not
    flying."""
    from freesail.world.flags import ORDERED, file_for_nation

    key = _HAULED_DOWN[verb]
    kind = ORDERED[key][0]
    name = "second ensign" if key == "second ensign" else kind
    ordered = list(getattr(locker, "ordered_flags", None) or [])
    if key not in ordered:
        raise OrderError(f"No {name} of hers is flying: there is none to haul down.")
    ordered.remove(key)
    locker.ordered_flags = ordered
    flag = file_for_nation(world.nations, locker.colours.nation).first_of(kind)
    words = flag.words if flag is not None else f"the {name}"
    if key == "second ensign":
        text = f"The second ensign, {words}, hauled down from the main; her colours at the peak."
    else:
        text = f"{_cap_first(words)} hauled down."
    return "flags.changed", text, {"verb": verb, "level": 1, "flag": key, "notable": True}


def _cap_first(words: str) -> str:
    return words[:1].upper() + words[1:]


def _private_of(
    world: Any, locker: Any, tick: int, wanted: list[str], to_words: str | None
) -> Result:
    """The private signal in another nation's form, or every table held in succession (package
    76, item 8; the *Java*'s move of 1812): each a challenge in that nation's form from the
    table the ship holds, refused in words for a table she does not; the stranger's answer
    judged against the table of the challenge, three minutes a hoist in succession
    (`signalling._judge_challenges`)."""
    from freesail.world import signals as S

    held = S.held_tables(world)
    nations = world.nations

    def adjective(nid: str) -> str:
        try:
            return nations.get(nid).adjective
        except KeyError:
            return nid or "that nation's"

    if not wanted:
        raise OrderError(
            "There is no private table aboard: the tables are issued to the King's ships under "
            "seal, and another nation's is held only from a captured book or an ally's papers."
        )
    for nid in wanted:
        if nid not in held:
            have = ", ".join(adjective(n) for n in held) or "none"
            adj = adjective(nid)
            raise OrderError(
                f"There is no {adj} table aboard: the {adj} private signal is made only from "
                "that nation's table, a captured book or an ally's papers (the tables held: "
                f"{have})."
            )
    if to_words:
        to = str(sail_signalled(world, to_words).id)
    else:
        to = _nearest_stranger_id(world)
    if to is None:
        raise OrderError("No strange sail in sight to make the private signal to.")
    first = wanted[0]
    locker.challenges[str(to)] = {
        "tick": tick,
        "verdict": None,
        "nation": first,
        "queue": list(wanted[1:]),
        "made": [first],
    }
    books = S.books_for_nation(nations, first)
    light = S.light_now(world)
    hoist = S.make_private(
        locker,
        books,
        held[first],
        light,
        S.own_id(world),
        tick,
        reply=False,
        to=to,
        form_nation=first,
    )
    what = f"the {adjective(first)} private signal"
    line = _start_hoist(world, locker, hoist, 1, what)
    rest = ", ".join(adjective(n) for n in wanted[1:])
    then = f"; then {rest} in succession, three minutes a hoist for the answer" if rest else ""
    text = f"{line.rstrip('.')} ({hoist.shown}{then})."
    verb = (
        "make the private signals in succession"
        if len(wanted) > 1
        else ("make another nation's private signal")
    )
    return "signal.ordered", text, {"verb": verb, "level": 1, "tables": list(wanted)}


def _nearest_stranger_id(world: Any) -> str | None:
    got = world.readings.value("strangers")
    items = got.get("items") if isinstance(got, dict) else None
    return str(items[0]["id"]) if items else None


def _month_words(world: Any) -> str:
    from freesail.world.signals import _MONTHS

    now = world.clock.ship_time
    return f"{_MONTHS[now.month - 1]} {now.year}"


def _fog_signals(world: Any, locker: Any, tick: int, keep: bool) -> Result:
    from freesail.world import signals as S

    books = S.books_for(world)
    if keep and locker.fog_signals:
        return ("fog.signals", "The fog signals are kept already.", {"level": 1})
    if not keep and not locker.fog_signals:
        return ("fog.signals", "No fog signals are being made.", {"level": 1})
    locker.fog_signals = keep
    locker.fog_since = tick if keep else None
    if keep:
        text = (
            "The fog signals kept: the bell rung every two minutes at anchor, a gun every half "
            "hour under way in company and the drum beaten alone, while it is thick "
            f"(the {books.nation} book's custom)."
        )
    else:
        text = "The fog signals ceased."
    return "fog.signals", text, {"verb": "keep the fog signals", "level": 1, "kept": keep}


def _lower(s: str) -> str:
    return s[:1].lower() + s[1:] if s and not s.startswith("No.") else s


def _adjective(world: Any) -> str:
    from freesail.world import signals as S

    try:
        return str(world.nations.get(S.own_nation(world)).adjective)
    except Exception:  # noqa: BLE001
        return S.books_for(world).nation


def _turn_wait_of(note: Any, text: str) -> bool:
    """Whether a ship's note is the runner's line of this work's wait for its turn (`runner.
    TURN_WAIT`), taken back where the order's own line says it: a wait for hands, said with the
    same words, keeps its line and its severity."""
    from freesail.evolutions.runner import TURN_WAIT

    data = note[4] if len(note) > 4 and isinstance(note[4], dict) else {}
    return note[1] == "evolution.waiting" and note[2] == text and bool(data.get(TURN_WAIT))
