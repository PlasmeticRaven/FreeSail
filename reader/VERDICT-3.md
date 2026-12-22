PASS WITH FINDINGS

No musts. No game I sailed plays differently on the stage, no save is lost, and every save I made is the game that was played. Five shoulds, all about words or names. One is that a seat is still served the engine's words by one road (S1).

Third reading: 3fe9e455 and 1e23341c, on the stage 693285f8. 22 December 2026. Python 3.11.18, Linux. OBSERVED: I ran it and saw it. INFERRED: from the code. No agent program was started.

**The trunk I compared with.** Your message says the trunk's own tree is the stage's first parent. It is not. The first parent, e004af06, is an earlier trial tree with the lateen words' follow-up in it. The trunk is the SECOND parent, 362be90a. I used that. To weigh 1e23341c by itself I also set its tree beside the tree of the commit just before it.

# MUSTS

None.

# SHOULDS

**S1. A seat is still served the engine's words when a save is REFUSED. OBSERVED.** `freesail/ui/server.py`, `_save`, the `driver.refused` line. I saved from the page over an older pair, with the checkpoint failing and a game not replayed unasked. The line went into the ship's log whole: "Could not write ...: its checkpoint could not be written, and without it this game would not load unasked; the older save stands." A watcher (a fake) was served it. Least mend: as for the other sentence. Keep "Could not write NAME; the older save stands." in the line, and put the reason in its `alone`.

**S2. The new sentence cannot be followed as it stands. OBSERVED.** `freesail/core/replay.py`, `WANTS_ASKING`. See THE WORDS. It leaves out the file, and it does not say what will come back. Least mend: "It will load only by a replay you ask for, and may not come back as you played it: at the command line, py -m freesail --load "THE SAVE'S FILE" --replay-anyway", with the file's whole path written in.

**S3. A save's name without its folder and `.json` ends in a traceback at the command line. OBSERVED.** `--load kept --replay-anyway` gave the Python error for a missing file. `start_world` in `freesail/ui/console.py` catches a `ValueError` and not an `OSError`. By that code it is older than this package (INFERRED). But the new sentence now sends players there. Least mend: catch it, and say no such save was found.

**S4. The file is named by the ship followed, not by the game. OBSERVED.** `freesail/agents/remote.py`, `_saved_in`, and `agent_save_path` in the console. With the brig X followed and an officer aboard the game's own ship, the trunk wrote `freesail-seed7-tick361.json`; the stage writes `freesail-seed1981645795-tick361.json`. The comment says "the game's file". The save inside is right, and loads. Least mend: name it by the first ship's seed, as the page's download does.

**S5. The report has no line for my old S5. OBSERVED.** You say it is mended as a line in the report. `docs/design/Report-CarriedFault162.md` at 7538b19e, which is the branch's head as I write, has none; it may be written and not yet pushed. A replay under this build's rules may part from the game as played, and "slower to load" does not say so. No game is lost by it.

# 1. MY SHOULDS, BY NAME

| Old should | Now | What I tried |
|---|---|---|
| S1, "the older save stands" when it does not | Mended | OBSERVED. A folder that takes no new file, a read-only checkpoint, a game not replayed unasked: the save is written, and the player told how it loads. |
| S2, the words in a model's seat | Mended for a save that is written; NOT for one refused (new S1) | OBSERVED. A watcher, a captain and a director were seated and read the log: none was served "slower to load". |
| S3, the save in before its checkpoint is taken | Mended | OBSERVED. A process killed at 17 points under a new name. From the save's own move on, it loads by replay, the taking included. |
| S4, no way to ask on the page | Mended in words only | OBSERVED. The page still has no way; the sentence names the command line. See new S2. |
| S5, "slower to load" is not the whole | Not yet: no line in the report at the tip (new S5) | I read the report at 7538b19e |
| S6, only a refusal of permission tried again | Mended | OBSERVED. A move refused once with EINVAL is tried again and made. No room is raised at once, by the code and the truth's own test. |

The mend also closes a case I had not named. A checkpoint with no digest is now held to the log of a ship in its save. The trunk's saves have that log's end, and true pairs still load by checkpoint: OBSERVED with three saves made on the trunk.

# 2. THE WORDS

**"It will load only by a replay you ask for: start the game with --load and --replay-anyway at the command line." FAIL as it stands; the way it names works.**

I made such a save from the page, and did what the sentence says:

| Typed after `python -m freesail` | What came |
|---|---|
| `--load saves/kept.json --replay-anyway` | the game started, at its tick 5400 |
| `--load saves/kept.json` | refused, in words, naming --replay-anyway |
| `--load kept --replay-anyway` | a traceback |
| `--load --replay-anyway`, as the sentence reads | "error: argument --load: expected one argument" |

So it serves a player who knows that `--load` wants the save's file. A player on Windows who starts the game by `py -m freesail` could not follow it from the sentence alone. It does not say that the two are added to that command, nor that the file's path goes between them. A player with the download, who double-clicks `FreeSail`, has no command line in view; `FreeSail.cmd` does pass on what is typed after it. INFERRED for Windows.

