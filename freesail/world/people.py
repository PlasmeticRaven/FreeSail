"""The people (spec M5 §22; package 35): the named few, each with a name, a role, a
skill where a system reads it, a place and a state.

The inward minimum of `docs/design/InwardAndOutward.md` and no more. The crew of
milestone 3 stays counts and ratings; these are the few the story names: the captain,
the master (package 33a's `Master`, now a person whole), the lieutenants or the mates,
the surgeon, the purser, the boatswain, the carpenter, the sailmaker, the master's
mates, and a midshipman or a boy as the messenger. Each is a sailor of the muster, found
by his post or drawn from his station by the ship file's `crew.people` list
(`tools/gen_ships.py` writes it; no ship is special-cased), so his name is the muster's
and the counts of spec M3 §2.3 are what they were. The pilot comes aboard as a person
too (`freesail.world.dealings`), borne as a supernumerary as the Regulations have him.

A person's **place** is one of `freesail.world.places.PLACES`; his **state** is read
from it and from the watch bill: on deck, below, asleep (a watch-keeper in his watch
below at night), ashore, in the boat, sick, or occupied by a task until a tick. Orders
move people where the period's orders did: `send for the master` and `pass the word
for the carpenter` bring a man to where the captain is by the messenger, who takes
`PASS_THE_WORD_S` to find him; `go below` and `come on deck` move the captain between
the cabin and the quarterdeck; the boat's going and coming carry a person ashore and
back. A task that occupies a person (the lunar, the day's work, the boat) says so in the
log and refuses a second call on him in words (`People.occupy`, `People.free`).

A **message** reaches the captain where he is, through what the ship models (truth 68):
it comes aboard in the boat or with the pilot (`People.message_aboard`), the messenger
carries it to the cabin door or the quarterdeck (`PASS_THE_WORD_S` later), and the log
says each step in order; never a line from nowhere.

**The wardroom** (spec M6 §2; package 40). Each ship's station holders are people with a
rank, a station aboard, a place, a state and a character outline (the proposal's §3.5: a
few traits, a line of history, a station brief), written as data in
`data/people/<ship>.yaml` (`load_wardroom`, `Wardroom`) and read here: a person of the
muster is given his outline by his role, in the file's order where a role is held twice
(the two master's mates). The harness's stations bind to a person by the file's
`stations:` (`People.holder`: the captain's station to the captain, the officer of the
watch's to the first lieutenant or the mate), and the binding is read, never a name in
code; a ship without a file keeps the old rule (the officer the first lieutenant, the
lieutenant or the mate; the captain whoever commands). The generator draws the same
file's posts and drawn roles into the ship file, so the muster and the people agree. The
names stay the muster's, drawn under the seed; a scenario may name any person by his
role (`people: [{role: master, name: Mr Pentreath}]` renames the master; a role the
muster has not got is a person added, as before).

**People made from words, and the company's people by trade** (spec M7b §8; package 52).
A person may be made from the director's or the player's words (`person: make "Mr Fox", a
Guernsey pilot of sixty, ashore at Brest, who knew the captain's father`; `freesail.world.
orders`): a name, a role or none, an age, a place aboard or a port ashore and a line of
history, kept as his outline (`Outline.age`, `Outline.said`, the words he was made from),
among the world's people from then on, saved and replayed as the world order that made him
is. He may come aboard, be bound to a station of the ship, go ashore and leave her at a
port. And a man of the muster whom the named few do not hold (the cook, the cooper, a
steward: an idler by his trade) is found by his trade when the director's voice reaches for
him (`of_the_company`): drawn from the muster under his own name, at his trade's place (the
cook at the galley), and one of the people from then on. Nothing draws him otherwise, so a
world in which nobody speaks as him or asks him is as it was.
"""

from __future__ import annotations

import functools
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path
from typing import Any

import yaml

from freesail import units
from freesail.core.events import Severity
from freesail.world.places import PLACES, place_words

__all__ = [
    "PASS_THE_WORD_S",
    "PEOPLE_DIR",
    "ROLE_WORDS",
    "TRADE_PLACES",
    "WATCH_KEEPERS",
    "Message",
    "Outline",
    "People",
    "Person",
    "Wardroom",
    "load_wardroom",
    "wardroom_path",
]

# The wardroom files, one a ship file, by the ship file's stem (`frigate-36.yaml` reads
# `data/people/frigate-36.yaml`).
PEOPLE_DIR = Path(__file__).resolve().parents[2] / "data" / "people"

# The messenger's time to find a man about the ship and bring him aft, or to carry a
# letter from the gangway to the cabin door: a minute (judgement; a frigate is a hundred
# and forty feet long and the man may be below).
PASS_THE_WORD_S = 60
# how often a ship asks whether she has drawn beyond a boat's pull of her own people standing in
# another ship (carried fault 530)
PARTED_EVERY_S = 60
# ...and how near she must have come again before the word is said anew: half a boat's pull.
# Said again at every crossing of the pull itself, two ships wavering about a mile apart heard it
# thirty-one times in an hour (the door's reader's should on f733cb42). JUDGEMENT
PARTED_AGAIN_SHARE = 0.5

# Where the man in whose place the officer of the watch stands is, in the people's words
# (package 37g, item 10): with the watch while the station has the deck, and off watch
# while it is seated without it.
ON_DECK_WORDS = "on deck, with the watch"
OFF_WATCH_WORDS = "off watch"

# The roles that keep a watch and sleep in the other at night (Luce 1884 ch. XX: the
# lieutenants and the master's mates and midshipmen by watches; the first lieutenant,
# the master and the standing officers keep no watch), paired with the watch each keeps
# in turn: the second lieutenant the starboard, the third the larboard, and so down
# (judgement: the bill's custom, not a page).
WATCH_KEEPERS = (
    "second lieutenant",
    "third lieutenant",
    "lieutenant",
    "mate",
    "master's mate",
    "midshipman",
    "boy",
)

# The words a role is asked for by, each to the post or role as the ship file names it.
ROLE_WORDS: dict[str, str] = {
    "captain": "captain",
    "commander": "commander",
    "master": "master",
    "the master": "master",
    "first lieutenant": "first lieutenant",
    "first": "first lieutenant",
    "second lieutenant": "second lieutenant",
    "third lieutenant": "third lieutenant",
    "lieutenant": "lieutenant",
    "mate": "mate",
    "second mate": "second mate",  # the merchant brig's (package 68)
    "surgeon": "surgeon",
    "doctor": "surgeon",
    # package 73 (spec M7 §11): the marines' officer and sergeant
    "lieutenant of marines": "lieutenant of marines",
    "marine officer": "lieutenant of marines",
    "officer of marines": "lieutenant of marines",
    "the marines officer": "lieutenant of marines",
    "sergeant of marines": "sergeant of marines",
    "sergeant": "sergeant of marines",
    "the sergeant": "sergeant of marines",
    "purser": "purser",
    "boatswain": "boatswain",
    "bosun": "boatswain",
    "carpenter": "carpenter",
    "sailmaker": "sailmaker",
    "sail maker": "sailmaker",
    "gunner": "gunner",
    "master at arms": "master-at-arms",
    "masters mate": "master's mate",
    "master's mate": "master's mate",
    "midshipman": "midshipman",
    "mid": "midshipman",
    "boy": "boy",
    "messenger": "messenger",
    "pilot": "pilot",
}

# Where a man of the muster by his trade is found when the director's voice reaches for him
# (package 52; `People.of_the_company`): the cook at his coppers in the galley, the cooper
# at his casks in the hold, the stewards and servants with their masters aft and below,
# the clerk at the captain's papers (judgement: where the trade's work is; any other trade
# on the deck).
# The captain's writing (package 65, step 6; the design's §9): a book drafted is written in
# the cabin, and the task's words; his own to leave by his own move.
WRITING = "writing"
WRITING_MINUTES = 5

TRADE_PLACES: dict[str, str] = {
    "cook": "galley",
    "cooper": "hold",
    "steward": "gunroom",
    "servant": "gunroom",
    "surgeon's mate": "gunroom",
    "clerk": "cabin",
    "sailmaker's crew": "sail_room",
}


@dataclass(frozen=True)
class Outline:
    """A station holder's character outline (the proposal's §3.5; spec M6 §2), as the
    wardroom file gives it: his rank, his station aboard in words, his place when
    nothing calls him elsewhere, a few traits, a line of history and a station brief."""

    role: str
    rank: str = ""
    station: str = ""
    place: str = ""
    traits: tuple[str, ...] = ()
    history: str = ""
    brief: str = ""
    post: bool = False  # a post of the muster (crew.posts)
    drawn: dict[str, str] = field(default_factory=dict)  # {station, rating} for a drawn role
    messenger: bool = False
    note: str = ""  # the generator's note above the role's line in the ship file
    # a person made from words (package 52): his age in years (0 for none said) and the
    # words he was made from, as given
    age: int = 0
    said: str = ""

    def words(self, name: str) -> str:
        """The outline in a sentence or two, for a brief and for `where is`."""
        if self.said:
            # a person made from words (package 52): his name, who he is, his age and his
            # history in one sentence, as the words gave them
            said = [name, self.rank, *self.traits]
            if self.age:
                said.append(_age_words(self.age))
            said += [h.strip() for h in self.history.split(";")]
            return " ".join((", ".join(x for x in said if x).rstrip(".") + ".").split())
        head = f"{name}, {self.rank}" if self.rank else name
        parts = [head]
        if self.traits:
            parts[0] += f": {', '.join(self.traits)}"
        if self.history:
            parts.append(self.history.rstrip("."))
        text = ". ".join(parts) + "."
        if self.brief:
            text += (
                f" His station, {self.station}: {self.brief.strip()}"
                if self.station
                else (f" His station: {self.brief.strip()}")
            )
        return " ".join(text.split())


@dataclass(frozen=True)
class Wardroom:
    """One ship's wardroom file read: the outlines in the file's order, and the harness's
    stations each bound to a role."""

    path: str
    ship_file: str
    outlines: tuple[Outline, ...]
    stations: dict[str, str]  # the harness's station name -> a role
    # package 45c: a station whose name is not its kind's, by name -> its kind (`second
    # officer: {kind: officer of the watch, holder: second lieutenant}`); empty for a file
    # whose every station is named as its kind
    kinds: dict[str, str] = field(default_factory=dict)

    @property
    def posts(self) -> list[str]:
        return [o.role for o in self.outlines if o.post]

    @property
    def drawn(self) -> list[Outline]:
        return [o for o in self.outlines if o.drawn]

    def role_of(self, station: str) -> str | None:
        return self.stations.get(" ".join(str(station).lower().split()))


def wardroom_path(ship_file: str | Path | None) -> Path | None:
    """The wardroom file a ship file reads, or None when the ship has none."""
    if not ship_file:
        return None
    p = PEOPLE_DIR / f"{Path(str(ship_file)).stem}.yaml"
    return p if p.is_file() else None


@functools.lru_cache(maxsize=16)
def _wardroom(path: str) -> Wardroom:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"{path}: a wardroom file is a mapping of ship, stations and wardroom.")
    outlines: list[Outline] = []
    for i, entry in enumerate(raw.get("wardroom") or []):
        if not isinstance(entry, dict) or not str(entry.get("role") or "").strip():
            raise ValueError(f"{path}, wardroom {i + 1}: an entry is a mapping with a role.")
        drawn = entry.get("drawn") or {}
        if drawn and not isinstance(drawn, dict):
            raise ValueError(f"{path}, wardroom {i + 1}: drawn is {{station, rating}}.")
        place = str(entry.get("place") or "").replace(" ", "_")
        if place and place not in PLACES:
            raise ValueError(
                f"{path}, wardroom {i + 1}: '{place}' is no place aboard ({', '.join(PLACES)})."
            )
        outlines.append(
            Outline(
                role=" ".join(str(entry["role"]).lower().split()),
                rank=str(entry.get("rank") or "").strip(),
                station=str(entry.get("station") or "").strip(),
                place=place,
                traits=tuple(str(t).strip() for t in (entry.get("traits") or [])),
                history=str(entry.get("history") or "").strip(),
                brief=" ".join(str(entry.get("brief") or "").split()),
                post=bool(entry.get("post")),
                drawn={str(k): str(v) for k, v in drawn.items()},
                messenger=bool(entry.get("messenger")),
                note=" ".join(str(entry.get("note") or "").split()),
            )
        )
    stations: dict[str, str] = {}
    kinds: dict[str, str] = {}
    for k, v in (raw.get("stations") or {}).items():
        name = " ".join(str(k).lower().split())
        if isinstance(v, dict):
            # package 45c: a kind beside the holder, where the name is not the kind's
            holder = v.get("holder")
            if not holder:
                raise ValueError(f"{path}, stations: the {name}'s station wants a holder.")
            stations[name] = " ".join(str(holder).lower().split())
            if v.get("kind"):
                kinds[name] = " ".join(str(v["kind"]).lower().split())
        else:
            stations[name] = " ".join(str(v).lower().split())
    roles = {o.role for o in outlines}
    for station, role in stations.items():
        if role not in roles:
            raise ValueError(
                f"{path}, stations: the {station}'s station is bound to '{role}', which the "
                "wardroom has not got."
            )
    return Wardroom(path, str(raw.get("ship") or ""), tuple(outlines), stations, kinds)


