PASS WITH FINDINGS. The three new pieces are sound: the dragging order's mend, her moved pins and the merges. There is no MUST; the gale finding is real, new with the follow-up, and mostly the captain's rules' to mend.

Read on the stage fb7c563f (f1a6e813 on the trunk 3bf472cd), beside worktrees of 2484df4a, 9528fc1f, 3bf472cd and f1a6e813. Python 3.11.18, Linux.

## In plain words

- A ship whose anchor drags is told what to do. Until she is told the anchor holds again, each of those orders is now begun in one second. Before, it could wait nine minutes and be dropped.
- A ship given none of those orders behaves exactly as she did before the mend, whether she drags or not. A game saved in the middle goes on the same.
- The changed test sentences are right. Each says what the game now says, and the new tests check more than the old: that she is really sailing ahead.
- The merges lost nothing. None was settled by hand.
- In the gale the game's own captain now puts her ashore on three days of five. Before the follow-up, no day of the five ended ashore, but she drifted backwards for 7 to 18 hours of each.
- A player could have saved her each time with orders the game had named, above all `wear ship`. But `put her about`, near the land, chooses the turn she cannot make and says wearing "would lose the ground". There it was wearing that saved her.

## MUST

None.

## SHOULD

**S1. `put her about` near a lee shore tacks a xebec under her fore lateen alone, with a reason that is untrue of her.** OBSERVED.
- The King's xebec, truth 7-778's gale day, wind W 35 kn, seed 4, fore lateen alone.
- At 43440 s a player gives `put her about`. Said: "Put about: tacking, the Bizzies 2 miles under her lee, where wearing would lose the ground."
- She misses stays at 43493 and, no further order given, is aground at 44681.
- From the same second:

| Order | Outcome | Most ground lost to leeward |
|---|---|---|
| `put her about` | aground in 21 minutes | not measured |
| `tack ship` | aground in 21 minutes | 1,626 m |
| `leave the lateens in stays`, then `tack ship` | aground within the hour | not measured |
| `wear ship` | clear for the four hours sailed | 1,072 m |

- The tack's warning also promises too much: "she is slow to come round; 'leave the lateens in stays' ... brings her round as often and sooner". Under that one sail she missed every tack begun on the five gale days, eight of eight, in 28 to 39 kn.
- She is not left with nothing said: "She fell off on the larboard tack, to try again or to wear." So this is not a MUST.
- The rule is `put_about_choice` in `freesail/orders/navigation.py`, the trunk's, unchanged by this package. The follow-up brings her to it by leaving her fore lateen her last sail (INFERRED).
- Least mend: in `put_about_choice`, before the two "would lose the ground" returns, choose `wear ship` for a ship of whole lateens with no sail set abaft her foremost mast, and give that as the reason.

**S2. The rules-based captain has no rule for a ship that cannot lie to.** OBSERVED; the count is under point 4.
- `heave to` is refused 3 to 14 times a day, and each refusal names `scud`. The captain never gives it, and carries on towards the land.
- Least mend, in the captain's rules: `heave to` refused, give what the refusal names; and on a lee shore wear once she has missed stays.
- It is the lead's to place, and not a reason to hold the merge.

## MAY

- **M1. The new test covers one ship and one order** (the frigate, `veer cable`). All three orders pass through the same line, so one is enough to catch the old fault. A second case with `let go the small bower` would guard the set.
- **M2. `veer cable` given in the gap makes the anchor come home further than doing nothing,** because she is already holding. Best bower from where it was let go, 90 minutes on, nothing given and then veered: the frigate in 26 kn 109 and 179 m; the merchant xebec in 24 kn 54 and 87 m; the topsail schooner in 24 kn, seed 3, 53 and 68 m. She holds again each time. The other two orders cost nothing. OBSERVED. No mend asked.
- **M3. "Put about: wearing" was said, and she tacked.** Seed 4, 44581 s. A `tack ship` from the captain's book had waited since 44461 behind the sheet's trim, and was begun first at 44628. It missed stays, and the wear was begun at 44894, twelve seconds after she struck. OBSERVED. Least mend: a wear ordered belays a tack still waiting.

## The pins

