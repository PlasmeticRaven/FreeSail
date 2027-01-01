"""The player's seat at a lesser station (package 40; spec M6 §3, the owner's ruling 1 of
2026-10-09: the player and a model are at parity for the roles on ships).

The player is always the owner at the door: whatever station he holds or none, the stop,
the deck's sentences, the grants, `stand down` and `resume`, the save and the clock are
his, and his words reach a station as the owner's. Beside that, the console and the
browser can seat him at a named station below the captain's, with that station's
authority: an order he types is judged as a model's at the station would be
(`agents.tools.judge`: the domain, the captain's named grants and his general authority,
the way out of danger), refused in the same words, and given under the station's actor
when it passes. He may so hold a lesser role under a model captain (`--station captain`
at a door; `--seat officer` at the console or the browser), or under the rules-based
captain when nobody holds the captain's station.

The seat is not a harness: there is no model behind it, no sampling, no patience and no
welfare (a player is not watched for his welfare by his own game), and it is not in
`world.agents`, which is the harnesses'. It lives on the World as `player_seat` and on the
ship as `extra["player_seat"]`, and the three places that look a station up fall back to
it: the orders' station sentences (`orders.stations`: `you have the deck`, `you may`,
`tell`, `ask`, `stand down`), the authority filter (`agents.tools`) and the readings (`the
officer of the watch`). The harness's own methods for the deck and the grants are borrowed
whole, so that the player's seat is given the deck and allowed things by the same rules
and with the same lines.

**A replay rebuilds the seat.** The seating is a driver's line in the inputs
(`SEAT_KIND`), after which the replay seats the player again before the orders that
follow it; his orders are journaled under the seat's actor (`SEAT_ACTOR_SUFFIX` after the
station's), which the World journals as it does the captain's own; a refusal is a driver's
line, so that the log reads the same again. A checkpoint carries the seat as it carries
the rest of the World.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from freesail.agents.agent import (
    CAPTAIN,
    DIRECTOR,
    LOOKOUT,
    MASTER,
    OFFICER,
    PASSENGER,
    RELEASED,
    SESSION_PLAY,
    STATION_FACTORIES,
    STOOD_DOWN,
    AgentState,
    domain_of,
    door_words,
    make_bound,
    station_name,
    there,
)
from freesail.agents.harness import Harness, _with_leave
from freesail.agents.journal import Journal, holders_journal
from freesail.core.events import Event, Severity
from freesail.orders.errors import OrderError
from freesail.world.knowledge import SEAT_ACTOR_SUFFIX

if TYPE_CHECKING:
    from freesail.core.world import World

__all__ = [
    "seat_world",
    "SEAT_ACTOR_SUFFIX",
    "SEAT_KIND",
    "SEAT_STATIONS",
    "PlayerSeat",
    "seat_actor",
    "seat_of",
    "seat_player",
    "seat_words",
]

# The stations the player may be seated at from a driver's flag: those with a domain
# below the captain's (the captain's is the player's own surface at the prompt, and the
# watcher's has no orders to judge): the officer's, and since package 41 the master's,
# the lookout's and a passenger's. The flag's word, to the station's name; a station
# bound by hand under another name is found by the world's binding (`seat_station`).
SEAT_STATIONS: dict[str, str] = {
    "officer": OFFICER,
    OFFICER: OFFICER,
    "master": MASTER,
    "lookout": LOOKOUT,
    "masthead": LOOKOUT,
    "passenger": PASSENGER,
    "director": DIRECTOR,  # above the game (spec M7b §2; package 50)
}
# The kinds the player is not seated at.
NOT_A_SEAT: tuple[str, ...] = (CAPTAIN, "watcher")


def seat_station(world: Any, station: str) -> tuple[str, Any]:
    """The station's name and its factory for a seat (package 41): by the flag's word, or
    by any station the world's binding has, whose kind is one with a domain below the
    captain's. Refused in words otherwise."""
    key = station_name(" ".join(str(station).lower().split()))
    name = SEAT_STATIONS.get(key, key)
    stations = getattr(world, "stations", None)
    if stations is not None and name != DIRECTOR:
        # by its number or its person (package 53: '--seat "officer 2"', '--seat "Mr Russell"')
        name = stations.resolve(name)
    if name == DIRECTOR and stations is not None and not stations.aboard(DIRECTOR):
        # the director's station is bound on the World when the player sits at it
        # (package 50): an input, so that a replay binds it again before the seat
        stations.bind(DIRECTOR, "", kind=DIRECTOR)
    kind = stations.kind_of(name) if stations is not None else name
    if kind is None or kind in NOT_A_SEAT or kind not in STATION_FACTORIES:
        aboard = (
            [n for n in stations.names() if stations.kind_of(n) not in NOT_A_SEAT]
            if stations is not None
            else sorted(set(SEAT_STATIONS.values()))
        )
        raise OrderError(
            f"The player is not seated at the {station}: a seat is a station with a domain "
            f"below the captain's ({', '.join(aboard)})."
        )
    return name, STATION_FACTORIES[kind]


