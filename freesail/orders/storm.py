"""Storm canvas (package 37p): the storm staysails set, the head sails taken in by their
ratings, and what `shorten sail` adds to its list as the wind rises.

The captain's trials (package 40c) found the frigate in a westerly gale with nothing set
forward: `shorten sail` took in the light sails and reefed the topsails and never touched
the head sails, so the jib and the fore topmast staysail blew out of their bolt-ropes in
a gust of forty-five knots, and with her courses, topsails and spanker and nothing
before the foremast she came to against the helm and lay aback for an hour. The storm
staysails were in the sail room and nothing set them.

- `shorten sail` (the group evolution, `orders._group_evolution`) takes in, after its
  list, every jib whose load is `HEAD_SAIL_IN_RATIO` of its own rating or more ("the jib
  first, before it blows out of the bolt-ropes: the sail's own rating is the rule"), and
  over `STORM_CANVAS_KN` of true wind sets the storm staysails (`shorten_sail_lines`). Its
  list's "take in the square sail" is kept only where the ship has a `square_sail` part, the
  cutter's and the smack's (`listed_lines`; package 75, the lead's ruling of 2026-11-09).
- `set the storm staysails` sets each storm staysail of the ship file's group (a
  fore-and-after's storm jib where she carries no storm staysail), bending it from the
  sail room first where it is not bent, and takes in what each replaces as it goes up:
  the head sails for the foremost (Luce 1884, ch. XXIX, p. 477: "To set fore-storm
  staysail, and haul down fore topmast staysail"), the spanker for one abaft it, whose
  place it takes as the ship's after sail ("the main trysail may be set next ... If
  additional after-sail is required, the spanker may be reefed"). A sail being bent is
  set when it is bent (`keep_storm_canvas`, once a tick from the runner), so that she is
  never left without her head sail while the hands rouse the storm staysail up.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

from freesail import units
from freesail.orders import errors
from freesail.orders.grammar import Order, parse
from freesail.orders.resolve import resolve
from freesail.orders.vocabulary import Vocabulary, load_vocabulary
from freesail.ship.graph import Ship
from freesail.ship.parts import Sail, SailState, sail_room
from freesail.ship.stub import OrderError

# The storm staysails are set over this much true wind (the storm line): a gale, Beaufort's
# force 8 begins at 34 and his strong gale at 41; Luce 1866's journal scale (ch. XXVIII),
# "9. Strong gale; close reefs. 10. Whole gale; close reefed main topsail", and his order
# of reducing sail (Luce 1884, ch. XXIX, p. 477), the fore storm staysail set as the
# topsails are close-reefed. Forty knots is the starter book's heavy weather and the
# King's ship's gale (data/captains/kings-ship.yaml); judgement on the scale.
STORM_CANVAS_KN = 40.0

# A jib is taken in by `shorten sail` when its load is this part of its own rating or more
# (the strain model's ratio, physics/strain.py: a sail strains and wears above 1.0 and
# blows out for certain at 1.8). Judgement: three quarters, so that a gust of a third
# more wind than the mean (the gusts of physics/wind.py at a gustiness of 0.3) loads it
# 1.3 squared, 1.7 times, and still short of blowing it out.
HEAD_SAIL_IN_RATIO = 0.75

# A jib loaded to its `HEAD_SAIL_IN_RATIO` is left set by `shorten sail` where she would want
# more than this share of her rudder's travel without it (package 125, D; `loaded_jibs`).
# JUDGEMENT, its ground the measure (docs/design/Report-Package125.md §5): in 25 knots close-hauled
# the frigate and a light corvette would each want about ten degrees of helm of their 35 without
# the jib as it is ordered in; with it in, the frigate gripes to 11 to 20 degrees and recovers,
# the corvette to 21 to 25 and comes up into the wind and lies there. A quarter of the travel
# keeps it for both; the helmsman wants the rest in hand for the gusts and the sea.
HELM_IN_HAND_SHARE = 0.25

# Where the storm staysails being bent are kept until they can be set (`keep_storm_canvas`).
PENDING = "storm_canvas_pending"

# Where the jibs `shorten sail` left on her for her helm are kept (package 125, D): set while
# each stays set, so that the next `shorten sail` takes it in, its strain's line names the
# order that does (`physics.strain`), and the captain takes it in at its first strain
# (`world.captains`); a jib taken in or blown out is forgotten (`forget_kept_jibs`).
KEPT = "jibs_kept"

# A kept jib seen through on a ship whose captain gives no judgements of his own (the lead's
# ruling on the reader's finding of 2026-11-28): the order `shorten sail` left it on her, so
# the order's hands take it in before it goes, at its strain's first dire line since it was kept
# (`physics.strain`, read: loaded past `CARRY_AWAY_RATIO`, where it may go). Its lesser lines
# are the player's warning, the order named in them. Taken in at its second line instead, it
# came in during a long shortening and cost the corvette her three tacks in 30 knots (the
# report's §14). Where each kept jib's dire line is watched (`see_kept_jibs_through`).
SEEN = "jibs_kept_seen"

STORM_VERBS = frozenset({"set the storm staysails"})

# `shorten sail`'s line that sets them (`shorten_sail_lines`).
STORM_LINE = "set the storm staysails"


def storm_staysails(ship: Ship) -> list[Sail]:
    """The ship's storm staysails, foremost first: the file's `storm staysails` group, or
    where she has none (a fore-and-after) the jib-headed sails of her storm canvas (the
    storm jib)."""
    ids = list(ship.groups.get("storm staysails") or [])
    if not ids:
        ids = [
            sid
            for sid in ship.groups.get("storm canvas") or []
            if sid in ship.sails and ship.sails[sid].cls == "jibheaded"
        ]
    sails = [ship.sails[sid] for sid in ids if sid in ship.sails]
    return sorted(sails, key=lambda sl: -sl.x_m)


def lying_to_staysails(ship: Ship) -> list[Sail]:
    """The staysails a ship lies to under short of the storm line (package 57): the ship
    file's `lying-to staysails`, Steel's main staysail."""
    return [
        ship.sails[sid] for sid in ship.groups.get("lying-to staysails") or [] if sid in ship.sails
    ]


def _replaced(ship: Ship, storm: Sail, foremost: bool) -> list[Sail]:
    """What a storm staysail takes the place of as it is set: for the foremost, the
    ordinary head sails on its stay and forward of it (`REPLACED_AFT_M`: a fore-and-after
    keeps her fore staysail under her storm jib); for one abaft it, the spanker (the
    after gaff sails)."""
    from freesail.evolutions.scripts import after_gaff_sails

    stormy = {sl.id for sl in storm_staysails(ship)}
    if foremost:
        ids = ship.groups.get("headsails") or []
        return [
            ship.sails[sid]
            for sid in ids
            if sid in ship.sails
            and sid not in stormy
            and ship.sails[sid].is_set
            and ship.sails[sid].x_m >= storm.x_m - REPLACED_AFT_M
        ]
    return [sl for sl in after_gaff_sails(ship) if sl.is_set and sl.id not in stormy]


# A head sail no further aft of the storm staysail than this is on its stay or forward of
# it, and is taken in for it (the brig's fore topmast staysail stands a little abaft her
# fore storm staysail in the file); a fore-and-after's fore staysail, some eleven metres
# abaft her storm jib, is kept. Judgement.
REPLACED_AFT_M = 3.0


def _in_its_place(ship: Ship, storm: Sail) -> Sail | None:
    """A sail bent in the storm sail's place (the ship file's `in_place_of`), or None: the
    bending's own rule (`evolutions.scripts._in_each_others_place`, package 75)."""
    from freesail.evolutions.scripts import _in_each_others_place

    for other in ship.sails.values():
        if other is storm or other.state is SailState.UNBENT:
            continue
        if _in_each_others_place(storm, other):
            return other
    return None


def _name(ship: Ship, sail: Sail) -> str:
    from freesail.orders import resolve

    return resolve.display_name(ship, sail.id)


def _run(ship: Ship, text: str, vocab: Vocabulary) -> str:
    """Carry out one plain order of the ship's, returning its words."""
    from freesail.orders import verbs
    from freesail.orders.grammar import parse

    _, words, _ = verbs.execute(ship, parse(ship, text, vocab), vocab)
    return words


def _set_now(ship: Ship, storm: Sail, vocab: Vocabulary) -> str:
    """Set a bent storm staysail; what it replaces is taken in when it is set
    (`keep_storm_canvas`), hoisting the one before hauling down the other, as Luce has
    the fore topmast staysail set and the jib taken in (1884, ch. XXIX, p. 476)."""
    text = _run(ship, f"set the {_name(ship, storm)}", vocab)
    ship.extra.setdefault(PENDING, {})[storm.id] = "set"
    return text


def _refusal(ship: Ship, verb: str, sail: Sail, params: dict[str, Any] | None = None) -> str | None:
    """Why this work on this sail could not begin now, in its own words, or None
    (`Runner.refusal`): read before an order is named or a line counted on, so that what is said
    and what would be done are one reading."""
    evo = load_vocabulary().evolutions.get(verb)
    if isinstance(evo, dict):
        evo = evo.get(sail.cls)
    if evo is None:
        return f"There is no such work on the {_name(ship, sail)}."
    runner = ship.extra.get("evolutions")
    if runner is None or not hasattr(runner, "refusal"):
        return None
    return runner.refusal(ship, evo, sail.id, params, now=True)


# A storm sail being bent already, by an order of its own: `set the storm staysails` gives it no
# work and has it set as soon as it is bent (`storm_canvas_step`, `keep_storm_canvas`)
TO_BE_SET = "to be set"


def _coming_bent(ship: Ship, storm: Sail) -> bool:
    """Whether this storm sail is being bent, or the sail in its place shifted for it, begun or
    waiting its turn (a shift for another sail is not its own)."""
    from freesail.evolutions.scripts import _sail_named  # local import to avoid a cycle

    runner = ship.extra.get("evolutions")
    for inst in getattr(runner, "instances", None) or ():
        if inst.evo.id == "bend_sail" and inst.subject_id == storm.id:
            return True
        if inst.evo.id == "shift_sail" and (inst.params or {}).get("for"):
            if _sail_named(ship, inst.params["for"]) is storm:
                return True
    return False


def storm_canvas_step(ship: Ship, storm: Sail) -> tuple[str, str]:
    """What `set the storm staysails` would do for this one now: (its order, ""), or ("", why it
    cannot be done), or ("", "") where it is set, or its setting is in hand; `TO_BE_SET` where it
    is being bent by an order of its own, and only its setting is owed (the reader of nudge 303's
    mends, its second finding: with its bending in hand she was told "The storm staysails are set
    already", and it was never set). A
    fore-and-after's storm jib is bent in the jib's place: the jib is shifted for it, taken in,
    unbent and the storm jib bent and set (`ShiftScript`, Luce 1866, ch. XXXII, 'To shift a jib').
    Read by the order and by `shorten sail`'s plan alike (the lead's nudge 303: the plan counted
    on any storm sail not set, so that one that could not be set, or was being bent, kept the
    refusal from saying what stood)."""
    name = _name(ship, storm)
    pending = ship.extra.get(PENDING)
    if storm.is_set or (isinstance(pending, dict) and storm.id in pending):
        return "", ""
    if storm.wrecked or storm.state is SailState.BLOWN_OUT:
        return "", f"the {name} is {storm.describe_state()}"
    rival = _in_its_place(ship, storm)
    if _coming_bent(ship, storm):
        return TO_BE_SET, ""
    if storm.id in _in_hand(ship):
        return "", ""
    if storm.state is not SailState.UNBENT:
        line, why = f"set the {name}", _refusal(ship, "set", storm)
    elif rival is not None:
        params = {"sail": rival.id, "for": name}
        line = f"shift the {_name(ship, rival)} for the {name}"
        why = _refusal(ship, "shift", rival, params)
    else:
        line, why = f"bend the {name}", _refusal(ship, "bend", storm, {"sail": storm.id})
    if why:
        return "", f"the {name}: {why.rstrip('.')}"
    return line, ""


