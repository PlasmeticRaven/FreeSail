# The owner's notes of play on gate m8a, so far (24 December 2026)

The owner is playing the gate build of milestone 8a (the release `gate-m8a`, with a joined play
copy kept for play by the ships session) and sent these notes and a set of saves on 24 December,
about 19:45 UTC, saying they are partial: "notes and saves run on the gate so far", "even though
I'm not fully through yet". The gate's verdict is not given yet.

- The notes below are the owner's, word for word; nothing is changed.
- The saves stay with the lead and are not in the repository. They are read only by the game's
  own loader, never run and never handed to a builder or a cloud reader. Named games:
  `m8a-gate-dartmouth-cutter-foundered.json`,
  `m8a-gate-merchant-schooner-st-marys-falmouth-to-hostile-roscoff.json`,
  `m8a-gate-merchant-schooner-st-marys-to-falmouth.json`,
  `m8a-gate-spanish-convoy-encounter.json`, `m8a-gate-squadron-cruise-1.json`,
  `m8a-gate-squadron-cruise-2.json`, `m8a-gate-squadron-cruise-3.json`,
  `m8a-gate-tartane-out-of-cartagena.json`, `m8a-gate-tartane-out-of-cartagena-2.json`,
  `m8a-gate-xebec-action.json`, `m8a-neufchatel-cruise-anchored-in-deal.json`; and seventeen
  saves the game named itself (`freesail-seed...-tick...json`), all of the squadron's game, most of them
  near tick 4,056 and near tick 30,720).
- `TRIAGE.md`, beside this file, is the triage of each note against the saves and the code
  (written 24 December). Nothing is built from a note before that, and nothing of carried faults
  255, 257 and 258 until the owner has spoken on them.

## The owner's twenty notes

    1. Is there a max amount of ships rendered in the viewer currently? It should be a setting, and the default should be the amount of full-detail ships currently set as max.

    2. Readings shift when moving between ships, in the sense of knowledge (the name of the sails in sights).

    3. Stations should not be stood down when taken prisoner. Durability of people and stations.

    4. Director seating of Claude CLI

    5. Transfer of hands, stores, spares, and items between ships, either by boat, or when close enough abstracted as realistically explicable.

    6. Player as officer is refused self orders when having not the deck (go to the gunroom refused, how am I refused).

    7. Main takeaway from the start of the m8a-gate-squadron-cruise save is the still insufficient durability of people and coherence of stations. No person should ever be "lost" to the code or "stuck" with no recourse by a word or order in game, as a baseline expectation. What bears most on this is probably the boat system currently, as it leads to much confusion and consternation when different formulations of the boat order result in different behavior, and some behavior which is usually undesirable, like the person being sent by boat either arriving and becoming stuck, or being sent back automatically. The ability to "go to the boat" and use the real boat hull naturally from every ship for each errand, and connecting this with the free transfer of hands, stores, spares, and items, so that, for example, one could go into the boat, have multiple people go into it, and take them one by one to their ships, the people naturally being able to choose to go aboard when they arrive to their ship, and, if a person on the boat wanted to take back a letter or a ton of water, for example, they should be able to as long as the boat might hold it.

    8. I had expected the sweeps would be in as a part of the full implementation of Package 90.

    9. Full and by versus keep her full versus keep her a good full, the differing trims of each and of other variants, and the helm holding to each as with full and by.

    10. The enemy's smoke still moves up and down by the roll of the player's ship.

    11. Let's consider a trial on leeway and tideway versus reality and physical expectations, as I think it may be just slightly out of tune with reality, though I would not say so without some testing of it against a real life standard, or an accurate physical simulation considering every important factor.

    12. WebGL viewer should depict and follow the boat hull when the player/subject is in a boat.

    13. For ships/boats with no pumps, bailing water for a slow or even automatic method of lowering water in the well.

    14. Being taken below and returned to the deck automatically for drafting and writing causes desync in position, orders are refused until manually going below and coming up again, even though everything appears to show that I am back on the deck as far as instruments go.

    15. Possibility of interpolating motion for the player view, for smooth depiction of the ticks and movement?

    16. Guns firing process in viewer should match the actual firing (gun recoils and fires in sync, at least).

    17. Waking when a gun fires at once, rather than after the summary report of shots fired. Someone can tell the instant a ship fires a gun, reasonably, especially their own, and an enemy ship if firing in range and in sight.

    18. For stand-ins/mark depictions: windows, lighting at night, and specific marked lights depicted. Aim to match the coziness of a ship's lights at night, but at settlements and buildings on the shore when within range and at night. Lights in windows can be uncommon/reserved for certain marks/mark types, or even by region and historical accessibility. Consider depth of implementation necessity, reasonable distribution of lights throughout inhabited marks probably enough outside of marked specific lights.

    19. It doesn't seem possible to get out of the inner Cartagena harbor, even in a tartane, as the harbor shoal extends to cover basically the whole mouth, and does not seem to be deep enough to traverse, at least on the 12th and 13th of March 1805.

    20. The stand-in land is actually pretty solid. It's not fully ready, obviously, but it was surprisingly usable so far in areas not intended to be done yet (Dover, Oran)

