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

## The new tip: `6e2282ca` (nudges 611 to 631)

It holds `312261d2` and, in this order:

| Hash | What |
|---|---|
| `312900f8` | the readers' musts and the should on `312261d2`, below |
| `002bbe51` | `96c0f7c6` merged: the hands that come to a waiting order are written, and wake nobody (carried fault 368) |
| `d1e05c7c` | the one standing in for a held captain ends no voyage awake either; a prize's rules' captain is told who has her (381) |
| `be27d4c4` | what a man says ashore is heard by whom it is for (truth 7-364) |
| `6e2282ca` | hands that have come since are not said to be wanting; the guide's lost clause (368) |

**`312900f8`, from `312261d2`'s readers.**
- A player on a visit, brought off the shore by his own ship's boat after the other had sailed, was home without his seat, and the record had his body in the other ship, where he was seated as our officer or followed his own ship from the quay. He is looked for by whichever ship his seat is in, and by the record as well as by the ship followed.
- Our officer gone into a prize as her captain, and the prize lost in a replay: the loader said that our watch was empty, which nobody had held. The posts lost with a ship that were hers are noted, and passed over (`left_out.POSTS`).
- A captain seated again who had said nothing yet had his money spent by the rules' captain, who was not told that the station was held (`Harness._reseat_now`): forty-seven tons of tin. By the acts of the same game nothing was bought.
- A visiting captain who lets his station go aboard us is said in his own ship's log too, once.
- The test of `test_orders_places` left behind by `88af0b49`, a slow one; and the doubled words at the head of `core/fault.py`.

**`d1e05c7c`.** Awake at her berth, the one standing in for a paused captain marked the voyage as ended within five minutes, which asleep he does not (`Captain._leg_reached`, `_in_port`). Kept awake fourteen hours, through a tide, she lies at her anchor with it open. A model moved into a prize with the seat is told to her rules' captain (`Harness.move_to`), as by a seating and a reseating; a hail to her waits for the model.

**`be27d4c4`.** From the shore what a man does himself is listed, and the rest is refused as the ship's. "Say to the court" was not on the list. The search for others was made two ways: every verb of the vocabulary refused from the shore that is not the deck's was read, about a hundred; and some sixty lines were said from the quay on this and on the trunk. Two more were wrong: a word to a man who is there with him, ashore or in the boat; and `take command of`, refused either way, had lost its own words. A quick test holds the other side of the old one now: an order refused from the shore stands on a list of the ship's, each ruled on (`HERS` in `tests/test_visitor_ashore.py`).

## What was run on the new tip

On Windows, Python 3.12.

| On | What | Result |
|---|---|---|
| `d1e05c7c` | the whole fast tier, 13,445 tests, in three pieces | 39 failed, all this machine's |
| `6e2282ca` | every slow test there is | 1,767 ended, as many as pytest's own count: 1,744 passed, 9 failed, 1 skipped, 13 xfailed; all 28 of truth 7-923 passed. The nine are the pace's floors, and all nine pass on a fast core, below |
| `6e2282ca` | the guards by name | in the slow run or the fast tier above |
| `96c0f7c6` by itself | the situations of truth 7-923 | all 28 passed |

**The fast tier was read by what was collected against what had ended.** It broke off once, and its summary said nothing of the 1,117 tests never run. The cause was a script that writes each result down, and which read a name from the environment while `test_downloads` 7-807 had emptied it; neither the test nor the game. They were run after, and none failed.

**The pace.** Nine floors fell under the whole run's load, and five of them again one at a time on a quiet machine (337 to 405 ticks a second against 500; a crewed ship 58 against 60). Windows had put the run on the processor's slow cores: held on a fast one, all nine pass. Side by side on two fast cores, the day under systems runs at 762 to 798 here and at 830 to 841 on the trunk. The difference is the ship's people: this line has them read in that test's world, and the trunk leaves them unread until something asks. With them read in both, as in any game played, it is 793 to 799 here and 765 to 808 there.

**The base.** This line stands on the trunk of before the first stage (`92c2adec`). It merges with `26809f6c` without a conflict.

**The failures of this machine:** what wants leave to make links, a missing tile's words, two of `test_company_moved` [xebec], 7-284, 7-808 and the pins of the environment, which fail here on the trunk too.

