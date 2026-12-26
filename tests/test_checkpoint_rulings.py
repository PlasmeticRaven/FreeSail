"""Truth 7-999 (carried fault 204): what a world can hold, a checkpoint may hold.

The loader's list of names was written from a census of the games it played, and refused
what no game of it had held: with a book drafted, a watch called, the upper masts being sent
down or the studding sails coming in for a tack, a game's checkpoint could not be read (it was
replayed from its start), no copy of it could be made, and a world order was performed with no
trial. Here every class of the game is ruled on by name, and each of those games is saved,
loaded, copied and sailed on.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from freesail.agents import Reply
from freesail.agents import director as D
from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail.core.checkpoint_names import ADMITTED
from freesail.core.world import Scenario

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import checkpoint_names as C  # noqa: E402

FRIGATE = "data/ships/frigate-36.yaml"
BOOK = 'draft a book "the passage": We made the Lizard at noon; all well.'


def test_truth_7_999_every_class_of_the_game_is_on_the_list_or_left_off_by_name():
    """A class that is neither fails here, whatever games are played, and the failure says what
    to do. An error is left off by its kind."""
    classes, listed, off = C.game_classes(), set(ADMITTED), C.left_off()
    assert len(classes) > 400
    wanting = C.unruled(listed)
    assert not wanting, "\n".join(map(C.unruled_words, wanting))
    assert not listed & off, "on the list and left off"
    assert not off - classes, "left off, and no class of the game any more"
    assert not off & set(C.by_kind(off)), "left off by its kind already: no row is wanted"
    assert C.held() <= listed, "held, and not on the list: write it with the tool"
    assert all(len(why.split()) > 2 for why in [*C.LEFT_OFF, *C.HELD.values()])
    counted = [x for names in C.LEFT_OFF.values() for x in names]
    assert len(counted) == len(set(counted))


@pytest.mark.parametrize(
    "file, line, wanted",
    [
        ("world/weather.py", "class Barometer:\n    pass", "freesail.world.weather.Barometer"),
        ("agents/agent.py", "class Mood:\n    pass", "freesail.agents.agent.Mood"),
        (
            "core/clock.py",
            "def f():\n    class In:\n        pass",
            "freesail.core.clock.f.<locals>.In",
        ),
        ("world/weather.py", "class NoGlass(ValueError):\n    pass", None),
        (
            "world/books.py",
            "class Lost(Exception):\n    pass\n\n\nclass Quite(Lost):\n    pass",
            None,
        ),
        ("ui/console.py", "class Lamp:\n    pass", "freesail.ui.console.Lamp"),
        (
            "world/books.py",
            "class Lost(Exception):\n    def __init__(self, world):\n        self.world = world",
            "freesail.world.books.Lost",
        ),
        (
            "world/orders.py",
            "class Quite(_JudgedOnly):\n    pass",
            "freesail.world.orders.Quite",
        ),
    ],
    ids=[
        "the world's",
        "a station's",
        "in a function",
        "an error",
        "an error's kin",
        "the interface's",
        "an error that carries more",
        "the kin of one",
    ],
)
def test_truth_7_999_a_new_class_nobody_ruled_on_is_named(file, line, wanted, tmp_path):
    """A class written into a copy of the game: a plain one is asked after by its name and the
    line to write, whatever its folder, and an error asks for none."""
    import shutil

    for part in ("freesail", "tools"):
        shutil.copytree(ROOT / part, tmp_path / part, ignore=shutil.ignore_patterns("__pycache__"))
    (tmp_path / "data").symlink_to(ROOT / "data")
    with (tmp_path / "freesail" / file).open("a", encoding="utf-8") as f:
        f.write(f"\n\n{line}\n")
    said = subprocess.run(
        [sys.executable, "tools/checkpoint_names.py", "--rulings"],
        cwd=tmp_path,
        env={"PATH": "", "PYTHONPATH": str(tmp_path)}
        # (Windows has no sockets without it, and `asyncio` cannot be imported)
        | {k: os.environ[k] for k in ("SYSTEMROOT",) if k in os.environ},
        capture_output=True,
        text=True,
        timeout=300,
    )
    told = f"{said.stdout}\n{said.stderr}"
    # a tool that fell over ends with 1 as well, which is no answer of its own
    assert "Traceback" not in said.stderr and "names in the census" in said.stdout, told
    asked = [t for t in said.stdout.splitlines() if "ruled on by nobody" in t]
    assert asked == ([] if wanted is None else [C.unruled_words(wanted)]), told
    assert said.returncode == (1 if wanted else 0), told


def test_truth_7_999_no_class_is_missed_for_where_it_is_written(tmp_path, monkeypatch):
    """The classes are read from the files and not from what a game imported: one in a module
    nothing imports, one in another class, one under a `try` or an `if`, one in `__main__`, and
    one made inside a function, which a pickle could not name."""
    (tmp_path / "freesail" / "deep").mkdir(parents=True)
    (tmp_path / "freesail" / "deep" / "lone.py").write_text(
        "class A:\n    class B:\n        pass\n"
        "try:\n    class C: pass\nexcept Exception:\n    class D: pass\n"
        "if 1:\n    class E: pass\nelse:\n    class F: pass\n"
        "def f():\n    class I: pass\n"
    )
    (tmp_path / "freesail" / "__main__.py").write_text("class G: pass\n")
    (tmp_path / "freesail" / "deep" / "__init__.py").write_text("class H: pass\n")
    monkeypatch.setattr(C, "ROOT", tmp_path)
    lone = {("freesail.deep.lone", n) for n in ("A", "A.B", "C", "D", "E", "F")}
    lone |= {("freesail.deep.lone", "f.<locals>.I")}
    assert C.game_classes() == lone | {("freesail.__main__", "G"), ("freesail.deep", "H")}


def test_truth_7_999_the_reading_finds_every_class_an_import_finds():
    """The other way about: every class the game's modules define when imported was read."""
    said = subprocess.run(
        [
            sys.executable,
            "-c",
            "import freesail, importlib, inspect, pkgutil\n"
            "for m in pkgutil.walk_packages(freesail.__path__, 'freesail.'):\n"
            "    if m.name.endswith('__main__'): continue\n"
            "    module = importlib.import_module(m.name)\n"
            "    for _, c in inspect.getmembers(module, inspect.isclass):\n"
            "        if c.__module__ == m.name: print(m.name, c.__qualname__)\n",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
        timeout=300,
    ).stdout
    imported = {tuple(line.split(" ", 1)) for line in said.splitlines()}
    assert len(imported) > 400 and not imported - C.game_classes()


# ---------------------------------------------------------------------------
# A game saved with each of them in hand goes on as the game that was never saved
# ---------------------------------------------------------------------------


def _under_sail(path: str, **where):
    """On the starboard tack, 67.5 degrees off a steady northerly of 15 knots, under plain sail."""
    air = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
        **where,
    )
    w = make_world(7, path, air)
    w.submit("set plain sail")
    w.submit("brace sharp up on the starboard tack")
    for _ in range(8):
        w.run(120)
        w.submit("trim sails")
    return w


