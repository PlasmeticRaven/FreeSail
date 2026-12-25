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
