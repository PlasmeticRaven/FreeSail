# Report: package 90, the hails (carried faults 346 and 320)

The builder's account of who is put a hail and who is woken by it, on `claude/pkg-90-hails`,
branched from the trunk at 34b8670f. The newest entry is at the end. "Observed" is what was run on
this machine under Python 3.11.18 with the pinned tools; "by reading" is said of the rest.

## 1. The first report (25 December 2026, 00:18 UTC). Nothing is mended; the design waits for its answer

**In short.**

- **Fault 346 is on the trunk as the owner met it** (observed). A director told "standing by until a
  hail" is not woken by the player's hail, nor by an officer's, whatever the ship hailed. The
  owner's exact wordings are not needed: every wording for a hail that is taken sleeps through it
  but one ("a hail answered").
- **A director that stands by for a hail is deafer than one that stands by for nothing.** The hail
  is a notable line, and a director at its ordinary cadence is sampled on those. So a wording that
  is refused does better than one that is taken.
- **Waking alone does not mend it: the director has no sure way to answer.** The road
  `docs/agents/Harness.md` gives (`say as the captain of the Nancy: ...`) is refused by the game.
- **A ship whose station is let go, or paused, never answers at all** (observed; not known before).
  `hail.model_holds_her` counts a released station as held. Her book is not asked, no station
  hears, and the hailer waits for good.
- **A King's ship's or a cruiser's own first hail of the player's ship wakes nobody who stands by
  for "hailed"** (observed; not known before). It is written as a line of the sail's, and none of a
  hail's.
- **A model asleep at the hailed ship is woken** (observed): the rules' officer of the watch calls
  its captain. That half needs no mend.

### 1.1 The scenes

`tests/test_hails.py`: 55 tests, **45 fail and 10 pass** on this branch, every failure at the
assertion that shows the fault. The eight names that fail are in the file's `SHOWS`, and every other
name passes. The frigate and
a merchant brig, the Nancy, lie hove to two cables apart. Hails are given as orders. What came of
them is read from the logs and from the turns the scripted fakes were sent.

The director stands by for "a hail" in each row of this table. "By which rule" says what wakes, or
why nothing does.

| The hail | Is the director woken? | Is anyone else? | By which rule | The answer |
|---|---|---|---|---|
| the player's, to a far ship with no captain | **no** | nobody is there | the stand-by listens for `hail.heard` in the player's ship's log; the hail is `hail.made` there | her book's, at once |
| the player's, to a crewed ship no station holds | **no** | nobody is there | as above; `hail.heard` is written, in HER log, which the director is not sent | her book's, at once |
| the player's, to a ship whose station is let go | **no** | **nobody** | `model_holds_her` finds the released station and takes it for held | **none, ever** |
| the player's, to a ship whose station is paused | **no** | **nobody** | the same | **none, ever** |
| the player's, to a ship whose captain's model is asleep below | **no** | its captain, a second after | the rules' officer sends for him (`report.called`) | left to him |
| the same, a model at her officer's station too | **no** | that officer; her captain is left asleep | the urgent line; a held officer has the duty to call | left to them |
| an officer's, at the player's word, to each of the six above | **no** | as above | as above | as above |
| a model captain's, to another ship nobody holds, fifteen miles from the player | **no** | nobody | both lines are in the two ships' own logs | her book's, at once |
| a model captain's, TO the player's ship, the player asleep (fault 320) | yes, whatever it stands by for | the rules' officer calls the captain, and **the player sleeps on**; a model at the officer's station is woken | `hail.heard` is urgent in that log | **none; the hailer is told nothing in ten minutes** |
| the same, the player awake and silent | yes | the player sees the line | the same | **none; the hailer is told nothing** |
| a cutter's rules captain's, TO the player's ship as she comes within hail | **no** | **an officer standing by for "hailed" is not** | the line is `sail.within_hail`; no `hail.heard` is written | awaited (`hail_pending` is set), and nobody is told |

**Is the hail put before the director when it next wakes for another cause?** Yes for a hail made
from the player's ship, or to her: the hail and any answer are lines of its next sample (observed).
**No** for a hail between two other ships: that sample does not carry it (observed).

### 1.2 What each wording arms

Observed with a director's station on the trunk; an officer's stand-by is read by the same code.

| The wording | Taken? | What it listens for | Woken by the player's hail? |
|---|---|---|---|
| "a hail", "hail", "hails", "for a hail", "the next hail", "a hail or a watch" | yes | `hail.heard`: a hail made TO the ship whose log is read | **no** |
| "hailed", "until hailed" | yes | the same | **no** |
| "a sail spoken" | yes | `hail.exchange`, **which nothing in the game writes**: it can never come | **no** |
| "a sail within hail" | yes | `sail.within_hail`: once for each sail, as she first comes within four cables | **no** |
| "an urgent event" | yes | any urgent line; `hail.made` is notable | **no** |
| "a hail answered" | yes | `hail.answered`, so only where her book answers | yes |
| "a notable event" | yes | any notable line | yes |
| "we are hailed", "a ship hails", "until a ship hails", "a ship hails us", "someone hails" | **refused** | nothing: the director stays at its cadence | yes, by the cadence |
| "the player hails a ship", "the player's hail", "a hail from the player", "when the captain hails a ship", "the captain hails", "an officer hails a ship" | **refused** | the same | the same |
| "a hail made", "a hail is made", "a hail heard", "any hail", "the hail", "hailing" | **refused** | the same | the same |
| "a hail to another ship", "a hail to a ship", "another ship is hailed", "a ship is hailed", "a hail between ships", "a ship is spoken" | **refused** | the same | the same |

The last column's "by the cadence" was observed for "a hail made" and for a wording that names no
hail; for the other refused wordings it follows by reading, from the same code. It holds for a
director at the usual cadence, sampled on notable lines.

### 1.3 The design: one rule

> A hail is heard by everyone on the deck it reaches, and is answered by whoever has that deck and
> is awake there. Where a model or the player holds that person, nobody answers for him. Where
> nobody holds him, her book answers for him, and the director, if one is seated, is told and may
> speak for him. A hailer who gets no answer in five minutes is told so.

What it takes, in parts, so that each can be ruled on by itself:

1. **Who holds her is asked in one place.** `signalling._answers_by_table` already has the right
   rule, by the lead's word of 10 December: a captain's seat held and not paused, or the player's
   ship with no rules captain commanding her. `hail.model_holds_her` is made to read it. This mends
   the ship let go and the ship paused. (A paused station is still its holder's, so there her book
   answers and the director is not asked to speak.)
2. **A hail to a ship nobody holds is put to the director as a word,** as a question to a person
   nobody holds already is (`director.ask_unheld`). A word ends any stand-by, so it wakes whatever
   the director stands by for. It is told from the order itself, whoever gave it and from whatever
   ship, so a hail between two other ships reaches it too. It is not told of a hail its own hand
   gave. Her book still answers at once, so the hailer waits for nobody.
3. **"A hail" means any hail, made or heard;** "hailed" means a hail to this ship. The director has
   no ship, so for it "hailed" is any hail too. A wording that speaks of a hail and names no other
   event is taken as "a hail", and the answer says what is armed. "A sail within hail", "the pilot's
   hail" and "a hail from the masthead" stay what they are. A station's own hail does not end its
   own stand-by.
4. **The director can answer.** `say as the captain of the Nancy: ...` is performed while she is
   within hail of the ship that hailed her: his words are heard on that deck, and an answer costs no
   act. This holds for a far ship as for a crewed one.
5. **A King's ship's first hail is a hail:** `hail.heard`, urgent, beside the line of the sail.
6. **Fault 320: the deck answers for a captain who is not awake on it.** Where no held station is
   awake on her deck, the rules' officer of the watch answers with her name, as he has done at a
   hail of doubt since package 136 (`hail.officer_answers`), and her captain is sent for as today.
   Her name only: he obeys no "heave to", moves no sail, and says nothing under colours not her own.
   A player awake on deck, or a held officer awake, is left to answer, as now.
7. **The hailer is told.** With no answer in five minutes (`signalling.HAIL_WAIT_S`, the wait a hail
   of doubt has), a line in the hailer's log says so and ends a stand-by for "a hail answered".

**Proposed in two hashes.** The first is parts 1 to 4, the owner's case whole; the second is parts 5
to 7, fault 320 whole. The second writes new lines in the logs, and so is the one that can move a
pinned day.

### 1.4 The words a station would be served

New lines are drafts for the ruling. Old beside new:

