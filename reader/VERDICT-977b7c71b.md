NOT YET on 977b7c71b3f421693dc76d6404c5ffd77c18be5c (package 90's closing papers). Two musts, both a few words in section 3 of the report. The player's guide holds nothing.
Player A, 2 January 2027. Played on the trunk a6d52d2ef, on which the papers stand. No model was seated.

MUST 1. THREE TRUTHS ARE SAID TO RUN, AND ARE NOT WRITTEN. The table gives 7-681 to 7-689 in `tests/test_tartane.py` and 7-720 to 7-725 in `tests/test_polacre.py`, and says "Each runs today in its ship's own test file under its number."
- 7-682 (the tartane a point nearer the wind), 7-686 (the tartane's gale) and 7-721 (the polacre a point nearer the wind) have no test. The heads of the two files say so: they "wait on A8". A8 is in, and they are still not written, and section 5 does not list them as left.
- The specification's entry gives the same two ranges as truths standing in those files.
- Mend: "7-681, 7-683 to 7-685, 7-687 to 7-689, 7-695" and "7-720, 7-722 to 7-725" in both papers, and the three named as not written.

MUST 2. TWO TRUTHS ARE SAID NOT TO BE WRITTEN, AND ARE ON THE TRUNK. "Of the xebec's nine, not written as truths: X3 ... which failed narrowly when she was built; X6".
- X3 is truth 7-1198, `test_truth_7_1198_before_the_wind_she_loses_more_of_her_best_than_the_brig`, in `tests/test_xebec.py`; it came with A8.
- X6 is truths 7-1194 and 7-1195, in the same file, not only in `tests/test_lateen_gale.py`.
- Mend: take X3 and X6 out of that sentence, and give the table a row for 7-1194 to 7-1198.

THE GUIDE, PLAYED (`reader/play/ch28*.py`), EACH AS IT SAYS
- The four files open by it. The *Liebre* tells her guns and her 113 people as the chapter does, and the *Angel de la Guarda* hers and her 71. The figures of all four agree with their files.
- Xebecs, 15 knots: by the wind 5.2 to 6.0 knots. The *Liebre* tacks in 7 and a half minutes and wears in 10; the trader takes 16 for either. `wear ship and leave the lateens` and `shift the foresail` do as said. `heave to` is refused in the chapter's own words. The *Liebre*'s sixteen sweeps give 2.25 knots in a calm; the trader has none.
- Polacres: tack and wear in 7 to 9 minutes in 10 and 15 knots; in 20 she misses stays and comes round by wearing. The trader heaves to in 16 minutes in 15 knots. The main topsail is lowered on the yard below in 73 to 83 seconds. Twelve sweeps in the navy's, none in the trader.

THE REPORT, CHECKED AND TRUE: the dates of the five merges (M7-CloseOut); A7 and A8 on the trunk as said; the other numbers of the table in the files named, except as above; none of the "never used" numbers in any test; all fifteen faults of section 5 open in the index, in the report's words. `test_polacre.py`, `test_xebec.py` and `test_shorten_sail_refusal.py`: the fast tier passed; the slow tests were not run.

LISTED, HOLDING NOTHING
- `28-the-ships.md`, the polacres' console line (`--heading 293`, 15 knots): begun so, with `set plain sail` and no course first, both polacres go astern at about a knot for over an hour. `steer west`, `tack ship` and `wear ship` do not help the navy's. `heave to` and then `fill away` frees her, and so does taking in the mizen. The brig and the frigate sail from the same line. `--heading 270` sails at once, and I would print that. The older lines for the tartane (293, 15 knots) and the *Diana* (tried at 15 knots, not at her line's 12) do the same: it is the trunk's fault and wants a number.
- The navy's polacre mans ten of her twelve sweeps when `sweep her` is given by the watch.
- The chapter says a polacre comes round "by gathering sternway" from a fresh breeze up; her log says "Missed stays and wore round".
- The table leaves out 7-1191 (the xebec's sweeps).

NOT PLAYED: the gale of chapter 9, the other fits, a scenario naming them by their words (read only, in `ships.py`), the older ships of the chapter.
