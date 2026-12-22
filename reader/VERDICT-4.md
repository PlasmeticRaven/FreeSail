PASS WITH FINDINGS

No musts. My five points are mended. The sentence, typed exactly as printed, starts the game. Four shoulds, two of them older than this package.

Fourth reading: dbb53271, and the parts of 0778e5df you asked about, on the stage 9c004bfb. The trunk is its second parent, 13b1e128. 22 December 2026. Python 3.11.18, Linux. OBSERVED: I ran it and saw it. INFERRED: from the code. No agent program was started.

# MUSTS

None.

# SHOULDS

**S1. A player with the download has no "line that starts the game". INFERRED.** That player double-clicks `FreeSail`. `START HERE.txt` tells of no line to type. The launcher does pass on what is typed after it (`%*`), but nothing tells the player so. Least mend: four lines in `tools/bundle/START-HERE-windows.txt`, "To start the game with words added": close the game, open the folder, type `cmd` in the folder window's address bar, then `FreeSail.cmd` and the words. The sentence itself can stand.

**S2. The console's `save` cuts a name at its first space. OBSERVED, on the trunk too.** `save my game.json` writes a file named `my`. `save "my games/a.json"` writes one named `"my`, with the quote in the name. The console says so truly: "Saved to my". But for a game not replayed unasked, the second puts a quote in the middle of the path in the new sentence, and the line cannot be typed. The page takes spaces well. `freesail/ui/console.py`, the `save` command, which uses the first word alone. Least mend: take the whole of the line after `save`, less its outer quotes, as the page does.

**S3. A station that stands down of its own accord always leaves a save that is slow to load. OBSERVED for the road, INFERRED for the cost.** Its own turn is always inside a second, so by 0778e5df it has no checkpoint. The replay is right in every case I tried. But the longest kept game took 23 minutes to replay on this machine (my first reading). For a game begun under another build, the replay is by this build's rules and may part from the game played. The trunk replayed these saves too, so no player loses by it. Better: when a save is asked inside a second, make it at the second's end, with its checkpoint.

**S4. Two refusals still have their reason in the ship's log. OBSERVED.** A place that is refused ("The game is saved in the saves place (...), not elsewhere ...") and a save with no name ("Say 'save NAME', and ..."). Neither has a word of checkpoints or replays. They are the page's directions to the player, and a seat can read them. Older than this package. Least mend: "The save was refused." in the line, and the rest beside it. Small; yours to leave.

# 1. THE SENTENCE: PASS

"It will load only by a replay you ask for, and may not come back as you played it: add --load "THE SAVE'S WHOLE PATH" --replay-anyway to the line that starts the game."

I made such a save from the page and from the console, took the words out of what was printed, and gave them to a shell unchanged, after the line that starts the game. OBSERVED:

| Printed by | Typed after | What came |
|---|---|---|
| The page; the path `.../my saved games/kept one.json`, with spaces | `python -m freesail` | the game, at its tick 5405, by replay |
| The same | `python -m freesail --scenario ...` | the same: the save wins over the scenario |
| The same | `python -m freesail.ui.console` | the console began at the save's tick |
| The console, told `save .../my saved games/from the console.json` | `python -m freesail` | the game. The file is `.../my` (S2), and the sentence names it truly. |
| The console, from inside the folder, `save rel.json` | not typed | the sentence gives the whole path |

**On Windows, by `py -m freesail`: yes, from the sentence alone.** INFERRED. The player adds the words to a line they know. If the game is still running, a second start says so in plain words.

**By the download's launcher: no**, by S1.

**A path of Windows' kind survives the quotes.** INFERRED. A backslash is changed only when it stands just before a quote, and this path ends in the save's own name, never in a backslash. A drive letter and spaces are safe inside the quotes. `FreeSail.cmd` hands the words on with their quotes. Two rare names would not survive: one with `%WORD%` in it at the older prompt, where WORD is a variable of the machine's, and one with `$` in PowerShell.

**Is a seat served it? No. OBSERVED.** I seated a watcher that is woken by every routine line and reads the log. After such a save and six refusals it had been served none of these: "checkpoint", "unasked", "replay", "--load", "No space", "Permission denied", "older save". It is still served the save's own path, in "Saved to ..." and "Could not write ...", as before this package.

