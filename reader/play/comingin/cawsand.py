"""The cutter of looe.py RULES after she has let go: half a day more at her anchor, by half hours where she moves. cawsand.py"""
import sys,math; src=open(sys.argv[0].rsplit('/',1)[0]+'/looe.py').read(); sys.argv=['x','RULES','14']; exec(src.replace("for e in w.log:","for e in []:"))
n=w.clock.tick
for k in range(28):
    w.run(1800); s=st(); print('  ',s,'| depth by chart',round(w.chart.depth_at(w.position) or -9,1),'tide',round(getattr(w,'tide_height_m',0) or 0,1),'state',w.captain.state,'at anchor',w.at_anchor,'AGROUND' if w.ground.aground else '',flush=True)
for e in w.log:
    if e.tick>=n-500 and e.kind.startswith(('ship.a','ship.b','ground','anchor','captain.st','ship.under','lookout.land_a')): print('     ',e.tick,e.kind,e.text[:200])
