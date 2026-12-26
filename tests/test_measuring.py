"""The measuring scripts (`tools/measuring`): each run on a small road and what it prints read, its
figures held to the same road sailed here by hand, or to a log made up here. How the ships sail is
not judged: a script is held to building the road it says, to telling an order taken from one
refused, to printing the figure that is there, and to seeing a difference where there is one."""

from __future__ import annotations

import math
import re
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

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
from freesail.world import regimes  # noqa: E402
from freesail.world.chart import load_chart  # noqa: E402
from freesail.world.ports import load_port, port_files  # noqa: E402
from freesail.world.tide import load_tide  # noqa: E402

# a minute by the wind and the gale come on, for a road of a few seconds
SHORT = ["--settle", "60", "--knots", "35"]
IN_HAND = ["--state", "take in the mainsail", "--waits", "3", "--no-head-to-wind"]


@pytest.fixture(autouse=True)
def _at_the_root(monkeypatch):
    monkeypatch.chdir(ROOT)


def _in_the_gale(ship: str, seconds: int):
    """The short road's gale, by hand: a minute by the wind in 15 knots, then 35."""
    world = roads.by_the_wind(ship, 7, 0.0, 60)
    world.wind.follow(world.wind.base_direction, units.knots_to_ms(35.0))
    world.scenario.wind_speed_kn = 35.0
    world.run(seconds)
    return world


def _off_and_way(world) -> tuple[float, float]:
    """Degrees off the wind and knots, by this file's own arithmetic."""
    d = world.ship.dyn
    off = math.degrees(d.heading - world.wind.direction_from) % 360.0
    return min(off, 360.0 - off), d.u / 0.514444


def _printed(text: str) -> tuple[float, float]:
    m = re.search(r"([\d.]+) off, ([+-][\d.]+) kn", text)
    assert m, text
    return float(m[1]), float(m[2])


def test_midwork_gives_each_order_with_the_sail_still_coming_in(capsys):
    """The xebec under her fore and mizen, each taken in in turn: both cases sailed with the hands
    still at it, every order's answer printed under it, and her head and way after `scud` those of
    the same road sailed by hand."""
    road = ["xebec", *SHORT, *IN_HAND, "--orders", "scud", "heave to", "--follow", "30"]
    assert midwork.main(road) == 0
    said = capsys.readouterr().out
    cases = re.findall(r"^-- take in the mainsail \| 3 s into '(.+)' \|", said, re.M)
    assert cases == ["take in the foresail", "take in the mizen"]
    assert said.count("order.accepted Order: scud.") == 2
    assert said.count("Order not carried out ('heave to')") == 2
    assert "4 orders given with a sail coming in" in said
    world = _in_the_gale("xebec", 120)
    for order, seconds in (
        ("take in the mainsail", 400),
        ("take in the foresail", 3),
        ("scud", 30),
    ):
        world.submit(order)
        world.run(seconds)
    after = said[said.index("  scud:") : said.index("  heave to:")]
    assert _printed(after) == pytest.approx(_off_and_way(world), abs=0.006)


def test_a_road_whose_state_is_refused_is_not_sailed():
    """An order that builds the road and is refused stops it, in words: passed over, she would be
    measured in a state the page names and she is not in."""
    with pytest.raises(SystemExit, match="the road is not built: 'take in the main topsail'"):
        midwork.main(["xebec", *SHORT, "--state", "take in the main topsail"])


def test_another_checkouts_game_is_refused(monkeypatch, tmp_path):
    """Run from a folder whose game is not the one Python finds, a script would sail that folder's
    ships in another build's game."""
    monkeypatch.chdir(tmp_path)
    for run in (
        lambda: roads.by_the_wind("xebec", 7, 0.0, 60),
        lambda: berths.main(["xebec", "--ports", "cadiz"]),
    ):
        with pytest.raises(SystemExit, match="and not this folder's"):
            run()


