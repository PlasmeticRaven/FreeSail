# Where people are, said truly (package 151, H1), read at 7d2556ae

The delta f9293e62..7d2556ae. Python 3.11, Linux. Played by orders at the game's own door in `tender`, `captive` and `encounter`, on the trunk (4c35b8e4), on f9293e62 and on the hash. Stations were the repository's stand-in; no real model and no agent program was started.

**PASS by 1bd2fb1c, the mend: the end of this file.**

**NOT YET by 7d2556ae: one must, on standard case 1, with a small mend that I tried. The rest of the work does what it says, and a station is told truer things than on the trunk.**

## The must

**In his own ship's boat, `where is` calls the captain a visitor on a deck she has not.** OBSERVED, for the player and for a captain's station. Case 1: `go to the boat`, then:

| asked in the boat | 7d2556ae | f9293e62 |
|---|---|---|
| `the people` | "Captain Bowen: in the stern sheets, and has her." TRUE | the coxswain alone |
| `where is Captain Bowen` | "Captain Bowen, captain of the Amazon, a visitor aboard, on the deck." | "Nobody aboard answers to 'Captain Bowen'" |
| the Raven's captain's station: `where is Mr Powell` | "Mr Powell, master of the Raven, a visitor aboard, on the quarterdeck." | "Nobody aboard answers" |
| `send for Captain Bowen`, by himself | "Passed the word for Captain Bowen by the sentry; he is on the deck." | refused |
| `where is the captain` | "Mr Lawson, on the quarterdeck." (the coxswain) | the same |

The delta's own test says that nobody is "a visitor aboard" his own ship's boat, nor on a quarterdeck she has not; it asks the list and not `where is`. The builder's claim is that the list, `where is` and `send for` read one thing; in the boat they do not. The sentence is new with this hash.
MEND, TRIED on a copy: in a boat, `where_is` takes the words of `_describe_boat` ("Mr Powell, master, in the stern sheets, and has her"; "Mr Lawson, coxswain, at the yoke lines"), and `send_for` does not look for visitors there. The first four lines come right, and the two test files pass. `where is the captain` still means the coxswain, now "at the yoke lines"; whom the word should mean in a boat is the builder's to say.

## The five things asked

**1. What a station is told.** "No word is told to a model that was not" is NOT so as it is written: the people's line rides in the readings of a station's samples, so the new words reach it unasked. What I compared, against the trunk and f9293e62:
- *Our officer of the watch, a visitor aboard us:* one sentence more, "Mr Powell, master of the Raven, a visitor aboard: on the quarterdeck." True, and the officer would see him. `where is` finds him, where it answered "Nobody aboard answers".
- *Our officer of the watch, our captain gone down into the boat:* "away in the Amazon's launch", where it said "on the deck". Truer.
- *The Raven's captain, his mate aboard us:* "Mr Wood, mate: aboard the frigate", where it said he was on the Raven's own deck. Truer. But the ROOM is said too: should 1.
- *Our officer, a station, gone aboard the Raven:* he is in her list as a visitor. True.
- *A captain's station in his own boat:* the list true, `where is` not: the must.
Nothing else in the readings differed from f9293e62.

**2. Saves.** Six made on the trunk: a visitor aboard (and one where `where is` and `the people` had been asked before the save), an officer of ours aboard the Raven (the same two), an officer in the boat, the captain in his boat. All six open on the hash, by the checkpoint and by the replay, and each person asked after is said to be where he is, but for the captain in the boat, by the must. The replays of the two where the question had been asked say that they "parted from the game as it was played", since the answer's own line is new; at f9293e62 those two do not part. The builder told of the pinned line; that a player's old save says it on the replay road is the same thing met in play. The checkpoint road, the ordinary one, says nothing of it, and nothing was lost by either.

**3. Two men of one name.** Ours answers, both when he is away and when he is aboard: `where is Mr Pearce` gives ours, "aboard the Raven", while the visitor of the same name stands on our deck. The list shows both, each truly. I hold it right: the company first, as everywhere.

**4. The two unused defaults** change nothing: nothing in the game calls them, and without `keep` the hull's people go from the registry as before. With a call planted, one of the Raven's away aboard us stayed, was found and listed, and was in a save opened by its checkpoint. No test holds them. They do no harm here; I would let them wait for the hash that uses them, with its test.

**5. Plants.** Caught: visitors never listed; `send for` letting through a man aboard another ship. Not caught: should 2, and the lines for later.

## Shoulds

1. **The room in another ship.** A station (and a player) on her own deck is told where in ANOTHER ship a man of hers is, as he moves: "Mr Wood, mate: aboard the frigate, in the cabin", when our captain had sent for him below. Nobody on the Raven could see that. The ship is known; the room is not. On the trunk the same room was told, as though of the Raven. Least mend: `aboard {her}` alone; three tests pin the room.
2. **Case 8's test does not hold the half that lost a man.** With the refused boat putting back his place and not his hull, all the tests pass: `where is Mr Ward` reads as before, and he is still counted out of the ship. Least mend: ask `send for Mr Ward` there after the refusal.

