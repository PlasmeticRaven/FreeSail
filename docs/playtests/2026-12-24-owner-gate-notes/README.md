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
- `TRIAGE.md`, beside this file, is the triage of each note against the saves and the code,
  when it is written. Nothing is built from a note before that, and nothing of carried faults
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
