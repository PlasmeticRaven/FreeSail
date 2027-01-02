"""The rules captain's minute of signals, for both bodies (spec M7 §1 to §4; package 71;
`docs/design/Design-Signals.md`): what his people read this minute answered, obeyed when
the sender commands him (`under the orders of`), the private signal challenged to every
strange sail within the flags' range and its reply judged, the stranger recognised by it;
a privateer's false colours by her doctrine, and the true colours before the first shot.

One function a body: `near_minute(captain, p)` for the near body (the player's rules
captain or a promoted ship's), whose lookout has already read the flags into her locker's
log and whose orders go through `Captain.give`; `far_minute(brain, p)` for the far body,
which reads the flying hoists of the sail in sight here (no lookout of her own) and
performs the few orders the signals give on her plan (`signals.far_perform`). Both keep
`recognised` on the captain (a ship's id to what he knows of her: the nation, how he knows
it, whether she is an enemy), which `_is_enemy` reads before the colours.
"""

from __future__ import annotations

from typing import Any

from freesail import units
from freesail.core.events import Severity
from freesail.world import signals as S

__all__ = ["far_minute", "near_minute", "recognise", "verdict_of"]

# The switches for the bisection of what each item moved (the tuning notes, package 71):
# off, no challenge is made and no colours are shifted by doctrine.
CHALLENGES = True
DOCTRINE_COLOURS = True
# Package 88, item 4: the true colours held once shown before an enemy (`_true_colours_held`);
# the law's switch, for the bisection of what it moved.
TRUE_COLOURS_HELD = True

# The states in which a King's captain challenges a stranger (not in action, not struck).
CHALLENGE_STATES = frozenset(
    {
        "on passage",
        "beating",
        "keeping station",
        "investigating a stranger",
        "chasing",
        "evading",
    }
)


# ---------------------------------------------------------------------------
# What a captain knows of a sail
# ---------------------------------------------------------------------------


def recognise(
    cap: Any, sid: str, nation: str | None, how: str, enemy: bool | None, doubt: bool = False
) -> None:
    """What he knows of her: her nation, how he knows it, and whether she is an enemy; None with
    `doubt` for a man of war under his own colours who has not answered the private signal
    (package 136: held in doubt, never an enemy by the signal alone)."""
    rec = getattr(cap, "recognised", None)
    if not isinstance(rec, dict):
        rec = cap.recognised = {}
    known: dict[str, Any] = {
        "nation": nation,
        "how": how,
        "enemy": None if enemy is None else bool(enemy),
    }
    if doubt:
        known["doubt"] = True
    rec[str(sid)] = known


def verdict_of(cap: Any, sid: str) -> dict[str, Any] | None:
    rec = getattr(cap, "recognised", None)
    return rec.get(str(sid)) if isinstance(rec, dict) else None


def _own_nation(cap: Any) -> str:
    vessel = getattr(cap, "vessel", None)
    if vessel is not None:
        return str(vessel.nation)
    return S.own_nation(cap.world)


def _own_id(cap: Any) -> str:
    vessel = getattr(cap, "vessel", None)
    if vessel is not None:
        return str(vessel.id)
    return S.own_id(cap.world)


def _nations(cap: Any) -> Any:
    return getattr(cap.world, "nations", None)


def _locker(cap: Any) -> S.Locker:
    vessel = getattr(cap, "vessel", None)
    if vessel is not None:
        return S.vessel_locker(vessel)
    return S.player_locker(cap.world)


def _books(cap: Any) -> S.Books:
    return S.books_for_nation(_nations(cap), _own_nation(cap))


def _table(cap: Any) -> S.PrivateTable | None:
    vessel = getattr(cap, "vessel", None)
    if vessel is not None:
        return S.vessel_table(cap.world, vessel)
    return S.table_of(cap.world)


def _root_world(cap: Any) -> Any:
    world = cap.world
    return getattr(world, "parent", None) or world


def _body_of(cap: Any, sid: str) -> Any:
    """The body a stranger's id names, for its locker: a vessel of the sea, the player's
    ship among them under `the ship` (package 84, step 7)."""
    return _root_world(cap).vessels.get(sid)


def _light(cap: Any) -> str:
    return S.light_now(_root_world(cap))


# ---------------------------------------------------------------------------
# The near body
# ---------------------------------------------------------------------------


def near_minute(cap: Any, p: Any) -> None:
    """The near body's minute: the locker's log (filled by the lookout), the challenges,
    the verdicts, the colours by doctrine."""
    world = cap.world
    locker = _locker(cap)
    tick = int(world.clock.tick)
    _handle_log(cap, locker, tick, near=True)
    _judge_challenges(cap, locker, p, tick)
    _pipe_down_owed(cap)
    _challenge_strangers(cap, locker, p, tick, near=True)
    _colours_by_doctrine(cap, locker, p, tick, near=True)
    _succession(cap, locker, tick, near=True)
    fog_signals_minute(cap, p, near=True)


# ---------------------------------------------------------------------------
# The far body
# ---------------------------------------------------------------------------


def far_minute(brain: Any, p: Any) -> None:
    """The far body's minute: the flying hoists of the sail in sight read here, then as
    the near body's."""
    world = brain.world
    vessel = brain.vessel
    locker = S.vessel_locker(vessel)
    tick = int(world.clock.tick)
    books = _books(brain)
    light = _light(brain)
    reader_id = str(vessel.id)
    if locker.flying and getattr(vessel, "crew", None) is None:
        locker.tidy(tick, books.flies_s)  # the far body has no lookout to tidy for her
    heard: set[str] = set()
    for s in p.strangers:
        sid = str(s.get("id") or "")
        est = s.get("estimate_m")
        if not sid or est is None:
            continue
        body = _body_of(brain, sid)
        if body is None:
            continue
        other = S.vessel_locker(body) if sid != "the ship" else getattr(body, "signals", None)
        if other is None or not other.flying:
            continue
        hoists = S.flying_to_read(body, other, tick)
        if not hoists:
            continue
        if light == "day" and int(s.get("made_out") or 0) < 1:
            continue
        words = str(s.get("known") or "a sail").split(",")[0]
        words = f"the {words.removeprefix('a ').removeprefix('an ')}"
        seen = S.read_flying(
            locker,
            books,
            sid,
            words,
            hoists,
            float(est),
            light,
            sid == getattr(brain, "_stranger", None),
            tick,
            reader_id,
        )
        S.note_seen(locker, seen, tick)
        heard.add(sid)
        for item in seen:
            if item.read and item.kind != "signal.answered":
                _story(vessel, tick, item.text.rstrip("."))
    if light == "fog":
        _hear_fog_guns(brain, locker, books, tick, heard)
    if light == "night":
        _see_lights(brain, locker, books, tick, heard)
    _handle_log(brain, locker, tick, near=False)
    _judge_challenges(brain, locker, p, tick)
    _challenge_strangers(brain, locker, p, tick, near=False)
    _colours_by_doctrine(brain, locker, p, tick, near=False)
    _succession(brain, locker, tick, near=False)
    fog_signals_minute(brain, p, near=False)


