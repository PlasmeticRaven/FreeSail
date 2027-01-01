# Report: package 153, the faults of the owner's two long games

Branch `claude/pkg-153-two-long-games`, from the trunk at ce3d50fe. The brief is `docs/dev/briefs/Brief-Package153-TheTwoLongGames.md`. A section for each group. No real agent program and no real client was started for anything below: the stations are the game's own stand-ins.

## Group A: the deck and the captain's leave (511, 513, 520, 528, 542)

### What was wrong, and what changed

**511, the captain "below wounded" for a visit.** Tried on the trunk: `go to the sick berth`, and a second later "The command devolves on Mr Pearce, the captain below wounded." The game asked where the captain was and not how. `lies_below` in `freesail/crew/health.py` is now the one question: a person in the cockpit or the sick berth who is wounded or sick. The command's passing (`_unavailable`), the choice of the senior officer (`_senior`) and the waking of a patient (`_with_the_surgeon` in `freesail/world/needs.py`, which asked it apart) all ask it. A captain truly wounded there still gives up the command. One change follows from it: a captain whose light wound is dressed, and who is told "you may come on deck", can take the command again by an order from that hour, and need not have left the cockpit first.

**513, whose the deck is as the captain goes below** (the owner's word of 31 December, through the lead: the officer is given it). `deck_as_the_captain_goes_below` in `freesail/world/reports.py`, asked by `captain_moves` (the cabin, and a book drafted) and by `movement.go` (the gunroom, the sick berth and any other place below, where the line said nothing of the deck at all).

- An officer's station held, and no officer with the deck: it is given there and then, by the same road as "you have the deck", and the line says so.
- Another officer has the deck already by the captain's gift: nothing changes.
- **The captain's coming back on deck takes nothing back.** That is today's rule and it is kept: the deck stays the officer's until "I have the deck".
- No leave and no general authority comes with it; what stood before stands.
- An officer who cannot take it (ashore or in a boat, asleep, sick or wounded, or paused) is not given it, and the line says that nobody has it.
- Nobody seated: the line is as it was.

**542, "Aye, you may ...".** What a captain says first and names nobody by ("aye", "yes", "very well", "at once" and their like) is taken off before the deck's sentences are read: `_his_deck_words` in `freesail/orders/stations.py`. The same words stood in the way of "Very well, you have the deck" and "Aye, you may work the ship", which are mended with it. A sentence that begins "say to", "tell" or "ask" is a word to somebody and is read as one, whatever comes after its first comma.

**528, the answering pendant** is within the general authority. The private signal's answer is not (the lead's ruling).

**520, the leave read for its meaning.** In `freesail/world/leave.py`, `freesail/world/reports.py` and `freesail/orders/signals.py`:

| The captain says | It is now leave for |
|---|---|
| "the flying jib can be taken in" | `take in the flying jib`: an order put the other way about, for nine plain doings of a sail, at the head of its clause |
| "soundings with the lead if you like" | `heave the lead` |
| "Make the signal for requirement of assistance" | `make the signal No. 314`, and the other way; and "do not make the signal No. 314" ends either |
| "send the boat to the Espiègle for Mr Lacey" | the same with the accent or without; the leave now keeps the man's name |
| "Send for him", "her", "them" | the person last named between the two; the line says the name |
| "you may fire" | `fire a shot across her bows` |
| "Aye, make it so" | the one order that the officer's last words to the captain named, once |

"You may send for him" was leave to send for anybody. It is now for the person last named, and is refused where nobody has been.

