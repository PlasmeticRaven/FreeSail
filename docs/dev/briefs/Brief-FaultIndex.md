# Brief: the index of carried faults

**Written by the lead, 26 December 2026, at the owner's word of that day: "Can we formalize the milestone 6-7-8 proposal and start the work on closing out milestone 6 and 7 fully?" For a drafter of documents. No code is written for this, and none is changed.**

`docs/dev/CarriedForward-M7.md` holds every fault the project carries, one to a line, numbered 1 to 450, and the lines have grown very long: each is the whole history of its fault. Nobody can see from it what is open. Gate 8b of `docs/dev/MilestonePlan.md` is not passed until an index exists. You make it. The long entries stay as the record; you change nothing in them.

## What is asked

One page, `docs/dev/FaultIndex.md`:

1. **The index: one line a fault, in a table,** for every number in the long file, in order:
   - **number;**
   - **the fault in six words or so,** plain, from the entry's head;
   - **state,** one of: OPEN; IN HAND (being built or read: say by whom); MENDED (say where: the hash or the package, and "merged" only if the entry or `git log` on the trunk shows it merged); STRUCK (by the owner: quote the place); MOVED (into which number or package); NOT FOUND (the entry does not say and you could not tell);
   - **whose** (the session or package that has it, or "nobody");
   - **gate** (8b, 8c, 8d, "beside the gates", "later", or "none given"), from `docs/dev/MilestonePlan.md` and from the entry's own "placed" or "later" sentence;
   - **how you know,** in three words: "entry says", "git log", "plan's row", or "inferred".
2. **Four lists after it,** each of numbers with their six words: the faults that are OPEN with nobody; the faults that wait for a word of the owner's (and the question, in one line, put so that it can be answered yes or no where it can); the GRAVE ones that are open (grave means: a ship, a save or a purse lost, or the conduct of a model's consent); the faults marked MENDED by inference alone.
3. **The counts** by state and by gate, at the head of the page, with the trunk's commit you read at and the date.

## How to read the long file

Each fault is ONE LINE beginning with its number and a full stop ("433. "). Read the head of the line (what the fault is) and its last sentences (where it stands); bold sentences in capitals mark its turns ("MERGED", "PASSED", "NOT YET", "RULED", "LATER", "PLACED"). The latest sentence governs. Do not try to hold a whole line in mind. `docs/dev/Milestones-Status-2026-12-25.md` is a reader's survey of 25 December with a count by state: a starting point, not a source; it says itself what it inferred. `docs/dev/MilestonePlan.md` has gate 8b's own list with each item's state today. Where a hash is named as merged, check it with `git merge-base --is-ancestor <hash> origin/claude/dreamy-darwin-d77nty`.

## Rules

- **Say only what the record or the repository shows.** "Inferred" is allowed and must be said. Never mark a fault MENDED because it is old.
- **Change no other file.** Not the long file, not the plan. Documents only; no workflow run; no pull request; nothing in `docs/agents/consent/`.
- **Nothing private goes into the page:** no name of a folder on the owner's machine, no name of a model or session the owner seats in play, no address, no key. Use no gendered pronoun for the owner, a reader or a player.
- **Your branch is `claude/closeout-fault-index`:** create it from the trunk (`claude/dreamy-darwin-d77nty`) and push only there; never the trunk, never a force-push.
- The file moves while you read: faults are added at its end every hour. Index what is there at the commit you start from, say which commit, and add in a last pass what came after.

## How you report

By `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, your whole message as the trigger's own prompt, beginning "From the index's drafter:", and no `run_once_at`), then `fire_trigger` with the trigger's id alone. First, when the first hundred numbers are done: the table's head and twenty of its rows, so that the form can be put right early. Then the page's commit when it is whole, with the counts and the four lists' lengths.