## For later, a line each; they hold nothing

- A prisoner called a visitor, everybody in the boat said to have her, and the visitor's name refused in a `send for` read beforehand (`check`): planted, no test fails.
- `the people` as data (`people`, `count`) holds the company alone, where the words hold the visitors too.
- A standing condition that asks whether a person "is on deck" still counts one on another ship's quarterdeck (read, not played; as before).
- Case 5 is not touched by this: the prize master is of the prize's company, and `where is Mr Ward` from our deck answers "Nobody aboard answers", as before.

## What also held

Cases 3 and 4 there and back, by the delta's own tests, run. Our own ship taken (`captive`): the captor's list has "Captain Bowen, captain of the Amazon, a prisoner aboard: in the cabin", and our ship's has him aboard the Didon, where it had him in command.

## What ran

The two test files of the delta: 7 passed. `test_people`, `test_aboard_another`, `test_visitor_ashore`, `test_visitor_name`, `test_boat_hull`, `test_boat_names`, their slow tests with them (which the builder had not run): 121 passed. A longer run that also had `test_crews` and three more files was cut off by my time limit, with no failure to that point; those four are not claimed.

## Not checked

The page in a browser; Windows; a real model; the director's own station; a ship sunk with people of hers elsewhere.

## The probes

`PYTHONPATH` the tree and its `tests`; the first is run with `visitor`, `raven`, `boat` or `officeraway` and a file to write.

```python
import sys, json
from freesail.world import crews
from freesail.agents import tools
from freesail.agents.fake import Fake
from freesail.agents.harness import Harness, Reply
from freesail.agents.agent import captain
import test_officer as TO
from test_officer import SamplingPolicy
from freesail.ui.server import prepare_game, server_parser
def tender():
    w = prepare_game(server_parser().parse_args(["--scenario", "data/scenarios/tender.yaml"]), say=lambda _l: None); w.run(300); return w
def dump(tag, h, names):
    print("\n=====", tag, "| station world", type(h.world).__name__, getattr(h.world, "id", ""))
    for q in ["where is " + n for n in names] + ["the people", "send for " + names[0]]:
        print("S>", q, "|", str(tools.call(h.world, h.station.name, "submit_order", {"text": q}))[:900])
    for n in ("state", "readings"):
        r = tools.call(h.world, h.station.name, n, {}); r = json.dumps(r, default=str); print("T>", n, len(r), hash_(r)); FULL.append((tag, n, r))
def hash_(s):
    import hashlib; return hashlib.sha1(s.encode()).hexdigest()[:10]
FULL = []
def every(h): 
    t = "\n".join(json.dumps(x.to_dict(), default=str) for x in h.turns); print("TURNS", len(h.turns), len(t), hash_(t)); FULL.append(("turns", h.station.name, t))
mode = sys.argv[1]; w = tender(); raven = crews.ship_opened(w, "Raven")[1]; m = raven.people.captain.name
S = lambda: Fake([lambda l, t: Reply()], loop=True)
if mode == "visitor":   # an officer of the watch aboard us; a visitor comes, and goes
    h = Harness(w, TO.station(w), S()); w.submit("you have the deck"); h.start(); w.submit(f"send the boat to the Raven for {m}")
    for i in range(120):
        w.run(30)
        if raven.people.captain.hull == w.players.id: break
    w.run(900); dump("a visitor aboard us, to our officer of the watch", h, [m, "Mr Harvey"]); every(h)
if mode == "raven":   # a captain's station aboard the Raven; her mate sent across to us
    with w.as_hull(raven): st = captain(SamplingPolicy.in_lockstep(600), world=raven)
    h = Harness(raven, st, S()); h.start(); mate = next(p for p in raven.people.all if p.role == "mate").name
    print(w.submit(f"send the boat to the Raven for {mate}").text)
    for i in range(120):
        w.run(30)
        if next(p for p in raven.people.all if p.role == "mate").hull == w.players.id: break
    w.run(600); dump("the Raven's captain, his mate aboard us", h, [mate, "Mr Harvey", "Captain Bowen"])
    w.submit("go below"); w.submit(f"send for {mate}"); w.run(100); dump("the mate gone into our cabin", h, [mate]); every(h)
if mode == "boat":   # our captain in his own boat; an officer keeps the ship
    h = Harness(w, TO.station(w), S()); w.submit("you have the deck"); h.start(); fr = w.players; print(w.submit("go to the boat").text); w.run(700)
    dump("our captain in his boat, to the officer aboard", h, ["Captain Bowen", "the captain"]); print("THE PLAYER IN THE BOAT:", w.submit("the people").text, "|", w.submit("where is Mr Pearce").text, "|", w.submit("where is the captain").text, "|", w.submit("send for Mr Pearce").text); every(h)
if mode == "officeraway":   # our officer's station goes aboard the Raven
    h = Harness(w, TO.station(w), S()); h.start(); print(w.submit("send the boat to the Raven with Mr Pearce").text); w.run(120); dump("the officer in the boat", h, ["Mr Pearce", "Mr Harvey"])
    p = w.people.find("Mr Pearce")
    for i in range(160):
        w.run(30)
        if p.hull == raven.id: break
    w.run(700); dump("the officer aboard the Raven", h, ["Mr Pearce", m, "Mr Harvey"]); every(h)
json.dump(FULL, open(sys.argv[2], "w"))
```

