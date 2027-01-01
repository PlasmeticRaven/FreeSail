"""V62: an old save's boats where her file has changed under her, or is gone; `the boats`. From a tree's root. SAVE"""
import sys
from freesail.core import replay, gained
from freesail.api.session import ship_factory
w,r=replay.load_report(sys.argv[1],ship_factory); print("the boats:",w.submit("the boats").text[:420])
for how in ("one boat's length is another","her file is gone","she has a boat no file lists"):
    G=gained._boats_hulls_given; gained._boats_hulls_given=lambda w:[]; w,_=replay.load_report(sys.argv[1],ship_factory); gained._boats_hulls_given=G
    s=w.players.ship.spec
    if how[0]=="o": s.boats[1].length_ft+=3
    elif how[0]=="h": s.source="data/ships/no-such.yaml" if isinstance(s.source,str) else s.source
    else: s.boats[2].id="gig"
    print(how,"->",[x for x in gained.give_what_is_missing(w) if "vessel" in x],[(b.id,bool(b.file)) for b in s.boats])
