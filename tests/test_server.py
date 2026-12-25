"""The server's routes and websocket, and the snapshot and ship-graph shapes."""

from __future__ import annotations

import html
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import pytest
from own_page import PageClient, receive_json

from freesail.api import queries
from freesail.api.session import make_world
from freesail.core.world import Scenario, World
from freesail.ui.guard import page_rule
from freesail.ui.server import CLIENT_DIR, Driver, create_app, snapshot_interval

ROOT = Path(__file__).resolve().parents[1]
SHIPS = [ROOT / "data/ships/frigate-36.yaml", ROOT / "data/ships/topsail-schooner.yaml"]

SNAPSHOT_SHIP_KEYS = {
    "name",
    "x",
    "y",
    "heading",
    "speed_through_water",
    "leeway",
    "heel",
    "rudder",
    "weather_helm",
    "tack",
    "helm_mode",
    "target_heading",
}
SNAPSHOT_WIND_KEYS = {
    "true_from",
    "true_speed",
    "mean_speed",
    "gust_factor",
    "apparent_angle",
    "apparent_speed",
}
SNAPSHOT_SAIL_KEYS = {
    "id",
    "class",
    "state",
    "reefs",
    "area_effective",
    "thrust",
    "side",
    "strain_ratio",
    "backed",
    "sheet_angle",
}
SNAPSHOT_SPAR_KEYS = {"id", "class", "state", "condition", "strain_ratio", "brace_angle"}
SNAPSHOT_LINE_KEYS = {"id", "class", "state", "strain_ratio", "hauled"}
GRAPH_SPAR_KEYS = {
    "id",
    "class",
    "x_m",
    "height_m",
    "length_m",
    "parent",
    "side",
    "brace_angle",
    "brace_limit",
    "rating_kn",
}
GRAPH_SAIL_KEYS = {
    "id",
    "class",
    "roles",
    "area_m2",
    "x_m",
    "centre_height_m",
    "reef_bands",
    "reef_factor",
    "side",
    "state",
    "reefs",
    "sheet_angle",
}


def world_for(path: Path, heading: float = 293.0) -> World:
    return make_world(
        7, path, Scenario(wind_from_deg=0.0, wind_speed_kn=15.0, ship_heading_deg=heading)
    )


@pytest.fixture(params=SHIPS, ids=[p.stem for p in SHIPS])
def world(request) -> World:
    return world_for(request.param)


@pytest.fixture
def client(world):
    driver = Driver(world)
    app = create_app(driver)
    with PageClient(app) as c:
        yield c


# -- queries ---------------------------------------------------------------------


def test_snapshot_shape(world):
    world.submit("set plain sail")
    world.run(30)
    snap = queries.snapshot(world)
    assert {"tick", "ship_time", "stamp", "bell", "ship", "wind", "sails", "spars", "lines"} <= set(
        snap
    )
    assert snap["tick"] == 30
    assert SNAPSHOT_SHIP_KEYS <= set(snap["ship"])
    assert SNAPSHOT_WIND_KEYS <= set(snap["wind"])
    assert len(snap["sails"]) == len(world.ship.sails)
    assert len(snap["spars"]) == len(world.ship.spars)
    assert len(snap["lines"]) == len(world.ship.lines)
    for s in snap["sails"]:
        assert SNAPSHOT_SAIL_KEYS <= set(s)
    for s in snap["spars"]:
        assert SNAPSHOT_SPAR_KEYS <= set(s)
        assert s["state"] in {"sound", "wrecked", "sent_down"}
    for ln in snap["lines"]:
        assert SNAPSHOT_LINE_KEYS <= set(ln)
    assert snap["evolutions_in_progress"], "set plain sail should be in hand"
    evo = snap["evolutions_in_progress"][0]
    assert {"id", "subject", "step", "remaining_s", "waiting"} <= set(evo)
    assert snap["bell"]["watch"] == "Morning watch"
    assert snap["bell"]["bells"] == 8
    json.dumps(snap)  # serialisable


def test_snapshot_is_si(world):
    snap = queries.snapshot(world)
    assert abs(snap["ship"]["heading"] - 5.1138) < 0.01  # 293 degrees in radians
    assert abs(snap["wind"]["true_speed"] - 7.7167) < 0.01  # 15 knots in m/s


def test_ship_graph_shape(world):
    g = queries.ship_graph(world.ship)
    assert {"name", "rig", "hull", "spars", "sails", "lines", "groups", "aliases"} <= set(g)
    assert {"length_waterline_m", "beam_m", "draught_m", "deck_height_m"} <= set(g["hull"])
    for s in g["spars"]:
        assert GRAPH_SPAR_KEYS <= set(s)
    for s in g["sails"]:
        assert GRAPH_SAIL_KEYS <= set(s)
        for role, target in s["roles"].items():
            ids = {p["id"] for p in g["spars"]} | {ln["id"] for ln in g["lines"]}
            assert target in ids, f"{s['id']} role {role} -> {target} is not a part"
    root_classes = {"mast", "bowsprit"}
    for s in g["spars"]:
        if s["parent"] is None:
            assert s["class"] in root_classes
        else:
            assert s["parent"] in {p["id"] for p in g["spars"]}
    square = [s for s in g["sails"] if s["class"] == "square"]
    assert square and all(s["reef_factor"] > 0 for s in square)
    json.dumps(g)


def test_snapshot_reflects_state_changes(world):
    world.submit("set plain sail")
    world.run(900)
    world.submit("brace sharp up on the starboard tack")
    world.run(120)
    snap = queries.snapshot(world)
    set_ids = {s["id"] for s in snap["sails"] if s["state"] == "set"}
    assert set(world.ship.groups["plain sail"]) <= set_ids
    yards = [s for s in snap["spars"] if s["class"] == "yard"]
    assert all(s["brace_angle"] > 0.3 for s in yards)


def test_snapshot_on_the_point_ship():
    w = World(seed=1)
    snap = queries.snapshot(w)
    assert snap["sails"] == [] and snap["spars"] == []
    assert SNAPSHOT_SHIP_KEYS <= set(snap["ship"])


# -- the driver ------------------------------------------------------------------


def test_snapshot_interval_cadence():
    assert snapshot_interval(1) == 1
    assert snapshot_interval(9.9) == 1
    assert snapshot_interval(10) == 10
    assert snapshot_interval(60) == 60
    assert snapshot_interval(600) == 60


def test_driver_emits_snapshots_at_the_cadence():
    d = Driver(world_for(SHIPS[0]), compression=10)
    got: list[dict] = []
    d.add_listener(got.append)
    d.running = True
    d._run_ticks(30)
    snaps = [m for m in got if m["type"] == "snapshot"]
    assert [m["snapshot"]["tick"] for m in snaps] == [10, 20, 30]
    d.submit("set the jib")
    events = [m for m in got if m["type"] == "event"]
    assert [e["event"]["kind"] for e in events][:1] == ["order.accepted"]
    assert got[-1]["type"] == "snapshot", "an order is followed by a snapshot at once"


def test_driver_tick_holds_the_clock():
    d = Driver(world_for(SHIPS[1]))
    d.running = True
    d.tick(5)
    assert d.running is False
    assert d.world.clock.tick == 5


# -- routes ------------------------------------------------------------------------