## The owner's later words on the gate (24 December, about 20:15 UTC): a leaning, not yet the verdict

Word for word, to the lead:

    Thinking about it, I think I'm ready to either pass the gate by verdict, or with only a few small notes for the actual gated work. The sweeps should be added, but, besides that, I am basically comfortable to pass the gate on the terms that the viewer is comfortably up to pilot spec with a few good experimental additions already like the deck view and focused on flag. The heights at Falmouth, Bas, Dover, Cartagena, and Oran have been visually seen by me and are very solid, even the stand-in land is better than I expected as it has some of the important heights (Mount Agustin, for example). Package 90 is solid to pass except for the sweeps not being usable yet. I even towed the tartane, using the towing feature for the first time, and was happily impressed with how simple and well it seemed to work, the boat showing in the viewer and pulling the tartane nicely, returning to towed astern when ordered to come alongside, as the boat was before towing her.

    Do you want me to push anything harder that I haven't in the gate before passing it? I'm quite happy with what I've seen so far, besides any faults in the notes.

The lead's answer: nothing more is needed to pass; the one area the notes and saves do not yet show
is loading one of the long squadron saves and playing on from it, best after a model has stood down
or left in the game, since saves with many model stations are where most of the mends still in
flight sit. Held as the owner's leaning until the owner says the gate is passed. What it says of the
work: the sweeps are the one thing Package 90 still owes; the view is up to the pilot's measure;
the heights seen at Falmouth, Bas, Dover, Cartagena and Oran are sound; towing worked at its first use.

## The owner's ruling of the same evening (about 20:07 UTC), on carried fault 302

Having asked what the two ways would each do, word for word: "Understood, leaving for good should
hold in a saved game."

## The owner's own first question on the squadron's game (24 December, about 20:20 UTC)

Word for word:

    The main question I have about the squadron save is how did the admiral's station become lost after being taken aboard the Bellerophon? I was asleep for the latter end of the current save, and it seems the station for the admiral was lost after being taken to the Bellerophon, as the other captains reported him unable to respond, apparently, or return to the flagship.

Put to the reader of the squadron's saves as the first thing to answer, with the ticks and the
game's own words.

## The sweeps (the owner's note 8), as the record has them

