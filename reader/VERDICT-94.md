# VERDICT 94: package 152's join, `01695b7a1`: the one hunk, by the saves

**PASS.**

Read: `_stations_there` and its callers in `freesail/world/seats.py`. Which ship's stations are looked through is `hull_of_seat`'s; who aboard her the seat is for is `holder_of_seat`'s and `_taken_since`'s. The two do not overlap, and nothing of either is lost. "The trunk" is 587809b65. OBSERVED is what I played, by stand-in models; READ is what I have from the code alone.

## OBSERVED

Saves were made by the trunk's own code and by the join's, and each was opened on the join by checkpoint, by journal, or by both replays.

- **A seat kept while he is away** (samples and hours; no door yet, aboard, twenty seconds away, minutes away): eight saves of each tree. The seat is his ship's and is counted there in all of them, and four minutes on.
- **A seat on another ship; a seat that ends on a bell, and off it; hours:** six saves of each tree, by each road: every log as played.
- **A seat that ends on a bell, for two stations at once and with a journal written in the last second:** the play's by both roads at each of the three seconds about the end.
- **Notices unread at a release:** the log and the transcript are the play's by each road, and nothing stale is read.
- **Dropped and started again while he is away:** the same, line for line, as on the trunk.
- **The taking, VERDICT-88's games:** as VERDICT-90 has them; every replay is the play's.
- **The twelve saves of the taking.** Made by the join: the play's by every road. Made by the trunk: by checkpoint and by the acts both ships' logs are the play's, and one line of the director's log is the new one. The loader goes by the acts for a save of another build.

Of VERDICT-89's seven saves of a foundering none was opened here: they hold no seat, and the hunk is not on their road.

## An edge, holding nothing

FORCED by the transcript, which the loader does not do for such a save, four of the trunk's twelve differ in her log: in them the trunk had stood the prize master down for a budget that was not theirs, and the new rule does not.

## What ran

Python 3.11, Linux, stand-ins only. The tests were run on 94889d012, one commit above: see VERDICT-95.

## Not checked

The long suite. The join's other files, which merged by git without a conflict.
