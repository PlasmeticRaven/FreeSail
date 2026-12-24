1aa389dcc PASS WITH FINDINGS (two MUSTs, both of sleep): cb040e608, whoever goes below stays there, is right and the owner's fault is gone; 07af31064, sleep, leaves a player who is called lying asleep below, and a night's sleep opened by the replay puts the player on another deck and the ship under other sail.

Read and played on `claude/trial-2` at f98edf2c (tree 6c107f6c), beside the build without these commits (9dc47e8a). Python 3.11.18, Linux. Orders typed through the page's driver (`ui.server.Driver.submit`), which listens as the page does. Models are scripted stand-ins. No save of the owner's was opened. "Tried" is what I ran; "read" is not.

## In plain words

- **The owner's case is mended.** In the schooner and the tartane the captain is in one place. Every minute of every scene I compared the room, "where am I", the reckoning's place and whether an order of the deck is taken. They never parted. On the old build they part within five minutes of the first book.
- **A sleeping player cannot be called.** "Breakers right ahead!" goes by, and the officer sends for the captain, and the captain sleeps on. The next order typed wakes the captain in the cabin and is refused. Before, that same order was obeyed.
- **Models are called, and carried up,** as the ruling says.

## MUST

**M1 (07af31064). The player who is called is not carried up, nor woken.** Tried, schooner and frigate.

| | Here | Before |
|---|---|---|
| `sleep` | "Your next order wakes you, **and so does an urgent line**" | the same |
| "Breakers right ahead!" (urgent) | asleep two minutes later | the same |
| `put her about` | **refused:** "You are in the cabin; go on deck to give the helm an order." Told: "You wake, in the cabin." | taken: "You wake, on the quarterdeck." |

- With a model officer on deck: `call the captain`, `send for the captain` and `tell the captain the land is close`, the captain asleep. "Mr Ray sends for the captain", and the player sleeps on.
- A model captain in the same scene is carried up: "sent for: Mr Ray sends for the captain: breakers right ahead", "You wake, on the quarterdeck."
- That an urgent line does not wake the player is older. It did no harm while the next order carried the player up. Now the order given in the danger is the one refused, against your ruling: "one who is called is carried up by the call".
- **Cause (read):** nothing calls `NeedsKeeper.wake` for the player but the player's own order and being rested; `called=True` comes only from the harness.
- **Least mend:** an urgent line, and an officer's call, wake a player asleep below with `called=True`. (I put the urgent line in the log by hand; the officer's were by order.)

**M2 (07af31064). A game with a night's sleep opens by the replay as another game.** Tried, schooner and frigate, by the transcript and by the acts.
- At eleven at night: `sleep`; a quarter of an hour later `set the jib`, refused from the cabin; save.
- **By the checkpoint:** in the cabin, the jib furled, as played.
- **By either replay:** on the quarterdeck, **the jib set**. The replayed log has "Order not carried out ('sleep'): You are rested".
- Saved asleep, or woken rested, it is the same: the cabin by the checkpoint, awake on the quarterdeck by the replay.
- **By day it is right** (slept at two in the afternoon: all three agree).
- **Cause (read):** the player's needs are the player's own only while a driver listens. A replay has none, so the routine's hours stand, which are nought from eight in the evening, and the sleep is refused. That is older: the old build's log parted there too. But the player was on the quarterdeck by both roads, and the ship was the same. Now where one wakes decides which orders are taken.
- **Least mend:** a `sleep` in the journal takes the person in hand as it was in play, whoever listens.
- **The test:** `test_waking_replays_by_both_roads` is a model's. Ask it of the player, at night.

## SHOULD

**S1. The end of the writing does not say where one is.** Tried. "Mr Travers came on deck, the writing done" is now "Mr Travers is done with the writing." The order's own answer has nothing of the cabin either; only the log has "The captain went below to his cabin". Someone who types a book and goes on reads that it is finished, and learns of the cabin when the next order is refused. The sleeper is told; the writer should be: "Mr Travers is done with the writing, in the cabin."