def set_storm_staysails(
    ship: Ship, order: Order, vocab: Vocabulary | None = None
) -> tuple[str, str, dict[str, Any]]:
    """`set the storm staysails`: see the module's head."""
    vocab = vocab or load_vocabulary()
    storms = storm_staysails(ship)
    if not storms:
        raise OrderError(no_storm_staysails(ship, vocab))
    texts: list[str] = []
    bending: list[str] = []
    failed: list[str] = []
    subjects: list[str] = []
    for storm in storms:
        line, why = storm_canvas_step(ship, storm)
        if not line:
            if why:
                failed.append(why)
            continue  # set, or being bent and set already
        try:
            if line == TO_BE_SET:
                bending.append(storm.id)
                ship.extra.setdefault(PENDING, {})[storm.id] = "bend"
            elif storm.state is SailState.UNBENT:
                texts.append(_run(ship, line, vocab))
                bending.append(storm.id)
                ship.extra.setdefault(PENDING, {})[storm.id] = "bend"
            else:
                texts.append(_set_now(ship, storm, vocab))
        except OrderError as e:
            failed.append(f"the {_name(ship, storm)}: {str(e).rstrip('.')}")
            continue
        subjects.append(storm.id)
    # package 57: in a whole gale the storm staysails stand for the main staysail she lay to
    # under short of it (`lying_to_staysails`): it is taken in as they stand
    for sail in lying_to_staysails(ship):
        if sail.is_set and not _work_on(ship, sail.id):
            try:
                texts.append(_run(ship, f"take in the {_name(ship, sail)}", vocab))
            except OrderError:
                continue
            subjects.append(sail.id)
    if not subjects:
        if failed:
            raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
        coming = [f"the {_name(ship, sl)}" for sl in storms if not sl.is_set]
        if coming:
            # old: "The storm staysails are set already.", with none of them set (the second
            # reading's should 3)
            it = "it" if len(coming) == 1 else "them"
            raise errors.NothingToDoError(
                f"The work given on {errors.join_names(coming, 'and')} is in hand, and sets {it}."
            )
        raise errors.NothingToDoError("The storm staysails are set already.")
    text = " ".join(t.strip() for t in texts if t)
    if bending:
        names = errors.join_names([_name(ship, ship.sails[sid]) for sid in bending], "and")
        verb = "it is" if len(bending) == 1 else "they are"
        text = f"{text} The {names} to be set as soon as {verb} bent.".strip()
    if failed:
        text += f" Not done: {errors.sentence_list(failed)}."
    data = {"verb": order.verb, "level": 1, "subjects": subjects, "bending": bending}
    return "evolution.started", text, data


def in_place_spares(ship: Ship, sails: list[Sail]) -> list[Sail]:
    """Of these sails, those unbent that are bent in a bent sail's place (the file's
    `in_place_of`, or the bending's own rule, `scripts._in_each_others_place`) with a spare in her
    sail room to bend there (`SailRoom.fitting`, the shift's own reading: `ShiftScript._choose`),
    fore and aft: the xebec's small lateens, each in its large one's place."""
    stores = sail_room(ship)
    return sorted(
        (
            sl
            for sl in sails
            if sl.state is SailState.UNBENT
            and _in_its_place(ship, sl) is not None
            and stores.fitting(sl.id)
        ),
        key=lambda sl: -sl.x_m,
    )


def suit_of_small_lateens(ship: Ship) -> list[tuple[Sail, Sail]]:
    """Each whole lateen of her plain sail with the smaller one her sail room holds to bend in its
    place, largest first (package 90, A8): what a ship of whole lateens with no reef
    (`whole_lateens_unreefed`) shortens by, her small lateens standing to her as a square rig's
    reefs do: the xebec changes her lateens for smaller ones as it blows harder and does not reef
    them (Falconer, XEBEC; Fincham p. 60; Steel: Design-Ship-Xebec.md, decision 7). Empty for every
    other ship, and for one whose small lateens are all bent."""
    if not whole_lateens_unreefed(ship):
        return []
    spares = in_place_spares(ship, list(ship.sails.values()))
    pairs = [
        (large, spare)
        for spare in spares
        if (large := _in_its_place(ship, spare)) is not None and spare.area_m2 < large.area_m2
    ]
    return sorted(pairs, key=lambda pair: -pair[0].area_m2)


def small_lateen_lines(ship: Ship) -> list[str]:
    """`shorten sail`'s lines for a ship of whole lateens with no reef (package 90, A8; the plan's
    row: "the reduction shifts storm canvas set `in_place_of` a whole lateen ... at the topsails'
    second reef ... in place of reefing"). A square rig takes one reef at the first `shorten sail`
    and another, with her courses, at the second (Luce 1884, ch. XXIX, p. 476); a ship of lateens
    has her mainsail shifted for the small one at the first, and her foresail and mizen at the
    second, by when her whole suit is small. After that her lateens come in, largest first, as
    before (`lateen_reduction_lines`).

    The mainsail alone first: it is half her canvas, it is brailed up at once, and in 30 and 35
    knots the small one took eight or nine degrees off her heel and put a knot on her way
    (docs/dev/TuningNotes.md, "Package 90, step A8"). Each shift waits its turn behind the last
    (`scripts.ShiftScript.holds`), so that she is never under none.

    Nothing where her mainsail is in already: that was her first step, and the next lateen comes
    in. And nothing where no other sail stands, or is being shifted, to keep her while these are:
    under her foresail alone she would lie bare for the twenty minutes of its shift."""
    busy = _in_hand(ship)
    suit = [(large, small) for large, small in suit_of_small_lateens(ship) if large.id not in busy]
    suit = [(large, small) for large, small in suit if standing(large)]
    if not suit:
        return []
    plain = [ship.sails[sid] for sid in ship.groups.get("plain sail") or () if sid in ship.sails]
    main = max(plain, key=lambda sl: sl.area_m2)
    if suit[0][0] is main:
        suit = suit[:1]
    elif main.state is not SailState.UNBENT and not _being_shifted(ship, main):
        return []
    shifted = {large.id for large, _ in suit}
    stays = any(standing(sl) for sl in ship.sails.values() if sl.id not in shifted)
    if not stays and not _being_shifted(ship, main):
        return []
    return [f"shift the {_name(ship, large)} for the {_name(ship, sm)}" for large, sm in suit]


def shift_that_serves(ship: Ship, spares: list[Sail], vocab: Vocabulary) -> str | None:
    """The shift of the largest of these spares for the sail bent in its place, as said in her own
    names (`shift the mainsail for the small mainsail`), where that sail is whole and the grammar
    takes the order for the two and her sail room holds one to bend (`SailRoom.choose`): an order
    that given next is carried out, unbending the one and swaying the other aloft. Never one with
    work given on either sail already, begun or waiting (`_in_hand`; the reader of the words'
    follow-up, its finding 2: the shift given and in hand was named again, and given again it
    failed); a blown-out large sail is shifted where it hangs, and is named. None where none
    serves."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    stores = sail_room(ship)
    busy = _in_hand(ship)
    for spare in sorted(spares, key=lambda sl: -sl.area_m2):
        large = _in_its_place(ship, spare)
        if large is None or large.wrecked:
            continue
        if spare.id in busy or large.id in busy:
            continue  # its shift, or other work on the large one, in hand already
        line = f"shift the {part_name(ship, large.id)} for the {part_name(ship, spare.id)}"
        try:
            order = parse(ship, line, vocab)
        except OrderError:
            continue
        if order.verb == "shift" and stores.choose(spare.id) is not None:
            return line
    return None


def sail_room_words(ship: Ship, spares: list[Sail], vocab: Vocabulary) -> str:
    """What she has to bend in place of what is bent, and the order that serves
    (`in_place_spares`, `shift_that_serves`): "her sail room holds the small foresail, the small
    mainsail and the small mizen, each to be bent in its large one's place: 'shift the mainsail
    for the small mainsail' shifts it"."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    names = errors.join_names([f"the {part_name(ship, sl.id)}" for sl in spares], "and")
    each = (
        "each to be bent in its large one's place"
        if len(spares) > 1
        else "to be bent in its large one's place"
    )
    held = f"her sail room holds {names}, {each}"
    line = shift_that_serves(ship, spares, vocab)
    if line:
        return f"{held}: '{line}' shifts it"
    busy = _in_hand(ship)
    if any(sl.id in busy or getattr(sl, "in_place_of", None) in busy for sl in spares):
        return f"{held}; the shift given is in hand"
    return held


def no_storm_staysails(ship: Ship, vocab: Vocabulary) -> str:
    """`set the storm staysails` refused where she carries none: what her sail room holds in
    their stead, and the order that serves (the lead's nudges 286 and 287, the xebec's finding 4:
    refused four times in her gale day, "She carries no storm staysails in her sail room", with
    her small lateens lying unbent in it). Her storm canvas bent in a sail's place, with a spare in
    the room to bend (`in_place_spares`), is named fore and aft, and the shift of the largest for
    its large one (`shift_that_serves`), which given next is carried out. A ship with no such
    canvas, or none in the room to bend, is told as before, and one with it all bent already is
    told so. Old, for every ship: "She carries no storm staysails in her sail room." """
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    canvas = [
        ship.sails[sid]
        for sid in ship.groups.get("storm canvas") or []
        if sid in ship.sails and getattr(ship.sails[sid], "in_place_of", None)
    ]
    room = in_place_spares(ship, canvas)
    if room:
        return f"She carries no storm staysails; {sail_room_words(ship, room, vocab)}."
    if canvas and all(sl.state is not SailState.UNBENT for sl in canvas):
        names = errors.join_names([f"the {part_name(ship, sl.id)}" for sl in canvas], "and")
        return f"She carries no storm staysails, and her storm canvas, {names}, is bent already."
    return "She carries no storm staysails in her sail room."


def _work_on(ship: Ship, sail_id: str) -> bool:
    """Whether any work is in hand or waiting on this sail."""
    runner = ship.extra.get("evolutions")
    return any(
        getattr(inst, "subject_id", None) == sail_id
        for inst in getattr(runner, "instances", None) or ()
    )


def keep_storm_canvas(ship: Ship) -> None:
    """Once a tick, from the runner, for `set the storm staysails`: a storm staysail that
    was being bent is set as soon as it is bent (furled on its stay); one being set, when
    it is set, has what it replaces taken in (`_replaced`), but for a jib she bears away under
    (`_left_by_storm_canvas`), left on her as `shorten sail` leaves one (`_leave_on_her`). One
    that will not be (blown out, carried away, taken in again) is let go from the record.
    Meanwhile, over the
    storm line, a head sail the fore storm staysail is to replace that comes to
    `HEAD_SAIL_IN_RATIO` of its rating is taken in at once,
    the storm staysail not yet up (the day under systems: the bending waited for the hands
    at the close reef and the topgallant masts, and a squall of sixty-five knots blew the
    fore topmast staysail out of its bolt-ropes)."""
    pending = ship.extra.get(PENDING)
    if not isinstance(pending, dict) or not pending:
        ship.extra.pop(PENDING, None)
        return
    vocab = load_vocabulary()
    storms = storm_staysails(ship)
    foremost = storms[0].id if storms else None
    for sid, stage in list(pending.items()):
        sail = ship.sails.get(sid)
        if sail is None or sail.wrecked or sail.state is SailState.BLOWN_OUT:
            pending.pop(sid, None)
            continue
        if not sail.is_set and sid == foremost:
            _ease_the_loaded(ship, sail, vocab)
        if stage == "bend":
            if sail.state is SailState.UNBENT:
                if not _coming_bent(ship, sail):
                    # belayed, or given up: not owed her, and to be ordered again (the frigate in
                    # 45 kn, `belay that` 5 s after `set the storm staysails`, was refused it for
                    # good, its work said to be in hand)
                    pending.pop(sid, None)
                continue  # the bending still in hand
            if sail.is_set:
                pending[sid] = "set"
                continue
            try:
                _set_now(ship, sail, vocab)
            except OrderError as e:
                pending.pop(sid, None)
                ship.note(
                    "notable",
                    "sail.storm_canvas",
                    f"The {_name(ship, sail)} is bent, and not set: {str(e).rstrip('.')}.",
                    ship.name,
                )
            continue
        if not sail.is_set:
            if not _work_on(ship, sid):
                pending.pop(sid, None)  # the setting belayed, or refused when it began
            continue  # the setting still in hand
        pending.pop(sid, None)
        # but not the jib she bears away under while sail abaft it stands: it stays beside the
        # storm staysail, which does not bear her off alone (the hermaphrodite brig in 42 kn, her
        # jib taken in for it with her mainsail standing, went astern for 597 seconds)
        forward = _left_by_storm_canvas(ship)
        replaced = _replaced(ship, sail, sid == foremost)
        left = [sl for sl in replaced if sl.id in forward]
        replaced = [sl for sl in replaced if sl.id not in forward]
        taken: list[str] = []
        for sl in replaced:
            try:
                _run(ship, f"take in the {_name(ship, sl)}", vocab)
                taken.append(_name(ship, sl))
            except OrderError:
                continue
        if taken:
            ship.note(
                "routine",
                "sail.storm_canvas",
                f"The {_name(ship, sail)} set in place of "
                f"{errors.join_names([f'the {n}' for n in taken], 'and')}.",
                ship.name,
                {"sail": sid, "replaced": [sl.id for sl in replaced]},
            )
        if left := _leave_on_her(ship, left):
            ship.note("routine", "sail.storm_canvas", kept_jibs_words(ship, left), ship.name)
    if not pending:
        ship.extra.pop(PENDING, None)


