"""The server's painter: each station's chart and ship's view drawn from her own ship (package
135, step 2; the seats' plan, items 3 to 5).

**The fault it mends.** The one painter before (`server.Easel`) asked every open page, and the
page painted the hull it followed from its own state: its snapshot, its drawing, its zoom and
the player's pencil. A station aboard a consort, a prize or an enemy was served the player's
chart and the player's ship, and a station aboard the followed hull the player's zoom and
pencil. A page cannot paint another hull without being sent her state, which would tell the
player what they do not know (rule 5). So no page paints for a station.

**The mend.** `pictures.paint` hands the painter the asking seat (`pictures.Seat`: her hull, as
the station's tools read it, and the station). `Painter.paint_for` builds that hull's own
snapshot and drawing under `World.as_hull`, in the tool's own thread with the World's lock
held, and hands them as data to its **canvas**: `Chromium`, a headless browser of the server's
own, started on the first picture and kept while the server runs, whose page
(`client/painter.html`) draws them with the game's own code (`client/painter.js`, over
`map.js`, `projection.js` and `shipview.js`). The chart's data go to that page once a game.
Each picture is kept here under its seat, the newest `pictures.KEPT`, for the doors to fetch
by id (`remote.Desk.picture` gives it only to the station that asked it). No page the player
has open is ever asked, and the socket carries no picture's request.

**What each seat gets** (the seats' plan, item 5): her own chart (her reckoning, track, noons,
bearings and soundings, fitted to her track when no span is asked, and no pencil: the
player's marks are the player's) and her own ship (her rig, sails, heel and damage). A hull
that cannot be drawn (asleep, a boat under oars, no spar standing) is refused the view in
words, and the tool gives the readings; the chart is drawn. Where no browser can be started
the words say so, with the readings, as a door without images reads words today.

A canvas is anything with `wants_chart(key)`, `draw(request, wait_s)` and `close()`: a test
gives its own (`create_app(canvas=...)`) where the browser is not what it tests.
"""

from __future__ import annotations

import base64
import json
import math
import os
import queue
import secrets
import sys
import threading
import time
import weakref
from collections import OrderedDict
from concurrent.futures import CancelledError, Future
from concurrent.futures import TimeoutError as FutureTimeout
from pathlib import Path
from typing import Any

__all__ = ["CLIENT_DIR", "Chromium", "Painter", "START_WAIT_S"]

CLIENT_DIR = Path(__file__).resolve().parents[2] / "client"
PAGE = "painter.html"

# How long the first picture waits for the browser to start and its page to load, in real
# seconds (judgement: the browser starts in a fraction of a second warm and a few seconds
# cold, measured in the seats' plan, item 7; thirty is a machine that is slow to start one).
# Every later picture waits `pictures.PAINT_WAIT_S`, or the new view's `pictures.PAINT_WAIT_GL_S`;
# the new view's first waits this long too, as the first chart does (`Chromium.draw`).
START_WAIT_S = 30.0

# The page's own bound on a paint, as a share of the tool's wait (the lead's nudge 258, item 3):
# a paint that never resolves is cut off in the page before the tool stops waiting, so that the
# browser's thread is free for the next; only a page that stops answering altogether outlasts
# it, and then every picture asked while it is still held is refused at once, and the next after
# it is let go is drawn (`Chromium.draw`; nudge 444: one late picture had ended them all).
# Judgement: four fifths leaves the reply time to cross back.
PAGE_BOUND = 0.8
# The part of the tool's wait within which the page may still be telling which ships are in the
# picture it has drawn (the lead's nudge 541: that telling may never cost the picture itself). It
# begins no drawing for it that would end later, and says in words that it had not the time for the
# rest. Six tenths, by judgement: the cloud's machine has twelve ships drawn by some 4.2 seconds of
# the ten and told by 5.6; what is left is for a slower one's last drawing and the way back.
TELL_SHARE = 0.6

# The words for a picture the browser did not draw in time, and for one asked while the browser is
# still held by it, which costs its asker nothing (nudges 258 and 444).
LATE_WORDS = "The picture was not drawn in {wait:g} seconds (ask again in a little while)"
BUSY_WORDS = (
    "The painter is still held by a picture asked before, which came late (ask again in a "
    "little while)"
)
# How long after a late picture was asked its browser is taken to have stopped, and the words from
# then on, said once on the server's own window too (nudge 446): "ask again" for ever told nobody.
# Should it answer after all, the next picture is drawn.
HELD_S = 60.0
STOPPED_WORDS = (
    "The painter's browser has stopped answering, and no picture is drawn until the game's "
    "server is started again"
)

# A paint and a chart, each bounded in the page by a timer of its own (nudge 258, item 3).
PAINT_JS = (
    "([t, ms]) => Promise.race([window.FreeSailPainter.paint(JSON.parse(t)), new Promise("
    "(_, no) => setTimeout(() => no(new Error('the page did not draw it in time')), ms))])"
)
CHART_JS = (
    "([t, ms]) => Promise.race([Promise.resolve(window.FreeSailPainter.setChart("
    "JSON.parse(t))), new Promise((_, no) => setTimeout(() => no(new Error("
    "'the page did not take the chart in time')), ms))])"
)


