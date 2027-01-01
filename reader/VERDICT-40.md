# Verdict 40: a ship's own sweeps (package 90, A7), at d2733a6c5: NOT YET, for one must

Base for "old": 22c1b558a. OBSERVED means I ran it and saw it; INFERRED means read from the code.

## The must

**A captain who comes to anchor at her sweeps never lays them in, and she is pulled round and round her anchor for as long as she lies.** OBSERVED.
The King's brig as she usually comes, under her captain's rules, bound for Falmouth, wind east 2.5 knots, 06:00, from a mile south of the outer road. She anchors at 41 minutes and her captain is "in port". For the next eight hours and twenty minutes, when I stopped her, 24 men give way, relieved at the bells, and she goes about her anchor at a knot or so, heading every way. It is not one wind's: of the eight games I ran with the brig from that place, two came to anchor (wind east, and wind west at 13:00), and both went on pulling till I stopped them. The report says the captain "lays them in when a breeze comes"; the code's own words are "or he wants them no more".

- Cause: `captains.py`, `_work`, calls `_sweeps` only outside "at anchor", "in port" and "in distress", so its "not wanted" branch is never reached there.
- Tried roughly: that one call moved out of the `if` (`sweeps-40/mend-rough.diff`). The order comes at 42 minutes, the sweeps are in at 43, and she lies quiet. OBSERVED on that one game, to three hours; no test was run on it.
- It wants a test that brings a captain to anchor from her sweeps.

## The four things asked

**1. The law and its figures: passed.** One law, the boats', with men_each men's pull and power. OBSERVED, all sweeps manned, fresh and at three hours, in knots: xebec 2.41 and 1.73, brig 2.52 and 1.86, cutter 2.37 and 1.69, lugger 2.44 and 1.77, privateer schooner 2.00 and 1.41, *Prince de Neufchatel* 2.71 and 2.07, *Diana* 2.10 and 1.48, polacre of war 2.45 and 1.78, guarda-costa 2.52 and 1.86, frigate by choice 2.34 and 1.66. They are the report's.
Against the sources it quotes, none is beyond them: our brig with five men a sweep makes 2.99 beside Smyth's "3 knots or more"; the *Diana* at two hours 1.62 beside the *Bittern*'s 1.7 over 36 hours; all are far below Forfait's 4.5.
Against a head wind with no sail set, after an hour: in 3 knots they keep 1.1 to 2.0 knots; in 8 knots from about 1.0 (brig) down to a little sternway (*Diana*); in 14 every one goes astern. That is reasonable.

**2. The table: passed.** Eleven ships, each row with its source, and a judgement called one. Checked here at the page: Steel's ROW PORTS (frigates, "one between each port in midships"), and the notes of ZAZ4491 (eight a side), ZAZ6381 (four a side) and ZAZ6177 (eleven a side). James, the *Naval Chronicle*, Chapelle, Smyth, Willaumez and Röding are not in the repository, and I did not see them.

**3. The pins that moved: every one passed, by name.** I read each old beside new. Each still holds what it held, and each move is the sweeps' own.
`test_sweeps` (the forms of the two orders; the xebec; the ten other ships), `test_agents` (116 to 118), `test_held_work` (27 to 29), `test_probes_90` (eleven files, still an exact set), `test_harbour` (the cutter's fits, both places), `test_ships_in_sight` (the served fields), `test_hull_brig`, `test_hull_cutter` and `test_hull_frigate` (the sweeps taken out and named, all else still equal to git), `test_bill_marines_and_flag`, `test_diana` (118, 90 and 28), `test_hands` (its three tables), `test_settee`, `test_older_checkpoints`, `test_checkpoint` (the fifth line said word for word), `test_polacre` (29 and 1 short).
The boats' files' moves in the same diff are the ships session's, and I did not judge them.

**4. The four truths: passed.** 7-1188 to 7-1191 run and hold, and each says what it tests.

**What ran:** the four truths (4 passed); the sixteen files named above and in the brief, fast tier, no failure and one expected failure; not the slow tier, so not the harbour's browser test.
**Saves:** six games (sweeps pulled, half out, half in, at quarters, by choice, without by choice) saved and opened by checkpoint and by acts: the same log, and the same forty minutes after. OBSERVED.
**Near land:** 32 games of ten hours (xebec and cutter) and 16 of up to six hours (xebec and brig), captains bound for Falmouth in 2.5 knots: none aground with the sweeps. On the base, without them, I ran ten of the same 32 before I stopped it, and five went aground (two cutters, three xebecs, all begun at 06:00): the sweeps mend that here, and the trunk has it still. OBSERVED.

## Shoulds and edges, a line each

- "By the captain, in port: **ining sweeps** (they are not wanted)": the captain's line for `in sweeps` has no proper form. OBSERVED with the rough mend; by the code the same words come when a breeze gets up.
- A captain's brig pulled eight of her sixteen sweeps all day: the watch was making sail when they were got out, and nobody fills them afterwards. OBSERVED. The cutter likewise, four of eight.
- "All hands are called where the watch is too few" is not so of the cutter and the lugger: "Only 15 hands … there are no more on deck", six of eight and fourteen of eighteen manned, and nobody called. OBSERVED.
- A player's ship goes on pulling when she anchors or heaves to, and `sweep her` is taken at anchor with no word said. OBSERVED. A word would do.
- Another ship's sweeps are served to the view, their number and how many are manned, at any range she is seen (INFERRED). A boat's oars were ruled to stop at 1,500 metres.
- A far ship goes straight to windward in 3 knots of wind at her calm's pace: the brig 2.03, where sailed near she makes 1.97 after an hour; the privateer schooner 1.55 against 1.10.
- "*Naval Chronicle* XVII, 1804": volumes XV and XVI are given as 1806, so the year or the volume wants a look (INFERRED).
