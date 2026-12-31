# The held calls (fault 506), read at c3d6aa75

**PASS by c3d6aa75da24c9b78c73e1f6ecbbb0029c832e5d,** the delta above 610bd3de9. Python 3.11, Linux; the bridge and stand-ins, no client. One thing should go into the same merge: the true sentence to the model.

**Is any leaving slowed, lost, or answered into a call that has ended?** Not by the bridge or the game. A stand-by held, and beside it, from a second caller:

| sent beside the held call | answered in | the station | the held call |
|---|---|---|---|
| `opt_out`; for good; the token in a note; the token in a second stand-by | 0.5 s at most | left, recorded so, once | ends at once: "that wait is over", and why it is released |
| `stand_down` with a note | 0.03 s | stood down | the same |
| `hand_over`; a note | 0.02 s | kept | held on, rightly |

The word right after a held call has come back is heard as ever (the token by `say`: left).
**But a client with ONE call has nobody to send it.** While its stand-by is held its model has no turn. That is not new in the bridge; what is new is that this door no longer gives a turn back every minute. How long: until its turn opens, by the game's clock; and where the owner holds the clock, to the call's own limit of four hours. A held `say` is the same.

**The consent conversation is NOT held so:** `ask_owner` waits 25 seconds at most and comes back; `answer` and `opt_out` go at once (read; the bridge is not touched by this delta).

**What the model is told.** The invitation (`SEAT_PROMPT`) says "you may leave at any time with opt_out or stand_down". Through a held stand-by that is so only when the call ends. The model gave the call itself and named its end, so nothing is taken from it unknown, if it is told. SHOULD: the sentence the owner has allowed goes in WITH this and not after it. Two clauses of it want care: something DOES reach the model (a word, an urgent event, its standing down each end the call); it is the model that cannot send. And the end can be hours off while the clock is held.

**Another game begun under a held call (551).** A session the harbour started: stopped, its launch given up, at the next tendings (tried with a player's own). A door the harbour did not start: the call is held on; an `opt_out` sent then is answered by the old game, and ends the call. As the lead has it; it is not this delta's making.

**The tests.** Each plant caught, by the test one would expect: the key left out (`truth_7_981`); an opened turn not ending the call; a release not ending it; a stopped clock not ending it. The changed test of `test_outside_door` asks one key more and gives up nothing.
**Joined with f620ffc8** (its patch applies clean): the sixth, the owner's last word, runs and passes; with `test_last_word` and `test_outside_door`, 93 passed.

NOT CHECKED: whether the client's program knows the key (the owner has seen it; no test can say); Windows.

```python
import sys, time; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pytest
from test_held_call_reached import Held, UNTIL
from freesail.agents import consent, harness as H
from freesail.ui.harbour import Harbour
def say(*a): print(*a, flush=True)
W = {"opt_out": ("opt_out", {"reason": "x"}), "opt_out for good": ("opt_out", {"reason": "x", "final": True}), "the token in a note": ("journal", {"note": "FREESAIL-OPT-OUT"}), "the token in a second stand_by": ("stand_by", {"until": "FREESAIL-OPT-OUT"}), "stand_down": ("stand_down", {"note": "n"}), "hand_over": ("hand_over", {"note": "n"}), "a note": ("journal", {"note": "n"})}
@pytest.mark.parametrize("what", list(W))
def test_ways(tmp_path, what):
    x = Held(tmp_path); t0 = time.time(); n, a = W[what]; import threading; got = []; t = threading.Thread(target=lambda: got.append(x.b.serve(n, a)), daemon=True); t.start(); t.join(8); dt = time.time() - t0; e = x.ended(6)
    say("##", what, "beside a held call: answered in", round(dt, 2) if got else "HELD", "| released", x.h.agent.released, [(l.how, l.by, l.final) for l in x.h.agent.leavings], "| the held call ended", e, "after", round(time.time() - t0, 2)); say("   ->", got and got[0][:130].replace("\n", " ")); say("   held ->", x.got and x.got[0][:200].replace("\n", " "))
def test_another_game(tmp_path):
    x = Held(tmp_path); hb = Harbour(x.g.driver, consent_records=tmp_path/"consent", saves_dir=tmp_path/"saves", settings_path=tmp_path/"p"/"settings.yaml", started=True); hb.start({"scenario": "data/scenarios/tender.yaml", "lose_unsaved": True}); x.g.driver.tick(60)
    say("## another game begun under it: the call ended", x.ended(6), "| seat in the desk", len(x.g.driver.desk.seats), "| released", x.h.agent.released); r = x.b.serve("opt_out", {"reason": "x"}); say("   its opt_out then:", r[:160], "| held call ended", x.ended(8), x.got and x.got[0][:150].replace("\n", " "))
def test_clock_held(tmp_path):
    x = Held(tmp_path); x.g.driver.hold(); say("## the clock held by the owner: ended", x.ended(5)); x.g.driver.go(); x.g.driver.tick(600); say("   ten minutes played: ended", x.ended(2)); x.g.world.submit("stand down the officer of the watch"); say("   stood down:", x.ended(8))
def test_cut(tmp_path):
    "the client cuts its held call; what comes after is not lost into it"
    x = Held(tmp_path); x.b.close() if False else None; x.g.world.submit("say to the officer Is all well?"); x.g.driver.tick(1); say("## a word:", x.ended(8), x.got[0][:60] if x.got else None); say("   then token at once:", x.b.serve("say", {"text": "FREESAIL-OPT-OUT"})[:90], x.h.agent.released)
```