def load_wardroom(ship_file: str | Path | None) -> Wardroom | None:
    """The wardroom file of a ship file (`data/people/<stem>.yaml`), read once; None for
    a ship without one. Raises ValueError in words for a file that cannot be read."""
    p = wardroom_path(ship_file)
    return _wardroom(str(p)) if p is not None else None


# The watches a post may head (package 75, the lead's ruling 11 of 2026-11-13).
POST_WATCHES = ("starboard", "larboard")


@functools.lru_cache(maxsize=16)
def _post_watches(path: str) -> tuple[tuple[str, str], ...]:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    out: list[tuple[str, str]] = []
    for i, entry in enumerate(raw.get("wardroom") or []):
        if not isinstance(entry, dict) or entry.get("watch") is None:
            continue
        heads = " ".join(str(entry["watch"]).lower().split())
        role = " ".join(str(entry.get("role") or "").lower().split())
        if not entry.get("post"):
            raise ValueError(
                f"{path}, wardroom {i + 1}: the {role} heads the {heads} watch, but only a post "
                "heads a watch (the merchantman's master and mate)."
            )
        if heads not in POST_WATCHES:
            raise ValueError(
                f"{path}, wardroom {i + 1}: the {role} heads the {heads!r} watch; say starboard "
                "or larboard."
            )
        out.append((role, heads))
    return tuple(out)


def post_watches(ship_file: str | Path | None) -> dict[str, str]:
    """The watch each post heads where the ship's wardroom file gives one, {post: "starboard" or
    "larboard"} (package 75, the lead's ruling 11 of 2026-11-13: a merchantman's master and mate,
    who haul with it on deck where its whole number is under the work's want; the master the
    larboard and the mate the starboard, JUDGEMENT, the mate's as the people's turn keeps them,
    `WATCH_KEEPERS`). Read at the muster into `Crew.post_watches` (`api.session.attach_crew`);
    empty for a ship without a wardroom file or whose posts keep no watch. Raises ValueError in
    words for a watch that is not one, or one given to a role that is no post."""
    p = wardroom_path(ship_file)
    return dict(_post_watches(str(p))) if p is not None else {}


# A person made as aboard before a registry has adopted him (package 84, step 2): he is
# aboard his home hull, whichever that proves to be when `People.add` or `People._build`
# adopts him; the sentinel is never a hull's id and never outlives the adoption.
ABOARD_HOME = "aboard his home hull"


@dataclass(init=False)
class Person:
    """One of the named few. `mirror` is package 33a's `Master` for the master, whose
    place and occupation the reckoning keeps; this person reads and writes through it.
    `outline` is his character outline from the wardroom file (package 40), None for a
    person the file does not know (the pilot, a scenario's supercargo); `station` is the
    harness's station bound to him by the file ("" for none).

    **His whereabouts** (package 84, step 2; the design's §2.3): `hull` is the id of the
    hull he is in now (None ashore or in a boat) and `home` the hull that keeps him (his
    muster's ship, or the ship whose World made him from words); `aboard` is the view of
    the first as a bool, read everywhere it was and written as it was (`aboard = True` puts
    him back in his home hull, `False` takes him out of every hull), so that the thirty
    places that move a person stand and the bool rides the pinned lines' data as before.
    `place` is his place aboard, or 'shore', 'boat' or 'cutter'; `port` and `ashore_at` say
    where ashore."""

    id: str
    name: str  # "Mr Harvey", "Captain Bowen", "the pilot, Mr Pascoe of Falmouth"
    role: str
    skill: float
    place: str = "quarterdeck"
    hull: str | None = None
    home: str = ""
    sick: bool = False
    messenger: bool = False
    watch: str | None = None  # "starboard" or "larboard" for a watch-keeper
    occupied_until: int | None = None
    occupied_with: str = ""
    # a move in hand: where he is going, when he gets there, and the line to say
    pending: tuple[str, int, str] | None = None
    mirror: Any = None
    sailor_id: str | None = None
    port: str | None = None  # the pilot's port
    up: bool = False  # called from his watch below: not asleep again until his watch
    outline: Outline | None = None
    station: str = ""
    # his hunger, thirst and fatigue (package 54; `world.needs.Needs`), made at the first
    # look: None for a person of a checkpoint from before, and until then
    needs: Any = None

    # the place ashore he went to at his port (package 53; spec M7b §14: the quay, the
    # market, ...; `places.port_places`): "" for where his role is found, or the quay
    ashore_at: str = ""
    # dead (package 73, spec M7 §16a): his station ended, the command passed by the bill
    dead: bool = False
    # a prisoner's confinement (package 74, spec M7 §18, §19; the place's knowledge's hook,
    # `docs/design/Design-PlaceKnowledge.md` §12): the place aboard he may not leave ("hold",
    # "cabin"; "" for a free man), which `movement.go` refuses in words; a class default,
    # so that a checkpoint from before loads with nobody confined
    confined_to: str = ""
    # the captive's liberty (package 74, the design's §3.2): the places his parole gives him
    # beyond the one he is confined to; () for none
    liberty: tuple[str, ...] = ()
    # the cartel carrying him (her vessel's id) while he is in her, "" else
    cartel: str = ""
    # his parole where a captor has released him on it (package 151, step 1, road A): who took
    # it, when, and until what ({"by", "tick", "until": "exchanged"}); None for one who has given
    # none; a class default, so that a checkpoint from before loads with nobody on parole
    paroled: dict | None = None

    def __init__(
        self,
        id: str,
        name: str,
        role: str,
        skill: float,
        place: str = "quarterdeck",
        aboard: bool = True,
        sick: bool = False,
        messenger: bool = False,
        watch: str | None = None,
        occupied_until: int | None = None,
        occupied_with: str = "",
        pending: tuple[str, int, str] | None = None,
        mirror: Any = None,
        sailor_id: str | None = None,
        port: str | None = None,
        up: bool = False,
        outline: Outline | None = None,
        station: str = "",
        needs: Any = None,
        ashore_at: str = "",
        dead: bool = False,
        hull: str | None = None,
        home: str = "",
    ) -> None:
        self.id = id
        self.name = name
        self.role = role
        self.skill = skill
        self.place = place
        self.home = home
        # aboard his home hull until the registry adopts him, or the hull said, or ashore
        self.hull = hull if hull is not None else (ABOARD_HOME if aboard else None)
        self.sick = sick
        self.messenger = messenger
        self.watch = watch
        self.occupied_until = occupied_until
        self.occupied_with = occupied_with
        self.pending = pending
        self.mirror = mirror
        self.sailor_id = sailor_id
        self.port = port
        self.up = up
        self.outline = outline
        self.station = station
        self.needs = needs
        self.ashore_at = ashore_at
        self.dead = dead

    @property
    def aboard(self) -> bool:
        """Whether he is in a hull (his own or another's); the bool every reading and every
        move used before the whereabouts were his (package 84, step 2)."""
        return self.hull is not None

    # the hull he was last in, while he is ashore or in a boat: a visitor's boat is hers, and his
    # word is his own there and not her captain's (carried fault 303)
    left_hull = ""

    @aboard.setter
    def aboard(self, value: bool) -> None:
        if not value and self.hull is not None:
            self.left_hull = str(self.hull)
        self.hull = (self.home or ABOARD_HOME) if value else None

    def visited(self, hull_id: str) -> bool:
        """Whether he is ashore or in a boat from this hull, which is not his own."""
        here = str(hull_id or "")
        return not self.aboard and self.left_hull == here != str(self.home or here)

    @property
    def rank(self) -> str:
        """His rank in words: the outline's, else his role."""
        return self.outline.rank if self.outline is not None and self.outline.rank else self.role

    def outline_words(self) -> str:
        """His outline in a sentence or two; his name and role alone without one."""
        if self.outline is None:
            return f"{self.name}, {self.role}."
        return self.outline.words(self.name)

    @property
    def where(self) -> str:
        """His place now: the room he is in, and for the master at a piece of the reckoning's
        work below the gunroom, where he does it. There is the one place for him (carried fault
        314): the reckoning kept another, moved by its own hours, and a captain who is the master
        read as on the quarterdeck while every order was refused him from his cabin."""
        at_work = self.mirror is not None and self.aboard and self.mirror.occupied
        if at_work and self.mirror.place == "below":
            return self.place if PLACES.get(self.place, PLACES["gunroom"]).below else "gunroom"
        if self.mirror is not None and self.aboard and self.place == "deck":
            return "quarterdeck"  # a master's place on deck, as it always read
        return self.place

    @where.setter
    def where(self, place: str) -> None:
        if self.mirror is not None:
            self.mirror.place = "on deck" if place in ("quarterdeck", "deck", "tops") else "below"
        self.place = place

    @property
    def occupied(self) -> bool:
        if self.mirror is not None:
            return bool(self.mirror.occupied)
        return self.occupied_until is not None

    @property
    def task(self) -> str:
        return self.mirror.occupied_with if self.mirror is not None else self.occupied_with

    @property
    def surname(self) -> str:
        return self.name.split()[-1].rstrip(",")

    def to_dict(self) -> dict[str, Any]:
        d = {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "skill": round(self.skill, 2),
            "place": self.where,
            "aboard": self.aboard,
            "occupied_with": self.task,
        }
        # the wardroom's rank and station (package 40) are not here: this dict rides the
        # log's lines as data (`person.came`), which every pinned passage's digest is over,
        # and the people's lines do not move for a file that says who is who. They are
        # read from the person (`rank`, `station`, `outline_words`) and `wardroom_lines`.
        return d


@dataclass
class Message:
    """A letter or a word for someone aboard, carried by the boat or the pilot."""

    text: str
    origin: str  # "Brest", "the port admiral"
    to: str = "captain"
    carried_by: str = "the boat"
    to_hull: str = ""  # the hull it is for when not the player's ship (package 84, step 9)
    # the letter as a thing of the world once it is aboard (package 100, step 2): its id in
    # the registry; "" for a letter still with its carrier, or one of a checkpoint from
    # before, which is made a thing at the load (`letters_as_things`)
    thing: str = ""


def _ship_is_no_more(hulls: dict[str, Any], home: Any) -> bool:
    """Whether a man's own ship is not among the hulls, or is the game's first hull gone from
    the sea and kept (`hulls.gone`): one of hers rescued aboard another had his move never
    finished, "on his way already" for good (carried fault 508's trap, for the first hull)."""
    from freesail.world.hulls import gone

    hull = hulls.get(str(home or ""))
    return hull is None or gone(hull)


def _unused(wanted: str, taken: set[str]) -> str:
    """`wanted`, or it with a count after it, so that it is no id of `taken`."""
    out, n = wanted, 2
    while out in taken:
        out = f"{wanted}:{n}"
        n += 1
    return out


