"""The harbour (package 59; spec M7b §21d, §21e; `freesail/ui/harbour.py`,
`client/harbour.html` and `harbour.js`): the launcher as a page of the game's own server.

On FastAPI's `TestClient`: the game page leads to the harbour while no game is in play; the
catalogue; a game started from the page's choices by the server's own `prepare_game` and
taken up in place (one server, the harbour still at its path); the scenario maker's
read, proof (the loader's refusal in the form's words) and save in the player's place; the
desktop client's entries shown first and written on the word; the settings kept without a
key. On a live server: the API door and the local runner started as the server's
subprocesses, one seated and stopped (its station released), one that dies and says so.
In the browser the tests drive (the pre-installed Chromium through Playwright): a game
started with a seat and a director's brief, and the owner's four scenarios read into the
maker's form and written again byte for byte.

The model names are made up; the settings, the records, the saves and the client's file
go to a temporary directory.
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from urllib.parse import urlsplit

import pytest
import yaml

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from own_page import GAME_IN_THE_PAGE, PAGE_OPEN_MS, PageClient, close_served  # noqa: E402

from freesail import settings as S  # noqa: E402
from freesail.core.world import Scenario, World  # noqa: E402
from freesail.ui.harbour import Harbour  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ROOT / "data" / "scenarios"
THE_FOUR = ("smack-falmouth", "lugger-roscoff", "directed-passage", "dispatches-falmouth")
PLACEHOLDER = "placeholder-model-for-the-harbour"  # no model is named here


class Port:
    """A harbour on a world with no game yet, as `py -m freesail` starts one."""

    def __init__(self, tmp: Path, settings: dict[str, Any] | None = None):
        self.tmp = tmp
        self.settings_path = tmp / "player" / "settings.yaml"
        s = S.load_settings(self.settings_path)
        s["places"]["desktop_config"] = str(tmp / "Claude" / "claude_desktop_config.json")
        for k, v in (settings or {}).items():
            s[k] = S._merge(s[k], v)
        S.save_settings(s, self.settings_path)
        self.driver = Driver(World(seed=1805, scenario=Scenario()))
        self.records = tmp / "consent"
        self.harbour = Harbour(
            self.driver,
            settings_path=self.settings_path,
            consent_records=self.records,
            saves_dir=tmp / "saves",
            started=False,
        )
        self.app = create_app(
            self.driver,
            harbour=self.harbour,
            consent_records=self.records,
            saves_dir=tmp / "saves",
        )

    @property
    def place(self) -> Path:
        return self.settings_path.parent / "scenarios"


@pytest.fixture
def port(tmp_path):
    return Port(tmp_path)


@pytest.fixture
def client(port):
    with PageClient(port.app) as c:
        yield c


# ---------------------------------------------------------------------------
# The page, the catalogue and a game started
# ---------------------------------------------------------------------------


def test_with_no_game_the_game_page_leads_to_the_harbour(client):
    r = client.get("/", follow_redirects=False)
    assert r.status_code == 307 and r.headers["location"] == "/harbour"
    page = client.get("/harbour")
    assert page.status_code == 200 and "scenario maker" in page.text
    assert "/client/harbour.js" in page.text
    state = client.get("/api/harbour/state").json()
    assert state["game"]["started"] is False and state["doors"] == []


def test_the_catalogue_lists_the_scenarios_ships_seats_stations_briefs_and_ports(client):
    cat = client.get("/api/harbour/catalogue").json()
    paths = {s["path"] for s in cat["scenarios"]}
    assert {f"data/scenarios/{n}.yaml" for n in THE_FOUR} <= paths
    assert "data/ships/smack.yaml" in cat["ships"] and "director" in cat["seats"]
    assert {"captain", "officer", "director"} <= set(cat["stations"])
    assert {"quiet-passage", "dispatches"} <= set(cat["briefs"])
    falmouth = next(p for p in cat["ports"] if p["id"] == "falmouth")
    assert falmouth["road"] == "Carrick Road" and falmouth["region"] == "channel-west"
    assert "data/standing_orders/starter.orders" in cat["books"]


def test_the_scenarios_stand_on_their_shelves_and_the_boats_are_no_ship_to_start_in(port, client):
    """Package 96b, step 1 (docs/design/Design-Harbour.md §3.2): the catalogue gives each
    scenario its shelf and its sentence in the shelves' order, the player's own first; the
    gates' and the tests' scenarios on a shelf marked hidden; a scenario of the game that
    the shelves' file does not name on the last shelf, shown; the ship's boats out of the
    ships offered for a bare start."""
    port.place.mkdir(parents=True, exist_ok=True)
    (port.place / "mine.yaml").write_text("name: A passage of mine\n", encoding="utf-8")
    cat = client.get("/api/harbour/catalogue").json()
    by_id = {s["id"]: s for s in cat["shelves"]}
    assert [s["id"] for s in cat["shelves"]][:3] == ["yours", "first", "lessons"]
    assert by_id["tests"]["hidden"] is True
    assert not any(s["hidden"] for s in cat["shelves"] if s["id"] != "tests")
    assert "unsorted" not in by_id  # every scenario of the game is named on a shelf
    entries = {Path(s["path"]).stem: s for s in cat["scenarios"]}
    assert entries["mine"]["shelf"] == "yours" and entries["mine"]["own"] is True
    assert cat["scenarios"][0]["path"].endswith("mine.yaml")
    assert entries["gate-4c-day"]["shelf"] == "tests"
    assert entries["squadron"]["shelf"] == "tests" and entries["tender"]["shelf"] == "tests"
    assert entries["first-action"]["shelf"] == "actions" and entries["first-action"]["says"]
    lessons = [Path(s["path"]).stem for s in cat["scenarios"] if s["shelf"] == "lessons"]
    assert lessons == ["lesson-landfall", "lesson-reckoning", "lesson-falmouth", "lesson-lee-shore"]
    assert [s["order"] for s in cat["scenarios"]] == list(range(len(cat["scenarios"])))
    # the boats are carried by the ships, and are not ships to start in
    assert "data/ships/frigate-36.yaml" in cat["ships"]
    assert not [s for s in cat["ships"] if "boat-" in s]
    # a scenario the file does not name is never hidden: the last shelf, shown
    shelved = port.harbour._shelve(
        [
            {"path": "data/scenarios/a-new-one.yaml", "name": "A new one", "own": False},
            {"path": "data/scenarios/gate-4c-day.yaml", "name": "The gate's day", "own": False},
        ]
    )
    assert [s["id"] for s in shelved] == ["tests", "unsorted"]
    assert shelved[-1]["hidden"] is False


def test_the_first_game_is_the_primers_chapter_7_and_its_log_is_the_bare_ships(client):
    """Package 96b, step 2 (docs/design/Design-Harbour.md §3.3): the first panel's game is
    the scenario "A first passage", the primer's chapter 7 made startable from the page.
    The chapter's own command is a bare frigate with `--seed 7 --wind 0,15 --heading 293`;
    the scenario gives the same log line for line through all five of the chapter's
    frigate blocks, typed as the chapter has them (an hour and a quarter: plain sail and
    the braces, the tack, the wear and the rest), but for the opening line, which carries
    the scenario's name where the bare ship's says "Open water"."""
    import re

    from freesail.api.session import make_world
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    cat = client.get("/api/harbour/catalogue").json()
    first = cat["first_game"]
    assert first["path"] == "data/scenarios/first-passage.yaml"
    assert first["name"] == "A first passage" and len(first["says"]) == 3
    entry = next(s for s in cat["scenarios"] if s["path"] == first["path"])
    assert entry["shelf"] == "first" and cat["scenarios"][0] == entry
    reckoning = next(s for s in cat["scenarios"] if s["path"].endswith("lesson-reckoning.yaml"))
    assert reckoning["seat"] == "officer" and entry["seat"] == ""

    bare = Scenario()
    bare.wind_from_deg, bare.wind_speed_kn, bare.ship_heading_deg = 0.0, 15.0, 293.0
    a = make_world(7, "data/ships/frigate-36.yaml", bare)
    sf = load_scenario(SCENARIOS / "first-passage.yaml")
    assert sf.seed == 7 and not sf.standing_orders and not sf.orders
    b = make_scenario_world(sf)
    begin(b, sf)
    chapter = (ROOT / "docs" / "primer" / "07-a-first-passage.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```orders frigate[^\n]*\n(.*?)```", chapter, re.S)[:5]
    assert len(blocks) == 5
    given = 0
    for block in blocks:
        for line in (ln.strip() for ln in block.strip().splitlines()):
            if not line or line.startswith("#") or line == "state":
                continue
            ticks = re.fullmatch(r"tick (\d+)", line)
            for w in (a, b):
                if ticks:
                    w.run(int(ticks.group(1)))
                else:
                    w.submit(line)
            given += 1
    assert given > 20 and a.clock.tick == b.clock.tick > 4000
    la = [(e.tick, e.kind, e.text) for e in a.log]
    lb = [(e.tick, e.kind, e.text) for e in b.log]
    assert la[0][2].startswith("Open water.") and lb[0][2].startswith("A first passage.")
    assert la[0][2].split(". ", 1)[1] == lb[0][2].split(". ", 1)[1]
    assert la[1:] == lb[1:] and len(la) > 150


def test_the_state_lists_the_saves_by_name_newest_first_and_opens_none(port, client):
    saves = port.tmp / "saves"
    saves.mkdir(parents=True, exist_ok=True)
    (saves / "older.json").write_text("not a save: its name alone is listed", encoding="utf-8")
    (saves / "newer.json").write_text("{}", encoding="utf-8")
    os.utime(saves / "older.json", (1_700_000_000, 1_700_000_000))
    (saves / "newer.checkpoint").write_text("", encoding="utf-8")
    (saves / "notes.txt").write_text("", encoding="utf-8")
    state = client.get("/api/harbour/state").json()["saves"]
    assert state["place"] == str(saves.resolve())
    assert [s["name"] for s in state["saves"]] == ["newer", "older"]
    assert state["saves"][1]["written"].startswith("2023-11-1")


def test_a_scenario_says_what_it_is_before_it_is_started_and_who_may_be_gone_aboard(client):
    """Package 96b, step 3: the page asks what a scenario is before the start: its own
    lines as a driver prints them (the file's path left out), and the other ships with a
    captain of their own, which the player may be aboard from the first minute."""
    r = client.get("/api/harbour/scenario", params={"path": "data/scenarios/tender.yaml"}).json()
    assert r["lines"][0] == "Scenario: The tender, Torbay for Plymouth and home."
    assert any(ln.startswith("She starts at") for ln in r["lines"]) and r["refusal"] == ""
    assert r["aboard"] == ["Raven"]
    first = client.get(
        "/api/harbour/scenario", params={"path": "data/scenarios/first-passage.yaml"}
    ).json()
    assert first["aboard"] == [] and first["lines"] == ["Scenario: A first passage."]


def test_a_game_is_started_aboard_another_ship_and_a_bare_ship_with_her_wind_and_heading(
    port, client
):
    """Package 96b, step 3: what the command line alone could say (`--ship NAME`, `--wind`,
    `--heading`) said from the page's start; each refused in words when it is not so."""
    r = client.post(
        "/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml", "aboard": "Raven"}
    )
    assert r.status_code == 200, r.text
    assert "Following the Raven." in r.json()["lines"]
    assert r.json()["game"]["chosen"]["aboard"] == "Raven"
    with port.driver.lock:
        assert port.driver.world.followed_words == "Raven"
    r = client.post(
        "/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml", "aboard": "Nobody"}
    )
    assert r.status_code == 400 and "Nobody" in r.json()["detail"]
    # a bare ship with the primer's chapter 7 wind and heading
    r = client.post(
        "/api/harbour/start",
        json={"ship": "data/ships/frigate-36.yaml", "seed": 7, "wind": "0, 15", "heading": "293"},
    )
    assert r.status_code == 200, r.text
    with port.driver.lock:
        opening = next(e.text for e in port.driver.world.log if e.kind == "world.start")
    assert opening == "Open water. Wind N, 15 knots, a moderate breeze. Heading WNW (293°)."
    for bad in ({"wind": "north"}, {"wind": "400,15"}, {"wind": "10"}, {"heading": "999"}):
        r = client.post("/api/harbour/start", json={"ship": "data/ships/cutter.yaml", **bad})
        assert r.status_code == 400, (bad, r.text)
        assert "wind" in r.json()["detail"] or "heading" in r.json()["detail"]


def test_the_catalogue_gives_each_kind_her_file_fit_and_roles_and_each_file_her_fits(client):
    """Package 96b, step 5: what the ship's card fills its blanks from, the game's own
    (`world.ships.description`, each ship file's `armament`): nothing invented by the page."""
    cat = client.get("/api/harbour/catalogue").json()
    kinds = {k["id"]: k for k in cat["kinds"]}
    assert list(kinds) == cat["descriptions"]
    revenue = kinds["revenue cutter"]
    assert revenue["file"] == "data/ships/cutter.yaml" and revenue["fit"] == "long guns"
    assert revenue["roles"] == ["revenue"] and "cutter" in revenue["rig"]
    assert kinds["merchant brig"]["roles"] == ["merchant", "packet", "indiaman"]
    assert kinds["sixty-four"]["roles"] == []  # her file gives her kind none
    cutter = cat["fits"]["data/ships/cutter.yaml"]
    # each fit, and the other way it may be had of a ship whose file lists sweeps (package 90, A7;
    # old: the two fits alone)
    others = ["carronades, without sweeps", "long guns, without sweeps", "unarmed, with sweeps"]
    assert cutter == {"fits": ["carronades", "long guns", *others], "default": "carronades"}
    assert len(cat["fits"]["data/ships/seventy-four.yaml"]["fits"]) == 3
    assert set(cat["fits"]) == set(cat["ships"])  # every ship offered, and no boat
    # step 7: each ship's wardroom posts, and the signal books there are
    posts = cat["posts"]["data/ships/frigate-36.yaml"]
    assert posts[:2] == ["captain", "first lieutenant"] and "master" in posts
    assert cat["posts"]["data/ships/privateer-schooner.yaml"] == []  # no wardroom file
    assert {"britain", "france"} <= set(cat["signal_books"]) and "basic" not in cat["signal_books"]
    # step 6: what a squadron's card chooses from, the game's own
    assert cat["squadrons"] == {
        "kinds": ["squadron", "convoy"],
        "formations": ["line ahead", "line abreast", "order of sailing", "close order"],
        "books": ["blockade", "convoy", "squadron"],
        "player": "the ship",
    }


def test_the_proof_says_a_fit_her_kind_has_not_and_a_heading_read_by_nothing(client):
    """Package 96b, step 5 (the design's traps 4 and 5): the loader takes another ship's
    fit unchecked and refuses her only when she is promoted, and reads her heading
    nowhere; the maker's proof says both, and proves the scenario as the game does."""
    fields = client.get(
        "/api/harbour/scenario", params={"path": "data/scenarios/first-action.yaml"}
    ).json()["fields"]
    r = client.post("/api/harbour/scenario/prove", json={"fields": fields})

    def of_ships(lines):  # the proof's lines on the ships (step 8 added others)
        return [ln for ln in lines if "To know" in ln and ("fit" in ln or "heading" in ln)]

    assert r.status_code == 200 and not of_ships(r.json()["lines"])
    fields["ships"][0]["fit"] = "forty carronades"
    fields["ships"][0]["heading_deg"] = 90
    r = client.post("/api/harbour/scenario/prove", json={"fields": fields})
    assert r.status_code == 200, r.text
    said = of_ships(r.json()["lines"])
    assert len(said) == 2 and "forty carronades" in said[0] and "is none of her file's" in said[0]
    assert "heading is read by nothing" in said[1]
    fields["ships"][0]["fit"] = "unarmed"
    del fields["ships"][0]["heading_deg"]
    r = client.post("/api/harbour/scenario/prove", json={"fields": fields})
    assert not of_ships(r.json()["lines"])


def test_the_keys_the_proof_takes_for_the_loaders_are_the_keys_the_loader_reads():
    """Package 96b, step 8: the maker's proof says of a key the loader does not read that it
    does nothing. The page's server keeps the loader's keys as a list (it may not change
    the loader); this holds the list to the loader's own source, every key it asks its
    file for, so that a key the loader learns to read is not said to be read by nothing."""
    import re

    from freesail.ui.harbour import LOADER_KEYS

    source = (ROOT / "freesail" / "world" / "scenarios.py").read_text(encoding="utf-8")
    body = source[source.index("def load_scenario(") : source.index("STATION_HOLDERS = (")]
    asked = set(re.findall(r'(?<![a-z_])raw\.get\("([a-z_]+)"', body))
    asked |= set(re.findall(r'raw\["([a-z_]+)"\]', body))
    asked |= set(re.findall(r'"([a-z_]+)" in raw\b', body))
    assert asked == set(LOADER_KEYS), sorted(asked ^ set(LOADER_KEYS))


def test_the_proof_says_what_the_game_reads_nowhere_and_the_year_that_is_not_1805(client):
    """Package 96b, step 8 (the design's traps 1, 2, 3 and 6)."""
    fields = client.get(
        "/api/harbour/scenario", params={"path": "data/scenarios/the-faro.yaml"}
    ).json()["fields"]
    fields["weather_bund"] = "seasonal"  # a key misspelt
    fields["stations"] = {"captain": "model", "officer": "player"}
    r = client.post("/api/harbour/scenario/prove", json={"fields": fields})
    assert r.status_code == 200, r.text
    said = [ln.strip() for ln in r.json()["lines"] if "To know" in ln]
    assert any("'weather_bund' is no key the game reads" in ln for ln in said)
    assert any(
        "the chart's year and the almanac in her papers are read by nothing" in ln for ln in said
    )
    assert any("'model' and 'rules' (captain) seat nobody" in ln for ln in said)
    assert any(
        "she begins in 1808" in ln and "the wars are those of June 1805" in ln for ln in said
    )
    cat = client.get("/api/harbour/catalogue").json()
    years = {Path(s["path"]).stem: s["year"] for s in cat["scenarios"]}
    assert years["the-faro"] == 1808 and years["tarragona"] == 1809
    assert years["first-action"] == 1805 and years["first-passage"] is None


def test_the_systems_and_the_ports_state_are_read_as_words_and_refused_in_words(client):
    """Package 96b, step 8 (the design's §2.5): the two blocks offered as the file's own
    words. A scenario's systems and its ports' state come to the page as text; text sent
    back is read into the fields before the proof (only the blocks sent), and words that
    are no YAML, or not of the block's shape, are refused in words; what a system may say
    is the loader's to refuse, as ever."""
    read = client.get(
        "/api/harbour/scenario", params={"path": "data/scenarios/blockade.yaml"}
    ).json()
    fields, blocks = read["fields"], read["blocks"]
    # the blockade's ports are a list: the box holds it as the mapping it means, each port
    # with nothing said of it, so that a state added there keeps the other ports
    assert blocks["ports"] == "brest: {}\nfalmouth: {}\nplymouth: {}\ntorbay: {}\n"
    assert "name: the low" in blocks["systems"]

    def prove(**sent):
        return client.post(
            "/api/harbour/scenario/prove",
            json={"fields": fields, "source": read["path"], "blocks": sent},
        )

    assert prove().json()["text"] == read["text"]  # nothing sent: the file as it was
    assert prove(systems=blocks["systems"]).json()["text"] == read["text"]  # the same words
    renamed = prove(systems=blocks["systems"].replace("the low", "the deep low"))
    assert renamed.status_code == 200 and "the deep low (low" in "\n".join(renamed.json()["lines"])
    none = prove(systems="")
    assert none.status_code == 400 and "pinned sky" in none.json()["detail"]  # the loader's
    for words, why in (
        ("- name: [", "could not be read"),
        ("name: the low", "are a list"),
        ("- {name: a low, kind: typhoon, track: []}", "typhoon"),
    ):
        r = prove(systems=words)
        assert r.status_code == 400 and why in r.json()["detail"], (words, r.text)
    state = prove(
        ports="brest:\n  closed_to: [britain]\n  news: ['The fleet is in.']\nfalmouth: {}\n"
    )
    assert state.status_code == 200, state.text
    assert "The ports: brest, falmouth." in state.json()["lines"]
    assert "closed_to: [britain]" in state.json()["text"]
    assert prove(ports="- brest").status_code == 400
    assert prove(tides="x").status_code == 400
    # a port closed in the box as it came up: the other ports are still in play
    closed = prove(ports=blocks["ports"].replace("brest: {}", "brest: {closed_to: [britain]}"))
    assert "The ports: brest, falmouth, plymouth, torbay." in closed.json()["lines"]


def test_a_box_of_the_files_words_takes_no_anchor_no_alias_and_no_more_than_its_length(
    port, client, monkeypatch
):
    """Package 96b, the final list, item 1 (the whole-page reader's finding): 574 bytes of
    nested YAML aliases in the ports' box held the server at full CPU and gigabytes. The
    box's words take no anchor and no alias, and no more than their length: refused in
    words by the text's tokens before anything is loaded (the loader is never called), at
    the proof and at the save; words with none pass as before."""
    import yaml as yaml_mod

    fields = client.get(
        "/api/harbour/scenario", params={"path": "data/scenarios/blockade.yaml"}
    ).json()["fields"]
    bomb = "a: &a [x, x, x, x, x, x, x, x, x]\nb: &b [*a, *a, *a, *a, *a, *a, *a, *a, *a]\n"
    bomb += "c: &c [*b, *b, *b, *b, *b, *b, *b, *b, *b]\nbrest: {news: *c}\n"
    # A Harbour begins reading the ships' fits on a thread as it is built (`Harbour.fits`,
    # every ship's file, each longer than a box may be), and a loader patched while that
    # thread reads is given their texts. Wait for it first, so that what the loader is
    # given below is the box's words alone, whichever test this process ran before (the
    # test failed where it ran first in its worker: the cloud's run 147).
    port.harbour.fits()
    loads: list[str] = []
    real = yaml_mod.safe_load
    monkeypatch.setattr(yaml_mod, "safe_load", lambda text: loads.append(str(text)) or real(text))
    started = time.monotonic()
    for route, body in (
        ("/api/harbour/scenario/prove", {"fields": fields, "blocks": {"ports": bomb}}),
        ("/api/harbour/scenario", {"fields": fields, "blocks": {"ports": bomb}, "name": "bomb"}),
        (
            "/api/harbour/scenario/prove",
            {"fields": fields, "blocks": {"systems": "- &s {name: a}"}},
        ),
        ("/api/harbour/scenario/prove", {"fields": fields, "blocks": {"ports": "x: 1\n" * 5000}}),
    ):
        r = client.post(route, json=body)
        assert r.status_code == 400, (route, r.text[:200])
        why = r.json()["detail"]
        assert "an anchor or an alias (& or *)" in why or "at most" in why, why
    assert time.monotonic() - started < 5.0
    assert not [text for text in loads if "&" in text or len(text) > 20_000]
    assert not (port.place / "bomb.yaml").exists()
    ok = client.post(
        "/api/harbour/scenario/prove",
        json={"fields": fields, "blocks": {"ports": "brest: {news: ['R & R, *as ever*']}\n"}},
    )
    assert ok.status_code == 200, ok.text  # the signs within a quoted word are words


