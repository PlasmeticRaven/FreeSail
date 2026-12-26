"""The pictures through the doors, with a real browser (package 45, Part A item 1; the
owner's wardroom run of gate m6a, item 11: "ship view and chart reported nonfunctional,
showing a white image", and the model captain's "returned only its catalogue line to me and
no picture at all").

The game's own server is started on a local port, and its own painter draws in the Chromium
that Playwright finds (the pre-installed browser; no download is ever made here). No page of
the game is opened (package 135, step 2: the pictures were the open page's before, which
painted the hull it followed; the server's painter draws each station's own ship, and the
socket carries no request for a picture). A station is seated twice: through the API door
against the fake Messages API server (`tests/messages_api.py`), and through the MCP bridge's
own in-process client. Each asks `chart` and `ship_view`, and the test proves **at the far
end** (the request body the fake API received; the MCP result's content) that an image block
arrived whose PNG decodes to the size the tool said and is not blank: the pixels' standard
deviation above a floor and dark strokes present (the coast's ink, the hull and the spars).
The first turn; the next, when the model journals what it saw and the pictures are still
sent (package 45c: a picture goes back by the model's hand only); and the one after it
shelves them with a note, whose stub must keep the note and the time the picture was open.

Skipped cleanly where Playwright, its browser or Pillow (which decodes the PNG) is missing.
"""

from __future__ import annotations

import base64
import io
import json
import os
import socket
import threading
import time
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")
pytest.importorskip("anthropic")
sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
PIL_Image = pytest.importorskip("PIL.Image", reason="Pillow decodes the pictures")

import numpy as np  # noqa: E402
from messages_api import MODEL, MessagesServer, fake_store  # noqa: E402
from own_page import close_served  # noqa: E402

from freesail.agents import api, consent  # noqa: E402
from freesail.agents import mcp_server as M  # noqa: E402
from freesail.agents import pictures as P  # noqa: E402
from freesail.agents.remote import GameClient  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from freesail.world.scenarios import begin, load_scenario, make_scenario_world  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KEY = "a-test-key-of-no-account-0123456789"
MCP_IDENTITY = "made-up-chat-model, as the client lists it"

# A picture is blank when its pixels hardly vary and nothing dark is drawn on it: the
# chart's coast and names are ink on paper, the ship's hull and spars dark on the sky and
# the sea (judgement: a flat white or sky-blue frame has a standard deviation under two).
# The floor was 8.0 until 2026-11-06, which is the drawn chart's own figure on the cloud
# containers (measured 7.9 to 8.03 on one machine and one tree, alone and under four
# workers: the tuning notes name four such readings since October), so the test read the
# machine's noise and not the picture; 4.0 is twice a blank frame's and half the chart's
# (the lead, at the merge of package 75's lee-port step).
BLANK_STD = 4.0
DARK_LEVEL = 110
DARK_FRACTION = 0.001

# The door's wait for its station's stand-by: a tripwire against a hang, not a measure of
# speed (carried fault 139, the lead's nudges 267 and 268). It was thirty seconds, and on busy
# machines the door did not get there in time. With the painter started before it (`painter`),
# it took 16.8 to 27.1 s on four workers beside three other runs, a load of 17 to 18 on four
# cores; at the same load the trunk's took 29.6 s and more, and failed twice in three. The
# painter's first picture took up to 16.0 s. The time is the door's turns and the game's
# samples between them (docs/dev/TuningNotes.md, carried fault 139).
DOOR_WAIT_S = 120.0


# ---------------------------------------------------------------------------
# The game on a port, and the page in the browser
# ---------------------------------------------------------------------------


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


EASEL_WAIT_S = 60.0  # this file's game alone: see `LiveGame.__init__`


