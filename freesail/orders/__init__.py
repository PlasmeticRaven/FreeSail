"""Orders, the imperative dialect: one line of text becomes one action on the ship.

    from freesail import orders
    ship.order_handler = orders.handle

`handle(ship, text)` is the whole interface. It parses the text against
this ship's vocabulary (`grammar.py`), finds the parts it names
(`resolve.py`), and carries it out through the verb table (`verbs.py`):
starting an evolution, moving a line, or setting a helm target. It returns
`(kind, log_text, data)` for the World to log, or raises `OrderError`
(`errors.py`) with a sentence saying what was understood, what was not,
and the nearest things that would have been.

Group evolutions ("make all sail", "shorten sail") are lists of ordinary
orders in `data/vocabulary.yaml`; `handle` runs each in turn, passing over
the ones this ship has no parts for, and reports the rest on one line.

A reading asked at the prompt (`the reckoning`, `what is the glass`, a sail by its name;
package 33c) is a query answered in the registry's words by `prompt.py`.
"""

from __future__ import annotations

from typing import Any

from freesail.evolutions.runner import gerund
from freesail.orders import errors, prompt, verbs
from freesail.orders.errors import (
    AmbiguousNounError,
    NothingToDoError,
    OrderError,
    UnknownNounError,
    UnknownVerbError,
)
from freesail.orders.grammar import Order, parse
from freesail.orders.resolve import Resolution, build_noun_table, noun_table
from freesail.orders.resolve import resolve as resolve_noun
from freesail.orders.vocabulary import Vocabulary, load_vocabulary
from freesail.ship.graph import Ship

__all__ = [
    "AmbiguousNounError",
    "NothingToDoError",
    "Order",
    "OrderError",
    "Resolution",
    "UnknownNounError",
    "Vocabulary",
    "build_noun_table",
    "handle",
    "load_vocabulary",
    "noun_table",
    "parse",
    "read_whole",
    "resolve_noun",
]


