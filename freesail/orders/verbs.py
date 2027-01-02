"""The verb table (spec §8.2): what each parsed order does to the ship.

Three kinds of verb live here:

- **Level 1 sail and yard verbs** (`set`, `take in`, `furl`, `reef`, `shake
  out`, `brace`, `square`, `back`, `trim`) and the **whole-ship evolutions**
  (`tack ship`, `wear ship`, `heave to`, `fill away`) start an evolution
  through the runner kept in `ship.extra["evolutions"]` (package 7). The
  verb and the sail's class pick the evolution id from `vocabulary.yaml`
  (`set` + `square` = `set_square`). A group object starts one evolution per
  member; if some fail, the rest still start and the failures are reported
  in the log text. `scandalise` is in the table only to be refused.
  Milestone 3 adds the sail verbs `bend`, `unbend`, `shift` and `goose wing`
  on the same path, `rig out` and `rig in` for a studding sail boom (or the
  studding sail it carries), and whole-ship orders (`send down the topgallant
  masts`, `strike the topmasts`, `box haul`, `lie a try`, `scud`, `back and
  fill`, `loose sails to dry`, `furl all` and the rest) on the tack's path.
- **Level 0 line verbs** (`haul`, `ease`, `check`, `let go`, `belay`, and
  `sheet home` on a sail) act on the part at once: a brace shifts its yard's
  angle by five degrees, a sheet of a fore-and-aft sail takes in or gives a
  fathom of its fall, which moves the sail by the boom's geometry (package
  32e: the sheet holds the trim, `evolutions/trim.py`), a halyard (or any
  other line) shifts its hoist by a tenth; `home` or `aft` takes it all the
  way. A sheet hauled `to windward` holds its sail aback; `let fly` lets it
  run and the sail flogs; `draw <the sail>` lets it draw again. `trim the
  <sail>` is an evolution on the sheet with hands and time.
- **Helm verbs** (`steer`, `come up`, `bear away`, `keep her full`) set the
  helm targets in `ship.dyn` for the helmsman in the physics to follow; the
  **conning words** (`steady`, `meet her`, `right the helm`, `helm a-lee`,
  `helm a-weather`) speak to the helm itself, her wheel or her tiller.

Each returns `(kind, log_text, data)` for the World to log, or raises
`OrderError` with a sentence saying why the order was not carried out.
"""

from __future__ import annotations

import math
from typing import Any

from freesail import units
from freesail.crew.model import number_words
from freesail.evolutions import scripts
from freesail.evolutions import trim as yard_trim
from freesail.evolutions.runner import (
    TAKEN_IN_FIRST,
    TURN_WAIT,
    TURN_WAIT_SEVERITY,
    PartyTooSmall,
    part_name,
)
from freesail.orders import crew as crew_orders
from freesail.orders import errors, resolve, storm, sweeps, work
from freesail.orders.errors import OrderError
from freesail.orders.grammar import LATEEN_CLAUSE, LATEEN_OCCASION, LATEENS, Order
from freesail.orders.grammar import SAIL_ROOM_MARK as _GRAMMAR_SAIL_ROOM_MARK
from freesail.orders.vocabulary import Vocabulary, load_vocabulary
from freesail.physics.sails import BOWLINE_SLACK_ANGLE_DEG
from freesail.ship.graph import Ship
from freesail.ship.parts import (
    CATHARPIN_GAIN_DEG,
    HelmMode,
    Line,
    LineState,
    Sail,
    SailState,
    Spar,
    lower_yards,
    sync_catharpins,
)
from freesail.ship.stub import NoReadingOfTheWind

BRACE_STEP = units.deg_to_rad(5.0)  # one haul or ease on a brace
HOIST_STEP = 0.1  # one haul or ease on a halyard or any other line
# One haul or ease on a fore-and-aft sheet takes in or gives a fathom of the fall (package
# 32e); "two fathoms" two. The sail's angle follows by the sheet's geometry.
SHEET_TRIM_TOLERANCE = units.deg_to_rad(1.0)  # a sheet within this of its trim stands
SHIP_SUBJECT = "ship"  # the subject id given to the runner for tack, wear, heave to

Result = tuple[str, str, dict[str, Any]]


def execute(
    ship: Ship,
    order: Order,
    vocab: Vocabulary | None = None,
    skip: frozenset[str] = frozenset(),
    group: str | None = None,
) -> Result:
    """Carry out a parsed order. Group evolutions are expanded in `orders.handle`, not here.

    `skip` names parts to pass over in silence: the group expander uses it
    so that a sail listed twice ("set the plain sail", then "set the
    staysails") is set once. If nothing is left, NothingToDoError is raised.
    `group` is the work in words when the order is one line of a group
    evolution ("setting plain sail"); the runner writes one line for the
    group when the first of its evolutions must wait for hands.

    Given while her head is cast by her watch (`scripts.tend_lateen_cast`), an order that takes
    the helm, or changes a sail the cast holds, leaves the cast off and says so before its own
    answer (`scripts.leave_off_for_an_order`): obeyed, never taken and then undone. An order
    refused is refused in its words, and the cast goes on.
    """
    vocab = vocab or load_vocabulary()
    before = scripts.cast_marks(ship)
    kind, text, data = _execute(ship, order, vocab, skip, group)
    spec = vocab.verbs[order.verb]
    helm = spec.object in ("heading", "points") or order.verb in HELM_VERBS
    named = data.get("subjects") if kind != "evolution.started" else None  # work: `_begin`'s
    named = [i for i in named if isinstance(i, str)] if isinstance(named, list) else []
    left = scripts.leave_off_for_an_order(ship, before, helm, named)
    return kind, f"{left} {text}" if left else text, data


def _execute(
    ship: Ship, order: Order, vocab: Vocabulary, skip: frozenset[str], group: str | None
) -> Result:
    """`execute`'s orders, each carried out."""
    spec = vocab.verbs[order.verb]
    if (
        spec.object in ("heading", "points")
        or order.verb in HELM_VERBS
        or order.verb == "trim"
        or _under_way_only(vocab, order.verb)
    ):
        _not_riding(ship, order)  # the helm, the trim and the manoeuvres want her under way
    if order.verb in work.WORK_VERBS:
        return work.execute(ship, order, vocab)  # belaying work (package 29c)
    if order.verb in crew_orders.CREW_VERBS:
        _no_stray_modifiers(order, set())
        return crew_orders.CREW_VERBS[order.verb](ship, order)
    if order.verb in BRACE_VERBS:
        return _brace(ship, order, vocab, skip, group)
    if order.verb in storm.STORM_VERBS:
        _no_stray_modifiers(order, set())
        return storm.set_storm_staysails(ship, order, vocab)  # package 37p
    if order.verb in sweeps.SWEEP_VERBS:
        _no_stray_modifiers(order, set())
        return sweeps.execute(ship, order)  # package 90, A7
    if order.verb == "trim":
        return _trim(ship, order, vocab, skip, group=group)
    if order.verb == "sheet home":
        return _sheet_home(ship, order, vocab)
    if order.verb in REEVE_VERBS:
        return _reeve(ship, order, vocab)  # a parted line rove afresh or spliced (31b)
    if order.verb in BOOM_VERBS or (order.verb == "reef" and _names_bowsprit(ship, order)):
        # a studding sail boom rigged out or in; a running bowsprit rigged out or reefed
        # ("reef the bowsprit", package 32b), the evolution refusing a standing one in words
        return _boom_evolution(ship, order, vocab, skip, group)
    if order.verb in CATHARPIN_VERBS:
        return _catharpins(ship, order, vocab)
    if spec.object == "query":
        return _query(ship, order)
    if spec.object == "wreck":
        return _clear_wreck(ship, order, vocab)
    if order.verb == "let go" and order.verb_phrase == "clear away" and _names_no_line(ship, order):
        # "clear away the larboard studdingsail boom": a spar or a sail is cleared away as
        # a wreck; a line is let go, as "clear away the bowlines" always was (package 30b)
        return _clear_wreck(ship, order, vocab)
    if order.verb == "leave" or LATEEN_OCCASION in order.modifiers:
        return _lateen_practice(ship, order)  # package 90, A1b
    if order.verb == "shift" and _names_spars(ship, order):
        return _shift_spar(ship, order, vocab)
    if order.verb == "draw":
        return _draw(ship, order, vocab)  # a head sail let draw (package 32e)
    if spec.object == "sail":
        return _sail_evolution(ship, order, vocab, skip, group)
    if spec.object == "line":
        return _line_action(ship, order, vocab)
    if spec.object in ("heading", "points") or order.verb in HELM_VERBS:
        return _helm(ship, order)
    if order.verb in vocab.evolutions and isinstance(vocab.evolutions[order.verb], str):
        return _ship_evolution(ship, order, vocab)
    raise OrderError(f"'{order.verb}' is in the vocabulary but has no meaning yet.")


BRACE_VERBS = ("brace", "square", "back")  # "square the yards", "back the main topsail"
# The whole-ship evolutions a ship at anchor or aground is refused (`_not_riding`): the
# manoeuvres, which want her under way. Until package 37f every whole-ship order was
# refused there, twenty-six verbs with the helm's (the review of gate 5c's playtests,
# 5.8): `furl all sail`, `furl sails`, `square the yards` and `brace the yards square`
# were each answered "She is at anchor; ... must wait till she weighs", and the primer's
# own `at aground then furl all sail` was refused. Sail handed, furled or loosed to dry,
# yards squared or braced, the upper masts and yards sent down or swayed up, a wreck
# cleared and a line rove are a ship's work at anchor as at sea, and are taken.
UNDER_WAY_ONLY = frozenset(
    {
        "tack",
        "wear",
        "heave_to",
        "fill_away",
        "boxhaul",
        "box_off",
        "wear_short_round",
        "lie_a_try",
        "scud",
        "back_and_fill",
    }
)


def _under_way_only(vocab: Vocabulary, verb: str) -> bool:
    """Whether the verb is a manoeuvre, which a ship at anchor or aground is refused."""
    evo = vocab.evolutions.get(verb)
    return isinstance(evo, str) and evo in UNDER_WAY_ONLY


BOOM_VERBS = ("rig out", "rig in")  # a studding sail boom, or the studding sail on it
# The lower rigging (milestone 3b): one evolution per lower mast. True: swiftering in.
CATHARPIN_VERBS = {"swifter in the catharpins": True, "ease the catharpins": False}
# The modifier that reverses the head and after yards' trim (Fincham art. 96), set by
# the verb phrases "brace sharp up with the head yards sharper", "trim sails with the
# head yards sharper" (vocabulary.yaml, `phrase_modifiers`).
HEAD_YARDS_SHARPER = "head_sharper"
# Adjacent yards (spec 3b §5): however near two yards' lengths, the small trims of
# §2.2 always pass. Spec 3b §5's floor.
ADJACENT_YARD_FLOOR_DEG = 10.0
# Studding sail booms and the lee rigging (spec 3b §7). A boom rigged out on a yard braced
# up runs out beyond the yardarm that is braced aft, the lee one, and past this angle from
# square it lies against the lee topmast rigging and backstays. Judgement (spec 3b §7): the
# model has no spar collision to find it, and no source gives the angle; half a right angle,
# where the lee yardarm has come aft of the shrouds' spread. The weather boom points forward
# and is not fouled: Luce's weather studding sails are set a point free, with the yards
# braced up (Luce 1866 ch. XXIII, line 26509). The one hard rule of the studding sails.
BOOM_FOUL_BRACE_DEG = 45.0
# Sail verbs whose evolution is a script that works on the sail it is given
# (`params["sail"]`), and which make sense for a sail that is blown out.
SAIL_SCRIPT_VERBS = ("bend", "unbend", "shift")
# The grammar's words for which sail the sail room gives (spec 3b §6.3), passed to the script.
CANVAS_PARAMS = ("canvas_no", "heavy", "for")
# The grammar's mark that "for" was said after a canvas verb (package 90, A1a: `shift the
# mainsail for a new one` is the sail room's on a hull with a whole lateen, whose `shift the
# mainsail` shifts its yard round the mast). Read by the routing alone, never passed to a script.
SAIL_ROOM_MARK = _GRAMMAR_SAIL_ROOM_MARK
# The helm verbs with no heading or points after them: the conning words.
HELM_VERBS = (
    "keep her full",
    "steady",
    "meet her",
    "right the helm",
    "helm a lee",
    "helm a weather",
)


# ---------------------------------------------------------------------------
# The runner
# ---------------------------------------------------------------------------


def unsaid(runner: Any, text: str) -> str:
    """The runner's words for work an order started, for the order's own line: nothing where
    the runner said them in the log itself, as it says work queued behind other work
    (`Runner.start`, its `WAIT_SAID` mark), so that the wait is said once."""
    from freesail.evolutions.runner import WAIT_SAID

    return "" if getattr(runner, "__dict__", {}).get(WAIT_SAID) else text


def braces_only_wait(ship: Ship, started: list[dict[str, Any]]) -> str:
    """Why none of the braces an order started is yet manned, in words for the order's own line,
    or "" where the hands are at any of them (package 133, carried fault 27: `trim sails` given
    to a small watch setting plain sail was answered "Braced eight yards to the wind, ..." and
    the yards stood square fifty minutes; the lead's ruling of 2026-12-04: the line at the order
    says what was done, or that it waits and behind what, and "Braced" is said when they are
    braced, which the braces' own line does when the last is done). The reason is the runner's
    own, as it says a wait for hands ("the watch is setting the foresail")."""
    runner = ship.extra.get("evolutions")
    yards = {x["subject"] for x in started if x.get("evolution") == "brace"}
    braces = [
        i
        for i in getattr(runner, "instances", None) or ()
        if i.evo.id == "brace" and i.subject_id in yards
    ]
    if not braces or any(not i.waiting for i in braces):
        return ""
    for inst in braces:
        line = str(getattr(inst, "wait_line", "") or "")
        if line.startswith("Not hands enough on deck") and "; " in line:
            return "the braces wait for hands: " + line.split("; ", 1)[1].rstrip(".")
    return "the braces wait their turn, behind work the hands are still at"


def runner_of(ship: Ship) -> Any:
    """The evolution runner (package 7), or a sentence if none is fitted."""
    runner = ship.extra.get("evolutions")
    if runner is None:
        raise OrderError(
            "There is no one to work the ship yet: no evolution runner is fitted "
            "(ship.extra['evolutions'])."
        )
    return runner


def _no_stray_modifiers(order: Order, allowed: set[str]) -> None:
    """Reject modifiers that belong to another verb ('set the topsail sharp up')."""
    stray = [k for k in order.modifiers if k not in allowed and k != "heading_text"]
    if not stray:
        return
    words = {
        "brace_mode": f"'{order.modifiers.get('brace_mode')}' belongs with 'brace'",
        "round": "'brace round' is the order that swings the yards",
        "tack": "'on the ... tack' belongs with 'brace' or 'heave to'",
        "reefs": "a number of reefs belongs with 'reef' or 'shake out'",
        "close": "'close' belongs with 'reef'",
        "fathoms": "fathoms belong with 'haul' or 'ease'",
        "a_little": "'a little' belongs with 'haul' or 'ease'",
        "home": "'home' and 'aft' belong with 'haul'",
        "manner": "'handsomely' and 'roundly' belong with 'haul' or 'ease'",
        "afresh": "'afresh' belongs with 'reeve'",
        "heading": "a heading belongs with 'steer'",
        "points": "a number of points belongs with 'steer', 'come up' or 'bear away'",
        "brace_to": "'to ... points' belongs with 'brace' (the yards' angle with the keel)",
        "direction": "a direction belongs with 'steer'",
        "hands_from": (
            "a watch or a station is sent to work on a sail, a yard or the ship, not to this"
        ),
    }
    reasons = [words.get(k, f"'{k}' does not go with '{order.verb}'") for k in stray]
    raise OrderError(f"'{order.verb}' was understood, but {errors.join_names(reasons, 'and')}.")


# Groups said without 'the' in the group line: "setting plain sail".
UNCOUNTED_GROUPS = ("plain sail", "all sail")


def _group_label(verb: str, object_name: str, group: str | None) -> str:
    """The work in words for the runner's one line when a group must wait for hands:
    'setting plain sail', 'setting the topsails', 'bracing the yards'."""
    if group:
        return group
    from freesail.evolutions.runner import gerund

    first, _, rest = verb.partition(" ")
    doing = f"{gerund(first)} {rest}".strip()
    what = object_name if object_name in UNCOUNTED_GROUPS else f"the {object_name}"
    return f"{doing} {what}"


def _hands_params(
    ship: Ship, order: Order, evolution_ids: list[str], group: str | None
) -> tuple[dict[str, Any], crew_orders.WatchCall | None]:
    """The params every evolution of this order carries for the hands: the group
    label when there are several, and the hands selector (turning a watch up)."""
    params, call = crew_orders.take_hands_from(ship, order, evolution_ids)
    if group is not None and len(evolution_ids) > 1 and crew_orders.crew_of(ship) is not None:
        params["group"] = group  # without a crew nothing waits for hands: milestone 2's params
    return params, call


def _refused(name: str, e: OrderError) -> str:
    """One part's refusal for the order's line: 'the fore royal: the yard is sent down'.
    A party too small for the work names the work itself, and stands alone (package
    29c): 'The idlers are four; reefing the mainsail wants ten. ...'."""
    if isinstance(e, PartyTooSmall):
        return str(e)
    return f"{name}: {e}"


def _settle_call(ship: Ship, call: crew_orders.WatchCall | None, started: bool) -> None:
    """A watch turned up for this order keeps coming if the order stands, else goes below."""
    if call is None:
        return
    if started:
        crew_orders.commit(ship, call)
    else:
        call.cancel()


# ---------------------------------------------------------------------------
# Level 1: sails
# ---------------------------------------------------------------------------


