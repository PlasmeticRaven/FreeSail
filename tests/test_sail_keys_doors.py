"""The sails' keys at every door a person or a model has (the lead's nudge 256, (a) and (b)).

Carried fault 127's rule (`freesail/api/sail_keys.py`): everything served names each vessel by
her key; her id, or a name the deck has not had, given back in an order is refused in the words
of any name nothing answers to, and her key is taken. `tests/test_sail_keys.py` holds nudge
253's six tests; here each door is shown on its own, with the frigate south of the Lizard and a
French cutter six cables off, raised and not made out by name (the Renard):

- **the page**: the socket's hello and every message the driver sends it, `/api/state`,
  `/api/log`, and `/api/order` (its answer and what the socket carries after it);
- **the console**: every line it prints, at `state`, at `log` and while the clock runs;
- **the desktop app's MCP**: the bridge through the MCP SDK's own client, every tool's result;
- **the API door**: against the fake Messages API, every request it sent the model;
- **the local runner**: against the fake llama-server, every request it sent the model.

At each the scan (every string served, held against every vessel's id and every name the deck
has not had) finds nothing; and her id and her name in an order are answered word for word, and
field for field where the door has fields, as a name nothing answers to is, and her key gives
chase. The model's own words are left out of a model's scan: its replies, and its orders echoed
in their answers, which the refusal's comparison reads.

And (b), **the picture tools**: the chart and the ship's view a model asks for are painted by the
server's own painter in Chromium, from the asking station's own hull (package 135, step 2);
every string its page drew on a canvas or wrote into the ship's view's drawing (the labels and
the annotations), and all it was handed to draw from, is held to the same scan, with the words
the tool returned beside each picture, and the cutter's label is among them.
"""

from __future__ import annotations

import io
import json
import socket
import threading
import time
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
httpx = pytest.importorskip("httpx")

from own_page import DoorClient, PageClient  # noqa: E402

from freesail.agents import consent  # noqa: E402
from freesail.api import sail_keys  # noqa: E402
from freesail.ui.console import Console  # noqa: E402
from freesail.ui.server import PICTURE_DEFAULT, Driver, create_app  # noqa: E402
from tests.test_sail_keys import SALT, _strings, _with_a_cutter, _word  # noqa: E402

GAME_WORDS = "FreeSail's browser game (freesail.ui.server on port 8000)"
UNKNOWN = "ship-99"  # a name nothing answers to


def _scene() -> tuple[Any, Any]:
    """The frigate with the cutter six cables off: raised by the lookout, her name not had."""
    w, v = _with_a_cutter(6.0)
    w.__dict__["sail_salt"] = SALT
    w.run(120)
    assert w.lookout.made_out(v.id) is not None and not sail_keys.name_known(w, v)
    return w, v


def _guesses(world: Any) -> list[tuple[str, str]]:
    """Every vessel's id, and every name the deck has not had."""
    out: list[tuple[str, str]] = []
    for v in world.vessels.vessels:
        if v is world.vessels.own:
            continue
        out.append(("id", str(v.id)))
        if v.name and not sail_keys.name_known(world, v):
            out.append(("name", str(v.name)))
    return out


def _leaks(world: Any, payload: Any) -> list[tuple[str, str, str, str]]:
    """Each string served that holds a vessel's id or a name the deck has not had."""
    words = [(kind, w, _word(w)) for kind, w in _guesses(world)]
    return [
        (path, kind, w, s[:160])
        for path, s in _strings(payload)
        for kind, w, rx in words
        if rx.search(s)
    ]


def _orders(world: Any, v: Any) -> list[str]:
    """A name nothing answers to, her id, her name, and her key (last: it gives chase)."""
    key = sail_keys.key_of(world, v.id)
    return [f"chase {UNKNOWN}", f"chase {v.id}", f"chase {v.name}", f"chase {key}"]


def _as_unknown(said: str, guess: str) -> str:
    """An answer to an order naming `guess`, with the guess put back as the unknown name."""
    norm = " ".join(guess.lower().replace("-", " ").split())
    unknown = " ".join(UNKNOWN.replace("-", " ").split())
    return said.replace(f"chase {guess}", f"chase {UNKNOWN}").replace(f"'{norm}'", f"'{unknown}'")