def handle(ship: Ship, text: str) -> tuple[str, str, dict[str, Any]]:
    """Carry out one order. Matches `Ship.order_handler`; raises OrderError.

    A sentence of the standing dialect (`standing order "x": ...` and the book's orders,
    spec M4 §3) is handed to `freesail.standing.grammar`, which reads the trigger and the
    condition and parses the orders after `then` with this grammar at give time. A
    sentence to an agent's station (spec M4 §12) is handed to `freesail.orders.stations`.
    """
    from freesail.orders import stations
    from freesail.standing import grammar as standing
    from freesail.world import orders as world_channel

    _refuse_by_who_and_where(ship, text)
    if world_channel.recognises(text):
        said = " ".join(text.lower().split()).rstrip(".")
        if said == "captain: stand aside" and _begun_counted(ship):
            _refuse_a_captive(ship)  # and the other word, beside it
            return _stand_aside(ship)
        if said in ("captain: carry on", "captain, carry on"):
            # the player's own hand given back (decision 41): `captain: carry on` is the
            # player's word to the rules-based captain standing aside at his order, not a
            # world order to the scenario, though it wears the captain channel's form (the
            # collision found by package 85's reading: refused at the prompt as the
            # director's)
            _refuse_a_captive(ship)
            return _carry_on(ship)
        # a world order at the captain's prompt (spec M5 §26, truth 71; package 36): the
        # channel is the scenario's and the director's, never the captain's grammar's;
        # refused in the vocabulary's words
        raise OrderError(load_vocabulary().world_order_refusal or world_channel.REFUSAL)
    if standing.recognises(text):
        _refuse_a_captive(ship)
        return standing.handle(ship, text)
    book = standing.bare_book_sentence(ship, text)
    if book is not None:
        # `belay "blind lead"`: a standing order by its name, without the words
        # 'standing order' (package 33c)
        _refuse_a_captive(ship)
        return standing.handle(ship, book)
    from freesail.orders import signals as signal_orders

    signal_verb = signal_orders.recognises(text, ship)
    if signal_verb:
        # the colours, the signals, the private signal, the lights and a hail of another
        # ship (spec M7 §1 to §5; package 71): read by their words before the stations,
        # since `hail the brig` is a hail across the water and `hail <words>` the lookout's;
        # given from the deck as the deck's other orders are (package 98, step 6: the
        # owner's ruling of 2026-11-09), refused below and ashore in their words, and to
        # a captive in his (package 74: the place's check names his state first)
        from freesail.world import movement

        movement.check(ship, signal_verb, movement.SIGNALS)
        return signal_orders.handle(ship, text)
    station_verb = stations.recognises(text, ship)
    if station_verb:
        # a sentence to an agent's station (spec M4 §12): `ask the watcher ...`, `stand
        # down the watcher`, `resume the watcher`, `show the watcher's journal`; a captive
        # speaks, asks and tells, and gives no deck away nor stands a station down
        from freesail.world.movement import CAPTIVE_STATION_VERBS

        if station_verb not in CAPTIVE_STATION_VERBS:
            _refuse_a_captive(ship)
        return stations.handle(ship, text)
    from freesail.world import books

    if books.recognises(text):
        # a book drafted, posted, given to the boat or read (spec M7b §16; package 53)
        _refuse_a_captive(ship)
        return books.handle(ship, text)
    vocab = load_vocabulary()
    refused = vocab.refused(text)
    if refused is not None:
        # words the ship does not take, refused with what to say instead or with the
        # milestone they belong to (package 37l; `refused_phrases` in the vocabulary)
        raise OrderError(refused)
    try:
        order = parse(ship, text, vocab)
    except UnknownVerbError:
        # no verb in the words: a reading said without its article, a sail or a part by
        # name, or an absent reading (package 33c, `orders.prompt`); else the refusal
        answered = prompt.answer_unparsed(ship, text, vocab)
        if answered is None:
            raise
        return answered
    except UnknownNounError:
        # 'take in twenty tons of water', 'take in provisions for thirty days': the sail
        # verb's words with no sail in them, the port's business (package 35)
        stores = _stores_order(text)
        if stores is None:
            from freesail.orders import free

            if free.hand_line(text):
                # 'hand the packet to Mr Veale' (package 53b): the sail's word with no sail
                # after it and a person to hand to, a free line's giving
                return free.execute(ship, text, "give", "hand")
            raise
        order = stores
    if vocab.verbs.get(order.verb) is not None and vocab.verbs[order.verb].object == "free":
        # a free line (spec M7b §17a; package 53b): the words as used, the thing moved where
        # they name one and "as said" where they do not; given from wherever he is
        from freesail.orders import free

        return free.execute(ship, text, order.verb, order.verb_phrase)
    if order.verb in vocab.readings:
        # a reading asked at the prompt (package 33c): a query, in the registry's words
        return prompt.answer(ship, order, text, vocab)
    if order.verb == "say to the court":
        # the accused's words before the court martial as he said them (package 74, step
        # 6): the grammar's are lower-cased, and they are his own in the log
        from freesail.orders.prize import as_said

        order.object = as_said(text, order.object or "") or None
    spec = vocab.verbs.get(order.verb)
    if spec is not None:
        # where the giver is (spec M7b §14; package 53, truth 100): the deck's orders from
        # the quarterdeck or the deck, the boat sent from aboard; refused in words naming
        # the way back. Nothing for an order with no person behind it.
        from freesail.world import movement

        movement.check(ship, order.verb, spec.object)
    runner = ship.extra.get("evolutions") if hasattr(ship, "extra") else None
    giving = getattr(runner, "giving", None)
    if giving is None:
        return _carry_out(ship, order, vocab)
    with giving(text):  # its evolutions carry the order's number, for `belay that`
        return _carry_out(ship, order, vocab)


