"""The chart and the ship's view as pictures (spec M6 §13, the second paragraph; the owner's
note 7 of 2026-10-09 and his word of 2026-10-10; package 42, item 4).

**The lead's design decision:** the chart's drawing lives in `client/map.js` and the ship's in
the viewer (`client/projection.js`, `shipview.js`), and a second renderer in Python would be a
second picture to keep true. So the game asks a **painter**, which the server registers for its
World (`set_painter`), and the picture is drawn by that same code in a browser; its size is
bounded (`MAX_BYTES`, `MAX_PX`). Where no picture can be had, the tool says so in words and
gives the readings the picture would have shown instead (`CHART_WORDS`, `SHIP_WORDS`: the
ship's state readings are the words of the view, which the station has).

**Each seat's own (package 135, step 2; the seats' plan).** Until then the painter asked the
player's open page, which drew the hull it followed from its own state: a station aboard a
consort, a prize or an enemy was served the player's chart and the player's ship, and a
station aboard her own was served the player's zoom and pencil. A page cannot paint another
hull without being sent her state, which would tell the player what they do not know. So the
painter is the server's own (`freesail.ui.painter`): `paint` hands it the asking **seat**
(`Seat`: the station's hull, `world.own` as its tools read it, and the station), the painter
builds that hull's own snapshot and drawing and draws them in a browser page it keeps, and
each picture is kept under the seat that asked it. No page the player has open is asked.

**Shelved as the library is.** A picture is a book (`tools.book_of`): its result in the
conversation is its handle, its words and the picture's id; a door that carries images
(the MCP bridge, the API door) fetches the picture by its id from the game and shows it,
and once the book is shelved the result is its line and the picture is no longer sent.
A picture never goes back by itself (package 45c, the owner's notes 2, 4 and 16 of gate
m6a-2: a model whose picture went back unbidden took it that it had never seen one): the
model puts it back with `shelve` and a note of what it saw, kept in the line with the
time the picture was open. The picture itself is held by the painter in memory, the
newest `KEPT` of them, and never enters the journal, the transcript, a save or the log; a
note that it was shown, with its size and the angle asked, is kept in the transcript with
the reply that asked it (`Harness`, "shown").

The tools that make pictures (`tools.PICTURE_TOOLS`) are offered only at the doors that
carry an image (`tools.PICTURE_DOORS`): the local runner's models read words.

**Package 45.** Each picture is drawn on an offscreen canvas of a fixed size that owes
nothing to a layout (`client/painter.js`: the chart 1200 by 900, the ship's view 960 by
720, scaled to `MAX_PX`), with the picture's own background; the chart is centred on the
account at a **span** (`SPANS`: `harbour`, two miles across; `coast`, twenty; `passage`, a
hundred and fifty; `whole`, the chart's envelope), or, when none is said, fitted to her
track (since package 135, step 2: the player's zoom was the page's own view), and the
tool's words say which. A shelved picture's stub says what it
was and that it was shown (`harness.Harness._stub`), since a model reading its own
history with the picture gone from it concluded it had never seen one (the owner's
wardroom run of gate m6a).
"""

from __future__ import annotations

import weakref
from dataclasses import dataclass
from typing import Any, Protocol

__all__ = [
    "CHART",
    "MAX_BYTES",
    "MAX_PX",
    "SHIP",
    "Painter",
    "Picture",
    "SPANS",
    "SPAN_WORDS",
    "Seat",
    "SeatPainter",
    "facing_of",
    "paint",
    "painter_of",
    "set_painter",
    "span_of",
]

CHART = "chart"
SHIP = "ship"

# The chart picture's spans (package 45): miles across the shorter way, centred on the
# account; "whole" is the chart's envelope, which the page works from the chart's bounds.
# Judgement: a harbour's approach, a day's coast, a passage's leg, and the chart as built.
SPANS: dict[str, float | None] = {"harbour": 2.0, "coast": 20.0, "passage": 150.0, "whole": None}
SPAN_WORDS: dict[str, str] = {
    "harbour": "the harbour span, two miles across",
    "coast": "the coast span, twenty miles across",
    "passage": "the passage span, a hundred and fifty miles across",
    "whole": "the whole chart as built",
    "": "fitted to her track",
}

