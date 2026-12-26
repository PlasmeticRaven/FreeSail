# The standard cases

*Begun by the lead, 26 December 2026, on the owner's word of that morning. The owner amends this list; it is the owner's game.*

## Why this page

The owner, 26 December 2026, about 09:33 UTC, word for word:

> "Man, you really are checking some edge cases, huh. Is it perhaps not more important to make sure that the standard cases work before tracing every edge case for every feature? I mean this mostly in reference to things like boats and travel between ships or to various places in the world being extremely brittle, and people and stations not being very durable or generalized in the world, and these problems existing whilst hundreds of "faults" are found and stacked up. It seems like we should be able to solve these things fairly rapidly at a basic systematic level so that they function in their standard cases, without worrying about all the edge cases first. Could we figure out where this obsession with very dubious faults comes from? Are you truly using your judgement to decide what is and isn't a fault? Feel free to push back if you don't agree."

And, about 09:43 UTC, to the lead's four proposed changes, word for word:

> "I like your idea there for a standard-cases list, and, even further, I think we should organize real playtests besides myself including seated models where relevant, as it is true that I am the only one for the most part seeing "real play", and that is clearly where things are showing up that aren't evident or prioritized just from design and contained testing. At the least, a reader should actually play these standard cases today and give a bucketed list of the faults it finds most important in actual play in each standard case.
>
> Otherwise, your changes are approved as proposed."

So: the ordinary things a player and a seated model do are written down here, played from end to end, and kept working before any corner is chased. A fault that breaks one of them outranks everything else on the list of carried faults.

And, about 10:16 UTC, on how the gaps are to be mended: by "focused condensation of parts of the code which are duplicated functionally or are being held in a specific, incorrect shape for adherence to tests", and not by more large refactors (word for word in `docs/dev/CarriedForward-M7.md`; the working rule is in rule 10 of `docs/gates/README.md`).

## What a standard case is

An ordinary journey of play, begun and ended as a player would begin and end it, by the game's own door and its own orders, with nothing done by a test's hand. Not one behaviour: the whole of it, there and back. It is PLAYED, and it has a scripted end-to-end test that plays it the same way.

## The three bins for anything found

1. **BREAKS A STANDARD CASE:** a case below cannot be carried through as a player would carry it, or the game says something untrue on the way.
2. **LOSES SOMETHING, IN ORDINARY PLAY:** a ship, a save, a purse; or the conduct of a model's consent goes wrong on a road that ordinary play takes.
3. **EDGE:** everything else, however true. It is written down in one line and holds nothing; it is not scheduled, not put to the owner, and gets no reading of its own.

Only the first two are scheduled or hold a hash.

## The cases

Each is played for the player at the prompt and, where it says so, for a seated model. "A model" here is played by the game's own stand-in model in a reader's hands; a real model is seated only by the owner, or by a plan the owner has agreed.

### People and boats

1. **The captain in the ship's own boat.** Go down into the boat, command her (oars, sail, helm), pull clear and round, come back aboard. The ship is as she was left, the deck the captain's again.
2. **A visit to another ship.** Be pulled to a ship lying near, come alongside, come aboard as a visitor, be received, speak with her captain, take leave, and be back aboard one's own ship.
3. **An officer sent across.** Send an officer in the boat to another ship with a message; it is delivered; the officer and the answer come back.
4. **A visitor received.** Another ship's captain comes to us in that ship's boat, comes aboard, is received, speaks, leaves; that ship has its captain back.
5. **A person moved for good.** A prize master and prize crew put into a prize; an officer or a passenger moved from one ship to another: then of that ship: named, placed and obeyed there, and gone from the first.
6. **Two boats out at once.** Ours to her and hers to us in the same hour: each carries its own people and both come home.

### Ports and places

7. **Into port and ashore.** Come in, anchor, go ashore (or send the boat with somebody), go to a place there (the quay, the agent, the tavern), do its business, come back aboard, weigh and sail.
8. **A person ashore found again.** Somebody left or sent ashore is found, sent for, and brought back aboard.
9. **A passage.** Sail from one port to another and arrive where the game says, the people and the stores aboard as they should be.

### Ships in company, and prizes

10. **A ship met.** Sight her, close her, hail her, learn who she is, and deal with her by that name afterwards (an order, a question, a signal).
11. **A ship taken.** Chase, fight, she strikes; take possession; a prize master and crew are aboard her; her people are prisoners where they should be.
12. **A prize brought home.** Send her to a port, or keep her in company; she arrives; her prisoners are landed; the court sits; the purse changes.
13. **Our own ship taken.** The player's person is a prisoner, and the game goes on truly from there (carried aboard the captor, parole, landed).

