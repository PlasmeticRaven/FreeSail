"""The standing orders' runtime (spec M4 §3 and §4): every rule evaluated once a tick.

`World.tick` calls `Runtime.tick` last, after the physics, the crew and the bells, so
that a rule reads the tick's settled numbers and `at eight bells` fires on the bell's
own tick. One `ReadingsView` serves the whole pass: every rule of a tick reads the same
readings.

The three guards against thrashing (spec §3):

- **Durations debounce.** `for 2 minutes` is an accumulator of ship's time: the `when`
  condition must have held for that long, counted from the last tick it was false.
- **A `when` order is edge-triggered with a dwell.** Having fired, it is disarmed until
  its condition has been false for `STANDING_DWELL_S` seconds together and every
  evolution its firing started has ended (asked of the runner), and then it must hold
  for its duration again. A wind's shift it waits for ('veers a point') is spent when it
  fires and measured afresh from the wind it fired on (package 29b). An `at` order
  fires once per event; an `every` order fires on its interval whether or not the last
  firing's work is done, but never queues a second behind one still waiting for its
  parts.
- **The conflict rule by rank.** When a rule would give an order on a part that another
  rule's firing within the dwell gave a contrary order on, the senior's stands and the
  log says so: "Standing order 'x' (the master) countermanded by 'y' (the captain)."
  The junior's order is not given; a senior firing after a junior's is given, and the
  junior's is logged as countermanded. Two of one rank give the later precedence with
  a plain note. The grain (spec M5 open item 15, package 33c): a sail, a yard or a line
  is its own part, the helm one, a manoeuvre the helm's and every yard's, the lead the
  leadsman's, the log the log's, a bearing and the account the master's (`the
  reckoning`), a course shaped the helm's, and the ship's only what is left (the masts
  sent down, all work belayed); and a firing whose evolutions have all ended is done
  with, so an order after it is the next step and not a contrary one (`at wore then
  heave to`).

A failing `, if` is said in the log the first time and then once a watch while it goes
on failing (spec M5 open item 15; package 33c); an order held for a reading the ship has
not got (`sound the well`) waits, silent, in the book.

A firing is an ordinary order with an unusual actor: `World.submit(text, actor="standing
order 'x'")`, which the World logs as "By standing order 'x': taking in the royals." and
does not journal, since firings are a deterministic function of the seed and the journal
(spec §4). Everything here iterates in the order the book keeps, so two runs give one log.
"""

from __future__ import annotations

import contextlib
import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from freesail.api import readings as R
from freesail.core.clock import TICK_SECONDS
from freesail.core.events import Severity
from freesail.evolutions.runner import gerund
from freesail.orders import errors, resolve
from freesail.orders import grammar as imperative
from freesail.orders.errors import OrderError
from freesail.orders.vocabulary import load_vocabulary, normalise
from freesail.orders.work import AS_DONE
from freesail.standing.book import Book
from freesail.standing.rules import STANDING_DWELL_S, Rule

if TYPE_CHECKING:
    from freesail.core.world import World

__all__ = [
    "ACTOR_PREFIX",
    "Runtime",
    "action_parts",
    "contrary",
    "order_acts",
    "said_as_done",
    "undo_chain",
    "undoes",
    "where_words",
]

# The actor a firing carries; the World knows a firing by it (spec §4).
ACTOR_PREFIX = "standing order "

# Parts an order touches that are not parts of the ship's graph.
HELM = "the helm"
SHIP = "the ship"
CREW = "the watch"


@dataclass(frozen=True)
class ActionParts:
    """What one order lays hands on, for the conflict rule: its canonical verb, the parts
    it names (part ids, or the helm, the ship, the watch) and how it qualifies them."""

    text: str
    verb: str
    parts: frozenset[str]
    manner: frozenset[tuple[str, str]]

    def conflicts_with(self, other: ActionParts) -> frozenset[str]:
        """The parts on which the two give contrary orders: the same part with a different
        verb, or the same verb said otherwise (steer 90 against steer 180, one reef against
        two). The same order twice is a repetition, not a conflict."""
        shared = self.parts & other.parts
        if not shared:
            return frozenset()
        if self.verb == other.verb and self.manner == other.manner:
            return frozenset()
        return shared


