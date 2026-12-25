FAIL

# Code reader's delta on the officer's own orders at 0d08a853 (stage b402d773): N1, N2, N3

N1 is closed. My 85 forms of N3 are closed. The bounded forms of N2 give leave, but for one. Two places where a class gives way let a plain forbidding through; the first is new in a8a6ea5f. All three musts are small, all in `freesail/world/leave.py`. A mend for all three, tried in my copy, is `cure.diff` beside this: test_knowledge passes with it (126 passed, 27 slow left out).

| commit | verdict |
|---|---|
| 396c372b (three closed classes) | FAIL: M2, M3 |
| 71d985e5 (trunk merged) | not read, but for what touches the leave |
| a8a6ea5f (a "no" of the case) | FAIL: M1 |
| 0d08a853 (older saves) | nothing found on N1 to N3; its reading of saves is the other reader's |

## Musts

**M1. A forbidding after a case is dropped, and the next work in the sentence is leave.** Class (a) is not honoured. Played: `tell the officer while I am below do not set the royals, or heave to`. The log: "The officer of the watch may heave to, by the captain's word." The officer off watch orders "heave to" and it is carried out. The same with "do not reef and heave to", and over an older leave, which stands.
By the reading also: "if it blows do not set the royals, or tack ship"; "when she is close do not wear ship, or tack ship"; "since it blows never set the royals and tack ship"; "because it blows no one is to set the royals and tack ship"; "until I come up do not wear ship, tack ship, or heave to". Eleven of my 25 sentences for this place slip. None of the eleven did at 396c372b or at 7289cea8.
Cause: `_THE_CASE` strikes out everything from "if / when / while ..." to the end of the clause before a "no" is looked for. Where the case comes first, that is the forbidding itself. With a comma after the case it is right.
Least mend, tried: strike the case out only where an order stands before it in the clause (`_asked` of what is before it is not `ASKS`). All eleven are then barred, and "you may brace the yards if there is no wind to trim to ..." is leave still.

**M2. What waits for the captain's word is leave where the word is not "my" or "I", or is said another way after "only", and where it is "but not without my leave".** Class (c) is not honoured, at the places where "only" and "without" give way. Played, each carried out by the officer off watch: told "heave to only with the captain's leave", "heave to only after you have my word", "heave to, but not without my leave"; and by name `you may heave to only with the captain's leave`, `you may heave to only after you have my word`.
By the reading also: "only when / if the captain says so", "only on the captain's word", "only when you have my word", "only when you hear from me", "only at my bidding", "only after asking me"; and, with no "only", "when the captain gives the word", "on the captain's order". All slipped at 7289cea8 too. The mend reads "the captain wants you to X" as his own voice, so it should read "the captain's leave" so.
Least mend, tried: `the captain (says / gives ...)` and `the captain's (word / leave ...)` beside `i` and `my` in `_HIS_WORD`; "not without my" there; and an "only" after the order that has "I", "me", "my" or "the captain" after it holds. "Come up a quarter point only" and "tack ship only if the wind backs" are leave still. With "but" before it, "only after you have my word" still slips under my mend.

**M3. "He has my leave to X" and "he may X" are refused.** A grant of the bounded form as nudge 501 defines it: none of the three classes, no question, no past, the order whole. It is neither an event's condition nor an aside. Played: `tell the officer he may heave to`, `tell the officer that he may heave to` and `tell the officer he has my leave to heave to` give nothing, and the log says nothing of it. "He is to X", "that he has my leave to X" and "the officer may X" are leave. At f6335e53 all were. After `tell the officer` it is how a captain types it. I had set "he may X" down as doubtful on 24 December; played, I hold it plain. Nudge 501's own list of examples does not name either, so if you read the bound as that list alone, this is a should.
Cause: `_TOLD_OF` lets by only "he is to"; `_ANOTHERS` takes "he may" for a thing said of another.
Least mend, tried: one line in `_ASKING` for "he may / is to / has my ... to", and the same let by in `_TOLD_OF`. "He may not X" is barred still.

## What was asked

1. **N1: closed.** Played: my twelve cases by `less.py`, every one refuses the part. Held by `test_a_part_taken_out_of_a_leave_is_no_leave_however_it_was_given`. With the fault planted again (`names_no_other` not asking `less`), two of its three rows fail; the third is a leave told, which never had the fault.
2. **N2.** Every form your nudge 501 names gives leave, and so do all 44 of the test's `PLAINLY`. My file's 64 as they were: 44 leave, **20 refused, as the builder counts**. 19 are asides, conditions or a question; the other is "he has my leave to X" (M3). My 264 sentences: 48 refused (84 at 7289cea8, 34 at f6335e53). My 221 ways of beginning: 20 with a refusal (22 at 7289cea8), all with no comma. Refused now and not at 7289cea8: "by my order X", "no delay X", "without delay X", "don't wait X", "do not wait X", "no time to lose X", "there's no time to lose X", "it isn't blowing hard so X"; each holds a class word, so none is a must.
   **It is not written down for a seated captain.** The docs/agents/Harness.md of the round changes only the outside door; its chapter on the captain's word to an officer is untouched. In the code, rule 2 at the head of leave.py says what bars, and the bound itself is in the nudge and the test alone. S1.
