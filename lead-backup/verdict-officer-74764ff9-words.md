FAIL: two musts, one small mend for both (tried). The two musts of the last round are closed as I wrote them.

Read: 915a20a79, on the stage 75fddd736, beside 535fc8af. All below is observed unless marked "by reading". "Leave" is what the officer may then do.

## Musts

**M1. A wait for the captain's word is leave** (third class not honoured).
- *Lost since 535fc8af, and first by my own mend, which the commit copied:* `heave to when you have my permission`, and "the captain's permission", "my consent", "the captain's authority", "my bidding"; also `heave to by my signal only` ("my call only", "the captain's signal only"). All held at 535fc8af. Played: the log says "The officer of the watch may heave to, by the captain's word", and he may; the same by `you may ...`. My list of what he "has" was too short.
- *Old, the same at 535fc8af:* `heave to, but not before the captain says`, "but not before you have my word", "not before you hear from me", `but not until told`, "but not until you are told". "Not before I say" holds; these do not. Two played.

**M2. A plain order is refused, and an older leave ended, by the new "or".** `tack ship now or never`, `it is now or never, tack ship`, `heave to whether or no`, `tack ship or no`. Leave at 535fc8af when told; now none, and after `tack ship` the log says "The captain's word to tack ship is taken back" (played). Cause: the sentence is cut at the "or", and a bare "never" or "no" after it is read as "...; no, don't". With a comma ("tack ship, now or never") it is leave. `you may tack ship now or never` is refused too, but was at 535fc8af (by reading: "never" barred it there).

**Mend for both: `SCRATCH/revoff10/mend.diff`**, on the stage's leave.py. It adds to the patterns that are there: "not before" beside "not till"; permission, consent, authority and bidding after "you have my"; "only" after every one of `_WORD`; "not till / not until (you are) told"; no cut at an "or" before "no" or "never"; and "now or never" beside "never mind". With it every sentence of M1 and M2 comes right (five of them played, and "you may ..." of two); no sentence of my earlier sets, and none of 1,188 captains' sentences or 1,325 pairs, reads otherwise than at the commit; 59 chosen tests of test_knowledge pass. Its cost: "do not set the jib or never tack ship" leaves an older leave to tack, as at 535fc8af.

## Shoulds

- **S1. A "no" still dropped past an "or", where an older leave stands** (as at 535fc8af; none gives leave alone): `do not set the fore or main royal` over a leave of the main royal (played: he may still set it); `do not let go the small bower or the best bower` (and with "and") over a leave of the best bower; `do not steer north or west` over a leave of west. The second half has lost its verb and is not read. By your measure, strictly, the first class is not honoured here; I keep it a should, as I did the like last round. Yours to rule.
- **S2.** `tack ship without delay or wear ship`, over a leave to wear: now ends it; at 535fc8af it stood. With "and" it did so already. "Without delay" gives way for its own order but still forbids the next.
- **S3.** `if there is no wind heave to or wear ship`, with no comma: now also ends an older leave to wear. It gave none alone before either.

## Mays

- `heave to when you hear from the captain`, "when the captain wishes", "but not until the captain comes up" are leave, as before; "I" in their place holds.
- `he may`'s kin "by my permission" and "with my permission" are leave where "by my leave" waits, as before. I left them.
- The kept words after an order lose their "or" in two captains' sentences (question 3). I found no order that comes out otherwise for it.

## What was asked

1. **My two musts: closed.** All my own sentences come right: 15 waiting forms hold, 14 plain or bounded ones are leave over four orders. Seven played, log and leave agree, "steer west until I tell you otherwise" over a leave with them.
2. **"A little shorter": nothing my mend caught is missed.** 2,634 made-up forms, my earlier sets (some 4,200 questions), and all forms of the builder's test over four orders. They differ in two ways only, and the commit is right in both:
   - *say so*: "when / once / as soon as / after / not till / but not until you have (get, hear) my, or the captain's, say so", and "on / at / with / only on the captain's say so" hold; by mine they were leave. (All 190 differences in the made-up forms.)
   - *the "or"*, which mine did not have: over an older leave, "do not set the royals or X", "do not set the jib or X", "if it blows do not set the royals or X", "when she is close do not wear ship or X" now end it.
   What both miss is M1.
3. **Nothing moves: true of leave.** 1,175 different sentences in the file (1,188 with their ship): what each gives, forbids or times is the same. Two differ in the words kept after the order, where an "or" has fallen out:
   - brig: "We may also give the order "trim for close hauled" ... "trim for the wind abeam" or "trim for the wind large" ..."
   - brig: "YOu may manually brace the yards if there is no wind to trim to, something like "brace the yards square" or "brace the yards up two points" ..."
   Of the 1,325 pairs none differs, and all are as the file has them. (The notes say 1,160 sentences; I count 1,175.)
