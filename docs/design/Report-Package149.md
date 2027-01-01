# Package 149: who is hurt by a shot, and double shot made real: report

The brief: `docs/dev/briefs/Brief-Package149-Casualties.md` (carried faults 155 and 156). The owner's word on the
count, 26 December 2026: "Fine for now, for testing." Every run here is on Python 3.11.18.

**What a whole fight costs now, beside the trunk: more people, and in a frigates' duel two or three times as
many.** The count's tables (section 3) hold two ships at a fixed range for half an hour, and there the hurt rise by
15 per cent between frigates. In a fight played whole, the ships handled by the game's own captains, they rise by
much more. The lead's play reader played three (`reader/VERDICT-149-1f51a212.md` on that reader's branch):

| The duel, an hour, or 45 minutes for the seventy-fours | Hurt on the trunk | Hurt now | Our rounds, trunk | Our rounds now |
|---|---|---|---|---|
| two frigates, seed 1 | 80 | 168 | 125 | 230 |
| two frigates, seed 2 | 57 | 162 | 150 | 306 |
| two seventy-fours | 333 | 418 | 394 | 547 |

No shot hurts more people than it did. The hurt are spread over the ship and no longer all come out of the
nearest guns' crews, so the crews last, the guns go on firing, and more is fired. Three fights are few: the size of
the rise is not settled by them, its direction is.

**What a player, a director or a model's seat is served differently** is in section 3, under "Declared first".
The join with the trunk of 26 December changed nothing in it.

## 0. The join of 1 January 2027, by package 152's builder

68ce903761c7293041bbf0f265898515fc9206c1 merged with the trunk at d171ec62d, above package 152's 488baeaa2. One file
conflicted, `docs/dev/TuningNotes.md`: both sides are whole.

**Why it was held: carried fault 504, and it is not this package's.** Truth 7-901's scene, saved and opened by the
transcript, became another game. Its cause is on the trunk without this package. A model has the *Renard*'s captain's
station; she strikes and is taken possession of, and a model of ours goes aboard her as prize master. His seat was entered
over hers, which was then in no list of the game and in no save, so that the replay had nobody to seat in her at the
beginning. The trunk alone does so: saved at 1900 its replay is the play's, and at 1930, past possession at 1920, it is
not. This package brings the strike a minute sooner (other hands fall), and with it possession, to 1860, the scene's last
second. No draw by lot has a part in it. It is mended in a hash of its own.

