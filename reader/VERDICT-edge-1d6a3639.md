**NOT YET** on 1d6a3639 (carried fault 399, beside its parent f6d6fd3d). The fault itself is mended: no ship with a station held in her was put out in any scene I made. But a trader whose voyage ends in port with an officer aboard now sells the same cargo again every minute. One must, one should.

Python 3.11.18, scripted stand-ins only. No file of the game was changed. All tried unless marked read.

## In plain words

- A model captain can sail over the edge of the region. The ship is there afterwards, and answers orders.
- With nobody aboard, the business is exactly as it was.
- If a merchant ship reaches port, sells her cargo and has no voyage home, she used to be gone. With an officer aboard she stays, and sells the same forty tons again each minute.

## MUST

**M1. A cargo is sold again every minute.** By typed orders, in a world whose only port is Brest:
`ship: a merchant brig "Nancy" of France at 48 19 N 4 40 W, bound for Brest, intent: trade 40 tons of tin from Falmouth to Brest`

| | the parent | 1d6a3639 |
|---|---|---|
| nobody aboard | sold once, £270 to £162; gone | the same |
| a model officer aboard | sold once, £270 to £162; gone, the officer in no ship | **sold 197 times in about three hours, £270 to £135; there still** |

- Every other sale of tin at Brest, the player's too, meets that price.
- **When:** she sells, no cargo there is worth the carrying, and the port she came from is none of this world's. Most traders have a home port and sail home empty, so it is uncommon. Three shipped scenarios have Falmouth and Plymouth alone, and there a trader from Brest would do (read).
- **Cause (read):** `FarCaptain._in_port` marks the voyage done and asks to be put out. She is kept, and the next minute it goes down the same road and calls `transact`, which sells before it finds that there is no voyage home. `put_out` used to end it.
- The builder's test puts `transact` out of the way with one that sells nothing, so it does not meet this.
- **Least mend:** at the top of `_in_port`, where the intent is done already, ask `put_out` and return.

## SHOULD

**S1. An officer's ship whose course ends at sea inside the region is not put out when the officer lets go.** She was given `lie_to` for ever while the officer was aboard; nobody takes that back. A day after, she was still lying to, half a degree to leeward, her trade never taken up. The new words say that she "is put out when the last of them has let go". Past the edge she is, within a minute, and in port within ten.
- For a captain it is so on the parent already. For an officer it is new: she was gone.
- **Least mend:** when nobody holds a station and her plan is only that `lie_to`, take it away, and let her course run out as before.

## What I tried

**Over the edge.** A trader the business drew, at 49.2 N, off the western edge at 7 W; then 20 minutes and 6 hours more far off, or an hour more awake.

| Held by | far off | awake |
|---|---|---|
| a captain: `steer west`, `heave to`, a course that ends out there | there | there |
| a captain paused, or with the deck lent | there | in the world, but not past the edge: see below |
| an officer: a course west, a course that ends out there | there | the same |
| a visiting captain, with a station | there | the same |
| nobody | gone, "left at the edge" | not kept awake |

- Awake, with nobody's hand on the helm but the game's own, she turned back east before the edge, so those four did not try the rule.
- On the parent, with a captain, an officer, a visitor and a paused captain just past the edge: each gone in the same minutes.
- **She is where the game says.** The body on the sea and her hull give one position. After six hours out, `steer east` was taken and an hour later she was six miles nearer.
- **Let go for good:** out there and bound away, gone within one minute, the end recorded. Brought about and bound inside, she stays, which is right.
- **Sailed there by orders alone:** the *Nossa Senhora da Conceição*, from 6.95 W, `steer west` by her own model. On the parent, gone at 7.03 W. Here at 7.10 W and sailing, and saved there: the checkpoint, the transcript and the acts are as played, in every ship's log and in her place.

**In port.** A trader with a cargo home sells once and sails, with an officer or without. A passage ended: she lies there, and goes when the officer lets go. The player a visitor in a drawn ship whose passage ends in port: she is there still, and the player in her.

**With nobody aboard: the same.** The Channel with the business on, two days, on both trees: 37 ships drawn, 6 gone in at port, 5 left at the edge, 27 on the sea. One digest over every drawn ship's end and its tick, every body's place, plan and story, and our own log.

**An older save,** made on the parent after the ship was lost: the loader says that another build wrote it, and that it goes on, or is replayed, "under this one's rules". That is true. It does not say that the replay may part.

## FOR LATER

- The same on the trunk: a captain who heaves to inside the region and stands down leaves the ship lying to for good. S1's mend would cure it.

## NOT UNDER READING

- An officer alone in a ship whose voyage is over: she lies in port, and nobody says so. No worse than its builder says, but for M1.

## Tests

`test_crews --slow`, the ten by `edge`, `voyage_done`, `paused` and `put_out`, the commit's six among them: 10 passed.

## Not checked

- A ship awake and past the edge with an officer, a visitor or a paused captain: read, since the rule asks nothing of whether she is awake.
- The shipped scenarios' own days: I compared the business in a world of my own.
- A fisherman's whole trip with an officer aboard: she came home and lay in port, and my time ran out before the officer let go.
- A real model. The rest of the suite.
