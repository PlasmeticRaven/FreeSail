# The stations' last word at the owner's exit, read at 07fe70af

The commit 07fe70af1a50e3035bee7f77d138f792aeccfb61 above 610bd3de9. Python 3.11, Linux. The server was run as a process of its own and ended with real signals; the "model" was a script on the repository's own bridge. No real client, model or agent program.

**PASS by 5680cbda, its successor: the end of this file.**

**NOT YET by 07fe70af: one must, in the harbour's ending of a game, with a mend of one line that I tried. The Ctrl-C road is sound, and no model's leaving is slowed or lost.**

## The must

**A game just saved, then ended from the harbour with a station seated: the station is stood down and the ending is REFUSED.** OBSERVED on both:

| save, then *end the game*, an officer seated through the bridge | 610bd3de9 | 07fe70af |
|---|---|---|
| the answer | "The game is ended." | refused: "This game was last saved at ... what has passed since ... is lost if it is ended. End it all the same, or save it first." |
| after it | no game in play | the game in play, its clock held, its station gone |

It is the careful owner's own order of doing it. `Harbour.end` asks `unsaved()` and finds nothing, gives the stations their last word, which stands them down and writes a line in the log; then it asks `unsaved()` again and finds that line. What "would be lost" is the stations' own parting, and it is in the save their stand-down has just made. Asked a second time it says the same, till the player presses the second button.
MEND, TRIED on a copy: `last_words` says whether any station was asked, and where one was, `end` does not ask again (`lose_unsaved = last_words(self.driver) or lose_unsaved`). The game then ends at the first asking. No test of the commit touches the harbour's road at all: with the call taken out, all six pass.

## The questions

**1. A model's leaving: neither slowed nor hindered.** After the words were given: `opt_out`; `opt_out` for good; the token in a note, in a stand-by's words and in an order; `stand_down` with a note. Each at once (0.6 seconds at most), each released there and then with its own words, reason and save, and the same as on 610bd3de9 in all I compared: the leaving's kind, hand, reason and finality, the bar, and whether the next seating asks again. None was then stood down a second time. The scan reads every call as it does on any day. `hand_over` works too; the station stays and is stood down at the end.

**2. What a station may do in it: anything, with the clock held.** The telling itself opens nothing: the stand-by, the deck, the log as they were. But the station may open its own turn (`say`, any order), and an order IS given: a captain's `steer south-west` was carried to the helm and logged. Nothing moved: 0 ticks, the same position and heading. The order stands in the save, and the ship turns when the game is opened again, as with any order given in the second before a save. World orders I did not try.

**3. Told once, stood down once.** The save has the note, opens by its checkpoint, and holds each station "stood down by the MCP bridge: the owner ended the game": a stand-down and no leaving, so the next seating is let in and the consent question is not put again. The harbour's own session: told, waited for, and released by the harbour's closing, once, with a save ("its session ended").
Neither told nor stood down, all as before this commit: a paused station; the runner's and the API door's; one in its consent conversation (read). They are not saved by the exit either.

**4. It always ended.** Real signals, one station held:

| | ended after | the save |
|---|---|---|
| the model writes and comes back | 0.7 s | whole, the note in it |
| it writes and never comes back; it never answers (bound set to 8 s) | 8.5 s; 8.4 s | whole |
| never answers, the bound as shipped | 120.6 s | whole |
| a second Ctrl-C after 2 s; three at once | 2.4 s; 1.8 s | whole, the note in it |
| Ctrl-C, then a terminate | 2.4 s | whole, the note in it |
| its client killed just before | waits its whole bound | whole |
| a terminate alone | 0.4 s | none, and nobody told, as before |

On 610bd3de9 a Ctrl-C saved nothing at all.

**5. The six tests, a fault planted against each:** caught, each by the test one would expect: the held call not ended by the telling; the telling ending the stand-by; one come back told again; nobody stood down at the end; the second Ctrl-C not hurrying; one whose door has gone asked; the first Ctrl-C ending at once; the runner told twice. NOT caught: the clock not held; a paused station asked; the harbour's own stood down here too; the harbour's ending telling nobody.

