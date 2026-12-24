e39aa900 PASS WITH FINDINGS (no must): the new staging makes the lugger out in every daylight pass I could make, where the old one lost her with the tender six minutes out; but she is "not fought" only because the test gives her no captain, and it gave her none before either.

Read and played on `claude/trial-2` at 82076e9b (tree 3637249e), beside the old staging on the same tree. Mine is the play's side. The walk is the test's own, sailed to the end of its sixth step; each case below begins there. "Tried" is what I ran; "read" is not. The captain's station was held by the test's own stand-in. No save of the owner's was opened.

## In plain words

- The move is sound. The old place passed by the luck of a few minutes. The new one does not.
- The lugger of this scene is a ship with no one in command. She sails round four marks and would do so if the tender came alongside.
- With a captain, the same lugger chases the tender from about seven miles, comes up, and takes her. The tender never gets home. The old staging gives the same end, so nothing is lost by the move.
- A French lugger that lets a King's cutter go by at a mile and a half in clear daylight is less like the sea than one that does so at four. That is the owner's question, below.

## MUST

None.

## SHOULD

**S1. "Not fought" is said and is not asked; and it proves less than it says.** Tried. The test's words are "made out, not fought", and no line looks for a chase, a shot or a capture. The view's reader has the same should, and I join it. What I add from the play:
- A line saying "no fight" would pass with this lugger whatever the game's rules were, since she has no captain to begin one. I would say so beside the line: "she has no captain of her own: she keeps her beat".
- Two checks are cheap and true: the tender is not struck and is nobody's prize, and the lugger is still on her beat's plan at the end.
- The scene where she has a captain is a test of its own, if the owner wants one. The design has it that way (`Design-OneWorld.md` §2.12, step 7: "the lugger's brain makes her out and chases by doctrine").

## MAY

**Y1. The comment claims too much by one word.** "She is made out wherever on it the tender finds her" is true by day. With the night's wind fresher or more northerly the tender is past before sunrise, and the lugger is not named (table below). Least mend: "wherever on it the tender finds her by daylight".

**Y2. A small thing the old place caught by accident.** Tried: with the rig made out at 3 miles in place of 4, the old walk fails and the new one passes. By your rule I looked for what else holds the figure. `test_ships.py::test_make_her_out_sends_a_glass_aloft...` fails at 3 miles; by its arithmetic (a brig at five miles, a glass that reaches half as far again) it holds the figure down to about 3.3. So only a shortening to between 3.3 and 3.96 miles was caught by the old walk, and I found nothing else that catches that. I do not call it a must: the walk never meant to hold it, and the old place failed as readily for a tender fifteen minutes early. One line in `test_ships.py`, a sail at 3.9 miles and at 4.1, would hold it properly.

## (a) The seventh step, as the test sails it

Tried. The tender's log: "Sail ho! A sail right ahead" at three leagues, after sunrise; at 04:43 and 3.96 miles "is a lugger, standing to the northward"; then "a stranger, her colours not made out"; three looks with the glass; nearest at 05:14, 1.56 miles; out of sight astern later. The figures agree with the builder's.

**The lugger** is on her beat before, during and after, at four to five and a half knots, and takes no notice. She has no log of her own to read: she has no company aboard and no captain. A "patrolling" goal without an `intent:` makes a body and a plan.

**Would they fight in play?** Yes. The same walk with one thing changed:

| Changed | What came of it |
|---|---|
| The lugger given a captain (`intent: keep the station off 50 08.5 N 3 42 W within 1 mile`) | Stands for the tender from seven miles, chases, is within a third of a mile at 05:00. The tender is taken: "Taken possession of by the Renard's people". She never gets home. |
| The same on the **old** beat | The same, at 04:35. |
| The lugger given a captain cruising for prizes | The same. |
| Her captain, and the tender's captain says `haul off` at first making her out | A stern chase of over five hours; taken at 10:05. |
| Her captain, and the tender's captain says `give chase` | Taken at 05:04. |
| No captain, and the tender's captain says `give chase` | The tender follows her round her beat for the rest of the day, within half a mile, and nothing happens. |
| Her captain, and the tender given the role of a cruiser or a King's ship in the scenario | The lugger chases, comes within 0.29 miles, and goes back to her station. The tender gets home and **the test passes**, chase and all. |