def _see_lights(brain: Any, locker: S.Locker, books: S.Books, tick: int, heard: set) -> None:
    """By night the far body reads the signal of a ship whose lights she sees beyond a hull's loom,
    as the near body's lookout does (carried faults 559 and 589): as far as a light carries
    (`ships.light_seen`). Before it a consort sailed by her plan was deaf beyond a mile, and stood
    on while the others hove to. The ship she is under the orders of is known by her title."""
    from freesail.world.geo import bearing_and_distance
    from freesail.world.ships import light_seen

    vessel, root = brain.vessel, _root_world(brain)
    conditions = getattr(root, "conditions", None)
    vis_nm = float(conditions.visibility_nm) if conditions is not None else None
    orders_of = str(getattr(vessel, "under_orders_of", "") or "")
    for o in root.vessels.vessels:
        sid, other = str(o.id), getattr(o, "signals", None)
        if o is vessel or o.done or sid in heard or other is None or not other.flying:
            continue
        hoists = S.flying_to_read(o, other, tick)
        _, distance = bearing_and_distance(vessel.position, o.position)
        if not hoists or not light_seen(o, distance / units.NAUTICAL_MILE, vis_nm, root.vessels):
            continue
        words = "the commodore" if sid == orders_of else "a light"
        seen = S.read_flying(
            locker, books, sid, words, hoists, float(distance), "night", False, tick, str(vessel.id)
        )
        S.note_seen(locker, seen, tick)
        for item in seen:
            if item.read and item.kind != "signal.answered":
                _story(vessel, tick, item.text.rstrip("."))


def _hear_fog_guns(brain: Any, locker: S.Locker, books: S.Books, tick: int, heard: set) -> None:
    """In a fog the far body hears the fog book's gun from a ship she cannot see, within
    `GUN_HEARD_NM` (the near body's lookout gives her the same as a sound sighting): the
    ship she is under the orders of by her title, any other as a ship unseen."""
    from freesail.world.geo import bearing_and_distance

    vessel = brain.vessel
    root = _root_world(brain)
    others = [o for o in root.vessels.vessels if o is not vessel and not o.done]
    orders_of = str(getattr(vessel, "under_orders_of", "") or "")
    for o in others:
        sid = str(o.id)
        if sid in heard:
            continue
        other = getattr(o, "signals", None)
        if other is None or not other.flying:
            continue
        hoists = [h for h in S.flying_to_read(o, other, tick) if h.book == "fog"]
        if not hoists:
            continue
        _, distance = bearing_and_distance(vessel.position, o.position)
        if distance / units.NAUTICAL_MILE > S.GUN_HEARD_NM:
            continue
        words = (
            "the commodore unseen in the fog" if sid == orders_of else "a ship unseen in the fog"
        )
        seen = S.read_flying(
            locker, books, sid, words, hoists, float(distance), "fog", False, tick, str(vessel.id)
        )
        S.note_seen(locker, seen, tick)
        for item in seen:
            if item.read:
                _story(vessel, tick, item.text.rstrip("."))


def _story(vessel: Any, tick: int, words: str) -> None:
    story = list(getattr(vessel, "story", ()) or ())
    story.append((tick, words))
    vessel.story = tuple(story[-30:])


# ---------------------------------------------------------------------------
# The log handled: answers, obedience, the private signal
# ---------------------------------------------------------------------------


# What her people read he answers and obeys in the minute it was read. One newly made her captain
# first looks after five (`captains.JUDGE_FIRST_S`), and loses nothing by it: older than that and a
# minute more, and hauled down, it was another's to answer (carried fault 442).
LONG_PAST_S = 360


def signalled_since(cap: Any, tick: int, since: int) -> bool:
    """Whether a signal has been read aboard her since, that is hers to obey and is flying."""
    own = _own_id(cap)
    return any(
        h is not None
        and entry.get("kind") == "signal.read"
        and int(entry.get("tick", 0)) > since
        and h.does
        and h.flying(tick)
        and (h.to == own or h.to is None and S.commanded_by(_body_or_world(cap), h.by))
        for entry in _locker(cap).log
        for h in (entry.get("hoist"),)
    )


def _handle_log(cap: Any, locker: S.Locker, tick: int, near: bool) -> None:
    """The signals read aboard her since he last looked, each handled once. While a model has her
    captain's station nobody looks here, and they wait: he who stands in for a captain paused,
    silent or away aboard another ship looks first at them all. He takes up those still flying and
    lets the rest be; he obeyed every one, hours old, in one second."""
    own = _own_id(cap)
    books = _books(cap)
    for entry in locker.log:
        if entry.get("handled"):
            continue
        entry["handled"] = True
        kind = str(entry.get("kind") or "")
        h = entry.get("hoist")
        sender = str(entry.get("by") or "")
        if h is None or not sender or sender == own:
            continue
        if kind == "signal.answered":
            for mine in locker.flying:
                if mine.by == own and mine.book not in ("answer", "reply") and mine.down is None:
                    mine.answered_by.add(sender)
            continue
        if tick - int(entry.get("tick", tick)) > LONG_PAST_S and not h.flying(tick):
            continue  # made to whoever had her then, and long hauled down
        if kind == "signal.private":
            _answer_challenge(cap, locker, h, sender, tick, near)
            continue
        if kind == "signal.private_reply":
            continue  # judged with the challenges below
        if kind != "signal.read":
            continue  # seen and not read: nothing to answer with
        if h.to not in (None, own):
            continue  # made to another by her pennants: hers to answer and to obey, and no other's
        # a signal of the book read: answered with the pendant, and obeyed when he commands us
        if h.key not in locker.answered:
            _answer(cap, locker, books, sender, tick, near)  # the order marks it answered
            locker.answered.add(h.key)
        if h.to == own or S.commanded_by(_body_or_world(cap), sender):
            if h.in_succession:
                locker.challenges.setdefault("__succession__", {})
                pending = locker.challenges["__succession__"]
                pending[h.key] = {"hoist": h, "sender": sender, "tick": tick}
            else:
                _obey(cap, locker, h, sender, tick, near)


def _body_or_world(cap: Any) -> Any:
    vessel = getattr(cap, "vessel", None)
    return vessel if vessel is not None else cap.world


def _answer(cap: Any, locker: S.Locker, books: S.Books, sender: str, tick: int, near: bool) -> None:
    if near:
        try:
            cap.give("answer the signal", why="the signal read")
        except Exception:  # noqa: BLE001 - refused in words (no hands): no pendant
            pass
        return
    S.make_answer(locker, books, _own_id(cap), tick, sender, light=S.light_now(_root_world(cap)))


def _obey(cap: Any, locker: S.Locker, h: S.Hoist, sender: str, tick: int, near: bool) -> None:
    """A commanded captain performs the hoist's `does`."""
    does = h.does or {}
    locker.obeyed[h.key] = tick
    by = _sender_words(cap, sender)  # her people's words for the ship signalling, not her id
    why = f"the signal from {by}: {h.meaning}"
    if does.get("release"):
        vessel = getattr(cap, "vessel", None)
        if vessel is not None:
            vessel.under_orders_of = ""
        else:
            cap.world.under_orders_of = ""
        _say(cap, tick, f"Released from {by}'s orders by signal: she proceeds on her own.")
        return
    if does.get("closer"):
        cap._business["closer"] = True
        _say(cap, tick, "Engage the enemy more closely: the range halved by signal.")
        return
    state = does.get("state")
    if state:
        near_s = None
        in_sight = False
        if state in ("chasing", "investigating a stranger"):
            p = _perceive(cap)
            in_sight = bool(getattr(p, "strangers", None))
            near_s = cap._nearest_stranger(p) if hasattr(cap, "_nearest_stranger") else None
            if near_s is not None:
                cap._stranger = near_s.get("id")
        if getattr(cap, "state", None) == state or state not in (
            "chasing",
            "investigating a stranger",
            "on passage",
            "engaging",
        ):
            return
        # a state that holds a mark is entered only with one for it (the lead's readings of
        # cda12ec9, (F5)): the sail nearest for a chase or a look, an enemy within the breaking-
        # off distance by her own judgement for the action (`_enemy_within`, the one answer's
        # `MARK` on the far body); with none she holds on as she was, and says so, where she went
        # engaging nobody, lay to ten minutes and rejoined (or chased nobody and left the sea).
        # Her words say what she found (the lead's last list of 2026-11-14, item 6): "no sail in
        # sight" only with none in sight, "no stranger in sight" where every sail in sight is
        # spoken or given up; "no enemy within reach to engage", for an enemy within reach who is
        # no mark (struck, a prize) is within reach still
        meaning = h.meaning.lower()
        if state in ("chasing", "investigating a stranger") and near_s is None:
            nobody = "no stranger in sight" if in_sight else "no sail in sight"
            _say(cap, tick, f"By {by}'s signal: {meaning}; {nobody}, {AS_SHE_WAS}.")
            return
        if state == "engaging" and _no_enemy_within_reach(cap):
            words = f"By {by}'s signal: {meaning}; no enemy within reach to engage, {AS_SHE_WAS}."
            _say(cap, tick, words)
            return
        try:
            cap._enter(state)
        except Exception:  # noqa: BLE001
            return
        _say(cap, tick, f"By {by}'s signal: {meaning}.")
        return
    order = S.order_of(h)
    if not order:
        return
    if near:
        try:
            cap.give(order, why=why)
        except Exception:  # noqa: BLE001 - refused in words: logged by the order
            pass
        return
    vessel = cap.vessel
    done = S.far_perform(_root_world(cap), vessel, order)
    if done:
        _story(vessel, tick, f"by {by}'s signal ({h.meaning.lower()}): {done}")