def test_the_proof_says_a_port_leaned_on_that_is_not_in_play(client):
    """The final list, item 2: the ports in play named, and a port a ship is leaving or a
    price list aboard not among them, said at the proof."""
    fields = client.get(
        "/api/harbour/scenario", params={"path": "data/scenarios/merchant-passage.yaml"}
    ).json()["fields"]
    r = client.post("/api/harbour/scenario/prove", json={"fields": fields})
    assert not [ln for ln in r.json()["lines"] if "ports in play" in ln or "port in play" in ln]
    fields["ports"] = ["brest"]
    fields["ships"][0]["departing"] = "plymouth"
    r = client.post("/api/harbour/scenario/prove", json={"fields": fields})
    said = [ln.strip() for ln in r.json().get("lines", []) if "To know" in ln]
    if r.status_code == 200:
        assert any("is leaving plymouth, which is not among the ports in play" in ln for ln in said)
        assert any("the price list of falmouth is aboard" in ln for ln in said)
    else:  # the game's own refusal of the port she leaves comes first, in its words
        assert "plymouth" in r.json()["detail"].lower()
        warned = port_warnings(fields)
        assert any("is leaving plymouth" in ln for ln in warned)
        assert any("the price list of falmouth is aboard" in ln for ln in warned)


def port_warnings(fields: dict[str, Any]) -> list[str]:
    return Harbour.unread_warnings(None, fields)


# The controls whose own label is their sentence (a tick box's words, a box of the file's
# words with its explanation above it), and the one that is a button's choice.
SAID_BY_ITS_LABEL = {"#m-chron-on", "#m-systems", "#m-ports-state", "#m-brief-from"}


def page_controls() -> list[str]:
    """Every control written in the page's HTML, by the selector the sentences are kept
    under: its id, else its data-field, data-set, data-brief or data-chron."""
    import re

    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    out = []
    for attrs in re.findall(r"<(?:input|select|textarea)\b([^>]*)>", page):
        ident = re.search(r'\bid="([^"]+)"', attrs)
        data = re.search(r'data-(field|set|brief|chron)="([^"]+)"', attrs)
        assert ident or data, attrs
        out.append(f"#{ident.group(1)}" if ident else f'[data-{data.group(1)}="{data.group(2)}"]')
    return out


def page_words() -> dict[str, str]:
    text = (ROOT / "client" / "harbour-words.js").read_text(encoding="utf-8")
    start = text.index("window.freesailHarbourWords = ") + len("window.freesailHarbourWords = ")
    return json.loads(text[start : text.rindex(";")])


def test_every_control_of_the_page_has_its_sentence_in_the_one_file():
    """Package 96b, step 10 (docs/design/Design-Harbour.md §2.7; the owner's point of
    2026-10-18: the flags unexplained where they are set): the page's sentences are one
    file, one for each control the page's HTML has; none is left without, none of the
    file's is for a control that is not there, and no sentence is left as a hover text."""
    controls, words = page_controls(), page_words()
    assert len(controls) > 110 and len(set(controls)) == len(controls)
    assert set(controls) - set(words) == SAID_BY_ITS_LABEL
    assert set(words) <= set(controls), sorted(set(words) - set(controls))
    assert all(len(w) > 12 and w.endswith((".", ")")) for w in words.values())
    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    import re

    assert not re.search(r"<label\b[^>]*\btitle=", page)  # a control's words are under it
    assert '<script src="/client/harbour-words.js"></script>' in page


def test_the_primer_and_the_readme_name_the_tabs_and_the_first_game_the_page_has():
    """Package 96b, step 11: the primer's paragraph on going aboard and the README's on the
    harbour say what the page is: the tabs by the names on them, and the first game by the
    name on its button."""
    import re

    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    tabs = re.findall(r'<button type="button" data-tab="[a-z]+"[^>]*>([^<]+)</button>', page)
    assert tabs == ["begin", "game", "stations", "scenario maker", "settings", "credits"]
    first = yaml_name(SCENARIOS / "first-passage.yaml")
    for words in (
        (ROOT / "docs" / "primer" / "01-the-ship.md").read_text(encoding="utf-8"),
        (ROOT / "README.md").read_text(encoding="utf-8"),
    ):
        for tab in tabs:
            assert f"**{tab}**" in words, tab
        assert first in words and "chapter 7" in words
        assert "the server's flags as its controls" not in words


def yaml_name(path: Path) -> str:
    import yaml

    return str(yaml.safe_load(path.read_text(encoding="utf-8"))["name"])


def test_the_shelves_file_names_only_scenarios_that_are_there_and_each_once():
    from freesail.ui.harbour import SHELVES_FILE, Harbour

    # the page's own, with the page's files: not among the scenarios (the tests that walk
    # them would take it for one), and not under data/ at all (the range's audit classes
    # every dated key there, and the rules' fingerprint hashes every file there)
    assert SHELVES_FILE.parent != SCENARIOS
    assert ROOT / "data" not in SHELVES_FILE.parents
    assert SHELVES_FILE == ROOT / "client" / "harbour-shelves.yaml" and SHELVES_FILE.is_file()
    assert not (ROOT / "data" / "harbour").exists()
    named = [s["file"] for shelf in Harbour.shelves(None) for s in shelf["scenarios"]]
    assert len(named) == len(set(named))
    there = {p.stem for p in SCENARIOS.glob("*.yaml")}
    assert set(named) <= there, sorted(set(named) - there)
    assert all(s["says"] for shelf in Harbour.shelves(None) for s in shelf["scenarios"])


def test_a_region_s_demonstration_says_so_where_a_player_picks_and_no_other_scenario_does():
    """The owner's word of 22 December 2026: the regions' own proving scenarios, and the passage
    made to prove the regions joined, are marked as demonstrations, in the file's head and where
    a player picks, each in the words that are true of it. The begin panel's list shows
    the shelf, the name and, of the one chosen, its line; the scenario maker's shows the shelf
    and the name alone: so the mark is on both the shelf and the line. What is held is that the
    three agree, both ways, over every scenario of the game; and that the marked are those whose
    heads say "not a gate's", as each region's scenario has said since it was made. So one with no
    mark anywhere fails, and so does a finished one with all three marks. (A new region's scenario
    whose head leaves those words out would still pass unmarked.) That she may not arrive is said
    of all but those whose head names the truth that sails her to her end, and that truth is one
    that loads her."""
    from freesail.ui.harbour import Harbour

    truths = (ROOT / "tests" / "test_known_truths.py").read_text(encoding="utf-8")
    # what a head says it is a demonstration of, beside what its line says it was made to show
    shows = {
        "THE REGION": "the region",
        "A PASSAGE ACROSS THE REGIONS": "a passage across the regions",
    }
    marked: dict[str, str] = {}  # each marked scenario, with the words its line ends in
    no_gates: set[str] = set()
    for path in SCENARIOS.glob("*.yaml"):
        head = path.read_text(encoding="utf-8").split("\nname:")[0]
        said = " ".join(line.lstrip("#").strip() for line in head.splitlines())
        if "not a gate's" in said:
            no_gates.add(path.stem)
        if "demonstration of" in said.lower():
            of = said.removeprefix("A DEMONSTRATION OF ").split(",")[0]
            words = "not a finished scenario: left to her own orders, she may not arrive."
            if held := re.search(
                r"held by truth (\d+)-(\d+) \(tests/test_known_truths\.py\)", said
            ):
                words = "not a finished scenario."
                test = truths.split(f"\ndef test_truth_{held[1]}_{held[2]}_")[1:]
                sails = [t.split("\ndef ")[0] for t in test]
                assert any(f'"{path.name}"' in t and "ship.aground" in t for t in sails), path.stem
            assert of in shows and said.startswith(f"A DEMONSTRATION OF {of}, {words}"), path.stem
            marked[path.stem] = f"Made to show {shows[of]}, {words}"
    assert marked
    assert set(marked) == no_gates
    shelves = {s["id"]: s for s in Harbour.shelves(None)}
    assert set(marked) == {s["file"] for s in shelves["demonstrations"]["scenarios"]}
    assert shelves["demonstrations"]["title"] == "Demonstrations"
    assert not shelves["demonstrations"]["hidden"]
    # as the page is given them: the shelf and the line of each, by the harbour's own sorting
    port = Harbour.__new__(Harbour)
    entries = [
        {"path": f"data/scenarios/{p.stem}.yaml", "name": p.stem, "own": False}
        for p in SCENARIOS.glob("*.yaml")
    ]
    port._shelve(entries)
    for entry in entries:
        name = Path(entry["path"]).stem
        assert (entry["shelf"] == "demonstrations") == (name in marked), name
        if name in marked:
            assert entry["says"].endswith(" " + marked[name]), name
        else:
            assert "finished scenario" not in entry["says"], name


def _started_while_a_page_asks(port, choices: dict[str, Any]) -> tuple[dict, list[dict]]:
    """A game started with the state asked from another thread at every line `Harbour.start`
    runs, as a page's poll may land: the game's answer and all that was seen. An asking held
    by a lock reads when the lock is let go."""
    import sys
    import threading

    from freesail.ui.harbour import Harbour

    seen: list[dict] = []
    askers: list[threading.Thread] = []

    def at_each_line(frame, event, arg):
        if event == "line":
            asker = threading.Thread(target=lambda: seen.append(port.harbour.game_state()))
            asker.start()
            asker.join(0.05)
            askers.append(asker)
        return at_each_line

    def tracer(frame, event, arg):
        return at_each_line if frame.f_code is Harbour.start.__code__ else None

    sys.settrace(tracer)
    try:
        out = port.harbour.start(choices)
    finally:
        sys.settrace(None)
    for asker in askers:
        asker.join(5)
    return out["game"], seen


def test_a_page_that_asks_while_a_game_starts_finds_one_whole_game(port, client):
    """The harbour's start said the game started and then read the scenario's plan of the
    stations into its words, and `game_state` reads under the driver's lock, not the
    harbour's: a page that asked between found a game started with no plan, and its stations'
    table showed the officer with no model asked for (the browser's test of that table failed
    once in many runs beside other workers; found by package 90's engine builder); and at a
    second start it could find the new world beside the last game's words and plan (the
    lead's checker, who wrote this probe). The state is asked at every line of the start,
    twice over: whatever a page sees is one whole game."""
    (port.place / "planned.yaml").parent.mkdir(parents=True, exist_ok=True)
    (port.place / "planned.yaml").write_text(
        (SCENARIOS / "tender.yaml").read_text(encoding="utf-8") + "\nstations:\n  officer: model\n",
        encoding="utf-8",
    )
    planned = {"officer": "model"}
    game, seen = _started_while_a_page_asks(
        port, {"scenario": str(port.place / "planned.yaml"), "seed": 111}
    )
    assert game["started"] and game["chosen"]["plan"] == planned and len(seen) > 5
    torn = [
        (s["started"], s["seed"], s["chosen"].get("plan"))
        for s in seen
        if s["started"] and s["chosen"].get("plan") != planned
    ]
    assert not torn, ("the first start", torn)
    # a second game in place of the first: the world of seed 222 only with its own words (no
    # plan), the world of seed 111 only with the first's
    game, seen = _started_while_a_page_asks(
        port, {"scenario": "data/scenarios/tender.yaml", "seed": 222}
    )
    assert game["seed"] == 222 and game["chosen"]["plan"] == {} and len(seen) > 5
    torn = [
        (s["seed"], s["chosen"].get("scenario"), s["chosen"].get("plan"))
        for s in seen
        if s["chosen"].get("plan") != ({} if s["seed"] == 222 else planned)
    ]
    assert not torn, ("the second start", torn)


def test_truth_7_770_a_game_is_ended_from_the_harbour_and_another_begun(port, client):
    """The owner's note 2 of gate M7 ("an option to end the game from the harbor ... so that
    a running game can be ended without restarting the harbor or starting a new game"): a
    game ended with nothing played since it began goes at once; the clock is stopped and the
    World let go, the pages told to start again, the game's page leads to the harbour, and
    another game is begun on the same server. A game played on and not saved is not ended
    until the player says so, in words that say what is lost; one saved since is ended
    without asking, and its save is not touched."""
    told: list[dict[str, Any]] = []
    port.driver.add_listener(told.append)
    refused = client.post("/api/harbour/end", json={})
    assert refused.status_code == 409 and refused.json()["detail"] == "No game is in play to end."
    begun = client.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert begun.status_code == 200 and begun.json()["game"]["games"] == 1
    played = port.driver.world
    # a seat asked at the desk and in its consent conversation: listed while the game is in
    # play, and nobody's once it has ended
    asked = client.post("/api/agents/master", json={"model_name": "made-up-a", "door": "api"})
    assert asked.status_code == 200, asked.text
    assert [x["phase"] for x in client.get("/api/harbour/state").json()["stations"]] == ["consent"]
    ended = client.post("/api/harbour/end", json={})
    assert ended.status_code == 200, ended.text
    assert ended.json()["lines"] == ["The game is ended."]
    game = ended.json()["game"]
    assert game["started"] is False and game["running"] is False and game["games"] == 2
    assert game["chosen"] == {} and game["captains"] == []
    assert port.driver.world is not played and port.driver.world.clock.tick == 0
    assert not port.driver.world.vessels.vessels and port.driver.world.player_seat is None
    assert {"type": "restart"} in told
    state = client.get("/api/harbour/state").json()
    assert state["game"]["started"] is False and state["stations"] == []
    assert client.get("/", follow_redirects=False).headers["location"].startswith("/harbour")
    # an order given with the clock held is play not saved: the end asks
    port.harbour.start({"scenario": "data/scenarios/tender.yaml"})
    assert port.driver.submit("set plain sail").kind != "order.rejected"
    assert port.driver.world.clock.tick == 0
    held = client.post("/api/harbour/end", json={})
    assert held.status_code == 409 and "has not been saved" in held.json()["detail"]
    assert client.post("/api/harbour/end", json={"lose_unsaved": True}).status_code == 200
    # another begun, played on and not saved: the end is refused until the player says so
    again = client.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert again.status_code == 200 and again.json()["game"]["games"] == 5
    port.driver.tick(120)
    stamp = _dated(port.driver.world)
    assert stamp.startswith(port.driver.world.clock.stamp() + ", ")
    assert stamp.endswith(" 1805")  # the day, as the log's stamp gives it
    asked = client.post("/api/harbour/end", json={})
    assert asked.status_code == 409
    assert asked.json()["detail"] == (
        f"This game has not been saved; what has passed in it, to {stamp}, is lost if it is "
        "ended. End it all the same, or save it first."
    )
    assert port.harbour.started and port.driver.world.clock.tick == 120
    # saved, it is ended without asking, and the save is the save
    said = port.driver.save("kept-before-the-end")
    assert said.kind == "driver.saved", said.text
    saved = Path(said.data["path"])
    written = saved.read_bytes()
    port.driver.tick(60)
    asked = client.post("/api/harbour/end", json={})
    assert asked.status_code == 409 and asked.json()["detail"].startswith(
        "This game was last saved at "
    )
    assert "is lost if it is ended" in asked.json()["detail"]
    ended = client.post("/api/harbour/end", json={"lose_unsaved": True})
    assert ended.status_code == 200 and ended.json()["game"]["started"] is False
    assert saved.read_bytes() == written
    # the save taken up again: nothing played since, so it is ended without asking
    loaded = client.post("/api/harbour/start", json={"load": saved.name})
    assert loaded.status_code == 200, loaded.text
    assert port.driver.world.clock.tick == 120
    assert client.post("/api/harbour/end", json={}).status_code == 200
    assert saved.read_bytes() == written
    # taken up and played on: the words say since when
    assert client.post("/api/harbour/start", json={"load": saved.name}).status_code == 200
    taken = _dated(port.driver.world)
    port.driver.tick(60)
    asked = client.post("/api/harbour/end", json={})
    assert asked.status_code == 409
    assert asked.json()["detail"] == (
        f"This game was taken up from its save at {taken} and has not been saved since; what "
        f"has passed since, to {_dated(port.driver.world)}, is lost if it is ended. End "
        "it all the same, or save it first."
    )
    assert client.post("/api/harbour/end", json={"lose_unsaved": True}).status_code == 200
    assert saved.read_bytes() == written
    # saved by the download: kept as any save is, so ended without asking; played on after
    # it, the words say since when
    again = client.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert again.status_code == 200
    port.driver.tick(90)
    down = client.get("/api/save")
    assert down.status_code == 200 and down.json()["seed"] == port.driver.world.seed
    at = _dated(port.driver.world)
    assert client.post("/api/harbour/end", json={}).status_code == 200
    again = client.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    port.driver.tick(90)
    assert client.get("/api/save").status_code == 200
    at = _dated(port.driver.world)
    port.driver.tick(30)
    asked = client.post("/api/harbour/end", json={})
    assert asked.status_code == 409
    assert asked.json()["detail"] == (
        f"This game was last saved at {at}; what has passed since, to "
        f"{_dated(port.driver.world)}, is lost if it is ended. End it all the same, or save it "
        "first."
    )
    assert client.post("/api/harbour/end", json={"lose_unsaved": True}).status_code == 200


def _dated(world) -> str:
    """The ship's time as the end's words give it: the log's stamp, then its day."""
    t = world.clock.ship_time
    return f"{world.clock.stamp()}, {t.day} {t.strftime('%B')} {t.year}"


def _ended_while_a_page_asks(port) -> list[dict]:
    """The game ended with the state asked from another thread at every line `Harbour.end`
    runs, as a page's poll may land: all that was seen."""
    import sys
    import threading

    from freesail.ui.harbour import Harbour

    seen: list[dict] = []
    askers: list[threading.Thread] = []

    def at_each_line(frame, event, arg):
        if event == "line":
            asker = threading.Thread(
                target=lambda: seen.append(
                    {**port.harbour.game_state(), "world": id(port.driver.world)}
                )
            )
            asker.start()
            asker.join(0.05)
            askers.append(asker)
        return at_each_line

    def tracer(frame, event, arg):
        return at_each_line if frame.f_code is Harbour.end.__code__ else None

    sys.settrace(tracer)
    try:
        port.harbour.end(lose_unsaved=True)
    finally:
        sys.settrace(None)
    for asker in askers:
        asker.join(5)
    return seen


def test_the_end_of_a_game_names_a_save_that_several_seats_left_once(
    port, client, tmp_path, monkeypatch
):
    """Nudge 454: the stations of a squadron stood down in one second leave one game, and it is
    one file; the end of the game says its name once, and another save's beside it."""
    from types import SimpleNamespace

    begun = client.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert begun.status_code == 200
    h = client.app.state.harbour
    seats = {k: SimpleNamespace(saves=["old.json"], released=True) for k in ("a", "b", "c")}
    monkeypatch.setattr(h.driver.desk, "seats", dict(seats))
    door = SimpleNamespace(id="d", running=True)
    monkeypatch.setattr(h, "doors", {"d": door})

    def stopped(_id: str) -> None:
        door.running = False
        for k, name in (("a", "one"), ("b", "one"), ("c", "another")):
            seats[k].saves.append(str(tmp_path / f"{name}.json"))

    monkeypatch.setattr(h, "stop_door", stopped)
    ended = client.post("/api/harbour/end", json={"lose_unsaved": True})
    assert ended.status_code == 200, ended.text
    assert ended.json()["lines"][-1].endswith("was saved as one, another, among your saves.")


def test_truth_7_771_a_page_that_asks_while_a_game_ends_finds_one_whole_game_or_none(port, client):
    """The lock's order of the start, held at the end (the harbour's lock first, then the
    driver's): asked at every line the end runs, the state is the whole game (started, its
    seed, its words and its plan, on its own World) or no game at all (not started, no words,
    no plan, on the World with no game in it), never the one beside the other."""
    (port.place / "planned.yaml").parent.mkdir(parents=True, exist_ok=True)
    (port.place / "planned.yaml").write_text(
        (SCENARIOS / "tender.yaml").read_text(encoding="utf-8") + "\nstations:\n  officer: model\n",
        encoding="utf-8",
    )
    port.harbour.start({"scenario": str(port.place / "planned.yaml"), "seed": 111})
    played = id(port.driver.world)
    seen = _ended_while_a_page_asks(port)
    assert len(seen) > 5
    whole = [s for s in seen if s["started"]]
    none = [s for s in seen if not s["started"]]
    assert whole and none, (len(whole), len(none))
    assert all(
        s["seed"] == 111 and s["chosen"]["plan"] == {"officer": "model"} and s["world"] == played
        for s in whole
    ), [(s["seed"], s["chosen"].get("plan")) for s in whole]
    assert all(
        s["chosen"] == {} and s["world"] != played and s["captains"] == [] and s["tick"] == 0
        for s in none
    ), [(s["seed"], s["chosen"], s["tick"]) for s in none]
    # once none, never the game again
    firsts = [i for i, s in enumerate(seen) if not s["started"]]
    assert all(not s["started"] for s in seen[firsts[0] :])
    # the harbour's half of the order: the end waits for the harbour's lock before it asks
    # or touches anything, so no start or end from another page comes between
    import threading

    port.harbour.start({"scenario": str(port.place / "planned.yaml"), "seed": 112})
    ended: list[Any] = []
    with port.harbour._lock:
        t = threading.Thread(target=lambda: ended.append(port.harbour.end(lose_unsaved=True)))
        t.start()
        t.join(1.0)
        assert t.is_alive() and not ended and port.harbour.started
        assert port.harbour.game_state()["seed"] == 112
    t.join(30)
    assert ended and not port.harbour.started


