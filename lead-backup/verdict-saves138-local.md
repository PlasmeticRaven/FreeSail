PASS, by the tip 289d1f9c (worktree wt138s, 79283e87), read against the trunk f35ec208 and against wt138r (fae628dd). No must found.

# One reading: the older saves through package 138

Every save that was loaded opens: 44 of the 53 files, and the other nine are exact beginnings of games that were loaded. None that the trunk opens is refused. In no save compared is the player in another place or another ship, or his purse another. **Two saves that the trunk refuses with a bare error now open** (21 December, the third; 24 December, the twenty-first).

"Observed" is what I ran; "by reading" is said where it is only that.

## How it was read

- Saves are numbered by file name within each date, folders of one date taken together. The save of 23 December is the same file, by its sha256, as the 24 December, twenty-first. Its row serves both.
- **No older save has a checkpoint file.** "By checkpoint" therefore means: the game was replayed, saved with its checkpoint in my folder, read back, and compared; then both were run 300 seconds and compared again. As a second road, the tip read 30 checkpoints that the TRUNK had written of these games: no difference in any, and the one line said (another build wrote it, the game goes on under this one's rules) is true.
- "By replay" is the plain load, with no option.
- "Same as the trunk" compares: where the player is and who he is, ship followed, tick, purse, position, stations, and each crewed hull's log digest, ship-lost flag and purse. It was compared again after 300 seconds.
- "The save's own word" on where the player is: no older save has the new field. It is taken from the save's orders, station acts and recorded lines. Where nothing in the save sends him from his ship, "his ship" is the word.
- **Trees.** 14 saves were loaded on both wt138r and wt138s: state and words the same in all 14. After the second message I went on with wt138s only, so the rows marked T were not loaded on wt138r. Rows marked R were loaded on wt138r and not on wt138s.
- **No save is of an observed game** (read as data: each has a ship of its own). By reading, the one statement of 289d1f9c is not reached for any of them as they stand, since it needs the save to hold the player's moves, a field none has. It is reached by a save made afterwards. Two such, written on wt138r (24 December, eighteenth and twenty-first), were replayed on both trees: the same game. The words differ only in the first line, which names the build, and it is true on each.

## The table

Ck = by checkpoint. Rp = by replay. Unchecked = the loader says the save was made before its log was marked, so its replay cannot be checked; that is true. Parting = a parting is said.

### 17 December

| No. | Tick | Ck | Rp | Where the player is | Words true | Same as the trunk | Words, wt138r beside wt138s |
|---|---|---|---|---|---|---|---|
| 1 | 696969 | yes | yes | his ship, as the save | yes, unchecked | not compared | T |
| 2 | 113394 | yes | yes | his ship, as the save | yes, a ship never crewed | yes | T |
| 3 | 102975 | yes | yes | his ship, as the save | yes, unchecked | yes | T |
| 4 | 55154 | yes | yes | his ship, as the save | yes, unchecked | yes | R |
| 5 | 66249 | yes | yes | his ship, home after a passage away | yes, unchecked | yes | T |
| 6 | 293833 | yes | yes | his ship, as the save | yes, a ship never crewed | not compared | T |
| 7 | 417766 | yes | yes | his ship, as the save | one clause not (FOR LATER 1) | the state yes; the words fuller (below) | T |
| 8 | 139724 | yes | yes | his ship, as the save | yes, unchecked | yes | T |
| 9 | 213079 | yes | yes | his ship, as the save | yes, unchecked | yes | T |
| 10 | 49153 | yes | yes | no person of the player's in this game | yes, one journal entry left out, said | yes, but for that entry | the same |
| 11 | 10448 | yes | yes | his ship, as the save | yes, unchecked | yes | the same; no parting said on either |
| 12 | 292231 | yes | yes | his ship, as the save | yes, unchecked | not compared | T |
| 13 | 70506 | yes | yes | his ship, as the save | yes, unchecked | place, ship, purse yes; **the player's person no, for the better** (below) | T |
| 14 | 63648 | yes | yes | his ship, as the save | yes, unchecked | yes | T |
| 15 | 90009 | yes | yes | his ship, as the save | yes | yes | T |
| 16 | 18547 | yes | yes | his ship, as the save | yes, unchecked | yes | R |
| 17 | 19365 | yes | yes | his ship, the same as on the trunk | yes, doubled entries kept once | yes, but for two such | the same |
| 18 | 13569 | yes | yes | his ship, as the save | yes, unchecked | yes | the same; no parting said on either |
| 19 | 26633 | yes | yes | the other ship he had gone to, as the save | yes, two doubled entries kept once, said | yes | the same |
| 20 | 39560 | yes | yes | his ship, home after a passage away | one clause not (FOR LATER 1) | place, ship, purse yes; two hulls' logs no, for the better (below) | the same |
| 21 | 92600 | yes | yes | the ship he had gone to, as the save | yes, unchecked | place, ship, purse yes; **the player's person no, for the better** (below) | the same; no parting said on either |

### 21 December

| No. | Tick | Ck | Rp | Where the player is | Words true | Same as the trunk | Words, wt138r beside wt138s |
|---|---|---|---|---|---|---|---|
| 1 | 59169 | yes | yes | his ship, as the save | yes, parting at 0; two journal entries left out, said | yes, but for those entries | the same |
| 2 | 33737 | yes | yes | his ship, as the save | yes, parting between 0 and 62 | yes | the same |
| 3 | 124533 | yes | yes | his ship, home after three passages in the launch, as the save's orders have them | yes in what is said, parting between 0 and 60; a loss is not said (FOR LATER 2) | **the trunk refuses it** | T |
| 4 | 214234 | yes | yes | his ship | yes, parting between 32596 and 32877 | yes; on both she lies off the port, not in it, after the parting said | T |

### 24 December (and 23 December, see above)

| No. | Tick | Ck | Rp | Where the player is | Words true | Same as the trunk | Words, wt138r beside wt138s |
|---|---|---|---|---|---|---|---|
| 1, 4, 7, 9, 11, 13, 15, 16 | 30660 to 31691 | not loaded | not loaded | - | - | - | each is an exact beginning of No. 24 |
| 2 | 31723 | yes | yes | his ship | yes, parting | not compared (also a beginning of No. 24) | T |
| 3 | 3994 | yes | yes | his ship, as the save | yes, parting | yes | the same |
| 5, 8, 10, 12, 14, 17 | 4056 | yes | yes | his ship | yes, parting | not compared | T |
| 6 | 18018 | yes | yes | his ship, as the save | yes, parting 10 to 60 | yes; journals fuller (below) | T |
| 18 | 43973 | yes | yes | in the boat of his lost ship, as the save | yes, parting 20400 to 21000 | yes | the same |
| 19 | 288372 | yes | yes | his ship, as the save | yes, parting 360 to 600 | not compared; No. 20 is its beginning | T |
| 20 | 144817 | yes | yes | his ship, as the save | yes, parting 360 to 600 | yes | T |
| 21 | 17698 | yes | yes | the ship he had gone to, as the save | yes, two ships lost in the replay, nine orders left out | **the trunk refuses it** | the same |
| 22 | 4050 | yes | yes | his ship, as the save | yes, parting | yes | the same |
| 23 | 8919 | yes | yes | his ship, as the save | yes, parting | yes | the same |
| 24 | 33583 | yes | yes | his ship, as the save | yes, parting 10 to 60 | yes; journals fuller (below) | T |
| 25 | 510579 | yes | yes | his ship, home after passages away | yes, parting 58200 to 58800 | yes | T |
| 26 | 479155 | not loaded | not loaded | - | - | - | an exact beginning of No. 25 |
| 27 | 56736 | yes | yes | the other ship he had gone to, as the save | yes, parting 3879 to 3999 | yes | T |
| 28 | 126093 | yes | yes | his ship, as the save | yes, parting 4200 to 4570 | yes | T |

The words of partings on wt138r and wt138s are the same line for line in every row marked "the same" (the build's number in the first line aside).

## Where the tip differs from the trunk, each time for the better

- **17 December, 13 and 21: the player is another man.** On the trunk the people of the first ship are not made until something asks for them. On the tip `World.tick` asks from tick 0, so the shot falls on other men. For No. 13 the save's own recorded line at tick 1102 says the captain is killed: on the tip he is, and the player goes on as the first lieutenant; on the trunk he lives, against the save. For No. 21 the trunk makes the player a man whom the butcher's bill has as dead; on the tip he is the captain, as in the save's own line at 2880. This is an effect of package 138 that its own text does not name.
- **17 December, 20.** The tip does not play what two visitors did aboard a ship they never reached in the replay, and says so; the trunk plays it. The tip is nearer to the play's journals (650 entries missing under their stations' names against 784; the same nine distinct entries lost on both).
- **17 December, 7.** At tick 384420 a ship is gone in the replay. The tip says so and keeps her stations' journals (8 distinct entries lost of 716, none a station's note). The trunk loses 139, 16 of them notes, and says nothing.
- **24 December, 6 and 24.** The tip keeps under their own stations 306 journal entries (39 notes) that the trunk puts under others.