def _page_files(client_dir: Path = CLIENT_DIR) -> tuple[str, ...]:
    """The page and the files it names (its scripts and its stylesheet), read from the page
    itself so that the list and the page cannot part."""
    import re

    try:
        text = (client_dir / PAGE).read_text(encoding="utf-8")
    except OSError:
        return (PAGE,)
    return (PAGE, *re.findall(r'(?:src|href)="([^":/?#]+)"', text))


# The page's own files, the only requests its browser lets through (nudge 258, hardening);
# its content policy (`client/painter.html`) says the same in the page.
PAGE_FILES: tuple[str, ...] = _page_files()


def page_file_asked(url: str, client_dir: Path) -> bool:
    """Whether a request of the painter's page is for one of its own files (`PAGE_FILES`,
    from `client_dir`); every other request is refused (the lead's nudge 258)."""
    root = client_dir.resolve().as_uri().rstrip("/") + "/"
    url = str(url or "").split("#", 1)[0].split("?", 1)[0]
    return url.startswith(root) and url[len(root) :] in PAGE_FILES


# The browsers tried, in order (the seats' plan, item 3): Playwright's own Chromium, else the
# machine's Chrome, else its Edge (on every Windows). A browser named to the painter is tried
# before them (`_named_browsers`), as the tools' and the tests' probes read it.
CHANNELS: tuple[tuple[str, str], ...] = (
    ("", "Playwright's Chromium"),
    ("chrome", "the machine's Chrome"),
    ("msedge", "the machine's Edge"),
)


# The pilot of the orbit's picture (the owner, V-g61: "in orbit ideally, with a fixed height and
# zoom for now"): the eye's height as degrees above the water, its distance as the page counts
# it (1: she fills the view at any bearing), and the picture's size, wide as the page's own panel
# is. The owner's to change.
ORBIT: dict[str, Any] = {"tilt_deg": 8.0, "zoom": 1.0, "px": [1280, 720]}


# The view from her deck (the owner's notes 6 and 7 of 10 December): the glass's powers by
# their words, as the view's own (`shipgl.js`, GLASS_POWERS), and the naked eye's height of view
GLASSES = {"": None, "none": 0, "eye": 0, "low": 1, "high": 2}
_POWERS = (1, 8, 20)
_EYE_FOV_DEG = 45.0
_MARK_HIGH_M = 20.0  # a mark is looked at as a thing of this height (judgement)


# Where the eye is, in words, by the place it looks from (`world.stands.EYES`; package 135): "the
# deck" is her forecastle, a deep waist seeing no sea, and "the tops" the foremost top that stands
# (`stand.mast`).
FROM = {
    "quarterdeck": "from her deck",
    "deck": "from her forecastle",
    "tops": "from her {mast} top",
    "masthead": "from her masthead",
    "stern sheets": "from her stern sheets",
    "cabin": "from her great cabin",
    "gunroom": "from her gunroom",
    "galley": "from her galley",
    "sick berth": "from her sick berth",
}


def _from(stand: dict[str, Any]) -> str:
    """Where the eye of `stand` (`world.stands.served`) is, in words."""
    return FROM[stand["place"]].format(mast=str(stand.get("mast") or "fore").split(".")[0])


