"""The hail, and the voice between ships (spec M7 §4; package 71; R-17;
`docs/design/Design-Signals.md`; the tables in `data/captains/hail.yaml`).

Within hail (`ships.HAIL_NM`, four cables) a ship is spoken by the speaking trumpet: the
words are a line of the speaker's log (`hail.made`), a line heard on the other ship's deck
(`hail.heard`, urgent, so a station there wakes), and the answer comes by her body:

- **the rules captain** answers by table (`answer_by_table`): the standard questions
  recognised in the words (what ship, whence, whither, cargo, news, the captain, the days
  out, heave to), each answered from her truth in the period's form by her role and her
  nation; a privateer under false colours lies by the merchant's table under the flag she
  shows, with a name and a port of that nation drawn under the seed; a demand to heave to
  is obeyed, declined or run from by her stance;
- **a model** at the other captain's station hears the words in his sample and answers
  with his own `say to the <hailer>: <words>`; nothing answers by table while his seat is
  live (`model_holds_her`);
- **the player** types the hail and hears the answer on his deck (`hail.answered`); a
  rules captain's hail of him is answered by `say to her: ...` and read by the table's
  nation words (`nation_in_words`), which recognises him to that captain.

Between two rules captains the standard exchange is written once (`exchange_words`) in
each one's words for the other. The hail is the first order of a search: "heave to, I am
sending a boat" from a King's ship is obeyed by a merchantman not at war with her; the
boat and the search are the director's scene and 63's.
"""

from __future__ import annotations

import random
import re
import zlib
from functools import cache
from pathlib import Path
from typing import Any

import yaml

from freesail import units
from freesail.core.events import Severity
from freesail.orders.errors import OrderError

__all__ = [
    "HAIL_PATH",
    "answer_by_table",
    "exchange_words",
    "hail_order",
    "hailed_by",
    "her_words",
    "nation_in_words",
    "questions_in",
    "standard_hail",
    "talk_with",
]

HAIL_PATH = Path(__file__).resolve().parents[2] / "data" / "captains" / "hail.yaml"


@cache
def _table() -> dict[str, Any]:
    return yaml.safe_load(HAIL_PATH.read_text(encoding="utf-8")) or {}


def standard_hail(role: str) -> str:
    return str((_table().get("standard_hail") or {}).get(role) or "What ship is that?")


def questions_in(words: str) -> list[str]:
    """The questions a hail asks, in the table's kinds; 'what ship' when none is asked
    (the hail itself)."""
    low = " ".join(str(words or "").lower().replace("?", " ").split())
    found: list[str] = []
    for kind, phrases in (_table().get("questions") or {}).items():
        if any(p in low for p in phrases) and kind not in found:
            found.append(str(kind))
    return found or ["what ship"]


def nation_in_words(nations: Any, words: str) -> str | None:
    """The nation a hail's answer names ('His Majesty's cutter', 'the Nancy of Guernsey',
    'the French national brig'), or None: the hearer's reading of a stranger's words."""
    low = " ".join(str(words or "").lower().split())
    if not low or nations is None:
        return None
    if "his majesty" in low or "king's" in low or "royal navy" in low:
        return "britain"
    if "catholic majesty" in low:
        return "spain"
    if "danish majesty" in low:
        return "denmark"
    if "most faithful" in low:
        return "portugal"
    if "united states" in low or "american" in low:
        return "united-states"
    if "batavian" in low or "dutch" in low:
        return "batavian-republic"
    if "french" in low or "republic" in low or "emperor's" in low or "national" in low:
        return "france"
    for n in nations.nations.values():
        if n.adjective.lower() in low or n.name.lower() in low:
            return n.id
    ports = _table().get("ports") or {}
    for nid, names in ports.items():
        if any(f"of {p.lower()}" in low for p in names):
            return str(nid)
    return None


# ---------------------------------------------------------------------------
# The order
# ---------------------------------------------------------------------------


def hail_order(world: Any, who_words: str, words: str) -> tuple[str, str, dict[str, Any]]:
    """`hail her`, `hail the brig: what ship is that?`, `say to the Nancy: heave to`."""
    from freesail.world.ships import HAIL_NM

    vessel = _addressee(world, who_words)
    if vessel is None:
        # the strangers' words given, as the lookout's refusal gives them (package 97's tidy:
        # the words promised a list and gave none)
        lookout = getattr(world, "lookout", None)
        if lookout is not None:
            raise OrderError(lookout.sail_refusal(who_words, float(world.ship.heading), world))
        from freesail.world.lookout import quoted_words

        raise OrderError(f"Nothing in sight answers to {quoted_words(who_words)!r}.")
    here = getattr(world, "position", None)
    if here is None:
        raise OrderError("She sails alone: nobody to hail.")
    from freesail.world.geo import bearing_and_distance

    _, distance = bearing_and_distance(here, vessel.position)
    cables = distance / units.CABLE
    if distance > HAIL_NM * units.NAUTICAL_MILE:
        raise OrderError(
            f"She is beyond hail, {cables:.1f} cables off; within four cables she may be "
            "spoken by the trumpet."
        )
    from freesail.world.service import service_role

    # her captain's role, else her service's (her papers first; package 121)
    role = service_role(world)
    said = " ".join(str(words or "").split()).strip(" '\"") or standard_hail(role)
    tick = int(world.clock.tick)
    who = _words_for(world, vessel)
    text = f"Hailed {who} by the trumpet: '{said}'"
    world.record(
        Severity.NOTABLE,
        "hail.made",
        text + ".",
        data={"id": vessel.id, "words": said, "questions": questions_in(said)},
    )
    _spoken(world, vessel)
    answer = deliver(world, vessel, said, tick)
    if answer is None:
        return (
            "hail.made",
            text + ". She has not yet answered.",
            {"id": vessel.id, "words": said, "level": 1, "answered": False},
        )
    return (
        "hail.answered",
        f"{text}. {_cap(who)} answers: '{answer}'",
        {"id": vessel.id, "words": said, "answer": answer, "level": 1, "answered": True},
    )