AS_SHE_WAS = "she holds on as she was"


def _sender_words(cap: Any, sender: str) -> str:
    """The ship whose signal she obeys, by her name as her people say it ("the Amethyst"),
    where the lines of `_obey` said her id ("By ship-1's signal": found with the lead's readings
    of cda12ec9, (F5), a crewed captain's `captain.signal` line being served); the player's ship
    "the ship" as before (her id is her people's word for her); "the commander" for a ship the
    sea no longer has."""
    from freesail.world.ships import PLAYER_ID

    if sender == PLAYER_ID:
        return PLAYER_ID
    root = _root_world(cap)
    sea = getattr(root, "vessels", None)
    v = sea.get(sender) if sea is not None and hasattr(sea, "get") else None
    name = str(getattr(v, "name", "") or "") if v is not None else ""
    if not name:
        return "the commander"
    return name if name.lower().startswith("the ") else f"the {name}"


def _no_enemy_within_reach(cap: Any) -> bool:
    """Whether no enemy is within her breaking-off distance by her own judgement (the action's
    reach: the `enemy out of range` stimulus's), so that the signal to engage has nobody for her
    to engage (the lead's readings of cda12ec9, (F5))."""
    finder = getattr(cap, "_enemy_within", None)
    if finder is None:
        return False
    d = getattr(cap, "doctrine", None)
    reach = float(d.threshold("break_off_nm", 2.0)) if d is not None else 2.0
    return finder(_perceive(cap), reach) is None


def _perceive(cap: Any) -> Any:
    from freesail.world.brains import perceive_vessel
    from freesail.world.captains import Perception

    vessel = getattr(cap, "vessel", None)
    if vessel is not None:
        return perceive_vessel(cap.world, vessel, cap)
    return Perception.read(cap.world)


def _say(cap: Any, tick: int, text: str) -> None:
    """What a captain says of a signal: in his ship's log; and of a far body, in her story, one
    asleep among them. She has a crew, and it is her far brain that reads for her till she wakes,
    who has no name to say it by: taken for one awake, she stopped the clock at the first signal
    she was made (carried fault 437)."""
    vessel = getattr(cap, "vessel", None)
    if vessel is not None and getattr(getattr(vessel, "crew", None), "shape", "far") == "far":
        _story(vessel, tick, text)
        return
    from freesail.world.captains import actor_for

    cap.world.record(
        Severity.NOTABLE,
        "captain.signal",
        f"{cap.name}: {text}",
        actor=actor_for(getattr(cap, "state", None) or "on passage"),
    )


def _succession(cap: Any, locker: S.Locker, tick: int, near: bool) -> None:
    """The signals to be performed in succession: each when the ship before her has."""
    pending = locker.challenges.get("__succession__")
    if not pending:
        return
    root = _root_world(cap)
    own = _own_id(cap)
    sets = getattr(root, "squadrons", None)
    in_a_set = sets is not None and sets.of(own) is not None
    for key, item in list(pending.items()):
        h = item["hoist"]
        rank, prev = S.succession_rank(list(root.vessels.vessels), own, str(item["sender"]), sets)
        if in_a_set and prev is not None:
            # package 72 (spec M7 §21): in succession by the wake. When the ship ahead has
            # performed it, note how far astern of her we were (the far body by the truth's
            # distance, the near by the lookout's estimate of her), and perform it when our
            # own run since reaches that: her wake. A ship under orders outside any set
            # keeps 71's three minutes (`predecessor_done`), having no order of sailing.
            t_prev = S.vessel_locker(prev).obeyed.get(key)
            if t_prev is None:
                continue
            if item.get("wake_start") is None:
                item["wake_start"] = tick
                item["astern_m"] = _astern_of(cap, prev)
                item["run_m"] = 0.0
                item["last"] = tick
            else:
                item["run_m"] = float(item.get("run_m", 0.0)) + _own_speed_ms(cap) * float(
                    tick - int(item.get("last", tick))
                )
                item["last"] = tick
            if float(item["run_m"]) >= float(item["astern_m"]):
                del pending[key]
                _obey(cap, locker, h, str(item["sender"]), tick, near)
            continue
        if S.predecessor_done(prev, key, tick):
            del pending[key]
            _obey(cap, locker, h, str(item["sender"]), tick, near)


def _astern_of(cap: Any, prev: Any) -> float:
    """How far astern of the ship ahead this one is when she goes about: the near body by
    the lookout's estimate of her, the far body by the truth."""
    from freesail.world.geo import bearing_and_distance

    vessel = getattr(cap, "vessel", None)
    crew = getattr(vessel, "crew", None) if vessel is not None else None
    if vessel is None or (crew is not None and getattr(crew, "shape", "") == "full"):
        try:
            p = _perceive(cap)
            for s in p.strangers:
                if str(s.get("id") or "") == str(prev.id) and s.get("estimate_m") is not None:
                    return float(s["estimate_m"])
        except Exception:  # noqa: BLE001
            pass
        here = getattr(cap.world, "position", None)
        if here is not None:
            return float(bearing_and_distance(here, prev.position)[1])
        return 0.0
    return float(bearing_and_distance(vessel.position, prev.position)[1])


def _own_speed_ms(cap: Any) -> float:
    vessel = getattr(cap, "vessel", None)
    crew = getattr(vessel, "crew", None) if vessel is not None else None
    if vessel is None or (crew is not None and getattr(crew, "shape", "") == "full"):
        view = getattr(cap.world, "readings", None)
        speed = view.value("speed") if view is not None else None
        return float(speed) if speed is not None else 0.0
    return units.knots_to_ms(float(getattr(vessel, "speed_kn", 0.0) or 0.0))


# ---------------------------------------------------------------------------
# The private signal
# ---------------------------------------------------------------------------


