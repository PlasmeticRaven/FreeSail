"""The measuring scripts (`tools/measuring`): each run on a small road, and what it prints read. How
the ships sail is not judged here but by their own tests: a script is held to building the road it
says, to telling an order taken from one refused, and to seeing a difference where there is one."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "measuring"))

import astray  # noqa: E402
import berths  # noqa: E402
import midserve  # noqa: E402
import midwork  # noqa: E402
import roads  # noqa: E402
import scud_warning  # noqa: E402
import two_trees  # noqa: E402

from freesail import units  # noqa: E402
from freesail.core import replay  # noqa: E402

# a minute by the wind and the gale come on, for a road of a few seconds
SHORT = ["--settle", "60", "--knots", "35"]
IN_HAND = ["--state", "take in the mainsail", "--waits", "3", "--no-head-to-wind"]


@pytest.fixture(autouse=True)
def _at_the_root(monkeypatch):
    monkeypatch.chdir(ROOT)


def test_midwork_gives_each_order_with_the_sail_still_coming_in(capsys):
    """The xebec under her fore and mizen, each taken in in turn: both cases sailed with the hands
    still at it, and every order's answer printed under it."""
    road = ["xebec", *SHORT, *IN_HAND, "--orders", "scud", "heave to", "--follow", "5"]
    assert midwork.main(road) == 0
    said = capsys.readouterr().out
    cases = re.findall(r"^-- take in the mainsail \| 3 s into '(.+)' \|", said, re.M)
    assert cases == ["take in the foresail", "take in the mizen"]
    assert said.count("order.accepted Order: scud.") == 2
    assert said.count("Order not carried out ('heave to')") == 2
    assert "4 orders given with a sail coming in" in said


def test_a_road_whose_state_is_refused_is_not_sailed(capsys):
    """An order that builds the road and is refused stops it, in words: passed over, she would be
    measured in a state the page names and she is not in."""
    with pytest.raises(SystemExit, match="the road is not built: 'take in the main topsail'"):
        midwork.main(["xebec", *SHORT, "--state", "take in the main topsail"])


def test_the_road_is_what_it_says_at_the_second_the_order_is_given():
    """The wind come on; the sail named still set, with the hands at it; then the same again with
    her brought head to wind and stopped."""
    p = roads.parser("")
    roads.add_work_in_hand(p)
    args = p.parse_args(["xebec", *SHORT, "--state", "", "--waits", "3"])
    met = list(roads.with_work_in_hand(args))
    plain, irons = "all plain sail", "brought head to wind, all plain sail"
    assert [state for state, *_ in met] == [plain] * 3 + [irons] * 3
    for state, order, _wait, world in met:
        coming_in = [sid for sid in roads.set_sails(world) if roads.hands_on(world, sid)]
        assert [f"take in the {roads.called(world, sid)}" for sid in coming_in] == [order]
        assert units.ms_to_knots(world.wind.speed) == pytest.approx(35.0, abs=0.5)
        off, way = roads.off_and_way(world)
        assert (off < 60.0 and way < 0.0) if state == irons else (off > 60.0 and way > 3.0)


def test_the_last_order_of_a_road_is_kept_till_the_hands_are_done(monkeypatch):
    """At once, `scud` is given with the mizen still coming in; in turn, with nothing in hand."""
    world = roads.by_the_wind("xebec", 7, 0.0, 60)
    given = []

    def watched_copy(w):
        tried = replay.trial_copy(w)
        submit = tried.submit

        def watched_submit(order):
            given.append((order, roads.hands_on(tried)))
            return submit(order)

        tried.submit = watched_submit
        return tried

    monkeypatch.setattr(roads, "copy", watched_copy)
    for last_waits in (False, True):
        midserve.follow(world, ("take in the mizen", "scud"), False, last_waits, 10)
    assert given[1::2] == [("scud", True), ("scud", False)]


def test_midserve_follows_the_orders_a_refusal_names_and_judges_them(capsys):
    """Her fore lateen coming in over her mizen, `heave to` names two orders: followed for ten
    minutes they put her before the wind. `trim sails` beside them leaves her under her mizen alone,
    going astern: followed, said not to serve, and not counted among those named."""
    road = ["xebec", *SHORT, *IN_HAND, "--orders", "heave to", "--beside", "trim sails"]
    assert midserve.main([*road, "--follow", "600"]) == 0
    said = capsys.readouterr().out
    fore = [line for line in said.splitlines() if "into 'take in the foresail'" in line]
    assert len(fore) == 3 and "| not named | 'trim sails' |" in fore[2]
    assert fore[2].endswith("| DOES NOT SERVE")
    for line, last in zip(fore, ("", " in turn"), strict=False):
        assert f"'take in the mizzen lateen', 'scud'{last} | " in line and line.endswith("| serves")
    assert re.search(r"^(\d+) roads named, \1 served$", said, re.M)