def _addressee(world: Any, who_words: str) -> Any:
    sea = getattr(world, "vessels", None)
    if sea is None:
        return None
    w = " ".join(str(who_words or "").lower().split())
    for article in ("the ", "an ", "a "):
        if w.startswith(article):
            w = w[len(article) :]
            break
    own = _own_id(world)  # her own body is on the sea (package 84, step 7) and no addressee
    candidates = [
        v
        for v in getattr(sea, "vessels", []) or []
        if not getattr(v, "done", False) and str(v.id) != own
    ]
    here = getattr(world, "position", None)
    if here is None:
        return None
    from freesail.world.geo import bearing_and_distance

    def near(v: Any) -> float:
        return bearing_and_distance(here, v.position)[1]

    # the sails in sight first (the model officer's second point: 'the lugger' at three
    # cables from a dismasted lugger in sight resolved to a far lugger on the world's sea):
    # a rig word or a description is matched among the sails the lookout has in sight,
    # and only a name reaches beyond them; a mark in sight that answers to the words (a
    # wreck, a hulk) is said to be no sail
    seen = getattr(getattr(world, "lookout", None), "_sails_seen", None) or {}
    pool = [
        v
        for v in candidates
        if f"sail:{v.id}" in seen or v.id in seen or _has_hailed_us(world, v, near(v))
    ]
    if w in ("her", "him", "them", "stranger", "sail", "chase", "enemy", "vessel", "ship"):
        battery = (getattr(world.ship, "extra", None) or {}).get("battery")
        target = getattr(battery, "target", None) if battery is not None else None
        if target is not None:
            for v in candidates:
                if v.id == target:
                    return v
        return min(pool, key=near) if pool else None
    from freesail.world.lookout import sail_known_as
    from freesail.world.ships import name_hidden

    known = sail_known_as(world, who_words)
    if known is not None and str(known.id) != own:
        return known
    for v in candidates:
        if v.name.lower() in (w, who_words.strip().lower()) and not name_hidden(str(v.id)):
            return v
    by_kind = [v for v in pool if w in (v.kind.lower(), v.kind.lower().removeprefix("a "))]
    if not by_kind:
        by_kind = [v for v in pool if w in str(v.what or "").lower() or w in v.kind.lower()]
    if by_kind:
        return min(by_kind, key=near)
    # the sail as the lookout names her (package 95): her quarter, her bearing, her distance
    # and the words made out of her, among the sails in sight
    lookout = getattr(world, "lookout", None)
    seen_sail = lookout.sail_named(who_words, world) if hasattr(lookout, "sail_named") else None
    if seen_sail is not None:
        for v in candidates:
            if str(v.id) == str(seen_sail.feature.modern):
                return v
    mark = _mark_in_sight(world, w)
    if mark is not None:
        raise OrderError(
            f"{mark[:1].upper()}{mark[1:]} is in sight, but she is no sail to answer a hail: "
            "nobody is aboard her to speak."
        )
    found = sea.find(who_words.strip()) if hasattr(sea, "find") else None
    return found if found is not None and str(found.id) != own else None


def _has_hailed_us(world: Any, vessel: Any, distance: float) -> bool:
    """Whether the sail has hailed this deck and lies within hail yet: her voice has
    reached it, whether or not the masthead has reported her (the owner's second test,
    2026-10-31: a model at the Raven's captain's station, hailed by 'the ship', answered
    `hail the ship` three ticks later and was told nothing in sight answered to it)."""
    from freesail.world.ships import HAIL_NM

    pending = (getattr(world.ship, "extra", None) or {}).get("hail_pending") or {}
    if str(pending.get("from") or "") != str(vessel.id):
        return False
    return distance <= HAIL_NM * units.NAUTICAL_MILE


def _mark_in_sight(world: Any, words: str) -> str | None:
    """A mark or a danger in sight (a wreck, a hulk, a point of interest the world put on
    the sea) whose name or description carries the words: its words, or None."""
    lookout = getattr(world, "lookout", None)
    for s in getattr(lookout, "sightings", None) or []:
        if getattr(s, "seen_as", "") not in ("mark", "danger"):
            continue
        feature = getattr(s, "feature", None)
        text = " ".join(
            str(getattr(feature, a, "") or "") for a in ("name", "description", "kind")
        ).lower()
        if words and words in text:
            return str(getattr(feature, "name", "") or getattr(feature, "description", "") or words)
    return None


def _words_for(world: Any, vessel: Any) -> str:
    lookout = getattr(world, "lookout", None)
    if lookout is not None:
        try:
            name = lookout.sail_name(f"sail:{vessel.id}", "")
            if name:
                return name
        except Exception:  # noqa: BLE001
            pass
    return f"the {vessel.kind.removeprefix('a ')}"


def _spoken(world: Any, vessel: Any) -> None:
    """A sail hailed is spoken: a stranger no more to both (the lookout's flag, the
    brains' `spoken_ids`)."""
    vessel.spoken = True
    vessel.hailed = True
    brain = getattr(vessel, "brain", None)
    own = _own_id(world)
    if brain is not None:
        brain.spoken_ids.add(own)
    captain = getattr(world, "captain", None)
    ids = getattr(captain, "spoken_ids", None)
    if isinstance(ids, set):
        ids.add(str(vessel.id))
    other = getattr(vessel, "crew", None)
    if other is not None and getattr(other, "shape", "") == "full":
        pc = getattr(other, "captain", None)
        pids = getattr(pc, "spoken_ids", None)
        if isinstance(pids, set):
            pids.add(own)


def _own_id(world: Any) -> str:
    from freesail.world.signals import own_id

    return own_id(world)


# ---------------------------------------------------------------------------
# Delivering the hail and the answer by her body
# ---------------------------------------------------------------------------