def _alike(v: Any, answers: dict[str, str], orders: list[str]) -> None:
    """Her id and her name answered word for word as the unknown name; her key gives chase."""
    unknown = answers[orders[0]]
    assert f"Nothing in sight answers to '{UNKNOWN.replace('-', ' ')}'" in unknown, unknown
    for guess, order in zip((v.id, v.name), orders[1:3], strict=True):
        assert _as_unknown(answers[order], guess) == unknown, (order, answers[order])
    assert "Gave chase" in answers[orders[3]], answers[orders[3]]


# ---------------------------------------------------------------------------
# The page and the console: a person's doors
# ---------------------------------------------------------------------------


def test_the_page_door_serves_keys_and_refuses_her_id_as_any_unknown_name(tmp_path):
    """The page: the socket's hello, `/api/state`, `/api/log`, a ship's drawing, the coast and
    every message the driver sends the page while the clock runs, scanned; then each order at
    `/api/order`: the id's and the name's answers, and the event the socket carries after each,
    are the unknown name's field for field (a snapshot following each), and the key gives chase."""
    w, v = _scene()
    d = Driver(w)
    d.hold()
    sent: list[dict[str, Any]] = []
    d.add_listener(sent.append)
    app = create_app(
        d, game=GAME_WORDS, consent_records=tmp_path / "consent", saves_dir=tmp_path / "saves"
    )
    page = PageClient(app)
    with page.websocket_connect("/ws") as ws:
        hello = ws.receive_json()
    assert hello["type"] == "hello"
    d.tick(60)
    served = {
        "hello": hello,
        "state": page.get("/api/state").json(),
        "log": page.get("/api/log").json(),
        "sent": list(sent),
    }
    # what the ship's view asks for besides (package 135, steps 6 and 7): her drawing by her
    # key, and the coast
    key = sail_keys.key_of(w, v.id)
    drawing, coast = page.get(f"/api/sail/{key}"), page.get("/api/coast")
    assert drawing.status_code == 200 and coast.status_code in (200, 404)
    served |= {"drawing": drawing.json(), "coast": coast.json()}
    assert _leaks(w, served) == []
    assert key in {i["id"] for i in served["state"]["strangers"]["items"]}
    assert key in {s["key"] for s in served["state"]["ships"]}  # the one key wherever served
    assert page.get(f"/api/sail/{v.id}").status_code == 404
    orders = _orders(w, v)
    answers: dict[str, str] = {}
    after: dict[str, list[dict[str, Any]]] = {}
    for order in orders:
        sent.clear()
        answers[order] = page.post("/api/order", json={"text": order}).json()["text"]
        after[order] = list(sent)
    _alike(v, answers, orders)
    unknown = after[orders[0]]
    assert [m["type"] for m in unknown] == ["event", "snapshot"]
    for guess, order in zip((v.id, v.name), orders[1:3], strict=True):
        assert [m["type"] for m in after[order]] == ["event", "snapshot"]
        told = json.loads(_as_unknown(json.dumps(after[order][0]), guess))
        assert told == unknown[0]
        assert after[order][1] == unknown[1]  # the same snapshot after it
    # the answers echo the asker's own words, compared above; what else was served is scanned
    assert _leaks(w, [after[o][1:] for o in orders]) == []


def test_the_console_door_prints_no_id_and_refuses_her_id_as_any_unknown_name():
    """The console: every line it prints while the clock runs, at `state` and at `log`,
    scanned; the id's and the name's refusal printed as the unknown name's line is, stamp and
    all; the key gives chase."""
    w, v = _scene()
    out = io.StringIO()
    console = Console(w, out=out)

    def said(line: str) -> str:
        n = len(out.getvalue())
        console.handle_line(line)
        return out.getvalue()[n:]

    printed = {q: said(q) for q in ("tick 120", "state", "log 400")}
    assert "Sail ho! A cutter" in printed["log 400"]
    assert _leaks(w, printed) == []
    orders = _orders(w, v)
    answers = {o: said(o) for o in orders}
    assert answers[orders[0]].startswith("  Forenoon watch")
    _alike(v, answers, orders)


