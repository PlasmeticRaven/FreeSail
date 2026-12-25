import os,shutil,subprocess,sys,re
from pathlib import Path
R=Path("/home/user/wt-harb"); T=Path("/scratch/p147/plv2"); F="freesail/api/viewer_coast.py"
P=[("nothing",None,None),
("_covers dropped whole","    heights = np.where(_covers(chart, level, layer, r0, c0), np.float32(np.nan), heights)\n",""),
("its first half dropped (whole under the tide)","    return (under | (edge & beside))[1:-1, 1:-1]\n","    return (edge & beside)[1:-1, 1:-1]\n"),
("its first half never found","    under = asked & (top < high)\n","    under = asked & (top < -99.0)\n"),
("its second half dropped (the middle, with land beside)","    return (under | (edge & beside))[1:-1, 1:-1]\n","    return under[1:-1, 1:-1]\n"),
("land by the level's own cells alone","    return _ground_at_the_centres(chart, level, r0, r1, c0, c1) >= 0.0\n","    return type(level).land_window(level, r0, r1, c0, c1)[0]\n")]
old=subprocess.run(["git","show","b19a84afe:tests/test_coast_in_sight.py"],cwd=R,capture_output=True,text=True,check=True).stdout
K="ground_that_covers or raised_in_the_finer or far_cell_keeps or river_is_open or what_covers or stands_at_its_height or channel_of_bas"
for which in ("after","before"):
    for n,a,b in P:
        if T.exists(): shutil.rmtree(T)
        T.mkdir()
        for x in("tools","freesail","tests"): shutil.copytree(R/x,T/x,ignore=shutil.ignore_patterns("__pycache__"))
        for x in("data","client","docs","pyproject.toml"): os.symlink(R/x,T/x)
        if which=="before": (T/"tests/test_coast_in_sight.py").write_text(old,encoding="utf-8")
        if a:
            p=T/F; t=p.read_text(encoding="utf-8"); assert t.count(a)==1,(n,t.count(a)); p.write_text(t.replace(a,b),encoding="utf-8")
        r=subprocess.run([sys.executable,"-m","pytest","tests/test_coast_in_sight.py","--slow","-n","2","-vv","-p","no:cacheprovider","--tb=line","-k",K],cwd=T,capture_output=True,text=True)
        bad=sorted({re.sub(r"^FAILED \S*::test_","",l).split(" - ")[0][:95] for l in r.stdout.splitlines() if l.startswith("FAILED")})
        print(which,"|",n,"|",len(bad),"|",[l.strip("= ") for l in r.stdout.splitlines() if re.search(r"\d+ (passed|failed).* in ",l)],"|",bad,flush=True)
shutil.rmtree(T); print("PLV2 DONE",flush=True)
