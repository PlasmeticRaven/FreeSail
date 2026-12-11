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
import os
import queue
import secrets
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
# Every later picture waits `pictures.PAINT_WAIT_S`.
START_WAIT_S = 30.0

# The browsers tried, in order (the seats' plan, item 3): Playwright's own Chromium, else the
# machine's Chrome, else its Edge (on every Windows). A browser named to the painter is tried
# before them (`_named_browsers`), as the tools' and the tests' probes read it.
CHANNELS: tuple[tuple[str, str], ...] = (
    ("", "Playwright's Chromium"),
    ("chrome", "the machine's Chrome"),
    ("msedge", "the machine's Edge"),
)


class Painter:
    """The server's painter (`pictures.SeatPainter`): a picture drawn from the asking seat's own
    hull by its canvas, and kept under the seat."""

    def __init__(self, canvas: Any = None, wait_s: float | None = None) -> None:
        from freesail.agents import pictures

        self.canvas = canvas if canvas is not None else Chromium()
        self.wait_s = pictures.PAINT_WAIT_S if wait_s is None else float(wait_s)
        self._lock = threading.Lock()
        self._kept: OrderedDict[str, Any] = OrderedDict()
        # what the page says it drew, by the picture's id (the hull, the centre, the marks)
        self._records: OrderedDict[str, dict[str, Any]] = OrderedDict()
        # each World's chart key: the canvas is sent a game's chart once
        self._charts: weakref.WeakKeyDictionary[Any, str] = weakref.WeakKeyDictionary()

    def _chart_key(self, world: Any) -> str:
        with self._lock:
            key = self._charts.get(world)
            if key is None:
                key = self._charts[world] = secrets.token_hex(6)
            return key

    def paint_for(
        self, world: Any, seat: Any, view: str, facing: str, stamp: str, span: str = ""
    ) -> Any:
        """The seat's own picture of `view`, or the words why there is none. Called in the
        tool's thread with the World's lock held: her data are read here, and the canvas only
        draws them."""
        from freesail.agents import pictures as P
        from freesail.api import queries
        from freesail.ui.server import ship_drawing

        deg, said = P.facing_of(facing) if view == P.SHIP else (None, "")
        span = span if view == P.CHART else ""
        hull = seat.hull if seat.hull is not None else world.own
        with world.as_hull(hull):
            snap = queries.snapshot(world)
            drawing = ship_drawing(world) if view == P.SHIP else None
        if view == P.SHIP:
            if drawing is None:
                return "She has no drawing to show (a ship with no ship file)"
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
            "chart_key": "",
        }
        if view == P.CHART and snap.get("reckoning"):
            key = self._chart_key(world)
            request["chart_key"] = key
            if self.canvas.wants_chart(key):
                request["chart"] = queries.chart_block(world)
        made = self.canvas.draw(request, self.wait_s)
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
        )
        with self._lock:
            self._kept[pid] = pic
            self._records[pid] = dict(made.get("record") or {})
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
        self.which = ""  # the browser started, in words
        self.chart_s = 0.0  # how long the page took to take the last chart, for a measure

    def wants_chart(self, key: str) -> bool:
        return bool(key) and key != self._chart_key

    def draw(self, request: dict[str, Any], wait_s: float) -> dict[str, Any] | str:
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
        if request.get("chart") is not None:
            # the game's chart goes to the page once, with its first chart: waited for as
            # the browser's start is (its 3.9 MB took seconds on a loaded machine)
            wait_s = max(wait_s, self.start_wait_s)
        done: Future[Any] = Future()
        self._jobs.put((request, done))
        try:
            return dict(done.result(timeout=wait_s))
        except FutureTimeout:
            done.cancel()
            return f"The painter did not draw it within {wait_s:g} seconds"
        except CancelledError:
            return "The painter stopped before it drew it"
        except Exception as e:  # noqa: BLE001 - the page's own words, for the tool's
            first = str(e).strip().splitlines()[0] if str(e).strip() else type(e).__name__
            return f"The painter could not draw it ({first[:200]})"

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
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.goto((self.client_dir / PAGE).as_uri())
            page.wait_for_function(
                "window.FreeSailPainter && window.FreeSailPainter.ready",
                timeout=self.start_wait_s * 1000.0,
            )
            self.which = which
        except Exception as e:  # noqa: BLE001 - said once, for every picture after
            self._why_not = f"The painter's browser could not be started ({str(e)[:200]})"
            self._stop(browser, pw)
            return
        finally:
            self._ready.set()
        try:
            self._serve(page)
        finally:
            self._why_not = self._why_not or "The painter's browser has stopped"
            self._stop(browser, pw)

    def _serve(self, page: Any) -> None:
        while True:
            job = self._jobs.get()
            if job is None:
                return
            request, done = job
            if not done.set_running_or_notify_cancel():
                continue  # its tool stopped waiting
            try:
                chart = request.pop("chart", None)
                if chart is not None:
                    t0 = time.perf_counter()
                    # as one string the page parses: Playwright's own passing of a value
                    # took seconds over the chart's many points
                    page.evaluate(
                        "t => window.FreeSailPainter.setChart(JSON.parse(t))", json.dumps(chart)
                    )
                    self.chart_s = time.perf_counter() - t0
                    self._chart_key = str(request.get("chart_key") or "")
                done.set_result(
                    page.evaluate(
                        "t => window.FreeSailPainter.paint(JSON.parse(t))", json.dumps(request)
                    )
                )
            except Exception as e:  # noqa: BLE001 - the tool's words say why
                done.set_exception(e)

    @staticmethod
    def _stop(browser: Any, pw: Any) -> None:
        for close in (getattr(browser, "close", None), getattr(pw, "stop", None)):
            if close is not None:
                try:
                    close()
                except Exception:  # noqa: BLE001 - stopping, nothing to tell
                    pass
