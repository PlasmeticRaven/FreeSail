"""V35: older saves opened by a tree, with and without their checkpoints, plain and under a cap. `opened.py dir`"""
import shutil, sys, tempfile
from pathlib import Path
from freesail.ui.server import prepare_game, server_parser
from freesail.world import crews as K
from freesail.core import replay
from freesail.api.session import ship_factory
def dig(w): return "".join(h.log.digest()[:4] for _, h in sorted(w.hulls.items())), (*K.settings(w)[:2], K.stationed_always(w))
for p in sorted(Path(sys.argv[1]).glob("*.json")):
    for ck in (True, False):
        for f in ([], ["--crewed-cap", "0"], ["--crewed-range", "2"], ["--crewed-stationed", "always"]):
            d = Path(tempfile.mkdtemp()); q = d / p.name; shutil.copy(p, q)
            c = p.with_name(p.stem + ".checkpoint")
            if ck and c.exists(): shutil.copy(c, d / c.name)
            said = []
            try:
                w = prepare_game(server_parser().parse_args(["--load", str(q), *f]), say=said.append); a = dig(w); w.run(300)
                r = replay.replay(replay.load_file(replay.save_to_file(w, d / "on.json")), ship_factory, road=replay.BY_ACTS)
                print(p.name, "ck" if ck else "no", f, w.loaded_from, a, "on", dig(w), "acts same" if dig(r) == dig(w) else f"ACTS {dig(r)}", [s[:90] for s in said if "parted" in s or "keeps a log" in s], flush=True)
            except SystemExit as e: print(p.name, ck, f, "REFUSED", str(e)[:200], flush=True)