| Where | Old | New |
|---|---|---|
| `stand_by("a hail")`, a station of a ship | "Standing by until a hail; you will be sampled then." | "Standing by until a hail (any hail: made from this ship, or heard on her deck); you will be sampled then." |
| the same, the director | the same as above | "Standing by until a hail (any hail, by any ship to any other); you will be sampled then." |
| `stand_by("we are hailed")` and its like | "'we are hailed' is not an event or an interval to stand by for, nor a reading's condition ..." | as the two rows above |
| the director's word at a hail to a ship nobody holds | none | "The captain, on the quarterdeck, hails the Nancy, a merchant brig, whose captain nobody holds: 'what ship is that?' Her book answered for him: 'The Nancy of Guernsey, ...'. He is yours to speak for if you will, while she is within hail, with world_order('say as the captain of the Nancy: <his words>'); it costs none of the day's acts, and no answer is owed." |
| the reason of that sample | none | "a hail to the Nancy, whom nobody holds" |
| `say as the captain of the Nancy: "Good day to you, sir."` | "The game has no way to do this as said: nobody answering to 'the captain of the Nancy' is among the people ..." | "Done: the Nancy's captain hailed the frigate: 'Good day to you, sir.'" |
| the player's ship's log, as a cutter hails her | "A cutter is within hail, ... She hails: 'What ship is that?'." | the same, and "A cutter, within hail, hails us: 'What ship is that?'." |
| the log of a ship whose captain is asleep, below or away | nothing after the hail | "Mr Pearce answers the hail: '...'." (the words he has at a hail of doubt) |
| the hailer's log after five minutes | nothing | "The frigate makes no answer to our hail." |

Harness.md §21d, chapters 20 and 23 of the primer and the stand-by's page in the library would each
be made true, old beside new, with the hash. No word of the consent conversation is touched, and
nothing under `docs/agents/consent/`.

### 1.5 What I expect to move among the pinned days

By reading; a count is running as this is pushed (every existing test of the files that hail, with
their slow tests, under a recorder that changes nothing), and its figures are the next entry.

- **The first hash: none.** Without a director seated, parts 1 to 4 write no line that was not
  written before, but where a ship whose station was let go, or paused, is hailed. The words of the
  events are not added to `readings.EVENTS`, so no brief and no tool's description grows: the natural
  wordings are read, not listed. A standing order's `at a hail then ...` reads the same event as the
  stand-by, and would fire on a hail made from the ship too; I found none in the books under `data/`.
- **The second hash: some.** Part 5 adds one line to every day on which a King's ship or a cruiser
  first comes within hail of the player's ship (a merchantman and a privateer have no such hail:
  observed). Parts 6 and 7 add one to every day on which a ship whose captain is held, and is asleep,
  below or silent, is hailed in no doubt. Each is one more line with its one cause, and no ship is
  moved by it.

### 1.6 The files I would change

| File | For | How much |
|---|---|---|
| `freesail/world/hail.py` | 1, 5, 6, 7 | most of the mend |
| `freesail/world/signalling.py` | 1 | its rule given a name both can read |
| `freesail/orders/signals.py` | 2 | the telling, after the hail's order |
| `freesail/agents/director.py` | 2, 4 | the word, beside `ask_unheld` |
| `freesail/api/signal_readings.py` | 3 | "a hail" takes `hail.made` too (`EventSpec.also`); "a sail spoken" the kind the log does write, `sail.spoke` |
| `freesail/world/orders.py` | 4 | `say as` finds another ship's captain |
| `freesail/core/extra_stores.py` | 7 | the hail awaiting its answer, declared |
| **`freesail/agents/harness.py`** (one of the unmerged files) | 3 | two places: `_one_stand_by`, before `if words in R.EVENTS` (about line 4430), one call; `_matched_in` (about line 1804), a station's own hail left out |
| `docs/agents/Harness.md`, the primer's chapters 20 and 23 | 3 to 7 | the sentences that become untrue |

None of the other unmerged files is touched.

### 1.7 What the code contradicts

- **The brief: "A ship nobody holds is answered by the table at once."** Not where her station was
  let go (observed), nor where it is paused.
- **The brief: the director "would answer for her".** Nothing puts the hail to it today. The one
  open road is its hand's order, `ship "Nancy": order hail the frigate: ...`. It works when she is
  crewed and her masthead has us in sight. It is refused for a far ship, and for a crewed one in the
  minute before her lookout's first look (each observed).
- **`Harness.md` §21d:** "`say as the captain of the Nancy: ...` within hail speaks for an unheld
  captain". It is refused (observed).
- **`Harness.md` §21d:** the officer of the watch gives these orders only "by his grant". An officer
  with neither the deck nor a grant hails and is obeyed, and `you may hail` is refused as naming no
  order he could be allowed (observed). Not part of this piece; I would leave it as it is.
- **`sleep` tells the player "so does an urgent line".** An urgent hail does not wake the player
  (observed). This is the must already given to the ships session in nudge 508, so part 6 leans on
  that mend and does not make its own.
- **An officer's own hail samples him again,** as "a notable event: Hailed a merchant brig ...",
  when he is not standing by: the line is written as the game's and not as his (observed). It costs
  him a turn. Not part of this piece.

### 1.8 What I ask

1. **Does her book still answer at once when a director is seated?** I recommend yes: the hailer has
   an answer in the same second, and the director may say more. The other way, her book waits for the
   director and answers after five minutes if it says nothing; the talk is then all the director's,
   and every hail waits on it.
2. **May every hail to a ship nobody holds wake the director, whatever it stands by for?** I
   recommend yes, by the owner's standing word. It costs one sample of the day's 48 for each hail
   given as an order. The rules captains' own exchanges with one another do not count.
3. **May the officer of the watch answer with the ship's name for a player who is asleep, below or
   out of the ship?** It is package 136's ruling for a hail of doubt, carried to every hail. By
   today's rule nobody answers for the player's own ship.
4. **Are the two hashes right, or should all seven parts be one?**

### 1.9 What was run

- `tests/test_hails.py` with its slow tests, on the commit that brings this file: 45 failed, 10
  passed, as section 1.1 says. Two of its tests take over five seconds and are on the slow list in
  `tests/conftest.py`. The two ships of the other scenes are built once and copied.
- `tests/test_conftest_lists.py`: green. `ruff check .` and `ruff format --check .`: clean.
- No whole tier was run. Nothing under `freesail/` is changed, so nothing but this file's own tests
  can have moved.
- The push check on this branch will be red while the faults stand, by the tests named in `SHOWS`.

## 2. The first hash built (25 December 2026, 01:11 UTC): 6ba4d82d, NOT YET NAMED; its runs are going

Built to the rule as the lead settled it (nudges 516 and 520), the trunk merged in at nudge 520. It
is named in the next entry, when the cloud's whole suite on it has been read.

**In short.** The owner's case is mended: every wording that slept wakes, whoever hails and whatever
ship is hailed, and the director can answer. A ship whose station is let go or paused answers by her
book. No new line is written in any log of a game with no director, but the answer of such a ship.
**A King's ship's own first hail is not the same rule** (it wants a line that is not written today),
so it is in the second hash, with fault 320.

### 2.1 Four readings of mine for you to pass or turn back

1. **The minutes: ten,** counted from the hail that last woke the director, and not from the last
   hail, so that a captain who goes on hailing cannot keep it asleep. Why ten: at five knots two
   ships on passing courses lie within four cables of one another for about ten minutes, so one
   meeting is one talk. It is one figure, `director.TALK_S`. By the squadron's count the cost is at
   most the 41 a day of today and falls with every repeat inside ten minutes. **What I would like
   measured, if you will:** for each of the 16 hails, its time, who hailed and whom; from that, how
   many would have woken a director at 5, 10, 15 and 30 minutes.
2. **"The same ship" is read as the same two ships.** A second captain's first hail to a ship that
   another has just hailed wakes the director.
3. **Two second hails wake it all the same, where the letter of nudge 520 would not:** any hail from
   the player's own ship (none in the squadron's 9.3 hours, so it costs nothing there), and a hail
   that answers words the director itself gave for her. Both by the owner's standing word on a
   doubt; without the second, a talk the director had taken up would fall dead at its first reply.
   Each is one line in `director.hail_passed` to take out.
4. **The words two far captains exchange as they meet** are no order's hail and stand in no log out
   of the player's sight, so the squadron's count could not see them. They are told only to a
   director that stands by for hails. Counted here: 3 in 10.0 hours in `the-channel-observed` (26
   ships), 1 in 4.8 hours in `merchant-ship` (31), 1 in 8.0 hours in `blockade`, none in 4.7 hours
   in `convoy-six`: some five to seven a day at the most, if you would have them wake it too.

### 2.2 What is served, old beside new

