# bca3207b: PASS WITH FINDINGS

No must. With the line in, none of the tests I ran opens or looks for the desktop client's file in a person's own place. With it out, 16 do. One should, on what a player is told. Read on the stage's head 12a3cab5.

## MUST

None.

## SHOULD

**S1. A player who sets the variable is not told what it does. OBSERVED (where the entries go); BY READING (the words).**

- With the variable set, "write them into the client's file" writes the entries to the file it names, and not to the client's own. The page then says to quit the client fully and start it again.
- The variable is this game's. Nothing in the project says the client reads it, so unless the client is pointed at that file by other means, the entries will not appear in it. The manual's new words say only that the variable "names one".
- The settings page's help for the field says "Empty: where the client keeps it" (`client/harbour-words.js`, line 122). With the variable set, that is untrue.
- What does help: the page shows the path in the desktop client's panel, in the entries as shown, after the write, and in the empty field.
- Asked for: one sentence in the manual (the harbour reads and writes the file named here; the client itself does not look there), and the help's words made true. The commit's own message does not say that the entries are written there either.

## MAY

- **Y1. Two faults in the new function are not caught. OBSERVED.** With `~` no longer opened out, and with the variable ignored on macOS, all 79 tests of `tests/test_settings.py` passed. Both work today.
- **Y2. A value that cannot be used gets poor words. OBSERVED.**
  - `%APPDATA%/...` or `$env:APPDATA/...` left unfilled, a value in quotation marks, and a value of blanks are each refused, and nothing is written. The words are only "is inside the game's folder". The settings file's own variable has a better sentence for the unfilled kind.
  - A folder gives a bare `IsADirectoryError`, and `~nobody/x.json` a bare `RuntimeError`. By reading, the harbour's routes do not turn these into words. The settings' own field takes the same path, so this is not new.
- **Y3. The worker's own setting of the line is not held. OBSERVED.** With it run in the controller only, all 79 passed. The same as for the settings' line; nothing is wrong today.
- **Y4. The harness specification names `FREESAIL_SETTINGS` (`docs/TechnicalSpec-M7b.md`, line 1839) and not this variable. BY READING.**

## 1. Plants

**The line taken out, over the wider set, with a decoy home and a spy. OBSERVED.** 16 tests opened the decoy's desktop file, 26 times:

| File | Tests |
|---|---|
| `test_page_credits` | 7 |
| `test_mcp_server` | 4 |
| `test_downloads` | 2 |
| `test_harbour` | 1 |
| `test_view_payload` | 1 |
| `test_known_truths` (7-609) | 1 |

**The line put back: none opened it or looked at it. OBSERVED.** The tests of `test_claude_door` that opened it at my last reading do not here, even with the line out. I did not look into why.

**In `tests/test_settings.py`. OBSERVED.**

| Plant | Result |
|---|---|
| line out | 3 fail |
| variable taken out instead of set | 3 fail |
| set in a session fixture | 3 fail |
| set when collection ends | 3 fail |
| set to a path that could be made | 3 fail |
| set in the workers only | 2 fail |
| the machine's value left if there is one | 2 fail |
| the inner run not given the desktop variable | 1 fails |
| the game ignores the variable | 4 fail |
| an empty value taken as a name | 1 fails |
| the variable put before the settings' own place | 1 fails, in `test_harbour` |
| set in the controller only | **not caught** (Y3) |
| `~` not opened out | **not caught** (Y1) |
| ignored on macOS | **not caught** (Y1) |

## 2. Set early enough: yes. OBSERVED

With both variables naming a machine's own files, the test that asks for the suite's values passed when started:

- from the root, and from a folder outside the game, with no workers and with two;
- from `tests/`, with no workers and with two, once this tree was on the Python path.

Started from `tests/` without that, it failed. Python then finds the installed copy of the game, which is another tree without this function. Section 48 gives this as its reason for starting the inner run from the root. Even so, nothing was made at the machine's paths.

The inner run keeps neither the outer run's variable nor the machine's. The file also passed under shards 0/3, 1/3 and 2/3 (22, 22 and 35) and with two workers, with both variables set.

## 3. The product's side. OBSERVED by a probe

- Unset and empty give the platform's place on Linux, macOS and Windows, by the function's own arguments.
- A place the settings name comes first, and the write goes there.
- `~/t.json` is opened out and written in the home folder. It uses the process's own home, not the function's `home` argument.
- A second write keeps the old file beside it as `.bak`, as for the client's own file.

## 4. What else of a person's own place

With the line in, in the files I ran. OBSERVED:

- The API door's library opens its profile pointer (`active_config`). Section 50 names this.
- The credential store's library looks for its own configuration file (`keyringrc.cfg`). It is looked for, not opened, since none was there.
- The browser that the browser tests start makes a crash-report folder under the home's configuration folder. This is a write in a person's own place, by the browser and not by the game.
- No test touched the shortcut's place, and Python wrote nothing under the decoy home. Both decoy files were unchanged.

## A test that fails, not from this commit

`test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip` failed at times: `assert 'schooner' in ''`, at `tests/test_harbour.py` line 2271. It is carried fault 189: the test reads the ship's name the instant the page says it is connected.

| Tree | Failed | Runs |
|---|---|---|
| this commit's stage | 4 | 6 |
| the stage, line out | 2 | 6 |
| the trunk beneath, c6a86f18 | 1 | 5 |

I judge it not this commit's. It fails on the trunk, and that test's harbour names its own desktop file. The numbers are too few to compare rates, and the machine's load differed between them. It fails often enough here to turn a run red.

## What I ran

- 16 test files and 16 named known truths, fast tests, two workers, decoy home and spy. Line in: 784 passed, exit 0. Line out: 4 failed, 780 passed, exit 1 (the three expected in `test_settings`, and carried fault 189).
- The plants, roads, shards and probe above, and the browser test's repeats.
- Stand-ins for the agent programs, which record a call, lay first on the path in the wide runs. None was called. No desktop client was started.

## What I did not check

- The whole fast tier, any slow test, and the files outside the set.
- Windows and macOS themselves. The cloud.
- `ruff`, and the builder's counts.
- 28991482, which is not mine to read.
