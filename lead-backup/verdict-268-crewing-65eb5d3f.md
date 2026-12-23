PASS WITH FINDINGS

Commit 65eb5d3f, code side, against its parent e09eddae. No MUST. The line is right, and it mends more than it says.

## Findings

**SHOULD 1. "Every ship's place is the same" is true of the owner's fifteen minutes, not of the change.** In a biscay-north game of mine (seed 7, three ships crewed, trade on, 900 ticks) one crewed ship ended elsewhere, and in another state (`investigating a stranger` old, `on passage` new). The player's own log moved too: she hailed the player at tick 660 old, 600 new.
- Why: each hull has her own `Rng`. The phantom sail took one draw from her `sail` stream (`Lookout._judge`), so her later guesses at sails' distances shift. Captains act on those guesses (`estimate_m` in `captains.py`), so it is not confined to the lookout.
- Proved: with the commit and one `sail` draw burned at her adoption, all ships' places and the player's log equal the parent's exactly.
- No action on the code; correct the words in entry 268.

**SHOULD 2. A second leak is mended and unrecorded: false news in the real ports.** The temporary World shares the real `ports`. Its trade commissioned frigates at Lorient, and `regimes.commission` wrote them into the real port's `news`. Same game: four frigates commissioning at Lorient on the parent, one (the real one) on the commit. The pilot tells this news. Record it. A parent's checkpoint keeps its false lines when loaded; I would leave that.

**SHOULD 3 (not this commit's; a new carried fault). The temporary World still copies the scenario's `things:`.** With one sealed packet in the scenario and one ship crewed, the game holds two: the captain's, and `sealed_packet_2` kept by the crewed brig's master. `_crew_scenario` clears `people`, `papers` and `cargo` but not `things`. The shipped `dispatches-falmouth.yaml` has both `things:` and trade on; I did not play it. `director` is also not cleared; I did not follow its effect.

**MAY 4.** The test could also assert that no port's `news` grows and that her first look hails no `business-` sail.

**MAY 5.** The remaining time is mostly re-reading YAML (below); a cache of parsed files is the next saving.

## The seven questions

1. **Nothing she needs is lost.** `business` is a shared field: `hull.business` reads the one World's, before and after. The readers outside `business.py` (rumour, `convoy:`, the fisherman's landing) test for None. Nothing reads `scenario.business` after a World is made. Intent, nation, ports and brain come from the vessel and the parent. (Read, not run.)
2. **The real trade is untouched.** Channel-west, trade on, six ships crewed: at ticks 61 and 900 the 29 vessels, the 22 drawn trade records, ports, persons and all logs are the same. In four more channel games (seeds 1 to 4, two at density 3) vessels and the player's streams are the same. In biscay only the one crewed ship moved.
3. **Phantom hail reproduced** in all five of those games on the parent, for example "Sail ho! A sail right ahead, bearing NE by N, distant three leagues", then "out of sight" a minute later. None on the commit. Phantom ids (`business-12`) are also real ships' ids, so the old lookout could count a real sail as already hailed: in two games the commit hails a real one the parent passed over. No stream of the player's hull differs in any run. Besides `sail`, a crewed hull's own unused `business` stream differs, and `reckoning` in the ship that sailed otherwise.
   With no phantom, a captain promoted while investigating has "No sail in sight to make out" refused at her first tick. The parent does the same when no phantom is in sight.
4. **Saves.** Parent's save, commit's loader: the checkpoint is said to be "written by another build" and goes on under this build's rules. From the journal it says another build wrote it and that the replay parted between ticks 0 and 61, in S2's log. No replay is promised. Commit's own save: checkpoint and journal replay both give the same logs, places, news and streams, at the save and 300 ticks on.
5. **The test** fails on the parent's code (a second `Business`, of a `CrewedWorld`) and passes on the commit. It counts `Business.start`, not time.
6. **Pins: none found that moves.** I traced which tests crew a ship with trade on, outside the builder's twelve files. Eighteen did; all 18 pass, slow ones in (known_truths 8, observer 6, prize_scenarios 2, squadrons 1, weigh_signals_checkpoint 1).
7. **Time**, six ships crewed at once, the two ticks of crewing: 59.4 s old, 9.9 s new, on a loaded machine. A later run of the new took 7.6 s, 4.4 s of it parsing YAML: ship files 2.8 s (19 reads), signal books 0.5, tides 0.4, nations 0.4.

## Not checked

- A wider selection (156 test functions naming trade or a trade scenario) was stopped by my 40-minute limit at about 82%, with no failure shown. So a test outside my selection could still crew with trade on; the cloud's whole run is the cover.
- The twelve files were not run again, except the new test.
- The owner's squadron scenario was not to hand; the 80.4 and 12.0 s are the builder's.
- Tests in subprocesses are not seen by my trace. No browser, no model, no Windows.
