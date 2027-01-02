# Report: package 153, the faults of the owner's two long games

Branch `claude/pkg-153-two-long-games`, from the trunk at ce3d50fe. The brief is `docs/dev/briefs/Brief-Package153-TheTwoLongGames.md`. A section for each group. No real agent program and no real client was started for anything below: the stations are the game's own stand-ins.

## Group A: the deck and the captain's leave (511, 513, 520, 528, 542)

### What was wrong, and what changed

**511, the captain "below wounded" for a visit.** Tried on the trunk: `go to the sick berth`, and a second later "The command devolves on Mr Pearce, the captain below wounded." The game asked where the captain was and not how. `lies_below` in `freesail/crew/health.py` is now the one question: a person in the cockpit or the sick berth who is wounded or sick. The command's passing (`_unavailable`), the choice of the senior officer (`_senior`) and the waking of a patient (`_with_the_surgeon` in `freesail/world/needs.py`, which asked it apart) all ask it. A captain truly wounded there still gives up the command. One change follows from it: a captain whose light wound is dressed, and who is told "you may come on deck", can take the command again by an order from that hour, and need not have left the cockpit first.

**513, whose the deck is as the captain goes below** (the owner's word of 31 December, through the lead: the officer is given it). `deck_as_the_captain_goes_below` in `freesail/world/reports.py`, asked by `captain_moves` (the cabin, and a book drafted) and by `movement.go` (the gunroom, the sick berth and any other place below, where the line said nothing of the deck at all). That line says whose the deck is only where it is given, or nobody can take it; with nobody seated, or an officer who has it, it is as it was before 45a25527, which `tests/test_orders_places.py` holds.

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

**The plain yes** (the lead's ruling of 1 January 2027, which narrows that of 31 December and replaces it in 296). On 45a25527 a yes was leave for any one order that the officer's last words named, so that "Yes" to "is it too dark to tack ship?" and "Very well" to "the frigate is about to tack ship" were leave to tack. The first reader of the group found it. It is leave now only where the last words said aboard are that officer's to the captain and ask leave for one order (`the_one_asked` in `freesail/world/leave.py`), and the captain's words are a yes and nothing else. The words taken for a yes are "aye", "yes", "make it so", "very well", "do so" and "carry on", with "sir", "please" or a name. The leave is spent when the order is given (`leave_used`, called by `World.submit`), and not by one the ship refuses.

| The officer's words | A plain yes |
|---|---|
| "may I", "might I", "shall I", "should I" (or "we"), at the head of a clause and the order next after | leave |
| "leave to", "permission to", alone or after "I ask", "I beg", "I request", "for", "have I your" | leave |
| "with your leave I shall ...", "I shall ..., with your leave" | leave |
| "if I may", "whether I may", "whether to", "whether I should", the whole of what is asked | leave |
| "I should like to ...", "I would like to ..." | leave |
| The same with a courtesy or a reason after: "sir", "at once", "as she is stiff enough" | leave |
| A report, a warning, a regret, a plan ("I propose to"), "I shall" with no leave asked | none |
| A question of fact: "is it", "must I", "do you mean to", "will she" | none |
| "can I ...?", "can we ...?", which ask as often whether it can be done (the officer's reader; the lead's ruling) | none |
| The order in a clause beside the asking: "shall I call you before we tack ship?" | none |
| Two askings, two orders, an "or", or a time or case: "if", "when", "before", "unless" | none |
| Any other words after the order: "without calling you", "soon", "already" | none |

By a model captain's `answer` the same question is asked, by the same function, and the tests hold both doors. Words that are not taken for a plain yes, and give nothing: "By all means", "Yes, once", "Aye, at once", "You may".

**How long an asking waits** (the lead's ruling of 1 January 2027). On 91e6a641 "Very well" was leave for an asking eight hours old, and for one made by the officer who had the station before. It counts now from this seating only, and for five minutes of the game's time (`ASKING_LASTS_S` in `freesail/world/reports.py`), and while it is the last thing said aboard, as before.

**A yes that is no leave is said to be none, to both.** Where the officer's last words to the captain named an order and the yes gives nothing, the captain's own line ends, and the officer's next brief has:

| To | The words |
|---|---|
| The captain | "The captain to the officer of the watch: Very well. No leave is given by that: Mr Pearce's last words to you asked for none." |
| The officer | "The captain's yes gives you no leave to tack ship: your last words to the captain asked for none. Ask for it plainly: 'ask the captain may I tack ship?'." |

The clause at the end is one of: "asked for none"; "asked for something else, or for more than a yes can settle"; "were said more than five minutes ago"; "were another's, who had the station before"; "are not the last that were said". Nothing is said where the officer's words named no order, where a report is more than five minutes old, or where others have spoken since and the asking is as old. A model captain's `answer` has had its own words for this since carried fault 296, and keeps them.

**"Aye", and then "No, wait"** (the lead's ruling of 1 January 2027). A captain's "no", "wait", "not yet", "hold" or "stop" to that officer, before the order is given, ends the leave that a plain yes gave, and the line says so: "The captain's word to tack ship is taken back." (`thinks_better` in `freesail/world/leave.py`). "Do not do it" and "never mind" end it too, a "do not" or a "never" with no order after it; "do not set the royals" is of the royals, and does not. "No need to call me" and "do not wait for me" end nothing. A leave by name ("you may set the royals") is ended as it was, by "belay that" or by forbidding the thing.

Seen on the way and not built: "may I take two reefs in the topsails?" and "may I make more sail?" are no orders of the grammar as they stand, and a yes to them gives nothing.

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

### Every road by which the captain leaves the deck

The officer's reader found on 91e6a641 that a captain who turns in gave nobody the deck. Every place in the game that sets where a person is was then read, and the ways of a captain of the ship tried:

| The road | What is so now |
|---|---|
| `go below`, a book drafted (`People.captain_moves`) | the deck is given, as on 91e6a641 |
| The gunroom, the sick berth, the cockpit, the hold and the other places below (`movement.go`) | the same |
| `sleep` by the player (`NeedsKeeper.turn_in`) | **given now**: old, "You turn in below, in the cabin. Your next order ..."; new, "You turn in below, in the cabin; the deck is given to Mr Pearce. Your next order ..." |
| A model captain's `asleep below until called` (`NeedsKeeper.sleep_below`) | **given now**: "... Turned in below, in the cabin, asleep until called; the deck is given to Mr Pearce." |
| From one place below to another, and turning in from below | no going from the deck: nothing is given; but turning in gives the deck from below too since group B (carried fault 623) |
| Aloft | no going below: the captain sees the deck from there |
| Into a boat, ashore, aboard another ship | no going below: the command devolves as the captain leaves the ship, and the deck goes with it, as it did |
| Hurt or sick and carried below | the same: the command devolves |
| Asleep on the deck where the captain stood | no going below; not changed |
| A commander who is her master, below to work a sight | it happens to a rules captain alone, who comes up of himself when it is done; a player's is not moved for it |

**Waking** gives nothing back, as coming on deck does not: called up, rested, or by the captain's own order, the officer has the deck until `I have the deck`. With nobody seated every line is as it was. A game played on an older build and replayed by its acts parts at the turning in, as it does at `go below`.

**A station kept for a model whose door has gone** (package 152) is as a paused one: not given the deck on the captain's going below, and the line says "Mr Pearce cannot take the deck, and nobody has it." When the client is back it is not given behind the captain's back: it is as with an officer who is seated while the captain is below, who today is given nothing by it and has the deck by the captain's word, or the next time the captain goes below. What says whether a door has gone is package 152's own `kept.is_kept`, and nothing of that package is changed. Only the desk knows it, and a replay has none; so it is put into the game as an act from outside the loop ("nobody there", `Harness.note_who_is_there`), when the answer changes: one act as the door goes and one as it is back. It is asked before an order of the captain's and at each tick, and asking writes nothing. Measured: ten hours of the frigate with the officer's client gone for nine of them, saved without a checkpoint: two acts; the transcript 21 entries and 3,449 characters before, 23 and 3,688 after; the whole save 71,453 bytes before and 72,259 after; the log's digest the same.

### What an older save does

A save was made on ce3d50fe with "Aye, you may tack ship" (refused there), "you may send for him", the captain in the sick berth and below, and opened here by its checkpoint and by its replay. Both open and play on. The refused leave does not come to life. "Send for him" still stands in the officer's list by either road, since a list kept is not read again, and by either road it is leave for nobody: the officer is refused, with "The captain allows it with 'you may send for Mr Harvey'". Nothing is said of it at the load. The first reader found the officer sending for anybody by the checkpoint. That save has the captain gone to the sick berth on the older build, where the sick berth counted as a wound and the command had passed to the officer (511), who may then send for anybody. The same save made without "you may send for him" does the same, and a save with the leave and the captain in the cabin refuses it. The replay parts from the play as the log's lines differ, and the loader says so, as it does for any save of another build.

A kept leave gains one mark, whether it is for once; an older save's has none and reads as before. No line of the log gains a field.

### The primer

Chapter 16: a yes alone was said to be no leave, and is said to be what it is now, with the forms of asking, in two sentences more since the ruling was narrowed; the answering pendant is among what the general authority opens; and the deck is given as the captain goes below.

### Tests

`tests/test_captains_leave_153.py` holds truths 7-1151 to 7-1154 and the cases of 296 in each new form. Two tests changed: `test_the_captains_answer_is_his_word_and_a_bare_yes_is_said_to_be_none` in `tests/test_knowledge.py` held that a bare "Yes" is no leave, which the lead's ruling changes. It is now `..._and_a_yes_put_off_is_said_to_be_none`: "Yes" gives leave once, and the case that is told "That is no leave" is "Yes, by and by.". In the same way `test_a_bare_yes_is_said_to_be_no_leave_however_the_officer_asked` is now `test_a_yes_put_off_is_said_to_be_no_leave_however_the_officer_asked`, with the same three ways of asking and both answers. What they caught, an officer and a captain who both believe in a leave that the game has not taken, is still caught. Both want a reader other than the builder.

**A third test changed, by the lead's ruling of 1 January 2027.** `test_a_word_said_between_people_and_heard_is_a_word_on_deck_for_the_stand_bys` in `tests/test_director.py` was red on 45a25527, and its file had not been run. An officer stands by "until a word on deck"; the captain goes below and speaks in the cabin, and the officer must not wake. Going below gives that officer the deck now (513), and the giving of it wakes the officer.

| Old | New |
|---|---|
| the officer's replies `stand_by`, "Heard." | for the half with the captain below: `stand_by`, `stand_by`, "Heard." |
| `w.submit("go below")`, and the word in the cabin at once | `w.submit("go below")`, `w.run(60)`, `assert oh.agent.deck and oh.agent.standing_by`, and then the word |

What it protects is held whole: a word in the cabin is no word on deck, and the cook's from the galley is.

**Put back, and added after the first reader.** The two changed tests of `tests/test_knowledge.py` no longer held that a yes to a question that asks no leave is none; the new file holds it, for the captain's typed word and for a model captain's `answer`. Four faults planted by the reader were not caught and each has a test: another person's last words taken for that officer's to the captain; an older save's "him" made anybody; the deck given to a sleeping officer; the deck given on going from one place below to another. The last was so on 45a25527 from the gunroom to the cabin (`go below`), and is mended in `People.captain_moves`.

The docstring of `_answer_as_leave` in `freesail/agents/harness.py` said that a yes alone is no leave, and says what it is now; nothing else in that file is changed.

### Said of group A after it was named

- **A commit that is there and undone.** e5ccf6975 is labelled "group B" and lies under the named hash 99d215732. It made "can I" and "can we" an asking, by the lead's word of 1 January; the officer's reader showed that they ask as often whether a thing can be done, the lead withdrew it, and 7302dfa2b took it out again. At 99d215732 "can I" asks no leave.
- **Each mend taken out of 99d215732, one at a time, and the new test file run.** Fourteen plants. Thirteen turned a test red: turning in that gives no deck; the line that does not say so; "should I" no asking; "can I" an asking; "do not do it" ending nothing; "do not" of another order ending the leave; an asking that lasts for ever; another seating's asking (with one guard out, and with both); the sentences not said to the captain; the officer not told; the kept station given the deck; "nobody there" never noted. One turned none red: a yes said to a station let go, which another guard turns away too. `test_a_yes_said_to_a_station_let_go_is_leave_for_nobody` holds it now, by asking the rule itself, and is red without it.
- **A must of the officer's reader, and the third successor.** An officer with the deck and the general authority said "I am about to tack ship, sir"; the captain said "Very well"; and both were told that no leave was given by it. Neither the trunk nor 91e6a641 said so. The telling asks now whether the officer may give that order as things stand (`tools.may_give`: told or allowed it by name, or with the deck and the authority), and says nothing where so. The two sentences are not changed.

| The officer has | says "I am about to tack ship, sir"; "Very well" | |
|---|---|---|
| the deck and the general authority | told that no leave was given | nothing said of leave |
| leave by name, or was told to do it | told that no leave was given | nothing said of leave |
| neither; the deck alone; the general authority without the deck; leave for another thing | told | told, as before |
| (any) and says "the wind is backing, sir" | nothing | nothing |

Three tests hold it, `test_very_well_to_...`, 27 cases; the first is red with the mend taken out.

- **A sentence of the builder's that was not so** (the officer's reader; the code was right). 99d215732 says in its title, and the lead was told, that a yes said to a station nobody is at is leave for nobody. That is so of a station let go. At a station KEPT for its model, whose door has gone, the yes is leave for that model: it asked, and it reads the answer when it is back. `test_a_yes_said_to_a_station_kept_for_its_model_is_leave_for_that_model` holds it.
- **The captain called up is told whose the deck is** (the play reader's should). Waking gives nothing back, and nothing said so.

| Old | New |
|---|---|
| "You wake, on the quarterdeck." | "You wake, on the quarterdeck. Mr Pearce has the deck still; 'I have the deck' takes it." |

It is said once, as the captain is called up to the deck and a seated officer has it. With nobody seated, with the deck the captain's, and on waking rested or below, the words are as they were.
- **Two things held by nothing** (the play reader's plants) have a test each, red with the plant in: another's turning in gives nobody the deck; an officer who has the deck is not given it again as the captain turns in.
- **An edge, left as it is:** a model that stands down and is seated again within the five minutes is told that its own words of before "were another's, who had the station before".

## Group B: who hears a word, and where it was said (323, 512, 515, 524, 537)

**524 and 537: a word has a place.** The line of a word told, a question put and an answer given now says where its speaker stood (`said_at`) and which stations heard it (`heard_by`), as a `say` has said since package 120 (`said_between` in `freesail/world/hearing.py`, asked once, in `stations.handle` and in `Harness.answer`). One rule then serves the player's log, a station's samples and `read_log`. `read_log` asks `was_heard`: a word is in the log that a station reads back where that station heard it, said it, or was spoken to.

**A second leak, not in the entry.** The log's own line of the order ("Order: tell the master ...") carries the words whole and was read on deck wherever they were spoken, in the samples as well. `gives_a_word` in `freesail/world/knowledge.py`: that line is now its giver's alone, and whoever heard the word has the word's own line.

**What a line gains, and what a save gains.** The lines `agent.told`, `agent.asked` and `agent.said` gain two fields of their data, `heard_by` and `said_at`; no line's text changes. A save gains nothing but those. A line without them, from an older save, is read as it was. A pinned day with such a line has a new digest.

**512: aboard another ship.** A person in another hull speaks there: heard on her deck and written in her log, and in none of ours. The answer to the order names her.

**515: the trumpet, and a man aloft.** A person on deck or aloft whose words hail a ship within hail ("Frigate ahoy! ...") is heard, written and answered aboard her as the captain's hail is ("A voice from the frigate, within hail, hails us: ..."). `say as Mr Burke, hailing the Nimble: ...` says it outright, and is refused with the reason where she is too far or the person is below. A named person in the tops or at the masthead is heard on deck, and any station aloft may `hail the deck`.

**323: another ship's man aboard us.** `where is` and `send for` found such a visitor by name already on this trunk. A visitor nobody holds may now be spoken to, and answers in every one of the three to the post held in that visitor's own ship ("the carpenter of the Archer"). With a director seated the word goes to the director as one to any person does; with none it is said and written, and a question is refused, since nobody would answer. The line says a visitor's post with the ship, from the people's list's own naming (`of_his_ship` in `freesail/agents/director.py`, which asks `People._her_name`): old, "to Mr Murray, the master (on the quarterdeck): ..."; new, "to Mr Murray, the master of the Archer (on the quarterdeck): ...", or "of the merchant brig" where the deck has not had her name; and so where the director speaks as the visitor, or is told of the word.

Where else those words are served, each meant. They are one line, made once (`_say_as` in `freesail/world/orders.py`) and read as it stands: in the log of the ship the visitor stands in, by the page and by a model's `read_log` alike; in the next sample of every station within earshot; and in the director's log. The word put to the visitor, and the answer that comes back to the asker, say the visitor in the same way (`_who` in `freesail/agents/director.py`). A captain with the title in the name ("Captain Gale") is said by the name alone, as before.

A slow test held the old words and was not run with the bundle: stage 19 found it. `test_a_captain_the_game_holds_is_spoken_for_from_where_he_stands` in `tests/test_hails.py`, its one line:

| Old | New |
|---|---|
| `"Mr Bradley, the master, on the quarterdeck: Good day to you."` | `"Mr Bradley, the master of the Nancy, on the quarterdeck: Good day to you."` |

What it protects, that a captain the game holds speaks from our deck while aboard us, and not from the brig, and is heard once, is held as it was. It wants a reader other than the builder.

**Names said without their accents** (the lead's ruling with 520). A person's name is compared in one place, `_words` in `freesail/world/people.py`, which now drops the accents of both sides: "Dona Ines Valcarcel" is Doña Inés. Where else names are compared by their letters, each by its own function and none changed here but the first two: the leave (`_folded` in `freesail/world/leave.py`, group A); a thing in the person's reach (`freesail/orders/free.py`, group C); a sail in sight and a mark of the chart, which fold already (`_name_words` in `freesail/world/geo.py`); a thing by its own names (`_key` in `freesail/world/things.py`); a ship on the sea by her name (`answers_to` in `freesail/world/ships.py`), which does not fold.

Tests: `tests/test_who_hears_153.py`, truths 7-1159 to 7-1163.

**What the same rule changed in a test.** `_say_as` in `tests/test_mends_120.py` looked for the line in the player's log alone; it looks in the log of each crewed hull now, since the brig's mate is written in the brig's. Nothing the truths 7-705 to 7-709 hold is changed: who is shown the words, and who is not, is asked as it was. What it protected: that the word is written once, with where it was said, and shown to those within hearing alone. Old and new, its last line:

| Old | New |
|---|---|
| `return [e for e in w.log if e.kind == "person.spoke" and words in e.text][-1]` | `logs = [hull.log for hull in (w, *(v.crew for v in w.vessels.vessels if v.crew is not None))]`, and the same search over `logs` |

**A test changed by the lead's ruling of 1 January 2027.** `test_a_visitor_who_has_no_station_is_not_said_to_be_nobody_aboard` in `tests/test_a_captains_notes.py` (fault 384). The order in it names the brig's mate by surname, whoever that is, and the assert names the same man; "Mr Murray" in its docstring is the owner's visitor, whose words it was written from.

| Old | New |
|---|---|
| `assert f"{mate.name} has no station here" in said, said` | `assert "Nobody aboard" not in said and "no station here" not in said, said` and `assert f"to {mate.name}" in said and said.endswith("welcome aboard"), said` |

What it protected, that a visitor is never said to be nobody aboard, is held still; the refusal is what 323 mends. Both changed tests want a reader other than the builder.

**The primer.** Chapter 19: "what is said is a log line everyone reads" was untrue from this hash on, and is now "What is said is a line of the log for those who heard it: a station that reads the log back finds the words it heard, said or was told, and none that were said out of its hearing."; and the hail of the deck is said to be "that of any station gone aloft" too. Chapter 20: three sentences on words put in the mouth of a person aboard another ship, aloft, or hailing. Chapter 26: a visitor nobody plays is found and spoken to by post and ship.

**521, its first remedy** (the lead's word of 31 December; it joins this hash and not group A's). The leave and the refusal for want of it say which boat goes. After `you may hoist out the cutter`, old: "The officer of the watch may veer the boat astern, by the captain's word." New: the same, and "The boat is the launch: she stands for all her boats here." The refusal for want of leave ends with the same sentence. The refusal of the cutter itself, and its tests, are not touched. Its test is the last in `tests/test_captains_leave_153.py`.

### Group B: each mend taken out, one at a time

Eighteen plants on fe356978b, and the tests of this group run on each. Seventeen turned a test red: the log read back giving all talk; the order's own line read on deck, and read back; a word told that names no hearers; an older line without hearers kept back; words aboard another ship heard here; a hail not delivered; "beyond hail" not said; a hail from below; a man aloft not heard on deck; a visitor not found by post, not spoken to, and read as ours when asked and when speaking; the accents kept; which boat goes not said in the leave, and not in the refusal. One turned none red: an answer that names no hearers. `test_an_answer_below_is_read_back_by_those_who_were_there` holds it now, and is red without it.

### Beside group B: what was carried with it from group A

- **An edge, left as it is.** A model that stands down and is seated again within the five minutes is told that its own words of before "were another's, who had the station before": the asking is of the seating, and the seating is another.
- **The speed.** Six readings on a loaded machine had group A's line four in a hundred slower than the trunk with three stations seated. Looked for, and not found again. Counted, which no load disturbs: 2,000 ticks with three seated are 27.63 million calls on the trunk and 27.75 million on cc6e5d389, four in a thousand more; the look at who is there (`Harness.note_who_is_there`) is three in a thousand of the time. By the processor's own time, five rounds in turn, each the best of eight thousands of ticks:

| | Ticks a second, five rounds | Mean |
|---|---|---|
| the trunk at 24bb47386 | 500, 471, 496, 503, 498 | 494 |
| cc6e5d389 | 484, 488, 497, 486, 489 | 489 |
| cc6e5d389 with the look taken out | 480, 507, 493, 483, 474 | 487 |

The line is one in a hundred slower at most, less than one round differs from the next, and the look is not where it goes. The look is made each tick and for each station, and writes only on a change. To be told of the change and not look would want a word from `kept.keep`, which is package 152's.

### A captain's "no" (player B's reading of group A; the lead's rulings of 1 January 2027, 09:00)

**What was wrong.** "May I tack ship, sir?", "no", and the officer's order to tack went, where the officer had the general authority or a leave by name; nobody was told. It is older than this package. Under the general authority `tell the officer do not tack ship` changed nothing either, and `you may not tack ship` was refused as an order ("was not allowed to tack ship"): more than was asked: the builder's finding, the same hole, mended by the same rule and kept in this group by the lead's word. And of this package's own: a no to one question took back the yes to another; and a yes to an officer who might do the thing already was said to be leave "this once".

**What it does now.**

| The captain's word | What comes of it |
|---|---|
| "No" (or "not yet", "wait", "do not do it") to an asking, within its five minutes | the thing asked is forbidden that officer until the captain says otherwise, whatever authority or leave stands; a yes given to that thing is ended |
| the same, to a choice ("may I tack ship or wear ship?") | every order named in it is forbidden |
| the same, to a question that asks no leave ("is the wind backing?") | nothing |
| the same, to no question ("No, wait", after the officer's report) | the last yes is ended, and not the one before |
| "do not tack ship", "you may not tack ship" | forbidden, as by a no to the asking |
| "do not tack ship before eight bells" | as it was: it ends the leave that stands, and forbids nothing more |
| "you may tack ship", "tack ship" told to the officer, a yes to a new asking, `you may work the ship` | what was forbidden is so no longer |
| "yes" to an officer who may do it already | nothing is said of leave |

**What is said of it**, all new, and only where the officer might have given the order as things stood: to the captain and in the log, "The officer of the watch is not to tack ship until the captain says otherwise."; in the officer's next brief, "The captain has said no: you are not to tack ship until told otherwise."; to the order, "The officer of the watch may not tack ship: the captain has said no to it. The captain allows it with 'you may tack ship'; ...". After a yes that lifts it: "The officer of the watch may tack ship again, by the captain's word."

**Past a no, for a danger that is there** (the lead's ruling, 10:01). A no is to a thing asked at leisure, and is no order to lose the ship. With a danger given as the reason, the helm, heaving to and letting go an anchor go past it; but the danger must be one the world has, and not the officer's word alone. What is taken (`tools.danger_there`), as her people know it:

| The danger | Taken where |
|---|---|
| a cry or a line of the log that wakes an officer standing by (`readings.DANGER_LINES`): an anchor dragging or coming home, fog coming down, land ahead, a bearing steady and closing, a danger sighted, a spar or a line straining, the ship taken aback, the pilot's warning | it reached the officer within the half hour |
| the lead | the last cast, within the half hour, found less than twice her draught |
| the land, a shoal, a mark or a light in sight | judged within a mile |
| a sail in sight | judged within five cables |
| words hailed from the masthead (of the same list: "All is well aloft, sir" is such a hail) | not taken: what the lookout sights or hears is cried in lines of its own, which are above |
| her sails lifting, an evolution failed (of the same list) | not taken: a matter of trim, or of hands, and no way round a captain's no |

With none of these the order is refused: "The officer of the watch may not heave to: the captain has said no to it, and no danger is cried, sounded or in sight (breakers ahead). ..." With one, the log's line says all three things: "The officer of the watch gave that order on his own word, to avoid an immediate danger (land): heave to. The captain had said no to it. The danger: Land close ahead, half a mile." The half hour, the mile, the five cables and the twice are the builder's. Where there has been no "no", an officer's word of danger is taken as it always was, and nothing asks whether the danger is there.

**Carried fault 623: the deck that nobody awake had.** The captain who took the deck back in the cabin and turned in there kept it asleep. Turning in gives the officer the deck wherever it is done, and says so, or says that nobody can take it; for a model captain's sleeping below too. One case of a test of group A held the other way and is changed (`test_the_captain_who_turns_in_from_the_deck_has_gone_below_like_any_other`, from the gunroom):

| Old | New |
|---|---|
| from the gunroom, the deck taken back there: the line says nothing of the deck, and the officer has it not | the line says "; the deck is given to Mr Pearce", and the officer has it |

What it protects, that the deck taken back below is not given away by going from one place below to another, is in a test of its own, unchanged. The case wants a reader other than the builder.

**With a station held over** (package 152: the game closed and opened again, and the same model seated): the no is held over with the leave, a no said while nobody is there is kept too, and the model is told of it in its first sample. Were it not, closing the game would have been a way round a captain's no. A word that gives leave again lifts nothing while nobody is there to be told it, as package 152 has it of leave.

**What a save gains.** One list on the station, `forbidden`, empty but after a no; an older save has none and opens as it did. A game of an older build replayed by its acts parts where such a no was said.

**The other older things player B found** are carried faults 621 and 622, in this bundle, below.

**Each mend taken out, one at a time:** twenty-one plants, seventeen on the no and four on the danger, the trim and 623. Eighteen turned a test red at once. Three did not, and each has a test now that is red with the plant in: that "No, wait" after a report ends the last yes alone; that a forbidding with a time in it ("do not shape a course for Brest before noon") forbids nothing; and that a model captain's sleeping below gives the deck where it was taken back.

Tests: `tests/test_captains_no_153.py`. The primer, chapter 16, says in two sentences that a no is obeyed and what it takes back; nothing there was untrue before but by its silence.

## Carried fault 587: an officer told to engage can answer what is asked

**What was wrong.** `tell the officer of the watch to engage the frigate` is leave for those words. The order is answered by a question ("Engage a frigate to which side? Say 'engage her to starboard' ..."), and every answer was refused with "has not the deck", the question's own example among them. `you may engage the frigate` is leave for the order whatever it names, and was not touched.

**What changed.** For the two orders that lay the guns or the boarders on a sail (`engage`, `lay her aboard`), leave for the order is leave for the same order with more said of it: the side, her colours, her bearing, her distance. All that the captain said stays said.

| Told | The officer's order | Leave |
|---|---|---|
| engage the brig | engage the brig to larboard; engage the French brig to starboard | yes |
| engage the brig on the starboard bow | engage her to starboard | yes, where "her" is that brig, as the guns would be laid by each |
| engage the merchant brig | engage her to starboard, "her" being the nearest enemy and another ship | no |
| engage the brig to starboard | engage the brig to larboard | no |
| engage the French brig | engage the brig to starboard; engage the British brig to starboard | no |
| engage the brig bearing NE | engage the brig bearing SW to starboard | no |
| engage the brig | engage our consort the brig to starboard | no |

**Found with it.** `tell the officer of the watch to lay her aboard: the brig` was cut at the colon and kept as leave to "lay her aboard", so that the officer was refused the very words he was told. The sail is the order's now. "Lay her aboard: the wind is fair for it" is read as it was.

**Not settled.** Two answers are still refused: "engage the nearer to starboard", which leaves out what the captain called her ("the nearer frigate" is taken); and a sail named by an officer told only `lay her aboard`. The second is asked about on the line of carried fault 565, which is not on the trunk ("Two sail may be meant by 'her'"): whether the officer may then choose is the lead's to say.

**Tests.** `tests/test_engage_answered_153.py`, 25 cases. Eight plants, each red: no mend; "her" anyone; another side; another place; another kind; one of ours; the colon; any words after the colon. No test of the trunk is changed. Nothing in the primer becomes untrue.

## Carried faults 621 and 622: what is said to the officer at the prompt

**621.** `tell Mr Pearce you may work the ship` was logged as a word said, gave nothing and said nothing. It gives the general authority now, as `you may work the ship` alone does and in the same line; so does `say to Mr Pearce you have my authority`, and `Mr Pearce, you may work the ship`, which was refused ("'work the ship' names no order the officer of the watch could be allowed"). The same road takes it back. Told to an officer who has it not, "you may not work the ship" is a word like any other, as before.

**622.** "Aye", "yes", "very well, Mr Pearce" and "no" at the captain's prompt were refused as no order of the sails, with the officer's question hanging. They are the word to that officer now, where a seated officer's question to the captain is not five minutes old and not answered: the order kept in the save is "tell the officer of the watch aye", and all that a yes or a no does follows. With no such question, or with another officer named, the words are refused as they were. "No, wait", said so after the yes, takes the yes back.

An older game replayed by its orders, in which "aye" was typed with a question up and refused, gives the leave now, and may part there.

Tests: `tests/test_said_to_the_officer_153.py`, 17 cases.

## Carried fault 572: the deck is one thing, held by one

**Tried first on the trunk (be0302cb0).** With two officers seated, `you have the deck` and then `second officer, you have the deck` left it to both, and `I have the deck` took it from one. A paused officer made two another way: with the deck given elsewhere in the meantime, the resumed officer "has the deck again", and so even against the captain's `I have the deck`.

**The mend.** `Harness.give_deck` is the one function that gives a deck (by the captain's word, at the change of the watch, as the command devolves, by a rules captain, on going below), and it asks `relieve_the_others` in `freesail/agents/watches.py`.

| | Old | New |
|---|---|---|
| `second officer, you have the deck`, the first having it | both have it | "... The second officer has the deck; the captain's standing orders are his night orders. Mr Pearce is relieved of it." |
| The officer relieved is told | nothing | "Mr Pascoe, the second officer, has the deck now, and you are relieved of it. You stay at your station, off watch: ..." |
| The same, the first paused with the deck | both, once resumed | "Mr Pearce does not have it again when he is resumed." |
| `I have the deck` | takes it from one | takes it from everyone, a paused officer's claim with it |
| The captain goes below, the second officer having it | "the deck is the officer of the watch's" | "the deck is Mr Pascoe's" |

A leave by name is its own officer's and stands; the general authority stands and waits for the deck.

**The rule for going below:** whoever has it keeps it; else the officer of the watch; else, where that officer cannot take it (sick, asleep, ashore, hurt below, paused), the next of the officers' stations that is held and can, in the ship's own order.

**A rules captain** gave the deck to the officer of the watch whenever that station had it not. With one holder that would take it back from the second officer after each change of the watch, so the deck is given where no officer has it, and taken for a judgement from whoever has it (`_deck_by_rule` in `freesail/world/captains.py`).

**A word about a deck that nobody has** did not speak of the second officer who was there. With another officer's station held, `I have the deck` with nobody having it, and `you have the deck` with nobody at the officer of the watch's station, now end: "The second officer's station is held, by Mr Pascoe: 'second officer, you have the deck' gives it." A ship with one officer's station has the words she had.

**An older save with two holders** (chosen by the builder, for the lead to overrule): at the opening, by the checkpoint, the officer it was last given to keeps it; the officer of the watch, where both were given it at one tick. It is said at the opening, and to both: "Two officers of the Amazon had the deck when this game was saved. Mr Pascoe keeps it, to whom it was last given. Mr Pearce is relieved of it." (`one_deck_at_load` in `freesail/world/reports.py`). By the replay there are never two, since the orders are given again under this rule.

**Where it meets package 152.** A deck held over for a model that is away counts as a holder's claim: giving the deck to another officer ends it (package 152's own), and `I have the deck` ends it too whoever answers, and says so: "Nobody is at the officer of the watch's station, and it does not come back with the model that held it."

Tests: `tests/test_one_deck_153.py`. No older test is changed.

## After the bundle was named: a must of the door's reader

A game that the build before closed with a model at the officer's station has no list of what the captain said no to. The model that came back to it was met by an error, and its station was left half taken. Three places read the list bare: the seating again, `you may not ...`, and a leave bounded with nobody at the station. All three read a station without it now. Tests: five roads on a closing's checkpoint with the field taken out, and three words to an officer seated in such a save.

With it, the reader's should: where an older closing held the deck over for two models, the first that comes back has it again and the other does not.

**Two musts of the officer's reader, on the captain's no.** Any words of a seated lookout from the masthead counted as a danger for half an hour, "All is well aloft, sir" among them: the line is added to the list farther down its file, and the builder had not seen it. They do not now; what the lookout sights has lines of its own. And a no to "come to an anchor" left "let go the best bower" free. Every verb of the vocabulary was gone through for others:

| One thing, and a no to one is a no to all | |
|---|---|
| come to an anchor; let go the anchor (any of them) | |
| weigh; get under way | |
| tack ship; put her about | |
| wear ship; wear short round; box haul | ways of wearing |
| heave to; lie a try; back the main topsail | |
| engage; fire, as they bear, on the roll, by divisions | |
| strike the colours; haul down the colours | |
| take in and furl; set and sheet home; cut away and cut away the mast | of the same sail or spar |

Judged apart, each asked and answered by itself: to tack and to wear; a course by `steer`, by points, or by `shape a course`; to reef and to take in; to clear for action and to beat to quarters; `give chase` and `engage`; `lay her aboard` and `grapple her`; to back any other topsail. A no to setting a sail is a no to `make all sail`, which sets it with the rest (the same reader's ruling, and the lead's: the builder had judged them apart); a no to `make all sail` leaves each sail by itself free, and `set plain sail` is another thing. Leave for either ends the no.

To call the captain is never forbidden: "May I call the captain?", "no", had shut it whatever the danger (the same reader's should), and "May I send for the captain?" did so still: the order's verb is asked now and not its words.

## Carried faults 534 and 582, in a hash of their own: a night signal's guns

A night signal made by guns alone ("four guns", to alter the course to starboard) was read by the next ship though none was fired. The reading and the firing are mended together, by the lead's ruling of 1 January 2027, for either alone is worse than both.

- **The reading** (`gun_heard`): a night signal of guns with no light is read from its first gun fired, as a signal in fog is. With a light, a rocket or a false fire in it, it is read as it was.
- **The firing** (`_make_ready`): a ship with no gun cast loose and empty makes ready as many of her secured guns as the signal has, to leeward first. It takes two minutes from the order, six where the shot is to be drawn first (it goes back to the locker). The log says so as it begins: "Four guns are made ready for the signal (four guns): cast loose, and loaded with powder alone, in about two minutes." The signal's guns are counted from then. It is one rule for the player's order, a model's and a captain's by the rules. The minutes are the builder's.
- **The rule of nudge 288 stands** ("a secured gun, or one loaded with shot, fires no signal"): the gun that fires is neither when it does. The ship is not at quarters by it: the guns made ready are kept with the signal, and no reading of her guns counts them cast loose, but the view has them run out while the signal flies, so that no flash is drawn at a housed gun.
- **As they were:** guns cast loose and all loaded with shot fire none, and she is told so; a ship that can make none ready is told so once, and nobody reads a signal of guns alone; a far ship's signals are read as their words say.

No test of the trunk is changed: `test_a_signal_of_guns_alone_repeated_from_a_dark_ship_is_warned_of_as_one_made`, which was to have one line, is green as it stands, for its ship makes her guns ready. Tests: six, of seven cases, in `tests/test_signal_guns.py`; five plants, each red.

### The fog follows the night

By the ships session's answer of 1 January 2027, put by the lead: "a ship that must signal by guns makes guns ready for it". A fog signal from secured guns has them made ready by the same rule. Its guns are its whole words, so none is fired at its old second: the pattern goes whole from the tick they are ready. Guns made ready stay so while the signal they were made ready for flies, and another signal made meanwhile takes them, with as many more as it wants.

**The play reader's three, on the night's hash, mended here in the same function.** (1) With an enemy in sight by the lookout (a sail made out of a nation at war with hers), or at quarters, no shot is drawn for a signal: "No gun fired for the signal (four guns): her guns are loaded with shot." Empty guns are made ready as ever. (2) Of two signals ordered together, the second took the guns whose shot the first was six minutes drawing for empty ones, said "two minutes" and fired first: it waits for them now, and says nothing of its own. (3) A gun made ready and loaded with shot since fires no signal.

What is not built, and why. `keep the fog signals` fires no gun and never did: the half hour's gun is a sound that others hear while she keeps them (`ships._sound_of`), and nobody is told of guns for it. It is of the same kind as 582, and is left for a number. And "no hands to spare" is no case here: the game has no reading of hands to spare for a gun outside quarters.

`test_a_signal_in_fog_is_heard_by_the_guns_fired_and_by_no_others`, the ships session's, old beside new:

| Case | Old | New |
|---|---|---|
| cast loose, five ways of hearing | none heard to the second before she breaks out; eight guns fired, read | the same |
| secured, the same five | none fired, she is told so once, nothing heard | nothing heard to the second before the guns are ready; then eight fired, nobody told that none was, read |
| dismounted, the same five | not asked | what "secured" held: none fired, told once, nothing heard |

What it protects, that a gun not fired is heard by nobody, is held by the new case and by the seconds before the first gun in the others. It wants the ships session's pass.

## What is in the bundle, and what ran

By the owner's word on pace of 1 January 2027 (rule 12 of the gates page) group B, 587, 621, 622, 623 and 572 are one hash. What ran on it is told to the lead with its name.
