"""Each vessel served by a key of her own, never her id (carried fault 127; the lead's nudge 253).

A vessel's id is often her very name or her port (the naval cruise's `lark`, the pilot's
`plymouth-pilot-cutter-1`); served beside her true bearing before the lookout has made her out,
it told the page and every station what the deck could not. So, at the door:

- **Everything served to a page or a station names each vessel by a key** (`served`): the
  snapshot, the log's lines and their data, the readings, a picture's words. The game's own log
  and the director keep the true id; nothing of the rules changes, and no pinned day moves.
- **A key carries exactly what the deck knows of a sail, and no more.** It is made from the
  game's salt, the observing hull and the vessel, and her sighting by that hull's lookout
  (`key_of`): two ships' stations hold different keys for one sail, so that they cannot settle
  by a key what their lookouts could not; and a sail lost and raised again comes with a new
  key. The lookout keeps no reckoning that a sail raised again is the same (her level made out
  and her name are lost with her: package 95), so each raising is a sighting of its own, the
  same key while she is held in sight; once she is known by her name, the name is her
  continuity.
- **The salt** is drawn at random when it is first wanted, outside the rules' random numbers,
  and kept on the game's World: in its save (`sail_salt`), in its checkpoint (the World's own
  state) and read again by a replay, so that a replay serves the keys the play served. A save
  without one has one drawn at the first key served from it or at its next save, whichever
  comes first, and keeps it from then (the lead's nudge 291, (b): not at its loading).
- **What comes back** (`door_order`): an order given at a page or a station names a sail by
  her key (put into the lookout's own words for her), by the name the deck knows her by, or by
  the lookout's words; a vessel's id, or a name the deck has not had, is refused in the
  lookout's own words for any sail nothing answers to, so that the door cannot be used to try
  names.
"""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
from typing import Any

KEY_PREFIX = "sail-"
KEY_HEX = 8
KEY_RE = re.compile(r"\bsail-[0-9a-f]{8}\b")


def _root(world: Any) -> Any:
    from freesail.world.hulls import world_of

    return world_of(world) or world


def salt_of(world: Any) -> str:
    """The game's salt: the root World's, drawn at random the first time it is wanted."""
    root = _root(world)
    salt = root.__dict__.get("sail_salt")
    if not salt:
        salt = root.__dict__["sail_salt"] = secrets.token_hex(16)
    return str(salt)


def observer_of(world: Any) -> str:
    """The hull whose deck the serving is of: a crewed hull's own (her vessel's), or the hull
    the game's World follows (the page's, the player's person's)."""
    vessel = world.__dict__.get("vessel") if hasattr(world, "__dict__") else None
    if vessel is not None and getattr(vessel, "id", None):
        return str(vessel.id)
    followed = getattr(world, "followed", None)
    if followed:
        return str(followed)
    own = getattr(world, "own", None)
    return str(getattr(own, "id", "") or "")


def _own_ids(world: Any) -> set[str]:
    from freesail.world.hulls import own_id, players_id

    return {own_id(), players_id(world), observer_of(world)}


def vessel_ids(world: Any) -> set[str]:
    """Every vessel's id in the world but the observing hull's and the player's ship's."""
    vessels = getattr(_root(world), "vessels", None) or getattr(world, "vessels", None)
    ids = {str(v.id) for v in getattr(vessels, "vessels", ()) or ()}
    return ids - _own_ids(world)


def key_of(world: Any, vessel_id: str, tick: int | None = None, observer: str | None = None) -> str:
    """Her key to the observing hull, in her sighting at `tick` (now, by default): `sail-` and
    eight hex digits of a keyed hash of the salt, the observer, the vessel and the tick her
    sighting began ("unseen" where this hull's lookout has never raised her)."""
    obs = observer if observer is not None else observer_of(world)
    now = int(world.clock.tick) if tick is None else int(tick)
    lookout = getattr(world, "lookout", None)
    raised = lookout.sighting(vessel_id, now) if hasattr(lookout, "sighting") else None
    message = f"{obs}|{vessel_id}|{'unseen' if raised is None else raised}"
    digest = hmac.new(salt_of(world).encode("ascii"), message.encode("utf-8"), hashlib.sha256)
    return KEY_PREFIX + digest.hexdigest()[:KEY_HEX]


