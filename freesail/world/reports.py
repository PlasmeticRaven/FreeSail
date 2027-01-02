"""What a person below is told, and who commands when the captain cannot (package 65,
step 3; the design's §7; decision 63).

**The rules' officer of the watch reports to the captain below.** By the Regulations of
1806 (the Lieutenant, art. IV: "He is to inform the Captain of all strange sails that are
seen ... all shifts of wind, and, in general, of all circumstances which may ... prevent the
Ship's continuing on the course directed") and Luce 1884 ch. XXIII (the officer of the deck
sends for the captain when a sail is sighted at night, the wind shifts or the ship is in
danger). When the captain is in the hull, awake and not on the open deck or aloft, and no
model or player holds a station of the officer of the watch's kind (they have the duty
themselves: the brief says it), each line of a **reportable kind** makes a report a minute
later, the messenger's minute (`people.PASS_THE_WORD_S`): `report.made`, notable, "Mr
Pearce sent down to the captain, in the cabin: a sail sighted, two points on the larboard
bow.", its reach the captain's (`knowledge.REACH`: `person`). A line of `readings.
DANGER_LINES`, an urgent line of the deck's business, and by night every reportable line,
makes a **call** instead, at once: `report.called`, notable, "Mr Pearce sends for the
captain: land close ahead.", which reaches him wherever he is aboard and wakes him asleep
(`wakes`). The captain on deck gets no report (he sees it); ashore or in the boat none.

**The boat's report ashore.** When a ship's boat manned as a hull (82) comes to the quay of
a port where a person of her company is ashore, the coxswain reports her state: `report.boat`,
notable, in the ship's log, reaching the quay of that port (`port`).

**The command devolves (decision 63).** `you have the deck` with the captain aboard and able
is the watch, as built. When the captain is unavailable, by choice (ashore, in the boat,
aboard another ship) or by force (wounded below, sick below, a captive), the command devolves
on the senior officer, preferring a held station (a model's or the player's) over the rules'
persons: `ship.command_devolved`, notable, "The command devolves on Mr Pearce, the captain
ashore." He holds the captain's authority whole (`tools.judge` reads `in_command`), his
standing orders his guide, and gives it back when the captain is available again and has
given an order again (`ship.command_resumed`). The state is read from the log (the last of
the two lines), cached by the log's length, so that a checkpoint and a replay read the same.

**A told order is the captain's word** (decision 63): an order the captain tells a station
to carry out is the captain's word for that thing; `told_covers` says whether a station's
order is one it was told, and `tools.judge` lets it through as `TOLD`, logged as given by
the station at the captain's word.

The reports and the calls are written from the log and the places, deterministic, so a
replay gives the same lines; the rules' officer writes nothing while a model or the player
holds his station (two reports of one sail would be a doubled line). Ticked by `World.tick`
after the lookout and the routine and before the stations, so that a report is in the tick
the stations sample.
"""

from __future__ import annotations

import re
import weakref
from collections.abc import Iterator
from typing import Any

from freesail.core.events import Severity

__all__ = [
    "COMMAND_DEVOLVED",
    "COMMAND_RESUMED",
    "MESSENGER_S",
    "REPORTABLE",
    "REPORT_BOAT",
    "REPORT_CALLED",
    "REPORT_MADE",
    "call_the_captain",
    "captain_below",
    "command_state",
    "in_command",
    "officer_words",
    "send_for_the_captain",
    "tick",
    "allow_by_name",
    "disallow_by_name",
    "keep_captains_word",
    "bound_held_over",
    "take_back_held_over",
    "leaves_of",
]

REPORT_MADE = "report.made"
REPORT_CALLED = "report.called"
REPORT_BOAT = "report.boat"
COMMAND_DEVOLVED = "ship.command_devolved"
COMMAND_RESUMED = "ship.command_resumed"

# the messenger's minute: the word passed below reaches the captain a minute later, as a
# letter does (`people.PASS_THE_WORD_S`)
MESSENGER_S = 60

# the places aboard from which the captain sees the deck for himself: no report there
_SEES_THE_DECK = frozenset({"quarterdeck", "deck", "galley", "tops", "masthead"})

# the seniority the command devolves by, among the rules' persons (the health module's
# order for a captain killed, package 73)
_SENIORITY = (
    "first lieutenant",
    "lieutenant",
    "second lieutenant",
    "third lieutenant",
    "mate",
    "master",
    "boatswain",
)


# ---------------------------------------------------------------------------
# The reportable kinds, each in the officer's words
# ---------------------------------------------------------------------------


def _names(words: str, text: str) -> bool:
    """Whether `text` already says what `words` names: a word of four letters or more of
    the one shares its stem with a word of the other ("warning" and "warns", "danger" and
    "a danger", "lifting" and "lifting")."""
    stems = {w.strip(",.:;'").removesuffix("'s")[:4] for w in words.lower().split()}
    stems = {w for w in stems if len(w) >= 4}
    return any(w.strip(",.:;'")[:4] in stems for w in text.lower().split() if len(w) >= 4)


def _lower_first(text: str) -> str:
    text = " ".join(str(text or "").split()).rstrip(".")
    return text[:1].lower() + text[1:] if text else text


def _sighting(e: Any) -> str | None:
    d = e.data or {}
    seen_as = str(d.get("seen_as") or "")
    where = str(d.get("relative") or "").strip()
    tail = f", {where}" if where else ""
    name = str(d.get("name") or "")
    if d.get("opens"):
        return _lower_first(e.text).rstrip(".")  # one he had, opening of the land (package 154)
    if seen_as == "sail":
        return f"a sail sighted{tail}"
    if seen_as == "danger":
        named = f" ({name})" if name else ""
        return f"a danger sighted{named}{tail}"
    if d.get("landfall"):
        named = f": {name}" if name else ""
        return f"the landfall made{named}{tail}"
    if seen_as in ("land", "light", "mark"):
        what = "a light" if seen_as == "light" else "the land"
        named = f" ({name})" if name and seen_as != "land" else ""
        return f"{what} sighted{named}{tail}"
    return None


def _wind_shift(e: Any) -> str | None:
    return f"a shift of wind: {_lower_first(e.text)}"


def _made_out(e: Any) -> str | None:
    if (e.data or {}).get("over_land"):
        return _lower_first(e.text).rstrip(".")
    return f"the sail made out: {_lower_first(e.text)}"


def _sail_lost(e: Any) -> str | None:
    words = str((e.data or {}).get("words") or "the sail")
    if (e.data or {}).get("shut_in"):
        return f"{_lower_first(words)} shut in behind the land"
    return f"{_lower_first(words)} lost sight of"


def _land_ahead(e: Any) -> str | None:
    urgent = bool((e.data or {}).get("urgent"))
    return ("land close ahead: " if urgent else "land ahead: ") + _lower_first(e.text)


def _closing(e: Any) -> str | None:
    return f"a bearing steady and closing: {_lower_first(e.text)}"


def _making_ready(e: Any) -> str | None:
    """A sail making ready to fight, as the lookout said it (package 136, the lead's item 3)."""
    return _lower_first(e.text).rstrip(".")


def _signal(e: Any) -> str | None:
    read = e.kind == "signal.read"
    return f"a signal {'read' if read else 'seen'}: {_lower_first(e.text)}"


def _hail_heard(e: Any) -> str | None:
    return f"a hail: {_lower_first(e.text)}"


def _hail_answered(e: Any) -> str | None:
    if (e.data or {}).get("own"):
        return None  # our own answer to a hail: the hail itself was reported
    return f"the hail answered: {_lower_first(e.text)}"


def _pilot_hail(e: Any) -> str | None:
    return f"the pilot's hail: {_lower_first(e.text)}"


def _boat(e: Any) -> str | None:
    text = _lower_first(e.text)
    if any("boat" in w for w in text.split()[:3]):
        return text  # "the long-boat away for the quay ...": the line names her
    return f"the boat: {text}"


# kind -> the words of the report ("" or None: not reported)
REPORTABLE: dict[str, Any] = {
    "lookout.sighting": _sighting,
    "lookout.made_out": _made_out,
    "lookout.sail_lost": _sail_lost,
    "lookout.land_ahead": _land_ahead,
    "lookout.closing": _closing,
    "lookout.drum": _making_ready,
    "lookout.towards": _making_ready,
    "lookout.guns_out": _making_ready,
    "wind.shift": _wind_shift,
    "signal.seen": _signal,
    "signal.read": _signal,
    "hail.heard": _hail_heard,
    "hail.answered": _hail_answered,
    "port.pilot_hail": _pilot_hail,
    "boat.alongside": _boat,
    "boat.away": _boat,
}

# the kinds no report is made of though urgent: the stations' and the records' own
_NOT_THE_DECKS = ("agent.", "director.", "query.", "driver.", "world.", "report.", "message.")


def _what(e: Any) -> str | None:
    fn = REPORTABLE.get(e.kind)
    if fn is None:
        return None
    try:
        return fn(e) or None
    except Exception:  # noqa: BLE001  (a line whose data is not the kind's usual)
        return _lower_first(e.text) or None


def _why_called(world: Any, e: Any, what: str | None) -> str | None:
    """Why a line is a call and not a report: a danger line, an urgent line of the deck's
    business, or any reportable line by night; None for a plain report."""
    from freesail.api import readings as R

    if e.kind.startswith(_NOT_THE_DECKS):
        return None  # the stations' own lines (the masthead's hail is the sighting's report)
    danger = R.speaks_of_danger(e.kind, e.data)
    if danger is not None:
        text = _lower_first(e.text)
        # 'dragging', 'aback', 'a danger', 'the pilot warns': the line says it already
        return text if _names(danger, text) else f"{danger}: {text}"
    if e.severity is Severity.URGENT and not e.kind.startswith(_NOT_THE_DECKS):
        return _lower_first(e.text)
    if what is not None and str(getattr(world, "daylight", "") or "") == "night":
        return what
    return None