```python
exec(open(__file__.replace("pp3","pp2")).read().split("mode = sys.argv[1]")[0])
w = tender(); raven = crews.ship_opened(w, "Raven")[1]
print("### the player, case 1: down into our own boat"); w.submit("go to the boat"); w.run(5)
for q in ("the people","where is Captain Bowen","where is the captain","where is Mr Lawson","where is the coxswain","send for Mr Lawson","send for Captain Bowen","who has the deck", "where is the first lieutenant","where am I"): print("Q>", q, "|", w.submit(q).text[:400])
print("back:", w.submit("come aboard").text); w.run(60); print(w.submit("where is the captain").text)
print("### a captain's station of the Raven in her own boat")
with w.as_hull(raven): st = captain(SamplingPolicy.in_lockstep(600), world=raven)
h = Harness(raven, st, Fake([lambda l, t: Reply()], loop=True)); h.start(); o = lambda q: print("S>", q, "|", str(tools.call(h.world, h.station.name, "submit_order", {"text": q}))[:500])
o("go to the boat"); w.run(5); print(type(h.world).__name__, getattr(h.world,"id",""))
for q in ("the people","where is Mr Powell","where is the captain","where am I"): o(q)
r = tools.call(h.world, h.station.name, "readings", {}); print("readings people:", r.get("people") if isinstance(r, dict) else str(r)[:300])
```

```python
import sys, os, pathlib, json
from freesail.ui.server import prepare_game, server_parser
from freesail.core import replay; from freesail.api.session import ship_factory; from freesail.world import crews
mode, d = sys.argv[1], pathlib.Path(sys.argv[2])
Q = ["where is Mr Pearce", "where is Mr Wood", "where is Mr Powell", "where is Captain Bowen", "the people"]
if mode == "make":
    d.mkdir(parents=True, exist_ok=True)
    for case in ("visitor", "visitor-asked", "officer-aboard", "officer-asked", "officer-in-boat", "captain-in-boat"):
        w = prepare_game(server_parser().parse_args(["--scenario", "data/scenarios/tender.yaml"]), say=lambda _l: None); w.run(300)
        if case.startswith("visitor"): w.world_order('ship "Raven": order send the boat to the frigate with Mr Wood') if 0 else None; w.submit("send the boat to the Raven with Mr Pearce" if 0 else "send the boat to the Raven for Mr Wood"); n = "raven"
        elif case.startswith("officer"): w.submit("send the boat to the Raven with Mr Pearce")
        else: w.submit("go to the boat")
        w.run(120 if case == "officer-in-boat" else 1500 if case != "captain-in-boat" else 100)
        if case.endswith("asked"):
            for q in Q: w.submit(q)
            w.run(30)
        p = d / (case + ".json"); replay.save_to_file(w, p); print("MADE", case, w.clock.tick, {x.name: x.hull for x in w.registry.persons() if x.hull != x.home})
else:
    for p in sorted(d.glob("*.json")):
        if "checkpoint" in p.name: continue
        ck = replay.checkpoint_path(p)
        for road in ("as opened", "checkpoint taken away"):
            hid = ck.with_suffix(".hid")
            if road != "as opened" and ck.exists(): ck.rename(hid)
            try:
                w, r = replay.load_report(p, ship_factory); print("##", p.stem, "|", road, "| how", r.how, "|", {k: str(v)[:260] for k, v in vars(r).items() if v and k != "how"} if hasattr(r, "__dict__") else str(r)[:400])
                for q in Q: print("   ", q, "|", w.submit(q).text[-330:] if q == "the people" else w.submit(q).text[:200])
                w.run(300)
            except Exception as e: print("##", p.stem, road, "EXC", type(e).__name__, str(e)[:600])
            if hid.exists(): hid.rename(ck)
```

