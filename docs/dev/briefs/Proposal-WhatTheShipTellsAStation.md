# A proposal: what the ship tells a station, and when

**State: proposed by the lead on 17 December 2026 for the owner to read. Not booked, nothing launched. The owner decides whether, in what order and when.**

## Why

The owner, 17 December: "I think the primary thing holding back models from their full potential in game is the attention mechanism and specific design decisions in the stand-by and harness that sometimes obfuscate the game reality enough to cause disastrous confusion and mistakes outside the general reasoning of the model."

Two pieces of evidence came in the same day, and they agree.

- **The outside reviewer's report** (a browser captain with two model captains at doors in an action off the Lizard). A consort ordered to engage was told "The guns are being cast loose" while the casting waited behind clearing for action; three-quarters of an hour later she had fired no gun, and her captain had been woken twenty-eight times without learning why. Her station read "kept" when she was a cable out of her slot, and read the same an hour and three miles on. An officer who ordered a cast of the lead and stood by for it was not woken by "no bottom". Each is confirmed on the trunk and carried (faults 124, 125, 126; and 123, a checkpoint refused once shot holes are plugged).
- **The reader's triage of the owner's eleven saves** (`docs/playtests/2026-12-17-owner-notes-and-saves/TRIAGE.md`, section 6). Of eighteen serious mistakes by stations, eight began with what the ship said (untrue, stale, missing or too keen), three with when she said it (slept through, woken late, never woken), four with the station's own reasoning, and three are unclear. The four of the model's own were small and soon mended. Every loss of a ship or of a seat's game began with what was served or when: the schooner on the Stags, the passenger held "in the boat", the captains never woken, the captain who was only overheard.

So the thought holds, with one refinement that decides the order of work: **in none of the eighteen did a station have the truth before it and overlook it.** The stations were woken often (sixty to three hundred and thirty times a save, and from a third to nearly nine in ten of those wakes led to no order). What failed was the truth, the timing and the form of what a wake carried. More wakes carrying the same words would cost more and mend nothing.

## The principle