def _answer_challenge(
    cap: Any, locker: S.Locker, h: S.Hoist, sender: str, tick: int, near: bool
) -> None:
    """A private signal made to us (or to all within sight): answered from the table when
    we hold one; a privateer whose doctrine bluffs hoists a wrong reply; a merchant shows
    nothing."""
    own = _own_id(cap)
    if h.key in locker.answered:
        return
    locker.answered.add(h.key)
    table = _table(cap)
    books = _books(cap)
    light = _light(cap)
    form = str(getattr(h, "form_nation", "") or "")
    if table is not None and form and form != _own_nation(cap):
        return  # package 76: a challenge in another nation's form, which her table answers not
    if table is not None:
        if near:
            try:
                cap.give("answer the private signal", why="the challenge made to us")
            except Exception:  # noqa: BLE001
                pass
            return
        S.make_private(locker, books, table, light, own, tick, reply=True, to=sender)
        return
    d = getattr(cap, "doctrine", None)
    bluff = bool(d.threshold("bluff_private_signal", False)) if d is not None else False
    if not bluff:
        return
    root = _root_world(cap)
    now = root.clock.ship_time
    wrong = S.wrong_reply(books, _own_nation(cap), now.year, now.month, S.root_seed(root), light)
    if near:
        # the near body's bluff is a hoist by the same hands, with the wrong words
        from freesail.orders.signals import _start_hoist

        hoist = S.make_private(
            locker,
            books,
            S.PrivateTable(_own_nation(cap), now.year, now.month, "", wrong, "", wrong),
            light,
            own,
            tick,
            reply=True,
            to=sender,
        )
        try:
            _start_hoist(cap.world, locker, hoist, 1, "a reply to the private signal, a guess")
        except Exception:  # noqa: BLE001
            pass
        _say(cap, tick, "The private signal answered with a guess: a flag we hope will pass.")
        return
    S.make_private(
        locker,
        books,
        S.PrivateTable(_own_nation(cap), now.year, now.month, "", wrong, "", wrong),
        light,
        own,
        tick,
        reply=True,
        to=sender,
    )
    _story(cap.vessel, tick, "answered the private signal with a guess")


def _challenge_strangers(cap: Any, locker: S.Locker, p: Any, tick: int, near: bool) -> None:
    """A King's captain makes the private signal to every strange sail within the flags'
    range by day and the lights' by night, once each; not in fog, not in action."""
    table = _table(cap)
    if not CHALLENGES or table is None or getattr(cap, "state", None) not in CHALLENGE_STATES:
        return
    light = _light(cap)
    if light == "fog":
        return
    books = _books(cap)
    reach_m = (
        books.read_nm * books.glass_factor if light == "day" else S.LIGHT_SEEN_NM
    ) * units.NAUTICAL_MILE
    own = _own_id(cap)
    for s in p.strangers:
        sid = str(s.get("id") or "")
        est = s.get("estimate_m")
        if not sid or est is None or float(est) > reach_m or sid == own:
            continue
        if sid in locker.challenges or s.get("spoken") or cap._spoken(s):
            continue
        body = _body_of(cap, sid)
        if _one_company(cap, own, sid, body):
            continue  # package 136: a ship of his own company is no stranger to challenge
        prize_of_ours = getattr(cap, "_prize_of_ours", None)
        if callable(prize_of_ours) and prize_of_ours(sid):
            continue  # package 136: a prize of his own nation's, her prize crew his side's
        if light == "day" and int(s.get("made_out") or 0) < 2:
            continue  # her colours not yet to be made out: her flags are no nearer
        if verdict_of(cap, sid) is not None:
            continue
        locker.challenges[sid] = {"tick": tick, "verdict": None}
        if near:
            # his order names no ship: the deck has not had her name, and the log has every order
            # as it is given (package 135). Which stranger he means goes by hand
            locker.in_hand = sid
            try:
                cap.give("show the private signal", why="a strange sail within signal distance")
            except Exception:  # noqa: BLE001
                locker.challenges.pop(sid, None)
            finally:
                locker.in_hand = ""
            return  # one challenge a minute: the halyards are one set
        S.make_private(locker, books, table, light, own, tick, reply=False, to=sid)
        _story(
            cap.vessel,
            tick,
            f"made the private signal to {str(s.get('known') or 'a sail').split(',')[0]}",
        )
        return


def _judge_challenges(cap: Any, locker: S.Locker, p: Any, tick: int) -> None:
    """Each challenge awaiting its answer: the reply hoist flying from that ship judged
    against the table, or none after the wait; the stranger recognised by the verdict.

    Package 136 (the owner's notes of 10 December, note 13; the lead's rule of that day): a man
    of war under his own colours who makes no answer is held in doubt, never an enemy by the
    signal alone, and he clears for action and hails her (`_hail_in_doubt`); a challenge
    answered wrong, or a doubt the hail did not settle, stays open (`_watch_open`), and a right
    reply or a right answer to the hail seen later clears her, so long as neither ship has fired
    on the other; a hail answered rightly before the signal's clock runs out closes the
    challenge, and the later verdict never writes over it."""
    table = _table(cap)
    forms = any(c.get("nation") for c in locker.challenges.values() if isinstance(c, dict))
    if table is None and not forms:
        return
    books = _books(cap)
    light = _light(cap)
    nations = _nations(cap)
    own_nation = _own_nation(cap)
    held = S.held_tables(cap.world) if forms and getattr(cap, "vessel", None) is None else {}
    for sid, c in list(locker.challenges.items()):
        if sid == "__succession__" or not isinstance(c, dict):
            continue
        if c.get("verdict") == "right" or c.get("closed"):
            continue
        body = _body_of(cap, sid)
        if body is None:
            continue
        form = str(c.get("nation") or "")
        judged_by = held.get(form, table) if form else table
        if judged_by is None:
            continue
        if c.get("verdict"):
            _watch_open(cap, locker, p, c, sid, body, judged_by, light, tick)
            continue
        if _hailed_right(cap, sid):
            # answered our hail rightly while the signal's clock ran (the lead's item 3)
            c.update({"verdict": "right", "judged": tick, "by_hail": True})
            _record(
                cap,
                tick,
                "signal.private_judged",
                f"{_cap(_who(p, sid))} has answered our hail rightly: one of ours; the private "
                "signal is not waited for.",
                {"id": sid, "verdict": "right", "enemy": False, "by_hail": True},
            )
            continue
        mine = next((h for h in reversed(locker.made) if h.book == "private" and h.to == sid), None)
        if mine is not None:
            if mine.breaks_out >= S.NOT_YET:
                continue  # the challenge not yet run up (the hands at other work)
            c["tick"] = max(
                int(c["tick"]), int(mine.breaks_out)
            )  # the wait from the flags' breaking out
        reply = _reply_flying(body, int(c["tick"]), tick, _own_id(cap), judged_by, light)
        # package 76 (item 8): a challenge in another nation's form is judged against the
        # table of that form; a succession waits three minutes a hoist, then the next
        wait = SUCCESSION_WAIT_S if "queue" in c else books.answer_wait_s
        verdict = S.judge_private(locker, judged_by, light, sid, reply, tick, wait)
        if verdict is None:
            continue
        if verdict == "none" and c.get("queue"):
            _next_in_succession(cap, locker, c, sid, light, tick, held)
            continue
        shown = body.nation_shown if hasattr(body, "nation_shown") else None
        enemy = None
        doubt = False
        made = list(c.get("made") or [])
        signals_words = _succession_words(nations, made) if len(made) > 1 else ""
        if verdict == "right" and form and form != own_nation:
            # answered rightly in another nation's form: a ship of that nation
            at_war = nations is not None and nations.at_war(form, own_nation)
            enemy = bool(at_war)
            recognise(cap, sid, form, f"the {_adjective(nations, form)} private signal", enemy)
        elif verdict == "right":
            enemy = False
            recognise(cap, sid, own_nation, "the private signal", False)
            ids = getattr(cap, "spoken_ids", None)
            if isinstance(ids, set):
                ids.add(sid)
        else:
            known_words = str(
                next((s.get("known") for s in p.strangers if s.get("id") == sid), "") or ""
            )
            warlike = _man_of_war_words(known_words)
            if verdict == "wrong":
                enemy = True  # a reply, and the wrong one: she tried to pass for one of ours
            elif shown == own_nation or shown is None:
                # our own colours, or none, and no answer: a man of war held in doubt (package
                # 136: never an enemy by the signal alone; he clears for action and hails her,
                # and a ship flying nothing false is answered from her deck, the lead's word of
                # 11 December, 14:28, item 6); a trader's rig never had the table and is a
                # stranger to be spoken
                doubt = bool(warlike)
                enemy = None
            elif nations is not None and nations.at_war(shown, own_nation):
                enemy = True
            else:
                enemy = None  # a neutral's colours: a stranger still, to be spoken
            if enemy is not None:
                how = "answered wrong" if verdict == "wrong" else "unanswered"
                recognise(cap, sid, shown, f"the private signal {how}", enemy)
            elif doubt:
                recognise(cap, sid, shown, "the private signal unanswered", None, doubt=True)
                c["doubt"] = tick
        who = _who(p, sid)
        head = f"{_cap(who)} "
        if verdict == "right" and form and form != own_nation:
            adj = _adjective(nations, form)
            text = (
                head
                + f"answers the {adj} private signal rightly: a {adj} ship"
                + (", an enemy." if enemy else ".")
            )
        elif verdict == "right":
            text = head + "answers the private signal rightly: one of ours."
        elif verdict == "wrong":
            text = (
                head + "answers the private signal wrong: a stranger under false colours, an enemy."
            )
        elif doubt:
            under = "under our colours" if shown is not None else "showing no colours"
            text = head + (
                f"makes no answer to the private signal: a man of war {under}, held in doubt "
                "until she answers it or our hail."
            )
        elif enemy:
            text = head + "makes no answer to the private signal: an enemy."
        elif shown == own_nation:
            text = head + (
                "makes no answer to the private signal: a merchantman, who has none; a stranger to "
                "be spoken."
            )
        else:
            text = head + "makes no answer to the private signal: a stranger, to be spoken."
        if signals_words:
            # 'the private signals, British, Spanish and Portuguese in succession, none answered'
            text = text.replace(
                "the private signal", f"the private signals, {signals_words} in succession", 1
            )
        elif form and form != own_nation and verdict != "right":
            text = text.replace(
                "the private signal", f"the {_adjective(nations, form)} private signal", 1
            )
        data: dict[str, Any] = {"id": sid, "verdict": verdict, "enemy": enemy}
        if doubt:
            data["doubt"] = True
        _record(cap, tick, "signal.private_judged", text, data)
        if doubt:
            _wary(cap, c, sid)