## The named tip: `29c4e423` (nudges 646 to 660)

Above `6e2282ca`, in one line, and each asked for by a reader or the lead:

| Hash | What |
|---|---|
| `a8fe9fc6` | `d6b103b6` joined: a ship with one of ours aboard is not put out of the world (399, 408); both lines' tests in `test_crews` kept |
| `57199e7f` | a visiting captain's own ship is told that he let his station go, and not as an act of his in her (391) |
| `22ff0bf4` | she is told that the rules' captain commands her only where he does (`Captain.commands`) |
| `950869e4` | a test: a man aboard has no word to one on the quay (`stations._within_hail`), which nothing had held between ship and shore since `88af0b49` |
| `73f2d9c3` | a station that somebody has is not said to be empty after a replay that lost a ship |
| `79eee199` | an older game in which a captain was seated again is replayed as it was played |
| `29c4e423` | the trunk merged (`7e5ae56e`, the second combined stage), and two of its classes ruled on |

**`57199e7f`.** The line was written into his own ship's log while his act aboard the other was open, and was journaled as an act of a visitor's station in a ship that has none. Such a save, replayed under another build, was said to have parted there ("the X's captain was never aboard the Amazon in the replay"). To look for others, a detector stood beside the whole run: every line journaled as an act of a station into the log of a ship that has not that station. It found none, and with the old line let back in it found that one.

**`79eee199`.** The act of seating a captain again carries a mark (`HER_CAPTAIN_TOLD`, in the key `note`). An act without it is of a game in which her rules' captain was not told, and bought beside the holder, and is given again so. Whoever writes another word in that key must read it by its word, and not by its being there: a game played on this tip has the mark, and in it a captain seated again has not the ship.

**`29c4e423`.** The tip brings the rule that every class is on the list of what a world may hold or is left off it by name (truth 7-999). The trunk had two that nobody had ruled on, so that the truth was red on the two together and on neither alone. `ui.guard.Unframed` is the server's own. `agents.pictures.NotInSight` is a kind of text, and was played: a seated model asks to look at a ship that the deck has not made out, and the save's checkpoint has none and opens as played.

## Older saves, tried

Saves made by the code of `26809f6c` and of `7e5ae56e`: the Speedwell at Falmouth, 1,500 ticks, 360 pounds left as played.

| The save | opened by | with its checkpoint | the `.json` alone |
|---|---|---|---|
| a captain seated again | this tip | 360, the digest as played | 6,000, another game, and said to be |
| the same | the trunk `7e5ae56e` | 360, as played | the same as this tip |
| a captain paused; one who lent her | the trunk `7e5ae56e`, and this tip | 360, as played | 6,000, another game, and said to be |

Alone, another build's save is replayed by its stations' acts under this build's rules, and any change of conduct makes it another game. That is older than this line (carried fault 423). The mark of `79eee199` serves the replay by the transcripts, which the loader takes only where a save has no whole acts.

## What was run on it

On Windows, Python 3.12. The failures named "this machine's" are the same on the trunk here.

| On | What | Result |
|---|---|---|
| `a8fe9fc6` | the ships', the doors' and the company's files, slow ones with them, and the guards | 377 passed, 2 failed, this machine's |
| `57199e7f` | all 28 situations of truth 7-923; every file of visitors, doors, company, captives, officers, prizes and hails; the guards | 991 passed, 2 failed, the same |
| `22ff0bf4` | the files that line reaches, and the guards | 229 passed, 2 failed, the same |
| `79eee199` | the files of the last commits, the replay's and the checkpoints' with them | 745 passed, 8 failed: they want leave to make links |
| `79eee199` with `7e5ae56e` | the fast tests of every file either side changed | 3,483 passed, 34 failed: 33 this machine's, and truth 7-999, green on `29c4e423` |
| `57199e7f` with `7e5ae56e` | twenty-five test files of both sides, slow ones with them, the known truths whole | 2,210 passed, 33 failed: 25 this machine's, and eight of the pace's |
| `29c4e423` | those eight of the pace, each on a fast core | 8 passed |

**The pace** falls under its floors here whenever Windows puts a run in the background on the processor's slow cores; see above.
