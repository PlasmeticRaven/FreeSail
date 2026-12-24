b2f1aa4b PASS WITH FINDINGS (no must): my should is met, and the lugger that chased and passed now fails; but one new line, the lugger within 1.1 miles of her mark at the end, asks for less room than she takes on an honest beat.

Read and played at b2f1aa4b (`claude/charts`), its own test lines in my own script, sailed from the end of the walk's sixth step as before. Tests only; `tender.yaml` is unchanged. The captain's station was held by the test's stand-in. No save of the owner's was opened. "Tried" is what I ran; "read" is not.

## In plain words

- The test now says why there is no fight, and asks it.
- Every plant I made is caught, and every honest daylight walk I made passes.
- The lugger's beat is wider than its name. "Within 1 mile" lays her marks at a mile, and she runs past them: to 1.25 miles in the test's own wind. The line allows 1.1. It passes today because the walk happens to end with her at half a mile.

## MUST

None.

## SHOULD

**S1. The bound of 1.1 miles can fail an honest walk.** Tried, by watching the lugger every minute from her placing to four hours after the walk's end.

| | Farthest from the mark | Minutes over 1.1 | At the walk's end |
|---|---|---|---|
| the test itself | 1.25 | 29 of 1,066 | 0.51 |
| seed 1 | 1.21 | 12 of 1,066 | 0.81 |
| seed 3 | 1.26 | 21 of 1,066 | 0.78 |
| wind west, 14 knots | 1.30 | 17 of 901 | 0.75 |
| south-west, 14 | 1.44 | 36 of 936 | 0.84; over 1.1 nineteen minutes later |

- **Today it is safe.** The walk is scripted, and on this chart the nearest such minute is six hours before the end.
- It is a small chance, one to four minutes in a hundred, each time the tender's day is moved. But that is the fault the staging was moved to cure: a pass by the chance of the minute.
- **Least mend:** `< 1.5`, over the widest I saw, or 2.
- Nothing is lost by it. The lines on her captain, her four marks and her cycle hold the scene; this one is a help to them.

## Is my should met

Yes. Tried, the way home sailed with each plant:

| Plant | Before | Here |
|---|---|---|
| the lugger given a captain, the tender a cruiser's part ("chase and all") | passed | **fails**, at `lugger.brain is None` |
| the same with that line taken out | | fails, at the distance alone: she was 1.91 miles off as it happened |
| the lugger given a captain, the tender as she is | not home in 18 hours | the same |
| her captain cruising for prizes | not home | the same |
| seven rounds, none hitting | | fails, at the rounds |
| one hit on the lugger | | fails, at the hits |
| the tender struck; the lugger struck | | each fails |
| the lugger a prize | | fails |
| the lugger's plan a chase at the end | | fails, at the four marks |
| a record of noughts | | passes, as it should |

The second row shows that the captain's line is the one that matters. In a chase that ends without a shot there are no rounds, no hits, nobody struck and no prize, and she is back on four marks and cycling. The comment says so rightly: the staging keeps the peace.

## Is anything given up or loosened

- **`not ship.damage` has become `rounds` and `hits` by name.** That is looser in form. Read: every far round writes `rounds` on both ships, whether it hits or not; a crewed ship's hits write `hits`; and the marks of a strike are held by `not ship.struck`. So no fight I can find gets by.
- **Nothing else.** The lugger made out, the port, the packet, the hail and the frigate's silence stand as they were. 

## Can an honest walk fail the new lines

Tried, and all pass: as the test; 45 and 90 minutes late; 15 and 60 ahead; seeds 1 and 3; wind west and south-west; the tender with a cruiser's part. Only S1 stands in the way. She had four marks at every minute of every one, so `== ["to"] * 4` is safe.

## The line at 3.9 and 4.1 miles

It holds the figure both ways. Tried, the rig's distance changed for the whole test: 3.95, 4.0 and 4.05 pass; 3.8 and 4.2 fail. My may is met.

## Tests

- Truth 7-200: 1 passed. `test_ships.py`: 32 passed.
- The way home sailed 28 times by my script, with the changes above.

## Not checked

- Dartmouth's chart, where the end of the walk falls at another minute; I would look at S1's figure there before the merge if the bound is left at 1.1.
- A crewed ship; a real model; the whole run; the report above the commit (4208cff2).