| Where | Old | New |
|---|---|---|
| `stand_by("a hail")`, at a ship's station | "Standing by until a hail; you will be sampled then." | "Standing by until a hail (any hail: made from this ship, or heard on her deck); you will be sampled then." |
| the same, the director | the same as above | "Standing by until a hail (any hail, by any ship to any other); you will be sampled then." |
| `stand_by("hailed")`, at a ship's station | "Standing by until hailed; ..." | "Standing by until hailed (a hail to this ship); ..." |
| `stand_by("we are hailed")` and every natural wording of section 1.2 | refused | read as "hailed" or "a hail", and answered as above |
| a hail bounded or denied ("a hail within 10 minutes", "no hail") | refused | refused, as before |
| the director, at a hail to a ship nobody holds | nothing | a word: "At 10:02 the captain hails the Nancy (a merchant brig, deep laden), whose captain nobody holds: 'what ship is that?'. Her book answered for him: 'The Nancy of Guernsey, ...'. He is yours to speak for if you will, while she is within hail, with world_order('say as the captain of the Nancy: <his words>'); an answer costs none of the day's acts, and none is owed." |
| the reason of that sample | none | "a hail to the Nancy, whose captain nobody holds" |
| a further hail of that talk within ten minutes | nothing | the same words, under `heard` in the next sample |
| a director that stands by for hails, at one that is not its own to answer | nothing | "At 10:02 the captain (Mr Bradley), of the Anna, hails the Bess (a cutter): 'what ship is that?'.", for "a hail" |
| `say as the captain of the Nancy: ...` | "The game has no way to do this as said: nobody answering to 'the captain of the Nancy' ..." | "Done: the captain of the Nancy hailed the Amazon: '...' ... (an answer, counted against nothing; ...)" |
| the same, where a model or the player holds him | the same as above | "Refused, by the rule of reach: the captain of the Nancy is held by a model: his words are his holder's own, and nobody speaks as a held station. ..." |
| the same, beyond four cables | the same as above | "... she is 50.2 cables from the Amazon, beyond hail; within four cables her captain's words are heard ..." |
| the deck that hailed her | nothing | "A merchant brig, within hail, hails us: 'From Guernsey, sir.'." (urgent, as every hail) |
| a hail to a ship let go or paused | "... She has not yet answered.", for good | her book's answer, at once |
| the grammar's page, `say as` | "words in the mouth of a person nobody holds, heard where he is" | the same, and "; as 'the captain of the <ship>' nobody holds, by the trumpet, heard aboard the ship that hailed her, within hail" |

The guide (`Harness.md`, the director's list and §21d) and the primer (chapters 11, 20 and 23) say the
same. No list of events in a brief or a tool's description has grown. No word of the consent
conversation is touched.

### 2.3 What else it changes

- **A standing order's `at a hail` and `at a sail spoken` now hear the ship's own hails too;** `at
  hailed` hears only one made to her. The two read one event, as they must. It cannot run away: a
  standing order hails no sail, and is refused as it is given (a test holds it).
- **"a sail spoken" can come.** It waited for a kind of line that nothing writes; it is now any hail.
- **The director's own words do not end the stand-by it takes with them.** Found by the replay's
  scene: `say as the captain of ...` and `stand_by` in one reply woke the director at once by its own
  words, an urgent line where they are heard. The harness leaves a director's own lines out at each
  tick (package 68), and now also as a stand-by is taken.
- **The hail of doubt reads the same rule of who holds her.** It read the same marks before; the one
  case that differs is the player's ship, with no rules captain, while the player follows another:
  she is the player's now for both.
- **A hail of doubt to a ship nobody holds is told as any other** (a scene at 9 minutes holds it).
- **Left out, and said:** a far captain's hail of doubt to a ship a station holds is not told to a
  director standing by for hails. It is on that ship's own log and calls her captain, as before. I
  could make no scene in which it happens (three tries, the longest of 150 minutes), and I leave no
  line that no test can hold.
- **New state in a save:** one field at the director's station, `hails_told` (when a talk last woke
  it), empty in an older checkpoint. Who hailed whom is read from the ships' own logs.

### 2.4 `freesail/agents/harness.py`: five places, against the two I had said

The import (line 216); `_matched_in` (1808), a station's own hail left out; `_in_flight` (1858 to
1860), the director's own lines left out; `_one_stand_by` (4433, 4434), the wording read; the end of
`stand_by` (4582, 4583), what is armed. And one field in `freesail/agents/agent.py`. No other of the
unmerged files is touched.

### 2.5 The count begun in entry 1

18 files that hail, with their slow tests, under the recorder at 3efe69b2: 494 of some 550 tests
when I stopped it at its fifty minutes. In them:

| What was counted | Tests | For |
|---|---|---|
| a hail to a ship held only by a station let go or paused | 0 | the first hash |
| a stand-by in a hail's words | 5, all "hailed" at a ship's own station, whose meaning stands | the first hash |
| a hail to a ship nobody holds | 28 (it is told only where a director is seated, which I did not record) | the first hash |
| a cruiser's or King's ship's own first hail of the player | 14 | the second hash, part 5 |
| a hail in no doubt to a ship somebody holds, not answered at once | 4 | the second hash, part 7 |
| the same, her captain asleep, below or away | 0 | the second hash, part 6 |

It left out `test_known_truths.py`, where most pinned days are. The cloud's whole suite on the hash
itself answers for those, and a wider count was dropped for it.

## 3. The first hash as it now stands (25 December 2026, 01:21 UTC): 4dd33e5d, NOT YET NAMED; the cloud's queue is long

It is entry 2's build with the ships session's point on the standing orders, one more pair of wordings
("the officer of the watch hails a ship"; "hailing distance" is within hail), a test of the reading
that a talk is of two ships, and the trunk at nudge 523. The four readings of 2.1 stand as passed.