def answer_wanted(world: Any) -> str:
    """What a deck hailed in doubt under colours not her own is told besides the words (package
    136, the lead's item 5 and word of 11 December, 14:28): that an answer is wanted, by when
    (the hailer's five minutes from the hail, `signalling.HAIL_WAIT_S`), and what a man of war
    makes of silence. Under her own colours, or none, her officer of the watch answers at once
    (`officer_answers`) and nothing is wanted of the deck."""
    from datetime import timedelta

    from freesail.world.signalling import HAIL_WAIT_S

    when = world.clock.ship_time + timedelta(seconds=HAIL_WAIT_S)
    return (
        f"an answer is wanted by {when.strftime('%H:%M')} ('say to her: ...'): a man of war "
        "that gives none is taken for an enemy"
    )


def deliver(world: Any, vessel: Any, said: str, tick: int, doubt: bool = False) -> str | None:
    """The hail heard on the other ship, and her answer: by table when the rules have
    her, None when a model holds her captain (the words go to his sample and he answers
    with `say to`). Her hull is asked whatever its shape (package 82b, item 3): a far hull
    a model holds hears the hail in her log as a full one does, and the table answers only
    a ship nobody holds. A hail of doubt (package 136: a man of war under the hailer's colours
    who has not answered his private signal) sends for her captain where he is asleep or below
    (`send_for_the_captain`), and under her own colours, or none, her officer of the watch
    answers it at once and truly, whoever commands her (`officer_answers`; the lead's word of
    11 December, 14:28). Under colours not her own (`under_false_colours`) it is said with the
    answer it wants and by when (`answer_wanted`), her book makes no answer, and the answer is
    "" (none made) where the rules have her, None where a model or the player holds her. The
    hailed ship's captain reads the hailer's own words for his nation where he holds the hailer
    in doubt (`_read_hailer`): a `say to her` answering a hail of doubt is read so."""
    hailer = _own_id(world)
    hailer_words = _hailer_words(world, vessel)
    heard = f"{_cap(hailer_words)}, within hail, hails us: '{said}'"
    _read_hailer(world, vessel, hailer, said)
    crew = getattr(vessel, "crew", None)
    full = crew is not None and getattr(crew, "shape", "") == "full"
    held = crew is not None and not full and model_holds_her(crew)
    other_world = crew if (full or held) else None
    if other_world is not None:
        false = doubt and under_false_colours(vessel, other_world)
        if false:
            heard += f"; {answer_wanted(other_world)}"
        manned = somebody_has_her_deck(other_world)  # as the hail comes, before the line of it
        other_world.record(
            Severity.URGENT,
            "hail.heard",
            heard + ".",
            data={"id": hailer, "words": said, "questions": questions_in(said)},
        )
        _stations_hear(other_world, heard)
        if doubt and not false:
            answer = officer_answers(world, vessel, said, other_world)
            send_for_the_captain(other_world, heard)
            if model_holds_her(other_world):
                _remember(other_world, hailer, said, tick)  # her captain may say more
        else:
            if doubt:
                send_for_the_captain(other_world, heard)
            if model_holds_her(other_world):
                _remember(other_world, hailer, said, tick)
                answer = deck_answers(world, vessel, said, other_world, heard, manned)
                if answer is None:
                    return None
            elif false:
                return ""  # her book makes no answer under colours not her own
            else:
                answer = answer_by_table(world, vessel, said, other_world=other_world)
                other_world.record(
                    Severity.NOTABLE,
                    "hail.answered",
                    f"Answered {hailer_words}'s hail: '{answer}'.",
                    data={"id": hailer, "words": said, "answer": answer, "own": True},
                )
    else:
        if doubt and under_false_colours(vessel, None):
            _story_of(vessel, tick, f"hailed by {hailer_words}: '{said}'; made no answer")
            return ""
        answer = answer_by_table(world, vessel, said, other_world=None)
        story = list(getattr(vessel, "story", ()) or ())
        story.append((tick, f"hailed by {hailer_words}: '{said}'; answered '{answer}'"))
        vessel.story = tuple(story[-20:])
    world.record(
        Severity.NOTABLE,
        "hail.answered",
        f"{_cap(_words_for(world, vessel))} answers the hail: '{answer}'.",
        data={"id": vessel.id, "words": said, "answer": answer, "own": False},
    )
    _read_answer(world, vessel, answer)
    return answer


def under_false_colours(vessel: Any, other_world: Any = None) -> bool:
    """Whether the colours she shows are not her own (package 136; the lead's word of 11
    December): at the hail of doubt, a rules captain's ship answers by her book at once only
    under her own colours; under false colours she makes no answer (she cannot pass the hail,
    and will not give herself up to it), and is an enemy by the hail unanswered when its five
    minutes are out. Every other hail is answered as before: a privateer under false colours
    lies by the merchant's table (package 71)."""
    from freesail.world.signals import colours_of

    body = other_world.ship if other_world is not None else vessel
    colours = colours_of(body)
    if colours.state == "false":
        return True
    own = str(getattr(vessel, "nation", "") or "")
    return bool(colours.shows and colours.nation and own and colours.nation != own)


def somebody_has_her_deck(world: Any) -> bool:
    """Whether a person somebody holds is awake on her deck to answer a hail: her captain (whose
    station a model or the player holds: `model_holds_her`), or an officer of the watch whose
    station is held. Below, asleep, out of her or in the boat, he is not (the lead's word, nudge
    516: "the officer of the watch answers with the ship's name for a player asleep, below or out
    of the ship"). A hull with no muster of her own (a boat) is her people's as before."""
    from freesail.agents.watches import held_officers
    from freesail.world import knowledge, reports

    people = reports._people(world)
    if people is None:
        return True

    def awake_on_deck(person: Any) -> bool:
        if person is None or getattr(person, "dead", False):
            return False
        if not reports._aboard_here(world, person) or knowledge.is_asleep(world, person):
            return False
        return str(people.effective_place(person) or "deck") in reports._SEES_THE_DECK

    if awake_on_deck(people.captain):
        return True
    stations = getattr(world, "stations", None)
    return any(awake_on_deck(stations.holder(h.station.name)) for h in held_officers(world))