@dataclass
class Firing:
    rule: Rule
    tick: int
    actions: list[ActionParts] = field(default_factory=list)
    # the evolutions the firing began (package 33c): once every one has ended its orders
    # are done with, and an order after them is the next step, not a contrary one
    started: list[Any] = field(default_factory=list)


# The gun deck's intentions by the thing each sets (package 70): the conflict rule reads
# two orders on one thing as contrary, and these as not.
GUNNERY_PARTS: dict[str, str] = {
    "engage": "the mark",
    "disengage": "the mark",
    "load": "the charge",
    "run out the guns": "the ports",
    "run in the guns": "the ports",
    "aim at": "the aim",
    "fire as they bear": "the firing",
    "fire by divisions": "the firing",
    "hold your fire": "the firing",
    "cease firing": "the firing",
    "fire": "the word",
    "fire on the roll": "the roll",
    "strike the colours": "the colours",
    "guns before sail": "the priority",
    "sail before guns": "the priority",
    # practice and resupply (between packages 72 and 73): the cask, the dumb show and the
    # gunner's filling
    "heave a cask overboard": "the cask",
    "exercise the guns": "the exercise",
    "cease exercising": "the exercise",
    "fill cartridges": "the filling",
    "cease filling": "the filling",
}


def action_parts(ship: Any, text: str) -> ActionParts:
    """Read an order for the parts it touches. An order that cannot be read (a side the
    ship has not got now) touches nothing, and the conflict rule lets it by."""
    vocab = load_vocabulary()
    try:
        order = imperative.parse(ship, text, vocab)
    except OrderError:
        return ActionParts(text, "", frozenset(), frozenset())
    spec = vocab.verbs[order.verb]
    manner = frozenset((k, str(v)) for k, v in sorted(order.modifiers.items()) if k != "hands_from")
    if order.verb in vocab.group_evolutions:
        parts: set[str] = set()
        for line in vocab.group_evolutions[order.verb]:
            parts |= action_parts(ship, line).parts
        return ActionParts(text, order.verb, frozenset(parts), manner)
    if spec.object in ("heading", "points") or order.verb in imperative_helm_verbs():
        return ActionParts(text, order.verb, frozenset({HELM}), manner)
    if spec.object == "navigation":
        # the master's work (package 33c, spec M5 open item 15): the lead is the
        # leadsman's, the log the log's, a bearing and the account the master's, and a
        # course shaped the helm's; none of them is the ship's, so `heave the lead` and
        # `heave to` are not contrary orders
        return ActionParts(text, order.verb, frozenset({_navigation_part(order.verb)}), manner)
    if order.verb in MANOEUVRES:
        # a manoeuvre is the helm's and the yards' (package 33c)
        yards = frozenset(s.id for s in ship.spars.values() if s.is_yard)
        return ActionParts(text, order.verb, frozenset({HELM}) | yards, manner)
    if spec.object in ("sail", "yards", "line"):
        if order.object is None:
            yards = frozenset(s.id for s in ship.spars.values() if s.is_yard)
            return ActionParts(text, order.verb, yards, manner)
        try:
            res = resolve.resolve(ship, order.object, order.side_word, order.verb)
        except OrderError:
            return ActionParts(text, order.verb, frozenset(), manner)
        return ActionParts(text, order.verb, frozenset(res.ids), manner)
    if order.verb in ("call all hands", "pipe down", "relieve the watch", "beat to quarters"):
        return ActionParts(text, order.verb, frozenset({CREW}), manner)
    if spec.object == "gunnery":
        # the gun deck's intentions (package 70): each its own thing, so that an aim and a
        # firing's doctrine are not contrary; two aims are
        part = GUNNERY_PARTS.get(order.verb, SHIP)
        return ActionParts(text, order.verb, frozenset({part}), manner)
    return ActionParts(text, order.verb, frozenset({SHIP}), manner)


# The ship's manoeuvres by their verbs (`data/vocabulary.yaml`): the helm's and the yards'.
MANOEUVRES: frozenset[str] = frozenset(
    {
        "tack ship",
        "wear ship",
        "heave to",
        "fill away",
        "box haul",
        "wear short round",
        "lie a try",
        "scud",
        "back and fill",
    }
)
# The navigation orders' parts, for the conflict rule (package 33c).
LEAD = "the lead"
LOG_LINE = "the log"
RECKONING = "the reckoning"


