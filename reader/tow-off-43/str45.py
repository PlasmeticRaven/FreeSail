# the same scene with the tidal stream turned about: the height as it was, the stream times f
import sys; sys.argv=['x','none']; exec(open('SCRATCH/off45.py').read().split("if __name__")[0])
import dataclasses,freesail.world.tide as TD
C=next(c for c in vars(TD).values() if isinstance(c,type) and hasattr(c,'at')); o=C.at; F=[1.]
def at(self,*a,**k):
    s=o(self,*a,**k); return dataclasses.replace(s,stream_east_ms=s.stream_east_ms*F[0],stream_north_ms=s.stream_north_ms*F[0])
C.at=at
for f in (1.,0.,-.5,-1.): F[0]=f; print('stream x',f,'| alone',go(),'| boat',go('the boat'),'| jolly boat',go('the jolly boat'),flush=True)