def read_whole(ship: Ship, text: str, vocab: Vocabulary | None = None) -> Order:
    """Read an order whole without carrying it out (package 37l; the review of gate 5c's
    playtests, G9: a standing order's action had its first word read when it was given
    and no more, so that `take a fix as soon as a bearing can be taken` was entered and
    refused at every change of the watch). The words are parsed, and then read as the
    order's own reader reads them: a sail, a yard or a line by its name (ambiguous or
    unknown, refused); a mark, the marks of a fix, a place or a position
    (`navigation.check`); an anchor, its fathoms and its course (`ground_tackle.check`); a
    person (`people.check`); tons, days and hands (`port.check`). What depends on the
    moment (what is in sight, an anchor down, the hands, the port) is left to the order
    when it is carried out. Returns the order; raises OrderError in words."""
    vocab = vocab or load_vocabulary()
    refused = vocab.refused(text)
    if refused is not None:
        raise OrderError(refused)
    from freesail.orders import signals as signal_orders

    if signal_orders.recognises(text, ship):
        return signal_orders.read(ship, text)  # package 71: the words read, nothing made
    order = parse(ship, text, vocab)
    if order.verb in vocab.group_evolutions or order.verb in vocab.readings:
        return order
    kind = vocab.verbs[order.verb].object
    if kind == "navigation":
        from freesail.orders import navigation

        navigation.check(ship, order)
    elif kind == "anchor":
        from freesail.orders import ground_tackle

        ground_tackle.check(ship, order)
    elif kind == "person":
        from freesail.orders import people

        people.check(ship, order)
    elif kind == "port":
        from freesail.orders import port

        port.check(ship, order)
    elif kind == "gunnery":
        from freesail.orders import gunnery

        gunnery.check(ship, order)
    elif kind in ("sail", "yards", "line", "wreck") and order.object:
        try:
            resolve_noun(ship, order.object, order.side_word, order.verb)
        except (AmbiguousNounError, UnknownNounError):
            raise
        except OrderError:
            pass  # a refusal of the moment (the tack for 'weather'), not of the words
    return order