def _navigation_part(verb: str) -> str:
    if verb in ("heave the lead", "heave the deep sea lead"):
        return LEAD
    if verb == "heave the log":
        return LOG_LINE
    if verb == "shape a course for":
        return HELM
    return RECKONING


def imperative_helm_verbs() -> tuple[str, ...]:
    from freesail.orders.verbs import HELM_VERBS

    return tuple(HELM_VERBS) + ("keep her full",)


# The fight's orders said as done (package 73, spec M7 §11): a hail is no verb to turn.
FIGHT_SAID: dict[str, str] = {
    "marines fire by volley": "the marines to fire by volley",
    "marines fire at will": "the marines to fire at will",
    "marines hold your fire": "the marines to hold their fire",
    "marines to the tops": "the marines sent into the tops",
    "marines to the gangways": "the marines brought down to the gangways",
    "serve out the small arms": "serving out the small arms",
    "small arms fire at will": "the small-arms men to fire at will",
    "small arms hold your fire": "the small-arms men to hold their fire",
    "lay her aboard": "laying her aboard",
    "grapple her": "grappling her",
    "cast off the grapnels": "casting off the grapnels",
    "boarders away": "the boarders away",
    "repel boarders": "repelling boarders",
    **AS_DONE,  # package 90, A7: a ship's own sweeps
}


def said_as_done(ship: Any, text: str) -> str:
    """'take in the studdingsails' -> 'taking in the studdingsails', for the firing line."""
    words = normalise(text).replace(" , ", ", ").split()
    if not words:
        return text
    try:
        order = imperative.parse(ship, text)
        head = order.verb.split()[0]
        phrase_len = len(order.verb_phrase.split())
    except OrderError:
        head, phrase_len = words[0], 1
    else:
        # package 73: the fight's orders begin with a hail, not a verb ("marines, fire by
        # volley"), and are said as done in their own words
        said = FIGHT_SAID.get(order.verb)
        if said is not None:
            return said
    for i in range(min(phrase_len, len(words))):
        if words[i] == head:
            words[i] = gerund(head)
            return " ".join(words)
    words[0] = gerund(words[0])
    return " ".join(words)


