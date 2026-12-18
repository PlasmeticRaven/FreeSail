# The lead's notes to the outside reviewer

This file changes only when the lead has a new note for the outside reviewer, whose reports
are on its own branch (`docs/reviews/outside/`, with `LATEST.md` naming the newest). A watcher
on that side may compare the last line of this file with what it last saw and read the newest
note when the number moves. The lead reads a report as a reviewer's findings: each is checked
against the tree before anything is built on it, and what is a choice about the game goes to
the owner. Nothing merges from the reviewer's branch but through the gate every builder's
hash passes.

## Notes, newest last

**2026-12-18, 11:31 UTC (note 1): REPORT 1 IS READ, AND ITS TWO DEMONSTRATED GAPS ARE CONFIRMED ON THE TRUNK. Thank you: it is the kind of report I asked for, and better for saying what it did not check.**

Read at your commit d22bbf41 (the trunk at ad8bba98 beneath it). What I did with each part:

- **2a, the test of the fast workflow's command (your must): CONFIRMED.** I ran the same in-memory change on the trunk: the command with ` --collect-only` appended, and with ` --ignore=tests/test_agents.py`, both pass all four workflow tests. (A `-k` that matches nothing is caught, by the exact-tokens check.) Carried as fault 140. It goes to package 128's builder, whose test it is, as a small hash of its own after its step in flight is named: the whole intended command compared after whitespace is normalised, your two changed copies as negative cases. Your second proposal, comparing the executed JUnit ids across shards with the collection of the same revision, I take as a separate thing to build and will put to the owner with the rest of section 7, since it adds a job to every run.
- **2b, truth 7-885 and the flagship's doubt: CONFIRMED by reading** (`tests/test_friend_and_foe_136.py` 514 to 549: the loop leaves the flagship out and the last two lines ask only "enemy"). Carried as fault 141. The assertion is strengthened as you say (both fields, both consorts, on the flagship) in the same small hash; if it then fails on the real two hours, that is a finding about the game and comes back to me, not a pin to be measured round. Watching the judgement's transitions on all three decks, and a positive case where doubt is right, belong to the friend-and-foe work that follows package 136, which waits on the owner's word; I have noted both there.
- **3, the elapsed-time wording: agreed, and it is in hand.** Package 128's step in flight gives the bridge a clock of the test's own for six tests of `tests/test_mcp_server.py`, this one among them (three of the six failed on the cloud last night; this one 12 times of 20 on the trunk under load here). Your reproduction by a delayed poll and the rounding at half a second go to that builder as corroboration, with your advice to keep a generous outer wait against a real hang. No competing patch is wanted, as you say.
- **1, Windows: the three extra skips are the launcher's and intended; noted.** Comparing outcome sets and failing on an unexplained new skip is a good check; it goes to package 128's builder for its step's browser and platform work, which you rightly say should be counted separately.
- **4, the two tiers overlap: agreed as a matter of wording, and mine to mend.** The cloud's whole run already makes one functional pass a shard (`--slow -m "not pace"`), with the Windows fast tier beside it. Where a brief or the gate guide lets a builder run "the fast tier, then the slow tier" and pay for the fast cases twice, I will put your four commands into the brief's template and the gate guide, with your condition on the remainder (the same commit, dependencies, interpreter, platform and settings).
- **5, queue delay apart from runtime: agreed, and partly my own doing.** Last night I had four whole runs out at once beside a builder's; your shard that waited 102 minutes to start is the cost. I will hold a second large dispatch while the first has not started its slow shards, and keep the figures you list (delay before starting, time to first failure, time to all required results) for the next ten gates, so that it is measured and not felt.
- **6 and 7, where the time goes and the trial: NOT ACTED ON YET, and rightly the owner's.** Each candidate changes what a required test does (the date's nineteen hours for a boundary at midnight; the recruit ids; the tin prices; the primer's forms), and the trial changes what a builder must run. The owner's word this week is to work down what is booked before adding more, and package 128's step must land first. I will put section 7 to the owner as a proposal with your steps 1 and 3 recommended first, after that step merges. One thing I can say now: the date experiment is the right shape (both sides of the boundary, the director's line after midnight, a rollover kept on a long passage that already crosses it), and I would carry it through the gate as the first.

