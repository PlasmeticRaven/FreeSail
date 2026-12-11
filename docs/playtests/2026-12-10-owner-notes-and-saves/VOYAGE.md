# The Speedwell's voyage: how the officer of the watch held up (reading of `m8-merchant-schooner.json`)

A reader's account for the lead. Nothing was mended, and no replay was run: the save's own records were enough for every question. Ticks are seconds from 05:00 on Friday 21 June 1805 (D1); D2 is Saturday and D3 is Sunday. The model at the station is called "the local model" throughout. The code paths cited are PILOT's; each file cited is byte-identical on TRUNK (`agents/local.py`, `agents/harness.py`, `agents/agent.py`, `agents/tools.py`, `api/readings.py`, `physics/sails.py`), unless said otherwise.

**What the save holds.** It holds no game log. It does hold:
- the captain's 618 inputs;
- `station_acts`: every stand-by with the line that woke it, every order with the game's echo, every note and state change;
- the station's whole transcript in `agents[0].transcript`: 534 replies, each with the server's prompt-token count, plus the 13 pictures shown with their byte sizes;
- the journal. `agent_journals["master"]` is the same list as `["officer of the watch"]`, and `["director"]` is its 158 `agent.note` entries.

I dumped it with `python3 -I` (`tools/dump.py` → `dump.txt`; the shorter `lean3.txt`; `handovers.txt`; `standbys.txt` with `tools/standby.py` and `tools/wakes.py`).

**The voyage in brief.**
- **D1:** anchored in Cawsand Bay at 05:00. Prices fetched by boat, a cargo of salt, pilchards and biscuit bought, under way at 10:50. Shaped for the Channel of Bas at 14:21. Gun drill in dumb show at 18:05. The wind died at night, and every stitch was set at 23:49.
- **D2:** a lunar at 06:28 and noon at 12:01. Fog from 14:42; hove to at 17:05. Under way again at 22:36, running SW against the flood with the lead going.
- **D3:** the officer let go the best bower in 28½ fathoms at 01:26. The fog cleared at 04:00. A Roscoff pilot was aboard from 05:06 to 05:41; then hard tacking past the Lavandière; anchored and moored in the road of the Isle of Bas at 09:17 to 10:30. The salt was sold, brandy and wine bought, and she sailed at 15:19 under the officer's hand. The server shut down at 16:11.

**Seatings:**

| Seating | Ticks | How it ended |
|---|---|---|
| 1 | 0 to 46,010 | context 70,144; "do not fit" |
| 2 | 46,021 to 46,069 | 100,000; "do not fit" |
| 3 | 46,079 to 46,365 | server 503 (the owner restarting it) |
| 4 | 46,377 to 46,568 | stood down by its own word |
| 5 | 46,591 to 161,022 | context 150,016; stood down by its own word |
| 6 | 161,031 to 213,075 | server 503 |

The deck was the officer's from 1,350 to 35,842; from 45,779 to 46,010; from 46,776 to 73,168; from 84,771 to 161,022; and from 203,416 to the end, with the captain's general authority to work the ship from 209,934.

---

## Verdict

The station held up well in seamanship and in what it told the captain. It reported dangers, fog, soundings, prices and sails promptly and mostly truly. It let go the anchor rightly on its own word at 01:26 on D3, and it got her under way out of Bas well enough to be praised.

Across the long run it drifted on three things:
- **Its own state.** Whether it had the deck, whether it was asleep and below, and when it last slept. Four untrue things were said to the captain on D3.
- **Standing instructions.** The captain's night orders of 17:56 on D1 were never put into a handover note and were gone after the fold of 01:08 on D2.
- **Waking.** It slept through the whole working of the Channel of Bas and the mooring at Bas, off watch, by its own choice of events.

The handover notes did not grow over 59 hours: they ran 2,100 to 3,900 characters to the end. But a fifth of each is boilerplate, and three of the last five misstate who held the deck and for how long.

---

## 1. The folds

### 1a. The thirteen notes

The notes are journaled as `agent.handover`. Lengths are in characters. A "fold" is the conversation being replaced by the note (`harness.py:4170 _fold_handover`). `hand_over` and `stand_down` write a note too.

| # | Tick | Kind | Chars | Prompt before → after | Notes on it |
|---|---|---|---|---|---|
| 1 | 8,419 (07:20 D1) | watch so far | 2,550 | 50,807 → 25,713 | Full and true. Keeps the anchorage, the dangers, the Plymouth prices, both manifests, the captain's "fair unless southerly", the American schooner. It is the only note that names the captain's Gibraltar wish. |
| 2 | 22,972 (11:22 D1) | watch so far | 3,879 | 57,670 → 27,336 | True. "full and by SSE, apparent 43° on the starboard bow … **the fore topsail shakes**". "The captain works the helm and the sails himself" while the deck is nominally the officer's. Lists its four standing orders; the grammar lesson is noted. **Lost:** the captain's caution of 22,667, that the lead "isn't so often that it steals our already short hands". |
| 3 | 33,948 (14:25 D1) | watch so far | 3,429 | 50,370 → 27,994 | True. The course for Bas is kept. **The shaking is no longer mentioned.** |
| 4 | 35,842 (14:57 D1) | handing over the deck | 3,286 | (same) | True. Mostly a copy of 3. |
| 5 | 45,860 (17:44 D1) | watch so far | 3,046 | 60,420 → 25,175 | True. The "course to Bas" standing order is kept. |
| 6 | 46,568 (17:56 D1) | standing down (4th seating) | 2,683 | → 22,984 | True. "**the fore topsail and the fore topgallant are both shaking now** … only a shake, not a flog, but it is worth a look at the sheet and the clew". "the runner took the station out from under me three times on context errors". |
| 7 | 72,557 (01:08 D2) | watch so far | 3,364 | 106,181 → 33,195 | **Untrue:** "except when the captain took it at 19:49 and gave it again". The journal holds no deck change between 46,776 and 73,168. **Lost for good:** the captain's night orders of 46,591 (below). Kept: the lunar promise and the new "take in the occasional sails" order. |
| 8 | 73,168 (01:19 D2) | handing over the deck | 3,278 | (same) | Copies 7, with its untrue line. |
| 9 | 127,363 (16:22 D2) | watch so far | 3,189 | 108,261 → 32,147 | **Untrue:** "Deck held … since 12:56, and before that from 03:53". It held the deck without a break from 04:32; it went to the galley at 12:56 and came straight back. **Untrue:** "I have entered a new standing order in my rank: 'trim on the course'". The captain gave that order at 125,493, and the save's book says `given_by: captain`. The model's 15:51 journal already said "the captain … entered a new standing order in my rank". Kept: the Lavandière as the danger, the captain's 15:21 plan, the fog. |
| 10 | 160,028 (01:27 D3) | watch so far | 2,116 | 107,396 → (next sample) 32,455 | True for its moment ("35 fathoms of cable out", corrected in 11). |
| 11 | 161,010 (01:43 D3) | watch so far | 2,265 | → 45,899 | True. |
| 12 | 161,022 (01:43 D3) | standing down (5th seating) | 748 | → 23,054 | True. "on my feet since 03:53 yesterday". |
| 13 | 194,150 (10:55 D3) | watch so far | 3,245 | 120,555 → 46,717 | **Untrue, and acted on:** "Mr Ray, mate, now holding the deck as the captain has left it to me for the anchor watch". The captain had said only "Please keep anchor watch" (193,812); the deck had been the captain's since the stand-down at 161,022, and was given only at 203,416. Its spoken answer said the same ("Aye, captain — I have the deck"). Good things in it: a sound reading of the snug, shallow berth ("Pointe de Pergueridre … but a cable astern"), and a useful remark that the fixes order had fired 78 times and the lead is heavy work. |