## MUST

None.

## FOR LATER

1. **"was the play's until" is said of a log that cannot be checked** (17 December, 7 and 20). The loader says first that the save was made before its log was marked and cannot be checked, and a few lines on that "the log is not touched by it, and was the play's until ... tick 384420" (7421 for No. 20). Nothing shows that. `freesail/core/replay.py`, line 2542 in wt138s, in the branch for a parting the replay knows of itself; it does not look at `unmarked`. For No. 20 the trunk says "is as replayed", which is true, so this is new with 138. A should: it is a word of the loader's, which 138 claims to be true. No game is touched by it.
2. **A station's notes left out and not said** (21 December, 3). After the load, 83 entries of one station are in no journal of the next save: 36 notes, 4 of command, 3 of the deck and 40 stand-by lines; and five words kept for a station. The notes' words are still in the save's station acts. The loader says the game parted, but not that these are left out, as it does for other saves. No regression: the trunk does not open this save.
3. The effect on who is hurt (17 December, 13 and 21) deserves a line in the package's notes: a game first played on the trunk or older may now replay with other men killed.

## NOT UNDER READING

Carried fault 393. Partings by another system or other rules, the same on the trunk. The conduct of play beyond 300 seconds.

## What I did not check

- Nine saves of 24 December were not loaded: 1, 4, 7, 9, 11, 13, 15, 16 and 26. As data, the orders of each are an exact beginning of those of No. 24 (No. 25 for No. 26); so are the station acts of the first eight. Both longer games were loaded on both trees.
- No comparison with the trunk for 17 December 1, 6 and 12, and 24 December 2, 5, 8, 10, 12, 14, 17 and 19. They open and run on the tip, and the player is in his ship. No. 6 is an exact beginning, orders and acts, of No. 7, which was compared.
- The loader's offer to load No. 7 of 17 December with `--until 384359` was not tried.
- The words about an unmarked save's replay ("cannot be checked") mean what they say: for those saves neither the loader nor I can show that the replay is the game as it was played.
- Everything ran on Linux; the saves were made on another system.
- No model was called: what a station does after such a load was not read.

## Before and after the container's restart (about 17:48 UTC)

- **Before:** all loads but those named next. Each had ended and written its whole result; none is taken from a program that was killed.
- **Killed by the restart, and run again from the beginning:** 17 December 1 on the tip; 24 December 20 on the trunk.
- **After:** those two; on the trunk 17 December 2, 3, 8, 9 and 24 December 25; and the 30 readings of the trunk's checkpoints by the tip. That set left out 17 December 9.

At most two loads ran at once, each under 7 GB and 9000 seconds. The checkpoint readings ran one at a time beside a single load. Saves were read by the game's loader or as data only. My copies, scripts, outputs and trunk worktree are removed; wt138r, wt138s and the originals are unchanged.
