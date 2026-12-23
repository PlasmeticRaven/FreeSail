# The reader's thirteenth verdict: e8cb8719, the tests' shared file (second reader)

**PASS. No must, no should.** Read on the stage 2af49577, which has both this commit and the trunk's harbour that reads its settings file as soon as it is made. **In 2,211 tests that passed, and 575 harbours made, no test opened the person's default settings file, nor the one the machine named, to read or to write.** The files not run are listed below.

No real agent program was started. OBSERVED unless I say READ.

## 1. Does any test now open it?

**How I looked.** A decoy settings file stood in the person's place, with `saves`, `scenarios` and `consent` beside it. A second decoy was named by `FREESAIL_SETTINGS` in the shell. Two spies watched: one in Python, naming the test; one in the system, seeing any process whatever its environment. Each harbour also wrote down the settings path it was given.

**Do the spies see?** Yes. With the line taken back to the older way (the variable only taken out), `test_clock_fault` alone opened the decoy 27 times, at the *setup* of most of its tests. That is the trunk's change at work: my tenth had counted one test in that file.

**With the line in: none.** Of 575 harbours, 490 were made with no settings file of their own. All 490 were given the suite's path that is no file. The other 85 were given a file of the test's own. Neither decoy was opened, and nothing was made beside either. (The system's spy has one moment of openings, at 12:18:03. They are my own check of the decoy's sum and folder, between two runs.)

| Run | Passed | Makes a harbour |
|---|---|---|
| 51 files, fast tier | 1,882 | about half: chief among them `test_mcp_server`, `test_agent_api`, `test_server`, `test_claude_door`, `test_outside_door`, `test_clock_fault`, `test_token_doors`, `test_mends_120`, `test_local_runner` |
| the slow tier of those that make one | 54 | yes |
| `test_harbour`, `test_director`, `test_observer`, `test_officer`, fast and slow | 222 | yes |
| `test_known_truths`: the tests that start a game's server, less the eight dearest | 53 | yes |

*Of the 668 I ran on the stage before:* the 181 of the bridge's two files and most of the 342 of the doors' make one; `test_harbour` makes many; `test_settings` makes none of its own that I saw.

**Two failures, neither of this commit.**
- `test_chart`'s test that the tiles are committed failed in my copy, which is no git checkout. On the stage itself it passed.
- `test_harbour::test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip` failed twice and passed once. It reads the ship's name in the instant the page says "connected", before the name is filled in. It is worth a wait on the name, by whoever has that file.

## 2. Is the line sound as a guard?

**Set early enough.** Yes, by every road I tried, with a decoy named in the shell: from the root; from `tests/`; from another folder by the whole path; with another root and no settings of pytest's own; by `pytest.main` in a script; with two workers and a shard. In each the test of the guard passed and the decoy was not opened. The inner run passed with options for pytest set in the outer one. The only road round it is `--noconftest`, which leaves out all the shared file does (READ).

**Children.** Every child a test starts with an environment of its own either builds it from this process's, and so has the suite's path, or names a file of the test's own (READ, all that pass `env=`). The one built from nothing, the downloads' smoke test, takes no settings variable and has a made-up home (READ).

**The inner run inherits nothing of the outer's.** Every name that begins `PYTEST_` or `FREESAIL_` is taken out, which covers the shard, the workers' names and pytest's options. What is left is the machine's own.

**Could a test now pass for a worse reason?** I found none. A harbour at the default reads the defaults, as it did on a clean machine. A write there is refused in words where it goes through `save_settings`; anything else fails loudly, because the place cannot be made. Before, such a write would have gone to the person's folder in silence.

**Planted, four of four caught:** the variable set only where the machine had set none; set after collection; a path outside the repository; a path that could be made.

## 3. On Windows (READ)

Sound, as I read it.
- `exists` on a path under a file answers no: Windows gives "path not found", which Python takes as not there.
- `resolve` puts up with the same answer, so the refusal "inside the game's folder" is reached.
- Making the folder fails: Python walks up to `conftest.py`, finds a file, and stops.
- The one difference is the kind of error if a test opens the path unasked: "not found" there, "not a directory" here. No test I saw leans on which.
- Names in the environment are in capitals there, and so are the two beginnings the inner run looks for.

I have not seen it run on Windows.

## MAY

- The inner test's words say nothing is "read from" the machine's profile. It checks only that nothing was made: that profile does not exist, so a read of it would leave no mark. The guard's own test, run inside, covers it by the name. To hold the words themselves, let the profile exist and hold a model's name, and ask that the default settings do not show it.
- The first reader's one uncaught plant (set in the controller only) changes nothing a test could meet, since the workers inherit it. I agree with leaving it.

## Not checked

- Not run: `test_crews`, `test_knowledge`, `test_regatta`, `test_checkpoint`, `test_weigh_signals_checkpoint`, `test_view_geometry`; the rest of `test_known_truths`, with the eight dearest that start a server; the slow tests of files that made no harbour in the fast tier; and every file that names no harbour, server, bridge or game page.
- The spies watched the settings file and its folder. They did not watch the desktop client's file or a maker's own folder, which my tenth named and which are the later commit's.
- bca3207b: not read, as asked.
- The copy the runs were made in differs from the stage by one line, which writes down each harbour's path.
