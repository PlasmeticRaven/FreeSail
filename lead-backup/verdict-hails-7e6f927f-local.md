FAIL

# The hails' first hash, 7e6f927f (read at 79d304fa against be8fab3c)

By the code and the pinned days. The rule itself and its ten minutes are sound. Two musts, both small, both with a mend tried; with them in, it would pass with findings.

## MUSTS

**M1. A game in which a hail was made before the director was seated is not the same when loaded. (run)**
The player hails the brig; a minute later a director is seated; the game is saved and replayed by its default road (the transcript).
- Trunk: the ship's log and the director's log the same, no word at the load.
- Stage: the replay tells the director of a hail made before it was seated. The director's log has a line the play had not, its first turn carries a word it never had, and the loader says "One station's notes differ from the play's". With another captain hailing (two far ships, the director seated 400 seconds on), the ship's own log digest parts as well.
- By the acts the same save is right.

Why: `director.seated()` hands back a station that a replay has restored but not yet started. The trunk has the same hole for `ask <a person nobody holds>` (run: it parts there too); this change widens it to every hail to a ship nobody holds.
Least mend, tried: `seated` in freesail/agents/director.py gives None where `getattr(held, "started", True)` is false. The hail and the ask then both replay alike. It wants a test: hail, seat, save, both roads.

**M2. In the boat home a visiting captain's ship is silent, and the director may speak for a captain a model holds. (run)**
A model's captain of the Nancy visits the frigate and comes back. His station stays a visitor's until he stands on his own deck (about seven minutes in the scene). The player hails the Nancy while he is in the boat home:
- his ship makes no answer. The trunk's answers by her book, so this hail is lost by this change;
- the director is woken with "the Nancy, whose captain nobody holds", and `say as the captain of the Nancy: "Good day."` is Done.

Aboard the frigate both are right, so 7e6f927f mended the visit and not the way home.
Why: `hail.gone_visiting` answers None for a man in a boat.
Least mend, tried: there, for a man not aboard, ask `harness_of(root, man) or seat_of_person(root, man)` (each gives a pair) and return him where the second of it is `visiting`. All three stages of the trip are then right. It wants a test in the boat home.

tests/test_hails.py passes with both mends in (91 of 91). No other file was run on them.

## SHOULDS

**S1. Wordings read the wrong way round. (run)** "out of hailing distance" is taken as "a sail within hail"; "out of hail" and "beyond hail" as "a hail"; so are "a hail unanswered" and "a hail goes unanswered". The trunk refused them all. A station refused is told so; one misread sleeps for the wrong event, though the answer does say what it stands by for. Least mend: refuse `out of`, `beyond`, `unanswered` and `refused` as `no hail` is refused.

**S2. The ten minutes' renewal has no test. (planted)** With `told[key] = now` kept only the first time, all 91 tests pass, and after the first ten minutes every hail of a talkative captain would wake the director. The test stops at the first hail of the new talk. Least mend: one more hail after it, which must not wake.

## MAYS

- "I am spoken to", "word is spoken", "the officer has spoken" are taken as "a hail" (run). Harmless as far as I see, since a word wakes a station in any case. "a signal or a hail", "if hailed" and "a hail heard or answered" are still refused (run).
- A paused director's waiting word has no bound: 150 hails gave one word of 60,000 characters (run). It is the older habit of every waiting word (`add_word`).
- A ship's captain in the boat OUT: his ship is silent, on trunk and stage alike (run). Older than this hash.

## THE SIX QUESTIONS

**1. "No pinned day moves": borne out where I ran it.** 1,035 tests run on both trees, slow ones with them, every line of every log they wrote hashed (some 78,000 lines). No failure on either. One hash differed, and it is my own temporary folder's name in the line.

