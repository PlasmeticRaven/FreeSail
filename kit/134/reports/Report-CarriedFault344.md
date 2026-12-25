# Carried fault 344: the marks of a port's channel, and how near they are passed

For the lead, by package 134's builder, 25 December. Part (i) of carried fault 287 and the whole of 344's engine, on `claude/pkg-134-track`, laid above 374's guard and so above the prize's tip (221) and 404. It takes the place of de87fd5f, which failed on one must at both its readers. **No port's file carries a figure yet, and none may until this is passed.**

## In brief

- **The must is mended.** A captain's way to sea now begins at the first mark still before him. He is not turned back for a mark behind him: not when he weighs from the outer road, not at new orders half a mile past the mark, not when the player gives her back, not when an order over his head has run out.
- **The berth is no mark of the way to sea,** with a figure or without. That cures carried fault 349 as well: at Torbay and Weymouth a captain weighed and let go again where he lay.
- **It is one asking for both ways, in and out:** may she stand straight for a later mark, by the chart, with water under her? The prize let go off Falmouth (221) asks the same function.
- **The form** takes a figure for the track, and one for any mark by itself. A figure falls on the marks of the channel alone, and one that would do nothing is refused when the file is read.

## What was wrong

Every mark of a way to sea counted as reached within two miles, but for the outer road at 0.6. A captain at his berth had "passed" every mark within two miles before the anchor was up, and shaped his course for the first one beyond. Where the channel bends, that course goes over the land.

de87fd5f cured that where a file gives a figure, and brought a new fault: a mark was now a place to steer for wherever she was, and so she turned back for one behind her.

## The form

```yaml
track_notes:
  to_sea:
    reached_nm: 0.2                       # every mark of the channel
    reached_at: {50 20.4 N 3 33.2 W: 0.1}  # this one nearer, as the track writes it
```

A figure for each mark is about twenty lines over one figure for the track, most of them the checks that name what is wrong.

**Which marks a figure falls on** (`Port.channel`):

| Way | Marks |
|---|---|
| In | those short of the anchorage |
| Out, where the track has an outer road | those between the berth and the outer road |
| Out, where it has none | those within three miles of the berth, short of the last. A river's mark that lies farther has a figure of its own (Lisbon, Paimboeuf, Rochefort, Setubal) |
| Never | the berth, the outer road, a mark at sea |

**One reading of your ruling for you to strike or let stand.** At 55 ports the outer road *is* the berth: she lies in the road, and the way out begins at it. I read those as ports with no outer road, so that marks within three miles are the channel's. By the letter of the ruling every mark there is beyond the outer road, and no figure could touch it. At 13 such ports there is a mark for it to fall on; and at six of them (Arrecife, Bougie, Cabras, Las Palmas, Mgarr, San Sebastián) the line crosses the land today and a figure cures it. Agadir's mark at 32 miles is at sea by either reading.

**The thirteen, and what a figure would change at each.** By geometry alone, no ship sailed: straight lines from the berth, turned at each mark, on the chart at the lowest tide. No file has a figure yet, so today's column is what stands until the chart session gives them.

| Port | Her channel's mark, miles from the berth | Today | With a figure |
|---|---|---|---|
| Arrecife | 2.17 | turns at two miles off it, over the land | 0.5: clear, 8.0 m |
| Bougie | 1.54 | passed over; over the land | 0.5: clear of the land, but the line dries 0.4 m at any figure |
| Cabras | 1.73 | passed over; over the land | 0.5: clear, 8.5 m |
| Las Palmas | 1.32 | passed over; over the land | 0.4: clear, 13.2 m |
| Mgarr | 2.36 | turns at two miles off it, over the land | 0.15: clear of the land and dries 1.3 m; 0.1: 2.2 m |
| San Sebastián de la Gomera | 1.91 | passed over; over the land | 0.5: clear, 14.4 m |
| Augusta | 1.70 | passed over; clear of the land, 1.5 m | 0.5: 11.0 m |
| Marsa Scirocco | 1.03 | passed over; clear, 5.0 m | 0.5: 9.9 m |
| Porto Paolo | 1.60 | passed over; clear, 14.2 m | nothing gained |
| Milazzo | 2.59 | clear, 20.3 m | nothing gained |
| Orotava | 1.50 | passed over; clear, 145 m | nothing gained |
| Santa Cruz de la Palma | 2.16 | clear, 32.0 m | nothing gained |
| Santa Cruz de Tenerife | 0.30 | passed over; clear of the land, 0.7 m | nothing till the figure is under 0.3, and then no more water |

So a figure is wanted at eight of them: the six whose line crosses the land, and Augusta and Marsa Scirocco for the water. **The water at Bougie and at Mgarr should be looked at before either is given one.**

**What is refused when the file is read,** each by the file, the track and the key or mark:

| Said | Why it is refused |
|---|---|
| A figure under 0.1 or over 0.5 | At six knots a ship runs a tenth of a mile between two looks of her captain, so he cannot tell a nearer passing. Over half a mile is no channel |
| A figure, or a least depth, that is no number | `nan` was let through before |
| A figure for a track with no mark of a channel | It would do nothing: Falmouth as its file stands, Torbay, Hyères |
| A figure for the berth, the outer road, a mark at sea, or a mark the track has not | It would fall where it should not |
| A key the reading does not know | The words now list the keys it may have; before, they read as if all were wanted |