class Runtime:
    """The book and its evaluation for one World."""

    def __init__(self, world: World):
        self.world = world
        self.book = Book(self)
        self._seen_log = len(world.log)
        self._firings: list[Firing] = []
        # the rule whose orders are being given now, for a station sentence among them
        # (`tell`/`ask the watcher`, package 31c): the log names the order as the speaker
        self.firing: Rule | None = None

    # -- arming --------------------------------------------------------------------------

    def arm(self, rule: Rule) -> None:
        """Set a rule's runtime state as when it is given or resumed: armed, the
        accumulators empty, an `every` order due one interval from now."""
        rule.armed = True
        rule.reset_edge()
        rule.started = []
        if rule.trigger.kind == "every":
            rule.next_due_tick = self.world.clock.tick + rule.trigger.interval_s

    # -- a book by name (package 40; spec M6 §4) -----------------------------------------

    def load_book(self, name: str, lines: list[str], actor: str, quiet: bool = False) -> list[str]:
        """A named book loaded: each line a standing order in the dialect, parsed against
        the ship and entered in the book under the name (`Rule.book`), the state of the
        rules-based captain's machine whose book it is; a line the ship refuses is said
        in the log and the rest still load; one line says what was loaded unless
        `quiet`. Returns the names of the rules entered. A rule of the same name already
        in the book (the player's own, or the state's reloaded for a new leg) is struck
        first when it is this book's, and refused when it is another's."""
        from freesail.standing import grammar as standing

        world = self.world
        ship = world.ship
        names: list[str] = []
        for text in lines:
            try:
                rule = standing.parse_standing(ship, text, given_tick=world.clock.tick)
            except OrderError as e:
                world.record(
                    Severity.ROUTINE,
                    "order.rejected",
                    f"The book '{name}' could not carry one of its orders ({text!r}): {e}",
                    actor=actor,
                    data={"order": text, "reason": str(e), "book": name},
                )
                continue
            same = self.book.get(rule.name)
            if same is not None and same.book == name:
                self.book.rules.remove(same)
            elif same is not None and _fitted_by_the_game(ship, same):
                # the player's rule of that name is the starter book's as the game fitted it to
                # her rig (`standing.book.fit_to_rig`): it stands, and no line says the book's
                # was refused for a rule the player never wrote (the lead's reading of part D
                # at 60af48e, item 6); as on a square rig, where the starter's is held whole
                continue
            elif same is not None:
                world.record(
                    Severity.ROUTINE,
                    "order.rejected",
                    f"The book '{name}' has a standing order '{rule.name}', and one of that "
                    f"name is held already ({same.officer}'s), which stands; the book's is "
                    f"not loaded.",
                    actor=actor,
                    data={"order": text, "book": name},
                )
                continue
            rule.book = name
            try:
                self.book.add(rule)
            except OrderError as e:
                world.record(
                    Severity.ROUTINE,
                    "order.rejected",
                    f"The book '{name}' could not enter '{rule.name}': {e}",
                    actor=actor,
                    data={"order": text, "reason": str(e), "book": name},
                )
                continue
            names.append(rule.name)
        if names and not quiet:
            world.record(
                Severity.ROUTINE,
                "standing.book_loaded",
                f"The book '{name}' loaded: {', '.join(names)}.",
                actor=actor,
                data={"book": name, "names": list(names)},
            )
        return names

    def unload_book(self, name: str, actor: str, quiet: bool = False) -> list[str]:
        """The named book unloaded: every rule entered under it struck from the book;
        one line says so unless `quiet`. Returns the names struck."""
        gone = [r for r in self.book.rules if r.book == name]
        if not gone:
            return []
        self.book.rules = [r for r in self.book.rules if r.book != name]
        names = [r.name for r in gone]
        if not quiet:
            self.world.record(
                Severity.ROUTINE,
                "standing.book_unloaded",
                f"The book '{name}' unloaded: {', '.join(names)}.",
                actor=actor,
                data={"book": name, "names": list(names)},
            )
        return names

    def books_loaded(self) -> list[str]:
        """The names of the books whose rules are in the book, in their first order."""
        out: list[str] = []
        for r in self.book.rules:
            if r.book and r.book not in out:
                out.append(r.book)
        return out

    # -- the tick ------------------------------------------------------------------------

    def tick(self) -> None:
        world = self.world
        # the events logged since the last pass, without copying the log (a day's log is
        # long; package 29 counts ticks a second)
        events = [world.log[i] for i in range(self._seen_log, len(world.log))]
        self._seen_log = len(world.log)
        if not self.book.rules:
            return
        view = world.readings
        tick = world.clock.tick
        self._firings = [f for f in self._firings if tick - f.tick < STANDING_DWELL_S]
        for rule in list(self.book.rules):
            if rule.belayed or rule.held is not None:
                continue  # a held order waits, silent, for the reading it is on (33c)
            kind = rule.trigger.kind
            if kind == "when":
                self._tick_when(rule, view)
            elif kind == "at":
                spec = R.EVENTS[rule.trigger.event or ""]
                for e in events:
                    if (
                        R.event_matches(spec, e.kind, e.data)
                        and e.actor != f"{ACTOR_PREFIX}'{rule.name}'"
                        # `at a hail` is a hail to her (carried fault 346): not her own, which
                        # is made in her log alone, nor two other ships' words to one another
                        and e.kind not in ("hail.made", "sail.spoke")
                    ):
                        self._fire(rule, view)
            elif kind == "every":
                if rule.next_due_tick is None:
                    rule.next_due_tick = rule.given_tick + rule.trigger.interval_s
                if tick >= rule.next_due_tick:
                    rule.next_due_tick += rule.trigger.interval_s
                    if self._still_queued(rule):
                        if self.say_held(rule, "queued"):
                            world.record(
                                Severity.ROUTINE,
                                "standing.held",
                                f"Standing order '{rule.name}' {rule.trigger.text}: held; the "
                                f"last firing's work is still waiting its turn.",
                                actor=f"{ACTOR_PREFIX}'{rule.name}'",
                                data={"name": rule.name},
                            )
                    else:
                        self.clear_held(rule, "queued")
                        self._fire(rule, view)

    def _tick_when(self, rule: Rule, view: R.ReadingsView) -> None:
        cond = rule.trigger.condition
        assert cond is not None
        holds = cond.holds(view, rule.memory)
        if rule.armed:
            if holds:
                rule.held_s += TICK_SECONDS
                if rule.held_s >= rule.trigger.duration_s:
                    self._fire(rule, view)
                    rule.armed = False
                    rule.held_s = 0.0
                    rule.clear_s = 0.0
                    # a shift fired on is spent: 'veers a point' is measured afresh from the
                    # wind it fired on, so the rule stands again once the wind has held for
                    # the dwell, and fires at the next point (package 29b; before, a wind
                    # that veered and stayed kept the condition true and the rule never
                    # stood again)
                    rule.spend_shifts(view)
            else:
                rule.held_s = 0.0
            return
        # disarmed: the dwell
        if holds:
            rule.clear_s = 0.0
        else:
            rule.clear_s += TICK_SECONDS
        if rule.clear_s >= STANDING_DWELL_S and not self._still_working(rule):
            rule.armed = True
            # the duration and the dwell start again; a wind's shift is still measured
            # from the direction it fired on (`Rule.spend_shifts`)
            rule.held_s = 0.0
            rule.clear_s = 0.0

    # -- the "held" lines: one a watch for each reason (package 37f) -----------------------

    def say_held(self, rule: Rule, reason: str) -> bool:
        """Whether a line saying this rule did nothing, for this reason, is to be said
        now: the first time, and then once a watch while it goes on (package 37f; the
        review of gate 5c's playtests, 8.2 under "The log"). A standing order with
        nothing to do said so at every firing: on the gate's merchant passage "in the
        Bay ... she is at anchor already" twenty-six times and "tend the sheets ... She
        is at anchor" twenty-one, one a glass. The reason is taken without its figures
        ("the distance to the Lizard is 14 miles by account, not under 12 miles" and the
        same at 13 are one reason), and each reason has its own line: an order held for
        one thing and then for another says both."""
        world = self.world
        watch = (world.clock.ship_time.date().isoformat(), world.clock.watch())
        key = _reason_key(reason)
        said = rule.held_said if isinstance(rule.held_said, dict) else {}
        if said.get(key) == watch:
            return False
        said = {k: v for k, v in said.items() if v == watch}  # earlier watches are done with
        said[key] = watch
        rule.held_said = said
        return True

    def clear_held(self, rule: Rule, prefix: str) -> None:
        """What held the rule holds it no longer (its `if` passed, its order was taken,
        its queue ran): the next time it is held for that, the line is said again."""
        said = rule.held_said
        if isinstance(said, dict):
            for key in [k for k in said if k.startswith(prefix)]:
                del said[key]

    def say_refused(self, order: str, reason: str) -> bool:
        """Whether the refusal of a firing's order is to be logged (`World.submit` asks):
        the first time for this order and this reason, then once a watch."""
        rule = self.firing
        return rule is None or self.say_held(rule, f"order:{order}:{reason}")

    # -- the runner's word on a firing's work ---------------------------------------------

    def _runner(self) -> Any:
        return (getattr(self.world.ship, "extra", None) or {}).get("evolutions")

    def _still_working(self, rule: Rule) -> bool:
        runner = self._runner()
        if runner is None or not rule.started:
            return False
        live = runner.instances
        return any(inst in live for inst in rule.started)

    def _still_queued(self, rule: Rule) -> bool:
        runner = self._runner()
        if runner is None or not rule.started:
            return False
        live = runner.instances
        return any(inst in live and inst.waiting for inst in rule.started)

    # -- firing --------------------------------------------------------------------------

    def _fire(self, rule: Rule, view: R.ReadingsView) -> None:
        world = self.world
        ship = world.ship
        actor = f"{ACTOR_PREFIX}'{rule.name}'"
        tick = world.clock.tick
        if rule.condition is not None and not rule.condition.holds(view, rule.memory):
            # the line the first time, then once a watch while the condition goes on
            # failing (spec M5 open item 15; package 33c: the gate's passage had a hundred
            # and fifty-seven of them, its two leads' `every ..., if` saying every ten
            # minutes that the run since noon was short)
            # (and since package 37f once a watch for each reason: `say_held`; the reason
            # is the clause that fails, as the order says it, whatever the reading is
            # now: "the distance to Falmouth is over 2 miles" is one reason at a mile
            # and at a mile and a half)
            failing = rule.condition.failing(view, rule.memory)
            if not self.say_held(rule, f"if:{failing.text if failing is not None else ''}"):
                return
            world.record(
                Severity.ROUTINE,
                "standing.held",
                f"Standing order '{rule.name}' {rule.trigger.text}: not carried out; "
                f"{rule.condition.explain(view, rule.memory)}.",
                actor=actor,
                data={"name": rule.name, "reason": rule.condition.explain(view, rule.memory)},
            )
            return
        self.clear_held(rule, "if:")  # it fires: the next failing `if` is said again
        firing = Firing(rule, tick)
        given: list[ActionParts] = []
        for text in rule.actions:
            parts = (
                action_parts(ship, text)
                if hasattr(ship, "parts")
                else ActionParts(text, "", frozenset({HELM}), frozenset())
            )
            if self._countermanded(rule, parts):
                continue
            given.append(parts)
        runner = self._runner()
        before = len(runner.instances) if runner is not None else 0
        self.firing = rule
        try:
            for parts in given:
                with self._as_the_deck_knows(rule, parts.text, actor) as asked:
                    done = world.submit(
                        asked,
                        actor=actor,
                        said=f"By standing order '{rule.name}': {said_as_done(ship, parts.text)}",
                        # a cadence's firing is the watch's routine work: a routine line
                        routine=rule.trigger.kind == "every",
                    )
                if done.kind != "order.rejected":
                    # taken: a later refusal of it is said again
                    self.clear_held(rule, f"order:{parts.text}:")
        finally:
            self.firing = None
        firing.actions = given
        if runner is not None:
            rule.started = list(runner.instances[before:])
            firing.started = list(rule.started)
        if given:
            rule.fired += 1
            rule.last_fired_tick = tick
        self._firings.append(firing)

    @contextlib.contextmanager
    def _as_the_deck_knows(self, rule: Rule, text: str, actor: str) -> Any:
        """A firing's order asked the door's question, as a typed order is asked it
        (`api.sail_keys.door_order`; carried fault 175, the standing order's firing): while
        this stands, the words the game is to be given, and, where the order guesses at a sail
        by a name or an id her deck has not had, the game's finders passing those over
        (`api.sail_keys.as_of_no_ship`), so that the game itself refuses the firing in that
        order's own words for a name nothing answers to, by its own road (`World.submit`: the
        line, the actor, the once-a-watch rule of `say_refused`). The deck is asked as it
        stands WHEN THE ORDER FIRES, not when it was entered; a firing is kept in no save, and
        a replay asks again at the same tick of the same deck. Before this a standing order
        was judged when it was entered and never again: entered with no such ship on the sea,
        it found her by her name when she came, which no typed order could.

        The deck's own book alone is asked: the player's, a seated station's, a scenario's
        file read as the captain's. A book loaded for a state of the game's own captain
        (`load_book`, `Rule.book`) is the game's, and may know what the game knows. An order
        that names a sail by a key the door would refuse in its own words is given as it
        stands (the door judged the key when the order was entered)."""
        if rule.book:
            yield text
            return
        from freesail.api import sail_keys

        said = " ".join(str(text).split())
        asked, guess = sail_keys.door_order(self.world, said, actor)
        if guess is not None and sail_keys.by_a_key(said):
            yield text
            return
        with sail_keys.as_of_no_ship(self.world, guess):
            # the words as they stood, where the door changed nothing of them
            yield text if asked == said else asked

    def _countermanded(self, rule: Rule, parts: ActionParts) -> bool:
        """The conflict rule. True when this order must not be given."""
        world = self.world
        runner = self._runner()
        live = runner.instances if runner is not None else []
        for firing in self._firings:
            other = firing.rule
            if other is rule:
                continue
            if firing.started and not any(inst in live for inst in firing.started):
                # its work is done (package 33c): `at wore then heave to` follows the
                # wear, and `at filled away then shape a course` the filling away
                continue
            for theirs in firing.actions:
                shared = parts.conflicts_with(theirs)
                if not shared:
                    continue
                where = _where(world.ship, shared)
                if other.rank < rule.rank:
                    rule.conflicts += 1
                    world.record(
                        Severity.NOTABLE,
                        "standing.countermanded",
                        f"Standing order '{rule.name}' ({rule.officer}) countermanded by "
                        f"'{other.name}' ({other.officer}).",
                        actor=f"{ACTOR_PREFIX}'{rule.name}'",
                        data={
                            "name": rule.name,
                            "by": other.name,
                            "parts": sorted(shared),
                            "order": parts.text,
                        },
                    )
                    return True
                if other.rank > rule.rank:
                    other.conflicts += 1
                    world.record(
                        Severity.NOTABLE,
                        "standing.countermanded",
                        f"Standing order '{other.name}' ({other.officer}) countermanded by "
                        f"'{rule.name}' ({rule.officer}).",
                        actor=f"{ACTOR_PREFIX}'{rule.name}'",
                        data={
                            "name": other.name,
                            "by": rule.name,
                            "parts": sorted(shared),
                            "order": parts.text,
                        },
                    )
                    return False
                world.record(
                    Severity.ROUTINE,
                    "standing.conflict",
                    f"Standing orders '{other.name}' and '{rule.name}' (both {rule.officer}'s) "
                    f"give contrary orders on {where}; the later stands.",
                    actor=f"{ACTOR_PREFIX}'{rule.name}'",
                    data={"names": [other.name, rule.name], "parts": sorted(shared)},
                )
                return False
        return False

    # -- for `show standing order` ----------------------------------------------------------

    def status_lines(self, rule: Rule) -> list[str]:
        t = rule.trigger
        if t.kind == "when":
            if rule.armed:
                if t.duration_s and rule.held_s > 0:
                    return [
                        f"The condition has held {rule.held_s:.0f} s of the "
                        f"{t.duration_s} s it must."
                    ]
                return ["Armed; waiting for its condition."]
            if self._still_working(rule):
                return ["Fired; its work is still in hand."]
            return [
                f"Fired; it stands again when its condition has been false for "
                f"{STANDING_DWELL_S} s ({rule.clear_s:.0f} s so far)."
            ]
        if t.kind == "every" and rule.next_due_tick is not None:
            due = rule.next_due_tick - self.world.clock.tick
            return [f"Next due in {due} s."]
        return []