## MAY

**Y1.** One who sleeps from the cabin is told only "You wake, rested, in the cabin." The words "Say 'come on deck'..." come only to one who turned in from the deck. Both are below.

**Y2.** A model captain who goes below and stands down leaves the captain in the cabin. A day later, with nobody seated, the captain was still there, the noon worked "where he stands". On the old build noon would have fetched a small vessel's captain up (read). The ship's rules go on regardless. If the game's own captain is to come and go as before, this is one who does not.

**Y3 (older).** `go below to the surgeon` in a schooner says "below to the sick berth", and `where am i` says "in the cockpit". One gravely hurt who collapsed is told to wait for the dressing, and `come on deck` and `set the jib` are taken at once.

## 1. A small vessel

Tried in the topsail schooner and the tartane; the lunar and the wound in the schooner alone. "Refused" is `set the jib` and the like.

| Step | Where | Orders of the deck |
|---|---|---|
| `draft a book ...`, `write a letter ...` | the cabin, at the writing and after | refused, "You are in the cabin; go on deck to..." |
| `go on deck` in the middle of it | the quarterdeck; the writing left | taken |
| written from the cabin; from the hold | the cabin | refused |
| noon, below | stays; "works the day's work where he stands"; the sight is taken | refused |
| up and down again in the quarter of an hour before noon | as ordered | as the place |
| `observe the sun` from the cabin | stays; the noon is worked | refused |
| `take a lunar`, then `go below` | the cabin, "below, at the lunar"; the lunar finished | refused |
| `sleep`, woken by an order | the cabin | refused; told how to come up |
| woke rested | the cabin | the same |
| called | **M1** | |
| hurt, `go below to the surgeon`, dressed | the cockpit; "you are fit for light duty and may come on deck" | refused till `come on deck` |
| dressed already, down again | "your hurt is dressed already, and you may come on deck again" | refused till then |

`the master` agrees with `where am i` at each. A standing order "when the master is on deck" fires as the captain comes up, and not before.

## 2. A frigate

Tried. The master is on deck for the noon with the captain below, goes down to the day's work, and "came on deck, the day's work done". The same for the lunar. The noon, the day's work and the lunar were all done with the captain below. Nothing was left undone.

## 3. Below and forgotten

- **A player below for a day,** run on: still in the cabin, the ship sailing by her book. No line calls the player up. `how am i` then says "thirsty, hungry and tired"; nothing said so before it was asked, and that is the same on the old build.
- **A model captain below** is told at every sample "You: the captain, in the cabin, since 10:42; the deck yours". On waking rested it is told how to come up (the builder's test; I saw the place in each sample). Refused orders say "go on deck". I do not think a model that reads its first line can be lost there. After writing it has the first line and no more (S1).
- **The game's own captain:** Y2.

## 4. The words

True and plain, but for S1 and "so does an urgent line" (M1). "Say 'come on deck' when you will come up" is in the voice the game uses elsewhere: "Say 'go ashore': the boat lands you at the quay", "'come aboard' sends the boat for you". "When you would come up" is the better English.

## 5. Carried elsewhere by an order

Writing, the surgeon, a collapse and sleep: each comes back by the person's own word and not otherwise. Told so: by the surgeon and by sleep; by writing, not (S1).

## 6. Saves

By the checkpoint: writing, below, asleep, woken: the same place and words after. By the replay: writing, below and with the surgeon, the same; asleep and woken, **M2**.

## 7. Changed, and not said by the builder

- The first order after sleep is no longer an order of the deck. It costs one more line, and in M1's case the moment.
- The noon no longer ends a small vessel captain's stay below when nobody is seated (Y2).

## Tests

- `test_stays_below.py`, `test_letters.py` and `test_people.py` with `--slow`: 65 passed.

## Not checked

- The cutter by my own hand (the builder's tests have her). The player at a seat below the captain's. A real model. A danger the sea made for itself.
- Whether an officer's notable reports, not calls, should wake a sleeper.
- The known truths and the whole run.