class LiveGame:
    """The browser game served by uvicorn in a thread of this process, on a free port, the
    frigate in pilot water off Falmouth (the chart drawn, the coast in view). Every message
    the server sends a page is kept (`sent`), though no page is open."""

    def __init__(self, tmp_path: Path, scenario: str = "data/scenarios/lesson-falmouth.yaml"):
        import uvicorn

        sf = load_scenario(str(ROOT / scenario))
        self.world = make_scenario_world(sf)
        begin(self.world, sf)
        self.world.run(600)
        self.driver = Driver(self.world, compression=60.0)
        self.sent: list[dict[str, Any]] = []
        self.driver.add_listener(lambda m: self.sent.append(dict(m)))
        self.records = tmp_path / "consent"
        self.saves = tmp_path / "saves"
        self.app = create_app(
            self.driver,
            game="FreeSail's browser game (the pictures' test)",
            consent_records=self.records,
            saves_dir=self.saves,
        )
        # Package 128, step 3: the game gives an open page five real seconds to draw and
        # post a picture (`pictures.PAINT_WAIT_S`: "a page that is open but not drawing, a
        # tab in the background"), and says so in words in the picture's place. A headless
        # page beside four busy workers did not always draw in five, and both tests of this
        # file then failed on "one image" (the tartane's gate and the ships' engine's run,
        # under load; passing alone). These tests are of the pictures, not of the five
        # seconds: this game's easel waits a minute, so that a page that draws is waited
        # for, and a page that never does still fails each test, by the easel's own words.
        easel = P.painter_of(self.world)
        assert easel is not None and easel.wait_s == P.PAINT_WAIT_S
        easel.wait_s = EASEL_WAIT_S
        self.port = _free_port()
        self.url = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(self.app, host="127.0.0.1", port=self.port, log_level="warning")
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, daemon=True)
        self.thread.start()
        deadline = time.monotonic() + 20
        while not self.server.started:
            if time.monotonic() > deadline or not self.thread.is_alive():
                raise AssertionError("the game's server did not start")
            time.sleep(0.05)
        self.driver.go()  # the clock runs, so a station is sampled between its turns

    def close(self) -> None:
        close_served(self.server, self.thread)

    @property
    def harness(self) -> Any:
        return self.world.agents.get("watcher")

    def wait_for(self, test: Any, seconds: float = DOOR_WAIT_S) -> None:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            with self.driver.lock:
                if test():
                    return
            time.sleep(0.05)
        raise AssertionError("the door did not get there in time")


def test_a_served_game_is_stopped_only_once_its_pages_are_gone(tmp_path, monkeypatch):
    """A page closed and the game's server stopped the next moment, as every test of a page ends
    (`own_page.close_served`; nudge 427): nothing is raised in the server's thread, and the thread
    ends. The page goes as a browser's does, its close sent and the line left for the server to
    put down, and the server is a third of a second about it, as on a loaded machine: asked to
    stop between the two, uvicorn raises InvalidState there."""
    from websockets.sync.client import connect

    from freesail.ui.guard import MARK_QUERY

    raised: list[Any] = []
    monkeypatch.setattr(threading, "excepthook", lambda args: raised.append(args.exc_value))
    game = LiveGame(tmp_path)
    try:
        game.driver.hold()

        class Slow:
            """The socket's line, put down a third of a second after it is asked."""

            def __init__(self, line: Any, loop: Any):
                self.line, self.loop = line, loop

            def __getattr__(self, name: str) -> Any:
                return getattr(self.line, name)

            def close(self) -> None:
                self.loop.call_later(0.3, self.line.close)

        served_by = game.server.config.ws_protocol_class
        made = served_by.connection_made

        def connection_made(self: Any, line: Any) -> None:
            made(self, Slow(line, self.loop))

        monkeypatch.setattr(served_by, "connection_made", connection_made)
        address = game.url.replace("http", "ws", 1)
        mark = game.app.state.guard.token
        where = f"{address}/ws?{MARK_QUERY}={mark}"
        with connect(where, origin=game.url, max_size=None) as page:
            assert json.loads(page.recv(timeout=30))["type"] == "hello"
            with page.protocol_mutex:
                page.protocol.send_close(1001)
                page.socket.sendall(b"".join(page.protocol.data_to_send()))
            end = time.monotonic() + 10
            while page.protocol.close_rcvd is None:  # answered, and the line not yet down
                assert time.monotonic() < end, "the page's close was not answered"
                time.sleep(0.01)
            game.close()
    finally:
        game.close()
    assert raised == [] and not game.thread.is_alive()


@pytest.fixture(scope="module")
def game(tmp_path_factory):
    g = LiveGame(tmp_path_factory.mktemp("pictures"))
    try:
        yield g
    finally:
        g.close()


def chromium_path() -> str | None:
    """The browser to launch: `FREESAIL_CHROMIUM`, else the `chromium` link under
    `PLAYWRIGHT_BROWSERS_PATH` (the pre-installed browser), else Playwright's own default
    (None). Nothing is ever downloaded here."""
    named = os.environ.get("FREESAIL_CHROMIUM")
    if named and Path(named).exists():
        return named
    folder = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if folder and (Path(folder) / "chromium").exists():
        return str(Path(folder) / "chromium")
    return None


