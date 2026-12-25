FAIL

Carried fault 318 on the join (4afe4723 = 7afeecb5 + d0ee5acf): the code reader's delta on 059ffd13 and
d0ee5acf. **My earlier must and its wider half are closed.** The post (d0ee5acf) brings one new must.
Linux, Python 3.11, in a copy of my own.

# MUST

**M1. A prize's captain let go in her cannot be seated there again: the model is put at the officer's watch of
the ship he came from.** `freesail/world/movement.py` 1193-1207 (`station_with_its_person`), new with d0ee5acf.

Seen by running it on both commits. The Amazon's officer of the watch is seated through the desk, held, and made
prize master of the X (the game's own `prizes._put_master`, called by hand, not by a boarding). He is her captain
and gives orders. He is let go there, and `captain` of the X is asked for at the desk:

| | who is seated where |
|---|---|
| efd4f2fb | captain, in the X: "By the captain: setting the royals" |
| the join | **officer of the watch, in the Amazon; the X has no captain's seat** |

It is the same whether he was sent straight or made master from a visit.

*Why:* `_home` still names the watch he came from. He is the X's man now, so `his` is false and the station is sent
to the old post. Nobody asks whether the station he was let go in is itself his post, in the ship whose company he
is of.

*The least mend, tried:* return False where the harness has a `_home`, the man's home is the ship the harness is
in (`person.home == was.id`), and he holds the station it stands at there
(`was.stations.holder(harness.station.name) is person`). My scene is then right, and the 11 cases of
`tests/test_between_hulls.py` for a let-go station and the post still pass. Do ask for the `_home`: without that
the post's third test fails, since a man let go at home would no longer go visiting.

*What the least mend leaves* (as on efd4f2fb): while he is the X's captain let go, the Amazon's watch, asked for at
the desk, gives the X's captain's seat, since one harness stands for both posts. S1 is the same thing.

# SHOULD

**S1. A prize master still HELD keeps his old ship's watch from being manned.** `agents/remote.py` 439
(`home_harness`). Run: the desk refuses the Amazon's watch, "held by" the model that is the X's captain. By the
lead's ruling the watch is the Amazon's post. Older than these commits. I tried letting `home_harness` pass over a
let-go harness that stands at a post elsewhere: the watch and the X's captain are then both manned. But a held man
coming home takes the watch from whoever sits there: `put_aboard` calls `move_to` without asking whether the name
is held, and one of the two seats was gone. So both would have to be built together. A ruling is wanted first.

**S2. The player's own ship's man from the shore (the second half of (a), `orders.py` 2685) is held by no test.**
Undone, all 15 cases pass. By my own run it is right: let go, he is home and seated in the Amazon. (Held, the order
is refused in words and nothing moves.)

**S3. "His company" is held by no test.** With the first half of the rule out (his home not asked) all 15 cases
pass: in the prize test nobody holds the watch any more, so the second half alone answers. A test wants a man
rehomed who is still bound at his old post. M1's scene should be one as well.

# MAY

1. `acts.frame`'s new `_sync(self.world)` (the state of a station that went to another hull while it acted) is held
   by no test: out, all 15 pass.
2. The case "sent, then let go" of the prize test passes with the whole rule undone. Only "let go, then sent" holds
   it.
3. A held officer turned over to another ship (rehomed, then put aboard, by hand) keeps his seat in the old one:
   `put_aboard` has no branch for a man whose new ship is his home. Older; the real roads were not tried.

# WHAT WAS ASKED

**1. My must: closed, by my own scenes as they were.** Recorded orders, two frigates in Carrick Road.

| scene | result |
|---|---|
| let go ashore, the director's `person:` | home with him; the transcripts, THE ACTS and the checkpoint all give the play's logs and seats |
| HELD, the director's `person:` | alive: "aboard the Lynx, on the quarterdeck" |
| HELD, his own ship's boat | alive: "aboard the Lynx, on the deck" |

| the fault planted again | the test that fails |
|---|---|
| (a) another ship's man | only the new held test (c76cb63a) |
| (a) the player's own ship's man | **none** (S2) |
| (b) `_voice_elsewhere` not asked | `test_a_station_let_go_ashore_comes_home_in_his_own_ships_boat` |
| (c) the act not recorded | `..._at_home_by_every_road[one of before]`, by the acts, as the builder says |

On the join itself, without c76cb63a, no test held (a): the `[this one]` case passes with it undone, because the
act (c) covers it.

**2. My second scene: alive** (above). The builder's test in c76cb63a is the same scene in what matters: held, a
visitor, ashore by his own word, home by the director. It puts him aboard the other ship by hand where mine sends
the boat, and it is not loaded again. It passes on the join and fails with (a) undone.

**3. The post.** With the whole rule undone, two of the four cases fail: another man bound to the post, and "let go,
then sent". With "who is bound to it" out, the first fails. With "his company" out, none does (S3). As to a station
in no ship or in two:
- let go on the visit, then made master from it: right. The X's captain and the Amazon's watch are both manned,
  each in its own ship, and no visitor's seat is left;
- HELD, made master from the visit, then let go: M1. The seat is in one ship, but the wrong one.

**4. 303's sixth (f88509f7): nothing in it undoes (a) or (b)** (by reading). Its short way in `_aboard_again` is
taken only where no station of his is abroad and the player's prompt is not elsewhere. A held or let-go visitor's
harness has a `_home`, so it is always found. Its mending of an old list at the load goes by `put_aboard` too.

# WHAT RAN

- `tests/test_visitor_ashore.py` with the held test laid on: 20 passed. `tests/test_between_hulls.py`: 27 passed.
  `tests/test_door_follows.py`: 3 passed. All with the slow ones, 2 workers.
- Eight plants, each on the 15 cases that concern this. Output: `plants.txt`, beside this file. None shows a lost
  worker or a full disk.
- One run was cut by my own time limit (560 s) and made again whole; that is the run counted above.

# NOT CHECKED

M1 by a real boarding, and its save by any road; a prize retaken; the waterman; a captive let go before he was
taken; an older build's save; the owner's save; the whole suite; Windows; a browser.
