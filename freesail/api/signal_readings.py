"""The colours', the signals', the private signal's and the lights' readings and events
(spec M7 §1 to §5; package 71), registered in the readings registry from this module,
which `readings` imports at its end after the action's.

    the colours         the ship's own: 'British colours, the red ensign' (shown), 'false:
                        French colours', 'none', 'struck', 'the ensign union down'
    the signals         the hoists flying and the signals read this glass, with their
                        meanings where the book is ours, and who answered
    the private signal  this month's challenge and reply (or 'none aboard'), and the last
                        exchange's verdict
    the lights          what she shows by night: 'none', 'a stern lantern', 'the top lights'
    the flags           what flies where (package 98, step 7): the ensign, the pendant, the
                        jack, the broad pendant, a second ensign, from the locker's `flies`,
                        and then the signal hoist if one is up

The events, for `at` and a stand-by: `her colours change`, `she hoists her colours`, `she
hauls down her colours` (`colours.changed` seen on another ship), `our colours changed`, `a
signal made` (`signal.made`), `a signal seen`, `a signal read`, `a signal answered`, `the
private signal made` (to us), `the private signal answered`, `the private signal right`,
`the private signal wrong` (`signal.private_judged`), `hailed` (a hail to this ship,
`hail.heard`), `a hail` (any hail: made from this ship, heard on her deck, or heard across the
water between two others; for an `at`, a hail to her, as `hailed` is),
`a hail answered` (`hail.answered`), `a light seen` (the lookout's sighting of a light), `a gun
heard` (a fog signal read). A stand-by that speaks of a hail in any
other words is read by `hail_meant` (carried fault 346).
"""

from __future__ import annotations

import re
from typing import Any

from freesail.api import readings as R

__all__ = ["any_hail", "hail_armed", "hail_meant", "own_hail", "register"]


# Any hail, made or heard: the event's words and its log lines. "a sail spoken" is the same thing
# (it waited for a kind that nothing writes).
ANY_HAIL = "a hail"
_ANY_HAIL_KINDS = {"kind": "hail.heard", "also": ("hail.made", "sail.spoke")}

