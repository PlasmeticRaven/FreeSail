# The reader's twentieth verdict: staying below, and the berth (1aa389dcc)

Read and run on the stage f98edf2c (tree 6c107f6c), beside 7afeecb5, the trunk under it. OBSERVED unless I say READ or INFERRED. No real agent program was started.

| | verdict | |
|---|---|---|
| cb040e608, one place, and staying below after writing | **PASS WITH FINDINGS** | one should |
| 07af31064, the sleep | **FAIL as it stands** | three musts |

The musts were sent early. Each is about waking.

## MUST

**M1. In play: a person who sleeps and is called is not woken, and the first order is now refused.** A player at the prompt says `sleep`. Ten minutes later land is close ahead:

| | at 7afeecb5 | here |
|---|---|---|
| the log | "Mr Pearce sends for the captain: land close ahead!" | the same |
| ten minutes on | still asleep | still asleep |
| the player's order "wear ship" | wakes the captain, and is carried out | wakes the captain, and is **refused**: "You are in the cabin; go on deck" |

A *model* captain who is called is awake and on the quarterdeck within seconds. The player is not, in the frigate or the schooner. The game's own words promise otherwise: `sleep` answers "and so does an urgent line" (`needs.py:649`), and the primer's chapter 19 now says that a man who is called "goes back at once where he turned in from". That nothing wakes the player is old; that it costs an order in danger is new. A person at the officer's seat is not woken by an urgent line either.

*Least mend:* the call's line wakes the person it is for, and carries them up.

**M2. In a save: a model that woke rested is woken again after the load.** This is on the road by the stations' acts, which is the one another build's save takes (`replay.py:211`). Saved 34 seconds after the waking, and an hour and a half after it:

| loaded by | the next minute |
|---|---|
| checkpoint, or transcript | as it was played |
| acts | "[officer of the watch] You woke, rested; the officer of the watch is sampled again." a second time, and the stand-by ("four hours") is cut short. It is another game from there |

At 7afeecb5 all the roads agree. Cause (READ): now that the replay puts the sleeper to bed, his needs wake him in it and set `_stand_by_due` (`harness.py:4732`). Nothing takes it until the load is done.

*Least mend:* clear what the replay left due when the station is handed over.

**M3. In older saves, by replay: who slept gives the next orders from below, and they are lost.** Saves made at 7afeecb5:

| played there | replayed here |
|---|---|
| a player: `sleep`, then "wear ship", "steer west": both carried out | both refused, "You are in the cabin" |
| a model captain woke rested, then "set the jib", "steer west": both carried out | both refused |

So "absent, it reads as called, as every waking was" does not hold for a rested waking, or for a player's. In the replay the needs wake the person first, and as not called.

- *What the loader says:* in both cases, that the replay parted, and where. Where no order follows, the person is simply in another place than was played, and it says nothing.
- *The owner's own saves.* I replayed two on both builds. Both are from before the log was marked, so the loader cannot tell that anything differs, and says so in general words.
  - `freesail-seed7-tick138464`: the log is the same, but **Mr Pearce, whose station a model holds, opens in the gunroom; on the trunk he is on the quarterdeck.** Nothing says so, and his first order of the deck would be refused.
  - `freesail-seed7-tick80824`: another log (981c7431a5a8; on the trunk aea08e46307e). No order was lost: the owner said "come on deck" after waking.
  - By count, that is the owner's habit in the five kept games with a `sleep` in them. The only orders between a sleep and the deck that might be lost are two of "take a fix", in the lugger's; I did not replay that one.

*Least mend:* in the replay of a save from a build before this one, every waking carries up, as it did.

## SHOULD

**S1. Aboard a small vessel the captain is not told that the writing is done.** "Mr Travers is done with the writing." is there in the log, but does not reach the captain, who is in the cabin. In the frigate it does. The line's place is given as "below", which is no room, so it is heard on deck alone (`reckoning.py:4199` gives the reckoning's record; `people.py:1757` gives the person's, with the room). *Least mend:* the person's own record there.

