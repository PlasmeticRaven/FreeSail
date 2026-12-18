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

Latest note: 2026-12-18, 11:31 UTC. Note number: 1.