def test_index_serves_the_client(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "FreeSail" in r.text
    assert "projection.js" in r.text
    for name in ("app.js", "projection.js", "shipview.js", "log.js", "map.js", "style.css"):
        assert client.get(f"/client/{name}").status_code == 200, name


# A web address as a client's file could write one: with its scheme, or from the two strokes on
# (`//host.name/...`), which a browser completes with the page's own scheme. The name of the
# drawings' namespace is written as an address and is never fetched.
# **What this doesn't see:** in a script, an address put together from pieces as it runs, or
# written in escapes or with backslashes, or whose strokes stand after anything but a quote, `=` or
# `(` and have no dot in the name after them; and in an attribute not in LOADING, one written so
# that neither its scheme nor its two strokes show (in percent signs, say). No reading sees every
# such way. The pages' own rule against loads from elsewhere refuses them all as they are tried
# (`page_rule`, freesail/ui/guard.py; tried in a browser by tests/test_page_loads.py): this reading
# tells of one before it is, and of a link, which no rule holds.
WEB_ADDRESS = re.compile(
    r"""(?:https?|wss?|ftp):(?![\s"'`])[^\s"'`<>)]*"""
    r"""|(?<![:\w/\\])//[\w-]+(?:\.[\w-]+)+[^\s"'`<>)]*"""
    r"""|(?:["'`]\s*|[=(])/{2,}[^\s/"'`<>)][^\s"'`<>)]*""",
    re.IGNORECASE,
)
# two strokes of either kind together, in an attribute or a style: a browser takes a host's name
# after them (not one comment's end and the next's beginning, in a style)
TWO_STROKES = re.compile(r"""(?<!\*)[/\\]{2}[^\s"'`<>)]*""")
# what a browser passes over anywhere in an address, in the middle of its scheme too
PASSED_OVER = str.maketrans("", "", "\t\n\r")
SVG_NAMESPACE = re.compile(r"http://www\.w3\.org/2000/svg(?![\w./?#-])")
# the attributes a browser fetches or goes to, and what may stand in one: a path of the game's own
LOADING = set(
    "action archive background cite classid code codebase data formaction href icon imagesrcset "
    "longdesc manifest ping poster profile src srcdoc srcset usemap xlink:href".split()
)
OWN_PATH = re.compile(r"/?(?:[\w.-]+(?:/[\w.-]+)*/?)?(?:\?[\w.=&-]*)?(?:#[\w-]*)?", re.ASCII)
STYLE_LOADS = re.compile(r"""(?:@import|url\()\s*(?:url\()?\s*["']?([^"'\s);]*)""", re.IGNORECASE)
STYLE_ESCAPE = re.compile(r"\\(?:([0-9a-fA-F]{1,6})\s?|(.))", re.DOTALL)

# HTML as a page with credits must be written, whole: each tag, comment and script in its plainest
# form. Python's parser and a browser split odd markup differently (a stroke that closes a tag,
# `<!-->`, CDATA, a script's start inside a `textarea`), and in each such place a script the
# browser runs could pass here for a credit's words. In this much of HTML there is one reading.
NAME = r"[a-z][a-z0-9]*"
ATTRIBUTES = r"""(?:[ \n]+[a-z][a-z0-9-]*(?:="[^"]*")?)*[ \n]*"""
# what a browser reads as text to its own end tag: it holds no `<` here, or isn't written at all
RAW = r"(?:script|style|title|textarea)"
NOT_WRITTEN = r"(?:xmp|iframe|noembed|noframes|noscript|plaintext)"
PLAINLY = re.compile(
    r"[^<]+"
    r"|<!DOCTYPE html>"
    r"|<!--(?!-?>)(?:(?!--)[^<])*-->"
    rf"|<({RAW}){ATTRIBUTES}>[^<]*</\1>"
    rf"|<(?!(?:{RAW}|{NOT_WRITTEN})\b){NAME}{ATTRIBUTES}>"
    rf"|</(?!(?:{RAW}|{NOT_WRITTEN})\b){NAME}>"
    r"|<br ?/>"
)


def _joined(text: str) -> str:
    return SVG_NAMESPACE.sub("", text.translate(PASSED_OVER))


def _named(text: str) -> list[str]:
    """What an attribute or a style names that could be another host."""
    return WEB_ADDRESS.findall(_joined(text)) + TWO_STROKES.findall(_joined(text))


def _style_loads(style: str) -> list[str]:
    """What a style loads that is neither the game's own nor a picture written out in it."""
    read = STYLE_ESCAPE.sub(lambda m: chr(int(m[1], 16) % 0x110000) if m[1] else m[2], style)
    found = STYLE_LOADS.findall(_joined(read))
    found = [x for x in found if not (OWN_PATH.fullmatch(x) or x.startswith("data:image/"))]
    # and as it is written: looking ahead for an import, Chromium leaves its escapes as they are
    return found + _named(read) + _named(style)


class _Page(HTMLParser):
    """A page read for three things: `loads`, what its attributes and styles name that isn't the
    game's own; `words`, the plain words of its credits tab; and `refused`, why those words can't
    be let stand, if they can't."""

    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=True)
        self.open: list[str] = []
        self.words: list[str] = []
        self.loads: list[str] = []
        self.refused = self.cites = ""
        self.feed(page)
        self.close()
        read = 0
        while plain := PLAINLY.match(page, read):
            read = plain.end()
        if self.cites and read < len(page):
            self.refused = self._why(page.count("\n", 0, read) + 1, page[read : read + 60])

    @staticmethod
    def _why(line: int, what: str) -> str:
        return (
            f"no credit's words are let stand, for line {line}: {what} (write the page's tags in "
            "small letters and their values in double quotes, with no stroke at a tag's end but in "
            "<br/>, no < or -- in a comment, and no script or style in the credits)"
        )

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            value = value or ""
            picture = tag in ("img", "link") and value.startswith("data:image/")
            if name in LOADING:
                if not (picture or OWN_PATH.fullmatch(value)):
                    self.loads.append(value)
            else:
                self.loads += _style_loads(value)
        if tag in ("script", "style") and "the credits" in self.open:
            self.refused = self._why(self.getpos()[0], f"<{tag}> in the credits")
        if tag == "section" and dict(attrs).get("data-page") == "credits":
            tag = self.cites = "the credits"
        self.open.append(tag)

    def handle_endtag(self, tag):
        tag = "the credits" if tag == "section" and "the credits" in self.open else tag
        if tag in self.open:
            while self.open.pop() != tag:
                pass

    def handle_data(self, data):
        if self.open and self.open[-1] == "style":
            self.loads += _style_loads(data)
        elif self.open and self.open[-1] == "script":
            self.loads += WEB_ADDRESS.findall(_joined(data))
        elif "the credits" in self.open and "a" not in self.open:
            self.words.append(data)


def _addresses(text: str) -> Counter:
    return Counter(WEB_ADDRESS.findall(SVG_NAMESPACE.sub("", text)))


def _addresses_in_code(text: str) -> Counter:
    """As it is written, with what a browser passes over taken out, and with its percent signs read
    (a script or a style may stand whole in an address of its own, `data:`)."""
    return _addresses(text) + _addresses(_joined(text)) + _addresses(_joined(unquote(text)))


def _could_load(name: str, text: str) -> list[str]:
    """What in a client's file could reach the network. Whatever loads a thing from the web needs
    its address in an attribute, a style or a script, so an address is allowed only where it can
    load nothing: as plain words of a credit, in a page written so that there is no doubt which
    its words are. One not found there is told, wherever it is, and so is such a doubt."""
    loads = _style_loads(text) if name.endswith(".css") else []
    refused = []
    if name.endswith(".html"):
        page = _Page(text)
        loads += page.loads
        refused = [page.refused] if page.refused else []
        found = _addresses(html.unescape(text)) - _addresses("\n".join(page.words))
        if not page.cites:  # no words to let stand, nor a plain form that shows where a script is
            found += _addresses_in_code(html.unescape(text))
    else:
        found = _addresses_in_code(text)
    return sorted({*found, *loads}) + refused + ["cdn"] * ("cdn" in text.lower())


def test_client_has_no_network_dependencies():
    """No file of the client loads anything from a web address (the lead's nudge 350: a source's
    citation keeps the addresses the source gives it, as words and never as a link)."""
    files = [p for p in CLIENT_DIR.rglob("*") if p.is_file()]
    # what each kind can load is read below; a new kind (a drawing, say) needs a reading of its own
    assert {p.suffix for p in files} == {".html", ".css", ".js", ".yaml"}
    told = {str(p): _could_load(p.name, p.read_text(encoding="utf-8")) for p in files}
    assert {name: what for name, what in told.items() if what} == {}


