import sys,subprocess,tempfile,pathlib; sys.path.insert(0,'tools'); import windows_tests as W
for ref in sys.argv[1:]:
    t=pathlib.Path(tempfile.mkdtemp()); subprocess.run(f"git archive {ref} .github pyproject.toml | tar -x -C {t}",shell=True)
    for whole in (0,1):
        try: a,b=W.github_lines(t,bool(whole)); print(ref[:9],whole,' '.join(a.command(pathlib.Path('J'),6)[1:]),a.env,'| pic',bool(b))
        except W.Refused as e: print(ref[:9],whole,'REFUSED',e)
