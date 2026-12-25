import re,sys
p="docs/design/Report-CarriedFault315.md"; t=open(p).read()
def sub(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:60]); t=t.replace(a,b)
sub("""**The player's own ship cannot bring it on by taking a prize.** A far ship with no captain is never woken, and only a ship who is awake can strike to the player. The far captors do it, whether or not the player can see them.
""","""**The far captors do it, whether or not the player can see them.** The player can meet the same error himself, but only at second hand. A far ship with no captain is never woken, so she never strikes to him. But one who has struck to another far ship, and lies within a mile of him, he may take by `take possession of her`; and with no port open to him that order failed on the same words (section 2).
""")
sub("""It was answered "failed, and nothing of it was done", and the game went on. It is now carried out.
""","""It was answered "failed, and nothing of it was done", and the game went on. It is now carried out.
- **The player's own order was worse served than the director's.** Given at the World, `take possession of her` raised the error out of the order, and nothing on that road catches it: the terminal's console raises it too, and the served page's handler has no guard there (by reading; not tried through the page). She was left British, no longer struck, with none of his people in her and no record as a prize, so no later order could take her. The clock was not stopped. On the mended code the same order puts Mr Blake and 8 hands aboard her. It is the same line that mends it, and the new tests do not try this road.
""")
sub("each time lay within a hundredth or so of a mile of one another.","at each hour their distances from him, and the miles they had sailed, were within three hundredths of a mile of one another.")
sub("""| the world order `ship "X": intent` |""","""| `ships.port_course`, a far ship's new course | "bound for <port>" | Caught by the far order, and refused in words. |
| the cartel (`captive.put_cartel`), by the director's order alone | her goal, "bound for <port>" | The order fails, by reading; not run. |
| the world order `ship "X": intent` |""")
sub("""- **@@GOLETTA**
""","""- **It stops a game by the same guard, and it has been seen to.** A trader was told to "trade 40 tons of corn from Bona to la-goletta", by the port's id, which is read. She came in, sold, and lay her time in the port. When her next voyage was written, at tick 132,959, the game stopped: "the chart knows no place named 'the Goletta, the road of Tunis'".
- It wants a scenario or a director to name that port to a trader. The game's own business can bind no one there unless the scenario lists the port.
""")
open(p,"w").write(t)
