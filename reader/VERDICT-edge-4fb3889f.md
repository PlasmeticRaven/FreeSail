**NOT YET** on 4fb3889f (carried fault 399; the delta over 1d6a3639). My earlier must and should are both closed, and the player is safe in her. But a ship under way on a new course is now put out of the world when her captain lets go. One must, no should.

Python 3.11.18, scripted stand-ins only. No file of the game was changed. All tried unless marked read.

## In plain words

- The forty tons are sold once, and stay sold once.
- A ship whose voyage is over goes when the last station in her is given up.
- If a model captain has meanwhile taken her to sea again, she goes just the same, from under sail.

## MUST

**M1. A ship under way on a new course is lost when her captain lets go.** Far off, as orders and stand-downs:

| | 1d6a3639 | 4fb3889f |
|---|---|---|
| **In port:** the brig Nancy's passage ends at Brest, a model officer aboard. A model takes her captain's station and orders `shape a course for Falmouth`: taken, she sails. The officer stands down. Four hours on, the captain does | sails on | **gone within two minutes**, her course still in her plan |
| **At sea:** her course ends under the officer; then the same captain, the same order; the officer lets go, then the captain | sails on | **gone**, at 49.225 N 6.246 W |
| **At sea:** the same, the captain letting go first and the officer an hour later | sails on | **gone**, at 49.286 N 6.151 W |

- **Cause (read):** nothing but another intent takes `Intent.over` off, and a captain's course is a plan, not an intent. `Vessel.tick` then puts her out as soon as nobody holds a station in her, whatever she is about.
- **Least mend:** take the mark off when whoever commands her gives her a course; or ask `voyage_over` only of a ship whose plan is still the one she was kept with (at her anchor, or lying to).
- A new intent does take the mark off: she stayed.

## Closed

- **My must.** Nancy, 40 tons of tin, by typed order, an officer aboard: 40 sold at the voyage's end, 40 four hours after. Her log since then held the bells and the officer's own waking and standing by in the lines I printed (the first eight), and no line was added to her story. The officer let go by its own reply: she was gone, and still 40 sold. The last lines of our own log say nothing of it.
- **My should.** A course ended at sea, the officer then let go: gone. On 1d6a3639 she lay to for good.
- **Saved while she is kept, and saved again after she is gone.** By checkpoint, by transcript and by acts: the same logs and the same 40 sold each time; the same ship at the same place while kept, and no ship after.

## The player in her

Sent over by the boat to a trader the business drew, then far off for an hour:

| | seated as our officer | our captain, with no seat |
|---|---|---|
| at the voyage's end in Brest | kept | kept |
| past the edge | kept | kept |
| back in our own ship (moved by my script, not by the boat) | she goes within three minutes | the same |

## Your question: is any ship kept that should go?

- **A ship nobody is in, after the station is released:** I found one kind, and it is older than this work (the one line below). After an officer or a visitor she goes within a minute past the edge. After a captain paused there, the same. After a captain whose passage ended in port, she goes too.
- **After a captain past the edge who last steered east,** she stays, and sails back east into the region. That is right.
- **The player's own ship, far off, the player out of her:** she stays in the world, and I think she should. She has no captain's intent, so she can never be marked over. Two hours far off, lying to. My script tried to move her past the edge and she did not go there, so her own edge is not tried.

## FOR LATER, the same on the trunk

- A captain's course that ends at sea, or a captain's `heave to`, and the captain then let go: she lies to for good.

## What else I ran

- `tests/test_crews.py` with the slow ones, one worker, on 3.11: all passed, none of its own failing.
- Nobody aboard, one day of the business, 4fb3889f beside 1d6a3639: 30 ships drawn, every end, place, plan and log line the same.
- The edge again far off: a captain five ways, an officer two, a visitor, and nobody. Every held ship was there after six hours; the one with nobody aboard was gone.

## What I did not check

- The new course given by the player from her captain's seat, rather than by a model: by the cause it would be the same.
- A save made while she sails on her new course: it waits for the mend.
- The edge scenes with her awake (tried on 1d6a3639, not again here).
- The whole suite; Windows; a real model.