# The words of a hail of doubt (package 136, line 8): the standard question.
DOUBT_HAIL_WORDS = "What ship is that?"
# The wait for the answer to the hail of doubt, as for the private signal's reply (the book's
# `answer_wait_s`, five minutes; the lead's rule of 10 December 2026, line 8)
HAIL_WAIT_S = 300


def _who(p: Any, sid: str) -> str:
    """The stranger as his people name her: 'the razee'."""
    who = str(
        next((s.get("known") for s in p.strangers if s.get("id") == sid), "") or "the stranger"
    ).split(",")[0]
    if who.startswith("the "):
        return who
    return f"the {who.removeprefix('a ').removeprefix('an ')}"


def _reply_flying(
    body: Any,
    since: int,
    tick: int,
    own: str = "",
    table: S.PrivateTable | None = None,
    light: str = "",
) -> S.Hoist | None:
    """A reply to the private signal flying from her, broken out at or after `since`: a reply
    made to us (`own`), or to nobody, as it is, right or wrong; one made to another ship only
    when it is right by our table, for a flag flies for every ship in sight (package 136: the
    Lynx read the razee's right reply, made to the Robin, and judged her silent), but her
    answer to another's challenge is no answer to ours (the lead's item 4 of 11 December, 14:28:
    a Danish merchant brig that answered another ship's challenge was made an enemy by it)."""
    other = getattr(body, "signals", None)
    if other is None:
        return None
    for h in other.flying_now(tick):
        if h.book != "reply" or h.breaks_out < since:
            continue
        if h.to is None or not own or str(h.to) == str(own):
            return h
        if table is not None and _reply_right(table, light, h):
            return h
    return None


def _reply_right(table: S.PrivateTable, light: str, reply: S.Hoist) -> bool:
    return S._norm_words(reply.shown) == S._norm_words(table.reply(light))


def _hailed_right(cap: Any, sid: str) -> bool:
    """Whether she has answered his hail as one of his own side (`hail._read_answer`, a rules
    captain's exchange, or a station's or the player's `say to her`)."""
    known = verdict_of(cap, sid) or {}
    return known.get("how") == "the hail" and known.get("enemy") is False


def _shot_between(cap: Any, sid: str) -> bool:
    """Whether either ship has fired on the other (the one record; the lead's item 4: the
    clearing holds until a shot is fired by either)."""
    from freesail.world import relations as R

    own = _own_id(cap)
    root = _root_world(cap)
    return R.has_fired(root, sid, own) or R.has_fired(root, own, sid)


def _watch_open(
    cap: Any,
    locker: S.Locker,
    p: Any,
    c: dict[str, Any],
    sid: str,
    body: Any,
    table: S.PrivateTable,
    light: str,
    tick: int,
) -> None:
    """A challenge answered wrong or not at all, kept open (package 136, line 3): a right reply
    flying from her now, or a right answer to his hail, clears her (one of ours) so long as
    neither ship has fired on the other; a man of war still in doubt is hailed within hail
    (`_hail_in_doubt`). After a shot the challenge is closed: what the shot made her stands."""
    if _shot_between(cap, sid):
        c["closed"] = True
        return
    reply = _reply_flying(body, int(c["tick"]), tick, _own_id(cap), table, light)
    right = reply is not None and _reply_right(table, light, reply)
    by_hail = not right and _hailed_right(cap, sid)
    if right or by_hail:
        c.update({"verdict": "right", "judged": tick, "late": True})
        if right:
            recognise(cap, sid, _own_nation(cap), "the private signal", False)
        ids = getattr(cap, "spoken_ids", None)
        if isinstance(ids, set):
            ids.add(sid)
        who = _cap(_who(p, sid))
        text = (
            f"{who} answers the private signal rightly, late: one of ours."
            if right
            else f"{who} has answered our hail rightly: one of ours."
        )
        data: dict[str, Any] = {"id": sid, "verdict": "right", "enemy": False, "late": True}
        if by_hail:
            data["by_hail"] = True
        _record(cap, tick, "signal.private_judged", text, data)
        _stand_easy(cap, c)
        return
    known = verdict_of(cap, sid) or {}
    if known.get("how") == "the hail" and known.get("enemy") and c.get("hailed") is not None:
        # her answer to the hail of doubt names an enemy's nation: an enemy by her own word
        c.update({"closed": True, "hail_answered": tick})
        adj = _adjective(_nations(cap), str(known.get("nation") or ""))
        _record(
            cap,
            tick,
            "signal.private_judged",
            f"{_cap(_who(p, sid))} answers our hail as a {adj} ship: an enemy.",
            {"id": sid, "verdict": "none", "enemy": True, "hail": "answered"},
        )
        return
    if known.get("doubt"):
        _hail_in_doubt(cap, p, c, sid, body, tick)


def _wary(cap: Any, c: dict[str, Any], sid: str) -> None:
    """A man of war in doubt (package 136, line 7): her captain beats to quarters (the near
    body; the far body has no quarters to beat to) and investigates her, which closes a stranger
    to hail; his colours stay flying."""
    world = cap.world
    ship = getattr(world, "ship", None)
    quarters = (getattr(ship, "extra", None) or {}).get("quarters") if ship is not None else None
    if quarters is None:
        return  # the far body
    if getattr(quarters, "at_quarters", False):
        return
    try:
        cap.give("beat to quarters", why="a man of war under our colours in doubt")
        c["quarters"] = True
    except Exception:  # noqa: BLE001 - the hands at work the drum cannot take: he waits
        pass


# The captain's business key of a pipe-down owed to a doubt cleared (`_stand_easy`).
PIPE_DOWN_OWED = "doubt_pipe_down"