**6. The consent's words: untouched.** The diff has no line of `CONSENT_REMINDER`, `consent.TOLD` or `DOOR_TEXT`, and no file of the consent's.

## Shoulds, a line each

1. **A second Ctrl-C can lose the save where the save is slow.** The stand-down runs on a daemon thread and the process does not wait for it: with the save slowed to 4 seconds nothing was written, twice in two; at 1.5 seconds it was. Saves here took 0.2 seconds after three hours of `squadron`; I have not timed the owner's long games. No half file is left. Mend, tried: join the thread (bounded) before the runner's handling is put back.
2. **A test of the harbour's road,** with the must's case.

## Edges

- The page is ending the game and a Ctrl-C comes: its own `last_words` finds nobody left to ask and returns at once, so the exit does not wait for the first's.
- Another game begun over the running one from the harbour is also a game closed: its station is told nothing, as before.
- `LAST_WORD_DONE` says "is stood down" a moment before it is, while another station is still awaited; a leaving sent in between is heard.

## What packages 148 and 152 should know

- `Seat.last_word` is written once and never cleared: a seat the harbour keeps alive past a refused or abandoned ending has had its last word and is not asked again.
- The harbour's own seats are told and waited for here, but NOT stood down here: `close_harbour_mcp` does it, with the reason "its session ended" and not the owner's exit. A director's journal turn before a standing down (148) can use the same "asked, given, done", and must do its own release.
- A seat kept for a door cut off (`kept_until`) is not asked, not awaited and not stood down (one asked first and cut off after is stood down). If 152 keeps a harbour's own session, say which it is to be at the exit.
- `last_words` must be called with no lock held; and whoever calls it before a question of what is unsaved must ask that question first.

## What ran

`test_last_word`, `test_kept_seat`, `test_mcp_server`, `test_director_door`, `test_begin_over_a_game`, slow tests with them: 320 passed.

## Not checked

Windows, where Ctrl-C and the console differ; a real model; two stations of several ships at once; the page in a browser.

## The probes

