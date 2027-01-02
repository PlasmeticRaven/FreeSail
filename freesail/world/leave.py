"""The captain's leave: what his words to a station let it do, and for how long.

An order the captain tells a station to carry out is his word for that thing (decision 63): it
may be given with the deck or without. What stands is worked out once, as he speaks (`hear`),
kept with the station (`AgentState.leaves`), and said in the log and to him there and then; what
the station may do is asked of that and of nothing else (`covers`), so that the two cannot differ
(carried faults 296 and 298).

Four rules, each one a captain could be told in a line:

1. What he says is read for the game's own orders, each whole: "keep her full and by" is one.
2. A word gives leave for the orders in it, however he puts them, but for what three closed classes
   of words bar: a "no" of any kind ("do not", "you cannot", "let no one"), a verb that takes back
   ("cancel my order to tack ship"), and what waits for him ("when I give the word", "wait for my
   word to", "only with the captain's leave"). They bar what they bear on, and not a sentence they
   stand in ("tack ship without delay"). What he keeps to himself ("I shall tack ship at noon"),
   asks or doubts is none either.
   Where it cannot be sure there is leave there is none, and he says it plainer: a "no" or a wait
   that it can set against nothing is taken for the orders beside it (`_unplaced`), unless it has a
   thing of its own ("no shouting") or gives a reason ("she cannot bear them").
3. His latest word governs. Leave ends when he forbids the thing, holds it for his word ("tack
   ship, but not till I say"), takes his word back ("belay that", "as you were"), or gives an order
   that undoes it: by the vocabulary's own pairs (set and take in, heave to and
   fill away), the yards braced another way, or another course by its name. A word with its own
   time to come ("at sunset"), or an "if", ends nothing; nor does one that goes with the first
   ("set the royals", "trim the royals").
4. `you may ...` is his word like any other. Nothing lapses by time.

It is a backstop behind an officer who reads the captain's words himself, and knows the plain
ways of saying a thing. A sentence it reads otherwise than he meant is seen by him in the line
that answers it.
"""

from __future__ import annotations

import contextlib
import dataclasses
import functools
import re
import threading
import unicodedata
from collections.abc import Iterator
from typing import Any, NamedTuple

__all__ = [
    "Change",
    "Heard",
    "barred",
    "covers",
    "hear",
    "is_of",
    "leaves",
    "named_in",
    "orders_in",
    "told_covers",
]


class Heard(NamedTuple):
    """One order in the captain's words: its own words, whether they give leave for it, and whether
    it has its own time or an "if", and so ends nothing given before. `rest`: what he said after it
    in its sentence, for an order the grammar takes a place or a thing's name for as it is said.
    `of_verb`: no order, but the first word of one he forbids, holds or takes back with things that
    were not all read: whatever he gave leave for by that word before is ended."""

    text: str
    gives: bool
    timed: bool
    rest: str = ""
    of_verb: bool = False


class Change(NamedTuple):
    """What a word of the captain's did: the orders it gave leave for, those whose leave it ended,
    and those it ended for a part of what they were of, each with that part's words."""

    given: tuple[str, ...]
    ended: tuple[str, ...]
    less: tuple[tuple[str, str], ...] = ()
    unread: bool = False  # it ran on past `_MOST_WORDS`, and the rest was not read for orders
    note: str = ""  # what else is to be said to him of it there and then

    def words(self, station: str) -> str:
        """The line that tells it, "" where it changed nothing. True whoever has the deck: an
        officer may have an order as his own besides."""
        out = []
        if self.given:
            out.append(f"The {station} may {'; '.join(self.given)}, by the captain's word.")
        if self.ended:
            out.append(f"The captain's word to {'; '.join(self.ended)} is taken back.")
        for text, part in self.less:
            out.append(f"The captain's word to {text} holds no longer for {part}.")
        if self.unread:
            out.append(f"What came after the first {_MOST_WORDS} words was not read for orders.")
        if self.note:
            out.append(self.note)
        return " ".join(out)


# -- the captain's words ----------------------------------------------------------------

