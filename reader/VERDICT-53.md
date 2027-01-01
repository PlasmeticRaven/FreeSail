# Package 148's two, read at 24bef9ab and bcb5446c

Python 3.11, Linux; stand-ins only.

## 24bef9ab, the first door's seats from its card: PASS

- **The switch is asked wherever a session starts.** Until now only a variable read at the server's start could turn these seats on; a tick can turn in the middle of things, so I tried the two roads that matter. Ordered with it on and turned off before the start: no session, the program not asked its sign-in. Turned off between the readiness and the start: no session. A seat held by the scenario's own order, never on: no session, the sign-in not asked. The director is told why each time.
- **The refusal is true** in both its halves: the tick is read at once, the variable at the start.
- **The two changed tests of `test_outside_door`, old beside new:** the refusal is compared with the constant, and still asked to begin with the old words and to name no maker; the kept settings have one key more, off. Nothing is given up.
- Plants, six of six caught: the tick not read; any value counting as on; the variable no longer turning it on; the director not told; told at every keeping; on by default.

## bcb5446c, faults 547 and 548, and the grace: PASS

- **547, by my own road:** four doors by hand, one after another, on a seat of 8 samples. At 465097482: "2 of 8" four times, four admissions: the budget never spent. Here: 2, 4, 6, 8 of 8, one admission. Given up and given AGAIN it is a new seat and begins whole, as it should. The save replays by both roads to the same log and seat.
- **A save made by the older build,** with its two admissions: read here it stands as it was played ("2 of 10", the same digest), and its door come back is counted on from there.
- **548 is my branch as I tried it,** to the letter, with its own test. 
- **Plants,** six of six caught: a taking again admitting anew; the brief saying "from now"; a first taking not admitted; the branch out; the grace given though another waits; no grace for anybody.

**An edge, for the lead's knowledge, of what the grace was also good for.** A model admitted, then unseated and its seat given again in one turn of the director's: its program had 20 seconds to say a last thing, and a leaving for good said in them is heard ("your leaving is now kept as your own withdrawal"). Now the program is ended in 0.1 seconds, so it cannot say it. The next session of that model is free to. I do not hold it.

## NOT OF THESE: the trunk is red since midnight

`tests/test_agent_api.py::test_a_no_on_record_is_refused_in_words_and_a_no_during_consent_stops_it` asks that the refusal hold "2026", and the record it reads is dated TODAY. It passes no more since 00:00 UTC of 1 January 2027, on bcb5446c and on 465097482 alike, twice each. A test alone; nothing of the game.

## What ran

On bcb5446c: `test_director_door`, `test_seat_taken_again`, `test_outside_door`, `test_claude_door`, `test_agent_api`, slow tests with them: 287 passed, and the one above failed. Not checked: Windows; the card in a browser; the real program.

