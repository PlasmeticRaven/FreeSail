# The last word's successor, read at f620ffc8 (three commits above 5680cbda)

**PASS by f620ffc80722ad922c3dc85b22826eaacf42d0c6.** Python 3.11, Linux; stand-ins.

**The next game is not ended for the last one's asking.** Played at the page, in a browser: a game saved, *end the game* pressed once with an officer silent; the page says "Ending the game... A model at a station may write in its journal first (two minutes at most)." and shuts that one button. A game CAN still be begun meanwhile, and was. When the wait was out the page said "That game is ended already; the game now in play is another."; the new game was in play with its clock running, untouched; the old one's officer was stood down and saved with the old game. The End button came back.

**`NOT_PLAYED`: play lost unasked?** None that I found at the bridge's door. In the held second after a save:

| the station | lines in the log | the first asking to end |
|---|---|---|
| says a word, stands by | taking up, standing by | ended; the word is in the save the standing down leaves |
| writes by `journal` alone | none | ended; the note is in that save |
| turns in below | none here | ended; saved so |
| hands over the deck; is refused an order; asks where a person is; leaves by `opt_out` | others too | refused, for what has passed |

An order given, by the player or the station, and a second of the clock are refused by the builder's tests, run.
EDGE: a model at the runner's or the API door, STARTED BY HAND, is neither told nor stood down at the harbour's ending. Its journal note after the save is lost unasked, as it was before (a note is no line in the log). By the reading its spoken word, whose lines are these two, now goes the same way, where before the ending was refused. A door the harbour started is stopped and saves.

**The closed terminal, real signals on Linux:** Ctrl-C, the note written, the terminal's pipe gone, with a hang-up and without: the save whole both times, the note in it. (The process then leaves with status 120: its own last flush finds nobody.)

**The test that failed by chance:** its two cases and the two other tests of the harbour's ending, thirty times, three at once beside five busy processes: 30 of 30.

**Plants, eight, all caught, each by its own test:** the next game ended; standing by counted as play again; every line no play; orders no play; the clock not looked at; a gone terminal stopping it; further signals not ignored; no bound on the wait. My shoulds 1 and 2 on 5680cbda are taken.

RAN: `test_last_word`, `test_begin_over_a_game`, `test_harbour`, slow tests with them: 109 passed. NOT CHECKED: Windows; a real terminal's closing (a pipe stood for it).

