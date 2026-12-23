d866d3ab PASS; 8ae65fbc PASS WITH FINDINGS; 91668d57 PASS: the save made at a model's leaving is now of a whole second, opens from its checkpoint, and sails on as the game did in every way I could compare; there is no MUST.

Read and played at 91668d57 on `claude/ships-scratch-officer-own-orders`, above da224d45. A new file beside `VERDICT-officer-80755670.md`. My reading is the play; the code's side is the other reader's. Python 3.11.18, Linux. The models were scripted stand-ins. "Tried" is played by me; "by reading" is not.

## In plain words

- A model that leaves by its own reply, aboard a consort or the first ship, now leaves a good save. So does one whose person is killed in her turn.
- The game taken up from it is the same game: not only the same logs and places, but every value I could compare, over three hundred thousand of them, at once and after half an hour. The second-short navigation is gone.
- Several leaving in one second leave one file, the fullest, under the game's own name, whichever ship is followed.
- The books and the upper yards no longer spoil a save.
- What is left is small and lies in rare places: a save that cannot be written, and a second that breaks.

## MUST and SHOULD

None.

## MAY

**B1 (8ae65fbc). A save that fails at the second's end is told as made.** Tried.
- The *Medusa*'s officer leaves by its own reply, and the file cannot be written (I put a folder in its place). The server's window says "Not done at the second's end: IsADirectoryError ...". The clock goes on, as the message says.
- But the log's line says "The game is saved", and the seat's list holds a file that is not there; the harbour's ending would name it (by reading). Before, and still when the leaving comes between two seconds, the error meets the caller instead.
- Least mend: the failure as a driver's line in the log too, and the path put on the seat's list by `then`.

**B2 (8ae65fbc). In a second that breaks, the file is named a second late, and the leaving is not in it.** Tried.
- The first ship's part breaks at 200 s, after the *Medusa*'s officer has left. The file is `freesail-seed7-tick200.json`, and what it holds ends at 199. It opens by replay, the log the same, and sails on.
- The officer is **still at the station** in it, since the broken second is out of the record. That is the rule of a fault, but a model that has withdrawn, for good perhaps, is stationed again in the game taken up.
- Least mend: the name taken when the file is written; and a word in the owner's line that the leaving of that second is not in it.

**B3 (older). A leaving between two seconds is not yet among the stations' acts in its own save.** Tried. It is noted a second late, at 201 for 200, in the game taken up. The station is released in it, the logs are the same, and nothing else differed.

## What was asked

**1. The fault itself.** Tried. Each opened from its checkpoint by a process just started, and sailed on half an hour.

| Leaving in the middle of a second | File | Opens | Differs at once | After 1,800 s |
|---|---|---|---|---|
| a consort's, `stand_down` | `seed7-tick181` | checkpoint | nothing | nothing |
| a consort's, `opt_out` | `seed7-tick181` | checkpoint | nothing | nothing |
| the first ship's | `seed7-tick180` | checkpoint | nothing | nothing |
| a one-ship game's | `seed7-tick180` | checkpoint | nothing | nothing |
| the *Medusa*'s, she followed | `seed7-tick181` | checkpoint | nothing | nothing |
| the first ship's, the *Medusa* followed | `seed7-tick181` | checkpoint | nothing | nothing |
| the *Nimble*'s, the *Medusa* followed | `seed7-tick240` | checkpoint | nothing | nothing |
| a consort's officer killed in her turn | `seed7-tick180` | checkpoint | nothing | nothing |
| the first ship's officer killed | `seed7-tick180` | checkpoint | nothing | nothing |

- **How I compared:** a script walked the two Worlds side by side, some 325,000 values with the squadron: every ship's log, place, navigation, reckoning, sails, people, work in hand and streams of chance. Left out: the chart, caches, and what the loader makes anew.
- **It can see the fault.** With the save written at once, as a wrong mend would, it found the *Sparrow*'s navigation a second short (120 seconds counted for 121), her place, her sun and her squadron's station; and after half an hour, the *Nimble* thirty-nine metres farther off her station than in the game itself.
- The deaths are the game's own `_station_killed`, called by me in her turn; no shot was fired.

**2. Officer and master of one ship in one second.** Tried, with either sampled first. The officer leaves at 181 s and the master speaks at 181 s. The master's words are in the save, and nothing differs. The master's station is held in it, the officer's released.

**3. Several in one second.** Tried.
- Two by their own replies (*Medusa*, *Nimble*); two by their replies and two stood down after that second (*Medusa* and the first ship, then *Nimble* and *Sparrow*); four by their replies with the *Medusa* followed. **One file each time,** `freesail-seed7-tick200.json`, every leaving in it. The first and third differ in nothing; the second only by B3.
- **Under the game's name,** whichever ship is followed.
- **The player's own saves:** the page's file (`/api/save`) is `freesail-seed7-tick150.json` with the first ship or the *Medusa* followed. It did not change; it always took the first ship's seed (by reading). A save the player names keeps the player's name. **What did change:** the watcher's save at the console, with a consort followed, was named by her seed (`seed212078501`) and is now the game's.

**4. What the leaving model is told, and when.** Tried.
- **Through the desk,** which comes between two seconds: "The station is released: stood down by the officer of the watch: its own word. The game is saved; nothing more is asked of you here." Both files are there when it is told.
- **In the middle of a second** (a model in the game's own process): when its leaving returns the file is not there, and at the second's end both are. The log's line says "The game is saved" a moment early.
- A page or a door takes the driver's lock, which is held through the second, so nobody could look between (by reading).
- The owner's line, with the digest, comes after the file is written, and is right.

**5. A second that breaks; a game ended.** Tried.
- One and two leaving in a second that then breaks: B2. One JSON file, no checkpoint beside it, opens by replay at 199, sails on.
- The game ended in the same second as a leaving, through the harbour's own page: one file, from its checkpoint, all four stations released, every ship's log as it was at the end.

**6. The books and the upper yards.** Tried, each opened by a new process and sailed on half an hour to the same log, **all from the checkpoint:** a sheet drafted and posted; `the books` only asked; the topgallant yards, the topgallant masts and the topmasts coming down, each saved as ordered and at ten minutes; the topgallant yards crossed again.

**7. The harbour's ending.** Tried, over the page, four stations of the squadron; the doors were stand-ins that release through the desk. "The models' stations were stood down, and the game as it stood then was saved as freesail-seed7-tick150, among your saves." The name once; the same with the *Medusa* followed, and with one gone before by its reply.

**8. What else changed that the messages do not say.** The console watcher's name, above. The owner's line comes at the second's end. I met nothing else.

## Tests

- `test_between_hulls.py`, `test_clock_fault.py`, `test_door_follows.py` and `test_harbour.py`, without the ten slow ones: 149 passed.
- The two new cases of `test_checkpoint.py`, and those of truth 7-606 for the book, the topgallant yards and the list's kin: passed.
- The rest of the census (truth 7-606) and of `test_checkpoint.py` I began and stopped, for its length. Nothing had failed.

## Not checked

- `claude/trial` at 64bfce88: I read the branch, not the stage.
- Windows; the whole run; the code's side.
- A disk truly full, and a second broken by anything but a fault I planted.
- Two threads leaving at once.
- A model's program run by the game: stand-ins only.
- Sailing on past half an hour.