def deck_answers(
    world: Any,
    vessel: Any,
    said: str,
    other_world: Any,
    heard: str,
    manned: bool,
    record: Any = None,
) -> str | None:
    """**The deck answers for a captain who is not awake on it** (carried fault 320; the lead's
    word, nudge 516): a hail to a ship whose captain a model or the player holds, with none of
    those they hold awake on her deck, is answered by her officer of the watch with her name and
    no more (`hail.yaml`, `deck`): he heaves to for nobody, moves no sail, and tells neither
    voyage nor cargo. None where the answer is left to a person: one somebody holds is awake on
    her deck, or she shows colours not her own, and nobody but her captain gives a lie for her.
    Her captain is sent for by the rules' officer, as for any urgent line of the deck; where the
    officer's station is held too, and its holder is not on deck, by the deck itself. `manned`:
    whether somebody had her deck (`somebody_has_her_deck`) **as the hail came**, asked before its
    urgent line is written: the line may wake a sleeper and bring him up, and the officer has
    answered by then."""
    from freesail.world import reports

    if manned:
        return None
    if reports._officer_held(other_world):
        send_for_the_captain(other_world, heard)
    if under_false_colours(vessel, other_world):
        return None
    return officer_answers(world, vessel, said, other_world, name_only=True, record=record)


def officer_answers(
    world: Any,
    vessel: Any,
    said: str,
    other_world: Any,
    name_only: bool = False,
    record: Any = None,
) -> str:
    """The hail of doubt answered from her deck by her officer of the watch, at once and truly,
    whoever commands her: her rules captain, a station seated at his place, or the player (the
    lead's word of 11 December, 14:28: "What ship is that?" is answered from the deck by whoever
    has it; no officer waits for the captain to say the ship's own name). Said on her log as his
    ("Mr Rees answers the hail: 'His Majesty's ship Amazon.'"); her captain is sent for all the
    same (`send_for_the_captain`) and may say more. Only under her own colours or none: under
    colours not her own she makes no answer unless her captain gives one. The words are her
    book's for her true name (`answer_by_table`: no lie is told under her own colours). The
    hailer reads them as any answer (`deliver`, `_read_answer`). `name_only`: the words are her
    name and no more, at a hail in no doubt (`deck_answers`). `record` writes the line where it is
    not written on her log at once (`player_hailed`)."""
    from freesail.world.reports import _officer_held, officer_words

    answer = answer_by_table(world, vessel, said, other_world=other_world, name_only=name_only)
    # the officer's station held, and its holder asleep or below: whoever has the deck
    who = "the deck" if name_only and _officer_held(other_world) else officer_words(other_world)
    (record or other_world.record)(
        Severity.NOTABLE,
        "hail.answered",
        f"{_cap(who)} answers the hail: '{answer}'.",
        data={"id": _own_id(world), "words": said, "answer": answer, "own": True, "by": who},
    )
    return answer


def send_for_the_captain(other_world: Any, heard: str) -> bool:
    """Her captain sent for at the hail of doubt, asleep or below (`reports.send_for_the_captain`;
    the lead's word of 11 December: the hail of doubt wakes the station that commands her
    wherever it is, in the deck's words)."""
    from freesail.world import reports

    try:
        return reports.send_for_the_captain(other_world, heard, "hail.heard")
    except Exception:  # noqa: BLE001 - a hull with no muster has nobody to send for
        return False


def _story_of(vessel: Any, tick: int, words: str) -> None:
    story = list(getattr(vessel, "story", ()) or ())
    story.append((tick, words))
    vessel.story = tuple(story[-20:])


def _hailer_words(world: Any, vessel: Any) -> str:
    """The hailer in the hailed ship's words: her lookout's name for him, else his rig."""
    crew = getattr(vessel, "crew", None)
    other = crew if crew is not None and getattr(crew, "shape", "") == "full" else None
    own = _own_id(world)
    if other is not None:
        lookout = getattr(other, "lookout", None)
        if lookout is not None:
            try:
                name = lookout.sail_name(f"sail:{own}", "")
                if name:
                    return name
            except Exception:  # noqa: BLE001
                pass
    # his rig: his own vessel's on the sea (the player's ship one of them, package 84, step 7)
    sea = getattr(getattr(world, "parent", None) or world, "vessels", None)
    v = sea.get(own) if sea is not None else None
    kind = str(getattr(v, "kind", "") or "")
    return f"the {kind.removeprefix('a ')}" if kind else "a sail"


def _stations_hear(other_world: Any, line: str) -> None:
    try:
        from freesail.agents.harness import _stations_held
    except Exception:  # noqa: BLE001
        return
    for h in _stations_held(other_world):
        try:
            h.hear(line)
        except Exception:  # noqa: BLE001
            pass


def model_holds_her(other_world: Any) -> bool:
    """Whether a model (or the player) holds the other ship's captain, so that no table
    answers for her: a seat at her captain's station, held and not paused, or the player's own
    ship with no rules captain commanding. **The one rule of who holds her** (carried fault 346):
    the hail of doubt's (package 136, `signalling._answers_by_table`) and every other hail's read
    it here, by the marks the harness writes on her captain (`seated`, `station_paused`). Before
    it, this read the stations' list, where a station let go is kept, and a ship whose station was
    let go, or paused, answered no hail at all."""
    captain = getattr(other_world, "captain", None)
    if captain is not None and getattr(captain, "seated", False):
        # the mark stays while he is aboard another ship as a visitor, his station with him
        # (`gone_visiting`): out of his ship, his officer answers with her name (`deck_answers`)
        return not bool(getattr(captain, "station_paused", False))
    # the followed hull (`parent` None), whose prompt is the player's (package 84, step
    # 10; 82's §4: by the hull the player holds, which is the followed one)
    player = getattr(other_world, "parent", None) is None
    base = getattr(other_world, "world", other_world)
    is_players = other_world is getattr(base, "players", None)
    # `Captain.commands` is a property (the playtest of 2026-10-27: called as a method, the
    # TypeError was swallowed, and the player's ship answered every hail by table). The
    # player's ship alone (package 86's fold-in, the review's finding): a crewed ship whose
    # captain stands aside or holds by the director's hand is answered by the table as
    # before, for nobody else would answer her hail
    if captain is not None:
        return player and not getattr(captain, "commands", True)
    return player or is_players  # the player's ship with no rules captain at all


