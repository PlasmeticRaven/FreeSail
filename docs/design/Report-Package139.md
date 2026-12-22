# Report: package 139, first step: the floor of waking, and the clock given back

Branch `claude/pkg-139` (the brief's `claude/pkg-139-floor` was corrected by the lead on 21 December), cut from the trunk `claude/dreamy-darwin-d77nty` at **cb701eee**. The trunk was merged in twice, each a merge and never a rebase, each without a conflict: at **30507ba** before the first push (records, the gate's page, the chart's two locks with their test), and at **5201303** before the second (package 148's Part A among it, which changed `freesail/ui/server.py`, `freesail/agents/api.py` and `tests/test_knowledge.py` beside this package's lines there; the files it touched and this package's own were run again on the merged tree: 368 passed on the fast tier). The brief is `docs/dev/briefs/Brief-Package139-Floor.md`, with the lead's one list of 21 December 2026, 23:05 UTC, which this report takes as part of it. Every run reported here is Python **3.11.18** (an environment of its own, `python3.11 -m venv`, since the container's `python3` is 3.13).

**No model was seated or asked anything, and no test or probe reached the network.** Every held station in a test is the scripted fake's, or a harness whose replies the test hands in.

Truths **7-1040 to 7-1058** are this package's (section 10); 7-1059 is not used.

## 0. What the lead most needs to know

1. **The floor is cheap where nothing happens and dear where the ship is being worked by another hand.** In the count (section 6): a quiet night passage, 2 wakes a watch where it was 1 (the sunset and the sunrise are notable lines); a day at anchor in a busy road, 3.8 a watch where it was 1.3; but **a seat aboard the convoy's commodore while the rules captain works her, 92 wakes in one watch where it was 8**. Eighty of them are the sail-handling's own notable lines (`order.accepted`, `sail.set`, `yard.braced`, `sail.reefed`, `evolution.waiting`, `sail.taken_in`). The owner's rule is "every notable event", so I built that and lowered nothing; the kinds are listed in section 6 for your ruling. This is the study's R5 ("no wake for routine by another's order"), which the brief says is not this step's.
2. **One line in `freesail/agents/mcp_server.py` is changed**, outside the bridge's lock and its ways out: the bridge composed its own words for a stand-by taken in its turn and so never showed the game's answer, the warning for a lowered floor among it. Section 8 says exactly what, and how to take it out if package 148's builder would rather carry it.
3. **Pinned days: sixteen held, one moved** (section 7): the old letter save replayed from its journal alone, by one line's weight (the captain gone below, now notable). The load from its checkpoint keeps the old digests. The pin is changed old beside new and is for another's passing.
4. **Scenes 1 to 13 are tests, and each fails with its mend out** (section 5), with two honest limits: the repeated touches of scene 13 and the far guns of scene 11 are the game's own lines written by the test's hand with the game's own data, not a grounding and a fight played through; and scene 4's "a call wakes him" passed on the trunk already (the mend there is the waking rested).

## 1. Declared first: every difference in what is served, against the trunk at cb701eee

### 1a. A player is served

