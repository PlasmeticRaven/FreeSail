# Leave that a visitor gave another ship's officer, in an older save (gate 8b)

**What was wrong** (S2 of the officer's reader's VERDICT-29). On builds before the third stage the player,
a visitor aboard another ship, told her officer "you may heave to" or "set the royals" at her prompt, and
his word was taken for her captain's. This build takes no leave from a visitor. So a save of such a game
had two roads that disagreed: by its checkpoint the leave stood and her officer worked her by it, by a
replay it was never given, and nothing was said.

**What is so now.** As the checkpoint is opened, the words that gave a station its leave are heard again
from the log (`reports._heard_again`), as they were already; and what the player gave as a visitor lapses.
The player is told, and the station: "Leave given the officer of the watch of the X by one who was not
her captain has lapsed: heave to; set the royals. An older build took it for her captain's. It is to be
asked of her captain." (Not "by a visitor aboard her": he may have spoken from a quay, or from his boat.)

**How it is known** that he was a visitor then: by the lines in the ships' logs of where he went (come
aboard, away in a boat, put ashore), for an older save has nothing else of it. Following her from his own
deck, or from a third ship, his word was her captain's, and stands. In a boat or ashore it was his own,
and lapses, as a replay has it (`movement.person_of_actor`). Two musts of the play's reader on
83f6895b, both of his own word lapsing:

- he is known in a boat's line BY HIS NAME: an id is a post, a frigate's captain is `captain` as ours is,
  and her captain sent home in our boat was taken for him;
- his word and his boat IN ONE SECOND, given with the clock stopped, are in two ships' logs: the save's
  inputs, which have both ships' orders in their turn, say which came first (`reports._came_first`). What
  the second itself brought came before any order in it. Where the inputs do not show it, his word stands.

**Ten games** made on 10afb4b7 and opened here by both roads:

| Given to the X's officer | By the checkpoint, before | By it now | By the replay |
|---|---|---|---|
| aboard her: "set the royals", "you may heave to" | both stand | none; said | none |
| from his own deck, following her: "you may tack ship" | stands | stands | stands |
| the same, then aboard her "you may heave to" | both stand | tack ship; said | tack ship |
| aboard her, and he is home at the save | stands | none; said | none |
| from his boat, on his way to her | stands | none; said | none |
| aboard her, and one of two taken back by him | the other stands | none; said | none |
| his own officer's leave beside it | stands | stands | stands |
| following her, her captain, a frigate's, having gone home in our boat | both stand | both stand | both stand |
| following her, and in the same second off to her in the boat; then "you may heave to" aboard her | both stand | the first; the second said | the first |
| given from his own deck, and TAKEN BACK aboard her | none | none | stands |

The last is left: a replay refuses his taking back too, and so keeps the leave. By the lead's ruling of
24 December a leave taken back never stands again after a load.

A save opened and saved again by a build of the third stage has its leave kept already, and is not heard
again. No such build has gone to a player.

**Tests:** `tests/test_leave_a_visitor_gave.py`, six.