def test_a_game_started_with_a_seat_and_a_brief_is_the_servers_game_taken_up_in_place(port, client):
    """Truth 7b-108's middle (the whole in test_known_truths): one server, its World
    replaced, the pages told, the clock held, the seat and the director's brief given by
    the server's own start."""
    old = port.driver.world
    told: list[dict[str, Any]] = []
    port.driver.add_listener(told.append)
    refused = client.post("/api/harbour/start", json={})
    assert refused.status_code == 400 and "Choose a scenario" in refused.json()["detail"]
    bad = client.post(
        "/api/harbour/start",
        json={"scenario": "data/scenarios/lesson-falmouth.yaml", "seat": "bosun's cat"},
    )
    assert bad.status_code == 400 and "not seated" in bad.json()["detail"]
    r = client.post(
        "/api/harbour/start",
        json={
            "scenario": "data/scenarios/dispatches-falmouth.yaml",
            "seat": "officer",
            "director_brief": "quiet-passage",
            "pace": "lockstep",
            "time": 10,
        },
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["lines"][0].startswith("Scenario: The dispatches")
    game = body["game"]
    assert game["started"] and game["running"] is False  # held until the driver says go
    assert game["seat"] == "the player at the officer of the watch's station"
    assert game["director"] == "A quiet passage" and game["compression"] == 10
    assert port.driver.world is not old and port.driver.lockstep
    assert {"type": "restart"} in told
    held = client.get("/api/harbour/state").json()["stations"]
    assert [s["holder"] for s in held] == ["the player"]
    assert client.get("/", follow_redirects=False).status_code == 200
    assert client.get("/harbour").status_code == 200  # still there while the game runs
    # the game page's own routes read the new game
    assert client.get("/api/state").json()["driver"]["running"] is False
    assert client.get("/api/ship").json()["name"] == "Sherbourne"


# ---------------------------------------------------------------------------
# The scenario maker
# ---------------------------------------------------------------------------


def test_a_refusal_names_a_file_in_the_players_words_however_the_path_is_spelt():
    """Package 128, step 3 (carried fault 77's harbour line): the maker's proof finds each
    file a scenario names by its whole path and says a refusal in the player's own words
    for it. On Windows the path found is spelt with backward slashes and the ship loader
    says it with forward ones, so the whole path was said ("D:/a/FreeSail/FreeSail/data/
    ships/nope.yaml: no such ship file.", the first weekly whole suite on Windows). Either
    spelling of the path found is put back to what the player wrote, on any system."""
    said = {r"D:\a\FreeSail\FreeSail\data\ships\nope.yaml": "data/ships/nope.yaml"}
    for spelt in (
        r"D:\a\FreeSail\FreeSail\data\ships\nope.yaml",  # as Windows finds it
        "D:/a/FreeSail/FreeSail/data/ships/nope.yaml",  # as the ship loader says it
    ):
        words = Harbour._in_their_words(f"{spelt}: no such ship file.", said)
        assert words == "data/ships/nope.yaml: no such ship file.", spelt
    # two paths, one within the other: the longer is put back first
    both = {"/srv/game/data/ships/a.yaml": "a.yaml", "/srv/game/data": "the data"}
    assert Harbour._in_their_words("/srv/game/data/ships/a.yaml in /srv/game/data", both) == (
        "a.yaml in the data"
    )


def test_the_maker_reads_proves_and_saves_in_the_players_place(port, client):
    r = client.get("/api/harbour/scenario", params={"path": "data/scenarios/smack-falmouth.yaml"})
    assert r.status_code == 200
    got = r.json()
    assert got["fields"]["ship"]["file"] == "data/ships/smack.yaml"
    assert got["position_deg"] == [50.1631, -5.0345]
    proved = client.post(
        "/api/harbour/scenario/prove", json={"fields": got["fields"], "source": got["path"]}
    ).json()
    assert proved["lines"][0] == "Scenario: A smack out of Falmouth (this scenario)."
    # a refusal in the form's words: the loader's, with no temporary file named
    bad = dict(got["fields"], ship=dict(got["fields"]["ship"], file="data/ships/nope.yaml"))
    r = client.post("/api/harbour/scenario/prove", json={"fields": bad})
    assert r.status_code == 400 and r.json()["detail"] == "data/ships/nope.yaml: no such ship file."
    r = client.post(
        "/api/harbour/scenario/prove",
        json={"fields": dict(got["fields"], stations={"officer": "somebody"})},
    )
    assert r.status_code == 400 and r.json()["detail"].startswith("stations officer:")
    r = client.post(
        "/api/harbour/scenario/prove",
        json={"fields": dict(got["fields"], orders=["splice the main brace sideways"])},
    )
    assert r.status_code == 400 and "refused" in r.json()["detail"]
    # saved: the same bytes, with nothing changed
    saved = client.post(
        "/api/harbour/scenario",
        json={"fields": got["fields"], "source": got["path"], "name": "smack"},
    ).json()
    assert Path(saved["path"]) == port.place / "smack.yaml"
    assert (port.place / "smack.yaml").read_bytes() == (
        SCENARIOS / "smack-falmouth.yaml"
    ).read_bytes()
    again = client.post("/api/harbour/scenario", json={"fields": got["fields"], "name": "smack"})
    assert again.status_code == 409 and "there already" in again.json()["detail"]
    # listed by the harbour as the player's own, and read back from there
    cat = client.get("/api/harbour/catalogue").json()
    own = [s for s in cat["scenarios"] if s["own"]]
    assert [s["name"] for s in own] == ["A smack out of Falmouth"]
    assert client.get("/api/harbour/scenario", params={"path": own[0]["path"]}).status_code == 200
    # a drafted book goes beside it and is named in its standing orders
    fields = dict(got["fields"], name="A smack with a book of her own")
    made = client.post(
        "/api/harbour/scenario",
        json={
            "fields": fields,
            "name": "booked",
            "book": 'standing order "watch": at sunset then take in the topsail',
        },
    ).json()
    assert Path(made["book"]).read_text(encoding="utf-8").startswith("standing order")
    assert made["book"] in made["text"]


def test_the_maker_reads_only_the_games_scenarios_and_the_players_own(client):
    r = client.get("/api/harbour/scenario", params={"path": "data/ships/smack.yaml"})
    assert r.status_code == 403
    r = client.get("/api/harbour/scenario", params={"path": "/etc/hostname.yaml"})
    assert r.status_code == 403


def test_a_new_scenario_from_the_form_loads_at_the_console_and_reads_back_unchanged(port, client):
    from freesail.ui.console import start_world, station_watcher  # noqa: F401
    from freesail.ui.server import server_parser
    from freesail.world.scenarios import load_scenario

    fields = {
        "name": "A cutter to Plymouth",
        "seed": 7,
        "start": "1805-06-12T05:00",
        "position": {"lat_deg": 50.1631, "lon_deg": -5.0345},
        "region": "channel-west",
        "nation": "britain",
        "ship": {"file": "data/ships/cutter.yaml", "heading_deg": 190, "glass": True},
        "weather": {"wind": [{"at": "1805-06-12T05:00", "from_deg": 225, "knots": 15}]},
        "ships": [
            {
                "id": "lark",
                "description": "cutter",
                "name": "Lark",
                "nation": "britain",
                "position": "49 55 N 5 45 W",
                "goal": "patrolling off the Wolf within 4 miles",
            }
        ],
        "business": False,
        "orders": ["let go the best bower"],
        "stations": {"officer": "player", "director": "model"},
        "director": {"brief": "dispatches"},
    }
    saved = client.post("/api/harbour/scenario", json={"fields": fields, "name": "plymouth"})
    assert saved.status_code == 200, saved.text
    path = Path(saved.json()["path"])
    text = path.read_text(encoding="utf-8")
    assert "business: off" in text and "# The other sail on the sea" in text
    # at the console as a hand-made one: the seat the file's
    args = server_parser().parse_args(["--scenario", str(path)])
    world, sf = start_world(args)
    assert sf.player_seat == "officer" and load_scenario(path).scenario.business == "off"
    # read back into the form and written again unchanged
    got = client.get("/api/harbour/scenario", params={"path": str(path)}).json()
    assert got["fields"]["stations"] == fields["stations"]
    client.post(
        "/api/harbour/scenario",
        json={"fields": got["fields"], "source": str(path), "name": "plymouth"},
    )
    assert path.read_text(encoding="utf-8") == text


def test_the_chart_for_pricking_a_start(client):
    c = client.get("/api/harbour/chart", params={"region": "channel-west"}).json()
    assert c["bounds"] == {"south": 48.0, "north": 51.0, "west": -7.0, "east": -3.0}
    assert len(c["coast"]) > 10 and any(p["id"] == "falmouth" for p in c["ports"])
    assert client.get("/api/harbour/chart", params={"region": "atlantis"}).status_code == 404


# ---------------------------------------------------------------------------
# The settings and the desktop client
# ---------------------------------------------------------------------------


def test_the_settings_are_kept_from_the_form_and_a_key_is_refused(port, client):
    got = client.get("/api/harbour/settings").json()
    assert got["path"] == str(port.settings_path) and got["error"] == ""
    s = got["settings"]
    s["doors"]["api"]["model"] = PLACEHOLDER
    r = client.post("/api/harbour/settings", json={"settings": s})
    assert r.status_code == 200 and r.json()["settings"]["doors"]["api"]["model"] == PLACEHOLDER
    s["doors"]["api"]["api_key"] = "x"
    r = client.post("/api/harbour/settings", json={"settings": s})
    assert r.status_code == 400 and "no key" in r.json()["detail"]
    assert "api_key" not in port.settings_path.read_text(encoding="utf-8")


def test_what_this_build_does_not_know_is_said_and_costs_no_other_setting(port, client):
    """The settings' file names a section and a part of the view this build has not: the harbour
    comes up on the file's other settings, not on its defaults, and says what it passed over
    (nudge 334, carried fault 234); kept again from the form, the file has them still."""
    s = client.get("/api/harbour/settings").json()["settings"]
    s["doors"]["api"]["model"], s["view"]["shadows"] = PLACEHOLDER, False
    client.post("/api/harbour/settings", json={"settings": s})
    text = port.settings_path.read_text(encoding="utf-8")
    port.settings_path.write_text(
        text.replace("view:\n", "view:\n  rain: true\n") + "weather:\n  gusts: 3\n",
        encoding="utf-8",
    )
    for compression in (1.0, 2.0):
        got = client.get("/api/harbour/settings").json()
        assert got["error"] == "" and got["settings"] == s
        assert got["passed_over"].startswith("This build does not know view.rain, weather, ")
        s["game"]["compression"] = compression
        r = client.post("/api/harbour/settings", json={"settings": s})
        assert r.status_code == 200 and r.json()["said"] == []
        kept = yaml.safe_load(port.settings_path.read_text(encoding="utf-8"))
        assert kept["weather"] == {"gusts": 3} and kept["view"]["rain"] is True


def test_fault_443_a_ship_with_a_station_held_is_kept_in_full_by_the_starts_choice(port, client):
    """`crewed: {stationed: always}`, till now a scenario file's alone, is a choice of the start's
    form and of the settings: the form's before the settings', the settings' before the
    scenario's; nothing said, as the scenario says. It is taken when a game is started and when a
    save is opened; the settings kept anew change nothing of the game in play."""
    from freesail.world.crews import settings, stationed_always

    def begun(**said: Any) -> bool:
        r = client.post("/api/harbour/start", json={**said, "lose_unsaved": True})
        assert r.status_code == 200, r.text
        return stationed_always(port.driver.world)

    def kept(word: str) -> None:
        s = client.get("/api/harbour/settings").json()["settings"]
        s["game"]["crewed"]["stationed"] = word
        assert client.post("/api/harbour/settings", json={"settings": s}).status_code == 200

    tender = {"scenario": "data/scenarios/tender.yaml"}
    port.place.mkdir(parents=True, exist_ok=True)
    says = (SCENARIOS / "tender.yaml").read_text(encoding="utf-8")
    assert says.count("crewed: {cap: 0}") == 2  # (its comment, and the line)
    always = says.replace("\ncrewed: {cap: 0}", "\ncrewed: {cap: 5, stationed: always}")
    (port.place / "always.yaml").write_text(always, encoding="utf-8")
    own = {"scenario": str(port.place / "always.yaml")}
    assert not begun(**tender) and begun(**own)
    assert begun(**tender, crewed_stationed="always")
    assert settings(port.driver.world)[0] == 0  # the scenario's cap stands beside the choice
    assert not begun(**own, crewed_stationed="by the cap")
    r = client.post("/api/harbour/start", json={**tender, "crewed_stationed": "sometimes"})
    assert r.status_code == 400 and "'always' or 'by the cap'" in r.json()["detail"]
    # the settings': no game in play is changed by them, and the next has them
    assert not begun(**tender)
    kept("always")
    assert not stationed_always(port.driver.world)
    port.driver.tick(60)
    assert not stationed_always(port.driver.world)
    saved = port.driver.save("begun-without")
    assert begun(**tender) and not begun(**tender, crewed_stationed="by the cap")
    # and the form's word for nothing chosen says whose choice is then taken (the view's reader)
    page = client.get("/harbour").text
    said = page[page.index('<select id="s-crewed-stationed">') :]
    assert '<option value="">as your settings or the scenario say</option>' in said[:200]
    assert begun(**tender, crewed_stationed="")
    # a save opened has them too, and one opened with nothing said is as it was saved
    assert begun(load=Path(saved.data["path"]).name)
    kept("")
    assert not begun(load=Path(saved.data["path"]).name)


def test_fault_444_what_the_start_gives_a_game_is_in_its_save(port, client):
    """The cap, the range and the choice of 443, of the form or the settings: an input of the game
    at its place (carried fault 264), so that every road of a load has them, of a new game and of a
    save opened under others and played on. A game begun with nothing said has no word of them."""
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.world.crews import settings, stationed_always

    def of(world: Any) -> tuple[Any, ...]:
        return (*settings(world)[:2], stationed_always(world))

    def begun(**said: Any) -> Any:
        r = client.post("/api/harbour/start", json={**said, "lose_unsaved": True})
        assert r.status_code == 200, r.text
        return port.driver.world

    def saved(name: str) -> tuple[Path, list[tuple[Any, ...]]]:
        """The save, and what each road of a load plays it at."""
        port.driver.tick(120)
        path = Path(port.driver.save(name).data["path"])
        data = replay.load_file(path)
        games = [replay.load_report(path, ship_factory)[0]] + [
            replay.replay(data, ship_factory, road=road)
            for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS)
        ]
        return path, [of(game) for game in games]

    given = {"crewed_cap": 6, "crewed_range": 5, "crewed_stationed": "always"}
    for start in ({"scenario": "data/scenarios/tender.yaml"}, {"ship": "data/ships/cutter.yaml"}):
        world = begun(**start, **given)
        assert of(world) == (6, 5.0, True) and saved("given")[1] == [(6, 5.0, True)] * 3
    # a part of them alone: the rest the file's own; and nothing said, no word of it in the inputs
    assert of(begun(scenario="data/scenarios/tender.yaml", crewed_range=7)) == (0, 7.0, False)
    assert not [e for e in begun(ship="data/ships/cutter.yaml").inputs if "crewed_settings" in e]
    # a save opened under others: hers from there on, and what it was begun with before it
    path, played = saved("begun-without")
    assert played == [(3, 4.0, False)] * 3
    world = begun(load=path.name, **given)
    opened = world.clock.tick
    assert of(world) == (6, 5.0, True) and opened > 0
    path, played = saved("played-on")
    assert played == [(6, 5.0, True)] * 3
    # and from when: the numbers at the end say nothing of it (the view's reader on 6dadf3c8)
    inputs = replay.load_file(path)["inputs"]
    assert [e["tick"] for e in inputs if "crewed_settings" in e] == [opened]


def test_fault_467_a_save_opened_with_one_of_the_three_keeps_the_others(port, client):
    """Begun at a cap of 6 within 5 miles and "always", and opened with a cap alone. OLD: the range
    and the choice were the scenario's again, and nothing said so."""
    from freesail.world.crews import settings, stationed_always

    def begun(**said: Any) -> tuple[Any, ...]:
        r = client.post("/api/harbour/start", json={**said, "lose_unsaved": True})
        assert r.status_code == 200, r.text
        return (*settings(port.driver.world)[:2], stationed_always(port.driver.world))

    given = {"crewed_cap": 6, "crewed_range": 5, "crewed_stationed": "always"}
    assert begun(ship="data/ships/cutter.yaml", **given) == (6, 5.0, True)
    port.driver.tick(60)
    name = Path(port.driver.save("begun").data["path"]).name
    assert begun(load=name, crewed_cap=2) == (2, 5.0, True)
    assert begun(load=name, crewed_stationed="by the cap") == (6, 5.0, False)
    assert begun(load=name) == (6, 5.0, True)


def test_fault_443_the_maker_writes_it_only_where_it_is_chosen(port, client):
    path = "data/scenarios/tender.yaml"
    got = client.get("/api/harbour/scenario", params={"path": path}).json()
    assert got["fields"]["crewed"] == {"cap": 0}
    said = {"fields": got["fields"], "source": got["path"], "name": "as-it-was"}
    assert client.post("/api/harbour/scenario", json=said).status_code == 200
    was = (SCENARIOS / "tender.yaml").read_bytes()
    assert (port.place / "as-it-was.yaml").read_bytes() == was
    fields = dict(got["fields"], crewed={"cap": 6, "stationed": "always"})
    said = {"fields": fields, "source": got["path"], "name": "kept"}
    assert client.post("/api/harbour/scenario", json=said).status_code == 200
    from freesail.world.scenarios import load_scenario

    made = load_scenario(str(port.place / "kept.yaml"))
    assert made.scenario.crewed == {"cap": 6, "stationed": "always"}


def test_a_refused_settings_file_is_kept_over_only_on_the_players_word(port, client):
    """The harbour up on its defaults because the file was refused: "keep the settings" is answered
    409 with what would be lost and writes nothing; on the word (`replace`) they are kept and the
    old file is named beside them (carried fault 234)."""
    held = f"game:\n  pace: tidal\ndoors:\n  api:\n    model: {PLACEHOLDER}\n"
    port.settings_path.write_text(held, encoding="utf-8")
    got = client.get("/api/harbour/settings").json()
    assert "The pace is one of" in got["error"]
    r = client.post("/api/harbour/settings", json={"settings": got["settings"]})
    assert r.status_code == 409
    assert (
        "The file's own game.pace, doors.api.model would be lost to the game." in r.json()["detail"]
    )
    assert port.settings_path.read_text(encoding="utf-8") == held
    r = client.post("/api/harbour/settings", json={"settings": got["settings"], "replace": True})
    assert r.status_code == 200 and client.get("/api/harbour/settings").json()["error"] == ""
    (words,) = r.json()["said"]
    aside = [p for p in port.settings_path.parent.glob("settings-*.yaml") if str(p) in words]
    assert len(aside) == 1 and aside[0].read_text(encoding="utf-8") == held


def test_the_desktop_entries_are_shown_first_and_written_on_the_word(port, client):
    path = port.tmp / "Claude" / "claude_desktop_config.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"mcpServers": {"another": {"command": "x"}}}), encoding="utf-8")
    shown = client.post("/api/harbour/desktop", json={"stations": ["captain", "director"]}).json()
    assert sorted(shown["entries"]) == ["freesail-captain", "freesail-director"]
    assert shown["written"] is False and shown["named"] is False
    assert json.loads(path.read_text(encoding="utf-8")) == {
        "mcpServers": {"another": {"command": "x"}}
    }
    assert '"another"' in shown["text"] and S.MODEL_NAME_PLACEHOLDER in shown["text"]
    written = client.post(
        "/api/harbour/desktop", json={"stations": ["captain", "director"], "write": True}
    ).json()
    assert written["written"] and Path(written["backup"]).exists()
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert sorted(doc["mcpServers"]) == ["another", "freesail-captain", "freesail-director"]
    args = doc["mcpServers"]["freesail-director"]["args"]
    assert args[args.index("--station") + 1] == "director"
    state = client.get("/api/harbour/state").json()
    assert state["desktop"]["entries"] == ["freesail-captain", "freesail-director"]
    none = client.post("/api/harbour/desktop", json={"stations": []})
    assert none.status_code == 400
    # the file the settings name here is not the desktop client's own, which is the only
    # one the client reads: the answers say so, each naming the client's own, so that
    # the page does not tell a player to start the client again as if that would serve
    own = str(S.clients_own_desktop_config())
    assert own != str(path)
    assert shown["clients_own"] == own == written["clients_own"]
    assert state["desktop"]["clients_own"] == own
    # (named by the settings' place: the page then says only what the game knows)
    assert shown["place_by"] == written["place_by"] == state["desktop"]["place_by"] == "settings"


@pytest.mark.parametrize("wait", [None, 50, 150, 170, 171, 14330])
def test_a_wait_the_clients_chat_would_cut_is_remarked_on_and_kept(port, client, wait):
    """Package 152: said where the number is kept and where an entry is shown and written, for
    any over 170 seconds; and it is a word, so the number goes into the entry as it was set."""
    s = client.get("/api/harbour/settings").json()["settings"]
    s["doors"]["desktop"]["wait"] = wait
    r = client.post("/api/harbour/settings", json={"settings": s}).json()
    assert r["settings"]["doors"]["desktop"]["wait"] == wait
    words = (
        f"The desktop client's wait is {wait} seconds. The app's chat cuts a call at 180 seconds "
        "and closes the bridge with it; 150 is under that."
        if wait and wait > 170
        else ""
    )
    assert r["said"] == ([words] if words else [])
    for write in (False, True):
        body = {"stations": ["captain"], "write": write}
        out = client.post("/api/harbour/desktop", json=body).json()
        args = out["entries"]["freesail-captain"]["args"]
        assert args[args.index("--wait") + 1] == str(wait or 50)
        assert out["long_wait"] == words and out["written"] is write
    script = (ROOT / "client" / "harbour.js").read_text(encoding="utf-8")
    for mark in ('"Written to "', "would read as below"):
        (line,) = [x for x in script.splitlines() if mark in x]
        assert '(r.long_wait ? "\\n" + r.long_wait : "")' in line


def test_the_page_does_not_say_to_restart_the_client_for_a_file_the_client_never_reads():
    """The door's reader, on bca3207b and then on c3af4e1e. With the entries written to
    a file that the variable names, the page said "Quit the desktop client fully and
    start it again", and no tools appeared: there it now says the client does not read
    the file and that starting it again will not serve. For a place the settings name
    it says only what the game knows: that it is not where the client keeps its file by
    default, and that a restart serves if it is the player's client's file. Where the
    file is the client's own, the old sentence. The field's help says the same."""
    script = (ROOT / "client" / "harbour.js").read_text(encoding="utf-8")
    (written,) = [line for line in script.splitlines() if '"Written to "' in line]
    assert (
        '(r.clients_own ? notTheClients(r, true) : "Quit the desktop client fully and start '
        'it again.")'
    ) in written
    (shown,) = [line for line in script.splitlines() if "would read as below" in line]
    assert "r.clients_own ?" in shown and "notTheClients(r, false)" in shown
    (by_settings,) = [x for x in script.splitlines() if 'r.place_by === "settings"' in x]
    assert by_settings.strip() == (
        'if (r.place_by === "settings") return "This is not where the desktop client keeps '
        'its file unless you have moved it (by default " + r.clients_own + ")." + (written ? '
        "\" If it is your client's file, quit the client fully and start it again; if it is "
        'not, the client does not read it." : "");'
    )
    (by_variable,) = [x for x in script.splitlines() if "FREESAIL_DESKTOP_CONFIG unset" in x]
    assert by_variable.strip() == (
        'return "This is not where the desktop client keeps its file (" + r.clients_own + "), '
        "and the client does not read it: the entries serve only if you copy them into the "
        "client's own file, or leave this place empty and the variable "
        'FREESAIL_DESKTOP_CONFIG unset and write them there." + (written ? " Starting the '
        'client again will not bring these stations in." : "");'
    )
    words = (ROOT / "client" / "harbour-words.js").read_text(encoding="utf-8")
    assert (
        "Empty: where the client keeps it, which is the only file the client reads (or, if "
        "the variable FREESAIL_DESKTOP_CONFIG is set, the file it names, which the client "
        "does not read)."
    ) in words


def test_a_stations_row_knows_the_door_started_for_it_by_the_desks_name():
    """The door's reader, on c87779c1: the door started for the officer's row is named
    as the desk names the station, "officer of the watch", and the page looked for the
    row's own word, so the row said "the game's own" and offered a second door while
    one was starting. The page finds a row's door as it finds a row's seat: by the
    station's name or its beginning, on the same ship."""
    script = (ROOT / "client" / "harbour.js").read_text(encoding="utf-8")
    assert (
        "  function doorAt(d, station, ship) {\n"
        '    var st = String(d.station || "").toLowerCase();\n'
        '    return (st === station || st.indexOf(station) === 0) && String(d.ship || "") '
        "=== ship;\n"
        "  }\n"
    ) in script
    # both places that ask whether a row has a running door ask it so, and none by the
    # station's whole name alone
    assert script.count("doorAt(d, ") == 3 and "d.station === " not in script  # (and itself)
    assert 'return d.state === "running" && doorAt(d, station, ship);' in script
    assert 'return doorAt(d, parts[0], parts[1]) && d.state === "running";' in script


def test_the_shortcut_is_shown_before_it_is_written(client):
    r = client.post("/api/harbour/shortcut", json={}).json()
    assert r["written"] is False and "freesail" in r["text"]


# ---------------------------------------------------------------------------
# The doors as the server's subprocesses, on a live server
# ---------------------------------------------------------------------------


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class Live:
    """The harbour's server on a port of this process, as `py -m freesail` serves it."""

    def __init__(self, port: Port):
        import uvicorn

        self.port = port
        self.number = _free_port()
        self.url = f"http://127.0.0.1:{self.number}"
        port.harbour.game_url = self.url
        self.server = uvicorn.Server(
            uvicorn.Config(port.app, host="127.0.0.1", port=self.number, log_level="warning")
        )
        self.thread = threading.Thread(target=self.server.run, daemon=True)
        self.thread.start()
        deadline = time.monotonic() + 20
        while not self.server.started:
            assert time.monotonic() < deadline and self.thread.is_alive()
            time.sleep(0.05)

    @property
    def page(self) -> dict[str, str]:
        """The headers of the game's own page (package 115): its origin and its mark."""
        return {"x-freesail-page": self.port.app.state.guard.token, "origin": self.url}

    def close(self) -> None:
        close_served(self.server, self.thread, seconds=15)