So the tender's peaceful day is the staging's doing and not her captain's conduct.

**Found on the way, older than this commit and not held against it.** The tender is a merchantman to the game. "A cutter with a free intent" is given the merchant's doctrine (`brains.role_of_vessel`), and a merchantman "yields when caught" (`squadrons.far_captures`). So a King's cutter gives herself up to a lugger without a shot, and her own log has no word of the summons or of her striking: it goes from a look through the glass to the prize master. I think the owner would want both mended: `role: cruiser` in `tender.yaml`, and a line in the taken ship's log.

**Is the nearer pass untrue to the sea?** A little. At four miles she might not know the tender for a King's ship. At a mile and a half, by day, she would, and would chase or run. By the game's own rules a captain chases from further than either distance, so neither place was true. For the owner, in one line: "Is the lugger off the Start a sail to be passed and written down, or an enemy to be met?" The first is what the test holds.

## (b) Early, late, and round her beat

All tried. "Early" and "late" are the tender against the lugger's round. "Named" is made out as a lugger.

| The tender | New beat: nearest, miles | Old beat |
|---|---|---|
| as the test | 1.56, named | 3.96, named |
| 15 minutes ahead | 1.28, named | 4.34, **not named, the test fails** |
| 30, 45, 60, 75, 90 ahead | 1.69, 2.12, 2.23, 2.71, 2.98, all named | 60 ahead: 4.77, **fails** |
| 5, 10, 20, 30 late | 1.84, 2.08, 2.58, 2.76, all named | 6 and 20 late: 3.86, 3.77, named |
| 45, 60, 75, 90 late | 2.99, 3.14, 3.03, 2.59, all named | 45 late: 3.61, named |
| the lugger put down 5, 10, 20 minutes later | 1.31, 1.58, 2.21, all named | 6 and 20 later: 4.42, 5.09, **both fail** |

- **From the north, east, south and west of her beat:** 1.47, 2.21, 2.21, 1.77. All named.
- **The widest pass I found was 3.14 miles,** inside the 3.2 the comment gives. That is wider than the "1.4 to 2.5" of the ten sails. Both are right: the ten changed her starting place and not the time.
- **No place of her beat where she is not named by day. No blows in any of them.**

**Other seeds and winds,** which the builder had not looked at:

| | New | Old |
|---|---|---|
| seeds 1 and 3 | 2.78, 2.62, pass | 3.74, 3.76, pass |
| wind west, 14 knots, from the first evening | 3.06, pass | 3.56, pass |
| south-west, 14 | 2.27, pass | 4.97, **fails** |
| north, 12 | passed at 02:52, dark: fails | fails |
| north-west, 20 | passed at 00:24, dark: fails | fails |
| north-east, 12 | named; not home in eighteen hours: fails | the same |

The scenario's wind is scripted, so the last three are no fault. In the north-wester she is met at 0.71 miles by night and hailed as "a chasse-marée, three-masted under lugs": the lookout did well, and only the test's word "lugger" is missing.

## (c) Later in the walk

Tried. Nothing is moved. In every passing case the anchorage in Brixham road, the hail, the two refused courses and the frigate's silence about the lugger are as before. Showing the French colours (the order without "no colours") changes nothing.

## Tests

- Truth 7-200 on the stage: 1 passed (3 min 56 s). The way home (steps 7 and 8, with every one of the test's checks) sixty-five times more by my own script, with the changes above.

## Not checked

- Dartmouth's step and any chart but the stage's; the builder's five sails on that one.
- The tender's own rules captain. I stood the stand-in down and gave the intent `run home to Torbay`, at Plymouth and again off the Bolt Tail; the tender did not make the passage either time and met nobody. I did not look into why.
- A crewed (waking) lugger or tender; a real model.
- Seed 2 and a light north-wester (7 knots): neither reaches the lugger. At seed 2 the walk fails in step 6, where the packet is given to the tender's captain; in the light wind the tender is not at anchor in the Sound in sixteen hours. Both are before the line this commit changes, and I did not look into either.
- The whole of the tests for what holds the four miles: I ran `test_ships.py` whole at 3 miles, and read the rest.
