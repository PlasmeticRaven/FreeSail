FAIL

# The hails named again (9760484f, stage b9e61443): the delta

One must, small, its mend tried. The two old musts are closed and no pinned day moves in anything I ran.

## Must

**M3. A visiting captain who stands down aboard the other ship leaves his own ship silent to a hail, with nobody holding her. TRIED.**
Scene: a model's captain of the Nancy goes aboard the frigate and his station stands down there; the player hails the Nancy.
- Trunk and 7e6f927f: she answers by her book. Tip: no answer. The director is told "whose captain nobody holds" in the same moment.
- Cause: `gone_visiting` in `freesail/world/hail.py` needs a seat that is not released, while the captain's mark `seated` stays true after the stand-down, so `model_holds_her` says a model holds her.
- Least mend: in `model_holds_her`, for a captain who is away, call her held only where `harness_of` or `seat_of_person` finds him a seat and that seat is not `visiting`. The change I tried is `revhails3/m3.mend.diff`. With it she answers; boat out, aboard and boat home are as they were; `tests/test_hails.py` passes 105 of 105.
- It wants a test: visitor stood down, his ship hailed. The suite does not see the fault today.

## The old musts: both closed (TRIED)

- **M1 closed.** A hail, or `ask the surgeon`, before the director sat: the ship's log, the director's log and the turns are the same by checkpoint and by transcript; the logs are the same by acts. Also the same by transcript and acts, at the save and at a later save: a director seated 400 s late, talk inside ten minutes, a stand-by for hails, a held captain, a visiting captain, a director stood down.
- **M2 closed.** Aboard the frigate and in the boat home, his ship answers by her book, the director is not woken, and `say as` is refused by the rule of reach. In the boat out she is silent, as on the trunk. Home again, his own station has her. Saves taken aboard, in the boat home and at home load the same by all three roads.

## Should

**S1 is closed for the wordings it named, but is still too narrow. TRIED** (578 phrases, the director's and an officer's station, three trees).
These are accepted at the tip and read as their opposite; the trunk refused them all:
- "nobody answers our hail", "a hail that nobody answers", "a hail nobody answers", "none answers our hail": read as "a hail answered". The code's own comment names one of them as a case to refuse.
- "nothing within hail", "more than hailing distance": read as "a sail within hail".
- "further than hail", "farther than hail", "a hail unreturned / declined / denied / withheld / missed", "the hail dies away / fades / finishes / has passed": read as "a hail".

Least mend (READ, not tried): add to `_NO_HAIL` nobody, none, nothing, more/further/farther than, unreturned, declin-, deni-, miss-, withheld, dies, fades, finish-, passed.

**S2 closed. TRIED.** With `told[key] = now` turned to `told.setdefault(key, now)`, `tests/test_hails.py` has 2 failed and 103 passed: `test_three_hails_of_one_talk...` and `test_the_hails_of_a_turn_are_in_the_order...`.

## Every wording whose reading changed

- **7e6f927f to tip:** every one that changed became refused, as on the trunk. They are the wordings with: out of hail / hailing distance / hail range / earshot; beyond hail; clear of hail; leaves, left, loses or opens hail; unanswered, unheard, lost, refused, ignored; fails or refuses to answer; hails end, over, done, stop, cease; end of the hail; too far to hail. The full list: `python3 revhails3/wd.py`, from `w.old.json`, `w.stage.json` and `w.trunk.json`.
- **Trunk to tip, wordings the trunk accepted:** the director's "hailed" and "until hailed" now mean any hail (as ruled). "the enemy is hailed / is spoken" is now "a hail" and "the enemy is within hail" is now "a sail within hail"; on the trunk these were text conditions that could never come true, so this is better. "the enemy is out of hail" is still such a dead condition.
- **Trunk to tip, wordings the trunk refused:** the plain hail wordings are accepted, as in the last reading, and so are the opposites under Should.

## May

1. **S1's refusal is a little too wide. TRIED.** Plain hails are refused for one word in them: "a far ship hails", "a ship far off hails", "the left column hails us", "a ship to the left hails", "a ship past the point hails us", "the lost brig hails", "a hail from the left", "a hail about the lost boat", "a hail in the silence", "hailed from outside the harbour", "a far ship is within hail". The station is told, and the trunk refused them too.
2. "I am spoken to" and "word is spoken" are still read as "a hail". Unchanged. TRIED.
3. **Older, the trunk alike. TRIED.** The player sits at the director's seat first and a model is seated there after, the seat never left: loading by transcript raises "The station of the director is stationed; the player is not seated where a model is". Checkpoint and acts are right. The report's 7.1 gives this case as a reason for its mend, and it still does not load.
4. Older, the trunk alike: after the stand-down in M3 the mark `seated` stays true, so nobody commands his ship.

## Do pinned days move? No, in what was run (TRIED)

1,062 tests run on both trees, 71,510 log lines. One log differs, by the name of my temporary folder in a line (`test_standing.py::test_server_driver_reads_a_file_and_answers_the_book`).

- Files compared, all their tests: world_orders, signals, agents, between_hulls, director, brains, captive, facade_readers, officer, friend_and_foe_136, aboard_another, stand_by_words_and_action_flow, visitor_name, squadrons, crews, far_hail, standing, wardroom_doors, knowledge. Added this time: mcp_server, agent_api, weigh_signals_checkpoint, boarding_checkpoint, checkpoint, prizes, regatta.
- replies_placed: whole on the stage (37 passed), 18 of its tests compared.
- One failure in passing: `test_knowledge.py::test_the_filters_cost_measured_with_three_stations_seated`, a measure of pace, failed once on the stage under load, with an identical log. Run again three times on each tree it passed all six.
- The trunk side was a partial copy of be8fab3c, since the repository's own folder had moved on. One mcp_server test failed there only because the copy lacks `.mcp.json`; in the real trunk it passes with the same log.

The other questions, where the delta touches them: no word reached a station that had not earned it in the scenes I ran; the director alone is told where the captain is. READ only: `sail.spoke` left out of the `at` match, the other readers of holders changed by `awaited`, `hails_heard` cleared at each waking hail, conftest's added slow marks.

## The four files the builder did not run (TRIED, on the stage, slow tests in)

test_standing 249, test_director_limits 33, test_world_orders 28, test_primer 1,139 (in two runs, the first cut by my time limit): all passed. Also test_hails 105 and test_seated_later 12.

## Not checked

- Pinned days at the tip in: replay, far_action, far_last_list, flags, mends_120, mends_75, lookout, sail_by_name, sail_keys_*, consort_leaving_saved, trials_144, observer, grammar_book (compared at 7e6f927f only).
- Pinned days at any hash in: captain_trials, known_truths, ports, people, practice_lookout and the rest of the suite.
- director_limits, primer, hails and seated_later ran on the stage only, with no comparison of logs.
- The stage against the trunk as it stands now (it has moved on past be8fab3c) or with other branches merged.
- The player's own seat as the visiting captain; real fog; a day played through; any real model at a station.
- The wider wording mend under Should.
