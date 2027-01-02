"""Where each person of a ship's company stands, for the shot that strikes her (package 149; the
owner's word of 19 December 2026: the men hurt "shouldn't be taken in a fixed list, but spread,
and, ideally, relevant at least somewhat to the aim and the position of the person").

One rule with two readers: the hit model (`hits._casualties`) and the musketry
(`small_arms.exposed_to_musketry`). It is read off the muster and the quarter bill as they stand
and keeps no state of its own; nothing here draws.

**At quarters** (`_POSTS` and `_DIVISIONS`): the captain, the first lieutenant and the master on
the quarterdeck with the men at the helm; the other lieutenants with their guns, on her covered
gun decks where she has them ("The lieutenants are usually stationed to command the different
batteries ... The master superintends the movements of the ship": Falconer 1780, QUARTERS; Luce
1884 pp. 801 to 802; the *Caesar*'s of 1794 and Cumby's *Bellerophon*, Design-Ship-Bellerophon.md
§6.5); the boatswain on the forecastle (Luce, the same); the marines on the poop, the forecastle
or the gangway (Falconer); the gunner in the magazine (Luce); the carpenter and the carpenter's
crew in the wings and the surgeon and the mates in the cockpit (Luce; the 74's people file); the
purser and the chaplain in the cockpit, as the *Victory*'s Burke and Scott were (Beatty,
*Authentic Narrative of the Death of Lord Nelson*, 1807, pp. 36 to 37): one first rate on
one day, a source and not a rule, so JUDGEMENT for the smaller ships. JUDGEMENT, no source found:
the second master and the sailmaker on deck, the master-at-arms below at the hatchways, and the
captain's clerk with the powder's people, where the quarter bill puts an idler (the *Victory*'s
was struck somewhere above the cockpit).

**Not at quarters** the watch bill says which hands are on deck (`crew.on_deck`); the rest are
below, and the officers, whom no watch bill holds, are placed by their posts.

**Below** is read from the hull's own profile, never from her name (`covered_decks`).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from freesail.crew.model import TOPS, Sailor, Station
from freesail.crew.quarters import CARPENTER, HELM, MARINES, POWDER, SURGEON, TRIMMERS

__all__ = [
    "COVERED",
    "DECK",
    "LOW",
    "PASSAGES",
    "Place",
    "covered_decks",
    "places_of",
]

# The four places a person can be.
DECK = "deck"  # under the sky: the upper works, or the one deck of a ship with no other
COVERED = "covered"  # on a covered gun deck
PASSAGES = "passages"  # between the magazine and the guns, and the watch below
LOW = "low"  # the cockpit, the magazine, the wings

# A gun deck is covered when the decks above it lie over more than this share of its length...
COVERED_SHARE = 0.5  # JUDGEMENT: the frigate's quarterdeck and forecastle cover seven tenths
# ...with at least this headroom, so that a deck raised a step covers nobody. No file of today
# turns on it: the share alone decides every one of them.
COVERED_HEADROOM_M = 1.6  # JUDGEMENT: the least a gun is served under

# The gun decks a deck above may cover, from below, and every deck in its order.
_GUN_DECKS = ("lower", "middle", "upper")
_DECKS = (*_GUN_DECKS, "quarterdeck", "forecastle", "roundhouse")

# Where along her a person stands who has no gun, as a share of her length from amidships,
# forward positive (JUDGEMENT all: the parts of the ship they work).
_STATION_X: dict[Station, float] = {
    Station.FORECASTLE: 0.35,
    Station.FORE_TOP: 0.30,
    Station.MAIN_TOP: 0.0,
    Station.MIZZEN_TOP: -0.30,
    Station.AFTERGUARD: -0.30,
    Station.WAISTERS: 0.0,
}
QUARTERDECK_X = -0.375  # the middle of the after quarter

# The posts on the quarterdeck itself. A brig's "commander" is her captain, and her one
# "lieutenant" her first.
_QUARTERDECK_POSTS = frozenset(
    {"captain", "commander", "second captain", "first lieutenant", "lieutenant", "master"}
)
# The three-decker's two lieutenants who fight on deck: the fifth at the signals on the poop and
# the ninth with the quarterdeck's and the forecastle's guns (data/people/three-decker.yaml).
_NINE_LIEUTENANTS_ON_DECK = frozenset({"fifth lieutenant", "ninth lieutenant"})
_POSTS: dict[str, str] = {
    "gunner": LOW,
    "carpenter": LOW,
    "surgeon": LOW,
    "purser": LOW,
    "chaplain": LOW,
    "master-at-arms": PASSAGES,  # JUDGEMENT: at the hatchways
}
_DIVISIONS: dict[str, str] = {
    TRIMMERS: DECK,
    HELM: DECK,
    MARINES: DECK,
    POWDER: PASSAGES,
    CARPENTER: LOW,
    SURGEON: LOW,
}


@dataclass(frozen=True)
class Place:
    """One person's place: which of the four, the deck of the gun served (None: no gun's, or a
    lieutenant's of any covered deck), where along the hull (None: anywhere), whether of the
    quarterdeck's own people, and whether of the topmen who go aloft."""

    sailor: Sailor
    where: str
    deck: str | None = None
    x_m: float | None = None
    quarterdeck: bool = False
    topman: bool = False


