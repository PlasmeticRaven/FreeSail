"""A station kept for its model after the client's end of the MCP door has closed (package
152, step 2 (b); carried faults 376, 388 and 389; the owner, 25 December 2026: "Build the kept
seat").

A client may end the bridge's program with a call it cuts, and starts another at the model's
next call. The program that goes cannot tell that from a client that was shut, and until this
package it stood the station down: the deck, the captain's question, the stand-by and what the
captain's word allowed all went with it. Now the desk keeps the station as it is for `KEPT_S`
of real time (`remote.Desk`), and lets it go only then, or at the captain's or the model's word.

**The word of the seating.** The program that follows may be a new chat, which has read
nothing. A caller resumes the station without the brief only where it shows that it holds the
brief: two plain words and a number, new with every brief sent, are the last line of the brief as
the bridge gives it, and the first call of a new program is asked for them. Anything but the
right word is given the brief whole, which has a new word; so nobody comes nearer to it by
trying, and a model that has lost its brief gets it again, which it needs. The word is in the
desk's and the bridge's memory alone: in no save, log, journal, transcript or address.

A kept station's person is as a silent model's is. But two rules made for a model that is there
do not count it (`is_kept`): its open turn does not slow or hold the clock, and the ten real
minutes of an unanswered pause do not stand it down before its time.
"""

from __future__ import annotations

import secrets
import time
import weakref
from typing import Any

# How long a station is kept, in real seconds (the owner's, 25 December 2026: thirty minutes)
KEPT_S = 1800.0
# How long a station's turn is open with no call from its door before the owner's window says
# that its holder is wanted, in real seconds (the lead's ruling, 26 December 2026: a minute)
WANTED_S = 60.0

# The plain words of a word: short, unlike one another, and none of the ship's
WORDS = (
    "amber apple autumn basket blanket bottle bridge butter button candle carpet cellar cherry "
    "circle clover copper cotton cradle desert dinner elbow engine fabric feather finger flower "
    "forest garden ginger guitar hammer honey island jacket kettle ladder lemon letter magnet "
    "marble meadow mirror mitten needle orchard paper pebble pepper pillow planet pocket ribbon "
    "saddle salad silver spider summer table ticket timber tunnel velvet violin walnut window"
).split()


def new_word() -> str:
    """Two words and a number: about three and a half million, and one try at each."""
    first = secrets.choice(WORDS)
    second = secrets.choice([w for w in WORDS if w != first])
    return f"{first} {second} {100 + secrets.randbelow(900)}"


def same_word(said: Any, word: str) -> bool:
    """Whether what a model gave is the word: its letters and figures in their order, whatever
    marks, spaces and capitals it wrote them with."""

    def plain(text: Any) -> str:
        return "".join(c for c in str(text or "").casefold() if c.isalnum())

    return bool(word) and secrets.compare_digest(plain(said).encode(), plain(word).encode())


# The harnesses whose door has gone, each with the number of the seating that is kept: a station
# let go and taken again is not kept by an old mark. Beside them and not on them, since a harness
# is pickled with its world and this is the desk's.
_KEPT: weakref.WeakKeyDictionary[Any, int] = weakref.WeakKeyDictionary()


def keep(harness: Any, on: bool) -> None:
    """The station's door has gone, and it is kept; or no longer."""
    if on:
        _KEPT[harness] = harness.agent.seatings
    else:
        _KEPT.pop(harness, None)


def is_kept(harness: Any) -> bool:
    a = harness.agent
    return _KEPT.get(harness) == a.seatings and not a.released


def minutes_words() -> str:
    """How long a station is kept, in words."""
    minutes = round(KEPT_S / 60)
    return f"{'thirty' if minutes == 30 else minutes} minutes"


def by_the_clock(seconds_from_now: float) -> str:
    """The hour and minute by the owner's own clock."""
    return time.strftime("%H:%M", time.localtime(time.time() + seconds_from_now))