# ---------------------------------------------------------------------------
# The models' doors: the MCP bridge, the API door, the local runner
# ---------------------------------------------------------------------------


def _yes(identity: str, records: Path) -> None:
    """A yes on record for the model, its drill passed: the captain's station is offered at
    once (`agents.consent`), and the station's first turn is its brief and the seating."""
    consent.Record(
        identity, "a test runtime", "2026-12-17", consent.YES, answer="Yes.", drill="passed"
    ).write(records)


class _Game:
    """The browser game on a test client, over the scene's world, with the painter's browser as
    a stand-in that draws each picture as a small PNG (as `tests/messages_api.py`'s game does)."""

    def __init__(self, tmp_path: Path, world: Any):
        self.world = world
        self.driver = Driver(world)
        self.driver.hold()
        self.records = tmp_path / "consent"
        self.app = create_app(
            self.driver,
            game=GAME_WORDS,
            consent_records=self.records,
            saves_dir=tmp_path / "saves",
        )
        self.http = DoorClient(self.app)
        self.asked: list[dict[str, Any]] = []

    def page(self) -> None:
        """The painter's browser as a stand-in (`messages_api.Canvas`): since package 135's
        step 2 the server's own painter draws each picture from the asking seat's own hull, and
        no page is asked. Each request it is handed is kept in `asked`: the view, and the
        snapshot and drawing the picture is drawn from, which are scanned with the rest."""
        from messages_api import Canvas

        canvas = Canvas(4, 3)
        self.app.state.painter.canvas = canvas
        self.asked = canvas.asked


def _messages_api_reads(bodies: list[dict[str, Any]]) -> tuple[list[Any], dict[str, str]]:
    """What the API door sent the model, the model's own words left out (its turns, and the
    answers to its orders, returned apart by the order's words); a picture's data left out."""
    calls: dict[str, tuple[str, dict[str, Any]]] = {}
    for body in bodies:
        for m in body.get("messages") or []:
            if m.get("role") == "assistant" and isinstance(m.get("content"), list):
                for b in m["content"]:
                    if b.get("type") == "tool_use":
                        calls[b["id"]] = (b["name"], dict(b.get("input") or {}))
    reads: list[Any] = []
    answers: dict[str, str] = {}
    for body in bodies:
        reads.append({"system": body.get("system"), "tools": body.get("tools")})
        for m in body.get("messages") or []:
            if m.get("role") == "assistant":
                continue
            content = m.get("content")
            if not isinstance(content, list):
                reads.append(content)
                continue
            for b in content:
                if b.get("type") != "tool_result":
                    reads.append(b)
                    continue
                name, args = calls.get(b.get("tool_use_id"), ("", {}))
                inner = b.get("content")
                blocks = inner if isinstance(inner, list) else [{"type": "text", "text": inner}]
                words = " ".join(x.get("text", "") for x in blocks if x.get("type") == "text")
                if name == "submit_order":
                    answers[str(args.get("text"))] = words
                else:
                    reads.append([x for x in blocks if x.get("type") != "image"])
    return reads, answers


def _chat_reads(bodies: list[dict[str, Any]]) -> tuple[list[Any], dict[str, str]]:
    """What the local runner sent the model (the chat completions' shape), as above."""
    reads: list[Any] = []
    answers: dict[str, str] = {}
    for body in bodies:
        reads.append(body.get("tools"))
        calls: dict[str, tuple[str, dict[str, Any]]] = {}
        for m in body.get("messages") or []:
            if m.get("role") == "assistant":
                for c in m.get("tool_calls") or []:
                    f = c.get("function") or {}
                    args = f.get("arguments")
                    args = json.loads(args) if isinstance(args, str) and args else (args or {})
                    calls[c.get("id")] = (f.get("name", ""), dict(args))
                continue
            if m.get("role") == "tool":
                name, args = calls.get(m.get("tool_call_id"), ("", {}))
                if name == "submit_order":
                    answers[str(args.get("text"))] = str(m.get("content"))
                    continue
            reads.append(m.get("content"))
    return reads, answers