def _aimed(world: Any, facing: str, aim: dict[str, Any], snap: Any) -> dict[str, Any] | str:
    """Where the picture looks: `aim` as asked ({deck, stand, focused_on, glass}) with `turn_deg`
    (clockwise from her bow), `glass` (0 the eye, 1 and 2 the glass's powers), `words` and, with a
    thing named, `name` and `target` {dist_m, high_m}; or the words why not. A thing is named as
    `take a bearing of` names it (`Lookout.find`), and only one in sight answers. `stand` is where
    the asker stands (`world.stands.pictured`), her quarterdeck where it is not said. In a room of
    hers the glass is put to a window or an open port, and what is named is in sight by one: looking
    where there is none he has the naked eye, and nothing out there answers (the lead's nudge
    1091)."""
    from freesail.agents.pictures import NotInSight
    from freesail.world.stands import looks_out

    stand = aim.get("stand") or {"place": "quarterdeck"}
    at = _from(stand)
    asked = aim.get("focused_on")
    deck, named = bool(aim.get("deck")), str(asked or "").strip()
    glass = GLASSES[str(aim.get("glass") or "").strip().lower()]
    if not named:
        deg, said = _looking(facing, str((snap.get("ship") or {}).get("tack") or ""))
        if glass and not looks_out(world.ship, stand["place"], deg, snap.get("guns") or []):
            glass = 0
        power = _POWERS[glass or 0]
        return {
            "deck": deck,
            "turn_deg": deg,
            "glass": glass or 0,
            "stand": stand,
            "words": f"{at}, looking {said}"
            + (f", through the glass ({power} times)" if glass else ""),
        }
    from freesail.api import sail_keys
    from freesail.api.viewer_ships import relative_place

    s = None if isinstance(asked, NotInSight) else world.lookout.find(named, world)
    if s is None:
        return f"Nothing in sight answers to '{named}'"
    ship = world.ship
    vessel = world.lookout._vessel(world, s) if s.seen_as == "sail" else None
    if vessel is not None:
        # the ship herself where she lies, as the view draws her
        lies, dist = relative_place(world.position, float(ship.heading), vessel.position)
        turn = math.degrees(math.atan2(lies[1], lies[0])) % 360.0
        # a ship is about as high as she is long, from her length as the view is served it
        key = sail_keys.key_of(world, vessel.id)
        served = next((x for x in snap.get("ships") or [] if x.get("key") == key), {})
        high = 1.1 * float(served.get("length_m") or 30.0)
        name = world.lookout.sail_name(s.feature.id)
    else:
        turn = (s.bearing_deg - math.degrees(float(ship.heading))) % 360.0
        dist, high, name = float(s.distance_m), _MARK_HIGH_M, s.feature.name
    if deck and not looks_out(ship, stand["place"], turn, snap.get("guns") or []):
        return f"Nothing in sight answers to '{named}'"
    if glass is None:
        # the stronger glass that holds the whole of her; a mark by the weaker
        room = 2.0 * math.tan(math.radians(_EYE_FOV_DEG / 2)) * dist * 0.9
        glass = (
            0
            if not deck
            else 1
            if vessel is None
            else next((g for g in (2, 1) if high * _POWERS[g] <= room), 0)
        )
    by = f", through the glass ({_POWERS[glass]} times)" if glass else ""
    return {
        "deck": deck,
        "turn_deg": turn,
        "glass": glass,
        "stand": stand,
        "name": name,
        "target": {"dist_m": dist, "high_m": high},
        "words": f"{at}, looking at {name}, {_looking(str(round(turn)))[1]}{by}",
    }


def _looking(facing: str, tack: str = "") -> tuple[float, str]:
    """Which way an eye on deck looks, by `facing`'s own words and degrees (0 ahead, the default;
    90 to starboard, 180 astern, 270 to larboard; 'leeward' by the `tack` she is on), and the words
    for it."""
    from freesail.agents import pictures as P

    asked = P.facing_of(facing)[0]
    if asked is None and str(facing or "").strip():
        deg, said = _looking("90" if tack == "larboard" else "270")  # as `P.leewardFacing`
        return deg, f"to leeward, {said}"
    deg = asked or 0.0
    d = int(round(deg)) % 360
    named = {0: "ahead", 90: "to starboard", 180: "astern", 270: "to larboard"}
    if d in named:
        return deg, named[d]
    return (
        deg,
        f"{min(d, 360 - d)} degrees from the bow to {'starboard' if d < 180 else 'larboard'}",
    )


# From aloft the sail before him may fill the view, with no ship behind it to be told of (the lead's
# nudge 516): from these shares of the horizon hidden by her own canvas the words say so.
# From 95 in the hundred it is nearly the whole: a ship may be seen in what is left (nudge 762).
_OWN_CANVAS = ((0.95, "nearly the whole"), (0.6, "most"))


def _own_canvas(framed: Any) -> str:
    """The words for a view that her own sails fill ("" where they do not, or it was not told)."""
    own = framed.get("own") if isinstance(framed, dict) else None
    much = next((words for share, words in _OWN_CANVAS if own is not None and own >= share), "")
    return f"Her own canvas hides {much} of the horizon that way." if much else ""