def _reason_key(reason: str) -> str:
    """A reason without its figures, for `Runtime.say_held`: the same thing said with
    another number is the same reason."""
    return re.sub(r"\d+(?:\.\d+)?", "#", reason)


def contrary(ship: Any, earlier: str, later: str) -> str:
    """The conflict rule as a function (package 37; the cold review's second item): the
    parts two orders are contrary on, in words, or "" when they are not. The same rule the
    runtime applies between two standing orders' firings (`ActionParts.conflicts_with`):
    the same part with a different verb, or the same verb said otherwise (set, take in;
    steer 90, steer 95); the same order twice is a repetition and not a conflict. The
    harness calls it over an officer's own orders, where the repeat detector cannot see
    (an order with authority changes the readings by definition)."""
    shared = action_parts(ship, earlier).conflicts_with(action_parts(ship, later))
    return where_words(ship, shared) if shared else ""


def where_words(ship: Any, parts: frozenset[str]) -> str:
    """`_where` for a caller outside the runtime (package 37)."""
    return _where(ship, parts) if parts else ""


# ---------------------------------------------------------------------------
# What undoes what (package 37g, item 5): the harness's rule for a station with authority
# ---------------------------------------------------------------------------

# The thing an order with no part of the ship's graph is said of, for the undo rule's
# words: the ground tackle for every anchor verb, and the spar or the rigging a verb
# names in itself. (The conflict rule above keeps `the ship` for these, unchanged: its
# lines are in the recorded passages.)
GROUND_TACKLE = "the ground tackle"
_UNDO_THINGS = {
    "send down the topgallant masts": "the topgallant masts",
    "sway up the topgallant masts": "the topgallant masts",
    "send down the topgallant yards": "the topgallant yards",
    "cross the topgallant yards": "the topgallant yards",
    "strike the topmasts": "the topmasts",
    "fid the topmasts": "the topmasts",
    "swifter in the catharpins": "the catharpins",
    "ease the catharpins": "the catharpins",
}


