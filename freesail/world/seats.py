"""The director's seats (spec M6 §23; spec M7b §2a; packages 43 and 67).

`seat: <the model's exact name> as <station> [of <ship>] for <n> samples|hours[, within
<time>]` on the world-order channel holds a seat for a model, under the owner's grant (the
scenario's `director:` block: `models`, `seats`, `seats_in_voyage`, and since package 67
`seats_on_the_players_ship`, true unless the owner says otherwise) and the consent record's
yes; `unseat: <the same words>[, <a note>]` gives it up. Package 43 made the form for the
captain of another ship and the budget it is held for; package 67 widened it:

- **A station of a ship**: the captain (the default the form began with), an officer of the
  watch, the master, the lookout, a passenger, on another ship (`of <her name>`) or on the
  player's own (no `of`, or `of <her name>`), the player's own ship allowed unless the
  grant says `seats_on_the_players_ship: false`. The rule of reach as everywhere: no seat
  at a station the player or a model holds.
- **A person, aboard or ashore** (`seat: <model> as Mr Veale for 20 samples`): a person a
  station of the player's ship is bound to is a seat at that station; a person nobody
  holds is seated as **the voice of him** where he is (the counting house, the quarterdeck),
  the honest smaller version of the brief: a passenger's station bound to him under his
  own name (`VOICE_KIND`), its orders struck as a passenger's are (the deck's conversation
  and the readings, no deck and no order of any ship's), its brief his (`voice_station`),
  his words heard where he is, and the director's `say as` for him refused while a model
  holds him, since the rule of reach reads the held stations. A person aboard another
  ship is of her hull's company (package 84, step 9), and his voice is bound on her hull as
  a station there is.

**The desk reads the seat** (`match`, `admit`; `agents.remote.Desk.station`): a door for a
model at a station with a seat held for that model is admitted under the seat's budget, its
samples or hours counted from the admission (an input, `seat_admitted`, so that a replay
counts from the same point); a door for a model or a station with no seat is admitted as
before. **The budget is enforced** once a minute (`enforce`, through `crews.
enforce_budgets`): spent, the station is stood down with the reason; a seat whose station
was released after its admission ends with it; a seat whose door never came is let go
after the time its words named (`within an hour`); each said in the director's log
(`director.seat`). A seat held while the voyage ends ends with it: the seat is the World's,
and nothing outlives the game.

The seat's key in `World.director_seats` is the ship's id for her captain (package 43's
form, kept so that a save from before reads), `<ship id>/<station>` for another station of
another ship, `own/<station>` for a station of the player's ship and `voice/<station>` for
the voice of a person; the seat's mapping says the model, the budget and its unit, the
tick it was held at, and where the form is wider than 43's the station, the ship (`""` for
the player's own), the person and the time a door has to come.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any

__all__ = [
    "OWN",
    "SEAT_FORM",
    "VOICE",
    "VOICE_KIND",
    "admit",
    "admitted_again",
    "again",
    "ended_seats",
    "enforce",
    "give_up",
    "hold",
    "holder_of_seat",
    "hull_of_seat",
    "left_by_a_word",
    "match",
    "seat_words",
    "spending_words",
    "voice_station",
]

# The seat's key for the player's own ship's stations and for a person's voice.
OWN = "own"
VOICE = "voice"
# Package 74 (item 6; the design's §6): the consent brief names no role in which a model
# fires into a human's ship or takes him prisoner, so a seat at the captain's station of a
# hull adversarial to a human is refused in words until the brief is revised and the
# question put again (`docs/design/ConsentRevision-AdversarialSeats.md` drafted the text).
# One flag, which the revision's package turns: package 117 turned it (decision 70), the
# brief revised with the adversarial seats' words in it and approved by the owner on
# 2026-11-18. A yes given against an older brief still seats nobody there: every older
# yes is asked again at its next seating, by the re-ask rule (`consent.decide`).
ADVERSARIAL_SEATS_CONSENTED = True
# The kind of station a person's voice is (the passenger's: no order of any ship's).
VOICE_KIND = "passenger"
# The actor of a voice's binding lines: the director's, so that they are for the record
# and never the play log (a director you can see coming is not a director; spec M7b §6).
VOICE_ACTOR = "the director"

SEAT_FORM = (
    "A seat order is 'seat: <the model's exact name> as <station> of <ship> for <n> samples' "
    "(or '<n> hours'; the captain, an officer of the watch, the master, the lookout or a "
    "passenger; no 'of <ship>' for a station of the player's own ship; 'as <a person's "
    "name>' for the voice of a person nobody holds; ', within an hour' for the time a door "
    "has to come); 'unseat: <the same words>' gives it up, a note after a comma."
)

_SEAT = re.compile(
    r"^seat:\s*(?P<model>.+?)\s+as\s+(?P<who>.+?)\s+for\s+(?P<n>[\w-]+)\s+"
    r"(?P<unit>samples?|hours?)(?:\s+via\s+(?P<door>codex|claude))?"
    r"(?:\s*,?\s*within\s+(?P<within>.+?))?\s*\.?\s*$",
    re.I,
)
# The doors of a command-line agent a seat may be asked through (`via <door>`, package 148),
# and the one at which a model with no consent on record may be asked for: its session opens
# with the consent conversation in full, and the seat is admitted only on a yes (the owner,
# 26 December 2026: "the consent can be completed by the director starting or the player").
AGENT_DOORS = ("codex", "claude")
CONSENT_AT_THE_START = "claude"
# `seat again: <ship or station>` (carried fault 526): the seat's session started again.
_AGAIN = re.compile(r"^seat\s+again\s*:\s*(?P<who>.+?)\s*\.?\s*$", re.I)
_UNSEAT = re.compile(r"^unseat:\s*(?P<who>[^,:]+?)\s*(?:[,:]\s*(?P<note>.+?))?\s*$", re.I)
_WITHIN = re.compile(
    r"^(?P<n>.+?)\s+(?P<unit>minutes?|hours?|glass(?:es)?|watch(?:es)?|days?)$", re.I
)
_UNIT_S = {"minute": 60, "hour": 3600, "glass": 1800, "watch": 4 * 3600, "day": 24 * 3600}

# The words that name the player's own ship without her name.
_OWN_WORDS = ("her", "the ship", "our ship", "his ship", "the player's ship", "the players ship")


def _key(words: str) -> str:
    return " ".join(str(words or "").lower().split())


def _plain(words: str) -> str:
    """Words compared without their accents and their article (`Éclair`, `the Eclair`)."""
    folded = unicodedata.normalize("NFKD", _key(words))
    return "".join(c for c in folded if not unicodedata.combining(c)).removeprefix("the ")


def _seats(world: Any) -> dict[str, dict[str, Any]]:
    from freesail.world.orders import director_seats

    return director_seats(world)


def _error(words: str) -> Exception:
    from freesail.world.orders import WorldOrderError

    return WorldOrderError(words)


# ---------------------------------------------------------------------------
# Reading the form
# ---------------------------------------------------------------------------


def _within_s(words: str | None) -> int | None:
    """`within an hour`, `within 20 minutes`, `within a watch`: seconds; None for none."""
    if not words:
        return None
    from freesail.orders.numbers import read_all

    m = _WITHIN.match(_key(words))
    n = read_all(m.group("n")) if m else None
    if m is None or n is None or n <= 0:
        raise _error(
            f"'within {words}' is no time for a door to come; say 'within an hour', 'within "
            "20 minutes' or 'within a watch'."
        )
    unit = m.group("unit").lower()
    base = next(v for k, v in _UNIT_S.items() if unit.startswith(k))
    return int(n * base)


def _own_ship(world: Any, words: str) -> bool:
    """Whether the words name the player's own ship (her name, or 'the ship')."""
    key = _plain(words)
    if _key(words) in _OWN_WORDS:
        return True
    ship = getattr(world, "ship", None)
    name = str(getattr(ship, "name", "") or "")
    return bool(name) and key == _plain(name)


def _station_word(words: str) -> bool:
    """Whether the words name a kind of station of a ship (or a station a ship names
    otherwise: 'second officer'), and not a person."""
    from freesail.agents.agent import DIRECTOR, STATION_ALIASES, STATION_FACTORIES, station_name

    key = station_name(_key(words).removeprefix("the "))
    if key == DIRECTOR:
        return False
    return key in STATION_FACTORIES or key in STATION_ALIASES.values() or key.endswith(" officer")


def _resolve(world: Any, who: str, played: str = "") -> dict[str, Any]:
    """The target of a seat's words (`_resolve_aboard`), a station with no ship named being the
    player's own ship's WHICHEVER HULL HER CAPTAIN IS IN (carried fault 684): with him in his
    launch an officer of the watch of the launch was seated, where there is none, and aboard
    another ship her stations were meant. Where his ship has nobody of the words, the hull he is
    in is asked: the coxswain of his launch. `played`, the words a replay has of an order done
    before this was so: whom it was for is then as the play read it."""
    from freesail.world.hulls import world_of

    root = world_of(world)
    ship = getattr(root, "players", None) if root is world else None
    here = getattr(world, "own", None)
    if ship is None or here is None or ship is here:
        return _resolve_aboard(world, who)
    hers, why, his = None, None, None
    try:
        hers = _resolve_aboard(ship, who) | {"hull": ship}
    except Exception as e:  # noqa: BLE001  (his ship's refusal stands where he finds none)
        why = e
    if hers is None or (played and hers["what"] not in played):
        try:
            his = _resolve_aboard(world, who)
        except Exception:  # noqa: BLE001
            his = None
        if his is not None and (hers is None or his["what"] in played):
            return his
    if hers is None:
        raise why if why is not None else _error(f"Nobody answers to {who!r}.")
    return hers


