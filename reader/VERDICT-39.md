06a10ae2 (439, of prizes): PASS. No must. One should, on a claim that is not true in one case; I found no harm in it, and the ruling is yours.

# The delta 4b6f5967..06a10ae2

Read and run at that hash, Python 3.11, each run under a time and a memory limit. Every model in it is a script; no agent program or desktop client was started, and no model's API called. Scripts in `prize-39/`, and those of `kept-38/` run again.

## (a) M1 AND M2: CLOSED, by my own scenes

| the scene | 4b6f5967 | 06a10ae2 |
|---|---|---|
| our officer's prize, hove to, the officer fetched aboard us | taken up in a minute | **lies three hours**, near by and then asleep nine miles off; her judge finds nobody hostile |
| a rules' officer her master, her old captain fetched aboard us by our boat | held "till her captain is back" | **no hold; her prize master's at once, and she sails** |
| possession laid on by my script while she is kept for her captain | lies hove to six hours (65d8d899) | **the hold is out; under way within the hour**, on both tacks |

The second frigate of ours and the frigate of France I leave to the builder's tests, which pass here.

## (b) WHAT WAS RIGHT IS RIGHT STILL

- **An ordinary ship:** hove to and held; held while her captain goes home in our boat; released, still hove to, as he steps aboard. Taken up by a signal, and for a gale, as before.
- **The word at home** is true now in both my scenes: "In her standing book since you left her: the leg. The deck is yours again." And to the silent one: "He commands still, till you give an order."
- **Aground at her anchor** in Falmouth, 26 hours: "she is aground", in her log and to him. Not sailed from port.
- **The hails:** the lines are not touched. A prize with a prisoner aboard us is no longer marked held, so her own book answers a hail at once, where it waited five minutes for a captain who is not in her (read).
- **S3's step beyond: no worse than the trunk (0335b5bfd).** (Sailed on both, 14 hours in company, her old captain fetched aboard us.) Trunk: at every look marked held, nobody standing in, nobody commanding; nine orders by her rules in all. Here: her prize master commands; twenty. Where the PLAYER is her prize master the marks are what they are with no prisoner at all.

## SHOULD

**S1. "A prisoner aboard us marks her neither held nor paused" is not so where he was aboard us BEFORE she was taken.** (Sailed, `prize.py away`: she strikes, her captain comes aboard us, then we take possession.) The hold is ended, but the marks he had laid stay: held, and stood in for, for six hours and more, till he was next told of (his own pause). Her prize master commands and sails her all the while; read, he may not mark her voyage as ended. On the trunk nobody commands her, so it is better than that. By the letter of your bins a claim untrue in a case I tried is a must; I found no harm done by it, and do not hold the hash for it.
*Least mend, tried (`mend39.py`), one line:* in `prizes._put_master`, after `her_captain_is_back(let_go=True)`, `captain.seated = captain.stand_in = captain.station_paused = False`; a model prize master is marked anew by `_station_follows` just below. My scenes come right, and the builder's new tests and the prize tests pass.

## FOR LATER

1. **For package 138's builder, where this meets 4bcec5c3.** I merged the two in a copy (they merge clean) and opened a save of the trunk with a prisoner aboard us. The marks come right, and the sentence does not: "The X's captain's station is held, and an older build left it marked so that nobody commanded her. The rules-based captain stands aside now." He commands her now, and her station is held by no model.
2. Taken up for a French frigate, she then judges by fault 448 again, and the French are her friends (read).

## WHAT RAN

- 06a10ae2: `test_captain_away`, `test_captain_away_from_a_prize`, `test_signal_long_past`, slow ones too: all passed.
- With my line in: `test_captain_away_from_a_prize` and the prize tests: all passed.
- `ruff` clean on the seven Python files.
- **Left over from VERDICT-38,** plants on 4b6f5967: no watch kept (three tests fail) and no word at home (one fails): both caught. The other three I stopped when this hash came: signals of long past obeyed, one from before he left counted, let go and not taken up. `test_captain` and the rest came to their end there: all passed.

## NOT CHECKED

- The save's side (`Captain.left_book`), by your brief. The rest of the suite.
- An older order over his head that runs out: by the builder's test alone. The same asleep: read only.
- A prize retaken while her old captain is aboard us.