The value named under each is the follow-up commit that moved it, found by the commit that brought the words in.

| Pin | | Why it moved, and what I saw on 2484df4a and on the stage |
|---|---|---|
| 7-1020 and 7-1021, both files: what comes in | **PASSED** | 8d5a60f08: the sail she bears away under stays while any stands abaft it. Old: main, then fore; left under her mizen going astern at 1.1 to 1.2 kn. New: main, then mizen; under her fore, 107 and 113° off, 7.1 and 7.2 kn ahead. |
| the same: the refusal at her last lateen | **PASSED** | 8d5a60f08 (the fore) and d52330914 (`scud` named). Each order named was given and serves. On the old tree `scud` was answered "Scudding before it" with her 61 and 80° off, going astern. |
| the same: after the first shift | **PASSED** | 8d5a60f08. The shift takes 1,005 and 995 s (944 and 945). She is already 160 and 174° off, so `scud` is rightly not named. |
| the same: nothing set | **PASSED** | d52330914. `scud`, given next, runs her 165° off at 6.6 kn under bare poles. |
| `CARRIES_SWEEPS`, the King's | **PASSED** | d52330914. Said word for word by `out sweeps`. The sixteen and the three men are still held. |
| the wear given up, both files | **PASSED** | b007d62f2. The old line named `box her off`, which she is refused on both trees. The tartanes' line is held as before, and the two xebecs are now named in the set. |

- **Nothing the old pins protected is lost.** The order of the reduction, every refusal's full text and the carrying out of the named orders are still asserted. Added: her head and her way at three places, and `test_scud_named_at_her_last_lateen_runs_her_before_the_gale`, both files.
- **The new assertions bite.** With the follow-up's rule taken out, both truths and both `scud` cases fail.
- Nothing else in `tests/` was changed by 7fb2ab60 but comments and docstrings.
- **`TRIAL_STATION_GALE_DIGEST`:** hers, the stage's and the follow-up's are the same, 1a2908e3c931ca17. The whole file is the follow-up's.

## The five points

### 1. Commit 13856998: passed

