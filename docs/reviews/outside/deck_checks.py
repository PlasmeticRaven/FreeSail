"""Outside review 12, controlled observations on 587809b65.

Run from a clean game root with the test dependencies. No service credentials,
real players or external models. Capture the replies without altering simulation
state. The Windows page probe needs an installed browser. The prize run is long.
Use --help for the individual probes. Review the output before sharing.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0, str(Path.cwd() / "tests"))
sys.path.insert(0, str(Path.cwd()))

from tests.test_hails import CREWED, hove_to_world

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import knowledge, things
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.signals import player_locker
from tests.test_door_follows import WEIGHTS, _desk, _order


def scene():
    w = hove_to_world()
    for text in [CREWED, 'ship "Nancy": order heave to for a watch']:
        event = w.world_order(text)
        assert event.data["result"] == "done", event.text
    w.run(125)
    return w


def write(w, name, body):
    e = w.submit(f'write a letter to {name}: "{body}"')
    assert e.kind == "free.line", e.text


def cabin(w, names):
    for name in names:
        write(w, name, "Marigold at midnight beyond the two towers")
        placed = w.submit(f"put the letter to {name} on the table")
        assert placed.data["moved"], placed.text
    w.submit("go on deck")


def wait(w, test, limit=1800):
    for _ in range(limit // 5):
        if test():
            return
        w.run(5)
    raise RuntimeError(f"still waiting at {w.clock.tick}")


class Door:
    def __init__(self, w, tmp, name="Nancy"):
        self.name = name
        self.w = w
        self.d = _desk(tmp, w)
        self.a = self.d.station("captain", dict(model_name=WEIGHTS, door="api", ship=self.name))
        self.h = self.d._seat("captain", self.a["key"], self.name).harness

    def notice(self):
        return self.d.turns("captain", 0, 0, key=self.a["key"], ship=self.name)

    def ask(self, text):
        wait(self.w, lambda: self.h.open_sample is not None)
        r = _order(self.d, self.name, self.a, text)
        return r["turns"][-1]["content"]["tool_results"][0]["result"]


def sight(w):
    n = w.vessels.find("Nancy").crew
    man = n.people.captain
    item = next(x for x in things.things_of(w) if "Finch" in x.name)
    return (w.clock.tick, man.hull, man.where, item.place, item.keeper, item.keeper_home)


def reloads(w, d, tmp):
    """One save, identical cut for every reconstruction. Control remains live."""
    p = tmp / "visit.json"
    replay.save_to_file(w, p)
    data = json.loads(p.read_text(encoding="utf8"))
    yield "control", w, d
    for road in ["checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS]:
        if road == "checkpoint":
            g, r = replay.load_report(p, ship_factory)
            assert r.how == "checkpoint", r.how
        else:
            g = replay.replay(data, ship_factory, road=road)
        yield road, g, Door(g, tmp / road, d.name)


def inward(tmp, mode):
    w = scene()
    cabin(w, ["Oriole", "Lark"])
    b = Door(w, tmp / "desk")
    w.run(5)
    print("initial", any(x in str(b.notice()) for x in ("Oriole", "Marigold")))
    print("remote", b.ask("read the letter"))
    print("unique", b.ask("read the letter to Oriole"))
    print("hail", b.ask("hail the frigate: A visit"))
    print(b.ask("send the boat to the frigate with the captain"))
    wait(w, lambda: b.h.visiting)
    w.run(20)
    print("visit", b.ask("read the letter"))
    print("specific", b.ask("read the letter to Oriole"))
    print("spoke", b.ask("say to the captain Good day"))
    write(w, "Finch", "A parcel of oats")
    w.submit("go on deck")
    w.run((-w.clock.tick) % 60 + mode)
    print(w.submit("give the letter to Finch to Mr Bradley").text, sight(w))
    for road, g, d in reloads(w, b, tmp):
        print(mode, road, "before", sight(g), d.h.visiting)
        print("take", d.ask("take the letter to Finch"), sight(g))
        print("read", d.ask("read the letter to Finch")[:130])
        print("return", d.ask("come aboard")[:130])
        wait(g, lambda door=d: not door.h.visiting)
        print("home", sight(g), d.ask("where am i")[:105])


def outward(tmp, delta):
    w = scene()
    d = Door(w, tmp / "host")
    print(w.submit('write a letter to Finch: "A parcel of oats"').text)
    print(w.submit("go on deck").text)
    print("unseen", d.ask("read the letter"))
    n = w.vessels.find("Nancy").crew
    print(w.submit("go to the launch").text)
    w.run(125)
    print(w.submit("come alongside the Nancy").text)
    wait(w, lambda: str(knowledge.players_person(w).hull) == str(n.id))
    print(w.submit("where am i").text)
    print(w.submit("say to the captain Good morning").text)
    print(d.ask("say to Captain Bowen Welcome"))
    w.run((-w.clock.tick) % 60 + delta)
    print("offer", w.clock.tick, w.submit("give the letter to Finch to Mr Bradley").text)
    print("actual", w.clock.tick)
    for road, g, host in reloads(w, d, tmp):
        print(road, g.clock.tick, g.submit("where am i").text)
        print("ready", host.h.open_sample is not None)
        print("take", host.ask("take the letter to Finch"), g.clock.tick)
        print("read", host.ask("read the letter to Finch"))
        for o in ("say to the captain I take my leave", "go to the boat", "come alongside"):
            e = g.submit(o)
            print(road, e.text[:130])
        wait(
            g, lambda game=g: str(knowledge.players_person(game).hull) == str(game.players.id), 3600
        )
        print(
            "back",
            g.clock.tick,
            g.submit("where am i").text,
            [(t.keeper, t.keeper_home) for t in things.things_of(g)],
        )


def privacy(tmp, n):
    from tests.test_kept_seat import Game, _door

    w = scene()
    cabin(w, ["Oriole", "Lark"][:n])
    v = w.vessels.find("Nancy").crew
    g = Game(tmp, world=w)
    b = _door(g, "captain", "Nancy")
    w.run(5)

    def ask(o):
        text = b.serve("submit_order", {"text": o})
        i = max(text.find("Marigold"), text.find("Oriole"))
        print(
            n,
            o,
            "name",
            "Oriole" in text,
            "body",
            "Marigold" in text,
            text[max(i - 25, 0) : max(100, i + 54)].replace("\n", " "),
        )

    try:
        print(
            "first",
            [
                (s, [k for k in ("Oriole", "Marigold") if k in b.serve(s, {})])
                for s in ("state", "readings")
            ],
        )
        ask("read the letter")
        ask("the people")
        if n == 2:
            ask("send the boat to the frigate with the captain")
            wait(w, lambda: v.people.captain.hull == w.own.id)
            print("where", v.people.captain.where)
            ask("read the letter")
            ask("read the letter to Oriole")
            ask("read the letter to Finch")
    finally:
        b.close()


def flag(tmp):
    w = scene()
    d = Door(w, tmp)
    w.run(10)
    print("start", player_locker(w).colours.state)
    for o in [
        "hoist a white flag",
        "show a flag of truce",
        "hoist the flag of truce",
        "make the signal: flag of truce",
    ]:
        e = w.submit(o)
        print(o, e.kind, e.text[:120])
    print("after orders", player_locker(w).colours.state)
    e = w.world_order('say as the carpenter: "The white flag is flying at the fore."')
    print(e.text[:158])
    w.run(120)
    print(
        "after speech",
        player_locker(w).colours.state,
        "words in station",
        "white flag" in str(d.notice()["turns"]).lower(),
    )
    print(d.ask("the glass on the frigate")[:300])
    print(w.submit("hail the brig: We desire to speak").text)
    w.run(65)
    print(
        "hail events",
        [(e.tick, e.kind) for e in w.vessels.find("Nancy").crew.log if e.kind.startswith("hail.")],
    )
    print("hail in station", "We desire to speak" in str(d.notice()["turns"]))


def signal(w):
    ship = w.vessels.find("Raven").crew
    return [(e.tick, e.kind) for e in ship.log if e.kind.startswith("signal.")]


def watch(tmp, direct_order):
    from tests.test_standard_cases_people import tender

    w = tender()
    b = Door(w, tmp / "initial", "Raven")
    w.run(10)
    print(w.submit("hail the Raven: Good morning").text)
    print(b.ask("hail the frigate: Good morning"))
    x = b.d.reply(
        "captain",
        {
            "key": b.a["key"],
            "ship": "Raven",
            "calls": [{"name": "stand_by", "args": {"until": "a signal made"}}],
        },
    )
    print("waiting", b.h.open_sample is None, str(x["turns"][-1])[:160])
    print(w.submit("make the signal: proceed to Plymouth").text)
    wait(w, lambda: any(k == "signal.read" for _, k in signal(w)))
    print("before", w.clock.tick, signal(w), b.h.open_sample is not None)
    w.run(2)
    for road, g, d in reloads(w, b, tmp):
        print(
            road,
            signal(g),
            "ready",
            d.h.open_sample is not None,
            "floor",
            d.notice()["floor"],
            "read event",
            "signal.read" in str(d.notice()["turns"]),
            "plymouth" in str(d.notice()["turns"]).lower(),
        )
        direct = False
        if not d.h.open_sample and direct_order:
            r = d.d.reply(
                "captain",
                {
                    "key": d.a["key"],
                    "ship": "Raven",
                    "calls": [{"name": "submit_order", "args": {"text": "answer the signal"}}],
                },
            )
            print("immediate", r.get("out_of_turn"), str(r.get("words"))[:120])
            direct = True
        for o in ("answer the signal", "weigh", "shape a course for Plymouth via the Start"):
            if direct and o == "answer the signal":
                continue
            wait(g, lambda door=d: door.h.open_sample is not None, 4000)
            result = d.ask(o)
            print(road, g.clock.tick, result[:80])
        g.run(450)
        print(
            road,
            g.clock.tick,
            signal(g),
            [e.tick for e in g.log if e.kind == "signal.answered"],
            g.vessels.find("Raven").plan[-1:],
        )


def start(s):
    sf = load_scenario(f"data/scenarios/{s}.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(300)
    return w


def say(w, o):
    e = w.submit(o)
    print(w.clock.tick, o, e.kind, e.text[:190])


def exchange(tmp):
    w = start("tender")
    d = Door(w, tmp, "Raven")
    h = w.vessels.find("Raven").crew
    master = h.people.captain
    print("visitor", master.name, master.hull)
    say(w, "send the boat to the Raven with Mr Pearce")
    print("hers", d.ask("send the boat to the Amazon with the captain"))
    print("at once", w.dealings.boat.away, h.dealings.boat.away)
    for i in range(10):
        w.run(180)
        if i % 3 == 0:
            print(w.clock.tick, w.submit("where is Mr Pearce").text[:97], master.hull, master.where)
        if not w.dealings.boat.away and not h.dealings.boat.away:
            break
    say(w, "where is " + master.name)
    print("station", d.ask("where am i"))
    print("both away?", d.h.visiting, h.dealings.boat.away, w.dealings.boat.away)
    print(d.ask("say to the captain Good morning"))
    say(w, "say to " + master.name + " Welcome")
    if d.h.visiting:
        print("return", d.ask("come aboard"))
        w.run(2100)
    say(w, "send the boat to the Raven for Mr Pearce")
    w.run(3000)
    say(w, "where is Mr Pearce")
    print("home", master.hull, master.where, d.ask("where am i"))
    print("boats", w.dealings.boat.away, h.dealings.boat.away)


def prize():
    w = start("prize-home")
    v = w.vessels.find("Deux Frères")
    h = v.crew
    print("master crew prisoners", [(k, v.prize[k]) for k in ("master", "crew", "prisoners")])
    for hull in (w, h):
        for o in ("the prisoners", "the prizes", "where is " + v.prize["master"]):
            say(hull, o)
    say(w, "transfer Mr Pearce from the Amazon to the Deux Frères")
    say(w, "send the prize to Falmouth")


def arrival():
    """An independent eight hours with no extra orders, including on the prize."""
    w = start("prize-home")
    w.run(8 * 3600 - w.clock.tick)
    prize_ship = w.vessels.find("Deux Frères")
    print("court due", prize_ship.prize.get("court_due"))
    for label, hull in (("captor", w), ("prize", prize_ship.crew)):
        if hull is None:
            print(label, "far")
            continue
        for e in hull.log:
            if e.tick < 22560:
                continue
            if any(word in e.text.lower() for word in ("deux", "court", "prize", "brought in")):
                print(label, e.tick, e.kind, e.text[:110])
    say(w, "the prizes")
    say(w, "the prize account")


def launch():
    w = start("tender")
    for o, dt in [
        ("go to the launch", 10),
        ("out oars", 10),
        ("give way", 45),
        ("steer north", 50),
        ("boat your oars", 10),
        ("step the mast", 10),
        ("set the lug", 90),
        ("take in the lug", 60),
        ("unstep the mast", 10),
        ("come alongside", 900),
        ("where am i", 0),
    ]:
        say(w, o)
        w.run(dt)


def message(tmp):
    w = start("tender")
    d = Door(w, tmp, "Raven")
    st = "officer of the watch"
    a = d.d.station(st, dict(model_name=WEIGHTS, door="api"))
    seat = d.d._seat(st, a["key"], "").harness

    def ask(text):
        wait(w, lambda: seat.open_sample is not None, 3600)
        r = d.d.reply(
            st, {"key": a["key"], "calls": [{"name": "submit_order", "args": {"text": text}}]}
        )
        print(text, r["turns"][-1]["content"]["tool_results"][0]["result"][:175])

    ask("where am i")
    print(seat.station.person)
    say(w, "say to the officer Ask when she sails and bring me the answer")
    say(w, "send the boat to the Raven with Mr Pearce")
    wait(w, lambda: seat.visiting)
    ask("where am i")
    ask("say to the captain When do you sail")
    print(d.ask("say to Mr Pearce At noon"))
    w.run(15)
    print(
        "earshot",
        [
            (name, "At noon" in str(thing.turns))
            for name, thing in [("visitor", seat), ("host", d.h)]
        ],
        "home log",
        any("At noon" in e.text for e in w.log),
    )
    w.run(1200)
    ask("come aboard")
    wait(w, lambda: not seat.visiting, 3600)
    ask("where am i")
    ask("say to the captain She sails at noon")
    print("home log", any("She sails at noon" in e.text for e in w.log))
    say(w, "where is Mr Pearce")


def shore(tmp):
    w = start("tender")
    d = _desk(tmp, w)
    st = "officer of the watch"
    a = d.station(st, dict(model_name=WEIGHTS, door="api"))

    def say_officer(text):
        r = d.reply(
            st, {"key": a["key"], "calls": [{"name": "submit_order", "args": {"text": text}}]}
        )
        print(w.clock.tick, text, r["turns"][-1]["content"]["tool_results"][0]["result"])

    say_officer("where am i")
    say_officer("go ashore")
    man = w.people.find("Mr Pearce")
    wait(w, lambda: man.where == "shore" and not w.dealings.boat.away, 7200)
    say(w, "where is Mr Pearce")
    say_officer("where am i")
    say(w, "send for Mr Pearce")
    say(w, "send the boat ashore for Mr Pearce")
    print("errand", w.dealings.boat.errand)
    if not w.dealings.boat.away:
        say_officer("come aboard")
    wait(w, lambda: not w.dealings.boat.away, 7200)
    say(w, "where is Mr Pearce")
    print(
        "result",
        [
            (e.tick, e.kind)
            for e in w.log
            if e.kind in ("market.prices", "boat.ashore", "boat.alongside", "person.ashore")
        ],
    )
    if man.where == "shore":
        say_officer("come aboard")
        wait(w, lambda: not w.dealings.boat.away, 7200)
    say_officer("where am i")
    print("home", man.hull, man.where)


def status(w):
    return (
        w.clock.tick,
        w.ground.aground,
        bool(w.ship.extra.get("tow")),
        [
            (e.tick, e.kind)
            for e in w.log
            if e.kind in ("ship.afloat", "ship.aground", "boat.no_farther")
        ],
    )


def tide():
    from tests.test_ground import _lying_on

    for hour in (8, 20, 14):
        w = _lying_on(50.15084, 5.01516, hour, 90.0, 3.0)
        print(hour, w.tide_state.rising)
        for order in ("tow her with the launch", "tow her with the barge"):
            e = w.submit(order)
            print(e.kind, e.text[:200])
        w.run(300)
        print(status(w))
        if not w.ship.extra.get("tow"):
            print("after 5m", w.submit("tow her with the barge").text[:200])
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "save.json"
            replay.save_to_file(w, p)
            c, r = replay.load_report(p, ship_factory)
            print(r.how, status(c))
            for world in [w, c]:
                world.run(5400 if hour == 14 else 60)
                print(status(world))
            print("matches", status(w) == status(c), w.position == c.position)


def settle():
    s = load_scenario("data/scenarios/prize-home.yaml")
    w = make_scenario_world(s, seed=7)
    begin(w, s)
    t = monotonic()

    def lines(h):
        return [
            (e.tick, e.kind, e.text[:120])
            for e in h.log
            if e.kind.startswith(("prize.", "squadron.parted"))
        ]

    for i in range(1, 193):
        w.run(3600)
        if i in (1, 10, 18, 24) or i % 24 == 0:
            b = w.vessels.find("Deux Frères")
            print(
                "hour",
                i,
                "tick",
                w.clock.tick,
                "elapsed",
                round(monotonic() - t),
                "purse",
                w.purse.pounds,
                "prize",
                (b.prize or {}).get("court", {}).get("sentence"),
            )
            print("ours", lines(w)[-3:], "hers", lines(b.crew)[-2:] if b.crew else "far")
        if w.clock.tick != 3600 * i:
            break
    print(w.readings.words("prize_money")[:250])


def jobs(old):
    new = Path.cwd()
    with TemporaryDirectory() as tmp:
        for i, (source, dest) in enumerate([(old, new), (new, old)]):
            run = Path(tmp) / str(i)
            run.mkdir()
            for action, root in (("write", source), ("read", dest)):
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        "-u",
                        str(Path(__file__).resolve()),
                        "_child",
                        action,
                        str(run),
                    ],
                    check=True,
                    cwd=root,
                    env=dict(os.environ, PYTHONPATH=str(root)),
                )


def perform(action, tmp):
    print(
        action,
        subprocess.check_output(["git", "rev-parse", "--short=9", "HEAD"], text=True).strip(),
    )
    for seated in [False, True]:
        p = tmp / ("station.json" if seated else "plain.json")
        if action == "write":
            w = scene()
            if seated:
                b = Door(w, tmp / "make")
                print(b.ask("hail the frigate: Good morning"))
            w.run(61)
            replay.save_to_file(w, p)
            print("tick", w.clock.tick)
        else:
            for side in [True, False]:
                if not side:
                    replay.checkpoint_path(p).rename(p.with_suffix(".held"))
                try:
                    w, r = replay.load_report(p, ship_factory)
                    msg = " ".join(r.words).replace(str(tmp), "<temp>")
                    print(
                        seated,
                        side,
                        r.how,
                        r.road,
                        r.same_build,
                        w.clock.tick,
                        "station" if r.transcripts else "plain",
                        (r.checkpoint or "-")[:110],
                        "other build" in msg,
                    )
                    w.run(10)
                    print(w.submit("where am i").text)
                    if seated:
                        d = Door(w, tmp / "read")
                        print(
                            "ready on attach",
                            d.h.open_sample is not None,
                            d.ask("where am i")[:120],
                            w.clock.tick,
                        )
                except Exception as e:
                    print(seated, side, type(e).__name__, str(e).replace(str(tmp), "<temp>")[:190])


def page(tmp):
    from tests.test_harbour import browser_page

    fixture = browser_page.__wrapped__(tmp)
    pg, live, port, errors = next(fixture)
    pg.set_default_timeout(60000)
    try:
        pg.goto(live.url + "/harbour")
        ready = "window.freesailHarbour && window.freesailHarbour.ready"
        pg.wait_for_function(ready)
        print(pg.inner_text("#btn-b-first"))
        pg.click("#btn-b-first")
        pg.wait_for_url(live.url + "/")
        pg.wait_for_function("document.getElementById('status').textContent === 'connected'")

        def type_order(text):
            page = pg.locator("#command")
            before = pg.inner_text("#log-list")
            at = port.driver.world.clock.tick
            page.fill(text)
            page.press("Enter")
            if text.startswith("tick "):
                target = at + int(text.split()[1])
                pg.wait_for_function(
                    "n=>document.querySelector('#i-tick').innerText===('tick '+n)",
                    arg=target,
                    timeout=150000,
                )
            else:
                pg.wait_for_function(
                    "s=>document.querySelector('#log-list').innerText!==s", arg=before
                )
            if text.startswith("save "):
                pg.wait_for_function(
                    "document.querySelector('#log-list').innerText.includes('Saved to')"
                )
            if text == "help":
                pg.wait_for_function(
                    "document.querySelector('#log-list').innerText.includes('help is the library')"
                )
            if text.startswith("save "):
                return "saved" if "Saved to" in pg.inner_text("#log-list") else "check save"
            return pg.inner_text("#log-list").splitlines()[-1]

        for o in ["help", "helpp", "where am i"]:
            print(o, type_order(o)[:150])
        chapter = Path("docs/primer/07-a-first-passage.md").read_text(encoding="utf8")
        for block in re.findall(r"```orders frigate[^\n]*\n(.*?)```", chapter, re.S)[:5]:
            for o in map(str.strip, block.splitlines()):
                if o and o != "state" and not o.startswith("#"):
                    print(o, type_order(o)[:88])
        print(
            "outcomes",
            [
                e.kind
                for e in port.driver.world.log
                if "tack" in e.kind or "wear" in e.kind or e.kind == "order.rejected"
            ],
        )
        print("tick", port.driver.world.clock.tick, "errors", len(errors))
        pg.goto(live.url + "/harbour")
        pg.wait_for_function(ready)
        pg.click("nav.tabs button[data-tab=begin]")
        pg.click("#btn-b-first")
        pg.wait_for_selector("#btn-b-sure:not([hidden])")
        print("unsaved", pg.inner_text("#b-words")[:160], "tick", port.driver.world.clock.tick)
    finally:
        fixture.close()


def main():
    runs = {
        "privacy": privacy,
        "inward": inward,
        "outward": outward,
        "flag": flag,
        "signal": watch,
        "signal-now": watch,
        "exchange": exchange,
        "shore": shore,
        "message": message,
        "launch": launch,
        "prize": prize,
        "arrival": arrival,
        "tide": tide,
        "builds": jobs,
        "page": page,
        "settle": settle,
    }
    if len(sys.argv) == 4 and sys.argv[1] == "_child":
        perform(sys.argv[2], Path(sys.argv[3]))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", choices=runs)
    parser.add_argument("older", type=Path, nargs="?", help="older checkout for builds only")
    args = parser.parse_args()
    selected = runs[args.probe]
    if selected is jobs:
        if not args.older:
            parser.error("builds needs the path to the older checkout")
        jobs(args.older.resolve())
        return
    if selected in [launch, prize, tide, settle, arrival]:
        selected()
        return
    options = {
        privacy: [(1,), (2,)],
        inward: [(0,), (17,)],
        outward: [(0,), (17,)],
        watch: [(args.probe == "signal-now",)],
    }
    for parameters in options.get(selected, [()]):
        with TemporaryDirectory() as tmp:
            selected(Path(tmp), *parameters)


if __name__ == "__main__":
    main()
