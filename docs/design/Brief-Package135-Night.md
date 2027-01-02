# The night of 2 January 2027: three sessions, and what holds for all of them (package 135)

*From the ships session. The owner's words are V-g108 and V-g109 in `Decisions-Package90-2026-11.md`:
"you are clear to continue through to the Indefatigable and the 64 and 74, then stopping after those have
been brought up to a final presentation level for taste calls and checks for me to check", and "the oars.
You can launch a session to work on animating the oars and sweeps." The plan is
`Plan-Package135-EveryShip.md`. What the frigate has, and how, is `Plan-Package135-Frigate.md`.*

## Who writes what

| Session | Branch | Its own files |
|---|---|---|
| The groundwork (the frigate's builder) | `claude/pkg-135-groundwork` | `client/rooms.js`, `below.js`, `galleries.js`, `inside.js`, and the switches in `shipgl.js` |
| **The razee** *Indefatigable* | `claude/pkg-135-razee` | `tools/ships/indefatigable.py`, `data/ships/razee-44.yaml`, `tests/test_razee_view.py` (new) |
| **The 74**, then **the 64** | `claude/pkg-135-two-deckers` | `tools/ships/bellerophon.py`, `data/ships/seventy-four.yaml`, `tests/test_two_deckers_view.py` (new); then the 64's figures |
| **The oars and sweeps** | `claude/pkg-135-oars` | a new `client/oars.js`, the oars' part of `client/projection.js`, `tests/test_oars_drawn.py` (new) |

**The razee and the 64 are written by one module.** So the two-deckers begin with the 74, and take up the
64 when the razee's figures are pushed and the ships session says so. Where you must change a file of
another's, make it one small commit that says so, push it at once, and name it in your report.

## How to work

- **Base:** the trunk, `claude/dreamy-darwin-d77nty` (the frigate's rooms are on it). Take the groundwork in
  by a merge when the ships session tells you it is ready; never rebase, never force. Push to your own
  branch alone, after each commit; documents alone carry `[skip ci]`.
- **Nothing that sails or fights a ship may move.** You change what is drawn.
- **Simple and cohesive over fine** (V-g73). No carving, no paint beyond what is there. What a ship did not
  have in life she does not get.
- **References:** those named in your brief, cited and never copied into the repository. Where there is
  none: her outside, her dimensions, and what most ships of her kind had, and say that it is judged
  (V-g75). A source that is not in your brief is shown to the owner before it is used.
- **Tests, and nothing more:** your own new file, and the files of what you changed. GitHub's Linux run
  once, on what you present. After a mend, only the files it touches.
- **Commit messages** in plain words, with no trailer and no model or maker named. "They" for any person
  whose pronouns are not known; ships are "she". Nothing under `docs/agents/consent/`.
- One subagent at a time, if you want one.

## Where you stop: the owner's page

You do not name a hash and nothing is merged. You end with ONE PAGE for the owner,
`docs/design/Show-Package135-<Razee|TwoDeckers|Oars>.md`, its pictures in
`docs/design/pictures/package135-<the same>/`:

1. **Pictures, old beside new**, at sea and not in still water (`data/scenarios/blockade.yaml` has a sea).
2. **The taste calls**, five at most, each one plain question with a picture of each choice and your own
   pick first.
3. **What is judged and not sourced**, in a short list.
4. **What to try** in a live preview: the scenario, and the orders to type.
5. **What it costs:** the time of a frame and of a model's picture, by software with no card, before and
   after.
6. What is left, or wrong, said plainly.

Push that page last: its coming is how the ships session knows you are done. If you are stopped or in doubt
on something only the owner can say, choose, say so on the page, and go on.
