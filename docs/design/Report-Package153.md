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

**What it left, numbered 662 and ruled by the lead on 1 January 2027.** The officer's words are taken also where one sail alone answers to them and she is one that the captain's words may mean: "engage the nearer to starboard", told "engage the nearer frigate"; and, told only `lay her aboard`, either of the two that "her" may mean and no third. What the captain's words may mean is asked of the lookout's own rule (`Lookout.may_be_meant`, over `_meant` and `_hers_to_fight`, which `her_to_fight` asks too), and it is read only: no question is put by it. Three things go with it.

- A side that the captain gave is still kept.
- A friend among those that may be meant is nobody's choice but the captain's: told "engage the brig", with a French brig-sloop and a British merchant brig about, the officer may not name the merchant. As first named (6cfc515b7) that was so of the new road alone: by the older one, all that was said of her said again with more, "the British brig-sloop" was taken, and the guns were laid on her (the officer's reader; the trunk's own fault, under 565). Both roads ask now (`leave._a_friend_of_his_choosing`). **The part of 565 that this closes:** an officer's leave. Told "engage the brig-sloop" or "lay her aboard: the brig-sloop", with a French one and a British one about, he is refused the British one; where the captain's own words had none but her, he is not. What the captain's own order, or a captain by the rules, may lay the guns on is not touched by it.
- "The nearer" is the nearer of those the officer was asked of. The question bids him say "the nearer or the farther", and means of the two; with no question put to that officer it is the nearest sail of all.

Three cases of `tests/test_engage_answered_153.py` change by the ruling, and want a reader other than the builder:

| Told | The officer's order | Old | New |
|---|---|---|---|
| engage the French brig | engage the brig on the starboard bow to starboard | no | yes, she is that French brig |
| engage the brig | engage the nearer to starboard | no | yes, the nearest sail is the French brig-sloop |
| engage the brig on the starboard bow | engage the brig abeam to starboard | no | the case is "astern" now, and no: "abeam" is the beam with a point of slack either way, and the brig, five and a half points off the bow, lies there as well |

What they protect, that the leave is for no other sail, is held by the cases that stand and by the new ones: the nearer where the captain named another, a friend, a third, and words that choose neither.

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

**What an older game says where its replay parts** (tried on six saves of the trunk at 361853dea, kept without a checkpoint and opened here). With a no, or "aye" typed with a question up: "Its replay parted from the game as it was played between Forenoon watch (10:00), tick 1, and Forenoon watch (10:02), tick 120. From there the Amazon's log is another game's from the same beginning." With the captain turned in below, the deck taken back there: the log is the play's, and "One station's notes differ from the play's". Nothing parts in silence, and no words were added for it.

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