def _carry_out(ship: Ship, order: Order, vocab: Vocabulary) -> tuple[str, str, dict[str, Any]]:
    if order.verb in vocab.group_evolutions:
        return _group_evolution(ship, order, vocab)
    if vocab.verbs[order.verb].object == "navigation":
        # what the captain says to the master (spec M5 §15, package 33a)
        from freesail.orders import navigation

        if order.object and order.verb in LEAD_VERBS:
            if _names_the_well(order.object):
                # "sound the well": the carpenter's sounding, never the lead (package 33c
                # refused it while the well was an absent reading; 2026-10-21)
                from freesail.world.ground import sound_well

                world = prompt.world_of(ship)
                if world is None:
                    raise OrderError("She has no well to sound: the ship sails alone.")
                text, data = sound_well(world)
                return "well.sounded", text, {"verb": "sound the well", "level": 1} | data
            # a reading the ship has not got yet, named after the lead's verb
            absent = prompt.absent_named(order.object)
            if absent is not None:
                raise OrderError(absent)
        return navigation.execute(ship, order)
    if vocab.verbs[order.verb].object == "anchor":
        # the ground tackle's orders (spec M5 §18, package 34), and the port's evolutions
        # on it (package 35: get under way, moor, unmoor, lay out a kedge)
        from freesail.orders import ground_tackle

        return ground_tackle.execute(ship, order)
    if vocab.verbs[order.verb].object == "person":
        # the people's orders (spec M5 §22, package 35)
        from freesail.orders import people

        return people.execute(ship, order)
    if vocab.verbs[order.verb].object == "port":
        # the port's orders (spec M5 §23, package 35)
        from freesail.orders import port

        return port.execute(ship, order)
    if vocab.verbs[order.verb].object == "boat":
        # the boat's oars and mast, and the ship's orders about her boat (package 82, item 4)
        from freesail.orders import boat

        return boat.execute(ship, order)
    if vocab.verbs[order.verb].object in ("needs", "allowance"):
        # a person's own needs and the people's allowance (spec M7b §19, §20; package 54)
        from freesail.orders import needs

        return needs.execute(ship, order)
    if vocab.verbs[order.verb].object == "fishing":
        # the fishing gear, the catch and the fish quay (spec M7b §21a; package 56)
        from freesail.orders import fishing

        return fishing.execute(ship, order)
    if vocab.verbs[order.verb].object == "glass":
        # the glass on a near ship (spec M7b §21b; package 56)
        from freesail.orders import glass

        return glass.execute(ship, order)
    if vocab.verbs[order.verb].object == "gunnery":
        # the orders of the gun deck (spec M7 §8, §8a; package 70)
        from freesail.orders import gunnery

        return gunnery.execute(ship, order)
    if vocab.verbs[order.verb].object == "signals":
        # the colours and the signals (spec M7 §1 to §5; package 71): by their words
        from freesail.orders import signals as signal_orders

        return signal_orders.handle(ship, order.text)
    if vocab.verbs[order.verb].object == "damage":
        # the water, the pumps and the damage control (spec M7 §13, §14; package 73)
        from freesail.orders import damage

        return damage.execute(ship, order)
    if vocab.verbs[order.verb].object == "fight":
        # the marines, the small arms and the fight on deck (spec M7 §11; package 73)
        from freesail.orders import fight

        return fight.execute(ship, order)
    if vocab.verbs[order.verb].object == "command":
        # the change of the player's ship (package 60; `world.command.take_up`)
        from freesail.orders import command as command_orders

        return command_orders.execute(ship, order)
    if vocab.verbs[order.verb].object == "prize":
        # the prize taken possession of, her prisoners, the prize burnt (spec M7 §18; package 74)
        from freesail.orders import prize as prize_orders

        return prize_orders.execute(ship, order)
    if order.verb == "set" and getattr(getattr(ship, "spec", None), "oars", None) is not None:
        from freesail.orders import boat

        boat.check_sail_order(ship, order)  # a boat's lug wants her mast stepped (package 82)
    if order.verb == "set" and ("reefs" in order.modifiers or "close" in order.modifiers):
        return _set_reefed(ship, order, vocab)
    return verbs.execute(ship, order, vocab)


def _stores_order(text: str) -> Order | None:
    """'take in twenty tons of water' as the port's `take in water` with the words after
    the verb as said, or None when the words are not the stores'; 'take in forty barrels
    of powder' as `take in powder and shot` (practice and resupply, between packages 72
    and 73)."""
    low = " ".join(text.lower().split())
    if not low.startswith("take in "):
        return None
    rest = low.removeprefix("take in ").strip()
    words = rest.split()
    if "water sail" in rest:
        return None  # a sail, not the stores (package 37l)
    from freesail.orders.ordnance import TAKE_IN, names_powder

    if any(w in ("water",) for w in words):
        verb = "take in water"
    elif any(w in ("provisions", "provision") for w in words):
        verb = "take in provisions"
    elif names_powder(rest):
        verb = TAKE_IN
    else:
        return None
    return Order(text=low, verb=verb, verb_phrase="take in", object=rest)


# The navigation verbs that heave a lead (`data/vocabulary.yaml`).
LEAD_VERBS: tuple[str, ...] = ("heave the lead", "heave the deep sea lead")


def _names_the_well(words: str) -> bool:
    """'the well', 'the pump well', 'well': the object of `sound` is the well's."""
    norm = " ".join(str(words).lower().replace("-", " ").split())
    return norm in ("well", "the well", "the pump well", "pump well", "the pumps", "the pump")