def _until(test: Any, seconds: float = 60.0) -> Any:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        got = test()
        if got:
            return got
        time.sleep(0.2)
    raise AssertionError("not there in time")


def test_a_door_is_running_until_the_harbour_has_its_exit_code_and_its_last_line(tmp_path):
    """Package 128, step 3 (found by truth 7b-130 failing `None == 3` on a busy machine): a
    door's process gone and its output not yet read out is a door still running to the page
    (her state's word); she has ended when the harbour has her exit code and the line that
    says so, the line first and the code after it. `running` itself is her process's, as it
    was: what stopping her asks. The reader is held here twice: until the process has gone,
    which on a busy machine it sometimes was by itself, and again at its closing line,
    before the line is written."""
    import threading

    from freesail.ui.harbour import Door

    held = threading.Event()
    at_the_last_line, last_line_held = threading.Event(), threading.Event()

    class HeldDoor(Door):
        def _read(self) -> None:
            held.wait(30)
            super()._read()

        def _now(self) -> float:
            return 0.0  # her own clock stands still: the wait for her reader never runs out

        def _add(self, line: str) -> None:
            if line.startswith("== The "):  # the closing line, about to be written
                at_the_last_line.set()
                last_line_held.wait(30)
            super()._add(line)

    door = HeldDoor(
        "d1",
        "local",
        "watcher",
        [sys.executable, "-c", "import sys; print('a line'); sys.exit(3)"],
        cwd=tmp_path,
    )
    try:
        assert door.proc.wait(timeout=30) == 3  # the process is gone
        between = door.state()
        assert not door.running and not door.read_out
        assert between["state"] == "running" and between["code"] is None
        assert between["words"] == "The local runner at the watcher: running."
        # the reader let go as far as its closing line and held there: her output read
        # out, the last line not yet written. She is still running and has no code: the
        # code is kept after the line, never before it (the second reader's finding)
        held.set()
        assert at_the_last_line.wait(30)
        nearly = door.state()
        assert not door.read_out and nearly["state"] == "running" and nearly["code"] is None
        assert door.output() == (["a line"], 1)
    finally:
        held.set()
        last_line_held.set()
        door._reader.join(timeout=30)
    after = door.state()
    assert door.read_out and after["state"] == "ended" and after["code"] == 3
    assert after["words"] == "The local runner at the watcher: ended (exit code 3)."
    lines, count = door.output()
    assert lines[0] == "a line" and count == 2
    assert lines[-1].startswith("== The local runner at the watcher has ended (exit code 3): ")


class _ReleasedDesk:
    """A desk whose every seat the game has released: what `_stop_seat_door` asks."""

    def seat_at(self, station, ship):  # noqa: ARG002
        return SimpleNamespace(released=True)


def _stood_down(door) -> None:
    """A seat's door stood down by the harbour's own road (`Harbour._stop_seat_door`): the
    released door given its time to end of itself, then `stop()`."""
    import threading

    from freesail.ui.harbour import Harbour

    harbour = SimpleNamespace(driver=SimpleNamespace(desk=_ReleasedDesk(), lock=threading.Lock()))
    Harbour._stop_seat_door(harbour, door)


def test_a_door_that_ended_of_itself_is_not_stopped_by_the_stand_down_that_finds_it_gone(
    tmp_path, monkeypatch
):
    """Package 128, step 3 (the lead's reader, on this step's first mend of the door): a
    seat's door whose station was released ends of itself, and the stand-down that waited
    for it then calls `stop()`. With the reader not yet done, `stop()` took her for running
    and marked her stopped: her state said "stopped" for good and her last line "stopped
    from the harbour", and truth 7b-130 waited in vain for "ended" (once on Windows). The
    reader is held here until the stand-down is over, so the order is the same every run."""
    import threading

    from freesail.agents import local
    from freesail.ui import harbour as harbour_mod
    from freesail.ui.harbour import Door

    held = threading.Event()

    class HeldDoor(Door):
        def _read(self) -> None:
            held.wait(30)
            super()._read()

    door = HeldDoor(
        "d1",
        "api",
        "officer of the watch",
        [sys.executable, "-c", f"import sys; sys.exit({local.EXIT_RELEASED})"],
        cwd=tmp_path,
        by="the director",
    )
    try:
        assert door.proc.wait(timeout=30) == local.EXIT_RELEASED
        # the stop's wait for her reader cut short: it is the reader's absence that is
        # tried, not six seconds of it
        monkeypatch.setattr(harbour_mod, "STOP_WAIT_S", 0.3)
        _stood_down(door)  # finds her gone: nothing to stop, and she is closed as ended
        assert door._reader.is_alive()  # by the stand-down's stop, her reader still held
        assert door.stopped is False
        asked = door.state()
        assert asked["state"] == "ended" and asked["code"] == local.EXIT_RELEASED
        assert door.output()[0][-1].endswith("its station was released. ==")
    finally:
        held.set()
        door._reader.join(timeout=30)
    after = door.state()
    assert after["state"] == "ended" and after["code"] == local.EXIT_RELEASED
    lines = door.output()[0]
    assert len(lines) == 1 and lines[0].endswith("its station was released. ==")


def test_the_first_door_of_a_fresh_process_stood_down_is_said_ended_and_released(tmp_path):
    """The same race with nothing held, where it was lost every time: in a fresh process
    the reader's closing words import `freesail.agents.local` for the first time, and the
    stand-down's `stop()` ran in that window (20 in 20 on this step's first mend, the
    lead's reader's count). The process here imports the harbour and nothing of the
    agents, starts one door, stands it down by the harbour's road and prints its state."""
    script = tmp_path / "first_door.py"
    script.write_text(
        "import json, sys, threading\n"
        "from types import SimpleNamespace\n"
        "from freesail.ui.harbour import Door, Harbour\n"
        "import freesail\n"
        "assert 'freesail.agents.local' not in sys.modules\n"
        "print(freesail.__file__)\n"
        "class Desk:\n"
        "    def seat_at(self, station, ship):\n"
        "        return SimpleNamespace(released=True)\n"
        "door = Door('d1', 'api', 'officer of the watch',\n"
        "            [sys.executable, '-c', 'import sys; sys.exit(3)'], by='the director')\n"
        "h = SimpleNamespace(driver=SimpleNamespace(desk=Desk(), lock=threading.Lock()))\n"
        "Harbour._stop_seat_door(h, door)\n"
        "door._reader.join(timeout=60)\n"
        "print(json.dumps([door.stopped, door.state(), door.output()[0][-1]]))\n",
        encoding="utf-8",
    )
    from freesail.agents import local

    assert local.EXIT_RELEASED == 3  # the code the script's door exits with
    for _ in range(3):
        run = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(ROOT),
            env={**os.environ, "PYTHONPATH": str(ROOT)},  # this tree's game, not another's
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        assert run.returncode == 0, run.stderr
        said = run.stdout.strip().splitlines()
        assert Path(said[0]).resolve().parents[1] == ROOT  # the game of this tree
        stopped, state, last = json.loads(said[-1])
        assert stopped is False
        assert state["state"] == "ended" and state["code"] == 3
        assert last.endswith("its station was released. ==")


def test_a_door_whose_reader_never_delivers_is_said_ended_with_what_is_known(tmp_path):
    """Package 128, step 3 (the lead's reader): a door whose process is gone and whose
    reader never reads her output out (it died, or something she started holds her pipe
    open) is not "running" for ever. From the first look that finds her gone she is waited
    for `READ_OUT_WAIT_S` by the door's own clock, held here by the test, and then said
    ended with her exit code and her closing line, written once."""
    import threading

    from freesail.ui import harbour as harbour_mod
    from freesail.ui.harbour import Door

    held = threading.Event()
    now = [1000.0]

    class DeafDoor(Door):
        def _read(self) -> None:
            held.wait(60)  # a reader that does not deliver while the test looks
            super()._read()

        def _now(self) -> float:
            return now[0]

    door = DeafDoor(
        "d1",
        "local",
        "watcher",
        [sys.executable, "-c", "import sys; print('a line'); sys.exit(3)"],
        cwd=tmp_path,
    )
    try:
        assert door.proc.wait(timeout=30) == 3
        assert door.state()["state"] == "running"  # the first look: the wait begins here
        now[0] += harbour_mod.READ_OUT_WAIT_S - 0.01
        waiting = door.state()
        assert waiting["state"] == "running" and waiting["code"] is None
        assert door.output() == ([], 0)
        now[0] += 0.01
        given_up = door.state()
        assert given_up["state"] == "ended" and given_up["code"] == 3
        assert given_up["words"] == "The local runner at the watcher: ended (exit code 3)."
        lines, count = door.output()
        assert count == 1 and lines[0].startswith(
            "== The local runner at the watcher has ended (exit code 3): "
        )
        assert not door.running and door.stopped is False
    finally:
        held.set()
        door._reader.join(timeout=30)
    # the reader, come at last, adds what it read and no second closing line or code
    lines, count = door.output()
    assert count == 2 and lines[1] == "a line"
    assert sum(1 for line in lines if line.startswith("== The ")) == 1
    assert door.state()["code"] == 3


def test_a_door_stopped_from_the_harbour_is_said_stopped_though_its_reader_never_delivers(
    tmp_path, monkeypatch
):
    """A live door stopped at the owner's word, whose reader does not come back within the
    stop's own wait (something she started holds her pipe): she is said stopped when
    `stop()` returns, with her code and "stopped from the harbour", not "running" for the
    reader's ten seconds more (this step's second reader)."""
    import threading

    from freesail.ui import harbour as harbour_mod
    from freesail.ui.harbour import Door

    held = threading.Event()

    class DeafDoor(Door):
        def _read(self) -> None:
            held.wait(60)
            super()._read()

        def _now(self) -> float:
            return 0.0  # the reader's ten seconds never run out: the stop itself closes her

    door = DeafDoor(
        "d1",
        "local",
        "watcher",
        [sys.executable, "-c", "import time; print('up', flush=True); time.sleep(600)"],
        cwd=tmp_path,
    )
    try:
        assert door.running and door.state()["state"] == "running"
        # the stop's wait for the reader cut short: it is the reader's absence that is
        # tried here, not six seconds of it
        monkeypatch.setattr(harbour_mod, "STOP_WAIT_S", 0.5)
        door.stop()
        after = door.state()
        assert not door.running and door.stopped is True
        assert after["state"] == "stopped" and after["code"] is not None
        lines, count = door.output()
        assert count == 1 and lines[0].endswith(": stopped from the harbour. ==")
    finally:
        if door.proc.poll() is None:  # whatever failed above, no child is left sleeping
            door.proc.kill()
            door.proc.wait(timeout=30)
        held.set()
        door._reader.join(timeout=30)
    # the reader, come after the stop's own close, adds what it read after the closing
    # line (the one case where a line follows it) and no second closing line
    lines = door.output()[0]
    assert sum(1 for line in lines if line.startswith("== The ")) == 1
    assert lines[0].startswith("== The ")


def test_a_door_stopped_waits_for_its_reader_and_its_closing_line_is_its_last(
    tmp_path, monkeypatch
):
    """The stop joins the reader before it closes her itself: a reader a little behind
    (held here at her last words, and let go from another thread once the stop waits for
    it) writes those words first and the closing line after them, never the closing line
    with her words after it (this step's fourth reader: the two the other way round passed
    every test). Where the platform gives a door no last words at a stop (Windows ends
    her), the closing line still follows what she said."""
    import threading

    from freesail.ui import harbour as harbour_mod
    from freesail.ui.harbour import Door

    # The stop gives her `STOP_WAIT_S` to answer its Ctrl-C and end, and then ends her: six
    # seconds in the game, which a machine loaded with other jobs may not give a process
    # that has only to print a line and go (the test failed so once, beside other jobs:
    # ended before her last words, she had none). The test asks in what ORDER her lines
    # stand, not how soon she goes: its own bound on that wait is the test's, sixty
    # seconds, and a quiet machine waits none of it.
    monkeypatch.setattr(harbour_mod, "STOP_WAIT_S", 60.0)
    up, held, joining = threading.Event(), threading.Event(), threading.Event()

    class SlowDoor(Door):
        def _add(self, line: str) -> None:
            if line == "released the station":
                held.wait(30)  # her last words, read and not yet written
            super()._add(line)
            if line == "up":
                up.set()

    child = (
        "import time\n"
        "try:\n"
        "    print('up', flush=True)\n"
        "    time.sleep(600)\n"
        "except KeyboardInterrupt:\n"
        "    print('released the station', flush=True)\n"
    )
    door = SlowDoor("d1", "local", "watcher", [sys.executable, "-c", child], cwd=tmp_path)
    join = door._reader.join

    def join_and_say_so(timeout=None):
        joining.set()  # the stop has her process's end and now waits for her reader
        return join(timeout)

    door._reader.join = join_and_say_so
    let_go = threading.Thread(target=lambda: joining.wait(30) and held.set())
    let_go.start()
    try:
        assert up.wait(30)  # she is up and has said so: the stop finds her sleeping
        door.stop()
    finally:
        if door.proc.poll() is None:
            door.proc.kill()
            door.proc.wait(timeout=30)
        held.set()
        let_go.join(timeout=30)
        join(30)
    lines, count = door.output()
    last_words = [] if sys.platform.startswith("win") else ["released the station"]
    assert lines[:-1] == ["up", *last_words] and count == len(lines)
    assert lines[-1].endswith(": stopped from the harbour. ==")
    assert door.state()["state"] == "stopped"