def _ease_the_loaded(ship: Ship, storm: Sail, vocab: Vocabulary) -> None:
    """Over the storm line, take in before the fore storm staysail is set any head sail it
    is to replace that is loaded to `HEAD_SAIL_IN_RATIO` of its rating (`keep_storm_canvas`),
    with a line: "taken in", or "is to be taken in" where the take in waits for hands. Under
    the line, and for the spanker, the sail stands until the storm staysail is up: in the
    lee-shore trial a guard on both at thirty knots left her with neither head nor after sail
    while the hands bent the storm staysails, and she drove onto Ushant in the evening. Nor over
    the line is it a jib she bears away under with sail abaft it (`_left_by_storm_canvas`): the
    polacre in 40 knots, her fore lateen in, her jib so taken in 1,900 seconds before the storm
    staysail was up, went astern under her mizen, course and topsails for 1,864 of them. It is left
    on her as `shorten sail` leaves one (`_leave_on_her`)."""
    wind = true_wind_kn(ship)
    if wind is None or wind < STORM_CANVAS_KN:
        return
    forward = _left_by_storm_canvas(ship)
    for sl in _replaced(ship, storm, True):
        if not _at_its_limit(sl) or _work_on(ship, sl.id):
            continue
        if sl.id in forward:
            if left := _leave_on_her(ship, [sl]):
                ship.note("routine", "sail.storm_canvas", kept_jibs_words(ship, left), ship.name)
            continue
        try:
            _run(ship, f"take in the {_name(ship, sl)}", vocab)
        except OrderError:
            continue
        # the lead's ruling (13)(v) of 2026-11-09 (package 75, found on the bilander's file):
        # a take in that must wait for hands is not yet taken in, and the line says so; the
        # runner's own line says why it waits
        done = "is to be taken in" if _waiting_for_hands(ship, sl.id) else "taken in"
        ship.note(
            "routine",
            "sail.storm_canvas",
            f"The {_name(ship, sl)} {done} before the {_name(ship, storm)} is up: it is "
            "loaded near its rating.",
            ship.name,
            {"sail": sl.id, "storm": storm.id},
        )


def _waiting_for_hands(ship: Ship, sail_id: str) -> bool:
    """Whether the work on this sail waits for hands (the runner's `waiting_for`)."""
    from freesail.evolutions.runner import WAITING_FOR_HANDS

    runner = ship.extra.get("evolutions")
    return any(
        getattr(inst, "subject_id", None) == sail_id
        and getattr(inst, "waiting_for", None) == WAITING_FOR_HANDS
        for inst in getattr(runner, "instances", None) or ()
    )


# The vocabulary's `shorten sail` line for the cutter's and the smack's square sail (package 32b;
# the file's part `square_sail`), taken in with the studding sails as it freshens. The lead's
# ruling (3) of 2026-11-09 (package 75, B2b's (3)(f)): the gale's list names it only where the
# ship has that part. Elsewhere it was passed over as a noun she lacks, but in the *Neufchatel*
# and the two schooners it parses as the noun "sail", their `fore.sail` and `main.sail`, after a
# brace mode, "square", and every "shorten sail" of their gales listed the parser's refusal in
# its "Not done". The grammar's refusal of the phrase typed at the prompt is the grammar's.
# The lead's ruling (6) of 2026-11-10 (package 75): `make all sail`'s line "set the square sail"
# likewise, as "take in" was, its reply's "Not done" in the same three listing the same refusal.
SQUARE_SAIL_LINE = "take in the square sail"
SET_SQUARE_SAIL_LINE = "set the square sail"
SQUARE_SAIL_PART = "square_sail"


def listed_lines(ship: Ship, lines: list[str]) -> list[str]:
    """The vocabulary's group lines as this ship takes them: `shorten sail`'s "take in the square
    sail" (`SQUARE_SAIL_LINE`) and `make all sail`'s "set the square sail"
    (`SET_SQUARE_SAIL_LINE`) only where she has a `square_sail` part, every other line as
    listed."""
    if SQUARE_SAIL_PART in ship.sails:
        return list(lines)
    return [ln for ln in lines if ln not in (SQUARE_SAIL_LINE, SET_SQUARE_SAIL_LINE)]


def flying_topsail_lines(ship: Ship) -> list[str]:
    """`shorten sail`'s first lines in a ship whose topsails are set flying (package 57; the
    lugger's lug topsails, "sent down whole ... taken in whole as the wind rises", the
    owner's note of 2026-10-17): each set one taken in, so that the list's reef of the
    topsails passes over them."""
    return [
        f"take in the {_name(ship, ship.sails[sid])}"
        for sid in ship.groups.get("topsails") or []
        if sid in ship.sails and ship.sails[sid].flying and ship.sails[sid].is_set
    ]


def bowsprit_sail_lines(ship: Ship) -> list[str]:
    """`shorten sail`'s first lines in a ship with square sails under her bowsprit (package
    75; docs/design/Design-ShipsEngineExtensions.md §4.3): each set one taken in, the
    outermost first as the jibs are (judgement: Lever gives no order between them), with the
    royals as the wind rises (Lever 1808, OCR l. 9962-9966: "... prudent to take in Sail. The
    Royals, Top Gallant Studding Sails, Spritsail ..."). They are none of the courses or the
    topsails, so the list never reefs them. Before them, as the list's very first, a tartane's
    mizen where her jib is to come in (`mizen_before_head_sail`)."""
    sails = [sl for sl in ship.sails.values() if sl.is_set and ship.under_bowsprit(sl)]
    outermost_first = sorted(sails, key=lambda sl: -sl.x_m)
    return mizen_before_head_sail(ship) + [
        f"take in the {_name(ship, sl)}" for sl in outermost_first
    ]


def whole_lateens_unreefed(ship: Ship) -> bool:
    """A ship whose plain sail is whole lateens with no reef (the lead's nudge 180, X6): every
    sail of her `plain sail` a whole lateen (`scripts.is_whole_lateen`) with no reef band. The
    xebec's three; not the tartane, whose plain sail has her topsail and her jib and whose
    lateens reef, nor any ship of today. Read from her rig, never from what is set."""
    from freesail.evolutions.scripts import is_whole_lateen

    plain = [ship.sails[sid] for sid in ship.groups.get("plain sail") or () if sid in ship.sails]
    return bool(plain) and all(is_whole_lateen(sl) and not sl.reef_bands for sl in plain)


def _of_more_than_one_mast(ship: Ship) -> bool:
    """A ship of more than one mast, as the gale's lateen rule counts them
    (`lateen_reduction_lines`; the lead's nudge 182: "The tartane, one mast, is outside it"):
    more than one mast forward of her mizen, her aftermost, so a ship of three masts or more. The
    tartane, her great lateen on her main mast and a small mizen lateen abaft it, is of one by
    that count, as the lead counts her, though her file steps two (`scripts.one_masted` counts
    two). The polacre and the xebec, of three, are of more than one."""
    return sum(1 for sp in ship.spars.values() if sp.cls == "mast") >= 3


def standing(sail: Sail) -> bool:
    """A sail she stands under: set, or with its cloth abroad and not set, loosed, sheeted home or
    goose-winged (`scripts.STANDING_STATES`), and not carried away. The list takes each such in
    as it takes a set one (the brig's topgallants loosed, by a sheet parted in a blow, are clewed
    up by its "take in the topgallants"); before, only a set sail was counted, so that with her
    topgallants loosed and her topsails close reefed she was refused `shorten sail` and told she
    stood under her topsails alone (the reader's finding 1 on the words' hash, b9e0762d)."""
    from freesail.evolutions.scripts import STANDING_STATES  # local import to avoid a cycle

    return sail.state in STANDING_STATES and not sail.wrecked


# What each evolution worked on a sail does to the canvas she carries (package 90; the ship
# session's finding of 21 December, §45 of the xebec's report). A sheet being trimmed was counted
# as work that would have the sail off her, so that in a gale the xebec was refused `reduce sail`
# for a minute and a half to four minutes at a time, told that the trim "leaves the mizen her last
# sail". `tests/test_shorten_sail_refusal.py` holds every sail's evolution to one of the three
TAKES_IT_OFF = frozenset(
    {
        "take_in_flying",
        "take_in_gaff",
        "take_in_jibheaded",
        "take_in_lateen",
        "take_in_lug",
        "take_in_pole",
        "take_in_settee",
        "take_in_square",
        "take_in_studding",
        "furl_gaff",
        "furl_jibheaded",
        "furl_lateen",
        "furl_pole",
        "furl_settee",
        "furl_square",
        "unbend_sail",
        "shift_sail",
    }
)
# ... work that leaves the sail set and as much of it: its sheet, its tack or its side
ONLY_HANDLES_IT = frozenset(
    {
        "trim_gaff_sheet",
        "trim_jib_sheet",
        "trim_lateen_sheet",
        "trim_lug_sheet",
        "haul_bowline",
        "dip_lug",
        "dip_settee",
        "change_lateen",
    }
)
# ... and work that changes the canvas and leaves the sail bent and standing or to stand: a reef,
# a reef shaken out, a sail set, goose-winged or bent
CHANGES_IT = frozenset(
    {
        "reef_gaff",
        "reef_lateen",
        "reef_lug",
        "reef_square",
        "shake_out_gaff",
        "shake_out_lateen",
        "shake_out_lug",
        "shake_out_square",
        "set_flying",
        "set_gaff",
        "set_jibheaded",
        "set_lateen",
        "set_lug",
        "set_settee",
        "set_square",
        "set_studding",
        "goose_wing",
        "bend_sail",
    }
)


def _work_on_sails(ship: Ship) -> list[tuple[str, str]]:
    """Each work given, begun or waiting its turn, as (evolution, the sail's id) (the runner's
    instances' subjects)."""
    runner = ship.extra.get("evolutions")
    return [
        (i.evo.id, i.subject_id)
        for i in getattr(runner, "instances", None) or ()
        if getattr(i, "subject_id", None) in ship.sails
    ]


def _in_hand(ship: Ship) -> set[str]:
    """The sails with canvas work given on them already, begun or waiting its turn: being taken
    in, reefed or set, and so not named again. Not a sail whose sheet is trimmed or whose tack is
    worked (`ONLY_HANDLES_IT`), which is as it was when the hands are done."""
    return {sid for evo, sid in _work_on_sails(ship) if evo not in ONLY_HANDLES_IT}


def coming_off(ship: Ship) -> set[str]:
    """The sails whose work in hand has them off her when it is done (`TAKES_IT_OFF`): what she
    stands under then is the rest. A sail being reefed stands."""
    return {sid for evo, sid in _work_on_sails(ship) if evo in TAKES_IT_OFF}


def _being_shifted(ship: Ship, sail: Sail) -> bool:
    """Whether this sail is being shifted for another, begun or waiting its turn."""
    return ("shift_sail", sail.id) in _work_on_sails(ship)


def _topsail_going_up(ship: Ship) -> bool:
    """Whether a topsail with reefs in it to take is being set, or waits to be."""
    topsails = set(ship.groups.get("topsails") or ())
    return any(
        sid in topsails and evo.startswith("set_") and ship.sails[sid].reef_bands > 0
        for evo, sid in _work_on_sails(ship)
    )


def _heaving_to(ship: Ship) -> bool:
    """Whether a heave-to or a lie a-try is in hand, at work or waiting its turn."""
    from freesail.evolutions.runner import COMING_TO  # local import to avoid a cycle

    runner = ship.extra.get("evolutions")
    return any(i.evo.id in COMING_TO for i in getattr(runner, "instances", None) or ())


def lies_by(ship: Ship) -> set[str]:
    """The sails she lies to by while she is hove to, from the heave-to's record: the sails on the
    yards laid aback, the head sail she lies by, and her lying-to canvas; none when she is not
    hove to. `shorten sail` never names one of them: taken in, she is hove to no longer (the
    reader's finding 3 on the words' hash: the brig hove to was told "'take in the main topsail'
    takes it in", and given next it took her out of her heave-to)."""
    record = ship.extra.get("hove_to")
    if not isinstance(record, dict):
        return set()
    ids = {str(sid) for sid in record.get("canvas") or ()}
    if record.get("headsail"):
        ids.add(str(record["headsail"]))
        head = ship.sails.get(str(record["headsail"]))
        if head is None or not standing(head) or head.id in coming_off(ship):
            # her storm jib or fore storm staysail set in its place since she was hove to
            ids.update(sl.id for sl in storm_staysails(ship)[:1] if standing(sl))
    for yid in record.get("yards") or ():
        spar = ship.spars.get(yid)
        sail = ship.sail_of(spar) if spar is not None else None
        if sail is not None:
            ids.add(sail.id)
    return ids


