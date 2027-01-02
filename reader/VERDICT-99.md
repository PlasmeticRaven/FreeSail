# VERDICT 99: 691, `475e228bd`

**PASS.** No must. What I held up for weighing in VERDICT-97 is mended, and nothing that worked is changed.

OBSERVED is what I played, with stand-in models; READ is from the code alone. Python 3.11, Linux; no real agent program, model or client was started.

## My own scene (OBSERVED)

Thirteen orders by the director's own road (`seat:`, `seat again:`, `unseat:`; done, refused, for the officer, the lookout, the captain and the X, two of them in one second), given with the captain in the launch, aboard the X, and at home. Each game was made on the trunk (8c5e1d439), on 01ef92183 and here, and replayed by both roads.

| made on | replayed on 01ef92183 | replayed here |
|---|---|---|
| the trunk, he in the launch | "it reached the player's own ship", untrue of the play | the play's words, by both roads |
| the trunk, he in the X or at home | no such phrase | the same |
| 01ef92183, and here | no such phrase | the same |

One entry in each differs on both builds alike: the edge below.

## The saves (OBSERVED)

My forty saves and the trunk's forty, and the 96 of the seats ordered while he is away (made by the trunk, by 858592ef5 and by 01ef92183): 176, each opened by checkpoint, by journal and as another build's.

- **The phrase is in none of them.** On 01ef92183 it was in six of the opens of each older set.
- By checkpoint: all 176 as played.
- By journal and as another build's: all as played, but for the minute in which the launch's seat ended, in those older saves where he had gone home. That is the trunk's own, and is in VERDICT-97.
- Each, opened by its checkpoint, was played on, saved and replayed again by both roads: as played, but for that same minute by the transcript.

## The edge beside it: I AGREE, under 592

It is an edge. My scene met it too: `seat: ... as the harpooner` was refused in play with "Nobody answers to 'the harpooner'", and the replay gave "No consent is on record" for a model who had said yes. It is so on 01ef92183 as here, and with the captain at home. The save keeps such an order with no outcome (OBSERVED: the input holds the words, the tick and who gave it, and nothing more). One entry of the director's log is wrong; no seat, no ship's log, and by the checkpoint nothing.

One thing for whoever takes up 592: the words it gets wrong can be about a model's consent, which is the worst thing for that log to be wrong in. In my scene the records lay in a folder of my own, which the replay does not know of; a game whose records lie in the usual folder should not meet that wording (READ).

## What ran

Slow in: `test_seat_orders_while_he_is_away`, `test_seat_kept_while_he_is_away`, `test_unseat_replays_by_acts`, `test_taken_captains_seat`, `test_seat_again`, `test_director_door`: 158 passed.

**Not checked:** the new test's being red on 80f95b0a1 (the builder's word; my own scene is red on 01ef92183, whose code is the same); the whole suite; lint and types.

## The probe

Its set-up is the probe of VERDICT-97, whose functions it uses (`order`, `away`, `begin`, `grant`, `put`, `snap`, `cmpr`).

```python
F=pathlib.Path(_F); F.mkdir(parents=True,exist_ok=True)
O=[f"seat: {W2} as officer for 5 samples","seat again: officer","unseat: officer, enough","unseat: officer, again",f"seat: {W2} as lookout for 5 samples","unseat: lookout, done",f"seat: {W2} as officer of X for 5 samples","unseat: X, done",f"seat: {W2} as captain for 5 samples","seat: made-up-nobody as officer for 5 samples",f"seat: {W2} as the harpooner for 5 samples",f"seat: {W2} as officer for 5 samples","unseat: officer, twice in a second"]
if MODE0=="make":
    for at in ("launch","X","home"):
        if at=="home":
            w,_b,x=_brig_alongside(); g,w=begin(w); grant(w)
        else: g,w,x=away("console",at)
        for i,o in enumerate(O):
            r=order(g,o,"console")
            if at=="launch": print("  ",o[:60],"->",r[1][:150])
            if i<len(O)-2: w.run(7)
        w.run(61); put(w,at)
    print("made",len(list(F.glob("*.json"))))
else:
    for p in sorted(F.glob("*.json")):
        was=json.loads((F/(p.stem+".txt")).read_text()); d=json.loads(p.read_text())
        for q in (replay.BY_TRANSCRIPT,replay.BY_ACTS): print(p.stem,q,str(cmpr(snap(replay.replay(json.loads(json.dumps(d)),ship_factory,road=q)),was))[:900],flush=True)
```
