"""Fault 374: each part of the guard taken out in turn, in a copy of the tree, and which tests fail."""
import os, subprocess, sys, shutil
S = "/tmp/claude-0/s/216819874483/scratchpad"
T, M = f"{S}/top", f"{S}/m374b"
P = "freesail/world/captains.py"; B = "freesail/world/brains.py"
src = {f: open(f"{T}/{f}").read() for f in (P, B)}  # and the new parts of the must's mend
R1 = "freesail/evolutions/runner.py"; R2 = "freesail/api/readings.py"
src.update({f: open(f"{T}/{f}").read() for f in (R1, R2)})
MUT = [
 ("he never stands on", P, 'if leg.kind not in ("road", "anchorage") or dist_nm <= AT_THE_ROAD_NM:', 'if True:'),
 ("the anchorage itself is not stood on for", P, 'if leg.kind not in ("road", "anchorage") or dist_nm', 'if leg.kind != "road" or dist_nm'),
 ("at the anchorage he orders whatever the ground", P, '            if self._lies_to_first(f"at {leg.words}", p):\n                return\n', ''),
 ("at the anchorage it is not the ground that he wants", P, 'elif leg.kind == "anchorage" and (ground or self._leg_serves(leg, p)):', 'elif False:'),
 ("over the first leg in he anchors where the wind serves or not", P, 'if stopped and leg.kind != "road" and not self._leg_serves(leg, p):', 'if False:'),
 ("hove to for the pilot he lies there", P, 'if p.manoeuvre == "hove to" and p.pilot_aboard and self._business.get("for_the_pilot"):', 'if False:'),
 ("he fills away whoever hove her to", P, ' and self._business.get("for_the_pilot"):', ':'),
 ("another's heave-to does not end the pilot's", P, 'self._business.pop("for_the_pilot", None)', 'pass'),
 ("the wind beyond the road is not looked at", P, 'if beyond is None or self._leg_serves(beyond, p, leg.position):', 'if True:'),
 ("the tide is not looked at", P, 'if leg.kind == "road" and not self._stops_at(leg, p):', 'if leg.kind == "road":'),
 ("he stands on for ever", P, 'if leg.kind not in ("road", "anchorage") or dist_nm <= AT_THE_ROAD_NM:', 'if leg.kind not in ("road", "anchorage"):'),
 ("under the pilot's conn he does not ask", P, """                and not self._stands_on(leg, dist, p)
            ):""", """            ):"""),
 ("he never lies to for another glass", P, 'self._business["lies_to_till"] = p.tick + LIES_TO_GLASS_S\n            return True', 'pass'),
 ("he never stands back for the road", P, 'place.kind in ("road", "anchorage") and dist is not None and dist > AT_THE_ROAD_NM', 'False'),
 ("he keeps the leg beyond the road", P, 'self.leg_i -= 1', 'pass'),
 ("he waits the glass out whatever the ground", P, '        ground = self._no_ground(p) is None\n        if leg.kind == "road":', '        ground = False\n        if leg.kind == "road":'),
 ("he looks for ground only when a glass is out", P, '        ground = self._no_ground(p) is None\n        if leg.kind == "road":', '        ground = p.tick >= till and self._no_ground(p) is None\n        if leg.kind == "road":'),
 ("he fills away where ground serves, and does not anchor from where she lies", P, 'if stopped and place is leg and dist is not None and dist <= leg.reached_nm:', 'if False:'),
 ("at anchor when he gives the order", P, '        self._waiting_at_road = True\n        return True', '        self._waiting_at_road = True\n        self._enter("at anchor")\n        return True'),
 ("never at anchor when it holds her", P, 'if p.anchor_down:\n                self._enter("at anchor")\n            if', 'if'),
 ("an anchoring that came to nothing leaves him waiting", P, 'if p.anchor_down or p.anchoring:\n                return\n            self._waiting_at_road = False', 'if True:\n                return\n            self._waiting_at_road = False'),
 ("the forecastle is not asked", P, '        no = self._no_ground(p)\n        lying =', '        no = None\n        lying ='),
 ("ordered to heave to while she does", P, 'if p.manoeuvre in turning or any(t in w for w in p.work_in_hand for t in turning):\n            return True', 'pass'),
 ("a prize lies in any road", P, 'if leg.kind == "road" and self._ground_at(leg.position, figures):', 'if leg.kind == "road":'),
 ("awake, her cable is not given", P, 'planner.no_farther_than_the_road(self.legs, figures)', 'planner.no_farther_than_the_road(self.legs)'),
 ("asleep, her cable is not given", B, 'no_farther_than_the_road(legs, self._berth_figures())', 'no_farther_than_the_road(legs)'),
 ("way off, first part: come on ground he never takes it off first", P, 'if lying or deep is None or self._room_ahead(p, ANCHORING_RUN_S):', 'if True:'),
 ("way off, first part: he takes it off first with room or without", P, 'if lying or deep is None or self._room_ahead(p, ANCHORING_RUN_S):', 'if lying or deep is None:'),
 ("way off, first part: he does so who never was off ground", P, 'if lying or deep is None or self._room_ahead(p, ANCHORING_RUN_S):', 'if lying or self._room_ahead(p, ANCHORING_RUN_S):'),
 ("way off, second part: over the deep he stands on however near the shore", P, 'return self._room_ahead(p, LOSING_WAY_S)', 'return True'),
 ("413: a heave-to lets no cast be", R1, '    "heave_to": ("to heave to", "heaving to"),\n', ''),
 ("413: a tack lets the casts be too", R1, '    "heave_to": ("to heave to", "heaving to"),\n', '    "heave_to": ("to heave to", "heaving to"),\n    "tack": ("to tack", "tacking"),\n    "wear": ("to wear", "wearing"),\n'),
 ("413: the wait for the cast is not ended", R2, 'data.get("for") not in ("the anchor", "heaving to")', 'data.get("for") != "the anchor"'),
 ("he is told the true depth", P, '        depth = self._charted_m(p)\n        if told:', '        from freesail.evolutions.scripts import _water_depth\n        depth = _water_depth(ship)\n        if told:'),
 ("no cast tells him anything", P, 'if cast is not None and self._cast_tells(cast):', 'if False:'),
 ("a cast tells him however far she has run", P, 'return bearing_and_distance(at, here)[1] <= CAST_HOLDS_NM * units.NAUTICAL_MILE', 'return True'),
 ("a lead kept from the bottom is no bottom", P, 'if cast.words.startswith("No bottom"):', 'if True:'),
 ("the hand lead's no bottom is no ground", P, '                if cast.deep:\n                    return NO_BOTTOM', '                return NO_BOTTOM'),
 ("a cast before the refusal outranks it", P, 'if cast.tick <= self._business.get("refused_at", -1):\n            return False', 'pass'),
 ("what he was told is forgotten", P, '        self._business["refused_for_the_ground"] = words\n', ''),
 ("his chart is not laid right by it", P, '            self._business["chart_out_m"] = depth - charted\n', '            pass\n'),
 ("he does not lie to when refused at the road", P, 'return not self._lies_to_first(why, p)', 'return False'),
 ("he does not sound when refused", P, '            self._sounds_for_ground(p)\n', ''),
 ("land hailed tells him nothing", P, 'self._business["account_out"] = True', 'pass'),
 ("land hailed where his chart has it too", P, 'return bearing is not None and self._water_toward(units.rad_to_deg(bearing), 2.0 * off)', 'return True'),
 ("a danger hailed is land", P, 'if hail.get("what") != "land":\n            return False', 'pass'),
 ("an observation puts nothing right", P, '                self._believes_the_chart()\n            elif', '                pass\n            elif'),
 ("refused short of the road he lies to there", P, '            if self._still_before_him(p):\n                return False\n            return not', '            return not'),
 ("refused short of the anchorage he lies to there", P, 'if self._still_before_him(p) or self._lies_to_first(why, p):', 'if self._lies_to_first(why, p):'),
 ("refused and lying to, he stands on", P, '        if p.manoeuvre in ("hove to", "heaving to"):\n            return False\n        leg = self.legs[self.leg_i]', '        leg = self.legs[self.leg_i]'),
 ("a cast that waits keeps her lying to", P, '        self._leaves_his_cast(why)\n        self.give("fill away", why=why)', '        self.give("fill away", why=why)'),
 ("he calls off anybody's cast", P, '        if not self._business.pop("his_cast", False):\n            return\n', ''),
 ("a cast that waits keeps her from going about", P, '        self._leaves_his_cast(f"{what}{by}")\n', ''),
 ("brought to for a cast that gets no hands, she waits for it", P, 'self._fills_away("the cast had" if had else "no cast in a quarter of an hour")', 'self.give("fill away", why="the cast had" if had else "no cast in a quarter of an hour")'),
 ("every mark has ground for a prize", P, 'return pricked is None or pricked[0] <=', 'return True or pricked[0] <='),
]
for n, (name, f, a, b) in enumerate(MUT):
    assert src[f].count(a) == 1, (name, src[f].count(a))
if len(sys.argv) > 1 and sys.argv[1] == "check": sys.exit(print(len(MUT), "ready"))
only = [int(x) for x in sys.argv[1:]]
def run(name, slow):
    what = ["tests/test_anchor_first.py", "-k", "413"] if name.startswith("413") else ["tests/test_road_too_deep.py", "tests/test_prize_home.py", "-k", "374 or 147"]
    r = subprocess.run([f"{S}/venv311/bin/python", "-m", "pytest", "-q", "-p", "no:cacheprovider", *(["-n", "2", "--slow", "-m", "slow"] if slow else []), *what], cwd=M, capture_output=True, text=True)
    return r.returncode, [l.split("::")[-1][:90] for l in r.stdout.splitlines() if l.startswith("FAILED")]
for n, (name, f, a, b) in enumerate(MUT):
    if only and n not in only: continue
    for g in src: open(f"{M}/{g}", "w").write(src[g].replace(a, b) if g == f else src[g])
    code, bad = run(name, False); tier = "fast"
    if not bad: (code, bad), tier = run(name, True), "slow"
    print(n, name, "|", tier, "| exit", code, "|", bad, flush=True)
