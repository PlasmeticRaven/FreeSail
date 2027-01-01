from lib import *
s=sys.argv[1]
w=sea(s,at=(49.75,-5.0),kn=0); w.submit('set plain sail'); w.run(900); q(w,'sweep her'); w.run(600); q(w,'steer 180'); w.run(600)
for o in ('heave to','the sweeps','fill and stand on','let go the anchor','the sweeps','weigh anchor','the sweeps','sweep her','go below','pump ship','man the pumps','furl all sail','beat to quarters','the sweeps','run out the guns','the hands at the guns','secure the guns','man the sweeps','tow her with the boat','the sweeps','the boat alongside'): q(w,o,n=240); w.run(200); print('       ',kn(w),sw(w))
log(w,2100,'sweep',n=230)