def test_the_road_is_what_it_says_at_the_second_the_order_is_given():
    """The wind come on; the sail named still set, with the hands at it; then the same again with
    her brought head to wind and stopped. Her head and way are read as this file reads them."""
    p = roads.parser("")
    roads.add_work_in_hand(p)
    args = p.parse_args(["xebec", *SHORT, "--state", "", "--waits", "3"])
    met = list(roads.with_work_in_hand(args))
    plain, irons = "all plain sail", "brought head to wind, all plain sail"
    assert [state for state, *_ in met] == [plain] * 3 + [irons] * 3
    for state, order, _wait, world in met:
        coming_in = [sid for sid in roads.set_sails(world) if roads.hands_on(world, sid)]
        assert [f"take in the {roads.called(world, sid)}" for sid in coming_in] == [order]
        assert roads.wind_kn(world) == pytest.approx(35.0, abs=0.5)
        off, way = roads.off_and_way(world)
        assert (off, way) == pytest.approx(_off_and_way(world), abs=0.001)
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
    assert fore[2].endswith("| DOES NOT SERVE") and _printed(fore[2])[1] < 0.0
    for line, last in zip(fore, ("", " in turn"), strict=False):
        assert f"'take in the mizzen lateen', 'scud'{last} | " in line and line.endswith("| serves")
        assert _printed(line)[0] >= 135.0
    assert re.search(r"^3 roads named, 3 served$", said, re.M)


def test_midserve_counts_every_road_named_and_those_that_do_not_serve(capsys):
    """Five seconds after `scud` she is not before the wind, and no road serves. Under all her
    sail a refusal names `scud` too, as her main or her mizen comes in: given beside, it is counted
    there still. Each named that failed is told again at the end."""
    all_plain_sail = ["--state", "", "--waits", "3", "--no-head-to-wind", "--orders", "heave to"]
    assert (
        midserve.main(["xebec", *SHORT, *all_plain_sail, "--beside", "scud", "--follow", "5"]) == 0
    )
    roads_said, end = capsys.readouterr().out.split("4 roads named, 0 served\n")
    assert roads_said.count("| heave to, not named | 'scud' | ") == 2
    assert roads_said.count("| not named | 'scud' | ") == 1
    assert roads_said.count("| DOES NOT SERVE") == 5 and "| serves" not in roads_said
    assert end.count("  not: ") == 4


def test_midserve_prints_what_a_refusal_quoted_and_it_did_not_try(capsys, monkeypatch):
    """A verb no list has: the order is not tried, and the clause that names it is printed."""
    why = "She will not. 'wear ship' coaxes her round; 'scud' runs her before the wind instead."
    monkeypatch.setattr(roads, "refused", lambda result: why if "reject" in result.kind else "")
    road = ["xebec", *SHORT, *IN_HAND, "--orders", "heave to", "--follow", "5"]
    assert midserve.main(road) == 0
    said = capsys.readouterr().out
    assert "2 roads named" in said and "| 'wear ship' |" not in said
    assert "| 'scud' |" in said and said.count("quoted and not tried") == 1
    assert said.endswith(
        "quoted and not tried: 'wear ship' (x2), as in: 'wear ship' coaxes her round\n"
    )


def _quoted_and_not_tried(lines: str, tried: Counter) -> dict[str, int]:
    """Every order quoted by a refusal in the lines said, or by what was taken and given up, so many
    times; less those the road was told and tried."""
    quoted = Counter()
    for line in lines.splitlines():
        if " order.rejected " in line or " evolution.failed " in line:
            why = line.partition("): ")[2] or line
            quoted.update(o[0].lower() + o[1:] for o in re.findall(r"'([A-Za-z][a-z ]+)'", why))
    return dict(quoted - tried)


def _printed_not_tried(end: str) -> dict[str, int]:
    """The order first, how often, and a clause that quotes it."""
    printed = re.findall(r"^quoted and not tried: '(.+?)' \(x(\d+)\), as in: .*'\1'", end, re.M)
    assert len(printed) == end.count("quoted and not tried")
    return {order: int(n) for order, n in printed}