@pytest.mark.skipif(sys.platform.startswith("win"), reason="a door is ended there, not asked")
def test_a_door_hears_the_stop_where_the_harbours_own_ctrl_c_is_ignored(tmp_path):
    """Carried fault 640. A process whose Ctrl-C is ignored hands that on to what it starts: a
    job a shell runs in the background is so, and a harbour started that way started doors
    that never heard its stop: each was ended when the stop's wait ran out, and went without
    its last line (`test_a_door_stopped_waits_for_its_reader...` failed so, every time, run
    from such a job, and not by any race). The scene is played in a process of the test's own
    that ignores its Ctrl-C, as such a job does: the door's program says its last words at
    the stop, at once, and is not ended."""
    import subprocess

    scene = (
        "import json, signal, sys, threading, time\n"
        "signal.signal(signal.SIGINT, signal.SIG_IGN)\n"
        "from freesail.ui.harbour import Door\n"
        "child = ('import time\\n'\n"
        "         'try:\\n'\n"
        "         '    print(\"up\", flush=True)\\n'\n"
        "         '    time.sleep(600)\\n'\n"
        "         'except KeyboardInterrupt:\\n'\n"
        "         '    print(\"released the station\", flush=True)\\n')\n"
        "door = Door('d1', 'local', 'watcher', [sys.executable, '-c', child], cwd=sys.argv[1])\n"
        "until = time.monotonic() + 60\n"
        "while 'up' not in door.output()[0] and time.monotonic() < until:\n"
        "    time.sleep(0.05)\n"
        "began = time.monotonic()\n"
        "door.stop()\n"
        "print(json.dumps({'lines': door.output()[0], 'took': time.monotonic() - began}))\n"
    )
    root = str(Path(__file__).resolve().parent.parent)
    r = subprocess.run(
        [sys.executable, "-c", scene, str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=180,
        cwd=root,
        env=os.environ | {"PYTHONPATH": root},
    )
    assert r.returncode == 0, r.stderr[-800:]
    said = json.loads(r.stdout.strip().splitlines()[-1])
    assert said["lines"][:-1] == ["up", "released the station"], said
    assert said["lines"][-1].endswith(": stopped from the harbour. ==")


def test_a_program_that_is_not_there_is_refused_where_ctrl_c_is_ignored(tmp_path, monkeypatch):
    """The door's reader's finding on carried fault 640's mend: where the harbour's own Ctrl-C
    is ignored a door is started through a line that takes the default back, and through it
    a program that is not there "started" and ended with that line's traceback, where the
    start was refused before. A program that is not there is started as it was, so the
    start is refused as it was; one that is there goes through the line (on Windows
    nothing is wrapped, and the refusal is the same)."""
    import signal

    from freesail.ui import harbour as harbour_mod
    from freesail.ui.harbour import Door

    real = signal.getsignal
    monkeypatch.setattr(
        harbour_mod.signal,
        "getsignal",
        lambda n: signal.SIG_IGN if n == signal.SIGINT else real(n),
    )
    gone = ["no-such-program-of-any-door", "--station", "watcher"]
    assert harbour_mod._hearing_ctrl_c(gone) == gone
    assert harbour_mod._hearing_ctrl_c(["./nope/prog"], None, tmp_path) == ["./nope/prog"]
    there = harbour_mod._hearing_ctrl_c([sys.executable, "-c", "pass"])
    if sys.platform.startswith("win"):
        assert there == [sys.executable, "-c", "pass"]
    else:
        assert there[:2] == [sys.executable, "-c"] and there[3:] == [sys.executable, "-c", "pass"]
    with pytest.raises(FileNotFoundError):
        Door("d1", "local", "watcher", gone, cwd=tmp_path)


def test_two_who_close_a_door_at_once_write_one_closing_line(tmp_path):
    """The closing line and the code are written under a lock (`Door._close`): her reader
    held inside the writing of the closing line while her state is asked for past the
    reader's ten seconds, which closes her too. The second waits at the lock and finds
    her closed; with no lock it would write a second closing line (the lead's reader:
    the lock taken out, nothing failed). The lock is watched, not timed: the test goes on
    when the second closer has come to it."""
    import threading

    from freesail.ui import harbour as harbour_mod
    from freesail.ui.harbour import Door

    in_the_line, let_go = threading.Event(), threading.Event()
    came = threading.Semaphore(0)
    now = [0.0]

    class WatchedLock:
        """The door's own lock, saying each time one comes to it."""

        def __init__(self, lock) -> None:
            self.lock = lock

        def __enter__(self):
            came.release()
            return self.lock.__enter__()

        def __exit__(self, *exc):
            return self.lock.__exit__(*exc)

    class HeldDoor(Door):
        def _read(self) -> None:
            # watched from before anyone can close her: the reader is the first who could
            self._closing = WatchedLock(self._closing)
            super()._read()

        def _add(self, line: str) -> None:
            if line.startswith("== The ") and not in_the_line.is_set():
                in_the_line.set()  # the reader, inside the lock, its line not yet written
                let_go.wait(30)
            super()._add(line)

        def _now(self) -> float:
            return now[0]

    door = HeldDoor(
        "d1", "local", "watcher", [sys.executable, "-c", "import sys; sys.exit(3)"], cwd=tmp_path
    )
    asked: list[dict] = []
    second = threading.Thread(target=lambda: asked.append(door.state()))
    try:
        assert door.proc.wait(timeout=30) == 3
        assert in_the_line.wait(30) and came.acquire(timeout=30)  # the reader, at the lock
        assert door.state()["state"] == "running"  # the first look: the ten seconds begin
        now[0] += harbour_mod.READ_OUT_WAIT_S
        second.start()  # a look past the ten seconds: it closes her too
        assert came.acquire(timeout=30)  # and has come to the lock the reader holds
        assert door.output() == ([], 0)
    finally:
        let_go.set()
        if second.ident is not None:  # started: a failure before it is not hidden by this
            second.join(timeout=30)
        door._reader.join(timeout=30)
    assert asked and asked[0]["state"] == "ended" and asked[0]["code"] == 3
    lines, count = door.output()
    assert count == 1 and lines[0].startswith("== The local runner at the watcher has ended")


def test_a_line_said_to_a_door_whose_process_is_gone_is_refused_as_ended(tmp_path):
    """`say` to a door whose process has gone is refused in the page's own word, "has
    ended", also in the moment before she is read out, when her pane still says
    "running" (the reader held here): "is not running" beside a pane that said running
    read as a contradiction (this step's readers)."""
    import threading

    from freesail.ui.harbour import Door, HarbourError

    held = threading.Event()

    class HeldDoor(Door):
        def _read(self) -> None:
            held.wait(30)
            super()._read()

        def _now(self) -> float:
            return 0.0

    door = HeldDoor(
        "d1", "local", "watcher", [sys.executable, "-c", "import sys; sys.exit(3)"], cwd=tmp_path
    )
    try:
        assert door.proc.wait(timeout=30) == 3
        assert door.state()["state"] == "running"
        with pytest.raises(HarbourError) as refused:
            door.say("are you there")
        assert str(refused.value) == "The local runner at the watcher has ended."
        assert door.output() == ([], 0)  # and her pane takes no "owner>" line
    finally:
        held.set()
        door._reader.join(timeout=30)
    with pytest.raises(HarbourError) as refused:
        door.say("are you there")
    assert str(refused.value) == "The local runner at the watcher has ended."


def test_a_stop_asked_of_a_door_gone_and_not_read_out_closes_her_as_ended(tmp_path, monkeypatch):
    """A door that has died while something she started holds her pipe (her reader held
    here), and the owner presses stop: she is closed there and then, as ended and not as
    stopped, where the press answered "running" for the reader's ten seconds (the lead's
    reader)."""
    import threading

    from freesail.ui import harbour as harbour_mod
    from freesail.ui.harbour import Door

    held = threading.Event()

    class DeafDoor(Door):
        def _read(self) -> None:
            held.wait(60)
            super()._read()

        def _now(self) -> float:
            return 0.0  # the reader's ten seconds never run out: the stop closes her

    door = DeafDoor(
        "d1", "local", "watcher", [sys.executable, "-c", "import sys; sys.exit(1)"], cwd=tmp_path
    )
    try:
        assert door.proc.wait(timeout=30) == 1
        assert door.state()["state"] == "running"
        monkeypatch.setattr(harbour_mod, "STOP_WAIT_S", 0.3)
        door.stop()
        assert door._reader.is_alive()  # closed by the stop, her reader still held
        after = door.state()
        assert after["state"] == "ended" and after["code"] == 1 and door.stopped is False
        lines, count = door.output()
        assert count == 1 and lines[0].endswith("it failed (its last lines say why). ==")
    finally:
        held.set()
        door._reader.join(timeout=30)
    assert door.output()[1] == 1


def test_a_stop_asked_of_a_door_gone_waits_for_her_reader_and_her_closing_line_is_last(tmp_path):
    """The stop of a door already gone gives her reader the stop's own wait before it
    closes her: a reader a little behind (held here, and let go from another thread once
    the stop waits for it) writes her last words first and the closing line after them
    (this step's fifth reader: the wait taken out, the closing line came first and nothing
    failed)."""
    from freesail.ui.harbour import Door

    held, joining = threading.Event(), threading.Event()

    class SlowDoor(Door):
        def _read(self) -> None:
            held.wait(30)
            super()._read()

    door = SlowDoor(
        "d1",
        "local",
        "watcher",
        [sys.executable, "-c", "import sys; print('last words'); sys.exit(1)"],
        cwd=tmp_path,
    )
    join = door._reader.join

    def join_and_say_so(timeout=None):
        joining.set()  # the stop has found her gone and now waits for her reader
        return join(timeout)

    door._reader.join = join_and_say_so
    let_go = threading.Thread(target=lambda: joining.wait(30) and held.set())
    let_go.start()
    try:
        assert door.proc.wait(timeout=30) == 1
        door.stop()
    finally:
        held.set()
        let_go.join(timeout=30)
        join(30)
    assert joining.is_set() and door.stopped is False
    lines, count = door.output()
    assert count == 2 and lines[0] == "last words"
    assert lines[1].endswith("it failed (its last lines say why). ==")
    assert door.state()["state"] == "ended"


def test_a_released_seats_door_that_outlives_its_grace_is_stopped(tmp_path, monkeypatch):
    """`Harbour._stop_seat_door`, the other branch: a seat's door whose station the game
    has released is given its grace to end of itself, and one that does not is stopped:
    said stopped, with "stopped from the harbour" (this step's third reader: a copy that
    never stopped it passed every test)."""
    from freesail.ui import harbour as harbour_mod
    from freesail.ui.harbour import Door

    up = threading.Event()

    class SaysWhenUp(Door):
        def _add(self, line: str) -> None:
            super()._add(line)
            if line == "up":
                up.set()

    door = SaysWhenUp(
        "d1",
        "api",
        "officer of the watch",
        [sys.executable, "-c", "import time; print('up', flush=True); time.sleep(600)"],
        cwd=tmp_path,
        by="the director",
    )
    try:
        assert up.wait(30) and door.running
        monkeypatch.setattr(harbour_mod, "SEAT_DOOR_GRACE_S", 0.3)  # the grace, not twenty seconds
        _stood_down(door)
        after = door.state()
        assert not door.running and door.stopped is True
        assert after["state"] == "stopped" and after["code"] is not None
        assert door.output()[0][-1].endswith(": stopped from the harbour. ==")
    finally:
        if door.proc.poll() is None:
            door.proc.kill()
            door.proc.wait(timeout=30)
        door._reader.join(timeout=30)


def test_a_door_that_dies_is_said_so_in_its_pane(tmp_path):
    port = Port(tmp_path, {"doors": {"local": {"endpoint": "http://127.0.0.1:9"}}})
    live = Live(port)
    try:
        import httpx

        with httpx.Client(base_url=live.url, timeout=60, headers=live.page) as c:
            refused = c.post("/api/harbour/doors", json={"door": "local", "station": "watcher"})
            assert refused.status_code == 400 and "Start a game first" in refused.json()["detail"]
            c.post("/api/harbour/start", json={"scenario": "data/scenarios/lesson-falmouth.yaml"})
            d = c.post("/api/harbour/doors", json={"door": "local", "station": "watcher"}).json()
            assert d["state"] == "running" and d["words"].startswith(
                "The local runner at the watcher"
            )
            # until the harbour has the door's exit code, not only until its process is gone
            # (package 128, step 3: it says "ended" from the process's exit and has the code
            # and the last line only when its reader has read the output out)
            out = _until(
                lambda: (
                    (r := c.get(f"/api/harbour/doors/{d['id']}").json())["state"] == "ended"
                    and r["code"] is not None
                    and r
                )
            )
            assert out["code"] == 2  # the local runner's EXIT_UNREACHABLE
            assert out["output"][-1].startswith(
                "== The local runner at the watcher has ended (exit code 2): it could not reach"
            )
            api = c.post("/api/harbour/doors", json={"door": "api", "station": "captain"})
            assert api.status_code == 400 and "Name the API door's model" in api.json()["detail"]
    finally:
        live.close()


def test_the_api_door_started_from_the_harbour_seats_its_station_and_is_stopped(
    tmp_path, monkeypatch
):
    """The API door as the server's subprocess, with its model and flags from the settings
    and its key from the environment it inherits (never the settings): seated at the
    watcher's station through the game's own consent records, shown held by its model in
    the harbour's state, stopped from the harbour with its station released."""
    pytest.importorskip("anthropic")
    from messages_api import MODEL, MessagesServer

    from freesail.agents import consent

    key = "a-test-key-of-no-account-0123456789"
    with MessagesServer(key) as api:
        port = Port(
            tmp_path,
            {"doors": {"api": {"model": MODEL, "flags": ["--base-url", api.url]}}},
        )
        consent.Record(MODEL, "a test runtime", "2026-10-18", consent.YES, answer="Yes.").write(
            port.records
        )
        monkeypatch.setenv("FREESAIL_API_KEY", key)
        monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.null.Keyring")
        live = Live(port)
        try:
            import httpx

            with httpx.Client(base_url=live.url, timeout=60, headers=live.page) as c:
                c.post(
                    "/api/harbour/start", json={"scenario": "data/scenarios/lesson-falmouth.yaml"}
                )
                d = c.post("/api/harbour/doors", json={"door": "api", "station": "watcher"}).json()

                def held() -> Any:
                    st = c.get("/api/harbour/state").json()["stations"]
                    return [s for s in st if s["station"] == "watcher" and s["holder"] == MODEL]

                try:
                    seated = _until(held, 90)
                except AssertionError:
                    out = c.get(f"/api/harbour/doors/{d['id']}").json()["output"]
                    raise AssertionError("\n".join(out)) from None
                assert seated[0]["door"] == "api"
                pane = c.get(f"/api/harbour/doors/{d['id']}").json()
                assert any(
                    "credential store" not in ln and "environment" in ln for ln in pane["output"]
                )
                assert not any(key in ln for ln in pane["output"])
                stopped = c.post(f"/api/harbour/doors/{d['id']}/stop").json()
                assert stopped["state"] == "stopped"
                with port.driver.lock:
                    assert port.driver.world.agents["watcher"].agent.released
                out = c.get(f"/api/harbour/doors/{d['id']}").json()["output"]
                assert out[-1].endswith("stopped from the harbour. ==")
        finally:
            live.close()


def test_truth_7_773_a_game_ended_closes_the_doors_of_its_models_stations(tmp_path, monkeypatch):
    """The end of a game closes every door the harbour started as the harbour closes one
    (`stop_door`): the API door seated at the watcher's station is stopped, its station
    released in the game that ended, and the harbour holds no station and no game after."""
    pytest.importorskip("anthropic")
    from messages_api import MODEL, MessagesServer

    from freesail.agents import consent

    key = "a-test-key-of-no-account-0123456789"
    with MessagesServer(key) as api:
        port = Port(
            tmp_path,
            {"doors": {"api": {"model": MODEL, "flags": ["--base-url", api.url]}}},
        )
        consent.Record(MODEL, "a test runtime", "2026-10-18", consent.YES, answer="Yes.").write(
            port.records
        )
        monkeypatch.setenv("FREESAIL_API_KEY", key)
        monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.null.Keyring")
        live = Live(port)
        try:
            import httpx

            with httpx.Client(base_url=live.url, timeout=60, headers=live.page) as c:
                c.post(
                    "/api/harbour/start", json={"scenario": "data/scenarios/lesson-falmouth.yaml"}
                )
                played = port.driver.world
                d = c.post("/api/harbour/doors", json={"door": "api", "station": "watcher"}).json()

                def held() -> Any:
                    st = c.get("/api/harbour/state").json()["stations"]
                    return [s for s in st if s["station"] == "watcher" and s["holder"] == MODEL]

                try:
                    _until(held, 90)
                except AssertionError:
                    out = c.get(f"/api/harbour/doors/{d['id']}").json()["output"]
                    raise AssertionError("\n".join(out)) from None
                # asked first: the refusal says the stand-down will save the game
                asked = c.post("/api/harbour/end", json={})
                assert asked.status_code == 409
                assert asked.json()["detail"].endswith(
                    "The models' stations are stood down first, and each stand-down saves the "
                    "game as it stands then, among your saves."
                )
                before = {p.stem for p in (tmp_path / "saves").glob("*.json")}
                ended = c.post("/api/harbour/end", json={"lose_unsaved": True})
                assert ended.status_code == 200, ended.text
                # and the end names the save the stand-down wrote, told apart from the player's
                made = sorted({p.stem for p in (tmp_path / "saves").glob("*.json")} - before)
                assert len(made) == 1, made
                assert ended.json()["lines"] == [
                    "The game is ended.",
                    "The models' stations were stood down, and the game as it stood then was "
                    f"saved as {made[0]}, among your saves.",
                ]
                door = c.get(f"/api/harbour/doors/{d['id']}").json()
                assert door["state"] == "stopped"
                assert door["output"][-1].endswith("stopped from the harbour. ==")
                assert played.agents["watcher"].agent.released
                # said in the ended game's log, before the world was let go
                stood = [e for e in played.log if e.kind == "agent.stopped"]
                assert len(stood) == 1 and stood[0].text.startswith(
                    "The watcher stood down by the API door: "
                ), [e.text for e in stood]
                assert "The station is released" in stood[0].text
                assert played.log[len(played.log) - 1] is stood[0]
                state = c.get("/api/harbour/state").json()
                assert state["game"]["started"] is False and state["stations"] == []
                assert port.driver.world is not played
        finally:
            live.close()


SECOND = "made-up-model-8"  # a second name of no model


def test_a_door_is_started_for_a_station_with_a_model_chosen_from_the_settings_list(
    tmp_path, monkeypatch
):
    """Package 96b, step 9 (docs/design/Design-Harbour.md §2.6; the owner's point of
    2026-10-18: two models at two stations wanted two settings files). One settings file
    names the API door's model and a second beside it (`doors.api.models`); the page's
    state offers both; a door started for a station with the second chosen is that model's
    door (its name and its dialect on the door's own command line, no seat's fold), is
    seated through the game's own consent records as any door is, and is shown holding
    the station; a model the settings do not name is refused in words and no door is
    started, and so is a model named for the local runner."""
    pytest.importorskip("anthropic")
    from messages_api import MODEL, MessagesServer

    from freesail.agents import consent

    key = "a-test-key-of-no-account-0123456789"
    with MessagesServer(key, models={MODEL: MODEL, SECOND: SECOND}) as api:
        port = Port(
            tmp_path,
            {
                "doors": {
                    "api": {
                        "model": MODEL,
                        "models": [SECOND],
                        "flags": ["--base-url", api.url],
                        "seat_budget_tokens": "80000",
                    }
                }
            },
        )
        argv = port.harbour.door_argv("api", "watcher", model=SECOND)
        assert argv[argv.index("--model") + 1] == SECOND and "--budget-tokens" not in argv
        own = port.harbour.door_argv("api", "watcher")  # the door's own model, as before
        assert own[own.index("--model") + 1] == MODEL
        consent.Record(SECOND, "a test runtime", "2026-11-15", consent.YES, answer="Yes.").write(
            port.records
        )
        monkeypatch.setenv("FREESAIL_API_KEY", key)
        monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.null.Keyring")
        live = Live(port)
        try:
            import httpx

            with httpx.Client(base_url=live.url, timeout=60, headers=live.page) as c:
                # the models are the settings', given to the page by the settings' route;
                # the page's state carries no model's name of the settings (truth 7b-110)
                state = c.get("/api/harbour/state")
                assert "models" not in state.json()
                assert MODEL not in state.text and SECOND not in state.text
                api_door = c.get("/api/harbour/settings").json()["settings"]["doors"]["api"]
                assert (api_door["model"], api_door["models"]) == (MODEL, [SECOND])
                c.post(
                    "/api/harbour/start", json={"scenario": "data/scenarios/lesson-falmouth.yaml"}
                )
                for body in (
                    {"door": "api", "station": "watcher", "model": "a-model-nobody-named"},
                    {"door": "local", "station": "watcher", "model": SECOND},
                ):
                    r = c.post("/api/harbour/doors", json=body)
                    assert r.status_code == 400, r.text
                assert c.get("/api/harbour/state").json()["doors"] == []
                d = c.post(
                    "/api/harbour/doors",
                    json={"door": "api", "station": "watcher", "model": SECOND},
                ).json()

                def held() -> Any:
                    st = c.get("/api/harbour/state").json()["stations"]
                    return [s for s in st if s["station"] == "watcher" and s["holder"] == SECOND]

                try:
                    seated = _until(held, 90)
                except AssertionError:
                    out = c.get(f"/api/harbour/doors/{d['id']}").json()["output"]
                    raise AssertionError("\n".join(out)) from None
                assert seated[0]["door"] == "api"
                assert c.post(f"/api/harbour/doors/{d['id']}/stop").json()["state"] == "stopped"
        finally:
            live.close()


def test_the_scenarios_plan_of_its_stations_and_the_other_captains_are_in_the_state(port, client):
    """Package 96b, step 9: what the stations' table is drawn from. The scenario's
    `stations:` (which the game reads only for the player's seat) comes to the page as the
    plan of the game started; the other ships with a captain of their own are named, each
    a station a door may ask for; a game from a scenario that says nothing has no plan."""
    port.place.mkdir(parents=True, exist_ok=True)
    mine = port.place / "planned.yaml"
    mine.write_text(
        (SCENARIOS / "tender.yaml").read_text(encoding="utf-8")
        + "\nstations:\n  officer: model\n  master: rules\n",
        encoding="utf-8",
    )
    r = client.post("/api/harbour/start", json={"scenario": str(mine)})
    assert r.status_code == 200, r.text
    game = client.get("/api/harbour/state").json()["game"]
    assert game["chosen"]["plan"] == {"officer": "model", "master": "rules"}
    assert game["captains"] == ["Raven"]
    client.post("/api/harbour/start", json={"scenario": "data/scenarios/first-passage.yaml"})
    game = client.get("/api/harbour/state").json()["game"]
    assert game["chosen"]["plan"] == {} and game["captains"] == []


def test_the_harbours_list_of_captains_names_only_ships_the_deck_knows_by_name(port, client):
    """Carried fault 636 (player A, reading the boats' bundle): `game.captains` in the harbour's
    answer named every ship with a captain of her own by her true name, and the page drew a
    row for each: an enemy the lookout had only as "a cutter" among them. The player's tender
    is listed at the opening (the scenario's order that puts her under the ship's orders is
    due, the clock not yet run) and while the game runs (she is under its orders); the
    privateer is never listed while the deck has not her name for certain.

    Carried fault 649 (the door's reader): a name hailed across the water lists nobody. An
    honest stranger hailed was listed and a liar, who gives a name not hers, was not: the
    list told the one from the other where the deck cannot. A friend who has answered the
    private signal right is had for certain, and is listed."""
    from freesail.world import lookout

    def listed() -> list[str]:
        return client.get("/api/harbour/state").json()["game"]["captains"]

    client.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    assert listed() == ["Raven"]
    with port.driver.lock:
        port.driver.world.run(120)
    assert listed() == ["Raven"]
    again = {"scenario": "data/scenarios/first-action.yaml", "lose_unsaved": True}
    r = client.post("/api/harbour/start", json=again)
    assert r.status_code == 200, r.text
    assert listed() == []  # at the opening nothing is listed by her nation, or at all
    w = port.driver.world
    with port.driver.lock:
        w.run(120)
    assert w.lookout.sail_name("sail:renard") == "a cutter"
    assert listed() == []
    renard = w.vessels.find("Renard")
    assert renard is not None  # she is there, and has a captain of her own
    deck = str(w.own.id)
    with port.driver.lock:
        # hailed, she gives her own name: the deck has it, by her word only
        w.lookout._sail_ident = {"sail:renard": {"name": "Renard", "how": "by hail", "tick": 120}}
        assert lookout.name_had(w, renard, deck) and not lookout.name_sure(w, renard, deck)
        assert port.harbour._captains(w) == []
        # hailed, she gives another's: the same answer, so the list tells no liar
        w.lookout._sail_ident = {"sail:renard": {"name": "Active", "how": "by hail", "tick": 120}}
        assert port.harbour._captains(w) == []
        # the private signal answered right: had for certain
        w.lookout._sail_ident = {
            "sail:renard": {"name": "Renard", "how": "by the private signal", "tick": 120}
        }
        assert port.harbour._captains(w) == ["Renard"]


def test_only_a_seated_station_is_held_and_the_game_refuses_a_hostile_captains_seat(
    port, client, monkeypatch
):
    """Package 96b, step 9, mended (the independent reader's findings): the page's state
    passes on each seat's phase and its ship. A seat in its consent conversation is not a
    station held, and a seat stopped (a consent declined, a door stopped before an answer)
    is nobody's; another ship's captain asked for is said with her name, not on the
    player's own captain's row. And a row the page offers changes nothing of what the game
    admits: a model asked for as the captain of an enemy of the player's ship is refused
    by the game in its own words, before any station is made.

    Package 117 turned `seats.ADVERSARIAL_SEATS_CONSENTED`: the refusal is the gate's while
    the flag is not turned, and is held so here; at the end, the flag turned, the same seat
    is admitted to its consent conversation (a station in its consent phase, nobody's
    until it answers)."""
    from freesail.world import seats as seat_rules

    monkeypatch.setattr(seat_rules, "ADVERSARIAL_SEATS_CONSENTED", False)
    client.post("/api/harbour/start", json={"scenario": "data/scenarios/first-action.yaml"})
    # (carried fault 636: the page's list names only a ship whose name the player's deck has;
    # the Renard is "a cutter" to the lookout, and is not offered. Asked for by hand, by her
    # name, the game answers as it did.)
    assert client.get("/api/harbour/state").json()["game"]["captains"] == []
    seat = {"model_name": "made-up-b", "door": "api", "ship": "Renard"}
    r = client.post("/api/agents/captain", json=seat)
    assert r.status_code == 403 and "the game seats no model as the captain of the Renard" in r.text
    assert client.get("/api/harbour/state").json()["stations"] == []
    client.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"})
    client.post("/api/agents/officer", json={"model_name": "made-up-a", "door": "api"})
    client.post(
        "/api/agents/captain", json={"model_name": "made-up-b", "door": "api", "ship": "Raven"}
    )

    def seats() -> list[tuple[str, str, str, str]]:
        st = client.get("/api/harbour/state").json()["stations"]
        return [(s["station"], s["ship"], s["holder"], s["phase"]) for s in st]

    assert seats() == [
        ("officer of the watch", "", "made-up-a", "consent"),
        ("captain", "Raven", "made-up-b", "consent"),
    ]
    desk = port.driver.desk
    for held in list(desk.seats.values()):
        with port.driver.lock:
            desk.release(held.station, "stopped by the test", held.key, held.ship)
    assert seats() == [
        ("officer of the watch", "", "made-up-a", "stopped"),
        ("captain", "Raven", "made-up-b", "stopped"),
    ]
    monkeypatch.setattr(seat_rules, "ADVERSARIAL_SEATS_CONSENTED", True)
    client.post("/api/harbour/start", json={"scenario": "data/scenarios/first-action.yaml"})
    r = client.post("/api/agents/captain", json=seat)
    assert r.status_code == 200, r.text
    assert seats() == [("captain", "Renard", "made-up-b", "consent")]


# ---------------------------------------------------------------------------
# The page in the browser
# ---------------------------------------------------------------------------


def chromium_path() -> str | None:
    named = os.environ.get("FREESAIL_CHROMIUM")
    if named and Path(named).exists():
        return named
    folder = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if folder and (Path(folder) / "chromium").exists():
        return str(Path(folder) / "chromium")
    return None


@pytest.fixture
def browser_page(tmp_path):
    sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
    port = Port(tmp_path)
    live = Live(port)
    try:
        pw = sync_api.sync_playwright().start()
    except Exception as e:  # noqa: BLE001
        live.close()
        pytest.skip(f"Playwright could not start: {e}")
    try:
        browser = pw.chromium.launch(headless=True, executable_path=chromium_path())
    except Exception as e:  # noqa: BLE001
        pw.stop()
        live.close()
        pytest.skip(f"no browser for Playwright here: {e}")
    errors: list[str] = []
    try:
        pg = browser.new_page(viewport={"width": 1280, "height": 1000})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        yield pg, live, port, errors
    finally:
        browser.close()
        pw.stop()
        live.close()


# Package 128, step 3 (line 16): what a save in the maker's page is waited by. The tests
# clicked, waited ten seconds for the page to say it was busy and sixty for it to say it
# was not; the round trip's saves take 55 to 61 seconds on an idle build machine and 71 to
# 76 on a busy one (the save proves the scenario by making its whole game, beside a game
# already running), so the sixty was the machine's and failed three runs in four under
# load. The wait is drawn from what the page itself reports, in its own order: the answer
# to the save it posted (the one request the click makes on that route), then its busy
# word put down, which it does when the lists and the form are read back. Each is given
# five minutes, some four times the slowest save seen: a bound against a page that never
# answers, not the measure of a save. What a save costs is measured in its work: it proves
# the scenario once, by one making of its game (`_proofs`, counted in the round trip), so
# that a save made to prove twice fails by its count on any machine, where the sixty
# seconds failed it only on a quiet one.
SAVE_ANSWERED_MS = 300_000


def _proofs(monkeypatch) -> list[str]:
    """Every proof the harbour makes from here on, written down by its source: the harbour
    runs in this process, on the server's thread."""
    made: list[str] = []
    plain = Harbour.prove

    def prove(self, fields, source=""):
        made.append(source)
        return plain(self, fields, source)

    monkeypatch.setattr(Harbour, "prove", prove)
    return made


def _save_in_the_maker(pg) -> None:
    """Click the maker's save and wait for the page to have done with it: saved, by the
    server's own answer, and the page at rest again."""

    def the_saves_answer(r) -> bool:
        return r.request.method == "POST" and urlsplit(r.url).path == "/api/harbour/scenario"

    with pg.expect_response(the_saves_answer, timeout=SAVE_ANSWERED_MS) as answer:
        pg.click("#btn-m-save")
        # the page says it is busy from the click itself, and until the lists are read back
        assert pg.evaluate("window.freesailHarbour.busy") is True
    said = answer.value
    assert said.status == 200, f"the save was answered {said.status}: {said.text()[:400]}"
    pg.wait_for_function("window.freesailHarbour.busy === false", timeout=SAVE_ANSWERED_MS)


def test_fault_443_in_the_browser_it_is_chosen_in_all_three_places(browser_page):
    """The settings, the start's form and the scenario maker, as a player finds them."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    # the settings, and the start's form filled from them
    pg.click("nav.tabs button[data-tab=settings]")
    chosen = '#settings [data-set="game.crewed.stationed"]'
    assert pg.input_value(chosen) == ""
    pg.select_option(chosen, "always")
    pg.click("#btn-settings-save")
    pg.wait_for_function(
        "document.getElementById('st-words').textContent.indexOf('Kept in') === 0", timeout=60_000
    )
    assert S.load_settings(port.settings_path)["game"]["crewed"]["stationed"] == "always"
    pg.reload()
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    assert pg.input_value("#s-crewed-stationed") == "always"
    # the maker: chosen, the key is written beside the cap and the closed part's line says it (one
    # saved with nothing chosen is the file as it was: the four scenarios' round trip)
    pg.click("nav.tabs button[data-tab=maker]")
    sea = "#maker fieldset[data-part=sea]"
    line = f"{sea} [data-line=sea]"
    pg.select_option("#m-pick", "data/scenarios/smack-falmouth.yaml")
    pg.click("#btn-m-read")
    pg.wait_for_function(
        "document.getElementById('m-source').textContent.indexOf('smack-falmouth') >= 0"
    )
    assert "however far off" not in pg.inner_text(line)
    pg.click(f"{sea} > legend")
    assert pg.input_value('#maker [data-field="crewed.stationed"]') == ""
    pg.fill('#maker [data-field="crewed.cap"]', "6")
    pg.select_option('#maker [data-field="crewed.stationed"]', "always")
    pg.fill("#m-name", "always")
    _save_in_the_maker(pg)
    got = port.harbour.read_scenario(str(port.place / "always.yaml"))
    assert got["fields"]["crewed"] == {"cap": 6, "stationed": "always"}
    said = pg.text_content(line)
    assert "crewed ships: 6 at once within four miles, and one with someone seated aboard" in said
    assert "however far off" in said and not errors


def test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip(
    browser_page, monkeypatch
):
    pg, live, port, errors = browser_page
    proofs = _proofs(monkeypatch)
    pg.goto(live.url + "/")
    assert pg.url.endswith("/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    assert pg.inner_text("#status") == "no game yet"
    # a game with a seat and a director's brief
    pg.click("nav.tabs button[data-tab=game]")
    pg.select_option("#s-scenario", "data/scenarios/directed-passage.yaml")
    pg.select_option("#s-seat", "officer")
    assert not pg.is_visible("#s-brief")  # behind "more for this game" (package 96b, step 3)
    pg.click("#s-more summary")
    pg.select_option("#s-brief", "dispatches")
    pg.click("#btn-start")
    pg.wait_for_selector("#btn-to-game:not([hidden])", timeout=60_000)
    pg.wait_for_function(
        "document.getElementById('g-director').textContent === 'The dispatches'", timeout=10_000
    )
    pg.wait_for_function(
        "document.getElementById('g-stations').textContent.indexOf('officer of the watch') >= 0",
        timeout=10_000,
    )
    assert pg.inner_text("#status") == "a game in play"
    # the maker: each of the owner's scenarios read into the form and saved, byte for byte
    pg.click("nav.tabs button[data-tab=maker]")
    for stem in THE_FOUR:
        pg.select_option("#m-pick", f"data/scenarios/{stem}.yaml")
        pg.click("#btn-m-read")
        pg.wait_for_function(
            f"document.getElementById('m-source').textContent.indexOf('{stem}') >= 0"
        )
        before = len(proofs)
        _save_in_the_maker(pg)
        assert len(proofs) == before + 1, proofs[before:]  # a save proves once
        assert not pg.is_visible("#m-refusal"), pg.inner_text("#m-refusal")
        saved = port.place / f"{stem}.yaml"
        assert saved.read_bytes() == (SCENARIOS / f"{stem}.yaml").read_bytes(), stem
    # one field changed in the form: that field alone written again (the part opened
    # first: the sheet is folded, package 96b, step 4)
    assert not pg.is_visible('#maker [data-field="seed"]')
    pg.click("#maker fieldset[data-part=day] > legend")
    pg.fill('#maker [data-field="seed"]', "11")
    pg.fill("#m-name", "dispatches-11")
    before = len(proofs)
    _save_in_the_maker(pg)
    assert len(proofs) == before + 1, proofs[before:]
    old = (SCENARIOS / "dispatches-falmouth.yaml").read_text(encoding="utf-8")
    new = (port.place / "dispatches-11.yaml").read_text(encoding="utf-8")
    assert new == old.replace("\nseed: 7\n", "\nseed: 11\n")
    # the game's page reads the game started
    pg.goto(live.url + "/")
    pg.wait_for_function(GAME_IN_THE_PAGE, timeout=PAGE_OPEN_MS)
    assert "schooner" in pg.inner_text("#ship-name")
    assert errors == []


def test_in_the_browser_the_list_is_by_shelf_and_the_tests_scenarios_come_with_the_tick(
    browser_page,
):
    """Package 96b, step 1: the page's scenarios by shelf, the lessons first; no gate's day
    in the list until the tick box asks for the scenarios kept for tests and gates; the
    sentence of the scenario chosen said under the list; no boat among the ships."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=game]")
    shelves = pg.eval_on_selector_all("#s-scenario optgroup", "els => els.map(e => e.label)")
    assert shelves[:2] == ["Begin here", "Lessons"] and "Kept for tests and gates" not in shelves
    listed = pg.eval_on_selector_all("#s-scenario option", "els => els.map(e => e.value)")
    assert listed[:2] == [
        "data/scenarios/first-passage.yaml",
        "data/scenarios/lesson-landfall.yaml",
    ]
    assert "data/scenarios/gate-4c-day.yaml" not in listed
    assert "data/scenarios/squadron.yaml" not in listed
    assert "chapter 7" in pg.inner_text("#s-says")
    pg.select_option("#s-scenario", "data/scenarios/first-action.yaml")
    assert "privateer" in pg.inner_text("#s-says") and "first-action.yaml" in pg.inner_text(
        "#s-says"
    )
    pg.check("#s-tests")
    listed = pg.eval_on_selector_all("#s-scenario option", "els => els.map(e => e.value)")
    assert "data/scenarios/gate-4c-day.yaml" in listed
    assert pg.input_value("#s-scenario") == "data/scenarios/first-action.yaml"  # the choice kept
    made = pg.eval_on_selector_all("#m-pick option", "els => els.map(e => e.value)")
    assert "data/scenarios/gate-4c-day.yaml" in made
    pg.uncheck("#s-tests")
    listed = pg.eval_on_selector_all("#s-scenario option", "els => els.map(e => e.value)")
    assert "data/scenarios/gate-4c-day.yaml" not in listed
    ships = pg.eval_on_selector_all("#s-ship option", "els => els.map(e => e.value)")
    assert "data/ships/cutter.yaml" in ships and not [s for s in ships if "boat-" in s]
    assert errors == []