## The one asking

`Planner.joining_the_track` takes the port's track up at the farthest mark she can stand straight for. `Planner.fair_to` says whether she can: the line clear of the land and the charted dangers by a cable, a mile for a mark at sea, and a fathom under her all along it at the lowest tide, or no less water than she lies in.

**It was tried before it was built,** as you asked, at the reader's four scenes and the chart session's ports from the berth:

| | The chart session's answer | By the asking |
|---|---|---|
| Toulon | first mark needed | kept. The land and the list of dangers alone call the line to the second clear; the 1.4 m by the Great Tower stops it |
| Maddalena | needed | kept |
| Hyères | not wanted | passed over: she stands for the third |
| St Malo | the first after the berth kept | kept |

- **Of the 36 ports with a mark of a channel,** the asking leaves out the berth where the track begins at it, and one mark besides: St Peter Port's first, for a line to the second in 7.8 m. Orotava's is passed over too, in 145 m.
- **It holds the prize's third way of joining as well** (221, e377c46f). No line may cross the land in her own water or in the mark's, however short it is; and a ship under a point, who has no line clear by a mile, takes the next mark out if the line to it crosses neither land nor danger and has the water. Joined with that, the way out from the berth is the same at all 96 ports that have one, with 0.2 put on each in memory.
- **In and out differ in one thing.** Coming in, she must also be nearer the mark than the mark before it is, since a ship still outside the track comes in by its marks.
- **What it costs:** 11 ms a line, 2 to 90 ms each time a plan is laid from a port with a figure, and nothing at a port without one. A far ship lays one plan a passage and can afford it; she asks the same.

## The readers' other points

| Point | What was done |
|---|---|
| "Laid again at a point off" was held by no test (S1) | A test asks it of the captain's own minute: six degrees off he leaves her be, sixteen and he shapes again |
| The stand-on rule was for the outer road alone (S2) | One rule for whatever follows the mark. She waits only where the track's own line is clear and hers is not; where the file's own line passes as near a danger, she goes by the file. Of the legs between channel marks that is so at Brest, Dartmouth, Oporto, Port Mahon, Portsmouth, Santander, St Mary's and St Peter Port |
| Not-a-number (S3), the least figure (Y3), a figure that does nothing (Y4), the unknown key's words (Y5) | Above |
| A figure too small is a fault too | The least is 0.1. Dartmouth's 0.05 of my first page is refused |
| Reggio or Messina | Both have a mark passed over. Reggio's is the last of its track, her mark at sea, 1.98 miles off, which I did not count and no figure touches. Messina's two lie past its outer road. For the fault as I counted it, Messina |

**In a north-east wind at Falmouth,** which the first page said wrongly: @@NE

## The largest figure that keeps a straight line off the land

**These are not figures to put in a file.** They are what I measured by geometry on 24 December, on the trunk's chart: straight lines from the berth, turning at each mark as the captain does, and asked against the land alone. The second reader laid the same lines against the water and the dangers, and only 6 of 22 have both. The figures for the files are the chart session's, each one sailed.

| Figure | Ports |
|---|---|
| 0.5 | Alfaques, Arrecife, Bougie, Brest, Cabras, Paimboeuf, Rochefort, San Sebastián de la Gomera, Trapani |
| 0.4 | Las Palmas, St Mary's |
| 0.3 | Oporto, St Peter Port |
| 0.2 | Lisbon |
| 0.15 | Mgarr |
| 0.1 | Civita Vecchia, Santander |
| under 0.1, so none | Dartmouth, Ferrol, Palma, Poole |

- **Port Mahon is struck out:** at its 0.5 the reader put her on the reef in three winds of three.
- **St Peter Port** wants 0.1 by the reader's sailing, and Dartmouth 0.15 on the new chart.
- **The count of 37 ports with a mark passed over stands,** and of 25 whose line crosses the land today. The four between the chart session's 41 and mine are Falmouth, Genoa, Plymouth and Valletta: their first mark is the outer road itself, reached at 0.6 and not passed over.

## As sailed

@@WINDS

## Falmouth, with the mark of your ruling in memory

@@FAL

## Found on the way, not mended

1. **Dartmouth: ashore on the pilot's course before any figure can act.** It is not this field's. The course out in the port's file is the chart's to set, and how she casts is mine; it goes to the design note on how a captain leaves and comes to an anchor.
2. **`FarCaptain._weighed_from` has nothing left to do.** It left the berth out for a far ship, and only where she lay within half a mile of it. The plan-maker now leaves it out for every ship. The function stands, because a shipped test (7-790) calls it by itself; say if both may go.
3. **A captain given an errand while he is still coming to an anchor never tries it again** (carried fault 350), and one who gives the pilot the conn while hove to for him lies there drifting (351).
4. **At St Helier the standing orders for pilot water are refused:** they ask for "the offing of morlaix bay", which the chart does not know as a place.

## Checks

@@CHK
