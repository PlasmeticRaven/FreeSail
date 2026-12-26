# The two mended tests of a captain seated again, read at a8cd8e72

**PASS by a8cd8e72febbd7a9c7f2487063360b7b0e070bc8.** Python 3.11, Linux.

**(True, False, False) is what this build's seating gives, and what it should.** Tried: a captain seated again by a door of this build has the deck from that tick, and "The captain's station has the deck" is said; her rules' captain is told he is there, does not stand in and does not command. A captain seated for the FIRST time has the same three marks, which is what package 152 set out to do.

**The older case is a true likeness.** 90a3c8543, the other parent, is itself a build of between: it has the word that he was told and not package 152. I played both scenes there by its own `reseat`, and here by the act's word. The two games were the same in all I compared: the marks (True, True, True), the deck, the seating, the act as the transcript keeps it, the last lines and the digest of the log; and the port scene again after twenty-five minutes more. The save made there opens here by its checkpoint and by its replay with those marks, plays on to the same digest, and nobody trades with the purse.

**What the old tests protected is still asked:** the older state in both places, that it opens untouched and says nothing, and now the purse of both.

RAN: `test_captain_not_told`, 9 passed, one left out by my choice (the captain seated again "of old", not changed by the commit); of `test_captain_away_at_load`, the changed scene and one other, 2 passed; its other eight not finished by me. NOT CHECKED: the merge under the commit, Windows.

```python
import sys, json, pathlib, hashlib
import test_captain_not_told as T, test_captain_away_at_load as A
from freesail.agents.fake import Fake; from freesail.agents import Reply
from freesail.core import replay; from freesail.api.session import ship_factory
mode, d = sys.argv[1], pathlib.Path(sys.argv[2]); d.mkdir(parents=True, exist_ok=True)
def state(w, h):
    a = h.agent; e = [x for x in h.transcript if x.get("door") == "reseat"][-1]
    return dict(marks=T._marks(w), deck=(a.deck, a.deck_tick, a.deck_lost), seat=a.seatings, act=e, log=[(x.tick, x.kind, x.text) for x in w.log][-7:], digest=w.log.digest())
def port(how): return T._in_port(how)
def scene(orig):
    w, x, h = A._away(); h.door_act("stand_down", "to rest", "its own word"); A.movement.put_aboard(w, x.people.captain, x); A.movement.station_with_its_person(h)
    h.reseat(Fake([Reply()], loop=True), identity="another", door="runner"); h.save_fn = lambda *_: None; return w, x, h
if mode == "make":
    w, h = port("by a door"); s = state(w, h); json.dump(s, open(d/"port.txt", "w"), default=str); replay.save_to_file(w, d/"port.json"); print("BETWEEN, by its own door", s["marks"], s["deck"], s["act"], s["digest"][:12]); print("  ", s["log"][-3:])
    w.run(T.MINUTES_25); print("   25 min on: purse", T._purse(w), T._marks(w), w.log.digest()[:12])
    w, x, h = scene(0); s = state(x, h); json.dump(s, open(d/"away.txt", "w"), default=str); print("BETWEEN, home and again", s["marks"], s["deck"], s["act"], s["digest"][:12])
else:
    norm = lambda s: json.loads(json.dumps(s, default=str))
    w, h = port("before package 152"); s = norm(state(w, h)); o = json.load(open(d/"port.txt")); print("LIKENESS, port: differs in", [k for k in s if s[k] != o[k]], s["marks"]); [print("   ", k, "|", str(o[k])[-420:], "|", str(s[k])[-420:]) for k in s if s[k] != o[k]]
    w.run(T.MINUTES_25); print("   25 min on:", T._purse(w), T._marks(w), w.log.digest()[:12])
    w, x, h = A._home_and_again(); s = norm(state(x, h)); o = json.load(open(d/"away.txt")); print("LIKENESS, home: differs in", [k for k in s if s[k] != o[k]], s["marks"])
    w, h = port("by a door"); s = state(w, h); print("THIS BUILD", s["marks"], s["deck"], s["act"], s["log"][-2:]); w.run(T.MINUTES_25); print("   25 min on:", T._purse(w), T._marks(w))
    f = T.scenario_world(T.INTENT); T.seated(f, T.captain_of_the_ship(then_silent=True), patience=10**6); f.run(30); print("FIRST SEATING", T._marks(f))
    p = d/"port.json"; ck = replay.checkpoint_path(p)
    for how in ("checkpoint", "replay"):
        if how == "replay": ck.unlink()
        g, r = replay.load_report(p, ship_factory); print("THE SAVE OF BETWEEN by", r.how, T._marks(g), [x[:150] for x in r.words]); g.run(T.MINUTES_25); print("   25 min on:", T._purse(g), T._marks(g), g.log.digest()[:12])
```