# THREE CLOSED CLASSES OF WORDS bar leave, and no list of phrases (the lead's ruling of 24 December
# 2026, nudge 501). (a) The negators: no leave by a sentence with one of them, and an end of what
# stands where it bears on the order
_FORBID = re.compile(
    r"\b(?:not|cannot|never|no|none|nobody|nor|neither|without|\w+n t|dont|wont|cant|shant|aint"
    r"|forbids?|forbidden|forbear|refrain)\b"
)
# ...but these, which say yes, or nothing of the ship's: struck out before a "no" is looked for
_NO_FORBIDDING = re.compile(
    r"\b(?:why (?:not|don t you|do you not)|(?:do not|don t|never|not) (?:fail|forget|hesitate"
    r"|mind|worry|wait|call)|never mind|now or never|(?:without|with no) (?:\w+ )?delay"
    r"|no (?:doubt|matter|problem|trouble|sooner)|and no (?:more|less|further|farther)|if not"
    r"|not only"
    r"|whether (?:\w+ )*or not?|not (?:before|till|until|later than)(?! i\b))\b"
)
_A_NO = re.compile(
    rf"{_FORBID.pattern}|\b(?:cancel|forget|belay|stop|cease|avoid|delay|postpone)\b"
)
_TO_DO = re.compile(r"\b(?:orders?|leave|word|permission) (?:for you )?to\b")
_IN_A_CASE = re.compile(r"\b(?:if|when|once|as necessary|as needed)\b")
# What a "no" has after it where it is of the order before it: nothing but a time; or "yet"; or a
# word for the order ("it", "so", "that" with no thing of its own)...
_NO_INDEED = re.compile(r"^no(?: (?:no|sir|mr \w+))*$")  # "no, steer north", which gives it
_BARE = re.compile(r"^(?: (?:yet|now|sir|just|quite|so|at all|mr \w+))*$")
_POINTS_BACK = re.compile(
    r"\b(?:it|them|so|yet|orders?|word|leave|signal|command)\b"
    r"|\b(?:that|this|these|those)"
    r"(?= (?:yet|now|done|till|until|before|at|for|to|sir|again|is)\b|$)"
)
_ANY_DOING = frozenset({"do", "have", "be", "to", "give", "get", "make", "let", "want", "you"})
_DO_IT = re.compile(r"\b(?:do|done|doing) (?:it|that|so|them)\b")
# ...but where it gives a reason, of the ship's or the weather's, and says nothing of his will: "she
# cannot bear them", "there is no danger in it", "it does not stop shaking"
_A_REASON = re.compile(
    r"\b(?:we (?:cannot|can t|cant|could not|couldn t)"
    r"|(?:she|it|they|the \w+) (?:(?:do|does|did|will|can|could|would|has|have) not"
    r"|cannot|cant|wont|\w+n t))\b(?! (?:do|to be|be|have)\b)"
    r"|\bno \w+ (?:in|of|for|to) (?:it|that|this|them)$"
    r"|\bi (?:have|had) not (?!(?:given|said|told|ordered|asked|called|let)\b)\w+"
)
_THE_CASE = re.compile(r"\b(?:if|when|while|since|because|as long as|until|till)\b.*$")
# ...said alone, before what they forbid ("do not, on any account, set the royals")
_FORBID_ALONE = re.compile(
    r"^(?:(?:please|pray|but|mr \w+) )*(?:you (?:are|must|may|will|shall|should|do) )?"
    r"(?:do not|don t|dont|not|never|by no means|on no account|under no \w+|in no case)$"
)
# ...and those that forbid their own clause alone ("cease firing and tack ship")
_IN_PLACE_OF = re.compile(
    r"\b(?:rather than|instead of|cease|avoid|leave off|stop|hold off|put off|delay|postpone)\b"
)
# (b) The verbs that take back, of the order or of his "order", "leave" or "word" to do it
_REVOKES = re.compile(
    r"\b(?:(?:take|takes|taking|took|taken) (?:\w+ )?back|cancel\w*|withdr[ae]w\w*|revok\w*"
    r"|rescind\w*|countermand\w*|belay(?:ed)?|disregard|ignore|forget|refused?"
    r"|changed my mind)\b"
)
_TAKEN_AFTER = re.compile(
    r"^(?:(?:order|now|sir) )*(?:(?:is|are|was|were|has|have|had|stands?|holds?)\b.*)?"
    rf"(?:{_REVOKES.pattern}|\b(?:not|never|cannot|none|\w+n t"
    r"|no(?! (?:later|less|sooner|time|matter|doubt)))\b)"  # not "tack ship without delay"
)
_IS_REVOKED = re.compile(rf"\b(?:is|are|stands?|have been|has been)\b.*{_REVOKES.pattern}")
_SPOKEN_OF = re.compile(
    r"^(?:is|are|was|were|has|have|had|would(?! you)|will(?! you)|does|did|seems?|looks?)\b"
)
_OF_HIS_ORDER = re.compile(
    rf"(?:{_REVOKES.pattern}|back)"
    r" (?:my|the|that|your) (?:last )?(?:orders?|leave|word) (?:to|for) \w"
)
_HIS_ORDER = re.compile(r"\b(?:orders?|leave|permission|word|command) (?:for you )?to$")
# ...and those that hold an order till the captain says it. Not "steer west till I come up", nor
# "not before eight bells", which is the officer's own to judge
_NOT_THIS = re.compile(r"(?i)\b((?:do not|don['\u2019]?t|never|by no means|on no account))\s*:\s*")
_FIRST = re.compile(r"\b(?:before you|hold till|hold until)\b")  # "call me before you tack ship"
# (c) What holds an order for the captain's word, his own or "the captain's": no leave till he gives
# it, and what he had given before is held with it, for his latest word governs. "Until" says how
# long an order lasts ("heave to until you hear from me") and holds one only after a "not" or a
# "wait"; "by my order" gives it, and "by my leave" waits. "Till I come up" and "when she is round"
# hold nothing; nor does an "only" after the order that is not of his word ("come up a quarter
# point only"), as captains have said it
_THEN = "(?:when|whenever|once|if|as soon as|unless|after|the moment|not (?:till|until|before))"
_WORD = r"(?:\w+ )?(?:order|word|command|signal|mark|leave|call|say so)"
_HIS_WORD = (
    r"(?<!not )(?<!don t )wait\w* (?:for|till|until)"
    r"|(?:when|whenever|once|if|as soon as|unless|after|the moment) i"
    r"|not (?:before|till|until) i|not without my"
    rf"|{_THEN} the captain (?:says|gives|tells|orders|calls|bids)"
    rf"|{_THEN} you (?:have|ve|hear|get|receive)(?: \w+){{0,2}}"
    rf" (?:me|(?:my|the captain s) (?:{_WORD}|permission|consent|authority|bidding))"
    rf"|(?:on|at|with|for) my {_WORD}|(?:on|at|with) the captain s {_WORD}"
    rf"|by (?:my|the captain s) (?:(?:\w+ )?leave|{_WORD} only)"
    r"|(?:when|if|as|unless|not (?:till|until))(?: you are)? (?:told|called|ordered|bid)"
    r"|leave it to me|for me to"
)
# "Only at my bidding", "only after asking me"
_OF_HIM = r"\bonly (?!then\b)(?:\w+ ){0,6}?(?:me|i \w+|(?:my|the captain(?: s)?) (?:\w+ )?\w+)$"
_ONLY_HIS = re.compile(_OF_HIM)
_BEFORE_HIS_WORD = re.compile(r"\bonly\b|\bwait\w*(?: to)?$")
_AT_HIS_WORD = re.compile(rf"\b(?:{_HIS_WORD})\b")
_HOLDS_THE_LAST = re.compile(
    rf"^(?:(?:but|and|only) )*(?:{_HIS_WORD})\b"
    rf"|^(?:(?:but|and) )*(?=only (?:after|when|if|once|on|at|by|with)\b){_OF_HIM}"
)
# "If it comes to where you have to unmoor, you may": the order before is asked for
_GRANTS_THE_LAST = re.compile(r"^(?:(?:then|yes|sir) )*you (?:may|can)(?: do (?:so|it|that))?$")
# "...tack ship; no, don't"
_BARS_THE_LAST = re.compile(
    r"^(?:(?:but|and|or|no|wait|sir|mr \w+|rather|on second thoughts?) )*"
    r"(?:no|not|don t|do not|never|not yet|not now|don t do it|hold)$"
)
_HOLDS_THE_REST = re.compile(
    r"^(?:(?:but|and|so|then|only) )*"
    r"(?:when|whenever|once|if|as soon as|unless|after|the moment) i\b"
    r"|^(?:on|at) my (?:word|order|command|signal|mark|call)$"
    r"|(?<!not )(?<!don t )\bwait (?:till|until|for)\b"
)
# Those that keep a thing to the captain himself, until he says "you" or "we"
_HIMSELF = re.compile(
    r"\bi (?:shall|will|ll|am going to|mean to|intend to|must|may|have|had|was|did|would|could"
    r"|m going to)\b"
)
_THEM = re.compile(r"\b(?:you|we)\b")
_TURNS = re.compile(r"^(?:but|only|instead)\b")
_PARTS = re.compile(r"(,|\band then\b|\bthen\b|\band\b|(?=\bbut\b))")
_OR = re.compile(r"(?i)(\bn?or\b)(?! (?:not|no|never)\b)")
# "Belay that", however he goes on ("directly", "sir", "that order to tack"), but of a thing of the
# ship's ("belay that jib halliard"); "as you were saying" is talk
_TAKEN_BACK = re.compile(
    r"\bbelay (?:that|my last|the last)\b"
    r"|\bas you were\b(?! (?:\w+ing|told|ordered|asked|bid)\b)"
)
# A time of its own that is not yet, or an "if", about an order. "For now" and "until I come up"
# begin at once; "once more", "if you please", "after all" and "as soon as you can" are none
_CAN = r"(?: you (?:can|please|like|are ready|are able)| possible| convenient)"
_LATER = (
    rf"when(?!{_CAN})|as soon as(?!{_CAN})"
    r"|if(?! you (?:please|like|will)| it please)|unless|in case|should she|(?<!at )once(?! more)"
    r"|after(?! all)|at (?:noon|midnight|sunset|sunrise|dawn|dusk|\w+ bells?|\w+ o clock)"
    r"|in (?:a|an|\w+) (?:glass|glasses|hour|hours|minutes?)"
)
_NOT_YET = re.compile(rf"\b(?:before|{_LATER})\b")
# What a captain says after an order that is none of its own words
_AFTER = re.compile(
    r" (?:now|for now|again|yet|just yet|at all|any more|any longer|until|till|when|while|as soon"
    r"|if|unless|once|please|sir|mr \w+|before"
    r"|after|so|since|because|without|instead|directly|presently|yourself|myself|for me"
    r"|at (?:once|noon|midnight|sunset|sunrise|dawn|dusk|\w+ bells?)"
    r"|not (?:before|till|until)|no longer|is|are|was|were|has been|would|stands?|on my word)\b.*$"
)
# What doubts an order or tells of one, and asks for none: "I doubt we shall set the royals", "it is
# too soon to tack ship", "the frigate to windward is to tack"
_TOLD_OF = re.compile(
    r"\b(?:doubt|wonder|whether|why(?! not| don t you| do you not)|who|hardly|i had thought"
    r"|i have a mind|i ve a mind|told (?:me|us)|would have (?:me|us)|the other watch will"
    r"|(?:order|orders|ordered) the (?:squadron|fleet|convoy)"
    r"|the (?:day|night|last time|first time) (?:we|i|you|she)"
    r"|(?:if|had) (?:we|i|you|she|they|he)(?! (?:please|like|will|can|could|would))"
    r"|(?:too \w+|how|how long|when|failed|took .*|(?:was|were) (?:\w+|about)"
    r"|(?<!leave it )to me"
    r"|an? (?:poor|bad|ill) \w+|in no \w+|^a signal) to)\b"
    r"|^(?!.* you to$|(?:he|they) (?:is|are) to$|(?:that )?he has (?:my|the captain s) \w+ to$)"
    r"(?:they|he|she|the (?!(?:hands|people|watch|men|crew|guns|other|larboard|starboard"
    r"|officer|captain|lieutenant|master|mate|bosun|boatswain|gunner"
    r"|carpenter|helmsman|topmen|order|orders|signal|plan|ship|best|thing)\b)\w+)\b"
    r".*(?<!enough) to$"
)
# What says it of another: "she'll steer easier", "the helmsman will bear off"
_ANOTHERS = re.compile(
    r"\b(?!(?:you|we|i|hands|watch|people|men|officer|divisions?|battery|guns|marines)\b)"
    r"(?<!\bmr )\w+ (?:ll|will|may|can|must|should|shall)$"
)
# A thing's name, or what another did, and no order: "I do not like the trim of her"
_NO_ORDER_AFTER = re.compile(
    r"\b(?:the|a|an|(?<!have )(?<!let )her|his|its|our|their|my|your|this|that|these|those|of|with"
    r"|in|on|from|at|under|over|into|upon|about|(?<!orders )are|is|am|was|were|be|been|being"
    r"|has|have|had|having|does|did|i|she|he|it|they|who|which|what)$"
)
# What stands before an order in its clause where he plainly asks for it: every word of it one of
# these, one way of asking after another. After such an order need not name its thing ("trim",
# "open fire"); after any other words it does (`_order_at`)
_WHO = (
    r"(?:you|we|(?:the )?officer(?: of the watch)?|(?:the |all |your )?(?:hands|men|people|crew"
    r"|gunners|topmen|marines|watch)"
    r"|the (?:larboard|starboard|next) (?:watch|battery|division)"
    r"|one (?:more )?(?:watch|division|gun))"
)
_ORDERED = r"(?:orders?|leave|permission|word|consent|authority|command)"
_MAY = (
    r"(?:(?:may|shall|will|ll) have to|may|can|shall|will|ll|must|should|ought to"
    r"|d better|had better|had best|d best"
    r"|better|best|(?:are|is|re) (?:now |hereby )?(?:to|free to|clear to|at liberty to|allowed to"
    r"|permitted to|ordered to|cleared to)|(?:have|ve)(?: got)? to|need to|(?:have|ve)(?: got)?"
    rf" (?:my |the captain s )?{_ORDERED} to)"
)
_WISH = (
    r"(?:want|wants|need|needs|wish|wishes|would like|d like|would have|d have|will have|ll have"
    r"|order|orders|ask|asks|allow|allows|direct|directs|expect|trust|command|bid|bids|beg|require"
    r"|authori[sz]e|permit|desire|desires|instruct|say|says|suggest|recommend)"
)
_SOME_TIME = (
    r"(?:(?:at|by|before|after|on) (?:noon|midnight|sunset|sunrise|sundown|dawn|dusk|daybreak|first"
    r" light|dark|\w+ bells?(?: (?:in|of) the \w+(?: dog)? watch)?|\w+(?: \w+)? o clock"
    r"|the (?:turn|change|end) of the \w+)|(?:for|in) (?:a|an|the|\w+) (?:moment|present|glass"
    r"|glasses|minutes?|hours?|while)|when ready|for now|on the next (?:roll|tack|board))"
)
# ...and "when she is round you may", or "if the wind backs we can": the officer's own to judge
_WHEN_SHE = re.compile(
    rf"(?:when|whenever|once|as soon as|if|after|should|as)(?: (?!i\b)\S+){{1,14}}?"
    rf" (?={_WHO} {_MAY}(?: |$))"
)
_ASKING = re.compile(
    "(?:"
    + "|".join(
        (
            rf"{_WHO} {_MAY}",
            r"you (?:could|might)|(?:could|can|will|would|might) you",
            rf"i (?:think|believe|suppose)(?: that)?(?= {_WHO} {_MAY}(?: |$))",
            r"(?:i|we|he|the captain|captain \w+)(?: do| now| hereby)?"
            rf" {_WISH}(?: that)?(?: {_WHO}| her)?(?: to)?",
            r"(?:i|we)(?: hereby| now)? give(?: you| him)?"
            rf" (?:my |an? |the )?{_ORDERED} (?:for you )?to",
            rf"(?:the captain s|the|my|your) {_ORDERED} (?:is|are)(?: now)?"
            r" (?:to|for you to|that you)",
            r"(?:the captain s|my) compliments(?: and)?",
            rf"(?:that )?he (?:may|is to|has (?:my|the captain s) {_ORDERED} to)",
            rf"(?:have|let) (?:them|her|him|us|{_WHO})(?: (?:to|now|all))*",
            rf"(?:get|set|send|put|tell|bid|order) (?:them|her|him|{_WHO})(?: all)? to",
            r"i d|keep(?: her| on)?(?: settled| steady)?|take her (?:in|out|round|over) (?:to|and)",
            r"let s|go ahead(?: and)?|go(?: and| on and)?|proceed to|carry on(?: and)?|start to",
            r"begin to|(?:be|be so) (?:good|kind) (?:as|enough) to|be sure (?:to|and)",
            r"make sure (?:to|you|that you)|see (?:to it )?that you|see to it you|remember to",
            r"try (?:to|and)|(?:do not|don t|never) (?:fail|forget|hesitate) to|do|dare",
            r"why (?:not|don t you|do you not)|how about you",
            r"(?:it is|it s|its) (?:now |high )?time (?:to|we|you|for you to)|time to",
            _SOME_TIME,
            r"(?:if|when|whenever|as|as soon as|once) (?:you (?:please|like|will|can|are ready"
            r"|are able)|possible|convenient|it please you)",
            r"mr \w+|mister \w+|captain \w+|lieutenant(?: \w+)?|sir|gentlemen|lads|men|boys",
            r"my (?:good |dear )?(?:sir|lad|man|friend)|officer(?: of the watch)?|all hands|hands",
            r"and|then|so|also|but|now|or|too|to|for|well|very (?:well|good)|ok|okay|right|good",
            r"fine|yes|aye|indeed|certainly|of course|thank you|thanks|please|pray|kindly|just",
            r"simply|only|at once|immediately|presently|directly|smartly|handsomely|lively|quickly",
            r"cheerly|again|once more|first|next|finally|lastly|meanwhile|instead|perhaps|maybe",
            r"therefore|though|(?:un)?till?(?= you)|still|here|there|all right|alright",
            r"by all means|better|best|manually",
            r"carefully|gently|we",
        )
    )
    + r")(?= |$)"
)


