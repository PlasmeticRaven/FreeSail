# Carried fault 442: who stands in for a captain obeys signals of long before

**What was wrong.** While a model has a ship's captain's station the signals her people read wait in
her locker (`signals.note_seen`), and nobody marks them: her rules' captain looks at them, and he
does not command. When he stood in, for a captain paused, silent or away aboard another ship, he
answered and obeyed every one in his first minute (`signalling._handle_log`), hours old and long
hauled down: a consort made sail, or gave chase, by an order of long before. It was found on a
squadron's save, once a ship of it was commanded again: ten signals answered in one second by each of
three ships, and an order to anchor obeyed again. It was so at a pause before; carried fault 439
brought it to every visit.

**What is so now.** He takes up what is still flying, and what was read within the last six minutes
(`LONG_PAST_S`), and lets the rest be.

**Whose reading comes late by right.**

| Who | How often he looks | What changes for him |
|---|---|---|
| a rules' captain of a ship whole, a prize's among them | every minute | nothing: each is a minute old |
| one new to her: a game begun, or a ship made whole with no captain before | first after five minutes, then every minute | nothing: six minutes are given for it. At two he lost a signal read and hauled down in his first five |
| the far brain, of a ship with no crew or asleep | every minute, and what he reads he handles in the same call | nothing |
| one held by an order over his head (a director's, or his commander's) | not until the hold is out | what came down while he was held is let be, and what still flies is taken up. It was all obeyed at the end of the hold |

**Which signals have no flying state: none.** A gun in fog and a light by night are hoists of their
books as the flags are, and fly by the same clock: a numerary signal, a convoy's, a night's and a
fog's a glass, unless hauled down sooner; the private signal ten minutes; an answer or a reply five;
a telegraphic sentence two minutes from its last hoist. So at three minutes every one but the
sentence is flying still, and the sentence is within the six; it orders nothing.

**Tests:** `tests/test_signal_long_past.py`, six. Paused, aboard us, and fallen silent by himself, the
signal long down: let be (all three fail without it). Paused and aboard us with it still flying:
obeyed, as before. A captain new to her, the signal down before he first looked: answered (it fails
at two minutes).
