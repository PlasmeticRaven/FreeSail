# Package 151, group 1: people and things known by their ship: 5793781f

**PASS.** No must.

Played on 5793781f beside the trunk's e3173acaf, the same orders to both. Python 3.11.18. The scene is the builder's: our frigate Amazon and the frigate Lynx hove to, each captain keeping a sealed letter from the admiral. Orders were given at the prompt, or by the director where another ship acts. The ship's end is made by the game's own functions (`put_out`, `_founder`), for no order of a player's does it. No model was seated but one scripted stand-in. Scripts and what the game said: `scripts/pkg151/` (pt the trunk, pb the hash).

## What each does

| | the trunk | the hash |
|---|---|---|
| `take the letter` aboard the Lynx | refused: "names two letters", ours among them | taken |
| `read the letter`, aboard either | refused, naming the other captain's | that captain's own |
| `the people`, aboard either | the captain keeps both letters | his own alone |
| `give the letter to Mr Newton`, their first lieutenant, visiting us | refused, two letters | given; it is in his keeping |
| Their captain visits us: may he lay hands on what ours keeps? | yes | no: "is in Captain Bowen's keeping" |
| The Lynx's voyage ends, or she founders: our captain's letter | gone, nothing said | his still |
| ... her captain's letter | gone | gone with her |
| ... her surgeon and first lieutenant, aboard us | gone, nothing said; "Nobody aboard answers" | aboard: "Mr Newton, first lieutenant of the Lynx, a visitor aboard"; `where is`, `send for`, `the people` and `say as` all find him |
| **Our boat pulling home with the two of them as she goes down** | the boat comes in empty | both come aboard |
| Her boat sent to us "for the surgeon" | takes ours | takes hers |
| ... for "Mr Bailey", the name of both surgeons | takes ours | takes hers |
| Our boat sent to her "for the master", ours being there | brings hers | brings ours |
| `say as` her captain | "held by the player at the prompt" | spoken; as ours, refused still |

A save made after she is gone opens from its checkpoint with Mr Newton aboard and our letter kept. A captain taken out of the game (`People.remove`) no longer empties our captain's hands too. A scripted officer seated with us afterwards has Mr Newton's coming aboard in the log he is sent.

**Ordinary days do not move:** `convoy` 12 hours, `squadron` 8, `prize-home` 6, `tender` 6 and `the-channel-observed` 4 end with the same log on both trees, and nobody is left of a ship that is gone.

## The other way: who should go with her

- **Those in her** go, with what they keep. Right.
- **Our boat on her way out when she founders** finds no ship and pulls back; those she was to fetch went down with the Lynx. Right, and said.
- **One of ours aboard her when her voyage ends:** she is not ended while he is in her, as before (408). Right.

**One of ours aboard her when she FOUNDERS: wrong, and the same on the trunk.** Nothing is said of him. Half an hour later our master is "Mr Harvey, aboard another ship", in the people's list and by `where is`. `send for Mr Harvey` answers "'send the boat to another ship for Mr Harvey' fetches him", which cannot be done. He holds the master's post still. He is neither lost nor saved. It is the other half of 508, and a player who sends an officer across to a sinking ship meets it. **I would give it a number and build it next in this package:** he should be in the water with her people, or lost, and either way said.

## The tests

Nine passed. My plants, one at a time:

| Taken out | |
|---|---|
| things go by the post, and nobody else is asked (both) | caught by 2 |
| the whole company goes; nobody goes | caught by 3; by 2 |
| the people's list by the post | caught |
| `reach_why` by the post | caught by 6 |
| her people asked before the sender's | caught |
| every captain the player's | caught |
| her name not kept | caught by 3 |
| **`People.remove` by the post** | **not caught** |
| **the take by the post (`free.py`, "is in your keeping already")** | **not caught** |
| **the refusal names every ship's letters (`_pick`, 269)** | **not caught** |

The last three work when played; nothing holds them. The first half of the first row alone is not caught either, and need not be: the other question covers it.

Beside them, twelve files of the people, the letters, the captive, the prize court, visitors and boats: 156 passed (the fast ones).

## A sixth that asks by the post alone

- `_doubt_thing_moved` in `world/orders.py:4197` looks for the new keeper among everybody by his id, and takes the first "captain" of any ship. It is only the doubt put to the director about where a thing would go. By reading, not played.
- `_aboard_thing` (3879) and the held person's check (4089), in the same file, ask it of this ship's people alone, though the keeper may be another ship's. By reading.
- The reports, the journal, the readings and the truth do not ask who keeps a thing.

## For package 153: what is changed in `people.py`

`Registry.unregister`, `People.discharge`, `People.remove`, `People._her_name`, `People.keeping_words`, and the new `People.find_of`. The registry has a new entry, `lost_ships`, in its `__dict__`.

## Edges, one line each

- One of hers in HER OWN boat when she founders is now kept for good "in the boat" of no boat, with no hull. `where is` does not find him, and the director is told "he is in the boat ... or he comes aboard". On the trunk he is gone. Neither tells the player; he should go with her, or his boat should come to us.
- Her name is told by her sinking: he was "surgeon of the frigate" while she swam, for we had not made her out, and is "surgeon of the Lynx" when she is gone.
- 164 is not wholly cured: after we have struck in `first-action`, Mr Rose, the Renard's prize master in our ship, is "held by the player at the prompt", and the director may not speak as him. The same on the trunk.

## Not played

- A rescue in which the water itself sinks her; a prize sunk; a voyage ended in a port with her people ashore.
- The replay of an older game in which such a ship was lost.
- The slow tests of the twelve files.