The owner chose sweeps for the King's xebec on 18 November, as a fit (Package 90's Part F, row 6).
On 21 December the lead placed the engine step that works them (A7) after the gate (nudge 295,
X-10), with her order refused in words meanwhile ("Her sixteen sweeps, three men to each, are kept
lashed inboard this cruise; in a calm she lies at her drift till a wind comes."). The gate's
document did not say so among the things known before the start; it named "the tartane's sweeps"
among things to try. That was the lead's omission. The tartane's design names no sweeps. So Package
90 does owe the xebec her sweeps, and A7 is the next thing to be put to the owner after the gate.

## The owner's ruling on note 14 (carried fault 314), 24 December, about 20:22 UTC

Asked whether the captain should stay below after writing aboard a small vessel or be brought up, word for word:

    We can standardize to the captain staying below until coming back up themselves when going below for the writing, and the same for any person taken below or to their work: they return to the deck by their own volition, if an order carries them elsewhere to be performed.

## The owner's verdict (24 December, about 20:35 UTC): passed, with notes

Word for word:

    OK, my verdict for the gate is passed, with notes, and my other verdicts:

    1. Passed, with notes.
    2. WebGL may become the default view, for both player and model. The old view is retained for fallback, but need not gain new features at parity with WebGL.
    3. Bas may keep it's current road, as may Aix.
    4. Accepted.
    5. Yes, my ruling covers any of the currently sourced figures.


    For the backlog consolidation:
    Agreed for most of the ruled consolidations and strikes, except the ship collision package, which can be kept in the backlog archive for consideration. If we do implement collision, it will be fairly simplified and mostly for encouraging proper separation and station keeping. As well, added to the backlog, temperature. At it's basic implementation, it should provide a sourced temperature model which provides a reading akin to the "sky" reading, about the temperature and perhaps humidity if it is coupled. Extending, low and high temperatures could begin to have effects on the ship or crew, pending a full proposal to decide the extent.

    On returning to the deck by their own volition, yes, I think we generally strive to let stations choose their own actions rather than being forced around by the code. There may be exceptions to this which are necessary for smooth and efficient gameplay, but, generally, the main problems I see with stations now are when the game does something to them they don't expect and can't properly control, so we strive to allow better agency and for no order to perform an undesirable and irrevocable action to a station, where possible.

It is recorded with the gate, in `docs/gates/gate-m8a.md`.

## The owner's word on the new view as the default (24 December, about 20:51 UTC)

Asked whether "default" for a model's picture means the trunk's new view or the owner's own pilots (the orbit picture, the deck view), word for word:

    Yes, let's bring in the new viewer work to be merged before we make the view default, as the new features are solid and can be tested further in actual use.

## The owner's word on the squadron's game and the boats (24 December, about 21:00 UTC)

Word for word:

    I think the squadron game is a solid case study for ensuring coherence and stability for people and stations even with complex situational changes and cases. I think it's reasonable that no one giving an order like "send the boat to the <ship> for Mr X" or "send the boat to the <ship> with the captain" and the like should be punished for it with confusing and inconsistent movement and behavior. It's not an edge case to say that a person should have agency enough to know and control whether they go somewhere in a boat or not.

The lead takes it as the standard of the boats' package: a plain boat order does what it says to the
person it names; nobody is carried anywhere without knowing it and being able to refuse or undo it;
and the squadron's game is the package's test case, each miscarried captain and stranded visitor of
that save a scene the work must pass.

## The owner's word on a held officer and the boat (24 December, about 21:07 UTC)

Asked whether a captain should be able to send a held officer by boat without that officer's own word, word for word:

    Hmm, I think, generally, I am inclined to allow the officer to decide when they are held, as I like to encourage agency and choice rather than just "a voice in an automaton". Do you think it's liable to cause a great deal of trouble or rework to do so?

The lead answered that it is no great trouble and is how the people-and-boats draft already stands; taken as the owner's answer on that point.

## The owner's leave to launch the people-and-boats builder (24 December, about 21:09 UTC)

Word for word:

    Yes, you may start the builder session for the people-and-boats package, and I would start it on Fable as it is wide-reaching enough.

## The owner's ruling on a rock's reach and on the modern breakwaters (24 December, about 21:29 UTC)

Asked "Should a rock whose size is known strike a ship only at its own size, not a full cable away?", word for word:

    Certainly, the rock should only represent it's own size if known, and tending towards a more conservative size if unsure. As for the modern breakwaters, we should certainly have them fixed, and we should look for the period sheets or a textual source for them, either already held or not, and you may have them fixed to make the harbors accessible as the period sources would indicate.


## The owner's note on a hail that did not wake the director (24 December, about 23:10 UTC)

To the lead, word for word:

    Note from the gate version: hailed a ship without a station, the director was standing by for a hail through two different stand by wordings for it, and was not woken by my or my officer's hail to the other ship.

Carried fault 346. Kin to carried fault 320 (a hail to the player's own ship gets silence), but the other way about: here the hail went from the owner's ship to another ship that had no station, and the director, who answers for such a ship, was standing by for exactly that and slept through it.

## The owner's word on the size of a rock nobody measured (24 December, about 23:18 UTC)

Asked which margin a rock sized by eye should have (a quarter more than its size, or half a cable more), word for word:

    I am no expert in marine rocks or hazards, but, my intuition is that if their exact dimensions are not known, they should be sized by their implication for the pilotage or navigation in question, i.e., a pilotage known as dangerous and with only a specific good way blocked by rocks or ledges can have their rock sized to the pilotage record. Generally, I expect that, if I cannot see a rock above water to clearly know what to avoid visually, that there will be some way to know by the pilot or by the description and context (a shoal or bar is wider than a rock, in my mind, by assumption for safety) how to not run aground on it.

Recorded under carried fault 330, with the lead's ruling made from it.

## The owner on how a rock that does not show is avoided (24 December, about 23:22 UTC)

Following the word above, word for word:

    I have never sailed in real life, and my boating experience is minimal, but I have navigated regularly around a rock while coming in to dock and leaving, and the way in which it was avoided was 1. Knowing it was there, and it's rough dimensions (it did not show above water, and it was a "sheet" or two of rock more than a single pointed spire that you might imagine) 2. The rock marker above water, a stick, showing the center point of the rock 3. While close and in certain lighting conditions, seeing the rock below the water surface.

Recorded under carried fault 330. The lead reads three things in it: the game's words should give a hidden rock's rough dimensions and shape; a mark on a rock, where the period had one, should be in the chart and seen; and a rock under water may be seen when close, in the right light.

## The owner on the lookout and on hazardous waters as they are in life (24 December, about 23:36 UTC)

Asked whether the lookout should make out a sunken rock by the colour of the water, word for word:

    For the lookout, I think we can work within the currently existing system with this, with little substantive change needed. What I am comfortable with is the legitimate and non-abridged dangers of navigating shallow and hazardous waters, and I'd prefer to avoid numerous abstractions to assist it. Rather, we should seek to treat it as it is in real life. How does a ship navigate uncertain and possibly hazardous waters in real life? I believe we have most of the features already, and probably most of it already implemented in terms of navigating. We probably just have problems of tuning and certain features being missed or unevenly implemented for it. For example, how often in reality does the lookout give the good way in shallow water, by seeing what is below? Many a ship has been lost in real life from poor navigation, and we needn't build a world where no ship is lost. We just do not want a ship to be lost to an unfair and excessive situation, rather, where they might be in real life.

The lead's question is withdrawn: no new lookout feature. Recorded under carried fault 330 with what it changes in the lead's ruling of 23:19.

## The owner on what lies under the water, in the view (24 December, about 23:39 UTC)

Word for word:

    Agreed, basically, we needn't come up with a complex system for judging lookout view beneath the water. We could consider rendering beneath the water in different lighting conditions, so that the view might be used to judge if the conditions allow it, but it needn't be a hard requirement.

Carried as a possible later idea for the view's builder (under carried fault 330): not a requirement, and nothing is built on it now.

## The owner on the deck view following where a person stands (24 December, about 23:40 UTC)

Word for word:

    While we're noting things for the view, an expansion that I think fits and is a good example for further ideas: the position of a person defines the view they get when using the deck view. This would allow moving around to be connected to what a person sees in the view, as well as allowing someone to climb to the tops and get a real view from up high, unobstructed, or from the masthead, or the varying decks, and, eventually, when interiors may be rendered, the interior views. For now, we could build for the external positions as they are all fairly realizable now. This may require some additions of deck names for specificity on a vessel, like the poop deck, or forecastle, but worth doing I think. This should extend to both the player view on deck and model pictures when requested.

Taken by the lead as the owner's word to build it for the external positions, as an expansion of the deck-view pilot, placed after the pilots are named and merged. Put to the ships session in nudge 510.

## The owner's question on how the sessions work (24 December, about 23:45 UTC)

To the lead, word for word:

    Hey, I've sent a message to the ship session for them to take a look at their current session allocation now that package 90 is wrapping up, and to consider any operational changes they or their working sessions may want for the continuing work. If you or any subordinate session has any requests for the same, you may relay them to me, and ask any of your working sessions the same, if they are longer term ones especially, like the chart session.

Passed to the chart session, to package 134's and package 138's builders and to the standing readers; their answers go to the owner word for word, with the lead's own.