def test_in_the_browser_the_page_opens_on_begin_and_the_first_game_is_one_button(browser_page):
    """Package 96b, step 2: a fresh page opens on the first panel, with no form on it: the
    first game named, the four lessons numbered in the primer's order, no saved game where
    there is none, and the way to all the games. The first game's button starts it and
    goes to the game's page, the clock held; back at the harbour the panel leads with the
    game in play."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    assert pg.is_visible("section[data-page=begin]") and not pg.is_visible("#start-form")
    assert (
        pg.locator("section[data-page=begin] input, section[data-page=begin] select").count() == 0
    )
    assert pg.inner_text("#btn-b-first") == "begin: A first passage"
    assert "chapter 7" in pg.inner_text("#b-first-says")
    lessons = pg.eval_on_selector_all("#b-lessons button", "els => els.map(e => e.textContent)")
    assert lessons == [
        "A landfall on one headland",
        "The officer's own reckoning, off the Lizard",
        "Pilot water, Black Head to Falmouth road",
        "A night off a lee shore, the Nare Head to the Deadman",
    ]
    assert not pg.is_visible("#b-save") and not pg.is_visible("#b-playing")
    pg.click("#btn-b-all")
    assert pg.is_visible("#start-form")
    pg.click("nav.tabs button[data-tab=begin]")
    pg.click("#btn-b-first")
    pg.wait_for_url(live.url + "/", timeout=60_000)  # the game's page, before it is asked
    pg.wait_for_function(
        "document.getElementById('ship-name') && "
        "document.getElementById('status').textContent === 'connected'",
        timeout=60_000,
    )
    assert not pg.url.endswith("/harbour")
    with port.driver.lock:
        assert port.driver.world.scenario.name == "A first passage"
        assert not port.driver.running and port.driver.world.clock.tick == 0
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=begin]")
    pg.wait_for_selector("#b-playing:not([hidden])", timeout=10_000)
    assert "A first passage" in pg.inner_text("#b-playing-says")
    assert "held" in pg.inner_text("#b-playing-says")
    # a lesson that is the officer's own seats the player at the officer's station
    pg.click("#b-lessons button[data-path='data/scenarios/lesson-reckoning.yaml']")
    pg.wait_for_url(live.url + "/", timeout=60_000)
    pg.wait_for_function(
        "document.getElementById('status').textContent === 'connected'", timeout=60_000
    )
    with port.driver.lock:
        seat = port.driver.world.player_seat
        assert seat is not None and "officer" in seat.station.name
    assert errors == []


def test_in_the_browser_a_game_says_what_it_is_and_a_save_is_taken_up_from_the_list(
    browser_page,
):
    """Package 96b, step 3: the new game's panel as three choices and "more": the scenario
    chosen says its own lines before the start; the ships to be aboard are offered where
    the scenario has one; the rest is behind a step; a bare ship takes a wind and a
    heading; and a saved game is picked from the list of the saves place."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=game]")
    pg.wait_for_function(
        "document.getElementById('s-lines').textContent.indexOf('A first passage') >= 0"
    )
    assert not pg.is_visible("#s-aboard") and not pg.is_visible("#s-seed")
    assert not pg.is_visible("#s-wind") and not pg.is_visible("#s-load-pick")
    pg.check("#s-tests")
    pg.select_option("#s-scenario", "data/scenarios/tender.yaml")
    pg.wait_for_selector("#s-aboard", state="visible", timeout=10_000)
    assert "Brixham" in pg.inner_text("#s-lines") or "50°" in pg.inner_text("#s-lines")
    pg.select_option("#s-aboard", "Raven")
    pg.click("#btn-start")
    pg.wait_for_selector("#btn-to-game:not([hidden])", timeout=60_000)
    assert "Following the Raven." in pg.inner_text("#start-words")
    # a save written by the game in play is in the list, and is taken up from it
    assert port.driver.save("step-three").kind == "driver.saved"
    pg.select_option("#s-from", "load")
    pg.wait_for_function(
        "Array.prototype.some.call(document.getElementById('s-load-pick').options, "
        "function (o) { return o.value === 'step-three'; })",
        timeout=10_000,
    )
    assert str(port.tmp / "saves") in pg.inner_text("#s-load-says")
    pg.select_option("#s-load-pick", "step-three")
    assert pg.input_value("#s-load") == "step-three"
    pg.click("#btn-start")
    pg.wait_for_function(
        "document.getElementById('start-words').textContent.indexOf('step-three') >= 0",
        timeout=60_000,
    )
    assert "refusal" not in (pg.get_attribute("#start-words", "class") or "")
    # a bare ship: her wind and her heading beside her
    pg.select_option("#s-from", "ship")
    assert pg.is_visible("#s-wind") and not pg.is_visible("#s-lines")
    pg.select_option("#s-ship", "data/ships/frigate-36.yaml")
    pg.fill("#s-wind", "0,15")
    pg.fill("#s-heading", "293")
    pg.click("#btn-start")
    pg.wait_for_function(
        "document.getElementById('g-title').textContent === 'Open water'", timeout=60_000
    )
    with port.driver.lock:
        opening = next(e.text for e in port.driver.world.log if e.kind == "world.start")
    assert "Wind N, 15 knots" in opening and "(293°)" in opening
    assert errors == []


def test_in_the_browser_the_sheet_is_folded_and_each_part_says_what_is_set(browser_page):
    """Package 96b, step 4 (docs/design/Design-Harbour.md §2.3): "change this scenario" on
    the game tab reads it into the sheet; every part is closed to a line written from the
    fields, so that the whole scenario reads with nothing opened (the squadron and the
    weather's system that the form has no field for among them); a part's name opens it,
    and a field changed changes its line; saved with nothing changed it is the same file;
    a written brief touched in the form keeps the examples the form does not show; and the
    game in play is a line at the head of every tab."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    assert pg.inner_text("#in-play-line") == "no game yet" and not pg.is_visible("#g-title")
    pg.click("nav.tabs button[data-tab=game]")
    pg.select_option("#s-scenario", "data/scenarios/blockade.yaml")
    pg.click("#btn-s-change")
    pg.wait_for_function("document.getElementById('m-source').textContent.indexOf('blockade') >= 0")
    assert pg.is_visible("#maker") and pg.is_visible("#in-play-line")
    parts = pg.eval_on_selector_all(
        "#maker fieldset[data-part]", "els => els.map(e => e.getAttribute('data-part'))"
    )
    assert parts == [
        "day",
        "ship",
        "start",
        "papers",
        "weather",
        "ships",
        "sea",
        "orders",
        "stations",
    ]
    assert pg.locator("#maker fieldset[data-part]:not(.folded)").count() == 0
    assert not pg.is_visible('#maker [data-field="seed"]') and not pg.is_visible("#m-ships")

    def line(part: str) -> str:
        return pg.inner_text(f'#maker [data-line="{part}"]')

    assert (
        line("day") == '"The blockade of Brest blown off"; 12 June 1805, 10:00; seed 7; of Britain.'
    )
    assert line("ship").startswith("The frigate-36; her file's own fit of guns; a glass aboard")
    assert "on the chart of channel-west; heading 20°" in line("start")
    assert "one weather system written out (the low)" in line("weather").lower()
    assert line("ships") == (
        "Three ships: Naiad of Britain, a frigate; Nimble of Britain, a brig-sloop; "
        "Hortense of France, a frigate; the inshore squadron, a squadron in line ahead "
        "(naiad, nimble)."
    )
    assert line("sea").startswith("Four ports: brest, falmouth, plymouth, torbay")
    assert "first order: set plain sail" in line("orders") and "Ushant" in line("orders")
    assert line("stations") == "You are the captain; nobody else is said; no director."
    # a part opened by its name; a field changed changes its line
    pg.click("#maker fieldset[data-part=day] > legend")
    assert pg.is_visible('#maker [data-field="seed"]')
    pg.fill('#maker [data-field="seed"]', "11")
    assert "seed 11" in line("day")
    pg.click("#btn-m-open")
    assert pg.is_visible("#m-ships") and pg.is_visible("#m-chart")
    pg.click("#btn-m-close")
    assert pg.locator("#maker fieldset[data-part]:not(.folded)").count() == 0
    # read again and saved with nothing changed: the same file, the squadron and all
    pg.click("#btn-m-read")
    pg.wait_for_function("window.freesailHarbour.foldLines && true")
    pg.wait_for_function(
        "document.querySelector('#maker [data-line=day]').textContent.indexOf('seed 7') >= 0"
    )
    _save_in_the_maker(pg)
    assert not pg.is_visible("#m-refusal"), pg.inner_text("#m-refusal")
    assert (port.place / "blockade.yaml").read_bytes() == (SCENARIOS / "blockade.yaml").read_bytes()
    # a brief written out, with examples the form has no field for: the tone changed in the
    # form, and the examples are written again with it
    own = port.place / "briefed.yaml"
    own.write_text(
        (SCENARIOS / "first-passage.yaml").read_text(encoding="utf-8")
        + "director:\n  brief:\n    name: Mine\n    tone: quiet\n"
        + "    limits: {nobody_dies: true, a_limit_of_mine: 3}\n"
        + "    examples:\n      - 'ship \"Nancy\": order heave to'\n",
        encoding="utf-8",
    )
    fields = pg.evaluate(
        """async (path) => {
            const h = window.freesailHarbour;
            await h.readScenario(path);
            const tone = document.querySelector('#m-brief-written [data-brief=tone]');
            tone.value = 'a quiet passage indeed';
            tone.dispatchEvent(new Event('input', { bubbles: true }));
            return h.collect();
        }""",
        str(own),
    )
    brief = fields["director"]["brief"]
    assert brief["tone"] == "a quiet passage indeed" and brief["name"] == "Mine"
    assert brief["examples"] == ['ship "Nancy": order heave to']
    assert brief["limits"] == {"nobody_dies": True, "a_limit_of_mine": 3}
    assert "Mine" in line("stations")
    assert errors == []


def test_in_the_browser_every_ship_is_set_up_on_her_card_and_the_scenario_made_is_played(
    browser_page,
):
    """Package 96b, step 5 (docs/design/Design-Harbour.md §2.4; its step's own trial): a
    scenario made from the form with the player's cutter named and under long guns, a
    revenue cutter under her kind's own guns and a French privateer lugger under British
    colours, each on a card whose blanks are her kind's own words; proved, saved, and
    started: the file says what was chosen and the game has the three ships. What the
    game does not take is said on the card, greyed. A scenario read with what the card
    has no plain field for (a place written as latitude and longitude) is saved the same."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=maker]")
    pg.click("#btn-m-new")
    pg.click("#btn-m-open")
    pg.select_option("#m-port", "falmouth")
    fits = pg.eval_on_selector_all("#m-ship-fit option", "els => els.map(e => e.value)")
    # old: no "sweeps" among them (package 90, A7)
    others = ["carronades, without sweeps", "long guns, without sweeps", "unarmed, with sweeps"]
    assert fits == ["", "carronades", "long guns", *others, "unarmed"]
    pg.select_option("#m-ship-fit", "long guns")
    pg.fill('#maker [data-field="ship.name"]', "Swift")
    pg.select_option('#maker [data-field="papers.service"]', "kings")
    assert pg.locator("#maker fieldset[data-part=ship] p.not-yet").count() == 3
    for kind, name, nation, colours, bearing in (
        ("revenue cutter", "Vigilant", "britain", "", "160"),
        ("privateer lugger", "Furet", "france", "britain", "200"),
    ):
        pg.click("#btn-m-ship-add")
        card = pg.locator("#m-ships .ship-card").last
        card.locator("[data-col=description]").select_option(kind)
        card.locator("[data-col=name]").fill(name)
        card.locator("[data-col=nation]").select_option(nation)
        card.locator("[data-col=goal]").fill("bound for Plymouth")
        assert not card.locator("[data-col=role]").is_visible()
        card.locator("summary").click()
        if colours:
            card.locator("[data-col=colours]").select_option(colours)
        card.locator(".card-bearing").fill(bearing)
        card.locator(".card-miles").fill("6")
        card.locator(".card-put").click()
        assert card.locator("[data-col=position]").input_value().startswith("50 4.1 N")
        assert card.locator("p.not-yet").count() == 3
    first = pg.locator("#m-ships .ship-card").first
    assert "long guns" in first.locator(".card-says").inner_text()
    assert first.locator("[data-col=role] option").all_text_contents()[1:] == ["revenue"]
    assert first.locator("[data-col=fit] option").first.inner_text() == "her kind's own (long guns)"
    pg.click("#btn-m-close")
    assert pg.inner_text('#maker [data-line="ships"]') == (
        "Two ships: Vigilant of Britain, a revenue cutter; "
        "Furet of France, a privateer lugger under the colours of Britain."
    )
    assert "Swift; her fit long guns; a King's ship" in pg.inner_text('#maker [data-line="ship"]')
    pg.fill("#m-name", "two-cutters")
    _save_in_the_maker(pg)
    assert not pg.is_visible("#m-refusal"), pg.inner_text("#m-refusal")
    import yaml

    made = yaml.safe_load((port.place / "two-cutters.yaml").read_text(encoding="utf-8"))
    assert made["ship"]["name"] == "Swift" and made["ship"]["fit"] == "long guns"
    assert made["papers"] == {"service": "kings"}
    assert [(s["description"], s["name"], s.get("colours")) for s in made["ships"]] == [
        ("revenue cutter", "Vigilant", None),
        ("privateer lugger", "Furet", "britain"),
    ]
    r = pg.evaluate(
        """async (path) => {
            const r = await fetch('/api/harbour/start', {method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({scenario: path})});
            return r.status;
        }""",
        str(port.place / "two-cutters.yaml"),
    )
    assert r == 200
    with port.driver.lock:
        world = port.driver.world
        assert world.ship.name == "Swift"
        assert {"Furet", "Vigilant"} <= {v.name for v in world.vessels.vessels}
    # the tender: the Raven's place is written as latitude and longitude, which the card
    # shows and does not change; her goal changed, the rest of her entry is as it was
    fields = pg.evaluate(
        """async () => {
            const h = window.freesailHarbour;
            await h.readScenario('data/scenarios/tender.yaml');
            const card = document.querySelector('#m-ships .ship-card');
            const where = card.querySelector('[data-col=position]');
            const goal = card.querySelector('[data-col=goal]');
            goal.value = goal.value + ' ';
            goal.dispatchEvent(new Event('input', { bubbles: true }));
            return {disabled: where.disabled, ships: h.collect().ships, was: h.loaded.fields.ships};
        }"""
    )
    assert fields["ships"] == fields["was"]
    assert fields["disabled"] == isinstance(fields["was"][0]["position"], dict)
    assert errors == []