1. **New lines in the play log of a ship that sees or hears other ships firing** (`lookout.firing`, and `lookout.firing_close` inside the close-aboard mile). The opening, notable: "The sixty-four on the larboard bow has opened fire on the razee right ahead."; "The sail on the starboard beam is firing; her mark is not in sight."; "The brig on the lee bow is under fire from guns to the SE, not in sight."; "Guns to the SE, nothing in sight." (by night "The flashes of guns to the SE, nothing in sight."). While it goes on, routine, once a minute: "... still fires on ...: 3 shot in the minute." (and the three other forms). Its ceasing, notable: "... has ceased firing." or "The guns to the SE have ceased." The player's own ship is told so of a far action only where her lookout has the shooter or the mark in sight; the far action's own "The sound of guns to the SE, distant about 9 miles: an action off the horizon." is unchanged, and where both are written the player reads both (the second says who).
2. **Three lines' weight raised from routine to notable.** The captain gone below and come on deck ("The captain went below to his cabin; the deck is the officer of the watch's.", by his own order or to write a book; and his coming on deck). A hoist seen that her people cannot read ("... makes a signal: two flags at the main, a signal we cannot read: not of our book."; the fog gun "in the fog, a signal we cannot read."). And the lookout's hail of land judged inside the close-aboard mile, where the ship is not riding at anchor ("The land about the Lizard close aboard on the starboard bow, bearing NE by N, distant nine cables."). The words of both are the trunk's. At sixty times and faster a notable line is kept where a routine one is rolled into its hour, so the player sees these where they were folded.
3. **The clock, with "ease on station" on** (off by default; the browser's server only). OLD: every sample of a station of the followed ship moved the setting to 1x, said "Compression eased to 1x: the captain is sampled.", and left it there. NEW: "Compression eased to 1x: the captain is sampled; it goes back to 60x when the sample closes."; then "Compression returned to 60x: the captain's sample is closed." (`driver.returned`, new); or, where the station spoke to the player while its sample was open, "Compression held at 1x (it was 60x): the captain spoke to you while its sample was open; raise it when you will." (`driver.held`, new). A station that speaks to the player out of its turn eases it as before ("... the captain speaks."), with one narrowing: only a word the player's person hears, being where that person is (before, any word a station said, heard or not). **What a player who had it switched on will now see:** the game puts the setting back after each sample instead of leaving the evening at 1x; it stays at 1x only when a station has said something to the player, when an urgent line came, or when the player set it. The scripted watcher (`--watcher fake`), which answers within the tick, no longer moves the setting at its samples at all.
4. **The clock, at either driver, whatever the option:** "Compression eased to 1x: an urgent event for a station aboard another ship." (routine, `driver.eased`) when an urgent line is written on the log of a ship other than the followed one that has a station held; and "Compression eased to 1x: the captain asks the clock kept; raise it when you will." when a station's stand-by carries `; the clock kept at 1x` ("a station aboard another ship asks ..." for one not on the followed ship). Both move the setting, which is the player's to raise.
5. **The default pace rule is unchanged** and writes no new line.
6. A visitor's word to a seated captain: the log's line is the trunk's (`person.spoke`); what changed is who it wakes (1c).

### 1b. A director is served

7. The same new and raised lines, wherever its samples and its truth carry a ship's log: so a director sampled on notable lines is sampled at a firing's opening and ceasing, at an unread hoist and at land close aboard, where it was not.
8. **The director is under no floor**: its stand-bys end as they did. A clause on its stand-by is refused: "The director's stand-by takes no clause: the floor of waking is not under the director, and the clock is not held for it. ..."
9. Its brief's fixed head and the `stand_by` tool's words are every station's (1c, items 17 and 18), and say in their last sentence that the director's station is under no floor.

### 1c. A model's seat is served

10. **A stand-by ends at a notable line that reached the station, whatever it named** (not the director's; not a man asleep below). The wake's line and reason: "A notable event: <the line's words>".
11. **The stand-by's answer.** OLD, whole: "Standing by until a sail sighted; you will be sampled then." NEW: "Standing by until a sail sighted; you will be sampled then. Also ending it, whatever you named: a notable event that reaches you where you are (the floor), an urgent event, a word or a question to you, a call; and eight bells if nothing has come. A thing that goes on wakes you at its first line, at each change, and after 5, 10 and 20 minutes, then every 30. Not waking you: routine lines, and words out of your hearing." With the deck, ", a line of danger" after "a call". With a clause, "at every line of it, as you asked" or "... and every 2 minutes as you asked", and " The clock is kept at 1x for you until the player raises it." Lowered: "Standing by until eight bells; not to be called for less; you will be sampled then. The floor is lowered: notable events will NOT wake you this once. Keep the floor on unless you are absolutely sure nothing is happening. Still waking you: an urgent line, a line of danger while you have the deck, a word said to you, a call. Your next stand-by stands on the floor again unless you say it again." (and, without the deck, " You have not the deck: a notable line of danger will not wake you.").
12. **Where the answer is said.** At the MCP bridge a stand-by taken in the station's turn now gives this answer (it gave the bridge's own first sentence alone); out of turn the bridge's "Taken while the game had the floor." follows it. At the API door and the local runner the door's own words are followed by it: "Standing by: this ended your turn (...), and the next message is the sample that ended the stand-by. Standing by until ...". The conversation kept in a save carries it (`Reply.stood`, written only where there is one).
13. **Turning in.** OLD: "Turned in below, in the cabin; you sleep until you are called, an urgent line wakes you, and you wake of yourself when you are rested." NEW, the same and: " Also waking you: a gun, the ship striking, all hands, firing within a mile. Not waking you: the floor's notable events (a signal, firing in sight beyond a mile, a sail); whoever has the deck is woken by them and may call you."
14. **New refusals, each saying that nothing was changed.** A clause that cannot be read: "'and leave me be' is not a clause a stand-by reads. After the conditions, a semicolon and any of: 'not to be called for less' (...); 'keep me told at every line' (...); 'keep me told every 2 minutes' (a span from one minute to five); 'the clock kept at 1x' (...). Nothing was changed: you are not standing by." A span under a minute or over five. A sleeper's stand-by with a clause that lowers or asks for more. "A report" while the officer of the watch's station is held: to its holder, "No report will come to the officer of the watch: 'a report' is the word the ship's own officer of the watch sends down to the captain below, and he sends none while the officer of the watch's station is held. You hold it: the duty to report is yours ('call the captain'). Stand by for the thing itself ('a sail sighted', 'a wind shift', 'the captain called', 'a word on deck'). ..."; to another station, "... Its holder's words reach you as words: stand by for 'a word on deck' or 'the captain called', or for the thing itself. ..." "The boat's report" with all her company aboard: "The boat's report will not come to the captain as she is: ... Stand by for 'the boat alongside', 'a message' or 'a word on deck'. ..."
15. **Every wait for an event has a bound, with the deck or without** (the director's and a sleeper's excepted): it ends at the next eight bells with "eight bells, and a sail sighted has not come". So a station off watch standing by for events only is woken once a watch where it was not woken at all. The two refusals that went with the bound for a station with the deck now reach every station, in words that do not say it has the deck: "The watcher's wait for an event ends at the next eight bells: six bells will not be struck before then. ..."; "The watcher cannot stand by until the turn of the tide as she is. ...".
16. **The wake names the one condition that came.** OLD, where the first of several came: "the change of the watch, or a wind shift, or a report, or the captain called (one of: the change of the watch, or a wind shift, or a report, or the captain called)". NEW: "the change of the watch (one of: the change of the watch, or a wind shift, or a report, or the captain called)". The later conditions' wakes are as they were.
17. **New reasons a stand-by ends.** "a thing that goes on, the firing in sight: <the line>" (the bound, or the span asked); "you are sent for: Mr Pearce is sent for; ..." and "you have come where you were sent for: ..."; "a word from Captain Bowen, a visitor" with the word "Captain Bowen, a visitor of the Amazon, on the quarterdeck, to you: ..." (it was overheard only); for a far hull's sleeper, "you woke, rested" (it never came). A repeated grounding's urgent line no longer wakes at each touch (section 3).
18. **A notice the waking sample carries**, where repeats were gathered: "Not woken for, and gathered while you stood by: 6 more lines of the firing in sight (it began at Forenoon watch (10:04)); in the log."
19. **The log's line for a stand-by with a clause** carries it: "[watcher] Standing by until eight bells; not to be called for less." Its data gains `lowered`, `told` or `clock_kept`, each only where asked: a stand-by without a clause is written as it always was.
20. **The words every station is given**: the brief's stand-by paragraph (`agent.STAND_BY_WORDS`) and the `stand_by` tool's own words end with `floor.FLOOR_BRIEF` in place of "An urgent line in the log wakes you whatever you stand by for, and the notable lines logged while you stood by come with the sample that wakes you, counted and listed." (which is no longer true); the list of events gains `'the firing in sight'`; the library's page of the stand-by gains four lines; the primer's chapters 16 and 19 gain a paragraph and a section, and chapter 11's table of events the row `at the firing in sight` (a standing order may be hung on it, as on any event of the registry). The consent brief is not touched.
21. `interim` (what a door shows a model that asks again while it waits) gains `answer`, the stand-by's answer, while it stands by.

## 2. The clock's two roads, door by door (the first thing found)

No door touches the clock. `remote.py`, `mcp_server.py`, `local.py`, `api.py`, `codex.py` and `repl.py` hold no line that reads or sets the compression, and a test now fails if one begins to (`test_no_door_sets_the_compression`). Both roads are the driver's, so the road a seat went by was decided by which driver hosted the game, whether the option was on, and which hull the seat was aboard.

- **Road (a), the pace rule** (`Pace.rate` in `freesail/ui/console.py`; `harness.open_samples`): in both drivers. It counts every hull's stations, the director's too, and leaves out a replay's recorded station. It writes no line but the one at 120 real seconds.
- **Road (b), "ease on station"** (`Driver._ease_for_station` in `freesail/ui/server.py`): in the browser's server only; the console has no such option. Set by `--ease-on-station`, the instruments' box or the harbour's new-game box; off by default. It fired when a station's count of samples rose or a station spoke, and it looked only at `self.world.agents`: the followed hull's stations and the visitors aboard her, the director left out.
- **Why some of the owner's seats went by the second:** with the option on, a seat aboard the ship the player followed moved the setting; a seat on any other ship (a captain of another hull, a director's seat there) was seen only by the pace rule and came back of itself. The triage's own example agrees ("the officer of the watch, of the liebre, aboard the liebre's launch is sampled" is a seat in the followed hull).
- **By door.** The API door, the local runner, the MCP bridge and the outside agent's door (which is the MCP bridge, started by the harbour) all sit behind the same desk and go by (a) always, and by (b) as well when the three conditions hold. They differ only in how long a sample stays open: at the API door and the runner until a reply with no call, or a stand-by; at the bridge from the turn until `say` or `stand_by`. The console is road (a) and the urgent easing. The REPL is its own game in lockstep.
- **The urgent easing** (`_ease` in both drivers) heard only the followed hull's log; an urgent line on another stationed ship eased nothing. So the owner's note 11 read wide is new behaviour, and is built (section 1a, item 4).

