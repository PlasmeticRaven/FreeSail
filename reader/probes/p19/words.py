# the words when the time is out, by the ship and by the crowd, and mixed reasons
import sys; sys.path[:0]=["."]
from freesail.ui.painter import _about
for deck in (True,False):
    for f,n in (({"of":1,"untold":True,"elsewhere":[40]},1),({"of":2,"untold":True,"elsewhere":[40,180]},2),({"of":12,"untold":True,"elsewhere":[27,30,32,34,36]},14),({"of":1,"untold":True,"elsewhere":[40]},3)): print(deck,n,_about(f,deck,n))
print(_about({"of":3,"shown":1,"hidden":1,"behind":1,"far":0,"elsewhere":[]},True,3)); print(_about({"of":2,"shown":0,"hidden":0,"behind":2,"far":0,"elsewhere":[]},True,2)); print(_about({"of":1,"shown":0,"behind":1,"elsewhere":[]},True,1))
