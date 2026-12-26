# Carried fault 439: a ship whose captain is a visitor aboard another

**What was wrong.** While a captain, a model's, was aboard another ship, his own ship had nobody to
command her: her rules' captain was marked as held, and did not stand in. So it was whether the
captain was awake there, paused, silent, had lent his deck, or had let his station go there and been
seated again. She ran on by her standing orders alone: in a day 57 miles, and not one order of a
captain's. The design has it otherwise (`Design-BoatAndPersonAboard.md` section 2, point 3): while he
is away "her rules captain sails her by his intent as he does for a captain gone ashore today".

**What is so now.** From the minute he is aboard another ship his rules' captain stands in, and he
stands aside when her captain is home and has his deck. One place, `Harness._tell_his_own_ship`. He
stands in as for any station held (carried fault 381): he neither trades, nor ends her voyage, nor
sails her from port.

| He leaves her | Before | Now |
|---|---|---|
| steering south, bound for Falmouth | she runs on to the south | laid for Falmouth as he goes, and on her way there |
| hove to by his own order | she lies hove to | the same: he can come home to her |
| at anchor in port | she lies there | the same, and her purse is let alone |

**The signals of before** (found on a squadron's save, once a ship of it was commanded again). While
a model has her captain's station the signals her people read wait in her locker, and nobody marks
them. Who stood in, for a captain paused, silent or away, answered and obeyed them all in his first
minute: in that save ten in one second by each of three ships, and an order to anchor of long before.
It was so at a pause before this; a visit made it so at every one. He takes up now what is still
flying, and what was read within the last two minutes (`signalling.LONG_PAST_S`), and lets the rest
be. A captain who commands all along reads each within the minute, and nothing changes for him.
`tests/test_signal_long_past.py`: paused, aboard us and silent, the signal long down (all three fail
without it); and paused and aboard us with it still flying, which is obeyed as it was.

**A captain seated again aboard the other ship** was marked as seated and nobody standing in. By the
rule he is aboard another ship, so his rules' captain stands in. The must on carried fault 433 (such
a ship opened from an older checkpoint, aground in a day) is the same fault, and is cured here.

**Taken while he is away.** If a model has her as a prize, what comes to the visitor (a pause, his
station let go) marks her no more: the marks are his who has her.

**Tests:** `tests/test_captain_away.py`, seven, all failing without it; in the first four the game is
opened by its checkpoint, by its transcript, by its acts, and as a save of another build's, and she
sails the same by each. One test moved, `test_a_ship_whose_captain_lets_his_station_go_on_a_visit_
is_commanded_again` (carried fault 391): it asked that nobody command her during the visit
(`not hers.commands`), and asks now that her rules' captain stand in, and that he stand aside when her
captain is home; his orders are counted from the visit's beginning and not from the letting go,
since he takes her up then.

**A game played before this** and opened by its checkpoint goes on from its marks: her rules' captain
is told at the visitor's next change (he is paused, silent, seated or home). Replayed from its orders
alone, it is replayed under this rule, and says where it parts from the game as it was played.