@pytest.fixture(scope="module")
def painter(game):
    """The server's own painter (package 135, step 2), where its browser can be started here:
    Playwright's Chromium as the painter finds it (`chromium_path` first), else skipped. No
    page of the game is opened."""
    from freesail.ui.painter import Chromium

    painter = game.app.state.painter
    assert isinstance(painter.canvas, Chromium)
    try:
        pw = sync_api.sync_playwright().start()
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"Playwright could not start: {e}")
    try:
        browser, which = painter.canvas._launch(pw)
        if browser is None:
            pytest.skip(f"no browser for the painter here (tried {which})")
        browser.close()
    finally:
        pw.stop()
    # Started, with its first pictures drawn, before any test's timed wait (carried fault
    # 139, the lead's nudge 267): the painter starts its browser on its first picture, and
    # that picture sends the page the game's chart. Both were inside the door's wait, and on
    # four workers of a busy machine the door did not get there in time. The browser and the
    # chart are the painter's own test's (`test_painter.py`); here they come first.
    from freesail import units
    from freesail.agents.pictures import CHART, SHIP, Seat

    w = game.world
    with game.driver.lock:
        seat = Seat(w.own, w.own.id, "watcher")
        stamp = units.time_stamp(w.clock.ship_time)
        first = [painter.paint_for(w, seat, view, "90", stamp) for view in (CHART, SHIP)]
    for pic, what in zip(first, ("the first chart", "the first ship's view"), strict=True):
        assert not isinstance(pic, str), f"{what}: {pic}"
        must_be_a_picture(pic.data, pic.width, pic.height, what)
    return painter


@pytest.fixture
def watcher_free(game):
    """The watcher's station stood down after each test, passed or failed (carried fault 139):
    the module's game is shared, and a door that failed before its own stand-down left the
    station held, so the next test was refused it ("No station is offered in this session").
    A test hands its door's thread here, joined after the stand-down."""
    doors: list[threading.Thread] = []
    yield doors
    with game.driver.lock:
        if game.harness is not None and not game.harness.agent.released:
            game.world.submit("stand down the watcher")
    for t in doors:
        t.join(timeout=30)
        assert not t.is_alive(), "a door did not end when its station was stood down"
    with game.driver.lock:
        assert game.harness is None or game.harness.agent.released, "the watcher is held"


def drawn_for_the_station(game: LiveGame, painter: Any) -> None:
    """Each picture the station was shown was drawn from her own ship, with no pencil, and the
    socket to the pages carried no request for one (package 135, step 2)."""
    note = [n for e in game.harness.transcript for n in e.get("shown", [])]
    assert note
    for n in note:
        record = painter.record(n["id"])
        assert record is not None and record["hull"] == game.world.own.id, record
        assert record["name"] == game.world.ship.name and record["marks"] == 0, record
        assert painter.get(n["id"]).station == "watcher"
    assert not [m for m in game.sent if m.get("type") == "picture"]


# ---------------------------------------------------------------------------
# What a picture must be
# ---------------------------------------------------------------------------


def decode(data: bytes) -> tuple[int, int, np.ndarray]:
    """A PNG's size and its pixels as RGB, decoded by Pillow (not by the page)."""
    img = PIL_Image.open(io.BytesIO(data))
    img.load()
    assert img.format == "PNG", img.format
    rgb = np.asarray(img.convert("RGBA"), dtype=np.float64)
    # over white, as a client shows a transparent picture: a canvas nothing was drawn on
    # is transparent black, which "shows" white, the owner's "white image"
    alpha = rgb[..., 3:4] / 255.0
    flat = rgb[..., :3] * alpha + 255.0 * (1.0 - alpha)
    return img.width, img.height, flat


def must_be_a_picture(data: bytes, width: int, height: int, what: str) -> dict[str, float]:
    keep = os.environ.get("FREESAIL_KEEP_PICTURES")
    if keep:
        Path(keep).mkdir(parents=True, exist_ok=True)
        (Path(keep) / f"{what.replace(' ', '-').replace(chr(39), '')}.png").write_bytes(data)
    w, h, px = decode(data)
    assert (w, h) == (width, height), f"{what}: {w} by {h}, the tool said {width} by {height}"
    lum = px.mean(axis=2)
    std = float(lum.std())
    dark = float((lum < DARK_LEVEL).mean())
    assert std > BLANK_STD, f"{what} is blank (std {std:.1f})"
    assert dark > DARK_FRACTION, f"{what} has no dark strokes ({dark:.4%} dark)"
    return {"std": std, "dark": dark}


