PASS WITH FINDINGS

Read: `git diff edf500e8c 24081281b`, by the code, on the stage wt175a. Nothing in the stage was changed.

## MUSTS

None.

## SHOULDS

1. **Report section 65 is untrue on one point, and a behaviour follows that is not said.** It asks "Can a scenario's file give a game captain's ship a standing order by the unmarked road?" and answers "Not another ship's". It can, by the scenario's `world_orders` (and so by the director's hand, `world.crews.hand`). I ran the encounter with
   `ship "Renard": order standing order "x": every 3 minutes then make out the Two Brothers`, the Renard made a crewed ship by my script:
   - the order is entered in the Renard's book with no mark, and is now refused at 540, 720 and 900 s ("Nothing in sight answers to 'two brothers'"); with the firing's question taken out it was carried out each time;
   - the same words given at once by the same hand (`ship "Renard": order make out the Two Brothers`) are carried out at 720 s.

   So for the director's hand a standing order is NOT now judged as its typed order is. Judging the entry by her own deck may well be what is wanted; it is for the lead to rule. The report's sentence must be corrected either way. No shipped scenario has such a world order.

2. **No test holds a second order in one firing.** The old test held `set the jib; make out the Quorra` at the entry. I planted a firing that asks the door only of a rule's FIRST order: 43 passed, none failed (the book's tests of `test_sail_keys_orders.py` and `test_sail_keys_pairs.py`). The code is right (each order asked in turn, a refused one skipped, the rest given). Wanted: one firing test with `set the jib; make out the Fly`: the jib set, the Fly refused.

## MAYS

1. A ship's id at the firing (`chase ship-1`, `make out sail ship-1`) is held by no firing test, though the old tests held it at the entry. It works, and the call is the typed order's own `door_order`, whose tests hold ids. One line added to the test wanted above would do.
2. `orders.sails.takes_a_mark` has no caller left (its only one was in the removed refusal); point 5 of the head words of `tests/test_sail_keys_orders.py` still tells the old rule (judged "by the whole of them").
3. Older than this change: from another crewed hull, the player's own ship's name is never judged (`_own_ids` leaves her out on purpose), so the Renard's book makes out "the Amazon" by name, typed or at a firing.
4. Older than this change, by reading: `say_held` keeps its key with figures made `#`, and `clear_held` looks for the order's words with the figures in them, so an accepted order with a figure in it does not clear its last refusal. It touches ids alone here.

## THE SIX POINTS

**1. `Rule.book`.** Set in one place (`Runtime.load_book`), called by the captains alone (`_enter`, `_reload_leg_book`). Every other `Rule(` (the dialect, the Python roads, the absent placeholder) leaves "". Run on the encounter:
- a person's rule named as a captain's own ("more of her") keeps no mark, and the captain's of that name is not loaded;
- a person's belay or resume keeps it unmarked; a marked rule belayed and resumed through the book keeps its mark;
- a person's order at the prompt makes the captain stand aside and strikes his whole book, so the two do not mingle that way;
- saved with both kinds in the book: by checkpoint and by replay the same marks at the load, and after 900 s the same book and the same digest as the game played on, nothing said to have parted.
An older save: a replay loads the captains' books again, so the mark is made afresh. A checkpoint's rule with no such field reads "" from the class: such a captain's book would be judged; but the field came with the captains' books themselves (package 40, by the code's own words), so I see no save that holds one.

**2. `_asked_at_the_door`.** The question is of the hull whose runtime it is. On a second crewed hull: known to the player's deck and not to hers, refused; known to hers and not to the player's, carried out; nothing in the player's log. A line that takes no name goes as it stood. Several orders in one firing: each asked in turn. Once a watch: the same ticks as a name of no ship. With sail in sight the refusal's words carry the list of strangers, which changes, so it is said at nearly every firing at first; a made-up name does exactly the same, so this is not the mend's. Never silent.

**3. The three functions removed.** Nothing else calls them. Every form of the table of verbs, for "the Hope", "Hope", "the Hope bearing SE" and her id, was entered or refused at the entry alike on a sea with and without her, half a mile and 40 miles off. Three forms are refused at the entry by the grammar for any name: `take a bearing of`, `take a fix by`, `hail`. A key of a sail with no name, and a key of no sail, are still refused.

**4. The four mended tests, old against new.**
| test | what the old held | what holds it now |
|---|---|---|
| ..judged where its orders take a sail's name | a name not had refused at entry; second order; id; key | entered as typed (new assertions); refused at the firing: `..entered_before_she_comes..` for `chase` by name. Key: unchanged. **Second order and id: no firing test** |
| ..whole of a ship's name.. is a guess | every verb, "the Hope bearing SE", `chase the Lizard`, ids refused at entry | entered alike with and without her. At the firing by no test of its own, save through `door_order`'s typed-order tests |
| ..a name had goes in the book.. | a name had is entered | the same, and stricter (`== (line, None)`) |
| ..a drafted sheet.. | names and id refused in a draft; keys | drafted alike; refused at the firing: `..posted_sheets_order..`. Keys unchanged |

What the tests do not hold at the firing I tried by hand: every form that is entered, by all four spellings, near and far: none found her. The answers are a made-up name's but for `the bearing of` (in sight) and `send the boat`, which are the rest of 175.

**5. The new tests, with the firing's question planted out.** As built 13 passed. Planted: 5 failed (entered before she comes; once a watch; the save by checkpoint and by replay; the posted sheet). Those that pass do so by nature: a name had; the captain's own book; the six of the entry. Each of those has its own plant: the captain's book asked too, 1 failed; the old entry refusal put back, 10 failed (the six, and the mended ones); every refusal said, the once-a-watch test failed. `..fires_on_a_name_the_deck_has` I did not plant. No other of the kind the builder found.

**6. "By reading only", now RUN.** The encounter, its file of standing orders naming the Renard (`x`) and a first order naming her (`y`), the game's captain commanding: he was not aside, went into "chasing", and had his own marked books loaded beside them. Both unmarked orders were refused at every firing seen, in the words and at the ticks of the same file with "Qwerty". With her name had: `y` carried out, `x` refused as our own consort. Judged by her own deck: yes.

Also re-run from my reading of 355: the Eclair scene (our consort the Éclair 60 miles off, a stranger Eclair in sight): both spellings now refused at the firing, where both went to the stranger.

## WHAT RAN

pytest, one process each, never more than two at once: as built 13 passed (216 s); question out 5 failed, 8 passed; first order only 43 passed; every refusal said 1 failed; captain's book asked 1 failed; old entry 10 failed. Scripts in this folder: forms.py, entry.py, deck.py, cap.py, marks.py, hulls.py, director.py, wo.py, wob.py; the plants noask.py, onlyfirst.py, everyrefusal.py, nomark.py, oldentry.py (with old_sail_keys.py, the door's file at edf500e8c). A grep of `freesail`, `tests`, `tools` and `docs` for callers of the removed functions.

## NOT CHECKED

The whole suite or the slow tests; the 31 scenarios' digests and the 849 lines (the builder's); a real older save from disk; a standing order written in Python, at a firing (by reading: no mark, so judged); a firing whose words the door rewrites; the pages by play (the other reader's).
