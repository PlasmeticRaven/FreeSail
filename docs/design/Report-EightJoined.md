# Report: eight named hashes joined (nudge 591)

**The hash: `6a35dd52`, from the trunk at `f35ec208`.** Nine merges, each `--no-ff`, in the lead's order; what stands above it on this branch is this report alone. No line of the game was written here but the two joins below.

| Hash | What it is |
|---|---|
| `e8264afb` | the stand-in captain and the purse (carried fault 381, its first half) |
| `e887b72c` | an officer's questions without the deck (353) |
| `82458458`, and `c0e2fecd` above it | the officer told when the hands are too few (368), and its follow-up |
| `6b2ca14d` | the sleep and the berth (314) |
| `bfa87320` | a wait for an event ends without the deck too (383, its part b) |
| `8062bf03` | two refusals made true (384, 386) |
| `718f36cb` | the hails (346) |
| `c310afa5` | no first hail to one of her own company |

## The two places where they met

**`tests/test_officer.py`, `e887b72c` and `82458458`.** Each had put its tests at the end of the file. Both are kept, 353's first. Every test and helper of either is there once (compared by name).

**`freesail/agents/harness.py`, `bfa87320` and `718f36cb`,** the answer to a stand-by. The hails say what of a hail is armed, after the words of the wait; the wait's end says when the station is sampled if the event has not come. Both are said, each as its own line had it:

> Standing by until *(the wait)(what of a hail is armed)(in place of what)*; you will be sampled then*(, or at the next eight bells if it has not come)*.

So a wait for a hail ends at eight bells without the deck too, as any wait for an event does.

## What was run, on `6a35dd52`

Lint and format clean. With the slow tests, on Windows, Python 3.12: **2,478 passed, none failed,** one expected failure older than this work. They are the guards that read the whole tree (by name, the list of nudge 589), `test_officer`, and twenty-five files that read a stand-by's words or that the eight touch.

**Not run on the join:** the known truths and the pinned days, which are the stage's whole run. Each of the eight has its own account of the days.

## For whoever joins package 138 with it

The hails bring one class of their own, `freesail.world.orders.HerCaptain`, which package 138's guard asks to be ruled on (truth 7-999): made for one order and let go with it, so it goes in `LEFT_OFF` of `tools/checkpoint_names.py`. The joined line of the boats and the officer's leave has it already.

## The further join: `f6d6fd3d` (nudges 593, 594 and 598)

Three commits of the readers' musts over `6a35dd52`, each `--no-ff`, with no conflict:

| Hash | Above | The must |
|---|---|---|
| `0684b7cd` | `718f36cb` | nothing stands between a ship and her hail but the words of a saying |
| `c60ee3da` | `e8264afb` | far off too, one standing in for a held captain neither trades her, sails her from port, nor ends her |
| `d046defb` | `c0e2fecd` | an order that waits its turn is told so, though all hands will be wanted for it |

**`c60ee3da`.** The far brain's business in port asks `stand_in`, as the near captain's does. Beside the reader's scene, a course that ran out under a paused captain put his ship out of the world as well, since `ships.py` asked whether he had the deck and not whether his station was held. The test is the reader's scene, tin for Brest and "bound for Brest", paused and the deck lent, asleep and then woken; with either half taken out all four fail.

**`d046defb`.** Work that is behind other work calls nobody till its turn comes, so only what is behind no other is counted as calling all hands. The test is "heave to" then "wear ship", with the captain's leave, and the reefing pair in the frigate and the cutter; all three fail without it. Of 42 random orders in each of four ships, the 18 that waited wholly behind other work were all told so, and none was told so falsely.

**Run on `f6d6fd3d`** with the slow tests: the guards by name, `test_officer`, `test_hands`, `test_evolutions`, `test_words_and_waits`, `test_captain`, `test_own_company`: none failed. On the join before the third commit: the hails and the stand-by's words, 150 passed; the far ships, 17 passed. `c60ee3da` by itself: `test_crews`, `test_brains`, `test_business`, `test_captains` and the guards, 124 passed.

## The hands that come: `96c0f7c6` (nudges 613 to 615, 628)

One commit above the further join. `d046defb` woke an officer when the hands came to his waiting order. In the situations a captain who trims by the glass had thirty-five turns where he had nineteen, and five of truth 7-923's had no clean end. The coming of the hands is written now, with whose order it was, and wakes nobody; the want of them wakes as before.

**A save of `d046defb`.** Replayed, it does not part at the first waking that is no longer made: the loader takes it by its orders, "its stations as they played, each order and word at its moment", and says so.

**Run on it:** all 28 situations of truth 7-923 by name; `test_officer`, `test_hands` and the rest that it reaches: 561 passed, 1 failed, this machine's. Its check 51801286763 was green. The view's reader passed it, with two points that are in the joined line as `6e2282ca`: a want met since is not told as a want, and the guide's clause on a sleeper.
