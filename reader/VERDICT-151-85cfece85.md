NOT YET: one must, the other half of the last one

Package 151's second bundle, `85cfece85c9bfdc94387ad39a5e2233f4a9c2760`, for 7e5b59ae4 and what 85cfece85 does to the same rule. Player B, 2 January 2027. By my own play (`reader/play/boats151/`), beside the trunk 1499aedb1 and c3f756b24. Stand-ins only.

## The must: already looking elsewhere when his SECOND ship sinks, he is still lost (`looking-before.py`)
The rule is said as "a ship is not given up while the player's person is in her". It holds when she sinks first and the player looks away after. It does not hold the other way about.

He commands the Juno and is aboard her. The player gives `follow Raven`, and **then** she founders, at 2170. At 2360:
- the Juno is out of the world, and **Captain Bowen is out of the registry with her**, his body said to be aboard a ship that is not there;
- `follow Juno` is refused, "No ship named 'Juno' is on the sea", and nothing is told him.

**His first ship, in the same order, is right:** he is kept, `follow the ship` takes the player back, he takes to the launch, and then she goes.

**Cause, as I read it.** Followed from elsewhere she has a parent, so `water.py` marks her vessel done as she sinks. The last branch of `crews.release_done`, for a ship that is not the first, gives up every vessel done and does not ask `_he_is_in_her`.

The trunk loses him in the same way, so this is not new harm. I hold it all the same: the rule is untrue there, and the loss is the grave one.

## My must of c3f756b24 is closed (`looked-away.py`)
First ship and second: she sinks, `follow Raven`, and he is in the registry and the player's person. `follow` takes the player back; he takes to her launch, and then she goes. **Ashore**, the view moved off her: she goes, and the Raven's boat fetches him, as before.

## Leaving her a second time (`second-leaving.py`)
- **On this build** he can be hoisted in again only before the minute at which she goes: `come aboard` in the same second is taken. He leaves her again, is told within the minute that she has gone down, and is refused every way back.
- **The trunk's saves** with him hoisted in to her already, two of them at different hours, opened here: he leaves her, she goes, he is told. By all three roads for the one; by checkpoint and transcript for the other, where my time ran out.
- **The trunk's save** with him in her launch: she is given up, and the way back refused, by all three roads.
- Played on, saved and opened again: the same, in every opening that ended.

## What held still holds
- `left-her.py`, both ships: line for line as on c3f756b24, saves and all.
- `old-sunk.py`, the join's save with him in her launch: by three roads, then saved and opened by three again, the same.
- The join's tow, errands on both ships, and two boats at once: line for line the same.
- The older trunk's prize saves (`join-saves.py`, for `core/gained.py` was joined by hand): every boat her file and the prize's men on the captor's books, line for line as on the join.
- `test_first_hull_gone`: passed, fast tier.

## Two things of saves, for you to weigh
1. **The trunk's own fault, in ordinary play, and not this package's (`follow-first.py`).** No ship is hurt. He commands the Juno, and the player gives `follow Amazon`, his first ship. Save. By its checkpoint the save follows the Amazon. **By transcript and by acts it follows the Juno, and the game parts from there.** The journal keeps the Amazon as `the ship`, and a replay reads those words as his ship now. The trunk 1499aedb1 and this hash do the same. It is a save of ordinary play that opens as another game by two roads; it wants a number of its own.
2. **A save of this build's own, made between his leaving her and the minute at which she goes** (`away-saves.py`, one second after he took to the launch): opened by its checkpoint she is given up at the load, where the game itself gives her up at the minute. One line of the launch's log comes up to a minute early; nothing else differs. By transcript and acts it is the same. The load need not do it for a save that this build wrote. I call it a should.

Not played: scene (2), by your ruling; the door's reader's seven saves and two fixtures; a ship he visits that is not his own; the slow tier.
