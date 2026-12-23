**PASS WITH FINDINGS**, for c7318ac8: no must, one should, no may. The put-back does what it says: for a ship lost in the second that breaks, the save is the save of the second before, and loads as it. The should is older than this commit and needs no lost ship: a station *carried to another ship* in the broken second, whose model then leaves, can lose its leaving at a load. I give a mend, tried.

Read: `git show c7318ac8`, on the stage 780ff585. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "By its acts" is how a save is loaded after an update.

**For the lead's decision.** You have ruled, for fault 252, that a leaving is never lost by a load. S1 below breaks that rule in one narrow case. I call it a should because 66431fed does the same, this commit neither causes nor worsens it, the loader says that the replay parted, and it wants a fault in the very second a boat puts an officer aboard. If your rule is to hold here too, it is a must, and the mend is small.

## SHOULD

### S1. An officer moved between ships in the broken second, whose model then leaves. OBSERVED
`freesail/core/fault.py`, `stopped` and `_put_back`.

1. Our officer of the watch, a model, is visiting the X. In the second that breaks, that officer comes home (or goes across; or is in the launch as she is hoisted in).
2. The clock stops. The second is struck from the record, but the station stays where the second moved it: it acts now as at home, where the record has it still aboard the X.
3. The model leaves the game by the token. The game is saved.

Loaded by transcripts, the leaving is kept, and the log parts by where it was said. **Loaded by its acts, the leaving is lost:** the station is held again, and nothing keeps the model from being seated again without being asked. The words of the leaving do stand in the right journal. The loader says that the replay parted, at that station.

Before any leaving, the same saves load as the second before, with nothing amiss.

**Mend, tried.** Hold where each station was, as the hulls are held, and put it back with them. In `World.tick`, after `hulls` is taken:

    seats = [
        (hull, h, h.station, getattr(h, "_home", None))
        for hull in hulls.values()
        for h in (hull.__dict__.get("agents") or {}).values()
    ]

passed on to `fault.stopped(..., seats)`, and there, after `_put_back(world, hulls)`:

    for hull, h, station, home in seats:
        if h.world is hull:
            continue
        there = h.world.agents
        if there.get(h.station.name) is h:
            del there[h.station.name]
        h.world, h.station, h.agent.station, h._home = hull, station, station, home
        hull.agents[station.name] = h

With it, every one of those games loads as played, by both roads, with the leaving kept and nothing parted. `test_clock_fault` and `test_stopped_saves` with it in, slow ones included: 82 passed. I did not measure what holding the seats costs in each second.

## What you asked: what the put-back does to a save

**How.** Ten random games of my own with two ships. The X's captain, officer and watcher are seated, stood down with and without a note, handed on and seated again; officers go by boat both ways; captains give orders. In the last second the X truly founders (seven games) or is done with (three), and that second breaks. I held the save beside the save of the second before, loaded both by two roads (transcripts and acts), then had every station still held aboard her leave (or, with none, those of ours), and saved and loaded again.

| the question | the answer, OBSERVED |
|---|---|
| Is the save the save of the second before? | In all ten: her block, her log, every station's replies and every journal. What differs is on the guard's own list, and was only when a station last sampled. |
| Does it load to the same logs? | In all twenty loads, exactly as the save before it loads: logs, journals, stations, and the loader's words. In nineteen that is the game as played. In one, a game with visitors, the save of the second before parts from play too, so the cause is older. |
| A station aboard her that leaves after the stop? | Its leaving is in the next save, and loads, in the right journal. The one exception is that same game by that same road. |
| Her body "as the second left it": does it reach the save or the load? | No. Her water, her sunk mark and her people struck off the muster are in no part of the save, and the load makes her afresh. |

The five you named:

- **Station held; stood down earlier; a visitor of ours aboard her; her people aboard us:** all came up in the random games, and are right.
- **Nobody at all aboard her:** I did not make one. The builder's test has it and passes.

**A boat is a ship too.** The launch hoisted in, and the launch lost, in the broken second, with the player in her and with a model's officer in her: the saves and both loads are the second before's. Her log's lines folded into the ship's are struck, being written in that second. The one trouble is S1, for the officer hoisted in.

**It mends more than it says.** A model's station aboard the X is let go in the broken second as she is lost, and the model then leaves for good. At 66431fed that leaving was gone from the save, and the model could be seated again. Here it is kept, by both roads. OBSERVED.

**Tests on 780ff585, slow ones included:** `test_clock_fault`, `test_stopped_saves`, `test_checkpoint_rulings`, `test_checkpoint`, `test_station_saves`, `test_replies_placed`, `test_between_hulls`: 240 passed.

## Not checked
- The guard itself: its own reader's.
- The owner's own saved games: not given and not asked for.
- The whole suite, lint, types, Windows, the page, a real door or a real model.
- A prize taken or a ship made in the broken second; the player's own ship lost in it.
- Carried fault 249 (b).
