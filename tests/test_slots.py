"""Truth 7-999, the lead's must of 22 December (carried fault 204): a saved line is never a
program. A line from a checkpoint is filled by its named slots alone; an attribute's walk in it
comes out as it was written, and is not taken. The walks here are harmless ones."""

from __future__ import annotations

import dataclasses
import string
from pathlib import Path

import pytest
import yaml

from freesail.api.session import make_world
from freesail.core.slots import fill, slots
from freesail.core.world import Scenario

ROOT = Path(__file__).resolve().parents[1]
WALK = "{side.__class__.__name__} {ship.__class__} {side!r}"


class Told:
    """A value that tells when it is walked."""

    def __init__(self):
        self.__dict__["walked"] = []

    def __getattr__(self, name):
        self.walked.append(name)
        return "taken"

    def __str__(self):
        return "whole"


def test_a_slot_is_filled_and_nothing_else_is_read():
    told = Told()
    assert (
        fill("the {side}: {side.name}, {none}", {"side": told}) == "the whole: {side.name}, {none}"
    )
    assert told.walked == []
    assert fill("{a}", {"a": "{b}", "b": "no"}) == "{b}"  # a value is not read for slots
    odd = WALK + " {side:>9} {0} {side[0]} {} {{side} }"
    assert fill(odd, {"side": "larboard", "ship": told}) == odd.replace("{{side}", "{larboard")
    assert told.walked == []