# one of each way a page, a style or a script loads a thing, each planted below in a real file
LOADS_IN_A_PAGE = {
    "a script": '<script src="https://example.org/a.js"></script>',
    "a script by the page's own scheme": '<script src="//example.org/a.js"></script>',
    "a stylesheet": '<link rel="stylesheet" href="https://example.org/a.css">',
    "an image": '<img src="https://example.org/a.png">',
    "an image of a set": '<img srcset="/client/a.png 1x, //example.org/b.png 2x">',
    "a frame": '<iframe src="https://example.org/"></iframe>',
    "a film": '<video src="https://example.org/a.webm"></video>',
    "a sound": '<audio><source src="https://example.org/a.ogg"></audio>',
    "an object": '<object data="https://example.org/a.svg"></object>',
    "a form": '<form action="https://example.org/"></form>',
    "a page sent on": '<meta http-equiv="refresh" content="0;url=https://example.org/">',
    "a page sent on, backslashes": r'<meta http-equiv="refresh" content="0;url=\\example.org/">',
    "a picture's own words in a frame": '<iframe src="data:image/svg+xml,%3Csvg%3E%3Cimage '
    'href=%27https%3A%2F%2Fexample.org/a%27/%3E%3C/svg%3E"></iframe>',
    "a style in an attribute": '<p style="background:url(https://example.org/a.png)">x</p>',
    "a style in the page": "<style>p { background: url(//example.org/a.png) }</style>",
    "a style in the page, backslashes": r"<style>p { background: url(\\example.org/a) }</style>",
    "a style in an attribute, backslashes": r'<p style="background:url(\\example.org/a)">x</p>',
    "a script in the page": '<script>fetch("https://example.org/a")</script>',
    "a link": '<p><a href="https://example.org/">the source</a></p>',
    "a link's words": '<p><a id="x">https://example.org/</a></p>',
    "an attribute": '<p title="https://example.org/">x</p>',
    "an attribute in its escapes": '<img src="&#104;ttps://example.org/a.png">',
    "a comment": "<!-- https://example.org/ -->",
    "a style's set of pictures": r"""<p style="background:image-set('/\\host/a' 1x)">x</p>""",
    "a style in its escapes": r"""<p style="background:u\72l('\68ttps://example.org/a')">x</p>""",
    "a style, strokes in escapes": r"""<p style="background:url('\2f\2f example/a')">x</p>""",
    "an import in its escapes": r"""<style>@\69mport "\68ttps://example.org/a";</style>""",
    "a page sent on, named twice": '<meta http-equiv="refresh" http-equiv="x" '
    r'content="0;url=/\host/a">',
    "a style in the page, a set": r"<style>p { background: image-set('/\\host/a' 1x) }</style>",
    "a host of any name": """<p style="background:image-set('//*.example/a' 1x)">x</p>""",
    # a tab or a line's end in the scheme, which a browser passes over, and no strokes to see
    "a style, a tab in the scheme": r"""<p style="background:url('ht\9 tps:host/a')"></p>""",
    "a style, a tab as the page writes it": """<p style="color:url('ht&#9;tps:host/a')">x</p>""",
    "a style, a line's end in the scheme": r"""<p style="background:url('ht\a tps:host/a')"></p>""",
    "a style's set, a tab in the scheme": """<p style="background:"""
    r"""image-set('ht\9 tps:host/a' 1x)">x</p>""",
    "an import, a tab in the scheme": r"""<style>@import "ht\9 tps:host/a";</style>""",
    "a drawing's change, a tab in the scheme": '<svg><image><set attributeName="href" '
    'to="ht&#9;tps:host/a"></set></image></svg>',
    "a page sent on, a tab in the scheme": '<meta http-equiv="refresh" '
    'content="0;url=ht&#9;tps:host/a">',
    "an import, a backslash after a stroke": r"""<style>@import "/\host/a";</style>""",
    "a script in the page, a tab in the scheme": '<script>fetch("ht\ttps:host/a")</script>',
    "a drawing's change": r'<svg><image><set attributeName="href" to="/\host/a"/></image></svg>',
    "a drawing's fill": r'<svg><path fill="url(/\host/a)"></path></svg>',
    # a browser and Python's parser read these apart
    "a script closed in its own tag": '<script/>fetch("https://example.org/a")</script>',
    "a style closed in its own tag": '<style/>@import "https://example.org/a.css";</style>',
    "a script held open": '<script><!--<script></script>\nfetch("https://example.org/a")</script>',
    "a script after a comment ended at once": "<p><!--><script>-->\n"
    'fetch("https://example.org/a")</script></p>',
    "a script after a comment ended at a stroke": "<p><!---><script>-->\n"
    'fetch("https://example.org/a")</script></p>',
    "a style after a comment ended at once": "<p><!--><style>--> {}p"
    "{background:url(https://example.org/a)}</style></p>",
    "a script after CDATA": "<p><![CDATA[><script>/*]]>*/"
    'fetch("https://example.org/a")</script></p>',
    "a style after CDATA": "<p><![CDATA[><style>]]>{}p"
    "{background:url(https://example.org/a)}</style></p>",
    "a script after a comment ended with a call": "<p><!-- --!><script>-->\n"
    'fetch("https://example.org/a")</script></p>',
    "a script after a declaration": "<p><!x '><script>'>\n"
    'fetch("https://example.org/a")</script></p>',
    "a script closed in its own tag, a tab in the scheme": "<script/>"
    'fetch("ht\ttps:host/a")</script>',
    "a script after a comment ended at once, a tab in the scheme": "<p><!--><script>-->\n"
    'fetch("ht\ttps:host/a")</script></p>',
}
# an address as a browser still reads it, in an attribute that loads
WRITTEN = {
    "no scheme, one name": "//example/a.png",
    "three strokes": "///example.org/a.png",
    "backslashes": r"\\example.org/a.png",
    "a stroke and a backslash": r"/\example.org/a.png",
    "a scheme and backslashes": r"https:\\example.org/a.png",
    "a scheme and no strokes": "https:example.org/a.png",
    "a tab in the scheme": "ht\ttps://example.org/a.png",
    "a tab between the strokes": "/\t/example.org/a.png",
    "a line's end in the scheme": "https\n://example.org/a.png",
    "a space before it": " //example/a.png",
    "capitals": "HTTPS://example.org/a.png",
}
LOADS_IN_A_STYLE = {
    "an import": '@import "https://example.org/a.css";',
    "an import by url": "@import url(//example.org/a.css);",
    "a picture": "p { background: url(https://example.org/a.png) }",
    "a font": '@font-face { font-family: x; src: url("https://example.org/a.woff2") }',
    "backslashes": r"p { background: url(\\example.org/a.png) }",
    "an import with no scheme, one name": '@import "//example/a.css";',
    "an import of a style in its own address": '@import "data:text/css,'
    '@import%20url(https%3A%2F%2Fexample.org%2Fa.css)";',
    "a set, a tab in the scheme": r"p { background: image-set('ht\9 tps:host/a' 1x) }",
    "an import, a line's end in the scheme": '@import "ht\\\ntps:host/a.css";',
}
LOADS_IN_A_SCRIPT = {
    "fetch": 'fetch("https://example.org/a");',
    "fetch by the page's own scheme": 'fetch("//example.org/a");',
    "fetch with no scheme, one name": 'fetch("//example/a");',
    "fetch with no strokes": 'fetch("https:example.org/a");',
    "XMLHttpRequest": 'new XMLHttpRequest().open("GET", "https://example.org/a");',
    "WebSocket": 'new WebSocket("wss://example.org/a");',
    "EventSource": 'new EventSource("https://example.org/a");',
    "import": 'import "https://example.org/a.js";',
    "import as it runs": 'import("https://example.org/a.js");',
    "importScripts": 'importScripts("https://example.org/a.js");',
    "a worker": 'new Worker("https://example.org/a.js");',
    "a beacon": 'navigator.sendBeacon("https://example.org/a", "x");',
    "an image": 'new Image().src = "https://example.org/a.png";',
    "a link": 'document.createElement("a").href = "https://example.org/";',
    "fetch, a percent sign after the strokes": 'fetch("//%68ost.example/a");',
    "fetch, a line's end in the scheme": "fetch(`ht\ntps:host/a`);",
    "fetch, a space before the strokes": 'fetch(" //host/a");',
    "fetch, a space before three strokes": 'fetch(" ///host.org/a");',
    "fetch, a space and a percent sign": 'fetch(" //%65xample.org/a");',
    "markup, no quotes": 'p.innerHTML = "<img src=//host/a>";',
    "markup, no quotes, three strokes": 'p.innerHTML = "<img src=///host.org/a>";',
    "a style's bare strokes": 'p.style.background = "url(//host/a)";',
    "a module in its own address": 'import("data:text/javascript,'
    'import%20%27https%3A%2F%2Fexample.org/a%27");',
}
# a credit's plain words, in each kind of plain markup a list of sources could want
CREDITED = (
    "<p>{}</p>",
    "<ul><li>{}</li></ul>",
    "<table><tr><td>{}</td></tr></table>",
    "<p>A source, <em>its name</em>, <code>{}</code></p>",
    "<p>A source,<br><span>{}</span></p>",
    "<blockquote><p><strong>{}</strong></p></blockquote>",
    '<p>Kept <a href="/">here</a>: {}</p>',
    '<p>As <a href="/client/a.html?page=1#top">the game shows it</a>: {}<br/>and <u>{}</u></p><hr>',
    "<details><summary>Sources</summary><article><h5>One</h5>{}</article></details>",
    '<!-- as the source gives it --><p><img src="/client/a.png" alt="">{}</p>',
)
# a form for each thing `PLAINLY` leaves out, none of which loads anything
ODDLY_WRITTEN = (
    *("<p/>", "<p>x</p >", "<P>x</P>", "<a id=x>x</a>", "<!x>", "<?x>", "<![CDATA[x]]>"),
    *("<!--> -->", "<!---> -->", "<!-- <b> -->", "<!-- --!> -->", "<!-- x --->"),
    *("<title><b></title>", "<textarea><b></textarea>", "<style></style>", "<p>1 < 2</p>"),
    *(f"<{x}></{x}>" for x in ("xmp", "iframe", "noembed", "noframes", "noscript", "plaintext")),
)
SWALLOWS = ("xmp", "title", "textarea", "iframe", "noembed", "noframes")
CREDIT = "<h3>The weather's sources</h3>"
FIRST_TAB = "<h3>Your game</h3>"