def _set_reefed(ship: Ship, order: Order, vocab: Vocabulary) -> tuple[str, str, dict[str, Any]]:
    """`set the mainsail, one reef` (package 33c; playtest 13's cutter): the sail set and
    then reefed, two evolutions in turn on the one sail, as the runner takes two orders on
    one subject (a reef wants the sail set, and waits its turn behind the setting). A
    sail with no reef bands is set and the line says it was not reefed, and why."""
    reef_mods = {k: v for k, v in order.modifiers.items() if k in ("reefs", "close", "hands_from")}
    set_mods = {k: v for k, v in order.modifiers.items() if k not in ("reefs", "close")}
    as_set = Order(order.text, "set", "set", order.object, order.side_word, set_mods)
    as_reef = Order(order.text, "reef", "reef", order.object, order.side_word, reef_mods)
    kind, set_text, set_data = verbs.execute(ship, as_set, vocab)
    try:
        _, reef_text, reef_data = verbs.execute(ship, as_reef, vocab)
    except OrderError as e:
        return kind, f"{set_text} Not reefed: {str(e).rstrip('.')}.", set_data | {"reef": str(e)}
    data = {
        "verb": "set",
        "level": 1,
        "orders": [set_data, reef_data],
        "subjects": list(set_data.get("subjects", [])),
        "failed": list(set_data.get("failed", [])) + list(reef_data.get("failed", [])),
    }
    return kind, f"{set_text} {reef_text}", data


def _group_evolution(
    ship: Ship, order: Order, vocab: Vocabulary
) -> tuple[str, str, dict[str, Any]]:
    """Run the orders listed for a group evolution, one after another.

    An order naming a part this ship does not have is passed over (a
    schooner has no royals to set). One that fails for another reason is
    reported. If nothing at all could be started, the order is rejected.
    """
    done: list[dict[str, Any]] = []
    texts: list[str] = []
    failed: list[str] = []
    ordered: set[str] = set()  # subjects already given an order by an earlier line
    # the work in words, for the one line the runner writes if the group must wait for
    # hands: "setting plain sail"
    first, _, rest = order.verb.partition(" ")
    group = f"{gerund(first)} {rest}".strip()
    lines = list(vocab.group_evolutions[order.verb])
    if order.verb == "make all sail":
        # package 75, the lead's ruling (6) of 2026-11-10: the square sail's line only where she
        # has one, as `shorten sail`'s (`storm.listed_lines`)
        from freesail.orders import storm

        lines = storm.listed_lines(ship, lines)
    if order.verb == "shorten sail":
        # package 37p: the jibs by their ratings, and the storm staysails over the storm
        # line, as the wind has risen (`orders.storm`)
        from freesail.orders import storm

        # package 57: a topsail set flying (the lugger's lug topsails) is never reefed; it
        # is taken in whole as the wind rises, before the reef of the others; and package
        # 75: the spritsail and the sprit topsail are taken in first, as it freshens; the
        # square sail's line only where she has one (`storm.listed_lines`)
        lines = storm.listed_lines(ship, lines)
        lines = storm.bowsprit_sail_lines(ship) + storm.flying_topsail_lines(ship) + lines
        # package 125, D: a jib left on her because her helm will not hold her without it,
        # said in the reply (and so in the log's line of the order)
        added, kept = storm.shortening_plan(ship, storm.true_wind_kn(ship))
        lines += added
    else:
        kept = []
    for line in lines:
        try:
            sub = parse(ship, line, vocab)
        except UnknownNounError:
            continue
        except OrderError as e:
            failed.append(f"'{line}': {e}")
            continue
        if sub.verb in vocab.group_evolutions:
            raise OrderError(
                f"The group evolution '{order.verb}' lists '{line}', which is itself a group "
                f"evolution; vocabulary.yaml must list plain orders."
            )
        if "hands_from" in order.modifiers:
            sub.modifiers["hands_from"] = order.modifiers["hands_from"]
        try:
            kind, text, data = verbs.execute(ship, sub, vocab, frozenset(ordered), group)
        except (UnknownNounError, NothingToDoError):
            continue
        except OrderError as e:
            failed.append(f"'{line}': {e}")
            continue
        done.append({"order": line, "kind": kind, "data": data})
        texts.append(text)
        ordered.update(data.get("subjects", []))
        ordered.update(data.get("failed_subjects", []))
    if not done:
        detail = errors.sentence_list(failed) or "there is nothing in this ship it applies to"
        if order.verb == "make all sail":
            detail += _set_by_its_own_order(ship)
        raise OrderError(f"Could not {order.verb}: {detail}.")
    # a line's words the runner said itself are none here (`verbs.unsaid`)
    text = f"{order.verb[0].upper()}{order.verb[1:]}: " + " ".join(t for t in texts if t)
    text = text.rstrip()
    if kept:
        # package 125, D: a sail this order took in or shifts is never said left on her
        # (the storm canvas's own are taken in by their line: `storm.shortening_plan`)
        from freesail.orders import storm

        kept = [sl for sl in kept if sl.id not in ordered]
        storm.keep_jibs(ship, kept)
        if kept:
            text += " " + storm.kept_jibs_words(ship, kept)
    if failed:
        text += " Not done: " + errors.sentence_list(failed) + "."
    data = {
        "verb": order.verb,
        "level": 1,
        "group": True,
        "orders": done,
        "subjects": [s for d in done for s in d["data"].get("subjects", [])],
        "failed": failed,
    }
    return "evolution.started", text, data