def test_the_desktop_apps_mcp_door_serves_keys_and_refuses_her_id_as_any_unknown_name(
    tmp_path,
):
    """The MCP bridge (the desktop app's door), the captain's station: the brief and its sample,
    the readings, the log, the state, the chart's and the ship's view's words, scanned; her id
    and her name refused as the unknown name; her key gives chase."""
    pytest.importorskip("anyio")
    pytest.importorskip("mcp")
    from freesail.agents import mcp_server as M
    from freesail.agents.remote import GameClient
    from tests.test_mcp_server import WEIGHTS, session, text

    w, v = _scene()
    game = _Game(tmp_path, w)
    game.page()
    _yes(WEIGHTS, game.records)
    bridge = M.Bridge(
        GameClient("http://localhost:8000", "captain", http=game.http),
        WEIGHTS,
        wait=5.0,
        tell_owner=lambda words: None,
    )
    orders = _orders(w, v)

    async def script(c: Any) -> dict[str, Any]:
        got: dict[str, Any] = {"brief": text(await c.call_tool("readings", {}))}
        for name, args in (
            ("readings", {}),
            ("read_log", {"since_tick": 0, "severity": "routine"}),
            ("state", {}),
            ("chart", {"span": "harbour"}),
            ("ship_view", {"facing": "90"}),
        ):
            got[name] = text(await c.call_tool(name, args))
        got["answers"] = {o: text(await c.call_tool("submit_order", {"text": o})) for o in orders}
        got["opt_out"] = text(await c.call_tool("opt_out", {"reason": "the test is done"}))
        return got

    got = session(bridge, script)
    assert "== Sample at" in got["brief"]
    assert "4 by 3 pixels" in got["chart"] and "4 by 3 pixels" in got["ship_view"]
    assert [a["view"] for a in game.asked] == ["chart", "ship"]
    reads = {k: got[k] for k in ("brief", "readings", "read_log", "state", "chart", "ship_view")}
    assert "a cutter" in json.dumps(reads)  # she is in what was scanned
    assert _leaks(w, reads) == [] and _leaks(w, game.asked) == []
    _alike(v, got["answers"], orders)


def test_the_api_door_serves_keys_and_refuses_her_id_as_any_unknown_name(monkeypatch, tmp_path):
    """The API door (`freesail.agents.api`) against the fake Messages API, the captain's
    station: every request the door sent the model scanned (the brief, the samples, every tool's
    result, the chart's and the ship's view's words), the model's own words left out; her id and
    her name refused as the unknown name; her key gives chase."""
    pytest.importorskip("keyring")  # the door's SDK: `tests/test_api_door.py` skips without it
    from messages_api import MODEL, MessagesServer, fake_store, finished, run_door

    from tests.test_api_door import KEY, call

    fake_store(monkeypatch)
    w, v = _scene()
    game = _Game(tmp_path, w)
    game.page()
    _yes(MODEL, game.records)
    orders = _orders(w, v)
    usage = {"input_tokens": 100, "output_tokens": 10}
    replies = [
        {
            "content": [
                call("readings"),
                call("read_log", since_tick=0, severity="routine"),
                call("state"),
                call("chart", span="harbour"),
                call("ship_view", facing="90"),
            ],
            "usage": usage,
        },
        {"content": [call("submit_order", text=o) for o in orders], "usage": usage},
        {"content": [call("opt_out", reason="the test is done")], "usage": usage},
    ]
    argv = ["--model", MODEL, "--base-url", "", "--station", "captain", "--session", "test"]
    with MessagesServer(KEY, replies) as srv:
        argv[3] = srv.url
        got = run_door(game, argv, {"FREESAIL_API_KEY": KEY})
        finished(got)
        bodies = srv.bodies()
    reads, answers = _messages_api_reads(bodies)
    shown = json.dumps(reads)
    assert "The situation at the seating" in shown and "4 by 3 pixels" in shown
    assert "a cutter" in shown  # she is in what was scanned
    assert [a["view"] for a in game.asked] == ["chart", "ship"]
    assert _leaks(w, reads) == [] and _leaks(w, game.asked) == []
    _alike(v, answers, orders)


