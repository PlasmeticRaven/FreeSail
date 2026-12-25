**PASS WITH FINDINGS** on 9760484f (stage `claude/trial-2` at 366b88a3, beside 7e6f927f and the trunk be8fab3c): no must. The owner's own case stands, both musts are closed in play, and my three shoulds are met. One should, on wordings.

Python 3.11.18, a stand-in director and stand-in captains only. No file of the game was changed. All tried unless marked read.

## In plain words

- You hail, or your officer does: the director wakes every time, as before.
- When several hails wait, the director now reads them in the order they were made, and the one that woke it says so.
- A game in which you hailed before the director was seated loads the same by every road.
- A captain held by a model, on the way home by boat, is still that model's, and the ship left behind answers for herself.
- Someone who asks to be woken when a ship is "near enough to hail" is not woken by that.

## MUST

None.

## SHOULD

**S1. Some wordings are still taken for the wrong thing.** The reply does say what is listened for, so an attentive station can see it; the trunk refused all of these.
- **Meant for a sail within hail, taken for a hail:** `close enough to hail`, `near enough to hail`, `when she can be hailed`, `when we can hail her`, `a ship in hail` and `hailing range`. An officer standing by for the first three and `a ship in hail` slept as a sail came within hail; with `a sail within hail` the officer woke. (I put that line in the log by hand.)
- **The opposite of a hail, taken for one:** `a hail missed`, `declined`, `avoided`, `withdrawn`, `unreturned`; `the hail dies away`; `the hailing finished`; `hailing given up`; `too distant to hail`; `the brig draws away from hail`.
- **Least mend:** read `enough to hail`, `can be hailed`, `can hail`, `in hail`, `hailing range` as a sail within hail, and add the others to the words refused. The list of opposites has no end; the first group matters more.

## MAY

1. **Refused now, and natural for a hail:** `a far ship hails`, `a far ship hails another`, `a hail from far off`, `a ship going past hails us`, `a hail as she goes past`, `a hail from a ship leaving port`, `a ship opens a hail`. The words `far`, `past`, `leaving` and `opens` are refused wherever they stand. The trunk refused them too, 7e6f927f took them. The station is told, and stays as it was.
2. **One hail told twice, rarely.** A far captain says the same words to the same ship twice within one minute, and something else wakes the director between. The first is shown at that waking and again at the next: three lines for two hails. Cause (read): `hails_heard` is not emptied when the lines are shown by another waking, and is matched by its text.
3. `a hail of shot`, `hail falls` and `the hail clears` are taken for a hail.

## What you asked

**1. The owner's case and my 74 wordings.** 296 hails of 296 woke the director; what each wording is taken for is the same as on 7e6f927f, line for line. Sixteen hails, a minute apart: it wakes at the first and the twelfth, and the twelfth turn gives numbers 2 to 12 in order. Ten seconds apart, and from the player's own ship: as before.

**2. The two musts.**
- **A hail before the director is seated.** The player's hail and `ask the cook ...`, then the director seated, another hail, a save. On 7e6f927f the replay by the transcript parted, in the ship's log and the director's. Here the checkpoint, the transcript and the acts are all as played. The same with the other captain aboard us as a visitor, and in the boat home.
- **The boat home.** On 7e6f927f she did not answer, and the director was told that nobody holds that captain. Here:

| The *Nancy*'s captain, a model | she answers by her book | `say as` that captain |
|---|---|---|
| at home; in the boat out | no, the hail is the model's | refused |
| aboard us; in the boat home | yes | refused |
| home again | no, the model hears it at once | refused |

The director, on a watch, was woken at none of these.

**3. The refused wordings.** Nothing I could think of that says "a sail within hail" in those words is refused: `a ship comes within hail`, `in hailing distance`, `at hailing distance`, `the chase within hail` are all taken rightly. The builder's opposites are refused. What is left is S1 and MAY 1.

**4. My three shoulds: all met.**
- **The order:** as above, with "(This hail woke you.)" on the last.
- **`at a hail`:** the primer's page says a hail to your ship, and that is what fires. One ordered between two other ships close by, and the line of two captains speaking each other, fire nothing.
- **The visiting captain the game holds:** aboard us, the director is told where that captain is, and the words are heard on our quarterdeck, at the cost of an act. In the boat nobody speaks for that captain. Home again, by her trumpet.

**5. The four files.** `test_standing`, `test_director_limits`, `test_world_orders`, `test_primer`, with `test_hails` and `test_seated_later`, all with `--slow`: **1,566 passed.**

**Nothing else moved.** The held ships, the standing orders, what the pages are sent, a hail in the middle of the director's turn, a save of the trunk opened here, and replays with the director speaking for the *Nancy*: as on 7e6f927f. The encounter and the naval cruise, with hails put in: the same digests as on the trunk, every ship.

## Not checked

- A real model. The suite's own pinned days, and the rest of the suite.
- An officer, a master or a captain given orders before being seated, by my own hand: the builder's tests have them, and passed.