## MAY

1. The replay of an older save in which a small vessel's captain wrote, or was below at noon, also comes to another log, by the changed line. The loader says so where the save is marked. It should be named in the notes.
2. `Agent.called_up` is read by the replay, and no test fails when it is not (below). For a rested waking it is never come to, since the needs wake the person first: that is M3's cause. M3's mend will want it tested.

## What you asked

**1. One place.** I found no reader left of the master's second place that decides anything but his own work. The reading `the master`, `where is`, the standing orders' "is on deck" and the people's list all go by the room now. `master.place` is still written for a master nobody plays, and two tests ask for it. The noon sight, the day's work, the time sight and the lunar go on as before; a played captain is left where they are. They can come up in the middle of the sight or the day's work, and could not before.

**2. The checkpoint and the replay.** Seven games made on this build, saved at three moments each (asleep; writing; at the sight; just called; woken): the same digest and the same place for every person by all three roads, at the load. After thirty minutes more, the same too, but for M2. An older checkpoint without `called_up` loads, and reads as called. Whether a pinned day or a known truth moves: none in what I ran; I did not run them all.

**3. Who hears what.** I put 125 kinds of line to a captain in the cabin, of the schooner and of the frigate: heard, reported and missed are the same in both. An urgent line of the deck reaches them as a call. The urgent kinds that did not are three of letters and the boat's report. Before, aboard a small vessel after the writing or noon, the captain heard all of it as if on deck. Where a *model* holds the officer's station, the rules send nobody (as in any ship): a small vessel's captain below now depends on that model.

**4. A model below.** Asleep below, a captain is woken by an urgent line's call and by a word, and is carried up. An officer is woken by a word. An urgent line of a made-up kind did not wake the officer, here or before. Harness.md agrees with the code for models.

**5. The changed tests.** `test_letters`: the added "go on deck" is right. `test_people` and the known truth hold the new waking. Nothing they protected is let go. The three musts are not held by any test. The 31 failures: the names were not given to me, and the fast tier was too slow here to run whole; the files I ran are below, and all pass.

**6. What it changes unsaid.** M1, M2, M3 and S1. No consent word is touched.

## Planted faults, in copies

Ten planted, seven caught, by the tests of `test_stays_below`, `test_people`, `test_letters` and `test_reckoning` that bear on it (45).

| planted | |
|---|---|
| noon moves a played person | caught |
| the replay leaves the sleeper on deck | caught |
| a rested waking carries up | caught |
| a small vessel's captain may not leave the writing | caught |
| the master's place by the reckoning's old record | caught |
| the reading `the master` by the old record | caught |
| a master sent to the cabin is not brought up for noon | caught |
| the replay takes every waking for a call (`acts.py:408`) | **not caught** |
| a model's own word is not marked as no call (`harness.py:4885`) | **not caught** |
| the reckoning brings its own record on deck when a writing is done | not caught, and I saw no harm: the room is what is read |

## Tests run on the stage

Eighteen files, whole, with the slow ones: `test_stays_below`, `test_letters`, `test_people`, `test_wardroom`, `test_wardroom_doors`, `test_reckoning`, `test_longitude`, `test_knowledge`, `test_replay`, `test_pins`, `test_health`, `test_company_moved`, `test_harness_instruments`, `test_checkpoint`, `test_captain`, `test_sights`, `test_scenarios`, `test_consent`: **457 passed**, none failed. Python 3.13.

## Not checked

- The known truths, the captains' trials, the browser, and the rest of the fast tier.
- The longest kept save (27 sleeps, and models that slept below): I counted its orders and did not replay it. A third, tick120942, I had begun on the stage and did not wait for.
- What a player sees on the page at a call; I asked the game, not the page.
- A prisoner, or a hurt master, at noon: the master hurt in the cockpit is on the quarterdeck after it, as he read before.
