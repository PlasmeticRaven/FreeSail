# Package 135, the sails' keys on nudge 340's two musts, with the xebec merged in (report)

The pilot's builder, 22 December 2026, for the lead. It answers nudge 340 on 68424753 and the word
that the xebec is named. The reports below this one stand where this one does not speak.

## In a line

**Two hashes, for two readers:**
- **227b7fa3: the keys' mends alone**, on 68424753, before the merge. For the reader of the keys:
  `git diff 68424753 227b7fa3`.
- **7c772c82: the joined head**, the xebec's f1a6e813 merged into it, for the stage's one whole
  run. This report is the one commit on top, and changes no code.

**The joined head is red on six tests that are not the keys'**: four rows of
`tests/test_orders.py`, the tartane's refused `heave to`, and the catalogue in
`tests/test_in_world.py`. They are the words' follow-up's, in f1a6e813 itself (nudges 344 and
351), and her builder names her again with its next hash. Say when it is named, and I merge that
and name the joined head again; the first hash doesn't change.

- **Must 1: an order by a sail's key goes to her or to none.** `chase the cutter`, `make out the
  brig` and `come alongside the ship` give the check their rig back; and whatever ship the game's
  search finds must be the key's own, whether or not the key was seen in its place. I tried
  8,994 orders by key and read the game's own search for each: none finds another ship, and 572
  are refused.
- **Must 2: a drafted sheet is judged line by line** as the standing orders it is, in the short
  form too. One that is refused is neither drafted nor posted.
- **All six shoulds are in this hash, and carried fault 212.** Two were more than a few lines, the
  second and the third (section 3).
- **Found beside them and mended:** a lugger could be named in the lookout's own words by no
  order, and a polacre, a tartane or a bilander hailed by nobody; and the door still mustered the
  ship's company for one kind of line (section 4).
- **For your ruling: `take possession of the sail` now finds the nearest sail**, where the trunk
  refused it (section 5).
- **Also for your ruling:** in the book, a name that nobody has is entered where a true one not
  had is refused, so the refusal tells (section 9). It was so before; it is carried fault 175's.
- **Pins:** the mends move none. The merge moves one, by the two causes together (section 6).
- **Planted:** thirty-five faults, each caught.
- **Readers:** none of my own this time; yours is the one reading.
- **Carried fault 146:** truth 7-284 on Python 3.13 here, said again.

## 1. Must 1: a key goes to its own sail

**The cause** was as the reader found it. The game's set phrases hold a rig, so with `chase the
brig right astern` the table read the verb as `chase the brig` and the sail's words as `right
astern`. The key was then judged to stand in words said to a person, and the check was passed
over.

**The mend has two parts:**
- **The words** (`orders/sails.py`). The table reads a chase, a boarding and a making out as the
  order itself does, by `navigation._sail_and_rest`, and `come alongside` by a like function that
  the boat's order now uses too. So the book has the rig back with no rule of its own.
- **The door** (`api/sail_keys.py`). Where the game's search finds a ship and she is none of the
  keys' own, the order is refused, though no key was seen in its place. This is the belt: a verb
  whose words the table reads short is refused, and not obeyed. It is a little finer than the two
  lines tried in the reading, which would also have refused `say to KEY, look for KEY`.

**The tests** (`tests/test_sail_keys_pairs.py`, new):
- Pairs made out as a cutter, a brig (a merchant brig and a brig-sloop), a schooner, a ship, a
  frigate and a ship of the line, one beyond the other and all but on one bearing. Every verb that
  takes a sail, by each one's key, from the deck and from the boat.
- Every kind of ship in `DESCRIPTIONS`, a new one with them the day she is filed, found by her own
  key by every verb.
- The page, the console and a model's tool: the farther cutter by her key is the one chased.
- The book: a key in each of these phrases is judged as in any other.
- A verb of the table read short on purpose: refused.

**Beside the tests,** the pairs again over fourteen kinds: 468 orders, 20 of 216 wrong before the
mend and none after. Then six sail placed at random, over and over: 2,772 orders on the mends and
5,640 on the joined tree, none to another ship, 103 and 242 refused.

## 2. Must 2: a sheet drafted in a book

`books.rules_drafted` gives the standing orders that a draft would put in a sheet, each as the
sentence it is given by. The door judges every one as it judges one given by itself, and the draft
itself reads its lines by the same function, so that the two can't come to differ. A guess at a
name, an id, or the key of a ship not named is refused as it is in a standing order. A note and a
manifest are words and are judged as words: they order nothing.

## 3. The shoulds, all in this hash

| | What was wrong | Now |
|---|---|---|
| 1 | `where is Falmouth` answered of a brig called so | A place asked for by `where is` is looked for among the marks alone |
| 2 | `say to Pearce: well done`, `the bearing of Falmouth` and `send the boat to Falmouth` lost to a ship of the name | A person's name and a town's are theirs, unless the deck knows a sail in sight by it |
| 3 | The answer told that another ship had the name | A sail in sight known by a name comes before any other of that name on the sea, so the words typed stand in the log and the answer |
| 4 | A stranger's name told through a person's | The boat's errand hands on the words for the ship alone |
| 5 | A stale key went into the book | Refused, as any name nothing in sight answers to |
| 6 | Two guards held by no test | `movement._aboard_name` and `boats._mark_position`, a test for each |
| 212 | `send the boat` to a ship with no captain of her own raised an error | Refused in words: "The brig has no captain of her own to receive the boat; it is not sent." |

**Not a few lines: 2 and 3.** They are rules of the game's own finders and not of the door:
`lookout.sail_known_as` (a sail in sight that has given the name, a false one too, or whose own
name is had) and `lookout.a_marks_name`. The boat, the hail, the prize, the station, the signal
and the bearing ask the first before they search the sea by name. **What it changes in a game with
no key in it:** an order by a name that a sail in sight has given now goes to her, where a ship
out of sight that is truly called so was found first.

**The mays.** Taken: `chase the KEY` no longer doubles its article. Left: a key in capitals, still
refused as an unknown name; the captain's challenge, which still doesn't say which sail. "Two sail
in sight answer to ..." needs no change, since the boat's hail of a ship of the line now reaches
her.

## 4. Found beside them

- **A lugger could be named by no order in the lookout's words.** The lookout calls her a
  chasse-marée, and the finder's words were cut at the accent. So was a King's tartane at the
  apostrophe. Both are read as a name is now.
- **A polacre, a tartane and a bilander could be hailed by nobody by their rig**: the hail's list
  of rigs hadn't them. A test holds the list to every rig that the lookout says.
- **A hail of a ship of the line hailed our own ship** from the boat ("the ship", then "of the
  line right ahead ..." as the words called). The hail now reads a ship of the line, or of war,
  whole.
- **The door mustered the ship's company** when the day's first line was `say to the Lark: heave
  to` or `tell the master: ...`, by asking the stations for their names; a replay, which knows no
  door, mustered them later. It was so at 68424753. The company is asked for no more at the door
  until the game has mustered it, and the test of that guard has these lines.

## 5. For your ruling: `take possession of the sail`

The trunk refused it as no ship's name. The prize's orders take the lookout's words since the
keys, so it now finds the nearest sail in sight and goes on from there: she must still have
struck, and be near enough, as before. **An older save** in which it was refused, with a sail near
that had struck, could replay to a prize taken. I think it is wanted, since a page names a sail
not yet spoken in no other way. If it isn't, the bare `the sail` can be refused for the prize's
orders in a line.

## 6. The merge with the xebec, and the pin

f1a6e813 merged into 227b7fa3: two conflicts.
- **`tests/conftest.py`:** both sides' names are kept.
- **`tests/test_captain_trials.py`:** one pin met, and it isn't the gale's. Both sides had moved
  the station stranger's, each by one line of the 819:

| | lines | digest | what moved from the trunk's |
|---|---|---|---|
| the trunk before either | 819 | 77e6037f2107c3f8 | |
| the xebec's branch | 819 | 6b96bcc15e720789 | one line, 69,863: the wait behind `wear ship` said as it is |
| the keys (68424753) | 819 | a2cb7fe8314d8572 | one line, 9,720: the captain's challenge names no ship |
| **joined** | **819** | **cb2dfddcfabaffdc** | those two, and no other |

**How it was shown:** with the joined day's line at 9,720 put back, its digest is the xebec's
6b96bcc15e720789; with the one at 69,863 put back, it is the keys' a2cb7fe8314d8572.

**`TRIAL_STATION_GALE_DIGEST`** is the xebec's, 1a2908e3c931ca17 for ae39c66eeca93425, with its
causes as she gives them (1,750 lines for 1,749). The keys move nothing in that day: its test
passes here on the joined tree, with the file's other seven.

**The xebec to the keys:** she is found by her own key by every order (the test over every kind of
ship has her now), and `hail the xebec` by the rig. Two of her, or one beside a polacre: 114
orders by key, from the deck and the boat, none to another ship, 19 refused.

## 7. The faults planted

**Thirty-five, one at a time, each caught.** Twenty-six of the first thirty-one were caught at
once. Five were not, and each has its test now:
- the hail of `the ship of the line` with no colon after her, cut at `the ship`;
- a boat sent to the ship out of sight, and a private signal made to her, for the one in sight
  that has given the name;
- of two of one name in sight, the one that nobody aboard knows by it taken;
- an article typed before a key kept.

**The third's test found a fault of its own.** With a true Nancy near by and not yet named, and
another sail in sight that had called herself the Nancy, `pull for the Nancy` in the boat went to
the true one by the game's search, and the door put the other's rig into the words. It is mended:
the sail known by the name comes first there too.

What was planted: the belt taken off; the words of a chase, of `come alongside` and of a ship of
the line cut short; a drafted sheet, its short form and an order's tail not judged; `where is`
asking of sails; a mark's name any ship's; a person's words hailed to a ship; a known name giving
way to a ship unseen, in the boat's errand (twice), the prize, the station, the hail, `pull for`
(twice), `come alongside` and the private signal; the boat's people deaf to what her ship's deck
knows; the whole order handed to the boat's naming; a stale key taken; fault 212 back; the two
guards of should 6 (the second in both its places); a chasse-marée's accent; the hail's list of
rigs; and the company mustered at the door, by its people and by its stations.

## 8. Runs

All here, Linux and Python 3.13.

**On the mends (227b7fa3):**

| What | Result |
|---|---|
| Lint, check and format | clean |
| The keys' six files, sails by name, follow out of play, the signals and the far hail, the grammar's book, the lists, the boats' names and hulls, with `--slow` | 210 passed |
| Twenty-eight files whose orders pass through the changed finders (squadrons, standing orders, the lookout, the captains' rules, the director, aboard another ship, orders and their places, the world's orders, readings, letters, service, flags, the captive and others), fast tier | 1,750 passed |

The second row's files were run whole on the code as it stands. The third's began before the one
line that `pull for` got from the planted faults (section 7).

**On the joined tree (7c772c82's code):**

| What | Result |
|---|---|
| Lint, check and format | clean |
| The captains' trials, whole, with the slow tier: every pinned day, the gale's and the stranger's among them | 8 passed |
| The browser's plans with `--slow`, the page's keys, the pairs, the doors, the lists of slow tests | 75 passed |
| The ship's view and the harbour, in a browser (before `pull for`'s one line) | 69 passed |
| People, visitors, between hulls, the prizes, their court and their scenarios, the boat's director and the boat towed, fast tier | 201 passed |
| `test_orders.py`, `test_in_world.py`, `test_tartane.py`, fast tier | 881 passed, **6 failed: the six of the first lines, and no other** |

**Not run here:** the whole suite. That is the stage's one run.

**The cloud.** The check of 68424753 (run 50990416369) ended green on its three shards at 09:23.
This push's check is let run.

## 9. What is left

- **Carried fault 175, and one form of it to know of.** By some verbs a name not had and a
  nonsense word are still refused in different words. In the book it is plainer: `every glass then
  chase the Quixxa`, a name nobody has, is entered, where a true name not had is refused, so that
  the refusal itself tells that there is such a ship. It was so of a standing order at 68424753,
  and is so of a drafted sheet now. She is not chased by it. To refuse every name that the deck
  doesn't know would shut it, and would refuse some good sheets written for a ship still to come;
  I have left it for your word.
- In a body of like sail closer together than an eye can part, the farther ones are still refused
  by key (nudge 300's limit).

## 10. Files

In the mends: `freesail/api/sail_keys.py`; `freesail/orders/` `boat.py`, `navigation.py`,
`port.py`, `prize.py`, `sails.py`, `signals.py`, `station.py`; `freesail/world/` `boats.py`,
`books.py`, `hail.py`, `lookout.py`, `people.py`, `reckoning.py`; `docs/primer/15-other-sail.md`;
`docs/dev/TuningNotes.md`; `tests/test_sail_keys_pairs.py` (new), `tests/test_sail_keys_guards.py`
and `tests/conftest.py`. The merge settles `tests/conftest.py` and `tests/test_captain_trials.py`.

---

# Package 135, the sails' keys on nudge 300's three musts (report)

The pilot's builder, 22 December 2026, for the lead. It answers nudge 300 on b9d03507 and nudge
301's question of the road. The reports below this one stand where this one does not speak.

## In a line

**Named: the head of `pkg-135-sail-keys`, the commit this report is in; the code is 8a07c27d. It
replaces b9d03507.** Everything it is read by here has passed on that code; the cloud's check of
it begins with this push and is let run to its end.
- **Which road (nudge 301): the keys alone, first.** They are whole now; step 9 is built to its
  end on its own branch and waits for the chart's steps for its one whole run (nudge 305). The
  hours I expect: the keys' check green by about 09:00 UTC on 22 December, as the queue stands;
  step 9 named about four hours after the chart's steps join the trunk, so about 15:00 if they
  join at 11:00.
- **Must 1: a ship's name stops no order that does not name a ship.** The door no longer looks for
  names in the line. It has the game's own search for a ship read the order twice, as the game
  will and with what the deck has not had passed over; only where the two differ is it a guess.
- **Must 2: a key goes to its own sail, or the order is refused** and says that two sail answer.
- **Must 3: no id of a vessel is served by the driver's door or said by the pace.**
- **The four shoulds** are in the same hash, and it holds its own report.
- **An independent reading found nine musts more and five shoulds, and every one is mended here**
  (sections 2a and 8). The earlier commits of this branch, 16006c43 among them, are not to be
  named.
- **Carried fault 186 is in:** `hail the <name>` finds a sail by the false name she has given.
- **Planted:** fifty-seven faults, each caught (section 5).
- **The days:** six hours of the naval cruise and of the merchant brig, orders given through the
  door, are line for line the trunk's but for the words of a refusal. One pin of the suite moves,
  by one line of 819: a captain's own order that told a stranger's name (section 6).
- **Readers:** one, independent, over the whole change and each commit since; its findings are in
  section 8, and nudge 312 counts it as one reading. The lead's is owed: the three musts and the
  two slips the tests caught.
- **Carried fault 146:** truth 7-284 on Python 3.13 here, said again.

## 0. The hash

From b9d03507 (its report 7986e2ee):
- **8cdaf9d7** the mends and their tests.
- **8b9b4e63** merges the trunk at c77e6781 (one conflict, in the slow tier's list of tests, both
  sides kept).
- **5a935ae2** merges the trunk at 333590d3 (records alone).
- **a7d2df25** the register's row for the order's giver.
- **16006c43** two slips of the mends that the suite caught: the brig called by her rig for `keep
  station`, and a key of a sail that has given a false name.
- **d7680e2b** the reading's first seven, and carried fault 186.
- **64a11e77** a list of a person's words, the lookout's own mark for a sail, a captain's
  challenge.
- **7bfc54be** a drafted book's title.
- **8af9734e** the reading's shoulds, tests for the guards it found unheld, and the one pin.
- **8a07c27d** the test of one guard more.
- This report on top of it.

## 1. Must 1: what is a guess

**The rule before:** any word of the order that was some ship's name, not had, refused the order.
With a Fly on the sea `let fly the jib sheet` was refused, and with a Hope anything said to the
master with the word hope in it.

**The rule now** (`sail_keys.door_order`): the game's own search for the ship an order names is
read twice, and nothing is done by it.
- As the game will read it.
- With every id, and every name the deck has not had, passed over (`ships.names_not_had`: the one
  search all the finders use asks it).
- **Where both find the same, the order is the game's,** whatever ship is called what.
- **Where they differ it is a guess,** refused in the words the second reading was refused in,
  which are those of a name nothing answers to. It is said to the asker alone, as before.

**The orders that take a sail's name are one table** (`freesail/orders/sails.py`, new): each verb
with the words of it that name a sail, and the finder the game itself uses, drawn out of the
verb's handler so that there is one of it and not two. A verb that comes to take a ship by name
and is left out of the table fails a test: every phrase of the vocabulary that is not in it is
given in two seas alike but for the ships' names, and must be answered alike in both.

**The tests** (`tests/test_sail_keys_orders.py`): a Fly, a Union, a Hope and a Swift, first out of
sight and then in sight and not yet named; each of nudge 300's orders is answered as in a twin sea
where the ships have other names; and each name, where an order does take a sail, is still refused
as a nonsense word is.

## 2. Must 2: a key to its own sail

The lookout's words for a sail were given to the game with her distance cut off, and the game took
the nearest that answered to them. Now each way of calling her is tried by the game's own search
before it is given, the shortest first: 1. her name, where the deck has had it; 2. the lookout's
words: her kind, her quarter and her bearing; 3. the same with her distance.

Where none finds the key's own sail and no other, the order is refused: "Two sail in sight answer
to 'the merchant brig on the starboard bow bearing SE distant four cables', the lookout's words
for her, and the order would go to the other: it is not given. Give it when they bear apart, or
when her name is had."

**The tests:** two like brigs on one bearing, each ordered by her key, by every verb of the table
(chase, the glass, make out, a bearing, station, the boat, the guns, a private signal), the game's
own record of the order read for which brig it went to; and two so close that no words part them,
where the farther is refused by name of the reason and the nearer obeyed.

**A standing order** names a sail in words read when it fires. So a key there is taken only for a
ship whose name the deck has had, and is refused otherwise, saying why.

**The limit, for the lead to know:** the game's lookout allows for the error of a distance by eye.
In a body of like sail closer together than that, only the nearest can be ordered by key; the
others are refused in words. To hand the game the vessel herself would need every order's grammar
to take one, and an order in the log no person could have said.

## 2a. What the reading found, and what it led to

| | What was wrong | Now |
|---|---|---|
| 1 | In the boat, `pull for` a key could go to the other of two like sail, unrefused: the order's words were read without their "the", and the door looked for them with it. | Read as the order's own grammar has them; refused where the other would be taken. |
| 2 | A key in a standing order went into the book as her bare name, though another ship in sight was called the same. | Refused where another has the name, saying so. |
| 3 | A standing order on a ship whose name was had was refused, where a scenario's id for her is that name. | A name that is had is no guess. |
| 4 | **A standing order that names no sail was refused when a mark, a person or an errand had a ship's name in it** (`take a bearing of Hope's Nose`, with a Hope on the sea). This was must 1, still open in the book. | Judged by the words that stand for the sail, alone and whole. A mark of the chart is a mark. |
| 5 | `POST /api/order` answered with the vessel's own id. Older than this branch. | Served as the socket is. |
| 6 | The prize's orders, `keep station` and an errand of the boat answered with a stranger's true name when ordered by the lookout's words. The first came with this branch; the others are the trunk's. | They call her as the deck knows her. |
| 7 | **The serving itself told a true id from a nonsense word:** a person's own words, sent back to them, had a key put in where the word was some ship's id. | What a person says or writes is served as it was said. |
| 8 | The seventh's first mend missed words kept as a list: a drafted book's lines. | Lists of them with them; and, looked for from there, a book's title and the kind of entry a station asks its journal for. |
| 9 | A standing order could name a stranger by the lookout's own mark for her (`sail lark`: `sail` and her id). | A guess, as her id alone is. |

**How it was made sure that no more such fields are left:** every phrase of the vocabulary in
twenty forms (12,020 lines), everything a person may name named so, and then every reading, tool
and route, each in two seas alike but that the word is a true id in one and nobody's in the other.
What still differs is carried fault 175's (section 7).

**The seventh's mend uncovered one more, the trunk's own.** A game captain who challenges a
strange sail gave his order with her true name in it, so that the log said "By the captain,
investigating a stranger: showing the private signal to renard" five minutes into the encounter,
before anyone had had her name. The keys had been hiding it on the page and nowhere else. **He now
gives the order with no name in it** and the ship he means goes with it. Every scenario, played
seventy minutes and read whole as a page is served it, tells no stranger's name now. One pin holds
such a line, the station trial's in `tests/test_captain_trials.py`: 77e6037f2107c3f8 is
a2cb7fe8314d8572, one line of 819, written old beside new in the test and in `TuningNotes.md`.
**An older save with such a challenge in its day replays to a log with that one line changed.**

**The reading's shoulds,** mended too:

| | What was wrong | Now |
|---|---|---|
| B | A standing order by a name that is had was refused when a ship nobody had seen bore the same name (Nancy, Hope); and the refusal of a key there said that another sail was called so. | A name the deck has is no guess. The refusal says that the name may be another sail's, and tells of none. |
| C | A ship whose station is kept became "the sail" once she was lost to sight. | She is called what she was when it was last kept. |
| D | A full-rigged stranger was "the ship", which is our own: "Keeping two cables astern of the ship: the ship bears SW". | "the strange ship", in every deck's words. |
| E | **The door mustered the ship's company** at the day's first order, by asking for the player's person where no ship had been given him; a replay, which knows no door, mustered it later, and the day could differ. | The person is asked for only where a ship was given. |
| F | With our colours struck, a prize's order told a true name from a nonsense word. | The door reads no name there, as the game does not. |

What is left of E: `ask <name>` and `take command of <name>`, refused at the door for a name not
had, still muster the company, since the order's own search does. Any reading at a page or a
station does the same on the trunk.

**Carried fault 186:** a sail that has given a false name can be hailed by it, as every other
order already found her.

## 3. Must 3: the driver's door and the pace

- **`POST /api/driver`** answers through `sail_keys.served`, as the snapshot is, and is in the
  door's scan.
- **`the pace`** builds its text from a hull's name only where the deck has had it, and else says
  "the captain of another ship" or as the station is (`harness.station_said`), and not from the
  raw rows.

## 4. The shoulds

1. `where am I` in an older save, the boat away: "pulling for the ship", and no more "pulling for
None". 2. `to leeward` and `to windward` in a hail count as a clause of whom it is to. 3.
`/api/driver`'s refusal offers `follow SHIP` and `look_at SHIP` only where following is allowed.
4. The hash named holds its own report.

**With them,** since a key is put into the lookout's words, every order that takes a sail must
take those words, and two did not: `keep station` and `take a bearing of` now do. Primer 15's
paragraph on the keys says what is built.

## 5. The tests and the faults planted

- `tests/test_sail_keys_orders.py` (new), and more in `test_sail_keys_guards.py` (the driver's
  door, the pace, the 400's words) and `test_sail_keys_named.py` (the older save, the hail to
  leeward).
- **Fifty-seven faults planted, one at a time, each caught.**
  - Fifteen on the first mends: the old rule put back; the shortest words taken unread; no refusal
    where two answer; a guess let through; a standing order's guess let through; a key in the book
    taken by today's words; a verb left out of the table; the giver's place not the game's;
    `/api/driver` unserved; the pace's raw rows; the pace naming her ship; "None"; `to leeward` no
    clause; the 400 offering `follow`; `take a bearing` deaf to the lookout's words.
  - Sixteen on the reading's first seven, and six on what followed: a list of a person's words
    scanned; the journal's kind scanned; the lookout's mark let into the book; the challenge given
    by her name; made to the nearest; the ship in hand kept after the order.
  - Twenty on the rest: a book's title scanned; each of the shoulds undone; and **the ten guards
    the reading found held by no test**, which have theirs now: who gives the order, at the page,
    the console and a station; every search by a name or an id that passes over what the deck has
    not had; a key in words said to a person; a bearing of `the merchant brig astern`.
- **The door beside the game, over the vocabulary:** the 601 phrases in nine forms, with a name in
  sight and one not, from the deck, from the boat and at the guns; the door's answer to a real
  name not had against the game's to a nonsense word. They differ only where section 7 says.
- Three of the tests are in the slow tier: the vocabulary's (47 s), the serving's over every verb
  (9 s), and the boat's errand to a brig never spoken, which was already here and takes 25 s.

## 6. Rule 1's runs

All here (Linux, Python 3.13) at 8af9734e; 8a07c27d adds one test to it and no code, and what ran
at 8a07c27d itself is marked *.

| What | Result |
|---|---|
| Lint, check and format | clean |
| The 31 files related to the change (the keys' five; boats, hails, prizes, squadrons, station, standing orders, people, crews; the lists and the registers), fast tier | 1,046 passed |
| The browser's plans, with `--slow` (rule 1), and the page's keys | 22 passed |
| The ship's view and the harbour, in a browser | 69 passed |
| The slow tests of the keys' files, crews, squadrons and sails by name, the twelve-hour scan among them | 9 passed |
| The signal files and the captains' trials, whole, with their slow tests * | 245 passed, the moved pin among them |
| Every scenario but the two long ones, 1.2 hours each, the encounter 1.5 and the naval cruise 1.9, read whole as served (64a11e77 to 7bfc54be) | no stranger's name or id told |

**Six hours beside the trunk's** (c77e6781), the same twelve orders given through the door here
and to the game there; the log without its refusals, whose words the door changes:

| Scenario | The trunk | Here |
|---|---|---|
| naval cruise | 79 lines, e0deba251a40d31f | 79 lines, e0deba251a40d31f |
| merchant brig | 110 lines, 65a0d15bb243a666 | 110 lines, 65a0d15bb243a666 |
| encounter | 124 lines, 86d094d1d93dce4e | 128 lines, 9ef8791c789d5ce2 |

Each ends at the same place to the last figure. The encounter's differ in her captain's challenge
at tick 300, which names no ship now, and in the four lines that follow one order the trunk
refuses and this obeys (`make the private signal to the sail`).

**The cloud:** 64a11e77, with every must but a book's title mended, was green on all three shards.
The check of this hash is owed when this is written: it is the commit's own, and no other push of
mine will stand before it (nudge 316).

## 7. What is left, and where it goes

- **To carried fault 175, after the gate:** `hail X`, `send the boat to X`, `the bearing of X`,
  `say to the X: ...` and, in the boat, `pull for X` answer a real name not had in other words
  than a nonsense word, so that a name can still be told from none by the refusal's form. In a
  standing order the same is so of the order's own grammar.
- **A refused guess at a sail is kept nowhere** and said to the asker alone, where a refused order
  of any other kind stands in the log: that silence is the same fault's.
- **A mark's name in a standing order is taken as the mark's** even where a ship has it (the
  Lizard): the book then holds the mark, and no ship is found by it.
- **`take command of` and `transfer` take a ship by her name alone,** and `take a fix` takes no
  sail: a key does nothing there that a name would not.

**Two lines the order asked for, no code:**
- An older save, from before the keys, can replay to a different log: a refused order's words are
  quoted now without their "the" ("Nothing in sight answers to 'nearest sail'"), and a refused
  hail says what is in sight. Ruled no must.
- `chase the sail to windward` and `make the private signal to the sail`, which the trunk refuses,
  are now obeyed.

## 8. The reader

**One reader, my own and independent** (nudge 284 rule 3): given the code, nudge 300's words and
the questions, and not my conclusions. It read 8b9b4e63, then each commit to 64a11e77.

- **Its nine musts** are section 2a's table: seven at 8b9b4e63, one at d7680e2b (the lookout's
  mark, with the lines of a book in the seventh), and one at 64a11e77 (a book's title, which I had
  found and mended in 7bfc54be before its last word came).