# A stand-by for a hail is one of a few **whole sayings**, and any other words that have a hail in
# them are refused with the list of events: a word more may turn a saying round ("a hail missed",
# "too distant to hail"), and there is no end to such words. A saying is made of who hails or is
# hailed, the hail, to whom, and what is done with it, each of known words. **One word alone is
# free:** straight after `the` or `a`, where it names a ship ("the Nancy"), and nothing of
# hers may stand between it and the hail but what is written here: after a kind of ship ("the
# enemy ...", "the brig's ...") only a ship or a person of her, or "the enemy never hails us" is a
# ship named Never (the play's reader's must, nudge 593).
_KIND = (
    r"(?:other|strange|merchant|enemy|british|french|spanish|dutch|danish|portuguese|american|"
    r"revenue|[a-z]+'s)"
)
_ONE = (
    r"(?:ship|sail|vessel|stranger|boat|launch|gig|tender|prize|consort|chase|flagship|cruiser|"
    r"privateer|merchantman|man of war|ship of the line|frigate|corvette|sloop|brig|brig-sloop|"
    r"schooner|cutter|lugger|ketch|xebec|snow|barque|packet|smack|"
    r"captain|officer|master|mate|lookout|commodore|admiral|other)"
)
_NAMED = r"(?![a-z]*[^e]ed\b)[a-z-]+"  # no ship is named by what was done: "the missed hails"
_WHO = (
    r"(?:she|he|we|they|i|somebody|someone|anybody|anyone|another|"
    rf"(?:any|another|one|some|this|that|our|my|her|his) (?:{_KIND} )?{_ONE}|"
    rf"(?:a|an|the) (?:{_KIND} {_ONE}|man of war|{_NAMED})(?: of (?:the|a) {_NAMED})?)"
)
_TO_US = r"(?:us|me|our ship|this ship)"
_WHOM = rf"(?:{_TO_US}|her|him|them|{_WHO})"
_A_HAIL = (
    r"(?:(?:a|an|any|another|the|one|some|our|my|her|his|(?:a|the|our) [a-z]+'s) )?"
    r"(?:(?:next|first|new) )?(?:hails?|hailing)"
)
# What one ship does and what several do: "the enemy hail" is neither, nor the end of a saying
_HAILS = r"(?:hails|hailed|is hailing|has hailed)"
_WE_HAIL = r"(?:we|they|i) (?:hail|(?:are|am) hailing|have hailed)"
_DISTANCE = r"(?:hail|hailing distance|hailing range)"
_COMES = r"(?:'s| is| are| comes?| gets?| draws?| closes?| lies| passes)?"
_HAIL_MEANT = tuple(
    (re.compile("|".join(rf"(?:{saying})" for saying in sayings)), event)
    for sayings, event in (
        (
            (
                rf"(?:the|a) pilot(?:'s (?:boat|cutter))? {_HAILS}(?: {_WHOM})?",
                r"(?:(?:the|a) )?pilot(?:'s)? hail",
                r"(?:a|the) hail (?:from|by|of) (?:the|a) pilot",
            ),
            "the pilot's hail",
        ),
        (
            (
                rf"the (?:masthead|lookout) {_HAILS}(?: the deck| {_TO_US})?",
                r"(?:the )?(?:masthead|lookout)(?:'s)? hail",
                r"(?:a|the) hail (?:from|by|of) the (?:masthead|lookout)",
            ),
            "a hail from the masthead",
        ),
        (
            (
                rf"(?:{_WHO}{_COMES} )?(?:within|inside|near|in|into|at|to) (?:easy )?{_DISTANCE}"
                rf"(?: of {_WHOM})?",
                rf"{_WHO} (?:nears|reaches) {_DISTANCE}",
                r"hailing (?:distance|range)",
                rf"(?:{_WHO}{_COMES} )?(?:close|near) enough "
                rf"(?:to hail(?: {_WHOM})?|to be hailed|for a hail)",
                rf"{_WHO} can (?:be hailed|hail(?: {_WHOM})?)",
            ),
            "a sail within hail",
        ),
        (
            (
                rf"{_A_HAIL} (?:(?:is|has been) )?answered(?: by {_WHO})?",
                rf"(?:an|any|the|her|his) (?:answer|reply) to {_A_HAIL}",
                rf"{_WHO} (?:answers?|repl(?:y|ies) to) {_A_HAIL}",
            ),
            "a hail answered",
        ),
        (
            (
                r"hailed",
                rf"(?:we are|{_TO_US} (?:is|are)|i am) hailed(?: by {_WHO})?",
                rf"(?:{_WHO} {_HAILS}|{_WE_HAIL}) {_TO_US}",
                rf"{_A_HAIL} to {_TO_US}",
            ),
            "hailed",
        ),
        (
            (
                rf"(?:there is |{_WHO} (?:hears?|makes?|gives?) )?{_A_HAIL}"
                r"(?: (?:is |has been )?(?:made|given|heard|received)| comes)?"
                rf"(?: (?:from|by|to|of) {_WHOM}| between (?:(?:two )?other |two )?(?:ships|sail)"
                r"| by (?:the )?trumpet| across the water)*",
                rf"(?:{_WHO} {_HAILS}|{_WE_HAIL})(?: {_WHOM})?",
                rf"(?:{_WHO} )?(?:is|are|has been) hailed(?: by {_WHO})?",
                rf"(?:{_WHO} )?(?:(?:is|has been) )?spoken(?: by {_WHO})?",
            ),
            ANY_HAIL,
        ),
    )
)


def hail_meant(words: str, above: bool) -> str | None:
    """The event a stand-by means by words that speak of a hail ('a ship hails', 'we are hailed',
    'when the captain hails a ship', 'near enough to hail'), or None: for words that speak of
    none, and for any that are not the whole of one of the sayings (`_HAIL_MEANT`), which are
    refused rather than taken for less than they say, or for the opposite. `above` is the
    director's, bound to no ship: to it 'hailed' is any hail too, for it is never hailed itself
    (carried fault 346: told that it stood by for a hail, it listened for one made to the
    player's ship alone, and slept through the captain's own)."""
    said = " ".join(str(words).lower().replace("\u2019", "'").split())
    said = said.replace("officer of the watch", "officer")
    if not re.search(r"\bhail|\bspoken\b", said):
        return None
    said = re.sub(r"^(?:when|whenever|once|as soon as) ", "", said)
    # as it stands first ("at hail" is a sail within hail), and then without its `at` ("at a hail")
    for words in (said, re.sub(r"^(?:on|at) ", "", said)):
        for sayings, event in _HAIL_MEANT:
            if sayings.fullmatch(words):
                return ANY_HAIL if above and event == "hailed" else event
    return None