def holds_her_to(ship: Ship) -> set[str]:
    """The sails left on her while she lies to, by a heave-to or a lie a-try: those she lies by
    (`lies_by`), and every fore-and-aft sail set that holds her head up (not `scripts.
    bears_her_off`). Her sails forward of those may come in: lying a-try in 36 kn with both her
    lateens left on her the polacre ran 126 degrees off at eight knots; with her fore lateen in and
    her mizen lateen kept she lies 67 degrees off with a knot of sternway (the reader of nudge
    303's mends, its first finding). A whole lateen on the mast of the sail laid aback holds her
    head up against it too: the coastguard tartane hove to in 30 kn, told to take in her great
    lateen, fell off and lay to no longer (its second look, must 2). With no such sail set it is the
    aftermost she has but her head sails: the tartane hove to in 35 kn with her mizen in lies by her
    topsail aback against her great lateen, and a reef of that lateen ended it."""
    from freesail.evolutions.scripts import bears_her_off, is_whole_lateen

    record = ship.extra.get("hove_to")
    yards = record.get("yards") or () if isinstance(record, dict) else ()
    aback = {getattr(ship.mast_of(yid), "id", "") for yid in yards if yid in ship.spars}
    up = [sl for sl in _staying(ship) if sl.is_set and sl.cls not in ("square", "studding")]
    holding = [
        sl
        for sl in up
        if not bears_her_off(ship, sl)
        or (is_whole_lateen(sl) and getattr(ship.mast_of(sl), "id", None) in aback)
    ]
    if not holding:
        heads = set(ship.groups.get("headsails") or [])
        holding = sorted((sl for sl in up if sl.id not in heads), key=lambda sl: sl.x_m)[:1]
    return lies_by(ship) | {sl.id for sl in holding}


def her_last_forward(ship: Ship, staying: list[Sail]) -> set[str]:
    """The lead's rule, for every rig (nudges 306, 307 and 315): `reduce sail` never takes in the
    sail a ship bears away under while any working sail abaft it stands; under storm canvas alone
    she has reached her end. Nor does its refusal name an order that would. Of the sails that will
    stand when the work in hand is done (`staying`), the only one that bears her head off
    (`scripts.bears_her_off`), or none with two, a ship of one mast apart (below). Her head sails
    are not counted: they help her off
    and do not bear her off with canvas abaft, so that one of them set does not free the sail on her
    foremost mast. Nor are her storm staysails, forward or aft: they are the canvas the list leads
    her to, and are left her whatever else comes in. Lying to, she is not to bear away
    (`holds_her_to`). Before, the xebec was left under her mizen lateen alone, going astern for good
    with nothing said, and the polacres, their fore lateens in, going astern from 30 kn; and from 40
    kn with her fore storm staysail set, in gusts, under her course and topsails, up to two knots
    astern (the ship session's finding on this rule as first built). With no such sail standing it
    is the lowest of her head sails: the polacre in 32 kn, her fore lateen in and her jib taken in
    by the second `reduce sail`, went astern (the second reading's must 1). So it is in a ship of
    one mast with her topsail set, which stands near the middle of her and does not bear her off:
    the cutter in 45 kn, her foresail in, her jib shifted for her storm jib, lay aback under her
    topsail and mainsail for 1,300 seconds. The storm canvas, as it goes up, leaves her a jib so and
    no other head sail (`_left_by_storm_canvas`)."""
    from freesail.evolutions.scripts import bears_her_off  # local import to avoid a cycle

    if "hove_to" in ship.extra:
        return set()
    stormy = {sl.id for sl in storm_staysails(ship)}
    staying = [sl for sl in staying if sl.id not in stormy]
    ahead = [sl for sl in staying if bears_her_off(ship, sl)]
    abaft = len(ahead) < len(staying)
    group = {sid for name in ("headsails", "jibs") for sid in ship.groups.get(name) or ()}
    heads = sorted((sl for sl in ahead if sl.id in group), key=lambda sl: sl.x_m)
    firm = [sl for sl in ahead if sl.id not in group]
    left = {sl.id for sl in firm} if abaft and len(firm) == 1 else set()
    one_mast = sum(sp.cls == "mast" for sp in ship.spars.values()) == 1
    if heads and (abaft and not firm or one_mast and len(heads) < len(staying)):
        left.add(heads[0].id)
    return left


def mizen_lateen_first(ship: Ship) -> Sail | None:
    """The mizen lateen of a ship of whole lateens with one mast forward of her mizen (the tartane;
    `_of_more_than_one_mast`), which comes in before any head sail of hers does and before a reef of
    her main; None for any other ship, with it in or its taking in in hand, with no other sail
    standing, and lying to or coming to. Her great lateen stands near the middle of her, and it is
    her jib that keeps her from coming up against her mizen (the lead's nudge 307: her mizen first,
    her main last). Measured (docs/dev/TuningNotes.md): both tartanes in 20 to 45 kn, in gusts, 72
    roads. With a working sail whole and standing she went astern on 11 of them, for up to 860
    seconds, her jib in or being shifted for her storm jib and her mizen set; with the mizen in
    first, on none."""
    from freesail.evolutions.scripts import bears_her_off, is_whole_lateen

    if _of_more_than_one_mast(ship) or "hove_to" in ship.extra or _heaving_to(ship):
        return None
    staying = _staying(ship)
    after = [sl for sl in staying if is_whole_lateen(sl) and not bears_her_off(ship, sl)]
    return after[0] if after and len(staying) > 1 else None


def mizen_before_head_sail(ship: Ship) -> list[str]:
    """`shorten sail`'s first line in a tartane, before the topsail's reefs, where the order is to
    take in her jib or shift it for her storm jib (loaded, left on her by the last, or over the
    storm line with a storm sail not set): her mizen lateen taken in (`mizen_lateen_first`). Given
    after the reefs it waited for their hands, and the jib came in before it."""
    mizen = mizen_lateen_first(ship)
    if mizen is None:
        return []
    wind = true_wind_kn(ship)
    over_the_line = wind is not None and wind >= STORM_CANVAS_KN
    to_set = over_the_line and any(not sl.is_set for sl in storm_staysails(ship))
    if not (to_set or kept_jibs(ship) or any(loaded_jibs(ship))):
        return []
    return [f"take in the {_name(ship, mizen)}"]


def own_reduction_spent(ship: Ship) -> bool:
    """Nothing of `shorten sail`'s own list left to do (the lead's nudge 182: "no reef, no
    course"): no line of the vocabulary's list, as this ship takes it (`listed_lines`, with her
    bowsprit's and her flying topsails' first lines), names a sail of hers she stands under that
    it would take in (`standing`: set, loosed, sheeted or goose-winged), or one set with a reef
    band left that it would reef; a sail going up (`_going_up`) counts as one set, the list's reef
    or taking in waiting behind its setting. A line naming nothing in her is passed over, as the
    list passes it. The plan's own lines are read by its caller (`shortening_plan`)."""
    vocab = load_vocabulary()
    up = _going_up(ship)
    listed = listed_lines(ship, list(vocab.group_evolutions.get("shorten sail") or ()))
    for line in bowsprit_sail_lines(ship) + flying_topsail_lines(ship) + listed:
        try:
            order = parse(ship, line, vocab)
            ids = resolve(ship, order.object or "", order.side_word, order.verb).ids
        except OrderError:
            continue
        sails = [ship.sails[i] for i in ids if i in ship.sails]
        if order.verb == "reef":
            if any(
                (sl.is_set or sl.id in up) and not sl.flying and sl.reefs < sl.reef_bands
                for sl in sails
            ):
                return False
        elif any(standing(sl) or sl.id in up for sl in sails):
            return False
    return True


def lateen_reduction_lines(ship: Ship, own: list[str], refuse: bool = True) -> list[str]:
    """What `shorten sail` (and `reduce sail`, its synonym) takes in once the gale's reduction
    has nothing left of its own (no line of its list to do, `own_reduction_spent`, and none of
    the plan's, `own`: no jib loaded, no course to reef or take in, no storm canvas to set), in a
    ship of whole lateens with no reef (`whole_lateens_unreefed`; the lead's nudge 180, X6), whose
    list never has anything for her, or in a ship of more than one mast with whole lateens set
    beside her square sail (`_of_more_than_one_mast`; the lead's nudge 182): her largest whole
    lateen set, by its own order, `take in the mainsail` as given alone, which brails it up to
    its yard; at the next, the next largest; never her last sail, and never the one she bears away
    under while any sail abaft it stands (`her_last_forward`; the lead's nudge 307). The xebec's
    main lateen, then her mizen, her fore left; the polacre's mizen lateen once her main topsail is
    close-reefed, and her fore lateen only when no sail stands but it and her head sails. By size
    alone, before, the xebec's fore came in second and the polacre's first.

    The xebec was refused the order ("there is nothing in this ship it applies to") while she lay
    over 40 degrees in 40 knots under her three, and `take in the mainsail` served (her report
    §15.3); the polacre in 35 knots was refused her fourth `reduce sail` with her main topsail
    close-reefed and her 141 square metre fore lateen set.

    A whole lateen that is her last sail set is never taken in by it. With it her only sail and
    no storm canvas to set, nothing of the list applies, and the order is refused in words that
    name it and its own order (an `OrderError`). With no sail set, or while anything of the
    gale's own reduction is left, nothing here, as before. The tartane, of one mast forward of her
    mizen, is outside it, and is as before. Asked for its lines alone (`refuse` false), it never
    refuses (the reader's finding 5 on the words' hash: `shorten_sail_lines` raised it).

    A lateen with work given on it already, begun or waiting (its taking in), is not named again,
    and her sails are counted as they will stand when that work is done (`_in_hand`): `reduce
    sail` given again as her main lateen is being brailed up names her mizen lateen, and with only
    her last left beyond the work in hand, nothing (`beyond_the_list` says the work in hand).
    Before, each `reduce sail` named her main lateen again while it was in hand, and the next was
    never chosen (the reader's finding 2).

    Coming to, none is taken in; hove to, or lying a-try, none that she lies by or that holds her
    head up (`holds_her_to`; the lead's nudge 303, must 2). A polacre lies to by her
    fore lateen against her backed main topsail, with her mizen lateen to hold her up; with the fore
    taken in she lay to no longer, with nothing said, and with the mizen taken in instead she lay
    fifty degrees off making two knots. `take in the foresail` still does it at the order's own
    word. Nor while a topsail with reefs to take is going up: its reefs come first (nudge 303, a
    may)."""
    from freesail.evolutions.scripts import is_whole_lateen

    if not (whole_lateens_unreefed(ship) or _of_more_than_one_mast(ship)):
        return []
    up = [sl for sl in ship.sails.values() if standing(sl)]
    lateens = [sl for sl in up if is_whole_lateen(sl)]
    if not lateens or own or not own_reduction_spent(ship):
        return []
    if _heaving_to(ship) or _topsail_going_up(ship):
        return []
    smaller = small_lateen_lines(ship) if "hove_to" not in ship.extra else []
    if smaller:
        return smaller
    if refuse and any(_being_shifted(ship, sl) for sl in lateens):
        raise OrderError(_shifting_words(ship))
    busy, off = _in_hand(ship), coming_off(ship)
    staying = [sl for sl in up if sl.id not in off]
    free = [sl for sl in lateens if sl.id not in busy]
    left = her_last_forward(ship, staying)
    if "hove_to" in ship.extra:
        left = holds_her_to(ship)
    may_come_in = [sl for sl in free if sl.id not in left]
    if len(staying) >= 2 and may_come_in:
        largest = max(may_come_in, key=lambda sl: (sl.area_m2, sl.x_m))
        return [f"take in the {_name(ship, largest)}"]
    if len(up) >= 2 or not free or not refuse:
        return []
    name = f"the {_name(ship, lateens[0])}"
    instead = _storm_canvas_offered(ship) + _scud_named(ship, name)
    raise OrderError(
        f"Could not shorten sail: {name} is the last sail she has set, and 'shorten sail' leaves "
        f"it on her{instead}; 'take in {name}' takes it in."
    )


def shifted_back_lines(ship: Ship, bending: list[Any]) -> list[str]:
    """`shorten sail` given while a large lateen is being bent in a small one's place (`bending`,
    the work that bends it): it is shifted for the small one again when it stands, and each large
    one up already with it (package 90, A8)."""
    back = [
        (large, inst.subject)
        for inst in bending
        if (large := getattr(inst.script, "target", None)) is not None
    ]
    lines = [f"shift the {_name(ship, large)} for the {_name(ship, sm)}" for large, sm in back]
    return lines + [line for line in small_lateen_lines(ship) if line not in lines]