4. **The "or" where it should not carry.** 75 or so sentences.
   - Your first: "do not tack, or wear if you must": no leave to wear, before and after. It is a comma's "or", unchanged; I would not call it wrong.
   - "no royals or she will carry away her topgallant masts": forbids nothing (no verb), before and after; an order after it is leave.
   - "do not tack ship or she will miss stays, wear ship", "do not wait or delay, tack ship", "do not hesitate to tack ship or wear ship", "you may tack ship or wear ship", "tack ship or not as you think best": all leave.
   - Better than before: "no doubt you may tack ship or wear ship" and "you may heave to if she will not lie up or tack ship" now give the second order.
   - Leave wrongly refused: M2, S2, S3. A "no" wrongly dropped: S1.
5. **Harness.md: says what the code does**, but for M1: "a wait for the captain's word" bars only in the forms it knows. The new line, "`until I say` waits for nothing: it is how long the order lasts, and is leave", is true, played.

## What ran

`tests/test_knowledge.py` on the stage: 145 passed, exit 0, 9 min 27 s, 2 workers. With the mend, 59 chosen tests: passed, exit 0. My own scripts, in this directory.

## Not checked

The 27 slow tests; test_officer and test_captain; the whole of test_knowledge with the mend; the other two commits; the saves themselves. No model was called and no agent program started.

## The reader's tried mend (mend.diff), as text

```diff
--- freesail/world/leave.py	2026-12-25 02:26:30.981772549 +0000
+++ SCRATCH/revoff10/leave_cure.py	2026-12-25 02:48:08.997345779 +0000
@@ -101,6 +101,7 @@
 _NO_FORBIDDING = re.compile(
     r"\b(?:why (?:not|don t you|do you not)|(?:do not|don t|never|not) (?:fail|forget|hesitate"
     r"|mind|worry|wait|call)|never mind|no (?:doubt|matter|problem|trouble|sooner)|if not|not only"
+    r"|now or never"
     r"|not (?:before|till|until|later than)(?! i\b))\b"
 )
 _THE_CASE = re.compile(r"\b(?:if|when|while|since|because|as long as|until|till)\b.*$")
@@ -142,7 +143,9 @@
 # "wait"; "by my order" gives it, and "by my leave" waits. "Till I come up" and "when she is round"
 # hold nothing; nor does an "only" after the order that is not of his word ("come up a quarter
 # point only"), as captains have said it
-_THEN = "(?:when|whenever|once|if|as soon as|unless|after|the moment|not till|not until)"
+_THEN = (
+    "(?:when|whenever|once|if|as soon as|unless|after|the moment|not till|not until|not before)"
+)
 _WORD = r"(?:\w+ )?(?:order|word|command|signal|mark|leave|call|say so)"
 _HIS_WORD = (
     r"(?<!not )(?<!don t )wait\w* (?:for|till|until)"
@@ -150,10 +153,12 @@
     r"|not (?:before|till|until) i|not without my"
     rf"|{_THEN} the captain (?:says|gives|tells|orders|calls|bids)"
     rf"|{_THEN} you (?:have|ve|hear|get|receive)(?: \w+){{0,2}}"
-    rf" (?:me|(?:my|the captain s) {_WORD})"
+    rf" (?:me|(?:my|the captain s) (?:{_WORD}|permission|consent|authority|bidding))"
     rf"|(?:on|at|with|for) my {_WORD}|(?:on|at|with) the captain s {_WORD}"
-    r"|by (?:my|the captain s) (?:\w+ )?(?:leave|(?:order|word|command) only)"
-    r"|(?:when|if|as|unless) (?:told|called|ordered|bid)|leave it to me|for me to"
+    r"|by (?:my|the captain s) (?:\w+ )?leave"
+    rf"|by (?:my|the captain s) {_WORD} only"
+    r"|(?:when|if|as|unless|not till|not until)(?: you are)? (?:told|called|ordered|bid)"
+    r"|leave it to me|for me to"
 )
 # "Only at my bidding", "only after asking me"
 _OF_HIM = r"\bonly (?!then\b)(?:\w+ ){0,6}?(?:me|i \w+|(?:my|the captain(?: s)?) (?:\w+ )?\w+)$"
@@ -185,7 +190,7 @@
 _THEM = re.compile(r"\b(?:you|we)\b")
 _TURNS = re.compile(r"^(?:but|only|instead)\b")
 _PARTS = re.compile(r"(,|\band then\b|\bthen\b|\band\b|(?=\bbut\b))")
-_OR = re.compile(r"(?i)(\bn?or\b)(?! not\b)")
+_OR = re.compile(r"(?i)(\bn?or\b)(?! (?:not|no|never)\b)")
 # "Belay that", however he goes on ("directly", "sir", "that order to tack"), but of a thing of the
 # ship's ("belay that jib halliard"); "as you were saying" is talk
 _TAKEN_BACK = re.compile(
```