def test_the_local_runner_serves_keys_and_refuses_her_id_as_any_unknown_name(tmp_path):
    """The local runner (`freesail.agents.local`) against the fake llama-server, the captain's
    station: every request it sent the model scanned, the model's own words left out; her id
    and her name refused as the unknown name; her key gives chase."""
    from tests.test_local_runner import GGUF, finished, llama, message, run_runner

    w, v = _scene()
    game = _Game(tmp_path, w)
    _yes(GGUF, game.records)
    orders = _orders(w, v)
    server = llama(
        [
            message(
                "",
                ("readings", "{}"),
                ("read_log", json.dumps({"since_tick": 0, "severity": "routine"})),
                ("state", "{}"),
            ),
            message("", *[("submit_order", json.dumps({"text": o})) for o in orders]),
            message("", ("opt_out", json.dumps({"reason": "the test is done"}))),
        ]
    )
    got = run_runner(game, server, ["--session", "test", "--station", "captain"])
    finished(got)
    reads, answers = _chat_reads(server.bodies)
    shown = json.dumps(reads)
    assert "The situation at the seating" in shown and "a cutter" in shown
    assert _leaks(w, reads) == []
    _alike(v, answers, orders)


# ---------------------------------------------------------------------------
# (b) The picture tools: the labels and the annotations the painter's page draws
# ---------------------------------------------------------------------------

# Every string the page draws on a canvas, and every drawing of the ship's view it serialises
# for a picture, kept as the page makes them (before any script of the page runs).
DRAWN_SCRIPT = """
(function () {
  var drawn = { text: [], svg: [] };
  window.__drawn = drawn;
  var C = CanvasRenderingContext2D.prototype;
  ["fillText", "strokeText"].forEach(function (k) {
    var f = C[k];
    C[k] = function (t) { drawn.text.push(String(t)); return f.apply(this, arguments); };
  });
  var S = XMLSerializer.prototype.serializeToString;
  XMLSerializer.prototype.serializeToString = function () {
    var s = S.apply(this, arguments);
    drawn.svg.push(s);
    return s;
  };
})();
"""


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _watched_canvas() -> Any:
    """The server's painter's own browser (`freesail.ui.painter.Chromium`), its page given
    `DRAWN_SCRIPT` before any script of its own runs: every string it draws is read in the
    painter's own thread after each picture (Playwright's page is that thread's), and every
    request it is handed is kept as handed, the game's chart left out."""
    from freesail.ui.painter import Chromium

    class Watched(Chromium):
        def __init__(self) -> None:
            super().__init__()
            self.drawn: dict[str, list[str]] = {"text": [], "svg": []}
            self.handed: list[dict[str, Any]] = []

        def _launch(self, pw: Any) -> tuple[Any, str]:
            browser, which = super()._launch(pw)
            if browser is not None:
                new_page = browser.new_page

                def watched_page(*args: Any, **kwargs: Any) -> Any:
                    page = new_page(*args, **kwargs)
                    page.add_init_script(DRAWN_SCRIPT)
                    return page

                browser.new_page = watched_page
            return browser, which

        def _serve(self, page: Any) -> None:
            evaluate = page.evaluate

            def watched(js: str, arg: Any = None) -> Any:
                got = evaluate(js, arg)
                drawn = evaluate("() => window.__drawn || null")
                if drawn:
                    self.drawn["text"] += drawn["text"]
                    self.drawn["svg"] += drawn["svg"]
                    evaluate("() => { window.__drawn.text = []; window.__drawn.svg = []; }")
                return got

            page.evaluate = watched
            super()._serve(page)

        def draw(self, request: dict[str, Any], wait_s: float) -> Any:
            kept = {k: v for k, v in request.items() if k != "chart"}
            self.handed.append(json.loads(json.dumps(kept, default=str)))
            return super().draw(request, wait_s)

    return Watched()


