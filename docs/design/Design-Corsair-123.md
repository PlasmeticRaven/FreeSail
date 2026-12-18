# Package 123, the corsair: the authority to take

A design note by the lead, for the owner to read before the package is launched. Written 18
December 2026 on the owner's words of that day (`docs/dev/CarriedForward-M7.md`, "The corsair wanted
built, and piracy made by circumstance") and on the rulings already made. Nothing here is built, and
nothing is launched by it.

What the game already holds was surveyed the same day and is given with its files; a builder's
ground report confirms each line before anything is built on it. A statement of history that rests
on no work on file is marked FROM MEMORY, as the data's own notes are.

## For the owner, in a page

**What is proposed.** One rule put under the game where today there are pieces that do not meet:
*the authority to take*. Every armed ship has one or has none: whose commission she sails under,
against which flags it runs that day, and where what she takes is judged. A King's ship, a privateer
and a regency's corsair are its three lawful forms. A pirate is a ship with none, or one whose
authority has run out. The corsair is the first new thing built on it; piracy by circumstance (the
owner's idea of the same day) is the second, later, and needs no rework because the ground is the
same.

**What you would meet in play, in the game's own year of 1805.** A lateen sail off Sardinia under
the striped flag of Algiers or Tunis, cruising from May to November. To a British ship she is no
enemy: Britain is at peace with both regencies by treaty. She may close you, hail, and send a boat
to see your pass; shown it, she lets you go. To a Sardinian, a Neapolitan or a Roman coaster she is
the danger of the sea: she chases, boards and carries ship and people to her own port, and the news
at Cagliari says so. You may watch it, stand between, or cover a friend's trade by your presence;
if you fire on her you have made war on a state your King is at peace with, and the game holds you
to that, as its law of nations already does in words.

**What it mends.** Today the game tells a player that "the stance of the ports is turned" against a
ship that fires under false colours, and nothing turns (carried fault 143). A nation's letters of
marque, a scenario's own table of wars, and the wars' dates are each written and read by almost
nothing; a scenario set in 1809 sails under the wars of June 1805. With the one rule, the ports,
the courts and the captains read the same thing.

**What it does not do.** It does not make the corsair everyone's enemy; the history does not, and
the first question below is whether you want it otherwise. It plays out no captivity: that is told
in a few plain lines, as you ruled. It builds no pirates yet.

**The questions, each with what I recommend, are at the end (section 9).**

## 1. What stands already

**Ruled by the owner** (quoted whole in `docs/design/Design-SlaveryAndSuppression.md` §8, the
amendment of 20 November, and in the packages table's row 123):
- a corsair "open and honest without glorification of the reality", built "alongside a robust
  rules-based system so that a model never need be seated for the system to function";
- the seat open by a free choice to a model (the consent brief's own question, asked by name) and to
  a player (the primer's passage, and told in words before the station is taken);
- captivity and ransom told in a few plain lines, no sum reckoned for a person; a slave ship's
  master the rules' alone, for every player and every model;
- 18 December: the corsair wanted for a threat that is regional and for play the game lacks, and as
  "a good pilot for filling out the rules captains in general"; piracy to come from circumstance,
  never at random.

**Researched and on file** (the same note, §7.1 to §7.3, with its sources: Shaler, Carey, Foss,
Niles, Osler, James, Smyth, Purdy, Ray):
- who was at risk by flag and by year; where and in which months the cruisers took ships; their
  force; the pass a British ship carried ("a parchment with a cut margin", matched to a notched
  stick: Carey pp. 41 to 42);
- how a taking happens in the game's terms; the captive's state and the roads by which it ends
  (redemption by the captive's nation, exchange, release by treaty or by force).

**Drafted for the ships** (`docs/design/Design-Ship-Xebec.md` §9, `Design-Ship-Polacre.md`): the
corsair's doctrine keys with their sources; the polacre of war's corsair fit, held as data and
unused (fourteen small guns, eighty men: James vol. 3 p. 160); the xebec's "regency" fit, the xebec
herself not yet built.

**In the game today, as surveyed:**

| Piece | What exists | What is missing or dead |
|---|---|---|
| Service (`freesail/world/service.py`) | three services: the King's, privateer, merchant; a privateer known only by her captain's role or a word in a scenario's papers | no commission as a thing with an issuer, a term or enemies; no corsair |
| Nations (`data/nations.yaml`, `freesail/world/nations.py`) | sixteen nations as of 1 June 1805, Algiers, Tunis and Morocco among them; three wars, each with a start and no end | `at_war` reads no date; the regencies are at war with nobody (their wars are prose notes); `letters_of_marque` is read by nothing; `declare_war` and `make_peace` have no caller; a scenario's own `nations:` block is kept and applied to nothing; no Tripoli, no Porte |
| The law of nations (`freesail/combat/action.py`) | a first shot under false or no colours, or into a sail that is no enemy, marks the firer; every captain in sight holds her a pirate | the mark is read by nothing else: no port, no news, no court (carried fault 143) |
| Prizes (`freesail/world/prizes.py`, `prize_court.py`) | taking, prize crews, the prisoners, the rising, the court's sentence and shares, parole and the cartel | a court sits only in a port of the captor's own nation and there are rows for Britain, France and Spain alone; no ransom; no captive's state |
| Meeting at sea (`freesail/world/hail.py`, `signalling.py`) | the hail, the private signal and challenge, a neutral heaving to for a King's ship | no visit: no boat sent to read papers, no papers or pass as things a ship carries |
| The rules' captain (`freesail/world/captains.py`, `data/captains/`) | ten roles with a doctrine file each; a privateer's book the nearest; a stranger is an enemy, a friend or in doubt | prey means "a nation at war with mine" and nothing finer; no season; no cruiser of a regency or privateer drawn by the world's business |
| Prey (`freesail/world/business.py`) | traders and fishers drawn in the Channel and Biscay | no Mediterranean scenario turns the world's business on; no Italian traders' kinds or names; no Mediterranean fishing grounds (package 146, queued) |
| The coast (`data/ports/`, `data/charts/`) | Algiers, Oran, Bougie to La Calle, Tabarka, Bizerta, Porto Farina, the Goletta, Carloforte, Cagliari, Naples, Sicily, Malta, each port saying its corsairs are "noted and not modelled" | Tripoli lies off every chart |
| Consent and seats (`freesail/agents/consent.py`, `freesail/world/seats.py`) | one question for each model, re-asked when the brief's watched sections change; the adversarial seats consented | no question for one seat by name |

Two older lines contradict the amendment of 20 November and are superseded by it: §8.2 of the
slavery note ("What the player is kept from is the regency's commission") and the xebec's design
("no door seats a human at a corsair's station"). The package corrects both when it touches them.

## 2. The rule: the authority to take

**Stated.** A ship's *authority* is four things: **who gave it** (a nation), **of what kind** (the
King's commission; a letter of marque; a regency's commission), **against whom it runs today** (the
flags that nation is at war with on the day, by the dated table), and **where her prizes are
judged** (a court of the nation that gave it). A ship with no authority, or with one that does not
run against the ship she takes, takes unlawfully.

**One function, asked by everyone.** "May she take that ship today, and by what right?" is asked in
the same words by:
- her **captain**, choosing prey (today: `_is_enemy`, which asks only whether two nations are at
  war, with no date);
- the **court**, condemning or restoring a prize (today the only reader of a war's date);
- a **port**, deciding its stance toward her (today blind to everything but her flag);
- the **news** and the **log**, saying what she is ("a privateer of Saint-Malo"; "a cruiser of the
  Dey's"; "a pirate").

Because all four read one answer, the game can no longer say one thing in the log and do another
in the port. That is the root mend of carried fault 143.

**The data it needs, and no more:**
1. **Wars with an end.** Each row of `wars:` gains an optional `until`; `at_war` takes the day and
   every caller passes the world's clock. A scenario dated 1809 then reads its own year where the
   table holds it.
2. **A scenario's own table applied.** The `nations:` block a scenario may carry (package 75 built
   and validated it, and nothing reads it) replaces the table's wars and letters for that game.
3. **The regencies' wars as rows,** each with its source or left out: the note's §7.1 gives Algiers
   at war with Sardinia and Naples until Exmouth's treaties of April 1816, and with the Papal State
   (which declined them); for Portugal it gives a truce of 1793 and war again by 1810, so the game's
   year of 1805 is not settled by a work on file. **Nothing is entered on memory alone**; a row
   without a source on file stays a note, and the builder lists it.
4. **Peace of three kinds.** For the regencies the sources give more than war and peace: *peace by
   treaty with a pass* (Britain), *peace bought by tribute* (the United States from 1795; Denmark
   and the Dutch by the table's own notes, there marked from memory or unverified), *peace* plain. To the cruiser's captain the first two mean: visit, see the pass or
   the flag's standing, let go. This is one more word on a relation's row, dated like a war.
5. **Who issues what.** A nation's `letters_of_marque` is read at last: a privateer is drawn only
   for a nation that issues them. Algiers and Tunis issue none (their cruisers are the ruler's own,
   and at Tunis private adventurers' too: Purdy p. 329); they give *the regency's commission*, the
   new third kind.

**The lawful forms side by side:**

| | The King's ship | A privateer | A regency's cruiser |
|---|---|---|---|
| Given by | the crown | the crown, to a private owner | the Dey or the Bey |
| Runs against | the crown's enemies by the date | the same | the flags at war with the regency by the date; the rest visited and let go |
| Prizes judged | the nation's prize court | the same | at her own port, by the regency (one line, no proceeding played) |
| The people of a prize | prisoners of war: parole, the cartel, exchange | the same | held for redemption (§7.3 of the slavery note): told, never played |
| Game's service | `kings` | `privateer` | new: `corsair` |

**And the pirate.** A ship that takes with no authority, or beyond it. In this package there is one
road to it, the one the game already has (the first shot under false or no colours, or into a sail
her authority does not run against), now made true: the mark is carried on her, the ports of every
nation that hears of it are closed or hostile to her, the news says so, and a court condemns her if
she is taken. The other roads (a commission that lapses at a peace; a prize the court will not
condemn and a captain who will not give her up; a crew that takes the ship; a ruined trader; the few
who choose it) are the later note's, and each is only a new way of arriving at "no authority".

## 3. The corsair herself

**Her service and role.** A new service `corsair` and role `corsair` beside the three, named in
every place the survey lists (the role tables of `service.py`, `captains.py`, `flags.py`, the
court's ships of war, the armed roles of `squadrons.py`). Her doctrine file is
`data/captains/corsair.yaml` in the form the xebec's design drafted, each value with its source or
marked a judgement: she closes and boards (two-thirds of her people soldiers, by Falconer), aims at
the rigging to stop and not to sink, mans her prizes and carries them home, burns none, and hauls
off from a man of war of a bigger class.

**Her errand, by the date and the season.** She cruises a ground "against the regency's enemies"
(the station intent the privateer already uses), on the grounds the sources give (off Cape St
Vincent and Lisbon, the Strait, Sardinia, the Roman coast) in the months they give, May to November
in every capture dated. A season is a new thing for the captains (no key reads one today): two
months on a station's row, read against the clock.

**Whom she takes.** By the rule of section 2 and nothing else: a ship of a flag at war with her
regency that day is prey if she is the weaker; a ship of a flag at peace by treaty or tribute is
visited (section 4) and let go; a man of war is left alone or run from. She is no enemy to a
British ship, and a British rules' captain treats her as a neutral.

**Her prey.** The world's business must draw the Mediterranean's own trade for her to mean
anything: coasters and traders under the flags of Sardinia, Naples, the Papal State, Liguria and
Etruria between their own ports (their hull kinds from the ships now built: the tartane, the
polacre; names by nation). Fishers are package 146's, queued; the two meet when both are in.

**Her ships.** The polacre of war's corsair fit (held as data since her build) and, when package 90
has built her, the xebec's regency fit. By the rule already made, a regency's cruiser is a hull
under the regency's flag and never a kind of hull: every file she uses is one the player may sail.

**Her prizes and their people.** The prize goes home to the regency's port, where a row of the
courts' table condemns her in a line. Her people are landed as prisoners are landed anywhere, to
"the regency's prison", and from there the world follows the roads of §7.3 in the ellipsis: said in
a paragraph, months later, as news or a letter ("redeemed by her nation's consul"), no sum named.

## 4. The visit and the pass

The game has the hail and stops there ("the boat and the search are the director's scene"). The
corsair needs the next step, and so does every King's ship that stops a neutral, so it is built
once as a general form:

1. **The hail and heaving to** as today.
2. **A boat sent** (the boats and their errands exist): a few minutes of the game's clock.
3. **The papers read.** A ship's `papers` gain what a visit reads: her nation, her owner's port, her
   cargo's destination, and for a flag protected by treaty **a pass** with its year.
4. **The verdict in one line each way:** "Her pass is seen and matched; she is let go", or she is
   taken, by the rule of section 2.

For the player the visit is an encounter that can go wrong: no pass aboard, colours that are not
your own, a refusal to heave to. For the rules' captains it is the missing middle between "enemy"
and "friend", which is what the owner meant by the corsair filling out the captains in general.

## 5. The seats

As ruled on 20 November, with nothing added:
- **Nobody need be seated.** The rules' corsair is whole first (sections 3 and 4).
- **A model's seat** opens only when the consent brief carries the corsair's own question, asked by
  name; the words proposed are §8.1 of the slavery note. That revision is the owner's own process,
  and no package edits the consent documents. Until then the game refuses the seat in words. The
  code's part (a question for one seat, where today there is one question for a model) is small and
  is built so that the revision has somewhere to land.
- **A player's seat** opens with the primer's passage and a telling in words at the scenario's start
  or by the world before the station is taken.
- **The other side is told** when a model commands a cruiser a human's ship meets, as for every
  adversarial seat.

## 6. The steps, each a hash

| Step | What | Gate (by "stage 1 with guard") |
|---|---|---|
| 0 | A ground report by the builder: every line of section 1 confirmed or corrected; every war row with its source or listed as unentered; the scenes for step 2 agreed with the owner | a document; one reader |
| 1 | **The rule and the dates:** authority as one function; wars with an end and `at_war` by the day; a scenario's own table applied; letters of marque read; **carried fault 143 mended** (the mark read by the ports, the news and the court; the untrue line gone) | the shared core: the whole run. Pinned days may move where a date now matters (Tarragona in 1809 stops being hostile); each old beside new |
| 2 | **The corsair, nobody seated:** her service, role and doctrine; the regencies' sourced wars and kinds of peace; seasons; the world's business drawing her and her prey; her court and her prisoners landed; the polacre's fit | the fast tier, her own slow tests, two readers |
| 3 | **The visit and the pass,** for the corsair and for a King's ship alike | the same |
| 4 | **What follows a taking:** the captive's state and its roads in the ellipsis; only needed once the player's own ship can be taken by a regency (question 2) | with the career's work |
| 5 | **The seat by consent:** after the owner's revision of the consent brief; the primer's passage | the owner's process first |

Steps 1 and 2 are the package as you asked for it. Step 1 is worth having whether or not the
corsair follows the same week: it mends what is untrue today and is the ground for piracy later.

## 7. Weighed by the tenet

"The game should become less brittle over time, not more."
- **Less brittle:** one rule where there were four half-rules; dead data either read or removed;
  the log no longer able to disagree with the ports; wars that end, so that a later year is not a
  special case in a scenario's comments.
- **A risk to watch:** `at_war` by the day reaches every captain and every port, so step 1 is where
  a pinned day can move. It is taken alone, with the whole run, and nothing else in its hash.
- **A guard asked with it:** a test that fails when a key of `data/nations.yaml` or of a doctrine
  file is read by no code, so that "written and read by nothing" cannot return unnoticed. Six of a
  cruiser's thirteen prize keys are in that state today.

## 8. What is left out, on purpose

- **Piracy by circumstance:** the later note, on this ground.
- **Tripoli,** off every chart; the Tripolitan war ended on 3 June 1805, days into the game's year.
- **The expedition of 1816** and other dated events: the almanac's, not built.
- **Galleys, galliots and gunboats:** no ship file; a regency's cruiser sails what is built.
- **Life ashore in captivity:** ruled out; a sentence from a source and the clock passing.

## 9. Questions for the owner

1. **The corsair is not a British ship's enemy in 1805. Keep to that?** You named a "universal
   opponent" as missing. The history gives something else: a danger to the weak flags, and to a
   British captain a presence, a visit and a temptation. *I recommend keeping to the history.* She
   is a full opponent when the player sails a flag at war with a regency, when the player holds the
   corsair's own seat, or in a scenario set at a date when Britain fought (Algiers in 1816). A
   switch making her hostile to all would be simple and would be untrue.
2. **Is a player's ship under a flag at risk wanted soon** (a Sardinian or Neapolitan trader, say)?
   If not, step 4 waits for the career and the package is smaller by a third.
3. **The consent brief's revision for the corsair's seat:** yours to make by your own process. When
   would you want it: with step 2, or only after you have seen the rules' corsair sail?
4. **The untrue line of carried fault 143:** mended in its words now (one small hash), or left for
   step 1 to mend at the root? *I lean to the words now.*
5. **The tier, when it launches after the gate:** *I recommend the stronger tier for step 1* (the
   shared rule), and the other for the rest. I tell you before anything goes out.