- **In the gap, begun at once.** Groix road, gusts 0.3. Each of the three orders is begun in one second and done, in all nine runs: the frigate in 22, 24 and 26 kn; the merchant xebec in 24 and 26; the King's in 24; the topsail schooner in 24 (seeds 3 and 4) and 26. Seed 7 where none is given.
- **One correction to the four runs named.** In my set-up the topsail schooner in 24 kn does not drag on seed 7, on any of the three trees I sailed. She does on seeds 2, 3 and 4.
- **The old code, sailed beside it** (the frigate in 24 and 26, the merchant xebec in 24, the schooner in 24 on seed 3): all twelve orders wait 522 to 553 s and are belayed in words.
- **After "holds again".** In every run where she held, it came after her coming to an anchor had ended, and the order is then begun at once on both trees. To reach the case asked about I set the anchor's holding time forward by hand (the frigate in 26 kn, the schooner in 24): "holds again" is said, each order waits, and is belayed in words.
- **With no order given, nothing moves.** Second by second for 3,000 s (place, head, way, sails, anchors, cables, every hand's work, every line), the stage beside the same tree with the old code: 16 runs of 16 the same, 8 of them dragging.
- **Beside the trunk** I compared 12 of those runs. Five are the same (the frigate and the brig). Of the other seven I looked into five: the schooner, the cutter and the lugger differ in one line's words alone, and the polacre and the tartane in how their sail comes in too. These read as the earlier mend's (a51b4d6a), already passed (INFERRED). The schooner in 24 kn and the polacre in 26 I did not look into.
- **Getting under way** after such a dragging (the frigate in 26, the King's in 24): the three orders are belayed in one line, she sails, and no anchor is down.
- **A save in the gap,** the frigate in 26 kn and the merchant xebec in 24, each of the three orders given twenty seconds before the save or just after loading: in all twelve the checkpoint and the replay both come to the same log and state 25 minutes on as the game never saved.
- **The old behaviour planted back:** one test of `tests/test_anchor.py` fails, `test_an_order_she_was_told_to_give_is_begun_at_once_until_she_is_told_that_it_holds_again`.
- **The opposite fault** (an anchor down always counted as dragging): three cases of `test_a_ship_that_does_not_drag_is_not_kept_the_orders_of_one_that_does` fail.

### 2. Commit 7fb2ab60: every pin passed, above

### 3. The merges: passed

- 9528fc1f, 07b71d44 and the stage are each, byte for byte, what git makes of the two sides by itself. No conflict was settled by hand.
- 9528fc1f: 33 files were changed on both sides. I compared every function, class and constant of the 26 Python files among them. The merge defines none twice. Two hold something of both sides, and both are right: the `Runner` class (her `_beside`, the follow-up's `now`), and the sweeps' test over every file (her name and body, the follow-up's new sentence).
- 07b71d44 and the stage: no file was changed on both sides. Every file changed on one side only is carried whole, in all three.
- `tests/conftest.py`: every test its lists name exists (680 slow, 148 over every hull). Its changes since 2484df4a are added rows and renames. No rule for finding, dealing or running a test moved.

### 4. Her gale: confirmed, and new with the follow-up

The King's xebec, the captain's rules alone, 24 hours:

| Seed | 2484df4a | The stage |
|---|---|---|
| 1 | not aground; 9.0 h astern | not aground; never astern |
| 2 | not aground; 6.7 h astern | fore lateen split at 3.6 h; astern the last 14.6 h |
| 3 | not aground; 17.8 h astern | **aground at 11.46 h**, 7½ kn, going in for Carrick Road |
| 4 | not aground; 12.2 h astern | **aground at 12.47 h**, 10 kn, four stays missed |
| 7 | not aground; 17.6 h astern | **aground at 18.82 h**, 9 kn, three stays missed in the last half hour |

- **New or not:** the groundings are new with the follow-up. The trouble is not: before it she lay astern most of the day on three seeds of the five.
- **What she is told.** `heave to` is refused with "'scud' runs her before the wind instead" (on seed 2, under her mizen, "'take in the mizzen lateen' lets her pay off, then 'scud'"). Near the land: "Land ahead ... she is standing into it", "She will be on it in three minutes", and "to try again or to wear".
- **Could a player have saved her? Yes, on all three.** At each second below the player's order was given, the captain stood aside, and she was sailed on:

| Seed | Second | Order | Outcome |
|---|---|---|---|
| 3 | 5401, the first refusal | `scud` | clear, 6 h |
| 3 | 40669, the last refusal | `scud` | clear, 4 h |
| 3 | 40801, "Land ahead" | `scud`, or `wear ship` | clear, 4 h, both |
| 4 | 22381, a refusal | `scud` | clear, 6 h |
| 4 | 43440, 43615, 43982, 44281 | `wear ship` | clear, 4 h, all four |
| 4 | 43615 | `scud` | clear of that shore; aground 3.2 h later near Plymouth, warned of land 32 minutes before and left alone |
| 7 | 66351, 67255 | `scud`, or `wear ship` | clear, 4 h, all four |
| 7 | 67522, 230 s before she struck | `wear ship` | clear, 4 h |
| 2 | 43265, the refusal | `take in the mizzen lateen`, then `scud` | 165 to 176° off, about 6 to 7 kn ahead |

- On seed 2 a player who gives `scud` first is told "Could not bear up ... 'take in the mizzen lateen' lets her pay off, then 'scud'". The words lead her out.
- The one order of the game's that did not serve is `put her about` (S1).

### 5. Her own tests on the stage

With `--slow`: **900 passed, none failed, none skipped.** `test_xebec.py` 43, `test_anchor.py` 55, `test_lateen_gale.py` 25, `test_lateen_whole.py` 709, `test_sweeps.py` 40, `test_heave_to_guard.py` 28.

## Not checked

- The words' follow-up itself, and all of hers up to 2484df4a, as asked.
- The whole suite, the browser's tests, Windows, and the other slow files her report lists as still running.
- The trader's gale day, and the other rigs' that day; the gale on any seed but the five, or from the north-east.
- The gale day on 9528fc1f by itself: that the groundings come from the follow-up and not from the trunk's part of the merge is INFERRED from what changed.
- The three orders in a game with two crewed ships, both at anchor.