**What the scene is now, old beside new:** it ends at 1800, before possession, as its own note says that it does; it
ended at 1860. The strike (1620; the trunk's 1680), the broadside after it (1680; 1740) and the whole log of both ships
are before its end, and every assertion is as it was.

**The pins of 26 December stand on today's trunk:** each was run again, slow ones in, and none has moved further: the
table of section 1, with `fight-equal`'s 27. None was put back.

**Added:** a fight saved in the middle (tick 1500, a model at a station in each ship, double shot in our guns), opened by
its checkpoint, by its transcript and by its acts: the logs, the states and every man's hurt are the play's, and from the
checkpoint both games go on alike for five minutes more.

**The yard whose brace is shot away (carried fault 501, the trunk's).** With this package the log of `fight-equal` said
334 times that a yard "came in ... as the lower shrouds went out". The shrouds had not stirred: the yard swings, and is
kept within its limit each second. The line is now said only where the limit itself has come in. The yard moves as it did:
no figure of the physics is changed.

## 1. The join of 26 December, and the pins measured again

The trunk at 7316786 was merged in. One file conflicted, `docs/dev/TuningNotes.md`: both sides are whole, this
package's after the trunk's. One thing was wanting: the trunk's new guard (truth 7-999) asks that every class be
ruled on for checkpoints, and `freesail.combat.places.Place` was not. It is made, asked and let go inside one call
(`hits._casualties`, `small_arms`), so it is in `LEFT_OFF` of `tools/checkpoint_names.py` under that reason.

**The pins this package moved, the trunk of 26 December beside the joined tree.** Every figure is that of
22 December, on both trees: none is put back, and none moved further. They are for a reader to pass.

| Truth | The trunk, 26 December | Joined |
|---|---|---|
| 7-133, 7-148, 7-161, 7-183, the first action, at seed 7 | the privateer strikes at tick 6180 | nobody strikes by 17:00 |
| the same at seed 1, which they play now | 7860; 138 rounds | 6780; 147 rounds |
| 7-148's bound on the strike | 6600, at seed 7 | 7200, at seed 1 |
| 7-183, the hole under water at seed 1 | none (six holes, all above) | one, at tick 6776, four seconds before she strikes; the carpenter's order is read eleven minutes later |
| 7-634, the mend ordered after the tackles were rove | 3252 s (the test waited 3600) | 3732 s (it waits for the order, two hours at most) |
| 7-905 f, the first action, asleep at | 600, 1320, 1380, 1500, 1560, 1680, 1800 | the same without 1800 |
| 7-908 g, rounds and losses, followed by nobody | 5, 29, 42 | 4, 25, 33 |
| the same, followed by the *Medusa* | 5, 32, 44 | 4, 29, 36 |
| the same, followed by the *Sparrow* | 7, 44, 53 | 6, 35, 41 |

**One more, missed until the cloud's whole run (338) failed on it:** 7-923, the trial `fight-equal` under the rules
captain, which is the first action at seed 7 for six hours. The King's cutter's hits taken are 20 on the trunk and
27 now, on Linux; it runs to its limit and nobody strikes, on both. Its test was in no selection of this package's.

The first action over six seeds, the tick at which the privateer strikes within three hours:

| Seed | 1 | 2 | 3 | 4 | 5 | 7 |
|---|---|---|---|---|---|---|
| the trunk | 7860 | 1560 | none | none | none | 6180 |
| joined | 6780 | 1560 | none | none | 2580 | none |

`tests/test_casualties_149.py` is this package's own and has no figure on the trunk; its truths hold as written on
the joined tree, and no bound in it was changed.

**The count the owner spoke on, run again on both trees,** sixty fights of each kind: the same to the last man.
Two frigates: hurt a fight 202.1 and 233.2, rounds 429.9 and 472.2, the captain hurt in 81 and 44 of 120. The cutter
and the schooner: 26.8 and 33.0, 163.4 and 217.5, the master who commands hurt in 23 and 59 of 120. That last is
watched in play.

**The seed of the shipped first action** (`data/scenarios/first-action.yaml`) is 7 still, as the lead ruled. A
player who opens it there has a fight that does not end by five o'clock.

## 2. The sources: whose copy was read, and where its terms are kept

By rule 7 of `docs/gates/README.md`. The terms of all are in `docs/references/licences/gunnery-works.md`, word for word.

| Source | The copy read | Its terms | Also kept in |
|---|---|---|---|
| Admiralty Regulations, printing of 1808 | Wellcome Library (`b22017033_0001`) | "This work is available under the Creative Commons, Public Domain Mark", read on its own page, 26 December | the repository's references |
| Douglas 1829 | Digital Library of India (`in.ernet.dli.2015.109568`) | "In Public Domain" | the repository's references |
| Douglas 1855 | Harvard, scanned by Google (`bub_gb_PK50sbOOfjUC`) | Public Domain Mark 1.0 | |
| US Ordnance Instructions 1860 | Harvard, scanned by Google (`ordnanceinstruc00ordngoog`) | not in copyright; Google asks for a use of the files that is not commercial | `shown-and-carried.md` |
| Jeffers 1850 | Bamberg State Library, scanned by the Bavarian State Library (`bsb11765869`) | the work is free; the copy is for a use that is not commercial | `shown-and-carried.md` |
| Beatty 1807 | Wellcome Library (`b22036611_0001`) | Public Domain Mark 1.0 | |
| James, printings of 1886 and 1902 | University of Toronto (`navalhistoryofg01jame` and on) | no licence named; "No copyright page found." No figure is taken | the repository's references |
| Falconer 1780; Luce 1884 | the repository's own | not in copyright; none named | the repository's references |

**Jeffers:** the copy's terms are for a use that is not commercial, and nothing of the copy itself is kept: no scan,
no page and no passage. Its two mentions support figures that rest on Douglas.

## 3. The report of 22 December, as sent to the lead

On c16205c. Three things in it have changed since, or were untrue:
- **The limit found by the reader is gone.** The musketry's draw for the quarterdeck's share is on the lot's own
  stream (ce1b751, by the lead's ruling; truth 7-1077). Who of the quarterdeck has fallen no longer moves the
  gunnery's stream while anybody stands on her deck. The price: with muskets firing, the gunnery's stream parts from the trunk's
  at the first ball that strikes (before, at ticks 61, 41 and 81 in three trials). Proofs (i) and (ii) were
  made again and have the same figures.
- **Of 7-908 g it says that "the same forty are hurt at the same ticks before the boarding". They are fourteen** of
  the *Sparrow*'s, by the *Medusa*'s guns, before the boarders are away (tick 465). Forty is both ships' hurt to the end of the boarding's
  first minute (tick 525): twenty by the guns and twenty in the fight on deck, on both trees and at the same ticks.
- The questions at its end are answered: the count by the owner, above; the seed is left; the restraint on double shot,
  the captains' use of it and grape wait.

**The hash I name: c16205cffa8e553591968663de208e8d75d7b94f on claude/pkg-149.** Its push check is green (run 2249, id 50935270985, three Linux shards of the fast tier: 4173, 3601 and 3342 passed; the windows job is skipped on a push). Lint and format clean. The trunk is merged in as of 27af0b5; at 01:47 the trunk stood at 47b52ba, which differs from that in four documents only and merges cleanly, so I did not push again. Nothing under freesail/physics/, no ship file and none of your documents changed. No test is skipped, slowed or marked to fail.

### Four things to know first
1. **The captain falls about half as often.** Frigate v. frigate, 120 ships' fights: hurt in 81 before, 44 now; killed in 29 before, 14 now.
2. **The total of men hurt rises 15 per cent in that fight (202 to 233) and 23 per cent in the small ships' (26.8 to 33.0).** No rate moved: shot for shot the numbers are the trunk's. The guns stay better manned, so more shot is fired. The owner should see this.
3. **In a small ship the one who commands falls more often:** the cutter's and schooner's master, hurt in 23 of 120 before, 59 now (killed 7, now 10). The trunk's list of the after deck's people had others before the master.
4. **By musketry a frigate captain's chance goes up**, from about 1 in 30 a ball that hits to 1 in 12.5. The 0.4 share is kept, but it now falls among five people and not twelve.

### The count, old beside new
Trunk e01ce13 against my 5cf0a1f. 60 fights each, batteries ticked at a fixed range, nobody striking, no surgeon, no model.

**Two frigates, 2 cables, 30 minutes, per fight**
| | old | new |
|---|---|---|
| hurt (standard error) | 202.1 (2.2) | 233.2 (2.7) |
| of them killed | 60.5 | 70.8 |
| rounds fired | 429.9 | 472.2 |
| hits | 152.7 | 166.0 |
| shot holes (under water) | 84.0 (10.3) | 91.0 (11.2) |
| guns dismounted | 4.4 | 5.1 |
| spars | 21.6 | 22.6 |

Why it rises: the hurt no longer all come out of the crews nearest the strike, so a ship ends with 5.7 crews under half their number and not 10.7. A shot through her side no longer kills the quarterdeck's gun crews, so her 32-pounder carronades fire 83 rounds and not 55; her 18-pounders fire 128 and not 145 (means of ten ships).

**Who fell: fights of 120 in which the person was hurt, and in which killed**
| | old | new |
|---|---|---|
| captain | 81, 29 | 44, 14 |
| first lieutenant | 39, 12 | 47, 15 |
| second lieutenant | 19, 7 | 76, 23 |
| third lieutenant | 4, 1 | 71, 26 |
| master | 0, 0 | 37, 11 |
| boatswain | 0, 0 | 22, 9 |
| men at the helm (men, not fights) | 0, 0 | 64, 18 |
| gunner | 0, 0 | 47, 11 |
| carpenter | 0, 0 | 48, 15 |
| purser | 0, 0 | 40, 15 |
| surgeon | 0, 0 | 49, 17 |
| sailmaker | 0, 0 | 27, 8 |
| master-at-arms | 0, 0 | 85, 27 |

Anybody aboard is hurt about 44 times in 100 in this fight, which is far bloodier than most since nobody strikes. The captain (37 per cent) is a little under that. The second and third lieutenants are over it because they stand on the gun deck. **For the owner to look at:** those who fight below fall about as often as the rest; that follows from the hull's kept mean and the few people low in her.

**Where they stood, by the kind of hit (men, all 60 fights)**
| hit | old | new |
|---|---|---|
| deck | 547 on deck, 1085 covered | 2008 on deck |
| gun | 864 covered, 269 on deck | 925 covered, 432 on deck |
| hull above water | 5697 covered, 2138 on deck, 9 other | 7710 covered, 1257 passages, 4 on deck |
| under water | 828 covered, 336 on deck, 4 other | 739 passages, 549 low |
| rigging | 342 covered, 4 on deck | 368 on deck |

**Cutter v. privateer schooner, 1 cable, 30 minutes:** hurt 26.8 to 33.0, killed 7.7 to 9.2, rounds 163.4 to 217.5, hits 42.1 to 53.7. Of 120 (hurt, killed): master, who commands, 23,7 to 59,10; mate 8,2 to 70,22; boatswain 5,1 to 51,13; helm (men) 13,4 to 54,18.

**The yardstick** ("a good third of the recorded actions") has no source: I searched the six volumes of James by word and found no tally. QUARTERDECK_SHARE stands at 0.2, marked JUDGEMENT; the officers' table is what the owner can set it by.

### Double shot against round (my tree; two frigates, 10 minutes, 20 fights, every gun so loaded)
| range | charge | hurt | killed | rounds | hits | holes | spars |
|---|---|---|---|---|---|---|---|
| 46 m, pistol shot | double | 251.7 | 73.6 | 131.6 | 176.7 | 97.1 | 21.5 |
| | round | 142.1 | 42.4 | 195.0 | 143.8 | 40.3 | 50.0 |
| 56 m | double | 243.9 | 72.4 | 129.9 | 172.4 | 95.7 | 17.6 |
| | round | 184.8 | 55.0 | 175.4 | 131.0 | 71.3 | 19.0 |
| 1 cable | double | 132.1 | 37.4 | 186.3 | 107.6 | 60.0 | 9.0 |
| | round | 156.3 | 45.8 | 186.4 | 111.6 | 61.1 | 12.3 |
| 3 cables | double | 5.3 | 1.8 | 241.8 | 9.3 | 5.4 | 0.5 |
| | round | 69.8 | 19.8 | 236.5 | 50.1 | 27.8 | 6.7 |

**Pistol shot with every round doubled is strong: 1.8 times the hurt of round at 46 m, 1.3 times at 56 m.** The 46 m row overstates it, because of a trunk fault (below). At a cable it already loses, through the carronades.

**Break-even range, yards.** Long guns: 3-pdr 172, 4: 185, 6: 206, 8: 220, 9: 225, 12: 240, 18: 259, 24: 273, 32: 288, 36: 293. Carronades: 3-pdr 34, 12: 86, 18: 102, 24: 113, 30: 121, 32: 124, 42: 135, 48: 139.

**The restraint, proposed and not built.** Nothing but the locker, the slower loading and the range restrains it today. Smallest true one: the gunner tells the captain the guns are heating after some twenty double-shotted rounds running and asks to go back to one shot; if he is not answered, nothing breaks. Sources: Admiralty Regulations, 1808 printing, appendix No. 29 note ("should be restrained as much as possible"; after twenty rounds at five-minute intervals a gun "so violently heated" as to be "extremely hazardous"); Douglas 1829 p. 177 (by special order only), p. 97 (fifteen such rounds kept on deck), p. 66 (carronades' breechings); US Ordnance Instructions 1860 art. 295 p. 88 (the extra strain; not with weakened guns). I would not build a breeching that parts or a slower serving: I found no rate for either.

**The game's own captains, proposed and not built.** Today none orders double shot: nine of the ten doctrine files say round, the privateer's says chain. Proposal: a King's ship double-shots her long guns for the first broadside when closing inside a cable, then loads round; never the carronades.

### What each kind of shot does (600 rounds of an 18-pdr, a fresh frigate every 100)
Each cell: hits / killed / wounded / holes / guns / spars / lines.
| | 45 m | 2 cables | 5 cables |
|---|---|---|---|
| round | 422/49/93/50/3/183/222 | 209/56/174/125/5/31/35 | 60/4/21/35/4/8/7 |
| double, trunk | the same as round | the same | the same |
| double, now | 816/257/682/452/14/60/116 | 120/33/99/74/3/8/16 | 10/2/4/6/0/1/1 |
| grape | 444/193/390/46/11/119/227 | 211/245/521/95/14/8/17 | 60/29/66/33/3/4/3 |
| chain | 414/45/117/42/6/186/212 | 215/52/153/116/2/40/37 | 65/9/22/30/0/15/15 |

Round, grape and chain are the same on both trees. **Where the sources differ, proposed only:** grape here hurts three times round shot's men at any range and through the hull. Douglas 1829 p. 174 does not give it beyond about 400 m, and the US service of 1860 says 150 yards; a two-pound ball should not do that through a frigate's side.

### The gunnery's stream, by your two proofs
(i) **Scripted shots through resolve_shot.** 200 at a frigate and 25 at a cutter, for each of round, grape and chain: the same draws, parts and numbers on both trees. My reader did 1,500 more and found both streams' states identical. One difference: with grape the trunk's list ran out of people while some were still fit (frigate from shot 90 with 17 fit, cutter from shot 15 with 3) and it stopped short; mine takes any who are fit.
(ii) **A played fight, two frigates at two cables.** Seed 1: the first five shots are the same. The first to differ is A's No. 13 starboard gun, at tick 70 on the trunk and 71 on mine, because the shot of tick 50 hurt four of No. 13's crew on the trunk and two on mine. Seed 2: the first eighteen shots in the log are the same; the first gun fired by other hands is A's No. 18 starboard, at tick 78, and the fall of shot parts at tick 80 (No. 19 larboard, 80 against 83).
**A limit, found by the reader:** the musketry's draw for the quarterdeck's share is on the gunnery's stream, and can be made or not made differently from the trunk when that row is empty. So once muskets fire, the gunnery's stream may part by that too.

### The pins that moved: to be passed by someone other than me
Each moved because other people fell.
| truth | before | after |
|---|---|---|
| 7-133, 7-148, 7-161, 7-183 (first action) | seed 7, strikes at tick 6180 | **seed 1**, 6780 (7860 on the trunk) |
| 7-148's bound on the strike | 6600 | 7200 |
| 7-183, the carpenter's order | read at the strike | read eleven minutes later: at seed 1 the hole under water comes four seconds before she strikes |
| 7-634, the mend ordered | 3252 s (waited 3600) | 3732 s (waits for the order, two hours at most) |
| 7-905 f, asleep at | 600, 1320, 1380, 1500, 1560, 1680, 1800 | the same without 1800 |
| 7-908 g, rounds and losses | none 5,29,42; Medusa 5,32,44; Sparrow 7,44,53 | 4,25,33; 4,29,36; 6,35,41 |

In 7-908 g the same forty are hurt at the same ticks before the boarding; only who they are differs.
**Look hardest at the seed.** I changed it because at seed 7 nobody strikes by 17:00 now. That is a seed chosen because it ends the fight. She strikes within three hours at three seeds of six on either tree: 1, 2 and 7 before; 1, 2 and 5 now.
**A question for you:** data/scenarios/first-action.yaml still has seed 7, so a player who opens it gets a fight that does not end by five o'clock. I left the file alone. Seed 1 would restore the short action.

### Each rule fails with its mend taken out (a changed copy for each)
| taken out | truth that fails |
|---|---|
| the lot (first of the place); the pools (everyone) | 7-1060 |
| nearer is likelier; the row under a covered gun | 7-1061 b |
| four to one under water, no covered deck | 7-1062 |
| the headroom | 7-1063 b |
| the lot on its own stream | 7-1064 |
| a place emptied falls back | 7-1065 |
| the second ball; the fired line's name | 7-1067 |
| balls part; shorter reach; loading time; never silent at long range | 7-1068 |
| the wording of the order | 7-1069 |
| the locker's words | 7-1070 |
| `below` passed through | 7-1072 |
| the watch below; a covered gun struck before the beat | 7-1072 b |
| the musketry's list | 7-1073 |
| striking force; "spent" by the double's own reach | 7-1074 |
| the carronade's half; the swivel | 7-1075 |
| topmen; lent hands; fifth and ninth lieutenants | 7-1076 |

Not taken out separately: the quarterdeck's share being left aside for a gun struck on a covered deck; 7-1072 is written to guard it. Truths used: 7-1060 to 7-1076.

### Saves and replay
A first action (seed 1) saved on the trunk in mid-fight at tick 3600: by its checkpoint it loads on my code to the same digests and runs on 900 ticks. Loaded from its orders it says "It was written by another build, and is replayed from its orders under this one's rules", and that "Its replay parted from the game as it was played" between ticks 1624 and 1800. A fight played, saved, loaded, saved and loaded on my hash is the same fight (7-1071).

### Declared first: everything served differently
**To a player, a director and a model's seat alike:**
- `double shot the guns`, `double-shot the guns`, `load double`, `load double round shot`, `double shotted`: all load double shot. They were read as round shot.
- `double shot the guns with grape` is refused: "Double shot is two round shot to a gun: say 'double shot the guns', or 'load with grape' for that alone."
- The minute's line: "Three guns double-shotted at a cutter: four shot struck her and two wide."; some only: "Five guns, two of them double-shotted, at …". Its data has a new key `double`, there only when a gun was so loaded, and `struck` and the rest then count balls.
- Where the charge is named, "double shot" and no longer "round shot".
- The locker: "The gunner has not two round shot a gun left for the …: they load with round shot."
- The practice reading, for double shot: "… of N shot, two to a double-shotted round".
- Who is named as hurt, in every fight's lines, the muster and the bill, with musketry's hurt too.
- Double shot loads slower (the shot's phase by 1.5), carries 0.8 as far, and beyond that falls short; the guns fire it all the same.
- Primer 22 (Double shot; the first action's paragraph, now seeds 1 and 7) and primer 25 (Who is hurt), wherever the primer is served.

**Not changed:** the reach words at a notional practice mark still give one shot's reach when double is ordered. The far vessel's coarse sum is as it was, by your ruling.

### The independent reader (read 7d6929a) and what I did
Taken: (1) double-shotted guns fell silent between 0.8 and full random shot, and divisions stuck: mended; (2) many rules unguarded: 7-1072 to 7-1076 added; (3) a covered gun struck with nobody at quarters drew from the whole ship: the passages now; (4) odd wordings of the order: mended or refused; (5) the practice reading's count: mended; (7) pumps and primer wording: mended. Left and told above: (6) the musketry's draw. Sound by the reading: the shots' identity, a trunk checkpoint, the places for every ship file, the scope. **The reader has not read the mends made after 7d6929a** (five files under freesail/, about sixty lines), nor the re-measured pins.

### Tests run, and left out
- The tests of the code I changed, slow ones included: 908 on 5cf0a1f: 899 passed, 1 skipped, 8 failed. Six are the pins above, since re-measured; they and their neighbours then passed (14).
- **The other two are pace truths, 7-159 and 7-196, and they fail on this machine on the trunk too:** 7-159, floor 500: trunk 373 and 303, mine 372 and 316; 7-196, floor 60: trunk 49 and 43, mine 45 and 47. I read no slowing in that, but your staged run is the judge.
- Slow tests left out (each over 100 seconds and not about this): Ushant under her lee; the merchant hauls off from a privateer; 7-797; the far shape works the coarse acts; a held station's own course; 7-897; 7-178; 7-399; 7-656. **7-797 loads every shipped scenario's save, so see that the staged run has it.** No whole tier.

### Found and left
A trunk fault outside my scope: a long gun nearer than about an eighth of its point blank (46 m for an 18-pdr, 40 m for a 32-pdr carronade) is reckoned to fire "high", so round shot aimed at the hull at pistol shot goes mostly into the rigging. That is why round makes so few holes at 46 m, and why I added the 56 m rows.

### Corrections to my first report
- I said the polacres' quarterdeck is not a cover because it is only about 1.1 m above. In truth it does not lie over their gun deck at all, and the headroom figure decides no ship file today; the half-length share does.
- I said nothing refuses double shot at long range and it is simply wasted. When I wrote it that was not so: the guns fell silent. It is so now, by the mend.

### What was measured on which tree
- The old side of the count, the kinds and proofs: trunk e01ce13.
- The new count: 5cf0a1f. The kinds table and proofs (i) and (ii), my side: earlier states of the branch, before the reader's findings were mended. Those mends touch double shot's long range, a covered gun struck with nobody at quarters, and hands at the pumps. The whole count was run before and again after them.
- The 908 tests: 5cf0a1f. The re-measured pins: the tree committed as eae1ca4.
- c16205c differs from 5cf0a1f under freesail/ only by the wording of a source in places.py and your lock in world/chart.py. The slow tests have not been run on the merged hash.
- Interpreter for every run of mine: Python 3.11.18.

**What I need from you:** a passer for the pins, the seed of the shipped first action, and the owner's word on the tables before it merges. I push nothing more unless you send something back.