- Run whole on both: far_hail, signals, between_hulls, visitor_name, aboard_another, captive, far_action, far_last_list, flags, mends_120, mends_75, brains, friend_and_foe_136, world_orders, knowledge, wardroom_doors, director, officer, replay, crews, squadrons, agents, facade_readers, lookout, sail_by_name, sail_keys_ours, consort_leaving_saved, standing, stand_by_words_and_action_flow, grammar_book.
- Run in part, cut by my time limit or stopped by me: replies_placed (17 tests), trials_144 (12), observer (16).
- **Not compared:** regatta (begun on the stage only), captain_trials, prizes, checkpoint, weigh_signals_checkpoint, boarding_checkpoint, known_truths, ports, sail_keys_pairs, sail_keys_named, sail_keys_orders, practice_lookout, people, mcp_server, agent_api, primer and the rest of the suite.
- Read only: no shipped scenario, captain's book or situation has a standing order `at a hail`, `at hailed` or `at a sail spoken`. Scenarios themselves were not played.

**2. conftest and runtime.**
- tests/conftest.py (+5): marks three tests of test_hails.py as slow. It touches no other test (read).
- standing/runtime.py (+4): in `tick()`, an `at` order no longer matches a `hail.made`. The other half is in signal_readings: `at a hail` now also matches `sail.spoke`. Neither reaches an order that does not speak of a hail (read).
- b074ef51 changes `_fire`, some 150 lines lower. The four lines stand before the call to it; the two do not meet. A trial merge of 79d304fa with b074ef51 is clean (run); the merged tree was not played.

**3. Who else asks whether she is held.** `model_holds_her` is asked by the hail and the hail of doubt; the second half by the director's telling and `say as`. Nothing else asks either: the officer's leave, the reports, the captain's own `commands` and the prize read the old marks or the stations, unchanged (read).
- While he is away his ship is NOT the game's to handle: the mark `seated` stays, no stand-in takes her, and her rules captain does not command. In the scene she could not lie to, came round by herself and drifted out of hail. Trunk and stage the same (run).
- Home again, his own station is the same one, held by the same model, and no longer a visitor's (run).
- Wrong only in the boat home: M2.

**4. The ten minutes.** Kept on the director's station (`hails_told`, by the pair of ships), and in the checkpoint.
- Saved with a hail kept inside the ten minutes: the checkpoint, the transcript and the acts each give the same logs, times and waiting hails (run). The checkpoint goes on alike through the end of the ten minutes; a later save replays alike by both roads. The same with the Nancy's captain held by a model, with him visiting, and with the director stood down (run).
- The exception is M1.
- Growth: `heard` is bounded in practice, since a hail past the ten minutes wakes and empties it. 150 hails in five minutes left 36 waiting (run). For a paused director see the mays. `hails_told` keeps one number for each pair of ships.

**5. Rules taken out, one at a time.** Seven, against test_hails.py:

| Taken out | Told of |
|---|---|
| `gone_visiting` in `model_holds_her` (7e6f927f) | yes |
| the visiting part of `captain_not_the_directors` (7e6f927f) | yes |
| the player's own ship wakes inside the ten minutes | yes |
| a hail joins a word that waits | yes |
| her own hail fires no standing order | yes |
| a paused station answers by the book | yes |
| the ten minutes begin again at each waking | **no** (S2) |

**6. Unearned words: none found.** The true names go to the director alone. On our deck she is "a merchant brig", as the lookout has her, though the director named the Nancy; the officer's turns held no "Nancy" until she gave the name in her answer (run). Where the lookout has no name for her, the line falls back to her true rig ("The brig, within hail"): the trunk's older habit for a hail heard, now reached by `say as` too (run, with the lookout's name taken away; no real fog was played).

## NOT CHECKED

The files named above; hails from boats, derelicts, prizes, or ships whose captain is dead or a prisoner; the player's seat, rather than a model, as the visiting captain; an observed world with no lookout, where I read that `ships.spoke` returns before the director is told; the second hash; play by the owner's case, which is another reader's.

No agent program or model was started; every station was a stand-in. Nothing was changed in the stage. The partial copy (package and tests only) is removed; scripts and logs are beside this file.