- **Its five shoulds** are the second table there.
- **Its mays:** the sail in hand is out of the pickle always (done). **Left as they are:** a ship
  whose id is a mark's name (none in the data is); a name with a hyphen or an accent, which no
  typed order finds, on the trunk too; `hail Hope what ship is that?` with neither article nor
  colon; three like sails on one bearing, the farthest refused by key (section 2's limit).
- **The tests:** it undid the first change in 38 places and the later mends in 22. Of the ten
  guards held by no test, and one clause more (a key in the book where another sail in sight has
  *given* the name), all have one now, each shown by undoing it (section 5).
- **What it did not do:** no stress run of threads (the door runs under the driver's lock, read
  only); the full twin run in the boat and at quarters. The first is as on the trunk; the boat and
  the quarters have the smaller runs and `test_no_order_of_a_stranger_is_answered_...`.
- **It has not read 7bfc54be and 8af9734e**, which mend what it found: the lead's reading will.
- **For the lead, outside this change:** on the trunk, `trial_copy` refuses a game in which a book
  has been drafted (`CheckpointRefused`, `Books`). It did not follow what that does to a save.

## 9. Files

Beside those nudge 300 names, and since the finders are the game's own: `freesail/orders/`
`sails.py` (new), `boat.py`, `command.py`, `glass.py`, `gunnery.py`, `navigation.py`, `port.py`,
`prize.py`, `signals.py`, `station.py`; `freesail/core/extra_stores.py`; `freesail/world/`
`boats.py`, `crews.py`, `hail.py`, `lookout.py`, `movement.py`, `orders.py`, `reckoning.py`,
`ships.py`, `signalling.py`, `signals.py`; `freesail/standing/grammar.py`; `freesail/agents/`
`harness.py`, `tools.py`; `freesail/api/` `readings.py`, `sail_keys.py`; `freesail/ui/`
`console.py`, `server.py`; `docs/primer/15-other-sail.md`; `tests/conftest.py`,
`tests/test_captain_trials.py` (the pin) with `docs/dev/TuningNotes.md`, and the three test files
above.

---

# Package 135, the sails' keys named again: the names a person can say, follow out of play (report)

The pilot's builder, 18 to 21 December 2026, for the lead. Nudge 290 held the keys (41f40619)
for the browser plan `boat-and-visitor`; this hash replaces 41f40619 and carries nudge 287's
follow-up and nudge 291's three additions for the keys. The reports below this one stand where
this one does not speak.

## In a line

**Named on rule 1 at b9d03507, replacing 41f40619: its check is green, all three shards.**
- **By the lookout's own rule the keys were right and the plan was not.** Within a mile and a
  half a sail is made out for what she is and whose; her name is learned only by a hail, the
  private signal, or a consort's pendant. Four cables from the launch the brig X is "a merchant
  brig, deep laden ... British colours", never "the X". The plan now names her as the lookout
  does; what it protects is still caught, old plan beside new (section 2).
- **The game named her for her people, and its refusals told a real name from a false one.**
  Mended: her people's words name her as they make her out; every refusal of a sail nothing
  answers to is in one form; `come alongside` refuses in the strangers' words and not with every
  ship's name on the sea (section 1).
- **`follow` is out of normal play**, by a drivers' switch `--follow` and not a scenario option
  (section 3).
- **Nudge 287's (a) to (e) and nudge 291's (a) to (c)** are in, each with a test and a plant
  (sections 4 and 5).
- **Two earlier push checks were red, on three tests, all mended at the cause** (section 7a names
  them from the logs): truth 89 found the brig X's station by her name, which the keys now hide;
  and two lines I wrote in the primer were not in the world's words. The second check failed on
  those two again because I had not read the first check's shard 0 before I pushed: my fault, and
  the reason there were two red checks and not one.
- **Found, not mended:** a hull made in play looks first before her sea is hers, so a launch is
  blind to every sail until the minute's turn (section 6).
- **Rule 1:** lint and format, the tests added or changed, the slow tests of the code changed, the
  browser's files and the browser plans pass (13 of 13, `boat-and-visitor` among them); the push
  check: green on b9d03507, 11,089 passed over three shards (run 50897663591).
- **Readers:** my own independent reader (one, nudge 284) found four musts and five more; six are
  mended with tests (section 8); the door's refusal told from the game's in several order shapes
  is the keys' design since nudge 253, with a road proposed for the lead to rule.
- **Beside the keys (section 9):** nudge 293's damaged heights tile is built in hash D, for step
  9's hash; the stand-in's two pictures are named there with my reading of them.
- **Carried fault 146:** truth 7-284 on Python 3.13 here, said again.

## 0. The hash

`pkg-135-sail-keys` at b9d03507, from 41f40619 (its report b22e521d):
- **03fbd39b** merges the trunk at 81af1d2a.
- **d5138354** the names a person can say (section 1).
- **2e48b7d4** the plan mended (section 2).
- **56519787** `follow` out of normal play (section 3).
- **ede72edf** and **ef3ced53** the keys' guards, nudge 287 (a) to (d) (section 4).
- **f4643795** merges the trunk at 88a2d5f8, the last merge (no conflict).
- **b54ef6d0** the salt's words in the keys' module (nudge 291, (b)).
- **1234963d** my reader's findings mended (section 8).
- **66bb8647** the boat's errand keeps her name where the order named her by it.
- **69428479** the errand's test reads which brig from the errand's record (a pin moved).
- **6712ea9c** merges the trunk at cfccac0c (documents alone, no conflict); the push check on it
  was red in two shards (section 7a).
- **cb95f4c2** the pace's row of another hull's station keyed; truth 89 by her key.
- **dda7152a** merges the trunk at dc820c27 (package 138's replay words, carried fault 142's
  register of what play stores in a ship; no conflict); the push check on it was red in two
  shards, on the primer's two lines alone (section 7a).
- **a3d6ebf9** the primer's two lines on `follow` in the world's words.
- **7665bba4** merges the trunk at 23ac9cfa (records alone).
- **b9d03507** merges the trunk at 34498c38 as the last act (records alone); the hash named.
- This report on top of it.

Files beyond the keys' own (stop rule, ruled since: changed because the work cannot do without
them, named here): `freesail/world/lookout.py`, `freesail/world/boats.py`,
`freesail/orders/boat.py`, `freesail/orders/signals.py`, `freesail/world/hail.py`,
`freesail/world/dealings.py`, `freesail/world/movement.py`, `freesail/__main__.py`,
`freesail/agents/remote.py`, `freesail/agents/harness.py`, `freesail/ui/console.py`,
`freesail/ui/server.py`, `tests/test_crews.py` (truth 89),
`docs/primer/15-other-sail.md`, `20-the-director.md`, `26-the-boat.md`, and the tests named below.

## 1. Which is true, by the lookout's rule, and what the game now gives

**The rule.** `ships.MADE_OUT_NM` (a mile and a half) is "what she is and whose";
`Lookout._identify` gives a name only by a hail (her answer, or her hail of us), by the private
signal answered right, or by a consort's colours made out (her pendant); "her colours alone on a
stranger give her nation, never her name". Measured in the plan's own scene (the frigate at
anchor off Trefusis Point, the brig put on the sea by the owner's world order and hove to): at
623 m the frigate's lookout has her at level 3, "a merchant brig, deep laden, standing to the
southward (SSE), under plain sail; British colours, the red ensign", and no name. So nobody in
the launch has had "the X", and the keys refuse it rightly.

**What a person can say instead**, each tried at the page's door from the launch
(`tests/test_sail_keys_named.py`): `come alongside the brig`, `the merchant brig`, `the brig on
the larboard bow`, `the sail bearing S by E`, `the brig distant five cables`, and now `the sail
to windward` (the wind at SW; `to leeward` and `to windward` are read, `lookout._on_ward`). The
strangers are listed in words: "the strangers: a frigate right astern, bearing N, distant a
cable: at anchor ...; a merchant brig right ahead, bearing S by E, distant four cables: lying to;
British colours, the red ensign." No key is in them.

