# ruff: noqa
"""Parts of cb9f6039e and a159aa3c2 taken out in turn, against the package's two files of the last word."""
import subprocess,sys,os
from pathlib import Path
R=Path.cwd(); RM,U=R/"freesail/agents/remote.py",R/"freesail/ui/server.py"
P=[("marked at the first hold alone",RM,"or self._clock_was is None or self._clock_was[1] != said:",":"),
("marked anew at every hold",RM,"        if not self._stand_downs or self._clock_was is None or self._clock_was[1] != said:","        if True:"),
("a fault not counted",U,"        self.clock_said += 1\n        super()._held_by(error)","        super()._held_by(error)"),
("a replaced game's hold waits",RM,"                if waits[\"world\"]() is not world_of(world):\n                    # another","                if False:\n                    # another"),
("its ending gives no clock back",RM,"                    self._stand_downs.remove(waits)\n                    self._clock_back()\n                    continue","                    self._stand_downs.remove(waits)\n                    continue")]
for name,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f","HEAD"]); s=f.read_text()
    if s.count(a)!=1: print("NOT PLANTED",name,s.count(a)); continue
    f.write_text(s.replace(a,b)); r=subprocess.run([sys.executable,"-m","pytest","-q","-p","no:cacheprovider","--slow","-n2","tests/test_last_word_never_cut_short.py","tests/test_directors_last_word.py"],capture_output=True,text=True,timeout=600,env=os.environ|{"PYTHONPATH":str(R)})
    bad=[l.split("::",1)[1][:100] for l in r.stdout.splitlines() if l.startswith("FAILED")]; print("red  " if bad else "GREEN",name,"|",len(bad),bad[:2],flush=True)
subprocess.run(["git","checkout","-q","-f","HEAD"])