# The bound on a picture (judgement: a chart or a ship's view at the page's own size is a
# few hundred kilobytes as a PNG; the Messages API takes an image of five megabytes, and a
# picture past a megabyte and a half costs more context than it shows). The page scales
# its picture so that its longer side is at most `MAX_PX` (the size above which the API
# scales an image down itself) and the server refuses a post larger than `MAX_BYTES`.
MAX_BYTES = 1_500_000
MAX_PX = 1568

# How long the tool waits for its picture, in real seconds (judgement: the painter draws
# the chart in tens of milliseconds and the ship's view in a little more, measured in the
# seats' plan, item 7; five seconds is a browser that has stopped answering). The first
# picture of a game waits for the browser's start as well (`freesail.ui.painter`).
PAINT_WAIT_S = 5.0
# How long it waits for the new view's picture of the ship (`--picture webgl`), which is drawn in
# one piece: with twelve ships in it a machine of one core and no graphics card took 5.0 to 6.1
# seconds, and lost every one of them to the wait above (the view's reader; the lead's nudge 446).
PAINT_WAIT_GL_S = 10.0

# The pictures the painter keeps for the doors to fetch (judgement: a station shelves a
# picture within its three turns; several stations at once, each with a few, fit in this).
KEPT = 24

# The media types a page may post.
MEDIA_TYPES: tuple[str, ...] = ("image/png", "image/jpeg", "image/webp")

# The readings each picture would show, given in its place where none can be had.
CHART_WORDS: tuple[str, ...] = (
    "reckoning",
    "reckoning_uncertainty",
    "heading",
    "course",
    "speed",
    "variation",
    "land",
    "nearest_land",
    "depth_of_water",
    "dangers",
    "in_sight",
    "sail_in_sight",
)
SHIP_WORDS: tuple[str, ...] = (
    "heading",
    "heel",
    "apparent_wind_angle",
    "apparent_wind_speed",
    "true_wind_from",
    "true_wind_speed",
    "helm",
    "sea",
    "motion",
    "manoeuvre_in_hand",
    "work_in_hand",
    "sails",
)


@dataclass(frozen=True)
class Seat:
    """Who asks for a picture (package 135, step 2): the hull the station is in (`world.own`
    as its tools read it, a Hull or the World's own), her id, and the station's name. The
    painter draws her and no other, and keeps the picture under both."""

    hull: Any
    hull_id: str
    station: str
    # in a boat, on neither ship (the lead's nudge 260): her ship's view drawn as a man in her
    # boat sees her, with no instrument's figure
    afloat: bool = False


class NotInSight(str):
    """A name asked of a picture that the deck has not had, of a ship in sight all the same: nothing
    answers to it, and it is refused where a name of no ship is and in the same words, so that no
    guess is confirmed (`tools.call`; the door's reader on the view's pilots)."""

    __slots__ = ()


@dataclass(frozen=True)
class Picture:
    """A picture the painter drew: its id, its media type and bytes, its size in pixels,
    which view it is and from where, the ship's time it was asked at, and the seat that
    asked it (package 135, step 2: the hull's id and the station; "" from a painter that
    keeps none)."""

    id: str
    media_type: str
    data: bytes
    width: int
    height: int
    view: str
    facing: str
    stamp: str
    span: str = ""  # the chart's span (package 45): a key of SPANS, or "" fitted to her track
    hull: str = ""
    station: str = ""
    from_deck: bool = False  # seen from her own deck and not from off her
    about: str = ""  # what it has of the ships in sight, said with it (the orbit's pilot)

    def note(self) -> dict[str, Any]:
        """What is kept of it in the transcript: everything but the picture."""
        return {
            "id": self.id,
            "view": self.view,
            "facing": self.facing,
            "media_type": self.media_type,
            "bytes": len(self.data),
            "width": self.width,
            "height": self.height,
            "stamp": self.stamp,
            **({"span": self.span} if self.view == CHART else {}),
        }

    def title(self) -> str:
        """The short name of the picture, for its book's handle and its stub."""
        if self.view == CHART:
            return f"the chart at {self.stamp} ({SPAN_WORDS.get(self.span, self.span)})"
        if self.from_deck:
            return f"the view {self.facing} at {self.stamp}"
        return f"the ship's view from {self.facing} at {self.stamp}"

    def words(self) -> str:
        if self.view == CHART:
            what = (
                "The chart by the ship's account, the ship at the centre, "
                f"{SPAN_WORDS.get(self.span, self.span)} (the scale bar is drawn on it)"
            )
        else:
            what = f"The ship as the viewer shows her, seen from {self.facing}"
            if self.from_deck:
                what = f"What is seen {self.facing}"
        about = f"{self.about} " if self.about else ""
        return (
            f"{what}, at {self.stamp}: a picture of {self.width} by {self.height} pixels. "
            f"{about}It is a book that stays until you put it back (it never goes back by itself): "
            "write in your journal what it shows, then shelve it with a note of what you saw; "
            "your conversation then holds a line with the time it was open and your note, "
            "and asking again draws a fresh one."
        )


