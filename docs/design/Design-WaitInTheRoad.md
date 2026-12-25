# A captain who waits in the outer road for the tide (carried fault 312)

A design, one page, by package 134's builder.

**Decided:** the lead ruled on it on 25 December 2026 at 02:05 UTC (carried fault 312): THE 19 PORTS whose anchorage is beyond the reach of the road, built as this page designs it. **Not yet merged:** everything under "The design" is what is to be, and "What happens today" is the trunk.

The ruling it answers (the lead's message of 25 December, 00:11): "a captain who has anchored in an outer road TO WAIT FOR THE TIDE is not in port: he weighs and goes up on the next tide that serves."

## What happens today

A captain bound for St Malo at the wrong tide anchors in the bay of La Fresnaye, nine miles from the road, and his log says why: "the tide does not serve to enter St Malo". As soon as the anchor is down he counts himself in port. His voyage is marked done, and he lies there for good. Two things cause it, and each is enough by itself:

1. **"In port" asks only where she lies.** The captains' tables hold one rule for it, "anchored in port": an anchor down, within reach of any of the port's places. The outer road is one of those places.
2. **Were he to wait, nothing would weigh him.** The book for a ship at anchor has an order for it, "the tide to go in". It fires only at the turn of the tide, and only if that turn falls by day with the visibility readable. In a scenario with a wind of its own and no kept weather it can never fire ("no weather is kept in this scenario"). At Brest the turn came at night, and was let go by.

**It was laid down once already,** in package 45's own rules, written from the owner's notes. Item 3 (b): "at anchor within the port's reach he is in port and does his business from the road by the boat ...; waiting for the wind to go further in is only for a port whose anchorage is beyond the reach". The first half was built. The second never was.

## The design

1. **A wait is known by its own reason.** Where the captain anchors to wait he already says so. He keeps that: the port he waits to enter, and whether for the tide or the wind. An arrival has no such note. He stops for the wind at an inner mark too, short of the anchorage, by the same words; he keeps the reason there as well, so that one rule weighs him from both.
2. **He is not in port while he waits, if the port's anchorage lies beyond the reach** (`reach_nm`, two miles unless the port's file says otherwise). His state is "at anchor", and his voyage is not done. Where the anchorage is within the reach he is in port, as today.
3. **He weighs himself,** as he already does to leave a port. He looks once a minute and goes when all of these hold: the tide serves by the port's file, it is day, he can see a mile, at least three hours of that tide are left, and, if he waited for the wind, the leg he stopped at now serves. The book's order at the turn is left as it is, for a player who loads the book.
   **When he weighs, the mark he waited at is counted reached.** Without that he shapes for the road, now a mile astern, while the pilot steers in: she had two masters in the first trial, and struck.
4. **If the tide does not serve in his day he waits for the next.** In summer some tide always serves. In December the day is about eight hours in the Channel, and by my reckoning about one day in ten has no such tide. He lies in the road that night and goes up the next day.
5. **If he can never go** (the wind foul for days, or a tide table with no tide that serves), he waits. After two days he says so in the log, once a day. He does not turn to another port by himself.

**Three hours** is a judgement: the longest run, Setubal's 10.7 miles, takes a merchant brig about two and a half hours at four and a half knots over the ground.

## What it changes

**The ports.** Of 127, counted from the port files of the stage 58e508f7, the outer road is the anchorage at 73. It lies apart at 54, and at 35 of those the anchorage or the mooring is within the reach. **At 19 it is beyond,** and only these change. All 19 are entered on the flood by their files:

| Port | Miles from road to anchorage | Port | Miles |
|---|---|---|---|
| Setubal | 10.7 | Poole | 3.6 |
| Lisbon | 9.6 | Ferrol | 3.4 |
| St Malo | 9.4 | Algeciras | 3.4 |
| Brest | 8.1 | the Havre | 3.2 |
| Vigo | 7.1 | Cadiz | 3.1 |
| Paimboeuf | 6.0 | Port Mahon | 2.5 |
| Rochefort | 5.2 | Torbay | 2.2 |
| Lorient | 4.5 | the Alfaques | 2.2 |
| Portsmouth | 4.2 | San Fiorenzo | 2.0 |
| Royan | 3.8 | | |

**A trader at one of these no longer trades from the road.** Today she sends her boat for the prices and her goods from there: three miles at Cadiz, eight at Brest, eleven at Setubal. She will go up first and trade at the anchorage. Her voyage takes up to a day longer.

**A captain's voyage ends later** at these ports, when she lies at the anchorage. Four shipped scenarios have a captain bound for Brest, and all four are to be sailed old beside new:

| Scenario | Who is bound for Brest | In her first 24 hours |
|---|---|---|
| `directed-passage`, `merchant-intent` | the merchant ship herself | comes to some 24 miles from the outer road and no nearer |
| `captive` | the Didon, frigate, in full detail from the start | some 20 miles |
| `the-channel-observed` | the Harpy, "run home to Brest" | some 12 miles, at the end |

Those are the hourly places in my own runs of the days before this design. **So in a recorded day none of the four comes to the road, and the wait is not met in it.** To see it they must be sailed on into the second day.

**What does not change:**

- a captain who comes on a tide that serves: he never stops in the road;
- a ship told by the player to anchor there;
- the port's own business: a boat may still be sent ashore from the road;
- far ships, whose tides are not reckoned;
- the 35 ports whose anchorage is within the reach. At Falmouth the captain stays in the outer road and is in port there, as ruled.

**A squadron** whose commander waits in such a road is no longer told that her commander is in port. Its book reads the captain's state and the place, and the place alone would still say so: it must read the wait too.

## The trial

Two throwaway changes to the captain, on the stage 58e508f7: the wait kept, and the weighing. Merchant brig, seed 7, 12 knots.

| | St Malo, from 05:00, wind NW | Brest, from 14:00, wind W |
|---|---|---|
| The order to anchor in the outer road, "the tide does not serve" | 07:46 | 16:43 |
| **Today** | "in port" five minutes after the order, her voyage marked done; she lies there the whole 16 hours | the same, the whole 30 hours |
| **With the trial** she is not in port, and weighs on the flood by day | 14:03 the same day | 10:17 the next morning |
| Her voyage is done | 16:00, a quarter of a mile from the anchorage | 12:26, four tenths of a mile from it |
| Aground | never | never |

**Two builds of it failed first,** and both are in the design's points above. With only the state mended she never weighed: the book's order cannot fire in such a scenario. With the captain weighing her and the road still his mark in hand, she turned back for it at St Malo and struck at 14:37.

## What I asked, and the answer

- **The 19 ports, or all 54? Ruled: the 19** (the lead, 25 December, 02:05), as I had recommended. It is package 45's rule as it stands. At the other 35 a boat can trade from the road, and to send every captain farther in would move many recorded days.
- **I see no other point that needs the owner's word.**
- **The size:** one note kept, one condition, one act, and the squadron's reading, with four tests: the tide missed and taken the next day; a winter's day with none; a wait for the wind; a port within the reach unchanged. It is of the captains, so two readers and the four Brest days.
