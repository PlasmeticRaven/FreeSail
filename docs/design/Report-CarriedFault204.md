# Carried fault 204: what a world can hold, a checkpoint may hold

Package 138's builder, 22 December 2026, from the trunk at 007818f6.

## 1. The fault, and what else was missing

A checkpoint's loader admits an exact list of names (`freesail/core/checkpoint_names.py`). The list was written from a census of the games the tool plays, with the kin of what it met, and the kin spread only from modules the census had met. A module no game of it touched never came up.

Eight classes the game keeps on a thing a world holds were not on it. Each was run, and refused:

| Class | Held |
|---|---|
| `world.books.Books`, `Book` | once a book is drafted, for the rest of the game |
| `orders.crew.WatchCall` | "call the watch", while the hands are coming up |
| `evolutions.scripts._Rig` | the upper masts sent down or up, while the work goes on |
| `evolutions.scripts.StuddingSailsIn` | a tack or a wear, while the studding sails are taken in first |
| `evolutions.scripts.LateenChange` | a tack, a wear or their kin, while the lateens are shifted (a tartane wearing: from 262 s after the order to 757 s) |
| `evolutions.scripts.SetteeChange` | the same, of a settee |
| `agents.tripwires.Tripwire` | a station standing by for its ship's way, the depth, the speed, the wind, or a sail or a point near: until it wakes |

The eighth is my reader's find: my first hash had it among the classes let go inside one call, and it is not. `LateenChange` and `SetteeChange` were left off by a ruling on package 90, which weighed the load alone. The lead overturned it on 22 December (06:47 UTC) for what §2 shows.

## 2. What the refusal cost, run before the mend