def captain_away(world: Any) -> Any:
    """Her captain where he is not aboard her, whoever holds him: aboard another ship, in a boat,
    or ashore; None where he is, and for a hull with no people to read."""
    from freesail.world.people import ABOARD_HOME

    try:
        man = world.people.captain
    except Exception:  # noqa: BLE001 - a hull with no muster has no captain to be away
        return None
    if man is None or getattr(man, "hull", None) in ("", ABOARD_HOME, _own_id(world)):
        return None
    return man


def gone_visiting(world: Any) -> Any:
    """Her captain where he is gone visiting, his station with him as a visitor's (package 82):
    aboard another ship, or in the boat home till he is on his own deck. None at home; in the boat
    out, his station his own yet; ashore from his own ship; or for a hull with no people."""
    from freesail.world.hulls import world_of
    from freesail.world.movement import harness_of, seat_of_person

    man = captain_away(world)
    if man is None:
        return None
    root = world_of(world) or world
    held = harness_of(root, man) or seat_of_person(root, man)
    return man if held is not None and getattr(held[1], "visiting", False) else None


def _remember(other_world: Any, hailer: str, said: str, tick: int) -> None:
    """The hail awaiting the model's answer, for `say to her`."""
    extra = getattr(other_world.ship, "extra", None)
    if extra is not None:
        extra["hail_pending"] = {"from": hailer, "words": said, "tick": tick}


def _read_answer(world: Any, vessel: Any, answer: str) -> None:
    """The hailer's captain reads the nation in the answer: recognised so (a liar's
    words are believed; the private signal and the shot are the tells)."""
    nations = getattr(world, "nations", None)
    nation = nation_in_words(nations, answer)
    captain = getattr(world, "captain", None)
    rec = getattr(captain, "recognised", None)
    if nation and isinstance(rec, dict):
        own = _own_nation(world)
        enemy = nations is not None and nations.at_war(nation, own)
        rec[str(vessel.id)] = {"nation": nation, "how": "the hail", "enemy": bool(enemy)}


def _read_hailer(world: Any, vessel: Any, hailer_id: str, said: str) -> None:
    """The hailed ship's judges read the hailer's nation in his words where they hold him in
    doubt by the private signal or for his silence at their hail (package 136, line 8): a
    station's or the player's `say to her: His Majesty's ship ...` answering a hail of doubt
    clears her, read as `_read_answer` reads an answer. Not after a shot by either (the lead's
    item 4: the clearing holds until a shot is fired)."""
    from freesail.world import relations as R
    from freesail.world import signalling

    root = R._root(world)
    nations = getattr(root, "nations", None)
    nation = nation_in_words(nations, said)
    if not nation or nations is None:
        return
    vid = str(getattr(vessel, "id", "") or "")
    if R.has_fired(root, hailer_id, vid) or R.has_fired(root, vid, hailer_id):
        return
    for judge in R._own_judges(root, vessel):
        rec = getattr(judge, "recognised", None)
        if not isinstance(rec, dict):
            rec = judge.recognised = {}
        known = rec.get(str(hailer_id)) or {}
        waiting = known.get("doubt") or known.get("how") == "the hail unanswered"
        if not waiting:
            # a challenge of his to the hailer still awaiting its reply (the lead's item 3: a
            # hail answered rightly before the signal's clock runs out clears her)
            try:
                c = signalling._locker(judge).challenges.get(str(hailer_id))
            except Exception:  # noqa: BLE001 - a judge with no locker of its own
                c = None
            waiting = isinstance(c, dict) and not c.get("verdict")
        if not waiting:
            continue
        own = signalling._own_nation(judge)
        enemy = nations.at_war(nation, own)
        rec[str(hailer_id)] = {"nation": nation, "how": "the hail", "enemy": bool(enemy)}


def _heard_from(other_world: Any, hailer_vessel: Any, said: str, tick: int, more: str = "") -> str:
    """The voice of a ship that has no log of her own to hail from (a far body's captain, or the
    words given for a captain nobody holds) heard on a crewed deck: the line on that deck's log
    (urgent, so that a held station wakes) and in its stations' next samples; the words of it."""
    lookout = getattr(other_world, "lookout", None)
    who = ""
    if lookout is not None:
        try:
            who = lookout.sail_name(f"sail:{hailer_vessel.id}", "")
        except Exception:  # noqa: BLE001
            who = ""
    if not who:
        kind = str(getattr(hailer_vessel, "kind", "") or "")
        who = f"the {kind.removeprefix('a ')}" if kind else "a sail"
    heard = f"{_cap(who)}, within hail, hails us: '{said}'{more}"
    other_world.record(
        Severity.URGENT,
        "hail.heard",
        heard + ".",
        data={"id": hailer_vessel.id, "words": said, "questions": questions_in(said)},
    )
    _stations_hear(other_world, heard)
    return heard