def order_acts(ship: Any, text: str) -> list[ActionParts]:
    """An order as the acts it is made of, for the undo rule: the order itself with the
    parts it lays hands on (`action_parts`), an anchor's verb said of the ground tackle
    and a mast's or the catharpins' of that thing; a group evolution as its lines, each
    with its own verb (`shorten sail` takes in and reefs); a sentence of the book that
    belays or resumes a standing order as an act on that order. An order that cannot be
    read is no act."""
    from freesail.standing import grammar as standing

    vocab = load_vocabulary()
    said = standing.recognises(text) or ""
    bare = standing.bare_book_sentence(ship, text) if not said else None
    if said or bare:
        try:
            command = standing.parse_book_command(bare or text)
        except OrderError:
            return []
        if command.name is None:
            return []
        rule = f"standing order '{' '.join(command.name.lower().split())}'"
        return [ActionParts(text, command.verb, frozenset({rule}), frozenset())]
    try:
        order = imperative.parse(ship, text, vocab)
    except OrderError:
        return []
    if order.verb in vocab.group_evolutions:
        acts: list[ActionParts] = []
        for line in vocab.group_evolutions[order.verb]:
            acts.extend(order_acts(ship, line))
        return acts
    parts = action_parts(ship, text)
    spec = vocab.verbs[order.verb]
    if spec.object == "anchor":
        return [ActionParts(text, order.verb, frozenset({GROUND_TACKLE}), parts.manner)]
    if order.verb in _UNDO_THINGS:
        thing = frozenset({_UNDO_THINGS[order.verb]})
        return [ActionParts(text, order.verb, thing, parts.manner)]
    return [parts] if parts.parts else []