def covered_decks(ship: Any) -> frozenset[str]:
    """Her covered gun decks, by the profile her file gives: a gun deck with higher decks over
    more than `COVERED_SHARE` of its length at `COVERED_HEADROOM_M` or more. A frigate's one, a
    two-decker's two, a three-decker's three; none for a hull of one flush deck, a hull whose
    quarterdeck is a step, or a file with no profile."""
    hull = getattr(getattr(ship, "spec", None), "hull", None)
    profile = getattr(hull, "profile", None)
    lines = {
        word: sorted((float(x), float(z)) for x, z in pts)
        for word, pts in (getattr(profile, "decks_m", None) or ())
    }
    # a gun deck has ports: a frigate's lower deck, where her people berth, has none
    ported = {word for word, _ports in (getattr(profile, "ports_m", None) or ())}
    out = set()
    for word in _GUN_DECKS:
        line = lines.get(word)
        if not line or word not in ported:
            continue
        above = [lines[d] for d in _DECKS[_DECKS.index(word) + 1 :] if d in lines]
        steps = 100
        x0, x1 = line[0][0], line[-1][0]
        under = 0
        for i in range(steps):
            x = x0 + (x1 - x0) * (i + 0.5) / steps
            z = _at(line, x)
            over = [_at(a, x) for a in above if a[0][0] <= x <= a[-1][0]]
            under += any(o - z >= COVERED_HEADROOM_M for o in over)
        if under > COVERED_SHARE * steps:
            out.add(word)
    return frozenset(out)


def _at(line: list[tuple[float, float]], x: float) -> float:
    for (a, za), (b, zb) in zip(line, line[1:], strict=False):
        if a <= x <= b:
            return za if b == a else za + (zb - za) * (x - a) / (b - a)
    return line[0][1] if x < line[0][0] else line[-1][1]


def places_of(ship: Any, covered: frozenset[str] | None = None) -> list[Place]:
    """Every fit person of her company in their place now, in the muster's order."""
    crew = ship.extra.get("crew")
    if crew is None:
        return []
    if covered is None:
        covered = covered_decks(ship)
    length = float(getattr(getattr(ship, "hull", None), "length", 40.0) or 40.0)
    quarters = ship.extra.get("quarters")
    if quarters is None or not getattr(quarters, "at_quarters", False):
        return _by_the_watch(ship, crew, length)
    guns = getattr(ship, "guns", {}) or {}
    from freesail.world.water import PUMPS_ID

    billed: dict[str, Place] = {}
    for gc in quarters.crews.values():
        deck = next((guns[g].deck for g in gc.guns if g in guns), None)
        where = COVERED if deck in covered else DECK
        for s in gc.members:
            if s.at == PUMPS_ID and covered:
                billed[s.id] = Place(s, COVERED)  # her pumps' brakes are on the gun deck
            elif s.at is not None and s.at != gc.key:
                # lent from the gun to the sails: at the ropes on deck
                billed[s.id] = Place(s, DECK, x_m=_station_x(s, length))
            else:
                billed[s.id] = Place(s, where, deck=deck, x_m=float(gc.x_m))
    for name, men in quarters.divisions.items():
        where = _DIVISIONS.get(name, DECK)
        for s in men:
            if name == HELM:
                billed[s.id] = Place(s, DECK, x_m=QUARTERDECK_X * length, quarterdeck=True)
            elif name == TRIMMERS:
                top = s.station in TOPS
                billed[s.id] = Place(s, DECK, x_m=_station_x(s, length), topman=top)
            else:
                billed[s.id] = Place(s, where)
    nine = "ninth lieutenant" in crew.posts
    out = []
    for s in crew.sailors:
        if not s.fit:
            continue
        place = billed.get(s.id)
        if place is None:
            place = _by_post(s, covered, nine, length)
        out.append(place)
    return out


def _by_post(s: Sailor, covered: frozenset[str], nine: bool, length: float) -> Place:
    """An officer at quarters, or a hand the bill has not told off (on deck)."""
    post = s.post or ""
    if post in _QUARTERDECK_POSTS:
        return Place(s, DECK, x_m=QUARTERDECK_X * length, quarterdeck=True)
    if post in _POSTS:
        return Place(s, _POSTS[post])
    if post == "boatswain":
        return Place(s, DECK, x_m=_STATION_X[Station.FORECASTLE] * length)
    if covered and post.endswith("lieutenant"):
        if not (nine and post in _NINE_LIEUTENANTS_ON_DECK):
            return Place(s, COVERED)
    return Place(s, DECK, x_m=_station_x(s, length))


def _by_the_watch(ship: Any, crew: Any, length: float) -> list[Place]:
    """Not at quarters: the hands the watch bill has on deck there, the other hands below. The
    officers are in no watch (`crew/bill.py`), so each by the post as at quarters, but with no
    battery manned every lieutenant is on deck (JUDGEMENT)."""
    from freesail.combat.hits import _clock_of

    up = {s.id for s in crew.on_deck(_clock_of(ship))}
    out = []
    for s in crew.sailors:
        if not s.fit:
            continue
        if s.station is Station.QUARTERDECK:
            out.append(_by_post(s, frozenset(), False, length))
        elif s.id not in up:
            out.append(Place(s, PASSAGES))
        else:
            out.append(Place(s, DECK, x_m=_station_x(s, length)))
    return out


def _station_x(s: Sailor, length: float) -> float | None:
    share = _STATION_X.get(s.station)
    return None if share is None else share * length
