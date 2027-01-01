# Player A, reading: becf3332d, a Ctrl-C with no station seated saves the game (carried fault 605)

VERDICT: **PASS.** No must. 1 January 2027, on `becf3332daa8660379ec44c418c3434119e632a0` beside its parent `3b8de5d7b`.

Played by `exit605.py`: the game's own server as the owner starts it (`python -m freesail`, without the browser), on a terminal, played by the page's own calls, stopped by
SIGINT to that one server. Linux, Python 3.11.18. No station was seated.

| what | what came of it |
|---|---|
| an hour played (3,600 s of the game), Ctrl-C | saved; "FreeSail: saved to .../saves/freesail-seed7-tick3600.json (the owner's exit from the game); the log's digest is ...". The parent: nothing kept, nothing said |
| that save opened | at the same tick and digest by checkpoint, transcript and acts; the server takes it up, and a Ctrl-C then writes nothing |
| the harbour, no game opened; a game opened and not played | nothing written, nothing said |
| saved, then Ctrl-C | nothing written |
| saved as `evening`, played on, Ctrl-C | a new file by the game's own name; `evening` unchanged to the byte |
| taken up from `evening`, played on, Ctrl-C | the same; `evening` unchanged |
| another game of the same seed at the same tick, in the same folder | `...-tick600-2.json`; the first unchanged |
| the SAME game played again to the same tick | written over its own file, by the game's rule |
| two Ctrl-C at 0, 0.02, 0.05, 0.08, 0.3 and 1 s; five in a second | always one whole save, said, and the server ended |
| Ctrl-C as `save evening` is given, at 0, 0.03, 0.1 and 0.3 s | `evening` whole, no second file |
| Ctrl-C with the clock running at 60 | saved at the second it stood at; the three roads agree |
| the folder is a file; lies under a file; the disk takes no file | "the game could not be saved to ... (...)", and the server ends with 0 in a second |
| room for the save and not for its checkpoint | saved, "it will be slower to load" |
| ended from the page, told to lose it, then Ctrl-C | nothing written |
| `--scenario` on the command line | saved as the rest |

Its tests, `tests/test_last_word.py --slow`: 23 passed.

- **SHOULD: orders given before the clock's first second are lost without a word.** With the clock held, `weigh anchor` and `set plain sail`, then Ctrl-C: nothing saved and nothing
  said, while the page's own ending of that same game refuses: "This game has not been saved; what has passed in it ... is lost". The words of the mend are "nothing is written for
  a game not begun". Little is lost: no second has been played.
- EDGE, the parent's too: in the middle of a long `tick` (two hours of the game, 39 s) the Ctrl-C waits for it and the console says nothing meanwhile. The save is then made; at a
  second Ctrl-C too, even after 167 s.
- EDGE, the parent's too: two Ctrl-C some 50 to 80 ms apart print the runner's traceback after the line that says where the save is.
- As the hash does not claim: a terminate (SIGTERM) and a terminal closed (SIGHUP) still end an unsaved game without a word.

Not played: Windows and its console; a browser's page; a station seated (the door's reader); a folder that is only read-only (this machine's user is root, whom it does not stop); a
save big enough to take seconds.