def _shifting_words(ship: Ship) -> str:
    """`shorten sail` given again while her lateens are being shifted for the small ones (package
    90, A8): what is in hand, and the order that takes one in at once, for a wind that will not wait
    an hour. Never the one she bears away under while another stands."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    def named(sails: list[Sail]) -> str:
        return errors.join_names([f"the {part_name(ship, sl.id)}" for sl in sails], "and")

    runner = ship.extra.get("evolutions")
    shifts = [i for i in getattr(runner, "instances", None) or () if i.evo.id == "shift_sail"]
    waits = {i.subject_id for i in shifts if i.waiting}
    shifting = [sl for sl in ship.sails.values() if _being_shifted(ship, sl)]
    behind = [sl for sl in shifting if sl.id in waits]
    said = (
        f"Could not shorten sail: {named(shifting)} {'is' if len(shifting) == 1 else 'are'} being "
        "shifted already"
    )
    if behind:
        said += f", {named(behind)} waiting {'its' if len(behind) == 1 else 'their'} turn"
    left = her_last_forward(ship, [sl for sl in ship.sails.values() if standing(sl)])
    free = [sl for sl in behind if sl.id not in left]
    if not free:
        return f"{said}."
    first = part_name(ship, max(free, key=lambda sl: sl.area_m2).id)
    return f"{said}; 'take in the {first}' takes it in meanwhile."


def _scud_named(ship: Ship, under: str = "") -> str:
    """What serves a ship under her last sail in a gale, or under none, named before the order that
    takes it in (the lead's nudge 303, should 2): "; 'scud' runs her before the wind under it", or
    "" where it would not serve her (`scripts.may_scud`)."""
    from freesail.evolutions.scripts import may_scud  # local import to avoid a cycle

    if not may_scud(ship):
        return ""
    return f"; 'scud' runs her before the wind{f' under {under}' if under else ''}"


def _storm_canvas_offered(ship: Ship) -> str:
    """At her last lateen, the storm canvas she carries in its stead, offered before the order
    that leaves her under bare poles: "; her sail room holds the small foresail, the small
    mainsail and the small mizen, each to be bent in its large one's place: 'shift the mainsail
    for the small mainsail' shifts it" (`sail_room_words`), which given next is carried out; ""
    where her storm canvas has nothing in the sail room to bend (the lead's nudge 290, the
    xebec's §38.7: "the gale's road leads her to bare poles and never offers her the storm canvas
    she carries")."""
    canvas = [
        ship.sails[sid]
        for sid in ship.groups.get("storm canvas") or []
        if sid in ship.sails and getattr(ship.sails[sid], "in_place_of", None)
    ]
    room = in_place_spares(ship, canvas)
    if not room:
        return ""
    return f"; {sail_room_words(ship, room, load_vocabulary())}"


def shorten_sail_lines(ship: Ship, true_wind_kn: float | None) -> list[str]:
    """What `shorten sail` adds to its list (see the module's head): each jib loaded to
    `HEAD_SAIL_IN_RATIO` of its rating or more, outermost first; and over the storm line
    `set the storm staysails`, when she carries any that are not set (`shortening_plan`). It
    never refuses: a last lateen's refusal is the order's alone."""
    return shortening_plan(ship, true_wind_kn, refuse=False)[0]


def _reefs_words(sail: Sail) -> str:
    """ " close reefed", " with two reefs in", or nothing: a sail's reefs as said after its name."""
    from freesail.crew.model import number_words  # local import: the words' home

    if sail.reefs <= 0:
        return ""
    if sail.reefs >= sail.reef_bands:
        return " close reefed"
    many = "s" if sail.reefs > 1 else ""
    return f" with {number_words(sail.reefs)} reef{many} in"


# A sail she stands under that is not set, as said after its name and its reefs (`_as_it_stands`)
STATE_WORDS = {
    SailState.LOOSED: "loosed",
    SailState.SHEETED: "sheeted home",
    SailState.GOOSE_WINGED: "goose-winged",
}


def _as_it_stands(sail: Sail) -> str:
    """Her reefs as said (`_reefs_words`), and how it stands where it is not set: " loosed",
    " close reefed and goose-winged"."""
    reefs = _reefs_words(sail)
    state = STATE_WORDS.get(sail.state)
    if state is None:
        return reefs
    return f"{reefs} and {state}" if reefs else f" {state}"


def _serves(ship: Ship, line: str, sail: Sail) -> bool:
    """Whether this order, as given, is taken and names this sail alone."""
    vocab = load_vocabulary()
    try:
        order = parse(ship, line, vocab)
        ids = resolve(ship, order.object or "", order.side_word, order.verb).ids
    except OrderError:
        return False
    return list(ids) == [sail.id]


def _going_up(ship: Ship) -> set[str]:
    """The sails being set, or waiting to be: the list's reef of a topsail still going up waits
    behind its setting, and is taken, so `shorten sail` is not refused for it (the schooner given it
    400 s into `set plain sail` in 20 kn, her fore topsail going up: `tests/test_gale.py`). A sail
    going up that the list neither takes in nor reefs leaves it nothing to do (the reader of nudge
    303's mends, its fifth finding: a lateen being set had her refused in the list's own words)."""
    runner = ship.extra.get("evolutions")
    return {
        i.subject_id
        for i in getattr(runner, "instances", None) or ()
        if i.evo.verb == "set" and i.subject_id in ship.sails
    }


def beyond_the_list(ship: Ship, unset: str = "") -> str:
    """`shorten sail`'s refusal when nothing of its own is left to do and canvas still stands that
    its list does not reach (the lead's nudge 263, a must): what she stands under, fore and aft
    with its reefs, and the order that serves, as the heave-to's refusal names its ("No sail is set
    on the main topsail to lay aback: 'set the main topsail' sets it."). The order is a reef where
    a sail she stands under has a band left, the largest such (JUDGEMENT: a sail is reefed
    before it is handed); else the least she stands under, taken in (JUDGEMENT: the lesser sails
    handed first, the one she lies under kept); never her storm staysails, which the list sets for
    her to lie under, nor her head sails, which the list judges (package 125, D: a jib her helm
    needs is kept), and her last sail named as her last; the tartane's mizen before any reef
    (`mizen_lateen_first`), its own reef in hand or not; never another sail with work given on it,
    begun or waiting (the order named next is said given and in hand: the lead's nudge 264, "no
    refusal names an order that is itself refused" nor one already in hand); only an order the
    grammar takes for that sail alone, in her own name for it where the grammar takes that. With
    nothing set she is told so. In a gale, at her last sail and with none, `scud` is named
    (`_scud_named`). `unset`: the clause that says which of her storm canvas cannot be set, and why
    (`_storm_canvas_unset`), said before any order, so that the order named stands last.

    Before, the refusal listed the list's own lines and why each did nothing, and named nothing
    that stood: the polacre in 35 knots, her fore lateen, main course, mizen topsail and mizen
    standing and heeled nineteen degrees, was told "Could not shorten sail: 'take in the
    topgallants': The main topgallant is already furled; 'reef the topsails, one reef': Nothing
    done: ..."; so the lugger under her three lugs heeled forty-two, the smack, the cutter, the
    two schooners and the two tartanes (docs/dev/TuningNotes.md, nudge 263).

    What she stands under is every sail with its cloth abroad (`standing`: set, loosed, sheeted
    home or goose-winged), said so where it is not set. A sail with work given on it is never
    named, on every road, and her sails are counted as they will stand when that work is done:
    with only one left beyond it, the work in hand is said and that one called her last sail.
    Hove to, the sails she lies by (`lies_by`) are kept and said so; the order that would end her
    heave-to is never named unsaid (the reader's findings 1 to 3 on the words' hash, b9e0762d:
    the brig with her topgallants loosed was told she stood under her topsails alone; the cutter
    with `take in the mainsail` in hand was told "'take in the mainsail' takes it in"; the brig
    hove to was told to take in the main topsail she lay by)."""
    up = [sl for sl in ship.sails.values() if standing(sl)]
    # sails going up, or being bent to be set (`keep_storm_canvas`), that stand not yet
    going_up = _going_up(ship) | {
        sid for sid, stage in (ship.extra.get(PENDING) or {}).items() if stage == "bend"
    }
    coming = [ship.sails[sid] for sid in going_up if sid in ship.sails]
    coming = [sl for sl in coming if not standing(sl)]
    if not up and not coming:
        return f"Could not shorten sail: she has no sail set{unset}{_scud_named(ship)}."

    heads = set(ship.groups.get("headsails") or [])

    def fore_to_aft(sl: Sail) -> tuple[int, float, float]:
        # her head sails first from forward, then by mast from forward, each from low to high
        if sl.id in heads:
            return (0, -sl.x_m, 0.0)
        mast = ship.mast_of(sl)
        return (1, -float(getattr(mast, "x_m", sl.x_m) or sl.x_m), sl.centre_height_m)

    def called(sl: Sail) -> str:
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        return part_name(ship, sl.id)

    def order_for(verb: str, sl: Sail) -> str | None:
        """The order as said with her own name for the sail, else the grammar's, if it serves and
        would be done."""
        if _refusal(ship, verb, sl):
            return None
        for name in dict.fromkeys((called(sl), _name(ship, sl))):
            if _serves(ship, f"{verb} the {name}", sl):
                return f"{verb} the {name}"
        return None

    def joined(sails: list[Sail]) -> str:
        return errors.join_names([f"the {called(sl)}" for sl in sails], "and", limit=len(sails))

    up.sort(key=fore_to_aft)
    coming.sort(key=fore_to_aft)
    if coming:
        unset += f"; the work given on {joined(coming)} is in hand"
    if not up:
        return f"Could not shorten sail: she has no sail set{unset}."
    names = [f"the {called(sl)}{_as_it_stands(sl)}" for sl in up]
    said = errors.join_names(names, "and", limit=len(names))
    lead = "Could not shorten sail: nothing of its own is left to take in or reef, and she"
    # a sail with work given on it already, begun or waiting (its reef, its taking in), is not
    # named again: the next is, or the work in hand is said
    busy, off = _in_hand(ship), coming_off(ship)
    kept = lies_by(ship)
    stormy = {sl.id for sl in storm_staysails(ship)}
    astray = _astray_hove_to(ship, order_for)
    if len(up) == 1:
        (last,) = up
        if last.id in busy:
            in_hand = "the work given on it is in hand"
            return f"{lead} stands under {said} alone, her last sail{unset}; {in_hand}."
        if last.id in kept:
            if astray:
                return f"{lead} stands under {said} alone, her last sail{unset}; {astray}."
            return f"{lead} stands under {said} alone, her last sail, and lies to by it."
        scud = unset + _scud_named(ship, "it")
        if last.id in stormy:
            # a lone storm sail is left on her, as two are (the lead's nudge 303, should 3): named
            # to be taken in, it was set again by the next `reduce sail` over the storm line
            return f"{lead} stands under {said}, which it leaves on her{scud}."
        line = order_for("take in", last)
        order = f"; '{line}' takes it in" if line else ""
        return f"{lead} stands under {said} alone, her last sail{scud}{order}."
    working = [sl for sl in up if sl.id in busy]
    staying = [sl for sl in up if sl.id not in off]
    going = [sl for sl in up if sl.id in off]
    if going and len(staying) <= 1:
        # what the work in hand leaves her: one sail, her last, or none
        tail = f"; the work given on {joined(going)} is in hand"
        if staying:
            tail += f", and leaves {joined(staying)} her last sail"
        return f"{lead} stands under {said}{unset}{tail}."
    # her head sails are the list's own to judge (package 125, D: a jib her helm cannot do
    # without is left on her, a loaded one taken in), and are not named here; nor, hove to, the
    # sails she lies by, nor any fore-and-aft sail (below)
    if _heaving_to(ship):
        # coming to: what she will lie by is not yet known, and no order that takes any of it is
        # named
        return f"{lead} stands under {said}, which it leaves on her while she comes to."
    if astray:
        # hove to by her record, and not lying to: how she lies, and what serves
        return f"{lead} stands under {said}{unset}; {astray}."
    # a head sail that is not set (its sheet parted, flogging) holds nothing, and is named
    left = stormy | {sl.id for sl in up if sl.id in heads and sl.is_set} | kept | busy
    held_up = []
    if "hove_to" in ship.extra:
        # what holds her head to the wind is her fore-and-aft canvas against the sail aback, and
        # her record names only the forward part of it: the cutter and the hermaphrodite brig hove
        # to in 35 and 45 kn, told to reef the mainsail and given it two or three times, fell off
        # and lay to no longer, as the lugger did for her mizen (the lead's nudge 303, must 2)
        held_up = [sl for sl in staying if sl.id in holds_her_to(ship) - kept - stormy]
        left |= {sl.id for sl in held_up}
    candidates = [sl for sl in staying if sl.id not in left]
    # the sail she bears away under is reefed, and taken in by no order named here while any sail
    # abaft it stands (the lead's nudge 307)
    forward = her_last_forward(ship, staying)
    lying = [sl for sl in staying if sl.id in kept]
    lies = f"; she lies to by {joined(lying)}" if lying else ""
    if held_up:
        holds = "holds" if len(held_up) == 1 else "hold"
        lies += f"{', and' if lying else ';'} {joined(held_up)} {holds} her head up"
    lies = unset + lies
    reefable = [sl for sl in candidates if sl.is_set and not sl.flying and sl.reefs < sl.reef_bands]
    # a reef first, of the largest with a band left; else the least taken in, the lesser sails
    # handed first and the one she lies under kept
    mizen = mizen_lateen_first(ship)
    tries = [("take in", "takes it in", mizen)] if mizen is not None else []
    tries += [("reef", "reefs it", sl) for sl in sorted(reefable, key=lambda sl: -sl.area_m2)]
    tries += [
        ("take in", "takes it in", sl)
        for sl in sorted(candidates, key=lambda sl: sl.area_m2)
        if sl.id not in forward
    ]
    for verb, does, sail in tries:
        line = order_for(verb, sail)
        if line:
            return f"{lead} stands under {said}{lies}; '{line}' {does}."
    if working:
        return f"{lead} stands under {said}{lies}; the work given on {joined(working)} is in hand."
    if lying or held_up:
        return f"{lead} stands under {said}, which it leaves on her{lies}."
    scud = unset + _scud_named(ship, "them")
    return f"{lead} stands under {said}, which it leaves on her{scud}."


# The mean true wind (knots) from which a ship filled under her foresail is told to reef it too: a
# gale. Whole, it blew out within the hour in none of 31 states in 35 kn, in 8 of 48 in 40 and in 27
# of 44 in 45; reefed, in none, 1 and 6 (docs/dev/TuningNotes.md, nudge 363). JUDGEMENT, and the
# lead's ruling (nudge 367).
FORESAIL_REEFED_KN = 34.0

# Said behind those orders to one on three masts, lying a-try from the storm line on and hove to
# above it (the lead's nudge 402). In 45 kn the foresail named split hove to in 7 states of 10, and
# at 40 and under in none of 41; a-try in 40 kn in 3 of 28 (docs/dev/TuningNotes.md, the same nudge)
MAY_SPLIT = ", but the foresail may split in the gusts"

# The most wind (knots, as spoken) in which one whose foresail is lost is told of her jib: nothing
# tried in 35 filled every ship (the lead's nudge 366)
JIB_FILLS_HER_KN = 30.0

# Said to one on three masts in more than `JIB_FILLS_HER_KN`, or with no jib to set
NOTHING_FORWARD = "she has no sail forward that is sure to fill her till it moderates"


def _her_foresail(ship: Ship) -> Sail | None:
    """The lowest square sail on a yard of her foremost mast; None where she has none, or it is
    wrecked."""
    from freesail.evolutions import scripts  # local import to avoid a cycle

    head = {y.id for y in scripts.head_and_after_yards(ship)[0]}
    on_it = (sl for sl in scripts.lowest_square_sails(ship) if sl.roles.get("yard") in head)
    sail = next(on_it, None)
    return None if sail is None or sail.wrecked else sail


def _brig_rigged(ship: Ship) -> bool:
    """Whether she has yards on two masts, the foremost of them her foremast: the brigs and the
    bilander; not a hermaphrodite brig, a fore-and-after here (`Ship.on_schooner_mast`), nor a
    polacre, whose foremast carries a lateen."""
    from freesail.evolutions import scripts  # local import to avoid a cycle

    yarded = scripts.masts_with_yards_as_built(ship)
    if len(yarded) != 2:
        return False
    foremost = max((sp for sp in ship.spars.values() if sp.cls == "mast"), key=lambda m: m.x_m)
    return any(mast is foremost for mast in yarded)


def _under_her_foresail(ship: Ship, order_for: Callable[[str, Sail], str | None]) -> list[str]:
    """The orders, quoted, that fill a ship from a heave-to or a lie a-try she lies to no longer,
    under her foresail (the lead's nudges 363 and 374; `_astray_hove_to` has which ships): "'set the
    foresail'", in a gale "'reef the foresail'", "'fill away'"; empty where her foresail cannot be
    set. It bears her head off as no head sail does. The corvette, the frigate and the sixty-four in
    30 to 45 kn stood on under it for nine tenths of the hour that followed in the mean of 150
    states, where `fill away` alone, or behind a staysail, kept them going for a third of it in 30.
    One set already, or being set, is not named."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    foresail = _her_foresail(ship)
    if foresail is None:
        return []
    orders: list[str] = []
    work = {evo for evo, sid in _work_on_sails(ship) if sid == foresail.id}
    going_up = any(evo.startswith("set_") for evo in work)
    stands = foresail in _staying(ship)
    if not going_up and not stands:
        order = order_for("set", foresail)
        if order is None:
            return []
        orders.append(order)
    reefing = any(evo.startswith("reef_") for evo in work)
    whole = foresail.reef_bands and not foresail.reefs and not reefing
    if whole and (true_wind_kn(ship) or 0.0) >= FORESAIL_REEFED_KN:
        # behind the order that sets it, or its setting in hand, it is taken and waits for that
        called = f"reef the {part_name(ship, foresail.id)}"
        reef = order_for("reef", foresail) if stands else called
        orders += [reef] if reef else []
    return [f"'{order}'" for order in (*orders, "fill away")]


def _under_her_fore_lateen(ship: Ship, order_for: Callable[[str, Sail], str | None]) -> list[str]:
    """The same for a polacre lying a-try with a staysail standing abaft her foremast (the lead's
    nudge 377), under her fore lateen: "'set the foresail'", as she calls it, "'take in the mizen'",
    "'fill away'". Empty with no such staysail, where the lateen, set behind the mizen, did not
    serve in five states of 14; with her storm staysail standing, where she was served without it;
    and with no lateen on her foremast that can be set (docs/dev/TuningNotes.md, "Under her
    foresail")."""
    from freesail.evolutions import scripts  # local import to avoid a cycle

    lateens = [sl for sl in ship.sails.values() if scripts.is_whole_lateen(sl) and not sl.wrecked]
    fore = next((sl for sl in lateens if scripts.bears_her_off(ship, sl)), None)
    abaft = scripts.abaft_her_foremast(ship)
    if fore is None or not any(sl.cls == "jibheaded" for sl in abaft):
        return []
    if any(standing(sl) for sl in storm_staysails(ship)):
        return []
    going_up = any(sid == fore.id and evo.startswith("set_") for evo, sid in _work_on_sails(ship))
    orders: list[str | None] = []
    if not going_up and fore not in _staying(ship):
        orders = [order_for("set", fore)]
        if orders == [None]:
            return []
    orders += [order_for("take in", sl) for sl in abaft if sl in lateens]
    return [f"'{order}'" for order in (*orders, "fill away") if order]


def _under_her_jib(ship: Ship, order_for: Callable[[str, Sail], str | None]) -> str:
    """The same for one whose foresail is lost, to `JIB_FILLS_HER_KN`, as it is said: "'set the jib'
    and then 'fill away' serves her best, and 'set the fore topmast staysail', once the jib is set,
    helps to keep her going"; "" in more wind, or with no jib to set. `fill away` alone, or behind
    her staysail, left the corvette and the frigate going astern in 30 kn; the staysail set with the
    jib slowed it; and as they are named she had a knot and a half in 39 to 99 hundredths of the
    hour (docs/dev/TuningNotes.md, nudge 363)."""
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    if round(true_wind_kn(ship) or 0.0) > JIB_FILLS_HER_KN:
        return ""
    stands = {sl.id for sl in _staying(ship)}
    going_up = {sid for evo, sid in _work_on_sails(ship) if evo.startswith("set_")}
    jibs = ship.groups.get("jibs") or ()
    heads = sorted(
        (ship.sails[sid] for sid in ship.groups.get("headsails") or () if sid in ship.sails),
        key=lambda sl: sl.x_m,
    )
    first, jib = (
        "",
        next((sl for sl in heads if sl.id in jibs and sl.id in stands | going_up), None),
    )
    if jib is None:
        settable = ((sl, order_for("set", sl)) for sl in heads if sl.id in jibs)
        jib, order = next(((sl, order) for sl, order in settable if order), (None, None))
        if jib is None:
            return ""
        first = f"'{order}' and then "
    staysail = next((sl for sl in reversed(heads) if sl.id not in jibs), None)
    behind = None
    if staysail is not None and staysail.id not in stands | going_up:
        behind = order_for("set", staysail)
    if behind is None:
        # `fill away` alone is not named to her lying a-try
        a_try = ship.extra["hove_to"].get("how") == "a-try"
        return "" if a_try and not first else f"{first}'fill away' serves her best"
    once = "" if jib.id in stands else f", once the {part_name(ship, jib.id)} is set,"
    return f"{first}'fill away' serves her best, and '{behind}'{once} helps to keep her going"


def _astray_hove_to(ship: Ship, order_for: Callable[[str, Sail], str | None]) -> str:
    """How a ship on record as hove to lies where she does not lie to (`scripts.out_of_her_lie`),
    and what serves; "" while she lies to. The refusal said "she lies to by the jib, and the mizen
    holds her head up" from the record alone: of the lugger, 86 degrees off and going four knots
    astern, with no order named (must 2 of the lateen words' follow-up, the lead's nudge 351).

    `fill away` fills her; over the storm line, or with no head sail standing, with what holds her
    head up taken in first, but not what she lies by (it left the cutter and the hermaphrodite brig
    in 40 kn, and the polacres in 35 and 40 with their jibs gone, in the wind's eye going astern:
    the mainsail of the first two, the mizen and the mizen topsail of the others). But for a ship
    going astern with no yard laid aback, the lugger: that taken in she pays off, and `fill away`
    left her astern in 45 kn. A ship with yards on three masts, hove to or lying a-try, is filled
    under her foresail (the lead's nudges 363, 366 and 367), or with that lost under her jib, or is
    told that nothing is sure to fill her till it moderates; and one with yards on two, the foremost
    her foremast, lying a-try (nudge 374), where `fill away` alone stopped her: a brig hove to it
    serves. A fore-and-after stands on by her jib, not her staysail: with no jib standing her
    mainsail comes in first in any wind (nudge 372). A polacre lying a-try, a staysail standing
    abaft her foremast, is filled under her fore lateen (nudge 377); with neither that nor her storm
    staysail no road is sure to fill her, and the line says so. Lying a-try, `fill away` is never
    the whole of a road for a ship with no square foresail set, or no jib for a fore-and-after: it
    is named alone only where it is the last order of her own road and the earlier ones are done
    (nudge 387), and a ship with no road is told how she lies and no more. Hove to, it is named
    alone wherever it was measured to serve. Each order followed from the refusal on, in
    docs/dev/TuningNotes.md.
    """
    from freesail.evolutions import scripts  # local import to avoid a cycle

    lies = scripts.out_of_her_lie(ship)
    if not lies:
        return ""
    lies += ": out of her lie"
    after = [ship.mast_of(y) for y in scripts.head_and_after_yards(ship)[1]]
    three = len({mast.id for mast in after if mast is not None}) > 1  # yards on three masts
    a_try = ship.extra["hove_to"].get("how") == "a-try"
    if three or (a_try and _brig_rigged(ship)):
        under = _under_her_foresail(ship, order_for)
        if under:
            blows = round(true_wind_kn(ship) or 0.0)
            gale = blows >= STORM_CANVAS_KN if a_try else blows > STORM_CANVAS_KN
            may_split = MAY_SPLIT if three and gale else ""
            named_so = errors.join_names(under, "and then")
            return f"{lies}; {named_so} fills her, and she stands on{may_split}"
        if three:
            return f"{lies}; {_under_her_jib(ship, order_for) or NOTHING_FORWARD}"
    fore_and_after = len(scripts.masts_with_yards_as_built(ship)) < 2
    if a_try and not fore_and_after and (under := _under_her_fore_lateen(ship, order_for)):
        return f"{lies}; {errors.join_names(under, 'and then')} fills her, and she stands on"

    def named(sails: list[Sail]) -> list[str]:
        return [f"'{order}'" for order in (order_for("take in", sl) for sl in sails) if order]

    needed = lies_by(ship) | {sl.id for sl in storm_staysails(ship)}
    abaft = [sl for sl in scripts.abaft_her_foremast(ship) if sl.id not in needed]
    astern = ship.dyn.u < 0.0 and not ship.extra["hove_to"].get("yards")
    stay = {sl.id for sl in _staying(ship)}  # a sail the hands are hauling down will not fill her
    forward = {sid for name in ("headsails", "jibs") for sid in ship.groups.get(name) or ()}
    if fore_and_after and not (needed | forward) & stay:
        # nothing she lay by stands, nor any head sail: the tartane, her topsail blown out and her
        # jib in for her storm jib, under her two lateens alone; both hold her head up
        abaft = sorted((sl for sl in ship.sails.values() if standing(sl)), key=lambda sl: sl.x_m)
        astern = True
    if fore_and_after and any(sl.cls == "gaff" for sl in abaft):
        abaft = [sl for sl in abaft if sl.cls == "gaff"]  # a staysail abaft her foremast may stand
    orders = named(abaft)
    if orders and astern:
        does = "lets" if len(orders) == 1 else "let"
        return f"{lies}; {errors.join_names(orders, 'and')} {does} her pay off"
    fills_her = set(ship.groups.get("jibs") or ()) if fore_and_after else forward
    headed = bool(fills_her & stay)
    if headed and (true_wind_kn(ship) or 0.0) < STORM_CANVAS_KN:
        orders = []
    if a_try and not orders and not fore_and_after:
        return lies
    first = f"{', '.join(orders)} and then " if orders else ""
    # a polacre a-try with no staysail up: in 33 and 36 kn she made a knot or so by it (nudge 387)
    stormy = any(standing(sl) for sl in storm_staysails(ship))
    sure = not a_try or fore_and_after or stormy
    fills = "fills her, and she stands on" if sure else "may fill her, but is not sure to"
    return f"{lies}; {first}'fill away' {fills}"


def _storm_canvas_unset(steps: list[tuple[str, str]]) -> str:
    """The clause that says which of her storm canvas cannot be set, and why (`steps`, each
    `storm_canvas_step`): "; her storm canvas cannot be set: the storm jib is blown out"."""
    cannot = [why for _line, why in steps if why]
    if not cannot:
        return ""
    every = "" if len(cannot) == len(steps) else " all"
    return f"; her storm canvas cannot{every} be set: {errors.sentence_list(cannot)}"


def shortening_plan(
    ship: Ship, true_wind_kn: float | None, refuse: bool = True
) -> tuple[list[str], list[Sail]]:
    """`shorten_sail_lines`' lines, and the jibs they leave on her (package 125, D): the
    loaded jibs her helm cannot do without (`loaded_jibs`), less any the storm canvas takes in
    or shifts as it is set (`replaced_by_storm_canvas`), which are taken in by their own line
    as before, but for her last jib with sail abaft it (`her_last_forward`), left on her; a jib the
    last `shorten sail` left on her is taken in, loaded or not. Given as the
    order is (`refuse`), with nothing of the plan's and nothing of the list's own to do and canvas
    standing, the order is refused in words that say what stands and name the order that serves
    (`beyond_the_list`; the lead's nudge 263); asked for its lines alone, never."""
    taken, kept = loaded_jibs(ship)
    held = {sl.id for sl in taken}
    taken += [sl for sl in kept_jibs(ship) if sl.id not in held]
    coming_to = _heaving_to(ship)
    if coming_to:
        # coming to, she is brought to by her head sails against the sail aback: none is taken in,
        # nor shifted for a storm sail, till she lies to (the reader of nudge 303's mends, its third
        # finding: the polacres and the frigate in 33 kn, `reduce sail` given as they came to, their
        # jib taken in, never hove to; so the polacre of war in 42, her fore staysail shifted)
        taken, kept = [], [sl for sl in taken + kept if sl.id in held]
    # a jib that alone bears her head off is left on her while sail abaft it stands (the lead's
    # nudge 307), loaded as it is: the storm staysail goes up beside it, as for one strained
    forward = her_last_forward(ship, _staying(ship))
    last = [sl for sl in taken if sl.id in forward]
    taken = [sl for sl in taken if sl.id not in forward]

    def jib_lines(jibs: list[Sail]) -> list[str]:
        return [f"take in the {_name(ship, sl)}" for sl in sorted(jibs, key=lambda sl: -sl.x_m)]

    after = _after_sail_lines(ship)
    over_the_line = true_wind_kn is not None and true_wind_kn >= STORM_CANVAS_KN
    # package 57: the staysail she lies to under (Steel's main staysail, the file's
    # `lying-to staysails`) taken in over the storm line or loaded as a jib is, the storm
    # staysails standing for it in a whole gale (Luce 1884, ch. XXIX: "lying to under
    # close-reefed main topsail, fore storm staysail"); Steel has it "preferable when it
    # blows strong enough for that sail to support the rolling of the ship"
    lying: list[str] = []
    for sail in lying_to_staysails(ship):
        rating = sail.effective_cloth_rating_kn
        loaded = rating > 0.0 and sail.load_kn / rating >= HEAD_SAIL_IN_RATIO
        if sail.is_set and (over_the_line or loaded):
            lying.append(f"take in the {_name(ship, sail)}")
    before = jib_lines(taken) + after + lying
    storms = storm_staysails(ship)
    stormy = {sl.id for sl in storms}
    # the head sails the foremost storm staysail replaces, loaded to their ratings: the
    # storm staysail goes up in their place before they blow out, whatever the wind's
    # mean (in the trials the fore topmast staysail blew out in a gust of forty knots with
    # the mean at thirty-three, and she lay three hours with nothing forward)
    heads = [
        ship.sails[sid]
        for sid in ship.groups.get("headsails") or []
        if sid in ship.sails and sid not in stormy and ship.sails[sid].is_set
    ]
    strained = any(
        sl.effective_cloth_rating_kn > 0.0
        and sl.load_kn / sl.effective_cloth_rating_kn >= HEAD_SAIL_IN_RATIO
        for sl in heads
        if f"take in the {_name(ship, sl)}" not in before and sl not in kept
    )
    unset = any(not sl.is_set for sl in storms)
    # ... but no jib she bears away under is shifted for a storm jib bent in its place while sail
    # abaft it stands: she would lie with nothing forward till that jib was bent and set
    jib = _left_by_storm_canvas(ship)
    shifted = any(
        rival.id in jib
        for sl in storms
        if sl.state is SailState.UNBENT and (rival := _in_its_place(ship, sl)) is not None
    )
    storm_line = (over_the_line or strained) and unset and not coming_to and not shifted
    # ... and whether it would do anything: a storm sail being bent, or that cannot be set, leaves
    # the order nothing of its own (the lead's nudge 303, must 1)
    steps = [storm_canvas_step(ship, sl) for sl in storms] if storm_line else []
    storm_serves = any(line for line, _why in steps)
    if storm_line and kept:
        stormed = replaced_by_storm_canvas(ship) - forward
        taken += [sl for sl in kept if sl.id in stormed]
        kept = [sl for sl in kept if sl.id not in stormed]
    own = jib_lines(taken) + after + lying + ([STORM_LINE] if storm_serves else [])
    # the lead's nudges 180 (X6) and 182: once nothing of her own is left, her largest whole
    # lateen set
    lateens = lateen_reduction_lines(ship, own, refuse)
    lines = jib_lines(taken) + after + lying + lateens + ([STORM_LINE] if storm_line else [])
    if refuse and not own and not lateens and own_reduction_spent(ship):
        raise OrderError(beyond_the_list(ship, _storm_canvas_unset(steps)))
    return lines, kept + last


def _staying(ship: Ship) -> list[Sail]:
    """The sails she will stand under when the work in hand is done (`scripts.left_standing`)."""
    from freesail.evolutions.scripts import left_standing  # local import to avoid a cycle

    return left_standing(ship)


def loaded_jibs(ship: Ship) -> tuple[list[Sail], list[Sail]]:
    """The jibs loaded to `HEAD_SAIL_IN_RATIO` of their ratings, outermost first, split into
    those `shorten sail` takes in and those it leaves set because she cannot be held without
    them (package 125, D): a jib is kept where, taken in with those before it, she would want
    more than `HELM_IN_HAND_SHARE` of her rudder's travel to hold her (`helm_without`), and
    only while it is under its whole rating; one over its rating is taken in as before, and so
    is one an earlier `shorten sail` left on her (`KEPT`): it is kept once, at its limit. A kept
    jib is not a "strained" head sail for the storm staysails, which would take it in in their
    place. The player's own `take in the jib` is an order of its own and is obeyed as ever, and a
    jib the hands are taking in is one it takes in, and not left on her (the tartane in 36 kn was
    told "The jib is left on her" as hers came in; the reader of the lead's nudge 366)."""
    taken: list[Sail] = []
    kept: list[Sail] = []
    before = ship.extra.get(KEPT) or {}
    jibs = [ship.sails[sid] for sid in ship.groups.get("jibs") or [] if sid in ship.sails]
    coming_in = coming_off(ship)
    for sail in sorted(jibs, key=lambda sl: -sl.x_m):
        if not sail.is_set:
            continue
        rating = sail.effective_cloth_rating_kn
        if rating <= 0.0 or sail.load_kn / rating < HEAD_SAIL_IN_RATIO:
            continue
        if sail.id in before or sail.id in coming_in:
            taken.append(sail)
            continue
        stop = ship.hull.spec.rudder.max_angle_deg
        wanted = math.degrees(helm_without(ship, taken + [sail]))
        if sail.load_kn / rating < 1.0 and wanted > HELM_IN_HAND_SHARE * stop:
            kept.append(sail)
        else:
            taken.append(sail)
    return taken, kept


def helm_without(ship: Ship, sails: list[Sail]) -> float:
    """The weather helm (radians, positive to bring her head up) she would carry with these
    sails taken in: her helm as she carries it now (`dyn.weather_helm`), and the yaw moment the
    sails give her about her centre of lateral resistance taken over by her rudder at the way
    she has now (`physics.hull.rudder_forces`, read; its moment goes with the rudder's angle).
    The deck's reading of it: what her helm is holding now, and what it would have to hold."""
    from freesail.physics import hull as hp

    hull, d = ship.hull, ship.dyn
    per_rad = hp.rudder_forces(hull, d.u, 1.0)[1] - hp.rudder_forces(hull, d.u, 0.0)[1]
    if abs(per_rad) < 1e-9:
        return math.pi  # no way on her: the helm holds nothing
    moment = sum(sl.side_force_kn * 1000.0 * (sl.x_m - hull.spec.clr_x_m) for sl in sails)
    to_windward = -1.0 if d.apparent_wind_angle >= 0 else 1.0  # as `weather_helm_reading`
    return d.weather_helm + to_windward * moment / per_rad


def kept_jibs_words(ship: Ship, kept: list[Sail]) -> str:
    """`shorten sail`'s words for the jibs it leaves set (package 125, D), in the deck's words:
    "The jib is left on her: she gripes, and her helm will not hold her without it. It is
    carried at its limit: the next 'shorten sail' takes it in, or 'take in the jib'." One that
    alone bears her head off (`her_last_forward`) no `shorten sail` takes in while sail abaft it
    stands: "The jib is left on her: no other sail forward bears her head off. It is carried at its
    limit, and the hands take it in before it goes." (`see_kept_jibs_through`). They go at its
    strain's next dire line; with one said already it can go before the next, and is said to: "...
    and may split before the hands have it in." (the frigate in 41 kn, her jib drum-tight when
    `reduce sail` was given, 209 seconds after). Under its limit, beside a storm staysail
    (`keep_storm_canvas`): "... It comes in when no working sail stands abaft it, by 'shorten
    sail'."."""
    from freesail.evolutions.scripts import bears_her_off  # local import to avoid a cycle

    if not kept:
        return ""
    one = len(kept) == 1
    names = errors.join_names([f"the {_name(ship, sl)}" for sl in kept], "and")
    verb = "is" if one else "are"
    it = "it" if one else "them"
    said = f"{names[0].upper()}{names[1:]} {verb} left on her"
    if _heaving_to(ship):
        return f"{said} while she comes to."
    if {sl.id for sl in kept} <= her_last_forward(ship, _staying(ship)):
        ahead = [sl for sl in storm_staysails(ship) if standing(sl) and bears_her_off(ship, sl)]
        but = f" but the {_name(ship, ahead[0])}" if ahead else ""
        strained = [sl for sl in kept if _at_its_limit(sl)]
        then = "It comes in when no working sail stands abaft it, by 'shorten sail'."
        if strained:
            then = "It is carried at its limit, and the hands take it in before it goes."
        if any(_strain_lines(ship, sl.id)["dire"] is not None for sl in strained):
            then = "It is carried at its limit, and may split before the hands have it in."
        return f"{said}: no other sail forward{but} bears her head off. {then}"
    orders = errors.join_names([f"'take in the {_name(ship, sl)}'" for sl in kept], "or")
    limit = "It is carried at its limit" if one else "They are carried at their limit"
    return (
        f"{said}: she gripes, and her helm will not hold her without {it}. "
        f"{limit}: the next 'shorten sail' takes {it} in, or {orders}."
    )


def kept_jibs(ship: Ship) -> list[Sail]:
    """The jibs an earlier `shorten sail` left on her (`KEPT`) that are set still."""
    kept = ship.extra.get(KEPT) or {}
    return [ship.sails[sid] for sid in kept if sid in ship.sails and ship.sails[sid].is_set]


def keep_jibs(ship: Ship, kept: list[Sail]) -> None:
    """Mark the jibs this `shorten sail` left on her (`KEPT`), each with its strain's lines as
    they stand now (`SEEN`), so that only the lines said after it are counted. Not those left on her
    while she comes to, which are judged afresh when she lies to."""
    if kept and not _heaving_to(ship):
        marks = ship.extra.setdefault(KEPT, {})
        seen = ship.extra.setdefault(SEEN, {})
        for sl in kept:
            marks[sl.id] = True
            seen[sl.id] = _strain_lines(ship, sl.id)


def _left_by_storm_canvas(ship: Ship) -> set[str]:
    """The jib the storm canvas, as it goes up, does not take the place of: the one she bears away
    under while sail abaft it stands (`her_last_forward`). Her fore staysail or fore topmast
    staysail it does: the storm staysail is set where that sail stood and does its work. Measured,
    that sail alone forward in 42 and 45 kn: keeping it beside the storm staysail saved none of
    fourteen ships more than 100 seconds astern, and could cost the hermaphrodite brig 800. None
    while she comes to, when she is not to bear away."""
    if _heaving_to(ship):
        return set()
    return her_last_forward(ship, _staying(ship)) & set(ship.groups.get("jibs") or ())


def _leave_on_her(ship: Ship, sails: list[Sail]) -> list[Sail]:
    """Those of the jibs a storm staysail would have replaced, left standing because she bears away
    under them (`_left_by_storm_canvas`), that are not marked as left already: marked as `shorten
    sail` marks one (`keep_jibs`), so that the hands go to it at its next dire line and the next
    `shorten sail` takes it in once nothing stands abaft it."""
    marked = ship.extra.get(KEPT) or {}
    fresh = [sl for sl in sails if sl.id not in marked]
    keep_jibs(ship, fresh)
    return fresh


def _at_its_limit(sail: Sail) -> bool:
    """Loaded to `HEAD_SAIL_IN_RATIO` of its rating."""
    rating = sail.effective_cloth_rating_kn
    return rating > 0.0 and sail.load_kn / rating >= HEAD_SAIL_IN_RATIO


def _strain_lines(ship: Ship, sid: str) -> dict[str, float | None]:
    """When the sail's strain was last said, and last said dire (`physics.strain`, read)."""
    from freesail.physics.strain import strain_state

    st = strain_state(ship)
    dire = st.__dict__.get("last_dire_s") or {}
    return {"at": st.last_warning_s.get(sid), "dire": dire.get(sid)}


def see_kept_jibs_through(ship: Ship) -> None:
    """Once a tick, from the world, on a ship whose captain gives no judgements of his own (a
    player's ship, or one with a model at his station): a jib `shorten sail` left on her is
    taken in by the hands at its strain's first dire line since it was kept, before it goes, and
    the log says so: "Taking in the jib" where hands are on it, "The jib is to be taken in"
    where the take in waits for them (the lead's ruling (13)(v) of 2026-11-09, as for the storm
    canvas in `_ease_the_loaded`; the runner's own line says why it waits). The jib is watched
    until it is in (`forget_kept_jibs`) or is the player's again: a take in that waits, is
    belayed or is refused is taken up again at its next dire line, one line a dire line (the
    lead's list of 2026-11-28, 09:35, (1)). A jib set again by the player's own order is his,
    and is not kept. Where nothing else forward bears her head off (`her_last_forward`) the line
    names what lets her pay off without it (`scripts.lets_her_pay_off`), and the same is said where
    the jib splits before the hands have it in: the polacre in 45 kn went astern for 1,148 seconds
    from then with nothing said (the reader of the lateen words' follow-up, its first should)."""
    from freesail.evolutions.scripts import lets_her_pay_off  # local import to avoid a cycle

    marks = ship.extra.get(KEPT)
    seen = ship.extra.get(SEEN)
    if not isinstance(marks, dict) or not isinstance(seen, dict):
        return
    vocab: Vocabulary | None = None
    for sid in list(marks):
        sail = ship.sails.get(sid)
        rec = seen.get(sid)
        if sail is None or not isinstance(rec, dict):
            continue
        split = sail.state is SailState.BLOWN_OUT  # said once: the runner forgets it this second
        dire = _strain_lines(ship, sid)["dire"]
        if not split and (not sail.is_set or dire is None or dire == rec.get("dire")):
            continue
        rec["dire"] = dire
        name = _name(ship, sail)
        others = [sl for sl in _staying(ship) if sl is not sail]
        out = lets_her_pay_off(ship) if sid in her_last_forward(ship, [sail, *others]) else ""
        gripes = f"she will gripe without it{f'; {out}' if out else ''}."
        if split:
            if out:
                ship.note("notable", "sail.kept_jib", f"The {name} has split: {gripes}", sid)
            continue
        if _handed_by_begun_work(ship, sid):
            # work the hands are at is taking it in with the rest (`lie a-try`'s shortening of
            # sail): no take in of its own is given to wait behind that work and to find, when
            # its turn comes, the jib in the gear (package 133, carried fault 31)
            ship.note(
                "notable",
                "sail.kept_jib",
                f"Taking in the {name} before it goes: {gripes}",
                sid,
            )
            continue
        if not _work_on(ship, sid):
            vocab = vocab or load_vocabulary()
            runner = ship.extra.get("evolutions")
            try:
                if runner is not None and hasattr(runner, "ahead"):
                    # before work that has not begun (a `lie a-try` waiting its turn holds the
                    # jib with every sail it will hand): the jib does not stand past its dire
                    # line for that work's wait (package 133, carried fault 31)
                    with runner.ahead():
                        _run(ship, f"take in the {name}", vocab)
                else:
                    _run(ship, f"take in the {name}", vocab)
            except OrderError as e:
                ship.note(
                    "notable",
                    "sail.kept_jib",
                    f"The {name} is at its limit and is not taken in: {str(e).rstrip('.')}.",
                    sid,
                )
                continue
        doing = f"Taking in the {name}" if _hands_on(ship, sid) else f"The {name} is to be taken in"
        ship.note("notable", "sail.kept_jib", f"{doing} before it goes: {gripes}", sid)


def _handed_by_begun_work(ship: Ship, sail_id: str) -> bool:
    """Whether work the hands are at, other than the sail's own, is taking it in with others:
    `lie a-try` shortening sail (`LieATryScript.handed`, in its `hand_sails` phase)."""
    runner = ship.extra.get("evolutions")
    for inst in getattr(runner, "instances", None) or ():
        script = getattr(inst, "script", None)
        if getattr(inst, "waiting", True) or getattr(inst, "paused", False) or script is None:
            continue
        if getattr(script, "phase", None) == "hand_sails" and any(
            getattr(sl, "id", None) == sail_id for sl in getattr(script, "handed", None) or ()
        ):
            return True
    return False


def kept_jib_strain_words(ship: Ship, subject: str | None, text: str) -> str:
    """A kept jib's strain line as the log has it (package 133, carried fault 31): the strain's
    own warning ends ": take in the jib." for a jib `shorten sail` left on her
    (`physics.strain`, which reads that she is kept and not what the deck is doing, and is not
    changed); where that order is given already the log does not advise it again: ": the hands
    are taking it in." with hands on it, ": it is to be taken in." where the take in waits.
    Any other line is returned as it came."""
    marks = ship.extra.get(KEPT)
    sail = ship.sails.get(subject) if subject else None
    if not isinstance(marks, dict) or subject not in marks or sail is None:
        return text
    tail = f": take in the {_name(ship, sail)}."
    if not text.endswith(tail):
        return text
    if _handed_by_begun_work(ship, subject) or _hands_on(ship, subject):
        return text[: -len(tail)] + ": the hands are taking it in."
    if _work_on(ship, subject):
        return text[: -len(tail)] + ": it is to be taken in."
    return text


def _hands_on(ship: Ship, sail_id: str) -> bool:
    """Whether the hands are at the work on this sail: begun, and neither waiting (for hands or
    its turn) nor held by a belay or a post (`Runner._hold`)."""
    runner = ship.extra.get("evolutions")
    return any(
        getattr(inst, "subject_id", None) == sail_id
        and not getattr(inst, "waiting", True)
        and not getattr(inst, "paused", False)
        for inst in getattr(runner, "instances", None) or ()
    )


def forget_kept_jibs(ship: Ship) -> None:
    """Once a tick, from the runner: a kept jib no longer set (taken in, blown out, carried
    away with its stay) is forgotten, so that it is kept afresh if it is set again."""
    marks = ship.extra.get(KEPT)
    if not isinstance(marks, dict):
        ship.extra.pop(KEPT, None)
        ship.extra.pop(SEEN, None)
        return
    seen = ship.extra.get(SEEN)
    for sid in list(marks):
        sail = ship.sails.get(sid)
        if sail is None or not sail.is_set:
            marks.pop(sid)
            if isinstance(seen, dict):
                seen.pop(sid, None)
    if not marks:
        ship.extra.pop(KEPT, None)
        ship.extra.pop(SEEN, None)


def replaced_by_storm_canvas(ship: Ship) -> set[str]:
    """The sails `set the storm staysails` would take in or shift, said before it is run: for
    each storm staysail not set, the sail bent in its place (`_in_its_place`, the
    fore-and-after's jib shifted for her storm jib) and what it replaces as it is set
    (`_replaced`). A jib among them is not left on her (package 125, D; `shortening_plan`)."""
    out: set[str] = set()
    for i, storm in enumerate(storm_staysails(ship)):
        if storm.is_set:
            continue
        rival = _in_its_place(ship, storm)
        if rival is not None and storm.state is SailState.UNBENT:
            out.add(rival.id)
        out.update(sl.id for sl in _replaced(ship, storm, i == 0))
    return out


def _after_sail_lines(ship: Ship) -> list[str]:
    """The after sail reduced with the head sail by the reefs the topsails will have when
    this `shorten sail` has taken its own (Luce 1884, ch. XXIX, 'Reducing Sail to a Gale',
    p. 476: "As the wind freshens, take a second reef in the topsails, and a single reef in
    the courses. The wind increasing, to take a third reef ... To Haul up and Furl the
    Mainsail"; the spanker is not set again there but reefed "if additional after-sail is
    required"): with the second reef the courses reefed, in any rig with topsails; with the
    third, in a ship or a brig (`physics.sails._square_rigged`), the mainsail hauled up and
    the spanker taken in. In the captain's trials the frigate under her courses, three
    reefs and the spanker, the jib in, came to against a hard-over helm every two minutes
    for two hours.

    The lead's ruling 4 of 2026-11-06 (package 75, B3.4): the courses' reef is kept for a
    fore-and-after with topsails as for a ship (a schooner's fore course; the *Neufchatel*
    on 28 December under a double-reefed foresail and a closely reefed mainsail, Cobb
    p. 95), and only the after take-ins, the aftermost course's and the driver's
    (`after_gaff_sails`), are a square-rigged ship's. So a fore-and-after has no sail taken
    in by this list, and her gaff or boom mainsail, her driving sail, is neither taken in
    nor reefed by it; a course, on whatever mast, is reefed once as any rig's with topsails
    (the polacre probe's main course, which is her mainsail, among them). A course with no
    reef bands is not named, as before the ruling.

    Beside ruling 4: a boomless gaff sail on a mast that crosses a course (the *Neufchatel*'s
    fore gaff sail abaft her fore course, `scripts.gaff_sails_beside_a_course`) is not named by
    this list at any reef; she hands it when she lies a-try (`LieATryScript`), as Cobb has her
    take it in (1841 p. 79). The owner's ruling for the lead of 2026-11-08 (package 75, B2c):
    B2b had it taken in with the topsails' second reef, and the rigs in memory with one griped up
    with the helm hard over once the jib was in, as she did."""
    from freesail.evolutions.scripts import after_gaff_sails
    from freesail.physics.sails import _square_rigged

    square = _square_rigged(ship)
    topsails = [
        sl
        for sl in ship.sails.values()
        if sl.cls == "square"
        and sl.is_set
        and ship.yard_of(sl) is not None
        and getattr(ship.parent_of(ship.yard_of(sl)), "cls", "") == "topmast"
    ]
    if not topsails:
        return []
    reefs = max(min(sl.reefs + 1, sl.reef_bands) for sl in topsails)
    lines: list[str] = []
    courses = [ship.sails[sid] for sid in ship.groups.get("courses") or [] if sid in ship.sails]
    courses = [sl for sl in courses if sl.is_set]
    aftermost = min(courses, key=lambda sl: sl.x_m) if square and len(courses) > 1 else None
    if reefs >= 3 and aftermost is not None:
        lines.append(f"take in the {_name(ship, aftermost)}")
        courses = [sl for sl in courses if sl is not aftermost]
    if reefs >= 2:
        for sl in courses:
            if sl.reefs < sl.reef_bands:
                lines.append(f"reef the {_name(ship, sl)}, one reef")
    if reefs >= 3 and square:
        for sl in after_gaff_sails(ship):
            if sl.is_set:
                lines.append(f"take in the {_name(ship, sl)}")
    return lines


def true_wind_kn(ship: Ship) -> float | None:
    """The true wind's mean speed at the ship, knots, as the World last gave it to her
    (`ship.extra["true_wind"]`), or None."""
    wind = ship.extra.get("true_wind_kn")
    return float(wind) if isinstance(wind, int | float) else None


__all__ = [
    "HEAD_SAIL_IN_RATIO",
    "SET_SQUARE_SAIL_LINE",
    "SQUARE_SAIL_LINE",
    "STORM_CANVAS_KN",
    "STORM_VERBS",
    "keep_storm_canvas",
    "listed_lines",
    "set_storm_staysails",
    "shorten_sail_lines",
    "storm_staysails",
    "true_wind_kn",
    "units",
]