def _stand_easy(cap: Any, c: dict[str, Any]) -> None:
    """The doubt cleared: the hands he beat to quarters for it piped down, unless he is in
    action (`engaging`) by then; owed, and given at his next minute that will take it, where the
    hands are at work the pipe cannot take them from (a wear in hand)."""
    if not c.pop("quarters", False):
        return
    business = getattr(cap, "_business", None)
    if isinstance(business, dict):
        business[PIPE_DOWN_OWED] = True
    _pipe_down_owed(cap)


def _pipe_down_owed(cap: Any) -> None:
    business = getattr(cap, "_business", None)
    if not isinstance(business, dict) or not business.get(PIPE_DOWN_OWED):
        return
    quarters = (getattr(getattr(cap.world, "ship", None), "extra", None) or {}).get("quarters")
    if getattr(cap, "state", None) == "engaging" or quarters is None:
        business.pop(PIPE_DOWN_OWED, None)
        return
    if not getattr(quarters, "at_quarters", False):
        business.pop(PIPE_DOWN_OWED, None)
        return
    from freesail.orders.crew import all_hands_work

    if all_hands_work(cap.world.ship):
        return  # the hands about ship: the pipe waits for her to come round
    result = None
    try:
        result = cap.give("pipe down", why="she is one of ours")
    except Exception:  # noqa: BLE001 - refused: owed still
        return
    if getattr(result, "kind", "") != "order.rejected":
        business.pop(PIPE_DOWN_OWED, None)


def _answers_by_table(body: Any) -> bool:
    """Whether the table answers her hail (a rules captain's ship, near or far), rather than a
    station seated at her captain's or the player at her helm, by the marks the harness writes on
    her captain (`seated`, `station_paused`; the lead's word of 10 December: the world reads the
    marks, and imports nothing of the agents' for this): her captain's seat held and not paused,
    or the player's ship with no rules captain commanding her, is not the table. The rule is
    `hail.model_holds_her`'s, which every hail reads."""
    from freesail.world.hail import model_holds_her

    crew = getattr(body, "crew", None)
    return crew is None or not model_holds_her(crew)


def _her_captain(body: Any) -> Any:
    """The rules-based captain of her hull, where she has one: the seat that commands her is
    his station (the harness writes `seated`, `station_paused` and `station_turn_from` on him)."""
    crew = getattr(body, "crew", None)
    return getattr(crew, "captain", None) if crew is not None else None


def _held_turn_had(body: Any, hailed: int) -> bool:
    """Whether the ship's answer to a hail made at `hailed` can be judged missing (the lead's
    word on the hail's five minutes, 10 December 2026): a station at her captain's seat has had
    its turn, a reply to a sample opened at or after the hail (`station_turn_from`, written by
    the harness at each reply of the captain's station, and so had again by a replay of the
    stations' recorded acts); a seat paused counts as having had it; with no seat (the player at
    the console) the game's clock is the player's own, and it has. A door that never answers
    never has its turn: she stays in doubt and nobody fires (no cap is built)."""
    cap = _her_captain(body)
    if cap is None or not getattr(cap, "seated", False):
        return True
    if getattr(cap, "station_paused", False):
        return True
    return int(getattr(cap, "station_turn_from", -1)) >= int(hailed)


def _hail_in_doubt(cap: Any, p: Any, c: dict[str, Any], sid: str, body: Any, tick: int) -> None:
    """The hail settles a doubt (package 136, line 8; the lead's items 5 and 7). Within hail he
    hails her ('What ship is that?'): an answer in his own side's words clears her
    (`_watch_open` reads it next minute); none within `HAIL_WAIT_S` makes her an enemy, "makes no
    answer to the hail either". A ship the table answers answers at once; a ship whose answer is
    the player's or a station's hears the hail (urgent, so a held station wakes), and the five
    minutes do not run out before her captain's station has had its turn (`_held_turn_had`); a
    station released or paused before it, the table answers for her then."""
    from freesail.world.ships import HAIL_NM

    item = next((s for s in p.strangers if s.get("id") == sid), None)
    hailed = c.get("hailed")
    if hailed is None:
        est = item.get("estimate_m") if item is not None else None
        if est is None or float(est) > HAIL_NM * units.NAUTICAL_MILE:
            return
        c["hailed"] = tick
        if getattr(cap, "vessel", None) is not None and getattr(cap.vessel, "crew", None) is None:
            answered = _hail_far(cap, sid, body, tick)
        else:
            answered = _hail_near(cap, body, tick)
        c["hail_held"] = not answered  # her answer left for her captain's station or the player
        return
    her = _her_captain(body)
    if c.get("hail_held") and her is not None:
        seated = bool(getattr(her, "seated", False))
        # released: no seat now, and her rules-based captain commands her again (where she has
        # none, the console's: the player's own, on the game's clock)
        released = not seated and bool(getattr(her, "commands", False))
        paused = seated and bool(getattr(her, "station_paused", False))
        if released or paused:
            # her captain's station released or paused before its turn: her book answers
            c["hail_held"] = False
            _table_answers(cap, sid, body, tick)
            return
    if tick - int(hailed) < HAIL_WAIT_S:
        return
    if c.get("hail_held") and not _held_turn_had(body, int(hailed)):
        return  # her captain's station has not yet had its turn since the hail
    shown = body.nation_shown if hasattr(body, "nation_shown") else None
    recognise(cap, sid, shown, "the hail unanswered", True)
    c["hail_unanswered"] = tick
    _record(
        cap,
        tick,
        "signal.private_judged",
        f"{_cap(_who(p, sid))} makes no answer to the hail either: an enemy.",
        {"id": sid, "verdict": "none", "enemy": True, "hail": "unanswered"},
    )


def _table_answers(cap: Any, sid: str, body: Any, tick: int) -> None:
    """Her book's answer to a hail of doubt left for a station that was released or paused
    before its turn (the lead's word on the hail's five minutes): by table, read for her nation
    as any answer is; none under colours not her own (`hail.under_false_colours`)."""
    from freesail.world import hail as H

    said = DOUBT_HAIL_WORDS
    other = getattr(body, "crew", None)
    near = not (getattr(cap, "vessel", None) is not None and cap.vessel.crew is None)
    hailer_world = cap.world if near else _root_world(cap)
    if H.under_false_colours(body, other):
        return  # her book makes no answer under colours not her own: the five minutes run
    answer = H.answer_by_table(hailer_world, body, said, other_world=other)
    if other is not None:
        other.record(
            Severity.NOTABLE,
            "hail.answered",
            f"Answered the hail by her book: '{answer}'.",
            data={"id": _own_id(cap), "words": said, "answer": answer, "own": True},
        )
    if near:
        who = H._words_for(cap.world, body)
        cap.world.record(
            Severity.NOTABLE,
            "hail.answered",
            f"{_cap(who)} answers the hail: '{answer}'.",
            data={"id": sid, "words": said, "answer": answer, "own": False},
        )
    else:
        _story(cap.vessel, tick, f"{str(getattr(body, 'name', '') or 'she')} answers: '{answer}'")
    nations = _nations(cap)
    nation = H.nation_in_words(nations, answer)
    if nation and nations is not None:
        recognise(cap, sid, nation, "the hail", bool(nations.at_war(nation, _own_nation(cap))))


def _hail_near(cap: Any, body: Any, tick: int) -> bool:
    """The near body's hail of doubt, by the trumpet from his own deck (`hail.deliver`: heard on
    her deck, answered by table or left for her captain's station or the player)."""
    from freesail.world import hail as H

    world = cap.world
    who = H._words_for(world, body)
    said = DOUBT_HAIL_WORDS
    world.record(
        Severity.NOTABLE,
        "hail.made",
        f"Hailed {who} by the trumpet: '{said}'.",
        data={"id": body.id, "words": said, "questions": H.questions_in(said), "doubt": True},
    )
    from freesail.agents.director import hail_passed

    answer = H.deliver(world, body, said, tick, doubt=True)
    hail_passed(world, body, said, answer)
    return answer is not None