Judged apart, each asked and answered by itself: to tack and to wear; a course by `steer`, by points, or by `shape a course`; to reef and to take in; to clear for action and to beat to quarters; `give chase` and `engage`; `lay her aboard` and `grapple her`; to back any other topsail. A no to setting a sail is a no to `make all sail`, which sets it with the rest (the same reader's ruling, and the lead's: the builder had judged them apart); a no to `make all sail` leaves each sail by itself free, and `set plain sail` is another thing. Leave for either ends the no. Leave for a part of it ends the no to that part alone (the reader's should, in the second bundle): after "do not set the royals", "you may set the fore royal" leaves the main and the mizzen forbidden, where it freed all three.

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

What is not built, and why. `keep the fog signals` fired no gun and never did: that is carried fault 661, mended since (below). And "no hands to spare" is no case here: the game has no reading of hands to spare for a gun outside quarters.

`test_a_signal_in_fog_is_heard_by_the_guns_fired_and_by_no_others`, the ships session's, old beside new:

| Case | Old | New |
|---|---|---|
| cast loose, five ways of hearing | none heard to the second before she breaks out; eight guns fired, read | the same |
| secured, the same five | none fired, she is told so once, nothing heard | nothing heard to the second before the guns are ready; then eight fired, nobody told that none was, read |
| dismounted, the same five | not asked | what "secured" held: none fired, told once, nothing heard |

What it protects, that a gun not fired is heard by nobody, is held by the new case and by the seconds before the first gun in the others. It wants the ships session's pass.

## What is in the bundle, and what ran

By the owner's word on pace of 1 January 2027 (rule 12 of the gates page) group B, 587, 621, 622 and 623 are one hash. What ran on it is told to the lead with its name.

## Group E, first part: a ship's light is no mark (509)

Tried by night off the Lizard with a frigate's lantern two miles to the southward: on the trunk `take a bearing of the light` moved the account six cables. `is_a_charted_mark` in `freesail/world/reckoning.py` is the one question for the bearing and the fix: the land, its lights, marks and dangers are on the chart; a sail, a ship's light, the practice cask and a thing the world has put on the sea are not. **The cask's lantern** that the entry could not settle is by its reading the last of these: a point of interest is seen as a "mark", and the bearing spared only what was seen as a "cask". Read, not tried on a cask.

The line now ends: "... by estimation; it is none of the chart's, and the account stands."

Test: `tests/test_ships_light_no_mark_153.py`, truth 7-1170.

The primer, chapter 10: after "A bearing of a sail is given and moves nothing: she is no mark of the chart." there is a sentence more, "Nor is a ship's light by night, the practice cask or anything else afloat: the bearing is given, the line says it is none of the chart's, and the account stands."

## Group E, second part: a report on the slate's doubt (510). Nothing is built

**The passage.** The Spanish corvette from 46 20 N 8 30 W for a point off Rochefort at 45 55 N 2 30 W, sixty hours, the wind westerly and rising from 14 knots to 34, the sky overcast: no sight, no land and no mark, the course shaped again every hour from her own account. Six seeds. The truth against the slate was read each hour, with the doubt the master would have said at that hour.

Miles out by seed, then the master's doubt (the mean of the six), then how far out she was in doubts:

| Hour | 7 | 8 | 9 | 10 | 11 | 12 | The doubt | Out, in doubts |
|---|---|---|---|---|---|---|---|---|
| 6 | 2.08 | 0.36 | 1.74 | 1.39 | 0.77 | 0.79 | 2.0 E, 1.3 N | 0.85 |
| 12 | 4.37 | 0.78 | 4.57 | 2.87 | 1.47 | 1.67 | 3.2 E, 2.0 N | 1.26 |
| 18 | 6.54 | 2.19 | 6.03 | 5.31 | 2.05 | 2.09 | 4.6 E, 2.8 N | 1.33 |
| 24 | 8.44 | 2.74 | 6.97 | 7.99 | 2.02 | 3.17 | 6.1 E, 3.9 N | 1.31 |
| 30 | 11.88 | 3.81 | 10.34 | 12.02 | 1.73 | 3.2 | 7.7 E, 5.1 N | 1.52 |
| 36 | 15.63 | 5.25 | 12.93 | 13.49 | 5.41 | 3.89 | 9.4 E, 6.6 N | 1.45 |
| 42 | 17.92 | 6.43 | 16.13 | 17.72 | 8.28 | 4.17 | 11.2 E, 8.2 N | 1.46 |
| 48 | 20.32 | 8.01 | 17.36 | 22.44 | 10.82 | 4.93 | 13.1 E, 9.9 N | 1.44 |
| 54 | 24.12 | 7.46 | 17.69 | 28.82 | 13.62 | 4.6 | 14.9 E, 11.5 N | 1.49 |
| 60 | 20.41 | 4.18 | 20.88 | 31.45 | 16.32 | 5.93 | 16.1 E, 12.0 N | 1.55 |

The last column is the root mean square of how far out she was, measured in the doubt's own ellipse. An honest doubt of two dimensions gives 1.41.

**What it shows.** With nothing to correct her, the slate's doubt grows as it should, and it is honest: 1.26 to 1.55 from the twelfth hour on. The account stood to the eastward of her, that is ahead, in 323 of the 330 hours from the sixth on, by 3 to 8 miles on the mean after the first day; the six share one wind, so that says little of other winds. The entry's "why the account ran ahead at all" is of this size, and is within the doubt the master would have said.

**Where the slate claims too much.** The same passage at seed 9, with `set the reckoning to` given at the thirty-sixth hour, the position given being the account's own to the minute:

| Hour | Miles out | The doubt, left alone | The doubt, after the order |
|---|---|---|---|
| 35 | 12.0 | 9.22 E, 6.57 N | 9.22 E, 6.57 N |
| 36 | 12.6 | 9.51 E, 6.82 N | 1.0 E, 1.0 N |
| 40 | 14.07 | 10.71 E, 7.88 N | 1.84 E, 1.99 N |
| 48 | 17.03 | 13.18 E, 10.08 N | 4.07 E, 3.98 N |
| 60 | 20.64 | 16.12 E, 12.05 N | 6.9 E, 5.87 N |

The order moved nothing and told the master nothing, and "ten miles east or west" became "a mile". Twenty-four hours later the slate still claims less than half of what it should. That is the owner's game at 68h09, "the slate now boasts of a mile", and by the entry's figures it is the greater part of the fault. The bearing of a ship's light (509) moved the account half a minute before the order, and is mended.

**What was not settled.** Whether a cast of the lead that agrees with a wrong place lessens the doubt. It was tried at seed 9, the deep-sea lead ordered every two hours as she came near the land, and no cast that was read got bottom, for the way she had on; so the doubt was the same and nothing is shown by it. The owner's own passage was not sailed: its save is not mine.

**What is proposed, for the owner's word through the lead.**

1. A figure set by hand keeps the doubt the slate had. If it lies farther from the account than that doubt, the doubt is widened to reach the old place, since one of the two is wrong by so much.
2. A captain who knows better says so: `set the reckoning to 45 49 N 2 37 W, good to three miles`. Then that is the doubt.
3. The line says which: "The reckoning set to ... by the captain's order; the master's doubt of it stands, within ten miles east or west, nor seven north or south."
4. A departure and the pilot's fix, which use the same function, stay at their mile: those places are known.

The doubt's growth, the leeway and the stream are left alone. An older save keeps its slate; a replay of an order to set the reckoning would have the wider doubt from there on, and a fix taken after it would move the account more than it did.

## Group D: the water in a ship (529, 535)

**535, sailed first.** A merchant brig under her captain by the rules, at sea, given the leak that a strike on rock at 4 knots makes (0.6 m of the well an hour); the leak was set by hand and she was not sailed onto a rock. On the trunk she took in 64 tons an hour against 30 pumped, was said to be settling two and a half hours after, and went down four hours and forty minutes after, her captain having ordered the pumps and nothing else. With the mend the captain orders `stop the leak` within a minute, the carpenter has it stopped in just under two hours, and the well is dry some five hours later. `_stop_the_leak` in `freesail/world/captains.py`, in any state and any weather, after the shot holes under water, which were seen to already.

**535's own fault, found by the play reader and mended.** The caulking is hours of the carpenter's work, and is the same evolution as the plugging (`plug_shot_hole`). With it in hand for a seam of two tons an hour, a shot hole under water that came after was not plugged, and ships foundered that were saved before the bundle. Three things are changed.

- An order to `plug the shot holes` takes the carpenter off the caulking, where a hole lets in water (or will as she rolls) and there is a plug for it. The log says: "The carpenter leaves the caulking for the shot holes." It holds for the player's order too, which had waited its turn behind the three hours. The caulking is begun anew when it is next ordered, and her captain orders it when the holes are seen to.
- Her captain, by the rules, no longer counts the caulking as work in hand that a hole or a spar waits for.
- In action the captain sends nobody to a seam or a ground's leak unless the water gains on the pumps: it is four of the guns' hands for hours. 535 was for a ship with no enemy by, or one losing to the water, and both are as they were.

The play reader's scenes, sailed again on three trees: a seam of two tons an hour or a soft touch first, then holes of twelve centimetres half a metre under water.

| The scene | Before the bundle (d33026f59) | The bundle as read (fcca51ccc) | Mended |
|---|---|---|---|
| `first-action.yaml`, one hole in the Renard as she engages | plugged in 21 minutes, afloat at four hours | founders in 36 minutes | plugged in 24 minutes, afloat at four hours |
| a cutter, one hole | 16 minutes, afloat | founders in 2 h 18 | 16 minutes, afloat |
| a frigate, six holes | 124 minutes, afloat | founders in 3 h 24 | 125 minutes, afloat |
| a topsail schooner, one hole | 19 minutes, afloat | founders in 2 h 50 | 19 minutes, afloat |
| a corvette, four holes | 86 minutes, afloat | founders in 2 h 53 | 86 minutes, afloat |

In the Renard the plugging is ordered in the same second as before the bundle; the men who do it work a little slower.

**A hole high and dry waits for a leak** (the same reader's should). `stop the leak` plugged every hole in her side first, the dry with the wet. With a seam or the ground's leak open it is for the holes that let in water, and then the leak; `plug the shot holes` is for all of them, as before.

**The caulking has its own name** (the same reader). It was told as "plugging the shot holes" of a ship with none, in her log and by an enemy's glass: it is "stopping the leak" now (`PlugShotHoleScript.work`), and `belay stopping the leak` belays it.

An older game replayed by its orders, with a hole that came while the carpenter was caulking by the player's order, plugs it sooner than it was played.

**529.** When the water has fallen to four fifths of the settling mark: "She is no longer settling: the water has fallen below the orlop, with ... feet in the well." (`ship.settling_no_more`, a new kind of line, read everywhere aboard), and the warning may be given again.

**556, found on the way.** `freesail/world/ground.py` set the ship's leak afresh at every grounding, so that a soft touch after a strike on rock cured the rock's leak. The greater is now kept, and with it which bottom made it. Whether two leaks add is not decided and not built, and no equation is changed.

Tests: `tests/test_water_in_her_153.py`, truths 7-1168 and 7-1169.

The primer: chapter 25, after "the log says she is settling", has "and when the pumps have brought it down to four fifths of that, that she is no longer settling"; chapter 11's table of events has `at she is no longer settling`.

## Group F: the ship's own orders (522, 538, 539)

**522.** A ship that is filling away takes `steer <course>` and `full and by` as the course she fills to, which `fill away and steer <course>` gives already. The ruling of 30 September stands and is in the test: a ship heaving to, or hove to, is refused as she was. Points ("come up one point") are refused with what to say. It is for an order that someone gives. Her captain by the rules, and a standing order, are refused as they were and give the course again when she has filled: taken from them too, it moved two pinned days of the captains' trials, and neither for the better (Ushant under her lee, three refusals made orders and no more; the merchant in thick weather, at anchor a minute later and a little farther in). Both are the trunk's again, and no pin is touched. An older game's orders are replayed as they were answered, by the mark that 527 has (`World.nations_names_from`): refused until the second it ends at, and taken after. A course that she cannot be given as she fills, on the other tack or too near the wind, was promised her all the same ("she has S (180°) when her sails are full"; the play reader). The answer says now why not, in the words that the line of her filling has (`FillAwayScript.not_to_be_laid`, which both ask): "She is filling away; E (90°) lies on the other tack; she is kept full and by on the starboard tack: tack or wear for it."

**538 is the trunk's now.** Package 148's mend of 565 (`Lookout._none_of_ours`), merged from the trunk, gives no chase of a ship of ours called by her kind, and refuses it with the words that would be hers where no stranger answers. Mine did the first and not the second, and is taken out; truth 7-1172's test holds theirs.

**539.** `across the <ship>'s bows` with any name the deck has, fired from the side she bears on; a name nothing answers to is refused with the sails in sight. `run out the guns` given twice says how many are run out. **Not settled:** why none was run out in the owner's game.

Tests: `tests/test_ships_own_orders_153.py`, truths 7-1171 to 7-1173.

**A fault of mine, found by the older tests and mended before the hash was named:** the new function for the side a ship bears on had the name of an older one in the same file, `_side_of`, and took its place, so that `engage` failed. Its name is `_side_a_bow_lies`. The tests of `engage` that stood already caught it (`test_signals`, `test_between_hulls`, `test_sail_keys_ours`); none of mine gave `engage`, for which there was no need beside theirs.

The primer: chapter 11 (`steer <course>` and `full and by` while she fills away), chapter 15 (`chase the brig` is never a brig of ours unasked), chapter 22 (`fire a shot across the brig's bows`, from the side she bears on).

## Group G: the world's ships and what they say (527, 533)

**527.** A ship put on the sea is manned with her nation's names where the nation has a list; else with her file's. The scenario's own ship keeps her file's. (In the bundle as named up to c3b3930d6 she did not, where she flies another flag than her file's: the British schooner of `trial-trade-stranger.yaml` had English names for her American ones, and so had an older save of such a ship, replayed. A pinned day found it, by seven lines that named her captain and her officer, and is the trunk's again to the letter.) The names are drawn by a twin of the dice that the muster is drawn by: a list of another length had moved every draw after it, and with it each one's skill. A foreign ship's people are now who they were in all but name. A checkpoint keeps the people it has, and a ship that slept wakes with her own. A replay of an older save named a foreign ship's company anew, so that its log and its orders ("say as Captain Salvador") were of people not in it: the save has a mark now, the tick from which the rule holds (`World.nations_names_from`, as `wakes_below_from` is), and one without it is replayed with the names it was played with. A ship first met after that save has her nation's. An older save is known by having no mark, and by nothing else; the tick it ends at is then the mark, and is written in every save of the game after it.

**Two of one name, and 527.** The British list gives a small brig two Mr Popes, her master and her carpenter. With the carpenter aboard us, `where is Mr Pope` and `say to Mr Pope` found the one in our gunroom, and the director's `say as Mr Pope` the master on his own deck, two cables off. `People.find_anywhere` now finds one who is aboard the ship spoken from before another of his name elsewhere. The two cases of truth 7-1163 in `tests/test_who_hears_153.py` were red by it and stand unchanged; a new test there holds it whatever the lists give. Since the join with the trunk of 2 January 2027 a ship that is given her nation's names has no two of one surname among those her file names by post or role (`people.no_two_of_a_name`): the second changes names with the first of the hands whose surname none of them has. No draw is added, and nobody's skill is another's. A ship whose file has her nation's list already is named as she was, and may have two.

A save with no mark can be made after the mark: an older copy of the game opens this build's checkpoint and saves it, and writes none. Tried with the trunk at 361853dea: a corvette met in this build ("Captain Pope"), a second met in the older copy ("Captain Galindo"). Opened here from its checkpoint, both are who they were. Replayed here, the first is named from her file ("Captain Vallejo"), and the loader says that the replay parted from the game as it was played, and where. `wakes_below_from` has the same bound. To close it the older copy would have to write what it does not know of.

**533.** Her answer to a hail takes her voyage from her captain's intent, where its ports are known, and from the goal she was put on the sea with where not. A captain on a station or a fishing ground has a place in the intent and no voyage, and is answered for by the goal as before. The bundle as first named (3799ed539) read that place as a port: a French privateer under British colours, hailed, said "For The lizard", her own cruising ground, where truth 7-143 has "For Falmouth", a lie. That truth was red and stands unchanged.

**557, found on the way.** "On the King's service" was in the hail's table for every nation. `service` in `data/captains/hail.yaml` now has whose service it is by nation, and by the scene's date where the state changed its head: the French ("the Republic's" to 17 May 1804, "the Emperor's" after) and the Batavian (to 4 June 1806, "the King's" after). What the game knows of both: the vessel's nation, and the ship's own clock. A nation with no row of its own says "my country's". The dates are from memory, as the rest of that file is, and are marked so. "The French national corvette", in the same table, is left as it was.

Tests: `tests/test_worlds_ships_153.py`, truths 7-1174 and 7-1175.

**A test that held a name.** Three truths in `tests/test_mends_120.py` (7-709) are written round the brig's mate, "Mr Cannon", whom a British brig's company drew from the American list. Her people are named from the English list now and the mate drew another name; the tests give the mate that name by hand (`_mr_cannon`), and hold what they held. It wants a reader other than the builder.

| Old, in three tests | New |
|---|---|
| `cannon = brig.people.find("Mr Cannon")` | `cannon = _mr_cannon(brig)`, which gives the brig's mate that name |

**And five more, of the same kind,** found by running the files that speak of other ships' people. Four tests of `tests/test_company_moved.py` are written round the Fly's master and mate, "Thos. Bradley" and "Obadiah Cannon", drawn for a British cutter from the American list. They give the two those names by hand (`_named_as_written`, called once after the scene is made), and every assertion stands as it was. One test of `tests/test_the_ship_herself.py` reads the whole line of a French merchant brig:

| Old | New |
|---|---|
| "... Commanding: Mr Bradley, merchant; " | "... Commanding: Mr Goff, merchant; " |

What it protects, that she is told by her own name and class and not by her file's ship's, is held as it was. All of these want a reader other than the builder.

## Groups G, H, F and I, the rest: the small things of the second bundle

**517.** Hove to by the director's order, a ship lies so through an order that is not of her sailing (a boat, the people, the port, a signal, a reading of the reckoning), for as long as was said; an order of the helm, the sails or the anchor is instead of it. With a boat of hers away she waits for it past her time, and fills when it is back. Her captain's own reasons for taking her up, and the event a hold is named until, end it as before. At far detail, where she has no boat to send, it is as it was.

**518.** An intent changed by the director (`ship "X": intent ...`; `captain: intent ...`, of the player's own ship) is put to the model that holds her captain's station, as a word that wakes one standing by: "Your orders are changed: <the intent's words>." The sentence is the owner's to settle, and was approved by the owner on 1 January 2027, through the lead. The order's answer ends "it is put to whoever holds her captain's station, as orders changed", and the warning that the rules captain will not follow a free intent is said only where nobody holds it. Given again in the same words, it is no change and nothing is told. The reason of the turn, which the model reads too, and in the notice that ends its stand-by, is "your orders are changed"; it was "your orders, changed", words of the builder's that nobody had approved (the officer's reader). At the chat door the sentence stands with no "The captain tells you:" before it, where the one told is the captain; every other word there keeps it. The reason, that, and the answer to the director as it is were approved by the owner on 2 January 2027, through the lead.

Of the officer's reader's shoulds. *The player* is not told, for the game gives the player no seat at a captain's station; the code and this report had said "a model or the player". *An older save opened by its acts*, in which a seated captain's intent was changed, leaves the word waiting, and the model has it at the opening: each change of that game in its order, the last of them the orders that stand. It is left so. What is said is true when it is read, if late; the loader says that the replay parted; and to hold it back would want one more mark in every save. *One who was paused*, and is resumed, is not told of what changed meanwhile: open.

**523: two causes, and the entry had one.** Nothing set `commander` on the line `signal.read`; it is set where the sender commands this ship (`signals.commanded_by`). But with the player's ship in a set under another no such line was written at all: the least captain that reads for a far vessel with no brain (`signalling.brainless_minute`) read for the player's ship too, since she has none, and into her own locker; her lookout then found the signals read, and nothing of them was in her log. A ship with her own lookout reads for herself now. It means that a player in company sees the commodore's signals in the log, which the player did not.

**531.** The refusal says what the deck knows: old, "She is beyond hail, 6.1 cables off; within four cables she may be spoken by the trumpet."; new, "She is beyond hail: the trumpet carries four cables, and the lookout judges her six cables off, by eye.", or, where the lookout has her at about four, "..., and she lies farther off than she looks: four cables, by the lookout's eye." The director's own refusals keep the true figure.

**532.** In `squadron: "..." of <nation> under <ship> with <ship>, <ship>, <goal>` the ships are all the clauses before the goal. A clause that is no ship on the sea and begins no goal is refused by its name, and is not made part of the goal.

**534 is not here.** Built by itself, its one half had a commodore's signal of guns read by nobody, for her guns are secured on passage. By the lead's ruling of 1 January 2027 it comes with its other half, a gun made ready and fired, and with 582, in a hash of its own.

**635, found with it: the trunk stops on a signal.** A ship at far detail that obeys "alter the course to starboard" or "to port" (British night Nos. 40 and 50, "steer two points to starboard") stopped the game with an error: the course reader answers that it reads no course, and the code waited for it to fail. Mended in `signals.far_perform`, with a test.

**545.** `decline the pilot` with the cutter in sight and sent away: "the Falmouth cutter in sight is sent home already", and no longer "no pilot's boat is in sight". A pilot's boat hailed answers as one, by a row of her own in `data/captains/hail.yaml`. **Not settled:** why the cutter came on again in the owner's game.

**546.** A sail answers to what she has been called since she was sighted, where no other in sight answers to it now. By her colours she is what she shows now and not what she has hauled down, as 565 has it.

Tests: `tests/test_small_things_153.py`, 20 cases. No test of the trunk was changed for these.

By the owner's word on pace of 1 January 2027 (rule 12 of the gates page) group B, 587, 621, 622, 623 and 572 are one hash. What ran on it is told to the lead with its name.

## Group C: what a typed address means (536, 540, 543, and 494's signal book)

**536.** A line of `say to` that begins with a person aboard, by name or by post, is said to that person whatever comes after (`_begins_with_a_person` in `freesail/orders/signals.py`), unless a sail is known by that name. And a ship's name ends where it ends: "hail the brig we have seen a boat, take care" hails the brig.

**543.** A name in small letters is a name where a ship is known by it. "Hail her Pilot cutter, we have no need" hails her, and says the rest. "Hail sail ho" stays the lookout's.

**540.** The numbers go to the twentieth, in words and figures, and "letter No. 6" is read. `take the letter from X` looks for that letter before it looks for "the letter" and a place to take it from, which is why it named two. A thing the refusal lists is found by the words it lists it by, with "gray" for "grey" and with no accents.

**494, the signal book.** A signal the book has not got is answered with its nearest meanings and their numbers, where any shares a word with what was said:

| Old | New |
|---|---|
| "'land ho' is no signal of the britain numerary book; say one of the book's meanings ('make the signal to chase', ...)." | "'land ho' is no signal of the britain numerary book. The nearest in it: No. 11, 'land in sight'; ... Say the meaning, or the number ('make the signal No. ...')." |

The number is said only where it makes that signal as it is given. A commodore with a convoy has a bare number read in the convoy's book first, where No. 11 is "the convoy to anchor": there the nearest are said by their meanings alone, "Say the meaning." (the play reader, who was offered No. 11 for "land in sight").

**An older save** replayed by its orders may take as said to a person a line it refused as a hail, and as a hail a name in small letters it refused. A checkpoint is not touched by it.

Tests: `tests/test_what_an_address_means_153.py`, truths 7-1164 to 7-1167.

It joins above package 151's pieces 1 to 6, which are on the trunk. Where it met them: a name that fits several things is answered from one list now (`_several` in `freesail/orders/free.py`), and "the sixth letter" and "letter No. 6" count by that list.

## Tests of the trunk changed by the second bundle, old beside new

Each holds a name, and the name is not what it protects. By 527 a foreign ship's people are drawn from her nation's list, and a ship of a type whose file is written for another nation is manned anew. Each wants a reader other than the builder.

| Test | Old | New | What it protects |
|---|---|---|---|
| `tests/test_captive.py`, the parole asked by doctrine | a French frigate's "Captain Pope, in the cabin: Votre parole" | "Captain Goff, in the cabin: Votre parole" (of Le Goff) | that the French captain asks, once, in French |
| `tests/test_the_ship_herself.py`, a far hull told as herself | a French brig's "Commanding: Mr Bradley" | "Commanding: Mr Goff" | that she is told as herself and not as her file's ship |
| `tests/test_company_moved.py`, four tests | the Fly's master and mate by the names the file gave | the same names, given them by `_named_as_written` | what is done with those two people |
| `tests/test_mends_120.py`, three tests | "Mr Cannon" | `_mr_cannon` | the same |
| `tests/test_known_truths.py`, truth 7-655 | every one of the brig's first three people called "Mr" has a namesake made ashore, and then "Mr Pope" is made | the same three, her own Mr Pope not among them, since "Mr Pope" is made after; no assertion changed | that a name borne in another ship's company refuses no new person, and a name made once is refused twice |
| `tests/test_hails.py`, a captain spoken for from where he stands (a slow test) | the Nancy's captain by the name the file gave, "Mr Bradley" | the same name, given him by one line; no assertion changed | that he speaks from the deck he stands on, and from nowhere else |

"Goff" is the last word of the surname drawn, as every such name is made; "Captain Le Goff" would be better, and would change the names of ships already French. It is not touched.

## The plants of 572, 621, 622 and the second bundle

Sixteen, one at a time (and one for 534, which is out). Fifteen were red: 517, an order of any kind taken instead of lying to, and no waiting for her boat; 518, not told; 523, nothing said of the commander, and read for her before her own lookout; 531, the eye not said; 532, the list ended at its first comma; 545, the cutter not seen, and answering as a merchant; 546, forgotten; 621, told and nothing given; 622, refused as it was, and another officer named; 572, the others keeping the deck, and a deck held over that stays. One was not: 572, a paused officer passed over for the next as the captain goes below. It has a test now, red with the plant in. Groups C to G had twenty: nineteen were red, one or more for each fault; the one that was not, a warning shot from the side away from the ship named (539), has a test now, red with the plant in.

## The second bundle joined with the trunk of 2 January 2027 (stages 26 and 27)

Stage 28 had six tests red by this bundle. One pin of one of them is changed, by the lead's leave; the others stand as they were.

- **`test_516_case_5_a_brigs_people_taken_off_...`.** The brig's master and her carpenter were both Mr Pope by 527's draw, and the test counts her people by their names. Mended on this side (above, under 527).
- **`test_the_pilot_allows_for_the_set_..._on_the_flood[113000]`: aground.** It replays a game of October by its orders. An officer's `steer SSW`, refused in October because she was filling away, was taken in the replay by 522, and at second 113000, where the pilot is given the conn, she lay 630 metres to the northward. Mended on this side: the older game is replayed as it was answered (above, under 522), and the test passes as it stands.
- **The grounding itself is no work of this bundle, and is a fault of the pilot's.** The game saved at 113000 by each build was opened by the other. From this bundle's place the trunk of d33026f59 puts her aground too, in the same minute; from the trunk's place this bundle brings her to the berth. He rides out the flood, weighs, is taken aback again and again on his leg to the northward of the Mingan, and sags on to it on the first of the ebb. It is numbered 683, the trunk's. SCENE683
- **Truths 7-590 and 7-591, and the range audit's sampled and full sweeps: a dated key with no class.** `service.*.until` in `data/captains/hail.yaml` (557) is read by the calendar, and has its row in `tools/audit_range.py` and in `docs/dev/RangeAudit.md`.
- **Truth 7-923, `convoy-station` under the rules-based captain.** The commodore signals "the ships astern to make more sail" at 18 minutes. The player's ship in a convoy could not see it: by 523 her own lookout reads for her now, and her captain makes sail.

  | Sixteen hours | Old (the trunk) | New |
  |---|---|---|
  | minutes off her station, of 960 | 957 | 957 |
  | cables off at the 1st, 2nd, 3rd and 4th hour | 39, 44, 40, 40 | 39, 49, 51, 51 |
  | at the 5th, 8th, 12th and 16th | 84, 333, 642, 1000 | 54, 147, 222, 242 |
  | the commodore's signals read | 0 | 1, at 0 h 19 m |
  | signals answered | 0 | 5, by the other ships, at 0 h 20 m |
  | the pin | the commodore's signals read: 0 | 1 |

  The cost: from the second hour to the fourth she is five to twelve cables farther off than she was. From the fifth on she is nearer. That she keeps her station for three minutes of the sixteen hours is as it was. For the officer's reader to pass by name.
- **`test_the_pilot_allows_for_the_set_..._on_the_flood[113000]`: aground.** It replays a game of October by its orders. An officer's `steer SSW`, refused in October because she was filling away, was taken in the replay by 522, and at second 113000, where the pilot is given the conn, she lay half a mile or so to the eastward. Mended on this side: the older game is replayed as it was answered (above, under 522), and the test passes as it stands.
- **The grounding itself is no work of this bundle, and is a fault of the pilot's.** The game saved at 113000 by each build was opened by the other. From this bundle's place the trunk of d33026f59 puts her aground too, at the same second; from the trunk's place this bundle brings her to the berth. He rides out the flood, weighs, is taken aback again and again on his leg to the northward of the Mingan, and sags on to it on the first of the ebb. It wants a number of its own.
- **Truths 7-590 and 7-591, a dated key with no class.** `service.*.until` in `data/captains/hail.yaml` (557) is read by the calendar, and has its row in `tools/audit_range.py` and in `docs/dev/RangeAudit.md`.

## Carried fault 661, and the readers' lines

**661: the half hour's gun.** A ship that kept the fog signals under way in company was heard to fire a gun every half hour, and none was fired: not seen in the view, not told of, and heard though every gun of hers was dismounted. It is fired now by the rule of a signal's guns (`signals._keep_the_fog_gun`): from one cast loose and empty, or from one made ready for it, the first as soon as it can be and the next each half hour after. The log says once "One gun is made ready for the signal (one gun every half hour): ...". Others hear it from the first one fired. Where none can be fired she is told so once, it is tried again at each half hour, and she is heard as one that beats the drum, within the mile. At anchor, alone, in clear weather, or when the signals cease, there is no such gun. A far ship, whose guns the game does not work, is heard as before. It is one rule for the player's ship, a model's and a captain's by the rules.

*Left as it was:* "in company" is a ship under another's orders. The commodore of a company beats the drum, as before.

**The play reader's two lines on the fog's hash.**

- *The shot was out of all the guns from the first second of the six minutes.* It is drawn from one gun after another now, over the four minutes. With an enemy seen, or at quarters, the rest keep theirs, and the signal is fired from those already drawn; where there is none she is told that her guns are loaded with shot.
- *An old signal of which no gun could be fired was fired late, when guns were found, with a new one of the same guns up: read twice.* The one made again is fired, and not the old one. An old one with none made since is fired when a gun is found, as before.

**The officer's reader's (VERDICT-83).** A captain's station that is paused has the word of its orders changed when it is resumed; the answer to the director does not say that it was put to anyone.

**The play reader's, of the second bundle.**

- A liar is bound for no port of a nation at war with the colours shown: a French trader under British colours answered "for Brest", and names another port of the nation shown.
- A Dutch man of war is "the King of Holland's" from 5 June 1806, as her service was already. The nations' table has the Batavian Republic still, whatever the date.
- `say to the master of the brig: where bound?` is a hail to the brig, and went to this ship's own master. So for her captain, commander or skipper, with a colon or a comma after; a word to one aboard is as it was.

**Left, and why.** A prize taken before her people were made has her captor's nation's: whether those aboard are the prize crew or the prisoners is a question of what a prize's muster is, and not of a name. An older copy of the game that opens this build's save and saves again marks it later, as `wakes_below_from` does.

**One test of the trunk changed**, by the lead's leave of 2 January 2027, for the play reader to pass: `test_the_shot_is_drawn_from_a_secured_gun_for_a_signal_and_put_back`.

| Old | New |
|---|---|
| two seconds after the order, four round shot back in the locker and four guns empty | none at two seconds, and one more at each minute after, to four at the fourth; at each look the rest of her guns have their round shot in them |
| four guns fired after seven minutes more | the same |

What it protects stands: the line told, the shot put back to the count, four guns empty, four fired. That an enemy seen part of the way leaves the rest loaded is held in `tests/test_fog_gun_153.py`, by an enemy's colours made out and by beating to quarters.

Tests: `tests/test_fog_gun_153.py` and `tests/test_readers_lines_153.py`.
