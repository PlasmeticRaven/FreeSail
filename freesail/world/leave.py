"""The captain's leave: what his words to a station let it do, and for how long.

An order the captain tells a station to carry out is his word for that thing (decision 63): it
may be given with the deck or without. What stands is worked out once, as he speaks (`hear`),
kept with the station (`AgentState.leaves`), and said in the log and to him there and then; what
the station may do is asked of that and of nothing else (`covers`), so that the two cannot differ
(carried faults 296 and 298).

Four rules, each one a captain could be told in a line:

1. What he says is read for the game's own orders, each whole: "keep her full and by" is one.
2. A word gives leave for the orders in it, but those it forbids ("do not", "I forbid you to"),
   keeps to himself ("I shall tack ship at noon") or holds till he speaks ("not till I come up",
   "when I give the word", "call me before you tack ship").
3. Leave ends when he forbids the thing, takes his word back ("belay that", "as you were"), or
   gives an order that undoes it: by the vocabulary's own pairs (set and take in, heave to and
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
from collections.abc import Iterator
from typing import Any, NamedTuple

__all__ = [
    "Change",
    "Heard",
    "covers",
    "hear",
    "is_of",
    "leaves",
    "orders_in",
    "told_covers",
]


class Heard(NamedTuple):
    """One order in the captain's words: its own words, whether they give leave for it, and whether
    it has its own time or an "if", and so ends nothing given before. `rest`: what he said after it
    in its sentence, for an order the grammar takes a place or a thing's name for as it is said."""

    text: str
    gives: bool
    timed: bool
    rest: str = ""


class Change(NamedTuple):
    """What a word of the captain's did: the orders it gave leave for, those whose leave it ended,
    and those it ended for a part of what they were of, each with that part's words."""

    given: tuple[str, ...]
    ended: tuple[str, ...]
    less: tuple[tuple[str, str], ...] = ()
    unread: bool = False  # it ran on past `_MOST_WORDS`, and the rest was not read for orders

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
        return " ".join(out)


# -- the captain's words ----------------------------------------------------------------

