import sys,json
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
for f in sys.argv[1:]:
    p=json.loads(Path(f).read_text()); w=replay.replay(json.loads(json.dumps(p["save"])),ship_factory,road=replay.BY_ACTS); d=json.loads(json.dumps(w.save())); same=[a for a in d["station_acts"]]==[a for a in p["save"]["station_acts"]]
    v=replay.replay(d,ship_factory,road=replay.BY_ACTS); print(Path(f).stem,"acts kept as they were:",same,len(d["station_acts"]),"| replayed again:",v.log.digest()==p["digest"])
