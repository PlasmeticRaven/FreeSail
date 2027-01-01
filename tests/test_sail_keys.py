"""Carried fault 127 and the lead's nudge 253: each vessel served by a key of her own, at the door.

A key carries exactly what the deck knows of a sail, and no more: made from the game's salt, the
observing hull, the vessel and her sighting by that hull's lookout (`api.sail_keys`). The tests
are the nudge's six:

1. Through the naval cruise at seed 7, across its first twelve hours and at the ticks of the
   finding (4,620 and 6,600): nothing served to the page or to a station holds a vessel's id, or
   her name before the lookout has it; scanned for every id and every name in the world.
2. The same key through a save and its replay, a save without a salt given one and keeping it,
   and a checkpoint.
3. Two observing hulls hold different keys for one sail.
4. A sail lost and raised again comes with a new key; the same key while she is held in sight.
5. A vessel's id, or a name the deck has not had, sent back in an order by the page or by a
   station is refused in the words of any unknown name; her key is taken.
6. The director's readings still hold the ids.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from freesail import units
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN, DIRECTOR
from freesail.api import sail_keys
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.ui.server import Driver
from freesail.world import crews
from freesail.world.geo import destination
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from tests.test_brains import put, world_at
from tests.test_director import directed, seat_captain, seat_director

ROOT = Path(__file__).resolve().parents[1]
CRUISE = ROOT / "data" / "scenarios" / "naval-cruise.yaml"
ENCOUNTER = ROOT / "data" / "scenarios" / "encounter.yaml"
FINDING_TICKS = (4620, 6600)  # the builder's finding (2e40dff8): `lark`, a pilot's cutter
SALT = "00112233445566778899aabbccddeeff"


def _world(path: Path) -> Any:
    sf = load_scenario(path)
    w = make_scenario_world(sf)
    begin(w, sf)
    return w


def _with_a_cutter(cables: float, bearing: float = 180.0) -> tuple[Any, Any]:
    """The frigate south of the Lizard with a French cutter so many cables off (truth 7-143's)."""
    w = world_at(49.5, -5.5)
    w.run(60)
    off = destination(w.position, bearing, cables * units.CABLE)
    v = put(
        w,
        "cutter",
        "france",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "cruising off the Lizard within 10 miles",
        intent="cruise for prizes off the Lizard within 10 miles",
        colours="British",
        name="Renard",
    )
    return w, v


def _strings(x: Any, path: str = "") -> Any:
    if isinstance(x, dict):
        for k, v in x.items():
            yield from _strings(k, path + "{}")
            yield from _strings(v, f"{path}.{k}")
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _strings(v, path + "[]")
    elif isinstance(x, str):
        yield path, x


def _word(w: str) -> re.Pattern[str]:
    return re.compile(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])")


@pytest.mark.slow
def test_nothing_served_holds_a_vessels_id_or_a_name_the_deck_has_not_had():
    """Test 1: the naval cruise at seed 7, its first twelve hours, the page's every snapshot and
    message each minute from 4,000 to 7,000 and each ten minutes else, a station's readings,
    log and state each ten minutes and at the finding's ticks; every string held against every
    vessel's id and every name the deck has not had by then."""
    w = _world(CRUISE)
    w.__dict__["sail_salt"] = SALT
    d = Driver(w)
    d.hold()
    sent: list[dict[str, Any]] = []
    d.add_listener(sent.append)
    vessels = [v for v in w.vessels.vessels if v is not w.vessels.own]
    ids = {v.id: _word(v.id) for v in vessels}
    names = {v.name: _word(v.name) for v in vessels if v.name}
    had: set[str] = set()
    found: list[tuple[int, str, str, str]] = []
    served_at: dict[int, dict[str, Any]] = {}
    last = 0

    def scan(where: str, payload: Any, t: int) -> None:
        for path, s in _strings(payload):
            found.extend((t, where + path, "id", vid) for vid, rx in ids.items() if rx.search(s))
            found.extend(
                (t, where + path, "name", n)
                for n, rx in names.items()
                if n not in had and rx.search(s)
            )

    while w.clock.tick < 12 * 3600:
        t0 = w.clock.tick
        step = 60 if 4000 <= t0 < 7000 else 600
        nxt = min((f for f in FINDING_TICKS if f > t0), default=None)
        d.tick(nxt - t0 if nxt is not None and nxt - t0 < step else step)
        t = w.clock.tick
        look = w.lookout
        for fid in look._sails_seen or {}:
            known = (look._sail_known or {}).get(fid, "") + " " + look.ident_name(fid)
            had.update(n for n in names if n.lower() in known.lower())
        snap = d.snapshot()
        scan("page.snapshot", snap, t)
        for m in sent:
            scan("page.message", m, t)
        sent.clear()
        if t % 600 == 0 or t in FINDING_TICKS:
            scan("page.hello_log", d.shown_log(500), t)
            scan("station.readings", T.readings(w, CAPTAIN), t)
            scan("station.read_log", T.read_log(w, CAPTAIN, since_tick=last), t)
            scan("station.state", T.state(w, CAPTAIN), t)
            last = t
        if t in FINDING_TICKS:
            served_at[t] = snap
    assert found == []
    # the finding's own: at 4,620 the Lark a sail, her key served in her stead
    lark = next(
        i
        for i in served_at[4620]["strangers"]["items"]
        if i["id"] == sail_keys.key_of(w, "lark", 4620)
    )
    assert lark["made_out"] == 0 and lark["known"] == "a sail" and lark["id"].startswith("sail-")
    assert all(i["id"].startswith("sail-") for i in served_at[6600]["strangers"]["items"])