def test_each_way_of_loading_from_the_web_is_seen_and_a_credit_s_plain_words_are_let_stand():
    page = (CLIENT_DIR / "harbour.html").read_text(encoding="utf-8")
    assert page.count(CREDIT) == page.count(FIRST_TAB) == 1
    game = (CLIENT_DIR / "index.html").read_text(encoding="utf-8")
    # each in the credits themselves, where a plain address is let stand; and on the game's page,
    # which has none, so that what is told there isn't told for the way the page is written alone
    ways = LOADS_IN_A_PAGE | {f"an image, {k}": f'<img src="{v}">' for k, v in WRITTEN.items()}
    planted = {
        f"page: {way}": ("harbour.html", page.replace(CREDIT, plant + CREDIT))
        for way, plant in ways.items()
    } | {
        f"the game's page: {way}": ("index.html", game.replace("</body>", plant + "</body>"))
        for way, plant in ways.items()
    }
    for name, ways in (("style.css", LOADS_IN_A_STYLE), ("harbour.js", LOADS_IN_A_SCRIPT)):
        text = (CLIENT_DIR / name).read_text(encoding="utf-8")
        planted |= {f"{name}: {way}": (name, f"{text}\n{plant}\n") for way, plant in ways.items()}
    words = "<p>A source, https://example.org/.</p>"
    planted["plain words outside the credits"] = (
        "harbour.html",
        page.replace(FIRST_TAB, words + FIRST_TAB),
    )
    planted["plain words on the game's page"] = (
        "index.html",
        game.replace("</body>", words + "</body>"),
    )
    # a script left open before the credits takes their words for its own
    ends = '<p>*/fetch("https://example.org/a")</script></p>'
    for way, opened in (
        ("closed in its own tag", "<p><script/></p>"),
        ("held", "<script><!--<script></script>"),
        # to Python the first has a style in it, which ends after the script has begun
        *((f"hidden by {x}", f"<{x}><style></{x}><script>/*</style></{x}>") for x in SWALLOWS),
    ):
        planted[f"a script {way} before the credits"] = (
            "harbour.html",
            page.replace(FIRST_TAB, opened + FIRST_TAB).replace(CREDIT, ends + CREDIT),
        )
    # the credits' section however it is written: the page is still held to the plain form
    planted["the credits in other quotes"] = (
        "harbour.html",
        planted["page: a script after CDATA"][1].replace(
            'data-page="credits"', "data-page='credits'"
        ),
    )
    # and after one of the game's own no words are let stand, whatever they are
    planted["plain words after a script"] = (
        "harbour.html",
        page.replace(CREDIT, '<script src="/client/log.js"></script>' + words + CREDIT),
    )
    planted["a cdn"] = ("harbour.js", "var CDN = 1;")
    told = {way: " ".join(_could_load(name, text)) for way, (name, text) in planted.items()}
    assert [
        way
        for way, what in told.items()
        if not re.search("example|host|cdn|no credit's words", what)
    ] == []
    for markup in CREDITED:
        credit = markup.replace("{}", "https://example.org/a, https://example.org/b")
        assert _could_load("harbour.html", page.replace(CREDIT, credit + CREDIT)) == [], markup
    # a page not plainly written is told by the place, and not by every address it has
    line = page[: page.index(CREDIT)].count("\n") + 1
    for odd in ODDLY_WRITTEN:
        (told,) = _could_load("harbour.html", page.replace(CREDIT, odd + CREDIT))
        assert re.search(rf"for line {line}: <.*small letters.*double quotes", told, re.DOTALL), odd


# -- the pages' own rule against loads from elsewhere (`freesail.ui.guard.page_rule`) --------------

THE_RULE = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'self'{}; "
    "form-action 'none'; base-uri 'none'; frame-ancestors 'none'"
)


def test_every_answer_carries_the_pages_rule_and_no_page_of_the_framework_s_is_served(client):
    """Whatever the server answers, a page or not, one of the game's or a refusal: so no page can
    be without the rule. FastAPI's own two pages of the routes, which ran a script from the web on
    the game's address, where the page's mark is to be read, are not served at all."""
    own = THE_RULE.format(" ws://localhost:8000")
    answers = {path: 200 for path in ("/", "/harbour", "/api/ship", "/client/app.js")}
    answers |= {f"/client/{p.name}": 200 for p in CLIENT_DIR.glob("*.html")}
    answers |= {path: 404 for path in ("/docs", "/redoc", "/client/none.js", "/none")}
    for path, status in answers.items():
        r = client.get(path)
        assert (r.status_code, r.headers.get_list("content-security-policy")) == (status, [own]), (
            path
        )
    refused = client.get("/", headers={"host": "elsewhere.invalid"})
    assert refused.status_code == 403
    assert refused.headers.get_list("content-security-policy") == [THE_RULE.format("")]


def test_the_rule_names_the_page_s_own_socket_and_nothing_a_host_could_slip_in():
    for host in ("localhost:8000", "192.168.1.5:8000", "my-ship.local:80", "LOCALHOST"):
        assert page_rule(host) == THE_RULE.format(f" ws://{host.lower()}")
    for host in ("", "[::1]:8000", "localhost:8000; script-src *", "a b:8000", "a:b", "*", "a,b"):
        assert page_rule(host) == THE_RULE.format(""), host


# what a page's script may not do under the rule, which refuses it in silence: each is a thing the
# browser takes for a script or a style written in the page, or a load from no server's address
REFUSED_IN_A_SCRIPT = re.compile(
    r"""setAttribute\(\s*["'](?:style|on\w+)["']|\.cssText\b|\beval\(|\bnew\s+Function\b"""
    r"""|\bset(?:Timeout|Interval)\(\s*["'`]|\bcreateObjectURL\b|\bblob:"""
    r"""|\bnew\s+(?:Shared)?Worker\(\s*["'`]data:"""
    r"""|<\w[^>\n]*\s(?:style|on\w+)=|\bcreateElement\(\s*["'](?:style|iframe|object|embed)["']"""
    r"""|\b(?:adoptedStyleSheets|serviceWorker)\b""",
    re.IGNORECASE,
)


class _Asked(HTMLParser):
    """What a page's markup asks a browser for that the rule has a word on: (its directive, the
    address asked; none for what is written in the page itself)."""

    BY = {("script", "src"): "script-src", ("img", "src"): "img-src", ("image", "href"): "img-src"}

    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=True)
        self.asked: list[tuple[str, str]] = []
        self.meta = ""
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        has = {k: v or "" for k, v in attrs}
        if has.get("http-equiv", "").lower() == "content-security-policy":
            self.meta = has["content"]
        if tag == "style" or "style" in has:
            self.asked.append(("style-src", ""))
        if (tag == "script" and "src" not in has) or any(k.startswith("on") for k in has):
            self.asked.append(("script-src", ""))
        if tag == "link":
            by = {"stylesheet": "style-src", "icon": "img-src"}.get(
                has.get("rel", ""), "default-src"
            )
            self.asked.append((by, has.get("href", "")))
        elif tag in ("iframe", "object", "embed", "video", "audio", "source", "track", "base"):
            self.asked.append(("default-src", has.get("src", "")))
        self.asked += [(by, has[k]) for (t, k), by in self.BY.items() if t == tag and k in has]


def _refused(name: str, text: str, rule: str, own: str = "'self'") -> list[str]:
    """What the rule would refuse of a client's file: its page's loads, or its script's doings.
    `own` is the rule's word for the page's own place."""
    if not name.endswith(".html"):
        return REFUSED_IN_A_SCRIPT.findall(text) if name.endswith(".js") else []
    lets = {d.split()[0]: d.split()[1:] for d in rule.split(";")}
    told = []
    for by, address in _Asked(text).asked:
        word = (
            "data:" if address.startswith("data:") else own if OWN_PATH.fullmatch(address) else ""
        )
        if not address or word not in lets.get(by, lets["default-src"]):
            told.append(f"{by}: {address or 'written in the page'}")
    return told


def test_what_each_page_and_script_loads_is_let_by_the_rule():
    """A rule breaks a page without a word to the player, so each page's loads are read here and
    put to the rule, and each script is read for what it refuses. The painter's page has two: the
    server's, and its own, opened from the disk, where its files are `file:`."""
    files = {p.name: p.read_text(encoding="utf-8") for p in CLIENT_DIR.iterdir()}
    pages = {n: _Asked(t) for n, t in files.items() if n.endswith(".html")}
    # each page asks for something, each file it asks for is there, and no script goes unasked, by
    # a page or by another script
    asked = {a.rsplit("/", 1)[-1] for p in pages.values() for by, a in p.asked if by != "img-src"}
    assert all(len(p.asked) > 2 for p in pages.values()) and asked <= set(files)
    scripts = "\n".join(t for n, t in files.items() if n.endswith(".js"))
    unasked = {n for n in files if n.endswith((".js", ".css"))} - asked
    assert {n for n in unasked if f'"/client/{n}"' not in scripts} == set()
    rule = page_rule("localhost:8000")
    assert {n: r for n, t in files.items() if (r := _refused(n, t, rule))} == {}
    assert [n for n, p in pages.items() if p.meta] == ["painter.html"]
    meta = pages["painter.html"].meta
    assert _refused("painter.html", files["painter.html"], meta, own="file:") == []
    # neither gives leave to a script or a style written in a page, or to any place but its own
    for r in (rule, meta):
        assert "unsafe" not in r and "*" not in r and "http" not in r and "sha256" not in r