**As built:** road (a) untouched; road (b) holds and returns as (a) does, with rule 4; the urgent easing and the clock kept are both drivers'. The six rules against the code: (1) `_ease` and `ease_for_the_stations` clear what was held, and an urgent line that comes while the setting stands at 1x for a sample is heard (it was not, the setting being at 1x already); (2) `set_compression` clears it; (3) `_give_back` waits while any station of the followed ship has a sample open; (4) a station's word heard by the player while its sample was open; (5) the clause; (6) `driver.eased`, `driver.returned`, `driver.held`, all through `record_driver`, so a replay writes them (tested).

## 3. The floor, the form for lowering it, and the bound

**The form** (ruled yes): clauses after a semicolon at the end of the stand-by's own `until`, so that one string works at every door, is journaled as the act already is, and replays. `freesail/agents/floor.py` reads them (`read_clauses`); a piece that reads as none is refused, never passed over. The clauses are fields of the `StandBy` (`lowered`, `told`, `clock_kept`), each with its plain default, so a stand-by from a checkpoint of before stands on the floor. A door's call re-issued with the same conditions and the same clauses goes on with the same wait (`Harness.same_stand_by`; it compared the conditions alone); with the clause left off it replaces the stand-by, and the floor is back.

**The bound** (ruled: the doubling): five minutes of the ship's time for the first uninvited repeat, then ten, twenty, then a glass and a glass thereafter, set back to five by any change; a thing ended when silent for twice the span then running. The table of kinds and subjects (`floor.THINGS`):

