NOT YET for `99d215732181f2cdca18a2bb558672886733fdee` (package 153, group A, the second successor): ONE MUST, in the new telling. VERDICT-59's must and five shoulds are righted.

First reader, 1 January 2027, the three commits above `91e6a6415` (e5ccf6975, 7302dfa2b, 99d215732). Scripts and the tried mend: `reader/captains-leave-63/`.

## MUST. An officer who may do the thing already is told that he has no leave for it

The telling I asked for looks at what his last words were, and not at whether he needs leave. Seen (`has_it.py`): an officer with the deck AND the general authority says to the captain "I am about to tack ship, sir"; the captain: "Very well". The captain's line ends "No leave is given by that: Mr Pearce's last words to you asked for none.", and the officer's next brief has "The captain's yes gives you no leave to tack ship: ... Ask for it plainly: 'ask the captain may I tack ship?'.", while `judge` lets him tack. The same for "I have ordered the watch to set the royals", for a plan, and for a leave by name that stands. A report and "Very well" are the most ordinary talk between the two. Neither the trunk nor `91e6a6415` says it.

**Least mend, tried** (`has-it-mend.diff`, 4 lines in `_no_leave_by_a_yes`): nothing is said where he may give the order as he stands. An officer who may not is told as built. The two sentences are not touched. With it `test_captains_leave_153.py` and `test_knowledge.py`: 350 passed. Test wanted: the report with the deck and the general authority, and with the leave by name.

## What was asked

- **"Can I" is OUT of `leave.py`** at this hash: e5ccf6975 put "can" in, 7302dfa2b takes it out and puts "should" in. Confirmed by the line and by play.
- **The claims.** "Should I" asks; "can I" and "can we" do not; "do not do it" and "never mind" end the leave, "do not set the topgallants" does not; five minutes; this seating only; told to both: all so.
- **The captain who turns in** gives the deck, from the quarterdeck and from aloft, and a model captain asleep until called does too.
- **A kept station whose door has gone** is not given the deck, by the real desk as well (`kept.py`, `back.py`), and is from the tick after the client is back. A save made meanwhile replays by both roads to the play's log.
- **One sentence of the claim is not so, and the code is right:** "a yes said to it is leave for nobody". For a KEPT station the yes IS leave, for the model it is kept for: it asked, its station is held, and it reads the yes and the leave in its brief when it is back. Only at a station LET GO is the yes nobody's. The commit's own title says "a station that nobody is at", which a reader takes for both.

## The plants: each mend taken out

Sixteen, each against the tests that hold it: fourteen are red. Two are green and ask nothing of the builder: the turning away of another's asking in `stationed_tick` (the same by the log is red), and the line that a let-go station's yes is nothing (taken out, the scene is the same: `letgo.py`; another check turns it away, I did not trace which). List: `plants.out.txt`.

## The three changed tests, not its own

- `test_the_captains_answer_is_his_word_and_a_yes_put_off_is_said_to_be_none` and `test_a_yes_put_off_is_said_to_be_no_leave_however_the_officer_asked` (`test_knowledge.py`): still catch an officer and a captain who both believe in a leave not taken, by "Yes, by and by."; the plain "Yes" is now held the other way, as ruled. That a yes to what asks no leave is none has gone from there, and is held in the new file by both doors.
- `test_a_word_said_between_people_and_heard_is_a_word_on_deck_for_the_stand_bys` (`test_director.py`): whole. The officer stands by a second time, since the giving of the deck wakes him, and a word in the cabin does not wake him from that.

## EDGE

The same model stands down and comes back within the five minutes; the captain answers its asking; it is told that its last words "were another's, who had the station before". They were its own, of its last seating.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set. On the hash: `test_captains_leave_153.py`, `test_knowledge.py`, `test_director.py`, `test_company_left_asleep.py`: 428 passed. Ruff on the changed files: clean.

## NOT CHECKED

The whole suite; group B above it; 542, 528 and the signals, as in VERDICT-59.
