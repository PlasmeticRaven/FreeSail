# Package 128, two test gaps closed (carried faults 140 and 141): the report

Two gaps an outside reviewer found in the suite on 2026-12-18 and the lead confirmed on the trunk at 0a202e2f. A small hash of its own, built on the step's named hash addd9a2b (branch `claude/pkg-128-gaps`), not part of step 3's part A. Tests and documents only: no line of the game, of a workflow or of the harness is changed. Python 3.11 for every run named here.

## Fault 140: a workflow whose test command runs no tests passed its guard

**What was wrong.** On the trunk, `tests/test_workflows.py` looked for words in `fast-tier.yml`'s pytest command. A command with ` --collect-only` after it (no test run) or ` --ignore=tests/test_agents.py` (a file left out) passed all four tests.

**Where it stood on the step's hash.** The step (addd9a2b) already compared the fast tier's whole line, flag for flag, so those two changed copies failed there. Two things were still open: the comparison was of the line as written, not as the runner is given it for each system and tier; and **the same gap was whole in `whole-suite.yml`**: the six slow shards' command, the pace tests' and the browser plans' were held by no test. The Windows fast shards of the whole suite are `fast-tier.yml`'s job, called, so they were held as far as the fast tier was.

**The mend.**
- `_as_run` works each `${{ ... }}` of a step's command by its own words for a system, a shard and the inputs, and makes the white space one space, as bash reads the folded line. The result is compared, whole, with the intended words: the fast tier for Linux and Windows, the three shards, the fast tier and the whole suite (twelve variants); the slow shards for both systems and the six shards, whatever the dispatch's switches (twenty-four); the pace tests for both systems. The comparison of the line as written is kept beside it.
- The changed copies are cases in the tests, each of which must be refused: ` --collect-only`, ` --co`, ` --ignore=...`, ` --deselect ...`, a `-k` matching nothing, one file alone, ` -x`, ` || true`, and a second line `exit 0`; each after the command, and for the fast tier and the slow shards inside it too.
- What stands beside the command and could give pytest other words or forgive it: the tests' step is its name and its command and nothing else (no `if`, no `env`, no `continue-on-error`); no `env` on `fast-tier.yml`, on `ci.yml` or on a calling job; the whole suite's `env` is `SHARDS` alone; each job's `env` is pinned; the pace tests' is the one job whose failure is forgiven. The slow shards' steps are pinned by name and order, the browser guard's command and condition, the junit step's condition. The browser plans' two lines are pinned whole (the one file; a skipped plan a failure).

**That it bites.** Each changed copy was made in a scratch copy of the workflow file and the guards run on it: `docs/dev/census/step3/changed-copies-gaps.tsv`. The trunk's guard: both of the reviewer's copies survive on the fast tier. The step's guard: both killed on the fast tier, both survive on the slow shards. This hash's guard: all twenty-eight rows that name it killed (twenty-five of the workflows, nine of them the reader's below; three of truth 7-885).

**Nothing lost.** Every assertion of the four tests that were there stands; the changes are additions, and one new test, `test_the_whole_suites_shards_run_the_slow_tier_whole_and_no_other_command`.

**A reader other than the builder, and what the reading changed.** The first form of this mend was read by an independent reader, who changed copies of the workflows and found six ways through it; each is closed and is a row of the table:
- *Steps known by their names.* The list of steps compared each step's `name`, or its command where it had none, so a step given its old command for a name and another command to run passed: the install step writing `PYTEST_ADDOPTS=--collect-only` to `$GITHUB_ENV` on the fast tier, the same on the slow shards, and a step added to the browser plans' job (which then runs nothing and reports no skip). Now the steps every test job begins with are compared whole (`SETUP`, `A_BROWSER`), the junit steps whole, each job's count of steps, and each job's set of keys.
- *A shard left out.* `exclude: [{shard: 5}]` on the slow shards passed: only the matrix's two lists were held. The slow shards' and the pace tests' whole `strategy` is held now, and `runs-on` (all six on Linux whatever was asked passed too).
- *The browser plans without bash named.* Without `shell: bash` the runner starts bash without `pipefail`, and a failure before `| tee` is forgiven. The job's `defaults`, `runs-on` and `if` are held.
- *`==` in `_as_run`.* GitHub's `==` minds no case and Python's does: `runner.os == 'LINUX' && '--co'` worked to nothing here and to `--co` on a Linux runner. The slow shards' and the pace tests' commands are also held as written, as the fast tier's was.
- *Another commit checked out* (`with: ref:` on the checkout): held by the whole steps.
- *The push check never the whole suite* (`slow: false` in `ci.yml`'s call, an old gap): each call's `with` is held whole.

**Not held, said plainly.** `release.yml` has a pytest command (the whole suite before a release; its `-rfE` names no skips) that no test reads; it is outside this package's three files, and it is for the lead to say whose it is. `pyproject.toml`'s `addopts` (`-q --dist loadgroup`) is read by every run and is not pinned here. The lint job's steps and the lint step's command on the fast tier are held as they were, not more.

## Fault 141: truth 7-885 promised "none holds another an enemy or in doubt" and asked less

**What was wrong.** `tests/test_friend_and_foe_136.py::test_truth_7_885_ships_of_one_company_never_challenge_one_another` (package 136's): the loop over the three ships passed the flagship by (`... if a != "the ship" else True`), and of her the last two lines asked only `enemy`. With `w.captain.recognised["robin"]["doubt"]` set after the real run, the test passed.

**The mend.** Both fields, `enemy` and `doubt`, asked of the flagship's own captain for both consorts, the failure naming the consort and what was held. The loop's line is written as an `if`, with what the consort holds in its message; it asserts what it asserted.

**On the real two hours it passes** (51 s here): the flagship's captain holds nothing of either consort at the end; the one ship he holds is the French corvette, an enemy by the private signal answered wrong. So no finding of the game's.

**The reader's reading.** The flagship's captain is `w.captain` (the same object as her hull's crew's captain, the reader's own check), `doubt` is the key the game writes, and the consorts are crewed the two hours through, so the place asked is not an empty one. One promise of the docstring was false of the game and asserted by nothing: "the Lynx never evades". She does evade, the corvette, by her own rule; what the test asserts is that neither consort hauls off from a ship under British colours. The docstring now says that; no assertion is changed by it.

**That it bites.** Copies of the test with one line after the run, in the same table: the Robin in doubt, the Lynx in doubt, the Lynx an enemy: each fails the new test, naming her. The first passes the trunk's.

## Besides, in this hash

- The step's report now carries the long passage's second Windows reading (1, run 50236260308), as the lead accepted; a change to that document alone.
- Truth 7-841 as restated in the step's hash (`tests/test_server.py`) was read by the same reader, the first reading of it by anyone but its builder. No mistake found, and no wrong painter the reader could build passes it. What the restatement no longer reaches, beside the "no page open" case already listed: the real waiting code (the old test held the timeout handed to the server's own wait; this one holds the figure the painter hands a canvas, and the real canvas's wait is held in `tests/test_painter.py`, which skips where no browser is installed); that a late drawing is refused and nothing left pending; and a painter that put a wait of its own round the canvas's would not be seen, the fake canvas answering at once. None is mended here: they are for the lead's reader, who has the same test in hand.
