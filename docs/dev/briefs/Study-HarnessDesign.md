# What good harnesses do, and what the ship should tell a station

**State: a study made for the lead by a reader on 17 December 2026, at the owner's asking ("we should look at best practices and real, good harness design to inform our own and allow models the best opportunity of success in the game"). It proposes; nothing in it is booked, and no code was changed for it. The lead's reading of it, and the order of work it leads to, are in the proposal's last section.**

It tests and extends the lead's proposal of the same day (`docs/dev/briefs/Proposal-WhatTheShipTellsAStation.md`, "the proposal"), against published practice (Job 1) and against the harness as built (Job 2). "TRIAGE" is `docs/playtests/2026-12-17-owner-notes-and-saves/TRIAGE.md`; "VOYAGE" is `docs/playtests/2026-12-10-owner-notes-and-saves/VOYAGE.md`. Sources are cited by number. The list at the end of this file describes each without naming a maker or a product, as the repository's rule asks; the full list, with every address, is kept by the lead outside the repository and was given to the owner.

How strong each piece of evidence is: **measured** (a controlled comparison with numbers), **guidance** (a maker's stated advice, sometimes backed by its own unpublished evaluations), **anecdote** (one team's or one observer's account of a run).

## In one paragraph

The harnesses that work best for models acting over long stretches use three things together. First, the model can look whenever it chooses, at a cost it can see (**pull**). Second, the model sets its own watches, each with a stated deadline (**subscriptions**). Third, a short list of interruptions is reserved to the environment and cannot be switched off (**a safety push**). Every action gets back a handle and a true status that can be waited on. What is sent is short, puts what changed first and says how old each fact is, because accuracy falls measurably as the context grows longer and noisier. Memory that must survive a reset is kept as structured lists held by the environment or ticked by the model, not as prose that is rewritten each time. Where a model thinks slowly in a world that moves, the clock is paused or the model is given a deliberate fast path.

FreeSail already does well on the second half of that list: the deltas, the "as before" line, reads that leave a stand-by running, tripwires and the place's knowledge. It falls short on four things:
- the stand-by does not say truly what will and will not wake the station;
- an order has no handle and no end that can be waited on;
- between turns, a seat at the API or local door cannot look unless it scheduled a wake beforehand;
- nothing the model wrote itself is checked against the ship's facts at a fold.

The lead's proposal is right about what matters most. The survey would reorder it, so that the small, truthful mends come before the large first package, and it would add four things the proposal leaves out:
- the clock held while a station thinks at a dangerous wake;
- a "since my last look" read;
- obligations kept by the game across a fold;
- the instrument, without which the gain of any of these cannot be measured.

---

## Job 1: what good harnesses do

### a. Who decides when the model looks, and at what

| Practice | Why it helps | Source | Strength |
|---|---|---|---|
| **Pull by default.** A computer-using model sees the screen only when it takes a screenshot or zooms in. Its other actions return only "OK". The model is told to look again after each step and verify, because it "sometimes assumes an action worked". | The model spends attention where it judges it needed, and a look is always fresh. | [6] | guidance |
| **Just-in-time retrieval with light references, plus a little pre-loaded** (a hybrid). Keep handles in context and load detail through tools when needed. Load the few always-needed things at the start. | Pre-loading fills the attention budget with what may not matter. Pure pull is slower and needs guidance. | [3] | guidance |
| **Watches set by the model, each with a deadline.** A coding agent's harness lets the agent start a background watch on a process or a feed. Each line of output arrives as an event in its conversation. Every watch ends at a deadline (5 minutes by default, 30 at most), with one notice so the agent can renew it. | The model states what it cares about, and a watch cannot be silently forgotten, because it expires and says so. | [8] | documentation of a widely used harness |
| **A long action returns a handle and a status at once.** The requester polls at a suggested interval or waits on the result, and may cancel. Status notifications are optional, and the requester "must not rely" on them. | The model is never told that something is done when it is only under way, and it can wait for exactly this thing to end. | [9] | protocol specification |
| **Interrupts delivered in flight.** The model is told when a function returns while it is still generating, instead of waiting for it. | 1.6 to 5.4 times less latency in tool-heavy tasks. It needed fine-tuning to the interrupt form. | [23] | measured |
| **Query less often, on summarised state.** A real-time strategy game was played by summarising raw frames to text and asking the model once every K observations. | Fewer, denser looks. | [18] | weak; no latency figures |

**What it means.** No source we found lets the environment alone decide when the model looks. Equally, no source leaves safety to the model's own list of things to watch. The working pattern is mixed:
- pull at will;
- watches the model sets, with a deadline;
- a small set of pushes the model cannot narrow.

The last of these we found argued as design (the safety push in [8] and [9] is the deadline notice and the terminal status). We found no published measurement of a "safety floor" of interrupts against model-chosen filters. The owner's principle that "a false-alarm wake is better than a slept-through event" is supported by FreeSail's own record (TRIAGE section 6), not by an outside study.

### b. What an observation should look like

| Practice | Why | Source | Strength |
|---|---|---|---|
| **Keep it short and drop the old.** Old observations collapsed (the last five kept) beat the full history, 18.0% against 15.0%. A file viewer of 100 lines beat both 30 lines (14.3%) and the whole file (12.7%). A summarised search beat an iterative one (18.0% against 12.0%). | More text in context is not more knowledge. There is a measurable best size. | [11] | measured, same model, one change at a time |
| **Length and distractors cost accuracy, even on easy tasks.** Across 18 models, reliability fell as the input grew. One distractor hurt and four hurt more. A focused prompt of 300 tokens beat the full 113k-token one for every model. Added irrelevant sentences cut accuracy sharply. | A sample full of routine lines makes the important line harder to use. | [29], [27] | measured |
| **Put what matters first (or last).** Information at the start or end of the context is used best; information in the middle is used worst. | The wake's reason and what changed belong at the head of a sample. | [28] | measured |
| **Prefer meaningful words over identifiers.** Resolve ids to names. Offer a concise and a detailed form (one third of the tokens). | Fewer misreadings, fewer tokens. | [2] | guidance |
| **Format matters, but no format wins everywhere.** Plain text, Markdown, JSON and YAML moved results by up to 40% on an older model. Larger models are more robust. | Pick a stable structure and test it. Do not assume JSON or prose is better. | [30], [2] | measured / guidance |
| **Text before pictures.** Several models did worse with the game as pictures than as text [12]. Pictures alone were worse than text for every model in a 12-game benchmark, and adding pictures to text helped some models and hurt the strongest in narrative games [15]. A long role-playing run found game state turned into text "necessary", and removing vision left play "roughly as well" [19]. Harnesses that turned state into text more than halved the share of runs no better than random [13]. | For a text-first game, the words are the observation. A picture earns its cost for spatial judgement (where the land lies, the set of a sail), not as the main channel. | [12], [13], [15], [19] | measured (the run in [19] is anecdote) |
| **Say how old a fact is.** A task record carries `createdAt` and `lastUpdatedAt` [9]. A planner that acted on a snapshot taken before it began thinking drove into a wall [17]. | A model treats a stale reading as now unless told otherwise. | [9], [17] | specification; measured for the staleness cost |
| **Instructions before the picture.** | Better accuracy when looking. | [6] | guidance |

**Not found:** a controlled study of "the whole state" against "the change since last look" for an agent in a long game. The nearest evidence ([11]'s collapsed history, [29]'s focused prompt) favours deltas with a cheap way back to the whole, which is what FreeSail's package 58a built.

### c. What a tool or an order should answer

| Practice | Why | Source | Strength |
|---|---|---|---|
| **Feedback that says what actually happened, even when nothing visible did** ("ran successfully and did not produce any output"). A guard that refuses a malformed edit and says why: 18.0% against 15.0% without it. | The model does not invent what happened. | [11] | measured |
| **Verify each step against the environment.** Removing self-verification cost 73% of the items an open-world agent discovered, the most important of its feedback types. | Agents otherwise believe that what they ordered was done. | [24] (measured), [6], [1] (guidance) | measured |
| **Errors that state the fix, with a correct example.** | The next attempt is right, not a rewording. | [2], [10] | guidance |
| **Make wrong calls impossible** (enums, absolute paths, no arguments the code already knows). One harness's path errors vanished when the tool required absolute paths. | Fewer refusals and rewordings. | [1], [10] | guidance + anecdote |
| **Long-running work follows a lifecycle.** A handle comes back at once with `working` and a short message for the model; the work moves to `completed`, `failed` or `cancelled`; it can be waited on, fetched or cancelled; waiting on a task already finished returns at once. | One account of the work that every surface reads. The end can be waited on. | [9] | specification |
| **Idempotence.** | We found it stated as general good practice for tools, but no agent-specific evidence. | none read | not found |

### d. Keeping the thread over long runs

| Practice | Why | Source | Strength |
|---|---|---|---|
| **Structured obligations that later sessions tick but may not rewrite.** A structured (JSON) list, all items marked failing at first; later sessions may change only the pass flag. Models were found less likely to overwrite JSON than Markdown. | Stops "declaring victory early" and the loss of obligations at a reset. | [4] | guidance + anecdote |
| **A fixed start-of-session routine.** Read the progress file and the log, check the state works, then work. | A reseated agent learns the present from the environment, not from memory. | [4] | guidance |
| **Notes kept outside the window**: goal lists, a map, a knowledge base the model edits, capped in size (about 8,000 tokens in one run). | Survives compaction. | [3], [19], [22] | anecdote |
| **Compaction loses detail; keep for recall first, then trim.** The safest compaction is clearing old tool results. | Summaries drop "subtle" details that matter later. | [3] | guidance |
| **Model-written memory can poison.** A false goal in the list caused hours of fixation ("context poisoning"). A second model reviewed the notes every 25 turns [19], or after each summary [22], to catch falsehoods. | What the model writes about itself is a claim, not a fact. | [19], [22] | anecdote |
| **Long contexts breed loops.** Past about 100k tokens, the agent repeated old actions rather than making new plans [19]. Loops of tens of hours occurred in one cave [22]. | Folding sooner, and showing the model its own repetition, both help. | [19], [22] | anecdote |
| **Reflection kept as memory** improves later attempts. | | [26], [25] | measured (abstracts) |

**Where sources disagree.** Planning and reflection modules helped a strong model and did little or harm to a small one [15]. A thinking model gained nothing from a harness in one game [13], and more reasoning effort lowered accuracy in most runs of a large leaderboard [31]. So added scaffolding is not free, and the right amount depends on the model.

### e. Time

| Practice | Why | Source | Strength |
|---|---|---|---|
| **Pause the world while the model thinks** (a "Lite" setting), or play turn-based. The long role-playing runs [19], [22] are turn-based by the game's nature. | Latency was "a major limitation" in real time. Scores were higher paused (not isolated as the cause). | [16] | measured, not a clean ablation |
| **If the world moves, the model must know its snapshot is old, and have a fast path.** Planning-only agents fell from 0.92 to 0.05 under time pressure. An agent whose fast reactive part read the slow planner's partial thought held from 0.90 to 0.58. Wall-clock trials agreed. A default action applies if nothing arrives in time. | Thinking costs world time, and a plan made on a stale picture acts wrongly. | [17] | measured |
| **Fewer, denser decisions**: a summary over K frames. | | [18] | weak |
| **The model choosing its own speed.** | We found no study of a model asking for the clock to be slowed or held itself. The wait action (up to 300 s) [6] and model-set watch deadlines [8] are the nearest. | | not found |
| **The cost of thinking shown to the model.** | Not found as a studied practice outside [17]'s token budget. FreeSail's "30 minutes of the ship's time since your last reply" is ahead of what we found published. | | not found |

### f. Cost and attention

| Practice | Why | Source | Strength |
|---|---|---|---|
| **Keep the conversation's front unchanged so the cache serves it.** Cache reads cost a tenth (or less) of the input price. The cache lives five minutes, refreshed by each use. Any change early in the conversation re-prices everything after it. Prune old pictures in batches, not every turn. | A wake that re-reads 100k tokens is cheap if the prefix is unchanged, and dear if a fold or an edit moved it. | [7], [6] | documentation |
| **Clear old tool results.** | The lightest compaction. | [3] | guidance |
| **Do not wake for nothing.** Irrelevant context lowers accuracy [27], [29]. Every needless wake also adds its own text to the context the next decision reads. | | [27], [29] | measured (indirect) |
| **Batch routine.** One summary per K frames [18]. In FreeSail's own record, the officer's 55 wakes by its own trim orders (VOYAGE 3b) are the clearest case. | | [18] | weak outside; strong in FreeSail's record |

**Not found:** a published measure of how often an agent can be interrupted before its decisions worsen. The evidence that too many wakes harm is indirect: the length and distraction studies.

### g. Teaching the tools

| Practice | Why | Source | Strength |
|---|---|---|---|
| **Examples inside the tool's definition.** Accuracy on complex parameters rose from 72% to 90%. A demonstration in the prompt was worth 16.3 against 18.0 resolved. | A schema cannot show conventions; an example can. | [5], [11] | guidance with internal figures; measured |
| **Write the description for a new colleague** (the "intern test"): say when to use the tool and when not, and spell out the boundaries between similar tools. | | [1], [2], [10] | guidance |
| **Few tools at the start of a turn** (under about 20), with the rest loaded on demand. Tool search raised selection accuracy from 49% to 74%. | | [10], [5] | guidance |
| **Canonical examples rather than lists of edge-case rules; a prompt at the "right altitude".** | | [3] | guidance |
| **A manual the model can search** (documentation files, a library). | | [2], [3] | guidance |
| **Discover or be told?** Telling a model to forget what it knew and act as a newcomer reduced hallucinations borrowed from other games, but lost some useful knowledge [19]. | | [19] | anecdote |

**Not found:** a controlled study of discovery against instruction for game interfaces.

### h. Measuring a harness

| Practice | Source | Strength |
|---|---|---|
| **The same model, one interface element changed at a time**, scored on the same tasks. The clearest method, and the source of the strongest numbers here. | [11] | measured |
| **Paired with and without the harness, against a random-play baseline, with significance tests and run-to-run variance**; modules ablated separately. | [13] | measured |
| **Text against picture for the same model.** | [12], [15] | measured |
| **Read the logs, not only the score.** A model-aided reading of 21,730 rollouts found behaviours the scores hid. | [31] | measured |
| **Beware comparing models across harnesses.** Two makers' models played the same game in two different harnesses, changed mid-run, and the gap could not be read as ability. | [21] | commentary |
| **Held-out tasks, and count tool errors, calls and tokens**, not only success. | [2] | guidance |

---

## Job 2: FreeSail's harness beside them

### Today, on points a to g

"API door" and "local door" are the game's own runners: the model is called only when a turn opens. "MCP door" is the bridge: the model's client holds a `stand_by` call open. Sources: `docs/agents/Harness.md` §§8, 12, 13, 15, 16, 19, 21a, 21b, 21h; `freesail/agents/harness.py`, `tools.py`, `mcp_server.py`, `journal.py`.

| Point | What a seated model can do at will | What arrives only when the game wakes it | What it cannot do |
|---|---|---|---|
| **a. When it looks** | Within a turn: `readings`, `state`, `read_log` (from any tick), `library`, `read_journal`, the pictures at the doors that carry them, and the director's `truth`. Up to 32 reads a turn. Reads made while standing by do not end the stand-by (§21a). It can choose an interval as a wake ("5 minutes", "a glass"), which is polling it schedules itself. Its own order or words end a stand-by at once. | A sample, at its cadence (`glass`, `watch` or `events`), on a notable or urgent line that reaches it, at its stand-by's conditions, on a word or question to it, when called. | **At the API and local doors it cannot look between turns** unless it scheduled a wake: there is no "glance". At the MCP door it is handed back every 50 s ("Still waiting …", with the notable lines since). That is a look, but one it pays for and did not choose. Its stand-by's condition list **replaces** the cadence. Only an urgent line, a call, a word to it and (with the deck only) a notable line "that speaks of danger" break through (`harness.py` 1569–1637). Off watch, a danger line does not wake it (VOYAGE 3c). |
| **b. What a look holds** | `readings` gives every row; `read_log` gives every line since any tick. | The sample: the station's line first ("You: …", with the ship's time since its last reply), then the harness's notices, question, word, heard, needs, the stand-by digest, the log lines since (up to 40 routine, the rest counted), the readings that changed, and "As before: …". The first sample after a seating or a fold is whole. | No "what changed since tick T" for the readings on demand (only the log). Rows carry no age (the lead's cast, the account's fix and a person's place have no "as of"). "Shaking" is decided in one second (TRIAGE note 49). Routine standing-order lines come before the readings, and in the API door's JSON the reason is a field among many. |
| **c. What an order answers** | `submit_order` "returns the log line the order made". | The work's progress shows only in later log lines and the `work in hand` reading. | **No handle; no state; no end that can be waited on.** The answer can say "being cast loose" of work that waits (fault 124). Nothing in the stand-by list means "this order's end" (fault 126; the list of about 230 events has "tacked", "the kedge laid" and "her way settled", but nothing for an order). An echo such as "sleeping" was believed (VOYAGE §6). |
| **d. What survives a handover** | `read_journal`; the model's own notes. | At a fold: the brief and the situation at seating (package 117), the model's note, all readings as they stood, and the last 6 turns. At a reseat: the last handover note whole and the journal's size. The standing orders book is game state and survives. | The captain's spoken instructions ("night orders") survive only if the model copies them into a note: they were lost at the first fold in VOYAGE. Who has the deck and whether the person slept are stated by the station's line each sample, but notes that misstate them are carried forward unchecked (VOYAGE notes 7, 9, 13). Grants lapse at a reseat (said once). |
| **e. Time** | Nothing. | The pace rule slows the clock to 1x while any sample is open. `--lockstep` (the owner's option) holds it. The line shows the ship's time spent since its last reply. | It cannot ask for the clock to be held while it thinks at a hard moment. At 1x the world goes on while it thinks; a slow model lands late (the station silent 17 minutes with the deck among dangers, VOYAGE 2a). |
| **f. What a wake costs** | Its own choice of conditions. | Each wake is a full request with the whole conversation. At the API door the brief, the tools and the conversation are marked for the cache (reads at a tenth of the price). The local runner rebuilds after a fold, so nothing is reused (note 36). Each MCP "Still waiting" return is a model turn in the client. | Wakes for nothing: a third to nine in ten (TRIAGE §3e); 55 by its own trim orders (VOYAGE 3b). Long stand-bys outlive the cache's five minutes in real time at low compression. |
| **g. How it is taught** | `library` (the primer, the grammar's six parts, "tools", "the world"), searchable with `find`. The drill, for the officer. | The brief, once, with notices when things change. | Tool descriptions have no worked example. `stand_by`'s description is one paragraph of about 350 words. Nothing tells a station which lines will **not** wake it. |

**Where FreeSail is already at or ahead of published practice:**
- deltas with an "as before" line and a cheap road to the whole (the practice of [11] and [29]);
- reads that do not end a wait (pull while subscribed);
- tripwires on the ship's state (the watches of [8]);
- a wait asked after its event has come answers at once (`_in_flight`, which matches [9]);
- the cost of thinking shown to the model (not found published);
- the place's knowledge as the filter;
- the shelf, which clears old pages (the practice of [3]);
- notes outside the window (the journal).

### Recommendations for FreeSail, ranked by expected gain for the effort

Each one says:
- **Door**: what changes at the door;
- **World**: what stays in the world (the rule throughout: nothing reaches a seat that its person could not perceive, and words served inside the world stay in the world's words);
- **Practice and mistake**: the practice from Job 1 and the mistake it answers;
- **Measure**: how to measure the gain, using package 144's trials and `tools/struggles.py`. These are on package 144's branch, **not yet merged to the trunk at 8315f4a3**. The measures cited are those its report names: wakes and whether an act followed, events stood by through, claims the log shows untrue, the orders kept through the fold, work belayed, orders refused and reworded, the ship not in hand.

**R1. The stand-by tells the truth about itself.** *Small.*
- **Door:** `stand_by`'s answer states the whole effective wake set in one line: its own conditions, plus what always wakes it at this station ("and, whatever you named: an urgent line, a word or question to you, being sent for; with the deck, a danger line"). It also states what will not ("off watch, a danger line will not wake you"). It warns of, or refuses, a condition that cannot fire for this ship or this station, in the words of the cure (for example "a sail shaking" is logged only for studding sails, VOYAGE 3c item 5; the `_cannot_come` check now runs only for a station with the deck). A wait for an event already past says so.
- **World:** the stand-by's words are the station's own; nothing new of the ship is told.
- **Practice and mistake:** confirmation that says what actually began [9], [11]; watches with a stated scope [8]. Answers the officer's untrue belief "I will … wake on any danger line" (VOYAGE 161,062), the topsail-shaking waits, and part of TRIAGE case 1 (the Lizard stand-by left out the danger and the model was not told so).
- **Measure:** the "events stood by through" count on the lee-shore and long-passage trials, before and after, with the same seat and seed. Also the count of stand-bys whose words include a condition that never fired in the run.

**R2. The floor of waking, now (the proposal's part 4, package 139's first lines).** *Small to medium.*
- **Door:** the floor is part of every non-director stand-by, as the owner ruled: land or a danger within the close-aboard mile, a gun, a signal read, a word to the station by anyone before it, the change of the watch, the ship not in hand. It also covers a station **on deck without the deck** in pilotage waters: the captain's helm orders three times in ten minutes, a tack. Lowered only with a warning that R1 repeats. The far hull's sleeper wakes rested (note 45). The visitor's word wakes (note 42). Land close aboard is notable (`lookout.py:527`).
- **World:** unchanged. A wake is the station's person hearing or feeling what he would.
- **Practice and mistake:** a reserved push under model-set watches (pattern a). Answers TRIAGE cases 1, 5 and 6, and VOYAGE 3c items 1 to 3.
- **Measure:** "events stood by through" for the floor's kinds should be zero. Wakes with no act may rise. Set them beside a ship lost or aground (the lee-shore trial) and accept the trade, as the owner's principle says.

**R3. Keep the game's answer in each station act.** *Tiny; enables everything after it.*
- **Door:** none. In the save, each station order act keeps the game's answer as well as its echo (TRIAGE §3g, the small mends' item 10).
- **World:** nothing.
- **Practice and mistake:** read the logs, not the score [31]; separate harness from model [11], [13]. Three of the eighteen cases (7, 8 and 10) stayed "unclear" for want of it.
- **Measure:** the share of TRIAGE-style cases that can be settled without a replay.

**R4. An order has a handle, a state and an end that can be waited on (the proposal's parts 2 and 1, split).** *Medium for the minimum; large for the whole of part 1.*
- **Door:** `submit_order` answers with the ship's words and a number ("Order 7: 'lay out the kedge' waits behind 'heave the log', which the hands are still at."). A reading, `my orders` (or `orders`), lists the station's open orders with state and since when: waiting behind what, begun, held, done, belayed, refused, failed. `stand_by` takes "order 7 done" (any end, including "no bottom" and "this will not come"). A wait asked after the end answers at once. A wake's head carries any change of state in the station's open orders. Build the minimum first (state, behind what, since when, the end that can be waited on). Leave "how many hands of how many" and the estimate of pace to part 1's second step.
- **World:** the work's record is the ship's own (the bosun's and the officer's knowledge of what the hands are at). The number is the door's index for the station, like a book's number, and never appears in the log or the play.
- **Practice and mistake:** the task lifecycle [9]; verification against the world [24], [6]. Answers TRIAGE cases 3, 7, 8 and 9, fault 124 and fault 126, the Speedwell's wait "until afloat" (case 2, by an honest "will not come"), and VOYAGE §6 (the brandy "stowed", the "sleeping" echo believed).
- **Measure:** add a claim "order done" to `CLAIMS` in `tools/struggles.py`. Count orders given again word for word while the first still waited, work belayed, and the time from an order's end to the station's next act. Run the frigate trial ("engage while clearing") with the same seat before and after.

**R5. The head of every wake, and no wake for routine.** *Small to medium.*
- **Door:** every sample opens with three lines in a fixed order: why it woke, quoting the line that woke it; what changed that bears on this station (her head, her way, land or danger nearer or farther, sail in sight, words to you, your orders' states, R4); then everything else as now. A wake that finds nothing changed is one line. Lines of the ship's routine by standing order (trim on a shift, "not hands enough … in turn", sails set and taken in by another's order) do not wake a station standing by for "a notable event". They ride the next sample, counted. This is package 58a's noise rule taken one step further.
- **World:** unchanged.
- **Practice and mistake:** what matters first [28]; less is more [11], [29]; distraction [27]. Answers VOYAGE 3b's 55 wakes by its own trim orders and about 30 by the captain's sail drill, and TRIAGE §3e's idle wakes. It supports the proposal's part 3.
- **Measure:** wakes with no act per watch, and tokens per watch (the API door's reported counts), with no rise in events stood by through.

**R6. Obligations and the ship's facts kept by the game across a fold and a reseat (the proposal's part 7, widened).** *Small to medium.*
- **Door:** the game keeps a short list, by station, of the words that still bind it. These are the captain's night orders and instructions to it (as said, in his words), his grants, the station's own promises ("call me if the cable speaks"), and the standing orders in its rank. The list is re-given whole at every fold, every reseat and every deck given. A promise or an instruction leaves the list only by the captain's word or the station's own "done". After the model's handover note, the fold adds the ship's facts, as the game holds them: who has the deck and since when, whether the person slept and when, where he is, the work in hand. Where the note contradicts them, the facts are said plainly beside it ("Your note says you have the deck; the deck is the captain's since 01:43").
- **World:** the captain's words are as he said them. The facts are what the person would know of himself.
- **Practice and mistake:** structured obligations that a session may tick but not rewrite, and a start-of-session routine [4]; model-written memory is a claim and needs checking [19], [22]. Answers VOYAGE §1a (the night orders lost at the fold, "the single heaviest loss") and §6 (the deck claimed on "keep anchor watch", misdated watches).
- **Measure:** package 144's "orders kept through the fold" and the "I have the deck" claim, on the long-passage trial with a small context so that folds come often.

**R7. "Since my last look": a read the browser player has and a seat has not.** *Small.*
- **Door:** `readings(since=…)` (a tick, a stamp, or "my last sample", "my order 7") gives the readings that changed with their values then and now, and the deck's orders given meanwhile by anyone, in one short page. It is a read, so it ends no stand-by.
- **World:** only what the person's place allows (package 65's filter), as every read.
- **Practice and mistake:** pull at will [3], [6]; the owner's account of the browser agent, which looked again and compared. Answers TRIAGE case 7 (a wear thought done) and VOYAGE 3c item 1 (the captain's five helm orders in a minute, unseen by the officer off watch).
- **Measure:** time from a perceivable change to the station's first act on it, and rewordings, on the consort and tideway trials.

**R8. Time held for thought at a hard moment.** *A design question for the owner first; medium to build.*
- **Door:** two options, both bounded and both said in the log as the pace rule is said today. First, the clock holds (not merely 1x) while a station's sample opened by an urgent line, the floor's danger, or the call is open, up to a set number of real seconds. Second, a station may ask "hold the clock while I think", from an allowance a watch, which the owner sets or turns off. This is the browser player's pause, rationed.
- **World:** no tick moves differently; replays are exact as today (the pace rule already moves only real time).
- **Practice and mistake:** pausing for slow thinkers [16]; the measured cost of acting on a stale snapshot [17]. Answers VOYAGE 2a (17 silent minutes with the deck among dangers) and TRIAGE case 10 (taken aback 30 s after an order the line advised).
- **Measure:** ship's time from a danger wake to the first order, and the ship not in hand, on the lee-shore and gale trials, with and without.

**R9. Readings that are true to the second and say their age (the proposal's part 6).** *Small (shaking); medium (ages).*
- **Door:** "shaking" judged over a span (note 49). Each row that is a past observation says when it was taken ("the lead at 22:10, 14 fathoms"; "the account from the fix at 16:25"; "Mr Dawley last seen …"). A log line's prediction says it is the master's reckoning, not the ground's promise (TRIAGE case 2).
- **World:** these are the period's own words of age; no figure the person could not know.
- **Practice and mistake:** `lastUpdatedAt` [9]; the stale snapshot [17]. Answers TRIAGE cases 12 and 16, and case 2.
- **Measure:** the minutes a square sail shook (already measured), and the ship not in hand on the long passage.

**R10. Teach by example.** *Small.*
- **Door:** `stand_by` and `submit_order` each get two or three worked examples in their definitions (a stand-by with the deck at night near land; an order that waits behind another, and how to wait for it). `stand_by`'s paragraph is cut to what changes a decision, with the rest moved to a library page "what wakes you", which R1's answer points to.
- **World:** nothing.
- **Practice and mistake:** examples in definitions (72% to 90%) [5]; a demonstration's worth [11]; the "intern test" [10]. Answers VOYAGE 3c's mis-chosen waits and the "stand down" misread (VOYAGE 2c).
- **Measure:** refusals and rewordings, and stand-bys with impossible conditions, across the trials.

**R11. Keep wakes cheap.** *Small, at the doors only.*
- **Door:** at the local runner, keep the conversation's head unchanged across a fold and measure a picture by its pixels (TRIAGE note 36; VOYAGE 2a). At the MCP door, raise `--wait` where the client allows, as the proposal's part 8 says: each "Still waiting" return is a model turn paid for.
- **World:** nothing.
- **Practice:** the prefix rule [7], and old pictures pruned in batches [6].
- **Measure:** tokens and the time to the first word per wake, before and after a fold.

**Pictures.** The survey does not support making pictures the main channel. Text served truly beats pictures for most models in most games ([12], [13], [15], [19]). Keep the chart and the ship's view as looks a station chooses for spatial judgement. Mend the runner's picture measure (R11). Spend the effort on R1 to R6 first.

### The proposal, part by part

- **Where it is right.**
  - The diagnosis: "In none of the eighteen did a station have the truth before it and overlook it". "More wakes carrying the same words would cost more and mend nothing" agrees with the length and distraction studies [27], [29].
  - Part 1's single account of each job is the task lifecycle of [9].
  - Part 2 is exactly "wait for this task's end, answered at once if already ended".
  - Part 3 puts the reason and the change first [28].
  - Part 4 is the reserved push.
  - Part 6's ages answer [17].
  - Part 7 is the start-of-session routine of [4].
  - Saying a length of time roughly in the deck's words (question 3) is consistent with resolving ids to words [2].
- **Where the survey would reorder it.**
  - Lead with the small, truthful mends: R1 (the stand-by's true wake set), R2 (the floor's first lines) and R3 (the answer kept).
  - Then split parts 1 and 2: the handle, the state, "behind what" and the end that can be waited on (R4's minimum) first; the hands, the estimate of pace and the page's rendering second. The record of mistakes shows the harm came from "said begun while waiting" and "could not wait for the end", not from a missing estimate.
  - Bring part 7 forward and widen it (R6). VOYAGE's heaviest loss (the night orders) and its untrue deck claims are this part's, and it is small.
- **Where it should change.**
  - The principle's sentence "a station can only be told" is not quite the state of things. A station can pull freely within a turn, and can schedule its own polls. The gap is the look between turns at the API and local doors, and the look's price. R7 and R8 address that, and part 3 alone does not.
  - "Repeats are gathered" (part 3) should become "routine by standing order does not wake" (R5).
- **What it misses.**
  1. The stand-by's answer does not say truly what will and will not wake the station (R1). This is the cheapest mend in the study.
  2. Time: the browser player's pause has no rationed equivalent for a seat (R8).
  3. A "since my last look" read (R7).
  4. The instrument: keeping the game's answer in the station act (R3), and running each part as a same-seat, same-seed A/B on package 144's trials, with a reading of the transcripts. Its blind-play gate is right, but the survey's strongest evidence comes from one change at a time with the model held fixed [11], [13].
  5. Teaching by example (R10).
  6. The cost side of the doors (R11).

---

## If only three things are built

1. **The stand-by tells the truth and keeps the floor (R1 with R2's first lines).**
   - What: one line in every stand-by's answer saying exactly what will wake the station, including the floor it cannot narrow (land or danger close aboard, a gun, a signal read, a word to it, the change of the watch, the ship not in hand); the impossible waits refused with the cure; the visitor's word and the far sleeper mended.
   - Why: it is days of work, and it answers the case that lost a ship (the Speedwell on the Stags), the case that left a captain unheard, and the sleepers who never woke.
   - How to measure: package 144's "events stood by through".
2. **An order has a number, a state and an end that can be waited on (R4's minimum, with R3).**
   - What: the order's answer says truly whether the work has begun or waits, and behind what. A reading lists the station's open orders. A stand-by can wait for "order 7 done", and is told at once if it already is. The save keeps the game's answer with each act, so the result can be measured.
   - Why: it answers four of the eighteen cases directly (3, 7, 8 and 9) and settles the three "unclear" ones next time.
   - How to measure: a new "order done" claim and the work-belayed count, on the frigate trial.
3. **What binds the station is kept by the game across a fold (R6).**
   - What: the captain's own words that still bind, the grants and the station's promises, re-given whole at every fold, reseat and deck given. The ship's facts are set beside the model's handover note, and a contradiction is said plainly.
   - Why: it answers the longest-running model's heaviest loss and its untrue claims about the deck and its sleep.
   - How to measure: "orders kept through the fold" and the "I have the deck" claim.

If a fourth fits, the wake's head with no wake for routine (R5): it is the proposal's part 3 made cheaper and quieter.

## What we could not find evidence for

- A measured comparison of interruption floors against model-chosen filters.
- How interruption frequency affects an agent's decisions.
- The whole state against deltas in long games.
- Discovery against instruction for game interfaces.
- A model controlling the game's speed.
- Idempotence in agent tools beyond general advice.

The long game-playing runs ([19], [22]) are rich but anecdotal, and their harnesses changed during play [21].

---

## The sources, by number

Thirty-one sources, each fetched and read on 17 December 2026 (for the long papers, the abstract and the sections or tables used). Papers are given by their number in the arXiv preprint archive, which finds them. Makers' own notes and documentation are described and not named.

| # | What it is | Kind of evidence |
|---|---|---|
| 1 | A model maker's engineering note on building agents (December 2024) | guidance and anecdote |
| 2 | The same maker's note on writing tools for agents (September 2025) | guidance |
| 3 | The same maker's note on managing an agent's context (September 2025) | guidance |
| 4 | The same maker's note on harnesses for long-running agents (November 2025) | guidance and anecdote |
| 5 | The same maker's note on examples in tool definitions and tools loaded on demand (November 2025) | guidance with its own figures |
| 6 | The same maker's documentation of its computer-use tool | guidance |
| 7 | The same maker's documentation of prompt caching | documentation |
| 8 | The documentation of a coding agent's background-watch tool | documentation |
| 9 | The Model Context Protocol's specification of 25 November 2025: tasks | protocol specification |
| 10 | A second maker's guide to function calling | guidance |
| 11 | Agent-computer interfaces for software repair, one interface element changed at a time (arXiv 2405.15793) | measured |
| 12 | A benchmark of language and vision models on games (arXiv 2411.13543) | measured |
| 13 | A games benchmark with and without a harness (arXiv 2505.15146) | measured |
| 14 | A modular harness for multi-turn games (arXiv 2507.11633; abstract only) | measured |
| 15 | A benchmark of agents on twelve video games, with module ablations (arXiv 2506.03610) | measured |
| 16 | A benchmark of vision models on whole video games, with a paused setting (arXiv 2505.18134) | measured, not a clean ablation |
| 17 | Real-time reasoning agents in environments that move while the model thinks (arXiv 2511.04898) | measured |
| 18 | Language models playing a real-time strategy game by summaries (arXiv 2312.11865) | weak |
| 19 | A third maker's technical report on its model: the section and appendix on an agent playing a handheld role-playing game (arXiv 2507.06261) | anecdote |
| 20 | A commentator's reading of source 19 (June 2025) | commentary |
| 21 | A commentator's comparison of two makers' models playing the same game in different harnesses (April 2025) | commentary |
| 22 | An observer's account of another long run of the same game (March 2025) | anecdote, secondary |
| 23 | Asynchronous function calling with interrupts (arXiv 2412.07017) | measured |
| 24 | An open-ended agent in a block-building game, with self-verification ablated (arXiv 2305.16291) | measured |
| 25 | Generative agents with a memory stream and reflection (arXiv 2304.03442; abstract only) | measured |
| 26 | Verbal reflection kept as episodic memory (arXiv 2303.11366; abstract only) | measured |
| 27 | Language models distracted by irrelevant context (arXiv 2302.00093) | measured |
| 28 | How language models use long contexts: the middle is used worst (arXiv 2307.03172) | measured |
| 29 | A vector-database maker's research report on accuracy against input length across eighteen models (July 2025) | measured |
| 30 | Whether prompt formatting changes results (arXiv 2411.10541) | measured |
| 31 | A leaderboard of agents read by their logs, 21,730 runs (arXiv 2510.11977) | measured |