# 2. `--load` WITH NO SUCH SAVE: PASS

OBSERVED, with `--replay-anyway`:

| Given | Said |
|---|---|
| `kept` | "No such save was found: /tmp/kept. Say the save's file by its whole name, its folder and its .json with it." |
| the whole path, without `.json` | the same words, with the path looked for |
| a file of plain words | "... cannot be read as a saved game: the file is cut short or spoilt (it breaks at line 1 of the file). Nothing was loaded; an earlier save of the game loads as it was written." |
| a `.json` that is no game | "... cannot be read as a saved game: it holds no game. Nothing was loaded." |
| 500 bytes of noise | cut short or spoilt |
| a folder | "The save ... could not be read: Is a directory." |

No traceback in any.

# 3. A REFUSED SAVE: PASS

Asked from the page. OBSERVED:

| Why | In the ship's log | Beside it, for the player |
|---|---|---|
| My old S1: over an older pair, no checkpoint to be had | "Could not write .../whole.json." | "Its checkpoint could not be written, and without it this game would not load unasked; the older save stands." |
| A full disk (a small tmpfs) | "Could not write .../full.json." | "No space left on device." |
| Held by another program (the refusal planted) | "Could not write .../whole.json." | "Permission denied." |
| A folder of that name | "Could not write .../dir.json." | "Is a directory." |
| A place refused; no name given | the whole reason (S4) | nothing |

In a real browser, with a full disk, the player sees "Could not write .../bypage.json. No space left on device.", and sees it again after the page is loaded afresh.

# 4. THE FILE'S NAME: PASS

OBSERVED. With the brig X followed and an officer aboard the game's own ship: `freesail-seed7-tick361.json`, as the trunk has it. An officer aboard X: `freesail-seed7-...` too, X followed or not.

# 5. A SAVE INSIDE A SECOND

**The page and the console are never caught by it.** OBSERVED: 19 saves from the page and 4 from the console, each asked from one thread while the clock ran on another. Every one had its checkpoint. INFERRED: both take the driver's lock, and the clock holds it for the whole of a second. The same page and console saves as in my third reading are the same, field for field, and load by checkpoint.

**The words do not reach a seat.** OBSERVED. An officer stood down in its own turn with a watcher aboard reading the log. "It was made in the middle of a second ..." went to whoever runs the game. It was not in the log, nor in anything either seat was served. At the turn door it goes to the error stream (INFERRED).

**The words: PASS.** True, and plain enough. "In the middle of a second" is odd to a player, but what follows tells them all they need.

**The save itself.** A station standing down in its own turn, aboard her own ship and aboard X, followed or not: each loads by replay and sails on for 300 seconds with the same logs as the game itself. OBSERVED. In the squadron game I looked at, the digest told was the one the loaded game has.

One comparison did not agree, and I put it down to my own scene. With an officer on each of two ships, the first officer's save, loaded, parts from the game after it. The second officer stood down one tick later, by its model's word, and there is no model in the loaded game to say it (INFERRED). The trunk gives the same.

# MY OLD SHOULDS

| Third reading | Now |
|---|---|
| S1, a refusal's words in a seat | Cured |
| S2, the sentence could not be followed | Cured, but for the download (S1 here) |
| S3, `--load` with a bare name | Cured |
| S4, the file's name | Cured |
| S5, the report's missing line | Not looked for: reports are not in what you gave me. The sentence itself now says "may not come back as you played it". |

# WHAT RAN

On the stage, `-p no:cacheprovider --slow`:

| File | Line |
|---|---|
| tests/test_save_in_place.py | 40 passed |
| tests/test_station_saves.py | 16 passed |
| tests/test_slots.py | 33 passed |
| tests/test_checkpoint_rulings.py | 23 passed |

# NOT DONE

- Nothing on Windows, and the launcher was not run.
- Neither tier whole.
- The rest of 0778e5df (the evaluator's new rule, the marks reset after a load, the evolutions' errors caught) was not read for what it lets through or stops. I did repeat my third reading's comparison on it: the same four scenarios, an hour each, are the same line for line and in the ship's motion on this stage and on its trunk (OBSERVED).
- The mends I propose were not tried.