def _sail_evolution(
    ship: Ship,
    order: Order,
    vocab: Vocabulary,
    skip: frozenset[str] = frozenset(),
    group: str | None = None,
) -> Result:
    verb = order.verb
    allowed = {"reefs", "close", "manner"} if verb in ("reef", "shake out") else {"manner"}
    allowed.add("hands_from")
    if verb in SAIL_SCRIPT_VERBS:
        allowed |= set(CANVAS_PARAMS)  # which sail from the sail room (spec 3b §6.3)
        allowed.add(SAIL_ROOM_MARK)  # "for" said (package 90, A1a)
    _no_stray_modifiers(order, allowed)
    res = resolve.resolve(ship, order.object or "", order.side_word, verb)
    mapping: dict[str, str] = vocab.evolutions.get(verb, {})
    if verb == "furl":
        # a jib, a staysail or a studding sail (the water sail among them), which is not
        # furled on a spar, is handed and stowed: `furl` takes it in, as the captain means
        # (package 37l; the review of gate 5c's playtests, G17: "furl the jibs" was
        # answered "take it in"); a gaff sail keeps its refusal, which names its own words
        take_in = vocab.evolutions.get("take in", {})
        handed = {c: take_in[c] for c in FURLED_AS_TAKEN_IN if c in take_in}
        mapping = {**handed, **mapping}
    params = _sail_params(order)
    # "for" a sail said (the grammar's mark): the sail room's, never a whole lateen's shift
    sail_room = bool(order.modifiers.get(SAIL_ROOM_MARK))

    sails: list[Sail] = []
    for pid in res.ids:
        part = ship.parts[pid]
        if isinstance(part, Sail):
            if pid not in skip:
                sails.append(part)
            continue
        raise errors.wrong_kind(
            verb,
            resolve.display_name(ship, pid),
            _what(ship, part),
            "sails",
            _sail_hint(ship, part),
        )

    if verb == "set" and len(sails) > 1:
        # a fore-and-after from rest who must pay off for the course steered: her head sails
        # first, her after sail last and held till she has paid off (`scripts.
        # sail_order_to_pay_off`, the runner holding it; package 133, carried fault 29). Empty
        # sets, and the sails as they were listed, wherever that rule does not hold.
        heads, after = scripts.sail_order_to_pay_off(ship, [sl.id for sl in sails])
        if heads or after:
            sails = sorted(
                sails, key=lambda sl: 0 if sl.id in heads else 2 if sl.id in after else 1
            )
    if group is not None and verb in ("reef", "shake out"):
        # a group's reef passes over a sail set flying (package 57): it is never reefed,
        # and `shorten sail` takes it in whole by its own line
        sails = [sail for sail in sails if not sail.flying]
    if not sails:
        raise errors.NothingToDoError(f"Every sail of the {res.name} was already ordered.")
    # a suit shifted for another, each sail named with the one bent for it (package 90, A8)
    bend_for: dict[str, str] = {}
    bending: list[Sail] = []
    if verb == "shift" and params.get("for"):
        suit = _a_suit_for_another(ship, sails, str(params["for"]))
        if suit:
            sails, bend_for = [old for old, _ in suit], {old.id: new.id for old, new in suit}
    elif verb == "set":
        suit = _shifted_to_be_set(ship, sails)
        bend_for = {old.id: new.id for old, new in suit}
        bending = _set_when_shifted(ship, sails) if suit else []
        rest = [sl for sl in sails if sl.id not in bend_for.values() and sl not in bending]
        shifted = [old for old, _ in suit]
        # those she has only to set go up first where she stands under no other than those to be
        # shifted, which wait for them (`scripts.ShiftScript.holds`)
        stands = [sl for sl in ship.sails.values() if sl.is_set]
        sails = rest + shifted if stands and all(s in shifted for s in stands) else shifted + rest
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    failed: list[str] = []
    failed_ids: list[str] = []
    # a take-in or a furl countermands the setting of its sail in hand or waiting: belayed first,
    # said once; a sail it leaves furled is done, one half set is taken in from where it is
    countermanded = (
        _countermand_the_set(ship, sails, verb, vocab)
        or _countermand_the_taking_in(ship, sails, verb, vocab)
        or _countermand_the_shifts(ship, sails, verb)
    )
    if verb in ("take in", "furl"):
        _left_in_by_their_shifts(ship, sails)
    checks = {
        sail.id: None
        if verb == "set" and sail.id in bend_for
        else _sail_check(ship, sail, verb, order, mapping, vocab)
        for sail in sails
    }
    belayed_words = ""
    if countermanded:
        from freesail.orders.work import _line as belay_line

        belayed_words = belay_line("belay", countermanded)
        # done where the belay leaves it as the order would: furled for a take-in or a furl, and
        # set for a set whose taking-in it countermanded (the lead's nudge 105)
        done = SailState.SET if verb == "set" else SailState.FURLED
        done_ids = {b["subject"] for b in countermanded if ship.sails[b["subject"]].state is done}
        sails = [sl for sl in sails if sl.id not in done_ids]
        if not sails or all(checks[sl.id] for sl in sails):
            # nothing left to take in (the rest furled already): the countermand is the order's
            # whole work and its line
            data = {
                "verb": verb,
                "level": 1,
                "object": res.name,
                "side": res.side,
                "subjects": sorted(done_ids),
                "belayed": countermanded,
                "failed": [],
            }
            return _countermand_said(ship, group, belayed_words, countermanded, data)
        ship.note("notable", "work.belayed", belayed_words, None, {"belayed": countermanded})
        checks = {sail.id: checks[sail.id] for sail in sails}
    if all(checks.values()):
        # Nothing to start: refuse on the merits before asking for the runner.
        reasons = [r for r in checks.values() if r]
        if len(reasons) == 1:
            raise OrderError(reasons[0][0].upper() + reasons[0][1:].rstrip(".") + ".")
        said = _all_in_place(ship, verb, sails)
        if said:
            raise OrderError(said)
        raise OrderError(f"Nothing done: {errors.sentence_list(reasons)}.")
    runner = runner_of(ship)
    to_start = [sail for sail in sails if not checks[sail.id]]
    extra, call = _hands_params(
        ship,
        order,
        [
            scripts.SHIFT_SAIL
            if sail.id in bend_for
            else mapping[evolution_key(sail, mapping, sail_room, ship)]
            for sail in to_start
        ],
        _group_label(verb, res.name, group) if len(to_start) > 1 else None,
    )
    params.update(extra)
    for sail in sails:
        reason = checks[sail.id]
        if reason:
            failed.append(reason)
            failed_ids.append(sail.id)
            continue
        p = dict(params)
        if sail.id in bend_for:
            evo = scripts.SHIFT_SAIL
            p |= {"sail": sail.id, "for": bend_for[sail.id]}
            if verb == "set":
                p[scripts.AND_SET] = True
        else:
            evo = mapping[evolution_key(sail, mapping, sail_room, ship)]
        if verb in SAIL_SCRIPT_VERBS:
            p["sail"] = sail.id
        if verb == "shake out" and order.modifiers.get("close"):
            p["reefs"] = sail.reefs
        if verb == "reef" and order.modifiers.get("close"):
            p["reefs"] = sail.reef_bands - sail.reefs  # every band still out: close reefed
        first_words = ""
        if verb == "set" and sail.id not in bend_for:
            try:
                here = frozenset(st["subject"] for st in started)
                first, first_words = _taken_in_first(ship, sail, vocab, skip, group, here)
            except OrderError as e:
                failed.append(str(e))
                failed_ids.append(sail.id)
                continue
            if first:
                p[TAKEN_IN_FIRST] = first
        # its wait kept from the runner's line only where a sail is taken in first and the wait is
        # said below; every other sail order begins its work by the call it always made, so that a
        # runner of the old form (`start(ship, evolution, subject, params)`) still serves it
        kept = {"say_wait": False} if first_words else {}
        try:
            line = runner.start(ship, evo, sail.id, p, **kept)
        except OrderError as e:
            failed.append(_refused(resolve.the(ship, sail.id), e))
            failed_ids.append(sail.id)
            continue
        if first_words:
            # its wait said in its own words, at the order and once: what is taken in first and
            # why (the runner's "will follow" line names the work and not the why)
            mark = {TURN_WAIT: True}
            ship.note(TURN_WAIT_SEVERITY, "evolution.waiting", first_words, sail.id, mark)
            line = ""
        texts.append(unsaid(runner, line))
        started.append({"evolution": evo, "subject": sail.id, "params": p})
    _settle_call(ship, call, bool(started))

    if not started and countermanded:
        # the setting belayed and nothing begun: the belay is the order's line, with what was not
        # done, and its note (made when work was still to begin) is not said again
        notes = getattr(ship, "notes", None)
        if isinstance(notes, list):
            notes[:] = [n for n in notes if not (n[1] == "work.belayed" and n[2] == belayed_words)]
        not_done = " Not done: " + "; ".join(f.rstrip(".") for f in failed) + "." if failed else ""
        data = {
            "verb": verb,
            "level": 1,
            "object": res.name,
            "side": res.side,
            "subjects": [b["subject"] for b in countermanded],
            "belayed": countermanded,
            "failed": failed,
        }
        if group is not None:
            # within a group's order, the belay is said by its own line (`_countermand_said`)
            # and what was not done by the group's
            data["failed"] = failed
            return _countermand_said(ship, group, belayed_words, countermanded, data, not_done)
        return "work.belayed", belayed_words + not_done, data
    if not started:
        if len(failed) == 1:
            raise OrderError(failed[0][0].upper() + failed[0][1:].rstrip(".") + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = _summarise(ship, verb, res.name, started, texts, failed)
    if bending:
        from freesail.evolutions.runner import part_name  # local import to avoid a cycle

        names = errors.join_names([f"the {part_name(ship, sl.id)}" for sl in bending], "and")
        said = f"{names[0].upper()}{names[1:]} will be set when it is bent."
        ship.note("notable", "evolution.waiting", said, bending[0].id)
    data = {
        "verb": verb,
        "level": 1,
        "object": res.name,
        "side": res.side,
        "subjects": [s["subject"] for s in started],
        "evolutions": started,
        "failed": failed,
        "failed_subjects": failed_ids,
    }
    return "evolution.started", text, data


# The classes of sail that `furl` takes in (package 37l): handed and stowed, not furled on
# a spar. A lug comes down on deck with its yard and is stowed there (package 43b); a sail
# set flying is sent down whole (package 57). A settee, the lug furled on its yard aloft, has
# a furl of its own, which `evolution_key` finds before the lug's take-in (package 75).
FURLED_AS_TAKEN_IN = ("jibheaded", "studding", "lug", "flying")


def evolution_key(
    sail: Sail, mapping: dict[str, Any], sail_room: bool = False, ship: Ship | None = None
) -> str:
    """The key a sail verb's evolution is found by: 'settee' for a settee where the verb has
    an evolution of its own for it (set, take in, furl, dip: package 75,
    docs/design/Design-ShipsEngineExtensions.md §5.2), 'flying' for a sail set flying where
    the verb has one for it (set, take in: package 57), else the sail's class. So a settee is
    reefed, its reef shaken out, its sheet trimmed, and it is bent, unbent and shifted as the
    lug it is (D42(a), D45(a)); and `furl`, whose mapping takes a lug in, finds its own row
    first (furled aloft on its yard).

    Package 90, A1a (Design-Package90-Engine.md §2.3 item 3a; the lead's ruling of 2026-11-18):
    'whole_lateen' for a whole lateen (a lateen with `dipping`, `scripts.is_whole_lateen`) where
    the verb has that row, `shift` and `dip`, which shift its yard round its mast
    (`change_lateen`); unless the order said "for" a sail (`sail_room`, the grammar's mark:
    `shift the mainsail for a new one`), which replaces it from the sail room by its class as
    before. Every other lateen, the 64's and the 74's mizzen course among them, by its class.

    Package 90, A6: 'pole' for a square sail above a pole mast's lower yard (`Ship.on_pole`,
    read where the ship is given) where the verb has that row, `take in` and `furl`: lowered
    onto the yard below and furled from it."""
    if sail.settee and "settee" in mapping:
        return "settee"
    if ship is not None and "pole" in mapping and ship.on_pole(sail):
        return "pole"
    if not sail_room and "whole_lateen" in mapping and scripts.is_whole_lateen(sail):
        return "whole_lateen"
    return "flying" if sail.flying and "flying" in mapping else sail.cls


def _bent_for(ship: Ship, sail: Sail) -> Sail | None:
    """The sail bent in this one's place, or None."""
    return next(
        (
            other
            for other in ship.sails.values()
            if other is not sail
            and other.state is not SailState.UNBENT
            and scripts._in_each_others_place(sail, other)
        ),
        None,
    )


def _in_their_turn(pairs: list[tuple[Sail, Sail]]) -> list[tuple[Sail, Sail]]:
    """Each sail to be unbent and the one to be bent for it, in the order a ship of lateens shifts
    them (package 90, A8): her largest first, to smaller ones for her relief, and to larger ones
    because the small mainsail alone has not the drive to keep way on her in a moderate breeze
    while her foresail is off; but any that are in before those she stands under."""
    return sorted(pairs, key=lambda pair: (pair[0].is_set, -pair[0].area_m2))


def _a_suit_for_another(ship: Ship, named: list[Sail], wanted: str) -> list[tuple[Sail, Sail]]:
    """`shift the lateens for the small lateens`, and back again (package 90, A8): each sail bent
    and the one of the suit wanted that is bent in its place, in the order they are shifted. Empty
    where the words wanted name one sail or none, which are the script's to read as before."""
    words = wanted.split()
    bare = " ".join(words[1:]) if words[:1] in (["large"], ["great"], ["big"], ["whole"]) else ""
    for phrase in (wanted, bare):
        try:
            ids = resolve.resolve(ship, phrase, None, "shift").ids if phrase else []
        except OrderError:
            continue
        suit = [ship.sails[i] for i in ids if i in ship.sails]
        if len(suit) < 2:
            continue
        pairs = [(old, new) for new in suit if (old := _bent_for(ship, new)) is not None]
        asked = {sl.id for sl in named}
        if not any(asked & {old.id, new.id} for old, new in pairs):
            if all(new.state is not SailState.UNBENT for new in suit):
                raise OrderError(f"The {' '.join(words)} are bent already.")
            continue
        return _in_their_turn([p for p in pairs if asked & {p[0].id, p[1].id}])
    return []


def _set_when_shifted(ship: Ship, sails: list[Sail]) -> list[Sail]:
    """Of sails ordered set, those being bent in another's place now that were to be left furled as
    that other was: set when they are bent (package 90, A8), so that the next shift does not find
    her under none."""
    runner, found = ship.extra.get("evolutions"), []
    for inst in getattr(runner, "instances", None) or ():
        target = getattr(inst.script, "target", None) if inst.evo.id == scripts.SHIFT_SAIL else None
        if target is not None and target in sails:
            inst.params[scripts.AND_SET] = True
            inst.script.set_it_too()
            found.append(target)
    return found


def _shifted_to_be_set(ship: Ship, sails: list[Sail]) -> list[tuple[Sail, Sail]]:
    """Of sails ordered set together, those that lie in the sail room with a smaller lateen bent in
    their place, in a ship of whole lateens with no reef (package 90, A8): `set plain sail` shifts
    the small lateens for them, as it would shake nothing out. Refused before, with "the fore
    lateen is unbent; there is no sail on the yard. Bend one first", she stayed under her small
    lateens for good once a captain by the rules had shortened sail."""
    from freesail.orders import storm

    if len(sails) < 2 or not storm.whole_lateens_unreefed(ship):
        return []
    lying = {sl.id for sl in storm.in_place_spares(ship, sails)} - storm._in_hand(ship)
    pairs = [(_bent_for(ship, sl), sl) for sl in sails if sl.id in lying]
    busy = storm._in_hand(ship)
    return _in_their_turn([(old, new) for old, new in pairs if old and old.id not in busy])


def _sail_params(order: Order) -> dict[str, Any]:
    params: dict[str, Any] = {}
    if order.verb in SAIL_SCRIPT_VERBS:
        params.update({k: order.modifiers[k] for k in CANVAS_PARAMS if k in order.modifiers})
    if order.verb in ("reef", "shake out"):
        params["reefs"] = int(order.modifiers.get("reefs", 1))
        if order.modifiers.get("close"):
            params["close"] = True
    return params


def _countermand_said(
    ship: Ship,
    group: str | None,
    words: str,
    belayed: list[dict[str, Any]],
    data: dict[str, Any],
    not_done: str = "",
) -> Result:
    """The countermand is said once, notable, by whatever order made it: given alone, it is the
    order's own line (`work.belayed`, its reply); within a group's order (`shorten sail`, `take in
    all sail`), a line of its own, since the group's line is routine and is not written at all
    when nothing in it failed (the World leaves a started order's line to the runner), and its
    part of the group's line is nothing. Before, within a group it was folded into the group's
    routine line, or said nowhere: the bilander's `shorten sail`, her sails ending otherwise with
    no line to say why."""
    if group is None:
        return "work.belayed", words + not_done, data
    ship.note("notable", "work.belayed", words, None, {"belayed": belayed})
    return "evolution.started", not_done.strip(), data


def _taken_in_first(
    ship: Ship,
    sail: Sail,
    vocab: Vocabulary,
    skip: frozenset[str] = frozenset(),
    group: str | None = None,
    here: frozenset[str] = frozenset(),
) -> tuple[list[str], str]:
    """The sails that do not stand on her mast with the sail to be set and are standing, or being
    set, now (`scripts.stands_apart`: the tartane's tréou and her great lateen, Forfait 1788
    p. 124; the lead's nudge 90): each taken in first, by its own take-in order, its setting
    countermanded where it is going up, and the set to wait behind it (`TAKEN_IN_FIRST`). Returns
    their ids and the set's one wait line, said at the order ("The mainsail taken in first, for
    the tréou does not stand with it on her mast; the tréou is set when it is in."). Refused,
    with the way out, where one cannot be taken in;
    and where the same order sets it, by an earlier line of its group (`skip`) or as an earlier
    sail of its own (`here`): the first named stands, so that `all sail` keeps the great lateen
    and does not set the tréou, however her file's groups list them (her builder's)."""
    from freesail.orders.grammar import parse

    runner = ship.extra.get("evolutions")
    sets = set(vocab.evolutions.get("set", {}).values())
    going_up = {i.subject_id for i in getattr(runner, "instances", None) or () if i.evo.id in sets}
    others = [
        sl
        for sl in scripts.stands_apart(ship, sail)
        if sl.state in scripts.STANDING_STATES or sl.id in going_up
    ]
    if not others:
        return [], ""
    name = f"the {part_name(ship, sail.id)}"  # as the runner's lines name it
    ids: list[str] = []
    said: list[str] = []
    for other in others:
        theirs = f"the {part_name(ship, other.id)}"
        if (group is not None and other.id in skip) or other.id in here:
            raise OrderError(f"{name}: it does not stand with {theirs} on her mast")
        try:
            kind, text, data = _sail_evolution(
                ship, parse(ship, f"take in {other.id}", vocab), vocab
            )
        except OrderError as e:
            # the way out is the take-in's own refusal's (a wreck cut away, the spar shifted)
            why = str(e).rstrip(".")
            why = why[:1].lower() + why[1:] if why.startswith(("The ", "A ")) else why
            raise OrderError(
                f"{name} does not stand with {theirs} on her mast, and {theirs} cannot be taken "
                f"in: {why}; then set {name}"
            ) from None
        if kind == "work.belayed":
            # its setting belayed before any of it was loosed: nothing to take in, the belay its
            # whole work, said as its own line, and nothing to wait for; the belay's words alone,
            # not the take-in's "Not done: ... there is nothing to take in." (nudge 107)
            from freesail.orders.work import _line as belay_line

            words = belay_line("belay", data["belayed"])
            ship.note("notable", "work.belayed", words, other.id, {"belayed": data["belayed"]})
            continue
        ids.append(other.id)
        said.append(theirs)
    if not said:
        return [], ""
    first = errors.join_names(said, "and")
    it, is_in = ("it", "it is") if len(said) == 1 else ("them", "they are")
    return ids, (
        f"{first[0].upper()}{first[1:]} taken in first, for {name} does not stand with {it} on "
        f"her mast; {name} is set when {is_in} in."
    )


def _countermand_the_set(
    ship: Ship, sails: list[Sail], verb: str, vocab: Vocabulary
) -> list[dict[str, Any]]:
    """A take-in or a furl given while the setting of its sail is in hand or waiting belays that
    setting (`Runner.belay`, the captain's own belay): the later order countermands the earlier,
    and returns what was belayed and how it was left, for one line ("Belayed setting the main
    topsail; nothing done, it was waiting for hands."). Before, a furled sail whose set was
    waiting was refused as "already furled" and its set then went on, and one being loosed was
    taken in only after it was set: the brig in a gale, `take in all sail` given while `set
    plain sail` was going up, stood under her main topsail, topgallants and spanker."""
    if verb not in ("take in", "furl"):
        return []
    runner = ship.extra.get("evolutions")
    instances = list(getattr(runner, "instances", None) or [])
    if not instances:
        return []
    sets = set(vocab.evolutions.get("set", {}).values())
    ids = {sl.id for sl in sails}
    setting = [i for i in instances if i.evo.id in sets and i.subject_id in ids]
    if not setting:
        return []
    return runner.belay(ship, setting)


def _countermand_the_shifts(ship: Ship, sails: list[Sail], verb: str) -> list[dict[str, Any]]:
    """A set given while the shift of its sail for a smaller waits its turn belays that shift
    (package 90, A8): the later order countermands the earlier, as above. Before, `set plain sail`
    in the midst of her shortening left two orders waiting for each lateen, and one of them set the
    large mizen beside the small. One begun goes on, and is said (`_sail_check`)."""
    if verb != "set":
        return []
    waiting = [i for i in scripts.lateen_shifts(ship) if i.waiting and i.subject in sails]
    return ship.extra["evolutions"].belay(ship, waiting) if waiting else []


def shifts_to_larger(ship: Ship) -> list[Any]:
    """The work on hand that shifts a small lateen for a large one, begun or waiting."""
    larger = []
    for inst in scripts.lateen_shifts(ship):
        target = scripts._sail_named(ship, inst.params.get("for"))
        if target is not None and target.area_m2 > inst.subject.area_m2:
            larger.append(inst)
    return larger


def call_off_shifts_to_larger(ship: Ship) -> list[dict[str, Any]]:
    """`shorten sail` given while small lateens wait their turn to be shifted for the large ones:
    those shifts belayed (package 90, A8)."""
    waiting = [i for i in shifts_to_larger(ship) if i.waiting]
    return ship.extra["evolutions"].belay(ship, waiting) if waiting else []


def _left_in_by_their_shifts(ship: Ship, sails: list[Sail]) -> None:
    """A lateen brailed up while another is shifted, ordered taken in: it is not set again with that
    one (package 90, A8), and the deck is told so."""
    for inst in scripts.lateen_shifts(ship):
        brailed = getattr(inst.script, "brailed", None)
        if brailed in sails and brailed.state is SailState.IN_THE_GEAR:
            inst.script.leave_it_in()
            name = resolve.the(ship, brailed.id)
            said = f"{name[0].upper()}{name[1:]} stays in when {resolve.the(ship, inst.subject_id)}"
            ship.note("notable", "evolution.step", f"{said} is shifted.", brailed.id)


def _in_a_shift(ship: Ship, sail: Sail, verb: str) -> str | None:
    """A sentence where a whole lateen is being shifted, or is brailed up for another's shift, and
    the order would have it shifted or set over that (package 90, A8), else None."""
    name = resolve.the(ship, sail.id)
    for inst in scripts.lateen_shifts(ship):
        if inst.subject is sail:
            return f"{name} is being shifted already"
        if verb == "set" and getattr(inst.script, "brailed", None) is sail and not sail.is_set:
            other = resolve.the(ship, inst.subject_id)
            return f"{name} is brailed up while {other} is shifted, and is set again after it"
    return None


def _countermand_the_taking_in(
    ship: Ship, sails: list[Sail], verb: str, vocab: Vocabulary
) -> list[dict[str, Any]]:
    """A set given while its sail is being taken in for a set waiting behind it (a sail that does
    not stand with it on her mast, `TAKEN_IN_FIRST`: the tartane's great lateen brailed up for her
    tréou) belays that taking-in, as a take-in countermands a setting (`_countermand_the_set`):
    the later order countermands the earlier, the sail left as the belay leaves it, and the set
    behind it is belayed in its turn (`Runner._set_not_wanted`). The lead's nudge 105, item 4:
    before, it was refused, "The main lateen is already set.", the brails went on and the tréou
    went up. A set given while any other taking-in is in hand is refused as it always was."""
    if verb != "set":
        return []
    runner = ship.extra.get("evolutions")
    instances = list(getattr(runner, "instances", None) or [])
    behind = {sid for i in instances for sid in (i.params.get(TAKEN_IN_FIRST) or ())}
    if not behind:
        return []
    takes = set(vocab.evolutions.get("take in", {}).values())
    ids = {sl.id for sl in sails} & behind
    taking = [i for i in instances if i.evo.id in takes and i.subject_id in ids]
    if not taking:
        return []
    return runner.belay(ship, taking)


def _all_in_place(ship: Ship, verb: str, sails: list[Sail]) -> str | None:
    """A set of sails every one unbent with another bent in its place (`storm.in_place_spares`),
    refused in one line: what her sail room holds and the shift that serves
    (`storm.sail_room_words`). Before, `set the storm canvas` on the xebec said "... is unbent;
    there is no sail on the yard. Bend one first" of each of her three small lateens in one line,
    and `bend` is refused there (the lead's nudge 290)."""
    from freesail.orders import storm

    if verb != "set" or len(sails) < 2:
        return None
    spares = storm.in_place_spares(ship, sails)
    if len(spares) != len(sails):
        return None
    words = storm.sail_room_words(ship, spares, load_vocabulary())
    return f"None of them is bent: {words}."


def _bent_in_its_place(ship: Ship, sail: Sail, vocab: Vocabulary) -> str | None:
    """An unbent sail with another bent in its place (`storm.in_place_spares`: the xebec's small
    lateens, each in its large one's), refused a set in words that say so and name the shift that
    serves (`storm.shift_that_serves`), which given next is carried out: "the main small lateen is
    unbent, in the sail room, with the main lateen bent in its place; 'shift the mainsail for the
    small mainsail' shifts it". Before, "... is unbent; there is no sail on the yard. Bend one
    first", and `bend` is refused there (the lead's nudge 290, the xebec's §38.7). None for every
    other unbent sail."""
    from freesail.orders import storm

    if not storm.in_place_spares(ship, [sail]):
        return None
    large = storm._in_its_place(ship, sail)
    if large is None:
        return None
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    # her own names for the two, as the order names them (the reader of the words' follow-up: "the
    # fore small lateen ... 'shift the foresail for the small foresail'")
    said = f"the {part_name(ship, sail.id)} is unbent, in the sail room, with the "
    said += f"{part_name(ship, large.id)} bent in its place"
    line = storm.shift_that_serves(ship, [sail], vocab)
    if line:
        return f"{said}; '{line}' shifts it"
    if sail.id in storm._in_hand(ship) or large.id in storm._in_hand(ship):
        return f"{said}; the shift given is in hand"
    return said


def _shift_that_shortens(ship: Ship, sail: Sail, vocab: Vocabulary) -> str | None:
    """A sail with no reef bands, refused a reef in words that say how she does shorten it, where
    her sail room holds a smaller one for its place (`storm.in_place_spares`): "the foresail has no
    reef bands; it is shortened by the small foresail, in the sail room: 'shift the foresail for
    the small foresail' shifts it", the order carried out given next (`storm.shift_that_serves`),
    both sails by her own names, as the order names them. Before, "... it is set whole or not at
    all", which told the xebec's captain nothing of her small lateens (the lead's nudge 297). None
    for a sail with no smaller one to bend, whose words are as they were: the smack's topsail, the
    polacre's mizen topsail."""
    spares = [
        sl
        for sl in storm.in_place_spares(ship, list(ship.sails.values()))
        if storm._in_its_place(ship, sl) is sail and sl.area_m2 < sail.area_m2
    ]
    line = storm.shift_that_serves(ship, spares, vocab)
    if line is None:
        return None
    from freesail.evolutions.runner import part_name  # local import to avoid a cycle

    spare = max(spares, key=lambda sl: sl.area_m2)
    return (
        f"the {part_name(ship, sail.id)} has no reef bands; it is shortened by the "
        f"{part_name(ship, spare.id)}, in the sail room: '{line}' shifts it"
    )


def _sail_check(
    ship: Ship, sail: Sail, verb: str, order: Order, mapping: dict[str, str], vocab: Vocabulary
) -> str | None:
    """A sentence if the verb makes no sense for this sail right now, else None.

    Only what is plain from the part itself is checked here; the runner
    checks the evolution's own preconditions (the yard crossed, the mast
    standing) and refuses with its own sentence.
    """
    name = resolve.the(ship, sail.id)
    if verb in ("shift", "set") and (said := _in_a_shift(ship, sail, verb)) is not None:
        return said
    if sail.wrecked and verb != "unbend":
        # the refusal is the way out (package 30b): the wreck is cut away, or the sail cut
        # out of it and unbent; the spar is shifted for a spare
        root = scripts.wreck_root(ship, sail)
        if root is None:
            return f"{name} is wrecked"
        spar = resolve.the(ship, root.id)
        return (
            f"{name} went with {spar} when it carried away; cut away the wreck, then shift "
            f"{spar} for a spare"
        )
    if sail.state is SailState.BLOWN_OUT and verb not in SAIL_SCRIPT_VERBS:
        return f"{name} is blown out and there is no sail to {verb}; shift it for a new one"
    if sail.state is SailState.UNBENT and verb not in SAIL_SCRIPT_VERBS:
        spare = _bent_in_its_place(ship, sail, vocab) if verb == "set" else None
        if spare is not None:
            return spare
        return f"{name} is unbent; there is no sail on the yard. Bend one first"
    if verb == "scandalise":
        if sail.cls != "gaff":
            return f"{name} is a {sail.cls} sail; it has no peak to drop"
        return vocab.refusals["scandalise"].format(name=name[4:]).rstrip(".")
    if verb == "reef" and sail.reef_bands == 0:
        # before the class is asked for a reef's evolution, which a jib's has none of
        smaller = _shift_that_shortens(ship, sail, vocab)
        if smaller is not None:
            return smaller
    if evolution_key(sail, mapping, bool(order.modifiers.get(SAIL_ROOM_MARK)), ship) not in mapping:
        template = vocab.refusals.get(verb, "'{verb}' has no meaning for a {class} sail")
        return template.format(name=name[4:], **{"class": sail.cls, "verb": verb}).rstrip(".")
    if verb == "set" and sail.state is SailState.SET:
        return f"{name} is already set"
    if verb == "set":
        # the fishing gear's allowance (package 56): a sail beyond it is refused while the
        # gear is in the water; nothing on a ship with no fishery
        from freesail.orders.prompt import world_of

        fishery = getattr(world_of(ship), "fishery", None)
        if fishery is not None and fishery.out is not None:
            from freesail.world.fishing import sail_allowed

            why = sail_allowed(fishery, ship, sail.id)
            if why:
                return why
    if verb == "take in":
        unsuited = _take_in_word_check(ship, sail, order.verb_phrase, vocab)
        if unsuited:
            return unsuited
    if verb in ("take in", "furl") and sail.state is SailState.FURLED:
        return f"{name} is already {'sent down' if sail.flying else 'furled'}"
    if verb in ("reef", "shake out") and sail.flying:
        return f"{name} is set flying and is never reefed aloft; it is taken in whole and sent down"
    if verb in ("reef", "shake out") and sail.reef_bands == 0:
        return vocab.refusals[verb].format(name=name[4:]).rstrip(".")
    if verb == "reef":
        n = int(order.modifiers.get("reefs", 1))
        if order.modifiers.get("close"):
            n = sail.reef_bands - sail.reefs
            if n <= 0:
                return f"{name} is already close reefed"
        elif sail.reefs + n > sail.reef_bands:
            left = sail.reef_bands - sail.reefs
            if left == 0:
                n_in = sail.reef_bands  # "(1 reef in)", "(4 reefs in)": package 33c
                return f"{name} is already close reefed ({n_in} reef{'s' if n_in != 1 else ''} in)"
            return (
                f"{name} has {sail.reef_bands} reef band{'s' if sail.reef_bands > 1 else ''} "
                f"and {sail.reefs} reef{'s' if sail.reefs != 1 else ''} in; "
                f"only {left} more can be taken"
            )
    if verb == "shake out" and sail.reefs == 0:
        return f"there is no reef in {name} to shake out"
    if verb == "shake out" and not order.modifiers.get("close"):
        n = int(order.modifiers.get("reefs", 1))
        if n > sail.reefs:
            return f"{name} has only {sail.reefs} reef{'s' if sail.reefs > 1 else ''} in"
    return None


def _take_in_kind(ship: Ship, sail: Sail) -> str:
    """The class a take-in word is chosen by: 'course' for a square sail on a lower yard;
    'settee' for a settee, clewed up aloft as a course is and never lowered as a lug is
    (package 75; Lescallier 1791 p. 390: clewlines and buntlines "comme pour les voiles
    quarrées"; Ext §5.2): "lower the mainsail" is refused it, "clew up" named."""
    if sail.settee:
        return "settee"
    if sail.cls == "square":
        yard = ship.yard_of(sail)
        if yard is not None and ship.yard_level(yard) == 0:  # package 90, A5: by its level
            return "course"
        if ship.on_pole(sail):
            return "pole"  # package 90, A6: lowered onto the yard below
    return sail.cls


_PAST = {
    "clew up": "clewed up",
    "haul up": "hauled up",
    "brail up": "brailed up",
    "brail in": "brailed in",
    "haul down": "hauled down",
    "lower": "lowered",
    "take in": "taken in",
}


def _take_in_word_check(ship: Ship, sail: Sail, phrase: str, vocab: Vocabulary) -> str | None:
    """'A topsail is clewed up, not hauled up' when the take-in word does not suit the sail."""
    if phrase not in vocab.class_bound_take_in_phrases or phrase in ("take in", "take in the"):
        return None
    kind = _take_in_kind(ship, sail)
    suits = vocab.take_in_words.get(kind, ())
    if phrase in suits:
        return None
    name = resolve.the(ship, sail.id)
    proper = suits[0] if suits else "take in"
    what = {
        "course": "course",
        "square": "topsail or light sail",
        "pole": "topsail or light sail on a pole mast",  # package 90, A6
    }.get(kind, f"{kind} sail")
    return (
        f"a {what} is {_PAST.get(proper, proper)}, not {_PAST.get(phrase, phrase)}; "
        f"say '{proper} {name}' or 'take in {name}'"
    )


def _what(ship: Ship, part: Any) -> str:
    kind = resolve.kind_of(part)
    if isinstance(part, Line):
        return f"a {part.cls.replace('_', ' ')} (a line)" if not part.is_standing else kind
    if isinstance(part, Spar):
        return f"a {kind}"
    return f"a {kind}"


def _sail_hint(ship: Ship, part: Any) -> str:
    """'Did you mean the fore topsail?' for a yard or a line that serves a sail."""
    if isinstance(part, Spar):
        sail = ship.sail_of(part)
        if sail is not None:
            return f"Did you mean {resolve.the(ship, sail.id)}?"
    if isinstance(part, Line) and part.of in ship.parts:
        target = ship.parts[part.of]
        if isinstance(target, Sail):
            return f"Did you mean {resolve.the(ship, target.id)}?"
        if isinstance(target, Spar):
            sail = ship.sail_of(target)
            if sail is not None:
                return f"Did you mean {resolve.the(ship, sail.id)}?"
    return ""


def _summarise(
    ship: Ship,
    verb: str,
    object_name: str,
    started: list[dict[str, Any]],
    texts: list[str],
    failed: list[str],
) -> str:
    """One log line: the runner's own sentences when few, a roll-call when many."""
    if len(started) <= 3:
        body = " ".join(t.strip() for t in texts if t)
    else:
        names = [resolve.display_name(ship, s["subject"]) for s in started]
        body = f"Hands to {verb} the {object_name}: {errors.join_names(names, 'and')}."
        body = body.replace(" and 1 more", " and one more")
    if failed:
        body += " Not done: " + "; ".join(f.rstrip(".") for f in failed) + "."
    return body.strip()  # the runner's words alone said in the log already (`unsaid`): none


# ---------------------------------------------------------------------------
# Level 1: brace
# ---------------------------------------------------------------------------


def _brace(
    ship: Ship,
    order: Order,
    vocab: Vocabulary,
    skip: frozenset[str] = frozenset(),
    group: str | None = None,
) -> Result:
    """'Brace', 'square' and 'back'. The mode says the angle: sharp up, up, in
    and square as the table gives them; 'aback' (and the verb 'back') sharp
    up for the *other* tack, the sail pressed against the mast, as heaving to
    does; 'to the wind' the best angle for the present apparent wind, as
    'trim the yards' finds it. 'Brace round' with no mode said braces sharp
    up for the tack the wind is on."""
    _no_stray_modifiers(
        order,
        {
            "brace_mode",
            "tack",
            "manner",
            "round",
            "hands_from",
            HEAD_YARDS_SHARPER,
            "points",
            "brace_to",
        },
    )
    verb = order.verb
    mode = order.modifiers.get("brace_mode")
    tack = order.modifiers.get("tack")
    by_hand = _by_hand_kind(order)
    if verb == "back" and order.object:
        backed = _back_headsails(ship, order, vocab)
        if backed is not None:
            return backed
    if verb in ("square", "back"):
        if mode is not None and mode != {"square": "square", "back": "aback"}[verb]:
            raise OrderError(f"'{verb}' says how already; '{mode}' contradicts it.")
        mode = "square" if verb == "square" else "aback"
        if verb == "back" and not order.object:
            raise OrderError("Back what? Name a yard or a square sail, such as the main topsail.")
    if by_hand == "to":
        mode = "sharp up"  # the table's row is not read: `_by_hand_targets` gives the angles
    if mode is None:
        if tack is not None or order.modifiers.get("round"):
            mode = "sharp up"  # "brace round" or "brace on the larboard tack": sharp up for it
        else:
            raise OrderError(
                "Brace them how? Say 'sharp up', 'up', 'in', 'square', 'aback' or 'to the wind', "
                "and 'on the starboard tack' or 'on the larboard tack' if it matters."
            )
    if order.object:
        res = resolve.resolve(ship, order.object, order.side_word, verb)
        yards = []
        refusal: OrderError | None = None
        for pid in res.ids:
            try:
                yard = _yard_for(ship, pid)
            except OrderError as e:
                # a group of sails ("square the sails", package 33c): its square sails'
                # yards are braced and the fore-and-aft sails passed over; one sail named
                # alone is refused in words, as before
                refusal = refusal or e
                continue
            if yard not in yards:
                yards.append(yard)
        if refusal is not None and (len(res.ids) == 1 or not yards):
            raise refusal
        object_name = res.name
    else:
        yards = [s for s in ship.spars.values() if s.is_yard]
        object_name = "yards"
    if yards and all(y.id in skip for y in yards):
        raise errors.NothingToDoError(f"Every yard of the {object_name} was already ordered.")
    yards = [y for y in yards if y.id not in skip]
    if not yards:
        raise OrderError("This ship has no yards to brace.")
    if vocab.brace_modes[mode] == "wind":
        if by_hand:
            raise OrderError("'To the wind' is the trim's own angle; say it without a count.")
        return _trim(ship, order, vocab, skip, yards=yards, object_name=object_name, group=group)

    tack = tack or ship.dyn.tack
    aback = vocab.brace_modes[mode] == "aback"
    if aback:
        tack = resolve.other_side(tack)  # laid aback: braced up for the other tack
        # A yard is laid aback with the rest of its mast's yards: braced the other
        # way from the yards above and below, its sail would foul theirs. "Back the
        # main topsail" is the period way of saying "brace the main yards aback".
        masts = []
        for y in yards:
            m = ship.mast_of(y)
            if m is not None and m not in masts:
                masts.append(m)
        yards = [
            y
            for y in ship.spars.values()
            if y.is_yard and ship.mast_of(y) in masts and y.id not in skip
        ]
        object_name = errors.join_names(
            [f"{resolve.display_name(ship, m.id).replace(' mast', '')} yards" for m in masts],
            "and",
        )
    sign = 1.0 if tack == "starboard" else -1.0

    sync_catharpins(ship)  # the limits as the lower rigging stands now
    runner = runner_of(ship)
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    failed: list[str] = []
    failed_ids: list[str] = []
    workable = [y for y in yards if not (y.wrecked or y.sent_down)]
    # Where each yard goes: the mode's angle within its limit; sharp up on a wind
    # across the masts, the after yards sharper than the head yards (spec 3b §2.2).
    targets: dict[str, float] = {}
    for yard in workable:
        target_deg = vocab.brace_modes[mode]
        target = yard.brace_limit if isinstance(target_deg, str) else units.deg_to_rad(target_deg)
        targets[yard.id] = min(abs(target), yard.brace_limit)
    trimmed: float | None = None
    if vocab.brace_modes[mode] == "limit" and not aback:
        targets, trimmed = yard_trim.stagger(
            ship, targets, bool(order.modifiers.get(HEAD_YARDS_SHARPER))
        )
    signed = yard_trim.signed(targets, sign)
    hand_words = ""
    if by_hand:
        # the yards by hand (package 37p): a count of points from where they stand, so
        # many points from the keel, or braced about; they stay as given
        signed, hand_words = _by_hand_targets(ship, order, by_hand, workable, tack)
    # Checked last, after the whole-mast aback rule above, so nothing is refused twice: a
    # yard whose lee studding sail boom is out first (spec 3b §7), then the adjacent yards.
    too_far = _yard_refusals(ship, signed)
    workable = [y for y in workable if y.id not in too_far]
    extra, call = _hands_params(
        ship,
        order,
        [vocab.evolutions["brace"]] * len(workable),
        _group_label("brace", object_name, group) if len(workable) > 1 else None,
    )
    for yard in yards:
        name = resolve.the(ship, yard.id)
        if yard.wrecked:
            failed.append(f"{name} is carried away")
            failed_ids.append(yard.id)
            continue
        if yard.sent_down:
            failed.append(f"{name} is sent down")
            failed_ids.append(yard.id)
            continue
        if yard.id in too_far:
            failed.append(too_far[yard.id])
            failed_ids.append(yard.id)
            continue
        target = signed[yard.id]
        yard_tack = tack
        if by_hand and target != 0.0:
            yard_tack = "starboard" if target > 0 else "larboard"  # each yard its own side
        params = {
            # unsigned, as data/evolutions/brace.yaml reads it; `tack` gives the sign
            "target_deg": round(abs(units.rad_to_deg(target)), 2),
            "target_angle": target,  # signed radians: + = braced up for the starboard tack
            "mode": mode,
            "tack": yard_tack,
            **extra,
        }
        try:
            texts.append(
                unsaid(runner, runner.start(ship, vocab.evolutions["brace"], yard.id, params))
            )
        except OrderError as e:
            failed.append(_refused(name, e))
            failed_ids.append(yard.id)
            continue
        started.append({"evolution": "brace", "subject": yard.id, "params": params})
    _settle_call(ship, call, bool(started))
    if not started:
        if len(failed_ids) == 1 and failed_ids[0] in too_far:
            raise OrderError(too_far[failed_ids[0]])
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = _summarise(ship, "brace", object_name, started, texts, failed)
    how = yard_trim.difference_words(trimmed)
    # The sentence for the log. The World drops an evolution order's own text
    # when the runner has logged its start, so it goes in as a note, which
    # the next tick writes to the log after the runner's "Man the braces".
    note: str | None = None
    hand_ids = {s["subject"] for s in started}
    _mark_by_hand(ship, hand_ids, bool(by_hand))
    # none of them manned yet: the line says they are to be braced, and why they wait
    waits = braces_only_wait(ship, started)
    done, tail = ("To be braced", f"; {waits}") if waits else ("Braced", "")
    if by_hand:
        note = f"{done} {hand_words}{tail}."
        ship.note("routine", "yard.braced_by_hand", note, data={"subjects": sorted(hand_ids)})
    elif aback:
        backed = errors.join_names(
            [resolve.display_name(ship, s["subject"]) for s in started], "and"
        )
        sails = [ship.sail_of(ship.spars[s["subject"]]) for s in started]
        set_names = [
            resolve.display_name(ship, sl.id) for sl in sails if sl is not None and sl.is_set
        ]
        pressed = (
            f"the {errors.join_names(set_names, 'and')} to the mast"
            if set_names
            else f"nothing set on {'it' if len(started) == 1 else 'them'} to press against the mast"
        )
        laid = "To be laid" if waits else "Laid"
        note = f"{laid} the {backed} aback, braced up for the {tack} tack; {pressed}{tail}."
        ship.note(
            "routine", "yard.laid_aback", note, data={"subjects": [s["subject"] for s in started]}
        )
    elif order.modifiers.get("round") and order.modifiers.get("brace_mode") is None:
        note = f"{done} round for the {tack} tack{', ' + how if how else ''}{tail}."
        ship.note("routine", "yard.braced_round", note, data={"tack": tack})
    elif how:
        # sharp up across the masts: the log names the trim (spec 3b §2.2)
        note = f"{done} up for the {tack} tack, {how}{tail}."
        ship.note("routine", "yard.braced_up", note, data={"tack": tack, "difference": trimmed})
    elif verb == "square":
        note = f"The {object_name} to be squared{tail}." if waits else f"Squared the {object_name}."
        ship.note("routine", "yard.squared", note, data={"object": object_name})
    if note:
        text = f"{note} {text}"
    data = {
        "verb": "brace",
        "level": 1,
        "object": object_name,
        "mode": mode,
        "tack": tack,
        "subjects": [s["subject"] for s in started],
        "evolutions": started,
        "failed": failed,
        "failed_subjects": failed_ids,
    }
    return "evolution.started", text, data


# The yards by hand (package 37p): the deck's measure is the point, never the degree.
# "brace the fore yards in a point", "brace the main yards up half a point": reckoned from
# where the yards stand; "brace the yards to four points": so many points from the keel,
# the weather yardarms forward (Luce 1884, ch. XXIV, p. 418: "a point and three quarters
# greater than the angles formed by the yards and the line of the keel"); "brace the
# mizzen yards about": the same angle on the other side. Given, the yards stay as given
# until the next trim or brace, and the log says what shivers or fills
# (`physics.integrate`, `yards_by_hand`).
YARDS_BY_HAND = "yards_by_hand"


def _by_hand_kind(order: Order) -> str | None:
    """'in' or 'up' with a count of points, 'to' so many points, 'about'; else None."""
    mode = order.modifiers.get("brace_mode")
    if "brace_to" in order.modifiers:
        if mode is not None or "points" in order.modifiers:
            raise OrderError(
                "Say the yards' angle once: 'to four points' from the keel, or 'in a point' "
                "from where they stand."
            )
        return "to"
    if "points" in order.modifiers:
        if mode in ("in", "up"):
            return mode
        raise OrderError(
            "Brace them in or up so many points ('brace the fore yards in a point'), or to "
            "so many points from the keel ('brace the yards to four points')."
        )
    if mode == "about":
        return "about"
    return None


def _keel_points_words(points: float) -> str:
    """'four points', 'four points and a half', 'half a point', to the half point."""
    halves = max(0, int(round(points * 2.0)))
    whole, half = divmod(halves, 2)
    if whole == 0:
        return "half a point" if half else "no points"
    noun = "point" if whole == 1 else "points"
    count = "a" if whole == 1 else number_words(whole)
    return f"{count} {noun}{' and a half' if half else ''}"


def _by_hand_targets(
    ship: Ship, order: Order, kind: str, yards: list[Spar], tack: str
) -> tuple[dict[str, float], str]:
    """The signed brace angles for the yards by hand, each within its limit, and the words
    of the log's line ("the fore yards in a point, to five points and a half from the
    keel (62°)")."""
    point = units.deg_to_rad(11.25)
    out: dict[str, float] = {}
    for yard in yards:
        now = yard.brace_angle
        side = 1.0 if now > 0 else -1.0 if now < 0 else (1.0 if tack == "starboard" else -1.0)
        if kind == "about":
            if abs(now) < units.deg_to_rad(0.5):
                name = resolve.the(ship, yard.id)
                raise OrderError(
                    f"{name[0].upper()}{name[1:]} is square; brace it up for a tack, or "
                    f"round, before bracing it about."
                )
            out[yard.id] = -now if abs(now) <= yard.brace_limit else -side * yard.brace_limit
            continue
        if kind == "to":
            from_square = math.pi / 2 - float(order.modifiers["brace_to"]) * point
            target = max(0.0, min(yard.brace_limit, from_square))
            # "to so many points" braces for the tack she is on, or the one said
            out[yard.id] = (1.0 if tack == "starboard" else -1.0) * target
            continue
        step = float(order.modifiers["points"]) * point
        magnitude = abs(now) - step if kind == "in" else abs(now) + step
        out[yard.id] = side * max(0.0, min(yard.brace_limit, magnitude))
    what = order.object or "yards"
    first = out[yards[0].id] if yards else 0.0
    keel = math.pi / 2 - abs(first)
    angle = f"{_keel_points_words(keel / point)} from the keel ({units.rad_to_deg(keel):.0f}°)"
    if kind == "about":
        side = "starboard" if first > 0 else "larboard"
        words = f"the {what} about, for the {side} tack, {angle}"
    elif kind == "to":
        limited = any(
            abs(out[y.id]) < math.pi / 2 - float(order.modifiers["brace_to"]) * point - 1e-6
            for y in yards
        )
        words = f"the {what} to {angle}" + (", as sharp as they will brace" if limited else "")
    else:
        how = _keel_points_words(float(order.modifiers["points"]))
        words = f"the {what} {kind} {how}, to {angle}"
    return out, words


def _mark_by_hand(ship: Ship, yard_ids: set[str], by_hand: bool) -> None:
    """Record the yards braced by hand (`YARDS_BY_HAND`), or clear the record for yards
    braced or trimmed any other way."""
    held = set(ship.extra.get(YARDS_BY_HAND) or ())
    held = held | yard_ids if by_hand else held - yard_ids
    if held:
        ship.extra[YARDS_BY_HAND] = sorted(held)
    else:
        ship.extra.pop(YARDS_BY_HAND, None)


# The trims by a point of sail (package 44; the owner's note 25 of gate m6a-2, judged at the
# regatta): `trim for close hauled`, `trim for the wind abeam`, `trim for the wind large`
# and `trim to run` set every sail for the point named, as `trim sails` sets them for the
# wind she has, so that a captain who orders the helm and the trim in one breath has the
# sails trimmed for where she is going rather than where she was. The point is the true
# wind's angle off the bow: six points close-hauled (Fincham 1843's "seldom within six
# points" for a long ship, and what the period's trim gives the frigate full and by,
# package 37p), eight abeam, twelve on the quarter for the wind large, sixteen before it;
# the apparent wind is reckoned from the true wind now and the way she has now, and the
# yards and the sheets are trimmed for it by the rule `trim sails` uses (close-hauled that
# is the period's trim by level, `trim.by_level`). The tack is the one she is on.
POINT = "point"
POINT_TRUE_WIND_DEG: dict[str, float] = {
    "close hauled": 67.5,
    "the wind abeam": 90.0,
    "the wind large": 135.0,
    "a run": 180.0,
}


def point_wind(ship: Ship, point: str, sign: float) -> float:
    """The apparent wind's angle (radians, signed by the side: + the wind on the
    starboard side) that the point of sail named gives her, from the true wind she has and
    her way through the water now. The side is the one the wind will be on when she is on
    the course the helm is steering for (an order to the helm given in the same breath:
    from a run to the wind abeam, the side is the new course's and not the old run's),
    else the tack she is on (`sign`)."""
    d = ship.dyn
    true = 0.0 if point == THE_COURSE else math.radians(POINT_TRUE_WIND_DEG[point])
    if point == "close hauled" and scripts.whole_lateens_set(ship):
        # close-hauled by her own canvas, her whole lateens a point nearer the wind (package 90,
        # X-9; carried fault 160): every ship with none set is six points off, as before
        true = scripts.close_hauled_by_her_canvas(ship)
    # the true wind from the apparent wind and her way: the apparent wind is the true
    # wind and the wind of her own motion, which blows from ahead at her speed
    ax = d.apparent_wind_speed * math.cos(d.apparent_wind_angle)
    ay = d.apparent_wind_speed * math.sin(d.apparent_wind_angle)
    way = max(d.u, 0.0)
    tw = math.hypot(ax - way, ay)
    course = course_steered_for(ship)
    if course is not None and tw > 0.0:
        # the true wind's bearing off the bow of the course steered for
        off = units.wrap_pi(math.atan2(ay, ax - way) + d.heading - course)
        if POINT_SIDE_CLEAR < abs(off) < math.pi - POINT_SIDE_CLEAR:
            sign = 1.0 if off > 0.0 else -1.0
        if point == THE_COURSE:
            true = abs(off)  # the wind as it will lie on the course the helm steers for
    elif point == THE_COURSE:
        return d.apparent_wind_angle  # no course steered, or no wind read: the wind she has
    return sign * math.atan2(tw * math.sin(true), tw * math.cos(true) + way)


def _lateen_close_hauled_wind(ship: Ship) -> float:
    """The apparent wind (signed radians) her close-hauled point by her own canvas gives her at
    the way she has, on the tack she is on (`point_wind`, `scripts.close_hauled_by_her_canvas`)."""
    sign = 1.0 if ship.dyn.tack == "starboard" else -1.0
    return point_wind(ship, "close hauled", sign)


def sheets_for_the_helm(ship: Ship) -> list[tuple[Sail, float, float]]:
    """Her fore-and-aft sails set whose sheet is belayed to leeward, each with the angle it stands
    at and its trim for her close-hauled point (radians): what the watch keeps for the helm full
    and by, on a ship with whole lateens set (package 90, X-9;
    `scripts._haul_lateens_in_for_the_helm`). A sheet let fly or held to windward is another
    order's, and is left; a lug topsail's is its lower lug's yard (`trim.sheet_host`)."""
    sheet_evos = load_vocabulary().evolutions.get("trim") or {}
    awa = _lateen_close_hauled_wind(ship)
    out = []
    for sail in ship.sails.values():
        if not sail.is_set or sail.wrecked or not sail.is_fore_and_aft:
            continue
        if sail.cls not in sheet_evos or yard_trim.sheet_host(ship, sail) is not None:
            continue
        reading = yard_trim.read_sheet(ship, sail)
        if reading.free or reading.held_to_windward:
            continue
        out.append((sail, reading.angle, yard_trim.wanted_sheet_angle(sail.curve_class, awa)))
    return out


def haul_in_for_the_helm(ship: Ship, sails: list[Sail]) -> tuple[str, list[str]]:
    """The watch's own: these sails' sheets trimmed for her close-hauled point by her own canvas,
    as `trim for close hauled` trims them, with the watch's hands (package 90, X-9). Returns the
    words of it, "Hauling in the sheets of the mainsail, the mizen and the jib for close hauled,
    48° on the starboard bow.", "" with none begun, and the ids of those that could not be."""
    from freesail.orders import grammar

    vocab = load_vocabulary()
    order = grammar.parse(ship, "trim the sheets", vocab)
    sheet_evos = vocab.evolutions.get("trim") or {}
    awa = _lateen_close_hauled_wind(ship)
    extra, call = _hands_params(
        ship,
        order,
        [sheet_evos[sl.cls] for sl in sails],
        _group_label("trim", "sheets", None) if len(sails) > 1 else None,
    )
    runner = runner_of(ship)
    begun: list[Sail] = []
    for sail in sails:
        wanted = yard_trim.wanted_sheet_angle(sail.curve_class, awa)
        angle = round(units.rad_to_deg(wanted), 2)
        params = {"sail": sail.id, "angle_deg": angle, "side": None, **extra}
        params[scripts.FOR_THE_HELM] = True
        try:
            runner.start(ship, sheet_evos[sail.cls], sail.id, params)
        except OrderError:
            continue
        begun.append(sail)
    _settle_call(ship, call, bool(begun))
    failed = [sl.id for sl in sails if sl not in begun]
    if not begun:
        return "", failed
    names = errors.join_names([_the_sail(ship, sl.id) for sl in begun], "and")
    return (
        f"Hauling in the {'sheet' if len(begun) == 1 else 'sheets'} of {names} for close hauled, "
        f"{units.rad_to_deg(abs(awa)):.0f}° {units.wind_bearing_words(awa)}.",
        failed,
    )


# The point of sail of `trim_yards_for_the_course`: no named point, but the wind as it will lie
# on the course the helm is steering for. It is the watch's own, and no word of an order.
THE_COURSE = "the course steered"


def trim_yards_for_the_course(ship: Ship) -> Result:
    """The yards braced for the wind she will have on the course the helm steers for, at the
    way she has now: the watch's own work as sail is made getting under way
    (`scripts.brace_for_the_course`; package 133, carried fault 27). It is `trim the yards` for
    a point of sail (`trim for the wind abeam`) with the course's own wind for the point's: the
    same yards,
    the same braces, the same hands and time, and the line "Braced eight yards for the course
    steered, the wind to come, 90° on the larboard beam." The sheets are left: a fore-and-aft
    sail's sheet is drawn to leeward as it is set."""
    from freesail.orders import grammar

    vocab = load_vocabulary()
    order = grammar.parse(ship, "trim the yards", vocab)
    order.modifiers[POINT] = THE_COURSE
    return _trim(ship, order, vocab)


def trim_sheets_for_the_course(ship: Ship) -> None:
    """Her sheets trimmed by the watch for the wind she will have on the course the helm steers for,
    as `trim_yards_for_the_course` has her yards (package 90, A8); nothing where none can be."""
    from freesail.orders import grammar

    vocab = load_vocabulary()
    order = grammar.parse(ship, "trim the sheets", vocab)
    order.modifiers[POINT] = THE_COURSE
    try:
        _trim(ship, order, vocab)
    except OrderError:
        return


def yards_wanted_for_the_course(ship: Ship) -> dict[str, float]:
    """Where each mast's lowest working square yard would stand braced for the course the helm
    steers for (signed radians, + braced up for the starboard tack), by `_trim`'s own
    arithmetic for a yard: for the watch to judge whether the yards stand for the course
    already (`scripts.brace_for_the_course`)."""
    from freesail.physics.sails import SAIL_CLASSES

    d = ship.dyn
    sign = 1.0 if d.tack == "starboard" else -1.0
    awa_signed = point_wind(ship, THE_COURSE, sign)
    side = 1.0 if awa_signed >= 0.0 else -1.0
    peak = SAIL_CLASSES["square"].peak_alpha
    chord = min(max(abs(awa_signed) - peak, 0.0), math.pi / 2)
    out: dict[str, float] = {}
    for yard in ship.spars.values():
        if not yard.is_yard or yard.wrecked or yard.sent_down or ship.under_bowsprit(yard):
            continue
        if _level_rank(ship, yard) != 0:
            continue
        out[yard.id] = side * min(math.pi / 2 - chord, yard.brace_limit)
    return out


def course_steered_for(ship: Ship) -> float | None:
    """The course she is coming to (radians): a tack's or a wear's course ordered, while
    she is put about for it, else the helm's when it steers a heading; None by the wind."""
    for inst in reversed(list(getattr(runner_of(ship), "instances", ()))):
        course = (getattr(inst, "params", None) or {}).get("course_deg")
        if course is not None:
            return math.radians(float(course))
    d = ship.dyn
    return d.target_heading if d.helm_mode is HelmMode.HEADING else None


# The wind is said to be on a side of the course steered for only when it is this far off
# her head or her stern (a few degrees, judgement): dead before it or in the eye of it, the
# tack she is on stands.
POINT_SIDE_CLEAR = math.radians(5.0)


def _braced_for(
    ship: Ship, rig: list[Spar], awa: float, close: bool, lateen: bool, head_sharper: bool
) -> tuple[dict[str, float], dict[str, Spar], bool, float | None]:
    """The angle from square each yard of the `rig` takes for an apparent wind `awa` off the bow
    (`close`, close hauled whatever her way; `lateen`, a whole lateen hull by the wind), the lowest
    yard of each mast, whether she is on a wind by them, and how far the yards are staggered."""
    from freesail.physics.sails import SAIL_CLASSES

    targets: dict[str, float] = {}
    wants: dict[str, float] = {}
    for yard in rig:
        sail = ship.sail_of(yard)
        cls = SAIL_CLASSES.get(sail.cls if sail else "square") or SAIL_CLASSES["square"]
        chord = min(max(awa - cls.peak_alpha, 0.0), math.pi / 2)
        want = math.pi / 2 - chord
        if close or lateen:
            want = math.pi / 2  # braced up by level, whatever her way now (package 44)
        targets[yard.id] = min(want, yard.brace_limit)
        wants[yard.id] = want
    # on a wind: the lowest yard of every mast wants to go sharper than it can (package
    # 37p: the lowest of each mast, so that a fore-and-after whose yards begin at the
    # topsail is judged by it, where before only a course yard was read); not by a
    # yard under the bowsprit, which no mast carries (package 75;
    # docs/design/Design-ShipsEngineExtensions.md §4.2)
    lowest: dict[str, Spar] = {}
    for yard in rig:
        if ship.under_bowsprit(yard):
            continue
        mast = ship.mast_of(yard)
        key = mast.id if mast is not None else yard.id
        if key not in lowest or _level_rank(ship, yard) < _level_rank(ship, lowest[key]):
            lowest[key] = yard
    on_a_wind = all(wants[y.id] >= y.brace_limit - 1e-9 for y in lowest.values())
    staggered: float | None = None
    if on_a_wind:
        # the period's trim (package 37p): each level braced in from the one below,
        # the courses sharpest (Luce 1884, p. 418), then the after yards staggered;
        # in heavy weather the lowest yards eased a step as well
        if yard_trim.heavy_weather_trim(ship):
            targets = yard_trim.eased_lowest(ship, targets)
        if not lateen:
            # a hull with a whole lateen set, by the wind, has each square yard as sharp
            # as its rigging allows, as `brace sharp up` has it: her topsail on a pole over
            # her tréou's yard was braced in from it, 56 degrees for its 58
            targets = yard_trim.by_level(ship, targets)
        targets, staggered = yard_trim.stagger(ship, targets, head_sharper)
    return targets, lowest, on_a_wind, staggered


def to_the_wind_now(ship: Ship, params: dict[str, Any], yard_id: str) -> dict[str, Any]:
    """A brace "to the wind" whose turn has come, for the wind she has: as it was ordered, but
    where she has gone about meanwhile (`gone_about`: tacked, worn or boxed off by order, as it
    waited) and the wind is on her other side. `trim sails` given with a course she must be worn
    for waited behind the wear, and braced her then for the tack she had left (carried fault 618):
    taken aback, she lay so till she was trimmed again. A ship THROWN aback has the wind on her
    other side too, and is not braced for it: a bilander with her fore topmast gone was, and lay in
    sternway for three quarters of an hour (stage 21, truth 7-779)."""
    d = ship.dyn
    if (
        params.get("mode") != "to the wind"
        or not params.get("gone_about")
        or params.get("point")
        or params.get("tack") == d.tack
        or d.apparent_wind_speed < 0.5
    ):
        return params
    rig = [y for y in ship.spars.values() if y.is_yard and not (y.wrecked or y.sent_down)]
    targets, *_ = _braced_for(
        ship, rig, abs(d.apparent_wind_angle), False, _lateen_hull_by_the_wind(ship), False
    )
    if yard_id not in targets:
        return params
    target = yard_trim.signed(targets, 1.0 if d.tack == "starboard" else -1.0)[yard_id]
    deg = round(units.rad_to_deg(target), 2)
    return {**params, "target_deg": deg, "target_angle": target, "tack": d.tack}


def _trim(
    ship: Ship,
    order: Order,
    vocab: Vocabulary,
    skip: frozenset[str] = frozenset(),
    yards: list[Spar] | None = None,
    object_name: str = "yards",
    group: str | None = None,
) -> Result:
    """'Trim sails': brace every yard to the present apparent wind and tend the
    fore-and-aft sheets. 'Trim the yards' and 'trim the sheets' do one or the
    other; 'brace the head yards to the wind' trims only the yards given.
    The best angle of attack for a yard is where its sail's lift curve
    peaks (data/sail_classes.yaml); an empty yard is trimmed as a square sail
    would be, so the whole rig swings together.

    On a wind, when the lower yards would go sharper than their limits allow, the
    yards are staggered as `brace sharp up` staggers them (`trim.stagger`): the after
    yards up to `AFTER_YARDS_SHARPER_DEG` sharper than the head yards as their rigging
    allows, or the after yards eased that much with 'head yards sharper' (spec 3b §2.2,
    Fincham arts. 94 and 96)."""

    named_sheets: list[Sail] | None = None  # "trim the jib": that sail's sheet only
    point = order.modifiers.get(POINT) if order.verb == "trim" else None
    if order.verb == "trim":
        _no_stray_modifiers(order, {"manner", "hands_from", HEAD_YARDS_SHARPER, POINT})
        # "trim sails with the head yards sharper" trims yards and sheets alike
        phrase = order.verb_phrase.split(" with the ")[0].replace(" head yards sharper", "")
        do_yards = "sheet" not in phrase
        do_sheets = "yard" not in phrase
        if order.object is not None:
            # "trim the <sail>" (spec M4 §7): that sail's sheet, and its yard's brace if it
            # is square; "trim the topsails" and "trim the fore yard" likewise
            res = resolve.resolve(ship, order.object, order.side_word, "trim")
            yards, named_sheets = _trim_targets(ship, res)
            do_yards, do_sheets = bool(yards), bool(named_sheets)
            object_name = res.name
    else:
        do_yards, do_sheets = True, False  # "brace ... to the wind"
    head_sharper = bool(order.modifiers.get(HEAD_YARDS_SHARPER))
    d = ship.dyn
    if lying_to(ship) and (
        (order.verb == "trim" and order.object is None)
        or (order.verb != "trim" and yards is not None and _every_yard(ship, yards))
    ):
        # the owner's ruling of 2026-10-07 (package 37f; the review of gate 5c's
        # playtests, 5.7: `trim sails` filled a ship that was hove to, four times in two
        # games, her backed yards braced round with the rest and the record left standing):
        # the trim of the whole ship declines while she lies to, as `steer` and `keep her
        # full` do; a yard braced by name and a sheet hauled by name are still taken
        if do_sheets and not do_yards:  # "trim the sheets": the cure is a sheet's
            raise OrderError(HOVE_TO_TRIM_SHEETS_WORDS)
        raise OrderError(HOVE_TO_TRIM_WORDS)
    if d.apparent_wind_speed < 0.5:
        if d.apparent_wind_angle == 0.0 and d.apparent_wind_speed == 0.0:
            # the deck has no reading of the wind yet (a game's first tick): the World reads
            # it and gives the order again; a true calm is refused in the same words
            raise NoReadingOfTheWind("There is no wind to trim to.")
        raise OrderError("There is no wind to trim to.")
    sign = 1.0 if d.tack == "starboard" else -1.0
    # the wind the sails are trimmed for: the apparent wind she has, or (package 44) the
    # one the point of sail named will give her at the way she has now
    awa_signed = d.apparent_wind_angle if point is None else point_wind(ship, str(point), sign)
    awa = abs(awa_signed)
    if point is not None:
        sign = 1.0 if awa_signed >= 0.0 else -1.0  # the side the point's wind will be on

    started: list[dict[str, Any]] = []
    failed: list[str] = []
    failed_ids: list[str] = []
    staggered: float | None = None
    from_sharp_up = False
    lateen_by_the_wind = False
    too_far: dict[str, str] = {}  # yards refused by the adjacent-yards rule, with the reason
    folded: list[str] = []  # yards whose trim in hand, not yet begun, takes the new angle
    busy: list[str] = []  # yards being braced to the wind now: that trim stands
    down: list[Spar] = []  # yards sent down on deck: said as a clause, not a refusal
    gone: list[Spar] = []  # yards carried away, likewise
    if do_yards:
        sync_catharpins(ship)  # the limits as the lower rigging stands now
        runner = runner_of(ship)
        if yards is None:
            yards = [y for y in ship.spars.values() if y.is_yard and y.id not in skip]
        # a trim in hand is not stacked behind (package 29b: a standing order that trims on a
        # shift, firing while the watch is at the braces): a yard still waiting its turn
        # takes the new angle, and one being braced now is left to finish
        in_hand = {
            i.subject_id: i
            for i in getattr(runner, "instances", ())
            if i.evo.id == vocab.evolutions["brace"] and i.params.get("mode") == "to the wind"
        }
        workable = [y for y in yards if not (y.wrecked or y.sent_down)]
        # the trim is reckoned on the whole rig and the yards ordered take theirs from it
        # (package 37p): a topsail trimmed by name lies where `trim sails` puts it, a step
        # in from its course, and not at its own limit
        ordered = {y.id for y in workable}
        rig = workable + [
            y
            for y in ship.spars.values()
            if y.is_yard and y.id not in ordered and not (y.wrecked or y.sent_down)
        ]
        lateen_by_the_wind = point is None and _lateen_hull_by_the_wind(ship)
        targets, lowest, on_a_wind, staggered = _braced_for(
            ship, rig, awa, point == "close hauled", lateen_by_the_wind, head_sharper
        )
        # her yards stand sharp up as `brace sharp up` or a tack leaves them, every yard at its
        # limit for this tack (within half a degree), and this trim will brace the upper ones
        # in: said in its line (package 133, carried fault 37)
        from_sharp_up = (
            on_a_wind
            and len(rig) > len(lowest)
            and all(abs(sign * y.brace_limit - y.brace_angle) <= units.deg_to_rad(0.5) for y in rig)
        )
        targets = {yid: angle for yid, angle in targets.items() if yid in ordered}
        signed = yard_trim.signed(targets, sign)
        too_far = _yard_refusals(ship, signed)
        extra, call = _hands_params(
            ship,
            order,
            [vocab.evolutions["brace"]] * len([y for y in workable if y.id not in too_far]),
            _group_label("brace", object_name, group) if len(workable) > 1 else None,
        )
        # the trim's braces log one line when the last is done (package 29b, playtest 7:
        # twelve lines as each began and twelve as each ended); this order's own line
        # says what was ordered
        new_group = getattr(runner, "new_log_group", None)
        if len(workable) > 1 and new_group is not None:
            extra = {**extra, "log_group": new_group()}
        for yard in yards:
            name = resolve.the(ship, yard.id)
            if yard.wrecked or yard.sent_down:
                # said as one clause of the line, "the topgallant and royal yards are on
                # deck", not as a "Not ..." list (package 31b; playtest 11's finding 8)
                failed.append(f"{name} is {'carried away' if yard.wrecked else 'sent down'}")
                failed_ids.append(yard.id)
                (gone if yard.wrecked else down).append(yard)
                continue
            if yard.id in too_far:
                failed.append(too_far[yard.id])
                failed_ids.append(yard.id)
                continue
            target = signed[yard.id]
            params = {
                "target_deg": round(units.rad_to_deg(target), 2),
                "target_angle": target,
                "mode": "to the wind",
                "tack": d.tack if point is None else ("starboard" if sign > 0 else "larboard"),
                **({"point": point} if point is not None else {}),
                **extra,
            }
            waiting = in_hand.get(yard.id)
            if waiting is not None:
                if waiting.waiting and waiting.step_index < 0:
                    for key in ("target_deg", "target_angle", "tack"):
                        waiting.params[key] = params[key]
                    folded.append(yard.id)
                else:
                    busy.append(yard.id)
                continue
            try:
                runner.start(ship, vocab.evolutions["brace"], yard.id, params)
            except OrderError as e:
                failed.append(_refused(name, e))
                failed_ids.append(yard.id)
                continue
            started.append({"evolution": "brace", "subject": yard.id, "params": params})
        _settle_call(ship, call, bool(started))

    _mark_by_hand(ship, {s["subject"] for s in started}, False)
    trimmed: list[str] = []  # the sheets whose trim was started (package 32e)
    standing: list[str] = []  # the sheets already at their trim
    sheets_started: list[dict[str, Any]] = []
    if do_sheets:
        # the sheet holds the trim (package 32e, spec M5 open item 13): each set
        # fore-and-aft sail's sheet is worked to the wind by its own evolution, with hands
        # and time; a sheet within a degree of its trim, belayed to leeward, stands
        sheet_evos = vocab.evolutions.get("trim") or {}
        candidates = []
        for sail in named_sheets if named_sheets is not None else ship.sails.values():
            # a lug topsail's sheet is to its lower lug's yard (package 57): the lower lug
            # is trimmed, and it with it
            host = yard_trim.sheet_host(ship, sail)
            sail = host if host is not None else sail
            if (
                sail.is_set
                and sail.is_fore_and_aft
                and sail.cls in sheet_evos
                and sail not in candidates
            ):
                candidates.append(sail)
        runner = runner_of(ship)
        if do_yards:
            extra_s = {k: v for k, v in extra.items() if k != "log_group"}
            call_s = None
        else:
            extra_s, call_s = _hands_params(
                ship,
                order,
                [sheet_evos[sl.cls] for sl in candidates],
                _group_label("trim", "sheets", group) if len(candidates) > 1 else None,
            )
        new_group = getattr(runner, "new_log_group", None)
        if len(candidates) > 1 and new_group is not None:
            extra_s = {**extra_s, "log_group": new_group()}
        # `trim sails` of a ship kept full and by by her lateens' luff trims for the point she is
        # kept at, as the watch does, and not for the wind she has, which eased them each time a
        # little and bore her away (package 90, X-9)
        for_the_point = point == "close hauled" and bool(scripts.whole_lateens_set(ship))
        sheet_wind = awa_signed
        if point is None and order.verb == "trim" and scripts.kept_by_her_lateens(ship):
            for_the_point, sheet_wind = True, _lateen_close_hauled_wind(ship)
        for sail in candidates:
            name = _the_sail(ship, sail.id)
            wanted = yard_trim.wanted_sheet_angle(sail.curve_class, sheet_wind)
            reading = yard_trim.read_sheet(ship, sail)
            if (
                not reading.free
                and not reading.held_to_windward
                and abs(reading.angle - wanted) <= SHEET_TRIM_TOLERANCE
            ):
                standing.append(name)
                continue
            # close hauled with whole lateens set, every sheet is trimmed for the point's wind, as
            # a square rig's braces are (package 90, X-9; carried fault 160): before, for the wind
            # she had when the hands came to it, so that `trim for close hauled` after `full and
            # by` eased the xebec's sheets and bore her away from 74 degrees to 85. A ship with
            # none set has her sheets trimmed as they were
            angle_deg = None
            if for_the_point:
                angle_deg = round(units.rad_to_deg(wanted), 2)
            params = {"sail": sail.id, "angle_deg": angle_deg, "side": None, **extra_s}
            try:
                runner.start(ship, sheet_evos[sail.cls], sail.id, params)
            except OrderError as e:
                failed.append(_refused(name, e))
                failed_ids.append(sail.id)
                continue
            sheets_started.append(
                {"evolution": sheet_evos[sail.cls], "subject": sail.id, "params": params}
            )
            trimmed.append(name)
        _settle_call(ship, call_s, bool(trimmed))

    in_hand_words = ""
    if folded or busy:
        n = len(folded) + len(busy)
        in_hand_words = f"the {'yard is' if n == 1 else 'yards are'} being trimmed already" + (
            f", {len(folded)} still to brace taking the new angle" if folded else ""
        )
    if not started and not trimmed and not standing:
        if len(failed_ids) == 1 and failed_ids[0] in too_far:
            raise OrderError(too_far[failed_ids[0]])
        if in_hand_words and not folded:
            raise OrderError(f"{in_hand_words[0].upper()}{in_hand_words[1:]}; the trim stands.")
        if failed and not folded:
            raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
        if not folded:
            # package 37p: "no sail is set" was said of a ship lying to under her topsails
            # in a gale (the captain's trials), whose sheets are the fore-and-aft sails'
            square_set = any(sl.is_set for sl in ship.sails.values())
            what = "no fore-and-aft sail is set" if square_set else "no sail is set"
            raise OrderError(f"Nothing to trim: {what}." if do_sheets else "No yards to trim.")

    parts: list[str] = []
    if started:
        which = (
            f"the {object_name}"
            if object_name != "yards"
            else f"{number_words(len(started))} yard{'s' if len(started) != 1 else ''}"
        )
        how = yard_trim.difference_words(staggered)
        to = "to the wind" if point is None else f"for {point}, the wind to come"
        # none of them manned yet: said so, with why (`braces_only_wait`)
        waits = braces_only_wait(ship, started)
        parts.append(
            f"{f'{which} to be braced' if waits else f'Braced {which}'} {to}, "
            f"{units.rad_to_deg(awa):.0f}° "
            f"{units.wind_bearing_words(awa if sign > 0.0 else -awa)}"
            + (f", {how}" if how else "")
            + (f"; {waits}" if waits else "")
        )
        if from_sharp_up and not lateen_by_the_wind:
            # the two trims by the wind are two (`trim.UPPER_YARDS_IN_DEG`; Luce 1884, ch. XXIV,
            # "To Trim Yards", p. 418: the upper yards braced in for a breeze, over the lower in
            # light airs): a ship left sharp up by `brace sharp up` or by a tack and then given
            # `trim sails` has her upper yards braced in from it, and in the model is the slower
            # for it by the wind (a third to half a knot, the brig and the frigate). Nothing of
            # what she does is changed; the line says what was done.
            parts.append("the upper yards braced in from sharp up, level by level, as for a breeze")
    if trimmed:
        sheets = "sheet" if len(trimmed) == 1 and named_sheets is not None else "sheets"
        parts.append(f"trimming the {sheets} of {errors.join_names(trimmed, 'and')}")
    if standing:
        sheets = "sheet" if len(standing) == 1 else "sheets"
        verb_s = "stands" if len(standing) == 1 else "stand"
        parts.append(f"the {sheets} of {errors.join_names(standing, 'and')} {verb_s} as trimmed")
    if in_hand_words:
        parts.append(in_hand_words)
    off_deck = _yards_off_words(ship, down, gone)
    if off_deck:
        parts.append(off_deck)
    text = "; ".join(parts)
    text = text[0].upper() + text[1:] + "."
    off_ids = {y.id for y in down + gone}
    refused = [f for f, i in zip(failed, failed_ids, strict=True) if i in too_far]
    others = [
        f for f, i in zip(failed, failed_ids, strict=True) if i not in too_far and i not in off_ids
    ]
    if others:
        text += f" Not {errors.sentence_list(others)}."
    if refused:
        text += " " + " ".join(refused)
    data = {
        "verb": order.verb,
        "level": 1,
        "subjects": [s["subject"] for s in started + sheets_started],
        "evolutions": started + sheets_started,
        "trimmed_sheets": trimmed,
        "standing_sheets": standing,
        "failed": failed,
        "failed_subjects": failed_ids,
        "folded": folded,
        "in_hand": busy,
    }
    if order.verb != "trim":
        data.update({"object": object_name, "mode": "to the wind", "tack": d.tack})
    if point is not None:
        data.update({"point": point, "awa_deg": round(units.rad_to_deg(awa_signed), 1)})
    # an order whose braces log as one line logs its own line too (the runner writes no
    # "Man the braces" for them)
    grouped = any(x["params"].get("log_group") for x in started)
    yards_only = started and not trimmed and not standing and not grouped
    kind = "evolution.started" if yards_only else "sail.trimmed"
    return kind, text, data


# What a trim of the whole ship is answered with while she is hove to (package 37f; the
# owner's ruling): the words carry the cure.
HOVE_TO_TRIM_WORDS = "She is hove to; fill away before trimming, or brace a yard by name."
HOVE_TO_TRIM_SHEETS_WORDS = (
    "She is hove to, and the watch tends her sheets; fill away before trimming them, or "
    "work a sheet by name."
)


def lying_to(ship: Ship) -> bool:
    """Whether she is hove to, or heaving to: the record on the ship
    (`ship.extra["hove_to"]`), or the manoeuvre in hand."""
    if "hove_to" in ship.extra:
        return True
    return any(
        inst.evo.id in ("heave_to", "lie_a_try") and inst.script is not None
        for inst in getattr(ship.extra.get("evolutions"), "instances", None) or ()
    )


def _the_sail(ship: Ship, sail_id: str) -> str:
    """'the spanker': a sail as the trim's reply names it, by its file's first plain alias, the
    word the runner's lines for the same sheets name it by ("Man the spanker sheet.", "Trimmed
    the sheets of the spanker, ..."; `runner.part_name`), else its name in words (package 75,
    the lead's ruling (2) of 2026-11-09: the reply and the done line name a sail by the same
    word; the *Neufchatel*'s fore gaff sail "the fore-and-aft foresail", where it had said "the
    fore sail")."""
    return f"the {part_name(ship, sail_id)}"


def _every_yard(ship: Ship, yards: list[Spar]) -> bool:
    """Whether these are all the ship's yards (a trim of the whole ship, however said)."""
    every = [s for s in ship.spars.values() if s.is_yard]
    return len(every) > 1 and {y.id for y in yards} >= {y.id for y in every}


def _level_rank(ship: Ship, yard: Spar) -> int:
    """A yard's level, 0 for a course yard up to 3 for a royal's (`trim.by_level`), read from
    its order on its lower mast (`Ship.yard_level`; package 90, A5)."""
    return max(ship.yard_level(yard), 0)


# How near her close-hauled angle a hull with a whole lateen set is by the wind for her trim
# (`_lateen_hull_by_the_wind`): a point, JUDGEMENT.
LATEEN_BY_THE_WIND = units.POINT


def _lateen_hull_by_the_wind(ship: Ship) -> bool:
    """Whether a hull with a whole lateen set lies by the wind, her head within a point of her
    close-hauled angle off the true wind (`LATEEN_BY_THE_WIND`), where `trim sails` braces her
    square yards as sharp as their rigging allows, as `brace sharp up` does, and not to the
    lift's peak for the apparent wind nor in by level (the lead's nudge 114: a trap; JUDGEMENT).
    Measured on the tartane's file and the tartane and polacre probes by the wind in 15 kn, on
    either hand, each square yard drew the more the sharper it stood, to its limit: her file on
    the bad hand made 3.53 kn at 56 degrees from square, the trim's, and 3.97 at 64, the tack's;
    on the good hand 4.01 and 4.42. Trimmed so, she was slower than left alone. False for every
    ship with no whole lateen set, as is every committed file."""
    if not scripts.whole_lateens(ship):
        return False
    off = abs(units.wrap_pi(scripts.estimated_wind_from(ship) - ship.dyn.heading))
    return off <= scripts.close_hauled_true_angle(ship) + LATEEN_BY_THE_WIND


def _trim_targets(ship: Ship, res: resolve.Resolution) -> tuple[list[Spar], list[Sail]]:
    """What "trim the <sail>" lays hands on (spec M4 §7): for a square sail (or a
    studding sail) the yard it hangs from, braced to the wind; for a fore-and-aft sail
    its sheet; for a yard named outright, the yard. A sail not set has nothing to trim
    and is refused in words; a mixed group ("the topsails") is taken as it comes."""
    yards: list[Spar] = []
    sheets: list[Sail] = []
    not_set: list[str] = []
    for pid in res.ids:
        part = ship.parts[pid]
        name = _the_sail(ship, pid) if isinstance(part, Sail) else resolve.the(ship, pid)
        if isinstance(part, Spar):
            if part.cls == "lateen_yard":
                # called a yard but not braced (package 75): refused in the brace orders'
                # words, its sail trimmed with its sheet and vangs (`_yard_for` raises)
                _yard_for(ship, pid)
            if not part.is_yard:
                raise OrderError(
                    f"{name[0].upper()}{name[1:]} is not a yard; trim a sail or a yard."
                )
            if part not in yards:
                yards.append(part)
            continue
        if not isinstance(part, Sail):
            raise OrderError(f"{name[0].upper()}{name[1:]} is not a sail; trim a sail or a yard.")
        if not part.is_set:
            not_set.append(f"{name} is {part.describe_state()}")
            continue
        if part.is_fore_and_aft:
            sheets.append(part)
            continue
        yard = ship.yard_of(part)
        if yard is None:
            raise OrderError(f"{name[0].upper()}{name[1:]} has no yard to brace.")
        if yard not in yards:
            yards.append(yard)
    if not yards and not sheets:
        # nothing named is set: "the headsails" with every headsail furled, or one sail
        if len(not_set) == 1:
            raise OrderError(f"{not_set[0][0].upper()}{not_set[0][1:]}; there is no sail to trim.")
        raise OrderError(f"Nothing to trim: {errors.sentence_list(not_set)}.")
    return yards, sheets


def adjacent_yard_max_diff(lower: Spar, upper: Spar) -> float:
    """How far apart two adjacent yards on one mast may be braced while the sail
    between them is set, in radians (spec 3b §5, ADJACENT_YARD_MAX_DIFF_DEG).

    The upper sail's clews are sheeted to the lower yard's yardarms; braced apart,
    its foot is carried across the lower yard's lifts. The spec reads the arc from
    the yards themselves: the shorter yard's half-length over the longer's, taken as
    an angle (a topsail yard three-quarters of its lower yard gives 43 degrees),
    never less than ADJACENT_YARD_FLOOR_DEG so that the small trims of spec §2.2
    always pass. No source gives a figure (RigGeometryNotes §6)."""
    a, b = lower.length_m / 2.0, upper.length_m / 2.0
    short, long_ = min(a, b), max(a, b)
    arc = short / long_ if long_ > 0.0 else 0.0
    return max(units.deg_to_rad(ADJACENT_YARD_FLOOR_DEG), arc)


_SPREAD = (SailState.SET, SailState.GOOSE_WINGED, SailState.SHEETED)  # clews at the yardarms


def _pending_braces(ship: Ship) -> dict[str, float]:
    """Where yards already ordered round are going: a brace evolution's target."""
    runner = ship.extra.get("evolutions")
    out: dict[str, float] = {}
    for inst in getattr(runner, "instances", None) or []:
        evo = getattr(inst, "evo", None)
        params = getattr(inst, "params", {}) or {}
        if getattr(evo, "id", None) == "brace" and "target_angle" in params:
            out[inst.subject_id] = float(params["target_angle"])
    return out


def _yard_refusals(ship: Ship, proposed: dict[str, float]) -> dict[str, str]:
    """Yards an order may not brace where it would, each with the one reason: first a
    studding sail boom out on the yardarm that would go aft beyond BOOM_FOUL_BRACE_DEG
    (spec 3b §7), then the adjacent-yards rule (spec 3b §5) for the rest, which judges
    the yards refused as lying where they are. So nothing is refused twice."""
    booms = _boom_refusals(ship, proposed)
    rest = {yid: a for yid, a in proposed.items() if yid not in booms}
    return {**booms, **_adjacent_refusals(ship, rest)}


def _lee_side(angle: float) -> str | None:
    """The side whose yardarm goes aft with the yard at this signed brace angle."""
    if abs(angle) < 1e-9:
        return None
    return "larboard" if angle > 0 else "starboard"  # + : starboard yardarm forward


def _pending_rig_outs(ship: Ship) -> set[str]:
    """The booms already ordered out: a rig-out evolution in hand or waiting."""
    runner = ship.extra.get("evolutions")
    return {
        inst.subject_id
        for inst in getattr(runner, "instances", None) or []
        if getattr(getattr(inst, "evo", None), "id", None) == "rig_out_studdingsail_boom"
    }


def _booms_out(ship: Ship, yard: Spar) -> list[Spar]:
    """The studding sail booms rigged out (or ordered out) on this yard."""
    going = _pending_rig_outs(ship)
    return [
        b
        for b in ship.spars.values()
        if b.cls == "studdingsail_boom"
        and b.parent == yard.id
        and not b.wrecked
        and (b.rigged_out or b.id in going)
    ]


def _boom_refusals(ship: Ship, proposed: dict[str, float]) -> dict[str, str]:
    """Yards this order would brace beyond BOOM_FOUL_BRACE_DEG from square with the
    studding sail boom on the yardarm going aft rigged out: the boom would lie against
    the lee rigging (spec 3b §7). Bracing no sharper than a yard lies is never refused."""
    foul = units.deg_to_rad(BOOM_FOUL_BRACE_DEG)
    out: dict[str, str] = {}
    for yid, target in proposed.items():
        yard = ship.spars[yid]
        if abs(target) <= foul + 1e-6:
            continue
        now = yard.brace_angle
        if now * target > 0 and abs(target) <= abs(now) + 1e-6:
            continue  # coming in, or holding, on the same side
        lee = _lee_side(target)
        if any(b.side == lee for b in _booms_out(ship, yard)):
            out[yid] = (
                f"Rig in the studdingsail boom before bracing the "
                f"{resolve.display_name(ship, yid)} sharper."
            )
    return out


def boom_fouled_by_brace(ship: Ship, boom: Spar) -> str | None:
    """Why this studding sail boom cannot be rigged out now, or None: its yard braced (or
    ordered braced) beyond BOOM_FOUL_BRACE_DEG with this boom's yardarm the one aft
    (spec 3b §7)."""
    yard = ship.parent_of(boom)
    if yard is None or not yard.is_yard:
        return None  # the ringtail boom runs out on the spanker's boom
    angle = _pending_braces(ship).get(yard.id, yard.brace_angle)
    if abs(angle) <= units.deg_to_rad(BOOM_FOUL_BRACE_DEG) + 1e-6:
        return None
    if boom.side != _lee_side(angle):
        return None
    return f"The {resolve.display_name(ship, yard.id)} is braced too sharp for the boom to go out."


def _adjacent_refusals(ship: Ship, proposed: dict[str, float]) -> dict[str, str]:
    """Yards this order would brace too far from the yard above or below them on the
    same mast while the sail between them is set (spec 3b §5), each with the reason.

    `proposed` maps yard ids to the signed angles the order gives them; every other
    yard is taken where it is going (an order already given) or where it lies. The
    whole-mast aback rule and the studding sail boom rule come before this in the
    orders that have them, so a yard is not refused twice."""
    pending = _pending_braces(ship)

    def angle(y: Spar) -> float:
        return proposed.get(y.id, pending.get(y.id, y.brace_angle))

    masts: list[Spar] = []
    for yid in proposed:
        mast = ship.mast_of(ship.spars[yid])
        if mast is not None and mast not in masts:
            masts.append(mast)
    out: dict[str, str] = {}
    for mast in masts:
        on_mast = sorted(
            (
                y
                for y in ship.spars.values()
                if y.is_yard and not (y.wrecked or y.sent_down) and ship.mast_of(y) is mast
            ),
            key=lambda y: y.height_m,
        )
        for lower, upper in zip(on_mast, on_mast[1:], strict=False):
            if lower.id not in proposed and upper.id not in proposed:
                continue
            sail = ship.sail_of(upper)
            if sail is None or sail.wrecked or sail.state not in _SPREAD:
                continue
            apart = abs(angle(upper) - angle(lower))
            allowed = adjacent_yard_max_diff(lower, upper)
            if apart <= allowed + 1e-6:
                continue
            moved, other = (upper, lower) if upper.id in proposed else (lower, upper)
            if moved.id in out:
                continue
            sail_name = resolve.display_name(ship, sail.id)
            mast_word = resolve.display_name(ship, mast.id).replace(" mast", "")
            out[moved.id] = (
                f"The {resolve.display_name(ship, moved.id)} cannot be braced so far from the "
                f"{resolve.display_name(ship, other.id)} while the {sail_name} is set "
                f"({units.rad_to_deg(apart):.0f}° apart, {units.rad_to_deg(allowed):.0f}° at "
                f"most); brace the {mast_word} yards together, or clew up the {sail_name}."
            )
    return out


def _yard_for(ship: Ship, pid: str) -> Spar:
    """The yard an object of 'brace' names: a yard itself, or a square sail's yard."""
    part = ship.parts[pid]
    name = resolve.display_name(ship, pid)
    if isinstance(part, Spar):
        if part.is_yard:
            return part
        sail = ship.sail_of(part)
        # a lateen yard has vangs in place of braces (package 75; Falconer 1780, VANGS), and
        # so has a settee's, its peak brace the English vangs (Lescallier 1791 p. 390; Ext
        # §5.1): the settee named as itself, not as a lug sail
        settee = sail is not None and sail.settee
        vangs = part.cls in ("gaff", "boom", "lateen_yard") or settee
        how = " it is trimmed with its sheet and vangs" if vangs else ""
        what = "settee" if settee else f"{sail.cls} sail" if sail else ""
        hint = f"; the {what} on it is not braced;{how}" if sail else f";{how}"
        hint = hint.rstrip(";")
        raise OrderError(f"The {name} is a {part.cls.replace('_', ' ')}, not a yard{hint}.")
    if isinstance(part, Sail):
        yard = ship.yard_of(part)
        if yard is not None and yard.is_yard:
            return yard
        if part.settee:
            raise OrderError(
                f"The {name} has no braces to its yard; a settee is trimmed with its sheet."
            )
        raise OrderError(
            f"The {name} is a {part.cls} sail; it has no yard to brace. Trim it with its sheet."
        )
    if isinstance(part, Line) and part.cls == "brace":
        return ship.spars[part.of]
    raise OrderError(f"You brace yards; the {name} is {_what(ship, part)}.")


# ---------------------------------------------------------------------------
# Level 0: lines
# ---------------------------------------------------------------------------


def _sheet_home(ship: Ship, order: Order, vocab: Vocabulary) -> Result:
    """'Sheet home the fore topsail': its sheets hauled home and belayed; a
    fore-and-aft sail's sheet hauled flat aft. Level 0, at once."""
    _no_stray_modifiers(order, {"manner", "home"})
    res = resolve.resolve(ship, order.object or "", order.side_word, "sheet home")
    sails: list[Sail] = []
    for pid in res.ids:
        part = ship.parts[pid]
        if not isinstance(part, Sail):
            raise errors.wrong_kind(
                "sheet home",
                resolve.display_name(ship, pid),
                _what(ship, part),
                "sails",
                _sail_hint(ship, part),
            )
        sails.append(part)
    texts: list[str] = []
    failed: list[str] = []
    changes: list[dict[str, Any]] = []
    for sail in sails:
        name = resolve.the(ship, sail.id)
        parted = [ln for ln in ship.sheets_of(sail) if ln.state is LineState.PARTED]
        if parted:
            # a sail is not sheeted home on a sheet that is gone (package 31b, playtest
            # 11's finding 7): the one sheet left would only make it flog the worse
            names = errors.join_names([resolve.the(ship, ln.id) for ln in parted], "and")
            verb = "is" if len(parted) == 1 else "are"
            failed.append(f"{names} {verb} parted; reeve a new one before {name} is sheeted home")
            continue
        sheets = list(ship.sheets_of(sail))
        if not sheets:
            failed.append(f"{name} has no sheet to haul")
            continue
        moved = False
        if sail.is_fore_and_aft:
            # flat aft: the working sheet hauled to the sail's floor (package 32e)
            reading = yard_trim.read_sheet(ship, sail)
            geo = yard_trim.sheet_geometry(ship, sail)
            if reading.free or reading.held_to_windward or reading.angle > geo.floor + 1e-6:
                yard_trim.set_sheet_angle(ship, sail, geo.floor)
                moved = True
        else:
            for ln in sheets:
                if ln.hauled < 1.0 - 1e-9 or ln.state is LineState.FREE:
                    moved = True
                ln.hauled = 1.0
                ln.state = LineState.BELAYED
        if not moved:
            failed.append(f"{name} is sheeted home already")
            continue
        changes.append({"sail": sail.id, "sheets": [ln.id for ln in sheets]})
        if sail.is_fore_and_aft:
            texts.append(
                f"Hauled the {resolve.display_name(ship, sail.id)} sheet flat aft; {name} "
                f"{yard_trim.angle_words(sail.sheet_angle)}."
            )
        else:
            texts.append(f"Sheeted home {name}.")
    if not changes:
        if len(failed) == 1:
            raise OrderError(failed[0][0].upper() + failed[0][1:] + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = " ".join(texts)
    if failed:
        text += " Not done: " + errors.sentence_list(failed) + "."
    data = {
        "verb": "sheet home",
        "level": 0,
        "subjects": [c["sail"] for c in changes],
        "side": res.side,
        "changes": changes,
        "failed": failed,
    }
    return "line.hauled", text, data


def _line_action(ship: Ship, order: Order, vocab: Vocabulary) -> Result:
    verb = order.verb
    # Hauling a bowline is work for hands (spec 3b §4), so it may name them; and a
    # bowline hauled is the weather one unless a side is said ("haul the fore bowline").
    bowlines_hauled = verb == "haul" and "bowline" in (order.object or "")
    allowed = {"fathoms", "a_little", "manner", "home", "sheet_to"}
    _no_stray_modifiers(order, allowed | ({"hands_from"} if bowlines_hauled else set()))
    sheet_to = order.modifiers.get("sheet_to")  # "to windward", "to leeward" (package 32e)
    if sheet_to and verb not in ("haul", "ease"):
        raise OrderError(f"'{verb}' was understood, but 'to windward' belongs with 'haul'.")
    if "home" in order.modifiers and verb != "haul":
        raise OrderError(f"'{verb}' was understood, but 'home' and 'aft' belong with 'haul'.")
    side_word = order.side_word
    if bowlines_hauled and side_word is None:
        side_word = "weather"
    res = resolve.resolve(ship, order.object or "", side_word, verb)
    lines: list[Line] = []
    for pid in res.ids:
        part = ship.parts[pid]
        if isinstance(part, Line) and not part.is_standing:
            lines.append(part)
            continue
        if isinstance(part, Line):
            raise OrderError(
                f"The {resolve.display_name(ship, pid)} "
                f"{'are' if pid.split('.')[-1].endswith('s') or '.shrouds' in pid else 'is'} "
                f"standing rigging; set up with deadeyes and lanyards, not {verb}ed."
            )
        raise errors.wrong_kind(
            verb,
            resolve.display_name(ship, pid),
            _what(ship, part),
            "lines",
            _line_hint(ship, part),
        )
    if verb == "haul" and any(ln.cls == "bowline" for ln in lines):
        return _haul_bowlines(ship, order, vocab, res, lines)
    lines = _pick_sheets(ship, lines, verb, res.side is not None, sheet_to)

    steps = 1.0
    if "fathoms" in order.modifiers:
        steps = float(order.modifiers["fathoms"])
    if order.modifiers.get("home"):
        steps = math.inf  # all the way: home, aft, flat
    manner = order.modifiers.get("manner")
    side_note = resolve.side_phrase(res.side, res.side_word)

    texts: list[str] = []
    failed: list[str] = []
    data: dict[str, Any] = {
        "verb": verb,
        "level": 0,
        "subjects": [ln.id for ln in lines],
        "side": res.side,
        "changes": [],
    }
    kind = {"haul": "line.hauled", "ease": "line.eased", "check": "line.eased"}.get(
        verb, f"line.{verb.replace(' ', '_')}"
    )
    for line in lines:
        name = resolve.the(ship, line.id)
        if side_note and res.kind != "part":
            name = f"the {side_note} {resolve.family_name(ship, line.id)}"
        try:
            text, change = _one_line(ship, line, verb, steps, name, sheet_to)
        except OrderError as e:
            # Of several lines ("both sides", "the topsail sheets"), the ones
            # that cannot be worked are reported and the rest are worked.
            failed.append(str(e))
            continue
        if manner:
            text = text.replace(";", f", {manner};", 1)
        texts.append(text)
        data["changes"].append(change)
    if not data["changes"]:
        if len(failed) == 1:
            raise OrderError(failed[0])
        raise OrderError(f"Nothing done: {errors.sentence_list(_lower(f) for f in failed)}.")
    data["subjects"] = [c["line"] for c in data["changes"]]
    text = " ".join(texts)
    if failed:
        text += " Not done: " + errors.sentence_list(_lower(f) for f in failed) + "."
        data["failed"] = failed
    return kind, text, data


def _lower(sentence: str) -> str:
    """'The main brace is parted.' -> 'the main brace is parted.', for a list."""
    return sentence[0].lower() + sentence[1:] if sentence else sentence


def _pick_sheets(
    ship: Ship, lines: list[Line], verb: str, side_said: bool, sheet_to: str | None
) -> list[Line]:
    """Of a fore-and-aft sail's pair of sheets named without a side (package 32e), the
    one the order means: the lee sheet (the working one), the weather sheet 'to
    windward', and for 'let go' whichever is belayed. Eased or checked on a sail her cast holds
    (`scripts.cast_holds`), the one belayed where one only is, the sheet that holds it: the
    weather sheet of a head sail held aback in the cast (the reader's finding on 06b65dd: `ease
    the jib sheet`, the jib held aback in a cast, was refused "The larboard jib sheet is already
    eased right off", the lee sheet's state and not why). On every other hull, eased or checked,
    the sheet that holds the sail by the general rule (`_holding_sheet`; package 133, carried
    fault 42), and for every other order the lee sheet. Other lines pass as they are."""
    out: list[Line] = []
    pairs: dict[str, list[Line]] = {}
    for ln in lines:
        target = ship.parts.get(ln.of)
        sheet = ln.cls == "sheet" and isinstance(target, Sail) and target.is_fore_and_aft
        if sheet and ln.side is not None and not side_said:
            pairs.setdefault(target.id, []).append(ln)
        else:
            out.append(ln)
    for sid, pair in pairs.items():
        sail = ship.sails[sid]
        if len(pair) < 2:
            out.extend(pair)
        elif sheet_to:
            chosen = yard_trim.working_sheet(ship, sail, sheet_to)
            out.append(chosen if chosen is not None else pair[0])
        elif verb == "let go":
            belayed = [ln for ln in pair if ln.state is LineState.BELAYED]
            out.extend(belayed or pair)
        else:
            belayed = [ln for ln in pair if ln.state is LineState.BELAYED]
            if verb in ("ease", "check") and len(belayed) == 1 and scripts.cast_holds(ship, sid):
                out.append(belayed[0])
                continue
            holding = _holding_sheet(ship, sail, pair) if verb in ("ease", "check") else None
            if holding is not None:
                out.append(holding)
                continue
            chosen = yard_trim.working_sheet(ship, sail, None)
            out.append(chosen if chosen is not None else pair[0])
    return out


def _holding_sheet(ship: Ship, sail: Sail, pair: list[Line]) -> Line | None:
    """The sheet that holds a fore-and-aft sail, for `ease` and `check` said without a side
    (package 133, carried fault 42): the one belayed where one only is, and reading as the sheet
    at work (`trim.read_sheet`): the weather sheet of a staysail held aback hove to, of a head
    sail in stays. None where both are belayed or neither (the lee sheet is then the order's, as
    it was), and on a hull with a whole lateen, whose sheets are picked by her cast's rule
    alone (`scripts.cast_holds`, above). The slack sheet cannot be eased: "ease the foresail
    sheet", the cutter hove to with her fore staysail aback on the larboard sheet, was refused
    "The starboard fore staysail sheet is already eased right off." Hove to, the sheets worked
    are those in use (Luce 1884, ch. XXXIV, "To heave to": the staysail sheet hauled to
    windward; Luce 1866, ch. XXVI: she is regulated "by easing off, or hauling aft, the spanker
    and jib sheets"); that the order said without a side means that sheet is judgement on them.
    `haul aft` is not of this rule: it hauls the lee sheet and draws the sail."""
    if scripts.has_whole_lateen(ship):
        return None
    belayed = [ln for ln in pair if ln.state is LineState.BELAYED]
    if len(belayed) != 1:
        return None
    working = yard_trim.read_sheet(ship, sail).working
    return belayed[0] if working is None or working is belayed[0] else None


def _one_line(
    ship: Ship, line: Line, verb: str, steps: float, name: str, sheet_to: str | None = None
) -> tuple[str, dict[str, Any]]:
    """Work one line; the sentence and the change, or OrderError with the reason."""
    if line.state is LineState.PARTED:
        raise OrderError(
            f"{name[0].upper()}{name[1:]} is parted; it must be spliced or rove afresh."
        )
    target = ship.parts.get(line.of)
    fore_and_aft_sheet = line.cls == "sheet" and isinstance(target, Sail) and target.is_fore_and_aft
    if verb == "let go":
        if line.state is LineState.FREE:
            raise OrderError(f"{name[0].upper()}{name[1:]} is already running free.")
        line.state = LineState.FREE
        if fore_and_aft_sheet:
            # let fly: the sheet runs out; the sail flogs unless its other sheet holds it
            line.hauled = 0.0
            line.held_side = None
            reading = yard_trim.refresh_reading(ship, target)
            sail_name = resolve.the(ship, target.id)
            if reading.free:
                target.shivering = True
                text = f"Let fly {name}; {sail_name} flogging."
            else:
                where = yard_trim.side_name(reading.side or 1.0)
                text = (
                    f"Let go {name}; {sail_name} lies to {where}, "
                    f"{yard_trim.angle_words(reading.angle)}."
                )
            return text, {"line": line.id, "state": "free", "sail": target.id}
        return f"Let go {name}; it ran free.", {"line": line.id, "state": "free"}
    if verb == "belay":
        line.state = LineState.BELAYED
        if fore_and_aft_sheet:
            yard_trim.refresh_reading(ship, target)
        return f"Belayed {name}.", {"line": line.id, "state": "belayed"}
    if fore_and_aft_sheet:
        return _work_sheet(ship, line, target, verb == "haul", steps, name, sheet_to)
    text, change = _haul_or_ease(ship, line, verb == "haul", steps, name)
    line.state = LineState.BELAYED
    return text, change


def _work_sheet(
    ship: Ship,
    line: Line,
    sail: Sail,
    hauling: bool,
    steps: float,
    name: str,
    sheet_to: str | None,
) -> tuple[str, dict[str, Any]]:
    """Haul or ease a fore-and-aft sail's sheet a fathom of its fall (times `steps`), or
    flat aft and right off, and read the sail's angle from it (package 32e). Hauled 'to
    windward' the sheet holds the sail aback on the weather side; of a pair, hauling one
    sheet lets the other run. Returns the sentence and the change."""
    geo = yard_trim.sheet_geometry(ship, sail)
    home = math.isinf(steps)
    did = "Hauled" if hauling else "Eased"
    recover = hauling and line.state is LineState.FREE
    was = line.hauled if line.state is not LineState.FREE else 0.0
    if home or (sheet_to == "weather" and hauling and steps == 1.0):
        # flat aft, right off; a sheet hauled over to windward is hauled aft with it
        new = 1.0 if hauling else 0.0
    else:
        fall = steps * yard_trim.FATHOM_M / geo.scope_m
        new = max(0.0, min(1.0, was + (fall if hauling else -fall)))
    sail_name = resolve.the(ship, sail.id)
    if abs(new - was) < 1e-9 and not recover and not sheet_to:
        state = "hard in" if hauling else "eased right off"
        raise OrderError(f"{name[0].upper()}{name[1:]} is already {state}.")
    line.hauled = new
    line.state = LineState.BELAYED
    if line.side is None:
        # a boom's one sheet: held over to windward when so ordered, else lying to leeward
        lee = yard_trim.side_name(yard_trim.lee_side_sign(ship))
        weather = "larboard" if lee == "starboard" else "starboard"
        if sheet_to == "weather":
            line.held_side = weather
        elif sheet_to == "lee":
            line.held_side = lee if yard_trim.keeps_its_side(sail) else None
        elif hauling and yard_trim.keeps_its_side(sail) and line.held_side == weather:
            # hauled with no side said, a whole lateen's sheet held to what is now the weather
            # side is hauled on the lee, as `trim sails` trims it: on the bad hand its cloth is
            # pressed against its mast, never hauled aback across her deck (the owner's answer
            # T-sh of 2026-12-05; the owner's run, `haul in the mainsail sheet` in the trim's
            # place, was "…; aback." and spun). Said "to windward", it is hauled there.
            line.held_side = lee
        elif not hauling and not yard_trim.keeps_its_side(sail):
            # eased, a whole lateen's sheet keeps the side it is drawn to, as its trim does
            # (package 90, A1d; the lead's nudge 108): cleared, its cloth was read on its yard's
            # side, on the bad hand to windward of its mast, and she was held aback
            line.held_side = None
    else:
        # of a pair, the sheet worked is the one that holds the sail: the other runs
        for other in ship.sheets_of(sail):
            if other is not line and other.state is LineState.BELAYED:
                other.state = LineState.FREE
                other.hauled = 0.0
    reading = yard_trim.refresh_reading(ship, sail)
    sail.shivering = False
    how = ""
    if home:
        how = " flat aft" if hauling else " right off"
    elif sheet_to == "weather":
        how = " to windward"
    elif sheet_to == "lee":
        how = " to leeward"
    if abs(new - was) < 1e-9 and recover:
        did = "Hauled"
        how = " taut and belayed it"
    aback = "; aback" if reading.held_to_windward else ""
    text = f"{did} {name}{how}; {sail_name} now {yard_trim.angle_words(reading.angle)}{aback}."
    change = {
        "line": line.id,
        "sail": sail.id,
        "hauled": round(new, 3),
        "sheet_angle": reading.angle,
        "held_to_windward": reading.held_to_windward,
    }
    return text, change


def _draw(ship: Ship, order: Order, vocab: Vocabulary) -> Result:
    """'Draw jib', 'let draw the jib' (Luce 1884, ch. XXIV, 'Missing Stays'; ch. XXXIV,
    'Sloops'): a fore-and-aft sail held to windward, or with its sheets let fly, is let
    draw: its lee sheet hauled aft to its trim and the weather one let go. Level 0, at
    once (package 32e)."""
    _no_stray_modifiers(order, {"manner"})
    res = resolve.resolve(ship, order.object or "", order.side_word, "draw")
    texts: list[str] = []
    failed: list[str] = []
    changes: list[dict[str, Any]] = []
    for pid in res.ids:
        part = ship.parts[pid]
        if not isinstance(part, Sail) or not part.is_fore_and_aft:
            raise errors.wrong_kind(
                "draw", resolve.display_name(ship, pid), _what(ship, part), "sails", ""
            )
        name = resolve.the(ship, pid)
        if not part.is_set:
            failed.append(f"{name} is {part.describe_state()}")
            continue
        if not ship.sheets_of(part):
            failed.append(f"{name} has no sheet")
            continue
        reading = yard_trim.read_sheet(ship, part)
        wanted = yard_trim.wanted_sheet_angle(part.curve_class, ship.dyn.apparent_wind_angle)
        if (
            not reading.free
            and not reading.held_to_windward
            and abs(reading.angle - wanted) <= SHEET_TRIM_TOLERANCE
        ):
            failed.append(f"{name} is drawing already")
            continue
        angle = yard_trim.set_sheet_angle(ship, part, wanted, None)
        part.shivering = False
        texts.append(f"Let draw {name}; the lee sheet hauled aft, {yard_trim.angle_words(angle)}.")
        changes.append({"sail": pid, "sheet_angle": angle})
    if not changes:
        if len(failed) == 1:
            raise OrderError(failed[0][0].upper() + failed[0][1:] + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = " ".join(texts)
    if failed:
        text += " Not done: " + errors.sentence_list(failed) + "."
    data = {
        "verb": "draw",
        "level": 0,
        "subjects": [c["sail"] for c in changes],
        "changes": changes,
    }
    return "line.hauled", text, data


def _line_hint(ship: Ship, part: Any) -> str:
    names: list[str] = []
    for ln in ship.lines_of(part):
        if ln.is_standing:
            continue
        fam = resolve.family_name(ship, ln.id)
        if fam not in names:
            names.append(fam)
    if isinstance(part, Sail):
        yard = ship.yard_of(part)
        if yard is not None:
            for ln in ship.lines_of(yard):
                fam = resolve.family_name(ship, ln.id)
                if fam not in names:
                    names.append(fam)
    if not names:
        return ""
    # the bowline last: it is hauled only on a wind, and the hint shows the first few
    names.sort(key=lambda n: n.endswith("bowline"))
    return "Name one of its lines: " + errors.join_names(f"the {n}" for n in names) + "."


def _haul_or_ease(
    ship: Ship, line: Line, hauling: bool, steps: float, name: str
) -> tuple[str, dict[str, Any]]:
    """Move what the line controls one step (times `steps`) and say what happened.

    `steps` of infinity is "home", "aft" or "flat": all the way in (or, on an
    ease, right off).
    """
    home = math.isinf(steps)
    did = "Hauled" if hauling else "Eased"
    # A line that was let go is taken up and belayed again by hauling on it,
    # even when there is nothing left to gain.
    recover = hauling and line.state is LineState.FREE
    target = ship.parts[line.of]

    if line.cls == "brace" and isinstance(target, Spar):
        sync_catharpins(ship)  # the limit as the lower rigging stands now
    if home and line.cls == "brace" and isinstance(target, Spar):
        steps = math.ceil(target.brace_limit / BRACE_STEP) + 1  # as far as it will go
    elif home:
        if line.hauled >= 1.0 - 1e-9 and not recover:
            raise OrderError(f"{name[0].upper()}{name[1:]} is already hauled home.")
        line.hauled = 1.0
        return f"Hauled {name} home.", {"line": line.id, "hauled": 1.0}

    if line.cls == "brace" and isinstance(target, Spar):
        # Sign convention (corrected contract, matching package 4): brace_angle is
        # positive when the yard is braced up for the starboard tack, starboard
        # yardarm forward and larboard yardarm aft. Hauling the larboard brace
        # pulls the larboard yardarm aft, so it increases the angle; hauling the
        # starboard brace decreases it.
        side_sign = 1.0 if line.side == "larboard" else -1.0
        delta = side_sign * BRACE_STEP * steps * (1.0 if hauling else -1.0)
        limit = target.brace_limit
        new = max(-limit, min(limit, target.brace_angle + delta))
        if abs(new - target.brace_angle) < 1e-9 and recover:
            return f"Hauled {name} taut and belayed it.", {"line": line.id, "yard": target.id}
        if abs(new - target.brace_angle) < 1e-9:
            where = "sharp up" if abs(target.brace_angle) >= limit - 1e-9 else "as far as it goes"
            raise OrderError(
                f"{resolve.the(ship, target.id)[0].upper()}{resolve.the(ship, target.id)[1:]} is "
                f"already braced {where} that way; it will come no further."
            )
        too_far = _yard_refusals(ship, {target.id: new}).get(target.id)
        if too_far is not None:
            raise OrderError(too_far)
        target.brace_angle = new
        text = f"{did} {name}; {resolve.the(ship, target.id)} now {_brace_words(new)}."
        return text, {"line": line.id, "yard": target.id, "brace_angle": new}

    # halyards, sheets of square sails, clewlines, tacks, downhauls and the rest:
    # a fraction hauled, 1 = home.
    delta = HOIST_STEP * steps * (1.0 if hauling else -1.0)
    new = max(0.0, min(1.0, line.hauled + delta))
    if abs(new - line.hauled) < 1e-9 and recover:
        return f"Hauled {name} taut and belayed it.", {"line": line.id, "hauled": new}
    if abs(new - line.hauled) < 1e-9:
        state = "hauled home" if hauling else "eased right off"
        raise OrderError(f"{name[0].upper()}{name[1:]} is already {state}.")
    line.hauled = new
    what = "home" if new >= 1.0 - 1e-9 else ("right off" if new <= 1e-9 else _tenths(new))
    text = f"{did} {name}; now {what}."
    return text, {"line": line.id, "hauled": new}


def _yard_kind(yard_id: str) -> str:
    """'topgallant' for fore.topgallant.yard, 'topsail', 'royal'; 'lower' for a lower yard
    (fore.yard, mizzen.crossjack.yard)."""
    words = yard_id.split(".")
    if len(words) < 3 or words[1] == "crossjack":
        return "lower"
    return words[1]


def _yard_kinds_words(ship: Ship, yards: list[Spar]) -> str:
    """'the topgallant and royal yards' when every yard of those kinds is named, else the
    yards by name: 'the fore topgallant yard and the royal yards'."""
    all_yards = [s for s in ship.spars.values() if s.is_yard]
    kinds: list[str] = []
    for y in all_yards:
        k = _yard_kind(y.id)
        if k not in kinds:
            kinds.append(k)
    named = {y.id for y in yards}
    whole: list[str] = []
    rest: list[str] = []
    for kind in kinds:
        of_kind = [y for y in all_yards if _yard_kind(y.id) == kind]
        mine = [y for y in of_kind if y.id in named]
        if not mine:
            continue
        if len(mine) == len(of_kind) and len(mine) > 1:
            whole.append(kind)
        else:
            rest.extend(resolve.the(ship, y.id) for y in mine)
    phrases = ([f"the {errors.join_names(whole, 'and', limit=8)} yards"] if whole else []) + rest
    return errors.join_names(phrases, "and", limit=8)


def _yards_off_words(ship: Ship, down: list[Spar], gone: list[Spar]) -> str:
    """The trim line's clause for the yards it could not brace because they are not aloft
    (package 31b; playtest 11's finding 8): 'the topgallant and royal yards are on deck',
    'the fore topgallant yard is carried away'."""
    clauses: list[str] = []
    if down:
        verb = "is" if len(down) == 1 else "are"
        clauses.append(f"{_yard_kinds_words(ship, down)} {verb} on deck")
    if gone:
        verb = "is" if len(gone) == 1 else "are"
        clauses.append(f"{_yard_kinds_words(ship, gone)} {verb} carried away")
    return " and ".join(clauses)


def _back_headsails(ship: Ship, order: Order, vocab: Vocabulary) -> Result | None:
    """`back the fore staysail` (package 37l; the review of gate 5c's playtests, G17): a
    headsail, which has no yard to lay aback, is backed by hauling its sheet over to
    windward, as `haul the fore staysail sheet to windward` does (package 32e; Luce 1884,
    ch. XXXIV, 'Sloops', 'To Heave to'). None when the object is not one or more
    jibs or staysails without a yard; the yards' own refusals then stand (a spanker or a
    gaff mainsail is not backed by this order)."""
    from freesail.orders.grammar import parse

    try:
        res = resolve.resolve(ship, order.object or "", order.side_word, order.verb)
    except OrderError:
        return None
    sails = [ship.parts.get(pid) for pid in res.ids]
    if not sails or not all(
        isinstance(s, Sail) and s.cls == "jibheaded" and ship.yard_of(s) is None for s in sails
    ):
        return None
    texts: list[str] = []
    done: list[dict[str, Any]] = []
    failed: list[str] = []
    kind = "line.order"
    for sail in sails:
        name = resolve.display_name(ship, sail.id)
        try:
            sheet = parse(ship, f"haul the {name} sheet to windward", vocab)
            kind, text, data = _execute(ship, sheet, vocab, frozenset(), None)  # one answer
        except OrderError as e:
            failed.append(_refused(f"the {name}", e))
            continue
        texts.append(text)
        done.append(data)
    if not done:
        if len(failed) == 1:
            raise OrderError(failed[0][0].upper() + failed[0][1:].rstrip(".") + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    head = f"Backed the {res.name}, its sheet hauled to windward: "
    text = head + " ".join(texts)
    if failed:
        text += " Not done: " + errors.sentence_list(failed) + "."
    subjects = [i for d in done for i in d.get("subjects", [])]
    return (
        kind,
        text,
        {
            "verb": order.verb,
            "level": 0,
            "backed": done,
            "failed": failed,
            "subjects": subjects,
        },
    )


def _brace_words(angle: float) -> str:
    deg = abs(units.rad_to_deg(angle))
    if deg < 0.5:
        return "square"
    tack = "starboard" if angle > 0 else "larboard"
    return f"braced {deg:.0f}° for the {tack} tack"


_TENTHS = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]


def _tenths(fraction: float) -> str:
    n = int(round(fraction * 10))
    n = max(1, min(9, n))
    return f"{_TENTHS[n]}-tenth{'s' if n > 1 else ''} hauled"


# ---------------------------------------------------------------------------
# Level 1: bowlines and catharpins (milestone 3b, spec 3b §3 and §4)
# ---------------------------------------------------------------------------


def _bowline_check(ship: Ship, line: Line) -> str | None:
    """Why this bowline cannot be hauled out now, or None. A bowline hauls the
    weather leech of a sail that is drawing, with its yard braced up for that side."""
    name = resolve.the(ship, line.id)
    if line.state is LineState.PARTED:
        return f"{name} is parted; it must be spliced or rove afresh"
    if line.bowline_hauled:
        return f"{name} is hauled out already"
    sail = ship.parts.get(line.of)
    if not isinstance(sail, Sail):
        return f"{name} has no sail to haul out"
    sail_name = resolve.the(ship, sail.id)
    if sail.wrecked or sail.state not in (SailState.SET, SailState.GOOSE_WINGED):
        state = "wrecked" if sail.wrecked else sail.describe_state()
        return f"{sail_name} is {state}; there is no leech to haul out"
    yard = ship.yard_of(sail)
    if yard is None:
        return f"{sail_name} has no yard; a bowline hauls out a square sail's leech"
    yard_name = resolve.the(ship, yard.id)
    if abs(yard.brace_angle) < units.deg_to_rad(BOWLINE_SLACK_ANGLE_DEG):
        return (
            f"{yard_name} is braced in to {abs(units.rad_to_deg(yard.brace_angle)):.0f}°; "
            "a bowline will not stand off the wind"
        )
    weather = "starboard" if yard.brace_angle > 0 else "larboard"
    if line.side != weather:
        return (
            f"{name} is on the lee side of {yard_name}, which is braced up for the {weather} "
            "tack; it is the weather leech that is hauled out"
        )
    return None


def _haul_bowlines(
    ship: Ship, order: Order, vocab: Vocabulary, res: resolve.Resolution, lines: list[Line]
) -> Result:
    """'Haul the weather bowlines', 'steady out the bowlines', 'haul the fore bowline':
    one evolution per bowline, four hands and a minute each (data/evolutions/
    haul_bowline.yaml). A bowline that cannot be hauled now is reported, the rest
    are hauled."""
    others = [ln for ln in lines if ln.cls != "bowline"]
    if others:
        names = errors.join_names([resolve.display_name(ship, ln.id) for ln in others], "and")
        raise OrderError(
            f"The bowlines are hauled out by hands, each in turn; haul them in an order of "
            f"their own, and the {names} in another."
        )
    evo = vocab.evolutions["haul"]["bowline"]
    checks = {ln.id: _bowline_check(ship, ln) for ln in lines}
    to_haul = [ln for ln in lines if checks[ln.id] is None]
    failed = [checks[ln.id] or "" for ln in lines if checks[ln.id] is not None]
    failed_ids = [ln.id for ln in lines if checks[ln.id] is not None]
    if not to_haul:
        if len(failed) == 1:
            raise OrderError(failed[0][0].upper() + failed[0][1:] + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    runner = runner_of(ship)
    extra, call = _hands_params(
        ship,
        order,
        [evo] * len(to_haul),
        _group_label("haul", res.name, None) if len(to_haul) > 1 else None,
    )
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    for ln in to_haul:
        try:
            texts.append(unsaid(runner, runner.start(ship, evo, ln.id, dict(extra))))
        except OrderError as e:
            failed.append(_refused(resolve.the(ship, ln.id), e))
            failed_ids.append(ln.id)
            continue
        started.append({"evolution": evo, "subject": ln.id, "params": dict(extra)})
    _settle_call(ship, call, bool(started))
    if not started:
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    said = order.verb_phrase
    head = "Steady out the bowlines!" if said == "steady out" else ""
    text = _summarise(ship, "haul", res.name, started, texts, failed)
    text = f"{head} {text}".strip()
    data = {
        "verb": "haul",
        "level": 1,
        "object": res.name,
        "side": res.side,
        "subjects": [s["subject"] for s in started],
        "evolutions": started,
        "failed": failed,
        "failed_subjects": failed_ids,
    }
    return "evolution.started", text, data


def _catharpins(ship: Ship, order: Order, vocab: Vocabulary) -> Result:
    """'Swifter in the catharpins [on the main]', 'ease the catharpins [on the main]':
    one evolution per lower mast, the boatswain's party's work (spec 3b §3). Without
    a mast named, every lower mast; the mast is read from the words of the order."""
    _no_stray_modifiers(order, {"manner", "hands_from"})
    swiftering = CATHARPIN_VERBS[order.verb]
    evo = vocab.evolutions[order.verb]
    words = order.verb_phrase.split()
    named = next(
        ({"mizen": "mizzen"}.get(w, w) for w in words if w in ("fore", "main", "mizzen", "mizen")),
        None,
    )
    masts = [s for s in ship.spars.values() if s.cls == "mast"]
    if named is not None:
        masts = [m for m in masts if m.id == f"{named}.mast"]
        if not masts:
            from freesail.evolutions.scripts import mast_inventory

            raise OrderError(f"She has no {named} mast; {mast_inventory(ship)}.")
    sync_catharpins(ship)
    count = number_words(int(round(CATHARPIN_GAIN_DEG)))
    failed: list[str] = []
    failed_ids: list[str] = []
    todo: list[tuple[Spar, str]] = []
    for mast in masts:
        name = resolve.the(ship, mast.id)
        if mast.wrecked:
            failed.append(f"{name} is carried away")
            failed_ids.append(mast.id)
            continue
        if swiftering and mast.swiftered_in:
            failed.append(f"the catharpins on {name} are swiftered in already")
            failed_ids.append(mast.id)
            continue
        if not swiftering and not mast.swiftered_in:
            failed.append(f"the catharpins on {name} are not swiftered in")
            failed_ids.append(mast.id)
            continue
        yards = [y for y in lower_yards(ship, mast) if y.rigged_brace_limit > 0]
        yard_names = errors.join_names([resolve.display_name(ship, y.id) for y in yards], "and")
        verb3 = "brace" if len(yards) != 1 else "braces"
        if not yards:
            gain = "; she has no yard on the lower mast there to brace the sharper"
        elif swiftering:
            gain = f"; the {yard_names} will brace {count} degrees sharper"
        else:
            gain = f"; the {yard_names} {verb3} as rigged again, {count} degrees less sharp"
        todo.append((mast, gain))
    if not todo:
        if len(failed) == 1:
            raise OrderError(failed[0][0].upper() + failed[0][1:] + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    runner = runner_of(ship)
    label = "swiftering in the catharpins" if swiftering else "easing the catharpins"
    extra, call = _hands_params(ship, order, [evo] * len(todo), label if len(todo) > 1 else None)
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    for mast, gain in todo:
        params = {"gain": gain, **extra}
        try:
            texts.append(unsaid(runner, runner.start(ship, evo, mast.id, params)))
        except OrderError as e:
            failed.append(_refused(resolve.the(ship, mast.id), e))
            failed_ids.append(mast.id)
            continue
        started.append({"evolution": evo, "subject": mast.id, "params": params})
    _settle_call(ship, call, bool(started))
    if not started:
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = " ".join(t.strip() for t in texts if t)
    if failed:
        text = (text + " Not done: " + "; ".join(failed) + ".").strip()
    data = {
        "verb": order.verb,
        "level": 1,
        "subjects": [s["subject"] for s in started],
        "evolutions": started,
        "failed": failed,
        "failed_subjects": failed_ids,
    }
    return "evolution.started", text, data


# ---------------------------------------------------------------------------
# Helm
# ---------------------------------------------------------------------------


def _not_riding(ship: Ship, order: Order) -> None:
    """At anchor or aground (package 34) the helm has no say and a manoeuvre no meaning:
    the order is refused in words, so that a book's 'keep her full' does not steer a
    ship at anchor through the night."""
    extra = getattr(ship, "extra", None) or {}
    if extra.get("aground"):
        raise OrderError(f"She is aground; '{order.verb_phrase}' must wait till she floats.")
    tackle = extra.get("ground_tackle")
    if tackle is not None and tackle.at_anchor():
        raise OrderError(f"She is at anchor; '{order.verb_phrase}' must wait till she weighs.")


def steer_as_given(ship: Ship, text: str) -> Result:
    """`steer <course>` carried out as given, with no judgement of the course against
    the wind (package 37m: a course shaped, a chase's or a manoeuvre's, whose judgement
    has been made already)."""
    from freesail.orders.grammar import parse

    order = parse(ship, text, load_vocabulary())
    _not_riding(ship, order)
    return _helm(ship, order, judge=False)


def manoeuvre_for_course(ship: Ship, evolution: str, params: dict[str, Any]) -> Result:
    """A tack or a wear ordered for a course (package 37m): `params` carries the course
    (`course_deg`) and whether she is kept full and by at the end (`full_and_by`); the
    manoeuvre ends by steering it (`evolutions.scripts.CourseToSteer`)."""
    from freesail.orders.grammar import parse

    vocab = load_vocabulary()
    order = parse(ship, "tack ship" if evolution == "tack" else "wear ship", vocab)
    _not_riding(ship, order)
    return _ship_evolution(ship, order, vocab, params)


def _a_routines_order(ship: Ship) -> bool:
    """Whether the order in hand is a standing order's firing and nobody's own word (its actor,
    kept on the ship while its handler runs: `core.world.ORDER_ACTOR`)."""
    from freesail.core.world import ORDER_ACTOR

    actor = str((getattr(ship, "extra", None) or {}).get(ORDER_ACTOR) or "")
    return actor.lower().startswith("standing order")


def _helm(ship: Ship, order: Order, judge: bool = True) -> Result:
    """An order to the helm. One the captain gives (`judge`) is the last she has: what waits its
    turn to go about for a course given before it is belayed once it is taken
    (`navigation.belay_for_a_later_course`; carried fault 571). Not so a point by a rule, to
    keep her sails full or clear of a sail: it is no course of his (`navigation.point_by_rule`)."""
    from freesail.orders import navigation

    by_rule = navigation.point_by_rule(ship, order)
    if not judge or (by_rule and navigation.manoeuvre_in_hand(ship) is not None):
        return _put_the_helm(ship, order, False)
    waited = [] if by_rule else navigation.goings_about_waiting(ship)
    kind, text, data = _put_the_helm(ship, order, judge)
    given = data.get("course", data.get("target_heading"))
    if waited:
        navigation.belay_for_a_later_course(ship, waited, given)
    if given is not None and order.verb not in HELM_VERBS and not by_rule:
        text += navigation.hold_behind_work(ship, given, True, data.get("judged", ""))
    return kind, text, data


def _put_the_helm(ship: Ship, order: Order, judge: bool) -> Result:
    from freesail.orders.navigation import last_course_given, let_go_held_course
    from freesail.orders.prompt import world_of

    dyn = ship.dyn
    mods = order.modifiers
    verb = order.verb
    _no_stray_modifiers(order, {"heading", "points", "direction", "manner"})
    if verb in HELM_VERBS and ("heading" in mods or "points" in mods):
        raise OrderError(
            f"'{order.verb_phrase}' takes no heading or points; it is the whole order."
        )
    if scripts.helm_lost(ship):
        # the helm shot away and no relieving tackles rove (package 116, card 5): a course,
        # full and by and the conning words are refused in the world's words, which say why
        # and what to order; before, each was logged as carried out and she did not answer.
        # In the words of her helm, the wheel or the tiller (package 90, A3)
        raise OrderError(scripts.helm_words(ship)["refusal"])
    if lying_to(ship) and (
        verb in ("keep her full", "steer") or ("points" in mods and verb not in HELM_VERBS)
    ):
        # A ship hove to has her helm a-lee by the manoeuvre and her yards set against
        # each other; a course is given her by filling away, not by the helm alone.
        # Package 33a found the starter book's "keep her full" bearing the schooner away
        # from her noon sight, her yards still aback in the record, so that a later
        # "heave to" was refused and no cast was made (package 32e): the helm orders
        # that give a course are refused while she lies to; the conning words and the
        # bare helm ("hard a-weather") are the deck's to give. The same while the
        # manoeuvre is in hand (the lead, 2026-09-30: "keep her full" fired in the twenty
        # seconds between "heave to" and the yards aback, on every passage of gate 5b).
        raise OrderError("She is hove to; fill away before giving her a course.")
    if "heading" in mods or verb == "keep her full" or verb in HELM_VERBS:
        # a course, full and by, or a word to the wheel: whatever course was held for want
        # of way is given up for it (package 37m; an order reckoned in points from her
        # course leaves it: she bears away to get the way)
        let_go_held_course(ship)
    else:
        # one kept for her sweeps is the last she was given, and this is a later
        ship.extra.pop("course_for_her_sweeps", None)

    if verb == "keep her full":
        dyn.helm_mode = HelmMode.FULL_AND_BY
        dyn.steady = False
        said = order.verb_phrase
        text = "Helm ordered: keep her full and by."
        if said not in ("keep her full", "full and by", "keep her full and by"):
            text = f"Helm ordered: {said}; keep her full and by."
        return "helm.order", text, {"helm_mode": HelmMode.FULL_AND_BY.value, "said": said}

    if verb in HELM_VERBS:
        return _conn(ship, order)

    base = dyn.target_heading if dyn.helm_mode is HelmMode.HEADING else dyn.heading
    # Toward the wind is toward the side the wind is on.
    windward = 1.0 if dyn.tack == "starboard" else -1.0
    given = last_course_given(ship) if judge and "heading" not in mods else None
    if given is not None:
        # going about or wearing: reckoned from the course she was last given, whose place it takes
        base = given
        wind = getattr(world_of(ship), "wind", None)
        windward = 1.0 if units.wrap_pi(float(wind.direction_from) - base) > 0.0 else -1.0

    if verb == "steer":
        if "heading" in mods and "points" in mods:
            # a course and a count of points in one order (package 37l: `steer south by
            # west half west` was steered west with "half" for a count of points): which
            # was meant cannot be told, and she is not steered on a guess
            raise OrderError(
                f"'{order.text}' gives a course ({mods.get('heading_text', '')}) and a "
                f"number of points ({_points_words(mods['points'])}); say one. A half or a "
                f"quarter point is said after the point it is reckoned from, toward "
                f"another: 'steer south by west half west', 'steer S by W 1/2 W'."
            )
        if "heading" in mods:
            target = units.wrap_2pi(mods["heading"])
            said = mods.get("heading_text", "")
        elif "points" in mods:
            direction = mods.get("direction")
            if direction is None:
                raise OrderError(
                    "Steer how many points which way? Say 'up', 'off', "
                    "'to starboard' or 'to larboard'."
                )
            sign = {"starboard": 1.0, "larboard": -1.0, "up": windward, "off": -windward}[direction]
            target = units.wrap_2pi(base + sign * units.points_to_rad(mods["points"]))
            way = direction if direction in ("up", "off") else f"to {direction}"
            said = f"{_points_words(mods['points'])} {way}"
        else:
            raise OrderError(
                "Steer where? Give a compass point ('south-west by west'), degrees ('245') "
                "or points ('two points to starboard')."
            )
    else:
        points = float(mods.get("points", 1.0))
        sign = windward if verb == "come up" else -windward
        target = units.wrap_2pi(base + sign * units.points_to_rad(points))
        said = _points_words(points)

    # the one judgement of the course against her head and the wind (package 37m; the
    # owner's ruling 3 of 2026-10-09): across the wind she is put about, worn or gybed for
    # it, the manoeuvre ending on it; nearer the wind than she will lie on the other tack,
    # put about or worn for that tack and kept full and by; in the wind's eye, steered as
    # given and warned; and the line says which
    judged = None
    if given is not None:
        let_go_held_course(ship)
    if judge:
        from freesail.orders import boat as boat_orders
        from freesail.orders.navigation import judge_course

        towed = boat_orders.in_tow(ship)
        if towed is not None and _a_routines_order(ship):
            # ...but only by the word of whoever commands her. A ROUTINE of the standing orders
            # that trims the helm for her sails ("keep her full": bear away a point when the
            # wind draws ahead) has nothing to keep full while her boat tows her, and is not
            # carried out: it turned the boat off the bearing she had been ordered, on a tow
            # toward the wind, which is what a tow is for (player A's must on e701175a)
            now = units.format_heading(float(ship.extra["tow"]["bearing_rad"]))
            raise OrderError(
                f"She is in tow of her boat, to the {now}: the helm follows the boat, and a "
                "standing order does not turn her. A course given by whoever commands her does."
            )
        if towed is not None:
            # in tow of her boat a course is the boat's bearing, as the tow's own order gives
            # it, and is not weighed against the wind: the boat pulls where she is told
            # (carried fault 541: `steer 15` three times "too near the wind to be laid", her
            # sails coming in and the launch ahead, and nothing named the order that served)
            from freesail.orders.prompt import world_of

            turned = boat_orders.tow_to(world_of(ship), towed, target)
            shown = units.format_heading(target)
            text = f"Helm ordered: steer {shown}. She is in tow: {turned[:1].lower()}{turned[1:]}"
            data = {
                "helm_mode": dyn.helm_mode.value,
                "target_heading": dyn.target_heading,
                "verb": verb,
                "points": mods.get("points"),
                "tow": True,
            }
            return "helm.order", text, data
        judged = judge_course(ship, target, helm_order=True)
        if judged.branch == "helm":
            judged = None
    shown = units.format_heading(target)
    said_text = str(mods.get("heading_text", ""))
    if verb == "steer" and "heading" in mods and any(f in said_text for f in "¼½¾"):
        # a course with a half or a quarter point (package 37l) is shown as the card has
        # it, and not as the whole point nearest it
        shown = f"{said_text} ({units.rad_to_deg(target):.0f}°)"
    if verb == "steer":
        text = f"Helm ordered: steer {shown}."
        if "points" in mods:
            text = f"Helm ordered: steer {said}; {shown}."
    else:
        text = f"Helm ordered: {verb} {said}; steer {shown}."
    if judged is not None and judged.branch not in ("aback", "gybe"):
        # put about, worn, kept full and by, or handed to the manoeuvre in hand: the helm
        # is the manoeuvre's or the full-and-by's, and the line says what she does
        from freesail.orders.navigation import carry_out

        carried, helm_data = carry_out(ship, judged)
        text = f"{text[:-1]}; {judged.words}." + (f" {carried}" if carried else "")
        data = {
            "helm_mode": dyn.helm_mode.value,
            "verb": verb,
            "points": mods.get("points"),
            "course": target,
            "judged": judged.branch,
            "helm": helm_data,
        }
        return "helm.order", text, data
    dyn.helm_mode = HelmMode.HEADING
    dyn.target_heading = target if judged is None else judged.course
    dyn.steady = False
    data = {
        "helm_mode": HelmMode.HEADING.value,
        "target_heading": dyn.target_heading,
        "verb": verb,
        "points": mods.get("points"),
    }
    if judged is not None:
        # steered into the wind's eye as given (she will be taken aback), or round by the
        # stern for a fore-and-after, her boom coming over: said, and notable for the eye
        from freesail.orders.navigation import hold_for_her_sweeps

        hold_for_her_sweeps(ship, judged.not_laid)
        text = f"{text[:-1]}; {judged.words}."
        data["judged"] = judged.branch
        if judged.branch == "aback":
            data["notable"] = True
    return "helm.order", text, data


def _conn(ship: Ship, order: Order) -> Result:
    """The conning words: steady, meet her, right the helm, helm a-lee, helm a-weather.

    'Steady' and 'meet her' give the helmsman the heading she has now to
    hold (he meets her swing with the opposite helm and steadies her there).
    'Right the helm' puts the rudder amidships and leaves it: she steers
    herself until the next helm order. 'Helm a-lee' and 'helm a-weather'
    put the rudder hard over, to windward or to leeward of her course, and
    leave it there, as the tack and the wear do for their turns.
    """
    dyn = ship.dyn
    verb = order.verb
    said = order.verb_phrase.replace("a lee", "a-lee").replace("a weather", "a-weather")
    said = said.replace("helms", "helm's")
    windward = 1.0 if dyn.tack == "starboard" else -1.0
    max_rudder = units.deg_to_rad(ship.hull.spec.rudder.max_angle_deg)
    data: dict[str, Any] = {"verb": verb, "said": said}
    if verb in ("steady", "meet her"):
        dyn.helm_mode = HelmMode.HEADING
        dyn.target_heading = units.wrap_2pi(dyn.heading)
        dyn.steady = False
        shown = units.format_heading(dyn.target_heading)
        if verb == "steady":
            text = f"Helm ordered: steady; steer {shown}."
            if said == "steady on":
                text = f"Helm ordered: steady on {shown}."
            elif said != "steady":
                text = f"Helm ordered: {said}; steady on {shown}."
        else:
            text = f"Helm ordered: {said}; met her swing with the helm, steady on {shown}."
        data.update({"helm_mode": HelmMode.HEADING.value, "target_heading": dyn.target_heading})
        return "helm.order", text, data
    dyn.helm_mode = HelmMode.RUDDER
    dyn.steady = False
    record = ship.extra.get("hove_to")
    if isinstance(record, dict):
        # lying to, the helm is the watch's to tend (package 37f); a conning word puts it
        # where the captain says and the watch leaves it there, tending the sheets alone,
        # until she fills away
        record["helm_by_order"] = True
    if verb == "right the helm":
        dyn.target_rudder = 0.0
        text = f"Helm ordered: {said}; rudder amidships."
    else:
        sign = windward if verb == "helm a lee" else -windward
        dyn.target_rudder = sign * max_rudder
        side = "starboard" if sign > 0 else "larboard"
        where = "to windward" if verb == "helm a lee" else "to leeward"
        way = "her head coming up to the wind" if verb == "helm a lee" else "her head paying off"
        text = (
            f"Helm ordered: {said}; rudder hard over {where} "
            f"({units.rad_to_deg(max_rudder):.0f}° to {side}), {way}."
        )
    data.update({"helm_mode": HelmMode.RUDDER.value, "target_rudder": dyn.target_rudder})
    return "helm.order", text, data


_POINT_WORDS = {1: "a point", 2: "two points", 3: "three points", 4: "four points"}


def _points_words(points: float) -> str:
    if points == int(points) and int(points) in _POINT_WORDS:
        return _POINT_WORDS[int(points)]
    if points == 0.5:
        return "half a point"
    if points == 1.5:
        return "a point and a half"
    if points - 0.5 == int(points - 0.5) and int(points - 0.5) in _POINT_WORDS:
        return f"{_POINT_WORDS[int(points - 0.5)].split()[0]} and a half points"
    return f"{points:g} points"


# ---------------------------------------------------------------------------
# Level 1: studding sail booms
# ---------------------------------------------------------------------------


def _boom_goes_with_its_sail(ship: Ship, part: Any) -> str | None:
    """Why a driver's boom is not rigged out or in by order, naming the shift that does it
    (package 75; docs/design/Design-ShipsEngineExtensions.md §17.11), or None for any other
    part. With nothing bent in the driver's place, the bending does the shift's work."""
    if not isinstance(part, Spar):
        return None
    driver = next((s for s in ship.sails_using(part) if scripts.driver_boom(ship, s) is part), None)
    if driver is None:
        return None
    name = part_name(ship, driver.id)
    if driver.state is SailState.UNBENT:
        do = f"bend the {name}"
        holder = storm._in_its_place(ship, driver)
        if holder is not None:
            do = f"shift the {part_name(ship, holder.id)} for the {name}"
    else:
        do = f"unbend the {name}"
        if driver.in_place_of is not None:
            do = f"shift the {name} for the {part_name(ship, driver.in_place_of)}"
    return (
        f"The {part_name(ship, part.id)} goes out and comes in with the {name}, not by itself; "
        f"{do}."
    )


def _boom_evolution(
    ship: Ship,
    order: Order,
    vocab: Vocabulary,
    skip: frozenset[str] = frozenset(),
    group: str | None = None,
) -> Result:
    """'Rig out' and 'rig in' a studding sail boom. The object is the boom
    ('the starboard fore topmast studdingsail boom') or the studding sail it
    carries ('the fore topmast studdingsails, both sides'); either way the
    evolution works on the boom (Luce 1884, ch. XXIII: "Rig out! Hoist away!").

    Package 32b: a bowsprit is taken too, for 'rig out the bowsprit', 'reef the
    bowsprit' and 'run in the bowsprit', the evolutions of a cutter's running
    bowsprit (reef_bowsprit.yaml, rig_out_bowsprit.yaml), which refuse a standing
    one in words; the vocabulary maps the verb and the spar's class to the file."""
    _no_stray_modifiers(order, {"manner", "hands_from"})
    verb = order.verb
    res = resolve.resolve(ship, order.object or "", order.side_word, verb)
    mapping: dict[str, str] = vocab.evolutions.get(verb, {})
    booms: list[Spar] = []
    for pid in res.ids:
        part = ship.parts[pid]
        boom: Spar | None = None
        if isinstance(part, Spar) and part.cls in mapping:
            boom = part
        elif isinstance(part, Sail) and part.cls == "studding":
            boom = ship.spar_of_role(part, "boom")
        if boom is None:
            with_its_sail = _boom_goes_with_its_sail(ship, part)
            if with_its_sail is not None:
                raise OrderError(with_its_sail)
            raise errors.wrong_kind(
                verb,
                resolve.display_name(ship, pid),
                _what(ship, part),
                "studding sail booms",
                "",
            )
        if boom.id not in skip and boom not in booms:
            booms.append(boom)
    if not booms:
        raise errors.NothingToDoError(f"Every boom of the {res.name} was already ordered.")
    runner = runner_of(ship)
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    failed: list[str] = []
    failed_ids: list[str] = []
    # a lee boom will not go out past the lee rigging (spec 3b §7); one out already is
    # left to the evolution's own reason
    fouled: dict[str, str] = {}
    if verb == "rig out":
        for boom in booms:
            if boom.cls != "studdingsail_boom":
                continue
            why = None if boom.rigged_out else boom_fouled_by_brace(ship, boom)
            if why is not None:
                fouled[boom.id] = why
    extra, call = _hands_params(
        ship,
        order,
        [mapping[b.cls] for b in booms if b.id not in fouled],
        _group_label(verb, res.name, group) if len(booms) > 1 else None,
    )
    for boom in booms:
        evo = mapping[boom.cls]
        if boom.id in fouled:
            failed.append(f"{resolve.the(ship, boom.id)}: {fouled[boom.id]}")
            failed_ids.append(boom.id)
            continue
        try:
            texts.append(unsaid(runner, runner.start(ship, evo, boom.id, dict(extra))))
        except OrderError as e:
            failed.append(_refused(resolve.the(ship, boom.id), e))
            failed_ids.append(boom.id)
            continue
        started.append({"evolution": evo, "subject": boom.id, "params": dict(extra)})
    _settle_call(ship, call, bool(started))
    if not started:
        if len(failed) == 1:
            reason = failed[0].split(": ", 1)[-1]
            raise OrderError(reason[0].upper() + reason[1:].rstrip(".") + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = _summarise(ship, verb, res.name, started, texts, failed)
    data = {
        "verb": verb,
        "level": 1,
        "object": res.name,
        "side": res.side,
        "subjects": [s["subject"] for s in started],
        "evolutions": started,
        "failed": failed,
        "failed_subjects": failed_ids,
    }
    return "evolution.started", text, data


# ---------------------------------------------------------------------------
# Wrecks and spare spars (package 30b): cut away, send down, shift a spar, the booms
# ---------------------------------------------------------------------------

CLEAR_WRECK = "clear_wreck"
SHIFT_SPAR = "shift_spar"

# A sound spar is sent down with its fellows, by the order that sends them all down.
_SEND_DOWN_ORDERS = {
    "topgallant_mast": "the topgallant masts go down together: 'send down the topgallant masts'",
    "royal_mast": "the royal masts go down with the topgallant masts: 'send down the "
    "topgallant masts'",
    "topmast": "the topmasts are struck together: 'strike the topmasts'",
    "studdingsail_boom": "a studding-sail boom is rigged in, not sent down: 'rig in the {name}'",
}


def _object_parts(ship: Ship, order: Order) -> list[Any]:
    """The parts an order's object names, or none if it names nothing this ship has."""
    if not order.object:
        return []
    try:
        res = resolve.resolve(ship, order.object, order.side_word, order.verb)
    except OrderError:
        return []
    return [ship.parts[pid] for pid in res.ids]


def _names_no_line(ship: Ship, order: Order) -> bool:
    """Whether the object is spars or sails, not lines: 'clear away' then clears a wreck."""
    found = _object_parts(ship, order)
    return bool(found) and not any(isinstance(p, Line) for p in found)


def _names_spars(ship: Ship, order: Order) -> bool:
    """Whether the object is spars alone: 'shift' then shifts a spar for a spare."""
    found = _object_parts(ship, order)
    return bool(found) and all(isinstance(p, Spar) for p in found)


def _names_bowsprit(ship: Ship, order: Order) -> bool:
    """Whether the object is a bowsprit: 'reef' then reefs a running one (package 32b)."""
    found = _object_parts(ship, order)
    return bool(found) and all(isinstance(p, Spar) and p.cls == "bowsprit" for p in found)


def _query(ship: Ship, order: Order) -> Result:
    """'The booms', 'the sail room' and 'the boatswain's store': what the ship's stores
    hold, in the log and never journaled (the World logs a `query.` kind as it is)."""
    from freesail.ship.parts import booms, cordage, ground_tackle, sail_room

    if order.verb == "the booms":
        return "query.booms", "\n".join(booms(ship).inventory_lines()), {}
    if order.verb == BOATSWAINS_STORE:
        return "query.cordage", "\n".join(cordage(ship).inventory_lines()), {}
    if order.verb == "the ground tackle":
        # the anchors and their cables (package 34)
        tackle = ground_tackle(ship)
        if tackle is None:
            return "query.ground_tackle", "She carries no ground tackle.", {}
        return "query.ground_tackle", "\n".join(tackle.describe()), {}
    return "query.sail_room", "\n".join(sail_room(ship).inventory_lines()), {}


# The verb's name as the vocabulary keys it (`vocabulary.key` drops the apostrophe).
BOATSWAINS_STORE = "the boatswains store"


# ---------------------------------------------------------------------------
# Level 1: a parted line rove afresh, or spliced (package 31b)
# ---------------------------------------------------------------------------

REEVE_VERBS = ("reeve", "splice")


def _reeve(ship: Ship, order: Order, vocab: Vocabulary) -> Result:
    """'Reeve a new <line>', 'reeve the <line> afresh', 'splice the <line>' (package 31b,
    playtest 11's finding 7): one reeve_line evolution a line, with hands and time, from
    the coil in the boatswain's store (a splice takes none and leaves the line an eighth
    the weaker). A sound line, standing rigging, a line that went with its spar and a
    store too short for the length are refused in words; of several lines, the ones that
    can be rove are, and the rest are reported."""
    _no_stray_modifiers(order, {"afresh", "manner", "hands_from"})
    splice = order.verb == "splice"
    res = resolve.resolve(ship, order.object or "", order.side_word, order.verb)
    lines: list[Line] = []
    for pid in res.ids:
        part = ship.parts[pid]
        if not isinstance(part, Line):
            raise errors.wrong_kind(
                order.verb,
                resolve.display_name(ship, pid),
                _what(ship, part),
                "lines",
                _line_hint(ship, part),
            )
        lines.append(part)
    runner = runner_of(ship)
    evo = vocab.evolutions[order.verb]
    extra, call = _hands_params(ship, order, [evo] * len(lines), None)
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    failed: list[str] = []
    failed_ids: list[str] = []
    for line in lines:
        name = resolve.the(ship, line.id)
        reason = scripts.reeve_refusal(ship, line, splice)
        if reason:
            failed.append(_lower(reason))
            failed_ids.append(line.id)
            continue
        params = {"line": line.id, "splice": splice, **extra}
        try:
            texts.append(unsaid(runner, runner.start(ship, evo, line.id, params)))
        except OrderError as e:
            failed.append(_refused(name, e))
            failed_ids.append(line.id)
            continue
        started.append({"evolution": evo, "subject": line.id, "params": params})
    _settle_call(ship, call, bool(started))
    if not started:
        if len(failed) == 1:
            raise OrderError(failed[0][0].upper() + failed[0][1:].rstrip(".") + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = " ".join(t.strip() for t in texts if t)
    if failed:
        text += " Not done: " + errors.sentence_list(f.rstrip(".") for f in failed) + "."
    data = {
        "verb": order.verb,
        "level": 1,
        "object": res.name,
        "side": res.side,
        "subjects": [s["subject"] for s in started],
        "evolutions": started,
        "failed": failed,
        "failed_subjects": failed_ids,
        "splice": splice,
    }
    return "evolution.started", text, data


def reeve_every_parted_line(ship: Ship, order: Order) -> Result:
    """'Reeve new lines' (package 73; the owner's first action, 2026-10-24: "reeve new
    lines" wanted the line named): every parted running line rove afresh in turn, one
    `reeve_line` evolution a line as `reeve a new <line>` starts it, the lines that went
    with a spar passed over with the reason; refused in words when nothing is parted."""
    from freesail.evolutions.repair_scripts import parted_running_lines

    lines = parted_running_lines(ship)
    gone = [
        ln
        for ln in ship.lines.values()
        if ln.state is LineState.PARTED and ln.wrecked and not ln.is_standing
    ]
    standing = [ln for ln in ship.lines.values() if ln.state is LineState.PARTED and ln.is_standing]
    if not lines:
        tail = ""
        if standing:
            names = errors.join_names([resolve.the(ship, ln.id) for ln in standing], "and")
            verb_word = "is" if len(standing) == 1 else "are"
            tail = (
                f" {names[0].upper()}{names[1:]} {verb_word} standing rigging: "
                "'set up the rigging'."
            )
        if gone:
            tail += " The lines that went with a spar are rove again when it is shifted."
        raise OrderError(f"No running line is parted; there is nothing to reeve.{tail}")
    runner = runner_of(ship)
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    failed: list[str] = []
    for line in lines:
        name = resolve.the(ship, line.id)
        reason = scripts.reeve_refusal(ship, line, False)
        if reason:
            failed.append(_lower(reason))
            continue
        try:
            texts.append(
                unsaid(
                    runner,
                    runner.start(ship, "reeve_line", line.id, {"line": line.id, "splice": False}),
                )
            )
        except OrderError as e:
            failed.append(_refused(name, e))
            continue
        started.append({"evolution": "reeve_line", "subject": line.id})
    if not started:
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    n = len(started)
    text = (
        f"Reeve new lines: {n} parted line{'s' if n != 1 else ''} to be rove in turn. "
        + " ".join(t.strip() for t in texts if t)
    )
    if failed:
        text += " Not done: " + errors.sentence_list(f.rstrip(".") for f in failed) + "."
    if standing:
        names = errors.join_names([resolve.the(ship, ln.id) for ln in standing], "and")
        verb_word = "is" if len(standing) == 1 else "are"
        text += (
            f" {names[0].upper()}{names[1:]} {verb_word} standing rigging, to be set up "
            "('set up the rigging')."
        )
    return (
        "evolution.started",
        text,
        {
            "verb": order.verb,
            "level": 1,
            "subjects": [s["subject"] for s in started],
            "evolutions": started,
            "failed": failed,
        },
    )


def _clear_wreck(ship: Ship, order: Order, vocab: Vocabulary) -> Result:
    """'Cut away the <part>', 'clear away the wreck of the <part>', 'clear the wreck', and
    'send down the <spar>' of a spar carried away: one clear_wreck evolution for each wreck
    the parts named are in (the whole wreck, whichever part of it is named), or for every
    wreck aboard when nothing is named. A sound part is refused in words that say what is
    done with it instead."""
    _no_stray_modifiers(order, {"manner", "hands_from"})
    send_down = order.verb == "send down"
    said = order.verb_phrase
    if not order.object:
        if send_down:
            raise OrderError(
                "Send down what? Name the spar carried away ('send down the wreck of the fore "
                "topgallant yard'), or send down sound spars together: 'send down the "
                "topgallant masts', 'send down the topgallant yards'."
            )
        subjects = scripts.wrecks(ship)
        if not subjects:
            raise OrderError(
                "There is no wreck aboard to clear: every spar stands and no sail hangs in rags."
            )
        name = "wrecks"
    else:
        res = resolve.resolve(ship, order.object, order.side_word, order.verb)
        name = res.name
        subjects = []
        refused: list[str] = []
        for pid in res.ids:
            part = ship.parts[pid]
            subject = _wreck_subject(ship, part, send_down)
            if isinstance(subject, str):
                refused.append(subject)
            elif subject not in subjects:
                subjects.append(subject)
        if not subjects:
            if len(refused) == 1:
                raise OrderError(refused[0].rstrip(".") + ".")
            raise OrderError(f"Nothing done: {errors.sentence_list(_lower(r) for r in refused)}.")
    runner = runner_of(ship)
    extra, call = _hands_params(
        ship,
        order,
        [CLEAR_WRECK] * len(subjects),
        "clearing the wreck" if len(subjects) > 1 else None,
    )
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    failed: list[str] = []
    failed_ids: list[str] = []
    for subject in subjects:
        p = dict(extra, part=subject.id)
        if send_down:
            p["send_down"] = True
        try:
            texts.append(unsaid(runner, runner.start(ship, CLEAR_WRECK, subject.id, p)))
        except OrderError as e:
            failed.append(_refused(resolve.the(ship, subject.id), e))
            failed_ids.append(subject.id)
            continue
        started.append({"evolution": CLEAR_WRECK, "subject": subject.id, "params": p})
    _settle_call(ship, call, bool(started))
    if not started:
        if len(failed) == 1:
            reason = failed[0].split(": ", 1)[-1]
            raise OrderError(reason[0].upper() + reason[1:].rstrip(".") + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = _summarise(ship, "clear", name, started, texts, failed)
    data = {
        "verb": order.verb,
        "said": said,
        "level": 1,
        "object": name,
        "subjects": [s["subject"] for s in started],
        "evolutions": started,
        "failed": failed,
        "failed_subjects": failed_ids,
    }
    return "evolution.started", text, data


def _wreck_subject(ship: Ship, part: Any, send_down: bool) -> Any:
    """The wreck a part named is in: the spar carried away (whichever part of its wreck
    was named), a blown-out sail's rags, or the refusal in words (a string)."""
    name = resolve.the(ship, part.id)
    if isinstance(part, Line):
        return (
            f"{name[0].upper()}{name[1:]} is a line; a line is let go or cast off. Name the spar "
            f"that carried away, or the sail"
        )
    root = scripts.wreck_root(ship, part)
    if root is not None:
        if root.sent_down:
            spar = resolve.the(ship, root.id)
            return f"The wreck of {spar} is cleared already; shift {spar} for a spare"
        return root
    if isinstance(part, Sail):
        if part.state is SailState.BLOWN_OUT:
            if send_down:
                return f"{name[0].upper()}{name[1:]} is blown out; unbend it to send it down"
            return part
        if part.state is SailState.UNBENT:
            return f"{name[0].upper()}{name[1:]} is unbent; there is nothing aloft to cut away"
        if send_down:
            short = name[4:]
            return (
                f"{name[0].upper()}{name[1:]} is not carried away; a sail is unbent and sent "
                f"down with 'unbend the {short}'"
            )
        return (
            f"{name[0].upper()}{name[1:]} is sound and {part.describe_state()}; there is no "
            f"wreck to cut away"
        )
    if isinstance(part, Spar):
        if part.sent_down:
            return f"{name[0].upper()}{name[1:]} is sent down on deck already, and sound"
        if send_down:
            how = _SEND_DOWN_ORDERS.get(part.cls)
            if (
                part.is_yard
                and part.parent
                and ship.spars[part.parent].cls
                in (
                    "topgallant_mast",
                    "royal_mast",
                )
            ):
                how = "the light yards go down together: 'send down the topgallant yards'"
            if how:
                return f"{name[0].upper()}{name[1:]} stands sound; " + how.format(
                    name=resolve.display_name(ship, part.id)
                )
            return (
                f"{name[0].upper()}{name[1:]} stands sound; only a spar carried away is sent "
                f"down by itself"
            )
        return f"{name[0].upper()}{name[1:]} stands sound; there is no wreck to cut away"
    return f"{name[0].upper()}{name[1:]} is not a spar or a sail"


def _shift_spar(ship: Ship, order: Order, vocab: Vocabulary) -> Result:
    """'Shift the <spar>' ('... for a spare'): a spar carried away, its wreck cleared,
    replaced by a spare of its class from the booms (shift_spar.yaml). With none aboard,
    or with the wreck still hanging, the runner's check refuses it in words."""
    _no_stray_modifiers(order, {"manner", "hands_from", SAIL_ROOM_MARK} | set(CANVAS_PARAMS))
    if "canvas_no" in order.modifiers or "heavy" in order.modifiers:
        raise OrderError("A spar has no canvas; say 'shift the <spar>', or '... for a spare'.")
    if "for" in order.modifiers:
        raise OrderError(
            f"A spar is shifted for a spare of its class from the booms, not for the "
            f"{order.modifiers['for']}; say 'shift the <spar> for a spare'."
        )
    res = resolve.resolve(ship, order.object or "", order.side_word, order.verb)
    spars = [ship.spars[pid] for pid in res.ids]
    # what is plain from the part itself is refused before the runner is asked (as a
    # sail's is, `_sail_check`); the runner's check says the rest (the wreck still
    # hanging, the spar below it gone, no spare aboard)
    sound = [s for s in spars if not s.wrecked]
    if len(sound) == len(spars):
        names = errors.join_names([resolve.display_name(ship, s.id) for s in sound], "and")
        verb = "is" if len(sound) == 1 else "are"
        raise OrderError(
            f"The {names} {verb} sound; only a spar carried away is shifted for a spare."
        )
    spars = [s for s in spars if s.wrecked]
    runner = runner_of(ship)
    extra, call = _hands_params(
        ship,
        order,
        [SHIFT_SPAR] * len(spars),
        _group_label("shift", res.name, None) if len(spars) > 1 else None,
    )
    started: list[dict[str, Any]] = []
    texts: list[str] = []
    failed: list[str] = []
    failed_ids: list[str] = []
    for spar in spars:
        p = dict(extra, part=spar.id)
        try:
            texts.append(unsaid(runner, runner.start(ship, SHIFT_SPAR, spar.id, p)))
        except OrderError as e:
            failed.append(_refused(resolve.the(ship, spar.id), e))
            failed_ids.append(spar.id)
            continue
        started.append({"evolution": SHIFT_SPAR, "subject": spar.id, "params": p})
    _settle_call(ship, call, bool(started))
    if not started:
        if len(failed) == 1:
            reason = failed[0].split(": ", 1)[-1]
            raise OrderError(reason[0].upper() + reason[1:].rstrip(".") + ".")
        raise OrderError(f"Nothing done: {errors.sentence_list(failed)}.")
    text = _summarise(ship, "shift", res.name, started, texts, failed)
    data = {
        "verb": order.verb,
        "level": 1,
        "object": res.name,
        "side": res.side,
        "subjects": [s["subject"] for s in started],
        "evolutions": started,
        "failed": failed,
        "failed_subjects": failed_ids,
    }
    return "evolution.started", text, data


# ---------------------------------------------------------------------------
# Whole-ship evolutions: tack, wear, heave to, fill away, and the milestone 3
# catalogue (send down the topgallant masts, box haul, lie a-try, scud ...)
# ---------------------------------------------------------------------------


def _lateen_in_stays_kn(ship: Ship) -> float | None:
    """The strong wind an ordered `tack ship` is warned of (`_warn_lateen_in_stays`), or None: a
    whole lateen set and the mean true wind over `navigation.LATEEN_TACK_KN`, and her head yards
    not abaft a bare foremast."""
    from freesail.orders import navigation

    kn = navigation.lateen_strong_wind_kn(ship)
    if kn is None or not callable(getattr(ship, "note", None)):
        return None
    head, _after = scripts.head_and_after_yards(ship)
    if scripts.head_yards_abaft_a_bare_mast(ship, head):
        return None
    return kn


def _warn_lateen_in_stays(ship: Ship, kn: float, params: dict[str, Any]) -> None:
    """An ordered `tack ship` with a whole lateen set in a strong wind (over
    `navigation.LATEEN_TACK_KN`, the mean true wind `put her about` reads): obeyed, never turned
    into a wear, and warned once, in words only (package 90, A1c; the lead's ruling; Forfait 1788
    p. 119). A note of the ship's, after the manoeuvre's first line, as `put her about` says its
    choice in a note; `put her about` and the course's judgement wear her there, or say why they
    tack. Not said of a ship whose head yards stand abaft a bare foremast (the polacre's,
    `scripts.head_yards_abaft_a_bare_mast`): her own line at "ready about" says what she will do
    in a fresh breeze and more (`scripts.READING_TACK_KN`; the lead's nudge 200).

    Where the order shifts her lateens in stays (`scripts.lateen_plan`), the warning says the
    cause of her slow tack and the order that serves, the tack's own line at "ready about"
    (`TackScript._say_slow_shift`) not said after it, so that she is warned once (the lead's
    nudges 286 and 287). Old, the xebec probe in 25 kn: "The wind 25 knots: a lateen is not put
    in stays in a strong wind; she is put in stays as ordered." """
    from freesail.orders import navigation

    words = (
        f"The wind {kn:.0f} knots{navigation.LATEEN_STAYS_WORDS}; she is put in stays as ordered"
    )
    if scripts.lateen_plan(ship, params, "stays").get("shift"):
        words += f"; {scripts.slow_shift_words(ship)}"
    ship.note(
        "notable",
        "ship.tack_warned",
        f"{words}.",
        data={"wind_kn": round(kn, 1), "lateen_tack_kn": navigation.LATEEN_TACK_KN},
    )


# The occasions of the lateens' practice, as the grammar reads them ("in going about": both).
_PRACTICE_OCCASIONS = {"stays": ("stays",), "wearing": ("wearing",), "both": ("stays", "wearing")}


def _lateen_practice(ship: Ship, order: Order) -> Result:
    """`leave the lateens in stays`, `shift the lateens in wearing`, "in going about" for both
    (package 90, A1b; Design-Package90-Engine.md §2.3 item 3): the ship's practice for her whole
    lateens' yards in going about, kept on her (`scripts.set_lateen_practice`) and read by the
    next tack or wear, or by one in hand whose change has not begun. Answered with the practice
    whole: "Her practice: the lateens left on the mast in stays, shifted in wearing." """
    _no_stray_modifiers(order, {LATEEN_OCCASION, LATEENS})
    if not scripts.has_whole_lateen(ship):
        raise OrderError(
            "She carries no whole lateen; 'leave' is said of a lateen's yard in going about, "
            "left on the mast."
        )
    occasion = order.modifiers.get(LATEEN_OCCASION)
    if not order.modifiers.get(LATEENS):
        name = f"the {order.object}" if order.object else "a sail"
        raise OrderError(
            f"The practice is the lateens' together, not {name}'s: 'leave the lateens in stays', "
            f"'shift the lateens in wearing'. To leave one in a single going about, say it after "
            f"the order: 'tack ship and leave the mizen'."
        )
    if occasion is None:
        raise OrderError(
            "Leave the lateens when? Say 'leave the lateens in stays', 'in wearing' or 'in going "
            "about'; or, for one going about, 'tack ship and leave the lateens'."
        )
    how = "leave" if order.verb == "leave" else "shift"
    practice = scripts.set_lateen_practice(ship, how, _PRACTICE_OCCASIONS[occasion])
    text = f"Her practice: {scripts.lateen_practice_words(ship, practice)}."
    data = {"verb": order.verb, "level": 1, "lateen_practice": practice}
    return "ship.lateen_practice", text, data


def _ship_evolution(
    ship: Ship, order: Order, vocab: Vocabulary, course: dict[str, Any] | None = None
) -> Result:
    allowed = {"tack", "manner", "hands_from"}
    if order.verb == "fill away":
        allowed.add("heading")  # "fill away and steer SW by W" (package 37f)
    if order.verb in ("tack ship", "wear ship"):
        allowed.add(LATEEN_CLAUSE)  # "and leave the lateens" (package 90, A1b)
    _no_stray_modifiers(order, allowed)
    evo = vocab.evolutions[order.verb]
    params: dict[str, Any] = {}
    if order.modifiers.get(LATEEN_CLAUSE):
        # which whole lateens the going about shifts round their masts and which it leaves on
        # them, over the ship's practice (`scripts.lateen_plan`): a plain dict of strings
        params["lateens"] = dict(order.modifiers[LATEEN_CLAUSE])
    if order.verb == "fill away":
        if "heading" in order.modifiers:
            # she is filled on the tack she is on, and the helm then has the course
            params["course_deg"] = round(units.rad_to_deg(order.modifiers["heading"]), 3)
        elif order.verb_phrase.split()[-1] in ("steer", "steering"):
            raise OrderError(
                "Fill away and steer where? Give a compass point ('fill away and steer "
                "south-west by west') or degrees, or say 'fill away' to fill her close-hauled "
                "on the tack she is on."
            )
    bare_poles = "bare poles" in order.verb_phrase
    if bare_poles:
        drawing = [
            sl
            for sl in ship.sails.values()
            if sl.is_set or sl.state in (SailState.SHEETED, SailState.GOOSE_WINGED)
        ]
        if drawing:
            names = errors.join_names([resolve.display_name(ship, sl.id) for sl in drawing], "and")
            raise OrderError(
                f"She has sail set ({names}); take it in to wear under bare poles, "
                f"or say 'wear ship'."
            )
        params["bare_poles"] = True
    if evo == "furl_all":
        loose = [
            sl
            for sl in ship.sails.values()
            if sl.state not in (SailState.FURLED, SailState.UNBENT, SailState.BLOWN_OUT)
            and not sl.wrecked
        ]
        if not loose:
            raise OrderError("Every sail is furled already.")
    if "tack" in order.modifiers:
        if order.verb != "heave to":
            raise OrderError(
                f"'{order.verb}' takes no tack; the ship goes onto the other one. "
                f"'Heave to on the larboard tack' is the order that takes one."
            )
        params["tack"] = order.modifiers["tack"]
    if evo in ("heave_to", "lie_a_try"):
        # refused at once, not after the hands have shortened sail for eight minutes
        # (package 36's finding on the merchant passage's book, which gave `heave to`
        # twice: the script's own check came late and left the yards half braced)
        if "hove_to" in ship.extra:
            if evo == "heave_to" and scripts.lying_to_canvas_short(ship):
                # lying to under more than her lying-to canvas in a wind that wants it, which her
                # watch's line names this order for: she is laid to again under it (the lead's
                # nudge 188, item 6)
                params[scripts.LAID_TO_AGAIN] = True
            else:
                raise OrderError("She is hove to already; fill away before heaving to again.")
        in_hand = getattr(ship.extra.get("evolutions"), "instances", None) or []
        if any(
            inst.evo.id in ("heave_to", "lie_a_try") and inst.script is not None for inst in in_hand
        ):
            raise OrderError("She is heaving to already.")
    if course:
        params.update(course)  # a tack or a wear for a course (package 37m)
    runner = runner_of(ship)
    extra, call = crew_orders.take_hands_from(ship, order, [evo])
    params.update(extra)
    # an ordered tack warned of a strong wind at the order says it once: the tack is told so, and
    # says nothing of her lateens at "ready about" (`scripts.STAYS_WARNED`)
    stays_kn = _lateen_in_stays_kn(ship) if evo == "tack" and not course else None
    if stays_kn is not None:
        params[scripts.STAYS_WARNED] = True
    canvas: tuple[str, list[dict[str, Any]]] = ("", [])
    try:
        if evo == "heave_to":
            canvas = _lying_to_canvas_first(ship, runner, vocab, params)
        # its wait kept from the runner's line only where her lying-to canvas comes first and
        # one line says the reefs and the heave-to behind them; every other ship's order begins
        # by the call it always made, so that a runner of the old form
        # (`start(ship, evolution, subject, params)`) still serves it
        kept = {"say_wait": False} if canvas[0] else {}
        text = runner.start(ship, evo, SHIP_SUBJECT, params, **kept)
    except OrderError:
        _settle_call(ship, call, False)
        raise
    _settle_call(ship, call, True)
    if canvas[0]:
        text = canvas[0]  # the reefs and the heave-to behind them, in one line
    from freesail.orders.navigation import manoeuvre_ordered

    manoeuvre_ordered(ship, evo)  # gives up a course held for her, or one she waits to go for
    if stays_kn is not None:
        _warn_lateen_in_stays(ship, stays_kn, params)  # package 90, A1c
    if order.verb_phrase.split()[0] in ("gybe", "jibe"):
        # The later word for wearing a fore-and-aft vessel: the boom comes
        # over as the wind crosses the stern. The period word is wear.
        text = (
            "Gybe, that is, wear ship (the period word); the boom will come over as the "
            "wind crosses her stern. " + text
        )
    if bare_poles:
        text = "Under bare poles: hands in the weather fore rigging for a sail. " + text
    data = {
        "verb": order.verb,
        "level": 1,
        "subjects": [SHIP_SUBJECT],
        "evolutions": canvas[1] + [{"evolution": evo, "subject": SHIP_SUBJECT, "params": params}],
        "failed": [],
    }
    return "evolution.started", text, data


def _lying_to_canvas_first(
    ship: Ship, runner: Any, vocab: Vocabulary, params: dict[str, Any]
) -> tuple[str, list[dict[str, Any]]]:
    """A heave-to's lying-to canvas, given at the order (`scripts.LYING_TO_CANVAS_KN`; the lead's
    nudge 188): where she takes it (`scripts.lying_to_canvas_wanted`, decided here and written in
    the heave-to's params, `scripts.LYING_CANVAS`), the reefs it wants not yet in
    (`scripts.lying_to_reefs`) are started as their own orders start them, with the hands those
    would have, marked (`scripts.CANVAS_REEF`) so that the heave-to waits behind them and their
    start and any wait for hands are said by this one line: "Hands to close-reef the main topsail
    and reef the foresail, to heave to under her lying-to canvas; she is laid to when they are
    done, her main staysail set." Her rig's sails it is laid to under that are not standing
    (`scripts.lying_to_sets`: her main topsail and her fore lateen, furled, in the gear or being
    taken in) are set first, as their own orders set them, marked (`scripts.CANVAS_SET`), and their
    reefs given behind them; a sail of them going up already is waited for, and reefed behind it
    (the lead's nudge 224): "Hands to set and close-reef the main topsail and set and reef the fore
    lateen in turn, ...", and under the canvas's line "Hands to set the fore lateen, to heave to;
    she is laid to when it is set." Returns the line and the work started, or "" and none where the
    heave-to would be refused (as before: nothing is started for it), wants no canvas and nothing
    set, has its reefs in and its sails standing already (it lays her to at once), or none could be
    started. A sail's work the runner refuses is said, "The main topsail is not reefed (...): she is
    laid to under what she has.", in the line or, where none of it started, by itself at the order,
    where it was dropped unsaid (the lead's nudge 233, A5)."""
    from freesail.evolutions import registry
    from freesail.evolutions.runner import part_name  # no cycle at load

    if not scripts.lateens_forward_of(ship, scripts.yards_to_back(ship)):
        return "", []  # a ship the rule does not reach: her heave-to and its params as before
    probe = scripts.HeaveToScript(ship, dict(params), {})
    probe.sets_coming = True  # the topsail it would lay to the mast is set by this order
    if probe.check({}) is not None or runner.refusal(ship, "heave_to", SHIP_SUBJECT, params):
        return "", []  # refused as before, and nothing started for it
    yards = probe.yards
    wanted = scripts.lying_to_canvas_wanted(ship, yards)
    params[scripts.LYING_CANVAS] = wanted
    notes = getattr(ship, "notes", None)
    at = len(notes) if isinstance(notes, list) else None  # the line goes before the work's own
    setting: dict[str, str] = vocab.evolutions.get("set", {})
    reefing: dict[str, str] = vocab.evolutions.get("reef", {})
    started: list[dict[str, Any]] = []
    doing: list[str] = []
    refused: list[str] = []  # the work the runner would not start, and why: said in the line

    def not_started(sail: Sail, done: str, err: OrderError) -> None:
        """Work of her canvas the runner refused: "the main topsail is not reefed (the main
        topsail is wrecked)", said in the line, where it was dropped unsaid (the lead's nudge 233,
        A5)."""
        why = str(err).strip().rstrip(".")
        refused.append(f"the {part_name(ship, sail.id)} is not {done} ({why[:1].lower()}{why[1:]})")

    def reef(sail: Sail, n: int) -> str:
        """Its canvas reef started, behind its setting if that is in hand: the words, or ""."""
        evo_id = reefing.get(evolution_key(sail, reefing, False, ship))
        if evo_id is None or n <= 0:
            return ""
        marked = {"reefs": n, scripts.CANVAS_REEF: True}
        try:
            runner.start(ship, evo_id, sail.id, marked, say_wait=False)
        except OrderError as err:
            not_started(sail, "reefed", err)  # she is laid to under what she has, and told so
            return ""
        started.append({"evolution": evo_id, "subject": sail.id, "params": marked})
        close = sail.reef_bands > 1 and sail.reefs + n >= sail.reef_bands
        return "close-reef" if close else "reef"

    going = {sl.id for sl in scripts.lying_to_going_up(ship, yards)}
    for sail in scripts.lying_to_sails(ship, yards):
        name = part_name(ship, sail.id)
        n = scripts.canvas_reefs_wanted(ship, sail, yards) if wanted else 0
        if sail in scripts.lying_to_sets(ship, yards):
            evo_id = setting.get(evolution_key(sail, setting, False, ship))
            if evo_id is None:
                continue
            marked = {scripts.CANVAS_SET: True}
            try:
                runner.start(ship, evo_id, sail.id, marked, say_wait=False)
            except OrderError as err:
                not_started(sail, "set", err)  # she is laid to under what she has, and told so
                continue
            started.append({"evolution": evo_id, "subject": sail.id, "params": marked})
            how = reef(sail, n)
            doing.append(f"set and {how} the {name}" if how else f"set the {name}")
        elif sail.id in going and (how := reef(sail, n)):
            doing.append(f"{how} the {name} as it is set")
    for sail, n in scripts.lying_to_reefs(ship, yards) if wanted else ():
        if any(x["subject"] == sail.id for x in started):
            continue
        how = reef(sail, n)
        if how:
            doing.append(f"{how} the {part_name(ship, sail.id)}")
    said = ""
    if refused:
        # the heave-to goes on without it, and lays her to under what she has
        cut = errors.join_names(refused, "and")
        said = f"{cut[:1].upper()}{cut[1:]}: she is laid to under what she has."
    if not started:
        if said:
            # none of it started: said at the order by itself, the heave-to's own line after it
            ship.note("notable", "evolution.failed", said, ship.name, {"evolution": "heave_to"})
        return "", []
    ids = {x["subject"] for x in started}
    turn = any(
        i.waiting
        for i in getattr(runner, "instances", ())
        if i.subject_id in ids and scripts.canvas_work(i.params)
    )
    hands_to = f"Hands to {errors.join_names(doing, 'and')}{' in turn' if turn else ''}"
    if wanted:
        stays = scripts.lying_to_staysails(ship)
        staysails = errors.join_names([part_name(ship, sl.id) for sl in stays], "and")
        text = (
            f"{hands_to}, to heave to under her lying-to canvas; she is laid to when they are "
            f"done{f', her {staysails} set' if stays else ''}."
        )
    else:
        one = len(started) == 1
        text = f"{hands_to}, to heave to; she is laid to when {'it is' if one else 'they are'} set."
    if said:
        text = f"{text} {said}"
    # said in the log as the heave-to's own first line is (the World leaves a started order's
    # line to the runner), before the lines of the reefs' hands
    outcome = registry.get("heave_to").on_start
    note = (
        outcome.severity,
        outcome.kind,
        text,
        ship.name,
        {
            "evolution": "heave_to",
            "reefs": [x["subject"] for x in started if x["params"].get(scripts.CANVAS_REEF)],
        }
        | (
            {"sets": sets}
            if (sets := [x["subject"] for x in started if x["params"].get(scripts.CANVAS_SET)])
            else {}
        ),
    )
    if at is not None and isinstance(notes, list) and getattr(ship, "notes", None) is notes:
        notes.insert(min(at, len(notes)), note)
    else:
        ship.note(*note)
    return text, started
