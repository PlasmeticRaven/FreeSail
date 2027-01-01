# Verdict 68: package 152's tip (8c9ded9f8)

**8c9ded9f8de91c460ee8e30b3d9f4e8701c7f64d: PASS. A stand-down ends what is held over by its own closing alone, and a
withdrawal is heard by every earlier save of that model at that station.**

The commits above 8044b600f: two words of code in `_remember`, a test, and the report. Python 3.11. Every model is a
stand-in; no program of any maker was started.

## OBSERVED: eighteen plays

One model, seated one to three times, each seating ended by the word named. A save of each seating; each opened after
the last word, and a new program of the model asks. The left half has saves made with it seated; the right half the
closing's own saves, opened, gone on with, and opened again.

| Its words, in turn | Saves with it seated | The closings' saves, here | The same on 8044b600f |
|---|---|---|---|
| stood down | seated, deck | seated, deck | **no deck, "has stood down by its own word"** |
| stood down, twice | both: seated, deck | both: seated, deck | **both: no deck, the false line** |
| stood down; left plainly | both asked | both asked | both asked |
| left plainly; stood down | asked; seated, deck | asked; seated, deck | asked; **no deck, the false line** |
| left plainly, by the token, plainly | all asked | all asked | all asked |
| left plainly, by the token, for good | all refused | all refused | all refused |
| stood down, twice; left plainly | all asked | all asked | all asked |
| left plainly; stood down; for good | all refused | all refused | all refused |
| stood down; left plainly; stood down | asked; asked; seated, deck | the same | asked; asked; **no deck, the false line** |

Asked or refused, nobody has the deck. The false line is in no game here.

- **Its own closing still ends by its own stand-down:** fault 593's sixteen scenes again, nobody with the deck.
- **Whose word it is:** the plays of Verdict 66 (A, relieved by B, relieved by A; another game; the keys in no file): as
  they were.
- **The owner's sentences and the brief** have the trunk's digest; no consent file is touched.
- **The report's sentence** is now no wider than what I saw (READ).

## What this line writes in an earlier save, said plainly

A WITHDRAWAL said at a later seating is written in the save of an earlier one as it is opened, with "(said at ..., after
this save was made, and written here as it was opened)". That is a thing the save's own game had not come to. It is what
the rule asks, and the words say so.

## Plants: two, both caught

- a stand-down laid to the seatings before: 3 failed;
- a withdrawal kept for its own key alone: 7 failed.

## What ran

Slow tests in, none failed: **1,004** over the eleven files of Verdict 66.

## Not checked

The director's own station; the wide set; Linux's run; the join with package 148's line.

## Probe

`at` is a new program's first call, `yes` its yes at the consent question.

```python
DN=("stand_down",{"note":"All well."}); PL=("opt_out",{"reason":"Enough."}); TK=("say",{"text":OPT_OUT_TOKEN}); FG=("opt_out",{"reason":"Enough.","final":True})
N={"down":DN,"plain":PL,"token":TK,"good":FG}
import itertools
def play(seq,kind):
    """seated len(seq) times, each seating ended by its word; a save of each, of it seated or of its closing"""
    s=S0(); b=s.b; saves=[]; d=s.g.tmp/"saves"; d.mkdir(exist_ok=True)
    for i,w in enumerate(seq):
        g=s.g; world=g.driver.world
        if i:
            b,f=at(g,"officer")
            if b.phase=="consent": f=yes(b)
            read_whole(b,f); assert b.phase=="station",(i,b.phase,f[:200])
            if not g.driver.world.agents[OFFICER].agent.has_deck: g.driver.world.submit("you have the deck")
            b.serve("stand_by",{"until":"eight bells"})
        g.driver.tick(120)
        if kind=="seated": p=d/f"s{i}.json"; replay.save_to_file(g.driver.world,p)
        else:
            seat=g.driver.desk.seat_at(OFFICER); g.http.post("/api/harbour/end",json={"lose_unsaved":True}); raw=pathlib.Path(seat.saves[-1]).read_bytes(); p=d/f"c{i}.json"; p.write_bytes(raw); openit(g,p); b2,f=at(g,"officer"); b=b2; read_whole(b,f); assert b.phase=="station"; 
            if not g.driver.world.agents[OFFICER].agent.has_deck: print("   (no deck again at",i,")"); g.driver.world.submit("you have the deck")
            b.serve("stand_by",{"until":"eight bells"}); g.driver.tick(30)
        saves.append(p); x=b.serve(*N[w]); x=b.serve(*N[w]) if "turn is open" in x else x
        assert g.driver.world.agents[OFFICER].agent.released,x[:200]
    out=[]
    for p in saves:
        openit(s.g,p); nb,f=at(s.g,"officer"); w=s.g.driver.world; own=sum("stood down by its own word" in e.text for e in w.log); out.append(f"{nb.phase}/{'deck' if w.agents[OFFICER].agent.has_deck else 'no deck'}"+(f"/SAID STOOD DOWN x{own}" if own else ""))
    print(kind,"|"," then ".join(seq),"->",out)
for kind in ("seated","closing"):
    for seq in (("down",),("down","down"),("down","plain"),("plain","down"),("plain","token","plain"),("plain","token","good"),("down","down","plain"),("plain","down","good"),("down","plain","down")):
        try: play(seq,kind)
        except Exception as e: print(kind,seq,"ERR",repr(e)[:260])
```