REFUSED_IN_A_PAGE = {
    "a script in the page": "<script>go()</script>",
    "a script's doing in a tag": '<button onclick="go()">go</button>',
    "a style in the page": "<style>p { color: red }</style>",
    "a style in a tag": '<p style="color: red">x</p>',
    "an image of the server's": '<img src="/client/a.png">',
    "a frame": '<iframe src="/harbour"></iframe>',
    "a script written out": '<script src="data:text/javascript,go()"></script>',
}
REFUSED_AS_IT_RUNS = {
    "a style written whole": 'node.setAttribute("style", said);',
    "a style's text": 'node.style.cssText = "color: red";',
    "words run": 'eval("go()");',
    "words made a function": 'new Function("go()")();',
    "words run later": 'setTimeout("go()", 10);',
    "a picture of the page's making": "img.src = URL.createObjectURL(made);",
    "a worker written out": 'new Worker("data:text/javascript,go()");',
    "markup with a style": """p.innerHTML = '<b style="color: red">x</b>';""",
    "markup with a doing": """p.innerHTML = '<b onclick="go()">x</b>';""",
    "a style made": 'document.createElement("style");',
}


def test_what_the_rule_would_refuse_is_told_by_its_page_or_its_script():
    rule = page_rule("localhost:8000")
    page = (CLIENT_DIR / "index.html").read_text(encoding="utf-8")
    for way, plant in REFUSED_IN_A_PAGE.items():
        assert len(_refused("index.html", page.replace("</body>", plant + "</body>"), rule)) == 1, (
            way
        )
    for way, plant in REFUSED_AS_IT_RUNS.items():
        assert len(_refused("a.js", plant, rule)) == 1, way
    # a worker of the game's own is a script of its own file, and is served with the rule itself
    assert _refused("a.js", 'new Worker("/client/a.js");', rule) == []


def test_api_ship_and_state(client):
    ship = client.get("/api/ship").json()
    assert ship["spars"] and ship["sails"]
    state = client.get("/api/state").json()
    assert state["tick"] == 0
    assert state["driver"] == {
        "running": False,
        "compression": 1.0,
        "snapshot_every": 1,
        # the pace rule (package 41): the rule, the rate now and the samples open
        "pace": {"rule": "pace", "compression": 1.0, "rate": 1.0, "held": False, "open": []},
        # the hull the drivers follow (package 84, step 10): the player's own until told
        "followed": {"id": "the ship", "name": ship["name"]},
    }
    assert len(state["sails"]) == len(ship["sails"])


def test_post_order_and_driver(client):
    r = client.post("/api/order", json={"text": "set the topsails"})
    assert r.status_code == 200
    e = r.json()
    assert e["kind"] == "order.accepted"
    assert "stamp" in e
    r = client.post("/api/order", json={"text": "splice the mainbrace"})
    assert r.json()["kind"] == "order.rejected"
    assert client.post("/api/order", json={"text": ""}).status_code == 400

    r = client.post("/api/driver", json={"action": "tick", "value": 120})
    assert r.json()["running"] is False
    assert client.get("/api/state").json()["tick"] == 120
    r = client.post("/api/driver", json={"action": "time", "value": 60})
    name = client.get("/api/ship").json()["name"]
    assert r.json() == {
        "running": False,
        "compression": 60.0,
        "snapshot_every": 60,
        "pace": {"rule": "pace", "compression": 60.0, "rate": 60.0, "held": False, "open": []},
        "followed": {"id": "the ship", "name": name},
    }
    r = client.post("/api/driver", json={"action": "go"})
    assert r.json()["running"] is True
    r = client.post("/api/driver", json={"action": "hold"})
    assert r.json()["running"] is False
    assert client.post("/api/driver", json={"action": "dance"}).status_code == 400
    assert client.post("/api/driver", json={"action": "time", "value": "x"}).status_code == 400

    log = client.get("/api/log").json()
    assert any(e["kind"] == "order.accepted" and e["tick"] == 0 for e in log)
    later = client.get("/api/log", params={"since": 0}).json()
    assert later and all(e["tick"] > 0 for e in later)


def test_websocket_streams_events_and_snapshots(client):
    with client.websocket_connect("/ws") as ws:
        hello = receive_json(ws)
        assert hello["type"] == "hello"
        assert hello["ship"]["spars"]
        assert hello["snapshot"]["tick"] == 0
        assert hello["log"][0]["kind"] == "world.start"

        client.post("/api/order", json={"text": "set the jib"})
        kinds = []
        for _ in range(4):
            m = receive_json(ws)
            if m["type"] == "event":
                kinds.append(m["event"]["kind"])
            if m["type"] == "snapshot":
                break
        assert "order.accepted" in kinds

        client.post("/api/driver", json={"action": "tick", "value": 3})
        ticks = []
        for _ in range(30):  # four messages today, a snapshot a second
            m = receive_json(ws)
            if m["type"] == "snapshot":
                ticks.append(m["snapshot"]["tick"])
                if m["snapshot"]["tick"] == 3 and not m["snapshot"]["driver"]["running"]:
                    break
        else:
            raise AssertionError(f"no snapshot of tick 3 at rest in 30 messages: {ticks}")
        assert ticks[:3] == [1, 2, 3]  # every tick at 1x

        # the socket carries the game to the page and takes nothing from it (package 115,
        # part A: its order receiver, which no page used, is gone): an order sent over it
        # is not given; the page's orders come by its route, as the page sends them
        ws.send_json({"type": "order", "text": "set the main topsail"})
        client.post("/api/order", json={"text": "set the fore topsail"})
        seen = False
        for _ in range(6):
            m = receive_json(ws)
            if m["type"] == "event" and "fore topsail" in m["event"]["text"]:
                seen = True
                break
        assert seen
        client.post("/api/driver", json={"action": "tick", "value": 2})
        log = client.get("/api/log").json()
        assert not any("main topsail" in e["text"] for e in log)


# -- saving from the browser session ---------------------------------------------------


def test_save_from_the_order_box_and_the_driver(tmp_path):
    """`save NAME` typed in the order box writes the same file the console's `save`
    writes, in the saves place (package 115: a save over the server is named, and a path
    out of the saves place is refused), says so in the log, and is not journaled (a replay
    must not re-save); the driver action and the download route give the same save."""
    world = world_for(SHIPS[0])
    driver = Driver(world)
    app = create_app(driver, saves_dir=tmp_path)
    with PageClient(app) as client:
        client.post("/api/order", json={"text": "set the jib"})
        client.post("/api/driver", json={"action": "tick", "value": 5})
        journal_before = list(world.journal)

        target = tmp_path / "voyage.json"
        r = client.post("/api/order", json={"text": "save voyage"})
        assert r.status_code == 200
        assert r.json()["kind"] == "driver.saved"
        assert "tick 5" in r.json()["text"]
        assert target.exists()
        assert world.journal == journal_before

        saved = json.loads(target.read_text())
        assert saved["seed"] == world.seed
        assert saved["journal"][-1][2] == "set the jib"

        second = tmp_path / "again.json"
        r = client.post("/api/driver", json={"action": "save", "value": "again.json"})
        assert r.status_code == 200
        assert json.loads(second.read_text())["journal"] == saved["journal"]

        r = client.get("/api/save")
        assert r.status_code == 200
        assert r.headers["content-disposition"].startswith("attachment;")
        assert r.json()["journal"] == saved["journal"]

        r = client.post("/api/order", json={"text": "save"})
        assert r.json()["kind"] == "driver.refused"
        r = client.post("/api/order", json={"text": f"save {tmp_path.parent / 'x.json'}"})
        assert r.json()["kind"] == "driver.refused"
        assert not (tmp_path.parent / "x.json").exists()


# -- package 29: --load and --scenario on the server (spec M4 §19, §21) -----------------


def server_args(**kw):
    import argparse

    base = {"ship": None, "seed": None, "wind": None, "heading": None, "load": None}
    base["scenario"] = None
    base.update(kw)
    return argparse.Namespace(**base)


