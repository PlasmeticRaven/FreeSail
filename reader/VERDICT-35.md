PASS

# Carried fault 425's mend, 7deb8803 on `claude/pkg-138`

Read and run at that hash, Python 3.11, each run under a time limit and the longer ones under a memory limit too. The older saves were made by the older builds themselves: gate m8a (a945f8c2) and the trunk f35ec208. Every model in it is a script; no agent program or desktop client was started, and no model's API called. My scripts are in `held-35/`.

**MUST: none. SHOULD: none.**

## (a) DOES IT DO WHAT IT SAYS, AND TOUCH NOBODY ELSE: yes, both

(Tried, by the game's own loader: every ship's marks in the checkpoint as read, and again as opened.) The same on the saves of both older builds.

| the save | the mend |
|---|---|
| another ship's captain let his station go aboard us | **marks taken off; "The rules-based captain has her again."** |
| OUR captain, a model, let his station go aboard the other | **marks taken off; "The station may be taken again."**, for ours has no intent |
| a prize's captain who had given an order, was fetched aboard us, and let his station go there | **marks taken off; the rules' captain has her** |
| the captain aboard his ship; paused | left as they were |
| the captain in the boat, on his way | left |
| away on a visit, kept; paused there; his deck lent before he went | left |
| our captain away on a visit, kept | left |
| our officer as a prize's captain; paused; let go in her | left |
| that prize's captain fetched aboard us, kept, with and without an order given before | left |
| the player's seat as a prize's captain | left |

- **The corner I went for:** in the older builds a prize's captain fetched back to us is named "officer of the watch, of the x, aboard the amazon", and his home is written as our watch. He still has the prize. The mend asks whose captain he is and not what he is called, and leaves her held.
- The same scenes saved by this build, and two more (a prize's captain who visits us by his own boat): nothing is changed in any. The nine kept saves of before: nothing is changed.
- *Silent:* by the builder's test. The player's seat with the mark ON: by the builder's test too; in my saves the mark was not on.

## (b) WHAT IS SAID AND WHERE: as it says

(Run, on three openings of m8a's saves.)
- The loader says it once. The next save, opened by its checkpoint or by replay, does not say it again.
- Both ships' logs are, at the opening, the logs that were saved.
- *Is the next save's replay the same as its checkpoint? No, by one line, and it says so.* By its checkpoint it is the unsaved game's to the last word, half an hour on. By replay the ships' places and marks were the same at every look; but her log has the line of the letting go that this build writes when the act is played again ("The captain's station of this ship was let go aboard the Amazon ..."). The replay says that it parted there. That comes of today's rules played over an older build's game, which is your 423, and not of this mend. In my runs the ship was held hove to the while. Where she is not, the replay's captain takes her up from the letting go, and hers from the opening, and their ways would part (read).

## (c) THE TESTS: each holds its part

| taken out or turned (`plants35.py`) | what fails |
|---|---|
| the mend not called | "commanded again", and the day at sea |
| whoever has the station is unmarked too | "somebody has is let alone" (all four), "leaves no ship so", the player's prize |
| one away on a visit not counted | "leaves no ship so" |
| the player's seat not counted | the player's prize |
| a line written in her log at the opening | "commanded again" |
| one let go counted as having it | "commanded again", the player's prize |

So with the mend taken out two of the five fail, the two that are of the fault. The other three guard against its reaching too far, and fail when it does.

## (d) THE COUNT MOVED, 9 to 10: PASSED

An addition alone. The folder at the commit before and at this one differs by the two files of `m8a-captain-let-go-on-a-visit` and nothing else: every other file is the same blob. The test still asks that none is lost, and the note in `docs/dev/TuningNotes.md` says what was done.

## WHAT RAN

`test_nobody_commanding`, `test_older_checkpoints`, `test_checkpoint`, with their slow tests, 2 workers: 49 passed, the day at sea among them. `ruff check .` and `ruff format --check .` clean.

## NOT CHECKED

- Builds older than m8a, but for the kept saves.
- The two files of the kept save as data, beyond what the loader reads: you have swept them.
- A captain wounded, a captive or dead at the save; a captain ashore.
- 433 and 423, by your brief. The rest of the suite.
