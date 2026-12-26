"""V35: the harbour's own command (`py -m freesail`) with a settings file that says always, asked for its game
over its own page's address, then ended. `main.py settings.yaml port`"""
import json, subprocess, sys, time, tempfile
from pathlib import Path
d = Path(tempfile.mkdtemp()); st = d / "settings.yaml"; st.write_text("game:\n  crewed:\n    stationed: always\n")
code = ("import sys;from freesail.ui import server;import freesail.__main__ as m;from freesail.world import crews as K\n"
 "server.run_server=lambda *a,**k: None\n_p=server.prepare_game\n"
 "def p(a,*r,**k):\n w=_p(a,*r,**k);print('GAME',K.stationed_always(w),[e for e in w.inputs if 'crewed_settings' in e]);return w\nserver.prepare_game=p\n"
 "sys.exit(m.main(sys.argv[1:]))")
for extra in ([], ["--crewed-stationed", "by the cap"]):
    r = subprocess.run([sys.executable, "-c", code, "--settings", str(st), "--no-browser", "--port", "8799", "--scenario", "data/scenarios/encounter.yaml", *extra], capture_output=True, text=True, timeout=45)
    print(extra, [l for l in r.stdout.splitlines() if l.startswith("GAME")], r.returncode, r.stderr[-300:])