3. **N3: my 85 give no leave, and nor do the rest of the 140.** 125 end an older leave and 15 hold it: of the 85, 15 hold. My count of the 85 agrees with the builder's (0 leave).
   **Are the classes closed in the code?** The negators and the verbs that take back are, each one list a reader can see whole (`_FORBID`, `_REVOKES`). The third is not: it is spread over `_HIS_WORD`, `_BEFORE_HIS_WORD`, `_FIRST`, `_HOLDS_THE_LAST` and `_HOLDS_THE_REST`, by phrases, and M2 is what they have not.
   **The four places:**
   | place | real forbiddings tried | slip |
   |---|---|---|
   | "only" not of his word | 21 | 9 plain ones (M2), and "only never", which is nonsense |
   | "do not wait for me, tack ship" | 18 | none |
   | "without delay" | 16 | "tack ship, not without my word" (M2); "tack ship without my leave and I'll have you broke", a threat, for which I ask nothing |
   | a "no" in the case | 25 | 11 (M1) |
4. **The three to weigh.** None is barred by a class. Each falls to another rule: after words that are not on the list of ways of asking (`_ASKING`), an order must name a thing the grammar knows (`_order_at`), and the grammar takes any words after "engage" and "allow for".
   - "Heave the cask and prepare to engage with round shot", and the same after "you may heave the cask and": "prepare to" is not on the list. He would be surprised, mildly: "prepare to open fire" and "prepare to tack ship" are leave. But to prepare is not to engage, and "you may engage with round shot" is leave. A may.
   - "E by N now to allow for the ebb": no surprise. It says why he steers so. Right as it is.
5. **The seven rows.** At 7289cea8 each ended the older leave; now each leaves it standing; told alone, each gave none and gives none.
   - **Passed, by your ruling that the third class ends none (five):** "tack ship when I give the word"; "wait till I come up, then tack ship"; "wait to tack ship till I come up"; "when I give the word, tack ship"; "when I say, tack ship".
   - **Not passed (two):** "tack ship, but not till I come up" and "tack ship, but not till I say". They hold a "not" that bears on the tacking, and by your ruling the first class ends. The officer allowed before may tack at once, straight after the captain has said not yet. The two classes meet here and your ruling does not say which goes first, so I make it S2 and no must.
   In all seven the older word lets him do now what he has just been told to wait for. That is what your ruling gives; I say it once.
6. **Tests:** below.

## Shoulds

- **S1.** Write the bound in Harness.md's chapter on the captain's word: a sentence that holds the order whole, without a "no", a taking back or a waiting for his word, is leave; say `you may X` or `tell the officer to X` where in doubt. The same chapter still says "Several grants of one order stand together and the reading lists them all", which a second course for another place no longer does.
- **S2.** The two rows of (5): your ruling on which class goes first.
- **S3.** `you may let go the best bower`, then `you may not let go`: "was not allowed to let go", and the officer lets it go. `you may not set` after a told "set the royals" is mended. The captain is told that nothing was taken back.
- **S4.** The tuning notes name two places where a class gives way; there are four, and they are where a next reader should look. The test has no forbidding beside any of them.

## Mays

- "By my order X" is refused with no word why, by `by my ... order` in the third class.
- "Prepare to" on the list of ways of asking, if you want (4)'s first two back.

## What ran

- tests/test_knowledge.py, tests/test_officer.py, tests/test_captain.py on the stage's tree: **222 passed in 514 s, 27 slow left out, exit 0** (2 workers, under `timeout` and `ulimit -v 4000000`). No failure to keep.
- Plants: N1's fault, 2 failed and 2 passed; a8a6ea5f's line taken out, 1 failed and 5 passed. Both held.
- With `cure.diff`: test_knowledge 126 passed, 27 slow left out, exit 0; my 140 forms still give no leave; my 264 sentences, 46 refused.
- "Played" is by the player's officer, off watch, the captain having the deck (`play8.py`, `less.py`, `play7.py`). "By the reading" is `leave.told_covers` aboard the frigate (`four.py`, `v.py`, `he.py`, `n2.py`). Outputs beside this: four_stage.txt, play8.txt, three.txt, back2.txt, lists.txt, lead2.txt, less.txt, play7.txt, tests8.txt, tests_cure.txt.
- Nothing died or was run again. The stage is untouched. No model and no agent program was started.

## Not checked

How leave is heard again when a save is opened; the 27 slow tests of those files and the rest of the suite; `cure.diff` against test_officer and test_captain; the builder's counts over the 41 kept saves and the 348 orders, but for the three asked; a model captain in play.