# The driver's line that seats the player (an input: a replay seats him again at it).
SEAT_KIND = "seat.taken"

# The seat's actor is the station's with this after it, so that the World journals the
# player's orders (a station's own actor is a harness's, whose replies are its transcript
# and are not journaled) and the log says whose they were (`SEAT_ACTOR_SUFFIX`, spelt in
# `world.knowledge`, whose play log knows the player's own lines by it).


def seat_actor(station: str) -> str:
    return f"the {station}{SEAT_ACTOR_SUFFIX}"


def seat_words(station: str, door: str) -> str:
    """The seating said in one line, for the driver and the log."""
    return f"the player, through {door_words(door)}, at the {station}'s station"


def seat_of(world: Any, station: str) -> PlayerSeat | None:
    """The player's seat at a station, held (not released); None otherwise."""
    seat = getattr(world, "player_seat", None)
    if seat is None or seat.station.name != station or seat.agent.released:
        return None
    return seat


def seat_world(world: Any) -> Any:
    """The hull a seat is made on (package 82, item 2; the design's §4): the followed
    hull's façade when the drivers follow another ship than the player's own (`--seat
    officer --ship Raven`: a seat on her hull, which stays hers when the drivers move on),
    and the player's own hull's façade otherwise (package 97: a seat holding the World read
    the running hull's fields from inside another hull's block, and the followed hull's
    under `follow`); a World without hulls as it was given."""
    if isinstance(getattr(world, "hulls", None), dict):
        return world.own
    return world


def set_seat(hull: Any, seat: Any) -> None:
    """The player's seat on a hull, or none: on the hull and in her ship's `extra`."""
    hull.player_seat = seat
    extra = getattr(getattr(hull, "ship", None), "extra", None)
    if not isinstance(extra, dict):
        return
    if seat is None:
        extra.pop("player_seat", None)
    else:
        extra["player_seat"] = seat