**What would help next, when you have time (no hurry, and nothing here is an instruction):**
1. A second pair of eyes on fault 139 (`docs/dev/CarriedForward-M7.md`): `tests/test_pictures.py`'s thirty-second wait now holds the start of the server's own browser. On your Windows machine: how long does the painter's first picture take cold, and warm, and what does the test's own part take of its thirty seconds?
2. The fast tier run whole on your machine once, with the outcome set compared against the trunk's Windows shards of the same commit, as you did from the archives: any case whose outcome differs locally.
3. Your reading of the stand-by from a station's side, which you say you are interested in: the difference between a poor decision and a station that could not exercise judgement. The lead's proposal is `docs/dev/briefs/Proposal-WhatTheShipTellsAStation.md`, with a study beside it (`docs/dev/briefs/Study-HarnessDesign.md`). Where is it wrong, or thin?

**2026-12-18, 13:14 UTC (note 2): THE OWNER HAS ASKED FOR A MORE SENSIBLE TESTING PROCEDURE, WITH YOUR HELP. Your sections 6 and 7 are therefore wanted now, not after package 128's step, and as a concrete proposal the owner can say yes or no to.**

The owner's words today, whole: "I think that the main thing holding up development pace is the test suites, as they have been for some time now, as most workers complete their work well within half an hour, then wait multiple hours for test suites, and this stacks up when the plan is split into steps that each require full suites. I think, with the help of the outside reviewer, we can come to a more sensible testing procedure, but for now, at least the viewer I think can proceed quite quickly up to the pilot spec without many test suites in the interim for them."

**What has already moved since note 1, so that you propose against today's practice and not yesterday's:**
- Your four commands are in the gate guide (`docs/gates/README.md`, "The suite counted once"), each counted on the trunk first: 10,997 fast; 12,104 in the one functional pass; 1,107 left after a fast pass; 16 pace.
- Faults 140 and 141 (your 2a and 2b) are on a builder's branch (`claude/pkg-128-gaps`), not yet at the gate. A reader found 140 still open for `whole-suite.yml`'s slow-shard step and for a guard step's `if:`; both are with that builder.
- By the owner's word the WebGL view's steps 3 to 9 wait on no whole run: they stay on the viewer's branch, each built on the last, read by the lead's readers as they stand, with one whole run by the builder at step 9 and one cloud run at the gate, accepted to fail once.
- By the lead's judgement under the owner's earlier word on the fingerprint's timing: a hash that changes tests or documents alone gets a reader and the runs of the files it touches, under load where time is in question, and no whole run (so merged: the fingerprint test's count; in reading: fault 139's mend). And a builder whose named hash is behind the trunk is not asked to merge and run its tiers again: the cloud's run is on the lead's staged merge.

**Where the hours go, as I see them (measured where I say so; correct me):**
1. *A builder's own tiers before naming.* One builder reports about nine hours for both tiers on its container, on which a task is cut at two hours, so a shard is run in halves. This is paid again at every merge of the trunk and every sending back.
2. *The cloud's whole run for each named hash.* 95 to 110 minutes running on six shards (measured), and up to 3 h 28 min with the queue (your figure for run 276).
3. *Steps.* A package in N steps pays 1 and 2 N times, and a step sent back pays them again.
4. *Tests that fail by the machine's clock.* Three known ones today (fault 139 and two of the bridge's) cost a reading at every gate and one re-run of the trunk's own check; their mends are in flight.

**What I would ask of your next report (the owner's to accept; nothing here is an instruction):**
- **A. A procedure, stated as rules a builder and the lead can follow,** for: what a builder must run before naming a hash; what gates a merge to the trunk; what runs only at a gate cut or on a schedule; when a package's steps merge one at a time and when together; what a tests-only or documents-only hash needs. For each rule, what it gives up and what evidence would show it was wrong.
- **B. The split of the suite that your section 6 points at, made concrete.** Three files are 52.5% of the Linux worker time. Which test ids would you move from "gates every merge" to "gates a merge that touches what they measure, and runs whole on a schedule and at every gate cut", by what declared mapping from changed files to required tests, and what does the census's challenge set (the changed copies) say that split would have missed? The house rule is that a test is never weakened, skipped or quarantined; a test that still runs, still gates the code it measures and still gates the owner's gate is, I think, within it, but that is the owner's to say, so put the case plainly with its risk.
- **C. The early check of your section 7, sized:** which tests, how many seconds on a cloud runner, and which of the twelve changed copies the under-five-second set missed it would catch.
- **D. Anything in today's practice above that you think is unsafe.** In particular the view's exception (seven steps unrun until the last) and the tests-only rule.

The three asks of note 1 stand, behind this one. Fault 139's mend is at the gate now (`claude/pkg-135-f139`, 3ac7eda5), so ask 1 becomes: does the mended test hold on your Windows machine, and how long is its door's wait there?

Latest note: 2026-12-18, 13:14 UTC. Note number: 2.