def test_astray_tells_a_ship_on_record_as_hove_to_from_one_that_never_is(capsys):
    """The cutter is laid to by `heave to`; the xebec is refused it, and is never on record. The
    page asks for such a control beside every ship that shows nothing."""
    road = [*SHORT, "--orders", "heave to", "--times", "1", "--every", "30", "--follow", "480"]
    lines, tallies = {}, {}
    for ship in ("cutter", "xebec"):
        assert astray.main([ship, *road, "--lines"]) == 0
        lines[ship], _, end = capsys.readouterr().out.partition("every line said: ")
        digest, tally, *_ = end.splitlines()
        assert re.fullmatch(r"[0-9a-f]{16}", digest)
        tallies[ship] = {k: int(n) for k, _, n in (t.rpartition(" ") for t in tally.split("; "))}
    assert tallies["cutter"]["on record"] == lines["cutter"].count(" ship.hove_to ") > 0
    assert tallies["xebec"]["on record"] == lines["xebec"].count(" ship.hove_to ") == 0
    assert tallies["cutter"]["to lie to"] == tallies["xebec"]["to lie to"] > 0


def test_scud_warning_counts_the_words_it_is_given_and_tries_the_orders(capsys):
    """A minute before the wind, counting the orders taken: `scud` alone, and none of those that
    brought her there. Then two orders tried from it, one taken and one refused. With no such line
    it says so and tries none."""
    road = ["xebec", *SHORT, "--times", "0", "--follow", "60", "--then", "scud", "take in the jib"]
    assert scud_warning.main([*road, "--words", "Order: "]) == 0
    said = capsys.readouterr().out
    assert said.splitlines()[1].startswith("warned 1 times;") and "first after 1 s" in said
    assert "'scud': taken" in said and "'take in the jib': refused: " in said
    assert scud_warning.main([*road, "--words", "no line says this"]) == 0
    said = capsys.readouterr().out
    assert "warned 0 times" in said and "'scud'" not in said


def test_berths_says_who_is_moved_and_how_far(capsys):
    """Morlaix moves the xebec and Cadiz does not, as `tests/test_laid_afloat.py` holds them."""
    assert berths.main(["xebec", "--ports", "cadiz", "morlaix"]) == 0
    said = capsys.readouterr().out
    assert re.search(r"^  morlaix: [1-9]\d* m from the mark$", said, re.M) and "cadiz:" not in said
    assert "at the mark 1, moved 1, refused 0" in said


def test_two_trees_tells_the_same_from_what_differs_and_from_what_is_not_whole(tmp_path, capsys):
    """Two trees whose games say one word otherwise: the road that prints it differs, the one that
    does not is the same, and one that fails, in both alike, is never called the same. And a tree
    with no game of its own is refused, for the installed one would answer for it."""
    for side, word in (("old", "aback"), ("new", "ahead")):
        (tmp_path / side / "freesail").mkdir(parents=True)
        (tmp_path / side / "freesail" / "__init__.py").write_text(f"WORD = {word!r}\n")
    script = tmp_path / "say.py"
    script.write_text(
        "import sys, freesail\n"
        "print('the road')\n"
        "print(freesail.WORD if sys.argv[1] == 'word' else 1 // (sys.argv[1] != 'fail'))\n"
    )
    trees = [str(tmp_path / "old"), str(tmp_path / "new"), str(script)]
    out = tmp_path / "kept"
    asked = ["--road", "word", "--road", "none", "--show", "5", "--out", str(out)]
    assert two_trees.main([*trees, *asked]) == 1
    said = capsys.readouterr().out.splitlines()
    assert said[0] == "DIFFERS: word (1 lines gone, 1 new)"
    assert said[1:] == ["  -aback", "  +ahead", "the same: none (2 lines)"]
    assert (out / "new-word.txt").read_text() == "the road\nahead\n"
    assert two_trees.main([*trees, "--road", "fail"]) == 2
    assert "NOT WHOLE: fail (old, ended in 1: ZeroDivisionError" in capsys.readouterr().out
    (tmp_path / "bare").mkdir()
    with pytest.raises(SystemExit, match="does not answer with its own game"):
        two_trees.main([str(tmp_path / "bare"), trees[1], str(script), "--road", "none"])


@pytest.mark.parametrize(
    ("why", "named"),
    [
        (
            "...; 'take in the mizen' and 'take in the mainsail' let her pay off, then 'scud'.",
            [(("take in the mizen", "take in the mainsail", "scud"), False)],
        ),
        ("'Scud' runs her before the wind once the mizen is in.", [(("scud",), True)]),
        (
            "each to be bent in its large one's place: 'shift the mainsail for the small "
            "mainsail' shifts it; 'take in the fore lateen' takes it in.",
            [(("shift the mainsail for the small mainsail",), False)]
            + [(("take in the fore lateen",), False)],
        ),
        (
            "out of her lie; 'set the foresail', 'reef the foresail' and then 'fill away' fills "
            "her, and she stands on.",
            [(("set the foresail", "reef the foresail", "fill away"), False)],
        ),
        (
            "'take in the mizen' may fill her, but is not sure to.",
            [(("take in the mizen",), False)],
        ),
        ("she has no sail set.", []),
    ],
)
def test_the_orders_a_refusal_names_are_read_as_roads(why, named):
    assert roads.orders_named(why) == named
