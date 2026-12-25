# one port's anchorage put back to its old mark, the figure left: PORT=<key>; laid on with pytest -p
import os,json,dataclasses as D
from freesail.world import ports as P
from freesail.world.geo import Position
_l=P.load_port; o=json.load(open(os.environ['S']+'/sw/se.json')); K=os.environ['PORT']; F=P.port_files()[K]
def load_port(path,*a,**k):
    p=_l(path,*a,**k)
    if str(path)==str(F):
        s=D.replace(p.anchorage,position=Position(*o[K]['at']))
        try: p.anchorage=s
        except D.FrozenInstanceError: p=D.replace(p,anchorage=s)
    return p
P.load_port=load_port