def _hail_far(cap: Any, sid: str, body: Any, tick: int) -> bool:
    """The far body's hail of doubt: a rules captain's ship is spoken by the standard exchange
    (`FarCaptain.speak`, each reading the other's nation), and makes no answer under colours not
    her own (`hail.under_false_colours`); a ship whose captain is the player's or a station's
    hears it on her deck, her captain sent for where he is asleep or below. Under her own colours
    or none her officer of the watch answers it at once (`hail.officer_answers`; the lead's word
    of 11 December, 14:28), and this captain reads the answer; under colours not her own the
    answer is her captain's, and her `say to her` is read by this captain
    (`hail._read_hailer`)."""
    from freesail.world import hail as H

    said = DOUBT_HAIL_WORDS
    other = getattr(body, "crew", None)
    table = _answers_by_table(body)
    if table and H.under_false_colours(body, other):
        # her book makes no answer under colours not her own (the lead's word of 11 December):
        # the five minutes run on the game's clock, and her silence makes her an enemy
        _story(cap.vessel, tick, f"hailed {str(getattr(body, 'name', '') or 'her')}: '{said}'")
        if other is not None:
            # heard on her deck all the same
            H.hear_hail(other, cap.vessel, said, tick, wanted=True)
        else:
            H._story_of(body, tick, f"hailed by {_who_far(cap)}: '{said}'; made no answer")
        return True
    if table and getattr(body, "brain", None) is not None:
        cap.speak(sid)
        return True
    _story(cap.vessel, tick, f"hailed {str(getattr(body, 'name', '') or 'her')}: '{said}'")
    if other is None:
        answer = H.answer_by_table(_root_world(cap), body, said, other_world=None)
        nation = H.nation_in_words(_nations(cap), answer)
        if nation:
            nations = _nations(cap)
            enemy = nations is not None and nations.at_war(nation, _own_nation(cap))
            recognise(cap, sid, nation, "the hail", bool(enemy))
        return True
    false = H.under_false_colours(body, other)
    H.hear_hail(other, cap.vessel, said, tick, wanted=false)
    if false:
        return False
    answer = H.officer_answers(_root_world(cap), body, said, other)
    _story(cap.vessel, tick, f"{str(getattr(body, 'name', '') or 'she')} answers: '{answer}'")
    nations = _nations(cap)
    nation = H.nation_in_words(nations, answer)
    if nation and nations is not None:
        recognise(cap, sid, nation, "the hail", bool(nations.at_war(nation, _own_nation(cap))))
    return True


# The wait for the answer to each hoist of the private signals made in succession (package 76,
# item 8: "three minutes at a hoist", the brief's truth 7-435; judgement)
SUCCESSION_WAIT_S = 180


def _who_far(cap: Any) -> str:
    """The far captain's ship as a stranger names her: her rig ('the ship', 'the brig')."""
    kind = str(getattr(getattr(cap, "vessel", None), "kind", "") or "")
    return f"the {kind.removeprefix('a ').removeprefix('an ')}" if kind else "a sail"


def _adjective(nations: Any, nid: str) -> str:
    try:
        return nations.get(nid).adjective if nations is not None else nid
    except KeyError:
        return nid


def _succession_words(nations: Any, made: list[str]) -> str:
    """'British, Spanish and Portuguese'."""
    words = [_adjective(nations, n) for n in made]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def _next_in_succession(
    cap: Any, locker: S.Locker, c: dict[str, Any], sid: str, light: str, tick: int, held: dict
) -> None:
    """No answer to this nation's challenge: the next table's run up by the same hands, the
    wait begun again from its breaking out (package 76, item 8)."""
    nxt = str(c["queue"].pop(0))
    table = held.get(nxt)
    if table is None:
        return
    c.update({"verdict": None, "tick": tick, "nation": nxt})
    c.pop("judged", None)
    c.setdefault("made", []).append(nxt)
    for h in locker.flying:  # the last challenge hauled down for the next
        if h.book == "private" and h.to == sid and h.down is None:
            h.down = tick
    locker.flying = [h for h in locker.flying if h.down is None]
    books = S.books_for_nation(_nations(cap), nxt)
    hoist = S.make_private(
        locker, books, table, light, _own_id(cap), tick, reply=False, to=sid, form_nation=nxt
    )
    from freesail.orders.signals import _start_hoist

    try:
        _start_hoist(
            cap.world, locker, hoist, 1, f"the {_adjective(_nations(cap), nxt)} private signal"
        )
    except Exception:  # noqa: BLE001 - no hands to give it: run up in the book's minute
        hoist.breaks_out = tick + books.hoist_s
        if hoist not in locker.flying:
            locker.flying.append(hoist)


def _one_company(cap: Any, own: str, sid: str, body: Any) -> bool:
    """Whether she is of his own company (package 136, line 4): under his orders, he under
    hers, both under one commander's, or members of one squadron set. Neither challenges the
    other: they know each other as consorts do."""
    return one_company(_root_world(cap), getattr(cap, "world", None), own, sid, body)


# How far a ship's orders are followed up from ship to ship (`_orders_up`): no fleet is so deep.
ORDERS_DEEP = 12


def _orders_up(root: Any, deck: Any, own: str, sid: str, body: Any = None) -> set[str]:
    """A ship and those her orders come from, followed up from ship to ship: her commander, the
    ship he is under, and so on. A ring of orders (one under another who is under her, or a ship
    under herself) ends where it began. `body`: hers, where the caller has it. Where a ship's own
    body says nothing, her world does (`deck`, the ship `own`'s; `root`, the followed ship's)."""
    sea = getattr(root, "vessels", None)
    first = sid

    def boss(ship: str) -> str:
        at = body if ship == first else None
        if at is None and sea is not None and hasattr(sea, "get"):
            at = sea.get(ship)
        said = str(getattr(at, "under_orders_of", "") or "")
        if not said and ship == own:
            said = str(getattr(deck, "under_orders_of", "") or "")
        if not said and ship == S.own_id(root):
            said = str(getattr(root, "under_orders_of", "") or "")
        return said

    up = {sid}
    for _ in range(ORDERS_DEEP):
        sid = boss(sid)
        if not sid or sid in up:
            break
        up.add(sid)
    return up


def one_company(root: Any, deck: Any, own: str, sid: str, body: Any) -> bool:
    """`_one_company` read from a deck (`deck`, the world of the ship `own`; `root`, the sea's
    world): the lookout's too, who says nothing of a consort standing towards us (package 136,
    `lookout.Lookout._making_ready`), and the first hail's. **Two ships are of one company where
    the orders of each, followed up from ship to ship, come to the same ship, or where the
    following of one comes to the other** (the lead's ruling, nudge 571: an escort's merchant and
    the commodore the escort is under); or where they are of one squadron or convoy. By orders and
    by the set only, never by nation, station or flag."""
    if _orders_up(root, deck, own, own) & _orders_up(root, deck, own, sid, body):
        return True
    sets = getattr(root, "squadrons", None)
    if sets is not None and hasattr(sets, "of"):
        a, b = sets.of(own), sets.of(sid)
        if a is not None and a is b:
            return True
    return False


def _man_of_war_words(known: str) -> bool:
    """Whether the lookout's words make her a man of war (a frigate, a sloop of war, a
    revenue cutter); a plain 'cutter' or 'brig' is neither, which is honest."""
    from freesail.world.captains import MAN_OF_WAR_WORDS

    low = known.lower()
    return any(w in low for w in MAN_OF_WAR_WORDS)