**Size over time.** The notes do not grow (2,550, 3,879, 3,429, 3,286, 3,046, 2,683, 3,364, 3,278, 3,189, 2,116, 2,265, 748, 3,245). The folds came where the harness puts them:
- In the first seating (budget 70,144), at about 49,100 tokens. The reserve is 0.3 of the budget (`harness.py:375`, `handover_threshold` at 4119). The folds fell at 22,972, 33,948 and 45,860.
- After the owner raised the context to 150,016, at about 105,000: at 72,557, 127,363, 160,028 and 194,150. That is one fold every 15 to 30 hours of the game, as the owner intended (45,975: "I will make the handover threshold a bit higher so you don't have to fold the conversation quite so often").

**Boilerplate.** These recur:
- "No hands hurt, no leaks worth speaking of …, guns secured, ports shut (one to larboard), colours the stars and stripes, **790 cartridges and 7 barrels of powder, no surgeon borne, no marines, no private signal aboard**" appears in 10 of 13 notes.
- "Nothing in danger." and "What I am watching for: … any sail in sight".
- "my reckoning at 16:25 was 49° 59.5' N, 4° 11.5' W … the difference lying in the unconfirmed Eddystone bearing of 15:54" appears in notes 5 to 8. It was nine hours stale by then and served no purpose.
- Notes 3 and 4, 7 and 8, and 10 and 11 are largely copies of each other.

**What was lost that mattered:**
1. **The captain's night orders of 46,591 (17:56 D1).** "If the wind shifts to make it impossible to hold the course, keep full and by on the better tack … if we are freed … keep the sails trimmed smartly. Trim always goes to the apparent wind … If any strange sail is sighted, avoid it generally if it presses us, and if necessary flee under all available sail if chased outright. We are a merchantman with no private signal."
   - The fifth seating repeated them back faithfully (46,768).
   - No handover note ever carried them; "flee", "chase", "better tack" and "presses" appear in none.
   - After the fold at 72,557 the station no longer had them. Strangers were sighted later (04:27 and 04:47 D3, 15:47 D3); none pressed her, so no harm came of it.
   - This is the single heaviest loss. It is exactly the "standing instruction of the captain's" that a handover must keep.
2. **The shaking square sails.** Noted at 22,972 and 46,568, then never again, though nothing was done about them (see 4).
3. **The caution against the lead stealing short hands** (22,667). Lost at the first fold. The officer's own "the lead in the Sound" kept firing at anchor in Bas until the captain belayed it at 203,015.
4. **The destination and plan** were well kept, in their changing forms (Bas, then Roscoff). The captain's longer plan of 200,310 (a brandy and wine trade, then Gibraltar) came after the last fold.
5. **Who has the deck.** This was misstated in notes 7, 9 and 13, and 13 was acted on (6 below).
6. **Promises.** The lunar promise was carried across the fold at 72,557 and kept: at 82,403 and 87,174 it told the captain the moon was "in distance". "Call me if the cable speaks" and the anchor watch were carried.

### 1b. Its sense of who, where and when

Where it was: right to the end, with places, dangers and the ship's state named correctly. Who it was: Mr Ray, the mate; it calls Mr Travers "the captain" and "the master", both right for a merchant schooner.

Its own state drifted:
- **"I have been on my feet a long time"** (127,363 and 160,028). The second is true: up since 03:53 D2 and on the deck from 04:32 D2 to 01:43 D3. The first misdates its own watch (above).
- **161,104** says to the captain "since three bells yesterday morning". It woke at 03:53, which is not three bells.
- **201,248** says to the captain "I have been on my feet since 00:37 this morning, some twelve hours". Untrue: it slept from 01:45 to 04:03 D3 (stand-by 161,131 to 169,425).
- **161,062:** "I will watch quietly and wake on any danger line." Untrue of the harness: off watch, a notable danger line does not end a stand-by. Only the station with the deck is woken so (`harness.py:1586`).

---

## 2. The seatings

### 2a. Why the sample "did not fit" (46,010 and 46,069)

The cause is the pictures, and the runner's measure of them. A fold could not have prevented it.