def image_blocks(content: Any) -> list[dict[str, Any]]:
    if not isinstance(content, list):
        return []
    return [b for b in content if isinstance(b, dict) and b.get("type") == "image"]


def text_of(content: Any) -> str:
    if isinstance(content, str):
        return content
    return " ".join(b.get("text", "") for b in content if isinstance(b, dict))


# ---------------------------------------------------------------------------
# The API door: the first turn, and the next after a shelving
# ---------------------------------------------------------------------------


def _text(t: str) -> dict:
    return {"type": "text", "text": t}


def _call(name: str, **args: Any) -> dict:
    return {"type": "tool_use", "name": name, "input": args}


def test_the_api_door_shows_the_model_the_chart_and_the_ships_view_and_the_stub_says_what_it_saw(
    monkeypatch, tmp_path, game: LiveGame, painter, watcher_free
):
    """The first turn asks `chart` and `ship_view`: the next request carries two image
    blocks, each a PNG of the size the tool said, not blank. The model journals what it
    saw, and the request after that still carries both pictures (package 45c: none goes back
    by itself; the owner's notes 2, 4 and 16 of gate m6a-2). The model then shelves them
    with a note, and the request after that carries their stubs in the pictures' place: a
    stub says plainly what the picture was, that it was shown, the time it was open and the
    model's note, so a model reading its own history does not conclude it never saw one
    (the owner's reading of his transcript, 2026-10-11)."""
    fake_store(monkeypatch)
    replies = [
        {"content": [_call("answer", text="Yes, I am willing.")]},
        {
            "content": [
                _text("Let me see the chart and the ship."),
                _call("chart"),
                _call("ship_view", facing="leeward"),
            ]
        },
        {"content": [_call("journal", note="The chart and the ship: the Manacles astern.")]},
        {
            "content": [
                _text("The Manacles on the quarter."),
                _call("shelve", book="all", note="the Manacles on the quarter, her sails full"),
            ]
        },
        {"content": [_text("Looking back over what I was shown.")]},
        {"content": [_call("stand_by", until="a glass")]},
    ]
    got: dict[str, Any] = {"out": io.StringIO()}
    # Package 128, step 3 (line 7): the two tests of this file share one live game, and a
    # station taken again keeps its record of what it was shown. This test read "the chart
    # this model was shown" as the first chart in that whole record; run after the bridge's
    # test it found the bridge's chart, drawn a minute of the game's clock earlier, and
    # failed three tries in four ("put back at ... (08:12)" where it looked for 08:11). What
    # this door's model was shown is what the record gained after this door sat down.
    with game.driver.lock:
        shown_before = len(game.harness.transcript) if game.harness is not None else 0
    with MessagesServer(KEY, replies) as srv:

        def run() -> None:
            got["code"] = api.main(
                [
                    "--game",
                    game.url,
                    "--model",
                    MODEL,
                    "--base-url",
                    srv.url,
                    "--session",
                    "test",
                ],
                inp=io.StringIO("\n"),
                out=got["out"],
                poll_wait=0.5,
                environ={"FREESAIL_API_KEY": KEY},
            )

        t = threading.Thread(target=run, daemon=True)
        t.start()
        watcher_free.append(t)
        try:
            game.wait_for(lambda: game.harness is not None and game.harness.agent.standing_by)
        except AssertionError as e:
            raise AssertionError(f"{e}; the door said: {got['out'].getvalue()[-1500:]}") from None
        with game.driver.lock:
            game.world.submit("stand down the watcher")
        t.join(timeout=30)
        assert not t.is_alive(), got["out"].getvalue()
        bodies = srv.bodies()
    out = got["out"].getvalue()
    assert consent.check(MODEL, game.records) is not None
    # the request after the first turn: the two pictures as images, each decoding to the
    # size the tool said and not blank
    shown = bodies[2]["messages"][-1]["content"]
    results = [b for b in shown if b.get("type") == "tool_result"]
    assert len(results) == 2, json.dumps(shown)[:400]
    measured = {}
    for res, what in zip(results, ("the chart", "the ship's view"), strict=True):
        images = image_blocks(res["content"])
        assert len(images) == 1, f"{what}: {text_of(res['content'])[:300]}"
        assert images[0]["source"]["media_type"] == "image/png"
        words = text_of(res["content"])
        note = [n for e in game.harness.transcript[shown_before:] for n in e.get("shown", [])]
        assert sorted(n["view"] == "chart" for n in note) == [False, True], note  # this door's two
        pic = next(n for n in note if (n["view"] == "chart") == (what == "the chart"))
        data = base64.standard_b64decode(images[0]["source"]["data"])
        measured[what] = must_be_a_picture(data, pic["width"], pic["height"], what)
        assert f"{pic['width']} by {pic['height']} pixels" in words
    print("the pictures through the API door:", measured)
    drawn_for_the_station(game, painter)
    # the journal's turn: both pictures are still in the conversation (none went back by
    # itself)
    kept = [
        b
        for m in bodies[3]["messages"]
        if m["role"] == "user" and isinstance(m["content"], list)
        for b in m["content"]
        if b.get("type") == "tool_result" and image_blocks(b["content"])
    ]
    assert len(kept) == 2, json.dumps(bodies[3]["messages"])[-800:]
    # after the shelving, the next request holds each picture's stub in its place, no
    # image, and the stub says what it was, that it was shown, the time it was open and
    # the model's note
    after = bodies[4]["messages"]
    stubs = [
        b
        for m in after
        if m["role"] == "user" and isinstance(m["content"], list)
        for b in m["content"]
        if b.get("type") == "tool_result" and "chart" in text_of(b["content"]).lower()
    ]
    assert stubs, json.dumps(after)[-800:]
    assert not image_blocks(stubs[0]["content"])
    stub = text_of(stubs[0]["content"])
    assert "shown to you" in stub and "put back" in stub, stub
    drawn = next(n for n in note if n["view"] == "chart")["stamp"]
    assert drawn in stub and "seen: the Manacles on the quarter, her sails full" in stub
    ship_stubs = [
        b
        for m in after
        if m["role"] == "user" and isinstance(m["content"], list)
        for b in m["content"]
        if b.get("type") == "tool_result" and "ship" in text_of(b["content"]).lower()
    ]
    assert ship_stubs and "shown to you" in text_of(ship_stubs[0]["content"])
    # the brief tells the station what a picture put back is, and to journal it first
    brief = bodies[1]["system"][0]["text"].lower()
    assert "never goes back by itself" in brief and "write in your journal" in brief
    assert KEY not in out


