# Brief: the close-out pages for milestones 6, 7b and 7

**Written by the lead, 26 December 2026, at the owner's word of that day: "Can we formalize the milestone 6-7-8 proposal and start the work on closing out milestone 6 and 7 fully?" For a drafter of documents. No code is written, read for faults, or run for this.**

You draft three pages from the project's records. The lead checks them; the owner reads the result. FreeSail is a text-first simulation of the age of sail; the owner plays it, is no programmer, and rules on what the game is.

## What is asked

Three pages, in the form the earlier ones have (`docs/dev/M4-CloseOut.md`, `docs/dev/M5-CloseOut-5b.md`, `docs/dev/M5-CloseOut-5c.md`: read all three first):

1. `docs/dev/M6-CloseOut.md` (milestone 6, with its sub-gates 6a, 6b, 6c).
2. `docs/dev/M7b-CloseOut.md` (milestone 7b, the director).
3. `docs/dev/M7-CloseOut.md` (milestone 7).

Each says, in this order:

- **What landed:** the packages, a line or a short paragraph each, from the milestone's own work-packages page.
- **Each gate, with its verdict in the owner's own words,** quoted word for word, with the file it is quoted from (`docs/gates/gate-m6a.md`, `gate-m6a-2.md`, `gate-m6c.md`, `gate-m7-interim.md`, `gate-m7.md`, and the playtests under `docs/playtests/`).
- **What was never played** of each gate's walk.
- **What was handed on, and where it stands today:** each thing, with the carried fault's number or the package that took it, and its present state (mended, with where; open; struck; not found).

And two tables that the proposal's section 2 asks for (`docs/dev/Milestones-6-7-8-Proposal-2026-12-25.md`):

- **In each page: what the milestone left that is in no list today** (the proposal's table in 2(b)). Check each row against the records: say whether it is so, and where it stands. The column "placing" you fill with the lead's proposal from that table and the word PROPOSED: the owner has not yet ruled on them.
- **In `M7-CloseOut.md`: milestone 7's list, discharged.** The list carried forward on 24 November 2026 (the head of `docs/dev/CarriedForward-M7.md` and the gate's page say what was on it: the owner's four, the ten not mended at the gate, the older faults), gone through line by line: MENDED (say where: the hash, the package, the merge) or MOVED into milestone 8's backlog under its number, with its gate from `docs/dev/MilestonePlan.md` where it has one. End the table with a count of each kind.

## Where to read

- `docs/dev/Milestones-6-7-8-Proposal-2026-12-25.md`: what the owner was asked and why.
- `docs/dev/Milestones-Status-2026-12-25.md`: a reader's survey of 25 December, facts with their places. A STARTING POINT, NOT A SOURCE: its own last section says what it did not check (it inferred thirty-two closures from the history). Verify what you take from it.
- `docs/dev/M6-WorkPackages.md`, `docs/dev/M7b-WorkPackages.md`, `docs/dev/M7-WorkPackages.md` (very long: search it, do not read it through), `docs/dev/CarriedForward-M7.md` (one fault to a line, and the lines are very long: read a line's head and its last state sentences), `docs/gates/`, `docs/playtests/`, the specifications `docs/TechnicalSpec-M6.md` and its fellows, `docs/DECISIONS.md` if it is there, and `git log` for where a thing merged.

## Rules

- **Facts only, each with its place** (the file, and the section or the line's number of the fault). Where the records do not say, write "not found in the records" and where you looked. Never fill a gap by inference without saying "inferred from" and what from.
- **The owner's words are quoted word for word** or not at all, and never improved. Use no gendered pronoun for the owner, a reader or a player.
- **Nothing private goes into a page:** no name of a folder on the owner's machine, no name of a model or a session that the owner seats in play, no address, no key. If a record you quote has one, leave that part out and say that you did.
- **Documents only.** You create the three pages and change no other file. You do not touch `docs/agents/consent/` or `docs/agents/ConsentBrief.md`, run no workflow, open no pull request.
- **Your branch is `claude/closeout-m6-m7`:** create it from the trunk (`claude/dreamy-darwin-d77nty`) and push only there; never the trunk, never a force-push.
- Plain words, short sentences, in the manner of the pages you were told to read first. A page of about one to two hundred lines is right; a table where the content is a table.

## How you report

By `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, your whole message as the trigger's own prompt, beginning "From the close-out drafter:", and no `run_once_at`), then `fire_trigger` with the trigger's id alone. First, within the hour: your outline for the three pages, and what you cannot find. Then each page as it is pushed, with its commit's hash, and at the end: the counts (packages, gates, things handed on by state), and a list of every place where you wrote "not found" or "inferred".