_WE_SHALL = re.compile(rf"\b{_WHO} {_MAY} ")
# Asked of a man, and so an order: "could you tack ship?"
_WILL_YOU = re.compile(
    r"\b(?:(?:could|can|will|would|might|won t) you|why (?:not|don t you|do you not)|please)\b"
)
_RUN_ON = 40  # words with no stop among them are read so many at a time
_MOST_WORDS = 600  # ...and of one word of his no more than these; the line says so
_ORDER_WORDS = 14  # the longest order looked for, in words (the grammar's longest told is shorter)
NOT_THE_SHIPS = ("query", "free", "needs", "glass", "station", "book", "standing", "driver")


# Where a sentence ends; not at the point of "280.5", "St. Anthony Head" or "No. 8"
_SENTENCES = re.compile(r"((?:(?<!\bst)(?<!\bno)\.(?!\d)|[;:!?])+)")


# The apostrophe of "don't" and "she'll" parts two words; that of "stuns'ls" and "fo'c'sle" does not
_APOSTROPHE = re.compile(r"'(?=(?:t|ll|ve|re|d|s|m|clock)\b)|(?<!\w)'|'(?!\w)")


# The order put the other way about, at the head of its clause: "the flying jib can be taken in". Of
# the plain doings of a sail and no more; "cannot be" is none of it, and what is about the clause
# ("... when I give the word") bears on the order as it would on "take in the flying jib"
_DONE = {
    "taken in": "take in",
    "set": "set",
    "furled": "furl",
    "clewed up": "clew up",
    "hauled down": "haul down",
    "struck": "strike",
    "shaken out": "shake out",
    "loosed": "loose",
    "sheeted home": "sheet home",
}
_MAY_BE_DONE = re.compile(
    r"(?P<head>(?:^|[,;:.!]|\b(?:and|then)\b)\s*(?:(?:aye|yes|very well|sir|now|mr \w+)[\s,]+)*)"
    r"(?P<thing>(?:the|our|her) (?!sun\b|moon\b|land\b)[\w'-]+(?: [\w'-]+){0,3}?)"
    r" (?:can|may|are to|is to|had better) (?:now )?be (?P<done>" + "|".join(_DONE) + r")\b",
    re.I,
)
# ...and an order said by its name alone: "soundings with the lead, if you like"
_SOUNDINGS = re.compile(
    r"(?P<head>(?:^|[,;:.!])\s*(?:(?:aye|yes|very well|and|sir|mr \w+)[\s,]+)*)"
    r"soundings(?: (?:with|by) the lead)?"
    r"(?=\s*(?:$|[,;:.!]|(?:if you (?:please|like|will|can)|please|sir|at once|now)\b))",
    re.I,
)


# "lay her aboard: the brig", as the order itself is written: the sail is the order's, and was cut
# from it at the colon, so that the officer had no leave for the very words he was told
_WHOM_TO_BOARD = re.compile(
    r"\b(aboard|alongside):\s+(?=(?:the|our)\s)(?![^.;:!?]*\b(?:is|are|was|has|have|will|serves)\b)",
    re.I,
)


def _as_orders(words: str) -> str:
    """His words with the orders put the other way about, or by a name, as the grammar has them."""
    words = _MAY_BE_DONE.sub(
        lambda m: f"{m['head']}{_DONE[m['done'].lower()]} {m['thing']}",
        words.replace("\u2019", "'"),
    )
    words = _WHOM_TO_BOARD.sub(r"\1 ", words)
    return _SOUNDINGS.sub(lambda m: f"{m['head']}heave the lead", words)


def _folded(text: str) -> str:
    """Without its accents: "the Espi\u00e8gle" and "the Espiegle" are one ship."""
    if text.isascii():
        return text
    parts = unicodedata.normalize("NFKD", text)
    return "".join(c for c in parts if not unicodedata.combining(c))


def _norm(text: str) -> str:
    said = str(text or "").lower().replace("\u2019", "'")
    said = _APOSTROPHE.sub(" ", re.sub(r"(?<!\d)[.,]|[.,](?!\d)|[;:!?\"]+", " ", said))
    return " ".join(said.split())


# What the words about an order make of it: he asks for it; it may be talk, and is asked for only
# where it names a thing the grammar knows; it is barred, and ends what stands; or it is held for
# his word, and does neither
ASKS, TALK, BARS, HOLDS = "asks", "talk", "bars", "holds"


class _Clause(NamedTuple):
    words: str
    struck: str  # what stands about it in its sentence: `BARS` it, `HOLDS` it, or "" neither;
    # or `ASKS`, that he grants it ("..., you may")
    joint: str  # the word or comma before it


def _in_parts(sentence: str) -> Iterator[str]:
    """What `_clauses` goes by: the sentence at its commas, "and"s and "then"s, and at an "or" once
    something is forbidden ("do not set the royals or tack ship")."""
    no = False
    for part in _PARTS.split(sentence):
        no = no or _FORBID.search(_norm(part or "")) is not None
        yield from _OR.split(part) if no else (part,)


def _clauses(sentence: str) -> list[_Clause]:
    """A sentence in clauses. "And", "then" and "or" carry on what forbids; a comma begins afresh
    ("do not wait for me, tack ship"), but after a bare "do not" and in a list with an "or"."""
    out: list[_Clause] = []
    listed = re.search(r",\s*(?:or|nor)\b", sentence) is not None
    forbidden = himself = held = alone = False
    joint = ""
    for part in _in_parts(sentence):
        c = _norm(part or "")
        if not c or c in ("and", "then", "and then", "or", "nor"):
            joint = str(part or "").strip() or joint
            continue
        if _TURNS.match(c):
            forbidden = himself = alone = False
        elif joint == "," and not listed and not alone:
            forbidden = himself = False
        elif _THEM.search(c):
            himself = False
        if out and _BARS_THE_LAST.match(c):
            out[-1] = out[-1]._replace(struck=BARS)
        elif out and _GRANTS_THE_LAST.match(c):
            out[-1] = out[-1]._replace(struck=out[-1].struck or ASKS)
        elif out and _HOLDS_THE_LAST.match(c):
            out[-1] = out[-1]._replace(struck=out[-1].struck or HOLDS)  # "but not till I say"
        run = c.split()
        for at in range(0, len(run), _RUN_ON):
            piece = " ".join(run[at : at + _RUN_ON])
            struck = BARS if forbidden or himself else HOLDS if held else ""
            out.append(_Clause(piece, struck, joint if at == 0 else ""))
        alone = _FORBID_ALONE.match(c) is not None or (alone and joint == ",")
        # a "no" of the case he gives it for is not the order's: "you may brace the yards if there
        # is no wind to trim to". A case said first may have it after: "if it blows do not"
        his = _NO_FORBIDDING.sub(" ", c)
        case = _THE_CASE.search(his)
        if case is not None and _asked(his[: case.start()].strip()) != ASKS:
            his = his[: case.start()]
        forbidden = forbidden or _FORBID.search(his) is not None
        himself = himself or _HIMSELF.search(c) is not None
        held = held or _HOLDS_THE_REST.search(c) is not None
        joint = ""
    return out


def _reader(ship: Any, vocab: Any) -> Any:
    """The order some words begin with, as (its words, the order, how many words it took); None for
    none. `ends`: where the clause they begin in ends, and those after it. Of its own clause as much
    as reads, without the time he sets; and with the clauses after it where that is one order still.
    One of the grammar's phrases that holds an "and" ("full and by") is of one clause.

    The grammar takes some thousandths of a second to refuse a thing, so it is asked only of what
    begins with an order's words."""
    from freesail.orders import grammar as imperative

    phrases = vocab.phrase_to_verb
    longest = max((len(p.split()) for p in phrases), default=0)

    @functools.cache
    def parse(text: str) -> Any:
        try:
            order = imperative.parse(ship, text, vocab)
        except Exception:  # noqa: BLE001  (words the grammar does not read)
            return None
        spec = vocab.verbs[order.verb]
        if spec.object in NOT_THE_SHIPS:
            return None
        said = order.object or {"heading", "points"} & set(order.modifiers)
        if spec.object == "heading" and not said:
            return None  # "steer", and no course said
        return order

    def up_to(words: list[str], n: int) -> tuple[str, Any, int] | None:
        whole = " ".join(words[:n])
        short = _AFTER.sub("", whole).strip()
        if short.endswith((" for", " with", " to", " of")):
            short = whole  # "send the boat to the Plover for Mr Lacey", and the man is of the order
        for text in dict.fromkeys((short, whole)):
            order = parse(text) if text else None
            if order is not None:
                return text, order, len(text.split())
        return None

    def read(words: list[str], ends: list[int]) -> tuple[str, Any, int] | None:
        plain = [re.sub(r"[^\w']+", " ", w).strip() for w in words]
        begins = [n for n in range(1, longest + 1) if " ".join(plain[:n]) in phrases]
        if not begins:
            return None
        own = next((e for e in ends if e >= begins[-1]), len(words))
        found = next((r for n in range(own, 0, -1) if (r := up_to(words, n)) is not None), None)
        for n in (e for e in ends if own < e <= _ORDER_WORDS):
            # of two things, or with a word more after a comma: "brace the fore and main yards",
            # "reef the topsails, one reef". Not where the grammar would take any words after it
            more = up_to(words, n)
            if more is None or not strict(more[0]):
                continue
            if found is None or (more[1].verb == found[1].verb and more[2] > found[2]):
                found = more
        return found

    def strict(text: str) -> bool:
        """Whether the grammar knows what an order is of, and has not taken any words for it."""
        if " " in text and text in phrases:
            return True  # "open fire": one of its own phrases, whole
        order, more = parse(text), parse(f"{text} xyzzy")
        return more is None or bool(order.object) and more.object == order.object

    begins = {p.split()[0] for p in phrases}
    read.strict = strict  # type: ignore[attr-defined]
    read.begins = lambda w: re.split(r"[^\w']", w)[0] in begins  # type: ignore[attr-defined]
    return read