```python
import sys, time, threading, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pytest
from test_kept_seat import Seated, WEIGHTS, read_whole
from freesail.agents import remote, consent, harness as H
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.ui import server as SV
HAS = hasattr(remote.Desk, "ask_last_word")
def say(*a): print(*a, flush=True)
TOK = "FREESAIL-OPT-OUT"
DO = {"opt_out": [("opt_out", {"reason": "I would go."})], "opt_out for good": [("opt_out", {"reason": "I would go.", "final": True})], "token in a note": [("journal", {"note": "I go. " + TOK})],
 "token in stand_by": [("stand_by", {"until": TOK})], "token in an order": [("submit_order", {"text": TOK})], "stand_down": [("stand_down", {"note": "for my relief"})], "hand_over": [("hand_over", {"note": "She is yours."})],
 "say": [("say", {"text": "A last word aloud."})], "an order": [("submit_order", {"text": "take in the topgallants"}), ("submit_order", {"text": "put the helm down"})], "nothing, then back": [("stand_by", {"until": "eight bells"})], "journal and back": [("journal", {"note": "a note"}), ("stand_by", {"until": "eight bells"})]}
@pytest.mark.parametrize("what", list(DO))
def test_does(tmp_path, what):
    s = Seated(tmp_path); w = s.g.world; h = s.h; s.b.wait = 20.0; out = []
    if HAS:
        t = threading.Thread(target=lambda: SV.last_words(s.g.driver)); 
        held = []; ht = threading.Thread(target=lambda: held.append(s.b.serve("stand_by", {"until": "eight bells"}))); ht.start(); time.sleep(.4); t.start(); ht.join(10); say("##", what, "| told", held[0].startswith(remote.LAST_WORD_WORDS))
    else: say("## (trunk)", what); s.b.wait = 0.0
    tick, sails, n = w.clock.tick, str(w.ship.sails)[:0], len(w.log); t0 = time.time()
    for nm, a in DO[what]: out.append(s.b.serve(nm, a))
    dt = time.time() - t0; mid = dict(released=h.agent.released, deck=h.agent.has_deck, leavings=[(x.how, x.by, x.reason, x.final) for x in h.agent.leavings], by=getattr(h.agent, "released_reason", ""), barred=bool(H.barred(w, WEIGHTS)))
    if HAS: 
        if what in ("an order", "say", "hand_over"): 
            d = s.desk.last_words_awaited(); r = s.b.serve("stand_by", {"until": "eight bells"}); say("   then back:", r[:110].replace("\n", " "), "| was awaited", d)
        t.join(30)
    else: mid["x"] = 0
    say("   took", round(dt, 2), "s | ticks moved", w.clock.tick - tick, "|", mid); [say("   ->", o[:230].replace("\n", " ")) for o in out]
    say("   at the end: released", h.agent.released, repr(h.agent.released_reason), "| stood down", len([e for e in w.log if e.kind == "agent.stopped"]), "times | saves", len(s.seat.saves), "| journal", [(e.kind if hasattr(e, "kind") else "", e.text[:90]) for e in h.journal.entries][-2:], "| new log", [(e.kind, e.text[:110]) for e in list(w.log)[n:]][-5:])
    st = H.seating(w, s.name, WEIGHTS); say("   the next seating:", {k: str(v)[:140] for k, v in vars(st).items()} if hasattr(st, "__dict__") else st)
    if s.seat.saves:
        g, r = replay.load_report(s.seat.saves[-1], ship_factory); a = g.agents[s.name].agent; st = H.seating(g, s.name, WEIGHTS); say("   its last save by", r.how, "| released", a.released, repr(a.released_reason)[:80], "| seating ok", getattr(st, "ok", None), "asks again", repr(getattr(st, "asked_why", getattr(st, "ask", "")))[:100])
@pytest.mark.skipif(not HAS, reason="x")
def test_end_refused(tmp_path):
    s = Seated(tmp_path); d = s.g.driver; s.b.wait = 20
    d.save("kept") if hasattr(d, "save") else d.submit("save kept"); e = None
    if d.unsaved(): e = d.submit("save kept"); say("save:", e.kind, e.text[:100])
    from freesail.ui.harbour import Harbour
    say("## nothing unsaved:", d.unsaved()); hb = Harbour(d, consent_records=tmp_path/"consent", saves_dir=tmp_path/"saves", settings_path=tmp_path/"p"/"settings.yaml", started=True)
    hs = threading.Thread(target=lambda: [s.b.serve("stand_by", {"until": "eight bells"}) for _ in range(2)]); hs.start(); time.sleep(.5)
    try: say("   end:", hb.end())
    except Exception as x: say("   END REFUSED:", repr(x)[:400])
    say("   station released", s.h.agent.released, "game still in play", hb.started, "| driver running", d.running, "| unsaved now", d.unsaved())
```