class Painter(Protocol):
    """A painter that draws one picture whoever asks: a test's stand-in."""

    def paint(self, view: str, facing: str, stamp: str, span: str = "") -> Picture | str:
        """A picture of the view, or the words why there is none."""
        ...

    def get(self, picture_id: str) -> Picture | None: ...


class SeatPainter(Protocol):
    """The server's painter (package 135, step 2): each picture drawn from the asking seat's
    own hull (`freesail.ui.painter.Painter`)."""

    def paint_for(
        self, world: Any, seat: Seat, view: str, facing: str, stamp: str, span: str = ""
    ) -> Picture | str:
        """A picture of the seat's own view, or the words why there is none."""
        ...

    def get(self, picture_id: str) -> Picture | None: ...


_PAINTERS: weakref.WeakKeyDictionary[Any, Painter | SeatPainter] = weakref.WeakKeyDictionary()


def set_painter(world: Any, painter: Painter | SeatPainter | None) -> None:
    """The driver's painter for its World (the browser's server); None takes it away. Kept
    beside the World and not on it, so that a save or a checkpoint never holds it."""
    from freesail.world.hulls import world_of

    world = world_of(world)  # the World's, read through any handle of it (package 97)
    if painter is None:
        _PAINTERS.pop(world, None)
    else:
        _PAINTERS[world] = painter


def painter_of(world: Any) -> Painter | SeatPainter | None:
    from freesail.world.hulls import world_of

    return _PAINTERS.get(world_of(world))


# What the painter says of a picture its page failed at.
UNDRAWN_WORDS = "The painter could not draw it: its page failed to draw this picture"


def draws_from_deck(world: Any) -> bool:
    """Whether the World's painter draws what is seen from her own deck (`--picture orbit`)."""
    return bool(getattr(painter_of(world), "orbit", None))


def facing_of(words: str) -> tuple[float | None, str]:
    """Where the viewer stands, from the tool's words: degrees from the bow, clockwise (0
    right ahead, 90 the starboard beam, 180 right astern, 270 the larboard beam), or one
    of those names; "" or 'leeward' for abeam to leeward, the viewer's own default. The
    degrees (None for leeward) and the words for it. Refused in words otherwise."""
    w = " ".join(str(words or "").lower().replace("°", " ").split()).removesuffix(" degrees")
    named = {
        "ahead": 0.0,
        "right ahead": 0.0,
        "the bow": 0.0,
        "starboard beam": 90.0,
        "the starboard beam": 90.0,
        "starboard": 90.0,
        "astern": 180.0,
        "right astern": 180.0,
        "the stern": 180.0,
        "larboard beam": 270.0,
        "the larboard beam": 270.0,
        "larboard": 270.0,
        "port": 270.0,
    }
    if w in ("", "leeward", "to leeward", "abeam to leeward"):
        return None, "abeam to leeward"
    if w in named:
        deg = named[w]
    else:
        try:
            deg = float(w) % 360.0
            if deg != deg:  # "nan", or a number past counting
                raise ValueError
        except ValueError:
            raise ValueError(
                f"'{words}' is not a place to stand: give degrees from the bow, clockwise "
                "(0 right ahead, 90 the starboard beam, 180 right astern, 270 the larboard "
                "beam), or 'leeward'."
            ) from None
    d = int(round(deg)) % 360
    if d == 0:
        said = "right ahead"
    elif d == 90:
        said = "the starboard beam"
    elif d == 180:
        said = "right astern"
    elif d == 270:
        said = "the larboard beam"
    else:
        said = f"{'starboard' if d < 180 else 'larboard'}, {min(d, 360 - d)} degrees from the bow"
    return float(d), said