def test_in_the_browser_a_convoy_is_built_from_an_empty_sheet_and_one_read_is_kept(
    browser_page,
):
    """Package 96b, step 6 (docs/design/Design-Harbour.md §2.3; its step's own trial): a
    convoy built from an empty sheet: a King's brig-sloop the player's, three merchant
    brigs on their cards, and a convoy's card with its kind, its formation, the player its
    commander and the three ticked as its members; proved, saved and started, the game has
    the set. A squadron read from a scenario and touched without a change is written as it
    was; a member unticked leaves it."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=maker]")
    pg.click("#btn-m-new")
    pg.click("#btn-m-open")
    pg.select_option('#maker [data-field="ship.file"]', "data/ships/brig.yaml")
    pg.fill("#m-lat", "49.85")
    pg.fill("#m-lon", "-5.2")
    pg.select_option('#maker [data-field="region"]', "channel-west")
    pg.fill('#maker [data-field="orders"]', "")
    for n, name in enumerate(("Nancy", "Hope", "Mary Ann")):
        pg.click("#btn-m-ship-add")
        card = pg.locator("#m-ships .ship-card").last
        card.locator("[data-col=description]").select_option("merchant brig")
        card.locator("[data-col=name]").fill(name)
        card.locator("[data-col=nation]").select_option("britain")
        card.locator("[data-col=goal]").fill("in company with the ship within 3 cables")
        card.locator("summary").click()
        card.locator("[data-col=id]").fill(name.lower().replace(" ", "-"))
        card.locator(".card-bearing").fill(str(120 + 60 * n))
        card.locator(".card-miles").fill("0.4")
        card.locator(".card-put").click()
        card.locator("[data-col=id]").dispatch_event("change")
    pg.click("#btn-m-squadron-add")
    sq = pg.locator("#m-squadrons .squadron-card").last
    offered = sq.locator(".card-members input").evaluate_all("els => els.map(e => e.value)")
    assert offered == ["the ship", "nancy", "hope", "mary-ann"]
    assert sq.locator("[data-col=formation] option").all_text_contents()[1:] == [
        "line ahead",
        "line abreast",
        "order of sailing",
        "close order",
    ]
    sq.locator("[data-col=name]").fill("the Falmouth trade")
    sq.locator("[data-col=kind]").select_option("convoy")
    sq.locator("[data-col=formation]").select_option("order of sailing")
    sq.locator("[data-col=commander]").select_option("the ship")
    for member in ("nancy", "hope", "mary-ann"):
        sq.locator(f".card-members input[value='{member}']").check()
    pg.click("#btn-m-close")
    assert pg.inner_text('#maker [data-line="ships"]').endswith(
        "the Falmouth trade, a convoy in order of sailing (nancy, hope, mary-ann)."
    )
    pg.fill("#m-name", "a-convoy")
    _save_in_the_maker(pg)
    assert not pg.is_visible("#m-refusal"), pg.inner_text("#m-refusal")
    import yaml

    made = yaml.safe_load((port.place / "a-convoy.yaml").read_text(encoding="utf-8"))
    assert made["squadrons"] == [
        {
            "name": "the Falmouth trade",
            "kind": "convoy",
            "formation": "order of sailing",
            "commander": "the ship",
            "members": ["nancy", "hope", "mary-ann"],
        }
    ]
    assert all("squadron" not in s for s in made["ships"])  # said once, in the squadron's entry
    status = pg.evaluate(
        """async (path) => (await fetch('/api/harbour/start', {method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({scenario: path})})).status""",
        str(port.place / "a-convoy.yaml"),
    )
    assert status == 200
    with port.driver.lock:
        sets = list(port.driver.world.squadrons.sets)
        assert (
            len(sets) == 1 and sets[0].kind == "convoy" and sets[0].formation == "order of sailing"
        )
        assert len(sets[0].members) == 4  # the commander, the player's, put first
    # the blockade's squadron read, touched without a change, and with a member unticked
    out = pg.evaluate(
        """async () => {
            const h = window.freesailHarbour;
            await h.readScenario('data/scenarios/blockade.yaml');
            const card = document.querySelector('#m-squadrons .squadron-card');
            const name = card.querySelector('[data-col=name]');
            name.dispatchEvent(new Event('input', { bubbles: true }));
            const same = h.collect().squadrons;
            const box = card.querySelector(".card-members input[value='nimble']");
            box.checked = false;
            box.dispatchEvent(new Event('change', { bubbles: true }));
            return {same: same, was: h.loaded.fields.squadrons, less: h.collect().squadrons};
        }"""
    )
    assert out["same"] == out["was"]
    assert out["less"][0]["members"] == ["naiad"] and out["less"][0]["book"] == "blockade"
    # the blockade's file says the membership on each ship too (`squadron: inshore`): the
    # Nimble unticked, her own word is cleared with the tick; the Naiad's stands
    words = pg.evaluate(
        """() => Object.fromEntries(window.freesailHarbour.collect().ships
            .map(s => [s.id, s.squadron || '']))"""
    )
    assert words["nimble"] == "" and words["naiad"] == "inshore"
    assert errors == []


def test_in_the_browser_a_chronometer_and_a_supercargo_are_added_and_are_in_the_game(
    browser_page,
):
    """Package 96b, step 7 (docs/design/Design-Harbour.md §2.3; the owner's point of
    2026-10-18, "he could not add a chronometer"; its step's own trial): the merchant
    passage read into the sheet; a chronometer added with its maker and rate, the master
    named and his skill changed, a supercargo named Mr Pentreath added beside the muster,
    a thing, goods in the hold, a price list more and the private signals withheld; saved
    and started, the game has each. A scenario read and saved with the part untouched is
    the same file."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=maker]")
    pg.select_option("#m-pick", "data/scenarios/merchant-passage.yaml")
    pg.click("#btn-m-read")
    pg.wait_for_function("document.getElementById('m-source').textContent.indexOf('merchant') >= 0")
    line = pg.inner_text('#maker [data-line="papers"]')
    assert "no chronometer" in line and "the master (skill 0.9)" in line
    pg.click("#maker fieldset[data-part=papers] > legend")
    assert not pg.is_visible("#m-chron-fields")
    assert pg.locator("#m-people tbody tr").count() == 1
    posts = pg.eval_on_selector_all("#m-posts option", "els => els.map(e => e.value)")
    assert "master" in posts and "mate" in posts
    pg.check("#m-chron-on")
    pg.fill("#m-chron [data-chron=maker]", "Earnshaw")
    pg.fill("#m-chron [data-chron=rate_s_per_day]", "1.8")
    pg.fill("#m-chron [data-chron=drift]", "0")
    master = pg.locator("#m-people tbody tr").first
    master.locator("[data-col=name]").fill("Mr Tregenza")
    master.locator("[data-col=skill]").fill("0.5")
    pg.click("#btn-m-person-add")
    extra = pg.locator("#m-people tbody tr").last
    extra.locator("[data-col=role]").fill("supercargo")
    extra.locator("[data-col=name]").fill("Mr Pentreath")
    pg.fill("#m-things", "a sealed packet, in the captain's keeping")
    pg.fill("#m-goods", "tin 12")
    pg.select_option('#maker [data-field="papers.private_signals"]', "false")
    line = pg.inner_text('#maker [data-line="papers"]')
    assert "a chronometer by Earnshaw" in line and "no private signals" in line
    assert "Mr Tregenza, the master (skill 0.5), Mr Pentreath, the supercargo" in line
    assert "in the hold 12 tons of tin" in line and "one thing aboard or ashore" in line
    pg.fill("#m-name", "with-a-chronometer")
    _save_in_the_maker(pg)
    assert not pg.is_visible("#m-refusal"), pg.inner_text("#m-refusal")
    import yaml

    made = yaml.safe_load((port.place / "with-a-chronometer.yaml").read_text(encoding="utf-8"))
    assert made["papers"]["chronometer"] == {"maker": "Earnshaw", "rate_s_per_day": 1.8, "drift": 0}
    assert made["papers"]["private_signals"] is False
    assert made["people"] == [
        {"role": "master", "skill": 0.5, "name": "Mr Tregenza"},
        {"role": "supercargo", "name": "Mr Pentreath"},
    ]
    assert made["cargo"]["goods"] == {"tin": 12}
    assert made["things"] == ["a sealed packet, in the captain's keeping"]
    said = pg.inner_text("#m-words")
    assert "She carries a chronometer by Earnshaw" in said and "its rate right" in said
    status = pg.evaluate(
        """async (path) => (await fetch('/api/harbour/start', {method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({scenario: path})})).status""",
        str(port.place / "with-a-chronometer.yaml"),
    )
    assert status == 200
    with port.driver.lock:
        world = port.driver.world
        assert world.scenario.chronometer["maker"] == "Earnshaw"
        names = {p.name for p in world.people.everyone}
        assert "Mr Pentreath" in names and "Mr Tregenza" in names
        assert world.people.by_role("master")[0].skill == 0.5
    # the naval cruise, whose papers have a chronometer already: the part opened and a
    # field of another part changed leaves the papers, the people and the hold as written
    out = pg.evaluate(
        """async () => {
            const h = window.freesailHarbour;
            await h.readScenario('data/scenarios/naval-cruise.yaml');
            const on = document.getElementById('m-chron-on').checked;
            const maker = document.querySelector('#m-chron [data-chron=maker]');
            maker.dispatchEvent(new Event('input', { bubbles: true }));
            const tr = document.querySelector('#m-people tbody tr');
            const name = tr && tr.querySelector('[data-col=name]');
            if (name) name.dispatchEvent(new Event('input', { bubbles: true }));
            const f = h.collect(), was = h.loaded.fields;
            const now = JSON.stringify([f.papers, f.people, f.cargo, f.things]);
            const then = JSON.stringify([was.papers, was.people, was.cargo, was.things]);
            return {on: on, maker: maker.value, same: now === then};
        }"""
    )
    assert out == {"on": True, "maker": "Arnold", "same": True}
    assert errors == []