_NO = r"(?:not|never|don t|dont|won t|can t|mustn t|shan t|needn t)"
# Words that forbid what follows them, to the end of their sentence or a "but". "Do not fail to
# tack", "never mind the royals" and "do not wait for me" forbid nothing of the ship's
_FORBID = re.compile(
    rf"\b(?:(?<!why ){_NO}(?! (?:fail|forget|hesitate|mind|wait|call)\b)"
    r"|(?:nobody|no (?:one|man|hands?)) (?:is|are|may|shall|will|must)|forbids"
    r"|by no means|on no account|under no|in no case|no need|no more|nor|neither|forbid|forbidden"
    r"|forbear|refrain)\b"
)
# ...said alone, before what they forbid ("do not, on any account, set the royals")
_FORBID_ALONE = re.compile(
    r"^(?:(?:please|pray|but|mr \w+) )*(?:you (?:are|must|may|will|shall|should|do) )?"
    r"(?:do not|don t|dont|not|never|by no means|on no account|under no \w+|in no case)$"
)
# ...and those that forbid their own clause alone ("cease firing and tack ship")
_IN_PLACE_OF = re.compile(r"\b(?:rather than|instead of|cease|avoid|leave off)\b")
# ...and those that hold an order till the captain says it. Not "steer west till I come up", nor
# "not before eight bells", which is the officer's own to judge
_NOT_THIS = re.compile(r"(?i)\b((?:do not|don['\u2019]?t|never|by no means|on no account))\s*:\s*")
_WAITS = re.compile(r"\b(?:before you|(?<!not )(?<!don t )wait(?: to| till i| until i))\b")
_HIS_WORD = (
    r"when i (?:say|give|tell|order)|not (?:before|till|until) i"
    r"|(?:on|at) my (?:order|word|command|signal|mark)"
)
_AT_HIS_WORD = re.compile(rf"\b(?:{_HIS_WORD})\b")
_HOLDS_THE_LAST = re.compile(rf"^(?:(?:but|and|only) )*(?:{_HIS_WORD})\b")
_HOLDS_THE_REST = re.compile(r"^when i (?:say|give|tell|order)\b|\bwait (?:till|until) i\b")
# Those that keep a thing to the captain himself, until he says "you" or "we"
_HIMSELF = re.compile(
    r"\bi (?:shall|will|ll|am going to|mean to|intend to|must|may|have|had|was|did|would|could"
    r"|m going to)\b"
)
_THEM = re.compile(r"\b(?:you|we)\b")
_TURNS = re.compile(r"^(?:but|only|instead)\b")
_PARTS = re.compile(r"(,|\band then\b|\bthen\b|\band\b|(?=\bbut\b))")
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
    r"|not (?:before|till|until))\b.*$"
)
# What stands before an order in a clause. A captain may say anything first ("very well", "you had
# better", "smartly"), so that an order that names its thing begins after any word but one that
# makes it no order: "the set of the tide", "we have set the royals", "she set the royals"
_NO_ORDER_AFTER = re.compile(
    r"\b(?:the|a|an|her|his|its|our|their|my|your|this|that|these|those|of|with|for|in|on|by|from"
    r"|at|under|over|into|upon|about|is|are|was|were|be|been|being|am|has|have|had|having|does|did"
    r"|she|he|it|they|him|(?<!let )them|who|which|what)$"
)
# ...and a single word ("trim", "fire", "tack") only after nothing, or words he asks with
_LEADS = re.compile(
    r"(?:^|\b(?:to|please|pray|kindly|just|now|also|may|can|will|shall|should|must|we|you|i|ll|d"
    r"|account|means|case|circumstances|yes|aye|no|not|never|than|but|only|instead|hands|men|lads"
    r"|mr \w+|sir|once|go|first|best|immediately|presently|t|bells|noon|sunset|dawn|do|us|s|so"
    r"|well|ok|okay|right|better|smartly|lively|quickly|ready|then|good|certainly|indeed))$"
)
# ...and what says it of another: "she'll steer easier", "the helmsman will bear off"
_ANOTHERS = re.compile(
    r"\b(?!(?:you|we|i|hands|watch|people|men|officer|divisions?|battery|guns|marines)\b)"
    r"(?<!\bmr )\w+ (?:ll|will|may|can|must|should|shall)$"
)
# What is asked about, doubted or told of, and not asked for: "did you tack ship?", "I doubt we
# shall set the royals", "the Lynx has made ready to tack ship". A suggestion ("perhaps", "we
# might") is a captain's way of asking
_A_QUESTION = re.compile(
    r"^(?:(?:and|but|well|so|now|mr \w+) )*(?:did|have|has|had|do|does|should|shall|must|are|is"
    r"|was|were|why(?! not)|who|what|when|how|where|which"
    r"|(?:can|could|may|will|would) (?:we|i|she|he|they|it))\b"
)
_TOLD_OF = re.compile(
    r"\b(?:doubt|wonder|whether|why(?! not)|who|hardly|no order"
    r"|i had thought|i have a mind|told (?:me|us)|would have (?:me|us)|the other watch"
    r"|the (?:day|night|last time|first time) (?:we|i|you|she)"
    r"|(?:if|had) (?:we|i|you|she|they|he)(?! (?:please|like|will|can|could|would))"
    r"|(?:too \w+|how|how long|when|failed|took .*|(?:was|were) \w+|order|signal|to me"
    r"|an? (?:poor|bad|ill) \w+|in no \w+) to)\b"
    r"|^(?:they|he|she"
    r"|the (?!(?:hands|people|watch|men|crew|guns|other|larboard|starboard)\b)\w+)"
    r"\b.*(?<!enough) to$"
)
_YOU_MAY = re.compile(r"\b(?:you|we) (?:may|can|will|shall|must|should|are to|ll) ")
_RUN_ON = 40  # words with no stop among them are read so many at a time
_MOST_WORDS = 600  # ...and of one word of his no more than these; the line says so
_ORDER_WORDS = 14  # the longest order looked for, in words (the grammar's longest told is shorter)
NOT_THE_SHIPS = ("query", "free", "needs", "glass", "station", "book", "standing", "driver")


# Where a sentence ends; not at the point of "280.5", "St. Anthony Head" or "No. 8"
_SENTENCES = re.compile(r"((?:(?<!\bst)(?<!\bno)\.(?!\d)|[;:!?])+)")