- **The load:** by the journal from the start, as the entry says.
- **The director's dry run:** every order answered "it could not be tried: the world could not be copied to try it (CheckpointRefused)". Run with a book drafted, a lateen being shifted and a settee being changed; by the reader, with a station standing by (on my first hash, `Tripwire` still off the list).
- **A world order** was performed on the world itself with no trial. One that failed inside left what it had done:
  - with a book drafted, a passenger whose station then refused him (truth 7-652's scene): "failed part-way, and what it had done by then stands", and he was aboard;
  - with a lateen or a settee in hand, and by the reader with a station standing by, a merchant brig put on the sea and an error made to follow it: the same words, and the brig stood on the sea.
- **A director's order is judged** on the world itself where there is no copy (`director._judged_on`). Read, not run.

With the mend each order is tried on the copy, says "nothing of it was done", and leaves nothing.

## 3. The check

It begins from the game's design and not from what was played (`tools/checkpoint_names.py`):
- `game_classes` reads every class out of the source of every file under `freesail/`: 476 on this trunk (340 on the list; the rest left off, the errors by their kind and every other by name). A class inside a class, under an `if` or a `try`, in `__main__`, in a module nothing imports or inside a function is read like any other.
- Each must be on the list, or in `LEFT_OFF` by its name, under the reason it is in no checkpoint. An error (a class that is an exception) is left off by its kind, with no row. No place is ruled whole: `agents.tripwires` would have been, in one line, and its one class is held. A class that is none of these fails truth 7-999 the day it is written, whatever is played. One that is both fails too, and so does a name left off that is no class any more. A class made inside a function is asked after like any other: no pickle can name one, and a world that held it would have no checkpoint and no copy, with nothing said. The four there are today are the interface's.
- `HELD` names what a world holds that no game of the census has shown, with where it is held. The tool writes it with the rest; `--rulings --write` does so without a census. The tool will not write while a class is ruled on by nobody.

Nothing is admitted by its module: the list gained the eight names and no other, by the tool.

**Why it cannot miss a class quietly:** it does not ask whether a class was met. What is left is a person's: a wrong ruling, which stands by name with its reason. `Tripwire` was one, for an hour. My scan for it followed a class to where it is stored only when made in the same function, and that one is handed over by a call and kept in a pair. My reader found it by hand, then followed by a script every value whose maker is annotated or builds the class directly, and found no other.

**What a builder is told** (`python tools/checkpoint_names.py --rulings` prints it too, for every class of its tree, and writes nothing): "freesail.world.weather.Barometer is ruled on by nobody. If a world can hold one, add it to HELD in tools/checkpoint_names.py and run: python tools/checkpoint_names.py --rulings --write. If none ever does, add it to LEFT_OFF there, under its reason." My first form of the test failed with the whole of both lists and no name.

**What the rule by kind does not catch:** an error that a world does come to hold. Nobody is asked, and its game's checkpoint is refused at the load, by its name, as any unruled class's is; it goes in `HELD` then. A guard at each save, which would say it when it is written, is booked as a hash of its own.

**What it cannot see:**
- **a function kept on a thing the world holds,** and another library's class. I looked for both once, by the code: every value stored on an attribute, in a mapping or a list, or handed to a listed class. No library's class was found that the list lacks, and one function: `api.session.attach_crew`, which a replay's ship carries until her World is made and takes off. It is not a standing check;
- **whether a ruling is right,** as above. I also ran some of the suite with a recorder on every world it made, at a class's first tick alive, every half hour and at each test's end: it was too slow to finish, and in what it did run it met only the books. It also said once that a world could not be read back ("AttributeError: world"). I took the recorder for the cause; the lead's reader found the true one. A copy rooted at a hull and not at the World never reads back, and the game's own doors made such copies: carried fault 223, §7.

## 4. The tests

`tests/test_checkpoint_rulings.py`, truth 7-999:
- every class is ruled on; none is missed for where it is written; the reading finds every class an import finds;
- a class written into a copy of the game is named, with what to do: one of `freesail/world`, one of `freesail/agents`, one of `freesail/ui`, one inside a function; and an error and an error's kin ask for nothing;
- **a game saved with it in hand goes on as the game never saved** (slow, eight: the xebec probe's lateens, the tartane's, a settee, the studding sails, the topgallant masts, a watch coming up, a stand-by for her way, a book). Saved at the thing's first second, midway and in its last, and loaded from the checkpoint, the game is compared second by second to two minutes past the end with the one never saved: its log, the ship's motion, every sail and spar, the work in hand, the stations' words, and the thing itself with its lists and tables. Every hand of the crew is compared too. The lines, the stores, the weather and the other ships are compared only so far as the log speaks of them. The stand-by is compared through the second of its waking, after which only a model could go on. The same save loaded by its journal agrees with both. A copy is made at each;
- **a world order is tried before it is done** with a book drafted, and (slow) with a lateen and a settee in hand: the dry run answers, and one that fails inside leaves nothing;
- a refused checkpoint is said in the game's words.

The first, the eight and the three orders fail on the old list. My reader compared the whole of the two games, but for the chart, the hooks and the load's own marks, 40 s in and 700 s later, for the watch, the masts, the book, the tartane and the settee: no difference.

**One test's last lines changed** (`tests/test_lateen_whole.py`, `test_the_change_is_built_only_when_a_lateen_is_to_be_shifted`), on the lead's word:
- **old:** `with pytest.raises(replay.CheckpointRefused, match="LateenChange")`: a tack 100 s on, its checkpoint refused as it is loaded;
- **new:** the same tack, its checkpoint loaded, the change in hand with its sails, its seconds left, its side, and the yards in hand and waiting the same.

What its name says it holds is as it was. Its description said that no checkpoint of the game's own holds one; it says now that one does. The class's own description in `scripts.py` said the same and is corrected.

## 5. The words of a refusal

- **old:** "the checkpoint beside it could not be read (CheckpointRefused: the checkpoint names freesail.world.books.Books, which a checkpoint may not hold)"
- **new:** "the checkpoint beside it could not be read (it holds a thing of a kind a checkpoint may not hold, 'Books')"

The dry run says the same where it said "(CheckpointRefused)". The class's own name is left in, for whoever has to mend it, and the refusal keeps the module (`CheckpointRefused.module`), since two classes of the game may have one name. An error of any other kind keeps its engine's name in both places: that is more than a line or two, and is not taken.

## 6. What ran, and the reader

Python 3.11.18.
- Lint and format, the whole tree: clean.
- **Fast and slow, on 5442f2ba: 1,032 passed**: `test_checkpoint_rulings`, `checkpoint`, `replay`, `boarding_checkpoint`, `weigh_signals_checkpoint`, `boat_towed`, `extra_stores`, `conftest_lists`, `lateen_whole`, `director`, `token_doors`, `downloads`; and known truths 7.605 to 7.608 and 7.652: **72 passed**.
- After it only `tests/test_checkpoint_rulings.py` and this report changed; that file again, whole: 15 passed.
- The words and the rule by kind came last, in the tool and the same test file: that file whole again, and `test_checkpoint`, `test_conftest_lists`, `test_downloads`, `test_extra_stores`, `test_boat_towed`: 214 passed.
- Left out: both tiers whole, every other slow test, and the tool's long census (`--write` without `--rulings`), which finds what the games it plays hold and is no part of the new check.

**An independent reader** read it twice. On f260ba19, two musts: `Tripwire` ruled off and held; a class made in a function said to be a loud failure and a quiet one. Both are mended. On 5442f2ba, none; two of the eight scenes could pass wrongly (the stand-by with its watch's memory lost, the watch with copies of the crew's hands). Both compare more now, and both fail with the reader's faults planted. It passed the changed lines of `test_the_change_is_built_only_when_a_lateen_is_to_be_shifted`, old beside new. It has not read what came after: those two mends to the tests, this report's corrections, and the words and the rule by kind (the lead's asks of 22 December, 09:17).

## 7. What the second reader found besides (the lead's asks of 22 December, 09:31)

**A saved line was a program.** `SetteeChange.hoisted_words`, which this work lets into a checkpoint, and an evolution's lines, which were always in one, went through the language's own formatting. There a slot may walk from a value to its module and to whatever the process holds, and the line is written in the log. Two more were open beside the reader's two: a captain's book, whose lines are saved with his doctrine, and the refusal a consent drill's harness keeps. All four are filled by plain replacement now (`freesail/core/slots.py`): a slot is a name in braces, and anything else is left as written. Every line of `data/evolutions` and `data/captains` is filled as it was. `tests/test_slots.py`, with harmless walks; the four roads fail there on the code of before. No crafted checkpoint was made. I looked at every other call of the formatting in the game outside the interface: each is given a line of the code or of a data file read at the time.

**Carried fault 223: a station's own save never loaded from its checkpoint.** When a model stands down, or a door saves for it, the saver is given the harness's `world`, which is its hull. The checkpoint was of what it was given; read back, the World was built before the hull had one, and the game was replayed from its start. It was so at all four doors that save for a station (the runner, a seat at the desk, the desk by itself, the console's watcher), and aboard any ship. The saving now takes the World of whatever it is given (`save_and_say`, `write_checkpoint`). Truth 7-998, `tests/test_station_saves.py`: each door, aboard the frigate and aboard the brig, a station stood down; the save loads from its checkpoint and is the game sailed on, second by second for five minutes, both hulls. All eight fail on the code of before.

**What ran on the tip that holds all of this, 2c508488:** 2,036 tests passed with 2 expected failures, and 114 known truths with 1; the files and what was left out are in `Report-CarriedFault162.md` §5. No reader has read this section's changes yet.

## 8. The checkpoint's reader, a second time (22 December, 11:56)

PASS WITH FINDINGS, no must.

**The fifth road: a saved expression is evaluated.** A work in hand is kept with the read trees of its conditions and of what its steps set. By one from elsewhere a walk could begin at whatever the work was given and read, or set, whatever the game holds. Now what an expression may read and set is said, and nothing else is (`expr.of_a_ship`): nothing, a mapping, a plain value, or an instance of a class of `freesail.ship`. A hidden name is refused of any.

- **More than the reader's one line:** a step's gradual change (`ramp`) read and set an attribute by the language's own `getattr` and `setattr`, past both the evaluator and `_assign`, a hidden name too. The same check stands at both. And a ramp that cannot be applied ends its work, said, where it would have stopped the tick.
- **The first form of the rule said what was refused, and let a class by:** by one from elsewhere a figure of the World's class was changed for every game after it in the program (the reader's M3). A stand-in in `tests/test_evolutions.py` is a kind of a ship's part now; what that test asserts is as it was.
- **A crafted step spoils its own work alone:** whatever error its reading or its applying raises ends the work, said, and the second goes on (the reader's S2).
- **The sweep:** every evolution of steps on every part of every ship's file, both sides, 24 ships and 46 evolutions, 2,476,176 expressions: none refused.
- **The game's own files lose nothing:** their 116 evolutions hold 192 such reads, all of a sail, a yard, a spar, a line, the ship's motion or the work's own `params`.
- `tests/test_slots.py`, twenty-six more: by a condition, a line, what is set and what is changed gradually, each from the World, a class, a class of a ship's, a module and a function; and six crafted steps. The walks are harmless.

**An error that carries more than its words is asked for by name.** By its kind an error is left off only where neither it nor any of the game's errors it is a kind of has a field or a method of its own. Seven carry more, each ruled off by name. Two more cases of truth 7-999.

**OldNotes** has its own reason: made for one replay, and on no World at any time.

**A station's save told another ship's digest,** and was named by her seed (S4). The desk's two savers and the console's watcher take the game's own.

**And worse, found in looking at it: fault 223 was not wholly mended.** A station on a second ship that stands down in its own turn, and not by a door, acts within her tick, with her the ship the World reads. The checkpoint was then kept with her log's digest for the game's, and refused at the load: replayed from the beginning again. Every save is made now with the followed ship current (`hulls.at_rest`); and see §9.

What ran: `Report-CarriedFault162.md` §6.

## 9. The same reader, a third time (22 December, 13:28)

FAIL on 7538b19e, three musts. The third is in §8 above.

**A station stood down and saved could not be taken again after a load** (M1). The save is made while the reply that stands it down is being taken; the checkpoint kept the mark of that, and the next model was asked for nothing, ever. No reply is in hand after a load: the marks are cleared there, so older checkpoints are mended by it too. Truth 7-998: stood down in its own turn, and by a door between two ticks; saved, loaded, taken again, and asked as often as the game never saved.

**A save made in the middle of the World's second loaded as another game** (M2). A second ship's tick runs within the followed ship's, and what the followed ship had still to do in that second was not in the checkpoint: at eleven o'clock the six bells, and the heave of the log. By the lead's ruling such a save has no checkpoint now, and its replay is the game played.

- **What a player loses:** the quick load of a save that a station made in its own turn. The door says: "It was made in the middle of a second and has no checkpoint, so it will be slower to load."
- **But a game this build would not replay unasked keeps its checkpoint,** a second short, for it has no other road. It is marked so in its header, and the player is told at the save and at the load: "It was made in the middle of a second. What the other ships had still to do in that second (a bell, a heave of the log, a standing order due then) is not in it, and the game loaded goes on without it." (The reader's words, from its fourth verdict, 14:28: the first form said neither what is lost nor anything at the load.) A test: the reader's case, on the kept save of package 37d. The mend at the cause, the save put off to the second's end, is carried fault 236.
- **Found in testing it: the replay was called another game's.** The save counted the followed ship's log at half a second, and the replay finishes the second. A save made so holds each log to the lines it has, by a mark at the last, and not to its end (`world.log_checks`).
- **The digest a door tells for such a save** is the log's at half a second, and the replay prints another where the second had more to write. It stands, for carried fault 236.
- Truth 7-998: a station aboard either ship, either followed, stood down at eleven: line for line the game played, half an hour on, both ships, the bells struck, and no word of a parting.

**The file's name** has the game's seed whichever ship is followed (S3). **Not taken:** a checkpoint from before the digest, beside another game's save, where the followed second ship's log is the same in both (S1); after the cut, by the lead's word.

**The reader's fourth verdict** (14:28), on dbb53271: PASS WITH FINDINGS, the three musts mended and one left, at that exception, mended above. It carried the save on the hour to two in the afternoon, both ways about: every line, both digests and both ships' places the same by replay. Four checkpoints written before are cured on loading. The loader's check passes no parting as the game played; what the save could not know, it says is not checked. No true evolution reads a list or a tuple by a dot, the tests' own rigs among them. Taken after it: two more errors a crafted step may raise (a figure without end, a tree cut short) end its own work and not the second.
