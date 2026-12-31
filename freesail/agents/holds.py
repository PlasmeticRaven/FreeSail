"""How long a client lets a call be held open, as the game learns it (package 152, step 2;
carried fault 376).

The MCP bridge holds a `say` or a `stand_by` open until the model's next turn, and a client
may cut a call it thinks has run too long. The bridge learns from a cut (`Bridge._adapt`),
but a client may end the bridge's program with the call and start another, and what the old
one had learned went with it: on the evening of the fault the client cut a call at three
minutes four times, and each new program began by holding for four hours again. So the desk
keeps it (`Cuts`), by the station, the model and the client, and tells the next program as
it is seated.

**It is a fact of the machine and not of the voyage:** kept in the desk's memory while the
game runs, and in no save, log or digest.

**A cut may be told or worked out.** The bridge tells the game of a cut as soon as it is told
of one. A program that is killed says nothing; then the hold it had begun (`Hold`: how long
it meant to wait, and when it was last heard polling) is found unfinished when the next
program asks for the station, and ended somewhere between its last word and its next.

**Not every cut is a client's limit.** A person who stops the model, or closes the client,
cuts a call as well, at any second. If one such cut were kept, a client that holds calls for
hours would be held to the half minute after which somebody pressed a button, until the
game was started again. So a cut is believed at once only where it falls on a whole half
minute, as the limits of clients do (60, 180 and 240 seconds, an hour), and otherwise
when a second agrees with it.
"""

from __future__ import annotations

from dataclasses import dataclass

# After a cut the bridge waits this many seconds less than the client allowed (judgement:
# ten, the margin the owner's `--wait 50` leaves under a client that cuts at a minute), and
# never less than the floor (judgement: a quarter of a minute; under it the model would do
# little but call again)
WAIT_MARGIN_S = 10.0
WAIT_FLOOR_S = 15.0
# No limit shorter than this is learned: a hold could not be brought under it
SHORTEST_S = WAIT_FLOOR_S + WAIT_MARGIN_S
# Clients' limits fall on a whole number of these; and how near is near, for a limit and
# for two cuts that agree (judgement: a second and a half for the call's way there and back)
ROUND_S = 30.0
NEAR_S = 1.5


def seconds_words(seconds: float) -> str:
    # in seconds up to five minutes, so that the door's wait reads as set ("200 seconds")
    s = int(round(seconds))
    if s < 300:
        return "a second" if s == 1 else f"{s} seconds"
    m = int(round(seconds / 60))
    return f"{m} minutes"


def held_under(cut: float) -> float:
    """How long to hold a call for a client that cuts one after `cut` seconds."""
    return max(WAIT_FLOOR_S, cut - WAIT_MARGIN_S)


@dataclass
class Hold:
    """A call a door has said it will hold open for `meant` seconds: when its first poll
    began, and the latest moment it can have been cut, as its polls go on."""

    meant: float
    began: float | None = None
    heard: float = 0.0  # the last moment the door is known to have been there
    until: float = 0.0  # when it would next have been heard from
    over: bool = False

    def polling(self, now: float, wait: float) -> None:
        if self.began is None:
            self.began = now
        self.heard, self.until = now, now + wait

    def answered(self, now: float, ends: bool) -> None:
        self.heard = self.until = now
        self.over = self.over or ends  # (a turn came, or the wait has nothing to wait for)

    def unfinished(self) -> tuple[float, float] | None:
        """After how long it was cut, at the least and at the most, where it neither
        brought a turn nor ran to the end it was given."""
        if self.over or self.began is None or self.heard - self.began >= self.meant - NEAR_S:
            return None
        return self.heard - self.began, self.until - self.began


class Cuts:
    """The cuts seen of each door, and the limit believed of it."""

    def __init__(self) -> None:
        self._once: dict[tuple[str, ...], list[tuple[float, float]]] = {}
        self._limit: dict[tuple[str, ...], float] = {}

    def limit(self, door: tuple[str, ...]) -> float | None:
        """After how many seconds this door's client is believed to cut a held call."""
        return self._limit.get(door)

    def saw(self, door: tuple[str, ...], least: float, most: float | None = None) -> None:
        """A held call was cut between `least` and `most` seconds after it began."""
        most = least if most is None else most
        if most < SHORTEST_S:
            return
        whole = round((least + most) / 2 / ROUND_S) * ROUND_S
        if least - NEAR_S <= whole <= most + NEAR_S:
            limit = whole
        else:
            before = self._once.setdefault(door, [])
            agree = [a for a, b in before if a <= most + NEAR_S and least <= b + NEAR_S]
            before.append((least, most))
            if not agree:
                return
            limit = min(least, *agree)
        if limit >= SHORTEST_S:
            self._limit[door] = min(limit, self._limit.get(door, limit))

    def ended(self, door: tuple[str, ...], hold: Hold | None) -> None:
        """Another program asks for the station: a hold the last one left unfinished was
        cut with it."""
        cut = hold.unfinished() if hold is not None else None
        if hold is not None and cut is not None:
            hold.over = True
            self.saw(door, *cut)
