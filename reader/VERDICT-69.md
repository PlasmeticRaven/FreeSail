# Verdict 69: carried fault 605's mend (becf3332d), the seated side

**becf3332daa8660379ec44c418c3434119e632a0: PASS, to be merged WITH package 152's tip or after it. The seated side is
as it was. Alone on the trunk it leaves one road on which play is still lost; 152's tip closes that road.**

Played on becf3332d, on the third merge 3b8de5d7b, and on the two joined (becf3332d with 8c9ded9f8). Python 3.11. The
server's own Ctrl-C handling, with a stand-in for the web server; every model a stand-in.

## OBSERVED: what a Ctrl-C does, with 300 seconds and more of play unsaved

| Who is there | The trunk | Here |
|---|---|---|
| seated at the bridge, silent | asked; saved once, stood down | the same |
| seated, and writes its last note | the note is in the save, before the stand-down | the same |
| a second Ctrl-C in the last words | ends at once; saved once | the same |
| seated and PAUSED | not asked; **nothing saved** | not asked; saved once, its station as it was, paused |
| KEPT (its client gone), play since | **nothing saved** | saved once, the station still its own |
| at the API's door, or the runner's | not asked; **nothing saved** | saved once, its station as it was |
| left for good earlier, play since | **nothing saved** | saved once; that save opened refuses the model |
| nobody, two Ctrl-C at once | **nothing saved** | saved once, and waited for |
| nobody, the game stopped by a fault part-way | **nothing saved** | saved once, as it stood before the fault; it opens |

- **Never twice, and never into two files.** Closing the harbour after it writes no second save.
- **Each save opens** with the log as played.
- **The owner's three sentences** and who is asked them are untouched (READ: the change is beside them).
- **"Nobody to ask" is true** of one that left for good, and of each of the others: the trunk asks none of them either.

## The road that is still open on the trunk alone

A model is seated; the owner begins another game in its place at the harbour, and plays on. At the Ctrl-C the station of
the game that is OVER is told, waited for, and that game saved. **The game in play is not saved, and nothing says so.**
OBSERVED with 240 seconds of play. The same on the trunk; so it is no worse, but the claim is not true there. With
8c9ded9f8 joined the old station is not asked, and the game in play is saved: OBSERVED. So: with 152, or after it. If it
is to go first, `keep_what_is_unsaved` is to be called whether or not any station was asked.

## The joins

- **With 152's tip (played):** merges with no conflict. The table above is the same. A station that is stood down has
  its journal in 152's words ("The game was closed.").
- **With 148's 76f915597 (READ):** they agree in `server.py`. A station being asked for the director's stand-down counts
  as asked, so the exit's own road is taken. In the tenth of a second between its last word and the order, it is not
  counted: the game is then saved with the seat still held and the order not given.