class PlayerSeat:
    """The player at a station with authority below the captain's. Quacks as a harness
    does where the game looks a station up (`agent`, `station`, `domain`, `journal`,
    `model_name`, `door`, `started`), and borrows the harness's deck and grants."""

    _deck_was: Any = None  # the harness's field the borrowed methods write

    _home: tuple[str, Any] | None = None  # (the hull's id, his station) while he visits
    no_post: bool = False  # a prize's captain's whose prize is gone (the harness's)

    def __init__(self, world: World, station: str = OFFICER, door: str = "console"):
        world = seat_world(world)
        name, make = seat_station(world, station)
        held = there(world.agents.get(name))  # (one a replay has made ahead is not there yet)
        if held is not None and not held.agent.released:
            raise OrderError(
                f"The station of the {name} is {held.agent.words()}; the player is not "
                "seated where a model is."
            )
        if held is not None:
            held.agent.end_held_over()  # another has sat here since: no model's as it held it
        old = getattr(world, "player_seat", None)
        if old is not None and not old.agent.released:
            raise OrderError(f"The player is seated already, at the {old.station.name}'s station.")
        self.world = world
        # a station bound under its own name (package 41), made for its holder where its
        # kind's factory takes the name (package 53: the second officer's)
        self.station = make_bound(make, name, None, world)
        self.agent = AgentState(self.station, session_kind=SESSION_PLAY)
        self.agent.stationed_tick = world.clock.tick
        self.agent.last_heard_tick = world.clock.tick
        self.journal: Journal = holders_journal(world, name)  # the person's (package 45c)
        self.model_name = "the player"
        self.door = str(door or "console")
        set_seat(world, self)
        self.note(f"Seated as {seat_words(name, self.door)}.", kind="agent.stationed")

    # -- the seat with its person (package 82, item 2) -----------------------------------

    @property
    def visiting(self) -> bool:
        """Whether the seat's person is aboard a hull not his own, the seat his voice there."""
        return self._home is not None

    def move_to(self, hull: Any, station: Any, home: tuple[str, Any] | None) -> None:
        """The seat carried into `hull` with its person (package 82, item 2; the harness's
        `move_to`): taken off the hull it was on, `hull`'s seat from here under `station`
        (his voice there, or his own station again at home), its journal the person's as
        it was; `home` is (the hull's id, the station) he came from while he visits, None
        when he is home again. Said in his journal, as his seating was."""
        from freesail.world.movement import hull_name

        old = self.world
        if getattr(old, "player_seat", None) is self:
            old.player_seat = None
            extra = getattr(getattr(old, "ship", None), "extra", None)
            if isinstance(extra, dict) and extra.get("player_seat") is self:
                extra.pop("player_seat", None)
        self.world = hull
        self.station = station
        self.agent.station = station
        self._home = home
        set_seat(hull, self)
        self.journal = holders_journal(hull, station.name)
        name = hull_name(hull).removeprefix("the ")  # a boat's has its own article (fault 167)
        where = f"a visitor aboard the {name}" if home else f"home in the {name}"
        self.note(f"Aboard the {name}, {where}: {station.title}.", kind="agent.stationed")

    def stand_down_quietly(self, reason: str) -> None:
        """The seat released with its person held elsewhere (a captive's; package 82)."""
        self.agent.state = RELEASED
        self.agent.released_reason = reason
        self.note(f"Stood down: {reason}.", kind="agent.released")
        self._boat_settled()

    def _boat_settled(self) -> None:
        """In a manned boat, who has her now that this seat is let go (carried fault 167)."""
        from freesail.world.movement import station_let_go_or_taken

        station_let_go_or_taken(self)

    # -- what the game looks up on a station -----------------------------------------

    @property
    def actor(self) -> str:
        return self.station.title

    @property
    def order_actor(self) -> str:
        return seat_actor(self.station.name)

    @property
    def domain(self) -> Any:
        return domain_of(self.station)

    @property
    def started(self) -> bool:
        return True

    @property
    def who(self) -> str:
        return f"{self.model_name}, through {door_words(self.door)}"

    @property
    def _is_captains(self) -> bool:
        return False

    @property
    def _wants_deck(self) -> bool:
        domain = self.domain
        return domain is None or bool(getattr(domain, "deck", True))

    @property
    def who_words(self) -> str:
        person = self.station.person
        name = self.station.name
        if person in ("", f"the {name}", "a person aboard"):
            return f"the {name}"
        return f"the {name} ({person})"

    def _sync_captain(self) -> None:
        return None

    def note(self, text: str, kind: str = "note") -> Any:
        return self.journal.append(self.world, text, kind=kind, by=self.model_name)

    def hear(self, line: str) -> None:
        """What was said within the seat's hearing (package 41): the player reads the log,
        so it is kept with what he was told and journaled, for the reading."""
        if self.agent.released:
            return
        self.agent.heard.append(line)
        self.note(f"Heard: {line}", kind="agent.heard")

    # the harness's deck and grants, whole (package 37g): the same rules, the same lines
    give_deck = Harness.give_deck
    add_word = Harness.add_word  # the word and its reason (package 65, step 2)
    take_deck = Harness.take_deck
    relieved_of_the_deck = Harness.relieved_of_the_deck
    allow = Harness.allow
    disallow = Harness.disallow
    allow_general = Harness.allow_general
    told_no = Harness.told_no
    disallow_general = Harness.disallow_general
    grants = Harness.grants
    granted_words = Harness.granted_words
    journal_words = Harness.journal_words

    # -- the captain's word to the seat ------------------------------------------------

    def put_word(
        self,
        words: str,
        by: str = "",
        officer: str = "the captain",
        speaker: dict[str, str] | None = None,
    ) -> str:
        """`tell the officer ...`: the words are the player's to read in the log; kept
        with what he was told, as the reading says them, and the captain's by themselves
        besides, for they alone are leave to do a thing. `speaker` (package 41) is another
        station telling him."""
        from freesail.world import reports

        a = self.agent
        words = " ".join(str(words).split())
        if not words:
            raise OrderError(f"Tell the {self.station.name} what? Say the words after the name.")
        if a.released:
            raise OrderError(
                f"There is no {self.station.name} at the station now; {a.released_reason}."
            )
        if speaker is not None:
            who = f"{speaker['words'][:1].upper()}{speaker['words'][1:]}"
            change = reports.keep_captains_word(self.world.ship, a, words, speaker)
            a.told.append(f"{who}, {speaker['place']}: {words}")
            self.note(f"Told by {speaker['words']}: {words}", kind="agent.told")
            line = f"{who}, {speaker['place']}, to the {self.station.name}: {words}"
            return _with_leave(line, change, self.station.name)
        change = reports.keep_captains_word(self.world.ship, a, words)
        a.told.append(words)
        self.note(f"Told by {by or officer}: {words}", kind="agent.told")
        head = f"By {by}: {officer}" if by else "The captain"
        return _with_leave(f"{head} to the {self.station.name}: {words}", change, self.station.name)

    def put_question(
        self,
        question: str,
        by: str = "",
        officer: str = "the captain",
        speaker: dict[str, str] | None = None,
    ) -> str:
        """`ask the officer ...`: the question stands at the prompt until the player
        answers it ('answer <words>'). `speaker` (package 41) is another station
        asking: the answer goes back to it."""
        a = self.agent
        question = " ".join(question.split()).rstrip("?")
        if not question:
            raise OrderError(f"Ask the {self.station.name} what? Say the question after the name.")
        if a.released:
            raise OrderError(
                f"There is no {self.station.name} at the station now; {a.released_reason}."
            )
        a.question = question
        a.question_by = speaker["station"] if speaker else ""
        tail = " (the player answers at the prompt: 'answer <words>')"
        if speaker is not None:
            from freesail.agents.harness import holder_of

            asker = holder_of(self.world, speaker["station"])
            if asker is not None:
                asker.agent.asked.append((self.station.name, question, self.world.clock.tick))
            who = f"{speaker['words'][:1].upper()}{speaker['words'][1:]}"
            self.note(f"Asked by {speaker['words']}: {question}?", kind="agent.asked")
            return f"{who}, {speaker['place']}, asks the {self.station.name}: {question}?{tail}"
        self.note(f"Asked by {by or officer}: {question}?", kind="agent.asked")
        if by:
            return f"By {by}: {officer} asks the {self.station.name}: {question}?{tail}"
        return f"Asked the {self.station.name}: {question}?{tail}"

    def answer(self, text: str) -> Event:
        """The player's answer to a question put to his seat: a driver's line, so that a
        replay says it again."""
        text = " ".join(str(text).split())
        a = self.agent
        if not text:
            raise OrderError("Answer what? Say the words after 'answer'.")
        asked = a.question
        head = f"The {self.station.name} answers"
        words = f"{head} ({asked}?): {text}" if asked else f"{head}: {text}"
        data = {"station": self.station.name, "text": text, "question": asked or ""}
        if a.question_by:
            data["to"] = a.question_by
        return self._driver_line("agent.answered", words, data)

    def _driver_line(self, kind: str, words: str, data: dict[str, Any]) -> Event:
        """A line of the seat's that is an input (a refusal, an answer): recorded as the
        driver's, so that a replay writes it again, and applied to the seat as the replay
        applies it (`replayed`)."""
        e = self.world.record_driver(Severity.ROUTINE, kind, words, data={**data, "seat": True})
        self.replayed(kind, words, data)
        return e

    def replayed(self, kind: str, words: str, data: dict[str, Any]) -> None:
        """What a driver's line of the seat's does to it beside the log: the journal's
        note, and a question answered. Called when the line is made and when a replay
        writes it again (`core.replay`), so that the seat is the same either way."""
        if kind == "agent.answered":
            asker = data.get("to") or self.agent.question_by
            question = str(data.get("question") or "")
            self.agent.question, self.agent.question_by = None, ""
            self.note(words, kind=kind)
            if asker:
                # the answer back to the station that asked (package 41)
                from freesail.agents.harness import deliver_answer

                deliver_answer(
                    self.world,
                    str(asker),
                    self.station.name,
                    self.who_words,
                    question,
                    str(data.get("text") or ""),
                )
        elif kind == "agent.refused":
            self.note(f"Refused: {words}", kind=kind)

    # -- leaving -----------------------------------------------------------------------

    def request_stand_down(self, reason: str, by: str = "the captain") -> str:
        """`stand down the officer`: the seat is released now (there is no turn to end),
        and the station may be taken again, by the player or by a model's door."""
        a = self.agent
        if a.released:
            raise OrderError(
                f"The {self.station.name}'s station is released already; {a.released_reason}."
            )
        a.state = RELEASED
        a.left_by = STOOD_DOWN
        a.released_reason = f"stood down by {by}: {reason}"
        a.released_tick = self.world.clock.tick
        a.question = None
        a.deck, a.deck_tick, a.deck_stamp = False, None, ""
        a.deck_lost, self._deck_was = "", None
        a.end_leave()
        a.general, a.general_words = False, ""
        self.note(f"Stood down by {by}: {reason}.", kind="agent.stopped")
        extra = getattr(self.world.ship, "extra", None)
        if isinstance(extra, dict):
            extra.pop("player_seat", None)
        self._boat_settled()
        return (
            f"The player's seat at the {self.station.name}'s station is stood down by {by}; "
            "the station is released and may be taken again. The deck is the captain's."
        )

    def resume(self, by: str = "the captain") -> str:
        raise OrderError(
            f"The player's seat at the {self.station.name}'s station is not paused; there "
            "is nothing to resume."
        )

    # -- the player's line -------------------------------------------------------------

    def route(self, text: str) -> Event:
        """A line typed at the prompt while the player is seated: the owner's where it is
        his (the stations' sentences, a world order, 'answer ...'), the seat's otherwise,
        judged by the station's authority."""
        from freesail.orders import stations
        from freesail.world import orders as world_orders

        line = " ".join(str(text).split())
        low = line.lower()
        if low.startswith("answer ") or low == "answer":
            return self.answer(line[len("answer") :])
        if self.station.name == DIRECTOR and not self.agent.released:
            answered = self._direct(line)
            if answered is not None:
                return answered
        if self.agent.released or world_orders.recognises(line):
            return self.world.submit(line)
        sentence = stations.recognises(line, self.world.ship)
        if sentence is not None and sentence not in stations.CONVERSATION_VERBS:
            return self.world.submit(line)
        # the deck's conversation is the seat's own (package 41): the player at his
        # station says, tells and asks as that station
        return self.submit(line)

    def _direct(self, line: str) -> Event | None:
        """The player at the director's seat (spec M7b §2; package 50): a bare world
        order is the director's, through the channel's door with the brief's limits and
        the doubt (`director.direct`), its answer for the player alone; 'the truth' the
        director's reading. None for any other line."""
        from freesail.agents import director as director_mod
        from freesail.api import readings as R
        from freesail.world import orders as world_orders

        low = line.lower().rstrip(".?")
        if low in ("the truth", "truth"):
            words = R.director_readings(self.world)["words"]
            return self._answer_event("director.answer", words)
        if world_orders.recognises(line) and not low.startswith("world order"):
            words = director_mod.direct(
                self.world, line, by=self.model_name, road=director_mod.INPUT
            )
            return self._answer_event("director.answer", words)
        return None

    def _answer_event(self, kind: str, words: str) -> Event:
        """An answer for the player at his seat and for nobody else (`UNLOGGED_KINDS`):
        printed, never a line of the log."""
        return Event(
            tick=self.world.clock.tick,
            ship_time=self.world.clock.ship_time,
            severity=Severity.ROUTINE,
            kind=kind,
            text=words,
            actor=self.order_actor,
            data={"station": self.station.name, "seat": True},
        )

    def submit(self, text: str, danger: str = "") -> Event:
        """An order of the player's at his seat, judged as a model's at the station would
        be and given under the seat's actor, so that the ship and the log read it as the
        station's (`whose_order`), and the World journals it."""
        from freesail.agents import tools

        text = " ".join(str(text).split())
        a = self.agent
        st = self.station
        if a.released:
            return self.world.submit(text)
        if (
            not a.deck
            and self._wants_deck
            and not tools.off_watch_order(self.world, st.name, text)
            and not tools.reading_order(self.world, text)
        ):
            # what any station does off watch, a model or he (`off_watch_order`), wants no
            # deck, nor does a reading, answered by his place as at the captain's prompt
            # (package 98, the lead's addition (a)); a
            # station with no deck at all
            # (the master's, the lookout's, a passenger's) is judged by its domain alone
            why = (
                f"The {st.name} has not the deck ({a.deck_lost or 'the captain has it'}): "
                f"{tools.no_deck_words(self.world, self, text)}. {text!r} not carried out."
            )
            return self._refused(text, why)
        text, why, _how = tools.judge(self.world, st.name, text, danger)
        if why:
            return self._refused(text, f"{why} {text!r} not carried out.")
        return self.world.submit(text, actor=self.order_actor)

    def _refused(self, text: str, why: str) -> Event:
        data = {"order": text, "station": self.station.name}
        return self._driver_line("agent.refused", why, data)


def seat_player(
    world: World, station: str = OFFICER, door: str = "console", quiet: bool = False
) -> PlayerSeat:
    """Seat the player at a station from a driver (`--seat officer`): the driver's line
    that says so, then the seat; a replay that reaches the line seats him again
    (`core.replay`, `quiet`). The seat that stands at the station already is returned as
    it is."""
    name, make = seat_station(world, station)
    old = seat_of(world, name)
    if old is not None:
        return old
    deckless = not bool(getattr(make(world=world).domain, "deck", True))
    words = (
        f"The player takes the {name}'s station ({seat_words(name, door)}); his orders are "
        "judged by the station's authority and the captain's word, and "
        + (
            "there is no deck at it."
            if deckless
            else "the deck is the captain's until he gives it."
        )
    )
    if not quiet:
        world.record_driver(
            Severity.NOTABLE, SEAT_KIND, words, data={"station": name, "door": str(door)}
        )
    return PlayerSeat(world, name, door)