# The apostrophe of "don't" and "she'll" parts two words; that of "stuns'ls" and "fo'c'sle" does not
_APOSTROPHE = re.compile(r"'(?=(?:t|ll|ve|re|d|s|m|clock)\b)|(?<!\w)'|'(?!\w)")


def _norm(text: str) -> str:
    said = str(text or "").lower().replace("\u2019", "'")
    said = _APOSTROPHE.sub(" ", re.sub(r"(?<!\d)[.,]|[.,](?!\d)|[;:!?\"]+", " ", said))
    return " ".join(said.split())


class _Clause(NamedTuple):
    words: str
    struck: bool  # what stands about it in its sentence forbids it, holds it or keeps it to him
    joint: str  # the word or comma before it


def _clauses(sentence: str) -> list[_Clause]:
    """A sentence in clauses. "And" and "then" carry on what forbids; a comma begins afresh ("do not
    wait for me, tack ship"), but after a bare "do not" and in a list with an "or"."""
    out: list[_Clause] = []
    listed = re.search(r",\s*(?:or|nor)\b", sentence) is not None
    forbidden = himself = held = alone = False
    joint = ""
    for part in _PARTS.split(sentence):
        c = _norm(part or "")
        if not c or c in ("and", "then", "and then"):
            joint = str(part or "").strip() or joint
            continue
        if _TURNS.match(c):
            forbidden = himself = alone = False
        elif joint == "," and not listed and not alone:
            forbidden = himself = False
        elif _THEM.search(c):
            himself = False
        if _HOLDS_THE_LAST.match(c) and out:
            out[-1] = out[-1]._replace(struck=True)  # "tack ship, but not till I give the word"
        run = c.split()
        for at in range(0, len(run), _RUN_ON):
            piece = " ".join(run[at : at + _RUN_ON])
            out.append(_Clause(piece, forbidden or himself or held, joint if at == 0 else ""))
        alone = _FORBID_ALONE.match(c) is not None or (alone and joint == ",")
        forbidden = forbidden or _FORBID.search(c) is not None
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
        for text in dict.fromkeys((_AFTER.sub("", whole).strip(), whole)):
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
        order, more = parse(text), parse(f"{text} xyzzy")
        return more is None or bool(order.object) and more.object == order.object

    read.strict = strict  # type: ignore[attr-defined]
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
            return Heard(text, _he_asks(head), False, said[len(text) :].strip())
    said = _norm(words).split()
    for at in range(min(len(said), 7)):
        head, text = " ".join(said[:at]), " ".join(said[at:])
        if _BEFORE_A_SENTENCE.match(head) and (
            standing.recognises(text) or books.recognises(text) or text.startswith("aboard the ")
        ):
            return Heard(text, _he_asks(head), False)
    return None