def hear_hail(
    other_world: Any, hailer_vessel: Any, said: str, tick: int, wanted: bool = True
) -> None:
    """A far rules captain's hail of doubt heard on a crewed deck (package 136, line 8; the
    lead's item 5 and words of 11 December): the line on her log (urgent, so that a held station
    wakes), with the answer wanted and by when where it is wanted of the deck (`wanted`: under
    colours not her own; under her own her officer answers it, `officer_answers`), her captain
    sent for where he is asleep or below (`send_for_the_captain`), the words heard by her
    stations, and the hail kept for her `say to her`, which the far captain reads
    (`_read_hailer`)."""
    heard = _heard_from(
        other_world,
        hailer_vessel,
        said,
        tick,
        f"; {answer_wanted(other_world)}" if wanted else "",
    )
    send_for_the_captain(other_world, heard)
    _remember(other_world, str(hailer_vessel.id), said, tick)


def talk_with(hull: Any, vessel: Any, within_s: int) -> list[tuple[str, int]]:
    """The hails between a hull and another ship in the last `within_s` seconds, by the hull's own
    log, oldest first: ("made", its tick) for each it made to her, ("heard", its tick) for each of
    hers it heard."""
    log = getattr(hull, "log", None)
    if log is None:
        return []
    since = int(hull.clock.tick) - int(within_s)
    out: list[tuple[str, int]] = []
    for i in range(len(log) - 1, -1, -1):
        e = log[i]
        if e.tick < since:
            break
        # the hail's own line, and not the order's after it, which says it again
        if e.kind in ("hail.made", "hail.heard") and e.actor == "sim":
            if str((e.data or {}).get("id") or "") == str(vessel.id):
                out.append((e.kind.removeprefix("hail."), int(e.tick)))
    return out[::-1]


def hailed_by(world: Any, vessel: Any, within_s: int) -> tuple[Any, bool] | None:
    """The hull that hailed her last within `within_s` seconds, by the ships' own logs, and
    whether it still waits for a word of hers (nothing heard of her since): whom the words given
    for her captain answer, and whether they are an answer (carried fault 346). None where no
    hull has hailed her."""
    from freesail.world.hulls import world_of

    root = world_of(world) or world
    best: tuple[int, Any, bool] | None = None
    for hull in (getattr(root, "hulls", None) or {}).values():
        talk = talk_with(hull, vessel, within_s)
        made = [i for i, (what, _tick) in enumerate(talk) if what == "made"]
        if made and (best is None or talk[made[-1]][1] > best[0]):
            best = (talk[made[-1]][1], hull, made[-1] == len(talk) - 1)
    return best[1:] if best is not None else None


def her_words(world: Any, vessel: Any, hearer: Any, said: str) -> None:
    """Her captain's words by the trumpet, spoken for him by the director while nobody holds him
    (`say as the captain of the Nancy: ...`; carried fault 346): heard on the hearer's deck as any
    hail is (`hail.heard`, urgent), read by the hearer's captain for his nation as any answer is,
    and kept for the hearer's own `say to her`; a line of her log, or of her far body's story."""
    from freesail.world.crews import her_log
    from freesail.world.hulls import world_of

    root = world_of(world) or world
    tick = int(root.clock.tick)
    sea = getattr(root, "vessels", None)
    other = sea.get(_own_id(hearer)) if sea is not None else None
    if other is not None:
        _read_hailer(root, other, str(vessel.id), said)
    _heard_from(hearer, vessel, said, tick)
    _remember(hearer, str(vessel.id), said, tick)
    name = str(getattr(getattr(hearer, "ship", None), "name", "") or "ship")
    her_log(root, vessel, f"Hailed the {name.removeprefix('the ')} by the trumpet: '{said}'.")


def _own_nation(world: Any) -> str:
    from freesail.world.signals import own_nation

    return own_nation(world)


# ---------------------------------------------------------------------------
# The answer by table
# ---------------------------------------------------------------------------


def answer_by_table(
    world: Any, vessel: Any, said: str, other_world: Any = None, name_only: bool = False
) -> str:
    """What the hailed ship's rules captain says to the words, by the table: her role,
    her nation and the colours she shows; a privateer under false colours lies. `name_only`: who
    she is, whatever was asked, by the table's `deck` (`deck_answers`)."""
    table = _table()
    brain = getattr(vessel, "brain", None)
    role = str(getattr(brain, "role", "") or "")
    if other_world is not None:
        role = str(getattr(getattr(other_world, "captain", None), "role", "") or role)
        if not role and getattr(other_world, "parent", None) is None:
            # the player's own ship hailed, her captain with no role: she answers as her
            # service (her papers first; package 121), not as a merchantman by default
            from freesail.world.service import service_role

            role = service_role(other_world)
    if not role and other_world is None:
        # a far ship with no captain yet (put on the sea and given no intent) answers as what
        # she is by her description, as her flags are read (`flags.shown_by`): a ship of the
        # line or a frigate is a King's ship and carries no cargo to answer "in ballast" for
        from freesail.world.brains import role_of_vessel

        role = role_of_vessel(vessel, getattr(brain, "intent", None))
    if not role:
        role = "merchant"
    from freesail.world.signals import colours_of

    colours = colours_of(vessel if other_world is None else other_world.ship)
    lying = role == "privateer" and colours.state == "false"
    shown = colours.nation if colours.shows else str(vessel.nation)
    kind_key = "lie" if lying else role
    answers = (table.get("answers") or {}).get(kind_key) or (table.get("answers") or {}).get(
        "merchant"
    )
    fills = _fills(world, vessel, role, shown if lying else str(vessel.nation), lying, other_world)
    hailer_world = world
    questions = ["what ship"] if name_only else questions_in(said)
    # the demand answered, and obeyed or run from, only when the words make it (2026-10-27:
    # every hail had her make all sail, "hailed to heave to; she will not")
    fills["heave_to"] = (
        _heave_to(world, vessel, role, other_world, hailer_world) if "heave to" in questions else ""
    )
    if name_only:
        deck = table.get("deck") or {}
        answers = {"what ship": deck.get(role) or deck.get("merchant")}
    out: list[str] = []
    for q in questions:
        template = str((answers or {}).get(q) or "")
        if not template:
            continue
        try:
            words = template.format(**fills)
        except (KeyError, IndexError):
            words = template
        out.append(words[:1].upper() + words[1:])  # each answer a sentence of its own
    return " ".join(out) if out else fills.get("name", "a ship")