class Registry:
    """**The persons and the things of the world, one registry** (package 84, step 2; the
    design's §2.3), kept on the World (`world.registry`) and shared by every World of the
    game (a crewed ship's World is given its parent's). The persons are kept in one list
    per home hull (`by_home`, the hulls in the order they registered, the World's own
    first, so that the player's company comes first as it did), and each hull's company
    (`People`) is a view of its own list; `persons()` is everyone, `aboard(hull)` whoever is
    in a hull now, hers or not; the things are one list (`things`), each with the hull it
    lies in (`Thing.hull`) or its keeper, so that a thing a person carries aboard another
    ship goes with him. Hearing and reach read the registry (`hearing.people_hearing`,
    `things.keeper_of`), the company's own orders read the company (`People.find`,
    `holder`, `send_for`), and `People.find_anywhere` reaches the rest."""

    def __init__(self) -> None:
        self.hulls: list[str] = []
        self.by_home: dict[str, list[Person]] = {}
        self.companies: dict[str, Any] = {}
        self.things: list[Any] = []

    def register(self, company: People) -> list[Person]:
        """A hull's company registered: its list of persons, made when first seen."""
        hid = company.hull_id
        if hid not in self.by_home:
            self.by_home[hid] = []
            self.hulls.append(hid)
        self.companies[hid] = company
        return self.by_home[hid]

    def unregister(self, hull_id: str, keep: Any = ()) -> None:
        """A hull gone (her voyage done, or lost): WHO AND WHAT GO WITH HER IS ASKED HERE, of each
        person and each thing, by its ship and not by a post's name (package 151; carried faults
        507 and 508, the owner's two long games of December 2026).

        THE PEOPLE WHO GO are those of her company who are IN her. One of hers who stands in
        another hull, in a boat or ashore is somebody still: he stays in the registry under her
        id, of a ship that is no more (her whole company went, wherever each man stood: people
        brought off a sinking ship by our boat vanished from our deck when she foundered).
        `keep` names others to be kept besides.

        THE THINGS THAT GO are those lying in her and those kept by one who goes, asked as
        `things._keeps` asks it: his id AND his ship. A post's id is the same in every ship
        ("captain"), and every thing a captain kept went with any ship that had one: our own
        captain's sealed orders, when a consort's voyage ended."""
        from freesail.world.things import _keeps

        persons = self.by_home.pop(hull_id, [])
        self.companies.pop(hull_id, None)
        if hull_id in self.hulls:
            self.hulls.remove(hull_id)
        stay = [
            p
            for p in persons
            if any(p is k for k in keep)
            or (not getattr(p, "dead", False) and str(p.hull or "") != hull_id)
        ]
        if stay:
            self.by_home[hull_id] = stay  # in `persons()` still, of a hull that is gone
        going = [p for p in persons if not any(p is k for k in stay)]
        others = self.persons()

        def goes(t: Any) -> bool:
            if not t.keeper:
                return str(t.hull or "") == hull_id
            if any(_keeps(t, p) for p in others):
                return False  # somebody who is in the world still keeps it
            return any(_keeps(t, p) for p in going)

        self.things = [t for t in self.things if not goes(t)]

    def company(self, hull_id: str) -> list[Person]:
        """The persons a hull keeps (her company, wherever each is now): the list itself."""
        if hull_id not in self.by_home:
            self.by_home[hull_id] = []
            self.hulls.append(hull_id)
        return self.by_home[hull_id]

    def aboard(self, hull_id: str) -> list[Person]:
        """The persons in a hull now, hers or another's."""
        return [p for p in self.persons() if p.hull == hull_id]

    def persons(self) -> list[Person]:
        """Everyone, the hulls' companies in the order the hulls registered."""
        out: list[Person] = []
        for hid in self.hulls:
            out.extend(self.by_home.get(hid, ()))
        for hid, persons in self.by_home.items():
            if hid not in self.hulls:
                out.extend(persons)
        return out

    def people_of(self, hull_id: str) -> Any:
        """The company object (`People`) of a hull, or None."""
        return self.companies.get(hull_id)

    def adopt(self, person: Person, home: str) -> Person:
        """A person given his home where he has none, and put aboard it where he was made
        as aboard (`ABOARD_HOME`)."""
        if not person.home:
            person.home = home
        if person.hull == ABOARD_HOME:
            person.hull = person.home
        return person

    def remove(self, person: Person) -> None:
        for persons in self.by_home.values():
            for i, p in enumerate(persons):
                if p is person:
                    del persons[i]
                    return

    def rehome(
        self, person: Person, hull_id: str, row: bool = False, commands: bool = False
    ) -> None:
        """A person given another home (a prize master, 74): moved between the lists. A
        company's ids are its muster's posts (`first_lieutenant`), so a man rehomed into a
        company that has his post already is told apart by his old home's id after a colon
        (`first_lieutenant:the ship`); `People.captain` and the records read the id as it
        stands after the move. With `row`, his muster row moves with him (package 60's moves:
        the take-up, the transfer, a boat's company joining); the prize master's road (74's)
        keeps his row in his captor's muster, as its counts are pinned."""
        from freesail.world.things import _keeps

        old_home = str(getattr(person, "home", "") or "")
        his = [t for t in self.things if _keeps(t, person)]
        self.remove(person)
        taken = {p.id for p in self.company(hull_id)}
        if person.id in taken:
            # told apart by his old home, and never an id she has already, by whatever road he
            # came (the last round, item 1: by way of a third ship two men bore one id)
            person.id = _unused(f"{person.id}:{person.home}", taken)
        person.home = hull_id
        self.company(hull_id).append(person)
        for t in his:
            # what he keeps goes with him: it is kept by his id AND his ship, and both are new
            # (a prize master with a letter, the player taking command of another ship with his
            # orders: kept by nobody in his new ship, he could not read, open or give them)
            t.keeper, t.keeper_home = person.id, str(hull_id)
        if row:
            self._row_follows(person, old_home, hull_id, commands=commands)

    def _row_follows(
        self, person: Person, old_home: str, hull_id: str, commands: bool = False
    ) -> None:
        """His muster row moved with him (package 60, the cut's reading, item 1: a person's row
        travels with the person): out of his old ship's muster and into his new one's as her
        watches stand (`musters.take_out`, `musters.join`), his `sailor_id` the id it has
        there (told apart by the ship he came from where hers has it already). Nothing where
        he has no row, or it is not in his old ship's muster."""
        sid = getattr(person, "sailor_id", None)
        if not sid or old_home == hull_id:
            return
        old_hull, new_hull = self._hull(old_home), self._hull(hull_id)
        if old_hull is None or new_hull is None:
            return
        old_crew = (getattr(old_hull.ship, "extra", None) or {}).get("crew")
        sailor = old_crew.by_id.get(sid) if old_crew is not None else None
        if sailor is None:
            return
        from freesail.world.musters import join, take_out

        post = sailor.post
        take_out(old_hull, [sailor])
        join(new_hull, [sailor], came_from=old_home)
        person.sailor_id = sailor.id
        # his post is his own and comes with his row (the last round, item 1): held in her
        # where she has nobody in it, else he is carried by his rating without it; the man who
        # takes her command holds her captain's post where nobody holds it
        crew = new_hull.ship.extra["crew"]
        if commands and "captain" not in crew.posts:
            post = "captain"
        if post and post not in crew.posts:
            sailor.post = post
            crew.reindex()

    def _hull(self, hull_id: str) -> Any:
        """The hull whose company is registered under `hull_id`, or None."""
        company = self.companies.get(hull_id)
        if company is None:
            return None
        from freesail.world.hulls import world_of

        root = world_of(getattr(company, "world", None))
        hulls = getattr(root, "hulls", None) or {}
        return hulls.get(hull_id)

    def adopt_old(self, company: Any, hull_id: str) -> None:
        """A `People` from a checkpoint written before the registry (its persons and things
        on its own dict, each person's `aboard` a bool): taken into this registry under
        the hull's id, the whereabouts written from the bool."""
        from freesail.world.places import PLACES

        persons = list(company.__dict__.pop("people", []) or [])
        things = list(company.__dict__.pop("things", []) or [])
        company.hull_id = hull_id
        for p in persons:
            was_aboard = p.__dict__.pop("aboard", True)
            if "home" not in p.__dict__ or not p.home:
                p.home = hull_id
            if "hull" not in p.__dict__ or p.hull == ABOARD_HOME:
                p.hull = hull_id if was_aboard else None
        for t in things:
            if "hull" not in t.__dict__:
                place = str(getattr(t, "place", "") or "")
                aboard = (place in PLACES and PLACES[place].aboard) or place == "boat"
                t.hull = hull_id if (aboard and not getattr(t, "keeper", "")) else None
        self.by_home.setdefault(hull_id, []).extend(persons)
        if hull_id not in self.hulls:
            self.hulls.append(hull_id)
        self.companies[hull_id] = company
        self.things.extend(things)

    def absorb(self, other: Registry, renames: dict[str, str] | None = None) -> None:
        """Another registry's persons and things taken into this one (a crewed ship's World
        from a checkpoint written before the registry, whose own was made at its load),
        the hull ids renamed where `renames` says."""
        renames = renames or {}
        for hid, persons in list(other.by_home.items()):
            new = renames.get(hid, hid)
            for p in persons:
                if p.home == hid:
                    p.home = new
                if p.hull == hid:
                    p.hull = new
            self.by_home.setdefault(new, []).extend(persons)
            if new not in self.hulls:
                self.hulls.append(new)
            company = other.companies.get(hid)
            if company is not None:
                company.hull_id = new
                self.companies[new] = company
        for t in other.things:
            if t.hull in renames:
                t.hull = renames[t.hull]
        self.things.extend(other.things)
        other.by_home, other.companies, other.things, other.hulls = {}, {}, [], []


