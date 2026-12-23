"""Nudge 161: the engine's line on item 2 answered; item 3 the engine's; the wear's silence carried.

Run from the repository's root: python3 -I nudge161.py
"""

import io

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
assert s.rstrip().endswith("**To the *Concepción*'s builder:** nothing is owed by you."), s[-200:]
note = (
    "\n\n**2026-12-05, 07:00 UTC (nudge 161): TO THE ENGINE'S BUILDER: ITEM 2 AS YOU PROPOSE IT, WITH ONE MEASURE OF ITS WORDS; ITEM 3 IS YOURS; THE WEAR'S SILENCE IS CARRIED AND NOT BUILT.**\n\n"
    "**Item 2: yes, the refusal.** An all-lateen hull told `lie a-try` is refused after the order's two older refusals, the xebec refused as before, the polacre and today's twenty lying a-try as before; that her captain never meets it (her topsail too light for him to lie under) is the right check to have made. Build it.\n\n"
    "**One measure, because the refusal sends her player to an order.** Your words are \"Her lateens would drive her on under the topsail; 'heave to' is her way of lying to.\" In your sixteen runs in 25 to 40 kn under whole plain sail, `heave to` laid her to in five and failed in eleven. A player told that heaving to is her way, in the weather in which anyone asks to lie a-try, should not find it fails two times in three. So run the same sixteen once more with her sail shortened first as her player would have it in that wind (`shorten sail`, or her topsail reefed and her mainsail reefed: say which you chose and why), and say how many lie to. If shortened she lies to in most, the refusal says so in a clause (as: \"...; shorten sail and 'heave to' is her way of lying to\"), in your words. If she does not lie to shortened either, say so and keep your words: that is then her design's A8, the mizen and the storm jib, which stays carried. Sixteen runs and a sentence; nothing else is asked of item 2.\n\n"
    "**Item 3 is the engine's**, as you find it: \"the head braces\" and \"the head yards\" are the heave-to's, the fill-away's and the wear's own words by `class_word`. Your mend is right (a hull with a whole lateen whose braced yards stand on one mast is told \"the braces\", \"the yards\"), today's twenty as before, the dipping polacre probe told the same. The tartane's builder keeps items 6 and 7 and her section 34.3.\n\n"
    "**Found off the list, the wear that gives up after fifteen minutes with nothing said between \"Stations for wearing ship.\" and the give-up: NOT built.** It is `wear_timeout_s` for every ship, and a wear that will not answer is as silent on today's twenty. I carry it as a fault of the trunk's (70), for the work on what a player is told. Thank you for bringing it and building nothing for it.\n\n"
    "**To the tartane's builder:** 4f446431 seen on your branch; nothing of it is at the gate until your one hash is reported."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 160." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + "Latest note: 2026-12-05, 07:00 UTC (TO THE ENGINE: item 2 as proposed, the refusal, with one measure of its words: the same sixteen runs with her sail shortened first, and a clause in the refusal if she then lies to; item 3 is the engine's as found; the wear's fifteen silent minutes are carried as the trunk's fault 70 and not built). Nudge number: 161.\n"
)

p = "docs/dev/CarriedForward-M7.md"
s = io.open(p, encoding="utf-8").read()
a = "\n\n## 5. Booked by the owner or the lead, not launched"
assert s.count(a) == 1
fault = (
    "\n70. A wear that will not answer says nothing for fifteen minutes (found by the ships' engine's builder on the tartane, 5 December; every ship's): between \"Stations for wearing ship.\" and the give-up at `wear_timeout_s` (900 s, `data/evolutions/wear.yaml`) she may lie across the wind with sternway and no line. With fault 69, what a player is told."
)
s = s.replace(a, fault + a)
io.open(p, "w", encoding="utf-8").write(s)
print("written")