def test_astray_tells_a_ship_on_record_as_hove_to_from_one_that_never_is(capsys):
    """The cutter is laid to by `heave to`; the xebec is refused it, and is never on record. The
    page asks for such a control beside every ship that shows nothing. Every `reduce sail` of both
    is given with the gale come on."""
    road = [*SHORT, "--orders", "heave to", "--times", "1", "--every", "30", "--follow", "480"]
    lines, tallies = {}, {}
    for ship in ("cutter", "xebec"):
        assert astray.main([ship, *road, "--lines"]) == 0
        lines[ship], _, end = capsys.readouterr().out.partition("every line said: ")
        digest, tally, wind, *_ = end.splitlines()
        assert re.fullmatch(r"[0-9a-f]{16}", digest)
        assert wind == "`reduce sail` given in 35 to 35 knots"
        tallies[ship] = {k: int(n) for k, _, n in (t.rpartition(" ") for t in tally.split("; "))}
        assert _printed_not_tried(end) == _quoted_and_not_tried(lines[ship], Counter())
    assert " evolution.failed Could not heave to: " in lines["xebec"]
    assert tallies["cutter"]["on record"] == lines["cutter"].count(" ship.hove_to ") > 0
    assert tallies["xebec"]["on record"] == lines["xebec"].count(" ship.hove_to ") == 0
    assert tallies["cutter"]["to lie to"] == tallies["xebec"]["to lie to"] > 0


def test_astray_follows_each_order_its_refusals_name(capsys):
    """The lugger, her sails still going up, is told of a reef: it is tried, and she ends as she
    does by hand. What her copies are told, the same reef among it, is not tried: every order of
    it is printed, with as many times as the lines said quote it."""
    road = ["lugger", *SHORT, "--orders", "heave to", "--times", "1", "--every", "30"]
    assert astray.main([*road, "--follow", "60", "--lines"]) == 0
    lines, _, said = capsys.readouterr().out.partition("every line said: ")
    assert "'reef the mainsail', named 1 times:" in said
    left = _quoted_and_not_tried(lines, Counter({"reef the mainsail": 1}))
    assert _printed_not_tried(said) == left and left["scud"] > 0 and left["reef the mainsail"] > 0
    world = _in_the_gale("lugger", 60)
    assert "'reef the mainsail'" in world.submit("reduce sail").text
    world.submit("reef the mainsail")
    world.run(60)
    off, way = _off_and_way(world)
    assert _printed(said.partition("named 1 times:")[2]) == (round(off), round(way, 1))


def _warning(tick: int, ratio: float, text: str) -> SimpleNamespace:
    return SimpleNamespace(tick=tick, text=text, data={"ratio": ratio})


def test_scud_warning_sums_up_a_log_made_up():
    """Five warnings 3, 3, 4 and 90 seconds apart, the third the worst, and a wind that crosses her
    stern three times: every figure by hand, and the worst strain beside its own words."""
    ticks, ratios = (10, 13, 16, 20, 110), (1.26, 1.1, 2.27, 1.3, 0.9)
    told = [_warning(t, r, f"warning at {t}") for t, r in zip(ticks, ratios, strict=True)]
    assert scud_warning.summary(told, [0.2, 0.1, -0.1, -0.2, 0.1, 0.3, -0.1]) == [
        "warned 5 times; the wind crossed her stern 3 times",
        "one every 4 s (the median)",
        "the first: warning at 10",
        "the most strain, 2.27 of its rating: warning at 16",
    ]
    assert scud_warning.summary([], [0.1, -0.1]) == [
        "warned 0 times; the wind crossed her stern 1 times"
    ]


def test_scud_warning_sails_the_road_and_tries_its_orders_from_the_first_warning(capsys):
    """A minute and a half before the wind, counting the orders taken: `scud` alone, and none of
    those that brought her there. Two orders are tried from its second, one taken and one refused,
    each ending where the same order does by hand. With no such line none is tried."""
    road = ["xebec", *SHORT, "--times", "0", "--follow", "90", "--then", "scud", "take in the jib"]
    assert scud_warning.main([*road, "--words", "Order: "]) == 0
    said = capsys.readouterr().out.splitlines()
    assert said[0].startswith("90 s after `scud`, the wind 35 knots at that second, 35 asked for: ")
    assert said[1].startswith("warned 1 times;")
    assert "from the first, 1 s after `scud`, each for 90 s:" in said
    world = _in_the_gale("xebec", 60)
    world.submit("scud")
    world.run(1)
    again = replay.trial_copy(world)
    world.run(89)
    again.submit("scud")
    again.run(90)
    for line, sailed in ((said[0], world), (said[-2], again)):
        off, way = _off_and_way(sailed)
        assert _printed(line) == (round(off), round(way, 1)), line
    assert said[-2].startswith("  'scud': taken | warned 1 times |")
    assert (
        said[-1].startswith("  'take in the jib': refused: ") and "| warned 0 times |" in said[-1]
    )
    assert scud_warning.main([*road, "--words", "no line says this"]) == 0
    said = capsys.readouterr().out
    assert "warned 0 times" in said and "'scud'" not in said