def _fills(
    world: Any, vessel: Any, role: str, nation: str, lying: bool, other_world: Any
) -> dict[str, str]:
    table = _table()
    nations = getattr(world, "nations", None)
    rng = random.Random(zlib.crc32(f"hail:{vessel.id}:{nation}".encode()))
    ports = [str(p) for p in ((table.get("ports") or {}).get(nation) or ["the port"])]
    port = ports[rng.randrange(len(ports))]
    name = str(vessel.name or "")
    if lying:
        names = [str(n) for n in ((table.get("lies") or {}).get(nation) or ["Nancy"])]
        name = names[rng.randrange(len(names))]
    from freesail.world.ships import rigged

    # the navy's word for her is how she is rigged (`ships.rigged`): "His Majesty's ship", a ship
    # of the line among them
    kind = rigged(str(vessel.kind or "a ship")).removeprefix("a ")
    if "brig" in kind and "sloop" in str(vessel.description or ""):
        kind = "sloop"
    navy = str((table.get("navy") or {}).get(nation) or "the {kind} {name}").format(
        kind=kind, name=name
    )
    goal = str(getattr(vessel, "goal", "") or "")
    voyage, voyage_short, frm = _voyage_words(world, vessel, goal, port, lying)
    description = str(vessel.what or vessel.description or "")
    deep = "deep" in description or "laden" in description
    pool = (table.get("cargo") or {}).get("deep" if deep else "light") or ["in ballast"]
    cargo = str(pool[rng.randrange(len(pool))])
    captain = _captain_name(vessel, other_world, rng, nation)
    # a prize under her prize crew (package 74): her captor by his ship's name and her
    # prize master by his own, from her record, never from whoever stands at the hailing
    # prompt (the owner's play of 2026-11-09: "prize to Mr Ray's ship")
    prize = getattr(vessel, "prize", None)
    prize = prize if isinstance(prize, dict) else {}
    captor = str(prize.get("captor_name") or "her captor")
    if role == "prize-master" and prize.get("master"):
        captain = str(prize["master"])
    days = str(1 + rng.randrange(9))
    news = nations.wars_words() if nations is not None else "no news"
    return {
        "navy": navy,
        "name": name,
        "port": frm or port,
        "voyage": voyage,
        "voyage_short": voyage_short,
        "cargo": cargo,
        "captain": captain,
        "captor": captor,
        "days": days,
        "news": news[:1].upper() + news[1:],
        "kind": kind,
    }


def _voyage_words(
    world: Any, vessel: Any, goal: str, home: str, lying: bool
) -> tuple[str, str, str]:
    """('from Guernsey for Falmouth', 'For Falmouth', 'Guernsey') from her goal's words
    ('bound for Falmouth', 'trading Falmouth to the Lizard', 'cruising off the Lizard');
    a liar names a port of the nation she shows as her own."""
    low = goal.lower()
    m = re.search(r"trading\s+(.+?)\s+to\s+(.+)$", low)
    if m and not lying:
        a, b = _cap(m.group(1)), _cap(m.group(2))
        return f"from {a} for {b}", f"For {b}", a
    m = re.search(r"(?:bound|passage|sail)\s+(?:from\s+(.+?)\s+)?(?:for|to)\s+(.+)$", low)
    if m:
        b = _cap(m.group(2))
        a = _cap(m.group(1)) if m.group(1) and not lying else home
        return f"from {a} for {b}", f"For {b}", a
    m = re.search(
        r"(?:cruis\w+|patrol\w+|fish\w+|keep the station)\s+off\s+(.+?)(?:\s+within.*)?$", low
    )
    if m:
        if lying:  # a cruiser's errand is no merchantman's: a passage between two ports
            return f"from {home} for Falmouth", "For Falmouth", home
        return f"from {home}, cruising off {_cap(m.group(1))}", f"For {home}", home
    return f"from {home}", f"For {home}", home


def _captain_name(vessel: Any, other_world: Any, rng: random.Random, nation: str) -> str:
    if other_world is not None:
        captain = getattr(other_world, "captain", None)
        name = getattr(captain, "name", None)
        if name:
            return str(name)
    brain = getattr(vessel, "brain", None)
    name = getattr(brain, "name", None)
    if name and "captain" not in str(name).lower():
        return str(name)
    french = nation in ("france",)
    names = (
        ["Captain Leroux", "Captain Dubois", "Captain Marchand", "Captain Lefèvre"]
        if french
        else ["Captain Pender", "Captain Hoskin", "Captain Vosper", "Captain Bligh", "Captain Rowe"]
    )
    return names[rng.randrange(len(names))]


def _heave_to(world: Any, vessel: Any, role: str, other_world: Any, hailer_world: Any) -> str:
    """The demand to heave to, answered by her stance and performed when obeyed."""
    table = _table().get("heave_to") or {}
    nations = getattr(world, "nations", None)
    hailer_nation = _own_nation(hailer_world)
    from freesail.world.service import KINGS, PRIVATEER, papers_service

    # a neutral heaves to for a King's ship or a privateer (her letter of marque carried the
    # right to bring to and examine in war), not for a merchantman by her papers (package
    # 121); where her papers say nothing, her captain's role, and the player's own ship the
    # navy's as before
    papered = papers_service(hailer_world)
    if papered is not None:
        hailer_navy = papered in (KINGS, PRIVATEER)
    else:
        hailer_role = str(getattr(getattr(hailer_world, "captain", None), "role", "") or "")
        hailer_navy = (
            hailer_role in ("kings-ship", "cruiser", "commodore", "privateer")
            or getattr(hailer_world, "parent", None) is None
        )
    at_war = bool(nations is not None and nations.at_war(hailer_nation, str(vessel.nation)))
    if role in ("kings-ship", "cruiser", "commodore"):
        return str(table.get("declines") or "")
    if role == "privateer" or at_war or not hailer_navy:
        _make_sail(world, vessel, other_world)
        return str(table.get("runs") if role != "privateer" else table.get("privateer") or "")
    _heave_her_to(world, vessel, other_world)
    return str(table.get("obeys") or "")


