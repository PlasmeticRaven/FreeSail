# Package 128, step 3: the tests themselves

You are the builder of the third step of one package of FreeSail (a deterministic, ticked, text-first age-of-sail simulation in Python 3.11). The repository is checked out at the trunk, `claude/dreamy-darwin-d77nty`. You work on the branch `claude/pkg-128-step3` and push only there. The lead (`session_01DTAvj6mwzAZMm2fER1Bi3U`) gates what you report. The owner approved this step on 2026-11-30 ("Agreed, and ruled on step 2 and 3 of Package 128: Step 2 on Opus, 3 on Fable, and approved as recommended."), line by line as the lead recommended it; the lines are below.

## What this is

Step 1 measured the suite and changed nothing (`docs/design/Report-Package128-Census.md`, its tables under `docs/dev/census/`). Step 2 changed how the suite runs and no test's verdict (`docs/design/Report-Package128-Step2.md`; the record "Package 128, step 2" in `docs/dev/M7-WorkPackages.md`). **Read both reports whole before you begin.** Step 3 is the tests themselves: the ones that fail by the clock or by their neighbours, the ones that can wait for ever, the ones that would pass with the game broken, and the gaps the census's trial found by breaking the game and seeing no test notice.

The suite is what every other package is measured by. So this step is held to one rule above the others:

## The one rule everything is measured by

**A test may only become harder to pass wrongly, never easier.** For every test you change or add, your report shows three things:

1. **What it asserted before and what it asserts now**, side by side (for a new test: what it asserts).
2. **That it bites:** a changed copy of the game's code, in a scratch tree of your own and never committed, that breaks the thing the test guards, on which the test FAILS; and that it passes on the trunk's code. The census's trial already holds seventy-two such changed copies and names the seventeen that lived (section E and its tables): use them, and make more.
3. **That nothing it caught before is lost:** where you change an existing test, every changed copy it killed before it still kills (by the census's own table of which test first catches which copy, re-run for the tests you touch).

Where a line below widens a margin of time (a clock test), the test is not "easier": it must still fail when the thing it times is made truly slow or truly absent, and you show that by a changed copy. A test that only ever compares two wall-clock readings is to be rebuilt so that it measures the thing (a count of work done, a fake clock, turns taken in alternation), not given more room.

**If a new or sharpened test fails on the trunk because the game is wrong today, that is a finding and not yours to mend.** You change no line under `freesail/`, `data/` or `client/`. Keep the test as written, mark it `pytest.mark.xfail(strict=True, reason="package 128, step 3: <the finding in a line>")`, list it in the first section of your report with the orders that reproduce it and the lines of the log as they came, and go on. The lead carries each as a fault and decides who mends it. Do not soften the assertion until it passes.

## The lines that are yours

Numbers are the census's section G, step 3, unless said. The owner approved these as the lead recommended.

**Line 1 is settled and is not yours:** the fast tier is kept whole (the route that loses none of what it catches); step 2 dealt it into shards. No test changes tier in this step except where a line below says so.

### Part A: tests that fail, hang or pass for the wrong reason (reported as ONE hash, first)

- **Line 3, and one found since.** The two tests of `tests/test_mcp_server.py` with a margin of 0.2 s ("a say that waits in vain", "a held call sends progress"), and its continued stand-by that failed on the cloud with "waited 0 seconds" (3 December, the trunk's push check 1528). A fake clock or a count, not a longer wait.
- **Line 4.** Truth 7-284: time its two tides in alternation (best of several, interleaved), or measure work and not seconds. It failed once under four workers on two different builders' machines this week (0.0170 s against 1.25 times 0.0122 s). The pace mark is the last resort and changes its tier: say so if you take it.
- **Line 5.** Truth 7-441, the chart's microsecond bounds, and `tests/test_replay.py`'s fingerprint under half a second (which failed on the cloud on both systems on 3 December): the same treatment.
- **Line 6.** Bound the 26 loops that can run for ever and give the 9 socket reads a timeout: a game that never brings the awaited state must fail the test, not hang the run.
- **Line 7.** `tests/test_pictures.py`'s two tests: a game each, or a clock held still, so that neither depends on the other having run.
- **Line 16.** The harbour's browser round trip (`tests/test_harbour.py`): a wait drawn from what the page reports, not sixty seconds against a save that takes fifty-five to seventy-six.
- **Step 2's line 7, deferred to you: a browser on the shards.** The slow shards of `whole-suite.yml` run without a browser and skip the tests that need one; give them one, the way "the browser plans" job has it. Do it after lines 7 and 16, which mend the two reds it would bring. Name each test that then runs where it was skipped.
- **A split group fails the run.** Step 2 prints "xdist groups: N whole on one worker, M split" and does not fail; its builder says no new test is needed (the summary hook sets `session.exitstatus`). Build it, with the worker that crashed and reported no groups counted as unknown and said, not as whole. And **print a word when `tests/timings.csv` is missing, or holds rows for tests that no longer exist, or lacks rows for more than a named share of the tests**; it stays a word, not a failure.
- **Two guards on the conftest's lists.** (a) An entry of `SLOW_TESTS`, `DAY_FIXTURES` or `EVERY_HULL_TESTS` that matches no collected test fails the collection with the entry named: four entries of `SLOW_TESTS` match nothing today (two for `tests/test_orders_m4a.py`, one each for `tests/test_rollup.py` and `tests/test_standing.py`): find what became of those tests and mend the entries. (b) Truth 7-190 runs over "every armed file" and is not in `EVERY_HULL_TESTS`: read for every test that walks `data/ships/` by any road and is not on the list, and add them; say how you searched. **Not a guard that no test file carries `@pytest.mark.slow`:** builders with work in flight still write them; instead, move into the list any that have joined the trunk since step 2 and say how many.
- **Refresh the timing table.** Sixty-two tests have no row, and step 2's table over-costs the groups because it was timed while they were split. Refresh it from a whole run's junit artifacts by `tools/test_census.py timings`, then one timed run: give each shard's wall beside step 2's (43.7, 45.9, 76.1, 57.9, 48.5, 50.7 minutes).
- **The first weekly run on Windows.** It runs on the trunk on Saturdays at 02:41 UTC; the first was on 5 December. Read it (`gh api "repos/PlasmeticRaven/FreeSail/actions/workflows/whole-suite.yml/runs?event=schedule&per_page=3"`), and report what is red on Windows and why, test by test. You mend what is a test's fault under the lines above; what is the game's on Windows is a finding. This is also the ground for the deferred line 13: say what you would propose for it, and build nothing of it.

### Part B: tests that would pass with the game broken (reported as ONE hash, after Part A has joined)

- **Line 8.** The readings that cannot fail (`tests/test_longitude.py:587`'s `or True`; `tests/test_captain_trials.py:296`); the two studding tests that do not assert the order's answer and its effect (`tests/test_studding.py`; package 133, if it has joined, removed a strict expected-failure mark there: read what it left); `tests/test_chart.py:2785`'s dropped track words.
- **Line 9.** A check that there is something to loop over, before each loop of assertions over the game's output: the 76 tests whose every assertion is inside such a loop, the census's twenty first.
- **Line 10.** For each of the seventeen changed copies that lived in the census's trial, the test named for it, added or sharpened; and one fast test each for the two gaps the slow tier alone catches (M009, M054).
- **Line 11.** The four bands with neither a source nor a measure (7b-127, 7-775, 7-306, 7-552): re-measure each and write the measure beside it, or source it; the strike's band of 7-133, 7-161 and 7-183 narrowed to what she does. Old beside new, the reason in `docs/dev/TuningNotes.md` under your heading.
- **Line 14.** The digest literals out of truths 77 and 78, the states beside them staying (decision 26: truths pin states, counts and bands, not digests of worlds). First show, by changed copies, that the states pinned beside each digest catch what the digest caught; where they do not, add the state that does, and only then remove the literal.
- **Line 2.** The 68 truths that call another fast test and run its work a second time: let each stand as a reference to that test or call a shared check, their numbers kept. Do this last in Part B and only if the rule above is plainly kept for each: a truth that today fails when its twin's game is broken must still fail. If that cannot be shown for a truth, leave it as it is and list it.
- **Lines 17 and 18, as bounded readings.** Line 17: the 1,204 assertions under a `for` or an `if` with no earlier check that there is anything there: read them worst first, for at most what a day of your work allows; mend those that truly pass on nothing; report how many you read, how many were real, how many remain unread. Line 18: tests that check a rule with the very function that chose it: read `tests/` for the kind, with a method you state, to the same bound; each found becomes a test against a value stated or measured.
- **Found since the census, each with its ground:**
  - **A test of a take-up at anchor that would pass for a hull aground** (carried fault 49): it reads her anchor, her hawse, her sails and her way, never whether she floats. A copy of a ship file drawing thirty metres sits aground sixty-one minutes of sixty-one and passes.
  - **The two gale trials are pinned at one seed, where the game's own captain keeps her off** (carried fault 56; `tests/test_captain_trials.py`). Package 133's builder ran each at twenty-seven seeds: the trunk's frigate takes the ground on fifteen days of twenty-seven in the station's gale and nine on the lee shore; its table is in that package's report. Pin, over a stated set of seeds, how many days she takes the ground (no more than today's), her least distance off the land in each, and that every tack ordered near the land stays or is recovered. **Only if package 133 has joined the trunk when you come to it** (its rules change those days): if it has not, leave this and say so. This measures the game's captain; it does not mend the captain.
  - **Package 133's two tests that sail with a behaviour switched off** (truths 7-340 and 7-788, if it has joined): reach the stall they need by orders alone, and let the two patches go, the assertions kept.
  - **The gate's counts of a passage do not count running rigging parted or a sail lost by flogging** (`tools/handling_proof.py`, if package 133 has joined): add them, and show a passage in which a sheet parts now reads worse than one in which it does not.

**Deferred, not yours:** line 12 (truth 7-153 over a spread of placements; it waits for the captains' work), line 13 (pins by machine: propose, do not build), line 15 (pins at their line: package 126's and 133's).

## Your scope, and it does not grow

You may change: files under `tests/`; `tests/conftest.py` and `tests/timings.csv`; `tools/test_census.py`; `.github/workflows/whole-suite.yml` (the browser on the shards) and, only if a line above needs it, `ci.yml`; `pyproject.toml` for a development dependency a line needs, with the lock files regenerated by `tools/bundle.py lock` and never by hand if the base or the `server` or `agents` extras move (they should not); `tools/handling_proof.py` for the one line above; your documents (`docs/design/Report-Package128-Step3.md`; tables under `docs/dev/census/step3/`; your section of `docs/dev/TuningNotes.md`).

**You change no line under `freesail/`, `data/` or `client/`.** `release.yml` and `downloads.yml` are read, not edited. If a line cannot be done without touching the game (a socket read that is the game's own, a clock the game does not let a test hold), stop that line and report it.

New truths are numbered **7-840 to 7-879**; use no other number.

## The cloud

- Your branch's push check is six jobs ("fast tier, shard N of 3" on Linux and on Windows), each half an hour to an hour; **a later push to the same branch cancels the running one**. Read each run you let finish: `gh api "repos/PlasmeticRaven/FreeSail/actions/workflows/ci.yml/runs?branch=claude/pkg-128-step3&per_page=5"`, then `gh api "repos/PlasmeticRaven/FreeSail/actions/runs/<id>/jobs?per_page=30"`.
- **You may start the whole-suite workflow on your own branch, and only there, at most three times for each part**: `gh api -X POST repos/PlasmeticRaven/FreeSail/actions/workflows/whole-suite.yml/dispatches -f ref=claude/pkg-128-step3`. The lead's gate runs on the same runners. You start, re-run or cancel no workflow on any other branch. A job red by one of the clock tests you have not yet mended may be re-run once and explained; nothing else is re-run.
- The `server` extra caps `opentelemetry-api` below 1.46 (a break from outside on 4 December; the record "A cap on a library of the server's"). Do not lift it. If you install anything, install from the tree (`pip install -e ".[dev,server]"`), never a bare upgrade.

## How you work

- Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`. The fast tier: `python3 -m pytest -n 4 -q -p no:cacheprovider`. The slow tier adds `--slow -m "not pace"`. **Python 3.11 for every run you report**; say which interpreter, and the versions of pytest, pytest-xdist and pytest-timeout.
- **Run both tiers WHOLE early, as a discovery pass, on your first working tree and again after each part's last change,** not only at the end. Two packages this month found late that a change read by every test had not been run against every test. A whole pass on your machine is about six and a half hours on four cores; plan for it; run it as tracked background tasks with a limit of hours, never as `cmd &`. A time limit you set yourself is not a limit of your container. No estimate of yours is a deadline.
- **Say for every figure in your report which commit it was measured on**, and measure again on the hash you report anything a later change could have moved. A short section of the report is headed "what was measured on which tree".
- **Before you report a part's hash, both tiers whole have passed on that hash on your machine**, and its six-job push check is green on both systems: give the counts, the times and the run's id.
- Merge the trunk in before you report (`git fetch origin claude/dreamy-darwin-d77nty && git merge --no-edit FETCH_HEAD`; never a rebase). Other work lands on it: the ships' package (two lateen ship files and their tests), package 133 if it has not yet joined (it changes many tests, `tests/test_known_truths.py` above all), package 134 (the anchor's cable) later. Where a merge conflicts in a test you both changed, keep the other package's change to WHAT the test asserts and yours to HOW it waits, loops or times; if the two cannot both stand, stop and tell the lead which test.
- Any subagent you use to read or check your work runs on the stronger tier offered to you on the Agent tool (the lead's launch message names it). **Every changed or added test is read by a reader other than you**, told to check the three things of the one rule: say who read what, and keep the reader's notes with your tables.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, the reports and tables of steps 1 and 2, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`.
- Nothing you commit holds a path under a home folder that names a person, a host's name, an address, or anything with a key's shape: `tests/test_api_door.py::test_no_file_of_the_repository_holds_the_shape_of_a_key` passes on every hash you push, and junit files are masked by `tools/test_census.py mask` before they are committed.

## The owner's measure, where a test is of the game's own captain

The owner, on 4 December: "What we should seek, as far as rules-based captain behavior goes, is 'good enough', perfection or all edge cases not necessarily needing to be covered, at least not painstakingly. The ships don't need to sail themselves, and the orders don't need to automatically perform the perfect sailing maneuver for every situation, the way they are utilized must be corrected if anything." So a test of the captain pins that a ship is not left worse than she is today, and that what the log says is true; it does not pin the best a captain could do. Where you find the captain could do better, that is one line in found-and-not-mended.

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 128, step 3:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again. A message of the lead's that arrives while you are in a long turn is read when the turn ends: if you are waiting on a word, end the turn.

**First, a ground report in ONE message within your first hours:** your first whole discovery pass (its commit, the counts, what failed and why); for each line of Part A, the tests it touches and how you will show the one rule for each; which lines of this brief cannot be done as written; whether package 133 and the ships' tartane have joined the trunk; the first weekly Windows run, if it has finished. Then go on without waiting, unless a line would change a test's tier or needs the game touched.

**Then Part A as ONE hash, and after it has joined the trunk, Part B as ONE hash.** Each report gives: the findings first (tests that now fail because the game is wrong, each a strict expected failure with its reason); then, test by test or family by family, the three things of the one rule, with the tables' paths; the changed copies made and which test kills each; both tiers whole on the hash, with counts and times; the push check's run id, green on both systems; the cloud's whole runs you started and each shard's wall; what you did not do and why; what remains unread of lines 17 and 18. **The lead gates the hash you have reported, never one merely pushed.** A few passes are fine where the work needs them; each is one gathered list from the lead.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, tests, data, documents, workflow files, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable or quarantine a test, and never weaken one: the one rule above is how a changed test is shown not to be weaker. A strict expected failure for a fault you have found and reported is the only mark you add, and only with its reason.
- Physics equations are read, not changed. Ship files only through `tools/gen_ships.py`. A generated file is regenerated by its tool, never edited by hand.
- Truths pin states, counts and bands, not digests of worlds.
- API keys never in the repository, a save or a log. You seat and question no real model: a held station is the scripted fake's.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