**A station knows what a person standing in that place could know, as truly and as soon as that person could, and no more.** The player at the page can pause, look again and compare; a station can only be told. Whatever the page shows a player continuously, a station must be able to learn by asking or by being woken, in words that are true at that second and that say how old they are. And nothing reaches a station that its person could not perceive (the owner's notes 18 and 52, and carried fault 127 are the other face of the same rule).

This is not a proposal to make the ship sail herself. The owner's standing measure stands: the orders need not perform the perfect manoeuvre; the way they are used must be correctable. A captain who sees the difficulty in time and chooses badly is the game working.

## The parts, in the order proposed

**1. One account of each piece of work.** Today the order's answer, the work in hand, the page and a model's sample each know a different part of what the hands are doing. The game should hold one small record of each job: waiting, begun, held, done, belayed or failed; behind what it waits; with how many hands of how many it wants; since when; how far it has come; and, where it can honestly be judged, how long at this pace ("the better part of an hour"), or that it cannot be judged. The four surfaces say what that record says, each in its own form, and none can say "being cast loose" of work that waits. The many braces of one wear are one line under the order that asked for them. (Faults 124 and the triage's cases 3, 7 and 9. The owner's note 20, which orders must take every hand and which need not, is a question of the bill of work and is asked apart, below.)

**2. An order's outcome can be waited for.** A station that gives an order can stand by for that order's own end, whatever it is: done, nothing found, refused, belayed, failed. A wait asked after the end is answered at once. The event "a sounding" stays as it is, bottom found. (Fault 126; the triage's case 2, a stand-by "until afloat" for a flood that could not float her, wants the same thing with an honest "this will not come".)

**3. A wake says why it comes and what has changed.** The first lines of every wake: the cause, and what is different since this station last looked (her head, her way, the work, the sails in sight, the words said to it), before the whole state. A callback that finds nothing changed says so in a line. Repeats are gathered. Each station's order keeps the game's answer in its record, not only the echo of its own words (the triage's cases 7 and 8 could not be settled for want of it).

**4. A floor of waking that a station cannot narrow below its ship's danger.** The owner's principle, a false-alarm wake is better than a slept-through event, made a rule of the door and not a habit asked of the model: land or a danger close aboard, a gun fired in sight or hearing, a signal read, a word said to the station by anyone standing before it, a change of the watch, and the ship not in hand always wake a station that is not the director, whatever it stood by for; the floor can be lowered only with a warning. A captain at far detail who turns in wakes rested like any other. (The owner's notes 15, 19, 42, 44 and 45; the triage's cases 1, 5 and 6. This is package 139, waking and telling, booked on 10 December, re-briefed on what parts 1 to 3 give it.)

**5. A standing word has a keeper and an age.** "Keep" is three different requests: make a correction once; attend to it and tell me; keep it, with leave to make small corrections by agreed means. The answer to each says who has it, what they may do, when the captain hears again and what ends it; a later order that conflicts takes it away and says so; and every reading of it carries when it was last looked at. One case first, `keep your station` on a consort, before "keep" becomes a general prefix. (Fault 125; the owner's note 26.)

**6. Readings that are true to the second and say their age.** A sail is "shaking" when it has shaken over a short span, not in one second (the owner's note 49; a model captain sailed a point and a half off her best for three hours on it). A reading that may be stale says how old it is ("in the boat" of a captain the log had landed). A log line does not promise what the ground cannot keep.

**7. A newly seated station is told the ship's present facts by the ship.** Who has the deck and by what leave, her head and way, the orders still binding, the work in hand, what is owed and when it will next be called. The journal carries what the station has learned and judged; it should not have to carry the ship.

**8. The doors themselves: slow play, and seating from the harbour.** The owner's two wants from the outside agent's door (at the gate on `claude/pkg-148-outside-door`): a model seated through the MCP door from the harbour's controls, for player and director alike; and a held call that lasts as long as a slow game needs. For the game's other MCP clients, by their own documentation as read on 17 December: the command-line client's limit on a tool call is about twenty-eight hours by default and can be set for one server; what would cut a long stand-by is a separate idle limit of thirty minutes on a local server, which is reset by the progress notes the bridge already sends and can be turned off; and that client can be started by another program as a single seat holding only the game's tools, with the player's own settings and tools left out. The desktop app documents no such setting. So the same harbour-launched seat can be offered for that client, built on the outside door's pattern once that door is merged, with a page in the guide for seating from a command line by hand (the owner's note 50). To be proved by a trial of a four-hour stand-by before it is promised.

## How it would be gated

By tests first, each taken from play, and by blind play only where judgement is the question.

- **One cast.** A watch for bottom stays quiet on no bottom; a watch on that cast gets exactly one end, also when it is asked just after the cast is done.
- **One frigate.** The second of the reviewer's action in which she is ordered to engage while clearing: no surface says casting has begun while it waits; fewer hands lengthen the estimate; held work does not count down; belaying says truly what remains.
- **One consort.** A cable out of her slot and inside the straggler's mile; the leader slows, is lost to sight, is raised again; a chase is ordered; the station is handed over and the game saved and loaded. Every reading tells slot, straggling, the age of the look and who may correct; a stale word never countermands the chase.
- **One schooner.** The Speedwell's night off the Lizard from the owner's save: the officer is woken by the land close aboard whatever it stood by for.
- **Then blind.** A fresh captain and a returning one, the same opening, one aid changed at a time; measured: from a change a person could perceive to its being told, from telling to deciding, from deciding to done; wakes that carried nothing; orders stuck.

## Order and size

1. **Parts 1 and 2 together, first:** one package, the stronger tier, since it sets the form the others speak in. It touches the work's runner, the readings, the orders' answers, the page and the sample, and it moves pinned lines of logs wherever an answer's words change: old beside new.
2. **Parts 3 and 4:** package 139, re-briefed. The small mends of the triage (the visitor's word, the far sleepers, land close aboard made notable) are its first lines and can go ahead of it in the small-mends package.
3. **Part 5** with package 143 (orders: the queue, "keep", the books); **part 6** partly in the small mends (the shaking), the rest with part 1.
4. **Part 7** with package 140 (one person across ships), which owns who a station is.
5. **Part 8** after the outside door is merged: small.

None of it is on the path of the owner's next gate (the view at the pilot's standard, a second coast's heights, the xebec, polacre and tartane); it is proposed for after that gate unless the owner would have part 1 begin beside it.

## Questions for the owner

1. **Before or after the gate?** The lead recommends parts 1 and 2 begin once the four builders now finishing are merged, beside the view's work, since every model the owner seats meanwhile is playing through the faults above.
2. **The bill of work (the owner's note 20):** should clearing for action still take every hand and hold all other work behind it, or should a signal, a cast of the lead and the guns' casting loose be worked beside it by the hands they need? The lead recommends: a job waits only for the hands, gear and deck it truly needs; clearing keeps its length; the reviewer's test (clear alone, beat then clear, clear then beat, on one ship) decides the rest.
3. **How a length of time is said:** in the deck's words and roughly ("the better part of an hour", "a few minutes yet"), never as a countdown. The lead recommends so.
4. **"Keep":** is `keep your station` the right first case, with the three meanings above, before "keep the sails trimmed" and "keep her on the beam"?