def _about(framed: Any, deck: bool = False, in_sight: int = 0) -> str:
    """The words of what the orbit's picture has of the ships in sight, for the model it is shown:
    how many are in it, of those drawn and of those in sight; how many lie that way and cannot be
    seen in it, and why; how many there was not the time to look for; and the place to stand that
    takes in more, or from her deck how the others lie ("" with none in sight)."""
    if not isinstance(framed, dict) or not framed.get("of"):
        return ""
    of, lie = int(framed["of"]), [_on_the_bow(int(d)) for d in framed.get("elsewhere") or []]
    one, more = of == 1 and in_sight <= 1, in_sight > of
    count = {k: int(framed.get(k) or 0) for k in ("shown", "untold", *(k for k, _ in WHY_NOT))}
    shown, untold = count["shown"], count["untold"]
    if untold and not any(count[k] for k in count if k != "untold"):
        # no word of any that she is in it or is not (the lead's nudge 541)
        there = "One other ship is" if one else f"{max(in_sight, of)} other ships are"
        whose = (
            "She lies"
            if one
            else "The nearest lie"
            if len(lie) > ELSEWHERE_SAID or more
            else "They lie"
        )
        return (
            f"{there} in sight; there was not the time to tell which of them the picture has. "
            f"{whose} {', '.join(lie[:ELSEWHERE_SAID])}."
        ).replace("which of them the picture has. She", "whether the picture has her. She")
    why = [
        f"1 lies that way {words}"
        if count[k] == 1
        else f"{count[k]} lie that way {_of_more(words)}"
        for k, words in WHY_NOT
        if count[k]
    ]
    if untold:
        why.append(
            f"there was not the time to look for the other {untold if untold > 1 else 'one'}"
        )
    if one:
        said = f"The one other ship in sight is {'' if shown else 'not '}in the picture"
        why = [w.replace("1 lies", "she lies", 1) for w in why]
    else:
        said = f"Of the {max(in_sight, of)} other ships in sight, "
        said += f"the {of} nearest are drawn, and " if more and of > 1 else ""
        said += "the nearest is drawn, and " if more and of == 1 else ""
        if untold:
            # those there was the time for are told, and no more is claimed (the lead's nudge 551)
            said += f"at least {shown}" if shown else "none that there was the time to look for"
            said += f" {'are' if shown > 1 else 'is'} in the picture"
        else:
            said += f"{shown or 'none'} {'is' if shown == 1 else 'are'} in the picture"
    said = "; ".join([said, *why])
    if int(framed.get("best_shown") or 0) > shown:
        said += f"; from {int(framed['best'])} degrees it would have " + (
            "her" if one else str(int(framed["best_shown"]))
        )
    if deck:
        lie = lie[:ELSEWHERE_SAID]
        whose = "She lies" if one else "Others lie" if len(lie) > 1 else "Another lies"
        return f"{said}." + (f" {whose} {', '.join(lie)}." if lie else "")
    return said + ". You look past her from where you stand: to see a ship, stand opposite it."


UNSEEN = "and cannot be seen:"
# why a ship who lies that way is not in the picture, by the page's own counts (`whatIsSeen`). One
# behind another may show in part, and one who touches another may be told from her by a sharp eye:
# the words deny neither (the view's reader, nudge 694)
WHY_NOT = (
    ("hidden", f"{UNSEEN} this ship's own side or gear is in the way"),
    ("behind", "and is covered, in whole or in part, by another ship"),
    ("against", "and is not easily told from what she touches in it, a ship or this one's gear"),
    ("land", f"{UNSEEN} the land is in the way"),
    ("far", "and cannot be made out in it, so small or so faint"),
)
ELSEWHERE_SAID = 4  # how many ships out of the picture are placed in words, the nearest first


def _of_more(words: str) -> str:
    """`WHY_NOT`'s words of one ship, said of more than one."""
    # at their head alone: "the land is in the way" of several as of one
    words = f"and are {words[7:]}" if words.startswith("and is ") else words
    return words.replace("she touches", "they touch", 1)


def _on_the_bow(deg: int) -> str:
    """A bearing from the bow in words: "135 degrees from the bow to larboard"."""
    d = deg % 360
    if d in (0, 180):
        return "right ahead" if d == 0 else "right astern"
    return f"{min(d, 360 - d)} degrees from the bow to {'starboard' if d < 180 else 'larboard'}"


# with a picture from off her, where the one from the deck was the default and could not be drawn
NOT_FROM_THE_DECK = "What is seen from her deck could not be drawn, so she is shown from off her."

# what a seat is told where a fault of the game's own kept its picture from being made
FAULT_WORDS = "The picture could not be made, by a fault in the game and not in what was asked"