def _probe(tmp, doc: str):
    from tests import rig_fixtures
    from tests.test_lateen_whole import _dipping

    return str(rig_fixtures.write_ship(_dipping(getattr(rig_fixtures, doc)()), tmp, doc))


def _on(name: str):
    """What a script has in hand under a name, while it is not done."""

    def now(w):
        for i in w.ship.extra["evolutions"].instances:
            thing = getattr(i.script, name, None)
            if thing is not None and not getattr(thing, "done", False):
                return thing
        return None

    return now


def _xebec(tmp):
    return _under_sail(_probe(tmp, "xebec_probe_doc")), "tack ship", _on("lateen_change")


def _tartane(tmp):
    return _under_sail("data/ships/tartane.yaml"), "wear ship", _on("lateen_change")


def _settee(tmp):
    from tests.test_settee import _world

    return _world(tmp, settle_s=1200), "tack ship", _on("settee_change")


def _studding_sails(tmp):
    from tests.test_studding import NINE_POINTS, scenario_world

    w = scenario_world(FRIGATE, NINE_POINTS, 8.0)
    w.submit("set plain sail")
    w.run(500)
    for order in (
        "rig out the fore topmast studdingsail boom",
        "set the fore topmast studdingsail",
    ):
        assert w.submit(f"{order}, starboard").kind == "order.accepted"
        w.run(600)

    def coming_in(w):
        thing = _on("studding")(w)
        return thing if thing is not None and thing.progress < 1.0 else None

    return w, "wear ship", coming_in


def _masts(tmp):
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12.0))
    w.run(5)
    return w, "send down the topgallant masts", _on("rig")


def _watch(tmp):
    w = make_world(7, FRIGATE, Scenario(wind_from_deg=0.0, wind_speed_kn=12.0))
    w.run(5)
    return w, "call the watch", lambda w: (w.ship.extra.get("watch_calls") or [None])[0]


def _book(tmp):
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/gate-5b-passage.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(30)
    return w, BOOK, lambda w: w.books if w.books is not None and w.books.items else None


def _stand_by(tmp):
    """The captain, a scripted model, orders a course and stands by till her way is settled. He
    wakes then, and only a model could go on: the scene ends with the second he wakes in."""
    from tests.test_harness_instruments import call, off_the_lizard, seated

    w = off_the_lizard()
    seated(w, [call("stand_by", until="her way settled"), Reply()])

    def now(w):
        kept = w.agents["captain"]._stand_by_watch or {}
        return next((c for c, _memory in kept.values() if type(c).__name__ == "Tripwire"), None)

    return w, "steer north by east", now