def test_the_server_loads_a_save_and_goes_on(tmp_path):
    """`--load SAVE` on the server, as the console has had since M0 (the lead's promise at
    gate 4a): the save is replayed to its last tick, the digest is the saved game's, and
    the game goes on from there."""
    from freesail.core import replay
    from freesail.ui.server import build_world

    world = world_for(SHIPS[0])
    world.submit("set plain sail")
    world.run(120)
    world.submit("splice the mainbrace")  # refused, and replayed as refused (package 29)
    world.run(60)
    path = replay.save_to_file(world, tmp_path / "day.json")
    loaded = build_world(server_args(load=str(path)))
    assert loaded.clock.tick == 180
    assert loaded.log.digest() == world.log.digest()
    driver = Driver(loaded)
    with PageClient(create_app(driver)) as client:
        assert client.get("/api/state").json()["tick"] == 180
        client.post("/api/order", json={"text": "set the royals"})
        client.post("/api/driver", json={"action": "tick", "value": 30})
        assert client.get("/api/state").json()["tick"] == 210
    world.submit("set the royals")
    world.run(30)
    assert loaded.log.digest() == world.log.digest(), "the loaded game goes on as the original"


def test_the_server_starts_from_a_scenario_file():
    from freesail.ui.server import build_world

    world = build_world(server_args(scenario="data/scenarios/gate-4c-day.yaml"))
    assert world.seed == 7 and world.weather is not None
    assert world.scenario.name == "The gate's day"
    other = build_world(server_args(scenario="data/scenarios/gate-4c-day.yaml", seed=3))
    assert other.seed == 3


def test_a_save_on_the_server_replays_with_its_line(tmp_path):
    """The server's `save PATH` line is a driver's line (`World.record_driver`): a later
    save replays it where it was, and a refusal too, so the digests agree after a save."""
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.ui.places import Places

    world = world_for(SHIPS[0])
    driver = Driver(world)
    driver.places = Places(tmp_path)  # the server's saves place, the test's own
    e = driver.save("one")
    assert e.kind == "driver.saved" and "the log's digest is" in e.text
    world.run(30)
    assert driver.submit("state of the tide").kind == "order.rejected"
    world.run(30)
    copy = replay.replay(world.save(), ship_factory)
    assert copy.log.digest() == world.log.digest()


# -- package 33d: the browser's shelf ------------------------------------------------------


def test_the_completion_route_is_the_consoles_completer(client, world):
    """`/api/complete?line=` (package 33d; `docs/design/Presentation.md`): the console's
    completer behind the order line, the same words, less the console's own commands that
    the browser's order line does not take."""
    from freesail.orders.complete import suggestions
    from freesail.ui.server import CONSOLE_ONLY

    for line in ("set the f", "reef the fore topsail ", "brace ", "s", 'standing order "x": '):
        got = client.get("/api/complete", params={"line": line}).json()
        assert got["line"] == line
        want = [s for s in suggestions(world.ship, line, 30) if s not in CONSOLE_ONLY][:12]
        assert got["suggestions"] == want and want, line
    assert (
        "set the fore topsail"
        in client.get("/api/complete", params={"line": "set the fore t"}).json()["suggestions"]
    )
    for line in ("", "l", "st", "m", "h", "q", "re"):
        offered = client.get("/api/complete", params={"line": line}).json()["suggestions"]
        assert not set(offered) & set(CONSOLE_ONLY), line
    assert (
        len(client.get("/api/complete", params={"line": "", "limit": 3}).json()["suggestions"]) == 3
    )
    n = len(world.log)
    client.get("/api/complete", params={"line": "set "})
    assert len(world.log) == n, "a completion is a read, never a line in the log"


def test_muster_and_state_at_the_browsers_order_line_answer_as_the_console_does(client, world):
    """Package 45c (the owner's interview of 2026-10-15: `muster` worked at the console and
    not in the browser, and some of the console's state was not to be found there): the
    browser's order line takes `muster`, `state`, `the sail room` and `the booms`, answered
    with the console's own lines as one event for the log pane, never journaled or logged."""
    from freesail.api import queries

    n_log, n_journal = len(world.log), len(world.journal)
    got = client.post("/api/order", json={"text": "muster"}).json()
    assert got["kind"] == "query.muster"
    assert got["text"].split("\n") == list(queries.muster_lines(world))
    state = client.post("/api/order", json={"text": "state"}).json()
    assert state["kind"] == "query.state"
    assert state["text"].split("\n")[: len(world.summary_lines())] == world.summary_lines()
    room = client.post("/api/order", json={"text": "the sail room"}).json()
    assert room["kind"] == "query.sail_room"
    assert len(world.log) == n_log and len(world.journal) == n_journal
    offered = client.get("/api/complete", params={"line": "mu"}).json()["suggestions"]
    assert "muster" in offered


def test_the_library_routes_serve_every_topic_and_section_as_the_tool_does(client, world):
    """`/api/library` is the model's `library` tool's own page (the same text from the same
    Markdown), and `/api/library/topics` names every topic the contents names with every
    section it lists, each of which the tool serves by the words given (package 33d:
    nothing served the model cannot ask for, nothing it can ask for withheld)."""
    from freesail.agents import tools

    index = client.get("/api/library/topics").json()["topics"]
    keys = [t["key"] for t in index]
    assert keys[0] == "primer" and {"catalogue", "grammar", "the ship", "tools"} <= set(keys)
    assert "standing orders" in keys and any(k.startswith("primer 3") for k in keys)
    contents = client.get("/api/library").json()
    assert contents["text"] == str(tools.library(world, "captain", "contents"))
    assert contents["reopen"] == "library(topic='contents')"
    for top in index:
        page = client.get("/api/library", params={"topic": top["key"]}).json()
        assert page["text"] == str(tools.library(world, "watcher", top["key"])), top["key"]
        assert not page["text"].startswith("The library has no topic"), top["key"]
        for sec in top["sections"]:
            got = client.get(
                "/api/library", params={"topic": top["key"], "section": sec["ask"]}
            ).json()
            assert " has no section " not in got["text"], (top["key"], sec)
            assert " sections of " not in got["text"].split("\n")[0], (top["key"], sec)
            assert got["text"] == str(tools.library(world, "watcher", top["key"], sec["ask"]))
    # find, across the whole library and within a topic, as the tool's find=
    found = client.get("/api/library", params={"find": "goose-wing"}).json()
    assert found["text"] == str(tools.library(world, "captain", "contents", find="goose-wing"))
    assert "paragraph" in found["text"] and found["reopen"] == "library(find='goose-wing')"
    inner = client.get("/api/library", params={"topic": "primer 3", "find": "reef"}).json()
    assert inner["text"].startswith("'reef' in primer 3")
    none = client.get("/api/library", params={"find": "zzyzx"}).json()
    assert none["text"].startswith("Nothing in the library matches")
    refused = client.get("/api/library", params={"topic": "the stars"}).json()
    assert refused["text"].startswith("The library has no topic 'the stars'")


def test_the_ship_papers_are_the_librarys_papers_topic_and_nothing_waits(client, world):
    """`/api/library/papers` (package 35; spec M5 §22): the ship's papers are the library's
    `papers` topic, the same pages the model's `library(topic='papers')` serves, each by
    handle with its keeper, its place and its last entry, read without a line in the log;
    the stores' pages are the words their queries answer at the order line, from the
    same stores; and nothing waits any more (the two entries of package 33d are gone)."""
    from freesail.agents import tools
    from freesail.ship.parts import cordage, ground_tackle

    n = len(world.log)
    data = client.get("/api/library/papers").json()
    assert len(world.log) == n, "reading the papers writes nothing"
    by = {p["handle"]: p for p in data["papers"]}
    assert list(by) == [
        "the sailmaker's account",
        "the manifest",
        "the purser's books",
        "the boatswain's store book",
        "the booms' list",
        "the establishment of ground tackle",
        "the epitome's table of the establishments",
        "the price list",
        "the news of the war",  # package 85
        "the private signals",  # package 71
        "the signal book",
        "the gunner's account",  # practice and resupply (between packages 72 and 73)
    ]
    assert by["the booms' list"]["lines"] == queries.booms_lines(world)
    # the place's knowledge (package 65, step 5; decision 59): the pane reads each paper
    # where the player's person stands; the sail room's from the quarterdeck says where it
    # is and shows no lines (before step 5 every paper's lines were served from anywhere)
    assert by["the sailmaker's account"]["here"] is False
    assert by["the sailmaker's account"]["lines"] == []
    assert by["the sailmaker's account"]["where"].startswith(
        "The sailmaker's account is kept in the sail room, with the sailmaker; go to the sail "
        "room to read it"
    )
    assert data["words"] == "Read on the quarterdeck: a paper kept elsewhere says where."
    assert by["the boatswain's store book"]["here"] is True
    assert by["the boatswain's store book"]["lines"] == cordage(world.ship).inventory_lines()
    assert by["the establishment of ground tackle"]["lines"] == ground_tackle(world.ship).describe()
    for handle, query in (
        ("the booms' list", "the booms"),
        ("the boatswain's store book", "the boatswain's store"),
        ("the establishment of ground tackle", "the ground tackle"),
    ):
        answered = world.submit(query)  # the same words at the order line
        assert answered.kind.startswith("query.")
        assert answered.text == "\n".join(by[handle]["lines"])
    assert world.submit("go to the sail room").kind == "person.moved"
    there = {p["handle"]: p for p in client.get("/api/library/papers").json()["papers"]}
    assert there["the sailmaker's account"]["lines"] == queries.sail_room_lines(world)
    assert there["the boatswain's store book"]["lines"] == []
    sail_room = there["the sailmaker's account"]["lines"]
    assert world.submit("the sail room").text == "\n".join(sail_room)
    assert world.submit("come on deck").kind == "captain.on_deck"
    for handle, query in (
        ("the booms' list", "the booms"),
        ("the boatswain's store book", "the boatswain's store"),
    ):
        answered = world.submit(query)  # the same words at the order line
        assert answered.kind.startswith("query.")
        assert answered.text == "\n".join(by[handle]["lines"])
    assert "kept by the sailmaker in the sail room" in by["the sailmaker's account"]["words"]
    # the purser keeps the manifest in a ship of war; the mate in a merchantman
    keeper = "purser" if world.people.find("the purser") is not None else "mate"
    assert f"kept by the {keeper} in the hold" in by["the manifest"]["words"]
    assert by["the manifest"]["ask"] == "library(topic='papers', section='the manifest')"
    # the same page the model reads, by handle
    page = tools.library(world, "watcher", "papers", section="manifest")
    assert page.splitlines()[1:] == by["the manifest"]["lines"]
    assert data["waiting"] == []
    point = Driver(World(seed=1))
    with PageClient(create_app(point)) as c:
        bare = c.get("/api/library/papers").json()
        assert bare["papers"] == [] and bare["words"] and bare["waiting"] == []