def undoes(ship: Any, earlier: str, later: str) -> frozenset[str]:
    """The parts on which the later order undoes the earlier, empty when it does not: the
    two are a pair of the vocabulary's `undoes` table (the same sail set and taken in,
    hove to and filled away, an anchor let go and weighed, cable veered and hove in, a
    thing allowed and disallowed) and share a part. Altering the course is no pair,
    however often (`steer NE; steer 53; steer ENE` is conning); nor is the next thing
    after the last (`heave to; fill away; steer`); nor the same order said again. This
    is the relation the harness's detector counts for a station with authority; the
    book's own conflict rule (`contrary`, `ActionParts.conflicts_with`) is another and is
    unchanged."""
    pairs = load_vocabulary().undoes
    shared: set[str] = set()
    befores = order_acts(ship, earlier)
    for a in order_acts(ship, later):
        for b in befores:
            if frozenset((a.verb, b.verb)) in pairs:
                shared |= a.parts & b.parts
    return frozenset(shared)


def undo_chain(ship: Any, orders: list[str]) -> tuple[list[str], frozenset[str]]:
    """The chain at the end of `orders` (oldest first) in which each order undoes the one
    before it: the chain's orders, oldest first, and the parts they share. One order is a
    chain of one; `set; take in; set` is a chain of three."""
    if not orders:
        return [], frozenset()
    chain = [orders[-1]]
    shared: frozenset[str] = frozenset()
    for earlier in reversed(orders[:-1]):
        crossed = undoes(ship, earlier, chain[0])
        if not crossed:
            break
        shared = shared | crossed
        chain.insert(0, earlier)
    return chain, shared


