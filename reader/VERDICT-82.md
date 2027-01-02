# VERDICT-82: package 154's one tip, 1fb053c189e7694ffbf0db2c7f5bac0466ab8ccc

**NOT YET, by one must: in our boat by night, `pull for` a consort by her lantern is carried out on the trunk and refused here.** It comes of the mend I gave in VERDICT-80. My three orders are closed, and 681's hail is as ruled for a stranger.

Read: the delta 798352957..1fb053c18 but for the guns, which are the play reader's. Python 3.11.18, Linux. Each try on the tip and on the trunk beneath it, cd5a44b8a; the boat on the join 798352957 too.

## The consort by night, side by side

TRIED. A brig-sloop of ours, under our orders, her name known, her stern lantern showing, each order in its own time by night. To a mile she is a sail to the lookout, by night as by day; beyond it "a light".

| The order | at 3 cables | at 2 miles, the trunk | at 2 miles, the tip |
|---|---|---|---|
| **`pull for the Active`, in our boat** | both carry it out | **carried out**: "the oars out, giving way together" | **refused**: "Nothing in sight answers to 'active'; the strangers: a frigate ..." |
| `hail the Active`, `say to the Active` | both carry out the hail | refused: "beyond hail, 20.0 cables off" | refused: "The Active is out of sight." |
| `send the boat to the Active` with the boatswain, for two hands | both carry it out | refused: "two miles off, beyond a boat's pull" | refused: "out of sight" |
| `take possession of the Active` | refused on both | refused: "has not struck" | refused: "out of sight" |
| `keep station two cables astern of the Active` | both carry it out | carried out, "she is not in sight from the masthead" | the same |
| signals by the night book: make sail, heave to, shorten sail, tack, chase, the enemy in sight | both carry them out | carried out, and "The light answers the signal: one light." | the same |
| `chase the Active` | refused, "our own consort" | refused, no sail in sight | the same |
| a signal to her by name, `steer for`, `transfer two hands to` | refused on both: no such signal by night, no such place, not ours to man | the same | the same |

So from the deck every order that the trunk carries out is carried out here; the refusals say "out of sight" where the trunk gave her true distance. A boat is sent, as a hail is made, only where she is a sail: there is no place where her light alone is near enough for either and the tip refuses. In rain of a mile's sight and in a fog I found none either.

## The must: the boat

TRIED at 1.1, 1.3 and 2 miles. On the trunk and on the join the boat gives way, and is nearer by 1,050, 1,210 and 1,490 m after ten minutes; in the first two she is in sight by then. On the tip it is refused at all three. `pull for the light` is no order, so a heading is all that is left. Within a mile it goes as before, and I saw no change in a pull already begun.

A lantern is shown to be steered for, and the order tells nothing: its answer has no distance in it. Where: `freesail/orders/boat.py`, near line 285, asks `unseen_by`, which now wants the ship herself. The mend, as words: the boat's pull asks whether she or her light is in sight (`has_of`), and the rest keep `sees_her`. I tried that in a probe's own process, no file touched: the boat gives way at 1.3 and at 2 miles, and from the deck the hail and the boat sent are still "out of sight".

## My three orders: CLOSED

TRIED in the consort's scene, and READ in the new test, which passes, with a brig of France, struck and not: by her light alone none of the three tells how far off she is or whether she has struck; near on a dark night she is hailed and answers.

## 681's hail: AS RULED, for a stranger

TRIED in a fog of a cable, she three cables off.

- Neither hears the other: nothing is said, where the trunk told her rig, her course and her colours. `hail` her by a name never learnt, by her kind, or as "her": nothing answers.
- Our drum heard by her: "A voice hails us out of the fog, on the larboard quarter: 'What ship is that?'" I searched the snapshot, the readings and the log as it is sent for her name, her kind and her id: nothing.
- Half a cable off, and seen: as on the trunk.

## Tests

TRIED, the slow ones in: `test_hail_unseen`, `test_hidden_not_told`, `test_hails`, `test_sight`,
`test_boat_command`, `test_boat_names`, `test_boat_sent_by_the_lookouts_words`, `test_signal_guns`,
`test_sail_by_name`, `test_crews`, `test_company_moved`, `test_guns_by_sight`: **602 passed, none failed.** None of
them notices the must.

## Shoulds and edges (they hold nothing)

- **A consort three cables off in a fog, silent and unseen, is still hailed by name and answers;** so is a stranger who hailed us earlier. As on the trunk. By the owner's words, "a silent ship is not hailed out of sight or hearing", it would be nobody. I had to silence her by hand: a consort in a fog makes her signals of herself.
- After a voice out of the fog, `hail the Racoon`, by a name nobody has told us, is answered.
- The refusal in the boat lists our own ship among "the strangers"; as on the trunk.
- `pull for` a stranger by her light, her name known, is refused in the same way, and would be mended with the other.

## Not checked

The guns (686) and `disengage`; a letter by voice, but by its tests; Windows; a browser; the whole suite.