def _by_its_words(ship: Any, vocab: Any, run: list[str], ends: list[int]) -> Any:
    """A signal, or stores asked for, in a clause: (where it begins, its words, how many)."""
    from freesail.orders import _stores_order, signals

    for at in range(ends[0]):
        before = " ".join(run[:at])
        if before and (_NO_ORDER_AFTER.search(before) or not _LEADS.search(before)):
            continue
        for end in ends:
            whole = " ".join(run[at:end])
            text = _AFTER.sub("", whole).strip() or whole
            if text.endswith((" for", "signal to", " that")) and end != ends[-1]:
                continue  # and what it says, in the next: 'the signal for "show your colours"'
            if signals.recognises(text, ship) or _stores_order(text) is not None:
                if _read(ship, vocab, text) is None:
                    return at, text, len(text.split())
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
    words = re.sub(r"[\"\u201c\u201d]", ", ", str(words or ""))
    words = _NOT_THIS.sub(r"\1 ", words)
    said = [*_SENTENCES.split(words.lower().replace("\u2019", "'")), ""]
    for sentence, end in zip(said[::2], said[1::2], strict=True):
        clauses = _clauses(sentence)
        question = "?" in end and _A_QUESTION.match(_norm(sentence)) is not None

        def told_of(head: str, question: bool = question) -> bool:
            # neither leave nor the end of any: "have you set the royals?"
            return (question or _TOLD_OF.search(head) is not None) and not _FORBID.search(head)

        k, last = 0, None  # `last`: the order of the clause before, for "... and the royals"
        while k < len(clauses):
            c = clauses[k]
            back = _TAKEN_BACK.search(c.words)
            if back is not None and not _gear(ship, f"belay the{c.words[back.end() :]}"):
                head, rest = c.words[: back.start()].strip(), c.words[back.end() :].strip()
                late = _NOT_YET.search(f"{head} {rest}")
                if not (c.struck or late or told_of(head)) and _he_asks(head):
                    out.append(None)
                    n_rest = rest.split()
                    said = read(n_rest, [len(n_rest)])  # "belay that tack ship", and no comma
                    if said is not None and said[2] > 1 and read.strict(said[0]):
                        out += orders_in(ship, vocab, rest)
                k, last = k + 1, None
                continue
            # the clause, and those after it: an order's own words may hold an "and" or a comma
            run, ends = list(c.words.split()), [len(c.words.split())]
            for n in clauses[k + 1 :]:
                if len(run) > ends[0] + _RUN_ON:
                    break
                run += [*([n.joint] if n.joint not in ("", ",") else []), *n.words.split()]
                ends.append(len(run))
            took, own = _order_at(run, ends, read), _by_its_words(ship, vocab, run, ends)
            if own is not None and (took is None or own[0] <= took[0]):
                at, text, n = own
                used = next((i + 1 for i, e in enumerate(ends) if at + n <= e), len(ends))
                after = _norm(words).partition(text)[2].strip()
                head = " ".join(run[:at])
                if told_of(head):
                    k, last = k + used, None
                    continue
                late = _NOT_YET.search(f"{head} {' '.join(run[at + n : ends[used - 1]])}")
                gives = not c.struck and _he_asks(head)
                out.append(Heard(text, gives, late is not None, after))
                k, last = k + used, None
                continue
            if took is None:
                if last is not None and c.joint:
                    text, before = _of_it(last[1], c.words), last[0]
                    again = read(text.split(), [len(text.split())])
                    if again is not None and _said_all(again[0], text) and read.strict(again[0]):
                        # "clew up the foresail and the topgallants"
                        out.append(Heard(again[0], before.gives, before.timed))
                k += 1
                continue
            at, text, order, n = took
            used = next((i + 1 for i, e in enumerate(ends) if at + n <= e), len(ends))
            head, rest = " ".join(run[:at]), " ".join(run[at + n : ends[used - 1]])
            if told_of(head):
                k, last = k + used, None
                continue
            asks = not c.struck and _he_asks(head)
            if order.verb == "belay that" and not _gear(ship, text):
                # his word taken back in the grammar's other words ("avast there"), and never an
                # order of the ship's to have leave for
                if asks and not _NOT_YET.search(f"{head} {rest}"):
                    if not _gear(ship, f"belay the {rest}"):
                        out.append(None)
                k, last = k + used, None
                continue
            around = f"{head} {rest} {clauses[k - 1].words if k and c.joint == ',' else ''}"
            heard = Heard(
                text,
                asks and not _AT_HIS_WORD.search(rest),
                _NOT_YET.search(around) is not None or _AT_HIS_WORD.search(rest) is not None,
                " ".join(run[at + n :]),
            )
            out.append(heard)
            halves = text.split(" and ")
            if len(halves) > 1 and all(h in vocab.phrase_to_verb for h in halves):
                # two orders the grammar has as one: "up anchor and make sail"
                out += [Heard(h, heard.gives, heard.timed) for h in halves]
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
            then = _YOU_MAY.search(rest)
            if then is not None:  # "once steady you may run in the guns"
                out += orders_in(ship, vocab, rest[then.start() :])
    return out


def _plain(text: str) -> str:
    return _ARTICLES.sub("", f"{_norm(text)} ").strip()


def _he_asks(head: str) -> bool:
    """Whether what stands before an order in its clause leaves it one he asks for: not forbidden,
    nor held till he speaks, nor kept to himself."""
    his = _HIMSELF.search(head) and not _THEM.search(head)
    return not (his or any(no.search(head) for no in (_FORBID, _IN_PLACE_OF, _WAITS)))