### Stations: a seated model

14. **An officer of the watch aboard us.** A model takes the watch, reports, takes an order from the captain and carries it out, hands the deck back.
15. **A captain of a ship in company.** A model commands a consort: keeps company, answers a hail and a signal, and does cases 1, 2 and 4 from its own side.
16. **A station that leaves its ship.** The model's person goes into a boat, aboard another ship, or ashore; or its ship is taken: the station is still that person's and can still act truly where the person is.
17. **A station let go and taken again.** The model leaves or is paused; the ship carries on under her own captain; the station comes back to the same person.

### Saves

18. **Saved and opened in the middle.** In the middle of cases 1, 2, 7, 11 and 15: save, leave, open: the same place, people and logs, and the journey can be finished.
19. **An older save.** A save of the last gate's build opens on today's trunk and plays on.

### The first hour

20. **A new game from the start page.** Start a game, get under way, and begin one case from each group above, with nothing the player needed to know that the game did not say.

## The open faults against these cases

`docs/dev/FaultBins-2026-12-26.md` (the index's drafter, 26 December 2026, from the entries, nothing played) sorts the 343 faults then open or in hand: 84 break a standard case, 25 lose something in ordinary play, 222 are edges, 12 unsure. By the case each breaks first: into port and ashore 18; our own ship taken and a captain in company 7 each; a visit, a ship taken and an officer of the watch 6 each. Its judgement: four pieces of systematic work would clear about 46 of the 84: one record of where every person is with one mover; a station that stays with its person and a ship always commanded; a ship under her own captain going out, finding her way and anchoring; one true account of what the ship is doing. What the players find in play outranks that page.

## The table

One row for each case as it is played. Filled by the readers who play them; the first playing is of the trunk's code of 26 December 2026 (0335b5bfd).

**Player A's playing (26 December 2026, 09:47 to 10:05 UTC; the console, typed at through a pty; the stations a stand-in's; the browser page not played):** `reader/STANDARD-CASES-A.md` on `claude/reader-standard-cases-a` at e50cb1d, with its play scripts and what the game said. THREE OF TEN WORKED (1 for the player, 14, 17); SEVEN BROKE, from few causes. ITS ORDER OF WHAT TO MEND FIRST: (1) a seated captain commands the captain's own boat and can come home in her; (2) `where is`, `the people` and the words said to a named person say truly which ship a person is in, visitors included: this one untruth runs through cases 3, 4, 5 and 6; (3) any ship in company can be visited and sent to; (4) a captain nobody holds receives a visitor, answers, and takes a letter; (5) an errand to another ship carries a message and brings the officer back with the answer; (6) a prize is one ship with one company, her prize master in her and her prisoners in her, the counts the same from both decks; (7) her captain comes when bidden, by signal or hail, in that ship's own boat; (8) a consort told to lie in the road lies there; (9) `come aboard` from another ship uses one's own boat when she lies alongside; (10) what a captured officer's station is (settled by the owner on 26 December: the station stays with its person).

| Case | Player at the prompt | A seated model | What broke, first thing first | Bin |
|---|---|---|---|---|
| 1. The captain in the ship's own boat | WORKED | BROKE | A seated captain goes down into the boat and may not `give way` or `come alongside`: stranded there, the ship left behind (mended in package 151's boat piece, not yet on the trunk) | 1 |
| 2. A visit to another ship | BROKE | see 15 | In `convoy`: "The Nancy has no captain of her own to receive a visitor; there is no going aboard her." In `tender` the going and coming work, but nobody aboard says a word | 1 |
| 3. An officer sent across | BROKE | see 16 | No message can be delivered and no answer comes back; the officer aboard her is said to be on our own quarterdeck | 1 |
| 4. A visitor received | BROKE | see 15 | Nothing a player orders brings her captain in her boat; fetched in ours, the visitor "came aboard", then "Nobody aboard answers to 'Mr Wheeler'" | 1 |
| 5. A person moved for good | BROKE | not played | The prize master is said to be on our own quarterdeck and is not found in the prize; 16 prisoners by our reading, "no prisoners" by hers; nobody can be transferred to her | 1 |
| 6. Two boats out at once | BROKE | not played | The boats are sound; the people are wrong, as in 3 and 4 | 1 |
| 14. An officer of the watch aboard us | n/a | WORKED | none | |
| 15. A captain of a ship in company | n/a | BROKE | As case 1: "may not come alongside the Amazon without the captain: level 1 is beyond the station" | 1 |
| 16. A station that leaves its ship | n/a | BROKE in the captain's own boat and when the ship is taken; WORKED for an officer sent in the boat, aboard another ship, and ashore | As 15; and at a taking the officer's station is simply released | 1 |
| 17. A station let go and taken again | n/a | WORKED | none | |
**Player B's playing (26 December 2026, 09:47 to about 10:35 UTC; cases 7 to 13, 18 and 19 at the console through a pty, case 20 at the harbour page in a browser; the trunk's code, nothing of the game changed):** `reader/STANDARD-CASES-B.md` on `claude/reader-standard-cases-b` at 04eedeb, with its play scripts in `reader/play`. Read whole by the lead; the rows are the report's.