_TOKEN_SPLIT = re.compile(r"([:/#])")
# the fields of a mapping that names a vessel by her id (`vessel`) where her name is written
# beside it: the stations table's row of another hull ('lookout of Renard', and its line)
_NAMED_FIELDS = ("ship", "name", "station", "line", "words")


def served(world: Any, value: Any, tick: int | None = None) -> Any:
    """`value` as a page or a station is served it: every string that is a vessel's id, or a
    token of one (`lark:300:1`, a station's `renard/lookout`), and every key of a mapping that
    is one, named by her key to the observing hull at `tick` (a log line's own tick; now, by
    default); and a mapping that names a vessel by her id (`vessel`) gives her name beside it
    (`ship`, `name`) as her key where the deck has not had it (the stations table's row of
    another hull: nudge 287, (a)). A copy; the game's own value is not changed."""
    ids = vessel_ids(world)
    if not ids:
        return value
    keys: dict[str, str] = {}

    def key(vid: str) -> str:
        if vid not in keys:
            keys[vid] = key_of(world, vid, tick)
        return keys[vid]

    def walk(v: Any) -> Any:
        if isinstance(v, str):
            if v in ids:
                return key(v)
            if ":" in v or "/" in v or "#" in v:
                parts = _TOKEN_SPLIT.split(v)
                if any(t in ids for t in parts):
                    return "".join(key(t) if t in ids else t for t in parts)
            return v
        if isinstance(v, dict):
            out = {
                (key(k) if isinstance(k, str) and k in ids else k): walk(x) for k, x in v.items()
            }
            vid = v.get("vessel")
            if isinstance(vid, str) and vid in ids:
                vessel = _vessel(world, vid)
                name = str(getattr(vessel, "name", "") or "")
                if vessel is not None and name and not name_known(world, vessel):
                    said = re.compile(rf"(?<![\w]){re.escape(name)}(?![\w])")
                    for field in _NAMED_FIELDS:
                        if isinstance(out.get(field), str):
                            out[field] = said.sub(key(vid), out[field])
            return out
        if isinstance(v, (list, tuple)):
            return [walk(x) for x in v]
        return v

    return walk(value)


def _vessel(world: Any, vid: str) -> Any:
    vessels = getattr(_root(world), "vessels", None)
    return vessels.get(vid) if vessels is not None and hasattr(vessels, "get") else None


def in_sight_by_key(world: Any, key: str) -> Any:
    """The vessel in sight of the observing hull that `key` names now, or None: None too
    where two answer to it (eight hex digits may meet; the lead's nudge 287, (d)), so that an
    order naming it is refused as any name nothing answers to and never given to the first."""
    lookout = getattr(world, "lookout", None)
    vessels = getattr(_root(world), "vessels", None)
    if lookout is None or vessels is None:
        return None
    found = [
        fid.removeprefix("sail:")
        for fid in getattr(lookout, "_sails_seen", None) or {}
        if key_of(world, fid.removeprefix("sail:")) == key
    ]
    return vessels.get(found[0]) if len(found) == 1 else None


def name_known(world: Any, vessel: Any) -> bool:
    """Whether the deck of the observing hull has her name, by the lookout's own rule
    (`lookout.name_had`: a hail, the private signal, a consort's pendant, or her words made out
    saying it); a boat's people have what their ship's deck has (the lead's nudge 290: a
    launch four cables from a brig she has made out knows her for a merchant brig, and by her
    name only where her ship's deck had it)."""
    from freesail.world import lookout as L

    if "far" in (
        getattr(world, "shape", None),
        getattr(getattr(world, "crew", None), "shape", None),
    ):
        # a hull sailing in the far shape: her lookout does not look, and the door has no
        # deck's knowledge to judge a name by; it goes to the game as before (her id does not)
        return True
    observer = observer_of(world)
    if L.name_had(world, vessel, observer):
        return True
    ship = _boats_ship(world, observer)
    return ship is not None and L.name_had(ship, vessel, str(getattr(ship, "id", "") or ""))