# ---------------------------------------------------------------------------
# The MCP bridge: the same two pictures as image content
# ---------------------------------------------------------------------------


def test_the_mcp_bridge_returns_the_chart_and_the_ships_view_as_images_that_are_not_blank(
    tmp_path, game: LiveGame, painter, watcher_free
):
    anyio = pytest.importorskip("anyio")
    pytest.importorskip("mcp")
    from mcp import Client
    from mcp_types import Implementation

    rec = consent.Record(MCP_IDENTITY, "a test runtime", "2026-09-26", consent.YES, answer="Yes.")
    rec.write(game.records)
    bridge = M.Bridge(GameClient(game.url), MCP_IDENTITY, wait=5.0, tell_owner=lambda w: None)
    server = M.build_server(bridge)
    out: dict[str, Any] = {}

    async def script(client: Any) -> None:
        # (the first result, the brief with the situation and the first sample, is
        # longer than one result may be and comes in parts: read to its last part, as a
        # model reads it, before the pictures are asked for; carried fault 262)
        from test_mcp_server import Whole

        c = Whole(client)
        await c.call_tool("readings", {})
        out["chart"] = await c.call_tool("chart", {})
        out["ship"] = await c.call_tool("ship_view", {"facing": "90"})
        out["second"] = await c.call_tool("chart", {})

    async def main() -> None:
        async with Client(
            server, mode="legacy", client_info=Implementation(name="t", version="0"), cache=None
        ) as client:
            await script(client)

    def run() -> None:
        try:
            anyio.run(main)
        except Exception as e:  # noqa: BLE001
            out["error"] = repr(e)

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(timeout=90)
    assert not t.is_alive() and "error" not in out, out.get("error")
    measured = {}
    for key, what in (
        ("chart", "the chart"),
        ("ship", "the ship's view"),
        ("second", "the chart again"),
    ):
        result = out[key]
        images = [c for c in result.content if c.type == "image"]
        words = "\n".join(c.text for c in result.content if getattr(c, "text", None))
        assert len(images) == 1 and images[0].mime_type == "image/png", words[:300]
        data = base64.standard_b64decode(images[0].data)
        w, h, _ = decode(data)
        assert f"{w} by {h} pixels" in words, words
        measured[what] = must_be_a_picture(data, w, h, what)
    print("the pictures through the MCP bridge:", measured)
    drawn_for_the_station(game, painter)