| Case | Player | What broke, first thing first | Bin |
|---|---|---|---|
| 7. Into port and ashore | BROKE the first time; WORKED twice after | Weighed with no sail set and drifted half an hour; then `let the pilot take her out` stood on into shoal water he had just warned of, and she took the ground and had not floated twelve and a half hours later. With topsails set before weighing the pilot took her out well; by the player's own helm also (carried fault 96) | 1 |
| 8. A person ashore | BROKE | No words leave a man ashore. A refused `send the boat ashore with Mr Ward` (the launch being away) left him and the officer properly sent "in the boat" for good: two people lost to the ship (found and mended on package 151's H1 line) | 1 and 2 |
| 9. From one port to another | WORKED twice (Falmouth to Plymouth by own orders; Falmouth to Brest in the merchant passage); BROKE in a third scenario | In `dispatches-falmouth` the captain by the rules took the cutter at five minutes and she took the ground at 10 and at 22 minutes; `shape a course for Plymouth` lays a line across the land and steers it (carried faults 488 and 344) | 1 and 2 |
| 10. A ship met at sea | BROKE by `chase`; got past by hand | `chase the brig` given while wearing was taken and lost to a standing order five minutes after; given again it "led 60 degrees to larboard" of a chase right ahead (carried fault 453). The wrong answer to the private signal is said only when the captain by the rules has the deck (495) | 1 |
| 11. A ship taken | BROKE two ways | Left to the captain: he ordered the chase of the struck cutter 51 times in three hours, in irons again and again, and never took her (489). Taken by order three minutes after the strike: "Mr Pearce and 0 hands", and two hours later "retaken (the prisoners rising)" (490) | 1 and 2 |
| 12. A prize brought home | BROKE, not got past | In three games of `prize-home` the prize never came into port: no court, no landing, no money; `send the prize to Falmouth` and its like are refused (491; beside 221) | 1 |
| 13. Our ship taken | WORKED the taking and the parole; BROKE after, not got past | The captor never reaches Brest: forty hours beating off the Isle Vierge, missing stays; her own deck work nine times refused in the prisoner's words, though the same befell without that line (492) | 1 |
| 18. Saved and opened in the middle of things | WORKED ashore, in the boat, in the fight (its next 2,400 ticks line for line as the unsaved game) and after the strike | Not played in the middles of cases 2 and 15 | |
| 19. Kept saves | WORKED: six opened at their own place and time and ran on 10 to 30 minutes | none | |
| 20. The first hour | WORKED getting under way from the start page; BROKE in part beyond | `help` is refused on the page and no refusal names the library; the plain words for the boat fail and no answer names the right ones (494); beginning another game from the harbour throws the running one away without a word (493) | 1; the last is 2 |

**Across the cases, what player B would mend first:** the captain who takes the player's ship after five minutes, over orders already given (carried fault 488, traced and built by the ships session the same hour); then `chase`; possession after a fight; the prize into port; the boat order that strands people; the captor who cannot reach port; the pilot; refusals that name the right word, and `help` on the page; a warning before a new game replaces an unsaved one.

**Played again since (kept short; the first playing's table above is not rewritten):**

- **Case 12, a prize brought home, on the trunk at 6caa97d2c (26 December 2026, 13:57 UTC; player A, the console, seeds 7 and 8, nothing ordered, run to 04:00; `reader/PRIZE-HOME-6caa97d2.md` on `claude/reader-standard-cases-a` at 89b0b00f7): WORKED as far as played.** The prize parts company in the afternoon, makes her own way into Falmouth and anchors; her log names the court and its day. Not yet: our own deck told that she is brought in; an order that sends her in; the court sat and the purse changed (seven days on, not played).