def _set_by_its_own_order(ship: Ship) -> str:
    """The clause `make all sail` refused ends with (the owner's answer T-35a of 2026-12-05): a
    sail of hers that does not stand on her mast with one set there, the tartane's tréou with her
    great lateen, is set by its own order in that one's place, and no group sets it
    (`scripts.set_apart`; the lead's nudge 90): "; the tréou is set by its own order, in the
    mainsail's place". "" on a ship with none, as is every committed file."""
    from freesail.evolutions import scripts
    from freesail.evolutions.runner import part_name

    out: list[str] = []
    for sail, others in scripts.set_apart(ship):
        names = [f"the {part_name(ship, sl.id)}" for sl in others]
        if len(names) == 1:
            place = f"in {names[0]}'s place"
        else:
            place = f"in the place of {errors.join_names(names, 'and')}"
        out.append(f"; the {part_name(ship, sail.id)} is set by its own order, {place}")
    return "".join(out)


def _refuse_by_who_and_where(ship: Any, text: str) -> None:
    """The one place where a visitor's words, aboard another ship or ashore from her, are looked at,
    and her own captain's to her people from the shore, before any reader has them (carried fault
    343; the lead's ruling of 24 December 2026: nothing in normal play gives anyone another ship's
    captain's voice). What a visitor may say is listed (`movement.visitors_own`), and all else is
    her captain's and is refused, whichever reader takes it: when each reader asked for itself, one
    that did not was a way round (her book, drafted and posted by a visitor, weighed her anchor).
    Of what nobody aboard can hear, a man has what he may do himself where he stands, listed too
    (`movement.his_own_from_afar`), and every other order is refused as an order of hers. Words no
    reader takes go on to be told so."""
    from freesail.orders import stations
    from freesail.world import movement

    if movement.captive_at_prompt(ship):
        return  # a captive is no visitor: he is refused as one, by each reader and `check`
    refusal, ashore = movement.visitor_at_prompt(ship), movement.out_of_hearing(ship)
    if refusal is None and ashore is None:
        return
    verb, of = _whose_order(ship, text)
    if refusal is not None and verb and not movement.visitors_own(verb, of):
        raise OrderError(refusal)
    if ashore is None or not verb:
        return
    if refusal is not None and of == "station":
        raise OrderError(ashore)  # a visitor speaks to her stations as none of her company does
    if of == "station" and stations.to_one_beside_him(ship, text, verb):
        return  # a word to a man ashore with him is no order of the ship
    if not movement.his_own_from_afar(ship, verb, of):
        movement.check(ship, verb, of)  # in the words of the thing itself, where it has any
        raise OrderError(ashore)