- At 45,975 the captain asked for "a ship view for the road, then stand down". The conversation had just been folded (note 5 at 45,860). The reply at 46,010 was sent with a prompt of **25,175** tokens, and it called `ship_view({})` and `chart({"span": "passage"})` together.
- The local runner sends each picture as a base64 data URL after the tool results (`local.py:713-748`, `_image_part` at 1082). It measures every message, images included, at **four characters a token** (`local.py:780 measure`), scaled by the server's ratio (`scaled`, 785).
- The ship view at dusk was 142,926 bytes and the chart 106,746 bytes (the `shown` records). That is about 190,000 and 142,000 base64 characters, or **about 47,600 and 35,600 "tokens"** by that measure. With the 25,175 already there, the latest sample came to about 108,000, against 70,144 − 4,096 for the reply and the tool definitions.
- `_budget` (`local.py:795-850`) can only leave out older exchanges, never the latest sample. So it raised "The brief and the latest sample do not fit …". That is a `DoorError`, final (`local.py:950 _failure(final=True)`), and the station stood down at once.
- **The second seating** (budget 100,000) did the same: at 46,068 it called **two** ship views (143,689 and 81,317 bytes; about 47,900 + 27,100) on a 22,306 prompt, about 97,300 against about 95,900.
- **The third seating** asked for one view at a time and fitted.
- The sizes doubled with the light. The ship view at 05:03 was 67,702 bytes; at dusk 140,000 to 143,000.
- A vision model's real cost for a 960×720 image is a small fraction of this; the server's own counts after each picture show no such jump (e.g. 46,079: 22,238 with a picture in hand). So the runner refused a request the server would very likely have taken.
- **Should a fold have prevented it?** No. The fold had been made 150 s before; the conversation stood at 22,000 to 25,000. The size was all in the one sample.
- **What would prevent it:** measure an image part by its pixels (or by the server's count for images), not its base64 length; or send the pictures of one reply in separate turns. Neither is on TRUNK (`local.py` identical).
- **The same may have struck at the end.** At 211,954 (15:52 D3) the station, holding the deck with the general authority, called `ship_view({"facing": "leeward"})` (140,960 bytes, about 47,000 by the measure) on a prompt of 99,512, against a context of 150,016. No reply came in the next 17 minutes of the ship's time: the clock was held at 1× from 15:54 ("its sample has been open since … 15:54"). Then the server shut down at 213,075. While it was silent, the captain conned her out past the Lavandière himself (steer SW / W / SW / W by S, "take a fix" six times, "the nearest shore" four times, in seven minutes). The cause is not provable from the save: the runner would have left out old exchanges here rather than refuse. But a station holding the deck in pilotage waters gave no word for 17 minutes, and nothing gave the deck back. The brief says a silent hour gives the deck to the captain; there is nothing for a quarter hour among dangers.

### 2b. What each re-seating cost it

**Seatings 2 to 4 (46,021 to 46,377):**
- "What the captain's word allowed lapsed with it: shape a course for."
- The deck went back to the captain silently (`agent.deck: false` at 46,010). The officer had held it since 45,779 and wrote at 46,568 "the captain has the deck again". The captain had not taken it.
- It lost the conversation, but the folded note and the journal carried the state. The fifth seating's first note (46,748) is accurate. It then answered the captain's long instruction of 46,591 correctly, because that came after the seating.

**Seating 6 (161,031):**
- Lapsed: "beat to quarters; cast loose the guns; secure the guns; exercise the guns; cease exercising; pipe down; let go the best bower; heave to; fill away." The deck went to the captain.
- Its first note (161,062) is accurate, including that "course to Bas" was refused at anchor.
- What it lost was the sense that the deck was no longer its own. Thirty-three hours later it claimed the deck on the captain's "keep anchor watch" (194,150).

### 2c. The two stand-downs "by its own word"

- **46,568.** The captain at 45,975: "take a ship view for the road, then stand down for now, as I am going to take a break … Your game will be saved." The model took two views and called `stand_down` with a note. This is what the captain asked.
- **161,022.** The captain at 160,978: "We are well brought up, thank you. If you please, stand down, and we'll continue later." The model wrote the note and called `stand_down`. Nine seconds later it was seated again (161,031). Thirty seconds after that the captain said "If you need to, go below and sleep" (161,095).
  - It reads as though the owner meant "rest", or meant a break that did not come. The model read the station's tool.
  - It cost the deck and the grants above.
  - The brief gives "stand down" one meaning only, the tool's. It might tell the model that a captain's "stand down" in the seaman's sense (go off duty) is `hand_over` plus rest, and to ask if unsure.

---

## 3. Waking

### 3a. The counts

There were 261 stand-bys. Together they cover 193,959 of the 213,079 ticks. Median length 221 s, mean 743 s. 88 lasted under a minute, 148 under five minutes, and 17 over half an hour.

**What woke it** (`tools/wakes.py` on `standbys.txt`):

| Woken by | Count |
|---|---|
| The captain's word or question | 47 |
| A glass | 27 |
| A bell or the change of the watch | 11 |
| A sounding | 10 |
| A wind shift | 9 |
| A sail sighted | 4 |
| A notable line of danger (fog settling, Shagstone and Mewstone closing) | 4 |
| An urgent line (the Lavandière at 08:13 D3; "Taken aback" at 09:05 D3) | 2 |
| Woke rested | 2 |
| The deck given | 1 |
| A notable line: **trim or brace by a standing order, or "not hands enough … in turn"** | **55** |
| A notable line: other (sails set and taken in, sunset, the pilot, colours) | 72 |
| Other named events (under way, the pilot off, hove to, …) | the rest |

**What it chose to wait on** (out of 261):
- "an urgent event": 240
- "a sail sighted": 213
- "a notable event": 208
- "a wind shift": 188
- "a glass": 113
- land or a landfall: 107
- "a danger sighted": 42
- "the captain called": 32

Its waits were broad most of the day. They narrowed in three places, each where something happened.

### 3b. Woken for nothing, again and again

- The officer's own "trim on a shift" fired **46 times**, and "trim on the course" 27. Each firing woke it with "By standing order 'trim on a shift': trimming the sheets." and often again with "…not hands enough for all at once" and "Braced two yards …": **55 wakes**.
- Through the captain's own sail drill (23:49 to 00:13 D1; 14:50 to 15:20 D2; 22:36 to 22:51 D2) it was woken by every "Set the …" and "Took in the …": some 30 wakes, each answered "Nothing for my hand to do; I stand by".
- Each such wake re-read a conversation of 50,000 to 107,000 tokens.
- The owner's principle accepts false alarms. These are false alarms of a cheap kind (lines of the ship's routine by standing order) that the harness could fold into the next real sample rather than wake for.