class People:
    """The company of one hull: the named few, built from her muster at the first call
    (the composer musters the crew after the World is made, as the master is found:
    `reckoning`). Since package 84's step 2 the persons live in the World's one registry
    (`Registry`, `world.registry`), this object a view of the list the registry keeps for
    her hull (`people`), with her own letters in hand, her wardroom and the command's
    passing; `everyone` is the registry whole."""

    def __init__(self, world: Any) -> None:
        self.world = world
        self.hull_id = str(getattr(getattr(world, "own", None), "id", "") or "")
        self._built = False
        self.messages: list[tuple[Message, int]] = []  # letters in the messenger's hand (due tick)
        registry = getattr(world, "registry", None)
        if registry is None:
            # a World made without one (a stub of the tests'): a registry of its own
            registry = world.registry = Registry()
        registry.register(self)

    @property
    def registry(self) -> Registry:
        """The world's one registry of persons and things (`world.registry`)."""
        return self.world.registry

    @property
    def people(self) -> list[Person]:
        """The persons this hull keeps, the registry's own list for her."""
        return self.registry.company(self.hull_id)

    @people.setter
    def people(self, value: list[Person]) -> None:
        self.registry.by_home[self.hull_id] = list(value)

    @property
    def things(self) -> list[Any]:
        """The things of the world (spec M7b §17a; package 53b; `freesail.world.things`):
        the people's sibling, one list on the registry, moved by the same hands."""
        return self.registry.things

    @things.setter
    def things(self, value: list[Any]) -> None:
        self.registry.things = list(value)

    @property
    def everyone(self) -> list[Person]:
        """Every person of the world, this company first where it registered first."""
        self._build()
        return self.registry.persons()

    def discharge(self, keep: Any = ()) -> None:
        """This hull's persons and things out of the registry (her World dropped), but those
        of her company who were not in her (`Registry.unregister`)."""
        others = self._others_in_her_at_her_end()
        self._in_her_boat_at_her_end()
        self.registry.unregister(self.hull_id, keep)
        if self.registry.by_home.get(self.hull_id) or others:
            # some of hers are in the world still, or others were in her: her name is kept for
            # what is said of them ("mate of the Nancy", and not "of another ship")
            name = str(getattr(getattr(self.world, "ship", None), "name", "") or "")
            lost = self.registry.__dict__.setdefault("lost_ships", {})
            lost.setdefault(self.hull_id, {"name": name, "how": "is gone from the sea"})

    def _in_her_boat_at_her_end(self) -> None:
        """HER OWN PEOPLE IN HER BOAT WHEN SHE ENDS (player A's verdict on the stack, its edge
        2): two of hers pulling to us in her boat when she foundered stayed "in the boat" for
        ever; no order found them and the director could not bring them aboard. The least that
        makes them findable: her boat away to a ship that swims comes alongside that ship, and
        those in her come aboard there, said to that deck with what became of their ship. Who
        commands a boat of a ship that is gone is the owner's first check, and not built here;
        a boat of hers away to the shore, or to a ship gone too: one line, not built."""
        from freesail.world.boats import gone_down
        from freesail.world.movement import boat_without_her_ship, hull_of, put_aboard

        world = self.world
        state = getattr(getattr(world, "dealings", None), "boat", None)
        if state is not None and state.away and state.hull:
            # manned and away as a hull of her own: she is a boat of no ship from here, and
            # whoever is senior in her has her (carried fault 584)
            name = str(getattr(getattr(world, "ship", None), "name", "") or "ship")
            extra = getattr(getattr(world, "ship", None), "extra", None) or {}
            boat_without_her_ship(world, world, name, bool(extra.get("foundered")))
            return
        if state is None or not state.away or state.errand != "to_ship":
            return
        target = hull_of(world, state.to_hull)
        # whoever her boat has, hers or another ship's man carried in her (player A's should
        # at 7db3ffae2: our lieutenant in her boat stayed "in the boat" for good while her
        # gunner beside him came aboard): by the boat's own list, his id and his ship
        aboard = set(state.each("people"))
        in_her = [
            p
            for p in self.registry.persons()
            if p.hull is None
            and p.where == "boat"
            and not getattr(p, "dead", False)
            and (
                (p.id, str(p.home)) in aboard or ((p.id, None) in aboard and p.home == self.hull_id)
            )
        ]
        # THE HANDS IN HER, the same (player A's should on (6) and (7) together: twelve hands
        # on loan to us in her boat vanished without a line where named people came aboard):
        # into that ship's watches, each carrying whose books he is on (`Sailor.books`: the
        # lost ship's, or the ship's they were going home to)
        from freesail.world.musters import join, keep_books

        men = list(getattr(state, "hands", ()) or ())
        ours = target is not None and str(target.id) == self.hull_id
        if target is None or ours or gone_down(target) or not (in_her or men):
            return
        her = str(getattr(getattr(world, "ship", None), "name", "") or "the other ship")
        sank = bool((getattr(getattr(world, "ship", None), "extra", None) or {}).get("foundered"))
        for p in in_her:
            put_aboard(world, p, target, "quarterdeck", by=f"the {her}'s boat", said=False)
        if men:
            keep_books(men, self.hull_id)
            join(target, men, came_from=self.hull_id)
            state.hands = ()
        who = [f"{p.name}, {p.role}" if p.role else p.name for p in in_her]
        came = ""
        if who:
            names = who[0] if len(who) == 1 else f"{', '.join(who[:-1])}, and {who[-1]}"
            came = f"{names}, {'comes' if len(who) == 1 else 'come'} aboard"
        if men:
            from freesail.world.dealings import _count_words

            n = _count_words(len(men), "hand")
            verb = "comes" if len(men) == 1 else "come"
            hands = f"{n} of hers {verb} into our watches, on her books"
            came = f"{came}, and {hands}" if came else hands
        gone = "has gone down" if sank else "is gone from these waters"
        target.record(
            Severity.URGENT,
            "person.off_her_boat",
            f"The {her}'s boat is alongside: {came}. The {her} {gone} behind them.",
            data={
                "ship": self.hull_id,
                "people": [p.id for p in in_her],
                "hands": len(men),
                "sank": sank,
            },
        )

    def _others_in_her_at_her_end(self) -> list[Person]:
        """ANOTHER SHIP's PEOPLE IN HER WHEN SHE ENDS (package 151, carried fault 561, the other
        half of 508): one of ours aboard a ship that foundered was "aboard another ship" for
        good, held his post still, and was said to be fetched by a boat sent to her; nothing
        told his own deck. Where she SANK he is counted among those in her, lost with her (until
        the owner has ruled who takes to the boats), and where she only left the sea he is gone
        in her; either way his own ship's deck is told who, and no boat is promised. The
        player's own person is left as he was (one line, not built: a player aboard a ship that
        goes down)."""
        from freesail.world import knowledge
        from freesail.world.movement import hull_of

        world = self.world
        sank = bool((getattr(getattr(world, "ship", None), "extra", None) or {}).get("foundered"))
        try:
            player = knowledge.players_person(world)
        except Exception:  # noqa: BLE001  (a world with no player's person)
            player = None
        others = [
            p
            for p in self.registry.aboard(self.hull_id)
            if p.home != self.hull_id and not getattr(p, "dead", False) and p is not player
        ]
        her = str(getattr(getattr(world, "ship", None), "name", "") or "the other ship")
        by_home: dict[str, list[Person]] = {}
        for p in others:
            by_home.setdefault(str(p.home or ""), []).append(p)
            if sank:
                p.dead = True
                p.aboard = False
                p.where = "lost"
            p.left_hull = self.hull_id  # the ship he was last in, for the words said of him
        for home, theirs in by_home.items():
            deck = hull_of(world, home)
            if deck is None:
                continue
            who = [f"{p.name}, {p.role}" if p.role else p.name for p in theirs]
            names = who[0] if len(who) == 1 else f"{', '.join(who[:-1])}, and {who[-1]}"
            was = "was" if len(who) == 1 else "were"
            if sank:
                fate = "is lost with her" if len(who) == 1 else "are lost with her"
                text = f"{names}, {was} aboard the {her} when she went down, and {fate}."
            else:
                fate = "is gone in her" if len(who) == 1 else "are gone in her"
                text = (
                    f"{names}, {was} aboard the {her} when she left these waters, and {fate}: "
                    "no boat will fetch them from here."
                ).replace("fetch them", "fetch him" if len(who) == 1 else "fetch them")
            deck.record(
                Severity.URGENT,
                "person.lost" if sank else "person.gone",
                text,
                data={"ship": self.hull_id, "people": [p.id for p in theirs], "sank": sank},
            )
        self._lent_hands_at_her_end(her, sank)
        return others

    def _lent_hands_at_her_end(self, her: str, sank: bool) -> None:
        """Another ship's HANDS in her watches when she ends (package 151, S-B; the lead's ruling
        of 1 January 2027): they are that ship's people, named or not, and her deck is told of
        them by their number: "Twenty of ours lent to the Juno are lost with her."."""
        from freesail.world.dealings import _count_words
        from freesail.world.movement import hull_of

        mine = getattr(hull_of(self.world, self.hull_id), "dealings", None)
        for lender in list(getattr(mine, "hands_of", None) or {}):
            n = len(mine.hands_here_of(lender))
            deck = hull_of(self.world, lender)
            if not n or deck is None:
                continue
            fate = "lost with her" if sank else "gone in her, and no boat will fetch them"
            verb = "is" if n == 1 else "are"
            deck.record(
                Severity.URGENT,
                "company.lost" if sank else "company.gone",
                f"{_count_words(n, '').capitalize()} of ours lent to the {her} {verb} {fate}.",
                data={"ship": self.hull_id, "hands": n, "sank": sank},
            )

    # -- building -------------------------------------------------------------------

    def _build(self) -> None:
        if self._built:
            return
        self._built = True
        world = self.world
        ship = world.ship
        crew = (getattr(ship, "extra", None) or {}).get("crew")
        spec = getattr(getattr(ship, "spec", None), "crew", None)
        nav = getattr(world, "navigation", None)
        if crew is None:
            # a point ship, or one with no company: the captain alone, and the master of
            # the reckoning if there is one
            self.people.append(Person("captain", "the captain", "captain", 0.9))
            if nav is not None:
                self.people.append(
                    Person("master", nav.master.name, "master", nav.master.skill, mirror=nav.master)
                )
            for p in self.people:
                self.registry.adopt(p, self.hull_id)
            return
        used: set[str] = set()
        for post, sailor in crew.posts.items():
            name = _address(post, sailor.name)
            person = Person(
                post.replace(" ", "_").replace("'", ""),
                name,
                post,
                float(sailor.skill_deck),
                sailor_id=sailor.id,
            )
            if post == "master" and nav is not None:
                person.mirror = nav.master
            used.add(sailor.id)
            self.people.append(person)
        # the roles beyond the posts, each drawn from his station in id order
        counts: dict[str, int] = {}
        for role_spec in spec.people if spec is not None else []:
            from freesail.crew.model import Rating, Station

            station = Station(role_spec.station)
            wanted = Rating(role_spec.rating) if role_spec.rating else None
            pool = [
                s
                for s in crew.by_station.get(station, [])
                if s.id not in used and (wanted is None or s.rating is wanted)
            ]
            if not pool:
                pool = [s for s in crew.by_station.get(station, []) if s.id not in used]
            if not pool:
                continue
            sailor = pool[0]
            used.add(sailor.id)
            n = counts.get(role_spec.role, 0) + 1
            counts[role_spec.role] = n
            pid = role_spec.role.replace(" ", "_").replace("'", "") + (f"_{n}" if n > 1 else "")
            self.people.append(
                Person(
                    pid,
                    _address(role_spec.role, sailor.name),
                    role_spec.role,
                    float(sailor.skill_deck),
                    messenger=role_spec.messenger,
                    sailor_id=sailor.id,
                )
            )
        # the watch each watch-keeper keeps, in turn
        turn = 0
        for p in self.people:
            if p.role in WATCH_KEEPERS:
                p.watch = ("starboard", "larboard")[turn % 2]
                turn += 1
        # the officers start on the quarterdeck, the standing officers and the idlers'
        # chiefs at their stations below or on deck (judgement: where their work is; the
        # wardroom file says where, below, and this is the rule for a ship without one)
        for p in self.people:
            if p.role == "sailmaker":
                p.where = "sail_room"
            elif p.role in ("purser", "surgeon"):
                p.where = "gunroom"
            elif p.role in ("carpenter", "boatswain", "gunner", "master-at-arms"):
                p.where = "deck"
        self._attach_wardroom()
        self._scenario_people()
        for p in self.people:
            self.registry.adopt(p, self.hull_id)
        self._scenario_things()

    def _ship_file(self) -> str | None:
        """The ship file she was made from (`ShipSpec.source`), which names her wardroom
        file; None for a point ship."""
        spec = getattr(self.world.ship, "spec", None)
        source = getattr(spec, "source", None)
        return str(source) if source else None

    def _attach_wardroom(self) -> None:
        """The wardroom file's outlines given to the people by role (package 40), the
        places it names, and the harness's stations bound to a person by its data."""
        try:
            wardroom = load_wardroom(self._ship_file())
        except ValueError:
            wardroom = None
        self._wardroom = wardroom
        if wardroom is None:
            return
        given: dict[str, int] = {}
        for p in self.people:
            same = [o for o in wardroom.outlines if o.role == p.role]
            if not same:
                continue
            n = given.get(p.role, 0)
            given[p.role] = n + 1
            p.outline = same[min(n, len(same) - 1)]
            if p.outline.place and p.mirror is None:
                p.where = p.outline.place
        for station, role in wardroom.stations.items():
            holder = next((p for p in self.people if p.role == role), None)
            if holder is not None and not holder.station:
                # a person bound to two stations (package 41: the cutter's mate is the
                # officer of the watch and the master's station) keeps the first in his
                # outline's words; `holder` reads the file's map for either
                holder.station = station

    def _scenario_people(self) -> None:
        """The scenario's `people:` (spec M5 §27; package 36): a person beyond the muster
        ({role, name, skill, place, ashore}), or, named by a role the muster fills, that
        man's skill and place set (a lunarian master: `{role: master, skill: 0.95}`; the
        master's skill is the reckoning's, through his mirror) and, since package 40,
        his name when the scenario gives one (`{role: master, name: Mr Pentreath}`: the
        muster's name is replaced, the sailor's with it)."""
        world = self.world
        for spec in getattr(world.scenario, "people", None) or []:
            role = str(spec.get("role") or "").strip().lower()
            name = str(spec.get("name") or "").strip()
            if not role:
                continue
            found = next((p for p in self.people if p.role == role), None)
            if found is not None:
                if name:
                    self._rename(found, name)
                if spec.get("record"):
                    # his record carried from the last game (package 74, the design's §7.2:
                    # a new command as a scenario's start)
                    from freesail.world.court import record_of

                    record_of(found).extend(dict(e) for e in spec["record"] if isinstance(e, dict))
                if spec.get("skill") is not None:
                    found.skill = float(spec["skill"])
                    if found.mirror is not None:
                        found.mirror.skill = found.skill
                if spec.get("place"):
                    found.where = str(spec["place"]).replace(" ", "_")
                continue
            pid = (role + ("_" + name if name else "")).lower()
            pid = "".join(c if c.isalnum() else "_" for c in pid).strip("_")
            ashore = bool(spec.get("ashore")) or str(spec.get("place") or "") == "shore"
            made = Person(
                pid,
                name or _address(role, role),
                role,
                float(spec.get("skill", 0.7) or 0.7),
                place="shore" if ashore else str(spec.get("place") or "cabin").replace(" ", "_"),
                aboard=not ashore,
                port=str(spec.get("port")) if spec.get("port") else None,
            )
            if spec.get("record"):
                from freesail.world.court import record_of

                record_of(made).extend(dict(e) for e in spec["record"] if isinstance(e, dict))
            self.people.append(made)

    def _scenario_things(self) -> None:
        """The scenario's `things:` (spec M7b §17a; package 53b): each made from its words
        as the `aboard:` order makes one ('a sealed packet, in the captain's keeping, from
        the Custom House'), or from a mapping of {name, where, description}. A thing's
        where that cannot be read is the scenario's error, in words."""
        from freesail.world import things as TH

        for i, spec in enumerate(getattr(self.world.scenario, "things", None) or []):
            if isinstance(spec, dict):
                words = ", ".join(
                    str(x)
                    for x in (spec.get("name"), spec.get("where"), spec.get("description"))
                    if x
                )
            else:
                words = str(spec)
            try:
                thing, where, _moved = TH.make(self.world, words)
            except TH.ThingWordsError as e:
                raise ValueError(f"the scenario's things, {i + 1} ('{words}'): {e}.") from None
            TH.put(thing, where)
            self.things.append(thing)

    def _rename(self, p: Person, name: str) -> None:
        """A person named by the scenario (package 40): the log's form of address from
        the name given (`Captain Bowen` from `Bowen` or `Captain Bowen`), the muster's
        sailor renamed with him, and the master's mirror told."""
        words = name.split()
        bare = name
        for title in ("captain", "commander", "mr", "mister", "the"):
            if words and words[0].lower().rstrip(".") == title:
                bare = " ".join(words[1:])
                break
        p.name = _address(p.role, bare) if bare else name
        if p.mirror is not None:
            p.mirror.name = p.name
        crew = (getattr(self.world.ship, "extra", None) or {}).get("crew")
        if crew is not None and p.sailor_id is not None:
            sailor = crew.by_id.get(p.sailor_id)
            if sailor is not None:
                sailor.name = bare or name

    def works_on_deck(self, sailor: Any) -> bool:
        """Whether the person who is this post is aboard, well, free and on deck, so that they may
        work with their watch (package 75, the lead's ruling 11 of 2026-11-13, on ruling 9's probe;
        `Runner._working_posts`): True before the people are made (none has moved yet) and for a
        post no person is."""
        return self.off_the_deck(sailor) is None

    def off_the_deck(self, sailor: Any) -> str | None:
        """Why the person who is this post may not work with their watch, in a few words for
        the belayed line ("gone below", "at the lunar", "sent for"), or None where they may
        (`works_on_deck`; `Runner._posts_off_the_work`, the review of the lead's ruling 11)."""
        if not self._built:
            return None
        p = next((x for x in self.people if x.sailor_id == sailor.id), None)
        if p is None:
            return None
        if p.dead:
            return "dead"
        if p.sick:
            return "sick"
        if p.confined_to:
            return "confined"
        if not p.aboard or p.where not in ("quarterdeck", "deck"):
            place = PLACES.get(p.where)
            return "gone below" if place is not None and place.below else place_words(p.where)
        if p.occupied:
            return f"at the {p.task}"
        if p.pending:
            return "sent for"
        return None

    # -- finding ------------------------------------------------------------------

    @property
    def all(self) -> list[Person]:
        self._build()
        return self.people

    @property
    def wardroom(self) -> Wardroom | None:
        """The ship's wardroom file as read (package 40); None for a ship without one.
        Asked before her company is mustered (a scenario's director bound in the World's
        making reads the stations), the file is read and the people are not built: built
        then, they were the captain and the master of a ship with no company, and stayed so
        (package 53b, found on the way)."""
        ship = self.world.ship
        if (
            not self._built
            and (getattr(ship, "extra", None) or {}).get("crew") is None
            and getattr(getattr(ship, "spec", None), "crew", None) is not None
        ):
            try:
                return load_wardroom(self._ship_file())
            except ValueError:
                return None
        self._build()
        return getattr(self, "_wardroom", None)

    def holder(self, station: str) -> Person | None:
        """The person of the ship's company a harness station is bound to (spec M6 §2:
        `station: first lieutenant` in the wardroom file; read, never a name in code).
        A ship without a file keeps the rule of package 37: the officer of the watch is
        the first lieutenant, the lieutenant or the mate, and the captain's station is
        whoever commands."""
        self._build()
        key = " ".join(str(station).lower().split())
        wardroom = getattr(self, "_wardroom", None)
        role = wardroom.role_of(key) if wardroom is not None else None
        if role is not None:
            # the file's binding, by role (package 41: a person may hold two stations)
            return next((p for p in self.people if p.role == role), None)
        for p in self.people:
            if p.station == key:
                return p
        if key == "captain":
            return self.captain if self.people else None
        if key == "officer of the watch":
            for role in ("first lieutenant", "lieutenant", "mate"):
                found = self.find(role)
                if found is not None:
                    return found
        return None

    # the person the command passed to when the man in command was killed (package 73,
    # spec M7 §16a; `crew/health.py`): a class default, so older saves load
    command_passed_to: str | None = None

    @property
    def captain(self) -> Person:
        self._build()
        passed = getattr(self, "command_passed_to", None)
        if passed:
            for p in self.people:
                if p.id == passed and not getattr(p, "dead", False):
                    return p
        for p in self.people:
            if p.role in ("captain", "commander") and not getattr(p, "dead", False):
                return p
        # a vessel whose master commands (the schooner, the cutter): the master is the captain
        for p in self.people:
            if p.role == "master" and not getattr(p, "dead", False):
                return p
        alive = [p for p in self.people if not getattr(p, "dead", False)]
        return alive[0] if alive else self.people[0]

    @property
    def messenger(self) -> Person | None:
        self._build()
        for p in self.people:
            if p.messenger and p.aboard and not p.sick:
                return p
        return None

    def by_role(self, role: str) -> list[Person]:
        self._build()
        return [p for p in self.people if p.role == role]

    def find(self, words: str) -> Person | None:
        """A person by his role ('the master', 'the first lieutenant', 'the carpenter',
        'the pilot') or by his surname ('Mr Harvey', 'Harvey'); the captain by 'the
        captain' whoever commands. None when nobody answers to the words."""
        self._build()
        key = _words(words)
        if not key:
            return None
        if key in ("captain", "commander", "me", "myself"):
            return self.captain
        role = ROLE_WORDS.get(key)
        if role == "messenger":
            return self.messenger
        if role is not None:
            found = [p for p in self.people if p.role == role]
            if found:
                return found[0]
        # 'master' is a role before it is a surname; a surname after 'mr'
        key = key.removeprefix("mr ").removeprefix("mister ")
        for p in self.people:
            if _words(p.surname) == key or key in _bare_names(p):
                return p
        # a role the table does not name ('the cook', 'the supercargo', a person made from
        # words by his role; package 52), after every name, so that nothing found before
        # is found otherwise
        for p in self.people:
            if p.role and _words(p.role) == key:
                return p
        return None

    def answers_to(self, words: str) -> bool:
        """Whether somebody aboard answers to the words (`find`), and nobody mustered to know it:
        a company not yet asked for is read from her posts, so that a door that asks changes
        nothing a replay without it would not have."""
        if self._built:
            return self.find(words) is not None
        key = _words(words).removeprefix("mr ").removeprefix("mister ")
        crew = (getattr(self.world.ship, "extra", None) or {}).get("crew")
        posts = (getattr(crew, "posts", None) or {}).values()
        return key in ROLE_WORDS or any(_words(s.name).split()[-1:] == [key] for s in posts)

    def find_anywhere(self, words: str) -> Person | None:
        """A person by the words among this company first (`find`), then among everyone
        else of the world by his name, his surname or his role (package 84, step 2): the
        reach of a word said ashore, a thing given or taken, the director's `say as`; never
        of `send for` or a station's binding, which are the company's own."""
        found = self.find(words)
        if found is not None:
            return found
        key = _words(words)
        if not key or key in ("captain", "commander", "me", "myself"):
            return None
        bare = key.removeprefix("mr ").removeprefix("mister ")
        others = [p for p in self.registry.persons() if p.home != self.hull_id]
        for p in others:
            if _words(p.surname) == bare or bare in _bare_names(p):
                return p
        role = ROLE_WORDS.get(key, key)
        for p in others:
            if p.role and _words(p.role) == role:
                return p
        return None

    def find_aboard(self, words: str) -> Person | None:
        """A person in this hull now who is not of her company (package 82: a visitor come
        aboard by the boat, by boarding or by capture), by his name or his surname; None
        for nobody. The company's own are `find`'s."""
        key = _words(words)
        if not key:
            return None
        bare = key.removeprefix("mr ").removeprefix("mister ")
        for p in self.registry.aboard(self.hull_id):
            if p.home == self.hull_id:
                continue
            if bare in _bare_names(p) or _words(p.surname) == bare:
                return p
        # "the carpenter of the Archer", who is aboard here (carried fault 323)
        of = re.match(r"(?P<what>.+?) of (?:the )?(?P<ship>.+)$", key)
        if of is None:
            return None
        from freesail.world.movement import bare_name, hull_of

        what = of["what"].removeprefix("mr ")
        for p in self.visitors():
            her = hull_of(self.world, str(p.home))
            if her is None or _words(bare_name(her)) != of["ship"]:
                continue
            if ROLE_WORDS.get(what, what) == _words(p.role) or what in _bare_names(p):
                return p
        return None

    def find_of(self, words: str, home_id: str) -> Person | None:
        """One of ANOTHER ship's people who is in this hull now, by his name, his surname or his
        post there ("the surgeon", "Mr Kemp"): whose he is asked first, and then who (package
        151, carried fault 411: a boat sent for her own surgeon aboard us carried off OURS, and
        for "Mr Kemp" our Mr Kemp, the words being asked of this ship's company before her
        visitors). None for nobody."""
        key = _words(words)
        if not key or not home_id:
            return None
        theirs = [
            p
            for p in self.registry.aboard(self.hull_id)
            if str(p.home or "") == str(home_id) and not getattr(p, "dead", False)
        ]
        bare = key.removeprefix("mr ").removeprefix("mister ")
        for p in theirs:
            if bare in _bare_names(p) or _words(p.surname) == bare:
                return p
        role = ROLE_WORDS.get(key)
        if key in ("captain", "commander"):
            role = None
            for p in theirs:
                if p.role in ("captain", "commander"):
                    return p
        for p in theirs:
            if (role is not None and p.role == role) or (p.role and _words(p.role) == bare):
                return p
        return None

    def find_landed(self, name: str) -> Person | None:
        """A visitor of this hull's, by his name whole, while he is ashore or in a boat from her:
        his station here is his still, and `come aboard` his to say (carried fault 303)."""
        for p in self.registry.persons():
            if p.name == name and p.visited(self.hull_id):
                return p
        return None

    def of_the_company(self, words: str, draw: bool = True) -> Person | None:
        """A person of the ship's company by the words (spec M7b §9; package 52): one of
        the people (`find`), or a man of the muster by his trade whom the named few do not
        hold ('the cook', 'the cooper', 'a steward'), drawn from the muster under his own
        name at his trade's place and added to the people when `draw` (else returned and
        not added, for a reading that changes nothing). None when nobody answers."""
        found = self.find(words)
        if found is not None:
            return found
        key = _words(words)
        for lead in ("a ", "an ", "ship's ", "ships "):
            key = key.removeprefix(lead)
        crew = (getattr(self.world.ship, "extra", None) or {}).get("crew")
        if crew is None or not key:
            return None
        used = {p.sailor_id for p in self.people if p.sailor_id}
        sailor = next(
            (
                s
                for s in crew.sailors
                if s.trade and _words(s.trade) == key and s.id not in used and s.fit
            ),
            None,
        )
        if sailor is None:
            return None
        trade = str(sailor.trade)
        pid = trade.replace(" ", "_").replace("'", "")
        n = sum(1 for p in self.people if p.role == trade)
        person = Person(
            pid + (f"_{n + 1}" if n else ""),
            _address(trade, sailor.name),
            trade,
            float(sailor.skill_deck),
            place=TRADE_PLACES.get(trade, "deck"),
            sailor_id=sailor.id,
        )
        if draw:
            self.add(person)
        return person

    def draw_sailor(self, sailor: Any, role: str, draw: bool = True) -> Person:
        """A man of the muster drawn as a person under a role's words (package 70: the
        captain of a gun), as `of_the_company` draws a man of a trade; the person already
        drawn for this sailor is returned instead of a second."""
        self._build()
        for p in self.people:
            if p.sailor_id == sailor.id:
                return p
        pid = role.replace(" ", "_").replace("'", "").replace(".", "")
        person = Person(
            pid,
            _address(role, sailor.name),
            role,
            float(sailor.skill_deck),
            place="deck",
            sailor_id=sailor.id,
        )
        if draw:
            self.add(person)
        return person

    def add(self, person: Person) -> Person:
        """A person added to this hull's company: his home this hull where he has none,
        aboard it where he was made as aboard."""
        self._build()
        self.registry.adopt(person, self.hull_id)
        self.people.append(person)
        return person

    def remove(self, person: Person) -> None:
        """A person gone from the world's people (the pilot put off to his cutter): what
        is in his keeping goes with him, ashore at his port where he has one, else it is
        left where he was (package 53b)."""
        self._build()
        from freesail.world.things import _keeps

        for t in getattr(self, "things", None) or []:
            if _keeps(t, person):  # his, by his ship: not another ship's man of his post (309)
                t.keeper = t.keeper_home = ""
                if person.port:
                    t.place, t.port, t.ashore_at, t.spot = "shore", person.port, "quay", ""
                else:
                    t.place, t.spot = person.where, ""
                    t.hull = person.hull
        self.registry.remove(person)

    # -- states -----------------------------------------------------------------------

    def state_words(self, p: Person) -> str:
        """'on the quarterdeck', 'below, asleep', 'ashore', 'in the boat', 'sick', 'at the
        lunar, below'; a man wounded or hurt says so first (package 73, spec M7 §16)."""
        words = self._state_words(p)
        if getattr(p, "dead", False) or p.where == "cockpit":
            return words
        crew = (getattr(self.world.ship, "extra", None) or {}).get("crew")
        s = crew.by_id.get(p.sailor_id) if crew is not None and p.sailor_id else None
        hurt = getattr(s, "hurt", "") if s is not None else ""
        if hurt == "wounded":
            how = getattr(s, "hurt_how", "")
            return f"wounded ({how}), {words}" if how else f"wounded, {words}"
        if hurt == "hurt":
            return f"hurt and at light duty, {words}"
        return words

    def _state_words(self, p: Person) -> str:
        if p.aboard and p.home == self.hull_id and str(p.hull) != self.hull_id:
            # one of her company who is in another hull (package 151, step 1; the squadron's game:
            # Mr Murray "on the quarterdeck" of the Nimble while he stood in the San Josef, and
            # every list, `say to`, `send for` and the director misled by it)
            from freesail.world.movement import hull_of, is_boat_hull

            other = hull_of(self.world, str(p.hull))
            her = self._her_name(str(p.hull))
            if other is not None and is_boat_hull(other):
                return f"away in {her}"
            if other is None:
                # she is on the sea no more, and he went in her (carried fault 561)
                return f"gone in {her}, who is on the sea no more"
            # the ship, and not the room he is in aboard her, which nobody on this deck can
            # see (the door's reader's should of 7d2556ae)
            return f"aboard {her}"
        if not p.aboard and p.where == "shore":
            # ashore at his port, at one of its places (package 53; spec M7b §14)
            from freesail.world.movement import ashore_words

            return ashore_words(self.world, p)
        if not p.aboard and p.where in ("boat", "cutter"):
            return place_words(p.where)
        if getattr(p, "dead", False):
            if p.where == "lost" and getattr(p, "left_hull", None):
                return f"lost with {self._her_name(str(p.left_hull))}"
            return "dead"
        if p.where == "cockpit":
            return "below with the surgeon"
        if p.sick:
            return "sick, in the sick berth"
        needs = p.needs
        if needs is not None and needs.by_hand and needs.asleep:
            # a stationed person asleep by his own needs (package 54): turned in below, or
            # fallen asleep where he stood
            if needs.asleep == "below":
                return f"asleep, {place_words(p.where)}"
            return f"asleep where he stood, {place_words(p.where)}"
        deck = self._at_the_station(p)
        if deck is True:
            # package 53: the deck is his, wherever he went with it
            return (
                ON_DECK_WORDS
                if p.where in ("quarterdeck", "deck")
                else (f"with the deck, {place_words(p.where)}")
            )
        if self._in_command(p):
            return f"in command, {place_words(p.where)}"
        if p.occupied:
            return f"at the {p.task}, {place_words(p.where)}"
        if p.pending is not None:
            return f"sent for, on his way to {PLACES[p.pending[0]].name}"
        ports = getattr(self.world, "dealings", None)
        if (
            p.role == "pilot"
            and getattr(ports, "pilot_boat_asked", False)
            and getattr(ports, "pilot", None) in (None, p)
        ):
            # package 37h: his charge done, he waits for his boat to put him off (the port's
            # pilot, not a pilot by trade made from words, package 52)
            return "at the gangway, waiting for his boat"
        if deck is False:
            # package 53: off watch where he is (on the quarterdeck, as he was, or below)
            return (
                OFF_WATCH_WORDS
                if p.where == "quarterdeck"
                else (f"{OFF_WATCH_WORDS}, {place_words(p.where)}")
            )
        if self._asleep(p):
            return "below, asleep"
        return place_words(p.where)

    def _at_the_station(self, p: Person) -> bool | None:
        """Whether this is the man in whose place the officer of the watch stands, and
        the station has the deck (package 37g, item 10; in game 9 the readings had him
        "below, asleep" through 78 hours of deck): True while the station has the deck,
        False while it is seated without it, None for anyone else, and for him when
        nobody holds the station. The deck is the harness's to keep (`World.agents`);
        this reads it and changes nothing. The officer as a person who moves about the
        ship is Milestone 6's."""
        from freesail.agents.agent import there

        # (a station a replay has made ahead of its time is not there yet: `there`)
        agents = {
            n: h
            for n, h in (getattr(self.world, "agents", None) or {}).items()
            if there(h) is not None
        }
        harness = agents.get("officer of the watch")
        if harness is None or harness.agent.released or harness.station.person != p.name:
            # package 53: an officer of the watch's kind under another name (the second
            # officer), where a ship has several
            harness = next(
                (
                    h
                    for name, h in agents.items()
                    if name != "officer of the watch"
                    and h.station.person == p.name
                    and not h.agent.released
                    and getattr(h.station.domain, "deck", False)
                    and self._officer_kind(name)
                ),
                None,
            )
        if harness is None or harness.agent.released:
            return None
        if harness.station.person != p.name:
            return None
        return bool(harness.agent.deck)

    def _officer_kind(self, name: str) -> bool:
        stations = getattr(self.world, "stations", None)
        try:
            return stations is not None and stations.kind_of(name) == "officer of the watch"
        except Exception:  # a binding that cannot be read names none
            return False

    def _in_command(self, p: Person) -> bool:
        """Whether this person is in command (package 40): a model holds the captain's
        station in his place and has the deck; or nobody holds it and the rules-based
        captain sails her by an intent, in which case the person the station is bound to
        commands. Then he is in command, wherever he stands. A scenario with a book and
        no intent says nothing: the book sails her, as it always did."""
        from freesail.agents.agent import there

        agents = getattr(self.world, "agents", None) or {}
        harness = there(agents.get("captain"))
        if harness is None or harness.agent.released:
            cap = getattr(self.world, "captain", None)
            if cap is None or not cap.commands:
                return False
            if self.command_passed_to:
                # the command has passed (a death, or a prize master put into a prize): he who
                # has it, and not the man the file names, who may be a prisoner in her cabin
                # ("Mr Winslow, master: in command, in the cabin", package 151)
                return self.captain is p
            return self.holder("captain") is p
        return harness.station.person == p.name and bool(harness.agent.deck)

    def _asleep(self, p: Person) -> bool:
        """A watch-keeper in his watch below at night is asleep (Luce 1884 ch. XX: the
        watch below turns in), unless an order has him elsewhere: at a task, sent for,
        in the boat or ashore; or the deck is his (package 37g)."""
        if p.watch is None or p is self.captain or not p.aboard or p.sick:
            return False
        if self._at_the_station(p) is True:
            return False
        if (
            p.occupied
            or p.pending is not None
            or p.where not in ("gunroom", "cabin", "quarterdeck")
        ):
            return False
        if not self._watch_below_at_night(p):
            p.up = False  # his watch on deck, or the day: the call is spent
            return False
        return not p.up

    def _watch_below_at_night(self, p: Person) -> bool:
        from freesail.crew import bill
        from freesail.crew.routine import is_night

        when = self.world.clock.ship_time
        return is_night(when) and bill.watch_on_duty(when).value != p.watch

    def effective_place(self, p: Person) -> str:
        """Where he is now: his place, or the gunroom when the bill has him asleep below."""
        return "gunroom" if self._asleep(p) else p.where

    def describe(self) -> list[str]:
        """`the people`: each by name and role with his state, the captain first."""
        self._build()
        out = []
        boat = self._a_boat()
        if boat is not None:
            return self._describe_boat(boat)
        for p in self.people:
            role = "" if p.role in ("captain", "commander", "") else f", {p.role}"
            if p.role == "pilot" and p.port:
                # package 37h: the pilot of his port, a supernumerary aboard
                port = (getattr(getattr(self.world, "dealings", None), "ports", None) or {}).get(
                    p.port
                )
                role += f" of {port.name}" if port is not None else ""
            out.append(f"{p.name}{role}: {self.state_words(p)}{self.keeping_words(p)}.")
        for m, prize in self.prize_masters():
            her = self._her_name(str(prize.id))
            what = ", her prize master" if self._is_her_master(m, prize) else ""
            out.append(f"{m.name}, {m.role}: away in {her}{what}.")
        for p in self.visitors():
            # whoever is aboard her and not of her company (package 151, step 1: a visitor who
            # held no station was in no list of his host's, and nobody could find him)
            out.append(f"{self.visitor_words(p)}: {place_words(p.where)}.")
        out.extend(self._hands_of_others())
        return out

    def prize_masters(self) -> list[tuple[Person, Any]]:
        """(the man, the prize's hull) of each prize master who went from this ship and has his
        prize still: of her company now, and in her (`prizes._put_master`)."""
        from freesail.world.movement import hull_of
        from freesail.world.prizes import is_prize, record_of

        out = []
        for p in self.registry.persons():
            home = str(p.home or "")
            if home == self.hull_id or getattr(p, "dead", False) or str(p.hull or "") != home:
                continue
            prize = hull_of(self.world, home)
            vessel = getattr(prize, "vessel", None)
            rec = record_of(vessel) if vessel is not None else None
            if rec is None or not is_prize(vessel):
                continue
            if str(rec.get("master_home") or "") != self.hull_id:
                continue
            held = getattr(p, "confined_to", "") or getattr(p, "liberty", ())
            if rec.get("master_id") == p.id or not held:
                # her prize master, and whoever else of ours was sent into her after (`transfer`):
                # of her, and under no confinement, as none of her own people is
                out.append((p, prize))
        return out

    @staticmethod
    def _is_her_master(person: Person, prize: Any) -> bool:
        from freesail.world.prizes import record_of

        rec = record_of(getattr(prize, "vessel", None)) or {}
        return rec.get("master_id") == person.id

    def _hands_of_others(self) -> list[str]:
        """Another ship's HANDS in her watches, lent to her or taken off their ship (package
        151, S-B): "Twenty hands of the Juno's are in her watches, on their own ship's books."
        One line a ship; none where she has none."""
        from freesail.world.dealings import _count_words
        from freesail.world.movement import hull_of

        dealings = getattr(hull_of(self.world, self.hull_id), "dealings", None)
        lines = []
        for theirs in getattr(dealings, "hands_of", None) or {}:
            n = len(dealings.hands_here_of(theirs))
            if n:
                her = self._her_name(theirs)
                verb = "is" if n == 1 else "are"
                lines.append(
                    f"{_count_words(n, 'hand').capitalize()} of {her}'s {verb} in her watches, "
                    "on their own ship's books."
                )
        return lines

    def _a_boat(self) -> Any:
        """This hull where she is a ship's boat manned as a hull of her own; None for a ship."""
        from freesail.world.boats import is_boat
        from freesail.world.movement import hull_of

        mine = hull_of(self.world, self.hull_id)
        return mine if mine is not None and is_boat(mine) else None

    def _describe_boat(self, boat: Any) -> list[str]:
        """`the people` in a boat: who is in her, a man of her own ship as that and no visitor,
        nobody on a quarterdeck she has not, and who has her (her coxswain "on the quarterdeck"
        and her own captain "a visitor aboard: on the deck", the standard cases' player of 26
        December 2026)."""

        return [f"{who}: {state}." for _p, who, state in self._in_the_boat(boat)]

    def _in_the_boat(self, boat: Any) -> list[tuple[Person, str, str]]:
        """(the man, who he is, where he sits) of everybody in a manned boat: the ONE account of
        it, which the list, `where is` and `send for` all give (the second reading of 7d2556ae:
        the list was right and `where is` called her own captain "a visitor aboard, on the
        deck")."""
        from freesail.world.boats import ship_of
        from freesail.world.movement import boat_commander

        ship = ship_of(self.world, boat)
        ship_id = str(getattr(ship, "id", "") or "")
        has_her = boat_commander(self.world, boat)
        out = []
        for p in self.registry.aboard(self.hull_id):
            if getattr(p, "dead", False):
                continue
            if p.home == self.hull_id:
                out.append((p, f"{p.name}, {p.role or 'of her crew'}", "at the yoke lines"))
                continue
            if p.home == ship_id:
                role = "" if p.role in ("captain", "commander", "") else f", {p.role}"
                who = f"{p.name}{role}"
            else:
                who = self.visitor_words(p).removesuffix(" aboard")
            what = ", and has her" if p.name == has_her else ""
            out.append((p, who, f"in the stern sheets{what}"))
        return out

    def visitors(self) -> list[Person]:
        """The living persons in this hull now who are not of her company: visitors and
        prisoners brought aboard, as the registry has them."""
        return [
            p
            for p in self.registry.aboard(self.hull_id)
            if p.home != self.hull_id and not getattr(p, "dead", False)
        ]

    def _her_name(self, hull_id: str) -> str:
        """Another hull as this deck names her (`boats._called_hull`: a name it has had, else as
        her lookout makes her out), with her article; a ship that is no more by the name kept of
        her; "another ship" where there is neither."""
        from freesail.world.boats import _called_hull, is_boat
        from freesail.world.movement import bare_name, hull_name, hull_of, lost_ship

        other = hull_of(self.world, hull_id)
        if other is None:
            lost = lost_ship(self.world, hull_id) or {}
            return f"the {lost['name']}" if lost.get("name") else "another ship"
        if is_boat(other):
            return hull_name(other)  # "the Nancy's jolly boat": named for her ship
        mine = hull_of(self.world, self.hull_id)
        if mine is None:
            return f"the {bare_name(other)}"
        said = str(_called_hull(self.world, mine, other))
        return said if said.lower().startswith(("the ", "a ", "an ")) else f"the {said}"

    def visitor_words(self, p: Person) -> str:
        """'Mr Murray, lieutenant of the Nimble, a visitor aboard' (or 'a prisoner aboard')."""
        role = f"{p.role} of " if p.role else "of "
        held = getattr(p, "confined_to", "") or getattr(p, "liberty", ())
        as_what = "a prisoner" if held else "a visitor"
        return f"{p.name}, {role}{self._her_name(str(p.home))}, {as_what} aboard"

    def keeping_words(self, p: Person) -> str:
        """', a sealed packet in his keeping' (package 53b): the things a person keeps, as
        the people's words end with them; nothing for a person who keeps none, so that a
        world with no thing in it reads as it did."""
        from freesail.world.things import _keeps, name_words

        # his, by his id AND his ship (`things._keeps`): by the post's id alone another ship's
        # captain was listed as keeping ours' letters, an enemy's among them (carried fault 309)
        kept = [name_words(t) for t in getattr(self, "things", None) or [] if _keeps(t, p)]
        if not kept:
            return ""
        names = kept[0] if len(kept) == 1 else f"{', '.join(kept[:-1])} and {kept[-1]}"
        return f", {names} in his keeping"

    def where_is(self, words: str) -> dict[str, Any] | None:
        boat = self._a_boat()
        if boat is not None:
            # in a boat: the same words the list gives, for whoever of her people is named
            named = self.find(words) or self.find_aboard(words)
            for p, who, state in self._in_the_boat(boat):
                if p is named:
                    return p.to_dict() | {
                        "place": "boat",
                        "words": f"{who}, {state}",
                        "state": state,
                        "outline": "",
                    }
            return None
        p = self.find(words)
        if p is None:
            v = self.find_aboard(words)  # one aboard her who is not of her company
            if v is None:
                key = " ".join(str(words).lower().split()).removeprefix("the ")
                for m, prize in self.prize_masters():
                    name = m.name.lower()
                    if key and (name == key or name.endswith(" " + key)):
                        # one of ours gone into a prize of ours as her prize master: he is of
                        # her now, and was "nobody aboard" to the ship that sent him
                        her = self._her_name(str(prize.id))
                        state = f"aboard her, {place_words(m.where)}"
                        what = "prize master of" if self._is_her_master(m, prize) else "sent into"
                        return m.to_dict() | {
                            "place": m.where,
                            "words": f"{m.name}, {what} {her}, {state}",
                            "state": state,
                            "outline": "",
                        }
                dealings = getattr(self.world, "dealings", None)
                for o in self.registry.persons() if dealings is not None else ():
                    name = o.name.lower()
                    if o.home == self.hull_id or o.hull is not None or o.where != "boat":
                        continue
                    if not (key and (name == key or name.endswith(" " + key))):
                        continue
                    if dealings.has_in_a_boat(o.id, (o.home,)):
                        # another ship's man in OUR boat, coming or going: he was nobody
                        role = f"{o.role} of " if o.role else "of "
                        who = f"{o.name}, {role}{self._her_name(str(o.home))}"
                        return o.to_dict() | {
                            "place": "boat",
                            "words": f"{who}, in the boat",
                            "state": "in the boat",
                            "outline": "",
                        }
                return None
            return v.to_dict() | {
                "place": v.where,
                "words": f"{self.visitor_words(v)}, {place_words(v.where)}",
                "state": place_words(v.where),
                "outline": "",
            }
        return p.to_dict() | {
            "place": self.effective_place(p),
            "words": f"{p.name}, {self.state_words(p)}{self.keeping_words(p)}",
            "state": self.state_words(p),
            "outline": self._outline_said(p),
        }

    def wardroom_lines(self) -> list[str]:
        """The people with their outlines, one a line, the captain first (package 40):
        what a narrator draws on and what a model taking a station is handed."""
        self._build()
        return [self._outline_said(p) for p in self.people]

    def _outline_said(self, p: Person) -> str:
        """His outline as her service binds it: the wardroom file's citations of the
        Regulations not said where they do not bind her (package 121)."""
        from freesail.world.service import regulations_said

        return regulations_said(self.world, p.outline_words())

    # -- occupying and moving ----------------------------------------------------------

    def occupy(self, p: Person, place: str, until: int, with_what: str) -> str | None:
        """Occupy a person with a task until a tick, in the room where it is done (package
        65, step 6; the design's §9): the one road for the rules' people and a station's
        person alike. `place` is a room's id; the mirror's "on deck" and "below" are taken
        too and mapped to the quarterdeck and his berth. The room is kept for a mirrored
        person (the master's) as well, so that his place reads the room and not the berth
        the mirror would give. The refusal in words when he is busy. When the work is done
        he is left where it was (a man does not walk back by himself); the master's
        "came on deck" line stands as the reckoning writes it."""
        if p.occupied:
            return f"{p.name} is at the {p.task}; he will be free at {self._when(p)}"
        room = place
        if place == "on deck":
            room = "quarterdeck"
        elif place == "below":
            # the room he is in when he is below already (the schooner's master who commands
            # went below to his cabin), else his berth
            room = p.where if PLACES.get(p.where, PLACES["deck"]).below else self._berth(p)
        if p.mirror is not None:
            p.mirror.occupy(
                "on deck" if room in ("quarterdeck", "deck", "tops") else "below", until, with_what
            )
            p.place = room
        else:
            p.where = room
            p.occupied_until = until
            p.occupied_with = with_what
        return None

    def _berth(self, p: Person) -> str:
        """Where "below" is for him: the captain's cabin, a trade's place, else the gunroom."""
        if p is self.captain:
            return "cabin"
        return TRADE_PLACES.get(p.role, "gunroom")

    def _when(self, p: Person) -> str:
        until = p.mirror.occupied_until if p.mirror is not None else p.occupied_until
        if until is None:
            return "once"
        clock = self.world.clock
        then = clock.ship_time + timedelta(seconds=until - clock.tick)
        return units.time_stamp(then)

    def free(self, p: Person) -> None:
        if p.mirror is None:
            p.occupied_until = None
            p.occupied_with = ""
        elif p.task == WRITING:  # his own to leave; a sight or its working is not
            p.mirror.occupied_until = None
            p.mirror.occupied_with = ""

    def send_for(self, words: str) -> tuple[str, dict[str, Any]]:
        """`send for the master`, `pass the word for the carpenter`: the messenger goes for
        him and he comes to where the captain is a minute later; refused in words when he
        is occupied, ashore, in the boat or sick, or when nobody answers to the words."""
        from freesail.orders.errors import OrderError

        if self._a_boat() is not None:
            raise OrderError(
                "Nobody is sent for in a boat: whoever is in her sits within reach of your "
                "voice ('the people' says who)."
            )
        p = self.find(words)
        if p is None:
            p = self.find_aboard(words)  # a visitor aboard her is hers to send for
        if p is None:
            names = ", ".join(x.name for x in [*self.all, *self.visitors()])
            raise OrderError(f"Nobody aboard answers to '{words}'; the people are {names}.")
        captain = self.captain
        if p is captain:
            said = _words(words).removeprefix("mr ").removeprefix("mister ")
            if p.role not in ("captain", "commander") and said in (p.role, f"the {p.role}"):
                # a vessel whose master commands (the schooner, the cutter; package 37l,
                # game 1: `send for the master` was refused and nothing said why)
                mate = next((x for x in self.people if x.role == "mate"), None)
                after = f" The mate is {mate.name}; say 'send for the mate'." if mate else ""
                raise OrderError(
                    f"In this vessel the {p.role} is the captain: {p.name}, yourself; there "
                    f"is no sending for yourself.{after}"
                )
            raise OrderError("You are the captain; there is no sending for yourself.")
        if getattr(p, "dead", False):
            raise OrderError(f"{p.name} is {self._state_words(p)}.")
        if not p.aboard:
            raise OrderError(f"{p.name} is {place_words(p.where)}; he cannot be sent for.")
        if str(p.hull) != self.hull_id and self._hull_gone(str(p.hull)):
            # no boat is promised to a ship that is gone (carried fault 561)
            raise OrderError(f"{p.name} is {self._state_words(p)}; he cannot be sent for.")
        if str(p.hull) != self.hull_id:
            # aboard another ship: said so, with the order that fetches him (he read as "on the
            # quarterdeck already" of his own ship while he stood in another)
            her = self._her_name(str(p.hull))
            raise OrderError(
                f"{p.name} is {self._state_words(p)}; he cannot be sent for from here. 'send "
                f"the boat to {her} for {p.name}' fetches him."
            )
        if p.sick:
            raise OrderError(f"{p.name} is sick in the sick berth; the surgeon has him.")
        if p.occupied:
            raise OrderError(
                f"{p.name} is at the {p.task} and will be free at {self._when(p)}; "
                "he is not to be called from it."
            )
        if p.pending is not None:
            raise OrderError(f"{p.name} is sent for already.")
        where = captain.where
        asleep = self._asleep(p)
        if p.where == where and not asleep:
            return (
                f"{p.name} is {place_words(where)} already.",
                {"person": p.to_dict(), "place": where},
            )
        messenger = self.messenger
        who = messenger.name if messenger is not None else "the sentry"
        due = self.world.clock.tick + PASS_THE_WORD_S
        was = self.state_words(p)
        line = (
            f"{p.name} came {_to_words(where)}, called from his watch below."
            if asleep
            else f"{p.name} came {_to_words(where)}, sent for."
        )
        p.pending = (where, due, line)
        p.up = True  # the order outranks the bill: he is not asleep again this watch
        text = f"Passed the word for {p.name} by {who}; he is {was}."
        return text, {"person": p.to_dict(), "place": where, "due_tick": due}

    def goes_to(self, p: Person, place: str) -> tuple[str, dict[str, Any]]:
        """One of her people, or a visitor aboard her, goes to a place aboard by somebody's word
        that is not the captain's `send for` (the director's `person: "<name>" goes to the
        <place>`; package 151, carried fault 516, step S-A): on his way a minute, as one sent
        for is (`send_for`'s own mover, the move in hand that `tick` finishes), and refused in
        the same words where he cannot come. The captain goes by his own orders."""
        from freesail.orders.errors import OrderError

        if getattr(p, "dead", False):
            # a dead man walks nowhere (the door's reader's should on 32885671)
            raise OrderError(f"{p.name} is {self._state_words(p)}; he goes nowhere.")
        if p is self.captain:
            raise OrderError(
                f"{p.name} commands her and goes by his own orders ('go below', 'come on deck')."
            )
        if not p.aboard or str(p.hull) != self.hull_id:
            raise OrderError(f"{p.name} is {self._state_words(p)}; he is not moved about her.")
        if getattr(p, "confined_to", None):
            raise OrderError(
                f"{p.name} is {self._state_words(p)}: a prisoner confined is moved by the "
                "captain's word, and not otherwise."
            )
        if p.sick:
            raise OrderError(f"{p.name} is sick in the sick berth; the surgeon has him.")
        if p.occupied:
            raise OrderError(
                f"{p.name} is at the {p.task} and will be free at {self._when(p)}; "
                "he is not to be called from it."
            )
        if p.pending is not None:
            raise OrderError(f"{p.name} is on his way already.")
        if p.where == place and not self._asleep(p):
            raise OrderError(f"{p.name} is {place_words(place)} already.")
        due = self.world.clock.tick + PASS_THE_WORD_S
        was = self.state_words(p)
        there = "on deck" if place == "quarterdeck" else _to_words(place)
        p.pending = (place, due, f"{p.name} came {there}.")
        p.up = True
        return (
            f"{p.name} goes {there}; he is {was.rstrip('.')}",
            {"person": p.to_dict(), "place": place, "due_tick": due},
        )

    def _hull_gone(self, hull_id: str) -> bool:
        from freesail.world.movement import hull_of

        return hull_of(self.world, hull_id) is None

    def captain_moves(self, below: bool) -> tuple[str, dict[str, Any]]:
        """`go below` and `come on deck`: the captain between the cabin and the quarterdeck."""
        from freesail.orders.errors import OrderError
        from freesail.world.movement import ALOFT_PLACES, DECK_PLACES

        captain = self.captain
        want = "cabin" if below else "quarterdeck"
        if captain.where == want:
            raise OrderError(f"You are {place_words(want)} already.")
        if captain.occupied and captain.task == WRITING:
            # his writing is his own to leave (package 65, step 6), unlike a sight's working
            self.free(captain)
        from_the_deck = captain.where in DECK_PLACES or captain.where in ALOFT_PLACES
        captain.where = want
        text = "The captain came on deck."
        if below:
            from freesail.world.reports import THE_OFFICERS_DECK, deck_as_the_captain_goes_below

            deck = THE_OFFICERS_DECK
            if from_the_deck:  # and not from the gunroom to the cabin, the deck taken back there
                deck = deck_as_the_captain_goes_below(self.world)
            text = f"The captain went below to his cabin; {deck}."
        return text, {"person": captain.to_dict(), "place": want}

    # -- messages -----------------------------------------------------------------------

    def message_aboard(self, message: Message) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """A letter come aboard by the boat or the pilot: the line of its coming, and the
        messenger takes it to the captain where he is (`tick` says the door and the
        reading, a minute later). The chain is the carrier, the gangway, the messenger,
        the door: every link a thing the ship models."""
        captain = self.captain
        due = self.world.clock.tick + PASS_THE_WORD_S
        self.messages.append((message, due))
        messenger = self.messenger
        who = messenger.name if messenger is not None else "the sentry"
        if messenger is not None:
            messenger.occupied_until = due
            messenger.occupied_with = "message"
        self._letter_thing(message)
        text = (
            f"A letter from {message.origin} came aboard by {message.carried_by}; "
            f"{who} took it aft for the captain, who is {place_words(captain.where)}."
        )
        to = str(message.to or "captain").strip()
        if to.lower() not in ("captain", "the captain"):
            # a letter for another goes to him, not aft (package 100, step 2)
            p = self._addressee(message)
            text = (
                f"A letter from {message.origin} directed to {to} came aboard by "
                f"{message.carried_by}; {who} took it for "
                + (f"{p.name}, who is {self.state_words(p)}." if p is not None else "the captain.")
            )
        return [
            (
                Severity.ROUTINE,
                "message.aboard",
                text,
                {"origin": message.origin, "carried_by": message.carried_by, "due_tick": due},
            )
        ]

    def _letter_thing(self, message: Message) -> Any:
        """The letter come aboard made a thing of the world (package 100, step 2): sealed,
        with its words, its writer and its addressee, in the messenger's keeping (the
        captain's where the ship has no messenger) until it is handed at the door. Once."""
        from freesail.world import things as TH

        known = [t for t in self.things if message.thing and t.id == message.thing]
        if known:
            return known[0]
        to = str(message.to or "captain").strip()
        to_words = "the captain" if to.lower() in ("captain", "the captain") else to
        name = f"a letter from {message.origin}"
        if to_words != "the captain":
            name += f" to {to_words}"
        thing = TH.Thing(
            TH._new_id(self.world, name),
            name,
            words=message.text,
            author=message.origin,
            to=to_words,
            sealed=True,
        )
        TH.addressed(self.world, thing)
        holder = self.messenger or self.captain
        TH.put(thing, {"keeper": holder.id, "keeper_home": str(getattr(holder, "home", "") or "")})
        self.things.append(thing)
        message.thing = thing.id
        return thing

    def letters_as_things(self) -> None:
        """The letters in the messenger's hand of a checkpoint from before package 100 made
        things at the load, as a letter come aboard now is (`_letter_thing`)."""
        if not self.messages:
            return
        for message, _due in self.messages:
            if not getattr(message, "thing", ""):
                self._letter_thing(message)

    def _addressee(self, message: Message) -> Person | None:
        """The person aboard a letter is for, where it is for another than the captain and
        its words name one of the company who is aboard (package 100, step 2); else None."""
        to = str(message.to or "captain").strip()
        if to.lower() in ("captain", "the captain"):
            return None
        p = self.find(to)
        if p is None or p is self.captain or not p.aboard:
            return None
        return p

    # -- the tick -----------------------------------------------------------------------

    def tick(self, now: int) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """Every tick: the people whose tasks are done freed, the moves in hand finished,
        and the letters in the messenger's hand delivered through the door."""
        if not self._built:
            return []
        lines: list[tuple[Severity, str, str, dict[str, Any]]] = []
        # a move of a man is finished by the ship he is IN, and not only by the ship he is OF
        # (the door's reader's must on 32885671): one aboard her whose own ship is no more was
        # told he was sent for and never came, and every later word for him was refused as "on
        # his way already": the rescue of carried fault 508 left him where he stood
        hulls = getattr(self.world, "hulls", None) or {}
        left = [p for p in self.visitors() if hulls and _ship_is_no_more(hulls, p.home)]
        for p in [*self.people, *left]:
            if p.mirror is None and p.occupied_until is not None and now >= p.occupied_until:
                was = p.occupied_with
                p.occupied_until = None
                p.occupied_with = ""
                if was and was != "message":
                    lines.append(
                        (
                            Severity.ROUTINE,
                            "person.free",
                            f"{p.name} is done with the {was}"
                            f"{', ' + place_words(p.where) if was == WRITING else ''}.",
                            p.to_dict(),
                        )
                    )
            if p.pending is not None and now >= p.pending[1]:
                where, _, line = p.pending
                p.pending = None
                p.where = where
                lines.append((Severity.ROUTINE, "person.came", line, p.to_dict()))
        if self.messages:
            left = []
            for message, due in self.messages:
                if now < due:
                    left.append((message, due))
                    continue
                captain = self.captain
                messenger = self.messenger
                who = messenger.name if messenger is not None else "the sentry"
                letter = self._letter_thing(message)
                to = str(message.to or "captain").strip()
                if to.lower() not in ("captain", "the captain"):
                    # a letter for another (package 100, step 2): handed to him sealed, or
                    # kept by the captain for him; the captain reads no letter not his
                    lines.extend(self._door_for_another(message, letter, who))
                    continue
                if captain.where == "cabin":
                    door = f"{who} knocked at the cabin door with a letter from {message.origin}."
                else:
                    door = (
                        f"{who} brought a letter from {message.origin} to the captain "
                        f"{place_words(captain.where)}."
                    )
                lines.append(
                    (
                        Severity.ROUTINE,
                        "message.door",
                        door,
                        {"origin": message.origin, "place": captain.where},
                    )
                )
                # handed to him, opened and read: in his keeping with its seal broken; the
                # words his alone (`message.received` reaches its reader, package 100)
                self._hand(letter, captain)
                letter.broken = True
                lines.append(
                    (
                        Severity.NOTABLE,
                        "message.received",
                        f"The captain read it: {message.text}",
                        {"origin": message.origin, "text": message.text, "place": captain.where},
                    )
                )
            self.messages = left
        if now % PARTED_EVERY_S == 0:
            lines.extend(self._parted_from_her_own())
        lines.extend(self._going_down_under_him())
        return lines

    def _going_down_under_him(self) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """THE PLAYER's OWN PERSON aboard another ship that is going down (package 151, carried
        fault 561; the lead's ruling of 1 January 2027, until the owner's rule of who takes to
        the boats is built): his own ship's deck, which is the one he is told by, says at once
        that she is going down under him and how he gets off her while she swims. Once a ship.
        He was told nothing, and was "aboard another ship" when she was gone."""
        from freesail.world import knowledge
        from freesail.world.movement import hull_of

        try:
            player = knowledge.players_person(self.world)
        except Exception:  # noqa: BLE001  (a world with no player's person)
            return []
        if player is None or str(player.home or "") != self.hull_id:
            return []
        there = str(player.hull or "")
        if not there or there == self.hull_id or getattr(player, "dead", False):
            return []
        other = hull_of(self.world, there)
        extra = getattr(getattr(other, "ship", None), "extra", None) or {}
        if other is None or not extra.get("foundered"):
            return []
        if self.__dict__.get("_sinking_told") == there:
            return []
        self.__dict__["_sinking_told"] = there
        her = self._her_name(there)
        return [
            (
                Severity.URGENT,
                "person.in_a_sinking_ship",
                f"{her[:1].upper()}{her[1:]} is going down under you. 'come aboard' takes you "
                "off her and home in your own ship's boat, while she swims.",
                {"ship": there, "person": player.id},
            )
        ]

    def _parted_from_her_own(self) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """A word to her deck, once, when she draws beyond a boat's pull of a ship in which
        people of her company stand (package 151, carried fault 530: a frigate made sail for a
        wreck with her boatswain and her gunner still aboard a consort, and nothing told her
        captain). Said again only when she has been within a pull of that ship since. Not of
        prisoners in an enemy's hands, nor of those sent into a prize of hers, who are meant to
        go where she goes."""
        from freesail.world import prizes
        from freesail.world.geo import bearing_and_distance, distance_words
        from freesail.world.movement import BOAT_BETWEEN_NM, hull_of

        world = self.world
        told: set[str] = self.__dict__.setdefault("_parted_told", set())
        here = getattr(world, "position", None)
        away: dict[str, list[Person]] = {}
        for p in self.people:
            other = str(p.hull or "")
            if not other or other == self.hull_id or p.home != self.hull_id:
                continue
            if getattr(p, "dead", False) or getattr(p, "confined_to", None):
                continue
            away.setdefault(other, []).append(p)
        lines: list[tuple[Severity, str, str, dict[str, Any]]] = []
        for other in [h for h in told if h not in away]:
            told.discard(other)
        for other, theirs in away.items():
            hull = hull_of(world, other)
            there = getattr(hull, "position", None)
            if hull is None or here is None or there is None:
                continue
            if prizes.is_prize(getattr(hull, "vessel", None)):
                continue
            metres = bearing_and_distance(here, there)[1]
            if metres / units.NAUTICAL_MILE <= PARTED_AGAIN_SHARE * BOAT_BETWEEN_NM:
                # well within a pull of her again: the word may be said anew when she parts
                told.discard(other)
            if metres / units.NAUTICAL_MILE <= BOAT_BETWEEN_NM:
                continue
            if other in told:
                continue
            told.add(other)
            who = [f"{p.name}, {p.role}" if p.role else p.name for p in theirs]
            names = who[0] if len(who) == 1 else f"{', '.join(who[:-1])}, and {who[-1]}"
            are = "is" if len(who) == 1 else "are"
            lines.append(
                (
                    Severity.NOTABLE,
                    "person.parted",
                    f"{names}, {are} aboard {self._her_name(other)} still; she is "
                    f"{distance_words(metres)} off now, beyond a boat's pull.",
                    {"ship": other, "people": [p.id for p in theirs]},
                )
            )
        return lines

    def _hand(self, thing: Any, person: Person) -> None:
        from freesail.world import things as TH

        TH.put(thing, {"keeper": person.id, "keeper_home": str(getattr(person, "home", "") or "")})

    def _door_for_another(
        self, message: Message, letter: Any, who: str
    ) -> list[tuple[Severity, str, str, dict[str, Any]]]:
        """A letter for another than the captain at its end of the chain (package 100,
        step 2): handed to him sealed where he is aboard, the line his and the place's; else
        given to the captain sealed to keep for him, and not read."""
        p = self._addressee(message)
        if p is not None:
            self._hand(letter, p)
            where = self.effective_place(p)
            return [
                (
                    Severity.ROUTINE,
                    "message.door",
                    f"{who} brought {p.name} a letter from {message.origin}, sealed.",
                    {"origin": message.origin, "place": where, "to": p.name},
                )
            ]
        captain = self.captain
        self._hand(letter, captain)
        return [
            (
                Severity.ROUTINE,
                "message.door",
                f"{who} brought the captain a letter from {message.origin} directed to "
                f"{letter.to}, sealed; it is not his to open, and he has it in his keeping.",
                {"origin": message.origin, "place": captain.where},
            )
        ]