# the game to the order, the order, the thing in hand; and the class held
HANDS = {
    "the xebec's lateens": (_xebec, "LateenChange"),
    "the tartane's lateen": (_tartane, "LateenChange"),
    "a settee": (_settee, "SetteeChange"),
    "the studding sails": (_studding_sails, "StuddingSailsIn"),
    "the topgallant masts": (_masts, "_Rig"),
    "a watch coming up": (_watch, "WatchCall"),
    "a stand-by for her way": (_stand_by, "Tripwire"),
    "a book": (_book, "Books"),
}
AFTER_S = 120  # sailed on for, past the thing's last second


def _plain(thing) -> dict:
    """The thing's own plain fields as they read: a record's by name, so that one left out of
    a pickle while it is false reads as it does in play."""
    names = set(vars(thing)) | set(getattr(type(thing), "__dataclass_fields__", ()))
    read = {k: getattr(thing, k) for k in sorted(names)}
    return {k: v for k, v in read.items() if isinstance(v, (str, int, float, type(None)))}


def _whole(thing, deep: int = 4):
    """All a thing holds: its lists, its tables and the things in them, a sail, a spar or a
    hand by its name, the ship and the world by their kind alone."""
    if thing is None or isinstance(thing, (str, int, float)):
        return thing
    if isinstance(thing, dict):
        return [(_whole(k, deep), _whole(v, deep)) for k, v in thing.items()]
    if isinstance(thing, (set, frozenset)):
        return sorted(repr(_whole(x, deep)) for x in thing)
    if isinstance(thing, (list, tuple)):
        return [_whole(x, deep) for x in thing]
    kind = type(thing).__name__
    if hasattr(thing, "id"):
        return kind, str(thing.id)
    if not hasattr(thing, "__dict__") or kind in ("Ship", "World", "Hull", "Crew") or not deep:
        return kind, repr(thing) if type(thing).__module__ == "datetime" else ""
    names = set(vars(thing)) | set(getattr(type(thing), "__dataclass_fields__", ()))
    return kind, [(k, _whole(getattr(thing, k), deep - 1)) for k in sorted(names)]


def _state(w, now) -> str:
    """The game at a tick, read field by field: her log, her motion, every sail and spar, the
    work in hand and what this scene has in hand, whole."""
    ship, thing = w.ship, now(w)
    work = ship.extra["evolutions"].instances if "evolutions" in ship.extra else []
    return repr(
        (
            w.clock.tick,
            len(w.log),
            [e.text for e in list(w.log)[-3:]],
            _plain(ship.dyn),
            [_plain(s) for s in ship.sails.values()],
            [_plain(s) for s in ship.spars.values()],
            [(i.evo.id, _plain(i), _plain(i.script) if i.script else None) for i in work],
            [
                (name, h.agent.words(), _whole(getattr(h, "_stand_by_watch", None)))
                for name, h in w.agents.items()
            ],
            [_plain(hand) for hand in ship.extra["crew"].sailors] if "crew" in ship.extra else [],
            _whole(thing),
        )
    )


