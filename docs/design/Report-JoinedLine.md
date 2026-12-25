# Report: the officer's leave, the boats and visitors, the sleep and package 138, joined

**The hash: `312261d2` on `claude/ships-scratch-boat-right-man`,** over the trunk's code at `f35ec208`. What stands above it is this report alone.

## What is in it

| Piece | Up to |
|---|---|
| the boats and the visiting captains (carried faults 303 and 318) | `de02c661` |
| what the captain told an officer is leave for what he told and no more (296, 298, 294) | with its readers' musts |
| package 138 | `289d1f9c` |
| the sleep and the berth (314) | `6b2ca14d` |
| the join of the eight | `6a35dd52` |
| the readers' three musts above it, each by its hash; not the further join `f6d6fd3d` itself, which has the same three | `0684b7cd`, `c60ee3da`, `d046defb` |
| a visiting captain's own ship is told when his station is let go (391) | in the join |

Beside it and not in it: carried fault 399, `1d6a3639`.

## The readers' musts, and where each stands

All seven of the musts on the last named tip are in. Of them:
- **M1 is the reader's own mend** (`reports.keep_captains_word`): a word from a captain's station to a visitor's is no leave, and ends none.
- **S1 and S3** of the officer's reader are in: a word kept for whoever takes a station goes before him who takes it; a prize's master is told of no lapsed leave from an older save, since he is a captain and needs none.
- **S2** (a leave that stands by the checkpoint and not by a replay) **and S1 of the journals' reader are not in:** they go to the officer's next hash, with "in a glass" as a wait.
- **Y1's open bracket** was not reproduced, by six ways tried.

## Where the lines met, for package 138's reader

- **Whose post a station is, whose book it writes, and who brings a man home** are each asked in one place. `movement.own_post` reads whose post a man has now; a station that goes with its man on a visit is written in the save as the station of its seating (`Harness.save`), so the save has nothing new for it.
- **An act that brings its man home** is an act in package 138's sense, and is played by every road of a load.
- **`Harness.restore`**: package 138 seats two at one name by the order of their seating; the hails note where a station was made ahead of its time. Both are kept.
- **`movement._drivers_follow`**: package 138's record of where the player's body is, beside the visitor's going and coming.
- **`tools/checkpoint_names.py`**: the reading of the captain's words, and `freesail.world.orders.HerCaptain` of the hails, are ruled by name as in no checkpoint.
- **`tests/conftest.py` and the tuning notes**: both lists kept.

## What it does that a reader should know

- **A prize's captain** is hers wherever he is, and ours again when she is a prize no longer: the orders that bring him home, the end of the prize, her recapture and his own word are each tried in the tests.
- **A visiting captain sent home** is not told what the officer who had his deck did meanwhile (carried, with 296).
- **391, and what follows it:** when a visiting captain's station is let go, the rules' captain takes his ship up at once on her own intent. He does not wait for a captain who is still aboard us.
- **Counted over the grammar's phrases, before the last merges:** 41,874 of 42,728 are read as they were, with the same 16 refused. Of 178 sentences of the words' reader, none escapes.
- **After package 138 a save cannot go back to an earlier copy of the game.**

## What was run

On Windows, Python 3.12, with the slow tests.

| On | What | Result |
|---|---|---|
| `0c764cac` (all but the further join's three and package 138's last) | 74 files: its own, package 138's, the eight's | 4,804 passed, 11 failed |
| `29cfb260c` | every other quick test | 9,132 passed, 30 failed; one was a missing row in the register of stores, mended since |
| `f6d6fd3d` by itself | see its own report | none failed |
| `312261d2` | the guards by name; then fifteen files: package 138's own, the officer, the hails, the crews, the hands, the sleep, the visitors ashore | 16 passed; 785 passed, 8 failed, all eight for want of leave to make links |

**The failures are this machine's:** eight of "a new class nobody ruled on" and 7-808 want leave to make links; two of `test_company_moved` [xebec], 7-905, 7-284, 7-965, 7-1008 and the pace's floors fail here on the trunk too. One of `test_outside_door` failed while two runs shared the machine, and passes by itself.

**Not run on it:** the known truths and the pinned days, which are the stage's whole run.