**What came back was not the game that was played. OBSERVED.** The loader said so plainly: "Its replay parted from the game as it was played at ... tick 0. From there the Amazon's log is another game's from the same beginning." The sentence at the save should warn of this. The player still has the live game then, and could make room and save again.

**The page's sentence beside the log's line: PASS.** I drove the real page in a browser with the checkpoint made to fail. The player sees "Saved to ... Its checkpoint could not be written, so it will be slower to load." on the line, and again after the page is loaded afresh. The log's own text ends at the digest. A seat's lines carry the text and never the `data`. The roads to a seat that I tried are the reason it is woken by, its sample's lines, and `read_log`. The one road left is S1.

# 3. THE SHARED CORE, 1e23341c: PASS

**Four scenarios, one hour each, second by second. OBSERVED.** Full and by, a tack, a wear, and coming to an anchor. The logs are the same line for line, and a digest of the ship's motion taken every second is the same, on the trunk and on the stage. They are the same again on the tree of this commit and the tree just before it.

| Scenario | Seconds with a ramp in hand | Lines | Trunk and stage |
|---|---|---|---|
| gate-5b-passage: tacked 1788, wore 2884, anchored 3287 | 738 | 218 | the same |
| lesson-falmouth: tacked 1498, wore 2552, anchored 3108 | 515 | 133 | the same |
| squadron, with her other ships' logs: tacked 1297, wore 2223, anchored 2960 | 555 | 202 | the same |
| smack-falmouth: the bowsprit reefed and rigged out | 1007 | 52 | the same |

Three evolutions in the game's files have a ramp: bracing a yard, reefing a bowsprit, rigging one out. All three were in flight.

**A save in the middle of a ramp, from the trunk to the stage. OBSERVED.** Three saves on the trunk: two in the bracing (yards at 0.67 and 0.53 of their way), one in the reefing (0.14). Each loaded on the stage by its checkpoint, and again without it by replay. Sailed on 900 seconds, all six had the log, the motion, the yards' angles and the spars' lengths of the trunk's own game sailed on.

**What an expression reaches.** The 116 evolution files hold 27 different paths. They start from the ship's motion, a sail, a spar, a yard, a line, or four plain parameters. I set a recorder in the new function and ran 13 test files of ships and evolutions: 765 passed. It met sails, spars, the ship's motion and plain dictionaries, and refused nothing but the one hidden name a test plants. OBSERVED. So I found no evolution of the game that it stops.

# 4. SAVES "AS THE WORLD STANDS BETWEEN TWO TICKS": PASS, but for the name (S4)

The same game saved by each door, on the trunk, on the stage before 3fe9e455, and on this stage. Each save was loaded and sailed on beside the game itself for 300 seconds and more. OBSERVED.

| Asked from | What is written | When | How it loads: trunk, then stage |
|---|---|---|---|
| The page, her own ship followed, and X followed | the same save on all three | the same tick | checkpoint, checkpoint |
| The console, the same two | the same save on all three | the same tick | checkpoint, checkpoint |
| An officer aboard her own, between ticks and in her turn | the same as before 3fe9e455 | the same tick | replay, checkpoint |
| An officer aboard X, between ticks | the same as before; the file now `seed7`, was X's seed | the same tick | replay, checkpoint |
| An officer aboard X, in X's own turn | the same as before; the file now `seed7` | the same tick | replay (and so still before 3fe9e455), checkpoint |

None is later and none is refused. The saves of a station differ from the trunk's in their fields by package 138's earlier work, which I did not read.

What is different, besides the way they load:
- **The digest told** for a station aboard X is now the followed ship's, not X's. It is the one the loaded game shows.
- **The file's name**, as in the table, and S4.
- **Two stations of two ships that stand down at one tick** now have one name for their files, where they had two. The second is saved over the first. Both are the same game at the same tick, so nothing is lost. INFERRED.

The page's saves and their games differ after the save by one line, the "Saved to" line itself, which is written after the file. It is so on all three trees.

# FOUND ON THE WAY, NOT THIS PACKAGE'S

The page fails on the kept save `m5c-c-37d-officer-tick5400`: "'Ship' object has no attribute 'guns'", from `ship_graph` in `freesail/api/queries.py`. A ship from a checkpoint that old has no guns, and nothing gives her any. The trunk does the same. OBSERVED on both.

# WHAT RAN

On the stage, `-p no:cacheprovider --slow`:

| File | Line |
|---|---|
| tests/test_save_in_place.py | 38 passed |
| tests/test_station_saves.py | 10 passed |
| tests/test_slots.py | 13 passed |
| tests/test_checkpoint_rulings.py | 23 passed |
| tests/test_checkpoint.py | 21 passed |
| tests/test_replay.py | 22 passed |
| tests/test_evolutions.py | 97 passed |

With the recorder, fast tier: hulls, evolutions, studding, tackle_orders, settee, schooner_mast, ships, catalogue, boat_towed, neufchatel, bilander, indefatigable, fishing: 765 passed.

# NOT DONE

- Nothing on Windows.
- Neither tier whole.
- eedde016, 35df44d8 and 7538b19e were not read; they are not in your list for me.
- What 1e23341c lets through was left to the checkpoint's reader, as you asked.
- The mends I propose were not tried.
