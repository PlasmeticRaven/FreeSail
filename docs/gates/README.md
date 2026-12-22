# Milestone gates

No milestone is finished until the owner has checked it live and said so. This folder holds one **gate report** per milestone, written for a reader who is not a programmer.

## What a gate is

A gate has four parts:

1. **A gate report** in this folder, `gate-mN.md`, with:
   - a headline: what the milestone claims to do, in a few sentences;
   - what you need and how to set up, step by step, with what you should see after each step;
   - a **checklist** of things to verify live, each with the exact thing to type and the exact thing to look for;
   - a short **guide** to any technical idea the checklist relies on that is not self-explanatory (what a seed is, what a digest is, and so on);
   - what is deliberately *not* in this milestone, so it is not reported as a fault;
   - what to report back.
2. **A GitHub release**, created automatically by the `gate release` workflow when a branch named `gates/mN` is created at the gate commit (or when someone presses *Run workflow* on that workflow in the *Actions* tab and types the gate name). The workflow tags the commit `gate-mN` and publishes a release carrying the gate report as its notes and a zip of everything needed to run it. Download the zip from the release page; there is no need to use git.
3. **The automated checks** (`pytest`, `ruff`) passing on GitHub's own machine for the tagged commit, visible under the repository's *Actions* tab. This is the programmer's half of the gate; it runs before the report is trusted. The gate release runs the whole suite, both tiers (see *The two tiers of tests* below); an ordinary push runs only the fast tier, on Linux and on Windows.
4. **The owner's verdict**, recorded at the top of the gate report as *Pending*, *Passed*, or *Passed with notes*, with the notes. The next milestone does not start until the verdict is in.

## How to run a gate

1. Open the repository's *Releases* page and download the zip for `gate-mN`.
2. Extract it somewhere convenient, for example `D:\Projects\FreeSail-gates\gate-m0`.
3. Open the gate report (`docs/gates/gate-mN.md` inside the zip, or the release notes on GitHub, which are the same text).
4. Follow *Setup*, then work down the *Checklist*, ticking each item.
5. Report the result in the session: pass or fail per item, plus anything that felt wrong even if it passed.

## The two tiers of tests

The test suite is in two tiers. The **fast tier** is everything but the tests that sail a whole day or replay one, and the few truths that run long; the **slow tier** is those (they are marked `slow` in `tests/conftest.py`, which says how they were chosen).

- `py -m pytest -n auto` runs the fast tier on all the machine's cores, in a few minutes (`python -m pytest` on Linux or a Mac, as in the commands below). Its last line says how many slow tests it left out.
- `py -m pytest -n auto --slow` runs the whole suite, both tiers. Until 18 December 2026 this was what a package ran before it was finished; what a package runs now is in "What gates a merge, a night and a gate" below. The gate release runs it as `--slow -m "not pace"` and then `--slow -m pace` without `-n`: the five pace measurements (truth 51 and its kin, marked `pace` by `tests/conftest.py`) read the machine's load when they share it with the other workers' days, so they run alone, last; a run under `-n` that fails only them has measured the load, and they are re-run alone before anything is concluded.
- `py -m pytest -n auto -m slow` runs the slow tier alone, and a test named by `-k` or by its node id (`file.py::test_name`) runs whichever tier it is in.