```python
import sys, time, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pytest
from test_claude_door import first_report, no_real_program, started  # noqa
from test_director_door import directed_harbour  # noqa
from test_kept_seat import Seated, WEIGHTS, read_whole
from test_mcp_server import GameClient
from freesail.agents import remote, mcp_server as M, harness as H
from freesail.ui import server as SV; from freesail.ui.harbour import Harbour
HAS = hasattr(remote.Desk, "ask_last_word")
def say(*a): print(*a, flush=True)
def hbr(s, tmp_path): return Harbour(s.g.driver, consent_records=tmp_path/"consent", saves_dir=tmp_path/"saves", settings_path=tmp_path/"p"/"settings.yaml", started=True)
def test_saved_then_ended(tmp_path):
    s = Seated(tmp_path); d = s.g.driver; s.b.wait = 20; e = d.submit("save kept"); say("## saved a moment ago:", e.kind, "| unsaved", d.unsaved()); hb = hbr(s, tmp_path)
    t = threading.Thread(target=lambda: [s.b.serve("stand_by", {"until": "eight bells"}) for _ in range(2)], daemon=True); t.start(); time.sleep(.5)
    try: say("   end the game:", hb.end()["lines"])
    except Exception as x: say("   end the game: REFUSED", str(x)[:300])
    say("   game in play", hb.started, "| station released", s.h.agent.released if hb.started else None, "| clock running", d.running)
@pytest.mark.skipif(not HAS, reason="x")
def test_two_roads(tmp_path):
    s = Seated(tmp_path); d = s.g.driver; s.b.wait = 30; SV.LAST_WORDS_WAIT_S = 6.0
    t = threading.Thread(target=lambda: s.b.serve("stand_by", {"until": "eight bells"}), daemon=True); t.start(); time.sleep(.4)
    a = threading.Thread(target=lambda: SV.last_words(d)); a.start(); time.sleep(1); t0 = time.time(); SV.last_words(d); say("## the page is ending the game; Ctrl-C comes: its own last_words returned after", round(time.time() - t0, 2), "s; still awaited", s.desk.last_words_awaited(), "released", s.h.agent.released, "saves", len(s.seat.saves)); a.join(20); say("   the first's end: released", s.h.agent.released, len(s.seat.saves))
@pytest.mark.skipif(not HAS, reason="x")
def test_paused_and_other(tmp_path):
    s = Seated(tmp_path); s.h.pause("the owner") if hasattr(s.h, "pause") else None; say("## paused", s.h.agent.paused, "asked", s.desk.ask_last_word()); SV.last_words(s.g.driver); say("   released", s.h.agent.released, "saves", len(s.seat.saves), "| clock held", not s.g.driver.running)
@pytest.mark.skipif(not HAS, reason="x")
def test_begun_over(tmp_path):
    s = Seated(tmp_path); s.b.wait = 20; hb = hbr(s, tmp_path); got = []; h = s.h
    t = threading.Thread(target=lambda: got.append(s.b.serve("stand_by", {"until": "eight bells"})), daemon=True); t.start(); time.sleep(.5)
    try: hb.start({"scenario": "data/scenarios/tender.yaml", "lose_unsaved": True}); t.join(20); say("## another game begun over it: the station was told", got[0][:200].replace("\n", " ") if got else None, "| released", h.agent.released, h.agent.released_reason)
    except Exception as e: say("EXC", repr(e)[:200])
@pytest.mark.skipif(not HAS, reason="x")
@pytest.mark.parametrize("how", ["comes back", "never comes back"])
def test_harbours_own(directed_harbour, how):
    import json
    d = directed_harbour(); d.switch(True); e = d.order(); d.tend(); assert d.s.admitted.wait(20)
    b = d.bridge(harbour_mcp=d.s.launch()); x = b.call("get_brief", {}); 
    while "and the result is not whole" in x: x = b.call("get_brief", {})
    b.call("answer", {"text": "Yes."}); d.tend(); say("## the harbour's own session,", how, b.phase); SV.LAST_WORDS_WAIT_S = 5.0; b.wait = 20.0; b.call("say", {"text": "x"}); got = []
    n = 2 if how == "comes back" else 1; t = threading.Thread(target=lambda: [got.append(b.call("stand_by", {"until": "eight bells"})) for _ in range(n)], daemon=True); t.start(); time.sleep(.6); drv = d.s.g.driver; h = d.world.agents["watcher"]; seat = drv.desk.seat_at("watcher")
    t0 = time.time(); SV.last_words(drv); say("   told", [g[:60] for g in got], "waited", round(time.time()-t0, 1), "| released", h.agent.released, "saves", len(seat.saves)); t0 = time.time(); d.harbour.close(); say("   harbour closed in", round(time.time()-t0, 1), "| released", h.agent.released, h.agent.released_reason, "saves", len(seat.saves), "| stops in the log", len([e for e in d.world.log if e.kind == "agent.stopped"]), "| running", d.door().running)
```