# What the deck reads besides the grammar's orders: a sentence that is all his words together, a
# standing order, a sheet posted or a word to another ship; and a signal, or stores, in its clause
_BEFORE_A_SENTENCE = re.compile(
    r"^(?:(?:mr \w+|please|pray|kindly|to|now|aye|yes|do not|don t|never|you (?:may|will|can|must)"
    r"|i want you to|not|make sure to) ?)*$"
)
_ARTICLES = re.compile(r"\b(?:the|a|an) ")


def _whole(ship: Any, words: str) -> Heard | None:
    """A sentence of the deck's that is all of what he says ("standing order: at two bells ...",
    "hail the brig: what ship is that?")."""
    from freesail.orders import signals
    from freesail.standing import grammar as standing
    from freesail.world import books

    hail = re.search(r"\b(?:hail|say to)\b.*", words, re.I | re.S)
    if hail is not None and signals.recognises(hail.group(0), ship) == "hail":
        head = _norm(words[: hail.start()])
        if _BEFORE_A_SENTENCE.match(head):
            said = _norm(hail.group(0))
            text = _AFTER.sub("", said).strip()  # "hail her again, if you will"
            return Heard(text, _asked(head) == ASKS, False, said[len(text) :].strip())
    said = _norm(words).split()
    for at in range(min(len(said), 7)):
        head, text = " ".join(said[:at]), " ".join(said[at:])
        if _BEFORE_A_SENTENCE.match(head) and (
            standing.recognises(text) or books.recognises(text) or text.startswith("aboard the ")
        ):
            return Heard(text, _asked(head) == ASKS, False)
    return None


def _by_its_words(ship: Any, vocab: Any, run: list[str], ends: list[int]) -> Any:
    """A signal, or stores asked for, in a clause: (where it begins, its words, how many)."""
    from freesail.orders import _stores_order, signals

    for at in range(ends[0]):
        how = _asked(" ".join(run[:at]))
        if how == TALK:
            continue
        for end in ends:
            whole = " ".join(run[at:end])
            text = _AFTER.sub("", whole).strip() or whole
            if text.endswith((" for", "signal to", " that")) and end != ends[-1]:
                continue  # and what it says, in the next: 'the signal for "show your colours"'
            if signals.recognises(text, ship) or _stores_order(text) is not None:
                if _read(ship, vocab, text) is None:
                    return at, text, len(text.split()), how
    return None


def orders_in(ship: Any, vocab: Any, words: str) -> list[Heard | None]:
    """The orders in the captain's words, in their order; None where he takes his word back. What he
    puts between quotation marks begins afresh ("try giving it a 'trim the sails'")."""
    heard = _once(("words", id(ship), words), lambda: _orders_in(ship, vocab, words))
    return list(heard)


def _orders_in(ship: Any, vocab: Any, words: str) -> list[Heard | None]:
    if (whole := _whole(ship, str(words or ""))) is not None:
        return [whole]
    read = _reader(ship, vocab)
    out: list[Heard | None] = []
    words = re.sub(r"[\"\u201c\u201d]", ", ", _as_orders(str(words or "")))
    words = _NOT_THIS.sub(r"\1 ", words)
    said = [*_SENTENCES.split(words.lower().replace("\u2019", "'")), ""]
    after = [*said[2::2], ""]
    begun = back_to = 0  # where the orders of this sentence and of the one before begin
    for sentence, end, then in zip(said[::2], said[1::2], after, strict=True):
        clauses = _clauses(sentence)
        no = _BARS_THE_LAST.match(_norm(then)) is not None  # "tack ship? No."
        if no:
            clauses = [x._replace(struck=BARS) for x in clauses]
        # what he asks about is neither leave nor the end of any: "have you set the royals?"
        question = "?" in end and not no and _WILL_YOU.search(_norm(sentence)) is None
        back_to, begun = begun, len(out)
        chain = begun
        half_read: list[str] = []  # the verbs of what he forbids and names more of than was read
        k, last = 0, None  # `last`: the order of the clause before, for "... and the royals"
        while k < len(clauses) and not question:
            c = clauses[k]
            if c.struck == BARS and c.joint and last is not None and not last[0].gives:
                # "do not set the fore or main royal till I come up", which is no "come up"
                c = clauses[k] = c._replace(words=_AFTER.sub("", f" {c.words}").strip() or c.words)
            back = _TAKEN_BACK.search(c.words)
            if back is not None and not _gear(ship, f"belay the{c.words[back.end() :]}"):
                head, rest = c.words[: back.start()].strip(), c.words[back.end() :].strip()
                late = _NOT_YET.search(f"{head} {rest}")
                if not (c.struck or late or _asked(head) in (BARS, HOLDS)):
                    out.append(None)
                    said = _order_at(rest.split(), [len(rest.split())], read) if rest else None
                    if said is not None and said[3] > 1:  # "belay that tack ship", and no comma
                        out += _orders_in(ship, vocab, rest)
                k, last = k + 1, None
                continue
            # the clause, and those after it: an order's own words may hold an "and" or a comma
            run, ends = list(c.words.split()), [len(c.words.split())]
            for n in clauses[k + 1 :]:
                if len(run) > ends[0] + _RUN_ON:
                    break
                run += [*([n.joint] if n.joint not in ("", ",") else []), *n.words.split()]
                ends.append(len(run))
            took = _order_at(run, ends, read, c.struck == ASKS)
            own = _by_its_words(ship, vocab, run, ends)
            if own is not None and (took is None or own[0] <= took[0]):
                at, text, n, how = own
                used = next((i + 1 for i, e in enumerate(ends) if at + n <= e), len(ends))
                after = _norm(words).partition(text)[2].strip()
                rest = " ".join(run[at + n : ends[used - 1]])
                if how != BARS:
                    how = c.struck or (HOLDS if _waits(rest) else how)
                late = _NOT_YET.search(f"{' '.join(run[:at])} {rest}") is not None
                out.append(Heard(text, how == ASKS, late, after))
                k, last = k + used, None
                continue
            if took is None:
                if last is not None and c.joint:
                    before = last[0]
                    for text in _of_things(last[1], c.words, [] if before.gives else clauses[k:]):
                        again = read(text.split(), [len(text.split())])
                        if again and _said_all(again[0], text) and read.strict(again[0]):
                            # "clew up the foresail and the topgallants"
                            out.append(Heard(again[0], before.gives, before.timed))
                            break
                    else:
                        if before.gives and (_IS_REVOKED.search(c.words) or _waits(c.words)):
                            # of all the list: "my order to let go the small bower and the best
                            # bower is cancelled"
                            out[chain:] = [x and x._replace(gives=False) for x in out[chain:]]
                            before = before._replace(gives=False)
                            last = before, last[1]
                        if not before.gives and c.joint in ("or", "nor", "and"):
                            half_read.append(before.text.split()[0])
                elif c.struck == BARS or _FORBID.search(_NO_FORBIDDING.sub(" ", c.words)):
                    # "do not set the fore or main royal": of what the last of them names
                    own_, ends_ = c.words.split(), _last_words(clauses[k:])
                    then_ = clauses[k + 1] if k + 1 < len(clauses) else None
                    if (
                        then_
                        and then_.joint in ("or", "nor")
                        and read.begins(then_.words.split()[0])
                    ):
                        half_read += _verb_forbidden(c.words, read.begins)  # "do not reef or furl"
                    for words_ in ([*own_, *end.split()] for end in ends_):
                        took = _order_at(words_, [len(words_)], read)
                        # its verb is his in this clause: not "no, weigh anchor"
                        if took and took[0] < len(own_) and took[0] + took[3] == len(words_):
                            last = Heard(took[1], False, False), took[2]
                            out.append(last[0])
                            break
                    else:
                        half_read += _verb_forbidden(c.words, read.begins)
                elif _REVOKES.search(c.words):
                    half_read += _verb_forbidden(c.words, read.begins)
                k += 1
                continue
            at, text, order, n, how = took
            used = next((i + 1 for i, e in enumerate(ends) if at + n <= e), len(ends))
            head, rest = " ".join(run[:at]), " ".join(run[at + n : ends[used - 1]])
            struck = next((x.struck for x in clauses[k : k + used] if x.struck), "")
            how = how if how == BARS else struck or how
            if used > 1 and how in (ASKS, TALK):
                # what comes after the last of two things is of both: "set the jib and the royals
                # when I give the word"
                if _TAKEN_AFTER.search(_NO_FORBIDDING.sub(" ", rest)):
                    how = BARS
                elif _waits(rest):
                    how = HOLDS
            asks = how in (ASKS, TALK)
            if order.verb == "belay that" and not _gear(ship, text):
                # his word taken back in the grammar's other words ("avast there"), and never an
                # order of the ship's to have leave for
                if asks and not _NOT_YET.search(f"{head} {rest}"):
                    if not _gear(ship, f"belay the {rest}"):
                        out.append(None)
                k, last = k + used, None
                continue
            if not asks and re.match(r"(?:or|nor|and)\b", rest):
                half_read.append(text.split()[0])  # "steer north or west when I give the word"
            around = f"{head} {rest} {clauses[k - 1].words if k and c.joint == ',' else ''}"
            late = _NOT_YET.search(around) is not None
            heard = Heard(text, asks, late, " ".join(run[at + n :]))
            chain = len(out)  # where the list this order begins has its first
            out.append(heard)
            halves = text.split(" and ")
            if len(halves) > 1 and all(h in vocab.phrase_to_verb for h in halves):
                # two orders the grammar has as one: "up anchor and make sail"
                out += [Heard(h, heard.gives, heard.timed) for h in halves]
            if used > 1 and how == BARS:
                # each of what he forbids by itself: "do not steer north, west or south"
                first = " ".join(run[at : ends[0]])
                if first != text and (again := read(first.split(), [ends[0] - at])) is not None:
                    out.append(Heard(again[0], False, False))
                for n_ in clauses[k + 1 : k + used]:
                    for each in (_of_it(order, n_.words), f"{order.verb_phrase} {n_.words}"):
                        again = read(each.split(), [len(each.split())])
                        if again and again[0] == each:
                            out.append(Heard(each, False, False))
            if used > 1 and vocab.verbs[order.verb].object == "sail":
                # the things after the first by themselves, where the whole does not name them all:
                # "shift the trysail for the mainsail and the storm jib for the jib"
                for n_ in clauses[k + 1 : k + used]:
                    each = _of_it(order, n_.words)
                    again = read(each.split(), [len(each.split())])
                    if again and again[0] == each and not _gear(ship, each) <= _gear(ship, text):
                        out.append(Heard(each, heard.gives, heard.timed))
            if (no := _FORBID.search(text)) is not None:
                # "do not fire" is an order of the game's, and forbids another besides
                past = len(text[: no.end()].split())
                other = read(run[at + past :], [e - at - past for e in ends if e > at + past])
                if other is not None:
                    out.append(Heard(other[0], False, False))
            last, k = (heard, order), k + used
            # and the one within it or after it: "lay aloft to set the royals", "all hands set the
            # royals", "all hands reef the topsails"
            more = rest or ("" if read.strict(text) else text.partition(" to ")[2])
            if text.startswith("all hands "):
                more = f"{text} {rest}".removeprefix("all hands ").strip()
            we = _WE_SHALL.search(more)  # "head north for Torbay, where we'll heave to"
            more = "" if not heard.gives else more if we is None else more[we.start() :]
            on = _order_at(more.split(), [len(more.split())], read) if more else None
            if on is not None and on[3] > 1 and on[4] == ASKS:
                k -= 1
                clauses[k] = _Clause(more, "", "")
        # THE SAFE SIDE (the lead's rule, nudge 558): a "no" or a wait that the reading can set
        # against nothing is taken for what he names here; or for the sentence before, where he
        # names nothing here ("I do not want it done yet") or says "do it"
        here = [x for x in out[begun:] if x is not None]
        gives = [x for x in here if x.gives]
        said_so = not gives and (not here or _DO_IT.search(_norm(sentence)) is not None)
        if not question and (said_so or here and len(gives) == len(here)):
            of = begun if gives else back_to
            texts = {x.text for x in out[of:] if x is not None}
            if len(texts) == 1 and gives:
                # an order may be a "no" or a wait in its own words: "wait for the word", "cancel"
                its = texts.copy().pop()
                clauses = [x._replace(words=x.words.replace(its, " ").strip()) for x in clauses]
            if _unplaced(clauses, {x.split()[0] for x in texts}, read.begins):
                out[of:] = [x and x._replace(gives=False) for x in out[of:]]
        # ...and its other end (nudge 571): what he forbids and does not all read
        out += [Heard(x, False, False, of_verb=True) for x in dict.fromkeys(half_read)]
    return out