**Found on the way and mended (each a leak by the keys' own measure):**
- **Her people named her.** `come alongside the brig` answered "Pulling for the X, four cables
  off"; `pull for the brig bearing W` answered "Pull for Nancy". Now `boats.called`: a ship by a
  name the boat's deck or her ship's has had, else as her lookout makes her out ("Pulling for the
  merchant brig"); the coxswain's mark carries the same words, never an id.
- **The boat's refusal named every ship on the sea.** `come alongside <words nothing answers
  to>` went to the owner's world-order lookup and was refused "No ship named 'the brig' is on the
  sea; the sail: X." Now the boat's lookout's own refusal, the strangers listed in words.
- **The door could still be used to try names.** The door quoted a guessed name bare and lower
  case ('x'); the game quoted the words as said ('the zzz' at `come alongside`, 'the frigate
  right astern' at the hail, 'ship 99' at the chase). A person could tell "a name the door
  refused" from "a name nothing answers to". Now one form for every such refusal
  (`lookout.quoted_words`: lower case, a hyphen or an apostrophe a space, the article off), the
  private signal's refusal is the lookout's (it listed no strangers), and a refusal never
  promises a list it does not give ("no sail is in sight" where none is).
- **A ship appointed to the player** ("Captain Bowen is appointed to the merchant brig Fly",
  primer 14's `come alongside the Fly`) would have been refused at the door: the appointment now
  names her (`lookout._given_the_player`).
- **A boat's people know what their ship knows:** a consort of the ship is named from her boat.

`lookout.name_had` is now the one rule, read by the door (`sail_keys.name_known`) and by the
boats' words alike.

**Pins moved, old beside new in each file:** five quoted forms
(`tests/test_found_on_the_way_85.py`, `tests/test_signals.py` twice, `tests/test_facade_readers.py`
(truth 7-425), `tests/test_sail_by_name.py`); the boat's pull (`test_sail_by_name.py`: was "Nancy"
in the words; now the coxswain's mark is the Nancy's id, the words "the merchant brig"); and the
boat sent to the brig bearing E (the same file: was "Lynx" in the words; now the errand's record
is the Lynx's id). Where the order itself names her by her name (`send the boat to the Fly`, a
world order, a company moved to one of his own ships), her name is kept: the company's three tests
pass as they were. What each protects is unchanged; planted in the trunk's tree (old tests, old
code) and in the keys'
(new tests, new code) alike: a refusal in other words fails the same five of the six, and a
bearing left unread fails the boat's pull, the boat sent to the brig bearing E and the closer
of two sails, in both.

## 2. The plan, old beside new

Old (the trunk at 81af1d2a): `set plain sail`, then `come alongside the X`. New: a further 30 s
(the launch's lookout's first look at the minute's turn; section 6), `the strangers` (holds "a
merchant brig"), `come alongside the X` refused ("Nothing in sight answers to 'x'"), then `come
alongside the brig` ("for the merchant brig"). What the plan protects, planted in each tree:

| Plant | Old plan, trunk | New plan, keys |
|---|---|---|
| none | passed, 73 s | passed, 70 s |
| the visitor never put aboard her | failed: step 21, view not 'X'; step 27, no 'asks the captain' | failed: step 24, view not 'X'; step 30, no 'asks the captain' |
| the view drawn from his first ship always | failed: step 13, not 'a boat under oars'; step 21 | failed: step 13, not 'a boat under oars'; step 24 |

The steps are the same checks, three steps later in the new plan.

## 3. `follow` out of normal play (nudge 287, 1)

At the page's order line, the page's driver control (`/api/driver`, 403) and the console's
prompt, `follow` is refused in the game's words, naming no ship: "'follow' is not a line of
play: the readings, the log and the prompt stay with your own person (the director's station
follows a ship; a trial's run gives it with --follow)."
- **A drivers' switch, not a scenario option:** `--follow` on both drivers' command lines,
  `Driver(follow=True)`, `Console(follow=True)`. `follow` is the drivers' line and never the
  game's (no order, no journal entry as an order), so the switch is the drivers'. A scenario
  option would put a driver's matter into the World's `Scenario` and every save of it, the shared
  core.
- **Kept:** a world with no ship of the player's (`ship: none`), where `follow` is the observer's
  only way aboard a ship; the director's own `follow` (its world order's channel); `go to the
  boat` and `come alongside`. For the lead to rule: the observed world's keeping.
- **The one test that used it at a door** (`tests/test_knowledge.py`, the browser's log) sets the
  switch. `tests/test_follow_out_of_play.py`: the order line, the control, the console, the
  switch, the observed world. Primers 20 and 26 say so.

## 4. The keys' guards (nudge 287, (a) to (e))

| Item | Mend | Test | Plant: caught |
|---|---|---|---|
| (a) another hull's station row | `served` splits on ':', '/' and '#'; a row naming a vessel by id (`vessel`, now given by the desk) has her name keyed in `ship`, `station`, `line` where not had; `/api/agents` served | station table keyed, snapshot and `/api/agents` scanned | row's `vessel` left out: failed; names left in: failed |
| (a) the pace's row (the push check on 6712ea9c) | another hull's open sample (`harness.open_samples`) carries her id (`vessel`), so `served` keys `station` in the pace's row as in the table's | truth 89 finds the table's row and the pace's by her key (was: by "X"; old beside new) | the pace's `vessel` left out: failed, "captain of X"; the table's left out: failed; the old test on the mend: failed |
| (b) a watcher | none needed | every watcher tool scanned; a tool serving an id bare reaches the watcher as her key | exemption widened to the watcher: failed (the reader's plant; the scan alone missed it, since a watcher's readings hold no id today) |
| (c) a mapping's keys | none needed | an id as a key at any depth | key replacement removed: failed |
| (d) two vessels, one key | `in_sight_by_key` takes neither: refused as any name nothing answers to | forced collision | first match taken: failed |
| (e) the slow test | none | the cruise's twelve hours scanned | 1 passed in 1,248.5 s (20 min 49 s), one worker, another tree's tests beside it |

**Found beside it, not mended:** the station's name "captain of X" is built once
(`harness.all_agents`) and written into three sentences that carry no vessel to key by: the
reading `the pace`'s words, the console's pace line, and the driver's line after a long hold ("The
clock has been held at 1x for the captain of X ..."). Each is met only while the owner has a model
seated on another ship, and the console's is the owner's own. The road, if the lead wants it shut:
those sentences built from the rows after the door has served them, so that a page or a station
reads her key in the words as in the rows; or the station named by her key where the deck has not
had her name, where the sentence is made for a page or a station.

## 5. Nudge 291's additions

- **(a)** A key that no longer answers (she lost and raised again) is refused in the words of a
  name nothing in sight answers to: `tests/test_sail_keys_named.py`. Primer 15 says a key lasts
  while she is held in sight.
- **(b)** The last report's "given one at its loading" was loose: a save without a salt has one
  drawn at the first key served from it or at its next save, whichever comes first, and keeps it.
  The keys' module says so.
- **(c)** Primer 20, the director's words in a mouth: what is said aloud is heard as said, a name
  or an id in the words reaching the log and the page as spoken.

## 6. Found, not mended: a hull made in play is blind to sail for up to a minute

A hull made in play (`crews.CrewedWorld`, the launch hoisted out, a far ship crewed) makes her
first look in `World.__init__` before her view of the sea (`HullView`) is hers, so she raises the
land and no sail until the next minute's turn. From the launch, for the first 30 s, `the
strangers` said "no sail in sight" with the brig four cables off. Not mended here: every crewed
hull's first look would raise its sails sooner, writing "Sail ho!" lines and drawing the lookout's
numbers earlier, which can move pinned days. Proposed as a hash of its own with the long days.

## 7. Rule 1's runs

All with the tree on the path (`freesail.__file__` printed), on 69428479, 28b04896, cb95f4c2
and dda7152a as named. Python 3.13 here.

- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree at
  6712ea9c, dda7152a, 7665bba4 and b9d03507.
- **The tests added or changed, and the files of the code changed, fast tier** (four workers):
  - the boat's and the naming files (`test_boat_hull`, `test_between_hulls`,
    `test_company_moved`, `test_ship_changed`, `test_boat_director`, `test_boat_towed`,
    `test_aboard_another`, `test_captive`, `test_boat_names`, `test_sail_keys_named`): 299
    passed on 66bb8647, after three of `test_company_moved` failed on 1234963d (the errand to the
    Fly named "the topsail schooner": mended by keeping her name where the order named her);
  - twenty-four more (the keys' four, the follow's, the quoted forms' four, the lookout, the
    console, the observer, the knowledge, the server, the ports, the director, the held work, the
    world orders, the practice lookout, the far hail, the brig, the replies placed, the outside
    door, the door that follows, the agent API): 514 passed and 1 failed on 1234963d, the boat
    sent to the brig bearing E pinned on "Lynx" in the words (mended old beside new, 69428479);
  - after 28b04896: the naming and boat files and the knowledge, 179 passed.
- **The slow tests of the code changed** (`--slow -m slow`, six workers, on 69428479): the 43
  files whose subject is the code changed (the doors and `tools.call`; the lookout and the names
  of sails; the boats and their errands; the save, the replay and the checkpoint; the server and
  the console): 166 passed and 1 failed, `test_knowledge`'s player aboard another ship in his own
  boat ("Pulling for the X": the same mend, 28b04896); after it that test passed, and the boat's
  eleven files' slow tests, 32, passed on 28b04896.
- **The cruise's twelve hours scanned** (the keys' slow test, nudge 287 (e)): 1 passed in
  1,248.5 s (20 min 49 s) on one worker, with another tree's tests running beside it.
- **The browser's files** (rule 1, nudges 276 and 278), fast and slow, four workers, on
  28b04896: `tests/test_ship_gl.py`, `tests/test_harbour.py` and `tests/test_page_keys.py`, 120
  passed in 173 s.
- **The browser plans** (nudge 290's new rule 1), `tests/test_browser_probe.py --slow` on
  28b04896: 13 passed in 264 s, every plan met, `boat-and-visitor` among them.
- **Planted faults:** section 2 (the plan, old and new), section 4 (the guards) and section 1
  (the moved pins, old tree and new): each caught.
- **After the push check's failure (cb95f4c2, the pace's row), and on the last merge
  (dda7152a):**
  - the pace's, the doors' and the keys' files on cb95f4c2 (`test_crews`, `test_wardroom_doors`,
    `test_server`, `test_settings`, the keys' four, the follow's, truth 83): 150 passed, the
    cruise's twelve hours scanned among them (run because a node was named);
  - truth 89's plants on cb95f4c2: the pace's `vessel` left out, the table's left out, and the
    old test on the mend, each failed as section 4 says;
  - the trunk's new and changed files on dda7152a (`test_extra_stores`,
    `test_boarding_checkpoint`, `test_replies_placed`, `test_fight`, `test_checkpoint`,
    `test_replay`, truth 7-606) with `test_crews` and the keys' named, guards' and follow's
    files: 224 passed;
  - lint and format on the whole tree at dda7152a pass;
  - the browser's files, fast and slow (`test_ship_gl`, `test_harbour`, `test_page_keys`), on
    dda7152a: 120 passed in 129 s;
  - the browser plans, `tests/test_browser_probe.py --slow`, on dda7152a: 13 passed in 236 s,
    every plan met, `boat-and-visitor` among them.
- **Not run here:** the fast tier whole (the push check's), and the slow tests that reach the
  changed code only through a saved game or a sighted sail in passing (the nightly run's).
- **Carried fault 146:** truth 7-284 on Python 3.13, a count on the trunk now; not among the
  files run here.
- **On b9d03507** (the primer's two lines since dda7152a, and records): every test file that reads
  the primer's text or its list, `test_in_world`, `test_primer` and `test_grammar_book`, passed
  here before the push.
- **The check on b9d03507 is green** (run 50897663591, Linux; three shards):

| Shard | Passed | Skipped | Expected to fail | Time |
|---|---|---|---|---|
| 0 | 3,239 | 16 | 1 | 44 min 34 s |
| 1 | 4,500 | 16 | 0 | 35 min 30 s |
| 2 | 3,350 | 7 | 0 | 1 h 7 min 50 s |

  - **It was dispatched by hand, not by the push:** the last two pushes changed documents alone, and
    `ci.yml` passes over a push of documents (`paths-ignore`), so nothing ran on them. The workflow
    and its three shards are the push's own; the Windows job was left out, as on a push.
  - It was let run to its end.

## 7a. Why the two earlier checks were red

Read from the checks' own logs.

| Check | Hash | Shard | Test that failed | Cause | Mended |
|---|---|---|---|---|---|
| 50412220904, 18 December | 6712ea9c | 0 | `test_in_world.py::test_the_primer_is_in_world[20-the-director.md]` | my line on `follow` said "the owner's word of December 2026": a primer names no owner and no such date | a3d6ebf9 |
| the same | the same | 0 | `test_in_world.py::test_the_primer_is_in_world[26-the-boat.md]` | the same words in the boat's chapter | a3d6ebf9 |
| the same | the same | 1 | `test_crews.py::test_truth_89_a_fake_captain_on_another_ship_keeps_her_through_the_doors_across_the_switch` | the stations table's row for another ship is keyed now (nudge 287, (a)), and the truth looked for it by her name; the pace's row of the same station still named her | cb95f4c2: that row keyed too, and the truth finds both by her key |
| 50421463780, 19 December | dda7152a | 1 | `test_in_world.py::...[26-the-boat.md]` | as above, not yet mended | a3d6ebf9 |
| the same | the same | 2 | `test_in_world.py::...[20-the-director.md]` | as above, not yet mended | a3d6ebf9 |

- **What changed, so that they pass now:** the two lines say it in the world's words ("in play it
  is the director's alone"), and the pace's row carries the ship's id for the door to key. No test
  was loosened: `test_in_world.py` is untouched; truth 89 asks what it did, by her key where it
  asked by her name, and fails with either row's id left out (section 4).
- **What I do otherwise since:** a document I touch is a file I touch, and every test that reads it
  is run before a push; and each shard of a red check is read before the next push.

## 8. Readers

**My own independent reader counts as one (nudge 284);** the keys touch the save, the shared
core, and mend tests, so a second is the lead's. It read b54ef6d0 against the eight claims with
scripts of its own, the tree unchanged, and ran the plan headless (met).

**Mended on its word (1234963d), each with a test that fails on b54ef6d0:**
- **Finding 3 (must): the boat's errand named her.** `send the boat to the brig with the master`
  served "The launch away for the X", "alongside the X", "Mr Harvey went aboard the X", and the
  reading `the boat` "away to the X". Now as the deck makes her out, through the whole errand, and
  the boarding line in the log of the deck he left likewise.
- **Finding 4 (must):** `come alongside` a brig with no captain of her own was refused in the
  owner's words ("Nancy has no captain of her own to be seated for ..."). Now: "The merchant brig
  has no captain of her own to receive a visitor; there is no going aboard her."
- **Finding 6 (should):** the harbour's launcher took `--follow` and dropped it. It passes it.
- **Finding 7 (may):** a name had was matched inside a word (the Ant in "a merchant brig"). A
  whole word now.
- **Finding 8 (may):** a ship given the player would have been named to another hull's station.
  His own decks alone now.
- **Finding 9 (may):** `where am I` said "pulling for the ship" while she pulled for the brig; the
  console's help still taught `follow "the ship"`. Both mended.

**Not mended, for the lead to rule:**
- **Findings 1 and 2 (musts by its measure): the door's refusal can still be told from the
  game's in many order shapes.** The door finds the name or id anywhere in the line and answers
  in the lookout's words for that word alone; each order shape answers an unknown name its own
  way. Its comparisons, a real name not had against "Qwerty":
  - a bare name: the door's refusal against "'qwerty' is not an order this ship understands";
  - `give chase to the X`: 'x' against 'to the qwerty';
  - sail words after the name: 'x' against 'qwerty on the starboard bow';
  - `hail the X: what ship is that`: the door's against "A hail is the lookout's ...";
  - `the bearing of the X`: a refusal against the reading "The bearing of the Qwerty: not in
    sight";
  - `send the boat to the X with the master`: refused, where the Q is taken as a shore errand;
  - `pull for the X`: the lookout's words against "No sail or shore answers to 'q'; say ...".
  What held: `chase the`, `make out the`, `the glass on the`, `come alongside the` (bare), and the
  private signal's two forms.
  This is the keys' design since nudge 253 (the door answers for the game), not this hash's; this
  hash narrows it (the quoted form, the signal's refusal, the boat's). Patching each shape's words
  would not close the class. **A road that would:** the door gives the game the order with the
  guessed word put out of reach (a made word of the same shape that nothing answers to), and
  serves the asker the game's own answer with his word put back, so that every shape answers as
  it does any unknown name, by construction. It would put that made word in the game's log and
  journal where the door now keeps the guess out of them (nudge 256's "a refused guess stays the
  asker's own"), so it is the lead's to rule before it is built.
- **Finding 5 (should): `world: follow "<ship>"` at the page's order line still follows.** It is
  the owner's world order, the director's own channel, typed at his page; kept as the director's,
  as the primer's chapter 20 now says. Its refusal for a ship not on the sea names every ship, as
  every owner's world order's refusal does: the owner's, who knows them.

**What it found held:** from the launch the brig is taken by her kind, her bearing and the side by
the wind, and over the whole pull no "X" nor her id was served until he was aboard her; `come
alongside` a name nothing answers to is refused in the lookout's words, as at the door; the hail's
fallback and the signal's refusal quote alike; `to leeward` and `to windward` chose right in two
scenes; the page's plain `follow`, the console and `/api/driver` refuse in words naming no ship;
a shared key gives neither; a mapping's keys are keyed, and the ':', '/' and '#' split mangles
nothing it found; the plan met.

## 9. Beside the keys: nudge 293, built in hash D for step 9's hash

Small, so built: `pkg-135-sea` at c418ff3e, pushed as a safe copy (its run cancelled), to go
in step 9's hash.
- **The view.** The coast's ask meets a heights tile it cannot read (a `ChartError` on its first
  read: damaged, or listed and not on the disk) and draws that tile's coast as the stand-in
  shore, never open sea: each block the coast reads lies within one tile, and a block not read
  is the chart's own land with no height built. The coast served carries the files' words, "The
  game's files want mending (a heights tile of layer 1s is damaged): the land's heights there
  could not be read, so that coast is drawn as a low, even stand-in shore.", naming the layer
  and not the tile, whose name is its corner in arc-seconds and so a place. The page says them
  once, on the panel's notice line, and not in the log.
- **The lookout.** She reads no heights tile in this tree: the chart's features and the coast's
  outline only; the coast view alone reads the heights. Her truth: a world made on a spoiled
  copy from the start raises the land line for line as on the whole chart, an hour off
  Cartagena. So nothing is hers to say; when her reading comes to the heights (step 14), the
  truth holds her to the outline there.
- **Truths:** two in `tests/test_coast_in_sight.py` and one in the browser's
  `tests/test_ship_gl_ships.py`, each on a copy of the chart with tiles spoiled by a byte
  flipped, never `data/`. Six plants, each caught: the ask's error not caught (it died); open sea
  where the tile is; the tile named in the words; the page not reading the words; the page saying
  them at each ask; the lookout reading the heights (it died).
- **Runs:** hash D's touched files, fast and slow (the coast, the payload, the ships' browser
  file, the heights): 100 passed.
- **The stand-in's two pictures** (nudges 292 and 293), on `pkg-135-sea` since a99e4512:
  `docs/design/pictures/package135-step7/s7-6-stand-in-close-in-by-day.webp` and
  `s7-7-stand-in-at-a-landfall.webp`. Off Cabo Tiñoso by day, the land beyond her, from low by
  her. Close in (two kilometres): the shore a low even band, the cape a plain rounded rise at its
  height, a shade hazier than built land. At a landfall's distance (fifteen kilometres): nothing
  of it shows, lost in the view's haze. My reading: close in it reads as a low coast with a
  headland; at a landfall the haze takes even the cape, which a lookout would still raise. Off
  Falmouth, where the reader saw a level grey band, every cell I was served was built land and
  none the stand-in; the reader's place and hour would tell whether the band was the stand-in.

# Package 135, the sails' keys named under stage 1, the painter's pictures keyed (report)

The pilot's builder, 18 December 2026, for the lead. Nudge 270 brought the owner's stage 1
(`docs/gates/README.md`, "What gates a merge, a night and a gate"). Under it the sails' keys
(carried fault 127) are named on rule 1:
- lint and format;
- the tests added or changed;
- the slow tests that test the code changed, named here with their outcomes;
- the push check (the fast tier on Linux) green on the named hash.

The keys' whole tiers on 2223ad9c, begun at 13:17, were stopped by nudge 270 after three of their
chunks, all passed: 526 and 1 xfailed, 278, and 351. The report below this one stands where this
one does not speak.

## In a line

**Named on rule 1 at 41f40619.**
- **The merge brought fault 127's leak back, in the pictures alone.** Step 2's painter, new to
  the keys, was handed the cutter's id in the seat's own snapshot. It is mended in the painter,
  and the door tests now follow the painter, old beside new.
- **Truth 45's two lockstep runs are given the same salt,** for the lead's ruling.
- **Rule 1:** lint, the tests added or changed, and the slow tests of the code changed pass. The
  one failure among the slow tests was truth 45 before its change. The push check on 41f40619
  is green: run 50336268431, three shards of three passed, shard 2 on the re-run of its failed
  job (its first attempt failed on truth 7-284's timing alone; section 3).
- **The keys touch the save and its replay:** the shared core, rule 5.

## 0. The hash

- **`pkg-135-sail-keys`, named at 41f40619.** From the last report (991f09fc):
  - **17efcaac** merges the trunk at 6b9e70fc. Its one conflict was this report, resolved with
    the keys' report first and the trunk's after it, each whole.
  - **4901267c** keys the painter's picture to the seat's hull (section 1).
  - **0986c65c** gives truth 45's two lockstep runs the same salt (section 2).
  - **c5961229** merges the trunk at a81069e7: documents alone (stage 1 with its guard).
  - **41f40619** merges the trunk at ec2e685f as the last act: carried fault 139 mended, and
    package 138's replay (a saved game with stations aboard replays to its end). Its push check
    was the reason: c5961229's failed on fault 139's two picture tests alone, in the fault's own
    words, on a hash that touches the painter. Two conflicts:
    - `freesail/core/replay.py`: the keys' salt and package 138's replay marks are both set where
      the World is made, the salt first; neither reads the other.
    - this report, the keys' first and the trunk's after it, each whole.
  - This report is the commit after it.
- **The trunk since b12bf5b1** brought:
  - package 135's step 2 whole, with its pass: the server's own painter;
  - the coast as drawn;
  - the polacre, package 134's road, and carried fault 139;
  - the heights' tiles out of the rules' fingerprint;
  - the gate guide and stage 1.
- **The rules' fingerprint** (`core.world.fingerprint_of`, each hash's by its own function):

| Hash | What it is | Fingerprint |
|---|---|---|
| 41f40619 | the keys, named | 56145323bea3f5a8 |
| ec2e685f | the trunk | a3c79b7604abee38 |
| 4901267c | the keys' painter mend, with the trunk at 6b9e70fc | 490c175a9d646520 |
| 17efcaac | the keys with the trunk at 6b9e70fc | c3fc2ee7b6f7be91 |
| 6b9e70fc | the trunk then | 4500447425947e23 |
| 991f09fc | the keys' last report | 77f2f37f4d1ec6fa |

## 1. What met: step 2's painter, and fault 127 in the pictures

- **The keys keyed every snapshot at the driver** (`Driver.snapshot`, `Driver.served`), and the
  page drew a model's pictures from it.
- **Since step 2 the server's own painter draws them,** from a snapshot it builds itself under
  the seat's hull (`Painter.paint_for`). That snapshot never passed the door.
- **So the merge brought the leak back, in the pictures alone.** The French cutter, raised and not
  made out, was handed to the painter's page by her id, in the lookout's items:
  `snapshot.lookout.items[].id` was `sail:ship-1`.
- **Mended at the cause,** in `freesail/ui/painter.py`: the seat's snapshot is served by
  `sail_keys.served` under its own hull, as `tools.call` serves every other answer. The director
  keeps the true ids, as there.
- **The tests follow the painter** (`tests/test_sail_keys_doors.py`). They were written when a
  page drew the pictures: a fake page answered the socket's picture message, and the Chromium
  test read what the player's page drew. Neither happens since step 2, and on the merged tree
  three tests failed and none of them could see the painter.
  - **The API door and the desktop app's MCP door** give the painter a stand-in canvas
    (`messages_api.Canvas`, as the trunk's own tests do). Every request it is handed is scanned
    with the rest: the view, and the snapshot and drawing the picture is drawn from.
  - **The Chromium test draws with the server's own painter.** Its page is given the
    drawn-strings script before any script of its own runs, and what it drew is read in the
    painter's own thread after each picture. The scan holds every string it drew, everything it
    was handed, and the tools' words; the cutter's label, in the lookout's words, is among what
    it drew.
- **Old beside new.** On the merged tree with the painter as it was, the three picture tests fail
  on the cutter's id in the snapshot handed to the painter. With the mend all three pass.
- `freesail/ui/painter.py` is step 2's file, outside the keys' row as first cut. The keys' rule
  cannot hold without it since step 2, so it is changed and named here.

## 2. Truth 45: two lockstep runs, two salts

- **Found by the slow tests of the changed code** (section 3). Truth 45 holds that two lockstep
  runs with the same fake and seed give the same save, compared whole (`a.save() == b.save()`).
- **A game's salt is drawn at random,** outside the rules' random numbers, and kept in its save:
  the lead's rule of nudge 253. So the two runs drew two salts, and their saves differed by it
  alone (`sail_salt`). Truth 45 is the one test that sets two games' whole saves side by side.
- **The salt is an input to a run, as its seed is.** The lockstep runs are given the same one
  (`LOCKSTEP_SALT`, `tests/test_agents.py`). The save is still compared whole.
- **Planted:** a value drawn outside the rules' numbers, added to the save, is caught by the test
  as changed, by its own key (`noise`). Unplanted, the test passes.
- **For the lead's ruling:** the other way is a salt drawn from the seed. Then two lockstep runs
  agree untouched, but anyone holding a scenario's seed and the source could work a key back to
  an id. I kept the lead's rule and changed the test's inputs.
- `tests/test_agents.py` is outside the keys' row; its meaning changes in its inputs, so rule 5
  of the gate guide may count it as shared core with the save (section 4).

## 3. Rule 1's runs

All with the tree on the path (`freesail.__file__` printed), four workers unless named, beside
step 3's run.

- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree, at
  17efcaac and at c5961229.
- **The tests added or changed:**
  - `tests/test_sail_keys.py` and `tests/test_sail_keys_doors.py` on 4901267c, on one worker: 11
    passed. The twelfth, the cruise's twelve hours scanned (slow), was run apart: 1 passed in 23
    minutes 28 seconds.
  - The three picture tests, old beside new: on the merged tree with the painter as it was, all
    three fail on the cutter's id handed to the painter; with the mend all three pass.
  - `tests/test_agents.py` whole, fast and slow, on 0986c65c: 109 passed and 1 xfailed (decision
    60's, the trunk's own).
- **The slow tests that test the code changed, on 4901267c,** file by file (`--slow -m slow`).
  They are those whose subject is the code changed: the doors and `tools.call`; the sails' names
  and the lookout; the save, the replay and the checkpoint; the server. 143 tests, 142 passed; the
  one failure was truth 45 (section 2), whose file then passed whole on 0986c65c.

| File | Slow tests | Passed |
|---|---|---|
| `tests/test_agent_api.py` | 6 | 6 |
| `tests/test_agents.py` | 15 | 14 (truth 45 failed) |
| `tests/test_mcp_server.py` | 6 | 6 |
| `tests/test_local_runner.py` | 1 | 1 |
| `tests/test_python_api.py` | 5 | 5 |
| `tests/test_door_follows.py` | 3 | 3 |
| `tests/test_director.py` | 3 | 3 |
| `tests/test_observer.py` | 1 | 1 |
| `tests/test_painter.py` | 3 | 3 |
| `tests/test_tell.py` | 3 | 3 |
| `tests/test_sail_keys.py` | 1 | 1 |
| `tests/test_sail_by_name.py` | 1 | 1 |
| `tests/test_friend_and_foe_136.py` | 49 | 49 |
| `tests/test_far_hail.py` | 2 | 2 |
| `tests/test_rig_words.py` | 1 | 1 |
| `tests/test_knowledge.py` | 19 | 19 |
| `tests/test_replay.py` | 2 | 2 |
| `tests/test_checkpoint.py` | 9 | 9 |
| `tests/test_weigh_signals_checkpoint.py` | 7 | 7 |
| `tests/test_server.py` | 2 | 2 |
| `tests/test_view_payload.py` | 4 | 4 |

- **The collected ids, before and after** (rule 6, a test mended in its own file): the same six in
  `tests/test_sail_keys_doors.py` (991f09fc and c5961229), and the same 110 in
  `tests/test_agents.py` (the trunk at 6b9e70fc and c5961229).
- **Not run:** the slow tests that reach the changed code only through a saved game or a sighted
  sail in passing (some 660 more, the known truths' among them); by rule 1 they are the nightly
  run's.
- **The push check (the fast tier on Linux):** on c5961229 it failed in one shard of three, on
  fault 139's two picture tests alone (2 failed, 4,082 passed). On 41f40619, with fault 139's mend
  merged: green, run 50336268431, attempt 2:
  - shards 0 and 1 passed at the first attempt: 3,588 passed, 26 skipped, 1 xfailed; and 3,352
    passed, 6 skipped;
  - shard 2's first attempt failed on one test of 4,049, truth 7-284 (the blend adds a
    membership and not a gauge), on its timing by the machine's clock: 0.0173 s against 0.0130 s.
    That is the trunk's own test at ec2e685f, which the keys don't touch. Alone here it passed
    three times of three. The failed job, re-run (attempt 2), passed: 4,049 passed, 6 skipped.
  - Truth 7-284 on Python 3.13, here, is carried fault 146 (nudge 278), in its later,
    counted version; the keys' tree has the timed version, which passes here.
- **The browser's files (carried fault 145; the lead's nudges 276 and 278):** the keys change what
  the page and the painter are served. The cloud's fast tier has no browser, so its three files
  were run here, where one is, on 41f40619, fast and slow, four workers, none skipped:
  - `tests/test_ship_gl.py` and `tests/test_harbour.py`: 98 passed;
  - `tests/test_page_keys.py`: 9 passed.
- **What the last merge touches, on 41f40619:** lint and format pass on the whole tree. Nine files,
  fast and slow, four workers: the keys' two (the cruise's scan aside, run above), the replay, the
  checkpoint, package 138's replies placed, the weighing signals' checkpoint, fault 139's pictures
  and painter, and the agents'. 222 tests: 221 passed, 1 xfailed (decision 60's).
- **Before nudge 270,** the keys' whole tiers on 2223ad9c ran three chunks of the fast tier, all
  passed: 526 and 1 xfailed, 278, and 351.


## 4. The shared core (rule 5 of the gate guide)

The keys touch the save and its replay (`World._save` writes the salt, `replay.build_world` reads
it), and the lookout's record of a sail's raisings, which is the world's shared state. By rule 5
they touch the shared core, and the cloud's whole run on the staged tree is the lead's before the
merge.

## 5. Files

- `freesail/ui/painter.py`: the seat's snapshot served by its keys.
- `tests/test_sail_keys_doors.py`: the picture tests follow the painter.
- `tests/test_agents.py`: truth 45's lockstep runs given the same salt.
- This report, at the head of `docs/design/Report-Package135.md`.
- The merge brings the trunk's files as git merged them.

# Package 135, the sails' keys: carried fault 127 mended at the door (report)

The pilot's builder, 17 December 2026, for the lead. The brief is the lead's nudge 253 (trunk
b2ac0e8d), as the coordinating session passed it on: a strange sail's id served before she is
made out (the finding of 2e40dff8), mended at the door in a small hash of its own before hash C,
with the lead's rule that a key carries exactly what the deck knows of a sail, and no more.

## In a line

**Built and measured; the six tests pass; no pinned long day moves.** Nudge 256's two asks are
shown: every door a person or a model has, each with its test of the scan and the refusal
(section 6), and the chart's and the ship's view's labels scanned in a real page (section 7);
fault 129 is measured (section 5). **The doors' tests found two gaps, both mended at the door:
the console had no door, and the page's refusal of a guess differed from the game's in its
fields.** Its tiers are owed, after hash B's.

## 0. The hash and the gate

- **The hash:** 9e44008c (the code) on `pkg-135-sail-keys`, cut from the trunk at c175ec2a.
  As its last act (the lead's nudge 254), the trunk at b12bf5b1 is merged in (9320c78e):
  documents alone, five files under `docs/`, so nothing of the code to run again. This report
  was the commit after it (f764afe0).
- **Nudge 256's commit** (dc9a41fb): the console's door, the refusal in the game's own fields,
  and the doors' tests (`tests/test_sail_keys_doors.py`, new). This report's update is the
  commit after it.
- **The rules' fingerprint** (`core.world.fingerprint_of`): 96d392e93f19597c on the trunk,
  b953f2d842d5d4ce at 9e44008c (the lookout's record of a sail's raisings, and the save's
  field), 77f2f37f4d1ec6fa at dc9a41fb (every file of the game's code is in it: the door's
  three files and the console's, on the door's road alone; nothing the engine runs). Nothing
  under `data/` changes.
- **The salt's touch, for package 138 at the save's seam** (each line new; nothing moved):
  - `freesail/core/world.py`, `World._save`: the import of `salt_of` at its head, and one entry
    of the save's dict, `"sail_salt": salt_of(self)`, first after `"format"`, with its comment.
  - `freesail/core/replay.py`, `build_world`: two lines after `World(...)`, the save's salt put
    on the World where the save has one.
  - The checkpoint holds the salt with the World's own state (the root World's `__dict__`), with
    no line of its own.
- **Both tiers:** owed, queued behind step 2's (in their last stage now), step 3's and hash B's.

## 1. The rule as built (`freesail/api/sail_keys.py`)

- **A key** is `sail-` and eight hex digits of a keyed hash (HMAC-SHA-256) of the game's salt,
  the observing hull, the vessel and the tick her present sighting began. The game's own log,
  the director and the engine keep each vessel's id.
- **The salt** is drawn at random (`secrets`, outside the rules' random numbers) when it is first
  wanted, kept on the game's root World: written in its save, read again by its replay, carried
  by its checkpoint. A save without one is given one at its loading, and its next save keeps it.
  Tests set it.
- **Per observer.** The observing hull is the one the World follows for the page (the player's
  person's), a crewed hull's own for a station aboard her: two hulls hold different keys for one
  sail.
- **Per sighting: the lookout has no reckoning that a sail raised again is the same.** It forgets
  a lost sail wholly, her level made out, her words and her name ("a sail lost in the night is a
  stranger at dawn", package 95). So the plain rule: a new key each time she is raised after
  being lost, the same key while she is held in sight, and her name is her continuity once she is
  known by it. `freesail/world/lookout.py` gives the door that sighting and nothing else: it keeps
  the tick each sail was raised (`_sail_raised`, in its own state, so a checkpoint and a replay
  have it), and answers which sighting holds a tick (`Lookout.sighting`). A log line is served
  under the key of the sighting it was written in.

## 2. Where it is served

- **To the page** (`freesail/ui/server.py`): the driver's snapshot, every message it sends a page
  (each event and roll-up by its own tick), the hello's log and `/api/log`. A string that is a
  vessel's id, a token of one (`sail:lark`), and a mapping's key that is one, are served as her
  key; the game's value is not changed.
- **To every station but the director** (`freesail/agents/tools.py`, `call`): every tool's
  result through the same door. The stations' readings and log were words already on the trunk
  (the scan found no id in them before the mend); the door holds them all the same, so that a
  field added later cannot leak unseen.
- **The client** takes the key where it took the id: the chart's bearings of a sail are kept by
  it (`client/map.js`, unchanged), and no page sends a sail's id back.

## 3. What comes back

- **An order given at the page, at the console or by a station** (`door_order`, before the game
  is given it):
  - a key the door served is taken and put into words that the game's own search finds her by, or
    the order is refused where none do (since nudge 300: this file's first report, sections 1 and
    2);
  - a vessel's id, or a name the deck has not had, standing where the order takes a sail's name, is
    refused in the lookout's own words for a sail nothing answers to: measured, "chase ship-1" (her
    id) and "chase Renard" (her name, not made out) are answered word for word as "chase ship-99"
    is: "Order not carried out ('chase ship-1'): Nothing in sight answers to 'ship 1'; the
    strangers: a cutter on the larboard quarter, ...". On the trunk both gave chase. The refusal is
    sent with the game's own fields (`sail_keys.refused`, as `World.submit` makes its refusal: the
    actor, the data of the order and the reason, the stamp), printed at the console as the game's
    line is, and followed at the page by the snapshot that follows any order.
- **A name the deck has** passes: the lookout knows her by it, or her own words made out say it
  (a pilot's cutter made out is her port's), or she is a consort of the ship.

## 4. The measures

- **The scan (test 1).** Passed on the hash: nothing found in the twelve hours, page or station.
  Before the mend, the same scan on the trunk finds at 4,620 `lark` in the snapshot's `strangers`
  and `lookout` items, in the data of the lookout's line sent to the page, and in the hello's log;
  after it, nothing, page or station.
- **Every pinned long day, the trunk beside the hash:** the sixteen tests of the pinned long days
  (the gates' days and passages, the captains' trials, truths 77 and 78, and the squadron files'
  days) run whole on the trunk (c175ec2a) and here, every log written out line by line with its
  data: all sixteen pass on both, and each of their twenty logs is the same on both, line for line.
  No pin moves, and `docs/dev/TuningNotes.md` is not touched.

## 5. The limits of a mend at the door alone, as the lead ruled them (nudge 256)

1. **The game's own lookout names a sail in sight by her id and her own name, by design**
   (package 95, `Lookout._names_of`: "her own (the scenario's ships and the consorts are named
   so) and her id"), and `Vessels.find` reads both. The door reads an order's words before the
   game does and refuses there. **Left as it is:** the rules captains may know what the game
   knows.
2. **A refusal at the door is said to the asker alone,** not written in the log or the journal:
   a game's replay gives its orders to the game without the door, and a line the door wrote
   would part the replay from the play. The game's own refusal of an unknown name is in the log;
   a station that reads its log after a refused guess finds no line for it. **Left as it is:** a
   refused guess stays the asker's own. Since nudge 256 the refusal itself is the game's in every
   field it is sent with (section 3).
3. **Fault 129: a hull sailing in the far shape keeps no look,** so the door has no deck's
   knowledge to judge a name by there: a name given at her station goes to the game as before
   (her id does not). `tests/test_far_hail.py`'s hail between two far hulls by name stands so.
   **What such a station learns by trying names, measured** (`test_far_hail.py`'s world: the
   brig Anna in the far shape with a station seated, the cutter Bess a cable off, the brig Dart
   twenty-five miles due south, and a name no ship bears, the Zephyr; twenty-three orders that
   take a ship's name, each given with the Dart and with the Zephyr):
   - **That a ship of that name exists, anywhere in the world.** Three orders answer a real
     name otherwise than a made-up one: `hail the Dart` ("She is beyond hail, 248.9 cables off;
     within four cables she may be spoken by the trumpet", where the Zephyr's is the hail's
     usage), and `send the boat to the Dart` and `send a boat to the Dart` ("The Dart is eight
     leagues and a half off, beyond a boat's pull (1 mile); close her first", where the Zephyr's
     is "She is not in port; there is no shore within a boat's pull").
   - **Her true distance:** to a tenth of a cable by the hail, in leagues and halves by the boat,
     wherever she is.
   - **Not her bearing, in any one answer:** the other twenty orders (chase, bear down on, steer
     for, close, follow, speak, board, engage, fire on, look at, where is, what is the bearing
     of, run alongside, heave to near, make the signal to close to, keep station on, make the
     private signal to, show our colours to, come alongside, lay us alongside) answer the Dart
     and the Zephyr word for word, and her readings and state never name her. But her distance
     asked again from a second place of the hull's own gives her bearing but for its mirror,
     and from a third, her place.
   - **Within four cables, more:** the hail by her name is made and answered as at full detail:
     "The Bess of Plymouth, from Plymouth for Falmouth, in ballast" (her name, port, voyage and
     lading); and the boat's order goes on to ask with whom.
   - **The cause:** a far hull's hail and boat find a ship by her name in the whole world
     (`Vessels.find`), where a near hull's find her among the sails her lookout has; a far hull
     keeps no look to judge by.
4. **Kept with their ids, by their nature:** the save the page downloads (the game's own record,
   which its replay needs), and the director's log when the player reveals it. **Right as it
   is.**

## 6. Every door (nudge 256 (a))

Each door a person or a model has, with its test in `tests/test_sail_keys_doors.py` (new). The
scene: the frigate south of the Lizard and a French cutter six cables off, raised by the
lookout and not made out by name (the Renard); a model's station the captain's, which gives
orders. The scan holds every string served against every vessel's id and every name the deck
has not had, and each test shows the cutter is in what it scanned. A model's own words are left
out of its scan: its replies, and its orders echoed in their answers, which the refusal reads.
The refusal: `chase <her id>` and `chase Renard` answered word for word, and field for field
where the door has fields, as `chase ship-99` (a name nothing answers to); `chase <her key>`
gives chase.

| Door | Its test | Scanned | The refusal read from |
| --- | --- | --- | --- |
| The page | `test_the_page_door_serves_keys_and_refuses_her_id_as_any_unknown_name` | the socket's hello; every message the driver sends the page while the clock runs; `/api/state`; `/api/log`; the snapshot after each order | `/api/order`'s answer, and the event the socket carries after it (actor, data, stamp, kept), each followed by the same snapshot |
| The console | `test_the_console_door_prints_no_id_and_refuses_her_id_as_any_unknown_name` | every line printed while the clock runs, at `state` and at `log` | the line printed, stamp and all |
| The desktop app's MCP | `test_the_desktop_apps_mcp_door_serves_keys_and_refuses_her_id_as_any_unknown_name` | the brief and the seating; `readings`, `read_log`, `state`; the chart's and the ship's view's words; the page's requests for them | `submit_order`'s result |
| The API door | `test_the_api_door_serves_keys_and_refuses_her_id_as_any_unknown_name` | every request the door sent the model: the brief, the seating, the tools' list, every tool's result (as above, the pictures' words with them) | `submit_order`'s result |
| The local runner | `test_the_local_runner_serves_keys_and_refuses_her_id_as_any_unknown_name` | every request the runner sent the model: the brief, the seating, the tools' list, every tool's result | `submit_order`'s result |

`tests/test_sail_keys.py`'s first and fifth tests hold the page and a station through a day and
at the finding's ticks, as before.

**Two gaps the doors' tests found, both mended at the door (nothing of the game changes):**

- **The console had no door.** Its orders went to the game as given, so `chase ship-1` at the
  console gave chase. They pass `door_order` now, as the page's do. `freesail/ui/console.py` is a
  file nudge 253 did not name; the approved work cannot do without it, so it is named here.
- **The page's refusal of a guess differed from the game's in its fields:** the same words, but
  the actor "the player" where the game's is "captain", no data where the game's carries the
  order and the reason, and no snapshot after it. One helper (`sail_keys.refused`) now makes it
  as `World.submit` makes a refusal, for the page, the console and the stations.

## 7. The picture tools (nudge 256 (b))

On this hash the chart and the ship's view a model asks for are painted by the game's own page
(`client/app.js`, `paintFor`) from the snapshot the door served it, and returned with the tool's
words.

- **Their data** is the page's snapshot: in the page's scan (section 6) and in test 1's.
- **Their labels and annotations:** the chart labels each sail with the first clause of the
  lookout's words for her (`client/map.js`, `drawStrangers`), never her id or a name; the ship's
  view draws her own ship alone, captioned with her own name, the facing and the heel.
- **Shown in a real page:** the test
  `test_the_chart_and_the_ships_view_drawn_for_a_model_hold_no_id_in_labels_or_words` serves the
  game on a port and opens its page in Chromium, every string the page draws on a canvas
  (`fillText`, `strokeText`) and every drawing of the ship's view it serialises for a picture
  recorded; a station asks the chart at the harbour span and the ship's view through the MCP
  bridge. Every string drawn and every word the tools returned holds no id
  and no name not had, and the cutter is drawn, labelled "a cutter ...".
- **The request** the page is sent for a picture (its id, the view, the facing, the span) names
  no vessel: scanned in the MCP and API doors' tests.
- Hash C draws the other ships in the ship's view; its pictures come under this test when it
  takes this hash.

## 8. The tests (`tests/test_sail_keys.py`, new: nudge 253's six)

1. Nothing served to the page or a station holds a vessel's id or a name the deck has not had:
   the naval cruise at seed 7, its first twelve hours (the page each minute from 4,000 to 7,000
   and each ten minutes else; a station's readings, log and state each ten minutes and at 4,620
   and 6,600), every id and name in the world; at 4,620 the Lark a sail under her key. Slow.
2. The same key through a save and its replay, and a checkpoint; a save without a salt given
   one, kept by its next save.
3. Two observing hulls (the frigate and a merchant brig made a crewed hull) hold different keys
   for the one cutter in sight of both.
4. A brig lost and raised again comes with a new key, the same while held; the line of her loss
   keeps the key of the sighting it was written in.
5. Her id and her name not made out, in an order at the page and by a station, refused as an
   unknown name and kept out of the log; her key gives chase.
6. The director's truth names each ship by her own name with her true place, one not made out
   among them, and holds no key; the game's own log keeps her id.

And `tests/test_sail_keys_doors.py` (new): nudge 256's six, sections 6 and 7.

Run here at 9e44008c: the six (the five fast in 33 s); the fast tier of the files nearest the
door (the API door, the hulls, the captain, the checkpoint, the director, the far hail, friend
and foe, the harness, the lookout, the MCP server, the parity, the practice lookout, the replay,
the server and the payload): 268 passed, none failed, skipped or xfailed. At dc9a41fb, the
same fifteen files with the console's, the local runner's, the agents', the pictures' (in
Chromium), the knowledge's and both keys' files, twenty-two in all: 435 passed, and the trunk's
one strict xfail (`tests/test_agents.py`, decision 60's old rule kept for the record), none
failed or skipped.

## 9. Files

`freesail/api/sail_keys.py` (new), `freesail/ui/server.py`, `freesail/ui/console.py` (its door,
section 6), `freesail/agents/tools.py`, `freesail/world/lookout.py` (the sighting alone),
`freesail/core/world.py` and `freesail/core/replay.py` (the salt's lines, section 0),
`tests/test_sail_keys.py` and `tests/test_sail_keys_doors.py` (new), and this report. Step 6's
own keys come from this one place when hash C takes this hash.

# Carried fault 139: the reader's plants, and the upper bounds kept (report)

The pilot's builder, 18 December 2026, for the lead and the hash's reader, after nudge 269. The
reader's first question was the three bounds changed in `tests/test_painter.py`: plant each
against the old test and the new, to show that what each old bound caught is still caught. The
report below this one stands where this one does not speak.

## In a line

It was not all still caught. The first mend (86cc2d5e, in 3ac7eda5) dropped three upper bounds
and, with them, the three plants that only add time. The bounds are back, each far past the
machine's speed: the new test catches all seven plants the old one caught. Tests only. The hash
is this branch's head: the trunk merged at df12365a, last.

## 1. Planted, old beside new

Each fault was planted in the painter's canvas (`freesail/ui/painter.py`) by a scratch plugin,
not committed. The wedged page's test in `tests/test_painter.py` (`test_a_painters_page_that_...`)
was run against each plant three ways:
- **old:** on the trunk at 35bbd56f;
- **first mend:** as 3ac7eda5 named it;
- **now:** as this hash has it.

Unplanted, each passed: the new one three times of three.

| Planted | Old | First mend | Now |
|---|---|---|---|
| the page's own bound past the tool's wait (`PAGE_BOUND` 1.2) | caught: the wedged words | caught | caught |
| the page's own bound gone | caught: the wedged words | caught | caught |
| the tool answers 0.7 s after the page has failed it | caught: `< 1.0` | **missed** | caught: `< 3.0` |
| the tool waits a held page out | caught: the page's late picture | caught | caught |
| the wedged words 2.5 s after the tool's wait | caught: `< 3.0` | **missed** | caught: `< 3.0` |
| a wedged browser handed the next picture all the same | caught: the page's picture | caught | caught |
| every refusal after the wedge 0.3 s late | caught: `< 0.1` | **missed** | caught: `< 0.25` |

## 2. The three times now

- **A paint never resolved,** cut off by the page's own bound inside the tool's wait.
  - The tool's wait is now 3 s, so the page's bound is 2.4 s.
  - It asserts `2.3 <= t < 3.0`: 0.6 s past the page's bound, where the old had 0.2 s past
    0.8 s.
  - Measured 2.404 to 2.406 s. The overhead over the page's bound was up to 60 ms at a load of
    17 to 18 (section 3 of the report below): the margin is ten times that.
  - The test takes 1.6 s longer.
- **A page held three seconds,** refused after the tool's one second: `0.9 < t < 3.0` as before.
  - That is 2 s past its wait. Measured 1.000 to 1.003 s here, and up to 1.024 s at load 17 to
    18.
- **Every picture after the wedge,** refused at once.
  - No job reaches the page: its queue stays empty, a check the old test had not.
  - The refusal comes in under 0.25 s (it was 0.1 s). Measured 0.000 s here and at load 17 to 18.
- `docs/dev/TuningNotes.md`, "Carried fault 139", has the plants and the measures.

## 3. Runs

On 87643d2c, with its tree on the path:
- `tests/test_painter.py` and `tests/test_pictures.py`, fast and slow (`--slow`), four workers:
  12 passed.
- The plants (section 1).
- `ruff check` and `ruff format --check` pass.

Then the trunk merged at df12365a as the last act: package 147's heights' tiles out of the
rules' fingerprint (`freesail/core/world.py`), its tests, and the owner's notes. Nothing of it
meets this hash's files. On the merged tree:
- `tests/test_replay.py`, `tests/test_heights.py`, `tests/test_coast.py` and the two files above,
  fast and slow, four workers: 102 passed.
- The rules' fingerprint is the trunk's new stamp, 4500447425947e23: this hash moves nothing of
  it.

## 4. Step 3, and step 9's whole run (nudge 269 asked)

- **Step 3 stands merged on my branch, not yet named.**
  - It has merged this hash's first naming (3ac7eda5) and, with it, the trunk at 6943e905.
  - The station gale and Ushant under her lee were sailed again on it, old beside new. Both are
    the trunk's day with step 3's colours line, as at the last two merges.
  - The merchant passage's three pins, moved by both sides, are measured: 3153 lines, digest
    4ff726816de47480; the fake captain's 3765b77fc3728c71.
  - It takes this hash's second naming next, then the trunk, its own tests, and is named. That
    is today, under nudge 269's rules: lint and the tests it adds or touches.
- **Then A2 (step 3b), B, C and D,** each built on the last:
  - B's steps 4 and 5 and C's step 6 are built;
  - step 3b, step 7 and D's steps 8 and 9 are to build.
- **Step 9's whole run:** not before 20 December. I expect it on 21 December, said with the
  doubt a forecast of building three steps carries.

# Carried fault 139: the pictures test's wait for the door, a hash of its own (report)

The pilot's builder, 18 December 2026, for the lead. The orders are the lead's nudges 267 and 268,
as the coordinating session passed them on: fault 139's mend now, as a small hash of its own cut
from the trunk, ahead of step 3; test-only if it can be. It is test-only.

## In a line

Tests only. The painter draws its first chart and ship's view before the door's wait; the wait is a
tripwire of 120 s; a fixture per test stands the watcher down, passed or failed; and the wedged
page's three times are read by what they are. At a load of 17 to 18 on four cores the trunk failed
the two tests in two rounds of three, in the check's words, and the mend passed every round. The
hash is this branch's head: the trunk merged at 6943e905, last.

## 0. The hash

- **`pkg-135-f139`,** the name nudge 268 offered, so that it can be watched.
  - Cut from the trunk at 35bbd56f.
  - 86cc2d5e: the mend, `tests/test_pictures.py`, `tests/test_painter.py` and
    `docs/dev/TuningNotes.md`.
  - The commit after it: this report.
  - Then the trunk merged at 6943e905 as the last act: the gate guide's eleven lines
    (`docs/gates/README.md`), which no test reads. That merge is the hash named.
- **Nothing outside `tests/` and the docs.** The rules' fingerprint (`core.world.fingerprint_of`,
  on `freesail` and `data`) is the trunk's: 8d4500c7fc1b9113 on 35bbd56f and on 86cc2d5e.
  - The move nudge 268 saw, 8d4500c7 to aaaa3192, was the tree the first mend was written on:
    step 3's, merged with the trunk at a50438d5 (d868379e). Its code is step 3's: the sun served,
    her lights and her colours by the hour.
  - That first mend (8f04d44e, on d868379e) changed `tests/test_pictures.py` and the notes only,
    and was never pushed. This hash carries the same change to `tests/test_pictures.py`, with
    the tripwire raised to 120 s by the trunk's measures (section 1).
  - Step 3 will take this hash by merge, in place of its own copy.

## 1. The painter first, and the wait a tripwire: both

**How measured.** A scratch plugin (not committed) timed every wait by the machine's clock in
the three files, and the painter's own steps beneath them. Three rounds; in each the trunk
(35bbd56f) and the mend ran at once, four workers each, beside two runs of mine. Load is the load
average over five minutes, on four cores: 17 to 18 through all three.

- **The trunk failed as the check did, in two rounds of three:** the API door's test "did not
  get there in time", then the bridge's "No station is offered in this session". Its wait took
  29.6 to 39.2 s.
  - A wait that passes its bound runs on while the World's lock is held by a picture being drawn,
    so it measured more than its thirty seconds.
  - Inside it the painter's first picture took 9.5 to 16.0 s: its browser started and the game's
    chart sent to its page.
- **The painter is started first.** The module's `painter` fixture has the server's own painter
  draw the watcher's chart and ship's view, each held to a picture's floors, before any test's
  timed wait. There it took 9.3 to 15.3 s.
- **The wait is a tripwire, `DOOR_WAIT_S`, 120 s.**
  - With the painter first, the wait still took 16.8 to 27.1 s at this load. That is the door's
    own part, older than the seats' step:
    - the station's first turn after its consent;
    - the game's sample before its stand-by.
  - Earlier, on step 3's tree, the same plugin timed those two parts:
    - in one worker, 0.5 s and 4.2 s;
    - at a load of 13, 5.9 to 8.1 s and 4.6 to 5.4 s.
  - The lead's 16 to 19 s with six busy loops is the same part.
  - 120 s is 4.4 times the slowest wait measured, and 7.5 times the painter's slowest first
    picture (16.0 s).
  - The first mend's 90 s was set at a load of 13 to 14; at 17 to 18 it was only 3.3 times.
  - The failure keeps its words: "the door did not get there in time".
- **The mend passed every round:** 21 of 21 in the three files, three times.

## 2. The station stood down after each test: by a fixture per test on the module's game

- **Not in the module fixture's own teardown.** The shared game (`game`, module-scoped) tears
  down once, after the module's last test: too late for the second.
- **`watcher_free`, a fixture per test on the shared game:**
  - after each test, passed or failed, it stands the watcher down if the station is still held;
  - it joins the door's thread the test handed it (30 s, asserted; measured 0.0 s);
  - it asserts the station free.
  - The bridge's test's own `finally`, with the same stand-down, has gone into it: the rule is
    in one place.
- **Old beside new.** A scratch plugin cut the first test's wait to one second, so that it failed
  at the wait as on the cloud.
  - On the trunk the bridge's test then failed in the check's words: "No station is offered in
    this session: The station of the watcher is held by made-up-model-7, through the API door".
  - With the mend it passed, and the teardown raised nothing.

## 3. Every wait by the machine's clock in the three files, and the three bounds named

Measured at load 17 to 18, the trunk beside the mend, three rounds each. "Asserted" means the
test fails when the bound is passed. Lines are the hash's.

| Where | What it waits for | Bound | The trunk | The mend | Done |
|---|---|---|---|---|---|
| `test_pictures.py:118` | the game's server started on its port | 20 s, asserted | 0.49 to 1.13 s | 0.94 to 1.13 s | left |
| `test_pictures.py:127` | the server's thread at the module's end | 10 s, not asserted | 0.24 to 0.87 s | 0.31 to 0.59 s | left |
| `test_pictures.py:133`, `DOOR_WAIT_S` | the API door to its station's stand-by | 30 s, then 120 s, asserted | 29.6 to 39.2 s; failed twice | 16.8 to 27.1 s | the tripwire (1) |
| `test_pictures.py:197` (new) | the painter's first chart and ship's view, in the fixture | the painter's own (below) | 9.5 to 16.0 s for the chart, inside the wait | 9.3 to 15.3 s, and 0.9 to 1.5 s | before the wait (1) |
| `test_pictures.py:216` (new) | a door's thread after its stand-down | 30 s, asserted | (none) | 0.0 s | new (2) |
| `test_pictures.py:354` | the API door's thread after its stand-down | 30 s, asserted | 0.0 s, the round it passed | 0.0 s | left |
| `test_pictures.py:457` | the MCP bridge's four calls in their thread | 90 s, asserted | up to 0.98 s | 1.02 to 1.88 s | left |
| `test_pictures.py:433` | the bridge's `wait=5.0`, a held call's wait for a turn | 5 s | not reached: no call of the script is held | | left |
| `test_pictures.py:341` | the door's `poll_wait=0.5` | a poll's interval, no bound | | | left |
| `test_painter.py:381` | the real painter's two hulls' pictures, through the desk | the painter's own (below) | first 7.3 to 8.4 s, later at most 1.20 s | first 6.8 to 7.5 s, later at most 0.88 s | left |
| `test_painter.py:413` | the real painter closed, its thread joined | 10 s, not asserted | 0.16 to 0.30 s | 0.10 to 0.27 s | left |
| `test_painter.py:526` | the stand-in page's first picture, its browser started | 5 s, and 30 s for the start | 3.3 to 5.4 s | 3.4 to 4.5 s | left |
| `test_painter.py:537` | a paint that never resolves, cut off by the page's bound (0.8 s of the tool's 1 s) | was `< 1.0`; now `>= 0.75` | 0.808 to 0.827 s | 0.81 to 0.86 s | read by what it is |
| `test_painter.py:548` | a page held three seconds, refused after the tool's 1 s | was `0.9 < t < 3.0`; now `> 0.9` | 1.000 to 1.024 s | 1.004 to 1.024 s | read by what it is |
| `test_painter.py:552` | every picture after the wedge, refused at once | was `< 0.1`; now no job reaches the page, and `< 1.0` | 0.000 s | 0.000 s | read by what it is |
| `test_painter.py:555` | the stand-in canvas closed, its thread joined | 10 s, not asserted | 1.97 to 2.20 s | 2.03 to 2.16 s | left |

**The painter's own bounds, which these tests reach** (`freesail/ui/painter.py` and
`freesail/agents/pictures.py`; the engine's, not the tests'):

| Bound | What it bounds | The trunk | The mend |
|---|---|---|---|
| `START_WAIT_S`, 30 s | its browser started and its page ready | 3.3 to 9.1 s | 3.4 to 8.3 s |
| the same, 30 s | the game's chart sent to the page, once a game | 3.3 to 7.7 s | 2.9 to 6.7 s |
| `PAINT_WAIT_S`, 5 s | each later picture | at most 1.20 s | at most 1.49 s |

- **`tests/test_view_payload.py` holds no wait by the machine's clock.** Its client is the
  in-process test client: no thread, no browser, no clock.
- **The three bounds the other reader named are read by what they are.** Each upper bound is
  carried by the words, which the test already asserts:
  - a tool's wait that ran out says the wedged words, not the page's failure;
  - a tool that waited out the page's held thread would hand back the page's late picture.
  - So the hang asserts that the page's own bound ran (`>= 0.75`), and the wedge that the tool's
    whole second was waited (`> 0.9`).
  - "At once" asserts that no job reached the page (its queue stays empty), and under a fifth of
    the five seconds it would wait.
  - None is loosened: each claim is held by what makes it true, and not by how fast the machine
    is. Over their own seconds, the old bounds measured up to 60 ms.
- **One to weigh, the engine's and not the tests':** `PAINT_WAIT_S`, five seconds for each later
  picture.
  - At load 17 to 18 the slowest picture took 1.49 s: the fixture's ship's view, the first after
    the chart.
  - A picture past it marks the browser wedged for the server's life (nudge 258).
  - It is left; it has not been met here.
- The painter's start and chart are left: their slowest, 9.1 s and 7.7 s, are under a third of
  their thirty seconds.

## 4. Runs on the hash

All on 86cc2d5e, with its tree on the path (`freesail.__file__` printed), four workers, beside
step 3's and hash B's slow runs.

| Run | Tests | Result |
|---|---|---|
| the three files and `tests/test_ship_gl.py` (which takes the pictures test's game), fast and slow (`--slow`) | 67 | 67 passed |
| every test that opens Chromium (`--slow`) | 80 | 80 passed |
| the three files, three rounds beside the trunk (section 1) | 21 each | 21 passed, each round |
| the pictures test with its first wait cut to one second (section 2) | 2 | the first failed as cut; the bridge's passed |

- `ruff check` and `ruff format --check` pass on both test files.
- No harbour or browser test of the base failed on a tree with these files. The trunk's own two
  pictures tests failed beside it, under the same load (section 1).

## 5. Files

- `tests/test_pictures.py`: the `painter` fixture's first pictures, `DOOR_WAIT_S`, the
  `watcher_free` fixture, and the bridge's test's stand-down moved into it.
- `tests/test_painter.py`: the wedged page's three times, read by what they are.
- `docs/dev/TuningNotes.md`: "Carried fault 139", old beside new.
- This report, at the head of `docs/design/Report-Package135.md`.
- The trunk's merge brings `docs/gates/README.md` alone.

## 6. Step 3, where it stands (nudge 265 asked)

- **Its tiers finished** at 06:00 on 7fc11fc6, before nudge 265; its own report will give them.
- **Merged with the trunk at a50438d5 (d868379e, not yet pushed).**
  - The station gale and Ushant under her lee were sailed again, old beside new: no pin moved.
  - The run of what that merge could touch is nearly done: the fast part, 90 files, 3,847
    passed, 1 xfailed (decision 60's).
- **Its own test, the same kind as this fault.** Its frame test asked for more than twenty frames
  drawn in four seconds, and drew 19 on that run. It is mended in step 3's own tree, in the same
  manner: four seconds and on until twenty-one frames, within a minute.
- **The trunk since (acaa7d02, now 35bbd56f) meets step 3 in three pins:** the merchant passage's
  lines and digest, and the fake captain's digest (`tests/test_known_truths.py`).
  - Step 3's colours by the hour and package 134's let-go both moved them.
  - Sailed on the trunk, on step 3 and on the merged tree: the merchant passage is 3151 lines on
    the trunk, 3146 on step 3 and 3153 merged. The fake captain is 3163, 3158 and 3165.
  - The digests and the lines' classes go in step 3's report.
- **Step 3 will merge this hash, then the trunk,** and run again what the merges touch: the
  polacre's and the road's tests, step 3's own, and the known truths.
  - That is some four to five hours on this machine as it is loaded.
  - It is to be named this evening, 18 December, unless the trunk moves under it again.

# Package 135, step 2 once more: a man in a boat is on neither ship (report)

The pilot's builder, 18 December 2026, for the lead. The brief is the lead's nudge 260 (trunk
e95f9e32), as the coordinating session passed it on: the mended hash 38b0d626 back for one narrow
case in the step's own two tools, the chart and the ship's view, for a man in a boat. The reports
below this one stand where it does not speak.

## In a line

**The hash named is 242df545:** the mend (48440051, one commit) with the trunk at e95f9e32 merged
in once. In a boat the chart's refusal hands over nothing of a chart, and the ship's view carries
no instrument's figure. A fast test of each, on the brig captain's passage both ways, fails on
38b0d626. On the hash named, the fast set, every test that opens Chromium and the sixteen
pinned-day tests pass (section 4).

## 0. The hash

- **242df545 on `pkg-135-seats`:** the merge of 48440051 (the mend, one commit on the branch's
  head 783a046d) with the trunk at e95f9e32 (package 144's trial and the checks trimmed among it).
  No conflict: `freesail/agents/remote.py` (package 144's trial flag, far from the painter's lines)
  and `tests/conftest.py` merged by git. This report is the commit after it.
- **The rules' fingerprint** (`core.world.fingerprint_of`): 7792743db812d78d on the mend,
  5305fcf2edfa5aa7 on the trunk, a4f34b0b752c6cc9 on the hash named.
- **The Windows check:** left to the lead's stage, which runs it now; not dispatched from here.
- **Files:** `freesail/agents/tools.py` (the two tools), `freesail/agents/pictures.py` (the seat
  in a boat), `freesail/ui/painter.py` (the request from a boat; the wedged painter's words),
  `client/painter.js` and `client/shipview.js` (the caption without a heel, and its record), and
  `tests/test_painter.py`.

## 1. The two tools in a boat

- **`chart` in a boat,** going or coming, answers in words alone: "The chart is in the cabin and
  the gunroom, and at the binnacle on deck; you are in the boat. It is kept aboard, and none is
  drawn in a boat." No picture, no readings. On 38b0d626 the refusal came with the readings the
  chart would have shown: the host's reckoning, her heading and her lookout's sails, his own brig
  among them.
- **`ship_view` from a boat** draws the ship whose boat he is in, his own going and the host
  coming, as a man in her boat sees her: her hull, spars, sails, colours, damage and her heel as
  drawn. Its caption names her and the side she is seen from, with no heel in degrees; no
  readings come beside it. The painter is told so by the request (`from_boat`), and the
  plain view leaves the heel out of its caption only where it is given none: the player's page
  is unchanged.
- **Carried, and said:** the ship's view is drawn from whatever side he asks, not from where his
  boat lies.
- **Not touched** (fault 133, for package 140): everything else served to a man in a boat or a
  visitor from a ship's deck (`readings`, `state`, `read_log`, "where am i").

## 2. The wedged painter's words

"The painter's browser stopped answering: a picture asked of it was not drawn in 5 seconds, and
none is drawn now until the game's server is started again". The server's one painter remembers
the wedge, so the game's server, not the game, must be started again; the tool adds its own ", so
there is no picture of ...", and the words now hold one "so".

## 3. The tests

- **`test_a_man_in_a_boat_is_handed_nothing_of_a_chart_and_no_instruments_figure`**, fast, twice:
  - going, in his own boat a minute after `send the boat to the Amazon with the captain`;
  - coming, made her visitor at once (`movement.put_aboard`) and in her boat a minute after
    `come aboard`.

  Each asserts the chart's words, and that no chart is asked of the painter. For the ship's view
  it asserts no readings, the boat's ship drawn and the request from a boat. About 1.9 s each in
  a warm worker. **Both fail on 38b0d626**, on the chart's readings.
- **The real painter's test** (slow, in Chromium) now draws the brig's ship's view from her deck
  and from her boat. From the boat the caption reads "X · viewed from the starboard beam" and no
  more; from the deck it carries her heel.
- **The boat's round trip** (slow) holds the same two answers in each boat.

## 4. The runs

Every run below had the tree on the path (`freesail.__file__` printed from it), beside step 3's
tiers on four workers.

- **On the mend (48440051):** `tests/test_painter.py` whole, with the between hulls', the
  knowledge's and the lists' files: 66 passed.
- **On the hash named (242df545):**
  - the fast set of step 2's pass (twenty-nine files: the knowledge's, the boats', the people's
    and the places', the harness's, the doors', the server's, the console's, the payload's, the
    lists', the downloads', the painter's and the between hulls'): 1,599 passed, and the trunk's
    one strict xfail;
  - every test that opens Chromium (78): passed;
  - the sixteen pinned-day tests: all pass at the trunk's own pins.
- **Before the mend, on 38b0d626:** both fast tests fail, on the chart's readings.

# Package 135, step 2's pass: a man in a boat, the painter's guard and its wedge (report)

The pilot's builder, 18 December 2026, for the lead. The brief is the lead's nudge 258 (trunk
7d51f29b), as the coordinating session passed it on: step 2, the seats (cb7b957c), back for one
pass, its three musts, its shoulds, and three things for this report. The reports below this one
stand where it does not speak.

## In a line

**Each must is built and tested.**
- **A man in a boat:** drawn no chart, going or coming; he is given the ship's view of the ship
  whose boat he is in.
- **The guard:** two hulls against the stand-in canvas, in the fast tier.
- **A wedged painter:** bounded in its page, and refused at once after its first wedge.

The shoulds are done; the browser's start stays under the World's lock, and why is in section 3.
**The mended hash is 38b0d626**: the pass (e8248068) with the trunk at 1e587c36 merged in.

## 0. The hash

- **38b0d626 on `pkg-135-seats`**, the mended hash. It is the merge of the pass, e8248068 (one
  commit on dbfe6bfb: step 2, its report and the trunk at 8315f4a3 merged in), with the trunk at
  1e587c36, the pass's last act.
  - One conflict, in `docs/dev/TuningNotes.md`, each side's sections kept whole, the trunk's
    first.
  - `tests/conftest.py` was merged by git, each side's own entries.
  - This report is the commit after it.
- **The rules' fingerprint** (`core.world.fingerprint_of`; every file of the game's code is in
  it): bf9761e6f5d43ba0 on the pass, afa27a79f4368bbd on the trunk at 1e587c36, and
  295fc3a5cb5122e3 on the merged hash. Nothing under `data/` is the pass's.
- **Files:** `freesail/agents/harness.py` (a visitor's person in the host's boat),
  `freesail/world/knowledge.py` (no chart in a boat; "in the boat"), `freesail/agents/tools.py`
  (the chart's words and readings in a boat), `freesail/ui/painter.py` (the bound, the wedge, the
  words, the gate, a far hull's words), `freesail/agents/pictures.py` (the span's words),
  `freesail/ui/console.py` (its painter closed), `client/painter.html` (its policy),
  `tests/test_painter.py`, `tests/messages_api.py` (the stand-in's close counted) and
  `tests/conftest.py` (the boat's test in `SLOW_TESTS`).

## 1. A man in a boat (item 1)

**What he was drawn, measured** on cb7b957c with the brig's captain seated and rowed to the
Amazon and back (`tests/test_between_hulls.py`'s round trip):

| Where he is | His senses | The chart drawn | The ship's view drawn |
| --- | --- | --- | --- |
| in his own boat, going | in the boat (`boat`, `deck`) | his own ship's | his own ship |
| aboard the Amazon, her visitor | on her quarterdeck | hers | hers |
| in her boat, coming home | **on her quarterdeck** | hers | hers |
| home | on his quarterdeck | his own | his own |

**Two causes.**
1. **Coming home** his voice in the Amazon found nobody: a visitor's station is held by a person
   aboard her, and in her boat he is aboard no ship. So his station was read by its own place,
   her quarterdeck. Mended in the harness (`_line_person`): a visiting station that finds nobody
   is read by his own station at home, which stands bound to him (package 82). His senses in her
   boat are now the boat's.
2. **Going and coming,** the knowledge rule's boat (package 65) gives a man in a boat the
   deck's eyes ("within a boat's pull of her he sees what her deck does"). The chart is kept on
   deck (at the binnacle), so the deck's eyes put it in his hands.

**What he is drawn now** (the lead's lean, taken):
- **No chart in a boat,** whichever ship's boat it is, going or coming. The knowledge rule keeps
  the chart at her binnacle, in her cabin and her gunroom, and not in a boat (`thing_here`, one
  line for the chart alone). The tool answers in words, where it is and where he is ("you are in
  the boat", where it said "aboard"), with the readings the chart would have shown.
- **The ship's view** is the knowledge rule's, as it stood: "she is seen from the deck or the
  boat". He is drawn the ship whose boat he is in: his own going, the host coming home. That is
  what a man in a boat sees beside him; nothing else is drawn for him.
- **The rest of the rule I leave as it was,** and say so: in a boat the log, the standing orders
  and the books stay to hand by the deck's eyes, as package 65 has them; the readings the tool
  gives are the knowledge rule's. Narrowing those is the lead's to rule, and it would move what a
  station reads in a boat.
- **No pin moves.** The new words reach only a man in a boat. The sixteen pinned-day tests pass
  on the merged hash at the trunk's own pins (section 6), and nothing in `docs/dev/TuningNotes.md`
  is the pass's.

**The test** (`test_a_man_in_a_boat_is_drawn_no_chart_going_or_coming_and_sees_the_boats_own_ship`,
slow at 11 s): the round trip with the stand-in canvas, his chart and his ship's view asked in
each boat and aboard the Amazon. **It fails on cb7b957c**, on the way out: the chart is drawn.

## 2. The painter's guard in the fast tier (item 2)

`test_two_hulls_stations_each_drawn_her_own_and_refused_the_others`: the frigate's captain and
the brig's, through the desk, against the stand-in canvas. It asserts:
- every request is the asking hull's own: her id, her ship's name and drawing, her reckoning and
  track;
- each picture is given to the station that asked it, stamped at the tick it was asked;
- each is refused to the other station in the words for a picture never made.

About 2.5 s in a warm worker; the first test in a process pays the world's first load, as every
fast test of a world does.

## 3. A wedged painter (item 3)

- **Bounded in the page.** Each paint and each chart is raced against a timer of the page's own
  (`PAINT_JS`, `CHART_JS`), at four fifths of the tool's wait. A paint that never resolves is cut
  off there, the tool is told in words, and the browser's thread is free for the next picture.
- **A page that stops answering altogether** outlasts the bound. The tool's wait runs out, the
  browser is marked wedged, and every later picture is refused at once in words ("The painter's
  browser stopped answering ... so no picture is drawn until the game is started again"), never
  waiting its full time behind it again. I chose refusal over a restart: Playwright's objects
  cannot be closed from a thread not their own, so a restart would leave the wedged browser
  running beside the new one.
- **The browser's start stays under the World's lock.** Starting it at a station's seating, off
  the lock, is a few lines. But it would start a browser in every test and every game that seats
  a door with pictures and never asks one. Several suites' apps never run their lifespan, so
  those browsers would never be closed. It wants those tests given stand-in canvases first; it
  follows. The start's wait under the lock is bounded (thirty seconds, once a game).
- **The test,** in Chromium with a stand-in page:
  `test_a_painters_page_that_never_answers_is_bounded_and_one_wedged_is_refused_at_once`.
  - a paint that never resolves is answered in under a second;
  - the next picture is drawn;
  - a page held three seconds past a one-second wait is refused after one second, and the next
    picture is refused in under a tenth of a second.

## 4. The shoulds

- **The browser closed:** the server's closes with its lifespan (as it did; now tested). The
  console's, made by `--agents-port`, was never closed; `Console.close` now closes it, from
  `main` when the console leaves. Test:
  `test_the_painters_browser_is_closed_with_the_server_and_with_the_console`.
- **A picture's stamp:** the guard of section 2 holds each picture's stamp to the clock at its
  asking.
- **Words to a model:**
  - the span's refusal says "or nothing for the chart fitted to her track";
  - a painter's failure is told as "its page failed to draw this picture", and the browser's own
    text is kept for the owner (`Chromium.last_error`), not handed over;
  - a seat aboard a hull at far detail is told her hull sails at far detail and her sails are
    kept by her plan, not the onlooker's "not seen closely enough".

  Test: `test_the_words_a_model_is_given_are_its_own_seat_s`.
- **Hardening:**
  - `client/painter.html` carries a content policy: nothing but its own files, its one inline
    script by its hash, and the pictures it makes, with no connection;
  - its browser refuses every request but the page's own seven files (`page_file_asked`).

  Tests: `test_the_painters_page_asks_for_its_own_files_alone`; and in the browser test, a page
  that tries two addresses has both refused.

## 5. For the lead (no change asked)

- **The three downloads' libraries,** sized from the Python Package Index's own records of the
  wheels each lock installs for its platform (the interpreters are unchanged):

  | The download | Before Playwright | After | Playwright's wheel |
  | --- | --- | --- | --- |
  | Windows x86_64 | 33.7 MB (62 wheels) | 76.7 MB | 42.7 MB |
  | Mac arm64 | 21.5 MB (60) | 70.6 MB | 48.8 MB |
  | Mac x86_64 | 26.3 MB (60) | 76.9 MB | 50.3 MB |

  greenlet adds 0.3 MB to each. Unpacked, Mac arm64's Playwright is 164.7 MB, its Node driver
  147.4 MB of it.
- **The Mac's driver and quarantine:**
  - The driver is not unsigned. The wheel's one executable, `playwright/driver/node`, carries a
    code signature of the Node.js Foundation's Developer ID (HX7739G8FX), read from its Mach-O
    here and not run.
  - The download's launcher (`FreeSail.command`) clears the quarantine mark from the Python
    folders, where the driver lives, before anything runs. So the driver is never assessed as
    quarantined.
  - Not tried on a Mac.
- **Milestone 6's technical specification** still describes `POST /api/picture/{id}`, the
  page's post that step 2 took away (`docs/TechnicalSpec-M6.md`, line 1008).
- **No new payload of this step carries a stranger's id to a page or a model.** A picture's note
  holds its own id, the view, the facing, the stamp and the span. Its words and readings are
  words. Its drawn labels are the lookout's words (section 7 of the keys' report holds that in a
  real page). The painter's own request to its own page carries the seat's snapshot as the game
  holds it, strangers by id on this trunk until the keys' hash, and never leaves the server's
  browser.

- **The pale sky at night is not step 3's sun, for a seat's picture.** That was the answer given
  to the lead's question, and a measure says otherwise. The painter draws the plain view
  (`shipview.js`, in `painter.html`), whose sky is the stylesheet's one colour. Step 3's sun
  reaches the WebGL view alone (`shipgl.js`), and step 3 changes nothing of the plain view.
  - **Measured** on step 3 with the trunk merged (a trial merge, 9d4e91ec with 50c07e4d): a
    captain's seat asks the ship's view at 23:32 and is drawn her under the day's pale sky. The
    chart has no hour, and reads true by night.
  - **To draw a seat's ship by the hour** wants either the plain view's sky by the served sun,
    or the painter drawing the WebGL view: the lead's to rule. Nothing is built. Step 3's report
    will show the picture.

## 6. The runs

Every run below had the tree on the path (`freesail.__file__` printed from it), beside step 3's
tiers on four workers.

- **On the pass (e8248068):**
  - the fast tier of the twenty-seven files nearest it: 1,580 passed, and the trunk's one strict
    xfail. These are the knowledge's, the boats', the people's and the places' files, the
    harness's (in `test_agents`), the doors', the server's, the console's, the payload's, the
    lists' and the downloads'. One failure on the way was mine: the code's scan of log kinds read
    the page's file names (`map.js`, ...) as kinds. The painter now reads them from the page
    itself;
  - `tests/test_painter.py` and `tests/test_between_hulls.py` whole: 16 passed;
  - every test that opens Chromium, collected again (78, with the wedge's): 78 passed.
- **On the merged hash (38b0d626):**
  - the same fast set with `test_painter.py` and `test_between_hulls.py`: 1,597 passed, and the
    trunk's one strict xfail;
  - every test that opens Chromium (78): passed;
  - the sixteen pinned-day tests (the gates' days and passages, the captains' trials with the
    station gale and the lee shore, truths 77, 78, 7-154 and 7-155): all pass at the trunk's own
    pins.
- **Before the pass, on cb7b957c:** the boat's test fails, on the way out (the chart drawn).

# Package 135, step 2 merged with the trunk (report)

The pilot's builder, 17 December 2026, for the lead. The lead's nudge 254: each hash merges the
trunk on the builder's side as its last act. For step 2, once its tiers were whole on 0e7c5565
(its report below), the trunk is merged in, what the merge could touch is run again, and the
merged hash is named with both hashes' figures.

## In a line

**Merged at cb7b957c with the trunk at 8315f4a3, without a conflict; the fast tier of the tests
of the files both sides changed (114) and every test that opens Chromium (77) pass on the merged
tree.**

**For the gate (nudge 257, step 2 staged):** take the branch's head with step 2, please. Beyond
0e7c5565 it holds documents and the trunk's merge alone: step 3's early word on the sun, step 2's
report, the merge (cb7b957c), this report (79f5d721) and this paragraph.

## 0. The hash, and both hashes' figures

- **cb7b957c on `pkg-135-seats`:** the merge of 3227ccdb (step 2's report on 0e7c5565, after
  step 3's early word on the sun, 27b51b3c) and the trunk at 8315f4a3. This report is the commit
  after it.

| | The hash | The rules' fingerprint | Its tiers and long days |
| --- | --- | --- | --- |
| Step 2 | 0e7c5565 | dfe98f0968a3a8eb | fast: 10,636 passed, the trunk's one strict xfail; slow: 858, of which 844 passed, 9 xfailed (the trunk's own) and 5 truth 51's pace floors, failed alike on its trunk beside it (four pass alone; 7-159 at 463, the container's figure); browser: 77 passed; 101 long days the trunk's line for line (section 0 of its report) |
| The trunk | 8315f4a3 | 96d392e93f19597c | the lead's |
| Merged | cb7b957c | e2e43ebd6e15680a | section 2 |

## 1. Whether anything met

Four files were changed on both sides since 70dd81c0, step 2's base; git merged each without a
conflict, and each pair of changes is far apart. Read for meeting in meaning, not only in place:

- **`freesail/world/lookout.py`.** On step 2's side, fault 93: `as_sent` takes a lookout line's
  true distance, and a mark's true bearing, out of the data a client is sent. On the trunk's,
  package 136's new lines (`lookout.towards`, `lookout.guns_out`) and the private signal's reply:
  their data hold the sail, her relative bearing and whether she is to windward, and no distance
  or true bearing, so `as_sent` sends them as they are and nothing of the truth leaks through
  them. Step 2 touches nothing the trunk's lines are made by.
- **`pyproject.toml`.** Step 2 moves Playwright into the `agents` extra (the server's painter);
  the trunk changes the licence's line. Different lines, and the locks (`tests/test_downloads.py`)
  do not read the licence.
- **`tests/conftest.py`.** Each side's own entries in `SLOW_TESTS`: step 2's painter and held
  sails, the trunk's friend and foe. `tests/test_conftest_lists.py` reads every name against its
  file.
- **`docs/dev/TuningNotes.md`.** Each side's own sections.

## 2. Run on the merged tree

The tree on the path (`freesail.__file__` printed from it), beside step 3's tiers on four workers:

- the fast tier of the tests of the files both changed: the lookout's, the practice lookout's,
  package 136's friend and foe, the payload's, the server's, the conftest lists and the
  downloads' locks: 114 passed, none failed, skipped or xfailed;
- every test that opens Chromium, the 77 of step 2's tiers (the harbour, the page's keys, the
  painter, the pictures, the WebGL view and its depth, truth 7-448's page), collected again on
  the merged tree (the same 77): 77 passed. A first run passed the list to pytest wrongly and
  collected nothing; it was run again as the tiers run it.

## 3. Files

The merge changes no file beyond what git merged; this report is the only file written by hand.

# Package 135, step 2: the seats' step (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 226: the seats'
plan (`docs/design/Plan-Package135-Seats.md` on the package's branch, with fault 93 at its head)
and the plan of the steps' step 2, with nudge 215's list from 1b's two readers. The earlier
reports follow this one in the same file, unchanged but for one line in 1b's section 1, which
points to the corrected table here (nudge 215, item 1).

## 0. The hash and the gate

- **The hash:** 0e7c5565 on `pkg-135-seats`, one commit on the trunk at 70dd81c0. This report
  is the second commit after it, and nothing else; the first, 27b51b3c, is step 3's early word on
  the sun, a document alone. The trunk is merged in after this report, as the lead's nudge 254
  asks (its own report above this one).
- **It touches the engine, and moves the rules' fingerprint.** `core.world.fingerprint_of`:
  381903ddecbc68dc on the trunk at 70dd81c0, dfe98f0968a3a8eb on the hash. Its seven files of
  `freesail/` are the painter (`ui/painter.py`, new; `ui/server.py`, `ui/console.py`), the seat
  a picture is drawn for (`agents/pictures.py`, `agents/tools.py`, `agents/remote.py`), and the
  lookout's line as it is sent (`world/lookout.py`). Nothing under `data/` changes.
- **`git diff --stat 70dd81c0 0e7c5565`:**

  ```
   client/app.js                         | 160 +++-------------------
   client/index.html                     |   1 +
   client/painter.html                   |  20 +++
   client/painter.js                     | 203 ++++++++++++++++++++++++++++
   client/shipgl.js                      |   2 +-
   docs/dev/TuningNotes.md               |  67 ++++++++++
   freesail/agents/pictures.py           | 131 ++++++++++++------
   freesail/agents/remote.py             |  12 +-
   freesail/agents/tools.py              |  52 +++++---
   freesail/ui/console.py                |  12 ++
   freesail/ui/painter.py                | 345 ++++++++++++++++++++++++++++++++++++++++++++++++
   freesail/ui/server.py                 | 158 ++++------------------
   freesail/world/lookout.py             |  21 ++-
   pyproject.toml                        |  14 +-
   tests/conftest.py                     |   7 +
   tests/messages_api.py                 |  61 ++++++---
   tests/test_api_door.py                |   8 +-
   tests/test_downloads.py               |  20 +--
   tests/test_mcp_server.py              |  59 +++++----
   tests/test_page_keys.py               |  32 +++++
   tests/test_painter.py                 | 242 +++++++++++++++++++++++++++++++++
   tests/test_pictures.py                |  75 +++++++----
   tests/test_ship_gl.py                 | 225 ++++++++++++++++++++++++++++++-
   tests/test_view_payload.py            | 220 +++++++++++++++++++++++++++++-
   tools/bundle/locks/macos-arm64.txt    |  90 +++++++++++++
   tools/bundle/locks/macos-x86_64.txt   |  90 +++++++++++++
   tools/bundle/locks/windows-x86_64.txt |  90 +++++++++++++
   tools/pilot_count.py                  | 190 ++++++++++++++++++++++++++
  28 files changed, 2176 insertions(+), 431 deletions(-)
  ```

- **Both tiers whole on the hash:**
  - the fast tier in seventeen chunks of thirteen files (`-n 4`): 10,636 passed, and the trunk's
    one strict xfail (`tests/test_agents.py`, decision 60's old rule kept for the record); none
    failed or skipped;
  - the slow tier file by file: 858 tests, 844 passed, 9 xfailed (all the trunk's own: truths 3,
    11, 18, 24, 26, 28, 31 and 7b-100, and the catalogue's backing and filling), and 5 failed:
    truth 51's five pace floors (`tests/test_known_truths.py`: the passage, the day under the
    systems, the starter routines, the gate's day with the region loaded, and the convoy of six
    at far detail). **The same five fail on the trunk at 70dd81c0,** run the same way beside it
    under the same load (`test_known_truths.py` whole with `--slow`: 898 passed, 8 xfailed, those
    five failed). **Run again alone on the hash with the machine quiet** (load under one), four
    of the five pass. Truth 7-159, the convoy of six at far detail, fails at 463 ticks a second
    against 500, as it has on these containers and on the cloud runner before
    (`docs/dev/TuningNotes.md`: 481 to 493 here, 476 on the cloud runner at its merge). Step 2
    changes nothing its ticks run: its one engine file, `world/lookout.py`, gains a function
    called only when a line is sent to a client. Measured three times each, alternately, on step
    2's tree and the trunk's under the same load: 465, 427 and 445 on step 2's; 495, 476 and 420
    on the trunk's. Not re-pinned;
  - every test that opens Chromium (77): passed.
- **Every pinned long day, the trunk beside the hash:** a passive recorder kept every log of two
  hundred lines or more that each test left, by test, on the hash's tiers and on the trunk at
  70dd81c0 (`test_known_truths.py` and `test_captain_trials.py` whole, `--slow`). Of the 101 tests
  both recorded, each log is the same on both by its lines and its digest: none moved. Three more
  were recorded on the hash alone, in files the trunk's run did not take (the captains' run
  replayed, the lateen's going about belayed, the shipped books).
- **The push check:** cancelled at each push, as the brief has it; the tiers above are the
  hash's.

## 1. Each seat's picture and chart from its own ship, by the server's own painter

**The fault, as the plan read it.** The one painter before (`server.Easel`) sent every open
page a request for a picture, and the page painted the hull it followed from its own state: its
snapshot, its drawing, its zoom and the player's pencil. A station aboard a consort, a prize or
an enemy was served the player's chart and the player's ship. A station aboard the followed
hull got the player's zoom and pencil. A page cannot paint another hull without being sent her
state, which would tell the player what they do not know. So no page paints for a station.

**The mend** (`freesail/ui/painter.py`, new):
- `pictures.paint` hands the painter the asking seat (`pictures.Seat`: her hull, as the
  station's tools read it, and the station).
- `Painter.paint_for` builds that hull's own snapshot and drawing under `World.as_hull`, in the
  tool's own thread with the World's lock held. It hands them as data to its canvas.
- The canvas is `Chromium`, a headless browser of the server's own. It is started on the first
  picture and kept while the server runs: Playwright's Chromium, else the machine's Chrome,
  else its Edge.
- Its page (`client/painter.html`, `client/painter.js`, new) draws them with the game's own code
  (`map.js`, `projection.js`, `shipview.js`). The page's picture code moved there from
  `client/app.js`. The chart's data go to that page once a game, as a string.
- Each picture is kept under its seat, the newest `pictures.KEPT`. `remote.Desk.picture` gives
  a picture only to the station that asked it: any other station's fetch has the words "The
  game holds no picture '<id>'." (404), the same as for an id never made.
- `server.py` loses the Easel and `POST /api/picture/{id}`. No page is ever asked, and the
  socket carries no request for a picture. `console.py` registers the painter for
  `--agents-port`. Playwright joins the `agents` extra (`pyproject.toml`).

**What each seat gets** (the plan's item 5):
- **The player's page:** what it draws today. It is never asked to paint.
- **A station aboard any hull:** her own chart (her reckoning, track, noons, bearings and
  soundings, fitted to her track when no span is asked, and no pencil) and her own ship (her
  rig, sails, heel and damage), with no page open.
- **A hull that cannot be drawn:** the view is refused in words, and the tool gives the
  readings. The chart is drawn.
- **Where no browser can be started:** the words say so, with the readings.

**The tests, new** (`tests/test_painter.py`):
- `test_each_hulls_station_painted_from_her_own_hull_and_given_its_own` (the plan's new, fast
  test). It sets a frigate and two brigs, each hull with a station, and a recording canvas.
  - Each request is painted from the asking hull: her id, her ship's name, her reckoning and
    her track. A brig's request is never the frigate's.
  - The player's pencil note is in no request.
  - After a minute of play, the socket has carried no picture message, no picture's id and no
    other hull's snapshot.
  - Each of the three stations fetches its own pictures. Every other station's fetch is
    refused with the exact words.
  - It ran 8.2 to 8.5 s under load, past the 5 s line, so `tests/conftest.py` lists it slow.
    The plan said fast; the browser is not in it, but the three hulls' play is.
- `test_the_real_painter_draws_two_hulls_stations_with_no_page_open` (the plan's slow test).
  The real Chromium paints stations aboard two hulls off Falmouth after ten minutes' play.
  - Each picture's record names her hull and her ship, with no pencil marks.
  - The chart's centre is her reckoning within 1e-9 of a degree, "fitted to her track".
  - Each picture passes `test_pictures`' floor of spread and ink. No bytes are pinned.
  - No picture message goes to a page.
- **Shown to bite:**
  - The painter set back to the followed hull (`world.hulls.get(world.followed)`) fails both
    tests ('Amazon' for 'X').
  - `Desk.picture` with its refusal undone fails the fast test ("DID NOT RAISE DeskError").
  - Each file was restored and compared byte for byte.

**The tests moved** (the plan's item 6), each old beside new with its assertions as strong:
- **`tests/messages_api.py`:** `Game.page()` (a page on the socket that posted a PNG back to
  `/api/picture`) becomes `Game.painter()` (the painter given `Canvas`, a stand-in browser that
  draws each request as a PNG of its size and keeps the request). `asked` holds the requests,
  as before.
- **`tests/test_api_door.py`:** its two tests call `game.painter()` for `game.page()`. The
  consent test adds that the request is drawn from the station's own ship (her id and her ship's
  name). Every assertion before stands.
- **`tests/test_mcp_server.py`:** the pictures test is renamed "drawn by the server's painter"
  for "drawn by the open page".
  - Its "no page open" case becomes the painter's: "No browser could be started to draw it".
  - It adds that each request is her own hull's and that the picture is kept under the
    station that asked.
  - Every assertion on the image blocks and the transcript's notes stands.
- **`tests/test_pictures.py`:** the `page` fixture (the game's page opened in Chromium, whose
  chart was fetched) becomes `painter` (the server's own painter, its browser as it finds it,
  else skipped). No page of the game is opened.
  - `drawn_for_the_station` adds to both tests that each picture shown was drawn from her own
    ship with no pencil and kept under the station, and that no picture message was sent.
  - Every assertion at the far end (the PNG's size, its spread, its ink, the notes and the
    stubs) stands.

## 2. Fault 93: the log held to the readings' rule

**The mend.** `lookout.as_sent(kind, data)` gives a log line's data as any client is sent it.
A lookout's sighting line (`lookout.*`, with `seen_as`) loses `distance_m`, and a mark's line
loses `bearing_deg`. What stays is what its words say: the point, the relative bearing and the
eye's distance (`estimate`, `estimate_m`). A sail's true bearing stays, as the readings keep it
(package 37j). Every other line is sent as it is.

`server.event_dict` applies it. Every door that sends the log to a client sends it through
there: the hello's `log`, each event's message on the socket, `/api/log` and an order's answer.
The game's own log keeps the record for the director and a developer's tools, so no log's
digest moves.

**A station's lines: no, not today, and not before this step.** A seated model's lines are
`tools.log_line`: the tick, the stamp, the severity, the kind, the text, and for an order who
gave it (`by`). They carry no data. That holds for a sample's lines, its brief and `read_log`.
The true distance and bearing were never in them, and the words are the lookout's own. The new
test below proves it by value.

**The payload test by value** (`tests/test_view_payload.py`). Each number anywhere in what is
sent is judged against the truth the test computes for each tick: every mark in the lookout's
sight, its true distance and bearing from her. No key's name is trusted.
- `test_the_log_sent_to_the_page_holds_no_marks_true_distance_or_bearing`: a game off Falmouth
  on a page's socket for five minutes, with an order given. It walks the hello (its log, its
  snapshot and its marks), every socket message, `/api/log` and the order's answer.
- `test_a_marks_line_as_sent_says_what_its_words_say`: each lookout line as sent keeps what its
  words say and no distance.
- `test_a_seated_stations_lines_hold_no_marks_true_distance_or_bearing`: a captain's station
  through the agent API's desk, the clock ticked a tick at a time for five minutes. It walks
  every turn from the first (its brief and each sample's lines) and the log read by its own
  `read_log`.

**On today's tree,** the test file put on the trunk at 70dd81c0:
- `test_the_log_sent_to_the_page_holds_no_marks_true_distance_or_bearing` fails, finding **42
  true distances and bearings**: 21 in the hello's log and 21 in `/api/log`, each of the two
  holding 12 true bearings and 9 true distances. On the hash it finds none;
- the as-sent test fails on the first sighting's `distance_m`;
- the station's test passes, which is the answer above.

**Shown to bite on the hash:** a station's line given the event's data (`tools.log_line`) fails
the station's test twice over. Its shape check fails, and with that check taken out, the walk
by value alone finds 42 truths. Each file was restored and compared.

## 3. Nudge 215's list, item by item

### Item 1: the press over every file, the table corrected

1b's report said the press holds sails aback, and that the drawn cloth differs from the
pilot's in three sails. Both understate it. Measured over all 22 ship files in six states (full
and by, large, and every set sail forced aback, each on both tacks), with 2,094 rows over 349
sails:
- every sail bent and set but a storm sail and one set in another's place;
- each sheet trimmed as the game wants it for the wind (`trim.wanted_sheet_angle`);
- a lateen or lug held to starboard, so on its good hand on one tack and its bad on the other.

**(a) The press holds any sail whose cloth would pass through a mast, not only sails aback.**
117 sails are held in 240 rows while drawing, not aback. The fore-and-aft among them are the
bilander's settee, the two tartanes' lateens and the lugger's three lugs and two topsails. The
reader also saw the frigate's spanker held, wrapping her mizzen mast full and by on the larboard
tack. **That pose is unmeasured here:** in every state I tried her spanker is not held, and its
cloth lies 1.04 to 1.12 m off the mast's round. The states tried, so that the reader can name
theirs:
- the frigate (`frigate-36.yaml`) as a bare ship from her file, not a game in play: no heel, no
  sea, every sail bent and set but a storm sail and one set in another's place;
- each sheet trimmed by `trim.wanted_sheet_angle` for the wind, the spanker lying to leeward;
- the apparent wind at 30, 35, 40, 45, 50, 60, 75, 90, 110, 130, 150 and 170 degrees, each on
  the starboard tack and on the larboard;
- and the six states of the measure (full and by at 60 degrees, large at 150, forced aback at
  60, each on both tacks).

By symmetry her spanker lies the same on each tack in these states. The reader's pose had
something these lack: a sheet held, a heel, or the game's own state of her rig.

Each held sail is the pilot's press or better, by the press's own rule. The pilot's press is
laid first and kept wherever it holds the cloth. It is widened only where it leaves a mast
through the cloth or the cloth within a mast past 5 mm. Measured, the view's press leaves no
mast through any sail's cloth in any row. Past 5 mm within a mast it leaves only item 2's four
sails, where the pilot's press is the same.

**(b) The sails that differ from the pilot's press by more than a micrometre: 14, not 9.** 1b's
report named three (over its ten poses), and the reader nine (over 22 files in six states of
their own). Measured here, 14, each where the pilot's press is short. Each sail's figure before
is beside the new:

| Sail | Now: the view from the pilot's (m) | Before: 1b's report; the reader (m) | States | The pilot's press there |
|---|---|---|---|---|
| lugger, mizen lug | 1.132 | not named; not named | large, both tacks | mizen mast through, 1.18 m within the edge |
| tartane and coastguard tartane, main lateen | 1.012 | 1.022 (the tartane); 1.329 | full and by and aback, starboard | main mast through, 0.61 to 0.63 m |
| lugger, fore lug | 0.830 | not named; not named | full and by and aback, starboard | fore mast through, 1.36 m |
| lugger, main lug | 0.773 | not named; not named | large, both tacks | main mast through, 1.23 m |
| tartane and coastguard tartane, mizzen lateen | 0.617 | 0.617 (the tartane); 0.822 | full and by and aback, starboard | mizzen mast through, 0.23 to 0.63 m; within it 0.020 m aback |
| lugger, main topsail | 0.372 | not named; not named | full and by and aback, starboard | main topmast through, 1.37 m |
| lugger, fore topsail | 0.335 | not named; not named | full and by and aback, starboard | fore topmast through, 1.44 m |
| hermaphrodite brig, fore course | 0.232 | 0.232; 0.232 | full and by and aback, both tacks | within her raked fore mast, 0.228 m |
| corvette, main course | 0.0166 | not named; 0.0166 | full and by and aback, both tacks | within the main mast, 0.0165 m |
| cutter, square sail | 0.0164 | not named; 0.0164 | full and by and aback, both tacks | within the mast, 0.0156 m |
| brig, main course | 0.0060 | not named; 0.0060 | full and by and aback, both tacks | within the main mast, 0.0060 m |
| merchant brig, main course | 0.0060 | not named; 0.0060 | full and by and aback, both tacks | within the main mast, 0.0060 m |

- **Nine of them are the reader's nine** (the two tartanes' lateens counted as four sails). The
  tartanes' figures differ from the reader's (1.012 and 0.617 m for 1.329 and 0.822) because
  the lateens' trim in my states is the game's wanted angle, not the reader's. 1b's own pose,
  the lateens aback, gave 1.022 and 0.617.
- **The five more are the lugger's:** its three lugs and two topsails, each held on the bad hand
  or running, where the pilot's single column cannot follow the raked mast across the cloth.
- **Five are the 5 mm rule, not a mast through the cloth:** the hermaphrodite brig's fore course
  (0.228 m within), and the corvette's, the cutter's, the brig's and the merchant brig's
  courses (6 to 17 mm within).

The 1b section's sentence now points here. The measuring copies of the renderer and the rows
stay outside the tree; the test that keeps the press is item 4's.

### Item 2: the 5 mm bound: said why it stands, and the four sails brought under the test

Measured on the view's press, both are the same on the pilot's press:
- **The razee's and the 64's `mizzen.royal`: 0.0109 m within, full and by and aback.** The
  royal is pressed to its own royal mast's face (radius 0.0623 m). At the royal's foot, 4 mm
  below the topgallant mast's head, one point lies within the topgallant mast's round (radius
  0.0732 m). It lies within it by exactly the step between the two radii, each 1/72 of its
  run. The cause is the radius model, not the press: each mast is drawn as a cylinder to its
  head, so the thinner mast above steps in at the joint. Mending it is tapering the masts, a
  drawing change for step 18 (the spars' own diameters), not the press's.
- **The two schooners' `main.gaff_topsail`: 7 mm within in my states, up to 17 mm in the
  reader's.** Its luff is laced on the topmast's own axis in the skeleton the SVG also draws
  (its tack at the axis). The point beside the tack lies within the topmast's round by 7 to 17
  mm with the trim. Moving the luff to the mast's face would move the SVG's outline too, which
  this step does not touch.

Both are brought under the widened test with two allowances, each named and narrow:
- **beside a luff laced on the axis:** only the sail's own `roles.mast`, and only points within
  one radius of the rim;
- **at a joint:** only within one radius of the lower mast's head, where the mast above is
  thinner, by no more than the step plus 5 mm, and on the upper mast's round within 5 mm.

Taking out the two allowances fails the test for exactly the privateer schooner, the razee, the
64 and the topsail schooner.

### Item 3: each sail's stick from the skeleton, and a sail with no stick fails

`_stick_of` in `tests/test_ship_gl.py` names a sail's stick from the rig:
- the root of the spar it is bent to or hoisted on (its `mast`, `yard`, `gaff`, `halyard_spar`
  or `boom` role);
- else the root of the spar its stay is set up to.

A sail with no stick found fails ("has no stick in her rig"). The old aback test uses it too.
Over the 22 files no sail lacks one. The cutter's square sail, topsail and topgallant now judge
against her mast. The spritsails and sprit topsails are judged for a mast through their cloth.
They have no near mast of their own (the bowsprit runs through their plane), so the rest rule
for a backed square sail leaves them out.

### Item 4: the held test widened to every ship file

`test_every_sail_of_every_ship_is_held_by_her_masts`, one case for each of the 22 files in the
six states above, each sail laid once with its triangles. It fails on:
- a mast through any sail's cloth farther than its radius from the edge;
- the cloth within its own stick's masts past 5 mm, with item 2's two allowances;
- a backed square sail on a standing mast that does not rest on it (`RESTS_M`);
- a sail with no stick.

It runs 0.2 to 12.2 s a file, about two minutes for the 22, so `tests/conftest.py` lists it
slow. The three poses of 1b's aback test stay in the fast tier.

With the pilot's press alone it fails for exactly the eight files the table names: the brig,
both tartanes, the corvette, the cutter, the hermaphrodite brig, the lugger and the merchant
brig. The depth checker judges a held sail on the view's own patch; this test judges the press,
so the two together still bite.

### Item 5: `pressedBy` returns one shape

It returned `false` where no mast was near. It now returns `{ moved: false, holds: [] }`, the
shape every caller reads (`client/shipgl.js`, one line).

### Item 6: three small findings of the page, with step 3's

A pressed lateen's stepped shading on her lit side, a broken hairline of mast along a square
sail's crease, and one point of the frigate's main topsail leech with no word go with step 3's
small findings, as the list says. The pilot has the first two too. Nothing of them is in this
hash.

### Item 7: `tools/pilot_count.py` in the tree

It is carried as it stood on the plan's branch. On the hash, against the pilot's 409042f:

| File | Units | As the pilot | Changed | To come | Its own |
|---|---|---|---|---|---|
| `client/shipgl.js` | 163 | 62 | 21 | 80 | 26 |
| `client/app.js` | 112 | 35 | 10 | 67 | 10 |

`shipgl.js` is the lead's count on 1b. `app.js` gives 35 as the pilot and 67 to come, for the
lead's 44 and 58. Nine of the pilot's units of `app.js` were the picture's code, which this step
moves to `client/painter.js` (section 1), so the tool counts them to come.

### Item 8: a lateen is never marked aback by the game's own orders

Known. The tartane's pressed lateen is seen in the test's pose (the sails forced aback) and on
the bad tack. The held test forces it aback in its two aback states, as a pose, not as play.

## 4. The plain page: one fast test of the switch

`test_g_on_the_plain_page_leaves_her_drawn_by_the_svg` (`tests/test_page_keys.py`, in the fast
tier, two cases: the focus on the chart, and on nothing). On the page opened with no
`?view=webgl`:
- g leaves the canvas hidden and no band, and the page as it was;
- the SVG still draws her (more than 100 figures, its caption once);
- `]` turns her view a point and she is drawn by the SVG again; g and `\` bring the page back
  as it was.

It fails with the key bound on the plain page (app.js's guard undone). The plan named
`tests/test_pictures.py`'s served game for it; the keys page's file already opens the plain page
in the fast tier, and its fixture is shared, so the test is there.

## 5. Files the plan does not name (the lead decides)

- **`client/index.html`:** one script line. The player's page loads `painter.js`, because the
  page keeps `FreeSailApp.picture` for a measure of its own, drawn by the same functions.
- **`tests/conftest.py`:** three entries in `SLOW_TESTS` (item 4's test and the two painter
  tests).
- **`tests/test_page_keys.py`:** section 4's test.
- **`tests/test_ship_gl.py`:** items 2 to 4.
- **`tools/bundle/locks/*.txt` and `tests/test_downloads.py`:** the locks resolved again with
  Playwright in the `agents` extra, as the plan's `pyproject.toml` change requires. The pin is
  moved and declared in the notes (section 7).
- **`tests/test_known_truths.py`,** left alone: its test at line 22037 posts to
  `/api/picture`, now gone. It is answered 404 or 405, which it collects, and passes.
- **`docs/TechnicalSpec-M6.md`,** left alone: it still describes `POST /api/picture`. It
  wants a line from whoever keeps the spec.

## 6. Where the step differs from the plan

- **The plan's "new, fast" test is slow by the 5 s line** (8.2 to 8.5 s under load), listed in
  `tests/conftest.py`.
- **The track on the plane** (a game with no chart): the player's page kept her track from every
  snapshot it was sent. The painter is sent a snapshot only when a picture is asked, so its
  track on the plane is the points of the pictures asked. On a chart the track is her
  reckoning's, whole.
- **The page's theme no longer reaches a picture.** The painter's page draws in the game's own
  style.
- **A machine with no Chromium, Chrome or Edge** (a Mac without Chrome, where Playwright's own
  browser is not installed) gets words and readings in place of pictures, as a door without
  images does.
- **The download grows** by Playwright, about 40 MB, in the `agents` extra.

## 7. Pins moved, and owed

- **`tests/test_downloads.py`, `LOCKED_NAMES`:** each lock gains `greenlet==3.5.6` and
  `playwright==1.65.1`, resolved again with the same `--exclude-newer 2026-11-13`; nothing
  else moved. Windows 62 → 64 names (1bc53ea5…b620 → 2052bc1d…9270), each Mac 60 → 62
  (c367ec6d…c851 → 081833f8…8b92). Declared old beside new in `docs/dev/TuningNotes.md`
  ("Package 135, step 2").
- No other pin moves: no long day moved (section 0), so no day's lines or digest is pinned anew.

# Package 135, step 3 begun: the sun's question for the lead, brought early (report)

The pilot's builder, 12 December 2026, for the lead. After nudge 236 the coordinating session
asked for step 3 to be begun on step 2 while step 2's tiers run, and for the sun's question to be
brought early, so that it does not wait at the end. This is that question, with the line it asked
for. Step 2's own report comes when its tiers are whole. Step 2's code is still 0e7c5565; this
commit changes this file alone.

## In a line

Step 3 is begun on step 2's hash, on a branch of its own not yet pushed. The plan's carry list is
read against the pilot at 409042f, and the engine's sun is measured below; no code is written
yet. Seen now that could hold up B, C or D:
- **B (steps 4 and 5):** step 4 has the game fire a signal's guns and serve each round's moment.
  Both move the rules' fingerprint, and may move the pinned long days that fire or make signals.
  They are measured old beside new before the hash. Nothing waits on another session.
- **C (steps 6 and 7):** step 7 waits on the chart session's second pass (`LandHeights`, at the
  lead's gate at 3c921dcb) reaching the trunk, and on channel-west's heights for its second
  trial. Step 6 can be built before both.
- **D (steps 8 and 9):** step 9 paints with step 2's painter, so it waits on step 2's gate.
  Step 8 needs no other session.
- **Every hash:** step 3's own engine part, her colours by the hour, may move pinned long days
  too. Each is measured old beside new at its hash, as step 2's are.

## The sun's question

**What the plan has** (step 3, "The engine's part", and section 2, "The sun"):
- the true sun is served: its bearing and altitude from her true place, to a tenth of a degree
  (nudge 169);
- the plan proposes, and nobody has yet ruled, that it is served anew once a game minute, on the
  minute.

**Measured** with the engine's own declination and equation of time (`freesail/core/sun.py`). The
rates are for ten minutes after sunrise and for local noon:

| Where, and the day | The altitude after sunrise | A tenth of it lasts | The bearing at noon | A tenth of it lasts |
|---|---|---|---|---|
| Cartagena (37.6° N), 21 June | 0.17° a minute | 35 s | 0.94° a minute | 6 s |
| Cartagena, 21 March | 0.20° a minute | 30 s | 0.41° a minute | 15 s |
| Cartagena, 21 December | 0.17° a minute | 35 s | 0.26° a minute | 23 s |
| The Channel (50° N), 21 June | 0.13° a minute | 47 s | 0.51° a minute | 12 s |
| The Channel, 21 December | 0.13° a minute | 48 s | 0.24° a minute | 25 s |

**What it shows:**
1. **The altitude: once a minute keeps the lead's purpose,** as the plan said.
   - Served each tick, the tick on which its tenth turns gives the altitude to a fifth of a
     minute of arc.
   - Served once a minute, it gives the altitude only to within three minutes of arc, half a
     tenth either way. That is coarser than her sextant.
2. **The bearing, which the plan did not weigh: once a minute does not keep it.**
   - The sun's bearing turns fastest at noon: 0.94° a minute at Cartagena at midsummer.
   - Two bearings to a tenth, served a minute apart on either side of noon, give the moment of
     noon to about 3 s by the line between them, however often they are served.
   - Local noon to 3 s is her longitude to under a minute of arc. No eye takes the sun's bearing
     so finely.
3. **Already served, for the weighing:**
   - The log's "Sunrise." and "Sunset." are recorded on the tick the sun's upper limb crosses
     the horizon (`freesail/core/world.py`, where the phase crosses). That is a thing seen, at
     the horizon.
   - The summary's line gives the day's sunrise and sunset to the minute, worked from her true
     place. That is the plan's section 10 finding, the lead's to weigh.
4. **Neither the cadence nor the rounding holds against patience.** Many served values over an
   hour, fitted to the sun's known path, give her place finer than any one value does. Both only
   make that work longer. The game's own sights, taken many times and averaged, do the same.

**Proposed** (the lead's and the owner's to rule):
- **(a) Served anew once a game minute, on the minute, its altitude to a tenth,** as the plan
  proposed.
- **(b) Its bearing to a whole degree.**
  - The drawn sun's disc is half a degree across, and the page eases between the served values.
    So a bearing within half a degree is not seen against a sea with no mark, nor in her shadows
    or the glitter (judgement; the step's pictures show it).
  - A whole degree at noon gives the moment of noon to about 30 s at Cartagena at midsummer, her
    longitude to about 8 minutes of arc, and less finely elsewhere.
- **Or (b'): the bearing to a tenth, as ruled,** taking point 2 as what is seen. Then (a) keeps
  the altitude, and the bearing stays as the lead's rule has it.

**Nothing else of step 3 waits on it.** The page eases between served values either way. The
test steps the clock a second at a time through a minute and finds the served sun unchanged
within it, under whichever is ruled.

# Package 135, step 1b: a sail held by her masts, the key, and the page's notices (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 191 (b) and
(d), with nudge 193's gathered list for step 1b and the owner's word of V-g45 (as the pilot was,
wherever possible). Nudge 210 brings it to the trunk as it now stands, step 1 having joined it at
53260950. Step 1's report follows this one in the same file, unchanged.

## 0. The hash and the gate

- **The hash:** 5d5794fa on `pkg-135-step1b`, the trunk at 35387758 merged into 1b's 54731515 as a
  merge commit (nudge 210). The trunk since step 1's report changed documents only, and the merge
  met nothing.
  - **1b itself:** the branch was made from step 1's hash 0a384ff6 and fast-forwarded to step 1's
    report (8baf3b1e), so that this report extends that file. 54731515 is one commit on that.
  - **This report** is the commit after 5d5794fa, and nothing else.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the trunk at 35387758 and on the hash
  (and on 1b's first base, the trunk at b37b133a). Equal.
- **`git diff --stat 35387758 5d5794fa`** names only `client/`, `tests/` and `docs/`, the same
  eight files as 1b's own commit (`8baf3b1e..54731515`):

  ```
  client/app.js               |  53 +++--
  client/index.html           |   1 +
  client/shipgl.js            | 474 ++++++++++++++++++++++++++++++++++++++++++--
  client/style.css            |   2 +
  docs/dev/TuningNotes.md     | 128 ++++++++++++
  tests/test_ship_gl.py       | 327 ++++++++++++++++++++++++++++--
  tests/test_ship_gl_depth.py |  40 +++-
  tests/test_view_payload.py  |   7 +-
  8 files changed, 978 insertions(+), 54 deletions(-)
  ```

  Every file is one step 1 changed. None outside them was needed.
- **Both tiers whole on the hash:** yes, on 5d5794fa with its tree clean, after the merge.
  - **Fast tier** (`python -m pytest -n 4`, in chunks of 13 files): 10,593 tests, 10,592 passed
    and 1 xfailed, none skipped, none failed, every chunk's exit 0, in about 65 minutes. The
    xfail is the base's mark, in `tests/test_agents.py`. The 8 hull tests that step 1's hash
    skipped now run and pass: this clone holds f5be9110.
  - **Slow tier** (`-m slow --slow`, file by file, each of the 85 files with `-n 4`): 794 tests,
    785 passed and 9 xfailed, none skipped, none failed, every file's exit 0, in 2 hours 35
    minutes. The 9 are the base's marks, 8 in `tests/test_known_truths.py` and 1 in
    `tests/test_catalogue.py`, files 1b does not touch. `tests/test_known_truths.py` ran whole in
    34 minutes, its exit code kept this time.
  - **Against step 1's counts** (10,590 and 793), 3 tests more in the fast tier and 1 more in the
    slow. They are 1b's: outside `docs/`, the hash differs from step 1's report only in 1b's
    seven files of `client/` and `tests/`.
  - **No harbour or browser test of the base failed** on the tree with my files.
  - **The push check** (six jobs) ran on 54731515 and passed. The merge's push changed documents
    only against it, so it started none.
- **The owner's word to this session.** The owner wrote here directly while 1b was being built:
  "the pilot viewer you built was basically perfect, and one of if not the best features added
  to the game yet", and encouraged me "to lean on it for your basic implementations". I have
  taken it with V-g45: the pilot's code is the base, and a departure needs a measure.

## 1. The sail held by her masts (nudge 191 (b))

The pilot's press (`opts.aback`) is carried into the view, always on. Its functions are carried
from the pilot's `client/shipgl.js` (409042f) as they stood: `sparStops`, `segmentHit`,
`edgeDistance`, `rim`, and `pressed` with its `across` and `runDown`. Its constants keep their
values (`ABACK_ALONG`, `ABACK_CLEAR`, `ABACK_DRAPE`, `ABACK_PASSES`, `ABACK_SHIFT`, and the spar's
radius, 1/72 of the stick's run). Its sails lay as the pilot's `meshOf` laid them. A sail aback
takes the plain canvas, as the pilot's did with the sails held (V-g22.2).

**The pilot's press is tried first, and kept wherever it holds the cloth.** Where it leaves a
holding mast through the cloth, or the cloth within a mast by more than 5 mm (`ABACK_WITHIN`),
the press is laid again widened. This is the step's one departure from the pilot's code, with
its reason measured (TuningNotes, "Package 135, step 1b"):
- **The hermaphrodite brig's fore mast** rakes before the corners of her fore course, which
  hangs plumb (1.45 m at her course's foot). The pilot measured the cloth's distance from the
  mast along the sail's normal, not square to the mast, and left the course's lower cloth
  0.228 m inside her fore mast. Widened, each point is held square to the mast.
- **A lateen** has its mast crossing the sail from its yard to its clew at the mast's foot. The
  pilot ran one column of the cloth down a mast's place, and that cannot follow a diagonal one:
  the tartane's main mast stood through her main lateen 0.73 and 0.84 m within its edge, her
  mizen mast through her mizen lateen. Widened, the place is run down row by row, and a cell the
  axis still passes through is held at the mast's face.

Beside the pilot's own press, over the depth checker's seven poses and the test's three, the
drawn cloth is the pilot's to the micrometre everywhere but the brig's fore course (0.232 m) and
the tartane's two lateens (1.022 and 0.617 m). A first form widened every sail's press and moved
sails the pilot holds rightly (the frigate hove to: her main topsail by 0.566 m). It was not
kept. Corrected in step 2's report, section 3, item 1: over every ship file the press holds
sails drawing as well as aback, and 14 sails differ from the pilot's press (nudge 215).

**The test by state:** `test_a_sail_aback_is_held_by_her_masts` in `tests/test_ship_gl.py`, in
the fast tier (6 s for its three poses). For each sail the game has aback, as the view draws it:
- no mast, topmast, bowsprit or jib boom through its cloth farther than its radius from the edge;
- none of the cloth within its own stick's masts' round;
- a square sail resting on its mast.

The poses:
- **The frigate hove to by the game:** plain sail ten minutes, then "heave to" and a minute.
  Her main topsail and main topgallant are aback.
- **A square rig: the hermaphrodite brig in working sail, her yards square**, the wind 60
  degrees on her starboard bow. Her fore course, topsail and topgallant and her main topgallant
  are aback.
- **A lateen rig: the tartane under plain sail, her lateens held to starboard.** Her main lateen,
  main topsail and mizen lateen are aback. The main lateen's yard is on the far side of her
  mast from the wind, the mizen's on the near.

Shown failing on step 1's renderer in all three, and on the pilot's press in the brig's and the
tartane's (the measures are in TuningNotes).

**The depth checker** judged each sail on the Coons patch of its outline. A held sail is no
longer laid there, and step 1's checker on 1b's renderer finds 15.9, 9.7 and 8.2 m² in three
working poses. Mended, as step 1's two mends were (a fault of the checker's, not of the view): a
held sail is judged on the patch and outline the view lays (`ShipGL.pressedOf`, a hook for the
checker). The worst views are step 1's again (0.045 m² at most), and the bounds stand.

## 2. The key g (nudge 191 (d)): bound only where the page was opened with `?view=webgl`

My choice is to keep it, there only. On the plain page g does nothing, so nobody falls into the
view by a keypress until the default is switched. On a page opened with `?view=webgl` it turns
the view off and on. That is the one quick way to set the new view beside the old on the same
moment, which the owner's comparisons with the pilot want. The test: on the plain page g and then
`]` (which draws her anew) leave the SVG drawing her and no canvas; on the switched page g turns
the view off (the SVG drawing her, the caption in it) and on again.

**After it, by the owner's V-g47 and the lead's nudge 206:** g stays a tester's key behind
`?view=webgl` until the default switches. Then the view becomes a visual setting in the
harbour's settings, not a key. The plan's keys page places every key the page binds.

## 3. Nudge 193's list for step 1b, item by item

1. **The payload test by value, with fault 93's mend: named for step 2** (nudge 210). Not in 1b:
   the mend is the server's (`freesail/`), outside 1b's files. It lands with fault 93 in step 2
   (the seats' step), where the payload test's walk is widened to the log and catches a mark's
   true distance and bearing anywhere the page is sent.
2. **The sun's guard bites on value: 1b's, mended.**
   `test_a_true_place_planted_in_the_snapshot_does_not_move_the_sun` (tests/test_ship_gl.py)
   reads the light the page hands the view in three cases:
   - the snapshot as served;
   - the snapshot with a true place planted, on the plane and on the sphere: the light is
     unchanged to the bit;
   - her reckoning moved 20 degrees: the light moves.

   A fault planted in `sunStandIn` fails it. The two-word search stays as a tripwire, and its
   docstring now says the true guard is the server's and names the test by value.
3. **The sail aback: 1b's, mended.** The frigate hove to shows her sails held: a pose of the test
   (section 1), and a pose for the pictures (section 5).
4. **The key g: 1b's, mended:** section 2.
5. **The log notes: 1b's, mended.** A browser's failing is said on the ship panel, in plain words,
   not in the log. A notice under the caption's band (`#ship-notice`, `role="status"`), shown while
   the view is asked for and not drawn:
   - "This browser cannot draw the new view of the ship, so she is drawn as before."
   - "The browser has stopped drawing the new view of the ship for now; she is drawn as before
     until it starts again."

   The log no longer carries "WebGL" (the tests assert it). The notice goes when the context
   comes back or the view is turned off.
6. **Falling back once: 1b's, mended.** With no WebGL2 the view falls back once. The first failure
   marks the page (`none`), and no later draw builds her skeleton for the view, lays her mesh or
   tries the canvas. The test wraps `meshOf` and `render` over three more draws: neither is called.
7. **Note 29 is a change every player sees, with the switch off.** It joined the trunk with
   step 1 (53260950), and is said here again for the record: below and asleep, the instrument panel
   no longer lists the work in hand, and greys those rows with the rest ("not to be had in the
   cabin"). Step 1's report, section 5, has the whole.
8. **The small findings of the page** (measured in TuningNotes):
   - **The word under the pointer at the jib and the fore topmast staysail: named for step 3.** The
     picture is antialiased, four samples a pixel, while the pointer reads the figures' pass at the
     pixel's centre. From 120° the frigate's jib and fore topmast staysail cross each other in depth
     (126 of the 426 pixel pairs where they meet lie within 2 cm), and on that line the picture
     blends the two. The one disagreement in 400 points is of this kind. Not mended: the pass cannot
     be read multisampled. The plan weighs drawing the figures' pass at the picture's samples in its
     step 3.
   - **The tartane's seams and notch: named for step 3.** They are the shadow map's own error where
     her strips meet at an angle: both go with the light off, and a bigger lift of the shadow's
     sample shrinks them. The pilot's renderer draws both the same, given its shadows. I left the
     light as the pilot's. The mend (a lift that grows as her face turns from the sun) belongs to
     the light's step, the plan's step 3, with its picture beside the pilot's.
   - **The driver's warning of a stall (the pixel read): named, its cause left open, looked at
     again in step 3.** It is made by no call of the page's. Instrumented, the page
     reads no pixels when nothing is hovered (`figureAt` reads one pixel on a hover). The warning
     comes once a snapshot, only with the view on, and stops when the canvas is hidden from
     view. Most likely it is the browser reading each new frame of the canvas back to show it,
     in a browser with no graphics card, but that is not proven: the renderer alone on a blank
     page gave none in six frames, so what in the page sets the browser on it is left open. It
     is said here as found, and looked at again with the plan's step 3, whose frame loop draws a
     frame for each thing that moves.
9. **One cheap test of the switch in the fast tier: named for step 2.** Yes, I think it belongs.
   Every player meets the plain page, and the two things to hold there are that the canvas is hidden
   and g is dead. The key test needs the game served, which by the conftest's rule puts it in the
   slow tier. The cheapest place is `tests/test_pictures.py`'s served game, which is already in the
   fast tier: two assertions on the plain page it opens. That file is outside 1b's files, so I have
   not touched it. It is for the lead to rule; the plan puts it in step 2, the seats' step, which
   moves that file.

## 4. Open, and for the plan

- **The tartane's mizen clew** is held at her mast's face by the widened press, 0.276 m from its
  filed place. Her sheet is still drawn to the filed place. Following the held clew with the
  sheet is the WebGL view's own, since today's view keeps its sail and sheet as they are (the
  lead's ruling 5). The plan puts it in its step 5, with the cloth.
- **The plan of the steps** (nudges 191 (a), 192 and 194, and the owner's V-g45) is written:
  `docs/design/Plan-Package135-Steps.md` on `pkg-135-plan`. The owner approved it at 78b3f520
  (Part F V-g46), and it stands at 22717730 with the lead's nudges 205 to 208 and 212: the hull's
  two lights kept to the end, the keys on a page of their own with nudge 208's rulings (the
  harbour's visual settings as step 3b, right after step 3), the pilot's half of each step's
  pictures, and step 7 reading the land's heights that package 147 builds.
  Its section 8 counts the pilot's `client/shipgl.js` against 1b's with
  `tools/pilot_count.py 409042f 54731515` (1b's `client/shipgl.js`, the same at 5d5794fa). Of the
  pilot's 163 units (the 160 functions, shaders
  and lines of constants counted before, the `use strict` directive, `Grow.prototype.push` and
  the export table):
  - 62 as the pilot (60 of the 160);
  - 21 changed: `pressed`, with its one measured departure (section 1), the export table, and the
    19 step 1 rewrote, each to come back as the pilot's text in its step;
  - 80 still to come, each placed in its step;
  - and 26 of the real build's own.

  Its step 3 brings nudge 194's whole panel: the pilot's orbit, whose lens and sea filled the
  panel as the owner played it.
- **The keys hash** (nudge 208), today's view's small hash on `pkg-135-keys`, meets 1b at one
  hunk of `client/app.js`. 1b's branch for g sits right after the chart's letters, which that
  hash takes out. The mend keeps 1b's g and drops the four lines of the letters. Tried on 1b in a
  scratch tree, the keys' five tests and 1b's two tests that press g pass (that hash's report).

## 5. Poses for the pictures

Taken from the game at `?view=webgl`, each beside the pilot's picture of the same state (the
pilot's `&aback=1`):
- **The frigate hove to:** plain sail ten minutes, then "heave to". Her main topsail and
  topgallant aback against her main topmast and topgallant mast, from her lee beam and from
  ahead.
- **The hermaphrodite brig in working sail with her yards square to a wind on her bow:** her fore
  course on her raked fore mast, the case the pilot's press left within the mast.
- **The tartane with both lateens aback:** her main lateen pressed on her mast from its yard to
  its clew, and her mizen.

---

# Package 135, step 1: the ship drawn through WebGL2 behind a switch (report)

The pilot's builder, 10 and 11 December 2026, for the lead. The brief is
`docs/design/Plan-Package135-Step1.md` (on the pilot's branch), as the lead's nudges 165, 168,
169 and 170 amend it. The pilot's branch was read anew, file by file, and is not merged.

## 0. The hash and the gate

- **The hash:** 0a384ff6 on this branch, made from the trunk at b37b133a, one commit standing alone
  on it. This report is the commit after it, and nothing else.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the base (the trunk at b37b133a) and
  cb40e7e5f208a654 on the hash. Equal.
- **`git diff --stat b37b133a 0a384ff6`** names only `client/`, `tests/` and `docs/`:

  ```
  client/app.js                  |  160 +++-
  client/index.html              |    3 +
  client/instruments.js          |    9 +-
  client/projection.js           |    3 +
  client/shipgl.js               | 1592 ++++++++++++++++++++++++++++++++++++++++
  client/style.css               |    6 +
  docs/dev/TuningNotes.md        |  130 ++++
  tests/conftest.py              |    9 +
  tests/test_instrument_panel.py |  114 +++
  tests/test_ship_gl.py          |  564 ++++++++++++++
  tests/test_ship_gl_depth.py    |  697 ++++++++++++++++++
  tests/test_view_payload.py     |  352 +++++++++
  12 files changed, 3635 insertions(+), 4 deletions(-)
  ```

- **Both tiers whole on the hash:** yes, on 0a384ff with its tree clean.
  - **Fast tier** (`python -m pytest -n 4`): 10,581 passed, 8 skipped, 1 xfailed, none failed,
    exit 0, in about 75 minutes. The 8 skipped are the hull tests that read commit f5be9110,
    which this clone does not hold; the base skips the same 8. The xfail is a mark of the base's.
  - **Slow tier** (`-m slow`, 793 tests): 784 passed, 9 xfailed, none skipped, none failed. The
    9 are the base's marks, 8 in `tests/test_known_truths.py` and 1 in
    `tests/test_catalogue.py`, files this step does not touch.
  - **How the slow tier ran.** The container restarted twice while the slow tier ran whole, in
    its 12th minute and its 40th; the cause is not known to me. The third run went file by file,
    each of the 85 files with `-n 4 -m slow`, so that a restart would lose one file only; none
    came. Each file's count of tests matches the collection's. For `tests/test_known_truths.py`
    I lifted, at its 28th minute, the 50 minutes I had allowed a file, thinking it would run past
    them; it ran to its end in 33 minutes, 279 passed and 8 xfailed. Its exit code was lost with
    the limit, so its count is read from its log, which names no failure and no error.
  - **No harbour or browser test of the base failed** on the tree with my files. The new tests
    skip on a machine with no Playwright or no WebGL2 by the base's own guards (as
    `tests/test_harbour.py` and `tests/test_pictures.py` have them); none fired here.
- **Pins moved:** none. No assertion of an existing test changes; the SVG's tests and its pinned
  pictures pass as they stand. The new tests' bounds are measured, each in
  `docs/dev/TuningNotes.md` ("Package 135, step 1").
- **Nothing under `freesail/` or `data/`.** No model or its maker is named in any file or in the
  commit's words.
- **The trunk since the base.** The trunk stands at 3cf4054b now, 35 commits on from b37b133a,
  every one under `docs/design/` or `docs/dev/`. The hash merges onto it with no conflict
  (`git merge-tree`). I have read the owner's standing word of 11 December there; it changes
  nothing in this step, whose bounds stand as briefed.

## 1. What is built

- **`client/shipgl.js`, new.** The pilot's renderer made whole, read anew from the pilot's
  branch file by file: the depth buffer in place of the painter's order; a sail of three or four
  edges as the Coons patch of its curved edges; her side laid as `freesail/ship/form.py` lays it
  (at each height straight from station to station); the strokes and their dashes as the
  stylesheet has them, one instance a segment; a pass that numbers each figure, for the words
  under the pointer and for the tests (`ShipGL.passes`, the hook); her hull's vertices kept on
  the card from one snapshot to the next while her hull's figures are the same objects; a lost
  context let go and taken up again; the sun's light and the shadows of her hull, masts, spars
  and sails on herself.
- **`client/app.js`:** the switch, the fallback, the caption's band, the words under the pointer,
  and the sun's stand-in (2). The SVG view is the default.
- **`client/index.html`:** the canvas, the caption's band and one script tag.
  **`client/style.css`:** the canvas over the SVG and the band.
- **`client/projection.js`:** the pilot's three lines, a sail cut at its mast keeping its whole
  path on its piece (`piece.whole`), which the SVG reads none of. The model's picture, the
  SVG's own, is byte for byte the base's (4).
- **`client/instruments.js`:** note 29 (5).
- **Tests:** `tests/test_ship_gl_depth.py` (the depth checker), `tests/test_ship_gl.py` (the
  pictures and the page), `tests/test_view_payload.py` (the payload, 3) and
  `tests/test_instrument_panel.py` (note 29). `tests/conftest.py`: five names in its lists, by
  its own rule (TuningNotes).

### 1.1 The pilot's switches the step makes real, by name

- **`?view=webgl` and the key g:** the WebGL view over the SVG's, and back. Off by default.
- **`&light=1` and the key u:** the sun's light, now always on in the WebGL view, from the sun's
  stand-in (2). By night the sky's light and the sea's colour are the night's.
- **`&shadow=1` and the key h:** her shadows, now always on with the light by day: her hull's,
  her masts', spars' and sails' on herself. None by night.
- **The pilot's words under the pointer and its passes for the tests,** made the step's
  (`ShipGL.figureAt`, `ShipGL.passes`).

Not made real, and still the pilot's branch's alone: `&orbit=1` (the key O) and `&orbit=world`
(w), `&flash=1` (f), `&sea=1` (v), `&lanterns=` (y), `&scene=1` (k), `&coast=1` (c), `&ships=1`
(e), `&smoke=1` (s), `&aback=1` (a), `&cloth=1` (b) and `&picture=pilot`. In the WebGL view the
guns' flashes and smoke stay the SVG's, drawn under the canvas.

## 2. The sun: a stand-in, named so

The sun for the light is worked in the page (`sunStandIn` in `client/app.js`, `ShipGL.sunAt`),
named a STAND-IN in the code: nothing is served for it. It reads the ship's clock
(`ship_time`), her reckoning's latitude (the snapshot's `reckoning`, her account and never her
truth) and her heading; on the plane, which serves no reckoning, a declared latitude
(`PLANE_LATITUDE_DEG`, 50°, the engine's own default). It never reads `ship.x` or `ship.y`
(asserted, 3). Its errors against the true sun:

- **Her reckoning's error in latitude:** a minute of arc of the sun's altitude at most for each
  mile her account is out north or south.
- **The longitude she has made since the start:** the clock is taken as her own meridian's, and
  the meridian the clock keeps is not served, so the sun's hour angle is out by a degree for
  each degree of longitude made (four minutes of time).
- **The working itself** is `freesail.core.sun`'s (Spencer's series as NOAA gives them), the
  engine's own; the page adds the azimuth, which that module does not need.

The true sun waits for step 2, as nudge 169 has it.

## 3. The payload test: no stated place on the globe

`tests/test_view_payload.py` plays three worlds through the page's own socket and doors and walks
every key of what the view is served: the hello's ship and snapshot, the snapshot a tick sends,
`/api/state` and `/api/ship`.

- **On the sphere** (the encounter), her account is set a mile north-east of her truth at the
  departure (the account, its track, its noon mark and the master's slate together), and ten
  minutes sailed. Each key whose name bears on a place is held to a declared reason (`SPHERE`):
  the account's latitude, longitude, track and doubt; the run since noon by the account's
  speeds; a mark the lookout has in sight by the point it is said by and the eye's estimate; a
  stranger's bearing and the eye's estimate of her distance (a sight she is owed); where aboard
  a person, a boat or a flag is, in words. `ship.x` and `ship.y` are None. No number anywhere is
  within a tenth of a mile of her true latitude or longitude, or within a metre of her true run
  from the start, and no words are her true place.
- **On the plane**, `ship.x` and `ship.y` are her run from the start: exempt, declared. The
  ground is asserted: the plane world carries no reckoning, no latitude or longitude anywhere,
  and no chart (`/api/chart` is refused), so there is no point whose place the page holds.
- **The observer's** reckoning is the view's own place by design (`view: true`), with no doubt
  and no hull followed: declared, and asserted to be so.
- **`/api/ship`** is her parts, their sizes and places in her own frame, and her gear's states:
  no key names the globe, and eleven minutes' sailing on, every leaf but a sail's state, a line's
  haul and a yard's brace is as it was at the start.
- **The view reads no `ship.x`:** neither `client/shipgl.js` nor `client/app.js` reads `ship.x`
  or `ship.y` (their code without comments), and `shipgl.js` reads no snapshot at all.

**It fails where it should.** Two plantings in the engine's files of the working tree, each put back
byte for byte before the commit (`cmp`, and `git status` clean): `ship.x` served on the sphere (the
test fails: her run, -378.4 m, not None), and the lookout's true distance put back into the
lookout's readings, as before package 37j (the test fails on the undeclared
`snapshot.lookout.items[].distance_m`, and the marks' test on the Lizard's).

## 4. A finding for the lead: the log's lookout lines

**The log's lines carry a mark's true distance and bearing, and with the chart's places they give
her true place to within a few metres.** `freesail/world/lookout.py`, `_line_data`, keeps a mark's
true `distance_m` and its bearing to a tenth of a degree in the data of the log's line, "for the
record (the log is the author's and the tests')". The page is sent the log: the hello's `log`
(`Driver.shown_log`), each event message and `/api/log` carry every line's data. `/api/chart` serves
every mark's place. Measured on the encounter after ten minutes, her truth 49.8501° N, 5.2000° W:

| Mark | Its place on the chart | Bearing | `distance_m` | Her place from it |
|---|---|---|---|---|
| The Lizard | 49.9594, -5.2067 | 357.7° | 12,166 | 49.8501, -5.1999 |
| The Beast | 49.9624, -5.1869 | 4.3° | 12,530 | 49.8501, -5.2000 |
| Rill Point | 49.9780, -5.2430 | 347.8° | 14,552 | 49.8501, -5.2000 |
| Cadgwith Cove | 49.9890, -5.1770 | 6.1° | 15,533 | 49.8501, -5.2001 |
| Penzance | 50.1180, -5.5330 | 322.0° | 37,898 | 49.8494, -5.2058 |

It is the leak package 37j took out of the readings (`_data`'s own words: "the true distance and
bearing of every landmark in sight, which with the chart's own places is the true position"),
still in the log's line. By nudge 169's words it is a stated place: an offset from a point whose
place the page holds. No page script reads a line's data but a block's lines and a roll-up's
ticks, and the lines' words give the eye's estimate and the point; but the data are in the
messages all the same, for the browser's own tools or any client of the socket or `/api/log`.

**Not mended here.** The mend lives in the engine (`_line_data`, or the log's way to the page),
outside step 1 (client/ and tests/ only; the fingerprint equal); by the stop rule that file is
not edited. **The payload test does not walk the log:** the plan's section 7 names what the view
reads (the hello's snapshot and `/api/ship`), and the log's lines are not the view's payload.
Walked over the log as well, the test fails on this hash on `log[].data.distance_m` of the
lookout's marks. The lead's ruling is owed: whether the log is held to the same rule, and then
the engine's mend and the walk widened.

## 5. Note 29

`client/instruments.js`: the work in hand (the evolutions) is drawn by its own part
(`renderEvolutions`), and the knowledge's greying last (`renderKnowledge`), so that below and asleep
the panel's rows not to be had where the player's person is are greyed with the rest and none is
listed: "not to be had in the cabin". On deck every evolution is listed. The test
(`tests/test_instrument_panel.py`) runs the panel's script under node with a stand-in page over the
game's own snapshots, on deck and below. The engine still serves the evolutions while the player's
person is below (`queries.py`, package 99's): the page no longer shows them; whether it should serve
them is the engine's matter.

## 6. Where the step differs from the plan

- **Her shadow on the sea is not seen.** The plan has her shadows on herself and the sea. In the
  level orthographic view the sea is seen edge on, so its band is drawn flat, under everything
  and written to no depth, and takes no shadow. A shadow on the sea waits for a view that looks
  down on it (the pilot's orbit, not made real).
- **Her hull is kept from her third snapshot, not her second.** Her hull's vertices are kept while
  the same figures come again (the hull's form is cached by the projection). Her port lids are
  made anew each snapshot (the action's figures), so the second snapshot finds them new; from it
  on they go with the rest, and the hull is kept from the third. The numbers of a kept hull's
  figures are shifted to the skeleton's now in the shaders (`uNumShift`), so a rig whose figures
  change before the hull keeps it.
- **The depth checker's two mends** (TuningNotes): a sail cut at its mast judged on its whole sail's
  surface, and a strip of her side cut as the form cuts it. Each was a fault of V-d's checker, not
  of the view: on the same views V-d's checker found 3.449 m² at the worst (the tartane's), and
  3.108 m² for the 74 from dead astern.
- **The caption wraps** past its least size (9 px) at a window too narrow for it, where the plan
  said fitted to the width.
- **The tiers.** The plan put the pictures "in the slow tier as `tests/test_pictures.py` is";
  that file's two tests are in the fast tier. The poses' pictures are in the slow tier as the
  plan says, the depth checker and the tests that serve a game and the payload's two scenario
  worlds by the conftest's own rule; the dashes, the figures' words, the kept hull, the plane's
  payload and the static check are in the fast tier.
- **The dashes** are measured on the fore topsail drawn alone: among her other sails, from her
  beam, the sails before it cover its outline.

## 7. Measures

- **The model's picture** (`FreeSailApp.picture('ship', …)`, the SVG's, as the model captains
  are given it), the frigate off Falmouth (`tests/test_pictures.py`'s game), held, 960 by 720, on
  the base and on the hash. A showing, not a test:

  | Facing | Base | Hash |
  |---|---|---|
  | Her leeward (90°) | aa176b538e25349c, 127,697 bytes | aa176b538e25349c, 127,697 bytes |
  | 90° | aa176b538e25349c | aa176b538e25349c |
  | 200° | 9ed6a4211eb91c48, 135,224 bytes | 9ed6a4211eb91c48, 135,224 bytes |
  | 315° | e9c64f5e432703ab, 152,989 bytes | e9c64f5e432703ab, 152,989 bytes |

  (The first sixteen hex digits of each PNG's SHA-256.)
- **Frame times** on the suite's software card (SwiftShader), the fixed view and with light and
  shadows: TuningNotes has the table. In short, a turn of the view takes 7.5 to 23.5 ms fixed and
  13.6 to 46.6 ms lit, and a new snapshot 9.2 to 36.6 ms fixed and 23.9 to 77.6 ms lit (medians, the
  tartane to the three-decker and the 74).
- **The depth checker:** on the 118 views, the worst 0.045 m² (the bound 0.1) and the least cover
  0.9944 (the floor 0.99), against the painter's 0.00 to 137.81 m² on the same views.

## 8. Poses for the pictures

The pictures are the coordinating session's. The poses worth looking at, each at `?view=webgl`
or in the depth checker's page (`tests/test_ship_gl_depth.py`, `POSES`):

- The three-decker in light airs from 315°, heeled: the depth buffer against the painter's
  worst (137.8 m² for the painter).
- The tartane with her bouffette from 80°: V-d's figure eight, drawn whole.
- The hermaphrodite brig in light airs from 315°, heeled: the step's worst view (0.045 m², her
  fore lower studding sail by her head).
- Any pose by night (`NIGHT_SUN` in `tests/test_ship_gl.py`): the sun 20° below, no shadows.
- The frigate off Falmouth at a window of 560 px: the caption's band fitted.
- The fore topsail blown out: dashed as the stylesheet has it.

## 9. Carried to the plan of the steps

This step builds none of these. I write each into the plan of the steps the next time it is
written:
- **Fault 86** (the lead's nudge 179): the xebec's bow drawn as her sheet has it.
  - The view closes a head whose top stands under the rail at the stem as a knee, level back to
    the stem. That is right for the tartane's beak and stands above the xebec's rising beak, whose
    `head_m` is filed as the beak's upper edge.
  - When the package draws the ships from their files, her bow is one of the pictures put to the
    owner. The pose: her bow abeam to leeward, unheeled, under plain sail.
  - The measures are in the viewer's report, 2026-12-10, on the viewer's xebec branch (5191ea4).
- **Nudge 184, beside fault 86:** when the view draws the ships from their files, the owner is
  shown three things together:
  - the xebec's bow;
  - the polacre's bow: her bowsprit heeled on deck at the fore mast, steeved 15 degrees, and her
    three head stays to it;
  - the polacre's wale at a carried depth, the owner's to choose from the picture.

  The measures of her bow are in the viewer's report on the viewer's polacre branch.
- **Nudges 173 to 175:** the smoke, for step 4.
- **Nudge 176:** the page "the damage drawn", a document on the pilot's branch.

---

# Package 135, the keys hash: the chart's letters go as keys (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 208, item 1,
on the keys page (`docs/design/Plan-Package135-Keys.md`, section 3), with the owner's word of
V-g47 and the lead's nudges 206 and 207, and nudge 210 brings it to the trunk as it now stands.
The keys page and the plan carry nudge 208's rulings on `pkg-135-plan` (section 4). This report
follows step 1's at the end of this file, so that it meets no other step's report at the file's
head (section 3).

## The hash after the page's reader (nudge 219)

The lead's nudge 219: the page's reader passes the hash with findings, and asks three things in
one commit on `pkg-135-keys`, named again.

- **The hash:** the commit that adds this section, on `pkg-135-keys`, one commit on 695a5bcb (the
  report on 65f3d4ab, below). It holds the code, its test and this report together.
- **1. The note's Escape, made true.** The note's button puts the focus in the note's words
  (`#mark-note-text`), and the page's `keydown` leaves a key typed in a field to the field, so
  Escape there did nothing, though the button's title says "(Escape puts it down)". Mended at that
  cause in `client/app.js`: Escape typed in the chart's own fields, the note's words and the
  ring's miles (`#mark-ring-nm`), puts the chart's tool down, as it does outside the boxes. The
  ring's field is in the same case when the player types miles in it, so it is mended with the
  note's. The words typed in the field stay; the list of marks stays open.
  - **Its test:** `test_escape_in_the_charts_own_field_puts_its_tool_down`, for the note (its
    button, then the letters r, l, o, n and m typed as the note's words) and for the ring (the
    list opened, the ring picked, 2 miles typed in its field). Escape puts the tool down, and the
    field keeps its words.
  - **With the mend undone,** both cases fail, and the other five tests pass.
- **2. Each test from its own start.** The browser and the game's server are still started once
  for the module, but each test now opens the page anew (a fixture of its own), and the fixture
  holds the start: no tool in hand, nothing laid, the list shut, the view at her lee side and the
  order box empty. The Escape tests pick their tool by its button from there.
  - **With `MAP_KEYS` put back** (its line and its branch in the `keydown`, as the trunk had
    them), the two cases of the letters' test fail, and the other five pass: the brackets', the
    two of Escape outside the boxes, and the two of Escape in the fields.
- **3. The sentence on g** in section 3 is set right: on this hash g is 1b's, bound only on a
  page opened with `?view=webgl`.
- **`git diff --stat 695a5bcb`** of the code:

  ```
  client/app.js           |  9 +++++++
  tests/test_page_keys.py | 71 ++++++++++++++++++++++++++++++++++++++-----------
  2 files changed, 64 insertions(+), 16 deletions(-)
  ```

  `node --check client/app.js` passes; `ruff` passes on the test file.
- **Run on it** (`python -m pytest -n 4 --slow`): the page's tests run on 65f3d4ab, with
  `tests/test_view_payload.py`. 172 passed, none failed or skipped, in 5 minutes 12 seconds:
  `tests/test_page_keys.py` (7), `test_browser_probe.py` (13), `test_harbour.py` (52),
  `test_server.py` (61), `test_ship_gl.py` (22), `test_ship_gl_depth.py` (7), `test_pictures.py`
  (2), `test_view_payload.py` (6), truth 7-448 and the director's browser test. 1b's test of g
  on the plain page and under the switch is among them, and passes.
- **Their time:** the seven keys tests took 6.7 s together on one worker, the first 1.77 s and
  each other 0.64 to 0.93 s, a page opened for each. Alone in a fresh process, the first test's
  setup took 9.76 s, the process's first world among it.
- **No harbour or browser test of the base failed** on the tree with my files.

## The one hash, with step 1b merged in (nudge 217)

The lead's nudge 217 found that fc78ef12 does not merge on step 1b, and asked for 1b merged into
this branch, the hunk resolved, and one hash named.

- **The hash:** 65f3d4ab on `pkg-135-keys`, 1b's 5d5794fa merged into this report's commit
  (31573621) as a merge commit. The report's addition here is the commit after it, and nothing
  else.
- **The hunk:** in `client/app.js` at the page's `keydown`, as section 3 below foresaw. Kept: 1b's
  branch for g, guarded by `glView.key`, with its comment. Dropped: the four lines of `MAP_KEYS`.
  The comment above the `keydown` now names g as 1b's tester's key, behind `?view=webgl` alone.
  `client/index.html` merged cleanly. `node --check client/app.js` passes.
- **`git diff --stat 5d5794fa 65f3d4ab -- client tests`** names this hash's three files, and the
  rest of the difference is this report:

  ```
  client/app.js           |  25 ++++---
  client/index.html       |  13 ++--
  tests/test_page_keys.py | 194 ++++++++++++++++++++++++++++++++++++++++++++++++
  3 files changed, 215 insertions(+), 17 deletions(-)
  ```

- **`core.world.fingerprint_of`:** cb40e7e5f208a654, the trunk's at 35387758, the same as 1b's
  and fc78ef12's.
- **Run on it, as nudge 217 asks** (`python -m pytest -n 4 --slow`, the same files as on
  fc78ef12):
  - **`tests/test_page_keys.py`:** its five tests pass. The letters typed outside the order box
    change nothing, the brackets and `\` turn the view and bring it back, and Escape puts the
    chart's tool down.
  - **1b's test of g,**
    `test_the_svg_is_the_default_and_the_webgl_view_is_behind_its_switch`: passes. On the plain
    page g and `]` leave the SVG drawing her and no canvas; under the switch g turns the view off
    and on. 1b's other test that presses g, `test_the_words_under_the_pointer_are_the_svgs`,
    passes too.
  - **The page's tests run on fc78ef12, now 164 with 1b's four:** 164 passed, none failed or
    skipped, in 5 minutes 22 seconds. The 164 are `tests/test_browser_probe.py` (13),
    `test_harbour.py` (52), `test_server.py` (61), `test_page_keys.py` (5), `test_ship_gl.py`
    (22), `test_ship_gl_depth.py` (7) and `test_pictures.py` (2), with truth 7-448 in
    `tests/test_known_truths.py` and the browser's test in `tests/test_director.py`.
  - **And `tests/test_view_payload.py`,** which reads `client/app.js` and which 1b changed: 6
    passed.
- **Not run:** the slow tier whole, not asked of this hash (nudge 217), and the fast tier whole,
  which ran on fc78ef12 (section 0 below) and is the cloud's on the staged tree.
- **No harbour or browser test of the base failed** on the tree with my files.
- **The stand-by test** that failed in fc78ef12's fast tier (section 0 below) is package 128's,
  its third step's line 3 (nudge 217).

## 0. The hash before nudge 217 (fc78ef12), and its tiers

- **The hash:** fc78ef12 on `pkg-135-keys`, the trunk at 35387758 merged into the keys commit
  9e9f0f1d as a merge commit (nudge 210). 9e9f0f1d is one commit on the trunk at 77ad9770. This
  report is the commit after fc78ef12, and nothing else. The trunk since 35387758 (at 9fcb4736
  now) has changed documents only.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the trunk at 35387758 and on the hash (and
  on the trunk at 77ad9770). Equal.
- **`git diff --stat 35387758 fc78ef12`** names only `client/` and `tests/`, the same three files
  as the keys commit's own (`77ad9770..9e9f0f1d`):

  ```
  client/app.js           |  24 +++---
  client/index.html       |  13 ++--
  tests/test_page_keys.py | 194 ++++++++++++++++++++++++++++++++++++++++++++++++
  3 files changed, 214 insertions(+), 17 deletions(-)
  ```

  Nothing of the WebGL view: `client/shipgl.js` is untouched, and in `client/app.js` the branch
  for g is step 1's, as the trunk has it. No ship file, and nothing under `docs/agents/consent/`.
- **The tiers on the hash,** on fc78ef12 with its tree clean:
  - **Fast tier** (`python -m pytest -n 4`, in chunks of 13 files): 10,595 tests, 10,593 passed,
    1 failed and 1 xfailed, none skipped, in about 67 minutes. The xfail is the base's mark, in
    `tests/test_agents.py`. Against step 1's 10,590, the 5 more are this hash's.
  - **The one failure is the base's, and is said here as the brief asks:**
    `test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it` in
    `tests/test_mcp_server.py`.
    - **What it pins:** the words "this call waited 0 seconds", for a stand-by whose bridge waits
      0.4 s (`wait=0.4`, `slice_s=0.2`). The server words the seconds a call waited rounded to
      the whole second (`_seconds_words`), so the words turn to "a second" at 0.5 s.
    - **Measured** by logging each figure the server words, in twelve runs of the test alone:
      the call waited 0.429 to 0.552 s, the game's last poll running past the 0.4 s by up to
      0.15 s. Every run over 0.5 s failed, and every run under it passed.
    - **On both trees:** alone, with the machine quiet, it failed 5 runs in 10 on this hash and
      4 in 10 on the trunk at 35387758, which has none of this hash's files. Under the tier's
      load it failed 7 in 16 on the trunk. It passed in 1b's fast tier this morning, and in the
      push check's six jobs on this hash.
    - **Not this hash's to touch:** neither the test nor `freesail/agents/mcp_server.py` has
      changed since 17 November, and both are outside the card (`client/` and its tests).
    - **What it needs:** the test to hold the clock the server reads (`time.monotonic` in the
      bridge's `_wait`), so the words are exact whatever the poll's overrun. Loosening it to take
      either word would not do. The lead's to place.
  - **The page's tests with `--slow`, not the slow tier whole:** each of these files whole, its
    fast and its slow tests: `tests/test_browser_probe.py`, `test_harbour.py`, `test_server.py`,
    `test_page_keys.py`, `test_ship_gl.py`, `test_ship_gl_depth.py` and `test_pictures.py`, with
    the page's test in `tests/test_known_truths.py` (truth 7-448) and the browser's in
    `tests/test_director.py`. 160 tests, 39 of them in the slow tier only: 160 passed, in 5
    minutes.
  - **Why not the slow tier whole:** it takes 2 hours 35 minutes here, and this hash changes nothing
    the rest of it reads. Its files are `client/` and one test file, and its world fingerprint is
    the trunk's. A search of the slow tier's 85 files for a test that opens the page or reads
    `client/` found these; the others it found read files of `client/` this hash does not change, or
    are in the fast tier, which ran whole. The slow tier ran whole this morning on 1b's 5d5794fa,
    whose `freesail/`, `data/` and `tools/` are the same as this hash's. If the lead wants it whole
    on this hash, it runs on the lead's word.
  - **No harbour or browser test of the base failed** on the tree with my files.
  - **The push check** (six jobs) on fc78ef12 passed.

## 1. What changed in today's view

**The finding** (the keys page, section 1). `client/index.html` said "the keys work while the
chart has the focus", but `client/app.js` bound the chart's letters on the whole page: anywhere
outside the order box and the other boxes, without Ctrl, Meta or Alt. A letter typed after a
click on the chart, the ship's view, the log or a button changed the chart's tool. The lead's
nudge 208 calls it "the accident the owner names".

- **`client/app.js`:** `MAP_KEYS` and its branch in the page's keydown are gone. The chart's
  buttons call `mapTool` as before. Package 37n's head comment and the chart tools' comment no
  longer name the letters, and a comment above the page's keydown says which keys stay and why.
- **`client/index.html`:** the chart's five buttons lose "(r)", "(l)", "(o)", "(n)" and "(m)"
  from their titles. The three that lay a mark (line, ring and note) say "(Escape puts it
  down)". The comment says the tools are their buttons and Escape puts one down.
- **What stays, each never typed in an order:**
  - Escape puts the chart's tool down;
  - `[` and `]` turn the ship's view a point at a time, in today's view (the owner's word,
    nudge 207);
  - `\` brings it back to her lee side. It is kept by the lead's ruling (nudge 208), told to the
    owner and the owner's to overturn. If it is overturned, three things go together: the
    branch for `\` in the page's keydown, the words "\ returns to leeward" in the ship's panel
    head, and the backslash's half of the brackets' test.

  The panel head's words, "[ and ] turn the view; \ returns to leeward", are unchanged.
- **Escape in the chart's own fields** (nudge 219): typed in the note's words or the ring's
  miles, it puts the chart's tool down, as the buttons' titles say.
- **The boxes' own keys are untouched:** the order box's Tab, Escape, Enter and arrows, and the
  harbour door's Enter.

## 2. The tests (`tests/test_page_keys.py`, new)

The game's own server runs on a free port with the frigate off Falmouth (`lesson-falmouth`,
begun, the clock held). Its page is opened in the Chromium that Playwright finds, as the
pictures' test finds it. The tests skip cleanly where Playwright or the browser is missing.
- **`test_the_charts_letters_typed_outside_the_order_box_change_nothing`,** with the focus on the
  chart and then on nothing. Pressing r, l, o, n and m changes none of these: the chart's tools,
  its laying, the list of marks, the ship's view's bearing, or its caption. Typed in the order
  box, they are the order's letters and nothing else.
- **`test_the_brackets_turn_the_ships_view_a_point_at_a_time_and_the_backslash_brings_it_back`:**
  - the panel head says the keys;
  - `]` turns the view;
  - `[` twice turns it two points back (π/16 each);
  - `\` brings back the first view, caption and all.
- **`test_escape_outside_the_order_box_puts_the_charts_tool_down`,** for the line and the ring:
  the tool is taken by its button, and Escape, with the focus on the button, puts it down.
- **`test_escape_in_the_charts_own_field_puts_its_tool_down`** (nudge 219), for the note and the
  ring: Escape typed in the field puts the tool down, and the field keeps its words.

Each test opens the page anew, from the start its fixture holds (nudge 219).

**Against the trunk's page:** the trunk's `client/` with this test file, each test in a process of
its own, at 77ad9770 and again at 35387758 (step 1 joined). The same at both:
- **The letters' test fails, with the focus in both places.** The rose, the note and the list of
  marks are left open:
  `{'active': ['#btn-map-rose', '#btn-map-note', '#btn-map-marks']} != {'active': []}` and
  `{'marksHidden': False} != {'marksHidden': True}`.
- **The brackets' and Escape's tests pass** on the trunk and on the hash. They pin what is kept.

**Their time.** On fc78ef12 the page was built once for the module; since nudge 219 the server
and the browser are, and each test opens the page anew (the time on the hash is above).
- **Alone in a fresh process,** its setup took 6.08 s. In a run timed part by part, the
  process's first world took 3.77 s (a later world in the same process takes about 0.4 s), the
  server 0.35 s, the browser 0.67 s and the page 1.44 s.
- **In the fast tier:** the five took 5.53 s together, on one worker by the conftest's
  group: the first 4.16 s, the page built in it, and each other 0.12 to 0.53 s. None passes the
  conftest's 5 s in the tier, though the module's setup alone in a fresh process does (6.08 s).
  The trunk's `tests/test_pictures.py`, a browser module like this one, stands in the fast tier
  with its first test at 11.77 s in this tier. `tests/conftest.py` is outside this hash's card,
  so the module is not listed among the slow tests; the lead's to rule.

## 3. Joining the trunk, and 1b

- **The trunk's merge (fc78ef12) met one hunk of `client/app.js`.**
  - **What met:** step 1 put the key g in the page's keydown right after the chart's letters, and
    this hash takes the letters out.
  - **The mend:** step 1's branch for g kept, and the four lines of `MAP_KEYS` dropped.
    `client/index.html` merged cleanly.
  - **On fc78ef12:** `node --check` passes. The five tests here pass, and so do the two tests of
    the trunk's that press g (`test_the_svg_is_the_default_and_the_webgl_view_is_behind_its_switch`
    and `test_the_words_under_the_pointer_are_the_svgs`).
- **1b meets this hash at the same hunk.** `git merge-tree` of fc78ef12 with 1b's 5d5794fa (1b with
  the trunk merged in; its report is 930d6148) names `client/app.js` alone. 1b changes the line for
  g and its comment, next to the four lines this hash takes out. Whichever of the two joins second
  takes the same mend: 1b's branch for g, and no line of `MAP_KEYS`. Tried before the trunk's merge,
  on 1b's 54731515 with this hash's diff applied and the hunk so mended, in a scratch tree with
  nothing committed: `node --check` passes, and the five tests here and 1b's two tests that press g
  pass.
- **g on this hash is 1b's** (nudge 217's merge): bound only on a page opened with
  `?view=webgl` (nudge 191 (d)), and dead on the plain page, as 1b's test holds. The trunk binds
  it on every page (step 1's) until 1b joins it. So on this hash no letter typed outside the
  order box does anything on the plain page.
- **This file, `docs/design/Report-Package135.md`:** 1b's report goes at the file's head, before
  step 1's. This one goes at its end, after step 1's, so the two meet nothing in this file,
  whichever joins first.

## 4. The plan

The keys page and the plan carry nudge 208's rulings on `pkg-135-plan`, at 8c8253b9 and since at
22717730, which adds nudge 212's land heights to the plan's steps 7 and 14:
- `\` kept by the lead's ruling;
- the fixed view a choice, a control on the page beside the orbit's lock;
- the harbour's visual settings as step 3b, a small hash of its own right after step 3, under the
  three conditions. Step 3 lays the one place where the page reads each part's switch. Each later
  step reads its part's setting there, beside its switch, and no step comes back. Placed after
  step 9 instead, the step would reopen six parts and stand before the owner's word on the
  default view.

# Package 135, the credits hash's second pass: the chart's words from the harbour's state (report)

The pilot's builder, 12 December 2026, for the lead. The brief is the lead's nudge 241, one
list for the tab at fa7cf2c6, with nudges 242 and 243 on the game's own licence. Step 2's tiers
run undisturbed meanwhile, and step 3's rulings come first; the tab's tiers come last (section
0). The credits hash's first report follows this one, unchanged.

## 0. The hash, and what is owed

- **The commits on `pkg-135-credits`,** on the first pass's report (0902552a):
  - e7205529: nudge 241's mends, A1 to B4, with their tests;
  - 526c1eaa: the trunk at 9ea0942e merged in, as nudge 243 asks: the game's `LICENSE`, the
    README's section on it and `pyproject.toml`'s licence came in, and nothing met;
  - 068bf3b5: the game's own licence in the tab and the download (nudges 242 and 243);
  - this report is the commit after 068bf3b5, and nothing else.
- **`git diff --stat 9ea0942e 068bf3b5`** names the first pass's files and three more, each ruled
  in by name: `freesail/ui/harbour.py` (B2's one field), `tools/bundle.py` and
  `tests/test_downloads.py` (A3, and nudge 243 with them).

  ```
  README.md                        |   2 +-
  client/harbour.html              |  23 ++++
  client/harbour.js                |  44 ++++++++
  client/style.css                 |   5 +
  docs/design/Report-Package135.md | 135 +++++++++++++++++++++++
  docs/primer/01-the-ship.md       |   2 +-
  freesail/ui/harbour.py           |   5 +
  tests/conftest.py                |   6 +
  tests/test_downloads.py          |  59 +++++++++-
  tests/test_harbour.py            |   2 +-
  tests/test_page_credits.py       | 331 ++++++++++++++++++++++++++++++++++++++++++++++
  tools/bundle.py                  |  29 +++--
  12 files changed, 627 insertions(+), 16 deletions(-)
  ```

- **The rules' fingerprint moves:** 381903ddecbc68dc on the trunk at 9ea0942e, 8b4251fcd86eeadf
  on 068bf3b5. It hashes every module under `freesail/`, and `freesail/ui/harbour.py` gains the
  one field. No rule of play changes: a save made on the trunk loads here, its stamp told apart.
- **Tiers: owed, and not run here yet.** By the order of nudges 241 and 243 they come after step
  3's, by themselves unless 3b is ready by then. This push is a safe copy, its cloud run
  cancelled. What has run, by the file, is in section 6.

## 1. A1 and B2: the chart's words from the harbour's own state

- **The field:** `Harbour.game_state` (`freesail/ui/harbour.py`) gains `chart_sources`: the words
  the chart names its sources by (the manifest's `attribution`, as `/api/chart` serves it), or
  None where the world has no chart. Whether there is a chart is the world's own to say.
- **The tab** reads that field from `/api/harbour/state`, which the page already reads every 1.5
  s. It asks for neither `/api/state` nor `/api/chart`.
  - On fa7cf2c6 it asked `/api/state` and then, where the state had a reckoning, `/api/chart`:
    4,313,883 bytes as JSON on Falmouth, for 835 bytes of words.
  - The field is those 835 bytes in each reading of the harbour's state.
- **A1:** a world with a position and no chart region has a reckoning and no chart. On
  fa7cf2c6 the tab took the reckoning for a chart, asked for it, was answered 404 and showed "The
  chart's sources could not be read: ...". It now says the game has no chart.
- **The words with no chart** were "This game has no chart: she sails the open plane, so no
  chart's data are shown in it and no chart's sources are named." A position alone is not the
  open plane, so they are now "This game has no chart, so it shows no chart's data and names no
  chart's sources."
- **The pins B2 moves** are all in `tests/test_page_credits.py`, old beside new:

| The pin | fa7cf2c6 | Now |
|---|---|---|
| what the tab asks for | `len(asked) == 1`: `/api/chart`, once | `asked == []`: neither `/api/chart` nor `/api/state` |
| where markup is planted | `/api/chart`'s `attribution` | `/api/harbour/state`'s `game.chart_sources` |
| a world with no chart | started=False, a plain world, one case | three cases, below; the same name |

## 2. A2: a failure said in the game's words

- On fa7cf2c6 a failure showed the machine's words after "The chart's sources could not be
  read: ", such as "Failed to fetch" and "Unexpected token '<', "<html>Bad "... is not valid JSON".
- Now it says "The chart's sources couldn't be read just now. Open the tab again to ask for them
  once more." Choosing the tab again asks again.
- Once refused, the tab does not fill itself from the next reading of the state. The words say to
  open it again, so that is the road, as the order has it.

## 3. A3, and the game's own licence (nudges 241, 242 and 243)

- **The licences' texts go with the download by that folder:** `GAME_DIRS` gains
  `docs/references/licences` (six files). The download carries them at
  `game/docs/references/licences/`.
  - The chart's manifest already names each text by that path (`licence_text`), and the tides'
    file names its own the same way, so the manifest's word is now true in the download too.
- **The tab's sentence** names one place, true in both: "each licence's own text is kept among
  the game's files, in docs/references/licences: in the game's repository, and in the download's
  game folder."
- **The game's own** (nudge 243): the tab now says "FreeSail is free to play, study, change and
  share for any purpose that is not commercial, under the PolyForm Noncommercial License 1.0.0.
  Its terms, and the notice that goes with them, are in the file LICENSE that comes with the
  game. It is not to be sold or used commercially without the leave of the FreeSail authors."
  There is nothing of MIT and nothing of `pyproject.toml`.
- **The download** carries `LICENSE` among the game's files, beside the README
  (`GAME_FILES`). Its `LICENCES.txt` says "FreeSail itself: the game in game/, under the PolyForm
  Noncommercial License 1.0.0. Its terms and its notice are the file LICENSE beside the game's
  README, in game/." That replaces "under the MIT licence its pyproject.toml names".
  - Its head now says that the game's own licence, and the chart's and the tides' sources', go
    with the game, not in `licences/`.
- **No file gains a licence header,** and `pyproject.toml` is the trunk's.

## 4. B1, B3 and B4

- **B1:** with no game in play the tab says "No game is in play. Begin one, and the sources of
  its chart are named here."
- **B3:** the note at the head is "The sources the game is built from. They're named here so that
  they stay out of the way of play." The fonts' sentence is "The letters are drawn in your
  computer's own fonts."
- **B4, whether the words follow a game changed with the tab left open:**
  - on fa7cf2c6, no: they were asked once when the tab was opened and kept until it was opened
    again;
  - now, yes: while the tab is open and read, each reading of the harbour's state sets its words
    again. A game begun or ended under it is said within one reading, 1.5 s. The test below
    begins one and ends one with the tab left open.

## 5. Fault 114 is not this hash's

The arrow keys between the tabs, and saying to a screen reader which tab is chosen, are for the
next hash that touches the harbour's head, likely 3b. They are planned there and not built here.

## 6. The tests, old beside new

- **`tests/test_page_credits.py`,** seven tests, run whole here with `--slow`:
  - the tab read by the keyboard, as served: the words whole, nothing asked of the chart or of
    the game page's state, and the notices' new words (MIT and `pyproject` absent);
  - markup planted in the state's words is shown as text;
  - a world with no chart says so and asks for none, in three cases. Each case then changes the
    game with the tab left open (B4):
    - no game in play: begin a bare cutter, and the words follow to "has no chart";
    - a game on the open plane: end it, and they follow to "No game is in play.";
    - a game with a position alone (A1): the same;
  - a failure to read the words, in two cases (A2): no answer at all, and an answer of HTML, not
    JSON. Each is said in the game's words, then read once the tab is chosen again.
- **On the new tree:** 7 passed. The three no-chart cases take 5.4 to 5.7 s each and are already
  in the slow tier by their name's listing in `tests/conftest.py`. The failure's two use
  `charted`, slow by its fixture. `tests/conftest.py` does not change.
- **On fa7cf2c6's `client/harbour.js`, `client/harbour.html` and `freesail/ui/harbour.py`, with
  these tests:** all 7 fail, each for its item:
  - the tab read by the keyboard: `pyproject` among the notices;
  - planted markup: the words are the chart's, unplanted, because the tab read `/api/chart`;
  - no game in play: "No game is in play." is not in the old words;
  - the open plane: the words did not follow the ended game in 20 s;
  - a position alone: refused, after asking `/api/chart` and being answered 404;
  - no answer: "The chart's sources could not be read: Failed to fetch";
  - an answer of HTML: "...: Unexpected token '<', "<html>Bad "... is not valid JSON".
- **`tests/test_downloads.py`, truth 7-801,** two tests:
  - the download ships the game by its rule: every licence text that the chart's manifest and
    the tides name, by that name, is among its files; and its `LICENCES.txt` names the folder,
    the game's licence and the file;
  - new: the game's own licence ships, and nothing of the game says MIT. `LICENSE` is in the
    bundle's list, and the trunk's file is the PolyForm licence. No text of the game a download
    ships (the served pages among them), no start page or launcher at its top, and not its
    `LICENCES.txt` says MIT as a word.
    - The libraries' own notices are their files, copied whole into the download's
      `licences/` at the build. They are not among these, and the test leaves them alone.
  - Both pass. Run against older bundlers:
    - fa7cf2c6's: the first fails, because five of the named texts are not among the files;
    - e7205529's (A3 built, before nudge 243): the first fails on `LICENCES.txt`'s words, and
      the second on `LICENSE` missing;
    - with `LICENSE` alone taken out of `GAME_FILES`: the second fails on it.

# Package 135, the credits hash: the chart's sources in a tab of the harbour (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 230: the tab
ruled as the plan proposed it (`pkg-135-plan` at 7470f528, section 12), after the owner's word in
nudge 228 that the chart's sources go off the chart. The line on the chart (`pkg-135-attribution`
at 97d17b2d) is neither merged nor reworked. This report follows the keys hash's, at the end of
this file.

## 0. The three files the card did not name, ruled in

- **Stopped at 84b6ded6, and ruled in since.** A sixth tab fails a test of the trunk's:
  `test_the_primer_and_the_readme_name_the_tabs_and_the_first_game_the_page_has` in
  `tests/test_harbour.py` (package 96b, step 11) asserts the page's tab buttons are the five and
  that `README.md` and `docs/primer/01-the-ship.md` name each tab in bold. The lead ruled the
  three in by name in nudge 233, as asked, and no wider. This hash changes them so:
  - `tests/test_harbour.py`: that test's list of tabs gains `"credits"`, and nothing else in the
    file moves. The pin moves with the page, and nothing is loosened;
  - `README.md`: one clause after **settings**: "**credits**, the chart's sources and the
    game's notices, kept out of the way of play";
  - `docs/primer/01-the-ship.md`: one sentence after the settings tab's: "**credits** names
    what the chart is built from and the game's notices, out of the way of play".
- **Both files keep their own form.** Each harbour paragraph there is one long line already, and
  the clause and the sentence go into it as the other tabs' do. They are not rewrapped.

## 1. What the tab is, as built

- **A sixth tab, `credits`, after `settings`,** a button as the other five are, reached by the
  keyboard the same way (Tab to it, Enter to open). Nothing new on the game's page; its header's
  `harbour` link already opens the harbour.
- **The focus that can be seen is the browser's own ring,** as the other five tabs have it. No
  rule of `client/style.css` was added for it: measured in Chromium, the credits button has an
  outline of 1 px or more (not `none`) when it is reached by Tab. The test asserts it.
- **The chart's sources, whole, as `/api/chart` serves them,** set as text (`textContent`), never
  as markup, and never copied into the page. The tab follows the served words, so the chart
  session's word on the licences comes with no change here.
- **When it asks.** The tab asks when it is opened, and again when it is opened after the game
  in play has changed. It asks `/api/chart` only when the game's state has a reckoning, as the
  game's page asks (`client/map.js`, `askChart`). A world without a chart answers that route
  with a 404, which Chromium writes to the console as an error. Every scenario of the game has
  both a reckoning and a chart, or neither: measured over all 49 files of `data/scenarios` (46
  with both, 3 with neither). A world with a position given and no chart named would have the
  one without the other; the game's page would ask in vain then, as the tab would. That is the
  trunk's, and no scenario is such.
- **A game with no chart** opens the tab and says so: she sails the open plane, so no chart's
  data are shown and no chart's sources are named. The licences' place and the game's own
  notices stand either way.
- **The page's style:** `.harbour .credits` and its headings and paragraphs, and the served
  words kept as they are written (`white-space: pre-wrap`, `overflow-wrap: anywhere`, so a long
  address breaks at the panel's edge).

## 2. The game's other notices: which the game has, and where I looked

- **The game's own licence: MIT.** `pyproject.toml` says `license = { text = "MIT" }`. The tab
  says so. The download says the same in its `LICENCES.txt` (`tools/bundle.py`, package 130).
- **No licence file in the repository.** There is no `LICENSE`, `COPYING` or `NOTICE` file at
  the root or elsewhere. The MIT licence asks that its notice, with the holder's name, go with
  every copy. Whose name and which year are the owner's to say, and no file of mine.
- **Third-party code or fonts on the pages: none.** `client/` is 16 files, all the game's own.
  None names a licence or a copyright; none has an `@font-face` rule; no file is fetched from
  another server (the client's own rule: no `https://`, no `cdn`). The type is the reader's
  system fonts. The tab says so.
- **What the download carries:** Python (python-build-standalone) and the libraries the game
  runs on, each with its licence, in the download's `licences/` folder, listed in its
  `LICENCES.txt` (`tools/bundle.py`). The tab says so and does not copy them: they are the
  download's, and the game's page from the repository carries none of them.
- **The licences' texts in the repository:** `docs/references/licences` holds `cc-by-4.0.txt`,
  `gebco-terms-of-use.md`, `licence-ouverte-2.0.md`, `ogl-3.0.md` and `shom-ign-histolitt.md`.
  The tab names the folder and the manifest's sources, where each source's licence is named.

## 3. Each licence named in the served words: owed after the chart's merge

- **On the trunk today the served words name no licence.** They name GEBCO's grid and
  EMODnet's DTM, with no licence beside either.
- **Measured on the chart session's manifest (its hash eb163ca7):** with its
  `data/charts/manifest.yaml` put in this tree for the run and taken out after, the three tests
  pass, and the tab shows its words whole. By source, from that manifest's `sources`:

| Source | Its licence (the manifest's `licence_name`) | Named in the served words? |
|---|---|---|
| GEBCO_2025 Grid | public domain | **No**: the citation only |
| EMODnet DTM 2024 | Creative Commons Attribution 4.0 International | Yes, with the change made |
| Copernicus DEM GLO-30 | COP-DEM-GLO-30-F, Full, Free & Open | **No**: its notice only |
| SHOM HOMONIM | Licence Ouverte 2.0 | Not used: "not fetched in this build" |
| SHOM-IGN Histolitt | per-source permission | Not used: "not fetched in this build" |

- **So two sources in use go with their licence unnamed: GEBCO's and the Copernicus DEM's.**
  The two SHOM sources are not in the tiles, so their absence is right. Each name is one clause
  in the manifest's `attribution`, the chart session's; this tab shows it when it is there.
- **Owed:** the check on the trunk once the chart's hash is merged, as the lead's word says. It
  needs no change here, since the tab shows whatever `/api/chart` serves.

## 4. The gate, item by item

- **The words set as text, with a test planting a tag.**
  `test_markup_in_the_served_words_is_shown_as_text_and_never_made_or_run` routes `/api/chart`
  and puts before its words a bold tag with an id, an image with an `onerror`, a closing tag
  and a script. The tab shows those very characters, makes no element, and no `#planted` is in
  the page. With `innerHTML` put for `textContent`, the test fails: measured, then restored.
- **A harbour whose world has no chart:**
  `test_a_harbour_whose_world_has_no_chart_says_so_and_asks_for_none` serves the harbour's own
  no-game world (the plane). The tab opens, says so, names the game's notices, asks
  `/api/chart` nothing, and the console has no error. With the reckoning's check taken out, the
  test fails: the tab asks the chart, the route answers 404, and the tab is refused. Measured,
  then restored.
- **No sleep in a test.** The tests wait on the page's own signs by `wait_for_function`: the
  harbour's `ready`, then the tab's state (`harbour.credits`: "asking", then "read" or
  "refused"). The first build of the tests waited for the server's start with a sleep in a
  loop, as `tests/test_harbour.py` and `tests/test_pictures.py` do; that is mended at its
  cause in this hash (fa7cf2c6). The test binds the socket and listens before the server's
  thread starts, and hands it to the server (`uvicorn.Server.run(sockets=...)`), so the
  browser's first request waits in the socket's queue until the server takes it. Nothing
  waits for the start, and the port is no longer found free and bound again. The three tests
  ran three times on it, all passing (the keyboard's test 6.4 to 6.6 s, its fixture 5.2 to
  5.6 s, the no-chart test 2.7 to 3.9 s, the markup test 2.1 to 2.3 s). Both mutations above
  were measured again on it.
- **Reached by the keyboard, with a visible focus.**
  `test_the_credits_set_down_the_charts_sources_as_served_reached_by_the_keyboard` puts the
  focus on settings, presses Tab and Enter, and asserts the credits button has the focus, a
  visible outline, and its page open; the words are the served words whole, no element among
  them, one request of `/api/chart`, and no console error.
- **The browser tests in the slow list by `tests/conftest.py`:** the Falmouth harbour's
  fixture (`charted`, 5.2 to 6.1 s to build) in `DAY_FIXTURES`, so its two tests go slow with
  it; the no-chart test (2.7 to 3.9 s alone) in `SLOW_TESTS` by name, placed with the tab's
  other two by the lead's ruling. `tests/test_conftest_lists.py` passes. The fast tier leaves
  the three out, and `-m slow --slow` runs them.
- **Both tiers whole on the hash itself** (fa7cf2c6), run here:
  - the fast tier, every test file in 17 runs of 13 files: 10,631 tests, 10,630 passed and 1
    xfailed, the trunk's own mark (`test_agents`, an empty reply at an urgent event);
  - the slow tier, `-m slow --slow`, file by file: 837 tests, 828 passed and 9 xfailed, each
    the trunk's own mark (the catalogue's backing and filling, and eight of the known truths);
  - then every test that opens Chromium, collected and run together: 55 of 55 passed;
  - no test failed, erred or was skipped. The container restarted once while they ran: the
    slow file in hand, `tests/test_range_audit.py`, was cut off and run again whole. No file
    was run again after a failure.
