# Player A, reading: 295c85e28 (the ship's boat sent out again), with 92c07ef62 under it

VERDICT: **PASS. No must.** Edges below, one line each.

Read and played: `295c85e28bc6f6404e83062667cbd5e6d0b29600` on `claude/ships-boat-lost`. Its game code is
that of `92c07ef62`, on which the plays were made; the one commit between changes `tests/test_clock_fault.py`
alone. Beside it, the trunk's code at `be78f8265`. Python 3.11.18. Every station was a stand-in's (the game's
own scripted `Fake`): no model was seated, no consent conversation held, no agent program or desktop client started.

## 1. Played by orders, on both trees

- **The owner's fault** (`boatst5`: a crewed consort nobody follows, in light air; her boat towing, alongside,
  and ahead again in the same minute). Trunk: the fault exactly, "No boat of hers is away as a vessel to bring
  alongside", and she tows for ever. Hash: brought in and sent out again every time, nobody lost.
- **A consort's captain in the boat** (`boatst7`). Trunk: he is listed a visitor in his own boat and his station
  gives no more replies. Hash: right.
- **Both ships' boats out and sent again** (`visit1`). Trunk: her boat is off the list, her coxswain gone, "who is
  aboard" empty. Hash: right.
- **Our own boat** (`boat01`, `boat02`, `boatst2`). Trunk: sent again within the minute, her coxswain is listed
  twice. Hash: once.
- **Our own launch, the player's captain going down into her again within the minute** (`own.py`: `go to the launch`,
  `come alongside`, `go to the launch` in the same second or twenty seconds on; then three minutes). Trunk: HE IS STRANDED.
  She is off the list of hulls with him in her, and `come alongside` and `pull to the north` are both refused ("No boat
  of hers is away", "this hull has no oars"). Hash: she pulls, comes alongside, is hoisted in, and he is home. The
  commits tell of a consort's boat only: the trunk's fault is the player's too, and this mends it.
- Veering astern, sending with a person and fetching, our tow and its end (`boat01`, `boat03`, `boat05`): right, and
  the same on both but for that coxswain.
- A consort's boat swamped, and cut adrift (`loss1`, `loss2`): sound on both; cleared at once on the hash.

In no play on the hash was the boat on the booms and on the sea at once, nor anybody lost or doubled.

## 2. Saves

- Made with a boat away and read again on the hash: sound, and the replay gives the save's own digest (three of three).
  On the trunk one of the same three replays to another digest (b102f8c9 for 39cbca95); the hash mends that.
- Made on the trunk, read on the hash: an undamaged one is sound. A damaged one (the boat lost) heals: she is found,
  brought in and sent out again; with her captain in her he comes home in command. On the trunk both stay broken.
- Edge: the coxswain already lost in a damaged save is not given back; nobody is listed in her till she is hoisted in.

## 3. Does any replay part? (the builder's claim, by my own trial: `reader/play/parts.py`)

Eight scenes on each tree: the old test's scene with an officer held and with none, the new scene, our launch in and
out at once, an officer sent across, a consort's tow in once, in and out at once, and her boat sent to us. Each was
played a second at a time, in sevens, and in one run to the same tick; then saved in the second of the last order and
1, 30 and 130 s after, and read back by the checkpoint, the transcript and the acts.

- **Played by seconds and played in one run: the same log digests in all eight, on both trees.** No difference on the hash.
- **Saves: the same by all three roads, every one, on both**; where no station was held, 100 s further on too.
- The old scene: the same digest on the trunk and on the hash. The claim is true.
- Where the two trees part, they should: our launch in and out at once (lost on the trunk) and a consort's tow.

A first run of mine showed replays parting for the consort. That was my script's: it put her on the sea by a test's
helper that no save records. Put there by the game's order, nothing parts.

## 4. The changed test

Old scene: green on the trunk, red on the hash (line 655), as the lead found. New scene: green on both.
Plants in `core/fault.py`, `_put_back`:

| broken | new scene, on the hash | old scene, on the trunk |
|---|---|---|
| a hull gone in the broken second is not put back | RED | RED |
| nothing is put back | RED | RED |
| the stations' own places are not put back | green | green |

It protects what it protected, at the same assertion. The third was not held by the old scene either.

## 5. Plants against `tests/test_tow.py`

- `hoist_in`'s clearing back as it was: all four new tests red.
- The finding of a lost boat by her vessel taken out: the saved one red, the other three green.
- `lose_boat`'s clearing back as it was: all four GREEN. **Edge: no test holds that half** (played in `loss1`, `loss2`).

## 6. `crews.py`'s six lines

Added by 4a3bca4f7 and taken out by 92c07ef62: nothing is changed against the trunk, which never had them. They took a
hull off the list only when it was the very one done with, and not another by the same id. Nothing else relied on them.

## 7. Tests run (`--slow`, two workers)

- On 295c85e28: `test_clock_fault`, `test_visitor_name`, `test_visitor_ashore`, `test_boat_*`, `test_tow`,
  `test_between_hulls`: 388 passed, 1 skipped. There is no `tests/test_transfer*.py` on this hash.
- On 92c07ef62: twenty-odd files of boats, captains away, crews, saves and replays: 777 passed.
- There is no `tests/test_pinned_days.py` on this hash; the pinned days are in `tests/test_known_truths.py`.
- On 295c85e28, 33 tests of that file chosen by name: the gate's day and its replay, the day under systems and its
  replay, the passages and cruises of gates 5b, 5c and 6a with their replays, the directed day, the fake captain's
  passage, the convoy's day, and the single truths among 48 to 78 named with them. 32 passed. **No pinned figure
  moved.** One is red: `test_the_pace_on_the_day_under_systems_holds_truth_51s_floor` (427 ticks a second for a floor
  of 500). It is this machine: run alone, twice on each tree, 436 and 438 on the hash, 442 and 433 on the trunk.
- A probe that only reads saw no manned boat hoisted in or lost in any of the 33, so none could have moved by this.
- What can move: a day in which a consort's manned boat comes in. In my scene her log then differs from the trunk's in
  three lines (the boat "out of sight" a minute sooner, two leeway lines at other seconds) and ours in one bearing.

## Edges on both trees, held against nothing here

- `send the boat to the Nancy for the master`, with our own master aboard her, fetches hers.
- "The boat: the long-boat" is said at times when it was the jolly boat.
- A captain come home is sometimes "on the quarterdeck" without "in command".

## Not played

A real model at any station; the page; a boat in a gale; an enemy's or a prize's boat in this fault; the director's own
errands by a consort's boat beyond the swamping. Of `tests/test_known_truths.py`, the whole file was not
finished (925 tests; I stopped it after some 46, none failed). The pace floors of truths 51 and the others were not run but for the one above.

For a short time I had four test workers running at once, and the brief allows two; I stopped one set when I saw it.