```python
import sys, time, threading; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pytest
from test_last_word import _officer_at, UNTIL, NOTE, WEIGHTS
from test_harbour import browser_page, Port  # noqa
from own_page import DoorClient
from freesail.agents import mcp_server as M, consent, remote
from freesail.agents.remote import GameClient
from freesail.ui import server as S
def say(*a): print(*a, flush=True)
DO = {"a note by journal": [("journal", {"note": NOTE})], "a word said": [("say", {"text": NOTE})], "turned in below": [("stand_by", {"until": "called"}), ("stand_by", {"until": "eight bells"})], "hand over": [("hand_over", {"note": NOTE})], "an order refused": [("submit_order", {"text": "set the moon"})], "a question of the ship": [("submit_order", {"text": "where is the master"})], "a leaving": [("opt_out", {"reason": "x"})]}
@pytest.mark.parametrize("what", list(DO))
def test_np(tmp_path, what, monkeypatch):
    monkeypatch.setattr(S, "LAST_WORDS_WAIT_S", 1.0); port, http, b = _officer_at(tmp_path); port.driver.submit("you have the deck"); port.driver.save("mine"); n = len(port.driver.world.log)
    for t, a in DO[what]: out = b.serve(t, a)
    if what != "a leaving": b.serve("stand_by", UNTIL)
    kinds = [e.kind for e in list(port.driver.world.log)[n:]]; u = port.driver.unsaved(); r = http.post("/api/harbour/end", json={}); sv = [p for p in (tmp_path/"saves").glob("*.json") if p.stem != "mine"]
    say("##", what, "| lines", kinds, "| unsaved", bool(u), "| end", r.status_code, "| saves", len(sv), "with the words", any(NOTE in p.read_text() for p in sv))
@pytest.mark.parametrize("door", ["runner", "api"])
def test_other_door(tmp_path, door):
    port = Port(tmp_path); consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(port.records); http = DoorClient(port.app); http.post("/api/harbour/start", json={"scenario": "data/scenarios/tender.yaml"}); port.driver.hold()
    j = http.post("/api/agents/officer", json={"model_name": WEIGHTS, "door": door}).json(); key = j["key"]
    def rep(name, **a): r = http.post("/api/agents/officer/reply", json={"key": key, "text": "", "calls": [{"name": name, "args": a}]}); return r.status_code, str(r.json())[-160:]
    rep("stand_by", until="eight bells"); port.driver.tick(60); port.driver.save("mine"); n = len(port.driver.world.log); h = port.driver.world.agents["officer of the watch"]; jn = len(h.journal.entries)
    a = http.post("/api/agents/officer/speak", json={"key": key, "text": NOTE}); x = rep("journal", note=NOTE + " (by journal)"); y = rep("stand_by", until="eight bells")
    say("## a", door, "door by hand; it says a word after the save:", a.status_code, "| lines", [e.kind for e in list(port.driver.world.log)[n:]], "| journal +", [e.text[:50] for e in h.journal.entries[jn:]], "| unsaved", bool(port.driver.unsaved())); r = http.post("/api/harbour/end", json={}); sv = [p for p in (tmp_path/"saves").glob("*.json")]
    say("   end", r.status_code, r.json().get("lines") or r.json(), "| the words in a save:", [p.stem for p in sv if NOTE in p.read_text()])
def test_page(browser_page, monkeypatch, tmp_path):
    pg, live, port, errors = browser_page; monkeypatch.setattr(S, "LAST_WORDS_WAIT_S", 12.0); consent.Record(WEIGHTS, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(port.records)
    port.harbour.start({"scenario": "data/scenarios/tender.yaml"}); port.driver.hold(); b = M.Bridge(GameClient(live.url, "officer"), WEIGHTS, wait=0.0, slice_s=.05, tell_owner=lambda t: None); r = b.serve("state", {})
    while "and the result is not whole" in r: r = b.serve("state", {})
    b.serve("stand_by", UNTIL); port.driver.tick(60); port.driver.save("mine"); w0 = port.driver.world
    pg.goto(live.url + "/harbour"); pg.wait_for_function("window.freesailHarbour && window.freesailHarbour.ready", timeout=60000); pg.click("nav.tabs button[data-tab=game]"); pg.click("details.in-play summary")
    pg.click("#btn-end"); pg.wait_for_timeout(1500); say("## page: End pressed:", pg.inner_text("#end-words"), "| End shut", pg.is_disabled("#btn-end"), "| start open", pg.is_enabled("#btn-start"))
    pg.click("nav.tabs button[data-tab=game]"); pg.click("#btn-start"); pg.wait_for_function("()=>true"); 
    for _ in range(60):
        if port.driver.world is not w0: break
        pg.wait_for_timeout(250)
    w1 = port.driver.world; say("   another begun in the wait:", w1 is not w0, "| words", pg.inner_text("#start-words")[:120].replace("\n", " ")); port.driver.hold(); port.driver.tick(300); port.driver.go(); pg.wait_for_timeout(14000)
    say("   when the wait is out: end-words:", pg.inner_text("#end-words"), "| the new game in play", port.driver.world is w1, port.harbour.started, "its clock running", port.driver.running, w1.clock.tick, "| old saves", [p.stem for p in port.harbour.saves_dir.glob("*.json")] if hasattr(port.harbour, "saves_dir") else "", "| End open again", pg.is_enabled("#btn-end")); say("   errors", errors)
```