def any_hail(event: str | None) -> bool:
    """Whether an event a stand-by waits for is any hail, made or heard."""
    spec = R.EVENTS.get(event or "")
    return spec is not None and "hail.made" in (spec.kind, *spec.also)


def own_hail(e: Any, lines: Any, actor: str) -> bool:
    """Whether a hail made is the actor's own order: the hail's line is the game's, and his
    order's line after it at the same tick says it again. A station's own hail does not end its
    own stand-by for a hail."""
    if e.kind != "hail.made":
        return False
    data = e.data or {}
    return any(
        x.actor == actor
        and x.tick == e.tick
        and x.kind in ("hail.made", "hail.answered")
        and (x.data or {}).get("id") == data.get("id")
        and (x.data or {}).get("words") == data.get("words")
        for x in lines
    )


def hail_armed(events: Any, above: bool) -> str:
    """What a stand-by for a hail listens for, for the answer to it; "" where it names none."""
    if any(any_hail(e) for e in events):
        if above:
            return " (any hail, by any ship to any other)"
        return " (any hail: made from this ship, or heard on her deck)"
    return " (a hail to this ship)" if "hailed" in events else ""


def _locker(world: Any) -> Any:
    ship = getattr(world, "ship", None)
    if ship is None or not hasattr(ship, "extra"):
        return None
    from freesail.world.signals import player_locker

    return player_locker(world)


def _colours(world: Any, _: str | None) -> dict[str, Any] | None:
    locker = _locker(world)
    if locker is None:
        return None
    c = locker.colours
    struck = bool((getattr(world.ship, "extra", None) or {}).get("struck")) or c.state == "struck"
    nations = getattr(world, "nations", None)
    if struck:
        words = "struck"
    elif c.state == "none":
        words = "none"
    elif c.state == "false":
        words = f"false: {c.words(nations)}"
    elif c.state == "distress":
        words = c.words(nations)
    else:
        words = c.words(nations)
    return {
        "words": words,
        "state": "struck" if struck else c.state,
        "nation": c.nation,
        "struck": struck,
        "false": c.state == "false",
    }


def _signals(world: Any, _: str | None) -> dict[str, Any] | None:
    locker = _locker(world)
    if locker is None:
        return None
    tick = int(world.clock.tick)
    flying = locker.flying_now(tick)
    bits: list[str] = []
    for h in flying:
        said = h.words()
        if h.answered_by:
            said += f" (answered by {', '.join(sorted(h.answered_by))})"
        bits.append(f"flying: {said}")
    recent = [e for e in locker.log if tick - int(e["tick"]) <= 1800]
    for e in recent[-6:]:
        bits.append(str(e["words"]).rstrip("."))
    return {
        "words": "; ".join(bits) if bits else "none",
        "flying": [h.to_dict() for h in flying],
        "read": [
            {"tick": e["tick"], "by": e["by"], "kind": e["kind"]}
            # what a signal not read means is the record's, and not the deck's (588)
            | ({"meaning": e["meaning"]} if e["kind"] != "signal.seen" else {})
            for e in recent
        ],
    }


def _flags(world: Any, _: str | None) -> dict[str, Any] | None:
    """What flies where (package 98, step 7; the owner's further note of 2026-11-09, where
    `the flags` read the signal hoists alone and said none with three flags flying): each
    flag the locker's `flies` lists, its words and its place, then the hoist flying."""
    locker = _locker(world)
    if locker is None:
        return None
    from freesail.world.flags import refresh_world

    listed = getattr(locker, "flies", None)
    if listed is None:
        listed = refresh_world(world) or []
    flown = [f"{f['words']} at the {f['place']}" for f in listed or []]
    tick = int(world.clock.tick)
    hoists = [h.words() for h in locker.flying_now(tick)]
    words = "; ".join(flown) if flown else "none (her colours are down)"
    if hoists:
        words += "; the signal flying: " + "; ".join(hoists)
    if getattr(locker, "dressed", False):
        words += "; the ship dressed"  # package 102 (step 4)
    return {
        "words": words,
        "flying": [{"name": f["name"], "place": f["place"]} for f in listed or []],
        "hoists": hoists,
    }