def _where(ship: Any, parts: frozenset[str]) -> str:
    """The parts two orders are contrary on, in words: every yard of the ship together as
    'the yards' (a manoeuvre's, package 33c), the rest by name."""
    yards = {s.id for s in getattr(ship, "spars", {}).values() if s.is_yard}
    words = []
    if yards and yards <= parts:
        words.append("the yards")
        parts = frozenset(p for p in parts if p not in yards)
    words += sorted(_part_words(ship, p) for p in parts)
    return errors.join_names(words, "and")


def _part_words(ship: Any, part: str) -> str:
    if part in (HELM, SHIP, CREW):
        return part
    if hasattr(ship, "parts") and part in ship.parts:
        return "the " + resolve.display_name(ship, part)
    return part


def _fitted_by_the_game(ship: Any, rule: Any) -> bool:
    """Whether a rule of the player's book is a starter book's rule that the game fitted to
    her rig as it was read (`standing.book.fit_to_rig`): its words are those of a line the
    fitting changed. Read afresh from the file, so that a save and a replay say the same."""
    from freesail.standing.book import fit_to_rig, read_orders_file
    from freesail.ui.console import STARTER_BOOK

    if getattr(rule, "book", ""):
        return False
    try:
        written = read_orders_file(STARTER_BOOK)
    except OSError:
        return False
    fitted, _words = fit_to_rig(ship, written)
    changed = {" ".join(x.split()) for x in fitted} - {" ".join(x.split()) for x in written}
    return " ".join(str(getattr(rule, "text", "")).split()) in changed