def _verb_forbidden(words: str, begins: Any) -> list[str]:
    """The first word of an order that stands right after a "no", or after "my order to", where the
    order itself was not read: "do not set either the fore...", "cancel my order to set the..."."""
    after = [words[no.end() :].split() for no in _A_NO.finditer(words)]
    after += [words[x.end() :].split() for x in _TO_DO.finditer(words)]
    return [
        x[0]
        for x in after
        if x and (x[0] not in _ANY_DOING or x[:2] == ["let", "go"]) and begins(x[0])
    ]


def _unplaced(clauses: list[_Clause], named: set[str], begins: Any) -> bool:
    """Whether a sentence whose orders all give leave has a "no" or a wait in it that the reading
    has set against none of them, and that may be of them: a wait for his word; or a "no" that
    stands bare ("but not yet") or points back ("I do not want it done"). One with a thing of its
    own to forbid is placed, and leaves the order alone ("no shouting", "and not touch the yards"),
    as is one of a case ("do not if it blows"), and of another order than those `named` ("set the
    royals; do not take them in")."""
    for k, c in enumerate(clauses):
        if _TAKEN_BACK.search(c.words) or k == 0 and _NO_INDEED.match(c.words):
            continue
        said = _NO_FORBIDDING.sub(" ", c.words)
        if _waits(said):
            return True
        if _A_REASON.search(said):
            continue
        for no in _A_NO.finditer(said):
            of = said[no.end() :]
            verb = of.split()[0] if of.split() else ""
            if verb and verb not in named and verb not in _ANY_DOING and begins(verb):
                continue
            if _IN_A_CASE.search(of) is None and (_BARE.match(of) or _POINTS_BACK.search(of)):
                return True
    return False


def _plain(text: str) -> str:
    return _ARTICLES.sub("", f"{_norm(text)} ").strip()


def _no(words: str) -> bool:
    """Whether they forbid, or take an order back."""
    said = _NO_FORBIDDING.sub(" ", words)
    return any(no.search(said) for no in (_FORBID, _IN_PLACE_OF, _FIRST, _REVOKES))


def barred(words: str) -> bool:
    """Whether his words hold one of the three classes that bar leave (`allow_by_name`)."""
    said = _norm(words)
    return _no(said) or _waits(said)


def _waits(words: str) -> bool:
    """Whether they hold an order for the captain's word."""
    return _AT_HIS_WORD.search(words) is not None or _ONLY_HIS.search(words) is not None


def _asked(head: str) -> str:
    """What the words before an order in its clause make of it (`ASKS`, `TALK`, `BARS`, `HOLDS`)."""
    when = _WHEN_SHE.search(head)
    plain = head if when is None else f"{head[: when.start()]} {head[when.end() :]}".strip()
    if _no(plain):
        return BARS
    if _TOLD_OF.search(head):
        return TALK  # "I was told to tack ship"
    if _HIMSELF.search(plain) and not _THEM.search(plain):
        return BARS
    if _AT_HIS_WORD.search(head) or _BEFORE_HIS_WORD.search(head):
        return HOLDS
    if when is not None and _no(when.group(0)):
        return HOLDS
    while plain:
        way = _ASKING.match(plain)
        if way is None:
            return TALK
        plain = plain[way.end() :].strip()
    return ASKS


def _said_all(read: str, text: str) -> bool:
    """Whether what was read is all of the words, but for a time or a "please" after them."""
    return read in (text, _AFTER.sub("", text).strip())


def _of_it(order: Any, words: str) -> str:
    """The same done to another thing: "clew up the foresail and the topgallants"."""
    return f"{order.verb_phrase.removesuffix(' the')} the {_bare(words)}"


def _of_things(order: Any, words: str, after: list[_Clause]) -> Iterator[str]:
    """The same done to another thing, as it may be read. A "no" reaches to the end of its clause,
    and to a thing named by half its name (the lead's rule, nudge 531's round): "do not steer north
    or west", "do not set the fore, main or mizen royal". `after`: the clause and what follows it,
    where the order is forbidden, and none where it is given."""
    if after:
        words = _AFTER.sub("", f" {words}").strip()  # "...or main royal yet", "till I come up"
    yield _of_it(order, words)
    if after:
        # "steer" and "west"; "let go", of "let go the small bower", and "the best bower"
        said = order.verb_phrase.split()
        yield from (" ".join([*said[:n], words]) for n in range(len(said), 0, -1))
        for end in _last_words(after):
            yield f"{_of_it(order, words)} {end}"


def _last_words(clauses: list[_Clause]) -> Iterator[str]:
    """What the things of a list are, by its last: "royal", of "the fore, main or mizen royal"."""
    last = ""
    for c in clauses[1:]:
        if c.joint not in ("or", "nor", "and", ","):
            break
        last = _AFTER.sub("", f" {c.words}").strip()
        if c.joint != ",":
            break
    words = last.split()
    yield from (" ".join(words[-n:]) for n in (1, 2) if len(words) > n)


def _bare(words: str) -> str:
    return words.removeprefix("the ")


def _order_at(run: list[str], ends: list[int], read: Any, granted: bool = False) -> Any:
    """The first order in a clause: (where it begins, its words, the order, how many words, what the
    words about it make of it). After words that are none he asks with, one that names a thing the
    grammar knows: "the bosun would like to set the royals", and not "a bit of sound reasoning"."""
    for at in range(ends[0]):
        if not read.begins(run[at]):
            continue  # the reading of all that is before it costs more than this
        head = " ".join(run[:at])
        how = _asked(head)
        if how != ASKS and _NO_ORDER_AFTER.search(head):
            continue  # "I do not like the trim of her"
        found = read(run[at:], [e - at for e in ends])
        if found is None:
            continue
        if (
            how == TALK
            and not granted
            and (
                _TOLD_OF.search(head)
                or found[2] < 2
                and not head.endswith("you to")
                or not read.strict(found[0])
                or found[0].startswith(("the ", "a "))
                or _ANOTHERS.search(head)
            )
        ):
            continue
        rest = " ".join(run[at + found[2] : ends[0]])
        if _OF_HIS_ORDER.match(f"{found[0]} {rest}"):
            continue  # "cancel my order to tack ship": of that order, and not the last
        if _TAKEN_AFTER.search(_NO_FORBIDDING.sub(" ", rest)):
            how = BARS  # "my order to tack ship is cancelled"
        elif how in (ASKS, TALK) and _SPOKEN_OF.match(rest):
            continue
        elif how != BARS and _waits(rest):
            how = HOLDS
        return at, *found, how
    return None


# -- what stands ------------------------------------------------------------------------

# What an order says besides its verb and what it is of that makes it another order
_VALUES = (
    "heading",
    "points",
    "direction",
    "reefs",
    "fathoms",
    "tack",
    "brace_to",
    "brace_mode",
    "close",
    "canvas_no",
)