**A standing order fires at a hail heard, and not at the ship's own.** `at a hail` and `at a sail
spoken` leave out every hail made from the ship, whoever gave it: one condition in
`freesail/standing/runtime.py`, where the book reads her log, which is hers alone. This takes the
place of the first point of 2.3. `at hailed` is as it was, and `at a hail` is as it was but for one
thing: it also hears two other ships hail one another across the water, where her lookout has both in
sight. Nothing that fired before has stopped. Harness.md and chapter 11 of the primer say so.

**The sixteen hails, counted by the ships session** (S1 to S4 are ships with a seated captain, all
hailing the one ship nobody holds): S1 05:45:30; S2 05:50:22; S3 05:55:17, 06:05:38, 06:05:42; S2
06:34:19, 06:34:28, 06:36:36, 06:36:40; S3 06:45:07 twice, 06:45:20, 06:45:25; S4 06:49:27; S3
06:50:03; S4 07:09:23. By the rule, 8 of the 16 wake a director at 5 minutes, 8 at 10, 7 at 15, 6 at
20 and 6 at 30. I worked the 8 at ten minutes again by hand from those times and it is right. Ten
stands.

**The planted faults: 27, each caught.** Each is one rule taken out in a copy of the tree, with
`tests/test_hails.py` run on it. The first 24 were run on 62cf57cd, whose rules are these; the last
three on this build.

| The rule taken out | Tests that fail | One of them |
|---|---|---|
| who holds her: the stations list again | 2 | `test_a_ship_whose_station_is_let_go_or_paused_answers_a_hail` |
| a station's own hail not left out | 1 | `test_an_officers_own_hail_does_not_end_his_own_stand_by` |
| the ten minutes run on from every hail | 1 | `test_three_hails_of_one_talk_wake_the_director_once_and_none_is_lost` |
| a reply to its own words does not wake | 1 | `test_a_hail_that_answers_the_directors_own_words_wakes_it` |
| the hail of doubt not told | 1 | `test_a_hail_of_doubt_to_a_ship_nobody_holds_is_told_as_any_other` |
| the rule of reach not asked | 1 | `test_nobody_speaks_as_a_captain_somebody_holds_nor_beyond_hail` |
| the director not told of an order | 9 | `test_a_hail_to_a_ship_nobody_holds_is_a_word_whatever_the_director_stands_by_for` |
| what is armed not said | 1 | `test_the_stand_by_says_what_it_listens_for` |
| the time not said | 3 | `test_a_hail_to_a_ship_nobody_holds_is_a_word_whatever_the_director_stands_by_for` |
| the player's own ship not excepted | 1 | `test_every_hail_from_the_players_own_ship_wakes` |
| the exchange out of sight not told | 1 | `test_two_rules_captains_out_of_sight_wake_a_director_that_stands_by_for_hails` |
| an answer costs an act | 2 | `test_a_hail_that_answers_the_directors_own_words_wakes_it` |
| a hail is hail.heard alone | 12 | `test_a_director_standing_by_for_a_hail_is_woken_whoever_hails_and_whatever_ship` |
| every further hail wakes | 2 | `test_three_hails_of_one_talk_wake_the_director_once_and_none_is_lost` |
| a stand-by for hails not excepted | 1 | `test_a_second_hail_wakes_a_director_that_stands_by_for_hails_or_has_a_word_waiting` |
| a held ship put to the director too | 3 | `test_a_hail_to_a_ship_somebody_holds_wakes_only_a_director_that_stands_by_for_one` |
| its own words wake it (in flight) | 1 | `test_the_hail_the_word_and_the_answer_are_the_same_by_every_road_of_a_load` |
| heard at any distance | 1 | `test_nobody_speaks_as_a_captain_somebody_holds_nor_beyond_hail` |
| the natural wordings not read | 20 | `test_a_natural_wording_for_a_hail_is_taken` |
| a quieted hail is lost | 1 | `test_three_hails_of_one_talk_wake_the_director_once_and_none_is_lost` |
| a word that waits not joined | 1 | `test_a_second_hail_wakes_a_director_that_stands_by_for_hails_or_has_a_word_waiting` |
| a hail to a held ship told to no stand-by | 1 | `test_a_hail_from_another_ship_to_one_somebody_holds_wakes_only_a_stand_by_for_hails` |
| say as her captain not read | 7 | `test_a_hail_that_answers_the_directors_own_words_wakes_it` |
| answered to the player and not to who hailed | 1 | `test_a_hail_that_answers_the_directors_own_words_wakes_it` |
| a standing order fires at the ship's own hail | 2 | `test_a_standing_order_fires_at_a_hail_heard_and_not_at_the_ships_own` |
| an officer of the watch who hails is refused | 1 | `test_a_natural_wording_for_a_hail_is_taken` |
| the ten minutes are of the ship hailed alone | 1 | `test_another_captains_hail_to_the_same_ship_is_another_talk` |

**The runs.**

- Here, on this build: `tests/test_hails.py` whole, 90 passed. The nearest files with their slow tests are going
  now.
- **The cloud's whole suite waits for a runner,** behind some sixteen runs, the lead's among them, the
  oldest of which had waited forty minutes when I looked. I have one run in the queue and have
  cancelled those before it.
- **So, for the owner's machine, if you will: the whole suite with its slow tests on the hash above.**
  If less must do, these are the files that sail or replay days with ships about, and that I do not
  run here:
  `test_known_truths`, `test_captain_trials`, `test_crews`, `test_squadrons`, `test_between_hulls`, `test_far_action`, `test_far_last_list`, `test_brains`, `test_captains`, `test_prizes`, `test_captive`, `test_observer`, `test_regatta`, `test_wardroom_doors`, `test_checkpoint`, `test_replay`, `test_weigh_signals_checkpoint`, `test_ship_changed`, `test_consort_leaving_saved`, `test_flags`, `test_ships_in_sight`, `test_trials_144`, `test_health`, `test_primer`.

## 4. The second hash (25 December 2026, 04:23 UTC): dca8445f on `claude/pkg-90-hails-2`, above the first; NOT NAMED

The first hash is as it was, 4dd33e5d, and waits for a whole suite. The second is parts 5 to 7 of
the design: fault 320, and a King's ship's own first hail. **No new figure is written into any
test.** The count of what moves is 4.4, for the lead before anything else.

### 4.1 What is served, old beside new

| Where | Old | New |
|---|---|---|
| **a ship whose captain a MODEL holds, as she comes within hail of the player** | "A cutter is within hail, ... British colours, the red ensign. She hails: 'What ship is that?'." | "A cutter is within hail, ... British colours, the red ensign.", **and nothing said till her captain says it** |
| the player's log, a King's ship or cruiser under her rules captain comes within hail | the sail's line, with "She hails: 'What ship is that?'." in it | the same, and after it, urgent: "The cutter, within hail, hails us: 'What ship is that?'." |
| the log of a ship whose captain a model or the player holds, none of those they hold awake on her deck | nothing after the hail | "Mr Pearce answers the hail: 'His Majesty's ship Amazon. And what ship is that?'." |
| the same, a merchantman | nothing | "... answers the hail: 'The Nancy of Guernsey.'": neither voyage nor cargo |
| the same, a model at the officer's station too, and asleep | nothing | "The deck answers the hail: '...'.", and "The captain is sent for: ..." |
| the player's ship under her own rules captain, at a King's ship's first hail | nothing | "Answered the cutter's hail: '...'.": her book, as for any other hail |
| the hailer's log, five minutes after a hail that nobody has answered | nothing | "A frigate makes no answer to our hail." (`hail.unanswered`, notable) |
| the reason a stand-by for "a hail answered", "a hail" or "hailed" then ends | it did not end | "no answer to a hail" |

**The first row is a mend of its own,** found on the way and passed by the ships session. Her rules
captain's first hail was made though a model held his station: the model had not given it, and her
own log had no line of it.

`Harness.md` §21d and chapter 23 of the primer say all of this. `data/captains/hail.yaml` has a new
table, `deck`: the officer's words for her, by her role.

### 4.2 Who has her deck

Her captain, or an officer of the watch whose station is held, **awake and on her deck**. Below,
asleep in his berth, asleep where he dropped on his own quarterdeck, ashore, or aboard another ship,
he has it not. A scene plays each of these but the last, which goes by the same line of code as
ashore. **The captain ashore:** the frigate at her anchor in Carrick Road and the player landed at
Falmouth, a cutter hails; Mr Pearce answers with her name, nobody is sent for, and the player's play
log shows neither line.

Under colours not her own nobody answers but her captain; he is called, and the hailer is told after
the five minutes that no answer came.

### 4.3 What else it changes

- **The five minutes are read from the hailer's own log, once a minute.** Nothing new is kept in a
  save. One line for one ship in five minutes, however often she is hailed. A hail of doubt has a
  verdict of its own for silence, and is left out.
- **A standing order's `at a hail answered` does not fire** when no answer came.
- **A player asleep is called by the officer, and does not wake to an urgent line on this branch.**
  That is the ships session's mend (f5bfab79), and this one leans on it and does not make it again.
- **`freesail/agents/harness.py`: one more place,** two lines in `_matched_in`, above the first
  hash's. `freesail/world/ships.py` has the minute and the first hail.

### 4.4 What moves among the pinned days

**None, so far as it is run: 0 pinned days of the 1,398 tests that passed.** The last sets are running
as this is pushed, and their figures are the next entry.

| Run on the second hash, slow tests with them | Passed | Failed | What failed |
|---|---|---|---|
| the 15 files likeliest to move (entry 2's count: a first hail in 14 tests, a held ship left to answer in 4) | 488 | 0 | |
| `test_known_truths.py`, whole, in three parts | 910, and 8 expected failures | 6 | six pace tests, by the machine: 4.6 |
| `test_captain_trials.py` and sixteen more that sail or replay days | running | | |

I had said "some" in 1.5, by reading, since it writes new lines. That was wrong, for these files. The
14 tests that meet a first hail pass with its line in the log. Why the known truths do not move I
have not looked into test by test; I take it that no pinned day among them has a King's ship come
within hail of the player.

**It answers for the first hash too.** The second stands above the first and holds all of it, so no
pinned day of these has moved by 4dd33e5d either. The first's own whole suite is still to be read
before it is named.

### 4.5 The planted faults: 16, each caught

Two slipped through at first. One was a plant of mine that changed nothing, and showed a condition
said twice, which is now said once. The other showed that every sleeper in my scenes was also below;
the captain asleep on his own quarterdeck is the scene that was wanting.

| The rule taken out | Tests that fail |
|---|---|
| the deck does not answer for him | 6 |
| a captain below is taken for on deck | 2 |
| the officer gives a lie for her | 1 |
| told though she answered | 4 |
| the first hail is no line of our log | 3 |
| the deck does not answer the first hail | 1 |
| the officer answers though somebody is awake on deck | 7 |
| a sleeper is taken for awake | 1 |
| nobody sent for where the officer is held and asleep | 1 |
| told again at every hail | 1 |
| a held ship hails in the game's words | 1 |
| the officer answers for a held officer awake on deck | 2 |
| more than her name is told | 2 |
| the hailer is told nothing | 5 |
| the stand-by for an answer not ended | 2 |
| our book does not answer the first hail | 1 |

### 4.6 The runs

`tests/test_hails.py` whole, on this hash: 106 passed. `ruff check .` and `ruff format --check .`: clean.
The known truths were run on 6978512b (the first part) and on dca8445f (the other two).

**The pace.** Three pace tests fell under their floors beside three other workers, and alone this
machine sits at the floors: before my changes and after them, one of the three failed in one round
of two. Timed five times each in turn, the second hash was the lower by 6 to 9 in the hundred in the
mean, inside a scatter of a quarter. So the work was counted and not timed (the function calls made
for the same ticks, by the profiler):

| Scene | The trunk (nudge 523) | Before my changes (3efe69b2) | The second hash (dca8445f) | In the hails' code |
|---|---|---|---|---|
| the day under systems | 53,731,132 | 53,742,263 | 53,698,266 | none |
| a seventy-four crewed | 530,524,208 | 530,520,295 | 530,541,846 | 66 calls, 0.004 in the hundred of the time |

The three are the same within one part in a thousand, and the second within one in twenty thousand.
**Nothing is slower.** The pace tests want a machine to themselves, and one faster than this.

**Not run here on the second hash yet:** the rest of the 24 nearest files of entry 3 (the officer, the
agents, the director, knowledge and their like), which come after the days; the primer's own tests; and
no whole suite.

## 5. A FAULT IN THE NAMED HASH, mine (25 December 2026, 04:35 UTC): 4dd33e5d is to be replaced by 7e6f927f

Found by asking the ships session's question about visitors of my own code.

**What is wrong in 4dd33e5d.** When the captain of another ship, held by a model, is aboard a third as
a visitor, his station goes with him, and the mark that says "a model holds her captain" stays on his
own ship. The hail of doubt has read that mark since package 136; I made every hail read it, and did
not ask what it says of a captain who is away. So, by 4dd33e5d:

- **his ship answers no hail at all while he is visiting.** On the trunk her book answers. In the
  squadron's game five captains were visiting at once;
- **the director is told that "nobody holds" him,** and `say as the captain of ...` lets it speak for
  a man whom a model holds. On the trunk that order was refused, by not being read.

**The mend, 7e6f927f:** a ship is not held while her captain is aboard another, so her book answers, as on
the trunk; and he is his holder's wherever he is, so the director is not told otherwise and is
refused by the rule of reach. Two places: `hail.gone_visiting`, read by `hail.model_holds_her`; and
`world.orders.captain_not_the_directors`. No word served is new.

**Shown by a scene played on both:** the Nancy's captain sent aboard the frigate in his own boat, and
the player hails the Nancy. It fails on 4dd33e5d ("his ship is silent") and passes on 7e6f927f.
Each of the two places taken out, it fails. `tests/test_hails.py` whole: 91 passed.

**What of the runs on 4dd33e5d?** They stand for all but these two places. The files that read who
holds a captain are being run again on 7e6f927f now (the hail of doubt, visitors between hulls, the
signals, the far hails), and their figures follow.

**To the readers of the first hash:** the difference is one commit, and it is the whole of it.

**The question that was asked.** A visitor awake on her deck, or asleep aboard her, is not taken for
one of hers in the second hash: his station there is a visitor's and not an officer's, and the captain
that is asked after is her own. Played: a visiting captain awake on the frigate's quarterdeck and the
player asleep below; a cutter hails, and Mr Pearce answers. It goes into the second hash as a scene.

## 6. The figures (25 December 2026, 04:50 UTC); the second hash's new tip, a2105677

**On 7e6f927f, the first hash as it is named now,** with the slow tests:

| What was run | Passed | Failed |
|---|---|---|
| `tests/test_hails.py`, whole | 91 | 0 |
| `test_friend_and_foe_136.py` (the hail of doubt), `test_between_hulls.py` (visitors), `test_aboard_another.py`, `test_signals.py`, `test_far_hail.py` | 132 | 0 |

**On 4dd33e5d, which it replaces and from which it differs by one commit:** the cloud's push check is
green (run 51700973418). The cloud's whole suite on it is running (51700971656), and I leave it to
finish: a new one on this branch would cancel it.

**The second hash is a2105677** on `claude/pkg-90-hails-2`, with 7e6f927f joined in. `tests/test_hails.py`
whole: 109 passed. Two things came of the join:

- **For a captain a model holds who is visiting, his own ship's officer answers with her name and no
  more,** as the lead ruled for a captain out of the ship (4.2). In the first hash her book answers.
- **A visitor aboard her has not her deck:** two scenes, a visiting captain awake on the frigate's
  quarterdeck and one asleep aboard her, the player asleep below; a cutter hails, and Mr Pearce answers.

It is not named: it leans on the sleep's mend.

**Where it meets the outside door:** my lines in `freesail/standing/runtime.py` are in the FIRST hash
(949342ef: a standing order's `at a hail` leaves out the ship's own), and not in the second.

**Carried fault 353** is mended on `claude/pkg-90-where-am-i`, from the trunk, with its own report
there. Its runs are going.

## 7. The two musts and the three shoulds (25 December 2026, 05:53 UTC): all five taken; the first hash is now abc79256, NOT YET NAMED, its runs going

**abc79256 on `claude/pkg-90-hails` is to be the first hash, in the place of 7e6f927f. A reader may begin on
it.** I name it when the runs of 7.5 are read. Above 7e6f927f it is four commits: eb9d7c9f (the two
musts), 172902d9 (two more scenes, tests only), 2e01d186 (the three shoulds) and abc79256 (one scene and
one sentence of the guide: no line of the game). Both musts were played here on 7e6f927f before anything was changed, and
came as the local reader said.

### 7.1 The first: a hail made before the director sat

**The rule built to** is the lead's: who holds a station is asked as of the moment of the act, in play
and in a replay alike, and a seat that a replay has made and not yet started holds nothing.

**Which mend, and why not the least one.** The reader's line in `director.seated` cures the hail and the
`ask`. I put the rule one step lower, in `harness.holder_of`, which `seated` asks, for two reasons. The
player's own seat: where the player sat as director in play and a model after, `seated` would answer
"nobody" for the player's time, since `holder_of` had already found the model's harness. And the same hole was
open for every other station. **Played on the trunk, seven seats made later, with orders to the
stations before them: four of the seven part** (the officer, the master, the captain and the
director), and none here:

| Asked before he sat | In play | In the trunk's replay |
|---|---|---|
| `ask the officer of the watch ...` | refused: nobody is stationed there | asked of him |
| `you have the deck`, `you may tack ship` | refused | given him |
| `stand down the master` | refused | "Standing down the master." |
| `ask the cook ...` (a person nobody holds) | refused, no director | asked, and the director told |
| Mr Pearce sent aboard the Nancy, and seated after | he takes his own station | his harness goes with him, and he takes a visitor's station in the Nancy |

So the mend is in five places, each a condition: `harness.holder_of`; `movement.harness_of`, in the joined
tip's own words, so that git takes them once; `orders.stations._held` (`ask`, the deck, the grants, the
stand-down); and the two places in `director.py` that read the director's harness without `seated`, for
the notice of a new brief and of a reveal.

**The captain seated after the hail,** the ships session's question: **right already on 7e6f927f** by
all three roads. `hail.model_holds_her` reads the mark on her captain, and a replay writes that mark as the
station starts (`_sync_captain`, in `Harness.start`), at its tick and not at the load. It loads right on the trunk
too (played).

### 7.2 Every caller, by reading: should a seat not yet started count there?

| Who asks | For what | Should it count? |
|---|---|---|
| `director.seated`, from `hail_passed`, `hail_between` | whom a hail is told | no: in play nobody was told |
| the same, from `orders.signals` | whether to say who hailed | no |
| the same, from `ask_unheld` by `orders.stations` (two places) | whether a person nobody holds is asked at all | no: the order was refused |
| the same, from `player_word` | "your word is with the director", or that none is seated | no: the answer said so in play |
| the same, from `_tell_director`, and the harbour's own | the word itself | no |
| `holder_of`, from `Harness._tick_asked` | whether the asked station is held yet | no |
| the same, from `put_question`, the seat's, `ask_unheld`, `deliver_answer` | the asker, to whom the answer goes | no: he spoke, so he is started |
| the same, from `orders.stations` (two places) | who speaks: the model, or the player at that seat | no: the player's seat was taken for the later model's |
| the same, from `flags`, the rules captain and the reckoning of whose deck it is | whether an officer keeps the watch | no |
| the same, from `reports` (three places) | the command devolved, and given back | no: nobody held it in play |
| `_held`, from `ask`, the deck, the grants, `stand down`, `resume` | the station the order is for | no. **A stand-down or a hand-over given after he sat finds him:** a replay starts him at his place among the orders, before the next |
| `harness_of`, from the moves | whether his seat goes with him | no: he had none |
| `_stations_held`, `held_officers`, `captain_held_by`, the reach | who hears, who is held | no, and they already passed it over |

**I found none that should count a seat not yet started,** and so no wake that a replay may lose: at a
load the game's own acts are given again, and each seat is started before the first act that found it
in play. The callers that read the list of seats for themselves and that I did not touch are the
doors', which seat and unseat (`remote`, `repl`, `seat`, `seats`), and readings of a station already
speaking (`tools`, `readings`, `reckoning`, `books`). I read them and did not play them all.

### 7.3 The second: the captain in the boat home

The reader's least mend, taken, and carried one step on: **he is known by his seat in every case, and
never by where he stands** (`hail.gone_visiting`: aboard no deck of his own, and his station a visitor's).
For there is one place more: his own ship's boat, manned, is a hull of her own, and he a visitor in her.

| Where he is | His station | The player hails his ship | On the trunk before the hails |
|---|---|---|---|
| on his own deck | his own | left to him | the same |
| in the boat out | his own | left to him: she is silent | the same, and held by the test so that nobody "mends" it by accident |
| aboard us | a visitor's | her book answers | the same |
| in the boat home | a visitor's | her book answers (7e6f927f: silent) | the same |
| in his own manned boat | a visitor's | her book answers | the same |

At every stage the director is told nothing of "nobody holds", and `say as the captain of the Nancy` is
refused by the rule of reach.

### 7.4 The play's reader's three shoulds

**First: the hails of one turn are in the order they were made.** A further hail of a talk is only
heard, and the next that wakes the director was put before it. Now the older come first, each with its
time, and the one that ended the stand-by is last and marked, so that two in one minute are not confused.

**Second: `at a hail` in a standing order is a hail to the ship,** as `at hailed` is. It fired also at
two other ships' words, heard by the lookout. Her own was left out already (949342ef).

**Third: a captain the game holds speaks from where he stands.** Out of his ship he was offered as if
aboard her, and his words came by the trumpet of the ship he had left.

**What is served, old beside new:**

| Where | Old (7e6f927f) | New (abc79256) |
|---|---|---|
| The director's turn, several hails of one talk | the waking hail, then the older ones | the older ones, then the waking one, marked |
| Any hail that ends the director's stand-by, alone in its turn or not | no mark | it ends " (This hail woke you.)": another may join it before it is read, so it is marked at once |
| The director's word on a hail to a ship whose captain is aboard another | "He is yours to speak for if you will, while she is within hail, with world_order('say as the captain of the Nancy: <his words>'); an answer costs none of the day's acts, and none is owed." | "He is not aboard her: Mr Bradley is aboard the Amazon, on the quarterdeck. You may speak for him there, with world_order('say as the captain of the Nancy: <his words>'), heard where he stands and not by her trumpet: one of the day's acts." |
| The same, he in a boat | as above | "He is not aboard her: Mr Bradley is in the boat, and nobody speaks for him by her trumpet till he is on her deck." |
| `say as the captain of the Nancy: ...`, he aboard us | "Done: the captain of the Nancy hailed the Amazon ..." | "Done: Mr Bradley spoke on the quarterdeck ...", and on our log "Mr Bradley, the master, on the quarterdeck: Good day to you." |
| The same, he in a boat | as above | refused: nobody can hear Mr Bradley, he is in the boat |
| A standing order `at a hail`, two others speaking in sight | fires | does not fire |
| Page 11 of the primer, on `hailed`, `a hail`, `a sail spoken` | "`hailed` is a hail to your ship, `a hail` (or `a sail spoken`) any hail heard on your deck, one between two other ships among them; your own fires nothing" | "`hailed`, `a hail` and `a sail spoken` are each a hail to your ship; your own hail fires nothing, and a hail between two other ships is not heard by her" |

`docs/agents/Harness.md` §21d says the same three things in its own place. A stand-by "until a hail" is as
it was: any hail wakes it, one between two others among them.

**Three things to know of the third.** Speaking for him aboard another ship is one of the day's acts,
where an answer by the trumpet is free: he answers no hail there. His ship answers a hail by her book
wherever he is. And the player's `send the boat to the Nancy with Mr Bradley` takes him home (played).

**Older than this work, and left alone:** `say as Mr Bradley: ...`, by his name and not by his ship, is
refused of another ship's captain whom the game holds as "held by the player at the prompt". It is
the wrong reason. It is not given to me, and I have not touched it.

### 7.5 The tests, and what was run

`tests/test_seated_later.py`, new, twelve: a hail and an `ask` before the director sat; another captain's
hail before it; **a hail with the director already seated, unchanged**; the seven seats, each made after
twenty orders that name a station, a player's word, a brief and a reveal; and Mr Pearce sent aboard. Each is
loaded by its checkpoint, by the transcripts and by the acts: the logs of every hull and the director's
own the same, the turns each station was sent the same, and the loader with nothing to say but that it
replayed. In `tests/test_hails.py`: the five stages of the boats, the captain in his own boat, three hails
in one turn, a standing order with two others speaking in sight, and a captain the game holds from his
own deck to ours and home again.

**Planted faults,** each taken out alone and the scenes run: seven for the musts and six for the shoulds,
all thirteen caught.

| What was taken out | Scenes that fail |
|---|---|
| `holder_of` passes over a seat not started | 4 |
| `harness_of` does | 1 |
| `_held` does | 3 |
| the notice of a brief does | 5 |
| the notice of a reveal does | 1 |
| a man in a boat may be gone visiting | 1 |
| he is known by his seat, not by where he stands | 1 |
| the older hails before the newest | 1 |
| the mark on the one that woke it | 1 |
| `at a hail` leaves out two others' words | 1 |
| he is not offered as if aboard her | 1 |
| he speaks where he stands | 1 |
| his words from another deck are no answer to the hail | 1 |

**A slip of mine, found by the run and mended:** I pushed 2e01d186 with its own new scenes run and not the
whole file. An older scene reads the last words of a hail that wakes the director, and the mark comes
after them, so that scene failed. abc79256 has it read the mark.

**Going now,** on the game's code of 2e01d186, which abc79256 does not change, all with the slow tests:
`test_hails.py` and `test_seated_later.py` whole; the standing orders, the director, its limits, the world
orders, the signals, the primer and the readings; and the eighteen other files that ask who holds a
station. The figures follow in entry 8. The cloud's push check on abc79256 waits in the queue.

### 7.6 Where the first hash meets the others' branches (2e01d186 joined with each by git, not pushed; no test run on a join)

| Branch, and its tip | Conflicts |
|---|---|
| the trunk, 40a59275 | none |
| the joined tip, `claude/pkg-135-join`, 7f56cdb0 | none |
| the outside door, bc86b6ab | none. Both change `standing/runtime.py`, by reading in two different places: mine where an event is matched to a rule, theirs where the rule's order is given |
| package 138, 212e6a81 | one, in `tests/conftest.py`: two lists of slow tests put in at the same place. Keep both |

### 7.7 The second hash is brought up: a900f253 on `claude/pkg-90-hails-2`, not named

`test_hails.py` and `test_seated_later.py` whole on the join with 2e01d186: 124 passed and 2 failed. One was
the scene of the slip above. The other was the scene of the boats, and there **the two hashes differ on
purpose:**

| The captain a model holds, in the boat OUT, and his ship hailed | |
|---|---|
| On the trunk, and in the first hash | silence: the answer is left to him |
| In the second hash | her officer answers with her name and no more: "The Nancy of Guernsey." |

That is the lead's third answer (nudge 516: "asleep, below or out of the ship: YES, her name only"). The
scene says so there, and both pass on a900f253, run by themselves. It still waits for the sleep's mend.

### 7.8 Carried fault 353

Finished, with its report, at 12e5da94 on `claude/pkg-90-where-am-i` (the code is 1c6ebf49; above it the report
alone). It joins the trunk without a conflict. It comes after the first hash.

## 8. The lead's question of nudge 563: does either hash lean on a consort NOT having the flagship's name? (25 December 2026, 06:02 UTC)

**No, neither does; and yes, she still asks.** A consort hails her own flagship "What ship is that?" as she
comes within hail, name or no name. That is so on the trunk, and I have not changed it.

**Played** on the trunk (44aa6666), the first hash and the second: the frigate commanding a brig-sloop, once
as her deck is today and once with her deck given the name. The name changes these words and nothing else:

| On the consort's deck, hailed by the flagship | As today | With the name |
|---|---|---|
| a model there is told | "A frigate, within hail, hails us: 'what ship is that?'." | "The Amazon, within hail, hails us: ..." |
| her own log | "Answered a frigate's hail: ..." | "Answered the Amazon's hail: ..." |

- **The deck that answers** (second hash) asks who is awake on her deck and what colours she shows. It
  reads no name of the hailer's.
- **The first hail** is made by distance alone: within four cables, once, and again after she has been
  eight off. The words are her book's.
- **The hail of doubt** is never made to a ship of one's own company, by the orders she is under and not by
  her name (`signalling.one_company`).
- **What a director is told** has every ship's true name already.
- **Her answer** ends "And what ship is that?", to her own flagship too, with the name or without.
- By search, no scene of mine fixes "a frigate" as the words on another ship's deck.

**A fault in my SECOND hash, found by the question (not named, so nobody has it).** On the trunk that
first hail is a few words in the line that says a sail is within hail. The second hash makes it a hail as
any other, and so, played, with the player asleep below and his own consort coming within hail:

| | The trunk | The second hash, a900f253 |
|---|---|---|
| The flagship's log | "... She hails: 'What ship is that?'." | the same, and an urgent "... within hail, hails us", and Mr Pearce's answer with her name |
| Her captain, asleep below | left to sleep | "Mr Pearce sends for the captain: a brig-sloop of war, within hail, hails us: 'What ship is that?'." |

So a commodore would be sent for in his sleep by his own ships.

**The mend I propose, not built: a ship makes no first hail to one of her own company.** One condition where
the first hail is made (`ships.py`), by `signalling.one_company`, which goes by orders and squadron. It
does not wait for the other builder's work, nor meet it. It takes "She hails: 'What ship is that?'" out of
the line on the trunk's own logs of a squadron or a convoy, so it may move pinned words or days: I
would count them and tell you before a figure is written. **It is the lead's to rule whether it is mine,
and I would put it in the second hash.** Her asking back "And what ship is that?" when her flagship hails
her is the same oddness, and could go with it or be left.

The figures of the first hash's runs follow in entry 9.

## 9. A FAULT IN abc79256, mine (25 December 2026, 06:31 UTC): it is NOT to be named; 75c7daae takes its place, its runs going

**To whoever reads abc79256: stop, and take 75c7daae.** The difference is one commit in three files.

**What is wrong.** Building the first must, I passed over every station "not yet started". That is wider
than the lead's rule, which is of a seat **a replay has restored** and not yet started. A station that
has been made in play and has not yet had its first sample is refused its deck by abc79256: "There is no
officer of the watch at the station". The trunk gives it. **No door of the game parts the two moments:**
each makes a station and seats it in one call (read, all of them), so no player would have met it.
`tests/test_officer.py` does part them, and three of its tests failed in turn as I ran it.

**Why it was not caught sooner.** The two musts were pushed with their own scenes run, and the files that
ask who holds a station still running. The run found it, before the naming; I had told readers they
might begin, and that was too soon.

**The mend, 75c7daae.** A replay's seat holds nothing until the point where play **made** it, and holds from
there. One property, `Harness.awaited`, read by `holder_of`, `orders.stations._held` and the two places in
`director.py`. `movement.harness_of` keeps the joined tip's words. So that a replay may know the moment, the
count of inputs at a station's making goes into the save, **only where it is not the count at its
seating**: no save a door has made is changed, and an older save reads as before.

**Run so far on it:** the tests of `test_officer.py` that failed, and one more that replays: 4 passed. Going
now: that file whole with 22 others, every one that asks who holds a station; and the cloud's whole suite.

**Read already, on the game's code of 2e01d186:** `test_hails`, `test_seated_later`, `test_conftest_lists`,
`test_standing`, `test_director`, `test_director_limits`, `test_world_orders`, `test_signals`, `test_primer` and
`test_readings`, with the slow tests: 1,695 passed, and one failed, the scene that abc79256 corrected
(7.5). The cloud's whole suite on 4dd33e5d (51700971656): all six slow shards and the lint green.

I name the first hash in entry 10, when these are read, and not before.

### 9.1 The sleep under the second hash (06:47 UTC): played with 87dfbf87 itself, in a join kept here and not pushed

**Who answers for a player asleep, whom the hail itself wakes?** The sleep's line wakes him as the urgent
line is written, inside the same second.

| How the hail comes | The second hash as it was, a900f253 | Now, **72a76348** |
|---|---|---|
| another ship's captain gives the order to hail | **nobody:** he is awake and on deck by the time my deck asks, so it is left to him | Mr Pearce, with her name, in that second |
| a ship's own first hail, as she comes within hail | Mr Pearce | the same |
| her next hail, he now on deck | left to him | the same |

So it was half wrong, and it is mended: **who has the deck is asked as the hail comes, before its line is
written.** The officer had the deck when she hailed, and he answers. The player is told "You wake, on the
quarterdeck." as she hails, and then reads the answer. One scene holds it by both roads, with a stand-in for the
sleep's line; the mend taken out, it fails. On 72a76348, without the sleep: `test_hails`,
`test_seated_later` and `test_conftest_lists` whole, 131 passed.

- **His own consort within hail:** with the sleep in, he is woken and carried up, as you say. The new hash
  below ends it.
- **Truth 7-897, as the sleep's line has it:** passes in the join.
- **The join's own run** (`test_hails`, `test_seated_later`, `test_stays_below`, `test_friend_and_foe_136` and
  the truths that name a hail): 226 passed, 3 failed. **The three are scenes of mine that expect the captain
  to be sent for,** asleep below, asleep on deck, and asleep under French colours. He is not sent for now,
  being awake and there. They fail at that line alone, and change when the sleep is passed and joined.

**The ship that makes no first hail to her own company** is built as a hash of its own, from the trunk, on
`claude/pkg-90-own-company`, f66ae91f. Its report is there, with what moves under a heading of its own.

## 10. THE FIRST HASH IS NAMED: 9760484f (25 December 2026, 07:36 UTC), in the place of 7e6f927f

**9760484f on `claude/pkg-90-hails` mends carried fault 346.** It replaces every hash named or offered before
it: 4dd33e5d, 7e6f927f, 2e01d186, abc79256 and 75c7daae. Above 75c7daae it is one commit of code, the local
reader's two shoulds.

### 10.1 The two shoulds

**S1, a "no" read as its opposite.** It was wider than the reader's three wordings: a sail that leaves
hailing distance, a hail refused, ignored or failed, the hails at an end, were all taken for a hail.
Words that deny are now refused, as on the trunk. The 74 wordings of the play's reader are read word for
word as before (tried, each at both kinds of station).

| `stand_by(until=...)` | 75c7daae | 9760484f, and the trunk |
|---|---|---|
| "out of hailing distance", "she leaves hailing distance" | "Standing by until a sail within hail" | refused, and told so |
| "beyond hail", "out of hail", "a hail unanswered", "a hail is refused", "the hails stop" | "Standing by until a hail" | refused, and told so |

**S2, the ten minutes.** The scene of three hails goes on: the hail that begins a new talk wakes the
director, one nine minutes after it is only heard, and one ten minutes after it wakes it again. With
the count kept from the first hail alone, it fails.

### 10.2 Which checks ran, and which did not

| Check | On | Result |
|---|---|---|
| The 23 files that ask who holds a station, or are woken by a hail, whole, with the slow tests, here | 75c7daae | **849 passed**, none failed, one expected failure older than this work |
| The six files that read a stand-by's words (`test_hails`, `test_seated_later`, `test_stand_by_words_and_action_flow`, `test_signals`, `test_readings`, `test_conftest_lists`), whole, here | **9760484f** | **202 passed**, none failed |
| `test_standing`, `test_director_limits`, `test_world_orders`, `test_primer`, with six others, here | 2e01d186 | 1,695 passed, one failed: the scene mended in abc79256. These four have **not** been run again since |
| The lint and the format | **9760484f** | clean |
| The cloud's whole suite (51700971656) | 4dd33e5d | all six slow shards and the lint green |
| The cloud's whole suite (51740158694) | the code of 75c7daae | **not finished:** five of its six slow shards are running |
| The cloud's push check | 4dd33e5d | green |
| The cloud's push check | **9760484f** | **has not run:** it waits in the queue. Those of the hashes between were cancelled by later pushes |

**No check on this branch has ended red,** and no job of a cancelled one (looked at, every run of the
branch). For the push check of 9760484f, the owner's word is that a whole run stands in.

**No pinned day or word is moved, by what has been run:** no older test is changed by this hash, and no
figure. The pinned days themselves were last run whole on 4dd33e5d; the run on 75c7daae has them too.

### 10.3 What it touches

- **The game:** `agents/agent.py`, `agents/director.py`, `agents/harness.py`, `api/signal_readings.py`,
  `orders/signals.py`, `orders/stations.py`, `standing/runtime.py`, and `hail.py`, `movement.py`, `orders.py`,
  `ships.py`, `signalling.py` in `world/`.
- **The papers:** `docs/agents/Harness.md`, the primer's pages 11, 20 and 23, and this report.
- **Its own tests:** `tests/test_hails.py`, 105, and `tests/test_seated_later.py`, 12, both new. In
  `tests/conftest.py`, 14 lines in the lists of slow tests, and none taken out.
- **A save:** one number more, `made_after_inputs`, written only for a station given an order between its making
  and its first sample, which no door of the game does.

**Where it meets the others** (each joined by git, not pushed, no test run on a join): the trunk at 2c59b478,
the joined tip at 7f56cdb0 and the outside door at eae7ab29, no conflict; package 138 at f6477b38, one, in
`tests/conftest.py`: two lists put in at the same place. Keep both.

**To its readers:** what was served, old beside new, is in entries 2, 3 and 7.4, with S1 above; every caller
of the one rule is in 7.2, and the fault of abc79256 in entry 9.

**10.4, at 08:04 UTC: the four files that had not been run since 2e01d186 are read on 9760484f itself.**
`test_standing`, `test_director_limits`, `test_world_orders` and `test_primer`, with `test_director`, whole, with the
slow tests: **1,508 passed, none failed.** So every file of 10.2 has now been read on 75c7daae or on 9760484f.

**10.5, at 08:05 UTC: carried fault 383 (a) is already mended by this hash.** On the trunk "a sail spoken" waits for
a kind of line that nothing writes (`hail.exchange`), so it can never fire. Since 62cf57cd it is any
hail: one made from the ship, heard on her deck, or heard across the water between two others. Held by
`test_a_ships_own_station_is_woken_by_a_hail_and_by_hailed_as_it_asked` (run on 9760484f). For a standing
order, `at a sail spoken` is a hail to the ship (7.4). The rest of 383 is not touched.

## 11. THE FIRST HASH IS NAMED AGAIN: 718f36cb (25 December 2026, 09:05 UTC), in the place of 9760484f

Above 9760484f: the trunk at 6bc47193 merged in, and two commits of code. **e128685a** is the local
reader's must (nudge 579); **718f36cb** is the play's reader's should (nudge 583).

### 11.1 The must: a visitor's model stands down, and his ship is silent

As the reader found. **The mend goes one step past his,** which asks only of a captain who is away. Played on, the
player hailing the Nancy at each stage:

| The Nancy's captain | The trunk | 9760484f | The reader's mend | e128685a |
|---|---|---|---|---|
| aboard us, his model at his station | answers | answers | answers | answers |
| aboard us, his model stood down | answers | **silent** | answers | answers |
| home again after it, nobody at his station | answers | **silent** | **silent, for good** | answers |

So who holds her is asked of the seats, as the rule of reach asks it (`crews.captain_held_by`): does anybody
sit at the captain's station **in her**, now? The mark on her captain is the first look and no more.
When he has stood down, the director is told that nobody holds him, where he is, and her answer, and may
speak for him there.

**Tests:** the reader's scene carried on to his homecoming, in `test_hails.py`; and the same road, his model
leaving by its own word, loaded by the checkpoint, the transcripts and the acts, in
`test_seated_later.py`. Both fail on 9760484f; the first fails with the reader's mend too, at the last step.

That his ship stays **marked** as held is carried fault 391, the ships session's. I have left it alone.

### 11.2 The should: ONE RULE, and not the sentences one by one

**Which road, as was asked: the rule.** A stand-by for a hail is one of a few whole sayings, made of four parts:
who hails or is hailed, the hail, to whom, and what is done with it. **Any other words with a hail in them
are refused, with the list of the events.** Both lists of opposites are gone. "Missed", "dies away" and "too
distant" are not on any list: they have no place in a saying.

| `stand_by(until=...)` | 9760484f | 718f36cb |
|---|---|---|
| "close enough to hail", "near enough to hail", "when she can be hailed", "when we can hail her", "a ship in hail", "hailing range" | "Standing by until a hail" | "Standing by until a sail within hail" |
| "a hail missed", "declined", "avoided", "withdrawn", "unreturned"; "the hail dies away"; "too distant to hail"; "the brig draws away from hail"; "a hail of shot" | "Standing by until a hail" | refused, with the list |
| "in hail" | "Standing by until a hail" | "Standing by until a sail within hail" |
| the play's reader's 74 | | **each read as before** (compared piece by piece, at both kinds of station) |

**What the rule costs:** a real hail in words it has not is refused, where 9760484f guessed. The station is
told so, has the list, and stays as it was. After "the", "a" or "our" any one word may name a ship; a name of
two words ("the Two Brothers") is refused. His first MAY ("a far ship hails") is refused still, for later.

**Tests:** 47 sayings, each read rightly, and each refused with one word more after it, six such words; his
wordings and mine; and an officer standing by in three of his wordings, a cutter put within hail, woken
as she comes: he slept on 9760484f.

### 11.3 Which checks ran, and which did not

| Check | On | Result |
|---|---|---|
| Sixteen files that ask who holds a captain or tell a hail, whole, with the slow tests, here | e128685a | **470 passed**, none failed |
| Nine files that read a stand-by's words, whole, here | **718f36cb** | **1,478 passed**, none failed, one expected failure older than this work |
| The files of 10.2 and 10.4 | 75c7daae and 9760484f | 849 and 202 and 1,508 passed, none failed |
| Joined with the company's hash (c310afa5), here and not pushed: six files of the two | the join | **195 passed**, none failed |
| The lint and the format | **718f36cb** | clean |
| The cloud's whole suite (51740158694) | the code of 75c7daae | **stopped by me** (nudge 585) with two of its six slow shards and the lint green, none red, and four unfinished. The whole run is the stage's |
| The cloud's push check | **718f36cb** | **has not run:** it waits in the queue. None has ended red |

**It touches,** above 9760484f and beside the trunk: `world/hail.py`, `api/signal_readings.py`,
`docs/agents/Harness.md`, and its own two test files with their slow list. No older test and no figure is
changed. It joins the company's hash and 353 without a conflict.

### 11.4 Where the rest stands (nudges 580 and 583)

| | Where | |
|---|---|---|
| The company's hash | `claude/pkg-90-own-company`, c310afa5 | in gate 8b; named with this one, in its own report |
| The second hash (320, who answers for a sleeper) | `claude/pkg-90-hails-2`, 02c1daab | **held.** Joined with 9760484f, and not with this hash. When it is taken up: its `model_holds_her` must take this hash's rule, or a visitor who has stood down is taken for held |
| 375 | `claude/pkg-90-hailed-nation`, 41ce8481 | **held,** uncounted |
| 380, 387, 392, and 383 (c) to (e) | | not begun |

## 12. The join of eight, 6a35dd52, read (25 December 2026, 10:00 UTC): MY SIDE IS WHOLE in both places

By reading only; nothing was run.

- **`freesail/agents/harness.py`, the end of `stand_by`:** both are said, and what of a hail is armed stands in its
  place, after the words of the wait. **I see no saying of a hail for which the bound at eight bells is
  wrong.** A wait joined to a time or a bell ("a hail or a watch") is not bounded, since that comes of itself.
  For the director it means a waking at eight bells where no hail has come, six in a day at the most of
  its forty-eight; and the further hails of a talk, which it has only heard, are before it by then.
- **`tests/test_officer.py`:** the five tests of carried fault 353, thirteen cases, are all there, before 368's.
- **Beyond the two:** every line that 718f36cb, c310afa5 and e887b72c add to the game, its tests, the guide and
  the primer is in the join (compared line by line), but the one line of the first place that says both.

## 13. THE MUST OF NUDGE 593: 0684b7cd IS NAMED (25 December 2026, 10:22 UTC), one commit above 718f36cb

**0684b7cd, whose one parent is 718f36cb,** and which holds nothing else: `freesail/api/signal_readings.py` and
`tests/test_hails.py`. It joins the join of eight (6a35dd52) and the trunk without a conflict.

**The reader is right, and the cause is as they read it,** but it reaches further than the bare "hail". After a
kind of ship ("the enemy", "the French", "the brig's") any **one** word was taken for her name. So "the enemy
**never** hails us" was a hail to us, and "the enemy **not** within hail" a sail within hail. Of 2,947 such
sayings, each of which says no or the opposite, 718f36cb takes 1,018. The reader's least mend stops the bare
"hail", and leaves those.

**The mend closes the slot.** After a kind of ship only a known word for a ship or a person of her may
follow; one word alone is free, straight after `the` or `a`, where it names a ship. (After `our` no more,
which I had in 11.2.) And the reader's: one ship "hails", and only we, they and I "hail"; `at hail` is read before its
opening word is taken off. A word that ends as "missed" and "refused" do names no ship.

| `stand_by(until=...)`, an officer without the deck | 718f36cb | 0684b7cd |
|---|---|---|
| `the enemy nears hail`, `the enemy inside hail`, `the brig's near hail`, `the Nancy's inside hail`, `the merchant nears hail`, `at hail` | a hail: he sleeps on | **all six are "a sail within hail", and he is woken as she comes** (played, each) |
| `the enemy leaves hail` | a hail | **refused,** with the list |
| `the enemy never hails us`, `the enemy not within hail`, `nobody's hailing`, `the missed hails` | hailed; a sail within hail; a hail; a hail | refused, with the list |
| The 74 good sayings of the play's reader, and my 47 of 718f36cb | | **each read as before** (compared, at both kinds of station) |
| A kind of ship it has not, after a nation (`the enemy two-decker hails`) | a hail | refused, with the list. `the two-decker hails` is taken |