@pytest.mark.parametrize("hand", HANDS)
def test_truth_7_999_a_game_saved_with_it_in_hand_goes_on_as_the_game_never_saved(hand, tmp_path):
    """Saved early in the work, midway and in its last second, and loaded from the checkpoint,
    the game is second by second the one that was never saved; and so is the one the save's
    journal replays. A copy of it can be made at each."""
    make, held = HANDS[hand]
    w, order, now = make(tmp_path)
    w.submit(order)
    never, span = {}, []
    after = 0 if hand == "a stand-by for her way" else AFTER_S
    while len(span) < 2 or w.clock.tick < span[-1] + max(after, 1):
        w.tick()
        never[w.clock.tick] = _state(w, now)
        if now(w) is not None and (hand != "a book" or w.clock.tick < 60):
            span.append(w.clock.tick)
        assert w.clock.tick < 6000, "never in hand"
    digest = w.log.digest()
    end = w.clock.tick if after else span[-1] + 1  # the second of his waking

    for at in sorted({span[0], span[len(span) // 2], span[-1]}):
        w, order, now = make(tmp_path)
        w.submit(order)
        w.run(at - w.clock.tick)
        assert type(now(w)).__name__ == held
        assert _state(w, now) == never[at]
        assert type(now(replay.trial_copy(w, raising=True))).__name__ == held
        path = replay.save_to_file(w, tmp_path / f"at{at}.json")
        back, report = replay.load_report(path, ship_factory)
        assert report.how == "checkpoint", report.checkpoint
        assert type(now(back)).__name__ == held and _state(back, now) == never[at]
        while back.clock.tick < end:
            back.tick()
            assert _state(back, now) == never[back.clock.tick], (at, back.clock.tick)
        assert back.log.digest() == digest
        replay.checkpoint_path(path).unlink()
        back, report = replay.load_report(path, ship_factory)
        assert report.how == "replay" and _state(back, now) == never[at]
        while back.clock.tick < end:
            back.tick()
            assert _state(back, now) == never[back.clock.tick], (at, back.clock.tick)
        assert back.log.digest() == digest


def test_truth_7_999_with_a_book_drafted_a_world_order_is_tried_before_it_is_done(monkeypatch):
    """With no copy to be had, the dry run answered that it could not be tried, and an order
    that failed inside left its first half done: a passenger came aboard whom the station then
    refused (the scene of truth 7-652)."""
    from tests.test_known_truths import _directed_under

    w = _directed_under("driver")
    assert "drafted" in w.submit(BOOK).text
    said = D.dry_run(w, 'person: make "Mr Abel Coffin", a passenger, ashore at Falmouth')
    assert "it would be performed" in said and "could not be tried" not in said, said
    said = D.direct(w, 'person: make "Mr Abel Coffin", a passenger, ashore at Falmouth')
    assert said.startswith("Done:"), said
    lines = len(list(w.log))
    bind = type(w.stations).bind

    def raises(self, name, person=None, *a, **kw):
        if "Coffin" in str(getattr(person, "name", person) or ""):
            raise ValueError("nobody by that name.")
        return bind(self, name, person, *a, **kw)

    monkeypatch.setattr(type(w.stations), "bind", raises)
    said = D.direct(w, 'person: "Mr Abel Coffin" comes aboard as passenger')
    assert "nothing of it was done" in said, said
    assert not w.people.find("Mr Abel Coffin").aboard
    assert not any("came aboard" in e.text for e in list(w.log)[lines:])


@pytest.mark.parametrize("rig", ["a lateen", "a settee"])
def test_truth_7_999_with_a_yard_being_changed_a_world_order_is_tried_before_it_is_done(
    rig, monkeypatch, tmp_path
):
    """The lead's second condition, and what overturned the ruling of November: while a yard was
    being changed there was no copy, the dry run could not try an order, and one that failed
    inside (a ship put on the sea, and an error after it) left what it had done."""
    from tests import rig_fixtures

    path = (
        "data/ships/tartane.yaml"
        if rig == "a lateen"
        else str(rig_fixtures.write_ship(rig_fixtures.brig_with_settee_doc(), tmp_path, "settee"))
    )
    w = _under_sail(path, position={"lat_deg": 49.5, "lon_deg": -5.5}, region="channel-west")
    now = _on("lateen_change" if rig == "a lateen" else "settee_change")
    w.submit("wear ship")
    while now(w) is None:
        w.tick()
        assert w.clock.tick < 3000, "never in hand"
    w.run(1)
    assert now(w) is not None
    brig = 'ship: a merchant brig "Nancy" of Britain at 49 30 N 4 20 W, bound for Falmouth'
    said = D.dry_run(w, brig)
    assert "could not be tried" not in said and "Nancy" in said, said

    add = type(w.vessels).add

    def raises(self, vessel, *a, **kw):
        add(self, vessel, *a, **kw)
        raise ValueError("the sea is full.")

    monkeypatch.setattr(type(w.vessels), "add", raises)
    e = w.world_order(brig)
    monkeypatch.undo()
    assert e.data["result"] == "failed" and "nothing of it was done" in e.text, e.text
    assert w.vessels.find("Nancy") is None and now(w) is not None


def test_truth_7_999_a_refused_checkpoint_is_said_in_the_games_words(monkeypatch, tmp_path):
    """What the list has not is still refused, and the player is told in words of the game: no
    module's name, and no name of an error."""
    monkeypatch.setattr(
        replay, "ADMITTED", ADMITTED - {("freesail.world.books", n) for n in ("Books", "Book")}
    )
    w, order, _now = _book(tmp_path)
    w.submit(order)
    path = replay.save_to_file(w, tmp_path / "game.json")
    _back, report = replay.load_report(path, ship_factory)
    assert report.how == "replay"
    said = "it holds a thing of a kind a checkpoint may not hold, 'Books'"
    assert report.checkpoint == f"{replay.COULD_NOT_BE_READ} ({said})"
    assert f"could not be copied to try it ({said})" in D.dry_run(w, "weather: a gale")
    with pytest.raises(replay.CheckpointRefused) as refused:
        replay.trial_copy(w, raising=True)
    assert (refused.value.module, refused.value.name) == ("freesail.world.books", "Books")