def _texts(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _texts(v)
    elif isinstance(node, list):
        for v in node:
            yield from _texts(v)


@pytest.mark.parametrize("folder", ["evolutions", "captains"])
def test_every_line_of_the_games_own_files_is_filled_as_it_was(folder):
    """Beside the language's own formatting: the same words, for every line that has a slot."""
    seen = 0
    for path in sorted((ROOT / "data" / folder).rglob("*.yaml")):
        for line in _texts(yaml.safe_load(path.read_text(encoding="utf-8"))):
            if "{" not in line and "}" not in line:
                continue
            seen += 1
            names = {name for _, name, _, _ in string.Formatter().parse(line) if name}
            assert names == slots(line), (path.name, line)
            values = {name: f"<{name}>" for name in names}
            assert fill(line, values) == line.format_map(values), (path.name, line)
    assert seen > 5


def _frigate():
    w = make_world(7, "data/ships/frigate-36.yaml", Scenario(wind_from_deg=0.0, wind_speed_kn=12.0))
    w.run(5)
    return w


def test_an_evolutions_saved_line_is_not_walked():
    w = _frigate()
    w.submit("set the jib")
    (inst, *_) = w.ship.extra["evolutions"].instances
    runner = w.ship.extra["evolutions"]
    inst.params["side"] = Told()
    said = runner._format(inst, "{side}: " + WALK + " {ship}")
    assert said.startswith("whole: ") and said.endswith(f" {w.ship.name}")
    assert "{side.__class__.__name__} {ship.__class__} {side!r}" in said
    assert inst.params["side"].walked == []
    # and by the road a log's line takes
    evo = inst.evo
    inst.evo = dataclasses.replace(evo, on_start=dataclasses.replace(evo.on_start, log=WALK))
    assert runner._format(inst, inst.evo.on_start.log) == WALK


def test_a_settees_saved_words_are_not_walked(tmp_path):
    from freesail.evolutions.scripts import SetteeChange
    from tests import rig_fixtures

    path = rig_fixtures.write_ship(rig_fixtures.brig_with_settee_doc(), tmp_path, "settee")
    w = make_world(7, str(path), Scenario(wind_from_deg=0.0, wind_speed_kn=12.0))
    w.submit("set plain sail")
    w.run(900)
    change = SetteeChange(w.ship)
    assert change.ids
    change.change("starboard", 1.0, "The {sail}, {side}. " + WALK)
    n = len(w.ship.notes)
    assert change.advance(5.0, 1.0)
    (said,) = [str(note) for note in w.ship.notes[n:] if "{side." in str(note)]
    assert WALK in said and ", starboard. " in said


def test_a_captains_saved_book_is_not_walked():
    """A line of his book whose slot has no value is left out as before, and a walk is no slot."""
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    w.world_order(
        'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
        "bound for Falmouth"
    )
    w.run(61)
    him = w.vessels.find("X").crew.captain
    state = next(s for s in him.doctrine.books if him._book_lines(s))
    lines = ["{course.__class__} is said", "{no_such_slot} is left out", "plain"]
    him.doctrine = dataclasses.replace(him.doctrine, books={state: lines})
    assert him._book_lines(state) == ["{course.__class__} is said", "plain"]


def test_a_drills_saved_refusal_is_not_walked():
    from freesail.agents import Harness
    from freesail.agents.agent import officer
    from freesail.agents.fake import Fake, call

    w = _frigate()
    h = Harness(w, officer(world=w), Fake([]))
    h.drill = (["steer north"], "'{text}' is not of the drill. {text.__class__.__name__}")
    said = h._call(call("submit_order", text="wear  ship"))
    assert said == "'wear ship' is not of the drill. {text.__class__.__name__}"


THINGS = {
    "the World": lambda w: w,
    "a class": lambda w: type(w),
    "a class of a ship's": lambda w: type(w.ship),
    "a module": lambda w: string,
    "a function": lambda w: fill,
}


def _crafted(part, thing):
    """A jib being set, its steps' trees changed as one from elsewhere may have them, the way
    beginning at a thing put in the work's params."""
    from freesail.evolutions import expr

    w = _frigate()
    w.submit("set the jib")
    (inst, *_) = w.ship.extra["evolutions"].instances
    inst.params["w"] = thing(w)
    at, number = expr.parse("params.w"), expr.parse("5")
    changed = {
        "condition": {"condition": expr.parse("params.w.serial - 1")},
        "via": {"via": expr.parse("params.w.serial")},
        "sets": {"sets": {"a": (at, "serial", number)}},
        "ramp": {"ramp": {"a": (at, "serial", number)}},
        "sets, hidden": {"sets": {"a": (expr.parse("ship"), "_hidden", number)}},
        "ramp, hidden": {"ramp": {"a": (expr.parse("ship"), "_hidden", number)}},
        "sets, a mapping's own": {"sets": {"a": (expr.parse("params"), "items", number)}},
        "sets, a mapping's none": {"sets": {"a": (expr.parse("params"), "none", number)}},
        "the less of a word": {"condition": expr.parse("-furled")},
        "ramp, not begun": {"ramp": {"a": (expr.parse("sail"), "reefs", number)}},
        "sets, a figure without end": {
            "sets": {"a": (expr.parse("sail"), "reefs", ("num", float("inf")))}
        },
        "a tree cut short": {"condition": ("cmp", "<")},
    }[part]
    steps = tuple(dataclasses.replace(s, **changed) for s in inst.evo.steps)
    inst.evo = dataclasses.replace(inst.evo, steps=steps)
    if part != "ramp, not begun":
        inst.ramp_start["a"], inst.ramp_target["a"] = 1.0, 5.0
    return w, inst


@pytest.mark.parametrize("thing", list(THINGS))
@pytest.mark.parametrize("part", ["condition", "via", "sets", "ramp"])
def test_a_saved_expression_reads_and_sets_no_more_than_a_ship(part, thing, monkeypatch):
    """The lead's reader's fifth road: a work in hand is kept with its expressions, and by one
    from elsewhere a walk could begin at whatever the work was given; a figure of a class was
    changed so for every game after it in the program. Neither the World, nor a class, a module
    or a function is read or set."""
    marker, to = "MARKER-0000", THINGS[thing](_frigate())
    if thing != "the World":
        monkeypatch.setattr(to, "serial", marker, raising=False)
    w, inst = _crafted(part, THINGS[thing])
    if thing == "the World":
        w.serial, to = marker, w
    w.run(200)
    told = " ".join(e.text for e in w.log)
    assert "is no part of a ship" in told, told[-600:]
    assert marker not in told and to.serial == marker
    assert inst not in w.ship.extra["evolutions"].instances


@pytest.mark.parametrize(
    "part",
    [
        "sets, hidden",
        "ramp, hidden",
        "sets, a mapping's own",
        "sets, a mapping's none",
        "the less of a word",
        "ramp, not begun",
        "sets, a figure without end",
        "a tree cut short",
    ],
)
def test_a_crafted_step_ends_its_own_work_and_not_the_second(part):
    w, inst = _crafted(part, lambda w: None)
    w.ship._hidden = 1.0
    w.run(200)
    assert w.clock.tick == 205 and w.ship._hidden == 1.0
    assert inst not in w.ship.extra["evolutions"].instances
    assert any("could not be" in e.text for e in w.log)
