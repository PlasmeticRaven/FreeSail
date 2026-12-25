import subprocess,re
F="freesail/world/captains.py"
P={"1 a course while weighing":('        if leg.kind == "channel" and self._weighing(p):','        if False:'),
"2 not laid again at a point off":('        if self._off_the_channel(p, leg):','        if False:'),
"3 does not stand on":('            if leg.kind == "channel" and after.kind == "out" and self._foul_for(after):','            if False:'),
"3b stands on for ever":('        if self._business.get("stands_on") and not self._foul_for(leg):','        if False:'),
"4 no course at under way":('        if "ship.under_way" in kinds and leg.kind == "channel":','        if False:'),
"5 abeam does not pass":('        elif leg.kind != "channel" and (\n            leg.kind not in ("to", "out") or self.leg_i == 0 or leg.reached_nm > 1.0\n        ):','        elif leg.kind not in ("to", "out") or self.leg_i == 0 or leg.reached_nm > 1.0:'),
"6 in ignores the figure":('reached = 0.4 if near is None else near','reached = 0.4'),
"7 the last mark too":('for leg in out[:road] if road else out[:-1]:','for leg in out[:road] if road else out:')}
T=["tests/test_captains.py","-k","port_file_says_how_near or goes_out_by_the_channels or past_the_channels_mark or comes_in_round"]
for n,(a,b) in P.items():
    subprocess.run(["git","-C","p35","checkout","-q","--","."]); s=open("p35/"+F).read()
    if s.count(a)!=1: print(n,"NOT PLANTED",s.count(a),flush=True); continue
    open("p35/"+F,"w").write(s.replace(a,b))
    r=subprocess.run(["../venv/bin/python","-m","pytest","--slow","-p","no:cacheprovider",*T],cwd="p35",capture_output=True,text=True,env={"PYTHONPATH":"/tmp/claude-0/s/061868099727/scratchpad/p35","PATH":"/usr/bin:/bin","HOME":"/root"},timeout=900).stdout
    print(n,"|",[l for l in r.splitlines() if " passed" in l or " failed" in l][-1:],[l.split("::")[1][:60] for l in r.splitlines() if l.startswith("FAILED")],flush=True)
