PASS

# 96c23cc1 on `claude/pkg-134-anchor`: the prize named again, the order to anchor first (313), and "gone in"

Read and run at that hash, Python 3.11, beside 590287e1 and the trunk f35ec208. Every model in it is a script; no agent program was started, no model's API called, no consent file touched. My scripts are in `anchor-31/`.

**MUST: none.** Two shoulds, both on this tip's own new lines.

## THE FIVE CLAIMS

**(a) The old marks: does what it claims.** (Sailed.) My trader, detached off Plymouth and asleep since, goes in, trades to Falmouth, and on her third voyage is laid by "50 00 N 4 57 W" and the offing of the Lizard, with no leg over the land; on 590287e1 the same script crossed it. M3 is as it was: far at 52 minutes, at anchor in the road by 67, never back to sea. The builder's tests of the marks fail on 590287e1 and pass here. *What "once" costs* I did not sail.

**(b) The court: does what it claims.** (Run.) My save of 76922d3c with the day gone and the job spent: opened here by its checkpoint, the court is set again within the hour, and when the day comes she is condemned and £2,143 paid. The salvage, the reserved fourth and the ship retaken: by the builder's tests, each of which fails on 590287e1.

**(c) Let go asleep in company: does what it claims.** (Sailed.) The Amazon standing in for Falmouth with the prize asleep in her company. On 590287e1 the prize is gone from the sea in the minute she is let go, and the player is told "to make her own way into Falmouth". Here she has a plan in that minute, and lies in the road 91 minutes after, the court's day set.

**(d) The order to anchor first: does what it claims.** (Played.) Nine scenes each on a merchant brig and a frigate, beside the trunk; a tenth, the lunar, was refused for want of a moon.

| merchant brig, seconds to the anchor let go | trunk | here |
|---|---|---|
| "brace sharp up", "let go the anchor" | 393 | 125 |
| "set the topsails", "let go the anchor" | 1372 | 125 |
| topsails, jib, lead, "let go the anchor" | 1474 | 125 |
| topsails, lead, "come to an anchor" | 699 | 247 |
| all plain sail, log, "let go the anchor" | not in 30 minutes | 322 |

- *Is anything put off never finished?* I found none. In every scene the work put off was taken up when the anchor was down, or was dropped with its line when she rounded to. In one, all plain sail, the hands were still at the setting when I stopped, 30 minutes on, with none of it held. What gives its hands up is bracing and sail work and nothing else: I listed every work that is done by steps, and there is no pump, boat or repair among them.
- *Is the officer told?* What is put off: yes, a notable line for each. What is dropped: a line in the log, yes; but see S1.
- *"An order that is refused puts off no cast"* holds for one refused when given. One that waits its turn and is refused then ("Could not let go the best bower: the best bower is down already") has already cost the cast. The line for it is there, and I ask for nothing.
- `dispatches-falmouth` I did not sail.

**(e) "Gone in": does what it claims.** (Run, port by port, for a British captor in June 1805.) At Brest, Lorient, Vigo and the other hostile ports: nowhere. At the rest: within two miles of the road or the mooring. *Unearned?* To the player, no: at the twelve ports not hostile in the scenarios I opened I tried every 15 degrees round the road at a mile and at 1.9, and found no place where the land is not also within three miles, so the land's own reason is given first. To a holder of the prize, yes, once: S2. *Left unsaid?* Inside the Tagus, from two miles in to two miles short of the mooring, the word is not said of a captor who has gone in. The land lets the prize go there all the same. The trunk says none of this, so nothing it rightly said is lost.

## SHOULDS

**S1. An officer who waits for a sounding is not told that his cast was dropped.** (Played.) A scripted officer has the deck, orders "heave the lead" and stands by until "a sounding". A minute after he took the deck the captain orders "come to an anchor", or "let go the anchor". The cast is dropped, all hands are called, the anchor goes down, and the officer has no turn in the 80 minutes I sailed on. On the trunk the sounding came, at 354 seconds, and woke him before the anchor was let go. His wait ends at eight bells at the latest (read). The line is also "routine", where a belayed brace's is "notable".
*Least mend, not built:* a stand-by for a sounding ends, too, when a cast of the lead is dropped for an anchor, with that line for its reason; and the line is made notable, as the others of its kind are.

**S2. The holder of a prize is told that his captor is gone in when he is only passing.** (Played.) The Amazon stood east past Falmouth, 1.8 miles outside the road, and on out to sea. A scripted captain of the prize was told, urgently, "Amazon is gone in to Falmouth, and we are bound for Plymouth." 590287e1's rule does not reach that far out. The game's own word for a ship in port leaves it to the asker whether she lies at an anchor (`Ports.in_port_at`), and she was under way.
*Least mend, not built:* of a captor under way, say that he "is close off Falmouth"; "is gone in to" only within the road. The rule that lets her go need not change.

## FOR LATER

Nothing new.

## WHAT RAN

- `test_prize_home`, `test_anchor_first`, `test_prize_court`, `test_squadrons`, with their slow tests, 2 workers: 95 passed. `test_anchor`, `test_anchor_words`, `test_evolutions`, `test_take_up_at_anchor`, fast tier: 148 passed. `ruff check .` and `ruff format --check .` clean.
- This tip's new tests of the marks, the court, the retaken ship and the prize asleep, put on 590287e1's code: 14 failed of 14.

## NOT CHECKED

- The eleven days; St Malo; what "once" costs; the pinned figures.
- The tests of (d) against the trunk; the lunar in play (no moon in my scene).
- Saves made on 590287e1; a prize's saves on this tip.
- Ports of scenarios beyond the six I opened; other nations than the British; other years.
- The mends of S1 and S2. The rest of the suite, the truths at large, the browser.