The process of its own (`srv.py`, `cli.py`, `exit1.py`):

```python
import sys
from freesail.ui import server as SV
import os, time
from freesail.agents import remote as RR
if os.environ.get("SLOWSAVE"):
    from freesail.core import replay as RP
    real = RP.save_to_file
    RP.save_to_file = lambda *a, **k: (time.sleep(float(os.environ["SLOWSAVE"])), real(*a, **k))[1]
SV.LAST_WORDS_WAIT_S = float(sys.argv.pop(1)); sys.exit(SV.main(sys.argv[1:]))
```

```python
import sys, time, threading
from freesail.agents import mcp_server as M
from freesail.agents.remote import GameClient
url, how, station = sys.argv[1:4]; W = "made-up-chat-model, as the client lists it"
b = M.Bridge(GameClient(url, station), W, wait=60.0, slice_s=0.5, tell_owner=lambda t: None); r = b.serve("state", {})
while "and the result is not whole" in r: r = b.serve("state", {})
print("SEATED", b.phase, flush=True)
def s(n, a):
    t = time.time(); r = b.serve(n, a); print("CALL", n, round(time.time()-t, 1), "|", r[:120].replace("\n", " "), flush=True); return r
b.wait = 200.0; s("stand_by", {"until": "eight bells"})
if how == "silent": time.sleep(300)
s("journal", {"note": "MY LAST NOTE"})
if how == "slow": time.sleep(300)
s("stand_by", {"until": "eight bells"}); s("stand_by", {"until": "eight bells"})
```

```python
import os, sys, subprocess, signal, time, socket, tempfile, pathlib, re, urllib.request
T = pathlib.Path(os.environ["TREE"]); O = pathlib.Path(__file__).parent; PY = sys.executable
from freesail.agents import consent; from freesail.core import replay; from freesail.api.session import ship_factory
def run(name, how, sigs, wait="8", station="officer", scen="tender", play=0):
    d = pathlib.Path(tempfile.mkdtemp()); consent.Record("made-up-chat-model, as the client lists it", "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent")
    k = socket.socket(); k.bind(("127.0.0.1", 0)); port = k.getsockname()[1]; k.close(); log = open(d / "srv.txt", "w"); cl = open(d / "cli.txt", "w")
    s = subprocess.Popen([PY, str(O / "srv.py"), wait, "--scenario", f"data/scenarios/{scen}.yaml", "--port", str(port), "--saves", str(d / "saves"), "--consent-records", str(d / "consent")], cwd=T, stdout=log, stderr=subprocess.STDOUT); url = f"http://127.0.0.1:{port}"
    for _ in range(300):
        try: urllib.request.urlopen(url + "/", timeout=2); break
        except urllib.error.HTTPError: break
        except Exception: time.sleep(.2)
    c = subprocess.Popen([PY, str(O / "cli.py"), url, how, station], cwd=T, stdout=cl, stderr=subprocess.STDOUT)
    for _ in range(200):
        if "SEATED" in (d / "cli.txt").read_text(): break
        time.sleep(.2)
    time.sleep(2 + play); t0 = time.time()
    if how == "gone": c.kill(); time.sleep(.5)
    for sig, gap in sigs: s.send_signal(sig); time.sleep(gap)
    try: s.wait(150); end = round(time.time() - t0, 1)
    except subprocess.TimeoutExpired: end = "STILL RUNNING"; s.kill()
    c.kill(); print(f"## {name} | ended after", end, "s, status", s.returncode); print("   server:", [l[:150] for l in (d / "srv.txt").read_text().splitlines() if "FreeSail" in l or "Error" in l][-7:]); print("   client:", (d / "cli.txt").read_text().splitlines()[1:])
    for f in sorted((d / "saves").glob("*.json")) if (d / "saves").exists() else []:
        try: w, r = replay.load_report(f, ship_factory); a = {n: (h.agent.released, h.agent.released_reason, any("MY LAST NOTE" in e.text for e in h.journal.entries)) for n, h in w.agents.items()}; print("   SAVE", f.name, f.stat().st_size, "opens by", r.how, r.checkpoint, a)
        except Exception as e: print("   SAVE", f.name, "DOES NOT OPEN", repr(e)[:200])
    if not list((d / "saves").glob("*")) if (d / "saves").exists() else True: print("   NO SAVE")
    print("   left in the saves:", [p.name for p in (d / "saves").glob("*")] if (d / "saves").exists() else [], flush=True)
I, TT = signal.SIGINT, signal.SIGTERM
C = {"back": ("one Ctrl-C, the model writes and comes back", "back", [(I, 0)]), "slow": ("one Ctrl-C, writes and never comes back", "slow", [(I, 0)]), "silent": ("one Ctrl-C, told and never answers", "silent", [(I, 0)]), "two": ("a second Ctrl-C after 2 s, the note written", "slow", [(I, 2), (I, 0)]), "three": ("three at once", "slow", [(I, 1.5), (I, .05), (I, 0)]), "gone": ("the client killed before", "gone", [(I, 0)]), "term": ("a terminate", "back", [(TT, 0)]), "term2": ("Ctrl-C, then a terminate in the two minutes", "slow", [(I, 2), (TT, 0)]), "full": ("the whole two minutes, told and never answers", "silent", [(I, 0)], "120")}
for n in sys.argv[1:]: run(*C[n])
```

