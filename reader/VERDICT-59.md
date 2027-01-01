NOT YET for `91e6a64151e0d6b3a2ab8da9a5419cba4fe117d3` (package 153, group A, the successor: carried faults 511, 513, 520, 528, 542): ONE MUST, small, of 513. The plain yes (520) passes on its own account, with shoulds.

Second reader, 1 January 2027, against the trunk `be0302cb0`. Scripts and the tried mend: `reader/captains-leave-59/`.

## MUST. The captain who turns in from the deck gives nobody the deck, and no line says so

Truth 7-1152: the officer whose station is held has the deck from the captain's going below. `go below`, the gunroom, the sick berth and a book drafted do it. `turn in` from the quarterdeck does not: `NeedsKeeper` moves him itself (`p.where = self._berth(p)` in `world/needs.py`) and never asks `deck_as_the_captain_goes_below`.

Seen (`deck2.py`): an officer seated without the deck; the captain tired, "turn in": "You turn in below, in the cabin. ..."; he sleeps, the officer has no deck, and "who has the deck" answers that the captain has it. The trunk does the same: a road missed, nothing made worse. I call it a must because it is the ordinary road of the thing changed, and the sleeping captain is the one who most needs the deck held.

**Least mend, tried** (`turn-in-mend.diff`, 14 lines of `needs.py`): the same function asked there, and in `sleep_below` (a model captain standing by asleep, the same line; read, not tried), when he leaves the deck. The line then reads "You turn in below, in the cabin; the deck is given to Mr Pearce. ...", and he has it. On it `test_captains_leave_153.py`, `test_company_left_asleep.py`, `test_orders_places.py`, `test_deck_places.py`, `test_signal_to_a_sleeper.py`, `test_people_places.py`: 202 passed. Test wanted: `turn in` among the three orders of truth 7-1152.

## What was asked

**(i) The two lists.** *Taken that he would not mean:* nothing in what I tried. "Whether to tack ship", "I should like to tack ship": both may stay; "Very well" to either is a captain's leave, and the line says at once what it was taken for. *Not taken, and an officer would ask so:* "should I", "can I", "will you let me", "do you wish me to". "Should I tack ship?" "Yes" means do it, and "whether I should tack ship" is taken already: the two should be one. I would take "should I" and leave "can I" out (it asks of the ship as often as of leave). The rest matter only through (iii).

**(ii) The order is the one asked for.** Held in every case I made: an order in another clause or the next sentence gives none at all. One oddity, in the edges.

**(iii) What the officer is told after a yes that was no leave: NOTHING, by the captain's typed word.** Should 1.

**(iv) The deck on going below.** Sick or asleep (the builder's tests), paused (`deck2.py`): not given, the line says that nobody has it, and it stays so when he is well, woken or resumed, until "you have the deck". A station kept for a client that is gone: should 3.

**(v) The guard on "if", "when" and "or" after the order SHOULD STAY, and here is its test** (`guard.py`). With it taken out a yes gives, each as one order: "make the signal to chase or to tack", "send the boat to the brig or the ship", "shape a course for Brest or Ushant", "send for the carpenter or his mate". The grammar takes any words for a name there.

**(vi) The builder's answer to the play reader is RIGHT** (`oldsave.py`): six saves made on `ce3d50fe6`, with "you may send for him" and without, the captain in the sick berth, in his cabin and on deck. Opened here, the officer may send for anybody in the sick berth's save alone, by the checkpoint alone, and there with the leave or WITHOUT it: the command had passed to him on the older build. When the captain comes on deck the command comes back and he is refused. By the acts he is refused in all six.

## SHOULDS

1. **A yes that was no leave is answered with silence.** A model captain's `answer` says "That is no leave to tack ship: 'you may tack ship' or ... gives it", to both. The player's "tell the officer yes" says it to neither; the officer's next refusal sends him to "ask the captain ...", where he may ask in the same words again. The trunk is as silent, but there a plain yes never was leave and now it mostly is, so both will believe it. Least mend: the line `_answer_as_leave` makes, where the officer's last words to the captain named an order and the word was a plain yes.
2. **"Do not do it" and "never mind" after the yes end nothing.** "No", "wait", "not yet", "hold" and "stop" do, as ruled. By carried fault 296 a word that forbids is never leave, and this leave was made by a word that names no order, so that a forbidding that names none should undo it. Least mend: for a leave that is for once, a "do not" or "never" at the head, with no order after it, ends it as "no" does. ("On second thoughts, stand on as we are" and "leave her as she is" end nothing either; I would leave those.)
3. **The deck is given to a station with nobody behind it.** A chat client's officer whose client has gone, the station kept: "The captain went below to his cabin; the deck is given to Mr Pearce." "You have the deck" does so too, but here the captain did not choose, and the line exists to say when nobody can take it.
4. **A yes to an asking that is another's, or long past.** The officer asks "may I tack ship?" and stands down; the station is taken again; "Very well" gives the new holder leave for what he never asked, where all leave else ends with the holder. In the same way eight hours after, if nobody has spoken; and after the captain has done the thing himself. The line says each time what it was taken for, so no must. Least mend: the asking counts only from this seating.
5. **No test fails** with the guard of (v) taken out (the builder's own word; I did not plant it against the file).

## EDGES (hold nothing)

- "May I send for Mr Harvey's opinion?" and a yes: leave to send for Mr Harvey.
- "May I set the royals?": the leave is spent by setting the fore royal; the main royal then wants asking again, or passes by other leave.

## WHAT RAN

Two workers, a time and a memory limit, `--slow` set.
- On the hash: `test_captains_leave_153.py`, `test_knowledge.py`, `test_orders_places.py`, `test_deck_places.py`, `test_signal_to_a_sleeper.py`: 373 passed.
- Ruff on the changed files: clean.

## NOT CHECKED

- 542, 528 and the signals by number and by name: read, and the builder's tests run; no scene of my own. The other rows of 520's first table: the same.
- The whole suite; an officer ashore as the captain goes below; a model at the captain's station turning in.
- The two tests changed in `test_knowledge.py` and the one in `test_director.py`: read, and what they protect is held as the report says. `test_director.py` was not run by me.