def watched_driver(**kw) -> Driver:
    """The frigate with the scripted watcher (sampled every glass and on notable lines),
    the clock running at 60x."""
    from freesail.ui.console import station_watcher

    world = world_for(SHIPS[0])
    station_watcher(world, "fake")
    driver = Driver(world, compression=60, **kw)
    driver.running = True
    return driver


def test_ease_on_station_eases_the_clock_on_a_sample_and_says_so():
    """`--ease-on-station` (package 33d; playtest 12, the owner's note 3): the scripted
    watcher's sample at the glass eases the clock to 1x, as an urgent line would; the log
    says so in a driver's line, routine and kept, which a replay writes again so the
    digests agree. Off, nothing eases and no line is written."""
    from freesail.api.session import ship_factory
    from freesail.core import replay

    off = watched_driver()
    off._run_ticks(1900)
    assert off.compression == 60 and off.world.clock.tick == 1900
    assert not [e for e in off.world.log.all() if e.kind == "driver.eased"]

    on = watched_driver(ease_on_station=True)
    assert on.state()["ease_on_station"] is True
    on._run_ticks(1900)
    world = on.world
    assert world.clock.tick == 1800, "eased at the glass, the rest of the batch not run"
    assert on.compression == 1.0
    eased = [e for e in world.log.all() if e.kind == "driver.eased"]
    assert len(eased) == 1
    line = eased[0]
    assert line.text == "Compression eased to 1x: the watcher is sampled."
    assert line.actor == "driver" and line.severity.value == "routine" and line.tick == 1800
    assert line.data == {
        "from": 60.0,
        "to": 1.0,
        "tick": 1800,
        "station": "watcher",
        "why": "sampled",
    }
    assert on.state()["eased"]["why"] == "station"
    # the line is the driver's (World.record_driver): in the inputs, so a replay makes it
    assert any(i.get("line", {}).get("kind") == "driver.eased" for i in world.inputs)
    world.run(30)
    copy = replay.replay(world.save(), ship_factory)
    assert copy.log.digest() == world.log.digest()
    # at 1x it does not ease again, and the player's speed clears the notice
    on.set_compression(60)
    assert "eased" not in on.state()


def test_ease_on_station_when_a_station_speaks_and_the_option_by_the_driver(tmp_path):
    """A question put to the watcher is answered on the order; the answer eases the clock
    (its turn opening, `sampled`, comes first). The instruments' option is the driver's
    action `ease_on_station`, and the state says it only when it is on."""
    driver = watched_driver()
    with PageClient(create_app(driver)) as client:
        driver.running = True
        assert "ease_on_station" not in client.get("/api/state").json()["driver"]
        r = client.post("/api/driver", json={"action": "ease_on_station", "value": True})
        assert r.json()["ease_on_station"] is True
        driver.running = True
        client.post("/api/order", json={"text": "ask the watcher how the sails are drawing"})
        assert driver.compression == 1.0
        lines = [e for e in driver.world.log.all() if e.kind == "driver.eased"]
        assert len(lines) == 1 and lines[0].text.startswith("Compression eased to 1x: the watcher")
        r = client.post("/api/driver", json={"action": "ease_on_station", "value": "off"})
        assert "ease_on_station" not in r.json()
        client.post("/api/driver", json={"action": "time", "value": 60})
        driver.running = True
        client.post("/api/order", json={"text": "ask the watcher how the sails are drawing"})
        assert driver.compression == 60.0


def test_the_server_takes_the_ease_on_station_flag():
    """`--ease-on-station` on the command line reaches the driver (`main`; the flags in
    `server_parser` since package 59, which the harbour's launcher takes too)."""
    import inspect

    from freesail.ui import server

    assert server.server_parser().parse_args(["--ease-on-station"]).ease_on_station
    src = inspect.getsource(server.main)
    assert "ease_on_station=args.ease_on_station" in src


def test_the_chart_block_is_unchanged_by_the_zoom():
    """Zoom and pan are the client's (package 33d): `/api/chart` is the chart block as
    package 32 made it, the same keys and the same coast."""
    from freesail.ui.server import build_world

    world = build_world(server_args(scenario="data/scenarios/gate-5b-passage.yaml"))
    with PageClient(create_app(Driver(world))) as client:
        chart = client.get("/api/chart").json()
    assert set(chart) == set(queries.chart_block(world))
    assert {"region", "title", "bounds", "coast", "features"} <= set(chart)
    assert chart["coast"] == json.loads(json.dumps(queries.chart_block(world)["coast"]))


def test_the_client_has_the_shelf(client):
    """The page carries the hint line, the library pane and its script, the option and the
    map's buttons; the pop-out window is served beside it."""
    page = client.get("/").text
    for needle in ('id="hint"', 'id="library-panel"', "library.js", 'id="opt-ease-on-station"'):
        assert needle in page, needle
    assert 'id="btn-map-centre"' in page and 'id="btn-map-fit"' in page
    pop = client.get("/client/library.html")
    assert pop.status_code == 200 and "library.js" in pop.text
    assert client.get("/client/library.js").status_code == 200


# -- package 37n: the player's pencil on the chart -------------------------------------------

LINE = {"kind": "line", "points": [{"lat": 49.95, "lon": -5.2}, {"lat": 50.0, "lon": -5.1}]}
RING = {"kind": "ring", "points": [{"lat": 49.97, "lon": -5.18}], "radius_m": 1852.0}
NOTE = {"kind": "note", "points": [{"lat": 49.96, "lon": -5.15}], "text": "  the Manacles?  "}


def test_truth_7_841_a_picture_not_drawn_within_the_wait_is_answered_in_words_in_its_place():
    """Truth 7-841 (package 128, step 3; the lead's word of 11 December): a picture that is
    not drawn within the wait the game gives it is answered in words in the picture's place,
    and that wait is five seconds (`pictures.PAINT_WAIT_S`). No test held the wait: a copy of
    the game with it at half a millisecond passed the suite.

    Restated at the merge of package 135's second step, which took the easel away: a picture
    was drawn by the game's open page and waited for there ("The open page did not send its
    picture within 5 seconds"); it is drawn now by the server's own painter in a browser of
    its own (`freesail.ui.painter.Painter`), and the wait is the one the painter hands its
    canvas. Held here with a canvas of the test's own, which keeps the wait it is given, so
    that no machine's five seconds are spent or judged: the painter waits five seconds and
    no other figure; what the canvas says of a picture it did not draw is given in the
    picture's place, word for word; and a canvas that draws is given the same wait and its
    picture is the answer. (What the real browser says when its page stops answering is its
    own and held in tests/test_painter.py, with a wait of that test's.)"""
    from messages_api import Canvas, png

    from freesail.agents import pictures as P
    from freesail.ui.painter import Painter

    assert P.PAINT_WAIT_S == 5.0
    waits: list[float] = []
    late = "The painter's page did not draw it in time (said by this test's canvas)"

    class Late:
        """A canvas that never draws within the wait, and says so."""

        def wants_chart(self, key: str) -> bool:
            return False

        def draw(self, request, wait_s: float) -> str:
            waits.append(wait_s)
            return late

        def close(self) -> None:
            pass

    class Draws(Canvas):
        def draw(self, request, wait_s: float):
            waits.append(wait_s)
            return super().draw(request, wait_s)

    driver = Driver(world_for(SHIPS[0]))
    painter = Painter(canvas=Late())
    assert painter.wait_s == 5.0  # the game's own figure, when none is given
    P.set_painter(driver.world, painter)
    with driver.lock:
        said = P.paint(driver.world, P.SHIP, "90")
    assert said == late and waits == [5.0]
    assert painter._kept == {}  # nothing is kept of a picture not drawn
    # a canvas that draws: the same five seconds handed to it, and the picture the answer
    painter.canvas = Draws(6, 5)
    with driver.lock:
        picture = P.paint(driver.world, P.SHIP, "90")
    assert waits == [5.0, 5.0]
    assert isinstance(picture, P.Picture) and picture.view == P.SHIP
    assert picture.data == png(6, 5) and painter.get(picture.id) is picture


