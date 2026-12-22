# Report: package 139, first step: the floor of waking, and the clock given back

Branch `claude/pkg-139` (the brief's `claude/pkg-139-floor` was corrected by the lead on 21 December), cut from the trunk `claude/dreamy-darwin-d77nty` at **cb701eee**. The trunk was merged in twice, each a merge and never a rebase, each without a conflict: at **30507ba** before the first push (records, the gate's page, the chart's two locks with their test), and at **5201303** before the second (package 148's Part A among it, which changed `freesail/ui/server.py`, `freesail/agents/api.py` and `tests/test_knowledge.py` beside this package's lines there; the files it touched and this package's own were run again on the merged tree: 368 passed on the fast tier). The brief is `docs/dev/briefs/Brief-Package139-Floor.md`, with the lead's one list of 21 December 2026, 23:05 UTC, which this report takes as part of it and holds whole in appendix A, since the tree does not hold it elsewhere. **Section 13 is the round after the lead's reader (22 December), and section 14 the run of sail-handling gathered by the owner's word of the same day; where they differ from sections 1 to 12, they are the later word.** Every run reported here is Python **3.11.18** (an environment of its own, `python3.11 -m venv`, since the container's `python3` is 3.13).

**No model was seated or asked anything, and no test or probe reached the network.** Every held station in a test is the scripted fake's, or a harness whose replies the test hands in.

Truths **7-1040 to 7-1059** are this package's (section 10); 7-1059 was unused until 22 December and is the run of sail-handling (section 14).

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
| `sail.backed` (added 22 December, section 13) | a sail taken aback, one thing for each sail | none |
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

