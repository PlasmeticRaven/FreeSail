from lib import *
# the wind comes: sweeps out and left; a gale; at anchor; hove to; taken aback; boat
m,s=sys.argv[1],sys.argv[2]
def watch(w,n,step=600,pat=None):
    for k in range(n):
        w.run(step); x=w.ship.extra; print(f'   {w.clock.tick//60}m wind {round(units.ms_to_knots(w.wind.speed),0) if hasattr(w.wind,"speed") else ""} kn {kn(w)} heel {round(math.degrees(getattr(w.ship.dyn,"heel",0)))} {sw(w)} men at {sum(1 for c in w.ship.extra["crew"].sailors if c.at=="sweeps")}')
if m=='gale':
    w=sea(s,at=(49.4,-5.6),wx=W((0,0),(40,2),(60,10),(90,18),(150,28),(240,38),(600,40),frm=270),hour=10); w.submit('set plain sail'); w.run(300); q(w,'sweep her'); w.run(240); q(w,'steer 180'); watch(w,26); log(w,600,'sweep|swept|oar'); q(w,'the sweeps','give way','sweep her','out sweeps','reef topsails','in sweeps'); w.run(300); log(w,w.clock.tick-300,'sweep|reef|hands')
if m=='mix':
    w=sea(s,at=(49.75,-5.0)); w.submit('set plain sail'); w.run(300); q(w,'sweep her'); w.run(240); q(w,'steer 180'); w.run(600)
    for o in ('let go the anchor','heave to','go to the boat','tow her with the boat','tack','wear ship','furl all sail','make all sail','pump ship','beat to quarters','sway up the topgallant masts','man the capstan','call all hands','pipe to dinner','who is at the sweeps','how long have they been at them','the hands','sail trim','all hands','belay the sweeps','lie on your sweeps','easy all'): q(w,o,n=230); w.run(60)
    watch(w,3); log(w,900,'sweep',n=200)