def _heave_her_to(world: Any, vessel: Any, other_world: Any) -> None:
    if other_world is not None:
        captain = getattr(other_world, "captain", None)
        try:
            if captain is not None:
                captain.give("heave to", why="a King's ship's demand within hail")
                return
            other_world.submit("heave to", actor="captain", routine=True)
        except Exception:  # noqa: BLE001
            return
        return
    from freesail.world.signals import far_perform

    far_perform(getattr(world, "parent", None) or world, vessel, "heave to")


def _make_sail(world: Any, vessel: Any, other_world: Any) -> None:
    if other_world is not None:
        captain = getattr(other_world, "captain", None)
        try:
            if captain is not None:
                captain.give("make all sail", why="hailed to heave to; she will not")
        except Exception:  # noqa: BLE001
            return
        return
    from freesail.world.signals import far_perform

    far_perform(getattr(world, "parent", None) or world, vessel, "make all sail")


# ---------------------------------------------------------------------------
# Two rules captains
# ---------------------------------------------------------------------------


def exchange_words(world: Any, a: Any, b: Any) -> str:
    """The standard exchange between two far captains within hail, written once: a's
    hail and b's answer, and b's hail and a's answer, in the table's words."""
    ra = str(getattr(getattr(a, "brain", None), "role", "") or "merchant")
    rb = str(getattr(getattr(b, "brain", None), "role", "") or "merchant")
    ha, hb = standard_hail(ra), standard_hail(rb)
    answer_b = answer_by_table(world, b, ha)
    answer_a = answer_by_table(world, a, hb)
    return f"'{ha}' '{answer_b}' '{hb}' '{answer_a}'"


def _cap(words: str) -> str:
    return words[:1].upper() + words[1:]


def player_hailed(world: Any, vessel: Any, said: str) -> list[tuple[Any, ...]]:
    """A rules captain's hail of the player's ship as he comes within hail (43's line says it):
    **a hail as any other** (carried fault 320): heard on her deck, urgent, so that whoever stands
    by for one is woken, and kept for her captain's answer (`say to her: ...`), which the hailer
    reads for his nation; answered by whoever has her deck (`deck_answers`), and by her book where
    her rules captain commands her. Returns the lines of her log, after the sail's."""
    tick = int(world.clock.tick)
    own = _own_id(world)
    heard = f"{_cap(_words_for(world, vessel))}, within hail, hails us: '{said}'"
    manned = somebody_has_her_deck(world)
    _remember(world, str(vessel.id), said, tick)
    _stations_hear(world, heard)
    lines: list[tuple[Any, ...]] = []

    def record(severity: Any, kind: str, text: str, data: dict[str, Any]) -> None:
        lines.append((severity, kind, text, data))

    record(
        Severity.URGENT,
        "hail.heard",
        heard + ".",
        data={"id": vessel.id, "words": said, "questions": questions_in(said)},
    )
    body = world.vessels.get(own) or world.vessels.player_shadow(world)
    answer = None
    if body is None:
        return lines
    if model_holds_her(world):
        answer = deck_answers(world, body, said, world, heard, manned, record)
    elif not under_false_colours(body, world):
        answer = answer_by_table(world, body, said, other_world=world)
        who = _words_for(world, vessel)
        record(
            Severity.NOTABLE,
            "hail.answered",
            f"Answered {who}'s hail: '{answer}'.",
            data={"id": vessel.id, "words": said, "answer": answer, "own": True},
        )
    if answer:
        _read_hailer(world, vessel, own, answer)
    return lines


# ---------------------------------------------------------------------------
# The hailer who gets no answer
# ---------------------------------------------------------------------------


def unanswered_minute(world: Any) -> None:
    """Once a minute, every hull: a hail made from her five minutes ago (`signalling.HAIL_WAIT_S`,
    the wait of a hail of doubt) that nobody has answered is said so on her log (`hail.unanswered`,
    notable; carried fault 320), which ends a stand-by for an answer (`signal_readings.no_answer`).
    Read from her own log and kept nowhere: an answer is a line of hers (`hail.answered`), or the
    other ship's hail (`hail.heard`). Once in the five minutes for one ship, however often she is
    hailed; and never of a hail of doubt, whose silence has a verdict of its own."""
    from freesail.world.signalling import HAIL_WAIT_S

    for hull in list((getattr(world, "hulls", None) or {}).values()):
        log = getattr(hull, "log", None)
        if not log:
            continue
        due = int(world.clock.tick) - HAIL_WAIT_S
        made: dict[str, Any] = {}
        answered: set[str] = set()
        for i in range(len(log) - 1, -1, -1):
            e = log[i]
            if e.tick <= due - 60:
                break
            if not e.kind.startswith("hail."):
                continue
            data = e.data or {}
            vid = str(data.get("id") or "")
            if e.kind == "hail.made":
                if e.actor == "sim" and e.tick <= due and not data.get("doubt"):
                    made.setdefault(vid, e)
            elif not data.get("own"):
                # an answer of hers, a hail of hers, or the word that none came, said already
                if vid not in made:  # after the last hail that is due
                    answered.add(vid)
        for vid, e in made.items():
            if vid in answered:
                continue
            vessel = world.vessels.get(vid)
            who = "the ship hailed" if vessel is None else _words_for(hull, vessel)
            hull.record(
                Severity.NOTABLE,
                "hail.unanswered",
                f"{_cap(who)} makes no answer to our hail.",
                data={"id": vid, "words": str((e.data or {}).get("words") or "")},
            )