```python
exec(open(__file__.replace("pp6","pp2")).read().split("mode = sys.argv[1]")[0])
import pathlib
from freesail.core import replay; from freesail.api.session import ship_factory
print("### two men of one name"); 
for case in ("a visitor of our own absent man's name", "a visitor of our man's name, ours aboard"):
    w = tender(); raven = crews.ship_opened(w, "Raven")[1]; wood = next(p for p in raven.people.all if p.role == "mate"); wood.name = "Mr Pearce"
    if "absent" in case: w.submit("send the boat to the Raven with Mr Pearce"); w.run(1500); print("  ours:", w.people.find("Mr Pearce").hull)
    w.submit("send the boat to the Raven for Mr Pearce") if "absent" not in case else None
    ours = w.people.find("Mr Pearce"); wood.hull = w.players.id; wood.where = "deck"
    print(case, "\n  where is:", w.submit("where is Mr Pearce").text, "\n  send for:", w.submit("send for Mr Pearce").text, "\n  the people:", [x for x in w.people.describe() if "Pearce" in x], "\n  full:", w.submit("where is the mate").text)
print("### keep"); w = tender(); raven = crews.ship_opened(w, "Raven")[1]; r = w.registry; mate = next(p for p in raven.people.all if p.role == "mate"); w.submit("send the boat to the Raven for " + mate.name); w.run(1500); print("mate in", mate.hull)
if "keep" in raven.people.discharge.__code__.co_varnames:
    import copy
    raven.people.discharge(keep=[mate]); print("kept:", [p.name for p in r.persons() if p.home == raven.id], "hull listed", raven.id in r.hulls, "company", raven.id in r.companies, "| where is:", w.submit("where is " + mate.name).text, "|", [x for x in w.people.describe() if mate.name in x])
    p = pathlib.Path(sys.argv[2]); 
    try: replay.save_to_file(w, p); w2, rep = replay.load_report(p, ship_factory); print("saved, opened by", rep.how, "kept:", [q.name for q in w2.registry.persons() if q.home == raven.id])
    except Exception as e: print("EXC", repr(e)[:300])
    w = tender(); raven = crews.ship_opened(w, "Raven")[1]; raven.people.discharge(); print("no keep:", [p.name for p in w.registry.persons() if p.home == raven.id], raven.id in w.registry.by_home)
```

The mend as tried:

```python
p='freesail/world/people.py'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('''    def where_is(self, words: str) -> dict[str, Any] | None:
        p = self.find(words)
''','''    def where_is(self, words: str) -> dict[str, Any] | None:
        p = self.find(words)
        boat = self._a_boat()
        if boat is not None:
            p = p or self.find_aboard(words)
            line = self._boat_line(boat, p) if p is not None else ""
            if not line:
                return None
            who, _, state = line.removesuffix(".").rpartition(": ")
            return p.to_dict() | {"place": p.where, "words": f"{who}, {state}", "state": state, "outline": ""}
''')
r('''    def _describe_boat(self, boat: Any) -> list[str]:''','''    def _boat_line(self, boat: Any, p: Person) -> str:
        return next((x for x in self._describe_boat(boat) if x.startswith(p.name)), "")

    def _describe_boat(self, boat: Any) -> list[str]:''')
r('''            p = self.find_aboard(words)  # a visitor aboard her is hers to send for
''','''            p = None if self._a_boat() is not None else self.find_aboard(words)
''')
open(p,'w').write(s)
```

---

# The mend, 7d2556ae..1bd2fb1c

**PASS by 1bd2fb1c.** No must. The two shoulds of the reading above stand, as shoulds.

- **The must is mended.** In the boat, for the player and for a captain's station: `where is Captain Bowen` "in the stern sheets, and has her"; the coxswain "at the yoke lines"; `send for` refused, "Nobody is sent for in a boat". The list and `where is` agree for each man asked after, and the ship's own list has the captain "away in the Amazon's launch".
- **Out of hail.** The Raven's captain, a station, to his mate aboard us: "Mr Wood is aboard the frigate, and you are on the quarterdeck: he is out of hail", where it was "Mr Wood is on the deck". Said without the room, as I would have the list say it.
- **The second man of a post, and the boat's own ship named:** by the new tests, run and planted.
- **Should 1 stands:** the Raven's captain's station is still told "Mr Wood, mate: aboard the frigate, in the cabin".
- **Should 2 stands:** the refused boat's mend with the man's hull not put back still passes all the tests. The game itself is right there: after the refusal `send for Mr Ward` brings him to the cabin.
- **Plants.** Caught, each by its own test: `where is` not of the boat; `send for` let through in a boat; the man aboard another ship on "our" quarterdeck; the second man of a post lost; the boat's man told the wrong ship. Not caught: should 2.
- Not held against it, as ruled: `where is the captain` in a boat answers for the coxswain.

**What ran:** the two files of the standard cases and people, and `test_boat_command`, slow tests with them: 25 passed. **Not checked:** the merge of the trunk under it, the page in a browser, Windows, a real model.