**Each scene with its mend taken out** (by a tool, `tools/mends_out_139.py`, that made a copy of the hash for each in a worktree of its own, changed the mend's own lines there and ran the scene's tests there; the tool was taken out of the tree on 22 December at the lead's word, since it rewrites source and will rot, and its table stands here):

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
| R3. A spell of handling is one thing that goes on: its first line wakes, and no other until the ship has been quiet five minutes | 36 | 56; eleven spells in the watch (the lead's reader: 37 in twelve if exactly five minutes' quiet ends a spell) |
| R3 with ten minutes of quiet | 33 | 59; eight spells |
| R1 with `sail.within_hail` also gathered as a thing that goes on (the first, then by the bound) | about 20 as I first wrote; **the lead's reader reckons 23 or 24, and is likelier right**, the six hails being mostly far apart | one or two |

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
| 7-1059 | a run of sail-handling is one wake: an order always wakes and opens a spell, the handling is gathered while it lasts, a sail taken aback and all hands never (added 22 December, section 14) | `test_floor_of_waking.py`, the `test_handling_point_*` tests; `test_floor_count.py` |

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

**The independent reader** (the tier the launch named; given the brief, the lead's rulings and the diff as it stood at **e099bf75**, and no conclusion of mine; its findings were mended in 5cce51a1). Its findings, and what was done with each:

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

On the tests the reader said: no wall clock, sleep, unbounded loop, model or network; the slow marks in the lists; several scenes use a line written by the test (section 5 says which); scene 1 uses cutters, not a sixty-four and a razee; scene 7 holds the trunk's count as a statement, not a run of the trunk (the count's table is the run); "every door" in scene 12 is one late model under four doors' names, since no door's code decides the clock; expected values are in places taken from the code's constants (the spans are also pinned in words in the answer's test). On the changed tests: no protection dropped; where an exact answer became "begins with", the plain answer was pinned in `test_floor_of_waking.py` by its parts and a length (not whole, as this sentence first said; the lead's reader caught it), and since 22 December is pinned there whole; the lowered one is pinned by its parts. After the reader's findings were mended the scenes were run again; the reader has not read the mends.

**Not done, said plainly.** The pinned days were run once, before the trunk was merged in, and not again after (the merge brought one code file, `freesail/world/chart.py`'s two locks). The primer's and the guide's new text has been read by nobody but me. (Truth 7-1059, unused when this was written, is section 14's.)

## 12. What was measured on which tree

| What | Tree | How |
|---|---|---|
| The count "before" | the trunk, cb701eee, in a worktree | `tools/wake_count.py` (this branch's file copied in; it uses nothing the trunk lacks) |
| The count "after" | this branch at 3e9d60d6 (the two later commits change a tool and this report) | the same |
| The scenes, the saves, the changed tests | this branch | pytest, 3.11.18 |
| Each mend taken out | a copy of 3e9d60d6 made by `git worktree`, three rows on 8226f19 | a tool since taken out of the tree (section 5) |
| The trunk's save | saved on cb701eee, loaded on this branch at 3e9d60d6 | two scripts, not kept in the repository |
| One test's time on both trees (four minutes fifty each), to rule out a slowing by this package | cb701eee and this branch | pytest |
| The pinned days | this branch at 3e9d60d6, before the merge | section 7 |
| The letter save's two logs side by side | cb701eee and this branch at 8226f19 | a script, not kept |
| The kept saves' tests; the added and changed test files, whole | this branch with the trunk merged in | pytest, `--slow` |

Nothing was measured on the owner's saves, which a builder is not given, nor with any model.

## 13. After the lead's reader (22 December 2026)

The lead's reader read the stage of 3d5b902a on the trunk and this report at 25356be4, and passed it with findings: three musts, shoulds and mays (`reader/VERDICT.md` at ea909672 on `claude/reader-139-floor`). The lead's rulings on it came at 08:17 UTC and are quoted in appendix A. Each must is a commit of its own on the branch. Nothing of the count was built in this round but the one thing the lead ruled to stand; the owner's word came after it, and is section 14.

### 13a. Declared first: what is served differently from 3d5b902a

1. **A sleeper is woken again by every all hands, gun, drum and challenge**, in the same words or not (M1). At 3d5b902a a second and third in the same words within the floor's span were gathered: woken once in three where the trunk woke three times. Of a sleeper's own kinds only what the floor's table names is gathered now, which is the ship touching the ground again, and the far sound of guns (`action.guns_heard`: ten rounds woke a sleeper ten times on the trunk and three here; it is in the table by the ruling of 21 December and is left there, said plainly for the lead).
2. **A call, a sending and a sleeper's kinds are looked back for while the reply is on its way** (M2, S1). New reasons a stand-by ends at once: "sent for: <the call> (<stamp>, while your call was on its way)"; "you are sent for: ... (while your call was on its way)"; and for one turning in, "woken: All hands! ... (<stamp>, while your call was on its way)". Plain, lowered or turned in alike. The trunk lost all three.
3. **Firing inside the close-aboard mile is its sound to anyone not on deck or aloft** (S3): the sleeper's wake reads "woken: Guns, close aboard." and the line in the sample is "Guns, close aboard."; on deck it is the lookout's whole sentence as before. (`knowledge.as_heard`, where the sail-handling overhead is already made a sound for the cabin.)
4. **The lowered answer gains a sentence** (M3): "... a word said to you, a call. The notable lines you are left through come counted and listed with the sample that wakes you. Your next stand-by stands on the floor again unless you say it again." The brief's paragraph and the `stand_by` tool's words gain, after "'not to be called for less' to be left through notable lines for that one stand-by", "(the notable lines logged while you stood by then come with the sample that wakes you, counted and listed)".
5. **Two new refusals** (the reader's mays, asked by the lead): "'not to be called for less' and 'keep me told at every line' ask opposite things: the first leaves you through notable lines, the second wakes you oftener at them. Say one or the other. Nothing was changed: you are not standing by." (and the same for "keep me told every ..."); and "'a notable event' and 'not to be called for less' cannot both be asked: what you name always wakes you, so the floor would not be lowered. Name the things themselves and lower the floor, or stand by for 'a notable event' without the clause. Nothing was changed: you are not standing by." Both were taken without a word before, the first with its second clause doing nothing, the second with an answer that was untrue.
6. **A sail taken aback** (`sail.backed`) has a row of its own in the floor's table: one thing for each sail, woken for at its first line; said again of the same sail within the span it is gathered and told at the bound, as "a thing that goes on, a sail taken aback: ...". What a station is served is as at 3d5b902a but for those words (it read "the line 'Fore course taken aback.'"); the row is there so that no rule gathering the handling can take it in.

A player is served nothing new by this round, and a director nothing but item 3's line where its truth carries the ship's log (it has everything, so the lookout's sentence).

### 13b. The three musts, the shoulds and the mays

| The reader's | What was done | The test that holds it (each fails with the mend out, tried) |
|---|---|---|
| M1, a sleeper sleeps through repeats | `_stand_by_ended`: in the sleeper's branch only kinds in `floor.THINGS` are gathered | `test_scene_11_all_hands_called_again_in_the_same_words_wakes_the_sleeper_each_time` (the master asleep, `call all hands` three times with `pipe down` between, by the game's own orders; then a gun and the drum twice each by hand) |
| M2, a call slept through under a lowered floor; S1, sent for while answering | `_in_flight`: after the urgent line, a call (`_called_in`), a sending or coming (read without moving the tick's own state), and for one turning in the sleeper's kinds | `test_a_call_that_comes_while_the_reply_is_on_its_way_wakes_whatever_was_lowered` (plain, lowered, turned in); `test_a_sleepers_own_kinds_are_looked_back_for_while_the_reply_is_on_its_way`; `test_an_officer_sent_for_while_the_reply_is_on_its_way_is_woken_at_the_sending` |
| M3, a catch dropped | the words restored where they are still true, and asserted in `test_agents.py::test_the_documentation_item_explains_folding_and_standing_by` for the tool's words and the brief's | that test; the behaviour is the same file's test of the lines bundled and listed |
| S2, four rules with no test | scene 12's urgent test answers the second sample and holds that none is open and the clock still at 1x; the several-sampled test runs in both orders; `test_guns_beyond_sight_and_hearing_are_not_told_on_a_third_ships_log`; `test_a_change_sets_the_bound_back_to_five_minutes` | the third was tried against the reader's own planted fault (guns told to sixty miles) and catches it |
| S3, a sleeper told what the deck sees | 13a item 3 | scene 11's close-aboard test, both the sleeper's and the lieutenant's words |
| S4, the mends-out tool | removed; `tools/wake_count.py` stays | |
| contradictory clauses; "a notable event" lowered | refused, 13a item 5 | `test_scene_9_clauses_that_would_make_the_answer_untrue_are_refused` |
| `sail.backed` (the lead's ruling) | 13a item 6 | `test_a_sail_taken_aback_is_a_thing_of_its_own_and_wakes_at_its_first_line` |
| the false comment in `test_officer.py` | replaced | |
| `test_letters.py`'s name says "replays to its old digests" | **the name is kept**, since `tests/timings.csv` (the shards' own table) and the census name the test by it; its docstring now says what the name means today (the lead, 08:56: "keeps its name; the docstring is enough") | |
| the plain answer "pinned whole" | it was not; it is now (section 11) | `test_the_stand_bys_answer_names_the_floor_and_what_will_not_wake_it` |
| the hash my reader read; the lead's list | e099bf75 (section 11); appendix A | |

**Said, not changed** (the reader's other mays):

- `captain.on_deck` was raised to notable with `captain.below`. The brief's item 4 (e) says "gone below"; the coming on deck is the other half of the same fact for whoever holds the deck, and I raised both. It is one name in `NOTABLE_ORDER_KINDS` to take back.
- For a station awake, two separate events in the same words within five to thirty minutes are one thing (in the convoy a fresh firing of a standing order was told as "a thing that goes on, the line 'By standing order ...'"). That is the table's last row (every other notable kind, by its kind and words), and is part of what the owner is asked about the count; not touched.
- "Strikes elsewhere" in the primer means ground of another name, as section 11 says of the reader's second finding; the primer does not say so.
- A game saved while the clock is held for a sample keeps the line "it goes back to 60x" and not the hold; the clock starts at the load's own setting.

### 13c. The count: nothing built, and what the owner's answer will need

The lead has put the count to the owner with the reader's least rule as the lead's pick, and ruled that nothing of it is built until the owner's word, the doubles in an action among it. For that answer:

- **The ship's own action was not in my count**, and should have been. The lead's reader measured it: first-action, an hour and a half, 70 wakes for the officer where the trunk gave 17 (about 187 a watch by rate), chiefly the captain's steering in action (13) and the minute's shot given and taken (22).
- **The doubles in an action, and what the minute's line holds that the urgent line did not.** Read from the code (`freesail/combat/hits.py`, `freesail/combat/action.py::_damage_minute`), not measured by me. At the moment of a hit the ship's own urgent line is written for the thing itself: the helm shot away (`helm.shot_away`), a spar or a line gone (the rigging's own line). At the minute, the mark's line for the whole minute is written (`action.hit`): "Shot from <who>: <each hit of the minute, counted>; <n> killed and <m> wounded (<the named> among them)." It is urgent where a man was killed or a spar or the helm went, notable otherwise; and in the same tick each named man hurt has an urgent line of his own (`person.hurt`, "<name> is killed."). So a spar shot away wakes at the moment and again within the minute. What the minute's line alone holds: **who fired**; **the hits that had no line of their own** (shot in the hull, through a sail, across the deck, a gun dismounted, a boat stove); and **the men killed and wounded as numbers, the unnamed among them**, who have no other line. What it repeats: the spar, the line or the helm already told, and the named men told again beside it.
- A gathering that kept the minute's line and dropped nothing would be: the minute's line not waking of itself where everything grave in it has already woken the station in that minute (a spar told at the moment), and waking where it brings a man killed or the first hits. That is a proposal for the owner's answer to cover, and is not built.

### 13d. This round's gate

- Lint and format clean. The floor's file now holds 44 test functions, 46 cases (36 before), the clock's 13 functions, 23 cases (22 before); all pass on 3.11 with `--slow`, each new one run alone and failing with its mend out where the table says so.
- Run here with `--slow` on this round's tree, whole: the four added files, the twelve files of changed tests, and `test_wardroom.py`, `test_captain.py`, `test_api_door.py`, `test_outside_door.py`, `test_stand_by_words_and_action_flow.py`, `test_in_world.py`: 770 passed, one failed, one expected failure that is the trunk's. **The one that failed is changed, old beside new, for another to pass:** `test_officer.py::test_the_handover_note_is_asked_for_at_the_budgets_fraction_and_folds_the_conversation`, whose budget each package that lengthened the brief has raised by five hundred (its own comment lists eleven). M3's restored sentence took the conversation at the seat to 14,116 tokens, over six tenths of 23,500 (14,100). OLD 23,500; NEW 24,000, and the ask's words with it. What it holds (the note asked for at the fraction, the fold) is untouched. **Superseded by section 15a: at the lead's word the figure is no longer written in the test at all.**
- The push check of this round's head is said in the message that reports it. The trunk is not merged in again, at the lead's word of 05:42.
- **Not run:** the pinned days again; a whole tier. The lead's reader has read none of this round.

## 14. A run of sail-handling gathered into one wake (the owner's word, 22 December 2026)

The lead asked the owner: "Should a run of sail-handling be gathered into one wake, about 40 a watch (my pick), or should every line wake, at 92?" The owner: **"Agreed, I think a run of sail-handling is probably better gathered into one wake."** (the lead's message of 08:23 UTC, appendix A; recorded by the lead in `docs/dev/CarriedForward-M7.md`, section 5). The lead's reader's least rule is built as it was written.

### 14a. Declared first: what is served differently

**A model's seat, standing by on the floor, is no longer woken by each line of her own ship's sail-handling.**

1. An order given always wakes it and opens a spell: the log's `order.accepted` by anyone's word but a standing order's (the captain's, the rules captain's, an officer's). Never gathered: an order repeated or countermanded in the same words inside a spell wakes each time. (Before this an order in the same words within five minutes was gathered as "the same line"; now it never is.)
2. While the spell lasts these do not wake it: `sail.set`, `sail.taken_in`, `sail.reefed`, `yard.braced`, `evolution.waiting` ("not hands enough"), and `order.accepted` by a standing order ("By standing order 'trim to the course': trimming sails."). Five minutes with no order and no line of handling ends the spell. The first line of a spell that no order opened wakes, as "A notable event: ...".
3. `sail.backed` is never of it (section 13a, item 6).
4. All hands and every other notable line wake inside a spell as outside it.
5. **Only the waking is gathered.** Every line is on the log as written, at its own weight, and in the sample of the next wake; and that wake's notice counts them: "Not woken for, and gathered while you stood by: 7 more lines of the ship's handling (it began at ...); in the log."
6. A station that asked `keep me told at every line`, or at a span, is woken within a spell as it asked, the reason "a thing that goes on, the ship's handling: ...".

A player is served nothing different, nor a director (under no floor). The words a station is given (the brief's stand-by paragraph, the tool's) gain one sentence: "A run of the ship's sail-handling wakes you at the order that began it or at its first line, and not at each sail and yard after it while it lasts."

### 14b. The count on the built rule

`tools/wake_count.py` on this tree (scene (d) as before; scene (e) is new, the scenario `first-action` for an hour and a half with an officer with the deck and a watcher, both standing by for eight bells):

| Scene | Station | Trunk (cb701eee) | Every notable line (3d5b902a) | The rule built |
|---|---|---|---|---|
| a. a quiet night passage | each of the three | 2, 2, 0 in 8 h | 4, 4, 4 | 4, 4, 4 |
| b. a day at anchor in a busy road | officer; watcher | 8; 6 in 24 h | 23; 23 | 23; 23 |
| c. a third ship in sight of an action | her captain | 0 in a quarter of an hour | 3 | 3 |
| **d. the convoy, a watch** | officer with the deck; watcher | **8; 4** | **92; 92** | **44; 44** |
| e. her own action, an hour and a half | officer with the deck; watcher | 17; 15 | not measured by this tool (the lead's reader: 70; 70) | 64; 64 |

**Said plainly: the tool gives 44 for the convoy, not the 40 the reader reckoned from the list and the "about 40" the owner was given.** The 44: orders 12, within hail 6, all hands 4, a sail taken aback 3, sails lifting 3, signals made 3 and answered 2, the captain's purpose 2, taken aback 2, and one each of the yards braced for a course (`helm.brace_for_course`, which is not in the rule's list and wakes as built), a reef and a sail set that each began a spell no order had opened, fell off, missed stays, a private signal judged, the bell. A reckoning from a list of wakes cannot see the lines that were hidden behind an earlier wake of the same second, which a built rule then lets through; I take the four to be those.

**Her own action is not gathered by this word, and is measured only:** 64 wakes in an hour and a half for each station (about 171 a watch by rate), where the trunk gives 17 and 15. By kind, the officer's: the minute's hits 15 (`action.hit`), orders 13 (the captain's steering in action), the minute's own fire 9 (`action.fired`), lines parted 7, colours 2, all hands 2, spars 2, and one each of thirteen others. The handling rule took a few from it (the reader measured 70 before it). Nothing is built to gather it; section 13c says what its doubles are. It is the lead's to put to the owner as its own question.

### 14c. What the gathered spell does to four things the lead named

**None of the four changes in what it promised; each is said here before the hash is named.**

- **(a) A station asleep.** Nothing. No line of handling wakes a sleeper, before or now (they are not among a sleeper's kinds). A spell is not kept for a sleeper: the run a sleeper lay through is no spell to the stand-by after the waking, whose first line of it wakes.
- **(b) A station under a lowered floor.** It is left through the handling as through every notable line it did not name, and an order's line with them (an order is a notable line, and "not to be called for less" was asked); the lines come counted and listed with the sample that wakes it. The spell is not remembered: the next stand-by, on the floor, is woken by the run's next line (`test_a_spell_left_through_lowered_is_not_remembered_by_the_next_stand_by`).
- **(c) The clock's return to the set compression.** No line of the clock's code is changed by this, and its rules are as section 2 has them. What follows from fewer wakes: fewer samples open, so under the default pace rule the game is held at 1x less often, and with "ease on station" on there are fewer "eased" and "returned" lines; each sample that does open is held and given back as before.
- **(d) A save or a replay made in the middle of a spell.** The spell lives with the station's other things that go on (`Harness._ongoing`, one entry, `handling`), which is in the checkpoint. A game saved in the midst of plain sail being set and loaded holds the same entry, writes the same lines, and is next woken at the same tick for the same reason as the game never saved; and the save without its checkpoint replays by its inputs to the same log, the spell made again tick for tick since it is a function of the log's lines and their ticks alone (`test_a_run_of_sail_handling_saved_in_its_midst_is_the_same_spell_when_loaded`). A checkpoint of before this rule has no such entry, and its next line of handling is a first.

### 14d. The tests

| The lead asked | The test |
|---|---|
| Point 1, an order always wakes and opens a spell | `test_handling_point_1_an_order_always_wakes_and_opens_a_spell` (and that every line stays on the log, and the count in the next wake) |
| The two orders of the convoy's watch, and a countermand inside a spell | `test_handling_point_1_an_order_inside_a_spell_wakes_and_so_does_its_countermand` (the lines in the convoy's own words, by hand); and from the convoy played, `test_floor_count.py::test_the_convoys_two_orders_wake_a_seat_in_the_midst_of_her_handling` (the orders at 1260 and 2940 of her clock each wake the watcher at their tick; no order in fifty minutes is slept through; the handling wakes her for less than a third of its lines) |
| Point 2, the handling gathered; five minutes' quiet; a spell with no order | `test_handling_point_2_a_spell_no_order_opened_wakes_at_its_first_line_only` (two seconds short of five minutes is the same spell; five minutes is a new one); `..._a_station_that_asked_to_be_kept_told_is_told_within_the_spell` |
| Point 3, `sail.backed` | `test_handling_point_3_a_sail_taken_aback_is_never_gathered_with_the_handling`, with section 13's |
| Point 4, all hands and everything else | `test_handling_point_4_all_hands_and_everything_else_wake_within_a_spell_as_before` |
| (b) and (d) | the two named in 14c |

The convoy's test and the save's are slow by the project's line and are in `tests/conftest.py`'s list. Run here with `--slow`, whole, on this tree: the four added files (the floor's now 51 test functions, the saves' 4, the count's 2), the twelve files of changed tests and eleven more of the stations' and the standing orders': **1061 passed**, and the one expected failure that is the trunk's. The sentence added to the stations' words came after that run began; the tests that measure those words (the handover budget among them, which stands at 24,000) were run again after it and pass. Lint and format clean. Not run: the pinned days, a whole tier. The lead's reader has read none of section 13's or this section's code.

## 15. The handover test's budget, and what the seat is given to read (the lead's word of 22 December, 08:56 UTC)

### 15a. The test that every package moved, mended; for the lead's reader to pass by name

`tests/test_officer.py::test_the_handover_note_is_asked_for_at_the_budgets_fraction_and_folds_the_conversation`.

- **OLD:** the budget a figure written in the test, 23,500 at the trunk, which eleven packages had each raised by five hundred as the brief grew past six tenths of it; in section 13 I raised it a twelfth time, to 24,000. The lead: "do not raise it a twelfth time by hand. A figure every package must move is the brittle shape."
- **NEW:** the budget is taken from the conversation's own measured size. A sample adds some thousands of tokens at a stroke (the readings), so the figure is found in two steps: with a budget far out of reach one sample is taken, to measure the step; then the budget is set so that six tenths of it falls half a step beyond the conversation as it stands. The door's reserve is said as half its context, so that the fraction and not the reserve governs at any size (under the old figures it did because the default reserve of 14,000 is more than four tenths of any budget under 35,000; a measured budget may pass that as the brief grows). The six tenths is written out in the test, not read from the code.
- **What it held, it holds:** the note asked for at the fraction (its words, with the budget's own figure in them), journaled, the older exchanges folded into one data turn with the readings as they stood, the brief and the last turns kept, the revision moved, the deck kept; and `HANDOVER_AT_FRACTION == 0.6`.
- **What it holds that it did not:** *where* the ask comes. Below the fraction, though within a seventh of it, the end of a turn asks nothing; the threshold the harness says is six tenths of the budget; the ask's own figure is at or past the fraction; and it comes within two samples of the conversation passing it.
- **That it still bites, each planted alone in the harness and taken out again:**

| Planted | The test |
|---|---|
| `HANDOVER_AT_FRACTION` 0.5, and 0.75 | fails: the threshold is not six tenths of the budget (`14294 == 17152`; `21441 == 17152`) |
| the ask made at 0.88 of the threshold (early) | fails: "asked before the fraction" |
| the ask made at 1.4 of the threshold (late) | fails: "past the fraction for two samples, and no ask" |
| the fold left out (`_fold_handover` returning at once) | fails: the revision never moves, "past the fraction for two samples, and no ask" |

With the written figure, the early and the late plant both passed wherever the next sample happened to carry the conversation past both marks, which at a step of three and a half thousand tokens was the usual case.

### 15b. What the seat is given to read

The conversation at an officer of the watch's seat on the frigate, by the harness's own count (`Harness._conversation_size`, four characters a token), after the brief, the situation and the first sample answered with one `readings` call: the measure the handover test has always used. Each figure from a worktree of its hash.

| Tree | The conversation at the seat | The stand-by's paragraph in the brief | The `stand_by` tool's own words (sent with the tools, not counted in the conversation) |
|---|---|---|---|
| the trunk, cb701eee | 13,920 | 1,316 | 1,638 |
| 3d5b902a (the floor as first reported) | 14,090 | 1,486 | 1,850 |
| 8ce7828d (after the lead's reader's round) | 14,116 | 1,512 | 1,876 |
| this head (with the run of sail-handling) | **14,153** | 1,549 | 1,913 |

**This package adds 233 tokens to the conversation at the seat (1.7 per cent), and 275 to the `stand_by` tool's words**, which every door sends beside the conversation: 508 in all where a door counts both. Which words added most, in order:

1. **The floor's paragraph** (`floor.FLOOR_BRIEF`, in the brief's stand-by paragraph and in the tool's words alike): 206 tokens at 3d5b902a, in place of a sentence of 36 that it made untrue; net 170 in each place. It says the floor, the things that go on with the spans, the four clauses, and the warning.
2. **The run of sail-handling's sentence** (section 14): 37 in each place.
3. **The restored sentence that lines left through come counted and listed** (M3): 26 in each place, with 1 for the wording about it.
4. The tool's words alone gained a further 42 at 3d5b902a: `'the firing in sight'` in its list of events, and the four clauses' forms.

The paragraph as it stands is 270 tokens. Nothing is cut, as the lead said; it is here for the owner to see. If the owner wants it shorter, the cheapest cut is the list of clauses in the brief (the tool's own words carry them, and a refusal names them): about 90 tokens of the brief, at the cost of a model at a door that shows the brief and not the tools' words not knowing it may ask to be kept told.

## Appendix A. The lead's words this report relies on

Kept here because the tree holds them nowhere else. Each came as a message to the builder's session; they are the lead's text, unaltered.

**The one list, 21 December 2026, 23:05 UTC:**

> From the lead, 21 December, 23:05 UTC, answering your first report of 23:01. A clear report; here is the one list. Build on it. The owner is away for some hours and has left me to rule; each ruling below that touches what the owner agreed is told to the owner and is the owner's to change, so keep each one small to turn.
>
> YOUR PART 1, THE CLOCK. Taken as you found it: no door touches the clock; both roads are the driver's; the option is the browser's server's alone and sees only the followed hull's stations. Write that account into the report as you gave it.
>
> YOUR PART 2, THE FORM FOR LOWERING THE FLOOR: YES, as proposed: clauses after a semicolon at the end of the stand-by's own `until` (`; not to be called for less`, `; keep me told at every line`, `; keep me told every 2 minutes`, `; the clock kept at 1x`), and the new event `the firing in sight`. Your answer's words stand. Two conditions: a clause that cannot be read is REFUSED with the forms that can, never passed over in silence; and nothing lowered is remembered past that one stand-by, which your answer already says.
>
> YOUR PART 3, THE BOUND: YES, THE DOUBLING: five minutes of the ship's time for the first uninvited repeat, then ten, twenty, then a glass and a glass thereafter, set back to five by any change; a thing ended when silent for twice the span then running; "the same thing" by kind and subject from one small table. It serves what the owner said of a slow game better than a flat five, and it is still only what a station gets when it has said nothing. Put the table of kinds and subjects in the report. I tell the owner it is doubled.
>
> YOUR PART 4, GUNFIRE FROM A THIRD SHIP: taken. Use the lookout's own `vessels.in_sight` and its made-out level, and `far_action`'s two distances by reference, as you say; not `_witnessed`.
>
> YOUR PART 5, ITEM BY ITEM.
> 1. THE BRANCH is `claude/pkg-139`. The brief's line was mine and is corrected on the trunk.
> 2. Agreed: item 6 changes the server's option and the urgent easing, and nothing at a door.
> 3. RULE 6 AND THE DEFAULT: your reading is confirmed. The default pace rule moves no setting and stays silent as now (its one line at 120 real seconds kept). A driver's line is written for each slowing and each return made under the option, and for the urgent easing.
> 4. RULE 4 AND THE DEFAULT: your reading is confirmed, and it is what the owner's newest words say (note 11 names one exception only: an urgent event). With the option off, the clock comes back when the last sample closes, whatever the station said. With the option on, "ease on station" becomes: the setting is brought to 1x for the sample and given back when the last closes, EXCEPT where the turn ended in speech or a question to the player or an alarm, when it holds for the player to raise. Say plainly in the report what a player who had it switched on will now see.
>  THE URGENT EASING ON ANY STATIONED SHIP (note 11's wide reading) IS BUILT, as new behaviour: an urgent line on the log of any hull that has a station held eases the clock, the slowing the player's to raise, as an urgent line on the followed hull does today. THE LINE THE PLAYER READS for another ship's must tell nothing the player's own deck has not had: no ship's name, no event; in plain driver's words, that the clock is eased to 1x for a station aboard another ship. A hull with no station held eases nothing. Scene 12 gains it.
> 5. SCENE 11 AND THE SLEEPER: as you propose: the new lines are the lookout's (`lookout.firing`), and a sleeper below is not woken by them; the officer with the deck is, and may call him. One addition: firing INSIDE the close-aboard mile, the same mile as item 4 (d), wakes a sleeper of itself. Between that mile and the horizon it is his officer's to call him. Do not change `knowledge.WAKES` for the kinds that are there today; say in the report what `action.guns_heard` does to a sleeper now, old beside new if it moves.
> 6. ITEM 4 (f): YES, every event wait takes the bound, and `_cannot_come` judges every station's wait and not only the deck's. The exception is the sleeper, whose wait ends by the sleeper's rule and takes no eight bells. "No more wakes than on the trunk" in scene 7 is of the station with the deck; put the off-watch station's one more a watch in the count as its own row.
> 7. "EVERY CREWED SHIP" includes a hull at far detail that has a station held: write the firing lines there too. A far hull with no station held and no log is not meant.
> 8. Python 3.11 for every run: good.
>
> TWO THINGS YOUR REPORT RAISED THAT ARE NOT THIS STEP'S TO MEND; say each in the report, propose, build nothing:
> - A client at the MCP bridge that ends its reply in the chat, calling neither `say` nor `stand_by`, holds the whole game at 1x until it calls again. Say how long the owner's saves show this, and propose the smallest honest cure.
> - A station that answers within the tick never holds the clock under the default rule but moves the setting under the option.
>
> KEEP CLEAR OF: the bridge's lock and its ways out (`freesail/agents/mcp_server.py`, carried fault 169, package 148's builder is in it now); the sails' keys (sent back to their builder tonight; they change `freesail/world/lookout.py` and `freesail/agents/harness.py`, so expect to merge them when they land, and name ships in your new lines as the strangers reading names them).
>
> Truths 7-1040 to 7-1059 are yours. Next from you: the hash, when its check is green, with the report the brief asks for. Push no oftener than you need.

**22 December 2026, 05:42 UTC, on the hash:** "Do not merge the trunk in. You judged that rightly. When its turn comes I stage 3d5b902a on the trunk as it then stands and tell you of any conflict."

**22 December 2026, 08:17 UTC, after the lead's reader** (the parts acted on):

> THE THREE, each a commit of its own on 3d5b902a: M1. A SLEEPER NO LONGER WAKES TO A REPEATED ALL HANDS, GUN, DRUM OR CHALLENGE. [...] MEND, tried by the reader in a copy with the floor's 36 tests passing: in the sleeper's branch gather only kinds the table `floor.THINGS` names; and a test, since none holds either behaviour today. M2. A CALL CAN BE SLEPT THROUGH UNDER A LOWERED FLOOR. [...] MEND, tried: look for `_called_in(lines)` in `_in_flight` after the urgent line; and the sleeper's kinds in the same moments (the same gap, by reading). With it its S1: an officer sent for while the reply was on its way is woken at the sending (`_sent_for_in(lines)` there too), as item 4 (a) asks. M3. A CATCH GIVEN UP THAT NEITHER THE BRIEF NOR A SCENE ASKS FOR: RESTORE IT. [...] Add to the "not to be called for less" words that such lines come counted and listed with the next sample, and assert it. Restored, it needs nobody's word.
>
> S3. [...] Give those below the sound ("Guns, close aboard") by `knowledge.as_heard`, as is done for sail. S4. `tools/mends_out_139.py` comes out of the tree [...] `tools/wake_count.py` stays. Two of its mays, since they are untrue words served to a model: contradictory clauses taken without a word [...] and "a notable event; not to be called for less" answered that notable events will NOT wake the station where they do, since it named them. Refuse or say truly.
>
> BUILD NOTHING OF THE COUNT UNTIL THE OWNER'S WORD, the doubles in action among it (say in the report what the minute's line holds that the urgent line did not, so that the owner's answer can cover it). One thing stands whatever the answer: `sail.backed` wakes at its first line as a thing of its own and is never gathered as handling. Build that.

On the reader's question of the bell: the ruling that a wait which cannot come is refused to every station is item 6 of the list above ("`_cannot_come` judges every station's wait and not only the deck's"); a bell that will not be struck before the next eight bells is the first thing `_cannot_come` judges.

**22 December 2026, 08:23 UTC, the owner's word on the count, as the lead sent it:**

> THE OWNER'S WORD ON THE COUNT, word for word. I asked: "Should a run of sail-handling be gathered into one wake, about 40 a watch (my pick), or should every line wake, at 92?" The owner: "Agreed, I think a run of sail-handling is probably better gathered into one wake." Recorded in docs/dev/CarriedForward-M7.md, section 5 (trunk bf53f9be).
>
> SO BUILD THE READER'S LEAST RULE (its verdict, section 3: branch claude/reader-139-floor at ea909672, reader/VERDICT.md), as it wrote it: 1. The captain's own order always wakes, and opens a spell. 2. Sails set, taken in and reefed, yards braced, "not hands enough", and standing orders firing are gathered while the spell lasts (five minutes' quiet ends it). The first of a spell with no order wakes. 3. `sail.backed` is never handling. It always wakes at its first line, as a thing of its own. 4. All hands, and everything else, as built.
>
> HELD WITH IT: only the waking is gathered; every line of the run stays on the log as written, for the station to read when it is woken. A test for each of the four points; and by name, that the two orders the reader found a plain "spell as one thing" would sleep through in the convoy's watch (the signal to the ships astern at 1260, the private signal to a strange sail at 2940) wake, and that an order countermanded inside a spell wakes (it is the captain's own order: point 1). Run tools/wake_count.py on the built rule and put its figure in the report beside 92 and 8, whatever it comes to [...]
>
> NOT ON THIS WORD: the ship's own action (about 187 a watch by rate, by the reader; not in your table). Measure it with the tool and report it; build nothing to gather it. It goes to the owner as its own question.
>
> SAY IN THE REPORT what the gathered spell does, if anything, to: (a) a station asleep; (b) a station under a lowered floor; (c) the clock's return to the set compression after a station's sample; (d) a save or a replay made in the middle of a spell (does the spell's state live anywhere that is saved, and is a replay the same tick for tick). If any of the four changes, say it before you name the hash.

**22 December 2026, 08:56 UTC** (the parts acted on):

> 3. THE MOVED TEST [...]: do not raise it a twelfth time by hand. A figure every package must move is the brittle shape. Mend the test so that it takes its budget from the conversation's own measured size at the seat (so that the handover falls where the test means it to whatever the words come to), keeping what it holds: the note asked for at the fraction, the conversation folded. Show that it still bites: with the fraction's trigger moved, or the fold left out, it fails. Old beside new in the report; my reader passes it by name. [...]
>
> 4. WHAT THE SEAT IS GIVEN TO READ. 14,116 tokens at the seat is a cost of its own for a small model on the owner's machine. Put in the report: the figure at 3d5b902a, at 8ce7828d, and after the least rule; and which of this round's words added most. Cut nothing on this; it is for the owner to see.
>
> 5. `test_letters.py`'s test keeps its name; the docstring is enough. The far sound of guns at its first and at the bound, as ruled on 21 December: left, rightly.