def test_berths_says_who_is_moved_and_how_far(capsys):
    """Morlaix moves the xebec and Cadiz does not, as `tests/test_laid_afloat.py` holds them; and
    the metres are those between the two places, measured here on a plane."""
    assert berths.main(["xebec", "--ports", "cadiz", "morlaix"]) == 0
    said = capsys.readouterr().out
    m = re.search(r"^  morlaix: (\d+) m from the mark$", said, re.M)
    assert m and "cadiz:" not in said and "at the mark 1, moved 1, refused 0" in said
    chart = load_chart("atlantic-east")
    port = load_port(port_files()["morlaix"], chart)
    world = SimpleNamespace(chart=chart, tide=load_tide())
    berth, _ = regimes.laid_up_berth(world, "data/ships/xebec.yaml", port)
    mark = port.anchorage.position
    north = (berth.lat_deg - mark.lat_deg) * 60.0 * 1852.0
    east = (berth.lon_deg - mark.lon_deg) * 60.0 * 1852.0 * math.cos(math.radians(mark.lat_deg))
    assert int(m[1]) == pytest.approx(math.hypot(north, east), abs=1.5) and int(m[1]) > 10


@pytest.fixture
def two_games(tmp_path):
    """Two trees whose games say one word otherwise, and a script that prints it, or prints the
    same of both, or fails, or sleeps: the arguments that name them."""
    for side, word in (("old", "aback"), ("new", "ahead")):
        (tmp_path / side / "freesail").mkdir(parents=True)
        (tmp_path / side / "freesail" / "__init__.py").write_text(f"WORD = {word!r}\n")
    script = tmp_path / "say.py"
    script.write_text(
        "import sys, time, freesail\n"
        "print('the road', flush=True)\n"
        "time.sleep(30 * (sys.argv[1] == 'sleep'))\n"
        "print(freesail.WORD if sys.argv[1] == 'word' else 1 // (sys.argv[1] != 'fail'))\n"
    )
    return [str(tmp_path / "old"), str(tmp_path / "new"), str(script)]


def test_two_trees_tells_what_differs_from_the_same_and_leaves_both_trees_alone(
    two_games, tmp_path, capsys
):
    """The road that prints the word differs and the others are the same; two roads whose names come
    out alike are kept apart; and nothing is written but in the folder given."""

    def files():
        return sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*"))

    before = files()
    asked = ["--road", "word", "--road", "none", "--road", "'none'", "--show", "5"]
    assert two_trees.main([*two_games, *asked]) == 1
    said = capsys.readouterr().out.splitlines()
    assert said[0] == "DIFFERS: word (1 lines gone, 1 new)"
    assert said[1:4] == ["  -aback", "  +ahead", "the same: none (2 lines)"]
    assert files() == before
    out = tmp_path / "kept"
    assert two_trees.main([*two_games, *asked, "--out", str(out)]) == 1
    kept = [f"{side}-{road}.txt" for side in ("new", "old") for road in ("01-word", "02-none")]
    assert sorted(p.name for p in out.iterdir()) == sorted(
        [*kept, "new-03-none.txt", "old-03-none.txt"]
    )
    assert (out / "new-01-word.txt").read_text() == "the road\nahead\n"
    assert [f for f in files() if not f.startswith("kept")] == before


def test_two_trees_never_calls_a_road_the_same_that_was_not_sailed_whole(
    two_games, tmp_path, capsys
):
    """One that fails and one stopped by the limit, in both trees alike: NOT WHOLE, and said so in
    what is kept."""
    out = tmp_path / "kept"
    assert two_trees.main([*two_games, "--road", "fail", "--out", str(out)]) == 2
    assert "NOT WHOLE: fail (old, ended in 1: ZeroDivisionError" in capsys.readouterr().out
    assert "NOT WHOLE: ended in 1" in (out / "old-01-fail.txt").read_text()
    assert two_trees.main([*two_games, "--road", "sleep", "--limit", "1"]) == 2
    assert capsys.readouterr().out == "NOT WHOLE: sleep (old, stopped after 1 s)\n"