def _boats_ship(world: Any, observer: str) -> Any:
    """The hull of the ship whose boat the observing hull is, or None."""
    from freesail.world.boats import ship_of

    hull = (getattr(_root(world), "hulls", None) or {}).get(observer)
    return ship_of(_root(world), hull) if hull is not None else None


def _norm(words: str) -> str:
    """Words as an order's are read: lower case, a hyphen a space, the article left off."""
    w = " ".join(str(words or "").lower().replace("-", " ").replace("'", " ").split())
    return w.removeprefix("the ").strip()


def _lookout_words(world: Any, vessel: Any) -> str | None:
    """The lookout's own words for a sail in sight ('the cutter on the larboard quarter,
    bearing S'), which the game's orders read back (`Lookout.sail_named`)."""
    try:
        items = (world.readings["strangers"] or {}).get("items", [])
    except Exception:  # noqa: BLE001 - no lookout, no words
        return None
    for item in items:
        if item.get("id") == vessel.id:
            words = str(item.get("words") or "").split(", distant")[0]
            return "the " + words.removeprefix("a ").removeprefix("an ") if words else None
    return None


def door_order(world: Any, text: str) -> tuple[str, str | None]:
    """An order given at a page or a station, at the door (carried fault 127): the words the
    game is given, and the refusal where the order guesses at a sail. A key the door served
    is taken, put into the lookout's own words for her; a key that names no sail in sight
    stays, and the game finds nothing by it. A vessel's id, or a name the deck has not had,
    is a guess: refused in the lookout's words for any sail that nothing answers to, said to
    the asker alone and kept out of the log and the journal, so that the replay of the game
    is the game's (the game's own lookout reads a sail's id and her name by design: package
    95's `Lookout._names_of`)."""

    def taken(m: re.Match[str]) -> str:
        v = in_sight_by_key(world, m.group(0))
        words = _lookout_words(world, v) if v is not None else None
        return words or m.group(0)

    given = KEY_RE.sub(taken, str(text))
    said = _norm(given)
    vessels = getattr(_root(world), "vessels", None)
    own = _own_ids(world)
    for v in getattr(vessels, "vessels", ()) or ():
        if str(v.id) in own:
            continue
        name = _norm(getattr(v, "name", "") or "")
        for word in (_norm(str(v.id)), name):
            if not word or not re.search(rf"(?<![\w]){re.escape(word)}(?![\w])", said):
                continue
            if word == name and name_known(world, v):
                continue
            return text, _unknown_sail(world, word)
    return given, None


def refused(world: Any, text: str, guess: str, actor: str = "captain") -> Any:
    """The door's refusal of a guess as the game words its own refusal of a name nothing
    answers to (`World.submit`): the same line, actor, data and stamp, said to the asker alone
    and written nowhere, neither the log nor the journal (the lead's nudge 256: "a refused guess
    stays the asker's own")."""
    from freesail.core.events import Event, Severity

    said = " ".join(str(text).split())
    return Event(
        tick=world.clock.tick,
        ship_time=world.clock.ship_time,
        severity=Severity.ROUTINE,
        kind="order.rejected",
        text=f"Order not carried out ({said!r}): {guess}",
        actor=actor,
        data={"order": said, "reason": guess},
    )


def _unknown_sail(world: Any, words: str) -> str:
    """The lookout's own words for words that name no sail in sight (`sail_refusal`)."""
    look = getattr(world, "lookout", None)
    if hasattr(look, "sail_refusal"):
        try:
            heading = float(world.readings["heading"])
        except Exception:  # noqa: BLE001 - no heading read: the words alone
            heading = 0.0
        return str(look.sail_refusal(words, heading, world))
    from freesail.world.lookout import quoted_words

    return f"Nothing in sight answers to {quoted_words(words)!r}."