class _Remembered(threading.local):
    """What an order's words are read as, kept while one word of the captain's, or a game's words
    one after another, are worked through (`remembering`): the grammar takes some thousandths of a
    second for each, and what stands is read against every order he gives."""

    kept: dict[Any, Any] | None = None


_REMEMBERED = _Remembered()


@contextlib.contextmanager
def remembering() -> Iterator[None]:
    if _REMEMBERED.kept is not None:
        yield
        return
    from freesail.orders.errors import without_hints

    _REMEMBERED.kept = {}
    try:
        with without_hints():
            yield
    finally:
        _REMEMBERED.kept = None


def _remembered(work: Any) -> Any:
    @functools.wraps(work)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        with remembering():
            return work(*args, **kwargs)

    return wrapped


def _once(key: Any, make: Any) -> Any:
    kept = _REMEMBERED.kept
    if kept is None:
        return make()
    if key not in kept:
        kept[key] = make()
    return kept[key]


def _acts(ship: Any, text: str) -> list[Any]:
    from freesail.standing.runtime import order_acts

    return _once(("acts", id(ship), text), lambda: order_acts(ship, text))


def _read(ship: Any, vocab: Any, text: str) -> Any:
    from freesail.orders import grammar as imperative

    def make() -> Any:
        try:
            return imperative.parse(ship, text, vocab)
        except Exception:  # noqa: BLE001  (words the grammar does not read)
            return None

    return _once(("order", id(ship), text), make)


def _parts(ship: Any, text: str) -> frozenset[str]:
    return frozenset(p for a in _acts(ship, text) for p in a.parts)


def _gear(ship: Any, text: str) -> frozenset[str]:
    """The sails, spars and lines an order lays hands on; not the helm, the anchors or the people,
    which are one part of the ship's whatever course, anchor or man is named."""
    return _parts(ship, text) & frozenset(getattr(ship, "parts", {}))


def _one_thing(ship: Any, a: Any, b: Any) -> bool:
    """Whether two orders of one verb are of the same place, anchor, person or gear by their words;
    one that names none is of any ("let go the anchor", of the best bower)."""
    from freesail.orders.stations import thing_named

    if _folded(a.object or "") != _folded(b.object or ""):
        return False
    keys = [thing_named(ship, o.verb, o.verb_phrase, o.object or "") for o in (a, b)]
    return None in keys or keys[0][0] == keys[1][0]


def _same(a: Any, b: Any) -> bool:
    """One order in the same or other words, but for the things it is of. A reef is one reef."""

    def value(order: Any, k: str) -> Any:
        said = order.modifiers.get(k)
        return 1 if said is None and k == "reefs" and order.verb == "reef" else said

    return a.verb == b.verb and all(value(a, k) == value(b, k) for k in _VALUES)


def _on_the_tack_told(order: Any, told: Any) -> Any:
    """An order that leaves out the tack he named ("heave to", of "heave to on the starboard tack")
    is asked for as he told it."""
    tack = told.modifiers.get("tack")
    if tack is None or order.modifiers.get("tack") is not None:
        return order
    return dataclasses.replace(order, modifiers={**order.modifiers, "tack": tack})


# The yards laid one way are laid no other; and "cease firing" ends every order to fire. Neither is
# of the vocabulary's `undoes`, which counts the links of a chain of contrary orders: an officer who
# fires, ceases and fires again is fighting his guns, and is to have no word for it
_YARDS = frozenset({"brace", "square", "back"})
_GUNS = frozenset({"fire", "fire as they bear", "fire on the roll", "fire by divisions"})
_SILENCES = {
    "cease firing": _GUNS,
    "hold your fire": _GUNS,
    "marines hold your fire": frozenset({"marines fire by volley", "marines fire at will"}),
    "small arms hold your fire": frozenset({"small arms fire at will"}),
}


def _ends(
    ship: Any, vocab: Any, later: Any, later_text: str, told: Any, told_text: str
) -> frozenset:
    """The parts of an order told that a later one, given, undoes."""
    if _course(vocab, later) and _course(vocab, told):
        if _same(later, told) and _one_thing(ship, later, told):
            return frozenset()
        if vocab.verbs[later.verb].object == "points" and told.verb == "shape a course for":
            return frozenset()  # "come up half a point", for a rock or a sail: bound there still
        return _parts(ship, told_text) or frozenset({""})
    if {later.verb, told.verb} <= _YARDS and not _same(later, told):
        return _parts(ship, later_text) & _parts(ship, told_text)  # braced another way
    if told.verb in _SILENCES.get(later.verb, ()):
        return _parts(ship, told_text) or frozenset({""})
    shared: set[str] = set()
    for a in _acts(ship, later_text):
        for b in _acts(ship, told_text):
            if frozenset((a.verb, b.verb)) in vocab.undoes:
                shared |= a.parts & b.parts
    return frozenset(shared)


def _course(vocab: Any, order: Any) -> bool:
    """Her course by its name, by points or by the wind; not a word to the helm of the moment."""
    return vocab.verbs[order.verb].object in ("heading", "points") or order.verb in (
        "keep her full",
        "shape a course for",
    )


class Leave(NamedTuple):
    """One leave that stands: which of the captain's words gave it, the order's own words, the parts
    taken out of it since, what he said after it, and the grant where he gave it by name ("you may
    ..."; `agents.agent.Grant`). There is this one list and no other of what a station may do by the
    captain's word: its named grants are read out of it. Kept as plain tuples (`AgentState.leaves`),
    so that a checkpoint names no class for it."""

    n: int
    text: str
    less: tuple[str, ...] = ()
    rest: str = ""
    grant: Any = None
    once: bool = False  # by his plain yes to what was asked (`PLAIN_YES`): for one giving of it


# A captain's plain yes, whole: these words and no other (the lead's ruling on carried fault 520,
# which narrows that of 23 December in 296). It is leave only for the one order that the officer
# has just asked leave for, and once (`reports._his_yes`)
PLAIN_YES = re.compile(
    r"^(?:(?:aye|yes|make it so|very well|do so|carry on|if you please|please|sir|mr \w+) ?)+$"
)
# An asking for leave, at the head of its clause and with the order next after it (the lead's ruling
# of 1 January 2027, which narrows that of 31 December: "Yes" to "is it too dark to tack ship?" and
# "Very well" to "the frigate is about to tack ship" were leave). Where the words are not surely
# one of these, a yes is no leave.
_LEAVE = r"(?:leave|permission)"
_ASKS_LEAVE = re.compile(
    r"^(?:(?:aye|yes|sir|captain|mr \w+|please|pray|then|now|so|and|but|well|excuse me|"
    r"(?:i )?beg (?:your )?pardon) )*"
    r"(?:(?P<alone>(?:if|whether) (?:i|we) (?:may|might|shall|should)|whether to)|"
    r"(?:may|might|shall|should) (?:i|we)|"
    r"(?:with|by) your " + _LEAVE + r" (?:sir )?(?:i|we) (?:shall|will|ll|would|may)|"
    r"(?:have (?:i|we)|do (?:i|we) have) (?:your )?" + _LEAVE + r" to|"
    r"(?:(?:may i |(?:i|we) (?:would |should |must )?)?"
    r"(?:ask|asking|beg|begging|request|requesting|crave|craving|like) )?"
    r"(?:for )?(?:your |the captain s )?" + _LEAVE + r" to|"
    r"(?:i|we) (?:should|would) like to|"
    r"(?P<shall>(?:i|we) (?:shall|will|ll)))"
    r"(?: (?:now|please|just|then))* "
)
_BY_YOUR_LEAVE = re.compile(r" (?:with|by) your " + _LEAVE + r"$")
# What may stand after the order in its clause, or as a clause after it: courtesy, and his reason
_COURTESY = re.compile(
    r"^(?:(?:sir|captain|mr \w+|please|if you please|now|at once|directly|again|myself|then|"
    r"(?:with|by) your " + _LEAVE + r") ?)*$"
)
_HIS_REASON = re.compile(r"^(?:as|for|because|since) ")
# A choice, or a time or a case that the asking hangs on: a yes does not say which
_ON_TERMS = re.compile(
    r"\b(?:or|if|whether|when|whenever|(?<!at )once|unless|until|till|before|after|while|should|"
    r"provided|supposing|in case|as soon as|as long as)\b"
)
_SEND_FOR_WHOM = ("him", "her", "them")


def is_plain_yes(words: str) -> bool:
    said = _norm(words)
    named = re.sub(r"\b(?:if you please|please|sir|mr \w+)\b", "", said).strip()
    return bool(named) and PLAIN_YES.match(said) is not None


# A captain's "no" or "wait" after his plain yes, which ends the leave it gave (the lead's ruling of
# 1 January 2027): at the head of his words, or a "wait" and a "not yet" anywhere in them
_ON_SECOND_THOUGHTS = re.compile(
    r"^(?:(?:but|and|aye|yes|sir|mr \w+|stay|on second thoughts?) )*"
    r"(?:no|nay|not now|hold|avast|stop)\b(?! (?:need|matter|doubt|objection|fear)\b)"
    r"|(?<!\bnot )(?<!\bt )\bwait\b|\bnot (?:just )?yet\b"
)


# ...and a forbidding that names no order, where the leave was made by a word that named none
_FORBIDS_IT = re.compile(
    r"^(?:(?:but|and|aye|yes|sir|mr \w+) )*(?:do not|don t|never)\b(?! (?:wait|fear|trouble)\b)"
)


@_remembered
def thinks_better(ship: Any, vocab: Any, words: str) -> bool:
    """Whether his word takes back a leave given by a plain yes: "No, wait", "do not do it", "never
    mind"; not "do not set the royals", which is of the royals."""
    said = _norm(words)
    if _ON_SECOND_THOUGHTS.search(said) is not None:
        return True
    return _FORBIDS_IT.match(said) is not None and not _names_an_order(ship, vocab, said)


# A captain's whole "no" to what he was asked: the clause at the head of his words, and nothing
# in it but the no
_NO = (
    r"(?:no|nay|never|not now|not (?:just )?yet|not on any account|on no account|by no means|"
    r"certainly not|wait|hold on|hold hard|avast|stop|(?:do not|don t)(?: do)?(?: (?:it|so|that))?|"
    r"you (?:may|must|shall) not|i think not|i forbid it)"
)
_COURTEOUS = (
    r"(?:but|and|sir|mr \w+|please|if you please|thank you|i am afraid|stay|on second thoughts?)"
)
_PLAIN_NO = re.compile(rf"^(?:{_COURTEOUS} )*{_NO}(?: (?:{_NO}|{_COURTEOUS}))*$")
# ...and a forbidding that names the order, and hangs on nothing
_FORBIDS_THIS = re.compile(
    r"^(?:(?:but|and|aye|no|sir|mr \w+) )*(?:do not|don t|never|i forbid you to|"
    r"you (?:may|must|shall) not|you are not to) (?P<order>.+?)(?: (?:now|yet|please|sir|mr \w+))*$"
)