- **152 with 148 do not merge cleanly:** two conflicts, in `remote.py` (the desk's fields) and `harbour.py`
  (`stop_door`, where both sides add). Both are of place and not of sense, as I read them.

## Edges

- After a station's own save (a leaving, say) with nothing played since, the exit saves again: the same file, byte for
  byte, and a line says so. The driver does not know of a station's save. Harmless.
- An order given in the game's first second, with the clock not yet run, is not saved and nothing is said.

## What ran

Slow tests in, none failed: **237** here (last_word, harbour, kept_seat), and **375** on the join with 152 (last_word,
game_replaced, session_kept).

## Not checked

A real server and a real Ctrl-C (player A's). A terminal closed or a terminate, which the change does not claim. Linux's
run but by the lead's word.

## Probe

`ctrl_c` runs the server's own handling of the first and second Ctrl-C; `rep` counts the files and opens the last.

```python
import signal, uvicorn, io, contextlib
from types import SimpleNamespace as NS
from freesail.ui import server as SV
from freesail.agents.remote import Reply
from freesail.agents.model import ToolCall
H0=uvicorn.Server.handle_exit
SV.LAST_WORDS_WAIT_S=0.6
def ctrl_c(g,times=1,gap=0.2,during=None):
    uvicorn.Server.handle_exit=lambda server,sig,f: setattr(server,"should_exit",True)
    sv=NS(should_exit=False); out=io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        with SV._last_words_first(NS(state=NS(driver=g.driver))):
            for i in range(times):
                uvicorn.Server.handle_exit(sv,signal.SIGINT,None); time.sleep(gap)
                if during and i==0: during()
            for _ in range(200):
                if sv.should_exit: break
                time.sleep(0.05)
    uvicorn.Server.handle_exit=H0
    return [x for x in out.getvalue().splitlines() if x.strip()]
def files(g): return sorted((g.tmp/"saves").glob("*.json"),key=lambda x:x.stat().st_mtime)
def rep(label,g,f0,lines,harb=True):
    n=[x for x in files(g) if x not in f0]
    if harb: g.http.app.state.harbour.close()
    n2=[x for x in files(g) if x not in f0]
    print(f"{label} | files {len(n)}, after the harbour closed {len(n2)} | unsaved {bool(g.driver.unsaved())} | terminal: {[l[:140] for l in lines]} | desk says: {[x[:120] for x in g.said[-2:]]}")
    if n2:
        from freesail.core import replay
        try:
            w,r=replay.load_report(str(n2[-1]),ship_factory); h=w.agents.get(OFFICER); print("    opened:",r.how,"tick",w.clock.tick,"of",g.driver.world.clock.tick,"| officer",None if h is None else (h.agent.released,h.agent.paused is not None and bool(h.agent.paused),h.agent.has_deck),"| journal",[e.text[:50] for e in h.journal.entries][-2:] if h else "","| log same",w.log.digest()==g.driver.world.log.digest())
        except Exception as e: print("    OPEN FAILS",repr(e)[:200])
def played(): s=S0(); s.g.driver.tick(300); return s
s=played(); f=files(s.g); rep("seated, standing by, silent",s.g,f,ctrl_c(s.g))
s=played(); f=files(s.g); s.b.wait=0.0
def says(): 
    s.b.wait=3.0; R_=[s.b.serve("stand_by",{"until":"eight bells"})[:110]]; 
    if "exit" not in R_[0]: R_.append(s.b.serve("stand_by",{"until":"eight bells"})[:110])
    R_.append(s.b.serve("journal",{"note":"MY LAST NOTE"})[:80]); R_.append(s.b.serve("stand_by",{"until":"eight bells"})[:110]); print("   CHAT:",R_)
SV.LAST_WORDS_WAIT_S=15; rep("seated, writes its last note",s.g,f,ctrl_c(s.g,during=says)); SV.LAST_WORDS_WAIT_S=0.6
s=played(); f=files(s.g); SV.LAST_WORDS_WAIT_S=20; rep("seated, a second Ctrl-C in the last words",s.g,f,ctrl_c(s.g,times=2,gap=0.4)); SV.LAST_WORDS_WAIT_S=0.6
s=played(); s.g.world.submit(f"pause the {OFFICER}"); s.g.world.tick(); print("   paused:",s.h.agent.paused); f=files(s.g); rep("seated and PAUSED",s.g,f,ctrl_c(s.g))
s=played(); s.b.close(); s.g.driver.tick(200); f=files(s.g); rep("KEPT (its client gone), play since",s.g,f,ctrl_c(s.g))
s=played(); s.b.serve("opt_out",{"reason":"Enough.","final":True}); f=files(s.g); rep("left for good, nothing since",s.g,f,ctrl_c(s.g))
s=played(); s.b.serve("opt_out",{"reason":"Enough.","final":True}); s.g.driver.tick(200); f=files(s.g); l=ctrl_c(s.g); rep("left for good, play since",s.g,f,l,harb=False); openit(s.g,files(s.g)[-1]); nb,x=at(s.g,"officer"); print("    its save opened, the same model asks:",nb.phase,one(x,120))
for door in ("api","runner"):
    g=Game(pathlib.Path(tempfile.mkdtemp())); consent.Record(WEIGHTS,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(g.tmp/"consent"); c=GameClient("http://localhost:8000","officer",http=g.http); c.station(WEIGHTS,door); g.driver.tick(300); f=files(g); rep(f"seated at the {door} door",g,f,ctrl_c(g))
s=S0(); s.b.serve("stand_down",{"note":"x"}); s.g.driver.tick(100); f=files(s.g); rep("two Ctrl-C with nobody seated",s.g,f,ctrl_c(s.g,times=2,gap=0.0))
g=Game(pathlib.Path(tempfile.mkdtemp())); g.world.submit("tack ship"); rep("nobody, an order at the game's first second",g,[],ctrl_c(g))
g=Game(pathlib.Path(tempfile.mkdtemp())); g.driver.tick(100)
def bad(*a,**k): raise RuntimeError("a fault of the test")
k_=[x for x in ("step","tick") if hasattr(type(g.world),x)]; sea=g.world.__class__.tick; g.world.__class__.tick=bad
try: g.driver.tick(5)
except Exception as e: print("raised",repr(e)[:80])
g.world.__class__.tick=sea; print("  stopped by a fault:",str(g.driver._stopped())[:80]); f=files(g); rep("nobody, the game stopped by a fault",g,f,ctrl_c(g))
```
