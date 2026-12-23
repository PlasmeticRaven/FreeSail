# The reader's tenth verdict: 820e5dc2 and ae8ad4f6

- **820e5dc2 (the library's two long pages, and `read_log`'s words): PASS WITH FINDINGS.** No must, three shoulds. The chief one: the refusal catches one word of five that ask for the whole.
- **ae8ad4f6 (the tests' shared file), the doors' side: PASS.** No must, no should.

No real agent program was started. Not shown here: anything of a real program or a real model.

## 820e5dc2

### SHOULD

**S1. The whole is still served, by other words.** OBSERVED. `_page_by_contents` (`freesail/agents/mcp_server.py`) knows the section `all` and the topics `catalogue` and `grammar`. The library itself takes more:
- sections `whole`, `the whole`, `everything` and `the whole chapter` (`tools.ALL_WORDS`): the catalogue came in 9 parts and the grammar in 5;
- topics `evolutions`, `the evolutions`, `orders` and `the order language`, with `all`: the same.

Nothing is lost by it, and the parts are whole. But the line "is not given whole at this door" is then untrue, and the ruling holds only for a model that uses the one word. Least mend: ask the library's own reading of topic and section (`ALL_WORDS`, and the topic's key), not a second list.

**S2. A search is answered as if it were a refusal.** OBSERVED. `library(topic='catalogue', section='all', find='goose-wing')` gives the line "not given whole ... Its contents follow", and what follows is six paragraphs of a search. The library serves `find` before `section`, so nothing whole was asked for. Least mend: leave a call with `find` alone.

**S3. Five sentences the game serves still offer the whole.** OBSERVED, as they read today:
- the page's first line: "The whole, about 27,820 tokens (section='all')." (The catalogue's: "Every evolution in full, about 48,030 tokens (section='all').")
- its last line: "the whole: section='all'";
- the `library` tool's own description: "section='all' the whole";
- the library's contents page: "section='all' the whole";
- the answer to a section not found: "section='all' serves the whole."

*Is a model misled?* A little, and at small cost. The first two stand right under the refusal and contradict it; the other three send a model to ask in the first place. A model that believes them gets the same contents once more and has spent a call. The lead has ruled on the first two. The other three want the same, or a word that this holds for the pages short enough.

### MAY

- **`read_log`'s figures are of one game.** With 1,100 lines of about 150 characters, 200 lines came in 3 parts and 1,000 in 13, where the sentence says two and ten. "About" would cover it.
- **The test of every tool's longest result** no longer has any library page longer than one part. With the library alone left unparted, that test passed; others caught it. The grammar's section 1 is 46,918 characters, so asking for it would restore what was given up.
- **A call the client cut off** comes back later without the refusal's line, the contents only. OBSERVED.
- **The record of the call:** the game is given the call without its section, though the bridge says the raw is "the call as the client sent it". INFERRED.

### What was asked by name

**Is the line true at its figures?** Yes. The catalogue is 192,311 characters and came in 9 parts; the grammar 111,487, in 5. The figures are measured at each call.

**Can every section be reached?** Yes. I asked the library for each of the catalogue's 116 sections and the grammar's 11, by number and by heading: every one came whole, and every heading stands in the contents. The bridge passes a section on as asked. Outside the sections the catalogue whole holds one title line and the grammar nothing. The grammar's section 1 comes in parts. The catalogue's contents show no numbers, though the line says "or its number"; the numbers do work.

**The pin moved.** For `read_log` the tests still hold that its words begin with the table's, that the schema is the table's, that they end with the new sentence, and that all fits in 2,048 bytes. Given up: anything put *between* the two. I put a false sentence there and nothing failed. Equality with the table's words plus the one sentence would close it.

**The two older tests.** *The wake between parts* still catches what it did: a part made to take the turn failed it. *Every tool's longest*: see the second may.

**Is refusing the whole the right road?** I would keep it. The catalogue whole is about 48,000 tokens for a model that wants one evolution, and an urgent line can come in any of nine calls. Two things on the other side:
- a turn allows 32 reads and notes, and nine parts count as one of them; a model that truly wants all 116 sections needs four turns;
- so I would not make the refusal hard to pass on purpose. If the lead likes, the line could name one word that does give the whole in its parts, and S1 becomes a choice made in the open.

## ae8ad4f6

**Can any test of the doors still start a program that a machine's settings name?** Not by this road. I put a harbour at its default settings under test on a machine that named a trial file, with a program in it, and also named one in the first door's own variable. I asked what each door would start, and started nothing:

| | the harbour reads | either door would start |
|---|---|---|
| line in, no workers and two | the person's own default file | nothing |
| line taken out, no workers and two | the trial file | **the trial file's program** |

Both files named a marked program; neither was ever started, in any run.

**Does a runner who set the variable now run under something else?** Yes. The trial file is not read at all. A harbour left at its default reads the person's *own* default file instead, if there is one.

*Does it matter?* For programs, no: a program in that file is not taken under test. For the rest, I watched every opening of both files through the test files below. Four tests opened the person's own file, all to read and none to write: one each in `test_agent_api` and `test_clock_fault`, and two in `test_mcp_server`. With that file made unreadable as settings, all four still passed. So a run like the lead's is sound, but it did not test the trial file's programs, and a runner should not believe it did. The stand-ins first on the path are not looked for either, since the doors do not search under test.

**The line taken out:** all three cases fail, as the builder says; the other tests of those files pass.

### MAY
- To keep the person's own file out of it too, the shared file could name a path that does not exist, rather than name none.
- Not of this commit: several tests of the API door let that maker's library look for a profile in the person's own configuration folder, and four openings were of the desktop client's configuration file. All read only.

## What ran

Python 3.13, all fast and slow, at ae8ad4f6 (which holds 820e5dc2), with the variable set on purpose to a trial file:
- `test_claude_door`, `test_outside_door`, `test_token_doors`, `test_settings`, `test_harbour`, `test_downloads`: 386 passed.
- `test_mcp_server`, `test_agent_api`: 146 passed.
- `test_pictures`, `test_sail_keys_doors`, `test_clock_fault`, `test_consent`, `test_consent_promises`, `test_server`, `test_api_door`, `test_local_runner`: 238 passed.

Faults planted: the line taken out of the shared file, caught. In 820e5dc2 five: caught were a part taking the turn, the limit at 40,000, and the library unparted; not caught were a sentence put into `read_log`'s words, and a search lost when `section: all` is sent with it (S2's road). These copies were run against the tests this commit touches, and two of the side-by-side.

## Not checked

The whole suite, and how the shared file deals its tests: the second reader's side. 820e5dc2 by itself, but for my own trials of it. Windows. The commit still to come from the ninth reading.