def is_plain_no(words: str) -> bool:
    return (
        _PLAIN_NO.match(_norm(re.split(r"[.,;:!?]", str(words).strip(), maxsplit=1)[0])) is not None
    )


@_remembered
def forbidden_in(ship: Any, vocab: Any, words: str) -> list[str]:
    """The orders his words forbid outright: "do not tack ship"; not one with a time or a case."""
    found = []
    for clause in re.split(r"[.;:!?]+|,(?!\d)", str(words).lower()):
        said = _FORBIDS_THIS.match(_norm(clause))
        if said is not None and _read(ship, vocab, said["order"]) is not None:
            if _ON_TERMS.search(said["order"]) is None:
                found.append(said["order"])
    return found


@_remembered
def orders_asked(ship: Any, vocab: Any, words: str) -> list[str]:
    """Every order that an asking names, where a yes would not say which: a no is to them all."""
    if not asks_any(words):
        return []
    parts = re.split(r"[.;:!?,]+|\b(?:or|and|then)\b", str(words).lower())
    return list(dict.fromkeys(x for x in (named_in(ship, vocab, p) for p in parts) if x))


# Orders by several names that do one thing to the ship, or are ways of doing it: a no to one is a
# no to all (the officer's reader, 1 January 2027: "may I come to an anchor?", "no", and "let go the
# best bower" went). What is apart is not here: to tack and to wear, a course by one order of the
# helm and by another, to reef and to take in, to clear for action and to beat to quarters
_ONE_BY_ANY_NAME = (
    frozenset({"come to an anchor", "let go the anchor"}),
    frozenset({"weigh", "get under way"}),
    frozenset({"tack ship", "put her about"}),
    frozenset({"wear ship", "wear short round", "box haul"}),
    frozenset({"heave to", "lie a try"}),
    frozenset({"strike the colours", "haul down the colours"}),
    _GUNS | {"engage"},
)
# ...and those where it is one thing only of the same sail or spar
_ONE_OF_THE_SAME = (
    frozenset({"take in", "furl"}),
    frozenset({"set", "sheet home"}),
    frozenset({"cut away", "cut away the mast"}),
)


def _heaves_to(ship: Any, order: Any, text: str) -> bool:
    """The main topsail to the mast is the heaving to of her."""
    return order.verb == "back" and any(p.startswith("main.topsail") for p in _parts(ship, text))


@_remembered
def calls_the_captain(ship: Any, vocab: Any, text: str) -> bool:
    """Whether an order is the calling of the captain, by any of its names."""
    order = _read(ship, vocab, text)
    return order is not None and order.verb == "call the captain"


@_remembered
def is_forbidden(ship: Any, vocab: Any, no: str, text: str) -> bool:
    """Whether an order is the one he said no to, or has to do with a sail or a line of it."""
    told, order = _read(ship, vocab, no), _read(ship, vocab, text)
    if told is None or order is None:
        return f"{_folded(_plain(text))} ".startswith(f"{_folded(_plain(no))} ")
    verbs = {
        "heave to" if _heaves_to(ship, o, t) else o.verb for o, t in ((told, no), (order, text))
    }
    of_one = bool(_gear(ship, text) & _gear(ship, no))
    if order.verb == "make all sail" and told.verb in ("set", "sheet home"):
        return True  # it sets every sail she has, and that one with them
    if len(verbs) == 2 or (len(verbs) == 1 and told.verb != order.verb):
        return any(verbs <= g for g in _ONE_BY_ANY_NAME) or (
            of_one and any(verbs <= g for g in _ONE_OF_THE_SAME)
        )
    if not _same(_on_the_tack_told(order, told), told):
        return False
    return _one_thing(ship, order, told) or of_one


def still_forbidden(ship: Any, vocab: Any, no: str, given: str) -> list[str]:
    """What is left of a no by leave for one order: the whole of it, where the no does not shut that
    order; else the sails of it that he has not given leave for ("do not set the royals", "you may
    set the fore royal": the main and the mizzen, which he had leave to set by it)."""
    if not is_forbidden(ship, vocab, no, given):
        return [no]
    from freesail.evolutions.runner import part_name

    order, hers, his = _read(ship, vocab, no), _gear(ship, no), _gear(ship, given)
    if order is None or order.modifiers or not hers & his:
        return []  # one thing under another name ("heave to"), or so many reefs: no part of it
    left = hers - his
    orders = {f"{order.verb} the {part_name(ship, p)}": p for p in sorted(left)}
    return [x for x, p in orders.items() if _gear(ship, x) == {p}]


@_remembered
def asks_any(words: str) -> bool:
    """Whether a station's words to the captain ask leave for something, be it one order or not."""
    found = [_ASKS_LEAVE.match(_norm(c)) for c in re.split(r"[.;:!?]+|,(?!\d)", words.lower())]
    return any(m is not None and not m["shall"] for m in found)


@_remembered
def the_one_asked(ship: Any, vocab: Any, words: str) -> str:
    """The order that a station's words to the captain ask leave for: an asking (`_ASKS_LEAVE`) with
    the order next after it, no second order, no "no", no wait and no terms; "" otherwise, and so
    for a report, a warning or a question of fact, whatever order it names."""
    words = re.sub(r"^\s*if (?=(?:i|we) )", "whether ", words, flags=re.I)
    words = re.sub(r"\b(your (?:leave|permission)),?( sir)?,", r"\1\2", words, flags=re.I)
    words = re.sub(r"\b((?:may|might|shall) (?:i|we)),? sir,", r"\1", words, flags=re.I)
    if barred(re.sub(r"\bno\.? ?(?=\d)", "number ", words, flags=re.I)):  # "signal No. 16"
        return ""
    read, asked = _reader(ship, vocab), ""
    sentences = [
        [c for c in map(_norm, re.split(r",(?!\d)", x)) if c]
        for x in _SENTENCES.split(words.lower())[::2]
    ]
    clauses = [(c, n) for n, sentence in enumerate(sentences) for c in sentence]
    for i, (clause, n) in enumerate(clauses):
        asks = _ASKS_LEAVE.match(clause)
        if asks is None:
            if _ON_TERMS.search(clause) is not None or _names_an_order(ship, vocab, clause):
                return ""
            continue
        rest = clause[asks.end() :]
        if asks["shall"]:  # "I shall tack ship, with your leave"
            leave = _BY_YOUR_LEAVE.search(rest)
            after = clauses[i + 1][0] if i + 1 < len(clauses) else ""
            if leave is None and _BY_YOUR_LEAVE.search(f" {after}") is None:
                return ""
        run = rest.split()
        found = read(run, [len(run)])
        order, taken = (found[0], found[2]) if found is not None else ("", 0)
        own = _by_its_words(ship, vocab, run, [1, len(run)])
        if own is not None and own[0] == 0 and own[2] > taken:
            order, taken = own[1], own[2]  # "make the signal to chase", and not "make the signal"
        if not taken or (taken == 1 and len(run) > 1):
            return ""
        left = " ".join(run[taken:])
        others = [c for c, m in clauses[i + 1 :] if m == n or asks["alone"]]
        if asked or _ON_TERMS.search(rest) is not None:
            return ""
        if not all(_COURTESY.match(x) or _HIS_REASON.match(x) for x in (left, *others)):
            return ""
        if _HIS_REASON.match(left) and _names_an_order(ship, vocab, left):
            return ""
        asked = order
    return asked


def _names_an_order(ship: Any, vocab: Any, clause: str) -> bool:
    return bool(named_in(ship, vocab, clause))


@_remembered
def named_in(ship: Any, vocab: Any, words: str) -> str:
    """The first order named in a station's question to him ("whether to set the royals"), however
    it is asked; "" for none."""
    read, run = _reader(ship, vocab), _norm(words).split()
    for at in range(len(run)):
        found = read(run[at:], [len(run) - at])
        if found is not None and (found[2] > 1 or at + 1 == len(run)) and read.strict(found[0]):
            return found[0]
    return ""


@_remembered
def hear(
    ship: Any, vocab: Any, stands: list[Leave], ordered: list[int], n: int, words: str
) -> tuple[list[Leave], list[int], Change]:
    """The captain's `n`th word heard: the leaves that stand after it, which of his words held
    orders and are not taken back, and what it changed."""
    was = {x.text: x.less for x in stands}
    said = str(words or "").split()
    words, unread = " ".join(said[:_MOST_WORDS]), len(said) > _MOST_WORDS
    held = False
    for heard in orders_in(ship, vocab, words):
        if heard is None:
            if held:
                stands, held = (
                    [x for x in stands if x.n != n],
                    False,
                )  # "tack ship; no, belay that"
            elif ordered:
                back, ordered = ordered[-1], ordered[:-1]
                stands = [x for x in stands if x.n != back]
            continue
        if heard.of_verb:
            stands = [x for x in stands if x.n == n or x.text.split()[0] != heard.text]
            continue
        held = True
        later = _read(ship, vocab, heard.text)
        kept: list[Leave] = []
        for x in stands:
            i, text, less = x.n, x.text, x.less
            told = _read(ship, vocab, text)
            if told is None or later is None:  # one of them read by its words, and not the grammar
                same = f"{_plain(text)} ".startswith(f"{_plain(heard.text)} ") or (
                    told is None and later is None and _one_signal(ship, text, heard.text)
                )
                if heard.gives or not same:
                    kept.append(x)
                continue
            gone: frozenset[str] = frozenset()
            if not heard.gives and later.verb == "fire" and told.verb in _GUNS:
                continue  # "do not fire", of every way of firing them
            if not heard.gives and _same(later, told):
                if _one_thing(ship, later, told):
                    continue
                gone = _gear(ship, heard.text) & _gear(ship, text)
            elif heard.gives and not heard.timed and i != n:
                gone = _ends(ship, vocab, later, heard.text, told, text)
            out = frozenset(less) | gone
            if gone and (not _parts(ship, text) or _parts(ship, text) <= out):
                continue
            kept.append(x._replace(less=tuple(sorted(out))))
        stands = kept
        if heard.gives:
            stands = [x for x in stands if x.text != heard.text]
            stands.append(Leave(n, heard.text, (), heard.rest))
    if held:
        ordered = [*ordered, n]
    now = {x.text: x.less for x in stands}
    given = tuple(x.text for x in stands if x.n == n)
    ended = tuple(t for t in was if t not in now)
    less = tuple(
        (t, _names(ship, frozenset(now[t]) - frozenset(was[t])))
        for t in was
        if t in now and t not in given and len(now[t]) > len(was[t])
    )
    return stands, ordered, Change(given, ended, less, unread)