def _record(cap: Any, tick: int, kind: str, text: str, data: dict[str, Any]) -> None:
    vessel = getattr(cap, "vessel", None)
    crew = getattr(vessel, "crew", None) if vessel is not None else None
    if vessel is not None and (crew is None or getattr(crew, "shape", "") != "full"):
        _story(vessel, tick, text.rstrip("."))
        return
    cap.world.record(
        Severity.URGENT if data.get("enemy") or data.get("doubt") else Severity.NOTABLE,
        kind,
        text,
        data=data,
    )


# ---------------------------------------------------------------------------
# The colours by doctrine
# ---------------------------------------------------------------------------


def _colours_by_doctrine(cap: Any, locker: S.Locker, p: Any, tick: int, near: bool) -> None:
    """A privateer whose doctrine sails under false colours hoists the principal enemy's
    when she has a stranger in hand and shows her own at the doctrine's range; any
    captain in action shows his true colours before his first shot (`_engage_now`)."""
    d = getattr(cap, "doctrine", None)
    if not DOCTRINE_COLOURS or d is None or not bool(d.threshold("false_colours", False)):
        return
    state = getattr(cap, "state", None)
    c = locker.colours
    own_nation = _own_nation(cap)
    nations = _nations(cap)
    held = _true_colours_held(cap, p, state, c, own_nation)
    if (
        state in ("investigating a stranger", "chasing")
        and c.state == "shown"
        and c.nation == own_nation
        and not held
    ):
        enemies = nations.enemies_of(own_nation) if nations is not None else []
        if not enemies:
            return
        if near:
            try:
                cap.give("hoist false colours", why="the ruse, until the first shot")
            except Exception:  # noqa: BLE001
                pass
        else:
            S.set_colours(c, nations, "false", enemies[0], tick)
            _story(cap.vessel, tick, f"hoisted false colours, {c.words(nations)}")
        return
    if c.state != "false":
        return
    cables = float(d.threshold("true_colours_cables", 4.0))
    mark = cap._stranger if state in ("chasing", "investigating a stranger") else None
    if mark is None and state == "engaging":
        mark = next((s.get("id") for s in p.strangers), None)
    if state in ("engaging",) or (
        mark is not None
        and any(
            s.get("id") == mark
            and s.get("estimate_m") is not None
            and float(s["estimate_m"]) <= cables * units.CABLE
            for s in p.strangers
        )
    ):
        if near:
            try:
                cap.give("hoist the colours", why="her true colours at the doctrine's range")
            except Exception:  # noqa: BLE001
                pass
        else:
            S.set_colours(c, nations, "shown", own_nation, tick)
            _story(cap.vessel, tick, f"hoisted her true colours, {c.words(nations)}")
        _hold_true_colours(cap, p, mark)


def _hold_true_colours(cap: Any, p: Any, mark: Any = None) -> None:
    """Her true colours shown before these strangers (`_true_colours_held`): the mark she
    showed them to, and every enemy in sight when she is in action."""
    b = getattr(cap, "_business", None)
    if b is None:
        return
    before = set(b.get("true_colours_before") or ())
    if mark is not None:
        before.add(str(mark))
    if getattr(cap, "state", None) == "engaging":
        before |= {str(s.get("id")) for s in p.strangers if s.get("id") and cap._is_enemy(s)}
    if before:
        b["true_colours_before"] = sorted(before)


def _true_colours_held(cap: Any, p: Any, state: Any, c: Any, own_nation: str) -> bool:
    """The colours held once shown before an enemy (package 88, item 4; the owner's debrief
    of the playtests of 70 to 72: a privateer that showed her French colours at the signal to
    show her true colours "switched between French and British colours as we engaged them",
    her doctrine re-hoisting the principal's at each minute she was investigating or chasing
    again). The law allowed the ruse until the first shot and made the shot under false
    colours a pirate's act (71's doctrine, `false_colours`'s source; truth 7-149); once her own
    colours have flown before an enemy, at the doctrine's range or in action, they are held for
    the action and until every enemy she showed them to is out of sight
    (`TRUE_COLOURS_HELD` the switch). True while they are held."""
    d = getattr(cap, "doctrine", None)
    if not TRUE_COLOURS_HELD or (d is not None and not d.threshold("true_colours_held", True)):
        return False
    b = getattr(cap, "_business", None)
    if b is None:
        return False
    if state == "engaging" and c.state == "shown" and c.nation == own_nation:
        _hold_true_colours(cap, p)
    before = set(b.get("true_colours_before") or ())
    if not before:
        return False
    if any(str(s.get("id")) in before for s in p.strangers):
        return True
    b.pop("true_colours_before", None)  # every one she showed them to out of sight
    return False


def _cap(words: str) -> str:
    return words[:1].upper() + words[1:]


# ---------------------------------------------------------------------------
# The fog signals kept
# ---------------------------------------------------------------------------

# A rules captain keeps the fog signals only while another sail has been in sight within
# this long (there is somebody to hear them; and a single ship's recorded passage in thick
# weather, with no other sail in it, does not move: the head rules).
FOG_SIGNALS_COMPANY_S = 3600


def fog_signals_minute(cap: Any, p: Any, near: bool) -> None:
    locker = _locker(cap)
    light = _light(cap)
    tick = int(cap.world.clock.tick)
    if p.strangers:
        cap._business["sail_seen_tick"] = tick
    company = tick - int(cap._business.get("sail_seen_tick", -(10**9))) <= FOG_SIGNALS_COMPANY_S
    if light == "fog" and company and not locker.fog_signals:
        if near:
            try:
                cap.give("keep the fog signals", why="thick weather, with a sail about")
            except Exception:  # noqa: BLE001
                pass
        else:
            locker.fog_signals, locker.fog_since = True, tick
    elif light != "fog" and locker.fog_signals:
        if near:
            try:
                cap.give("cease the fog signals", why="the weather clear")
            except Exception:  # noqa: BLE001
                pass
        else:
            locker.fog_signals, locker.fog_since = False, None


# ---------------------------------------------------------------------------
# A vessel under orders with no brain of her own
# ---------------------------------------------------------------------------


class _Reader:
    """The least captain: what a far vessel with no intent (and so no brain) needs to
    read and obey the signals of the ship she is under the orders of (a convoy's
    merchantman given only `in company with the ship`): no doctrine, no state, no
    private table, the far body's few orders performed on her plan."""

    doctrine = None
    state = "on passage"
    role = "merchant"

    def __init__(self, world: Any, vessel: Any) -> None:
        self.world = world
        self.vessel = vessel
        self._business: dict[str, Any] = {}
        self.recognised: dict[str, dict[str, Any]] = {}
        self.pirates: set[str] = set()
        self.spoken_ids: set[str] = set()
        self._stranger = None

    def _spoken(self, s: dict[str, Any]) -> bool:
        return str(s.get("id") or "") in self.spoken_ids

    def _nearest_stranger(self, p: Any) -> dict[str, Any] | None:
        return p.strangers[0] if p.strangers else None

    def _enter(self, state: str) -> None:
        self.state = state


def brainless_minute(world: Any) -> None:
    """Once a minute, for every far vessel under another's orders with no brain: her
    signals read and obeyed (`far_minute` on the least captain)."""
    from freesail.world.brains import perceive_vessel

    sea = getattr(world, "vessels", None)
    for v in list(getattr(sea, "vessels", []) or []):
        if v.brain is not None or not getattr(v, "under_orders_of", "") or v.done:
            continue
        if getattr(getattr(v, "crew", None), "shape", "") == "full":
            # a ship with her own lookout (the player's, in a set under another) reads for herself:
            # read here first, the commodore's signals were in nobody's log and woke nobody
            # (package 153, carried fault 523)
            continue
        reader = getattr(v, "_signal_reader", None)
        if reader is None:
            reader = v._signal_reader = _Reader(world, v)
        p = perceive_vessel(world, v, None)
        far_minute(reader, p)