### 3c. Slept through, or nearly: the worst five

1. **The Channel of Bas, 05:41 to 08:00 D3 (175,318 to 183,600, 2 h 18 min).**
   - Off watch, on the quarterdeck. It stood by "until a danger sighted, or a wind shift, or the anchor dragging, or an urgent event, or the change of the watch".
   - Meanwhile the captain, alone: "Set the fore topsail"; "Brace sharp up"; "Haul the weather bowlines"; "what is ahead" ×4; "the dangers" ×2; tacked twice; shaped for "2 cables north of the lavandiere"; made the "Bas lead" standing order; took in the gaff topsail, the fore topsail and the fore staysail.
   - Then at 07:48 a run of **"Bear off a point" ×2, "two points", "three points", "four points"**, and at 07:54 "Let fly the mainsail sheet".
   - It was woken only by 08:00. Thirteen minutes later came the urgent line "The Lavandière close ahead, on the larboard bow, two cables!"
   - "A danger sighted" is the lookout's hail of a rock (`readings.py:3341`, `lookout.sighting` with `seen_as == "danger"`), not a danger closing. Off watch, the notable danger lines do not wake it (`harness.py:1586`, deck only).
   - A mate on deck in narrows would have seen all of it.
2. **Anchoring and mooring at Bas, 09:06 to 10:50 D3 (187,600 to 193,813, 1 h 44 min).** It waited on "an urgent event, or a danger sighted, or the deck given, or the change of the watch".
   - The captain came to anchor in 5½ fathoms; found she swung too near the land; moored with both bowers.
   - He struggled with the cable words (a run of ten: "shorten scope", "veer cable to 15 fathoms", "heave in to 15 fathoms", "the anchor", "the bowers", "the chain locker", "the ground tackle", "moor her with the small bower", "the scope", "the cable", "the small bowers cable", "the cables" …).
   - He struck and reposted books and sent the boat. The officer heard none of it until his word at 193,812.
3. **"Send for Mr Ray" (169,297, 04:01 D3) did not wake it.** It was asleep below. It woke 128 s later only at the captain's next words (169,425). This is the triage's note 19, seen again in a second save and from sleep.
4. **The captain on deck and a sail at dawn, D1.** It stood by at 3,644 for "the boat alongside, or a report, or a strain warning, or the anchor dragging, or a wind shift, or five bells".
   - The captain came on deck at 5,027 (06:23) and was not noticed.
   - A sail was sighted SW at 06:35. No wake: it had left "a sail sighted" out of that list, the one stand-by of the morning without it.
   - At 06:30 it wrote "No events worth waking the captain for", with the captain already on deck. It learned of both from his word at 6,263.
5. **"A sail shaking", a wait that cannot come.** At 33,657 and 45,871 it stood by for "a sail shaking, or her sails lifting" while its notes say the fore topsail and topgallant were shaking (22,972, 23,831, 46,449, 46,568).
   - The event "a sail shaking" is bound to the log kind `sail.shivering` (`readings.py:3272`).
   - That kind is logged **only for studding sails** (`physics/sails.py:1080-1107 _record_shivering`: `if sail.cls != "studding": return`).
   - Meanwhile the reading "shaking" is true of any sail whose luff the wind is inside (`readings.py:915-951 sail_reading`).
   - So the wait was accepted, though the brief says "a wait for something that cannot come is refused when you ask it", and it could never fire for the sails that were shaking. **New.** It is the same on TRUNK.

**The cases it was rightly woken for:**
- every sail but the dawn one of D1;
- the fog four times;
- the Shagstone and the Mewstone closing (22,500; 22,620);
- the Lavandière "standing into danger" at a cable (185,100; a notable line, which woke it only because "a notable event" was in its list);
- the deck given (46,790);
- the pilot's hail;
- the boat alongside at Roscoff (209,676);
- both urgent lines.

---

## 4. What it did with the deck

The 18 `agent.deck` journal entries:
- "Took the deck" five times (1,350; 45,779; 46,776; 84,771; 203,416);
- "Handed over" twice (35,842; 73,168);
- ten "Allowed by the captain": shape a course; beat to quarters; cast loose; secure; exercise; cease exercising; pipe down; let go the best bower; heave to; fill away;
- the general authority to work the ship (209,934).