class Painter:
    """The server's painter (`pictures.SeatPainter`): a picture drawn from the asking seat's own
    hull by its canvas, and kept under the seat."""

    def __init__(
        self,
        canvas: Any = None,
        wait_s: float | None = None,
        gl: bool = False,
        orbit: dict[str, Any] | None = None,
    ) -> None:
        from freesail.agents import pictures

        self.canvas = canvas if canvas is not None else Chromium()
        # the ship's view drawn by the WebGL view's code (package 135, step 9), today's where the
        # page cannot draw it
        self.gl = bool(gl)
        self.orbit = orbit  # the pilot's (`ORBIT`), or None
        self.wait_s = pictures.PAINT_WAIT_S if wait_s is None else float(wait_s)
        # the new view's picture is waited for longer (nudge 446)
        self.gl_wait_s = pictures.PAINT_WAIT_GL_S if wait_s is None else float(wait_s)
        self._lock = threading.Lock()
        self._kept: OrderedDict[str, Any] = OrderedDict()
        # what the page says it drew, by the picture's id (the hull, the centre, the marks)
        self._records: OrderedDict[str, dict[str, Any]] = OrderedDict()
        # each World's chart key: the canvas is sent a game's chart once
        self._charts: weakref.WeakKeyDictionary[Any, str] = weakref.WeakKeyDictionary()
        # the last fault met in making a picture, for the owner and a developer (`paint_for`)
        self.last_fault = ""

    def _chart_key(self, world: Any) -> str:
        with self._lock:
            key = self._charts.get(world)
            if key is None:
                key = self._charts[world] = secrets.token_hex(6)
            return key

    def paint_for(
        self,
        world: Any,
        seat: Any,
        view: str,
        facing: str,
        stamp: str,
        span: str = "",
        aim: dict[str, Any] | None = None,
    ) -> Any:
        """The seat's own picture of `view`, or the words why there is none. Called in the
        tool's thread with the World's lock held: her data are read here, and the canvas only
        draws them. The lock is the caller's (a door's call, or the clock's own tick for a seat it
        samples) and is held until the picture is drawn or given up, `wait_s` or `gl_wait_s` at
        most (and `wait_s` more for one from off her where the deck's could not be drawn), because
        the tool's answer is made whole within the call that reads for it.

        A seat of the driver's own is sampled within the clock's tick, so that a fault raised
        here would end the clock and the game with it, whichever reading met it: her snapshot,
        a ship in sight's drawing, the coast's asking or the chart (step 9's reader; the lead's
        nudge 294). Whatever it is, the seat is told in words that there is no picture, and
        `last_fault` keeps it for the owner, said once on the server's own window."""
        from freesail.agents.pictures import UNDRAWN_WORDS

        try:
            made = self._paint_for(world, seat, view, facing, stamp, span, aim)
            if made == UNDRAWN_WORDS and aim and aim.get("unasked"):
                # the deck was the default and nobody's word, and its page cannot draw it (no WebGL2
                # to be had, or its drawing lost twice): she is drawn from off her, as she was
                # before it was the default, by the plain picture, which wants none (nudge 761)
                made = self._paint_for(world, seat, view, facing, stamp, span, undrawn=True)
            return made
        except Exception as e:  # noqa: BLE001 - kept for the owner; no reading may end the clock
            fault = f"{type(e).__name__}: {e}"[:500]
            if fault != self.last_fault:
                print(f"A picture could not be made: {fault}", file=sys.stderr, flush=True)
            self.last_fault = fault
            return FAULT_WORDS

    def _paint_for(
        self,
        world: Any,
        seat: Any,
        view: str,
        facing: str,
        stamp: str,
        span: str,
        aim: dict[str, Any] | None = None,
        undrawn: bool = False,
    ) -> Any:
        """`paint_for`'s own; `undrawn` where the view from the deck could not be drawn: the plain
        picture of her from off her, whose words say so."""
        from freesail.agents import pictures as P
        from freesail.agents.agent import DIRECTOR
        from freesail.api import queries, sail_keys, viewer_coast, viewer_ships
        from freesail.ui.server import ship_drawing
        from freesail.world import stands

        # asked before anything is read: a picture that cannot be drawn costs the World nothing
        held = getattr(self.canvas, "held", None)
        why = held() if held is not None else ""
        if why:
            return why
        deck, gl = bool(aim and aim.get("deck")), view == P.SHIP and self.gl and not undrawn
        deg, said = P.facing_of("" if deck else facing) if view == P.SHIP else (None, "")
        span = span if view == P.CHART else ""
        hull = seat.hull if seat.hull is not None else world.own
        graphs: dict[str, Any] = {}
        asked: Any = None
        coast_fault = ""
        if aim and not self.orbit:
            return "This game draws no picture from the deck or of a thing in sight"
        if aim and getattr(seat, "afloat", False):
            return "From the boat there is no deck to look from; ask it with neither"
        with world.as_hull(hull):
            most = viewer_ships.most_pictured(world)  # the world's own, not the page's setting
            snap = queries.snapshot(world, most)
            in_sight = viewer_ships.how_many_in_sight(world)
            if deck and stands.room_named((aim or {}).get("stand")):
                in_sight = 0  # below he is told of those he sees, and not of what the deck has
            cleared = stands.bulkheads_down(world.ship)
            if aim:
                aimed = _aimed(world, facing, aim, snap)
                if isinstance(aimed, str):
                    return aimed
                aim, said = aimed, aimed["words"] if deck else said
                if not deck:
                    # off her, on the far side of her from it, raised above her trucks
                    deg = (aim["turn_deg"] + 180.0) % 360.0
                    said = f"{P.facing_of(str(deg))[1]}, looking past her at {aim['name']}"
            if seat.station != DIRECTOR:
                # each vessel by her key to this hull, as the doors serve every other answer
                # (carried fault 127, `api.sail_keys`): the page draws what it is handed, so no
                # id reaches a picture; the director keeps the true ids, as at `tools.call`
                snap = sail_keys.served(world, snap)
            drawing = ship_drawing(world) if view == P.SHIP else None
            if gl:
                # what the WebGL picture draws besides her, read here with her snapshot (step 9):
                # each ship in sight's drawing by her key, and where the coast is read from
                for s in snap.get("ships") or []:
                    g = viewer_ships.graph_of(world, s.get("key", ""), most)
                    if g is not None:
                        graphs[s["key"]] = g
                asked = viewer_coast.what_is_asked(world)
        if view == P.SHIP:
            if drawing is None:
                return "She has no drawing to show (a ship with no ship file)"
            if getattr(hull, "awake", True) is False:
                # the seat aboard her, not an onlooker (the lead's nudge 258): her hull sails at
                # far detail, where her sails are kept by her plan and not worked one by one
                return (
                    "She is not drawn: her hull sails at far detail, where her sails are kept by "
                    "her plan and not as each is set; the readings say what she carries"
                )
            if drawing.get("undrawn"):
                return f"She is not drawn: {drawing['undrawn']}"
        request: dict[str, Any] = {
            "view": view,
            "hull": seat.hull_id,
            "snapshot": snap,
            "ship": drawing,
            "facing": deg,
            "facing_words": said,
            "span": span,
            "max_px": P.MAX_PX,
            "max_bytes": P.MAX_BYTES,
            "chart_key": "",
        }
        if gl:
            request["gl"] = True
            request["cleared"] = cleared  # her bulkheads are down, as the page is told
            request["graphs"] = graphs
            request["coast"], coast_fault = _coast_read(asked)
            if self.orbit and not getattr(seat, "afloat", False):
                # the pilot: from the orbit's eye; from a boat still from the water's level
                request["orbit"] = self.orbit
                if aim:
                    request["aim"] = aim
                    if not deck:
                        request["orbit"] = self.orbit | {"tilt_deg": 89.0}  # kept to the highest
        if view == P.SHIP and getattr(seat, "afloat", False):
            # from a boat: her as a man in her boat sees her, no heel in degrees (nudge 260)
            request["from_boat"] = True
        if view == P.CHART and snap.get("reckoning"):
            key = self._chart_key(world)
            request["chart_key"] = key
            if self.canvas.wants_chart(key):
                request["chart"] = queries.chart_block(world)
        made = self.canvas.draw(request, self.gl_wait_s if gl else self.wait_s)
        if isinstance(made, str) and getattr(self.canvas, "renewed", lambda: False)():
            # its page crashed under it and a new one is open: asked once more, and the game's
            # chart handed over again, which went with the page that held it
            if view == P.CHART and request.get("chart_key"):
                request["chart"] = queries.chart_block(world)
            made = self.canvas.draw(request, self.gl_wait_s if gl else self.wait_s)
        if isinstance(made, str):
            return made
        url = str(made.get("png") or "")
        head, _, body = url.partition(",")
        if head != "data:image/png;base64":
            return "The painter gave no picture"
        data = base64.b64decode(body)
        if not data:
            return "The painter gave an empty picture"
        if len(data) > P.MAX_BYTES:
            return f"The picture was {len(data):,} bytes, past the bound of {P.MAX_BYTES:,}"
        w, h = _png_size(data)
        framed = ((made.get("record") or {}).get("gl") or {}).get("in_frame")
        pid = secrets.token_hex(8)
        pic = P.Picture(
            pid,
            "image/png",
            data,
            w or int(made.get("width") or 0),
            h or int(made.get("height") or 0),
            view,
            said,
            stamp,
            span,
            hull=seat.hull_id,
            station=seat.station,
            from_deck=deck,
            about=NOT_FROM_THE_DECK
            if undrawn
            else " ".join(x for x in (_about(framed, deck, in_sight), _own_canvas(framed)) if x),
        )
        with self._lock:
            self._kept[pid] = pic
            self._records[pid] = dict(made.get("record") or {})
            if coast_fault:
                self._records[pid]["coast_fault"] = coast_fault
            if undrawn:
                self._records[pid]["deck_undrawn"] = getattr(self.canvas, "last_error", "")
            while len(self._kept) > P.KEPT:
                old, _ = self._kept.popitem(last=False)
                self._records.pop(old, None)
        return pic

    def get(self, picture_id: str) -> Any:
        with self._lock:
            return self._kept.get(str(picture_id))

    def record(self, picture_id: str) -> dict[str, Any] | None:
        """What the page said it drew for a picture it still holds: the hull's id, the centre
        (latitude and longitude by account on the chart, the plane's metres without one), the
        span drawn in words, and how many pencil marks were on it (none, ever)."""
        with self._lock:
            got = self._records.get(str(picture_id))
            return dict(got) if got is not None else None

    def close(self) -> None:
        self.canvas.close()