def test_a_key_holds_through_a_save_and_its_replay_and_a_checkpoint(tmp_path):
    """Test 2: the encounter played ten minutes; each sail's key the same in its replay from
    the save, and in the world read back from its checkpoint; a save without a salt is given
    one at its loading, and keeps it."""
    w = _world(ENCOUNTER)
    w.run(600)
    keys = {i["id"] for i in Driver(w).snapshot()["strangers"]["items"]}
    assert keys and all(k.startswith("sail-") for k in keys)
    data = w.save()
    assert data["sail_salt"] == sail_keys.salt_of(w)
    again = replay.replay(json.loads(json.dumps(data)), ship_factory)
    assert again.clock.tick == w.clock.tick
    assert {i["id"] for i in Driver(again).snapshot()["strangers"]["items"]} == keys
    path = replay.write_checkpoint(w, tmp_path / "cp.gz")
    _, back = replay.read_checkpoint(path)
    assert {i["id"] for i in Driver(back).snapshot()["strangers"]["items"]} == keys
    # a save from before the salt: given one at its loading, and its next save keeps it
    old = json.loads(json.dumps(data))
    del old["sail_salt"]
    given = replay.replay(old, ship_factory)
    salt = sail_keys.salt_of(given)
    assert salt and salt != data["sail_salt"] and given.save()["sail_salt"] == salt


def test_two_observing_hulls_hold_different_keys_for_one_sail():
    """Test 3: a merchant brig made a crewed hull beside the frigate, both with the cutter in
    sight: each hull's door serves the cutter under a key of its own."""
    w, cutter = _with_a_cutter(10.0)
    off = destination(w.position, 200.0, 8.0 * units.CABLE)
    brig = put(
        w,
        "merchant brig",
        "britain",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "bound for Falmouth",
        intent="bound for Falmouth",
        name="Nancy",
    )
    hull = crews.promote(w, brig)
    w.run(180)
    assert w.lookout.made_out(cutter.id) is not None
    assert hull.lookout.made_out(cutter.id) is not None
    mine, hers = sail_keys.key_of(w, cutter.id), sail_keys.key_of(hull, cutter.id)
    assert mine != hers
    assert sail_keys.served(w, cutter.id) == mine and sail_keys.served(hull, cutter.id) == hers


def test_a_sail_lost_and_raised_again_comes_with_a_new_key():
    """Test 4: the lookout keeps no reckoning that a sail raised again is the same (her level
    and her name are lost with her), so the plain rule: the same key while she is held in
    sight, a new one when she is raised again; a line of her loss keeps the key of the sighting
    it was written in."""
    w = world_at(49.5, -5.5)
    w.run(60)
    off = destination(w.position, 180.0, 6.0 * units.NAUTICAL_MILE)  # a far body, in sight
    v = put(
        w,
        "merchant brig",
        "britain",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "bound for Falmouth",
        intent="bound for Falmouth",
        name="Nancy",
    )
    w.run(120)
    assert w.lookout.made_out(v.id) is not None and v.crew is None
    first = sail_keys.key_of(w, v.id)
    w.run(300)
    assert sail_keys.key_of(w, v.id) == first  # held in sight
    near = v.position
    v.position = destination(w.position, 180.0, 40.0 * units.NAUTICAL_MILE)
    w.run(120)
    assert w.lookout.made_out(v.id) is None  # lost
    lost = next(e for e in reversed(w.log) if e.kind == "lookout.sail_lost")
    assert sail_keys.served(w, lost.data, lost.tick)["id"] == first
    # what is seen of her after that, her light by night, is not known for that sail (588)
    after = sail_keys.key_of(w, v.id)
    assert after != first
    v.position = near
    w.run(120)
    again = sail_keys.key_of(w, v.id)
    assert w.lookout.made_out(v.id) is not None and again not in (first, after)
    w.run(120)
    assert sail_keys.key_of(w, v.id) == again