def test_two_trees_refuses_what_would_sail_one_game_for_both(two_games, tmp_path, capsys):
    """A tree with no game of its own, for which the installed one would answer; and a script that
    lies beside a game, which Python would find first in both. A road that cannot be read ends it
    before anything is sailed."""
    old, new, script = two_games
    (tmp_path / "bare").mkdir()
    with pytest.raises(SystemExit, match="does not answer with its own game"):
        two_trees.main([str(tmp_path / "bare"), new, script, "--road", "none"])
    (tmp_path / "file").mkdir()
    (tmp_path / "file" / "freesail.py").write_text("WORD = 'abeam'\n")
    for folder in ("new", "file"):
        beside = tmp_path / folder / "say.py"
        beside.write_text(Path(script).read_text())
        with pytest.raises(SystemExit, match="lies beside a game"):
            two_trees.main([old, new, str(beside), "--road", "word"])
    with pytest.raises(SystemExit):
        two_trees.main([new, new, script, "--road", "word"])
    assert "are one folder" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        two_trees.main([old, new, script, "--road", "none", "--road", "'none"])
    assert "a road that cannot be read: 'none" in capsys.readouterr().err


def test_a_folder_that_holds_a_checkout_is_not_a_tree(tmp_path, monkeypatch):
    """The game must be the tree's own and not one that lies somewhere under it: a folder of
    checkouts, one of them the installed, is no build."""
    game = tmp_path / "checkout" / "freesail" / "__init__.py"
    monkeypatch.setattr(two_trees, "in_tree", lambda *_: (f"{game}\n", ""))
    two_trees.its_own_game((tmp_path / "checkout").resolve())
    with pytest.raises(SystemExit, match="does not answer with its own game"):
        two_trees.its_own_game(tmp_path.resolve())


@pytest.mark.parametrize(
    ("why", "named", "left"),
    [
        (
            "...; 'take in the mizen' and 'take in the mainsail' let her pay off, then 'scud'.",
            [(("take in the mizen", "take in the mainsail", "scud"), False)],
            [],
        ),
        ("'Scud' runs her before the wind once the mizen is in.", [(("scud",), True)], []),
        (
            "'shorten sail' leaves it on her; each to be bent in its large one's place: 'shift the "
            "mainsail for the small mainsail' shifts it; 'take in the fore lateen' takes it in.",
            [(("shift the mainsail for the small mainsail",), False)]
            + [(("take in the fore lateen",), False)],
            [("shorten sail", "'shorten sail' leaves it on her")],
        ),
        (
            "out of her lie; 'set the foresail', 'reef the foresail' and then 'fill away' fills "
            "her, and she stands on.",
            [(("set the foresail", "reef the foresail", "fill away"), False)],
            [],
        ),
        (
            "'set the jib' and then 'fill away' serves her best, and 'set the staysail', once the "
            "jib is set, helps to keep her going.",
            [(("set the jib", "fill away"), False)],
            [
                (
                    "set the staysail",
                    "'set the jib' and then 'fill away' serves her best, and 'set the staysail', "
                    "once the jib is set, helps to keep her going.",
                )
            ],
        ),
        (
            "'take in the mizen' may fill her, but is not sure to.",
            [(("take in the mizen",), False)],
            [],
        ),
        (
            "She has not way enough on her to stay: 1.6 kn through the water; 'wear ship' brings "
            "her round.",
            [(("wear ship",), False)],
            [],
        ),
        (
            "with the small one in the mainsail's place 'scud' runs her before the wind.",
            [(("scud",), False)],
            [],
        ),
        ("she has no sail set.", [], []),
    ],
)
def test_the_orders_a_refusal_names_are_read_as_roads_and_the_rest_told(why, named, left):
    assert roads.orders_named(why) == named
    assert roads.not_tried(why, roads.orders_read(why)) == left


def test_what_was_not_tried_is_printed_an_order_to_a_line(capsys):
    """In the turn they were first quoted, with how often, and the first clause that quoted each."""
    left = [("scud", "one"), ("wear ship", "two"), ("scud", "three"), ("scud", "four")]
    roads.print_not_tried(left)
    assert capsys.readouterr().out.splitlines() == [
        "quoted and not tried: 'scud' (x3), as in: one",
        "quoted and not tried: 'wear ship' (x1), as in: two",
    ]