def _names(ship: Any, parts: frozenset[str]) -> str:
    from freesail.orders import errors, resolve

    known = [p for p in sorted(parts) if p in getattr(ship, "parts", {})]
    return errors.join_names(["the " + resolve.display_name(ship, p) for p in known], "and")


@_remembered
def leaves(ship: Any, vocab: Any, told: Any) -> list[Leave]:
    """What stands after the captain's words, oldest first."""
    stands: list[Leave] = []
    ordered: list[int] = []
    for n, words in enumerate(told or ()):
        stands, ordered, _ = hear(ship, vocab, stands, ordered, n, words)
    return stands


def names_no_other(ship: Any, vocab: Any, given: Leave, order: Any) -> bool:
    """Whether a leave by name, whose thing the game does not check by a name, is of an order's gear
    or of none: "you may set the royals" is no leave to set the courses, nor the main royal where
    that part is taken out of it since (`Leave.less`)."""
    told = _read(ship, vocab, given.text)
    if told is None or told.verb != order.verb:
        return True
    if told.verb == "send for" and told.object in _SEND_FOR_WHOM:
        return False  # of an older save: "him", and nobody named, was leave for anybody
    asked, of, less = _gear(ship, order.text), _gear(ship, told.text), frozenset(given.less)
    return not asked & less and (not asked or not of or asked <= of)


def without(ship: Any, vocab: Any, stands: list[Leave], verb: str, said: str) -> list[Leave]:
    """What is left when he takes back an order by its name alone ("you may not set"), whatever
    thing it was of, and whatever begins with his words: "you may not let go", of an anchor."""

    def of(x: Leave) -> str | None:
        return (
            x.grant.verb
            if x.grant is not None
            else getattr(_read(ship, vocab, x.text), "verb", None)
        )

    name = f"{_plain(said)} "
    return [x for x in stands if of(x) != verb and not f"{_plain(x.text)} ".startswith(name)]


def is_of(ship: Any, vocab: Any, text: str, orders: Any) -> bool:
    """Whether an order's words are of one of these orders, for a leave given by name."""
    mine = _read(ship, vocab, text)
    others = [_read(ship, vocab, o) for o in orders]
    return mine is not None and any(
        o is not None and _same(mine, o) and _one_thing(ship, mine, o) for o in others
    )


def _one_signal(ship: Any, text: str, told: str) -> bool:
    """Whether two orders make one signal, by its words or by its number (carried fault 520: No. 314
    was refused where "requirement of assistance" was told). What the one told says besides, a ship
    or a bearing, the other says too."""
    from freesail.orders import signals

    a, b = (
        _once(("signal", id(ship), t), lambda t=t: _signal(signals, ship, t)) for t in (text, told)
    )
    if a is None or b is None or a[:2] != b[:2]:
        return False
    # (`words` are what the book made nothing of: "for the Archer")
    return all(a[2].get(k) == v for k, v in b[2].items() if k != "words")


def _signal(signals: Any, ship: Any, text: str) -> Any:
    try:
        return signals.signal_meant(ship, text)
    except Exception:  # noqa: BLE001  (a world with no books, a sail alone)
        return None


def _begins(ship: Any, text: str, order: Any, told_text: str, told: Any, rest: str) -> bool:
    """Whether an order is how the one told begins, or is said on after it in his own words, where
    the grammar takes any words for the name of a place or a thing ("take a bearing of the light
    every glass"; "aim at the masts and rigging")."""
    from freesail.orders.stations import thing_named

    if _gear(ship, told_text):
        return False
    said, asked = f"{told_text} {rest} ", f"{_norm(text)} "
    if order.object and told.object:  # "a course to", of "a course for"
        said, asked = f"{told.object} {rest} ", f"{order.object} "
    said, asked = _folded(said), _folded(asked)
    if not said.startswith(asked):
        return False
    keys = [thing_named(ship, o.verb, o.verb_phrase, o.object or "") for o in (order, told)]
    return None in keys or keys[0][0] == keys[1][0]


# the orders that lay the guns or the boarders on a sail, and may ask in their turn which sail is
# meant, or to which side
_OF_A_SAIL = frozenset({"engage", "lay her aboard"})
_WHERE_SHE_IS = ("quarter", "bearing_deg", "distance_m", "ward", "rank")


def _the_same_sail(ship: Any, order: Any, told: Any, by: str = "") -> bool:
    """Whether an order of the guns or the boarders is the one told, the sail or the side said
    otherwise. "Engage the frigate" is answered by "to which side?", and the officer told it had no
    leave to say (carried fault 587). A side that the captain gave is kept. The sail is the same
    where all that was said of her is said again, with more or with nothing more; or where the
    officer's words have one sail in sight alone, and she is one that the captain's may mean
    (carried fault 662, by the lead's ruling: "the nearer", told "the nearer frigate"; either of the
    two that "her" may mean, told to lay her aboard, and no third)."""
    from freesail.orders import OrderError, gunnery

    if order.verb not in _OF_A_SAIL:
        return False
    try:
        (side, more), (side_told, whom) = (
            gunnery._side_of(str(o.object or "")) for o in (order, told)
        )
    except OrderError:
        return False
    if side_told is not None and side != side_told:
        return False
    if gunnery.names_nobody(more):
        return order.verb == "engage" and bool(told.object) and gunnery.her_is(ship, whom)
    if "our" in _norm(more).split() and "our" not in _norm(whom).split():
        return False  # one of our own is never what "the frigate" left open
    if _said_more_fully(more, whom) and not _a_friend_of_his_choosing(ship, more, whom):
        return True
    return _one_he_may_mean(ship, order.verb, more, whom, by)


def _a_friend_of_his_choosing(ship: Any, more: str, whom: str) -> bool:
    """Whether the officer's words have a friend, and nobody else, where the captain's had not: told
    "engage the brig", with a French brig and a British about, "the British brig" is no more said of
    her but the captain's own choice (the officer's reader: the guns were laid on the friend)."""
    from freesail.combat.guns import battery_of
    from freesail.orders import gunnery
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    lookout = getattr(world, "lookout", None)
    if lookout is None:
        return False
    mark = getattr(battery_of(ship), "target", None)
    if not lookout.only_friends(more, world, mark):
        return False
    return gunnery.names_nobody(whom) or not lookout.only_friends(whom, world, mark)


def _said_more_fully(more: str, whom: str) -> bool:
    """Whether all that was said of a sail stays said: another kind or place is another sail, and
    so may one be that leaves any of them out."""
    from freesail.orders import gunnery
    from freesail.world.lookout import read_sail_words

    his, hers = read_sail_words(more), read_sail_words(whom)
    if his is None or hers is None or gunnery.names_nobody(whom):
        return False
    if any(getattr(hers, k, None) not in (None, getattr(his, k, None)) for k in _WHERE_SHE_IS):
        return False
    kind = frozenset(hers.kind or _norm(whom).removeprefix("the ").split())
    return kind <= frozenset(his.kind) | frozenset(_norm(more).split())


def _one_he_may_mean(ship: Any, verb: str, more: str, whom: str, by: str) -> bool:
    """Whether the officer's words have one sail alone, and she is one that the captain's words may
    mean as the sails lie now; "the nearer" is the nearer of those he was asked of. "Her" is
    asked about for the boarders, and never for the guns, which have a rule of their own for her."""
    from freesail.combat.guns import battery_of
    from freesail.orders import gunnery
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    lookout = getattr(world, "lookout", None)
    if lookout is None or (gunnery.names_nobody(whom) and verb == "engage"):
        return False
    mark = getattr(battery_of(ship), "target", None)
    his = lookout.may_be_meant(more, world, mark, by)
    said = "" if gunnery.names_nobody(whom) else whom
    return len(his) == 1 and his <= lookout.may_be_meant(said, world, mark)


@_remembered
def covers(ship: Any, vocab: Any, stands: Any, text: str, order: Any, by: str = "") -> bool:
    """Whether an order is one that stands by the captain's word: the same order, of the same thing
    or of things each told ("set the royals" of "set the topgallants and royals"), and of none
    taken out of it since. `by` is whose order it is, as `World.submit` has it, where known."""
    if order is None:
        # a signal, a standing order: his own words for it, and as he went on
        said = f"{_folded(_plain(text))} "
        return any(
            said.startswith(f"{_folded(_plain(x[1]))} ")
            and f"{_folded(_plain(f'{x[1]} {x[3]}'))} ".startswith(said)
            or _one_signal(ship, text, x[1])
            for x in stands or ()
            if _read(ship, vocab, x[1]) is None
        )
    asked, told_of = _gear(ship, text), frozenset()
    for _, told_text, less, rest, *_ in stands or ():
        told = _read(ship, vocab, told_text)
        if told is None or not _same(_on_the_tack_told(order, told), told):
            continue
        if asked & frozenset(less):
            continue
        if _one_thing(ship, order, told) or _begins(ship, text, order, told_text, told, rest):
            return True
        if not rest and _the_same_sail(ship, order, told, by):
            return True
        if told.verb == "fire" and not told.object and not rest:
            return True  # "you may fire", and he sends a shot across her bows
        if order.object and told.object:
            told_of |= _gear(ship, told_text) - frozenset(less)
    return bool(asked) and asked <= told_of


def told_covers(ship: Any, told: Any, text: str, order: Any = None, vocab: Any = None) -> bool:
    """Whether his words, oldest first, are leave for an order (decision 63). A point ship has no
    grammar to read them by: his very words, or none."""
    if not hasattr(ship, "parts"):
        said = _norm(text).removeprefix("to ")
        return bool(said) and any(_norm(t).removeprefix("to ") == said for t in told or ())
    return covers(ship, vocab, leaves(ship, vocab, told), text, order)
