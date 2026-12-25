# Carried fault 434: a checkpoint written of a ship, which no build could read

25 December 2026, package 138. One commit above carried fault 433's.

**The fault.** Until da224d45 (23 December) the save a game makes as a model leaves its station was handed the hull the station was in, and not the game, where that ship was not the first. Her checkpoint has the hull at the top. The file is whole, but reading it stopped: her World is within her, so the World is given its state before she has hers, and `World.__setstate__` asks her for what she has not yet ("AttributeError: own", or "world"). The game was replayed from the save beside it instead, and by another build than the one that wrote it that is another game wherever conduct has changed (carried fault 423).

**What is done,** in the reading alone (`core/replay.py`; nothing of how a checkpoint is written is changed).

- *The reading* (`_Unpickler`). The first thing a checkpoint makes is what stands at its top. Where that is a hull, every World's state is kept until the whole is read, and then given in the order it came. Where it is the game, nothing is kept, and it is read as it always was.
- *What is handed on* (`_Unpickler.game`): the game, whichever ship the file was written of.
- *Its header* (`_header_of_the_game`). It says the ship's seed, the count of her orders, and her log's digest. The file is held to her seed and her log first, and refused if it is not what it says. Then the header is said of the game, and the loader holds it to the save beside it as it does any other.
- *Which save's it is* (`matches`; the officer's reader on ffecc705). Two games alike but for what was ordered aboard the consort had one header when it was said of the game, and the checkpoint of one was taken beside the save of the other. The header has the digest of every ship's log in the file as well now, and each ship the save has a log's end of is held to it, by her id. An ordinary checkpoint is held to its save as it was.

**Tried** on files made by gate m8a itself (a945f8c2), a consort's captain leaving by a door, and in the captain's own turn: each is read, is taken as the checkpoint of its save, and played on to the next ten minutes has the logs of the game that wrote it, in both ships. A header with another seed or digest is refused, and so is the checkpoint of another save.

**The test's file** has the same shape and is made in the test: the hull put through the checkpoint's own writer, under a header that is hers. So no kept save is added. Truth 7-1130, `tests/test_checkpoint_of_a_ship.py`; it fails with "AttributeError: own" without the mend, and holds every kept checkpoint to being read with nothing kept back.
'''