def test_in_the_browser_the_day_the_weather_and_the_ports_are_set_whole(browser_page):
    """Package 96b, step 8 (its step's own trial): a scenario of 1808 says on the page that
    its ports are that day's and its wars June 1805's, on the game tab and in the sheet; a
    scenario made with the world keeping to the course of history, one fixed wind and its
    air, a current, the ports of her region, a weather system and a port's state written in
    the two boxes is proved and saved as the file a hand would write; and a scenario read
    and saved with the boxes untouched is the same file."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=game]")
    pg.select_option("#s-scenario", "data/scenarios/the-faro.yaml")
    assert "She begins in 1808. The ports are as they stood on that day" in pg.inner_text("#s-says")
    pg.select_option("#s-scenario", "data/scenarios/first-action.yaml")
    assert "She begins in" not in pg.inner_text("#s-says")
    pg.select_option("#s-scenario", "data/scenarios/the-faro.yaml")
    pg.click("#btn-s-change")
    pg.wait_for_function("document.getElementById('m-source').textContent.indexOf('the-faro') >= 0")
    assert "the wars those of June 1805" in pg.inner_text('#maker [data-line="day"]')
    pg.click("#maker fieldset[data-part=day] > legend")
    assert "She begins in 1808" in pg.inner_text("#m-year-says")
    # the blockade read and saved with the boxes untouched: the same file
    pg.select_option("#m-pick", "data/scenarios/blockade.yaml")
    pg.click("#btn-m-read")
    pg.wait_for_function("document.getElementById('m-source').textContent.indexOf('blockade') >= 0")
    assert "name: the low" in pg.input_value("#m-systems")
    _save_in_the_maker(pg)
    assert (port.place / "blockade.yaml").read_bytes() == (SCENARIOS / "blockade.yaml").read_bytes()
    # a scenario made with the day, the weather and the ports whole
    pg.click("#btn-m-new")
    pg.click("#btn-m-open")
    pg.select_option("#m-port", "falmouth")
    pg.fill('#maker [data-field="start"]', "1805-06-12T05:00")
    pg.check('#maker [data-field="follows_history"]')
    pg.select_option("#m-weather-mode", "")
    pg.fill('#maker [data-field="wind.from_deg"]', "270")
    pg.fill('#maker [data-field="wind.knots"]', "18")
    pg.select_option('#maker [data-field="wind.air_mass"]', "unstable")
    pg.fill('#maker [data-field="current.knots"]', "1.5")
    pg.fill('#maker [data-field="current.toward_deg"]', "90")
    pg.click("#btn-m-ports-region")
    listed = pg.input_value('#maker [data-field="ports"]')
    assert "falmouth" in listed and "plymouth" in listed and "brest" in listed
    pg.fill(
        "#m-systems",
        "- name: the high\n  kind: high\n  radius_km: 800\n  track:\n"
        "    - {at: 1805-06-12T05:00, x_km: 200, y_km: -300, hpa: 1026}\n"
        "    - {at: 1805-06-13T05:00, x_km: 300, y_km: -300, hpa: 1024}\n",
    )
    pg.fill("#m-ports-state", "falmouth: {}\nbrest:\n  closed_to: [britain]\n")
    assert "systems' words changed here" in pg.inner_text('#maker [data-line="weather"]')
    pg.fill("#m-name", "the-day-whole")
    _save_in_the_maker(pg)
    assert not pg.is_visible("#m-refusal"), pg.inner_text("#m-refusal")
    import yaml

    made = yaml.safe_load((port.place / "the-day-whole.yaml").read_text(encoding="utf-8"))
    assert made["follows_history"] is True
    assert made["wind"] == {"from_deg": 270, "knots": 18, "air_mass": "unstable"}
    assert made["current"] == {"knots": 1.5, "toward_deg": 90}
    assert made["weather"]["systems"][0]["name"] == "the high"
    assert made["ports"] == {"falmouth": {}, "brest": {"closed_to": ["britain"]}}
    said = pg.inner_text("#m-words")
    assert "The world keeps to the course of history" in said and "the high (high" in said
    assert "A current of 1.5 knots sets toward E" in said and "The ports: falmouth, brest." in said
    # read back: the sheet says it, the boxes hold the words
    assert "the high" in pg.input_value("#m-systems")
    assert "closed_to" in pg.input_value("#m-ports-state")
    assert "their state said of brest" in pg.inner_text('#maker [data-line="sea"]')
    assert "the world keeps to the course of history" in pg.inner_text('#maker [data-line="day"]')
    assert errors == []


def test_in_the_browser_the_player_sets_and_starts_a_command_line_agents_session(
    browser_page, monkeypatch
):
    """The door's author's own test of the page (package 148 changed its name): the
    settings' two fields kept, the door chosen in the stations' table and started, its
    pane, and a station outside the table asked for by name."""
    from freesail.agents import codex

    pg, live, port, errors = browser_page
    monkeypatch.delenv("FREESAIL_CODEX_SEATS", raising=False)
    monkeypatch.setattr(S, "stored_keys", lambda: [])
    monkeypatch.setattr(S, "credential_words", lambda: [])
    monkeypatch.setattr(codex, "executable", lambda configured: configured)
    monkeypatch.setattr(codex, "signed_in_to_chatgpt", lambda cli, env: True)
    monkeypatch.setattr(
        codex,
        "seat_command",
        lambda *args, **kwargs: [sys.executable, "-c", "import time; time.sleep(120)"],
    )
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=doors]")
    pg.click("#btn-codex-settings")
    pg.fill('[data-set="doors.codex.model"]', "test-codex-ui")
    pg.fill('[data-set="doors.codex.executable"]', "test-codex-executable")
    pg.click("#btn-settings-save")
    pg.wait_for_function("document.getElementById('st-words').textContent.startsWith('Kept')")
    pg.click("nav.tabs button[data-tab=game]")
    pg.select_option("#s-scenario", "data/scenarios/first-passage.yaml")
    pg.click("#btn-start")
    pg.wait_for_selector("#btn-to-game:not([hidden])", timeout=60_000)
    pg.click("nav.tabs button[data-tab=doors]")
    row = pg.locator("#t-stations tr[data-row='watcher|']")
    row.locator(".t-door").select_option("codex")
    assert row.locator(".t-model option:checked").inner_text() == "test-codex-ui"
    row.locator(".t-start").click()
    pg.wait_for_selector(".door-pane .door-words", timeout=10_000)
    assert "Codex session at the watcher: starting" in pg.inner_text(".door-pane .door-words")
    assert not pg.is_visible(".door-pane .door-say")
    assert port.harbour.settings()["doors"]["codex"]["executable"] == "test-codex-executable"
    pg.click(".door-pane .door-stop")
    pg.wait_for_function("document.querySelector('.door-words').textContent.includes('stopped')")
    with port.driver.lock:
        port.driver.world.stations.bind("signal clerk", None, kind="passenger")
    pg.fill("#t-codex-station", "signal clerk")
    pg.click("#btn-door-codex")
    pg.wait_for_function(
        "Array.from(document.querySelectorAll('.door-words'))"
        ".some(el => el.textContent.includes('Codex session at the signal clerk'))"
    )
    assert errors == []


def test_in_the_browser_the_stations_are_one_table_and_a_planned_door_is_offered(browser_page):
    """Package 96b, step 9 (its step's own trial, as far as a test may go without a model):
    the settings' form takes a second model for the API door, one a line; a scenario of the
    player's own gives the officer's station to a model; started, the stations tab shows
    one table of who is where: the player at the captain's prompt, the officer's station
    the scenario's plan with the API door chosen and both models offered, the director's
    above the game, the Raven's captain a row of her own; "start the doors the scenario
    asks for" starts the officer's door with the model chosen (its pane opens; the door
    itself asks its model's consent, and here finds no API to reach). The director's grant
    is set in the sheet."""
    pg, live, port, errors = browser_page
    port.place.mkdir(parents=True, exist_ok=True)
    (port.place / "planned.yaml").write_text(
        (SCENARIOS / "tender.yaml").read_text(encoding="utf-8") + "\nstations:\n  officer: model\n",
        encoding="utf-8",
    )
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=doors]")
    assert pg.is_visible("#t-none") and not pg.is_visible("#t-stations")
    assert "You sit at one" in pg.inner_text("section[data-page=doors]")
    # the settings: the door's own model and a second, one a line
    pg.click("nav.tabs button[data-tab=settings]")
    pg.fill('#settings [data-set="doors.api.model"]', PLACEHOLDER)
    pg.fill("#st-models", SECOND + "\nmade-up-model-9, openrouter")
    pg.fill("#st-api-flags", "--base-url http://127.0.0.1:9")
    pg.click("#btn-settings-save")
    pg.wait_for_function("document.getElementById('st-words').textContent.indexOf('Kept') >= 0")
    kept = S.load_settings(port.settings_path)["doors"]["api"]["models"]
    assert kept == [SECOND, {"name": "made-up-model-9", "dialect": "openrouter"}]
    assert pg.input_value("#st-models") == SECOND + "\nmade-up-model-9, openrouter"
    # the game from the planned scenario
    status = pg.evaluate(
        """async (path) => (await fetch('/api/harbour/start', {method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({scenario: path})})).status""",
        str(port.place / "planned.yaml"),
    )
    assert status == 200
    pg.click("nav.tabs button[data-tab=doors]")
    pg.wait_for_selector("#t-stations tbody tr", timeout=10_000)
    rows = pg.eval_on_selector_all(
        "#t-stations tbody tr",
        "els => els.map(e => "
        "Array.from(e.querySelectorAll('td')).slice(0, 4).map(t => t.textContent))",
    )
    assert rows[0] == ["Amazon (yours)", "the captain", "you, at the prompt", ""]
    assert rows[1] == ["Amazon (yours)", "the officer", "the game's own", "a model"]
    assert rows[5][:3] == ["Amazon (yours)", "the watcher", "the game's own"]
    assert rows[6][:3] == ["above the game", "the director", "the game's own"]
    assert rows[7][:3] == ["Raven", "the captain", "the game's own"] and len(rows) == 8
    officer = pg.locator("#t-stations tr[data-row='officer|']")
    assert officer.locator(".t-door").input_value() == "api"
    offered = officer.locator(".t-model option").evaluate_all("els => els.map(e => e.value)")
    assert offered == ["", PLACEHOLDER, SECOND, "made-up-model-9"]
    assert pg.locator("#t-stations tr[data-row='captain|'] .t-start").is_disabled()
    assert "gives one station to a model" in pg.inner_text("#t-says")
    # a row with no door chosen says so; the planned one is started with the model chosen
    pg.locator("#t-stations tr[data-row='captain|Raven'] .t-start").click()
    assert "Choose the door" in pg.inner_text("#t-error")
    officer.locator(".t-model").select_option(SECOND)
    pg.evaluate(
        "() => { const b = document.getElementById('btn-t-all'); b.click(); b.click(); "
        "document.querySelector(\"#t-stations tr[data-row='officer|'] .t-start\").click(); }"
    )
    pg.wait_for_selector(".door-pane", timeout=20_000)
    assert "API door at the officer" in pg.inner_text(".door-pane .door-words")
    door = next(iter(port.harbour.doors.values()))
    assert door.argv[door.argv.index("--model") + 1] == SECOND
    assert door.station == "officer" and door.ship == ""
    # pressed twice before the page next reads the state: one door a row, not two
    assert len(port.harbour.doors) == 1 and pg.is_disabled("#btn-t-all")
    assert officer.locator(".t-start").is_disabled()
    port.harbour.close()
    # the state the table is drawn from carries no model's name of the settings
    said = pg.evaluate("async () => (await fetch('/api/harbour/state')).text()")
    assert PLACEHOLDER not in said and SECOND not in said and "made-up-model-9" not in said
    # a seat in its consent conversation is asked, not held; stopped, the station is the
    # game's own again and its door is offered; the Raven's is on the Raven's row
    made = pg.evaluate(
        """async () => {
            const post = (path, body) => fetch(path, {method: 'POST',
                headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
            const a = await post('/api/agents/master', {model_name: 'made-up-a', door: 'api'});
            const b = await post('/api/agents/captain',
                {model_name: 'made-up-b', door: 'api', ship: 'Raven'});
            return [a.status, b.status];
        }"""
    )
    assert made == [200, 200]
    master = pg.locator("#t-stations tr[data-row='master|']")
    raven = pg.locator("#t-stations tr[data-row='captain|Raven']")
    # both rows waited for: the two posts are answered one after the other, and a reading of
    # the state that falls between them draws the master's row and leaves the Raven's to the next
    for row, name in (("master|", "made-up-a"), ("captain|Raven", "made-up-b")):
        pg.wait_for_function(
            f"document.querySelector(\"#t-stations tr[data-row='{row}'] .t-held\").textContent"
            f".indexOf('asked, not yet answered ({name})') === 0",
            timeout=10_000,
        )
    assert raven.locator(".t-held").inner_text() == "asked, not yet answered (made-up-b)"
    assert master.locator(".t-start").is_disabled() and raven.locator(".t-start").is_disabled()
    own = pg.locator("#t-stations tr[data-row='captain|'] .t-held").inner_text()
    assert own == "you, at the prompt"
    desk = port.driver.desk
    for held in [s for s in desk.seats.values() if s.model_name.startswith("made-up-")]:
        with port.driver.lock:
            desk.release(held.station, "stopped by the test", held.key, held.ship)
    # and both again, for the two are released one after the other
    for row in ("master|", "captain|Raven"):
        pg.wait_for_function(
            f"document.querySelector(\"#t-stations tr[data-row='{row}'] .t-held\").textContent"
            ' === "the game\'s own"',
            timeout=10_000,
        )
    assert raven.locator(".t-held").inner_text() == "the game's own"
    assert not master.locator(".t-start").is_disabled()
    assert not raven.locator(".t-start").is_disabled()
    # the director's grant, in the sheet
    grant = pg.evaluate(
        """async (names) => {
            const h = window.freesailHarbour;
            await h.readScenario('data/scenarios/directed-passage.yaml');
            const set = (sel, v) => { const el = document.querySelector(sel); el.value = v;
                el.dispatchEvent(new Event('input', { bubbles: true })); };
            set('#maker [data-field="director.models"]', names);
            set('#maker [data-field="director.seats"]', '2');
            return h.collect().director;
        }""",
        f"{PLACEHOLDER}, {SECOND}",
    )
    assert grant["models"] == [PLACEHOLDER, SECOND] and grant["seats"] == 2
    assert grant["brief"] == "quiet-passage"
    assert "the director may seat two models" in pg.inner_text('#maker [data-line="stations"]')
    assert errors == []


def test_in_the_browser_each_setting_says_what_it_is_and_a_doors_flags_are_named_choices(
    browser_page,
):
    """Package 96b, step 10: on every tab each control has its sentence under it; the
    settings say how the game answers its own page alone, how another device is let in,
    and where the saved games are kept; and a door's flags are choices with names (how
    often its model is asked, the pictures, the context, the consent question put again)
    with one line for the rest, kept in the settings as the one list of flags the door's
    command line takes."""
    pg, live, port, errors = browser_page
    s = S.load_settings(port.settings_path)
    s["doors"]["local"]["flags"] = ["--cadence", "watch", "--seed", "7", "--pictures", "no"]
    s["doors"]["api"]["flags"] = ["--ask-again", "--cadence", "fortnightly"]
    S.save_settings(s, port.settings_path)
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    bare = pg.evaluate(
        """() => Array.from(document.querySelectorAll(
            '#start-form input, #start-form select, #settings input, #settings select, ' +
            '#settings textarea, #maker input, #maker select, #maker textarea, #d-ship'))
          .filter(el => !el.closest('table') && !el.closest('.ship-card') &&
                        !el.closest('#m-stations') && !el.closest('#m-books'))
          .filter(el => !(el.closest('label') && el.closest('label').querySelector('.says')))
          .map(el => '#' + el.id)"""
    )
    assert set(bare) == SAID_BY_ITS_LABEL
    pg.click("nav.tabs button[data-tab=game]")
    pg.click("#s-more summary")
    assert "More is truer and slower" in pg.inner_text("#start-form")
    assert "drops to real time while a model at a station is answering" in pg.inner_text(
        "#start-form"
    )
    pg.click("nav.tabs button[data-tab=settings]")
    said = pg.inner_text("section[data-page=settings]")
    assert "This game answers its own page alone" in said and "0.0.0.0" in said
    assert f"Your saved games are kept in {port.tmp / 'saves'}" in said
    # the flags read into their named choices; what the form does not know stays in the line
    assert pg.input_value("#st-local-cadence") == "watch"
    assert pg.input_value("#st-local-pictures") == "no"
    assert pg.input_value("#st-local-flags") == "--seed 7"
    assert pg.is_checked("#st-api-ask-again") and pg.input_value("#st-api-cadence") == ""
    assert pg.input_value("#st-api-flags") == "--cadence fortnightly"
    pg.select_option("#st-local-cadence", "events")
    pg.fill("#st-local-ctx", "32768")
    pg.uncheck("#st-api-ask-again")
    pg.fill("#st-api-flags", "")
    pg.select_option("#st-api-cadence", "watch")
    pg.click("#btn-settings-save")
    pg.wait_for_function("document.getElementById('st-words').textContent.indexOf('Kept') >= 0")
    kept = S.load_settings(port.settings_path)["doors"]
    assert kept["local"]["flags"] == [
        "--cadence",
        "events",
        "--pictures",
        "no",
        "--ctx",
        "32768",
        "--seed",
        "7",
    ]
    assert kept["api"]["flags"] == ["--cadence", "watch"]
    assert port.harbour.door_argv("local", "officer")[-8:] == kept["local"]["flags"]
    assert errors == []


def test_in_the_browser_the_final_lists_small_things_are_so(browser_page):
    """Package 96b, the final list, items 3 to 5: a lesson started from the game tab with
    "where you stand" left to the game is seated as its shelf entry says, and the choice
    says so; a chronometer ticked with no maker writes none, and the sheet says "a
    chronometer"; and every sentence of the words' file is ON THE PAGE under its control,
    the one whose control has no label of its own among them."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    words = page_words()
    shown = pg.evaluate(
        """() => Object.fromEntries(Array.from(document.querySelectorAll('.says[data-says]'))
            .map(s => [s.getAttribute('data-says'), s.textContent]))"""
    )
    assert shown == words
    assert pg.evaluate(
        """() => { const s = document.querySelector('.says[data-says="#m-pick"]');
            return s.previousElementSibling.contains(document.getElementById('m-pick')); }"""
    )
    pg.click("nav.tabs button[data-tab=game]")
    pg.select_option("#s-scenario", "data/scenarios/lesson-reckoning.yaml")
    assert pg.inner_text("#s-seat option >> nth=0") == "as this game says: the officer"
    pg.select_option("#s-scenario", "data/scenarios/lesson-landfall.yaml")
    assert pg.inner_text("#s-seat option >> nth=0") == "as the scenario says (else the captain)"
    pg.select_option("#s-scenario", "data/scenarios/lesson-reckoning.yaml")
    pg.click("#btn-start")
    pg.wait_for_selector("#btn-to-game:not([hidden])", timeout=60_000)
    with port.driver.lock:
        seat = port.driver.world.player_seat
        assert seat is not None and "officer" in seat.station.name
    pg.select_option("#s-seat", "captain")  # his own choice wins over the shelf's
    pg.click("#btn-start")
    pg.wait_for_function(
        "document.getElementById('in-play-line').textContent.indexOf(\"captain's prompt\") >= 0",
        timeout=60_000,
    )
    # a chronometer with no maker said
    pg.click("nav.tabs button[data-tab=maker]")
    pg.click("#btn-m-new")
    pg.click("#maker fieldset[data-part=papers] > legend")
    pg.check("#m-chron-on")
    line = pg.inner_text('#maker [data-line="papers"]')
    assert "a chronometer;" in line and "by the chronometer" not in line
    made = pg.evaluate("() => window.freesailHarbour.collect().papers")
    assert made == {"chronometer": {}}
    pg.fill("#m-chron [data-chron=maker]", "Arnold")
    assert "a chronometer by Arnold" in pg.inner_text('#maker [data-line="papers"]')
    assert errors == []


# ---------------------------------------------------------------------------
# Package 67: the director's seats' doors
# ---------------------------------------------------------------------------


def test_the_settings_say_the_models_they_can_call_and_the_seated_doors_fold():
    s = S.check_settings(
        {
            "doors": {
                "api": {
                    "model": PLACEHOLDER,
                    "models": [
                        "placeholder-two",
                        {"name": "placeholder-three", "dialect": "openrouter"},
                    ],
                    "seat_budget_tokens": "2/5",
                }
            }
        }
    )
    assert S.callable_models(s) == {
        PLACEHOLDER: "anthropic",
        "placeholder-two": "anthropic",
        "placeholder-three": "openrouter",
    }
    assert S.seat_budget_tokens("2/5", 200_000) == 80_000
    assert S.seat_budget_tokens("40%", 200_000) == 80_000
    assert S.seat_budget_tokens("0.4", 200_000) == 80_000
    assert S.seat_budget_tokens("60000", 200_000) == 60_000
    assert S.seat_budget_tokens("", 200_000) is None
    with pytest.raises(ValueError):
        S.seat_budget_tokens("most of it", 200_000)
    with pytest.raises(S.SettingsError):
        S.check_settings({"doors": {"api": {"models": [{"name": "x", "dialect": "a fax"}]}}})
    with pytest.raises(S.SettingsError):
        S.check_settings({"doors": {"api": {"seat_budget_tokens": "lots"}}})


# The longest the test waits for a stop the harbour makes on a thread of its own: a bound
# on a wait for an event, never a time slept
STOP_WAIT_S = 60.0


def test_the_harbour_starts_a_seats_door_as_the_directors_and_stops_it_when_the_seat_goes(
    tmp_path, monkeypatch
):
    """Package 67, item 2 (without a subprocess: the door's start recorded): a seat held on
    the World in play has the API door started for it, its model the seat's, its dialect
    the settings', `--budget-tokens` the settings' figure, marked the director's and told
    to the director; a seat for a model the settings cannot call is refused at the
    director's door and at the owner's `world:`, the settings' model named to the director
    alone; a seat gone has its door stopped."""
    from freesail.agents import consent
    from freesail.agents import director as D
    from freesail.world.orders import director_seats

    port = Port(
        tmp_path,
        {
            "doors": {
                "api": {
                    "model": PLACEHOLDER,
                    "models": [{"name": "placeholder-two", "dialect": "openrouter"}],
                    "seat_budget_tokens": "0.25",
                }
            }
        },
    )
    started: list[dict[str, Any]] = []
    stopped: list[str] = []
    # the harbour stops a seat's door on a thread of its own (a stopping door may take
    # seconds, and the clock is not held for it): the test waits for the stop as an
    # event, within a bound, and does not look for it on the line after the tending
    # (carried fault 311: on a slow runner the look came first, and found nothing)
    a_stop = threading.Event()

    class FakeDoor:
        def __init__(self, ident: str, argv: list[str]):
            self.id, self.argv, self.running = ident, argv, True
            self.station, self.ship = "officer of the watch", ""

        def stop(self) -> None:
            stopped.append(self.id)
            self.running = False
            a_stop.set()

    def start_door(kind, station, ship="", *, seat="", seat_model="", by=""):
        argv = port.harbour.door_argv(kind, station, ship, seat_model=seat_model)
        ident = f"d{len(started) + 1}"
        started.append({"station": station, "ship": ship, "seat": seat, "by": by, "argv": argv})
        port.harbour.doors[ident] = FakeDoor(ident, argv)
        return {"id": ident}

    monkeypatch.setattr(port.harbour, "start_door", start_door)
    monkeypatch.setattr(port.harbour, "_stop_seat_door", lambda door: door.stop())
    with PageClient(port.app) as c:
        c.post("/api/harbour/start", json={"scenario": "data/scenarios/lesson-falmouth.yaml"})
        w = port.driver.world
        for name in (PLACEHOLDER, "placeholder-two", "placeholder-four"):
            consent.Record(
                name, "a test runtime", "2026-10-23", consent.YES, answer="Yes.", drill="passed"
            ).write(port.records)
        w.consent_records_dir = port.records
        w.scenario.director = {
            "models": [PLACEHOLDER, "placeholder-two", "placeholder-four"],
            "seats": 3,
            "seats_in_voyage": 5,
        }
        D.set_brief(w, "quiet-passage", source="the test")
        refused = D.direct(w, "seat: placeholder-four as officer for 4 samples", by="the test")
        assert refused == (
            "Refused: the settings call no model by that name; the API door's model is "
            f"{PLACEHOLDER}."
        )
        r = c.post(
            "/api/order", json={"text": "world: seat: placeholder-four as master for 4 samples"}
        )
        assert "The seat was not held: the settings call no model by that name" in r.text
        assert director_seats(w) == {}
        said = D.direct(w, "seat: placeholder-two as officer for 4 samples", by="the test")
        assert said.startswith("Done:"), said
        port.harbour.tend_seats()
        port.harbour.tend_seats()  # once a seat, however often it is tended
        assert len(started) == 1
        door = started[0]
        assert door["by"] == "the director" and door["seat"] == "own/officer of the watch"
        argv = door["argv"]
        assert argv[argv.index("--model") + 1] == "placeholder-two"
        assert argv[argv.index("--dialect") + 1] == "openrouter"
        assert argv[argv.index("--station") + 1] == "officer of the watch"
        assert argv[argv.index("--budget-tokens") + 1] == "0.25"
        assert "--ship" not in argv
        # The threads are looked at before the seat is given up: every thread begun after
        # this look is waited out before the stops are counted, so that a second stop is
        # seen whichever tending made it, the first among them. (The driver's own clock
        # tends the seats too in this test, every tenth of a second, beside the test's
        # own tendings: a stop may be begun by either.)
        before = set(threading.enumerate())
        assert D.direct(w, "unseat: officer, the passage is quiet", by="the test").startswith(
            "Done"
        )
        port.harbour.tend_seats()
        assert a_stop.wait(STOP_WAIT_S), "the seat went and its door was never stopped"
        # and once: a further tending starts no second stop
        port.harbour.tend_seats()
        for thread in set(threading.enumerate()) - before:
            thread.join(STOP_WAIT_S)
        assert stopped == ["d1"]
        # a door of the owner's own, from the page, carries no seat's flags and no mark
        assert "--budget-tokens" not in port.harbour.door_argv("api", "watcher")


def test_the_doors_of_the_directors_seats_are_marked_in_the_pane(tmp_path):
    from freesail.ui.harbour import Door

    door = Door(
        "d9",
        "api",
        "officer of the watch",
        [sys.executable, "-c", "print('a door')"],
        by="the director",
        seat="own/officer of the watch",
    )
    door.proc.wait(timeout=30)
    door._reader.join(timeout=30)
    state = door.state()
    assert state["by"] == "the director"
    assert state["words"].startswith("The director's seat's API door at the officer of the watch")
    assert Door("d10", "api", "watcher", [sys.executable, "-c", "pass"]).state()["by"] == ""


def test_truth_7_772_in_the_browser_a_game_is_ended_and_the_next_offers_its_own_stations(
    browser_page,
):
    """The owner's note 2 of gate M7 and the stations' table (`docs/dev/CarriedForward-M7.md`,
    section 4, item 6), by the page's own road: a game whose scenario gives the officer's
    station to a model shows the officer's row with the API door chosen, and the master's row
    is given the local runner by hand, which the table keeps as it is drawn again within the
    game. The next game, begun from the game tab with a scenario that says nothing of its
    stations, offers every station as the game's own with no door chosen: the last game's
    choices are not kept into it. That game is played on a minute and not saved, and "end
    the game" says what would be lost and ends it only at "end it, losing what is not
    saved"; the page is at the harbour with no game in play and its table gone, and the game
    begun after it offers its stations as its scenario gives them."""
    pg, live, port, errors = browser_page
    port.place.mkdir(parents=True, exist_ok=True)
    (port.place / "planned.yaml").write_text(
        (SCENARIOS / "tender.yaml").read_text(encoding="utf-8") + "\nstations:\n  officer: model\n",
        encoding="utf-8",
    )
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    assert not pg.is_visible("#btn-end")

    def planned() -> None:
        status = pg.evaluate(
            """async (path) => (await fetch('/api/harbour/start', {method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({scenario: path})})).status""",
            str(port.place / "planned.yaml"),
        )
        assert status == 200
        pg.click("nav.tabs button[data-tab=doors]")
        pg.wait_for_function(
            "document.querySelector(\"#t-stations tr[data-row='officer|'] .t-door\") && "
            "document.querySelector(\"#t-stations tr[data-row='officer|'] .t-door\").value"
            " === 'api'",
            timeout=10_000,
        )

    def doors_offered() -> list[list[str]]:
        pg.click("nav.tabs button[data-tab=doors]")
        # (carried fault 636: the Renard, "a cutter" to the lookout, has no row; the table is
        # the new game's own when the last game's tender's row is gone from it)
        pg.wait_for_function(
            "document.querySelectorAll('#t-stations tbody tr').length > 0 && "
            "!document.querySelector(\"#t-stations tbody tr[data-row='captain|Raven']\")",
            timeout=10_000,
        )
        return pg.eval_on_selector_all(
            "#t-stations tbody tr",
            "els => els.map(e => [e.getAttribute('data-row'), e.querySelector('.t-door').value, "
            "e.querySelectorAll('td')[3].textContent])",
        )

    def first_action() -> None:
        pg.click("nav.tabs button[data-tab=game]")
        pg.select_option("#s-scenario", "data/scenarios/first-action.yaml")
        pg.click("#btn-start")
        # the game in play was played on a minute and not saved: the start asks, and the
        # player who means it presses the second button (carried fault 493)
        pg.wait_for_selector("#btn-start-sure:not([hidden])", timeout=10_000)
        pg.click("#btn-start-sure")
        pg.wait_for_function(
            "document.getElementById('g-title').textContent === 'The first action'",
            timeout=60_000,
        )

    planned()
    master = pg.locator("#t-stations tr[data-row='master|']")
    master.locator(".t-door").select_option("local")
    port.driver.tick(60)
    pg.wait_for_function(
        "document.getElementById('g-stamp').textContent.indexOf('tick 60') >= 0", timeout=10_000
    )
    assert master.locator(".t-door").input_value() == "local"  # kept within the game
    # the next game in its place: no choice of the last is kept
    first_action()
    rows = doors_offered()
    assert len(rows) == 7 and not [r for r in rows if r[0].startswith("captain|R")], rows
    assert [r[1] for r in rows] == [""] * len(rows), rows
    assert [r[2] for r in rows] == [""] * len(rows), rows
    # played on a minute and not saved: ended only on the player's word
    port.driver.tick(60)
    pg.click("#in-play summary")
    assert pg.is_visible("#btn-end") and not pg.is_visible("#btn-end-sure")
    pg.click("#btn-end")
    pg.wait_for_selector("#btn-end-sure:not([hidden])", timeout=10_000)
    said = pg.inner_text("#end-words")
    assert said.startswith("This game has not been saved; what has passed in it, to ")
    assert said.endswith("is lost if it is ended. End it all the same, or save it first.")
    assert port.harbour.started and port.driver.world.clock.tick == 60
    pg.click("#btn-end-sure")
    pg.wait_for_function(
        "document.getElementById('status').textContent === 'no game yet'", timeout=10_000
    )
    assert pg.inner_text("#end-words") == "The game is ended."
    assert not port.harbour.started and port.driver.world.clock.tick == 0
    assert not pg.is_visible("#btn-end") and pg.is_visible("#t-none")
    assert not pg.is_visible("#t-stations")
    # and the game begun after it offers its own
    planned()
    assert master.locator(".t-door").input_value() == ""
    assert pg.inner_text("#end-words") == "" and not pg.is_visible("#end-words")
    assert errors == []


def test_truth_7_794_a_ship_made_a_kings_ship_in_the_harbour_carries_the_private_signals(
    port, client
):
    """The owner's note 10 of 27 November: the hermaphrodite brig made a King's ship in the
    harbour's maker (`papers: {service: kings}`, the form the harbour writes) and the game begun
    from it carries her nation's table for the month: `the private signal` reads it and `show
    the private signal` is made. Made with no service, a King's ship by her wardroom alone, she
    carries none, as the primer says. OLD: refused aboard the King's ship with the merchantman's
    reason ("this ship carries none")."""
    got = client.get(
        "/api/harbour/scenario", params={"path": "data/scenarios/naval-cruise.yaml"}
    ).json()
    for service, carries in (("kings", True), (None, False)):
        fields = dict(got["fields"], name=f"A cruise, {service}")
        fields["ship"] = dict(fields["ship"], file="data/ships/hermaphrodite-brig.yaml")
        papers = dict(fields.get("papers") or {})
        papers.pop("service", None)
        if service is not None:
            papers["service"] = service
        fields["papers"] = papers
        saved = client.post(
            "/api/harbour/scenario", json={"fields": fields, "name": f"cruise-{service}"}
        )
        assert saved.status_code == 200, saved.text
        text = Path(saved.json()["path"]).read_text(encoding="utf-8")
        assert ("service: kings" in text) == carries, text
        r = client.post("/api/harbour/start", json={"scenario": saved.json()["path"], "seed": 1805})
        assert r.status_code == 200, r.text
        w = port.driver.world
        # her captain's place gives no table (the Neufchatel's is a privateer's by the rules)
        assert w.captain.role not in ("kings-ship", "cruiser", "commodore"), w.captain.role
        read = w.submit("the private signal").text
        shown = w.submit("show the private signal").text
        if carries:
            assert read.startswith("The private signal: by day,"), read
            assert "carries none" not in shown, shown
        else:
            assert read == "The private signal: none aboard.", read
            assert "this ship carries none" in shown, shown
        port.harbour.end(lose_unsaved=True)


def test_truth_7_798_the_first_action_begun_in_the_harbour_and_saved_a_prisoner_holds_no_path(
    port, client
):
    """The owner's first action as he plays it: begun from the harbour's page, the guns
    fired, the colours struck and the player taken aboard the Renard, his parole given;
    saved by the game's own save. Its checkpoint, read by its names without loading it,
    holds no path object (the harbour's place of the consent records is kept as words) and no
    name the loader refuses; taken up again from the harbour it loads by its checkpoint and
    is the game that was saved. OLD: the place was a path object in the world, and the
    checkpoint was refused ("names pathlib.PosixPath") and the game replayed."""
    sys.path.insert(0, str(ROOT / "tools"))
    import checkpoint_holders as H

    # the world the server is made with keeps the place as words, as each game begun after
    assert isinstance(port.records, Path)
    assert isinstance(port.driver.world.consent_records_dir, str)
    begun = client.post("/api/harbour/start", json={"scenario": "data/scenarios/first-action.yaml"})
    assert begun.status_code == 200, begun.text
    d = port.driver
    for order in ("beat to quarters", "cast loose the guns", "fire as they bear"):
        d.submit(order)
    d.tick(900)
    d.submit("strike the colours")
    d.tick(1500)
    d.submit("I give my parole")
    d.tick(600)
    played = d.world
    assert played.own is not played.__dict__["_own"]  # aboard her captor
    assert isinstance(played.consent_records_dir, str)
    digest, tick = played.log.digest(), played.clock.tick
    said = d.save("taken")
    assert said.kind == "driver.saved", said.text
    save = Path(said.data["path"])
    body = H.pickle_of(save.with_suffix(".checkpoint"))
    held = H.holders(body)
    assert held and not [h.line() for h in held if h.module.startswith("pathlib")]
    assert not [h.line() for h in H.not_admitted(body)]
    assert client.post("/api/harbour/end", json={"lose_unsaved": True}).status_code == 200
    loaded = client.post("/api/harbour/start", json={"load": save.name})
    assert loaded.status_code == 200, loaded.text
    taken = d.world
    assert taken.load_report.how == "checkpoint", taken.load_report.words
    assert taken.clock.tick == tick and taken.log.digest() == digest
    assert isinstance(taken.consent_records_dir, str)
    port.harbour.end(lose_unsaved=True)


def test_in_the_browser_the_views_parts_are_set_in_the_settings_and_read_back(browser_page):
    """Package 135, step 3b: the view's group on the harbour's settings tab, a box for each
    part and the hull's light. Two boxes unticked and the smooth light chosen are kept by the
    form's save, read back by the file, served to the game's page by the view's route, and
    shown ticked as kept when the page opens again; every other part stays on."""
    pg, live, port, errors = browser_page
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=settings]")
    assert pg.is_checked('[data-set="view.shadows"]') and pg.is_checked('[data-set="view.coast"]')
    pg.uncheck('[data-set="view.shadows"]')
    pg.uncheck('[data-set="view.coast"]')
    pg.select_option('[data-set="view.hull_light"]', "smooth")
    # the most ships drawn (the owner, 2026-12-22): empty until set, then the driver's at once
    assert pg.input_value('[data-set="view.ships_most"]') == ""
    assert port.harbour.driver.ships_most is None
    pg.fill('[data-set="view.ships_most"]', "7")
    pg.click("#btn-settings-save")
    pg.wait_for_function("document.getElementById('st-words').textContent.startsWith('Kept')")
    view = port.harbour.settings()["view"]
    assert view["ships_most"] == 7 == port.harbour.driver.ships_most
    assert [p for p in S.VIEW_PARTS if not view[p]] == ["shadows", "coast"]
    assert view["hull_light"] == "smooth"
    served = pg.evaluate("() => fetch('/api/harbour/view').then(r => r.json())")
    assert served == {
        "parts": {**dict.fromkeys(S.VIEW_PARTS, True), "shadows": False, "coast": False},
        "hull_light": "smooth",
    }
    assert not pg.is_visible("#st-refusal")
    # a part only a later build knows is said to the player, and the rest stands as kept (n334)
    text = port.settings_path.read_text(encoding="utf-8")
    port.settings_path.write_text(
        text.replace("view:\n", "view:\n  rain: true\n"), encoding="utf-8"
    )
    pg.reload()
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=settings]")
    assert not pg.is_checked('[data-set="view.shadows"]')
    assert pg.is_checked('[data-set="view.light"]')
    assert pg.input_value('[data-set="view.hull_light"]') == "smooth"
    assert pg.input_value('[data-set="view.ships_most"]') == "7"
    assert pg.inner_text("#st-refusal").startswith("This build does not know view.rain, ")
    assert not errors


def test_in_the_browser_the_view_draws_as_many_ships_as_the_player_sets(browser_page):
    """The owner's change of 2026-12-22 (carried fault 270), end to end: six ships in sight of a
    game whose own number is four, the clock held. The page draws the nearest four; the setting kept
    at six, all six, two of them past the world's own number; and at two, the nearest two: each as
    it is kept, on the page already open."""
    from test_brains import put

    from freesail import units
    from freesail.api import queries
    from freesail.world.geo import destination

    pg, live, port, errors = browser_page
    port.harbour.start({"scenario": "data/scenarios/encounter.yaml"})  # the clock held
    d = port.driver
    with d.lock:
        w = d.world
        w.crewed_settings = {"cap": 1}  # so that the world's own number is the least, four
        for i, cables in enumerate((14.0, 8.0, 20.0, 11.0, 17.0, 6.0)):
            off = destination(w.position, 60.0 * i, cables * units.CABLE)
            where = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
            put(w, "merchant brig", "britain", where, "bound for Falmouth", name=f"Brig {i}")
        w.run(61)
        near = [s["key"] for s in queries.snapshot(w, 6)["ships"]]
    assert len(near) == 6
    pg.goto(live.url + "/?view=webgl")
    pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.snapshot", timeout=60_000)
    if not pg.evaluate("() => window.ShipGL.available()"):
        pytest.skip("this Chromium gives no WebGL2")
    drawn = "(keys) => JSON.stringify(FreeSailApp.shipsDrawn()) === JSON.stringify(keys)"
    pg.wait_for_function(drawn, arg=near[:4], timeout=60_000)
    keep = """(most) => fetch("/api/harbour/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ settings: { view: { ships_most: most } } }),
    }).then((r) => r.status)"""
    for most in (6, 2):
        assert pg.evaluate(keep, most) == 200
        assert d.ships_most == most
        pg.wait_for_function(drawn, arg=near[:most], timeout=60_000)
    assert not errors


def test_in_the_browser_a_refused_settings_file_is_kept_over_only_on_a_second_button(browser_page):
    """Carried fault 234: the settings' file refused, the form stands on the defaults. "keep the
    settings" writes nothing, says what would be lost and shows a second button; that one keeps
    the form's settings and names the old file's copy; and it is gone again."""
    pg, live, port, errors = browser_page
    held = f"game:\n  pace: tidal\ndoors:\n  api:\n    model: {PLACEHOLDER}\n"
    port.settings_path.write_text(held, encoding="utf-8")
    pg.goto(live.url + "/harbour")
    pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60_000)
    pg.click("nav.tabs button[data-tab=settings]")
    assert "The pace is one of" in pg.inner_text("#st-refusal")
    assert not pg.is_visible("#btn-settings-sure")
    pg.click("#btn-settings-save")
    pg.wait_for_selector("#btn-settings-sure:not([hidden])", timeout=10_000)
    assert "game.pace, doors.api.model would be lost to the game" in pg.inner_text("#st-refusal")
    assert port.settings_path.read_text(encoding="utf-8") == held
    pg.click("#btn-settings-sure")
    pg.wait_for_function("document.getElementById('st-words').textContent.startsWith('Kept')")
    (aside,) = port.settings_path.parent.glob("settings-*.yaml")
    assert aside.name in pg.inner_text("#st-words")
    assert aside.read_text(encoding="utf-8") == held
    assert port.harbour.settings()["game"]["pace"] == "rule"
    assert not pg.is_visible("#btn-settings-sure") and not pg.is_visible("#st-refusal")
    # the browser's own line for the 409, and nothing of the page's
    assert all("409" in e for e in errors), errors