def _whose_order(ship: Any, text: str) -> tuple[str, str]:
    """The order in the words and what reads it, as `handle` would come to them: (its verb, the
    vocabulary's object of it, or "standing", "signals", "station", "book" or "the captain"); two
    empty words where nothing reads them, or where they are the world's channel's."""
    from freesail.orders import signals, stations
    from freesail.standing import grammar as standing
    from freesail.world import books
    from freesail.world import orders as world_channel

    if world_channel.recognises(text):
        said = " ".join(text.lower().split()).rstrip(".")
        for word in ("carry on", "stand aside"):
            if said.endswith(word):
                return word, "the captain"
        return "", ""
    if said := standing.recognises(text):
        return said, "standing"
    if standing.bare_book_sentence(ship, text) is not None:
        return "standing order", "standing"
    for reads, of in (
        (lambda: signals.recognises(text, ship), "signals"),
        (lambda: stations.recognises(text, ship), "station"),
        (lambda: books.recognises(text), "book"),
    ):
        verb = reads()
        if verb:
            return verb, of
    vocab = load_vocabulary()
    try:
        order = parse(ship, text, vocab)
    except OrderError:
        stores = _stores_order(text)
        return (stores.verb, "port") if stores is not None else ("", "")
    spec = vocab.verbs.get(order.verb)
    if order.verb in vocab.readings:
        return order.verb, "query"
    return order.verb, spec.object if spec is not None else ""


def _refuse_a_captive(ship: Any) -> None:
    """The captive's refusal for an order read before the vocabulary's (package 74; the
    owner's play of 2026-11-09: a prisoner's 'hail her' was made from his captor's deck):
    a hail, a signal, the colours, a standing order, a book, a station stood down or the
    deck given, `captain: carry on`. Nothing for a free man."""
    from freesail.world.movement import captive_at_prompt

    said = captive_at_prompt(ship)
    if said:
        raise OrderError(said)


def _begun_counted(ship: Any) -> bool:
    """Whether her game was begun by a build that has the word `captain: stand aside`
    (`World.begun_with`): in a save from before, the word typed was refused, and its replay
    would part from the game where it was typed."""
    from freesail.orders.prompt import world_of

    return getattr(world_of(ship), "begun_with", None) is not None


def _stand_aside(ship: Any) -> tuple[str, str, dict[str, Any]]:
    """`captain: stand aside` at the prompt, the other word to `carry on`: the player's hand with
    no order of the ship's in it. The World puts him aside as at any (`Captain.player_hand`)."""
    from freesail.orders.prompt import world_of

    captain = getattr(world_of(ship), "captain", None)
    if captain is None or not captain.active:
        raise OrderError("She has no rules-based captain to stand aside; the ship is yours.")
    if captain.aside:
        raise OrderError(f"{captain.name} stands aside already; the ship is yours.")
    if not captain.commands:
        raise OrderError(f"{captain.name} has not the ship to stand aside from.")
    return "captain.stand_aside", "The deck is yours.", {"verb": "captain: stand aside", "level": 1}


def _carry_on(ship: Any) -> tuple[str, str, dict[str, Any]]:
    """`captain: carry on` at the prompt: the rules-based captain, standing aside at the
    player's hand, commands again from where she is (`captains.Captain.carry_on`)."""
    from freesail.orders.prompt import world_of

    world = world_of(ship)
    captain = getattr(world, "captain", None) if world is not None else None
    if captain is None:
        raise OrderError("She has no rules-based captain to carry on; the ship is yours.")
    try:
        words = captain.carry_on()
    except ValueError as e:
        raise OrderError(str(e)) from None
    return (
        "captain.carry_on",
        f"By the captain's word: {words}.",
        {"verb": "captain: carry on", "level": 1, "intent": captain.intent_words},
    )