# ---------------------------------------------------------------------------
# The captain's whereabouts, the officer's name
# ---------------------------------------------------------------------------


def _people(world: Any) -> Any:
    from freesail.world.movement import _mustered

    people = getattr(world, "people", None)
    if people is None or not _mustered(world):
        return None
    return people


def _hull_id(world: Any) -> str:
    from freesail.world.hearing import own_hull

    return own_hull(world)


def _aboard_here(world: Any, person: Any) -> bool:
    """Whether a person is in this hull (his home's sentinel counts as his own)."""
    from freesail.world.people import ABOARD_HOME

    if not getattr(person, "aboard", True):
        return False
    hull = getattr(person, "hull", None)
    if hull in (None, "", ABOARD_HOME):
        return True
    mine = _hull_id(world)
    return not mine or str(hull) == mine


def captain_below(world: Any) -> Any:
    """The captain, when he is in this hull, awake and not where he sees the deck (the
    cabin, the gunroom, a room below); None otherwise."""
    people = _people(world)
    if people is None:
        return None
    try:
        cap = people.captain
    except Exception:  # noqa: BLE001  (a world with no muster)
        return None
    if cap is None or getattr(cap, "dead", False) or not _aboard_here(world, cap):
        return None
    from freesail.world import knowledge

    if knowledge.is_asleep(world, cap):
        return None
    place = str(people.effective_place(cap) or "")
    return None if place in _SEES_THE_DECK or not place else cap


def _captain_asleep_or_below(world: Any) -> Any:
    """The captain for a call: in this hull and asleep, or below; None on deck awake."""
    people = _people(world)
    if people is None:
        return None
    try:
        cap = people.captain
    except Exception:  # noqa: BLE001
        return None
    if cap is None or getattr(cap, "dead", False) or not _aboard_here(world, cap):
        return None
    from freesail.world import knowledge

    if knowledge.is_asleep(world, cap):
        return cap
    place = str(people.effective_place(cap) or "")
    return None if place in _SEES_THE_DECK or not place else cap


def officer_words(world: Any) -> str:
    """The rules' officer of the watch as the log names him: the person bound to the
    station ("Mr Pearce"; on a merchantman the mate), else 'the officer of the watch'."""
    from freesail.agents.agent import OFFICER, station_holder

    return station_holder(world, OFFICER, ("the officer of the watch", "officer"))[0]


# The lines that reach the captain's station whatever it is at, that the officer does not send
# down after (package 136: the private signal made to us, our reply due).
_WAKES_HIS_STATION = frozenset({"signal.private_due"})


def _captain_seated(world: Any) -> bool:
    """Whether a station is seated at the captain's place, by the mark the harness writes on the
    hull's rules-based captain (`seated`, as the private signal's judges read it)."""
    cap = getattr(world, "captain", None)
    return bool(getattr(cap, "seated", False)) and not getattr(cap, "station_paused", False)


def _officer_held(world: Any) -> bool:
    """Whether a model or the player holds a station of the officer of the watch's kind:
    then the rules' officer makes no report (the duty is the holder's)."""
    try:
        from freesail.agents.watches import held_officers

        return bool(held_officers(world))
    except Exception:  # noqa: BLE001  (a world whose stations cannot be read)
        return False


def _place_words(place: str) -> str:
    from freesail.world.places import place_words

    return place_words(place)


# ---------------------------------------------------------------------------
# The tick
# ---------------------------------------------------------------------------


def _lines_at(log: Any, tick: int) -> list[Any]:
    """The log's lines of one tick, read from the tail (the lines of the last minute)."""
    out: list[Any] = []
    i = len(log) - 1
    while i >= 0:
        e = log[i]
        if e.tick < tick:
            break
        if e.tick == tick:
            out.append(e)
        i -= 1
    out.reverse()
    return out


def _called_lately(log: Any, kind: str, now: int) -> bool:
    """Whether the captain was called for a line of this kind within the hour and has not
    come on deck since: the officer sends for him once for a thing (the recurring lines,
    her sails lifting every look while nobody trims, are one call until he comes up)."""
    i = len(log) - 1
    while i >= 0:
        e = log[i]
        if e.tick < now - 3600:
            return False
        if e.kind == "captain.on_deck":
            return False
        if e.kind == REPORT_CALLED and str((e.data or {}).get("of") or "") == kind:
            return True
        i -= 1
    return False


