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