def _said_all(read: str, text: str) -> bool:
    """Whether what was read is all of the words, but for a time or a "please" after them."""
    return read in (text, _AFTER.sub("", text).strip())


def _of_it(order: Any, words: str) -> str:
    """The same done to another thing: "clew up the foresail and the topgallants"."""
    return f"{order.verb_phrase.removesuffix(' the')} the {_bare(words)}"


def _bare(words: str) -> str:
    return words.removeprefix("the ")


def _order_at(run: list[str], ends: list[int], read: Any) -> tuple[int, str, Any, int] | None:
    """The first order that begins in a clause's own words, after nothing or words he asks with."""
    for at in range(ends[0]):
        before = " ".join(run[:at])
        if _NO_ORDER_AFTER.search(before) or _ANOTHERS.search(before):
            continue
        found = read(run[at:], [e - at for e in ends])
        if found is None:
            continue
        # after a word that is none of those he asks with, an order that names a thing the grammar
        # knows: "smartly there set the royals", and not "a bit of sound reasoning"
        known = found[2] > 1 and read.strict(found[0]) and not found[0].startswith(("the ", "a "))
        if _LEADS.search(before) or known:
            return at, *found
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

    if (a.object or "") != (b.object or ""):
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
        held = True
        later = _read(ship, vocab, heard.text)
        kept: list[Leave] = []
        for x in stands:
            i, text, less = x.n, x.text, x.less
            told = _read(ship, vocab, text)
            if told is None or later is None:  # one of them read by its words, and not the grammar
                if heard.gives or not f"{_plain(text)} ".startswith(f"{_plain(heard.text)} "):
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


def names_no_other(ship: Any, vocab: Any, grant: Any, order: Any) -> bool:
    """Whether a grant whose thing the game does not check by a name is of an order's gear, or of
    none: "you may set the royals" is no leave to set the courses."""
    told = _read(ship, vocab, f"{grant.verb} {grant.words}")
    if told is None or told.verb != order.verb:
        return True
    asked, given = _gear(ship, order.text), _gear(ship, told.text)
    return not asked or not given or asked <= given


def without(ship: Any, vocab: Any, stands: list[Leave], verb: str) -> list[Leave]:
    """What is left when he takes back an order by its name alone ("you may not set"), whatever
    thing it was of."""

    def of(x: Leave) -> str | None:
        return (
            x.grant.verb
            if x.grant is not None
            else getattr(_read(ship, vocab, x.text), "verb", None)
        )

    return [x for x in stands if of(x) != verb]


def is_of(ship: Any, vocab: Any, text: str, orders: Any) -> bool:
    """Whether an order's words are of one of these orders, for a leave given by name."""
    mine = _read(ship, vocab, text)
    others = [_read(ship, vocab, o) for o in orders]
    return mine is not None and any(
        o is not None and _same(mine, o) and _one_thing(ship, mine, o) for o in others
    )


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
    if not said.startswith(asked):
        return False
    keys = [thing_named(ship, o.verb, o.verb_phrase, o.object or "") for o in (order, told)]
    return None in keys or keys[0][0] == keys[1][0]


@_remembered
def covers(ship: Any, vocab: Any, stands: Any, text: str, order: Any) -> bool:
    """Whether an order is one that stands by the captain's word: the same order, of the same thing
    or of things each told ("set the royals" of "set the topgallants and royals"), and of none
    taken out of it since."""
    if order is None:
        # a signal, a standing order: his own words for it, and as he went on
        said = f"{_plain(text)} "
        return any(
            said.startswith(f"{_plain(x[1])} ") and f"{_plain(f'{x[1]} {x[3]}')} ".startswith(said)
            for x in stands or ()
            if _read(ship, vocab, x[1]) is None
        )
    asked, told_of = _gear(ship, text), frozenset()
    for _, told_text, less, rest, _ in stands or ():
        told = _read(ship, vocab, told_text)
        if told is None or not _same(_on_the_tack_told(order, told), told):
            continue
        if asked & frozenset(less):
            continue
        if _one_thing(ship, order, told) or _begins(ship, text, order, told_text, told, rest):
            return True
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
