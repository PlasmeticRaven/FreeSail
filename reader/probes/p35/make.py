"""V35: saves made by a tree, through its own server's start: `make.py outdir tag`."""
import sys
from pathlib import Path
from freesail.ui.server import prepare_game, server_parser
from freesail.core import replay
out, tag = Path(sys.argv[1]), sys.argv[2]
for n, f in (("none", []), ("capped", ["--crewed-cap", "1", "--crewed-range", "3"])) + ((("always", ["--crewed-stationed", "always"]),) if tag == "r" else ()):
    w = prepare_game(server_parser().parse_args(["--scenario", "data/scenarios/encounter.yaml", *f]), say=lambda _l: None)
    w.run(600); replay.save_to_file(w, out / f"{tag}-{n}.json"); print(tag, n, w.log.digest()[:8], sorted(w.hulls))
