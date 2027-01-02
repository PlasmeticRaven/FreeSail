"""Saves that have been through both trees: opened here, one line each, for a comparison between trees. round-trip.py K DIR GLOB"""
import sys,glob; A=sys.argv[:]; sys.argv=[A[0],A[1],'none',A[2]]; exec(open(A[1]+'/rigs.py').read().split("if A[2]=='make'")[0])
for f in sorted(O.glob(A[3])):
    for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            if road=='checkpoint': w,_=replay.load_report(f,ship_factory)
            else: w=replay.replay(json.load(open(f)),ship_factory,road=road)
        except Exception as z: print(f.stem,road,'REFUSED',str(z)[:200]); continue
        a=sig(w); do(w,AF,True); print(f.stem,road,a,sig(w),flush=True)
