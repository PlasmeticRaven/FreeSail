import subprocess,sys,time,re
R="freesail/core/replay.py"; L="freesail/core/left_out.py"; W="freesail/core/world.py"
P={
"M1 no _is_her":(L,"    if not _is_her(game, ship, hull):\n        # another","    if False:\n        # another"),
"M2 notes count":(R,' and "note" not in a\n','\n'),
"M2b home station unsaid":(R,"    if not empty:\n        return \"\"\n    named = empty[0]","    return \"\"\n    named = empty[0]"),
"S1 road":(R,' or any("since" in b for b in data.get("left_out") or []):',':'),
"S1 line unsaid":(R,'    carried = _carried_words(data, end if until_tick is None else min(int(until_tick), end))\n','    carried = []\n'),
"S4 count":(R,"        until = int(there)  # what","        pass  # what"),
"S2 first ship":(R,"or (hid and hull is not own):","or hull is not own:"),
"S3 just after":(R,"            if not told and (far or not marked(data)):\n                continue","            if True:\n                continue"),
"foundered word ignored":(R,'    if first and "first_ship_foundered" in data:','    if False:'),
"foundered always null":(W,'"first_ship_foundered": self._foundered(),','"first_ship_foundered": None,'),
"player_in ignored: always in her":(R,'        return str(data["player_in"] or "") == ship\n','        return True\n'),
"player_in ignored: never":(R,'        return str(data["player_in"] or "") == ship\n','        return False\n'),
"player_in wrong":(W,'out["player_in"] = players_hull_id(self)','out["player_in"] = "the ship"'),
}
K={"M2b home station unsaid":"visitor_lost_with_her","S1 road":"next_save","S1 line unsaid":"next_save_goes_by","S4 count":"orders_an_earlier","S2 first ship":"first_ship_is_spoken","S3 just after":"moment_just_after","foundered word ignored":"players_own_ship or his_own_ship","foundered always null":"players_own_ship or his_own_ship","player_in ignored: always in her":"ship_the_player_is_in or his_own_ship","player_in ignored: never":"ship_the_player_is_in or his_own_ship","player_in wrong":"ship_the_player_is_in or his_own_ship"}
P={n:v for n,v in P.items() if n in K}
tree=sys.argv[1]; k=int(sys.argv[2])
for i,(n,(f,a,b)) in enumerate(P.items()):
    if i%2!=k: continue
    subprocess.run(["git","-C",tree,"checkout","-q","--","."]); p=f"{tree}/{f}"; s=open(p).read()
    if s.count(a)!=1: print(n,"NOT PLANTED",s.count(a),flush=True); continue
    open(p,"w").write(s.replace(a,b)); t=time.time()
    try: r=subprocess.run(["../venv/bin/python","-m","pytest","--slow","-p","no:cacheprovider","tests/test_ship_lost_in_the_replay.py","-k",K[n]],cwd=tree,capture_output=True,text=True,env={"PYTHONPATH":"/tmp/claude-0/s/061868099727/scratchpad/"+tree,"PATH":"/usr/bin:/bin","HOME":"/root"},timeout=1500).stdout
    except subprocess.TimeoutExpired: print(n,"timeout",flush=True); continue
    print(n,"|",[l for l in r.splitlines() if " passed" in l or " failed" in l][-1:],[re.sub(r".*::test_truth_7_998_","",l)[:80] for l in r.splitlines() if l.startswith("FAILED")][:4],round(time.time()-t),flush=True)