def _resolve_aboard(world: Any, who: str) -> dict[str, Any]:
    """The target of the words after `as` (and of `unseat:`): {"ship": "" for the player's
    own or a vessel's id, "vessel": the vessel or None, "station": the station's name, the
    "person" for a voice, "what": its words}. Raises in words."""
    from freesail.agents.agent import CAPTAIN, DIRECTOR, station_name

    who = " ".join(str(who).split()).strip('"')
    pieces = who.split(" of ")
    missing = ""
    # the longest station before an ' of ' that names a ship ('officer of the watch of
    # Harpy'), the ship after it
    for i in range(len(pieces) - 1, 0, -1):
        left, right = " of ".join(pieces[:i]), " of ".join(pieces[i:])
        if not _station_word(left):
            continue
        station = station_name(_key(left).removeprefix("the "))
        if _own_ship(world, right):
            return _own_station(world, station)
        vessel = world.vessels.find(right) if getattr(world, "vessels", None) else None
        if vessel is not None and not vessel.done:
            what = f"the {station} of {vessel.name}"
            if station == CAPTAIN:
                what = f"captain of {vessel.name}"
            return {"ship": vessel.id, "vessel": vessel, "station": station, "what": what}
        missing = missing or right
    if missing and not _station_word(who):
        vessels = getattr(world, "vessels", None)
        names = ", ".join(v.name for v in vessels.active() if v.description) if vessels else ""
        raise _error(f"No ship named {missing!r} is on the sea; the sail: {names or 'none'}.")
    if _station_word(who):
        return _own_station(world, station_name(_key(who).removeprefix("the ")))
    # a person: one a station of the player's ship is bound to, or the voice of one
    people = getattr(world, "people", None)
    person = None
    try:
        person = people.find(who) if people is not None else None
    except Exception:  # noqa: BLE001  (a world with no muster names nobody)
        person = None
    if person is None:
        # a person of another hull's company (package 84, step 9; 67's refusal lifted): his
        # voice bound on her
        from freesail.world.orders import _person_anywhere

        other = _person_anywhere(world, who)
        if other is not None:
            hid = str(getattr(other, "hull", "") or getattr(other, "home", "") or "")
            vessels = getattr(world, "vessels", None)
            vessel = vessels.get(hid) if vessels is not None else None
            if vessel is not None and not vessel.done:
                where = "aboard" if getattr(other, "aboard", True) else "ashore"
                return {
                    "ship": vessel.id,
                    "vessel": vessel,
                    "station": _voice_name(other),
                    "person": other.name,
                    "aboard": where == "aboard",
                    "what": f"the voice of {other.name} ({vessel.name})",
                }
        raise _error(
            f"Nobody answers to {who!r}: a seat is at a station ('as captain of <ship>', 'as "
            "officer of the watch') or for a person of the voyage by his name ('as Mr "
            "Veale', of any hull's company)."
        )
    stations = getattr(world, "stations", None)
    if stations is not None:
        for name in stations.names():
            if name == DIRECTOR:
                continue
            if name == _voice_name(person) and stations.kind_of(name) == VOICE_KIND:
                break  # his voice, bound by a seat: the voice again, not a station of hers
            if stations.holder(name) is person:
                out = _own_station(world, name)
                out["what"] = f"{out['what']} ({person.name})"
                return out
    where = "aboard" if getattr(person, "aboard", True) else "ashore"
    return {
        "ship": "",
        "vessel": None,
        "station": _voice_name(person),
        "person": person.name,
        "aboard": where == "aboard",
        "what": f"the voice of {person.name}",
    }


def _own_station(world: Any, station: str) -> dict[str, Any]:
    from freesail.agents.agent import CAPTAIN

    stations = getattr(world, "stations", None)
    name = stations.resolve(station) if stations is not None else station
    ship = getattr(world, "ship", None)
    her = str(getattr(ship, "name", "") or "the ship")
    what = f"captain of {her}" if name == CAPTAIN else f"the {name} of {her}"
    return {"ship": "", "vessel": None, "station": name, "what": what, "own": True}


def _voice_name(person: Any) -> str:
    """The station a person's voice is bound under: his name as the log says it, before
    any comma ('the pilot, Mr Pascoe of Falmouth' is 'the pilot')."""
    return _key(str(person.name).split(",")[0])


def seat_key(target: dict[str, Any]) -> str:
    from freesail.agents.agent import CAPTAIN

    if target.get("person"):
        return f"{VOICE}/{target['station']}"
    if not target.get("ship"):
        return f"{OWN}/{target['station']}"
    if target["station"] == CAPTAIN:
        return str(target["ship"])  # package 43's key, so that a save from before reads
    return f"{target['ship']}/{target['station']}"


def _where(key: str, seat: dict[str, Any]) -> tuple[str, str]:
    """(the ship's id or "" for the player's own World, the station) of a seat."""
    from freesail.agents.agent import CAPTAIN

    if "station" in seat:
        return str(seat.get("ship") or ""), str(seat["station"])
    return key, CAPTAIN  # package 43's seat: another ship's captain, by her id


def _seats_hull_id(world: Any, seat: dict[str, Any]) -> str:
    """The id of the hull a seat on the player's own ship is held on (`hull_of_seat`: a seat of
    before that kept none is the player's ship's); "" where that hull is gone from the game."""
    from freesail.world.hulls import world_of

    root = world_of(world)
    hid = str(seat.get("hull") or "")
    if hid:
        hulls = getattr(root, "__dict__", {}).get("hulls") or {}
        return hid if hid == _hull_id(world) or not hulls or hid in hulls else ""
    try:
        return str(getattr(root.players, "id", "") or "")
    except Exception:  # noqa: BLE001 - a world with no ship of the player's
        return _hull_id(world)


def _targets_hull_id(world: Any, target: dict[str, Any]) -> str:
    """The id of the hull a target of the player's own is aboard: his ship's, where the words
    were read of her from another hull (`_resolve`, carried fault 684), else the hull spoken
    from."""
    return _hull_id(target.get("hull") or world)


def _second_key(world: Any, target: dict[str, Any]) -> str:
    """The key of a seat at a station of the player's, on the target's hull, where the same
    station's name is held on ANOTHER hull of the player's (carried fault 660): `<hull
    id>/<station>`; "" for a target that is another ship's or a person's."""
    hid = _targets_hull_id(world, target)
    if target.get("ship") or target.get("person") or not hid:
        return ""
    return f"{hid}/{target['station']}"


def key_at(world: Any, target: dict[str, Any], book: dict[str, dict[str, Any]]) -> str:
    """The key under which `book` has the seat the words name. A station of the player's is
    kept under `own/<station>` (`seat_key`), whichever of the player's hulls it is held on, the
    ship or her boat; where the same name is held on two of them at once the second has `<hull
    id>/<station>` (`hold`; carried fault 660: the launch's coxswain is her captain, his seat
    took the ship's captain's key, and a seat asked at the ship's captain was refused as there
    "already"). Of the two it is the one held on THE TARGET's HULL (`_targets_hull_id`); with
    none of hers there, `own/<station>` as it always was."""
    base, second = seat_key(target), _second_key(world, target)
    if second:
        for key in (base, second):
            if key in book and _seats_hull_id(world, book[key]) == _targets_hull_id(world, target):
                return key
    return base


def seat_words(world: Any, key: str, seat: dict[str, Any]) -> str:
    """The seat in a few words: 'made-up-model as captain of Harpy'."""
    what = seat.get("what")
    if not what:  # package 43's seat: another ship's captain, by her id
        vessels = getattr(world, "vessels", None)
        vessel = vessels.find(key) if vessels is not None else None
        what = f"captain of {vessel.name if vessel is not None else key}"
    return f"{seat['model']} as {what}"


# ---------------------------------------------------------------------------
# Holding and giving up
# ---------------------------------------------------------------------------