def test_the_marks_are_laid_listed_and_rubbed_out():
    """A line, a ring and a note go to the server, come back with their ids on the hello
    and on the socket, and are rubbed out one by one or all together; nothing of them is in
    the log, the journal, the inputs or the snapshot, and the game's digest does not move."""
    world = world_for(SHIPS[0])
    digest = world.log.digest()
    with PageClient(create_app(Driver(world))) as client:
        with client.websocket_connect("/ws") as ws:
            assert receive_json(ws)["marks"] == []
            first = client.post("/api/marks", json=LINE).json()
            assert first["id"] == "m1" and first["points"] == LINE["points"]
            for _ in range(200):
                pushed = receive_json(ws)
                if pushed["type"] == "marks":
                    break
            else:
                raise AssertionError("the marks were not pushed in 200 messages")
            assert [m["id"] for m in pushed["marks"]] == ["m1"]
        assert client.post("/api/marks", json=RING).json()["radius_m"] == 1852.0
        assert client.post("/api/marks", json=NOTE).json()["text"] == "the Manacles?"
        marks = client.get("/api/marks").json()["marks"]
        assert [m["kind"] for m in marks] == ["line", "ring", "note"]
        assert [m["id"] for m in marks] == ["m1", "m2", "m3"]
        with client.websocket_connect("/ws") as ws:
            assert [m["id"] for m in receive_json(ws)["marks"]] == ["m1", "m2", "m3"]
        snap = client.get("/api/state").json()
        assert "chart_marks" not in snap and "Manacles" not in json.dumps(snap)
        assert client.delete("/api/marks/m2").json()["marks"][1]["id"] == "m3"
        assert client.delete("/api/marks/m2").status_code == 404
        assert client.post("/api/marks", json=RING).json()["id"] == "m4"  # never reused
        assert client.delete("/api/marks").json() == {"marks": []}
    assert world.log.digest() == digest
    assert not world.journal and not world.inputs
    assert all("Manacles" not in e.text for e in world.log.all())


@pytest.mark.parametrize(
    "bad",
    [
        {"kind": "arrow", "points": [{"x": 0, "y": 0}]},
        {"kind": "line", "points": [{"lat": 50, "lon": -5}]},
        {"kind": "line", "points": [{"lat": 50, "lon": -5}, {"x": 0, "y": 0}]},
        {"kind": "ring", "points": [{"x": 0, "y": 0}], "radius_m": -3},
        {"kind": "ring", "points": [{"x": 0, "y": 0}]},
        {"kind": "note", "points": [{"x": 0, "y": 0}], "text": "   "},
        {"kind": "note", "points": [{"x": "NaN", "y": 0}], "text": "here"},
        {"kind": "note", "points": [{"lat": 95, "lon": 0}], "text": "here"},
    ],
)
def test_a_mark_that_does_not_read_is_refused_in_words(client, bad):
    r = client.post("/api/marks", json=bad)
    assert r.status_code == 400 and r.json()["detail"]
    assert client.get("/api/marks").json() == {"marks": []}


@pytest.mark.parametrize("checkpoint", [True, False], ids=["checkpoint", "replay"])
def test_the_marks_are_saved_and_loaded_with_the_game(tmp_path, checkpoint):
    """The marks are in the save the server writes (and in the download), and come back
    when the server takes the save up, whether from its checkpoint or by a replay; the
    replay itself makes none, and the loaded game's digest is the saved game's."""
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.ui.server import build_world

    world = world_for(SHIPS[0])
    with PageClient(create_app(Driver(world))) as client:
        for mark in (LINE, RING, NOTE):
            client.post("/api/marks", json=mark)
        client.post("/api/driver", json={"action": "tick", "value": 30})
        assert len(client.get("/api/save").json()["chart_marks"]) == 3
    path = replay.save_to_file(world, tmp_path / "pencil.json", checkpoint=checkpoint)
    saved = json.loads(path.read_text())
    assert [m["id"] for m in saved["chart_marks"]] == ["m1", "m2", "m3"]
    assert not replay.replay(saved, ship_factory).chart_marks  # a replay makes none of them
    loaded = build_world(server_args(load=str(path)))
    assert loaded.loaded_from == ("checkpoint" if checkpoint else "replay")
    assert loaded.chart_marks == saved["chart_marks"]
    assert loaded.log.digest() == world.log.digest()
    with PageClient(create_app(Driver(loaded))) as client:
        assert client.post("/api/marks", json=LINE).json()["id"] == "m4"


def test_the_client_has_the_charts_tools(client):
    """The map's buttons, the list of marks and its inputs are on the page; the chart's
    script carries the rose, the pencil and the bearings' clean-up."""
    page = client.get("/").text
    for needle in (
        'id="btn-map-rose"',
        'data-tool="line"',
        'data-tool="ring"',
        'data-tool="note"',
        'id="marks-pane"',
        'id="mark-note-text"',
        'id="mark-ring-nm"',
    ):
        assert needle in page, needle
    script = client.get("/client/map.js").text
    for needle in ("drawRose", "drawMarks", "bearingsShown", "BEARING_FULL_S", "BEARING_DROP_S"):
        assert needle in script, needle


def test_the_driver_sends_the_followed_hulls_lines_to_the_pages_after_follow():
    """The console's finding of 2026-10-31 at the browser's driver: the pages' log is
    the followed hull's, so an order given after `follow` reaches them."""
    from tests.test_observer import observed_world

    w, _ = observed_world()
    d = Driver(w)
    got: list[dict] = []
    d._listeners.append(got.append)
    d.follow("Medusa")
    d.submit("set the royals")
    texts = [m["event"]["text"] for m in got if m.get("type") == "event"]
    assert "Order: set the royals." in texts


# ---------------------------------------------------------------------------
# The two starts of the one server: `python -m freesail` and `python -m freesail.ui.server`
# ---------------------------------------------------------------------------


def _flags_read(module: Any) -> set[str]:
    """The command line's flags a module's `main` reads (`args.<name>`)."""
    import ast
    import inspect
    import textwrap

    tree = ast.parse(textwrap.dedent(inspect.getsource(module.main)))
    return {
        n.attr
        for n in ast.walk(tree)
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "args"
    }


def test_the_launcher_reads_every_flag_the_servers_own_start_reads():
    """Both starts take the one parser (`server_parser`), so the harbour's launcher takes every
    flag of the server's: one it does not read is taken without a word and does nothing (step 9's
    `--picture webgl`, dropped so at 9ee2b444; and the sails' keys' `--follow` before it)."""
    import freesail.__main__ as launcher
    from freesail.ui import server

    dropped = _flags_read(server) - _flags_read(launcher)
    assert not dropped, f"the launcher takes and drops: {sorted(dropped)}"


@pytest.mark.parametrize(
    "given, webgl, orbit",
    [
        ([], False, False),
        (["--picture", "webgl"], True, False),
        (["--picture", "orbit"], True, True),
    ],
)
def test_the_launchers_picture_reaches_the_painter(tmp_path, monkeypatch, given, webgl, orbit):
    """A player starts the game with `python -m freesail --picture webgl`: the painter a model's
    picture is drawn by is told so, and today's picture stays the default (step 9)."""
    import uvicorn

    import freesail.__main__ as launcher

    ran: list[Any] = []
    monkeypatch.setattr(uvicorn, "run", lambda app, **kw: ran.append(app))
    monkeypatch.setenv("FREESAIL_SETTINGS", str(tmp_path / "settings.yaml"))
    monkeypatch.chdir(ROOT)
    assert launcher.main(["--no-browser", "--port", "0", *given]) == 0
    (app,) = ran
    assert app.state.painter.gl is webgl
    assert bool(app.state.painter.orbit) is orbit