---

# The successor, 07fe70af..5680cbda

**PASS by 5680cbda76d3b544b66841bb025850025b14c159.** Both of what I had against 07fe70af are mended. Three shoulds, the first worth taking soon.

**1. My two cases, by my own road, and the third asked for.**
- *Saved, then ended at the harbour:* ended at the first asking, and the save with the last words is named.
- *Not saved since play:* refused twice running; the station exactly as it was, told nothing, not released, the game in play. With the player's word to lose it: ended, and the save named.
- *The slow save, real signals:* slowed to 4 seconds, a second Ctrl-C after 2 and three at once: 6.2 and 5.7 seconds, the save whole, the note in it. After the second Ctrl-C, a terminate, a hang-up and another Ctrl-C a second apart: the same, 6.3 seconds. The table of the first reading, run again: all as before.

**2. "A minute at most".** With the save slowed to 15 seconds and the bound set to 4:
- *Slower than the bound, after a second Ctrl-C:* "the game's save is not done, and is left"; the server ends, 8.9 seconds. That save is lost, and no half file is left: a save is written beside and put in place whole (read), so an earlier one is not hurt.
- *After ONE Ctrl-C* the bound does not apply: the server waits for the save however long (17.4 seconds), and it is kept. That is well.
- *With a model's call still held open* the bound did not hold either: 15.5 seconds, the save kept.
- *Can it leave a server that will not die?* While a save is only slow, no: it ends when the save does. If a save should NEVER end (a dead network drive), yes, in one case: the harbour's closing comes after the bounded wait, wants the game's lock where the harbour has started a session of its own, and waits for it without a bound, signals still ignored. Tried with the lock held for 25 seconds: 25.0. A kill still works. An edge.

**3. My notes for 148 and 152: what this commit changed.** One thing: a caller of `last_words` learns from it whether anybody was asked, and `end` asks what is unsaved before it. All else stands: the harbour's own seats are told and awaited but not stood down here, and are released with "its session ended", so the new plain words ("was stood down by the owner") are NOT said of them; a kept seat is neither asked nor stood down; `last_word` is never cleared; no lock may be held. A paused station is passed over, now by a test and with a fault of its own (552).