def _count_words(n: int) -> str:
    words = ("", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
    return words[n] if n < len(words) else str(n)


def _subject(e: Any, what: str) -> tuple[str, str]:
    """What a line is of: its kind and the thing it names (a sail's id, a mark's), else its
    words. A different sail in the same words is a different report (the lead's reading of
    part D at 60af48e, item 2: four sails sighted "on the larboard bow" in an hour, and three
    never reported to a captain below)."""
    d = e.data or {}
    thing = str(d.get("id") or "").removeprefix("sail:")
    return str(e.kind), thing or what


def _reported_lately(log: Any, e: Any, what: str, now: int) -> bool:
    """Whether the same thing was reported to the captain within the hour and he has not
    come on deck since: the officer does not send the messenger down again to say what the
    captain has just been told (the cold review of 2026-11-14, 5.3 item 5; package 115 D4:
    "the sail on the larboard quarter lost sight of" sent down eight times in twelve
    minutes). The same thing is the same kind of line of the same sail or mark (its id), or
    of the same words where the line names nothing (`_subject`); a line of it reported is one
    said a messenger's minute before a report of its kind. The reports' guard, as
    `_called_lately` is the calls'."""
    subject = _subject(e, what)
    reported: set[int] = set()
    i = len(log) - 1
    while i >= 0:
        x = log[i]
        if x.tick < now - 3600 - MESSENGER_S:
            return False
        if x.kind == "captain.on_deck":
            return False
        if x.kind == REPORT_MADE and str((x.data or {}).get("of") or "") == subject[0]:
            reported.add(int(x.tick) - MESSENGER_S)
        elif x is not e and x.tick < e.tick and int(x.tick) in reported:
            w = _what(x)
            if w is not None and _subject(x, w) == subject:
                return True
        i -= 1
    return False


def _gathered_words(what: str, n: int) -> str:
    """A minute's lines alike, as the lookout says them: "three sail sighted on the
    starboard beam", "two sail on the larboard quarter lost sight of" (the lead's reading of
    part D at 60af48e, item 2); the land once; the count after any other words."""
    if n == 1:
        return what
    many = _count_words(n)
    if what.startswith("a sail sighted, "):
        return f"{many} sail sighted {what.removeprefix('a sail sighted, ')}"
    if what == "a sail sighted":
        return f"{many} sail sighted"
    for lead in ("the sail ", "a sail "):
        if what.startswith(lead) and what.endswith(" lost sight of"):
            return f"{many} sail {what.removeprefix(lead)}"
    if what.startswith("the land sighted"):
        return what  # the land is the land, in two places or one
    return f"{what} ({many} of them)"


def tick(world: Any) -> None:
    """Each tick of a hull: the calls for the lines of the tick before (the officer sends
    at once), the reports for the lines of the minute before (the messenger's minute), the
    boat's report at the quay, and the command devolved or resumed."""
    now = int(world.clock.tick)
    from freesail.world.movement import is_boat_hull

    own = getattr(world, "own", None)
    if own is not None and is_boat_hull(own):
        _boats_report(world, own, now)  # her own people are the oars' and unmustered
        return
    people = _people(world)
    if people is None:
        return
    log = world.log
    _devolution(world, people, now)
    # (the captain first: on deck and awake he is sent for by nobody, and who holds the officers'
    # stations, eight bindings of them, was asked at every tick for nothing; carried fault 450)
    cap = _captain_asleep_or_below(world)
    if cap is None or _officer_held(world):
        return  # an officer's holder has the duty himself (the brief says it)
    who = officer_words(world)
    place = str(people.effective_place(cap) or "")
    # the calls: the lines of the tick before, whole
    for e in _lines_at(log, now - 1):
        if e.kind in (REPORT_MADE, REPORT_CALLED):
            continue
        if e.kind in _WAKES_HIS_STATION and _captain_seated(world):
            # the line reached his station itself, standing by or asleep below (it wakes, by
            # `knowledge`): no messenger after it (package 136, the lead's item 5 of 11
            # December, 14:28: a sleeper woken twice for the reply due, the line and the call)
            continue
        what = _what(e)
        why = _why_called(world, e, what)
        if why is None or _called_lately(log, e.kind, now):
            continue
        world.record(
            Severity.NOTABLE,
            REPORT_CALLED,
            f"{who} sends for the captain: {why}.",
            data={"to": cap.name, "place": place, "why": why, "of": e.kind, "by": who},
        )
    # the reports: the lines of the minute before, for a captain below and awake
    from freesail.world import knowledge

    if knowledge.is_asleep(world, cap):
        return  # the messenger lets him sleep; by night the line was a call
    # the minute's lines gathered by their words: one report for lines said alike (eight
    # sails of the world's business each "the sail on the larboard quarter lost sight of"),
    # the first said whole and the count after it (package 115 D4 (b))
    gathered: dict[str, tuple[Any, int]] = {}
    for e in _lines_at(log, now - MESSENGER_S):
        what = _what(e)
        if what is None or _why_called(world, e, what) is not None:
            continue  # nothing to report, or it was a call already
        if _reported_lately(log, e, what, now):
            continue  # he was told of this very thing, and has not been up since
        first, n = gathered.get(what, (e, 0))
        gathered[what] = (first, n + 1)
    for what, (e, n) in gathered.items():
        data = {"to": cap.name, "place": place, "of": e.kind, "text": what, "by": who}
        if n > 1:
            data["n"] = n  # a report of one line keeps its data as it was, and its digest
        world.record(
            Severity.NOTABLE,
            REPORT_MADE,
            f"{who} sent down to the captain, {_place_words(place)}: {_gathered_words(what, n)}.",
            data=data,
        )


# ---------------------------------------------------------------------------
# The boat's report at the quay
# ---------------------------------------------------------------------------


def _boats_report(world: Any, boat: Any, now: int) -> None:
    """The coxswain's report when the boat comes to the quay of a port where a person of
    her ship's company is ashore (`boat.at_quay`, the tick before); `boat` her hull."""
    from freesail.world import boats as B

    for e in _lines_at(world.log, now - 1):
        if e.kind != "boat.at_quay":
            continue
        port = str((e.data or {}).get("port") or "")
        root = getattr(boat, "world", None) or world
        ship = B.ship_of(root, boat)
        if ship is None or not port:
            continue
        # her company, her state and her log read in her own block (the lead's word of
        # 2026-11-06: a hull's people and stations read from inside another hull's block
        # answer for the running hull), the boat's tick being the running block
        with root.as_hull(ship):
            people = getattr(root, "people", None)
            if people is None:
                continue
            try:
                ashore = [
                    p
                    for p in people.people
                    if not getattr(p, "aboard", True)
                    and str(getattr(p, "where", "") or "") == "shore"
                    and str(getattr(p, "port", "") or "") == port
                ]
            except Exception:  # noqa: BLE001
                ashore = []
            if not ashore:
                continue
            # on the beach before the town where the shore met her first (carried fault 585)
            where = "beach" if (e.data or {}).get("beach") else "quay"
            root.record(
                Severity.NOTABLE,
                REPORT_BOAT,
                f"The boat came in to the {where} at {_port_name(root, port)}; the coxswain "
                f"reports: {_ships_state(root)}.",
                data={
                    "port": port,
                    "boat": str(getattr(boat, "id", "") or ""),
                    "to": [p.name for p in ashore],
                },
            )


def _port_name(world: Any, port: str) -> str:
    dealings = getattr(world, "dealings", None)
    ports = getattr(dealings, "ports", None) or {}
    found = ports.get(port) if hasattr(ports, "get") else None
    name = getattr(found, "name", None)
    return str(name or port[:1].upper() + port[1:])


def _ships_state(ship: Any) -> str:
    """Her state in the coxswain's words: the ship's state in the truth's words (R-35),
    whose the deck is, and 'all well' or the last urgent line of her log this hour."""
    from freesail.api.readings import _own_state_truth

    try:
        state = _own_state_truth(ship)
    except Exception:  # noqa: BLE001
        state = "as she was"
    deck = _deck_words(ship)
    now = int(ship.clock.tick)
    urgent = None
    log = ship.log
    i = len(log) - 1
    while i >= 0 and log[i].tick >= now - 3600:
        e = log[i]
        if e.severity is Severity.URGENT and not e.kind.startswith(_NOT_THE_DECKS):
            urgent = e
            break
        i -= 1
    tail = "all well" if urgent is None else _lower_first(urgent.text)
    return f"the ship {state}, the deck {deck}, {tail}"


THE_OFFICERS_DECK = "the deck is the officer of the watch's"


def deck_as_the_captain_goes_below(world: Any) -> str:
    """Whose the deck is as the captain leaves it for below, in the words of the log's line; and it
    is given there and then to the officer whose station a model or the player holds, where no
    officer has it (the owner's word of 31 December 2026 on carried fault 513): the officer of the
    watch, or the next of the officers' stations where he cannot take it (572). The deck and no
    more: neither leave nor the general authority comes with it, and his coming on deck takes
    nothing back ('I have the deck' does). Where none of them can take it (ashore, asleep, sick
    or paused), the line says that nobody has it; the ship's own officer has it as he always did."""
    from freesail.agents.agent import officer_stations
    from freesail.agents.harness import holder_of
    from freesail.agents.watches import has_the_deck
    from freesail.crew.health import lies_below
    from freesail.orders.errors import OrderError
    from freesail.world import knowledge

    if not getattr(world, "agents", None) and getattr(world, "player_seat", None) is None:
        return THE_OFFICERS_DECK
    seated = {n: h for n in officer_stations(world) if (h := holder_of(world, n)) is not None}
    has_it = has_the_deck(world)
    if has_it is not None and has_it is not next(iter(seated.values())) and has_it.station.person:
        return f"the deck is {has_it.station.person}'s"
    if not seated or has_it is not None:
        return THE_OFFICERS_DECK
    first = ""
    for name, held in seated.items():
        person = world.stations.holder(name) if getattr(world, "stations", None) else None
        who = str(getattr(person, "name", "") or f"the {name}")
        first = first or who
        if getattr(held.agent, "nobody_there", False):
            continue  # its model's door gone
        if person is not None and (
            person.sick
            or not _aboard_here(world, person)
            or lies_below(world, person) is not None
            or knowledge.is_asleep(world, person)
        ):
            continue
        try:
            held.give_deck(by="the captain on going below")
            return f"the deck is given to {who}"
        except OrderError:
            continue  # paused, or a station that takes no deck
    return f"{first} cannot take the deck, and nobody has it"


def _deck_words(ship: Any) -> str:
    from freesail.agents.agent import OFFICER, station_holder
    from freesail.agents.harness import holder_of

    try:
        from freesail.agents.watches import held_officers

        for held in held_officers(ship):
            if getattr(held.agent, "has_deck", False):
                person = (
                    getattr(held.station, "person", "")
                    or station_holder(
                        ship, held.station.name, ("the officer of the watch", "officer")
                    )[0]
                )
                return f"{person}'s"
    except Exception:  # noqa: BLE001
        pass
    cap = holder_of(ship, "captain")
    if cap is not None and getattr(cap.agent, "has_deck", False):
        return "the captain's"
    people = _people(ship)
    try:
        aboard = people is not None and _aboard_here(ship, people.captain)
        if aboard and captain_below(ship) is None:
            return "the captain's"
    except Exception:  # noqa: BLE001
        pass
    return f"{station_holder(ship, OFFICER, ('the officer of the watch', 'officer'))[0]}'s"


# ---------------------------------------------------------------------------
# The command devolved (decision 63)
# ---------------------------------------------------------------------------


def _unavailable(world: Any, people: Any, cap: Any) -> str:
    """Why the captain cannot command, in the log's words; "" when he can."""
    if getattr(cap, "dead", False):
        return ""  # the command passed by the bill already (package 73)
    if getattr(cap, "confined_to", ""):
        return "the captain a captive"
    if not getattr(cap, "aboard", True):
        where = str(getattr(cap, "where", "") or "")
        if where == "shore":
            return "the captain ashore"
        return "the captain in the boat"
    if not _aboard_here(world, cap):
        from freesail.world.movement import hull_name, hull_of, is_boat_hull

        other = hull_of(getattr(world, "world", None) or world, getattr(cap, "hull", None))
        if other is not None and is_boat_hull(other):
            # "the captain aboard the the San Pedro's boat" (the owner's tartane, 24 December)
            return f"the captain in {hull_name(other)}"
        name = hull_name(other) if other is not None else "another ship"
        return f"the captain aboard the {name}"
    from freesail.crew.health import lies_below

    body = lies_below(world, cap)
    if body is not None and body.hurt == "wounded":
        return "the captain below wounded"
    if getattr(cap, "sick", False):
        return "the captain sick below"
    return ""


# the command's state as last read from each hull's log, by the hull (a weak key, so a
# World dropped takes its cache with it); nothing of it is saved, the log is the record
_STATE_CACHE: Any = weakref.WeakKeyDictionary()
_STATE_CACHE_BY_ID: dict[int, dict[str, Any]] = {}


def _state_cache(world: Any) -> dict[str, Any]:
    key = getattr(world, "own", None) or world
    try:
        cache = _STATE_CACHE.get(key)
        if cache is None:
            cache = _STATE_CACHE[key] = {"seen": 0, "state": None}
        return cache
    except TypeError:  # a key that takes no weak reference
        return _STATE_CACHE_BY_ID.setdefault(id(key), {"seen": 0, "state": None})


def command_state(world: Any) -> dict[str, Any] | None:
    """Whom the command has devolved on, read from the log (the last `ship.command_devolved`
    not followed by `ship.command_resumed`): {station, person, why, tick, journal_at}; None
    while the captain commands. Cached by the log's length."""
    log = getattr(world, "log", None)
    if log is None:
        return None
    cache = _state_cache(world)
    n = len(log)
    if cache["seen"] > n:
        cache["seen"], cache["state"] = 0, None  # a log cut back: read again
    for i in range(cache["seen"], n):
        e = log[i]
        if e.kind == COMMAND_DEVOLVED:
            d = dict(e.data or {})
            d["tick"] = e.tick
            cache["state"] = d
        elif e.kind == COMMAND_RESUMED:
            cache["state"] = None
    cache["seen"] = n
    return cache["state"]


def in_command(world: Any, station: str) -> bool:
    """Whether a station holds the captain's authority by devolution now (decision 63): the
    command devolved on it and it is held still."""
    state = command_state(world)
    if not state or str(state.get("station") or "") != str(station):
        return False
    from freesail.agents.harness import holder_of

    return holder_of(world, station) is not None


def _senior(world: Any, people: Any) -> tuple[str, str]:
    """(the station, the person) the command devolves on: a held station of the officer's
    kind first (the officer of the watch's own first), else the senior of the rules' persons
    aboard; ("", "") when nobody is."""
    try:
        from freesail.agents.watches import held_officers

        for held in held_officers(world):
            name = str(held.station.name)
            person = str(getattr(held.station, "person", "") or "")
            if not person:
                stations = getattr(world, "stations", None)
                bound = stations.holder(name) if stations is not None else None
                person = bound.name if bound is not None else f"the {name}"
            return name, person
    except Exception:  # noqa: BLE001
        pass
    from freesail.crew.health import lies_below

    for role in _SENIORITY:
        for p in people.people:
            if (
                p.role == role
                and not getattr(p, "dead", False)
                and _aboard_here(world, p)
                and not getattr(p, "sick", False)
                and lies_below(world, p) is None
            ):
                return "", p.name
    return "", ""


def _captains_order_since(world: Any, journal_at: int) -> bool:
    """Whether the captain has given an order since the devolution (the orders' journal,
    whose actor for the prompt's and the captain's station's orders is 'captain')."""
    journal = getattr(world, "journal", None) or []
    for entry in list(journal)[journal_at:]:
        actor = entry[1] if isinstance(entry, (tuple, list)) and len(entry) > 1 else ""
        if str(actor) in ("captain", "the captain"):
            return True
    return False


def _devolution(world: Any, people: Any, now: int) -> None:
    try:
        cap = people.captain
    except Exception:  # noqa: BLE001
        return
    if cap is None:
        return
    state = command_state(world)
    why = _unavailable(world, people, cap)
    if state is None:
        if not why:
            return
        station, person = _senior(world, people)
        if not person:
            return
        world.record(
            Severity.NOTABLE,
            COMMAND_DEVOLVED,
            f"The command devolves on {person}, {why}.",
            data={
                "station": station,
                "person": person,
                "why": why,
                "journal_at": len(getattr(world, "journal", None) or []),
            },
        )
        command_state(world)  # the cache reads the line
        if station:
            _tell_the_station(world, station, person, why)
        return
    if why:
        return  # the captain unavailable still
    if not _captains_order_since(world, int(state.get("journal_at") or 0)):
        return
    person = str(state.get("person") or "the officer")
    world.record(
        Severity.NOTABLE,
        COMMAND_RESUMED,
        f"The captain has the command again; {person} gives it back.",
        data={"station": str(state.get("station") or ""), "person": person},
    )
    command_state(world)
    station = str(state.get("station") or "")
    if station:
        from freesail.agents.harness import holder_of

        held = holder_of(world, station)
        if held is not None:
            held.agent.notices.append(
                "The captain has the command again: your authority is the station's own, "
                "the deck as you hold it under his standing orders."
            )
            if hasattr(held, "note"):
                held.note("The captain has the command again.", kind="agent.command")


def _tell_the_station(world: Any, station: str, person: str, why: str) -> None:
    """The held station the command devolved on: the deck his if it is not, a notice in
    his next sample and a line in his journal."""
    from freesail.agents.harness import holder_of
    from freesail.orders.errors import OrderError

    held = holder_of(world, station)
    if held is None:
        return
    a = held.agent
    if not getattr(a, "has_deck", False) and getattr(held, "_wants_deck", False):
        try:
            words = held.give_deck(by="the command devolving on him")
            if " is relieved of it." in words:
                world.record(Severity.ROUTINE, "agent.deck", words, data={"station": station})
        except OrderError:
            pass
        except Exception:  # noqa: BLE001  (a seat or a station with no deck to give)
            pass
    a.notices.append(
        f"The command has devolved on you, {why}: you hold the captain's authority whole, "
        "his standing orders your guide, until he gives an order again. The log says so."
    )
    if hasattr(held, "note"):
        held.note(f"The command devolved on me, {why}.", kind="agent.command")


# ---------------------------------------------------------------------------
# `call the captain [: <why>]`
# ---------------------------------------------------------------------------


def send_for_the_captain(world: Any, why: str, of: str) -> bool:
    """The captain sent for at once, whoever holds the officer's station (package 136: the hail of
    doubt, a man of war under our colours hailing her for an answer she must give in five minutes
    or be taken for an enemy; the lead's word of 11 December, "the officer of the watch sends
    below for the captain when a man-of-war hails her so", and the owner's note 15, "a
    false-alarm wake is better than a slept-through event"). The call's line (`report.called`)
    reaches him wherever he is aboard and wakes him asleep. In the rules' officer's words where
    nobody holds the officer's station; else in the deck's (a held officer's words are his own to
    say). Nothing when the captain is on deck awake (he hears the hail himself) or out of the ship.
    `of` is the kind of the line he is sent for, so that the rules' officer does not call him for
    it again (`_called_lately`). Whether the call was made."""
    people = _people(world)
    cap = _captain_asleep_or_below(world) if people is not None else None
    if cap is None:
        return False
    held = _officer_held(world)
    place = str(people.effective_place(cap) or "")
    why = " ".join(_lower_first(str(why or "")).strip(" .").split())
    who = "the deck" if held else officer_words(world)
    text = ("The captain is sent for" if held else f"{who} sends for the captain") + f": {why}."
    world.record(
        Severity.NOTABLE,
        REPORT_CALLED,
        text,
        data={"to": cap.name, "place": place, "why": why, "of": of, "by": who},
    )
    return True


def call_the_captain(world: Any, actor: str, why: str) -> tuple[str, str, dict[str, Any]]:
    """The officer of the watch's order (`orders/people.py`): the call's line, which reaches
    the captain wherever he is aboard and wakes him asleep. Refused in words from the
    captain himself, and when he is on deck already (he sees it: say it to him)."""
    from freesail.orders.errors import OrderError

    people = getattr(world, "people", None)
    if people is None:
        raise OrderError("There is nobody to call: the ship is not in a world.")
    cap = people.captain
    station = str(actor or "captain").split(" (", 1)[0].removeprefix("the ").strip()
    if station in ("captain", ""):
        raise OrderError("You are the captain; there is no sending for yourself.")
    if getattr(cap, "dead", False):
        raise OrderError(f"{cap.name} is dead; the command has passed.")
    if not _aboard_here(world, cap):
        from freesail.world.movement import where_words

        raise OrderError(f"The captain is {where_words(world, cap)}; he cannot be called.")
    from freesail.world import knowledge

    place = str(people.effective_place(cap) or "")
    if place in _SEES_THE_DECK and not knowledge.is_asleep(world, cap):
        raise OrderError(
            f"The captain is {_place_words(place)}: he sees it; say it to him ('say to the "
            "captain ...')."
        )
    why = " ".join(str(why or "").strip(" :,;").split())
    from freesail.agents.agent import station_holder

    who = station_holder(world, station, (f"the {station}", station))[0]
    text = f"{who} sends for the captain" + (f": {why}" if why else "") + "."
    return (
        REPORT_CALLED,
        text,
        {
            "to": cap.name,
            "place": place,
            "why": why,
            "of": "the officer's call",
            "by": who,
            "station": station,
        },
    )


# ---------------------------------------------------------------------------
# A told order is the captain's word (decision 63)
# ---------------------------------------------------------------------------


# How a station's word stands in the one list of a checkpoint from before the captain's were kept
# apart (`PlayerSeat.put_word`, `harness.deliver_answer`): "The master (Mr Harvey), on the
# quarterdeck: ..."; "The master (Mr Harvey) answers your question (...?): ...". A model captain's
# stands so too, and is the captain's
_BY_A_STATION = re.compile(
    r"^The ([^,:()]+?)(?: \([^)]*\))?(?:, the player)?"
    r"(?:, (?:on|in|from|ashore)\b[^:]*: | answers your question \()"
)


def captains_words(agent: Any) -> list[str]:
    """What the captain told a station, his words alone: the player at a station keeps what
    anyone tells him with them, to read (`AgentState.told`), and a master's word or a lookout's
    question is no leave to work the ship (carried fault 298). A checkpoint from before they were
    kept apart has the one list, and the others' in it are known by how they begin."""
    kept = getattr(agent, "bidden", None)
    if kept is not None:
        return list(kept)
    out = []
    for t in getattr(agent, "told", None) or ():
        by = _BY_A_STATION.match(str(t))
        if by is None:
            out.append(str(t))
        elif by[1] == "captain" and not by[0].endswith("("):
            out.append(str(t)[by.end() :])
    return out


def _heard(
    ship: Any, vocab: Any, stands: list[Any], ordered: list[int], n: int, words: str
) -> tuple[list[Any], list[int], Any]:
    """`leave.hear`; and where the reading of his words itself breaks, no leave stands and the game
    goes on: a save whose captain had told his officer a thing stayed shut by it (the words' reader
    on de02c661, nudge 571)."""
    from freesail.world import leave

    try:
        return leave.hear(ship, vocab, stands, ordered, n, words)
    except Exception:  # noqa: BLE001  (a fault in the reading gives no leave and shuts no game)
        return [], [], leave.Change((), tuple(x.text for x in stands))


def leaves_of(ship: Any, agent: Any) -> list[Any]:
    """What stands for a station by the captain's word (`world.leave`), kept as he speaks; a
    checkpoint from before it was kept so has his words heard again (`_heard_again`)."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    if not hasattr(ship, "parts") or not _gives_orders(agent):
        return _kept(agent)
    if getattr(agent, "leaves", None) is None:
        _heard_again(ship, agent)
    words, vocab = captains_words(agent), load_vocabulary()
    with leave.remembering():
        for n in range(agent.heard_upto, len(words)):
            stands, agent.ordered, _ = _heard(ship, vocab, _kept(agent), agent.ordered, n, words[n])
            _keep(agent, stands)
            agent.heard_upto = n + 1
    return _kept(agent)


def _plain(words: str) -> str:
    return " ".join(str(words).lower().split()).strip(" .!")


def heard_at_load(world: Any) -> list[str]:
    """For the door that loads a checkpoint: every station whose leave is from before it was kept as
    he spoke has his words heard again there and then, and what lapses by it is said, to the player
    and to the station."""
    from freesail.agents.agent import CAPTAIN
    from freesail.world.movement import hull_of, is_a_visitors, own_post

    out = []
    for ship, h in _officers_held(world):
        a = h.agent
        if a.leaves is not None:
            continue
        name = h.station.name
        if is_a_visitors(h.station):
            # away on a visit: what his captain said to him is in his own ship's log, by the name
            # of his station in her, and his leave is for her (the lead's nudge 557)
            home, post = own_post(h)
            ship = getattr(hull_of(world, home), "ship", ship)
            name = post.name
        if name == CAPTAIN:  # a prize's master, given leave as our officer: he needs none now
            a.end_leave()
            continue
        lapsed, taken_again, guests = _heard_again(ship, a, name)
        if guests:
            said = (
                f"Leave given the {name} of the {ship.name} by one who was not her captain has "
                f"lapsed: {'; '.join(guests)}. An older build took it for her captain's. It is to "
                "be asked of her captain."
            )
            out.append(said)
            a.notices.append(said)
        if lapsed:
            why = (
                "It was given before the station was last taken again, and ended with the one "
                "who had it then"
                if taken_again
                else "The save is an older build's, and does not show whether he took it back since"
            )
            said = (
                f"Leave the captain had given the {name} has lapsed: "
                f"{'; '.join(lapsed)}. {why}. It is to be asked for again."
            )
            out.append(said)
            a.notices.append(said)
    return out + one_deck_at_load(world)


def one_deck_at_load(world: Any) -> list[str]:
    """A ship of an older build's save in which two officers have the deck (carried fault 572): the
    one it was last given to keeps it, and it is said to the player and to each of them."""
    from freesail.agents import watches

    out = []
    for hull in {id(h.world): h.world for _ship, h in _officers_held(world)}.values():
        having = watches.having_the_deck(hull)
        if len(having) < 2:
            continue
        # the officer of the watch first, where the two were given it at one tick
        keeps = max(having, key=lambda h: h.agent.deck_tick or 0)
        others = watches.relieve_the_others(hull, keeps, "the captain")
        who = keeps.station.person or f"the {keeps.station.name}"
        many = {2: "Two", 3: "Three"}.get(len(having), "Several")
        said = (
            f"{many} officers of the {hull.ship.name} had the deck when this game was saved. "
            f"{who} keeps it, to whom it was last given. {others}"
        )
        out.append(said)
        keeps.agent.notices.append(said)
    return out


def no_leave_at_load(world: Any) -> list[str]:
    """For a checkpoint whose stations' words cannot be heard again, of a game that this build may
    not replay: nothing that he told or allowed by name stands, and each is told so, and of the
    general authority that he has still (nudge 539). A load is never lost to a fault in the hearing
    (the lead's nudge 532)."""
    out = []
    for _ship, h in _officers_held(world):
        a = h.agent
        a.end_leave()
        said = (
            f"Nothing the captain had told or allowed the {h.station.name} by name stands: it "
            "could not be read from this save. It is to be asked for again."
        )
        if a.general:
            said += " His general authority to work the ship stands."
        out.append(said)
        a.notices.append(said)
    return out


def _officers_held(world: Any) -> Iterator[tuple[Any, Any]]:
    """Every station held, a model's or the player's seat, that gives a ship's orders by the
    captain's leave: (the ship it is in, its harness). One let go is nobody's, and what he allowed
    ended as it was left."""
    seat = getattr(world, "player_seat", None)
    for hull in (getattr(world, "hulls", None) or {}).values():
        ship = getattr(hull, "ship", None)
        held = [*(hull.__dict__.get("agents") or {}).values()]
        if seat is not None and seat.world is hull:
            held.append(seat)
        if hasattr(ship, "parts"):
            yield from ((ship, h) for h in held if _gives_orders(h.agent) and not h.agent.released)


def _her_captains_voice(root: Any, hull: Any, word: Any) -> bool:
    """Whether the player's word at this ship's prompt was her captain's as it was given: in his own
    ship, or following her from another. To one aboard her as a visitor, in a boat or ashore the
    prompt is his own, and it gives no leave (`movement.person_of_actor`): an older build took it
    for her captain's. By the logs' lines of where he went, for its save has nothing else of it; and
    by his name in them, for an id is a post, and each ship's captain has the same (the play's
    reader on 83f6895b)."""
    from freesail.world import knowledge

    me = knowledge.players_person(root)
    home = str(getattr(me, "home", "") or "")
    here = str(getattr(hull, "id", "") or "")
    if me is None or not home or here == home:
        return True
    in_her = re.compile(rf" with (?:(?!, for ).)*\b{re.escape(me.name)}\b")
    where, since = home, -1
    for h in (getattr(root, "hulls", None) or {}).values():
        for e in h.log:
            if not since <= e.tick <= word.tick:
                continue
            data = e.data or {}
            if data.get("person") == me.name and e.kind in ("person.aboard", "person.ashore"):
                then = str(data.get("ship") or h.id) if e.kind == "person.aboard" else ""
            elif e.kind == "boat.away" and in_her.search(e.text.split(";")[0]):
                then = ""
            elif e.kind == "boat.stood_down" and me.name in (data.get("people") or ()):
                then = str(h.id)
            else:
                continue
            if e.tick < word.tick or _came_first(root, h, e, hull, word):
                where, since = then, e.tick
    return where not in ("", here)


def _came_first(root: Any, h: Any, e: Any, hull: Any, word: Any) -> bool:
    """Whether a line of one ship's log came before a word at another's prompt in the same second:
    the clock stopped, any number of orders fall in one. What the second itself brought came before
    every order in it; what an order brought, by the order of the save's inputs, which alone has
    both ships'. Where they do not show it, it came after, and his word stands."""
    of_the_word = _input_of(root, hull, word)
    sent = _input_of(root, h, e)
    if sent is None:
        return e.kind != "boat.away"  # (a boat goes by an order)
    return of_the_word is not None and sent < of_the_word


# An order that moves him there and then
_MOVES_HIM = re.compile(r"\b(aboard|ashore|land|boat|quay|board)\b")


def _followed_then(root: Any, n: int) -> str:
    """The ship followed as the save's input `n` was given, whose order it is where it names none
    (the same words to both ships in one second are told apart by it alone): by the last `follow`
    among the inputs, or where the prompt has gone with the player's person since."""
    inputs = root.inputs
    where, since = str(getattr(root.first_hull, "id", "") or ""), -1
    for x in inputs[:n]:
        said = x.get("line") or {}
        if said.get("kind") == "driver.follow":
            where, since = str((said.get("data") or {}).get("ship") or ""), int(x["tick"])
    for h in root.hulls.values():
        for e in h.log:
            if e.kind == "hull.followed" and since < e.tick < inputs[n]["tick"]:
                where, since = str(h.id), e.tick
    return where


def _input_of(root: Any, ship: Any, line: Any) -> int | None:
    """The place among the save's inputs of the order that a line of her log is of: an order's own
    line; a word told, whose order's line is the last before it; and what an order brings about,
    which is written before the order's line (a boat's going: both the readers of 9743912b)."""
    second = [x for x in ship.log if x.tick == line.tick]
    here = next(i for i, x in enumerate(second) if x is line)
    orders = [
        (i, _plain((x.data or {}).get("order") or ""))
        for i, x in enumerate(second)
        if x.kind.startswith("order.") and _speaks_for_him(x.actor)
    ]
    if line.kind == "agent.told":
        of = [x for x in orders if x[0] <= here and x[1].startswith("tell ")][-1:]
    else:
        of = [x for x in orders if x[0] >= here][:1]
        if line.kind.startswith("person.") and not (of and _MOVES_HIM.search(of[0][1])):
            of = []
    if not of:
        return None
    at, order = of[0]
    nth = sum(1 for i, x in orders if x == order and i < at)
    among = [
        i
        for i, x in enumerate(getattr(root, "inputs", None) or ())
        if x.get("tick") == line.tick
        and _plain(x.get("order") or "") == order
        and str(x.get("ship") or _followed_then(root, i)) == str(ship.id)
    ]
    return among[min(nth, len(among) - 1)] if among else None


def _heard_again(ship: Any, agent: Any, mine: str = "") -> tuple[list[str], bool, list[str]]:
    """The leave of a station whose checkpoint is from before it was kept as he spoke: what he was
    told in one list and what he was allowed by name in another, with nothing to say which came
    last. The log has each in its turn, whoever spoke for him: the captain at the prompt, a standing
    order or a line of the book, which are in no list of the World's inputs. By it he is heard
    again, as a replay hears him, from when the station was last taken; and a "you may not" refused
    of a thing told and not named is heard with them.

    A model captain's words, his answers among them, are in neither list, and only the log shows
    that there were any: what was given before the last of them may have been taken back by it. That
    lapses, and so does whatever the log does not date (the lead's ruling of 24 December 2026: a
    leave taken back never stands again after a load). And so does what the player gave as a visitor
    aboard her, which a replay refuses. Returns the orders whose leave has lapsed, whether that is
    because the station has been taken again since, and those whose leave was a visitor's."""
    from freesail.agents.agent import Grant
    from freesail.orders.errors import OrderError
    from freesail.orders.prompt import world_of
    from freesail.orders.stations import allowed_in, read_grant
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    left = list(captains_words(agent))
    named = [read_grant(ship, v, w) for v, w in (agent.allowances or {}).items()]
    named += agent.__dict__.pop("grants", None) or ()
    agent.bidden, agent.leaves, agent.ordered, agent.heard_upto = [], [], [], 0
    agent.allowances = {}
    if not left and not named:
        return [], False, []
    # ("told" | "may" | "may not", the grant, his words, whether he spoke as her captain)
    turns: list[tuple[str, Any, str, bool]] = []
    dated, unkept, taken_again = set(), False, False
    mine = mine or str(getattr(getattr(agent, "station", None), "name", "") or "")
    # her own log: what he said to another ship's officer, following her, is in that ship's
    root = world_of(ship)
    hulls = (getattr(root, "hulls", None) or {}).values()
    hull = next((h for h in hulls if getattr(h, "ship", None) is ship), root)
    # from the last word back, to where the station was last taken again: what was said to the last
    # holder is not his (the door's reader, 24 December). What is between two words found was said
    # between them
    for e in reversed(list(hull.log) if hull is not None else []):
        data = e.data or {}
        if e.kind == "agent.stationed" and data.get("station") == mine and data.get("seating"):
            taken_again = True
            break
        answers = data.get("station") == "captain" and data.get("to") == mine
        if e.kind == "agent.said" and answers and data.get("question"):
            unkept = True  # a model captain's answer to him, a word of his like any other
            break
        if e.kind == "agent.told" and data.get("station") == mine:
            if data.get("speaker") == "captain":
                unkept = True
                break
            if data.get("speaker") or data.get("kept"):
                continue
            words = _plain(str(data.get("words") or ""))
            at = next((i for i in reversed(range(len(left))) if _plain(left[i]) == words), -1)
            if at >= 0:
                hers = e.actor != "captain" or _her_captains_voice(root, hull, e)
                turns += [("told", None, w, hers) for w in reversed(left[at:])]
                left = left[:at]
        elif e.kind in ("order.accepted", "order.rejected") and _speaks_for_him(e.actor):
            to = allowed_in(ship, str(data.get("order") or ""))
            if to is None or to[0] != mine:
                continue
            _station, kind, words = to
            if kind == "may" and e.kind == "order.rejected":
                continue
            try:
                grant = read_grant(ship, None, words)
            except OrderError:
                continue
            # an older build kept some by the order alone ("let go the anchor", of the best bower):
            # it is as he said it
            kept = grant if grant in named else Grant(grant.verb)
            if kept in named or kind == "may not":
                hers = e.actor != "captain" or _her_captains_voice(root, hull, e)
                turns.append((kind, grant, words, hers))
                dated.add(kept)
    turns.reverse()
    vocab, lapsed = load_vocabulary(), [g.said() for g in named if g not in dated]
    with leave.remembering():
        if unkept or not taken_again:
            lapsed += [x.text for x in leave.leaves(ship, vocab, left) if x.text not in lapsed]
        _hear_the_turns(ship, agent, turns)
        stood = [x.text for x in _kept(agent)]
        if all(hers for *_, hers in turns):
            return lapsed, taken_again, []
        # and again without the visitor's: of what his words alone gave, nothing stands; and what
        # they ended stands no more by it
        agent.bidden, agent.leaves, agent.ordered, agent.heard_upto = [], [], [], 0
        agent.allowances = {}
        _hear_the_turns(ship, agent, [t for t in turns if t[3]])
        _keep(agent, [x for x in _kept(agent) if x.text in stood])
        his = {x.text for x in _kept(agent)}
    return lapsed, taken_again, [x for x in stood if x not in his]


def _hear_the_turns(ship: Any, agent: Any, turns: list[tuple[str, Any, str, bool]]) -> None:
    for kind, grant, words, _hers in turns:
        if kind == "told":
            _his_word(ship, agent, words)
        elif kind == "may":
            allow_by_name(ship, agent, grant, words)
        else:
            gone = [g for g in agent.grants if grant.key and g.key == grant.key]
            disallow_by_name(ship, agent, grant, words, gone)


def _speaks_for_him(actor: Any) -> bool:
    """Whether an order's giver is the captain: himself, or a standing order or his book for him."""
    from freesail.core.world import RULE_ACTOR_PREFIXES

    who = str(actor or "captain").split(" (", 1)[0].removeprefix("the ")
    return who == "captain" or str(actor).startswith(RULE_ACTOR_PREFIXES)


def _gives_orders(agent: Any) -> bool:
    station = getattr(agent, "station", None)
    return station is None or bool(getattr(station, "has_authority", True))


def _kept(agent: Any) -> list[Any]:
    from freesail.world import leave

    return [leave.Leave(*x) for x in getattr(agent, "leaves", None) or ()]


def _keep(agent: Any, stands: Any) -> None:
    agent.leaves = [tuple(x) for x in stands]


def keep_captains_word(
    ship: Any, agent: Any, words: str, speaker: dict[str, str] | None = None
) -> Any:
    """The captain's word to a station kept as his: the player's or the rules captain's, who
    speak as the captain himself (`speaker` None), or a model's at the captain's station. Any
    other station's is not, and is left where it is kept to be read. Nor is a word to a visitor:
    who speaks as captain there is his host's, and not his (the lead's nudge 557, by the rule of
    carried fault 343): it gives no leave for his own ship, and what his captain gave him stands.
    Returns what it changed (`leave.Change`)."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave
    from freesail.world.movement import is_a_visitors

    if speaker is not None and speaker.get("station") != "captain":
        return leave.Change((), ())
    if is_a_visitors(getattr(agent, "station", None)):
        return leave.Change((), ())
    asked = _he_was_asked(ship, agent, words, speaker)
    if asked:
        return _his_yes(ship, agent, words, asked)
    no = _his_no(ship, agent, words, speaker)
    if no is not None:
        return no
    if speaker is None or "words" in speaker:  # by the `answer` tool he is told already
        none = _no_leave_by_a_yes(ship, agent, words, speaker)
        if none:
            return _his_word(ship, agent, words)._replace(note=none)
    back = [x for x in _kept(agent) if x.once][-1:]
    if back and not leave.thinks_better(ship, load_vocabulary(), words):
        back = []
    if back:  # "Aye", and then "No, wait"
        _keep(agent, [x for x in _kept(agent) if x not in back])
        agent.ordered = [n for n in agent.ordered if n not in {x.n for x in back}]
    meant = whom_he_means(ship, agent, words)
    change = _his_word(ship, agent, meant)
    if back:
        ended = (*change.ended, *(x.text for x in back if x.text not in change.ended))
        change = change._replace(ended=ended)
    if not any(_FOR_HIM.search(x) for x in change.given):
        return change
    # nobody has been named, and "him" is nobody
    _keep(agent, [x for x in _kept(agent) if not _FOR_HIM.search(x.text)])
    given = tuple(x for x in change.given if not _FOR_HIM.search(x))
    return change._replace(given=given, note=NOBODY_NAMED)


# -- his plain yes, and whom he means by "him" (carried fault 520) ----------------------

NOBODY_NAMED = "Whom is to be sent for is not said: 'send for Mr ...' names him."
_FOR_HIM = re.compile(r"^send for (?:him|her|them)$")
# "Send for him": a person by no name, and nothing after it that makes "her" another's
_SEND_FOR_HIM = re.compile(
    r"\b(?P<send>(?:send|pass the word) for) (?P<who>him|her|them)\b"
    r"(?=\s*(?:$|[.,;:!?]|(?:now|please|sir|at once|directly|if|when|and|then|to|aft)\b))",
    re.I,
)
_HER_TITLES = ("mrs", "miss", "madame", "mme", "mlle", "mademoiselle", "dona", "lady", "senora")
_HIS_TITLES = ("mr", "mister", "monsieur", "don", "senor", "captain", "sergeant", "lord", "sir")
_TALK_BACK = 40  # so many of the log's lines of talk are read back for a name
_LINES_BACK = 2000  # ...among so many lines
_TALK_KINDS = frozenset(
    {
        *("agent.told", "agent.asked", "agent.said", "agent.spoke", "agent.hail"),
        *("person.spoke", "free.line", "hail.heard", "hail.answered"),
    }
)


def answer_at_the_prompt(world: Any, text: str) -> str:
    """ "Aye", "very well, Mr Pearce" or "no" at the captain's prompt, with an officer's question to
    him unanswered these five minutes, made the word to that officer it is ("tell the officer of the
    watch aye"); any other words, and these with no question up, as they were. They were refused as
    no order of the sails (carried fault 622)."""
    from freesail.orders import stations
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    ship = getattr(world, "ship", None)
    if not hasattr(ship, "parts") or not (leave.is_plain_yes(text) or leave.is_plain_no(text)):
        return text
    if leave.orders_in(ship, load_vocabulary(), text) or stations.recognises(text, ship):
        return text
    now, answered = int(world.clock.tick), set()
    named = re.search(r"\bmr\.? (\w+)", text, re.I)
    again = leave.is_plain_no(text)  # "no, wait" is of the yes just given, too
    for e in _talk(ship):
        if now - e.tick > ASKING_LASTS_S:
            break
        data = e.data or {}
        who = str(data.get("speaker") or "")
        if data.get("station") == "captain" and data.get("question") and who:
            if who in answered and not again:
                continue
            held = (getattr(world, "agents", None) or {}).get(who)
            if held is None or held.agent.released or held.agent.paused:
                continue
            person = str(getattr(held.station, "person", "") or "").lower().split()
            if named is not None and named[1].lower() not in person:
                continue
            return f"tell the {who} {text}"
        if not who and data.get("station"):
            answered.add(str(data["station"]))  # his word to that station, since
    return text


def _hull_of(ship: Any) -> Any:
    """The hull a ship is, with her own log and people; the World where she is alone in it."""
    from freesail.orders.prompt import world_of

    root = world_of(ship)
    hulls = (getattr(root, "hulls", None) or {}).values()
    return next((h for h in hulls if getattr(h, "ship", None) is ship), root)


def _talk(ship: Any) -> Iterator[Any]:
    """The log's lines of talk, the latest first."""
    log = getattr(_hull_of(ship), "log", None)
    if log is None:
        return
    left = _TALK_BACK
    for i in range(len(log) - 1, max(-1, len(log) - 1 - _LINES_BACK), -1):
        if log[i].kind in _TALK_KINDS:
            yield log[i]
            left -= 1
            if not left:
                return


def _said_in(e: Any) -> str:
    data = e.data or {}
    return str(data.get("words") or data.get("question") or e.text)


def _he_was_asked(ship: Any, agent: Any, words: str, speaker: dict[str, str] | None) -> str:
    """The one order that a captain's plain yes is leave for (the lead's ruling of 1 January 2027):
    the one that the last words said within the ship, which are this station's to him, ask leave
    for. "" where his words are more than a yes, or any of that is not so."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    if not hasattr(ship, "parts") or not _gives_orders(agent) or not leave.is_plain_yes(words):
        return ""
    if agent.released:
        return ""  # said to a station let go: the one who asked has left it
    last, _mine = _his_last_words(ship, agent, speaker)
    if last is None or _past(ship, agent, last):
        return ""
    return leave.the_one_asked(ship, load_vocabulary(), _said_in(last))


# How long an asking waits for a plain yes, in the game's time (the lead's ruling of 1 January
# 2027: eight hours after it, "Very well" was leave): five minutes
ASKING_LASTS_S = 300


def _past(ship: Any, agent: Any, asked: Any) -> str:
    """Why an asking is past answering by a plain yes, in a clause; "" where it is not: made by the
    one who had the station before, or more than `ASKING_LASTS_S` ago."""
    hull = _hull_of(ship)
    mine = str(agent.station.name)
    if asked.tick < int(agent.stationed_tick or 0):
        return ASKED_BEFORE
    for i in range(len(hull.log) - 1, max(-1, len(hull.log) - 1 - _LINES_BACK), -1):
        e = hull.log[i]
        if e is asked or e.tick < asked.tick:
            break
        if e.kind == "agent.stationed" and (e.data or {}).get("station") == mine:
            return ASKED_BEFORE
    now = int(hull.clock.tick)
    return ASKED_LONG_AGO if now - asked.tick > ASKING_LASTS_S else ""


def _his_last_words(ship: Any, agent: Any, speaker: dict[str, str] | None) -> tuple[Any, Any]:
    """The last words said within the ship where they are this station's to the captain, else None;
    and the last that this station said to the captain at all, whoever has spoken since."""
    mine = str(getattr(getattr(agent, "station", None), "name", "") or "")
    talk = _talk(ship)
    last = next(talk, None)
    if speaker is not None and "words" not in speaker and last is not None:
        # an answer by his station's own tool stands in the log before it is heard here
        if last.kind == "agent.said" and (last.data or {}).get("to") == mine:
            last = next(talk, None)

    def to_him(e: Any) -> bool:
        data = (e.data if e is not None else None) or {}
        return bool(mine) and data.get("speaker") == mine and data.get("station") == "captain"

    before = last if to_him(last) else next((e for e in talk if to_him(e)), None)
    return (last if to_him(last) else None), before


ASKED_NONE = "asked for none"
ASKED_MORE = "asked for something else, or for more than a yes can settle"
ASKED_BEFORE = "were another's, who had the station before"
ASKED_LONG_AGO = "were said more than five minutes ago"
SPOKEN_SINCE = "are not the last that were said"


def _no_leave_by_a_yes(ship: Any, agent: Any, words: str, speaker: Any) -> str:
    """A captain's plain yes that is leave for nothing, where the officer's last words to him named
    an order, so that both may take it for leave (the officer's reader, and the lead's ruling, 1
    January 2027): what is said to the captain of it. The officer is told in his next brief."""
    from freesail.agents import tools
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    if not hasattr(ship, "parts") or not _gives_orders(agent) or not leave.is_plain_yes(words):
        return ""
    if agent.released:
        return ""
    last, before = _his_last_words(ship, agent, speaker)
    said = _said_in(before) if before is not None else ""
    order = leave.named_in(ship, load_vocabulary(), said)
    if not order:
        return ""
    if tools.may_give(_hull_of(ship), str(agent.station.name), order):
        return ""  # a report of what is the officer's to do: "Very well" is all there is to it
    if not leave.the_one_asked(ship, load_vocabulary(), said):
        why = ASKED_MORE if leave.asks_any(said) else ASKED_NONE
    else:
        why = _past(ship, agent, before) or SPOKEN_SINCE
    if (last is None or why == ASKED_NONE) and (
        why == ASKED_NONE
        and last is None
        or int(_hull_of(ship).clock.tick) - before.tick > ASKING_LASTS_S
    ):
        return ""  # his yes is to something else that was said, or a while after a report
    name = agent.station.name
    who = str(getattr(agent.station, "person", "") or f"the {name}")
    agent.notices.append(
        f"The captain's yes gives you no leave to {order}: your last words to the captain {why}. "
        f"Ask for it plainly: 'ask the captain may I {order}?'."
    )
    return f"No leave is given by that: {who}'s last words to you {why}."


def _his_yes(ship: Any, agent: Any, words: str, order: str) -> Any:
    """His yes to it kept as leave for one giving of the order, and said to him there and then with
    the order it is taken for; his "belay that" takes it back as any word of his."""
    from freesail.agents import tools
    from freesail.world import leave

    change = _his_word(ship, agent, words)
    name = agent.station.name
    again = _allow_again(ship, agent, [order])
    if tools.may_give(_hull_of(ship), name, order):
        # the officer's already, and nothing to say of it; but where a no of his stood, that
        note = f"The {name} may {order} again, by the captain's word." if again else ""
        return change._replace(note=note)
    stands = _kept(agent)
    if any(x.text == order for x in stands):
        return change  # his leave for it already, and for more than once
    n = len(agent.bidden) - 1
    _keep(agent, [*stands, leave.Leave(n, order, once=True)])
    agent.ordered = [*agent.ordered, n]
    return change._replace(
        note=f"The captain's yes is taken for leave to the {name} to {order}, this once."
    )


def leave_used(world: Any, actor: str, text: str) -> None:
    """An order given by a station: the leave he had for it by a plain yes, which was for once, is
    spent. For play and replay alike (`World.submit`)."""
    from freesail.agents.harness import holder_of
    from freesail.orders import grammar as imperative
    from freesail.orders.errors import OrderError
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    held = holder_of(world, str(actor).split(" (", 1)[0].removeprefix("the "))
    agent = getattr(held, "agent", None)
    if not any(x.once for x in _kept(agent)):
        return
    ship, vocab = world.ship, load_vocabulary()
    try:
        order = imperative.parse(ship, text, vocab)
    except OrderError:
        order = None
    kept = [x for x in _kept(agent) if not (x.once and leave.covers(ship, vocab, [x], text, order))]
    _keep(agent, kept)


def whom_he_means(ship: Any, agent: Any, words: str) -> str:
    """The captain's words to a station with "send for him" made "send for Mr Harvey": the person
    last named before it, in the same words or in the talk between the two. The line that answers
    him says the name, and he sees whom he has been taken to mean. His words as they were, where
    nobody has been named."""
    said = _SEND_FOR_HIM.search(str(words or ""))
    people = getattr(_hull_of(ship), "people", None) if said is not None else None
    if said is None or people is None:
        return words
    mine = str(getattr(getattr(agent, "station", None), "name", "") or "")
    me = people.holder(mine) if mine else None
    aboard = [*people.people, *people.registry.aboard(people.hull_id)]
    others = [p for p in aboard if p is not me and p is not people.captain]
    between = (
        _said_in(e)
        for e in _talk(ship)
        if mine in [(e.data or {}).get(k) for k in ("station", "speaker", "to")]
    )
    for text in (words[: said.start()], *between):
        named = _named_last(others, text, said["who"].lower())
        if named:
            whom = f" and {said['send']} ".join(p.name for p in named)
            return f"{words[: said.start('who')]}{whom}{words[said.end('who') :]}"
    return words


def _named_last(persons: Any, text: str, who: str) -> list[Any]:
    """Of these persons the one named last in the words, by name, surname or post, whom "him" or
    "her" may be; for "them", all that they name, in their order."""
    from freesail.world.geo import _name_words

    said = " ".join(_name_words(text))
    named: dict[str, tuple[int, Any]] = {}
    for p in persons:
        name = _name_words(p.name)
        title = name[0] if name else ""
        if title in {"her": _HIS_TITLES, "him": _HER_TITLES}.get(who, ()):
            continue
        bare = [w for w in name if w not in (*_HER_TITLES, *_HIS_TITLES)]
        forms = {" ".join(name), " ".join(bare), *(f"{title} {w}" for w in bare), *bare[-1:]}
        if p.role:
            forms.add(f"the {p.role}")
        ends = [m.end() for f in forms if f for m in re.finditer(rf"\b{re.escape(f)}\b", said)]
        if ends:
            named[p.name] = (max(ends), p)
    order = [p for _, p in sorted(named.values(), key=lambda x: x[0])]
    return order if who == "them" else order[-1:]


def take_back_held_over(
    ship: Any, agent: Any, words: str, speaker: dict[str, str] | None = None
) -> str:
    """The captain's word to a station that nobody is at, heard against what is held over for the
    model that was (`AgentState.held_over`): what it takes back of his leave is ended, and what it
    bounds ("tack ship only by day") is bounded, as with an officer there. It gives nothing new,
    since nobody is there to be told; but it counts as his last word, which "belay that" is said
    of. Returns what it changed, in words, "" for nothing."""
    if not agent.held_over:
        return ""
    was, noes = {x.text: x for x in _kept(agent)}, _forbidden(agent)
    change = keep_captains_word(ship, agent, words, speaker)
    agent.forbidden = [*noes, *(x for x in _forbidden(agent) if x not in noes)]
    now = []
    for x in _kept(agent):
        old = was.get(x.text)
        if x.text not in change.given:
            now.append(x)
        elif old is not None:
            now.append(x if x.rest and x.rest != old.rest else old._replace(n=x.n))
    _keep(agent, now)
    ended = change._replace(given=()).words(agent.station.name)
    return " ".join(x for x in (ended, _bounded(was, now)) if x)


def bound_held_over(ship: Any, agent: Any, grant: Any, said: str) -> str:
    """`you may <said>` to a station that nobody is at: the leave held over for the same order takes
    the bound he now puts to it, or is ended where he says no leave by it ("when I give the word"),
    as with an officer there. Returns what it changed, in words; "", and nothing changed, for a
    leave that none held over is for, or that puts no new bound to it."""
    if not agent.held_over:
        return ""
    fields = ("bidden", "leaves", "ordered", "heard_upto", "forbidden")
    kept = {k: getattr(agent, k, None) for k in fields}  # (an older checkpoint lacks the last)
    was = {x.text: x for x in _kept(agent)}
    given = allow_by_name(ship, agent, grant, said)
    now = _kept(agent)
    bounded = _bounded(was, now)
    gone = [x for x in was if x not in {y.text for y in now}]
    if given is None and gone:
        return f"The captain's word to {'; '.join(gone)} is taken back."
    if not bounded:
        for k, v in kept.items():
            setattr(agent, k, v)
        return ""
    return bounded


def _bounded(was: dict[str, Any], now: list[Any]) -> str:
    """The leaves that stood and have a bound that they had not, in words."""
    return " ".join(
        f"The captain's word to {x.text} stands now as he last said it: {x.text} {x.rest}."
        for x in now
        if x.text in was and x.rest and x.rest != was[x.text].rest
    )


def _his_word(ship: Any, agent: Any, words: str) -> Any:
    """A word of his own captain's heard, and what it gives leave for or ends kept."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    if not hasattr(ship, "parts") or not _gives_orders(agent):
        # a point ship, whose grammar knows no order to be read; or a watcher, who gives none
        agent.bidden = [*captains_words(agent), words]
        return leave.Change((), ())
    before = leaves_of(ship, agent)
    n = len(captains_words(agent))
    stands, agent.ordered, change = _heard(ship, load_vocabulary(), before, agent.ordered, n, words)
    _keep(agent, stands)
    agent.bidden, agent.heard_upto = [*captains_words(agent), words], n + 1
    note = _forbid(ship, agent, leave.forbidden_in(ship, load_vocabulary(), words))
    _allow_again(ship, agent, change.given)
    return change._replace(note=note) if note else change


# -- what he has said no to ------------------------------------------------------------------


def _his_no(ship: Any, agent: Any, words: str, speaker: Any) -> Any:
    """The captain's "no" to what the officer last said to him (the lead's ruling of 1 January
    2027): it answers that, and takes back nothing else. Where leave was asked, the thing is
    forbidden until he says otherwise, and the leave he gave it by a yes is ended. None where his
    words are no "no", or the officer's were neither an asking nor a question."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    vocab = load_vocabulary()
    if not hasattr(ship, "parts") or not _gives_orders(agent) or agent.released:
        return None
    if not leave.is_plain_no(words):
        return None
    _last, before = _his_last_words(ship, agent, speaker)
    if before is None or _past(ship, agent, before):
        return None
    said = _said_in(before)
    one = leave.the_one_asked(ship, vocab, said)
    asked = [one] if one else leave.orders_asked(ship, vocab, said)
    if not asked:
        # "is it too dark to tack ship?", "no": an answer, and of no leave
        return _his_word(ship, agent, words) if (before.data or {}).get("question") else None
    once = [x for x in _kept(agent) if x.once]
    back = [x for x in once if any(leave.is_forbidden(ship, vocab, a, x.text) for a in asked)]
    _keep(agent, [x for x in _kept(agent) if x not in back])
    agent.ordered = [n for n in agent.ordered if n not in {x.n for x in back}]
    note = _forbid(ship, agent, asked)
    change = _his_word(ship, agent, words)
    ended = (*change.ended, *(x.text for x in back if x.text not in change.ended))
    return change._replace(ended=ended, note=" ".join(x for x in (note, change.note) if x))


def _forbid(ship: Any, agent: Any, orders: Any) -> str:
    """These orders forbidden the station until the captain says otherwise. Returns what is to be
    said of it to them both, where the officer might have given one of them as things stood: with
    the general authority, or by name, "no" forbade nothing and nobody was told."""
    from freesail.agents import tools
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    # to call the captain is never shut: with breakers ahead, he would sleep on by his own word
    orders = [x for x in orders if not leave.calls_the_captain(ship, load_vocabulary(), x)]
    name = str(agent.station.name)
    his = [x for x in orders if tools.may_give(_hull_of(ship), name, x)]
    agent.forbidden = [*(x for x in _forbidden(agent) if x not in orders), *orders]
    if not his:
        return ""
    what = " or ".join(his)
    agent.notices.append(f"The captain has said no: you are not to {what} until told otherwise.")
    return f"The {name} is not to {what} until the captain says otherwise."


def _forbidden(agent: Any) -> list[str]:
    return list(getattr(agent, "forbidden", None) or ())


def said_no_to(ship: Any, agent: Any, text: str) -> str:
    """The order that the captain has said no to, where this is that order; "" where it is not."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    if not _forbidden(agent) or not hasattr(ship, "parts"):
        return ""
    vocab = load_vocabulary()
    return next((x for x in _forbidden(agent) if leave.is_forbidden(ship, vocab, x, text)), "")


def _allow_again(ship: Any, agent: Any, given: Any) -> bool:
    """What he now gives leave for is forbidden no longer. Whether any of it was."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    vocab, stands = load_vocabulary(), _forbidden(agent)
    if not stands or not given:
        return False
    # a no is ended by leave for an order that it would shut: that to the royals by `make all sail`,
    # and that to making all sail not by the jib
    agent.forbidden = [
        x for x in stands if not any(leave.is_forbidden(ship, vocab, x, g) for g in given)
    ]
    return len(agent.forbidden) < len(stands)


def allow_by_name(ship: Any, agent: Any, grant: Any, said: str) -> Any:
    """`you may <said>`: his word like any other, with the grant beside the order it gives. An
    earlier grant of the same thing gives place. Returns what else the word changed; None where it
    is no leave ("when I give the word"), and ends what stood of it."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    word = f"you may {said}"
    change = _his_word(ship, agent, word)
    if hasattr(ship, "parts"):
        try:
            heard = leave.orders_in(ship, load_vocabulary(), word)
        except Exception:  # noqa: BLE001  (as `_heard`: a word that cannot be read is no leave)
            return None
        if not any(h is not None and h.gives for h in heard) and leave.barred(word):
            return None
    n = len(agent.bidden) - 1
    text = " ".join(str(said).lower().split())
    _allow_again(ship, agent, [text])

    def place(x: Any) -> bool:
        if x.grant is None or x.n == n or x.grant.verb != grant.verb:
            return False
        return x.grant.key == grant.key if grant.key else not x.grant.key and x.text == text

    gives_place = [x for x in _kept(agent) if place(x)]
    _keep(agent, [x for x in _kept(agent) if x not in gives_place])
    stands = _kept(agent)
    mine = [k for k, x in enumerate(stands) if x.n == n]
    if mine:
        stands[mine[0]] = stands[mine[0]]._replace(grant=grant)
        _keep(agent, stands)
        return change
    # an order the reading makes nothing of by itself ("you may steer", and no course said)
    _keep(agent, [*stands, leave.Leave(n, text, (), "", grant)])
    if n not in agent.ordered:
        agent.ordered = [*agent.ordered, n]
    return change


def disallow_by_name(ship: Any, agent: Any, grant: Any, said: str, gone: Any = ()) -> Any:
    """`you may not <said>`: every leave for it ended, whichever word of his gave it: the grants
    `gone` (of the same place or person), with all else that their words gave; the order whole,
    where he names no thing of it; else what is of the same thing, or that part of it. Returns it
    (`leave.Change`), each leave ended in its grant's words where it had one; None, and nothing
    changed, where no leave of his was for it."""
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    before = leaves_of(ship, agent)
    fields = ("bidden", "leaves", "ordered", "heard_upto", "forbidden")
    kept = {k: getattr(agent, k, None) for k in fields}  # (an older checkpoint lacks the last)
    words = {x.n for x in before if x.grant is not None and x.grant in gone}
    left = [x for x in before if x.n not in words]
    if hasattr(ship, "parts") and not (grant.key or grant.words):
        left = leave.without(ship, load_vocabulary(), left, grant.verb, said)
    _keep(agent, left)
    change = _his_word(ship, agent, f"you may not {said}")
    now = {x.text for x in _kept(agent)}
    ended = [x for x in before if x.text not in now]
    if not ended and not change.less and not change.note:
        for k, v in kept.items():
            setattr(agent, k, v)
        return None
    return change._replace(ended=tuple(x.grant.said() if x.grant else x.text for x in ended))