**The plain yes** (the lead's ruling of 31 December, which narrows that of 23 December in 296). It is leave only where the last words said aboard are that officer's to the captain, name one order and hold no "no" and no wait, and the captain's words are a yes and nothing else. The words taken for a yes are "aye", "yes", "make it so", "very well", "do so" and "carry on", with "sir", "please" or a name. The leave is spent when the order is given (`leave_used`, called by `World.submit`), and not by one the ship refuses.

### Where the entries were wrong, or are not settled

- 520: the jib, the lead and No. 314 were refused for want of the deck, and pass with it on the trunk.
- 520, the boat at 178625: with the same spelling in both, the trunk allows it. It refuses, with "the port's business is the captain's", where the captain wrote *Espiègle* and the officer *Espiegle*. A name nobody aboard answers to makes no difference. That this is what happened in the owner's game is likely and not proved.
- 520: "requirement of assistance" was in no signal book of the game, so the order in the captain's own words would itself have been refused. The British and American books have it now, with "require assistance" and "need assistance", beside the words they had for that signal.

| The book's entry | Its words, old | New |
|---|---|---|
| Britain, the numerary, No. 314, "In distress and in want of immediate assistance" | "in distress", "in want of immediate assistance", "want assistance", "in want of assistance", "assistance" | those, and "requirement of assistance", "require assistance", "need assistance" |
| Britain, by night, No. 12 (one gun and two lights, one over the other), and in fog, No. 17 (two guns at half a minute's interval, and half a minute after two quick) | the same but for "assistance", with "distress" | the same three added |
| The United States, the numerary and by night, No. 453, "In distress, though not in want of immediate assistance" | "in distress", "distress", "want assistance", "in want of assistance", "assistance" | the same three added |

No number, flag, light, gun or meaning is changed or added. The other books are as they were.

- 520: "I would have her crew returned" is left as no leave: the entry calls it arguable, and it names no order.
- `run out the guns` after "At your judgement" stays refused; the refusal names "you may run out the guns".

### The words shown to a station, old beside new

| Where | Old | New |
|---|---|---|
| The general authority, in the grant's line and the station's notice | "... bearings, fixes and sights, and a course shaped for a position at sea, a mark or the place she is bound" | "... bearings, fixes and sights, a course shaped for a position at sea, a mark or the place she is bound, and the answering pendant to a signal" |
| The log, the captain going below with an officer seated who has not the deck | "The captain went below to his cabin; the deck is the officer of the watch's." | "The captain went below to his cabin; the deck is given to Mr Pearce." |
| The same, to another place below | "Captain Bowen went below to the sick berth." | "Captain Bowen went below to the sick berth; the deck is given to Mr Pearce." (or "...; the deck is the officer of the watch's.") |
| The same, where the officer cannot take it | as the first | "The captain went below to his cabin; Mr Pearce cannot take the deck, and nobody has it." |
| The officer's notice | none | the notice of "you have the deck", beginning "The captain on going below gives you the deck at ..." |
| A plain yes | nothing, or "That is no leave to tack ship: ..." | "The captain's yes is taken for leave to the officer of the watch to tack ship, this once." |
| "Send for him", nobody named | "The officer of the watch may send for him, by the captain's word." | "Whom is to be sent for is not said: 'send for Mr ...' names him." |
| "You may send for him", nobody named | "The officer of the watch may send for (him), by the captain's word." | refused: "Nobody has been named that 'him' could be: say whom the officer of the watch may send for ('you may send for the carpenter')." |

### What an older save does

A save was made on ce3d50fe with "Aye, you may tack ship" (refused there), "you may send for him", the captain in the sick berth and below, and opened here by its checkpoint and by its replay. Both open and play on. The refused leave does not come to life. "Send for him" still stands in the list of an older save, since a list kept is not read again, and it is leave for nobody: the officer is told to ask by name. The replay parts from the play as the log's lines differ, and the loader says so, as it does for any save of another build.

A kept leave gains one mark, whether it is for once; an older save's has none and reads as before. No line of the log gains a field.

### The primer

Chapter 16, three sentences: a yes alone was said to be no leave, and is said to be what it is now; the answering pendant is among what the general authority opens; and the deck is given as the captain goes below.

### Tests

`tests/test_captains_leave_153.py` holds truths 7-1151 to 7-1154 and the cases of 296 in each new form. Two tests changed: `test_the_captains_answer_is_his_word_and_a_bare_yes_is_said_to_be_none` in `tests/test_knowledge.py` held that a bare "Yes" is no leave, which the lead's ruling changes. It is now `..._and_a_yes_put_off_is_said_to_be_none`: "Yes" gives leave once, and the case that is told "That is no leave" is "Yes, by and by.". In the same way `test_a_bare_yes_is_said_to_be_no_leave_however_the_officer_asked` is now `test_a_yes_put_off_is_said_to_be_no_leave_however_the_officer_asked`, with the same three ways of asking and both answers. What they caught, an officer and a captain who both believe in a leave that the game has not taken, is still caught. Both want a reader other than the builder.

The docstring of `_answer_as_leave` in `freesail/agents/harness.py` said that a yes alone is no leave, and says what it is now; nothing else in that file is changed.