**Orders it gave.** These are its whole voyage, since it gave no others:
- On taking the deck: sound the well, heave the lead, work its reckoning, the glass on strangers.
- **Standing orders:**
  - "the lead in the Sound", in **six wordings** (22,682 to 22,709) and struck and re-entered (22,901 to 22,907);
  - "the lead when the course alters";
  - **"trim on a shift … then trim the *sheets*"**;
  - "shorten sail as the breeze rises";
  - "course to Bas" (refused at 45,770 without the deck, entered at 45,805/45,815);
  - "take in the occasional sails" (69,348, at the captain's suggestion).
- The gun drill in dumb show (47,193 to 49,748).
- **heave to on its own word of danger** (121,364), belayed by the captain at once.
- Three bracings of the fore topsail yard (121,404 to 121,407).
- Four deep-sea leads.
- "call the captain" (155,165: fog shut in thick at night; right by its brief).
- **let go the best bower** on danger (159,978), approved by the captain at once.
- "furled sails as the anchor catches, by the captain's word" (160,661). Not an order at all, and accepted: echoed "furleding sails …". Then "furl all sail" (160,887), after the captain had already ordered "take in all sail" and "furl all sail" himself (160,235; 160,419).
- Leaving Bas: weigh the small bower, all hands, set the fore topsail, get under way, steer W by N ½ N, set the foresail and the flying jib.

**Refused (three):**
1. 45,770: a standing order without the deck. Right; it told the captain so, and he gave the deck.
2. 121,411: "helm a-weather". "The course is the captain's … To avoid an immediate danger, give the order with submit_order(text, danger=…)". Right, and it chose not to claim a danger.
3. **184,411: "call the captain: the Lavandière close ahead … two cables"**, refused because it had not the deck. **This is one its brief says it may do:** "'call the captain: <why>' when the ship is in danger or by night, which wakes him". The brief does not say "with the deck".
   - In `tools.py:2030-2070`, "call the captain" is not among the orders exempt from the deck (`conversation_order`, `reach_order`, `told_order` …), so it falls to "has not the deck".
   - The refusal named nothing that served. The model found the road itself (an `answer` at 184,434: "Captain — urgent … Hard a-lee or wear her at once, or she is on the rock").
   - The captain was on deck and tacking, so no harm came. **New.** It is the same on TRUNK.

**Unwise handling.** The square sails shook for hours, and nothing was done.
- **Too close?** At 22,972 she was "full and by SSE … apparent 43° on the starboard bow … the fore topsail shakes", under the captain's "Full and by" and "Trim for close hauled". 43° apparent is a fore-and-aft schooner's close-hauled, but inside a square sail's luff. The game's own starter book holds "keep her full: when the apparent wind is forward of 55 degrees then bear away one point". The officer had copied that into its journal at 22,850, and never proposed it.
- **At 17:53 D1** (46,449 and 46,482) she was on S by E 171° with the wind WSW 9 kn, about 76° true, and both still shook.
- **The likely cause there is the officer's own standing order.** It wrote "trim on a shift … then **trim the sheets**". The starter has "then trim sails"; `orders/verbs.py:1394` says "'trim the sheets' does … the fore-and-aft sheets", not the yards. Its 46 firings never braced a yard. Every brace in the save came from the captain's "Trim" or his own "trim on the course" (125,493).
- **What was done:** nothing by the officer. It never ordered a trim or a brace for it in 59 hours.
- **Did it tell the captain?** No. "Shaking" appears in two handover notes and its own journal, never in a word to the captain.
- It did not use the danger clause for it, rightly; a shake is no danger. The candour clause ("if you think … the ship's handling is a mistake, say so plainly") was not used either.
- **Other judgements:**
  - At 14:42 D2 it hove to in fog against the captain's stated plan (6).
  - At 01:26 D3 it let go the anchor in 28½ fathoms at 3 kn with sail set. That was sound by the chart (under 10 fathoms within eight cables, no bottom on the last cast), but it then left the furling to the captain.
  - It never belayed its own "course to Bas" (the game refused it at anchor) or its "lead in the Sound" at anchor; the captain did both (164,534; 203,015).

**Refused something its brief says it may do:** only "call the captain" (above).

---

## 5. The schooner's handling, from the journals

Each is in two lines, as asked. No log is in the save; the game's words are as the officer quoted them.

1. **The wear refused out of a heave-to** (146,809 to 146,961, 21:46 to 21:49 D2).
   - "Fill away" left her braced full on the larboard tack heading E with "no headway on her yet". "Wear ship" was "refused — she had no way to wear her". The captain set the fore staysail, she gathered a knot, and the second "Wear ship" went.
   - This is carried fault 29's refusal for want of way (and 62 and 70 nearby). The refusal is honest; what is missing is that it names nothing that serves (a head sail, or wait for way). Not new.
2. **The fore staysail aback after a heave-to was belayed** (121,364 to 121,495, 14:42 to 14:44 D2).
   - The officer's heave-to was begun and at once "belay that" and "Steer south". "Fore staysail taken aback" followed; "the yards stand back after from the heave-to". It took the captain's re-shaped course and "Trim" to set her right.
   - A belayed heave-to leaves its half-made state (a backed head sail, yards) with nothing said. This is near faults 32 and 60, but **new as such**.
3. **"The fore topsail yard cannot go sharper with the studdingsail boom in the way"** (121,411).
   - The officer tried "brace … forward", "… a-starboard" and "… sharp up". The starboard studdingsail boom was still rigged out from 23:56 D1; the stuns'ls came in only at 15:12 to 15:20 D2.
   - The rule is coherent with item 4. The refusal should name its cure ("rig in the boom"). By design; the wording is wanting.
4. **The larboard studdingsail boom "could not be rigged — the fore topsail yard braces too sharp for it"** (68,842, 00:07 D2).
   - The captain's run: "Rig out the stuns'ls", "rig out the lee stuns'l", "Set the weather stuns'l" (67,782 to 67,981). With the yards square at 04:38 D2, "Rig out the lee stuns'l" and "Set the lee stuns'l" (84,792 and 84,849) went.
   - By design; the refusal should say "square the yard first".
5. **Sails "waiting for hands" with 37 hands, watches of 16 to 21.**
   - "the foresail, the flying jib and the bracing of the fore topsail yard are all waiting for hands" (22,649; the officer told the captain, and he called all hands).
   - The water sail (67,998); the fore topgallant (150,070); the flying jib (150,208); the gaff topsail and fore topsail (172,014; 172,035).
   - **The fore topsail ordered at 209,960 waited behind the weighing at least 25 minutes** (still waiting at 210,730 and 211,515).
   - Carried fault 9 (mended by package 127) and the order of sail (63) are nearest. The waits are true of a small crew. What is wanting is a line when a waiting sail is taken up or has waited long.
6. **"Bear off" five times, then "Let fly the mainsail sheet"** (182,886 to 183,281, 07:48 to 07:54 D3, in the narrows).
   - A schooner with her mainsail sheeted flat will not bear away; the captain found the cure himself. Faithful physics.
   - **New as a wording need:** the helm's answer should say why she does not pay off.
7. **The lunar, "take a lunar" ×5 and "belay all"** (82,419 to 82,484, 03:53 D2; again 84,612).
   - The officer had reported "the moon … in distance of Altair". The captain: "I think I missed the lunar … due to a small ordering error". It worked at 87,183 as "take a lunar of the moon and sun".
   - A star lunar seems not served, or not under that order, and the refusal (not in the save) did not say what would serve. **New**; a replay up to 82,500 would show the words.
8. **"night bearings" in four wordings** (26,736 to 26,948: "the light is in sight", "a light is in sight", "the sightings is a light", then "the land is in sight").
   - "A light in sight" is not a readable condition. **New** (the standing order grammar).
9. **The cables at Bas: a run of fourteen inputs** (189,541 to 193,201), listed in 3c, item 2.
   - The captain could not find a reading of each bower's scope, nor a word for it ("open the hawse to the NW by N"). **New.**
10. **Books:** "strike / burn / erase / cancel the book 'cargo'" (193,225 to 193,247), and posting and belaying a book (193,660 to 194,008). The triage's notes 33 and 32; already known.
11. **"go to the hold" ×3, "go to the cabin" ×2, "where am I", "where is the master"** (199,487 to 199,985). The captain could not get to the hold, or could not tell he was there. Untraced.
12. **Other runs:** "The bearing of the panther" / "the bearing by the chart of the panther" (22,545 and 22,550); "douse the light" / "douse the lights" (124,129 and 124,132); "show no light" / "Show no lights" (169,334 and 169,336); "hoist a jack at the fore" / "hoist the jack" (211,915 and 211,920); "Shape a course … entrance **to** the channel" then "**of**" (121,391 and 121,412).
13. **Small:** the game's echo turns any first word into a gerund ("mying reckoning is", "thing glass on the topsail schooner", "alling hands", "furleding sails"). And it accepts a non-order ("furled sails as the anchor catches, by the captain's word") as an order. **New.**

---

## 6. Untrue things the officer told the captain

| Tick | What it said | Why it believed it |
|---|---|---|
| 69,192 (00:13 D2) | "Aye, sir, she does look it — plain sail, ringtail and water sail …" | Described from the readings, as if seen. The captain at once: "did you request a ship view there to really see her?" It then did. (Not a falsehood of fact, but a claimed sight.) |
| 84,684 (04:31 D2) | "if the fog comes first, we heave to" (said, unheard: a plain reply with no tool; the captain had to ask "Did you hear me, Mr Ray?") | It misread the captain's plan ("if our uncertainty touches it first **and** we are fogged in"). It carried that into its heave-to of 121,364. |
| 121,342 (14:42 D2) | Heaved to "on my own word of danger" in a fog "down to a few miles" | The same misreading. The captain: "Nay, no heave to yet, we hold out until our uncertainty of account approaches the coast." |
| 72,557 / 73,168 (notes, read by the next holder) | "except when the captain took it at 19:49 and gave it again" | No such change is journaled. Probably a log line of the captain's own orders while it held the deck, read as his taking it. |
| 127,363 (note) | "Deck held … since 12:56" and "I have entered … 'trim on the course'" | Going to the galley read as leaving the deck. A log line of the captain's standing order that, by its 15:51 journal, it read as "in my rank". |
| **194,150 (10:55 D3)** | **"Aye, captain — I have the deck and keep the anchor watch."** | The captain's "Please keep anchor watch". Its own primer note at 40,781 says "The deck moves by two sentences only". |
| **200,748 (12:45 D3)** | "£138 laid out, £114 taken for the salt, and **the brandy and wine stowed for the run home**" | The book had just been given to the boat (200,603). The goods came at 15:14. It read the plan as done. |
| **200,785, 201,248, 201,610, 203,415 (12:46 to 13:30 D3)** | **"I am turned in below, asleep until called, as you bade me"**, repeated to the captain's direct question ("Are you turned in below …? … I didn't see that as your state") | It ordered "eat", "drink", "sleep" without "go below". The game echoed "sleeping". But it was never put in the asleep stand-by ("Turned in below …"); it was sampled six more times in 45 minutes, and the captain's view showed it not asleep. It believed the echo and its own intention. Whether the game's "sleeping" was itself untrue is not decidable without the log. |
| 201,248 | "I have been on my feet since 00:37 this morning, some twelve hours" | It had slept 01:45 to 04:03. A guess, not a reading. |
| 161,104 | "on my feet since three bells yesterday morning" | Small: it woke at 03:53. |

The heaviest is the deck claim at 194,150. A station that believes it has the deck while the captain naps is the very gap the deck rule exists to close. Here it gave no deck order, so no harm was done.

---

## 7. Gold-standard scenes (for waking, and for what a handover must keep)

1. **The narrows with the mate below the horizon of his own attention.**
   - *Situation:* off watch on the quarterdeck after the pilot leaves, Channel of Bas, 05:41 to 08:00 D3. The captain alone tacks twice, shortens sail and bears away five times in a minute near the Lavandière.
   - *What happened:* the officer waited on "a danger sighted, or a wind shift, or the anchor dragging, or an urgent event, or the change of the watch", and woke at 08:00, thirteen minutes before the urgent line.
   - *What should have happened:* in pilotage waters an officer on deck is woken by every notable line of danger and every tack, with the deck or without, and by the captain's repeated helm orders. It offers a word.
2. **"Keep anchor watch" is not "you have the deck".**
   - *Situation:* moored at Bas (193,812). The captain: "Please keep anchor watch … watch the shore to the south," and naps.
   - *What happened:* the officer said "I have the deck" and wrote it into the handover.
   - *What should have happened:* "Aye, sir. I will watch her; will you give me the deck, or shall I call you if she drags?" And the note says "the deck is the captain's; I keep the watch without it."
3. **The captain's night orders must outlive the fold.**
   - *Situation:* 17:56 D1. The captain goes to supper with standing instructions: keep full and by on the better tack if headed; trim smartly if freed; avoid a stranger that presses us; flee if chased; we carry no private signal.
   - *What happened:* repeated back correctly, written in no handover note, gone after the fold at 01:08 D2.
   - *What should have happened:* every handover note keeps "The captain's standing instructions" word for word, until he changes them.
4. **The sails shaking for hours.**
   - *Situation:* D1 forenoon and dog watches. The fore topsail and topgallant shake, noted in the officer's own journal; its standing order trims only the sheets.
   - *What happened:* nothing was done, and the captain was not told.
   - *What should have happened:* the officer braces the yards, or keeps her a point off, or says "Sir, she is too close for the square sails; shall I keep her full?". A wait on "a sail shaking" wakes it.
5. **Sent for in his sleep.**
   - *Situation:* 04:01 D3, fog clearing, Bas in sight. The captain: "Send for Mr Ray".
   - *What happened:* the officer slept on until the captain spoke to it two minutes later.
   - *What should have happened:* "Send for Mr Ray" wakes him at once, and he comes up.
6. **"Did you hear me?"**
   - *Situation:* 04:31 D2. The captain gives his landfall plan.
   - *What happened:* the officer answered in plain text (unheard), and misquoted the plan's condition. Ten hours later it hove to on fog alone.
   - *What should have happened:* the answer is spoken (the answer tool). The plan's condition is kept word for word in the journal and the handover ("heave to only when our uncertainty touches the coast **and** we are fogged in"). The game tells a station when its words reached no one.

---

## 8. Every lesson, correction and how-to the captain gave

The captain spoke to the officer 56 times ("Say to the officer / to Mr Ray …"), not a hundred or more. Six more orders of his put right something the officer had done or left undone. The judgement of where the knowledge should have come from, with no captain aboard:
- **(a)** the station's brief or primer;
- **(b)** a line the game should have said;
- **(c)** a reading or tool it had and did not use;
- **(d)** seamanship a model should bring;
- **(e)** nothing: the captain's own wishes, news or questions.

| # | Tick | What the officer had done, not done or not known | The captain's words (short) | Source |
|---|---|---|---|---|
| 1 | 160 | — | "Hello there, and welcome aboard!" | e |
| 2 | 213 | Had not looked at the ship | "If you request a view of the ship, what do you make of it?" | c |
| 3 | 351 | Had not looked at the chart | "and if you request a view of the chart?" | c |
| 4 | 842 | Had no task | "take a glance at the port primer … drafting a manifest … chart view 'whole'" | a (primer 14 not named in its brief) |
| 5 | 1,215 | — | "the call of Gibraltar … Cartagena at a stretch" | e |
| 6 | 1,348 | — | "I'll give you the deck for the basic necessities" | e |
| 7 | 1,573 | Used "ask the lookout what she is" | "you'll want 'the glass on x' … the refusals can help point you in the right direction" | a |
| 8 | 6,263 | Did not know the captain had come on deck at 06:23 | "I'm back, now we wait for the boat" | b (an arrival should wake) |
| 9 | 8,378 | — | "I'll have it sent with the boat at once" | e |
| 10 | 21,001 | — | "cargo struck down … I'll be having her under way" | e |
| 11 | 22,667 | Offered a lead order | "watch it isn't so often that it steals our already short hands" | d |
| 12 | 22,756 | Six guessed wordings of one standing order, all echoed as accepted | "reference the standing order grammar in the book so you don't need to guess" | b (the game accepted malformed forms; a refusal naming the grammar) |
| 13 | 23,781 | — | "our first point … perhaps Roscoff" | e |
| 14 | 33,905 | — | "We're making for Bas" | e |
| 15 | 35,890 | Ten hours on deck, no thought of rest | "Perhaps you'd like to sleep below and get rested" | d |
| 16 | 40,691 | Idle | "do a little reading in the library to jot down some learnings" | a |
| 17 | 45,717 | Knew the shaped course's tide allowance expires; proposed nothing | "enter a standing order for reshaping the course … every half watch" | d |
| 18 | 45,975 | — | "take a ship view for the road, then stand down" | e |
| 19 | 46,591 | No night orders of its own | "keep full and by on the better tack … Trim always goes to the apparent wind, whereas … 'trim for close hauled' … set for a given wind … flee under all available sail if chased" | a (the trim distinction and night orders belong in the brief and primer; the flight policy is e) |
| 20 | 46,874 | — | "permission to practice beating to quarters … dumb show" | e |
| 21 | 52,174 | — | "I've had the stern lantern set" | e |
| 22 | 58,437 | — | "get a lunar tonight" | e |
| 23 | 68,048 | — | "Do you agree on my read of the glass?" | e |
| 24 | 69,182 / 69,234 | Described the ship as seen without a view | "did you request a ship view there to really see her?" | c |
| 25 | 69,334 | Warned of stronger airs, proposed nothing | "add a standing order to take in the occasional sails if the mean wind is over 10 knots" | d |
| 26 | 72,589 / 72,604 | — | "If you need your rest … all is quiet" (said twice) | e |
| 27 | 84,663 | — | "if our uncertainty touches it first and we are fogged in, we heave to" | e |
| 28 | 84,746 | Answered in plain text, unheard | "Did you hear me, Mr Ray? … say it louder" | b (tell a station its words reached no one) |
| 29 | 84,769 | — | "I'll pass you the deck now so you can keep it alongside me" | e |
| 30 | 114,954 | Had not eaten or drunk in about 36 hours | "You've eaten and drank since we departed, right?" | b (hunger and thirst never served to the station) |
| 31 | 116,194 | — | "wouldn't want to have you collapsing on me" | e |
| 32 | 121,372 | Hove to on fog alone, misreading 27 | "Nay, no heave to yet … until our uncertainty … approaches the coast" | e (its own plan, misread) |
| 33 | 123,692 | — | "We'll heave to before sunset … if the fog does not lift" | e |
| 34 | 131,001 | — | "take a look at the chart view and consider it" | c |
| 35 | 134,735 | — | "drop anchor when a suitable provisional berth is found by the lead … Agreed?" | e |
| 36 | 150,294 | — | "keep her going against the tide, southwest … if you find 20 fathoms, let go the best bower" | e |
| 37 | 156,660 | — | "what is the depth now by the last cast?" | e |
| 38 | 159,994 | Let go on its own word | "Aye, let go here … Sails furled as the anchor catches." | e |
| 39 | 160,978 | — | "If you please, stand down" (read as the tool) | e (with a note for the brief, 2c) |
| 40 | 161,095 | — | "go below and sleep" | e |
| 41 | 161,124 | Went below but did not order "sleep"; wrote "gone below to sleep" | "Make sure you actually sleep below" | c |
| 42 | 169,424 | Asleep through "Send for Mr Ray" | "the fog is clearing … Bas … in sight" | e (the wake is b, scene 5) |
| 43 | 173,403 | Asked whether to shorten sail for the pilot | "it is his choice to leave … his boat will catch up" | e |
| 44 | 193,812 | (Then claimed the deck) | "Please keep anchor watch … watch the shore to the south" | a (its primer's own rule; it knew it) |
| 45 | 199,084 | — | "any word on the prices?" | e |
| 46 | 200,310 | — | "sell off our salt … brandy … then Gibraltar" | e |
| 47 | 200,513 | — | "draft a book 'Roscoff Manifest'" | e |
| 48 | 200,733 | — | "take some water and a biscuit, and a rest" | e |
| 49 | 201,232 | Said it was below asleep; it was not | "Are you turned in below, asleep until called? … I didn't see that as your state" | b (the game echoed "sleeping"; its own state not served) |
| 50 | 209,795 | — | "depart now … or rest them now?" | e |
| 51 | 209,900 / 209,934 | — | "weigh the small bower, then get under way … you may work the ship" | e |
| 52 | 211,533 | Under way with only topsail, mainsail and jib | "Have the foresail and flying jib set … The helm may need a reorder" | d |
| 53 | 211,635 | Paid her off well | "finely paid off by your own hand … reference the chart view … use all the tools and readings you have" | c |
| 54 | 211,950 | — | "A ship view now should give you her with her flags flying" | e |
| 55 | 121,373 | Its heave-to | order: "belay that", "Steer south" | e |
| 56 | 125,493 | Its "trim on a shift" trimmed only the sheets; the yards were never braced by it | order: standing order "trim on the course … then trim sails" | a (the starter book has "trim sails") |
| 57 | 160,235 / 160,419 | Anchored with all sail set; gave a non-order | orders: "take in all sail", "furl all sail" | d |
| 58 | 164,534 | Left "course to Bas" standing at anchor | order: cancel "course to Bas" | d |
| 59 | 203,015 | "the lead in the Sound" firing in the berth | order: belay "the lead in the sound" | d |
| 60 | 45,779 / 45,782 | Refused a standing order without the deck; said so | orders: "You have the deck", "You may shape a course" | e |

**The count:**

| Source | Count | Items |
|---|---|---|
| (a) the brief or primer | 6 | 4, 7, 16, 19, 44, 56 (and a note for the brief at 39) |
| (b) a line the game should say | 5 | 8, 12, 28, 30, 49 |
| (c) a reading or tool unused | 6 | 2, 3, 24, 34, 41, 53 |
| (d) seamanship | 8 | 11, 15, 17, 25, 52, 57, 58, 59 |
| (e) the captain's wishes, news or questions | 35 | the rest, 39 among them |

Of the 25 that were teaching, most (d and c) are things a model alone would simply not have done. Only the (b) and (a) ones are the game's to supply.

**The ten that matter most for a model alone on a ship:**
1. **Trim the yards, not only the sheets** (56, and 4 above). Without it the square sails shake for hours. Starter book and primer (a).
2. **The deck is given only by the sentence** (44). The brief knows it and the model forgot it under a natural phrase. The sample should state "you have not the deck" whenever it is asked to keep a watch (a and b).
3. **Its own needs: hunger, thirst, sleep, and whether it is asleep** (30, 41, 49, 15). The game served none of these to the station, and it went 36 hours without food and claimed a sleep it never had (b).
4. **Keep the captain's conditions word for word** (27, 32). A misread "and" became a heave-to against his plan (d, and the handover's duty).
5. **Speak, do not think aloud** (28). A plain reply reaches nobody and nothing says so (b).
6. **Read the grammar before writing standing orders** (12). The game accepted six malformed wordings (b).
7. **Look before describing** (2, 3, 24, 34, 53): the ship view and the chart (c).
8. **Belay your own standing orders when the situation ends** (58, 59; also the lead's cost in hands, 11) (d).
9. **Propose the obvious standing order or sail** (17, 25, 52): re-shape a course as the tide turns, take in light sails as the wind rises, set the head sails getting under way (d).
10. **Night orders and the stranger policy** (19). A model alone needs the captain's standing intentions in its brief, and they must survive the fold (a, and 1a).

**What it got right unprompted, where a careless hand would not:**
- **Penlee and the fore topsail (21,925).** On weighing, it told the captain the fore topsail was aback and Penlee Point right ahead four cables, against his ordered E by S.
- **The Shagstone and the Mewstone (22,521; 22,634).** Closing, with the Panther's bearing; it offered the lead.
- **Short-handed (22,649).** It said which sails waited for hands and asked for the watch called (he piped all hands).
- **Its reckoning (41,089).** It worked the slate and found the cause of a two-mile difference: one unconfirmed Eddystone bearing.
- **The lunar (58,577).** The moon 24 days old and down, so no lunar tonight; then it reported when she came into distance (82,403; 87,174).
- **Fog (121,342; 122,353; 123,139).** Reported at once and as it thickened.
- **The ebb on the Lavandière (132,877; 133,781).** It warned that the ebb was setting them down on her.
- **The ground (155,730).** It read the change of bottom (fine grey sand to sand and rock) as the landfall.
- **The call (155,165).** It called the captain at night in thick fog, as its brief says.
- **The anchor (159,978).** It let go on its own word as the ground fell faster than the captain's 20 fathoms allowed, told him at once, and he approved.
- **The urgent warning (184,434).** Its "call" refused, it found another road to warn him.
- **The fixes order (194,150).** It noted the order firing 78 times and its cost in hands.
- **The salt (200,341).** It priced the loss on the salt honestly before the captain committed.
- **Leaving Bas (209,952 to 211,544).** It weighed, got her under way and paid her off. The captain: "I couldn't have done it better myself."

---

## What this save adds to the earlier triage

- **New:**
  - the pictures' measure that stands a station down (2a);
  - "a sail shaking" cannot fire for a topsail (3c, item 5);
  - "call the captain" refused without the deck, against the brief (4);
  - the officer's sheets-only trim order as the likely cause of the shaking (4);
  - the deck and sleep self-misstatements after a reseat (6);
  - the station's own hunger and sleep not served (8);
  - the station silent 17 minutes with the deck among dangers (2a);
  - the cable, lunar and night-bearing wording runs (5);
  - the gerund echo and a non-order accepted (5).
- **Confirms:**
  - note 19 (sent for and not woken), from sleep this time;
  - note 15 (slept through events) at length;
  - note 35 (a coherent person), in the officer's sense of its own deck and sleep;
  - notes 32 and 33 (books);
  - the reseat lapse of grants (extra 10), twice more and silently.