def _coast_read(asked: tuple[Any, ...] | None) -> tuple[dict[str, Any] | None, str]:
    """The coast for a picture, and the fault that kept it out, or "": the picture is drawn
    without her coast, and its record keeps the fault for the owner (`Painter.paint_for`; the
    lead's nudge 294)."""
    from freesail.api import viewer_coast

    if asked is None:
        return None, ""
    try:
        return viewer_coast.coast_from(*asked), ""
    except Exception as e:  # noqa: BLE001 - kept for the owner; the picture drawn without it
        return None, f"the coast could not be read: {type(e).__name__}: {e}"[:500]


def _named_browsers() -> list[str]:
    """The browsers named to the painter before Playwright's own, as the repository's probes
    find them (`tools/browser_probe.py`): `FREESAIL_CHROMIUM`, then the `chromium` link under
    `PLAYWRIGHT_BROWSERS_PATH` (a machine's browsers installed for a Playwright other than the
    one the game runs with). Each one that exists."""
    named = [os.environ.get("FREESAIL_CHROMIUM") or ""]
    folder = os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or ""
    named.append(str(Path(folder) / "chromium") if folder else "")
    return [n for n in named if n and Path(n).exists()]


def _png_size(data: bytes) -> tuple[int | None, int | None]:
    """A PNG's width and height from its header, or (None, None) when it is no PNG."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None, None
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


class Chromium:
    """The painter's canvas: a headless browser of the server's own, in a thread of its own
    (Playwright's synchronous API is used from the thread that started it). Started on the
    first picture, kept while the server runs, and closed with it. Its one page is
    `client/painter.html`, opened from the game's files, never from the game's server; it is
    handed each request's data and gives back the picture as a PNG."""

    def __init__(self, client_dir: Path = CLIENT_DIR, start_wait_s: float = START_WAIT_S) -> None:
        self.client_dir = Path(client_dir)
        self.start_wait_s = float(start_wait_s)
        self._jobs: queue.Queue[tuple[dict[str, Any], Future[Any]] | None] = queue.Queue()
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._ready = threading.Event()
        self._why_not = ""  # why no browser draws: none could be started, or it stopped
        self._chart_key = ""  # the chart the page holds
        self._gl_asked = False  # whether the new view has been asked for a picture of this browser
        self._late: Future[Any] | None = None  # a picture its asker gave up on, still being drawn
        self._late_asked = 0.0  # when it was asked, by the monotonic clock
        self._late_said = False  # that its browser has stopped, on the server's window
        self._renewed = False  # its page crashed, and a new one is open (`renewed`)
        self.which = ""  # the browser started, in words
        self.chart_s = 0.0  # how long the page took to take the last chart, for a measure
        # the browser's or the page's own words for the last failure, for the owner and a
        # developer, never handed to a model (the lead's nudge 258)
        self.last_error = ""
        self.refused: list[str] = []  # the requests the page made and was refused, for a test

    def wants_chart(self, key: str) -> bool:
        return bool(key) and key != self._chart_key

    def renewed(self) -> bool:
        """Whether the last picture was lost to a crash of the page and a new page is open, asked
        once: the picture may be asked for again. A page that had crashed drew nothing more, and
        every model went without a picture to the end of the game."""
        said, self._renewed = self._renewed, False
        return said

    def held(self) -> str:
        """Why no picture can be drawn just now, "" where one can: the page is still held by a
        picture its asker gave up on, a while (`BUSY_WORDS`) or past `HELD_S` (`STOPPED_WORDS`)."""
        if self._late is None or self._late.done():
            return ""
        if time.monotonic() - self._late_asked < HELD_S:
            return BUSY_WORDS
        if not self._late_said:
            self._late_said = True
            print(f"{STOPPED_WORDS}.", file=sys.stderr, flush=True)
        return STOPPED_WORDS

    def draw(self, request: dict[str, Any], wait_s: float) -> dict[str, Any] | str:
        from freesail.agents.pictures import UNDRAWN_WORDS

        with self._lock:
            if self._thread is None:
                self._thread = threading.Thread(
                    target=self._run, name="freesail-painter", daemon=True
                )
                self._thread.start()
        if not self._ready.wait(self.start_wait_s):
            return f"The painter's browser did not start within {self.start_wait_s:g} seconds"
        if self._why_not:
            return self._why_not
        why = self.held()
        if why:
            # refused at once: behind a page that never answers each would wait its full time,
            # holding the World's lock (the lead's nudge 258, item 3)
            return why
        if request.get("chart") is not None:
            # the game's chart goes to the page once, with its first chart: waited for as
            # the browser's start is (its 3.9 MB took seconds on a loaded machine)
            wait_s = max(wait_s, self.start_wait_s)
        if request.get("gl") and not self._gl_asked:
            # and so is the view's own start, once, with its first picture: a browser that draws by
            # software builds each of the view's programs as it first draws by it, which is most of
            # that picture's time (on a loaded machine ten seconds were not enough; package 135)
            self._gl_asked = True
            wait_s = max(wait_s, self.start_wait_s)
        done: Future[Any] = Future()
        asked = time.monotonic()
        # by the clock the page reads as well
        request = request | {"tell_by": int(1000 * (time.time() + TELL_SHARE * wait_s))}
        self._jobs.put((request, done, wait_s))
        try:
            return dict(done.result(timeout=wait_s))
        except FutureTimeout:
            # the page's own bound did not answer either: the browser's thread is held, by a
            # picture drawn in one piece on a slow machine or by a page that has stopped. This
            # picture is lost; those after it wait for nothing until the thread is let go
            done.cancel()
            self._late, self._late_asked, self._late_said = done, asked, False
            self.last_error = f"no answer from the page in {wait_s:g} s"
            return LATE_WORDS.format(wait=wait_s)
        except CancelledError:
            return "The painter stopped before it drew it"
        except Exception as e:  # noqa: BLE001 - kept for the owner, not handed to a model
            first = str(e).strip().splitlines()[0] if str(e).strip() else type(e).__name__
            self.last_error = first[:500]
            return UNDRAWN_WORDS

    def close(self) -> None:
        with self._lock:
            thread = self._thread
        if thread is not None and thread.is_alive():
            self._jobs.put(None)
            thread.join(timeout=10)

    # -- the browser's own thread ----------------------------------------------------------

    def _launch(self, pw: Any) -> tuple[Any, str]:
        """The first browser that starts, and its name in words; (None, why) for none."""
        tried: list[str] = []
        for named in _named_browsers():
            try:
                return pw.chromium.launch(headless=True, executable_path=named), named
            except Exception:  # noqa: BLE001 - the next is tried
                tried.append(named)
        for channel, words in CHANNELS:
            try:
                if channel:
                    return pw.chromium.launch(headless=True, channel=channel), words
                return pw.chromium.launch(headless=True), words
            except Exception:  # noqa: BLE001 - the next is tried
                tried.append(words)
        return None, ", ".join(tried)

    def _run(self) -> None:
        pw = browser = None
        try:
            try:
                from playwright.sync_api import sync_playwright
            except ImportError:
                self._why_not = (
                    "No browser can be started to draw it: Playwright is not installed "
                    "(FreeSail's agents extra brings it)"
                )
                return
            pw = sync_playwright().start()
            browser, which = self._launch(pw)
            if browser is None:
                self._why_not = f"No browser could be started to draw it (tried {which})"
                self._stop(None, pw)
                return
            page = self._open(browser)
            self.which = which
        except Exception as e:  # noqa: BLE001 - said once, for every picture after
            self.last_error = str(e)[:500]
            self._why_not = "The painter's browser could not be started"
            self._stop(browser, pw)
            return
        finally:
            self._ready.set()
        try:
            self._serve(browser, page)
        finally:
            self._why_not = self._why_not or "The painter's browser has stopped"
            self._stop(browser, pw)

    def _open(self, browser: Any) -> Any:
        """The painter's page, opened and ready."""
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        # nothing but the page's own files (the lead's nudge 258, hardening)
        page.route("**/*", self._gate)
        page.goto((self.client_dir / PAGE).as_uri())
        page.wait_for_function(
            "window.FreeSailPainter && window.FreeSailPainter.ready",
            timeout=self.start_wait_s * 1000.0,
        )
        return page

    @staticmethod
    def _ask(page: Any, script: str, what: list[Any]) -> Any:
        return page.evaluate(script, what)

    def _gate(self, route: Any) -> None:
        """Every request of the painter's page refused but its own files (nudge 258)."""
        url = str(getattr(route.request, "url", "") or "")
        if page_file_asked(url, self.client_dir):
            route.continue_()
            return
        self.refused.append(url[:200])
        route.abort()

    def _serve(self, browser: Any, page: Any) -> None:
        crashed: list[Any] = []
        page.on("crash", lambda p: crashed.append(p))
        while True:
            job = self._jobs.get()
            if job is None:
                return
            request, done, wait_s = job
            if not done.set_running_or_notify_cancel():
                continue  # its tool stopped waiting
            # the page's own bound, inside the tool's wait (`PAGE_BOUND`)
            ms = max(1.0, wait_s * PAGE_BOUND * 1000.0)
            try:
                chart = request.pop("chart", None)
                if chart is not None:
                    t0 = time.perf_counter()
                    # as one string the page parses: Playwright's own passing of a value
                    # took seconds over the chart's many points
                    self._ask(page, CHART_JS, [json.dumps(chart), ms])
                    self.chart_s = time.perf_counter() - t0
                    self._chart_key = str(request.get("chart_key") or "")
                done.set_result(self._ask(page, PAINT_JS, [json.dumps(request), ms]))
            except Exception as e:  # noqa: BLE001 - the tool's words say why
                if not crashed and "crashed" not in str(e):
                    done.set_exception(e)
                    continue
                # the page is gone, and draws nothing more: another, in the same browser, before
                # the picture's asker is told, who may ask again (`renewed`)
                try:
                    page = self._open(browser)
                except Exception:  # noqa: BLE001 - the browser went with it: stopped, and said
                    done.set_exception(e)
                    return
                crashed.clear()
                page.on("crash", lambda p: crashed.append(p))
                self._chart_key, self._gl_asked, self._renewed = "", False, True
                done.set_exception(e)

    @staticmethod
    def _stop(browser: Any, pw: Any) -> None:
        for close in (getattr(browser, "close", None), getattr(pw, "stop", None)):
            if close is not None:
                try:
                    close()
                except Exception:  # noqa: BLE001 - stopping, nothing to tell
                    pass
