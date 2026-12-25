FAIL: two musts, one small mend for both (tried). The three musts of the last round are closed.

Read: c3089825, 0d08a8537..535fc8af5. "Observed" is what I ran; "by reading" what I did not.

## Musts

**M1. "Not till the captain says" is leave, and stands over nothing** (third class not honoured). Observed, played:
`tell the officer heave to, but not till the captain says` : the log says "The officer of the watch may heave to, by the captain's word", and he may. The same for `..., but not until you hear from me`. After an older leave it stays leave.
"Not till I say" is held; the captain's name and "you hear from me" are read after `till` but not after `not till`. It is no new fault: 7289cea8 and 0d08a8537 have it too. I did not try it last time.

**M2. A plain grant is refused, and an older one is ended, by the new words of the third class.** Observed, over heave to, tack ship, set the royals and steer north; the first three were leave at 0d08a8537:
- `heave to at once, by the captain's order`: no leave
- `heave to until you hear from me` (also "until the captain says"): no leave
- `heave to when you have my boat alongside`: no leave
- `steer west until I tell you otherwise` (also "until I say", "by my order"): no leave already at 0d08a8537 and leave at 7289cea8. New now: said after `steer west`, the log says "The captain's word to steer west is taken back", and he may not.
- `you may heave to until you hear from me` is answered "That is no leave yet: the officer of the watch is to wait for the captain's word", which is the opposite of what was said.

Cause: `till|until` say when an order ENDS, and hold it only after "not" or "wait"; "by my order" gives an order, and only "by my leave" or "by my order only" waits; "you have ... my" takes any thing of the captain's.
Nudge 501's list for class (c) does name "until I say", so that one is yours to rule; I count it by your later rule, a bounded grant refused.

**Mend for both, tried: `<the reader's folder>/revOff9/mend.diff`** (seven lines of `_THEN` and `_HIS_WORD`; no list of sentences; one line needs folding to the line length). With it: every sentence above comes right, played; 15 waiting forms ("when you have my word", "only by my order", "by my leave", "only until I say", ...) all hold; the four places, the N3 forms and the 221 leads read as before; one more plain order is heard ("by my order set the royals"); `tests/test_knowledge.py` 141 passed.

## Shoulds

- **S1.** No test holds the line `{_THEN} you (have|hear|get|receive) ... my`: planted out, all 31 picked tests pass, since each of the forms in `HELD` for it begins with "only" and is caught by `_ONLY_HIS`. "when you have my word", without "only", would hold it.
- **S2.** `do not set the royals or tack ship`, with no comma, gives no leave but leaves an older leave to tack ship standing ("do not reef or tack ship" ends it). As before the round (observed at 7289cea8 and 0d08a8537).

## What was asked

1. **My musts again (observed).** First place: 0 of 25 slip (11 before). Second: none, "but only after you have my word" with them. Third: "he may", "that he may", "he has my leave / order / the captain's leave to" all leave; "he may not" bars. Mends planted out one at a time: the case, 5 tests fail; "the captain", 4; "only ... me/my", 4; "he may", 5; "he has my", 5; the name alone, 1 (`let go`); HOLDS ending the older leave, 4. Only S1's line fails none.
2. **N3 (observed).** 140 forms: 0 give leave, 0 keep an older one (0 and 15 before). N2: 19 of 64 refused (20); 46 of 264 sentences (48); 221 leads, 20 with a refusal (the same 20).
3. **Seven rows (observed).** All seven end the older leave and give none alone, by the reading. Two played, "heave to when I give the word" and "wait till I come up, then heave to", over a leave: the log says "The captain's word to heave to is taken back", and the officer is refused. They agree.
4. **`HELD`.** 34 lines; a reader can still see it whole. Your own kind, "at once, I have the captain's leave to say so", is leave. My three were all refused: M2.
5. **Harness.md.** In the right place: the second item under "What your word allows him", beside "A named thing", in the chapter on giving the deck. True to the code but for M1, and it does not say that "until I say" holds, which is right once M2 is mended. The line on several grants is now true (by reading).

## What ran

- `tests/test_knowledge.py`, `test_officer.py`, `test_captain.py` on the unmodified copy: 237 passed, exit 0, 17 min 40 s, 2 workers.
- `tests/test_knowledge.py` with the mend: 141 passed, exit 0. The eight plants, each on a `-k` choice of test_knowledge.

## Not checked

The 27 slow tests; test_officer and test_captain with the mend; the builder's 1,325 pairs and 348 orders; the load's part; the notes' words beyond the four places. No model was called and no agent program started.
