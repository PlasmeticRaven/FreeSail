"""The grammar of an order (spec §8.1): from text to an `Order`.

    order       := verb_phrase [ object ] { modifier } [ "," side ] [ "with" [ "the" ] hands ]
                 | "send" [ "the" ] hands [ direction ] "to" order
    hands       := a watch or a station ("larboard watch", "fore topmen"; `hands_selectors`)
    object      := [ "the" ] [ side_word ] noun [ side_word ]
    modifier    := "sharp up" | "square" | "in" | "up" | "aback" | "to the wind"
                 | "on the" tack_word "tack"
                 | count "reef" | count "reefs" | "close" | "reefs"
                 | "a fathom" | count "fathoms" | "a little" | "handsomely" | "roundly"
                 | "home" | "aft"
                 | "to" heading | heading
    heading     := number ["degrees"] | compass-point [ fraction ["a" "point"] compass-point ]
                 | count "point"/"points" ("up" | "off" | "to starboard" | "to larboard")
    fraction    := "half" | "a half" | "quarter" | "a quarter" | "three quarters"
                   ("1/2", "1/4", "3/4", "½", "¼", "¾" read as these words)
    count       := number | "half" ["a"] | "a half" | "a quarter" | number "and a half"
    number      := figures | a number in words, to the hundreds and thousands
                   ("sixteen", "a hundred and eighty-five"): `orders.numbers`, the one
                   reader every order that takes a number uses (package 37l)
    object      := [ "the" ] [ side_word ] noun { "and" [ "the" ] noun } [ side_word ]

How the parser reads a line:

1. It lower-cases the text, turns hyphens into spaces and drops punctuation
   other than commas and apostrophes. A hands selector ("send the larboard
   watch aloft to ...", "... with the fore topmen") is taken out first and
   carried as the modifier `hands_from`.
2. It matches the longest verb phrase at the start ("take in", "keep her
   full", "brace"), including synonyms from `vocabulary.yaml`. A phrase may
   carry a modifier in itself ("close reef", "haul aft"; `phrase_modifiers`
   in the vocabulary), which is merged with the ones said after it.
3. For a verb that takes a thing, it finds the longest run of words after
   the verb that is a noun of this ship ("fore topsail", "main brace",
   "royals"), with an optional "the" before it and an optional side word
   before or after it ("weather main brace", "main brace, starboard").
   Nouns joined by "and" make a compound object ("the topsails and
   topgallants", "the fore and main yards"; `resolve.compound_span`).
4. Everything left is modifiers, read left to right. A word that is neither
   a modifier nor part of the noun is an error naming the word and the
   nearest words that would have been understood.
5. "Take in" with a number of reefs ("take in one reef in the topsails") is
   a reef, not a taking in.
6. A course is read whole or refused (package 37l; game 10's `steer south by west half
   west` was steered west, its last word): a half or a quarter point after a compass
   point is reckoned toward the point named after it, within eight points
   (`units.read_course`); a fraction with no point after it, two courses in one order,
   or a course with a count of points, is refused in words.

The parser does not decide what the order *means* for the ship; that is
`verbs.py`. It only produces an `Order`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from freesail import units
from freesail.orders import errors, numbers, work
from freesail.orders.errors import OrderError
from freesail.orders.resolve import compound_span, noun_table
from freesail.orders.vocabulary import (
    VerbSpec,
    Vocabulary,
    load_vocabulary,
    normalise,
    strip_article,
)
from freesail.ship.graph import Ship


@dataclass
class Order:
    """A parsed order. `modifiers` holds whatever qualifiers were given.

    Modifier keys that may appear:
      brace_mode   "sharp up" | "up" | "in" | "square" | "by the lifts" | "aback" | "to the wind"
                   | "about"
      brace_to     float, points from the keel      "brace the yards to four points"
      round        True                             "brace round" with no mode said
      tack         "starboard" | "larboard"        from "on the X tack"
      reefs        int                              "two reefs"
      close        True                             "close reefed"
      fathoms      float                            "a fathom", "two fathoms"
      a_little     True
      home         True                             "haul aft", "haul ... home"
      manner       "handsomely" | "roundly" | ...
      heading      float, radians clockwise from north (absolute)
      heading_text what was said for it, for the log
      points       float                            "two points", "half a point"
      direction    "up" | "off" | "starboard" | "larboard"
      hands_from   "starboard" | "larboard" | a station ("fore_top", "afterguard"...)
                   from "send the larboard watch aloft to ..." or "... with the fore
                   topmen": the hands the work is given to (spec M3 §5.1)
      canvas_no    int                              "bend the No. 1 fore topsail"
      heavy        True                             "shift the fore topsail for the heavy one"
      for          a sail's name                    "shift the spanker for the storm mizzen"
      lateens      {sail id | "all": "shift" | "leave"} "tack ship and leave the lateens"
                   (package 90, A1b: on a hull with a whole lateen alone)
      occasion     "stays" | "wearing" | "both"     "leave the lateens in stays" (the same)
      the_lateens  True                             "the lateens" said of their practice
    """

    text: str  # the normalised order
    verb: str  # canonical verb name
    verb_phrase: str  # the words that matched it
    object: str | None = None  # the noun phrase as spoken, without 'the' or side
    side_word: str | None = None  # starboard | larboard | port | weather | lee | both
    modifiers: dict[str, Any] = field(default_factory=dict)
    # the order as it was said, its case and its stops kept (package 60: the transfer's list
    # reads it, and gives the player's words back as he typed them); "" where none was kept
    said: str = ""

    @property
    def spec(self) -> VerbSpec:
        return load_vocabulary().verbs[self.verb]


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


# The divisions hailed before an order of the fight (package 73): the comma after them is
# the drill's ("Marines, fire by volley!") and is read away before the verb is matched.
DIVISION_HAILS: tuple[str, ...] = (
    "marines",
    "small arms men",
    "small-arms men",
    "small arms",
    "boarders",
)


def parse(ship: Ship, text: str, vocab: Vocabulary | None = None) -> Order:
    """Parse one order against this ship's vocabulary. Raises OrderError. The order keeps the
    words as said (`Order.said`)."""
    order = _parse(ship, text, vocab)
    order.said = " ".join(str(text).split())
    return order


_GUN_WORDS = frozenset({"gun", "guns", "carronade", "carronades", "battery", "tier"})


def _guns_of_a_deck_run_out(ship: Any, verb_phrase: str, rest: list[str]) -> None:
    """`run out the lower deck guns`, `run in the quarterdeck guns` (package 133, carried fault
    39): the bare 'run out' and 'run in' are a running bowsprit's and a boom's, and the words
    were refused as a part of the rig she has not ("There is no such part as the lower deck
    guns in this ship; did you mean the lower yards?"). Her guns are run out and in together at
    one word, and the refusal says so, naming it."""
    from freesail.orders.gunnery import _deck_said

    words = [w for w in rest if w not in ("the", "her", "your")]
    if not (_GUN_WORDS & set(words)) and _deck_said(" ".join(words)) is None:
        return
    if not getattr(ship, "guns", None):
        raise OrderError("She carries no guns.")
    way = "out" if verb_phrase.endswith("out") else "in"
    raise OrderError(
        f"Her guns are run {way} together at the one word, every deck's: say 'run {way} the guns'."
    )


def _parse(ship: Ship, text: str, vocab: Vocabulary | None = None) -> Order:
    vocab = vocab or load_vocabulary()
    norm = normalise(text).replace("°", " degrees ")
    norm = " ".join(norm.split())
    if not norm or norm == ",":
        raise OrderError("No order given.")
    tokens, hands_from = _take_hands_selector(norm.split(), vocab)
    norm = " ".join(tokens)
    if not norm or norm == ",":
        raise OrderError("No order given.")
    # package 73 (spec M7 §11): the hail to a division before its order ("marines, fire by
    # volley", "small arms, hold your fire", "boarders, repel") is one phrase, the comma
    # the drill's and not the grammar's side comma
    for lead in DIVISION_HAILS:
        if norm.startswith(lead + " , "):
            norm = lead + " " + norm[len(lead) + 3 :]
            break
    segments = [seg.split() for seg in norm.split(" , ")]
    segments = [seg for seg in segments if seg]
    if not segments:
        raise OrderError("No order given.")
    words = segments[0]

    lateen_hull = whole_lateen_hull(ship)
    hidden = () if lateen_hull else LATEEN_ONLY_VERBS
    verb_phrase, verb = _match_verb(words, vocab, hidden)
    if lateen_hull and verb == "shift" and len(segments) > 1:
        # "shift the foresail, the mainsail and the mizen": a seaman's list, as the bow's line
        # says it (`scripts.sails_listed`), is the "and" list a whole lateen hull's shift takes
        # (package 90, the lead's nudge 77, item 5); a side after the comma stays the grammar's
        # side, and no hull without a whole lateen reads a comma so
        folded, kept = list(segments[0]), []
        for seg in segments[1:]:
            if kept or _side_of_word(seg[0], vocab) is not None:
                kept.append(seg)
            else:
                folded += ["and", *seg]
        segments = [folded, *kept]
        words = segments[0]
    if verb in LATEEN_ONLY_VERBS and not _the_practice_said(
        ship, words[len(verb_phrase.split()) :], segments, vocab
    ):
        # `leave` is an order only in the practice's forms (package 90, A1b; the lead's nudge 46,
        # item 4): "leave port", "leave the ship" or a bare "leave" is answered as it always was
        raise _unknown_verb(words, vocab, LATEEN_ONLY_VERBS)
    if vocab.verbs[verb].object == "port" and words[:2] == ["take", "in"]:
        # 'take in the water sail' is the sail and not the water (package 37l; game 10,
        # where it was answered "the port's business"): the port's 'take in the water'
        # gives way to a sail of this ship named after 'take in'
        after = strip_article(words[2:])
        span = compound_span(noun_table(ship), after) if after else None
        if span is not None or after[:2] == ["water", "sail"]:
            verb_phrase, verb = "take in", "take in"
    if verb == "take" and "prisoners" in words and "aboard" in words:
        # 'take six of the prisoners aboard' (package 74): the prisoners' order with its
        # number inside the phrase, not a free line's 'take'
        verb_phrase, verb = "take", "take the prisoners aboard"
    rest = words[len(verb_phrase.split()) :]
    if verb == "belay" and verb_phrase in work.STOP_WORDS:
        # a bare "belay" or "avast", or one said of work, belays work (package 29c); said
        # of a line it is the line verb, as it always was
        verb = work.reading(ship, [*rest, *(w for seg in segments[1:] for w in seg)], vocab)
    spec = vocab.verbs[verb]
    if spec.object == "work":
        said = ", ".join(" ".join(seg) for seg in [rest, *segments[1:]] if seg)
        return Order(
            text=norm.replace(" , ", ", "),
            verb=verb,
            verb_phrase=verb_phrase,
            object=said or None,
        )
    if spec.object in (
        "navigation",
        "reading",
        "anchor",
        "person",
        "port",
        "needs",
        "allowance",
        "fishing",
        "glass",
        "free",
        "gunnery",  # package 70: the mark, the side, the charge, the aim, a gun by its name
        "damage",  # package 73: the pumps, the hatches, the carpenter's and the boatswain's work
        "fight",  # package 73: the marines, the small arms and the boarders
        "boat",  # package 82: the boat's mark to pull for
        "prize",  # package 74: the ship taken possession of, the prisoners, the prize burnt
        "command",  # package 60: the ship he takes command of, the old ship settled
    ):
        # what the captain says to the master (spec M5 §15, package 33a): the words after
        # the verb are a mark, a place, a position or an allowance, read by
        # `orders.navigation` as they were said (the original text, not the lower-cased
        # form: a mark's name is matched without regard to case, a position by its
        # letters); and a reading asked with its mark, `the bearing of the Lizard`
        # (package 33c, `orders.prompt`); a person by his role or his name, and the
        # port's words (package 35, `orders.people` and `orders.port`)
        said = " ".join(w for w in [*rest, *(w for seg in segments[1:] for w in seg)] if w != ",")
        return Order(
            text=norm.replace(" , ", ", "),
            verb=verb,
            verb_phrase=verb_phrase,
            object=said or None,
        )
    if spec.object == "query":
        # a question of the ship's stores (package 30b): nothing more is said after it
        extra = [w for w in [*rest, *(w for seg in segments[1:] for w in seg)] if w != ","]
        if extra:
            raise OrderError(
                f"'{verb_phrase}' is a question and takes nothing after it; "
                f"'{' '.join(extra)}' was not understood."
            )
        return Order(text=norm.replace(" , ", ", "), verb=verb, verb_phrase=verb_phrase)
    if spec.level == "driver":
        raise OrderError(
            f"'{verb_phrase}' is a console command, not an order to the ship; "
            f"the ship takes orders such as 'set the topsails' or 'steer south-west'."
        )
    if spec.object == "station":
        from freesail.orders.stations import nobody_to_say_it_to

        nobody = nobody_to_say_it_to(text, ship)
        if nobody:
            raise OrderError(nobody)
        raise OrderError(
            f"'{verb_phrase}' is said to an agent's station, and names one: ask the watcher "
            f"how the sails are drawing; stand down the watcher; show the watcher's journal."
        )
    if spec.level == "2":
        raise OrderError(
            f"'{verb_phrase}' is a sentence of the standing dialect, not a plain order: "
            f'standing order "night routine": at sunset then take in the royals.'
        )
    canvas: dict[str, Any] = {}
    if verb in CANVAS_VERBS:
        rest, canvas = _take_canvas_words(rest)

    obj: str | None = None
    side_word: str | None = None
    if verb == "trim":
        rest = _sheets_of_sails(ship, rest)
    said_the_lateens = False
    lateen_verb = verb in LATEEN_CLAUSE_VERBS or verb in LATEEN_PRACTICE_VERBS
    lateens = lateen_verb and lateen_hull
    after_lateens = _the_lateens_at(rest, vocab) if lateens else None
    if after_lateens is not None and (
        verb == "leave"
        or _says_an_occasion([*after_lateens, *(w for seg in segments[1:] for w in seg)], vocab)
    ):
        # "leave the lateens in stays", "shift the lateens in going about" (package 90, A1b): the
        # practice, said of the lateens together whether or not her file names the group
        said_the_lateens, rest = True, after_lateens
    elif spec.object in ("sail", "yards", "line", "wreck"):
        if lateens and verb in LATEEN_PRACTICE_VERBS:
            _no_sail_before_the_occasion(
                ship, verb, [*rest, *(w for seg in segments[1:] for w in seg)], vocab
            )
        if verb in ("rig out", "rig in") and verb_phrase.startswith("run"):
            _guns_of_a_deck_run_out(ship, verb_phrase, rest)
        obj, side_word, rest = _match_object(ship, rest, vocab, verb, spec)
        if verb == "trim" and obj is not None:
            # "trim the spanker sheet", "tend the jib sheets" (package 33c; playtest 12):
            # a sail's sheet named for the sail's trim, which works that sheet
            obj, side_word = _sail_of_sheet(ship, obj, side_word)

    tail = list(rest)
    for seg in segments[1:]:
        tail.extend(seg)
    if verb == "wear ship" and verb_phrase.split()[0] in ("gybe", "jibe") and tail:
        # 'gybe the mainsail': the gybe is the wear of a fore-and-aft vessel whole, and
        # names no sail; said so, with the sheet's order for a boom handled by hand
        raise OrderError(
            f"'{verb_phrase}' is wear ship whole, the period word, and takes no sail after "
            f"it: the boom comes over of itself as the wind crosses her stern, and the log "
            f"says when. Say 'gybe' or 'wear ship'; to handle a boom sail's sheet by hand, "
            f"'ease the main sheet' or 'haul the main sheet'."
        )
    try:
        mods, side_from_mods = _parse_modifiers(tail, vocab, verb, lateens=lateens)
    except OrderError:
        place = _steer_for_a_place(verb, verb_phrase, tail)
        if place is None or "navigation" not in (getattr(ship, "extra", None) or {}):
            raise  # on the endless plane there is no place to steer for: the heading's words
        # "steer for Falmouth", "head for the Lizard" (package 33c; playtest 12): a place
        # and not a heading after 'for' is the course shaped for it, by account
        return Order(
            text=norm.replace(" , ", ", "),
            verb="shape a course for",
            verb_phrase=verb_phrase,
            object=place,
        )
    if _CLAUSE_SAID in mods:
        mods[LATEEN_CLAUSE] = _lateen_clause(ship, mods.pop(_CLAUSE_SAID))
    if said_the_lateens:
        mods[LATEENS] = True
    if side_from_mods is not None:
        if side_word is not None and side_from_mods != side_word:
            raise OrderError(
                f"Two sides were given ('{side_word}' and '{side_from_mods}'); say one."
            )
        side_word = side_from_mods
    for k, v in vocab.phrase_modifiers.get(verb_phrase, {}).items():
        if k in mods and mods[k] != v:
            raise OrderError(
                f"'{verb_phrase}' says how already; '{_said(k, mods[k])}' contradicts it."
            )
        mods[k] = v
    if verb == "take in" and ("reefs" in mods or "close" in mods):
        verb = "reef"  # "take in one reef in the topsails" is a reef, not a taking in
    if hands_from is not None:
        mods["hands_from"] = hands_from
    if canvas.get(SAIL_ROOM_MARK) and not (
        verb == "shift" and lateen_hull and _names_a_whole_lateen(ship, obj)
    ):
        # the mark tells a shift round the mast from a shift for a new sail, and only of a whole
        # lateen: of any other sail "for a new one" says nothing more, as before, so that the
        # standing orders' rule of contraries reads it as it did (the lead's nudge 46, item 5)
        canvas.pop(SAIL_ROOM_MARK)
    mods.update(canvas)
    return Order(
        text=norm.replace(" , ", ", "),
        verb=verb,
        verb_phrase=verb_phrase,
        object=obj,
        side_word=side_word,
        modifiers=mods,
    )


# ---------------------------------------------------------------------------
# Package 33c: a sheet named for its sail's trim, a place to steer for
# ---------------------------------------------------------------------------

# The words before a place that make `steer` the course shaped for it: "steer for
# Falmouth", "head for the Lizard", "steer towards St Anthony's Head".
_FOR_A_PLACE = ("for", "towards", "toward")


def _sail_of_sheet(ship: Ship, obj: str, side_word: str | None) -> tuple[str, str | None]:
    """For `trim`: the fore-and-aft sail whose sheet or sheets the object names ("the
    spanker sheet", "the jib sheets"), with no side, since the trim works the lee sheet as
    the wind has it; any other object as it was (a square sail's sheets are not its trim,
    which is its brace)."""
    from freesail.orders.resolve import display_name
    from freesail.ship.parts import Line

    noun = noun_table(ship).lookup(obj)
    if noun is None:
        return obj, side_word
    parts = [ship.parts.get(i) for i in noun.ids]
    if not parts or not all(isinstance(p, Line) and p.cls == "sheet" for p in parts):
        return obj, side_word
    sails = list(dict.fromkeys(p.of for p in parts if p.of in ship.sails))
    if len(sails) != 1 or not ship.sails[sails[0]].is_fore_and_aft:
        return obj, side_word  # a square sail's sheets are not its trim: its brace is
    return display_name(ship, sails[0]), None


def _sheets_of_sails(ship: Ship, words: list[str]) -> list[str]:
    """For `trim`: 'the headsail sheets', 'the staysail sheets' (package 37l; game 10's
    captain, refused "no such part as the headsail sheets"), the sheets of a group of
    sails that is no line of the ship by that name, as the group itself: the trim works
    each sail's sheet. A line that is a noun of the ship ('the jib sheets') is left as it
    is, for `_sail_of_sheet`."""
    ws = strip_article(list(words))
    unit = next((k for k, w in enumerate(ws) if w in ("sheet", "sheets")), None)
    if not unit:
        return words
    table = noun_table(ship)
    whole = compound_span(table, ws[: unit + 1])
    if whole is not None and whole[0] == unit + 1:
        return words  # a line of the ship by that name
    head, tail = ws[:unit], ws[unit + 1 :]
    for cand in (head, [*head[:-1], head[-1] + "s"]):
        span = compound_span(table, cand)
        if span is not None and span[0] == len(cand):
            return [*cand, *tail]
    return words


def _steer_for_a_place(verb: str, verb_phrase: str, words: list[str]) -> str | None:
    """The place after `steer for` (or `head for`, `steer towards`) when the words are no
    heading: the words, for `shape a course for`; None for any other order."""
    if verb != "steer":
        return None
    words = [w for w in words if w != ","]
    if verb_phrase.split()[-1] not in _FOR_A_PLACE:
        if not words or words[0] not in _FOR_A_PLACE:
            return None
        words = words[1:]
    return " ".join(words) or None


# ---------------------------------------------------------------------------
# Canvas: which sail from the sail room (spec 3b §6.3)
# ---------------------------------------------------------------------------

CANVAS_VERBS = ("bend", "shift")
# Package 90, A1a: the mark that "for" was said after a canvas verb, whatever followed it ("for a
# new one" leaves no modifier of its own): `shift the mainsail for a new one` is the sail room's
# on a hull with a whole lateen, whose `shift the mainsail` shifts its yard round its mast
# (`verbs.evolution_key`; Design-Package90-Engine.md §2.3 item 3a). Read by the routing alone.
SAIL_ROOM_MARK = "sail_room"


# ---------------------------------------------------------------------------
# Package 90, A1b: the whole lateens in going about (Design-Package90-Engine.md §2.3 item 3)
# ---------------------------------------------------------------------------

# The clause after a going about ("tack ship and leave the lateens", "wear ship and shift the
# mainsail") and the occasion of the lateens' practice ("leave the lateens in stays") are kinds
# of modifier read on a hull with a whole lateen alone (`_parse_modifiers`), their words the
# vocabulary's tables (`lateen_clause`, `lateen_occasions`, `lateen_on_the_mast`); on any other
# hull the words are answered as they always were ("'tack ship' was understood, but not ...").
LATEEN_CLAUSE = "lateens"  # the clause read: {sail id, or "all": "shift" | "leave"}
LATEEN_OCCASION = "occasion"  # the practice's occasion: "stays" | "wearing" | "both"
LATEEN_CLAUSE_VERBS = ("tack ship", "wear ship")
LATEEN_PRACTICE_VERBS = ("shift", "leave")
# the mark that "the lateens" was said of their practice, whether or not her file names the
# group: the order's object is left empty, so that a standing order's reading of it whole
# (`orders.read_whole`) seeks no part of that name
LATEENS = "the_lateens"
_CLAUSE_SAID = "_lateen_clause_said"  # the clause's words before they are resolved


def whole_lateen_hull(ship: Ship) -> bool:
    """A hull with a whole lateen (`scripts.has_whole_lateen`): the one whose orders read the
    clause and the occasion."""
    from freesail.evolutions import scripts  # local import, as `orders.verbs` reads it

    return scripts.has_whole_lateen(ship)


# The verbs that are orders on a hull with a whole lateen alone, and there only in the practice's
# forms (`_the_practice_said`): on any other hull, and in any other form, the words are answered
# as they always were, "'leave port' is not an order this ship understands", and never hinted
# (the lead's nudge 46, item 4: "leave port" was answered "There is no such part as the  in
# this ship.", an empty name, on every ship).
LATEEN_ONLY_VERBS = ("leave",)


def _unknown_verb(
    words: list[str], vocab: Vocabulary, hidden: tuple[str, ...] = ()
) -> errors.UnknownVerbError:
    """The answer to words that begin with no verb of hers, `hidden` neither matched nor hinted."""
    synonyms = [s for v, spec in vocab.verbs.items() if v not in hidden for s in spec.synonyms]
    verbs = [v for v in vocab.verb_names if v not in hidden]
    return errors.unknown_verb(" ".join(words), verbs, synonyms)


def _names_a_whole_lateen(ship: Ship, words: list[str] | str | None) -> bool:
    """Whether the words begin with a part of hers that is a whole lateen ("the mizen", "the
    mainsail and the mizen"), as the noun table reads them."""
    from freesail.evolutions import scripts

    ws = strip_article(words.split() if isinstance(words, str) else list(words or []))
    table = noun_table(ship)
    span = compound_span(table, ws) if ws else None
    if span is None:
        return False
    sails = getattr(ship, "sails", None) or {}
    for phrase in span[1]:
        noun = table.lookup(phrase)
        ids = noun.ids if noun is not None else ()
        if any(i in sails and scripts.is_whole_lateen(sails[i]) for i in ids):
            return True
    return False


def _the_practice_said(
    ship: Ship, rest: list[str], segments: list[list[str]], vocab: Vocabulary
) -> bool:
    """Whether the words after `leave` are the practice's forms, on a hull with a whole lateen:
    "the lateens" after it, an occasion among them ("in stays"), or one of her whole lateens
    named ("leave the mizen", answered in the practice's words)."""
    if not whole_lateen_hull(ship):
        return False
    if _the_lateens_at(rest, vocab) is not None:
        return True
    if _says_an_occasion([*rest, *(w for seg in segments[1:] for w in seg)], vocab):
        return True
    return _names_a_whole_lateen(ship, rest)


def _no_sail_before_the_occasion(
    ship: Ship, verb: str, words: list[str], vocab: Vocabulary
) -> None:
    """`leave in stays`, `leave port in stays`, `shift in wearing` on a hull with a whole lateen:
    an occasion of the practice said with no sail of hers before it is asked of in the practice's
    own words, which name nothing she has not (the lead's nudge 48, item 4: "There is no such part
    as the in stays in this ship; did you mean the main staysail ..." before). Words with a sail
    of hers named before the occasion, or with no occasion, are let by as they were."""
    at = next((i for i in range(len(words)) if _longest_at(words, i, vocab.lateen_occasions)), None)
    if at is None:
        return
    before = strip_article([w for w in words[:at] if w != ","])
    if before and compound_span(noun_table(ship), before) is not None:
        return
    occasion = _longest_at(words, at, vocab.lateen_occasions)
    raise OrderError(
        f"{verb.capitalize()} what {occasion}? Her practice is said of the lateens together: "
        f"'{verb} the lateens {occasion}'."
    )


def _the_lateens_at(words: list[str], vocab: Vocabulary) -> list[str] | None:
    """The words after "the lateens" (or "lateens") said of the practice, with an occasion among
    them or after `leave`; None where they do not begin so."""
    ws = strip_article(list(words))
    if not ws or ws[0] != "lateens":
        return None
    return ws[1:]


def _says_an_occasion(words: list[str], vocab: Vocabulary) -> bool:
    return any(_longest_at(words, i, vocab.lateen_occasions) for i in range(len(words)))


def _lateen_clause(ship: Ship, said: list[tuple[str, list[str]]]) -> dict[str, str]:
    """The clause's lateens by id ("all" for "the lateens"), each "shift" or "leave": a sail
    named must be one of her whole lateens, and none is said twice two ways."""
    from freesail.evolutions import scripts
    from freesail.orders.resolve import display_name

    lats = [sl for sl in ship.sails.values() if scripts.is_whole_lateen(sl)]
    names = errors.join_names([f"the {display_name(ship, sl.id)}" for sl in lats], "or")
    out: dict[str, str] = {}
    for how, named in said:
        ws = strip_article(list(named))
        if ws == ["lateens"]:
            ids, name = ["all"], "lateens"
        else:
            noun = noun_table(ship).lookup(" ".join(ws)) if ws else None
            if noun is None:
                raise OrderError(
                    f"There is no lateen called the {' '.join(ws)} in this ship; say 'the "
                    f"lateens', or one of them: {names}."
                )
            ids, name = list(noun.ids), " ".join(ws)
            if not all(i in ship.sails and scripts.is_whole_lateen(ship.sails[i]) for i in ids):
                raise OrderError(
                    f"The {name} is no whole lateen: a going about shifts round their masts, or "
                    f"leaves on them, the lateens alone ({names})."
                )
        for i in ids:
            if out.get(i, how) != how:
                raise OrderError(f"The order says both to shift and to leave the {name}; say one.")
            out[i] = how
    return out


def _canvas_number(words: list[str], i: int) -> int | None:
    """'no 1', 'number 1', 'number one' at `i` (the point of "No. 1" is gone by now)."""
    if i + 1 < len(words) and words[i] in ("no", "number"):
        w = words[i + 1]
        got = numbers.read([w], 0) if w not in ("a", "an") else None
        n = got[0] if got is not None else None
        if n is not None and n == int(n) and 1 <= n <= 9:
            return int(n)
    return None


def _take_canvas_words(words: list[str]) -> tuple[list[str], dict[str, Any]]:
    """Take out the words that say which sail to bend (spec 3b §6.3): 'the No. 1 fore
    topsail', 'the heavy fore topsail', '... for the heavy one', '... for the No. 2', 'the
    spanker for the storm mizzen'. Returns the words left for the object and the modifiers
    `canvas_no`, `heavy` or `for` (a sail's name, which the shift script resolves)."""
    mods: dict[str, Any] = {}
    out = list(words)
    if "for" in out:
        mods[SAIL_ROOM_MARK] = True  # package 90, A1a: "for" said, the sail room's
        i = out.index("for")
        after = strip_article(out[i + 1 :])
        if after[:1] in (["a"], ["an"]):
            after = after[1:]
        out = out[:i]
        if after[-1:] == ["one"] and len(after) > 1:
            after = after[:-1]  # "the heavy one", "the No. 1 one"
        number = _canvas_number(after, 0)
        if number is not None and len(after) == 2:
            mods["canvas_no"] = number
        elif after in (["heavy"], ["heavy", "weather"]):
            mods["heavy"] = True
        elif after in (["new"], ["another"], ["spare"], ["new", "spare"]):
            pass  # the best in the sail room, as with no words at all
        elif after:
            mods["for"] = " ".join(after)
        else:
            raise OrderError("For what? Name the sail to bend in its place, or say the heavy one.")
    lead = 1 if out[:1] == ["the"] else 0
    number = _canvas_number(out, lead)
    if number is not None:
        mods["canvas_no"] = number
        del out[lead : lead + 2]
    elif out[lead : lead + 1] == ["heavy"]:
        mods["heavy"] = True
        del out[lead : lead + (2 if out[lead + 1 : lead + 2] == ["weather"] else 1)]
    return out, mods


# ---------------------------------------------------------------------------
# Hands selector
# ---------------------------------------------------------------------------


def _take_hands_selector(words: list[str], vocab: Vocabulary) -> tuple[list[str], str | None]:
    """Take a hands selector out of the words (spec M3 §5.1): the words left, and the
    watch or station named ("larboard", "fore_top"), or None.

    Two forms: "send the larboard watch aloft to furl the main course" (the order is
    what follows "to") and "... with the starboard watch" anywhere after the verb,
    with the comma before it if there is one. "Meet her with the helm" is left alone:
    the helm is not a watch.
    """
    selectors = vocab.hands_selectors
    chosen: str | None = None
    said: str | None = None
    if words and words[0] == "send":
        i = 2 if len(words) > 1 and words[1] == "the" else 1
        phrase = _longest_at(words, i, selectors)
        if phrase:
            j = i + len(phrase.split())
            direction = _longest_at(words, j, vocab.send_directions)
            if direction:
                j += len(direction.split())
            if j + 1 >= len(words) or words[j] != "to":
                raise OrderError(
                    f"Send the {phrase} to do what? Say 'send the {phrase} aloft to loose the "
                    f"fore topsail', or give the order and add 'with the {phrase}'."
                )
            chosen, said = selectors[phrase], phrase
            words = words[j + 1 :]
    i = 1
    while i < len(words):
        if words[i] != "with":
            i += 1
            continue
        k = i + 2 if i + 1 < len(words) and words[i + 1] == "the" else i + 1
        phrase = _longest_at(words, k, selectors)
        if not phrase:
            i += 1
            continue
        if chosen is not None:
            raise OrderError(
                f"Two sets of hands were named (the {said} and the {phrase}); say one."
            )
        chosen, said = selectors[phrase], phrase
        start = i - 1 if words[i - 1] == "," else i
        words = words[:start] + words[k + len(phrase.split()) :]
        i = start
    while words and words[-1] == ",":
        words = words[:-1]
    return words, chosen


# ---------------------------------------------------------------------------
# Verb
# ---------------------------------------------------------------------------


def _said(key: str, value: Any) -> str:
    """The words a modifier stands for, for a sentence about it."""
    if key == "reefs":
        return f"{value:g} reef{'s' if value != 1 else ''}"
    if key == "close":
        return "close"
    if key == "home":
        return "home"
    return str(value)


def _match_verb(
    words: list[str], vocab: Vocabulary, hidden: tuple[str, ...] = ()
) -> tuple[str, str]:
    """The longest verb phrase at the start of the words, and its canonical verb; a verb in
    `hidden` (`LATEEN_ONLY_VERBS` on a hull with no whole lateen) is neither matched nor hinted."""
    keyed = [w.replace("'", "") for w in words]  # "helm's a-lee" is the phrase "helms a lee"
    # the words themselves looked up, longest first: thousands of phrases tried one by one were
    # most of what reading an order took
    for n in range(min(len(keyed), len(vocab.verb_phrases[0].split())), 0, -1):
        phrase = " ".join(keyed[:n])
        verb = vocab.phrase_to_verb.get(phrase)
        if verb is not None and verb not in hidden and phrase.split() == keyed[:n]:
            return phrase, verb
    # package 73: a synonym nearer in spelling than any verb is hinted first ("man the
    # boats" is "man the boat", not "man the pumps")
    raise _unknown_verb(words, vocab, hidden)


# ---------------------------------------------------------------------------
# Object
# ---------------------------------------------------------------------------


def _side_of_word(word: str, vocab: Vocabulary) -> str | None:
    """The side word a token stands for, or None.

    'stbd' becomes 'starboard' and 'windward' becomes 'weather', but 'port'
    is kept as 'port' so the log can echo it as larboard; resolve.py turns
    it into the larboard side.
    """
    if word == "port":
        return "port"
    return vocab.sides.get(word)


def _match_object(
    ship: Ship, words: list[str], vocab: Vocabulary, verb: str, spec: VerbSpec
) -> tuple[str | None, str | None, list[str]]:
    """Find the noun phrase after the verb. Returns (phrase, side word, remaining words).

    The noun usually follows the verb at once ("set the fore topsail sharp
    up"), but modifiers may lead it ("shake out two reefs in the fore
    topsail"): leading modifier words are stepped over and handed back with
    the rest, minus a preposition that only joined them to the noun.
    """
    words = strip_article(list(words))
    table = noun_table(ship)
    leading_words = set(vocab.numbers) | NUMBER_WORDS | set(vocab.brace_modes) | _LEADING_WORDS
    leading: list[str] = []
    start = 0
    while start <= len(words):
        found = _noun_at(table, words[start:], vocab, verb)
        if found is not None:
            phrase, side_word, rest = found
            if len(leading) >= 2 and leading[-1] in _PREPOSITIONS:
                leading.pop()
            return phrase, side_word, leading + rest
        if start < len(words) and (words[start] in leading_words or words[start].isdigit()):
            leading.append(words[start])
            start += 1
            continue
        break
    if spec.object == "yards" and (not words or _looks_like_modifiers(words, vocab)):
        return None, None, words  # "brace sharp up": every yard
    if spec.object == "wreck" and (not words or _looks_like_modifiers(words, vocab)):
        return None, None, words  # "clear the wreck": every wreck aboard
    if not words:
        raise OrderError(f"{verb.capitalize()} what? {_examples(ship, spec.object)}")
    ws = _strip_side(words, vocab)[1]
    stop = _first_modifier_index(ws, vocab)
    phrase = " ".join(ws[:stop]) if stop > 0 else " ".join(ws)
    raise errors.unknown_noun(phrase, verb, table.names)


_PREPOSITIONS = ("in", "of", "from", "on")
# The words a number may be made of (`orders.numbers`), as modifier words: "sixteen",
# "eighty", "hundred", "quarter" (not 'and' or 'of', which join nouns)
NUMBER_WORDS = frozenset(numbers.WORDS - {"and", "of"})
# Words that may come between the verb and the noun ("shake out two reefs in the
# topsail", "brace in the fore yards"), besides numbers and brace modes.
_LEADING_WORDS = frozenset({"reef", "reefs", "in", "of", "from", "on", "all", "close"})


def _strip_side(words: list[str], vocab: Vocabulary) -> tuple[str | None, list[str]]:
    """A leading side word ('weather main brace'), unless it begins 'starboard tack'."""
    words = strip_article(words)
    if words and _side_of_word(words[0], vocab) and not (len(words) > 1 and words[1] == "tack"):
        return _side_of_word(words[0], vocab), strip_article(words[1:])
    return None, words


def _noun_at(
    table, words: list[str], vocab: Vocabulary, verb: str
) -> tuple[str, str | None, list[str]] | None:
    """The longest noun at the start of `words`, or None. Raises for a noun the ship lacks."""
    side_word, ws = _strip_side(words, vocab)
    if not ws:
        return None
    stop = _first_modifier_index(ws, vocab)
    span = compound_span(table, ws)
    if span is None:
        return None
    n = span[0]
    phrase = " ".join(ws[:n])  # as said; resolve() reads the compound again
    rest = ws[n:]
    if rest and _side_of_word(rest[0], vocab) and not (len(rest) > 1 and rest[1] == "tack"):
        if side_word is not None and _side_of_word(rest[0], vocab) != side_word:
            raise OrderError(f"Two sides were given ('{side_word}' and '{rest[0]}'); say one.")
        side_word = _side_of_word(rest[0], vocab)
        rest = rest[1:]
    if rest and rest[0] == "and" and len(rest) > 1:
        # "the jib and the spanker" on a ship with no spanker: the part after
        # 'and' is the one that is missing.
        after = strip_article(rest[1:])
        raise errors.unknown_noun(
            " ".join(after[: _first_modifier_index(after, vocab) or len(after)]),
            verb,
            table.names,
        )
    if rest and n < stop:
        # The noun matched short and a word that is no modifier follows:
        # "gaff topsail" on a ship with a gaff but no gaff topsail. The
        # captain meant the longer phrase, and the ship has no such part;
        # the suggestions will show the nearest names it does have.
        raise errors.unknown_noun(" ".join(ws[:stop]), verb, table.names)
    return phrase, side_word, rest


def _examples(ship: Ship, kind: str) -> str:
    from freesail.orders.resolve import display_name

    if kind == "line":
        names = [display_name(ship, i) for i in list(ship.lines)[:3]]
        return "Name a line, such as " + errors.join_names(f"the {n}" for n in names) + "."
    if kind == "yards":
        return "Name a yard or say 'the yards'."
    sails = [display_name(ship, i) for i in list(ship.sails)[:2]]
    groups = list(ship.groups)[:2]
    return (
        "Name a sail or a group of sails, such as "
        + errors.join_names([f"the {n}" for n in sails] + [f"the {g}" for g in groups])
        + "."
    )


def _modifier_words(vocab: Vocabulary) -> set[str]:
    out: set[str] = set()
    out.update(NUMBER_WORDS)
    for group in (
        vocab.brace_modes,
        vocab.sides,
        vocab.numbers,
        vocab.point_directions,
    ):
        for phrase in group:
            out.update(phrase.split())
    for phrase in vocab.sheet_to:
        out.update(phrase.split())
    for seq in (
        vocab.both_sides,
        vocab.manner,
        vocab.a_little,
        vocab.afresh,
        vocab.reef_close,
        vocab.tack_phrase,
        vocab.haul_home,
    ):
        for phrase in seq:
            out.update(phrase.split())
    out.update({"reef", "reefs", "fathom", "fathoms", "point", "points", "to", "degrees", "tack"})
    return out


def _first_modifier_index(words: list[str], vocab: Vocabulary) -> int:
    mw = _modifier_words(vocab)
    for i, w in enumerate(words):
        if w in mw or w.isdigit():
            return i
    return len(words)


def _looks_like_modifiers(words: list[str], vocab: Vocabulary) -> bool:
    return _first_modifier_index(words, vocab) == 0


# ---------------------------------------------------------------------------
# Modifiers
# ---------------------------------------------------------------------------


def _count(word: str, vocab: Vocabulary) -> float | None:
    """A number said in one word, in figures or in words ('16', 'sixteen', 'half')."""
    got = numbers.read([word], 0)
    return got[0] if got is not None else None


def _count_at(words: list[str], i: int, vocab: Vocabulary) -> tuple[float, int] | None:
    """A count starting at words[i], with halves and quarters: (value, words used) or None.

    "two", "sixteen", "a hundred and eighty five", "half a" (point), "a half" (point), "a
    quarter" (fathom), "two and a half" (points): `orders.numbers`, the one reader for
    numbers (package 37l). "A point and a half" is read by the caller after the unit.
    """
    return numbers.read(words, i)


def _and_a_half(words: list[str], j: int) -> int:
    """3 when 'and a half' starts at words[j], else 0."""
    return 3 if words[j : j + 3] == ["and", "a", "half"] else 0


def _starts_with(words: list[str], i: int, phrase: str) -> bool:
    pw = phrase.split()
    return words[i : i + len(pw)] == pw


def _longest_at(words: list[str], i: int, phrases) -> str | None:
    best: str | None = None
    for p in phrases:
        if _starts_with(words, i, p) and (best is None or len(p.split()) > len(best.split())):
            best = p
    return best


def _parse_modifiers(
    words: list[str], vocab: Vocabulary, verb: str, lateens: bool = False
) -> tuple[dict[str, Any], str | None]:
    """Read modifiers left to right. Returns (modifiers, side word or None). `lateens`: the hull
    has a whole lateen, whose going about takes the clause and whose practice its occasion."""
    mods: dict[str, Any] = {}
    side: str | None = None
    unknown: list[str] = []
    i = 0
    n = len(words)
    while i < n:
        w = words[i]

        # package 90, A1b: "and leave the lateens", "and shift the mainsail" after a going about
        # (the sails named are the ship's, read by `_parse`), on a hull with a whole lateen
        lead = _longest_at(words, i, vocab.lateen_clause) if lateens else None
        if lead and verb in LATEEN_CLAUSE_VERBS:
            j = k = i + len(lead.split())
            while k < n and not _longest_at(words, k, vocab.lateen_clause):
                k += 1
            named = list(words[j:k])
            for phrase in sorted(vocab.lateen_on_the_mast, key=lambda p: -len(p.split())):
                ps = phrase.split()
                if len(named) > len(ps) and named[-len(ps) :] == ps:
                    named = named[: -len(ps)]
                    break
            if not strip_article(named):
                raise OrderError(
                    f"'{lead}' what? Name the lateens after it: 'and leave the lateens', 'and "
                    f"shift the mizen'."
                )
            mods.setdefault(_CLAUSE_SAID, []).append((vocab.lateen_clause[lead], named))
            i = k
            continue

        # "in stays", "in wearing", "in going about" after `leave` or `shift` said of the
        # lateens: the occasion of their practice; "on the mast" after them says nothing more
        if lateens and verb in LATEEN_PRACTICE_VERBS:
            occ = _longest_at(words, i, vocab.lateen_occasions)
            if occ:
                said = vocab.lateen_occasions[occ]
                if mods.get(LATEEN_OCCASION, said) != said:
                    raise OrderError(
                        "Two occasions were given; say one, or 'in going about' for both."
                    )
                mods[LATEEN_OCCASION] = said
                i += len(occ.split())
                continue
            on = _longest_at(words, i, vocab.lateen_on_the_mast) if verb == "leave" else None
            if on:
                i += len(on.split())
                continue

        # "on the starboard tack", "starboard tack"
        tp = _longest_at(words, i, vocab.tack_phrase)
        j = i + (len(tp.split()) if tp else 0)
        if j + 1 < n and words[j + 1] == "tack" and words[j] in vocab.sides:
            t = vocab.sides[words[j]]
            if t not in ("starboard", "larboard"):
                raise OrderError(
                    f"'{words[j]} tack' is not a tack; a ship is on the starboard or the "
                    f"larboard tack."
                )
            mods["tack"] = t
            i = j + 2
            continue

        # "both sides"
        bs = _longest_at(words, i, vocab.both_sides)
        if bs:
            side = "both"
            i += len(bs.split())
            continue

        # "to four points" (package 37p): the yards braced to so many points from the keel,
        # the weather yardarms forward; the deck's measure, never degrees at the prompt
        if w == "to" and i + 1 < n:
            counted_to = _count_at(words, i + 1, vocab)
            if counted_to is not None:
                c_to, used_to = counted_to
                at = i + 1 + used_to
                if c_to is not None and at < n and words[at] in ("point", "points"):
                    half = _and_a_half(words, at + 1)
                    mods["brace_to"] = c_to + 0.5 * bool(half)
                    i = at + 1 + half
                    continue

        # brace modes
        bm = _longest_at(words, i, vocab.brace_modes)
        if bm and not (bm == "up" and i > 0 and words[i - 1] in ("point", "points")):
            mods["brace_mode"] = bm
            i += len(bm.split())
            continue

        # "to windward", "to leeward": the side a sheet is hauled on (package 32e)
        st = _longest_at(words, i, vocab.sheet_to)
        if st:
            mods["sheet_to"] = vocab.sheet_to[st]
            i += len(st.split())
            continue

        # "home", "aft", "flat aft": all the way in
        hh = _longest_at(words, i, vocab.haul_home)
        if hh:
            mods["home"] = True
            i += len(hh.split())
            continue

        # "close", "close reefed"
        rc = _longest_at(words, i, vocab.reef_close)
        if rc:
            mods["close"] = True
            i += len(rc.split())
            continue

        # "a little", manner words
        al = _longest_at(words, i, vocab.a_little)
        if al:
            mods["a_little"] = True
            i += len(al.split())
            continue
        if w in vocab.manner:
            mods["manner"] = w
            i += 1
            continue

        # counted things: "two reefs", "a fathom", "three points to starboard",
        # "half a point", "a point and a half"
        counted = _count_at(words, i, vocab)
        c, used = counted if counted else (None, 0)
        if c is not None and i + used < n:
            unit = words[i + used]
            if unit in ("reef", "reefs"):
                mods["reefs"] = int(c)
                i += used + 1
                continue
            if unit in ("fathom", "fathoms"):
                mods["fathoms"] = c + 0.5 * bool(_and_a_half(words, i + used + 1))
                i += used + 1 + _and_a_half(words, i + used + 1)
                continue
            if unit in ("point", "points"):
                mods["points"] = c + 0.5 * bool(_and_a_half(words, i + used + 1))
                i += used + 1 + _and_a_half(words, i + used + 1)
                d = _longest_at(words, i, vocab.point_directions)
                if d:
                    mods["direction"] = vocab.point_directions[d]
                    i += len(d.split())
                continue
            if unit in ("degrees", "degree"):
                mods["heading"] = units.wrap_2pi(units.deg_to_rad(c))
                mods["heading_text"] = f"{c:g} degrees"
                i += used + 1
                continue
        if w == "reefs" and "reefs" not in mods:
            mods["close"] = True  # "shake out the reefs": all of them
            i += 1
            continue
        if w == "reef" and "reefs" not in mods:
            mods["reefs"] = 1  # "reef the topsail, reef" is odd, but harmless
            i += 1
            continue

        # a heading: "to south west by west", "245", "sw by w"
        skip_to = 0
        if w in ("to", "for", "towards", "toward") and i + 1 < n:
            skip_to = 2 if words[i + 1] == "the" and i + 2 < n else 1
        h = _match_heading(words, i + skip_to, vocab)
        if h is not None:
            heading, text, used = h
            if "heading" in mods:
                # two courses in one order (package 37l: `steer south by west half west`
                # was steered west, its last word): refused, never steered to either
                raise OrderError(
                    f"Two courses were given ('{mods['heading_text']}' and '{text}'); say "
                    f"one. A half or a quarter point is said after the point it is reckoned "
                    f"from: 'south by west half west', 'S by W 1/2 W'."
                )
            mods["heading"] = heading
            mods["heading_text"] = text
            i += skip_to + used
            continue

        # a bare number: "come up two", "come up half" (but not a stray "a")
        if c is not None and w not in ("a", "an"):
            mods["points"] = c
            i += used
            continue

        # a side word on its own (after a comma, usually)
        sw = _side_of_word(w, vocab)
        if sw:
            if side is not None and side != sw:
                raise OrderError(f"Two sides were given ('{side}' and '{sw}'); say one.")
            side = sw
            i += 1
            continue

        # "afresh", "anew": a line rove again (package 31b)
        if w in vocab.afresh:
            mods["afresh"] = True
            i += 1
            continue

        unknown.append(w)
        i += 1

    if unknown:
        lateen_words: set[str] = set()
        if lateens:
            for phrase in (*vocab.lateen_clause, *vocab.lateen_occasions):
                lateen_words.update(phrase.split())
        known = sorted(
            _modifier_words(vocab)
            | set(vocab.phrase_to_verb)
            | set(units.COMPASS_NAMES)
            | lateen_words
        )
        raise errors.unknown_words(unknown, verb, known)
    return mods, side


def _match_heading(words: list[str], i: int, vocab: Vocabulary) -> tuple[float, str, int] | None:
    """A heading starting at words[i]: (radians, text as said, words used) or None.

    Degrees in figures ('245', '245 degrees') or in words with the word 'degrees' ('two
    hundred and forty five degrees'); or a course by the card, with its half or quarter
    point ('south by west half west', 'WNW 1/2 W', 'NE by N 1/4 N'; package 37l), read
    whole by `units.read_course`, so that it is never steered to its last word. A
    fraction after a point that cannot be read is refused in words."""
    if i >= len(words):
        return None
    w = words[i]
    if w[0].isdigit():
        c = _count(w, vocab)
        if c is not None:
            used = 1
            if i + 1 < len(words) and words[i + 1] in ("degrees", "degree"):
                used = 2
            return units.wrap_2pi(units.deg_to_rad(c)), f"{c:g} degrees", used
    counted = numbers.read(words, i)
    if counted is not None and words[i + counted[1] : i + counted[1] + 1] in (
        ["degrees"],
        ["degree"],
    ):
        c = counted[0]
        return units.wrap_2pi(units.deg_to_rad(c)), f"{c:g} degrees", counted[1] + 1
    try:
        course = units.read_course(words, i)
    except units.CourseError as e:
        raise OrderError(str(e)) from None
    if course is None:
        return None
    angle, shown, used = course
    if "¼" in shown or "½" in shown or "¾" in shown:
        return angle, shown, used
    return angle, units.point_name(angle, full=True), used
