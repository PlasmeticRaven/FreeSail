PASS. Ashore from a boat at the quay, and any boat sent by her name (664), 65baaf21fc3318fddc280b6b8c57858dfd7d182b, beside the trunk at 587809b65. No must. The moved test PASSES by name.

Python 3.11.18. `test_grammar_book`, `test_boat_files`, `test_go_ashore_from_a_boat`, `test_boat_to_the_quay` and `test_orders_places` pass here. Scripts: `reader/scripts/quay664/`. No real model was started; the captain in the model's seat is a stand-in.

## Ashore from his own boat, and back

The frigate at anchor in Carrick Road, a mile and a half from Falmouth quay.

- **Out:** `go to the launch`, `pull for the quay`, `go ashore`: "Captain Bowen went ashore at the quay at Falmouth. The Amazon's launch lies there for him, her coxswain in her". On the trunk: "She is under way; bring her to an anchor in Falmouth's roads before you go ashore." He goes to the market as one landed by the errand does.
- **Back:** `come aboard`, `return aboard` and `go aboard` take him down into her, and she pulls home and is hoisted in. `go to the boat`, `go to the launch` and `go down to the boat` put him in her and leave her lying; `come alongside` then brings him home.
- **After eight hours ashore** she lies there still, and takes him off.
- **Off by a waterman instead:** he is aboard in some 41 minutes, and `recall the boat` from the deck brings the launch home.
- **His ship gone down:** he lands all the same, goes to the market, comes back to his launch, and she pulls for the *Harpy* at the word. I did not wait for her to get there.
- **Refused in true words:** before she is at the quay ("'Pull for the quay', then 'go ashore'"), and at a hostile port ("whoever landed there would be taken").
- **The model's seat:** a stand-in captain, by its own tool, took the barge in, landed, went to the market and came home in her, the station following to the ship, to the boat and home.

## The boat named is the boat sent

| the ship | sent by name, each the one that went |
|---|---|
| frigate | the cutter and the first cutter (the first), the second cutter, barge, pinnace, jolly boat, also by `man the`, `away the` and `lower the` |
| three-decker | the second launch, the launch, the cutter (the first), second cutter, small cutter |
| merchant brig | the long-boat, with the hyphen and without, and as "the launch"; the jolly boat |
| cutter | the punt; "the yawl" is her boat |
| hermaphrodite brig | the yawl, the long boat |
| smack, with one boat | "the boat" and "the yawl" are the same one |

(For the three-decker I had the port made friendly by my script, for she is of France.)
To another ship: the barge carried the purser to the *Harpy*, and the second cutter fetched him.

- **Not hers:** "She carries no gig; the boat is not sent." On the trunk that was mostly "is not an order this ship understands".
- **One away:** "The launch is away already", and nothing is sent in another's place.
- **From the model's seat:** the second cutter goes; the gig is refused; the barge goes with the purser, and the pinnace after her is told "The barge is away already".

- **One lost:** false words, as on the trunk; the first of my shoulds, below.

I did not play a boat stove.

## The saves

- **Saved with him at the market and his boat at the quay:** checkpoint and replay play on to the same log as the ship that was not saved, and `until` opens at an earlier tick and goes on. **Saved with him in her at the quay:** the same by checkpoint and by replay.
- **Trunk saves opened here:** one with him in his launch at the quay, and one with the barge away by name, open by checkpoint and by replay, and he can then go ashore.
- **An order the trunk refused and this takes** (`go ashore` from the boat, `send the jolly boat ashore`) is carried out when such a save is replayed without its checkpoint. The loader says that the replay parted from the game as it was played, and where. That is as with every order newly taken.

## The moved test

`tests/test_grammar_book.py::test_the_grammar_page_names_every_verb_and_synonym_of_the_vocabulary`: **PASS.** A reader of the page can still find every form.

- The page gives 15 forms and 13 names. Each form with each name in the boat's place makes 195, and all 195 are taken.
- Each of the 15, given at the frigate's prompt with a name of hers in it, sent the boat it named.
- No form of any verb that the trunk takes is lost or moved; 188 are new, all of this one verb.
- The page is some 550 characters shorter than the trunk's.

## The first should: one boat lost, and all are said to be

The frigate at anchor, `cut the boat adrift`: the launch goes. Then:

| asked | told |
|---|---|
| `send the cutter ashore`, `send the first cutter ashore` | "The first cutter is lost: cut adrift on the 10th; a new one is the yard's." |
| `go to the barge` | "The barge is lost: cut adrift on the 10th; nobody mans her." |

Both are on her booms. No boat of the six can be sent or manned till the yard has built a launch.
**Why it is no must:** the trunk says the same to `send the cutter ashore` and `go to the barge`, so this hash is no worse. But it answers the lead's question of what is said of a boat that is lost, it is untrue, and "the boat named is the boat sent" makes it plainer. One record serves for all her boats (`BoatState`), and its loss is told in the name of whichever is asked for. If the lead reads the rule to hold a false word that the trunk has too, this is the one.

The same record has the first line below.

## A line each

- With the launch away, `go to the barge` answers "The barge is away already (the launch away for the prices ...)". She is on her booms. The same on the trunk; but now that each boat is her own, it will be met oftener. Only one boat is out at a time, and it would be well to say that.
- Ashore, `go to the Amazon` puts him in the launch and leaves her lying: any part of "the Amazon's launch" is taken for the boat. `come aboard` is what he meant.
- "went ashore at the quay" is written twice in the boat's own log, where his readings are hers or a model gives the order.
- Ashore at the market, `the prices` are "not known until the boat has been ashore". The same by the errand, and on the trunk's own road.
- The primer, chapter 14, still says that the tow is refused "at anchor (weigh first) and aground"; chapters 13 and 26 have it right.
- A no to `send the boat ashore` shuts the jolly boat too, which on the trunk it did not. Right, and said for the record.