def hold(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`seat: <model> as <station or person> [of <ship>] for <budget>[, within <time>]`:
    refused when no consent record holds a yes for that model, when the owner's grant does
    not name it or there is none, when the seats at once or in the voyage are spent, when
    the ship is not on the sea or has no captain of her own, when the station is not aboard
    or is held (the rule of reach), when the grant keeps the director off the player's ship;
    else the seat is held (`director_seats`), and a person nobody holds is bound a voice."""
    from freesail.orders.numbers import read_all

    m = _SEAT.match(" ".join(str(body).split()))
    if m is None:
        raise _error(SEAT_FORM)
    model = m.group("model").strip().strip('"')
    n = read_all(m.group("n"))
    if n is None or n <= 0:
        raise _error(f"'{m.group('n')}' is no budget; say a number of samples or hours.")
    unit = "hours" if m.group("unit").lower().startswith("hour") else "samples"
    within = _within_s(m.group("within"))
    played = _played(world, " ".join(str(body).split()))
    if int(n) <= 0 and played != "done":
        # a number that is none of whole samples or hours ("half hours": carried fault 596):
        # it was taken, held as a budget of 0, and its station stood down at the first look.
        # A save that held such a seat in play replays as it was played.
        raise _error(f"'{m.group('n')}' is no budget; say a number of samples or hours.")
    if played != "done":
        # a seat at the captain of a hull adversarial to a human (package 74, item 6; the
        # design's §6): refused in words before any consent record is read, as the desk's
        # door refuses it. The refusal is the live door's: a replay repeats what the journal
        # holds, so a seat the journal has as held is held again (a save from before this
        # rule, or one made with the flag turned, replays to the same log)
        try:
            early = _resolve(world, m.group("who"))
        except Exception:  # noqa: BLE001  (the target's own refusal comes in its place below)
            early = None
        if early is not None and early.get("vessel") is not None:
            from freesail.world.prizes import adversarial_seat_why

            why = adversarial_seat_why(world, early["vessel"], early["station"])
            if why:
                raise _error(why)
    door = (m.group("door") or "").lower()
    _yes_or_refuse(world, model, door, played)
    grant = _grant_naming(world, model)
    seats = _seats(world)
    at_once = _at_once_or_refuse(world, grant)
    in_voyage = int(grant.get("seats_in_voyage", at_once) or 0)
    made = int(getattr(world, "director_seats_made", 0) or 0)
    if made >= in_voyage:
        raise _error(f"The director's seats in this voyage are spent ({in_voyage}).")
    target = _target(world, m.group("who"), _played_words(world, m.string) if played else "")
    key = key_at(world, target, seats)
    other = _seats_hull_id(world, seats[key]) if key in seats else ""
    if other and other != _targets_hull_id(world, target) and _second_key(world, target):
        # the same station's name, held on another hull of the player's that is in the game
        # (the ship's captain asked, and a seat stands at her launch's coxswain, who is her
        # captain): a key of the target's own hull (carried fault 660; `key_at`). Any other
        # seat's key is as it always was.
        key = _second_key(world, target)
    _on_hers_or_refuse(grant, target)
    if key in seats:
        raise _error(
            f"There is a director's seat at {target['what']} already ({seats[key]['model']})."
        )
    _free_or_refuse(world, target)
    if played != "done":
        _may_be_put_there_or_refuse(world, target, model)
    hull = target.get("hull") or world
    if target.get("person"):
        _bind_voice(hull, target)
    seat: dict[str, Any] = {"model": model, "budget": int(n), "unit": unit}
    seat["tick"] = world.clock.tick
    if key != target.get("ship"):  # wider than package 43's form: say where
        seat.update({"station": target["station"], "ship": target["ship"]})
        if not target["ship"] and _hull_id(hull):
            # the hull she is, so that the seat is hers whichever hull the player is in
            # afterwards (carried fault 651; `hull_of_seat`)
            seat["hull"] = _hull_id(hull)
        seat["what"] = target["what"]
        if target.get("person"):
            seat["person"] = target["person"]
    if within is not None:
        seat["within"] = within
    if door:
        seat.update(door=door, number=_fresh_number(world))
    seats[key] = seat
    ended_seats(world).pop(key, None)  # a new seat there: the one that ended is not offered
    from freesail.world.hulls import world_of

    if door == CONSENT_AT_THE_START and played != "done":
        # an input of its own kind, which a build from before this door's seats does not know:
        # such a build refuses the save in words (`core.replay.refuse_unknown`) where it would
        # else have replayed the order to a refusal and another game. Nothing of a session, a
        # program or an account is in it.
        inputs = getattr(world_of(world), "inputs", None)
        if inputs is not None:
            inputs.append({"tick": world.clock.tick, "seat_door": _door_entry(key, seat)})
    world_of(world).director_seats_made = made + 1  # the World's (97)
    _log(world, f"The seat held: {seat_words(world, key, seat)} for {int(n):g} {unit}.")
    return _held_words(target, seat), {
        "ship": target["ship"] or "",
        "station": target["station"],
        "model": model,
        "budget": int(n),
        "unit": unit,
    }


def _yes_or_refuse(world: Any, model: str, door: str, played: Any) -> None:
    """The consent a seat is held under, read as `seat:` reads it and as `seat again:` does:
    refused in words where no record is there (but at the door whose session opens with the
    consent conversation) or where the record is no yes with its drill passed. A replay reads
    none: held in play, the consent read then stands."""
    if played == "done":
        return
    if door == CONSENT_AT_THE_START:
        record = record_or_refusal(world, model)
    else:
        record = _consent_record(world, model)
        if record is None:
            raise _error(
                f"No consent is on record for {model}; the consent step comes first, at a door."
            )
    if record is not None and not record.proceeds:
        raise _error(
            f"The consent record for {model} ({record.date}) is no yes with the drill passed "
            f"('{record.verdict}'); the director seats no model whose yes does not stand."
        )


def _grant_naming(world: Any, model: str) -> dict[str, Any]:
    """The owner's grant, refused in words where there is none or it does not name the model."""
    from freesail.world.orders import director_grant

    grant = director_grant(world)
    if not grant:
        raise _error(
            "The owner has granted the director no seats (the scenario's 'director:' block: "
            "models, seats, seats_in_voyage)."
        )
    models = [str(x) for x in (grant.get("models") or [])]
    if model not in models:
        raise _error(
            f"The owner's grant does not name {model}; it names "
            f"{', '.join(models) if models else 'no model'}."
        )
    return grant


def _at_once_or_refuse(world: Any, grant: dict[str, Any]) -> int:
    at_once = int(grant.get("seats", 1) or 0)
    if len(_seats(world)) >= at_once:
        raise _error(f"The director's seats at once are spent ({at_once}): unseat one first.")
    return at_once


def _on_hers_or_refuse(grant: dict[str, Any], target: dict[str, Any]) -> None:
    on_hers = bool(target.get("own")) or (target.get("person") and target.get("aboard"))
    if on_hers and grant.get("seats_on_the_players_ship", True) is False:
        raise _error(
            "The owner's grant keeps the director's seats off the player's own ship "
            "(seats_on_the_players_ship: false)."
        )


def _free_or_refuse(world: Any, target: dict[str, Any]) -> None:
    held = _held(world, target)
    if held:
        from freesail.world.orders import held_words

        raise _error(
            f"{target['what'][0].upper()}{target['what'][1:]} is held by {held}; the director "
            f"seats nobody at a station the player or a model holds (the stations held now: "
            f"{held_words(target.get('hull') or world)})."
        )


_REFUSED = "not carried out: "


def _played(world: Any, order: str) -> str | None:
    """In a replay, this order's outcome in play ("done", "refused", "failed"); None in play.

    The same order given more than once in one second has each its own outcome, in its turn
    (carried fault 591: the outcomes were kept by (tick, order), so the last won; an order
    done and then refused in the same second was judged anew in the replay, read a consent
    folder a replay has not, and was refused too: the seat was lost).

    And an order REFUSED in play is refused here in the play's own words, before anything is
    read (carried fault 592: judged anew, it met the missing consent folder first, and was
    refused for another reason than the play's: the same game and another log). A save from
    before the outcomes' words were kept is judged as it was."""
    from freesail.world.hulls import world_of

    at = (int(world.clock.tick), order)
    told = (getattr(world, "replayed_in_turn", None) or {}).get(at)
    if not told:
        return (getattr(world, "replayed_orders", None) or {}).get(at)
    before = sum(
        1
        for o in getattr(world_of(world), "world_orders", None) or []
        if (int(o.get("tick") or 0), " ".join(str(o.get("order") or "").split())) == at
    )
    result, words = told[min(before, len(told) - 1)]
    if result == "refused" and words.startswith(_REFUSED):
        raise _error(words.removeprefix(_REFUSED))
    return result


def _played_words(world: Any, order: str) -> str:
    """In a replay, the words this order was answered in in play; "" in play."""
    at = (int(world.clock.tick), " ".join(str(order).split()))
    told = (getattr(world, "replayed_in_turn", None) or {}).get(at) or ()
    return " ".join(words for _result, words in told)


def _fresh_number(world: Any) -> int:
    """The number of a seat's next session: one no session of this voyage had, whether the seat
    is new or its session is started again (the desk and the harbour know a session by it)."""
    from freesail.world.hulls import world_of

    w = world_of(world)
    made = int(getattr(w, "director_seats_made", 0) or 0)
    return made + int(getattr(w, "director_seats_again", 0) or 0) + 1


# ---------------------------------------------------------------------------
# A seat's session started again (carried fault 526)
# ---------------------------------------------------------------------------

AGAIN_FORM = (
    "A seat is started again by 'seat again: <its station>' (or '<its ship>' where the "
    "director has one seat on her): for a seat held whose command-line session is gone, and "
    "for a seat that ended when its session dropped."
)
NO_NEW_SEAT_WORDS = "no seat of the voyage is counted for it"


def ended_seats(world: Any) -> dict[str, dict[str, Any]]:
    """The seats that ended when their door dropped (`enforce`), by the seat's key: each as it
    stood, with what it had `used` of its budget (samples, or seconds of its hours) and the tick
    it `ended` at. The director's to seat again (`again`); kept on the World, so in a save."""
    from freesail.world.hulls import world_of

    w = world_of(world)
    ended = getattr(w, "director_seats_ended", None)
    if ended is None:
        ended = {}
        try:
            w.director_seats_ended = ended
        except AttributeError:
            pass
    return ended


def again_of(world: Any, who: str) -> tuple[str, dict[str, Any], bool, dict[str, Any] | None]:
    """The one seat the words of a `seat again:` name: (its key, the seat, whether it is held
    now, the target where the words named a station or a person). Raises in words."""
    seats, ended = _seats(world), ended_seats(world)
    both = {**ended, **seats}
    new = "a new seat is given by 'seat:'"
    vessel = world.vessels.find(who) if getattr(world, "vessels", None) else None
    if vessel is not None:
        on_her = [k for k, seat in both.items() if _where(k, seat)[0] == str(vessel.id)]
        if len(on_her) > 1:
            which = "; ".join(seat_words(world, k, both[k]) for k in on_her)
            raise _error(
                f"The director has more than one seat on {vessel.name} ({which}): say which "
                "by its station."
            )
        if not on_her:
            raise _error(
                f"The director has no seat on {vessel.name} to start again, held or ended by "
                f"its session's drop; {new}."
            )
        return on_her[0], both[on_her[0]], on_her[0] in seats, None
    try:
        target = _resolve(world, who)
    except Exception:  # noqa: BLE001  (the words name nothing: no seat there either)
        raise _error(
            f"No ship named {who!r} is on the sea, and the director has no seat at {who!r} "
            f"to start again; {new}."
        ) from None
    key = key_at(world, target, both)
    if key not in both:
        raise _error(
            f"The director has no seat at {target['what']} to start again, held or ended by "
            f"its session's drop; {new}."
        )
    return key, both[key], key in seats, target


def _station_mark(world: Any, key: str, seat: dict[str, Any]) -> list[int]:
    """How far the seat's station has come: its samples and its seatings so far ([0, 0] where
    nobody has ever been at it). A session that joins takes the station, or a sample at it; a
    session started and never joined leaves the mark as it was (`again`: once)."""
    agent = getattr(holder_of_seat(world, key, seat), "agent", None)
    return [int(getattr(agent, "samples", 0) or 0), int(getattr(agent, "seatings", 0) or 0)]


def again_order(world: Any, key: str, seat: dict[str, Any]) -> str:
    """The order that starts this seat again, in the words the seat's own keeping names it by."""
    ship, station = _where(key, seat)
    if seat.get("person"):
        return f"seat again: {seat['person']}"
    vessel = world.vessels.find(ship) if ship and getattr(world, "vessels", None) else None
    return (
        f"seat again: {station} of {vessel.name}"
        if vessel is not None
        else f"seat again: {station}"
    )


def again(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`seat again: <station or ship>` (carried fault 526; the owner's leave of 31 December
    2026): the director has a seat's session started again without the owner, within the grant
    and the door's switch, and NO SEAT OF THE VOYAGE IS COUNTED for it.

    - **A seat held through a command-line agent whose session is gone** (the game was read from
      a save, which starts no session; the session ended of itself; it could not be started):
      the seat is given a number no session before it had, and the harbour starts a fresh
      session for it as for any seat (the consent and the switch read again at the start).
    - **A seat that ended when its door dropped** (`ended_seats`): held again as it stood, for
      the same model at the same station under the same budget, within the seats at once.

    Either way the budget is counted on from where it stood: the station taken under the seat
    is taken again (`taken`), never admitted anew. Refused in words where the grant no longer
    names the model, its yes no longer stands, the station is held by another or the budget was
    spent. The harbour never does this of itself: a reload starts nothing."""
    from freesail.world.hulls import world_of

    order = " ".join(str(body).split())
    m = _AGAIN.match(order)
    if m is None:
        raise _error(AGAIN_FORM)
    played = _played(world, order)
    key, seat, held, target = again_of(world, m.group("who").strip().strip('"'))
    model, door = str(seat["model"]), str(seat.get("door") or "")
    what = seat_words(world, key, seat)[len(model) + len(" as ") :]
    if not held and played != "done" and not _book_stands(world, key, seat):
        raise _error(
            f"The seat kept for {what} is over: its station has been taken or left since its "
            "session dropped. A new seat is given by 'seat:'."
        )
    how = left_by_a_word(world, key, seat) if held and played != "done" else ""
    if how:
        raise _error(
            f"The seat at {what} is not started again: {how}, and the seat ends with that. "
            "Only a seat whose session dropped is started again."
        )
    if held and played != "done":
        _rule_or_refuse(world, key, seat, what)
    if held and played != "done" and seat.get("started") == _station_mark(world, key, seat):
        # the owner's purse (the officer's reader's edge and its should of VERDICT-61; the
        # lead's rulings): each start of a command-line session costs the owner's key its
        # opening. ONCE since a session last joined the seat, or since the seat was given if
        # none ever has: a seat whose sessions never join could be started again without end.
        # Whether one has joined is read from the station itself (`_station_mark`), which a
        # replay has as the play had it. The owner's own order is held to the same once.
        if seat.get("admitted") is None:
            raise _error(
                f"The seat at {what} has not yet been admitted, and its session was started "
                "again once already: it is not started a second time. The owner may look at "
                "why no session has joined (its pane is in the harbour). 'unseat:' gives the "
                "seat up."
            )
        raise _error(
            f"The session of the seat at {what} was started again once already, and none has "
            "joined it since: it is not started a second time until one has. The owner may "
            "look at why no session has joined (its pane is in the harbour). 'unseat:' gives "
            "the seat up."
        )
    if held and not door:
        raise _error(
            f"The seat at {what} is held, and its door is the API door: the harbour starts "
            "that one itself, and a door started by hand for the seat is admitted under its "
            "budget. Nothing is started again by this order."
        )
    grant = _grant_naming(world, model)
    _yes_or_refuse(world, model, door, played)
    seats = _seats(world)
    w = world_of(world)
    number = _fresh_number(world)
    if held:
        seat["number"] = number
        said = "its session is to be started again"
        h = holder_of_seat(world, key, seat)
        if seat.get("admitted") is not None and h is not None and h.agent.released:
            seat["waits"] = _leavings(h)  # (its station released by the drop: it waits)
    else:
        used = int(seat.get("used", 0) or 0)  # (a seat spent as it dropped is not kept)
        _at_once_or_refuse(world, grant)
        if target is None:
            target = _target(world, again_order(world, key, seat).split(": ", 1)[1])
        else:
            target = _target(world, m.group("who"))
        if played != "done" and target.get("vessel") is not None:
            from freesail.world.prizes import adversarial_seat_why

            why = adversarial_seat_why(world, target["vessel"], target["station"])
            if why:
                raise _error(why)
        _on_hers_or_refuse(grant, target)
        _free_or_refuse(world, target)
        if played != "done":
            _may_be_put_there_or_refuse(world, target, model)
        if target.get("person"):
            _bind_voice(target.get("hull") or world, target)
        drop = ("used", "ended", "within", "leavings")
        seat = {k: v for k, v in seat.items() if k not in drop}
        # counted on from where it stood when its session dropped: whatever the station's
        # count or the clock has done since is none of the seat's
        h = holder_of_seat(world, key, seat)
        if seat.get("unit") == "hours":
            seat["admitted"] = int(world.clock.tick) - used
            seat["looked"] = int(world.clock.tick)
        else:
            now = int(getattr(getattr(h, "agent", None), "samples", 0) or 0)
            seat["samples_at"] = now - used
        # held, and waiting for its session as a new seat waits for its door: the minute's
        # look does not end it for a station that is as the drop left it
        seat["waits"] = _leavings(h)
        if door:
            seat["number"] = number
        seats[key] = seat
        ended_seats(world).pop(key, None)
        said = "held again as it stood when its session dropped"
    w.director_seats_again = int(getattr(w, "director_seats_again", 0) or 0) + 1
    seat["again"] = int(seat.get("again", 0) or 0) + 1  # said in the budget line
    seat["started"] = _station_mark(world, key, seat)  # once, until a session has joined
    if played != "done":
        # an input of its own kind, as a seat's door is (`hold`): a build from before this
        # order refuses the save in words, where it would else have replayed the order to a
        # refusal and another game
        inputs = getattr(w, "inputs", None)
        if inputs is not None:
            entry = {"seat": key, "number": int(seat.get("number") or 0)}
            inputs.append({"tick": world.clock.tick, "seat_again": entry})
    spent = used_words(world, key, seat)
    times = f"started again {seat['again']} time{'s' if seat['again'] != 1 else ''}"
    _log(world, f"The seat again: {seat_words(world, key, seat)}; {said} ({spent}; {times}).")
    if door:
        how = (
            f"the harbour starts a fresh session of the command-line agent for it, as MCP "
            f"seat {seat['number']}"
        )
    else:
        how = (
            "where the game has a harbour it starts the API door for the seat itself, and at "
            "the console a door is started by hand"
        )
    return (
        f"the director's seat for {model} as {what}: {said}; {how}. Its budget is counted on "
        f"from where it stood ({spent}), and {NO_NEW_SEAT_WORDS}"
    ), {
        "ship": _where(key, seat)[0],
        "station": _where(key, seat)[1],
        "model": model,
        "again": True,
    }


# What a director is told where a session is not started for a seat held because the model's
# record, read again at the start, is no yes that stands (a no written after the order).
NO_YES_WORDS = (
    "The consent record for {model} is no yes that stands; the director seats no model whose "
    "yes does not stand, and no session is started for it."
)
UNREADABLE_RECORD_WORDS = (
    "A record in the consent folder cannot be read, so it cannot be said that {model} was never "
    "asked, or what it answered. No seat is started for it at this door while that is so: the "
    "record is the owner's to look at."
)


def record_or_refusal(world: Any, model: str) -> Any:
    """The model's consent record for a seat at the door where a model never asked may be asked
    for (`CONSENT_AT_THE_START`), or None where there is plainly none. Only a record that is
    plainly ABSENT is opened by the owner's word: where no record of the model's can be read and
    a file of the folder cannot be read as a record at all (its head is no record's, or the file
    cannot be opened or decoded), the model may have answered there, and may have said no; the
    seat is refused in words (the door's reader's note 4 on piece 1; the lead's ruling of 26
    December 2026). The other doors are as they were: such a file is passed over by them."""
    from freesail.agents import consent

    folder = Path(getattr(world, "consent_records_dir", None) or consent.RECORDS_DIR)
    unread = False
    if folder.is_dir():
        for path in sorted(folder.glob("*.md")):
            try:
                with path.open(encoding="utf-8") as f:
                    head = consent._HEADER.match(f.readline().rstrip("\n"))
                json.loads(head.group(1)) if head else None
            except (OSError, ValueError):  # a decoding error and a broken head are ValueErrors
                head = None
            unread = unread or head is None
    try:
        record = _consent_record(world, model)
    except (OSError, ValueError):
        record = None
    if record is None and unread:
        raise _error(UNREADABLE_RECORD_WORDS.format(model=model))
    return record


def _consent_record(world: Any, model: str) -> Any:
    from freesail.agents import consent

    records_dir = getattr(world, "consent_records_dir", None) or consent.RECORDS_DIR
    return consent.check(model, records_dir)


def _target(world: Any, who: str, played: str = "") -> dict[str, Any]:
    """The target, its other ship's World made where it is another ship's (as a door's
    `--ship` makes it), refused in words for a ship with no captain of her own or a station
    she has not got."""
    from freesail.agents.agent import CAPTAIN

    target = _resolve(world, who, played)
    vessel = target.get("vessel")
    if vessel is not None:
        from freesail.world.crews import station_world

        try:
            _v, crew = station_world(world, vessel.id)
        except ValueError as e:
            raise _error(str(e)) from None
        if target["station"] != CAPTAIN:
            _aboard_or_refuse(crew, target)
    elif not target.get("person"):
        _aboard_or_refuse(target.get("hull") or world, target)
    return target


def _aboard_or_refuse(world: Any, target: dict[str, Any]) -> None:
    stations = getattr(world, "stations", None)
    if stations is None:
        return
    name = stations.resolve(target["station"])
    if name not in stations.names():
        raise _error(
            f"There is no {target['station']}'s station aboard; the stations: "
            f"{', '.join(n for n in stations.names() if n != 'director')}."
        )
    target["station"] = name


def _held(world: Any, target: dict[str, Any]) -> str:
    """Who holds the target now ("" for nobody): the player or a model (the rule of
    reach)."""
    from freesail.world.orders import held_stations

    vessel = target.get("vessel")
    if vessel is not None:
        crew = getattr(vessel, "crew", None)
        h = _there((getattr(crew, "agents", None) or {}).get(target["station"]) if crew else None)
        return f"{h.model_name or 'a model'}" if h is not None and not h.agent.released else ""
    for station, _person, who in held_stations(target.get("hull") or world):
        if station == target["station"]:
            return who
    return ""


def _bind_voice(world: Any, target: dict[str, Any]) -> None:
    """The person's voice bound as a station of the passenger's kind under his name, the
    world order being the input (quiet), unless it is bound already."""
    stations = getattr(world, "stations", None)
    if stations is None:
        raise _error("This world keeps no stations; there is no voice to seat.")
    name = target["station"]
    if name in stations.names() and stations.holder(name) is not None:
        return
    try:
        stations.bind(name, target["person"], kind=VOICE_KIND, quiet=True, actor=VOICE_ACTOR)
    except ValueError as e:
        raise _error(str(e)) from None


def _held_words(target: dict[str, Any], seat: dict[str, Any]) -> str:
    """`seat:`'s result: the seat, its budget and the cost's shape, and how its door comes
    (the same words with or without a harbour, so that a replay writes the same line)."""
    n, unit, model = seat["budget"], seat["unit"], seat["model"]
    flag = f"--station {target['station']!r}"
    if target.get("vessel") is not None:
        flag += f" --ship {target['vessel'].name!r}"
    within = seat.get("within")
    lapse = (
        f", or let go if no door comes for it within {_duration_words(int(within))}"
        if within
        else ""
    )
    if seat.get("door") == CONSENT_AT_THE_START:
        return (
            f"the director's MCP seat {seat['number']} held for {model} as {target['what']} "
            f"for {int(n):g} {unit}; the harbour starts a fresh session of the second "
            f"command-line agent for it, and gives it the game's bridge as a tool server. "
            f"Where no consent is on record for the model the session opens with the consent "
            f"conversation, which is not yours to speak in, and the seat is admitted on its yes. "
            f"The budget starts at admission{lapse}."
        )
    if seat.get("door") == "codex":
        return (
            f"the director's MCP seat {seat['number']} held for {model} as {target['what']} "
            f"for {int(n):g} {unit}; the harbour starts a fresh session of a command-line "
            f"agent for it, and gives it the game's bridge as a tool server. "
            f"The budget starts at admission{lapse}."
        )
    return (
        f"the director's seat held for {model} as {target['what']} for {int(n):g} {unit}: "
        f"a model run on the owner's key, each sample a request carrying the conversation "
        f"so far, for up to {int(n):g} {unit} counted from its door's admission; where the "
        "game has a harbour (py -m freesail) it starts the API door for the seat itself, and "
        f"at the console a door is started by hand ({flag}); a door that comes for it under "
        "that name is admitted under the budget, and the game stands the station down when "
        f"the budget is spent{lapse}"
    )


def _duration_words(seconds: int) -> str:
    if seconds % 3600 == 0:
        h = seconds // 3600
        return "an hour" if h == 1 else f"{h} hours"
    m = max(1, seconds // 60)
    return "a minute" if m == 1 else f"{m} minutes"


# The words a station the owner seated is refused with, at the director's `unseat`
# (package 117; decision 70): the station is not the director's to stand down.
NOT_THE_DIRECTORS = (
    " The station held {what} was seated by the owner and not under a seat of the "
    "director's: it is not the director's to stand down, and keeps its station."
)


def give_up(world: Any, body: str) -> tuple[str, dict[str, Any]]:
    """`unseat: <ship>[, <note>]` (package 43: the seat on her and every station held on
    her stood down), or `unseat: <the station or the person as the seat named it>`: the
    seat given up, the station released with the director's note, the seat given back to
    the budget; a voice's binding undone.

    Package 117 (decision 70; the consent brief: the director "may seat models ... under
    the owner's grant and stand down those so seated"): only a station held by the seat's
    own model, under a seat given by the director or under the owner's grant, is stood down.
    A station the owner seated at a door, with no seat, is not the director's to stand
    down, and is refused in words (`NOT_THE_DIRECTORS`); the player's prompt is never a
    seat. A `seat:` the owner gives himself (`world: seat: ...`) is held under his own grant,
    in the same keeping as the director's, and may be given up by the director's `unseat`."""
    m = _UNSEAT.match(" ".join(str(body).split()))
    if m is None:
        raise _error(SEAT_FORM)
    who = m.group("who").strip().strip('"')
    note = " ".join(str(m.group("note") or "").split()) or "the director's word"
    _played(world, " ".join(str(body).split()))  # (refused in play: refused in the play's words)
    seats = _seats(world)
    vessel = world.vessels.find(who) if getattr(world, "vessels", None) else None
    if vessel is not None:
        # every seat on her: her stations' and a person's voice of her company (`_where`)
        given = {k: seat for k, seat in seats.items() if _where(k, seat)[0] == str(vessel.id)}
        crew = getattr(vessel, "crew", None)
        held_by_owner = [
            h
            for h in (list(crew.agents.values()) if crew is not None else [])
            if _there(h) is not None
            and not h.agent.released
            and not any(
                holder_of_seat(world, k, seat) is h and h.model_name == seat.get("model")
                for k, seat in seats.items()  # (one may have come to her from his own ship)
            )
        ]
        if not given:
            raise _error(
                f"The director holds no seat on {vessel.name}."
                + (NOT_THE_DIRECTORS.format(what=f"on {vessel.name}") if held_by_owner else "")
            )
        stood = ""
        for k, seat in given.items():
            seats.pop(k, None)
            h = holder_of_seat(world, k, seat)
            if h is not None and not h.agent.released and h.model_name == seat.get("model"):
                h.stand_down(note, by="the director")
                stood = f"; {h.model_name or 'the station'} stood down"
            if k.startswith(f"{VOICE}/"):
                _unbind_voice(world, _where(k, seat)[1], f"the director's seat given up ({note})")
        if held_by_owner:
            stood += NOT_THE_DIRECTORS.format(what=f"on {vessel.name}")
        _log(world, f"The seat on {vessel.name} given up ({note}).")
        return f"the director's seat on {vessel.name} given up ({note}){stood}", {
            "ship": vessel.id,
            "note": note,
        }
    try:
        target = _resolve(world, who)
    except Exception:  # noqa: BLE001  (the words name nothing: no seat there either)
        raise _error(
            f"No ship named {who!r} is on the sea, and the director holds no seat at {who!r}."
        ) from None
    key = key_at(world, target, seats)
    seat = seats.pop(key, None)
    h = holder_of_seat(world, key, seat or {"station": target["station"], "ship": ""})
    stood = ""
    if seat is None:
        held = h is not None and not h.agent.released
        raise _error(
            f"The director holds no seat at {target['what']}."
            + (NOT_THE_DIRECTORS.format(what="there") if held else "")
        )
    if h is not None and not h.agent.released and h.model_name == seat["model"]:
        h.stand_down(note, by="the director")
        stood = f"; {h.model_name or 'the station'} stood down"
    if target.get("person"):
        _unbind_voice(world, target["station"], f"the director's seat given up ({note})")
    # the seat in its own words: the words read now are of the hull followed, and named the
    # launch for a seat on the ship while the captain was in her (carried fault 651)
    what = str(seat.get("what") or target["what"])
    _log(world, f"The seat at {what} given up ({note}).")
    return f"the director's seat at {what} given up ({note}){stood}", {
        "station": target["station"],
        "note": note,
    }


def _unbind_voice(world: Any, name: str, why: str) -> None:
    stations = getattr(world, "stations", None)
    if stations is not None and name in stations.names():
        stations.unbind(name, why=why, quiet=True, actor=VOICE_ACTOR)


# ---------------------------------------------------------------------------
# The desk's admission, and the budget kept
# ---------------------------------------------------------------------------


def unseat_keys(world: Any, body: str) -> tuple[list[str], str]:
    """The seats an `unseat:` names, by their keys, and its note ("" with none): every seat on
    the ship named, or the one at the station or for the person; none where the words name no
    seat held (the order's own refusal says so when it is given)."""
    m = _UNSEAT.match(" ".join(str(body).split()))
    if m is None:
        return [], ""
    who = m.group("who").strip().strip('"')
    note = " ".join(str(m.group("note") or "").split())
    seats = _seats(world)
    vessel = world.vessels.find(who) if getattr(world, "vessels", None) else None
    if vessel is not None:
        return [k for k, s in seats.items() if _where(k, s)[0] == str(vessel.id)], note
    try:
        key = key_at(world, _resolve(world, who), seats)
    except Exception:  # noqa: BLE001  (the words name nothing)
        return [], note
    return ([key] if key in seats else []), note


def budget_words(seat: dict[str, Any]) -> str:
    """Why a station is stood down when its seat's budget is spent, as the log says it."""
    return f"the director's budget of {seat['budget']:g} {seat['unit']} is spent"


def spent_or_nearly(world: Any, key: str) -> bool:
    """Whether the seat's budget is spent, or its hours will be within the minute: the time to
    give its station the last word, before the minute's keeping of the seats stands it down
    (carried fault 519; `agents.remote.Desk.tend_stand_downs`)."""
    seat = _seats(world).get(key)
    if seat is None or seat.get("admitted") is None:
        return False
    if seat.get("unit") == "hours":
        return _run_s(world, seat) >= float(seat["budget"]) * 3600 - 60
    return spent(world, key)


def _there(h: Any) -> Any:
    """The harness, if it is at its station NOW; None for one a replay has made ahead of its
    time: the one question (`agents.agent.there`), as the seats ask it (carried fault 577:
    read as there, a station made ahead was refused a second seat as "held" by its own model,
    stood down by an `unseat` given before its door came, named as the owner's by a ship's
    `unseat`, and spent by the look before its door)."""
    from freesail.agents.agent import there

    return there(h)


def holder_of_seat(world: Any, key: str, seat: dict[str, Any]) -> Any:
    """The harness the seat is for: the one at its station (`_at_its_station`), or the one that was
    admitted under it and whose ship was taken since, where a prize master has that station now
    (the door's reader, VERDICT-85: he was counted on under it, and stood down for a budget that
    was not his). Nobody, for a seat whose door has not come, where the one at its station came
    there from another ship: no door of the seat's put him there (the officer's reader,
    VERDICT-85)."""
    h = _at_its_station(world, key, seat)
    if seat.get("admitted") is None:
        return None if getattr(h, "visiting", False) else h
    return _taken_since(world, key, seat) or _gone_from_it(world, key, seat, h) or h


def _gone_from_it(world: Any, key: str, seat: dict[str, Any], here: Any) -> Any:
    """The harness admitted under the seat where its man has gone from its station with it, into a
    prize as her captain or aboard another ship on a visit, or None: the seat goes with him
    (carried fault 667: it ended, "its station was released"; a door of the harbour's was stopped
    for it, and one started by hand was asked on, on the owner's key, with no budget over it and
    no order of the director's to end it). Not where the one at the station now (`here`) was
    there as the seat was admitted: it is his. A seat admitted before this was so is not followed
    (`follows`): its game is replayed as it was played."""
    from freesail.agents.harness import harnesses_of
    from freesail.world.hulls import world_of

    model = seat.get("model")
    since = int(seat["admitted"])
    if not seat.get("follows"):
        return None
    if here is not None and here.model_name == model and _since(here) <= since:
        return None
    ship, station = _where(key, seat)
    hers = ship or str(seat.get("hull") or "") or _hull_id(hull_of_seat(world, seat))
    gone = [
        h
        for _hull, h in harnesses_of(world_of(world))
        if h._home is not None
        and (str(h._home[0]), h._home[1].name, h.model_name) == (hers, station, model)
        and _there(h) is not None
        and _since(h) <= since
    ]
    return max(gone, key=_since, default=None)


def _since(h: Any) -> int:
    """The second the harness was first seated."""
    return int(getattr(h.agent, "stationed_tick", 0) or 0)


def _over(world: Any, key: str, seat: dict[str, Any]) -> bool:
    """Whether the seat is over as soon as its station is released, by a dropped door too, and is
    not the director's to start again: her ship was taken, or its man went into a prize and has
    his own post no longer (a session that came to it would be another man's, and counted from
    nothing)."""
    return _taken_since(world, key, seat) is not None or _in_a_prize(world, key, seat)


def _in_a_prize(world: Any, key: str, seat: dict[str, Any]) -> bool:
    """Whether the seat's man has another ship's post now, a prize's captain's, and his own no
    longer: not one on a visit, nor one in a boat of his own ship's."""
    from freesail.world.movement import own_post

    if seat.get("admitted") is None:
        return False
    h = holder_of_seat(world, key, seat)
    at = _at_its_station(world, key, seat)
    if h is None or h is at or not h.visiting:
        return False
    ship, post = own_post(h)
    return (str(ship), post.name) != (str(h._home[0]), h._home[1].name)


def _taken_since(world: Any, key: str, seat: dict[str, Any]) -> Any:
    """The harness admitted under the seat whose ship was taken since (`prizes`), or None: the
    station is another's from then, and the seat is over with it, whoever has the station after
    (the door's reader, VERDICT-88: started again by the director, its session was counted by
    nobody, and no budget ended it)."""
    if seat.get("admitted") is None:
        return None
    _ship, station = _where(key, seat)
    for h in _stations_there(world, key, seat).values():
        if h._kept_as and h.station.name == station and h.model_name == seat.get("model"):
            if h._kept_at >= int(seat["admitted"]):
                return _there(h)
    return None


def _stations_there(world: Any, key: str, seat: dict[str, Any]) -> dict[str, Any]:
    """The stations of the ship the seat is on, by the names they are kept by."""
    ship, _station = _where(key, seat)
    if not ship:
        return getattr(hull_of_seat(world, seat), "agents", None) or {}
    vessels = getattr(world, "vessels", None)
    vessel = vessels.find(ship) if vessels is not None else None
    crew = getattr(vessel, "crew", None) if vessel is not None else None
    return getattr(crew, "agents", None) or {}


def _at_its_station(world: Any, key: str, seat: dict[str, Any]) -> Any:
    """The harness at the seat's station now (released or not), or None: on the ship of the
    player's it was held on, or on the other ship's crewed World. One a replay has made ahead
    of its time is not there yet (`_there`)."""
    return _there(_stations_there(world, key, seat).get(_where(key, seat)[1]))


def _hull_id(world: Any) -> str:
    """The id of the hull the handle reads now: a Hull's own, a World's current hull's."""
    return str(getattr(getattr(world, "own", None), "id", "") or "")


def hull_of_seat(world: Any, seat: dict[str, Any]) -> Any:
    """The hull a seat on the player's own ship is aboard (carried fault 651): the hull it was
    held on (`seat["hull"]`, written by `hold`), WHICHEVER HULL IS FOLLOWED NOW. The minute's
    look is made for the hull followed, and the seat's station was looked for there: with the
    captain gone down into his launch the hull followed is the launch, which has no such
    station, so the seat "ended, its station released" within the minute, and its model went
    on being asked aboard the ship under no seat and no budget. None when that hull is no
    longer in the game (she foundered, and her seat ends). A seat held before the hull was
    kept (an older save) is the player's ship's, as it was read in every game where he had
    not left her."""
    from freesail.world.hulls import world_of

    root = world_of(world)
    hulls = getattr(root, "__dict__", {}).get("hulls") or {}
    hid = str(seat.get("hull") or "")
    if hid:
        if hid == _hull_id(world):
            return world
        return hulls.get(hid) if hulls else world
    if root is not world or not hulls:
        return world  # a hull's own handle, or a World with one hull: as it was
    try:
        return root.players or world
    except Exception:  # noqa: BLE001 - a world with no ship of the player's
        return world


def match(world: Any, ship: str, station: str, model: str, hull: Any = None) -> str | None:
    """The seat a door asking for this station (on the other ship of that id, or the
    player's own for "") under this model's name is admitted under, or None. Where the model
    has a seat at that name on two hulls of the player's (carried fault 660), the one held on
    `hull`, the hull its door is seated aboard. Never a seat that went with its boat
    (`gone_with_her_boat`)."""
    found = [
        key
        for key, seat in _seats(world).items()
        if seat.get("model") == model
        and _where(key, seat) == (ship, station)
        and not _over(world, key, seat)  # (else whoever comes there is another's)
        and not gone_with_her_boat(world, seat)
    ]
    if hull is not None and len(found) > 1:
        seats = _seats(world)
        aboard = [key for key in found if _seats_hull_id(world, seats[key]) == _hull_id(hull)]
        found = aboard or found
    return found[0] if found else None


def gone_with_her_boat(world: Any, seat: dict[str, Any]) -> bool:
    """Whether the seat is at the CAPTAIN's of a hull of the player's that is gone from the
    game: her coxswain's, a station of the boat's own, hoisted in with her. Such a seat is
    never at the hull its door comes to (`_at_the_hull_its_door_came_to` is for a station the
    ship has too, ordered in the boat by an older game): its key is the ship's captain's
    (`own/captain`), and a door naming `captain` was admitted under it AT THE SHIP's CAPTAIN,
    the player's own station (found with carried fault 687; the lead's must of 2 January
    2027; so on every build since a boat was a hull). `match` never returns it, and the desk
    refuses its door (`seat_gone_with_her_boat`). A seat of a game from before the hull was
    kept on it (carried fault 651) is told by its own words: it is said as the captain of
    another hull than the player's ship, which is where it is read to be."""
    from freesail.agents.agent import CAPTAIN

    if seat.get("ship") or seat.get("person") or seat.get("station") != CAPTAIN:
        return False
    if seat.get("hull"):
        return hull_of_seat(world, seat) is None
    ship = hull_of_seat(world, seat) or world  # (with no hull written: the player's ship)
    said, hers = str(seat.get("what") or ""), _own_station(ship, CAPTAIN)["what"]
    return bool(said) and said != hers and not said.startswith(f"{hers} (")


def seat_gone_with_her_boat(world: Any, ship: str, station: str, model: str) -> bool:
    """Whether a door asking for this station of the player's own, under this model's name, has
    only a seat that went with its boat to come for (`gone_with_her_boat`)."""
    return not ship and any(
        seat.get("model") == model
        and _where(key, seat) == (ship, station)
        and gone_with_her_boat(world, seat)
        for key, seat in _seats(world).items()
    )


def agent_reservation(
    world: Any, ship: str, station: str, door: str = "codex"
) -> dict[str, Any] | None:
    """The seat held at this station for a command-line agent's session (`seat: ... via
    <door>`), if any: its door is the harbour's own launch, by the seat's number."""
    return next(
        (
            seat
            for key, seat in _seats(world).items()
            if seat.get("door") == door and _where(key, seat) == (ship, station)
        ),
        None,
    )


def codex_reservation(world: Any, ship: str, station: str) -> dict[str, Any] | None:
    """`agent_reservation` for the first command-line door."""
    return agent_reservation(world, ship, station, "codex")


def _door_entry(key: str, seat: dict[str, Any]) -> dict[str, Any]:
    return {"seat": key, "door": str(seat.get("door") or ""), "number": int(seat["number"])}


def admit(world: Any, key: str, samples_at: int) -> dict[str, Any] | None:
    """A door admitted under the seat: the tick and the station's samples so far, from
    which its budget is counted, kept as an input so that a replay counts the same; the
    director's log says so."""
    seat = _seats(world).get(key)
    if seat is None:
        return None
    inputs = getattr(world, "inputs", None)
    if inputs is not None:
        inputs.append(
            {
                "tick": world.clock.tick,
                "seat_admitted": {"seat": key, "samples_at": int(samples_at)},
                "follows": True,
            }
        )
    seat["admitted"] = world.clock.tick
    seat["samples_at"] = int(samples_at)
    _at_the_hull_its_door_came_to(world, seat)
    seat["follows"] = True  # (its man, wherever he goes: `_gone_from_it`)
    _log(world, f"The seat's door admitted: {seat_words(world, key, seat)}, under its budget.")
    return seat


def _at_the_hull_its_door_came_to(world: Any, seat: dict[str, Any]) -> None:
    """A seat whose hull is gone from the game before its door comes (ordered in a boat since
    hoisted in) is, at its admission, at the hull its door has come to: its budget is counted
    where its model sits, and not by nothing. A seat whose hull is in the game is not moved:
    the desk seats its door aboard her (`remote.Desk._aboard_the_seats_ship`)."""
    if seat.get("hull") and _hull_id(world) and hull_of_seat(world, seat) is None:
        seat["hull"] = _hull_id(world)
        if seat.get("what") and not seat.get("ship") and not seat.get("person"):
            # and it is said as the station it now is, in the words a seat ordered here has
            # (`_own_station`): the director was told "the seat's door admitted: ... as the
            # master of the Amazon's launch" of a model sitting as the ship's master, and read
            # it so in the seats' list for as long as it sat (found with carried fault 660)
            seat["what"] = _own_station(world, str(seat["station"]))["what"]


def taken(world: Any, key: str, samples_at: int) -> tuple[dict[str, Any] | None, bool]:
    """A door has taken the station of this seat: THE ONE RULE of what that does to the seat's
    budget (carried fault 547; package 152's keeping of a station calls it too). A FIRST taking
    admits (`admit`): the budget is counted from here. A station TAKEN AGAIN UNDER THE SEAT IT
    HAD (the door went and came again, or the game was saved and read again) is counted on
    from where it stood: no second admission, nothing written into the save, no seat of the
    voyage counted. Until this rule a seat that was not a command-line door's was admitted
    anew at every taking, and its samples or its hours began whole again: the owner's key
    spent past the budget the director gave. Returns the seat (None where there is none) and
    whether it was taken again."""
    seat = _seats(world).get(key)
    if seat is None:
        return None, False
    if seat.get("admitted") is not None:
        if seat.get("unattended") is not None or not seat.get("follows"):
            # a session is at the station again (carried fault 580): the time since the load
            # was none of a session's, and a replay is told so where the play was; and a seat of
            # an older build's save goes with its man from here (carried fault 667)
            mark = {} if seat.get("follows") else {"follows": True}
            inputs = getattr(world, "inputs", None)
            if inputs is not None:
                inputs.append({"tick": world.clock.tick, "seat_attended": key} | mark)
            attended_again(world, key, follows=bool(mark))
        return seat, True
    return admit(world, key, samples_at), False


def left_unattended(world: Any) -> list[str]:
    """The game has been read from a save (carried fault 580; the lead's ruling of 1 January
    2027: a seat is never ended by hours no session ran). A save holds a station as it stood,
    held and not released, and no session: the session that sat there ended with the game that
    was closed. Every seat of HOURS admitted, its station held so, is marked from this second:
    its hours stand still until a session takes the station again (`taken`). Before this the
    game's clock ran the hours on with nobody there, and the minute's look stood the station
    down as spent. Kept as an input, as the admission is, so that a replay counts the same;
    called by whoever reads a game from a save to be played on (`ui.console`). The keys marked.
    A seat of samples is spent only by a session's samples, and needs none of it."""
    keys = [
        key
        for key, seat in _seats(world).items()
        if seat.get("unit") == "hours"
        and seat.get("admitted") is not None
        and seat.get("unattended") is None
        and (h := holder_of_seat(world, key, seat)) is not None
        and not h.agent.released
    ]
    if keys:
        inputs = getattr(world, "inputs", None)
        if inputs is not None:
            inputs.append({"tick": world.clock.tick, "seats_unattended": list(keys)})
        unattended_again(world, keys)
    return keys


def unattended_again(world: Any, keys: Any) -> None:
    """A replay gives the mark of a load again (`core.replay`), as it was."""
    seats = _seats(world)
    for key in keys or ():
        seat = seats.get(str(key))
        if seat is not None and seat.get("unattended") is None:
            seat["unattended"] = int(world.clock.tick)


def attended_again(world: Any, key: str, follows: bool = False) -> None:
    """A session at the station again after a load: the seconds since the mark are idle, with
    the time its station stood released (`_run_s`); a replay gives it again as it was."""
    seat = _seats(world).get(str(key))
    if seat is not None and follows:
        seat["follows"] = True
    since = seat.pop("unattended", None) if seat is not None else None
    if seat is None or since is None:
        return
    now = int(world.clock.tick)
    seat["idle"] = int(seat.get("idle", 0) or 0) + max(0, now - int(since))
    seat["looked"] = now


def admitted_again(world: Any, entry: dict[str, Any], follows: bool = False) -> None:
    """A replay gives the admission again (`core.replay`), as it was."""
    key = str(entry.get("seat") or "")
    seat = _seats(world).get(key)
    if seat is not None:
        seat["admitted"] = world.clock.tick
        seat["samples_at"] = int(entry.get("samples_at") or 0)
        _at_the_hull_its_door_came_to(world, seat)
        if follows:
            seat["follows"] = True
        # the director's log as the play wrote it (package 138, its second pass: the
        # admission's line was the door's alone, and a replay's log of the director lacked it)
        _log(world, f"The seat's door admitted: {seat_words(world, key, seat)}, under its budget.")


# What a seat keeps of its waiting, which is none of a seat kept in the book (`ended_seats`)
_OF_THE_WAIT = ("waits", "looked", "idle", "unattended")


def _run_s(world: Any, seat: dict[str, Any]) -> int:
    """The seconds a session of the seat has run: the clock since its admission, less the time
    its station stood released while the seat was held (`idle`, kept by the minute's look: a
    seat that waits for its session is not spending the owner's key; the officer's reader's
    edge and the lead's ruling of 1 January 2027: a seat's hours are the hours a session of it
    has run)."""
    since = int(seat.get("admitted", seat.get("tick", 0)))
    now = int(world.clock.tick)
    if seat.get("unattended") is not None:
        # read from a save and no session at the station since: the hours stand where they
        # stood at the load (carried fault 580; `left_unattended`)
        now = min(now, int(seat["unattended"]))
    return max(0, now - since - int(seat.get("idle", 0) or 0))


def _spent(world: Any, seat: dict[str, Any], h: Any) -> bool:
    if seat.get("unit") == "hours":
        return _run_s(world, seat) >= float(seat["budget"]) * 3600
    used = int(getattr(h.agent, "samples", 0) or 0) - int(seat.get("samples_at", 0) or 0)
    return used >= int(seat["budget"])


def spent(world: Any, key: str) -> bool:
    """Whether the seat held under this key has used its budget, its station held or not."""
    seat = _seats(world).get(key)
    h = holder_of_seat(world, key, seat) if seat is not None else None
    return bool(seat is not None and h is not None and _spent(world, seat, h))


def used_words(world: Any, key: str, seat: dict[str, Any]) -> str:
    """The seat's spending in words: '3 of 20 samples' (or hours), or 'no door yet'."""
    if seat.get("admitted") is None:
        return f"held for {seat['budget']:g} {seat['unit']}, no door yet"
    h = holder_of_seat(world, key, seat)
    if seat.get("unit") == "hours":
        return f"{_run_s(world, seat) / 3600.0:.1f} of {seat['budget']:g} hours"
    used = int(getattr(getattr(h, "agent", None), "samples", 0) or 0)
    used -= int(seat.get("samples_at", 0) or 0)
    return f"{max(0, used)} of {seat['budget']:g} samples"


def spending_words(world: Any) -> str:
    """The seats held and their spending, for the director's budget line; "" with none."""
    seats = getattr(world, "director_seats", None) or {}
    out = []
    if seats:
        parts = [
            f"{seat_words(world, k, s)}, {used_words(world, k, s)}{_left_words(world, k, s)}"
            for k, s in seats.items()
        ]
        out.append("The seats held, on the owner's key: " + "; ".join(parts) + ".")
    from freesail.world.hulls import world_of

    ended = getattr(world_of(world), "director_seats_ended", None)  # (read, and made by none)
    ended = {k: s for k, s in (ended or {}).items() if _book_stands(world, k, s)}
    if ended:
        parts = [
            f"{seat_words(world, k, s)}, {_ended_used_words(s)}{_again_count_words(s)}"
            f"{_lost_words(world, k, s)}"
            for k, s in ended.items()
        ]
        out.append(ENDED_WORDS.format(seats="; ".join(parts)))
    return " ".join(out)


# The director's budget line for the seats that ended when their session dropped.
ENDED_WORDS = (
    "Ended when its session dropped, and yours to start again as it stood ('seat again: <its "
    "station>', with no seat of the voyage counted): {seats}."
)


def _left_words(world: Any, key: str, seat: dict[str, Any]) -> str:
    """Said of a seat in the list: how often its session was started again (each start of a
    command-line session costs the owner's key its opening, and is to be seen); and, where its
    station was left by a word, that it ends with that."""
    n = int(seat.get("again", 0) or 0)
    started = f", started again {n} time{'s' if n != 1 else ''}" if n else ""
    how = left_by_a_word(world, key, seat)
    left = f" ({how}: the seat ends with that, and is not started again)" if how else ""
    return started + left + _unattended_words(world, key, seat)


def _unattended_words(world: Any, key: str, seat: dict[str, Any]) -> str:
    """Said of a seat of hours that stands with nobody at its station since the game was read
    from a save (carried fault 580; the play reader's should: the seat no longer ends of
    itself and holds its place among those allowed at once, so the director is told; the
    words passed by the lead on 1 January 2027). Only while the mark stands."""
    if seat.get("unattended") is None:
        return ""
    order = again_order(world, key, seat)
    return (
        "; nobody is at its station since the game was read from a save: its hours stand still "
        f"until a session comes ('{order}' where its door is a command-line agent's), and "
        "'unseat:' ends it"
    )


def _again_count_words(seat: dict[str, Any]) -> str:
    n = int(seat.get("again", 0) or 0)
    return f", started again {n} time{'s' if n != 1 else ''}" if n else ""


def _lost_words(world: Any, key: str, seat: dict[str, Any]) -> str:
    """Said of a kept seat whose ship is no longer on the sea: it cannot be started again."""
    ship = _where(key, seat)[0]
    if not ship:
        return ""
    vessels = getattr(world, "vessels", None)
    vessel = vessels.find(ship) if vessels is not None else None
    gone = vessel is None or getattr(vessel, "done", False)
    return " (her ship is lost: it cannot be started again)" if gone else ""


def _ended_used_words(seat: dict[str, Any]) -> str:
    used = int(seat.get("used", 0) or 0)
    if seat.get("unit") == "hours":
        return f"{used / 3600.0:.1f} of {seat['budget']:g} hours"
    return f"{used} of {seat['budget']:g} samples"


def enforce(world: Any) -> None:
    """The seats kept, once a minute (spec M6 §23; package 67): a station held under a seat
    by its model is stood down, with the reason, when its samples or its hours are spent;
    a seat whose station was released after its admission ends with it; a seat no door has
    come for within the time its words named lapses; the director's log says each."""
    from freesail.world.hulls import world_of

    book = getattr(world_of(world), "director_seats_ended", None) or {}
    for key, entry in list(book.items()):
        # a kept seat is the director's only while its station is as the drop left it: taken
        # by anyone since (the owner's own seating at a door), or left again by any word, and
        # the entry is dropped (the officer's reader's second road; the lead's ruling)
        if not _book_stands(world, key, entry):
            book.pop(key, None)
    seats = getattr(world, "director_seats", None) or {}
    if not seats:
        return
    now = world.clock.tick
    for key, seat in list(seats.items()):
        h = holder_of_seat(world, key, seat)
        on = getattr(h, "world", None)
        if on is not None and on is not world_of(world) and on is not getattr(world, "own", None):
            # a station of a hull that is not the one followed: her second came before this
            # look, and a replay by the acts gives what the station was given in it here
            # (carried fault 658); nothing in play
            from freesail.core import acts

            acts.given_before_the_look(on, h.station.name, budget_words(seat))
        here = h is not None and not h.agent.released and h.model_name == seat.get("model")
        if seat.get("admitted") is not None:
            # the time its station stood released since the last look is none of a session's
            looked = seat.get("looked")
            if not here and looked is not None:
                seat["idle"] = int(seat.get("idle", 0) or 0) + max(0, now - int(looked))
            seat["looked"] = now
        gone = _over(world, key, seat)
        waits = seat.get("waits") is not None and seat["waits"] == _leavings(h)
        if not here and waits and not gone:
            # held again by the director's `seat again:` with its station released as the drop
            # left it: it WAITS for its session, as a new seat waits for its door. (The look
            # read "admitted, and its station released" as an ending, and ended the seat a
            # minute after the order, before its session could come: the officer's reader's
            # second must on df1ed2b95.)
            continue
        if here:
            if _spent(world, seat, h):
                why = budget_words(seat)
                h.stand_down(why, by="the director")
                # (a replay by the acts gives the station's lines here, where they came, and
                # not after the tick's other lines: carried fault 632)
                from freesail.core import acts

                acts.stood_down_in_the_tick(getattr(h, "world", world), h.station.name)
                seats.pop(key, None)
                _log(world, f"The seat stood down: {seat_words(world, key, seat)}; {why}.")
                _end_voice(world, key, seat, why)
            continue
        if seat.get("admitted") is not None:
            seats.pop(key, None)
            if _dropped(h, seat) and not gone:
                # the door went, by no word of the model's or of anyone's: the seat is kept
                # as it stood, the director's to seat again (`again`; carried fault 526), for
                # as long as the station is as the drop left it (`_book_stands`)
                used = _used(world, seat, h)
                whole = float(seat["budget"]) * (3600 if seat.get("unit") == "hours" else 1)
                if used < whole:  # (a seat spent as it dropped is over: nothing to offer)
                    kept = {k: v for k, v in seat.items() if k not in _OF_THE_WAIT}
                    kept.update(used=used, ended=now, leavings=_leavings(h))
                    ended_seats(world)[key] = kept
            _log(world, f"The seat ends: {seat_words(world, key, seat)}; its station was released.")
            _end_voice(world, key, seat, "its station was released")
            continue
        within = seat.get("within")
        if within and now - int(seat.get("tick", 0)) >= int(within):
            seats.pop(key, None)
            _log(
                world,
                f"The seat lapsed: {seat_words(world, key, seat)}; no door came for it within "
                f"{_duration_words(int(within))}.",
            )
            _end_voice(world, key, seat, "no door came for it")


def left_by_a_word(world: Any, key: str, seat: dict[str, Any]) -> str:
    """THE ONE FACT of a seat whose station has been left: how, in words, where it was left BY A
    WORD (the model's own stand-down or its withdrawal, the captain's order, the owner's, the
    director's), and "" where the station is still held, was never taken, or was left only by
    its door's going. Known from the station's own record the moment the leaving is said,
    whatever the clock does: the minute's keeping of the seats (`enforce`) ends such a seat at
    its next look, and until then nothing of the director's or the harbour's may start it
    again or put the model back (the officer's reader's must on df1ed2b95; the lead's ruling of
    1 January 2027). Asked by `again`, by the harbour before it starts or offers anything, and
    by the director's budget line."""
    from freesail.agents.agent import OPTED_OUT

    if seat.get("admitted") is None:
        return ""
    h = holder_of_seat(world, key, seat)
    if h is None or not h.agent.released or h.model_name != seat.get("model"):
        return ""
    if _over(world, key, seat):
        return "its station was released"
    if _dropped(h, seat):
        return ""
    last = (getattr(h.agent, "leavings", None) or ())[-1:]
    model = str(seat.get("model") or "the model")
    if not last:
        return "its station was released"
    if last[0].how == OPTED_OUT:
        return f"{model} left the game by its own word" + (", for good" if last[0].final else "")
    if last[0].by == f"the {h.station.name}":
        return f"{model} stood down by its own word"
    return f"its station was stood down by {last[0].by}"


def _rule_or_refuse(world: Any, key: str, seat: dict[str, Any], what: str) -> None:
    """The game's one rule of seating asked for a seat that is held (`_may_be_put_there_or_
    refuse`, by the seat's own keeping): a model that has left this game by its own word at
    ANY station is not started again by the director's order."""
    ship, station = _where(key, seat)
    vessels = getattr(world, "vessels", None)
    vessel = vessels.find(ship) if ship and vessels is not None else None
    if ship and vessel is None:
        return
    target = {"station": station, "vessel": vessel, "what": what}
    if not ship:
        target["hull"] = hull_of_seat(world, seat)
    _may_be_put_there_or_refuse(world, target, str(seat.get("model") or ""))


def _may_be_put_there_or_refuse(world: Any, target: dict[str, Any], model: str) -> None:
    """No order of the director's opens the consent question anew for a model that has said it
    will not go on in this game, or puts a model back at a station it stood down from by its
    own word (the lead's ruling of 1 January 2027: what the game does with a no on record, it
    does here, and nothing less). The game's one rule of seating is asked (`harness.seating`):
    a model that left this game for good, or by its own word, is refused in words; and so is
    one whose last leaving of this station was its own stand-down. What the owner may do at a
    door is the owner's, and is not changed."""
    from freesail.agents.agent import STOOD_DOWN
    from freesail.agents.harness import leavings_on, seating

    vessel = target.get("vessel")
    hull = target.get("hull") or world
    if vessel is not None:
        from freesail.world.crews import station_world

        try:
            hull = station_world(world, vessel.id)[1]
        except ValueError:
            return
    station = str(target["station"])
    rule = seating(hull, station, model)
    if not rule.ok:
        raise _error(rule.why)
    if rule.ask_again:
        raise _error(
            f"{model} left this game by its own word. The consent question is put to it again "
            "only by the owner, at a door: the director seats no model that has said so."
        )
    h = _there((getattr(hull, "agents", None) or {}).get(station))
    mine = [left for left in (leavings_on(h) if h is not None else []) if left.identity == model]
    if mine and mine[-1].how == STOOD_DOWN and mine[-1].by == f"the {station}":
        raise _error(
            f"{model} stood down from {target['what']} by its own word. The director does not "
            "put it back there; the owner may, at a door."
        )


def _leavings(h: Any) -> int:
    """How many leavings the station has had: what tells a station as a drop left it from one
    left again since."""
    return len(getattr(getattr(h, "agent", None), "leavings", None) or ())


def _book_stands(world: Any, key: str, entry: dict[str, Any]) -> bool:
    """Whether a seat kept in the book is still the director's to seat again: its station
    released, and left by nobody since the drop that ended the seat; and her ship not taken."""
    if _over(world, key, entry):
        return False
    h = holder_of_seat(world, key, entry)
    if h is None:
        return True  # (her hull not made, or not yet: nothing has been at the station since)
    return bool(h.agent.released) and _leavings(h) == int(entry.get("leavings", _leavings(h)))


def kept_for(world: Any, ship: str, station: str, model: str) -> str | None:
    """The key of a seat kept in the book for this model at this station, still the director's
    to seat again, or None (`agents.remote.Desk.station` asks it for a door that spends the
    owner's key)."""
    from freesail.world.hulls import world_of

    book = getattr(world_of(world), "director_seats_ended", None) or {}
    for key, entry in book.items():
        if entry.get("model") == model and _where(key, entry) == (ship, station):
            if _book_stands(world, key, entry):
                return key
    return None


def _dropped(h: Any, seat: dict[str, Any]) -> bool:
    """Whether the seat's station was last left by its door's going (it closed, its client was
    cut and did not come back) and by nobody's word: not the model's own stand-down or
    withdrawal, not the captain's, the owner's or the director's."""
    from freesail.agents.remote import DOORS

    if h is None or h.model_name != seat.get("model"):
        return False
    last = (getattr(h.agent, "leavings", None) or ())[-1:]
    return bool(last) and last[0].by in {by for _program, by in DOORS.values()}


def _used(world: Any, seat: dict[str, Any], h: Any) -> int:
    """What a seat has used of its budget: its samples, or the seconds of its hours."""
    if seat.get("unit") == "hours":
        return _run_s(world, seat)
    used = int(getattr(getattr(h, "agent", None), "samples", 0) or 0)
    return max(0, used - int(seat.get("samples_at", 0) or 0))


def stand_down_spent(world: Any, key: str, replayed: bool = False) -> bool:
    """A seat whose budget is spent (or its hours within the minute) is ended NOW, and its
    station stood down with the budget's reason: done by the desk when the station has had
    its last word (`agents.remote.Desk.tend_stand_downs`), which has told it "nothing more is
    asked of you". Before this it was stood down at the next minute's look, and with the clock
    held it was given turns after it had been told so. An input of its own kind, so that a
    replay does it at the same point. Whether it was done: not where the seat is gone or its
    station is no longer its model's."""
    seat = _seats(world).get(key)
    h = holder_of_seat(world, key, seat) if seat is not None else None
    if seat is None or h is None or h.agent.released or h.model_name != seat.get("model"):
        return False
    if not replayed:
        inputs = getattr(world, "inputs", None)
        if inputs is not None:
            inputs.append({"tick": world.clock.tick, "seat_spent": key})
    why = budget_words(seat)
    _seats(world).pop(key, None)
    _log(world, f"The seat stood down: {seat_words(world, key, seat)}; {why}.")
    _end_voice(world, key, seat, why)
    h.stand_down(why, by="the director")
    return True


def _end_voice(world: Any, key: str, seat: dict[str, Any], why: str) -> None:
    if key.startswith(f"{VOICE}/"):
        _unbind_voice(world, str(seat.get("station") or ""), f"the director's seat ends: {why}")


def _log(world: Any, text: str) -> None:
    """A line in the director's log (`director.seat`), never the play log."""
    from freesail.agents import director as director_mod

    # on the director's own hull, the player's, whichever is followed (package 97)
    director_mod.log_of(world).append(director_mod.director_hull(world), text, kind="director.seat")


# ---------------------------------------------------------------------------
# The voice of a person
# ---------------------------------------------------------------------------

VOICE_BRIEF = (
    "You are the voice of {person}, {where}: a person of the voyage whom nobody else holds, "
    "seated by the director under the owner's grant. You speak as him and nobody else: "
    "'say <words>' is his words where he stands, heard by whoever is there; you may ask "
    "or tell a station something, answer a question put to you (the answer tool), keep "
    "your journal, read the readings the game gives a person where he is, stand by until "
    "an event or a bell, and leave. You give no order of any ship, and you are not asked "
    "to give one; there is no deck at this station. What you say he pays or gives is his "
    "words until the game does it.\n\n"
    "Your seat has a budget the director gave it, in samples or hours, run on the owner's "
    "key: when it is spent the game stands you down with the reason.\n\n"
    "Two ways to stop, which are not one another:\n"
    "- Stand down: stand_down(note). The game is saved, your note is journaled, and the "
    "station is released.\n"
    "- Withdraw: the token, or opt_out, as said above.\n\n"
    "Candour is welcome; anything you want on the record, put in your journal."
)


def voice_where(world: Any, name: str) -> str:
    """Where a voice's person is ("aboard", "ashore at Falmouth"), for the situation that
    follows its brief (package 117); "" for a station that is no person's voice."""
    stations = getattr(world, "stations", None)
    try:
        kind = stations.kind_of(name) if stations is not None else None
    except Exception:  # noqa: BLE001
        kind = None
    if kind != VOICE_KIND:
        return ""
    person = stations.holder(name)
    if person is None or name != _voice_name(person):
        return ""  # a passenger's own station, or nobody's
    if getattr(person, "aboard", True):
        return "aboard"
    ports = getattr(world, "ports", None)
    port = ports.ports.get(person.port) if (ports is not None and person.port) else None
    return f"ashore at {port.name}" if port is not None else "ashore"


def voice_station(world: Any, name: str, policy: Any = None) -> Any:
    """The station of a person's voice (`VOICE_KIND`'s domain, bound to him): the
    passenger's station with his brief and his outline in place of the passenger's."""
    import dataclasses

    from freesail.agents.agent import (
        A_WATCH_S,
        PASSENGER_DOMAIN,
        PERSON_WORDS,
        Authority,
        Station,
        station_outline,
    )
    from freesail.agents.agent import passenger as passenger_station

    stations = getattr(world, "stations", None)
    person = stations.holder(name) if stations is not None else None
    base = passenger_station(policy, world=world)
    if person is None:
        return dataclasses.replace(base, name=name)
    return Station(
        name,
        Authority.PASSENGER,
        policy or base.policy,
        A_WATCH_S,
        # his name and where he is are the game's, in the situation (package 117)
        VOICE_BRIEF.format(person=PERSON_WORDS, where="where the situation says"),
        domain=PASSENGER_DOMAIN,
        person=person.name,
        rank=getattr(person, "role", "") or "",
        drill=False,
        outline=station_outline(world, name),
    )
