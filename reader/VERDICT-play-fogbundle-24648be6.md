# NOT YET: package 153's fog bundle, 24648be64, by one small must, in item 5. Items 1, 2, 3, 6 and 7 hold.

Read by play on Python 3.11.18, the delta 070c7f323..24648be64, beside 070c7f323. Item 4 is the officer's reader's.

## The must (item 5)

**The French trader under British colours still answers "for Brest".** A French merchant brig bound for Brest, British colours hoisted by a world order, two cables off, the lookout giving "British colours, the red ensign":

> `say to the master of the brig: what ship is that? where bound?`
> "The X of St Malo, from St Malo for Brest, a cargo of pilchards. For Brest."

The same of a privateer schooner on passage to Brest. It is the case that the item and the report name as mended.

- **Why:** `hail.answer_by_table` counts a ship a liar only where her captain's role is `privateer` (`lying = role == "privateer" and colours.state == "false"`), and a ship on passage has the role `merchant`. The new test calls `_fills` with "privateer" and `lying=True` written in, so it does not ask what the hail asks.
- **What is mended, and it is the ordinary road:** a cruiser for prizes under false colours. Of 80 answers (five kinds of ship, British and French, four other flags each) 24 named a port at war with the flag at 070c7f323, and 9 do now. The nine are all ships on passage. A British privateer who hoisted Batavian colours of her own accord said "from Amsterdam for Rotterdam".
- **How far it reaches:** in my play no captain by the rules on passage hoisted false colours; it took an order from outside. It is no worse than before.
- **To close it:** let any ship under false colours lie by the same table, with a test by `answer_by_table` or the hail itself; or, if a trader is not meant to lie, say so in the item and the report. Words alone close it.

## What holds

**1. The half hour's gun (661).** A brig-sloop under our orders, a mile and a half off in a cable's fog, told to keep the fog signals:

| her guns | first gun | then | heard at a mile and a half |
|---|---|---|---|
| secured, shot in them | 361 s, and she is told "about six minutes" | every 1800 s | from the first gun on |
| secured, empty | 121 s | every 1800 s | the same |
| cast loose, empty | at once | every 1800 s | the same |
| cast loose, loaded | none, told once | none | nothing; a drum at nine tenths of a mile |

- Beaten to quarters and cast loose after the first gun: none fired at the half hour, told once, her drum heard. Secured again, a gun is made ready and the half hours go on.
- Our own ship under another's orders fires hers the same.
- Saved half way through making ready: checkpoint, replay and `until` play on to the same log in both ships. A trunk save of the same opens by all three and fires from then on.

**2. The shot drawn one gun after another.** Six guns for a fog signal: 1, 2, 4, 5 and 6 of them empty at one, two, three, four and five minutes; the signal read at 420 s as before. An enemy made out at 90, 200 and 300 s: 2, 5 and 6 guns empty and no more, the rest with their round shot, the whole signal fired from those and read. Two signals together, and one hauled down half way, hold.

**3. A signal made again** is fired once: the consort sees and reads one "four guns".

**6. The Dutch:** "the Batavian Republic's ship" on 4 June 1806, "the King of Holland's" on the 5th and in 1807.

**7. `say to the master of the brig: where bound?`** is a hail, and so for her captain, for a ship by her name, for the lugger and the sloop, with a comma or a colon. One not in sight is refused in words. `say to the master: ...`, `... of this brig`, `... of our ship` go to our own.

## The changed test

`test_signal_guns.py::test_the_shot_is_drawn_from_a_secured_gun_for_a_signal_and_put_back`: **passes, and what it protected is kept.** The line told, each shot back in the locker to the count, four guns empty at the end, four fired. It asks more than the old one: that the others still have their shot at every look.

**Run here:** `test_signal_guns`, `test_fog_gun_153`, `test_readers_lines_153`: 104 passed.

## Shoulds and edges (they hold nothing)

1. The player in command of a consort, told "a gun every half hour under way in company", fires none and beats the drum: "in company" means under another's orders. The report says so; the answer to the order and the primer do not. It was so before.
2. `say to the master of the frigate: well done`, in our own frigate with no other by, went to our master and is now refused, "Nothing in sight answers to 'frigate'".
3. `tell the master of the brig to heave to` goes to our own master still.

## Not played

The fog going and coming while a ship under orders keeps the signals (a gun may be fired at each return, by reading); any real model (none was started).

Scripts: `reader/scripts/fogbundle/` (`c2.py` the must, `h.py liar|dutch|say`, `g.py three|us|action|draw|twosig|twice|save`).
