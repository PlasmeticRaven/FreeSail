# Verdict 63: package 152's successor (a1133bbe6)

**a1133bbe6ab48e86d60ceb422fc68f43be1958e9: PASS. Both halves of Verdict 61's must are mended: a word to
leave is heard and written in the game it was said of, at every door I tried. Carried fault 593, ruled a
must already and not held against this hash, is WIDER than its report says: it needs no restart.**

Read from ff92f0217 and against the trunk's second merge, 24bb47386. Python 3.11. Every model is a
stand-in; no program of any maker was started.

## What is right (OBSERVED, by my own probes)

- **API door and runner.** The turn is open, the game is ended or another is begun, and the answer comes
  with the token or `opt_out` for good: heard, in that game's log, in its save, the owner told. As on the trunk.
- **Chat door, game ended.** A leaving as the first call, or after the notice: written in the save. That save
  opened after it: one gone for good is refused; one gone plainly or by the token is asked its consent, and
  has no deck.
- **Nobody is seated or briefed by leaving.** Twelve ways for a station to end, with four things that follow
  (another game; ended; ended and another begun; ended and its save opened), every kind of call after: no one
  who had left was seated. Likewise 20 scenes of a session the harbour started and 16 of the API door and
  the runner.
- **The notice comes first, then the ordinary gate.** 24 cases: a no or a conditional answer ends the
  session; a yes of another model's, or of one with a near name, or with no drill, or to an older brief, or no
  answer at all, has the question asked. Nobody was seated past it.
- **`hand_over` is no leaving:** the model is at its station still.
- **The line beyond the trunk** (`stand_down` after the owner's exit): what was held over is ended by it. The
  words are plain and true. I find no fault with it.
- **Saves** of the trunk and of ff92f0217 open here, and replay by transcript, by acts and by checkpoint with
  the log as played.
- **The owner's sentences and the brief:** the same digest on the trunk and here. The change touches no file of
  `docs/agents/consent/`, nor `docs/agents/ConsentBrief.md`.

## Carried fault 593, as it stands on this hash (for the reading of its small hash)

Eight scenes on each road: `opt_out` for good, a plain one, the token, `stand_down`; each at once, and each
after the model was told. All eight are alike on each road.

| The game is ended with the model at its station, and its save opened, then the model leaves | The leaving | A NEW program of the same model, here | The same, on the trunk |
|---|---|---|---|
| **in the same program of the game** (not in the report) | written in the closed game alone; the model is told "you are not seated again in this game" | **seated, not asked, with the deck it held** | seated, not asked, without the deck |
| **the program started again from that save** | written in no game, and the model is told so | **seated, not asked, with the deck** | without the deck |

On the first road the desk still knows the old seat by its key, so the leaving goes to the game that was
closed. The game in play is a copy opened from the save before, and is told nothing.

**What the mend needs:** the digest of the key is to be looked at also where the desk HAS the old seat, not
only where no seat answers. A leaving at a seat of a game that is over is heard by the game it was said of,
AND by the game in play where that was opened from a closing of the same seating. I shall try both roads.

## The tests that are not the builder's (READ)

Each still protects what it did:

- **`test_mcp_server.py`, the restart:** the station is asked for again by the ordinary gate, one call later.
- **... the withdrawal beside a held call:** it is heard, and no later call seats.
- **... what else is a giving:** the marks of a giving are still asked for.
- **`test_kept_seat.py`:** the word of another game still seats nobody as it was.
- **`test_token_doors.py`:** one door more on the list, none less.

## Edge

- READ: "A game has been begun: ..." names the player's ship, also to the captain of another ship.

## Plants: eleven, all caught

By `test_game_replaced.py` and `test_session_kept.py`, slow in; the number is of tests that failed.

| Plant | Failed |
|---|---|
| a `stand_down` is no word to leave | 27 |
| an `opt_out` is none | 49 |
| the token is none | 24 |
| a `hand_over` is one | 3 |
| a later leaving at the closed station is not looked at | 12 |
| the old key is not kept | 27, and 2 errors |
| a launched session's old key is not kept | 12 |
| a leaving after the notice asks for a station | 21 |
| what is held over stays after a withdrawal | 36 |
| what is held over stays after a `stand_down` | 12 |
| the game begun is not named | 6 |

## What ran

Slow tests in, none failed: **979** over fourteen files (game_replaced, session_kept, last_word, mcp_server,
kept_seat, outside_door, claude_door, agent_api, consent, consent_promises, leaving_for_good_holds,
token_doors, local_runner, api_door), and **61** of director_door.

## Not checked

- The wide set, and Linux's run (RULE 11).
- One row of mine did not set up, by a fault of my probe: a session the harbour started, its model saying
  nothing of leaving, the save opened. The same row was tried at the chat door.
- A real client, a real model, a real command-line program.

## Probe: fault 593's two roads

`Seated`, `Game` and `then` stand for my own scene: a chat door seated with the deck by a stand-in, the game
ended by the harbour.

```python
WAYS=(("for good","opt_out",{"reason":"Enough.","final":True}),("plain","opt_out",{"reason":"Enough."}),("token","say",{"text":OPT_OUT_TOKEN}),("stand_down","stand_down",{"note":"x"}))
def after(g,label):
    b=M.Bridge(M.GameClient("http://localhost:8000","officer",http=g.http) if hasattr(M,"GameClient") else __import__("freesail.agents.remote",fromlist=["x"]).GameClient("http://localhost:8000","officer",http=g.http),WEIGHTS,wait=0.0,slice_s=0.05,tell_owner=lambda t:None)
    f=b.serve("state",{}); h=g.driver.world.agents.get(OFFICER); print("     ",label,"| a NEW program of it:",b.phase,"| deck",h.agent.has_deck if h else None,"|",f[:0] if b.phase!="stopped" else f[:120])
for road in ("its save opened in the same program","the program started again from its save"):
  for told in (False,True):
    for n,c,a in WAYS:
        s=Seated(pathlib.Path(tempfile.mkdtemp())); tl=[]; s.b.tell_owner=tl.append; seat=s.seat; then(s,"ended"); sv=str(seat.saves[-1])
        if road.startswith("its"): g=s.g; r=g.http.post("/api/harbour/start",json={"load":sv})
        else:
            from freesail.core import replay; from freesail.api.session import ship_factory
            w,rep=replay.load_report(sv,ship_factory); g=Game(s.g.tmp,world=w); w.consent_records_dir=None; s.b.game.http=g.http
        if told: s.b.serve("readings",{})
        x=s.b.serve(c,a); print(road,"| told first" if told else "| at once","|",n,"->",x[:185]); after(g,"")
```
