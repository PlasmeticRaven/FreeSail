"""Each rule of case 7's mend (ninth state) taken out by itself in a copy, and what its tests say. cwd = the copy."""
import subprocess, sys, re
PY='/KIT/venv311/bin/python'; f='freesail/world/dealings.py'; src=open('/home/user/wt-std/'+f).read()
PL=[
 ('no gate: conn_shut never', "                self.conn_shut = there and not here\n", "                self.conn_shut = False\n"),
 ('gate at two cables', "                near = reach = PILOT_CONN_AT_MARK_M\n", "                pass\n"),
 ('marks not left ahead', "        if self.conn_inward or (self.conn_looked is not None and now - self.conn_looked < 60):\n            return\n", "        return\n"),
 ('a mark up with is not left', "            if up_with_it and self._way_open(pos, after):\n", "            if False:\n"),
 ('foul way on not asked', "            if onward is None and not (serves and self._fetches(pos, mark, when)):", "            if onward is None and not self._fetches(pos, mark, when):"),
 ('fetching not asked', "            if onward is None and not (serves and self._fetches(pos, mark, when)):", "            if onward is None and not serves:"),
 ('mark inside her kept', "            elif self._inside_her(pos, mark):\n", "            elif False:\n"),
 ('line of marks not joined', "                    leg_from = mark  # and joins his own line of marks\n", "                    pass\n"),
 ('gate mark taken high', "            if not self.conn_shut:\n                mark = self._turn_high", "            if True:\n                mark = self._turn_high"),
 ('trim only on one great turn', "max(points, off_turned / units.POINT) >= PILOT_TRIM_POINTS", "points >= PILOT_TRIM_POINTS"),
 ('no box off of his', "elif self._ahead_kn() < 0.0 and now - since >= PILOT_BOX_OFF_S:", "elif False:"),
 ('order given over a boxing off', "        boxing = \"box_off\" in works\n", "        boxing = False\n"),
 ('a wear over a waiting wear', "        if casting or works & set(COURSE_MANOEUVRES):\n", "        if casting:\n"),
 ('a course in the winds eye', "        if abs(lies) < 4.0 * units.POINT:\n", "        if False:\n"),
 ('spanker left out', "        if not self.conn_brailed and spankers_set(ship):\n", "        if False:\n"),
 ('no jib', 'if not self.conn_jib and not head_sails(ship) and "jib" in ship.sails:', 'if False:'),
 ('no way asked first', "        if self._gathers_way(port, now):\n            return\n", ""),
 ('no offing', "        if len(marks) == 1 and port.pilot is not None:\n", "        if False:\n"),
 ('no inward marks', "        if not channel and not self._way_open(berth, marks[0][1]):\n", "        if False:\n"),
 ('sagged leg not judged on', "                if self._line_clear(mark, after):\n                    brg, run", "                if False:\n                    brg, run"),
 ('sagged leg from its end alone', "range(1, 5)]\n                    end = next", "range(4, 5)]\n                    end = next"),
 ('first leg not judged', "        first = self.conn_i if not self.conn_inward else self.conn_i + 1\n", "        first = self.conn_i + 1\n"),
 ('all legs to the last judged', "            if i > first and not self.conn_inward and self._beyond_his_road(start):\n", "            if False:\n"),
 ('casting water not looked at', "        return self._run_clear(pos, head, PILOT_CASTING_M)\n", "        return True\n"),
 ('clear tack not looked for', "        if wind is None or self._run_clear(pos, math.degrees(lies), *run):\n", "        if True:\n"),
 ('free wind not told from foul', "        most = PILOT_LEAVE_AGAINST_FREE_KN if free else PILOT_LEAVE_AGAINST_KN\n", "        most = PILOT_LEAVE_AGAINST_KN\n"),
 ('stream that sets her in not asked', "        return self._foul_leg(pos, when_ut) is None and not self._sets_her_in(pos, when_ut)\n", "        return self._foul_leg(pos, when_ut) is None\n"),
 ('no room to swing asked', "        lie = self.conn_inward or self._room_to_swing(pos)\n", "        lie = True\n"),
 ('the tide not waited for', "            if not self.conn_inward and self._wants_the_tide(start, mark, when):\n", "            if False:\n"),
 ('what no tide covers waited for', "        return float(tide.height_at(mid, when_ut)) < wants and any(", "        return float(tide.height_at(mid, when_ut)) < wants or any("),
 ('not brought up adrift', "        if self._bring_up_adrift(now):\n", "        if False:\n"),
 ('anchor refused waited for', "                if self._anchoring() or now - int(self.conn_wait[\"since\"]) < 60:\n", "                if True:\n"),
 ('nothing done at her anchor', "        if self.anchored:\n            self._wait_from(now)\n", "        return\n"),
 ('why he waits not said', "            self._say_what_he_waits_for(port, pos, under_way_at)\n            return\n", "            return\n"),
 ('his boat not sent back', "        self._his_boat_sent_back(port)\n", ""),
 ('this is the berth, outward', "                if last and not self.conn_inward:\n                    self._conn_off(f\"she is out", "                if False:\n                    self._conn_off(f\"she is out"),
 ('tide words by enter_on', "        bound_out = self.lay_in == port.id or (self.conn and not self.conn_inward)\n", "        bound_out = False\n"),
]
only = sys.argv[1:]
for name, a, b in PL:
    if only and not any(o in name for o in only): continue
    n = src.count(a)
    if n != 1: print(f'{name}: the plant does not fit ({n})', flush=True); continue
    if '--fit' in sys.argv: continue
    open(f, 'w').write(src.replace(a, b)); r = subprocess.run([PY, '-m', 'pytest', '-p', 'no:cacheprovider', 'tests/test_standard_case_7.py'], capture_output=True, text=True, timeout=1500)
    bad = re.findall(r'FAILED \S+::(\S+)', r.stdout); print(f'{name}: {"CAUGHT by " + ", ".join(bad) if bad else "NOT CAUGHT: " + r.stdout.strip().splitlines()[-1]}', flush=True)
open(f, 'w').write(src)
