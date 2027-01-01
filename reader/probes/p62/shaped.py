"""V59: a course taken back while she is going round, then a course shaped, a chase's, a point's: which has her at the end? From a tree's root."""
import sys; sys.path[:0]=[__file__.rsplit("/",1)[0],__file__.rsplit("/",1)[0]+"/../p56"]; A=sys.argv[1:]; sys.argv=[sys.argv[0],"none"]
from cap import *
Q={"a":("sea",["steer SE by S",45,"steer W by N",30,"shape a course for the lizard",0]),"b":("sea",["tack ship",30,"steer W by N",20,"shape a course for ushant",0]),"c":("sea",["steer SE by S",45,"steer W by N",30,"shape a course for ushant",0]),"d":("sea",["steer SE by S",45,"shape a course for the lizard",0]),"e":("sea",["steer SE by S",45,"steer W by N",30,"shape a course for the lizard",30,"steer ESE",0]),"f":("sea",["wear ship",30,"steer W",60,"shape a course for ushant",0])}
for k in A or Q: tell(k,sea(),list(zip(Q[k][1][::2],Q[k][1][1::2])),after=1800)