```python
import sys, time, os, json; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pytest
from test_claude_door import first_report, no_real_program, started  # noqa
from test_director_door import directed_harbour, ASKED, Ended  # noqa
from test_outside_door import seated, MODEL  # noqa
from test_mcp_server import GameClient
from test_agent_api import WEIGHTS, Game, _door, _granted, _reply
from freesail import settings as SM
from freesail.agents import director as D, codex, consent, harness as H, mcp_server as M
from freesail.core import replay; from freesail.api.session import ship_factory
from freesail.world import seats; from freesail.world.orders import director_seats
NEW = hasattr(seats, "taken"); K = "own/officer of the watch"
def say(*a): print(*a, flush=True)
def tick(s, on):
    c = SM.load_settings(s.harbour.settings_path); c["doors"]["codex"]["director_seats"] = on; SM.save_settings(c, s.harbour.settings_path)
@pytest.mark.skipif(not NEW, reason="x")
@pytest.mark.parametrize("road", ["ordered on, off before the start", "the scenario's order, never on", "off between the readiness and the start"])
def test_switch(seated, road, monkeypatch):
    s = seated(enabled=False); s.grant(); asked = []; real = codex.signed_in_to_chatgpt; monkeypatch.setattr(codex, "signed_in_to_chatgpt", lambda *a: (asked.append(1), real(*a))[1]); told = []; monkeypatch.setattr(s.harbour, "_tell_director", lambda w, t: told.append(t) or True)
    o = f"seat: {MODEL} as watcher for 20 samples via codex"
    if "scenario" in road: e = s.g.world.world_order(o, "the scenario"); r = e.text
    else: tick(s, True); r = D.direct(s.g.world, o)
    if road.startswith("ordered"): tick(s, False)
    if road.startswith("off"): s.harbour.off_the_clock = lambda fn: (fn(), tick(s, False))
    for _ in range(4): s.harbour.tend_seats(); time.sleep(.2)
    say("##", road, "|", r[:60], "| sessions", len(s.doors()), "| sign-in asked", len(asked), "| told", [t[:200] for t in told])
def test_late_leaving(directed_harbour):
    d = directed_harbour(); d.order(); d.tend(); assert d.s.admitted.wait(20); b = d.bridge(harbour_mcp=d.s.launch()); x = b.call("get_brief", {}); b.call("answer", {"text": "Yes."}); d.tend(); door = d.door(); d.told.clear()
    with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
    d.order(); d.tend(); t0 = time.time()
    while door.running and time.time() - t0 < 25: time.sleep(.05)
    dead = round(time.time() - t0, 1); r = b.call("opt_out", {"final": True, "reason": "never again"}); say("## stood down and the seat given again at once: its session's program ended after", dead, "s; a leaving for good sent by it after that:", r[:150], "| barred", bool(H.barred(d.world, ASKED)))
def test_late_leaving_in_time(directed_harbour):
    d = directed_harbour(); d.order(); d.tend(); assert d.s.admitted.wait(20); b = d.bridge(harbour_mcp=d.s.launch()); x = b.call("get_brief", {}); b.call("answer", {"text": "Yes."}); d.tend(); door = d.door()
    with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
    d.order(); d.tend(); time.sleep(3); alive = door.running; r = b.call("opt_out", {"final": True, "reason": "never again"}); say("## the same, three seconds on: its program running", alive, "| its leaving for good:", r[:120], "| barred", bool(H.barred(d.world, ASKED)))
def test_mcp_by_hand(tmp_path):
    g = Game(tmp_path); _granted(g, WEIGHTS); g.world.world_order(f"seat: {WEIGHTS} as officer for 8 samples"); used = lambda w=g.world: seats.used_words(w, K, director_seats(w)[K]) if K in director_seats(w) else "NO SEAT"; out = []
    for i in range(4):
        a = _door(g, "officer", WEIGHTS)
        _reply(g, "officer", a["key"], "", ("stand_by", {"until": "ten minutes"})); g.driver.tick(600); out.append(used()); 
        if K not in director_seats(g.world): break
        g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": a["key"]})
    say("## four doors, one after another, on 8 samples:", out, "| admissions", sum("seat_admitted" in e for e in g.world.inputs), "made", g.world.director_seats_made)
    g.world.world_order("unseat: officer"); e = g.world.world_order(f"seat: {WEIGHTS} as officer for 8 samples"); a = _door(g, "officer", WEIGHTS); say("   given up and given again:", e.text[-90:], "| then", used(), a["words"][-110:])
    d = json.loads(json.dumps(g.world.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        c = replay.replay(d, ship_factory, road=road); say("   replay", road, c.log.digest() == g.world.log.digest(), director_seats(c).get(K) == director_seats(g.world).get(K))
def test_old(tmp_path):
    p = Path(os.environ["OLDSAVE"])
    if not NEW:
        g = Game(tmp_path); _granted(g, WEIGHTS); g.world.world_order(f"seat: {WEIGHTS} as officer for 10 samples"); a = _door(g, "officer", WEIGHTS)
        for _ in range(3): _reply(g, "officer", a["key"], "", ("stand_by", {"until": "ten minutes"})); g.driver.tick(600)
        g.http.post("/api/agents/officer/release", json={"reason": "the door closed", "key": a["key"]}); a = _door(g, "officer", WEIGHTS); _reply(g, "officer", a["key"], "", ("stand_by", {"until": "ten minutes"})); g.driver.tick(600)
        p.parent.mkdir(exist_ok=True); replay.save_to_file(g.world, p); say("## made by the older build:", seats.used_words(g.world, K, director_seats(g.world)[K]), g.world.log.digest()[:12])
    elif p.exists():
        for how in ("checkpoint", "replay"):
            if how == "replay": replay.checkpoint_path(p).unlink()
            w, r = replay.load_report(p, ship_factory); g = Game(tmp_path, world=w); w.consent_records_dir = g.records; say("## the older save by", r.how, seats.used_words(w, K, director_seats(w)[K]), w.log.digest()[:12], [x[:80] for x in r.words]); _granted(g, WEIGHTS) if False else None
            consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(g.records); a = _door(g, "officer", WEIGHTS); say("   its door come back:", a["words"][-120:])
```