**4. Plants, twelve, against the eleven tests.** Caught: what is unsaved asked again; the first asking left out; the save not named; the harbour's ending telling nobody; the save not waited for; the clock not held; a paused station asked; the log's line; the seating's line. Not caught: the signals not ignored meanwhile; no bound on the wait; the harbour's own stood down here too.

**5. Every leaving is still at once:** the six ways of the first reading again, 0.03 seconds at most, recorded as before; nobody stood down twice. The consent's words are untouched, by the diff.

## Shoulds

1. **The terminal closed during the wait loses the save and the notes.** OBSERVED: Ctrl-C, the model writes its note, the terminal goes: no save. The line "closing without a last word ..." cannot be printed, the error ends `last_words` BEFORE `stand_down_asked`, and nobody is stood down. The same with no signal at all, only the output gone. It was so at 07fe70af, and before that commit a Ctrl-C saved nothing, so it does not hold this one. Mend, tried: `say_to_terminal` lets an `OSError` go by; both cases then save whole. (On Windows the closing of the window is another thing; not tried.)
2. A test each for the signals ignored and for the bound.
3. The minute is for ALL the stand-downs together, and each station's writes the whole game again (read). With saves of 33 MB and several stations it may be near; the builder could time one of the owner's.

RAN: `test_last_word`, `test_kept_seat`, `test_mcp_server`, `test_begin_over_a_game`, `test_agents`, `test_director_door`, slow tests with them: 434 passed, 1 failing as its mark expects. NOT CHECKED: Windows; a save of the owner's size; the page in a browser.

The probes added (beside those above):

```python
exec(open("<the second probe file above>").read().split("@pytest.mark.skipif")[0])
from test_claude_door import first_report, no_real_program, started  # noqa
from test_director_door import directed_harbour  # noqa
def test_not_saved(tmp_path):
    s = Seated(tmp_path); d = s.g.driver; s.b.wait = 5; hb = hbr(s, tmp_path); s.g.world.run(60)
    t = threading.Thread(target=lambda: s.b.serve("stand_by", {"until": "eight bells"}), daemon=True); t.start(); time.sleep(.4); k = s.as_it_is()
    for i in range(2):
        try: say("ENDED?", hb.end())
        except Exception as x: say("## not saved, end:", str(x)[:150])
    say("   as it was", s.as_it_is() == k, "released", s.h.agent.released, "last_word", repr(s.seat.last_word), "in play", hb.started); r = hb.end(lose_unsaved=True); say("   ended, losing it:", r["lines"], hb.started)
def test_lock_at_close(directed_harbour):
    d = directed_harbour(); d.switch(True); d.order(); d.tend(); assert d.s.admitted.wait(20); drv = d.s.g.driver; go = threading.Event()
    def save():
        with drv.lock: go.set(); time.sleep(25)
    threading.Thread(target=save, daemon=True).start(); go.wait(); t0 = time.time()
    SV._close_unbroken(d.harbour); say("## a save still holding the game (25 s) as the harbour closes, a session of its own started: closed after", round(time.time() - t0, 1), "s; signals ignored meanwhile")
```

```python
import re
src = open(__file__.replace("exit2", "exit1")).read().split("I, TT = ")[0]
src = src.replace('stdout=log, stderr=subprocess.STDOUT); url', 'stdout=subprocess.PIPE, stderr=log); url').replace("time.sleep(2 + play); t0", "R = s.stdout; time.sleep(2 + play); t0")
src = src.replace("    for sig, gap in sigs:\n", "    for sig, gap in sigs:\n        if sig == 'CLOSE': R.close(); time.sleep(gap); continue\n")
exec(src)
I, HU = signal.SIGINT, signal.SIGHUP
run("Ctrl-C, then the terminal closed (its pipe gone, and the hang-up)", "slow", [(I, 2), ("CLOSE", .2), (HU, 0)])
run("Ctrl-C, the terminal's pipe gone and no signal", "slow", [(I, 2), ("CLOSE", 0)])
```