def span_of(words: str) -> str:
    """The chart's span from the tool's words: a key of `SPANS`, or "" for none (fitted to
    her track). Refused in words otherwise."""
    w = " ".join(str(words or "").lower().split()).removeprefix("the ").removesuffix(" span")
    if w in ("", "page", "the page's view", "as shown", "current"):
        return ""
    if w in SPANS:
        return w
    raise ValueError(
        f"'{words}' is not a span of the chart: say harbour (two miles across), coast "
        "(twenty), passage (a hundred and fifty) or whole (the chart as built), or nothing "
        "for the chart fitted to her track."
    )


def seat_of(world: Any, station: str = "", afloat: bool = False) -> Seat:
    """The seat a tool asks from: the hull its World handle reads as its own, and the
    station (package 135, step 2); `afloat` where its person is in a boat (nudge 260)."""
    hull = getattr(world, "own", None)
    return Seat(hull, str(getattr(hull, "id", "") or ""), str(station or ""), bool(afloat))


def paint(
    world: Any,
    view: str,
    facing: str = "",
    span: str = "",
    station: str = "",
    afloat: bool = False,
    aim: dict[str, Any] | None = None,
) -> Picture | str:
    """The picture of a view through the World's painter, drawn from the asking seat's own
    hull (`seat_of`), or the words why there is none (no painter, no browser to draw in, a
    hull that cannot be drawn, a picture too large)."""
    from freesail import units
    from freesail.world.hulls import world_of

    painter = painter_of(world)
    if painter is None:
        return "This game has no painter (pictures are drawn by the game's own server)"
    stamp = units.time_stamp(world.clock.ship_time)
    paint_for = getattr(painter, "paint_for", None)
    if paint_for is not None:
        seat = seat_of(world, station, afloat)
        if aim:  # from her deck, or focused on a thing in sight
            return paint_for(world_of(world), seat, view, facing, stamp, span, aim)
        return paint_for(world_of(world), seat, view, facing, stamp, span)
    # a stand-in of a test's own, which draws whoever asks
    stand_in: Any = painter
    try:
        return stand_in.paint(view, facing, stamp, span)
    except TypeError:
        # a stand-in from before the span (package 45)
        return stand_in.paint(view, facing, stamp)


# Why a picture is not shown by a door (package 98, step 4), for `not_shown`.
NOT_SENT = "this door sends no picture to its model"
NOT_FETCHED = "the game no longer holds it; ask for it again"


def not_shown(value: dict[str, Any], why: str) -> dict[str, Any]:
    """A picture tool's result as a door gives it where the picture cannot be shown (package
    98, step 4): the words say so, and why, and give the readings the picture shows, never
    its size in pixels as if it had been sent."""
    pic = value.get("picture") if isinstance(value.get("picture"), dict) else {}
    if pic.get("view") == CHART:
        what = f"the chart ({SPAN_WORDS.get(str(pic.get('span') or ''), 'fitted to her track')})"
    else:
        facing = str(pic.get("facing") or "abeam")
        what = (
            f"what is seen {facing}"
            if facing.startswith("from ")
            else f"the ship seen from {facing}"
        )
    stamp = f" at {pic['stamp']}" if pic.get("stamp") else ""
    return {
        "words": f"A picture of {what}{stamp} was drawn, but it is not shown to you: {why}. "
        "The readings it shows, in words, instead.",
        "readings": dict(value.get("readings") or {}),
    }


def shown_result(value: dict[str, Any]) -> dict[str, Any]:
    """A picture tool's result as a door sends it beside the image it shows: the readings
    left out, the picture being there to read (package 98, step 4)."""
    return {k: v for k, v in value.items() if k != "readings"}