def _address(role: str, name: str) -> str:
    """How the log addresses a person: the captain by his rank, a warrant officer by his
    surname as the reckoning addresses the master, a boy by his name whole."""
    surname = name.split()[-1]
    if role in ("captain", "commander"):
        return f"Captain {surname}"
    if role in ("boy", "midshipman"):
        return f"Mr {surname}" if role == "midshipman" else name
    if role == "sergeant of marines":
        return f"Sergeant {surname}"  # package 73
    return f"Mr {surname}"


def _to_words(place: str) -> str:
    if place == "cabin":
        return "to the cabin"
    if place in ("quarterdeck", "deck"):
        return "aft"
    return f"to {PLACES[place].name}"


def _bare_names(p: Any) -> tuple[str, str]:
    """A person's name in the lookup's words, whole and without its 'Mr' (package 118: a
    person made as "Mr Abel Coffin" answered to "Mr Coffin" and not to his own name, the
    words asked being stripped of their 'Mr' and his name not). The words asked are
    stripped too, so "Mr Abel Coffin", "Abel Coffin" and "Mister Abel Coffin" all find him."""
    whole = _words(p.name)
    return whole, whole.removeprefix("mr ").removeprefix("mister ")


def bears_the_name(person: Any, words: str) -> bool:
    """Whether a person bears these words as his whole name, with or without 'Mr' (the
    refusal of a name already borne, package 118); never by his surname alone."""
    key = _words(words).removeprefix("mr ").removeprefix("mister ")
    return bool(key) and key in _bare_names(person)


def _words(text: str) -> str:
    t = str(text).lower().replace("’", "'").replace("-", " ")
    if not t.isascii():  # "Dona Ines" is Doña Inés
        t = unicodedata.normalize("NFKD", t)
        t = "".join(c for c in t if not unicodedata.combining(c))
    t = "".join(c if c.isalnum() or c in " '" else " " for c in t)
    t = " ".join(t.split())
    for lead in ("for the ", "for ", "the "):
        if t.startswith(lead):
            t = t[len(lead) :]
    return t


def _age_words(age: int) -> str:
    """'sixty years of age' (package 52), in words up to a hundred."""
    return f"{_number_words(age)} years of age"


_UNITS = (
    "",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
)
_TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")


def _number_words(n: int) -> str:
    if n <= 0 or n >= 100:
        return str(n)
    if n < 20:
        return _UNITS[n]
    tens, unit = divmod(n, 10)
    return _TENS[tens] + (f"-{_UNITS[unit]}" if unit else "")
