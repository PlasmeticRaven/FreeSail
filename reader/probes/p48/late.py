"""V46: a plan that expects the page to keep a line to itself, played by the probe on a page that posts it half a second late. `late.py PROBE_FILE` from a tree's root, the page as planted."""
import sys,importlib.util,tempfile
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),"tools","tests"]
spec=importlib.util.spec_from_file_location("bp",sys.argv[1]); B=importlib.util.module_from_spec(spec); sys.modules["bp"]=B; spec.loader.exec_module(B)
pw,b=B.launch_browser()
for t in range(3):
    d=Path(tempfile.mkdtemp()); r=B.run_plan(B.load_plan(Path(sys.argv[2])),b,d/"out",say=lambda s:None,scratch=d/"g"); print("passes" if r.ok else "FAILS",r.failures,[(x["sent"],x["ms"]) for x in r.records if "sent" in x],flush=True)
b.close(); pw.stop()