def _private(world: Any, _: str | None) -> dict[str, Any] | None:
    locker = _locker(world)
    if locker is None:
        return None
    from freesail.world.signals import table_of

    table = table_of(world)
    if table is None:
        return {"words": "none aboard", "aboard": False, "lines": []}
    verdicts = {k: v.get("verdict") for k, v in locker.challenges.items() if v.get("verdict")}
    words = f"by day, {table.day_challenge}; the reply, {table.day_reply}"
    if verdicts:
        last = list(verdicts.items())[-1]
        words += f"; the last challenged ({last[0]}) answered {last[1]}"
    return {"words": words, "aboard": True, "lines": table.lines(), "verdicts": verdicts}


def _lights(world: Any, _: str | None) -> dict[str, Any] | None:
    locker = _locker(world)
    if locker is None:
        return None
    lights = locker.lights or "none"
    words = {
        "none": "none",
        "stern lantern": "a stern lantern",
        "top lights": "the top lights",
    }.get(lights, lights)
    return {"words": words, "lights": lights}


def register() -> None:
    R.REGISTRY.add(
        R.Reading(
            "colours",
            ("the colours", "our colours", "the ensign"),
            "state",
            "",
            _colours,
            description="the ship's own colours: shown and whose, false (another nation's), "
            "none, struck, or the ensign union down",
            where=("deck", "aloft"),
        )
    )
    R.REGISTRY.add(
        R.Reading(
            "signals",
            ("the signals", "the signal"),
            "state",
            "",
            _signals,
            description="the hoists flying and the signals seen and read this glass, with "
            "their meanings where the book is ours; 'none'",
            where=("deck", "aloft"),
        )
    )
    R.REGISTRY.add(
        R.Reading(
            "flags",
            ("the flags", "what flies", "the flags flying", "the pendants", "the jack"),
            "state",
            "",
            _flags,
            description="what flies where: the ensign, the pendant, the jack, the broad "
            "pendant, a second ensign, each at its place, then the signal hoist if one is up",
            where=("deck", "aloft"),
        )
    )
    R.REGISTRY.add(
        R.Reading(
            "private_signal",
            ("the private signal", "the private signals", "the recognition signal"),
            "state",
            "",
            _private,
            description="this month's private signal, the challenge and the reply by day, and "
            "the last stranger's answer; 'none aboard' in a ship that carries no table",
            where=("deck", "cabin"),
            where_words="the private signals are in the cabin, and the deck sees what is shown",
        )
    )
    R.REGISTRY.add(
        R.Reading(
            "lights",
            ("the lights", "our lights", "the lanterns"),
            "state",
            "",
            _lights,
            description="the lights she shows by night: none, a stern lantern, the top lights",
            where=("deck", "aloft"),
        )
    )
    ev = R.EventSpec
    for spec in (
        ev("her colours change", "colours.changed", lambda d: not d.get("own")),
        ev(
            "she hoists her colours",
            "colours.changed",
            lambda d: not d.get("own") and d.get("state") in ("shown", "false"),
        ),
        ev(
            "she hauls down her colours",
            "colours.changed",
            lambda d: not d.get("own") and d.get("state") == "none",
        ),
        ev("our colours changed", "colours.changed", lambda d: bool(d.get("own"))),
        ev("a signal made", "signal.made"),
        ev("a signal seen", "signal.seen"),
        ev("a signal read", "signal.read"),
        ev("a signal answered", "signal.answered"),
        ev("the private signal made", "signal.private"),
        # package 136 (the lead's item 5): a challenge made to us, our reply due
        ev("the private signal made to us", "signal.private_due"),
        ev("challenged", "signal.private_due"),
        ev("the private signal answered", "signal.private_judged"),
        ev(
            "the private signal right",
            "signal.private_judged",
            lambda d: d.get("verdict") == "right",
        ),
        ev(
            "the private signal wrong",
            "signal.private_judged",
            lambda d: d.get("verdict") in ("wrong", "none"),
        ),
        ev("hailed", "hail.heard"),
        ev(ANY_HAIL, **_ANY_HAIL_KINDS),
        ev("a hail answered", "hail.answered"),
        ev("a light seen", "lookout.sighting", lambda d: d.get("seen_as") == "light"),
        ev("a gun heard", "signal.read", lambda d: (d.get("hoist") or {}).get("book") == "fog"),
        ev("a sail spoken", **_ANY_HAIL_KINDS),
    ):
        R.EVENTS[spec.words] = spec