def test_a_sail_that_fades_to_her_light_in_one_look_is_not_told_by_the_lights_line():
    """The door's reader on 588: at a mile by night her sail is lost and her light raised in the
    same look, and the light's line, and the page's state that second, had the lost sail's key."""
    from freesail.ui.server import event_dict
    from tests.test_signal_guns import _company_by_night

    w, consort = _company_by_night(0.9, lantern=True, heaves=False)
    consort.crew.submit("steer E")  # she stands away from us
    w.run(60)
    sail = sail_keys.key_of(w, consort.id)
    began = len(w.log)
    for _ in range(1200):
        w.run(1)
        if any(e.kind == "lookout.sail_lost" for e in list(w.log)[began:]):
            break
    now = int(w.clock.tick)
    lines = [e for e in list(w.log)[began:] if e.tick == now and e.kind.startswith("lookout.")]
    (lost,) = [e for e in lines if e.kind == "lookout.sail_lost"]
    (light,) = [e for e in lines if str(e.data.get("id", "")).startswith("light:")]
    assert sail_keys.served(w, lost.data, lost.tick)["id"] == sail
    told = str(sail_keys.served(w, event_dict(light), light.tick))
    assert sail not in told and str(consort.id) not in told
    state = sail_keys.served(w, {"id": light.data["id"]})["id"]
    w.run(60)
    assert state == f"light:{sail_keys.key_of(w, consort.id)}"  # and she keeps it


def test_a_vessels_id_sent_back_is_refused_as_any_unknown_name_and_her_key_is_taken():
    """Test 5: 'chase' given at the page and by a station: her id and her name (not made out)
    are refused word for word as a name nothing answers to, and written in the log as that
    refusal is and no otherwise; her key gives chase."""
    w, v = _with_a_cutter(6.0)
    w.run(120)
    seat_captain(w)
    d = Driver(w)
    d.hold()

    def said(text: str) -> tuple[str, str]:
        page = d.submit(text).text
        station = str(T.call(w, CAPTAIN, "submit_order", {"text": text}))
        return page, station

    lines = len(w.log)
    for guess in (v.id, "Renard"):
        page, station = said(f"chase {guess}")
        unknown = said("chase ship-99")[0].replace("ship-99", guess).replace("'ship 99'", "")
        assert page == station
        assert page.replace(repr(" ".join(guess.lower().replace("-", " ").split())), "") == unknown
    # in the log as the refusal of a name nothing answers to is (carried fault 175: kept out of
    # the log, the guess was told from a made-up word by the log itself): the asker's own
    # words refused, and nothing else that names her
    told = [e for e in w.log[lines:] if v.id in e.text or "Renard" in e.text]
    assert told and all(
        e.kind == "order.rejected" and e.data["order"] in (f"chase {v.id}", "chase Renard")
        for e in told
    )
    made_up = [e for e in w.log[lines:] if e.data.get("order") == "chase ship-99"]
    assert len(told) == len(made_up)
    page, station = said(f"chase {sail_keys.key_of(w, v.id)}")
    assert page.startswith("Gave chase to a cutter") and station.startswith("Gave chase")


def test_the_director_and_the_games_own_log_keep_the_truth():
    """Test 6: the director's truth names each ship by her own name with her true place, one
    the deck has not made out among them, and holds no key; the game's own log keeps her id in
    its lines' data, which the door alone names by her key."""
    w = directed()
    put(w, "merchant brig", "britain", "49 00 N 6 20 W", "bound for Falmouth", "bound for Falmouth")
    seat_director(w, [])
    w.run(600)
    truth = json.dumps(T.call(w, DIRECTOR, "truth", {}))
    assert '"name": "X"' in truth and "sail-" not in truth
    near, _ = _with_a_cutter(10.0)
    near.run(120)
    lines = [e for e in near.log if e.kind.startswith("lookout.") and "ship-1" in str(e.data)]
    assert lines and "ship-1" not in json.dumps(sail_keys.served(near, [e.data for e in lines]))
