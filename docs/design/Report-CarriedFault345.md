# Carried fault 345: after a load to an earlier moment the old game played on (24 December 2026)

**What was seen** (the cloud reader, on db055a89; the trunk has it too). `--load SAVE --until TICK` hands the game over at that tick, and says that "what the save holds after it is left out, and the game goes on from it". By the transcripts, the road of a build's own save, it was not left out. Each station kept the whole of its recorded transcript: its replies came again at their old ticks, its stand-downs, its reliefs; and a station that had not yet been seated took its place when the clock came to it. A player who went back to take another way was given the old game's orders again. By the acts, the road of another build's save, nothing of it came, and the two roads made two games of one save.

**Whether it was meant.** I find nothing that says so. The brief of package 45c, which made `--until`, says "the world replayed to the tick and handed over there"; its words to the player are those above. It came of what a transcript is: before that package none was ever loaded short of its end. Nothing leaned on it: of the seven test files that load to a tick none runs on for what came after, and no tool loads to one. (The loader's own look past the moment, to check the log on to the save's next mark, is made by a copy of the replay taken before the hand-over, and has the whole record still.)

**What is done** (`core/replay.py`, at the hand-over; `Playback.end_here`). Where the game is handed over short of the save's end, a playback ends at what it has given, and a station that was not yet seated is not there. A station held at that moment is held still, its model a spent playback that a door takes over, as after a load to the save's end.

**How it was tried.** One save of two ships, with a station stood down and another model seated there after, one seated late and a consort's captain; loaded to six moments and to the end by both roads, and run on for a minute and a half. The two whole saves are the same but for some figures of a station's state among its acts, which differ in a load to the save's end too: where in the play it was seated, and the mark of a reading said twice.

**What else it changes.**

- *A load to the save's end:* nothing.
- *A model held at the moment loaded* is asked for its next turn and gives none, until a door takes the station over: by the transcripts it had gone on by itself.
- *The next save* of such a game has no more in it of what was to come. It had the seating still to come as a station of its own.

**Tests:** `tests/test_load_to_a_moment.py`, truth 7-998, and the cloud reader's scenes in `tests/test_leaving_for_good_holds.py`, the clock run on past all that the save holds.
