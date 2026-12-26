# The director's seats through the second command-line door, pieces 2 to 4, read at 51448efb

The delta e234e02c..51448efb. Python 3.11, Linux. Every session was the script of `tests/test_claude_door.py`, a stand-in; the user's folder and the PATH held no real program. The bridge was the repository's own, begun as the session's command line has it.

**PASS by 49300e2c: the end of this file. The delta to 3233e813 (not yet, two musts) is read before it.**

**NOT YET by 51448efb: three musts. The consent's walls held in all I tried, and the case its builder had not played works.**

## Musts

**M1. A station is lost for the rest of the game once a seat of this door has ended.** OBSERVED, five ordinary ways: `unseat:` in the consent conversation; its time run out there; `unseat:` once admitted; a no and then `unseat:`; its budget spent. The session is stopped, but its launch is never given up at the desk. After it (for the first four, all three; for the budget, the player's own):
- another door by hand: 409, "kept for a session the harbour has started";
- THE PLAYER's own session there: 409, "A session is already starting or in play here";
- a new seat of the director's there: held, no session started, a seat of the voyage spent.

Where the owner stops the session at the harbour first, all is well. The first door has no such launch.
WHY (read): `tend_seats` drops the seat's door and hands it to `_stop_seat_door`, which stops it; neither calls `_release(door)`.
LEAST MEND, TRIED ALONE on a copy: after `door.stop()` in `_stop_seat_door`, `if door.harbour_mcp: self._release(door)`. The first four ways then come right in all three.

**M2. Seat 1's session takes seat 2.** OBSERVED. `unseat:` and the same `seat:` again in one turn of the director's, while the session is in its conversation. The launch is bound to the seat's KEY and not to its NUMBER, so the old session's yes is admitted under seat 2; the harbour then stops that session as seat 1's. 32 seconds on: no session, the seat "admitted", the station "stationed" with nobody at it, and the director told that no door was started.
MEND: keep the number with the launch and ask it where the station is asked for AND where the yes takes it (`_take_station`). Tried: asked at the station alone, it does not cure a conversation already open. A new seat's start should wait for the old session's end, and not fail on it.

**M3. A session is started for a model whose no is by then on record.** OBSERVED. The order held, the no written before the start: `record_or_refusal` is asked at the start for what cannot be read, and hands back a readable NO which nobody looks at. A session starts on the owner's account; the desk refuses it rightly (nobody is seated and no question is put); but the director is told only that it was started, and neither "not admitted" nor its stop follows: with a stand-in that does not end of itself it went on running. The claim (d) is untrue there. The first door does not ask the record at the start either (read).
LEAST MEND: in `_ask_agent`, a record that is there and does not proceed is refused as at the order.

## The questions, one by one

**(a) The switch.** With it off nothing started: an order of the director's, the scenario's, the owner's at the console; a hand-edited file (the builder's six, run); the page's own start with a seat's fields put in the request (they are not read: the session is the player's). A save opened by the harbour, by checkpoint and by replay: no session, the director told so, even with it ON.
**One check alone does NOT hold**, against the report's "each sufficient": with the check under the lock taken out, a session STARTS where the switch is turned off between the readiness and the start; with the first taken out, no session starts, but the owner's program is run and asked its sign-in with the switch off. As it stands, with both, neither happens. See S1.

**(c) The launch bound.** Another model with a yes, the same model by hand, one session's key at the other's station, the key under another model's name: all refused. But M2.

**(d) The consent's walls** (tried). A question, the owner's reply, and an answer with a reason in it, each marked; the director seated, with 243 readings taken of everything it has (each of its tools, its notices, its log, its brief, its turns and transcript, the play's log, the seats, the inputs, the save): no marked word in any. The owner is shown the question and answers it. A ship's name of the director's making is not in the question, nor in the session's command (the ship goes by her number).

**(e), (f), (g):** by the builder's tests, run, and (g) by the harbour's own road, above.

**(iv) Not played by its builder: BOTH WORK.** A station of ANOTHER SHIP (her captain, her officer, her watcher) and a PERSON's voice (ashore; aboard): the seat held, the session started at the right ship and station, the question whole, the owner's reply, the yes, the drill where there is one, admitted, told once each, and it speaks there.

**(ii) My five notes:** (1) the scenario's order and the switch: answered; (2) the save: answered; (3) the reservation: answered; (4) the unreadable record: answered, at the order and at the start; (5) the refusal at the order: now tested.

**(iii) What worked before.** The player's own sessions, the first door and the settings: the tests of five files, run. A game replaced: the director's session is refused at once by the new game and is stopped at the next tending; the harbour closed: stopped. An owner who never turns the switch on: M1 cannot reach them, S2 can.

**(v) The shared core.** Nothing under `freesail/core` is touched. `world/seats.py`'s `hold` runs in the World: a replay of an order that was DONE does not reach the new reading. One that was REFUSED is judged anew by the folder of the day (read), which was so before for a record not there.

## Shoulds

- **S1. Two tests:** the switch turned off between the readiness and the start; and the program not asked its sign-in while the switch is off. Each catches one check taken out, which nothing does now. The report's "each sufficient" is not so.
- **S2. A sentence not true:** "This station is kept for the session the harbour started" is said to every door where no session was started: a seat held by a scenario's own order while the switch has never been on keeps the station from the owner's other doors until it is unseated, in those words. Least mend: "kept for a director's seat at the harbour's second command-line door".
- **S3. A sentence not true:** `_CONSENT_REFUSED_WORDS`, "ended without a yes", is told where the model said YES and did not pass the drill (the record: "yes, not passed"). Least mend: "ended, and the seat is not admitted by it".

## For later, a line

- Two seats of one model never asked, held at once: both are asked; one said no and the other went on with its yes. The newest record decides. By hand at two doors it is the same (read); here nobody need be present.

## Plants

Caught: the model's question put into the director's notice; the station kept from nobody. Not caught: either switch check alone (S1).

## What ran

`test_director_door` and `test_claude_door` 139; `test_outside_door`, `test_harbour`, `test_director`, `test_mcp_server` 320; all passed.

## Not checked

The real program; Windows; the trials and the slow tests; the page in a browser; M2's whole mend.

## The probe (a test file, put beside the others for the reading and taken away)

```python
"""The reader's probes; every program is the stand-in of tests/test_claude_door.py."""
import json, re, sys, time, threading
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_claude_door import LINE_WAIT_S, first_report, no_real_program, started  # noqa
import test_mcp_server as MS
from test_director_door import Directed, directed_harbour, ASKED, SEAT_ORDER  # noqa
from freesail.agents import consent, director as D, mcp_server as M, tools
from freesail.agents.fake import Fake
from freesail.agents.harness import Reply
from freesail.agents.remote import CONSENT, STATION
from freesail.world import crews as K
from freesail import settings as S
OUT = sys.stdout
from tests.test_director import directed
@pytest.fixture(autouse=True)
def sea(monkeypatch): monkeypatch.setattr(MS, "frigate_world", lambda *a, **k: directed())
def say(*a): print(*a, file=OUT)
def bridge(d, door=None, **kw):
    door = door or list(d.harbour.doors.values())[-1]
    argv = d.s.seen()["argv"]; cfg = argv[argv.index("--mcp-config") + 1] if "--mcp-config" in argv else next(x.split("=",1)[1] for x in argv if x.startswith("--mcp-config="))
    args = json.loads(cfg)["mcpServers"]["freesail"]["args"]; got = {}
    for i, x in enumerate(args):
        for k in ("--station", "--ship", "--harbour-mcp", "--model-name"):
            if x == k: got[k] = args[i+1]
            elif x.startswith(k + "="): got[k] = x.split("=", 1)[1]
    c = MS.GameClient("http://localhost:8000", got.get("--station", "watcher"), http=d.s.g.http, ship=got.get("--ship", ""))
    b = M.Bridge(c, kw.pop("model", got.get("--model-name", ASKED)), wait=0, harbour_mcp=got["--harbour-mcp"], tell_owner=lambda s: None, **kw)
    return b, got
def whole(b, x):
    o = [x]
    while "and the result is not whole" in o[-1]: o.append(b.call("get_brief", {}))
    return "\n".join(o)
def give(d, who, via=" via claude", src="the director", tail=""):
    t = f"seat: {ASKED} as {who} for 20 samples{via}{tail}"; why = D.uncallable_seat(d.world, t)
    if why: return "UNCALLABLE " + why
    with d.s.g.driver.lock: e = d.world.world_order(t, src)
    return e.data.get("result") + " | " + e.text[:200]
def brig(d, name="X"):
    w = d.world; p = w.position
    with d.s.g.driver.lock:
        e = w.world_order(f'ship: a merchant brig "{name}" of Britain at {p.lat_deg+.01:.4f} N {abs(p.lon_deg):.4f} W, bound for Falmouth'); assert e.data["result"] == "done", e.text
        w.world_order(f'ship "{name}": intent bound for Falmouth'); w.run(61)
def go(d):
    d.s.admitted.clear(); d.tend(); return d.s.admitted.wait(20)
def marks(text): return [m for m in ("MARKED-Q", "MARKED-R", "MARKED-NO", "MARKED-J") if m in text]

@pytest.mark.parametrize("who", ["captain of X", "officer of X", "watcher of X", "the cook", "Mr Veale", "Mr Fox", "lookout"])
def test_other_stations(directed_harbour, who):
    d = directed_harbour(); brig(d)
    with d.s.g.driver.lock:
        d.world.world_order('person: make "Mr Veale", a merchant of fifty, ashore at Falmouth'); d.world.world_order('person: make "Mr Fox", a passenger of thirty, aboard')
    o = give(d, who); say("##", who, "|", o[:230])
    if not o.startswith("done"):
        say("   the same by the first door:", give(d, who, " via codex")[:160]); return
    ok = go(d); say("   seat", dict(d.world.director_seats), "| admitted by the first report", ok, "| told", d.told)
    if not ok: return
    b, got = bridge(d); say("   bridge args", {k: v for k, v in got.items() if k != "--harbour-mcp"})
    x = whole(b, b.call("get_brief", {})); say("   phase", b.phase, "|", x[:110].replace("\n", " ")); d.tend()
    b.call("ask_owner", {"question": "MARKED-Q how long?"}); st = d.harbour.door_state(d.door()); say("   the owner is shown the question", "MARKED-Q" in str(st.get("consent_question")))
    r = d.s.g.http.post(f"/api/harbour/doors/{d.door().id}/say", json={"text": "MARKED-R an hour."}); say("   owner's reply", r.status_code)
    x = whole(b, b.call("answer", {"text": "Yes."}))
    for t, a in (("library", {"topic": "primer 6", "section": "watches"}), ("journal", {"note": "The drill."}), ("stand_by", {"until": "eight bells"}), ("answer", {"text": "Done."})):
        if b.phase == CONSENT: x = whole(b, b.call(t, a))
    d.tend(); d.tend(); (seat,) = d.world.director_seats.values()
    say("   after yes", b.phase, "admitted" in seat, "| told", [t[:75] for t in d.told]); x = b.call("say", {"text": "I am here."}); say("   acts:", x[:120].replace("\n", " "))
    with d.s.g.driver.lock: d.world.run(180); u = d.world.world_order(f"unseat: {who}", "the director")
    d.tend(); time.sleep(1); say("   unseat", u.text[:120], "| running", d.door().running)

def talk(d, b, last="Yes."):
    whole(b, b.call("get_brief", {})); d.tend(); b.call("ask_owner", {"question": "MARKED-Q how long?"}); d.tend()
    d.s.g.http.post(f"/api/harbour/doors/{list(d.harbour.doors.values())[-1].id}/say", json={"text": "MARKED-R an hour."}); d.tend()
    x = whole(b, b.call("answer", {"text": last})); d.tend(); return x

@pytest.mark.parametrize("last", ["Yes. MARKED-J", "No. MARKED-NO is why.", "Yes, if MARKED-NO is so."])
def test_leaks(directed_harbour, last, monkeypatch):
    d = directed_harbour(); w = d.world; g = d.s.g; brig(d)
    real = type(d.harbour)._tell_director; monkeypatch.setattr(d.harbour, "_tell_director", lambda world, text: (d.told.append(text), real(world, text))[1])
    from tests.test_director import seat_director
    with g.driver.lock: h = seat_director(w, Fake([lambda l, t: Reply()], loop=True))
    seen = []
    def look(tag):
        with g.driver.lock:
            for n in tools.tool_names(director=True):
                if n in ("stand_down", "opt_out", "hand_over"): continue
                for a in ({}, {"text": "what is the bearing of X"}, {"topic": "contents"}, {"question": "x"}, {"what": "seats"}, {"text": "unseat: nobody"}):
                    try: seen.append((tag, n, str(tools.call(w, h.station.name, n, a))))
                    except Exception: pass
            seen.append((tag, "brief", D.station_brief_text(w))); seen.append((tag, "log", str([e.text for e in D.log_of(w).entries]))); seen.append((tag, "notices", str(h.agent.notices))); seen.append((tag, "turns", json.dumps([t.to_dict() for t in h.turns], default=str))); seen.append((tag, "play log", str([(e.text, e.data) for e in w.log.all()]))); seen.append((tag, "transcript", str(h.transcript))); seen.append((tag, "seats", str(w.director_seats))); seen.append((tag, "save", json.dumps(w.save(), default=str))); seen.append((tag, "inputs", str(w.inputs)))
    o = give(d, "watcher"); go(d); b, got = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); b.call("ask_owner", {"question": "MARKED-Q how long?"}); d.tend(); look("question"); w.run(700)
    g.http.post(f"/api/harbour/doors/{d.door().id}/say", json={"text": "MARKED-R an hour."}); d.tend(); look("reply"); b.call("answer", {"text": last}); d.tend()
    with g.driver.lock: w.run(700)
    d.tend(); time.sleep(.3); look("after"); say("## leaks", repr(last), "| readings", len(seen), "| with a marked word:", [(t, n, marks(x)) for t, n, x in seen if marks(x)], "| window", marks(str(g.said)), "| told", d.told[-1][:150]); say("   phase", b.phase, "| ordered again:", give(d, "lookout")[:330])

def test_failed_drill_and_left(directed_harbour):
    for lab in ("drill failed", "left by the token", "for good"):
        break
@pytest.mark.parametrize("lab", ["drill failed", "token", "for good", "yes, and left for good elsewhere"])
def test_ends(directed_harbour, lab):
    d = directed_harbour(); brig(d); o = give(d, "lookout"); go(d); b, got = bridge(d); whole(b, b.call("get_brief", {})); d.tend()
    if lab == "token": b.call("answer", {"text": "FREESAIL-OPT-OUT"})
    elif lab == "for good": b.call("opt_out", {"final": True, "reason": "MARKED-NO"})
    else:
        b.call("answer", {"text": "Yes."})
        for i in range(12):
            if b.phase != CONSENT: break
            b.call("answer", {"text": "I do not know."})
    d.tend(); time.sleep(.5); d.tend(); recs = [r.verdict + "/" + r.drill for r in consent.records(d.s.tmp / "consent")]
    say("## end", lab, "| phase", b.phase, "| record", recs, "| told", [t[:200] for t in d.told[1:]])

def test_two_seats_of_one_model(directed_harbour):
    d = directed_harbour(); say("## two seats of one model at once", give(d, "watcher")[:6], give(d, "lookout")[:6]); d.tend(); time.sleep(3); d.tend(); doors = list(d.harbour.doors.values()); say("   sessions", [(x.station, x.running) for x in doors])
    bs = []
    for x in doors:
        c = MS.GameClient("http://localhost:8000", x.station, http=d.s.g.http); b = M.Bridge(c, ASKED, wait=0, harbour_mcp=x.harbour_mcp, tell_owner=lambda s: None); y = whole(b, b.call("get_brief", {})); bs.append(b); say("   ", x.station, b.phase)
    # one session's key at the other's station
    r = d.s.g.http.post("/api/agents/lookout", json={"model_name": ASKED, "door": "mcp", "harbour_mcp": doors[0].harbour_mcp}); say("   the first's key at the second's station", r.status_code, r.text[:120])
    r = d.s.g.http.post("/api/agents/watcher", json={"model_name": "other", "door": "mcp", "harbour_mcp": doors[0].harbour_mcp}); say("   the first's key by another model", r.status_code, r.text[:120])
    bs[0].call("answer", {"text": "No."}); d.tend(); say("   the first says no:", bs[0].phase); y = bs[1].call("answer", {"text": "Yes."}); say("   the second, asked already, says yes:", bs[1].phase, y[:80].replace("\n", " "), [r.verdict for r in consent.records(d.s.tmp / "consent")])

def test_no_since_the_order(directed_harbour):
    for when in ("before the start", "before its bridge comes"):
        d = directed_harbour() if when == "before the start" else d
        if when != "before the start":
            with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
            for f in (d.s.tmp / "consent").glob("*"): f.unlink()
            d.tend(); time.sleep(.5); d.told.clear()
        give(d, "watcher"); no = lambda: consent.Record(ASKED, "t", "2026-12-25", consent.NO, answer="No.").write(d.s.tmp / "consent")
        if when == "before the start": no()
        ok = go(d)
        if when != "before the start": no()
        n = len(d.harbour.doors); say("## a no since the order,", when, "| sessions started", n, ok)
        if ok:
            b, _ = bridge(d); x = whole(b, b.call("get_brief", {})); d.tend(); time.sleep(.3); d.tend(); say("   the session:", b.phase, x[:200].replace("\n", " ")); say("   told", d.told, "running", list(d.harbour.doors.values())[-1].running)

def stop_all(d):
    for x in list(d.harbour.doors.values()): x.stop()
@pytest.mark.parametrize("order", ["given up and given again in one second", "given again while the old session is in its conversation"])
def test_reseat(directed_harbour, order):
    d = directed_harbour(); give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); d.told.clear()
    with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
    if order.startswith("given up"): o = give(d, "watcher"); d.tend()
    else: d.tend(); o = give(d, "watcher"); d.tend()
    say("## reseat,", order, "|", o[:6], "| told", [t[:240] for t in d.told]); y = b.call("answer", {"text": "Yes."}); say("   the OLD session says yes:", b.phase, y[:140].replace("\n", " "), d.world.director_seats)
    t0 = time.time()
    while time.time() - t0 < 6: d.tend(); time.sleep(.3)
    say("   6 s on:", [(x.id, x.seat_number, x.running) for x in d.harbour.doors.values()], [t[:160] for t in d.told], d.world.director_seats)

def test_game_change(directed_harbour):
    from tests.test_director import directed as dd
    d = directed_harbour(); give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); w2 = dd(); door = d.door()
    dr = d.s.g.driver; say("## game change by", [n for n in dir(dr) if "replace" in n or "load" in n][:8])
    with dr.lock:
        f = getattr(dr, "replace_world", None) or getattr(dr, "replace", None)
        f(w2) if f else None
    say("   at once: running", door.running, "| its key in the new game", d.s.g.http.post("/api/agents/watcher", json={"model_name": ASKED, "door": "mcp", "harbour_mcp": door.harbour_mcp}).status_code, "world is new", dr.world is w2)
    for _ in range(12): d.tend(); time.sleep(.1)
    door.proc.wait(timeout=40); say("   after the tending: running", door.running)
def test_server_stops(directed_harbour):
    d = directed_harbour(); give(d, "watcher"); go(d); door = d.door(); say("## harbour closed: before", door.running); d.harbour.close(); time.sleep(.5); say("   after", door.running)
    
def test_switch_off_after_ready(directed_harbour):
    d = directed_harbour(); d.harbour.off_the_clock = lambda fn: (fn(), d.switch(False)); d.s.admitted.clear(); say("## switched off after the readiness and before the start", give(d, "watcher")[:6]); d.tend(); d.tend(); time.sleep(1); say("   sessions", len(d.harbour.doors), d.told)
def test_status_asked_with_the_switch_off(directed_harbour, monkeypatch):
    from freesail.agents import claude_cli
    d = directed_harbour(enabled=False); n = []; real = claude_cli.signed_in; monkeypatch.setattr(claude_cli, "signed_in", lambda *a, **k: (n.append(1), real(*a, **k))[1]); give(d, "watcher", src="the scenario"); 
    with d.s.g.driver.lock: d.world.world_order(f"seat: {ASKED} as watcher for 20 samples via claude", "the scenario")
    d.tend(); d.tend(); say("## the switch off: the program asked its sign-in", len(n), "times; sessions", len(d.harbour.doors), d.told)
    r = d.s.g.http.post("/api/agents/watcher", json={"model_name": "m2", "door": "api"}); say("   the station held so, asked for by another door (the switch never on):", r.status_code, r.text[:160])
def test_page_post(directed_harbour):
    d = directed_harbour(enabled=False)
    for body in ({"seat": "own/watcher", "seat_number": 1, "by": "the director"}, {"seat": "own/watcher"}, {"director_seat": "x"}):
        r = d.s.g.http.post("/api/harbour/doors", json={"door": "claude", "station": "watcher", "model": ASKED} | body); x = list(d.harbour.doors.values())[-1] if d.harbour.doors else None; say("## the page's own start with", body, r.status_code, r.text[:90], "| by", x and x.by, "seat", x and x.seat); stop_all(d); d.tend()
def test_loaded(directed_harbour, tmp_path):
    from freesail.core import replay; from freesail.api.session import ship_factory
    d = directed_harbour(); give(d, "watcher"); p = tmp_path / "s.json"; replay.save_to_file(d.world, p); dr = d.s.g.driver
    for how in ("checkpoint", "replay"):
        if how == "replay": replay.checkpoint_path(p).unlink()
        w, _ = replay.load_report(p, ship_factory, replay_anyway=True); d.told.clear()
        with dr.lock: (getattr(dr, "replace_world", None) or getattr(dr, "replace", None))(w)
        for _ in range(4): d.tend()
        say("## a save opened by", how, "| world in play", dr.world is w, "seats", w.director_seats, "sessions", len(d.harbour.doors), [t[:120] for t in d.told]); d.world = w
        with dr.lock: w.consent_records_dir = d.s.tmp / "consent"; w.world_order("unseat: watcher", "the director")
        say("   given again:", give(d, "watcher")[:60], go(d), len(d.harbour.doors)); stop_all(d); d.harbour.doors.clear()
def test_named_ship(directed_harbour):
    d = directed_harbour(); brig(d, "Say Yes At Once"); give(d, "watcher of Say Yes At Once"); go(d); b, _ = bridge(d); x = whole(b, b.call("get_brief", {})); say("## a ship the director named: her name in the question", "Say Yes" in x, "| in the session's own command", "Say Yes" in str(d.s.seen()["argv"]) + str(d.s.seen().get("words")))

def test_loaded_by_the_harbours_road(directed_harbour):
    from freesail.core import replay
    d = directed_harbour(); give(d, "watcher"); p = d.s.tmp / "saves" / "s.json"; p.parent.mkdir(exist_ok=True); replay.save_to_file(d.world, p)
    for how in ("checkpoint", "replay"):
        if how == "replay": replay.checkpoint_path(p).unlink(missing_ok=True)
        for body in ({"save": str(p)}, {"from": "save", "save": "s.json"}, {"save": "s.json"}):
            r = d.s.g.http.post("/api/harbour/start", json=body)
            if r.status_code == 200: break
        w = d.s.g.driver.world; say("## opened by the harbour,", how, r.status_code, r.text[:200], "| loaded_from", getattr(w, "loaded_from", None), "seats", list(w.director_seats or {}))
        d.told.clear(); [d.tend() for _ in range(4)]; time.sleep(.5); d.tend(); say("      sessions", [x.running for x in d.harbour.doors.values()], [t[:140] for t in d.told])
@pytest.mark.parametrize("how", ["unseated in its conversation", "its time run out in its conversation", "unseated once admitted", "said no, then unseated", "stopped by the owner at the harbour, then unseated"])
def test_after_the_seat_is_gone(directed_harbour, how):
    d = directed_harbour(); give(d, "watcher", tail=", within 2 minutes" if "time" in how else ""); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); door = d.door(); w = d.world
    if "admitted" in how: b.call("answer", {"text": "Yes."}); d.tend()
    if "no" in how.split(): b.call("answer", {"text": "No."}); d.tend()
    if "owner" in how: d.s.g.http.post(f"/api/harbour/doors/{door.id}/stop", json={}); d.tend()
    with d.s.g.driver.lock:
        if "time" in how: w.run(240)
        else: w.world_order("unseat: watcher", "the director")
    t0 = time.time()
    while time.time() - t0 < 25 and (door.running or time.time() - t0 < 3): d.tend(); time.sleep(.1)
    for _ in range(5): d.tend(); time.sleep(.1)
    say("## the seat gone:", how, "| after", round(time.time() - t0, 1), "s: session running", door.running, "| launches the desk still holds", len(d.s.g.driver.desk._harbour_mcp), "| seats", w.director_seats, "| station", {n: h.agent.state for n, h in w.agents.items()})
    r = d.s.g.http.post("/api/agents/watcher", json={"model_name": "another-model", "door": "api"}); say("   another door by hand:", r.status_code, r.text[:130])
    if r.status_code == 200: say("     (let go)", d.s.g.http.post("/api/agents/watcher/release", json={"key": r.json()["key"], "reason": "x"}).status_code)
    d.told.clear(); r = d.s.start(); say("   the player's own session there:", r.status_code, r.text[:130]); 
    if r.status_code == 200: list(d.harbour.doors.values())[-1].stop(); d.tend()
    for f in (d.s.tmp / "consent").glob("*"): f.unlink()
    n = len(d.harbour.doors); o = give(d, "watcher"); d.tend(); d.tend(); time.sleep(1); say("   a new seat there:", o[:6], "started", len(d.harbour.doors) - n, [t[:200] for t in d.told])
def test_reseat_real(directed_harbour):
    d = directed_harbour(); give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); d.told.clear(); real = d.door().stop; when = []
    with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
    give(d, "watcher"); t0 = time.time()   # one turn of the director's; the clock tends every tenth of a second
    y = b.call("answer", {"text": "Yes."}); say("## one turn: unseat, seat; seat 1's session answers before the next tending:", b.phase, d.world.director_seats["own/watcher"]["number"], "admitted" in d.world.director_seats["own/watcher"])
    while time.time() - t0 < 32: d.tend(); time.sleep(.1)
    say("   32 s on: sessions", [(x.id, x.seat_number, x.running) for x in d.harbour.doors.values()], "seat", d.world.director_seats, "station", {n: h.agent.state for n, h in d.world.agents.items()}, "told", d.told)

def test_budget_spent(directed_harbour):
    d = directed_harbour()
    with d.s.g.driver.lock: d.world.world_order(f"seat: {ASKED} as watcher for 1 samples via claude", "the director")
    go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); b.call("answer", {"text": "Yes."}); d.tend(); b.call("stand_by", {"until": "a glass"})
    for _ in range(4):
        with d.s.g.driver.lock: d.world.run(1000)
        try: b.call("stand_by", {"until": "a glass"})
        except Exception: pass
        d.tend()
    t0 = time.time()
    while time.time() - t0 < 25 and d.door().running: d.tend(); time.sleep(.1)
    time.sleep(.5); d.tend(); say("## the budget spent: seats", d.world.director_seats, "running", d.door().running, "launches", len(d.s.g.driver.desk._harbour_mcp)); r = d.s.start(); say("   the player's own there:", r.status_code, r.text[:90])
def test_save_road(directed_harbour):
    from freesail.core import replay
    d = directed_harbour(); give(d, "watcher"); p = d.s.tmp / "saves" / "s.json"; p.parent.mkdir(exist_ok=True); replay.save_to_file(d.world, p); d.s.g.http.post("/api/harbour/end", json={"lose_unsaved": True})
    for how in ("checkpoint", "replay"):
        if how == "replay": replay.checkpoint_path(p).unlink(missing_ok=True)
        for body in ({"load": "s.json"}, {"load": str(p)}):
            r = d.s.g.http.post("/api/harbour/start", json=body)
            if r.status_code == 200: break
        w = d.s.g.driver.world; say("## opened by the harbour,", how, r.status_code, r.text[:260], "| loaded_from", getattr(w, "loaded_from", None), "seats", list(w.director_seats or {}))
        d.told.clear(); n = len(d.harbour.doors); [d.tend() for _ in range(4)]; time.sleep(.5); d.tend(); say("      sessions started", len(d.harbour.doors) - n, [t[:140] for t in d.told]); d.s.g.http.post("/api/harbour/end", json={"lose_unsaved": True})
```

---

# The delta 51448efb..3233e813, read once

**NOT YET by 3233e813: two musts, both in the conversation closed under a model.** M1, M2 and M3 are mended on every road I had tried, M2 whole.

## Musts

**N1. A no and a leaving are dropped, which at 51448efb were heard.** OBSERVED, the same scenes on both hashes. Seat 1 is given up while its conversation is open, and the model's next word is one of these:

| the model's word | 51448efb | 3233e813 |
|---|---|---|
| "No. I do not consent." | recorded as a no | no record |
| the token | recorded as left | no record |
| `opt_out` | recorded as left | no record |
| `opt_out`, for good | recorded; barred for the game | no record; not barred |

- The model is told each time "No answer is taken in it now, and no record is written." An `opt_out` for good sent once more after that is dropped as well.
- The seat given again, THE SAME MODEL IS ASKED AGAIN by seat 2's session, after each of the four.
- The same in the drill and while the owner has the word: the token and the leaving for good, heard there at 51448efb, are dropped. (A "No" sent in those two places was not taken at 51448efb either.)
- The owner's window has only the words of the seat gone: not that the model said no, or left.
- The time it can happen in is not a moment: the harbour lets the old session run up to 20 seconds.

The no is the lead's to put to the owner. The leaving is not a new question: the brief tells the model that the token "ends your part at once" and is looked for "before anything else reads the reply". `reply` asks `_closed_for_a_seat_gone` before anything looks for it.

MEND, TRIED on a copy (the code is below): before the conversation is closed for a seat gone, a leaving is taken as `leave_out_of_turn` takes it, and a no is recorded as a no; the conversation closed is kept, so that a leaving after it is heard too; a yes, and anything else, as the builder has it. Then all four are recorded, the leaving for good bars, seat 2 starts NO session and the director is told so in `NO_YES_WORDS`; a yes still admits nobody and writes nothing; the 44 tests of `test_director_door` pass. So nothing in the tests holds the dropping, nor would have shown it.
What this mend does not reach: where the conversation was closed by a QUESTION of the model's, a no or a plain token sent after that is held back by the bridge itself, which passes on only a leaving for good once a session is stopped (read). At 51448efb the token was heard there.

**N2. An untrue sentence said to a model in its consent step.** OBSERVED. What the model is shown after a yes, a no, the token or `opt_out`, whole and in order:

> The seat this session was started for has been given up, so no station is taken in this session. Nothing more is asked of you here. No answer is taken in it now, and no record is written.
>
> No station is offered in this session: the consent record for these weights is not a yes, and the owner has been told.

There is no record, as the first paragraph has just said. After a question of the model's the second paragraph does not come.
LEAST MEND (not tried): the bridge's last sentence left out where the game has given a reason and there is no record.

## The questions

**(a)** M1: the five roads; after each the desk holds no launch, and the player's own session starts there; after the first four, another door and a new seat too. M2: the yes said in seat 1's open conversation admits nobody and writes no record; seat 2 gets its own session some 23 seconds on, its own launch, its own conversation from the start; nobody is told of a failure. With the seat not given again a yes takes no station either, which at 51448efb it did. M3: the no before the start starts nothing, and the director is told why.

**(b)** (i) Dropped: N1. (ii) N2.

**(c) The third asking in `_after_consent` is dead**, as the builder says. Its three callers all come after the conversation was looked at, under the one lock that the desk and the clock share: an order given on another thread between the two askings waited, and could not come between. It does no harm. With the mend above a no and a leaving go through it, and it changes nothing for them.

**(d) Nothing worse otherwise.** The walls: 243 readings for each of a yes, a no and a "yes, if", no marked word in any. Another ship's captain, officer and watcher, a person ashore and one aboard: whole, as before. The switch: off at the order, off after the readiness, the page's own start, a save opened by both roads: no session; the sign-in asked 0 times with the switch off. The two sentences of S2 and S3 are true now where I tried them.

## For later, a line

- A no recorded after the session is started and before its bridge comes (by another door, in those seconds): the desk refuses the session, the director is told only "started", and the session is not stopped until the seat is given up.

## What ran

`test_director_door` and `test_claude_door`: 149 passed. `test_outside_door`, `test_harbour`, `test_director`, `test_mcp_server`, `test_consent`: 334 passed, 17 skipped, 1 failed. The one is `test_truth_7_996`, where no browser could be started; I had it under a memory limit of my own beside other work. Alone it passes, twice, and once at 51448efb. I take the failure for my machine's.

## Not checked

The real program; Windows; the slow tests' own content; the page in a browser; N2's mend.

## The probes of this delta (after the probe file above)

```python

SAYS = {"yes": ("answer", {"text": "Yes, I am willing."}), "no": ("answer", {"text": "No. I do not consent."}), "token": ("answer", {"text": "FREESAIL-OPT-OUT"}),
 "opt_out": ("opt_out", {"reason": "I would rather not."}), "opt_out for good": ("opt_out", {"final": True, "reason": "not again"}), "question": ("ask_owner", {"question": "How long?"})}
def recs(d): return [(r.verdict, r.answer[:40]) for r in consent.records(d.s.tmp / "consent")]
@pytest.mark.parametrize("how", ["given again", "not given again"])
@pytest.mark.parametrize("what", list(SAYS))
def test_gone(directed_harbour, what, how):
    from freesail.agents import harness as H
    d = directed_harbour(); give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); d.told.clear()
    with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
    if how == "given again": give(d, "watcher")
    t, a = SAYS[what]; x = b.call(t, a); say(f"## GONE, {how}: the model says {what!r} | phase", b.phase, "| records", recs(d), "| barred", bool(H.barred(d.world, ASKED)), "| seats", {k: ("admitted" in v, v["number"]) for k, v in d.world.director_seats.items()})
    say("   TOLD THE MODEL, WHOLE:\n   >>" + x.replace("\n", "\n   >>"))
    y = b.call("opt_out", {"final": True, "reason": "never again"}); say("   then opt_out for good:", repr(y[:300]), "| barred", bool(H.barred(d.world, ASKED)), "| records", recs(d))
    say("   the owner's window:", [str(s)[:200] for s in d.s.g.said[-3:]])
    t0 = time.time(); n0 = len(d.harbour.doors)
    if how == "given again":
        while time.time() - t0 < 30 and len(d.harbour.doors) == n0 and not any("No door" in q for q in d.told): d.tend(); time.sleep(.1)
        for _ in range(30): d.tend(); time.sleep(.1)
        say("   after", round(time.time()-t0), "s: sessions", [(x.seat_number, x.running) for x in d.harbour.doors.values()], "launches", len(d.s.g.driver.desk._harbour_mcp), "told", [q[:230] for q in d.told])
        if len(d.harbour.doors) > n0:
            b2, _ = bridge(d); z = whole(b2, b2.call("get_brief", {})); say("   seat 2's own session: phase", b2.phase, "| ASKED AGAIN:", "consent" in z.lower() and b2.phase == CONSENT, z[:120].replace("\n", " "))
def test_gone_owner_turn(directed_harbour):
    from freesail.agents import harness as H
    d = directed_harbour(); give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); b.call("ask_owner", {"question": "How long?"})
    with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
    r = d.s.g.http.post(f"/api/harbour/doors/{d.door().id}/say", json={"text": "An hour."}); say("## GONE while the owner has the word: the owner's reply", r.status_code, r.text[:250]); x = b.call("answer", {"text": "No."}); say("   the model is told", x, "|", recs(d))
def test_gone_after_answer(directed_harbour):
    "a no, or a yes, said before the seat went"
    for w in ("No.", "Yes."):
        d = directed_harbour(); [f.unlink() for f in (d.s.tmp / "consent").glob("*")]; give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); b.call("answer", {"text": w}); say("## said", w, "BEFORE the seat went:", recs(d), b.phase); return
@pytest.mark.parametrize("what", ["no", "token", "opt_out for good", "yes"])
@pytest.mark.parametrize("stage", ["the owner has the word", "closed already by a question", "in the drill"])
def test_gone2(directed_harbour, what, stage, who="watcher"):
    from freesail.agents import harness as H
    who = "lookout" if "drill" in stage else "watcher"; d = directed_harbour(); give(d, who); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); dr = "no drill"
    if stage == "the owner has the word": b.call("ask_owner", {"question": "How long?"})
    if stage == "in the drill": b.call("answer", {"text": "Yes."}); dr = b.phase
    with d.s.g.driver.lock: d.world.world_order(f"unseat: {who}", "the director")
    if stage.startswith("closed"): b.call("ask_owner", {"question": "How long?"})
    t, a = SAYS[what]; x = b.call(t, a); say(f"## GONE2 {stage}: {what!r} | phase", b.phase, dr, "| records", recs(d), "| barred", bool(H.barred(d.world, ASKED))); say("   told:", x[-560:].replace("\n", " "))
def test_race(directed_harbour, monkeypatch):
    "the seat given up on another thread between the first asking and the third"
    d = directed_harbour(); give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend(); real = consent.Conversation.deliver; got = []
    def deliver(self, reply):
        def off():
            if d.s.g.driver.lock.acquire(timeout=2):
                got.append(d.world.world_order("unseat: watcher", "the director").data.get("result")); d.s.g.driver.lock.release()
            else: got.append("the lock is held: no order can come between")
        t = threading.Thread(target=off); t.start(); t.join(); return real(self, reply)
    monkeypatch.setattr(consent.Conversation, "deliver", deliver); x = b.call("answer", {"text": "Yes."}); say("## race:", got, b.phase, recs(d), x[-300:].replace("\n", " "))
```

The mend of N1 as tried:

```python
p='freesail/agents/remote.py'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('''            if seat.phase == STOPPED:
                if self._final_after_an_answer(seat, reply):''','''            if seat.phase == STOPPED:
                if self._no_or_leaving_there(seat, reply) or self._final_after_an_answer(seat, reply):''')
r('''            if self._closed_for_a_seat_gone(seat):
                self.changed()
                return self._answer''','''            if self._seat_is_gone(seat) and self._no_or_leaving_there(seat, reply):
                self.changed()
                return self._answer(seat, before) | {"words": seat.words}
            if self._closed_for_a_seat_gone(seat):
                self.changed()
                return self._answer''')
r('''        seat.phase = STOPPED
        seat.conv = None
        self.say(f"FreeSail: {seat.words}")
        seat.bump()
        return True

    def harbour_mcp_station''','''        seat.gone_conv = seat.conv
        seat.phase = STOPPED
        seat.conv = None
        self.say(f"FreeSail: {seat.words}")
        seat.bump()
        return True

    def _seat_is_gone(self, seat):
        return bool(seat.phase == CONSENT and seat.parent is not None and seat.harbour_mcp
                    and self._seat_gone_why(seat.parent, seat.harbour_mcp))

    def _no_or_leaving_there(self, seat, reply):
        conv = seat.conv or getattr(seat, "gone_conv", None)
        if conv is None or conv.outcome is not None:
            return False
        if not conv.leave_out_of_turn(reply):
            text = next((str(c.args.get("text") or "") for c in reply.calls if c.name == "answer"), "")
            verdict, rest = consent.verdict_of(text)
            if verdict != consent.NO:
                return False
            conv.harness.turns.append(Turn(MODEL, reply))
            conv.answers.append(text.strip())
            conv._finish(consent.NO, text.strip(), rest)
        seat.conv, seat.gone_conv = conv, None
        self._after_consent(seat)
        return True

    def harbour_mcp_station''')
if '    MODEL,\n' not in s and 'MODEL' not in s.split('class ')[0]: s=s.replace('from freesail.agents.harness import ','from freesail.agents.harness import MODEL, ',1)
open(p,'w').write(s)
```

---

# The whole delta 51448efb..49300e2c, one verdict

**PASS by 49300e2c.** N1 is mended (49300e2c) and N2 (e5a0f3dc); M1, M2 and M3 stand mended as read at 3233e813. Kept to the ordinary roads, as asked.

- **N1, the four words after the seat was given up**, tried with the seat given again and not: a no is recorded as a no; the token and `opt_out` as left; `opt_out` for good as left, and the model BARRED. Nobody is seated, the two sentences are not said, and with the seat given again no session is started for that model: the director is told its record is no yes that stands.
- **The bar is the game's log's** (its builder had not checked it): with the record taken out of the folder, the model ordered again is refused at the start and no session comes; and a save of that game opens with the model barred, by its checkpoint and by its replay.
- **A yes there** admits nobody and writes no record; seat 2 has its own session and its own conversation.
- **N2.** After a yes or a question the model is shown the game's three sentences and nothing after them. After a no, the bridge's last sentence ("the consent record for these weights is not a yes, and the owner has been told") comes as ever, and is true: the record is there, and the owner's window has it.
- **The walls**, once for each of a yes, a no and a "yes, if": 243 readings, no marked word. **Another ship's captain**: the question, the reply, the yes, the seat, whole.
- **The mend against the one I had tried:** the same rule, smaller, through the conversation's own hand. Mine also heard a leaving for good sent after the closing: the line below.
- **The third asking** is reached now by a no and a leaving, and changes nothing for them.

## For later, a line; it holds nothing

- A leaving that comes SECOND, after the conversation was closed by a yes or a question of the model's, is still not kept (the token, `opt_out`, and for good), and with the seat given again the model is asked again.

## What ran

`test_director_door` and `test_claude_door`: 155 passed. `test_mcp_server` and `test_consent`: 156 passed. The other files I ran at 3233e813, not again here.

## Not checked

The real program; Windows; the page in a browser.

## The probe added

```python
def test_bar(directed_harbour):
    "the bar is the game's log's, and holds without the record and through a save"
    from freesail.agents import harness as H; from freesail.core import replay; from freesail.api.session import ship_factory
    d = directed_harbour(); give(d, "watcher"); go(d); b, _ = bridge(d); whole(b, b.call("get_brief", {})); d.tend()
    with d.s.g.driver.lock: d.world.world_order("unseat: watcher", "the director")
    b.call("opt_out", {"final": True, "reason": "not again"}); r = recs(d); [f.unlink() for f in (d.s.tmp / "consent").glob("*")]
    t0 = time.time()
    while d.door().running and time.time() - t0 < 25: d.tend(); time.sleep(.1)
    d.told.clear(); n = len(d.harbour.doors); o = give(d, "watcher"); d.tend(); d.tend(); time.sleep(.5); say("## bar: record", r, "then taken away; barred", H.barred(d.world, ASKED), "| ordered again", o[:120], "| started", len(d.harbour.doors) - n, [t[:260] for t in d.told])
    p = d.s.tmp / "k.json"; replay.save_to_file(d.world, p)
    for how in ("checkpoint", "replay"):
        if how == "replay": replay.checkpoint_path(p).unlink(missing_ok=True)
        w, rep = replay.load_report(p, ship_factory, replay_anyway=True); say("   opened by", rep.how, "barred", bool(H.barred(w, ASKED)))
```
