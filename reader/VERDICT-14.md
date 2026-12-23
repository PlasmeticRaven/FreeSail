# The reader's fourteenth verdict: bca3207b (the door's side) and 28991482

- **bca3207b (a variable for the desktop client's file): PASS WITH FINDINGS.** No must, two shoulds.
- **28991482 (a test of the cut call to an unlisted tool): PASS.** No must, no should.

Read on the stage e3a4fa58, where the files of both are as the builder left them, but for the trunk's own additions to `freesail/settings.py` and `freesail/ui/harbour.py`, which touch neither. OBSERVED unless I say READ. No desktop client and no agent program was started; every file written was a decoy.

## bca3207b

### What a player who sets it meets

I put a decoy of the client's own file in the platform's place, holding one server of its own, and another decoy where the variable pointed.

| | read from and written to | the client's own file |
|---|---|---|
| the variable names a file that is there | that file; its other server and settings kept; the old one beside it as `.bak` | untouched |
| it names a file that is not there | made, with its folders | untouched |
| the settings name a place too | the settings' place, as before; the variable's file untouched | untouched |
| the variable is empty | the platform's place, as before | written, as asked |

**Is anything still naming the platform's place?** No path is. In a browser, the Settings field shows the variable's file as what "empty" means, and "show the entries" and "Written to ..." name it; the state the doors tab is drawn from does too. One *sentence* still says otherwise: S1.

**The manual's line** says: "where the settings name no desktop client's file, `FREESAIL_DESKTOP_CONFIG` names one, and else it is the client's own in the platform's place". That is true, and the order is right.

### SHOULD

**S1. Nothing tells the player that the desktop client does not read this variable.** It is the game's name for a file, not the client's. A player who sets it writes the entries where their client never looks, and is told: "Written to (that file). Quit the desktop client fully and start it again." They do, and no FreeSail tools appear. Beside the field, the page's help still says "Empty: where the client keeps it", which is not so with the variable set. The page never names the variable, so a player who inherits it from a script has no word of why. Least mend: where the path is not the platform's own, say so beside it ("not where the desktop client keeps its file by default; the client reads its own"), and put the help right. The same is so of a place given in Settings, and older; but there the player typed it on that page. The manual's line wants the same half sentence.

**S2. A name the terminal did not fill in is taken as a path.** `$env:APPDATA/c.json` or `%APPDATA%/c.json`, written for the other kind of terminal, makes a folder of that name where the game was started, and says "Written to". The settings file's variable meets the same mistake with a plain sentence (`_UNFILLED` in `save_settings`). Inside the game's own folder the write is refused, but for being in the game's folder, which does not help the player (READ). Least mend: the same check in `write_desktop_config`.

### MAY

- **Blanks.** A variable of blanks alone is taken as a file named by blanks, and was made. A blank before the path makes it a path from the folder the game was started in.
- **A folder in place of a file** ends in an error of the server's and not in words. It is the same for a place in Settings (READ), and older.
- **No test holds that the page shows the variable's file.** With the harbour made to pass the variable over, the desktop, settings and guard tests passed. That the settings' place comes first *is* held, but only because the suite now sets the variable.

### What the message does not say

It says the variable names the file "as `FREESAIL_SETTINGS` names the settings file". The likeness stops there: the game reads its own settings, and the client does not read this. And it says no changed copies were made for this commit, which is so.

## 28991482

**Does it hold what it says?** Yes. Two plants of mine, each on that road, and both caught: the cut call booked as delivered; and the result kept, but the next call run all the same.

**Is it steady?** Yes. 35 runs, 21 of them three at a time: all passed, in 6 to 7 seconds each. One of the 35 ended with a warning, which I did not catch and could not bring back. It waits on events and not on the clock, but for the client's own time-out of 0.3 seconds, and it does not matter to the test how far the call has got when that comes.

**MAY.** It asks only for the brief's *heading* in what is handed on. With the kept result cut to its first 200 characters, it passed. Asking for something from the end as well ("== Sample at ") would hold that the brief came whole.

## What ran

Python 3.13, stand-ins only, on the stage: `test_settings`, `test_claude_door`, `test_outside_door`, fast and slow: 243 passed. The new test, 35 times. Five plants: three caught (the two above, and the variable put before the settings' place), two not (the page's file, the brief's end).

## Not checked

The shared file's side of bca3207b, which is the other reader's. The whole suite. Windows and the Mac: there I read only that the variable comes before the platform is asked. Whether any desktop client has a way of its own to be pointed at another file. The five commits not yet named: not read.