**What is left, of the 2,947: two.** `the lost hails` and `the last hails` are taken for a hail, for there the free
word might be a ship's name, and nothing in the words says it is not.

**The guards, by name,** all in `tests/test_hails.py`:
- `test_an_officer_who_asks_for_a_sail_near_enough_to_hail_is_woken_as_she_comes`: the six, and the three of 11.2, played;
- `test_nothing_stands_between_a_ship_and_her_hail_but_the_words_of_a_saying`: five kinds of ship by sixteen
  words that say no by twelve endings, every one refused;
- `test_what_a_stand_by_that_speaks_of_a_hail_means`: the seventh, and four more of the shape;
- `test_a_hail_is_stood_by_for_in_a_whole_saying_and_one_word_more_is_refused`: the 47, and six new.

Sixteen of their cases fail on 718f36cb.

| Check | Result |
|---|---|
| Eight files that read a stand-by's words, whole, with the slow tests, here, on 0684b7cd (`test_hails`, `test_seated_later`, `test_stand_by_words_and_action_flow`, `test_signals`, `test_readings`, `test_conftest_lists`, `test_agents`, `test_far_hail`) | **355 passed**, none failed, one expected failure older than this work |
| The lint and the format | clean |
| The cloud | nothing asked of it, and nothing run |
| Joined with the eight (6a35dd52), here and not pushed: `test_hails` and `test_stand_by_words_and_action_flow` | **150 passed**, none failed |
