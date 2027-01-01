import sys; sys.path[:0]=[__file__.rsplit("/",1)[0]]
from kin import *
w=scene(); give(w,"steer SW","steer SE by S"); w.run(900); report(w,"SW, then SE by S",17); w.run(600); print("     at 27:",{k:state(w)[k] for k in("head","helm","target","tack","u")},"aground",len(events(w,"ship.aground")))
