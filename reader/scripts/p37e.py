"""The trunk's save, opened by its acts on this build, saved again, and that opened twice more."""
from s29 import *
from p37d_outs import outs
data=json.loads(Path(sys.argv[1]).joinpath("q.json").read_text()); q=Path(tempfile.mkdtemp())/"q.json"; q.write_text(json.dumps(data))
g,r=replay.load_report(q,ship_factory)
for n in (2,3):
    q=Path(tempfile.mkdtemp())/"q.json"; replay.save_to_file(g,q); c,rc=replay.load_report(q,ship_factory); print(n,"checkpoint",st(c)==st(g),rc.words)
    q.with_suffix(".checkpoint").unlink(); g2,r2=replay.load_report(q,ship_factory); print(n,"replay",r2.road,diff(st(g),st(g2)),[x[:400] for x in r2.words]); print([o[:2] for o in outs(g2)]); firstlog(g,g2); g=g2
