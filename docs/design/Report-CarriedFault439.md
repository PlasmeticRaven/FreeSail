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
| hove to by his own order | she lies hove to | she lies hove to till he is home, or she stands into danger |
| at anchor | she lies there | the same; in port her purse is let alone |

**Kept as he left her** (the lead's ruling, nudge 702). As first built (f6bc02c7) who stood in laid
his course in his first minute. Hove to with the mark across the wind from her head she wore round
for it and was gone; on the other tack the course was refused, till after thirteen hours and a half it
was not. The hold that an order over his head has (`Captain.over_head_until`) is on him now from the
minute her captain is aboard another ship, if she is hove to or at anchor then, awake and asleep, and
his standing book stays as it was. He keeps a watch in it, once a minute (`Judgement.may_not_lie`), and
takes her up by his own judgement, her log saying why, when

- she is aground (at her anchor too, at low water, and it is said as that), or is hove to or at anchor
  no longer;
- an enemy is within range, or by his own doctrine a hostile stranger or a superior force is near;
- a signal of her commander's to her, made since her captain left, is flying;
- and hove to: it blows a gale by his doctrine; or the land, or a charted danger, is under her lee
  within the distance at which he puts about for one ahead (a mile and a half for a merchant master).

**What "as her captain left her" holds, and what it does not.** Hove to and at anchor. UNDER WAY she is
sailed on by his intent and not by the course he last gave (nudge 687): a course ordered and left is
not kept. IN COMPANY, under way, she keeps her station by her book, on a flagship that has her captain
aboard as on any; hove to in company she lies, and a signal takes her up. Taken up once, she is his
till her captain is home: he does not bring her to again. Asleep she reads no signal, as no ship
asleep whose captain is held does.

**Of a prize** (two musts of the officer's reader on 4b6f5967, both sailed; nudge 722).

- *Our own officer's prize*, left hove to as he comes aboard us, was taken up a minute after: "a hostile
  stranger is near". The stranger was our own frigate. By her own judgement a prize goes on being of
  the nation she was (`Dealings.ship_nation` reads her scenario; carried fault 448, every other
  judgement of hers). The watch, and it alone, asks now by the nation she was given as she was taken
  (`Judgement._enemy_of_a_prize`): her captor, and every sail under that nation's colours, is no
  enemy, whatever passed between them before she struck, and one under the colours of a nation at war
  with it is. He goes by the colours he sees: an enemy under ours is not known for one, as to any
  captain.
- *A prize whose old captain is our prisoner* was kept hove to for him, and her prize master might give
  no order. She is kept so only for him who holds her captain's post; and as a prize master is put
  into her the hold is out (`prizes._put_master`). So with every mark of hers: her old captain, a
  prisoner aboard us, marks her neither held nor paused, and is not counted as one who has her still
  when our officer lets her go. Aboard us BEFORE she was taken, his marks end as her prize master is
  put into her (the officer's reader on 06a10ae2: they stood for hours).

| Left hove to | On 4b6f5967 | Now |
|---|---|---|
| our officer's prize, our frigate by, or a second ship of ours | taken up in a minute | lies |
| the same, and a French frigate comes within his doctrine's distance (she was of France) | taken up | taken up: "a hostile stranger is near" |
| a prize, a rules' officer of ours her master, her old captain fetched aboard us | held for him, and freed by the first fault alone | her prize master's, and under way |
| taken while her captain is away and she is kept for him | kept for him | her prize master's |

**An older order over his head**, on her as he goes, ran out and she was sailed off. She is kept from then
as he left her.

**Home to a ship that was taken up.** He is told as he comes aboard, and only what is so: "You left her
hove to. While you were away the rules-based captain took her up (when): (why)." Then what her standing
book has gained since he left her, or lost, or that it is as he left it: it gains "the leg", the
rules' captain's line that shapes a course every hour, and works under him till he belays it. Then
"The deck is yours again", or, to one who fell silent aboard us and comes home without it, "He
commands still, till you give an order". No order he gave is given again. One home to a ship kept
lying, or sailed on under way, is told nothing of it: his first sample has every reading of hers.
**Taken up, she goes:** three miles off in half an hour, beyond a boat's pull.

**A signal that was flying as he left** is his to answer: he had it read before he went. Who holds her
lying for him neither answers nor obeys it, for hours if he is away for hours. Her commander can know
it by one thing: his lookout reports the answering pendant of a ship that answers, and has no such
line of her. No line says that a ship has not answered. The signal made again is hers, and takes her
up; so does one read aboard her after he left, though it went up before.

**Drifting toward the ground** (tried, and a test). Hove to in Mount's Bay, the Lizard's land six miles
under her lee and the wind at west, 14 knots: she drifts five hours; with the land a mile and a half
under her lee he fills, stands south about the Lizard, and in five hours more is at anchor in
Falmouth.

**A captain seated again aboard the other ship** was marked as seated and nobody standing in. By the
rule he is aboard another ship, so his rules' captain stands in. The must on carried fault 433 (such
a ship opened from an older checkpoint, aground in a day) is the same fault, and is cured here.

**Taken while he is away.** If a model has her as a prize, what comes to the visitor (a pause, his
station let go) marks her no more: the marks are his who has her. So too where that other has come
aboard us himself: one let go marks nothing while a model still has her station from there (the
officer's reader on f6bc02c7: she was marked as held by nobody, her rules' captain free to trade and
to end her voyage).

**Tests:** `tests/test_captain_away_from_a_prize.py`, seven, of the table above, a second frigate of ours
and an enemy of her captor's among them, of the prisoner, and of the older order: all fall on 4b6f5967
but the enemy's, which holds on both. `tests/test_captain_away.py`, nineteen: of a ship left hove to on one tack, on the other, and
worn round first, three hours each, and home again; twenty hours; by every road of a load; let go; the
land; a signal; what he is told, home again; and each reason he takes her up. Every one but the last falls without its part. In the
first four, and in that of the loads, the game is opened by its checkpoint, by its transcript, by its
acts, and as a save of another build's, and she sails, or lies, the same by each. One test moved, `test_a_ship_whose_captain_lets_his_station_go_on_a_visit_
is_commanded_again` (carried fault 391): it asked that nobody command her during the visit
(`not hers.commands`), and asks now that her rules' captain stand in, and that he stand aside when her
captain is home; his orders are counted from the visit's beginning and not from the letting go,
since he takes her up then.

**A game played before this** and opened by its checkpoint goes on from its marks: her rules' captain
is told at the visitor's next change (he is paused, silent, seated or home). Replayed from its orders
alone, it is replayed under this rule, and says where it parts from the game as it was played.