| The log's kind | The same thing is | A change is |
|---|---|---|
| `lookout.firing`, `lookout.firing_close` | the firing in sight, all of it | a ship opening, the firing ceasing (the minute's routine line is not) |
| `action.guns_heard` | the guns heard off the horizon | none |
| `ship.aground` (urgent: its first always wakes) | the ship touching the ground, until she floats (`ship.afloat` ends the thing and wakes each time) | another ground (the line's `bottom`), the tide turned since her last touch, a harder strike than any yet (at no way, under two knots, under four, more) |
| `strain.warning` | a strain on the same part (the line's subject) | its words changed (a strain grown worse) |
| `signal.seen`, `signal.read` | the same hoist, whichever ship flies it | its meaning read after it was seen |
| every other notable kind | the same kind with the same words of the same subject (the line's `id`) | none |

A station may ask a span of its own from one minute to five: the clause asks for more than the floor gives, and a longer span would have lowered the floor without its warning (the reader's finding). Where on her hull she touched (forward, aft, amidships) is **not** a change: in the owner's save it differed touch to touch, and counting it would have woken at each. Every other urgent line wakes each time; only the grounding's is gathered.

**What I chose that the brief did not say, each small to turn:**

- **The floor looks back over the lines that fell while the model was answering, and not over what its own reply wrote.** A notable line that fell after the model was shown its turn and before its reply came ends the stand-by that reply takes, at once, said so ("..., while your call was on its way"); the independent reader found that my first build slept through it, which with doors that answer late is the ordinary case. The lines the reply's own calls write (an order's result in the tick it is given) are not looked at, or every order followed by a stand-by would end it in that tick.
- **A driver's line wakes nobody under the floor** ("Compression eased ..." is the door's, not the ship's).
- **A station that is not standing by is unchanged**: it is sampled on every notable and urgent line by its cadence, as on the trunk; the gathering applies to a stand-by. So a seat that never stands by is still sampled at each touch of a grounding. The things are kept as told while it is awake, so that its next stand-by gathers.
- **A hoist of her own book**, seen and then read a minute later, stays routine at its sighting and wakes by its reading. Only a hoist her people cannot read is notable at its sighting. The gap: a hoist of her own book hauled down inside the reading minute is never said at notable weight. "Too far" and "end on" are not states of the trunk's signals: a hoist beyond the flags' range is not seen at all, so the only reasons the words give are the trunk's two (not of our book; a fog gun).
- **Land close aboard is not made notable for a ship riding at anchor**, to whom the land about her road is no news (it would have added a wake each time a mark was found again in a road).

## 4. Guns fired in sight of a third ship: the trunk, and as built

**On the trunk** nothing said it. A near round wrote `action.fired` on the shooter's log and `action.fired_at` and the hits on the target's; the far `action.guns_heard` was the player's ship's alone, within 12 miles by day and 15 for the flashes by night, and dropped when the player was a party. A third crewed ship got only `lookout.guns_out`, `lookout.drum`, `lookout.towards`, the glass's routine lines, and "has struck her colours" within four miles.

**As built** (`freesail/world/firing.py`; hooks in `combat/action.py` at a near round and `combat/far_action.py` at a far one; the minute's line from `World.tick` and `crews.far_tick`). In sight is the lookout's own: `Lookout.sail_in_sight` gives the sail as his last look had her, in his words and to the level his look made her out, so the firing lines can say no more of a ship than the lookout has. In hearing is `far_action.GUNS_HEARD_NM` and `FLASHES_SEEN_NM`, read from there. `_witnessed` in `combat/action.py`, which judges "in sight" by figures of its own, is not used. No id is written in a line or its data; the pair is remembered by id only in the lookout's own state (`Lookout.firing_state`), which a checkpoint holds.

- **A sleeper** is not woken by `lookout.firing` (the deck's reach). Inside the close-aboard mile (`lookout.SHORE_CLOSE_ABOARD_NM`, the mile of item 4 (d)) the opening is `lookout.firing_close`, whose reach wakes him. `knowledge.WAKES` is not changed for any kind that was there. **`action.guns_heard` and a sleeper, old beside new: unchanged.** Its family is `action`, which wakes a sleeper on the trunk and still does; it is now also one of the things that go on, so a far action's round every three minutes wakes a station that is awake and standing by at its first, then at the bound, where each round was a notable line it slept through before.
- **A far hull with a station held** is told, as ruled; a far hull with no station held is not.
- **When the sails' keys land:** the lines name each ship by `sail_in_sight`'s words today. With keys, the line's data can carry each ship's key beside her words, and the firing's "same thing" can be the pair by key instead of all the firing in sight as one. `firing._perceived` is the one place to change; `lookout.py` gains only two small methods and two changed conditions here, which is where a merge will meet the keys.

## 5. The scenes, and each failing with its mend out

The scenes are `tests/test_floor_of_waking.py` (1 to 6, 8 to 11, 13, and item 5's), `tests/test_floor_count.py` (7), `tests/test_clock_given_back.py` (12) and `tests/test_floor_saves.py` (the saves).

| Scene | How it is built | What it reads |
|---|---|---|
| 1, the frigate that saw no gun | three cutters, the player's firing on a French one 450 m off, a third British cutter four cables off with a scripted captain standing by for six named things; the game's own action | the third ship's log (the opening within ten seconds of the order, notable, no id), her captain's wakes from `agent.resumed`, a line a minute, nothing doubled on the shooter's log |
| 2, the schooner off the Lizard | a point ship nine cables off the land by night, an officer with the deck standing by as the owner's did, the land found again after her landfall | the hail's weight, both stations' wakes |
| 3, the visitor | the frigate's captain put aboard the brig beside her; `say to the captain: ...` | the seated captain's wake, its reason, the word in his sample |
| 4, the captain who turned in | a King's cutter at far detail with her captain's station held; he turns in; twelve hours | his wake "you woke, rested"; and a call's wake |
| 5, the officer sent for | the frigate; the captain below sends for the first lieutenant | the wake at the sending, the wake at his coming |
| 6, the hoist | a British frigate's signal read; a Spanish frigate's seen and not read | the lines' weights and words, the wakes |
| 7, the quiet watch | the frigate up Channel from nine in the evening to three | that nothing notable was logged; the deck woken at eight bells only; the station off watch once, by the bound |
| 8, the long action | scene 1's action: nothing said; `; keep me told at every line`; `; keep me told every 2 minutes` | wakes against lines; the gaps; the count in the next wake's notice |
| 9, the floor lowered | the frigate; a notable line, a word, an urgent line; the next stand-by | the answer's warning; no wake, wake, wake; the floor back |
| 10, the director | a director standing by for a watch; a notable line | no wake; the clause refused |
| 11, the sleeper below | the frigate's captain asleep, the lieutenant with the deck | the sleeper's answer; who is woken by firing beyond the mile, by a signal read, by firing inside the mile; the lieutenant's `call the captain` |
| 12, the clock given back | a station whose replies the test hands in late (every door behind the desk), at each of four doors' names; both drivers where both have the behaviour | the driver's rate and setting, the drivers' lines, the replay's digest |
| 13, aground and kedged off | forty touches two minutes apart, the tide turning at the thirtieth, then a harder strike | the wakes (first, the bound's doubling, the turn, the harder strike), the count carried |

**Limits, said plainly.** In scenes 9, 10, 11 and 13 the line that should or should not wake is written by the test with `world.record`, in the game's own kind, words and data (a sky line; `lookout.firing` with the data `firing.py` writes; `ship.aground` with `chart.Grounding`'s own words and `ground.Grounded`'s keys). The game's own production of the firing lines is scenes 1 and 8 and `test_the_close_aboard_mile_of_the_firing_is_the_lookouts_own`; no test plays a ship onto the ground forty times. In scene 2 the land is made "lost and found again" by clearing the lookout's memory of what he has hailed, since a ship that keeps the land in sight is not hailed it twice.

**Each scene with its mend taken out** (`tools/mends_out_139.py`: a copy of the hash for each, the mend's own lines changed, the scene's tests run there):

Measured on a copy of 3e9d60d6 (three rows on the commit after it, which changed the tool alone), each mend taken out alone.

| The mend taken out | Tests run | Failed | Protected |
|---|---|---|---|
| the floor (scenes 1, 6, 9, 11) | 5 failed, 31 deselected | 5 | yes |
| guns fired in sight written on third ships' logs (scenes 1, 8) | 5 failed, 31 deselected | 5 | yes |
| land inside the close-aboard mile notable (scene 2) | 1 failed, 35 deselected | 1 | yes |
| the visitor's word a word to the captain (scene 3) | 1 failed, 35 deselected | 1 | yes |
| a far hull's sleeper wakes rested (scene 4) | 1 failed, 35 deselected | 1 | yes |
| sent for, and told when he has come (scene 5) | 1 failed, 35 deselected | 1 | yes |
| a hoist seen and not read notable (scene 6) | 1 failed, 35 deselected | 1 | yes |
| a thing that goes on gathered (scenes 8, 13) | 3 failed, 33 deselected | 3 | yes |
| the clauses that ask for more (scene 8) | 2 failed, 34 deselected | 2 | yes |
| the floor lowered for one stand-by (scene 9) | 2 failed, 34 deselected | 2 | yes |
| the director under no floor (scene 10) | 1 failed, 35 deselected | 1 | yes |
| firing beyond the mile is the deck's, and reaches no sleeper (scene 11) | 1 failed, 35 deselected | 1 | yes |
| firing inside the close-aboard mile wakes a sleeper (scene 11) | 1 failed, 35 deselected | 1 | yes |
| the setting given back when the sample closes (scene 12) | 5 failed, 17 deselected | 5 | yes |
| held for the player where the station spoke to the player (scene 12) | 2 failed, 20 deselected | 2 | yes |
| the player's own hand wins (scene 12) | 1 failed, 21 deselected | 1 | yes |
| an urgent line's slowing stays (scene 12) | 1 failed, 21 deselected | 1 | yes |
| an urgent line on any stationed ship eases the clock (scene 12) | 2 failed, 20 deselected | 2 | yes |
| the grounding's repeats gathered though urgent (scene 13) | 1 failed, 35 deselected | 1 | yes |
| the wake names the one condition that came (item 5) | 1 failed, 35 deselected | 1 | yes |
| every event wait has a bound (item 4 f) | 1 failed, 35 deselected | 1 | yes |
| a wait that can never come refused (item 5) | 2 failed, 34 deselected | 2 | yes |

## 6. The count, before and after

`tools/wake_count.py`, the same file run on the trunk (cb701eee) and on this branch. Scripted stations stand by for "eight bells" and do nothing; the third row of (a) stands by for "a sail sighted", which does not come.

| Scene | Station | Hours | Wakes before | a watch | Wakes after | a watch | What woke it before | What woke it after |
|---|---|---|---|---|---|---|---|---|
| a. a quiet night passage | officer of the watch, with the deck | 8 | 2 | 1.0 | 4 | 2.0 | the bell 2 | the bell 2, sun.rise 1, sun.set 1 |
| a. a quiet night passage | watcher, without the deck | 8 | 2 | 1.0 | 4 | 2.0 | the bell 2 | the bell 2, sun.rise 1, sun.set 1 |
| a. a quiet night passage | a passenger, standing by for a sail sighted | 8 | 0 | 0.0 | 4 | 2.0 | none | the bell 2, sun.rise 1, sun.set 1 |
| b. a day at anchor in a busy road | officer of the watch, with the deck | 24 | 8 | 1.3 | 23 | 3.8 | the bell 6, lookout.sighting 2 | lookout.sighting 8, the bell 6, ship.swung 4, lookout.towards 1, reckoning.noon 1, ship.brought_up 1, sun.rise 1, sun.set 1 |
| b. a day at anchor in a busy road | watcher, without the deck | 24 | 6 | 1.0 | 23 | 3.8 | the bell 6 | lookout.sighting 8, the bell 6, ship.swung 4, lookout.towards 1, reckoning.noon 1, ship.brought_up 1, sun.rise 1, sun.set 1 |
| c. a third ship in sight of a long action | her captain | 0.25 | 0 | 0.0 | 3 | 48.0 | none | lookout.firing 2, lookout.firing_close 1 |
| d. a convoy under signals | the commodore's officer of the watch, with the deck | 4 | 8 | 8.0 | 92 | 92.0 | ship.lifting 3, ship.aback 2, ship.missed_stays 1, signal.private_judged 1, the bell 1 | order.accepted 18, sail.set 15, yard.braced 10, sail.reefed 8, evolution.waiting 7, sail.taken_in 6, sail.within_hail 6, crew.all_hands 3, sail.backed 3, ship.lifting 3, signal.made 3, captain.state 2, ship.aback 2, signal.answered 2, ship.fell_off 1, ship.missed_stays 1, signal.private_judged 1, the bell 1 |
| d. a convoy under signals | watcher, without the deck | 4 | 4 | 4.0 | 92 | 92.0 | ship.aback 1, ship.missed_stays 1, signal.private_judged 1, the bell 1 | order.accepted 18, sail.set 15, yard.braced 10, sail.reefed 8, evolution.waiting 7, sail.taken_in 6, sail.within_hail 6, crew.all_hands 3, sail.backed 3, ship.lifting 3, signal.made 3, captain.state 2, ship.aback 2, signal.answered 2, ship.fell_off 1, ship.missed_stays 1, signal.private_judged 1, the bell 1 |

Notable kinds that woke a station more than once in ten minutes in (a) or (b), before: none; after: none.

**For the lead's ruling: the notable kinds that are chatter to a seat that did not give the order.** None woke a station more than once in ten minutes in (a) or (b). In (d), in four hours aboard the commodore's brig while the rules captain worked her: `order.accepted` 18, `sail.set` 15, `yard.braced` 10, `sail.reefed` 8, `evolution.waiting` 7, `sail.taken_in` 6, `sail.within_hail` 6, `crew.all_hands` 3, `sail.backed` 3, `signal.made` 3, `captain.state` 2, `signal.answered` 2. I lowered none. What I would put to the owner: the first six are the ship's routine by another's order, and R5's "they ride the next wake, counted" would take (d) from 92 to about 20; `sail.within_hail` six times in a watch is a convoy's consorts coming and going at the edge of hail, a candidate for the table of things that go on. In (b), `ship.swung` at each turn of the tide (four a day) and `reckoning.noon` are the anchored ship's own clockwork.

**The off-watch station's one more a watch** is the third row of (a): 0 before, and after it the two eight bells and the two sun lines.

### 6a. Asked by the lead on 22 December, 05:42 UTC: who is roused by each kind, and the same watch under a narrower rule

Added after the hash reported (3d5b902a), in a commit of documents only. Nothing here is built, and nothing was run again: the figures are **reckoned from the list of the 92 wakes the count recorded** for scene (d) (each wake's tick, kind and words), by striking out the wakes a rule would not give. A run under a built rule could differ by a few, since a station not woken at one line is standing by when the next comes; in this scene the scripted stations stand by again at once, so the difference should be small.

**Who aboard would truly be roused by each of the seven kinds.** This column is my judgement of the period's practice and of the game's own lines, not a measurement, and is the lead's and the owner's to correct.

| Kind (wakes in the watch) | Its line in this watch | The officer with the deck | An officer below, awake | A passenger |
|---|---|---|---|---|
| `order.accepted` (18) | "By standing order 'trim to the course': trimming sails." | knows it already where the order is the officer's own or the captain's given on deck; here it is the captain's standing order firing, which the officer hears given | no | no |
| `sail.set` (15) | "Set the jib." | sees it done, is not roused by it: it is the end of what was ordered | no | no |
| `yard.braced` (10) | "Braced eight yards to the wind; 57° from square." | the same | no | no |
| `sail.reefed` (8) | "Reefed the fore topsail; now set, 1 reef." | the same | feels her ease; not roused | no |
| `evolution.waiting` (7) | "Bracing the yards: not hands enough for all at once; the watch takes them in turn." | yes, once: it is news of the watch's strength, and the officer may call the idlers | no | no |
| `sail.taken_in` (6) | "Took in the mainsail; hanging in the gear." | sees it done | no | no |
| `sail.within_hail` (6) | "A merchant brig, deep laden is within hail, standing to the south-eastward ..." | yes at the first; a consort of her own convoy coming and going at the edge of hail, not each time | no | would look up at the first |

Beside them, the kinds I take to rouse whoever they reach, and would leave as they are: `crew.all_hands` (3; everyone aboard, below or not), `ship.lifting`, `ship.aback`, `ship.missed_stays`, `ship.fell_off` (7 together; the deck at once, and anyone below feels her taken aback), `sail.backed` (3; here "Fore course taken aback", which belongs with those and not with the handling), `signal.made` and `signal.answered` (5; the deck and a signal officer), `captain.state` (2; the captain's purpose changed).

**The same watch under narrower rules** (the commodore's brig, four hours, 92 wakes as built; the two stations' lists are the same but for the reason's words, so each figure is both stations'):

| The rule, for her own ship's handling by another's order | Wakes in the watch | What is struck out |
|---|---|---|
| As built: every notable line | 92 | nothing |
| R1. Only all hands wakes; no line of handling does | 25 | all 67 of `order.accepted`, `sail.set`, `yard.braced`, `sail.reefed`, `sail.taken_in`, `sail.backed`, `evolution.waiting` |
| R2. The line that begins an evolution wakes (`order.accepted`: the station is thereby told what to expect); the handling that follows it does not | 43 | the 49 lines of handling; the 18 order lines stay |
| R3. A spell of handling is one thing that goes on: its first line wakes, and no other until the ship has been quiet five minutes | 36 | 56; eleven spells in the watch |
| R3 with ten minutes of quiet | 33 | 59; eight spells |
| R1 with `sail.within_hail` also gathered as a thing that goes on (the first, then by the bound) | about 20 | of the six hails, forty minutes or more apart but for two, perhaps one or two; I have not reckoned the bound exactly |

The 25 that remain under R1: the bell 1, all hands 3, the four kinds of her being taken aback or lifting 7, signals 6 (made 3, answered 2, a private signal judged 1), within hail 6, the captain's purpose 2. The three `sail.backed` lines are struck out with the handling in every row above only because of their kind; they say a sail taken aback, and left in they make R1 28, R2 46, and R3 at most three more.

**What I would put, as the builder, for the ruling and not as one:** the lead's wording ("woken by her own ship's handling only where it is all hands, or a change of course or of sail that the station was not told to expect") is nearest R2 if "told" means the order's own line reaching the station, and nearest R3 if it means the first the station sees of it. R3 needs no new idea in the code: it is one more row in the floor's table of things that go on (`floor.THINGS`), the handling's kinds given one subject, and it keeps the floor's promise that the first line of anything wakes. R2 depends on every evolution having an order line that reaches the station, which is not so for a hand that reefs by the officer's own word out of the station's hearing. Under either, a station **with** the deck that gave the order itself is still woken at each line as built, since its own order's result comes in the tick it is given and the later lines are another's hands; whether the deck should be woken by the carrying out of its own orders is the same question from the other side, and is the study's R5, which the brief put outside this step.

## 7. Pinned days

Run here with `--slow` on 3e9d60d6 (before the trunk was merged in; twelve minutes): the day under systems alone, the merchant passage, the naval cruise and the passage for gate 5b at seed 7, the passage in thick weather, the schooner on an intent alone (its constants and its replay) and with her octant, truths 77 (both), 78 and 81, the four captain's trials that sail a day, and the old letter save. **Sixteen held; one pin moved.**

| Pin | Old | New | The line that moved it |
|---|---|---|---|
| `test_letters.py::test_a_save_from_before_step_2_with_a_letter_in_hand_loads_and_replays_to_its_old_digests`, the journal replayed alone, at the save's tick | 8325f8d7bfd115a8599d9beed207c7cf0a4961aa4137312de0cb8dacedcfdb25 | 0a9662bf57790c65c2b3fb4285083490f703c26a6c9c78884ad51968810ecfa1 | tick 360, `captain.below`, "The captain went below to his cabin; the deck is the officer of the watch's.": routine on the trunk, notable here (item 4 (e)) |
| the same, run on 600 seconds | ba062f9d0951f132bf6539a473953ddf90794153ae718e7755e4ae81a5a615fc | 88ca998743644650e61ec8ec57e3474684b07357b591688b1bbb274d5941bde1 | the same line |

Found by replaying the save's journal on the trunk (cb701eee) and here and laying the two logs side by side: thirty lines each, the same ticks, kinds and words, one weight different. The load **from the checkpoint** keeps both old digests, since a checkpoint keeps each line at the weight it was written with; those two assertions are untouched. The test now holds more than it did: beside the two new digests, that the replay's log is the checkpoint's line for line in tick, kind and words, and that the weights differ at `captain.below` alone, routine to notable. Old and new stand in a comment over the constants. **This pin is for someone other than me to pass.**

The same will be true of any kept save whose journal is replayed across a line this package raised (the captain gone below or come on deck, an unread hoist, land close aboard under way) and whose digest is pinned. I looked for others among the tests that load kept saves; what that run showed is in section 11. Any the whole run finds beyond it will be of this one cause, and is shown by the same side-by-side.

## 8. Where this work meets others'

- **The bridge, and carried fault 169** (package 148's builder is in `freesail/agents/mcp_server.py`). I changed one statement there, in `_act`'s branch for a stand-by taken in the station's turn: after the bridge composes `did = f"Standing by until {until}; you will be sampled then."`, `did` becomes the game's own answer where the desk gives one (`interim["answer"]`), which begins with those same words. Nothing of the lock, the held call, the cut, the withdrawal or any way out is touched. Without it the owner's main door would never show what ends a stand-by, nor the warning for a lowered floor, for the commonest stand-by. To take it out: delete the four added lines; the two bridge tests that lower the floor then fail on the warning's words. Where the two works meet otherwise: under the floor a station at the bridge is woken oftener, so a held call returns oftener and a withdrawal waits behind an open wait for less time; I changed nothing that decides it. Four of the bridge's tests in `tests/test_mcp_server.py` are changed (section 9), which the other builder's merge will meet.
- **The sails' keys**: section 4.
- **Carried fault 148** (saves) did not stand in the way.

**Raised by the first report; proposed, nothing built:**

- **A client at the MCP bridge that ends its reply in the chat**, calling neither `say` nor `stand_by`, holds the whole game at 1x under the pace rule until it calls again. **I cannot say how long the owner's saves show this: the saves are not given to a builder.** The lead can read it from them in one pass: the pace rule writes one driver's line, kept in a save's inputs, each time a sample has been open 120 real seconds ("The clock has been held at 1x for the captain for 120 real seconds; ..."), so the count of `driver.pace` lines by station and door is the count of such holds, though not their length. The smallest honest cure I can see: when that line is written for a station at the bridge, the pace rule stops holding the clock for that one sample (the sample stays open and folds as now), and the line says so; the bound is then two real minutes a turn. It belongs with the proposal's question 5 (the clock while a station thinks), which is the owner's.
- **A station that answers within the tick** never held the clock under the default rule and moved the setting under the option. As built it holds nothing and eases nothing at its samples, since there is no open sample to bring the setting back from; its word to the player still eases the clock. If the owner wants the scripted watcher's glass to slow the game as it did, that is one condition in `_ease_for_station`.

## 9. The existing tests that changed, old beside new

Each keeps what it protected; each change carries its old and new in a comment where it stands. The reader's verdict on them is in section 11.

| Test | Old | New | Why |
|---|---|---|---|
| `test_agents.py::test_stand_by_takes_an_event_or_an_interval_and_refuses_the_rest_in_words` | the answer equal to "Standing by until a glass; you will be sampled then." | begins with those words; the floor's line after | item 5 |
| `test_agents.py::test_stand_by_takes_a_severity_and_minutes_in_the_dialects_words` | the same, for "an urgent event" | begins with | item 5 |
| `test_agents.py::test_a_bell_that_falls_while_the_call_is_on_its_way_is_delivered_not_skipped` | the same, for "one bell" out of turn | begins with | item 5 |
| `test_agents.py::test_an_urgent_line_wakes_any_stand_by_and_the_notable_ones_come_bundled_and_listed` | stand-by "eight bells" left through a notable line | the same with `; not to be called for less` | the owner's rule changed what an unlowered stand-by does; the test's subject (urgent wakes, notable counted and found in the waking sample) is kept under the lowered floor |
| `test_agents.py::test_the_models_own_word_ends_a_stand_by_and_replays` | stand-by "a glass" through "all hands" | the same, lowered | so that the model's own word, not the floor, ends it |
| `test_agents.py::test_the_documentation_item_explains_folding_and_standing_by` | the tool's words hold "counted and listed" | hold the floor's sentence and "the lines between counted in the next wake" | the old sentence is no longer true |
| `test_mcp_server.py` (three tests) | "...; you will be sampled then. Taken while the game had the floor." as one string | the two sentences each present, the floor's line between | item 5 |
| `test_mcp_server.py::test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it` | stand-by "a glass" through "all hands", listed on the next call | the same, lowered; the first result's opening and its "Still waiting" each asserted | as the agents' test |
| `test_harness_instruments.py` (three tests) | a tripwire or a glass alone | each lowered | the wearing's own notable lines would wake first; the tripwire is the subject |
| `test_knowledge.py::test_a_tripwire_judged_below_wakes_as_the_officers_call` | `woke2[-1]` | `woke2[0]` | the floor wakes her again afterwards; the tripwire's wake is the first |
| `test_wardroom_doors.py::test_a_stand_by_on_several_conditions_wakes_on_any_and_names_which` | three conditions | the same, lowered | the plain sail setting would wake first |
| `test_local_runner.py::test_the_door_note_says_when_a_turn_ends_in_one_rule` | the runner's words, whole | begin with them; the game's answer after | item 12 of section 1 |
| `test_knowledge.py` (four tests: the passage with a captain below; call the captain; the master's day's work; a say heard on every hull) | stand-bys for a glass or a tripwire, alone | each lowered | a notable line would wake the station before what the test is about (in one, before the captain is tired enough to turn in) |
| `test_director.py::test_a_word_said_between_people_and_heard_is_a_word_on_deck_for_the_stand_bys` | "a word on deck" alone | lowered | the captain's going below is now a notable line |
| `test_agent_api.py::test_a_whole_session_through_the_routes` | "a glass" left through "all hands" | lowered | as the agents' test |
| `test_officer.py::test_a_stand_by_with_the_deck_is_broken_by_danger_refused_what_cannot_end_and_bound`, with the deck | "a landfall" and "a sighting" alone | each lowered | the fog (a danger to the deck) and the bound at eight bells are the subject; the plain sail's setting and the sunset would wake first |
| the same test, its last lines, **without the deck: what it held is overturned by the brief and the ruling, for the lead to pass** | "six bells" taken with no bound; the fog did not wake it in two hours | "six bells" refused in the words of section 1c item 15; a lowered wait for a landfall bound at eight bells and not woken by the fog in an hour; on the floor the fog wakes it, as "A notable event: Fog came down", never as a danger | item 1 (every notable line) and item 4 (f) with the ruling that the bound and the refusal are every station's |
| `test_officer.py::test_the_decks_events_wake_a_stand_by_and_fire_a_standing_order` | "a handover" alone | lowered | the sail being set would wake first |
| `test_sail_by_name.py::test_a_sail_named_reaches_the_next_sample_of_a_station_standing_by` | a run of 1800 s after the hail | 1860 s | the hail's own notable line wakes the captain within the second, before the lookout's next look has her name; the glass stood by after it ends one second past the old window. The row with her name is still the first strangers' row after the hail |
| `test_known_truths.py`, truths 7b-117 (three stand-bys) and 7b-118 (the first) | "a glass" alone | lowered | the boat's own notable lines woke the captain in the boat, before the landing the tests read |
| `test_primer.py::test_every_event_of_the_registry_is_in_the_events_table` | (unchanged) | (unchanged; chapter 11's table gains the row `at the firing in sight`) | the test keeps the book and the registry one, and the registry gained the event |
| `test_server.py::test_ease_on_station_eases_the_clock_on_a_sample_and_says_so` | the scripted watcher's glass eased the clock and it stayed | a station through a door eases it with the new line; the scripted watcher eases nothing; the off case, the line's actor, weight, data, the inputs and the replay as before | the clock's rules |

## 10. The truths

| Truth | What | Where |
|---|---|---|
| 7-1040 | a ship firing in sight is told on every third ship's log by her own lookout's words, and wakes a station that named no fight | `test_floor_of_waking.py`, scene 1 |
| 7-1041 | land inside the close-aboard mile is notable and wakes | scene 2 |
| 7-1042 | a visitor's word to a seated captain is a word to him, with who said it | scene 3 |
| 7-1043 | a far hull's sleeper wakes rested, and a call wakes him | scene 4 |
| 7-1044 | a station's person sent for wakes it, and again when he has come | scene 5 |
| 7-1045 | a signal read wakes; a signal seen and not read wakes and says why | scene 6 |
| 7-1046 | a quiet watch wakes the deck no oftener than before | `test_floor_count.py`, scene 7 |
| 7-1047 | a thing that goes on wakes at its first line, at a change and at the doubling bound; oftener where asked | scene 8 |
| 7-1048 | the floor is lowered with the warning, for one stand-by, and never below urgent, a word, a call | scene 9 |
| 7-1049 | the director is under no floor | scene 10 |
| 7-1050 | a sleeper below is not woken by the floor; firing inside the mile wakes him | scene 11 |
| 7-1051 | with the option, the setting is brought to 1x for a sample and given back when the last closes, by the six rules | `test_clock_given_back.py`, scene 12 |
| 7-1052 | an urgent line on any stationed ship eases the clock, and tells the player nothing of her | the same |
| 7-1053 | a grounding's repeated touches wake at the first, at a change and at the bound | scene 13 |
| 7-1054 | the stand-by's answer says what will end it; the wake names the one condition that came | `test_floor_of_waking.py` |
| 7-1055 | a wait that can never come is refused with the cure; every event wait has a bound | the same |
| 7-1056 | a station that asks the clock kept has it kept | `test_clock_given_back.py` |
| 7-1057 | a game on the floor saved, loaded, saved and loaded is the same game, and replays by its inputs | `test_floor_saves.py` |
| 7-1058 | no door sets the compression | `test_clock_given_back.py` |

## 11. The gate

**Mine, by the owner's rules of 18 December.**

- **Lint and format:** `python3 -m ruff check .` and `python3 -m ruff format --check .` clean.
- **The tests added:** `tests/test_floor_of_waking.py` (36), `tests/test_clock_given_back.py` (13 functions, 22 with the doors' and drivers' cases), `tests/test_floor_saves.py` (3), `tests/test_floor_count.py` (1). All pass on 3.11, the slow ones with `--slow`. The slow ones by the project's five-second line are named in `tests/conftest.py`'s lists, with the seconds measured: two fixtures (the long action of scenes 1 and 8, and the same action saved) and nine tests (scenes 4, 6's reading, 7 and 13, the bound's wait, the hull with no station at either driver, the boat's report, the save loaded twice).
- **The tests changed:** section 9: twenty-three tests in nine files before the first push, and five more in three files after it (found by the push check and by a wider run here), all passing. The four added files and the nine changed ones (with `test_letters.py`'s pin run by itself) were run whole with `--slow` on the merged tree: 457 passed, and one expected failure that is the trunk's own, not this package's.
- **The slow tests of the code changed, and what was left out.** Run here with `--slow`: the whole of `test_agents.py`, `test_wardroom.py`, `test_wardroom_doors.py`, `test_captain.py`, `test_server.py`, `test_stand_by_words_and_action_flow.py`, `test_knowledge.py`, `test_director.py`, `test_harness_instruments.py`, `test_signals.py`, `test_lookout.py`, `test_local_runner.py`, `test_api_door.py`, `test_mcp_server.py`, `test_agent_api.py`, `test_replies_placed.py`, `test_far_action.py`, `test_checkpoint.py`, `test_between_hulls.py`, `test_crews.py`, `test_captain_rules.py`, `test_orders_places.py`, `test_places.py`; seven failures, each read and settled (six are in section 9; the seventh was a test of mine). That run was before the last two commits' test changes, which were then run one by one. **Left out: every other file**, `test_known_truths.py` among them but for its pinned days (section 7). On this container the fast tier alone is hours (one of its tests takes four minutes fifty on the trunk and here alike), so the whole of it is the push check's and the lead's whole run's. After the first push, thirty-five more files that touch a station or a raised line were run here on the fast tier (1992 passed, four failed, all four in section 9).
- **The push check** runs the fast tier whole in three shards, with the lint. The first hash pushed (83228a5a) was red on it: eight tests failed of some eleven thousand (shard 0: truth 7b-117 and the officer's deck events; shard 1: the sail named and truth 7b-118; shard 2: the officer's danger test, the registry's table in the primer, and the in-world test on the primer's chapters 16 and 19, where my new text named the build, which the primer may not; those words are out). Each is mended in section 9. The check of the hash reported is said in the message that reports it, since a report cannot hold the check of its own commit.
- **No whole tier** was run.

**Saves and replay.**

- A game saved on the trunk (cb701eee; the merchant passage with the scripted watcher and an officer of the watch standing by, an hour and a half; made by a script in a worktree of the trunk) loaded on this branch: from its checkpoint, "The checkpoint was written by another build (m7, rules f079289610dafb2a) and is read by this one (m7, rules f53b8bf8d8ca7489): the game goes on from where it was saved, under this build's rules.", digest 27d7425171f9e4b0 as saved, and it ran on a glass; without its checkpoint, "It was written by another build, and is replayed from its orders under this one's rules, its stations as they played, each order and word at its moment (...)", by the acts, to 141 lines and the same digest 27d7425171f9e4b0. (The rules' stamp of this branch moved with each commit after that run; the words are the loader's, not pinned to a figure.) One thing a save of the trunk can hold that this build answers differently: a recorded stand-by for "a report" by a held officer is now refused, so a replay by the acts leaves that station where the refusal leaves it; the loader's marks say where a replay parts.
- A game played on this branch, saved, loaded, saved again and loaded again is the same game, and replays by its inputs to the same log: `tests/test_floor_saves.py` (truth 7-1057), with a stand-by carrying each kind of clause, and an action in sight saved in its midst.
- The tests that load or replay a kept save or pin a digest, run on the merged tree with `--slow` (those named save, replay, digest or kept in `test_bilander.py`, `test_bill_by_fit.py`, `test_held_work.py`, `test_hulls.py`, `test_lee_ports.py`, `test_mends_75.py`, `test_ports.py`, `test_replay.py`, `test_weather.py`, `test_checkpoint.py`, `test_replies_placed.py`, and the trunk's new `test_chart_two_readers.py`): 76 passed, none moved. The one that moved is the letter save of section 7.

**The independent reader** (the tier the launch named; given the brief, the lead's rulings and the diff, and no conclusion of mine). Its findings, and what was done with each:

| The reader found | Taken |
|---|---|
| 1. A notable line that fell while the model was answering was slept through (reproduced) | mended: the floor looks back over the lines before the reply came; tested |
| 2. A second grounding soon after floating woke nobody; "she floats" was no change | mended: `ship.afloat` ends the thing and wakes each time; tested. "Elsewhere" is still judged by the ground's name (another shoal of the same sand is no change), and the hardest strike is remembered while the thing lasts: said here, not changed |
| 3. With the option, the clock was given back though the station spoke to the player, when another sample opened in the same look | mended; tested |
| 4. A lowered stand-by moved the thing's state, so the next stand-by waited out a span it never had | mended (a lowered stand-by gathers and moves nothing); tested |
| 5. `keep me told every 4 hours` lowered the floor without the warning | mended: the span is from one minute to five; tested |
| 6. A touch while the turn was open woke at each reply; a sleeper was woken at each touch | mended (a repeat told with the turn is not looked back for; a sleeper is not woken by a gathered repeat). **A station that names "an urgent event" is woken at every touch**, since what a station names always wakes it: left so, for the lead's ruling |
| 7. Item 4 (e) was not done for the captain gone below | mended: `captain.below` and `captain.on_deck` are notable; tested. The captain hurt is `person.hurt`, urgent already, with the reach it had |
| 8. Two sails hailed in the same words were one thing; a strain grown worse did not wake | mended; tested |
| 9. A slow ship would be said to cease and open at each broadside (180 s against a short-handed 208 s) | mended: five minutes |
| 10. A replayed station's asking the clock kept outlived the replay | mended |
| 11. Smaller clock faults: the followed ship's log not kept as looked at; the console's replay not clearing its look | both mended. **Not mended:** another ship touching the ground repeatedly eases the clock again each time the player raises it (the urgent easing has no gathering); and if the player follows another ship while a setting is held for a sample, it is given back by the new ship's samples. Both said here for the lead |
| 12. The lowered answer left out the bound and the clock | mended |
| 13. Sent for in the same tick as an urgent line or a word was lost | mended: looked for once a tick whatever else comes |
| 14. The report, the tables and a trunk save's load were missing | they were not yet written when it read; here |
| 15. Gendered pronouns for the player in new text | removed from every line this package wrote |
| 16. The door label "codex" in a test | it is the existing door's own name in the code (`freesail/agents/codex.py`); kept |
| 17. "Close aboard" is judged at the opening only: an action that opens at two miles and drifts inside one does not wake a sleeper | not changed; said here for the lead |

On the tests the reader said: no wall clock, sleep, unbounded loop, model or network; the slow marks in the lists; several scenes use a line written by the test (section 5 says which); scene 1 uses cutters, not a sixty-four and a razee; scene 7 holds the trunk's count as a statement, not a run of the trunk (the count's table is the run); "every door" in scene 12 is one late model under four doors' names, since no door's code decides the clock; expected values are in places taken from the code's constants (the spans are also pinned in words in the answer's test). On the changed tests: no protection dropped; where an exact answer became "begins with", the whole answer is pinned in `test_floor_of_waking.py` instead (the plain one) and the lowered one by its parts. After the reader's findings were mended the scenes were run again; the reader has not read the mends.

**Not done, said plainly.** The pinned days were run once, before the trunk was merged in, and not again after (the merge brought one code file, `freesail/world/chart.py`'s two locks). The primer's and the guide's new text has been read by nobody but me. Truth 7-1059 is unused.

## 12. What was measured on which tree

| What | Tree | How |
|---|---|---|
| The count "before" | the trunk, cb701eee, in a worktree | `tools/wake_count.py` (this branch's file copied in; it uses nothing the trunk lacks) |
| The count "after" | this branch at 3e9d60d6 (the two later commits change a tool and this report) | the same |
| The scenes, the saves, the changed tests | this branch | pytest, 3.11.18 |
| Each mend taken out | a copy of 3e9d60d6 made by `git worktree`, three rows on 8226f19 | `tools/mends_out_139.py` |
| The trunk's save | saved on cb701eee, loaded on this branch at 3e9d60d6 | two scripts, not kept in the repository |
| One test's time on both trees (four minutes fifty each), to rule out a slowing by this package | cb701eee and this branch | pytest |
| The pinned days | this branch at 3e9d60d6, before the merge | section 7 |
| The letter save's two logs side by side | cb701eee and this branch at 8226f19 | a script, not kept |
| The kept saves' tests; the added and changed test files, whole | this branch with the trunk merged in | pytest, `--slow` |

Nothing was measured on the owner's saves, which a builder is not given, nor with any model.
