# Notes 65: package 148's carried fault 577 (ca4c137ff), the door's and consent's side

**ca4c137ff315ba5dd622dc57fc1003479b4002b4: I find no fault on my side.** No verdict for the merge: a successor
is coming (the view's reader has two musts), and I read its lines when it is named. Python 3.11.

## The questions put to me

- **Can a seat be given, taken or given up over a model that is at the door, or coming to it? No, not in play**
  (READ and OBSERVED). `awaited` is true only where `_start_at` is set, and that is given only when a station is
  restored for a replay. In play every station I seated read False, and a second seat at a held station was
  refused as before. After a replay by either road no station was left `awaited`, and a seat there was not given.
- **Was the refusal as "held", now gone, ever right? No.** It was made only in a replay, of a station whose door
  had not come at that point of the play.
- **The consent question.** The mend passes nothing by: a seat is held by an order, and the model is seated by its
  door, which asks as ever. A model that left for good, and was then given a seat, is refused at its door; the
  replay is as played by both roads.
- **The hours and the spending's words.** The same in the play and in the replay by both roads, with two seats of
  one model in one other ship.

## A fault of the trunk, found beside it (not this hash's)

**A `seat:` that was refused can be refused in other words by a replay, and the log parts.** OBSERVED on ca4c137ff
and on the trunk 24bb47386, by the transcript and by the acts:

- In play: "not carried out: There is a director's seat at captain of X already (...)".
- In the replay, where the consent records of the play are not at hand: "not carried out: No consent is on record
  for ...; the consent step comes first, at a door."

**Why** (READ). `freesail/world/seats.py` takes the play's own consent reading only where the order was `done`. An
order refused for a later reason (already held, the seats spent, off the player's ship) had passed that reading
too, and the replay reads the folder again. **Who meets it:** a save replayed with another consent folder, or where
a record was added or changed since. With the same folder, unchanged, the words are the same.

**Least mend** (not tried): a replay keeps the refusal's own words, or passes the consent reading where the play's
refusal was not one of consent. I hold it a small fault, for a number of its own.

## What ran

Slow tests in, none failed: **103** over seats_made_ahead, director_door, seat_hook, seat_taken_again, seated_later
and brains. No plants of mine: the successor changes the lines.

## Not checked

The successor, the wide set, Linux's run, and the two musts of the view's reader.
