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
  her key, by the name the deck knows her by, or by the lookout's words. A key is put into words
  that the game's own search finds the key's sail by, and the order is refused where there are
  none (two like sail on one bearing). A vessel's id, or a name the deck has not had, is a guess
  only where the order takes a sail's name (the lead's nudge 300): refused in the words of a
  name nothing answers to, so that the door cannot be used to try names; and a ship on the sea
  called by an ordinary word stops no order that says the word.
"""

from __future__ import annotations

import hashlib
import hmac
import itertools
import re
import secrets
from contextlib import contextmanager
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
# The fields that hold words somebody said or wrote (an order as typed, a note, a standing order's
# name) and the game's sentences: never an id of the game's own. They are served as they stand,
# whatever they say, and a list of them with them (a book's `lines`): a scan of them would put a
# key where the asker's own word happens to be a true id and leave a nonsense word alone, and so
# tell the one from the other.
SAID_FIELDS = frozenset(
    (
        "order",
        "words",
        "text",
        "lines",
        "question",
        "mark",
        "name",
        "title",
        "book",
        "books",
        "note",
        "reason",
        "said",
        "kind",  # a station asks its journal for a kind of entry, and is answered with the word
    )
)


def served(world: Any, value: Any, tick: int | None = None) -> Any:
    """`value` as a page or a station is served it: every string that is a vessel's id, or a
    token of one (`lark:300:1`, a station's `renard/lookout`), and every key of a mapping that
    is one, named by her key to the observing hull at `tick` (a log line's own tick; now, by
    default); and a mapping that names a vessel by her id (`vessel`) gives her name beside it
    (`ship`, `name`) as her key where the deck has not had it (the stations table's row of
    another hull: nudge 287, (a)). What a person said or wrote, and the game's sentences
    (`SAID_FIELDS`, and any string of more words than one), are served as they stand. A copy;
    the game's own value is not changed."""
    ids = vessel_ids(world)
    if not ids:
        return value
    keys: dict[str, str] = {}

    def key(vid: str) -> str:
        if vid not in keys:
            keys[vid] = key_of(world, vid, tick)
        return keys[vid]

    def as_said(v: Any) -> bool:
        return isinstance(v, str) or (
            isinstance(v, (list, tuple)) and all(isinstance(x, str) for x in v)
        )

    def walk(v: Any) -> Any:
        if isinstance(v, str):
            if v in ids:
                return key(v)
            if (":" in v or "/" in v or "#" in v) and " " not in v:
                parts = _TOKEN_SPLIT.split(v)
                if parts[0] == "light" and parts[-1] in ids:
                    # a light raised in the look that lost her sail is not known for that sail: it
                    # is keyed as of the next second, where the line of the loss keeps her old key
                    now = int(world.clock.tick) if tick is None else int(tick)
                    return "".join(parts[:-1]) + key_of(world, parts[-1], now + 1)
                if any(t in ids for t in parts):
                    return "".join(key(t) if t in ids else t for t in parts)
            return v
        if isinstance(v, dict):
            out = {
                (key(k) if isinstance(k, str) and k in ids else k): (
                    x if k in SAID_FIELDS and as_said(x) else walk(x)
                )
                for k, x in v.items()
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
    """Words as the game's own search reads a name, by the game's own reading of one
    (`world.geo.name_words`, which the lookout and every finder of a ship by her name go by):
    lower case, accents folded, letters of another width or joined in one taken for the plain
    ones, apostrophes dropped, every other mark a space. The door read a name by a rule of its
    own, which kept an accent and made a space of an apostrophe: 'Flŷ' and "F'ly" were then no
    guess to the door and the Fly to the lookout, and the order was carried out (carried fault
    355). One reading for both, so that what the door refuses and what the lookout answers
    cannot part."""
    from freesail.world.geo import name_words

    return " ".join(name_words(str(words or "")))


def _stands_in(word: str, words: str) -> bool:
    """Whether `word` (normalised) stands whole among `words` (normalised)."""
    return bool(word) and f" {word} " in f" {words} "


def _not_had(world: Any, actor: str | None = None) -> dict[str, bool]:
    """Every vessel's id but his own, and whether the deck has had her name: what a search by
    name is to pass over for the asker (`world.ships.names_not_had`). The asker's own ship is
    his wherever he stands (`_askers_own`)."""
    vessels = getattr(_root(world), "vessels", None)
    own = _decks_own(world) | _askers_own(world, actor)
    return {
        str(v.id): name_known(world, v)
        for v in getattr(vessels, "vessels", ()) or ()
        if str(v.id) not in own
    }


def _askers_own(world: Any, actor: str | None) -> set[str]:
    """The id of the ship the asker is of, where he gives the order aboard another: a man names
    his own ship wherever he stands (the lead's ruling of 25 December 2026, 19:57 UTC). It is
    his own knowledge and not the deck's: a visiting captain, the player a visitor, an officer
    of ours aboard a prize. The deck's own people get no leave by his being aboard, and an
    order with no person behind it (a standing order's firing, a rule) has none. Until the
    people are mustered nobody has moved from his place, so nobody is aboard another ship, and
    the asking musters nobody (a replay, which knows no door, would muster them later)."""
    if not actor:
        return set()
    from freesail.world.movement import _mustered, person_of_actor

    if not _mustered(world):
        return set()

    person = person_of_actor(world, actor)
    home = str(getattr(person, "home", "") or "")
    return {home} if home else set()


def _decks_own(world: Any) -> set[str]:
    """The ids a deck's own ship answers to at this door: the observing hull's, and for a boat's
    people their ship's. NOT the player's ship's where the deck is another's (carried fault
    175: `_own_ids` left her out of every deck's list, so from any other ship's deck the
    player's ship was found by a name that deck had not had, typed or fired; a deck names only
    a ship whose name it has had, and the player's ship is no exception)."""
    observer = observer_of(world)
    ship = _boats_ship(world, observer)
    return {observer, str(getattr(ship, "id", "") or observer)}


def _another_of_the_name(world: Any, vessel: Any) -> bool:
    """Whether another ship on the sea is called as she is, or another sail in sight has said
    she is: an order by the name alone may go to that one."""
    mine = _norm(vessel.name).removeprefix("the ")
    lookout = getattr(world, "lookout", None)
    return any(
        str(v.id) != str(vessel.id)
        and not getattr(v, "done", False)
        and _norm(v.name).removeprefix("the ") == mine
        for v in getattr(getattr(_root(world), "vessels", None), "vessels", ()) or ()
    ) or any(
        s.seen_as == "sail"
        and str(s.feature.modern) != str(vessel.id)
        and lookout.called(s, mine, world)
        for s in getattr(lookout, "sightings", None) or ()
    )


def _guessed_in(world: Any, words: str, hidden: dict[str, bool]) -> bool:
    """Whether an id, or a name the deck has not had, stands anywhere in the words: whether the
    order is to be read twice at all."""
    said = _norm(words)
    for vid, known in hidden.items():
        if _stands_in(_norm(vid), said):
            return True
        if not known:
            name = _norm(getattr(_vessel(world, vid), "name", "") or "")
            if _stands_in(name.removeprefix("the "), said):
                return True
    return False


# The refusals of the door's own, for a key that can be put into no words of the game's
TWO_ANSWER = (
    "Two sail in sight answer to {words!r}, the lookout's words for her, and the order would "
    "go to the other: it is not given. Give it when they bear apart, or when her name is had."
)
IN_THE_BOOK = (
    "A standing order cannot name a sail the deck knows by no name of her own: the lookout's "
    "words for her now ({words!r}) may be another sail's when the order comes to be given. "
    "Say 'the sail' for the nearest, or give the order when the time comes."
)
NAMED_ALIKE = (
    "A standing order cannot name her as {words!r}: the name may be another sail's when the "
    "order comes to be given. Give it when the time comes."
)


def _calls(world: Any, vessel: Any) -> list[str]:
    """What a sail in sight may be called in an order to the game, shortest first: her name
    where the deck has had it; the lookout's own words for her, her kind, her quarter and her
    bearing ('the cutter on the larboard quarter bearing S', no comma: a comma ends the head of
    a hail); the same with her distance; and with another sail in sight, the same as the nearer
    or the farther of such, which is always one, so that the key of a sail in sight never fails
    for want of words, nor is its order asked "which" (carried fault 565)."""
    out: list[str] = []
    name = str(getattr(vessel, "name", "") or "")
    if name and name_known(world, vessel):
        out.append("the " + name.removeprefix("the ").removeprefix("The "))
    try:
        items = (world.readings["strangers"] or {}).get("items", [])
    except Exception:  # noqa: BLE001 - no lookout, no words
        return out
    for item in items:
        if item.get("id") != vessel.id:
            continue
        words = str(item.get("words") or "")
        # the name the lookout leads them with, a false one she has given too, is no part of what
        # she is seen to be: a hail, for one, finds no sail by a liar's name
        words = words.removeprefix(f"the {item.get('name')}, ")
        words = words.removeprefix("a ").removeprefix("an ")
        if words:
            whole = words.split(": ")[0]  # no farther: how she stands is no part of a name
            near = whole.split(", distant")[0]
            out += ["the " + w.replace(",", "") for w in dict.fromkeys((near, whole))]
            if len(items) > 1:
                from freesail.world.lookout import RANKS

                last = out[-1].removeprefix("the ")
                nations, shown = getattr(world, "nations", None), item.get("nation")
                whose = f"{nations.get(str(shown)).adjective} " if shown and nations else ""
                ranks = [r for r in RANKS if r not in ("nearest", "farthest")]
                # and with her colours, by which alone the guns are given a friend (565)
                out += [f"the {r} {last}" for r in ranks]
                out += [f"the {r} {whose}{last}" for r in ranks if whose]
            elif (shown := item.get("nation")) and getattr(world, "nations", None) is not None:
                whose = world.nations.get(str(shown)).adjective
                out.append(f"the {whose} {out[-1].removeprefix('the ')}")
    return out


def _as_the_giver(world: Any, actor: str) -> Any:
    """The order's giver on the ship while the door reads it, as `World.submit` keeps him there
    while the game does (`core.world.ORDER_ACTOR`): who may order it, and where he stands. And
    whether he gives it from his cot (`core.world.FROM_HIS_COT`): a sleeping player's order of
    the deck is obeyed as he wakes, so the door reads it as the game will obey it and not as
    refused for his place (a line refused for the place was taken for no guess, and the game
    then woke him and found the ship by a name the deck had not had: carried fault 175). The
    door asks the needs (`from_his_cot`) and wakes nobody: the game alone does, in
    `World.submit`, so a line that is no order in the end leaves him asleep in play and in a
    replay alike."""
    from freesail.core.world import FROM_HIS_COT, ORDER_ACTOR

    @contextmanager
    def standing() -> Any:
        extra = getattr(getattr(world, "ship", None), "extra", None)
        if not isinstance(extra, dict):
            yield
            return
        before = extra.get(ORDER_ACTOR)
        cot_before = extra.get(FROM_HIS_COT)
        needs = getattr(world, "needs", None)
        extra[ORDER_ACTOR] = actor
        if needs is not None and hasattr(needs, "from_his_cot") and needs.from_his_cot(actor):
            extra[FROM_HIS_COT] = True
        try:
            yield
        finally:
            if before is None:
                extra.pop(ORDER_ACTOR, None)
            else:
                extra[ORDER_ACTOR] = before
            if cot_before is None:
                extra.pop(FROM_HIS_COT, None)
            else:
                extra[FROM_HIS_COT] = cot_before

    return standing()


def _finds(ship: Any, line: str, hidden: dict[str, bool] | None = None) -> tuple[Any, str]:
    """(the ids of the vessels the order names, "") by the game's own search, or (None, the
    refusal) where the game refuses the words; with the ids and names of `hidden` passed over."""
    from freesail.orders import sails
    from freesail.orders.errors import OrderError
    from freesail.world.ships import names_not_had

    try:
        if hidden is None:
            return sails.named(ship, line), ""
        with names_not_had(hidden):
            return sails.named(ship, line), ""
    except OrderError as e:
        return None, str(e)


def door_order(world: Any, text: str, actor: str = "captain") -> tuple[str, str | None]:
    """An order given at a page or a station, at the door (carried fault 127; the lead's nudge
    300): the words the game is given, and the refusal where the order guesses at a sail.

    - **A name or an id the deck has not had** is refused where the order takes a sail's name,
      and there alone. The game's own search for the ship is read twice and nothing done
      (`orders.sails.named`): as the game will read it, and with what the deck has not had
      passed over (`world.ships.names_not_had`). Where the two find the same, the words name
      no ship by what the deck cannot know, and the order is the game's, whatever ship on the
      sea is called Fly, Hope or Union: `let fly the jib sheet`, `say to the master: I hope to
      raise Ushant by dawn`. Where they differ it is a guess: refused in the words the second
      reading was refused in, those of a name nothing answers to, said to the asker alone and
      kept out of the log and the journal.
    - **A key the door served** goes to the key's own sail or to none: she is called by her
      name where the deck has had it, else by the lookout's words for her, else by those with
      her distance (`_calls`), and each is tried by the game's own search before it is given;
      where none finds her alone the order is refused (`TWO_ANSWER`). A key that names no sail in
      sight stays, and the game finds nothing by it. The key of a ship surely ours is refused
      where her name is (`_ours_by_a_key`).
    - **A standing order** is entered as typed where its orders name a ship by a name or an id
      the deck has not had, as one naming no ship at all is: the words are read when it fires,
      and its firing is asked this door's question then (`standing.runtime`), so that the two
      are entered alike and refused alike (carried fault 175; before it such an order was
      refused here and one naming no ship entered, which told the two apart, and one entered
      before the ship came found her by her name when it fired). A key there is taken where the
      deck has had her name and no other sail is called so, and refused otherwise
      (`IN_THE_BOOK`, `NAMED_ALIKE`); one that names no sail in sight is refused as any such
      name. A sheet of standing orders drafted in a book is read line by line as the orders it
      will enter (`books.rules_drafted`)."""
    from freesail.standing import grammar as standing
    from freesail.world import books

    line = str(text)
    ship = getattr(world, "ship", None)
    if ship is None or getattr(world, "is_observer", False):
        return line, None
    keyed = KEY_RE.search(line) is not None
    hidden = _not_had(world, actor)
    if not keyed and not _guessed_in(world, line, hidden):
        return line, None
    with _as_the_giver(world, actor):
        # a standing order, or a sheet of them in a book drafted, which `post the book` enters
        rules = books.rules_drafted(line) or [line]
        actions = [a for rule in rules for a in standing.actions_said(rule)]
        if actions:
            return _book_order(world, ship, line, actions)
        if keyed:
            line, refusal = _with_the_keys_sails(world, ship, line)
            if refusal is not None:
                return text, refusal
            if not _guessed_in(world, line, hidden):
                return line, None
        plain, _why = _finds(ship, line)
        decks, why = _finds(ship, line, hidden)
        if (plain, _why) == (decks, why):
            return line, None
        if decks:
            # the deck's words find a sail in sight, and the game's search another first by a
            # name the deck has not had ('the brig', and a ship called the Brig): hers
            found = _renamed(world, ship, line, decks, hidden)
            if found is not None:
                return found, None
        return text, why or _unknown_sail(world, _sail_words(ship, line))


def _sail_words(ship: Any, line: str) -> str:
    from freesail.orders import sails

    return " ".join(sails.words_of(ship, line)) or line


def _with_the_keys_sails(world: Any, ship: Any, line: str) -> tuple[str, str | None]:
    """The line with each key of a sail in sight put into words that find her, and the refusal
    where no words do."""
    from freesail.orders import sails

    keys = {k: in_sight_by_key(world, k) for k in dict.fromkeys(KEY_RE.findall(line))}
    calls = {k: _calls(world, v) for k, v in keys.items() if v is not None}
    calls = {k: c for k, c in calls.items() if c}
    if not calls:
        return line, None
    ours = _ours_by_a_key(world, ship, line, {k: (keys[k], c[0]) for k, c in calls.items()})
    if ours:
        return line, ours
    for chosen in itertools.product(*calls.values()):
        said = dict(zip(calls, chosen, strict=True))
        given = _put(line, said)
        found, _why = _finds(ship, given)
        place = _norm(" ".join(sails.words_of(ship, given)))
        # the keys that stand where the order takes a sail's name (its article gone with some
        # verbs: 'pull for the brig' is `pull for`, 'brig'); any other is in words said to a
        # person or written, which find no ship
        named = {k for k, w in said.items() if _stands_in(_norm(w).removeprefix("the "), place)}
        # and whatever ship the game's search finds is one of the keys' own, though none was seen
        # to stand there: no other is given an order by a key
        strays = bool(found) and not any(str(keys[k].id) in found for k in said)
        if (
            found is not None
            and not strays
            and all(
                str(keys[k].id) in found if k in named else _hers_alone(world, w, keys[k])
                for k, w in said.items()
            )
        ):
            return given, None
    # the fullest words for her: another sail found by them, or the game's own answer to them
    # (the order refused for a reason of its own, or no order that takes her there)
    lost = [k for k in said if found and (strays or k in named) and str(keys[k].id) not in found]
    if lost:
        return line, TWO_ANSWER.format(words=said[lost[0]])
    return given, None


def _ours_by_a_key(world: Any, ship: Any, line: str, sails_said: dict[str, tuple[Any, str]]) -> str:
    """The refusal of an order given of a stranger (engage her, chase her, lay her aboard) by the
    key of a ship surely ours, in the words of its refusal by her name
    (`Lookout.ours_so_called`); '' for any other. A key is hers alone, whoever else has given her
    name; and the lookout's words for her, tried where the game had refused her name, laid our
    guns on our own consort (the view's game-side reader; the lead's nudge 408). An order that is
    refused before it reads a name (`engage` with the people not at quarters) is the game's to
    refuse."""
    from freesail.orders import sails

    look = getattr(world, "lookout", None)
    given = _put(line, {k: words for k, (_, words) in sails_said.items()})
    if not hasattr(look, "surely_ours") or not sails.takes_a_stranger(ship, given):
        return ""
    if _finds(ship, given)[0] == []:
        return ""
    place = _norm(" ".join(sails.words_of(ship, given)))
    named = [v for v, w in sails_said.values() if _stands_in(_norm(w).removeprefix("the "), place)]
    return next((said for v in named if (said := look.surely_ours(world, v))), "")


def _put(line: str, said: dict[str, str]) -> str:
    """The line with each key's words in its place, an article typed before a key gone with it
    ('chase the KEY'), and a sail's word after the article ('hail the sail KEY', 'chase the brig
    KEY'): the game read 'the sail' alone, and took the nearest."""
    from freesail.orders.signals import SAIL_NOUNS

    nouns = "|".join(map(re.escape, SAIL_NOUNS))
    return re.sub(
        rf"(?:\bthe\s+(?:(?:{nouns})\s+)?)?({KEY_RE.pattern})",
        lambda m: said.get(m.group(1), m.group(0)),
        line,
        flags=re.I,
    )


def _hers_alone(world: Any, words: str, vessel: Any) -> bool:
    """Whether the lookout finds that vessel, and no other in sight, by the words."""
    lookout = getattr(world, "lookout", None)
    if not hasattr(lookout, "sails_named"):
        return True
    found = {str(s.feature.modern) for s in lookout.sails_named(words, world)}
    return found == {str(vessel.id)}


def _renamed(
    world: Any, ship: Any, line: str, decks: list[str], hidden: dict[str, bool]
) -> str | None:
    """The line with the words that name one sail put into other words that find her in the
    game's own search too, or None."""
    from freesail.orders import sails
    from freesail.world.ships import names_not_had

    with names_not_had(hidden):
        said = sails.words_of(ship, line)
    vessel = _vessel(world, decks[0]) if len(decks) == 1 else None
    if vessel is None or len(said) != 1:
        return None
    for call in _calls(world, vessel):
        hers = rf"(?:\bthe\s+)?{re.escape(said[0])}"
        given = re.sub(hers, lambda _m, c=call: c, line, count=1, flags=re.I)
        if given != line and _finds(ship, given)[0] == decks:
            return given
    return None


def _book_order(world: Any, ship: Any, line: str, actions: list[str]) -> tuple[str, str | None]:
    """A standing order at the door (`door_order`)."""
    from freesail.orders import sails

    given = " ".join(line.split())
    for action in actions:
        said = action
        for key in dict.fromkeys(KEY_RE.findall(action)):
            vessel = in_sight_by_key(world, key)
            calls = _calls(world, vessel) if vessel is not None else []
            if not calls:
                # lost to sight, or no key of any sail: it finds nobody now and never will
                if _stands_in(_norm(key), _norm(" ".join(sails.words_of(ship, said)))):
                    return given, _unknown_sail(world, key)
                continue
            said = _put(said, {key: calls[0]})
            place = _norm(" ".join(sails.words_of(ship, said)))
            if not _stands_in(_norm(calls[0]).removeprefix("the "), place):
                continue
            if not name_known(world, vessel):
                return given, IN_THE_BOOK.format(words=calls[0])
            if _another_of_the_name(world, vessel):
                return given, NAMED_ALIKE.format(words=calls[0])
        # a name or an id the deck has not had, where the order takes a sail's name, is NOT
        # judged here: the order is entered as typed, as one naming no ship at all is, and its
        # firing is asked the door's question when it fires (`standing.runtime`), so that the
        # two are entered alike and refused alike (carried fault 175)
        given = given.replace(action, said)
    return given, None


def by_a_key(text: str) -> bool:
    """Whether the order names a sail by a key the door served: its refusal is then the door's
    own word about the key (`refused`), which no sea without her has."""
    return KEY_RE.search(str(text)) is not None


@contextmanager
def as_of_no_ship(world: Any, guess: str | None, actor: str | None = None) -> Any:
    """While this stands, the game is given an order that guesses at a sail (`door_order`) **as
    it is given the same words on a sea where no ship is called so**: every name and id the
    asker's deck has not had is passed over by the game's own finders
    (`world.ships.names_not_had`), and the order goes to the game itself, as typed, by the
    asking door's own road (carried fault 175). While `guess` is None nothing is passed over,
    whatever stood before.
    `actor` is the asker, whose own ship is never passed over for him (`_askers_own`).

    So the game does, itself and once, whatever it does for a name nothing answers to: the
    answer in that order's own words, the line in the log, the order kept among the inputs,
    the player woken by his own order, a seat's or a station's own refusal of an order not
    theirs to give. Nothing is tried aside and copied in, so nothing of it can be left out;
    and the World keeps, with the order, what was passed over when it was given
    (`World.submit`; a station's order in its act), so that a replay gives it so again and
    asks nothing.

    Before this the door answered every guess in one sentence of its own, the lookout's, and
    wrote nothing, while the game answers in each order's own way and logs it: the answer
    told a name not had from a name of no ship for the hail, the boat and `the bearing of`,
    and the log told it for most orders."""
    from freesail.world.ships import names_not_had

    # set for this one order and cleared after it whatever happens inside (`names_not_had`
    # restores what stood before, in a `finally`); and for an order that guesses at nothing it
    # is set to NOTHING, so that an order given from inside another's (a station answering in
    # the same second) is never given under the first one's switch
    with names_not_had(_not_had(world, actor) if guess is not None else None):
        yield


def refused(world: Any, text: str, guess: str, actor: str = "captain") -> Any:
    """The door's own refusal of an order that names a sail by a key (`by_a_key`: two sail
    answer to her words; a key of no sail in a standing order; a sail the deck knows by no name
    in the book): in the shape of the game's refusal, said to the asker alone and written
    nowhere. A guess by a NAME is not refused here: it is given to the game (`as_of_no_ship`)."""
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