**The suite counted once.** `--slow -m "not pace"` holds every fast test as well as every slow one, so the fast tier followed by that command sails the fast tests twice. Four commands, each for one purpose (the counts are the trunk's on 18 December 2026, when `-m pace` chose sixteen tests):

| What it shows | Command (on four workers) | Tests |
|---|---|---|
| The fast tier | `python -m pytest -n 4 -p no:cacheprovider` | 10,997 |
| Every functional test, in one pass | `python -m pytest -n 4 -p no:cacheprovider --slow -m "not pace"` | 12,104 |
| What is left after a fast pass | `python -m pytest -n 4 -p no:cacheprovider --slow -m "slow and not pace"` | 1,107 |
| The pace measurements, alone | `python -m pytest -p no:cacheprovider --slow -m pace` | 16 |

Prefer the one pass. The third command stands for it only beside a whole, passing fast run of the same commit with the same dependencies, interpreter, system and settings; a tree changed since (a merge of the trunk is a change), or another system, wants its own run. The cloud's whole run makes the one pass, dealt over six shards, with the Windows fast tier beside it.

Every push of code runs the fast tier on GitHub's machines, on Linux and on Windows. The days the slow tests sail are each built once a run, on one core (`--dist loadgroup`, set in `pyproject.toml`), however many cores there are.

## What gates a merge, a night and a gate

From 18 December 2026, by the owner's word ("Adopt stage 1"; the whole of it is in `docs/dev/CarriedForward-M7.md`). Before it, every merge to the trunk waited on the whole suite, twice: the builder's own and the cloud's.

1. **A builder, before naming a hash:** lint and format; the tests it added or changed; the slow tests that test the code it changed, named in its report with their outcomes; and its push check (the fast tier on Linux) green on the named hash. It does not run the slow tier whole.
2. **The lead's gate, before a merge:** the hash staged on the trunk; lint; a collection of the staged tree; the fast tier on Linux and on Windows on the staged tree (the `checks` workflow dispatched on the scratch branch with `windows` ticked: six jobs); the package's own slow tests run on the stage by a reader; and the lead's readers: **one by default, two for a hash of the shared core and for a mended test** (the owner, 18 December 2026, 19:52 UTC: "I think one reader default is reasonable, and two for shared-core hashes and mended tests."; before it, two on every hash). The one reader is pointed at what the tests cannot show: what a player or a seat actually meets, a road around a guard, the owner's own saves. Where a builder's own independent reader has read the named hash and its findings are in the report and taken, that reading counts as one of the two, and the lead's reader reads what changed since it and what the lead alone holds (the lead's reading of the owner's word, said to the owner the same minute and the owner's to correct). The whole suite does not run before the merge. **A green check is read for its skips as well as its colour** (added the same afternoon, when the check on package 148's stage was green with thirty fast tests of the page and of the view skipped on each system for want of a browser on the cloud's fast tier, carried fault 145; the lead first counted eleven, having read one shard of three): the lead reads the skip list of EVERY job of each system, and counts them by file and reason; a skipped test of a file the hash changes, or of the page or the view where the hash touches them, is run where it can run before the merge (the lead's machine has a browser), and what stays skipped on a system is said in the record with its reason. **A register that guards itself is read by hand:** a difference to `freesail/core/extra_stores.py` that raises the count of stores wanting a world, adds a name to its pinned list or adds a row said gone is read line by line by the lead and said in the record (carried fault 142's guard holds only against an honest edit: its pins live in the file a builder edits, and nothing compares them with the trunk's).
3. **Every night, on the trunk:** the whole suite on both systems with the pace tests, dispatched by the lead at a quiet hour until the workflow has a schedule for it. Its result is read when it ends. A failure that is not a known load-sensitive test is a fault: it is placed with the builder whose merge brought it, and **nothing else merges until it is mended or its merge reverted.** Each such failure is written in `docs/dev/NightlyRuns.md`.
4. **Every gate cut for the owner:** the whole suite on both systems and the pace tests, green, as before. The owner never plays a build the whole suite has not passed.
5. **The guard (the owner's second word of the same day, "Stage 1 with guard", taken from the outside reviewer's second report): a hash that touches the shared core gets the cloud's whole run on the staged tree before it merges.** The shared core is: how time advances; the world's shared state; the physics; saves, checkpoints and replay; fixtures shared across test files; how tests are found, dealt, run or judged (`tests/conftest.py`'s lists and shards, markers, guards, the workflows); and dependencies. A builder who cannot tell where a change's effects end says so, and it is treated as the shared core. The lead decides from the staged difference, not from the package's name. **And the view at its step 9 has its whole run**, by the owner's own word of the same day.
6. **A hash of tests or documents alone has no cloud run of the whole suite, but it is not all one kind** (the outside reviewer's must, shown the same day when the first mend of carried fault 139 lost three checks past one reading):
   - *Prose that nothing reads* (review notes, plans, records): one reader; that nothing consumes it is checked.
   - *A document the game or a test reads* (the primer, a scenario's instructions, served text, a generated input), or one in doubt: it is product work; its consuming tests run, the slow ones with them, and rule 2 applies.
   - *A test added or mended in its own file:* two readers independent of its builder for a mend (one for a test only added); the collected ids compared before and after; the whole file run with its slow tests; **every fault the old test caught shown still caught, planted finely enough to find each bound's edge**; and for a mend of timing, old beside new under the reported load and on the system where it failed (the fast tier on Linux and Windows on the staged tree). A widened tolerance is said in the record with its old and new figure.
   - *How tests are found, dealt, run or judged, a fixture shared across files, a marker, a guard, a workflow, a test removed or its meaning changed:* the shared core, rule 5.

7. **A figure, a file or a picture taken from an outside source does not go in until that source's own terms have been read and kept** (the owner, 22 December 2026, after three sources of the tides' figures were found to bar the reuse the project's record had assumed: "let's try and avoid such lapses in the future if they are to cause such issues"). Before a builder uses anything from a source the repository has not used before, the builder reads the source's own terms on the source's own pages (not a summary, not memory, not what a third site says of it), keeps their text or a dated note of what binds beside the other licences (`docs/references/licences/`), enters the source where the game lists its sources (for the chart and the tides, `data/charts/manifest.yaml`), and says in the report what the terms ask and that the use meets them. **From 22 December 2026 no source's terms stop a figure or send a question to the owner: we strive for open-source and out-of-copyright sources, and otherwise cite the source and keep it.** The owner's ruling, word for word (about 09:55 UTC, when six sources already in the game were found to refuse reuse): "My ruling on the sources is this: FreeSail is a free, and basically hobby project. If it ever goes commercial, and it would probably only be by the selling of content expansions, not the base game, we will resolve the sources in question, but for now, we release with them in. We will strive for open-source or out of copyright sources for future ones, otherwise, we cite the source and keep it." (Earlier the same morning, on the Internet Archive's unclear terms: "Yes, keep the sources. In the future, change the standing rule not to be to ask me when unclear, but to tend on the side of keeping open-source and out of copyright work, and only asking me when the source seems to clearly say not to be used, with no uncertainty." The later ruling takes the last clause's question away as well.) So what the builder does is this. An open-source or out-of-copyright source is looked for first, and taken where one serves. Whatever the source, its terms are still read on its own pages and a dated note of them kept beside the other licences, because the credits must say truly what each source is and because the owner means to resolve the others if the game is ever sold: every source whose terms do not grant the use, or are unclear, is entered in one list (`docs/references/licences/shown-and-carried.md`) with what rests on it, so that it can be found again on that day. The source is cited where the game lists its sources, and the report names it. As the lead reads the ruling, the owner's to correct: it was given of single facts and figures (a year, a height, a position, a rate); a picture, a passage of someone's words or a whole file copied from a source that does not allow it is another thing and still comes to the lead, and through the lead to the owner, before it goes in. A figure is never marked as judgement when it was read from someone's table. At the lead's gate a reader checks, for every new source in a hash, that the terms were read and are kept; a hash that brings in a new source without them does not merge. A figure the builder works out from sources already cleared, or from the period's printed books, says so and names them.

No test is skipped, set aside or weakened by this: every test runs every night and before every gate. What changed is which tests a merge waits for.

**The rule on changing a test** (restated 18 December 2026 with the owner's leave, the older wording "a test is never weakened" being too strong): What a test protects is not given up without the owner's word; how it protects it may change. A test may be mended, replaced by a cheaper one, or moved between the merge's gate and the nightly run, when someone other than the changer has shown by planted faults that everything it caught is still caught. A limit that measures only the machine (a wall-clock margin, a timing) may be widened by the lead's judgement, old and new figure said in the record. A catch given up (some behaviour of the game no longer checked anywhere), a test skipped, or a failure marked as expected, still wants the owner's word, as the three exceptions to date had it.

## Why a zip and not git

Because the gate is meant to be runnable by anyone with a computer. The zip is exactly the tagged commit; if a fault is found, the tag says which code it was.

## Naming

Reports: `docs/gates/gate-m0.md`, `gate-m1.md`, ... Snapshot branches: `gates/m0`, `gates/m1`, ... Release tags, made by the workflow: `gate-m0`, `gate-m1`, ... A milestone that needs a second try gets `m1-2`, with a second report explaining what changed.

## If the release does not appear

The snapshot branch is itself a complete download: on GitHub, open the branch `gates/mN`, press the green *Code* button and choose *Download ZIP*. It is the same project the release would have packaged.