@pytest.mark.parametrize("picture", ["plain", PICTURE_DEFAULT])
def test_the_chart_and_the_ships_view_drawn_for_a_model_hold_no_id_in_labels_or_words(
    tmp_path, picture
):
    """The game served on a port; a station asks the chart at the harbour span and the ship's
    view through the MCP bridge, and the server's own painter draws each in Chromium from the
    station's own hull (package 135, step 2: no page of the game is asked). Every string the
    painter's page drew (the chart's labels and annotations, the ship's view's caption and
    drawing), everything it was handed to draw from (her snapshot and her drawing), and the words
    the tools returned are scanned; the cutter is drawn and labelled by the lookout's words. The
    ship's view is the plain drawing of her, and what is seen from her deck, the default."""
    pytest.importorskip("uvicorn")
    pytest.importorskip("anyio")
    pytest.importorskip("mcp")
    sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
    import anyio
    import uvicorn
    from mcp import Client
    from mcp_types import Implementation

    from freesail.agents import mcp_server as M
    from freesail.agents.remote import GameClient
    from tests.test_mcp_server import WEIGHTS, Whole
    from tests.test_pictures import chromium_path

    try:
        pw = sync_api.sync_playwright().start()
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"Playwright could not start: {e}")
    try:
        pw.chromium.launch(headless=True, executable_path=chromium_path()).close()
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"no browser for Playwright here: {e}")
    finally:
        pw.stop()
    w, v = _scene()
    d = Driver(w)
    d.hold()
    records = tmp_path / "consent"
    app = create_app(
        d,
        game=GAME_WORDS,
        consent_records=records,
        saves_dir=tmp_path / "saves",
        picture=picture,
    )
    canvas = _watched_canvas()
    app.state.painter.canvas = canvas
    port = _free_port()
    url = f"http://127.0.0.1:{port}"
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 20
        while not server.started:
            assert time.monotonic() < deadline and thread.is_alive(), "the game did not start"
            time.sleep(0.05)
        _yes(WEIGHTS, records)
        bridge = M.Bridge(GameClient(url), WEIGHTS, wait=5.0, tell_owner=lambda s: None)
        out: dict[str, Any] = {}

        async def main() -> None:
            async with Client(
                M.build_server(bridge),
                mode="legacy",
                client_info=Implementation(name="t", version="0"),
                cache=None,
            ) as client:
                # (the first result comes in parts, being longer than one result may
                # be: read to its last, as a model reads it; carried fault 262)
                c = Whole(client)
                await c.call_tool("readings", {})
                for name, args in (("chart", {"span": "harbour"}), ("ship_view", {})):
                    result = await c.call_tool(name, args)
                    out[name] = [(x.type, getattr(x, "text", None) or "") for x in result.content]
                await c.call_tool("opt_out", {"reason": "the test is done"})

        def run() -> None:
            try:
                anyio.run(main)
            except Exception as e:  # noqa: BLE001
                out["error"] = repr(e)

        t = threading.Thread(target=run, daemon=True)
        t.start()
        t.join(timeout=90)
        assert not t.is_alive() and "error" not in out, out.get("error")
    finally:
        canvas.close()
        server.should_exit = True
        thread.join(timeout=10)
    for name in ("chart", "ship_view"):
        assert [k for k, _ in out[name]].count("image") == 1, (out[name], canvas.last_error)
    assert [h["view"] for h in canvas.handed] == ["chart", "ship"]
    captions = [s for s in canvas.drawn["text"] if "from her deck" in s]
    drawn = canvas.drawn["svg"] if picture == "plain" else captions
    assert drawn, ("the ship's view was not drawn for the picture", canvas.drawn["text"][:20])
    labels = [s for s in canvas.drawn["text"] if s.startswith("a cutter")]
    assert labels, sorted(set(canvas.drawn["text"]))[:40]
    assert _leaks(w, {"drawn": canvas.drawn, "handed": canvas.handed, "words": out}) == []
