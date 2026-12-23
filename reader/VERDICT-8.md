PASS: no must and no should; two mays. The commit does what it says, and closes a wider opening than its report claims.

The eighth reading, 23 December 2026: package 148's commit efb13d6a alone, "The suite tells the API door's client library a folder of profiles that is not there". On the stage at 46c802d3. TRIED means I ran it and saw it. READ means I had it from the source. The library installed here is 1.17.0. **No real key was used and no call went out:** the clients were built and never asked anything, in a pretend home folder holding pretend files.

## a. DOES IT DO WHAT IT SAYS? YES. TRIED.

| the client is built | without the variable | with the suite's |
|---|---|---|
| with no key | opens `active_config` and `configs/default.json` in the person's folder | opens nothing of the person's; refused in words: the file "could not be read" |
| **with a key given** | **still opens `active_config` in the person's folder** | opens nothing at all |

- The second row is more than the report says. The library looks for a profile even when it is given a key, to know whether to warn. So the suite was reading the person's folder already.
- I watched that pretend folder while the three test files ran, their child processes too. **On the commit's parent the person's `active_config` was opened 14 times. On the stage, never.**

## b. WHAT ELSE DOES IT CHANGE? NOTHING I FOUND.

`tests/test_settings.py`, `tests/test_api_door.py` and `tests/test_practice.py`, with `--slow`. TRIED:

| tree | result |
|---|---|
| the stage, 46c802d3 | 125 passed |
| its first parent, fb868af0 | 118 passed |
| the commit, efb13d6a | 110 passed |
| the commit's own parent | 110 passed |

- The stage's first parent is an older trial tree of another stack, not the trunk. Its count differs by other work, so the last two rows are the fair comparison.
- The game builds the library's client in one place, `freesail/agents/api.py`, and gives it the key. No test builds one bare. READ.
- With the variable set, a bare client no longer falls through to other ways of signing in: the library takes the folder as a choice made, and stops there. That is the safe side. TRIED with pretend names in the environment.
- A child process inherits it. The outside program's door withholds every name beginning `ANTHROPIC_` from the program it starts, so its runs see no difference. READ.

## c. IS THE FOLDER CERTAIN NEVER TO EXIST? YES.

- It is a path through the name of a file, `conftest.py`. On Linux it cannot be made: "Not a directory". TRIED.
- On Windows a file cannot hold a folder either, and every character of the name is allowed there. READ, not tried.
- The library meets the error calmly: it reads as "no such file", or is said in words. TRIED on Linux.

## d. IS IT THE LIBRARY'S TRUE NAME? YES. READ, and TRIED.

- `ANTHROPIC_CONFIG_DIR`, in the library's `lib/credentials/_constants.py`. Where it is unset: `~/.config/anthropic` on Linux and macOS, `%APPDATA%\Anthropic` on Windows.
- `ANTHROPIC_PROFILE` names a profile *within* that folder, so it is covered. TRIED.
- A token file named by `ANTHROPIC_IDENTITY_TOKEN_FILE` is another road, but the library stops at the folder before it comes there. Covered for a client built plainly. TRIED.
- A profile may name a credentials file elsewhere, but only from inside a profile, and none is found.
- **Not covered: M1.**

## e. PLANTED: YES, IT FAILS. TRIED.

With the one line taken out of `tests/conftest.py`: 3 failed, 63 passed in `tests/test_settings.py`. They are the changed test, and the inner run in both its cases, with no workers and with two. Put back after.

## FINDINGS

**M1, a may, outside what this commit claims.** A key or token in the person's own environment (`ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`) is still there for a test that builds the client bare, and the library takes it before it looks at the folder. No test does so today. The shared file could put those two aside in the same place.

**M2, a may, words.** Section 56 says no test needed the library to find a profile, which is right. It could add that the library opened the person's file even with a key given. That is the better reason for the line.

## NOT CHECKED

Windows and macOS. The rest of the suite: I did not run the outside program's door tests, by the rule that no such program is started. Other versions of the library; the game allows 1.13 to below 2. The rest of package 148.
